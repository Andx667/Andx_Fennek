# Fennek hand-over, 2026-12-26

State: `TTT_Fennek` main is pushed (vehicle, JFST, Pionier, weapons, BoSA ground sensors, one fixed console per rear seat).
This folder holds the model scripts, the two main Blender files and the test helpers.

## Setting up on another machine
1. Copy this folder to `fennek` next to `TTT_Fennek`: the scripts expect the two side by side. Copy changes back here before committing.
2. Install Blender 5.3, Python with Pillow, and Arma Reforger Tools.
3. Not included: reference photos (`refs`, sources listed there), render backgrounds (`render_assets`, see `SOURCES.txt`; only needed for pictures), `export` and `renders` (created by the scripts).
4. The addon's `.xob` and `.edds` files are not in git either. Create them with `tools/workbench.py import .edds .emat .xob .et`.

## Open
1. Ground sensors: test with several players on a server, and beyond 10 km. Attaching camouflage and window covers: test on a server too, with players who join later. The same for the sensor on the tripod (late joiners must not see a second one on the mast) and for carrying a tripod, ground sensor or hook over long distances.
2. Listen to the vehicle sounds (engine, horn, wheels, rain): only the files were checked. Trunk, supplies and switches in the cab: test on a server.
3. Conflict: left out on request.
4. Publishing the guide, the Workshop item or the repo: only when asked.

## Lessons
An action in a vehicle is only found if the line of sight enters its sphere from outside: keep the radius smaller than the distance to the eye. Vehicles of the game carry an `InventoryItemComponent` too, so test for `Vehicle` first.
Tests in the Workbench: the world only moves near the camera, so call `cam` after `spawn`. `drive` keeps starting the engine: do not use it for tests of the engine switch or AI drivers.
Saved games: test with `PersistenceSystem.Save` and `RequestSpawn` (collection "Vehicle"), not with JSON, which hides a wrong reading order. `DeserializeSpawn` with JSON crashes the Workbench even for game vehicles. GM_Arland opened as a plain world has no save system: add `SCR_PersistenceSystem` from `GameMasterSystems.conf` to an override of `ChimeraSystemsConfig.conf` for the test.

## Pipeline
`build_fennek_functional.py` -> `bake_guns.py`, `make_gun_textures.py` -> `export_fennek.py` -> `write_manifest.py`, `make_palette_texture.py`, `verify_export.py`; then in `TTT_Fennek`: `tools/sync_assets.py` -> `tools/build_addon.py` -> `tools/workbench.py start | validate | import .edds .emat .xob .et`.
Ground sensors: `build_bosa.py` -> `bake_guns.py -- BoSA` -> `make_gun_textures.py export/Textures BoSA` -> `export_bosa.py`.
Window covers: `Cover_Windows` in `fennek_extras.py`, texture from `make_mesh_texture.py export/Textures`.
Leaves and conifer: `place_foliage.py` (about 1 minute) writes `TTT_Fennek/tools/foliage.json`, then `tools/build_addon.py`. Run it again when the hull, cover, hatches or roof equipment change. The angles are in the engine's order: yaw, then pitch and roll with the opposite sign of the usual matrices.
Guide pictures: `render_guide.sh`. Close the Workbench first (4 GB graphics memory).
In-game pictures: `session_helpers/game_pictures.py OUT_FOLDER [name ...]` takes them all on Arland; only the Game Master bar is cut out by hand.
A full import rewrites every `.meta` file (last newline, `MeshParams`). If only the `.xob` and `.edds` files were needed, restore them with `git restore -- '*.meta'`.
The Workbench crashes when the scripts are reloaded or the world is opened again after playing on Arland: restart it instead.

`session_helpers/` holds the test scripts. Set `FENNEK_TMP` (a temporary folder with the Python environment in `pv`) and `FENNEK_WS` (the folder that holds `fennek` and `TTT_Fennek`) first. They were written for one machine, so check the paths inside.

## Rules
Reference photos in `refs/` are not to be published, `refs/37` in particular. BWmod files: view only, never copy.
