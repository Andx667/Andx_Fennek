# in a running world with terrain: take a station out, carry, set up, convoy, reports
S=${FENNEK_TMP}; source $S/fn.sh; cd ${FENNEK_WS}/Andx_Fennek
V="${1:-{6FAE368B36BDDC00\}Prefabs/Vehicles/Wheeled/Fennek/Fennek_1A2.et} ${2:-3000 1600 200}"; U="{4597626AF36C0858}Prefabs/Vehicles/Wheeled/Ural4320/Ural4320.et"; H="{33AB44A084BAA0CD}Prefabs/Vehicles/Wheeled/M998/M1025_base.et"
$W tool spawn "$V"; sleep 2; $W tool time 12 >/dev/null; $W tool user "1.0 0 -3.6"; sleep 1; echo "== start"; ac GroundSensor
doit "GroundSensorStoreAction" 1; echo "== carried"; ac GroundSensor; $W tool cam "-1.4 1.5 -5.4 1.0 0.7 -3.3 45" >/dev/null; sleep 1; pic bo_c
$W tool user "4 0 -8" >/dev/null; sleep 1; doit "GroundSensorAction" 1; echo "== set up"; ac GroundSensor; $W tool cam "2.4 .8 -6.4 4.0 0.35 -7.55 45" >/dev/null; sleep 1; pic bo_s
$W tool convoy "-40 -25 90 40 $U $U $H"; sleep 5; $W tool cam "8 2.5 -3 -4 0.5 -14 60" >/dev/null; sleep 1; pic bo_d; $W tool reports; sleep 8; $W tool reports; $W tool convoy >/dev/null
$W tool user "1.0 0 -3.6" >/dev/null; doit "GroundSensorAction" 2; ac GroundSensor; doit "GroundSensorStowAction" 1; echo "== stowed"; ac GroundSensor
$W log | grep "(E)" | grep -i "fennek\|virtual\|script" | grep -v "Net API" | cut -c1-200 | sort | uniq -c | tail -5; $P $S/sh.py $S/bosa.jpg 2 1000 $S/bo_c.png $S/bo_s.png $S/bo_d.png; echo BOSA TEST DONE
