---
paths:
  - "game/tests/**"
---

# Test standards (GUT)

Tests use GUT 9 (`extends GutTest`) and run headless:
`cd game && HOME="$PWD/.godot_home" godot --headless --path . -s addons/gut/gut_cmdln.gd -gdir=res://tests -gexit`.
A run is green only when the summary line shows the expected total and zero failures;
"0 tests" or a parse error is not green.

## Naming

- File: `game/tests/test_<system>_<scenario>.gd`, named after the system and what it
  covers: `test_boss_jackal_alpha_telegraph.gd`, `test_save_continue.gd`,
  `test_hud_safe_area.gd`.
- **Never name a test after the batch, wave or round that produced it**
  (`test_ux_r14a.gd`, `test_ac_w6j.gd`, `test_ravina_w8f.gd`). Nobody can find the test for
  a system by its round number, and fifty round files hide duplicates and dead tests. A
  new test for an existing system goes into that system's file.
- Function: `test_<scenario>_<expected>`: `test_hit_from_behind_misses`,
  `test_continue_returns_to_last_checkpoint`.
- The acceptance-criteria matrix (`production/qa/ac/<scope>.md`) links to
  `file::function`, so the round lives in the matrix, not in the file name.

## Structure

- Arrange, act, assert, in that order and visibly.
- Precise assertions: `assert_eq(health, 2.5)`, not `assert_true(health < 3)`.
- Free what you create: `add_child_autofree(node)` or `autofree(obj)`.
- A test that starts a level writes a save: clear it at the end
  (`Save.clear_session()`, `Game.reset_progress()`).
- A test must run the behavior. Reading a script's source and asserting on its text
  (`assert_string_contains` on code) is not a test.
- A scene test instantiates the real `.tscn`, not a hand-built copy of its nodes.

## Bugs

Every bug fix comes with a test that **fails before the fix**. Write the test, run it on
the unfixed code, see it red, then fix and see it green. A regression test only ever seen
green is not known to test anything. Say in the batch report that you saw it fail.

## Time and randomness

- **No sleeps.** No `OS.delay_msec`, no `await wait_seconds(...)` or
  `get_tree().create_timer(...)` to "let things settle". Wait for what you need:
  `await wait_physics_frames(n)` for physics (`move_and_slide` needs real physics frames),
  `await wait_for_signal(sig, max_s)`, `await wait_until(func(): return cond, max_s)`.
- Durations in gameplay are physics frames; assert on frames, not wall-clock time.
- **Fixed seeds.** A test that touches randomness seeds the per-level RNG (or `seed(n)`)
  at the start. A test that passes 2 runs out of 3 is a failing test.

## Example

```gdscript
extends GutTest

const ALPHA_SCENE := preload("res://scenes/actors/en_jackal_alpha.tscn")

func test_stone_outside_window_is_deflected() -> void:
	# Arrange
	var alpha := ALPHA_SCENE.instantiate()
	add_child_autofree(alpha)
	alpha.rng.seed = 1
	var health_before: float = alpha.health
	# Act
	alpha.receive_hit(1.0, &"stone")
	await wait_physics_frames(2)
	# Assert
	assert_eq(alpha.health, health_before)
```

Wrong: `test_ux_r15c.gd` with `func test_1()`, an `await get_tree().create_timer(1.0).timeout`
and `assert_true(alpha.health <= 4)`.
