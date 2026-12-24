"""Dungeon 1's bell foundry props as pixel pictures (Art 1 DRAFT, D1PASS, Dec 23): the iron gate, the bell mould, the fallen bell, firewood,
the slag shovel. Run from the repo root: python3 tools/d1props/foundry.py [sheet.png] -> js/data/d1p_foundry.js
(ox, oy) = a picture's top-left from the object's tile corner. Edges are each material's own darkest shade; light from the top left.
RECIPE.
 Bell mould: a ring of firebrick set in the floor, a crescent of live coals inside its front edge, and the clay mould standing in it with a
  bell's own outline (round shoulders, waist, flared lip). Two iron hoops curve round it and the hot seam runs behind them. A pour cup on top, a
  piece of clay fallen away low on the right so the new bronze shows, a brick gutter with cooling metal, tongs dropped by the pit.
 Fallen bell: rings painted from the crown to the mouth, each wider, toned by height (lit top, dark belly); then the mouth, a thick pale lip round
  a black hollow, the iron clapper lying in it. Two grooves hold verdigris; the crack starts as a gap in the lip and runs back up the body.
 Firewood: split pieces, never round balls: a pale flat cut end with a bark edge on its curved side only, a lighter split face going back.
 Gate: thick square bars, lit left edge, black right; a riveted plate with a small bell standing out of it; the tips blued by heat; soot above."""
import json, math, os, random, sys
ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PAL={'a':'#231714','b':'#483029','c':'#725041','d':'#99725b','e':'#bd987a','f':'#d8bc9b',      # clay
 'A':'#1f1a1c','B':'#3a2c2b','C':'#59403a','D':'#775348','E':'#957062',                        # firebrick
 'g':'#17171d','h':'#2b2b33','i':'#46454f','j':'#6d6b76','k':'#9a98a2',                        # iron
 'l':'#1d150d','m':'#3f2e17','n':'#664b22','o':'#8f6c30','p':'#ba9145','q':'#e0c077',          # bronze
 'r':'#24443f','s':'#3b6c60','t':'#649a84',                                                    # verdigris
 '5':'#4f1c16','4':'#a03a1a','3':'#e2682a','2':'#ffae48','1':'#ffe6a0',                        # heat
 'u':'#241812','v':'#46301f','w':'#66482e',                                                    # bark
 'x':'#7d5b3a','y':'#a8804f','z':'#caa36d','Z':'#e6c993',                                      # cut wood
 'G':'#15161b','H':'#24262d','I':'#383b44','J':'#51555f','K':'#757a84','L':'#2f4a56',          # slag
 'P':'#3a4a78','Q':'#6a5688','R':'#8a7458'}                                                    # iron blued by heat
class Grid:
    def __init__(s): s.g={}
    def px(s,x,y,c): s.g[(int(x),int(y))]=c
    def get(s,x,y): return s.g.get((x,y),'.')
    def row(s,x,y,t):
        for i,c in enumerate(t):
            if c not in' .': s.px(x+i,y,c)
    def rows(s,x,y,R):
        for j,t in enumerate(R): s.row(x,y+j,t)
    def out(s,sh=(),**k):
        xs=[x for x,_ in s.g];ys=[y for _,y in s.g];x0,y0=min(xs),min(ys)
        R=[''.join(s.get(x,y) for x in range(x0,max(xs)+1)) for y in range(y0,max(ys)+1)]
        used=set(''.join(R))
        return dict(pal={c:v for c,v in PAL.items() if c in used},rows=R,ox=x0,oy=y0,sh=[list(q) for q in sh],**k)
# Both are cover in the boss fight: `hit` is the old drawing's exact solid shape, so the new picture changes nothing in play.
HIT_MOULD=[[14,5,4,3],[11,8,10,6],[10,14,12,2],[9,16,14,2],[8,18,16,1],[7,19,18,2],[6,21,20,1],[5,22,22,1],[4,23,24,2],[28,28,5,3]]
HIT_BELL=[[22,2,4,2],[25,4,1,1],[24,5,2,1],[23,6,4,1],[21,7,6,1],[19,8,8,1],[17,9,10,1],[13,10,14,1],[7,11,20,1],[6,12,21,2],[5,14,22,2],[1,16,26,4],[5,20,22,3],[6,23,21,2],[7,25,20,1],[15,26,12,1],[17,27,10,1],[19,28,8,1],[21,29,6,1],[29,29,3,1],[23,30,9,3]]

def mould():
    g=Grid();rnd=random.Random(5);cx,cy=15.5,23.5
    # the pit: a ring of firebrick flush with the floor
    for y in range(14,34):
        for x in range(-2,34):
            u,v=x-cx,y-cy;o=(u/16.6)**2+(v/8.6)**2;i=(u/12.4)**2+(v/5.4)**2
            if o>1: continue
            if i>1:
                an=math.atan2(v/8.6,u/16.6);k=(an+math.pi)/(2*math.pi)*22;b=int(k)
                t='CDCDECCDCBDCEDCDCCDBDC'[b%22]
                if k-b<0.2: t='A'
                elif o>0.93 and v>0: t='B'
                elif i<1.18: t='B' if v<0 else 'D' if t=='C' else t
                g.px(x,y,t)
            else: g.px(x,y,'A' if v<0 else '5')
    # live coals in the front of the pit, brightest in the middle
    for x in range(4,28):
        yb=cy+5.4*math.sqrt(max(0,1-((x-cx)/12.4)**2))
        for k in range(4):
            y=int(yb)-k;d=abs(x-cx)
            z=math.sin(x*1.9)+math.sin(x*.8+k*2.1)                 # lumps: bright hearts, dark gaps between
            c='5' if z<-.9 or k==3 else '2' if z>1.1 and d<9 else '3' if z>0 and d<10 else '4'
            if g.get(x,y) in '5A': g.px(x,y,c)
    # the clay mould: a bell's outline
    hw={6:3,7:4.8,8:5.8,9:6.4,10:6.8,11:7,12:7,13:7,14:7,15:7.1,16:7.3,17:7.6,18:8.1,19:8.8,20:9.7,21:10.7,22:11.5}
    def tone(u,x,y):
        t=0 if u<-.88 else 3.2 if u<-.62 else 4.2 if u<-.3 else 3 if u<.12 else 2.1 if u<.5 else 1.2 if u<.84 else 0
        t=1 if u<-.88 else t
        return 'abcde'[max(0,min(4,int(t)))]
    for y,h in hw.items():
        for x in range(4,28):
            u=(x-cx)/h
            if abs(u)<=1: g.px(x,y,tone(u,x,y))
    for x in range(4,28):                                       # the lip's round front edge
        u=(x-cx)/11.5
        if abs(u)<=1:
            yb=22+3.2*math.sqrt(1-u*u)
            for y in range(23,int(round(yb))+1): g.px(x,y,tone(u,x,y))
            g.px(x,int(round(yb)),'b' if u<.3 else 'a')
    for x,y,t in((11,8,'ff'),(10,9,'fff'),(10,10,'f'),(10,15,'ff'),(6,22,'ff'),(13,8,'d'),(19,9,'b'),(12,22,'dd'),(12,13,'c'),(10,14,'ff'),(11,17,'cc'),(18,7,'c'),(11,23,'cc')): g.row(x,y,t) # hand smears in the clay
    # hot seam, then the hoops over it
    for y,x in((7,17),(8,17),(9,16),(10,16),(11,17),(12,17),(13,18),(14,18),(15,17),(16,17),(17,16),(18,17),(19,17),(20,18),(21,18),(22,17),(23,17),(24,17)):
        g.px(x,y,'2' if y in(8,14,19) else '1');g.px(x+1,y,'4')
        if y%5==0: g.px(x-1,y,'3')
    for y0,h in((8,6.9),(18,9.2)):
        for x in range(4,28):
            u=(x-cx)/h
            if abs(u)<=1:
                y=y0+int(round(1.9*math.sqrt(1-u*u)))
                g.px(x,y,'k' if -.62<u<-.38 else 'i' if u<.1 else 'h');g.px(x,y+1,'h' if -.62<u<-.38 else 'g')
    for y in(10,20): g.rows(13,y,['jj','ih'])                    # the hoops' clamps
    # clay fallen away: the new bronze under it
    g.rows(18,14,['..bb.','.bqpb','bqpob','bpoob','.bnb.'])
    # pour cup on top, still brim-full
    g.rows(11,2,['..dccb...','.e3223cb.','.edd3cba.','..eccba..'])
    # the pour gutter: two courses of brick, cooling metal between, crusting over away from the pit
    for x in range(31,42):
        w=int(x>36);y=20+w
        g.px(x,y,'A' if x%5==0 else 'D' if x%7 else 'E');g.px(x,y+4,'A' if x%5==2 else 'C');g.px(x,y+5,'B' if x%5!=2 else 'A')
        for k in(1,2,3):
            hot=(42-x)/11.0+rnd.uniform(-.25,.25)-(.25 if k!=2 else 0)
            g.px(x,y+k,'2' if hot>.95 else '3' if hot>.72 else '4' if hot>.5 else '5' if hot>.33 else rnd.choice('mnml'))
    g.rows(40,20,['.lmnl..','lmnoml.','mnopnml','mo5onml','lnmonl.','.lmml..']) # where it ran out and set
    # tongs, dropped by the pit
    g.rows(-12,27,['kkkk.........','hhhkkkk..kkk.','...hhhkkkkhhk','kkkkkkkhkk..h','hhhhhhh.hhkk.','.........hhh.'])
    return g.out([(-1,30,34,3),(0,33,30,1),(-11,32,12,1)],hit=HIT_MOULD)

def bell():
    g=Grid();N=40
    prof=[(0,3.2),(.07,5.4),(.16,6.7),(.35,7.2),(.55,7.8),(.72,8.9),(.86,10.4),(1,12.3)]
    def ry(t):
        for (a,p),(b,q) in zip(prof,prof[1:]):
            if t<=b: return p+(q-p)*(t-a)/(b-a)
        return prof[-1][1]
    MX,MY,MR,MW=19.4,18.4,12.4,7.0
    g.rows(-1,14,['..mnnl','.mp.on','mo..mn','mn..ln','lm..mn','.lnmnl','..lml.']) # the crown's loop
    for i in range(N+1):
        t=i/N;c=3.6+t*(MX-3.6);y0=17.2+t*(MY-17.2);r=ry(t);w=r*(.42+.14*t)
        for y in range(4,33):
            v=(y-y0)/r
            if abs(v)>1: continue
            e=w*math.sqrt(1-v*v)
            for x in range(int(round(c-e)),int(round(c))+1):
                k='n' if v<-.86 else 'q' if v<-.68 else 'p' if v<-.36 else 'o' if v<.02 else 'n' if v<.42 else 'm' if v<.82 else 'l'
                if .2<t<.27 or .74<t<.8: k='t' if v<-.5 else 's' if v<.15 else 'r'  # grooves, gone green
                g.px(x,y,k)
    # the mouth: thick lip, black hollow
    for y in range(4,33):
        for x in range(10,29):
            u,v=(x-MX)/MW,(y-MY)/MR;o=u*u+v*v
            if o>1: continue
            i=((x-MX-.3)/(MW-2))**2+((y-MY)/(MR-2.4))**2
            if i>1: k='q' if v<-.45 or(u<0 and v<-.1) else 'p' if v<.25 else 'o' if v<.7 else 'n'
            else: k='l' if v<.1 or u<.1 else 'm' if v<.5 else 'n' if u>.35 else 'm'
            if o>.9 and u>0: k='n' if v<.4 else 'm'
            g.px(x,y,k)
    # clapper: the rod from the dark, the ball on the lip
    for x,y in((18,16),(18,17),(19,18),(19,19),(20,20),(20,21)): g.px(x,y,'j');g.px(x+1,y,'h')
    g.rows(18,22,['.ijh.','ikjih','ijjih','hiihg','.hgg.'])
    # the crack: a gap in the lip, then back up the body
    for x,y in((15,9),(16,9),(15,10),(14,11),(13,12),(12,12),(11,13),(11,14),(10,15),(9,15),(8,16),(8,17),(7,18),(12,15),(13,16),(13,17)): g.px(x,y,'l')
    for x,y in((13,11),(12,11),(10,14),(9,14),(7,17),(7,16)): g.px(x,y,'q')
    for x,y,k in((6,20,'s'),(7,21,'r'),(12,22,'s'),(12,23,'r'),(13,25,'r'),(5,14,'t'),(20,30,'s'),(24,27,'s'),(25,14,'t'),(3,20,'r'),(8,12,'q'),(9,21,'n')): g.px(x,y,k)
    g.rows(25,29,['..mn..','mnpom.','lmnnml']) # a broken-off piece of the lip on the floor
    return g.out([(4,26,20,4),(9,30,20,2)],hit=HIT_BELL)

def firewood():
    """Logs lying across, piled roughly: bark along the length, a pale round cut end; two are split and show their pale inside."""
    g=Grid()
    def log(x,y,n,end,h=6,dip=0,split=0,seed=0):
        rnd=random.Random(seed)
        L=dict(zip(range(h),['wwvvuu','www vvu'.replace(' ',''),'wwvvvuu'][min(2,h-5)]))
        for i in range(n):
            yy=y+(dip*i)//n
            for k in range(h):
                c='x' if k==0 and rnd.random()<.7 else 'w' if k<h*.4 else 'v' if k<h*.75 else 'u'
                if split and k<h-2: c='Z' if k==0 else 'z' if k==1 else 'y'
                q=(i+k*5+seed*3)%(9+k)                                                          # grain and furrows run along the log
                if split and 0<k<h-2 and q<4: c='y' if k==1 else 'x'
                if not split and 0<k<h-1 and q<4: c='u' if k>1 else 'v'
                g.px(x+i,yy+k,c)
            if not split and i>2 and rnd.random()<.06:
                for k in range(1,h-1): g.px(x+i,yy+k,'u')
        ey=y+(dip if end>0 else 0);ex=x+n-3 if end>0 else x-1
        E=['.vyv.','vzZyv','vZxzv','vzyxv','vyzyv','.vvu.'] if not split else ['zZZz.','zyzyv','yzyxv','.yxvv','..vu.','.....']
        if h==5 and not split: E=['.vyv.','vzZyv','vZxyv','vyzyv','.vvu.']
        if end<0 and split: E=['.zZZz','vyzyz','vxyzy','vvxy.','.uv..','.....']
        for j,r in enumerate(E):
            for i,c in enumerate(r):
                if c!='.': g.px(ex+i,ey+j,c)
        if h==5 or 1:
            for i in range(n):                                  # a dark line where it rests on the next one
                yy=y+(dip*i)//n+h
                if g.get(x+i,yy) not in '.': g.px(x+i,yy,'u')
    log(8,-7,14,-1,5,1,0,1)
    log(5,-3,19,1,5,1,1,2);
    log(3,1,14,-1,6,0,0,3);log(17,3,12,1,6,0,0,4)
    log(1,8,19,-1,6,0,1,5);log(18,8,12,1,6,1,0,6)
    hit=[]                                                      # solid row by row, gaps filled; the crumbs below never block
    for y in range(-7,14):
        xs=[x for (x,q) in g.g if q==y]
        if xs: hit.append([min(xs),y,max(xs)-min(xs)+1,1])
    for x,y in((4,15),(14,15),(19,16),(24,16)): g.px(x,y,'x')
    return g.out([(0,14,33,2),(29,8,4,6)],hit=hit)

def shovel():
    g=Grid()
    for i in range(16): x=9+i//6;y=3-i;g.px(x,y,'y' if i%5 else 'z');g.px(x+1,y,'v')                    # the handle leans
    g.rows(9,-15,['zyyyyv','vw..vu','.vwwu.','..yv..'])                                                # its D grip
    g.rows(5,4,['....ki...','.kkkkjji.','kkjjjjiih','kjijjjiih','kjijjijhh','jjjjiiihg'])                # the wide scoop, driven into the heap
    g.rows(0,8,['...HI.....IH....','..HJIH.HJHIIH...','.HIIHGIJIHGHIG..','GIJHGHIIHG5GHIG.','HIHGGHHG4GHIJHGG','GHGGGHGGHHGHHGGG','.GHHGGHHGHHGHGG.'])                                                             # clinker, a last hot spot
    return g.out([(1,13,15,2),(12,9,4,3)])

GW,GH=32,25
def gate():
    rnd=random.Random(3);g=[['.']*GW for _ in range(GH)]
    def px(x,y,c):
        if 0<=x<GW and 0<=y<GH: g[y][x]=c
    def put(x,y,R):
        for j,t in enumerate(R):
            for i,c in enumerate(t):
                if c!='.': px(x+i,y+j,c)
    for x in(5,11,18,24):                                # square bars, then a cut point, heat-coloured
        for y in range(GH-4): px(x,y,'j');px(x+1,y,'i');px(x+2,y,'g')
        for y,t in((GH-6,'RQh'),(GH-5,'QPh'),(GH-4,'QPg'),(GH-3,'PPg'),(GH-2,'.Pg'),(GH-1,'.g.')): put(x,y,[t])
    for x in(0,29):                                      # posts
        for y in range(GH-1): px(x,y,'j');px(x+1,y,'i');px(x+2,y,'g')
        put(x,GH-1,['ggg'])
    for y0 in(3,16):                                     # crossbars
        for x in range(GW): px(x,y0,'k' if y0==3 and x%9 else 'j');px(x,y0+1,'i');px(x,y0+2,'g')
        for x in(1,6,25,30): put(x,y0,['k','h'])
    put(9,5,['gggggggggggggg','gjjjjjjjjjjjig','gjkhhhhhhhhkhg','gjhhhhqpnhhhhg','gjhhhqponnhhhg','gjhhhqponmhhhg','gjhhhqponmhhhg','gjhhqppoonmhhg','gjhqppooonnmhg','gjhhhhhmnhhhhg','gjkhhhhhhhhkhg','gihhhhhhhhhhhg','gggggggggggggg'][:13]) # the plate and its bell
    put(3,6,['j.','i.','.j','.i','j.','i.','.j']);put(27,6,['.j','.i','j.','i.'])      # broken chain hanging from the upper bar
    for _ in range(20):                                  # soot, thick at the top, in short runs
        x=rnd.randrange(GW);y=int(GH*rnd.random()**1.8)
        for k in range(rnd.randint(1,3)):
            if y+k<GH and g[y+k][x] in 'kji': px(x,y+k,{'k':'i','j':'h','i':'h'}[g[y+k][x]])
    R=[''.join(r) for r in g];used=set(''.join(R))
    P={**PAL,'k':'#a9a7b0','j':'#7c7a86','i':'#4a4954','h':'#2e2e37','P':'#4a5f9a','Q':'#7f649c','R':'#a88a66'} # a step lighter: it stands in the room's darkest spot
    return dict(pal={c:v for c,v in P.items() if c in used},w=GW,h=GH,rows=R)

def embers(m):
    """4 pictures of the pit's coals breathing: a few coals a tone hotter or cooler, drawn over the still picture."""
    rnd=random.Random(9);hot='54321';S=[(x+m['ox'],y+m['oy'],c) for y,r in enumerate(m['rows']) for x,c in enumerate(r) if c in '5432' and x+m['ox']<31]
    F=[]
    for f in range(4):
        F.append([[x,y,PAL[hot[max(0,min(4,hot.index(c)+rnd.choice((1,1,-1))))]]] for x,y,c in S if rnd.random()<.28])
    return F
def main():
    P={'fd_mould':mould(),'fd_bell':bell(),'fd_wood':firewood(),'fd_shovel':shovel()};P['fd_mould']['ember']=embers(P['fd_mould']);G=gate();J=lambda o:json.dumps(o,separators=(',',':'))
    with open(os.path.join(ROOT,'js/data/d1p_foundry.js'),'w') as f:
        f.write("// D1PASS props (Art 1 DRAFT, Dec 23): the foundry: iron gate, bell mould, fallen bell, firewood, shovel, as pixel pictures (numbers only; written by tools/d1props/foundry.py).\n"
          "// D1SET[name] = {pal, rows, ox, oy, sh:[[x,y,w,h]...] soft shadows}; D1USE[kind or 'kind:opt'] = the names it picks from; D1ALL = kinds that change in every area.\n"
          "// hit = the exact solid shape when it isn't the picture itself; ember = 4 pictures of the pit's coals [x,y,colour], drawn live (d1Embers).\n")
        for k,v in P.items(): f.write("D1SET.%s=%s;\n"%(k,J(v)))
        f.write("D1USE.bell_mold=['fd_mould'];D1USE.fallen_bell=['fd_bell'];D1USE.firewood=['fd_wood'];D1USE.shovel=['fd_shovel'];\nconst D1FOUNDRY_GATE=%s;\n"%J(G))
    for k,v in list(P.items())+[('gate',G)]: print(k,len(v['rows'][0]),'x',len(v['rows']),v.get('ox'),v.get('oy'))
    if len(sys.argv)>1:
        from PIL import Image
        im=Image.new('RGB',(200,100),'#23252e')
        def pic(v,X,Y):
            for y,r in enumerate(v['rows']):
                for x,c in enumerate(r):
                    if c!='.': im.putpixel((X+x,Y+y),tuple(int(v['pal'][c][i:i+2],16) for i in(1,3,5)))
        pic(P['fd_mould'],4,8);pic(P['fd_bell'],82,8);pic(P['fd_wood'],125,6);pic(P['fd_shovel'],168,6);pic(G,10,55)
        im.paste((120,100,140),(70,60,85,78));im.resize((1200,600),0).save(sys.argv[1])
main()
