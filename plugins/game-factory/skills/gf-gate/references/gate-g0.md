# Gate G0: toolchain ready

Loaded by gf-gate for G0 only. Proves the machine can build the game. Owner of the fixes: gf-setup.

## Required (a failure is a BLOCKER)

- [ ] **Godot 4 runs headless** with the version the project pins: `godot --version` and
  `godot --headless --path game --quit` exit 0. Run now.
- [ ] **Export templates installed** for that exact Godot version (the export template folder
  for the version exists).
- [ ] **Android toolchain**: JDK and Android SDK found (`java -version`, `adb version`,
  `sdkmanager --list_installed` or the SDK path in the Godot editor settings), and a debug
  keystore exists.
- [ ] **Project skeleton**: `production/STATE.md`, `DECISIONS.md`, `BUDGET.md`, `ASSETS.md`,
  `SESSION_HANDOFF.md` exist (from the plugin templates), `.gitignore` covers `builds/`,
  `game/.godot/`, `*.apk`, `tools/sprite-gen/`, and the repo is a git repository.
- [ ] **tools/gf** copied and working: `tools/gf/gf.sh state` runs.

## Recommended (a failure is a CONCERN)

- [ ] Python 3.11+ and the sprite-gen venv in `tools/sprite-gen/.venv` (needed from W5).
- [ ] ffmpeg (and img2webp) on the PATH.
- [ ] Codex image generation works: the gf-setup quick test (`$SG gen --provider codex ...`)
  writes a PNG. Codex not logged in: NOT ASSESSED for this item, with the reason.
- [ ] ElevenLabs plugin connected (needed for audio from W2, and as the image and video
  fallback), balance written to BUDGET.md.
- [ ] An Android emulator (AVD) for the blind playtests, and a test device listed by
  `adb devices`.
- [ ] Xcode, only if the concept targets iOS.
