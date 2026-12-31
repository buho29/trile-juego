import sys,json,os
from PIL import Image,ImageDraw
S=os.path.dirname(os.path.abspath(__file__))+'/r/';sal=sys.argv[1];col=int(sys.argv[2]);f=[x for n in sys.argv[3:] for x in json.load(open(S+n+'.json'))]
im=[Image.open(r).convert('RGB') for r,_ in f];w,h=im[0].size;H=Image.new('RGB',(w*col,h*((len(im)+col-1)//col)))
for i,(x,(_,t)) in enumerate(zip(im,f)):ImageDraw.Draw(x).text((6,4),t,fill=(255,255,0));H.paste(x,(i%col*w,i//col*h))
H.save(S+sal+'.jpg',quality=88);print(H.size)
