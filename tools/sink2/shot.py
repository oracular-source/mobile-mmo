"""SINK2: real in-game shots (true light, HUD hidden) of Gnawbone's sinkhole and the crossroads signpost.
python3 tools/sink2/shot.py out/dir today|A   -> sink-*.png, sign-*.png at 4x game pixels (one shot = one crop, no resizing)."""
import asyncio, os, sys
from playwright.async_api import async_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
S = 4
# name: (hero x, hero y, crop centre x, crop centre y, crop w, crop h) in game px
SPOTS = {'sink': (618, 402, 656, 372, 200, 150), 'lip': (612, 372, 656, 372, 200, 150), 'behind': (656, 351, 656, 372, 200, 150), 'sign': (456, 482, 441, 462, 180, 130)}
async def main(out, take):
    os.makedirs(out, exist_ok=True)
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=os.environ.get('CHROME') or None)
        pg = await b.new_page(viewport={'width': 1280, 'height': 1000}, device_scale_factor=1)
        errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto('file://' + ROOT + '/index.html?debug' + ('' if take == 'today' else '&sink2=' + take))
        await pg.wait_for_timeout(1500)
        try: await pg.click('text=Play', timeout=1500)
        except Exception: pass
        await pg.wait_for_timeout(1000)
        await pg.add_style_tag(content='#view>*:not(#c){visibility:hidden!important} #app>*:not(#view){display:none!important}')
        await pg.evaluate("__game.enterZone(ZONE_OF['crossroads']||'crossroads')")
        await pg.wait_for_timeout(1500)
        for n, (hx, hy, cx, cy, w, h) in SPOTS.items():
            for i in range(4):
                r = await pg.evaluate('''([x,y,s])=>{const P=__game.player;P.x=x;P.y=y;P.tx=null;__game.mobs.length=0;S=s;VW=Math.ceil(cv.width/S);VH=Math.ceil(cv.height/S);
                    return [cv.width,cv.height,typeof camX==='undefined'?null:camX,typeof camY==='undefined'?null:camY,typeof cam==='undefined'?null:cam,P.x,P.y,zoneId]}''', [hx, hy, S])
                await pg.wait_for_timeout(500)
            print(n, r)
            cam = r[4] or {'x': r[2], 'y': r[3]}
            x0 = (round(cx - w / 2 - cam['x'])) * S; y0 = round(cy - h / 2 - cam['y']) * S
            await pg.screenshot(path=f'{out}/{n}-{take}.png', clip={'x': x0, 'y': y0, 'width': w * S, 'height': h * S})
        print('errors:', errs); await b.close()
asyncio.run(main(sys.argv[1], sys.argv[2]))
