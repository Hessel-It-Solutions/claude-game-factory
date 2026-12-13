---
name: gf-qa
description: "QA for the Godot 4 mobile game: GUT automated tests, headless smoke tests of every scene, level-run bot, playtest checklist per gate, screenshots in several aspect ratios, asset checks (palette, size, import), regression and a prioritized bug report. Use in W7 and at the end of each chapter, before any production gate, or when the user reports a bug or says \"test the game\", \"run QA\", \"check the build\"."
---

# gf-qa: quality

Quality control for the whole game: GUT suites, headless smoke tests of every scene, the level-run bot, playtest checklists per gate, screenshots in several aspect ratios, asset checks (palette, size, import), regression runs and a prioritized bug report. Part of the [game factory](https://github.com/Hessel-It-Solutions/claude-game-factory), a set of skills that make pixel-art mobile games with Godot 4.

## When to use

- Before any production gate or at the end of a chapter
- Someone reports a bug
- Running a full regression pass

Produces: `game/tests/` and reports in `production/qa/`.

Works with: gf-autotest, gf-playtester, gf-mobile, gf-bugs, gf-gate.

---

Owner of `game/tests/` and `production/qa/` (except `production/qa/bugs/`, owned by gf-bugs).
A bug found is registered through **gf-bugs** as `production/qa/bugs/BUG-NNN.md` (ID, owner,
recurrence, regression test) and the report references it by ID; gf-qa does not fix gameplay
code, only tests and test tooling. Reply to the user
in the user's language. For the AC matrix and the "how" of proving each criterion, use
gf-autotest.

## Test layers

1. **Unit (GUT)**: damage rules, cooldown, save/load, sprite importer, dialogue parsing.
   `godot --headless --path game -s addons/gut/gut_cmdln.gd -gdir=res://tests -gexit`.
2. **Scene smoke**: a script that instantiates every `.tscn` in `scenes/` for N frames in
   headless mode and fails on any error or warning in the log.
3. **Level run**: a simple bot per level (timed action sequence, real input only) that
   must reach the `LevelExit`; measures time and deaths. Skeleton in `tools/godot/bot_template.gd`.
4. **Screenshots**: captures of menus, HUD and levels in 16:9, 19.5:9 and 4:3
   (`--resolution`), saved in `production/qa/screens/<date>/`. Captures need a window and
   must be checked in that real window, not assumed (`tools/godot/capture_scene.gd`).
5. **Assets**: colors outside `docs/palette.hex` in `game/assets/sprites`, `environments`,
   `ui`; textures with a filter other than nearest; audio without loop where it should
   loop; unreferenced files; the exported APK registering only `.translation` files and
   never raw `.csv` (translation keys once showed raw on the phone).
6. **Device**: checklist with the user (the agent has no phone): installation, touch,
   perceived fps, heat, audio with headphones, interruption by call/notification, locked
   rotation.
7. **Blind playtest**: gf-playtester, after gf-autotest, before a chapter gate. Runs live in
   `production/qa/playtest/<run>/` or, in older games, `production/qa/playtest-cego/<run>/`;
   read both, and register their findings through gf-bugs.

## Regression by system

Regression is organized **by game system** (combat, movement, save, dialogue, HUD, boss_<id>,
level_<id>...), never by the round or batch that created the test. Test files follow
`test_<system>_<scenario>.gd` (rules in `templates/rules/test-standards.md`; details in
gf-autotest).

Keep a **regression manifest** in `production/qa/regression-manifest.md`: one table per
system with the test files, bots and captures that cover it, the expected PASS count, and the
BUG-NNN each regression test guards. A full regression run walks the manifest system by
system and compares PASS counts with it. A new test or bot is added to the manifest in the
same change that adds it.

```markdown
## <system>
| Test / bot | Type | Expected PASS | Guards |
|---|---|---|---|
| test_combat_hit_from_behind.gd | scene | 4 | BUG-012 |
```

## Hygiene rules

- **Count PASS lines, not only the absence of FAIL.** A run that exits early prints no
  FAIL. Compare the PASS count with the number of checks expected.
- Two Godot runs sharing a project directory or a `HOME` corrupt `.godot` and the save in
  `user://`. Parallel runs only on a copy of the project with a separate `HOME`; the
  final regression runs alone.
- Bots are deterministic: time in physics frames, per-level RNG, `BOT_SEED`. If three
  runs differ, that is a bug.
- Reject tests that only read source code. Validate a batch by running the full suite on
  the main tree, reading the whole diff, and checking that no old test or bot was changed
  to make a new batch pass.
- Green tests do not guarantee a playable level: an `Area2D` without a shape and
  z-order problems passed the suite. Run the bot and a window render before approving.
- Never trust a delegated report ("33/33 PASS", "capture done") without running it. Run the
  bot and view the captures in the main session.
- Do not run QA on a device while the machine is overloaded, and never on the user's own
  emulator or save.

## Playtest checklist (per gate)

- Does the player understand the objective in 10 s without text?
- Do the controls respond; no lost touches at the edges and corners.
- Does the first death come from a player mistake, not from illegibility?
- Are cutscenes skippable; is dialogue readable on a 6" phone.
- Are the fun metrics of GDD section 10 measured?

## Report: `production/qa/report-<date>.md`

```markdown
# QA <scope> <date>
Result: approved for gate | blocked
| BUG | Severity | Where | Steps | Expected | Got | Owner | New / recurrence / regression |
```

Every row is a BUG-NNN from gf-bugs; a finding without an ID does not go in the report.

Severity: **blocking** (crash, impossible progress, save loss), **high** (wrong mechanic,
performance below target), **medium**, **low**. A production gate opens only with no
blocking and no open high items.

## Gates

gf-qa supplies evidence; the verdict comes from **gf-gate** (checklist and PASS / CONCERNS /
FAIL / NOT ASSESSED, including the chapter gate GC-<n> between G4 and G5). Hand gf-gate the
report, the regression manifest run and the list of open BUG-NNN; do not declare a gate
approved inside gf-qa.
