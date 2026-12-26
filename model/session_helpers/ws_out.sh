# outside pictures on Arland (Workbench + Arland running, window enlarged): ws_out.sh
S=${FENNEK_TMP}; source $S/fn.sh; cd ${FENNEK_WS}/Andx_Fennek; D=Prefabs/Vehicles/Wheeled/Fennek
sp(){ G=$(grep -oE '\{[0-9A-F]{16}\}' $D/$1.et.meta | head -1); $W tool spawn "$G$D/$1.et $2" >/dev/null; sleep 3; }
sh(){ $W tool cam "$2" >/dev/null; sleep 3; pic $1; mv $S/$1.png $S/shots/; }
$W tool time 12 >/dev/null
sp Fennek_1A1 "3000 1600 200"; sh nato "4.6 1.7 7 0 1.1 0.2 40"; $W tool signal "Fennek_Mast_Lift 1" | head -1; sleep 8; sh mast "5.0 2.6 -6.4 0 1.9 0 42"
sp Fennek_1A1_cover "2960 1640 160"; sh cover "4.6 1.7 7 0 1.1 0.2 40"
sp Fennek_1A1_tropentarn "3080 1600 250"; sh sand "-4.6 1.7 7 0 1.1 0.2 40"
sp Fennek_1A2 "2900 1680 150"; sh terrain "4.8 1.5 7.4 0 1.2 0.2 42"
echo OUT DONE
