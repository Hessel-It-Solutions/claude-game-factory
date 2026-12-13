---
name: gf-audio
description: "Game audio with ElevenLabs (official elevenlabs plugin: hosted MCP and skills): sound direction (references, instrument palette, theme per character/location, SFX list) in pre-production, and production of looping music, stings, SFX, ambiences and short voices (fixed voice per character), with normalization and import into Godot. Use in W2 (direction), in production (W5 onward), or when the user asks for music, a sound effect, a soundtrack, a voice or mix adjustments (\"make the boss theme\", \"make a sword sound\")."
---

# gf-audio: sound direction and production

Handles sound from direction to delivery. In pre-production it defines references, instrument palette, themes and the SFX list. In production it generates looping music, stingers, sound effects, ambiences and short voices with ElevenLabs, normalizes them and imports them into Godot. Part of the [game factory](https://github.com/Hessel-It-Solutions/claude-game-factory), a set of skills that make pixel-art mobile games with Godot 4.

## When to use

- Writing the audio direction
- Making music, a sound effect, ambience or a voice line
- Adjusting the mix or fixing loops

Produces: `docs/07-audio-direction.md`, `audio/`, `game/assets/audio/`.

Works with: gf-godot-core, gf-producer (budget). Image and video generation: gf-imagegen.

---

## Tools (ElevenLabs)

Generation goes through the official `elevenlabs` plugin: the hosted MCP server (`creative_*`
tools) and its skills `creative-studio`, `music`, `sound-effects` and `text-to-speech`. Read
those skills for parameters; the rules below are the factory's.

| Need | Route | Notes |
|---|---|---|
| Voice, short lines, grunts | MCP `creative_generate_speech` | `voice_id` only from `creative_list_voices` (or the user), never from memory. Model `eleven_multilingual_v2` by default; `eleven_v3` when the line uses direction tags (`[whispering]`, `[laughs softly]`). Poll `creative_get_flow_run_status` if the result does not render |
| Music, loops, stings | ElevenLabs Music (`music` skill) | model `music_v2_5`, `force_instrumental: true`, length in ms (`music_length_ms`, 3000 to 600000); a composition plan (`music.composition_plan.create`, sections with `duration_ms`) when the loop needs a fixed structure. Via MCP if the server exposes music generation (check `creative_get_flow_node_types`), otherwise the API |
| SFX and ambiences | ElevenLabs Sound Effects (`sound-effects` skill) | model `eleven_text_to_sound_v3`, `duration_seconds` 0.5 to 30, `loop: true` for ambiences, `prompt_influence` higher (0.6 to 0.8) for short UI sounds. Via MCP if the tool exists, otherwise the API |

**API key.** The API routes read `ELEVENLABS_API_KEY` from the environment (shell profile or a
secrets manager; `npx -y @elevenlabs/cli@latest onboard init` signs in and stores it). Never
write the key in the repo, a script, a prompt file or a log; if a `.env` holds it, confirm it is
in `.gitignore` before any commit.

**Credits.** Every generation spends ElevenLabs credits.
- Use `estimate_only: true` where the tool offers it (batches, variations) and show the price
  before generating above the threshold agreed in the dispatch.
- `generations_count` defaults to 4 variations on the MCP; keep it only when picking matters.
- **Never call a generation again to "try again"** without the user's approval: each call is a
  new charge. A failed or bad result is reported, not silently retried.
- Log each generation in `audio/_prompts/<asset_id>.md` (route, model, `voice_id`, parameters,
  flow/node id or request id, credits, full prompt) so it can be regenerated.
- Record the spend in `production/BUDGET.md` in its **own ElevenLabs row** per wave
  (`| <wave> ElevenLabs | <balance before> | up to <cap> | <spent> | <balance after> | <notes> |`),
  shared with the image and video spend of gf-imagegen (one ElevenLabs balance). Older games keep
  their historical Runway rows; never mix the two balances.

**Voice cast registry.** Each character's voice is chosen once and fixed in the "Voice cast"
table of `docs/07-audio-direction.md` (`character | voice name | voice_id | model | settings |
sample file`). Every later line for that character uses the registered `voice_id` and model;
changing a voice is a decision recorded in `production/DECISIONS.md`.

## W2: direction (`docs/07-audio-direction.md`)

```markdown
# Audio direction
## Identity (pure chiptune, hybrid chip + orchestra, period acoustic...)
## References (games and soundtracks, what to take from each)
## Instrument palette
## Themes
   theme | where it plays | mood | tempo (BPM) | key | instruments | loop?
## Music map per chapter/location/state (exploration, combat, boss, victory, defeat)
## SFX list
   sfx_id | game event | description | duration | variations
## Voice (grunts, exclamations, spoken lines or not)
## Voice cast
   character | voice name | voice_id (from creative_list_voices) | model | settings | sample file
## Mix rules
   music -14 LUFS, SFX -12 to -16 LUFS, buses: Master, Music, SFX, UI, Voice (+ Ambience)
```

Generate **one demo theme** (ElevenLabs Music, a short instrumental loop) of the protagonist or the menu to validate the identity at G2. Save in `audio/music/demo/`. If the game has voices, cast the main characters at this point with `creative_list_voices` and one short sample each, and fill the Voice cast table.

## Production (after G3)

Music prompts: genre and mood first, instruments and BPM after, structure ("seamless loop, no intro, no fade out" for loops), "instrumental, no vocals" plus `force_instrumental: true`. Set the length in ms to a whole number of bars at the chosen BPM so the loop cut lands on the beat; stings are short (3 to 8 s). SFX prompts: source, action, space ("short dry pixel-game sword slash, no reverb"), with an explicit `duration_seconds`. For a pixel art game, ask for a timbre that matches the identity (chip, 16-bit, or acoustic). Voice lines: the registered `voice_id`, one line per generation, direction tags only with `eleven_v3`.

**Moderation:** SFX prompts that mention a child ("boy", "kid") were blocked by moderation on Runway and can be on any provider. Describe the sound by source and action instead ("light footstep on dry grass", "small grunt").

Mandatory post-processing with ffmpeg:

```bash
# loudness
ffmpeg -i in.mp3 -af loudnorm=I=-14:TP=-1.5:LRA=11 -ar 44100 out.ogg
# SFX: trim silence
ffmpeg -i in.mp3 -af silenceremove=start_periods=1:start_threshold=-50dB,areverse,silenceremove=start_periods=1:start_threshold=-50dB,areverse,loudnorm=I=-16:TP=-1.5 out.ogg
```

- If your ffmpeg has no `libvorbis` (common with Homebrew builds), use the native encoder: `-c:a vorbis -strict -2`; or install an ffmpeg with libvorbis.
- Music and ambience in `.ogg` with loop enabled; SFX in `.ogg` (short ones may be `.wav`).
- **Godot imports audio with `loop = false`.** Looping music will play once and stop unless the loop flag is turned on at import, or the audio manager sets it in code. The manager turns the loop on for every music track except stingers (`mus_stinger_*`). Check this on a real run.
- Loop: check the seam by playing 3 laps; if it clicks, regenerate or cut at a zero crossing.
- Variations: repetitive SFX (steps, hits) get 3 variations to alternate in game.
- Ambience goes on its own bus, about -12 dB below music: an Ambience bus left at 0 dB is as loud as the music.
- Destination: `audio/<music|sfx|voice>/<id>.ogg` and the final copy in `game/assets/audio/` with the same name.

## Integration

The bus layout `default_bus_layout.tres` is created by gf-godot-core from the mix rules of this skill. gf-audio delivers the table `game/assets/audio/audio_map.json` (`event -> file, bus, volume_db, variations`) that the core AudioManager reads.

## Done criteria

Every event listed in the GDD and every location in the content plan has a mapped sound; loops without clicks; loudness normalized; music loops confirmed in the running game (emulator media volume can be low: raise it before judging).
