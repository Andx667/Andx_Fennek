S=${FENNEK_TMP}; P=$S/pv/Scripts/python.exe; W="timeout 60 $P ${FENNEK_WS}/Andx_Fennek/tools/workbench.py"
ac(){ $W tool actions | grep "$1"; }; doit(){ i=$($W tool actions | grep "$1" | head -1 | cut -d' ' -f1); echo "-> $1: $($W tool act $i)"; sleep ${2:-1}; }
pic(){ $W tool shot "$1" >/dev/null; sleep 1; cp "$HOME/Documents/My Games/ArmaReforgerWorkbench/profile/$1.png" $S/; }
sheet(){ o=$1; shift; $P - $S $o "$@" <<'PY'
from PIL import Image
import sys
S,n,*f=sys.argv[1:]; r=(len(f)+1)//2; o=Image.new('RGB',(1920,540*r))
for i,x in enumerate(f): o.paste(Image.open(f'{S}/{x}.png').convert('RGB').resize((960,540)),(960*(i%2),540*(i//2)))
o.save(f'{S}/{n}.png')
PY
}
ui(){ pwsh -NoProfile -File "$(cygpath -w $S/win.ps1)" "$(cygpath -w $S)\\win" >/dev/null; $P -c "
from PIL import Image;import sys
im=Image.open(sys.argv[1]+'/win0.png').convert('RGB'); w,h=im.size; im.crop((int(w*.2585),int(h*.15),int(w*.7155),int(h*.568))).save(sys.argv[1]+'/'+sys.argv[2]+'.png')" $S $1; }
