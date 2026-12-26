#!/usr/bin/env python3
"""The townsfolk (js/data/townsfolk.js: smith, gem cutter, banker, Marrow, the wizard, the stable master, Old Wick) for
Godot: each one's idle loop, and the walks of whoever can walk (the wizard), captured from the web game's own pictures
(render.js folkFrames), on one sheet.

  python3 tools/godot_export_folk.py      -> godot/assets/folk/folk.png + folk.json
folk.json `kinds`: kind -> {frames: [[x, y, w, h]...], seq: [[frame, seconds]...], anchor: [x, y]}: the frame pixel on
their feet (render.js drawFolk: left = round(x) - 9 - ox, top = round(y) + 1 - height), por: [x, y, 15, 15]: the cut of
the sheet the talk panel shows (js/talk.js talkShow), walk: {views: {s|n|e|w: seq}, anchor} for those with walking pictures."""
import base64, io, json, os, sys
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import godot_export_area as area

area.PORT = int(os.environ.get('PORT', 8781))
OUT = os.path.join(area.ROOT, 'godot', 'assets', 'folk')
JS = r"""()=>{const o={};Object.keys(TOWNSFOLK).forEach(k=>{const d=TOWNSFOLK[k],F=folkFrames(k);
  o[k]={pngs:F.map(c=>c.toDataURL('image/png')),seq:d.seq,ax:9+(d.ox||0),name:d.name,por:d.por||[2+(d.ox||0),F[d.seq[0][0]].height-18],walk:d.walk||null}});return o}"""


def main():
    from playwright.sync_api import sync_playwright
    srv = area.serve()
    try:
        with sync_playwright() as p:
            b = p.chromium.launch(executable_path=area.CHROME)
            pg = b.new_page()
            pg.goto('http://127.0.0.1:%d/index.html?debug' % area.PORT, wait_until='load')
            pg.wait_for_function('window.__game', timeout=60000)
            r = pg.evaluate(JS)
            b.close()
    finally:
        srv.shutdown()
    os.makedirs(OUT, exist_ok=True)
    pics, x, y, row, kinds = [], 0, 0, 0, {}
    for k in sorted(r):
        q, fr = r[k], []
        for u in q['pngs']:
            im = Image.open(io.BytesIO(base64.b64decode(u.split(',', 1)[1]))).convert('RGBA')
            if x + im.width > 512:
                x, y, row = 0, y + row + 1, 0
            pics.append((im, x, y))
            fr.append([x, y, im.width, im.height])
            x += im.width + 1
            row = max(row, im.height)
        first = fr[q['seq'][0][0]]
        kinds[k] = {'name': q['name'], 'frames': fr, 'seq': [[s[0], s[1] / 1000] for s in q['seq']], 'anchor': [q['ax'], fr[0][3] - 1],
                    'por': [first[0] + q['por'][0], first[1] + q['por'][1], 15, 15]}
        if q['walk']:
            kinds[k]['walk'] = {'anchor': [9 + q['walk']['ox'], fr[q['walk']['views']['s'][0][0]][3] - 1],
                                'views': {v: [[s[0], s[1] / 1000] for s in sq] for v, sq in q['walk']['views'].items()}}
    sheet = Image.new('RGBA', (512, 1 << (y + row - 1).bit_length()), (0, 0, 0, 0))
    for im, px, py in pics:
        sheet.paste(im, (px, py))
    sheet.save(os.path.join(OUT, 'folk.png'))
    with open(os.path.join(OUT, 'folk.json'), 'w') as f:
        json.dump({'made_by': 'tools/godot_export_folk.py', 'sheet': 'folk.png', 'shadow_r': 5, 'kinds': kinds}, f, indent=1)
    print('folk:', ', '.join('%s %d frames' % (k, len(v['frames'])) for k, v in kinds.items()))


if __name__ == '__main__':
    main()
