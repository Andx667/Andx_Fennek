S=${FENNEK_TMP}; cd $S; source fn.sh; cd ${FENNEK_WS}/Andx_Fennek
bash $S/player.sh "" 1 "$1" | head -3; doit "Open cable" 2; doit "Set up sensor" 2; $W tool press "TurretADSHold 1">/dev/null; $W tool gun "aim 0 0" >/dev/null; sleep 2; $W tool gun | head -1; ui u3; $W tool gun "aim 60 -5" >/dev/null; sleep 2; $W tool gun | head -1; ui u4; $W tool press >/dev/null; sheet u u3 u4
