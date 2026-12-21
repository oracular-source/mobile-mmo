"""Clean crops of one spot of an area from the real game (no HUD, hero moved out of the way), for before/after art reviews.
Run from the repo root:
  python3 tools/prop_crop.py crossroads out/crops/shell 38,10,47,17 --hero 33,16 [--scale 3] [--hide-hero]
Box is in tiles (x0,y0,x1,y1, inclusive). Saves <out>.png at whole-number scale with nearest-pixel resizing.
Prints any JavaScript errors it saw."""
import asyncio, os, sys, argparse
from playwright.async_api import async_playwright
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

async def main(a):
    x0, y0, x1, y1 = [float(v) for v in a.box.split(',')]
    hx, hy = [float(v) for v in a.hero.split(',')]
    os.makedirs(os.path.dirname(a.out) or '.', exist_ok=True)
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=os.environ.get("CHROME") or None)
        pg = await b.new_page(viewport={'width': 900, 'height': 900}, device_scale_factor=1)
        errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto('file://' + ROOT + '/index.html?debug&film&area=' + a.area + a.url)
        await pg.wait_for_timeout(1500)
        try: await pg.click('text=Play', timeout=1500)
        except Exception: pass
        await pg.wait_for_timeout(1200)
        await pg.evaluate('([x,y,hide])=>{const P=__game.player;P.x=x*16+8;P.y=y*16+12;P.tx=null;__game.mobs.length=0;'
                          ''
                          'document.querySelectorAll("body *").forEach(e=>e.style.visibility="hidden");document.getElementById("c").style.visibility="visible"}',
                          [hx, hy, a.hide_hero])
        await pg.wait_for_timeout(1200)
        info = await pg.evaluate('()=>{const c=document.getElementById("c");const r=c.getBoundingClientRect();'
                                 'return {camX:camX,camY:camY,S:S,l:r.left,t:r.top,cw:c.width,rw:r.width}}')
        k = info['rw'] / info['cw'] * info['S']  # css px per game px
        def sx(wx): return info['l'] + (wx - info['camX']) * k
        def sy(wy): return info['t'] + (wy - info['camY']) * k
        L, T = sx(x0 * 16), sy(y0 * 16); R, B = sx((x1 + 1) * 16), sy((y1 + 1) * 16)
        tmp = a.out + '.full.png'
        await pg.screenshot(path=tmp)
        im = Image.open(tmp).convert('RGB').crop((round(L), round(T), round(R), round(B)))
        gw, gh = round((x1 - x0 + 1) * 16), round((y1 - y0 + 1) * 16)
        im = im.resize((gw, gh), Image.NEAREST)  # back to true game pixels
        im = im.resize((gw * a.scale, gh * a.scale), Image.NEAREST)
        im.save(a.out + '.png'); os.remove(tmp)
        print('saved', a.out + '.png', 'errors:', errs)
        await b.close()

if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('area'); ap.add_argument('out'); ap.add_argument('box')
    ap.add_argument('--hero', required=True); ap.add_argument('--scale', type=int, default=3)
    ap.add_argument('--url', default='')  # extra URL switches, e.g. "&crypt3=C&cryptprops=1"
    ap.add_argument('--hide-hero', action='store_true')  # unused (kept for old calls): put --hero outside the box instead
    asyncio.run(main(ap.parse_args()))
