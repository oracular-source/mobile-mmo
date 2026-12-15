"""Films a class in 8 directions in the real game, laid out like a compass (north on top), for P8 reviews.
Run: python3 tools/showcase/dirs_game.py <class> <weapon|-> <offhand|-> <version tag> [draft player_dirs.js] [mob]
-> <tag>-<class>-walk.gif, -attack.gif (true speed), -attack-slow.gif. A draft file is swapped in without touching the game."""
import base64, io, os, sys
from PIL import Image
from playwright.sync_api import sync_playwright
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); CLS, WID, OH, TAG = sys.argv[1:5]; WID, OH = WID.strip('-'), OH.strip('-')
DRAFT = sys.argv[5] if len(sys.argv) > 5 and sys.argv[5] != '-' else None; MOB = sys.argv[6] if len(sys.argv) > 6 else 'cskel'
W, H, S, N = 76, 68, 3, 34; w, h, s = 36, 36, 6
WALK = """([cls,wid,oh,W,H])=>{const out={},c=document.createElement('canvas');c.width=W;c.height=H;const g=c.getContext('2d');
 for(const v of P8_KEYS){const im=p8Img(v,{cls:cls,w:wid,oh:oh,ch:'',hd:'',lg:'',fightT:time});out[v]=[im.steps[0],im,im.steps[1],im].map(q=>{g.fillStyle='#7a8a5c';g.fillRect(0,0,W,H);
  const x=W>>1,y=H-7;g.fillStyle='#5c6a44';g.fillRect(x-4,y-1,9,1);g.drawImage(q.c,x-(q.w>>1),y-q.h+(q.by||0)+1);return c.toDataURL()})}return out}"""
FIGHT = """([mob,wid,oh,W,H,N])=>{const G=__game,P=G.player;simState.busy=true;const out={};
 const D={nw:[-1,-1],n:[0,-1],ne:[1,-1],w:[-1,0],e:[1,0],sw:[-1,1],s:[0,1],se:[1,1]};
 inv.equip={weapon:wid||null,offhand:oh||null};P.fightT=time;const cv=document.getElementById('cv')||document.querySelector('canvas');
 for(const v in D){const[dx,dy]=D[v],n=Math.hypot(dx,dy);mobs.length=0;parts.length=0;floats.length=0;
  P.x=372;P.y=330;P.tx=null;P.pose=null;P.cds={};P.gcd=0;P.dead=0;P.p8v=v;P._p8x=null;P.target=null;P.mana=999;
  const m=G.arenaMob(mob,7,0,0),r=reachOf(m)-0.5;m.hx=m.x=P.x+dx/n*r;m.hy=m.y=P.y+dy/n*r;m.maxhp=m.hp=9999;m.state='chase';m.dir=dx>0?-1:1;m.threat={p:999,pet:0};P.target=m;
  const c=document.createElement('canvas');c.width=W;c.height=H;const g=c.getContext('2d');g.imageSmoothingEnabled=false;out[v]=[];const seen=[];
  const tick=()=>{m.atk=99;P.hp=maxHP(P.lvl);time+=1/30;update(1/30);m.x=P.x+dx/n*r;m.y=P.y+dy/n*r;render()};
  for(let i=0;i<10;i++){P.gcd=9;tick()}floats.length=0;
  for(let i=0;i<N;i++){if(i===6){P.gcd=0;P.cds={};cast(ABI[loadout[0]],true)}tick();const q=p8Pose(null,false);if(i>=6)seen.push(q?q.beat:'-');
   g.drawImage(cv,Math.round((Math.round(P.x)-(W>>1)-camX)*S),Math.round((Math.round(P.y)-8-(H>>1)-camY)*S),W*S,H*S,0,0,W,H);out[v].push(c.toDataURL())}
  out[v+'_d']=seen.join('')+' '+P.p8v+' hit '+Math.round(m.maxhp-m.hp)}
 return out}"""
GRID = [['nw', 'n', 'ne'], ['w', None, 'e'], ['sw', 's', 'se']]


def compass(d, i, W, H, S, bg):
    c = Image.new('RGB', (W * 3 + 2, H * 3 + 2), bg)
    for y, r in enumerate(GRID):
        for x, v in enumerate(r):
            if v: c.paste(d[v][i], (x * (W + 1), y * (H + 1)))
    return c.resize((c.width * S, c.height * S), Image.NEAREST)


with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome'); pg = b.new_page(viewport={'width': 390, 'height': 844}); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    if DRAFT: pg.route('**/player_dirs.js*', lambda r: r.fulfill(body=open(DRAFT).read(), content_type='text/javascript'))
    u = 'file://' + R + '/index.html?debug&film'; pg.goto(u); pg.evaluate("c=>localStorage['ashfen-class']=JSON.stringify(c)", CLS)
    pg.goto(u + '&level=9&area=crossroads'); pg.wait_for_timeout(1200)
    try: pg.click('text=Play', timeout=1500)
    except Exception: pass
    pg.wait_for_timeout(800); pg.evaluate("()=>__game.enterZone('town')"); pg.wait_for_timeout(4000)
    a = pg.evaluate(WALK, [CLS, WID, OH, w, h]); r = pg.evaluate(FIGHT, [MOB, WID, OH, W, H, N]); b.close()
print(CLS, {k: v for k, v in r.items() if k.endswith('_d')}, errs)
im = lambda d: {v: [Image.open(io.BytesIO(base64.b64decode(f.split(',')[1]))).convert('RGB') for f in d[v]] for v in d if not v.endswith('_d')}
a, r = im(a), im(r)
lut = [min(255, round(255 * (i / 255) ** 0.62)) for i in range(256)] * 3                    # the room is dark: lifted so dark classes can be judged
r = {v: [f.point(lut) for f in q] for v, q in r.items()}; out = lambda n: os.path.join(R, 'docs/media/clips', '%s-%s-%s.gif' % (TAG, CLS, n))
fr = [compass(a, i, w, h, s, (122, 138, 92)) for i in range(4)]; fr[0].save(out('walk'), save_all=True, append_images=fr[1:], duration=180, loop=0)
fr = [compass(r, i, W, H, S, (11, 10, 15)) for i in range(N)]
for nm, ms in (('attack', 33), ('attack-slow', 110)): fr[0].save(out(nm), save_all=True, append_images=fr[1:], duration=ms, loop=0)
