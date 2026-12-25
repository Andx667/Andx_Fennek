# pg.sh out "GUN|cam/target/lens" ... : previews side by side
cd ${FENNEK_WS}/fennek; S=${FENNEK_TMP}; B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"; o=$1; shift; i=0; L=""
for a in "$@"; do i=$((i+1)); "$B" -b --factory-startup -P preview_guns.py -- ${a%%|*} $S/pg_$i.png ${a#*|} > $S/pg_$i.txt 2>&1 & L="$L $S/pg_$i.png"; done; wait
grep -hE "Error|  line" $S/pg_[1-$i].txt; cd $S; pv/Scripts/python.exe cs.py $o 2 960 $(for k in $(seq $i); do echo pg_$k.png; done) >/dev/null
