"""Contact sheet of a filmed shot for checking (every Nth frame, shrunk): python3 solo_sheet.py <name> [step] [scale]"""
import sys,os
from PIL import Image
n=sys.argv[1];st=int(sys.argv[2]) if len(sys.argv)>2 else 10;sc=float(sys.argv[3]) if len(sys.argv)>3 else 0.25
d='/tmp/d4/solo_frames/'+n;fs=sorted(os.listdir(d))[::st]
w,h=int(720*sc),int(1280*sc);cols=min(8,len(fs));rows=(len(fs)+cols-1)//cols
S=Image.new('RGB',(cols*w,rows*h))
for i,f in enumerate(fs):S.paste(Image.open(os.path.join(d,f)).convert('RGB').resize((w,h),Image.LANCZOS),((i%cols)*w,(i//cols)*h))
S.save('/tmp/d4/sheet_%s.png'%n);print('/tmp/d4/sheet_%s.png'%n,len(fs))
