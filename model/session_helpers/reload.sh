S=${FENNEK_TMP}; source $S/fn.sh
bash $S/player.sh "$1" 2 >/dev/null 2>&1; r(){ $W tool gun | grep -o "rounds.*selected" | tr '\n' ' '; echo; }
$W tool press "TurretADSHold 1" >/dev/null; sleep 1; r; $W tool press "TurretFire 1" >/dev/null; sleep ${2:-12}; $W tool press "TurretFire 0" >/dev/null; r; ui u1; sleep 10; r; $W tool press "TurretFire 1" >/dev/null; sleep 1; $W tool press "TurretFire 0" >/dev/null; r; ui u2
