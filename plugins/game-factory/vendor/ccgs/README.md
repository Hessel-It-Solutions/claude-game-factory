# Claude Code Game Studios (vendored subset)

Source: https://github.com/Donchitos/Claude-Code-Game-Studios, release 1.3.0, commit in `UPSTREAM_COMMIT`. MIT license, copied in `LICENSE`.

This folder keeps the original files the factory adapted, unchanged, so a future upstream release can be diffed against them. Nothing here is loaded by the plugin: the skills, agents and rules that the factory uses are the adapted copies outside `vendor/`.

| Original | Adapted into |
|---|---|
| skills/cut, skills/scope-check | skills/gf-cut |
| skills/gate-check | skills/gf-gate |
| skills/bug-report, skills/bug-triage, templates/bug-report.md, templates/bug-closure-record.md | skills/gf-bugs |
| skills/retrospective, skills/tech-debt, skills/milestone-review, templates/post-mortem.md, templates/risk-register-entry.md | skills/gf-retro |
| skills/balance-check, templates/difficulty-curve.md | skills/gf-balance |
| skills/regression-suite, skills/test-flakiness | skills/gf-autotest, skills/gf-qa |
| agents/godot-specialist.md, agents/godot-gdscript-specialist.md | agents/ |
| rules/*.md | templates/rules/ |
| docs/engine-reference-godot/ | read by the Godot reviewer agents |

Not adopted, and why: the upstream hooks and `project.yaml` assume a `design/`, `src/` and `assets/` layout and gdUnit4, while the factory uses `docs/`, `game/` and GUT; the epic and story pipeline duplicates waves and the acceptance matrix; `code-review`, `help` and `start` collide with Claude Code built-in commands.

To upgrade: clone the new release, `diff -r` its `.claude/skills/<name>` against `vendor/ccgs/skills/<name>`, carry the relevant changes into the adapted gf-* skill, then replace the vendored copy and `UPSTREAM_COMMIT`.
