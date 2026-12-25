cd ${FENNEK_WS}/fennek; S=${FENNEK_TMP}; B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"; date +%T
"$B" -b --factory-startup -P build_fennek_functional.py > export/logs/build.txt 2>&1; date +%T; grep -hE "Error|line [0-9]+|TRIS" export/logs/build.txt; grep -q TRIS export/logs/build.txt || exit 1
(for g in M2 MG3 MG5 GMW; do "$B" -b fennek_functional.blend -P bake_guns.py -- $g > export/logs/bake_$g.txt 2>&1; done; grep -hE "Error|BAKED|baked|line " export/logs/bake_*.txt; $S/pv/Scripts/python.exe make_gun_textures.py export/Textures; date +%T; echo TEXTURED) &
bash $S/checks3.sh > $S/checks.txt 2>&1; date +%T; echo CHECKS; wait; echo REBUILT
