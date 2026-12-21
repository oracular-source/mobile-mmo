#!/usr/bin/env python3
"""A player class in every pose for Godot, with his gear as layers (GODOT2 "gear as layers"; pilot: the Warrior).

No drawing code is ported: the game runs in headless Chrome and its own functions (js/render.js p8Arm, p8Swing, mkRags,
js/anim.js deathImgs) build every picture; this splits each one into layers and packs them.

  python3 tools/godot_export_hero.py            -> godot/assets/warrior/: hero.json, body.png, <item>.png, preview.png
  python3 tools/godot_export_hero.py --proof    also rebuilds his finished pictures through the game's own play path
                                                (p8Img, p8Pose, playerImg, with gear worn) and compares every pixel

Layers:
  body.png     his body, one byte per pixel: a colour number (0 = nothing). hero.json `palette` turns numbers into colours,
               and `parts` lists the numbers a worn chest, head or legs look repaints. So every outfit is this one sheet
               and a 1-row palette: a look that recolours the body is a body variant, without a sheet per mix.
  <item>.png   one sheet per weapon and shield picture, only the pixels that show past the body in that pose.
A finished frame = the body, then the gear parts in the frame's order ("ow" = off hand, then weapon). Some poses thread one
between the other's outline and its face; that gear then has two parts there ("owo").
The body depends on what his hands hold (nothing, weapon, shield, both), so those are four `modes`. Every frame of every
clip, outfit colour and gear picture is put back together in the page and compared with the game's picture before writing.
"""
import argparse, functools, json, os, sys, threading
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = 8774
CLS = 'warrior'
# Pilot: what he can find in the crossroads and the rat tunnel. Gear with no look of its own (rings, gloves, boots...) isn't here.
WEAPONS = ['rsword', 'axe', 'gwblade']
OFFHANDS = ['ishield', 'kite']
WORN = ['tunic', 'ringmail', 'gravemail', 'cap', 'coif', 'mosscap', 'gwhelm', 'legs', 'gdbreeches', 'barrowgreaves']


def serve():
    class Quiet(SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    srv = ThreadingHTTPServer(('127.0.0.1', PORT), functools.partial(Quiet, directory=ROOT))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


SPLIT = r"""([cls,weapons,offs,worn])=>{
const D=PLAYER_DIRS[cls],A=D.arm,DIRS=P8_KEYS,realMk=mk;
// Fast pictures: the same pixels without making canvases (tens of thousands of them).
const fastMk=(rows,pal)=>{const h=rows.length,w=rows[0].length,px=new Uint8ClampedArray(w*h*4);
  for(let j=0;j<h;j++)for(let i=0;i<w;i++){const c=rows[j][i];if(c!=='.'&&pal[c])pxPut(px,w,i,j,rgbaOf(pal[c]))}return{c:null,f:null,w,h,px}};
const K=(x,y)=>(x+200)*1000+y+200;
const toMap=(d,w,h,ox,oy)=>{const m=new Map();for(let y=0;y<h;y++)for(let x=0;x<w;x++){const i=(y*w+x)*4;if(d[i+3]){if(d[i+3]!==255)throw new Error('see-through pixel');m.set(K(x+ox,y+oy),d[i]<<16|d[i+1]<<8|d[i+2])}}return m};
const canv=c=>c.getContext('2d').getImageData(0,0,c.width,c.height).data;
// The feet pixel (round(x), round(y)) is 0,0. render.js drawSprite / drawPose: column w>>1, bottom row at y+1-1+by.
const p8map=im=>toMap(im.px,im.w,im.h,-(im.w>>1),1-im.h+(im.by||0));
// A weapon with no colours (so no pixels), so the side pictures (sit, death) keep the body that holds one.
ITEMS.__none=Object.assign({},ITEMS[weapons[0]]);const realPal=weaponPal;weaponPal=(c,w)=>w==='__none'?{}:realPal(c,w);
const lkOf=(c,h,l)=>({chest:c,head:h,legs:l});
const looks={chest:Object.keys(GEAR_LOOKS[cls].chest),head:Object.keys(GEAR_LOOKS[cls].head),legs:Object.keys(LEG_LOOKS[cls])};
const N=Math.max(looks.chest.length,looks.head.length,looks.legs.length),SETS=[lkOf(0,0,0)];
for(let i=0;i<N;i++)SETS.push(lkOf(looks.chest[i%looks.chest.length],looks.head[i%looks.head.length],looks.legs[i%looks.legs.length]));
const SINGLE=[];for(const p of['chest','head','legs'])for(const k of looks[p])SINGLE.push([p,k,Object.assign(lkOf(0,0,0),{[p]:k})]);
const olOf=o=>o?offLook(cls,o):'';
// ---- one picture. mode: what the hands hold ('' w o wo); w, o: the item drawn, or '' to leave it out of the same pose.
const standPic=(mode,view,step,w,o,lk)=>{const V=(mode.includes('w')?A.V:D)[view],pal=Object.assign({},RAG15_COMMON,PLAYER15[cls].c,dressPal(cls,lk));
  return p8map(p8Arm(dress(V[step],cls,lk),pal,view,A,cls,w,olOf(o),'',{s:0,a:1,b:3}[step]))};
const swingPic=(mode,W,view,beat,leg,w,o,lk)=>{const G={cls,set:'',D:mode.includes('w')?A.V:D,A,wid:w,oid:o,ol:olOf(o),lk};
  const P=p8Swing(G,W,view,beat,leg);return toMap(P.im.px,P.im.w,P.im.h,-P.ax,1-P.im.h+(P.im.by||0))};
const sideCache={};
const side=(mode,w,o,lk)=>{const wid=mode.includes('w')?(w||'__none'):'',k=[wid,olOf(o),lk.chest,lk.head,lk.legs].join('|');
  if(!sideCache[k]){mk=realMk;try{sideCache[k]=mkRags(cls,wid,lk,'n',olOf(o))}finally{mk=fastMk}}return sideCache[k]};
const spr=(im,x,y,dir,sit)=>{const c=dir<0?im.f:im.c,d=canv(c),top=y-im.h+(im.by||0),m=toMap(d,im.w,im.h,x-(im.w>>1),top+(sit?4:0));
  if(sit)for(const k of[...m.keys()])if(k%1000-200>=top+im.h)m.delete(k);return m}; // sitting: the bottom 4 rows are cut off
const lie={},lieAt=im=>{const L=im.h-(im.by||0);return[L-1-Math.round(L*PDEATH.mid)-8,7-(im.w>>1)]}; // from where a bare 15x18 body lies
const sidePic=(what,i,dir,mode,w,o,lk)=>{const im=side(mode,w,o,lk);if(what==='sit')return spr(im,0,1,dir*WALK_FLIP,true);
  if(i<2)return spr(im,-dir,1,dir,i===1);const Z=deathImgs(im),P=i===2?Z.top:Z.ly,d=canv(dir<0?P.f:P.c);
  if(i===2)return toMap(d,P.w,P.h,dir<0?-(P.w-1-P.ax)+1:-P.ax-1,1-P.h);
  // Lying down, the game centres the turned picture, so a longer weapon slides the whole figure a few pixels: kept as a
  // shift per pair of items (lieAt), and the frame itself is stored with his feet always in the same place.
  const[ax,dy]=lieAt(im),dx=ax*dir;if((mode.includes('w')?w:1)&&(mode.includes('o')?o:1)&&(ax||dy))lie[w+'|'+o]=[ax,dy];
  return toMap(d,P.w,P.h,(dir<0?-(P.w-1-P.ax):-P.ax)-dx,PDEATH.dy-P.h-(i===3?1:0)-dy)};
// ---- the clips
const MODES=['','w','o','wo'],clips={},jobs=[];
const add=(clip,mode,idx,fn)=>jobs.push({clip,mode,idx,fn});
for(const m of MODES)DIRS.forEach((v,vi)=>['s','a','b'].forEach((s,i)=>add('stand',m,[vi,i],(w,o,lk)=>standPic(m,v,s,w,o,lk))));
clips.stand={fo:Object.fromEntries(['','w'].map(m=>[m,DIRS.map(v=>{const V=(m?A.V:D)[v];return feetX(V.s)-(V.s[0].length>>1)})]))};
const move=(name,m,W)=>{clips[name]=clips[name]||{};const n=W.v.s.b.length;clips[name].t=W.T||null;if(W.at){clips[name].at=W.at;clips[name].end={t:W.end.T,beats:W.end.b}}
  if(W.turn)clips[name].turn=W.turn;if(W.free)clips[name].free=1;
  DIRS.forEach((v,vi)=>{for(let b=0;b<n;b++)for(let c=0;c<4;c++){const leg=c?c-1:(W.v[v].b[b].l||0);add(name,m,[vi,b,c],(w,o,lk)=>swingPic(m,W,v,b,leg,w,o,lk))}})};
for(const m of MODES){const hw=m.includes('w'),ho=m.includes('o');
  if(hw)move('main',m,A.sw);else{move('p1',m,A.mv.p1);move('p2',m,A.mv.p2);if(!ho)move('p3',m,A.mv.p3)}
  for(const id of Object.keys(A.sk)){let W=!hw&&A.ske&&A.ske[id]||A.sk[id];if(W.no&&!ho)W=W.no;if(!W.T)W=Object.assign({},W,{T:A.sk[id].T});move(id,m,W)}
  for(const id of Object.keys(A.cs))move(id,m,!hw&&A.cse&&A.cse[id]||A.cs[id]);
  [1,-1].forEach((d,di)=>{add('sit',m,[di],(w,o,lk)=>sidePic('sit',0,d,m,w,o,lk));for(let i=0;i<5;i++)add('dead',m,[di,i],(w,o,lk)=>sidePic('dead',i,d,m,w,o,lk))})}
clips.sit={fo:side('','','',SETS[0]).fo||0};clips.dead={t:PDEATH.t,lie};
// ---- split and prove each frame
const pal=[],sigIx={},body=[],bodyIx={},ixOf={},frames=[],frameIx={},report={frames:0,compared:0,bad:[],orders:{}};
const pics={},wItems=weapons,oItems=[...new Map(offs.map(o=>[offLook(cls,o),o])).values()];
[...wItems,...oItems].forEach(i=>{pics[i]=[];ixOf[i]={}});
const store=(list,ix,m)=>{if(!m.size)return -1;let x0=1e9,y0=1e9;for(const k of m.keys()){x0=Math.min(x0,Math.floor(k/1000)-200);y0=Math.min(y0,k%1000-200)}
  const a=[...m].map(([k,c])=>[Math.floor(k/1000)-200-x0,k%1000-200-y0,c]).sort((p,q)=>p[1]-q[1]||p[0]-q[0]),s=JSON.stringify(a);
  if(ix[s]===undefined){ix[s]=list.length;list.push(a)}return[ix[s],x0,y0]};
mk=fastMk;
try{for(const J of jobs){report.frames++;
  const hw=J.mode.includes('w'),ho=J.mode.includes('o'),ws=hw?wItems:[''],os=ho?oItems:[''];
  const B=SETS.map(lk=>J.fn('','',lk)),S=SINGLE.map(q=>J.fn('','',q[2]));
  // body: each pixel's colour number, by its colour in every look
  B.concat(S).forEach(m=>{if(m.size!==B[0].size)throw new Error('a look changes his outline: '+J.clip)});
  const bm=new Map();for(const[k,c]of B[0]){const sig=c+'|'+S.map(m=>m.get(k)).join();if(sigIx[sig]===undefined){sigIx[sig]=pal.length+1;pal.push({base:c,by:SINGLE.map((q,i)=>S[i].get(k)===c?null:[q[0],q[1],S[i].get(k)]).filter(Boolean)})}bm.set(k,sigIx[sig])}
  const diff=ms=>{const o=new Map();ms.forEach((m,i)=>{for(const[k,c]of m)if(B[i].get(k)!==c)o.set(k,c)});return o};
  const Wv={},Ov={},Wd={},Od={},F={};ws.forEach(w=>{Wv[w]=w?SETS.map(lk=>J.fn(w,'',lk)):B;Wd[w]=w?diff(Wv[w]):new Map()});os.forEach(o=>{Ov[o]=o?SETS.map(lk=>J.fn('',o,lk)):B;Od[o]=o?diff(Ov[o]):new Map()});
  ws.forEach(w=>os.forEach(o=>{F[w+'|'+o]=w&&o?SETS.map(lk=>J.fn(w,o,lk)):w?Wv[w]:Ov[o]}));
  // a gear pixel the same colour as the body under it still matters where it covers the other hand's gear
  if(hw&&ho)ws.forEach(w=>os.forEach(o=>{const f=F[w+'|'+o][0];for(const k of[...Od[o].keys()])if(!Wd[w].has(k)&&f.get(k)!==Od[o].get(k)&&f.get(k)===Wv[w][0].get(k))Wd[w].set(k,f.get(k));
    for(const k of[...Wd[w].keys()])if(!Od[o].has(k)&&f.get(k)!==Wd[w].get(k)&&f.get(k)===Ov[o][0].get(k))Od[o].set(k,f.get(k))}));
  // the drawing order that gives back every picture: plain, or one hand's gear in two parts round the other's
  const cut=(X,Y,xw)=>{const out={};for(const x in X){const lo=new Map(),hi=new Map();for(const[k,c]of X[x]){let top=false;for(const y in Y){const q=Y[y].get(k);if(q===undefined||q===c)continue;if(F[xw?x+'|'+y:y+'|'+x][0].get(k)===c)top=true}(top?hi:lo).set(k,c)}out[x]=[lo,hi]}return out};
  const whole=X=>Object.fromEntries(Object.keys(X).map(k=>[k,[X[k]]]));
  const tries=hw&&ho?[['ow',whole(Wd),whole(Od)],['wo',whole(Wd),whole(Od)],['owo',whole(Wd),cut(Od,Wd,false)],['wow',cut(Wd,Od,true),whole(Od)]]:[[hw?'w':ho?'o':'',whole(Wd),whole(Od)]];
  let done=null,bad=0;
  for(const[ord,WP,OP]of tries){bad=0;ws.forEach(w=>os.forEach(o=>F[w+'|'+o].forEach((f,i)=>{const m=new Map(B[i]);let wi=0,oi=0;for(const c of ord)for(const[k,v]of(c==='w'?WP[w][wi++]:OP[o][oi++]))m.set(k,v);
      if(m.size!==f.size)bad++;else for(const[k,v]of f)if(m.get(k)!==v){bad++;break}})));
    if(!bad){done=[ord,WP,OP];break}}
  report.compared+=ws.length*os.length*SETS.length;if(!done){report.bad.push([J.clip,J.mode,J.idx,bad]);done=tries[0]}
  const[ord,WP,OP]=done;report.orders[ord]=(report.orders[ord]||0)+1;
  const g={};if(hw)ws.forEach(w=>g[w]=WP[w].map(m=>store(pics[w],ixOf[w],m)));if(ho)os.forEach(o=>g[o]=OP[o].map(m=>store(pics[o],ixOf[o],m)));
  const fr={b:store(body,bodyIx,bm),o:ord,g},s=JSON.stringify(fr);if(frameIx[s]===undefined){frameIx[s]=frames.length;frames.push(fr)}
  let at=clips[J.clip].f=clips[J.clip].f||{};at=at[J.mode]=at[J.mode]||[];J.idx.slice(0,-1).forEach(i=>{at=at[i]=at[i]||[]});at[J.idx[J.idx.length-1]]=frameIx[s];
}}finally{mk=realMk}
const items={};weapons.forEach(w=>items[w]={slot:'weapon',sheet:w});offs.forEach(o=>items[o]={slot:'offhand',sheet:oItems.find(q=>offLook(cls,q)===offLook(cls,o))});
worn.forEach(i=>{const s=ITEMS[i].slot,l=slotLook({[s]:i},s);if(l)items[i]={slot:s,part:String(l)}});
delete ITEMS.__none;weaponPal=realPal;
return{pal,body,pics,frames,clips,items,report,dirs:DIRS,walk:6}}"""

# The game's own play path: gear worn, his pose set as animPlayer sets it, the clock put on each beat, and the picture it draws.
PROOF = r"""([outfits,clips])=>{const out=[],px=(im,ax)=>{const d=im.c.getContext('2d').getImageData(0,0,im.w,im.h).data,o=[];for(let y=0;y<im.h;y++)for(let x=0;x<im.w;x++){const i=(y*im.w+x)*4;if(d[i+3])o.push([x-ax,y+1-im.h+(im.by||0),d[i]<<16|d[i+1]<<8|d[i+2]])}return o};
const keep=time,E=Object.assign({},inv.equip);player.target=null;player.cast=null;
// sitting and falling: the game's own draw calls on an empty canvas, feet at 40,40
const shot=fn=>{const c=document.createElement('canvas');c.width=c.height=80;const g=c.getContext('2d'),old=lx,sh=shadow;lx=g;shadow=()=>{};try{fn()}finally{lx=old;shadow=sh}
  return px({c,w:80,h:80,by:39},40).map(p=>p)};
for(const eq of outfits){for(const s of['weapon','offhand','chest','head','legs'])inv.equip[s]=eq[s]||null;const mode=(eq.weapon?'w':'')+(eq.offhand?'o':'');
  P8_KEYS.forEach((v,vi)=>{const im=p8Img(v);[im,im.steps[0],im.steps[1]].forEach((q,i)=>out.push({eq,clip:'stand',idx:[vi,i],px:px(q,q.w>>1)}));
    for(const c in clips){if(!clips[c].t||c==='dead'||!clips[c].f[mode])continue;const punch=/^p\d$/.test(c),k=c==='main'?'main':punch?c:'skill';
      let t=0;clips[c].t.forEach((d,b)=>{[0,1,2,3].forEach(leg=>{time=1000+t+d/2;player.walk=leg===2?0.25:leg===3?0.6:0;player.pose={k,t0:1000,T:null,ab:c==='main'||punch?'strike':c,v};player.p8v=v;
        const P=p8Pose(null,leg>0),turn=clips[c].turn?(vi+clips[c].turn[b])&7:vi;out.push({eq,clip:c,idx:[turn,b,leg],px:P&&px(P.im,P.ax)})});t+=d})}
    const B=clips.bandage,a=BASE_AB.bandage;player.pose=null;player.walk=0;B.at.forEach((s,b)=>{time=2000;player.p8v=v;player.cast={a,time:(s+0.001)*a.cast,t:null};const P=p8Pose(null,false);out.push({eq,clip:'bandage',idx:[vi,b,0],px:P&&px(P.im,P.ax)})});player.cast=null});
  [1,-1].forEach((d,di)=>{const o={x:40,y:40,dir:d};out.push({eq,clip:'sit',idx:[di],px:shot(()=>drawSprite(playerImg(),40,41,d*WALK_FLIP,0,true))});
    let t=0;clips.dead.t.concat(1).forEach((s,b)=>{time=3000+t+s/2;o.deadT=3000;o._dust=3000;out.push({eq,clip:'dead',idx:[di,b],px:shot(()=>deathDraw(o,playerImg()))});t+=s})})}
Object.assign(inv.equip,E);time=keep;player.pose=null;return out}"""


def rgb(c):
    return (c >> 16 & 255, c >> 8 & 255, c & 255)


def pack(pics, value):
    """Shelf-packs pictures into a power-of-two sheet, 1 px apart. value: colour -> pixel. Returns the sheet and [x, y, w, h] each."""
    size = [(max(p[0] for p in a) + 1, max(p[1] for p in a) + 1) for a in pics]
    W = 64
    while W * W < sum((w + 1) * (h + 1) for w, h in size):
        W *= 2
    order = sorted(range(len(pics)), key=lambda i: (-size[i][1], -size[i][0]))
    spot, x, y, row = {}, 0, 0, 0
    for i in order:
        w, h = size[i]
        if x + w > W:
            x, y, row = 0, y + row + 1, 0
        spot[i] = [x, y, w, h]
        x += w + 1
        row = max(row, h)
    H = 1
    while H < y + row:
        H *= 2
    one = isinstance(value(0), int)
    im = Image.new('L' if one else 'RGBA', (W, H), 0 if one else (0, 0, 0, 0))
    for i, a in enumerate(pics):
        sx, sy = spot[i][:2]
        for px, py, c in a:
            im.putpixel((sx + px, sy + py), value(c))
    return im, [spot[i] for i in range(len(pics))]


class Hero:
    """The exported files put back together, as Godot does it (used by --proof and the preview)."""
    def __init__(self, folder):
        self.js = json.load(open(os.path.join(folder, 'hero.json')))
        self.sheets = {n: Image.open(os.path.join(folder, n + '.png')).copy() for n in ['body'] + list(self.js['sheets'])}
        self.px = {n: im.load() for n, im in self.sheets.items()}

    def pixels(self, eq, clip, idx):
        J = self.js
        it = {s: J['items'].get(eq.get(s) or '') for s in ('weapon', 'offhand', 'chest', 'head', 'legs')}
        at = J['clips'][clip]['f'][('w' if it['weapon'] else '') + ('o' if it['offhand'] else '')]
        for i in idx:
            at = at[i]
        f = J['frames'][at]
        lie = J['clips']['dead']['lie'].get('|'.join((it[s] or {}).get('sheet', '') for s in ('weapon', 'offhand'))) if clip == 'dead' and idx[1] > 2 else None
        sx, sy = (lie[0] * (-1 if idx[0] else 1), lie[1]) if lie else (0, 0)
        pal = [None] + [int(c, 16) for c in J['palette']]
        for s in ('chest', 'head', 'legs'):
            if it[s]:
                for n, c in J['parts'][s][it[s]['part']].items():
                    pal[int(n)] = int(c, 16)
        out = {}

        def put(name, rects, r, look):
            x, y, w, h = rects[r[0]]
            p = self.px[name]
            for j in range(h):
                for i in range(w):
                    v = look(p[x + i, y + j])
                    if v is not None:
                        out[(r[1] + i + sx, r[2] + j + sy)] = v
        put('body', J['body'], f[0], lambda v: pal[v] if v else None)
        n = {'w': 0, 'o': 0}
        for c in f[1]:
            sheet = it['weapon' if c == 'w' else 'offhand']['sheet']
            r = J['sheets'][sheet]['frames'][str(at)][n[c]]
            n[c] += 1
            if r != -1:
                put(sheet, J['sheets'][sheet]['pics'], r, lambda v: (v[0] << 16 | v[1] << 8 | v[2]) if v[3] else None)
        return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--proof', action='store_true')
    a = ap.parse_args()
    from playwright.sync_api import sync_playwright
    out = os.path.join(ROOT, 'godot', 'assets', CLS)
    os.makedirs(out, exist_ok=True)
    chrome = '/usr/bin/google-chrome' if os.path.exists('/usr/bin/google-chrome') else None
    srv, errors = serve(), []
    try:
        with sync_playwright() as p:
            b = p.chromium.launch(executable_path=chrome) if chrome else p.chromium.launch()
            pg = b.new_page()
            pg.set_default_timeout(600000)
            pg.on('pageerror', lambda e: errors.append(str(e)))
            pg.add_init_script("try{localStorage.setItem('ashfen-class',JSON.stringify('%s'))}catch(e){}" % CLS)
            pg.goto('http://127.0.0.1:%d/index.html?debug' % PORT, wait_until='load')
            pg.wait_for_function('window.__game')
            pg.evaluate('startGame()')
            R = pg.evaluate(SPLIT, [CLS, WEAPONS, OFFHANDS, WORN])
            rep = R['report']
            print('split: %d frames, %d distinct, %d pictures compared, %d frames wrong; orders %s; %d colours' % (
                rep['frames'], len(R['frames']), rep['compared'], len(rep['bad']), rep['orders'], len(R['pal'])))
            if rep['bad']:
                print('WRONG:', rep['bad'][:20])
            write(R, out)
            ok = not rep['bad']
            if a.proof:
                # nothing worn, each item alone, and mixes: the real play path against the files just written
                full = {'chest': 'gravemail', 'head': 'gwhelm', 'legs': 'barrowgreaves'}
                outfits = [{}] + [{'weapon': i} for i in WEAPONS] + [{'offhand': i} for i in OFFHANDS] + [
                    {'weapon': 'rsword', 'offhand': 'ishield'}, dict(full), dict(full, weapon='gwblade', offhand='kite'),
                    {'weapon': 'axe', 'offhand': 'kite', 'chest': 'gravemail'}, {'weapon': 'gwblade', 'head': 'gwhelm', 'chest': 'tunic'},
                    {'offhand': 'ishield', 'legs': 'barrowgreaves', 'head': 'cap'}]
                ok = proof(pg, Hero(out), outfits) and ok
            b.close()
    finally:
        srv.shutdown()
    if errors:
        print('page errors:', errors[:5])
    preview(Hero(out), out)
    sys.exit(0 if ok else 1)


def proof(pg, H, outfits):
    n = bad = 0
    for eq in outfits:
        for r in pg.evaluate(PROOF, [[eq], H.js['clips']]):
            n += 1
            want = {(x, y): c for x, y, c in r['px']} if r['px'] else None
            if want != H.pixels(eq, r['clip'], r['idx']):
                bad += 1
                if bad <= 10:
                    print('  differs:', eq, r['clip'], r['idx'], 'no picture' if want is None else '')
    print('proof: %d finished pictures from the game\'s own play path, %d outfits: %d differ' % (n, len(outfits), bad))
    return bad == 0


def write(R, out):
    parts = {'chest': {}, 'head': {}, 'legs': {}}
    for i, q in enumerate(R['pal']):
        for slot, look, c in q['by']:
            parts[slot].setdefault(look, {})[str(i + 1)] = '%06x' % c
    im, rects = pack(R['body'], lambda v: v)
    im.save(os.path.join(out, 'body.png'), optimize=True)
    sheets, sizes = {}, {'body': im.size}
    for name, pics in R['pics'].items():
        s, r = pack(pics, lambda c: rgb(c) + (255,))
        s.save(os.path.join(out, name + '.png'), optimize=True)
        sizes[name] = s.size
        sheets[name] = {'pics': r, 'frames': {str(i): f['g'][name] for i, f in enumerate(R['frames']) if name in f['g']}}
    js = {
        'made_by': 'tools/godot_export_hero.py',
        'note': 'clips[c].f[mode][...] = a frame number. stand: [dir][0 stand, 1 left step, 2 right step]; moves: [dir][beat][0 standing '
                'still, 1-3 walking (leg 0 stand, 1 left, 2 right)]; sit: [0 right, 1 left]; dead: [0 right, 1 left][beat]. '
                'dead.lie[weapon sheet|off-hand sheet] = [x, y] the whole figure slides on the lying beats (3, 4), x mirrored facing left. '
                'frames[n] = [[body picture, x, y], order]; x, y = its top-left from the feet pixel. Gear: sheets[name].frames[n] = its '
                'parts there ([picture, x, y] or -1), in the order the letters come (w weapon, o off hand).',
        'dirs': R['dirs'], 'walk_fps': R['walk'], 'height': 18,
        'palette': ['%06x' % q['base'] for q in R['pal']], 'parts': parts, 'items': R['items'],
        'clips': R['clips'], 'frames': [[f['b'], f['o']] for f in R['frames']], 'body': rects, 'sheets': sheets,
    }
    with open(os.path.join(out, 'hero.json'), 'w') as f:
        json.dump(js, f, separators=(',', ':'))
    for n, s in sizes.items():
        print('  %-8s %dx%d, %d pictures, %d bytes' % (n, *s, len(R['body'] if n == 'body' else R['pics'][n]), os.path.getsize(os.path.join(out, n + '.png'))))
    print('  hero.json', os.path.getsize(os.path.join(out, 'hero.json')), 'bytes')


def preview(H, out):
    """Contact sheet: clips down, frames across, for three outfits; 3x on a ground colour."""
    full = {'weapon': 'gwblade', 'offhand': 'kite', 'chest': 'gravemail', 'head': 'gwhelm', 'legs': 'barrowgreaves'}
    C, Z, G = 40, 3, (58, 64, 44)
    rows = []
    for eq in [{}, {'weapon': 'rsword', 'offhand': 'ishield'}, full]:
        rows.append([(eq, 'stand', [d, 0]) for d in range(8)] + [(eq, 'sit', [d]) for d in (0, 1)] + [(eq, 'dead', [d, b]) for d in (0, 1) for b in range(5)])
        for c in (['main'] if eq else ['p1', 'p2']) + ['bash', 'ham', 'cleave', 'throw']:
            n = len(H.js['clips'][c]['t'])
            rows.append([(eq, c, [d, b, 0]) for d in ((0, 1, 2, 4, 6, 7) if n < 4 else (0, 2, 4, 6, 7)) for b in range(n)])
        rows.append([(eq, 'bandage', [d, b, 0]) for d in (1, 5) for b in range(10)])
    im = Image.new('RGB', (C * 20, C * len(rows)), G)
    for r, row in enumerate(rows):
        for c, (eq, clip, idx) in enumerate(row[:20]):
            for (x, y), v in H.pixels(eq, clip, idx).items():
                X, Y = c * C + C // 2 + x, r * C + 28 + y
                if 0 <= X < im.width and 0 <= Y < im.height:
                    im.putpixel((X, Y), rgb(v))
    im.resize((im.width * Z, im.height * Z), Image.NEAREST).save(os.path.join(out, 'preview.png'))


if __name__ == '__main__':
    main()
