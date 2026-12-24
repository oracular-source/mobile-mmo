"""OLD3 (Art 1, Dec 24): the last black-outlined props of the crossroads and Town 1 as pixel pictures at true size: the plank bridge,
Old Wick's fishing kit, the frog's rock, and Town 1's paddock (fence, gate, hay, trough), hitching rail and the wizard's orb stand.
Run from the repo root: python3 tools/old3/cross.py [sheet.png] -> writes js/data/o3_cross.js (and, with a path, a sheet at 6x).
Coordinates are pixels from the object's tile corner. Light from the top left; every edge is a dark shade of its own material.

RECIPE. Bridge (32 x 37, one picture for the 2 x 2 tiles): eight boards of 4 px (lit top edge, two rows of face, a dark seam), worn pale
 where feet go down the middle, moss by the rails; a rail pole 4 px wide seen from above on posts at the old spots (js/water2.js draws
 ripples round them). Fence: split poles 3 px thick (lit top, face, dark belly) that overlap at 4 px posts with a pale cut top.
 Animals leave their mark: the top rail chewed pale, a lead rope left over it."""
import json, os, random, sys
ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PAL={
 'a':'#1f1612','b':'#33251b','c':'#4b3828','d':'#634b34','e':'#7e6143','f':'#9d7d57','F':'#c0a077',  # weathered wood, dark to cut end
 'g':'#22222b','h':'#3b3b47','i':'#5b5c69','I':'#858793',                                              # iron
 'm':'#2c3a25','n':'#435634','N':'#5d7345',                                                            # moss
 'r':'#6d5c40','s':'#93805a','S':'#b8a479',                                                            # hemp rope
 'w':'#132430','x':'#22404e','y':'#3f6877','z':'#8fb0ae',                                              # water
}
class G:
    def __init__(s): s.g={}
    def px(s,x,y,c): s.g[(x,y)]=c
    def get(s,x,y): return s.g.get((x,y),'.')
    def put(s,x,y,rows):
        for j,r in enumerate(rows):
            for i,c in enumerate(r):
                if c not in '. ': s.g[(x+i,y+j)]=c
    def out(s,pal,**k):
        xs=[x for x,_ in s.g];ys=[y for _,y in s.g];x0,y0=min(xs),min(ys)
        rows=[''.join(s.get(x,y) for x in range(x0,max(xs)+1)) for y in range(y0,max(ys)+1)]
        used=set(''.join(rows))|set(''.join(f[2] for f in k.get('floor',[])))
        return dict(pal={c:pal[c] for c in sorted(used-{'.'})},rows=rows,ox=x0,oy=y0,**k)
SET={}

# ---- the bridge ----
def bridge():
    g=G();r=random.Random(4)
    base=['d','d','c','d','d','e','d','c'] # one board (the 6th) is newer than the rest
    dn=lambda c:'abcdefF'['abcdefF'.index(c)-1]
    up=lambda c:'abcdefF'['abcdefF'.index(c)+1]
    for n,b in enumerate(base):
        y=n*4
        for x in range(4,28):
            g.px(x,y,up(b));g.px(x,y+1,b);g.px(x,y+2,b);g.px(x,y+3,'b')
        for _ in range(5): # grain
            x=r.randint(5,22);yy=y+r.choice([1,2]);c=dn(b)
            for i in range(x,min(28,x+r.randint(2,6))): g.px(i,yy,c)
        for _ in range(2): # the lit edge is nicked
            x=r.randint(5,25);g.px(x,y,b);g.px(x+1,y,b)
        lo,hi=11+r.randint(-2,1),20+r.randint(-1,2) # worn by feet and wheels
        for x in range(lo,hi):
            if r.random()<.8: g.px(x,y,up(up(b)) if b!='e' else 'F')
            if r.random()<.45: g.px(x,y+1,up(b))
        for x in(6,25): g.px(x,y+1,'a' if b!='e' else 'g') # nails
    for x in(9,10,17,18,19,23): g.px(x,11,'w')   # the creek shows through the widest seams
    for x in(13,14,21): g.px(x,23,'w')
    g.px(18,11,'x');g.px(14,23,'x')
    for x,y in((5,3),(5,4),(5,7),(6,7),(5,8),(26,15),(26,16),(25,19),(26,19),(26,20),(5,27),(6,27),(26,3),(26,4)): g.px(x,y,'n') # moss where nobody treads
    for x,y in((5,5),(26,17),(5,28)): g.px(x,y,'N')
    def rail(x):
        for y in range(-4,28):
            for i,c in enumerate('dfeb'): g.px(x+i,y,c)
        for y in range(-4,28):
            if x==0: g.px(4,y,'b') if y>=0 else None
        for y in(2,3,7,18,19,23): g.px(x+1,y,'e')   # knocks and splits in the pole
        for y in(4,5,20,21,22): g.px(x+2,y,'c')
        for y in(-5,11): # posts, cut tops a pixel proud
            g.put(x,y,['eFfc','fFec','dfdb','bccb'])
        g.put(x,24,['eFfc','fFec','dfdb','edcb','edcb','edcb','ddcb','bbba']) # the south posts, their fronts showing
    rail(0);rail(28)
    g.put(0,14,['SsSr','rrsr','SsSr','rrsr']) # a split mended with cord
    g.put(3,18,['S','s','r'])
    g.px(29,-4,'N');g.px(28,-5,'n');g.px(29,30,'n');g.px(28,30,'n');g.px(30,31,'n')
    return g.out(PAL)
SET['o3_bridge']=bridge()

# ---- Old Wick's kit: his bucket with the catch in it, and his closed tackle box ----
KIT=dict(PAL,**{'1':'#1b2a20','2':'#2b4232','3':'#3f5f45','4':'#5a7c59','5':'#7fa077','6':'#c9a24a','7':'#6b4630',
 'o':'#3d5360','p':'#6d8a96','q':'#a5bec4','Q':'#dbe8e4','k':'#171d24','t':'#a8543c','T':'#e2d8c0'})
def kit():
    g=G()
    g.put(9,0,[ # the fish: tail up, body down in the water
     '.q...q.',
     '.pq.qp.',
     '..pqo..',
     '..qpo..',
     '..Qpo..',
     '.qQpoo.',
     '.pQqpo.'])
    b=['.cdeeeedc.', # bucket, 10 wide: far rim, water, near rim, staves between two hoops
       'cbw...wxbc',
       'edbwwwwbcc',
       'dfeeeeddcb',
       '.iIiihhhg.',
       '.edcedcdb.',
       '.edcddcdb.',
       '.hiihhhgg.',
       '..dccdcb..']
    g.put(8,6,b)
    g.put(7,8,['i','i','i','.']);g.px(8,11,'h') # its wire handle, let down
    g.put(0,6,[ # tackle box: lid with its handle folded down, dark line, front with a brass latch
     '45555554',
     '54hiih43',
     '44444433',
     '11111111',
     '33366322',
     '32262222',
     '32222272',
     '22222771',
     '11111111'])
    return g.out(KIT,sh=[[2,13,16,2]],floor=[[16,14,'.x'],[0,15,'..s.'],[-1,14,'rs']])
SET['o3_fisher']=kit();

# ---- the rock the frog sits on (drawn by o3Frog: rows that stand in water go dark) ----
FROG={'1':'#2d2f2e','2':'#444640','3':'#5d5e55','4':'#7a7a6e','5':'#97968a','6':'#b3b09f','n':'#3e5231','N':'#5b7543','M':'#7c9459','l':'#a3a06a','t':'#a8543c','T':'#e2d8c0','s':'#c9c2a8'}
FROGR=[
 '......455554.......',
 '....4556665554.....',
 '..45566666555543...',
 '.4MM56666555555432.',
 '.MNNM5555555544332.',
 '4NnNNM555555443322.',
 '3NnNnN444l54433222.',
 '3nNnn34444ll3243322',
 '2nnn33344443323332.',
 '2nn3333333323333221',
 '.23333332223333221.',
 '.12333322333332211.',
 '..122222233222211..',
 '....111112221111...']
SET['o3_frog']=dict(pal=FROG,rows=FROGR,ox=-2,oy=-8)

# ---- the paddock: fence pieces ----
def hrail(y,c0,c1,seed,g,sag=0):
    r=random.Random(seed)
    for x in range(c0,c1):
        d=1 if sag and 5<=x-c0<=11 else 0
        for j,c in enumerate('fdb'): g.px(x,y+j+d,c)
    for _ in range(3):
        x=r.randint(c0,c1-4)
        for i in range(r.randint(2,4)): 
            if g.get(x+i,y)=='f': g.px(x+i,y,'e')
    x=r.randint(c0+1,c1-6)
    for i in range(r.randint(3,5)): 
        if g.get(x+i,y+1)=='d': g.px(x+i,y+1,'c') # a split along the grain
def post(g,x=6,y=-1,h=15):
    g.put(x,y,['eFfd','dfec'])
    for j in range(2,h): g.put(x,y+j,['edcb' if j%5 else 'eccb'])
    g.put(x,y+h-1,['cbba'])
    g.px(x-1,y+h-1,'n');g.px(x+4,y+h-1,'n');g.px(x-1,y+h-2,'m') # grass at its foot
for n,k in enumerate('abc'): # a run across: rails at both sides of the post are cut to what joins (o3Rail)
    g=G();hrail(2,0,16,20+n,g,n==1);hrail(7,0,16,40+n,g,n==2)
    if n==0: # chewed: horses crib on a top rail
        for x,y in((1,2),(2,2),(3,2),(12,2),(13,2)): g.g.pop((x,y),None)
        for x,y in((1,3),(2,3),(3,3),(12,3),(13,3)): g.px(x,y,'F')
        g.px(2,4,'f');g.px(13,4,'e')
    SET['o3_rail_'+k]=g.out(PAL)
g=G();post(g);SET['o3_post']=g.out(PAL)
g=G() # a run up and down the screen: the pole from above, the post's cut top standing proud, its dark side below
for y in range(-3,16):
    for i,c in enumerate('edb'): g.px(7+i,y,c)
for y in(5,6,11): g.px(7,y,'d')
for y in(7,8,9): g.px(8,y,'c')
g.put(5,-1,['efFFfd','fFeFed','dffeec','dcccbb','dcccbb','bcbbba'])
g.px(4,4,'n');g.px(11,4,'n');g.px(11,3,'m')
SET['o3_railv']=g.out(PAL)
g=G() # a lead rope left hanging over a rail
g.put(2,1,['.sSs.','sSrSs','s.r.s','S...s','s...r','S...s','sr.sr','.sSs.'])
SET['o3_rope']=g.out(PAL)
def gate(left):
    g=G()
    for y in(1,8): # top and bottom bars
        for x in range(16):
            for j,c in enumerate('fdb'): g.px(x,y+j,c)
    for k in range(10): # the brace, low at the hinge
        x=(2+k) if left else 13-k;y=9-int(k*.75)
        g.put(x,y,['e','c'])
    for x in((14,) if left else (0,)):
        for y in range(0,12): g.put(x,y,['ec'])
    hx=0 if left else 12
    g.put(hx,-2,['eFfd','dfec'])
    for y in range(0,13): g.put(hx,y,['edcb' if y%5 else 'eccb'])
    g.put(hx,13,['cbba']);g.px(hx-1 if left else hx+4,13,'n')
    for y in(2,9): g.put(3 if left else 9,y,['Iih']) # strap hinges
    if left: g.put(12,4,['..sS','.s.s','..Ss']) # held shut by a loop of rope over both leaves
    else: g.put(0,4,['s','S','s'])
    if not left: # a lucky horseshoe nailed to the top bar
        g.put(3,0,['Ii.ih','I...h','I...h','Ii.ih','.iih.'])
    return g.out(PAL)
SET['o3_gate_l']=gate(True);SET['o3_gate_r']=gate(False)

# ---- hay, trough, hitching rail ----
STRAW={'a':'#3f2f17','b':'#604920','c':'#83682c','d':'#a4863c','e':'#c4a553','f':'#e0c97e','r':'#5a3f22','s':'#93805a'}
def hay():
    g=G();r=random.Random(12)
    for y in range(1,13): # a square bale: five rows of top, then the front, straws lying along it
        for x in range(1,15): g.px(x,y,'e' if y<6 else 'c' if y<12 else 'b')
        for _ in range(3):
            x=r.randint(1,11);c=r.choice('fdf' if y<6 else 'ddb' if y<12 else 'cca')
            for i in range(x,min(15,x+r.randint(2,4))): g.px(i,y,c)
        g.px(14,y,'d' if y<6 else 'b')
    for x in range(1,15): g.px(x,1,'f' if x%5 else 'e');g.px(x,6,'d' if x%4 else 'c');g.px(x,12,'a' if x%3 else 'b')
    for x in(4,10): # twine, biting in
        for y in range(1,12): g.px(x,y,'c' if y<6 else 'r')
        g.px(x,1,'d')
    for p in((14,1),(13,1),(14,2),(12,1)): g.g.pop(p,None) # a mouthful pulled out of the corner
    g.put(11,2,['d.','cd','.bcd','..bc'])
    for x,y,c in((0,8,'d'),(0,11,'e'),(6,0,'e'),(2,0,'f'),(15,9,'c'),(15,11,'d')): g.px(x,y,c) # stalks sticking out
    return g.out(STRAW,sh=[[1,12,16,3]],floor=[[14,14,'edce'],[16,13,'d.e'],[-1,14,'de.c'],[17,15,'fd'],[5,15,'.dc..e'],[13,16,'c.d']])
SET['o3_hay']=hay()
def trough():
    P=dict(PAL,**{'A':'#6e8a3a','B':'#a6b85a','D':'#c8b468'});g=G()
    for x in range(2,30): # far rim, inner wall, water, near rim, two boards
        for y,c in((3,'e'),(4,'b'),(5,'w'),(6,'w'),(7,'f'),(8,'d'),(9,'d'),(10,'b'),(11,'d'),(12,'c')): g.px(x,y,c)
    r=random.Random(3)
    for y in(8,9,11):
        for _ in range(4):
            x=r.randint(4,24)
            for i in range(r.randint(2,5)): g.px(x+i,y,'c')
    for x in range(9,16): g.px(x,7,'e' if x%3 else 'd') # rim worn down by chins
    for x in(5,6,7,8,9,17,18,24): g.px(x,5,'x')
    for x in(6,7,): g.px(x,5,'y')
    for x in(12,13,14,26): g.px(x,6,'x')
    g.px(8,5,'z')
    g.put(19,4,['BA','AA']);g.px(19,3,'c')               # an apple bobbing in it
    g.put(23,6,['D.D'])                                   # hay off their lips
    for x0,x1 in((2,3),(28,29)): # end boards
        for y in range(3,13): g.px(x0,y,'e' if y<8 else 'd');g.px(x1,y,'d' if y<8 else 'b')
    for x in(7,23): # iron straps
        for y,c in((7,'I'),(8,'i'),(9,'i'),(10,'h'),(11,'h'),(12,'g')): g.px(x,y,c)
    for x in(12,13): g.px(x,8,'b');g.px(x,9,'b')          # wet where it slops over
    g.px(12,11,'b');g.px(13,12,'b')
    for x in(16,17,18,26): g.px(x,12,'n')
    g.px(17,11,'n')
    for x in(4,24): g.put(x,13,['dccb','dccb','bbba'])    # feet
    return g.out(P,sh=[[3,14,28,2]],floor=[[10,16,'.xx.w'],[9,17,'xw.wx'],[30,15,'.D']])
SET['o3_trough']=trough()
def hitch():
    g=G()
    for i,c in enumerate('fedb'):
        for x in range(4,28): g.px(x,1+i,c)
    for x in(9,10,11,20,21): g.px(x,1,'F');g.px(x,2,'f')   # polished by ropes
    for x in(6,7,15,16,24): g.px(x,1,'e')
    for x in(3,25):
        g.put(x,-1,['eFfd','dfec'])
        for y in range(1,14): g.put(x,y,['edcb' if y%5 else 'eccb'])
        g.put(x,14,['cbba']);g.px(x-1,14,'n');g.px(x+4,14,'n')
    g.put(13,0,['.Ss.','SrSs','srsr','sSss','.rs.','..S.','..s.','..S.','..s.','.S..','.s..']) # lead ropes looped over
    g.put(20,0,['Ss.','srS','Srs','.s.','.S.','.s.','.Sr'])
    return g.out(PAL,sh=[[4,13,27,3]])
SET['o3_hitch']=hitch()

# ---- the wizard's orb on its stand. The orb stays the same 12 x 12 in the same place: the game draws its moving eye over it. ----
def orb():
    src=open(os.path.join(ROOT,'js/data/seeing_stone.js')).read()
    big=src[src.index('big:['):];big=[l.split("'")[1] for l in big[:big.index('],')].split('\n') if "'" in l]
    P={'k':'#12243f','W':'#f0fffc','X':'#9ceaf0','2':'#58b4d4','3':'#2f7cb0','4':'#1f5288','5':'#16325c','e':'#c8eef0','p':'#0b0a0f',
       'A':'#24232f','B':'#3b3a48','C':'#53525f','D':'#6d6b75','E':'#8b8890','H':'#aaa6a6','G':'#6fa9b8','V':'#8a6a2a','Y':'#d8b558','n':'#3e5231','N':'#58703f','w':'#d8ceb0','v':'#a0967e'}
    g=G()
    g.put(3,3,[ # a shallow cup, a fluted shaft with the tower's gold star, a stepped foot
     'HE......DC',
     'EHGGGGGGDB',
     '.CDDDDCCB.',
     '..BCCCBB..',
     '..EDCDCB..',
     '..EDYDCB..',
     '..EYYYCB..',
     '..EDYDCB..',
     '..EDCDCB..',
     '.HEEDDCCB.',
     'nDDDCCCCBB',
     'NnCCBBBBBA'])
    g.put(12,11,['w','wv']);g.px(3,12,'n')
    for y,row in enumerate(big):
        for x,c in enumerate(row):
            if c!='.': g.px(2+x,-8+y,'X' if c=='1' else c)
    g.put(7,-3,['pp']*3)
    return g.out(P,sh=[[3,13,13,3]])
SET['o3_orb']=orb()

USE={'fisher_kit':['o3_fisher'],'hay_bale':['o3_hay'],'trough':['o3_trough'],'hitching_post':['o3_hitch'],'orb_stand':['o3_orb']}
JS='''// The three tiles and the frog's rock can't go through O3USE; js/area.js calls these (only with ?old3=1).
const o3Put=(R,n,X,Y,x0=-99,x1=99)=>{const t=D1SET[n];t.rows.forEach((r,y)=>{for(let x=0;x<r.length;x++)if(r[x]!=='.'&&x+t.ox>=x0&&x+t.ox<x1)R(X+t.ox+x,Y+t.oy+y,1,1,t.pal[r[x]])})};
// The bridge is one picture for its 2 x 2 tiles, laid down with the last of them.
function o3Bridge(R,bx,by,topEnd,botEnd,lEdge,rEdge){if(botEnd&&rEdge)o3Put(R,'o3_bridge',bx-16,by-16)}
function o3Rail(R,g,bx,by,l,rt,up,dn,tx,ty){const hz=l||rt||!(up||dn);
  if(up||dn){g.fillStyle='rgba(0,0,0,0.3)';g.fillRect(bx+10,by+(up?-1:3),2,dn?17:12);const t=D1SET.o3_railv;t.rows.forEach((r,y)=>{const q=y+t.oy;if(q<-1&&!up||q>12&&!dn)return;for(let x=0;x<r.length;x++)if(r[x]!=='.')R(bx+t.ox+x,by+q,1,1,t.pal[r[x]])})}
  if(hz){const x0=l?0:6,x1=rt?16:10;g.fillStyle='rgba(0,0,0,0.3)';g.fillRect(bx+x0,by+13,x1-x0,2);o3Put(R,'o3_rail_'+'bacbc'[(tx*3+ty)%5],bx,by,x0,x1);o3Put(R,'o3_post',bx,by);if(rt&&l&&ty<10&&tx%4===2)o3Put(R,'o3_rope',bx+8,by)}}
function o3Gate(R,g,bx,by,l){g.fillStyle='rgba(0,0,0,0.3)';g.fillRect(bx,by+13,16,2);o3Put(R,l?'o3_gate_r':'o3_gate_l',bx,by)}
// The frog's rock: as drawFrogRock, its foot goes dark where it stands in the water.
function o3Frog(R,X,Y){const t=D1SET.o3_frog,F=t.rows,x0=X+t.ox,y0=Y+t.oy,wet=(x,y)=>!!(PAINT_A&&PAINT_A.wetV&&PAINT_A.wetV(x,y)>0.03),at=(i,j)=>!!F[j]&&(F[j][i]||'.')!=='.';
  const W={'1':'#0f1a20','2':'#1a262a','3':'#263234','4':'#374341','5':'#4a4d4a','6':'#5a5c56',n:'#22331f',N:'#33482b',M:'#3e5434',l:'#4d4f3a'},foot=F[0].split('').map((_,i)=>{let b=F.length-1;while(b>0&&!at(i,b))b--;return b});
  for(let i=1;i<18;i++){const x=x0+i,y=y0+foot[i];if(wet(x,y+1)){R(x,y+1,1,2,'rgba(6,12,18,0.55)');if(i%5!==2)R(x,y+3,1,1,'rgba(120,160,168,0.5)')}else R(x,y+1,1,1,'rgba(0,0,0,0.35)')}
  [[-1,9],[-1,10],[0,11],[-2,7],[18,10],[19,9],[19,8]].forEach(([i,j])=>{if(!at(i,j)&&wet(x0+i,y0+j))R(x0+i,y0+j,1,1,'rgba(120,160,168,0.5)')});
  F.forEach((row,j)=>{for(let i=0;i<row.length;i++){const c=row[i];if(c==='.')continue;const soak=wet(x0+i,y0+foot[i]+1)&&j>foot[i]-4-(ah(X+(i>>1),Y,24)<0.4?1:0);R(x0+i,y0+j,1,1,soak&&W[c]||t.pal[c])}})}
'''
o=["// OLD3 props, made by tools/old3/cross.py (do not hand-edit). Format: see js/data/d1p_tables.js and d1Prop in js/area.js.","'use strict';"]
for n,t in SET.items():
    for r in t['rows']:
        for c in r: assert c=='.' or c in t['pal'],(n,c)
    o.append('D1SET.%s=%s;'%(n,json.dumps(t,separators=(',',':'))))
o.append('Object.assign(O3USE,%s);'%json.dumps(USE,separators=(',',':')))
open(os.path.join(ROOT,'js/data/o3_cross.js'),'w').write('\n'.join(o)+'\n'+JS)
if len(sys.argv)>1:
    from PIL import Image
    im=Image.new('RGB',(330,45),(36,38,30));x=3
    for n,t in SET.items():
        for j,r in enumerate(t['rows']):
            for i,c in enumerate(r):
                if c!='.': im.putpixel((x+i,4+j),tuple(int(t['pal'][c][k:k+2],16) for k in(1,3,5)))
        x+=max(map(len,t['rows']))+4
    print(x);im.resize((im.width*6,im.height*6),0).save(sys.argv[1])
