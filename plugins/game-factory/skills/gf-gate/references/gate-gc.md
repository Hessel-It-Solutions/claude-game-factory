# Gate GC-<n>: chapter <n> closed

Loaded by gf-gate for the chapter close gate only. One file serves every chapter: replace
`<n>` and `chNN` with the chapter checked (`GC-1` is `ch01`). Sits between G4 and G5; G5
requires every chapter's GC approved.

Why this gate exists: without an exit criterion a chapter keeps getting UX rounds forever
(one game ran 17 rounds on its first chapter). GC says when the chapter is done; what is left
goes to a frozen polish list through gf-cut.

## Required (a failure is a BLOCKER)

- [ ] **AC matrix green.** `production/qa/ac/chNN*.md` exists, every row PASS, run after the
  newest commit touching `game/`. Rerun the GUT suite now
  (`godot --headless --path game -s addons/gut/gut_cmdln.gd -gdir=res://tests -gexit`, or the
  game's documented command) and compare with the matrix. `manual` rows count only with the
  manual result written in the row; an empty `manual` row is NOT ASSESSED. Owner: gf-autotest.
- [ ] **Chapter run bot green.** The bot of every level of the chapter
  (`game/tools/bot_*.gd`) reaches the chapter end, 3 runs, same result each time (the bot is
  deterministic; variation is a timing bug). Run it now. Owner: gf-qa.
- [ ] **Blind playtest exit criterion met** (gf-playtester, reports in
  `production/qa/playtest/` or, in older games, `production/qa/playtest-cego/`):
  - at most **3 rounds of fixes** on the chapter (count the UX rounds in `production/waves/`
    and the playtest runs since the chapter entered production);
  - the last **2 testers are fresh** (never played an earlier build) and both finished the
    chapter;
  - **0 blocking and 0 high** friction points in those 2 runs;
  - **no stretch stuck for more than 5 minutes** in either run (objectives table of each
    report);
  - deaths marked [TESTER LATENCY] do not count; difficulty is not judged here (gf-balance).
  If the 3rd round ended without meeting it: FAIL, and the path is gf-cut with the user, not a
  4th round.
- [ ] **Leftover friction is in a frozen polish list.** Medium and low friction of the last
  runs are rows of an approved `production/scope/cut-chNN-<date>.md` (gf-cut), each with
  origin and date. Friction with no row and no BUG-NNN is a CONCERN.
- [ ] **No open high or blocker bugs.** `production/qa/bugs/INDEX.md` (gf-bugs) and the
  `BUG-NNN.md` files of the chapter: 0 with `severity: blocker` or `high` in `status: open`,
  and no unresolved regression. A `deferred` high bug passes only with the user's approval
  recorded in DECISIONS.md. INDEX.md regenerated after the last bug change (counts match the
  files). Owner: gf-bugs.
- [ ] **APK installed on the phone.** A debug APK built from the checked commit
  (`builds/`, gf-mobile report) and installed on the user's device. Ask the user, or check
  with `adb shell dumpsys package <package> | grep versionName` against the build. No answer
  is NOT ASSESSED. Owner: gf-mobile.
- [ ] **Continuity checked.** `production/continuity-report.md` (gf-continuity) dated after
  the last content change of the chapter, with no open contradiction or orphan ID for chNN.
  Stale or missing: NOT ASSESSED (run gf-continuity). Owner: gf-continuity.
- [ ] **Retrospective done.** `production/retros/retro-chNN-<date>.md` (gf-retro) exists with
  real content: what went wrong in the rounds and the changes carried to the next chapter.
  Owner: gf-retro.
- [ ] **STATE.md and DECISIONS.md current.** STATE.md has a `GC-<n>` row, the current wave
  and next step match the last commit (STATE.md not older than the last wave or round commit);
  DECISIONS.md records the chapter's cuts and the locked decisions of the rounds. Owner:
  gf-producer.

## Recommended (a failure is a CONCERN)

- [ ] **Budget closed.** `production/BUDGET.md` has the rows of every wave and round of the
  chapter (credits and tokens).
- [ ] **Assets registered.** Every asset the chapter uses is `approved` in
  `production/ASSETS.md`.
- [ ] **Performance on the phone.** fps and memory measured on the device by gf-mobile for the
  chapter's heaviest scene, within the GDD target. Template numbers are not measurements.

## Not this gate

gf-rpg-review proposals are not checklist items: they are scope additions and go through
gf-cut. Polish rows never block GC; they are carried to the next chapter or to G5.
