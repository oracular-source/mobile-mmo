"""GARDEN2 + STALL2 (Art 2, Dec 23): Town 1's garden you can walk into (its pieces and the swinging gate) and the stable horses'
moving heads, as pixel pictures at true size. Run from the repo root: python3 tools/town3/draw.py -> writes js/data/town3.js and
out/town3-*.png (contact sheets, 8x). What plays when is in js/town3.js.
Garden pieces sit in the old garden picture's coordinates (tools/oldprops/draw.py garden_B: 66 x 74, its corner at -1,-8 from the
garden's first tile), so the crops, fence and scarecrow are the approved ones; only their places changed."""
import json, math, os, random, subprocess, sys
from PIL import Image
ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path[:0]=[os.path.join(ROOT,'tools'),os.path.join(ROOT,'tools/oldprops')]
import picdata
import importlib.util
_s=importlib.util.spec_from_file_location('oldprops_draw',os.path.join(ROOT,'tools/oldprops/draw.py'));op=importlib.util.module_from_spec(_s);_s.loader.exec_module(op)
G,PAL=op.G,op.PAL
def rgb(c): return tuple(int(c[i:i+2],16) for i in(1,3,5))
def pic(g,dx=0,dy=0,crop=True):
    px={(x+dx,y+dy):rgb(PAL[c]) for y,r in enumerate(g.g) for x,c in enumerate(r) if c!='.'}
    return picdata.encode(px)
# ---------- the garden ----------
AX0,AX1=33,49       # the aisle: straight in from the gate, over the tile the worn path from the well ends at
GX0,GX1=31,51       # the gateposts
def new(): return G(66,100)
def ground():
    g=new();op.soilrow(g,6,59,14,58,3);rnd=random.Random(12)
    def trod(x0,x1,y0,y1): # earth pressed flat by feet: one even tone, a few lighter scuffs lying sideways, ragged at the crops
        for y in range(y0,y1+1):
            a=x0+(rnd.random()<0.4);b=x1-(rnd.random()<0.4)
            for x in range(a,b+1): g.px(x,y,'1')
        for _ in range((x1-x0)*(y1-y0)//16):
            x,y=rnd.randint(x0+1,x1-3),rnd.randint(y0+1,y1-1);g.row(x,y,rnd.choice(('66','00','666','00')))
    trod(6,59,57,72);trod(AX0,AX1,33,58);trod(GX0+2,GX1-1,60,73)
    for y in range(66,74):
        for x in list(range(0,GX0+1))+list(range(GX1,66)): g.g[y][x]='.'
    for x,y in((36,40),(45,51),(20,61),(55,63),(38,66)): g.px(x,y,'P');g.px(x+1,y,'O')   # a few pebbles
    for y in range(10,70): # side fences, seen from above
        for X in(3,60): g.row(X,y,'ut' if y%4<2 else 'ts');g.px(X-1,y,'q');g.px(X+2,y,'q')
    fence(g,3,61,9)
    return g
def fence(g,x0,x1,y,posts=None):
    f=new()
    for x in range(x0,x1+1):
        for k in range(6): f.px(x,y+k,'t' if (x//3+k//2)%2 else 's')
        f.px(x,y,'u')
    for x in posts or range(x0,x1+1,9):
        for k in range(-3,7): f.px(x,y+k,'u');f.px(x+1,y+k,'s')
        f.px(x,y-3,'v')
    f.edge('q');op.paste(g,f,0,0)
def beans():
    g=new()
    for i in range(5): op.beans(g,9+i*10,16)
    return g
def lavender():
    g=new()
    for x in(7,15,23,51): op.lavender(g,x,31)
    return g
def cabbages():
    g=new()
    for x in(8,24,51): op.cabbage(g,x,42)
    return g
def carrots():
    g=new()
    for x in(8,14,20,26,53): op.carrot(g,x,50)
    return g
def scarecrow(): # the approved one, moved left over the crops so the aisle is free
    s=new();o=-13
    for y in range(26,51): s.px(32+o,y,'t');s.px(33+o,y,'s')
    s.row(22+o,34,'u'*22)
    for y in range(33,46):
        w=5 if y<42 else 4+(y%2)
        for x in range(-w,w+1): s.px(32+o+x,y,'P' if x<-2 else 'O' if x<3 else 'N')
    for X in(23,38):
        for y in range(33,38): s.row(X+o,y,'POON' if y<37 else 'P N')
    for j,r in enumerate((' 998 ','99887','9N8N7','98887',' 876 ')): s.row(30+o,27+j,r)
    s.row(28+o,26,'sttttttss');s.row(30+o,23,'ttts');s.row(30+o,24,'tttss');s.row(30+o,25,'rrrrr')
    s.edge('M');return s
def front():
    g=new();fence(g,3,GX0,65,(3,12,21,GX0-1));fence(g,GX1,61,65,(GX1,60))
    for X in(GX0-1,GX1): # gateposts: a little taller and thicker, with a cut top
        for y in range(59,72): g.row(X,y,'us')
        g.row(X,58,'vu');g.row(X-1,59,'q');g.row(X+2,59,'q');g.row(X,57,'qq')
        for y in range(59,72): g.px(X-1,y,'q');g.px(X+2,y,'q')
    return g
# The gate leaf: slats on two rails, hung on the right post. deg = how far it stands open, + away into the garden, - out toward you.
HX,HY,LEN,DEP=GX1-2,71,17,0.8
def gate(deg):
    g=new();a=math.radians(abs(deg));s=-1 if deg>0 else 1;ca,sa=math.cos(a),math.sin(a)
    at=lambda d:(HX-d*ca,HY+s*d*sa*DEP)
    ds=[k*0.25 for k in range(int(LEN*4)+1)]
    if s>0: ds=ds            # the far end is nearer you: draw it last
    else: ds=ds[::-1]
    slat=lambda d:min(abs(d-q) for q in(0,4.25,8.5,12.75,17))<0.13
    for d in ds:
        x,y=at(d)
        for z in(3,8): g.px(x,y-z,'t');g.px(x,y-z+1,'s')
        if slat(d):
            for z in range(0,11): g.px(x,y-z,'u' if z>1 else 't')
            if 0.6<=ca:        # each slat's shaded side, so the gate stands out from the trodden earth behind it
                for z in range(0,10): g.px(x+1,y-z,'s' if z not in(3,8) else 'r')
            if ca<0.6:         # edge-on you see each slat's thickness
                for z in range(0,11): g.px(x+1,y-z,'s')
            g.px(x,y-10,'v')
    if ca<0.6:
        for d in ds:
            x,y=at(d);g.px(x,y-8,'u');g.px(x+1,y-8,'t')
            if ca<0.2 and int(y)%4<2:  # edge-on: the slat tops go by like the side fences' do
                g.px(x,y-8,'t');g.px(x+1,y-8,'s')
    # its own dark only at the foot and down its shaded side, so the gaps between the slats stay open
    for y in range(98,0,-1):
        for x in range(64,0,-1):
            if g.g[y][x]!='.': continue
            if g.g[y-1][x] in 'tsuv' and (y>=HY-2 and not any(g.g[k][x]!='.' for k in range(y+1,min(99,y+5)))): g.px(x,y,'q')
            elif ca<0.6 and g.g[y][x-1] in 'st' : g.px(x,y,'q')
    return g
GATE=[('shut',0)]+[('%s%d'%(n,i+1),q*d) for n,q in(('in',1),('out',-1)) for i,d in enumerate((9,34,64,90,98))]
GBOX=(26,40,30,54)  # one frame's box in the garden picture: x, y, w, h
# ---------- the stable heads: 17 x 16 grids, row 0 = the opening's top, the approved face (STALL_FACE) in the middle ----------
REST=['....k.......k....','...kLk.....kLk...','...kLMk...kMLk...','....kMLFFFLMk....','....kLLLBLLLk....','....kkLLLLLkk....','....kDMLLLMDk....','.....kMLLLMk.....',
 '.....kDMLMDk.....','.....kMLLLMk.....','......kMBMk......','......kMMMk......','......kWWWk......','......kWkWk......','.......kkk.......','.................']
def ear(rows,**kw):
    r=list(rows)
    for k,v in kw.items(): r[int(k[1:])]=v
    return r
E1=ear(REST,r0='............k....',r1='..kkk......kLk...',r2='..kLLkk...kMLk...',r3='...kkMLFFFLMk....')         # left ear swung out sideways
E2=ear(REST,r0='.....k......k....',r1='....kDk....kLk...',r2='....kDk...kMLk...')                                # left ear turned back: you see its dark back, narrow
mir=lambda rows:[r[::-1] for r in rows]
E3=ear(mir(E1));E4=ear(mir(E2))
LIFT1=['....k.......k....','...kLk.....kLk...','....kMkFFFkMk....','....kMLLBLLMk....','....kkLLLLLkk....','....kDMLLLMDk....','.....kMLLLMk.....','.....kMLBLMk.....',
 '.....kMLLLMk.....','......kMMMk......','......kWWWk......','.....kWkWkWk.....','......kWWWk......','.......kkk.......','.................','.................']
LIFT2=['...kk.......kk...','..kLLk.....kLLk..','...kkMkFFFkMkk...','....kMLLBLLMk....','....kkLLLLLkk....','....kDMLLLMDk....','.....kMLBLMk.....','.....kWkWkWk.....',
 '.....kWWWWWk.....','......kWWWk......','......kkkkk......','......kDMDk......','................','................','................','................']
LIFT2=[r.ljust(17,'.') for r in LIFT2]
# rolled right over: nose to the left, crown to the right, the near ear up, the far one flung out flat, forelock flying
SH2=['......kk.........','.....kLLk........','.....kLMLkFF.....','.....kMLFFFkk.kk.','.....kLLFLLLMkLLk','.....kLLLBLLLMkk.','.....kkLLLLLLkk..','....kDLLLLLMkk...',
 '....kMLLLLMDk....','...kDMLLLMDk.....','...kMLLBMDk......','..kMMLMMDk.......','..kWWMMMk........','.kWkWWWk.........','.kWWWkk..........','..kkk............']
# half over: on the way out (ears dragging behind, both leaning the other way)
SH1=['.................','.....k.......kk..','....kLk.....kLLk.','....kLMkFF.kMLk..','....kMLFFFLLMk...','....kLLLBLLLLk...','....kkLLLLLkk....','....kDLLLLMDk....',
 '....kMLLLMDk.....','....kDMLLMDk.....','....kMLLLMk......','....kMBMMk.......','...kWWWMk........','...kWkWWk........','....kkkk.........','.................']
# passing the middle: face square to you again, ears still thrown to one side
MID=['.................','......kk....kk...','.....kLLk..kLLk..','....kLMkFFkMLk...','....kMLFFFLMk....','....kLLLBLLLk....','....kkLLLLLkk....','....kDMLLLMDk....',
 '.....kMLLLMk.....','.....kDMLMDk.....','.....kMLLLMk.....','......kMBMk......','......kMMMk......','......kWkWk......','......kWWWk......','.......kkk.......']
FACES={'rest':REST,'earL1':E1,'earL2':E2,'earR1':E3,'earR2':E4,'lift1':LIFT1,'lift2':LIFT2,'shL1':SH1,'shL2':SH2,'midL':MID,'shR1':mir(SH1),'shR2':mir(SH2),'midR':mir(MID)}
def horses():
    s="const fs=require('fs');const o=new Function(fs.readFileSync(process.argv[1],'utf8')+';return {P:HORSE_PAL,H:HORSES}')();const r={P:o.P};for(const k in o.H)r[k]=o.H[k].s_stand[0];console.log(JSON.stringify(r))"
    return json.loads(subprocess.run(['node','-e',s,os.path.join(ROOT,'js/data/horses.js')],capture_output=True,text=True,check=True).stdout)
def coat(H,k): # the same colours the live head takes from each coat's approved front view (js/area.js stallHeadS)
    P,g=H['P'],H[k];return {q:rgb(c) for q,c in dict(k=P['k'],L=P[g[2][8]],M=P[g[10][5]],D=P[g[11][5]],B=P['f'],F=P[g[9][6]],W=P[g[13][5]]).items()}
def head(rows,C,left,lift=0):
    """One 18 px wide opening: the neck in the shade behind (sloping down and back), then the face. y 0 = the opening's top."""
    px={};hx=5 if left else 2
    for x in range(18):
        d=hx+2-x if left else x-(hx+8)
        if d<0: continue
        t=4+(d>>1)-lift
        for y in range(t,10): px[(x,y)]=C['D'] if y==t else C['W']
    if lift: # the throat shows under a lifted chin
        for y in range(8,10):
            for x in range(hx+3,hx+8): px[(x,y)]=C['D']
    for j,r in enumerate(rows):
        for i,c in enumerate(r):
            x=hx-3+i
            if c!='.' and 0<=x<18: px[(x,j)]=C[c]
    return px
# ---------- the horse standing back in its stall: 18 x 10, seen from behind, deep in the shade. No black outline: it melts into the dark ----------
# a b c d = coat from almost lost to caught by the light; t u v = tail and mane; e = eye, n = nose
BACK={
 'stand':['......b...b.......','......bb.bb.......','......abbba.......','.......but........','....bccbutccb.....','...cdddcbccdddc...','..bcddccuvccddcb..','..bccccbuvubcccb..','..bbccbatvuabccb..','..abbbaatvuaabba..'],
 'hip':  ['......b...b.......','......bb.bb.......','......abbba.......','.......but........','.....bcbutccb.....','...bcddcbccddcc...','..bbcddcuvccdddcb.','..abccccuvubccdcb.','..abbccbtvuabcccb.','...abbaatvuaabbbb.'],
 'swishL':['......b...b.......','......bb.bb.......','......abbba.......','.......but........','....bccbutccb.....','...cdddcbccdddc...','..bcddcuvcccddcb..','..bccvuuabbccccb..','..bvvuuaaabbbccb..','..vubbbaaaaaabba..'],
 'swishR':['......b...b.......','......bb.bb.......','......abbba.......','.......but........','....bccbutccb.....','...cdddcbccdddc...','..bcddcccuvccdcb..','..bccccbbauuvccb..','..bbccbaaaauuvvb..','..abbbaaaaaabbuv..'],
 # turning: the head comes round to the left past its own flank
 'turn1':['.....b.b..........','....bccbb.........','...bccccbb........','...nccbubb........','...nb.bbutbb......','....ccccbuccdcb...','..bcddccbbccddccb.','..bccccbuvubcccbb.','..bbccbatvuabccbb.','..abbbaatvuaabbba.'],
 'turn2':['...c.c............','..cddcb...........','.cdedcbbb.........','.dddccbubb........','nndcb.bbutbbb.....','nnb..cccbuccddcb..','..bcddccbbccddccb.','..bccccbuvubcccbb.','..bbccbatvuabccbb.','..abbbaatvuaabbba.'],
 'turnear':['.cc.c.............','..cdccb...........','.cdedcbbb.........','.dddccbubb........','nndcb.bbutbbb.....','nnb..cccbuccddcb..','..bcddccbbccddccb.','..bccccbuvubcccbb.','..bbccbatvuabccbb.','..abbbaatvuaabbba.'],
}
def back(rows,C,tail):
    dark=(24,17,13);mix=lambda c,t:tuple(round(dark[i]+(c[i]-dark[i])*t) for i in range(3))
    K=dict(a=mix(C['W'],0.45),b=mix(C['W'],0.8),c=mix(C['D'],0.8),d=mix(C['M'],0.8),t=mix(tail,0.4),u=mix(tail,0.58),v=mix(tail,0.75),e=(12,9,9),n=mix(C['W'],0.55))
    return {(x,y):K[c] for y,r in enumerate(rows) for x,c in enumerate(r) if c!='.'}
def sheet(pics,name,bg,s=8,per=7):
    w=max(p['w'] for _,p in pics)+4;h=max(p['h'] for _,p in pics)+4;im=Image.new('RGB',(w*min(per,len(pics)),h*((len(pics)+per-1)//per)),bg)
    x0=min(p['ox'] for _,p in pics);y0=min(p['oy'] for _,p in pics)
    for i,(k,p) in enumerate(pics): paint(im,p,(i%per)*w+2-x0,(i//per)*h+2-y0)
    im.resize((im.width*s,im.height*s),0).save(os.path.join(ROOT,'out',name))
def paint(im,p,X,Y):
    for y,r in enumerate(p['rows']):
        for x,c in enumerate(r):
            q=(X+p['ox']+x,Y+p['oy']+y)
            if c!='.' and 0<=q[0]<im.width and 0<=q[1]<im.height: im.putpixel(q,rgb(p['pal'][picdata.KEY.index(c)]))
def flat(px): return picdata.encode(px)
if __name__=='__main__':
    os.makedirs(os.path.join(ROOT,'out'),exist_ok=True)
    P={k:pic(f(),-1,-8) for k,f in(('ground',ground),('beans',beans),('lavender',lavender),('cabbages',cabbages),('scarecrow',scarecrow),('carrots',carrots),('front',front))}
    gates=[('gate_'+n,pic(gate(d),-1,-8)) for n,d in GATE];P.update(gates)
    H=horses();heads=[]
    for c,left in(('chestnut',True),('grey',False)):
        for k,r in FACES.items(): heads.append(('%s_%s'%(c,k),flat(head(r,coat(H,c),left,2 if k=='lift2' else 1 if k=='lift1' else 0))))
    C=coat(H,'chestnut');backs=[('back_'+k,flat(back(r,C,rgb(H['P']['d'])))) for k,r in BACK.items()]
    P.update(heads);P.update(backs)
    open(os.path.join(ROOT,'js/data/town3.js'),'w').write(picdata.js('TOWN3',P,'GARDEN2 + STALL2 (Art 2, Dec 23): the garden you can walk into, its swinging gate, the stable horses\' heads (written by tools/town3/draw.py; which plays when: js/town3.js).').replace("'use strict';\n",''))
    for n,d in(('garden-shut','gate_shut'),('garden-in','gate_in4'),('garden-out','gate_out4')):
        im=Image.new('RGB',(74,100),(40,46,32))
        for k in('ground','beans','lavender','cabbages','scarecrow','carrots')+((d,'front') if 'in' in n else ('front',d)): paint(im,P[k],5,12)
        im.save('/tmp/town/%s.png'%n) if os.path.isdir('/tmp/town') else None
        if n=='garden-shut': im.resize((74*8,800),0).save(os.path.join(ROOT,'out/town3-garden.png'))
    sheet(gates,'town3-gate.png',(60,54,40),7,6);sheet(heads,'town3-heads.png',(26,18,13),8,7);sheet(backs,'town3-back.png',(26,18,13),8,4)
    print({k:(v['w'],v['h'],len(v['pal'])) for k,v in P.items() if not k.startswith(('chest','grey'))})
