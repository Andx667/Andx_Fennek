# door.sh seat door side(-1.9/1.9) z camx
S=${FENNEK_TMP}; cd $S; source fn.sh; cd ${FENNEK_WS}/Andx_Fennek
$W tool user "$3 0 $4" >/dev/null; sleep 2; $W tool cam "$5 2 3 0 1 0 50" >/dev/null; sleep 1
$W tool seat "in $1 $2"; sleep 0.5; pic g1; sleep 3; $W tool seat;  pic g2; $W tool seat "out $2"; for i in 3 4 5 6; do sleep 0.4; pic g$i; $W tool seat; done; sheet $6 g1 g2 g3 g4 g5 g6
