# Fennek hand-over, 2026-12-25

State: `TTT_Fennek` main is pushed (vehicle, JFST, Pionier, weapons, BoSA ground sensors, one fixed console per rear seat).
This folder holds the model scripts, the two main Blender files and the test helpers.

## Setting up on another machine
1. Copy this folder to `fennek` next to `TTT_Fennek`: the scripts expect the two side by side. Copy changes back here before committing.
2. Install Blender 5.3, Python with Pillow, and Arma Reforger Tools.
3. Not included: reference photos (`refs`, sources listed there), render backgrounds (`render_assets`, see `SOURCES.txt`; only needed for pictures), `export` and `renders` (created by the scripts).
4. The addon's `.xob` and `.edds` files are not in git either. Create them with `tools/workbench.py import .edds .emat .xob .et`.

## Open
1. Retake the in-game pictures; they still show the old paint, weapons and console: `docs/images/game-{driver,hatch,master,night,sensor,smoke,terrain}.jpg`, `workshop/{01,02,04,06,07,08,09,10}_*.jpg`, `workshop/preview.jpg`. `session_helpers/ws_out.sh` is an untested start for the outside ones (Arland).
2. Ground sensors: test with several players on a server, and beyond 10 km.
3. Publishing the guide, the Workshop item or the repo: only when asked.

## Pipeline
`build_fennek_functional.py` -> `bake_guns.py`, `make_gun_textures.py` -> `export_fennek.py` -> `write_manifest.py`, `make_palette_texture.py`, `verify_export.py`; then in `TTT_Fennek`: `tools/sync_assets.py` -> `tools/build_addon.py` -> `tools/workbench.py start | validate | import .edds .emat .xob .et`.
Ground sensors: `build_bosa.py` -> `bake_guns.py -- BoSA` -> `make_gun_textures.py export/Textures BoSA` -> `export_bosa.py`.
Guide pictures: `render_guide.sh`. Close the Workbench first (4 GB graphics memory).
Import can strip the last newline of the `emat.meta` files in nested `Data` folders: add it again before committing.

`session_helpers/` holds the test scripts. Set `FENNEK_TMP` (a temporary folder with the Python environment in `pv`) and `FENNEK_WS` (the folder that holds `fennek` and `TTT_Fennek`) first. They were written for one machine, so check the paths inside.

## Rules
Reference photos in `refs/` are not to be published, `refs/37` in particular. BWmod files: view only, never copy.
