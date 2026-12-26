#!/usr/bin/env python3
"""Moving water side by side, web game above, Godot below, at the same moments of the loops, true light, 3 screen pixels a game pixel.
  flock /tmp/heavy.lock python3 tools/godot_water_compare.py --out /tmp/water_cmp [--only creek,pond] [--half web|godot]
Prints how many pixels differ. The Godot half is godot/screen/tests/water_shots.tscn, which reads scenes.json in --out."""
import argparse, io, json, os, subprocess, sys
import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import godot_export_area as area
from godot_fx_compare import SETUP, STEP

area.PORT = 8786
Z = 3
# at: where he stands (map px); look: the picture's middle from there; size: game px; frames: 1/60 s after standing still.
SCENES = {
    'creek': dict(area='crossroads', at=[560, 218], look=[20, -52], size=[220, 90], frames=[10, 40, 70]),
    'marsh_pond': dict(area='crossroads', at=[140, 130], look=[0, -20], size=[200, 120], frames=[10, 70]),
    'bridge': dict(area='crossroads', at=[440, 176], look=[0, 0], size=[200, 110], frames=[10, 40]),
    'border': dict(area='crossroads', at=[24, 250], look=[-10, 0], size=[200, 120], frames=[10, 40]),
    'grave_pond': dict(area='graveyard', at=[570, 256], look=[0, -50], size=[220, 110], frames=[10, 70]),
    'grave_creek': dict(area='graveyard', at=[690, 250], look=[0, 20], size=[200, 130], frames=[10, 40]),
    'tunnel': dict(area='rat_tunnel', at=[214, 340], look=[0, 40], size=[180, 100], frames=[10, 70]),
    'chapel': dict(area='chapel', at=[300, 206], look=[0, -30], size=[150, 80], frames=[10, 70]),
    'prior': dict(area='dungeon1', at=[368, 250], look=[0, -90], size=[230, 170], frames=[10, 70]),
    'cistern': dict(area='dungeon1_f2', at=[272, 700], look=[-20, 50], size=[180, 140], frames=[10, 70]),
}


def web(scenes, out):
    srv, errors = area.serve(), []
    try:
        with sync_playwright() as p:
            b = p.chromium.launch(executable_path=area.CHROME)
            pg, on = None, ''
            for name, q in scenes.items():
                if q['area'] != on:
                    if pg:
                        pg.close()
                    on = q['area']
                    pg = b.new_page(viewport={'width': 720, 'height': 1280})
                    pg.set_default_timeout(120000)
                    pg.on('pageerror', lambda e: errors.append(str(e)))
                    pg.add_init_script("try{localStorage.setItem('ashfen-class','\"warrior\"')}catch(e){}" + STEP)
                    pg.goto('http://127.0.0.1:%d/index.html?debug&film&wind2=0&area=%s' % (area.PORT, on), wait_until='load')
                    pg.wait_for_function('window.__game')
                    pg.evaluate('startGame()')
                    for _ in range(400):
                        pg.evaluate('__step(20)')
                        if pg.evaluate(area.WAIT_JS, on):
                            break
                    pg.evaluate('n=>{zoomTo(n);zoomEase=null;zoomLive(n)}', Z)
                pg.evaluate(SETUP, q)
                pg.evaluate('__step(30)')
                at, shots, q['times'] = 0, [], []
                for f in q['frames']:
                    pg.evaluate('p=>{player.x=p[0];player.y=p[1];player.tx=null;player.hp=maxHP(player.lvl);mobs.length=0}', q['at'])
                    pg.evaluate('n=>__step(n)', f - at)
                    at = f
                    q['times'].append(pg.evaluate('time'))
                    im = Image.open(io.BytesIO(pg.screenshot())).convert('RGB')
                    c = pg.evaluate('q=>[(q.at[0]+q.look[0]-camX)*S/dpr,(q.at[1]+q.look[1]-camY)*S/dpr]', q)
                    w, h = (v * Z for v in q['size'])
                    x, y = round(c[0] - w / 2), round(c[1] - h / 2)
                    shots.append(im.crop((x, y, x + w, y + h)))
                strip = Image.new('RGB', (sum(s.width for s in shots), shots[0].height))
                for i, s in enumerate(shots):
                    strip.paste(s, (i * s.width, 0))
                strip.save(os.path.join(out, 'web_%s.png' % name))
            b.close()
    finally:
        srv.shutdown()
    print('page errors:', errors[:5]) if errors else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', default='/tmp/water_cmp')
    ap.add_argument('--only', default='')
    ap.add_argument('--half', default='')
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    f = os.path.join(a.out, 'scenes.json')
    if a.half == 'godot':
        scenes = json.load(open(f))['scenes']
    else:
        scenes = {k: v for k, v in SCENES.items() if not a.only or k in a.only.split(',')}
        web(scenes, a.out)
        json.dump({'zoom': Z, 'scenes': scenes}, open(f, 'w'))
    if a.half != 'web':
        subprocess.run(['timeout', '300', 'xvfb-run', '-a', '-s', '-screen 0 720x1280x24', 'godot', '--path', os.path.join(area.ROOT, 'godot'), '--rendering-driver', 'opengl3', '--audio-driver', 'Dummy',
                        'res://screen/tests/water_shots.tscn', '--', '--out', a.out], check=False,
                       env=dict(os.environ, GALLIUM_OVERRIDE_CPU_CAPS='sse4.1'))
    for name in scenes:
        two = [os.path.join(a.out, '%s_%s.png' % (h, name)) for h in ('web', 'godot')]
        ims = [Image.open(p).convert('RGB') for p in two if os.path.exists(p)]
        if len(ims) < 2:
            continue
        d = np.abs(np.asarray(ims[0], int) - np.asarray(ims[1], int)).max(2)
        print('%s: %.1f%% of pixels more than 6 of 255 apart' % (name, (d > 6).mean() * 100))
        sheet = Image.new('RGB', (ims[0].width, ims[0].height * 2 + 6), (200, 40, 40))
        sheet.paste(ims[0], (0, 0))
        sheet.paste(ims[1], (0, ims[0].height + 6))
        sheet.save(os.path.join(a.out, name + '.png'))


if __name__ == '__main__':
    main()
