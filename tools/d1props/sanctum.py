"""D1PASS props (Art 1 DRAFT, Dec 23): the sanctum's altar and carpet, the cult's wall banners, the monks' thrown-down banner.
Pixel pictures at true size. In the game only with ?d1props=1 (js/area.js d1Prop).
  python3 tools/d1props/sanctum.py [sheet.png]   -> js/data/d1p_sanctum.js (and an enlarged sheet to look at)
(No stained glass: no map in Dungeon 1 has a `window`.)

RECIPE. Light from the top left, every edge a dark shade of its own colour, soft shadows apart (sh).
 Altar: a deep slab top (8 rows) you look down on, a bright lip, the front under it in shadow with the monks' pointed niches cut in
  (dark top left, lit lower right), a wider foot. The cult's cloth crosses the top (lighter) and drops down the front (folds: a lit
  ridge beside a dark valley), its hem uneven. The two candles stand under the live flames (columns 6 and 58, flame feet at row -4),
  their wax pools on the slab and hangs off the lip in runs of different lengths.
 The eye, one design everywhere: a pale almond, a red iris, a black pupil. Pale round red round black is what makes it an eye.
 Carpet: two cloths. Under: the monks' blue-grey runner with a pale border line, laid straight. Over it the cult's wine-red
  sackcloth, narrower and laid crooked, strips sewn together; where it's torn the blue shows, where both are gone the floor does.
 Banners: iron rod with finials, cloth 12 wide in three folds, eye across the upper middle, hem in rags.
 The monks' banner: a pole lying on the slant, snapped, gilded tip; the cloth spills off one side in ripples to two tails."""
import json, math, os, sys
ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PAL={ # stone, dark to lit
 'a':'#1a1926','b':'#2b2b3a','c':'#40414f','d':'#595b6a','e':'#747785','f':'#9294a0','g':'#b0b1b8','M':'#38482f','N':'#4f6340',
 # the cult's red cloth, dark to lit
 '1':'#22080f','2':'#3b0f18','3':'#571722','4':'#74222b','5':'#933437','6':'#ad4b45',
 # the eye: pale thread, its shade, iris, iris lit, pupil
 'p':'#c9ac8c','q':'#8d6c5a','r':'#c22a22','R':'#ea5136','k':'#12070c','s':'#a08468','7':'#6f4a40','P':'#9a2422',
 # wax, tarnished brass, blood
 'w':'#e6dcc0','W':'#c2b594','v':'#8f8269','B':'#2e2618','C':'#5c4a26','D':'#8f743a','E':'#c4a75c','x':'#38101a','X':'#240a12',
 # iron, wood, gilding
 'I':'#1a1a24','J':'#3a3b48','K':'#6a6c78','h':'#2a1c1a','i':'#4a3228','j':'#6e4e3a','l':'#977152','G':'#d8b252','H':'#94702c',
 # the monks' linen, dark to lit; their blue runner
 'S':'#3a3840','T':'#66626a','U':'#918a8a','V':'#bab1a6','Y':'#dcd4c4','Z':'#6b5a4a',
 'm':'#1d2433','n':'#2c374a','o':'#3d4b61','t':'#54657b','u':'#8492a0',
 # scorch
 'y':'#140d10','z':'#2c1a18'}
def h(x,y,s=0): # a fixed hash 0..1
    n=(int(x)*374761393+int(y)*668265263+int(s)*982451653)&0xffffffff; n=(n^(n>>13))*1274126177&0xffffffff; return ((n^(n>>16))&0xffff)/65535
class G:
    def __init__(s): s.g={}
    def px(s,x,y,c): s.g[(x,y)]=c
    def get(s,x,y): return s.g.get((x,y),'.')
    def cut(s,x,y): s.g.pop((x,y),None)
    def rect(s,x,y,w,hh,c):
        for j in range(hh):
            for i in range(w): s.g[(x+i,y+j)]=c
    def stamp(s,x,y,rows): # '.' leaves what's there, '_' cuts it away
        for j,r in enumerate(rows):
            for i,c in enumerate(r):
                if c=='_': s.cut(x+i,y+j)
                elif c!='.': s.g[(x+i,y+j)]=c
    def out(s,sh=()):
        xs=[x for x,_ in s.g];ys=[y for _,y in s.g];x0,y0=min(xs),min(ys)
        return dict(rows=[''.join(s.get(x,y) for x in range(x0,max(xs)+1)) for y in range(y0,max(ys)+1)],ox=x0,oy=y0,sh=[list(q) for q in sh])

# ---- the altar: columns -1..64, rows -7..15
EYE15=['.....qpppq.....',
       '..qpprrrrrppq..',
       'qpp1rRkkkrr1ppq',
       'pp11rrkkkrr11pp',
       'qpp1rrkkkrr1ppq',
       '..qpprrrrrppq..',
       '.....qpppq.....']
def niche(g,x,y,w=7,hh=9): # a pointed niche cut into the front: shadow inside its top left, light caught on its right and sill
    for j in range(hh):
        inset=max(0,(w//2)-1-j) if j<w//2 else 0
        for i in range(inset,w-inset): g.px(x+i,y+j,'a' if (i==inset or j<3) else 'b')
        g.px(x+w-inset,y+j,'e' if j>1 else 'd'); g.px(x+inset-1,y+j,'b')
    g.rect(x,y+hh,w+1,1,'e')
def altar():
    g=G()
    # foot, body, slab top, lip
    g.rect(0,13,64,3,'d'); g.rect(0,13,64,1,'f'); g.rect(0,15,64,1,'a'); g.rect(62,14,2,2,'b')
    g.rect(2,3,60,10,'d'); g.rect(2,3,60,1,'a'); g.rect(2,4,60,1,'c'); g.rect(2,4,1,9,'e'); g.rect(60,4,2,9,'c')
    g.rect(-1,-7,66,8,'e'); g.rect(-1,-7,66,1,'c'); g.rect(-1,0,66,1,'g'); g.rect(-1,1,66,2,'d'); g.rect(-1,2,66,1,'c'); g.rect(64,-6,1,8,'c')
    for y in range(-6,0): # the worn top: paler where hands and vessels rubbed it, dark pits, never a pattern
        for x in range(0,64):
            v=math.sin(x*0.31+y*0.9)+math.sin(x*0.13-y*0.5)
            if v>1.05: g.px(x,y,'f')
            elif v<-1.35: g.px(x,y,'d')
    for x in(3,17,18,49,61): g.px(x,-3+(x%3),'c')
    for x in range(-1,65): # nicks in the lip
        if h(x,0,4)<0.13: g.px(x,0,'e')
        if h(x,1,5)<0.12: g.px(x,1,'c')
    # chipped corners, a crack across the right of the slab and down the front
    g.stamp(-1,-7,['__','_c']); g.stamp(62,0,['e__','cb_','.b_'])
    for x,y in((52,-6),(52,-5),(51,-4),(51,-3),(50,-2),(50,-1),(51,0),(51,1),(51,2),(52,4),(52,5)): g.px(x,y,'b')
    for x,y in((53,-5),(52,-3),(51,-1)): g.px(x,y,'g')
    niche(g,4,4); niche(g,53,4)
    # a carved monk's sun left in each niche's back, one chiselled off
    g.stamp(6,7,['.d.','ded','.d.']); g.stamp(55,8,['.c.','c..'])
    for x in(3,12,13,50,51,61): g.px(x,14,'c')
    for y in range(5,13): g.px(14,y,'c'); g.px(50,y,'c')          # joints between the front's blocks
    g.stamp(0,12,['MN','NM.N','.M']); g.stamp(58,13,['..N','.NMN','M..M']) # moss at the foot
    # the cloth: over the top (lit) and down the front, columns 15..49
    L,Rr=16,48
    hem=[11,11,12,12,12,11,11,11,12,12,13,12,12,11,11,12,12,12,13,13,12,12,11,10,11,12,12,12,11,10,9,8,8]
    fold=[2,4,5,4,3,3,4,4,3,3,4,4,4,4,3,4,4,4,3,4,4,4,4,3,3,4,4,3,2,3,5,4,2] # front shade by column
    for k,x in enumerate(range(L,Rr+1)):
        for y in range(-7,0): g.px(x,y,'4' if 0<k<32 else '3')
        g.px(x,-7,'3'); g.px(x,0,'6' if k not in(0,32) else '4'); g.px(x,1,'5')
        for y in range(2,hem[k]+1): g.px(x,y,str(fold[k]) if y>2 else str(max(2,fold[k]-1)))
        g.px(x,hem[k],'2'); 
        if k%3==1: g.px(x,hem[k]-1,'6' if fold[k]>3 else '5')         # a pale-red stitched hem
        if k in(2,9,10,18,26): g.px(x,hem[k]+1,'3')                  # loose threads
        g.px(x,hem[k]+1 if k not in(2,9,10,18,26) else hem[k]+2,'a')   # its shadow on the stone
    for x,y in((19,-5),(20,-5),(21,-5),(24,-3),(25,-3),(26,-3),(44,-5),(45,-5),(20,-2),(21,-2)): g.px(x,y,'5')
    for x,y in((19,-4),(20,-4),(24,-2),(25,-2),(44,-4),(45,-4)): g.px(x,y,'3')
    g.stamp(25,4,EYE15)
    # the bowl, right of the middle: tarnished brass, blood in it; it slopped over, off the cloth's edge and down the lip
    g.stamp(36,-7,['..DEEEDC..','.DxxxxxxB.','DExrxxxxCB','CDExxxxCDB','.CDEDDDCB.','..BCCCBB..'])
    g.stamp(44,-3,['.xx...','xXXxx.','.XXXXx','.xXXx.','..XX..','..xX..','..xX..','..xx..','...x..','...x..','......','...x..'])
    # wax: a pool under each candle, curtains hung off the lip in runs of different lengths, then the fat candle itself
    for cx,runs in((6,{2:3,3:3,4:8,5:6,6:3,7:11,8:5,9:3,10:4}),(58,{54:4,55:3,56:10,57:4,58:3,59:7,60:5,61:3})):
        lo,hi=min(runs),max(runs)
        for x in range(lo+2,hi-1): g.px(x,0,'W')
        for x,b in runs.items():
            for y in range(1,b+1): g.px(x,y,'w' if y==1 and x%2 else 'W' if (runs.get(x-1,0)<y or y<3) else 'v')
            if b>4: g.px(x,b,'w'); g.px(x,b+1,'a')
            else: g.px(x,b,'v')
        g.stamp(cx-2,-4,['..k.','.wWv','wwWv','wwWv','wwWv','wwWv'])  # the candle: a plain fat drum, clear of its own spill
        for y in range(-2,1): g.px(cx+2,y,'b')                          # its shadow side on the slab
    g.stamp(12,-5,['.kv','wWv','wWv','vvv'])                  # a dead stub beside the left one
    g.stamp(52,-2,['wWv','vvv'])
    return g.out([(1,15,66,3),(3,18,62,1)])

# ---- the carpet: 2x6 tiles; the picture is columns 4..27, rows 1..94
EYE_C=['....77777....','..77sssss77..','77s1PrkrP1s77','7s11rrkrr11s7','77s1PrkrP1s77','..77sssss77..','....77777....']
def carpet():
    g=G(); under={}
    x0,x1,y0,y1=5,26,1,90
    for y in range(y0,y1+1): # the monks' runner: selvage, pale guard line, blue field with a worn cross-weave
        for x in range(x0,x1+1):
            d=min(x-x0,x1-x)
            c='m' if d==0 else 'n' if d==1 else 'u' if d==2 and h(x,y,1)>0.25 else 't' if d==2 else 'n' if d==3 else 'o'
            if d>3 and (y+(x//2)%2)%4==0 and h(x,y,2)>0.3: c='t'
            if d>3 and h(x//2,y//2,3)<0.12: c='n'
            under[(x,y)]=c; g.px(x,y,c)
    for x in range(x0+1,x1,2): # its fringe at the door
        if x in(11,19): continue
        for j in range(1,2+int(3*h(x,0,8))): g.px(x+(1 if j>2 and x%3==0 else 0),y1+j,'u' if j<3 else 't')
    # the cult's cloth over it: strips sewn end to end, each a little off the last
    strips=[(1,31,7,24,'3'),(32,58,6,24,'3'),(59,83,8,26,'3')]
    top=set()
    for a,b,l,r,_ in strips:
        for y in range(a,b+1):
            sl=round((y-a)*0.03)
            ll=l+sl+(1 if h(0,y//2,a)<0.18 else 0); rr=r+sl-(1 if h(1,y//2,a)<0.2 else 0)
            for x in range(ll,rr+1):
                c='3'
                if y%2==0 and h(x//4,y//2,5)<0.22: c='4'           # coarse sackcloth: loose patches of lit thread
                if h(x//2,y//3,6)<0.13: c='2'
                u=abs(x-15.5+1.2*math.sin(y*0.2))
                if u<3.6 and h(x//3,y//2,7)<0.45: c='4'  # trodden pale down the middle
                if x in(ll,rr): c='1' if x==rr else '2'
                elif x==ll+1 and h(x,y,9)>0.3: c='4'
                g.px(x,y,c); top.add((x,y))
        for x in range(l+1,r): # a sewn seam: folded lit edge, shadow, big pale stitches
            if (x,b) in top: g.px(x,b,'1'); g.px(x,b-1,'4')
            if x%4==1 and (x,b) in top and b<80: g.px(x,b,'q'); g.px(x,b-1,'q')
    # the door end in rags: strands of the red hang on over the blue
    for x in range(9,27):
        n=int(1+5*h(x//2,3,11))
        for j in range(n):
            if (x,84+j) in under: g.px(x,84+j,'3' if j<n-1 else '1')
        if n<4: g.px(x,83,'1' if n<2 else '3')
    def tear(cx,cy,rows): # '#' the blue shows, '+' torn lit lip, '-' the lip's shadow on the blue, '_' floor through both, ':' raw blue edge
        for j,r in enumerate(rows):
            for i,c in enumerate(r):
                p=(cx+i,cy+j)
                if p not in under: continue
                if c=='#': g.px(*p,under[p])
                elif c=='-': g.px(*p,'m')
                elif c=='+': g.px(*p,'5')
                elif c=='_': g.cut(*p)
                elif c==':': g.px(*p,'u')
                elif c=='|': g.px(*p,'4')
    tear(5,34,['..+++....','#------+.','########+','####::##+','##:__:#+.','###:_:#+.','#|####+..','#|###+...','.+++.....'])
    tear(17,61,['....++++..','..+-----##','.+-###|###','+-####|###','+-##::####','+-#:__:###','.+##:_:###','.+######.#','..+###+...','...+++....'])
    tear(11,26,['.++..','+--+.','+###+','.+##+','..++.'])
    g.stamp(9,11,EYE_C); g.stamp(9,46,EYE_C); g.stamp(11,73,EYE_C)
    # the middle eye trodden half away, the last one torn through its corner
    for x,y in((10,49),(11,49),(12,49),(12,48),(11,48),(10,50),(11,50),(12,50),(13,47),(14,47),(13,51),(12,51),(14,51),(13,52),(14,52),(11,47),(12,47),(9,49),(9,48)): g.px(x,y,'4' if h(x,y,3)<0.5 else '3')
    tear(20,73,['..++','.+-#','+-##','+-##','.+##','..++'])
    def scorch(cx,cy,rows):
        for j,r in enumerate(rows):
            for i,c in enumerate(r):
                p=(cx+i,cy+j)
                if c!='.' and p in g.g: g.px(*p,c)
    scorch(17,20,['..zz.z..','.zyyyzz.','zyyyyyyz','zyyJyyyz','.zyyyyz.','..zz.z..'])
    scorch(8,65,['.zzz..','zyyyz.','zyyyyz','.zyyz.','..z...'])
    for x,y in((21,3),(22,3),(21,4),(9,5),(19,8),(20,8),(8,20),(20,41),(12,58),(22,56)): # wax dripped off carried candles
        g.px(x,y,'W')
        if h(x,y,2)<0.6: g.px(x,y+1,'v')
    for x,y in((8,60),(8,61),(26,12),(26,13),(5,20),(5,21),(5,22),(26,48)): g.cut(x,y) # bitten edges
    return g.out([(5,91,23,2)])

# ---- the cult's banners: on the wall face, columns 0..15, rows -3..15
EYE_B=['...pppp...','.pprrrrpp.','pp1rkkr1pp','.qprkkrpq.','...qqqq...']
def rod(g):
    g.rect(1,-3,14,1,'j'); g.rect(1,-2,14,1,'h'); g.stamp(0,-4,['l','j','h']); g.stamp(15,-4,['l','j','h']) # rusted iron, knobbed ends
    for x in(2,4,8,11): g.px(x,-3,'K')                          # bare iron
def banner(torn):
    g=G()
    fold='245433443542' if not torn else '244534433452'
    hem=[13,14,15,14,13,14,15,15,14,13,14,12] if not torn else [14,13,14,12,10,9,10,8,8,6,7,5]
    for i in range(12):
        x=2+i
        for y in range(-1,hem[i]+1):
            c=int(fold[i])
            if y>9: c=max(2,c-(1 if h(i,y,2)<0.5 else 0))
            if y<=0: c=max(2,c-1)
            g.px(x,y,str(c))
        g.px(x,hem[i],'2' if i%3 else '1')
    for y in range(-1,16):
        if (2,y) in g.g: g.px(2,y,'1')
        if (13,y) in g.g: g.px(13,y,'1')
    rod(g)
    for x in(3,6,9,12): g.px(x,-3,'4'); g.px(x,-2,'3') # loops round the rod
    g.stamp(3,3,EYE_B)
    if torn:
        for x,y in((11,6),(12,6),(12,7),(11,7)): g.px(x,y,'2')
        g.px(13,6,'1')
        for x,y in((4,9),(4,10),(4,11),(4,12)): g.px(x,y,'1')           # a slit up the long tatter
        for x,y in((9,9),(9,10),(11,8)): g.px(x,y,'3')                 # threads off the tear
    else:
        g.stamp(5,9,['P....P','P.....'])                       # it weeps
        for x,y in((4,14),(10,14)): g.cut(x,y)
    return g.out([(3,15 if not torn else 12,11,1)])

# ---- the monks' white and gold banner, thrown down
def torn_banner():
    g=G(); tx,ty=11,-1                      # the pole's top; it runs down to the left, the cloth flies off to the right
    px,py=-0.74,0.67; fx,fy=0.93,0.37; det=px*fy-py*fx
    for y in range(-6,20):
        for x in range(-6,34):
            dx,dy=x-tx,y-ty-0.9*math.sin((x-tx)*0.42)          # the ripple in its edges
            u=(dx*fy-dy*fx)/det; v=(px*dy-py*dx)/det
            if not(0.4<=u<=12.6 and 0<=v): continue
            end=17-4.5*max(0,1-abs(u-6.5)/3.5)                  # two tails
            if u>9: end-=1.5
            if v>end: continue
            w=math.sin(v*0.72+u*0.12+0.6)
            c='Y' if w>0.1 else 'V' if w>-0.7 else 'U'
            if end-3.2<v<end-1.6: c='H' if w<0 else 'G'         # one gold stripe near the end
            if v<1: c='U'
            g.px(x,y,c)
    for x,y in list(g.g): # its own dark edge, below and right only
        for a,b in((0,1),(1,0)):
            if (x+a,y+b) not in g.g: g.px(x+a,y+b,'S')
    g.stamp(11,4,['..G..','.GHG.','GHHHG','.GHG.','..G..'])     # the monks' sun
    for x,y in((8,12),(9,12),(9,13),(19,7),(7,11),(15,12)): # boot dirt
        if (x,y) in g.g: g.px(x,y,'Z')
    for k in range(17): # the pole, over the cloth's sleeve: lit side, wood, dark side
        x,y=tx-round(k*0.74+0.2),ty+round(k*0.67)
        g.px(x,y,'l'); g.px(x,y+1,'j' if k%5 else 'i'); g.px(x+1,y+1,'h') if k>11 else 0
    g.stamp(11,-5,['..G.','.GEH','.GH.','GH..'])                 # gilded spearhead
    g.stamp(-3,10,['l...','.l..'])                              # splinters at the break
    g.stamp(-2,14,['.llll.','ljjjjl','.hhhh.'])                   # the piece that snapped off
    return g.out([(2,12,14,2),(12,13,12,2),(-1,16,6,1)])

PROPS={'altar_a':altar(),'d1carpet_a':carpet(),'cultban_a':banner(0),'cultban_b':banner(1),'monkban_a':torn_banner()}
USE={'altar':['altar_a'],'carpet':['d1carpet_a'],'banner':['cultban_a','cultban_b'],'torn_banner':['monkban_a']}
if __name__=='__main__':
    with open(os.path.join(ROOT,'js/data/d1p_sanctum.js'),'w') as f:
        f.write("// D1PASS props (Art 1 DRAFT, Dec 23): the sanctum's altar and carpet, the cult's banners, the monks' thrown banner (written by tools/d1props/sanctum.py).\n"
          "// D1SET[name] = {pal, rows, ox, oy, sh:[[x,y,w,h]...] soft shadows}; D1USE[kind or 'kind:opt'] = the names it picks from; D1ALL = kinds that change in every area.\n'use strict';\n")
        for n,p in PROPS.items():
            used={c for r in p['rows'] for c in r}-{'.'}; bad=used-set(PAL); assert not bad,(n,bad)
            f.write('D1SET.%s=%s;\n'%(n,json.dumps(dict(pal={c:PAL[c] for c in PAL if c in used},**p),separators=(',',':'))))
        for k,v in USE.items(): f.write('D1USE.%s=%s;\n'%(k,json.dumps(v)))
    for n,p in PROPS.items(): print(n,len(p['rows'][0]),'x',len(p['rows']),'at',p['ox'],p['oy'])
    if len(sys.argv)>1:
        from PIL import Image
        Z=8; im=Image.new('RGB',(150,104),'#23252e')
        def put(p,X,Y):
            for x,y,w,hh in p['sh']: im.paste('#17181f',(X+x,Y+y,X+x+w,Y+y+hh))
            for j,r in enumerate(p['rows']):
                for i,c in enumerate(r):
                    if c!='.' and 0<=X+p['ox']+i<150 and 0<=Y+p['oy']+j<104: im.putpixel((X+p['ox']+i,Y+p['oy']+j),tuple(int(PAL[c][k:k+2],16) for k in(1,3,5)))
        put(PROPS['altar_a'],4,12); put(PROPS['d1carpet_a'],70,2); im.paste('#4b4d58',(2,34,66,54)); put(PROPS['cultban_a'],8,37); put(PROPS['cultban_b'],32,37)
        put(PROPS['monkban_a'],10,66); im.paste('#5a6a50',(45,64,60,82))
        im=im.crop((0,0,104,104)); im.resize((104*Z,104*Z),0).save(sys.argv[1])
