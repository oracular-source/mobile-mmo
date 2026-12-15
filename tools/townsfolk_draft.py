# Town 1 townsfolk, draft 1 (map chat, Nov 28): smith, gem cutter, banker, Marrow the Peddler and the wizard, drawn
# pixel by pixel at 15 x 18 like the players (13 x 16 fill + outline), facing front, two idle frames each.
# python3 tools/townsfolk_draft.py -> art/drafts/townsfolk-draft1.png (sheet), .gif (idle loop), -town.png (in place)
import sys, os
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(__file__))
from player_rags import outline, COMMON

NPC = {}
# Smith (repair): bald and burly, black beard, leather apron over a grey shirt, bare forearms, a hammer.
NPC['smith'] = dict(name='Smith', job='Town smith', frames=[[
"....SSSS.....",
"...SSSSss....",
"...sesses....",
"...ssssss....",
"...hhhhhh....",
"..CChhhhCC...",
".sCCAAAACCs..",
".sSCAAAACSs..",
".ssCAAAACss..",
".s.AAAAAA.s..",
"...AAAAAA.o..",
"...AAyAAA.o..",
"...AAAAAA.II.",
"...ww..ww.II.",
"...ww..ww....",
"...OO..OO...."],[
"..........II.",
"....SSSS..IIo",
"...SSSSss..o.",
"...sesses.s..",
"...ssssss.S..",
"...hhhhhh.s..",
"..CChhhhCs...",
".sCCAAAACC...",
".sSCAAAAC....",
".ssCAAAAC....",
".s.AAAAAA....",
"...AAAAAA....",
"...AAyAAA....",
"...ww..ww....",
"...ww..ww....",
"...OO..OO...."]], pal={'h':'#2a2220','C':'#7a7672','A':'#6a4428','y':'#3a2818','I':'#8e8a86','o':'#5a3a22','N':'#4a4e58','n':'#c4cad2','K':'#5a3e28','I':'#2e3036'})
# Gem cutter (enchanting): green cap, brass loupe over one eye, waistcoat over a work apron, a gem in hand.
NPC['gems'] = dict(name='Gem cutter', job='Enchants your gear (orbs, +1 to +5)', frames=[[
"....GGGG.....",
"...GGGGGG....",
"..ggggggg....",
"...hssssh....",
"...hBBssh....",
"...hBesesh...",
"....ssss.....",
"..VVcccVV....",
".VVPPPPPVV...",
".sVPPPPPVs...",
"..VPyPyPV.s..",
"..VPPPPPV.m..",
"..VPPPPPV....",
"...PPPPP.....",
"...ww.ww.....",
"...OO.OO....."],None], pal={'G':'#3e6a4a','g':'#2c4c36','h':'#8a8a8a','B':'#c8a040','V':'#4a3a5a','c':'#e4dccb','P':'#8a6a4a','y':'#c8a040','m':'#5ad0e0','M':'#c0f8ff','L':'#d8f0f4','o':'#6e4a2a'})
# Banker: grey hair, spectacles, a moustache, a long burgundy coat with gold buttons and a white cravat, a coin purse.
NPC['bank'] = dict(name='Banker', job='Keeps your bank', frames=[[
"....hhhh.....",
"...hhhhhh....",
"...hssssh....",
"...LeLLeL....",
"...ssssss....",
"...sxxxxs....",
"..RRRccRRR...",
".RRRRccRRRR..",
".RRRYRRYRRR..",
".sRRRRRRRRs..",
".sRRYRRYRRsQ.",
"..RRRRRRRR...",
"..RRRRRRRR...",
"...RRRRRR....",
"...ww..ww....",
"...OO..OO...."],None], pal={'h':'#b8b4ac','L':'#c8c4b8','x':'#9a948a','R':'#6a2430','c':'#ece6d8','Y':'#e8c850','Q':'#8a6a3a'})
# Marrow the Peddler (sell, buy orbs): a huge pack on his back, wide-brimmed hat, stubble, a walking stick, a pot.
NPC['marrow'] = dict(name='Marrow the Peddler', job='Buys junk, sells orbs', gw=18, pad=1, frames=[[  # gw 18 + pad 1 (v0.252): one spare column on his left for the sack
"....RRRR.....",
"...URRRRR....",
"...NNNNNN....",
"TTTTTTTTTTTT.",
"...sesses....",
"...ssssss....",
"....hhhh.....",
"..DDDDDDDD...",
".DDDDyDDDDD..",
".DDDDDyDDDD..",
".D.DDDDDy.D..",
".s.DDDDDD.s..",
"...DDDDDD....",
"...wwwwww....",
"...ww..ww....",
"...OO..OO...."],None], pal={'P':'#7a5e3a','B':'#5a6a7e','b':'#4a3420','R':'#8a3a2a','U':'#a84e36','N':'#3a1c14','T':'#9a4430','h':'#6a5a4a','H':'#3e2a1c','D':'#5a5a3a','y':'#3a2818','L':'#c8a878','K':'#a8865a'})  # P pack canvas, B/b the rolled blanket on top
# v0.252 (owner, Nov 29: the hat still didn't read and looked uneven): redrawn symmetric on his face (face x3-8, middle 5.5).
# Refs (pixel/video game peddler and traveller hats): a hat reads by three stacked shapes, a domed crown narrower than
# the brim, a dark band right across the crown's foot, and a brim clearly wider than the head on both sides by the same
# amount. Crown 4 then 6 px (lit pixel top left), a full dark band, a 12 px brim lighter than the old near-black one
# (that dark brim melted into the outline and read as eyebrows; it was also 3 px out on the left and 2 on the right).
# v0.208 (owner: too much of a thigh gap): his trousers join under the coat and split a row lower.
# v0.199 (owner: his arms seemed to go up into his hat; then: shoulders too broad): redrawn. Only his red hat sits on his
# head, normal shoulders like the other townsfolk, a strap across his coat; arms hang at his sides, hands by his hips.
# (The pack used to run up both sides of his face and read as raised arms.)
# The wizard (main quest): long white beard to the belt, deep violet robe with gold stars, tall bent hat, a staff
# with a glowing orb (he talks to you through his scrying orb).
NPC['wizard'] = dict(name='The wizard', job='Main quest', frames=[[
"......U...M..",
".....UU..MMM.",
"....UUUU..o..",
"...UUYUUU.o..",
".UUUUUUUUUo..",
"...sesses.o..",
"...BBBBBB.o..",
"..VBBBBBBVs..",
".VVBBBBBBVo..",
".VVVBBBBVVo..",
".sVVBBBBVVo..",
"..VVVBBVVVo..",
"..VVVYVVVVo..",
"..VVVVVVVVo..",
"..VVVVVVVVo..",
"...OO..OO.o.."],None], pal={'U':'#3a3a8a','Y':'#e8c850','B':'#ece8e0','V':'#4a2a6a','M':'#7ab8ff','o':'#6e4a2a'})

# The fisher (v0.190, map lane, owner Nov 28: a person fishing at the crossroads creek instead of a rod standing up on its
# own; he'll give the first hint of where Ironshell hides). Reads by: a wide straw hat, a grey beard, sitting low on a little
# stool with his knees up, a rod held out over the water to his right with the line dropping to a red float.
# References: seated pixel anglers, relaxed with shoulders slumped, head tilted toward the line.
# v0.193 (owner): no stool between his legs; he sits on the bank, knees up and apart, feet out in front; the hat is a dome
# crown over a wide brim with his head and grey hair showing under it. His bucket and tackle box are a map prop beside him.
# v0.206 (owner, Nov 28: "just make him standing"): he stands on the bank facing out, his right hand forward at the
# hip on the rod's grip, the left arm hanging easy. The rod is thin (1 px, no outline) and long, angled up and out to his
# right over the water, the line dropping to a red float on the creek. Refs: pixel fisherman standing, video game
# angler NPC: the long thin diagonal rod and the hanging line are what read as fishing (a thick rod reads as a staff).
# v0.210 (owner: thigh gap too big): trousers one piece for two rows, then the legs split by a thin dark seam, boots out.
NPC['fisher'] = dict(name='Old Wick', job='Fishes the crossroads creek', gw=29, frames=[[
".............",
"....HHHH.....",
"..jjjjjjjjj..",
"...hsssssh...",
"...sesses....",
"...gssssg....",
"....gggg.....",
"..VVVVVVVV...",
".VVVVVVVVVV..",
".VVVVVVVVVs..",
".sVVVVVVVV...",
"..wwwwwwww...",
"..wwwwwwww...",
"...ww..ww....",
"...ww..ww....",
"..OOO..OOO..."]], pal={'H':'#c8a85a','j':'#9a7c40','h':'#9a948a','g':'#9a948a','V':'#4a5a3a','o':'#6e4a2a','r':'#c0302a','w':'#5a4a3a','O':'#3a2e26'})

# The stable master (SB1, Art 2, owner Dec 14 19:05: a new townsfolk who sells the first horse instead of the wizard;
# stands outside by the paddock rail with the horses, not in the stable). References first ("pixel stable hand", "video
# game stable master": WoW's stable masters, farm-sim ranchers, Stardew's Marnie): what says horse-keeper at a glance is a
# flat cap, a leather jerkin over a shirt with the sleeves rolled up, tall riding boots, and a coiled lead rope. The rope is
# the one shape nobody else in town has, so it carries the read: a pale hemp loop, drawn with no outline (like the fisher's
# line) so you see the ground through it and it reads as a loop of rope, not a solid ring.
# Ginger hair and short chops under the cap so he isn't another grey head next to the banker and Old Wick.
NPC['stable'] = dict(name='Stable master', job='Sells horses', frames=[[
"....CCCC.....",
"...CCCCCC....",
"..cccccccc...",
"...hssssh....",
"...sesses....",
"...ssssss....",
"....hhhh.....",
"..bJJbbJJb...",
".bbjJJJJjbb..",
".sbjJJJJjbs..",
".s.jJJJJj.s..",
"...DDDYDDD...",
"...wwwwww....",
"...ww..ww....",
"...OO..OO....",
"...OO..OO...."],None], pal={'C':'#6a5e4e','c':'#3e352c','h':'#a8582a','J':'#7a5232','j':'#3a2618','D':'#3a2818','Y':'#c8a040','w':'#5a5448','O':'#33281f','b':'#e4dccb'})

# The gravedigger (GD1, Art 2, owner Dec 14): by his shed in the Sunken Graveyard's west corner. References first ("pixel
# gravedigger", "video game gravedigger"): a wide slouched hat that shades the face, a long heavy coat muddy at the hem, and
# a long spade stood on its blade beside him. The spade carries the read, so it is as tall as his shoulder, with a T grip and
# a pale worn iron blade. A rust scarf is his one spot of colour (nobody else in Zone 1 wears one).
NPC['digger'] = dict(name='The gravedigger', job='Digs the graves', frames=[[
"....UUUU.....",
"...UUUUUU....",
"...NNNNNN....",
".uuuuuuuuuu..",
"...sesses....",
"...ghsshg....",
"...RRRRRR.ooo",
"..CCRRRCCC.o.",
".CCCCcCCCCso.",
".CCCCcCCC..o.",
".sCCCcCCC..o.",
"..CCCcCCC..o.",
"..CCCcCCC.III",
"..dCdcdCd.IiI",
"...ww..ww.IiI",
"...OO..OO..I."],None], pal={'U':'#4a4438','u':'#5c5546','N':'#2a2620','g':'#8a857a','h':'#a8a296','R':'#8a4a2c','C':'#4c4a44','c':'#34322e','d':'#5e4630','w':'#3a3028','O':'#2a221c','o':'#7a5a36','I':'#8e9298','i':'#b4b8bc'})

# ---- Draft 2 (owner notes, Nov 28): real idle loops instead of two-frame twitches, drawn on a taller grid so a coin,
# a lifted hat or sparks can rise above the head. Grid 17 x 24 fill (19 x 26 with outline); the body sits at BX, BY.
# Glow pixels (GLOW) are drawn without an outline so sparks and motes read as light.
GW, GH, BX, BY = 17, 24, 2, 8
GLOW = set('*+~^|qQ{}')  # | (v0.190): the fisher's line, thin with no outline
GLOWPAL = {'*':'#fff6c8','+':'#ffe070','~':'#9ad8ff','^':'#d8b0ff','|':'#b8b0a0','q':'#7a5a36','Q':'#a8865a','{':'#d4b474','}':'#8e7040'}  # { } (SB1): the stable master's hemp rope, no outline  # q/Q (v0.206): the fisher's rod, 1 px, no outline
gw=lambda id: NPC[id].get('gw',GW)   # v0.206: the fisher's grid is wider so his rod and line fit to his right
def frame(id, body_mods=None, over=None, bob=0, drop=()):
    rows=[list(r.ljust(13,'.')) for r in NPC[id]['frames'][0]]
    for (x,y),c in (body_mods or {}).items(): rows[y][x]=c
    g=[['.']*gw(id) for _ in range(GH)]
    for y,r in enumerate(rows):
        for x,c in enumerate(r):
            if c!='.' and c not in drop: g[y+BY-bob][x+BX]=c
    for (x,y),c in (over or {}).items():
        if 0<=x<gw(id) and 0<=y<GH: g[y][x]=c
    return g
def render(id, g, S=1):
    W,H=gw(id)+2,GH+2; pal={'W':'#e8f4ff',**COMMON, **NPC[id]['pal'], **GLOWPAL}
    G=[['.']*W]+[['.']+r+['.'] for r in g]+[['.']*W]
    solid=lambda x,y: 0<=x<W and 0<=y<H and G[y][x] not in GLOW and G[y][x]!='.'
    im=Image.new('RGBA',(W,H),(0,0,0,0))
    for y in range(H):
        for x in range(W):
            c=G[y][x]
            if c=='.':
                if any(solid(x+a,y+b) for a,b in((1,0),(-1,0),(0,1),(0,-1))): im.putpixel((x,y),(11,10,15,255))
            else:
                h=pal.get(c,'#ff00ff').lstrip('#'); im.putpixel((x,y),tuple(int(h[i:i+2],16) for i in (0,2,4))+(255,))
    return im.resize((W*S,H*S),Image.NEAREST) if S>1 else im
B=lambda x,y:(x+BX,y+BY)   # body coords -> grid coords

def _addover(g,o):
    g=[r[:] for r in g]
    for (x,y),c in o.items(): g[y][x]=c
    return g
def loop(id):
    """List of (grid, ms) for one idle loop."""
    F=[]
    if id=='smith':   # owner (Nov 28): he works an anvil right in front of him: hammer resting on it, raised overhead,
        # brought down on the face with a burst of sparks, twice, then a rest. The anvil stands on his ground line.
        anvil={}
        for x in range(2,12): anvil[B(x,11)]='n'                      # the face, horn to the left
        anvil[B(2,12)]='.'
        for x in range(4,11): anvil[B(x,12)]='N'
        for x in range(6,10): anvil[B(x,13)]='N'                      # the waist
        for y in (14,15):
            for x in range(5,11): anvil[B(x,y)]='K'                   # the stump it sits on
        nohammer={(10,10):'.',(10,11):'.',(10,12):'.',(11,12):'.',(10,13):'.',(11,13):'.'}
        rest={**nohammer,(10,10):'o',(9,10):'I',(8,10):'I'}                       # hammer head resting on the face, his hand on it
        up={**nohammer,(10,9):'.',(10,6):'s',(10,5):'s',(10,4):'o',(10,3):'o',(10,2):'I',(11,2):'I',(10,1):'I',(11,1):'I'}
        sp={B(8,9):'*',B(11,9):'+',B(7,10):'+',B(12,10):'*',B(9,8):'+',B(12,8):'+',B(6,9):'+'}
        sp2={B(12,9):'+',B(6,10):'+',B(10,8):'+'}
        F=[(frame(id,rest,anvil),800),(frame(id,up,anvil),240),(frame(id,rest,{**anvil,**sp}),110),(frame(id,rest,{**anvil,**sp2}),150),
           (frame(id,rest,anvil),260),(frame(id,up,anvil),240),(frame(id,rest,{**anvil,**sp}),110),(frame(id,rest,{**anvil,**sp2}),150),(frame(id,rest,anvil),900)]
    if id=='gems':    # owner (Nov 28): holds a bigger gem up to the light, then pulls out a magnifying glass and peers at it
        base={(10,10):'.',(10,11):'.'}
        big=lambda x,y:{B(x,y):'M',B(x+1,y):'m',B(x,y+1):'m',B(x+1,y+1):'m'}
        hold=lambda x,y:{**base,(10,9):'s'}
        up={**base,(10,9):'s',(10,8):'s',(11,7):'s',(11,6):'s'}       # arm raised high to her side
        eye={**base,(10,9):'s',(10,8):'s',(10,7):'s'}                  # gem brought to eye level
        glass={B(7,4):'B',B(8,4):'B',B(9,4):'B',B(7,5):'B',B(8,5):'L',B(9,5):'B',B(7,6):'B',B(8,6):'B',B(9,6):'B',B(7,7):'o',B(6,8):'o',B(5,9):'s'}
        gl={**glass,B(8,5):'*'}
        F=[(frame(id),900),
           (frame(id,up,big(11,4)),200),
           (frame(id,up,{**big(11,4),B(13,3):'*',B(12,2):'+',B(14,4):'+',B(11,2):'+'}),160),
           (frame(id,up,{**big(11,4),B(13,3):'+'}),200),
           (frame(id,eye,big(10,5)),220),
           (frame(id,eye,{**big(10,5),**glass}),500),
           (frame(id,eye,{**big(10,5),**gl,B(12,4):'+'}),160),
           (frame(id,eye,{**big(10,5),**glass}),400),
           (frame(id,eye,big(10,5)),200),
           (frame(id,{**base,(10,9):'s',(10,10):'m'}),300)]
    if id=='bank':    # flicks a coin high over his head, spinning (face, edge, face...), catches it, eyes follow it.
        # v0.190 (owner: a bit more animation): his arm dips, then snaps up to flick it, stays up a moment, then waits open-handed.
        F=[(frame(id),900)]
        dip={(10,9):'R',(10,10):'R',(11,10):'.',(10,11):'s'}                      # arm dropped, hand low by his hip
        F.append((frame(id,dip,{B(11,11):'Y'}),180))
        up={(10,10):'R',(11,10):'.',(10,9):'s',(11,8):'s',(11,7):'s'}              # arm snapped up beside his head
        ready={(11,10):'.',(10,9):'s'}                                             # hand open in front, waiting
        path=[-6,-10,-13,-15,-16,-15,-13,-10,-6,-3]
        for k,dy in enumerate(path):
            x,y=B(11,10); y+=dy; o={}
            if k%2==0: o={(x,y):'Y',(x+1,y):'Y',(x,y+1):'Y',(x+1,y+1):'Y'}   # face on
            else: o={(x,y):'+',(x,y+1):'+'}                                  # edge on: a thin bright line
            mods=dict(up if k<2 else ready)
            if dy<=-10: mods.update({(4,3):'L',(7,3):'L'})                    # glasses glint as he looks up
            F.append((frame(id,mods,o),80))
        F.append((frame(id,{**ready},{B(11,9):'*'}),160)); F.append((frame(id),700))
    if id=='marrow':  # v0.199 (owner): a real hat tip. His right hand comes up the side of his body to the brim, lifts the
        # hat a couple of pixels off his head (short dark hair showing under it), holds it, and sets it back down. The arm
        # stays outside the hat the whole time: hand at the brim's right end, never inside it.
        rows=[r.ljust(13,'.') for r in NPC[id]['frames'][0]]
        hat=[(x,y) for y in range(0,4) for x,c in enumerate(rows[y]) if c in 'RUNT']
        arm_up={(10,8):'D',(10,9):'.',(10,10):'.',(10,11):'.',(10,7):'D',(11,6):'D',(11,5):'s',(11,4):'s'}   # sleeve up the side, hand at the brim
        def lifted(dy):
            mods=dict(arm_up);over={}
            for x,y in hat: mods[(x,y)]='.'
            for x in range(3,9): mods[(x,3)]='H'                                   # hair under the hat
            for x in range(4,8): mods[(x,2)]='H'
            for x,y in hat: over[B(x,y-dy)]=rows[y][x]                             # the hat, raised
            for y in range(4-dy,6): over[B(11,y)]='D'                              # sleeve follows the hand up
            over[B(11,4-dy)]='s'                                                   # hand under the brim's right tip (v0.252: the brim is 12 wide, so the hand pushes it up from below instead of covering its tip)
            return mods,over
        up1=lifted(1);up2=lifted(2)
        F=[(frame(id),1100),(frame(id,arm_up),200),(frame(id,up1[0],up1[1]),120),(frame(id,up2[0],up2[1]),700),
           (frame(id,up1[0],up1[1]),120),(frame(id,arm_up),200),(frame(id),900)]
    if id=='wizard':  # owner (Nov 28): keep only the staff animation: the orb swirls and sends sparks floating up.
        # He stands still: no float, no beard sway, no hat star twinkle.
        n=10
        for k in range(n):
            o={}; ox,oy=B(10,1)
            o[(ox,oy)]='W' if k%3==0 else 'M'
            o[(ox-1,oy)]='~' if k%3==1 else 'M'; o[(ox+1,oy)]='~' if k%3==2 else 'M'
            for m in range(3):                      # three sparks drifting up from the orb, staggered
                t=(k+m*3)%n; mx=ox+(-1,1,0)[m]+(1 if t%4==2 else 0); my=oy-2-t
                if my>=0 and t<7: o[(mx,my)]='^' if m==1 else '~'
            F.append((frame(id,{},o),150))
    if id=='fisher':  # v0.206: the float bobs, now and then dips under (the tip twitches down, he lifts), then settles.
        # Rod: butt tucked under his forearm (grid 11,18), through his hand (12,17), up and out to the tip near (27,4).
        def scene(fy,tip=0,dip=False):
            o={(11,18):'q'}
            pts=[]
            x0,y0,x1,y1=12,17,27,4+tip
            n=max(abs(x1-x0),abs(y1-y0))
            for k in range(1,n+1): pts.append((round(x0+(x1-x0)*k/n),round(y0+(y1-y0)*k/n)))
            for k,(x,y) in enumerate(pts): o[(x,y)]='Q' if k>=len(pts)-4 else 'q'
            for y in range(5+tip,fy): o[(27,y)]='|'
            o[(27,fy)]='~' if dip else 'r'
            return frame(id,{},o)
        F=[(scene(22),900),(scene(23),500),(scene(22),900),(scene(23),500),(scene(23,2,True),180),(scene(22,1),160),(scene(21,-1),300),(scene(22),1100)]
    if id=='stable':  # SB1: the lead rope. Rest: the coil hangs from his right hand (viewer's right) by his boot. He lifts it,
        # slings it over his shoulder and leaves it there a beat, then slides it back down to his hand and gives it a small
        # swing, then waits. The ring is { lit hemp on top and left, } shaded bottom and right, no outline (see-through).
        def ring(x,y,w=4,h=5):          # an oval loop, top-left at body (x,y)
            o={}
            for i in range(1,w-1): o[B(x+i,y)]='{'; o[B(x+i,y+h-1)]='}'
            for j in range(1,h-1): o[B(x,y+j)]='{'; o[B(x+w-1,y+j)]='}'
            return o
        tail=lambda x,y,n:{B(x,y+k):'}' for k in range(n)}      # the loose end hanging down
        low=ring(10,11)                                         # hanging from his hand (hand at body 10,10)
        swing=ring(11,11)                                       # swung a pixel out
        armup={(10,10):'.',(10,9):'s',(10,8):'s',(10,7):'b',(9,7):'b'}   # forearm raised, hand at his shoulder
        lift={**ring(10,5,4,5)}                                 # coil held up at the shoulder
        shoulder={**ring(8,6,4,6),**tail(11,11,2)}              # over the shoulder: the loop round his upper arm, end hanging
        F=[(frame(id,{},{**low,**tail(12,15,1)}),1000),
           (frame(id,armup,lift),200),
           (frame(id,{},shoulder),1100),
           (frame(id,armup,lift),180),
           (frame(id,{},low),160),
           (frame(id,{},swing),150),
           (frame(id,{},low),150),
           (frame(id,{},swing),150),
           (frame(id,{},{**low,**tail(12,15,1)}),700)]
    if id=='digger':  # GD1: leans on the spade, lifts it, drives it in, heaves a clod of earth out to the side, stands it back up.
        rows=[r.ljust(13,'.') for r in NPC[id]['frames'][0]]
        sp=[(x,y) for y in range(6,16) for x in range(10,13) if x<len(rows[y]) and rows[y][x] in 'oIi']
        def spade(dy,dirt=None,cut=99,load=False):        # the spade moved dy rows (arm follows); cut: rows below ground hidden
            mods={p:'.' for p in sp};mods[(10,8)]='C' if dy<0 else '.';over={}
            for x,y in sp:
                if y+dy<=cut: over[B(x,y+dy)]=rows[y][x]
            over[B(10,8+dy)]='s'
            if dy<0: over[B(9,8+dy)]='C'
            if load: over[B(10,12+dy)]='d';over[B(11,12+dy)]='d';over[B(12,12+dy)]='d';over[B(11,11+dy)]='d'
            for p in dirt or []: over[B(*p)]='}'
            return frame(id,mods,over)
        F=[(frame(id),1500),(spade(-2),220),(spade(-3),160),(spade(2,[(9,14),(13,13)],15),90),(spade(2,[(8,13),(14,12),(13,14)],15),420),
           (spade(-1,None,99,True),200),(spade(-3,[(13,8),(14,9)]),110),(spade(-2,[(14,11),(14,13)]),130),(spade(-1),140),(frame(id),1300)]
    if id=='marrow' and F:  # v0.206 (owner: "make the sack bigger, if it'll read"): a tied burlap sack of goods hangs from
        # his left hand on every frame. v0.252 (owner: it looked a little off): the old one was a slanted wedge that painted
        # over his left trouser leg, so sack and leg ran together. Now a pear: a tuft of cloth above his fist, a dark rope
        # tie under it, then a round body 3 then 4 wide resting by his boot, lit on the left, shadowed right and low, kept
        # with a black outline always between it and his leg.
        # His frame is one column wider on the left (pad 1, exported as ox so the game draws him in the same spot), which
        # lets the sack keep its old size: 5 wide at the bottom, clear of his leg. Coordinates below are in the padded grid.
        F=[([['.']+r[:-1] for r in g],ms) for g,ms in F]
        sack={(3,19):'K',(4,19):'s',                                # tuft of gathered cloth, his hand on the neck
              (3,20):'K',(4,20):'b',                                # bunched neck and the rope tie
              (1,21):'K',(2,21):'L',(3,21):'K',(4,21):'K',
              (0,22):'K',(1,22):'L',(2,22):'L',(3,22):'K',(4,22):'P',
              (0,23):'P',(1,23):'K',(2,23):'K',(3,23):'P',(4,23):'P'}   # round bottom resting by his boot
        F=[(_addover(g,sack),ms) for g,ms in F]
    return F

# ---- The wizard's walk (TU1a, Dec 14): he leads the player from the crossroads to town and round the square.
# MODEL SHEET, measured off his standing frame above (body grid, 1 px = 1 game px; every view uses these numbers):
#   hat rows 0-4: tip 1, 2, crown 4, 6, brim 9 wide, the tip bends to HIS LEFT. Head 6 wide: one eye row (5).
#   beard rows 6-11, widest 6, down to the belt. Robe rows 7-14: shoulders 8, body 8. Shoes 2 wide x 1 row (15), 2 px apart.
#   staff 1 px, rows 2-15, orb centre row 1 (3 wide, 2 high), always in HIS LEFT hand, hand 3 rows under the eyes.
# So: facing us the staff is on our right; from behind on our left; facing east it's in the FAR hand (drawn behind him);
# facing west it's in the NEAR hand (arm and staff drawn over the robe). West is its own layering, not a mirrored picture.
# Technique noted from robed-caster walk sheets: the hem is the walk (feet only peep out), torso nearly rigid, 1 px bob at
# the passing pose, and loose ends (beard tip, hat tip) move one frame after the body.
# CYCLE: 8 frames x 90 ms, 2 steps. In side views a planted shoe (and the planted staff) slides back 3 px a frame = 34 px/s,
# the player's walking pace, so nothing skates on the ground. Frames 0-3 stand on his right foot + staff, 4-7 on his left.
WPAD=3; WGW=GW+2*WPAD; WMS=90; WPACE=34
W_UP =[0,1,1,0]*2                    # the body's bob (passing pose is highest)
W_LAG=[0,0,1,0]*2                    # the beard tip rises a frame after the body (the beard stretches a pixel, then catches up)
W_SWAY=[0,1,1,1,0,-1,-1,-1]          # which way the loose ends lean, front and back views
W_LIFT=[0,0,0,1,2,2,2,1]             # the staff: planted three frames, carried forward through the other step
# Front and back views (owner, Dec 14: his right foot looked funny north to south; keep the limp). What was wrong: the hem's corner
# stuck out a pixel past his right side for three frames like a toe (on his left the staff hid it), the landing shoe grew to a
# 2 x 2 block, the lifted one was a brown chip up in the robe, and the other shoe was usually missing. Now both shoes are always
# 2 x 1 on the ground row: lit when nearer us, one shade darker when further off, tucked under the hem for two frames while swinging.
# The limp is in the body: propped on the staff he rises for two frames and leans his head to it; on the other foot he only gets one.
W_UPF =[0,1,1,0,0,1,0,0]
W_LAGF=[0,0,1,0,0,0,0,0]
W_LEAN=[0,1,1,0,0,0,0,0]             # head and hat a pixel toward the staff
W_SHOE={False:'OOOzz..O',True:'zOOOO..z'}   # one shoe through its own 8 frames (it lands on frame 0); True = seen from behind
def _wput(g,x,y,c):
    X,Y=x+BX+WPAD,y+BY
    if 0<=X<WGW and 0<=Y<GH: g[Y][X]=c
def _worb(g,x,y,k,back=0):           # the idle's orb: the light goes round it and three sparks drift up (trailing behind in side views)
    for dx in (-1,0,1): _wput(g,x+dx,y,'M')
    _wput(g,x,y-1,'M'); _wput(g,x,y,'W' if k%4==0 else 'M')
    if k%4==1: _wput(g,x-1,y,'~')
    if k%4==3: _wput(g,x+1,y,'~')
    for m in range(3):
        t=(k+m*3)%8
        if t<6: _wput(g,x+(-1,1,0)[m]+back*((t+2)//2),y-2-t,'^' if m==1 else '~')
def _wrow(g,x0,y,s):
    for i,c in enumerate(s):
        if c!='.': _wput(g,x0+i,y,c)
def _what(g,rows,up,tipx,x=0):           # the hat rides the body; only its tip leans, a frame late
    for y in (1,2,3,4): _wrow(g,x,y-up,rows[y])
    _wrow(g,x+tipx,0-up,rows[0])
def _wfacing(k,back):
    """Toward us (back=False) or away from us: the standing frame, and the same body seen from behind."""
    up,lag,sw=W_UPF[k],W_LAGF[k],W_SWAY[k]; g=[['.']*WGW for _ in range(GH)]
    mir=lambda r: (r.ljust(12,'.')[:12])[::-1]
    std=[r.ljust(13,'.') for r in NPC['wizard']['frames'][0]]
    body=[r[:10]+'..' for r in std]                                    # without the staff side (x 10 up)
    hat=body[:5]; robe={y:body[y].replace('s','V') if y>6 else body[y] for y in range(5,15)}
    robe[10]='..VVBBBBVV..'
    if back:
        hat=[mir(r) for r in hat]
        robe={5:'...BBBBBB...',6:'...VBBBBV...',7:'..VVVVVVVV..',8:'.VVVVVVVVVV.',9:'.VVVVVVVVVV.',10:'..VVVVVVVV..',11:'..VVVVVVVV..',12:'..VVVVYVVV..',13:'..VVVVVVVV..',14:'..VVVVVVVV..'}
    flip=(lambda x:11-x) if back else (lambda x:x)
    # hem first: fixed on the ground line, its corners still; only the fold swings toward the foot that's forward
    if back: sw=-sw
    ln=W_LEAN[k]*(-1 if back else 1)
    _wrow(g,0,12,robe[12])
    for y in (13,14): _wrow(g,0,y,robe[y])
    for y in (13,14): _wput(g,{0:5,1:6,-1:4}[sw] if y==14 else 5,y,'v')       # one fold down the middle that swings with the hem
    # body
    if up: _wrow(g,0,11,'..VVVVVVVV..')
    for y in range(5,12):
        r=robe[y]
        if not back and y in (10,11): r='..VVVVVVVV..'
        _wrow(g,ln if y<7 else 0,y-up,r)
    if not back:                                                       # beard tip: a frame late, swinging a pixel
        bs=W_SWAY[(k-1)%8]; _wrow(g,0,10-up,'....BBBB'); _wrow(g,bs if k%4 in (2,3) else 0,11-lag,'.....BB')
        if up and not lag: _wrow(g,0,10,'....BBBB')
    _what(g,hat,up,(1 if sw>0 else 0)*(-1 if back else 1),ln)
    # shoes: same two pixels on the ground row as when he stands
    for xs,c in (((3,4),W_SHOE[back][k]),((7,8),W_SHOE[back][(k+4)%8])):
        for x in xs: _wput(g,flip(x),15,c)
    # free arm: hand swings a pixel, opposite to its own foot
    ah=10+(1 if k in (3,4,5) else 0)-up; _wput(g,flip(1),ah,'s'); _wput(g,flip(1),ah-1,'V')
    # the staff, straight up and down, lifted and set down; his hand stays on it
    sx,ly=flip(10),W_LIFT[k]
    for y in range(2,16): _wput(g,sx,y-ly,'o')
    _worb(g,sx,1-ly,k); _wput(g,sx,7-up,'s')
    return g
W_FOOT=[4,1,-2,-4,-4,-1,2,4]; W_FLY=[0,0,0,0,1,1,1,1]                  # a shoe's place under him (from his middle), and off the ground
W_BASE=[13,10,7,8,10,12,13,14]; W_TOP=[10,11,11,12,12,11,10,10]        # the staff's foot and its orb in side views
W_SIDE=["....U.......","....UU......","....UUUU....","...UUYUUU...",".UUUUUUUUU..","...BBsses...","...BBBBBBB..","...VVBBBBB..","..VVVBBBBB..","..VVVVBBBB..","..VVVVVVV...","..VVVVVVV...","..VVVYVVV...","..VVVVVVV...","..VVVVVVV..."]
def _wside(k,west):
    """Drawn facing east (x to the right); west flips the plan but puts the staff arm on the near side."""
    up,lag=W_UP[k],W_LAG[k]; g=[['.']*WGW for _ in range(GH)]
    ly=W_LIFT[k]; by,ty=15-ly,1-ly; b,t=W_BASE[k],W_TOP[k]
    sx=lambda y: round(t+(b-t)*(y-ty)/(by-ty))
    hy=8-up
    def staff():
        for y in range(ty+1,by+1): _wput(g,sx(y),y,'o')
        _worb(g,t,ty,k,-1)
    def shoe(j,near):
        x=5+W_FOOT[j]
        if W_FLY[j]: _wrow(g,x-1,14,'OO' if j==4 else 'OOO')
        else: _wrow(g,x-1,15,'OOO')
    far,near=(k,(k+4)%8) if west else ((k+4)%8,k)                       # right foot = phase k; it's the near one facing east
    if not west: staff(); _wput(g,sx(hy),hy,'s'); _wput(g,sx(hy)-1,hy,'V')
    shoe(far,False)
    spread=k%4 in (0,3)
    # hem on the ground line: opens fore and aft at the long stride, trails behind a frame later
    _wrow(g,0,12,W_SIDE[12]); _wrow(g,0,13,W_SIDE[13]+''); _wrow(g,0,14,W_SIDE[14])
    if spread: _wput(g,9,14,'V'); _wput(g,9,13,'V')
    if k%4!=2: _wput(g,1,14,'V')
    if k%4==0: _wput(g,1,13,'V')
    fold={0:6,1:5,2:4,3:3}[k%4]; _wput(g,fold,14,'v'); _wput(g,fold,13,'v')
    if up: _wrow(g,0,11,W_SIDE[11])
    for y in range(5,12): _wrow(g,0,y-up,W_SIDE[y])
    _wrow(g,0,10-up,'.......BBB'); _wrow(g,-1 if k%4 in (1,2) else 0,11-lag,'........BB')
    if up and not lag: _wrow(g,0,10,'.......BBB')
    _what(g,W_SIDE,up,-1 if k%4 in (1,2) else 0)
    if not W_FLY[near]: shoe(near,True)
    elif near in (4,7): shoe(near,True)
    if west:                                                           # near arm reaches across to the staff, then the staff over all
        for x in range(4,sx(hy)): _wput(g,x,hy+(1 if x<6 else 0),'V')
        for x in range(5,sx(hy)): _wput(g,x,hy+1 if x>=6 else hy+2,'v')
        staff(); _wput(g,sx(hy),hy,'s')
    else:                                                              # free arm swings against its own (near) foot
        a=[-1,0,1,2,2,1,0,-1][k]; hx=4+a
        _wput(g,4,8-up,'v'); _wput(g,4+(a>0),9-up,'v'); _wput(g,hx,10-up,'s'); _wput(g,hx-1 if a<=0 else hx+1,10-up,'v')
    if west: g=[[r[2*(BX+WPAD)+11-x] if 0<=2*(BX+WPAD)+11-x<WGW else '.' for x in range(WGW)] for r in g]
    return g
def wizard_walk(): return {'s':[_wfacing(k,False) for k in range(8)],'n':[_wfacing(k,True) for k in range(8)],
                           'e':[_wside(k,False) for k in range(8)],'w':[_wside(k,True) for k in range(8)]}
WALKS={'wizard':dict(views=wizard_walk,ms=WMS,pace=WPACE,ox=WPAD,pal={'v':'#341c4e','z':'#2a221c'})}   # v: one shade under his robe, for the fold that swings in the hem; z: the shoe that's further off

if __name__=='__main__':
    out='art/drafts/townsfolk-draft2'; ids=list(NPC); S=8
    loops={id:loop(id) for id in ids}
    # sheet: every frame of every loop, one row per person
    mx=max(len(v) for v in loops.values()); cw=(max(gw(i) for i in ids)+2)*S+10
    sheet=Image.new('RGB',(mx*cw+20,len(ids)*((GH+2)*S+30)+10),'#1e2226'); d=ImageDraw.Draw(sheet)
    for r,id in enumerate(ids):
        for c,(g,ms) in enumerate(loops[id]):
            im=render(id,g,S); sheet.paste(im,(10+c*cw,10+r*((GH+2)*S+30)),im)
        d.text((10,10+r*((GH+2)*S+30)+(GH+2)*S+4),NPC[id]['name'],fill='#e8e2d4')
    sheet.save(out+'-frames.png')
    # one GIF per person at 6x, true timings
    for id in ids:
        fr=[];du=[]
        for g,ms in loops[id]:
            bg=Image.new('RGB',((gw(id)+2)*6,(GH+2)*6),'#2f3d26'); im=render(id,g,6); bg.paste(im,(0,0),im); fr.append(bg); du.append(ms)
        fr[0].save(f'{out}-{id}.gif',save_all=True,append_images=fr[1:],duration=du,loop=0)
    print('ok')

# ---- Game export (v0.157): python3 tools/townsfolk_draft.py --game -> js/data/townsfolk.js (numbers only).
LINES = {
  'smith': ["Iron, fire and patience. That's the whole trade.", "Lost a fight? Go find your soul before it gets cold out there.", "Mind the sparks.", "The dog's not for sale. I've been asked."],
  'gems': ["An orb, a steady hand and a good eye. That's all enchanting is.", "Plus five is as far as any steel will take it. I've tried.", "Hold still, the light's just right."],
  'bank': ["Your things are safe with me. Safer than with you, out there.", "Deposits, withdrawals. No questions asked. Well, a few.", "Heads I keep it, tails you lose.", "Every coin counted. Twice, on a slow day."],
  'marrow': ["Rat whiskers, beetle shells, old bones... bring them to me, I buy it all.", "They say Old Gnawbone ate a whole cart once. Wheels and all.", "Orbs? I've a few. Not cheap, mind.", "One person's junk is another person's... also junk. But I'll buy it."],
  'fisher': ["Shh. You'll scare the fish.", "Big beetle lives out past the marsh, north-west, by a still pond. Shell like an anvil. I don't fish there any more.", "Twenty years on this creek. Caught a boot once. Good boot."],
  'stable': ["Fine steeds, every one. Not cheap. Worth every coin.", "Mind the back end of that one. She kicks."],
  'digger': ["Folk keep on about some floating eye. Never seen it. Seen plenty of the dead get up, though.", "Dig 'em down, they climb back up. Job for life."],
  'wizard': ["Ah, you're up. The dead won't stay buried; my orb will call you when I need you.", "Horses? Ask the stable master. I just keep him in business.", "Mind the orb. It bites.", "Another one fell out of the sky this morning. You lot are multiplying.", "Don't stand in the fire. People always stand in the fire."],
}
def outlined(g):   # a grid -> text rows with the 1 px black outline
    W,H=len(g[0])+2,len(g)+2;G=[['.']*W]+[['.']+r+['.'] for r in g]+[['.']*W]
    solid=lambda x,y: 0<=x<W and 0<=y<H and G[y][x] not in GLOW and G[y][x]!='.'
    return [''.join(('k' if any(solid(x+a,y+b) for a,b in((1,0),(-1,0),(0,1),(0,-1))) else '.') if G[y][x]=='.' else G[y][x] for x in range(W)) for y in range(H)]
def export(path='js/data/townsfolk.js'):
    import json
    out={}
    for id in NPC:
        frames=[];seq=[]
        for g,ms in loop(id):
            rows=outlined(g)
            key='\n'.join(rows)
            if key not in frames: frames.append(key)
            seq.append([frames.index(key),ms])
        walk=None
        if id in WALKS:   # TU1a: a walk, one loop per view (s, n, e, w); its frames follow the idle's in the same list, ox spare columns each side
            w=WALKS[id];walk={'pace':w['pace'],'ox':w['ox'],'views':{}}
            for v,gs in w['views']().items():
                sq=walk['views'][v]=[]
                for g in gs:
                    key='\n'.join(outlined(g))
                    if key not in frames: frames.append(key)
                    sq.append([frames.index(key),w['ms']])
        used=set(''.join(frames))-set('.\n')
        pal={c:v for c,v in {'W':'#e8f4ff','k':'#0b0a0f',**COMMON,**NPC[id]['pal'],**WALKS.get(id,{}).get('pal',{}),**GLOWPAL}.items() if c in used}
        out[id]={'name':NPC[id]['name'],'job':NPC[id]['job'],'lines':LINES[id],'pal':pal,'frames':[f.split('\n') for f in frames],'seq':seq}
        if walk: out[id]['walk']=walk
        if NPC[id].get('pad'): out[id]['ox']=NPC[id]['pad']   # v0.252: extra columns on the left; the game shifts him back by ox
    src=('// Town 1 townsfolk (v0.157, map lane; owner OK\'d draft 2, Nov 28): smith, gem cutter, banker, Marrow the Peddler, the wizard.\n'
         '// Numbers only, generated by tools/townsfolk_draft.py --game. Each frame is 19 x 26 (body 15 x 18 at the bottom, room above for\n'
         '// a coin, a lifted hat or sparks); seq is the idle loop as [frame, ms]. Glow pixels (* + ~ ^) have no outline.\n'
         '// walk (TU1a, the wizard): views s/n/e/w as [frame, ms] loops, drawn for pace px/s; those frames have ox spare columns on each side.\n'
         "'use strict';\nconst TOWNSFOLK="+json.dumps(out,separators=(',',':'))+';\n')
    open(path,'w').write(src); print('wrote',path,len(src),'bytes')
if __name__=='__main__' and '--game' in sys.argv: export()
