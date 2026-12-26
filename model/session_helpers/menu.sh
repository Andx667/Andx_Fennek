# menu pictures and guide pictures of the new variants; args: view=name ...
cd ${FENNEK_WS}/fennek; S=${FENNEK_TMP}; P=$S/pv/Scripts/python.exe
for v in "$@"; do "/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --factory-startup -P render_hq.py -- ${v%%=*} 1024 64 _p 2>&1 | grep -E "Error:|line [0-9]|HQ saved"
$P -c "from PIL import Image;import sys
im=Image.open(sys.argv[1]).convert('RGB'); w,h=im.size; H=w*9//16; t=(h-H)//2; im.crop((0,t,w,t+H)).resize((1024,576)).save(sys.argv[2],compression='tiff_lzw')" renders/hq_${v%%=*}_p.png ../Andx_Fennek/UI/Textures/EditorPreviews/Fennek/${v##*=}.tif; done; echo MENU DONE
