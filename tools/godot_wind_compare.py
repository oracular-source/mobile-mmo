#!/usr/bin/env python3
"""The wind side by side: the web game above, Godot below, the same spot of each area at the same moments of the same gust, true light.
  python3 tools/godot_wind_compare.py --out /tmp/wind [--only wolfwood] [--clip]
Also says how many pixels differ, still and in the gust, and Godot's draw calls. --clip: a GIF of a gust over the crossroads.
The Godot half is godot/screen/tests/wind_shots.tscn."""
import argparse, io, json, os, subprocess, sys
from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import godot_export_area as area
from godot_export_wind import AREAS
from godot_fx_compare import STEP

area.PORT = 8784
ZOOM, FRAMES = 4, [1, 70, 90, 115, 140]                    # 1/60 s after the gust sets off, just west of the screen
SPOT = """()=>{simState.busy=true;const A=curArea(),c=[];for(let y=14;y<A.h-14;y+=2)for(let x=8;x<A.w-8;x+=2){if(A.map[y][x]!==0)continue;const X=x*16,Y=y*16;
  c.push([A.trees.filter(e=>Math.abs((e.b[0]+e.b[2])/2-X)<80&&Math.abs((e.b[1]+e.b[3])/2-Y)<90&&(e.tree.t2||e.bush||e.tree.shrub)).length,X,Y])}
  c.sort((a,b)=>b[0]-a[0]);simState.busy=false;return c[0].slice(1)}"""
STAND = """q=>{Math.random=()=>0.5;mobs.length=0;player.x=q.at[0];player.y=q.at[1];player.tx=null;player.target=null;settings.tutorial=false;floatText=()=>{};
  window.spawn=()=>null;document.querySelectorAll('body *').forEach(e=>{if(e.tagName!=='CANVAS'&&!e.querySelector('canvas#c')&&e.id!=='view'&&!e.contains(cv))e.style.visibility='hidden'})}"""


def web(ids, out):
    srv, scenes, errors = area.serve(), {}, []
    try:
        with sync_playwright() as p:
            b = p.chromium.launch(executable_path=area.CHROME)
            for id in ids:
                pg = b.new_page(viewport={'width': 720, 'height': 1280})
                pg.set_default_timeout(120000)
                pg.on('pageerror', lambda e: errors.append(str(e)))
                pg.add_init_script("try{localStorage.setItem('ashfen-class','\"warrior\"')}catch(e){}" + STEP)
                pg.goto('http://127.0.0.1:%d/index.html?debug&film&area=%s' % (area.PORT, id), wait_until='load')
                pg.wait_for_function('window.__game')
                pg.evaluate('startGame()')
                for i in range(400):
                    pg.evaluate('__step(20)')
                    if pg.evaluate(area.WAIT_JS, id):
                        break
                pg.evaluate('n=>{zoomTo(n);zoomEase=null;zoomLive(n)}', ZOOM)
                at = pg.evaluate(SPOT)
                q = scenes[id] = {'area': id, 'at': at, 'from': at[0] - 130}
                pg.evaluate(STAND, q)
                pg.evaluate('__step(60)')
                pg.evaluate('()=>{mobs.length=0;windReset(curArea());windS.next=time+8;windS.loose=time+99}')
                pg.evaluate('__step(400)')                  # it paints the frames ahead of the gust
                pg.evaluate('x=>{mobs.length=0;windStart(1);windS.g.x0=x;windS.g.left=0}', q['from'])
                n = 0
                for f in FRAMES:
                    pg.evaluate('n=>__step(n)', f - n)
                    n = f
                    im = Image.open(io.BytesIO(pg.screenshot())).convert('RGB')
                    x, y = pg.evaluate('()=>[Math.round((player.x-camX)*S/dpr),Math.round((player.y-camY)*S/dpr)]')
                    im.crop((x - 360, y - 500, x + 360, y + 400)).save(os.path.join(out, 'web_%s_%d.png' % (id, f)))
                pg.close()
            b.close()
    finally:
        srv.shutdown()
    print('page errors:', errors[:5]) if errors else None
    return scenes


def differ(a, b):
    """Share of game pixels clearly unlike, in percent."""
    d = ImageChops.difference(a, b).convert('L').resize((a.width // ZOOM, a.height // ZOOM), Image.NEAREST)
    return 100.0 * sum(d.histogram()[24:]) / (d.width * d.height)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', default='/tmp/wind')
    ap.add_argument('--only', default='')
    ap.add_argument('--clip', action='store_true')
    ap.add_argument('--again', action='store_true', help='keep the web pictures of the last run, film only Godot')
    a = ap.parse_args()
    ids = [i for i in AREAS if not a.only or i in a.only.split(',')]
    os.makedirs(a.out, exist_ok=True)
    old = os.path.join(a.out, 'scenes.json')
    job = {'zoom': ZOOM, 'frames': FRAMES, 'scenes': json.load(open(old))['scenes'] if a.again else web(ids, a.out)}
    if a.clip:
        job['clip'] = {'area': 'crossroads', 'at': job['scenes'].get('crossroads', {'at': [420, 560]})['at'], 'zoom': 3, 'shots': 60, 'every': 4}
    json.dump(job, open(os.path.join(a.out, 'scenes.json'), 'w'))
    subprocess.run(['timeout', '280', 'xvfb-run', '-a', '-s', '-screen 0 720x1280x24', 'godot', '--path', os.path.join(area.ROOT, 'godot'), '--fixed-fps', '60',
                    '--rendering-driver', 'opengl3', 'res://screen/tests/wind_shots.tscn', '--', '--out', a.out], check=False)
    at = lambda who, id, f: Image.open(os.path.join(a.out, '%s_%s_%s.png' % (who, id, f)))
    for id in ids:
        sheet = Image.new('RGB', (726 * len(FRAMES) - 6, 1806), (200, 40, 40))
        for i, f in enumerate(FRAMES):
            sheet.paste(at('web', id, f), (i * 726, 0))
            sheet.paste(at('godot', id, f), (i * 726, 906))
        sheet.save(os.path.join(a.out, id + '.png'))
        print(id, 'pixels unlike the web, %:', [round(differ(at('web', id, f), at('godot', id, f)), 1) for f in FRAMES],
              '| Godot against itself, still / in the gust / after:', [round(differ(at('godot', id, 1), at('godot', id, f)), 1) for f in (1, 90, 'after')])
    if a.clip:
        ims = [Image.open(os.path.join(a.out, 'clip_%03d.png' % i)) for i in range(60)]
        ims = [im.quantize(256, method=Image.Quantize.MAXCOVERAGE, dither=Image.Dither.NONE) for im in ims]
        ims[0].save(os.path.join(a.out, 'gust.gif'), save_all=True, append_images=ims[1:], duration=70, loop=0)


if __name__ == '__main__':
    main()
