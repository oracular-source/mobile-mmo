"""Clips of the Skeleton King's real head-off fight (v0.278, Art card K), filmed in the real game renderer with the real rules.
Run from the repo root: python3 tools/showcase/film_kinghead.py [clip ...]   (default: all)
Clips: full (solo: he drops under half health, the tell, the rip, 3 bats pour out and swoop round you, he fights on
headless holding his head up high, you pick the bats off one by one), group2 (the same start with 2 players in the area:
4 bats), deathbats (he dies with bats still out: they fly back into his neck, head back on, he falls), deathclean (every
bat already dead: head back on, he falls). In the crypt's throne room, Bone Throw held back so the clip shows the move,
30 fps stepped by hand so it plays at true speed, ?film (no names). Each frame cropped round him and you at game pixels,
enlarged by a whole number (nearest pixel), full colour, no dithering. Out: docs/media/clips/v0.278-king-<clip>.gif"""
import asyncio, base64, io, os, sys
from playwright.async_api import async_playwright
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, 'docs/media/clips'); FPS = 30; SCALE = 4
# [players in the area, seconds filmed, what happens]
CLIPS = {'full': [1, 8.0, 'full'], 'group2': [2, 4.2, 'start'], 'deathbats': [1, 3.4, 'deathbats'], 'deathclean': [1, 3.0, 'deathclean']}
JS = '''([party,dur,kind])=>{const G=__game,P=G.player;simState.busy=true;seedRng(7);const dt=1/30;
  const m=G.mobs.find(o=>o.type==='boss1');G.mobs.forEach(o=>{if(o!==m)o.dead=true});partyN=party;
  m.lv=P.lvl;m.hp=Math.floor(m.maxhp/2)+30;m.casting=null;m.bolt=999;
  const KX=344,KY=150;m.x=m.hx=m.wx=KX;m.y=m.hy=m.wy=KY;m.dir=1;
  P.x=KX+20;P.y=KY+2;P.dir=-1;
  const A=curArea();if(A){AREA_TINT[A.tint]=Object.assign({},AREA_TINT[A.tint],{amb:0.75})}
  floats.length=0;engage(m);m.atk=1.5;let out=[],box=[];
  const step=(shoot)=>{G.mobs.forEach(o=>{if(o!==m&&o.type!=='kbat')o.dead=true}); // no group extras wandering in
    P.hp=P.maxhp;P.tx=null;P.auto=false;m.bolt=999;time+=dt;update(dt);floats.length=0;
    if(shoot){render();out.push(document.querySelector('canvas').toDataURL());box.push([(KX-camX)*S,(KY-camY)*S,S])}};
  const bats=()=>G.mobs.filter(o=>o.type==='kbat'&&!o.dead);
  if(kind==='deathbats'||kind==='deathclean'){m.hp=Math.floor(m.maxhp/2)-1;for(let e=0;e<5;e+=dt)step(false); // already headless, bats out
    if(kind==='deathclean'){bats().forEach(b=>hitMob(b,999,'direct','Test'));for(let e=0;e<1.2;e+=dt)step(false)}
    for(let e=0;e<0.3;e+=dt)step(true);hitMob(m,99999,'direct','Test');for(let e=0;e<dur;e+=dt)step(true);return {shots:out,box:box}}
  // full / start: a hit takes him under half health at 0.4 s; in 'full' you pick off a bat every 0.7 s once they're all out
  let next=3.2;for(let e=0;e<dur;e+=dt){if(Math.abs(e-0.4)<dt/2)hitMob(m,40,'direct','Test');
    if(kind==='full'&&e>=next&&m.kh&&m.kh.out){const b=bats().sort((a,c)=>dist(a,P)-dist(c,P))[0];if(b){P.target=b;hitMob(b,999,'direct','Test')}next+=1.1}
    step(true)}
  return {shots:out,box:box}}'''
async def film(b, name, spec):
    pg = await b.new_page(viewport={'width': 390, 'height': 844}, device_scale_factor=1)
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    await pg.goto('file://' + ROOT + '/index.html?debug&film&level=9&area=crypt'); await pg.wait_for_timeout(1500)
    try: await pg.click('text=Play', timeout=1500)
    except Exception: pass
    await pg.wait_for_timeout(1500)
    r = await pg.evaluate(JS, spec); await pg.close()
    if errs: print('  errors:', errs[-3:])
    W, H = 110, 76; frames = []
    for s, (kx, ky, S) in zip(r['shots'], r['box']):
        im = Image.open(io.BytesIO(base64.b64decode(s.split(',')[1]))).convert('RGB')
        x0 = round(kx / S - 40) * S; y0 = round(ky / S - 56) * S
        g = im.crop((x0, y0, x0 + W * S, y0 + H * S)).resize((W, H), Image.NEAREST)
        frames.append(g.resize((W * SCALE, H * SCALE), Image.NEAREST).quantize(colors=255, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE))
    fn = f"{OUT}/{os.environ.get('VER', 'v0.278')}-king-{name}.gif"  # VER=v0.285 for a new round
    frames[0].save(fn, save_all=True, append_images=frames[1:], duration=round(1000 / FPS), loop=0, disposal=1)
    print(name, len(frames), 'frames', fn, os.path.getsize(fn) // 1024, 'KB')
async def main(names):
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        for n in names: await film(b, n, CLIPS[n])
        await b.close()
asyncio.run(main(sys.argv[1:] or list(CLIPS)))
