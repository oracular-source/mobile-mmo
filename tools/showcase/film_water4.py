"""WATER1's last still water: before (above) and after (below), the same moments, true game light, whole-number pixels.
  python3 tools/showcase/film_water4.py [marsh gravemarsh tunnel slabs]   -> docs/media/clips/v0.992-water-<name>.gif
One turn of the loops (8 s; Dungeon 1 7.2 s). Wind is off so only the water moves."""
import io, os, sys
sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.abspath(__file__))), os.path.dirname(os.path.abspath(__file__))]
import godot_export_area as area
from godot_fx_compare import SETUP, STEP
from gif import save_gif
from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright
area.PORT, Z = 8792, 4
OUT = os.path.join(area.ROOT, 'docs', 'media', 'clips')
# at: where he stands; look: the picture's middle from there; size: game px; secs: one loop
SCENES = {'marsh': dict(area='crossroads', at=[142, 224], look=[-14, 4], size=[150, 80], secs=8),
          'gravemarsh': dict(area='graveyard', at=[478, 222], look=[12, -22], size=[150, 80], secs=8),
          'tunnel': dict(area='rat_tunnel', at=[188, 316], look=[14, -6], size=[150, 80], secs=8),
          'slabs': dict(area='dungeon1', at=[312, 640], look=[-10, 14], size=[150, 80], secs=7.2)}


def shoot(b, q, on, errors):
    pg = b.new_page(viewport={'width': 720, 'height': 1280})
    pg.set_default_timeout(120000)
    pg.on('pageerror', lambda e: errors.append(str(e)))
    pg.add_init_script("try{localStorage.setItem('ashfen-class','\"warrior\"')}catch(e){}" + STEP)
    pg.goto('http://127.0.0.1:%d/index.html?debug&film&wind2=0&old3=1&road3=1&grass3=1&tun4=1&creek2=1&area=%s%s' % (area.PORT, q['area'], '&water4=1' if on else ''), wait_until='load')
    pg.wait_for_function('window.__game')
    pg.evaluate('startGame()')
    for _ in range(400):
        pg.evaluate('__step(20)')
        if pg.evaluate(area.WAIT_JS, q['area']):
            break
    pg.evaluate('n=>{zoomTo(n);zoomEase=null;zoomLive(n)}', Z)
    pg.evaluate(SETUP, q)
    pg.evaluate('__step(40)')
    pg.evaluate('time=100')
    out, n = [], round(q['secs'] * 7.5)
    for _ in range(n):  # 8 steps of 1/60 s a picture
        pg.evaluate('p=>{player.x=p[0];player.y=p[1];player.tx=null;player.hp=maxHP(player.lvl);mobs.length=0}', q['at'])
        pg.evaluate('__step(8)')
        im = Image.open(io.BytesIO(pg.screenshot())).convert('RGB')
        x, y = pg.evaluate('q=>[(q.at[0]+q.look[0]-q.size[0]/2-camX)*S/dpr,(q.at[1]+q.look[1]-q.size[1]/2-camY)*S/dpr]', q)
        out.append(im.crop((round(x), round(y), round(x) + q['size'][0] * Z, round(y) + q['size'][1] * Z)))
    pg.close()
    return out


def main(names):
    srv, errors = area.serve(), []
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=area.CHROME)
        for n in names or SCENES:
            two, fr = [shoot(b, SCENES[n], on, errors) for on in (False, True)], []
            for a, c in zip(*two):
                im = Image.new('RGB', (a.width, a.height * 2 + 8), (90, 84, 96))
                im.paste(a, (0, 0)); im.paste(c, (0, a.height + 8))
                d = ImageDraw.Draw(im)
                for t, y in (('today', 0), ('new', a.height + 8)):
                    d.rectangle([4, y + 4, 10 + 7 * len(t), y + 20], fill=(11, 10, 15)); d.text((8, y + 6), t, fill=(230, 214, 180))
                fr.append(im)
            f = os.path.join(OUT, 'v0.992-water-%s.gif' % n)
            save_gif(fr, f, 133)
            fr[len(fr) // 3].save('/tmp/w/f_%s.png' % n)
            print(n, len(fr), os.path.getsize(f) // 1024, 'KB')
        b.close()
    srv.shutdown()
    print('page errors:', errors[:4])


main(sys.argv[1:])
