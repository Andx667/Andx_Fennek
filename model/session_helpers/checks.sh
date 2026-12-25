# all weapon stations full circle + hatch/door motion, four at a time
cd ${FENNEK_WS}/fennek; B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"; L=export/logs
one(){ if [ $1 = T ]; then "$B" -b fennek_functional.blend -P check_traverse.py -- $2 $3 > $L/trav_$2_$3.txt 2>&1; else "$B" -b fennek_functional.blend -P check_motion.py -- $2 $3 > $L/motion_$2_$3.txt 2>&1; fi; }
i=0; for j in "T A1 GMW" "T A1 MG3" "T A2 M2" "T A2 GMW" "T A2 MG3" "T A2 MG5" "M A1 GMW" "M A1 MG3" "M A2 M2" "M A2 GMW" "M A2 MG3" "M A2 MG5"; do one $j & i=$((i+1)); [ $((i%4)) = 0 ] && wait; done; wait
for f in $L/trav_A*.txt; do echo "== $f"; grep -hA12 "AT REST\|RESULT\|Error" $f | cut -c1-230 | head -14; done
for f in $L/motion_A[12]_*.txt; do echo "== $f $(sed '/hatches open/q' $f | grep -c '^     (')"; grep -h "Error" $f; sed '/hatches open/q' $f | grep "^     (" | head -8 | cut -c1-160; done; echo CHECKED
