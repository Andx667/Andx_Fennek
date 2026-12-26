S=${FENNEK_TMP}; cd ${FENNEK_WS}/Andx_Fennek
bash $S/player.sh "{6FAE368B36BDDC00}Prefabs/Vehicles/Wheeled/Fennek/Fennek_1A2.et" 2 "0 30"; source $S/fn.sh
$W tool time 12; $W tool gun "aim 0 0" >/dev/null; $W tool gun "ads 1" >/dev/null; sleep 2; pic a2s0; $W tool gun | cut -c1-330 | head -2
$W tool gun "select 1" >/dev/null; $W tool gun "fire 1" >/dev/null; sleep 1; $W tool gun "fire 0" >/dev/null; $W tool gun | grep rounds
$W tool gun "ads 0" >/dev/null; $W tool gun "aim 90 0" >/dev/null; sleep 2; $W tool gun "select 0" | head -c 60; sleep 1; $W tool gun "fire 1" >/dev/null; sleep 1; $W tool gun "fire 0" >/dev/null; $W tool gun | grep -E "rounds|muzzle"
sleep 2; $W tool gun "ads 1" >/dev/null; sleep 2; pic a2s1; sheet a2s a2s0 a2s1; echo A2 DONE
