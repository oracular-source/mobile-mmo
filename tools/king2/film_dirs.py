"""KING2 take A: his 8 standing views on his spot in the real throne room at the game's true light (page only, game untouched).
  python3 tools/king2/film_dirs.py  -> /tmp/king2/a_dirs_room.png (4x, whole-number, never brightened)"""
import asyncio, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from PIL import Image, ImageDraw
import dirs
from film import rows_of, BOX, ROOT
BOX2 = (304, 80, 80, 60)


async def main():
    from playwright.async_api import async_playwright
    shots = []
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        for v in dirs.ORDER:
            pg = await b.new_page(viewport={'width': 2000, 'height': 1200}, device_scale_factor=1)
            await pg.goto('file://' + os.path.abspath(ROOT) + '/index.html?debug&film&area=crypt'); await pg.wait_for_timeout(1500)
            for _ in range(10):
                if await pg.evaluate('__game.zone()') == 'crypt': break
                try: await pg.click('text=Play', timeout=1500)
                except Exception: pass
                await pg.wait_for_timeout(700)
            await pg.wait_for_timeout(800)
            data = rows_of(dirs.king(v))
            await pg.evaluate('''(data)=>{const P=__game.player;P.x=344;P.y=200;P.tx=null;
              const K=__game.mobs.find(m=>m.def&&m.def.img==='boss1');__game.mobs.length=0;if(K){K.x=344;K.y=126;K.state='idle';__game.mobs.push(K);setInterval(()=>{K.x=344;K.y=126;K.state='idle';K.tx=null;K.ty=null},5)}
              document.querySelectorAll("body *").forEach(e=>e.style.visibility="hidden");document.getElementById("c").style.visibility="visible";
              const im=mk(data[0],data[1]);const D=DIR_IMG.boss1;Object.keys(D.v).forEach(d=>{const v=D.v[d];v.stand=im;v.walk=v.walk.map(()=>im);if(v.idle)v.idle=v.idle.map(()=>im);if(v.stand2)v.stand2=im;v.pop=null});D.idl=null}''', data)
            await pg.wait_for_timeout(1800)
            q = await pg.evaluate('()=>{const c=document.getElementById("c"),r=c.getBoundingClientRect();return {camX,camY,S,l:r.left,t:r.top,cw:c.width,rw:r.width}}')
            k = q['rw'] / q['cw'] * q['S']; tmp = '/tmp/king2/_full.png'; await pg.screenshot(path=tmp); im = Image.open(tmp).convert('RGB')
            out = Image.new('RGB', BOX2[2:])
            for y in range(BOX2[3]):
                for x in range(BOX2[2]):
                    a, c = int(q['l'] + (BOX2[0] - q['camX'] + x + .5) * k), int(q['t'] + (BOX2[1] - q['camY'] + y + .5) * k)
                    if 0 <= a < im.width and 0 <= c < im.height: out.putpixel((x, y), im.getpixel((a, c)))
            shots.append(out); print(v, 'zoom', round(k, 2)); await pg.close()
        await b.close()
    S = 4; w, h = BOX2[2] * S, BOX2[3] * S
    sheet = Image.new('RGB', (w * 4, h * 2))
    for i, s in enumerate(shots): sheet.paste(s.resize((w, h), Image.NEAREST), ((i % 4) * w, (i // 4) * h))
    d = ImageDraw.Draw(sheet)
    for i, v in enumerate(dirs.ORDER): d.text(((i % 4) * w + 6, (i // 4) * h + 4), v.upper(), fill=(200, 200, 210))
    sheet.save('/tmp/king2/a_dirs_room.png')

if __name__ == '__main__':
    asyncio.run(main())
