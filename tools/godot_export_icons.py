#!/usr/bin/env python3
"""GODOT: every item's bag picture, captured from the web game into one sheet for the Godot bag window.

The game runs in headless Chrome and its own itemPic (js/ui.js) paints each item of ITEMS (js/data/items.js); those 16x16
pictures are saved pixel for pixel, nothing is redrawn or scaled. Every item is exported, so later areas need no re-run
(only new or redrawn items do).

  python3 tools/godot_export_icons.py     -> godot/assets/icons/items.png, items.json (item id -> [x, y, w, h])

Items that share a picture share a square on the sheet. An item the web game has no picture for either is listed at the
end and left out; Godot then writes its name in the square, as the web game does.
"""
import base64, functools, io, json, os, sys, threading
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from godot_convert_data import new_id   # the ids Godot's ItemDefs use

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'godot', 'assets', 'icons')
PORT = 8774
COLS = 16

CAPTURE = r"""()=>{const src=h=>{const m=/<img[^>]*src="(data:[^"]+)"/.exec(h);return m?m[1]:null},out={};
  for(const id of Object.keys(ITEMS))out[id]=src(itemPic(id));
  return out}"""


def capture():
    from playwright.sync_api import sync_playwright

    class Quiet(SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    srv = ThreadingHTTPServer(('127.0.0.1', PORT), functools.partial(Quiet, directory=ROOT))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    chrome = '/usr/bin/google-chrome' if os.path.exists('/usr/bin/google-chrome') else None
    errors = []
    try:
        with sync_playwright() as p:
            b = p.chromium.launch(executable_path=chrome) if chrome else p.chromium.launch()
            pg = b.new_context(viewport={'width': 390, 'height': 844}).new_page()
            pg.on('pageerror', lambda e: errors.append(str(e)))
            pg.goto('http://127.0.0.1:%d/index.html?debug' % PORT, wait_until='load')
            pg.wait_for_function('window.__game', timeout=20000)
            out = pg.evaluate(CAPTURE)
            b.close()
    finally:
        srv.shutdown()
    if errors:
        print('page errors:', errors)
    return out


def main():
    res = capture()
    want = {new_id(k): v for k, v in res.items()}
    missing = [k for k, v in want.items() if not v]
    cells, where = [], {}          # one square per different picture
    for k, u in want.items():
        if u and u not in where:
            where[u] = len(cells)
            cells.append(Image.open(io.BytesIO(base64.b64decode(u.split(',', 1)[1]))).convert('RGBA'))
    size = max(max(c.size) for c in cells)
    sheet = Image.new('RGBA', (COLS * size, -(-len(cells) // COLS) * size), (0, 0, 0, 0))
    for i, c in enumerate(cells):
        sheet.paste(c, (i % COLS * size, i // COLS * size))
    os.makedirs(OUT, exist_ok=True)
    sheet.save(os.path.join(OUT, 'items.png'))
    boxes = {}
    for k in sorted(want):
        if want[k]:
            i = where[want[k]]
            boxes[k] = [i % COLS * size, i // COLS * size, *cells[i].size]
    with open(os.path.join(OUT, 'items.json'), 'w') as f:
        f.write('{\n' + ',\n'.join(' %s: %s' % (json.dumps(k), json.dumps(v)) for k, v in boxes.items()) + '\n}\n')
    print('wrote', OUT, 'sheet', sheet.size, 'items', len(boxes), 'pictures', len(cells), 'without a picture:', missing or 'none')


if __name__ == '__main__':
    main()
