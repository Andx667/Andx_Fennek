# player.sh prefab seat : world with a player, player sits in the vehicle. Then use pic/press
S=${FENNEK_TMP}; source $S/fn.sh; cd ${FENNEK_WS}/Andx_Fennek
$W tool stop >/dev/null; sleep 2; $W tool open worlds/Tests/TestFramework/Autotest_GameMode_Plain.ent >/dev/null; sleep 3; $W tool play >/dev/null; sleep 8
$W tool spawn "${1:-{6FAE368B36BDDC00\}Prefabs/Vehicles/Wheeled/Fennek/Fennek_1A2.et} ${3:-0 0}"; sleep 2; $W tool crew $2; sleep 3; $W tool me | cut -c1-40; sleep 2
