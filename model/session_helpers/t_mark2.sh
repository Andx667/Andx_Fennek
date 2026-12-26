S=${FENNEK_TMP}; source $S/fn.sh; cd ${FENNEK_WS}/Andx_Fennek
$W tool stop >/dev/null; sleep 2; $W tool open worlds/Tests/TestFramework/Autotest_GameMode_Plain.ent >/dev/null; sleep 3; $W tool play >/dev/null; sleep 8
$W tool spawn "{24FB7E3453C9B94C}Prefabs/Vehicles/Wheeled/Fennek/Fennek_1A1.et 0 0"; sleep 3
N="-0.9 0.95 -3.9 -0.32 0.5 -2.3 35"
$W tool time 12; $W tool cam "$N"; sleep 2; pic mk_day
$W tool time 23; sleep 3; pic mk_off
$W tool lights SearchLight | tail -1; sleep 2; pic mk_on; $W tool cam "-4 1.7 -20 0 1 0 30"; sleep 2; pic mk_far; sheet mk mk_day mk_off mk_on mk_far; echo MARK DONE
