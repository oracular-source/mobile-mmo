#!/usr/bin/env python3
"""What rooms show, for Godot (godot/screen/fx/bosses/rooms_look.gd): chests, gates, the stairs out, rising water, moving water,
the Prior's fires. No drawing code is ported: the real game runs in headless Chrome and its own functions draw every picture.

  python3 tools/godot_export_rooms.py            everything
  python3 tools/godot_export_rooms.py shared     only assets/rooms/
  python3 tools/godot_export_rooms.py dungeon1   only that floor (dungeon1, dungeon1_f2)
Writes
  godot/assets/rooms/rooms.png + rooms.json   chests, gates, the stairs; `past`: a neighbour's chests seen past a joined border
  godot/assets/<floor>/rooms.json             where the water box and the loops sit; loops are runs of pixels (int16 x, y, length, colour)
  godot/assets/<floor>/flood.png              the room under water, and under it (where that differs from ground.png) drained
  godot/assets/<floor>/beams.png              daylight through the vault, for a premultiplied blend
  godot/assets/<floor>/fires.png              the light of each fire that can go out, 1 px per 2 game px: 5 pictures under each other
                                              (r = darkness lifted without them; darkness lifted by fires 0-2, 3-5; light added by 0-2, 3-5)
Positions are map px (add meta.json's origin for ground px)."""
import base64, io, json, os, sys, time
from PIL import Image
from playwright.sync_api import sync_playwright

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import godot_export_area as area
from godot_export_fx import shelf

ROOT = area.ROOT
area.PORT = 8783
ASSETS = os.path.join(ROOT, 'godot', 'assets')
FLOORS = ['dungeon1', 'dungeon1_f2']
JOINED = ['crossroads', 'graveyard', 'wolfwood', 'chapel']

SHARED = r"""()=>{
const C=64,c=document.createElement('canvas');c.width=c.height=C*2;const g=c.getContext('2d',{willReadFrequently:true}),out={};
// One picture: what fn draws with its spot at C,C, trimmed: [w, h, left, top, pixels].
const shot=fn=>{const old=lx;lx=g;g.setTransform(1,0,0,1,0,0);g.globalAlpha=1;g.clearRect(0,0,C*2,C*2);g.setTransform(1,0,0,1,C,C);
  try{fn((X,Y,w,h,col)=>{g.fillStyle=col;g.fillRect(X,Y,w,h)})}finally{lx=old}g.globalAlpha=1;const d=g.getImageData(0,0,C*2,C*2).data;let x0=1e9,y0=1e9,x1=-1,y1=-1;
  for(let y=0;y<C*2;y++)for(let x=0;x<C*2;x++)if(d[(y*C*2+x)*4+3]){x0=Math.min(x0,x);x1=Math.max(x1,x);y0=Math.min(y0,y);y1=Math.max(y1,y)}
  if(x1<0)return null;const w=x1-x0+1,h=y1-y0+1;let s='';for(let y=0;y<h;y++)for(let k=0;k<w*4;k++)s+=String.fromCharCode(d[((y+y0)*C*2+x0)*4+k]);return[w,h,x0-C,y0-C,btoa(s)]};
const one=(n,fn)=>{out[n]=[shot(fn)]},t0=time;time=100;
// Chests (render.js drawChest): the spot is the chest's own.
const chest=o=>()=>drawChest(Object.assign({x:0,y:0,tx:0,ty:0,at:0},o));
one('chest_shut',chest({tx:1}));one('chest_shut2',chest({}));one('chest_full',chest({open:true,at:100}));one('chest_open',chest({open:true}));
one('box_shut',chest({small:true}));one('box_open',chest({small:true,open:true}));
// Gates (render.js renderFrame, d1GateImg): from the top left of the doorway's first tile; the stone slot they slide out of.
for(const k of['prior','foundry'])one('gate_'+k,()=>g.drawImage(d1GateImg(k),0,0));
one('slot',f=>{f(-3,-3,38,4,'#2a2f39');f(-3,-3,38,1,'#626775');f(-3,1,38,1,'#14161d')});
// A gate barred from one side (render.js renderFrame, BA.bars), from its tile's top left.
const bar=open=>f=>{f(-1,-6,3,22,'#0b0a0f');f(14,-6,3,22,'#0b0a0f');f(0,-5,1,20,'#84848e');f(15,-5,1,20,'#5a5a64');
  if(!open){f(1,-3,14,18,'#0b0a0f');f(2,-2,12,16,'#4a3222');[4,7,10].forEach(i=>f(2+i,-2,1,16,'#2a1a12'));f(1,4,14,3,'#0b0a0f');f(1,5,14,1,'#7a5a42');f(3,4,2,3,'#2b2738');f(11,4,2,3,'#2b2738')}
  else{f(1,-3,3,18,'#0b0a0f');f(2,-2,1,16,'#4a3222');f(12,-3,3,18,'#0b0a0f');f(13,-2,1,16,'#4a3222');f(-4,13,8,2,'#0b0a0f');f(-3,13,6,1,'#7a5a42')}};
one('bar_shut',bar(false));one('bar_open',bar(true));
// The stairs out (render.js drawOutStairs), from the top left of their left tile, 30 a second until they stand still.
const S={tx:0,ty:0,t0:0};for(let i=0;i<STEP_N;i++)S['p'+i]=1;
out.stairs=[];for(let i=0;i<=Math.ceil((STAIRS.form+0.25)*30);i++){time=(i+0.5)/30;out.stairs.push(shot(()=>drawOutStairs(S)))}
time=t0;return{pics:out,steps:Array.from({length:STEP_N},(_,i)=>0.9+i*(STAIRS.form-1.4)/STEP_N),form:STAIRS.form}}"""

FLOOR = r"""id=>{
const A=AREAS[id],out={loops:{}},pxOf=c=>new Uint32Array(c.getContext('2d',{willReadFrequently:true}).getImageData(0,0,c.width,c.height).data.buffer);
const crop=(c,b)=>{const o=document.createElement('canvas');o.width=b[2];o.height=b[3];o.getContext('2d').drawImage(c,-b[0],-b[1]);return o.toDataURL('image/png').split(',')[1]};
const b64=u=>{const b=new Uint8Array(u.buffer);let s='';for(const v of b)s+=String.fromCharCode(v);return btoa(s)};
const hex=v=>'#'+[v&255,v>>8&255,v>>16&255].map(q=>q.toString(16).padStart(2,'0')).join('');
// A loop of pictures as runs of one colour.
const loop=(name,x,y,step,canvases)=>{const pal=[],fr=canvases.map(c=>{const p=pxOf(c),w=c.width,r=[];for(let j=0;j<c.height;j++)for(let i=0;i<w;i++){const v=p[j*w+i];if(!v)continue;let n=1;while(i+n<w&&p[j*w+i+n]===v)n++;
    let k=pal.indexOf(hex(v));if(k<0){k=pal.length;pal.push(hex(v))}r.push(i,j,n,k);i+=n-1}return b64(Int16Array.from(r))});out.loops[name]={at:[x,y],step,pal,frames:fr}};
// The room's floor as it looks once the water has risen (world.js floodFx: the game's own paint of the end state).
const R=A.finale||A.locks[0].room,L=(A.locks||[])[0],box=[(R.x0-1)*T,(R.y0-1)*T,(R.x1-R.x0+3)*T,(R.y1-R.y0+3)*T];out.box=box;
const rise=[];for(let y=R.y0;y<=R.y1;y++)for(let x=R.x0;x<=R.x1;x++)if(A.map[y][x]===0&&!A.slow[y*A.w+x]&&AREA_TILES[A.rows[y][x]].walk)rise.push({x,y,at:0});
const f=floodFx(A,rise,()=>'z','rise',()=>0);floodPaint(f,true);out.flooded=crop(f.F,box);
if(L){const pool=[];for(let y=0;y<A.h;y++)for(let x=0;x<A.w;x++)if(A.slow[y*A.w+x])pool.push({x,y});
  const d=floodFx(A,pool,q=>A.rows0[q.y][q.x]==='z'?'Z':A.rows0[q.y][q.x],'drain',()=>0);floodPaint(d,true);out.drained=crop(d.F,box);
  if(d.B.lap3)loop('puddle',d.B.lap3.x,d.B.lap3.y,LAP.step,d.B.lap3.dry)}
A.flx=[];
if(A.lap&&A.lap.dry.length){loop('pool',A.lap.x,A.lap.y,LAP.step,A.lap.dry);if(L)loop('full',A.lap.x,A.lap.y,LAP.step,A.lap.wet)} // the pool alone; the whole room under water
// The casting pit's coals and the bell mould's embers (area.js d1Embers).
if(A._pit){const c=document.createElement('canvas');c.width=c.height=1;const old=lx;lx=c.getContext('2d');const x=camX,y=camY;camX=A._pit.x;camY=A._pit.y;try{d1PitGlow(A)}finally{lx=old;camX=x;camY=y}loop('pit',A._pit.x,A._pit.y,1/3,D1FIRE)}
A.objs.forEach((o,i)=>{const t=d1Prop(A,o);if(!t||!t.ember)return;loop('embers'+i,o.x*T,o.y*T,1/3.5,[0,1,2,1,3,2].map(k=>{const c=document.createElement('canvas');c.width=o.w*T+32;c.height=o.h*T+32;const g=c.getContext('2d');
  t.ember[k].forEach(e=>{if(e[0]<0||e[1]<0)throw 'an ember left of its prop';g.fillStyle=e[2];g.fillRect(e[0],e[1],1,1)});return c}))});
// Daylight through the cracked vault (js/world.js drawGlows, A.shafts2): its two pictures, and where each lands.
if(A.shafts2){out.beams={at:A.shafts2.map(s=>[s.x,s.y,s.v,s.ph]),size:[L2B.w,L2B.h],land:[L2B.ax,L2B.H],slant:L2B.sl};
  out.beam=[0,1].map(v=>{const d=light2Beam(v).getContext('2d').getImageData(0,0,L2B.w,L2B.h).data;let s='';for(const q of d)s+=String.fromCharCode(q);return btoa(s)})}
// The Prior's fires (js/priorlights.js): which light and which flame goes with which fire, and what each one lights.
if(A.prl){const P=A.prl,it=priorLightBake(A);while(!it.next().done);const M=P.maps,al=c=>{const d=c.getContext('2d').getImageData(0,0,c.width,c.height).data,o=new Uint8Array(c.width*c.height);for(let i=0;i<o.length;i++)o[i]=d[i*4+3];return o};
  const w=M.base.lmCut.width,h=M.base.lmCut.height,cut=M.one.map(o=>al(o.lmCut)),glo=M.one.map(o=>al(o.lmGlow)),base=al(M.base.lmCut);let b=[1e9,1e9,-1,-1];
  for(let y=0;y<h;y++)for(let x=0;x<w;x++)if(cut.some(c=>c[y*w+x])||glo.some(c=>c[y*w+x]))b=[Math.min(b[0],x),Math.min(b[1],y),Math.max(b[2],x),Math.max(b[3],y)];
  const W=b[2]-b[0]+1,H=b[3]-b[1]+1,five=[[base,base,base],cut.slice(0,3),cut.slice(3,6),glo.slice(0,3),glo.slice(3,6)],o=new Uint8Array(W*H*3*5);
  five.forEach((q,n)=>{for(let y=0;y<H;y++)for(let x=0;x<W;x++)for(let k=0;k<3;k++)o[((n*H+y)*W+x)*3+k]=q[k][(y+b[1])*w+x+b[0]]});let s='';for(const v of o)s+=String.fromCharCode(v);
  out.fires={at:[b[0]*LM,b[1]*LM],cell:LM,size:[W,H],night:1-AREA_TINT[A.tint].amb,data:btoa(s),
    lights:A.lights.filter(l=>l.pr!==undefined).map(l=>[l.x,l.y,l.pr]),flames:A.flames.filter(l=>l.pr!==undefined).map(l=>[l.x,l.y,l.pr]),
    out0:PRL.out0,out_gap:PRL.outGap,in0:PRL.in0,in_gap:PRL.inGap,dur:PRL.dur,smoke:PRL.smoke,out_steps:PRL_OUT,in_steps:PRL_IN}}
return out}"""

# A neighbour's chests past a joined border (js/join.js chestPast): [x, y, small, which shut picture, its area, its number there].
PAST = r"""id=>{const A=AREAS[id];return(A.chestPast||[]).map(e=>{const c=Object.getPrototypeOf(e.ch),j=A.joins.find(q=>AREAS[q.to].chests.includes(c));
  return[e.x,e.y,!!c.small,(c.tx+c.ty)%2?1:0,j.to,AREAS[j.to].chests.indexOf(c)]})}"""


WATER3 = ('&water3=' + os.environ['WATER3'] if os.environ.get('WATER3') else '') + ('&creek2=1' if os.environ.get('CREEK2') else '')      # the creek's level ripples, a or b (js/water2.js); a draft until his yes


def open_area(b, id, errors):
    pg = b.new_page(viewport={'width': 390, 'height': 844})
    pg.set_default_timeout(300000)
    pg.on('pageerror', lambda e: errors.append(str(e)))
    pg.goto('http://127.0.0.1:%d/index.html?debug&old3=1&road3=1&grass3=1&tun4=1&film&area=%s%s' % (area.PORT, id, WATER3), wait_until='load')
    pg.wait_for_function('window.__game')
    pg.evaluate('startGame()')
    t0 = time.time()
    while not pg.evaluate(area.WAIT_JS, id):
        if time.time() - t0 > 90:
            pg.evaluate("id=>{(AREAS[id].joins||[]).forEach(j=>buildArea(j.to))}", id)
            pg.wait_for_function('id=>(AREAS[id].joins||[]).every(j=>j.on)', arg=id)
            break
        time.sleep(0.5)
    return pg


def shared(b, errors):
    pg = open_area(b, 'dungeon1', errors)
    r = pg.evaluate(SHARED)
    pg.close()
    pics, ix, js = [], {}, {}
    for name, frames in r['pics'].items():
        js[name] = []
        for f in frames:
            if f is None:
                js[name].append(0)
                continue
            w, h, x, y, d = f
            if (w, h, d) not in ix:
                ix[w, h, d] = len(pics)
                pics.append(Image.frombytes('RGBA', (w, h), base64.b64decode(d)))
            js[name].append((ix[w, h, d], x, y))
    W, H, spot = shelf([p.size for p in pics], 2)
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    im.putpixel((0, 0), (255, 255, 255, 255))
    for i, p in enumerate(pics):
        im.paste(p, spot[i])
    past = {}
    for id in JOINED:
        pg = open_area(b, id, errors)
        past[id] = pg.evaluate(PAST, id)
        pg.close()
    out = os.path.join(ASSETS, 'rooms')
    os.makedirs(out, exist_ok=True)
    im.save(os.path.join(out, 'rooms.png'), optimize=True)
    with open(os.path.join(out, 'rooms.json'), 'w') as f:
        json.dump({'made_by': 'tools/godot_export_rooms.py', 'note': 'pics[name] = frames [x, y, w, h on the sheet, left, top from its spot]; pixel 0,0 is white',
                   'pics': {n: [0 if q == 0 else [*spot[q[0]], *pics[q[0]].size, q[1], q[2]] for q in fr] for n, fr in js.items()},
                   'stairs_fps': 30, 'steps': r['steps'], 'form': r['form'], 'past': past}, f, separators=(',', ':'))
    print('rooms.png %dx%d, %d pictures; past borders: %s' % (W, H, len(pics), {k: len(v) for k, v in past.items()}))


def floor(b, id, errors):
    pg = open_area(b, id, errors)
    r = pg.evaluate(FLOOR, id)
    pg.close()
    out = os.path.join(ASSETS, id)
    pics = [Image.open(io.BytesIO(base64.b64decode(r.pop(k)))).convert('RGB') for k in ('flooded', 'drained') if k in r]
    sheet = Image.new('RGB', (pics[0].width, sum(p.height for p in pics)))
    for i, p in enumerate(pics):
        sheet.paste(p, (0, i * p.height))
    sheet.save(os.path.join(out, 'flood.png'), optimize=True)
    r['drained'] = len(pics) > 1
    if 'beams' in r:
        # The web lays them on with 'screen' (out = c + under * (1 - c)): kept ready-multiplied, the average of c as alpha, for
        # Godot's premultiplied blend (as screen/area_glow.gd does). Its .import must not touch the clear pixels' colours.
        w, h = r['beams']['size']
        im = Image.new('RGBA', (w * 2, h + 1))
        for v, d in enumerate(r.pop('beam')):
            b = Image.frombytes('RGBA', (w, h), base64.b64decode(d))
            px = [tuple(round(c * q[3] / 255) for c in q[:3]) for q in b.getdata()]
            b.putdata([(*c, round(sum(c) / 3)) for c in px])
            im.paste(b, (v * w, 0))
        im.putpixel((0, h), (255, 255, 255, 255))
        im.save(os.path.join(out, 'beams.png'))
    if 'fires' in r:
        w, h = r['fires']['size']
        Image.frombytes('RGB', (w, h * 5), base64.b64decode(r['fires'].pop('data'))).save(os.path.join(out, 'fires.png'), optimize=True)
        print('  fires.png %dx%d' % (w, h * 5))
    with open(os.path.join(out, 'rooms.json'), 'w') as f:
        json.dump({'made_by': 'tools/godot_export_rooms.py', **r}, f, separators=(',', ':'))
    print('%s flood.png %dx%d, loops %s, rooms.json %d KB' % (id, *sheet.size, list(r['loops']), os.path.getsize(os.path.join(out, 'rooms.json')) // 1024))


def main(what):
    srv, errors = area.serve(), []
    try:
        with sync_playwright() as p:
            b = p.chromium.launch(executable_path=area.CHROME)
            for w in what:
                shared(b, errors) if w == 'shared' else floor(b, w, errors)
            b.close()
    finally:
        srv.shutdown()
    if errors:
        print('page errors:', errors[:5])
        sys.exit(1)


if __name__ == '__main__':
    main(sys.argv[1:] or ['shared'] + FLOORS)
