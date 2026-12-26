S=${FENNEK_TMP}; source $S/fn.sh; cd ${FENNEK_WS}/Andx_Fennek; D=Prefabs/Vehicles/Wheeled/Fennek; F=""
for v in "$@"; do G=$(grep -oE '\{[0-9A-F]{16}\}' $D/$v.et.meta | head -1); $W tool stop >/dev/null; sleep 1; $W tool open worlds/Tests/TestFramework/Autotest_GameMode_Plain.ent >/dev/null; sleep 2; $W tool play >/dev/null; sleep 6; $W tool spawn "$G$D/$v.et 20 30" >/dev/null; sleep 2; $W tool time 12 >/dev/null; $W tool cam "-1.1 2.75 1.75 .45 2.2 .35 42" >/dev/null; sleep 2; pic w_$v; F="$F $S/w_$v.png"; done
$P $S/sh.py $S/wpn.jpg 2 950 $F
