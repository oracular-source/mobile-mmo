"""Shared filming harness for showcase draft 4 (solo shots). Not part of the game.
Serves the repo over http, opens the real game in headless Chrome, pauses its loop (simState.busy) and steps it by hand at
exactly 1/30 s a frame (true speed). The game draws at a whole-number zoom S (each game pixel an S x S block); each frame is
cropped straight out of the canvas at 720 x 1280 with no resizing, so pixels stay crisp, colours full and floating numbers
sharp. Frames -> ffmpeg H.264 (30 fps, veryfast, crf 18, yuv420p)."""
import os, base64, json, subprocess, threading, functools, http.server, shutil
from playwright.sync_api import sync_playwright

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
OUT = '/tmp/d4/shots'
FR = '/tmp/d4/solo_frames'
PORT = 8773
OW, OH = 720, 1280

def serve():
    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    class Q(http.server.ThreadingHTTPServer):
        allow_reuse_address = True
    srv = Q(('127.0.0.1', PORT), functools.partial(Quiet, directory=ROOT))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv

# In-page runner. window.__F = {S, amb, setup(), tick(i), focus() -> [x,y] game px, sm (camera smoothing 0..1)}.
RUNNER = r"""
window.__run=function(a,b,warm){const G=__game,P=G.player,F=window.__F,dt=1/30,out=[];
  const cv=document.querySelector('canvas');
  if(!window.__oc){window.__oc=document.createElement('canvas');__oc.width=%d;__oc.height=%d}
  const oc=__oc,ox=oc.getContext('2d');ox.imageSmoothingEnabled=false;
  const setS=()=>{S=F.S;VW=Math.ceil(cv.width/S);VH=Math.ceil(cv.height/S)};
  for(let i=a;i<b;i++){
    if(F.god)P.hp=maxHP(P.lvl);
    if(F.tick)F.tick(i);
    time+=dt;update(dt);setS();if(F.post)F.post(i);render();
    if(i<0)continue;
    // camera: the focus point, smoothed, at the middle of the 720 x 1280 crop (whole canvas pixels only)
    const f=F.focus?F.focus():[P.x,P.y-9];
    if(!window.__fc||i===0&&!F.keepCam)window.__fc=f.slice();
    const k=F.sm==null?1:F.sm;__fc[0]+=(f[0]-__fc[0])*k;__fc[1]+=(f[1]-__fc[1])*k;
    let x0=Math.round((__fc[0]-camX)*S-%d/2),y0=Math.round((__fc[1]-camY)*S-%d/2);
    x0=Math.max(0,Math.min(cv.width-%d,x0));y0=Math.max(0,Math.min(cv.height-%d,y0));
    ox.clearRect(0,0,oc.width,oc.height);ox.drawImage(cv,x0,y0,%d,%d,0,0,%d,%d);
    out.push(oc.toDataURL('image/png'))}
  return out};
""" % (OW, OH, OW, OH, OW, OH, OW, OH, OW, OH)

def film(b, shot, errs_all):
    name = shot['name']; d = os.path.join(FR, name)
    shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
    ctx = b.new_context(viewport={'width': shot.get('vw', 520), 'height': shot.get('vh', 900)}, device_scale_factor=2)
    pg = ctx.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.on('console', lambda m: errs.append('console.' + m.type + ': ' + m.text) if m.type == 'error' else None)
    base = 'http://127.0.0.1:%d/index.html' % PORT
    pg.goto(base + '?debug&film')
    pg.evaluate("c=>{localStorage.clear();localStorage.setItem('ashfen-class',JSON.stringify(c))}", shot['cls'])
    pg.goto(base + '?debug&film&level=%d&area=%s' % (shot.get('level', 9), shot.get('area', 'crossroads')))
    pg.wait_for_timeout(1500)
    try: pg.click('text=Play', timeout=1500)
    except Exception: pass
    pg.wait_for_timeout(1200)
    if shot.get('zone'): pg.evaluate("z=>__game.enterZone(z)", shot['zone']); pg.wait_for_timeout(2000)
    pg.evaluate("()=>{simState.busy=true;settings.autoCast=false}")
    pg.add_script_tag(content=RUNNER)
    pg.add_script_tag(content="(function(){const G=__game,P=G.player;window.__F={S:%d,god:%d,amb:%s};const F=__F;%s\n"
                      "if(F.amb!=null){const A=curArea();if(A){A.tint=A.tint||'film';AREA_TINT[A.tint]=Object.assign({col:'0,0,0'},AREA_TINT[A.tint],{amb:F.amb})}}})();"
                      % (shot.get('S', 6), 1 if shot.get('god') else 0, json.dumps(shot.get('amb')), shot['setup']))
    warm, n = shot.get('warm', 0), shot['frames']
    if warm: pg.evaluate("w=>__run(-w,0)", warm)
    pg.evaluate("()=>{floats.length=0}") if shot.get('clearFloats', True) else None
    k = 0
    for a in range(0, n, 30):
        for s in pg.evaluate("([a,b])=>__run(a,b)", [a, min(n, a + 30)]):
            open(os.path.join(d, '%04d.png' % k), 'wb').write(base64.b64decode(s.split(',')[1])); k += 1
    info = pg.evaluate(shot['report']) if shot.get('report') else None
    ctx.close()
    if errs: print('  page errors in', name, errs[:5])
    errs_all[name] = errs
    return d, k, info

def encode(name, n, vf=None):
    d = os.path.join(FR, name); dst = os.path.join(OUT, name + '.mp4'); os.makedirs(OUT, exist_ok=True)
    filt = (vf + ',' if vf else '') + 'format=yuv420p'
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', '30', '-i', os.path.join(d, '%04d.png'), '-vf', filt,
                    '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', '-r', '30', dst], check=True)
    return dst

def run(shots, only):
    os.makedirs(OUT, exist_ok=True); srv = serve(); errs = {}; res = {}
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-proxy-server'])
        for s in shots:
            if only and s['name'] not in only: continue
            print('filming', s['name'], s['frames'], 'frames', flush=True)
            d, n, info = film(b, s, errs)
            if info is not None: print('  report:', info)
            encode(s['name'], n, s.get('vf')); res[s['name']] = n
        b.close()
    srv.shutdown()
    return res, errs
