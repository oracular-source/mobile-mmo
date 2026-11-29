"""Slot looks draft 1 (character lane, owner Nov 28): a designed look for every class's off hand, as a ladder like the
weapons (looks 1-4 by power, plus a pink in Malrec's colours), and the other visible slots (legs, feet, hands, neck) on top
of today's Zone 1 blue head and chest. Drawn onto the real game pictures (tools/slot_looks_capture.py -> /tmp/od/frames.json).
Run: python3 tools/slot_looks_capture.py && python3 tools/slot_looks_draft.py -> /tmp/od/out/*.gif (animated review clips)."""
import json,base64,io,os
from PIL import Image,ImageDraw,ImageFont
D=json.load(open('/tmp/od/frames.json'));OUT='/tmp/od/out';os.makedirs(OUT,exist_ok=True)
def rgb(h):h=h.lstrip('#');return tuple(int(h[i:i+2],16) for i in (0,2,4))+(255,)
def load(f):return Image.open(io.BytesIO(base64.b64decode(f[1].split(',')[1]))).convert('RGBA')
K=rgb('#0b0a0f');SKIN={rgb(c)[:3] for c in ('#f0c99a','#d9a77c','#b07f5c')}
MAL=dict(soot='#3d3639',soot2='#2e2a2c',rim='#4a4246',ember='#ff7a2a',ember2='#ffb04a')
CW={'warrior':'#ffd27a','paladin':'#6aa8ff','shadowknight':'#ff3b30','cleric':'#fff0b0','rogue':'#9aff7d','ranger':'#7dffa6',
    'bard':'#ff7dc8','shaman':'#7de0d0','wizard':'#7dbbff','necro':'#b48cff','druid':'#7dffa6','enchanter':'#e0c3ff','magician':'#ff9a4a'}

# ---------- Off-hand designs. Grid chars are looked up in the look's palette; 'H' marks where the hand closes (not drawn).
# mode: front = drawn over the body (shields); held = drawn over the body, then the hand redrawn on top; back = behind the body.
WOOD=dict(p='#7a5230',q='#5e3d22')
OFF={}
OFF['warrior']=('Round shield','front',[
 ([".qpq.","qpqpq","pqbqp","qpqpq","pqHqp",".qpq."],dict(WOOD,b='#3a3236')),
 ([".qpq.","qpqpq","xxbxx","qpqpq","pqHqp",".qpq."],dict(WOOD,b='#9aa0a8',x='#7c828e')),
 ([".rrr.","rpqpr","xxbxx","rpqpr","rqHqr",".rrr."],dict(WOOD,r='#9aa0a8',b='#c9a24a',x='#7c828e')),
 (["..rrr..",".rpqpr.","rqpqpqr","rxxgxxr","rqpqpqr",".rpHpr.","..rrr.."],dict(p='#8a6038',q='#6e4a2a',r='#d8dce2',x='#b8bec6',g='#ffd27a')),
 (["..rrr..",".rpqpr.","rqpqpqr","rxxgxxr","rqpqpqr",".rpHpr.","..rrr.."],dict(p=MAL['soot'],q=MAL['soot2'],r=MAL['rim'],x=MAL['rim'],g=MAL['ember']))])
OFF['paladin']=('Heater shield','front',[
 (["qpqpq","pqpqp","qpqpq","pqHqp",".qpq.","..q.."],WOOD),
 (["rrrrr","rfffr","rfffr","rfHfr",".rfr.","..r.."],dict(r='#9aa0a8',f='#d8d0c0')),
 (["rrrrr","rfcfr","rcccr","rfHfr",".rcr.","..r.."],dict(r='#b8bec6',f='#e8e2d4',c='#3a68c0')),
 (["rrrrrrr","rffcffr","rffcffr","rccgccr","rffcffr",".rfHfr.","..rcr..","...r..."],dict(r='#e8c060',f='#f0ead8',c='#3a68c0',g='#9fd8ff')),
 (["rrrrrrr","rffcffr","rffcffr","rccgccr","rffcffr",".rfHfr.","..rcr..","...r..."],dict(r=MAL['rim'],f=MAL['soot'],c=MAL['ember'],g=MAL['ember2']))])
OFF['shadowknight']=('Kite shield','front',[
 ([".qpq.","qpqpq","pqpqp","qpHpq",".qpq.",".qpq.","..q.."],dict(p='#4a3a34',q='#382b27')),
 ([".rrr.","rfffr","rfsfr","rfHfr",".rfr.",".rfr.","..r.."],dict(r='#5a5860',f='#4a3a34',s='#8a8d94')),
 ([".rrr.","rfcfr","rfcfr","rfHfr",".rcr.",".rcr.","..r.."],dict(r='#6a6870',f='#2a2830',c='#a02030')),
 ([".rrr.","rcccr","rcbcr","rcHcr",".rcr.",".rcr.","..r.."],dict(r='#8a8890',c='#a02030',b='#e4dccb')),
 None])
OFF['cleric']=('Buckler with a sun','front',[
 (["qpq","pHp","qpq"],WOOD),
 ([".rrr.","rsssr","rsbsr","rsHsr",".rrr."],dict(r='#7c828e',s='#a8adb5',b='#6a6e76')),
 ([".rrr.","rsusr","ruuur","rsHsr",".rrr."],dict(r='#7c828e',s='#b8bec6',u='#c9a24a')),
 (["..rrr..",".rwuwr.","rwwuwwr","ruuguur","rwwuwwr",".rwHwr.","..rrr.."],dict(r='#e8c060',w='#f0ead8',u='#ffd860',g='#fff6c8')),
 (["..rrr..",".rwuwr.","rwwuwwr","ruuguur","rwwuwwr",".rwHwr.","..rrr.."],dict(r=MAL['rim'],w=MAL['soot'],u=MAL['ember'],g=MAL['ember2']))])
import re as _re
_W=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','js','data','weapons.js')).read()
_WL=json.loads(_re.search(r'const WEAPON_LOOKS=(\{.*?\});',_W).group(1));_WP=json.loads(_re.search(r'const WEAPON_PAL=(\{.*?\});',_W).group(1))
def dagger(look,maker=None):
    g,grip=_WL['dagger'][str(look)];g=g[::-1];grip=len(g)-1-grip   # point down
    pal=dict(_WP['base']);pal.update(_WP['look'][str(look)]);pal['g']='#9aff7d'
    g=[r if i!=grip else r[:len(r)//2]+'H'+r[len(r)//2+1:] for i,r in enumerate(g)]
    return (g,{k:v for k,v in pal.items() if k!='k'})
OFF['rogue']=('Second dagger','held',[dagger(1),dagger(2),dagger(3),dagger(4),None])
OFF['ranger']=('Quiver','back',[
 (["f...",".tt.","..tt","...t","...H"],dict(f='#c8c0a8',t='#6e4a2a')),
 (["ff..","ftt.",".ttt","..tt","...H"],dict(f='#d8d0bc',t='#6e4a2a')),
 (["gfg.","fttb",".ttt","..tb","...H"],dict(f='#d8d0bc',g='#7dffa6',t='#7a5230',b='#c9a24a')),
 (["g.g..","fgfg.",".fttb","..ttt","...tb","....H"],dict(f='#f0ead8',g='#7dffa6',t='#8a5a30',b='#e8c060')),
 (["g.g..","fgfg.",".fttb","..ttt","...tb","....H"],dict(f=MAL['ember2'],g=MAL['ember'],t=MAL['soot'],b=MAL['rim']))])
OFF['shaman']=('Totem','held',[
 ([".b.","bob",".o.",".H.",".o."],dict(b='#e4dccb',o='#6e4a2a')),
 (["cec","ccc",".o.",".o.",".H.",".o."],dict(c='#8a6038',e='#1a1820',o='#6e4a2a')),
 (["f..","cec","ctc",".o.",".o.",".H.",".o."],dict(f='#e4dccb',c='#8a6038',e='#1a1820',t='#3fb0a0',o='#6e4a2a')),
 (["b.b","ccc","gcg","ctc",".o.",".o.",".H.",".o."],dict(b='#e4dccb',c='#9a6a3a',g='#7de0d0',t='#3fb0a0',o='#6e4a2a')),
 (["b.b","ccc","gcg","ctc",".o.",".o.",".H.",".o."],dict(b=MAL['ember2'],c=MAL['soot'],g=MAL['ember'],t=MAL['rim'],o=MAL['soot2']))])
OFF['wizard']=('Orb','held',[
 (["ab","bb","H."],dict(a='#9aa8b4',b='#6a7a88')),
 (["Wab","aab","abb",".H."],dict(W='#eef4ff',a='#a8c4dc',b='#6a8aa8')),
 (["Wab","acb","abb","yHy"],dict(W='#eef4ff',a='#9fd8ff',c='#4a8ae0',b='#3a6ab0',y='#c9a24a')),
 ([".Wa.","Wccb","accb",".bb.","yyHy"],dict(W='#ffffff',a='#9fd8ff',c='#7dbbff',b='#3a6ab0',y='#e8c060')),
 ([".Wa.","Wccb","accb",".bb.","yyHy"],dict(W=MAL['ember2'],a=MAL['ember'],c=MAL['ember'],b=MAL['soot'],y=MAL['rim']))])
OFF['necro']=('Skull','held',[
 (["bb","bB",".H"],dict(b='#d8cfba',B='#a89c84')),
 (["bbb","ebe","BbB",".H."],dict(b='#e4dccb',B='#a89c84',e='#1a1820')),
 (["bbb","vbv","BbB",".H."],dict(b='#e4dccb',B='#a89c84',v='#b48cff')),
 (["bgb","bbb","vbv","BbB","b.b",".H."],dict(b='#f0e8d8',B='#a89c84',v='#c9a4ff',g='#b48cff')),
 (["bgb","bbb","vbv","BbB","b.b",".H."],dict(b=MAL['soot'],B=MAL['soot2'],v=MAL['ember'],g=MAL['ember2']))])
OFF['druid']=('Sprig','held',[
 ([".L.","LoL",".o.",".H."],dict(L='#6f9a3e',o='#6e4a2a')),
 (["L.L","LrL",".o.",".H."],dict(L='#4f8a3a',r='#d03838',o='#6e4a2a')),
 (["fLf","LrL","LoL",".y.",".H."],dict(f='#f0e080',L='#5f9a3e',r='#d03838',o='#6e4a2a',y='#9c8a5a')),
 ([".g.","fgf","LgL","LoL",".y.",".H."],dict(g='#7dffa6',f='#f0e080',L='#6fae3e',o='#6e4a2a',y='#c9a24a')),
 ([".g.","fgf","LgL","LoL",".y.",".H."],dict(g=MAL['ember'],f=MAL['ember2'],L=MAL['soot'],o=MAL['soot2'],y=MAL['rim']))])
# Pendulum: a gem on a short chain swings from the hand (lists of grids = frames of a little swing).
OFF['enchanter']=('Pendulum','held',[
 ([[".H.",".c.",".g."],[".H.",".c.","g.."],[".H.",".c.",".g."],[".H.",".c.","..g"]],dict(c='#8a8d94',g='#8a94a0')),
 ([[".H.",".c.",".c.",".g."],[".H.",".c.","c..","g.."],[".H.",".c.",".c.",".g."],[".H.",".c.","..c","..g"]],dict(c='#a8adb5',g='#c8b0e8')),
 ([[".H.",".c.",".c.","ggg",".g."],[".H.",".c.","c..","gg.","g.."],[".H.",".c.",".c.","ggg",".g."],[".H.",".c.","..c",".gg","..g"]],dict(c='#c9a24a',g='#d4bcf4')),
 ([["..H..","..c..","..c..",".ggg.","gGWGg",".ggg."],["..H..","..c..",".c...","ggg..","GWG..","ggg.."],["..H..","..c..","..c..",".ggg.","gGWGg",".ggg."],["..H..","..c..","...c.","..ggg","..GWG","..ggg"]],dict(c='#e8c060',g='#b48cff',G='#e0c3ff',W='#ffffff')),
 None])
OFFX={}
OFFX['enchanter-mask']=('Mask','held',[
 (["mmm","eme","mmm",".H."],dict(m='#8a6038',e='#1a1820')),
 (["WWW","eWe","WmW",".H."],dict(W='#e8e2d4',e='#1a1820',m='#a89c84')),
 (["WWl","eWe","WWl",".H."],dict(W='#f0ead8',l='#c8b0e8',e='#1a1820')),
 ([".j.","WWl","eWe","WWl",".H."],dict(j='#e0c3ff',W='#ffffff',l='#d4bcf4',e='#3a2850')),
 None])
OFFX['enchanter-crystal']=('Floating crystal','held',[
 ([["a","b",".","H"],["a","b",".","H"],[".",".","a","b","H"],[".",".","a","b","H"]],dict(a='#9a94a8',b='#6a6478')),
 ([[".a.","acb",".b.","...",".H."],[".a.","acb",".b.","...",".H."],["...",".a.","acb",".b.",".H."],["...",".a.","acb",".b.",".H."]],dict(a='#d4bcf4',c='#b48cff',b='#7a5aa8')),
 ([["W..",".a.","acb",".b.","...",".H."],["W..",".a.","acb",".b.","...",".H."],["...","Wa.","acb",".b.","...",".H."],["...","Wa.","acb",".b.","...",".H."]],dict(W='#ffffff',a='#e0c3ff',c='#c9a4ff',b='#8a6ac0')),
 ([[".a.","acb","acb",".b.","...",".H."],[".a.","acb","acb",".b.","...",".H."],["...",".a.","acb","acb",".b.",".H."],["...",".a.","acb","acb",".b.",".H."]],dict(a='#ffffff',c='#e0c3ff',b='#b48cff')),
 None])
OFF['magician']=('Spellbook','held',[
 (["Hcc","ccp","ccp","ccp"],dict(c='#6e4a2a',p='#e4dccb')),
 (["Hccp","ccsp","cccp","cccp"],dict(c='#7a5230',p='#e4dccb',s='#a8adb5')),
 (["Hycp","ccsp","cccp","ycyp"],dict(c='#c0602a',p='#f0ead8',s='#c9a24a',y='#c9a24a')),
 (["Hyccp","ccgcp","cgggp","ccgcp","yccyp"],dict(c='#c0602a',p='#f0ead8',g='#ffb04a',y='#e8c060')),
 (["Hyccp","ccgcp","cgggp","ccgcp","yccyp"],dict(c=MAL['soot'],p=MAL['rim'],g=MAL['ember'],y=MAL['ember2']))])
# Monk (owner, Nov 28): the scroll goes in his off hand (never the punching hand), with the prayer chain and its holy
# symbol hanging from the scroll and swinging as he moves. Frames = a little swing.
def SC(top):
    t=[top[0]+top[1]+"p"+"H"+"p"+top[1],top]
    return t   # owner, Nov 28: just the scroll (the hanging prayer chain and symbol are gone)
OFF['monk']=('Scroll','held',[
 (SC(".cpppc"),dict(c='#6e4a2a',p='#d8cfba',b='#7a5230',x='#a07850')),
 (SC(".crrrc"),dict(c='#6e4a2a',p='#e4dccb',r='#c03030',b='#8a5a30',x='#c9a24a')),
 (SC(".yrrry"),dict(y='#c9a24a',p='#f0ead8',r='#c03030',b='#c9a24a',x='#e8c060')),
 (SC(".yrrry"),dict(y='#e8c060',p='#f6f0e0',r='#d03030',b='#e8c060',x='#fff0b0')),
 None])
OFFR={}
LABELS=['Zone 1: white / green','Zone 1: blue and up','pink (Malrec): Zone 1 shape','later: Zone 2','later: Zone 3+']
ORDER5=[0,1,4,2,3]   # draw order of looks for the labels above (4 = the pink, made from look 2)

def find_hand(im,left=True):
    W,H=im.size;best=None
    for y in range(8,H):
        for x in range(W):
            if im.getpixel((x,y))[:3] in SKIN and ((x<W//2-1) if left else (x>W//2)):
                if best is None or y>best[1] or (y==best[1] and ((x<best[0]) if left else (x>best[0]))):best=(x,y)
    return best
def eyes(im):
    W,H=im.size;xs=[(x,y) for y in range(H) for x in range(W) if im.getpixel((x,y))[:3]==(0x1a,0x18,0x20)]
    return (round(sum(p[0] for p in xs)/len(xs)),xs[0][1]) if xs else (W//2,5)
def outline_into(canvas,layer,keep=()):
    W,H=canvas.size;edge=[]
    for y in range(H):
        for x in range(W):
            if layer.getpixel((x,y))[3]:continue
            if any(0<=x+dx<W and 0<=y+dy<H and layer.getpixel((x+dx,y+dy))[3] for dx,dy in((1,0),(-1,0),(0,1),(0,-1))) and (x,y) not in keep:edge.append((x,y))
    for p in edge:canvas.putpixel(p,K)
MALR=[MAL['soot2'],MAL['soot'],MAL['rim'],MAL['ember'],MAL['ember2']]
def pinkpal(pal):  # a pink wears its boss's colours on its tier's shape: darkest colours soot, brightest ember
    cs=sorted(pal,key=lambda k:sum(rgb(pal[k])[:3]));n=len(cs)
    return {k:MALR[min(4,round(i*4/max(1,n-1)))] for i,k in enumerate(cs)}
FIX={}   # class -> hand spot taken from the standing frame (the Magician's book stays put while his staff arm casts)
def put_off(frame,cls,look,fi=0,table=None,right=False):
    name,mode,looks=(table or OFF)[cls]
    if right:looks=OFFR[cls]
    if looks[look] is None:grid,pal=looks[1][0],pinkpal(looks[1][1])
    else:grid,pal=looks[look]
    if isinstance(grid[0],list):grid=grid[fi%len(grid)]
    W,H=frame.size;P=4   # pad so items can stick out
    c=Image.new('RGBA',(W+2*P,H+2*P),(0,0,0,0));body=Image.new('RGBA',c.size,(0,0,0,0));body.paste(frame,(P,P))
    hy=[r.find('H') for r in grid];gy=[i for i,v in enumerate(hy) if v>=0][0];gx=hy[gy]
    if mode=='back':ex,ey=eyes(frame);ax,ay=ex-2+P,ey+4+P;ox,oy=ax-gx,ay-gy     # over the left shoulder, behind
    else:
        h=FIX.get(cls) or find_hand(frame,not right) or (2,10);ox,oy=h[0]+P-gx,h[1]+P-gy
        if mode=='front':oy-=1
    layer=Image.new('RGBA',c.size,(0,0,0,0))
    for y,r in enumerate(grid):
        for x,ch in enumerate(r):
            if ch not in '.H' and 0<=ox+x<c.width and 0<=oy+y<c.height:layer.putpixel((ox+x,oy+y),rgb(pal[ch]))
    if mode=='back':
        out=Image.new('RGBA',c.size,(0,0,0,0));tmp=out.copy();tmp.alpha_composite(layer);mask=body.copy()
        outline_into(tmp,layer);out.alpha_composite(tmp);out.alpha_composite(body);return out
    out=body.copy();hand=(ox+gx,oy+gy);keep=(hand,) if mode=='held' else ()
    handpx=out.getpixel(hand);outline_into(out,layer,keep);out.alpha_composite(layer)
    if mode=='held' and handpx[3]:out.putpixel(hand,handpx)
    return out

# ---------- Visible slots: legs, feet, hands, neck (on today's Zone 1 blue head and chest)
GROUP={'warrior':'plate','paladin':'plate','shadowknight':'plate','cleric':'chain','rogue':'leather','ranger':'leather','monk':'leather','bard':'leather'}
WRAP=rgb('#8a7f70')[:3];FEET={rgb(c)[:3] for c in ('#4a3b33','#5e4024','#3a161e')}
def dye(cls):
    r=load(D[cls]['rags'][0]);b=load(D[cls]['blue'][0]);ch={}
    for y in range(r.height):
        for x in range(r.width):
            if r.getpixel((x,y))!=b.getpixel((x,y)) and b.getpixel((x,y))[3]:ch[b.getpixel((x,y))]=ch.get(b.getpixel((x,y)),0)+1
    cs=sorted(ch,key=lambda c:-ch[c])[:4];return sorted(cs,key=lambda c:sum(c[:3]))   # dark .. light
def slot_pal(cls):
    g=GROUP.get(cls,'cloth');d=dye(cls)
    if g=='plate':return dict(leg=rgb('#6a6e76'),leg2=rgb('#8a8e96'),boot=rgb('#9aa0a8'),glove=rgb('#b8bec6'),tall=1,neck='torc')
    if g=='chain':return dict(leg=rgb('#7c828e'),leg2=rgb('#9aa0a8'),boot=rgb('#5e4024'),glove=rgb('#9aa0a8'),tall=0,neck='locket')
    if g=='leather':return dict(leg=d[0],leg2=d[1] if len(d)>1 else d[0],boot=rgb('#5e3d22'),glove=rgb('#7a5230'),tall=1,neck='fang')
    return dict(leg=d[0],leg2=d[0],boot=rgb('#3a3038'),glove=d[1] if len(d)>1 else d[0],tall=0,neck='locket')
def put_slots(frame,cls,n):
    """n = how many of legs, feet, hands, neck to add (cumulative)."""
    f=frame.copy();W,H=f.size;S=slot_pal(cls)
    px=lambda x,y:f.getpixel((x,y))[:3]
    if n>=1:  # legs: the leg wraps take the leg colour (one lit pixel per leg on the left column)
        for y in range(H):
            for x in range(W):
                if px(x,y)==WRAP:f.putpixel((x,y),S['leg'] if (x+y)%3 else S['leg2'])
    if n>=2:  # feet: boots (plate and leather go a row taller)
        feet=[(x,y) for y in range(H) for x in range(W) if px(x,y) in FEET and y>=H-4]
        for x,y in feet:
            f.putpixel((x,y),S['boot'])
            if S['tall'] and y-1>=0 and f.getpixel((x,y-1))[:3] not in (K[:3],):f.putpixel((x,y-1),S['boot'])
    if n>=3:  # hands: gloves over the skin below the face
        ex,ey=eyes(frame)
        for y in range(ey+4,H):
            for x in range(W):
                if px(x,y) in SKIN:f.putpixel((x,y),S['glove'])
    if n>=4:  # neck: the collar row under the chin
        ex,ey=eyes(frame);y=ey+1
        while y<H-1 and px(ex,y) in SKIN:y+=1
        if S['neck']=='torc':
            for dx in(-1,0,1):f.putpixel((ex+dx,y),rgb('#c9a24a'))
        elif S['neck']=='fang':
            for dx in(-1,1):f.putpixel((ex+dx,y),rgb('#7a5230'))
            f.putpixel((ex,y),rgb('#7a5230'));f.putpixel((ex,y+1),rgb('#f0ead8'))
        else:
            for dx in(-1,1):f.putpixel((ex+dx,y),rgb('#c9a24a'))
            f.putpixel((ex,y+1),rgb('#e8c060'))
    return f

# ---------- Clips
SC=6;BG=(85,112,74,255);CW_,CH_=34,30;TOP=14
try:FONT=ImageFont.load_default(size=11)
except Exception:FONT=ImageFont.load_default()
def scene(img,label,sub):
    c=Image.new('RGBA',(CW_,CH_),BG);g=ImageDraw.Draw(c);g.rectangle([10,CH_-5,22,CH_-4],fill=(0,0,0,70))
    c.alpha_composite(img,(16-img.width//2,CH_-3-img.height));big=c.resize((CW_*SC,CH_*SC),Image.NEAREST)
    out=Image.new('RGBA',(CW_*SC,CH_*SC+TOP*2),(24,26,30,255));out.paste(big,(0,TOP*2))
    d=ImageDraw.Draw(out);d.text((6,4),label,fill=(240,236,224),font=FONT);d.text((6,16),sub,fill=(170,176,186),font=FONT);return out
def cycle(frames):  # stand, walk, attack
    seq=[(frames['s'],500)]+[(frames[k],150) for k in ('s','w0','s','w1','s','w0','s','w1')]
    if 'p0' in frames:seq+=[(frames['p0'],180),(frames['p1'],320),(frames['s'],350)]
    return seq
def save(name,shots):
    ims=[s.convert('RGB').quantize(colors=255,method=Image.Quantize.MEDIANCUT,dither=Image.Dither.NONE) for s,_ in shots]
    ims[0].save(os.path.join(OUT,name),save_all=True,append_images=ims[1:],duration=[d for _,d in shots],loop=0,disposal=2)
NAMES={'warrior':'Warrior','paladin':'Paladin','shadowknight':'Shadow Knight','cleric':'Cleric','rogue':'Rogue','ranger':'Ranger','bard':'Bard',
 'shaman':'Shaman','monk':'Monk','wizard':'Wizard','necro':'Necromancer','druid':'Druid','enchanter':'Enchanter','magician':'Magician'}
def fr(cls,kind='rags'):return {f[0]:load(f) for f in D[cls][kind]}
made=[]
for k in OFF:OFF[k][2][4]=None
ALL=dict(OFF);ALL.update(OFFX)
for key,(nm,mode,looks) in ALL.items():
    cls=key.split('-')[0];F=fr(cls);shots=[];fi=0
    if cls=='magician':FIX['magician']=find_hand(F['s']);F={k:v for k,v in F.items() if not k.startswith('p')}   # cast pose comes in the build (he lifts the staff, not the book)
    for i,lab in enumerate(['no off-hand']+LABELS):
        for im,d in cycle(F):
            fi+=1
            if i and key in OFFR:im=put_off(im,key,ORDER5[i-1],fi//2,ALL,right=True)
            shots.append((scene(im if i==0 else put_off(im,key,ORDER5[i-1],fi//2,ALL),NAMES[cls]+': '+nm,lab),d))
    save('offhand-%s.gif'%key,shots);made.append(('offhand',key))
# Bard: the lute keeps its drawn shape; each look recolours it (found as the pixels that differ from the no-lute body).
LUTE=[('#b88a5a','#d0a878','#7a5230'),('#b07e4e','#d8b484','#6e4a2a'),('#a8744a','#c9a24a','#6a4428'),('#a06c42','#e8c060','#64402a'),('#8a4a34','#d8783a','#5a2e22')]
def lute_look(im,base,i):
    o=im.copy();W,H=o.size
    cols=sorted({o.getpixel((x,y)) for y in range(H) for x in range(W) if o.getpixel((x,y))[3] and o.getpixel((x,y))!=K and (x>=base.width or y>=base.height or o.getpixel((x,y))!=base.getpixel((x,y)))},key=lambda c:sum(c[:3]))
    lum=lambda c:sum(c[:3]);lo,hi=(lum(cols[0]),lum(cols[-1])) if cols else (0,1)
    for y in range(H):
        for x in range(W):
            p=o.getpixel((x,y))
            if p in cols and (x>=base.width or y>=base.height or p!=base.getpixel((x,y))):
                t=(lum(p)-lo)/max(1,hi-lo);o.putpixel((x,y),rgb(LUTE[i][2] if t<0.34 else LUTE[i][0] if t<0.67 else LUTE[i][1]))
    return o
L={f[0]:load(f) for f in D['bard']['lute']};N=load(D['bard']['nolute'][0]);shots=[]
for i,lab in enumerate(LABELS):
    seq=[(L['s'],600)]+[(L[k],150) for k in ('s','w0','s','w1','s','w0','s','w1')]+[(L['s'],400)]
    for im,d in seq:shots.append((scene(lute_look(im,N,ORDER5[i]),'Bard: Lute',lab),d))
save('offhand-bard.gif',shots);made.append(('offhand','bard'))
SLOTS=['rags (white / green)','blue head + chest (today)','+ legs','+ feet','+ hands','+ neck']
for cls in NAMES:
    R=fr(cls,'rags');B=fr(cls,'blue');shots=[]
    for i,lab in enumerate(SLOTS):
        F=R if i==0 else B
        for k,(im,d) in enumerate(cycle(F)):shots.append((scene(im if i<2 else put_slots(im,cls,i-1),NAMES[cls]+': Zone 1 blue',lab),d))
    save('slots-%s.gif'%cls,shots);made.append(('slots',cls))
# Necklace options (owner, Nov 28: prayer beads, crosses, symbols): what the neck slot can really show at 15 x 18.
def neck(frame,kind):
    f=frame.copy();W,H=f.size;ex,ey=eyes(frame);y=ey+1
    while y<H-1 and f.getpixel((ex,y))[:3] in SKIN:y+=1
    P=lambda x,yy,c:f.putpixel((x,yy),rgb(c))
    if kind=='locket':[P(ex+dx,y,'#c9a24a') for dx in(-1,1)];P(ex,y+1,'#e8c060')
    if kind=='beads':[P(ex+dx,y+(1 if abs(dx)<2 else 0),'#7a5230' if dx%2 else '#a07850') for dx in(-2,-1,0,1,2)];P(ex,y+2,'#7a5230')
    if kind=='symbol':P(ex,y,'#c9a24a');[P(ex+dx,y+2,'#ffd860') for dx in(-1,0,1)];P(ex,y+1,'#ffd860');P(ex,y+3,'#ffd860')
    if kind=='fang':[P(ex+dx,y,'#7a5230') for dx in(-1,0,1)];P(ex,y+1,'#f0ead8')
    if kind=='torc':[P(ex+dx,y,'#c9a24a') for dx in(-1,0,1)]
    return f
NECKS=[('none',None),('locket (a gold drop)','locket'),('prayer beads','beads'),('holy symbol (a small cross)','symbol'),('fang on a cord','fang'),('torc (a bronze band)','torc')]
for cls in ('cleric','monk','wizard'):
    B=fr(cls,'blue');shots=[]
    for lab,k in NECKS:
        for im,d in cycle(B):shots.append((scene(neck(im,k) if k else im,NAMES[cls]+': necklace options',lab),d))
    save('necks-%s.gif'%cls,shots);made.append(('necks',cls))
# Legs cover the feet (owner, Nov 28): gloves and boots are stats only; the legs piece colours the trousers and the feet.
# Draft 2 (owner): conventional colours, small steps (bright colours saved for later gear): plate darker steel, chain grey
# mail, leather brown, cloth dark charcoal; pink = plain black trousers (no ember fleck). Robes keep the thin strip.
LEGPAL={'plate':dict(leg=rgb('#5e626a'),leg2=rgb('#7a7e86'),boot=rgb('#6a6e76')),'chain':dict(leg=rgb('#6e747e'),leg2=rgb('#868c96'),boot=rgb('#4e3a2a')),
 'leather':dict(leg=rgb('#4e3e32'),leg2=rgb('#5e4c3e'),boot=rgb('#2e2420')),'cloth':dict(leg=rgb('#3a3640'),leg2=rgb('#46424c'),boot=rgb('#26222a'))}
PINKLEG=dict(leg=rgb('#1e1c22'),leg2=rgb('#2c2a30'),boot=rgb('#141218'))
# Toned-down Zone 1 blue tops for the two loudest classes (owner: Bard and Shadow Knight were too bright).
CALM={'shadowknight':{'#8a4a6a':'#5a5660','#6e3456':'#46434c','#52243e':'#34323a','#3a182c':'#24222a','#d03a4a':'#8a2a30','#7a82a8':'#6a6e7a','#4a5070':'#464a56'},
      'bard':{'#e07890':'#9a5a66','#c45a74':'#7e4654','#a0445c':'#623442','#ffcc50':'#c9a24a','#c84080':'#8a4a5e','#962c5c':'#683244'}}
def calm(frame,cls):
    m={rgb(a):rgb(b) for a,b in CALM.get(cls,{}).items()}
    if not m:return frame
    f=frame.copy();W,H=f.size
    for y in range(H):
        for x in range(W):
            q=f.getpixel((x,y))
            if q in m:f.putpixel((x,y),m[q])
    return f
def legs(frame,cls,pink=False):
    S=dict(LEGPAL[GROUP.get(cls,'cloth')]);S.update(PINKLEG if pink else {})
    f=frame.copy();W,H=f.size;px=lambda x,y:f.getpixel((x,y))[:3]
    for y in range(H):
        for x in range(W):
            if px(x,y)==WRAP:f.putpixel((x,y),S['leg'] if (x+y)%3 else S['leg2'])
    for x,y in [(x,y) for y in range(H) for x in range(W) if px(x,y) in FEET and y>=H-4]:f.putpixel((x,y),S['boot'])
    return f
LEGS=['rags (white / green)','blue head + chest','+ blue legs (feet included)','+ pink legs (Malrec: black)']
for cls in NAMES:
    R=fr(cls,'rags');B=fr(cls,'blue');shots=[]
    for i,lab in enumerate(LEGS):
        for im,d in cycle(R if i==0 else B):
            if i:im=calm(im,cls)
            shots.append((scene(im if i<2 else legs(im,cls,i==3),NAMES[cls]+': legs',lab),d))
    save('legs-%s.gif'%cls,shots);made.append(('legs',cls))
print(len(made),'clips')
