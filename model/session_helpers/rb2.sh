cd ${FENNEK_WS}/fennek; S=${FENNEK_TMP}; P=$S/pv/Scripts/python.exe; L=export/logs
B(){ "/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" "$@"; }
B -b --factory-startup -P build_fennek_functional.py > $L/build.txt 2>&1; grep -E "TRIS|Error" $L/build.txt
t(){ B -b fennek_functional.blend -P check_traverse.py -- $* 2>&1 | grep -E "RESULT|elev|Error" > $L/trav_$(echo $*|tr ' ' _).txt; }
( B -b fennek_functional.blend -P export_fennek.py > $L/export.txt 2>&1; B -b export/fennek_export.blend -P write_manifest.py > $L/manifest.txt 2>&1; $P make_palette_texture.py export/Textures; echo EXPORTED; B -b --factory-startup -P verify_export.py > $L/verify.txt 2>&1 ) &
( B -b fennek_functional.blend -P check_motion.py -- JFST MG3 > $L/motion_JFST_MG3.txt 2>&1; grep -vE "clear|quit|^$|MG3_|WS_|blend " $L/motion_JFST_MG3.txt | cut -c1-150 | head -30; t JFST MG3; t JFST GMW; t JFST MG3 open ) &
( B -b fennek_functional.blend -P render_roles.py -- JFST MG3 head headb edge 2>&1 | grep Error; t PI MG3; t PI GMW; t PI MG3 open; t A2 MG5 ) & ( t PIA2 M2; t A2 MG5 open; t PIA2 M2 open ) & wait
grep -hE "Error|Traceback|wrong weights" $L/{export,manifest,verify}.txt; tail -1 $L/manifest.txt; echo "FBX re-imported: $(grep -c '^==' $L/verify.txt)"
for f in $L/trav_*; do echo "== $f"; head -14 $f | cut -c1-260; done; echo RB DONE
