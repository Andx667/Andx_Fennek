# fire.sh prefab prefix : gunner in, fires gun at the ground 100 m ahead, pictures, log errors
cd ${FENNEK_WS}/Andx_Fennek; S=${FENNEK_TMP}; P=$S/pv/Scripts/python.exe; W="timeout 60 $P tools/workbench.py"
L="$(ls -td $HOME/Documents/My\ Games/ArmaReforgerWorkbench/logs/*/ | head -1)console.log"
bash $S/t1.sh "$1" "128 60"; $W tool crew 2 >/dev/null; sleep 3; n=$(wc -l < "$L"); $W tool gun "aim 0 -1.2" >/dev/null; sleep 2
$W tool cam "2.6 3.0 -1.5 0.5 1.8 4 55" >/dev/null; sleep 3; $W tool gun "fire 1" >/dev/null; $W tool shot $2_1 >/dev/null; sleep 0.7; $W tool shot $2_2 >/dev/null; sleep 1; $W tool shot $2_3 >/dev/null; $W tool gun "fire 0" | grep -o "[a-zA-Z_0-9]*.et\" rounds.*"; sleep 1
$W tool cam "1.2 3.4 1.8 0.4 2.2 0.4 50" >/dev/null; sleep 2; $W tool shot $2_4 >/dev/null; sleep 1
tail -n +$n "$L" | grep -E "\((E|W)\)" | cut -c16-260 | sort | uniq -c | head -8
$P - $S $2 <<'PY'
from PIL import Image
import sys
S,n=sys.argv[1:]; o=Image.new('RGB',(1920,1080))
for i in range(4): o.paste(Image.open(f'$HOME/Documents/My Games/ArmaReforgerWorkbench/profile/{n}_{i+1}.png').convert('RGB').resize((960,540)),(960*(i%2),540*(i//2)))
o.save(f'{S}/{n}.png')
PY
