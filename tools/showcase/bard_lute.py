"""Films the Bard putting his rapier away and pulling it out, in 8 directions (compass), in the real game: calm, lunge, a song
in the fight, lunge, then calm again. Run: python3 tools/showcase/bard_lute.py <tag> [draft player_dirs.js]"""
import base64, io, os, sys
TAG = sys.argv[1]; DRAFT = sys.argv[2] if len(sys.argv) > 2 else None
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from PIL import Image
from playwright.sync_api import sync_playwright
W, H, S, N = 76, 68, 3, 112
JS = """([W,H,N])=>{const G=__game,P=G.player;simState.busy=true;const out={};inv.equip={weapon:'moonrapier',offhand:'lowbells'};const cv=document.getElementById('cv')||document.querySelector('canvas');
 const D={nw:[-1,-1],n:[0,-1],ne:[1,-1],w:[-1,0],e:[1,0],sw:[-1,1],s:[0,1],se:[1,1]},song=Object.values(ABI).find(a=>a.kind==='song'&&loadout.includes(a.id));
 for(const v in D){const[dx,dy]=D[v],n=Math.hypot(dx,dy);mobs.length=0;parts.length=0;floats.length=0;P.x=372;P.y=330;P.tx=null;P.pose=null;P.p8v=v;P._p8x=null;P._p8set=null;P._p8sh=null;P.fightT=null;P.strumT=0;P.dead=0;P.songs=[];
  const m=G.arenaMob('cskel',7,0,0),r=reachOf(m)-0.5;m.hx=m.x=P.x+dx/n*r;m.hy=m.y=P.y+dy/n*r;m.maxhp=m.hp=9999;m.state='chase';m.threat={p:999,pet:0};P.target=m;
  const c=document.createElement('canvas');c.width=W;c.height=H;const g=c.getContext('2d');g.imageSmoothingEnabled=false;out[v]=[];const log=[];
  for(let i=0;i<N;i++){const go=a=>{P.gcd=0;P.cds={};P.mp=999;cast(a,true)};if(i===14||i===66)go(ABI[loadout[0]]);else if(i===40)go(song);else P.gcd=9;if(i===92)P.fightT=time-9;
   m.atk=99;P.hp=maxHP(P.lvl);time+=1/30;update(1/30);m.x=P.x+dx/n*r;m.y=P.y+dy/n*r;render();const q=p8Pose(null,false);log.push((p8Gear(null).set||'-')+(time-P._p8sh<P8_SHEATH?'s':'.')+(q?q.beat:''));
   g.drawImage(cv,Math.round((Math.round(P.x)-(W>>1)-camX)*S),Math.round((Math.round(P.y)-8-(H>>1)-camY)*S),W*S,H*S,0,0,W,H);out[v].push(c.toDataURL())}
  out[v+'_d']=log.join(' ')}return out}"""
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome'); pg = b.new_page(viewport={'width': 390, 'height': 844}); pg.on('pageerror', lambda e: print('ERR', e))
    if DRAFT: pg.route('**/player_dirs.js*', lambda r: r.fulfill(body=open(DRAFT).read(), content_type='text/javascript'))
    u = 'file://' + R + '/index.html?debug&film'; pg.goto(u); pg.evaluate("localStorage['ashfen-class']=JSON.stringify('bard')"); pg.goto(u + '&level=9&area=crossroads'); pg.wait_for_timeout(1200)
    try: pg.click('text=Play', timeout=1500)
    except Exception: pass
    pg.wait_for_timeout(600); pg.evaluate("()=>__game.enterZone('town')"); pg.wait_for_timeout(4000); r = pg.evaluate(JS, [W, H, N]); b.close()
print(r['se_d'])
src = open(os.path.join(R, 'tools/showcase/dirs_game.py')).read(); ns = {'Image': Image}
a, z = src.index('def gif('), src.index('with sync_playwright'); exec(src[a:z], ns)      # the same compass page and slim gif writer
lut = [min(255, round(255 * (i / 255) ** 0.62)) for i in range(256)] * 3
d = {v: [Image.open(io.BytesIO(base64.b64decode(f.split(',')[1]))).convert('RGB').point(lut) for f in r[v]] for v in r if not v.endswith('_d')}
fr = [ns['compass'](d, i, W, H, S, (11, 10, 15)) for i in range(N)]
for nm, ms in (('sheath', 33), ('sheath-slow', 90)): ns['gif'](fr, os.path.join(R, 'docs/media/clips', '%s-bard-%s.gif' % (TAG, nm)), ms)
s = Image.new('RGB', (W * 10, H * 2))
for j, v in enumerate(('se', 'w')):
    for k, i in enumerate((6, 14, 15, 21, 30, 40, 46, 56, 92, 100)): s.paste(d[v][i], (k * W, j * H))
s.resize((s.width * 2, s.height * 2), 0).save('/tmp/bard_sheath.png')
