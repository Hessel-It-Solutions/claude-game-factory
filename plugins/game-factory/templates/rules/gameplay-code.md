---
paths:
  - "game/scripts/gameplay/**"
  - "game/core/**"
---

# Gameplay and core code

- **No hardcoded tuning values.** Damage, health, speeds, distances, cooldowns, telegraphs
  and windows come from `game/data/balance/*.json` (loaded once into a typed Resource or
  dictionary). Constants are fine for things that are not tuning: enum values, layer
  numbers, animation names.
- **Time in physics frames.** Gameplay timers count `_physics_process` ticks or use values
  converted to frames at load. Never `Time.get_ticks_msec()` in gameplay logic: bots run
  with `--fixed-fps` and the wall clock means nothing there.
- **Randomness from the per-level RNG** (`RandomNumberGenerator` seeded at level start),
  never the global `randi()`/`randf()`, so a bot run with `BOT_SEED` reproduces.
- **Signals up, calls down.** Gameplay never references UI nodes; it emits on `Events` or
  its own signals and the HUD listens. SFX by id through `Audio`.
- **State machines** (`game/core/state_machine.gd`): each state has enter and exit,
  transitions go through the machine, the state requests its animation, and hit frames come
  from a frame table in the balance data, not from a loose timer.
- **Static typing** on every variable, parameter and return.
- `CharacterBody2D` for top-down actors uses `MOTION_MODE_FLOATING`.
- `is_instance_valid` instead of comparing a freed object with `null`; check it again after
  every `await`.
- A fix for one actor does not change a global rule (a shared aim radius, a shared damage
  cooldown) unless the brief says so.
- Comment the GDD section a mechanic implements (`# GDD 5.1 en_jackal_alpha`) once, at the
  top of the script, not the round that changed it.
- Every rule that can be checked gets a GUT test in `game/tests/test_<system>_<scenario>.gd`
  (see `test-standards`). Keep logic testable apart from presentation.

Correct:

```gdscript
var _telegraph_frames: int
var _rng: RandomNumberGenerator

func setup(data: Dictionary, rng: RandomNumberGenerator) -> void:
	_telegraph_frames = roundi(float(data["telegraph_seconds"]) * Engine.physics_ticks_per_second)
	_rng = rng
```

Wrong:

```gdscript
var telegraph := 0.8                                    # tuning value in code
if Time.get_ticks_msec() - _start > 800: _lunge()       # wall clock in gameplay
var side := randi() % 2                                  # global RNG
```
