"""Films Brother Malrec's in-game clips (Art 2, v0.303) from the scenes in film.py and writes GIFs cropped at native game
pixels, enlarged x SCALE by whole pixels (nearest), full colour (255, no dithering), at true speed (30 fps).
Run from the repo root: python3 tools/showcase/malrec_gifs.py [scene ...]   (default: every malrec scene below)
Out: docs/media/clips/v0.303-malrec-<name>.gif"""
import asyncio, base64, io, os, sys
from playwright.async_api import async_playwright
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
src = open(os.path.join(ROOT, 'tools/showcase/film.py')).read().split('async def main')[0]
ns = {'__file__': os.path.join(ROOT, 'tools/showcase/film.py')}; exec(src, ns)
SETUP, AREA = ns['SETUP'], ns['AREA']
SCALE = int(os.environ.get('SCALE', 4))  # the heap clip is long: SCALE=3 keeps it small
# scene: (output name, crop w, h in game pixels, crop centre offset from W.focus)
CLIPS = {'malrecwalk': ('idle-walk', 124, 64, (0, 0)), 'malrecswing': ('swing', 90, 64, (0, 0)),
         'malrecbolt': ('ashbolt', 124, 64, (4, 0)), 'malrecrite': ('rite', 100, 64, (0, 0)),
         'candlewake': ('candlewake', 190, 120, (20, 10)), 'malrecheap': ('death-heap', 120, 90, (0, 0))}
JS = '''([setup])=>{const G=__game,P=G.player,W={};simState.busy=true;eval(setup);const dt=1/30,out=[],foc=[];
  const F=()=>{const f=W.focus||P;return [f.x-camX,f.y-camY]};
  for(let i=0;i<(W.pre||0);i++){if(W.god)P.hp=P.maxhp;time+=dt;update(dt)}floats.length=0;
  for(let i=0;i<W.n;i++){if(W.god)P.hp=P.maxhp;if(i===W.at&&W.act)W.act();time+=dt;update(dt);render();out.push(document.querySelector('canvas').toDataURL());foc.push(F())}
  return {shots:out,foc:foc,S:S}}'''
async def film(scene):
    name, w, h, (ox, oy) = CLIPS[scene]
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg = await b.new_page(viewport={'width': 390, 'height': 844}, device_scale_factor=1)
        errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto('file://' + ROOT + '/index.html?debug&film&level=9&area=' + AREA.get(scene, 'crypt'))
        await pg.wait_for_timeout(1500)
        try: await pg.click('text=Play', timeout=1500)
        except Exception: pass
        await pg.wait_for_timeout(1500)
        setup = SETUP[scene].replace('W.focus=m;', 'W.focus={x:m.x,y:m.y-10};')
        if 'W.focus' not in setup: setup += 'W.focus={x:m.x+20,y:m.y-10};'
        r = await pg.evaluate(JS, [setup]); await b.close()
    S = r['S']; frames = []
    fx, fy = r['foc'][0]  # a fixed camera window, from the first frame (camera holds still while simState.busy)
    for s, (cx, cy) in zip(r['shots'], r['foc']):
        im = Image.open(io.BytesIO(base64.b64decode(s.split(',')[1]))).convert('RGB')
        x0 = round(cx + ox - w / 2) * S; y0 = round(cy + oy - h / 2) * S
        g = im.crop((x0, y0, x0 + w * S, y0 + h * S)).resize((w, h), Image.NEAREST)
        frames.append(g.resize((w * SCALE, h * SCALE), Image.NEAREST))
    pal = [f.quantize(colors=255, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE) for f in frames]
    out = os.path.join(ROOT, 'docs/media/clips/v0.303-malrec-%s.gif' % name)
    pal[0].save(out, save_all=True, append_images=pal[1:], duration=round(1000 / 30), loop=0, disposal=1)
    print(scene, '->', out, len(frames), 'frames, S', S, 'errors', errs)
for sc in (sys.argv[1:] or list(CLIPS)): asyncio.run(film(sc))
