# t_look.sh tag : outside pictures of the 1A2 and the two inside views
S=${FENNEK_TMP}; source $S/fn.sh; t=$1; V="{6FAE368B36BDDC00}Prefabs/Vehicles/Wheeled/Fennek/Fennek_1A2.et"
bash $S/player.sh "$V" 0 "20 30" >/dev/null 2>&1; $W tool time 12 >/dev/null; sleep 2; pic ${t}_i0
$W tool stop >/dev/null; sleep 1; $W tool open worlds/Tests/TestFramework/Autotest_GameMode_Plain.ent >/dev/null; sleep 3; $W tool play >/dev/null; sleep 7; $W tool spawn "$V 20 30"; sleep 2; $W tool time 12 >/dev/null
for x in "o1|-5.2 2.4 6.4 0 1.1 0 42" "o2|-3.6 1.6 3.4 -1 1 1.6 45" "o3|3.9 2.9 -4.6 0 1.2 -.8 45"; do $W tool cam "${x#*|}" >/dev/null; sleep 2; pic ${t}_${x%%|*}; done
$W log | grep -E "\(E\)" | grep -iE "emat|fennek|material" | cut -c1-200 | sort | uniq -c | tail -5; $P $S/sh.py $S/$t.jpg 2 900 $S/${t}_o1.png $S/${t}_o2.png $S/${t}_o3.png $S/${t}_i0.png
