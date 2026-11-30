"""Clips of the Skeleton King's head-off, bats-out draft (Art card S, Nov 29), filmed in the real game renderer.
Run from the repo root: python3 tools/showcase/film_kinghead.py [clip ...]   (default: all)
Clips: tellrip (the tell and the head rip, bats bursting out), bats (bats out and swooping round you), attack (headless
swings carrying the head, bats out), end1 (bats swarm back in, head goes back on), end2 (bats back in, he fights on
carrying it). In the crypt's throne room, his half-health skeleton call and Bone Throw off, 30 fps stepped by hand so it
plays at true speed, ?film (no names). Each frame cropped round him and you at game pixels, enlarged by a whole number
(nearest pixel), full colour, no dithering. Out: docs/media/clips/v0.270-king-<clip>.gif"""
import asyncio, base64, io, os, sys
from playwright.async_api import async_playwright
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, 'docs/media/clips'); FPS = 30; SCALE = 4
OFF = "boss:0,adds:0,cast:0,callAt:0"
# [ending, start s, end s (None = until the head is back on + tail), let him swing]
CLIPS = {'tellrip': [1, 0, 2.5, 0], 'bats': [1, 1.3, 5.2, 0], 'attack': [2, 2.0, 5.6, 1], 'end1': [1, 4.7, None, 0], 'end2': [2, 4.7, None, 1]}
JS = '''([end,t0,t1,swing])=>{const G=__game,P=G.player;simState.busy=true;seedRng(7);const dt=1/30;
  const m=G.mobs.find(o=>o.type==='boss1');G.mobs.forEach(o=>{if(o!==m)o.dead=true});
  m.def=Object.assign({},TYPES.boss1,{%s});m.hp=m.maxhp=99999;m.casting=null;m.lv=P.lvl;
  const KX=344,KY=150;m.x=m.hx=m.wx=KX;m.y=m.hy=m.wy=KY;m.dir=1;
  P.x=KX+(swing?19:34);P.y=KY+(swing?0:4);P.dir=-1;
  const A=curArea();if(A){AREA_TINT[A.tint]=Object.assign({},AREA_TINT[A.tint],{amb:0.75})}
  floats.length=0;const T=MOB_POSES.boss1.t;let out=[],box=[],started=0;
  const keep=()=>{m.x=KX;m.y=KY;m.dir=1;if(!swing){m.state='idle';m.near=0;m.atk=9;m.swT=0}};
  kingHeadStart(m,end);const tIn=khAllIn(m),stop=t1==null?tIn+(end===1?KING_FX.king.t.on.reduce((a,b)=>a+b,0)+0.5:1.6):t1;
  if(swing){m.state='chase';m.threat={p:999,pet:0};m.atk=1.0}
  for(let e=0;e<stop;e+=dt){P.hp=P.maxhp;P.tx=null;P.target=null;P.auto=false;time+=dt;update(dt);keep();floats.length=0;
    if(e>=t0){render();out.push(document.querySelector('canvas').toDataURL());box.push([(KX-camX)*S,(KY-camY)*S,S])}}
  return {shots:out,box:box}}''' % OFF
async def film(b, name, spec):
    pg = await b.new_page(viewport={'width': 390, 'height': 844}, device_scale_factor=1)
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    await pg.goto('file://' + ROOT + '/index.html?debug&film&level=9&area=crypt'); await pg.wait_for_timeout(1500)
    try: await pg.click('text=Play', timeout=1500)
    except Exception: pass
    await pg.wait_for_timeout(1500)
    r = await pg.evaluate(JS, spec); await pg.close()
    if errs: print('  errors:', errs[-3:])
    W, H = 100, 70; frames = []
    for s, (kx, ky, S) in zip(r['shots'], r['box']):
        im = Image.open(io.BytesIO(base64.b64decode(s.split(',')[1]))).convert('RGB')
        x0 = round(kx / S - 34) * S; y0 = round(ky / S - 54) * S
        g = im.crop((x0, y0, x0 + W * S, y0 + H * S)).resize((W, H), Image.NEAREST)
        frames.append(g.resize((W * SCALE, H * SCALE), Image.NEAREST).quantize(colors=255, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE))
    fn = f'{OUT}/v0.270-king-{name}.gif'
    frames[0].save(fn, save_all=True, append_images=frames[1:], duration=round(1000 / FPS), loop=0, disposal=1)
    print(name, len(frames), 'frames', fn)
async def main(names):
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        for n in names: await film(b, n, CLIPS[n])
        await b.close()
asyncio.run(main(sys.argv[1:] or list(CLIPS)))
