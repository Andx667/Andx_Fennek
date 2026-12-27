#!/bin/bash
# Rebuilds model, bakes, exports and textures; rebuild.sh runs the checks. Close the Workbench first: the bakes hang without free graphics memory. Usage: bash build_all.sh <blender.exe> <python with numpy+Pillow>
cd "$(dirname "$0")" || exit 1; B="$1"; P="$2"; L=export/logs; T=export/Textures; mkdir -p $L $T
"$B" -b --factory-startup -P build_fennek_functional.py > $L/build.txt 2>&1; grep -E "TRIS|Error" $L/build.txt
( "$B" -b fennek_functional.blend -P export_fennek.py > $L/export.txt 2>&1 ) &
( "$B" -b fennek_functional.blend -P bake_wear.py > $L/wear.txt 2>&1; for g in M2 MG3 MG5 GMW; do "$B" -b fennek_functional.blend -P bake_guns.py -- $g > $L/gun_$g.txt 2>&1; done; "$B" -b fennek_bosa.blend -P bake_guns.py -- BoSA > $L/gun_BoSA.txt 2>&1 ) &
wait
"$B" -b export/fennek_export.blend -P write_manifest.py > $L/manifest.txt 2>&1
"$B" -b --factory-startup fennek_functional.blend -P mirror_panes.py > $L/panes.txt 2>&1   # adds the mirrors to the manifest
"$B" -b export/fennek_export.blend -P bake_surface.py > $L/surface.txt 2>&1   # gives every part its place on the two sheets and writes the .fbx files again
"$P" make_palette_texture.py $T   # first: the others read palette.json
"$P" make_textures.py $T & "$P" make_gun_textures.py $T M2 MG3 MG5 GMW BoSA & "$P" make_interior_textures.py $T & "$P" make_cover_texture.py $T &
wait; "$P" make_mesh_texture.py $T & "$P" make_tape_texture.py $T & "$P" make_reticle.py & "$P" make_sign_textures.py $T & "$P" make_surface_textures.py $T Ext & "$P" make_surface_textures.py $T Int &
wait; grep -nE "Error|Traceback" $L/{build,export,wear,manifest,panes,surface}.txt $L/gun_*.txt | grep -v HIP && exit 1; echo "done: now sync_assets.py, build_addon.py and workbench.py import in Andx_Fennek"
