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
 (["qpqpq","pqpqp","qpqpq","pqpqp","qpHpq",".pqp.","..q.."],dict(p='#4a3a34',q='#382b27')),
 (["sqpqs","pqpqp","qpqpq","pqpqp","spHps",".pqp.","..q.."],dict(p='#4a3a34',q='#382b27',s='#8a8d94')),
 (["rrrrr","rfcfr","rfcfr","rcccr","rfHfr",".rcr.","..r.."],dict(r='#5a5860',f='#2a2830',c='#a02030')),
 (["r.....r","rrrrrrr","rcccccr","rccbccr","rcccccr","rccHccr",".rcccr.","..rcr..","...r..."],dict(r='#8a8890',c='#a02030',b='#e4dccb')),
 (["r.....r","rrrrrrr","rcccccr","rccbccr","rcccccr","rccHccr",".rcccr.","..rcr..","...r..."],dict(r=MAL['rim'],c=MAL['soot'],b=MAL['ember']))])
OFF['cleric']=('Buckler with a sun','front',[
 (["qpq","pHp","qpq"],WOOD),
 ([".rrr.","rsssr","rsbsr","rsHsr",".rrr."],dict(r='#7c828e',s='#a8adb5',b='#6a6e76')),
 ([".rrr.","rsusr","ruuur","rsHsr",".rrr."],dict(r='#7c828e',s='#b8bec6',u='#c9a24a')),
 (["..rrr..",".rwuwr.","rwwuwwr","ruuguur","rwwuwwr",".rwHwr.","..rrr.."],dict(r='#e8c060',w='#f0ead8',u='#ffd860',g='#fff6c8')),
 (["..rrr..",".rwuwr.","rwwuwwr","ruuguur","rwwuwwr",".rwHwr.","..rrr.."],dict(r=MAL['rim'],w=MAL['soot'],u=MAL['ember'],g=MAL['ember2']))])
OFF['rogue']=('Parrying blade','held',[
 (["H","l","l"],dict(l='#8a8580')),
 ([".H.","ggg",".l.",".l.",".l."],dict(g='#6a6e76',l='#a8adb5')),
 ([".H.","ggg",".l.",".l.",".l.",".l."],dict(g='#c9a24a',l='#d8dce2')),
 ([".p.",".H.","ggg",".ll",".ll",".l.",".l."],dict(p='#9aff7d',g='#e8c060',l='#eef0f4')),
 ([".p.",".H.","ggg",".ll",".ll",".l.",".l."],dict(p=MAL['ember2'],g=MAL['rim'],l=MAL['ember']))])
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
OFF['enchanter']=('Hand mirror','held',[
 (["fff","fgf","fgf","fff",".h.",".H."],dict(f='#6a6e76',g='#8a94a0',h='#5e3d22')),
 (["fff","fWf","fgf","fff",".h.",".H."],dict(f='#a8adb5',W='#f0f6ff',g='#c8d4e0',h='#5e3d22')),
 ([".f.","fWf","fgf","fgf",".f.",".h.",".H."],dict(f='#c9a24a',W='#f6f0ff',g='#c8b0e8',h='#7a5230')),
 (["..j..",".fff.","fWggf","fgggf","fgggf",".fff.","..h..","..H.."],dict(j='#e0c3ff',f='#e8c060',W='#ffffff',g='#d4bcf4',h='#8a5a30')),
 (["..j..",".fff.","fWggf","fgggf","fgggf",".fff.","..h..","..H.."],dict(j=MAL['ember2'],f=MAL['rim'],W=MAL['ember2'],g=MAL['ember'],h=MAL['soot2']))])
OFF['magician']=('Spellbook','held',[
 (["Hcc","ccp","ccp","ccp"],dict(c='#6e4a2a',p='#e4dccb')),
 (["Hccp","ccsp","cccp","cccp"],dict(c='#7a5230',p='#e4dccb',s='#a8adb5')),
 (["Hycp","ccsp","cccp","ycyp"],dict(c='#c0602a',p='#f0ead8',s='#c9a24a',y='#c9a24a')),
 (["Hyccp","ccgcp","cgggp","ccgcp","yccyp"],dict(c='#c0602a',p='#f0ead8',g='#ffb04a',y='#e8c060')),
 (["Hyccp","ccgcp","cgggp","ccgcp","yccyp"],dict(c=MAL['soot'],p=MAL['rim'],g=MAL['ember'],y=MAL['ember2']))])
LABELS=['look 1','look 2','look 3','look 4','pink (Malrec)']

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
def put_off(frame,cls,look):
    name,mode,looks=OFF[cls];grid,pal=looks[look];W,H=frame.size;P=4   # pad so items can stick out
    c=Image.new('RGBA',(W+2*P,H+2*P),(0,0,0,0));body=Image.new('RGBA',c.size,(0,0,0,0));body.paste(frame,(P,P))
    hy=[r.find('H') for r in grid];gy=[i for i,v in enumerate(hy) if v>=0][0];gx=hy[gy]
    if mode=='back':ex,ey=eyes(frame);ax,ay=ex-2+P,ey+4+P;ox,oy=ax-gx,ay-gy     # over the left shoulder, behind
    else:
        h=find_hand(frame) or (2,10);ox,oy=h[0]+P-gx,h[1]+P-gy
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
for cls in OFF:
    F=fr(cls);shots=[]
    for i,lab in enumerate(['no off-hand']+LABELS):
        for im,d in cycle(F):shots.append((scene(im if i==0 else put_off(im,cls,i-1),NAMES[cls]+': '+OFF[cls][0],lab),d))
    save('offhand-%s.gif'%cls,shots);made.append(('offhand',cls))
# Bard: the lute keeps its drawn shape; each look recolours it (found as the pixels that differ from the no-lute body).
LUTE=[('#c8a070','#a07850','#7a5230'),('#8a5230','#6a3a20','#4a2614'),('#9a5a30','#c9a24a','#5a3018'),('#a05a2a','#e8c060','#ff7dc8'),(MAL['soot'],MAL['ember'],MAL['soot2'])]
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
    for im,d in seq:shots.append((scene(lute_look(im,N,i),'Bard: Lute',lab),d))
save('offhand-bard.gif',shots);made.append(('offhand','bard'))
SLOTS=['rags (white / green)','blue head + chest (today)','+ legs','+ feet','+ hands','+ neck']
for cls in NAMES:
    R=fr(cls,'rags');B=fr(cls,'blue');shots=[]
    for i,lab in enumerate(SLOTS):
        F=R if i==0 else B
        for k,(im,d) in enumerate(cycle(F)):shots.append((scene(im if i<2 else put_slots(im,cls,i-1),NAMES[cls]+': Zone 1 blue',lab),d))
    save('slots-%s.gif'%cls,shots);made.append(('slots',cls))
print(len(made),'clips')
