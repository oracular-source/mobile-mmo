"""Crypt props love pass PILOT (Art 2 DRAFT, Dec 20): wooden coffin, stone coffin, brazier and wall torch as pixel pictures at true size.
Run from the repo root: python3 tools/cryptprops/draw.py -> writes js/data/cryptprops.js and out/cryptprops-sheet.png (10x).
In the crypt (live Dec 20). (ox, oy) = a picture's top-left from the object's tile top-left (tile = 16 px).

RECIPE. Light from the top left; three shades + a highlight per material, shadows lean purple; the edge is a dark shade of the
thing's own colour, never black. Duller than the characters. '~' and '-' are see-through shadow (they stay in the ground).
 Coffins: one six-sided lid (13 px at the shoulders, 7 at the head and foot, 23 long) laid on a box of the same shape pushed
  STRAIGHT DOWN 4 px: that shows the foot end and a sliver of both tapering sides, which is what gives it thickness. The left side
  catches some light, the foot is darker, the right side darkest; a dark line under the lid parts it from the box.
  Wood = three long boards, each its own shade, two black iron straps with nail heads that carry on down the sides, one board split,
  one warped so its end sticks out past the foot. Stone = a chipped shoulder with a crack running from it, a raised cross (lit on its
  top and left, shadow to its right and below) worn away in places, moss creeping up from the foot.
 Brazier: a wide iron bowl seen from above (back rim, a bed of coals, a thick lit front rim, round belly) on three bent legs.
  The coals are dull in the ground picture; the live ones are the bottom rows of the flame pictures, so they glow and flicker.
 Wall torch: an iron plate nailed to the wall, a ring holding a short stave, a fat head of wrapped cloth, charred at the top.
 Flames: six hand-drawn pictures each (tongues sway, a tip breaks off now and then), played after the light at 8 a second."""
import json, os
PAL={ # wood
 'a':'#1d1419','b':'#35252a','c':'#4b352c','d':'#664a37','e':'#815f45',
 # stone
 'f':'#1c1824','g':'#383140','h':'#4c4654','i':'#6a6470','j':'#807a85','k':'#938d92',
 # iron, rust
 'A':'#15131c','B':'#2a2732','C':'#434049','D':'#67636c','E':'#8f8a8c','q':'#5e3d2e',
 # moss, cloth, char
 'o':'#2c3a28','p':'#43552f','r':'#5d703c','v':'#4a3a30','w':'#75604a','x':'#9a8262','n':'#120e12',
 # embers and flame
 '5':'#5a2018','4':'#a83a1a','3':'#e8682a','2':'#ffb347','1':'#ffe9a8',
 'l':'#96744f','m':'#a39d9e','0':'#0c0910', # lit lid edge (wood, stone), the dark inside
 's':'#4a454a','t':'#6b655f','u':'#8a8377','y':'#a39b8b', # linen
 'M':'#5a3e44','N':'#75525a', # dried flowers
 '~':'rgba(8,5,16,0.5)','-':'rgba(8,5,16,0.28)'}
class G:
    """A grid in tile coordinates: x -2..19, y -8..33."""
    def __init__(s): s.g={}
    def px(s,x,y,c): s.g[(x,y)]=c
    def get(s,x,y): return s.g.get((x,y),'.')
    def row(s,x,y,t):
        for i,c in enumerate(t):
            if c!=' ': s.g[(x+i,y)]=c
    def edge(s,c):
        for x,y in [(x+dx,y+dy) for x,y in list(s.g) for dx,dy in((1,0),(-1,0),(0,1),(0,-1)) if (x+dx,y+dy) not in s.g]: s.g[(x,y)]=c
    def under(s,x,y,t): # shadow: only where nothing is drawn
        for i,c in enumerate(t):
            if c!=' ' and (x+i,y) not in s.g: s.g[(x+i,y)]=c
    def out(s):
        xs=[x for x,_ in s.g];ys=[y for _,y in s.g];x0,y0=min(xs),min(ys)
        return dict(rows=[''.join(s.get(x,y) for x in range(x0,max(xs)+1)) for y in range(y0,max(ys)+1)],ox=x0,oy=y0)
CX,TOP,D=8,3,4
HW=[3,4,4,5,6,6,6,6,5,5,5,5,5,5,4,4,4,4,4,3,3,3,3] # half width, head to foot
def box(g,left,foot,right,seam):
    """The box under the lid: the lid's shape pushed straight down D px."""
    for t,h in enumerate(HW):
        for x in range(-h,h+1):
            for k in range(1,D+1):
                c=left if x<-3 else right if x>3 else foot
                g.px(CX+x,TOP+t+k,c)
    for x in range(-6,7): # the dark line where the lid overhangs
        t=max(i for i,h in enumerate(HW) if h>=abs(x)); g.px(CX+x,TOP+t+1,seam)
def lowest(x): return TOP+max(i for i,h in enumerate(HW) if h>=abs(x)) # the lid's lowest row in this column
def shade(g): # contact shadow, thrown to the lower right
    b=TOP+len(HW)+D
    g.under(CX-5,b,'-~~~~~~~~~~-');g.under(CX-4,b+1,'-~~~~~~~~-')
    for t in range(6,23): g.under(CX+HW[t]+2,TOP+t+D-1,'~-')
def coffin_wood():
    g=G(); box(g,'b','b','a','a')
    for x in range(-3,4): g.px(CX+x,TOP+22+D,'a' if x in(-2,2) else 'b')
    for x in(-3,-1,0,1): g.px(CX+x,TOP+22+2,'c') # the foot board catches a little light
    for t,h in enumerate(HW): # three boards, lit to dark
        for x in range(-h,h+1):
            c='d' if x<-2 else 'd' if x<2 else 'c'
            if x in(-2,2): c='b'
            g.px(CX+x,TOP+t,c)
        g.px(CX-h,TOP+t,'e'); g.px(CX+h,TOP+t,'b')
    for x in(-3,-1,0,1): g.px(CX+x,TOP,'e')
    g.px(CX-1,TOP+1,'e')
    for x,t0,t1 in((-1,2,4),(-1,8,9),(-1,13,15),(-4,8,10)): # lit grain
        for t in range(t0,t1+1): g.px(CX+x,TOP+t,'e')
    for x,t0,t1 in((1,2,3),(0,19,20),(-3,8,9),(-3,14,15),(3,8,10),(4,11,12),(3,18,19)): # dark grain
        for t in range(t0,t1+1): g.px(CX+x,TOP+t,'c' if x<2 else 'b')
    for t,x in((8,1),(9,1),(10,0),(11,0),(12,0),(13,1),(14,1)): g.px(CX+x,TOP+t,'a') # the split board
    g.px(CX+1,TOP+11,'c')
    for t in(5,16): # iron straps, and where they turn down the sides
        h=HW[t]
        for x in range(-h,h+1): g.px(CX+x,TOP+t,'C'); g.px(CX+x,TOP+t+1,'B' if x>-h else 'C')
        for x,c in((-h+1,'E'),(0,'D'),(h-1,'D')): g.px(CX+x,TOP+t,c)
        g.px(CX+h,TOP+t,'B')
    g.px(CX+3,TOP+6,'q');g.px(CX-1,TOP+17,'q')
    # the warped left board: its end has sprung up past the foot
    g.px(CX-3,TOP+23,'e');g.px(CX-3,TOP+24,'a');g.px(CX-2,TOP+23,'b')
    g.edge('a'); shade(g); return g.out()
def coffin_stone():
    g=G(); box(g,'h','g','f','f')
    for x in range(-6,7): # a thick lid: one more pixel of slab below its top face
        y=lowest(x); g.px(CX+x,y+1,'h' if x<-3 else 'g' if x>3 else 'h'); g.px(CX+x,y+2,'f')
    for t,h in enumerate(HW):
        for x in range(-h,h+1): g.px(CX+x,TOP+t,'i')
        g.px(CX-h,TOP+t,'j'); g.px(CX+h,TOP+t,'h')
    g.row(CX-3,TOP,'jkkkjji')
    for t in(3,5,6): g.px(CX-HW[t],TOP+t,'k')
    # the raised cross: lit top and left, one clean shadow to its right and below, its foot worn away
    for t in range(3,18): g.row(CX-1,TOP+t,'kjg')
    g.row(CX-4,TOP+6,'ikkkkkkki'[0:9]);g.row(CX-3,TOP+7,'jjjjjjj');g.row(CX-3,TOP+8,'gg');g.row(CX+1,TOP+8,'ggg');g.px(CX+4,TOP+7,'g')
    g.row(CX-1,TOP+17,'jih');g.row(CX-1,TOP+18,'gg');g.px(CX-1,TOP+13,'j');g.px(CX+3,TOP+6,'j')
    # the chipped shoulder, its broken face paler, and one crack running from the edge below it
    g.px(CX+6,TOP+4,'g');g.px(CX+5,TOP+3,'g');g.px(CX+5,TOP+4,'k');g.px(CX+4,TOP+3,'j');g.px(CX+6,TOP+5,'g')
    for x,t in((5,10),(4,11),(4,12),(3,13),(3,14),(2,15)): g.px(CX+x,TOP+t,'f')
    for x,t in((-3,12),(-4,10),(-3,4)): g.px(CX+x,TOP+t,'h') # pits
    # moss from the foot
    for x,t,c in((-3,22,'p'),(-3,20,'r'),(-2,21,'r'),(-3,19,'p'),(-4,18,'p'),(-2,20,'p'),(-3,21,'r'),(-2,22,'p'),(-1,22,'o'),(-3,23,'o'),(-2,23,'o'),(-3,24,'o'),(-4,20,'o'),(-4,21,'o')): g.px(CX+x,TOP+t,c)
    g.edge('f'); shade(g); return g.out()
def brazier():
    g=G()
    g.row(5,3,'CDDCCB'); g.px(4,4,'D');g.px(3,5,'D');g.px(11,4,'C');g.px(12,5,'C') # back rim
    g.row(5,4,'n5n5n5');g.row(4,5,'5n4n5n4n')
    g.row(3,6,'EEEDDDDDCC');g.row(3,7,'DCCCCCCBBB');g.row(4,8,'CCBBqBBB');g.row(6,9,'CBBB')
    g.edge('A') # only the bowl: the legs are thin iron with floor showing between them, so they stay legs
    for x,y in((4,10),(3,11),(3,12),(2,13),(1,14)): g.row(x,y,'DA')
    for x,y in((11,10),(12,11),(12,12),(13,13),(13,14)): g.row(x,y,'CA')
    g.px(14,14,'C');g.px(15,14,'A')
    for y in range(11,15): g.row(7,y,'DA')
    g.px(6,14,'D');g.px(1,15,'A');g.px(6,15,'A');g.px(7,15,'A');g.px(14,15,'A')
    g.under(3,15,'-~~~~~~~~~-');g.under(3,14,'~~~~~~~~~~');g.under(4,13,'---------')
    return g.out()
def sconce():
    g=G()
    g.row(4,9,'EDDDDDDE');g.row(4,10,'CCBBBBBC') # the iron strap nailed across the wall
    g.edge('A')
    h=G()
    for y,r in((8,'ec'),(9,'DC'),(10,'CB'),(11,'ec'),(12,'dc'),(13,'dc')): h.row(7,y,r) # the stave through its ring
    h.px(7,14,'c')
    h.row(6,3,'nvnn');h.row(6,4,'vwvn');h.row(5,5,'xxwwvv');h.row(5,6,'wxxwwv');h.row(6,7,'wxwv') # wrapped cloth, wound on a slant
    h.edge('A'); g.g.update(h.g)
    return g.out()
def art(s): return [r for r in s.strip('\n').split('\n')]
BRAZ=[art(s) for s in('''
....3...
....3...
...33...
.3.323..
.3.223..
.332233.
33211233
32111123
.34.43.4
4.32.34.''','''
...3....
........
...33...
...323..
..32233.
3.32123.
33211123
32111123
.43.34.3
3.43.42.''','''
........
.....3..
...3.3..
..3323..
..32233.
.3221233
33211123
.2111123
.3.43.34
.34.23.4''','''
...3....
...33...
..323...
..3223.3
.32123.3
.3211233
33211123
32111122
.24.3.43
4.34.34.''','''
..3.....
..33....
..323...
3.3233..
3322223.
33211233
32111123
3211112.
.3.34.43
43.4.23.''','''
.....3..
........
...3....
..333...
..3223..
.332123.
32211233
32111123
.4.32.34
.32.43.4''')]
SCON=[art(s) for s in('''
..3..
..3..
.33..
.323.
33223
32113
32123
.323.''','''
...3.
.....
..33.
..23.
.3223
32113
32113
.323.''','''
.....
...3.
..33.
.323.
.3223
32123
32113
.323.''','''
..3..
..33.
.323.
.323.
32223
32113
32113
.323.''','''
.3...
.....
.33..
.323.
3223.
32113
32123
.323.''','''
.....
.3...
.33..
.323.
33223
32113
32113
.323.''')]
PROPS={'coffin_wood':coffin_wood(),'coffin_stone':coffin_stone(),'brazier':brazier(),'sconce':sconce()}
PROPS['brazier'].update(flame=BRAZ,fox=4,foy=-4)
PROPS['sconce'].update(flame=SCON,fox=5,foy=-4)

# ---- The rest of the crypt's dead (Art 2 DRAFT, Dec 20; only with ?tombs=1, js/area.js tombKind) ----
# RECIPE. Same box-pushed-down build as above. Each lid is its own layer with its own dark edge, so a shifted or broken lid
# parts cleanly from the box under it. The head and upper-left edge of every lid carries the lightest shade (l wood, m stone):
# that rim is what you see in the dark half of the hall. An open box = a pale rim, two rows of the far inner wall, then black.
# No bones anywhere: torn linen says "somebody was in here". 'loose' = pieces lying on the floor (they show, never block).
def over(a,b,edge=None):
    """Lay layer b (given its own dark edge) on top of a."""
    if edge: b.edge(edge)
    a.g.update(b.g); return a
def wood_lid(look,dx=lambda t:0,dy=0,skip=lambda x,t:False):
    g=G(); n=len(HW)
    def P(x,t,c):
        if 0<=t<n and abs(x)<=HW[t] and not skip(x,t): g.px(CX+x+dx(t),TOP+t+dy,c)
    seams=(-2,2) if look=='A' else (-3,1)
    for t,h in enumerate(HW):
        for x in range(-h,h+1): P(x,t,'b' if x in seams else 'd' if x<seams[1] else 'c')
        P(-h,t,'l' if t<13 else 'e'); P(h,t,'c' if t<7 else 'b')
        if t<6: P(1-h,t,'e')
    for x in range(-3,4): P(x,0,'l')
    for x in range(-2,3): P(x,1,'e' if x not in seams else 'b')
    if look=='A':
        grain=((-1,3,4),(-1,8,9),(-1,13,15),(-4,8,10)); dark=((0,19,20),(-3,8,9),(-3,14,15),(3,8,10),(4,11,12),(3,18,19)); split=((1,8),(1,9),(0,10),(0,11),(0,12),(1,13),(1,14)); straps=(5,16)
    else: # look B: boards of other widths, a knot, a board shrunk away from its neighbour toward the foot, one strap lower and rusted through
        grain=((-1,2,4),(-1,10,12),(-2,14,18),(-5,7,9)); dark=((0,12,13),(-4,10,12),(3,3,5),(3,11,14),(2,18,20)); split=((1,14),(1,15),(1,16),(1,20),(1,21),(1,22)); straps=(7,18)
    for x,a,b in grain:
        for t in range(a,b+1): P(x,t,'e')
    for x,a,b in dark:
        for t in range(a,b+1): P(x,t,'c' if x<2 else 'b')
    for x,t in split: P(x,t,'a')
    if look=='B':
        for x,t,c in((-1,5,'c'),(0,5,'b'),(-1,6,'b'),(0,6,'a')): P(x,t,c)
    for t in straps:
        h=HW[t]
        for x in range(-h,h+1): P(x,t,'C');P(x,t+1,'B')
        for x,c in((1-h,'E'),(0,'D'),(h-1,'D')): P(x,t,c)
    if look=='B':
        for x in(2,3): P(x,18,'q');P(x,19,'q')
        P(4,18,'c');P(4,19,'c')
    else: P(3,6,'q')
    return g
def stone_lid(look,dx=lambda t:0,dy=0,hw=None,top=None,cross=True):
    H=hw or HW;Y0=TOP if top is None else top;g=G();n=len(H)
    def P(x,t,c):
        if 0<=t<n and abs(x)<=H[t]: g.px(CX+x+dx(t),Y0+t+dy,c)
    for t,h in enumerate(H):
        for x in range(-h,h+1): P(x,t,'i')
        P(-h,t,'m' if t<n*.45 else 'k' if t<n*.7 else 'j'); P(h,t,'h')
        if t<5: P(1-h,t,'j')
    for x in range(-H[0],H[0]+1): P(x,0,'m')
    if not cross: return g
    if look=='A': # tall raised cross, chipped shoulder, a crack, moss at the foot
        for t in range(3,18): P(-1,t,'k');P(0,t,'j');P(1,t,'g')
        for x in range(-3,4): P(x,6,'k');P(x,7,'j')
        for x in(-3,-2,1,2,3): P(x,8,'g')
        P(-1,17,'j');P(0,17,'i');P(1,17,'h');P(-1,18,'g');P(0,18,'g')
        for x,t,c in((6,4,'g'),(5,3,'g'),(5,4,'k'),(4,3,'j'),(6,5,'g')): P(x,t,c)
        for x,t in((5,10),(4,11),(4,12),(3,13),(3,14),(2,15)): P(x,t,'f')
        moss=((-3,22,'p'),(-3,20,'r'),(-2,21,'r'),(-3,19,'p'),(-4,18,'p'),(-2,20,'p'),(-3,21,'r'),(-2,22,'p'),(-4,17,'o'))
    elif look=='B': # a cut border and a short broad cross, moss over the right shoulder, the foot corner broken off
        for t in range(2,21):
            h=H[t]-2; P(-h,t,'h');P(h,t,'j')
        for x in range(-2,3): P(x,2,'h');P(x,20,'j')
        for t in range(5,14): P(-1,t,'k');P(0,t,'k');P(1,t,'g')
        for x in range(-3,4): P(x,8,'k');P(x,9,'j')
        for x in(-3,-2,1,2,3): P(x,10,'g')
        P(-1,14,'g');P(0,14,'g')
        for x,t in((3,17),(2,18),(1,19),(1,20),(0,21),(0,22)): P(x,t,'f')
        for x,t in((3,19),(2,21),(3,21),(3,22),(2,22)): P(x,t,'h')
        moss=((6,5,'p'),(5,4,'r'),(5,5,'p'),(4,4,'p'),(6,6,'o'),(4,3,'r'),(5,6,'o'))
    else: # plain worn cross (cracked and ajar lids add their own damage)
        for t in range(4,17): P(-1,t,'k');P(0,t,'j');P(1,t,'g')
        for x in range(-3,4): P(x,7,'k');P(x,8,'j')
        for x in(-3,-2,1,2,3): P(x,9,'g')
        for x,t in((0,12),(-1,13),(0,13)): P(x,t,'i')
        P(-1,17,'g');P(0,17,'g');moss=((3,20,'p'),(3,21,'r'),(2,21,'p'),(2,22,'p'),(3,22,'o'))
    for m in moss: P(*m)
    return g
def tbox(wood,open_=False):
    g=G()
    if wood: box(g,'c','b','a','a')
    else: box(g,'h','g','f','f')
    if open_:
        n=len(HW)
        for t,h in enumerate(HW):
            for x in range(-h,h+1):
                rim=abs(x)==h or t in(0,n-1)
                g.px(CX+x,TOP+t,('l' if wood else 'm') if rim and (x<0 or t==0) else ('d' if wood else 'j') if rim else ('b' if wood else 'g') if t<3 else '0')
    return g
def fin(g,e): g.edge(e); shade(g); return g.out()
def t_wood(look):
    g=tbox(True); over(g,wood_lid(look))
    for x in range(-3,4): g.px(CX+x,TOP+23,'a')
    for x in(-3,-1,0,1): g.px(CX+x,TOP+24,'c')
    if look=='A': g.px(CX-3,TOP+23,'l');g.px(CX-3,TOP+24,'a')
    else: g.px(CX,TOP+24,'a');g.px(CX,TOP+25,'a')
    return fin(g,'a')
def t_stone(look):
    g=tbox(False); over(g,stone_lid(look))
    for x in range(-3,4): g.px(CX+x,TOP+23,'h');g.px(CX+x,TOP+24,'f')
    if look=='A': g.px(CX-3,TOP+23,'p');g.px(CX-2,TOP+23,'o')
    return fin(g,'f')
def t_cracked():
    # broken clean across: the foot half has slipped down and to the right, a black gap between the halves
    g=tbox(False,True); L=stone_lid('C'); a,b=G(),G()
    br=lambda x:{-6:15,-5:15,-4:15,-3:14,-2:14,-1:13,0:13,1:13,2:12,3:11,4:11,5:10,6:10}[x] # one slant, never a level pair of gaps (that made a face)
    for (x,y),c in L.g.items():
        t=y-TOP; k=br(x-CX)
        if t<k: a.g[(x,y)]=c
        elif t>k and t<len(HW)-1: b.g[(x+1,y+1)]='k' if t==k+1 and c in 'ijkm' else c
    over(over(g,a),b,'f')
    for x,t in((-3,4),(-4,5),(-4,6),(-3,7)): g.px(CX+x,TOP+t,'g') # a hairline off the shoulder
    return fin(g,'f')
def ajar(wood,side):
    # the lid dragged askew: its head end swung over by 4 px, so the box gapes down one side and at the head
    dx=lambda t:int(round(side*(4.4-t*0.2))) if t<20 else 0
    g=tbox(wood,True)
    if wood: # the shroud in the gap: one strip of linen dragged out over the side of the box
        s=-side
        for t in range(3,9): g.px(CX+s*4,TOP+t,'t')
        for t,a,b in((7,4,5),(8,4,6),(9,4,6),(10,5,6),(11,5,6),(12,5,6),(13,5,6),(14,5,5)):
            for x in range(a,b+1): g.px(CX+s*x,TOP+t,'t' if x==b and s>0 or t>12 else 'y' if t in(8,9) else 'u')
    L=wood_lid('A' if side>0 else 'B',dx,1) if wood else stone_lid('C',dx,1)
    over(g,L,'a' if wood else 'f'); return fin(g,'a' if wood else 'f')
def t_broken():
    # the lid caved in: a ragged black hollow, board ends snapped to pale points round it, linen torn on them
    top={-6:8,-5:8,-4:7,-3:9,-2:6,-1:8,0:9,1:7,2:6,3:8,4:9,5:8,6:8}; bot={-6:13,-5:14,-4:15,-3:14,-2:16,-1:15,0:13,1:15,2:16,3:14,4:13,5:12,6:12}
    hole=lambda x,t:abs(x)<HW[t] and top[x]<=t<=bot[x]
    g=tbox(True,True); L=wood_lid('C'if 0 else 'A',skip=hole)
    over(g,L)
    for x in range(-4,5): # splintered ends: pale above the hole, darker below it
        if abs(x)<HW[top[x]]: g.px(CX+x,TOP+top[x]-1,'l' if x%2 else 'e')
        if abs(x)<HW[bot[x]]: g.px(CX+x,TOP+bot[x]+1,'e' if x in(-1,2) else 'd')
        for t in range(top[x],bot[x]+1):
            if hole(x,t): g.px(CX+x,TOP+t,'0')
    for x,t,c in((-1,9,'b'),(-1,10,'c'),(0,10,'c'),(0,11,'d'),(1,11,'d'),(1,12,'e'),(2,12,'l')): g.px(CX+x,TOP+t,c) # a snapped board hanging in
    # torn shroud: one long rag caught on the lower splinters, trailing down over the lid
    for x,t,c in((-3,12,'t'),(-3,13,'u'),(-3,14,'u'),(-3,15,'y'),(-3,16,'y'),(-3,17,'u'),(-3,18,'t'),(-2,14,'t'),(-2,15,'u'),(-2,16,'u'),(-2,17,'t'),(-4,15,'t')): g.px(CX+x,TOP+t,c)
    for x in range(-3,4): g.px(CX+x,TOP+23,'a')
    return fin(g,'a')
def t_small():
    # a child's: two thirds the size, a small cross, a bunch of dried flowers laid on it
    H=[2,3,3,4,4,4,4,4,3,3,3,3,3,2,2,2];Y0=11;g=G()
    for t,h in enumerate(H):
        for x in range(-h,h+1):
            for k in(1,2,3): g.px(CX+x,Y0+t+k,'h' if x<-2 else 'f' if x>2 else 'g')
    over(g,stone_lid('',hw=H,top=Y0,cross=False))
    for t in range(2,9): g.px(CX-1,Y0+t,'k');g.px(CX,Y0+t,'g')
    g.row(CX-2,Y0+4,'kkk');g.row(CX,Y0+5,'gg');g.px(CX-2,Y0+5,'g')
    for x,t,c in((-2,9,'N'),(-1,9,'M'),(0,9,'N'),(1,10,'N'),(-1,10,'x'),(-2,10,'M'),(0,10,'M'),(0,11,'p'),(1,11,'M'),(1,12,'p'),(2,13,'o'),(1,9,'x')): g.px(CX+x,Y0+t,c)
    for x in range(-2,3): g.px(CX+x,Y0+16,'f')
    g.edge('f'); g.under(CX-4,30,'-~~~~~~~~-'); g.under(CX-3,31,'-~~~~~~-')
    for t in range(4,16): g.under(CX+H[t]+2,Y0+t+2,'~-')
    return g.out()
# --- coffins lying across (head to the left), two tiles wide
def hh(t,L,b=6): # half width t px from the head
    s=L*0.27; return int(round((b*0.5+(b*0.5)*t/s) if t<s else b-(b*0.48)*(t-s)/(L-1-s)))
def hbox(x0=2,cy=7,L=28,cloth=True):
    g=G()
    for t in range(L):
        h=hh(t,L)
        for k in(1,2,3,4): g.px(x0+t,cy+h+k,'h' if k<2 else 'g' if t<L*.75 else 'f')
    for t in range(L):
        h=hh(t,L);e=t<2 or t>L-3
        for y in range(-h,h+1): g.px(x0+t,cy+y,'i' if e else '0')
        g.px(x0+t,cy-h,'m' if t<L*.6 else 'k'); g.px(x0+t,cy+h,'j' if t<L*.6 else 'i')
        if not e and h>2:
            g.px(x0+t,cy-h+1,'h');g.px(x0+t,cy-h+2,'g')
    g.px(x0,cy-1,'m');g.px(x0,cy,'k');g.px(x0+1,cy-1,'k')
    if cloth: # the shroud thrown back, one end hanging over the front
        g.row(x0+9,cy-1,'uyyu');g.row(x0+8,cy,'uyytuyu');g.row(x0+7,cy+1,'tuyyuuytut');g.row(x0+9,cy+2,'tuuyyutt');g.row(x0+12,cy+3,'uyyu')
        h=hh(13,L)
        for y in range(cy+4,cy+h+4): g.row(x0+12,y,'uyu' if y%2 else 'tyu')
        g.row(x0+12,cy+h+4,'t u')
    return g
def hlid(x0,cy,L,b,shear=0.0,keep=lambda t,y:True):
    g=G()
    def P(t,y,c,z=0):
        if 0<=t<L and keep(t,y): g.px(x0+t,cy+int(round(t*shear))+y+z,c)
    for t in range(L):
        h=hh(t,L,b)
        P(t,h,'g',1);P(t,h,'f',2)
        for y in range(-h,h+1): P(t,y,'i')
        P(t,-h,'m' if t<L*.6 else 'k')
        if t==0:
            for y in range(-h,h+1): P(t,y,'m')
    c=int(L*.3)
    for t in range(3,L-4): P(t,-1,'k');P(t,0,'j');P(t,1,'g')
    for y in range(-3,3): P(c,y,'k');P(c+1,y,'j');P(c+2,y,'g')
    P(c,3,'g');P(c+1,3,'g');P(c+2,-1,'k');P(c+2,0,'j')
    return g
def hfloor(g,x0,x1,y): g.under(x0,y,'-'+'~'*(x1-x0-1)+'-');g.under(x0+2,y+1,'-'*(x1-x0-3))
def open_fallen():
    # the lid has fallen in front and lies flat, cracked in two
    g=hbox(); g.edge('f')
    br=lambda y:15+(1 if y%2 else 0)+(y>1)
    a=hlid(4,19,26,4.4,-0.03,lambda t,y:t<br(y)); b=hlid(5,20,26,4.4,-0.03,lambda t,y:t>br(y))
    l=G(); over(l,a,'f'); over(l,b,'f'); l.row(20,26,'kj');l.px(21,27,'g')
    hfloor(l,4,31,26); hfloor(g,3,31,17)
    r=g.out(); r['loose']=l.out(); return r
def open_stood():
    # the lid stood on end against the head: a tall slab, cross upright, its thickness showing down the right side
    l=G(); H=[2,3,3,4,4,4,4,4,4,4,3,3,3,3,3,3,3,2,2,2,2]
    for t,h in enumerate(H):
        sx=0
        for x in range(-h,h+1): l.px(sx+x,-12+t,'i')
        l.px(sx-h,-12+t,'m' if t<12 else 'k');l.px(sx+h,-12+t,'g');l.px(sx+h+1,-12+t,'f')
        if t==0:
            for x in range(-h,h+1): l.px(sx+x,-12,'m')
        if 3<=t<=16: l.px(sx-1,-12+t,'k');l.px(sx,-12+t,'j');l.px(sx+1,-12+t,'g')
        if t==6: l.row(sx-3,-6,'kkkkkk')
        if t==7: l.row(sx-3,-5,'gg');l.row(sx+1,-5,'gg')
    l.edge('f'); l.under(-3,10,'-~~~~~~-')
    g=hbox(x0=6); g.edge('f'); hfloor(g,7,35,17)
    r=g.out(); r['loose']=l.out(); r['under']=1; return r
def smashed():
    # grave robbers: only the lid's head end still on, the rest in lumps on the floor, the crowbar left wedged under it
    g=hbox(cloth=False)
    g.row(17,6,'uyyu');g.row(16,7,'tuyyyut');g.row(17,8,'ttuyut');g.row(20,9,'tuu')
    over(g,hlid(1,5,28,5.8,0.0,lambda t,y:t<11+(y%3)-(y>2)),'f')
    for x,y in((12,2),(13,4),(12,5),(13,7),(12,8)): g.px(x,y,'k')
    g.edge('f')
    c=G() # the crowbar, a bent claw at its top
    for i in range(13): c.px(12+int(i*.62),9-i,'E' if i%5==4 else 'D');c.px(13+int(i*.62),9-i,'C')
    c.row(20,-5,'EDD');c.px(22,-4,'D');c.px(23,-3,'C')
    over(g,c,'A')
    l=G()
    for x,y,rows in((17,15,('mkj','jih','gf')),(24,14,('mkkj','jiihg',' gff')),(30,16,('kj','gg')),(12,17,('kj','hg'))):
        q=G()
        for i,r in enumerate(rows): q.row(x,y+i,r)
        over(l,q,'f')
    hfloor(l,11,33,19); hfloor(g,3,31,16)
    r=g.out(); r['loose']=l.out(); return r
def tomb_base(moss=False):
    # a nobleman's box: three arches cut in the front, a stepped plinth
    g=G()
    for x in range(1,31):
        g.px(x,26,'k' if x<18 else 'j')
        for y,c in((27,'h'),(28,'h'),(29,'g')): g.px(x,y,c)
    for y in range(13,26):
        for x in range(3,29): g.px(x,y,'g' if y<15 else 'h' if x<22 else 'g')
        g.px(3,y,'i')
    for ax in(5,13,21):
        for x in range(ax,ax+6):
            for y in range(17,25):
                if y==17 and x in(ax,ax+5): continue
                g.px(x,y,'f' if y>18 or x<ax+4 else 'g')
        for x in range(ax+1,ax+5): g.px(x,16,'j')
        for x,y in((ax,17),(ax+5,17)): g.px(x,y,'j' if x==ax else 'i')
        for y in range(18,25): g.px(ax+5,y,'i' if ax<20 else 'h')
        for x in range(ax,ax+6): g.px(x,25,'i')
    for x,y in((25,27),(26,28),(26,29)): g.px(x,y,'f')
    for x,y,c in((2,27,'p'),(3,26,'r'),(4,26,'p'),(3,27,'o'),(5,27,'o'),(4,25,'p')): g.px(x,y,c)
    return g
def tomb_lid(x0=0,w=32):
    g=G()
    for x in range(x0,x0+w):
        for y in range(2,12): g.px(x,y,'h')
        g.px(x,2,'m' if x<x0+w*.6 else 'k');g.px(x,12,'i');g.px(x,13,'g');g.px(x,11,'j')
    for y in range(2,12): g.px(x0,y,'m' if y<8 else 'k');g.px(x0+w-1,y,'g');g.px(x0+1,y,'i')
    for x in range(x0+1,x0+w-1): g.px(x,3,'i')
    return g
def effigy(g,x0,knight):
    # carved lying on the lid, head on a pillow at the left, in a panel sunk dark so the pale figure stands off it
    for x in range(x0+2,x0+30):
        for y in range(3,11):
            if (x,y) in g.g: g.px(x,y,'g')
    for x,y,r in((3,4,'iiii'),(3,5,'ijji'),(3,6,'ijji'),(3,7,'ijji'),(3,8,'iiii'),(3,9,'hhhh'), # pillow
                 (6,4,' mm'),(5,5,'mmmkj'),(5,6,'mmkkj'),(5,7,'kkkji'),(6,8,'jji')): g.row(x0+x,y,r)
    if knight: # broad shoulders, two armoured legs parted, sword laid down his front, a small dog at his feet
        for x,y,r in((11,3,'mmm'),(10,4,'mmkkkk'),(10,5,'mkkkkkjkkkkkkkk'),(10,6,'kkkjjjjjjjjjjji'),(10,7,'kkjjjjj'),(18,7,'kkkkkkj'),(10,8,'kjjjiiijjjjjjji'),(10,9,'jjiii'),(25,4,'mk'),(25,5,'kj'),(25,7,'kj'),(25,8,'ji')): g.row(x0+x,y,r)
        for x in range(17,25): g.px(x0+x,9,'f')
        g.row(x0+12,6,'wDEEEEEEEEE');g.px(x0+14,5,'E');g.px(x0+14,7,'E');g.px(x0+13,5,'m');g.px(x0+13,7,'k')
        g.row(x0+28,6,'m');g.row(x0+27,7,'kkj');g.row(x0+27,8,'jji')
    else: # a lady: folded hands, one long gown widening to the hem
        for x,y,r in((11,4,'mmkk'),(10,5,'mmkkkkkkkkkkkkkk'),(10,6,'mkkkkjjjjjjjjjjjj'),(10,7,'kkkjjjjjjjjjjjji'),(10,8,'kjjjiiiiijjjjjii'),(11,9,'jiii   iiiiiii'),(19,4,'kkkkkk')): g.row(x0+x,y,r)
        g.row(x0+14,6,'mmg');g.row(x0+14,7,'mkg')
        for x in range(18,26): g.px(x0+x,6,'i')
def sarc(v):
    g=tomb_base()
    if v=='cracked': # the lid shoved along and broken: the head end gapes black, a jagged break through the carving
        for y in range(3,13):
            for x in range(1,8): g.px(x,y,'0' if 1<x and y>5 else 'g' if y>3 and x>1 else 'k')
            g.px(1,y,'k')
        for x in range(1,8): g.px(x,12,'j');g.px(x,13,'g')
        l=tomb_lid(4,29); effigy(l,4,False)
        k=lambda y:19+(y//2)-(1 if y%4==1 else 0)
        a,b=G(),G()
        for (x,y),c in l.g.items():
            if x>33: continue
            if x<k(y): a.g[(x,y)]=c
            elif x>k(y): b.g[(x,y+1)]=c
        over(g,b,'f'); over(g,a,'f')
        g.row(1,14,'kj');g.px(2,15,'g')
    else:
        l=tomb_lid()
        if v=='knight': effigy(l,0,True)
        else: # plain: a long raised cross lying along the lid, worn, moss creeping in from the far corner
            for x in range(5,27): l.px(x,6,'k');l.px(x,7,'j');l.px(x,8,'g')
            for y in range(4,11): l.px(10,y,'k');l.px(11,y,'j');l.px(12,y,'g')
            l.px(12,6,'k');l.px(12,7,'j');l.row(17,6,'j i');l.row(21,7,'ii')
            for x,y in((22,2),(23,3),(23,4),(24,5),(24,9),(25,10)): l.px(x,y,'f')
            for x,y,c in((28,2,'r'),(29,2,'p'),(30,2,'r'),(29,3,'p'),(30,3,'p'),(30,4,'o'),(28,3,'o'),(30,5,'o'),(31,3,'p'),(27,2,'p')): l.px(x,y,c)
        over(g,l,'f')
    g.edge('f'); g.under(0,31,'-'+'~'*31+'--')
    for y in range(16,31): g.under(31,y,'~-')
    return g.out()
def slab(body):
    # embalming table: a thick slab with a gutter cut round its top, on two stout block legs, dark between them
    g=G()
    for lx in(3,23):
        for y in range(9,15):
            for x in range(lx,lx+6): g.px(x,y,'h' if x<lx+4 else 'g')
            g.px(lx,y,'i')
    for x in range(0,32):
        for y in range(1,9): g.px(x,y,'i')
        g.px(x,1,'m' if x<20 else 'k');g.px(x,8,'j');g.px(x,9,'g');g.px(x,10,'g')
    for y in range(1,9): g.px(0,y,'m');g.px(31,y,'h')
    for x in range(2,30): g.px(x,3,'g');g.px(x,7,'j')
    for y in range(3,7): g.px(2,y,'g');g.px(29,y,'k')
    for x,y in((26,9),(27,10),(26,8)): g.px(x,y,'f')
    g.edge('f')
    if body: # someone under a shroud: head, folded arms, knees and feet push the cloth up; bands tie it; it hangs over the front
        b=G()
        # the top of the cloth, column by column: head, neck, chest and folded arms, the long legs, feet standing up
        prof=[0,-2,-3,-3,-3,-2,0,1,0,-1,-2,-2,-2,-1,-1,0,0,0,0,0,0,0,-1,-1,-2,-1]
        for i,y0 in enumerate(prof):
            x=3+i; end=6 if i%6 in(0,1,2) else 5
            for y in range(y0,end+1):
                k=y-y0; b.px(x,y,'y' if k==0 or (k==1 and i<13) else 'u' if y<3 else 't')
        for x in(8,14,20,26): b.px(x,4,'s');b.px(x,5,'s') # a few straight folds where it hangs over the front
        for y in range(-1,3): b.px(9,y,'t')
        for x in range(10,17): b.px(x,2,'t') # under the folded arms
        for x in range(17,26): b.px(x,2,'t')
        for x in(12,21): # the bands that tie it
            for y in range(prof[x-3],4): b.px(x,y,'x' if y<1 else 'w')
        over(g,b,'s')
    else: # bare: an old stain by the gutter, a folded cloth, a basin and the long hook
        for x,y,r in((11,4,'hggggh'),(10,5,'hgqqggh'),(12,6,'hggh')): g.row(x,y,r)
        c=G(); c.row(20,2,'CEDDDC');c.row(20,3,'DAAAAC');c.row(20,4,'DDCCCB');c.row(21,5,'CCBB'); over(g,c,'A')
        c=G(); c.row(4,2,'yyyyu');c.row(4,3,'uuuut');c.row(4,4,'yyyuu');c.row(4,5,'tttts'); over(g,c,'s')
        g.row(12,2,'EDDDC')
        g.px(11,3,'D')
    hfloor(g,2,31,15)
    return g.out()
def robber():
    # a robber who didn't get out: face down in his hooded cloak, boots to the left, one arm stretched toward the coffin, his
    # torch gone out beside him. Cloth and leather only; what makes it a body is boots + legs + back + hood + the reaching arm.
    b=G()
    for x,y,r in((0,5,'CC'),(0,6,'CBB'),(0,7,'BBB'),(3,6,'ttttttt'),(3,7,'sssssss'), # two legs side by side, boot toes down
                 (0,10,'CC'),(0,11,'CBB'),(0,12,'BBB'),(3,10,'ttttttt'),(3,11,'sssssss')): b.row(x,y,r)
    c=G() # the back of his coat: narrow at the belt, wide at the shoulders, light along the top, dark below
    for x,y,r in((16,4,'xxx'),(13,5,'xxwwwwx'),(9,6,'xxxwwwwwwwww'),(9,7,'wwwwwwwwwwww'),(9,8,'wwwwwwwwwwww'),(9,9,'vwwwwwwwwwww'),(9,10,'vvvwwwwwwwww'),(9,11,'vvvvvvvwwwwv'),(13,12,'vvvvvvv'),(16,13,'vvv')): c.row(x,y,r)
    for y in range(6,12): c.px(12,y,'a' if y%5 else 'D') # belt and its buckle strap
    for x in range(14,19): c.px(x,8,'v') # the fold down his spine
    h=G() # the hood pulled over his head, darker than the coat
    for x,y,r in((22,6,'wvv'),(21,7,'wvvvv'),(21,8,'wvvvv'),(21,9,'vvvvb'),(21,10,'vvvbb'),(22,11,'bbb')): h.row(x,y,r)
    a=G() # one arm thrown forward toward the coffin, a bare hand at the end of it
    for x,y,r in((18,3,'xxxwwwww'),(18,4,'wwwwwwvv'),(26,3,'uyu'),(26,4,'uu'),(29,2,'u'),(29,4,'u')): a.row(x,y,r)
    over(b,c,'a'); over(b,a,'a'); over(b,h,'a'); b.edge('a')
    t=G()
    for i in range(8): t.px(19+i,15,'d');t.px(19+i,14,'e' if i<6 else 'n')
    t.row(26,13,'nvn');t.row(26,14,'vnnn');t.row(26,15,'nnv'); over(b,t,'a')
    b.under(3,14,'~~~~~~~~~~~~~~~~~');b.under(12,15,'~~~~~~~~~~~~~~~~~-')
    return b.out()
TOMBS={'tc_woodA':t_wood('A'),'tc_woodB':t_wood('B'),'tc_stoneA':t_stone('A'),'tc_stoneB':t_stone('B'),'tc_cracked':t_cracked(),'tc_ajar':ajar(False,1),
 'tc_wood_ajarA':ajar(True,1),'tc_wood_ajarB':ajar(True,-1),'tc_wood_broken':t_broken(),'tc_small':t_small(),
 'open_1':open_fallen(),'open_3':open_stood(),'smashed':smashed(),'sarc_knight':sarc('knight'),'sarc_cracked':sarc('cracked'),'sarc_plain':sarc('plain'),
 'slab_body':slab(True),'slab_bare':slab(False),'robber':robber()}
PROPS.update(TOMBS)
if __name__=='__main__':
    root=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    for p in PROPS.values():
        for f in p.get('flame',[]): assert len({len(r) for r in f})==1,f
    with open(os.path.join(root,'js/data/cryptprops.js'),'w') as f:
        f.write("// Crypt props love pass (Art 2, Dec 20): coffins, brazier, wall torch as pixel pictures (written by tools/cryptprops/draw.py).\n// Drawn in the crypt (js/area.js cpPic, js/world.js cpFlame); flame = pictures drawn after the light.\n'use strict';\nconst CRYPTPROPS="+json.dumps(dict(pal=PAL,props=PROPS),separators=(',',':'))+';\n')
    from PIL import Image
    def put(im,rows,X,Y):
        for y,r in enumerate(rows):
            for x,c in enumerate(r):
                if c=='.': continue
                v=PAL[c]
                if v[0]=='#': im.putpixel((X+x,Y+y),tuple(int(v[i:i+2],16) for i in(1,3,5)))
                else: a=float(v.split(',')[3][:-1]); im.putpixel((X+x,Y+y),tuple(int(q*(1-a)+w*a) for q,w in zip(im.getpixel((X+x,Y+y)),(8,5,16))))
    im=Image.new('RGB',(200,196),(44,40,52)); X,Y=6,14
    for k,p in PROPS.items():
        wide=max(p['ox']+len(p['rows'][0]),18)+3
        if X+wide>198: X=6;Y+=46
        L=p.get('loose'); order=[p] if not L else [L,p] if p.get('under') else [p,L]
        for q in order: put(im,q['rows'],X+q['ox'],Y+q['oy'])
        if 'flame' in p: put(im,p['flame'][0],X+p['fox'],Y+p['foy'])
        X+=wide
    os.makedirs(os.path.join(root,'out'),exist_ok=True)
    im.resize((im.width*8,im.height*8),0).save(os.path.join(root,'out/cryptprops-sheet.png'))
