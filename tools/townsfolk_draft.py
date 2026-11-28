# Town 1 townsfolk, draft 1 (map chat, Nov 28): smith, gem cutter, banker, Marrow the Peddler and the wizard, drawn
# pixel by pixel at 15 x 18 like the players (13 x 16 fill + outline), facing front, two idle frames each.
# python3 tools/townsfolk_draft.py -> art/drafts/townsfolk-draft1.png (sheet), .gif (idle loop), -town.png (in place)
import sys, os
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(__file__))
from player_rags import outline, COMMON

NPC = {}
# Smith (repair): bald and burly, black beard, leather apron over a grey shirt, bare forearms, a hammer.
NPC['smith'] = dict(name='Smith', job='Repairs your gear', frames=[[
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
NPC['marrow'] = dict(name='Marrow the Peddler', job='Buys junk, sells orbs', frames=[[
"..RRRRRRR....",
".RrrrrrrrR...",
".PPPTTTTPP.oo",
"TTTTTTTTTTT.o",
".P.sesses.P.o",
".P.ssssss.P.o",
".P..hhhh..P.o",
".PDDDDDDDDPso",
".PDDDyDDDDP.o",
"isDDDDyDDD..o",
"I.DDDDDyDD..o",
"*.DDDDDDDD..o",
"I.DDDDDDDD..o",
"...ww..ww...o",
"...ww..ww...o",
"...OO..OO...o"],None], pal={'P':'#b0965e','R':'#8a3a2a','r':'#6a2a20','T':'#4a3a2a','h':'#6a5a4a','H':'#3e2a1c','D':'#5a5a3a','y':'#3a2818','I':'#3e3a36','i':'#2a2826','o':'#6e4a2a'})  # v0.193: I/i lantern frame and wire, * its flame
# The wizard (main quest): long white beard to the belt, deep violet robe with gold stars, tall bent hat, a staff
# with a glowing orb (he talks to you through his scrying orb).
NPC['wizard'] = dict(name='The wizard', job='Main quest; sells horses on the side', frames=[[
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
NPC['fisher'] = dict(name='Old Wick', job='Fishes the crossroads creek', frames=[[
".............",
".............",
"....HHHH.....",
"...HHHHHH....",
".jHHHHHHHHj..",
"...hsssssh...",
"...sesses....",
"...gssssg....",
"..VVggggVV...",
".sVVVggVVVs..",
"..VVVVVVVV...",
".wwVVVVVVww..",
"ww..VVVV..ww.",
"ww........ww.",
"OO........OO.",
"............."]], pal={'H':'#c8a85a','j':'#9a7c40','h':'#9a948a','g':'#9a948a','V':'#4a5a3a','o':'#6e4a2a','r':'#c0302a','R':'#e8e2d0','w':'#5a4a3a'})

# ---- Draft 2 (owner notes, Nov 28): real idle loops instead of two-frame twitches, drawn on a taller grid so a coin,
# a lifted hat or sparks can rise above the head. Grid 17 x 24 fill (19 x 26 with outline); the body sits at BX, BY.
# Glow pixels (GLOW) are drawn without an outline so sparks and motes read as light.
GW, GH, BX, BY = 17, 24, 2, 8
GLOW = set('*+~^|')  # | (v0.190): the fisher's line, thin with no outline
GLOWPAL = {'*':'#fff6c8','+':'#ffe070','~':'#9ad8ff','^':'#d8b0ff','|':'#b8b0a0'}
def frame(id, body_mods=None, over=None, bob=0, drop=()):
    rows=[list(r.ljust(13,'.')) for r in NPC[id]['frames'][0]]
    for (x,y),c in (body_mods or {}).items(): rows[y][x]=c
    g=[['.']*GW for _ in range(GH)]
    for y,r in enumerate(rows):
        for x,c in enumerate(r):
            if c!='.' and c not in drop: g[y+BY-bob][x+BX]=c
    for (x,y),c in (over or {}).items():
        if 0<=x<GW and 0<=y<GH: g[y][x]=c
    return g
def render(id, g, S=1):
    W,H=GW+2,GH+2; pal={'W':'#e8f4ff',**COMMON, **NPC[id]['pal'], **GLOWPAL}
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
    if id=='marrow':  # owner (Nov 28): the lifted hat clashed with his pack. Now he reaches up, takes the hat off and holds it
        # at his chest (his hair shows), then puts it back on.
        rows=NPC[id]['frames'][0]
        hat=[(x,y) for y in range(4) for x,c in enumerate(rows[y].ljust(13,'.')) if c=='T']
        reach={(11,7):'.',(11,4):'s',(11,5):'s',(11,6):'s',(11,3):'s'}
        # v0.190 (owner: the hair didn't read): a plain short haircut. v0.193 (owner: it looked unfinished): the hat's red
        # crown now comes off with the brim (it used to stay on his head), only the pack's two frame poles show above him,
        # and the hat he holds at his chest is the same hat: red crown over a brown brim.
        off={}
        for y in range(2):
            for x in range(13): off[(x,y)]='.'
        off[(1,1)]='P';off[(9,1)]='P'                                   # the pack frame's poles behind his head
        for x,y in hat:
            if y==3: off[(x,y)]='H' if 3<=x<=8 else ('P' if x in (1,10) else '.')
            elif y==2: off[(x,y)]='H' if 4<=x<=7 else 'P'
            else: off[(x,y)]='P'
        for x in range(13):
            if (x,2) not in off and NPC[id]['frames'][0][2].ljust(13,'.')[x]=='P': off[(x,2)]='P' if x in (1,9) else '.'
        off[(3,4)]='H';off[(8,4)]='H'
        chest={B(5,7):'R',B(6,7):'R',B(7,7):'r'}                          # crown
        for x in range(3,10): chest[B(x,8)]='T'                           # brim
        chest[B(10,8)]='s'
        F=[(frame(id),1000),(frame(id,reach),220),(frame(id,{**off,(11,7):'.'},chest),1000),(frame(id,reach),220),(frame(id),900)]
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
    if id=='fisher':  # the rod runs from his hands up and out to the right; the line drops to a red float that bobs,
        # dips under now and then (the tip twitches), and he tugs, then settles. Coordinates on the 17 x 24 grid.
        def rod(tip_dy=0):
            o={}
            pts=[(13,16),(14,15),(14,14),(15,13),(15,12),(16,11),(16,10+tip_dy)]   # the rod, from his hand up to the tip
            for x,y in pts: o[(x,y)]='o'
            return o
        def line(fy,tip_dy=0,dip=False):
            o={}
            for y in range(11+tip_dy,fy): o[(16,y)]='|'  # the line: one pale pixel wide, no outline
            if dip: o[(16,fy)]='~'                                      # the float just under: a ripple
            else: o[(16,fy)]='r'
            return o
        base=lambda fy,td=0,dip=False:{**rod(td),**line(fy,td,dip)}
        F=[(frame(id,{},base(19)),900),(frame(id,{},base(20)),500),(frame(id,{},base(19)),900),(frame(id,{},base(20)),500),
           (frame(id,{},base(20,1,True)),180),(frame(id,{},base(19,1)),160),(frame(id,{},base(18,-1)),300),(frame(id,{},base(19)),1100)]
    return F

if __name__=='__main__':
    out='art/drafts/townsfolk-draft2'; ids=list(NPC); S=8
    loops={id:loop(id) for id in ids}
    # sheet: every frame of every loop, one row per person
    mx=max(len(v) for v in loops.values()); cw=(GW+2)*S+10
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
            bg=Image.new('RGB',((GW+2)*6,(GH+2)*6),'#2f3d26'); im=render(id,g,6); bg.paste(im,(0,0),im); fr.append(bg); du.append(ms)
        fr[0].save(f'{out}-{id}.gif',save_all=True,append_images=fr[1:],duration=du,loop=0)
    print('ok')

# ---- Game export (v0.157): python3 tools/townsfolk_draft.py --game -> js/data/townsfolk.js (numbers only).
LINES = {
  'smith': ["Dented, chipped, cracked: bring it here, I'll hammer it true.", "Death is hard on armour. Easy on my purse.", "Mind the sparks."],
  'gems': ["An orb, a steady hand and a good eye. That's all enchanting is.", "Plus five is as far as any steel will take it. I've tried.", "Hold still, the light's just right."],
  'bank': ["Your things are safe with me. Safer than with you, out there.", "Deposits, withdrawals. No questions asked. Well, a few.", "Heads I keep it, tails you lose."],
  'marrow': ["Rat whiskers, beetle shells, old bones... bring them to me, I buy it all.", "They say Old Gnawbone ate a whole cart once. Wheels and all.", "Orbs? I've a few. Not cheap, mind."],
  'fisher': ["Shh. You'll scare the fish.", "Big beetle lives up past the reeds, north-east, by a still pond. Shell like an anvil. I don't fish there any more.", "Twenty years on this creek. Caught a boot once. Good boot."],
  'wizard': ["Ah, you're up. The dead won't stay buried; my orb will call you when I need you.", "Horses? Yes, I sell them. Don't ask why.", "Mind the orb. It bites."],
}
def export(path='js/data/townsfolk.js'):
    import json
    out={}
    for id in NPC:
        frames=[];seq=[]
        for g,ms in loop(id):
            W,H=GW+2,GH+2;G=[['.']*W]+[['.']+r+['.'] for r in g]+[['.']*W]
            solid=lambda x,y: 0<=x<W and 0<=y<H and G[y][x] not in GLOW and G[y][x]!='.'
            rows=[''.join(('k' if any(solid(x+a,y+b) for a,b in((1,0),(-1,0),(0,1),(0,-1))) else '.') if G[y][x]=='.' else G[y][x] for x in range(W)) for y in range(H)]
            key='\n'.join(rows)
            if key not in frames: frames.append(key)
            seq.append([frames.index(key),ms])
        used=set(''.join(frames))-set('.\n')
        pal={c:v for c,v in {'W':'#e8f4ff','k':'#0b0a0f',**COMMON,**NPC[id]['pal'],**GLOWPAL}.items() if c in used}
        out[id]={'name':NPC[id]['name'],'job':NPC[id]['job'],'lines':LINES[id],'pal':pal,'frames':[f.split('\n') for f in frames],'seq':seq}
    src=('// Town 1 townsfolk (v0.157, map lane; owner OK\'d draft 2, Nov 28): smith, gem cutter, banker, Marrow the Peddler, the wizard.\n'
         '// Numbers only, generated by tools/townsfolk_draft.py --game. Each frame is 19 x 26 (body 15 x 18 at the bottom, room above for\n'
         '// a coin, a lifted hat or sparks); seq is the idle loop as [frame, ms]. Glow pixels (* + ~ ^) have no outline.\n'
         "'use strict';\nconst TOWNSFOLK="+json.dumps(out,separators=(',',':'))+';\n')
    open(path,'w').write(src); print('wrote',path,len(src),'bytes')
if __name__=='__main__' and '--game' in sys.argv: export()
