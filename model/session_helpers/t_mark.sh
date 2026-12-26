S=${FENNEK_TMP}; source $S/fn.sh; cd ${FENNEK_WS}/Andx_Fennek
$W tool time 23; $W tool cam "-0.9 1.0 -4.2 -0.32 0.5 -2.3 35"; sleep 1; pic mk_off
$W tool crew 0 >/dev/null; sleep 2; doit onvoy 1; $W tool lights | tail -1; $W tool cam "-0.9 1.0 -4.2 -0.32 0.5 -2.3 35"; sleep 1; pic mk_on; $W tool cam "-6 1.7 -22 0 1 0 40"; sleep 1; pic mk_far
doit onvoy 1; $W tool lights | tail -1; $W tool time 12; $W tool cam "-0.9 1.0 -4.2 -0.32 0.5 -2.3 35"; sleep 1; pic mk_day; sheet mk mk_off mk_on mk_far mk_day; echo MARK DONE
