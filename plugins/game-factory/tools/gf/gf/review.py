"""gf review: turn a chapter plan package (Markdown) into one HTML page for the user.

Input:  production/review/<id>/package.md (written by the producer, see gf-gate GP).
Output: production/review/<id>.html (or --out). Image paths in the Markdown are
resolved relative to package.md. By default they are embedded as data URIs so the
page opens anywhere; --link keeps them as relative links (smaller file).

The Markdown subset is the one the factory writes: headings, paragraphs, lists,
tables, images, links, bold, italic, inline code, fenced code, horizontal rules.
"""
from __future__ import annotations

import base64
import html
import mimetypes
import os
import re
from pathlib import Path

from .core import UsageError

INLINE_CODE = re.compile(r"`([^`]+)`")
IMAGE = re.compile(r"!\[([^\]]*)\]\(([^)\s]+)(?:\s+\"([^\"]*)\")?\)")
LINK = re.compile(r"\[([^\]]+)\]\(([^)\s]+)\)")
BOLD = re.compile(r"\*\*(.+?)\*\*")
ITALIC = re.compile(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])")

CSS = """
:root{--bg:#14110f;--panel:#1e1a17;--ink:#efe6d8;--muted:#a89a87;--accent:#e0b25b;--line:#3a322b}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 system-ui,-apple-system,Segoe UI,sans-serif}
nav{position:fixed;top:0;left:0;bottom:0;width:260px;overflow:auto;padding:24px 16px;background:var(--panel);border-right:1px solid var(--line)}
nav a{display:block;color:var(--muted);text-decoration:none;padding:3px 0;font-size:14px}nav a.h3{padding-left:14px;font-size:13px}nav a:hover{color:var(--accent)}
main{margin-left:260px;padding:32px 48px;max-width:1200px}h1,h2,h3{line-height:1.25}h1{color:var(--accent)}
h2{border-top:1px solid var(--line);padding-top:24px;margin-top:40px}a{color:var(--accent)}
table{border-collapse:collapse;width:100%;margin:12px 0;font-size:14px}th,td{border:1px solid var(--line);padding:6px 8px;vertical-align:top;text-align:left}
th{background:var(--panel)}code{background:var(--panel);padding:1px 5px;border-radius:4px;font-size:90%}pre{background:var(--panel);padding:12px;overflow:auto;border-radius:6px}
figure{display:inline-block;margin:8px 12px 8px 0;vertical-align:top;max-width:100%}figure img{max-width:100%;image-rendering:pixelated;border:1px solid var(--line);border-radius:4px;background:#000}
figcaption{color:var(--muted);font-size:13px;max-width:480px}img.missing{display:none}.missing-note{color:#e07a5f}
hr{border:0;border-top:1px solid var(--line);margin:32px 0}
@media (max-width:900px){nav{position:static;width:auto;border-right:0}main{margin-left:0;padding:20px}}
"""


def _slug(text: str, seen: dict[str, int]) -> str:
    base = re.sub(r"[^\w]+", "-", text.lower(), flags=re.UNICODE).strip("-") or "section"
    n = seen.get(base, 0)
    seen[base] = n + 1
    return base if n == 0 else f"{base}-{n}"


class _Images:
    def __init__(self, base: Path, embed: bool, out_dir: Path):
        self.base, self.embed, self.out_dir = base, embed, out_dir
        self.missing: list[str] = []

    def src(self, ref: str) -> str | None:
        if re.match(r"^(https?:|data:)", ref):
            return ref
        path = (self.base / ref).resolve()
        if not path.is_file():
            self.missing.append(ref)
            return None
        if self.embed:
            mime = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
            return f"data:{mime};base64," + base64.b64encode(path.read_bytes()).decode()
        return Path(os.path.relpath(path, self.out_dir.resolve())).as_posix()


def _inline(text: str, images: _Images) -> str:
    codes: list[str] = []

    def keep_code(m: re.Match) -> str:
        codes.append(f"<code>{html.escape(m.group(1))}</code>")
        return f"\x00{len(codes) - 1}\x00"

    text = INLINE_CODE.sub(keep_code, text)
    figures: list[str] = []

    def image(m: re.Match) -> str:
        alt, ref, title = m.group(1), m.group(2), m.group(3) or m.group(1)
        src = images.src(ref)
        if src is None:
            fig = f'<span class="missing-note">[missing image: {html.escape(ref)}]</span>'
        else:
            cap = f"<figcaption>{html.escape(title)}</figcaption>" if title else ""
            fig = f'<figure><img src="{html.escape(src, quote=True)}" alt="{html.escape(alt, quote=True)}" loading="lazy">{cap}</figure>'
        figures.append(fig)
        return f"\x01{len(figures) - 1}\x01"

    text = IMAGE.sub(image, text)
    text = html.escape(text, quote=False)
    text = LINK.sub(lambda m: f'<a href="{html.escape(m.group(2), quote=True)}">{m.group(1)}</a>', text)
    text = BOLD.sub(r"<strong>\1</strong>", text)
    text = ITALIC.sub(r"<em>\1</em>", text)
    text = re.sub(r"\x01(\d+)\x01", lambda m: figures[int(m.group(1))], text)
    return re.sub(r"\x00(\d+)\x00", lambda m: codes[int(m.group(1))], text)


def _cells(row: str) -> list[str]:
    row = row.strip()
    if row.startswith("|"):
        row = row[1:]
    if row.endswith("|"):
        row = row[:-1]
    return [c.strip() for c in re.split(r"(?<!\\)\|", row)]


def render(markdown: str, images: _Images) -> tuple[str, str, list[tuple[int, str, str]]]:
    lines = markdown.splitlines()
    out: list[str] = []
    toc: list[tuple[int, str, str]] = []
    seen: dict[str, int] = {}
    title = ""
    para: list[str] = []
    i = 0

    def flush() -> None:
        if para:
            out.append("<p>" + _inline(" ".join(para), images) + "</p>")
            para.clear()

    while i < len(lines):
        line = lines[i]
        stripped = line.strip()
        if stripped.startswith("```"):
            flush()
            block = []
            i += 1
            while i < len(lines) and not lines[i].strip().startswith("```"):
                block.append(lines[i])
                i += 1
            out.append("<pre><code>" + html.escape("\n".join(block)) + "</code></pre>")
            i += 1
            continue
        m = re.match(r"^(#{1,4})\s+(.*)$", stripped)
        if m:
            flush()
            level, text = len(m.group(1)), m.group(2).strip()
            anchor = _slug(text, seen)
            if level == 1 and not title:
                title = text
            if level in (2, 3):
                toc.append((level, anchor, text))
            out.append(f'<h{level} id="{anchor}">{_inline(text, images)}</h{level}>')
            i += 1
            continue
        if re.match(r"^(-{3,}|\*{3,})$", stripped):
            flush()
            out.append("<hr>")
            i += 1
            continue
        if stripped.startswith("|") and i + 1 < len(lines) and re.match(r"^\|?\s*:?-{2,}", lines[i + 1].strip()):
            flush()
            head = _cells(stripped)
            i += 2
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                rows.append(_cells(lines[i]))
                i += 1
            t = ["<table><thead><tr>"] + [f"<th>{_inline(c, images)}</th>" for c in head] + ["</tr></thead><tbody>"]
            for r in rows:
                t.append("<tr>" + "".join(f"<td>{_inline(c, images)}</td>" for c in r) + "</tr>")
            t.append("</tbody></table>")
            out.append("".join(t))
            continue
        lm = re.match(r"^(\s*)([-*]|\d+[.)])\s+(.*)$", line)
        if lm:
            flush()
            ordered = lm.group(2)[0].isdigit()
            tag = "ol" if ordered else "ul"
            items = []
            while i < len(lines):
                lm = re.match(r"^(\s*)([-*]|\d+[.)])\s+(.*)$", lines[i])
                if not lm:
                    if lines[i].startswith("  ") and lines[i].strip() and items:
                        items[-1] += " " + lines[i].strip()
                        i += 1
                        continue
                    break
                items.append(lm.group(3))
                i += 1
            out.append(f"<{tag}>" + "".join(f"<li>{_inline(it, images)}</li>" for it in items) + f"</{tag}>")
            continue
        if not stripped:
            flush()
        else:
            para.append(stripped)
        i += 1
    flush()
    return title, "\n".join(out), toc


def build(package: Path, out: Path, embed: bool = True) -> list[str]:
    images = _Images(package.parent, embed, out.parent)
    title, body, toc = render(package.read_text(encoding="utf-8"), images)
    nav = "".join(f'<a class="h{lvl}" href="#{a}">{html.escape(t)}</a>' for lvl, a, t in toc)
    page = (
        "<!doctype html><html lang=\"pt-BR\"><head><meta charset=\"utf-8\">"
        "<meta name=\"viewport\" content=\"width=device-width,initial-scale=1\">"
        f"<title>{html.escape(title or package.parent.name)}</title><style>{CSS}</style></head>"
        f"<body><nav><strong>{html.escape(title or package.parent.name)}</strong>{nav}</nav><main>{body}</main></body></html>\n"
    )
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(page, encoding="utf-8")
    return images.missing


def review(args, root: Path) -> int:
    package = Path(args.package)
    if package.is_dir():
        package = package / "package.md"
    if not package.is_absolute():
        package = root / package
    if not package.is_file():
        raise UsageError(f"package not found: {package}")
    out = Path(args.out) if args.out else package.parent.parent / f"{package.parent.name}.html"
    if not out.is_absolute():
        out = root / out
    missing = build(package, out, embed=not args.link)
    print(f"wrote {out}")
    for ref in missing:
        print(f"missing image: {ref}")
    return 1 if missing and args.strict else 0
