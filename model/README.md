# Model of the Fennek

Blender scripts, the two main Blender files and the checks. How the mod works is in [technical.md](../docs/technical.md), what is untested in [known-limits.md](../docs/known-limits.md), working rules and lessons in [CLAUDE.md](../CLAUDE.md).

## Setting up on another machine
1. Install Blender 5.3, Python with Pillow, and Arma Reforger Tools. Subscribe to the Bundeswehr Mod in the game: the addon depends on it.
2. Not included: reference photos (`refs`, sources listed there), `export` and `renders` (created by the scripts).
3. The addon's `.xob` and `.edds` files are not in git either. Create them with `tools/workbench.py import .edds .emat .xob .et .conf`.

## Pipeline
1. `build_all.sh <blender> <python>` builds the model, bakes, exports and makes all textures. `rebuild.sh` leaves out the wear and weapon bakes and runs the checks instead. Close Workbench first.
2. `tools/sync_assets.py`, `tools/build_addon.py`, then `tools/workbench.py start`, `validate`, `import .edds .emat .xob .et .conf`.

| Part | Scripts |
| --- | --- |
| Close-up parts of the outside | `fennek_closeup.py`, run last by `build_fennek_functional.py`. Its parts are marked `fine` and only go into level 0; the parts they replace are marked `coarse` and stay in the levels behind, in colliders, lamps, mirrors, covers and wrecks. A model with fine parts gets one level more, and its former levels 0 to 3 stay as they were. Keep a fine part within 2 cm of the coarse one, or covers and branches cut into it |
| Guns | `build_guns.sh <blender> <python> [M2 MG3 MG5 GMW]`: about a minute, the vehicle stays as it is. Parts and belt paths in `fennek_guns.py`, bones and export in `build_guns.py`. The models of other artists are in `third_party`, prepared by `prepare_guns.py` |
| Ground sensors | `build_bosa.py`, `bake_guns.py -- BoSA`, `make_gun_textures.py export/Textures BoSA`, `export_bosa.py` |
| Window covers | `Cover_Windows` in `fennek_extras.py`, texture from `make_mesh_texture.py export/Textures` |
| Tape on the number plates | only a second material for `Number_Plate`, texture from `make_tape_texture.py export/Textures`; `Andx_FennekMarkingsComponent` swaps it |
| Mirrors | `mirror_panes.py` adds the panes to the manifest |
| Plain colours | `make_palette_texture.py export/Textures` after every export, before the other textures |

Blender writes the path of the documents folder, and with it the Windows user name, into every file it saves. The builds of the two `.blend` files in git take it out with `no_user_name.py`. After saving one of them by hand, run that script on it before committing.

## Surfaces
`bake_surface.py` runs after every export. It gives every part its own place on one of three 4096 sheets and writes the `.fbx` files again.

- `Hull` holds the painted parts of the body (448 px/m), `Ext` everything else outside (399 px/m, wheels 481), `Int` the cabin (584 px/m; felt, cloth and leather 347 px/m, their grain comes from tiled textures). After a change copy the densities from `surface.txt` into `SHEET_METRES` and `SOFT_METRES` in `tools/build_addon.py`. Panels are drawn four times finer and saved at 4096.
- The sheets are in the second UV set; the first one keeps the camouflage of painted parts.
- `make_surface_textures.py` turns the bakes into colour, normals, dirt overlay (MCR), layer mask and dust map. `surface()` in `tools/build_addon.py` builds the materials and adds the game's own detail textures (steel, leather, cloth, rubber) by reference.
- With a Workbench open, bake with `-- cpu`: slower, but it leaves the graphics memory alone.
- The two farthest levels have no cabin materials of their own; `bake_surface.py` assigns them from level 0.
- The cable reel flap is opened for the bake (`opened()`), or its inside turns black. Parts that only show when something opens need the same.

## Leaves and conifer
`place_foliage.py` (about 1 minute) writes `tools/foliage.json`, then run `tools/build_addon.py`. Run it again when the hull, cover, hatches or roof equipment change. `check_foliage.py` then has to report 0 branches in the cabin: it tests against the inner wall, because the distance from the cover alone misses the door edges. The angles are in the engine's order: yaw, then pitch and roll with the opposite sign of the usual matrices.

## Pictures
All pictures (guide, `workshop`, Game Master previews `.tif`, launcher picture) come from the game. `session_helpers/game_pictures.py OUT_FOLDER [scene ...] [=picture ...]` takes them on Arland; copy the results by name. Only the Game Master bar and the camouflage menu are cut out of the window pictures by hand. Import new previews before the `master` scene. `win.ps1` and `size.ps1` beside it photograph and resize the window.

## Checks and quick looks
`rebuild.sh` runs `check_motion.py` and `verify_export.py`. By hand: `check_traverse.py` (gun against open lids), `check_clipping.py`, `check_console.py`, `check_foliage.py`. `render_roles.py` and `preview_guns.py` give quick pictures of a version or a weapon without starting the game.

## Rights
Reference photos in `refs` are not to be published, `refs/37` in particular.
