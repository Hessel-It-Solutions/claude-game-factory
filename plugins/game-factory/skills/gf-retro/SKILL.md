---
name: gf-retro
description: "Retrospective of the game production: what worked, what did not, real cost per round (ElevenLabs credits, Claude tokens, Codex tokens) appended to production/BUDGET.md, rounds spent vs planned, bugs opened, closed and reopened (from gf-bugs), a technical debt register in production/tech-debt.md (oversized .gd scripts, tests named after rounds), actions with an owner skill and a date, and state hygiene (STATE.md, DECISIONS.md and SESSION_HANDOFF.md checked against git log, handoff trimmed). Use when a chapter closes, every 3 rounds of fixes, when the user asks \"retro\", \"what did this chapter cost?\", \"is STATE.md up to date?\", \"the handoff is too long\", or \"register the tech debt\"."
---

# gf-retro: look back, pay the debts, clean the state

Closes a stretch of work the way a studio does a post-mortem. It measures what the stretch really cost, compares it with the plan, reads the bug register, records the technical debt that piled up, and turns all of it into a few actions with an owner and a date. It also brings the production state files back in line with the git history and keeps the session handoff short. Part of the [game factory](https://github.com/Hessel-It-Solutions/claude-game-factory), a set of skills that make pixel-art mobile games with Godot 4.

## When to use

- A chapter closes (before or right after its gate)
- Every 3 rounds of playtest and fixes, even mid-chapter
- STATE.md or the handoff look stale or too long
- The user asks what a chapter or a round cost, or wants the tech debt written down

Produces: `production/retros/retro-<scope>-<date>.md`, `production/tech-debt.md`, rows in `production/BUDGET.md`, and proposed edits to STATE.md, DECISIONS.md and SESSION_HANDOFF.md.

Works with: gf-producer, gf-bugs, gf-qa, gf-playtester, gf-godot-core.

---

Owner of `production/retros/` and `production/tech-debt.md`. It appends rows to
`production/BUDGET.md` with the producer's format. STATE.md and DECISIONS.md belong to
gf-producer: gf-retro **proposes** the corrections as a diff in the retro and applies them
only when the main session (as producer) or the user accepts. It changes no code. Reply to
the user in the user's language; the retro file follows the language of the production
docs. Template: `templates/retro.md` next to this skill.

## Why

In a real game of the factory, after 18 rounds of playtest and fixes: STATE.md was ten
rounds behind the git log, the handoff had grown to 281 lines, one round spent about
2.5 M tokens and nobody had written it down, and gameplay scripts had passed 1,900 lines
with tests named `test_ux_r7`, `test_ux_r12`. Each of these was cheap to fix when it
started and expensive later. The retro is the fixed moment where someone looks.

## Scope and cadence

- `<scope>` is `ch01`, `ch01-r16-r18` (a block of rounds) or `w8` (a wave).
- Chapter close: always. Mid-chapter: every 3 rounds of fixes, or sooner when a round
  costs more than twice the previous one.
- The retro covers the period since the last retro in `production/retros/` (or since the
  start of the chapter). It does not redo older periods.

## Inputs (read in this order, only what is needed)

1. The last retro in `production/retros/`, for the actions that were promised.
2. `git log --oneline <last-retro-commit>..HEAD` and `git log --stat` for size of change.
3. `production/STATE.md`, `production/DECISIONS.md` (only entries since the last retro),
   `production/SESSION_HANDOFF.md`, `production/BUDGET.md`.
4. Wave plans and reports in `production/waves/` for the period (planned rounds, estimates).
5. `production/qa/bugs/INDEX.md` from gf-bugs (not every bug file).
6. Playtest runs of the period, in `production/qa/playtest/<run>/` or, in older games,
   `production/qa/playtest-cego/<run>/`: only the report or summary of each run, not the diaries.

## Steps

### 1. Cost per round

For every round or wave in the period, find the real numbers and append one row to
`production/BUDGET.md` per round that has no row yet. Keep the producer's columns; ElevenLabs
(Runway in games started before the switch) goes in the credit columns, Claude and Codex tokens go in `notes`:

```markdown
| ch01 r17b | 2853 | 0 | 0 | 2853 | Claude ~1.9M tokens (main ~1.2M, subagents ~0.7M); Codex ~420k tokens; blind playtest (fable) ~380k |
```

Sources:

- **ElevenLabs**: balance before and after (MCP account tool or dashboard, see gf-producer), or
  the sum of `art/_prompts/` and `audio/_prompts/` costs.
- **Claude**: session token usage from the cost report or `/cost` of the sessions of that
  round; subagent totals from their completion notices. Mark estimates with `~`.
- **Codex**: token counts printed by `codex exec` runs (keep the `-o` output files) or the
  batch reports.

Unknown is a valid value: write `unknown` and add an action to record it next time. Never
invent a number. Flag any round above 2x the median of the period and explain what drove
it (a long blind playtest, Codex retries, an Opus diagnosis, context re-reads).

### 2. Rounds and plan

Rounds spent vs planned (from the wave plans), gates passed, and the slip with its main
cause. A round with no measurable result (no closed bug, no gate step) is listed by name.

### 3. Bugs

From gf-bugs' INDEX: bugs opened, closed (`fixed`, `verified`), reopened (regressions),
deferred in the period; open count by severity at the end; hot spots. Every regression
becomes a line in "What did not work" with its cause (test did not cover the real case,
fix in the wrong layer, and so on). If the register does not exist yet, say so and add an
action for gf-bugs to seed it from the triage files of the period.

### 4. Technical debt

Scan and update `production/tech-debt.md` (create it from the shape below if missing).
Mechanical checks first:

```bash
# scripts above ~800 lines (outside addons)
find game -name '*.gd' -not -path '*/addons/*' -exec wc -l {} + | sort -rn | awk '$1 > 800'
# tests named after a round or wave instead of a behavior
find game/tests \( -name 'test_*_r[0-9]*.gd' -o -name 'test_*_w[0-9]*.gd' \) | sort
# TODO/FIXME/HACK left in game code
grep -rn -E 'TODO|FIXME|HACK' game --include='*.gd' --exclude-dir=addons | wc -l
```

Also look for: one level script inheriting from another level's script to reuse code,
the same constant or text in several files, magic numbers that the GDD balances, flags
named after rounds (`UX_R7D_*`), and test helpers copied between test files.

Register format, one row per debt, matched by file and kind (update the row instead of
adding a duplicate; mark rows whose pattern is gone as `paid <date>`):

```markdown
| ID | File | Size | Kind | Why it exists | Interest (cost of waiting) | Pay when | Owner | Status |
|---|---|---|---|---|---|---|---|---|
| TD-004 | game/scripts/ui/hud.gd | 1,912 lines | god script | every UX round added a branch | each HUD bug touches 3 unrelated features; 3 of the last 5 regressions were here | before ch02 integration | gf-ui | open |
```

"Interest" is concrete: bugs or regressions in that file, rounds that touched it, review
time, tokens spent re-reading it. "Pay when" is an event (before chapter N, the next time
the file is touched, before G5), not "someday". Debt without interest is not worth a row.

### 5. What worked, what did not

Short bullets, each with evidence (a commit, a bug ID, a number). No praise and no blame:
describe the process. Look in particular at: playtest to fix latency, Codex batches that
came back partial, tests that were green while the build was broken, art that had to be
redone, estimates that missed.

### 6. Actions

At most 7. Each has an owner skill (`gf-*`), a due event or date, and a check that proves
it was done. Carry over unfinished actions from the previous retro first, marked
"carried"; an action carried twice is either done now, dropped with a reason, or raised to
the user.

### 7. State hygiene

Compare the state files with the git log and the handoff:

- **STATE.md**: does `Current wave`, `Next step` and the gate table match the last commits
  and the last approvals? List each stale line with the commit that contradicts it and the
  proposed text.
- **DECISIONS.md**: is every decision that commits or the handoff mention ("we decided",
  a design change, a dropped feature) recorded with date and reason? List missing entries
  ready to append.
- **SESSION_HANDOFF.md**: ceiling of about **120 lines**. Keep only what the next session
  needs: where we stopped, uncommitted work, running processes, the next steps and live
  gotchas. Move closed rounds, solved gotchas and history to
  `production/retros/handoff-archive-<date>.md` and leave a one-line pointer. Lessons that
  stay true for the whole game go to DECISIONS.md or to the owning skill's notes, not to the
  handoff.

Write the proposals in the retro ("State hygiene" section) as small diffs. Apply them when
accepted; the handoff trim can be applied directly when the archive file keeps every line
that was removed.

## Output

`production/retros/retro-<scope>-<date>.md` from `templates/retro.md`. Then reply with at
most 10 lines: total cost of the period, rounds vs plan, bugs (open, closed, reopened),
the top debt, the actions, and which state files were out of date.

## Rules

- Numbers come from a source (BUDGET.md, `whoami`, codex output, cost report, git). An
  estimate is marked `~` and an unknown says `unknown`.
- Read summaries, not raw material: INDEX instead of every bug, run reports instead of
  diaries, `git log --stat` instead of full diffs. A retro must cost a small fraction of
  the rounds it reviews; use a `sonnet` subagent for the mechanical scans.
- Every action has an owner skill and a check. No owner, no action.
- gf-retro writes `production/retros/`, `production/tech-debt.md` and BUDGET.md rows.
  STATE.md and DECISIONS.md change only after acceptance.
