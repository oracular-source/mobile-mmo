"""D1PASS props (Art 1 DRAFT, Dec 23): what's built into Dungeon 1: the catacomb's grave slabs, the ember pit, the sanctum's candlesticks,
the corner webs. Pixel pictures at true size, in the game only with ?d1props=1.
  python3 tools/d1props/walls.py [sheet.png]   -> js/data/d1p_walls.js (and an enlarged sheet to look at)

RECIPE. Light from the top left, every edge a dark shade of its own colour.
 Grave slabs: a round-headed headstone shape is what says "grave", so each slab is one, let into the wall and standing 4 px over its lip:
  a chiselled frame (lit left and top, dark right), a dark reveal cut round the slab, the slab a touch paler than the wall, a sill, moss
  at the foot. Four looks: worn cross; tarnished plate and a crack; broken open (shadowed skull, linen); cut lines and a dead candle.
 Ember pit: one ring of kerb stones 4 px high, not tiles. You see the kerb's top all round, its outer face only in front, its sooty inner
  face only at the back (that's what makes it deep). The bed is packed coals (a jittered cell each): ash-grey crust lit top left, dark
  body, and the light only in the CRACKS between them. Three hot hearts, cool grey ash toward the rim. Six pictures: each patch of
  cracks climbs and falls one or two steps of a 6-step fire ramp on its own beat, the coals themselves never change.
 Candlesticks: wide drip pan, two knops, a domed foot; brass lit on the left, green in the creases, wax run over the pan.
 Webs: blue-grey, a few long threads from the corner and sagging rings that miss pieces, brightest at the corner."""
import json, math, os, sys
ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PAL={ # cold wall stone, dark to lit
 '0':'#0d0e14','1':'#171a22','2':'#262a34','3':'#373c48','4':'#4a505d','5':'#5d6471','6':'#717886','7':'#878e9a',
 'n':'#1c2a25','o':'#2a3f34','p':'#3a5643','q':'#4d6f53',
 # tarnished brass, dark to lit, and its green
 'A':'#2c2116','B':'#493819','C':'#6f5729','D':'#8d7340','E':'#b0965a','F':'#d9c48c','G':'#56705a',
 # wax, bone in shadow, linen
 'w':'#efe6cb','W':'#cfc3a2','v':'#978b70','k':'#3b2c22','x':'#8d8472','X':'#5f594f','l':'#59606c','L':'#3e444f',
 # sooty kerb stone, dark to lit; the same warmed by the fire
 'a':'#14131a','b':'#211f28','c':'#322f39','d':'#413d47','e':'#534d56','f':'#686068','g':'#7f7577','h':'#5d3a2b','i':'#8a4f30','j':'#b8703f',
 # coals: body, crust, ash
 'm':'#17100f','r':'#1f1617','s':'#2d2426','t':'#372f33','u':'#4d484e','y':'#6e696e',
 # charred bone, scorched stone
 'z':'#0f0c0e','Z':'#6d6158','Y':'#978976','T':'#3a1a18',
 # webs
 'J':'#465160','K':'#586475','M':'#6f7b8b'}
FIRE=['#2a1110','#57190f','#93300f','#cf5718','#f58c30','#ffc566'] # the cracks' ramp
FCH='@#$%&*' # its characters in the still picture
PAL.update(dict(zip(FCH,FIRE)))
def h(x,y,s=0): # a fixed hash 0..1
    n=(int(x)*374761393+int(y)*668265263+int(s)*982451653)&0xffffffff; n=(n^(n>>13))*1274126177&0xffffffff; return ((n^(n>>16))&0xffff)/65535
class G:
    def __init__(s): s.g={}
    def px(s,x,y,c): s.g[(x,y)]=c
    def get(s,x,y): return s.g.get((x,y),'.')
    def stamp(s,x,y,rows): # '.' leaves what's there, '_' cuts it away
        for j,r in enumerate(rows):
            for i,c in enumerate(r):
                if c=='_': s.g.pop((x+i,y+j),None)
                elif c!='.': s.g[(x+i,y+j)]=c
    def out(s,sh=(),**k):
        xs=[x for x,_ in s.g];ys=[y for _,y in s.g];x0,y0=min(xs),min(ys)
        return dict(rows=[''.join(s.get(x,y) for x in range(x0,max(xs)+1)) for y in range(y0,max(ys)+1)],ox=x0,oy=y0,sh=[list(q) for q in sh],**k)

# ---------- grave slabs (16 x 16 tile; the wall's lip is row 6, its foot row 14) ----------
def slab(kind):
    g=G(); half={2:4,3:6}
    M={(x,y) for y in range(2,14) for x in range(16) if abs(x-7.5)<half.get(y,7)}
    ring=lambda S:{(x,y) for x,y in S if any((x+a,y+b) not in S for a,b in((1,0),(-1,0),(0,-1)))}
    fr=ring(M); S1=M-fr; rv=ring(S1); P=S1-rv
    for x,y in fr: g.px(x,y,'6' if (x<7 and y<5) else '5' if x<8 and h(x,y,1)<0.85 else '4' if y<4 else '3')
    for x,y in rv: g.px(x,y,'1' if x<11 and y<12 else '2')
    for x,y in P: g.px(x,y,'6' if y==4 or (x==3 and y<11) else '4' if x==12 or y==13 else '5')
    for x in range(16): g.px(x,14,'5' if 0<x<9 else '4'); g.px(x,15,'1')         # the sill it stands on
    g.px(0,14,'3'); g.px(15,14,'2')
    if kind=='a': # a worn cross, cut in: dark cut, lit far edge
        g.stamp(5,5,['..32..','..36..','322223','.6326.','..36..','..36..','..26..'])
        g.stamp(1,11,['o....','po...','qpo..','.qpo.']); g.stamp(11,13,['.p..','qop.']); g.px(12,6,'3'); g.px(4,10,'4')
    if kind=='b': # a tarnished plate, and the slab has cracked from its corner
        g.stamp(5,6,['BCDCCB','ACCBGB','.AAAA.']); g.px(6,6,'D')
        for x,y in((11,4),(11,5),(12,8),(11,9),(10,10),(10,11),(9,12),(9,13),(12,7)): g.px(x,y,'1')
        for x,y in((12,9),(11,10),(11,11),(10,12)): g.px(x,y,'7')
        g.stamp(2,13,['po.','qpo']); g.px(5,11,'4'); g.px(4,12,'4')
    if kind=='c': # broken open: the dark, someone's skull against the side, the linen fallen off him
        for x,y in P|rv: g.px(x,y,'0')
        g.stamp(3,8,['.xxX..','xxxxX.','x0X0X.','.xXX..','.X0X..'])
        g.stamp(8,9,['..lL.','.lLlL','lLlLL','LlLL1'])
        g.stamp(2,3,['.65555551.','655555531.','6555551...','6551......','541.......','41........']) # what's left of the slab, up in its corner
        g.stamp(11,10,['.41','541','543']); g.px(12,9,'5')
        g.stamp(2,13,['.....','.54..']); g.px(3,13,'5'); g.px(13,14,'p'); g.px(14,14,'o'); g.px(12,14,'q'); g.px(1,14,'p')
    if kind=='d': # cut lines, too worn to read; somebody left a candle, long dead
        g.stamp(5,6,['332333','......','.3323.','......','33.33.'])
        for x,y in((5,7),(6,7),(9,7),(7,9),(8,9),(6,11)): g.px(x,y,'6')
        g.stamp(11,10,['.k.','wWv','wWv','WWv','WvW']); g.px(10,14,'W')
        g.stamp(1,10,['p...','qo..','.po.','pqo.','qpqo']); g.px(9,12,'4'); g.px(13,3,'q'); g.px(12,3,'p')
    return g.out()

# ---------- the ember pit: 64 x 64 on its 12 tiles (a cross: columns 1-2 of every row, all four of rows 1-2) ----------
def pit():
    cross=lambda x,y:0<=x<64 and 0<=y<64 and (16<=x<48 or 16<=y<48)
    def inside(x,y):
        ax=x+.5 if x<32 else 63.5-x; ay=y+.5 if y<32 else 63.5-y # distance in from the near sides
        if ax<16 and ay<16: return (16-ax)+(16-ay)<6             # a corner stone set across each inner corner
        if ax<16: return ax+(ay-16)>=5.5                         # outer corners knocked off
        if ay<16: return ay+(ax-16)>=5.5
        return True
    M={(x,y) for y in range(64) for x in range(64) if inside(x,y)}
    H=4; T={(x,y) for x,y in M if (x,y+H) in M}; face=M-T
    def erode(S,n):
        for _ in range(n): S={(x,y) for x,y in S if all((x+a,y+b) in S for a,b in((1,0),(-1,0),(0,1),(0,-1)))}
        return S
    O=erode(T,5); O={p for p in O if not(h(p[0]>>1,p[1]>>1,3)<0.13 and p not in erode(O,1))} # a chipped inner edge
    DEEP=7; back={(x,y) for x,y in O if any((x,y-k) not in O for k in range(1,DEEP+1))}; bed=O-back
    g=G()
    def run(S,x,y,dx,dy):
        n=0
        while (x,y) in S: x+=dx;y+=dy;n+=1
        return n
    CUTS={}
    def stone(x,y): # which kerb stone: cut along whichever way the kerb runs here, each side with its own lengths
        l,r,u,d=run(T,x,y,-1,0),run(T,x,y,1,0),run(T,x,y,0,-1),run(T,x,y,0,1); hor=min(u,d)<min(l,r)
        side=(hor,(u<d) if hor else (l<r),(y if hor else x)>>4); t=x if hor else y
        if side not in CUTS:
            c=[-3-int(h(side[2],side[1],5)*5)]
            while c[-1]<70: c.append(c[-1]+8+int(h(len(c),side[2]*2+side[1]+hor*7,6)*6))
            CUTS[side]=c
        c=CUTS[side]; k=max(i for i in range(len(c)) if c[i]<=t); return side+(k,),t==c[k]
    for x,y in T-O:
        s,j=stone(x,y); r=h(s[3],s[2]*4+s[1]*2+s[0],7); base=3 if r<0.3 else 4 if r<0.8 else 5
        near=min(abs(a)+abs(b) for a in range(-3,4) for b in range(-3,4) if (x+a,y+b) in O) if any((x+a,y+b) in O for a in range(-3,4) for b in range(-3,4)) else 9
        if (x,y-1) not in T or (x-1,y) not in T: base+=1
        if (x+1,y) not in T: base-=1
        if near<=2 and h(x>>2,y>>1,8)<0.75: base-=2                 # soot along the lip
        elif h(x>>2,y>>2,9)<0.2: base-=1
        c='abcdefg'[max(1,min(6,base))]
        if j: c='b' if base>1 else 'a'
        elif (x,y-1) in O and h(x>>1,0,10)<0.8: c='i' if h(x,1,11)<0.6 else 'j' # the front lip, facing the coals, takes their light
        elif ((x+1,y) in O or (x-1,y) in O) and h(x,y>>1,12)<0.55: c='h'
        g.px(x,y,c)
    for x,y in face: # the kerb's outer face, only in front
        k=next(k for k in range(1,H+1) if (x,y-k) in T); s,j=stone(x,y-k)
        c='d' if k==1 else 'c'
        if h(s[3],s[2],13)<0.35 and k>1: c='b'
        if j or k==H: c='a' if k==H else 'b'
        g.px(x,y,c)
    # the back wall of the pit: black soot at the top, warming down to the coals
    for x,y in back:
        k=next(k for k in range(1,DEEP+1) if (x,y-k) not in O); s,j=stone(x,y-k)
        if j: c='z' if k<6 else 'T'
        elif k<=1: c='z'
        elif k<=3: c='a' if h(x>>1,k,14)<0.6 else 'b'
        elif k==4: c='b'
        elif k<=5: c='c' if h(x>>1,k,15)<0.6 else 'h'
        else: c='h' if h(x>>1,k,16)<0.6 else 'i'
        g.px(x,y,c)
    for x,y in bed:
        if (x-1,y) not in O: g.px(x,y,'z')
    core={p for p in bed if g.get(*p)=='.'}
    # the coals: jittered cells, some of them big lumps
    C=[]; big=[(18,24,1.5),(36,18,1.2),(47,34,1.7),(24,42,1.4),(33,33,1.8),(38,46,1.3),(29,53,1.5),(26,17,1.4),(20,36,1.2),(43,40,1.2)] # a few larger lumps among them
    for a,b,r in big: C.append((a,b,h(a,b,23),r))
    for j in range(-1,20):
        for i in range(-1,17):
            a,b=i*4.4+(j%2)*2.2+h(i,j,21)*2.8,j*3.5+h(i,j,22)*2.2
            if h(i,j,20)<0.13 or any(math.hypot(a-p,(b-q)*1.2)<r+1.8 for p,q,r in big): continue
            C.append((a,b,h(i,j,23),0))
    HOT=[(25,27,13),(41,36,12),(29,47,9)]
    def heat(x,y): return max(0,max(1-math.hypot(x-a,(y-b)*1.15)/r for a,b,r in HOT))
    crack={}
    for x,y in core:
        D=sorted((math.hypot(x-a,(y-b)*1.2)-z,k) for k,(a,b,_,z) in enumerate(C)); d,k=D[0]; d2=D[1][0]; a,b,r,z=C[k]; q=heat(a,b); hq=heat(x,y)
        if d2-d<(1.25 if hq>0.25 else 0.95):
            lv=0.5+3.9*hq**0.75+(h(x,y,24)-0.5)*0.9; crack[(x,y)]=(lv,(a,b)); continue
        tl=((x-a)+(y-b)*1.3)/(1+z*0.55) # lit top left: that's where the ash lies
        ash=0.75-q+(r-0.5)*0.7
        if tl<-1.1: c='y' if ash>0.72 else 'u' if ash>0.38 else 't' if ash>0.05 else 's'
        elif tl<0.8: c='t' if ash>0.6 else 's' if ash>0.2 else 'r'
        else: c='r' if ash>0 else 'm'
        g.px(x,y,c)
    # what they burned: a rack of ribs, in the cool ash by the rim
    rib=['...ZYZ.ZZz.....','.ZYzzYzzYzZZz..','ZYzzYzzYzzZzzZ.','YzzZzzYzzYzzZz.','ZzzYzzZzzZzzZ..','zzzZzzZzzzz....','...z..z..z.....']
    def lay(x,y,rows):
        for j,r in enumerate(rows):
            for i,c in enumerate(r):
                if c!='.': g.px(x+i,y+j,c); crack.pop((x+i,y+j),None)
    lay(38,20,rib)
    # six pictures: every patch on its own beat
    N=6; F=[]
    ph=lambda a,b:(math.sin(a*0.19+1)+math.sin(b*0.23+a*0.07)+math.sin((a-b)*0.11))*0.42
    lv=lambda p,f:(lambda v:max(0,min(5,int(round(v)))))(crack[p][0]+(0.35+0.75*heat(*p))*math.sin(6.2832*(f/N+ph(*crack[p][1]))))
    for p in crack: g.px(p[0],p[1],FCH[lv(p,0)])
    for f in range(N): # only what differs from the still picture: [x,y,level]
        F.append([[p[0],p[1],lv(p,f)] for p in sorted(crack,key=lambda p:(p[1],p[0])) if lv(p,f)!=lv(p,0)])
    # soot on the floor round it: soft, uneven, fills the corners so the whole reads round
    sh=[]
    for y in range(-6,71):
        for x in range(-6,70,2):
            d=math.hypot(x+1-32,(y+.5-32)*1.05)
            if d>40 or (x,y) in M or (x+1,y) in M or h(x>>1,y>>1,30)*0.6+h(x,y,31)*0.4<(d-25)/14: continue
            if sh and sh[-1][1]==y and sh[-1][0]+sh[-1][2]==x: sh[-1][2]+=2
            else: sh.append([x,y,2,1])
    return g.out(sh,fire=F,ramp=FIRE)

# ---------- candlesticks: columns 3-11 of the tile, wick at (7,-6) as before ----------
def candle(k):
    g=G()
    g.stamp(3,-6,['....k....','...wWv...','...wWv...','..wwWv...','..wwWWv..','..wwWvv..','.CWwWvWB.',
                  'EFEDDDCCB','.BDCCCBA.','...DCB...','..EDCBA..','..BCBBA..','...DCB...','...DCB...','..EEDCB..','.CDDCCBA.','..BCBBA..','...DGB...','..DDCBB..','.EDDCCBA.','EDDCCCBBA','ABBBBBAAA'] if k=='a' else
                 ['....k....','....Wv...','...wWv...','...wWvv..','..wwWWv..','.wwwWWv..','.WwWWvvv.',
                  'EWEDDDvCB','.WDCCCvA.','...DCBv..','..EGCBv..','..BCBBA..','...DCB...','...DCB...','..EEDCB..','.CDGCCBA.','..GCBBA..','...DCB...','..DDCBB..','.EDDCGBA.','EDDCCCBBA','ABBBBBAAA'])
    return g.out([(8,15,4,2)])
def lifted(): # what floats round Brother Iris: the candle on its pan, a stub of stem under it. (0,0) = the old drawing's X,Y
    g=G(); g.stamp(-3,-9,['...k...','..wWv..','..wWv..','..wWv..','..wWv..','.wwWv..','.wwWWv.','.wWWvv.','FEEDDCB','.CDCCA.','..EDB..','..CBA..']); return g.out()
def dead():   # burnt out, on the floor: wax to the right of its pan
    g=G(); g.stamp(-5,-3,['.D.........','.EDWWWWWv..','.DCWWWWvvk.','.CBvvvvv...','.B.........']); return g.out()

# ---------- webs: in the corner, threads sag between a few long ones ----------
def web(right):
    g=G(); g.stamp(0,0,[
        'MMKKJKJKJJJ.JJ',
        'MKJ..J...J....',
        'K.KJ.J..J.....',
        'KJJKJJ..J.....',
        'J...JKJJ......',
        'KJJJJ.KJ......',
        'J....J.JJJ....',
        'J....J....J...',
        'JJJJJ.........',
        'J....J........',
        '.....J........',
        'J.............',
        'J.............'])
    if right: g.g={(15-x,y):c for (x,y),c in g.g.items()}
    return g.out()

PROPS={'grave_a':slab('a'),'grave_b':slab('b'),'grave_c':slab('c'),'grave_d':slab('d'),'emberpit':pit(),
 'cstick_a':candle('a'),'cstick_b':candle('b'),'cstick_up':lifted(),'cstick_dead':dead(),'web_l':web(0),'web_r':web(1)}
USE={'bone_niche':['grave_a','grave_b','grave_c','grave_d'],'candlestand':['cstick_a','cstick_b'],'cobweb':['web_l'],'cobweb:r':['web_r']}
if __name__=='__main__':
    with open(os.path.join(ROOT,'js/data/d1p_walls.js'),'w') as f:
        f.write("// D1PASS props (Art 1 DRAFT, Dec 23): Dungeon 1's grave slabs, ember pit, candlesticks and corner webs (written by tools/d1props/walls.py).\n"
          "// Shelves as in the other d1p_ files; emberpit.fire = 6 pictures, each the cracks that differ from the still one: [x, y, step on ramp].\n'use strict';\n")
        for n,p in PROPS.items():
            used={c for r in p['rows'] for c in r}-{'.'}; bad=used-set(PAL); assert not bad,(n,bad)
            f.write('D1SET.%s=%s;\n'%(n,json.dumps(dict(pal={c:PAL[c] for c in PAL if c in used},**p),separators=(',',':'))))
        for k,v in USE.items(): f.write("D1USE['%s']=%s;\n"%(k,json.dumps(v)))
    for n,p in PROPS.items(): print(n,len(p['rows'][0]),'x',len(p['rows']),'at',p['ox'],p['oy'])
    if len(sys.argv)>1:
        from PIL import Image
        Z=8; W,Hh=150,104; im=Image.new('RGB',(W,Hh),'#23252e')
        def put(p,X,Y):
            for x,y,w,hh in p['sh']: im.paste('#17181f',(X+x,Y+y,X+x+w,Y+y+hh))
            for j,r in enumerate(p['rows']):
                for i,c in enumerate(r):
                    if c!='.': im.putpixel((X+p['ox']+i,Y+p['oy']+j),tuple(int(PAL[c][k:k+2],16) for k in(1,3,5)))
        im.paste('#14151b',(0,0,80,8)); im.paste('#434854',(0,8,80,16)); im.paste('#5c616e',(0,8,80,9))
        for i,k in enumerate('abcd'): put(PROPS['grave_'+k],2+i*19,2)
        put(PROPS['web_l'],2,19); put(PROPS['web_r'],20,19)
        put(PROPS['cstick_a'],2,50); put(PROPS['cstick_b'],18,50); put(PROPS['cstick_up'],42,52); put(PROPS['cstick_dead'],56,62); im.paste('#5a6a50',(48,72,63,90))
        put(PROPS['emberpit'],80,20)
        im.resize((W*Z,Hh*Z),0).save(sys.argv[1])
