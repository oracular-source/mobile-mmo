#!/usr/bin/env python3
"""The creek's current, the creeping shores and the ripples of ponds and pools (js/water2.js) for Godot (godot/screen/area_water.gd).
No drawing code is ported: the real game builds the area in headless Chrome and its own w2Draw draws every picture of every loop,
the neighbours' water past joined borders included (joinGround), exactly where it would lie on the ground.

  python3 tools/godot_export_water.py                 every area that has moving water
  python3 tools/godot_export_water.py crossroads ...  only those
Writes godot/assets/<area>/
  water_loops.png    all loops' pieces on one sheet, one byte a pixel: 0 = nothing, else a number in the palette
  water_loops.json   palette (r, g, b, see-through), loops in drawing order {frames, step (s), pieces}; a piece = [x, y on ground.png,
                     w, h, its spot on the sheet x, y, pictures in a row]: picture f is f % row to the right, f / row down
An area without moving water gets neither file (old ones are removed). Dungeon 1's pools are in rooms.json (godot_export_rooms.py), its wet slabs here.
Lies on ground.png as godot_export_area.py makes it (with the creek's stones, without the old still dashes): re-export both together."""
import base64, json, os, sys
import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import godot_export_area as area
import godot_export_rooms as rooms

area.PORT = 8785
ASSETS = os.path.join(area.ROOT, 'godot', 'assets')
AREAS = ['crossroads', 'graveyard', 'rat_tunnel', 'chapel', 'wolfwood', 'town1', 'crypt', 'boar_cave', 'dungeon1', 'dungeon1_f2']
C, SW = 64, 2048      # one piece's side; the sheet's width (2048 since CREEK2: the crossroads' sheet grew past 4096 tall)
MAX_COLOURS = 255

# Which loops this area shows: [kind, pictures, seconds a picture], still water and shores first, the current last (as w2Gen lists them).
LOOPS = r"""id=>{const seen=new Map(),of=B=>(B&&B.w2||[]).forEach(s=>{const k=s.n+'/'+s.step;if(!seen.has(k))seen.set(k,[k,s.n,s.step])});
of(AREAS[id]);Object.values(AREAS).forEach(B=>{if(B!==AREAS[id])of(B)});const fl=W2.flow.n+'/'+W2.flow.step;
return[...seen.values()].sort((a,b)=>(a[0]===fl)-(b[0]===fl))}"""
# One picture of one loop over the whole ground picture: the game draws only that loop, with no ground under it.
FRAME = r"""([id,key,f])=>{const A=AREAS[id],M=EDGE_STRIP,W=A.w*T+2*M,H=A.h*T+2*M,save={lx,camX,camY,VW,VH,time,drawGround},w2=new Map();
const c=document.createElement('canvas');c.width=W;c.height=H;const g=c.getContext('2d',{willReadFrequently:true});
try{Object.values(AREAS).forEach(B=>{if(B&&B.w2){w2.set(B,B.w2);B.w2=B.w2.filter(s=>s.n+'/'+s.step===key)}});
  camX=camY=-M;VW=W;VH=H;lx=g;time=(f+0.5)*(+key.split('/')[1]);g.setTransform(1,0,0,1,M,M);
  w2Draw(A,-M,-M,W-M,H-M);drawGround=()=>g.clearRect(-9999,-9999,29999,29999);joinGround(A) // the neighbour's ground covers ours past the line
}finally{w2.forEach((v,B)=>B.w2=v);lx=save.lx;camX=save.camX;camY=save.camY;VW=save.VW;VH=save.VH;time=save.time;drawGround=save.drawGround}
const d=new Uint32Array(g.getImageData(0,0,W,H).data.buffer),out=[];for(let i=0;i<d.length;i++)if(d[i])out.push(i,d[i]|0);
const b=new Uint8Array(Int32Array.from(out).buffer);let s='';for(let i=0;i<b.length;i+=8192)s+=String.fromCharCode.apply(0,b.subarray(i,i+8192));return[W,H,btoa(s)]}"""


def export(b, id, errors):
    pg = rooms.open_area(b, id, errors)
    loops, colours = [], {}
    for key, n, step in pg.evaluate(LOOPS, id):
        fr = []
        for f in range(n):
            W, H, s = pg.evaluate(FRAME, [id, key, f])
            q = np.frombuffer(base64.b64decode(s), np.int32).reshape(-1, 2)
            fr.append((q[:, 0], q[:, 1].view(np.uint32)))
            for c, k in zip(*np.unique(fr[-1][1], return_counts=True)):
                colours[int(c)] = colours.get(int(c), 0) + int(k)
        if any(len(q[0]) for q in fr):
            loops.append((n, step, fr))
    pg.close()
    files = [os.path.join(ASSETS, id, 'water_loops' + e) for e in ('.png', '.json')]
    if not loops:
        for f in files + [files[0] + '.import']:
            if os.path.exists(f):
                os.remove(f)
        return print('%s: no moving water' % id)
    pal, to, off = palette(colours)
    blocks, out = [], []
    for n, step, fr in loops:
        l = {'frames': n, 'step': step, 'pieces': []}
        out.append(l)
        vol = np.zeros((n, H, W), np.uint8)
        for f, (at, c) in enumerate(fr):
            u, inv = np.unique(c, return_inverse=True)
            vol[f].reshape(-1)[at] = np.array([to[int(v)] for v in u], np.uint8)[inv] if len(u) else 0
        any_ = vol.any(0)
        for y in range(0, H, C):
            for x in range(0, W, C):
                part = any_[y:y + C, x:x + C]
                if part.any():
                    ys, xs = np.where(part.any(1))[0], np.where(part.any(0))[0]
                    x0, y0, x1, y1 = x + xs[0], y + ys[0], x + xs[-1] + 1, y + ys[-1] + 1
                    blocks.append(block(vol[:, y0:y1, x0:x1], l, int(x0), int(y0)))
    # Blocks go on shelves, tallest first.
    blocks.sort(key=lambda q: (-q[0].shape[0], q[2]))
    shelves, spots, bottom = [], [], 0      # [y, h, used]
    for im, *_ in blocks:
        h, w = im.shape
        s = next((s for s in shelves if s[2] + w <= SW and h <= s[1]), None)
        if s is None:
            s = [bottom, h, 0]
            shelves.append(s)
            bottom += h
        spots.append((s[2], s[0]))
        s[2] += w
    assert bottom <= 4096, 'sheet too tall for some phones: make SW 2048'
    sheet = np.zeros((bottom, SW), np.uint8)
    for (im, l, box, cols), (sx, sy) in zip(blocks, spots):
        sheet[sy:sy + im.shape[0], sx:sx + im.shape[1]] = im
        l['pieces'].append([*box, sx, sy, cols])
    for l in out:
        l['pieces'].sort(key=lambda p: (p[1], p[0]))
    Image.fromarray(sheet).save(files[0], optimize=True)
    with open(files[1], 'w') as f:
        json.dump({'made_by': 'tools/godot_export_water.py', 'palette': pal, 'loops': out}, f, separators=(',', ':'))
    print('%s: %d loops, %d pieces, %d colours (%s), sheet %dx%d, %.0f + %.0f KB' % (id, len(loops), len(blocks), len(pal),
          'exact' if not off else 'nearest, at most %d of 255 off' % off, SW, bottom, *(os.path.getsize(f) / 1024 for f in files)))


def block(v, loop, x, y):
    """One piece: its pictures side by side, row by row."""
    n, h, w = v.shape
    cols = min(n, SW // w, max(1, round((n * h / w) ** 0.5)))
    im = np.zeros((-(-n // cols) * h, cols * w), np.uint8)
    for f in range(n):
        im[f // cols * h:(f // cols + 1) * h, f % cols * w:(f % cols + 1) * w] = v[f]
    return im, loop, [x, y, w, h], cols


def palette(colours):
    """At most 255 colours. The water fades out past the map's edge in hundreds of shades: there, near ones share the most used one."""
    order = sorted(colours, key=lambda c: (-colours[c], c))
    rgba = np.array([[c & 255, c >> 8 & 255, c >> 16 & 255, c >> 24 & 255] for c in order], int)
    for off in range(64):
        keep, to = [], {}
        for c, v in zip(order, rgba):
            d = np.abs(np.array(keep) - v).max(1) if keep else np.array([255])
            if d.min() > off:
                keep.append(v)
                to[c] = len(keep)
            else:
                to[c] = int(d.argmin()) + 1
        if len(keep) <= MAX_COLOURS:
            return [v.tolist() for v in keep], to, off


def main(ids):
    srv, errors = area.serve(), []
    try:
        with sync_playwright() as p:
            b = p.chromium.launch(executable_path=area.CHROME)
            for id in ids:
                export(b, id, errors)
            b.close()
    finally:
        srv.shutdown()
    print('page errors:', errors[:5])


if __name__ == '__main__':
    main(sys.argv[1:] or AREAS)
