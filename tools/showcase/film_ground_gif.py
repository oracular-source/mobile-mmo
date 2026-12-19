"""GRD1: join the two takes of a spot (tools/showcase/film_ground.py) into one flip clip: today and the new ground swap
every SEG frames at the same moment of the walk, with a small "today" / "new" tag. True brightness, whole-number
nearest-pixel enlarging, 255 colours per frame, no dithering.  python3 tools/showcase/film_ground_gif.py <spot> <out.gif> [scale]"""
import sys,glob
from PIL import Image,ImageDraw
spot,out=sys.argv[1],sys.argv[2];K=int(sys.argv[3]) if len(sys.argv)>3 else 3;SEG=38
import os;LA,LB=os.environ.get('LABELS','today,new').split(',')  # e.g. LABELS=before,new
FA,FB=os.environ.get('FLIP','01')  # ROAD1: FLIP=12 compares the passed ground with the road draft
D=os.environ.get('FILM_OUT','/tmp/grd')  # GRD2: frames may sit in their own folder
A=sorted(glob.glob(f'{D}/{spot}{FA}_*.png'));B=sorted(glob.glob(f'{D}/{spot}{FB}_*.png'))
fr=[]
for i,(a,b) in enumerate(zip(A,B)):
  new=(i//SEG)%2==1;im=Image.open(b if new else a).convert('RGB');im=im.resize((im.width*K,im.height*K),Image.NEAREST)
  d=ImageDraw.Draw(im);t=LB if new else LA;d.rectangle([4,4,8+6*len(t),18],fill=(11,10,15));d.text((7,5),t,fill=(255,216,160) if new else (200,200,200))
  fr.append(im)
q=[f.quantize(colors=255,method=Image.Quantize.MEDIANCUT,kmeans=1,dither=Image.Dither.NONE) for f in fr]  # each frame its own 255 colours (fire stays orange)
q[0].save(out,save_all=True,append_images=q[1:],duration=33,loop=0,optimize=True)
print(out,len(q))
