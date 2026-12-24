"""RUG2 (Art 2 DRAFT, Dec 23): the Skeleton King's worn red runner (crypt throne room, `carpet 21 7`, 2x6 tiles) as a pixel
picture at true size, three takes. The game draws a take in the crypt only with ?rug2=a|b|c (js/area.js); Dungeon 1 keeps the old rug.
  python3 tools/cryptrug/draw.py          -> js/data/cryptrug.js and out/cryptrug-sheet.png (6x)
  python3 tools/cryptrug/draw.py --film   -> /tmp/rug/{today,a,b,c}.png (rug + throne, 4x) and {..}_close.png (rug, 6x), true light

RECIPE. Deep red pile (three shades + a warm highlight, the edge its own darkest red), tarnished gold from the throne set.
Layout, 26 x 91 px from the throne end down to the door: a dark selvage, a thin gold guard line, a 3 px woven border band with a
repeating motif, a second guard line, then the field. Wear follows the walking line down the middle: first the pile goes flat
and dull (pattern still faintly there, gold gone straw), then threadbare (the tan foundation shows as fine woven rows). Holes are
few and real: the floor shows, pale warp threads hang across them lengthwise. Stains are dark brown blots with a darker rim.
The door end ends in knotted tassels (pairs of threads, some lost). Kept dull: the floor, never brighter than the characters."""
import asyncio, json, math, os, sys
ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0,os.path.join(ROOT,'tools/cryptprops'))
from draw import G
PAL={ # red pile: edge, dark, mid, light, warm highlight, abrash (a slightly different dye lot)
 '1':'#22090f','2':'#36101a','3':'#4c1820','4':'#622228','5':'#7a3430','R':'#441520',
 # worn: flattened pile, dull dark, foundation, pale threads
 '6':'#563030','W':'#3e1f26','7':'#5c483c','8':'#74604c',
 # stains
 '9':'#2a1416','0':'#1c0c10',
 # tarnished gold (throne set), purple (the King's)
 'm':'#4a3820','n':'#7a5e30','o':'#a88644','p':'#cdb070','r':'#2e1f4c','s':'#432e69','t':'#5b4186',
 # underside of the carpet (take C's flipped corner)
 'u':'#5a3c36','v':'#705442','w':'#3a262c',
 '~':'rgba(8,5,16,0.5)','-':'rgba(8,5,16,0.28)'}
W,H=26,91
def h(x,y,s=0): # a fixed hash 0..1
    x,y,s=int(x),int(y),int(s*7)
    n=(x*374761393+y*668265263+s*982451653)&0xffffffff; n=(n^(n>>13))*1274126177&0xffffffff; return ((n^(n>>16))&0xffff)/65535
def band(k,t,style):
    """The 3 px woven border: k = 0..2 across the band (0 = outside), t = along it. '.' = the band's dark ground."""
    if style=='diamond': # a diamond chain: small gold lozenges with dark hearts, one ground row between
        return ['.n.','n1n','.o.','...','.m.','...'][t%6][k]
    if style=='zigzag': # a running zigzag with gold dots in its bays
        z=[0,1,2,1][t%4]
        return ('o' if t%8==2 else 'n') if k==z else '.'
    if style=='cord': # a twisted cord: two strands winding round
        return ('o' if t%6==1 else 'n') if k==t%3 else '.'
def base(style,guard_in):
    """Selvage, guards, border band, plain field. Returns G and a dict of what each pixel is (for wear)."""
    g=G(); kind={}
    for y in range(H):
        for x in range(W):
            d=min(x,W-1-x); e=min(y,H-1-y); r=min(d,e)
            if r==0: c,k='1','edge'
            elif r==1: c,k=('m' if h(x,y,3)>0.25 else '2'),'gold'
            elif r in(2,3,4):
                if d<=4 and e<=4: # corner squares: a gold rosette
                    a,b=(x if x<5 else W-1-x)-2,(y if y<5 else H-1-y)-2
                    c='o' if (a,b)==(1,1) else 'n' if abs(a-1)+abs(b-1)==1 else '2'; k='gold' if c!='2' else 'dark'
                else:
                    if d==r: kk,t=(x if x<5 else W-1-x)-2,y
                    else: kk,t=(y if y<5 else H-1-y)-2,x
                    c=band(kk,t,style); k='gold' if c in 'onm' else 'dark'; c='2' if c=='.' else c
            elif r==5: c,k=guard_in,('gold' if guard_in in 'nom' else 'dark')
            else:
                c='R' if (y//9)%5==2 else '3'; k='red'
            g.px(x,y,c); kind[(x,y)]=k
    return g,kind
def lozenge(g,kind,cx,cy,hw,fill,line,dot=None):
    """A diamond centred between columns cx-1 and cx (the field has an even width), half width hw."""
    for dy in range(-hw,hw+1):
        w=hw-abs(dy)
        for i in range(-w-1,w+1):
            x=cx+i; edge=i in(-w-1,w)
            g.px(x,cy+dy,line if edge else fill); kind[(x,cy+dy)]='gold' if edge and line in 'nom' else 'red'
    if dot: g.px(cx-1,cy,dot);g.px(cx,cy,dot); kind[(cx-1,cy)]=kind[(cx,cy)]='gold'
CROWN=['n.n..n.n','n.o..o.n','nooppoon','noooooon','nnnnnnnm']
def crown(g,kind,x,y):
    for j,row in enumerate(CROWN):
        for i,c in enumerate(row):
            if c!='.': g.px(x+i,y+j,c); kind[(x+i,y+j)]='gold'
WORN1={'3':'6','R':'6','4':'6','5':'6','2':'W','1':'W','o':'7','n':'7','m':'6','p':'8','s':'W','r':'W','t':'6'}
def wear(g,kind,f):
    """f(x,y) -> 0 kept, 1 flattened, 2 threadbare. Threadbare shows the foundation: tan rows with paler weft lines."""
    for (x,y),c in list(g.g.items()):
        if c in '~-': continue
        lv=f(x,y)
        if lv==1: g.px(x,y,WORN1.get(c,c))
        elif lv>=2: g.px(x,y,'8' if y%2==0 and h(x,y,9)>0.3 else '7')
def walkline(top,bot,half,wob,seed,bare=0.55):
    """The walking line down the middle: worn where you'd step, wider and barer toward the door, ragged at the rim."""
    def f(x,y):
        if y<top or y>bot: return 0
        u=(y-top)/max(1,bot-top)
        cx=12.5+wob*math.sin(y*0.21+seed)
        hw=half*(0.55+0.6*u)+1.2*math.sin(y*0.37+seed*2)
        d=abs(x-cx)+h(x,y,seed)*1.6
        if d<hw*bare: return 2
        if d<hw: return 1
        return 0
    return f
def hole(g,cx,cy,rows):
    """rows: '#' = hole (floor shows), '|' = a pale thread across it, '+' = frayed rim (foundation)."""
    for j,row in enumerate(rows):
        for i,c in enumerate(row):
            p=(cx+i,cy+j)
            if c=='#': g.g.pop(p,None)
            elif c=='|': g.px(*p,'8')
            elif c==':': g.px(*p,'7')
            elif c=='+': g.px(*p,'7' if h(*p,5)>0.4 else '8')
            elif c=='8': g.px(*p,'8')
            elif c=='~': g.g.pop(p,None); g.px(*p,'~')        # the floor, in the shadow of the pile's cut edge
def stain(g,cx,cy,rows):
    """'x' = the blot, 'o' = its darker dried rim."""
    for j,row in enumerate(rows):
        for i,c in enumerate(row):
            p=(cx+i,cy+j)
            if p not in g.g: continue
            if c=='x': g.px(*p,'9' if g.g[p] not in 'onp78' else 'm')
            elif c=='o': g.px(*p,'0')
def fray_sides(g,seed,n=6):
    """Bitten selvage: a few edge pixels gone, the guard showing raw beside them."""
    for k in range(n):
        y=8+int(h(k,seed,1)*(H-16)); x=0 if h(k,seed,2)<0.5 else W-1
        g.g.pop((x,y),None); g.g.pop((x,y+1),None)
        if h(k,seed,3)<0.5: g.g.pop((x,y+2),None)
        g.px(x+(1 if x==0 else -1),y,'7')
def tassels(g,y0,down,lost=(),short=(),splay=()):
    """Knotted tassels off one end: a knot every 3 px, two threads hanging 3 px from it (down = +1 or -1)."""
    for x in range(1,W-1,3):
        if x in lost: g.px(x,y0,'7'); continue
        g.px(x,y0,'7');g.px(x+1,y0,'8')                        # the knot, pulled out of the selvage
        n=1 if x in short else 3
        for j in range(1,n+1):
            dx=(j//2 if x in splay else 0)
            g.px(x-dx,y0+down*j,'8' if j<3 else '7'); g.px(x+1+dx,y0+down*j,'7')
def shadowrow(g,y,x0,x1,c='-'):
    for x in range(x0,x1): g.under(x,y,c)

# ---- take A: the royal runner. Diamond-chain border, a chain of lozenges down the field, the crown medallion at the throne.
def take_a():
    g,kind=base('diamond','s')
    # crown medallion near the throne: a big gold-lined lozenge, dark heart, the crown in it
    lozenge(g,kind,13,15,8,'2','n')
    lozenge(g,kind,13,15,6,'2','m')
    crown(g,kind,9,13)
    # corner spandrels of the field, then the chain of lozenges toward the door
    for x0,y0,sx,sy in((6,6,1,1),(19,6,-1,1),(6,84,1,-1),(19,84,-1,-1)):
        for j in range(3):
            for i in range(3-j): g.px(x0+sx*i,y0+sy*j,'n' if i+j<2 else 'm')
    for cy in range(31,82,10): lozenge(g,kind,13,cy,3,'4','n','o')
    for cy in range(36,80,10): g.px(12,cy,'m');g.px(13,cy,'m')   # little knots linking them
    wear(g,kind,walkline(24,88,4.0,0.9,1.0,0.4))
    # in front of the throne the pile is flattened where the King's court stood
    wear(g,kind,lambda x,y:1 if 6<=y<=8 and 8<=x<=17 and h(x,y,4)>0.3 else 0)
    hole(g,11,62,['.+|+.','+#|#+','+##:+','.+#+.','..+..'])
    hole(g,18,79,['.+.','+#+','+#+','.+.'])
    hole(g,3,44,['++','#+','#+','++'])                           # a moth hole through the border
    stain(g,16,40,['.oo.','oxxo','oxxxo','.oxo.'])
    stain(g,6,70,['.o.','oxo','.o.'])
    fray_sides(g,1)
    tassels(g,H,1,lost=(10,),short=(19,),splay=(4,))
    shadowrow(g,H+4,1,W-1)
    o=g.out(); o['ox']+=3; o['oy']+=1; return o
# ---- take B: the old banquet runner. Zigzag border, the field in woven bands, very worn down the middle, tassels both ends.
def take_b():
    g,kind=base('zigzag','n')
    def bandrow(y,k):
        for x in range(6,20):
            c=['m',('n' if (x+k)%4<2 else '2'),'m'][k]
            g.px(x,y,c); kind[(x,y)]='gold' if c!='2' else 'dark'
    for y0 in(9,27,45,63,79):
        for k in range(3): bandrow(y0+1+k,k)
    for y0 in(18,36,54,71): # a small rosette in each plain stretch, two side by side
        for cx in(9,16):
            for dx,dy,c in((0,0,'o'),(-1,0,'n'),(1,0,'n'),(0,-1,'n'),(0,1,'n')): g.px(cx+dx,y0+dy,c)
    wear(g,kind,walkline(4,86,5.2,0.5,2.3,0.5))
    hole(g,12,48,['..+..','.+#+.','+#|#+','+#|#+','+##:+','.+#+.','..+..'])
    hole(g,9,74,['.++.','+##+','+#:+','.++.'])
    hole(g,21,22,['+.','#+','#+','++'])
    stain(g,4,31,['.oo..','oxxo.','oxxxo','.oxxo','..oo.'])  # wine, by the feast tables
    stain(g,18,58,['.o.','oxo','oxo','.o.'])
    fray_sides(g,2,8)
    tassels(g,H,1,lost=(7,16),short=(1,22),splay=(13,))
    tassels(g,-1,-1,lost=(19,),short=(4,))
    shadowrow(g,H+4,1,W-1)
    o=g.out(); o['ox']+=3; o['oy']+=1; return o
# ---- take C: torn and dragged. Cord border, a long woven band down the field, a long tear, a rumple, the door corner flipped over.
def take_c():
    g,kind=base('cord','n')
    for y in range(6,85): # the long band: dark ground, gold lines either side, lozenges strung down it
        for x in(10,15): g.px(x,y,'m' if h(x,y,7)>0.2 else '2')
        for x in range(11,15): g.px(x,y,'2')
    for cy in range(10,84,6):
        for dy,w in((-2,0),(-1,1),(0,1),(1,1),(2,0)):
            for x in range(12-w,14+w): g.px(x,cy+dy,'o' if abs(dy)<2 and w and x in(12,13) and dy==0 else 'n')
    wear(g,kind,walkline(14,84,3.6,1.0,3.7,0.35))
    # the rumple: the carpet kicked up into a ridge across its width
    for x in range(W):
        y=36+(1 if 6<x<18 else 0)
        if (x,y) in g.g:
            g.px(x,y-1,'5' if g.g[(x,y-1)] in '3R4' else '8' if g.g[(x,y-1)] in '67' else 'p' if g.g[(x,y-1)] in 'no' else g.g[(x,y-1)])
            g.px(x,y+1,'1' if g.g[(x,y+1)] in '3R42' else 'W')
            g.px(x,y+2,'2' if g.g.get((x,y+2),'1') in '3R4' else g.g.get((x,y+2),'1'))
    # the long tear: a slit running down and across, a lifted lip on its left, threads across the gap
    pts=[(19,42),(19,44),(18,46),(18,48),(18,50),(17,52),(17,54),(17,56),(16,58),(16,60),(16,62)]
    for i in range(len(pts)-1):
        (x1,y1),(x2,y2)=pts[i],pts[i+1]
        for y in range(y1,y2):
            x=x1; wid=2 if 3<=i<=7 else 1
            for k in range(wid): g.g.pop((x+k,y),None)
            g.px(x-1,y,'5' if g.g.get((x-1,y),'3') in '3R42' else '8')
            g.px(x+wid,y,'1')
            if y%5==0: g.px(x,y,'8')
    # the door corner flipped over: its underside shows, the floor where it lay, a shadow under the flap
    F=11
    flap={}
    for y in range(H-F,H):
        for x in range(F):
            if x+(H-1-y)<F and (x,y) in g.g:
                flap[(x,y)]=g.g.pop((x,y))
    UND={'1':'w','2':'w','W':'w','3':'u','R':'u','4':'u','5':'u','6':'u','7':'v','8':'v','n':'v','o':'v','m':'u','p':'v','9':'w','0':'w'}
    for (x,y),c in flap.items():
        a=H-1-y; nx,ny=F-1-a,H-1-(F-1-x)    # mirror across the crease
        g.px(nx,ny,UND.get(c,'u'))
    for i in range(F):
        g.px(i,H-F+i,'8' if i%3 else '7')     # the crease catches the light
    # shadow off the flap's outer edges onto the floor and rug
    for i in range(F): g.under(F+0-1+1,H-F+i+1,'~')
    for i in range(F): g.under(i,H,'-')
    tassels(g,H,1,lost=(16,),short=(13,22))
    for x in range(0,F): g.g.pop((x,H+1),None);g.g.pop((x,H+2),None);g.g.pop((x,H+3),None);g.g.pop((x,H),None) if g.g.get((x,H)) in('7','8') else None
    for j in range(3): g.px(F+j,H-F+1-j,'7' if j else '8')      # the flipped corner's tassel, pointing back up the rug
    hole(g,7,22,['.+.','+#+','+#+','.+.'])
    stain(g,17,72,['.oo.','oxxo','.oxo'])
    fray_sides(g,3,7)
    shadowrow(g,H+4,F,W-1)
    o=g.out(); o['ox']+=3; o['oy']+=1; return o

# ---- RUG2 round 2 (owner, Dec 23: take A, "give me like 2 or 3 drafts"): the royal runner, three states of wear.
def tear(g,pts,wide=()):
    """A slit through the rug: the floor shows, a lifted lip catches the light on its left, threads cross the gap."""
    for i in range(len(pts)-1):
        (x1,y1),(x2,y2)=pts[i],pts[i+1]
        for y in range(y1,y2):
            wid=2 if i in wide else 1
            for k in range(wid): g.g.pop((x1+k,y),None)
            g.px(x1,y,'~')
            g.px(x1-1,y,'8' if g.g.get((x1-1,y),'3') in '67W' else '5')
            g.px(x1+wid,y,'7' if y%3 else '8')
            if y%4==1 and wid==2: g.px(x1+1,y,'8')
def flip_corner(g,F=11):
    """The door corner flipped over: its underside shows, the floor where it lay, a shadow off the flap."""
    flap={}
    for y in range(H-F,H+4):
        for x in range(F):
            if x+(H-1-y)<F and (x,y) in g.g: flap[(x,y)]=g.g.pop((x,y))
    UND={'1':'w','2':'w','W':'w','3':'u','R':'u','4':'u','5':'u','6':'u','7':'v','8':'v','n':'v','o':'v','m':'u','p':'v','9':'w','0':'w','s':'w','r':'w'}
    for (x,y),c in flap.items():
        if y>=H or c in '~-': continue
        a=H-1-y; g.px(F-1-a,H-1-(F-1-x),UND.get(c,'u'))
    for i in range(F): g.px(i,H-F+i,'8' if i%3 else '7')       # the crease catches the light
    for i in range(F): g.under(F,H-F+i+1,'~'); g.under(i,H,'-')
    for j in range(3): g.px(F+j,H-F+1-j,'7' if j else '8')       # a tassel on the flap, pointing back up the rug
def rumple(g,y):
    """A ridge kicked up across the width: a lit crest, a dark trough under it."""
    for x in range(W):
        yy=y+(1 if 6<x<18 else 0)
        if (x,yy) not in g.g: continue
        c=g.g.get((x,yy-1),'3'); g.px(x,yy-1,'5' if c in '3R4' else '8' if c in '67' else 'p' if c in 'no' else c)
        c=g.g.get((x,yy),'3'); g.px(x,yy,'4' if c in '3R2' else c)
        g.px(x,yy+1,'1' if g.g.get((x,yy+1),'3') in '3R42s' else 'W')
        c=g.g.get((x,yy+2),'3'); g.px(x,yy+2,'2' if c in '3R4' else 'W' if c in '67' else c)
        c=g.g.get((x,yy-2),'3'); g.px(x,yy-2,'4' if c in '3R' else c)
        g.under(x,yy+2,'-')
def skew(g,y0,d):
    """Dragged askew: everything below y0 slides right, up to d px at the door end."""
    n={}
    for (x,y),c in g.g.items(): n[(x+(round((y-y0)*d/(H+4-y0)) if y>y0 else 0),y)]=c
    g.g=n
def royal(stage):
    g,kind=base('diamond','s')
    lozenge(g,kind,13,15,8,'2','n'); lozenge(g,kind,13,15,6,'2','m'); crown(g,kind,9,13)
    for x0,y0,sx,sy in((6,6,1,1),(19,6,-1,1),(6,84,1,-1),(19,84,-1,-1)):
        for j in range(3):
            for i in range(3-j): g.px(x0+sx*i,y0+sy*j,'n' if i+j<2 else 'm')
    for cy in range(31,82,10): lozenge(g,kind,13,cy,3,'4','n','o')
    for cy in range(36,80,10): g.px(12,cy,'m');g.px(13,cy,'m')
    wear(g,kind,walkline(24,88,4.8,0.9,1.0,0.5))
    wear(g,kind,lambda x,y:1 if 6<=y<=8 and 8<=x<=17 and h(x,y,4)>0.3 else 0)
    # two big holes and one tear, each with the floor plainly through it and pale frayed threads round it
    hole(g,7,54,['..++8++..','.+~~~~~+.','+~##|##~+','+##|###:+','+######++','.+#|##+..','..++8+...'])
    hole(g,15,76,['.+8++.','+~~~~+','+#|##+','+###:+','.++8+.'])
    hole(g,0,40,['~+.','#~+','##+','#~+','~+.'])                  # a bite out of the left edge
    tear(g,[(18,20),(18,23),(17,26),(17,29),(16,32)],wide=(1,2))
    stain(g,16,42,['.oo.','oxxo','oxxxo','.oxo.'])
    fray_sides(g,1)
    tassels(g,H,1,lost=(10,),short=(19,),splay=(4,))
    shadowrow(g,H+4,1,W-1)
    if stage>='b':
        for x in range(0,11):
            for y in range(H,H+5): g.g.pop((x,y),None)
        flip_corner(g)
    if stage>='c': rumple(g,47); skew(g,48,3)
    o=g.out(); o['ox']+=3; o['oy']+=1; return o
TAKES=dict(a=royal('a'),b=royal('b'),c=royal('c'))  # round 1's takes A/B/C stay above as take_a/b/c

OUT='/tmp/rug2'
BOX=(298,6,108,212); CLOSE=(336,108,38,104); HERO=(440,150)
async def film():
    from playwright.async_api import async_playwright
    from PIL import Image
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path=os.environ.get('CHROME') or '/usr/bin/google-chrome')
        for name in('today','a','b','c'):
            pg=await b.new_page(viewport={'width':2400,'height':1300},device_scale_factor=1); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
            await pg.goto('file://'+ROOT+'/index.html?debug&film&area=crypt'+('' if name=='today' else '&rug2='+name)); await pg.wait_for_timeout(1500)
            try: await pg.click('text=Play',timeout=1500)
            except Exception: pass
            await pg.wait_for_timeout(1200)
            await pg.evaluate('([x,y])=>{const P=__game.player;P.x=x;P.y=y;P.tx=null;__game.mobs.length=0;document.querySelectorAll("body *").forEach(e=>e.style.visibility="hidden");document.getElementById("c").style.visibility="visible"}',list(HERO))
            await pg.wait_for_timeout(1800)
            q=await pg.evaluate('()=>{const c=document.getElementById("c"),r=c.getBoundingClientRect();return {camX,camY,S,l:r.left,t:r.top,cw:c.width,rw:r.width}}')
            k=q['rw']/q['cw']*q['S']; tmp=OUT+'/full.png'; await pg.screenshot(path=tmp); im=Image.open(tmp).convert('RGB')
            for box,z,suf in((BOX,4,''),(CLOSE,6,'_close')):
                out=Image.new('RGB',box[2:]); lost=0
                for y in range(box[3]):
                    for x in range(box[2]):
                        a,c=int(q['l']+(box[0]-q['camX']+x+.5)*k),int(q['t']+(box[1]-q['camY']+y+.5)*k)
                        if 0<=a<im.width and 0<=c<im.height: out.putpixel((x,y),im.getpixel((a,c)))
                        else: lost+=1
                out.resize((box[2]*z,box[3]*z),0).save(OUT+'/%s%s.png'%(name,suf))
            print(name,'zoom',round(k,2),'off-screen',lost,errs)
            await pg.close()
        await b.close()

if __name__=='__main__':
    with open(os.path.join(ROOT,'js/data/cryptrug.js'),'w') as f:
        f.write("// RUG2 (Art 2 DRAFT, Dec 23, round 2): the Skeleton King\'s worn royal runner, three drafts (a holes, b + flipped corner, c + dragged askew) as pixel pictures (written by tools/cryptrug/draw.py).\n// Drawn in the crypt only with ?rug2=a|b|c (js/area.js, carpet); without it the old rug.\n'use strict';\nconst CRYPTRUG={\"pal\":%s,\n\"takes\":{\n%s\n}};\n"%(json.dumps(PAL,separators=(',',':')),',\n'.join(json.dumps(k)+':'+json.dumps(v,separators=(',',':')) for k,v in TAKES.items())))
    from PIL import Image
    im=Image.new('RGB',(3*34+4,104),(44,40,52)); X=4
    for k,p in TAKES.items():
        for y,r in enumerate(p['rows']):
            for x,c in enumerate(r):
                if c in '.~-': continue
                im.putpixel((X+x-3+p['ox'],4+p['oy']-1+y+2),tuple(int(PAL[c][i:i+2],16) for i in(1,3,5)))
        print(k,len(p['rows'][0]),'x',len(p['rows']),'at',p['ox'],p['oy']); X+=34
    os.makedirs(os.path.join(ROOT,'out'),exist_ok=True); im.resize((im.width*6,im.height*6),0).save(os.path.join(ROOT,'out/cryptrug-sheet.png'))
    if '--film' in sys.argv: os.makedirs(OUT,exist_ok=True); asyncio.run(film())
