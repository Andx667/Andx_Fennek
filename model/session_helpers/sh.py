from PIL import Image;import sys
o,c,w,*f=sys.argv[1:]; c=int(c);w=int(w); I=[Image.open(x).convert('RGB') for x in f]; I=[i.resize((w,int(i.height*w/i.width))) for i in I]; h=max(i.height for i in I); W=Image.new('RGB',(c*w,-(-len(I)//c)*h))
for k,i in enumerate(I): W.paste(i,(k%c*w,k//c*h))
W.save(o)
