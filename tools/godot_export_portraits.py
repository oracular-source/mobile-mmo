#!/usr/bin/env python3
"""The faces in the target's frame for Godot (screen/frames/portraits.gd): every monster's portrait exactly as the web game cuts it
(js/frames.js porImg + porBox, js/data/portraits.js), its badge (star or skull), and where each class's own face is cut.

  python3 tools/godot_export_portraits.py       # writes godot/assets/ui/portraits.png + .json (needs Chrome, as the other exporters)"""
import base64, io, json, os, pathlib, re, sys
from PIL import Image
from playwright.sync_api import sync_playwright
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import godot_export_area as area

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / 'godot/assets/ui'
MONSTERS = ROOT / 'godot/game/data/generated/monsters'
CELL, ACROSS = 18, 8                             # the widest cut; portraits a row
# Two whose web crop is from before their picture was redrawn (it cuts the Prior's face in half and misses the Boar Boss).
FRESH = {'boarboss': [39, 11, 18], 'prior': [10, 0, 18]}
area.PORT = int(os.environ.get('PORT', 8795))
JS = r"""([types,fresh])=>{Object.assign(PORTRAITS,fresh);const url=c=>c.toDataURL('image/png').split(',')[1],out={mobs:{},badges:{},classes:CLASS_PORTRAITS};
for(const [id,type] of types){const d=TYPES[type],im=porImg({def:d});if(!im){out.mobs[id]=null;continue}
  const b=porBox(d.img,im),n=b[2]||POR,c=document.createElement('canvas');c.width=c.height=n;c.getContext('2d').drawImage(im.c,-b[0],-b[1]);
  out.mobs[id]={n,png:url(c),badge:isBoss(d)?'skull':d.named||d.rare?'star':''}}
out.badges=BADGES;return out}"""
BADGE = {'k': (11, 10, 15, 255), 'w': (244, 241, 232, 255), 'r': (216, 67, 62, 255)}


def main() -> None:
    types = []
    for f in sorted(MONSTERS.glob('*.tres')):
        js = re.search(r'^js_id = &"(\w+)"', f.read_text(), re.M)
        types.append([f.stem, js[1] if js else f.stem])
    srv = area.serve()
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=area.CHROME)
        pg = b.new_page()
        pg.set_default_timeout(120000)
        pg.goto(f'http://127.0.0.1:{area.PORT}/index.html?debug&old3=1&road3=1&grass3=1&tun4=1&creek2=1&water4=1&crypt4=1&boar4=1&film&area=crossroads', wait_until='load')
        pg.wait_for_function('window.__game')
        got = pg.evaluate(JS, [types, FRESH])
        b.close()
    srv.shutdown()
    cells = {}
    for id_, m in got['mobs'].items():
        assert m, f'no picture for {id_}'
        cells[id_] = (Image.open(io.BytesIO(base64.b64decode(m['png']))).convert('RGBA'), m['badge'])
    for k, rows in got['badges'].items():
        im = Image.new('RGBA', (len(rows[0]), len(rows)))
        for y, r in enumerate(rows):
            for x, c in enumerate(r):
                if c != '.':
                    im.putpixel((x, y), BADGE[c])
        cells['#' + k] = (im, '')
    sheet = Image.new('RGBA', (ACROSS * CELL, -(-len(cells) // ACROSS) * CELL))
    d = {'made_by': 'tools/godot_export_portraits.py', 'mobs': {}, 'badges': {}, 'classes': got['classes']}
    for i, (k, (im, badge)) in enumerate(cells.items()):
        x, y = i % ACROSS * CELL, i // ACROSS * CELL
        sheet.paste(im, (x, y))
        if k[0] == '#':
            d['badges'][k[1:]] = [x, y, im.width]
        else:
            d['mobs'][k] = {'at': [x, y, im.width], 'badge': badge}
    sheet.save(OUT / 'portraits.png')
    (OUT / 'portraits.json').write_text(json.dumps(d, separators=(',', ':')) + '\n')
    print(f'{len(d["mobs"])} monster portraits, {len(d["classes"])} classes, sheet {sheet.size}')


if __name__ == '__main__':
    main()
