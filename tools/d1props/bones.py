"""D1PASS props (Art 1 DRAFT, Dec 23): the cult's book pyre, the skull heaps and the gnawed bones, as pixel pictures at true size.
Run from the repo root: python3 tools/d1props/bones.py [sheet.png] -> writes js/data/d1p_bones.js (and an enlarged sheet to look at).
(x, y) = pixels from the object's tile corner (tile = 16 px). In the game only with ?d1props=1.

RECIPE. Light from the top left, hue-shifted shades, every edge the darkest shade of its own material.
 Books: a closed book is three things: a lit cover, a band of pale page ends on the south side, a dark board under it. An open
  one is two pale pages falling away from a dark gutter, with lines of writing. Heaped at different angles, charred towards the
  fire; the outer corners of the pages brown, then black. Embers glow in the gaps between the books.
 Flame: 6 hand-drawn pictures, 9 a second, foot hidden in the heap; a smaller lick beside it runs the same pictures' own set.
 Skulls: a big round dome, two dark sockets set LOW, then the face narrows to a few teeth. Four poses (front, three-quarter,
  side, upside down) stamped back to front, each layer down one tone darker; long bones jammed in the gaps.
"""
import json, sys
class G:
    def __init__(s): s.g={}
    def px(s,x,y,c): s.g[(x,y)]=c
    def get(s,x,y): return s.g.get((x,y),'.')
    def pic(s,x,y,rows,m=None):
        """A small picture; ' ' and '.' are see-through; m swaps letters (a darker copy, another cover)."""
        for j,r in enumerate(rows):
            for i,c in enumerate(r):
                if c not in ' .': s.g[(x+i,y+j)]=(m or {}).get(c,c)
    def under(s,x,y,rows):
        for j,r in enumerate(rows):
            for i,c in enumerate(r):
                if c not in ' .' and (x+i,y+j) not in s.g: s.g[(x+i,y+j)]=c
    def clip(s):
        """Heaps that stand against a wall keep to their own tile, dust and weed too."""
        s.g={(x,y):c for (x,y),c in s.g.items() if 0<=x<16 and y<16}; return s
    def out(s,pal,sh):
        xs=[x for x,_ in s.g];ys=[y for _,y in s.g];x0,y0=min(xs),min(ys)
        rows=[''.join(s.get(x,y) for x in range(x0,max(xs)+1)) for y in range(y0,max(ys)+1)]
        used=set(''.join(rows))
        return dict(pal={k:v for k,v in pal.items() if k in used},rows=rows,ox=x0,oy=y0,sh=sh)

# ---------------------------------------------------------------- the book pyre
BOOK={'a':'#1f1418','b':'#3c2424','c':'#5e382e','d':'#80523c','e':'#a5744f',   # brown leather
 'f':'#141a24','g':'#22323c','h':'#355052','i':'#50706a',                       # blue-green cloth
 'j':'#2a1c1c','k':'#50382a','l':'#785a3c','m':'#9c7e52',                       # tan hide
 'P':'#ddcda2','p':'#bba67c','q':'#8d7655','r':'#5c4535','s':'#33241f',         # page, to scorched
 'n':'#17111a','o':'#241c24',                                                   # char
 'B':'#d0a048','C':'#7c5a2c',                                                   # brass clasp
 '4':'#a83a1a','3':'#e8682a','2':'#ffb347','5':'#5a2018',                       # embers
 'x':'#1b191f','y':'#35323a','z':'#57525a'}                                     # ash on the slabs
def pyre():
    g=G()
    # ash ring, thin and broken
    g.pic(-3,6,[
     '......xx.xx...........',
     '...xxyxxxxyxxyx.......',
     '..xyxxxxxxxxxxxyxx....',
     '.xyyxxxxxxxxxxxxxyx...',
     '.xxxxxxxxxxxxxxxxxxx..',
     'xyxxxxxxxxxxxxxxxxxyx.',
     '.xxxxxxxxxxxxxxxxxxxx.',
     '.zyxxxxxxxxxxxxxxxxyx.',
     '..xyxxxxxxxxxxxxxxyx..',
     '...xx.yzxxxxxxxzxx....',
     '......xx..xyx.x.......'])
    # back: two thick books slumped against each other, burnt black where the fire sits between them
    g.pic(-1,2,[
     '....in.....ec....',
     '...ihhnn.nncdc...',
     '..ihhhgnnnnbcdc..',
     '.ihhBhgnnnnobcdc.',
     'ihhhhggnnnonbccdc',
     'fghhhgfnnnnnabcba',
     'fPpqgfpnnnnqpabqa',
     '.fqpPqrnnnnrqpqa.',
     '..ffrqrnnnnnrqa..',
     '....ffffnnaaaa...'])
    # front left: a thick closed book with a clasp, page ends to the south
    g.pic(-1,9,[
     '..eeddddc..',
     '.eddddddcb.',
     'eddcdddccba',
     'dcccccBccba',
     'aPpPppBppqa',
     'apqpqpCqpra',
     'abbbbbbbbba'])
    # front right: open and splayed, pages lifting at the outer corners, scorched there
    g.pic(8,8,[
     '......pPPs.',
     's.pPPrPPPPq',
     'rPPPPrPppPr',
     'qPppPrPPPPq',
     'pPPPPrPppPs',
     'PPppqrPPPqr',
     'qPPq.srPPps',
     '.jkljsjklk.'])
    # embers glowing in the gaps between the books
    for x,y,c in((7,9,'4'),(8,9,'3'),(9,9,'4'),(8,10,'4'),(9,10,'5'),(9,12,'5'),(9,13,'4'),(13,8,'5'),(12,8,'4'),(6,8,'4')): g.px(x,y,c)
    # loose leaves
    g.pic(-4,8,['.pPq','pPq.','.rs.'])
    g.pic(17,14,['Pp..','qPPs','.rq.'])
    g.pic(6,16,['.PPq','rqpr'])
    return g.out(BOOK,[[-1,14,19,3]])
FP={'Y':'#fff1c0','F':'#ffc04a','O':'#f07a22','Q':'#c03a1a'}
FLAME=[ # 7 wide, 12 high, the foot (last row) sits in the heap
 ['.......','.......','...Q...','...O...','..OO...','..OFO..','.QOFO.Q','.OFFFOO','.OFYFFO','OFYYYFO','OFYYYFO','.OFYFO.'],
 ['...Q...','.......','...OQ..','...OO..','...FO..','..OFO..','..OFFO.','Q.OFFO.','OOFYFFO','OFFYYFO','OFYYYFO','.OFYFO.'],
 ['....Q..','.......','.......','....O..','...OO..','..OFO..','..OFFO.','.OFFFO.','.OFYFFQ','OOFYYFO','OFYYYFO','.OFYFO.'],
 ['.......','.......','..Q....','..OQ...','..OO...','..OFO..','.OFFO..','.OFFFO.','QOFYFO.','OFYYFFO','OFYYYFO','.OFYFO.'],
 ['..Q....','.......','..O....','..OO...','.OFO...','.OFFO..','.OFFO..','.OFYFO.','OOFYFOQ','OFYYFFO','OFYYYFO','.OFYFO.'],
 ['.......','..Q....','.......','...O...','..OOQ..','..FOO..','.OFFO..','.OFFFO.','.OYFFOO','OFYYFFO','OFYYYFO','.OFYFO.']]
LICK=[['...','.O.','.FO','OYO'],['.Q.','.O.','OFO','OYF'],['..Q','...','.O.','OYO'],['...','..O','.FO','FYO'],['...','O..','OF.','OYO'],['.Q.','...','.OO','OFO']]

# ---------------------------------------------------------------- skulls and bones
BONE={'H':'#c8bb98','L':'#a69a7c','m':'#82765f','d':'#5d534a','e':'#2c2429','X':'#120e15',
 'u':'#2a2930','v':'#383640',                              # dust at the foot
 'G':'#263a2c','g':'#3a5238','w':'#54693f'}                # weed
WET={**BONE,'H':'#c0c4a8','L':'#989f87','m':'#717a6b','d':'#4c5552','e':'#1e252c','X':'#0d1016','u':'#1b2630','v':'#2b3a42'}
FRONT=['.HHLm.','HHLLLm','LLLLLd','XXLXXd','XXmXXd','.LXmd.','.LdLd.']
THREE=['.HHLm.','HHLLLm','LLLLLm','mLXXLX','mmXXmX','.dmLXd','..LdLd']           # turned right
SIDE =['..HHL.','.HLLLm','LLLLLm','XXLLmd','XXLmd.','XLmd..','LdL...']           # looks left, the jaw gone
UPSI =['.LdLd.','.mXLd.','XXmXXd','XXLXXd','LLLLmd','mLLmmd','.mmdd.']
TILT =['..HHL..','.HLLLm.','HLLXXLm','LXXXXmd','mXXmXd.','.mLXm..','..dLdL.']    # lolled over on its cheek
DOME =['.HHLm.','HLLmLm','LLmLmd','mLLmdd','.mddd.']                             # the back of one, a crack in it
DN1={'H':'L','L':'m','m':'d','d':'e'}; DN2={'H':'m','L':'d','m':'d','d':'e'}
def flip(p): 
    w=max(map(len,p)); return [r.ljust(w,'.')[::-1] for r in p]
def edged(g,x,y,p,m=None):
    """The picture with its own dark edge round it, so it parts from the skull behind."""
    on={(x+i,y+j) for j,r in enumerate(p) for i,c in enumerate(r) if c not in ' .'}
    for (a,b) in on:
        for da,db in((1,0),(-1,0),(0,1),(0,-1)):
            q=(a+da,b+db)
            if q not in on and q in g.g: g.px(*q,'e')
    g.pic(x,y,p,m)
def shaft(g,pts,m=None):
    """A long bone along pts: lit on top, dark under, a knuckle at each end."""
    for i,(x,y) in enumerate(pts): g.px(x,y,(m or {}).get('L' if i%4 else 'H','L')); g.px(x,y+1,'e')
# long bones: a two-lobed knuckle at each end, a thin shaft
FLAT=['HL......HL','.LHLLLLLL.','Lm......Lm']
SLOPE=['HL........','LLLm......','m.mLLm....','....mLLmHL','......mLLL','........Lm']
DIAG=['HL......','LLm.....','.mLm....','..mLm...','...mLm..','....mLHL','.....LLm','.....Lm.']
SHORT=['HL...HL','.LHLLL.','Lm...Lm']
STUB=['HL....','.LHLm.','Lm..Ld']                      # snapped short, a splintered end
RIB=['.HLLm.','HL...m','L.....','m.....']
def lay(g,x,y,p,m=None):
    """A thing lying on the floor: its edge, and a dark line under it even on bare stone."""
    edged(g,x,y,p,m)
    for j,r in enumerate(p):
        for i,c in enumerate(r):
            if c not in ' .' and (x+i,y+j+1) not in g.g: g.px(x+i,y+j+1,'e')
def skulls_a():
    g=G()
    edged(g,9,0,flip(DIAG),DN1)                               # one long bone stands up out of the heap
    g.pic(2,5,['...XXXXXXXX..','..XXXXXXXXXX.','.XXXXXXXXXXX.','XXXXXXXXXXXXX','XXXXXXXXXXXXX','XXXXXXXXXXXXX','XXXXXXXXXXXXX'])
    edged(g,10,5,DOME,DN1); edged(g,0,4,SIDE,DN1)
    edged(g,5,0,THREE)
    edged(g,5,8,UPSI,DN1)
    edged(g,10,9,FRONT); edged(g,0,9,TILT)
    g.under(-3,13,['..uv..............uu.','.uvuuuuuuuuuuuuuuuvu.','..uu.uuuvu.uuuu.uu...'])
    for x,y in((6,15),(15,8)): g.px(x,y,'m')                 # teeth knocked loose
    return g.clip().out(BONE,[[0,14,16,2]])
def skulls_b():
    g=G()
    g.pic(2,7,['...XXXXXXXX..','.XXXXXXXXXXX.','XXXXXXXXXXXXX','XXXXXXXXXXXXX','XXXXXXXXXXXXX','XXXXXXXXXXXXX'])
    edged(g,0,3,DIAG,DN1); edged(g,4,2,TILT); edged(g,10,5,SIDE,DN1)
    edged(g,0,8,DOME,DN1)
    edged(g,9,9,flip(THREE)); edged(g,3,9,FRONT)
    g.under(-3,12,['.uu................u.','uvuuuuuuuuuuuuuuuuuvu','.uuvvuuuuuuuuuuvvuuu.','...uuu..uuuuu..uu....'])
    for x,y,c in((11,8,'w'),(12,8,'g'),(12,9,'g'),(13,9,'G'),(11,9,'g'),(11,10,'G'),(5,3,'w'),(4,4,'g'),(4,5,'g'),(4,6,'G'),(0,12,'g'),(0,13,'G'),(0,14,'g'),(14,15,'g'),(15,14,'w'),(15,15,'G'),(15,13,'g')): g.px(x,y,c)
    return g.clip().out(WET,[[0,14,16,2]])
def heap_a():
    """The bones tile: one skull and a few crossed long bones, low on the slabs."""
    g=G()
    lay(g,2,4,SLOPE,DN1); lay(g,7,3,flip(DIAG))
    lay(g,1,7,THREE)
    lay(g,6,12,FLAT)
    g.under(0,11,['u............uu.','uu.....u....uuv.','.uuvuu......uuu.','..uuuuuuuuuuuu..'])
    return g.out(BONE,[[1,13,14,2]])
def heap_b():
    g=G()
    lay(g,1,3,DIAG,DN1); lay(g,8,4,FRONT)
    lay(g,0,11,flip(SLOPE)[1:])
    g.px(13,14,'m');g.px(14,13,'L')
    g.under(0,10,['uu............u.','uuu.........uuu.','.uu.........uvu.','..uuu......uuuu.','.uuuuuuuuuuuuu..'])
    return g.out(BONE,[[2,13,13,2]])
def gnaw_a():
    """Gnawed: a few short splintered bones and a rib, flat on a dirty patch; no skull."""
    g=G()
    lay(g,1,5,SHORT,DN1); lay(g,8,11,flip(STUB)); lay(g,9,5,RIB,DN1)
    for x,y in((4,12),(6,9),(14,11)): g.px(x,y,'m')
    g.under(1,7,['......uuuu....','..uuuuuuuuuu..','.uuvuuuuuuuuu.','uuuuuvuuuuvuuu','.uuuuuuuuuuuu.','..uuuuuuuuuu..','....uuu.uu....'])
    return g.out(BONE,[])
def gnaw_b():
    g=G()
    lay(g,8,11,SHORT); lay(g,1,8,STUB,DN1); lay(g,10,5,RIB,DN1)
    for x,y in((7,6),(4,13),(6,12)): g.px(x,y,'m')
    g.under(1,7,['.....uu..u....','....uuuuuu....','......uuuuuu..','.....uuuuuuuu.','..uu..uuuuu...'])
    return g.out(WET,[])
SET={'pyre':pyre(),'skulls_a':skulls_a(),'skulls_b':skulls_b(),'bones_a':heap_a(),'bones_b':heap_b(),'gnawed_a':gnaw_a(),'gnawed_b':gnaw_b()}
USE={'book_pyre':['pyre'],'skull_pile':['skulls_a','skulls_b'],'bones':['bones_a','bones_b'],'gnawed_bones':['gnawed_a','gnawed_b']}
HEAD='''// D1PASS props (Art 1 DRAFT, Dec 23): the book pyre, skull piles and gnawed bones, as pixel pictures (numbers only; written by tools/d1props/bones.py).
// D1SET[name] = {pal, rows, ox, oy, sh:[[x,y,w,h]...] soft shadows}; D1USE[kind or 'kind:opt'] = the names it picks from; D1ALL = kinds that change in every area.
'''
def write():
    j=lambda o:json.dumps(o,separators=(',',':'))
    with open('js/data/d1p_bones.js','w') as f:
        f.write(HEAD)
        for k,v in SET.items(): f.write(f'D1SET.{k}={j(v)};\n')
        for k,v in USE.items(): f.write(f"D1USE.{k}={j(v)};\n")
        f.write("D1ALL.add('book_pyre');\n")
        f.write('// The pyre\'s live flame (pyreFlame, js/world.js): 6 pictures, 9 a second, main flame and a small lick; at = bottom middle from the tile corner.\n')
        f.write('const PYREFLAME='+j(dict(pal=FP,main=dict(f=FLAME,at=PYRE_AT[0]),lick=dict(f=LICK,at=PYRE_AT[1])))+';\n')
PYRE_AT=[[8,7],[12,9]]
def sheet(path,k=7):
    from PIL import Image
    n=len(SET); W,H=30*n+4,34
    im=Image.new('RGB',(W,H*1),'#23252e'); q=im.load()
    hx=lambda c:tuple(int(c[i:i+2],16) for i in(1,3,5))
    for i,(name,t) in enumerate(SET.items()):
        X,Y=6+i*30,14
        for s in t['sh']:
            for y in range(s[1],s[1]+s[3]):
                for x in range(s[0],s[0]+s[2]): q[X+x,Y+y]=tuple(int(v*.65) for v in q[X+x,Y+y])
        for y,r in enumerate(t['rows']):
            for x,c in enumerate(r):
                if c!='.': q[X+t['ox']+x,Y+t['oy']+y]=hx(t['pal'][c])
        if name=='pyre':
            for P,(ax,ay) in((FLAME[0],PYRE_AT[0]),(LICK[0],PYRE_AT[1])):
                for y,r in enumerate(P):
                    for x,c in enumerate(r):
                        if c!='.': q[X+ax-len(r)//2+x,Y+ay-len(P)+1+y]=hx(FP[c])
    im.resize((W*k,H*k),0).save(path)
if __name__=='__main__':
    write()
    if len(sys.argv)>1: sheet(sys.argv[1])
