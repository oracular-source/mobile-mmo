#!/usr/bin/env python3
"""The minimap and map for Godot (godot/screen/map/, rules/explored.gd), from the web game's own map code (js/minimap.js).

  python3 tools/godot_export_map.py            # every Zone 1 area; needs Chrome (run again when an area's map changes)
Writes godot/assets/map/<area>.png (the ground as the map draws it, 16 px a tile, nothing hidden), godot/assets/map/marks.png
(the pins' little pictures in white, tinted when drawn, plus the pointer and the rim arrow) and godot/game/data/places.json
(per area: name, size, how far you see, levels, and the places worth a pin)."""
import base64, io, json, os, sys
from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import godot_export_area as area

ROOT = area.ROOT
area.PORT = int(os.environ.get('PORT', 8781))
PX = 16                                          # picture pixels a tile
OUT = os.path.join(ROOT, 'godot/assets/map')
CELL = 9                                         # marks.png: one 9 px cell per icon (7 px with its black edge)
ARROW = 48                                       # the two smooth shapes, drawn big and shrunk by the phone

MAP = r"""([zone,px])=>{const Z=mmZone(zone);if(!Z)return null;const M=MAPS[AREA_OF[zone]];
return{png:mmGround(Z,px).toDataURL('image/png').split(',')[1],name:Z.name,w:Z.w,h:Z.h,see:MM_SEE[zone],levels:M.levels||null,
  pins:Z.pins.map(p=>Object.assign({x:p.x,y:p.y,name:p.name,icon:mmIconOf(p),rot:mmIconOf(p)==='exit'?mmExitRot(Z,p):0,
    way:p.k==='exit'||p.k==='dun',open:p.k==='exit'&&!p.secret},p.to?{to:p.to}:{}))}}"""


def marks(icons: dict) -> dict:
    """One sheet: each icon white with a black edge and dark holes; exits in their four turns; then the arrows."""
    cells, where = [], {}
    for name, rows in icons.items():
        for turn in range(4 if name == 'exit' else 1):
            im = Image.new('RGBA', (CELL, CELL))
            n, on, hole = len(rows), [], []
            for y, row in enumerate(rows):
                for x, ch in enumerate(row):
                    X, Y = x, y
                    for _ in range(turn):
                        X, Y = n - 1 - Y, X
                    if ch != '.':
                        (on if ch == '#' else hole).append((X + 2, Y + 2))
            for x, y in on + hole:
                for dx in (-1, 0, 1):
                    for dy in (-1, 0, 1):
                        im.putpixel((x + dx, y + dy), (0, 0, 0, 255))
            for q in on:
                im.putpixel(q, (255, 255, 255, 255))
            for q in hole:
                im.putpixel(q, (20, 20, 24, 255))
            where[f'{name}{turn}' if name == 'exit' else name] = [len(cells) * CELL, 0, CELL, CELL]
            cells.append(im)
    sheet = Image.new('RGBA', (max(len(cells) * CELL, ARROW * 3), CELL + ARROW))
    for i, c in enumerate(cells):
        sheet.paste(c, (i * CELL, 0))
    # Smooth shapes, pointing right, in units where the web's own size is 1 (js/minimap.js mmYou, mmArrow, mmPeers).
    k = 4
    big = Image.new('RGBA', (ARROW * 3 * k, ARROW * k), (255, 255, 255, 0))
    d = ImageDraw.Draw(big)
    def poly(cx, pts, u, edge):
        p = [((cx + x * u) * k, (ARROW / 2 + y * u) * k) for x, y in pts]
        d.line(p + p[:2], fill=(0, 0, 0, 255), width=round(edge * u * k), joint='curve')
        d.polygon(p, fill=(255, 255, 255, 255))
    poly(24, [(3.6, 0), (-2.7, -2.6), (-1.08, 0), (-2.7, 2.6)], 5, 0.9)           # you: 5 px a unit
    poly(ARROW + 24, [(1, 0), (-1, -1), (-1, 1)], 14, 0.55)                       # rim arrow: 14 px = its radius
    c = (ARROW * 2 + 24) * k
    d.ellipse([c - 20 * k, 4 * k, c + 20 * k, 44 * k], fill=(0, 0, 0, 255))        # a friend: 20 px = its radius
    d.ellipse([c - 14 * k, 10 * k, c + 14 * k, 38 * k], fill=(255, 255, 255, 255))
    small = big.resize((ARROW * 3, ARROW), Image.LANCZOS)
    sheet.paste(small, (0, CELL))
    for i, n in enumerate(['you', 'rim', 'friend']):
        where[n] = [i * ARROW, CELL, ARROW, ARROW]
    sheet.save(os.path.join(OUT, 'marks.png'))
    return where


def main() -> None:
    zones = json.load(open(os.path.join(ROOT, 'godot/game/data/generated/tuning.json')))['ZONE_OF']
    os.makedirs(OUT, exist_ok=True)
    srv, errors, places = area.serve(), [], {}
    try:
        with sync_playwright() as p:
            b = p.chromium.launch(executable_path=area.CHROME)
            pg = b.new_page(viewport={'width': 390, 'height': 844})
            pg.set_default_timeout(300000)
            pg.on('pageerror', lambda e: errors.append(str(e)))
            pg.goto('http://127.0.0.1:%d/index.html?debug&old3=1&road3=1&grass3=1&tun4=1&creek2=1&water4=1&crypt4=1&boar4=1&film&area=crossroads' % area.PORT, wait_until='load')
            pg.wait_for_function('window.__game')
            pg.evaluate('startGame()')
            for id, zone in zones.items():
                r = pg.evaluate(MAP, [zone, PX])
                if r is None:
                    sys.exit(f'{id}: the web game has no map for it')
                Image.open(io.BytesIO(base64.b64decode(r.pop('png')))).convert('RGB').save(os.path.join(OUT, id + '.png'), optimize=True)
                for q in r['pins']:
                    if q.get('to') == 'wolfwood_edge':
                        q['to'] = 'wolfwood'
                    assert q.get('to', id) in zones, (id, q)
                places[id] = r
                print(id, r['name'], r['w'], r['h'], 'sees', r['see'], [q['name'] for q in r['pins']])
            where = marks(pg.evaluate('MM_ICON'))
            cols = pg.evaluate('MM_ICOL')
            b.close()
    finally:
        srv.shutdown()
    if errors:
        sys.exit('page errors: %s' % errors[:5])
    with open(os.path.join(ROOT, 'godot/game/data/places.json'), 'w') as f:
        json.dump({'_source': 'tools/godot_export_map.py', 'marks': where, 'colors': cols, 'px': PX, 'areas': places}, f, ensure_ascii=False, indent=1)
        f.write('\n')


if __name__ == '__main__':
    main()
