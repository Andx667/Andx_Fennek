S=${FENNEK_TMP}; cd $S; source fn.sh; cd ${FENNEK_WS}/Andx_Fennek
bash $S/player.sh "" 0 "60 60" | tail -1; $W tool drive "0 0 0 0"; sleep 1; ui r1; $W tool drive "0 1 0 0"; sleep 5; ui r2; $W tool report | sed -n 2,6p; $W tool drive "0 0 0 1"; sleep 2; ui r3; sleep 5; ui r4; sheet r r1 r2 r3 r4
