"""TB1 (owner, Dec 14): Town 1 layout takes as plan mock-ups for the Art 2 showcase, before any building is redrawn.
Each take is data (wall shape, square, paths, buildings with the owner's new sizes, townsfolk, the TU1 tour order) drawn
top-down on a tile grid, plus one size lineup (today's buildings vs the new sizes next to a 15x18 hero, real pixels x3).
Blocks show footprint and size only, not the final art.
Run from the repo root: python3 tools/town_takes.py docs/media/clips v0.459"""
import sys, os, math
from PIL import Image, ImageDraw, ImageFont

T = 20  # pixels per tile on the plan
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
f_lab = ImageFont.truetype(FONT, 12); f_big = ImageFont.truetype(FONT, 18); f_num = ImageFont.truetype(FONT, 13)
C = dict(forest='#1b2618', grass='#2f3f27', flag='#6b6b72', path='#7d6443', wall='#9a9aa2', hedge='#3f6a34',
         water='#3a6a8a', text='#f2ead8', tour='#f0a030')
KIND = {  # fill, roof edge
    'bank': ('#5a6a82', '#c9a227'), 'tower': ('#4a4a9a', '#9a9aff'), 'stable': ('#8a6a3a', '#c8a060'),
    'forge': ('#4a4a52', '#e0602a'), 'house': ('#7a4a32', '#c89060'), 'gems': ('#3a8a8a', '#9ae0e0'),
    'wagon': ('#8a6a4a', '#d0b080'), 'well': ('#707078', '#b0b0b8'), 'paddock': (None, '#a07a4a'),
    'garden': ('#36522c', '#6a9a50'), 'orb': ('#4a8aff', '#c8f0ff'), 'hearth': ('#e07a2a', '#ffd070')}

def px(x, y): return x * T, y * T

def draw_take(tk, out):
    x0, y0, x1, y1 = tk['view']
    W, H = (x1 - x0) * T, (y1 - y0) * T
    im = Image.new('RGB', (W, H + 86), C['forest']); d = ImageDraw.Draw(im)
    ox, oy = -x0 * T, -y0 * T + 86
    def P(x, y): return x * T + ox, y * T + oy
    def rect(x, y, w, h, **k): a = P(x, y); b = P(x + w, y + h); d.rectangle([a, (b[0] - 1, b[1] - 1)], **k)
    def ell(cx, cy, rx, ry, **k): a = P(cx - rx, cy - ry); b = P(cx + rx, cy + ry); d.ellipse([a, b], **k)
    # town ground inside the wall
    w = tk['wall']
    if w[0] == 'ell':
        _, cx, cy, rx, ry = w; ell(cx, cy, rx, ry, fill=C['grass'], outline=C['wall'], width=T // 2)
    else:
        _, ax, ay, bx, by = w; a = P(ax, ay); b = P(bx, by); d.rounded_rectangle([a, b], radius=4 * T, fill=C['grass'], outline=C['wall'], width=T // 2)
    for p in tk.get('paths', []):
        d.line([P(*q) for q in p], fill=C['path'], width=int(T * 1.4), joint='curve')
    for s in tk.get('squares', []):
        ell(*s, fill=C['flag'], outline='#55555c', width=2)
    gx, gy = tk['gate']; rect(gx - 1.5, gy - 0.6, 4, 1.6, fill='#5a5a62', outline=C['wall'], width=2)
    d.text(P(gx + 0.5, gy - 1.6), 'gate (to crossroads)', font=f_lab, fill=C['text'], anchor='mm')
    for kind, x, y, w_, h_, label in tk['things']:
        fill, edge = KIND[kind]
        if kind == 'tower':
            ell(x + w_ / 2, y + h_ / 2, w_ / 2, h_ / 2, fill=fill, outline=edge, width=3)
        elif kind in ('paddock',):
            rect(x, y, w_, h_, outline=edge, width=3)
        elif kind in ('well', 'orb', 'hearth'):
            ell(x + 0.5, y + 0.5, w_ / 2, h_ / 2, fill=fill, outline=edge, width=2)
        else:
            rect(x, y, w_, h_, fill=fill, outline=edge, width=3)
        if label:
            cx, cy = P(x + w_ / 2, y + h_ / 2)
            for line_i, ln in enumerate(label.split('|')):
                d.text((cx, cy + (line_i - (label.count('|')) / 2) * 14), ln, font=f_lab, fill=C['text'], anchor='mm', stroke_width=2, stroke_fill='#111')
    pts = [P(*q) for q in tk['tour']]
    for i in range(len(pts) - 1):
        d.line([pts[i], pts[i + 1]], fill=C['tour'], width=2)
    for i, q in enumerate(pts):
        d.ellipse([q[0] - 10, q[1] - 10, q[0] + 10, q[1] + 10], fill=C['tour'], outline='#111', width=2)
        d.text(q, str(i + 1), font=f_num, fill='#111', anchor='mm')
    d.rectangle([0, 0, W, 82], fill='#14140f')
    d.text((10, 6), tk['title'], font=f_big, fill=C['text'])
    import textwrap
    for i, ln in enumerate(textwrap.wrap(tk['sub'], 88)[:2]): d.text((10, 30 + i * 15), ln, font=f_lab, fill='#c8c0a8')
    d.text((10, 62), 'Orange = the wizard\'s tour: 1 gems, 2 smith, 3 bank, 4 Marrow, 5 tower, 6 stable', font=f_lab, fill=C['tour'])
    im.save(out)

# ---- the takes (tile coords on the 42x42 Town 1 grid; buildings are footprints, art grows upward from them) ----
SIZES = 'bank 5x3 · tower round 3 wide, tall · stable 7x3 · well 1x1 · forge 4x2'
TAKES = {
 'a': dict(title='Take A: same ring, right sizes', view=(6, 5, 36, 36), sub='Today\'s layout and wall kept; every building resized in its spot. ' + SIZES,
   wall=('ell', 20.5, 20.5, 11.2, 12), gate=(20, 8.6), squares=[(20.5, 20.5, 4.2, 4.2)],
   paths=[[(20.5, 9), (20.5, 17)], [(15, 16), (17.5, 19)], [(25.5, 15.5), (23.5, 18.5)], [(14, 22), (17, 21)], [(20.5, 24), (20.5, 27)], [(23.5, 23), (26, 25)]],
   things=[('forge', 12, 13, 4, 2, 'Smith'), ('bank', 23, 12, 5, 3, 'Bank'), ('gems', 11, 17, 2, 1, ''), ('wagon', 11, 19, 2, 2, 'Marrow'),
           ('house', 12, 23, 4, 3, 'House'), ('well', 17, 26, 1, 1, ''), ('tower', 19, 27.2, 3, 2.6, 'Tower'), ('orb', 20, 24.6, 0.8, 0.8, ''),
           ('stable', 23.5, 25, 7, 3, 'Stable (3 stalls)'), ('paddock', 27, 15.5, 4, 6.5, 'Paddock'), ('hearth', 20, 20, 1, 1, '')],
   tour=[(12, 18), (14, 15.6), (25.5, 15.6), (13, 21.5), (19.5, 24.6), (27, 24.5)]),
 'b': dict(title='Take B: main street', view=(6, 4, 36, 38), sub='Taller town: a street from the gate down to the square, shops along it, the tower at the far end. ' + SIZES,
   wall=('rect', 9.5, 7.5, 31.5, 35.5), gate=(20, 7.4), squares=[(20.5, 23.5, 4.5, 3.8)],
   paths=[[(20.5, 8), (20.5, 20)], [(20.5, 27), (20.5, 29.5)], [(24.5, 23.5), (26, 29)]],
   things=[('gems', 16.5, 10.5, 2, 1, ''), ('forge', 13, 13, 4, 2, 'Smith'), ('house', 24, 9.5, 4, 3, 'House'), ('bank', 23, 15, 5, 3, 'Bank'),
           ('wagon', 13, 21.5, 2, 2, 'Marrow'), ('well', 17, 19, 1, 1, ''), ('garden', 16, 28, 9, 5, ''), ('tower', 19, 29.5, 3, 2.6, 'Tower'),
           ('orb', 20, 27.6, 0.8, 0.8, ''), ('stable', 24, 29.5, 7, 3, 'Stable (3 stalls)'), ('paddock', 11, 26, 5, 6, 'Paddock'), ('hearth', 20, 23, 1, 1, '')],
   tour=[(17.5, 12), (15, 15.6), (25.5, 18.6), (15.5, 22.5), (19.5, 27.6), (27.5, 28.8)]),
 'c': dict(title='Take C: bigger town, two quarters', view=(3, 3, 39, 40), sub='Wall pushed out ~4 tiles. North: market square round the hearth. Through an inner arch: the wizard\'s grounds. ' ,
   wall=('ell', 20.5, 21.5, 15, 15.5), gate=(20, 6.4), squares=[(20.5, 15.5, 5.2, 4.2)],
   paths=[[(20.5, 7), (20.5, 12)], [(20.5, 19.5), (20.5, 26.5)], [(14, 14), (16, 15)], [(26, 13), (25, 15)], [(20.5, 24), (27, 27)], [(12, 19), (15.5, 17.5)]],
   things=[('house', 12, 8.5, 4, 3, 'House'), ('house', 25, 8.5, 4, 3, 'House'), ('forge', 9.5, 13, 4, 2, 'Smith'), ('gems', 11, 17, 2, 1, ''),
           ('wagon', 13, 19.5, 2, 2, 'Marrow'), ('bank', 26, 13.5, 5, 3, 'Bank'), ('well', 17, 18, 1, 1, ''), ('hearth', 20, 15, 1, 1, ''),
           ('garden', 14, 23.5, 13, 0.5, ''), ('garden', 16, 26, 9, 7, ''), ('tower', 19, 29.5, 3, 2.6, 'Tower'), ('orb', 20, 25.4, 0.8, 0.8, ''),
           ('stable', 27, 25, 7, 3, 'Stable (3 stalls)'), ('paddock', 28, 29, 5, 4, 'Paddock')],
   tour=[(12, 18), (11.5, 15.6), (28.5, 16.6), (15.5, 20.5), (19.5, 25.4), (30.5, 28.5)]),
}

def lineup(out):
    """Today vs new sizes at real pixels (x3), a 15x18 hero for scale. Heights: today's from js/area.js; new ones are targets."""
    S = 3; GROUND = 130
    items = [('Bank', 48, 50, 80, 72), ('Wizard tower', 36, 80, 40, 128), ('Stable', 80, 40, 112, 46), ('Well', 30, 34, 16, 22), ('Forge', 48, 44, 64, 46)]
    Wd = 40 + sum(max(a, c) + 30 for _, a, _, c, _ in items) * 1
    im = Image.new('RGB', (Wd * S, (GROUND + 40) * S + 60), '#1e2a1a'); d = ImageDraw.Draw(im)
    d.text((10, 8), 'Sizes: today (grey) vs the new target (colour), real game pixels x3, hero 15x18 for scale', font=f_big, fill=C['text'])
    x = 20
    for name, w0, h0, w1, h1 in items:
        bx = x * S; gy = (GROUND + 20) * S + 30
        d.rectangle([bx, gy - h0 * S, bx + w0 * S, gy], fill='#55555c', outline='#888', width=2)
        d.rectangle([bx, gy - h1 * S, bx + w1 * S, gy], outline=C['tour'], width=3)
        d.text((bx + max(w0, w1) * S // 2, gy + 16), name, font=f_big, fill=C['text'], anchor='mm')
        d.text((bx + max(w0, w1) * S // 2, gy + 40), f'{w0}x{h0} -> {w1}x{h1} px', font=f_lab, fill='#c8c0a8', anchor='mm')
        x += max(w0, w1) + 24
    hx = (x - 4) * S; gy = (GROUND + 20) * S + 30
    d.rectangle([hx, gy - 18 * S, hx + 15 * S, gy], fill='#c8a070', outline='#111', width=2)
    d.text((hx + 22, gy + 16), 'Hero', font=f_big, fill=C['text'], anchor='mm')
    im = im.crop((0, 0, (x + 20) * S, im.height)); im.save(out)

if __name__ == '__main__':
    outdir, ver = sys.argv[1], sys.argv[2]
    for k, tk in TAKES.items(): draw_take(tk, os.path.join(outdir, f'{ver}-tb1-take-{k}.png'))
    lineup(os.path.join(outdir, f'{ver}-tb1-sizes.png'))
    print('ok')
