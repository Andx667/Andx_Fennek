# Fennek hand-over, 2026-12-26

State: `Andx_Fennek` main is pushed (vehicle, JFST, Pionier, weapons, BoSA ground sensors, one fixed console per rear seat).
This folder holds the model scripts, the two main Blender files and the test helpers.

## Setting up on another machine
1. Copy this folder to `fennek` next to `Andx_Fennek`: the scripts expect the two side by side. Copy changes back here before committing.
2. Install Blender 5.3, Python with Pillow, and Arma Reforger Tools. Subscribe to the Bundeswehr Mod in the game: the addon depends on it.
3. Not included: reference photos (`refs`, sources listed there), render backgrounds (`render_assets`, see `SOURCES.txt`; only needed for pictures), `export` and `renders` (created by the scripts).
4. The addon's `.xob` and `.edds` files are not in git either. Create them with `tools/workbench.py import .edds .emat .xob .et .conf`.

## Open
1. Ground sensors: test with several players on a server, and beyond 10 km. Attaching camouflage and window covers: test on a server too, with players who join later. The same for the sensor on the tripod (late joiners must not see a second one on the mast) and for carrying a tripod, ground sensor or hook over long distances.
2. Trunk, supplies and switches in the cab: test on a server.
3. Conflict: left out on request.
4. Map screen of the commander: test on a server. The BWmod team agreed on 2026-12-26: set the dependency (done), naming them is optional, the licence of this addon is free to choose.
5. Publishing the guide, the Workshop item or the repo: only when asked.

## Lessons
Settings that every vehicle of the game has and that are easy to miss, because nothing reports them: `BaseCoverage` per seat (dampens engine noise), `ShadowAO` slot (soft shadow on the ground), a `BOXVOL` that really encloses the cabin (else floor or walls get the blue light of the sky).
Rear seats: the crew sits 12 cm in front of the seat points (`REAR_SEAT` in `tools/build_addon.py`), so that a thick vest stays in front of the backrest. Turning out moves them correspondingly less (`Seat_Left`, `Seat_Gunner`). The test tool's `place` puts a vehicle into the world as in a mission and `pick` takes it over in the game; never save that world, and restart Workbench before opening another one.

Grass in the cabin: `ClutterOccluder` does nothing on vehicles. Driving flattens the grass, spawning hardly does. A spawned vehicle floats until something wakes its physics (`fill`, `drive`), and every vehicle at a spot flattens it for the next one: test on a fresh spot after a restart.
A plain colour used for the first time shifts all swatches in `palette.json`: always run `make_palette_texture.py export/Textures` after the export, or parts take the wrong colour (green turned blue).
A faction catalogue entry with editor data appears in the Game Master in addition to the registry: every vehicle twice.
An action in a vehicle is only found if the line of sight enters its sphere from outside: keep the radius smaller than the distance to the eye. Vehicles of the game carry an `InventoryItemComponent` too, so test for `Vehicle` first.
Tests in the Workbench: the world only moves near the camera, so call `cam` after `spawn`. `drive` keeps starting the engine: do not use it for tests of the engine switch or AI drivers.
Saved games: test with `PersistenceSystem.Save` and `RequestSpawn` (collection "Vehicle"), not with JSON, which hides a wrong reading order. `DeserializeSpawn` with JSON crashes the Workbench even for game vehicles. GM_Arland opened as a plain world has no save system: add `SCR_PersistenceSystem` from `GameMasterSystems.conf` to an override of `ChimeraSystemsConfig.conf` for the test.

## Pipeline
`build_all.sh <blender> <python>` builds the model, bakes, exports and makes all textures; `rebuild.sh` leaves out the wear and weapon bakes and runs the checks instead. Then in `Andx_Fennek`: `tools/sync_assets.py` -> `tools/build_addon.py` -> `tools/workbench.py start | validate | import .edds .emat .xob .et .conf`.
Close the Workbench before baking: with 8 GB of graphics memory the bakes hang otherwise.

Surfaces: `bake_surface.py` runs after the export, gives every part its own place on one of two 4096 sheets and writes the `.fbx` files again, so run it after every export. `Ext` holds the outside (276 px/m), `Int` the cabin (589 px/m; felt, cloth and leather 350 px/m, their grain comes from tiled textures). After a change copy the densities from `surface.txt` into `SHEET_METRES` and `SOFT_METRES` in `tools/build_addon.py`. Panels are drawn four times finer and saved at 4096. The sheets are in the second UV set; the first one keeps the camouflage of painted parts. `make_surface_textures.py` turns the bakes into colour, normals, dirt overlay (MCR), layer mask and dust map. `surface()` in `tools/build_addon.py` builds the materials and adds the game's own detail textures (steel, leather, cloth, rubber) by reference.
- Enfusion reads normal maps the DirectX way: green points down (-y).
- The MCR overlay multiplies strongly: stay close to 0.5, or the surface gets white clouds.
- Levels 2 and 3 have no cabin materials of their own; `bake_surface.py` assigns them from level 0. Without that step the cabin takes camouflage colours at a distance.
- The cable reel flap is opened for the bake (`opened()`), or its inside turns black. Parts that only show when something opens need the same.
Ground sensors: `build_bosa.py` -> `bake_guns.py -- BoSA` -> `make_gun_textures.py export/Textures BoSA` -> `export_bosa.py`.
Window covers: `Cover_Windows` in `fennek_extras.py`, texture from `make_mesh_texture.py export/Textures`.
Tape on the number plates: only a second material for `Number_Plate`, texture from `make_tape_texture.py export/Textures`; `Andx_FennekMarkingsComponent` swaps it.
Leaves and conifer: `place_foliage.py` (about 1 minute) writes `Andx_Fennek/tools/foliage.json`, then `tools/build_addon.py`. Run it again when the hull, cover, hatches or roof equipment change. `check_foliage.py` then has to report 0 branches in the cabin (it tests against the inner wall; the distance from the cover alone misses the door edges). The angles are in the engine's order: yaw, then pitch and roll with the opposite sign of the usual matrices.
All pictures (guide, `workshop`, Game Master previews `.tif`) come from the game since 2026-12-26. The Blender renderings (`render_guide.sh`, `render_hq.py`) are no longer used and do not show the new surfaces.
`session_helpers/game_pictures.py OUT_FOLDER [scene ...] [=picture ...]` takes them all on Arland; copy the results by name. Only the Game Master bar and the camouflage menu are cut out of the window pictures by hand. Import new previews before the `master` scene. The world stands still while the Game Master is closed and no soldier is controlled.
A full import rewrites every `.meta` file (last newline, `MeshParams`). If only the `.xob` and `.edds` files were needed, restore them with `git restore -- '*.meta'`.
The Workbench crashes when the scripts are reloaded or the world is opened again after playing on Arland: restart it instead.

`session_helpers/` holds the test scripts. Set `FENNEK_TMP` (a temporary folder with the Python environment in `pv`) and `FENNEK_WS` (the folder that holds `fennek` and `Andx_Fennek`) first. They were written for one machine, so check the paths inside.

## Rules
Reference photos in `refs/` are not to be published, `refs/37` in particular. BWmod files: view only, never copy.
