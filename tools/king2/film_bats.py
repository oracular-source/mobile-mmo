"""KING2: the new bone bats circling in the real throne room at true light, the King (headless, new look) on his spot.
Page only: the bat pictures and his standing picture are swapped in the page before the game draws. -> /tmp/king2/moves/bats_room.gif"""
import asyncio, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from PIL import Image
import bats as BT, moves
from film import ROOT
from film_moves import rows_of as king_rows
BOX = (280, 72, 128, 104)
KEYS = 'ABCDFGHIJKLMNOPQRSTUVWXYZabcdfghijklmnopqrstuvwxyz0123456789'


def bat_rows():
    pal = {}; f = {}
    for n in BT.FRAMES:
        im = BT.bat(n); rows = []
        for y in range(im.height):
            r = ''
            for x in range(im.width):
                p = im.getpixel((x, y))
                if p[3] == 0: r += '.'; continue
                c = 'rgba(%d,%d,%d,%.3f)' % (p[0], p[1], p[2], p[3] / 255)
                if c not in pal: pal[c] = KEYS[len(pal)]
                r += pal[c]
            rows.append(r)
        f[n] = rows
    return f, {v: k for k, v in pal.items()}


async def main():
    from playwright.async_api import async_playwright
    hl = moves.headless_idle()[0][0]; kr = king_rows(hl); bf, bp = bat_rows(); shots = []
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
        err = await pg.evaluate('''([kr,bf,bp])=>{try{const P=__game.player;P.x=344;P.y=180;P.tx=null;P.hp=1e9;P.maxhp=1e9;
          const K=__game.mobs.find(m=>m.def&&m.def.img==='boss1');__game.mobs.length=0;K.x=344;K.y=126;K.state='idle';__game.mobs.push(K);
          const im=mk(kr[0],kr[1]);const D=DIR_IMG.boss1;Object.keys(D.v).forEach(d=>{const v=D.v[d];v.stand=im;v.walk=v.walk.map(()=>im);if(v.idle)v.idle=v.idle.map(()=>im);v.pop=null});D.idl=null;
          KING_FX.bat.f=bf;KING_FX.bat.pal=bp;KH_IMG=null;
          for(let i=0;i<4;i++){const s=spawn({type:'kbat',x:330+i*8,y:170,timer:0,mob:null,group:null,lv:[7,7],noRespawn:true});
            s.def=TYPES.kbat;s.hp=s.maxhp=1e9;s.burst=0;s.orb=i*1.6;s.ow=(i%2?1:-1)*2.4;s.orr=14+i*3;s.atk=99;s.state='chase';s.lord=K;addAggro(s,K);__game.mobs.push(s)}
          setInterval(()=>{K.x=344;K.y=126;K.state='idle';K.tx=null;K.ty=null;P.hp=P.maxhp},5);
          document.querySelectorAll("body *").forEach(e=>e.style.visibility="hidden");document.getElementById("c").style.visibility="visible";return 'ok'}catch(e){return String(e)}}''', [kr, bf, bp])
        print(err)
        await pg.wait_for_timeout(900)
        for i in range(20):
            q = await pg.evaluate('()=>{const c=document.getElementById("c"),r=c.getBoundingClientRect();return {camX,camY,S,l:r.left,t:r.top,cw:c.width,rw:r.width}}')
            k = q['rw'] / q['cw'] * q['S']; tmp = '/tmp/king2/_full.png'; await pg.screenshot(path=tmp); sc = Image.open(tmp).convert('RGB')
            out = Image.new('RGB', BOX[2:])
            for y in range(BOX[3]):
                for x in range(BOX[2]):
                    a, c = int(q['l'] + (BOX[0] - q['camX'] + x + .5) * k), int(q['t'] + (BOX[1] - q['camY'] + y + .5) * k)
                    if 0 <= a < sc.width and 0 <= c < sc.height: out.putpixel((x, y), sc.getpixel((a, c)))
            shots.append(out.resize((BOX[2] * 4, BOX[3] * 4), Image.NEAREST)); await pg.wait_for_timeout(40)
        await b.close()
    moves.save_gif(moves.OUT + '/bats_room.gif', shots, [110] * len(shots)); print('bats room', len(shots))

if __name__ == '__main__':
    asyncio.run(main())
