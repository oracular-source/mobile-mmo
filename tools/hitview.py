#!/usr/bin/env python3
"""HB1 hitbox viewer: draws an area's ground with every solid 4 px cell in red, so hitboxes can be checked against the drawing.
  python3 tools/hitview.py crossroads out/hit [x0,y0,x1,y1]   (optional crop in tiles; scale 3)
Writes out/hit/<area>.png. Uses the real game build (index.html?debug)."""
import sys, os, base64
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from check import serve
from playwright.sync_api import sync_playwright
area, out = sys.argv[1], sys.argv[2]; crop = sys.argv[3] if len(sys.argv) > 3 else ''
os.makedirs(out, exist_ok=True)
JS = '''([id,crop])=>{const A=buildArea(id),M=A.map,HC=M.hitCell||HIT_CELL,C=T/HC,s=3;
 let [x0,y0,x1,y1]=crop?crop.split(',').map(Number):[0,0,A.w,A.h];
 const cv=document.createElement('canvas');cv.width=(x1-x0)*T*s;cv.height=(y1-y0)*T*s;const g=cv.getContext('2d');g.imageSmoothingEnabled=false;
 g.drawImage(A.world,x0*T,y0*T,(x1-x0)*T,(y1-y0)*T,0,0,cv.width,cv.height);
 (A.trees||[]).forEach(t=>{if(t.prop){g.globalAlpha=0.55;g.drawImage(t.tree.c,t.sx,t.sy,t.w,t.h,(t.px-x0*T)*s,(t.py-y0*T)*s,t.w*s,t.h*s);g.globalAlpha=1;return}const im=t.tree&&(t.tree.c||t.tree);if(!im||!im.width)return;g.globalAlpha=0.55;g.drawImage(im,(t.px-x0*T)*s,(t.py-y0*T)*s,im.width*s,im.height*s);g.globalAlpha=1});
 g.fillStyle='rgba(255,30,30,0.5)';
 for(let y=y0*C;y<y1*C;y++)for(let x=x0*C;x<x1*C;x++){const tx=Math.floor(x/C),ty=Math.floor(y/C),t=M[ty][tx];
   const solid=M.orig&&M.orig[ty*A.w+tx]===t?M.hit[y*M.hitW+x]:(t===2||t===3||t===5)?1:0;
   if(solid)g.fillRect((x-x0*C)*HC*s,(y-y0*C)*HC*s,HC*s,HC*s)}
 return cv.toDataURL()}'''
srv = serve(); url = 'http://127.0.0.1:%d/index.html?debug' % srv.server_address[1]
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox']); pg = b.new_page()
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(url); pg.wait_for_function('window.__game')
    d = pg.evaluate(JS, [area, crop]); b.close()
fn = os.path.join(out, area + ('_' + crop.replace(',', '_') if crop else '') + '.png')
open(fn, 'wb').write(base64.b64decode(d.split(',')[1])); print(fn, 'errors:', errs)
