# Gate G4: playable vertical slice on a phone

Loaded by gf-gate for G4 only. The slice is the first proof that the Bible plays. After G4,
chapters close one by one through GC-<n>.

## Required (a failure is a BLOCKER)

- [ ] **Tests green, run now**: the whole GUT suite under `game/tests/` passes, and the AC
  matrix of the slice (`production/qa/ac/<slice>.md`, gf-autotest) is all PASS with the run
  after the newest commit touching `game/`. No test files or no runner: NOT ASSESSED.
- [ ] **Smoke of every scene**: every `.tscn` of the slice instantiates headless without
  errors (gf-qa smoke run).
- [ ] **Level bot reaches the end** of the slice, 3 deterministic runs (gf-qa).
- [ ] **No open blocker or high bug** in `production/qa/bugs/INDEX.md` (gf-bugs), and no
  unresolved regression.
- [ ] **Debug APK built and installed**: `builds/` has the APK of the checked commit and the
  gf-mobile report has device, fps and memory measured on a real phone.
- [ ] **The user played the slice on their phone.** Ask. "Not yet" is NOT ASSESSED (nobody
  played it), not a failure of the game.
- [ ] **Storyboard fidelity**: every visual delivery of the slice has its side-by-side board
  against the storyboard frame and the coherence board (gf-producer rule).

## Recommended (a failure is a CONCERN)

- [ ] At least 1 blind playtest (gf-playtester) of the slice, with its report.
- [ ] Performance within the GDD target on the device (measured, not template numbers).
- [ ] gf-continuity run after the slice integration.
- [ ] STATE.md and DECISIONS.md current; BUDGET.md has W5 to W7.
- [ ] A `GC-1` row added to STATE.md for the first chapter that enters production.
