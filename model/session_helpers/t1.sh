# t1.sh [prefab] : import what changed (IMP=.et), fresh world, spawn, errors
cd ${FENNEK_WS}/Andx_Fennek; S=${FENNEK_TMP}; P=$S/pv/Scripts/python.exe; W="timeout 400 $P tools/workbench.py"
if $W tool find "et Fennek_1A2" 2>&1 | grep -q "Error"; then echo "(re)start Workbench"; $W start | tail -1; sleep 5; fi
L="$(ls -td $HOME/Documents/My\ Games/ArmaReforgerWorkbench/logs/*/ | head -1)console.log"
$W tool stop >/dev/null; sleep 2; for k in ${IMP:-.et}; do $W import $k | grep -v "^$" | cut -c1-200; done; n=$(wc -l < "$L"); $W tool open worlds/MP/MpTest/MpTest_Basic.ent >/dev/null; sleep 2; $W tool play >/dev/null; sleep 6; $W tool spawn "${1:-{6FAE368B36BDDC00\}Prefabs/Vehicles/Wheeled/Fennek/Fennek_1A2.et} ${2:-128 128}"; sleep 3; $W tool report | grep -E "mass 1|simulation"; $W tool drive "1 0 0 0" >/dev/null
tail -n +$n "$L" | grep -E "\((E|W)\)" | grep -v "Rally\|obsolete\|LogiLED\|No GameMode" | cut -c1-260 | sort | uniq -c | head -20
