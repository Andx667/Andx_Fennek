cd ${FENNEK_WS}/fennek; S=${FENNEK_TMP}; P=$S/pv/Scripts/python.exe; L=export/logs
B(){ "/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" "$@"; }
B -b --factory-startup -P build_fennek_functional.py > $L/build.txt 2>&1; grep -E "TRIS|Error" $L/build.txt
( B -b fennek_functional.blend -P check_motion.py -- JFST MG3 > $L/motion_JFST_MG3.txt 2>&1; grep -vE "clear|quit|^$|MG3_|WS_|blend |Blender" $L/motion_JFST_MG3.txt | cut -c1-150 | head -30 ) &
B -b fennek_functional.blend -P export_fennek.py > $L/export.txt 2>&1; B -b export/fennek_export.blend -P write_manifest.py > $L/manifest.txt 2>&1; $P make_palette_texture.py export/Textures; wait
grep -hE "Error|Traceback" $L/{export,manifest}.txt; tail -1 $L/manifest.txt; echo EXPORTED
B -b --factory-startup -P verify_export.py > $L/verify.txt 2>&1; grep -hE "Error|Traceback|wrong weights" $L/verify.txt; echo "FBX re-imported: $(grep -c '^==' $L/verify.txt)"
