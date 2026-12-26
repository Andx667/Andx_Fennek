cd ${FENNEK_WS}/fennek; S=${FENNEK_TMP}; P=$S/pv/Scripts/python.exe
for v in tripod=03_tripod weapon_M2=05_weapon_station_m2; do "/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --factory-startup -P render_hq.py -- ${v%%=*} 1920 96 _w 2>&1 | grep -E "Error:|HQ saved"
$P -c "from PIL import Image;import sys
im=Image.open(sys.argv[1]).convert('RGB'); w,h=im.size; H=w*9//16; t=(h-H)//2; im.crop((0,t,w,t+H)).save(sys.argv[2],quality=90,optimize=True,progressive=True)" renders/hq_${v%%=*}_w.png ../Andx_Fennek/workshop/${v##*=}.jpg; done; echo WS DONE
