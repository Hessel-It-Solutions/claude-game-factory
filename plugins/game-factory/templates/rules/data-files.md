---
paths:
  - "game/data/**/*.json"
---

# Data files (`game/data/{balance,levels,dialogue}/*.json`)

- Valid JSON, always. A broken file fails at runtime on the device, not at build time.
  Check with `python3 -m json.tool <file> > /dev/null` after editing.
- File names in `snake_case`, named after the actor or system they configure:
  `balance/jackal_alpha.json`, `balance/player.json`, `levels/lvl_ch01_02.json`.
- Keys in `snake_case` with the unit in the name when there is one: `telegraph_seconds`,
  `speed_px`, `lunge_distance_tiles`, `bite_damage_half_hearts`. A bare `speed` or `time`
  is ambiguous.
- Durations in seconds in the file; the code converts to physics frames once, at load.
- Every key has a reader. Before tuning a value, confirm the code reads it
  (`rg --glob "*.gd" '"<key>"' game/`). A key nobody reads is removed, not tuned.
- A `_source` (or `_fonte`) field may point to the GDD section. Do not keep change history
  in the file ("was 0.8 until round 10"); history goes to `production/DECISIONS.md`.
- Variants (assist mode, difficulty settings, phases) are nested blocks with the same
  key names as the base, so the same code path reads both.
- Changing a balance value goes through gf-balance: metrics and bot runs first, one value
  per sweep, a report in `production/qa/balance/`. No number changes because of a single
  blind playtest death.
- The GDD (`docs/01-gdd.md`) holds the current value and its target. When a value changes
  here, the GDD line changes in the same commit.
- Dialogue files (`data/dialogue/`) keep one id per line and every language column filled;
  a column copied from the source language is not a translation.

Correct (`balance/jackal_alpha.json`):

```json
{
  "_source": "GDD 5.1 en_jackal_alpha",
  "health": 4.0,
  "telegraph_seconds": 0.9,
  "recover_seconds": 1.2,
  "bite_damage_half_hearts": 1,
  "assist_after_deaths": { "deaths": 2, "telegraph_seconds": 1.3 }
}
```

Wrong (`balance/Alpha.json`): `{"HP": 4, "tele": 0.9, "speed": 112}` (uppercase file and
key, no unit, abbreviation).
