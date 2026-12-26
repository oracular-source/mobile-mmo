#!/usr/bin/env python3
"""Pictures of the animals too big for the shared effects sheet, for Godot (godot/screen/fx/life). The real game draws every one.

  python3 tools/godot_export_life_pics.py    -> godot/assets/cbat/moves.png + moves.json   the crypt's own bats (js/cryptbats.js)
Same json as fx.json's `sheets` (tools/godot_export_fx.py; FxSheet.from reads it). Horses are tools/godot_export_horse.py. cbat: `names` in order, `eyes` = where its eyes are."""
import base64, json, os, sys
from PIL import Image
from playwright.sync_api import sync_playwright

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import godot_export_area as area
from godot_export_fx import shelf

ASSETS = os.path.join(area.ROOT, 'godot', 'assets')
area.PORT = 8781

GRAB = r"""()=>{const png=c=>c.toDataURL('image/png').split(',')[1],out={bats:[]};
const of=(c,ax,ay)=>({p:png(c),w:c.width,ax,ay});   // ax, ay: the spot it is placed by, inside the picture; it mirrors round a column
for(const n in CBI){const F=CBI[n];out.bats.push({n,...of(F.im.c,F.ax,F.ay),half:1,e:F.e})}
return out}"""


def pack(folder, name, groups, extra):
    pics, ix, js = [], {}, {}
    for g, L in groups.items():
        fr = []
        for f in L:
            im = Image.open(__import__('io').BytesIO(base64.b64decode(f['p']))).convert('RGBA')
            bb = im.getchannel('A').getbbox()
            im = im.crop(bb)
            k = (im.size, im.tobytes())
            if k not in ix:
                ix[k] = len(pics)
                pics.append(im)
            ox = bb[0] - f['ax']
            fr.append((ix[k], ox, bb[1] - f['ay'], f['half'] - ox - im.width))
        js[g] = fr
    W, H, spot = shelf([p.size for p in pics], 0)
    out = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    for i, p in enumerate(pics):
        out.paste(p, spot[i])
    d = os.path.join(ASSETS, folder)
    os.makedirs(d, exist_ok=True)
    out.save(os.path.join(d, name + '.png'), optimize=True)
    sheets = {g: {'fps': 0, 'frames': [[*spot[i], *pics[i].size, ox, oy, fx] for i, ox, oy, fx in L]} for g, L in js.items()}
    with open(os.path.join(d, name + '.json'), 'w') as f:
        json.dump({'made_by': 'tools/godot_export_life_pics.py', **extra, 'sheets': sheets}, f, separators=(',', ':'))
    print('%s/%s.png %dx%d, %d pictures, %d bytes' % (folder, name, W, H, len(pics), os.path.getsize(os.path.join(d, name + '.png'))))


def main():
    srv = area.serve()
    try:
        with sync_playwright() as p:
            b = p.chromium.launch(executable_path=area.CHROME)
            pg = b.new_page()
            pg.set_default_timeout(120000)
            pg.goto('http://127.0.0.1:%d/index.html?debug' % area.PORT, wait_until='load')
            pg.wait_for_function('window.__game')
            r = pg.evaluate(GRAB)
            b.close()
    finally:
        srv.shutdown()
    pack('cbat', 'moves', {'bat': r['bats']}, {'names': [s['n'] for s in r['bats']], 'eyes': [s['e'] for s in r['bats']]})


if __name__ == '__main__':
    main()
