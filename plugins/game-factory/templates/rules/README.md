# Project rules for the game repo

Claude Code project rules for a game made with the factory. Each file has a `paths:`
frontmatter, so Claude loads it only when it reads or edits a matching file.

| Rule | Applies to |
|---|---|
| `test-standards.md` | `game/tests/**` |
| `scene-files.md` | `game/**/*.tscn`, `game/**/*.tres` |
| `data-files.md` | `game/data/**/*.json` |
| `gameplay-code.md` | `game/scripts/gameplay/**`, `game/core/**` |
| `ui-code.md` | `game/scripts/ui/**` |

## Install

From the game root (the folder with `game/`, `docs/` and `production/`):

```bash
mkdir -p .claude/rules
cp "<plugin root>/templates/rules/"{test-standards,scene-files,data-files,gameplay-code,ui-code}.md .claude/rules/
```

Do not copy this README. Commit `.claude/rules/` with the game so every session and every
Codex brief sees the same rules. Codex does not read `.claude/rules/`: paste the relevant
rule lines into the brief's acceptance criteria.

If the game uses a different layout, edit the `paths:` globs in the copies, not here.
