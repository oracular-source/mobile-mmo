"""The Skeleton King's set (Art 2, live Dec 23): throne, wall banner, two pillars + a broken one, and a guard's weapon rack, as pixel
pictures at true size. The game draws them in the crypt (pillars: pillar_a only).
  python3 tools/cryptthrone/draw.py          -> js/data/cryptthrone.js and out/cryptthrone-sheet.png (8x)
  python3 tools/cryptthrone/draw.py --film   -> /tmp/throne/{today,new}.png (throne room) and {today2,new2}.png (antechamber), 4x, true light

RECIPE (goes with tools/cryptprops/draw.py). Light from the top left, three shades + a highlight, shadows lean purple, each edge a
dark shade of the thing's own colour. The King's rooms are worn but kept: a chip or a crack each, no rubble, no moss.
 Throne: black-blue stone, tall back between two square posts, a gable on top; a crown carved in relief in the back panel is the one
  crest. Tarnished gold only as thin lines (panel frame, post caps, arm knobs). Purple cushion, worn pale in the middle, left empty.
  Two dais steps, each a lit top face and a dark front: that is what lifts it. Seat and dais sit on the old hitbox.
 Banner: iron rod on two brackets, purple cloth in heavy folds (light, mid, dark, repeated unevenly), a gold crown, a gold line above
  a hem frayed into uneven strips.
 Pillars: square plinth, torus, shaft, collar, wide capital; each block shows a lit top face, so it has thickness.
  A = fluted shaft with a crack, B = squared shaft in three drums with a chipped capital, C = broken off, its paler top face showing.
 Weapon rack: a low two-rail wooden stand; two swords standing point up with their crossguards on the top rail, one taller spear,
  a round shield leaning in front. Pale blades against the dark are what read; everything else stays brown and low."""
import asyncio, json, os, sys
ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0,os.path.join(ROOT,'tools/cryptprops'))
from draw import G
PAL={ # the King's stone, black-blue
 'a':'#0f0e18','b':'#1b1b2a','c':'#282a3d','d':'#383b51','e':'#4d5168','f':'#676b80',
 # crypt stone (pillars)
 'g':'#1c1824','h':'#322d3b','i':'#48434f','j':'#5e5965','k':'#77717c','l':'#918b92',
 # tarnished gold, purple cloth
 'm':'#4a3820','n':'#7a5e30','o':'#a88644','p':'#cdb070','q':'#1d1330','r':'#2e1f4c','s':'#432e69','t':'#5b4186','u':'#775ca0',
 # iron, blades, wood, shield leather
 'A':'#15131c','B':'#2a2732','C':'#454250','D':'#6b6872','E':'#98969e','F':'#c4c4c8','v':'#1d1419','w':'#3a2a27','x':'#543c2e','y':'#725440','z':'#8f6e52',
 '~':'rgba(8,5,16,0.5)','-':'rgba(8,5,16,0.28)'}
def rect(g,x,y,w,h,c):
    for j in range(h):
        for i in range(w): g.px(x+i,y+j,c)
def slab(g,x,y,w,top,front,t,f,hi,dk): # a stone block: its top face (t, lit back-left edge hi), its front (f, dark right end dk)
    rect(g,x,y,w,top,t); rect(g,x,y+top,w,front,f)
    for i in range(w-1): g.px(x+i,y+top-1,hi if i<w*.6 else t)
    for j in range(front): g.px(x+w-1,y+top+j,dk)
    g.px(x,y+top,t)
CROWN=['n..o..n','o..p..n','oo.p.on','oopoonn','opoooon','nnnnnnm']
def throne():
    g=G(); C=24
    # dais: two steps
    slab(g,1,24,46,3,4,'c','b','e','a'); slab(g,7,19,34,2,3,'d','c','f','a')
    for x in(12,25,37): g.px(x,28,'a');g.px(x,29,'a')          # joints
    for x,y in((4,27),(5,27),(4,28),(31,21),(32,21)): g.px(x,y,'b')   # chips on the edges
    g.px(3,27,'d')
    # the back: a slab between two posts, a gable over it
    rect(g,14,-15,20,34,'c')
    for k in range(7): rect(g,14+k+(k>3),-16-k,20-2*(k+(k>3)),1,'d' if k<5 else 'e')
    for k in range(7): g.px(14+k+(k>3),-16-k,'f'); g.px(33-k-(k>3),-16-k,'b')
    g.row(22,-23,'eff e'[0:3]); g.row(22,-24,'ef')
    for x,l,m,d in((11,'e','d','b'),(33,'d','c','a')):          # posts
        for y in range(-18,14): g.row(x,y,l+m+m+d)
        g.row(x-1,-19,'nooonm');g.row(x-1,-20,'opponm');g.row(x,-21,'fed'+'c');g.row(x+1,-22,'fd');g.row(x-1,-18,'aaaaaa')
        for y in(-6,5): g.row(x,y,'bbba');g.row(x,y+1,'f'+l+m+d)
    # the panel: sunk, framed in a thin gold line, the crown carved in it
    rect(g,16,-14,16,22,'b'); rect(g,16,-14,16,1,'a')
    for y in range(-14,8): g.px(15,y,'b')
    for x in range(17,31): g.px(x,-12,'n' if x<26 else 'm')
    for y in range(-12,7): g.px(17,y,'n' if y not in(-3,-2) else 'b'); g.px(30,y,'m' if y not in(1,2,3) else 'b')   # gilding rubbed off in places
    for j,row in enumerate(['f..f..e','ff.f.fe','fefefed','feeeedd','dcdcdcc','fffeeed']):
        for i,c in enumerate(row):
            if c!='.': g.px(20+i+(1 if False else 0),-9+j,c); g.px(21+i,-8+j,'a') if (20+i+1,-9+j+1) and (i==6 or j==5) else None
    for x,y in((25,-1),(24,0),(24,1),(25,2),(25,3)): g.px(x,y,'a')     # one crack, low in the panel
    g.px(23,0,'c');g.px(24,2,'c')
    # seat: deep stone block, cushion on it
    rect(g,15,13,18,6,'c'); rect(g,15,13,18,1,'a')
    for x in(18,22,26,30): rect(g,x,14,1,4,'a'); rect(g,x+1,14,1,4,'d')
    rect(g,16,6,16,7,'s')
    for x in range(17,31): g.px(x,6,'t');g.px(x,7,'t' if 18<x<28 else 's')
    for x in range(20,27): g.px(x,8,'u' if x%3 else 't')
    g.row(16,11,'rssssssssssssrrr');g.row(16,12,'qrrrrrrrrrrrrrqq'); g.px(15,11,'o');g.px(32,11,'n');g.px(15,12,'n');g.px(32,12,'m')
    rect(g,16,5,16,1,'a')
    # arms: top face, front post with a gold knob, solid down to the step
    for x,l,m,d in((10,'f','e','c'),(33,'e','d','b')):
        for y in range(3,12): g.row(x,y,l+m+m+m+d)
        for y in range(12,20): g.row(x,y,m+('c' if x==10 else 'b')*3+'a')
        g.row(x,11,'f'+'eee'+m); g.row(x+1,13,'opn');g.row(x+1,14,'onm');g.row(x+1,15,'nmm')
    g.px(33,3,'b');g.px(34,3,'b');g.px(33,4,'c')                  # a knocked corner on the right arm
    g.edge('a')
    for i in range(48): g.under(i,32,'~' if 0<i<47 else '-'); g.under(i+1,33,'-' if 1<i<47 else ' ')
    return g.out()
def banner():
    g=G()
    fold=['s','t','u','t','s','r','s','t','s','r','q','r','s','r']   # 14 px of cloth, x 1..14
    end=[3,2,2,3,4,3,2,1,2,3,4,3,2,2]                                 # how far each strip hangs past the hem line
    for i,c in enumerate(fold):
        for y in range(-7,8+end[i]):
            v=c
            if y==-7: v='q'
            elif y<-4 and c in 'tu': v='s'
            if y>7 and c!='q': v={'u':'t','t':'s','s':'r','r':'q'}[c]
            g.px(1+i,y,v)
        if i not in(7,): g.px(1+i,8,'m' if c in 'qr' else 'n' if c!='u' else 'o')
    for i in(2,3,9): g.px(1+i,8+end[i]-1,'q')
    for j,row in enumerate(['o...p...n','o..opn..n','po.opo.on','popopoonn','ooooooonm','.........','noooonnnm']):
        for i,c in enumerate(row):
            if c!='.': g.px(3+i+0,-2+j,c)
    g.edge('q')
    g.row(-1,-9,'EDDDDDDDDCDDDDCCCB'); g.row(-1,-8,'BBBBBBBBBBBBBBBBBA')
    for x in(-2,16): g.row(x,-10,'DC');g.row(x,-9,'EB');g.row(x,-8,'BA')
    for x in(3,8,13): g.px(x,-10,'C');g.px(x,-7,'n')
    for y in range(-6,10): g.under(16,y,'-')
    o=g.out(); o['oy']+=6   # the wall's lit face is only the tile's lower part: hang it there, not in the dark above
    return o
def base(g):
    slab(g,2,10,12,2,4,'k','i','l','g'); slab(g,3,8,10,1,2,'k','j','l','h')
    rect(g,2,15,12,1,'h'); g.px(13,15,'g')
def foot(g):
    g.edge('g')
    for y,s in((9,'~-'),(11,'~~-'),(13,'~~-'),(15,'~~-')): g.under(15,y,s);g.under(15,y+1,s)
    g.under(4,17,'-~~~~~~~~~--')
def capital(g,t):
    slab(g,2,t,12,3,2,'k','j','l','g'); rect(g,3,t+5,10,1,'h'); rect(g,3,t+6,10,2,'j'); rect(g,11,t+6,2,2,'h'); g.px(3,t+6,'k')
    rect(g,4,t+8,8,1,'g')
def pillar_a(): # fluted
    g=G(); base(g)
    for y in range(-15,9): g.row(4,y,'klhkjhig')
    for y in(-15,): g.row(4,y,'hhghhggg')
    for x,y in((8,-6),(8,-5),(7,-4),(7,-3),(6,-2),(7,-1),(7,0)): g.px(x,y,'g')
    g.px(6,-3,'l');g.px(4,2,'h');g.px(4,3,'j')
    capital(g,-24); foot(g); return g.out()
def pillar_b(): # squared, three drums
    g=G(); base(g)
    for y in range(-15,9): g.row(4,y,'lkjjjiih')
    for y in(-15,-7,1): g.row(4,y,'hhhhhggg'); g.row(4,y+1,'llkkkjji')
    for x,y,c in((6,-10,'i'),(8,-3,'i'),(9,-3,'i'),(6,5,'i'),(8,-12,'k')): g.px(x,y,c)
    for x,y,c in((11,3,'g'),(11,4,'g'),(10,4,'k'),(10,3,'j')): g.px(x,y,c)      # a nick on the lower edge
    capital(g,-24)
    for x,y in((13,-24),(13,-23),(12,-24),(13,-22)): g.g.pop((x,y),None)           # the capital's chipped corner, paler where it broke
    for x,y,c in((12,-23,'l'),(11,-24,'l'),(12,-22,'k'),(13,-21,'k')): g.px(x,y,c)
    foot(g); return g.out()
def pillar_c(): # broken off
    g=G(); base(g)
    top=[-3,-4,-6,-5,-3,-2,0,-1]
    for i,t in enumerate(top):
        for y in range(t,9): g.px(4+i,y,'klhkjhig'[i])
        for k in range(3): g.px(4+i,t+k,'l' if k==0 and i<5 else 'k' if i<6 else 'j')   # the pale broken face
    for x,y in((7,0),(7,1),(8,2),(8,3),(7,4)): g.px(x,y,'g')
    for x,y in((6,-3),(9,-1)): g.px(x,y,'i')
    foot(g)
    h=G(); h.row(-1,12,'lk');h.row(-1,13,'kji');h.row(0,14,'ih'); h.edge('g'); g.g.update({k:v for k,v in h.g.items() if k not in g.g or g.g[k] in '~-'})
    return g.out()
def sword(g,x,y,l): # point up; y = the crossguard, l = the blade
    for k in range(1,l+1): g.px(x,y-k,'F');g.px(x+1,y-k,'E' if k<l else 'A')
    g.px(x,y-l,'E')
    g.row(x-1,y,'opnm'); g.px(x,y+1,'y');g.px(x+1,y+1,'w');g.px(x,y+2,'x');g.px(x+1,y+2,'w');g.px(x,y+3,'y');g.px(x+1,y+3,'w');g.row(x,y+4,'on')
def rack():
    g=G()
    for x in(1,13): rect(g,x,3,2,12,'x');[g.px(x,y,'z') for y in range(3,15)];g.row(x-1,14,'yxxw');g.row(x-1,15,'wwww')   # posts and feet
    g.row(3,3,'zz');g.row(13,3,'zy')
    g.row(3,11,'yyyyyyyyyy');g.row(3,12,'wwwwwwwwww')                    # low rail
    g.row(3,5,'zzzzyzzzzy');g.row(3,6,'xxxxxxxxxx');g.row(3,7,'wwwwwwwwww')   # top rail
    g.edge('v')
    s=G(); sword(s,3,4,13); s.edge('A'); g.g.update(s.g)
    s=G(); sword(s,8,4,11); s.edge('A'); g.g.update(s.g)
    s=G()
    for y in range(-8,13): s.px(12,y,'z' if y%7 else 'x')
    s.row(11,-9,'DDC');s.row(11,-10,'EED');s.row(11,-11,'FEE');s.row(11,-12,'FEE');s.row(11,-13,'FED');s.px(12,-14,'F');s.px(12,-15,'E')
    s.edge('A'); g.g.update(s.g)
    s=G()                                                                      # the shield, leaning on the right foot
    for y in range(9):
        for x in range(9):
            r=((x-4)**2+(y-4)**2)**.5
            if r>4.5: continue
            c=('E' if x+y<6 else 'D' if x+y<10 else 'C') if r>3.3 else ('t' if x+y<6 else 's' if x+y<10 else 'r')
            s.px(7+x,6+y,c)
    s.row(10,9,'FE');s.row(10,10,'ED');s.px(9,8,'u')
    s.edge('A'); g.g.update(s.g)
    g.under(0,16,'-~~~~~~~~~~~~~~~-'); g.under(2,15,'~~~~~~~~~~~~'); g.under(3,14,'----------')
    return g.out()
PROPS=dict(throne=throne(),banner=banner(),pillar_a=pillar_a(),pillar_b=pillar_b(),pillar_c=pillar_c(),rack=rack())

SHOTS=[('',(182,8,340,200),(352,112)),('2',(252,190,200,156),(352,290))]
async def film():
    from playwright.async_api import async_playwright
    from PIL import Image
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path=os.environ.get('CHROME') or '/usr/bin/google-chrome')
        for name in('today','new'):
            pg=await b.new_page(viewport={'width':2400,'height':1300},device_scale_factor=1); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
            await pg.goto('file://'+ROOT+'/index.html?debug&film&area=crypt'+('&throneset=1' if name=='new' else '')); await pg.wait_for_timeout(1500)
            try: await pg.click('text=Play',timeout=1500)
            except Exception: pass
            await pg.wait_for_timeout(1200)
            for suf,box,hero in SHOTS:
                await pg.evaluate('([x,y])=>{const P=__game.player;P.x=x;P.y=y;P.tx=null;__game.mobs.length=0;document.querySelectorAll("body *").forEach(e=>e.style.visibility="hidden");document.getElementById("c").style.visibility="visible"}',list(hero))
                await pg.wait_for_timeout(1800)
                q=await pg.evaluate('()=>{const c=document.getElementById("c"),r=c.getBoundingClientRect();return {camX,camY,S,l:r.left,t:r.top,cw:c.width,rw:r.width}}')
                k=q['rw']/q['cw']*q['S']; tmp='/tmp/throne/full.png'; await pg.screenshot(path=tmp); im=Image.open(tmp).convert('RGB'); out=Image.new('RGB',box[2:]); lost=0
                for y in range(box[3]):
                    for x in range(box[2]):
                        a,c=int(q['l']+(box[0]-q['camX']+x+.5)*k),int(q['t']+(box[1]-q['camY']+y+.5)*k)
                        if 0<=a<im.width and 0<=c<im.height: out.putpixel((x,y),im.getpixel((a,c)))
                        else: lost+=1
                out.resize((box[2]*4,box[3]*4),0).save('/tmp/throne/%s%s.png'%(name,suf)); print(name+suf,'zoom',round(k,2),'off-screen',lost,errs)
            await pg.close()
        await b.close()

if __name__=='__main__':
    with open(os.path.join(ROOT,'js/data/cryptthrone.js'),'w') as f:
        f.write("// The Skeleton King's set (Art 2, live Dec 23): throne, banner, pillars, weapon rack as pixel pictures (written by tools/cryptthrone/draw.py).\n// Drawn in the crypt with ?throneset=1 (js/area.js ctPic).\n'use strict';\nconst CRYPTTHRONE={\"pal\":%s,\n\"props\":{\n%s\n}};\n"%(json.dumps(PAL,separators=(',',':')),',\n'.join(json.dumps(k)+':'+json.dumps(v,separators=(',',':')) for k,v in PROPS.items())))
    from PIL import Image
    im=Image.new('RGB',(200,70),(44,40,52)); X=4
    for k,p in PROPS.items():
        for y,r in enumerate(p['rows']):
            for x,c in enumerate(r):
                if c in '.~-': continue
                im.putpixel((X+x,34+p['oy']+y),tuple(int(PAL[c][i:i+2],16) for i in(1,3,5)))
        print(k,len(p['rows'][0]),'x',len(p['rows']),'at',p['ox'],p['oy']); X+=len(p['rows'][0])+5
    os.makedirs(os.path.join(ROOT,'out'),exist_ok=True); im.resize((1600,560),0).save(os.path.join(ROOT,'out/cryptthrone-sheet.png'))
    if '--film' in sys.argv: os.makedirs('/tmp/throne',exist_ok=True); asyncio.run(film())
