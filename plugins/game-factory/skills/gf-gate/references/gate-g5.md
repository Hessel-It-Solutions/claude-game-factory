# Gate G5: full content (beta)

Loaded by gf-gate for G5 only. The whole game is playable from start to end.

## Required (a failure is a BLOCKER)

- [ ] **Every chapter closed**: STATE.md has a `GC-<n>` row for every chapter of
  `docs/08-content-plan.md`, each `approved`. Read the latest
  `production/gates/GC-<n>-*.md` of each; a missing GC run is NOT ASSESSED for that chapter.
- [ ] **Content plan delivered or cut**: every item of `docs/08-content-plan.md` is built or
  has an approved cut or deferral in `production/scope/` and DECISIONS.md (gf-cut). An item
  neither built nor cut is a blocker.
- [ ] **Whole-game tests green, run now**: full GUT suite and the bot of every level.
- [ ] **End to end**: a run (bot chained across chapters, or a resume-save chain) goes from
  the title to the ending, and a save made in each chapter loads.
- [ ] **No open blocker or high bug** in the whole register (gf-bugs), no unresolved
  regression.
- [ ] **Release-candidate-grade APK** of the checked commit installed on the user's phone,
  with fps and memory measured on the heaviest scene of every chapter (gf-mobile).

## Recommended (a failure is a CONCERN)

- [ ] Open polish rows of every `production/scope/cut-*.md`: count them; more than the user's
  accepted limit is a concern.
- [ ] A blind playtest of the full game, or of each chapter's start from a resume save.
- [ ] gf-continuity over the whole game; gf-retro of the last chapter.
- [ ] Every asset in the game `approved` in ASSETS.md; no `draft` in `game/assets/`.
- [ ] BUDGET.md complete for every wave and round.
