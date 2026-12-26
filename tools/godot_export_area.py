"""Export an area's look from the live web game for Godot (GODOT1 pilot), so Godot shows exactly the same pixels.
It does not port any drawing code: it opens the real game in headless Chrome, lets it build the area the normal way
(neighbours and borders included), then asks the game's own drawing functions to draw the whole area once into big
pictures and saves them. 1 PNG pixel = 1 game pixel.

Run from the repo root:  python3 tools/godot_export_area.py crossroads
Writes godot/assets/<area>/: ground.png, flames.png (picture flames), things/*.png, things.json, light.png, glow.png, hit.png, meta.json,
preview.png (the browser's own 1x composite) and shot_game.png (a phone screenshot of the real game, for comparison)."""
import base64, functools, hashlib, io, json, os, sys, threading, time
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from PIL import Image
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = 8771
# EXTRA_QS='&newthing=1' python3 tools/godot_export_area.py <area>  -> looks at a draft (it overwrites the live pictures: git checkout them after)
CHROME = os.environ.get('CHROME', '/usr/bin/google-chrome')
CLS = 'warrior'  # any class; the area doesn't depend on it


def serve():
    class Quiet(SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    srv = ThreadingHTTPServer(('127.0.0.1', PORT), functools.partial(Quiet, directory=ROOT))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


# Page side: everything below runs inside the game, using the game's own functions and pictures.
WAIT_JS = """id=>{const A=AREAS[id];if(!A||buildJob||linkJob)return false;
  return (A.joins||[]).every(j=>j.on)}"""

EXPORT_JS = r"""id=>{
const A=AREAS[id],M=EDGE_STRIP,W=A.w*T,H=A.h*T,GW=W+2*M,GH=H+2*M,AT=AREA_TINT[A.tint];
const url=c=>c.toDataURL('image/png').split(',')[1];
const mk=(w,h)=>{const c=document.createElement('canvas');c.width=w;c.height=h;return c};
// Draw with the game's own functions into a canvas covering the whole area plus M pixels of edge on every side.
const save={lx,camX,camY,VW,VH};
const out={},w2=typeof w2Draw==='function'?w2Draw:null;
try{
  if(w2)w2Draw=()=>{}; // the moving water is live in Godot: past a joined border joinGround would paint one frame of it into the picture
  camX=-M;camY=-M;VW=GW;VH=GH;
  // 1) Ground: the painted map, its mirrored edge strips (drawGround) and the neighbours' ground past joined borders (joinGround).
  const gc=mk(GW,GH),gg=gc.getContext('2d');gg.imageSmoothingEnabled=false;lx=gg;
  gg.setTransform(1,0,0,1,M,M);drawGround(A.world,camX,camY);joinGround(A);gg.setTransform(1,0,0,1,0,0);
  out.ground=url(gc);
  // 2) Things in the depth sort: every tree, edge-wood tree, building and sorted prop (A.trees, which already holds the
  //    neighbours' trees past the borders). Each is its own picture; props are a piece of a shared sheet.
  const seen=new Map(),imgs=[],things=[];
  const L=A.trees.map((e,i)=>({e,i})).sort((a,b)=>a.e.y-b.e.y||a.i-b.i);
  for(const {e,i} of L){const w=e.prop?e.w:e.tree.c.width,h=e.prop?e.h:e.tree.c.height;if(!w||!h)continue;
    const c=mk(w,h),g=c.getContext('2d');g.imageSmoothingEnabled=false;
    if(e.prop)g.drawImage(e.tree.c,e.sx,e.sy,w,h,0,0,w,h);else g.drawImage(e.tree.c,0,0);
    const d=url(c);let k=seen.get(d);if(k===undefined){k=imgs.length;seen.set(d,k);imgs.push(d)}
    const o=e.obj||null;
    things.push({img:k,x:e.px+M,y:e.py+M,sort_y:e.y+M,order:i,kind:o?o.kind:(e.prop?'prop':'tree'),
      prop:!!e.prop,box:[e.b[0]+M,e.b[1]+M,e.b[2]+M,e.b[3]+M],
      live:!!(e.eye||o&&(o.swing||o.kind==='stable')),fades:e.prop?!e.still:!(o&&o.up)})}
  out.imgs=imgs;out.things=things;
  // 3) Darkness exactly as renderFrame builds it: the night colour at 1-amb, the border fades (blendEdges), then the baked
  //    light map (and the neighbours' across the borders) rubbed out of it. Uses the game's own dark canvas for a moment.
  const dw0=dark.width,dh0=dark.height;dark.width=GW;dark.height=GH;
  dg.globalCompositeOperation='source-over';dg.clearRect(0,0,GW,GH);dg.fillStyle='rgba('+AT.col+','+(1-AT.amb)+')';dg.fillRect(0,0,GW,GH);
  if(A.blend)blendEdges(A,AT,-M,-M,GW,GH);
  dg.globalCompositeOperation='destination-out';drawLightMap(dg,A.lmCut,-M,-M,GW,GH,0,0);joinLight(A,'lmCut',dg,-M,-M,GW,GH,0,0);
  dg.globalCompositeOperation='source-over';
  const lc=mk(GW,GH);lc.getContext('2d').drawImage(dark,0,0);out.light=url(lc);
  dark.width=dw0;dark.height=dh0;
  // 4) Firelight (added with 'lighter'): the baked glow map and the neighbours'.
  const fc=mk(GW,GH),fg=fc.getContext('2d');fg.globalCompositeOperation='lighter';
  drawLightMap(fg,A.lmGlow,-M,-M,GW,GH,0,0);joinLight(A,'lmGlow',fg,-M,-M,GW,GH,0,0); // 0,0: this canvas isn't shifted by the camera, as the game's is
  out.glow=url(fc);
  // 5) Preview: ground, things in sort order, darkness over, firelight added, then the flames (as drawGlows draws them now).
  const pc=mk(GW,GH),pg=pc.getContext('2d');pg.imageSmoothingEnabled=false;pg.drawImage(gc,0,0);
  for(const {e} of L){if(e.prop)pg.drawImage(e.tree.c,e.sx,e.sy,e.w,e.h,e.px+M,e.py+M,e.w,e.h);else pg.drawImage(e.tree.c,e.px+M,e.py+M)}
  pg.drawImage(lc,0,0);pg.globalCompositeOperation='lighter';pg.drawImage(fc,0,0);pg.globalCompositeOperation='source-over';
  lx=pg;pg.setTransform(1,0,0,1,M,M);A.flames.forEach(f=>{try{glowFlame(f)}catch(err){}});pg.setTransform(1,0,0,1,0,0);
  out.preview=url(pc);
  // 5b) Flames that are pictures now (OLD1 campfires and lanterns): every frame of each look, drawn by the game's own glowFlame at the
  //     moment that frame shows. FB x FB canvas with the flame's position at (FB/2, FB-12).
  const FB=48,t0=time;out.strips={};
  //     Also the bowl fires and sconces (cp), candles (c2) and the cult's burning books (pyre: its two flames beat apart, so half steps).
  //     The hand lantern (hl) and the gem stall's lamp (gl) flicker by chance: a run of their own pictures long enough not to notice.
  A.flames.forEach(f=>{f._k='';if(f.gs){f._k='glint';f._ph=0;if(!out.strips.glint)out.strips.glint={fps:1/GEM_GLINT.step,n:GEMSTALL2.star.length,pics:GEMSTALL2.star.map(im=>{
      const c=mk(FB,FB),g=c.getContext('2d');lx=g;gemPic(im,FB/2-2,FB-12-2);return url(c)})};return}
    const camp=f.camp&&typeof CAMPFIRE2!=='undefined',l2=f.l2&&typeof LANTERN2!=='undefined';let n,fps,ph,k;
    if(camp||l2){n=(camp?cf2Take(f.look):lamp2Take(f.look)).flame.length;fps=camp?9:6;ph=f.x*(camp?0.37:0.29);k=(camp?'campfire_':'lantern_')+(f.look||'A')+(f.lw?'_w':'')}
    else if(f.hl){n=28;fps=7;ph=0;k='handlamp'+f.x}
    else if(f.gl){n=24;fps=6;ph=0;k='gemlamp'}
    else if(f.pyre){n=PYREFLAME.main.f.length*2;fps=18;ph=f.x*0.74;k='pyre'}
    else if(f.cp){n=CRYPTPROPS.props[f.cp].flame.length;fps=8;ph=f.x*0.37;k='fire_'+f.cp}
    else if(f.c2&&!f.eye){n=LOGCANDLE2.flame.length;fps=7;ph=f.x*0.37+f.c2*2.3;k='candle'}else return;
    f._k=k;f._ph=ph;if(out.strips[k])return;const S0=out.strips[k]={fps,n,pics:[]};
    for(let i=0;i<n;i++){const c=mk(FB,FB),g=c.getContext('2d');lx=g;g.setTransform(1,0,0,1,FB/2-f.x,FB-12-f.y);
      time=(((i-ph)%n+n)%n+0.01)/fps+(f.hl||f.gl?0:n/fps*100);const h=f.hid;f.hid=false;glowFlame(f);f.hid=h;S0.pics.push(url(c))}});
  time=t0;lx=pg;
  // 5c) FL1's rule (js/render.js flmDraw): a flame or cap that something in front of overlaps is drawn in the depth sort, just before it.
  //     Here the still part, trees and buildings: the sort line of the first one, or null. Characters are checked live.
  const front=(by,x0,y0,x1,y1)=>{let m=null;A.trees.forEach(e=>{const y=e.prop?e.y-5:e.y;if(y>by&&x1>e.b[0]&&x0<e.b[2]+1&&y1>e.b[1]&&y0<e.b[3]+1&&(m===null||e.y<m))m=e.y});return m===null?null:m+M};
  A.flames.forEach(f=>{f._fr=front(f.by,f.x-3,f.y-7,f.x+7,f.y+3)});(A.caps||[]).forEach(c=>{c._fr=front(c.by,c.x-2,c.y-10,c.x+18,c.y+16)});
  // 5d) The rat tunnel's one daylight (tun2Day, js/tunnel2.js): its wedge as the game draws it, without the breathing and the dust.
  if(A.tunDay&&typeof tun2Wedge!=='undefined'){if(!tun2Wedge){lx=mk(4,4).getContext('2d');camX=camY=0;tun2Day(A);camX=camY=-M;lx=pg}out.day=url(tun2Wedge)}
  // 6) Collision: the fine hit grid blocked() reads (1 = solid), as a picture, one pixel per cell.
  const mp=A.map,C=mp.hitCell||HIT_CELL,hw=mp.hitW,hh=mp.hit.length/hw,hc=mk(hw,hh),hg=hc.getContext('2d'),hi=hg.createImageData(hw,hh);
  for(let k=0;k<mp.hit.length;k++){const v=mp.hit[k]===1?0:255;hi.data[k*4]=hi.data[k*4+1]=hi.data[k*4+2]=v;hi.data[k*4+3]=255}
  hg.putImageData(hi,0,0);out.hit=url(hc);out.hitCell=C;out.hitW=hw;out.hitH=hh;
}finally{if(w2)w2Draw=w2;lx=save.lx;camX=save.camX;camY=save.camY;VW=save.VW;VH=save.VH}
// Data
out.meta={tile:T,margin:M,map_w_px:W,map_h_px:H,w_tiles:A.w,h_tiles:A.h,
  walk:A.map.map(r=>r.map(v=>v===0?'1':'0').join('')),
  start:[A.start.x+M,A.start.y+M],start_map:[A.start.x,A.start.y],
  tint_name:A.tint,tint:AT,blend:A.blend||[],
  lights:A.lights.map(l=>({x:l.x+M,y:l.y+M,r:l.r,w:l.w||0,c:l.c||0})),
  flames:A.flames.map(f=>({x:f.x+M,y:f.y+M,sort_y:f.by+M,big:f.big?1:0,tiny:f.tiny?1:0,lamp:f.lamp?1:0,camp:f.camp?1:0,hidden:!!f.hid,kind:f.k||'',front_y:f._fr,...(f._k?{strip:f._k,phase:f._ph}:{}),...(f.gs?{glint:f.gs,glints:f.gn}:{})})),
  shafts:(A.shafts||[]).map(s=>({x:s.x+M,y:s.y+M,phase:s.ph})),motes:(A.motes||[]).map(m=>({x:m.x+M,y:m.y+M})),
  day:out.day?[TUN2_DAY.x+M,TUN2_DAY.y+M]:null,spills:(A.spills||[]).map(F=>({x:F.x+M,y:F.y+M,len:F.len,dust:F.dust,hw:F.hw,sp:F.sp,ux:F.ux,uy:F.uy})),
  glow_caps:(A.caps||[]).map(c=>({x:c.x+M,y:c.y+M,sort_y:c.by+M,front_y:c._fr,phase:c.ph,spots:c.spots.map(q=>[q[0],q[1]-2])})),
  rat_holes:A.holes.filter(h=>h.mx!==undefined).map(h=>({x:h.x+M,y:h.y+M,mouth:[h.mx+M,h.my+M,h.mw],floor_y:h.f+M})),
  fogs:A.fogs.map(z=>({x:z.x+M,y:z.y+M,w:z.w,h:z.h})),
  critters:(A.critDefs||[]).map(c=>({kind:c.kind,x:c.x+M,y:c.y+M,n:c.n})),
  exits:A.exits.map(e=>({name:e.name,tx:e.tx,ty:e.ty,to:e.to})),
  joins:(A.joins||[]).map(j=>({side:j.side,to:j.to,dx:j.dx,dy:j.dy})),
  zoom:{S:S,dpr:dpr,zoomNormal:zoomNormal(),canvas:[cv.width,cv.height],view_game_px:[VW,VH]}};
return out}"""


def b64img(s):
    return Image.open(io.BytesIO(base64.b64decode(s))).convert('RGBA')


def main(area):
    out = os.path.join(ROOT, 'godot', 'assets', area)
    os.makedirs(os.path.join(out, 'things'), exist_ok=True)
    srv = serve()
    url = 'http://127.0.0.1:%d/' % PORT
    errors = []
    try:
        with sync_playwright() as p:
            b = p.chromium.launch(executable_path=CHROME)
            ctx = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=3, is_mobile=True, has_touch=True)
            ctx.add_init_script("try{localStorage.setItem('ashfen-class',JSON.stringify(%s))}catch(e){}" % json.dumps(CLS))
            pg = ctx.new_page()
            pg.on('pageerror', lambda e: errors.append(str(e)))
            pg.goto(url + 'index.html?debug&old3=1&road3=1&grass3=1&tun4=1&creek2=1&water4=1&crypt4=1&boar4=1&film&wind2=0' + os.environ.get('EXTRA_QS', '') + '&area=' + area, wait_until='load')
            pg.wait_for_function('window.__game', timeout=20000)
            pg.evaluate('startGame()')
            # wind2=0: a gust passing during the export would leave a leaning tree in the pictures (the wind is live in Godot).
            # Let the game build the area and its neighbours on its own (joined borders need both sides built).
            t0 = time.time()
            while not pg.evaluate(WAIT_JS, area):
                if time.time() - t0 > 60:
                    print('neighbours not joined after 60 s; building them now')
                    pg.evaluate("id=>{(AREAS[id].joins||[]).forEach(j=>buildArea(j.to))}", area)
                    pg.wait_for_function('id=>(AREAS[id].joins||[]).every(j=>j.on)', arg=area, timeout=20000)
                    break
                time.sleep(0.5)
            time.sleep(2)
            # A phone screenshot of the real game at the start spot (mobs cleared so the scenery shows).
            pg.evaluate("()=>{mobs.forEach(m=>{m.dead=1});mobs.length=0}")
            time.sleep(1.5)
            pg.screenshot(path=os.path.join(out, 'shot_game.png'))
            cam = pg.evaluate('()=>({camX,camY,S,dpr,VW,VH,px:player.x,py:player.y,zk:zoomK})')
            r = pg.evaluate(EXPORT_JS, area)
            b.close()
    finally:
        srv.shutdown()

    M = r['meta']['margin']
    b64img(r['ground']).save(os.path.join(out, 'ground.png'))
    b64img(r['light']).save(os.path.join(out, 'light.png'))
    # Firelight: keep it as an additive picture (RGB already multiplied by its strength, black = nothing added).
    g = b64img(r['glow'])
    raw = g.tobytes()
    buf = bytearray(len(raw) // 4 * 3)
    for i in range(len(raw) // 4):
        a = raw[i * 4 + 3]
        if a:
            buf[i * 3] = (raw[i * 4] * a + 127) // 255
            buf[i * 3 + 1] = (raw[i * 4 + 1] * a + 127) // 255
            buf[i * 3 + 2] = (raw[i * 4 + 2] * a + 127) // 255
    Image.frombytes('RGB', g.size, bytes(buf)).save(os.path.join(out, 'glow.png'))
    b64img(r['preview']).save(os.path.join(out, 'preview.png'))
    if r.get('day'):
        # Ready-multiplied for a premultiplied blend, as area_glow.gd draws 'screen' light; its empty corner is the white pixel for the dust.
        d = b64img(r['day'])
        d.putdata([(p[0] * p[3] // 255, p[1] * p[3] // 255, p[2] * p[3] // 255, round(p[3] * sum(p[:3]) / 765)) for p in d.getdata()])
        d.putpixel((0, 0), (255, 255, 255, 255))
        d.save(os.path.join(out, 'day.png'))
    b64img(r['hit']).convert('L').save(os.path.join(out, 'hit.png'))

    # Flame strips: one row of equal frames per look, trimmed together, with where the flame's position sits in a frame.
    # All looks share one sheet (flames.png: a row each, and one white pixel for the flames drawn as rectangles), so every flame is one draw call.
    strips, rows = {}, []
    for old in os.listdir(out):
        if (old.startswith('flame_') or old == 'flames.png') and old.endswith('.png'):
            os.remove(os.path.join(out, old))
    sy = 2
    for k, S in sorted(r['strips'].items()):
        ims = [b64img(x) for x in S['pics']]
        bbs = [b for b in (im.getchannel('A').getbbox() for im in ims) if b]
        x0, y0, x1, y1 = min(b[0] for b in bbs), min(b[1] for b in bbs), max(b[2] for b in bbs), max(b[3] for b in bbs)
        rows += [(im.crop((x0, y0, x1, y1)), i * (x1 - x0), sy) for i, im in enumerate(ims)]
        strips[k] = {'y': sy, 'frames': S['n'], 'fps': S['fps'], 'frame_size': [x1 - x0, y1 - y0], 'offset': [x0 - 24, y0 - 36]}
        sy += y1 - y0 + 1
    if strips:
        sheet = Image.new('RGBA', (max(x + im.width for im, x, _ in rows), sy), (0, 0, 0, 0))
        sheet.putpixel((0, 0), (255, 255, 255, 255))
        for im, x, y in rows:
            sheet.paste(im, (x, y))
        sheet.save(os.path.join(out, 'flames.png'))

    # Thing pictures: trimmed to their drawn pixels, named by content so the same picture is one file.
    names, offs, sizes = [], [], []
    for s in r['imgs']:
        im = b64img(s)
        bb = im.getchannel('A').getbbox()
        if not bb:
            names.append(None); offs.append((0, 0)); sizes.append((0, 0)); continue
        im = im.crop(bb)
        h = hashlib.sha1(im.tobytes() + bytes(str(im.size), 'ascii')).hexdigest()[:12]
        n = 'things/%s.png' % h
        im.save(os.path.join(out, n))
        names.append(n); offs.append(bb[:2]); sizes.append(im.size)
    things = []
    GW, GH = r['meta']['map_w_px'] + 2 * M, r['meta']['map_h_px'] + 2 * M
    used = set()
    for t in r['things']:
        n = names[t['img']]
        if not n: continue
        ox, oy = offs[t['img']]
        w, h = sizes[t['img']]
        x, y = t['x'] + ox, t['y'] + oy
        if x >= GW or y >= GH or x + w <= 0 or y + h <= 0: continue  # wholly outside the picture: the camera never sees it
        used.add(n)
        things.append({'img': n, 'x': x, 'y': y, 'sort_y': t['sort_y'], 'kind': t['kind'],
                       'fades': t['fades'], 'live': t['live'], 'box': t['box']})
    # Re-runnable: old thing pictures never linger; ones still used keep their Godot .import file (and its id).
    for f in os.listdir(os.path.join(out, 'things')):
        if 'things/' + f.replace('.png.import', '.png') not in used:
            os.remove(os.path.join(out, 'things', f))
    with open(os.path.join(out, 'things.json'), 'w') as f:
        f.write('[\n' + ',\n'.join(json.dumps(t, separators=(',', ':')) for t in things) + '\n]\n')

    m = r['meta']
    tint = m['tint']
    meta = {
        'area': area, 'tile': m['tile'], 'map_w_px': m['map_w_px'], 'map_h_px': m['map_h_px'],
        'w_tiles': m['w_tiles'], 'h_tiles': m['h_tiles'],
        'origin': [M, M],
        'ground_size': [m['map_w_px'] + 2 * M, m['map_h_px'] + 2 * M],
        'walk': m['walk'],
        'hit': {'img': 'hit.png', 'cell_px': r['hitCell'], 'w': r['hitW'], 'h': r['hitH'],
                'note': 'black = solid. One pixel per collision cell of cell_px game pixels, map space (no margin: cell (0,0) = origin). This is what the game\'s blocked() reads; walk is only the coarse tile map.'},
        'start': m['start'], 'start_map_px': m['start_map'],
        'tint': tint, 'tint_name': m['tint_name'], 'blend': m['blend'],
        'light_composite': (
            'Draw order, all at 1 game px = 1 px: ground.png; then things (and the player and mobs) sorted by sort_y; then '
            'light.png over everything with NORMAL alpha blending (out = scene*(1-a) + rgb*a); then glow.png with ADDITIVE '
            'blending (out += glow.rgb; it is already multiplied by its strength, black adds nothing); then the flames. '
            'light.png already contains the ambient tint (rgb = tint.col, alpha = 1 - tint.amb in the open dark), the border fades '
            'toward the neighbours\' tints (blend) and every fixed light cut out of it, so do not add the tint again. '
            'Moving lights (spell glows, mobs that carry light) are not in it: in the game each is a radial stamp that cuts the '
            'darkness by min(1, v*v*0.9/(1-amb)) and adds warm (255,150,60) at alpha v*v*w/255, v = max(0, 1 - hypot(dx, dy*1.15)/r).'),
        'flicker': (
            'Every frame fl = 1 + 0.04*sin(9t) + 0.02*sin(23t) (t in seconds). For each light in lights with w > 0, when '
            'a = (fl - 0.95)*3 > 0, add (additively) a warm stamp of radius rr = max(6, round(r*0.45)) centred on (x, y): '
            'colour (255,150,60), alpha a*w/255 * v*v, v = max(0, 1 - hypot(dx, dy*1.15)/rr). The baked light itself does not flicker.'),
        'lights': m['lights'],
        'flames': m['flames'],
        'flame_strips': strips,
        'flame_strips_note': ('A flame with `strip` is a row of pictures in flames.png (top `y`, frames side by side; pixel 0,0 is white), not the drawn flame below: frame = floor(t * fps + phase) mod frames, '
                              'its top-left at (x, y) + offset.'),
        'rat_holes': m['rat_holes'],
        'rat_holes_note': ('Where Gnawbone\'s rats climb out (js/anim.js emergeDraw): mouth = [left, top, width] of the dark hole, floor_y = '
                           'the floor line under it; x, y = where the rat really stands (same order and spots as rat_holes in area.json).'),
        'shafts': m['shafts'], 'motes': m['motes'], 'day': m['day'], 'spills': m['spills'], 'glow_caps': m['glow_caps'],
        'live_glow_note': ('Drawn live after the light, not in any picture here: shafts and motes = daylight beams and their dust '
                           '(js/world.js drawGlows, A.shafts / A.motes), day = the foot of the hole daylight falls through (day.png, tun2Day), spills = dust in light spilling in by a doorway, glow_caps = the breathing cap tops (glowCap; spots are offsets from x, y).'),
        'flames_note': ('Flames are drawn after the light, unlit, animated (world.js glowFlame / flame): tiny = 1x2 px candle '
                        '#ffb347 with a #ffe9a8 top pixel, flickering 6 fps; lamp = a 2x3 px #ffd27a/#ffb347 at (x+4, y-4); otherwise '
                        'the flame() sprite (big for campfires and braziers). hidden = behind a tree crown, never drawn. sort_y: '
                        'a character whose feet are south of it (y > sort_y) and overlaps it covers the flame: it is then drawn in the '
                        'depth sort, before the darkness. front_y: the sort line of the first tree or building that always does so, or null.'),
        'fogs': m['fogs'],
        'fogs_note': ('Live mist (area.js drawAreaFog): per fog rect, round(w*h/2600)+2 blobs 96x48, radial white-green '
                      'rgba(190,210,205,0.55 -> 0) squashed to half height, at alpha 0.22, drifting sideways 18 px on a slow sine. '
                      'Drawn on the ground under the things. Not in ground.png.'),
        'critters': m['critters'],
        'exits': m['exits'], 'joins': m['joins'],
        'sort_rule': ('Things and characters are drawn north to south by their sort y (a thing: sort_y; a character: its feet y). '
                      'Ties: characters first, then things, so a player at exactly sort_y is drawn behind the thing. So the player is '
                      'behind a thing when player_feet_y <= sort_y. things.json is already in draw order (sort_y, then the game\'s list order).'),
        'fade_rule': ('A thing with fades=true turns 40% opaque while the player (or their target) stands behind it: '
                      'feet y < sort_y, x within box[0]-6..box[2]+6, feet y > box[1]+4 and feet y - 14 < box[3]. It eases each frame '
                      'toward the goal by 1 - 0.8^(dt*60).'),
        'camera_zoom_default': m['zoom']['zoomNormal'],
        'camera_zoom_note': ('Screen DEVICE pixels per game pixel at Normal zoom = max(2, ceil(min(canvas_w, canvas_h) / 210) - 1), '
                             'canvas = CSS size * min(3, devicePixelRatio). Measured here on a 390x844 CSS phone at dpr 3: canvas %s, '
                             'S = %s device px per game px, view %s game px. The player can zoom one step closer or further.'
                             % (m['zoom']['canvas'], m['zoom']['S'], m['zoom']['view_game_px'])),
        'notes': [
            'All positions are in ground.png pixel space (top-left = 0,0); add origin to map pixels to get there.',
            'ground.png includes %d px of edge past every map side: the game\'s mirrored edge strips plus the neighbours\' real ground past joined borders.' % M,
            'things include the edge woods and the neighbours\' trees past joined borders (at the crossroads: Wolfwood north, graveyard west). Their crowns can reach past ground.png; positions may be negative.',
            'live=true things animate in the game (a swinging bell, stable horses, the orb eye); they are exported as their still picture.',
            'Not in these files (drawn live in the game): critters (moths, crows, frogs, owl), fog, flames, mobs, NPCs, the creek wading effect.',
            'The game draws the light maps (2x2 px cells) with smoothing; light.png/glow.png are those maps as Chrome draws them at this alignment, so they can differ from a moving camera by at most a rounding step.',
        ],
        'game_camera_at_shot': cam,
    }
    with open(os.path.join(out, 'meta.json'), 'w') as f:
        json.dump(meta, f, indent=1)
    print('things: %d placed, %d pictures' % (len(things), len(used)))
    print('errors:', errors[:10])


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'crossroads')
