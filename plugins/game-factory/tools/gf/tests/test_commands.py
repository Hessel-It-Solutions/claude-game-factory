import tempfile
import unittest
from pathlib import Path

from helpers import run_gf


class CommandCoverage(unittest.TestCase):
    def test_every_command_has_entrypoint(self):
        commands = ["post", "validate", "cut", "board", "codex", "assets", "budget", "state", "check", "context", "review"]
        with tempfile.TemporaryDirectory() as td:
            for command in commands:
                result = run_gf(Path(td), command, "--help")
                self.assertEqual(result.returncode, 0, command)
                self.assertIn("usage:", result.stdout.lower(), command)


class ReviewCommand(unittest.TestCase):
    def test_builds_html_with_embedded_image_toc_and_missing_report(self):
        from PIL import Image
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            (root / "production").mkdir()
            (root / "production" / "STATE.md").write_text("# Production state: T\n")
            art = root / "art" / "storyboard"
            art.mkdir(parents=True)
            Image.new("RGB", (4, 4), (255, 0, 0)).save(art / "p01.png")
            pkg = root / "production" / "review" / "ch02"
            pkg.mkdir(parents=True)
            (pkg / "package.md").write_text(
                "# Ch02 plan\n\n## Storyboard\n\n![p01](../../../art/storyboard/p01.png \"Panel 1\")\n\n"
                "## Budget\n\n| Item | Credits |\n|---|---|\n| SFX | **40** |\n\n- one\n- two `code`\n\n![gone](nope.png)\n"
            )
            result = run_gf(root, "review", "production/review/ch02")
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("missing image: nope.png", result.stdout)
            page = (root / "production" / "review" / "ch02.html").read_text()
            self.assertIn("<title>Ch02 plan</title>", page)
            self.assertIn('href="#storyboard"', page)
            self.assertIn("data:image/png;base64,", page)
            self.assertIn("<td><strong>40</strong></td>", page)
            self.assertIn("<code>code</code>", page)
            self.assertEqual(run_gf(root, "review", "production/review/ch02", "--strict").returncode, 1)
            linked = run_gf(root, "review", "production/review/ch02", "--link", "--out", "production/review/l.html")
            self.assertEqual(linked.returncode, 0, linked.stderr)
            self.assertIn('src="../../art/storyboard/p01.png"', (root / "production" / "review" / "l.html").read_text())


if __name__ == "__main__":
    unittest.main()
