S=${FENNEK_TMP}; source $S/fn.sh; cd ${FENNEK_WS}/Andx_Fennek
$W tool time 12; $W tool user "-1.6 0 -3.2" >/dev/null; sleep 1; doit "Andx_FennekReelFlapAction" 3; doit "Andx_FennekSensorAction" 4; echo "connected:"; ac "Fennek\(ReelFlap\|Sensor\|Tripod\)Action"
$W tool cam "-2.0 1.4 -4.9 -0.75 0.45 -2.75 45"; sleep 2; pic tr_a; $W tool cam "-4.5 2.2 -8 -0.8 0.6 -3 50"; sleep 1; pic tr_b; sheet tr tr_a tr_b
doit "Andx_FennekSensorAction" 3; echo "stowed:"; ac "FennekReelFlapAction"; echo TRIP DONE
