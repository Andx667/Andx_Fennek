import sys,glob
from PIL import Image,ImageOps
out,cols,w,*pat=sys.argv[1:]; cols=int(cols); w=int(w); h=w*2//3; fs=[]
for p in pat:
    for f in sorted(glob.glob(p)):
        try: fs.append((f,Image.open(f).convert('RGB')))
        except Exception: print('no image',f)
o=Image.new('RGB',(w*cols,h*((len(fs)+cols-1)//cols)))
for i,(f,im) in enumerate(fs): print(i,f,im.size); o.paste(ImageOps.contain(im,(w,h)),((i%cols)*w,(i//cols)*h))
o.save(out,quality=88)
