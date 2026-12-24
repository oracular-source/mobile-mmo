"""OLD3 (Art 1 draft, Dec 24): the crypt's and the rat tunnel's last code-drawn props, as pixel pictures at true size.
Run from the repo root: python3 tools/old3/crypt.py -> writes js/data/o3_crypt.js. In the game only with ?old3=1.
(x, y) = pixels from the object's tile corner (tile = 16 px). Light from the top left; every edge a dark shade of its own material.

RECIPE. Low crypt wall: the owner's Dec 18 call stays (plain dressed stone, no skull rows, a few empty niches). A run of three
 tiles is drawn as ONE 48 px wall and then cut in three, so the stones run across the tile edges: a cap of long stones seen from
 above, its lip and the shadow under it, three courses of uneven blocks. Each block: lit top and left, dark joint below and right.
 Bones: a two-lobed knuckle at each end, a dark line under. Gold: a bright spot on the top left of each curve, brown below.
 The nest: a dark hump with few, big things on it; an ox skull (horns!) as its crown, ribs and a cart wheel give the outline.
 Glow caps: the live glow (glowCap, js/world.js) sits on the spots of glowCapSpots(o), so each tile gets its own picture."""
import json, math, os, random, sys
ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SET={};USE={}
class G:
    def __init__(s): s.g={}
    def px(s,x,y,c): s.g[(x,y)]=c
    def get(s,x,y): return s.g.get((x,y),'.')
    def pic(s,x,y,rows,m=None):
        for j,r in enumerate(rows):
            for i,c in enumerate(r):
                if c not in ' .': s.g[(x+i,y+j)]=(m or {}).get(c,c)
    def edged(s,x,y,rows,e,m=None):
        """Stamp it and darken whatever it lies on right round it, so it parts from the things behind."""
        on={(x+i,y+j) for j,r in enumerate(rows) for i,c in enumerate(r) if c not in ' .'}
        for a,b in on:
            for da,db in((1,0),(-1,0),(0,1),(0,-1)):
                if (a+da,b+db) not in on and (a+da,b+db) in s.g: s.g[(a+da,b+db)]=e
        s.pic(x,y,rows,m)
def save(name,g,pal,sh=(),floor=None):
    xs=[x for x,_ in g.g];ys=[y for _,y in g.g];x0,y0=min(xs),min(ys)
    rows=[''.join(g.get(x,y) for x in range(x0,max(xs)+1)) for y in range(y0,max(ys)+1)]
    f=[]
    if floor:
        fy={}
        for (x,y),c in floor.g.items(): fy.setdefault(y,{})[x]=c
        for y in sorted(fy): a,b=min(fy[y]),max(fy[y]); f.append([a,y,''.join(fy[y].get(x,'.') for x in range(a,b+1))])
    used=set(''.join(rows))|set(''.join(r[2] for r in f))
    assert not used-set(pal)-{'.'},(name,used-set(pal))
    d=dict(pal={k:v for k,v in pal.items() if k in used},rows=rows,ox=x0,oy=y0,sh=[list(s) for s in sh])
    if f: d['floor']=f
    SET['o3_'+name]=d
def by_place(key,at):
    """The game picks list[(x*7+y*3) % length] by the object's tile: the shortest list that gives every tile the picture it was drawn for."""
    for L in range(1,200):
        t=[None]*L
        if all(t[(x*7+y*3)%L] in(None,n) and not t.__setitem__((x*7+y*3)%L,n) for (x,y),n in at.items()):
            USE[key]=['o3_'+(v or next(iter(at.values()))) for v in t];return
    raise SystemExit('no list fits '+key)

# ---------------------------------------------------------------- the low crypt wall (a run = 48 px, cut into three tiles)
WALL={'0':'#110e18','1':'#1b1724','2':'#2d2938','3':'#3d3848','4':'#504959','5':'#665e6b','6':'#7e757e','7':'#988e92',
 'n':'#0b0a11','G':'#26331f','g':'#3a4d30','w':'#546a42','W':'#c9bd9c','v':'#8f836d','k':'#1c1519','R':'#5f3a40','r':'#43282f'}
FACE=(1,14)                                                      # the courses: Y+1 .. Y+13
def wall(seed,niche=None,slump=False,moss=(),wax=None):
    r=random.Random(seed);g=G()
    # the cap: long stones, lit back edge, a worn top, then its front lip and the shadow it throws on the face
    x=0;cap=[]
    while x<48:
        n=r.randint(9,14);n=48-x if 48-x-n<7 else n;cap.append((x,n));x+=n
    for x0,n in cap:
        t=r.choice('445')
        for i in range(n):
            x=x0+i
            for y,c in((-5,'5'),(-4,t),(-3,t),(-2,'6' if t=='5' else '5'),(-1,'3')): g.px(x,y,c)
        g.px(x0,-4,'6' if t=='5' else '5')
        for y in(-4,-3,-2,-1): g.px(x0+n-1,y,'2' if y<-1 else '1')
        for _ in range(n//4): q=x0+r.randint(1,n-3);y=r.choice((-4,-3));g.px(q,y,'3' if t=='4' else '4');g.px(q+1,y,'4')
        a=x0+r.randint(1,n-5)                                     # a stretch of the lip rubbed bright, a chip out of another
        for i in range(r.randint(2,4)): g.px(a+i,-2,'7')
        if r.random()<.6: g.px(x0+n-3,-2,'3');g.px(x0+n-3,-1,'1')
    for x in range(48): g.px(x,0,'1')
    # the face
    for c,(y0,h) in enumerate(((1,4),(5,5),(10,4))):
        x=-r.randint(0,5)
        while x<48:
            n=r.randint(6,11);t=r.choice('2333' if c<2 else '2223')
            up=chr(ord(t)+1)
            for i in range(n):
                if not 0<=x+i<48: continue
                for j in range(h):
                    k='1' if j==h-1 or i==n-1 else up if j==0 or(i==0 and j<h-2) else t
                    g.px(x+i,y0+j,k)
            if r.random()<.4 and 1<=x+2<44: g.px(x+2+r.randint(0,2),y0+h-2,'1' if t=='2' else '2') # a pock
            if r.random()<.3 and 0<x+n-2<48: g.px(x+n-2,y0,'1')   # a broken corner
            x+=n
    if niche is not None:                                         # a little arched hole, deep and dark; its right cheek and sill catch the light
        g.pic(niche-1,1,['.344443.','34100043','410nnn03','40nnnn24','40nnnn24','40nnnn24','40nnnn24','30nnnn24','30nnnn23','56666654','.111111.'])
        if wax:                                                   # the mourner's: one stub burnt right down, its wax over the sill, a dry flower
            g.pic(niche+1,7,['k..','W..','WvR','vWr','.v.']);g.px(niche+2,12,'v')
    for y in range(0,14): g.g.pop((0,y),None);g.g.pop((47,y),None);g.px(1,y,'4' if y>1 and g.get(1,y)!='1' else '1');g.px(46,y,'1') # the cap stands a pixel proud of the face
    g.g.pop((0,-5));g.g.pop((47,-5));g.px(47,-4,'2');g.px(47,-3,'2')
    for x in range(1,47): g.px(x,14,'0')
    if slump:                                                     # the middle cap stone has slid forward and broken; a crack runs down from it
        for x in range(19,30):
            for y in range(-5,1): g.px(x,y,'n' if y in(-3,-2,-1) and 20<=x<=28 else '1')
        for x in range(20,29): g.px(x,-4,'2');g.px(x,0,'1')
        g.pic(18,-2,['.55566.......','.4544566.....','.34444456655.','.123334445564','...1123344442','......112331.'])
        for x,y in((24,4),(24,5),(23,6),(23,7),(24,8),(25,9),(25,10),(24,11),(24,12),(25,13),(22,7),(26,10),(27,11)): g.px(x,y,'0')
        for x,y in((25,5),(24,7),(26,9),(25,12)): g.px(x,y,'4')
    for mx,my,up in moss:                                         # moss: at the foot, or hanging from the cap
        for x in range(mx,mx+my):
            if not 1<=x<=46: continue
            h=1+int(2.6*math.sin((x-mx+.5)/my*math.pi)*r.uniform(.5,1))
            for j in range(h):
                y=(-2+j) if up else (14-j)
                g.px(x,y,'G' if (j==h-1)==bool(up) else 'g' if r.random()<.75 else 'w')
    return g
def walls():
    runs={(2,24):dict(seed=5,niche=21,moss=((3,7,0),(39,5,0))),(7,24):dict(seed=12,moss=((30,9,0),(8,6,1))),
     (2,28):dict(seed=24,slump=True,moss=((36,8,0),)),(7,28):dict(seed=31,niche=33,moss=((2,6,0),)),
     (2,32):dict(seed=47,moss=((14,9,0),(38,5,1))),(7,32):dict(seed=53,niche=11,wax=1,moss=((34,10,0),))}
    at={};slumped=None
    for (x,y),k in runs.items():
        g=wall(**k)
        for t in range(3):
            p=G();p.g={(a-16*t,b):c for (a,b),c in g.g.items() if 16*t<=a<16*t+16};n='bw_%d_%d'%(x+t,y);f=None
            if k.get('slump') and t==1:                           # what came off it lies at the foot
                f=G();f.pic(1,16,['.566..','45554.','344431','.1111.']);f.pic(9,15,['.56.','4443','.11.']);f.pic(13,19,['54','11']);f.px(7,20,'3')
            save(n,p,WALL,[[0,15,16,2],[0,17,16,1]],f);at[(x+t,y)]=n
    by_place('crypt/bone_wall',at)
walls()

# ---------------------------------------------------------------- the mourner's shrine: three candles burning (wicks under the live flames)
SHR={**WALL,'W':'#e9ddbd','V':'#c8b78f','v':'#94836a','u':'#64564f','k':'#2a1a18','R':'#8a4a4c','r':'#5c2f3a','T':'#7d6a3e','t':'#4c4130','D':'#dcbc62','C':'#9a7430','B':'#54402a'}
def shrine():
    g=G()
    g.pic(1,3,[
     '.566777766665.',
     '56677666666654',
     '56666666655554',
     '45555555444443',
     '.133333322221.',
     '..5444444332..',
     '..5443444332..',
     '..5431114332..',
     '..5444144332..',
     '..5444144332..',
     '.455544443332.',
     '.344333333221.'])
    g.pic(4,0,['k.','WV','WV','WV','WVv','Wv.'])                   # left: the tallest, its wax gone over the lip
    g.pic(3,5,['VWv','.Vv','.V.','.V.','.v.'])
    g.pic(8,1,['k.','WV','WV','Wv'],None);g.pic(7,5,['VWWv','.WV.','.Wv.','.v..']) # middle: the fattest pool
    g.pic(11,0,['k.','WV','WV','Wv','Wv','WVv','.V.','.v.'])
    g.pic(4,12,['.R....tT','RrRTTTt.','rRrt.t..'])                   # a bunch of dried flowers laid at the foot
    f=G();f.pic(1,16,['DC','B.']);f.pic(13,17,['D','B']);f.pic(6,16,['r..','..R']) # coins left with them, petals dropped
    save('shrine',g,SHR,[[2,14,13,2]],f)
    USE['mourner_shrine']=['o3_shrine']
shrine()

# ---------------------------------------------------------------- gold and sacking: the robbers' trail
LOOT={'a':'#2a1d18','b':'#4b3627','c':'#6c5036','d':'#8c6c48','e':'#ad8d62','x':'#160f10',
 'A':'#43301a','B':'#77562a','C':'#a88038','D':'#d6b45a','E':'#f4e3a4','W':'#d9cdad','v':'#8d806a','P':'#5b566a','p':'#393548','i':'#8b8698','h':'#b9b4bd','R':'#8a2a36','S':'#d8605c','r':'#4a1722'}
def sack():
    g=G()
    g.pic(-1,3,[
     '..cdddccb.......',
     '.deeeeddccb.....',
     'cdeeeddddccbb...',
     'cdeeddddcccbbabb',
     'cdddddcccbbbxxxb',
     'bcddddddddcaxxxa',
     'bcddccccccbaxxxa',
     'bccccddddccbaxba',
     '.bcccccccbbbbba.',
     '.abbbcccbbbbaa..',
     '..aaaaaaaaaaa...'])
    g.pic(10,4,['ee','.de','..e']);g.px(13,7,'d')                   # the drawstring, loose
    g.pic(12,9,['...DE..','.CDDCB.','EDCBCDA','DCBBCCA','.BCCBA.'])   # a plate half out of the mouth
    f=G()
    f.pic(19,5,['.....A','D....D','ECDDCC','C....B','B.....'])          # a goblet's worth of candlestick, rolled clear
    f.pic(20,13,['DE.','CDA','.A.']);f.pic(24,11,['ED','BA']);f.pic(15,15,['DD','AA']);f.pic(23,16,['CD','.A']) # coins
    save('loot_sack',g,LOOT,[[0,13,17,2],[19,9,6,1]],f)
    USE['loot_sack']=['o3_loot_sack']
def stick():
    g=G()
    g.pic(1,6,[
     '.DE........C...',
     'DDC.......EC...',
     'EC..DE....DC.vW',
     'DCDDDDDDDEDCWWv',
     'CCBBCCBBBCDB.v.',
     'CB..BA....CB...',
     'BBA.......BA...',
     '.AA............'])
    f=G();f.pic(14,13,['WWv','.vv']);f.px(12,15,'v')                       # the candle snapped off in the fall
    save('candlestick',g,LOOT,[[3,12,10,2]],f)
    USE['candlestick']=['o3_candlestick']
def shards():
    g=G()
    g.pic(1,7,['...E..','D..D.D','DC.DCC','DDCDCB','CRDCSB','.ABBA.'])           # the biggest: two points on a piece of the band, its stone still in
    g.pic(7,4,['.E..','.D.D','DC.C','DDCB','BCB.','.A..'])
    g.pic(11,9,['...E','D.DC','DCCB','ECBA','.A..'])
    g.pic(8,12,['RS','rR'])                                               # the red stone knocked out
    f=G();f.px(5,14,'C');f.px(15,6,'D');f.px(6,5,'B');f.px(11,15,'r')
    save('crown',g,LOOT,[[2,12,6,2],[8,9,4,1],[11,13,5,1]],f)
    USE['crown_shards']=['o3_crown']
sack();stick();shards()

# ---------------------------------------------------------------- webs: Dungeon 1's threads (tools/d1props) in the crypt's dust, one with its spider
WEBL=['MMKKJKJKJJJ.JJ','MKJ..J...J....','K.KJ.J..J.....','KJJKJJ..J.....','J...JKJJ......','KJJJJ.KJ......','J....J.JJJ....','J....J....J...','JJJJJ.........','J....J........','.....J........','J.............','J.............']
WEB={'J':'#4f4e5b','K':'#6b6975','M':'#8d8a92','x':'#1a1216','y':'#5c3a2c'}  # the crypt's: dusty grey, D1's are bluer
def webs():
    for n,p,x in(('web_l',WEBL,0),('web_r',[r[::-1] for r in WEBL],2)):
        g=G();g.pic(x,0,p)
        if n=='web_r': g.pic(5,4,['x.x.x','.xyx.','xxyxx','x.x.x'])       # one is at home
        save(n,g,WEB)
    USE['crypt/cobweb']=['o3_web_l'];USE['crypt/cobweb:r']=['o3_web_r']
webs()

# ---------------------------------------------------------------- the den: bones, gnawed wood, stolen things
DEN={'H':'#d9cba4','L':'#b7a783','m':'#8c7d62','d':'#5f5343','e':'#2f261f','X':'#14100d',
 's':'#3a2b1d','t':'#5b432b','u':'#7d5f3c','y':'#a5855a','z':'#cdb080',      # wood; z = freshly gnawed
 'o':'#241b14','O':'#30251a','q':'#463722','Q':'#6d5733','K':'#927a4a',      # the hump: earth, bedding, straw
 'i':'#2f3442','j':'#4d5568','k':'#78829a','l':'#b0b8c4',                    # iron
 'a':'#231812','b':'#452e20','c':'#684830','f':'#8c6544',                    # leather, sacking
 'D':'#d6b45a','C':'#9a7430','B':'#5a431f','R':'#7a2c30','r':'#4c1d24'}
def flip(p): w=max(map(len,p));return [r.ljust(w,'.')[::-1] for r in p]
OX=['HL...............L.',       # an ox skull, face on: horns first, then the brow, two sockets, the long muzzle
    'HL..............mL.',
    '.HL....HLLm....mL..',
    '.HHLLmHHHLLmLLLLm..',
    '..mLLHHHLLLLmLmm...',
    '.....HXXLLXXm......',
    '.....LXXLLXXd......',
    '.....mLHLLmmd......',
    '......HHLLmd.......',
    '......HLLmmd.......',
    '......LXLXmd.......',
    '......mLLmd........']
MAN=['.HHLm.','HHLLLm','LLLLLd','XXLXXd','XXmXXd','.LXmd.','.LdLd.']
SIDE=['..HHLm.','.HLLLLm','LLLLLmm','XXLLmmd','LXLmdd.','.LdLd..']
LONG=['HL........HL','LHLLLLLLLLHL','.m........Lm']
SLOPE=['HL........','LLLm......','m.mLLm....','....mLLmHL','......mLLL','........Lm']
STEEP=['.HL','HLm','.Lm','.L.','Lm.','L..','L..','Lm.','HLm','L.m']
SHORT=['HL...HL','.LHLLL.','Lm...Lm']
GNAW=['.L.....','HLHLLm.','Lm...mL']                                       # one knuckle left, the other end chewed off
STUB=['HL....','.LHLm.','Lm..Ld']
RIB=['.HLLm.','HL...m','L.....','m.....']
WHEEL=['.....tuuyuut.....',          # the wagon's lost cousin: an iron-shod wheel, half buried
       '...tuusstssuut...',
       '..tus...u...sut..',
       '.tus.u..u..u.sut.',
       '.us...u.u.u...st.',
       'tus....yyy....sut',
       'us.....yXu.....st',
       'usuuuuuyuuuuuuust']
def nest():
    g=G()
    # the hump: trodden straw and earth, darkest under the edge, a sleeping hollow at the front
    for y in range(6,31):
        for x in range(-2,34):
            d=((x-15.5)/17.2)**2+((y-19)/10.6)**2+.10*math.sin(x*1.7+y*.9)+.06*math.sin(y*2.3-x*.6)
            if d<1: g.px(x,y,'o' if d>.86 or y>27 else 'O')
    r=random.Random(9)
    for _ in range(86):                                                     # straw, lying round the hollow
        a=r.uniform(0,6.283);k=r.uniform(.45,.98);x=15.5+16*k*math.cos(a);y=19+9.6*k*math.sin(a);dx,dy=-math.sin(a)*1.2,math.cos(a)*.6
        c=r.choice('qqQQK') if y<25 else r.choice('qqqQ')
        for i in range(r.randint(2,5)):
            p=(round(x+dx*i),round(y+dy*i))
            if p in g.g: g.px(*p,c)
    g.edged(16,3,WHEEL,'o')                                                  # behind: a cart wheel dragged in and gnawed at the rim
    for x,y,c in((29,6,'z'),(30,7,'z'),(30,8,'y'),(19,4,'z')): g.px(x,y,c)
    for x,y in((25,3),(26,3),(26,4)): g.g.pop((x,y),None)
    g.edged(-3,8,['....zz.....','..zuyuu....','.zuuutuut..','..sttuuutuu','....sstttut','.......sstt'],'o') # planks chewed to points, left
    g.edged(-3,15,['..zyuuuuu','zyuuttttt','.zsssssss'],'o')
    g.edged(26,12,STEEP,'e');g.edged(23,13,LONG,'e')
    for i,h in enumerate((9,9,8,6)):                                         # a rib cage lying open on the right
        X=20+i*3
        for y in range(h):
            q=X+(2 if y in(0,) else 1 if y in(1,h-1) else 0)
            g.px(q+1,14+y,'e');g.px(q,14+y,'H' if y<2 else 'L' if y<h-2 else 'm')
    g.pic(20,13,['.HLLHLLHLLm','LmmdmmdmmdL'])
    g.edged(3,3,OX,'e')                                                      # the crown of the heap
    g.edged(9,14,['.HLLLLLH','HLmmmmLL','.....eem'],'e')
    # the hollow he sleeps in: dark, worn, a few hairs of straw over its lip
    for y in range(18,26):
        for x in range(9,22):
            d=((x-15)/6.2)**2+((y-21.5)/3.5)**2
            if d<1: g.px(x,y,'X' if d<.62 and y<24 else 'o')
    for x,y,c in((10,23,'Q'),(11,24,'K'),(12,25,'Q'),(13,25,'K'),(14,25,'Q'),(16,25,'K'),(17,25,'Q'),(18,24,'K'),(19,24,'Q'),(12,23,'q'),(15,24,'q'),(17,23,'q'),(9,21,'Q'),(9,22,'K'),(10,24,'q'),(20,23,'Q'),(21,22,'K'),(21,21,'q'),(11,19,'Q'),(10,20,'q'),(12,18,'K'),(13,18,'Q'),(14,24,'K'),(16,24,'Q')): g.px(x,y,c)
    g.edged(1,19,MAN,'e')
    g.edged(20,23,SIDE,'e')
    g.edged(5,25,SHORT,'e');g.edged(11,26,SLOPE[1:4],'e')
    g.edged(26,22,['.kkj..','kljjj.','kjjjji','jXXXji','iiiiii'],'o')         # a helmet, dented
    g.edged(-1,24,['ff...','cfb..','ccb..','cccfb','bbbba'],'o')              # one boot
    f=G()
    f.pic(-6,21,['HLLL.','.m.Lm']);f.pic(34,17,['HL.','.LL','..m']);f.pic(33,28,['.HLL','Lm..'])
    f.pic(18,30,['DC','.B']);f.pic(-3,31,['zu','.s']);f.pic(23,31,['m.L']);f.px(15,31,'C');f.px(8,31,'y')
    save('nest',g,DEN,[[0,27,33,4]],f)
    USE['gnaw_pile']=['o3_nest']
nest()

# scattered bones: heap by the nest, few, one on the drag trail. Small, splintered, lying flat; never solid.
GN={**{k:DEN[k] for k in 'HLmdeXszuytbca'},'u':'#7d5f3c','p':'#211911','P':'#2a2017'}
RIBS=['L..L..L.','HL.HL.HL','.L..L..L','.m..m..m','mddmddmd']
def lay(g,x,y,p,m=None):
    g.edged(x,y,p,'e',m)
    for j,r in enumerate(p):
        for i,c in enumerate(r):
            if c not in ' .' and (x+i,y+j+1) not in g.g: g.px(x+i,y+j+1,'e')
def patch(g,cx,cy,rx,ry):                                                    # greasy dark earth where they were dragged
    for y in range(int(cy-ry),int(cy+ry)+1):
        for x in range(int(cx-rx),int(cx+rx)+1):
            d=((x-cx)/rx)**2+((y-cy)/ry)**2+.18*math.sin(x*1.9+y*2.3)
            if d<1 and (x,y) not in g.g: g.px(x,y,'p' if d<.6 else 'P')
DN={'H':'L','L':'m','m':'d'}
DULL={**GN,'H':'#b0a283','L':'#91846a','m':'#6c604e','d':'#4b4237'}            # a tone under the nest: it stays the star of the room
def heaps():
    V={}
    g=G();lay(g,0,4,SLOPE,DN);lay(g,7,2,RIBS);lay(g,8,8,MAN);lay(g,0,11,GNAW);V['heap_a']=g
    g=G();lay(g,8,3,flip(SLOPE),DN);lay(g,1,3,SIDE);lay(g,3,11,LONG);lay(g,11,8,RIB,DN);g.px(1,12,'m');V['heap_b']=g
    g=G();lay(g,1,2,STUB,DN);lay(g,1,7,RIBS);lay(g,9,4,flip(SLOPE)[:5]);lay(g,8,11,flip(GNAW));g.px(6,14,'L');V['heap_c']=g
    g=G();lay(g,6,2,LONG[:],DN);lay(g,8,6,SIDE);lay(g,0,6,RIB);lay(g,2,11,['zyuuut','.zusss'],None);g.px(12,14,'m');V['heap_d']=g
    for k,g in V.items(): patch(g,8,9,9,6.5)
    g=G();lay(g,1,4,GNAW);lay(g,9,8,STUB,DN);lay(g,3,11,['HLL.','..Lm']);V['few_a']=g
    g=G();lay(g,8,4,RIB);lay(g,1,8,SLOPE[:4]);g.px(12,12,'L');g.px(13,12,'m');V['few_b']=g
    g=G();lay(g,2,5,['zyut..','.zuust']);lay(g,8,9,flip(STUB));lay(g,2,11,GNAW,DN);V['few_c']=g
    g=G();lay(g,2,3,STUB);lay(g,7,8,flip(GNAW));lay(g,3,12,['LL','.m']);V['few_d']=g
    g=G();lay(g,4,7,SLOPE[:4]);V['one_a']=g
    g=G();lay(g,5,7,flip(STUB));g.px(4,12,'m');V['one_b']=g
    g=G();lay(g,4,6,RIB);V['one_c']=g
    for k,g in V.items(): save(k,g,DULL)
    by_place('rat_tunnel/gnawed_bones:heap',{(33,30):'heap_a',(36,30):'heap_b',(35,31):'heap_c',(38,27):'heap_d'})
    by_place('rat_tunnel/gnawed_bones:few',{(33,29):'few_a',(36,29):'few_b',(34,31):'few_c',(37,31):'few_d',(32,30):'few_b'})
    by_place('rat_tunnel/gnawed_bones:one',{(31,29):'one_a',(29,29):'one_b',(27,28):'one_c',(38,32):'one_a'})
heaps()

# ---------------------------------------------------------------- dripstone by the pool
DRIP={'a':'#1d1613','b':'#352821','c':'#524032','d':'#735c45','e':'#97805f','f':'#bfab84','g':'#e2d6b4','w':'#33484f','W':'#7f9ea0'}
def drip(cx,foot,h,w,seed):
    """A lumpy column grown in uneven rings, never a tidy cone: lit on the left, a wet streak running down it."""
    r=random.Random(seed);p={};ring=[];y=0
    while y<h: n=r.randint(3,5);ring+=[(j,n) for j in range(n)];y+=n
    for y in range(h):
        t=(y+1)/h;j,n=ring[y];bulge=.7*math.sin((j+.5)/n*math.pi) if t>.15 and w>1.5 else 0
        hw=.5+w*(.35*t**.45+.65*t**1.8)+bulge;lean=.9*math.sin(seed+t*2.6)*(1-t)
        a,b=round(cx+lean-hw),round(cx+lean+hw)
        if y==0: b=a
        for x in range(a,b+1):
            u=(x-a+.5)/(b-a+1);c='d' if u<.14 else 'e' if u<.32 else 'f' if u<.45 else 'd' if u<.7 else 'c' if u<.88 else 'b'
            if j==n-1 and t>.15 and u>.3: c={'f':'e','e':'d','d':'c','c':'b','b':'a'}[c]
            p[(x,foot-h+y)]=c
        if y in(1,2,h//2,h//2+1,h//2+2): p[(a+max(0,round((b-a)*.33)),foot-h+y)]='g'
    return p
def drips():
    skirt=['....cdeedccb....','..cdeffeddccbb..','.bcddeddccccbba.','..aabbbbbbaaaa..']
    g=G();g.g.update(drip(8,13,17,3.6,1));g.pic(0,11,skirt);g.g.update({k:v for k,v in drip(8,13,17,3.6,1).items() if k[1]<12})
    g.g.update(drip(13,14,6,1.2,3))
    f=G();f.pic(-1,14,['wWw','.ww']);f.pic(3,15,['wwwwWWwwww','...wwwww']);save('drip',g,DRIP,[[1,14,15,2]],f)
    g=G();g.pic(1,12,['..cdeedccb....','.bdeedddccbb..','..aabbbbaaaa..'][:3]);g.g.update(drip(7,13,8,2.1,2));g.g.update(drip(11,14,4,.8,5))
    f=G();f.pic(4,15,['wwWwww']);save('drip_s',g,DRIP,[[2,14,11,2]],f)
    USE['stalagmite']=['o3_drip'];USE['stalagmite:small']=['o3_drip_s']
drips()

# ---------------------------------------------------------------- glow caps, one picture per patch
def ah(x,y,s):
    i=lambda v:((v+2**31)%2**32)-2**31
    n=i(int(float(x*374761393+y*668265263+s*1442695041)))
    n=i(int(float(i((n&0xffffffff)^((n&0xffffffff)>>13)))*1274126177.0))
    u=n&0xffffffff;return ((u^(u>>16))&0xffffffff)/4294967296
CAP={'a':'#12292e','b':'#1d474a','c':'#2f7270','d':'#4ea59a','e':'#8be0d0','f':'#d2fff2','s':'#a9b8a6','S':'#70827a','x':'#39453f',
 'm':'#201c16','M':'#2b2a1e','t':'#4a3524','T':'#6a4d33','u':'#8a6a48','o':'#241914','H':'#b7a783','L':'#8c7d62','l':'#4d4336','g':'#33452f','G':'#22301f'}
def spots(x,y):
    S=[(7,10,3,1)]
    for i in range(3+int(ah(x,y,66)*2)):
        l=1 if not i%2 else -1
        S.append((7+l*(3+int(ah(x+i,y,67)*3)),11+int(ah(x,y+i,68)*3),1+i%2,0))
    return sorted(S,key=lambda a:a[1])
def caps(x,y,bed):
    g=G()
    if bed=='bone': g.pic(-1,12,['HL..............','LHLLLLLLLLLHLLL.','.lllllllllllLHL.'],{'H':'H'})
    if bed=='root': g.pic(0,11,['...........uT..','.uTTT....uTTo..','uTttTTuuTTto...','.ootttttto.....','....oooo.......'])
    for a,b,h,big in spots(x,y):
        if big:
            g.pic(a,b,['sSx','sSx','sS.','sSx']);g.edged(a-3,b-5,['..ddd...','.deefdc.','deffedcb','ceeddcba','.abbbba.'],'a')
        else:
            g.pic(a,b,['s']*(h+1));g.edged(a-2,b-3,['.dec.','dfedb','.bba.'],'a')
    f=G()
    for w in range(11,18):
        for q in range(-1,18):
            d=((q-7.5)/9)**2+((w-14)/3.2)**2+.5*ah(q>>1,w,71+x)
            if d<1.05: f.px(q,w,'g' if ah(q,w,72+y)<.05 else 'G' if ah(q>>1,w,73)<.3 else 'm')
    save('caps_%d_%d'%(x,y),g,CAP,[[2,14,12,2]],f)
    return 'caps_%d_%d'%(x,y)
def glow():
    by_place('rat_tunnel/glow_caps',{p:caps(*p,b) for p,b in(((9,25),'root'),((17,22),''),((36,28),'bone'),((32,31),'root'))})
    by_place('dungeon1_f2/glow_caps',{p:caps(*p,b) for p,b in(((10,47),''),((21,50),''))})
glow()

HEAD="""// OLD3 props, made by tools/old3/crypt.py (do not hand-edit). Format: see js/data/d1p_tables.js and d1Prop in js/area.js.
'use strict';
"""
if __name__=='__main__':
    j=lambda o:json.dumps(o,separators=(',',':'))
    with open(os.path.join(ROOT,'js/data/o3_crypt.js'),'w') as f:
        f.write(HEAD)
        for k,v in SET.items(): f.write(f'D1SET.{k}={j(v)};\n')
        for k,v in USE.items(): f.write(f"O3USE['{k}']={j(v)};\n")
