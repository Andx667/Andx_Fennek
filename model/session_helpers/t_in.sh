# t_in.sh tag : interior light, driver and gunner seat, standard 1A2
S=${FENNEK_TMP}; source $S/fn.sh; V="{6FAE368B36BDDC00}Prefabs/Vehicles/Wheeled/Fennek/Fennek_1A2.et"
for s in 0 2; do bash $S/player.sh "$V" $s "20 30" >/dev/null 2>&1; $W tool time 12 >/dev/null; sleep 2; pic in_$1_$s; done; sheet in_$1 in_$1_0 in_$1_2
