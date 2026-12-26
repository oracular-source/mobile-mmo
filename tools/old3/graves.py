"""OLD3 graves (Art 1 DRAFT, Dec 24): the graveyard's last code-drawn, black-lined things as pixel pictures at true size.
  python3 tools/old3/graves.py [sheet.png]   -> js/data/o3_graves.js (and a 6x sheet on night grass)
Props: angel, fresh_dig (and the old open grave), pine_box, barrow, flowers, torch. Tiles: headstones, the dug grave, the iron fence, its
broken gaps, the panel in the creek, the gate posts and the open leaf. Coordinates are pixels from the tile corner; light from the top left.

RECIPE. Edges are the darkest shade of the thing's own stuff (stone plum, iron blue-plum, wood and earth red-brown), never black.
 A dug hole reads by its far wall: turf hanging over the cut, dark topsoil, pale clay with a stone, straight spade slices down it, then the
 dark. Half dug = a lit shelf at one end still at knee depth, with the spade's crescents in it. A heap = overlapping round lumps, lit top left.
 A fence seen end on = a line of spearheads, one every 8 px, their shadows falling to the right.
 The corner's story: he has half the grave open, turves stacked to go back, the barrow loaded, and the box waits on two poles with its ropes
 under it; he has stopped to cut the name in the cross (chisel, shavings) and hasn't started."""
import json,math,os,random,sys
ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PAL={'a':'#1e161a','b':'#31241f','c':'#473427','d':'#62492f','e':'#80633f','f':'#a38655',   # earth
 'z':'#100c12','y':'#181217',                                                             # the dark down the hole
 'k':'#2a2534','l':'#3f3a4a','m':'#575262','n':'#736e7c','o':'#928d98','p':'#b5b0b6',     # stone
 'g':'#2b3823','h':'#41552f','i':'#5f7840',                                               # moss, turf
 'A':'#33231c','B':'#523826','C':'#755235','D':'#977046','E':'#b98f5c','F':'#d6b37d',     # fresh pine
 'G':'#281c1a','H':'#432e24','I':'#624532','J':'#835f42','K':'#a98359',                   # old wood
 'q':'#1f1c2a','r':'#343044','s':'#504b62','t':'#736e86','u':'#a09bac','R':'#5e3526','S':'#87502f', # iron, rust
 'L':'#5c4a34','M':'#8c7450','N':'#b89e70',                                               # rope, roots
 'W':'#e6dcc0','V':'#b8ab8c','U':'#7d7262','P':'#ddd8e6','Q':'#a199b8','X':'#7f5068','Y':'#b98296','O':'#d0b050', # wax, petals
 'T':'#34492c','x':'#54703f','v':'#5f5088','w':'#8f7ec0','j':'#6b5236',                   # stems, ribbon, last month's bunch
 '0':'#241c20','1':'#a8481c','5':'#22404e','6':'#1a2430'}                                 # pitch, embers, water
SET={};USE={}

class G:
    def __init__(s): s.g={}
    def px(s,x,y,c): s.g[(x,y)]=c
    def get(s,x,y): return s.g.get((x,y),'.')
    def rm(s,x,y): s.g.pop((x,y),None)
    def put(s,x,y,rows):
        for j,r in enumerate(rows):
            for i,c in enumerate(r):
                if c not in '. ': s.g[(x+i,y+j)]=c
    def run(s,x,y,w,h,c):
        for j in range(h):
            for i in range(w): s.px(x+i,y+j,c)
    def line(s,x0,y0,x1,y1,c):
        n=max(abs(x1-x0),abs(y1-y0),1)
        for i in range(n+1): s.px(round(x0+(x1-x0)*i/n),round(y0+(y1-y0)*i/n),c)
    def save(s,name,sh=(),floor=()):
        xs=[x for x,_ in s.g];ys=[y for _,y in s.g];x0,y0=min(xs),min(ys)
        rows=[''.join(s.get(x,y) for x in range(x0,max(xs)+1)) for y in range(y0,max(ys)+1)]
        d=dict(rows=rows,ox=x0,oy=y0)
        if sh: d['sh']=[list(q) for q in sh]
        if floor: d['floor']=[list(q) for q in floor]
        SET['o3_'+name]=d

# ---- dug earth ----
def pit(g,x0,y0,w,h,seed,shelf=0,old=False,wall=5):
    """A hole cut in turf: x0..x0+w-1, y0 (the cut edge) .. y0+h-1 (the near lip). Every edge wanders a pixel, or it reads as a crate."""
    r=random.Random(seed);x1=x0+w-1;y1=y0+h-1
    def walk(n,lo,hi,p): # a line that steps now and then
        v=r.randint(lo,hi);o=[]
        for _ in range(n):
            if r.random()<p: v=max(lo,min(hi,v+r.choice((-1,1))))
            o.append(v)
        return o
    top=walk(w,0,1,.3);bot=walk(w,0,1,.2);lf=[2,1,0,0]+walk(h,0,1,.4);rt=[2,1,0,0]+walk(h,0,1,.4)
    if h<11: lf[0]=rt[0]=1
    slices=set();x=x0+3
    while x<x1: slices.add(x);x+=r.randint(3,6)                                  # the spade's straight slices, never evenly spaced
    clay=walk(w,0,1,.25);bed=walk(w,0,1,.35);edge=walk(h+2,-1,1,.7)
    for x in range(x0,x1+1):
        i=x-x0;ty,by=y0+top[i],y1-bot[i]
        for y in range(ty,by+1):
            j=y-y0;endj=y1-y
            if i<max(lf[j],2-endj) or x1-x<max(rt[j],2-endj): continue
            d=y-ty;sl=x in slices;on=shelf and i<shelf+edge[j]
            if d==0: c='e' if r.random()<.6 else 'd'
            elif d==1: c='c' if not sl else 'b'
            elif on: c='b' if d==3 else 'c' if d==2 else 'd'                     # the shelf, still only knee deep
            elif d<=2+clay[i]: c='d' if not sl else 'c'
            elif d<wall+bed[i]: c='c' if not sl or d>3 else 'b'
            elif d==wall+bed[i]: c='b'
            elif d==wall+bed[i]+1: c='a'
            else: c='z'
            if shelf and not on and i<shelf+2+edge[j] and d>2: c='a' if d>4 else 'b' # the step down
            g.px(x,y,c)
        c=r.choice('ddecd');g.px(x,by,c) if g.get(x,by)!='.' else None              # the near lip, crumbling
        if r.random()<.3 and g.get(x,by-1)in'zya': g.px(x,by-1,'b')
    for y in range(y0+2,y1-1): # side walls: the left one in shade, the right one catching a little light
        row=[x for x in range(x0,x1+1) if g.get(x,y)!='.']
        g.px(row[0],y,'b');g.px(row[-1],y,'d' if y<y0+wall else 'c');g.px(row[-2],y,'c') if y<y0+wall else None
    for x in range(x0+1,x1): # turf hanging over the far edge
        q=r.random();ty=y0+top[x-x0]
        if q<(.8 if old else .55): g.px(x,ty-1,'h' if q<.3 else 'g')
        if q<(.45 if old else .18): g.px(x,ty,'g' if q>.1 else 'i')
        if old and q<.12: g.px(x,ty+1,'g')
def mound(g,lumps,seed,base,ramp='abcdef',skip=None):
    """Heap of dug earth: round lumps [cx,cy,rx,ry,height] that end flat on row base; each pixel shaded by the slope it lies on."""
    r=random.Random(seed);xs=range(int(min(l[0]-l[2] for l in lumps))-1,int(max(l[0]+l[2] for l in lumps))+2);ys=range(int(min(l[1]-l[3] for l in lumps))-1,base+1)
    def z(x,y): return max([l[4]*math.sqrt(max(0,1-((x-l[0])/l[2])**2-((y-l[1])/l[3])**2)) for l in lumps])
    inside={(x,y) for x in xs for y in ys if z(x,y)>0}
    for x,y in sorted(inside):
        dx=z(x+1,y)-z(x-1,y);dy=z(x,y+1)-z(x,y-1);L=(.62*dx+.6*dy+.75)/math.sqrt(dx*dx+dy*dy+1.6)
        v=2.35+2.3*L+r.uniform(-.38,.38);c=ramp[max(1,min(5,int(v)))]
        if (x+1,y) not in inside or (x,y+1) not in inside and x>lumps[0][0]-lumps[0][2]*.4: c=ramp[1]
        if y==base: c=ramp[0] if r.random()<.5 else ramp[1]
        g.px(x,y,c)
def clods(g,pts):
    for x,y in pts: g.px(x,y,'f');g.px(x+1,y,'d');g.px(x,y+1,'b');g.px(x+1,y+1,'b')
def spade(g,x,y): # stuck in at a lean; x,y = where the shoulders meet the earth
    for i in range(13): g.px(x+3+(i+2)//5,y-3-i,'K' if i%6 else 'J');g.px(x+4+(i+2)//5,y-3-i,'H')
    g.put(x+3,y-18,['JKKKKJ','GH..HG','.GHJG.'])
    g.put(x+1,y-3,['.suts.','tuutts','tuttsr','sttssr'])

def dig():
    g=G();pit(g,2,2,28,13,4,shelf=10,wall=4)
    for x,y in((5,7),(9,8),(6,10)): g.put(x,y,['.bb.','b.eb','.e..'] if x==5 else ['bb.','.eb']) # the crescents his blade left in the shelf
    g.put(18,4,['no','ml']);g.put(23,4,['M','L','M','L']) # a stone and a cut root in the far wall
    mound(g,[(40,10,9,8.5,8),(36,13,6,4,4),(45,13,5,4,4)],7,15)
    clods(g,[(36,9),(43,11),(39,12)]);g.put(44,8,['no','lk']);g.put(34,11,['NMM','..LM'])
    spade(g,37,3)
    for x,y in((37,4),(38,4),(40,4),(41,4),(42,4),(39,5)): g.px(x,y,'e' if x%2 else 'f')
    turf=['..ihihiih...','.higihghihg.','.ccdcbccdcb.','.ihihghihgg.','hghihgihghig','bcdccbcdccba','.babbababba.'] # turves cut off the top, stacked to go back on
    g.save('fresh_dig',sh=[(33,15,17,2),(1,21,14,2)],floor=[(1,15+j,t) for j,t in enumerate(turf)]+
      [(-1,3,'dc'),(0,12,'c'),(15,15,'dc.d'),(23,14,'ce'),(27,15,'dcc.d'),(12,-1,'dc'),(30,0,'cd'),(50,12,'dc'),(52,15,'c'),(48,17,'cd'),(20,14,'d')])
    USE['graveyard/fresh_dig']=['o3_fresh_dig']
    # the old one up the path: nobody digs here; something has climbed out
    g=G();pit(g,2,2,28,13,11,old=True,wall=4)
    for x,n in((7,4),(8,2),(15,5),(23,3)): # roots hanging out of the far wall
        for i in range(n): g.px(x+(i>2),3+i,'M' if i<2 else 'L')
    g.put(18,4,['no','ml']);g.put(8,6,['EED....','DDDC...','BCDDC..','.BCDDC.','..BCDDC','...BCCB']) # the split lid, one board end up out of the dark
    for x,n in((14,3),(16,4),(18,4),(20,3)): # finger marks raked through the near lip
        for i in range(n): g.px(x,11+i,'a' if i<3 else 'b')
        g.px(x+1,13,'f')
    mound(g,[(40,10,8.5,7.5,6),(36,13,6,3.5,3),(45,13,4.5,3.5,3)],3,15,'abbcde')
    for x,y in((36,5),(37,4),(38,3),(39,4),(41,3),(42,4),(44,6),(33,11),(35,9),(47,11),(40,7),(38,10),(43,10)): g.px(x,y,'h');g.px(x,y+1,'g') # grass has taken it
    g.put(44,9,['no','lk'])
    g.save('old_dig',sh=[(33,15,17,2)],floor=[(14,15,'b.b.b.b'),(15,16,'b.b.c'),(17,17,'b.d'),(4,15,'dc'),(25,15,'cd'),(0,6,'c'),(12,-1,'g.h')])
    USE['graveyard/fresh_dig:old']=['o3_old_dig']
    # one tile: the open grave in the rows
    g=G()
    g.put(3,0,['..kkkk..','.koonnk.','kohonnmk','kohlnnmk','konllnmk','konlnnmk','konnnnlk'])
    mound(g,[(14,12.5,4,5.2,5),(16,14.2,2.4,2.2,2)],9,15)
    g.put(0,6,['.ehdeedhde..','ddcdccdccdd.','cdddcdoddbd.','bccbccbccac.','bazzzzzzzab.','bzzzzzzzzzb.','bzzzzzzzzzb.','bazzzzzzzac.','cdazzzzzadc.','.cdeddcedd..'])
    g.save('dug_grave',sh=[(10,16,8,1)],floor=[(-1,14,'dc'),(0,5,'c'),(18,13,'d')])

def box():
    g=G()
    for x in(6,22): g.put(x,12,['JIG','JIG','JIG','KJG','GGG']) # the two poles it waits on
    ins=lambda x:(9-x+1)//2 if x<9 else (x-9)//6
    for x in range(1,31):
        i=ins(x);t,b=i,12-i
        for y in range(t,b):
            f=(y-t)/(b-t);g.px(x,y,'D')
        g.px(x,t,'E');g.px(x,b,'E' if x%6 else 'D');g.px(x,b+1,'B');g.px(x,b+2,'B' if x%11 else 'A');g.px(x,b+3,'A')
        s1=t+round((b-t)*.36);s2=t+round((b-t)*.68);g.px(x,s1,'C');g.px(x,s2,'C')
    for y in range(3,14): 
        if g.get(1,y)!='.': g.px(1,y,'E' if y<8 else 'B')
    for y in range(4,12): g.px(30,y,'C' if y<9 else 'A')
    for x,y in((4,5),(4,8),(9,1),(9,11),(28,4),(28,8)): g.px(x,y,'r')
    # the bare cross, laid ready on the lid, its shadow under it: pale new wood on the darker boards
    g.run(12,6,14,2,'B');g.run(17,4,2,7,'B')
    g.run(11,5,14,2,'F');g.run(11,6,14,1,'E');g.run(15,2,2,8,'F');g.run(16,2,1,8,'E');g.px(15,5,'F');g.px(16,5,'F');g.px(16,9,'D')
    g.put(20,9,['ttuKJ']) # his chisel, and the first shavings: he is about to cut the name
    for x,y in((19,8),(22,3),(27,6)): g.px(x,y,'F')
    g.save('pine_box',sh=[(3,15,29,2)],floor=[(4,13,'....MN'),(2,14,'..NML'),(1,15,'.NL'),(1,16,'.MNMN'),(3,17,'LLLMN'),(7,18,'L'),(25,14,'NM'),(26,15,'.NM'),(26,16,'.LMN'),(25,17,'NNM'),(24,18,'ML')])
    USE['graveyard/pine_box']=['o3_pine_box']

def barrow():
    g=G()
    mound(g,[(8,4,6,5,4),(11,4,4,3.5,3)],2,4);clods(g,[(6,1),(10,2)])
    g.put(-1,-1,[
     '...................',
     '...................',
     '...................',
     '...................',
     '...JKKKKKKKKKKKKJ..',
     '...HJJJIJJJJJIJJH..',
     '....IJJIJJJJJIJI...',
     '....HIIHIIIIIHIH.KJ',
     '.GHHGHHGHHHHHGKKJIG',
     'GJKKHGJKKKKKKJJIHG.',
     'HKGIGHGHHHHHHHHG...',
     'JKIsIHG...GJIG.....',
     'HJGIGHG...GJIG.....',
     'HJIIHHG....JIG.....',
     '.GHHGG.....JIG.....',
     '..GGG.....GHHGG....'])
    g.px(5,6,'t');g.px(13,6,'t') # nail heads
    g.save('barrow',sh=[(1,14,15,2)],floor=[(-3,13,'cd'),(-4,15,'c.dc'),(6,15,'cc.c'),(17,15,'ccc.cc.c'),(17,12,'d')])
    USE['graveyard/barrow']=['o3_barrow']

def flowers():
    g=G()
    g.put(0,-3,[
     '..PP..Y...',
     '.PPQPYYX..',
     'PPOPPPXPP.',
     '.PQPOPPOPQ',
     '..TPPQTPQ.',
     '..xTQTxT..',
     '...xTxT...',
     '....wwv...',
     '...wvTxv..',
     '..v..xTT..',
     '.....x.T..'])
    g.put(10,2,['..0..','.WWV.','.WWV.','.WVV.','WWVVU','UVVUU']) # wick on row 2, where the live flame stands
    g.save('flowers',sh=[(1,7,9,1),(10,8,6,1)],floor=[(-5,4,'j.jL'),(-4,5,'jLj'),(-4,6,'.jMj'),(-2,7,'jjL'),(14,9,'U')])
    USE['graveyard/flowers']=['o3_flowers']

def torch():
    g=G()
    g.put(3,-8,[
     '..t....s..',
     '..s.11.r..',
     '..s0110r..',
     '..tuuttr..',
     '..s0100r..',
     '..ts00sr..',
     '...uttr...',
     '...qrrq...',
     '...KJIG...',
     '...K0IG...',
     '...K0IH...',
     '...KJ0G...',
     '...KJIG...',
     '..NNMMLL..',
     '..LNNMML..',
     '...LLLL...',
     '...KJIG...',
     '...KKIG...',
     '...KIIG...',
     '...KJIG...',
     '..oKJIG...',
     '.onmJIHnm.',
     'onmmkGknml',
     '.lkkhklkk.'])
    g.save('torch',sh=[(4,15,11,2)],floor=[(1,15,'h'),(14,14,'h'),(15,15,'g')])
    USE['graveyard/torch']=['o3_torch']

def statue():
    g=G()
    g.put(-2,-15,[
     '..o...............',
     '.po...............',
     '.pno.....oo.......',
     'opno....opnl......',
     'onpno..opponl.....',
     'opnpnk.onkkml.....',
     'onpnnk.onlkml.....',
     'opnpnmk.nnml......',
     'nopnpnkoponmk.n...',
     'opnonnkpponmlknl..',
     'monpnmkonpnmlknnl.',
     'npnonmkopnomlknmnk',
     'monpnlkopppmlkmnlk',
     '.nonnlkmoppllkmlk.',
     '.monmlkonmnmlkmlk.',
     '..nomkkonnnmlkl...',
     '..monlkponmmlkk...',
     '...nmkkonnmmlk....',
     '...mlkkonomnlk....',
     '....kk.ponmnlk....',
     '.......onomnll....',
     '......oonomnmlk...',
     '......pnonmnmlk...',
     '.....oonnomnnmlk..',
     '.....mlnmlnmlmkk..',
     '...ooooooonnnnnnm.',
     '...nnnnmmmmmmmmlk.',
     '...klllllllllkkkk.',
     '....nnmlmlmmlmlk..',
     '....nmmllmmlmmlk..'])
    g.put(0,15,['.ihimmhimmmllkk.'])
    for x,y in((-1,-6),(0,-7),(3,10),(4,10),(10,10)): g.px(x,y,'i')
    for x,y in((0,-5),(1,-5),(3,11),(4,11),(5,11),(6,6)): g.px(x,y,'h')
    for y in range(-8,4): # two lines of soot the rain has drawn from its eyes
        if y not in(-4,-3,0): g.px(8,y,'m')
    g.save('statue',sh=[(2,14,16,3)],floor=[(16,13,'.op'),(15,14,'onpn'),(15,15,'.nmml'),(-1,15,'h'),(0,16,'g.h')])
    USE['graveyard/statue']=['o3_statue']

# ---- the iron fence ----
def bar(g,x,y0,y1,lean=0):
    g.run(x,y0+2,1,y1-y0-1,'t');g.run(x+1,y0+2,1,y1-y0-1,'q')
    for y in range(y0+6,y1+1): g.px(x,y,'s')
    g.px(x+lean,y0-1,'u');g.put(x+lean,y0,['ut','ts'])
def rails(g,x0,x1,dip=lambda x:0):
    for x in range(x0,x1):
        d=dip(x);g.px(x,5+d,'t');g.px(x,6+d,'q');g.px(x,10,'s');g.px(x,11,'q')
def hpanel(name,xs=(2,7,12),x0=0,x1=16,kind=''):
    g=G();rails(g,x0,x1,(lambda x:1 if 4<x<11 else 0) if kind=='sag' else lambda x:0)
    for x in xs:
        if kind=='gone' and x==7: g.px(7,5,'r');g.px(8,10,'r');continue
        if kind=='snap' and x==12: g.run(12,9,1,5,'s');g.run(13,8,1,6,'q');g.px(13,7,'u');continue
        if kind=='bent' and x==7: g.run(7,6,1,8,'s');g.run(8,6,1,8,'q');g.put(8,2,['.tq','tq.','tq.']);g.put(10,0,['ut','.u']);continue
        bar(g,x,1,13,1 if kind=='lean' and x==12 else 0)
    if kind=='rust': g.put(3,5,['SSR','.R.','.S','.R','.S']);g.put(10,10,['SR','R.','S.'])
    if kind=='ivy': g.put(1,3,['..h.','.ih.','hih.','.hihh','ihig..','.gihih','.ihhgi','higihg','ghihigh','.hgghg'])
    fl=[(x-1,14,'g.h') for x in xs if x!=7 or kind!='gone'][:2]
    g.save(name,sh=[(x0,14,x1-x0,1)],floor=fl)
def fence():
    for k in('','lean','bent','snap','gone','sag','rust','ivy'): hpanel('fh'+('_'+k if k else ''),kind=k)
    hpanel('fh_l',(2,),0,7);hpanel('fh_r',(12,),9,16)
    def vert(name,y0,y1,kind=''): # end on (OLD4: a line of spearheads read as a thread): the top rail runs up at x 4-5, the foot rail at
        g=G();sh=[]               # x 10-11, and each bar slants down from its spearhead to the foot rail, so grass shows between them
        for y in range(y0,y1): g.px(10,y,'s');g.px(11,y,'q')
        for b in(-8,0,8):
            l=1 if kind=='lean' and b==8 else 0
            for j,(x,c) in enumerate([(6,'t'),(7,'t'),(8,'t'),(9,'t'),(10,'u')]):
                if y0<=b+3+j<y1: g.px(x,b+3+j,c)
        for y in range(y0,y1): g.px(4,y,'t');g.px(5,y,'q')
        for b in(0,8):
            l=1 if kind=='lean' and b==8 else 0
            for j,row in enumerate(['..u..','.uut.','uutts','.uts.','.tsq.']):
                for i,c in enumerate(row):
                    if c!='.' and y0<=b+j<y1: g.px(3+i+l,b+j,c)
            if y0<=b+5<y1: sh+=[(12,b+7,2,1)]
        if kind=='rust': g.put(5,5,['S','S','R','R']);g.put(9,11,['SR','.S','.R'])
        if kind=='ivy': g.put(4,2,['.hi....','ihgh.i.','.hihhih','hig.hig','.ihhihh','.hg..hg'])
        g.save(name,sh=sh)
    for k in('','rust','lean','ivy'): vert('fv'+('_'+k if k else ''),0,16,k)
    vert('fv_up',0,12);vert('fv_dn',5,16)
    for i in(0,1): # the thick post: every corner and end
        g=G();g.put(4,-2,['...uu...','..uuts..','..qrrq..','.uuutts.','..tsrq..','..tsrq..','..tsrq..','..tsrq..','.uuttsr.','..qrrq..','..tsrq..','..tsrq..','..tsrq..','..tsrq..','.ooonml.','onnnmmlk','nmmmmllk','.klklkk.'])
        if i: g.put(5,12,['hi']);g.put(4,13,['ihih','.hg']);g.px(6,3,'S');g.px(6,4,'S');g.px(7,5,'R')
        g.save('fpost%d'%i,sh=[(5,15,9,1)])
    # in the creek: the same bars standing in the stream
    g=G();g.put(0,0,[]) 
    v=SET['o3_fv'];g.put(v['ox'],v['oy'],v['rows'])
    for y in(2,7,12): g.put(0,y,['5555']);g.put(12,y+1,['555'])
    g.save('fw_v');g=G();rails(g,0,16)
    for x in(2,7,12): bar(g,x,1,12);g.put(x-1,13,['5555'])
    g.save('fw_h')
    # gaps: what still stands, and the panel where it fell
    g=G();g.put(0,5,['tt','qq']);g.put(0,10,['sss','qqq']);g.put(2,7,['u','tq','sq','sq','sq','sq','sq']);g.save('fg_l')
    g=G();g.put(14,5,['tt','qq']);g.put(13,10,['sss','qqq']);g.put(12,8,['.u','tq','sq','sq','sq','sq']);g.save('fg_r')
    g=G()
    for x in(2,6,14): g.run(x,13,1,10,'s');g.run(x+1,13,1,9,'q');g.px(x,22,'u');g.px(x,23,'t')
    for y in(14,19): g.run(0,y,16,1,'t');g.run(0,y+1,16,1,'q');g.run(3,y,3,1,'S' if y==19 else 'u')
    g.line(10,19,10,15,'s');g.line(11,14,11,12,'t');g.line(12,11,12,10,'t');g.px(13,9,'u') # one bar bent up off the grass
    g.save('fg_panel',sh=[(1,21,16,1)],floor=[(4,17,'g.h'),(8,22,'h'),(11,17,'h.g')])
    g=G();g.put(3,14,['tttttttuu','.qqqqqqqq']);g.save('fg_bar',sh=[(4,16,8,1)])
    v=SET['o3_fv']['rows']
    g=G();g.put(4,0,['tq','tq','tq','.t']);g.put(10,0,['sq','sq','sq','sq','tq','.s']);g.save('fg_up')
    g=G();g.put(4,10,['u.','tq','tq','tq','tq','tq']);g.put(10,11,['t.','sq','sq','sq','sq']);g.save('fg_dn')
    g=G()
    for x in(-2,3): g.run(x,-1,1,16,'t');g.run(x+1,-1,1,16,'q')
    for y in(1,11): g.run(-7,y,13,1,'s');g.run(-7,y+1,13,1,'q');g.put(-9,y,['ut'])
    g.run(-4,6,9,1,'s');g.run(-4,7,9,1,'q');g.put(-7,3,['u..','.t.','..t']);g.run(-2,7,1,4,'S')
    g.save('fg_vpanel',sh=[(-6,15,12,1)],floor=[(0,4,'h.g'),(-6,9,'g'),(1,9,'g')])
    g=G();g.put(-5,7,['uuttttttss','..qqqqqqqq']);g.save('fg_vbar',sh=[(-4,9,10,1)])
    # the panel lying in the creek, askew
    g=G()
    for i in range(-1,15): y=3+i//3;g.px(i,y,'t');g.px(i,y+1,'q')
    for i,x in enumerate((0,4,8,12)):
        t=4+x//3;n=3 if i==2 else 7
        g.run(x,t,1,n,'s');g.run(x+1,t,1,n-1,'q')
        if i!=2: g.put(x,t+n,['u'])
    for i in range(10): g.px(i,10+i//3,'6')
    for x,y,w in((-2,8,3),(5,10,3),(9,13,5),(2,14,3)): g.run(x,y,w,1,'5')
    g.save('fsunk')

def gate():
    g=G();g.put(-1,-3,[
     '....oo....',
     '...ponl...',
     '..ooonml..',
     '.poonnnmm.',
     'poonnnmmml',
     '.klllllkk.',
     '.onnmmlmk.',
     '.nmmmkmlk.',
     '.kllkkkkk.',
     '.nnkonmmk.',
     '.nmknmmlk.',
     '.kkkkllkk.',
     '.onnmmknk.',
     '.nmmmlkmk.',
     '.hmllhkkk.',
     '.ihihmhlk.',
     'hgihghlkk.'])
    g.save('gpost',sh=[(1,13,10,2)])
    g=G() # the open leaf, folded back: three bars, each a pixel nearer
    for i,x in enumerate((6,8,10)):
        g.run(x,-3+i,1,11,'t' if i else 's');g.px(x,-4+i,'u');g.run(x+1,-1+i,1,9,'q')
    for y in(0,5): g.put(6,y,['tt...','..tt.','....t'])
    g.save('gleaf',sh=[(7,9,6,1)])

# ---- the headstones (shapes approved Dec 18, "headstones look fantastic"): only their black edge goes ----
HS_C={'h':'o','s':'n','d':'m','D':'l','m':'h','M':'i','l':'V','g':'g','e':'b','E':'c'}
def stones():
    src=open(os.path.join(ROOT,'js/area.js')).read();a=src.index('const HS_GRIDS=[');b=src.index(']];',a)
    rows=[l.split("'")[1] for l in src[a:b].split('\n') if l.strip().startswith("'")]
    for k in range(4):
        G0=rows[k*16:k*16+16];at=lambda x,y:G0[y][x] if 0<=x<16 and 0<=y<16 else '.'
        out=[]
        for y in range(16):
            s=''
            for x in range(16):
                c=G0[y][x]
                if c=='k':
                    n=[at(x+i,y+j) for i in(-1,0,1) for j in(-1,0,1)]
                    earth=sum(q in 'eEg' for q in n);stone=sum(q in 'hsdDl' for q in n);moss=sum(q in 'mM' for q in n)
                    c='1' if earth>stone else '2' if moss>1 and moss>=stone else '3' if at(x+1,y) in 'hM' or at(x,y+1) in 'hM' else '4'
                s+=c
            out.append(s)
        HS.append(out)
HS=[]

JS='''
// The tiles (js/area.js calls these with ?old3=1). They pick by the same dice as the old drawings, so every stone, bend and gap stays where it was.
const O3HS=%s,O3HC={h:'#9a93a0',s:'#6b6470',d:'#4d4752',D:'#3a3343',m:'#4d6640',M:'#6a8a50',l:'#a8a48a',g:'#3e5434',e:'#3b3128',E:'#4e4132',1:'#231b1a',2:'#263320',3:'#373244',4:'#25212f'};
function o3Pic(R,X,Y,n){const t=D1SET['o3_'+n];(t.sh||[]).forEach(s=>R(X+s[0],Y+s[1],s[2],s[3],'rgba(0,0,0,0.3)'));
  const put=(r,x,y)=>{for(let i=0;i<r.length;i++)if(r[i]!=='.')R(x+i,y,1,1,t.pal[r[i]])};
  if(t.floor)loose(()=>t.floor.forEach(f=>put(f[2],X+f[0],Y+f[1])));t.rows.forEach((r,y)=>put(r,X+t.ox,Y+t.oy+y))}
function o3Grave(R,bx,by,r,tx,ty){ // drawGrave with the new edge colours
  const a=ah(tx,ty,70),b=ah(tx,ty,71),c=ah(tx,ty,72),k=r<0.3?0:r<0.55?1:r<0.8?2:3,lean=k===2?(a<0.5?-1:1):(a<0.15?-1:a>0.88?1:0),jit=c<0.2?-1:c>0.8?1:0;
  R(bx+2+jit,by+15,12,1,'rgba(0,0,0,0.35)');
  O3HS[k].forEach((row,y)=>{const sh=(y<12?lean*(y<3?2:y<7?1:0):0)+jit;for(let x=0;x<16;x++){let ch=row[x];if(ch==='.'||k===2&&lean>0&&y<3&&x>=8)continue;
    if(b<0.25)ch=ch==='m'?'s':ch==='M'?'h':ch==='2'?'4':ch;if(ch==='l'&&c<0.4)ch='s';R(bx+x+sh,by+y,1,1,O3HC[ch])}});
  if(b>0.6&&k!==3)R(bx+9+(k===1?-1:0),by+4+(k===1?3:0),1,3,'#433d4a');
  if(c>0.85){R(bx+4,by+13,1,1,'#7a5a62');R(bx+6,by+13,1,1,'#8a6a4a');R(bx+5,by+12,1,1,'#4a5a3a')}}
function o3Fence(R,bx,by,l,rt,up,dn,grate,tx,ty){
  const vert=up||dn;if(grate){o3Pic(R,bx,by,vert?'fw_v':'fw_h');return}
  const h=ah(tx,ty,90),post=!(l&&rt&&!vert)&&!(up&&dn&&!l&&!rt&&ty%%5) /* OLD4: a run up the screen has a post every five tiles */,P=(n)=>o3Pic(R,bx,by,n);
  if(!post&&!vert){P(h<0.26?['fh_bent','fh_snap','fh_gone'][Math.floor(ah(tx,ty,92)*3)]:ah(tx,ty,91)<0.08?'fh_sag':ah(tx,ty,98)<0.12?'fh_ivy':ah(tx,ty,96)<0.35?'fh_rust':ah(tx,ty,95)<0.2?'fh_lean':'fh');return}
  if(!post){P(h<0.12?'fv_lean':ah(tx,ty,98)<0.12?'fv_ivy':ah(tx,ty,96)<0.3?'fv_rust':'fv');return}
  if(up)P('fv_up');if(l)P('fh_l');if(rt)P('fh_r');if(dn)P('fv_dn');P(ah(tx,ty,99)<0.5?'fpost1':'fpost0')}
function o3Gap(R,bx,by,l,rt,up,dn,hz,panel){const P=n=>o3Pic(R,bx,by,n);
  if(hz){if(l)P('fg_l');if(rt)P('fg_r');P(panel?'fg_panel':'fg_bar');return}
  if(up)P('fg_up');if(dn)P('fg_dn');P(panel?'fg_vpanel':'fg_vbar')}
'''
def main():
    dig();box();barrow();flowers();torch();statue();fence();gate();stones()
    out=['// OLD3 props, made by tools/old3/graves.py (do not hand-edit). Format: see js/data/d1p_tables.js and d1Prop in js/area.js.',"'use strict';"]
    j=lambda o:json.dumps(o,separators=(',',':'))
    out.append('const O3GPAL='+j(PAL)+';')
    for n,d in SET.items(): out.append("D1SET['%s']={pal:O3GPAL,%s};"%(n,j(d)[1:-1]))
    for k,v in USE.items(): out.append("O3USE['%s']=%s;"%(k,j(v)))
    open(os.path.join(ROOT,'js/data/o3_graves.js'),'w').write('\n'.join(out)+JS%j(HS))
    if len(sys.argv)>1: sheet(sys.argv[1])
def sheet(path):
    from PIL import Image
    W,H=230,150;im=Image.new('RGB',(W,H),'#23271c');x,y,rh=6,22,0
    for n,d in SET.items():
        w=max(len(d['rows'][0]),14)
        if x+w+8>W: x=6;y+=rh+8;rh=0
        rgb=lambda c:tuple(int(PAL[c][i:i+2],16) for i in(1,3,5))
        def put(px,py,c):
            if 0<=px<W and 0<=py<H and c!='.': im.putpixel((px,py),rgb(c))
        X,Y=x-d['ox'],y
        for f in d.get('floor',[]):
            for i,c in enumerate(f[2]): put(X+f[0]+i,Y+f[1],c)
        for j,r in enumerate(d['rows']):
            for i,c in enumerate(r): put(x+i,Y+d['oy']+j,c)
        x+=w+7;rh=max(rh,len(d['rows']))
    im.resize((W*6,H*6),0).save(path)
main()
