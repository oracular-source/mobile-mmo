#!/usr/bin/env python3
"""Effect pictures for Godot (godot/screen/fx): hits, the thrown stone, dust, ripples, small animals. No drawing code is
ported: the real game runs in headless Chrome, its own draw functions paint every frame, and this packs them.

  python3 tools/godot_export_fx.py --sheet   -> only the first of these (no class's blades changed)
  python3 tools/godot_export_fx.py           -> godot/assets/fx/fx.png + fx.json (one sheet for everything)
                                             -> godot/assets/<class>/blades.png + blades.json for every class with a hero.json
A new effect = one `rec(...)` line in SHEETS below, then one entry in godot/screen/fx/fx_kinds.gd.

fx.json `sheets`: name -> {fps, frames: [[x, y, w, h, ox, oy]...]}; ox, oy = where its top-left sits from the effect's spot.
Pixel 0,0 of fx.png is white: loose specks are drawn with it, so they share the sheet's one draw call."""
import base64, hashlib, json, os, sys
from PIL import Image
from playwright.sync_api import sync_playwright

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import godot_export_area as area

ROOT = area.ROOT
area.PORT = 8779
OUT = os.path.join(ROOT, 'godot', 'assets', 'fx')

SHEETS = r"""()=>{
const out={},C=64,c=document.createElement('canvas');c.width=c.height=C*2;const g=c.getContext('2d',{willReadFrequently:true});g.imageSmoothingEnabled=false;
const b64=a=>{let s='';for(let i=0;i<a.length;i++)s+=String.fromCharCode(a[i]);return btoa(s)};
// One picture: what fn draws with its spot at C,C, trimmed. null = nothing drawn.
const shot=fn=>{const old=lx;lx=g;g.setTransform(1,0,0,1,0,0);g.globalAlpha=1;g.clearRect(0,0,C*2,C*2);g.setTransform(1,0,0,1,C,C);
  try{fn()}finally{lx=old}g.globalAlpha=1;const d=g.getImageData(0,0,C*2,C*2).data;let x0=1e9,y0=1e9,x1=-1,y1=-1;
  for(let y=0;y<C*2;y++)for(let x=0;x<C*2;x++)if(d[(y*C*2+x)*4+3]){x0=Math.min(x0,x);x1=Math.max(x1,x);y0=Math.min(y0,y);y1=Math.max(y1,y)}
  if(x1<0)return null;const w=x1-x0+1,h=y1-y0+1,o=new Uint8Array(w*h*4);for(let y=0;y<h;y++)o.set(d.subarray(((y+y0)*C*2+x0)*4,((y+y0)*C*2+x0+w)*4),y*w*4);
  return[w,h,x0-C,y0-C,b64(o)]};
// An animation: fn(t) at the middle of each frame.
const rec=(name,life,fps,fn)=>{const n=Math.max(1,Math.ceil(life*fps-1e-6)),F=[];for(let i=0;i<n;i++)F.push(shot(()=>fn((i+0.5)/fps)));out[name]={fps,frames:F}};
const pics=(name,list)=>{out[name]={fps:0,frames:list.map(fn=>shot(fn))}};
const FAR=1000;
// ---- weapon hits (js/anim.js impDraw): kind, size 0-2, facing r/l (the arrow: 8 ways), two random starts where it has one.
for(const wk of Object.keys(IMP_LIFE))for(let T=0;T<3;T++){const life=IMP_LIFE[wk][T],one=(n,ux,uy,sd)=>rec(n,life,60,t=>
    // the body is put far below, so only the mark is caught here, not the dust ring at its feet (feet_ring)
    impDraw({k:'imp',fix:1,wk,m:{x:0,y:FAR},ox:0,oy:-FAR,ux,uy,dir:ux<0?-1:1,tier:T,t,life,sd}));
  if(wk==='bow')for(let i=0;i<8;i++)one('hit_bow_'+T+'_'+i,Math.cos(i*Math.PI/4),Math.sin(i*Math.PI/4),1);
  else if(wk==='fist')for(let v=0;v<2;v++)one('hit_fist_'+T+'_'+v,1,0,0.4+v*1.7);
  else if(wk==='sword'||wk==='dagger'){one('hit_'+wk+'_'+T+'_r',1,0,1);one('hit_'+wk+'_'+T+'_l',-1,0,1)}
  else one('hit_'+wk+'_'+T,1,0,1)}
rec('feet_ring',0.48,60,t=>impDraw({k:'imp',fix:1,wk:'fist',m:{x:0,y:0},ox:0,oy:-FAR,ux:1,uy:0,dir:1,tier:2,t,life:0.48,sd:1}));
// ---- the thrown stone and where it cracks (rockDraw, rockChips)
pics('stone',[()=>rockDraw({t:0,fl:1,x0:0,y0:0,ox:0,oy:0,m:{x:0,y:0}})]);
for(let T=0;T<3;T++)for(const d of[1,-1])rec('chips_'+T+'_'+(d>0?'r':'l'),ROCK_LIFE[T],60,t=>rockChips(0,0,T,t/ROCK_LIFE[T],1.3,d,null,0));
// ---- Defensive Stance: one heap of dust, in its two colour orders (stompDraw)
for(let j=0;j<2;j++)rec('stomp_'+j,0.45,60,t=>stompDraw({t,life:0.45,x:0,y:0,v:'s',ol:false,o:player,S:{s:j?[[0,0,1],[0,0,0]]:[[0,0,0]]}},false));
// ---- water and tunnel (js/world.js drawAreaCritters)
const none={id:'',crit:[],rip:[],smoke:[],dirt:[]},life=(o,l)=>drawAreaCritters(Object.assign({},none,o),l);
rec('ripple',1.6,30,t=>life({rip:[{x:0,y:0,t}]},0));rec('ripple_big',1.6,30,t=>life({rip:[{x:0,y:0,t,big:1}]},0));
pics('drop',[()=>life({rip:[{x:0,y:0,t:-0.0001}]},0)]);
for(const b of[0,1]){const n=b?'clod':'crumbs';rec(n+'_fall',0.45,60,t=>life({dirt:[{x:0,y:0,t:t-0.45,big:b}]},1));rec(n+'_puff',0.5,60,t=>life({dirt:[{x:0,y:0,t,big:b}]},1))}
pics('bubble',[0.2,0.5,0.9].map(k=>()=>life({crit:[{kind:'bubbles',bub:[{x:0,y:0,t:k,life:1}]}]},0)));
rec('fish_splash',0.6,60,t=>drawFishJump({spl:[{x:0,y:0,t}],jt:-1},(x,y,w,h,col)=>{lx.fillStyle=col;lx.fillRect(Math.round(x),Math.round(y),w,h)}));
// Animal pictures get a 6th number: ox when drawn mirrored (critGrid mirrors within the grid's own width).
const grids=(n,L)=>{pics(n,L.map(G=>()=>critGrid(G,0,0,1)));out[n].frames.forEach((f,i)=>{const w=L[i][0].length;f.push(w-2*(w>>1)-f[2]-f[0])})};
const pix=G=>()=>G.forEach((r,j)=>{for(let i=0;i<r.length;i++)if(r[i]!=='.'){lx.fillStyle=CRIT_PAL[r[i]];lx.fillRect(i-(r.length>>1),j-(G.length>>1),1,1)}});
pics('fish',[FISH_UP,FISH_LEVEL,FISH_DOWN].map(pix));
// ---- small animals, facing right, feet on the spot (bottom-middle); frame names are in the matching life/*.gd
grids('frog',[FROG,FROG_JUMP,FROG_CLIMB,FROG_CLIMB2]);
const bird=L=>[L.sit,L.peck,L.up,L.level,L.down,L.glide,L.flare];
grids('bird_0',bird(CROW_LOOK));SONG_LOOKS.forEach((L,i)=>grids('bird_'+(i+1),bird(L)));
grids('rabbit',[RABBIT,RABBIT_NIB,RAB_UP,RAB_KICK,RAB_STRETCH,RAB_LAND,R2_EAR,R2_UPEAR,R2_WASH,R2_WASH2]);
grids('deer',[DEER,DEER_GRAZE,DEER_GATHER,DEER_KICK,DEER_FLY,DEER_LAND,...DEER_WALK,D2_EAR,D2_LOOK,D2_TAIL,D2_MID,D2_TUG,D2_GEAR,...D2_GWALK]);
grids('dog',[DOG_SLEEP,DOG_SLEEP2,DOG_RISE1,DOG_RISE2,DOG_UP,DOG_WAG,DOG_BARK,DOG_BARK2]);
pics('owl',[-1,0,1].flatMap(look=>[1,-1].map(blink=>()=>drawOwl({x:0,y:0,look,blink})))); // looking left, ahead, right; open, shut
// the bell tower's bell mid-swing (js/area.js bellPic): tilts -3 -2 -1 1 2 3, the 14 x 10 px inside of its arch, top-left on the spot
{const tilt=bellTilt,cv2=document.createElement('canvas');cv2.width=cv2.height=80;try{pics('bell',[-3,-2,-1,1,2,3].map(n=>()=>{bellTilt=()=>n;
  lx.drawImage(bellPic({obj:{x:2,y:4},tree:{c:cv2,px:0,py:0}}),2*T+17,4*T-34+23,14,10,0,0,14,10)}))}finally{bellTilt=tilt}}
// where dust rises on each class's stamp: [x, y, 1 = only with a shield] from his feet, per view
const stomp={};for(const k in PLAYER_DIRS){const s=PLAYER_DIRS[k].arm&&PLAYER_DIRS[k].arm.sk&&PLAYER_DIRS[k].arm.sk.stance;if(s&&s.dust)stomp[k]={wait:s.T[0],at:P8_KEYS.map(v=>s.dust[v])}}
return{sheets:out,stomp,weapon:Object.fromEntries(Object.entries(CLASS_WEAPON).map(([k,v])=>[k,v[0]]))}}"""

# What lands on the enemy, alone (js/render.js p8Swing `blade`): drawn again over an enemy standing in front of him (p8Blades).
BLADES = r"""([cls,weapons,offs,clips])=>{
const D=PLAYER_DIRS[cls],A=D.arm,lk={chest:0,head:0,legs:0},realMk=mk,list=[],ix={},f={};
const pic=im=>{const d=im.c.getContext('2d').getImageData(0,0,im.w,im.h).data,a=[];for(let y=0;y<im.h;y++)for(let x=0;x<im.w;x++){const i=(y*im.w+x)*4;if(d[i+3])a.push([x,y,d[i]<<16|d[i+1]<<8|d[i+2]])}return a};
const store=P=>{const a=pic(P.blade);if(!a.length)return -1;let x0=1e9,y0=1e9;a.forEach(q=>{x0=Math.min(x0,q[0]);y0=Math.min(y0,q[1])});
  const r=a.map(q=>[q[0]-x0,q[1]-y0,q[2]]),s=JSON.stringify(r);if(ix[s]===undefined){ix[s]=list.length;list.push(r)}return[ix[s],x0-P.ax,1-P.blade.h+(P.blade.by||0)+y0]};
const moveOf=(c,w,o)=>{let W=c==='main'?(w?A.sw:null):A.mv&&A.mv[c]||!w&&A.ske&&A.ske[c]||A.sk&&A.sk[c];if(W&&W.no&&!o)W=W.no;return W};
for(const c of clips){const got={};for(const w of['',...weapons])for(const o of['',...offs]){const W=moveOf(c,w,o);if(!W||!W.v)continue;if(A.sk&&A.sk[c]&&A.sk[c].self)continue;
    const G={cls,set:'',D:w?A.V:D,A,wid:w,oid:o,ol:o?offLook(cls,o):'',lk};
    got[w+'|'+o]=P8_KEYS.map(v=>W.v[v].b.map((b,i)=>i?store(p8Swing(G,W,v,i,0,0)):-1))} // the wind-up lands on nobody
  const S=(w,o)=>JSON.stringify(got[w+'|'+o]),ws=['',...weapons],t=f[c]={};
  // Most moves depend on one hand only: kept once per item ("w:" / "o:"), not per pair.
  if(ws.every(w=>offs.every(o=>S(w,o)===S(w,''))))ws.forEach(w=>{if(got[w+'|'])t['w:'+w]=got[w+'|']});
  else if(offs.every(o=>ws.every(w=>S(w,o)===S('',o)))){offs.forEach(o=>t['o:'+o]=got['|'+o]);ws.forEach(w=>{if(got[w+'|'])t['w:'+w]=got[w+'|']})}
  else for(const k in got)t[k]=got[k]}
return{list,f}}"""


def shelf(sizes, start):
    """Where each picture goes on a power-of-two-wide sheet, 1 px apart; `start` px of the first row are kept free."""
    W = 128
    while W * W < sum((w + 1) * (h + 1) for w, h in sizes) * 1.1:
        W *= 2
    spot, x, y, row = {}, start, 0, 0
    for i in sorted(range(len(sizes)), key=lambda i: (-sizes[i][1], -sizes[i][0])):
        w, h = sizes[i]
        if x + w > W:
            x, y, row = 0, y + row + 1, 0
        spot[i] = (x, y)
        x += w + 1
        row = max(row, h)
    return W, y + row, spot


def sheets(pg):
    R = pg.evaluate(SHEETS)
    pics, ix, js = [], {}, {}
    for name, s in R['sheets'].items():
        fr = []
        for f in s['frames']:
            if f is None:
                fr.append(0)
                continue
            w, h, ox, oy, d, *mx = f
            k = (w, h, d)
            if k not in ix:
                ix[k] = len(pics)
                pics.append(Image.frombytes('RGBA', (w, h), base64.b64decode(d)))
            fr.append((ix[k], ox, oy, *mx))
        js[name] = {'fps': s['fps'], 'frames': fr}
    W, H, spot = shelf([p.size for p in pics], 2)
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    im.putpixel((0, 0), (255, 255, 255, 255))
    for i, p in enumerate(pics):
        im.paste(p, spot[i])
    for s in js.values():
        s['frames'] = [0 if f == 0 else [*spot[f[0]], *pics[f[0]].size, *f[1:]] for f in s['frames']]
    os.makedirs(OUT, exist_ok=True)
    im.save(os.path.join(OUT, 'fx.png'), optimize=True)
    with open(os.path.join(OUT, 'fx.json'), 'w') as f:
        json.dump({'made_by': 'tools/godot_export_fx.py', 'weapon': R['weapon'], 'stomp': R['stomp'], 'sheets': js}, f, separators=(',', ':'))
    print('fx.png %dx%d, %d animations, %d pictures' % (W, H, len(js), len(pics)))


def blades(pg, cls):
    folder = os.path.join(ROOT, 'godot', 'assets', cls)
    hero = json.load(open(os.path.join(folder, 'hero.json')))
    of = lambda slot: sorted({i['sheet'] for i in hero['items'].values() if i.get('slot') == slot and 'sheet' in i})
    moves = [c for c, v in hero['clips'].items() if v.get('t') and c != 'dead']
    R = pg.evaluate(BLADES, [cls, of('weapon'), of('offhand'), moves])
    sizes = [(max(p[0] for p in a) + 1, max(p[1] for p in a) + 1) for a in R['list']]
    W, H, spot = shelf(sizes, 0)
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    for i, a in enumerate(R['list']):
        for x, y, c in a:
            im.putpixel((spot[i][0] + x, spot[i][1] + y), (c >> 16 & 255, c >> 8 & 255, c & 255, 255))
    im.save(os.path.join(folder, 'blades.png'), optimize=True)
    with open(os.path.join(folder, 'blades.json'), 'w') as f:
        json.dump({'made_by': 'tools/godot_export_fx.py', 'note': 'moves[clip]["w:<weapon sheet>" | "o:<off-hand sheet>" | "<w>|<o>"][dir][beat] = [picture, x, y] from the feet pixel, or -1',
                   'pics': [[*spot[i], *sizes[i]] for i in range(len(sizes))], 'moves': R['f']}, f, separators=(',', ':'))
    print('%s blades.png %dx%d, %d pictures, json %d bytes' % (cls, W, H, len(sizes), os.path.getsize(os.path.join(folder, 'blades.json'))))


def main():
    srv, errors = area.serve(), []
    try:
        with sync_playwright() as p:
            b = p.chromium.launch(executable_path=area.CHROME)
            pg = b.new_page()
            pg.set_default_timeout(300000)
            pg.on('pageerror', lambda e: errors.append(str(e)))
            pg.goto('http://127.0.0.1:%d/index.html?debug' % area.PORT, wait_until='load')
            pg.wait_for_function('window.__game')
            pg.evaluate('startGame()')
            sheets(pg)
            for cls in [] if '--sheet' in sys.argv else sorted(os.listdir(os.path.join(ROOT, 'godot', 'assets'))):
                if os.path.exists(os.path.join(ROOT, 'godot', 'assets', cls, 'hero.json')):
                    blades(pg, cls)
            b.close()
    finally:
        srv.shutdown()
    if errors:
        print('page errors:', errors[:5])
        sys.exit(1)


if __name__ == '__main__':
    main()
