"""D1PASS props (Art 1 DRAFT, Dec 23): the treasure chest (two takes), the half-buried lockbox and the monk's cage, at true size.
  python3 tools/d1props/chest.py [sheet.png]   -> js/data/d1p_chest.js (and a 6x sheet on the floor colour, beside a player-sized box)

RECIPE. Light from the top left; each edge a dark shade of its own material, never black.
 Chest A: a domed oak lid in long boards (lit at the crown, darker as it rolls to you), taller than the body under it; two dark iron
  straps run over lid and body in one line; an iron rim; one brass lock plate is the brightest spot.
 Chest B: the monks' strongbox: a flat lid whose TOP FACE you see, black oak in a tarnished brass frame with studs, a cross on the lid,
  a round lock plate, green in the corners. Low and wide.
 Open: the lid stands up behind (its dark inside, straps on it), a black mouth, the same front. Gold in it for a moment, then one coin.
 Lockbox: the same oak and iron, tilted, its lower half under clods of dug earth.
 Cage: a thick roof plate (top face + lit front edge), a floor plate you see the top of, dark thin back bars, lit two-pixel front bars.
  The bars leave one wide gap for the monk's bowed head: bald crown, ring of hair, pale face; pale hands; everything else brown and dark."""
import json, os, sys
ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0,os.path.join(ROOT,'tools/cryptprops'))
from draw import G
PAL={ # oak, dark iron, gold, tarnished brass, verdigris
 'a':'#21141a','b':'#3a2422','c':'#56362b','d':'#744a34','e':'#936240','f':'#b38152',
 'A':'#191822','B':'#2c2d3a','C':'#454858','D':'#666b7c','E':'#8f95a2',
 'm':'#4a3420','n':'#7d5c2e','o':'#b88d42','p':'#ecd083','k':'#0f0a10',
 'q':'#2b2520','r':'#4a4030','s':'#6f6040','t':'#948254','u':'#bcab74','v':'#48695c','w':'#2a2028','x':'#3b2c30','y':'#4d3a39',
 # dug earth
 '1':'#1f1614','2':'#35261f','3':'#4a3629','4':'#634a36',
 # cage: rust, habit, skin, hair
 'g':'#5a352a','h':'#855037','i':'#2a1a1c','j':'#4a2f28','l':'#694534','z':'#855b42',
 'P':'#80594e','Q':'#b48d76','R':'#dabb9e','S':'#efdabc','H':'#5c4538'}
def rect(g,x,y,w,h,c):
    for j in range(h):
        for i in range(w): g.px(x+i,y+j,c)
def fin(g,sh): o=g.out(); o['sh']=sh; return o
def rows(g,x,y,L):
    for j,r in enumerate(L):
        for i,c in enumerate(r):
            if c not in ' .': g.px(x+i,y+j,c)
SH=[[-7,1,16,2],[-6,3,14,1]]
A_BODY=[ # from the rim down
 'aDDCCDDpppDCCCBa',
 'aBBBBBBpknBBBBAa',
 'aedDCdeokndCBdca',
 'addDCddnnmdCBcba',
 'abbCBbbbbbbBBbaa',
 'aCcDCcccccbCBbBa',
 'aBBCBbccbbbBABAa',
 '.aaaaaaaaaaaaaa.']
def chest_a(two=False):
    g=G()
    rows(g,-8,-12,[
     '...aaaaaaaaaa...',
     '.aaeDEffffeDCaa.',
     '.aefEEffffeDCda.',
     'aeeeDDeeeeeDCdca',
     'accbCCcbbccCBbba',
     'aeddDCddeddCBdca',
     'addcDCddddcCBcba',]+A_BODY)
    if two: # an older one: a patched board, the right strap rusted
        for x,y in((-3,-7),(-2,-7),(-1,-7),(-3,-6),(-2,-6),(-1,-6)): g.px(x,y,'e' if y==-7 else 'c')
        g.px(-3,-7,'D');g.px(3,-10,'h');g.px(3,-7,'h');g.px(4,-6,'g');g.px(3,-1,'g')
    else: g.px(6,-8,'a');g.px(5,-9,'b');g.px(-6,0,'b')
    return fin(g,SH)
def gold(g,full,y):
    if full: rows(g,-6,y,['...n.opn.o..','.nopoopponn.','nooponoopoon'])
    else: g.px(3,y+2,'o');g.px(4,y+2,'n')
def chest_a_open(full):
    g=G()
    rows(g,-8,-17,[
     '...aaaaaaaaaa...',
     '.aaeDEeeeedDCaa.',
     '.aDDCCDDDDCCCBa.',
     'aDbbBBbbbbbBBbBa',
     'aCbaBAbaabbBAbBa',
     'aCaaBAaaaaaBAaBa',
     'aBkkAAkkkkkAAkAa',
     'aBkkkkkkkkkkkkAa',
     'aCkkkkkkkkkkkkBa',
     'aCkkkkkkkkkkkkBa',
     'aDDCCDDCCCDCCCBa',
     'aBBBBBBBBBBBBBAa',
     'aedDCdeopndCBdca',
     'addDCddoknbCBcba',
     'abbCBbbnnmbBBbaa',
     'aCcDCcccccbCBbBa',
     'aBBCBbccbbbBABAa',
     '.aaaaaaaaaaaaaa.'])
    gold(g,full,-10); return fin(g,SH[:1]+[[-6,2,14,1]])
SHB=[[-8,1,19,2],[-7,3,17,1]]
def chest_b(two=False):
    g=G()
    rows(g,-9,-12,[
     '.qqqqqqqqqqqqqqqq.',
     'qutttttuutttttttsq',
     'qtxyyyxutxyyyxxwsq',
     'qtyyyuuuuttsyxxwsq',
     'qtxxxxxutxxxxywwsq',
     'qtxyyyxutxxyyxwwsq',
     'qpuuuuuuuutttttttq',
     'qsrrrrrnnmrrrrrrqq',
     'qtsyyxnoponxxyxsrq',
     'qsryxxonkonxxxwrrq',
     'qsrxywonknmxywwrrq',
     'qsrwxwnonnmxwwwrqq',
     'qussttsnmmssstsssq',
     'qsrrrrrrrrrrrrrrqq',
     '.qq.qqqqqqqqqq.qq.'])
    for x,y in((-8,-7),(-8,0),(-7,1),(7,0),(7,-11),(7,-10),(-3,0)): g.px(x,y,'v')
    if two: g.px(-6,0,'v');g.px(-5,1,'v');g.px(4,-6,'v');g.px(5,-6,'r');g.px(3,-2,'x');g.px(6,-1,'v')
    return fin(g,SHB)
def chest_b_open(full):
    g=G()
    rows(g,-9,-18,[
     '.qqqqqqqqqqqqqqqq.',
     'qutttttttttttttssq',
     'qtwwwwwwwwwwwwwwsq',
     'qswxxwqwxxxwqxwwrq',
     'qswxwwqwxxwwqwwwrq',
     'qrwwwwqwwwwwqwwwrq',
     'qrkkkkkkkkkkkkkkrq',
     'qrkkkkkkkkkkkkkkqq',
     'qskkkkkkkkkkkkkkrq',
     'qskkkkkkkkkkkkkkrq',
     'qskkkkkkkkkkkkkkrq',
     'qpuuutuuuutttttttq',
     'qsrrrrrnnmrrrrrrrq',
     'qtsyyxnoponxxyxsrq',
     'qsryxxonkonxxxwrrq',
     'qsrxywonknmxywwrrq',
     'qsrwxwnonnmxwwwrqq',
     'qussttsnmmssstsssq',
     'qsrrrrrrrrrrrrrrqq',
     '.qq.qqqqqqqqqq.qq.'])
    for x,y in((-8,-13),(-8,-1),(-7,0),(7,-1),(7,-17)): g.px(x,y,'v')
    gold(g,full,-10); return fin(g,SHB)
MOUND=['...11111111111....','.1233444333332211.','123343323343332321','133222332223322331','.1233223332233221.','...1111..11111....']
def small(opened):
    g=G(); rows(g,-9,-4,MOUND)
    if not opened: rows(g,-6,-9,[
     '..aaaa......',
     '.aeDffaaaa..',
     'aeeDeeefDeaa',
     'aDDDpoeeDeda',
     'aBBBonDDDDCa',
     'acdCbbBBBBBa',
     '.bcCbdccCbba',
     '...33bbcCb4.',
     '..4433.3443.'])
    else: rows(g,-6,-13,[
     '..aaaa......',
     '.aeDeeaaaa..',
     '.aDDDDeeDea.',
     'aDbBbbDDDDCa',
     'aCaBaabbBbBa',
     'aCkAkkaaBaBa',
     'aCkkkkkkAkBa',
     'aDDkkkkkkkBa',
     'aBBDDDkkonBa',
     'acdCbbDDDDCa',
     '.bcCbdccCbba',
     '...33bbcCb4.',
     '..4433.3443.'])
    rows(g,4,-2,['.34','3443']); rows(g,-8,-1,['443'])
    return fin(g,[[-8,1,19,1]])
def cage():
    g=G()
    # floor plate: the top you see through the bars, then its thick front lip
    rect(g,3,18,26,8,'B')
    for x in range(4,28): g.px(x,18,'A')
    for x,y in((22,21),(23,21),(24,22),(19,24),(25,19)): g.px(x,y,'g')
    for x,y in((20,23),(21,23),(22,24),(20,20),(24,23),(25,23),(26,21)): g.px(x,y,'s')   # old straw
    # back bars
    for x in(5,10,15,20,25): rect(g,x,3,1,16,'C'); g.px(x,3,'A');g.px(x,4,'B')
    rect(g,4,10,24,1,'B')
    # the monk: knees drawn up, head bowed over them
    rows(g,5,6,[
     '....iiiii....',
     '...iSSSRRi...',
     '.iHSSSSRRQHi.',
     '.iHSSSRRRQHi.',
     '.iHHRRRRQHHi.',
     '.iHHHHHHHHHi.',
     '.iHRRQRQQPHi.',
     '..iRiRRiQPi..',
     '..zPRRQQPilj.',
     '.zlljPPPijllj',
     '.lljiiiiiijlj',
     'zljizziizzijj',
     'ljizlljizllij',
     'ljilljjilljij',
     'ljilljjiRRQli',
     '.jiljjiRQRPji',
     '.iiljjiiljji.',
     '..iljiiiljji.',
     '..QRRPiQRRPi.'])
    # front lip, posts and bars
    rect(g,2,26,28,1,'E');rect(g,2,27,28,2,'C');rect(g,2,29,28,1,'A')
    for x in range(20,29): g.px(x,26,'D')
    for x in(19,20,25): g.px(x,27,'h');g.px(x+1,28,'g')
    def bar(x,y0,y1,l='D',m='B'):
        for y in range(y0,y1): g.px(x,y,l);g.px(x+1,y,m)
    for x in(2,27): rect(g,x,3,3,23,'C'); [g.px(x,y,'E' if x==2 else 'D') for y in range(3,26)]; [g.px(x+2,y,'A') for y in range(3,26)]
    bar(6,3,26,'E'); bar(17,3,26,'E'); bar(22,3,26)
    for x,y in((6,8),(6,9),(17,22),(17,23),(22,8),(22,9),(22,10),(2,12),(2,13),(27,14),(28,15),(27,21),(17,6)): g.px(x,y,'h');g.px(x+1,y,'g')
    # the door (right half): rails and a padlock on its hasp
    for y in(5,14,24): rect(g,18,y,9,1,'D');rect(g,18,y+1,9,1,'B')
    rows(g,16,12,['.EEE.','AD.EA','AD.EA','noppn','nokon','nokom','mnnmm'])
    # roof plate: top face, lit front edge
    rect(g,3,-6,26,1,'B'); rect(g,2,-5,28,6,'C')
    for x in range(3,28): g.px(x,-5,'D')
    for y in range(-5,1): g.px(2,y,'D');g.px(29,y,'B')
    rect(g,2,1,28,1,'E');rect(g,2,2,28,1,'B');rect(g,3,3,26,1,'A')
    for x in range(21,30): g.px(x,1,'D')
    for x,y,w in((4,-2,4),(5,-1,2),(9,0,3)): rect(g,x,y,w,1,'g')
    for x in(6,10,20): g.px(x,1,'h')
    for y in(-4,-1): g.px(4,y,'E');g.px(5,y,'B')
    # ring standing on its boss
    rows(g,11,-11,['..BBB..','.BEEDB.','BEB.BCB','BD...CB','BDB.BCB','.BDCCB.','.ADCBA.','AADDCAA'])
    # its chain lies slack along the roof and drops over the front edge
    for x in range(18,26): g.px(x,-2,'A');g.px(x+1,-1,'B')
    rows(g,17,-3,['EE.EE.EE.','.DDD.DD.EE'])
    rows(g,25,-1,['.EA','.DA','EAD','EAD','.E.','.D.','EAD','EAD','.E.','.D.'])
    # one arm out between the bars, the hand open over the lip
    rows(g,2,17,['...lj','..zlj','.zlji','.zlj.','.iji.','..RQ.','..RQ.','..RP.','..RQ.','.SRQ.','.SRRQ','.RRQP','.Q.P.'])
    # a tin bowl, empty
    rows(g,9,26,['.AAAAAA.','AEEEEEEA','EkkkkkkD','AEEDDDCA','.ADDCCA.','..AAAA..'])
    return fin(g,[[4,3,24,16],[2,30,30,2],[30,5,2,25]])
PICS={'chest_A_shut':chest_a(),'chest_A_shut2':chest_a(True),'chest_A_full':chest_a_open(True),'chest_A_open':chest_a_open(False),
 'chest_B_shut':chest_b(),'chest_B_shut2':chest_b(True),'chest_B_full':chest_b_open(True),'chest_B_open':chest_b_open(False),
 'lockbox_shut':small(False),'lockbox_open':small(True),'cage':cage()}
def main():
    L=['// D1PASS props (Art 1 DRAFT, Dec 23): chests and the cage, as pixel pictures (numbers only; written by tools/d1props/chest.py).',
       '// D1SET[name] = {pal, rows, ox, oy, sh:[[x,y,w,h]...] soft shadows}; the chests are drawn live by drawChest (js/render.js), their ox,oy count from the chest\'s own spot.']
    for k,p in PICS.items():
        used=set(''.join(p['rows']))-{'.'}
        L.append("D1SET.%s=%s;"%(k,json.dumps(dict(pal={c:PAL[c] for c in sorted(used)},rows=p['rows'],ox=p['ox'],oy=p['oy'],sh=p['sh']),separators=(',',':'))))
    L.append("D1USE.cage=['cage'];")
    open(os.path.join(ROOT,'js/data/d1p_chest.js'),'w').write('\n'.join(L)+'\n')
    for k,p in PICS.items(): print(k,len(p['rows'][0]),'x',len(p['rows']),'at',p['ox'],p['oy'])
    if len(sys.argv)>1:
        from PIL import Image
        rgb=lambda h:tuple(int(h[i:i+2],16) for i in(1,3,5))
        im=Image.new('RGB',(150,74),rgb('#23252e'))
        def put(k,X,Y):
            p=PICS[k]
            for x,y,w,h in p['sh']:
                for j in range(h):
                    for i in range(w): q=(X+x+i,Y+y+j); im.putpixel(q,tuple(v*6//10 for v in im.getpixel(q)))
            for y,r in enumerate(p['rows']):
                for x,c in enumerate(r):
                    if c!='.': im.putpixel((X+p['ox']+x,Y+p['oy']+y),rgb(PAL[c]))
        for i,k in enumerate(['A_shut','A_shut2','A_full','A_open']): put('chest_'+k,12+i*22,22)
        for i,k in enumerate(['B_shut','B_shut2','B_full','B_open']): put('chest_'+k,12+i*22,46)
        put('lockbox_shut',12,66);put('lockbox_open',36,66);put('cage',108,18)
        im.paste(rgb('#5c6b52'),(92,48,107,66))
        im.resize((im.width*8,im.height*8),0).save(sys.argv[1])
if __name__=='__main__': main()
