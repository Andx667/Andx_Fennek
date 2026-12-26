S=${FENNEK_TMP}; source $S/fn.sh; cd ${FENNEK_WS}/Andx_Fennek
one(){ $W tool find "et $2" | tr -d '\r' | grep "/$2\.et" | head -1; }
shots(){ n=$1; p="$3"; s=$2; echo "$n $p"
 $W tool stop >/dev/null; sleep 2; $W tool open worlds/Tests/TestFramework/Autotest_GameMode_Plain.ent >/dev/null; sleep 3; $W tool play >/dev/null; sleep 8; $W tool spawn "$p 20 30"; sleep 4; $W tool time 12 >/dev/null
 c(){ $W tool cam "$($P -c "import sys;s=float(sys.argv[1]);v=[float(x) for x in sys.argv[2].split()];print(*[round(x*s,2) for x in v[:6]],v[6])" $s "$2")" >/dev/null; sleep 2; pic c_${n}_$1; }
 c f "-5.2 2.4 6.4 0 1.1 0 42"; c r "-4.6 3.2 -6.2 0 1.1 0 42"
 $W tool cam "$4" >/dev/null; sleep 2; pic c_${n}_d
 bash $S/player.sh "$p" 0 "20 30" >/dev/null; $W tool time 12 >/dev/null; sleep 3; pic c_${n}_i; $W tool me | head -3; }
shots fen 1 "$(one x Fennek_1A2)" "-3.6 1.6 3.4 -1 1 1.6 45"
shots din 1.12 "$(one x BWAR_Dingo2A3_3_M2_3FT)" "-3.8 1.7 3.8 -1.1 1.1 1.8 45"
shots box 1.35 "$(one x BWAR_Boxer_APC_M2_3FT)" "-4.1 1.8 5.2 -1.4 1.2 3.2 45"
$W log | grep -E "\(E\)" | grep -iE "Boxer|Dingo|Fennek" | cut -c1-200 | sort | uniq -c | sort -rn | head -8; echo CMP DONE
