---
name: gf-balance
description: "Data-driven balancing for the Godot 4 game: reads game/data/balance/*.json and the GDD, builds the difficulty curve, computes metrics (damage per hit against player health, telegraph windows in frames against human touch reaction time, DPS, time to kill, mistakes allowed), runs a scenario bot over many seeds with novice/average/skilled player profiles to measure win rate and deaths, and proposes values. Writes production/qa/balance/<system>-<date>.md. Use when a boss, enemy or encounter feels too hard or too easy, before tuning any number in data/balance, when a blind playtest reports deaths, or when the user asks to \"balance\", \"rebalance\", \"is this boss fair?\", \"check the difficulty\"."
---

# gf-balance: numbers from data and bots, not from blind playtests

Balances a system (a boss, an enemy type, an encounter, the player's survivability) with arithmetic on the data files and a bot that plays the fight many times with human-like reaction delays. The output is a report with the measured win rate, the metrics behind it, and a proposed set of values. Part of the [game factory](https://github.com/Hessel-It-Solutions/claude-game-factory), a set of skills that make pixel-art mobile games with Godot 4.

## When to use

- A boss, enemy or encounter feels too hard or too easy
- Before changing any value in `game/data/balance/`
- A blind playtest reports deaths or "unfair" moments
- Before a chapter gate, for every boss on the critical path

Produces: `production/qa/balance/<system>-<date>.md`, `docs/09-difficulty-curve.md`, `game/tools/bot_balance_<system>.gd` (written by Codex), GUT tests that pin the fairness invariants.

Works with: gf-game-design (targets and GDD), gf-gameplay (owner of `game/data/balance/`), gf-autotest (bots and GUT), gf-playtester (reading, not numbers).

---

Reply to the user in the user's language. The report is written in the language of the game's docs.

## Why this skill exists

A first boss was rebalanced across six rounds using only blind playtests run by an agent
over adb. Each round changed several numbers at once, the GDD filled up with "was X until
round N" notes, and no round could say whether the fight got fairer or the tester just got
luckier. The agent was the wrong instrument: it decides from a screenshot, and the round
trip of screenshot, reasoning and `adb shell input tap` takes seconds. A 0.8 s telegraph is
impossible for it to dodge by reaction, so its deaths measure adb latency, not difficulty.

The rule that follows:

- **Numbers come from data and from the balance bot.** Damage, health, telegraph length,
  windows, cooldowns, assist thresholds.
- **The blind playtest only judges reading and orientation.** Did the player see the
  telegraph, understand when the boss is vulnerable, find the arena, notice the heal?
  A blind playtest death is a question for this skill ("is that attack fair?"), never an
  answer ("raise the telegraph by 0.1 s").

## Insufficient input: check before writing any report

List the inputs and mark each `FOUND` or `ABSENT`:

| Input | Path | Needed for |
|---|---|---|
| Balance data of the system | `game/data/balance/<system>.json` (and the player's) | every metric |
| Design targets | `docs/01-gdd.md` (the system's section), `docs/09-difficulty-curve.md` | judging the numbers |
| Code that reads each key | `game/scripts/gameplay/`, `game/core/` | knowing which keys are live |
| Balance bot | `game/tools/bot_balance_<system>.gd` | win rate and deaths |

A section whose input is ABSENT is written as `NOT ASSESSED: NO DATA`, naming what is
missing and who produces it. Never estimate a win rate without bot runs, and never judge a
value that has no target. `NOT ASSESSED` is a correct answer; a green report built on
nothing is the failure this prevents.

## Flow

### 1. Scope and targets

Name the system (`boss_jackal_alpha`, `enemy_jackal`, `player_survival`) and read its GDD
section. Pull out the design targets. If the GDD has none, write them into the difficulty
curve first (step 3) and get the user's approval; balancing without a target is guessing.

Default targets for a mobile action RPG with "accessible entry" philosophy, to be
overridden by the GDD:

| Encounter | Average profile, first attempt | Average profile, within 3 attempts | Novice profile with assist | Fight length (average, win) |
|---|---|---|---|---|
| Regular enemy group | 90% or more | 100% | 100% | 10 to 30 s |
| First boss of the game | 40% to 60% | 90% or more | 95% or more | 60 to 150 s |
| Mid-game boss | 30% to 50% | 80% or more | 90% or more | 90 to 180 s |

### 2. Read the data and check it is live

1. Read every file in `game/data/balance/` that the system touches, including the player's
   (health, iframes, dodge, combo damage) and any assist block.
2. For each key, grep the code for a reader (`rg --glob "*.gd" '"telegraph_seconds"' game/`).
   A key nobody reads is dead: list it, do not tune it. Tuning a dead key is how a round
   changes "the telegraph" and nothing happens in the game.
3. Compare each value with the GDD. A GDD that says health 6 while the JSON says 4 is a
   finding. The GDD keeps the **current** value and its target; the history of changes goes
   to `production/DECISIONS.md`, not inline in the GDD.

### 3. Difficulty curve

Fill `docs/09-difficulty-curve.md` from `templates/difficulty-curve.md` (in this skill's
folder) once per game, and update the row of the system being balanced. The curve states
the philosophy, the target per encounter in measurable terms (win rate per profile, length,
mistakes allowed) and where the spikes and valleys are. Every proposal in step 7 has to
hit the row for its encounter.

### 4. Static metrics

Compute these from the data before running anything. Physics runs at 60 ticks per second
unless `project.godot` says otherwise; convert every duration to frames.

**Survivability**

- `hits_to_die = ceil(player_health / damage_per_hit)` per attack type (use the game's unit:
  half hearts count as 0.5).
- `mistakes_allowed = hits_to_die - 1 + heals_in_arena * hits_restored_per_heal`.
- Incoming damage cap: with a shared bite cooldown, the most damage per second the player
  can take is `damage_per_hit / cooldown`. With iframes longer than the cooldown, the
  iframes are the cap.
- Time to die while doing nothing: `player_health / incoming_cap`. Below 10 s on a first
  boss means a single bad read cascades into a death.

**Telegraph against human reaction**

Measure from the **commit cue**, the last readable signal that says "now" (the "!" or the
aim lock), not from the start of the wind-up. A player waits for the commit cue.

- `cue_ms`: time from commit cue to the hit frame.
- Human reaction on touch: 250 ms (skilled) to 400 ms (average); 550 ms for a novice.
- Input latency touch to game: assume 80 ms on Android unless measured on the device.
- `startup_ms`: frames from the dodge press until iframes start or the body leaves the
  hitbox.
- **Late check:** `margin = cue_ms - (reaction_ms + latency_ms + startup_ms)`. Negative
  for the average profile is unfair. Under 100 ms is hard. 150 ms or more is fair for a
  first boss.
- **Early check:** a fast player who presses at `reaction_ms + latency_ms` after the cue must
  still be protected at the hit frame: `iframes_ms >= cue_ms - (250 + latency_ms + startup_ms)`, unless
  the dodge also moves the body out of the attack's path (check `dodge_distance` against
  the attack's reach and width). A long telegraph with short iframes punishes the
  players who react fastest.
- **Escape check:** if the answer is moving, not dodging, compare the player's speed times
  `cue_ms` against the distance needed to leave the hitbox.

**Damage race**

- `damage_per_window`: how many player hits fit in a vulnerability window, given the attack
  cadence in frames, summed with their damage. Apply the game's rules (for example, only
  the third combo hit knocks down).
- `windows_to_kill = ceil(boss_health / damage_per_window)`, per phase if phases have their
  own health.
- `cycle_s`: one full attack cycle (approach or circle, telegraph, attack, recover).
- `ttk_min = windows_to_kill * cycle_s + phase_transitions_s`. This is the perfect-play
  length. The bot gives the real one.
- Player DPS for normal enemies: `damage_per_hit * hits_per_second`, and
  `ttk = enemy_health / player_dps`, against the enemy's own time to kill the player.

Run every metric again with the assist block applied. Assist must change the late check
margin and `mistakes_allowed`, not only the boss's health.

### 5. Balance bot

The balance bot is a different tool from the AC bot of gf-autotest. The AC bot proves a
route can be finished. The balance bot imitates a human with limited reaction and makes
mistakes on purpose.

Codex writes `game/tools/bot_balance_<system>.gd` from `tools/godot/bot_template.gd` with
a brief (see gf-producer, "Who does what"); Claude reviews the diff (the
`godot-gdscript-specialist` agent helps) and runs it. Acceptance criteria for the brief:

1. Real input only (`Input.action_press`, `Input.parse_input_event`), like every bot.
2. The bot perceives only what is on screen: it reacts to the boss's telegraph state or
   signal, never to the hit frame in advance or to hidden state such as the next attack.
3. Every reaction is delayed by a reaction time sampled from the profile with `BOT_SEED`,
   counted in physics frames, plus the input latency.
4. Profiles from `BOT_PROFILE`:

   | Profile | Reaction ms | Latency ms | Wrong action rate | Aim error | Uses a window |
   |---|---|---|---|---|---|
   | novice | 400 to 550 | 100 | 15% | 12 degrees | 50% |
   | average | 300 to 400 | 80 | 8% | 8 degrees | 70% |
   | skilled | 220 to 300 | 60 | 2% | 3 degrees | 95% |

   These are starting assumptions. Replace them when there is a measurement from a real
   device or a real player.
5. One run is one session: the bot retries after each death, as the game allows, until it
   wins or reaches `BOT_MAX_ATTEMPTS` (default 6), so assist triggers exactly as in the
   game.
6. It prints one machine-readable line per run:
   `BALANCE system=<id> profile=average seed=7 result=win attempts=2 deaths=1 time_s=96.4 hits_taken=4 windows_used=5 assist=0`
7. Same seed and profile give the same line on two runs.

Before trusting it, prove the bot measures something: a `perfect` profile (0 ms reaction,
no mistakes) must win close to 100%, and a `no_dodge` profile must lose. If both pass the
fight, the bot is not exercising the attack.

Run it headless, many seeds, one process per run:

```bash
cd game
for p in novice average skilled; do for s in $(seq 1 30); do
  BOT_PROFILE=$p BOT_SEED=$s HOME="$PWD/.godot_home" \
    godot --headless --fixed-fps 60 --path . -s tools/bot_balance_<system>.gd 2>/dev/null | grep '^BALANCE'
done; done > /tmp/balance_<system>.txt

awk '{for(i=2;i<=NF;i++){split($i,kv,"=");v[kv[1]]=kv[2]}
      p=v["profile"]; n[p]++; if(v["result"]=="win"){w[p]++; if(v["attempts"]==1) f[p]++; t[p]+=v["time_s"]}
      d[p]+=v["deaths"]}
     END{for(p in n) printf "%s runs=%d first_try=%.0f%% win=%.0f%% deaths_avg=%.2f win_time_avg=%.1fs\n",
       p,n[p],100*f[p]/n[p],100*w[p]/n[p],d[p]/n[p],(w[p]?t[p]/w[p]:0)}' /tmp/balance_<system>.txt
```

30 seeds per profile is the minimum; with 30 runs a 50% win rate has a margin of about
18 points, so do not chase differences smaller than that. Parallel runs only on APFS
clones (`cp -c -R game /tmp/bal_<n>`) each with its own `HOME`, as gf-autotest says.

### 6. Read the results

Put the static metrics next to the bot numbers. They should agree: if the late check
margin is negative for the average profile and the average bot still wins 80%, the bot is
reading something it should not. If the margins are fine and the bot loses, look at what
kills it (`hits_taken` by attack type) before touching any number.

### 7. Propose values

- Change **one parameter per sweep**. Pick the parameter the metrics point at (a negative
  margin points at the telegraph or the iframes, not at the boss's health).
- Sweep three to five candidate values, each in its own clone with the JSON edited, and
  run the same seeds and profiles in each. Pick the value that puts the encounter inside
  its difficulty curve row.
- Prefer giving the player more room (longer commit cue, more iframes, a heal in the
  arena) over making the boss weaker; the second makes the fight shorter, not fairer.
- The report proposes; the user approves. The JSON change goes through gf-gameplay (owner
  of `game/data/balance/`): one line per value in the report, and a decision entry in
  `production/DECISIONS.md`. The GDD gets the new current value without history.

### 8. Pin the result

Each fairness rule that the balance relies on becomes a GUT test that reads the real JSON
and the real player data, named after the system (see the `test-standards` rule):
`game/tests/test_boss_jackal_alpha_telegraph.gd` with
`test_commit_cue_covers_average_reaction`, `test_iframes_cover_early_dodge`,
`test_assist_widens_margin`. A later data change that breaks fairness then fails in CI
instead of in a playtest. Break the value once to see the test go red.

### 9. Then, and only then, the blind playtest

Send gf-playtester with questions about reading: did the tester notice the commit cue,
understand the vulnerability window, find the heal, know why they died. Its deaths go back
to step 4 as questions. Remember the tester's latency: anything that needs a reaction
under about 2 s is beyond an adb agent, so its failure there says nothing about a human.

## Report

`production/qa/balance/<system>-<YYYY-MM-DD>.md`:

```markdown
# Balance: <system> (<date>)

Verdict: HEALTHY | CONCERNS | CRITICAL | NOT ASSESSED
Curve row: <encounter> in docs/09-difficulty-curve.md (target: <targets>)

## Inputs
| Input | Path | Status |

## Live keys
| Key | Value | Read by | GDD says | Note |

## Static metrics (normal / assist)
| Metric | Normal | Assist | Target | Status |
| hits_to_die | | | | |
| mistakes_allowed | | | | |
| commit cue (ms / frames) | | | | |
| late margin, average profile (ms) | | | | |
| early check (iframes vs cue) | | | | |
| windows_to_kill | | | | |
| ttk_min (s) | | | | |

## Bot runs
Bot: game/tools/bot_balance_<system>.gd @ <commit>; seeds 1..30; sanity: perfect <x>%, no_dodge <y>%
| Profile | Runs | First try | Win within max | Deaths avg | Win time avg | Top damage source |

## Findings
| # | Finding | Evidence | Severity |

## Proposal
| Key | Current | Proposed | Sweep result (average first try / novice assist) | Why |

## Tests to add
- game/tests/test_<system>_<scenario>.gd :: test_<rule>

## Questions for the blind playtest (reading only)
- 
```

Verdict, first match wins: **CRITICAL** when the average profile's late margin is negative
on a critical-path attack, a profile cannot finish within the maximum attempts, or assist
does not change the outcome; **CONCERNS** when a value is outside its target and a sweep can
fix it; **NOT ASSESSED** when a required input is missing or a value has no target;
**HEALTHY** when every live value was judged against a target and the bot numbers sit inside
the curve row.

## Anti-patterns

- Tuning from a single death report, from one tester, or from one bot seed.
- Changing several values in one round. Nobody can tell afterwards which one mattered.
- Raising boss health to make a fight "last longer" without checking time to kill and
  mistakes allowed.
- Shortening a telegraph without the early check: the fast players start dodging too soon.
- Balancing the normal mode and forgetting the assist block, or the reverse.
- Tests and reports named after the round (`test_ux_r14a.gd`, "round 15"). Name them after
  the system and the rule, so the next person finds them.
- Editing the balance bot so the numbers come out right. If the bot changes, rerun the
  baseline values with the new bot before comparing.
