"""Showcase draft 4: group fights filmed from the real multiplayer code (js/net.js, ?net=local).
Several pages in one browser, one host and the rest guests, each its own class, each driven by its class's playbook bot
(js/sim.js BOTS). Every page runs on a fake clock that only moves when we step it, so all players advance together by
exactly 1/30 s per frame and the film plays at true speed. Teaser tooling only: nothing here is shipped, and the repo's
game files are never written (two small patches are applied to what the local server sends the browser)."""
import os, re, base64, json, functools, threading, http.server, subprocess, shutil
from playwright.sync_api import sync_playwright

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
PORT = 8781
OUT = '/tmp/d4/shots'
FR = '/tmp/d4/group_frames'
W, H, DSF = 360, 640, 2           # CSS size x2 = a 720x1280 canvas (vertical video size)

# Patches applied only to what the browser is served (never to the repo files).
PATCHES = {
    'net.js': [("// the cast hold's releaseconst T=", "// the cast hold's release\nconst T=")],   # known bug: code glued into a comment
    'render.js': [("camY=sn(camY);}", "camY=sn(camY);}if(window.__cam){camX=Math.round(window.__cam.x*S)/S;camY=Math.round(window.__cam.y*S)/S}")],
}

INIT = r"""
(()=>{
  let vt=1000;const cbs=[];window.requestAnimationFrame=cb=>{cbs.push(cb);return cbs.length};
  performance.now=()=>vt;
  window.__step=()=>{vt+=1000/30;const l=cbs.splice(0);l.forEach(cb=>cb(vt))};
  let s=__SEED__>>>0;Math.random=()=>{s=(s+0x6D2B79F5)>>>0;let t=s;t=Math.imul(t^(t>>>15),t|1);t^=t+Math.imul(t^(t>>>7),t|61);return((t^(t>>>14))>>>0)/4294967296};
  try{Object.defineProperty(document,'hidden',{get:()=>false});Object.defineProperty(document,'visibilityState',{get:()=>'visible'})}catch(e){}
  try{localStorage.setItem('ashfen-class',JSON.stringify('__CLS__'));
    localStorage.setItem('ashfen-settings',JSON.stringify({minimap:false,zoom:__ZOOM__,netName:'__NAME__',sound:false}));sessionStorage.setItem('ashfen-go','1')}catch(e){}
})();
"""

CINE_CSS = "#view > :not(#c){display:none !important} .modal{display:none !important} #devbtn{display:none !important}"

# Injected into every page after load: the per-frame driver (bot, clamps, spacing) and helpers.
DRIVER = r"""
window.__D={bot:false,react:0.75,hpFloor:0.4,mpFloor:0.35,ally:null,heal:null,healAt:0.8,slot:null,hold:0,stuck:0,log:[]};
window.__open=function(x,y){if(!blocked(x,y)&&!blocked(x-4,y)&&!blocked(x+4,y))return {x:x,y:y};
  for(let r=4;r<60;r+=4)for(let a=0;a<16;a++){const X=x+Math.cos(a/16*6.283)*r,Y=y+Math.sin(a/16*6.283)*r*0.7;if(!blocked(X,Y)&&!blocked(X-4,Y)&&!blocked(X+4,Y))return {x:X,y:Y}}return {x:x,y:y}};
window.__place=function(x,y,dir,leash){const p=__open(x,y);if(leash){__D.home={x:p.x,y:p.y};__D.leash=leash}else __D.home=null;player.x=p.x;player.y=p.y;player.tx=null;player.dir=dir||player.dir;
  if(pet){pet.x=player.x+(dir<0?-10:10);pet.y=player.y+6}if(pet2){pet2.x=player.x;pet2.y=player.y+10}return p};
window.__gear=function(){try{inv.equip=Object.assign({},STARTER[CLS]||{},simKit());inv.ench={};inv.lv={}}catch(e){__D.log.push('gear '+e)}};
window.__frame=function(){const D=__D,P=player,L=P.lvl;
  // nobody dies on camera: health and mana never drop past a floor (bars still move)
  if(!P.dead){const mh=maxHP(L);if(P.hp<mh*D.hpFloor)P.hp=mh*D.hpFloor+rng()*mh*0.05;if(C.mana&&P.mp<maxMP(L)*D.mpFloor)P.mp=maxMP(L)*D.mpFloor}
  [pet,pet2].forEach(q=>{if(q&&q.hp<q.maxhp*0.5)q.hp=q.maxhp*0.5});
  if(D.pre)try{D.pre()}catch(e){D.log.push('pre '+e)}
  if(D.bot&&!P.dead&&BOTS[CLS]&&!(D.hold>0)){const b=BOTS[CLS];
    try{if(Math.random()<D.react){
      let acted=B.counter();
      // healer: watch the group's bars and heal whoever is lowest (their row picked, as a player taps it)
      if(!acted&&D.heal&&!P.cast&&B.can(D.heal)){let low=null,lv=D.healAt;peersHere().forEach(p=>{const f=p.hp/(p.mhp||1);if(f<lv){lv=f;low=p}});
        if(low){P.allyId=low.id;P.tx=null;cast(ABI[D.heal],true);acted=true}else P.allyId=null}
      if(!acted&&(B.fighting().length||b.prep(D.st||(D.st={mode:'A'}))))b.think(D.st||(D.st={mode:'A'}))}}catch(e){D.log.push('bot '+e)}}
  if(D.hold>0)D.hold--;
  if(D.post)try{D.post()}catch(e){D.log.push('post '+e)}
  // casters and the healer keep near their spot (a player who's found a good spot stays there)
  if(D.home&&P.tx!=null&&Math.hypot(P.tx-D.home.x,P.ty-D.home.y)>D.leash){const dx=P.tx-D.home.x,dy=P.ty-D.home.y,d=Math.hypot(dx,dy);P.tx=D.home.x+dx/d*D.leash*0.7;P.ty=D.home.y+dy/d*D.leash*0.7;if(Math.hypot(P.x-P.tx,P.y-P.ty)<2)P.tx=null}
  // personal space: don't stand inside another player
  peersHere().forEach(p=>{const dx=P.x-p.x,dy=(P.y-p.y)*1.4,d=Math.hypot(dx,dy);if(d<11&&d>0.01){const k=0.6/d,nx=P.x+dx*k,ny=P.y+dy*k/1.4;if(!blocked(nx,ny)){P.x=nx;P.y=ny}}});
  if(pet&&pet.hp>0){const others=peersHere().concat([player]);others.forEach(p=>{const dx=pet.x-p.x,dy=(pet.y-p.y)*1.4,d=Math.hypot(dx,dy);if(d<12&&d>0.01){const k=0.9/d,nx=pet.x+dx*k,ny=pet.y+dy*k/1.4;if(!blocked(nx,ny)){pet.x=nx;pet.y=ny}}})}
  __step()};
"""


def serve():
    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    class Q(http.server.ThreadingHTTPServer):
        allow_reuse_address = True
    srv = Q(('127.0.0.1', PORT), functools.partial(Quiet, directory=ROOT))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


def patched(fn):
    src = open(os.path.join(ROOT, 'js', fn)).read()
    for a, b in PATCHES[fn]:
        assert src.count(a) == 1, 'patch anchor missing or not unique in %s: %s' % (fn, a)
        src = src.replace(a, b)
    return src


class Group:
    """roster: list of (class, name, role) ; first is the host."""
    def __init__(self, browser, roster, area, level, zoom=180, seed=11):
        self.ctx = browser.new_context(viewport={'width': W, 'height': H}, device_scale_factor=DSF)
        for fn in PATCHES:
            body = patched(fn)
            self.ctx.route(re.compile(r'.*/js/' + re.escape(fn) + r'(\?.*)?$'),
                           (lambda b: lambda route, req: route.fulfill(status=200, content_type='application/javascript', body=b))(body))
        self.pages, self.errs, self.roster = [], [], roster
        for i, (cls, name, role) in enumerate(roster):
            pg = self.ctx.new_page()
            pg.add_init_script(INIT.replace('__SEED__', str(seed * 97 + i * 7919)).replace('__CLS__', cls)
                               .replace('__NAME__', name).replace('__ZOOM__', str(zoom)))
            tag = name
            pg.on('pageerror', lambda e, tag=tag: self.errs.append('%s: %s' % (tag, e)))
            pg.on('console', lambda m, tag=tag: self.errs.append('%s console: %s' % (tag, m.text)) if m.type == 'error' else None)
            pg.goto('http://127.0.0.1:%d/index.html?debug&film&net=local&area=%s&level=%d' % (PORT, area, level))
            pg.wait_for_function('typeof window.__step==="function" && !!window.__game')
            for _ in range(3): pg.evaluate('__step()')
            pg.add_style_tag(content=CINE_CSS)
            pg.add_script_tag(content=DRIVER)
            pg.evaluate('z=>{__gear();settings.zoom=z;settings.minimap=false;settings.netName=%s;applyZoom()}' % json.dumps(name), zoom)
            self.pages.append(pg)
        self.host = self.pages[0]

    def ev(self, i, js, arg=None):
        return self.pages[i].evaluate(js, arg) if arg is not None else self.pages[i].evaluate(js)

    def all(self, js, arg=None):
        return [self.ev(i, js, arg) for i in range(len(self.pages))]

    def step(self, n=1):
        for _ in range(n):
            for pg in self.pages: pg.evaluate('__frame()')

    def connect(self):
        self.host.evaluate('netHost()')
        self.step(2)
        code = self.host.evaluate('net.code')
        for pg in self.pages[1:]:
            pg.evaluate('c=>netJoin(c)', code)
            self.step(3)
        for _ in range(60):
            self.step(1)
            st = self.all('()=>[net.state,peers.size,net.shared]')
            if all(s[0] == 'on' and s[1] == len(self.pages) - 1 for s in st): break
        self.step(20)
        return self.all('()=>[net.myId,net.state,peers.size,net.shared,zoneId]')

    def film(self, name, n, cam_js, every=None, tick=None):
        d = os.path.join(FR, name); shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
        for i in range(n):
            if tick: tick(i)
            self.host.evaluate(cam_js)
            self.step(1)
            if every and i % every: continue
            url = self.host.evaluate("()=>document.getElementById('c').toDataURL()")
            open(os.path.join(d, '%04d.png' % i), 'wb').write(base64.b64decode(url.split(',')[1]))
        return d

    def close(self):
        self.ctx.close()


# Camera: ease toward the middle of the fight (the given things), clamped so it never swings hard.
CAM = r"""(k)=>{const pts=[player].concat(peersHere());const m=mobs.find(o=>!o.dead&&o.type===k.boss);if(m)for(let i=0;i<(k.bw||2);i++)pts.push(m);
  let x=0,y=0;pts.forEach(p=>{x+=p.x;y+=p.y});x/=pts.length;y/=pts.length;x+=k.ox||0;y+=k.oy||0;
  const tx=x-VW/2,ty=y-9-VH/2;if(!window.__cam||k.snap)window.__cam={x:tx,y:ty};else{__cam.x+=(tx-__cam.x)*0.06;__cam.y+=(ty-__cam.y)*0.06}}"""


def encode(name, frames_dir, n, crop=None, scale=1, bright=0.0, sat=1.0, gamma=1.0, fin=0, fout=0):
    os.makedirs(OUT, exist_ok=True)
    vf = []
    if crop: vf.append('crop=%d:%d:%d:%d' % crop)
    if scale != 1: vf.append('scale=iw*%d:ih*%d:flags=neighbor' % (scale, scale))
    if bright or sat != 1 or gamma != 1: vf.append('eq=brightness=%.3f:saturation=%.3f:gamma=%.3f' % (bright, sat, gamma))
    vf.append('format=yuv420p')
    dst = os.path.join(OUT, name + '.mp4')
    cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-framerate', '30', '-i', os.path.join(frames_dir, '%04d.png'), '-frames:v', str(n),
           '-vf', ','.join(vf), '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', '-r', '30', dst]
    subprocess.run(cmd, check=True)
    return dst
