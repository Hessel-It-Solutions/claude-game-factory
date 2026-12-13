# Gate GP-<n>: chapter <n> plan approved

Loaded by gf-gate for the chapter plan gate only. One file serves every chapter: replace
`<n>` and `chNN` with the chapter checked (`GP-2` is `ch02`). It opens a chapter: no
production wave of chapter `<n>` (assets, integration, QA) starts while `GP-<n>` is anything
other than `approved` in STATE.md.

Why this gate exists: the user approves each chapter before it is produced, by reading one
HTML page with everything about it, instead of finding out what was built after the credits
and tokens are spent. When `GC-<n-1>` closes, the producer builds `GP-<n>` right away and
stops there, waiting for the user.

## The package

The producer writes `production/review/chNN/package.md` and builds the page with
`tools/gf/gf.sh review production/review/chNN` (output `production/review/chNN.html`, images
embedded so the file opens anywhere). The Markdown is in the user's language. Sections, in
this order:

1. **Summary**: the chapter in five lines, where it sits in the story, playtime target.
2. **What to approve**: a numbered list of the decisions the user must take (scope, boss,
   new mechanic, budget, open questions), each with the recommended option first.
3. **Plan**: levels with goal, beats and estimated playtime; new mechanics and where each is
   taught; enemies and boss with the difficulty targets from gf-balance (curve template).
4. **Storyboard**: every sequence of the chapter with its frames (`art/storyboard/<seq_id>/`)
   as images with a caption per panel (action, line, camera, transition), plus the first
   minute of the chapter and every `[GAMEPLAY: ...]` moment that changes the rules.
5. **Cast and places**: characters and locations that appear, with the approved base or key
   art image; marked NEW when they still need production.
6. **Asset list**: sprites, tiles, props, portraits, UI, music, SFX and voice, each with
   status (exists, reuse, to make), route (Codex, ElevenLabs, script) and estimated cost.
7. **Budget**: ElevenLabs credits, Claude tokens, Codex quota and the number of UX rounds
   (at most 3), with the balance before and after.
8. **Risks and cuts**: what can go wrong, and what gf-cut proposes to drop or defer if the
   budget does not fit. Content proposals from gf-rpg-review appear here marked `in`,
   `swap for X` or `later`.
9. **Carry-over from the previous chapter**: the frozen polish list and open bugs that move
   on (gf-cut, gf-bugs), so the user sees what is not done.

## Required (a failure is a BLOCKER)

- [ ] `production/review/chNN/package.md` exists with the 9 sections above, none empty.
- [ ] `production/review/chNN.html` was rebuilt after the last change to the package, and
  `gf review --strict` exits 0 (no missing image).
- [ ] Every sequence of `docs/05-script/chNN.md` has its storyboard document in
  `docs/06-storyboard/` and frames in `art/storyboard/`, and they appear in section 4.
- [ ] Every asset in section 6 has an id that matches `docs/08-content-plan.md`; anything
  new there is added to the content plan by gf-game-design before the gate.
- [ ] The budget in section 7 fits the balance in `production/BUDGET.md`, or section 8 says
  what is cut to make it fit.
- [ ] `GC-<n-1>` is approved (for chapter 1, `G4`).

## Recommended (a failure is a CONCERN)

- [ ] gf-continuity ran on the chapter after the storyboard and reports no blocking item.
- [ ] Difficulty targets come from a gf-balance report, not from estimates.
- [ ] Section 2 has at most 7 decisions; more means the plan is not ready.

## Verdict and approval

The gf-gate verdict goes to `production/gates/GP-<n>-<date>.md`. Then the producer opens the
HTML for the user (absolute `file://` link), asks the questions of section 2 with
AskUserQuestion and records the answer in STATE.md and DECISIONS.md. Approved: chapter `<n>`
production starts. Changes requested: update the package, rebuild the page, ask again.
