"""OLD1 add-on pilot (Art 1, Dec 20): three takes of the fallen log and three of the floor candles, as pixel pictures at true size.
Run from the repo root: python3 tools/logcandle2/draw.py -> writes js/data/logcandle2.js and out/logcandle2-sheet.png (8x).
In the game they only show with ?log=A|B|C and ?candle=A|B|C (draft); without them the old drawings stay.
Log: 3x1 tiles, same footprint. Candle: 1 tile. (ox, oy) = the picture's top-left from the tile's top-left. Candle wicks = where
each live flame's bottom sits, from the tile's top-left. Edges are a dark shade of the thing's own colour (art rulebook 3)."""
import json, math, random, os
PAL={ # bark (brown), grey dead wood, pale inner wood, moss, earth, wax, iron, bone; dark to light, shadows lean purple
 'a':'#1d1519','b':'#38282a','c':'#543c34','d':'#745440','e':'#94704e',
 'f':'#1c1b22','g':'#37343c','h':'#55505a','i':'#77717a','j':'#9c959a',
 'k':'#5a3f34','l':'#8a6748','m':'#b48e62','n':'#d2b184',
 'o':'#1c2718','p':'#33452a','q':'#4f6a38','r':'#718c4a',
 's':'#241b18','t':'#3c2d24','u':'#54402f',
 'v':'#3d3136','w':'#7c6b60','x':'#a99879','y':'#cbbd98','z':'#e6dbb8',
 'A':'#17171d','B':'#2f3038','C':'#4c4e58','D':'#747782',
 'E':'#2e2628','F':'#5e534e','G':'#8c806e','H':'#b3a78c',
 'I':'#0c090c','J':'#a8603a','K':'#cf8a56',
 '1':'#ffb347','2':'#ffe9a8','3':'#fff8dc','4':'#e8702a'}
class G:
    def __init__(s,w,h): s.w,s.h=w,h; s.g=[['.']*w for _ in range(h)]
    def px(s,x,y,c):
        x,y=int(round(x)),int(round(y))
        if 0<=x<s.w and 0<=y<s.h: s.g[y][x]=c
    def get(s,x,y): return s.g[y][x] if 0<=x<s.w and 0<=y<s.h else '.'
    def row(s,x,y,t):
        for i,c in enumerate(t):
            if c!=' ': s.px(x+i,y,c)
    def edge(s,c): # a one-pixel edge round everything drawn so far
        add=[(x,y) for y in range(s.h) for x in range(s.w) if s.g[y][x]=='.' and any(s.get(x+dx,y+dy) not in '.' for dx,dy in((1,0),(-1,0),(0,1),(0,-1)))]
        for x,y in add: s.g[y][x]=c
    def rows(s): return [''.join(r) for r in s.g]
def trunk(g,x0,x1,cy,r,ramp,seed,knots=()):
    """A lying trunk: round shading from a lit top to a dark belly, long broken bark furrows that follow the grain."""
    rnd=random.Random(seed); top={}
    for x in range(x0,x1+1):
        c,R=cy(x),r(x); y0,y1=int(round(c-R)),int(round(c+R)); top[x]=(y0,y1)
        for y in range(y0,y1+1):
            v=(y-c)/R; g.px(x,y,ramp[3] if v<-0.72 else ramp[2] if v<-0.1 else ramp[1] if v<0.62 else ramp[0])
    n=int(max(r(x0),r(x1))*2)
    for k in range(1,n): # furrows: dashes of uneven length, a lit lip under the ones on the upper half
        x=x0+rnd.randint(0,5)
        while x<x1:
            L=rnd.randint(4,10)
            for i in range(L):
                X=x+i
                if X>x1: break
                y0,y1=top[X]; y=y0+k
                if y>=y1: continue
                v=(y-cy(X))/r(X); g.px(X,y,ramp[0] if v>-0.2 else ramp[1])
            x+=L+rnd.randint(4,11)
    for kx,ky in knots:
        for t,(dx) in ((ramp[0],-1),(ramp[0],2)): g.px(kx+dx,ky,t)
        g.row(kx,ky-1,ramp[0]*2);g.row(kx,ky,ramp[3]+ramp[1]);g.row(kx,ky+1,ramp[0]*2)
    return top
def cutend(g,cx,cy,rx,ry,hollow=False):
    """The end you look into: pale rings (or a rotted black hole) inside a bark rim, lit from the top left."""
    for y in range(int(cy-ry)-1,int(cy+ry)+2):
        for x in range(int(cx-rx)-1,int(cx+rx)+2):
            u,v=(x-cx)/rx,(y-cy)/ry; d=math.hypot(u,v)
            if d>1: continue
            if d>0.8: c='c' if u+v<0 else 'b'
            elif hollow: c=('n' if u+v<0.1 else 'm') if d>0.6 else 'I' if v<0.45 else 'a'
            else: c=('n' if u+v<0 else 'm') if d>0.56 else 'l' if d>0.33 else 'k' if d<0.16 else 'm'
            g.px(x,y,c)
def tuft(g,x,y,cols='pqr'):
    g.px(x,y,cols[0]);g.px(x,y-1,cols[1]);g.px(x-1,y-2,cols[1]);g.px(x+1,y-2,cols[1]);g.px(x+1,y-3,cols[2]);g.px(x+2,y,cols[0])
def soil(g,x0,x1,y,seed):
    rnd=random.Random(seed)
    for x in range(x0,x1+1):
        h=1+int(1.4+1.2*math.sin(x*0.55+seed)); 
        for k in range(h): g.px(x,y-k,'s' if k==0 else 't' if rnd.random()<0.8 else 'u')
        if h>2: g.px(x,y-h+1,'u')
def log_A():
    # A, mossy and sunk: a brown trunk half taken back by the ground: moss draped over the top, earth and grass up its foot
    g=G(52,19)
    cy=lambda x:9.6+math.sin(x*0.07)*0.6; r=lambda x:5.6-0.018*x
    top=trunk(g,3,44,cy,r,'bcde',3,knots=((19,11),))
    for y in range(6,14): g.px(2,y,'c' if y<10 else 'b')
    cutend(g,45,9.6,4.0,5.4)
    for x,y in((3,4),(3,14),(3,15),(4,15),(2,6),(2,13)): g.px(x,y,'.')
    g.edge('a')
    rnd=random.Random(5)
    for x in range(4,42): # the moss blanket: thick in two patches, thin between, ragged drips at its lower edge
        t=0.5+0.5*math.sin(x*0.24+0.6); h=int(round(t*4.2+rnd.random()*1.4)) if t>0.18 else 0
        y0=top[x][0]
        for k in range(h): g.px(x,y0+k,'r' if k==0 and rnd.random()<0.75 else 'q' if k<h-1 else 'p')
        if h>2: g.px(x,y0-1,'q' if rnd.random()<0.5 else 'o')
    soil(g,3,47,17,2)
    for x in (7,17,30,42): tuft(g,x,17)
    for x,y in((25,12),(28,13),(24,14)): # shelf fungus on the shaded side
        g.row(x,y,'KKJ');g.row(x,y+1,'aaa')
    return dict(rows=g.rows(),ox=-2,oy=-3)
def log_B():
    # B, split and hollow: the near end is a black hole you can look into, the top has cracked open to pale wood, the far end snapped to splinters
    g=G(52,19)
    cy=lambda x:10+0.012*x; r=lambda x:6.0-0.02*x
    top=trunk(g,7,41,cy,r,'bcde',9,knots=((31,12),))
    for y,l in((5,5),(6,8),(7,3),(8,2),(9,4),(10,7),(11,5),(12,1),(13,3),(14,2)): # splinters
        for i in range(l): g.px(42+i,y,'n' if i==l-1 and y<9 else 'm' if y<10 else 'l' if y<13 else 'k')
    g.edge('a')
    for x in range(15,37): # the split along the top: pale torn edges round a dark gap
        w=max(0,2.6*math.sin((x-14)/23*math.pi)+0.5*math.sin(x*1.9)); y=top[x][0]+3+int(round(0.6*math.sin(x*0.5)))
        h=int(round(w)); g.px(x,y-h//2-1,'n' if x%4 else 'm')
        for k in range(h): g.px(x,y-h//2+k,'I')
        g.px(x,y-h//2+h,'l' if x%3 else 'm')
    cutend(g,7,10,5,6.6,hollow=True)
    for y in range(3,18): # dark rim on the outer left of the opening
        for x in range(0,8):
            if g.get(x,y)=='.' and g.get(x+1,y) in 'cb': g.px(x,y,'a')
    for x,c in((4,'t'),(5,'u'),(6,'q'),(7,'t'),(8,'p')): g.px(x,14,c) # leaf litter inside
    g.row(39,17,'mn');g.row(45,16,'lm');g.row(47,17,'k') # chips on the ground
    for x in (13,34): tuft(g,x,17,'opq')
    return dict(rows=g.rows(),ox=-2,oy=-3)
def log_C():
    # C, blown over: an old grey tree torn up by its roots: the root plate stands on edge, stubs of branches, bark long gone
    g=G(54,25)
    cy=lambda x:15.4+0.02*x; r=lambda x:5.2-0.055*(x-10)
    trunk(g,12,50,cy,r,'ghij',4,knots=((27,16),))
    def limb(pts,cols,w=2):
        for (x0,y0),(x1,y1) in zip(pts,pts[1:]):
            n=int(max(abs(x1-x0),abs(y1-y0))*2)+1
            for i in range(n+1):
                x,y=x0+(x1-x0)*i/n,y0+(y1-y0)*i/n
                if w>1: g.px(x+1,y,cols[1]);g.px(x,y+1,cols[1])
                g.px(x,y,cols[0])
    for x,y in((50,12),(50,20),(50,19)): g.px(x,y,'.')
    limb([(29,12),(31,8),(34,5)],'ih');limb([(31,9),(29,6)],'ih',1);limb([(41,13),(44,10)],'ih')
    for y in range(6,23): # the root plate: a rough disc of roots packed with earth
        for x in range(4,16):
            d=math.hypot((x-10)/5.2,(y-14.4)/8)
            if d<1: g.px(x,y,'u' if d<0.95 and (x*5+y*3)%7==0 else 't' if (x+y*2)%5 else 's')
    for tip,mid in(((1,4),(5,8)),((8,1),(8,7)),((14,3),(11,8)),((0,12),(5,13)),((1,20),(5,17)),((9,23),(9,18))): # six thick roots from the heart, thin crooked tips
        limb([(9,13),mid],'jh' if tip[1]<12 else 'ig'); bend=((mid[0]+tip[0])/2+1,(mid[1]+tip[1])/2); limb([mid,bend],'ih'); limb([bend,tip],'ih',1)
    g.row(8,12,'jji');g.row(8,13,'jih');g.row(9,14,'hg')
    g.edge('f')
    for x in (20,38): tuft(g,x,23,'opq')
    for x,y in((3,23),(6,24),(14,23),(16,24)): g.row(x,y,'tu')
    return dict(rows=g.rows(),ox=-3,oy=-9)
def stick(g,x,y0,y1,w=3,drip=0):
    """One candle standing from y0 (top) to y1: lit left side, shaded right, a melted lip, a drip."""
    for y in range(y0,y1+1):
        t='zyx' if y<y0+2 else 'yyx' if y<y1-1 else 'yxw'
        if w==2: t=t[0]+t[2]
        if w==4: t=t[0]+'y'+t[1]+t[2]
        g.row(x,y,t)
    g.px(x+w//2,y0,'w') # the hollow round the wick
    if drip: 
        for k in range(drip): g.px(x-1,y0+1+k,'y' if k<drip-1 else 'x')
def candle_A():
    # A, melted cluster: four stubs of different heights grown together in one pool of wax (12 px wide: ankle to knee high)
    g=G(16,15)
    for x in range(2,14): g.px(x,12,'x' if x<10 else 'w')
    for x in range(3,13): g.px(x,11,'y' if x<9 else 'x');g.px(x,13,'w')
    stick(g,6,3,11,3);stick(g,3,8,12,2);stick(g,10,7,12,3)
    g.px(5,8,'x');g.px(5,9,'x');g.px(9,10,'x');g.px(9,11,'y')
    g.edge('v')
    return dict(rows=g.rows(),ox=0,oy=1,wicks=[[7,3],[11,7],[3,8]])
def candle_B():
    # B, iron holder: one candle in a black iron dish with a finger ring
    g=G(16,14)
    g.row(3,10,'CDDCCCB');g.row(2,11,'CDCCCCBBB');g.row(3,12,'BBBBBBB')
    for x,y,c in((10,10,'C'),(11,9,'D'),(12,9,'C'),(13,10,'C'),(13,11,'B'),(12,12,'B'),(11,12,'B')): g.px(x,y,c)
    stick(g,5,4,10,3);g.px(4,5,'y');g.px(4,6,'y');g.px(4,7,'x');g.px(4,10,'x');g.px(8,10,'w')
    g.edge('A')
    return dict(rows=g.rows(),ox=1,oy=2,wicks=[[7,5]])
def candle_C():
    # C, skull: a candle stub melted onto an old skull, wax run down over the brow
    g=G(14,16)
    for j,r in enumerate(['..HHHHHG..','.HHHHHHHG.','HHHHHHHHGG','HEEHHEEHGF','HEEHHEEHGF','.HHEEHHGF.','..HEHEGF..','..GEGEF...']):
        for i,c in enumerate(r):
            if c!='.': g.px(2+i,7+j,c)
    stick(g,5,3,7,3)
    g.row(4,7,'xyyyx');g.row(3,8,'yyyyyx');g.px(3,9,'y');g.px(8,9,'x')
    g.edge('E')
    return dict(rows=g.rows(),ox=1,oy=0,wicks=[[7,2]])
# the flame: a drop 3 wide, leaning and stretching over 6 pictures; bottom-middle sits on the wick
FLAME=[['...','.4.','.1.','121','.3.'],['.4.','.1.','.2.','121','.3.'],['...','.4.','.1.','122','.3.'],['...','..4','.1.','121','.3.'],['...','.4.','.2.','121','.3.'],['...','4..','.1.','221','.3.']]
LOGS={'A':log_A(),'B':log_B(),'C':log_C()}; CANDLES={'A':candle_A(),'B':candle_B(),'C':candle_C()}
if __name__=='__main__':
    root=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    with open(os.path.join(root,'js/data/logcandle2.js'),'w') as f:
        f.write("// OLD1 add-on (Art 1 DRAFT, Dec 20): fallen logs and floor candles as pixel pictures (written by tools/logcandle2/draw.py).\n// Shown only with ?log=A|B|C and ?candle=A|B|C.\n'use strict';\nconst LOGCANDLE2="+json.dumps(dict(pal=PAL,logs=LOGS,candles=CANDLES,flame=FLAME),separators=(',',':'))+';\n')
    from PIL import Image
    im=Image.new('RGB',(170,54),(44,46,36)); 
    def put(rows,X,Y):
        for y,r in enumerate(rows):
            for x,c in enumerate(r):
                if c!='.': im.putpixel((X+x,Y+y),tuple(int(PAL[c][i:i+2],16) for i in(1,3,5)))
    for i,k in enumerate('ABC'):
        t=LOGS[k]; put(t['rows'],2+i*56,26-len(t['rows']))
        t=CANDLES[k]; put(t['rows'],20+i*56,30)
        for wx,wy in t['wicks']: put(FLAME[i],20+i*56+wx-t['ox']-1,30+wy-t['oy']-4)
    os.makedirs(os.path.join(root,'out'),exist_ok=True)
    im.resize((im.width*8,im.height*8),0).save(os.path.join(root,'out/logcandle2-sheet.png'))
