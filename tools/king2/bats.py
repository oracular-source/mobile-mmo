"""KING2: the Skeleton King's bone bats redrawn to match take A (DRAFT, Dec 23, pictures only; nothing in the game changes).
Today's kbat is 9 x 6 (KING_FX.bat). The new one is 15 wide (a player's width) and 10 tall: a bat skull with fangs and his
purple eyes, a little ribcage, wings of bare finger bones with ragged, torn dark membrane, a soul wisp trailing under it.
Frames: the game's 4 flap frames (up, mid, flat, down; cycle up-mid-flat-down-flat-mid) + a new 'dive' (wings swept back) for
the swoop's bite. Drawn at true size, symmetric front-on (they're seen from above/front in the 3/4 view), light from the top left.
  python3 tools/king2/bats.py -> /tmp/king2/moves/bats_fly.gif, bats_swoop.gif, bats_today.gif"""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from PIL import Image
from eng import Fig, poly, line, shift, K
from common import BG, hexrgb
OUT = '/tmp/king2/moves'
BW, BH, OX, OY = 21, 16, 10, 6          # canvas, where the skull's middle sits
PAL = {'k': K, 'd': '#140e1c', 'm': '#24182f', 'n': '#3a2850', 'N': '#56407a', 'B': '#c8bfa6', 'b': '#8c8272', 'W': '#ece4cc',
       'o': '#4e4658', 'e': '#d8b8ff', 'f': '#f4eee2'}
SKULL = [                               # x -3..3, y -4..5 around (OX, OY)
    "b.....b",
    "Bb...bb",
    ".WBBBb.",
    "BkeBekb",
    ".BBkBb.",
    ".fBBBf.",
    "..fkf..",
    "..BkB..",
    "..bkb..",
    "..b.b..",
]
EYES = [(-1, -1), (1, -1)]
ARM = {'up': 58, 'mid': 26, 'flat': 0, 'down': -38}
TIPS = [(8, -2), (8, 1), (6, 3)]        # finger tips in the flat pose (right wing), wrist (6, -2), shoulder (3, -1)


def rot(p, a, o=(3, -1)):
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); x, y = p[0] - o[0], p[1] - o[1]
    return (o[0] + x * c + y * s, o[1] - x * s + y * c)


def wing(a, fold=False):
    """Right wing: {px: colour}. Membrane between the finger bones, torn scallops in the trailing edge, a hole."""
    if fold: wr, tips = (4, 2), [(4, 7), (3, 8), (2, 7)]
    else: wr = rot((6, -2), a); tips = [rot(t, a) for t in TIPS]
    R = lambda p: (round(p[0]), round(p[1]))
    wr = R(wr); tips = [R(t) for t in tips]; sh = (3, -1); belly = (2, 3)
    mem = poly([(sh[0], sh[1] - .5), (wr[0] + .5, wr[1] - .5), (tips[0][0] + .5, tips[0][1]), (tips[1][0] + .5, tips[1][1] + .5),
                (tips[2][0], tips[2][1] + .5), (belly[0], belly[1] + .5)])
    for i in range(2):                                         # scallop notches between the tips
        mx = (tips[i][0] + tips[i + 1][0]) / 2; my = (tips[i][1] + tips[i + 1][1]) / 2
        ix = (mx * 2 + wr[0]) / 3; iy = (my * 2 + wr[1]) / 3
        mem -= {q for q in mem if math.hypot(q[0] - mx, q[1] - my) < math.hypot(ix - mx, iy - my) * .9}
    px = {}
    for q in mem: px[q] = 'd'
    hole = R(((wr[0] + tips[1][0] + tips[2][0]) / 3, (wr[1] + tips[1][1] + tips[2][1]) / 3 + .3))
    if hole in px and not fold: px[hole] = 'd'
    for t in tips:
        for q in line(wr, t):
            px[q] = 'b'
            for n in ((q[0], q[1] + 1), (q[0] + 1, q[1])):
                if n in mem and px.get(n) == 'd': px[n] = 'm'
    for q in line(sh, wr):
        px[q] = 'B'
        if (q[0], q[1] + 1) in mem: px[(q[0], q[1] + 1)] = 'm'
    px[wr] = 'W'
    for t in tips: px[t] = 'B'
    return px


def bat(name, wisp=0):
    f = Fig(BW, BH); gl = {}
    fold = name == 'dive'; a = ARM.get(name, 0); r = wing(a, fold); px = dict(r)
    for (x, y), c in r.items(): px[(-x, y)] = {'N': 'n', 'B': 'b', 'W': 'B'}.get(c, c) if c in 'NBW' else c   # left wing, a shade darker
    for (x, y), c in r.items():                               # but the left one is nearer the light: swap back
        px[(-x, y)] = c
        if c in 'Bb' and x > 0: px[(x, y)] = {'B': 'b', 'b': 'o'}[c]
    body = {}
    for j, row in enumerate(SKULL):
        for i, c in enumerate(row):
            if c != '.': body[(i - 3, j - 4)] = c
    f.draw({(OX + x, OY + y): PAL[c] for (x, y), c in px.items() if (x, y) not in body}, 'wing')
    f.draw({(OX + x, OY + y): PAL[c] for (x, y), c in body.items()}, 'skull', edge=True)   # a black line keeps the skull off the wings
    f.outline()
    for e in EYES: gl[(OX + e[0], OY + e[1])] = PAL['e']
    for e in EYES:
        for q in ((e[0], e[1] - 1), (e[0] - 1, e[1]) if e[0] < 0 else (e[0] + 1, e[1])): gl.setdefault((OX + q[0], OY + q[1]), ('#9a6aff', .35))
    tail = [(0, 7), (0, 8), (1, 9)] if not fold else [(0, -6), (-1, -7), (0, -8), (1, -9)]
    for i, (x, y) in enumerate(tail):
        gl[(OX + x + (wisp if i > 1 else 0), OY + y)] = ('#b48cff', .6 - i * .12) if (OX + x, OY + y) not in f.c else ('#b48cff', .3)
    return f.img(gl)


FRAMES = ['up', 'mid', 'flat', 'down']; CYCLE = ['up', 'mid', 'flat', 'down', 'flat', 'mid']


def today():
    import json
    s = open(os.path.join(HERE, '..', '..', 'js/data/king_fx.js')).read(); i = s.index('{', s.index('KING_FX'))
    import subprocess
    js = subprocess.run(['node', '-e', 'const fs=require("fs");const s=fs.readFileSync("js/data/king_fx.js","utf8");const M=eval("("+s.slice(s.indexOf("{",s.indexOf("KING_FX"))).replace(/;\\s*$/,"")+")");console.log(JSON.stringify(M.bat))'],
                        capture_output=True, text=True, cwd=os.path.join(HERE, '..', '..')).stdout
    B = json.loads(js); pal = dict(B['pal'], e=B['eyes']['swarm']); out = {}
    for n, rows in B['f'].items():
        im = Image.new('RGBA', (BW, BH), (0, 0, 0, 0)); x0 = (BW - len(rows[0])) // 2; y0 = OY - 2
        for y, r in enumerate(rows):
            for x, c in enumerate(r):
                if c != '.': im.putpixel((x0 + x, y0 + y), hexrgb(pal[c]) + (255,))
        out[n] = im
    return out


def on_bg(im, k=6, size=None):
    W, H = size or im.size; b = Image.new('RGB', (W, H), BG); b.paste(im, ((W - im.width) // 2, (H - im.height) // 2), im)
    return b.resize((W * k, H * k), Image.NEAREST)


def save_gif(path, frames, ms):
    strip = Image.new('RGB', (frames[0].width, frames[0].height * len(frames)))
    for i, o in enumerate(frames): strip.paste(o, (0, i * o.height))
    P = strip.quantize(255, dither=Image.Dither.NONE); q = [o.quantize(palette=P, dither=Image.Dither.NONE) for o in frames]
    q[0].save(path, save_all=True, append_images=q[1:], duration=ms, loop=0, disposal=1)


def swoop_frames():
    """A bat circling a player-sized target and diving in to bite, at true size on a 64 x 44 floor, its shadow on the floor."""
    from common import warrior
    pl = warrior(); out = []; N = 24; tx, ty = 32, 30
    for i in range(N):
        t = i / N * 2 * math.pi; dive = 15 <= i <= 17
        r = 20 if not dive else [12, 6, 10][i - 15]
        x = tx + math.cos(t) * r * 1.2; y = ty + math.sin(t) * r * .55
        sc = Image.new('RGBA', (64, 44), BG + (255,))
        from PIL import ImageDraw
        ImageDraw.Draw(sc).ellipse((tx - 6, ty - 1, tx + 6, ty + 1), fill=(24, 24, 30, 255))
        ImageDraw.Draw(sc).rectangle((round(x) - 2, round(y), round(x) + 2, round(y)), fill=(20, 18, 24, 255))
        b = bat('dive' if dive else CYCLE[i % 6], wisp=(i % 3) - 1)
        lift = 11 if not dive else 7
        front = y > ty
        if not front: sc.alpha_composite(b, (round(x) - OX, round(y) - lift - OY - 4))
        sc.alpha_composite(pl, (tx - 7, ty - pl.height + 1))
        if front: sc.alpha_composite(b, (round(x) - OX, round(y) - lift - OY - 4))
        out.append(sc.convert('RGB').resize((64 * 6, 44 * 6), Image.NEAREST))
    return out, [70] * N


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    save_gif(OUT + '/bats_fly.gif', [on_bg(bat(n, wisp=(i % 3) - 1), 6, (23, 19)) for i, n in enumerate(CYCLE)], 70)
    T = today(); save_gif(OUT + '/bats_today.gif', [on_bg(T[n], 6, (23, 19)) for n in CYCLE], 70)
    fr, ms = swoop_frames(); save_gif(OUT + '/bats_swoop.gif', fr, ms)
    # one still: today vs new, every frame, 6x
    row = Image.new('RGB', (23 * 6 * 5, 19 * 6 * 2), BG)
    for i, n in enumerate(FRAMES + ['dive']):
        row.paste(on_bg(bat(n), 6, (23, 19)), (i * 138, 0))
        if n in T: row.paste(on_bg(T[n], 6, (23, 19)), (i * 138, 114))
    row.save('/tmp/king2/_bats.png'); print('ok')
