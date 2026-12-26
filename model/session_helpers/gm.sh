S=${FENNEK_TMP}; source $S/fn.sh; cd ${FENNEK_WS}/Andx_Fennek
bash $S/restart.sh | tail -1; $W log | grep "SCRIPT.*(E)" | head -2; timeout 200 $P tools/workbench.py tool open worlds/GameMaster/GM_Arland.ent; sleep 5; timeout 200 $P tools/workbench.py tool play; sleep 25; $W tool gm Nothing >/dev/null; sleep 8
