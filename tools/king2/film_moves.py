"""KING2 moves pilot: his new attack, frame by frame, on his spot in the real throne room at true light (page only).
  python3 tools/king2/film_moves.py [move]  -> /tmp/king2/moves/<move>_room.gif (4x, whole-number, never brightened)"""
import asyncio, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from PIL import Image
import moves
from film import ROOT
BOX = (296, 72, 96, 72)


def rows_of(im):
    R = 30; x0, x1 = moves.C - R, moves.C + R + 1; y1 = moves.GY + moves.TOP2
    bb = im.getbbox(); im = im.crop((x0, bb[1], x1, y1 + 1)); pal = {}; rows = []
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


async def main(name):
    from playwright.async_api import async_playwright
    fr, ms = moves.MOVES[name](); shots = []
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg = await b.new_page(viewport={'width': 2000, 'height': 1200}, device_scale_factor=1)
        await pg.goto('file://' + os.path.abspath(ROOT) + '/index.html?debug&film&area=crypt'); await pg.wait_for_timeout(1500)
        for _ in range(10):
            if await pg.evaluate('__game.zone()') == 'crypt': break
            try: await pg.click('text=Play', timeout=1500)
            except Exception: pass
            await pg.wait_for_timeout(700)
        await pg.wait_for_timeout(800)
        await pg.evaluate('''()=>{const P=__game.player;P.x=344;P.y=200;P.tx=null;
          const K=__game.mobs.find(m=>m.def&&m.def.img==='boss1');__game.mobs.length=0;if(K){K.x=344;K.y=126;K.state='idle';__game.mobs.push(K);
          setInterval(()=>{K.x=344;K.y=126;K.state='idle';K.tx=null;K.ty=null;K.atk=9;K.swT=0},5)}
          document.querySelectorAll("body *").forEach(e=>e.style.visibility="hidden");document.getElementById("c").style.visibility="visible"}''')
        for im in fr:
            await pg.evaluate('''(data)=>{const im=mk(data[0],data[1]);const D=DIR_IMG.boss1;Object.keys(D.v).forEach(d=>{const v=D.v[d];v.stand=im;v.walk=v.walk.map(()=>im);if(v.idle)v.idle=v.idle.map(()=>im);if(v.stand2)v.stand2=im;v.pop=null});D.idl=null}''', rows_of(im))
            await pg.wait_for_timeout(250)
            q = await pg.evaluate('()=>{const c=document.getElementById("c"),r=c.getBoundingClientRect();return {camX,camY,S,l:r.left,t:r.top,cw:c.width,rw:r.width}}')
            k = q['rw'] / q['cw'] * q['S']; tmp = '/tmp/king2/_full.png'; await pg.screenshot(path=tmp); sc = Image.open(tmp).convert('RGB')
            out = Image.new('RGB', BOX[2:])
            for y in range(BOX[3]):
                for x in range(BOX[2]):
                    a, c = int(q['l'] + (BOX[0] - q['camX'] + x + .5) * k), int(q['t'] + (BOX[1] - q['camY'] + y + .5) * k)
                    if 0 <= a < sc.width and 0 <= c < sc.height: out.putpixel((x, y), sc.getpixel((a, c)))
            shots.append(out.resize((BOX[2] * 4, BOX[3] * 4), Image.NEAREST))
        await b.close()
    moves.save_gif('%s/%s_room.gif' % (moves.OUT, name), shots, ms); print(name, 'room', len(shots))

if __name__ == '__main__':
    asyncio.run(main(sys.argv[1] if sys.argv[1:] else 'attack'))
