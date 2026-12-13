---
name: gf-imagegen
description: "Field manual for image and video generation in the game factory, provider-neutral: Codex image generation (ChatGPT subscription, through sprite-gen) by default and ElevenLabs Image/Video through the official elevenlabs plugin MCP as the fallback. Covers routes per asset, identity consistency through reference images, pixelization to the master palette, download and logging in art/_prompts/, and cost. Audio is not generated here: it is ElevenLabs through gf-audio. Use whenever any gf-* skill needs to generate or edit art or animation, or when the user asks to \"generate the art\", \"make the key art\", \"generate the scenery\", \"make the portrait\"."
---

# gf-imagegen: image and video generation

The field manual for generating art and animation in the factory, whatever the provider. It covers which route to use for each asset, how to keep a character's identity with reference images, how to download and post-process results to the palette, and how to log every generation and its cost. Audio is in gf-audio (ElevenLabs). Part of the [game factory](https://github.com/Hessel-It-Solutions/claude-game-factory), a set of skills that make pixel-art mobile games with Godot 4.

## When to use

- Any skill needs to generate or edit an image or a video (music, SFX and voice: gf-audio)
- Choosing a provider and model for an asset
- Recording prompts, references, result ids and cost

Produces: downloaded assets plus `art/_prompts/<asset_id>.md` and registry rows.

Works with: gf-art-direction, gf-characters, gf-world, gf-environments, gf-storyboard, gf-ui, gf-release, gf-sprites.

---

Generation makes concept art, identity bases, portraits, key art, scenery, tiles, parallax, props, storyboard frames, UI and marketing art. The game has no video: generated video is only an internal tool for extracting locomotion cycles for sprites (a cutscene is a portrait plus a text box). Scripts and sprite-gen turn everything into real pixel art. AI images "in pixel art" never come out with a clean grid, so **every asset that goes into the game gets post-processing** (sprite-gen `extract` with `pixel_unfake`, or `tools/gf/pixelize.py`).

Reply to the user in the user's language. Variables: `SG=$SPRITE_GEN_ROOT/.venv/bin/sprite-gen`, `PY=$SPRITE_GEN_ROOT/.venv/bin/python`, `PIX=tools/gf/pixelize.py`.

## Routes

| Asset | Default (Codex, subscription) | Fallback (ElevenLabs, credits) |
|---|---|---|
| Sprite pose strips, portrait animations, effects | `$SG gen-set --run-dir <run> --provider codex` (gf-sprites route A) | `creative_generate_image` with the base and the layout guide as references (gf-sprites route A') |
| Single images: missing identity bases, portraits, key art, scenery, tiles, parallax, props, storyboard frames, UI, marketing | `$SG gen --provider codex --prompt-file <p.txt> --ref <ref.png> --out <raw.png>`, or `tools/gf/gf.sh codex jobs.json` for a batch | `creative_generate_image` / `creative_edit_image` |
| Locomotion (walk, run, flight) | route A first, as a pose strip in Codex | only if motion QA fails: `creative_generate_video` from the canvas (gf-sprites route B), with approval |
| Upscaled marketing art | not needed: draw at the target size | `creative_edit_image`, marketing only, never game pixel art |

Codex is the default because it runs on the ChatGPT subscription and costs no credits, only Codex quota. ElevenLabs is the fallback when Codex fails, refuses the subject, the quota runs out, or an asset needs something Codex does badly (rendered text, a strict reference edit). Switching to ElevenLabs is a cost decision: state it in the wave report.

### Codex through sprite-gen

`$SG gen` generates one image through Codex `image_gen` into a verified PNG; `gen-set` does the rows of a prepared sprite run. Check `$SG gen --help` before using a flag, and read `$SPRITE_GEN_ROOT/docs/gen.md`.

```bash
$SG gen --provider codex --prompt-file art/_prompts/<asset_id>.prompt.txt \
  --ref art/_refs/style-tile.png --ref art/characters/<chr_id>/base/base.png \
  --out art/<owner path>/raw/<asset_id>.png --report art/<owner path>/raw/<asset_id>.json
```

- Always pass `--provider codex`. Without it sprite-gen resolves a default and may fall back to another provider; the report records `provider` and any `provider_fallback`.
- `--ref` is repeatable; it is how identity and style travel (see Consistency).
- Codex ignores `--aspect-ratio` and refuses `--resolution`: ask for the framing in the prompt and crop or pad afterwards.
- `--transparent` asks for real alpha; with `--ref` attached sprite-gen switches to chroma. For game assets keep the chroma background in the prompt and key it in post-processing.
- sprite-gen calls Codex internally, so run it from the terminal (main session), never inside a `codex exec` sandbox. A failed call: check `codex login status` and the quota.

Batches (storyboard frames, a set of props, a location's tiles): `tools/gf/gf.sh codex jobs.json --parallel 4`, where `jobs.json` is a list of `{"id", "prompt", "refs" (at most 5), "out", "post": {"width", "chroma"}}`. It calls `$SG gen --provider codex` per job, runs `gf post` when `post` is set, and writes `<out>.report.json`. Check it first with `--dry-run` (never calls Codex).

### ElevenLabs Image and Video (fallback)

Tools from the MCP of the official `elevenlabs` plugin (creative studio). Every tool takes a `context` parameter with the goal in one line.

| Need | Tool | Notes |
|---|---|---|
| Group related generations | `creative_create_flow` | create one flow per asset set and pass its `flow_id` to every related call; nodes on different flows cannot connect |
| Local reference (base, style tile, canvas) | `creative_upload_flow_reference` | the node stays empty until the user picks the file; confirm the asset with `creative_get_flow` before generating from it |
| Reference already reachable by URL | `creative_attach_reference_file` | returns a node with content |
| New image | `creative_generate_image` | `generations_count` defaults to 4 variations; keep it unless the asset needs fewer |
| Edit or generate from a reference | `creative_edit_image` | requires `connect_from` (a node from the same flow, a library asset or an upload) |
| Video from a start frame | `creative_generate_video` | `connect_from` the canvas node; expensive, needs approval |
| Status | `creative_get_flow_run_status` | poll until `all_completed` or `has_failures` when the result does not render inline |
| Models and how to prompt them | `creative_get_flow_node_types`, `creative_get_model_guide` | check what the workspace can run |

Image models: `gemini-2.5-flash-image` (ElevenLabs default), `gpt-image-2` (edits with a reference, rendered text, UI and store layouts), `flux-2-pro` (fine detail and strict prompt adherence). A `node_id` only comes from a tool result or `creative_get_flow`; never invent one.

## Cost

- **Codex**: no credits; it uses the ChatGPT subscription quota. Log `credits: 0` and the Codex quota note.
- **ElevenLabs**: every generation spends credits. Price it first with `estimate_only: true`, log the estimate and the real cost, and respect the budget passed in the dispatch.
- **Never call a generation tool again to "try again"** without approval: each call starts and charges a new generation. A bad result goes back to the producer with the cost so far.
- **Any video** needs the approval of the producer or the user before the call, whatever the estimate.
- ElevenLabs credits are one balance for image, video and audio. Log them in the ElevenLabs row of `production/BUDGET.md` (see gf-producer).

## Model choice

The game's official route and model are chosen by gf-art-direction in W2 (A/B test with the same prompt and references) and stored in `docs/02-art-direction.md`. Until then: Codex for everything; on the fallback, `gpt-image-2` when a reference must be kept or text rendered, `flux-2-pro` for detailed scenery.

Do not switch provider or model in the middle of a set (for example, all poses of one character, or all tiles of one location, come from the same route).

## Consistency

1. **Anchors**: `art/_refs/style-tile.png` (style), `art/characters/<chr_id>/base/base.png` (identity), `docs/palette.hex` (colors).
2. **The approved identity base always goes as a reference** on every generation of that character, on any provider: `--ref` on Codex, an uploaded reference node with `connect_from` on ElevenLabs. Never describe a known character in text only.
3. Cite the references in the prompt with short tags: `@style`, `@hero`, `@guide`. State which one is identity and which one is layout.
4. Fixed prompt per category: build the prompt from the blocks below, saved in `docs/02-art-direction.md`. Do not improvise the style block on every generation.

### Prompt blocks

```text
[STYLE]    detailed pixel art, <game logical resolution>, crisp hard pixel edges, no anti-aliasing,
           no blur, no gradient smoothing, limited palette of <N> colors matching @style,
           <outline: 1px dark selective outline>, <light: top-left key light>
[SUBJECT]  <character/object description from the bible>, matching @<chr_id> exactly
[FRAMING]  <side view orthographic | 3/4 top-down>, full body, centered, feet visible,
           character fills <X>% of frame height
[BACKGROUND] flat solid <#FF00FF magenta | #00FF00 green> background, no floor, no cast shadow,
           no text, no labels, no grid lines, no border
```

Chroma background: magenta by default; green when the subject has pink, purple or magenta. Scenery and key art do not use chroma.

## Download and log

1. Codex: the file is already at `--out`, with the JSON at `--report`. ElevenLabs: take the result from `creative_get_flow_run_status` or `creative_get_flow` and download it right away (`curl -L -o <owner path>/<asset_id>.png "<url>"`); if no URL comes back, the user downloads it from the canvas `url`.
2. Write `art/_prompts/<asset_id>.md`:

```markdown
# <asset_id>
- provider: codex | elevenlabs  · model: <id>  · ratio: <r>
- result: <sprite-gen report path | flow_id/node_id>
- refs: @style=<file|node_id>, @hero=<...>
- cost: <0 credits, Codex quota | N ElevenLabs credits (estimate M)>
- status: draft
## prompt
<full text>
```

3. Add the asset line to the wave report (format in gf-producer).

## Post-processing for pixel art

- **Characters and animation**: gf-sprites pipeline (sprite-gen with `--fit-pixel-unfake`).
- **Scenery, tiles, props, UI, portraits**: `tools/gf/pixelize.py` (copied into the game repo by gf-setup):

```bash
$PY $PIX in.png out.png --pitch auto --palette docs/palette.hex [--chroma magenta] [--preview 4]
```

`--pitch auto` measures the size of the generated "pixel". When the logical resolution of the asset is known (32px tile, 640x360 background), prefer `--width`/`--height` (exact output size): the AI draws blocks of fractional size and the automatic measurement rounds. Other options: `--palette` locks colors to the master palette; `--chroma` turns the chroma color into transparency; `--exclude` forbids palette colors for that asset (for example, characters without UI colors, or without a color ramp reserved for one character; the reserved rows live in `docs/02-art-direction.md`); `--preview N` also writes an N× nearest-neighbor copy for review.

The `tools/gf/gf.sh post <raw> <final> --width <W>` command wraps this script, cleans fringes and validates the palette. Register the result in `production/waves/<wave>.assets.jsonl`.

- Cutting isolated objects: `$SG cutout in.png --white-check`.
- Sheet with several variants of one subject (expressions, props): `$SG slice-sheet --sheet in.png --chroma-key magenta --grid CxR --names ...`.

## Video for animation

Only when a pose strip from Codex failed motion QA (cape, hair, wide attack arcs, locomotion that slides):

1. Canvas: `$SG video-canvas` from the base (chroma background, safe margin).
2. Approval from the producer or the user, with the `estimate_only` price.
3. `creative_create_flow`, upload the canvas with `creative_upload_flow_reference`, then `creative_generate_video` with `connect_from` = the canvas node and a prompt describing **only the motion**: locked camera, no zoom, no cut, constant chroma background. Shortest supported duration.
4. Download the mp4 and follow `$SG video-frames` then `$SG video-loop` (details in gf-sprites route B).

## Gotchas

- Generation called from a subagent is sometimes blocked by the permission classifier. Do not work around it: ask the user for approval and generate in the main session.
- `creative_upload_flow_reference` opens a picker: the user has to choose the file. Batch the uploads at the start of a session and reuse the nodes.
- Background removal for cutouts: cut from the higher-resolution original, close holes, keep the largest component and reduce back by majority color vote. A segmentation tool may answer "no detections" on small objects; enlarge the cutout 8x with soft interpolation and retry.
- Hand-made masks from Codex come out with holes; prefer a segmentation cutout.
- A secondary character generated without the cutout reference inherits the colors of the main character. Always pass the right `@<chr_id>` cutout.
- Codex has handed back "done" images that were an old file copied from a cache folder. Open every result yourself before logging it.

## Do not

- Do not upscale game assets: it destroys the grid.
- Do not ask for "pixel art" without a logical resolution and palette: the model invents the scale on each image.
- Do not generate a character without `@style` and `@<chr_id>` once the base exists.
- Do not retry a paid generation without approval.
- Do not leave an asset without an entry in `_prompts`: without it you cannot regenerate the same result.
