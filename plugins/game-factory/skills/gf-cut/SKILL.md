---
name: gf-cut
description: "Scope cut and frozen polish list for a chapter or the whole game. Measures the planned scope (content plan, wave plans, gf-rpg-review proposals) against what is built and against the budget (ElevenLabs credits, Claude tokens and Codex quota), proposes what to cut, defer or swap, and freezes a polish list made only of findings that already exist (playtests, bugs, triages). The user picks every cut; the decision goes to production/DECISIONS.md after approval. Use when the user asks \"what do we cut?\", \"how do we finish this chapter?\", \"scope check\", \"are we over budget?\", \"make the polish list\", after a gf-rpg-review that only adds content, when a chapter has had more than 3 blind playtest rounds, or before the GC chapter gate."
---

# gf-cut: scope cut and polish list

Finishing a chapter means choosing what not to build. This skill reads what is planned, what exists and what is left in the budget, proposes cuts with a reason taken from those files, and freezes a polish list built only from findings already on disk. The user picks every cut. Part of the [game factory](https://github.com/Hessel-It-Solutions/claude-game-factory), a set of skills that make pixel-art mobile games with Godot 4.

## When to use

- Before the GC chapter gate, to turn leftover playtest friction into a closed list
- A blind playtest loop that keeps going (more than 3 rounds on one chapter)
- After gf-rpg-review, whose proposals only add content
- A wave estimate that does not fit the ElevenLabs balance, the Codex quota or the token budget
- The user asks what to cut, how to finish, or for a polish list

Produces: `production/scope/cut-<chNN|game>-<YYYY-MM-DD>.md`, and after approval an entry in `production/DECISIONS.md`.

Works with: gf-producer, gf-gate, gf-rpg-review, gf-playtester, gf-bugs, gf-qa, gf-game-design, gf-retro.

---

This skill decides nothing alone and builds nothing. It writes the cut report and, only after
the user approves, appends the decision to `production/DECISIONS.md`. It never edits
`docs/08-content-plan.md`, the GDD or wave plans: a cut that changes them becomes a request
to the owner (gf-game-design for the content plan, gf-producer for waves). Reply to the user
in the user's language; the report is written in the language the user asks for.

## Scope argument

- `chNN` (e.g. `ch01`): one chapter. The usual case, run before the GC gate.
- `game`: the whole game, usually before G5 or when the budget does not close.

## Step 1: read the plan (the baseline)

Read only what concerns the scope:

- `docs/08-content-plan.md`, the section of the chapter: levels, sequences, assets, enemies.
- `docs/01-gdd.md`, only the sections the plan names (mechanics, items of the chapter).
- `production/waves/*.md` for the chapter: planned tasks not yet `done`.
- The latest `production/qa/rpg-review-<scope>-*.md`: each proposal is a planned addition.
- `production/DECISIONS.md`: what is already locked (never propose undoing it without saying
  "reopens a decision" and citing the entry), and earlier cuts (`cut:` entries).

If the content plan has no section for the scope, or the section lists no items (only
headings or placeholders), the baseline is empty. Stop with **NOT ASSESSED**: say which file
was empty and that gf-game-design must write the chapter plan first. Zero planned items is
not "0% creep", it is no comparison.

## Step 2: read what exists

- `game/scenes/levels/`, `game/data/levels/`, `game/scenes/cutscenes/`: which levels and
  sequences of the plan are built.
- `production/ASSETS.md`: which planned assets are `approved`, `candidate`, `draft`, missing.
- `production/qa/ac/<scope>.md`: the AC matrix and its status.
- `production/qa/bugs/INDEX.md` and the `BUG-NNN.md` files of the scope (gf-bugs): open and
  deferred bugs, with severity (`blocker`, `high`, `medium`, `low`) and occurrences.
- the playtest runs of the scope, in `production/qa/playtest/<run>/` or, in older games,
  `production/qa/playtest-cego/<run>/` (read both when both exist):
  every friction point, with run and screen.
- `production/qa/report-*.md` (gf-qa) and triage notes in `production/waves/`.
- `git log --oneline` on the scope's paths since the chapter started: how many rounds of
  fixes, and how many touched the same area twice.

## Step 3: read the budget

- `production/BUDGET.md`: ElevenLabs credits spent per wave and per round (older games also
  have Runway rows), the last balance. Check the live ElevenLabs balance as gf-producer says
  (MCP account tool when there is one, otherwise the dashboard).
- Token use in the BUDGET notes column and in the wave reports (Claude and Codex).
- For each planned item not built, the estimate: credits (from BUDGET history of similar
  items), tokens, and effort S/M/L. Mark an estimate as `guess` when no history backs it.

## Step 4: compare

Build the scope table. Each planned item is one row:

| Status | Meaning |
|---|---|
| `built` | in the game and in the AC matrix |
| `built, failing` | in the game, with a failing AC, open high bug or high friction |
| `in progress` | some assets or code exist |
| `not started` | nothing on disk |
| `added` | not in the content plan: came from rpg-review, a playtest round or a session request |

Then the numbers: planned items, built items, added items (with source), net change in
percent over the content plan, and the remaining estimate against the balance.

Scope verdict (same rule as the gate verdicts):

| Net change over the plan | Verdict |
|---|---|
| up to 10% | PASS (on track) |
| over 10% to 25% | CONCERNS (minor creep, targeted cuts) |
| over 25% | FAIL (cut or formally re-plan with the user) |
| baseline or current state unreadable | NOT ASSESSED (say which side and why; never render a percentage) |

A remaining estimate above the credit balance or above the token budget the user set is at
least CONCERNS, whatever the percentage.

## Step 5: propose cuts

Each proposal has an action, a reason taken from a file, and what it saves:

- **Cut**: leaves the game. Order of proposal:
  1. an `added` item whose source is only a rpg-review proposal or an idea, with no playtest
     or bug behind it;
  2. a `not started` item that no pillar (`docs/00-concept.md`), no script beat
     (`docs/05-script/chNN.md`) and no locked decision needs;
  3. a `built, failing` item, offered as "cut it or fix it", with the cost of each.
- **Defer**: moves to a later chapter or to post-launch. Say where it goes.
- **Swap**: replace with a cheaper version (reuse a tileset, a static illustration instead
  of a cutscene, a palette swap instead of a new enemy sprite). Give both costs.
- **Keep**: an `added` item that is a real discovered need (a playtest blocker, a high bug).
  Added is not bad; unaccounted is.

Never propose cutting something a locked decision or a pillar keeps without marking it
"reopens a decision". The user can still name any item.

## Step 6: the polish list

Rows come from what exists, **never invented**. Allowed sources:

- a friction point of a blind playtest report (medium or low that is not blocking the gate);
- an open bug of severity `medium` or `low` in `production/qa/bugs/` (cite its BUG-NNN);
- a `manual` or failing AC in the matrix that was triaged as polish;
- a gf-qa report row or a triage note;
- something the user says ("you said").

A rpg-review proposal is not a polish row: it is a scope addition and goes through Step 5.
A `blocker` or `high` item is not polish either: it blocks the GC gate and goes to the fix
list. Difficulty tuning is not polish from a blind playtest: it goes to gf-balance.

Each row ends with its origin and date:
`- [ ] <what to change> · owner: <gf-skill> · from: <BUG-NNN, source path or "you said"> (<YYYY-MM-DD>)`

The list is **frozen** once approved: from then on a new item only enters through another
gf-cut run (a new report, which supersedes the old one in DECISIONS). That is what stops the
"one more round" loop. Rows about a cut item go with the cut. A row whose source now passes
(test green, bug closed) is ticked, said in one line.

## Step 7: present and ask

```text
gf-cut · <scope> · scope verdict: <PASS | CONCERNS | FAIL | NOT ASSESSED>
Plan: <n> items · built <n> · added <n> (+<x>%) · balance <credits> · remaining estimate <credits>, <tokens>
Cut? You pick; nothing is cut without your pick.
  1. [ ] <item> · cut | defer to <where> | swap for <cheaper> · <reason> · saves <credits/tokens/effort>
Keep (discovered need): <items>
Polish: <n> rows, from <sources> · frozen on approval
Writes: production/scope/cut-<scope>-<date>.md, production/DECISIONS.md (after approval)
```

Ask with AskUserQuestion (multi-select, up to 4 proposals per question; more are numbered in
text and picked by number). A skipped question is not an answer: ask again in plain text.
Nothing is written to DECISIONS.md before the pick.

## Step 8: write

1. `production/scope/cut-<chNN|game>-<YYYY-MM-DD>.md`:

   ```markdown
   # Scope cut: <scope> (<date>)
   Scope verdict: <verdict> · net change <+x%> · balance <n> credits
   Status: proposed | approved <date> | superseded by <file>

   ## Scope table
   | Item | Source | Status | Remaining cost | Proposal | User pick |

   ## Cuts approved
   ## Deferred (to where)
   ## Swaps
   ## Polish list (frozen <date>)
   - [ ] ... · owner: ... · from: ... (<date>)

   ## Requests to owners
   - gf-game-design: update docs/08-content-plan.md (remove/defer <items>)
   - gf-producer: drop <tasks> from production/waves/NN-<name>.md
   ```

2. After approval, append to `production/DECISIONS.md` (append-only, template format):

   ```markdown
   ## YYYY-MM-DD: scope cut <scope>
   - Decision: cut <items>; defer <items> to <where>; swap <a> for <b>; polish list frozen with <n> rows
   - Why: <reason in one or two sentences, with the numbers>
   - Who: user
   - Affects: docs/08-content-plan.md, production/waves/..., production/scope/cut-<scope>-<date>.md
   ```

3. Tell the user which owners must act on the requests. A cut item already built stays in the
   game until its owner removes it in a tweak mini-wave.

## Afterwards

- **"Bring back <item>"**: a new DECISIONS entry that supersedes the cut; the request goes back
  to gf-game-design.
- **Polish done**: tick rows in the cut report as their sources pass. gf-gate reads the open
  rows count for the GC and G5 gates; polish rows never block GC, they are carried forward.
- Run gf-cut again after the cuts land to confirm the scope verdict improved.

## Rules

- Every number comes from a file or a command; "it feels bigger" is not a finding.
- Every proposal names its source file; every polish row names its origin and date.
- Preserve the core of the chapter (pillars, script beats, the chapter's key item) over
  nice-to-haves.
- Never manufacture polish rows to look thorough, and never hide a blocker as polish.
