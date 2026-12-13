# Gate G3: full Bible (unlocks production)

Loaded by gf-gate for G3 only. Once approved, production skills may run. If the user limited
G3 to a pilot, every item applies to the pilot chapters only; say the scope in the report.

## Required (a failure is a BLOCKER)

- [ ] **Cast**: a sheet in `docs/03-characters/<chr_id>.md` for every character the content
  plan uses in scope, each with an approved identity base in
  `art/characters/<chr_id>/base/` (`approved` in ASSETS.md). Owner: gf-characters.
- [ ] **World**: a sheet in `docs/04-world/<loc_id>.md` for every location in scope, with key
  art in `art/environments/<loc_id>/keyart/`, and `docs/04-world/world-map.md`. Owner: gf-world.
- [ ] **Script**: `docs/05-script/chNN.md` for every chapter in scope, with scenes and
  dialogue. Owner: gf-narrative.
- [ ] **Content plan**: `docs/08-content-plan.md` lists, per chapter in scope, levels,
  sequences, enemies and the assets each needs. Owner: gf-game-design.
- [ ] **Storyboard**: `docs/06-storyboard/<seq_id>.md` and frames in
  `art/storyboard/<seq_id>/` for every sequence in scope, including the screen flow and the
  first minute of gameplay. Owner: gf-storyboard.
- [ ] **Continuity**: `production/continuity-report.md` (gf-continuity) dated after the last
  Bible change, with no open contradiction and no orphan ID. Run `tools/gf/gf.sh check
  --scope <scope>` now and compare.
- [ ] **IDs stable**: every rename since G2 has a DECISIONS.md entry.

## Recommended (a failure is a CONCERN)

- [ ] `docs/BIBLE.md` lists every document with its status.
- [ ] Every generated asset has its `art/_prompts/<asset_id>.md`.
- [ ] A production budget estimate per chapter (credits and tokens) for W5 onward.
