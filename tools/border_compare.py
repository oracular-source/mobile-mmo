"""Joined borders (ED1): draws the same spots from both maps and compares them pixel by pixel, on a phone view.
  python3 tools/border_compare.py <out folder> [gate|wolf|...]   -> <name>-<n>-a.png (first map), -b.png (second map), -diff.png, and % different
Monsters, people, fog and moving light are left out; what's left is ground, trees, props and light, which must be the same."""
import asyncio, base64, io, os, sys
from PIL import Image, ImageChops
from playwright.async_api import async_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# name: (zone A, zone B, tile offset A -> B, spots in A's tiles)
B = {'gate': ('cross', 'town', (-5, -42), [(26, 36), (26, 41), (26, 43), (22, 43.5), (26, 47)]),
     'wolf': ('wolf', 'gy', (14, -40), [(17, 36), (17, 40), (17, 42), (15, 43.2), (17, 46)]),
     'cw': ('cross', 'wolf', (31, 45), [(26, 1), (26, 4), (6, 2)]),
     'cg': ('cross', 'gy', (45, 5), [(1, 30), (3, 31), (1, 6), (4, 37)]), 'wc': ('wolf', 'chapel', (-12, 37), [(40, 1), (40, 4)])}
JS = '''([z,x,y])=>{const G=__game,P=G.player;simState.busy=true;if(zoneId!==z)G.enterZone(z);P.x=x*16;P.y=y*16;P.tx=null;mobs.length=0;
 const A=curArea(),keep=drawAreaFog;for(const k in AREAS)if(AREAS[k].herd)AREAS[k].herd.mobs=[];time=1000;A.folkPast=[];
 A.trees.forEach(t=>{t.a=1});for(const k in AREAS){const B=AREAS[k];(B.crit||[]).forEach(c=>{c.x=c.hx;c.y=c.hy;c.st='sit';c.t=0;c.dir=1})}drawAreaFog=()=>{};player.god=1;const dp=P.dead;render();drawAreaFog=keep;
 const cv=document.querySelector('canvas');return [cv.toDataURL(),A.joins.map(j=>j.to+':'+j.on).join(' '),camX,camY]}'''
async def main(out, only):
    os.makedirs(out, exist_ok=True)
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg = await b.new_page(viewport={'width': 390, 'height': 844}, device_scale_factor=2); er = []
        pg.on('pageerror', lambda e: er.append(str(e)))
        await pg.goto('file://' + ROOT + '/index.html?debug&film&level=9&area=crossroads'); await pg.wait_for_timeout(1500)
        try: await pg.click('text=Play', timeout=1500)
        except Exception: pass
        await pg.evaluate("()=>{['crossroads','town1','wolfwood','graveyard','chapel'].forEach(buildArea)}"); await pg.wait_for_timeout(500)
        for n, (za, zb, (dx, dy), spots) in B.items():
            if only and n not in only: continue
            for i, (x, y) in enumerate(spots):
                ims = []
                for z, px, py in ((za, x, y), (zb, x + dx, y + dy)):
                    u, j, cx, cy = await pg.evaluate(JS, [z, px, py]); im = Image.open(io.BytesIO(base64.b64decode(u.split(',')[1]))).convert('RGB'); ims.append(im)
                    im.save(f"{out}/{n}-{i}-{'ab'[len(ims)-1]}.png")
                d = ImageChops.difference(*ims).convert('L').point(lambda v: 255 if v > 12 else 0); d.save(f'{out}/{n}-{i}-diff.png')
                h = d.histogram(); print(n, i, (x, y), f'{100*h[255]/sum(h):.2f}% differs', d.getbbox(), d.size, j)
        print('errors', er); await b.close()
asyncio.run(main(sys.argv[1], sys.argv[2:]))
