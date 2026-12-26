S=${FENNEK_TMP}; cd $S; source fn.sh; cd ${FENNEK_WS}/Andx_Fennek
bash $S/t1.sh | tail -8 | grep -v "mass\|simul"; for i in 0 1 2; do $W tool crew $i >/dev/null; sleep 2; $W tool seat "turnout 1" >/dev/null; sleep 1; $W tool seat; done; sleep 1
bash $S/view.sh q1 "-3 3 2.5 0 1.9 0 45";bash $S/view.sh q2 "3 3 -2 0 1.9 0 45";bash $S/view.sh q3 "0 5.5 0.1 0 1.9 0.1 40"; bash $S/view.sh q4 "-3.5 2.2 0 0 1.9 0 40"; sheet q q1 q2 q3 q4
