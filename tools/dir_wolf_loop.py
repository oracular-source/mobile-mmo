"""Wolf pilot (Art 1, Dec 6): films a wolf walking a loop through all 8 directions from tools/dir_wolf_diag.py / dir_greyfang.py. python3 tools/dir_wolf_loop.py wolf out.gif"""
import sys,math
sys.path.insert(0,'tools')
import ns_wolves as W, dir_wolf_diag as D
from PIL import Image
def loop(mob,path,DG,scale=5,R=(34,26)):
    sf,spal=W.side_frames(mob); pal=W.PALS[mob]
    Wd,H=150,110; cx,cy=75,58
    frames=[];dt=50;n=160
    for i in range(n):
        t=2*math.pi*i/n; x=cx+R[0]*2*math.cos(t)*0.85; y=cy+R[1]*math.sin(t)*1.3
        dx=-math.sin(t)*R[0]; dy=math.cos(t)*R[1]
        a=math.degrees(math.atan2(abs(dy),abs(dx))); beat=(i*dt//W.BEAT)%4; flip=dx<0
        if a<25: g,p=sf[beat],spal
        elif a<65: g=DG[mob]['se' if dy>0 else 'ne']['walk'][beat]; p=pal
        else: g=(W.S_FRAMES if dy>0 else W.N_FRAMES)[mob]['walk'][beat]; p=pal; flip=False
        im=Image.new('RGB',(Wd,H),W.GROUND); w,h=len(g[0]),len(g); X,Y=int(round(x)),int(round(y))
        W.shadow(im,X,Y,max(4,w//3)); W.paste(im,g,p,X-w//2,Y-h+1,flip); frames.append(im)
    W.save_gif(frames,path,scale,dt)
loop(sys.argv[1],sys.argv[2],D.DIAG if sys.argv[1]!='greyfang' else __import__('dir_greyfang').DIAG)
