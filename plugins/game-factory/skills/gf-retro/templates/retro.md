# Retro <scope>: <Game name>

Date: YYYY-MM-DD
Period: <last retro or chapter start> to <today> (commits `<sha>..<sha>`, N commits)
Previous retro: <production/retros/retro-....md or "none">

## Summary
<Three to five sentences: what the period delivered, what it cost, the main problem and
the main action.>

## Cost

| Round or wave | ElevenLabs credits | Claude tokens | Codex tokens | Notes |
|---|---|---|---|---|
| | | | | |
| **Total** | | | | |

Median per round: <value>. Rounds above 2x the median: <round, cause>.
Rows appended to production/BUDGET.md: <list, or "already present">.
Unknown values: <what and why>.

## Rounds and plan

| Item | Planned | Real | Note |
|---|---|---|---|
| Rounds of fixes | | | |
| Gates passed | | | |
| ElevenLabs credits | | | |

Rounds with no measurable result: <names or "none">.

## Bugs (from production/qa/bugs/INDEX.md)

| Opened | Fixed | Verified | Reopened (regressions) | Deferred | Open at the end (blocker/high/medium/low) |
|---|---|---|---|---|---|
| | | | | | / / / |

Regressions: <BUG-NNN, cause>
Hot spots: <system, weight>

## What worked
- <bullet with evidence: commit, bug ID, number>

## What did not work
- <bullet with evidence and cause>

## Technical debt (production/tech-debt.md)

New: <TD-NNN file, size, kind>
Grown: <TD-NNN, before and after>
Paid: <TD-NNN>
Scan: <N> scripts above 800 lines, <N> tests named after rounds, <N> TODO/FIXME/HACK.
Top item to pay next: <TD-NNN, when, owner>

## Actions

| # | Action | Owner | Due | Check that proves it | Status |
|---|---|---|---|---|---|
| 1 | | gf-... | | | new / carried |

## State hygiene

STATE.md (stale lines and proposed text):
```diff
- <current line>
+ <proposed line>   # contradicted by <sha>
```

DECISIONS.md (missing entries, ready to append):
- YYYY-MM-DD <decision>. Reason: <why>. Source: <sha or handoff line>.

SESSION_HANDOFF.md: <N> lines before, <N> after (ceiling ~120). Moved to
`production/retros/handoff-archive-YYYY-MM-DD.md`: <sections>.

Applied: <yes, by whom | pending acceptance>
