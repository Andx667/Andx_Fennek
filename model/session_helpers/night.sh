S=${FENNEK_TMP}; cd $S; source fn.sh; cd ${FENNEK_WS}/Andx_Fennek
for seat in ${1:-1 2}; do bash $S/player.sh "" $seat "25 25" >/dev/null; $W tool time 23; $W tool press "TurretADSHold 1" >/dev/null; $W tool gun "aim 90 0">/dev/null; sleep 4; ui n$seat; $W tool gun "sight 1" >/dev/null; sleep 3; ui n${seat}b; $W tool press >/dev/null; done; sheet n n1 n1b n2 n2b
