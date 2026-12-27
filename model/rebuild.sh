#!/bin/bash
# Model, export and all checks without the wear and weapon bakes. Close the Workbench first. Usage: bash rebuild.sh <blender.exe> <python>
cd "$(dirname "$0")" || exit 1; B="$1"; P="$2"; L=export/logs; rm -f $L/motion_*.txt $L/trav_*.txt
"$B" -b --factory-startup -P build_fennek_functional.py > $L/build.txt 2>&1; grep -E "TRIS|Error" $L/build.txt
c(){ "$B" -b fennek_functional.blend -P check_motion.py -- $* > $L/motion_$(echo $*|tr ' ' _).txt 2>&1; }
( "$B" -b fennek_functional.blend -P export_fennek.py > $L/export.txt 2>&1; "$B" -b export/fennek_export.blend -P write_manifest.py > $L/manifest.txt 2>&1; "$B" -b --factory-startup fennek_functional.blend -P mirror_panes.py > $L/panes.txt 2>&1; "$B" -b export/fennek_export.blend -P bake_surface.py > $L/surface.txt 2>&1; "$P" make_palette_texture.py export/Textures; "$P" make_surface_textures.py export/Textures Ext; "$P" make_surface_textures.py export/Textures Int; "$B" -b --factory-startup -P verify_export.py > $L/verify.txt 2>&1 ) &
( c A1 GMW; c A2 M2; c PI MG3 ) & ( c A1 MG3; c A2 GMW; c A2 MG3 ) & ( c JFST MG3; c PIA2 M2; c A2 MG5 ) & wait
grep -nE "Error|Traceback|wrong weights" $L/{build,export,manifest,panes,surface,verify}.txt $L/motion_*.txt; tail -1 $L/manifest.txt; echo "FBX re-imported: $(grep -c '^==' $L/verify.txt)"
for f in $L/motion_*.txt; do echo "== $f"; grep -E "^     \(|^---" $f; done
