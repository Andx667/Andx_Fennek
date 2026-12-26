S=${FENNEK_TMP}; source $S/fn.sh; cd ${FENNEK_WS}/Andx_Fennek; U="{4597626AF36C0858}Prefabs/Vehicles/Wheeled/Ural4320/Ural4320.et"
$W tool stop >/dev/null; sleep 2; $W tool open worlds/Tests/TestFramework/Autotest_GameMode_Plain.ent >/dev/null; sleep 2; $W tool play >/dev/null; sleep 7; $W tool spawn "{6FAE368B36BDDC00}Prefabs/Vehicles/Wheeled/Fennek/Fennek_1A2.et 20 30" >/dev/null; sleep 2
$W tool user "1 0 -3.6" >/dev/null; sleep 1; doit GroundSensorStoreAction 1; $W tool user "4 0 -6" >/dev/null; sleep 1; doit GroundSensorAction 1; $W tool crew ${1:-1}; sleep 3; $W tool me | cut -c1-30
$W tool convoy "10 -15 90 15 $U $U"; sleep 9; ui bo_u; $W tool reports; $W tool convoy; sleep 5; doit GroundSensorReadAction 1; ui bo_v; echo HINT DONE
