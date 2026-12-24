"""Dungeon 1's gates as pixel pictures (Art 1, D1PASS, Dec 23). Run: python3 tools/d1gates/draw.py -> js/data/d1gates.js
RECIPE. No black outline: the edge is iron's own darkest shade. Two riveted posts, five bars 2 px wide (lit left, dark right), two flat
crossbars bolted over them, spiked feet. The Prior's gate has stood in flood water: the lower third is darker and rusted through to orange
in spots, drowned weed hangs over the lower crossbar in a few uneven strands, pale mineral drips run down from the rivets."""
import json, os, random
ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PAL={'a':'#14141b','b':'#2a2a33','c':'#44444e','d':'#6b6a74','e':'#92909a','r':'#4e3328','s':'#7a4a32','t':'#a0653f','w':'#26382b','x':'#3c5540','y':'#5a7552','m':'#7f8c88'}
W,H=32,25
def prior():
    rnd=random.Random(7);g=[['.']*W for _ in range(H)]
    def px(x,y,c):
        if 0<=x<W and 0<=y<H:g[y][x]=c
    for x in(5,10,15,20,25):                      # bars, then spiked feet
        for y in range(0,H-3):px(x,y,'d' if y<14 else 'c');px(x+1,y,'b')
        px(x,H-3,'c');px(x+1,H-3,'b');px(x,H-2,'b');px(x+1,H-2,'a');px(x,H-1,'a')
    for x in(0,29):                               # posts
        for y in range(0,H-2):
            px(x,y,'d' if y<14 else 'c');px(x+1,y,'c');px(x+2,y,'a')
        for i in range(3):px(x+i,H-2,'a')
    for y0 in(4,14):                              # flat crossbars, bolted on
        for x in range(0,W):px(x,y0-1,'a' if g[y0-1][x]=='.' else g[y0-1][x]);px(x,y0,'e' if y0==4 else 'd');px(x,y0+1,'c');px(x,y0+2,'a')
        for x in(1,5,10,15,20,25,30):px(x,y0,'e');px(x+1,y0+1,'b')
    for x,y,n in((5,7,3),(20,7,4),(10,17,2),(26,17,3)): # mineral drips from the rivets
        for k in range(n):
            if g[y+k][x]!='.':px(x,y+k,'m' if k<n-1 else 'd')
    for _ in range(26):                           # rust in runs down the bars, thicker toward the waterline and below
        x=rnd.randrange(W);y=int(H*rnd.random()**0.55);n=rnd.randint(2,4);hot=rnd.random()<0.35
        for k in range(n):
            if 0<=y+k<H and g[y+k][x] in 'cde':px(x,y+k,'t' if hot and k==1 else 's' if k<n-1 else 'r')
    for x,n in((3,3),(8,6),(9,4),(13,2),(18,5),(19,7),(23,3),(28,4)): # weed over the lower crossbar
        px(x,14,'y');px(x,15,'x')
        for k in range(n):px(x+(1 if k>3 and x%2 else 0),16+k,'x' if k<n-2 else 'w')
    return [''.join(r) for r in g]
G={'pal':PAL,'gates':{'prior':{'w':W,'h':H,'rows':prior()}}}
open(os.path.join(ROOT,'js/data/d1gates.js'),'w').write("// Dungeon 1's gates (Art 1, D1PASS): made by tools/d1gates/draw.py, do not edit by hand.\nconst D1GATES="+json.dumps(G,separators=(',',':'))+';\n')
