---
name: gf-bugs
description: "Bug register of the game with stable IDs: one file per bug in production/qa/bugs/BUG-NNN.md plus an INDEX.md. Triages a blind playtest diary, a triage file or a user report, deduplicates against existing bugs, counts recurrences, reopens fixed bugs as REGRESSIONS, points out hot spots per system, and closes a bug only with a fix commit and a GUT regression test that failed before the fix. Use when the user reports a bug, after gf-playtester or gf-qa delivers findings, when asking \"is this the same bug as before?\", \"which bugs are open?\", \"close BUG-012\", or before a chapter gate."
---

# gf-bugs: the bug register

Turns findings into bugs with an ID that survives across rounds. Each bug is one file with a small frontmatter, and an index lists them all. A finding that comes back is the same bug with one more occurrence, not a new line in this round's notes. Part of the [game factory](https://github.com/Hessel-It-Solutions/claude-game-factory), a set of skills that make pixel-art mobile games with Godot 4.

## When to use

- After a blind playtest (gf-playtester) or a QA pass (gf-qa) produced findings
- The user reports a bug in plain words
- Checking whether a finding already happened before, or what is still open
- Closing a bug after a fix, or before a chapter gate (no open blocker or high)

Produces: `production/qa/bugs/BUG-NNN.md` and `production/qa/bugs/INDEX.md`.

Works with: gf-playtester, gf-qa, gf-autotest, gf-retro, gf-producer.

---

Owner of `production/qa/bugs/` (a subfolder of gf-qa's `production/qa/`). It does not fix
code: the fix goes to the skill that owns the file (gf-gameplay, gf-levels, gf-ui and so
on, per the ownership table in gf-producer). Reply to the user in the user's language; bug
files follow the language of the game's production docs.

## Why a register

Without IDs, findings live in one triage file per round. Recurrence only shows up in prose
("again", "de novo"), nobody can count how many rounds a bug survived, and a fix that
broke later is read as a new bug instead of a regression. The register fixes that: one ID
per bug for the whole life of the game, a counter of occurrences, and a status that only
moves with evidence.

## Layout

```text
production/qa/bugs/
  INDEX.md        table of every bug, grouped by status, plus hot spots
  BUG-001.md      one file per bug (template: templates/bug.md)
  BUG-002.md
```

IDs are sequential, three digits, never reused. A bug merged into another keeps its file
with `status: wontfix` and a line "Duplicate of BUG-NNN" in the body. Templates live next
to this skill, in `templates/bug.md` and `templates/INDEX.md`; copy them on first use.

## Frontmatter

```yaml
id: BUG-014
title: Guide arrow points through walls in the village
severity: high            # blocker | high | medium | low
status: open              # open | fixed | verified | wontfix | deferred
system: guide-arrow       # short, stable tag; see "Systems"
found_in: 2026-10-23_cap1_r17b   # playtest run or round where it was first reported
first_seen: 2026-10-23
last_seen: 2026-10-23
occurrences: 1            # number of distinct runs or reports that showed it
fixed_in:                 # commit sha of the fix (empty while open)
regression_test:          # GUT path, e.g. game/tests/test_guide_arrow.gd::test_village_route
```

Severity (same scale as gf-qa):

- **blocker**: crash, impossible progress, save loss, soft lock.
- **high**: wrong mechanic, a player stuck more than ~10 minutes, performance below target.
- **medium**: confusing but recoverable, wrong text that misleads.
- **low**: cosmetic, typo, a reading that does not cost time.

Status:

- **open**: reproduced or reported, not fixed.
- **fixed**: fix committed and the regression test passes. Not yet seen in a real run.
- **verified**: a later playtest or device run went through the same spot without the bug.
- **wontfix**: by design, duplicate, or not worth it (reason in the body, and a
  DECISIONS.md entry when it is a design call).
- **deferred**: real, accepted for now, with the chapter or round where it comes back.

## Systems

`system` is the hot spot key, so it must be stable. Use short tags taken from the game's
code layout, for example `player`, `combat`, `sling`, `guide-arrow`, `hud`, `dialogue`,
`camera`, `collision`, `save`, `i18n`, `level:<lvl_id>`, `boss:<id>`, `perf`, `audio`.
Reuse an existing tag before inventing one; the INDEX lists the tags in use.

## Triage: from findings to bugs

Input, one of:

- a blind playtest run: `production/qa/playtest/<run>/` or, in older games,
  `production/qa/playtest-cego/<run>/`, with the diary (`diario.md` or `diary.md`), the
  report and, when it exists, the triage file (`triagem_rNN.md`) with causes and `file:line`;
- a gf-qa report (`production/qa/report-<date>.md`);
- a user report in plain words.

Steps:

1. **Read the INDEX first**, then only the bug files of the systems the findings touch. Do
   not reread every bug file.
2. **Extract findings.** One finding per distinct symptom. Keep the evidence pointer
   (screenshot number, diary time, triage row) and, when the triage gave one, the cause
   with `file:line`.
3. **Deduplicate.** A finding matches an existing bug when the symptom is the same in the
   same place, or the cause is the same `file:line` or mechanism. Same symptom with a
   different cause is a new bug that links the old one ("Related: BUG-NNN"). When in
   doubt, say so in the triage summary and let the main session decide; do not merge
   silently.
4. **Recurrence.** On a match: `occurrences += 1`, `last_seen` = date of the run, and a
   line in the bug's "Occurrences" section (run, evidence, what changed).
5. **Regression.** A match on a bug with status `fixed` or `verified` is a **REGRESSION**:
   set `status: open`, keep `fixed_in` in the history line ("fixed in `abc123`, back in
   r18a"), raise the severity one step when the fix had been verified, and list it at the
   top of the triage summary under "Regressions". A regression means the regression test
   did not cover the real case: the reopened bug needs a new or stronger test, and that
   goes into the bug body.
6. **New bugs.** Next free ID, template `templates/bug.md`, `occurrences: 1`,
   `first_seen = last_seen` = date of the run, `found_in` = run folder or round name.
7. **Update INDEX.md** (see below) and write the triage summary.

Triage summary, at the end of the reply and, for a playtest run, appended to that run's
folder as `bugs_triage.md`:

```markdown
## Bug triage: <run or source>, <date>
Regressions: BUG-007 (fixed in abc123, back), ...
New: BUG-021 (high, sling), BUG-022 (low, i18n)
Recurring: BUG-014 (3rd occurrence), BUG-015 (2nd)
Unclear matches: <finding> could be BUG-009 or new, because ...
Hot spots: guide-arrow 4 open (2 high), hud 3 open
```

## Hot spots

After each triage, count open bugs (open + deferred) per `system`, weighted by severity
(blocker 8, high 4, medium 2, low 1) and by occurrences. Any system with weight 10 or
more, or with a regression, is a hot spot. Hot spots go in the INDEX and in the triage
summary, with a suggestion: a focused test round (gf-autotest), a refactor entry in
`production/tech-debt.md` (gf-retro), or a design review (gf-game-design, gf-rpg-review).
Three or more bugs in the same script usually mean the script is too big; tell gf-retro.

## Closing a bug

A bug moves to `fixed` only with both:

1. **`fixed_in`**: the commit sha that contains the fix, already on the branch.
2. **`regression_test`**: a GUT test path (and test name) that **failed before the fix and
   passes after it**. Prove it: run the test on the parent commit (`git stash` is shared
   between worktrees, so use a temporary worktree or an APFS clone of `game/`) and on the
   fix commit, and paste both results (FAIL then PASS, with the PASS count) into the bug's
   "Fix" section. A test written after the fix that never failed proves nothing.

Test names describe behavior, not the round: `test_guide_arrow_village_route`, not
`test_ux_r17`. A test named after a round is tech debt for gf-retro.

When a bug cannot be covered by GUT (pure visual reading, device-only, audio), record why
in the "Fix" section and name the manual or capture check that replaces it (gf-autotest
capture, device checklist item). That is the only exception, and it is marked
`regression_test: manual: <what>`.

`fixed` becomes `verified` only after a later real run (blind playtest, device test or the
level bot) passes through the same spot without the bug. Write the run in "Occurrences" as
"not reproduced in <run>".

## INDEX.md

Shape in `templates/INDEX.md`. Regenerate it from the frontmatter of the bug files after
every change; never edit counts by hand. Sections: counters by status and severity,
regressions, open by severity, hot spots, deferred (with when they come back), and the
recent closures. Keep it short: verified and wontfix bugs older than the current chapter
are listed only by ID and title in a collapsed "Archive" line.

## Gate rule

A chapter gate (G4, G5) opens only with no `blocker` and no `high` in `open`, and with no
unresolved regression. `deferred` high bugs need the user's explicit approval, recorded in
DECISIONS.md.

## Rules

- One bug, one file, one ID for the life of the game.
- Never delete a bug file. Duplicates become `wontfix` with a pointer.
- The status moves only with evidence: commit and failing-then-passing test for `fixed`, a
  real run for `verified`.
- A recurrence is never a new bug. A recurrence after a fix is a regression and is
  reported first.
- gf-bugs writes only under `production/qa/bugs/` and the `bugs_triage.md` of a playtest
  run. Requests to fix code go to the owning skill in the reply.
