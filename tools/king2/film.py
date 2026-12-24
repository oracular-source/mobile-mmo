"""KING2: film each take standing on the Skeleton King's spot in the real crypt throne room, at the game's true light.
Nothing in the game is changed: the page is opened as is and, in the page only, the King's standing pictures are swapped
for the take's idle frame 1 before the game draws (so the room's lights fall on him exactly as on today's King).
  python3 tools/king2/film.py        -> /tmp/king2/{today,a,b,c}_room.png (4x, whole-number, never brightened)"""
import asyncio, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from PIL import Image
import draw
ROOT = os.path.join(HERE, '..', '..')
BOX = (280, 68, 128, 112)              # world px crop around his spot (tile 21,7)


def rows_of(im):
    """Picture -> (rows, palette) the way the game's mk() takes them, bottom row = his feet, centred on his middle."""
    R = 25; x0, x1 = draw.CX - R, draw.CX + R + 1; y1 = draw.GY + draw.TOP
    bb = im.getbbox(); y0 = bb[1]; im = im.crop((x0, y0, x1, y1 + 1)); pal = {}; rows = []
    keys = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789!#$%&*+,:;<=>?@^_`{|}~'
    for y in range(im.height):
        r = ''
        for x in range(im.width):
            p = im.getpixel((x, y))
            if p[3] == 0: r += '.'; continue
            col = 'rgba(%d,%d,%d,%.3f)' % (p[0], p[1], p[2], p[3] / 255)
            if col not in pal: pal[col] = keys[len(pal)]
            r += pal[col]
        rows.append(r)
    return rows, {v: k for k, v in pal.items()}


async def main():
    from playwright.async_api import async_playwright
    shots = [('today', None)] + [(k, rows_of(draw.TAKES[k]('idle', 0, 1))) for k in 'abc']
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        for name, data in shots:
            pg = await b.new_page(viewport={'width': 2000, 'height': 1200}, device_scale_factor=1); errs = []
            pg.on('pageerror', lambda e: errs.append(str(e)))
            await pg.goto('file://' + os.path.abspath(ROOT) + '/index.html?debug&film&area=crypt'); await pg.wait_for_timeout(1500)
            for _ in range(10):
                if await pg.evaluate('__game.zone()') == 'crypt': break
                try: await pg.click('text=Play', timeout=1500)
                except Exception: pass
                await pg.wait_for_timeout(700)
            await pg.wait_for_timeout(800)
            await pg.evaluate('''(data)=>{const P=__game.player;P.x=344;P.y=200;P.tx=null;
              const K=__game.mobs.find(m=>m.def&&m.def.img==='boss1');__game.mobs.length=0;if(K){K.x=344;K.y=126;K.state='idle';__game.mobs.push(K)}
              document.querySelectorAll("body *").forEach(e=>e.style.visibility="hidden");document.getElementById("c").style.visibility="visible";
              if(data){const im=mk(data[0],data[1]);const D=DIR_IMG.boss1;Object.keys(D.v).forEach(d=>{const v=D.v[d];v.stand=im;v.walk=v.walk.map(()=>im);if(v.idle)v.idle=v.idle.map(()=>im);if(v.stand2)v.stand2=im;v.pop=null});D.idl=null}}''', data)
            await pg.wait_for_timeout(1800)
            q = await pg.evaluate('()=>{const c=document.getElementById("c"),r=c.getBoundingClientRect();return {camX,camY,S,l:r.left,t:r.top,cw:c.width,rw:r.width}}')
            k = q['rw'] / q['cw'] * q['S']; tmp = '/tmp/king2/_full.png'; await pg.screenshot(path=tmp); im = Image.open(tmp).convert('RGB')
            out = Image.new('RGB', BOX[2:])
            for y in range(BOX[3]):
                for x in range(BOX[2]):
                    a, c = int(q['l'] + (BOX[0] - q['camX'] + x + .5) * k), int(q['t'] + (BOX[1] - q['camY'] + y + .5) * k)
                    if 0 <= a < im.width and 0 <= c < im.height: out.putpixel((x, y), im.getpixel((a, c)))
            out.resize((BOX[2] * 4, BOX[3] * 4), Image.NEAREST).save('/tmp/king2/%s_room.png' % name)
            print(name, 'zoom', round(k, 2), errs[:2]); await pg.close()
        await b.close()

if __name__ == '__main__':
    asyncio.run(main())
