---
name: gf-gate
description: "Gate check for the game factory: runs the checklist of one gate (G0 to G6, the chapter plan gate GP-<n> that opens a chapter, or the chapter close gate GC-<n>) item by item against the files on disk and the test runs, and records a verdict PASS, CONCERNS, FAIL or NOT ASSESSED in production/gates/. What nobody ran is NOT ASSESSED, never PASS. It only records the verdict; approval stays with the user. Use when the user asks \"can we pass the gate?\", \"is the chapter done?\", \"close chapter N\", \"gate check\", \"/game-factory gate <id>\", before marking any gate `in review` in STATE.md, or when a chapter keeps getting UX rounds with no exit."
---

# gf-gate: gate check

Checks whether a gate can be asked for. It loads the checklist of one gate, verifies each item against the files and the test runs, and writes a verdict with blockers and the shortest path to PASS. It never approves a gate: the user does, and gf-producer records that approval in STATE.md. Part of the [game factory](https://github.com/Hessel-It-Solutions/claude-game-factory), a set of skills that make pixel-art mobile games with Godot 4.

## When to use

- Before marking a gate `in review` in `production/STATE.md`
- Opening a chapter: the GP-<n> gate, the HTML plan package the user approves before production
- Closing a chapter: the GC-<n> gate, between G4 and G5
- The user asks whether the game or a chapter is ready to move on
- A chapter keeps receiving rounds of fixes and nobody can say when it is done

Produces: `production/gates/<gate>-<YYYY-MM-DD>.md`.

Works with: gf-producer, gf-autotest, gf-qa, gf-playtester, gf-continuity, gf-cut, gf-retro, gf-mobile.

---

This skill reads and runs checks; it does not fix anything and does not create missing
files to make a gate pass. Manufacturing an artifact to get a PASS defeats the gate. A
missing item is reported with the skill that produces it. Reply to the user in the user's
language; the report is written in the language the user asks for.

## Gates

| Gate | Approves | Checklist |
|---|---|---|
| G0 | Toolchain ready | `references/gate-g0.md` |
| G1 | Concept | `references/gate-g1.md` |
| G2 | Foundation: GDD v1, narrative structure, art and audio direction | `references/gate-g2.md` |
| G3 | Full Bible (unlocks production) | `references/gate-g3.md` |
| G4 | Playable vertical slice on a phone | `references/gate-g4.md` |
| GP-<n> | Chapter <n> plan approved: HTML package with plan, storyboard, assets, budget (opens the chapter) | `references/gate-gp.md` |
| GC-<n> | Chapter <n> closed (one per chapter, between G4 and G5) | `references/gate-gc.md` |
| G5 | Full content (beta) | `references/gate-g5.md` |
| G6 | Release candidate in the stores | `references/gate-g6.md` |

**Load only the file of the gate being checked.** GC is one file for every chapter: the
argument says which chapter (`GC-1` is `ch01`).

GC-<n> is new in the factory: if `production/STATE.md` has no `GC-<n>` row, the report asks
gf-producer to add one (`| GC-1 | Chapter 1 closed | pending | | |`). This skill does not
edit STATE.md. G5 requires every chapter's GC to be approved.

## Procedure

1. **Pick the gate.** From the argument (`G4`, `GC-1`). Without one, read STATE.md, take the
   first gate that is not `approved`, and confirm with the user before running.
2. **Read the gate's checklist** in `references/`. Each item says what proves it and what
   status a failure gives (blocker or concern).
3. **Check each item**, in this order of evidence:
   - **Existence**: the file is there (`ls`, Glob). Existence is not adequacy.
   - **Content**: for every item the verdict turns on, open it and confirm real content, not
     a template skeleton, placeholders or headings only. A present but empty file is
     NOT ASSESSED for that item.
   - **Run**: test items are run now, not read from an old report (GUT suite, bots, see the
     commands in the checklist). A report older than the newest commit touching `game/` is
     stale: rerun, or mark the item NOT ASSESSED with "stale report".
   - **Cross-check**: a report that says "N passed" in a repo with no test files under
     `game/tests/`, or a PASS on a path whose scene does not exist, is a finding, not
     evidence. Delegated reports (Codex, subagents) are never trusted without running them.
4. **Ask about what cannot be checked from disk** (the user played the slice on their phone,
   the APK is installed). An answer resolves the item: "no" or "not yet" is a failed item;
   no answer or "I don't know" stays MANUAL CHECK NEEDED, which becomes NOT ASSESSED.
5. **Draft the verdict** (rules below), then challenge it (Step "Challenge").
6. **Write** `production/gates/<gate>-<YYYY-MM-DD>.md` and present it.

## Item status

- `[x]` PASS: verified now, with the evidence path or command.
- `[ ]` FAIL: verified, does not meet the item. Blocker or concern as the checklist says.
- `[~]` CONCERNS: met with a gap the checklist allows to carry, or a recommended item missing.
- `[?]` NOT ASSESSED: nobody ran it, the input is missing or empty, the report is stale, the
  runner did not start, or the user did not answer. Always with the reason.

**What nobody ran is NOT ASSESSED, never PASS.** A gate that ran no tests found no failures,
which is not the same as passing. A placeholder number (a template fps, a sample matrix) is not
a measurement.

## Verdict

Precedence, first match wins: **FAIL**, then **CONCERNS**, then **NOT ASSESSED**, then **PASS**.

- **FAIL**: at least one blocker item failed.
- **CONCERNS**: no blocker failed, but concerns exist. The gate can be approved only if the
  user explicitly accepts the listed risks; the report records them under "Accepted risks".
  A NOT ASSESSED item under CONCERNS is still listed under blockers with its reason.
- **NOT ASSESSED**: no failure found, but at least one required item could not be checked.
  It outranks PASS (the gate did not establish readiness) and ranks below FAIL and CONCERNS
  (a known blocker is more actionable). It needs the input produced, not work redone.
- **PASS**: every required item verified now.

An upstream report whose own verdict is NOT ASSESSED (an AC matrix with `manual` rows nobody
did, a playtest that ended early) propagates: the item is NOT ASSESSED, not PASS.

## Challenge (before writing)

Answer five questions that try to disprove the draft. At least two must be answered by
re-reading a file or re-running a check, not by reflection.

- PASS draft: which items did I verify by running or reading, and which did I infer? Did any
  `[?]` slip into `[x]`? Do the key files have real content? Which item am I least sure of?
- CONCERNS draft: should any concern be a blocker? Did I soften a FAIL? Do the concerns
  together block?
- FAIL draft: are blockers separated from recommendations? What are the 3 smallest changes
  that lead to PASS?

Revise the verdict if an answer changes an item.

## Report: `production/gates/<gate>-<YYYY-MM-DD>.md`

```markdown
# Gate <id>: <what it approves> (<date>)
Checked by: gf-gate · Build/commit: <git short sha> · Scope: <chNN or game>

## Checklist: <x>/<y> PASS
- [x] <item> · evidence: <path or command + result>
- [ ] <item> · BLOCKER · <what failed> · fix: <owner skill>
- [~] <item> · CONCERN · <gap>
- [?] <item> · NOT ASSESSED · <why> · to assess: <what to run or produce>

## Blockers
1. <item> · owner: <gf-skill> · smallest fix

## Concerns
## Polish carried (from gf-cut, not blocking)

## Verdict: PASS | CONCERNS | FAIL | NOT ASSESSED
<one paragraph: why, and the shortest path to PASS>

## Accepted risks (only if the user approves on CONCERNS)
- <concern> · accepted by the user, <date>

## Requests
- gf-producer: <STATE.md row to add or update, DECISIONS entry to record>
```

## After the report

- Present the checklist summary, blockers and verdict, with absolute paths.
- **Approval is the user's.** On PASS, or CONCERNS with the risks accepted, the user may
  approve; gf-producer then marks the gate `approved` in STATE.md with the date and notes,
  and records it in DECISIONS.md. On FAIL or NOT ASSESSED the gate stays as it is; nothing
  stops the work on the blockers meanwhile.
- Name the owner skill for each blocker and suggest the next wave or tweak.
- Rerun gf-gate after the blockers are fixed; a new run writes a new dated file and never
  edits the old one.
