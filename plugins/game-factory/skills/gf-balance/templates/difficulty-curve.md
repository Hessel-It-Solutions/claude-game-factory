# Difficulty curve: [Game title]

> Copy to `docs/09-difficulty-curve.md`. Owner: gf-balance, with the targets approved by the
> user. Inputs: `docs/00-concept.md` (public, pillars), `docs/01-gdd.md` (systems),
> `docs/08-content-plan.md` (chapters and encounters).
> Status: Draft | Approved
> Last updated: [date]

Every number here is a **target** that the balance bot can measure. The current values live
in `game/data/balance/*.json`; the measurements live in `production/qa/balance/`. Do not
copy history into this file: changes and their reasons go to `production/DECISIONS.md`.

---

## 1. Philosophy

[One paragraph. Pick one and say it plainly:

1. **Challenge is the product**: failing is expected and overcoming it is the reward.
2. **Accessible entry, optional depth**: most players finish the critical path; challenge
   is opt-in (secrets, optional bosses, harder settings).
3. **Difficulty follows the story**: the player feels capable at story resolutions and
   threatened at story crises.
4. **Relaxed**: challenge is present but never the focus; failure is rare and gentle.

Then one sentence each: how long may a player stay frustrated before the game intervenes
(attempts or minutes), and what does a death cost (progress lost, time to retry).]

Mobile constraints that apply to every row: touch input has no tactile feedback, the thumb
covers part of the screen, sessions are short (3 to 10 minutes), and the device adds input
latency. Reaction budgets below already include them.

---

## 2. Player profiles

The bot profiles the targets refer to. Replace the defaults with device or player
measurements when they exist, and write down where each number came from.

| Profile | Reaction (ms) | Input latency (ms) | Wrong action rate | Aim error | Uses a vulnerability window | Source |
|---|---|---|---|---|---|---|
| novice | 400 to 550 | 100 | 15% | 12 degrees | 50% | default assumption |
| average | 300 to 400 | 80 | 8% | 8 degrees | 70% | default assumption |
| skilled | 220 to 300 | 60 | 2% | 3 degrees | 95% | default assumption |

---

## 3. Difficulty axes

| Axis | What it means in this game | Systems | Can the player reduce it? |
|---|---|---|---|
| Execution | [timing and precision, e.g. "dodge a lunge after a 0.9 s cue"] | [combat, movement] | [practice, assist] |
| Knowledge | [cost of not knowing, e.g. "the boss is only hurt after a lunge"] | [enemy design, hints] | [hints, the fight teaches it] |
| Resources | [scarcity, e.g. "stones and bread in the arena"] | [pickups, economy] | [exploration] |
| Time pressure | [real-time decisions, e.g. "called jackals while the boss circles"] | [AI, spawns] | [assist] |
| Orientation | [finding the way and the goal] | [level design, UI] | [map, signposting] |

---

## 4. Curve per chapter

Difficulty 1 to 10 is relative to this game. "New systems" lists only systems introduced
for the first time in that chapter.

| Chapter | Length | Difficulty (1 to 10) | Main axis | New systems | Target player state |
|---|---|---|---|---|---|
| [1] | [40 min] | [2 to 4] | [knowledge] | [move, staff, dodge, sling] | [safe, curious, first real threat at the boss] |
| [2] | | | | | |

---

## 5. Encounter targets

One row per boss and per encounter on the critical path. gf-balance judges the bot runs
against this table.

| Encounter | Chapter | Type | Average first try | Average within 3 attempts | Novice with assist | Fight length (average win) | Mistakes allowed (min) | Late margin, average (min ms) |
|---|---|---|---|---|---|---|---|---|
| [boss_jackal_alpha] | [1] | [spike] | [40% to 60%] | [90% or more] | [95% or more] | [60 to 150 s] | [3] | [150] |
| [enemy group, ravine] | [1] | [regular] | [90% or more] | [100%] | [100%] | [10 to 30 s] | [4] | [200] |

---

## 6. Onboarding

### Mechanic introduction order

Introduce one new mechanic per encounter, first without risk, then with low risk, and only
later combined with others.

| Mechanic | Introduced at | How | Stakes at introduction | First hard test |
|---|---|---|---|---|
| [move] | [first 30 s] | [environment] | [none] | [n/a] |
| [dodge] | [first enemy] | [prompt + safe enemy] | [low] | [boss lunge] |

### First failure

[Where can the player first fail? What does the death screen or the retry teach? How long
from death to playing again (target under 10 s on mobile)? What is lost?]

### First competence moment

[The exact beat where the player's plan first works (for example, the first dodge followed
by a hit in the opening). It must happen before the first boss.]

---

## 7. Spikes and valleys

| Name | Where | Type | Purpose | Recovery after it |
|---|---|---|---|---|
| [First boss] | [end of chapter 1] | [spike] | [tests dodge + window reading] | [cutscene, heal, new item] |
| [Village] | [start of chapter 2] | [valley] | [breathing room, story] | [n/a] |

---

## 8. Assist and accessibility

| Adjustment | Trigger | What it changes (data keys) | Effect on the metrics |
|---|---|---|---|
| [assist after deaths] | [2 deaths on the same boss] | [`assist_after_deaths` block] | [late margin +X ms, mistakes allowed +Y] |
| [reduce motion] | [settings] | [screen shake, flashes] | [none on balance] |

What never changes, and why:

| Fixed element | Reason |
|---|---|
| | |

---

## 9. Cross-system interactions

| System A | System B | Combined effect | Intended? | Mitigation |
|---|---|---|---|---|
| [boss lunge] | [called pack] | [two threats at once overload the late margin] | [partial] | [shared bite cooldown] |

---

## 10. Validation

- [ ] Every row of section 5 has a balance report in `production/qa/balance/` with bot runs.
- [ ] Every critical-path attack has a positive late margin for the average profile.
- [ ] Assist improves the late margin and the mistakes allowed, not only the boss's health.
- [ ] Fairness rules are pinned by GUT tests named after the system.
- [ ] The blind playtest found no reading problem (cue not seen, window not understood) on
      the bosses of the chapter.
