# Gate G2: foundation

Loaded by gf-gate for G2 only. Approves GDD v1, narrative structure, art direction and audio
direction.

## Required (a failure is a BLOCKER)

- [ ] **`docs/01-gdd.md` v1** with real content: mechanics, touch controls, progression,
  economy (if any), enemies, initial balance numbers, and fun metrics (how a playtest will
  measure that the core loop works). Owner: gf-game-design.
- [ ] **Narrative structure** in `docs/05-script/outline.md`: acts, chapters with beats,
  main cast with arcs. Owner: gf-narrative.
- [ ] **`docs/02-art-direction.md`** with logical resolution, character and tile size,
  outline, light and shadow rules, the detail coherence rule (section 0.1), the image route and model
  chosen by A/B test (gf-imagegen), and the prompt blocks; `docs/palette.hex` exists and is non-empty.
  Owner: gf-art-direction.
- [ ] **`docs/07-audio-direction.md`** with references, instrument palette, themes per
  character or place and the SFX list. Owner: gf-audio.
- [ ] **No contradiction with the concept**: every GDD mechanic serves a pillar of
  `docs/00-concept.md`; the outline fits the concept's scope.

## Recommended (a failure is a CONCERN)

- [ ] A sprite test (draft) at game size validating the art direction in practice
  (`art/_refs/sprite-test/`).
- [ ] BUDGET.md has the W1 and W2 rows.
- [ ] Open questions of the W2 reports answered or recorded in STATE.md open items.
