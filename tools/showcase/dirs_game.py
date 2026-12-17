"""Films a class in 8 directions in the real game, for P8 reviews: two big cards a row (owner, Dec 16: the old 3x3 compass was
too small on a phone), each cropped close round him and his enemy. Rows: w e, nw ne, sw se, n s.
Run: python3 tools/showcase/dirs_game.py <class> <weapon|-> <offhand|-> <version tag> [draft player_dirs.js] [mob]
-> <tag>-<class>-walk.gif, -attack.gif (true speed), -attack-slow.gif. A draft file is swapped in without touching the game."""
import base64, io, os, sys
from PIL import Image
from playwright.sync_api import sync_playwright
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); CLS, WID, OH, TAG = sys.argv[1:5]; WID, OH = WID.strip('-'), OH.strip('-')
DRAFT = sys.argv[5] if len(sys.argv) > 5 and sys.argv[5] != '-' else None; MOB = sys.argv[6] if len(sys.argv) > 6 else 'cskel'
FAR, CASTS = int(os.environ.get('FAR', 0)), int(os.environ.get('CASTS', 1)); CALM = int(os.environ.get('CALM', 0))   # FAR: enemy this many px away (archers); CASTS: attacks in a row (combos); CALM: the Bard's lute walk only; SPELL: cast this ability id instead of the main attack (env); SONGS=smend,dirge: songs already playing (Crescendo needs one); PET: the class's first pet stands this many px away toward the enemy before each cast (Detonate needs one); EVERY: frames between casts (28), longer for an effect that stays
W, H = (int(x) for x in os.environ.get('BOX', '78x70' if FAR else '58x52').split('x')); N = int(os.environ.get('N', 34 if FAR else 6 + 28 * CASTS)); S = max(4, 700 // (2 * W)); w, h, s = 36, 36, 8   # BOX=84x80: a wider crop (area effects); N: frames filmed. Misses are off while filming (a leap that misses stays put)
WALK = """([cls,wid,oh,W,H])=>{const out={},c=document.createElement('canvas');c.width=W;c.height=H;const g=c.getContext('2d');
 for(const v of P8_KEYS){const im=p8Img(v,{cls:cls,w:wid,oh:oh,ch:'',hd:'',lg:'',fightT:window.CALM?null:time});out[v]=[im.steps[0],im,im.steps[1],im].map(q=>{g.fillStyle='#7a8a5c';g.fillRect(0,0,W,H);
  const x=W>>1,y=H-7;g.fillStyle='#5c6a44';g.fillRect(x-4,y-1,9,1);g.drawImage(q.c,x-(q.w>>1),y-q.h+(q.by||0)+1);return c.toDataURL()})}return out}"""
FIGHT = """([mob,wid,oh,W,H,N,FAR])=>{const G=__game,P=G.player;simState.busy=true;resistChance=()=>0;const out={};
 const D={nw:[-1,-1],n:[0,-1],ne:[1,-1],w:[-1,0],e:[1,0],sw:[-1,1],s:[0,1],se:[1,1]};
 inv.equip={};if(wid)inv.equip.weapon=wid;if(oh)inv.equip.offhand=oh;P.fightT=time;const cv=document.getElementById('cv')||document.querySelector('canvas');
 for(const v in D){const[dx,dy]=D[v],n=Math.hypot(dx,dy);mobs.length=0;parts.length=0;floats.length=0;
  if(window.PLVL)P.lvl=window.PLVL;P.x=312;P.y=146;P.tx=null;P.pose=null;P.cds={};P.gcd=0;P.dead=0;P.p8v=v;P._p8x=null;P.target=null;P.cast=null;P.mp=999;P.dir=dx<0?-1:1;P.songs=(window.SONGS||'').split(',').filter(Boolean);
  const m=G.arenaMob(mob,7,0,0),r=FAR||reachOf(m)-0.5;m.hx=m.x=P.x+dx/n*r;m.hy=m.y=P.y+dy/n*r;m.maxhp=m.hp=9999;m.state='chase';m.dir=dx>0?-1:1;m.threat={p:999,pet:0};P.target=m;
  const more=[];for(let k=1;k<=(window.MORE||0);k++){const an=Math.atan2(dy,dx)+k*Math.PI*2/(window.MORE+1),o=G.arenaMob(mob,7,0,0);o.ox=Math.cos(an)*22;o.oy=Math.sin(an)*20;o.maxhp=o.hp=9999;o.state='chase';o.dir=o.ox>0?-1:1;o.threat={p:999,pet:0};more.push(o)}const hold=()=>more.forEach(o=>{o.atk=99;o.hx=o.x=P.x+o.ox;o.hy=o.y=P.y+o.oy});hold();
  const c=document.createElement('canvas');c.width=W;c.height=H;const g=c.getContext('2d');g.imageSmoothingEnabled=false;out[v]=[];const seen=[],mx=dx/n*r/2,my=dy/n*r/2;let leap=null;const X0=P.x,Y0=P.y; // leap: a dash skill or a hop back travels to an enemy that stays put, filmed from where he started
  const blk=(ABI[window.SPELL]||{}).kind==='blink'&&!ABI[window.SPELL].back,cx=blk?dx/n*24:mx,cy=blk?dy/n*24:my;const tick=()=>{m.atk=99;if(window.QUIET&&pet)pet.atk=99;P.hp=maxHP(P.lvl);time+=1/30;update(1/30);hold();if(leap){m.x=leap[0];m.y=leap[1]}else{m.x=P.x+dx/n*r;m.y=P.y+dy/n*r}if(window.QUIET)floats.length=0;render()};
  for(let i=0;i<10;i++){P.gcd=9;tick()}floats.length=0;
  for(let i=0;i<N;i++){if(i>=6&&(i-6)%(window.EVERY||28)===0){P.gcd=0;P.cds={};{const A0=ABI[window.SPELL||loadout[0]];if(A0.kind==='blink'&&!A0.back){leap=[P.x-dx/n*r,P.y-dy/n*r];m.x=leap[0];m.y=leap[1];m.dir=-m.dir;P.fx=dx/n||1e-9;P.fy=dy/n} /* a blink: he faces away and the enemy is left behind; the crop covers both ends */if(window.SET)Object.assign(A0,window.SET);if(A0.dash||A0.back)leap=[m.x,m.y];if(window.PET){raisePet(AB.find(b=>b.kind==='pet').pet);pet.x=P.x+dx/n*window.PET;pet.y=P.y+dy/n*window.PET;parts.length=0}cast(A0,true)}}if(window.HITS&&i>30&&(i-30)%window.HITS===0)shieldDmg(9);tick();const q=p8Pose(null,false);if(i>=6)seen.push(q?q.beat:'-');
   g.drawImage(cv,Math.round((Math.round((leap?X0:P.x)+cx)-(W>>1)-camX)*S),Math.round((Math.round((leap?Y0:P.y)+cy)-10-(H>>1)-camY)*S),W*S,H*S,0,0,W,H);out[v].push(c.toDataURL())}
  out[v+'_d']=seen.join('')+' '+P.p8v+' hit '+Math.round(m.maxhp-m.hp)}
 return out}"""
def gif(fr, path, ms):
    # every clip colour kept, small bright ones too (a red mask went brown with the default palette)
    # one palette for the whole clip, so only what moves is stored (5 MB clips became a tenth of that)
    k = fr[::max(1, len(fr) // 8)]; t = Image.new('RGB', (fr[0].width, fr[0].height * len(k)))
    for i, f in enumerate(k): t.paste(f, (0, i * f.height))
    pal = t.quantize(255, method=Image.Quantize.MAXCOVERAGE, dither=Image.Dither.NONE); q = [f.quantize(palette=pal, dither=Image.Dither.NONE) for f in fr]
    q[0].save(path, save_all=True, append_images=q[1:], duration=ms, loop=0)


GRID = [['w', 'e'], ['nw', 'ne'], ['sw', 'se'], ['n', 's']]


def compass(d, i, W, H, S, bg):
    c = Image.new('RGB', (W * 2 + 1, H * 4 + 3), bg)
    for y, r in enumerate(GRID):
        for x, v in enumerate(r):
            if v: c.paste(d[v][i], (x * (W + 1), y * (H + 1)))
    return c.resize((c.width * S, c.height * S), Image.NEAREST)


with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome'); pg = b.new_page(viewport={'width': 390, 'height': 844}); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    if DRAFT: pg.route('**/player_dirs.js*', lambda r: r.fulfill(body=open(DRAFT).read(), content_type='text/javascript'))
    u = 'file://' + R + '/index.html?debug&film'; pg.goto(u); pg.evaluate("c=>localStorage['ashfen-class']=JSON.stringify(c)", CLS)
    pg.goto(u + '&level=' + os.environ.get('LVL', '9') + '&area=crossroads'); pg.wait_for_timeout(1200)
    if os.environ.get('PLVL'): pg.evaluate('n=>{window.PLVL=n}', int(os.environ['PLVL']))   # a level past the cap, to see how a look grows
    try: pg.click('text=Play', timeout=1500)
    except Exception: pass
    pg.wait_for_timeout(800); pg.evaluate("()=>__game.enterZone('town')"); pg.wait_for_timeout(4000)
    if os.environ.get('HITS'): pg.evaluate('n=>{window.HITS=n}', int(os.environ['HITS']))   # HITS=25: from frame 30 the enemy hits him every 25 frames (Bone Shield loses a bone each time)
    if os.environ.get('QUIET'): pg.evaluate('()=>{window.QUIET=1}')   # QUIET=1: no floating words, and a filmed pet only stands by
    pg.evaluate('n=>{window.MORE=n}', int(os.environ.get('MORE', 0)))   # MORE=2: that many extra enemies round him (area spells)
    pg.evaluate('([c,s])=>{window.CALM=c;window.SPELL=s[0];window.SET=s[1]?JSON.parse(s[1]):null;window.SONGS=s[2];window.PET=s[3];window.EVERY=s[4]}', [CALM, [os.environ.get('SPELL', ''), os.environ.get('SET', ''), os.environ.get('SONGS', ''), int(os.environ.get('PET', 0)), int(os.environ.get('EVERY', 0))]]); a = pg.evaluate(WALK, [CLS, WID, OH, w, h]); r = pg.evaluate(FIGHT, [MOB, WID, OH, W, H, N, FAR]); b.close()
print(CLS, {k: v for k, v in r.items() if k.endswith('_d')}, errs)
im = lambda d: {v: [Image.open(io.BytesIO(base64.b64decode(f.split(',')[1]))).convert('RGB') for f in d[v]] for v in d if not v.endswith('_d')}
a, r = im(a), im(r)
lut = [min(255, round(255 * (i / 255) ** 0.62)) for i in range(256)] * 3                    # the room is dark: lifted so dark classes can be judged
r = {v: [f.point(lut) for f in q] for v, q in r.items()}; out = lambda n: os.path.join(R, 'docs/media/clips', '%s-%s-%s.gif' % (TAG, CLS, n))
fr = [compass(a, i, w, h, s, (122, 138, 92)) for i in range(4)]; gif(fr, out('calm' if CALM else 'walk'), 180)
if CALM: sys.exit()
fr = [compass(r, i, W, H, S, (11, 10, 15)) for i in range(N)]
for nm, ms in (('attack', 33), ('attack-slow', 110)): gif(fr, out(nm), ms)
