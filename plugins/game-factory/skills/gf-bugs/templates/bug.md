---
id: BUG-NNN
title: <one line, the symptom as the player sees it>
severity: medium          # blocker | high | medium | low
status: open              # open | fixed | verified | wontfix | deferred
system: <stable tag, e.g. guide-arrow, sling, hud, level:lvl_ch01_04>
found_in: <run folder or round, e.g. 2026-10-23_cap1_r17b>
first_seen: YYYY-MM-DD
last_seen: YYYY-MM-DD
occurrences: 1
fixed_in:                 # commit sha of the fix
regression_test:          # game/tests/test_<behavior>.gd::test_<case>, or "manual: <check>"
---

# BUG-NNN: <title>

## Symptom
<What the player sees, in one or two sentences. Quote the diary when it helps.>

## Steps to reproduce
1. <save or entry point (Continue, new game, level id)>
2. <action>
3. <action>

Expected: <what should happen>
Got: <what happens>
Rate: <always | N of M tries | seen once>

## Evidence
- <run>/<screenshot or diary time>
- <triage row or GUT probe, if any>

## Cause
<Mechanism with `file:line`, when known. "Unknown" is a valid answer; do not guess.>

Related: <BUG-NNN, if same symptom with a different cause or the reverse>

## Owner
<gf-* skill that owns the file to change>

## Fix
<Empty while open. When fixed:>
- Commit: `<sha>` <one line of what changed>
- Regression test: `<path>::<test name>`
- Before the fix (parent `<sha>`): FAIL, <output line>
- After the fix: PASS, <N>/<N> in the suite
- Manual check, only if GUT cannot cover it: <what and why>

## Occurrences
| Date | Run or source | Evidence | Note |
|---|---|---|---|
| YYYY-MM-DD | <run> | <screen 013> | first report |

## History
- YYYY-MM-DD opened (<severity>)
