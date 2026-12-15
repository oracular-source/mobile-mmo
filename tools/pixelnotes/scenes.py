#!/usr/bin/env python3
"""Pixel notes scenes (Code, owner Dec 14 17:48: "give me Gnawbone and I can draw on your picture ... the pixels that I want").
Renders area crops at real game size (1 px = 1 game pixel) plus a see-through blue overlay of today's hitboxes (every solid
4 px cell), so the owner can paint where things should really block on the Pixel notes page.
  python3 tools/pixelnotes/scenes.py            -> every crop in SCENES below
  python3 tools/pixelnotes/scenes.py --full     -> whole areas into out/scenes_full/ (for picking crops)
Writes tools/pixelnotes/scenes/<name>.png and <name>-hit.png and tools/pixelnotes/scenes.json; build.js adds them to pictures.json.
Marks saved on a scene are in game pixels of that crop: add the crop's x0*16, y0*16 to get area pixels."""
import sys, os, json, base64
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..'))
from check import serve
from playwright.sync_api import sync_playwright

# name: (area id, title, x0, y0, x1, y1 in tiles)
SCENES = json.load(open(os.path.join(HERE, 'scene_crops.json')))

JS = '''([id,crop])=>{const A=buildArea(id),M=A.map,HC=M.hitCell||HIT_CELL,C=T/HC;
 let [x0,y0,x1,y1]=crop?crop:[0,0,A.w,A.h];const W=(x1-x0)*T,H=(y1-y0)*T;
 const cv=document.createElement('canvas');cv.width=W;cv.height=H;const g=cv.getContext('2d');g.imageSmoothingEnabled=false;
 g.drawImage(A.world,x0*T,y0*T,W,H,0,0,W,H);
 (A.trees||[]).forEach(t=>{if(t.prop){g.drawImage(t.tree.c,t.sx,t.sy,t.w,t.h,t.px-x0*T,t.py-y0*T,t.w,t.h);return}const im=t.tree&&(t.tree.c||t.tree);if(!im||!im.width)return;g.globalAlpha=0.6;g.drawImage(im,t.px-x0*T,t.py-y0*T);g.globalAlpha=1});
 const hv=document.createElement('canvas');hv.width=W;hv.height=H;const h=hv.getContext('2d');h.fillStyle='rgba(40,140,255,0.55)';
 for(let y=y0*C;y<y1*C;y++)for(let x=x0*C;x<x1*C;x++){const tx=Math.floor(x/C),ty=Math.floor(y/C),t=M[ty][tx];
   const solid=M.orig&&M.orig[ty*A.w+tx]===t?M.hit[y*M.hitW+x]:(t===2||t===3||t===5)?1:0;
   if(solid)h.fillRect((x-x0*C)*HC,(y-y0*C)*HC,HC,HC)}
 return [cv.toDataURL(),hv.toDataURL(),A.w,A.h]}'''

def save(d, fn): open(fn, 'wb').write(base64.b64decode(d.split(',')[1]))

full = '--full' in sys.argv
srv = serve(); url = 'http://127.0.0.1:%d/index.html?debug' % srv.server_address[1]
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox']); pg = b.new_page()
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(url); pg.wait_for_function('window.__game')
    if full:
        out = os.path.join('out', 'scenes_full'); os.makedirs(out, exist_ok=True)
        for a in sys.argv[2:] or ['crossroads', 'rat_tunnel', 'graveyard', 'crypt', 'wolfwood', 'chapel', 'dungeon1', 'dungeon1_f2', 'town1']:
            im, hit, w, hh = pg.evaluate(JS, [a, None]); save(im, os.path.join(out, a + '.png')); save(hit, os.path.join(out, a + '-hit.png')); print(a, w, hh)
    else:
        out = os.path.join(HERE, 'scenes'); os.makedirs(out, exist_ok=True); meta = []
        for name, (a, title, x0, y0, x1, y1) in SCENES.items():
            im, hit, w, hh = pg.evaluate(JS, [a, [x0, y0, x1, y1]])
            save(im, os.path.join(out, name + '.png')); save(hit, os.path.join(out, name + '-hit.png'))
            meta.append({'id': 'scene/' + name, 'group': 'Hitboxes', 'title': title, 'area': a, 'crop': [x0, y0, x1, y1],
                         'img': 'scenes/' + name + '.png', 'hit': 'scenes/' + name + '-hit.png', 'w': (x1 - x0) * 16, 'h': (y1 - y0) * 16})
        json.dump(meta, open(os.path.join(HERE, 'scenes.json'), 'w'), indent=1); print(len(meta), 'scenes')
    b.close()
print('errors:', errs)
