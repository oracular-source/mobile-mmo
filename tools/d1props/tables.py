"""D1PASS props (Art 1, live Dec 24): Dungeon 1's refectory tables, the cultists' bedrolls and the burial urns, plus the crypt's two
feast tables, as pixel pictures at true size. Run from the repo root: python3 tools/d1props/tables.py [sheet.png]
-> writes js/data/d1p_tables.js (and, with a path, a sheet at 5x and 1x on a dark floor next to a player-sized box).
Coordinates are pixels from the object's tile corner. Light from the top left; every edge is a dark shade of its own material.

RECIPE. Table (48 x 16): a top 7 px deep seen from above, three long boards with broken seams between them, a cross batten at each
 end, a bright worn lip, then 2 px of front face: that is what gives the plank its thickness; two trestle feet and a rail in the
 dark beneath. The top is deep enough that things lie ON it, each with a small shadow to its lower right."""
import json, os, random, sys
ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OAK={'a':'#20151a','b':'#33221f','c':'#4a3228','d':'#614430','e':'#785639','f':'#947046'}
DUSTY={'a':'#1e171d','b':'#302529','c':'#463733','d':'#5b4a40','e':'#6f5d4e','f':'#8b7862'} # the crypt's: greyer, older
THINGS={ # everything that lies on a table
 'P':'#c6ba9a','p':'#9f9276','q':'#6c5f50','t':'#867a66','m':'#5a2f2c','n':'#371d22','M':'#7a463a', # pages, ink lines, leather
 'W':'#d8ceb0','w':'#aca084','v':'#7d735f','k':'#17121a',                     # wax, wick
 'g':'#262a38','h':'#3d4456','i':'#6d7484','I':'#a0a4a8','G':'#dcdcd2',       # pewter, glass, feather
 'x':'#3b2a22','y':'#6f4d30','z':'#97703f','Z':'#bd9458','s':'#54402f',       # turned bowls, old stew
 'T':'#b8874c','u':'#d2b987','U':'#80552f','V':'#553523',                     # bread
 'r':'#3d1a22','R':'#7e2a28','S':'#a33a2e',                                   # spilled wine; the eye's dull red paint
 'N':'#cba873','O':'#a37d4c',                                                 # fresh-cut wood
 'A':'#4a3518','B':'#7d5c26','C':'#b08a38','D':'#dcbc62',                     # gold
 'E':'#453e3f','F':'#77706a','H':'#a69c8c','J':'#cfc4ac',                     # bone, dust, web
 'K':'#251c30','L':'#3c2d4c','Q':'#554168',                                   # the King's purple cloth
 'X':'#5a3426','Y':'#8a5236'}                                                 # clay jug
WOOD='abcdef'

class G:
    def __init__(s): s.g={}
    def px(s,x,y,c): s.g[(x,y)]=c
    def get(s,x,y): return s.g.get((x,y),'.')
    def put(s,x,y,rows,shade=True):
        """Lay a small drawing down; '.' = nothing. The wood just right of and below it goes a tone darker."""
        new=[(x+i,y+j,c) for j,r in enumerate(rows) for i,c in enumerate(r) if c not in '. ']
        cells={(a,b) for a,b,_ in new}
        if shade:
            for p in {(a+dx,b+dy) for a,b,_ in new for dx,dy in((1,0),(0,1),(1,1))}-cells:
                c=s.g.get(p)
                if c in('c','d','e','f'): s.g[p]=WOOD[WOOD.index(c)-1]
        for a,b,c in new: s.g[(a,b)]=c
    def out(s):
        xs=[x for x,_ in s.g];ys=[y for _,y in s.g];x0,y0=min(xs),min(ys)
        return dict(rows=[''.join(s.get(x,y) for x in range(x0,max(xs)+1)) for y in range(y0,max(ys)+1)],ox=x0,oy=y0)

# ---- the table itself ----
def leg(g,x,top=11,short=0):
    """A trestle end: a stout post on a wider foot, lit on its left."""
    for y in range(top,14-short): g.put(x,y,['bdcb'],False)
    g.put(x-1,14-short,['acccba'],False)
def table(seed,sag=lambda x:0,x0=0,x1=47,legs=(4,39),caps=(1,1)):
    r=random.Random(seed);g=G()
    if len(legs)==2:
        for x in range(legs[0]+4,legs[1]): g.px(x,12,'b');g.px(x,13,'a') # the rail between the trestles
    for x in legs: leg(g,x)
    tone={1:'d',2:'d',4:'e',5:'d',7:'d'}
    for x in range(x0,x1+1):
        d=sag(x)
        for y in range(8): g.px(x,y+d,tone.get(y,'c'))
        g.px(x,d,'b');g.px(x,8+d,'e');g.px(x,9+d,'c');g.px(x,10+d,'b')
    for y in(3,6): # seams open and close
        x=x0+1
        while x<x1:
            n=r.randint(5,12)
            for i in range(x,min(x+n,x1)): g.px(i,y+sag(i),'b' if r.random()<.75 else 'c')
            x+=n+r.randint(1,3)
    for _ in range(15): # grain: short streaks along the boards
        y=r.choice([1,2,4,5,7]);x=r.randint(x0+3,x1-9);c=r.choice('cece') if y!=4 else r.choice('fdd')
        for i in range(x,x+r.randint(3,7)): g.px(i,y+sag(i),c)
    for x in range(x0+2,x1-1): # the lip, worn bright in stretches, nicked here and there
        if (x*5+seed)%17<7: g.px(x,8+sag(x),'f')
    for x in r.sample(range(x0+5,x1-5),3): g.px(x,8+sag(x),'c');g.px(x+1,8+sag(x+1),'d')
    for side,on in((x0,caps[0]),(x1-3,caps[1])): # cross battens
        if on:
            for y in range(1,8):
                for i in range(4): g.px(side+i,y+sag(side+i),'decb'[i] if side==x0 else 'bdec'[i])
            g.px(side+1+(side!=x0),2+sag(side),'a');g.px(side+1+(side!=x0),6+sag(side),'a') # pegs
    for y in range(8): g.px(x0,y+sag(x0),'b' if y in(0,7) else 'c');
    if caps[1]:
        for y in range(11): g.px(x1,y+sag(x1),'b' if y<9 else 'a')
    for c in((x0,0),(x1,0),(x0,10),(x1,10)): g.g.pop((c[0],c[1]+sag(c[0])),None) # corners rounded by use
    return g

# ---- what lies on them ----
BOWL=['..ZNNN..','.Zxxxxz.','NxysssxZ','NzysysxZ','xZzzzzyx','.xzyyyx.','..xxxx..']
BOWL2=['.ZNZ.','NxxxZ','zZZzy','xzyyx','.xxx.']
BREAD=['..TTT...','.TuuuTT.','TuuuuTTU','TuuuUTUU','.UTUUUV.','..VVVV..']
CUP=['.iIIi..','iIiiihg','hiihhgkg','.hhhhkg','..gggg.']
BOOK=['.pppp.pppp..','pPPPPpPPPPPp','pPttPqPtttPp','pPPPPqPPPPPp','pPttPqPttPPp','mPPPPqPPPPPm','mmmmmnmmmmmm','.nnnnnnnnnn.']
STACK=['.MMMMMMm','MmmmmmMm','mPpPppPn','iIiiiihg','hiiiihhg','gPpppPpg','.gggggg.']
INK=['.hi.','hkkh','hIhg','ghgg','.gg.']
STUB=['..k...','.WWw..','.Www..','WWWWw.','wWWwWw','.wvvv.']
GOBLET=['.CD....CD.','ACCCBAACDB','.BBAA.BCkB','.......AkA'] # on its side, its mouth to the right
PLATE=['..hhhhhh..','.hiIIIiih.','hiIiiiihih','hiiihhhiih','.ghiiiihg.','..gggggg..']
SKULL=['..HJJJ......','.JJJJJJJ....','HJJJJkkJJJ..','JJJJJkkJJJJJ','HJJHJJJJHJkk','.HHJHJJHJJJH','...EHkJkkJE.','....EE..J...']

def t_meal():
    g=table(11)
    g.put(6,1,BOWL);g.put(12,0,['....z','...z.','..y..'],False) # the first bowl, its spoon still in it
    g.put(17,1,BREAD)
    g.put(26,0,BOWL2)
    for x,y in((26,6),(27,6)): g.px(x,y,'u') # crumbs
    g.put(24,7,['T'],False)
    g.put(38,3,['.rrr.','rrrrr','rrrrr','.rrrr','.rrr.','..rr.','..rr.','..r..','..r..'],False) # the spill, over the edge
    g.put(32,2,CUP)
    return g
def t_book():
    g=table(23)
    g.put(13,0,BOOK)
    g.put(4,1,STACK)
    g.put(27,4,['P.PPpP','PPttPp','pPPPPp','PPtPPp','.pPPPp','.P.pp.']) # the page torn out, hanging off the edge
    g.put(34,2,INK);g.put(36,-1,['...G','..GI','.GI.','.I..'],False) # its quill
    g.put(40,0,STUB);g.put(42,6,['wW','.W','.W','.w'],False) # burnt out, its wax run over the lip
    return g
def t_cult():
    sag=lambda x:0 if x<20 else min(4,(x-17)//6)
    g=table(37,sag,0,44,legs=(4,),caps=(1,0))
    eye=['......SSSSS......','...SSS.RRR.SSS...','.SS...RSkSR...SS.','S.....RSkSR.....S','.SSS...RRR...SSR.','....SSSSSSSSS....']
    for j,row in enumerate(eye):
        for i,c in enumerate(row):
            if c!='.': g.px(8+i,1+j+sag(8+i),c)
    for x,y in((13,7),(13,8),(13,9),(19,7),(19,8)): g.px(x,y,'R') # it ran
    # the far end hacked off for the fire: pale splintered board ends
    for y,n in enumerate([3,2,2,4,3,1,1,3,2,3,4]):
        for i in range(n): g.g.pop((44-i,y+4),None)
        e=44-n;g.px(e,y+4,'O' if y>7 else 'N');g.px(e-1,y+4,'O' if y<8 else 'c')
        g.px(e-2,y+4,'O' if y in(2,6) else 'd' if y<8 else 'c')
    for x,y in((34,2),(35,3),(36,4)): g.px(x,y+sag(x),'N');g.px(x+1,y+sag(x),'b') # axe bites
    g.put(28,-1,['.mM','.mM','.nm','iIi','.IG','.Ig','.ig'],True);g.px(29,6,'a');g.px(30,6,'a') # the knife, stuck fast
    return g
def cloth(g,x,w,seed): # a strip of the King's purple, rotted, hanging over the edge
    r=random.Random(seed)
    for i in range(w):
        for y in range(0,11+r.choice([0,1,2,2,3])-(3 if i in(0,w-1) else 0)):
            c='L' if y<8 else 'Q' if y==8 else 'K'
            if i%5==2 and y!=8: c='K'
            if i in(1,w-2): c='Q' if (y+i)%4 else c
            if r.random()>.06: g.px(x+i,y,c)
def wax(g,x,h,lit): # stands exactly under feastCandles' flame: column x, top 2-h
    for y in range(2-h,4): g.put(x-1,y,['wWv' if y>2-h else 'WWw'],y>1)
    g.put(x-2,3,['ACDBA','.AAA.'])
    if lit: g.px(x-1,4,'w')
    else: g.put(x-3,2,['.wWWWw.','wWWwWWw','.wvwwv.']);g.px(x,1,'k');g.px(x,0,'k')
def web(g,x,y,flip=1): # from the lip down to the trestle
    for a,b in((0,0),(1,1),(2,2),(0,2),(1,3),(3,0),(3,1)): g.px(x+a*flip,y+b,'F')
def t_feast(o):
    g=table(51 if o=='L' else 67)
    r=random.Random(5 if o=='L' else 9)
    for _ in range(26): # dust lying in drifts
        x,y=r.randint(3,43),r.choice([1,2,4,5,7])
        for i in range(r.randint(1,4)): g.px(x+i,y,'F' if r.random()<.35 else 'f')
    m=lambda dx:dx if o=='L' else 47-dx
    cloth(g,33 if o=='L' else 2,12,3 if o=='L' else 8)
    for dx,h,lit in((4,7,1),(12,5,1),(20,2,0)): wax(g,m(dx),h,lit)
    if o=='L':
        g.put(34,1,PLATE);g.put(36,1,['J.....','JJHHHJ','H....J'],False)
        g.put(23,4,GOBLET);g.put(30,6,['.rr','rrr','.rr','.r.'],False)
        web(g,9,11)
    else:
        g.put(2,2,['.hhhhhhhhhh.','hiiiiiiiiiih','hiiiiiiiiiih','hIiiiiiiiiih','.ghIIiiihhg.','..gggggggg..']);g.put(2,-1,SKULL,False) # a boar's skull
        g.put(17,1,['ABCB.','CkkCB','ACDCB','.ACB.','..B..','.ACB.'])
        web(g,38,11,-1)
    return g

# ---- bedding ----
BEDPAL={'a':'#241a20','b':'#5d5346','c':'#7f735d','d':'#9d9075','e':'#b8ab8a',  # straw tick, canvas
 'f':'#2c161d','g':'#4a2326','h':'#66302d','i':'#824238','j':'#9e5a48','s':'#a08a66', # the blanket's dull red wool, its stripe
 'l':'#2b1d1b','m':'#4b3426','n':'#6b4c33','o':'#896742','k':'#141018','z':'#c09a5a'} # leather pack, straw
BED_OPEN=[ # head on the left: pack, straw pad, and the blanket thrown back so its pale lining shows
 '..lll.................',
 '.lnoolaaaaaaaaaaffff..',
 'lnoonnleeeeddffjjjsjf.',
 'lonnnmleddcfjjiiihsihf',
 'lkkzkklddfjiihiiihsihg',
 'lmnnnmldfeeihhiigisihg',
 'lnoommldfdeeihigiishhg',
 'lnnnmmldcfddeighiishhg',
 'lmnnmldddcfddehhihshhg',
 '.lmmleddccbfddhghhsghf',
 '..llaccccccbfdgggghggf',
 '...abbbbbbbbbffgfggff.',
 '....aaaaaaaaaaaffff...']
BED_HALF=[ # rolled up from the foot: the roll lies across it, its end toward us, a strap round it; the bare tick keeps the sleeper's dent
 '............ffffff....',
 '..aaaaaaaaafjjiihhf...',
 '.adeedbdcbafjiiihhgf..',
 'adeeedbdcbafiiihhhgf..',
 'adeddcbccbalnoonmmll..',
 'acddccbcbbafiiihhhgf..',
 'acdccbbccbafjiiihhgf..',
 'acccbbbccbaffhhhhffg..',
 'adccbcbdcbafheeedhgf..',
 'adddccbdcbafegggdhgfo.',
 'accccbbccbafdgdgchgfno',
 '.abbbbabbbafdgggchf.l.',
 '..aaaaaaaaa.fccccf....']

# ---- urns ----
URNPAL={'a':'#26181c','b':'#442a28','c':'#643d32','d':'#83523d','e':'#a16c4c','f':'#bd8a61',
 'k':'#120d12','p':'#c0a47c','q':'#8d7355','r':'#5c2022','s':'#8a322c','t':'#ab4c3a', # pale painted band, wax
 'g':'#4f4c4e','h':'#6f6b68','i':'#908b82','j':'#b0a99b','m':'#3f5232'}
URN_WHOLE=[
 '.....aa.....',
 '....aefa....',
 '...aaecaa...',
 '..aeffedcba.',
 '..atssssrra.',
 '..brtrrsrba.',
 '...rcdcbr...',
 '..adfeddcba.',
 '.adffeeddcba',
 '.aqppqpqpqba',
 'adqcpdqcqbqa',
 'adpqdpqbpcba',
 'acqppqpqqqba',
 'abdeeedddcba',
 '.abdddddcba.',
 '..abcccbba..',
 '...abbbba...',
 '...acdcba...',
 '....aaaa....']
URN_CRACKED=[ # no lid; a piece gone from the shoulder, the ash showing inside
 '...aaaaaa...',
 '..aekkkkdca.',
 '..adfeedcba.',
 '...abcccba..',
 '...acdcdba..',
 '..adfekddba.',
 '.adffedkkkka',
 '.aqppqpkhikk',
 'adqcpdqkhihk',
 'adpqdpqbkkca',
 'acqppqkpqqba',
 'abdeekdddcba',
 '.abddkkdcba.',
 '..abcckbba..',
 '...abbbba...',
 '...acdcba...',
 '....aaaa....']
URN_SPILL=[ # the cracked urn knocked over and broken open (owner, Dec 24: "like broken and with ashes on the ground"): foot left, painted
 # band, neck right; the front of the belly is gone and the ashes pour out of the hole; three shards, one with the band on it
 '.....aaaaaa...................',
 '...aaeffepqaa....aa...........',
 '..aeffffepqeda..aeda..........',
 '.aaeffeeqpqedcaaadeca.........',
 'aedeffeepqpddcccdckka.........',
 'adceeeedqpqdkkkdcbkkka........',
 'aecdeeedpqkkkkkkcbkkka........',
 'acbdeeddqkkkhhikkbkca.aa......',
 'abbdddccpkkhiijhkabaa.aeda....',
 '.aacddcbqkghijjihkaa..acca....',
 '..abccbbpkghiijjihhg...aa.....',
 '...abbbbqaghhijijjihhgg.......',
 '....aaaaaqagghhiiijihhhgg.g...',
 '......aepa.gggghhhihhhhggg....',
 '.......aa...aeqa.ggghgggg.g...',
 '............aaa.....g.g.......']

def pic(rows,pal,ox,oy,sh):
    w=max(map(len,rows));rows=[r.ljust(w,'.') for r in rows];used={c for r in rows for c in r}-{'.'}
    return dict(pal={k:pal[k] for k in sorted(used)},rows=rows,ox=ox,oy=oy,sh=sh)
def tpic(g,pal=OAK,sh=((2,14,45,2),(6,11,36,3))):
    o=g.out();return pic(o['rows'],{**pal,**THINGS},o['ox'],o['oy'],[list(s) for s in sh])
def build():
    S={'table_meal':tpic(t_meal()),'table_book':tpic(t_book()),'table_cult':tpic(t_cult()),
       'feast_l':tpic(t_feast('L'),DUSTY),'feast_r':tpic(t_feast('R'),DUSTY),
       'bed_open':pic(BED_OPEN,BEDPAL,-1,2,[[1,12,21,2]]),'bed_half':pic(BED_HALF,BEDPAL,-1,2,[[1,12,20,2]]),
       'urn_whole':pic(URN_WHOLE,URNPAL,2,-4,[[4,13,11,2]]),'urn_cracked':pic(URN_CRACKED,URNPAL,2,-2,[[4,13,11,2]]),
       'urn_spill':pic(URN_SPILL,URNPAL,-1,-1,[[1,10,17,3]])}
    # d1Prop picks list[(x*7+y*3)%length]. The table list is 5 long and the bedroll list 3 so that the hall's own spots come out
    # different: table 19,21 meal (1), 22,23 book (3), 23,26 cult (4); bedroll 18,28 open (0), 20,28 half rolled (2).
    U={'table':['table_book','table_meal','table_cult','table_book','table_cult'],'feast_table:L':['feast_l'],'feast_table:R':['feast_r'],
       'bedroll':['bed_open','bed_open','bed_half'],'urn':['urn_whole','urn_cracked'],'urn:spill':['urn_spill'],'bedroll:open':['bed_open']}
    return S,U
def write(S,U):
    p=os.path.join(ROOT,'js/data/d1p_tables.js');head=open(p).read().split('\n')[:2]
    js=head+['D1SET[%s]=%s;'%(json.dumps(k),json.dumps(v,separators=(',',':'))) for k,v in S.items()]
    js+=['// The lists are longer than the looks on purpose: the pick is by position, and this way each spot in the hall gets its own.']
    js+=['D1USE[%s]=%s;'%(json.dumps(k),json.dumps(v)) for k,v in U.items()]+["D1ALL.add('feast_table').add('bedroll').add('urn');"]
    open(p,'w').write('\n'.join(js)+'\n')
def sheet(S,path):
    from PIL import Image
    im=Image.new('RGB',(236,96),'#23252e')
    def at(k,X,Y):
        t=S[k];
        for x,y,w,h in t['sh']: im.paste('#191a22',(X+x,Y+y,X+x+w,Y+y+h))
        for y,r in enumerate(t['rows']):
            for x,c in enumerate(r):
                if c!='.': im.putpixel((X+t['ox']+x,Y+t['oy']+y),tuple(int(t['pal'][c][i:i+2],16) for i in(1,3,5)))
    for i,k in enumerate(['table_meal','table_book','table_cult']): at(k,6+i*56,12)
    im.paste('#5f7a55',(180,10,195,28)) # a player's size
    for i,k in enumerate(['feast_l','feast_r']): at(k,6+i*56,42)
    at('bed_open',124,42);at('bed_half',156,42)
    at('urn_whole',6,74);at('urn_cracked',30,74);at('urn_spill',54,74)
    big=im.resize((im.width*6,im.height*6),0);big.paste(im,(big.width-im.width-6,big.height-im.height-6));big.save(path)
if __name__=='__main__':
    S,U=build();write(S,U)
    if len(sys.argv)>1: sheet(S,sys.argv[1])
    print({k:(len(v['rows'][0]),len(v['rows']),v['ox'],v['oy']) for k,v in S.items()})
