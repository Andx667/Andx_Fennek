# wreck of three variants on the platform, then sight pictures of the 1A2 with each gun and the reversing screen
S=${FENNEK_TMP}; source $S/fn.sh; cd ${FENNEK_WS}/Andx_Fennek; D=Prefabs/Vehicles/Wheeled/Fennek
w(){ $W tool stop >/dev/null; sleep 2; $W tool open worlds/Tests/TestFramework/Autotest_GameMode_Plain.ent >/dev/null; sleep 3; $W tool play >/dev/null; sleep 8; $W tool spawn "$1 20 30"; sleep 2; $W tool time 12 >/dev/null; $W tool health "all 0" | head -1; sleep 5; $W tool cam "-5.6 2.4 7.6 0 1 0 40"; sleep 1; pic $2; }
w "{6FAE368B36BDDC00}$D/Fennek_1A2.et" w1; w "{24FB7E3453C9B94C}$D/Fennek_1A1.et" w2; w "{66DD028811097AB6}$D/Fennek_1A1_cover.et" w3
s(){ bash $S/player.sh "$1" 2 "20 30" | head -1; $W tool time 12 >/dev/null; $W tool press "TurretADSHold 1" >/dev/null; sleep 2; pic $2; $W tool press >/dev/null; }
s "{6FAE368B36BDDC00}$D/Fennek_1A2.et" s1; s "{253366EABCE41C2A}$D/Fennek_1A2_GMW.et" s2; s "{3FB7708705C861CB}$D/Fennek_1A2_MG3.et" s3; s "{24FB7E3453C9B94C}$D/Fennek_1A1.et" s4
bash $S/player.sh "{6FAE368B36BDDC00}$D/Fennek_1A2.et" 0 "20 30" | head -1; $W tool press "CarBrake 1" >/dev/null; sleep 3; pic s5; $W tool press >/dev/null
sheet wr w1 w2 w3 s5; sheet si s1 s2 s3 s4; $W log | grep -E "SCRIPT.*\(E\)|crashed|Unexpected" | tail -4; echo W DONE
