---
paths:
  - "game/scripts/ui/**"
---

# UI code

- **UI never owns or changes game state.** It displays and requests: it listens to
  `Events` (or the signals of the node it shows) and asks for changes through calls on the
  autoloads (`Game`, `Settings`, `Scenes`). A HUD that sets the player's health directly is
  a bug.
- **No hardcoded player-facing text.** Every string goes through the translation keys
  (`tr("hud_pause")`), with all language columns filled.
- **Touch first.** Every control works with a finger: minimum touch target about 48 dp
  (check the size at the game's logical resolution and stretch), spacing so the thumb does
  not hit two buttons, and nothing important under the thumbs' resting area.
- **Safe areas.** Layouts respect `DisplayServer.get_display_safe_area()` (notch, rounded
  corners, gesture bar). Test in at least three aspect ratios (16:9, 19.5:9, 4:3).
- **Pixel-perfect.** Fonts are the bitmap fonts of the UI kit at integer sizes, 9-slice
  panels from the `Theme` (`.tres`), no fractional scale on UI art.
- **Real input in tests.** A button is tested by clicking its screen position
  (`get_final_transform() * get_global_rect().get_center()` and `Input.parse_input_event`),
  not by calling its handler. `Button.pressed` fires on release.
- **Motion and feedback.** Animations and transitions can be skipped and respect the
  reduce-motion option in `Settings`; vibration has an off switch.
- UI sounds through `Audio.play_sfx("<id>")`, never an `AudioStreamPlayer` created in the
  UI script.
- No work in `_process` for things that change on events: update the label when the signal
  arrives.
- Dialogue boxes and menus pause gameplay through `Game`, not by stopping nodes themselves.
- Test files for UI follow `test-standards`: `test_hud_<scenario>.gd`,
  `test_menu_<scenario>.gd`, never named after the round.
