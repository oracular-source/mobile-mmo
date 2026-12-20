"""OLD1 campfire pilot (Art 1, Dec 20): three takes of the campfire as pixel pictures, drawn at true size.
Run from the repo root: python3 tools/campfire2/draw.py   -> writes js/data/campfire2.js (pictures as rows of palette letters)
and out/campfire2-sheet.png (all takes, 6x). In the game the takes only show with ?fire=A|B|C (draft); without it the old
campfire draws. Base picture: stones, logs, ash (baked with the area). Flame: 6 looping pictures drawn after the light, so they glow.
Footprint: 1 tile; the picture's (ox, oy) is where its top-left sits from the tile's top-left. The flame's (fx, fy) is its
bottom-middle from the tile's top-left (the old flame sat at 8, 11)."""
import json, math, random, os
PAL = {'o':'#0b0a0f','S':'#9a929e','s':'#6b6470','d':'#4d4752','D':'#3a3343','w':'#9a6e52','W':'#c48858',
       'a':'#1e1a1a','A':'#2e2a28','p':'#5e5a54','P':'#7a756c','e':'#ff7a2a','r':'#c4471f','y':'#ffd27a','R':'#5a2414',
       'L':'#7a5a42','l':'#5a4030','k':'#3b2a1e','c':'#1c1614','g':'#ff8a3c',
       'T':'#9aa2a8','t':'#6e7880','u':'#4c5460','U':'#363c48','m':'#5c7a44','M':'#3a502f',
       'Y':'#fff1c0','F':'#ffc04a','O':'#f07a22','Q':'#c03a1a'}
class G:
    def __init__(s,w,h): s.w,s.h=w,h; s.g=[['.']*w for _ in range(h)]
    def px(s,x,y,c):
        x,y=int(round(x)),int(round(y))
        if 0<=x<s.w and 0<=y<s.h: s.g[y][x]=c
    def get(s,x,y): return s.g[y][x] if 0<=x<s.w and 0<=y<s.h else '.'
    def rows(s): return [''.join(r) for r in s.g]
def ell(G_,cx,cy,rx,ry,fn):
    for y in range(int(cy-ry)-1,int(cy+ry)+2):
        for x in range(int(cx-rx)-1,int(cx+rx)+2):
            d=((x-cx)/rx)**2+((y-cy)/ry)**2
            if d<=1: fn(x,y,d,(x-cx)/rx,(y-cy)/ry)
def stone(g,cx,cy,rx,ry,warm=False,flat=False,kind='field',moss=0):
    # outline ring, then body: lit top-left, dark bottom-right; a stone in the back row (warm) catches the fire on its front face
    ell(g,cx,cy,rx+0.6,ry+0.6,lambda x,y,d,u,v:g.px(x,y,'o'))
    def body(x,y,d,u,v):
        t=-u*0.5-v*0.9
        R4=('T','t','u','U') if kind=='river' else ('S','s','d','D')
        c=R4[0] if t>0.55 else R4[1] if t>0.0 else R4[2] if t>-0.6 else R4[3]
        if moss and v<-0.2 and (int(x*7+y*3)%5)<moss: c='m' if t>0.4 else 'M'
        if warm and v>0.1 and d>0.35: c='W' if v>0.5 else 'w'
        g.px(x,y,c)
    ell(g,cx,cy,rx,ry,body)
def log(g,x0,y0,x1,y1,glow_at=None):
    # a log as a 2 px thick line: bark lit on top, dark under, outline round it; charred end near the fire glows
    n=int(max(abs(x1-x0),abs(y1-y0))*2)+1
    pts=[(x0+(x1-x0)*i/n,y0+(y1-y0)*i/n) for i in range(n+1)]
    for x,y in pts:
        for dx,dy in((-1,-1),(0,-1),(1,-1),(-1,0),(1,0),(-1,1),(0,1),(1,1),(0,2),(-1,2),(1,2)):
            if g.get(int(round(x+dx)),int(round(y+dy)))=='.' : g.px(x+dx,y+dy,'o')
    for i,(x,y) in enumerate(pts):
        f=i/len(pts)
        top,bot=('L','l')
        if glow_at is not None and abs(f-glow_at)<0.22: top,bot=('g','c') if abs(f-glow_at)<0.1 else ('c','c')
        g.px(x,y,top);g.px(x,y+1,bot)
def ashbed(g,cx,cy,rx,ry):
    rnd=random.Random(7)
    def f(x,y,d,u,v):
        c='A' if d>0.7 else 'p' if d>0.3 else 'P'
        if d<0.7 and rnd.random()<0.2: c='A'
        if d<0.3 and rnd.random()<0.35: c=rnd.choice('Rre')
        g.px(x,y,c)
    ell(g,cx,cy,rx,ry,f)
def flames(base_w,height,seed,n=6,wide=False):
    # n looping pictures: 3-4 tongues whose heights drift on a smooth cycle; colour by how high up the tongue a pixel is
    W=base_w+2; H=height+2; out=[]
    rnd=random.Random(seed); ph=[rnd.random()*6.28 for _ in range(5)]
    for f in range(n):
        g=G(W,H); a=f/n*6.283
        cols=[]
        for x in range(W):
            u=(x-(W-1)/2)/((W-1)/2)
            env=max(0,1-abs(u)**(1.6 if wide else 1.2))
            wob=0.5+0.5*math.sin(a+ph[x%5]+x*1.3)
            hgt=env*height*(0.55+0.45*wob)
            cols.append(hgt)
        for x,hgt in enumerate(cols):
            for k in range(int(round(hgt))):
                y=H-1-k; t=k/max(1,hgt)
                c='Y' if t<0.35 and abs(x-(W-1)/2)<W*0.18 else 'F' if t<0.6 else 'O' if t<0.85 else 'Q'
                g.px(x,y,c)
        # a loose tongue that breaks off near the top on some frames
        if f%3==1:
            x=int((W-1)/2+math.sin(a*2)*1.5); top=H-1-int(max(cols))-1; g.px(x,top,'O'); g.px(x,top-1,'Q')
        out.append(g.rows())
    return out
def take_A():
    # A, the stone ring: eight field stones of mixed size (three big) with gaps, round a pale ash bed; two logs crossed over the embers
    g=G(22,14); cx,cy=10.5,7.5
    ashbed(g,cx,cy+0.5,6,3.2)
    log(g,5,9,15,5,glow_at=0.5); log(g,6,5,16,9,glow_at=0.5)
    ring=[(-8.5,0.2,2.4,1.7),(-5.5,-3.8,1.6,1.1),(-0.5,-4.8,2.0,1.2),(5,-4.2,1.5,1.1),(8.8,-1,1.7,1.3),(7.5,3.6,2.6,1.7),(1,4.8,1.6,1.2),(-5,4.2,2.5,1.6)]
    for dx,dy,rx,ry in sorted(ring,key=lambda r:r[1]): stone(g,cx+dx,cy+dy,rx,ry,warm=dy<0)
    return dict(base=dict(rows=g.rows(),ox=-3,oy=2),flame=flames(5,7,1),fx=8,fy=10)
def take_B():
    # B, the tepee: three logs leaned together into a cone (their tops crossing above the fire), seven rounded stones, flame inside the cone
    g=G(22,17); cx,cy=10.5,11
    ashbed(g,cx,cy+0.4,5.5,2.8)
    for x0,y0 in((5,13),(16,13),(10,8)): log(g,x0,y0,cx+(0.5 if x0<cx else -0.5 if x0>cx else 0),1,glow_at=0.2)
    ring=[(-8.5,0.3,2.2,1.6),(-5,-2.8,1.5,1.1),(5.5,-2.6,1.6,1.1),(8.6,0.6,1.8,1.4),(5.5,3.8,2.4,1.6),(0,4.4,1.6,1.2),(-5,3.8,2.3,1.5)]
    for dx,dy,rx,ry in sorted(ring,key=lambda r:r[1]): stone(g,cx+dx,cy+dy,rx,ry,warm=dy<0)
    return dict(base=dict(rows=g.rows(),ox=-3,oy=-2),flame=flames(5,8,2),fx=8,fy=10)
def take_C():
    # C, the low pit: flat slabs laid round a shallow pit of embers, one log burning down across it, a low wide flame
    g=G(24,13); cx,cy=11.5,6.5
    ashbed(g,cx,cy+0.3,7.5,3.6)
    log(g,6,8,17,5,glow_at=0.55)
    ring=[(-9.8,0.2,2.4,1.3),(-6,-3.4,2.8,1.0),(1,-4.4,3.0,1.0),(7.5,-3.2,2.4,1.0),(10.2,0.6,2.0,1.3),(6.5,3.8,3.0,1.3),(-1,4.5,2.6,1.2),(-7,3.6,2.4,1.3)]
    for dx,dy,rx,ry in sorted(ring,key=lambda r:r[1]): stone(g,cx+dx,cy+dy,rx,ry,warm=dy<0)
    return dict(base=dict(rows=g.rows(),ox=-4,oy=3),flame=flames(8,5,3,wide=True),fx=8,fy=10)
def take_D():
    # D, river-stone pit (between A and C): smooth round blue-grey river stones, sunk low like C, two logs crossed like A
    g=G(22,13); cx,cy=10.5,6.5
    ashbed(g,cx,cy+0.4,6.5,3.2)
    log(g,5,8,16,5,glow_at=0.5); log(g,6,5,15,9,glow_at=0.5)
    ring=[(-8.8,0.3,1.9,1.4),(-6,-3.2,1.7,1.1),(-1.5,-4.3,1.9,1.1),(3,-4.2,1.6,1.0),(7,-3,1.8,1.1),(9,0.6,1.7,1.3),(6.5,3.6,2.1,1.3),(1.5,4.4,1.8,1.2),(-3,4.4,1.7,1.2),(-7,3.3,1.9,1.3)]
    for dx,dy,rx,ry in sorted(ring,key=lambda r:r[1]): stone(g,cx+dx,cy+dy,rx,ry,warm=dy<0,kind='river')
    return dict(base=dict(rows=g.rows(),ox=-3,oy=3),flame=flames(7,6,4),fx=8,fy=10)
def take_E():
    # E, the old mossy pit (between A and C): broken slabs and field stones, moss on their tops, a gap where one fell out,
    # one log burning across a heap of ash, a few embers
    g=G(23,13); cx,cy=11,6.5
    ashbed(g,cx,cy+0.4,7,3.4)
    log(g,6,7,16,6,glow_at=0.6)
    ring=[(-9.5,0.2,2.2,1.3),(-6.5,-3.2,2.6,1.1),(-1,-4.4,2.2,1.0),(4.5,-4.1,2.6,1.1),(8.8,-1.2,1.8,1.2),(7,3.6,2.8,1.3),(-1,4.6,2.0,1.2),(-6.5,3.8,2.6,1.3)]
    for i,(dx,dy,rx,ry) in enumerate(sorted(ring,key=lambda r:r[1])): stone(g,cx+dx,cy+dy,rx,ry,warm=dy<0,moss=2 if i%2 else 1)
    stone(g,cx+12.2,cy+3.5,1.3,0.9,moss=1) # the one that fell out of the ring
    return dict(base=dict(rows=g.rows(),ox=-3,oy=3),flame=flames(7,6,5,wide=True),fx=8,fy=10)
TAKES={'A':take_A(),'C':take_C(),'D':take_D(),'E':take_E()}
if __name__=='__main__':
    root=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    with open(os.path.join(root,'js/data/campfire2.js'),'w') as f:
        f.write("// OLD1 campfire pilot (Art 1 DRAFT, Dec 20): three takes as pixel pictures (numbers only; written by tools/campfire2/draw.py).\n")
        f.write("// Shown only with ?fire=A|C|D|E; base = stones, logs, ash (baked with the area); flame = 6 looping pictures drawn after the light.\n'use strict';\n")
        f.write('const CAMPFIRE2='+json.dumps({'pal':PAL,'takes':TAKES},separators=(',',':'))+';\n')
    from PIL import Image
    S=10; tiles=[]
    for k,t in TAKES.items():
        rows=t['base']['rows']; w,h=len(rows[0]),len(rows)
        im=Image.new('RGB',(w,h+14),(32,30,26))
        for y,r in enumerate(rows):
            for x,c in enumerate(r):
                if c!='.': im.putpixel((x,y+14),tuple(int(PAL[c][i:i+2],16) for i in(1,3,5)))
        fl=t['flame'][0]; fw,fh=len(fl[0]),len(fl); bx=t['fx']-t['base']['ox']-fw//2; by=t['fy']-t['base']['oy']-fh+14
        for y,r in enumerate(fl):
            for x,c in enumerate(r):
                if c!='.' and 0<=bx+x<w and 0<=by+y<h+14: im.putpixel((bx+x,by+y),tuple(int(PAL[c][i:i+2],16) for i in(1,3,5)))
        b=Image.new('RGB',(w,h+14),(32,30,26))
        for y,r in enumerate(rows):
            for x,c in enumerate(r):
                if c!='.': b.putpixel((x,y+14),tuple(int(PAL[c][i:i+2],16) for i in(1,3,5)))
        tiles.append(b.resize((b.width*S,b.height*S),Image.NEAREST));tiles.append(im.resize((im.width*S,im.height*S),Image.NEAREST))
    W=sum(t.width+20 for t in tiles); H=max(t.height for t in tiles); sh=Image.new('RGB',(W,H),(10,10,12)); x=0
    for t in tiles: sh.paste(t,(x,0)); x+=t.width+20
    os.makedirs(os.path.join(root,'out'),exist_ok=True); sh.save(os.path.join(root,'out/campfire2-sheet.png'))
