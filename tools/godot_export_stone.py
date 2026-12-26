#!/usr/bin/env python3
"""The wizard's Seeing Stone for Godot, captured from the web game's own drawing (js/frames.js, js/anim.js eyePic,
js/area.js drawOrbEye; the pixels are js/data/seeing_stone.js). Nothing is redrawn.

  python3 tools/godot_export_stone.py      -> godot/assets/stone/stone.png
One sheet of 15 x 15 cells, 4 across (godot/screen/seeing_stone.gd reads it by place):
  rows 0-11   the stone by the quest line: row = (look + 1) * 4 + lid; across: at rest, lit, lit with rays, with a light outline
              look -1 left, 0 ahead, 1 right; lid 0 open, 1 squint, 2 shut, 3 half shut
  rows 12-13  the one that appears over your head: ahead, up, down, half shut; then shut
  rows 14-18  only the eye of the big one on its stand in Town 1 (12 x 12): row = look + 2 (it moves 2 px); across: lid 0-3
"""
import base64, io, os, sys
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import godot_export_area as area

area.PORT = 8803
OUT = os.path.join(area.ROOT, 'godot', 'assets', 'stone')
CELL = 15
JS = r"""async()=>{const wait=ms=>new Promise(r=>setTimeout(r,ms)),out={strips:{},eyes:{},stand:{}},css=()=>document.documentElement.style.getPropertyValue('--stone');
  // The quest line's stone follows orbLook and orbLid on its own timer: hold them still and take what it shows.
  for(let n=-1;n<=1;n++)for(let l=0;l<4;l++){const was=css();window.orbLook=()=>n;window.orbLid=()=>l;await wait(130);
    out.strips[(n+1)*4+l]=css().slice(4,-1)}
  ['ahead','up','down','3','2'].forEach((k,i)=>{out.eyes[i]=eyePic(k).toDataURL()});
  const keep=lx;
  for(let n=-2;n<=2;n++)for(let l=0;l<4;l++){const c=document.createElement('canvas');c.width=c.height=15;window.orbLook=()=>n;window.orbLid=()=>l;
    lx=c.getContext('2d');drawOrbEye({px:0,py:0});out.stand[(n+2)*4+l]=c.toDataURL()}
  lx=keep;return out}"""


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

    def pic(u):
        return Image.open(io.BytesIO(base64.b64decode(u.strip('"\'').split(',', 1)[1]))).convert('RGBA')
    sheet = Image.new('RGBA', (CELL * 4, CELL * 19), (0, 0, 0, 0))
    strips = {int(k): pic(u) for k, u in r['strips'].items()}
    assert all(s.size == (60, 15) for s in strips.values()) and len({s.tobytes() for s in strips.values()}) >= 10, 'the timer did not follow'
    for k, s in strips.items():
        sheet.paste(s, (0, k * CELL))
    for part, row in [('eyes', 12), ('stand', 14)]:
        for k, u in r[part].items():
            sheet.paste(pic(u), (int(k) % 4 * CELL, (row + int(k) // 4) * CELL))
    os.makedirs(OUT, exist_ok=True)
    sheet.save(os.path.join(OUT, 'stone.png'))
    print('stone:', sheet.size, len({s.tobytes() for s in strips.values()}), 'different strips')


if __name__ == '__main__':
    main()
