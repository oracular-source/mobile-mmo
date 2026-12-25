#!/usr/bin/env python3
"""What the Skeleton King does beyond an ordinary monster, captured from the web game for Godot (js/king8.js, KING2):
tearing out a rib and throwing it, his head coming off, fighting on headless, his two deaths, his falling sword, the ribs
that stay missing, and his bats. His ordinary pictures (whole, head on) are tools/godot_export_mob.py boss1.

  python3 tools/godot_export_king.py   -> godot/assets/boss1/king_moves.png + king_moves.json

json: `rects` name -> [x, y, w, h, left, top]: where it is on the sheet, and its top-left from the pixel his feet stand on
(a bat's: from the middle of its skull). `ms` the moves' beats in seconds. `ribs` "<view>_<move>_<i>" -> [1, 2, 3 ribs gone]:
the small patch that goes over that picture, or a whole picture instead of it ("full"). Pixel 0,0 of the sheet is white.
"""
import json, os, sys
from PIL import Image, ImageChops

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import godot_export_mob as mob

OUT = os.path.join(mob.ROOT, 'godot', 'assets', 'boss1')
WHOLE = ['idle', 'walk', 'slam']                      # already in boss1.png: only their missing ribs are wanted here
GRAB = """a=>{const out={p:{},D:{}},D=K8.D,png=c=>c.toDataURL('image/png');
  const add=(n,f)=>{out.p[n]=[0,1,2,3].map(g=>{const q=f(g);return[png(q.im.c),q.box[0],q.box[1]]})};
  for(const d of a.dirs)for(const mv of ['stand','idle','walk','slam','cast','hidle','hwalk','hslam','hcast']){const n=mv==='stand'?1:K8.ms[mv].end.length;
    for(let i=0;i<n;i++)add(d+'_'+mv+'_'+i,g=>k8Im(d,mv,i,g))}
  for(const mv of ['headoff','death','death_on','dsword'])for(let i=0;i<K8.ms[mv].end.length;i++)add(mv+'_'+i,g=>k8F(mv,i,mv==='dsword'?0:g));
  out.bats={};Object.keys(K8B.im).forEach(n=>out.bats[n]=[png(K8B.im[n].c),-K8B.ox,-K8B.oy]);out.eyes=K8B.ey;
  for(const k of ['ms','hit','wind','swordHit','aimUp','tip','htip','hand','hhand','neck'])out.D[k]=D[k];return out}"""


def cut(u, x, y):
    im = mob.img(u)
    bb = im.getchannel('A').getbbox() or (0, 0, 1, 1)
    return im.crop(bb), x + bb[0], y + bb[1]


def patch(a, b):
    """The box where b differs from a, taken from b; None if they are the same; 'full' if b has a hole where a has none."""
    bb = ImageChops.difference(a, b).convert('RGBA')
    boxes = [c.getbbox() for c in bb.split()]
    boxes = [q for q in boxes if q]
    if not boxes:
        return None
    x0, y0, x1, y1 = min(q[0] for q in boxes), min(q[1] for q in boxes), max(q[2] for q in boxes), max(q[3] for q in boxes)
    out = Image.new('RGBA', (x1 - x0, y1 - y0))
    for y in range(y0, y1):
        for x in range(x0, x1):
            p, q = a.getpixel((x, y)), b.getpixel((x, y))
            if p != q:
                if q[3] < 255:
                    return 'full'
                out.putpixel((x - x0, y - y0), q)
    return out, x0, y0


def main():
    res = mob.capture(['king'], GRAB)['king']
    pics, at, ribs = {}, {}, {}

    def put(n, im, x, y):
        pics[n], at[n] = im, (x, y)
    for n, L in res['p'].items():
        whole, bx, by = mob.img(L[0][0]), L[0][1], L[0][2]
        mv = n.split('_')[1] if n.split('_')[0] in mob.DIRS else n
        if mv not in WHOLE and mv != 'stand':
            put(n, *cut(*L[0]))
        gone = []
        for g in (1, 2, 3):
            q = patch(whole, mob.img(L[g][0]))
            if q is None:
                gone.append(None)
            elif q == 'full':
                put('%s_g%d' % (n, g), *cut(*L[g]))
                gone.append({'full': '%s_g%d' % (n, g)})
            else:
                put('%s_g%d' % (n, g), q[0], bx + q[1], by + q[2])
                gone.append('%s_g%d' % (n, g))
        if any(gone):
            ribs[n] = gone
    for n, q in res['bats'].items():
        put('bat_' + n, *cut(*q))
    sh = mob.shadow(9)
    put('shadow', sh, -9, -1)
    put('bat_shadow', Image.new('RGBA', (7, 1), (0, 0, 0, 102)), -3, 0)
    pics['white'], at['white'] = Image.new('RGBA', (2, 64), (255, 255, 255, 255)), (0, 0)     # tallest: packed first, at 0,0
    sheet, spots = mob.pack(pics)
    assert spots['white'] == (0, 0), 'white must sit at 0,0'
    path = os.path.join(OUT, 'king_moves.png')
    sheet.save(path, optimize=True)
    D = res['D']
    js = {'made_by': 'tools/godot_export_king.py from js/king8.js', 'sheet': 'king_moves.png',
          'ms': {n: [round(x / 1000, 4) for x in v] for n, v in D.pop('ms').items()}, **D, 'eyes': res['eyes'], 'ribs': ribs,
          'rects': {n: [*spots[n], pics[n].width, pics[n].height, *at[n]] for n in sorted(pics) if n != 'white'}}
    with open(os.path.join(OUT, 'king_moves.json'), 'w') as f:
        parts = []
        for k, v in js.items():
            if k in ('ribs', 'rects', 'ms'):
                parts.append(' %s: {\n%s\n }' % (json.dumps(k), ',\n'.join('  %s: %s' % (json.dumps(a), json.dumps(b, separators=(',', ':'))) for a, b in v.items())))
            else:
                parts.append(' %s: %s' % (json.dumps(k), json.dumps(v)))
        f.write('{\n' + ',\n'.join(parts) + '\n}\n')
    print('king_moves: %d pictures, sheet %dx%d, %d KB, %d whole pictures for ribs' % (len(pics), *sheet.size, os.path.getsize(path) // 1024,
          sum(isinstance(x, dict) for v in ribs.values() for x in v)))


if __name__ == '__main__':
    main()
