#!/bin/bash
# Rebuilds model, textures and exports, then runs every check. Usage: bash build_all.sh <blender.exe> <python with numpy+Pillow>
cd "$(dirname "$0")" || exit 1; B="$1"; P="$2"; L=export/logs; mkdir -p $L export/Textures
"$B" -b fennek_functional.blend -P bake_wear.py   # wear maps for the paint
( "$P" make_textures.py export/Textures & "$P" make_interior_textures.py export/Textures & "$P" make_cover_texture.py export/Textures & "$P" make_mesh_texture.py export/Textures & "$P" make_reticle.py & "$P" make_sign_textures.py export/Textures & "$B" -b --factory-startup -P build_fennek_functional.py > $L/build.txt 2>&1 & wait )
( "$B" -b fennek_functional.blend -P export_fennek.py > $L/export.txt 2>&1 & "$B" -b fennek_functional.blend -P check_motion.py -- A1 GMW > $L/motion_A1_GMW.txt 2>&1 & wait )
"$B" -b export/fennek_export.blend -P write_manifest.py > $L/manifest.txt 2>&1
( "$P" make_palette_texture.py export/Textures & "$B" -b --factory-startup -P verify_export.py > $L/verify.txt 2>&1 & "$B" -b fennek_functional.blend -P check_motion.py -- A1 MG3 > $L/motion_A1_MG3.txt 2>&1 & wait )
for g in M2 MG3 MG5 GMW; do "$B" -b fennek_functional.blend -P bake_guns.py -- $g > $L/bake_$g.txt 2>&1 & done; wait; "$P" make_gun_textures.py export/Textures
( for w in M2 GMW MG3; do "$B" -b fennek_functional.blend -P check_motion.py -- A2 $w > $L/motion_A2_$w.txt 2>&1 & done; wait )
grep -nE "Error|Traceback|wrong weights" $L/*.txt && exit 1
grep -hE "HULL|TRIS|DECAL" $L/build.txt; for w in A1_GMW A1_MG3 A2_M2 A2_GMW A2_MG3; do echo "motion $w, hatches closed: $(sed '/hatches open/q' $L/motion_$w.txt | grep -c "^     (") contacts"; done; echo "FBX re-imported: $(grep -c '^==' $L/verify.txt)"
