"""Films a caster holding a spell with a cast bar while the enemy circles him (CF1 step 2): he keeps turning with it and the
bolt leaves from the staff's tip. Run: python3 tools/showcase/cast_aim.py <class> <weapon|-> <offhand|-> <ability id> <tag> [draft player_dirs.js]
-> <tag>-<class>-aim.gif (true speed). Prints the direction he faced against the one the enemy was in."""
import base64, io, os, sys
from PIL import Image
from playwright.sync_api import sync_playwright
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); CLS, WID, OH, AB, TAG = sys.argv[1:6]; WID, OH = WID.strip('-'), OH.strip('-')
DRAFT = sys.argv[6] if len(sys.argv) > 6 else None; W, H, S = 130, 120, 4
JS = """([wid,oh,ab,W,H,S])=>{const G=__game,P=G.player;simState.busy=true;inv.equip={};if(wid)inv.equip.weapon=wid;if(oh)inv.equip.offhand=oh;const cv=document.getElementById('cv')||document.querySelector('canvas');
 mobs.length=0;parts.length=0;floats.length=0;P.x=372;P.y=330;P.tx=null;P.pose=null;P.cds={};P.gcd=0;P.dead=0;P.p8v='e';P._p8x=null;P.mana=999;
 const m=G.arenaMob('cskel',7,0,0);m.maxhp=m.hp=99999;m.state='chase';m.threat={p:999,pet:0};P.target=m;let an=0;const out=[],seen=[],place=()=>{const ox=m.x;m.x=m.hx=P.x+Math.cos(an)*44;m.y=m.hy=P.y+Math.sin(an)*36;m.dir=m.x>P.x?-1:1};place();
 const c=document.createElement('canvas');c.width=W;c.height=H;const g=c.getContext('2d');g.imageSmoothingEnabled=false;
 const N=Math.round(30*9);for(let i=0;i<N;i++){an=i/N*Math.PI*2;place();m.atk=99;P.hp=maxHP(P.lvl);P.mp=999;if(!P.cast&&P.gcd<0.05){P.gcd=0}if(!P.cast&&P.gcd<=0){P.cds={};cast(ABI[ab],true)}
  time+=1/30;update(1/30);place();render();const q=p8Pose(null,false);if(P.cast)seen.push((P.p8v===p8Dir(m.x-P.x,m.y-P.y)?'':'!')+P.p8v+(q?q.beat:'-'));
  g.drawImage(cv,Math.round((Math.round(P.x)-(W>>1)-camX)*window.S0()),Math.round((Math.round(P.y)-8-(H>>1)-camY)*window.S0()),W*window.S0(),H*window.S0(),0,0,W,H);out.push(c.toDataURL())}
 return [out,seen.filter((x,i)=>x!==seen[i-1]).join(' '),seen.filter(x=>x[0]==='!').length+' of '+seen.length+' frames a step behind']}"""
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome'); pg = b.new_page(viewport={'width': 390, 'height': 844}); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    if DRAFT: pg.route('**/player_dirs.js*', lambda r: r.fulfill(body=open(DRAFT).read(), content_type='text/javascript'))
    u = 'file://' + R + '/index.html?debug&film'; pg.goto(u); pg.evaluate("c=>localStorage['ashfen-class']=JSON.stringify(c)", CLS)
    pg.goto(u + '&level=9&area=crossroads'); pg.wait_for_timeout(1200)
    try: pg.click('text=Play', timeout=1500)
    except Exception: pass
    pg.wait_for_timeout(800); pg.evaluate("()=>__game.enterZone('town')"); pg.wait_for_timeout(4000); pg.evaluate("()=>{window.S0=()=>S}")
    fr, seen, n = pg.evaluate(JS, [WID, OH, AB, W, H, S]); b.close()
print(seen); print(n, errs)
lut = [min(255, round(255 * (i / 255) ** 0.62)) for i in range(256)] * 3
fr = [Image.open(io.BytesIO(base64.b64decode(f.split(',')[1]))).convert('RGB').point(lut).resize((W * S, H * S), Image.NEAREST) for f in fr]
k = fr[::40]; t = Image.new('RGB', (k[0].width, k[0].height * len(k)))
for i, f in enumerate(k): t.paste(f, (0, i * f.height))
pal = t.quantize(255, method=Image.Quantize.MAXCOVERAGE, dither=Image.Dither.NONE); q = [f.quantize(palette=pal, dither=Image.Dither.NONE) for f in fr]
out = os.path.join(R, 'docs/media/clips', '%s-%s-aim.gif' % (TAG, CLS)); q[0].save(out, save_all=True, append_images=q[1:], duration=33, loop=0); print(out, os.path.getsize(out) // 1024, 'KB')
