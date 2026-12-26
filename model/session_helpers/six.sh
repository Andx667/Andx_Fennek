# six.sh prefix < cams : pictures from every line, contact sheet <prefix>.png
S=${FENNEK_TMP}; i=0; sleep 5
$S/pv/Scripts/python.exe ${FENNEK_WS}/Andx_Fennek/tools/workbench.py status | grep Error && exit 1
while read -r c; do i=$((i+1)); bash $S/view.sh $1$i "$c" < /dev/null; done
$S/pv/Scripts/python.exe - $1 $i <<'Y'
import sys; from PIL import Image; S='${FENNEK_TMP}/'; p,n=sys.argv[1],int(sys.argv[2])
o=Image.new('RGB',(1600,500*((n+1)//2)))
for i in range(n): o.paste(Image.open(f'{S}{p}{i+1}.png').convert('RGB').resize((800,500)),(i%2*800,i//2*500))
o.save(S+p+'.png')
Y
