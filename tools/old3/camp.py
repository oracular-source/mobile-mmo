"""OLD3 props (Art 1 helper "camp", Dec 24): the hunter's camp and the woodcutters' things in Wolfwood, as pixel pictures at true size.
Run from the repo root: python3 tools/old3/camp.py [sheet.png] -> writes js/data/o3_camp.js (and, with a path, a sheet at 6x on dark ground).
Coordinates are pixels from the object's tile corner. Light from the top left; every edge is a dark shade of its own material, no black.
Sizes and base lines are those of the old drawings (the hitboxes are read off the picture).

STORIES. Camp: the cot's blanket thrown back, needles and leaves blown over it; a wolf pelt half scraped, one corner's lacing snapped, the
 scraper still hanging there; two rabbits on the tripod, the lower half of one bitten off; the axe stuck in a log he never finished; one trap
 shut on a chewed-off paw. On the trail: his cloak with him still in it, his hand reaching for the horn. Woodcutters: the saw in the cut with
 a cobweb on it, the stack grey and mossy with one stake snapped, a mug on a stump."""
import json, os, random, sys
ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BARK={'a':'#231815','b':'#38271f','c':'#50392b','d':'#6d4f39','e':'#8d6b4c','f':'#ab8661'}
GREY={'a':'#24211f','b':'#3a3632','c':'#544e47','d':'#706960','e':'#8f877a','f':'#aca391'}     # bark and boards left out for years
CUT={'m':'#6f4d31','O':'#9c7447','N':'#c49c66','p':'#e3c793'}                                 # fresh-cut wood
CUTG={'m':'#5b5348','O':'#80776a','N':'#a69c89','p':'#c9bfa8'}                                # the same gone grey
MISC={'k':'#15110f','K':'#201a16',                                                             # deep holes
 'R':'#d0bc8e','r':'#8d784f',                                                                  # rope
 'g':'#24262f','h':'#434752','i':'#6b717d','I':'#989ea6','T':'#c9cccb','u':'#6a3b25','U':'#94572f', # iron, rust
 'v':'#26351f','w':'#3f5529','x':'#63793a','y':'#8c9c55',                                      # moss
 'E':'#5d5143','F':'#94866c','G':'#c0b292','H':'#e2d7ba',                                      # bone
 'q':'#34120f','Q':'#54201a','S':'#743028',                                                    # old blood
 'l':'#a8702c','L':'#d09a48',                                                                  # dead leaves
 'W':'#d9d3c0','V':'#a8a08c'}
HIDE={'1':'#4a2f22','2':'#76503a','3':'#9c7250','4':'#bd936a','5':'#d9b58a'}
WOOL={'6':'#2b2f3a','7':'#474d5a','8':'#676e7b','9':'#8b929c','0':'#b1b6ba'}
FUR={'s':'#3a332f','t':'#5e554d','z':'#83786a','Z':'#aca08c'}

class P:
    def __init__(s): s.g={};s.fl={}
    def px(s,x,y,c): s.g[(x,y)]=c
    def cut(s,*ps):
        for p in ps: s.g.pop(p,None)
    def rect(s,x,y,w,h,c):
        for j in range(h):
            for i in range(w): s.g[(x+i,y+j)]=c
    def put(s,x,y,rows):
        for j,r in enumerate(rows):
            for i,c in enumerate(r):
                if c not in '. ': s.g[(x+i,y+j)]=c
    def line(s,x0,y0,x1,y1,c,c2=None): # c2: the shaded pixel just right of (or under) it
        n=max(abs(x1-x0),abs(y1-y0),1);steep=abs(y1-y0)>=abs(x1-x0)
        for i in range(n+1):
            x=round(x0+(x1-x0)*i/n);y=round(y0+(y1-y0)*i/n);s.g[(x,y)]=c
            if c2: s.g[(x+1,y) if steep else (x,y+1)]=c2
    def floor(s,x,y,rows):
        for j,r in enumerate(rows):
            for i,c in enumerate(r):
                if c not in '. ': s.fl[(x+i,y+j)]=c
    def out(s,pal,sh=()):
        xs=[x for x,_ in s.g];ys=[y for _,y in s.g];x0,x1,y0,y1=min(xs),max(xs),min(ys),max(ys)
        rows=[''.join(s.g.get((x,y),'.') for x in range(x0,x1+1)) for y in range(y0,y1+1)]
        fl=[]
        for y in sorted({y for _,y in s.fl}):
            r=sorted(x for x,b in s.fl if b==y);fl.append([r[0],y,''.join(s.fl.get((x,y),'.') for x in range(r[0],r[-1]+1))])
        al={**BARK,**CUT,**MISC,**HIDE,**WOOL,**FUR,**pal};used=set(s.g.values())|set(s.fl.values())
        d=dict(pal={k:al[k] for k in sorted(used)},rows=rows,ox=x0,oy=y0,sh=[list(q) for q in sh])
        if fl: d['floor']=fl
        return d

# ---- the camp ----
def cot(): # 28 px wide over one tile
    g=P();X=-6
    for x in(X+3,X+21): # crossed legs
        g.line(x,11,x+4,14,'b');g.line(x+4,11,x,14,'d')
    g.rect(X+1,1,26,1,'c');g.rect(X+1,2,26,8,'3');g.rect(X+1,2,26,1,'2')
    for y in range(3,10): g.px(X+1,y,'4');g.px(X+26,y,'1')
    g.rect(X+3,8,7,1,'4');g.put(X+5,7,['222','.2.'])   # the hide sags where he lay
    g.put(X+9,1,[ # the blanket, thrown back: pale turned edge, folds running across
     '...0999999999999..',
     '..0098887888788897',
     '.00988878888788876',
     '.09887788887788876',
     '09988878887888766.',
     '09888788878887877.',
     '99887888788878876.',
     '98878887888788766.',
     '.8788878887887876.'])
    g.rect(X,10,28,1,'e');g.rect(X,11,28,1,'b');g.px(X,1,'d');g.px(X+27,1,'c') # rails
    for y in range(1,10): g.px(X,y,'d' if y%3 else 'c');g.px(X+27,y,'b')
    g.put(X+16,10,['9889889','7878876','7867876','6766.66','.6...6.']) # a corner of it dragged down over the rail
    g.put(X+2,1,['.zZZZz.','zZZzZzt','zZzzztt','tzzttzs','.tsssss']) # rolled fur for a pillow
    g.put(X+9,11,['.24.24','.23.23','133133','111111']) # his spare boots
    g.put(X+13,4,['L.','lL']);g.px(X+22,3,'l');g.px(X+23,3,'L');g.px(X+20,7,'L');g.px(X+5,5,'x') # leaves blown over it
    g.floor(X+25,14,['l.L']);g.floor(X+8,15,['L'])
    return g.out({},[(-4,13,25,2)])

def rack(): # 32 wide, y -15..13
    g=P()
    # wolf pelt, flesh side out, head up, legs to the corners; the left half scraped pale, the right still raw; dark fur round the rim
    pelt=['.........tt..tt.........',
          '.........t3tt2t.........',
          '..tt.....t4433t.....tt..',
          '.t43t....t5432t....t32t.',
          '.t443tt.tt5432tt.tt322s.',
          '..t4443ttt54322tt3322s..',
          '...t5444445543322222s...',
          '....t55544454322S22s....',
          '.....t554445432222s.....',
          '.....t5455443222Ss......',
          '.....t5545443S222s......',
          '.....t554544322S2s......',
          '....t5545444322222s.....',
          '...t5554445433222S2s....',
          '..t4444t4454322ts322s...',
          '.t444tt.t54432ss.s322s..',
          '.t43t....t443ts...s32s..',
          '..tt......tzts.....ss...',
          '..........tzts..........',
          '...........zt...........']
    pelt=[(q[1:9]+q[8]+q[9:18]+q[17]+q[18:-1] if 5<j<15 else q) for j,q in enumerate(pelt)] # a broad body
    g.put(4,-12,pelt)
    for a,b in(((3,-12),(6,-9)),((28,-12),(25,-9)),((28,5),(25,3)),((14,-13),(14,-12)),((18,-13),(18,-12)),((3,-3),(8,-2)),((28,-4),(23,-3))): g.line(*a,*b,'R')
    g.put(5,2,['tt.','43t','.32']) # the corner that broke loose curls in...
    g.put(3,3,['R','R','r','R','r']) # ...its lace hanging from the pole
    # the frame: two poles stuck in the ground, two lashed across them, ends sticking out
    for x in(2,28):
        for y in range(-15,14): g.put(x,y,['ed' if x==2 else 'dc']);g.px(x+2,y,'b') if x==28 else g.px(x-1,y,'b' if y%7 else 'c')
        g.px(x,-15,'N');g.px(x+1,-15,'O');g.px(x,-4,'b');g.px(x+1,9,'b')
    for y in(-13,8):
        for x in range(0,32): g.px(x,y,'f' if (x*3+y)%11<6 else 'e');g.px(x,y+1,'c' if x%9 else 'b')
        g.px(31,y,'O');g.px(0,y,'e')
    for x in(1,27):
        for y in(-14,7): g.put(x,y,['R..r','.Rr.','.rR.','r..R']) # lashings
    g.put(0,12,['dcccb','cbbba']);g.put(27,12,['dcccb','cbbba']) # feet
    g.put(17,10,['r..','R..','deb']);g.put(17,12,['iII','.hi']) # the scraper, hung on a cord from the bar
    g.cut((17,12)) ;g.put(16,12,['iIII','.hhi'])
    g.floor(8,14,['5..4...Z.4','..4..z...Z..5']) # scrapings and hair under it
    return g.out({},[(2,12,28,3)])

RABBIT=['..R..','.Z.z.','.ZWz.','ZZzzt','ZZZzt','ZZzzt','.Zzzt','.Zzt.','z.Zz.','.ZZzt','.Zkzt','..z.t','..z.t','..t.s']
HALFRAB=['..R..','.Z.z.','.ZWz.','ZZzzt','ZzZzt','QzSzQ','.SHQ.','.QS.H','..Q..','..q..']
GROUSE=['..r..','..L..','fNfNe','.efd.','.fNed','fdNdc','ecfcb','c.ed.','..Q..','..L..']
def tripod(): # feet on y 15, tip at y -16
    g=P()
    g.floor(3,13,['..q.QqQ.q','.qqqQqqqqq.','..q..qq..']) # what dripped, soaked in
    g.line(8,-14,9,12,'c','b') # the back leg
    g.line(1,-11,16,-11,'e','b');g.px(1,-11,'O');g.px(16,-11,'N') # cross-stick
    g.line(9,-16,1,15,'f','c');g.line(8,-16,15,15,'e','b')
    g.put(2,-10,RABBIT);g.put(11,-10,HALFRAB)
    for y in range(-9,1): # dark between the poles so the bird stands out
        for x in range(6,12): g.g.pop((x,y),None)
    g.line(9,1,9,12,'c','b');g.put(6,-10,GROUSE)
    g.put(6,-15,['.Rrr.','RrRRr','.rRr.']) # lashing
    g.px(6,-16,'e');g.px(10,-16,'e')
    g.floor(12,14,['Z.S'])
    return g.out({},[(2,14,14,2)])

def block(): # pile at x 1..21, the block at 22..31, handle up to 34,-6
    g=P()
    def billet(x,y,w,end,tone='edcb'): # a split log lying across: bark, or its pale split face; one end shown
        for i in range(w):
            for j,c in enumerate(tone): g.px(x+i,y+j,c)
        if end=='r': g.put(x+w-3,y,['NpN','pOp','NOO','.mm'])
        if end=='l': g.put(x,y,['NpO','pOp','NpO','mm.'])
    F='pNOm'
    billet(1,11,12,'l');billet(12,11,10,'r',F)
    billet(2,7,11,'',F);billet(12,7,9,'r')
    billet(3,3,8,'l');billet(10,3,8,'',F)
    billet(6,0,9,'r')
    for x,y in((5,8),(9,7),(14,4),(15,12),(18,12)): g.line(x,y,x+3,y,'O') # grain on the split faces
    for x,y in((6,12),(9,13),(15,8),(6,4),(8,1),(10,1)): g.line(x,y,x+1,y,'c')
    for x,y in((12,11),(12,7),(10,3)): g.put(x,y,['c','a','a','a']) # the gap where two logs meet
    g.put(6,-1,['.xy.','wxxw']);g.put(1,10,['yx','.w']);g.put(18,6,['.WV','WVV']) # moss, a shelf of fungus: nobody has touched it
    # the block, and the log he had half split standing on it
    g.put(22,5,['..eNNNNNd.','.eNpNppNOd','.eNppOppOd','.dmNNNNOmb','.ddmmmmcbb','.edcdcdcbb','.edcdcdcba','.edbdcdbba','.edcdcdcba','eddcdcdcba','dccbbcbbba'])
    g.put(24,-1,['.pNpN.','pNOkpN','ONkONO','edNkcb','edcNcb','edcdcb','edcdcb','.cbcb.'])
    g.put(26,-4,['...iI.','.iIIih','IIiihg','Tihhg.','.Tg...']) # the axe head, bitten in
    g.line(31,-5,35,-10,'f','c');g.px(36,-10,'e');g.px(35,-10,'N')
    g.floor(19,15,['N..p.N..O.p..N']);g.floor(20,16,['..N..p...N'])
    return g.out({},[(1,14,31,2)])

def remains(): # 32 x 16, flat; never blocks
    g=P()
    g.floor(1,7,['....qqqqqqqqqqqqqqq','..qqqqqqqqqqqqqqqqqqq','.qqqqqqqqQqqqqqqqqqqqqq','qqqqqqqqqqqqqqqqqqqqqq','.qqqqqqqqqqqqqqqqqqq','...qqqqqqqqqqqqqqqqqq','.....qqqqqqq..qqqq'])
    g.put(1,3,[q[::-1] for q in [ # the cloak (written hood first, laid down mirrored: his head toward the horn), torn open across the back
     '...yxxx...........',
     '.yxxwwxx..xxx.....',
     'yxwwvvwxxxwwwxx...',
     'xwvKKKvwxwwvwwwxx.',
     'xwKGHHKwwwvvwwvwxx',
     'xvKHHHHvwvvwwvvwwx',
     'wvKkHkHvvwwQSQvwwv',
     'wvKHGHGvwwQHqHQwwv',
     '.vwKFKvwwvqGqGqvwv',
     '.vvwwvvwvvwQqQvvv.',
     '...vvv.vvvwwvvvv..',
     '..........vvv.....']])
    g.put(10,8,['L']) # the brass clasp
    g.put(13,12,['.xx.','xwwx','.vv.']);g.line(16,13,20,12,'H');g.line(16,14,20,13,'F') # his arm out of the sleeve...
    g.put(20,10,['..H.','GH.H','HGH.','.FGH','..G.']) # ...and the hand, short of the horn
    g.put(24,9,['.....HG','H...HGF','HLHHGFE','GLGGFE.','.lFE...'])
    g.put(16,0,['fe......','.efe....','...eec..','....edNO']);g.put(25,4,['NOd...','.eddf..','...cdee','......f']) # the bow, snapped
    for x,y in((17,2),(19,3),(20,5),(21,6),(22,6),(24,7),(25,7)): g.px(x,y,'V') # its string
    for x,y in((29,1),(32,14)): g.floor(x,y,['.K.','K.K','.K.','KKK']) # wolf prints going away
    g.floor(8,15,['w','.'])
    return g.out({},[(3,13,15,2)])

# ---- the woodcutters ----
def sawlog(): # 48 wide, y -8..15
    g=P();r=random.Random(4)
    tone=['e','f','e','d','d','c','c','b','b','a']
    for x in range(1,43):
        for y,c in enumerate(tone): g.px(x,3+y,c)
    for y in(4,5,6,7,8,9,10,11): # bark: long broken plates
        x=1+r.randint(0,3)
        while x<41:
            n=r.randint(2,5);i='abcdef'.index(tone[y-3])
            for k in range(x,min(43,x+n)): g.px(k,y,'abcdef'[max(0,i-1-(y%2))])
            x+=n+r.randint(2,5)
    g.cut((1,3),(1,12));g.px(1,4,'c')
    g.put(41,3,['..dNNd.','.dNpNOd','.NpOONO','dNOppOO','dpONpON','dpONmON','dNOppOO','.NpOONO','.dNpNOb','..dOOb.']) # cut end
    g.put(5,1,['ONd','edc']);g.put(36,1,['NOd','edc']) # two lopped branches
    for x,y,s in((2,2,'.xyx.'),(1,3,'xyyxxw'),(1,4,'wxxw.w'),(13,2,'.yx.'),(12,3,'xxyxxw'),(14,4,'wxw'),(33,3,'yxxw'),(34,4,'ww')): g.put(x,y,[s]) # moss along the top
    g.put(5,9,['WWV','.VV']);g.put(9,11,['WV']) # shelf fungus
    # the cut runs a little slantwise; the saw stands in it, one grip toward you, one beyond the log
    for i in range(10): g.put(22+(9-i)//3,3+i,['mkkN'])
    g.put(17,-2,[ # the blade: back edge lit, teeth hanging clear of the log at both ends
     '.............iIII.',
     '..........iIIIiiig',
     '.......iIIIiiiihT.',
     '....iIIIiiUiihg.T.',
     '.iIIIiiiiiuhhg....',
     'IIiiiiiUUihhg.....',
     'hiiiuuihhhg.......',
     'Thihhhhg..........',
     '.T.Tg.............'])
    g.put(15,-1,['pN.','NOm','NOm','NOm','NOm','NOm','NOm','NOm','.mb']) # grips
    g.put(33,-8,['pN.','NOm','NOm','NOm','NOm','NOm','NOm','.mb'])
    for x,y in((32,-7),(31,-6),(30,-5),(29,-4),(28,-3),(32,-4),(31,-4)): g.px(x,y,'V') # a cobweb from grip to blade
    g.floor(17,13,['..O.NNpN.N.O','.ONNpNNpNNO.N','...O.N.NO..']) # sawdust
    g.put(8,12,['.pN.','NNOm']) # a wedge
    return g.out({},[(2,12,45,3)])

def stack(): # 32 wide, y -9..14
    g=P();r=random.Random(8)
    def log(x,y,w,off):
        t='fedcba'
        for i in range(w):
            for j in range(6): g.px(x+i,y+j,t[j] if not(i==0 and j in(0,5)) else 'c')
        for _ in range(w//4):
            i=x+r.randint(1,w-7);j=r.randint(1,3)
            for k in range(r.randint(2,4)): g.px(i+k,y+j,t[j+1])
        g.put(x+w-4,y,['.ONO.','ONpNO','NpmpN','NpmNO','ONNOm','.mmm.']) # the end, one ring and the heart
    log(7,-8,17,0);log(3,-3,20,0);log(9,-3,18,0);log(1,2,22,0);log(5,2,24,0);log(0,8,20,0);log(3,8,27,0)
    for x,y,s in((8,-9,'.xyyx.'),(8,-8,'xyxxxw'),(10,-7,'wxw'),(3,-3,'xyx'),(3,-2,'wxxw'),(15,-3,'yxw'),(1,2,'yx'),(1,3,'xxw'),(2,8,'xyx'),(3,9,'ww')): g.put(x,y,[s])
    for y in range(-4,14): g.put(6,y,['edb']) # the stake that holds
    g.put(6,-5,['ON.'])
    for y in range(7,14): g.put(22,y,['edb']) # and the one that snapped
    g.put(22,5,['p.N','NO.'])
    g.put(12,9,['WWV','.VV']);g.put(15,11,['WV']);g.put(17,-1,['WV','.V'])
    return g.out({**GREY,**CUTG},[(1,13,31,3)])

STUMP=['...eNNNNNe...','.eNNpppNNNe..','.NNpNNNNpNOd.','.NpNOppONpOd.','.ONpNNNNpNOd.','.dmONNNNOOmb.','.edmmmmmmcbb.','.edcdbcdbcba.','.edcdbcdbcba.','eedcdbcdbcbba','ddcbdbcbbccba','dc..cb..b..ba']
def stump(kind):
    g=P();g.put(2,3,STUMP);pal={}
    sh=[(3,12,13,3)]
    if kind=='moss': # by the road: soft, green, a family of toadstools at its foot
        for x,y,s in((3,4,'yx'),(3,5,'xxw'),(3,6,'xw'),(3,7,'wxw'),(4,8,'xw'),(3,9,'ww'),(3,10,'w'),(10,3,'xy'),(11,4,'yx'),(11,8,'xw'),(2,12,'xxw'),(12,12,'xw')): g.put(x,y,[s])
        g.put(9,9,['.5...','455..','.W.5.','.W455','.V.W.']) # caps with pale stems
    elif kind=='rot': # out in the blight: hollow, grey
        pal={**GREY,**CUTG}
        g.put(4,4,['.mkkm.','mkkkkkm','kKKkkkk','.kkKKkm','..mkm.']);g.put(3,9,['.k','kk','k.'])
        g.cut((3,4),(5,3),(6,3),(10,3));g.put(12,8,['WW','.V']);g.put(11,11,['WWV']);g.put(4,3,['O']);g.put(8,2,['N','p']);g.put(13,6,['e'])
    elif kind=='hinge': # by the saw log: the strip that tore as the tree went over still stands up
        pal={**GREY,**CUTG}
        g.put(9,-1,['..N.','.pN.','.pNO','pNNO','pNOm','NOm.']);g.put(4,5,['mm','Om']) # axe bite on the other side
        g.floor(0,14,['N.p','.O']);g.floor(13,15,['p.N'])
    elif kind=='mug': # the woodcutters' table: a mug, a heel of bread gone to crumbs, a knife stuck in
        pal={**GREY,**CUTG}
        g.put(4,1,['.iIi.','ikkkh','iIihh','iIihh','.hhg.'])
        g.put(2,2,['h','.','h'])
        g.put(10,-1,['24','24','iI','Ii','.g']);g.put(9,6,['5'])
    elif kind=='cult': # chapel yard: the cult cut its eye into it and left a candle to burn down
        g.put(4,4,['..SSSS..','SS0qq0SS','S.0qq0.S','.SSSSSS.'])
        g.put(11,1,['.k.','.WV','WWV','.VV']);g.put(12,5,['V','V'])
        pal={'S':'#8a2e28','q':'#4a1214','0':'#d9d3c0'}
    return g.out(pal,sh)

# ---- traps ----
def trap_shut(): # shut on a paw its owner chewed off
    g=P()
    g.put(0,3,[
     '.........QHS....',
     '........zZSQ....',
     '.......zZzt.....',
     '...T.T.ZzTt.....',
     '..iTiTiTzTtTi...',
     '.iIhThThThThIi..',
     '.ihgIgIgIgIghh..',
     '.hiIIIIIIIIIih..',
     'uihhuhhhhhuhhhig',
     'hIIiih.SQ.iIIihg',
     '.hhhg.ZZzt.hhhg.',
     '......ztzs......'])
    g.floor(6,14,['.q.qQ','qq.q'])
    g.floor(14,13,['h.','.i','h.'])
    return g.out({},[(1,12,14,2)])
def trap_open():
    g=P()
    g.put(0,3,[
     '.....T..T..T....',
     '...T.hiIiIih.T..',
     '..TiIhKKKKKhiIT.',
     '..iiKKKKKKKKKih.',
     '.TIhKKhiIihKKhIT',
     'hiIKKKiIIihKKKIi',
     'IIhKKKhiihgKKKhI',
     'uihTKKKhhgKKKThh',
     '.uhiTKKKKKKKThu.',
     '...hiITiITiIhg..',
     '.....hhuhhhg....'])
    g.put(5,7,['L']);g.put(9,8,['lL']) # a leaf blown in on the plate
    g.floor(-3,13,['.i','h.','.ih.h.i'])
    return g.out({},[(2,13,12,2)])

# ---- bones ----
SKULL=['.FGGF.....','FGHHHGFF..','GHKKHHHHGF','GHKKHGGGHG','.FHHGEKEFK','..EFFE.FE.']
def ribs(g,n,x0,y,broken=()):
    for i in range(n): # the cage: bent ribs, dark between
        x=x0+i*3;L=[4,6,7,7,6,5][i%6]
        for j in range(L):
            q=x+(-1 if 1<j<L-1 else 0)
            if i in broken and j>2: break
            g.px(q,y+1+j,'H' if j<3 else 'G' if j<L-1 else 'F');g.px(q+1,y+1+j,'E')
def deer(kind):
    g=P()
    if kind=='grey': # in the blight: picked clean, fungus coming up through it
        g.floor(5,7,['KKKKKKKKKKKKKKKK','KKKKKKKKKKKKKKKKK','.KKKKKKKKKKKKKKK','..KKKKKKKKKKKK'])
        ribs(g,6,7,5,(4,))
        for x in range(3,23): g.px(x,5,'H' if x%3 else 'F');g.px(x,4,'G' if x%3==1 else '.') if x%3==1 else None
        g.put(1,4,['.GG.','GHKG','FGGF','.EF.'])                      # hips
        g.put(21,4,SKULL)
        g.line(22,4,18,-2,'G');g.line(20,1,17,2,'F');g.line(19,-1,20,-3,'G');g.line(18,-2,15,-2,'F') # antlers, tines
        g.line(24,3,26,-2,'H');g.line(25,1,28,0,'G');g.line(26,-2,24,-4,'H');g.line(26,-2,29,-3,'G')
        g.put(0,11,['.GG......','GHHGGGGHG','.F.....GF']);g.put(20,12,['GGHHG']) # a leg
        for x,y in((10,11),(17,12),(4,8)): g.put(x,y,['WWV','.V.'])
    else: # by the road: not so old. A rag of hide, and the hunter's arrow still in it
        g.floor(4,8,['qqqqqqqqqqqqqqqqqq','qqqqqqqqqqqqqqqqqqq','.qqqqqqqqqqqqqqqqq','..qqqqqqqqqqqqqq','....qqqqqqqq'])
        ribs(g,5,8,5)
        for x in range(4,23): g.px(x,5,'H' if x%3 else 'F')
        g.put(1,4,['..zz.....','.z323t.t..','z3222tt.1.','2322t1....','.2121.t...','t.21......','..t.......']) # hide over the haunch
        g.put(22,4,SKULL)
        g.line(23,4,20,-2,'G');g.line(21,1,18,1,'F');g.line(20,-2,17,-3,'F')
        g.line(25,3,26,0,'H');g.px(27,-1,'N') # one antler snapped short
        g.line(14,7,19,-3,'f','c');g.put(19,-6,['W.S','WSW','WS.','.S.']) # the arrow, its fletching
        g.put(4,12,['GHHGGGHG','F.....GF']);g.floor(22,12,['3.2']);g.floor(24,14,['2'])
    return g.out({},[(4,11,24,2)])

# ---- the monks' banner ----
def banner(kind): # white, the gold sun; snapped pole, swallowtail, a rip
    g=P();pal={'W':'#e0d9c6','V':'#bdb5a2','E':'#8f887b','K':'#625c58','l':'#8a6e1c','L':'#cfa52c'}
    T='WWVEWWWVEWVEK'
    for i in range(13):
        x=1+i;top=4+(i>3)+(i>8);bot=14-{4:1,5:3,6:4,7:2}.get(i,0)-(1 if i in(0,11) else 2 if i==12 else 0)
        if i==9: bot-=5 # the rip
        for y in range(top,bot+1):
            c=T[(i+(y>9))%13];g.px(x,y,{'W':'V','V':'E','E':'K','K':'K'}[c] if y in(top,bot) else c)
    g.put(4,7,['..l.l..','.LLL...','lLLLLl.','.LLL...','..l.l..'])
    if kind=='eye': # the cult's eye daubed over the sun, and it ran
        g.put(2,7,['..SSSSS..','SSVqqVSS.','S.VqqV.SS','.SSSSSS..']);g.px(5,11,'S');g.px(5,12,'S');g.px(8,11,'S')
        pal.update(S='#9a3028',q='#3c1014')
    g.line(0,2,15,6,'e','b');g.line(1,2,14,5,'e');g.px(0,2,'f');g.px(0,3,'d');g.put(14,4,['.N','NO','.N']) # pole, splintered
    for x in(3,8,12): g.put(x,2+x//4,['R','r','r']) # ties
    return g.out(pal,[(1,13,14,2)])

# ---- toadstools ----
def toads(kind):
    g=P();pal={'1':'#6a4838','2':'#96684a','3':'#c08c62','4':'#dcb88c','W':'#d8d0b8','V':'#9d947d'}
    big=['.343.','23432','12221','..W..','..V..'];small=['.4.','232','.W.'];tip=['34','.V']
    if kind=='ring': # the ring, with a small skull in the middle
        for x,y,s in((8,2,small),(3,4,small),(12,5,big),(0,8,big),(12,11,small),(6,12,small)): g.put(x,y,s)
        g.put(6,7,['GHG.','HKHG','GHKF','.E.E'])
    elif kind=='log': # on a rotten branch
        g.put(0,10,['edddcddcccddccb.','dccbccbbccbbccbb','.bab.aabb.aab.a.']);pal.update({k:GREY[k] for k in 'abcdef'})
        for x,y,s in((2,6,big),(7,8,small),(10,5,big),(14,8,tip)): g.put(x,y,s)
    else:
        for x,y,s in((3,5,big),(8,3,big),(7,8,small),(11,9,big),(2,11,small),(14,6,tip)): g.put(x,y,s)
    return g.out(pal,[(2,13,12,2)])

def build():
    S={'cot':cot(),'drying_rack':rack(),'game_rack':tripod(),'chop_block':block(),'hunter_remains':remains(),'saw_log':sawlog(),'log_stack':stack(),
       **{'stump_'+k:stump(k) for k in('moss','rot','hinge','mug','cult')},'trap_shut':trap_shut(),'trap_open':trap_open(),
       'deer_grey':deer('grey'),'deer_road':deer('road'),'banner_eye':banner('eye'),
       **{'toads_'+k:toads(k) for k in('ring','log','tuft')}}
    S={'o3_'+k:v for k,v in S.items()}
    # o3Prop picks list[(x*7+y*3)%length]; the lists are ordered so each spot on the map gets the one that suits it.
    U={**{'wolfwood/'+k:['o3_'+k] for k in('cot','drying_rack','game_rack','chop_block','hunter_remains','saw_log','log_stack')},
       'wolfwood/stump':['o3_stump_moss','o3_stump_hinge','o3_stump_mug','o3_stump_rot'],'chapel/stump':['o3_stump_cult'], # 43,37 | 49,14 | 45,17 | 21,20
       'wolfwood/trap':['o3_trap_shut','o3_trap_open'],'wolfwood/deer_bones':['o3_deer_grey','o3_deer_road','o3_deer_road'],
       'wolfwood/torn_banner':['o3_banner_eye'],
       'wolfwood/toadstools':['o3_toads_tuft','o3_toads_log','o3_toads_ring','o3_toads_ring','o3_toads_ring','o3_toads_ring','o3_toads_ring']}
    return S,U
def write(S,U):
    js=['// OLD3 props, made by tools/old3/camp.py (do not hand-edit). Format: see js/data/d1p_tables.js and d1Prop in js/area.js.',"'use strict';"]
    js+=['D1SET[%s]=%s;'%(json.dumps(k),json.dumps(v,separators=(',',':'))) for k,v in S.items()]
    js+=['O3USE[%s]=%s;'%(json.dumps(k),json.dumps(v)) for k,v in U.items()]
    open(os.path.join(ROOT,'js/data/o3_camp.js'),'w').write('\n'.join(js)+'\n')
def sheet(S,path,dim=.6):
    from PIL import Image
    im=Image.new('RGB',(236,200),'#33342a');x,y,h=8,22,0
    rgb=lambda c:tuple(int(c[i:i+2],16) for i in(1,3,5))
    for k,t in S.items():
        w=len(t['rows'][0])
        if x+w+10>236: x=8;y+=40
        X,Y=x-t['ox'],y
        for a,b,c,d in t['sh']: im.paste((26,26,22),(X+a,Y+b,X+a+c,Y+b+d))
        for a,b,s in t.get('floor',[]):
            for i,c in enumerate(s):
                if c!='.': im.putpixel((X+a+i,Y+b),rgb(t['pal'][c]))
        for j,r in enumerate(t['rows']):
            for i,c in enumerate(r):
                if c!='.': im.putpixel((X+t['ox']+i,Y+t['oy']+j),rgb(t['pal'][c]))
        x+=w+10
    im=im.point(lambda v:int(v*dim));im.resize((im.width*6,im.height*6),0).save(path)
if __name__=='__main__':
    S,U=build();write(S,U)
    if len(sys.argv)>1: sheet(S,sys.argv[1],float(sys.argv[2]) if len(sys.argv)>2 else .6)
    print({k[3:]:(len(v['rows'][0]),len(v['rows']),v['ox'],v['oy']) for k,v in S.items()})
