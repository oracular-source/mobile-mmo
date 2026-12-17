"""Films the Monk's Feign Death in 8 directions in the real game (P8b, Dec 17): the fall, lying, getting up; same card layout as dirs_game.py.
Run: python3 tools/showcase/feign_game.py <version tag> <fall|split> [draft player_dirs.js] [sheet.png]
fall = plain Feign Death, he gets up at the end; split = Perfect Split: a second enemy walks off, he springs up into the palm.
-> docs/media/clips/<tag>-monk-feign.gif or -monk-split.gif at true speed, and -slow.gif; sheet.png = key frames of every side, for checking."""
import base64, io, os, sys
from PIL import Image
from playwright.sync_api import sync_playwright
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); TAG, KIND = sys.argv[1:3]
DRAFT = sys.argv[3] if len(sys.argv) > 3 and sys.argv[3] != '-' else None; SHEET = sys.argv[4] if len(sys.argv) > 4 else None
W, H, S, N = 58, 52, 6, 78
JS = """([split,W,H,N])=>{const G=__game,P=G.player,out={};simState.busy=true;resistChance=()=>0;
 const D={nw:[-1,-1],n:[0,-1],ne:[1,-1],w:[-1,0],e:[1,0],sw:[-1,1],s:[0,1],se:[1,1]};
 forkPick=split?{10:'a'}:{};applyForks();inv.equip={};inv.equip.offhand='charm';const cv=document.getElementById('cv')||document.querySelector('canvas');
 for(const v in D){const[dx,dy]=D[v],n=Math.hypot(dx,dy);mobs.length=0;parts.length=0;floats.length=0;
  P.x=312;P.y=146;P.tx=null;P.pose=null;P.cds={};P.gcd=0;P.dead=0;P.fd=0;P.fdWas=0;P.p8v=v;P._p8x=null;P.cast=null;P.dir=dx<0?-1:1;
  const m=G.arenaMob('cskel',7,0,0),r=reachOf(m)-0.5;m.maxhp=m.hp=9999;m.state='chase';m.dir=dx>0?-1:1;m.threat={p:999,pet:0};P.target=m;
  let m2=null;if(split){m2=G.arenaMob('cskel',7,0,0);m2.maxhp=m2.hp=9999;m2.state='chase';m2.threat={p:9,pet:0};m2.x=m2.hx=P.x+90;m2.y=m2.hy=P.y}
  const c=document.createElement('canvas');c.width=W;c.height=H;const g=c.getContext('2d');g.imageSmoothingEnabled=false;out[v]=[];const seen=[];
  const tick=()=>{m.atk=99;m.x=m.hx=P.x+dx/n*r;m.y=m.hy=P.y+dy/n*r;P.hp=maxHP(P.lvl);time+=1/30;if(P.fd<=0||P.fdKeep)m.threat.p=999;update(1/30);m.x=P.x+dx/n*r;m.y=P.y+dy/n*r;m.state=P.fd>0&&!P.fdKeep?'idle':'chase';floats.length=0;render()};
  for(let i=0;i<10;i++){P.gcd=9;tick()}
  for(let i=0;i<N;i++){if(i===8){if(window.AWAY){P.p8v=P8_KEYS[(P8_KEYS.indexOf(v)+4)&7];P.dir=dx<0?1:-1;P._p8x=null}P.gcd=0;P.cds={};P.target=m;cast(ABI.mfeign,true)}else P.gcd=9;
   if(i===54&&P.fd>0)P.fd=0.001;tick();seen.push(P.pose?P.pose.k:P.fd>0?'lie':'-');
   g.drawImage(cv,Math.round((Math.round(P.x+dx/n*r/2)-(W>>1)-camX)*(cv.width/(cv.width/(window.VS||1)))),0,1,1,0,0,1,1);
   const k=cv.width/lowW();g.fillRect(0,0,W,H);g.drawImage(cv,Math.round((Math.round(P.x+dx/n*r/2)-(W>>1)-camX)*k),Math.round((Math.round(P.y+dy/n*r/2)-10-(H>>1)-camY)*k),W*k,H*k,0,0,W,H);out[v].push(c.toDataURL())}
  out[v+'_d']=seen.filter((q,i)=>q!==seen[i-1]).join(' ')+' '+P.p8v}
 return out}"""
src = open(os.path.join(R, 'tools/showcase/dirs_game.py')).read()
import re
line = re.search(r"g\.drawImage\(cv,.*?\*S,H\*S,0,0,W,H\)", src).group(0)
JS = re.sub(r"   g\.drawImage\(cv,Math\.round\(\(Math\.round\(P\.x\+dx/n\*r/2\)-\(W>>1\)-camX\)\*\(cv.*?\n", "", JS)
JS = JS.replace("const k=cv.width/lowW();", "const k=window.KK;")
exec(re.search(r"(def gif\(.*?\n\n)", src, re.S).group(1)); exec(re.search(r"(GRID = .*?)\nwith sync", src, re.S).group(1))
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome'); pg = b.new_page(viewport={'width': 390, 'height': 844}); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    if DRAFT: pg.route('**/player_dirs.js*', lambda r: r.fulfill(body=open(DRAFT).read(), content_type='text/javascript'))
    u = 'file://' + R + '/index.html?debug&film'; pg.goto(u); pg.evaluate("localStorage['ashfen-class']=JSON.stringify('monk')")
    pg.goto(u + '&level=12&area=crossroads'); pg.wait_for_timeout(1200)
    try: pg.click('text=Play', timeout=1500)
    except Exception: pass
    pg.wait_for_timeout(800); pg.evaluate("()=>__game.enterZone('town')"); pg.wait_for_timeout(4000)
    pg.evaluate("()=>{window.KK=S;window.AWAY=%d}" % int(os.environ.get('AWAY', 0)))   # AWAY=1: he feigns while facing away from the enemy (check only)
    r = pg.evaluate(JS, [KIND == 'split', W, H, N]); b.close()
print({k: v for k, v in r.items() if k.endswith('_d')}, errs)
lut = [min(255, round(255 * (i / 255) ** 0.62)) for i in range(256)] * 3
r = {v: [Image.open(io.BytesIO(base64.b64decode(f.split(',')[1]))).convert('RGB').point(lut) for f in r[v]] for v in r if not v.endswith('_d')}
if SHEET:
    ks = [6, 10, 13, 16, 22, 50, 54, 55, 56, 58, 62]; im = Image.new('RGB', (len(ks) * (W + 1), 8 * (H + 1)))
    for y, v in enumerate(['s', 'se', 'e', 'ne', 'n', 'nw', 'w', 'sw']):
        for x, k in enumerate(ks): im.paste(r[v][k], (x * (W + 1), y * (H + 1)))
    im.resize((im.width * 3, im.height * 3), 0).save(SHEET)
fr = [compass(r, i, W, H, S, (11, 10, 15)) for i in range(N)]
for nm, ms in (('', 33), ('-slow', 100)): gif(fr, os.path.join(R, 'docs/media/clips', '%s-monk-%s%s.gif' % (TAG, 'split' if KIND == 'split' else 'feign', nm)), ms)
