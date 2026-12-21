"""Crypt props love pass PILOT (Art 2 DRAFT, Dec 20): wooden coffin, stone coffin, brazier and wall torch as pixel pictures at true size.
Run from the repo root: python3 tools/cryptprops/draw.py -> writes js/data/cryptprops.js and out/cryptprops-sheet.png (10x).
Shown only with ?cryptprops=1, in the crypt. (ox, oy) = a picture's top-left from the object's tile top-left (tile = 16 px).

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
if __name__=='__main__':
    root=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    for p in PROPS.values():
        for f in p.get('flame',[]): assert len({len(r) for r in f})==1,f
    with open(os.path.join(root,'js/data/cryptprops.js'),'w') as f:
        f.write("// Crypt props love pass pilot (Art 2 DRAFT, Dec 20): coffins, brazier, wall torch as pixel pictures (written by tools/cryptprops/draw.py).\n// Shown only with ?cryptprops=1 (js/area.js cpPic, js/world.js cpFlame); flame = pictures drawn after the light.\n'use strict';\nconst CRYPTPROPS="+json.dumps(dict(pal=PAL,props=PROPS),separators=(',',':'))+';\n')
    from PIL import Image
    im=Image.new('RGB',(150,46),(44,40,52))
    def put(rows,X,Y):
        for y,r in enumerate(rows):
            for x,c in enumerate(r):
                if c=='.': continue
                v=PAL[c]
                if v[0]=='#': im.putpixel((X+x,Y+y),tuple(int(v[i:i+2],16) for i in(1,3,5)))
                else: a=float(v.split(',')[3][:-1]); im.putpixel((X+x,Y+y),tuple(int(q*(1-a)+w*a) for q,w in zip(im.getpixel((X+x,Y+y)),(8,5,16))))
    for i,(k,p) in enumerate(PROPS.items()):
        X=3+i*20; put(p['rows'],X+p['ox'],10+p['oy'])
        if 'flame' in p: put(p['flame'][0],X+p['fox'],10+p['foy']); put(p['rows'],X+36+p['ox'],10+p['oy'])
        print(k,len(p['rows'][0]),'x',len(p['rows']),'at',p['ox'],p['oy'])
    os.makedirs(os.path.join(root,'out'),exist_ok=True)
    im.resize((im.width*10,im.height*10),0).save(os.path.join(root,'out/cryptprops-sheet.png'))
