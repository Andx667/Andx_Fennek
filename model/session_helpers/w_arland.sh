# loads Arland and starts the game mode; Workbench must run
S=${FENNEK_TMP}; source $S/fn.sh; cd ${FENNEK_WS}/Andx_Fennek
$W tool stop >/dev/null 2>&1; sleep 1; timeout 100 $P tools/workbench.py tool open worlds/GameMaster/GM_Arland.ent; sleep 3; timeout 100 $P tools/workbench.py tool play; sleep 18; $W tool gm Nothing | head -1; echo ARLAND
