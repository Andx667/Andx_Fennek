# t_var.sh : every paint scheme and role from one angle
S=${FENNEK_TMP}; source $S/fn.sh; cd ${FENNEK_WS}/Andx_Fennek; D=Prefabs/Vehicles/Wheeled/Fennek; F=""
for v in "$@"; do G=$(grep -oE '\{[0-9A-F]{16}\}' $D/$v.et.meta | head -1); $W tool stop >/dev/null; sleep 1; $W tool open worlds/Tests/TestFramework/Autotest_GameMode_Plain.ent >/dev/null; sleep 2; $W tool play >/dev/null; sleep 6; $W tool spawn "$G$D/$v.et 20 30" >/dev/null; sleep 2; $W tool time 12 >/dev/null; $W tool cam "-4.2 2.1 4.6 -.3 1 .6 48" >/dev/null; sleep 2; pic v_$v; F="$F $S/v_$v.png"; done
$P $S/sh.py $S/var.jpg 3 640 $F; $W log | grep -E "\(E\)" | grep -iE "fennek|script" | cut -c1-180 | sort | uniq -c | tail -4
