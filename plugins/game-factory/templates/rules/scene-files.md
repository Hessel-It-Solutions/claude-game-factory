---
paths:
  - "game/**/*.tscn"
  - "game/**/*.tres"
---

# Scene and resource files (`.tscn`, `.tres`, `.uid`)

The Godot editor writes these files. A broken hand edit can stop a scene from loading or
drop references without any error. Prefer the editor or a script that builds the scene;
when you must edit the text:

- Never change `format=` in the `[gd_scene]` or `[gd_resource]` header.
- Never reuse an `id`: every `[ext_resource]` and `[sub_resource]` id is unique in its file.
- Never copy a node block together with its `unique_id=` (Godot 4.6+). Drop it from the copy.
- Never invent a `uid://` value. Leave `uid=` off a new reference and let the editor or
  `godot --headless --path . --import` assign it.
- Never hand-edit `TileMapLayer` cell data (`tile_map_data`). It is encoded; change it in
  the editor or with the level tools.
- Never edit or delete a `.uid` file. Godot 4.4+ writes one next to each script and shader;
  move it together when you move or rename the file outside the editor, and commit it.
- Every `Area2D` and physics body needs a `CollisionShape2D` with a shape. An area without
  a shape never triggers, and tests that do not move a real body through it still pass.
- Collision layers and masks follow `game/core/collision_layers.md`.
- Pixel art sprites keep integer scale and texture filter off.
- Balance numbers do not live in `.tscn` exports: they come from
  `game/data/balance/*.json`.

After a hand edit:

```bash
cd game
HOME="$PWD/.godot_home" godot --headless --path . --import
HOME="$PWD/.godot_home" godot --headless --path . -s addons/gut/gut_cmdln.gd -gdir=res://tests -gexit
```

and open or run the scene once to confirm it loads without errors. Never run two Godot
processes in the same project directory: it corrupts `.godot/`.
