"""OLD1, the last old props (Art 1, Dec 20): three takes each of the boulder, the round bush, the little brick stones and the
hand cart, as pixel pictures at true size. Run from the repo root: python3 tools/oldprops/draw.py -> writes js/data/oldprops.js
and out/oldprops-sheet.png (8x). Which one where is decided in js/area.js (BUSH_MIX, stoneLook) and by look= on a cart's map line.
(ox, oy) = the picture's top-left from the tile's top-left. Edges are a dark shade of the thing's own colour; light from the top left."""
import json, math, random, os
from PIL import Image, ImageDraw
PAL={'a':'#1b1b1f','b':'#34343a','c':'#4c4c50','d':'#66665f','e':'#85847a','f':'#a19f92',   # stone, dark to light
 'g':'#141c14','h':'#1f2c1d','i':'#2d4027','j':'#416036','k':'#5a7c46','l':'#769858',        # leaves
 'm':'#2b3a24','n':'#40562f','o':'#58743e','p':'#6f8d4c',                                    # moss
 'q':'#1f1613','r':'#3a2921','s':'#573e2e','t':'#76563c','u':'#977251','v':'#b8926a',        # wood
 'w':'#6e2430','x':'#a63a42','y':'#d0705e',                                                  # berries
 'z':'#2a2118','0':'#46382a','1':'#5d4b38',                                                  # earth
 '2':'#20222a','3':'#4a4e5a','4':'#7d828e','5':'#a9aeb8',                                    # iron
 'A':'#2a3a1e','B':'#46602c','C':'#6b8a3c','D':'#94ae56','E':'#b9cc78',                       # light meadow green
 'F':'#8a6a1e','H':'#c79a34','I':'#e8c860',                                                  # gorse yellow
 'J':'#7d6a78','K':'#b9a2b0','L':'#e2d2d8',                                                  # pale blossom
 'M':'#1e1a18','N':'#3a322c','O':'#5c5046','P':'#83766a','Q':'#a89b8c',                      # dead grey twigs
 'R':'#3e2a18','S':'#6a4522','T':'#946532','U':'#b98a4a',                                    # dying leaves
 'V':'#4e3d68','W':'#7f66a0','X':'#ab93c4','Y':'#a8562a','Z':'#d08040',                      # lavender, carrots
 '6':'#5e5138','7':'#8a7850','8':'#b09c6c','9':'#cdbd8c'}                                    # sackcloth
class G:
    def __init__(s,w,h): s.w,s.h=w,h; s.g=[['.']*w for _ in range(h)]
    def px(s,x,y,c):
        x,y=int(round(x)),int(round(y))
        if 0<=x<s.w and 0<=y<s.h: s.g[y][x]=c
    def get(s,x,y):
        x,y=int(round(x)),int(round(y)); return s.g[y][x] if 0<=x<s.w and 0<=y<s.h else '.'
    def row(s,x,y,t):
        for i,c in enumerate(t):
            if c!=' ': s.px(x+i,y,c)
    def poly(s,pts,c):
        im=Image.new('L',(s.w,s.h));ImageDraw.Draw(im).polygon(pts,fill=1)
        for y in range(s.h):
            for x in range(s.w):
                if im.getpixel((x,y)): s.g[y][x]=c
    def line(s,x0,y0,x1,y1,c):
        n=int(max(abs(x1-x0),abs(y1-y0),1))
        for i in range(n+1): s.px(x0+(x1-x0)*i/n,y0+(y1-y0)*i/n,c)
    def edge(s,c):
        add=[(x,y) for y in range(s.h) for x in range(s.w) if s.g[y][x]=='.' and any(s.get(x+dx,y+dy)!='.' for dx,dy in((1,0),(-1,0),(0,1),(0,-1)))]
        for x,y in add: s.g[y][x]=c
    def out(s,ox,oy): return dict(rows=[''.join(r) for r in s.g],ox=ox,oy=oy)
def speck(g,cs,to,seed,p):
    rnd=random.Random(seed)
    for y in range(g.h):
        for x in range(g.w):
            if g.g[y][x] in cs and rnd.random()<p: g.g[y][x]=to[cs.index(g.g[y][x])]
def moss(g,x0,x1,seed,deep=3):
    """Moss lying on the top of whatever is there: thick in the middle, ragged below."""
    rnd=random.Random(seed)
    for x in range(x0,x1+1):
        ys=[y for y in range(g.h) if g.g[y][x]!='.']
        if not ys: continue
        t=math.sin((x-x0+0.6)/(x1-x0+1.2)*math.pi);h=int(round(t*deep+rnd.random()*1.2))
        for k in range(h): g.px(x,ys[0]+k,'p' if k==0 and rnd.random()<0.6 else 'o' if k<h-1 else 'n')
def tuft(g,x,y): g.px(x,y,'i');g.px(x,y-1,'j');g.px(x-1,y-2,'j');g.px(x+1,y-2,'k');g.px(x+2,y,'i')
# ---------- boulders: 1 tile, rising a little above it. Cut from flat faces, never a pillow ----------
def boulder_A(): # field boulder: a broad pale top, a lit left face, a dark right one, a crack
    g=G(22,20)
    g.poly([(2,13),(4,6),(9,2),(15,3),(19,8),(19,15),(15,18),(5,18)],'c')
    g.poly([(4,6),(9,2),(15,3),(17,6),(12,9),(6,9)],'e'); g.poly([(2,13),(4,7),(6,9),(7,17),(4,17)],'d')
    g.poly([(12,9),(17,6),(19,9),(19,15),(15,18),(13,17)],'b'); g.poly([(6,10),(12,10),(13,17),(7,17)],'c')
    g.line(6,5,9,2,'f');g.line(9,2,13,3,'f');g.line(5,7,6,8,'f');g.line(6,9,12,9,'d')
    g.line(9,10,10,13,'a');g.line(10,13,9,15,'a');g.px(11,12,'d');g.px(3,12,'e')
    speck(g,'cdeb','bcdc',4,0.1);g.edge('a');tuft(g,4,18);tuft(g,16,18);return g.out(-3,-4)
def boulder_B(): # mossy: low and broad, moss over its shoulders, sunk in the grass
    g=G(23,18)
    g.poly([(1,12),(3,6),(8,3),(15,3),(20,7),(21,13),(18,16),(4,16)],'c')
    g.poly([(3,6),(8,3),(15,3),(18,6),(13,8),(6,8)],'e');g.poly([(1,12),(3,7),(6,9),(6,15),(3,15)],'d')
    g.poly([(14,8),(19,7),(21,13),(18,16),(14,16)],'b');g.line(8,11,11,12,'b');g.line(11,12,12,15,'b')
    speck(g,'cdeb','bcdc',9,0.12);moss(g,4,17,3,5);g.px(7,11,'n');g.px(8,10,'n');g.px(16,10,'n');g.edge('a')
    tuft(g,3,16);tuft(g,11,17);tuft(g,18,16);return g.out(-3,-2)
def boulder_C(): # split: frost broke it in two, the halves lean apart, grass in the gap, a chip on the ground
    g=G(24,21)
    g.poly([(1,15),(3,7),(7,3),(10,5),(10,12),(9,18),(3,18)],'c');g.poly([(3,7),(7,3),(10,5),(7,9)],'e');g.poly([(1,15),(3,8),(6,10),(5,17),(3,17)],'d')
    g.poly([(13,8),(17,5),(20,8),(22,14),(20,18),(13,18),(12,13)],'c');g.poly([(13,8),(17,5),(20,8),(16,11)],'e');g.poly([(17,11),(20,9),(22,14),(20,18),(17,18)],'b')
    g.line(10,6,10,12,'b');g.line(13,9,12,14,'d');g.line(3,7,7,3,'f');g.line(13,8,17,5,'f')
    speck(g,'cdeb','bcdc',2,0.1);g.edge('a')
    for y in range(12,19): g.px(11,y,'a')
    tuft(g,11,18);g.px(11,14,'j');g.px(12,13,'k');g.row(20,19,'ed');g.row(20,20,'aa');tuft(g,3,19);return g.out(-4,-5)
# ---------- bushes: 1 tile, clumps of real leaves ----------
def leaves(g,clumps,seed,ramp='hijkl',gap=0.0):
    """Each clump is a lumpy ball: shade by how far a spot faces the top left, broken up into leaf-sized dabs."""
    rnd=random.Random(seed)
    for cx,cy,rx,ry in clumps:
        bump=[rnd.uniform(-0.13,0.13) for _ in range(9)]
        for y in range(int(cy-ry)-2,int(cy+ry)+3):
            for x in range(int(cx-rx)-2,int(cx+rx)+3):
                u,v=(x-cx)/rx,(y-cy)/ry;a=math.atan2(v,u);r=math.hypot(u,v)
                if r>1+bump[int((a+math.pi)/6.284*8.99)]: continue
                l=-u*0.45-v*0.85
                g.px(x,y,ramp[0] if r>0.86 and l<0.25 else ramp[1] if l<-0.15 else ramp[2])
        for _ in range(int(rx*ry*0.95)): # leaf dabs: two pixels, the lit ones up and left
            a,q=rnd.random()*6.283,math.sqrt(rnd.random())*0.88;x,y=cx+math.cos(a)*q*rx,cy+math.sin(a)*q*ry;l=-math.cos(a)*q*0.45-math.sin(a)*q*0.85+rnd.uniform(-0.2,0.2)
            c=ramp[4] if l>0.55 else ramp[3] if l>0.1 else ramp[2] if l>-0.4 else ramp[0]
            g.px(x,y,c);g.px(x+1,y+(1 if rnd.random()<0.5 else 0),c if l<=0.55 else ramp[3])
def bush_A(): # leafy: five clumps heaped up, dark hollows between them
    g=G(24,20)
    leaves(g,[(6,12,5,4.6),(17,12,5.2,4.6),(11.5,7,6.4,5),(12,13.5,5.6,4)],11);g.edge('g')
    for x in range(5,19): g.px(x,18,'g') if g.get(x,17) not in '.g' else None
    return g.out(-4,-4)
def bush_B(): # berry bush: lower and wider, small red berries in threes
    g=G(24,18)
    leaves(g,[(6,10,5,4.6),(18,10.5,4.6,4.2),(12,7,6,4.6),(12,12,6.6,3.8)],23)
    for x,y in((8,6),(15,5),(5,11),(18,10),(12,12)): g.px(x,y,'y');g.px(x+1,y+1,'x');g.px(x-1,y+1,'x');g.px(x,y+2,'w')
    g.edge('g');return g.out(-4,-2)
def bush_C(): # scrub: low and wide, many bare stems fanning up from the ground, thin leaves only at the tips
    g=G(26,18)
    for x0,x1,y1 in((9,2,9),(10,5,5),(11,9,3),(13,13,5),(14,17,3),(15,21,6),(16,24,10),(12,8,8),(14,18,8)):
        mx,my=(x0+x1)/2+(x1-x0)*0.18,(16+y1)/2-0.5
        g.line(x0,16,mx,my,'s');g.line(mx,my,x1,y1,'t')
    rnd=random.Random(5)
    for cx,cy in((2,9),(5,5),(9,3),(13,5),(17,3),(21,6),(24,10),(8,8),(18,8),(13,9)): # a spray of single leaves on each tip
        for _ in range(9):
            x,y=cx+rnd.gauss(0,1.5),cy+rnd.gauss(0,1.1);l=(cx-x)*0.5+(cy-y);g.px(x,y,'l' if l>1 else 'k' if l>0 else 'j');g.px(x+1,y,'i' if l<=0 else 'j')
    g.edge('g');tuft(g,8,17);tuft(g,17,17);return g.out(-5,-2)
def bush_D(): # flowering bush (crossroads, town): light meadow green, whole pale blossoms of five pixels, never single dots
    g=G(24,19)
    leaves(g,[(6,12,4.8,4.2),(17.5,12,4.8,4.2),(12,7.5,6.2,4.8),(12,13,5.6,3.6)],41,'ABCDE')
    for x,y in((8,6),(15,5),(4,11),(12,10),(19,11),(9,14),(16,14)):
        for dx,dy,c in((0,0,'K'),(1,0,'K'),(0,-1,'L'),(1,-1,'L'),(0,1,'J'),(-1,0,'L')): g.px(x+dx,y+dy,c)
        g.px(x,y,'H')
    g.edge('g');return g.out(-4,-3)
def bush_E(): # gorse (crossroads): upright spiky sprays, yellow flower spikes on the lit side
    g=G(24,20);rnd=random.Random(8)
    for i in range(26):
        x=3+i*0.72;h=6+6.5*math.sin((x-1)/22*math.pi)+rnd.uniform(-1.5,1.5);lean=(x-12)*0.28
        for k in range(int(h)): 
            t=k/h;g.px(x+lean*t,18-k,'A' if t<0.25 else 'B' if t<0.6 else 'C' if t<0.85 else 'D')
        if i%3!=2:
            for k in range(3): g.px(x+lean*0.9,18-h*0.92+k*1.0,'I' if k==0 else 'H' if k==1 else 'F')
    for _ in range(26):
        x=rnd.uniform(4,19);y=rnd.uniform(9,17)
        if g.get(x,y) in 'ABC': g.px(x,y,'C');g.px(x+1,y-1,'D')
    g.edge('g');return g.out(-4,-4)
def twigs(g,x0,y0,a,L,w,rnd,cols,depth=0):
    """A bare branch that forks, thinner each time, with a kink so it never runs straight."""
    x,y=x0,y0
    for k in range(int(L)):
        a+=rnd.uniform(-0.22,0.22);x+=math.cos(a);y+=math.sin(a)*0.85
        g.px(x,y,cols[0] if depth==0 else cols[1])
        if w>1: g.px(x+1,y,cols[2])
    if depth<2:
        for d in(-0.6,0.5): twigs(g,x,y,a+d+rnd.uniform(-0.15,0.15),L*0.62,1,rnd,cols,depth+1)
DEAD=['....P........P........','....PP.P.....P...Q....','.Q...P.P..Q..PP.P.....','..P..PPP..P...P.P..Q..','..PP..P...PP..PP..P...','...PP.P..Q.P..P..PP..P','Q...OPP..P.PP.P.PP..P.','.PP..OO..PP.O.PPO..PP.','...PP.OO..O.O.O.O.OP..','.....OOOO.O.OOO.OOO...',
      '.......OOOOOOO.OO.....','.........NOONOOO......','..........NNNN........','.........NNNNNN.......']
def bush_F(): # dead bush (graveyard): placed by hand: five crooked stems from one root, uneven heights, forked tips, open air between
    g=G(24,16)
    for y,r in enumerate(DEAD): g.row(0,y+1,r.replace('.',' '))
    for y in range(15,0,-1): # a dark side only to the right and below, so the gaps stay open (a full edge turned it into a net)
        for x in range(23,0,-1):
            if g.g[y][x]=='.' and g.g[y-1][x-1] in 'NOPQ': g.g[y][x]='M'
    return g.out(-3,0)
def bush_G(): # dying bush (graveyard's edge, chapel): half its leaves brown and thin, bare twigs through the top, leaves shed at its foot
    g=G(26,21);rnd=random.Random(19)
    for a in(-2.2,-1.7,-1.2,-0.8): twigs(g,13,16,a,6,1,rnd,'OPN')
    h=G(26,21);leaves(h,[(7,13,4.8,4),(18.5,13.5,4.6,3.6),(12.5,14,5.4,3.6),(9,8.5,3.4,2.8),(16.5,9,3,2.6)],52,'RRSTU')
    for y in range(21):
        for x in range(26):
            c=h.g[y][x]
            if c!='.' and rnd.random()<0.86: g.g[y][x]=c
    for x,y in((5,12),(6,13),(8,15),(12,14),(13,13),(19,14),(18,15)): g.px(x,y,'j');g.px(x+1,y,'i')
    g.edge('M')
    for x,y,c in((2,19,'T'),(6,19,'S'),(11,20,'T'),(17,19,'U'),(22,19,'S'),(24,18,'T')): g.px(x,y,c);g.px(x+1,y,'R')
    return g.out(-5,-4)
# ---------- the little stones: 1 tile, low ----------
def slab(g,pts,top,side,hi,h=2):
    g.poly([(x,y+h) for x,y in pts],side);g.poly(pts,top)
    x0,y0=min(pts,key=lambda p:p[0]+p[1]*1.5);g.px(x0,y0,hi);g.px(x0+1,y0,hi)
def stones_A(): # field stones: three of different sizes grown into the grass, moss on the big one
    g=G(20,14)
    g.poly([(2,8),(4,4),(8,3),(11,6),(11,10),(4,11)],'c');g.poly([(3,6),(5,4),(8,3),(9,5),(6,7)],'e');g.poly([(9,6),(11,7),(11,10),(8,10)],'b');g.edge('a')
    h=G(20,14);h.poly([(13,8),(15,6),(18,8),(18,11),(14,11)],'c');h.poly([(13,8),(15,6),(17,7),(15,9)],'e');h.edge('a')
    k=G(20,14);k.poly([(9,11),(11,10),(13,11),(12,12),(9,12)],'d');k.px(10,10,'e');k.edge('a')
    for o in(h,k):
        for y in range(14):
            for x in range(20):
                if o.g[y][x]!='.': g.g[y][x]=o.g[y][x]
    for x,y,c in((4,4,'p'),(5,4,'o'),(6,3,'p'),(5,5,'n'),(4,5,'o'),(7,4,'n')): g.px(x,y,c)
    tuft(g,2,12);tuft(g,16,13);return g.out(-2,2)
def stones_B(): # a bit of old wall: two courses still mortared, one block fallen off, crumbs
    g=G(21,17)
    def block(x,y,w,h,c): 
        for j in range(h): g.row(x,y+j,('e' if j==0 else c)*w)
        g.px(x+w-1,y+h-1,'b');g.px(x,y,'f')
    block(2,9,5,4,'d');block(8,9,5,4,'c');block(4,4,5,4,'d');g.row(10,6,'ed');g.row(10,7,'cb')
    for x in range(2,13): 
        if g.get(x,8)=='.': g.px(x,8,'b')
    for y in range(9,13): g.px(7,y,'b')
    g.edge('a')
    f=G(21,17);f.poly([(14,11),(17,9),(19,11),(19,13),(16,15),(14,13)],'c');f.poly([(14,11),(17,9),(19,11),(16,12)],'e');f.edge('a')
    for y in range(17):
        for x in range(21):
            if f.g[y][x]!='.': g.g[y][x]=f.g[y][x]
    g.row(9,14,'ca');g.row(12,15,'d');g.px(5,3,'p');g.px(6,3,'o');g.px(4,4,'o');g.px(2,9,'o');g.px(3,9,'p');tuft(g,2,14);return g.out(-2,-1)
def stones_C(): # sunk slabs: broken paving, flat pale tops low in the grass, one tipped up on its edge
    g=G(22,14)
    def put(top,front):
        q=G(22,14);q.poly(front,'b');q.poly(top,'e');(x,y)=top[0];q.edge('a')
        for y in range(14):
            for x in range(22):
                if q.g[y][x]!='.': g.g[y][x]=q.g[y][x]
    put([(11,5),(14,2),(19,3),(18,7),(13,8)],[(11,5),(18,7),(19,3),(19,6),(18,10),(12,9)])
    put([(2,7),(5,4),(10,5),(9,9),(3,9)],[(2,7),(9,9),(10,5),(10,7),(9,11),(3,11)])
    put([(11,10),(14,9),(17,10),(16,12),(12,12)],[(11,10),(17,10),(16,13),(12,13)])
    g.line(5,5,7,8,'c');g.line(15,3,15,6,'c');g.px(16,7,'c');g.line(3,7,5,4,'f');g.line(12,5,14,2,'f');g.px(4,9,'o');g.px(5,9,'p');g.px(17,4,'o')
    tuft(g,10,12);tuft(g,2,13);tuft(g,19,12);return g.out(-3,1)
# ---------- hand cart: 2 tiles wide. One cart, a different load for each place ----------
def wheel(g,cx,cy,r=5,broken=False):
    for y in range(-r,r+1):
        for x in range(-r,r+1):
            d=math.hypot(x,y)
            if broken and x>1 and y<0: continue
            if d<=r+0.3 and d>r-1.3: g.px(cx+x,cy+y,'u' if x+y<-2 else 't' if x+y<3 else 's')
    for a in range(0,6):
        for q in range(1,r):
            x,y=math.cos(a*math.pi/3+0.26)*q,math.sin(a*math.pi/3+0.26)*q
            if broken and x>0.6 and y<0: continue
            g.px(cx+x,cy+y,'s')
    g.row(cx-1,cy-1,'33');g.row(cx-1,cy,'43')
def cart(load,broken=False):
    g=G(43,30);tilt=2 if broken else 0
    load(g)
    for i in range(24): # the box: two planks high, a rail on top, tipped if the wheel is broken
        y=13+int(i/23*tilt);x=6+i
        for k,c in enumerate('uttsttsr'): g.px(x,y+k,c)
        if i in(0,8,16,23):
            for k in range(-1,8): g.px(x,y+k,'r' if k>0 else 's')
        elif (i*7)%11==0: g.px(x,y+3,'s')
    g.px(9,15,'4');g.px(24,15+tilt//2,'4')
    for i in range(12): # the shaft to pull it by, resting on the ground, a crossbar at its end
        g.px(30+i,16+tilt+i*(0.72 if not broken else 0.6),'u');g.px(30+i,17+tilt+i*(0.72 if not broken else 0.6),'s')
    g.line(40,21+tilt//2,41,26,'t')
    g.edge('q')
    w=G(43,30);wheel(w,15,22,5,broken);w.edge('q')
    for y in range(30):
        for x in range(43):
            if w.g[y][x]!='.': g.g[y][x]=w.g[y][x]
    if broken: g.row(23,27,'ttu');g.row(23,28,'qqq');g.line(27,25,29,27,'t')
    else: g.row(7,21,'s');g.line(8,21,8,26,'s') # a prop leg keeps it level
    return g.out(-5,-13)
def sack(g,x,y,w,h,s=0):
    for j in range(h):
        t=j/(h-1);hw=w/2*(0.62+0.5*math.sin(min(1,t*1.15)*math.pi/1.6))
        for i in range(int(-hw),int(hw)+1): g.px(x+i,y+j,'9' if i<-hw*0.35 and t<0.5 else '8' if i<hw*0.3 else '7' if i<hw*0.75 else '6')
    g.row(x-1,y-1,'87');g.row(x-1,y,'66');g.px(x-2,y-2,'8');g.px(x+1,y-2,'7')
def load_sacks(g): sack(g,12,5,8,9);sack(g,24,6,8,8);sack(g,18,4,9,10)
def load_grave(g): # earth heaped up, his spade stuck in it
    for x in range(7,29):
        h=int(1+5.2*math.sin((x-6)/23*math.pi)+0.8*math.sin(x*1.7))
        for k in range(h): g.px(x,13-k,'1' if k==h-1 else '0' if (x*3+k*5)%7 else 'z')
    for y in range(0,9): g.px(21,y,'u');g.px(22,y,'s')
    g.row(19,0,'uuttss')
def load_wood(g): # split logs, pale ringed cut ends facing you inside dark bark
    for y,xs in((8,(7,12,17,22)),(4,(10,15,20)),(0,(12,17))):
        for x in xs:
            for j,t in enumerate((' sss ','s99vr','s9uvr','svvur',' rrr ')): g.row(x,y+j,t)
# ---------- the town's herb garden: 4x5 tiles ----------
def paste(g,o,X,Y):
    for y in range(o.h):
        for x in range(o.w):
            if o.g[y][x]!='.': g.px(X+x,Y+y,o.g[y][x])
def cabbage(g,x,y):
    for j,r in enumerate(('  BCB  ',' BCDCB ','BCDEDCB','BCEDECB','ABCDCBA',' AABAA ')): g.row(x,y+j,r)
def lavender(g,x,y):
    for dx,dh in((0,0),(2,-2),(4,-1),(6,0)):
        g.line(x+3+(dx-3)*0.4,y+8,x+dx,y+3+dh,'B')
        g.px(x+dx,y+dh,'X');g.px(x+dx,y+1+dh,'W');g.px(x+dx,y+2+dh,'W');g.px(x+dx+1,y+1+dh,'V')
    g.row(x+1,y+8,'ABBA')
def carrot(g,x,y):
    for j,r in enumerate(('D   D',' CDC ','D C D',' CBC ','  B  ',' ZZY ')): g.row(x,y+j,r)
def beans(g,x,y):
    g.line(x,y+15,x+4,y,'t');g.line(x+8,y+15,x+4,y,'s')
    for dx,dy in((3,2),(5,4),(2,6),(6,7),(3,9),(1,11),(7,11),(5,12),(4,6)): g.px(x+dx,y+dy,'C');g.px(x+dx+1,y+dy,'B');g.px(x+dx,y+dy-1,'D')
def soilrow(g,x0,x1,y0,y1,seed):
    rnd=random.Random(seed)
    for y in range(y0,y1+1):
        for x in range(x0,x1+1): g.px(x,y,'1' if (y-y0)%5==1 and rnd.random()<0.75 else 'z' if (y-y0)%5==4 else '0')
def garden_A(): # three raised plank beds with trodden paths between: beans on poles, lavender, cabbages and carrots
    g=G(64,74)
    def bed(y,fill):
        b=G(64,30);soilrow(b,7,56,12,22,y)
        for x in range(5,59): b.px(x,11,'t');b.px(x,23,'u');b.px(x,24,'t');b.px(x,25,'s' if x%13 else 'r')
        for yy in range(11,25): b.px(5,yy,'u');b.px(6,yy,'s');b.px(57,yy,'t');b.px(58,yy,'s')
        for x in(5,31,57):
            for yy in range(21,27): b.px(x,yy,'v' if yy==21 else 'u');b.px(x+1,yy,'s')
        fill(b);b.edge('q');paste(g,b,0,y)
    bed(0,lambda b:[beans(b,8+i*12,4) for i in range(4)])
    bed(22,lambda b:[lavender(b,8+i*8,12+(i%2)) for i in range(6)])
    bed(44,lambda b:[cabbage(b,8+i*10,14) for i in range(3)]+[carrot(b,39+i*6,15) for i in range(3)])
    for x,y in((3,27),(60,49),(2,72),(34,72)): tuft(g,x,y)
    return g.out(0,-7)
def garden_B(): # one dug plot inside a low woven fence, open at the front, furrows of different crops, a scarecrow over it
    g=G(66,74);soilrow(g,6,59,14,66,3)
    def fence(x0,x1,y):
        f=G(66,74)
        for x in range(x0,x1+1):
            for k in range(6): f.px(x,y+k,'t' if (x//3+k//2)%2 else 's')
            f.px(x,y,'u')
        for x in range(x0,x1+1,9):
            for k in range(-3,7): f.px(x,y+k,'u');f.px(x+1,y+k,'s')
            f.px(x,y-3,'v')
        f.edge('q');paste(g,f,0,0)
    for y in range(10,66): # side fences seen from above
        for X in(3,60): g.row(X,y,'ut' if y%4<2 else 'ts');g.px(X-1,y,'q');g.px(X+2,y,'q')
    fence(3,61,9)
    for i in range(5): beans(g,9+i*10,16)
    for i in range(6): lavender(g,8+i*8+(1 if i>2 else 0),31)
    for i in range(5): cabbage(g,8+i*10,43)
    for i in range(8): carrot(g,8+i*6,53)
    s=G(66,74) # the scarecrow: a crossed pole, a sack head under a slouched hat, a ragged coat
    for y in range(28,54): s.px(32,y,'t');s.px(33,y,'s')
    s.row(22,36,'u'*22)
    for y in range(35,48):
        w=5 if y<44 else 4+(y%2)
        for x in range(-w,w+1): s.px(32+x,y,'P' if x<-2 else 'O' if x<3 else 'N')
    for X in(23,38):
        for y in range(35,40): s.row(X,y,'POON' if y<39 else 'P N')
    for j,r in enumerate((' 998 ','99887','9N8N7','98887',' 876 ')): s.row(30,29+j,r)
    s.row(28,28,'sttttttss');s.row(30,25,'ttts');s.row(30,26,'tttss');s.row(30,27,'rrrrr')
    s.edge('M');paste(g,s,0,0)
    for x in range(23,43): # the wicket gate, shut: thin upright slats on two rails
        for y in(63,68): g.px(x,y,'t');g.px(x,y+1,'s')
        if x%3==0:
            for y in range(61,72): g.px(x,y,'u' if y<64 else 't')
            g.px(x+1,71,'q')
    fence(3,21,65);fence(43,61,65)
    return g.out(-1,-8)
P={'boulder':dict(A=boulder_A(),B=boulder_B(),C=boulder_C()),'bush':dict(A=bush_A(),B=bush_B(),C=bush_C(),D=bush_D(),E=bush_E(),F=bush_F(),G=bush_G()),
   'stones':dict(A=stones_A(),B=stones_B(),C=stones_C()),'cart':dict(A=cart(load_sacks),B=cart(load_grave),C=cart(load_wood)),
   'garden':dict(A=garden_A(),B=garden_B())}
if __name__=='__main__':
    root=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    with open(os.path.join(root,'js/data/oldprops.js'),'w') as f:
        f.write("// OLD1 (Art 1, Dec 20): boulders, bushes, little stones and hand carts as pixel pictures (written by tools/oldprops/draw.py).\n// Which one where: js/area.js (BUSH_MIX, stoneLook), look= on a cart's map line. garden: A raised beds (kept for another area), B the town's (obj herb_garden x y look=B).\n'use strict';\nconst OLDPROPS="+json.dumps(dict(pal=PAL,**P),separators=(',',':'))+';\n')
    im=Image.new('RGB',(340,104),(40,46,32))
    for r,(k,y) in enumerate((('boulder',2),('bush',25),('stones',50),('cart',70))):
        for i,t in enumerate(P[k]):
            for j,row in enumerate(P[k][t]['rows']):
                for x,c in enumerate(row):
                    if c!='.': im.putpixel((3+i*48+(10 if k!='cart' else 0)+x,y+j),tuple(int(PAL[c][q:q+2],16) for q in(1,3,5)))
    ga=Image.new('RGB',(150,100),(40,46,32))
    for i,t in enumerate('AB'):
        for j,row in enumerate(P['garden'][t]['rows']):
            for x,c in enumerate(row):
                if c!='.': ga.putpixel((4+i*72+x,5+j),tuple(int(PAL[c][q:q+2],16) for q in(1,3,5)))
    os.makedirs(os.path.join(root,'out'),exist_ok=True);im.resize((2040,624),0).save(os.path.join(root,'out/oldprops-sheet.png'))
    ga.resize((1200,800),0).save(os.path.join(root,'out/garden-sheet.png'))
