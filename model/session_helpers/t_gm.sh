S=${FENNEK_TMP}; source $S/fn.sh; cd ${FENNEK_WS}/Andx_Fennek
# driver's screen in reverse and wreck
$W tool crew 0 >/dev/null; sleep 2; $W tool drive "0 0.3 0 0"; sleep 2; pic a2rev; $W tool drive "0 0 0 1" >/dev/null; $W tool stop >/dev/null; sleep 2
$W tool open worlds/Tests/TestFramework/Autotest_GameMode_Plain.ent >/dev/null; sleep 3; $W tool play >/dev/null; sleep 8; $W tool spawn "{6FAE368B36BDDC00}Prefabs/Vehicles/Wheeled/Fennek/Fennek_1A2.et 0 30"; sleep 2
$W tool time 12 >/dev/null; $W tool health "all 0" | head -c 200; sleep 6; $W tool cam "-5.6 2.4 7.6 0 1 0 40"; sleep 1; pic a2wreck; $W tool stop >/dev/null; sleep 2; sheet a2w a2rev a2wreck; echo WRECK DONE
timeout 200 $P tools/workbench.py tool open worlds/GameMaster/GM_Arland.ent; sleep 5; timeout 200 $P tools/workbench.py tool play; sleep 25; $W tool gm Fennek; sleep 8; ui gmui; $W log | grep -E "SCRIPT.*\(E\)|crashed" | tail -4; echo GM DONE
