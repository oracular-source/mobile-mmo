"""Card M8 pilot (Art 2, Dec 16): the fen zealot, first of the chapel cult, in 8 directions: standing, walking and his sickle.
Same VIEWS / BITES / export() as tools/dir_skel.py, so tools/wolf_export.py can take it after the owner's OK. DRAFT, not in the game.
One body for the whole cult: BODY and the hems hold nothing in hand, so the ashcaller, chanter, mender and summoner only swap colours and
what they carry (the deacon is a size up, the Acolyte taller: their own sheets, same method).

MODEL SHEET, measured off the approved picture (REDO_SPR.zealot, read from the file, never retyped): body 17 wide, 21 rows, middle col 8.
  cowl rows 0-7, crown 3 px, 10 px wide at the eyes (row 5), the opening 4 px, two red eyes; mantle rows 8-9; rope belt row 12, its
  knotted tail rows 13-14; fold lines from row 15; hem 17 px on row 18; boots 2 px, rows 19-20. Light from the left.
  Sickle: handle 5 px, blade 4 px across, curling in toward his hood; hand on row 10-12.
His face sits 1 px right of his middle, so the approved picture is a three-quarter view.

HANDS (owner's rule, Dec 15): right-handed. The approved picture has the sickle on the viewer's right, so it is used MIRRORED as down-left
(SW), pixel for pixel: there his right hand is on the viewer's left. From behind it is on the viewer's right. Nothing else is a mirror of
a whole picture: the hand would swap.

TOWARD or AWAY at game size: two red eyes = toward you, one eye at the cowl's edge = side, no eyes and a long fold down the cowl = away.

REFERENCES, technique only (searched "pixel cultist hooded robe 4 directions", "video game cultist sickle"): from the side the cowl's point
sits behind the crown and the robe is narrower; from behind the cowl is one plain mass with a single fold; a robe walks by its hem.
  python3 tools/dir_cult.py <out folder>   -> turntable.png, walk.png, attack.png and the owner's GIFs"""
import json, math, os, re, sys
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
PAL = {'k': '#0b0a0f', 'a': '#5a2a24', 'H': '#844a42', 'd': '#3a120e', 'D': '#230000', 'm': '#6c362e', 'f': '#100c0e', 'e': '#ff4a30', 's': '#a89c8c', 'r': '#9a8458', 'R': '#6e5c3a', 'u': '#4a3a2e', 'l': '#b0b0bc', 'L': '#7a7a86', 'o': '#5a4028', 'O': '#3a2a1c', 'g': '#ff8a3c', 'G': '#ffe0a0', 'n': '#a0802a', 'N': '#e0c070', 'w': '#e8e0c8', 'W': '#b8ae98', 'c': '#8a8690', 'z': '#6a6670', 'Z': '#9a96a0'}   # the old zealot's colours (his old pictures left js/data/sprites.js on Dec 16)
BW, MID, GROUND = 19, 9, 20
CW, CH, OX, OY = 51, 44, 17, 14
T = [0.39, 0.05, 0.07, 0.13]                     # EATK_T.zealot, js/anim.js: his wind-up stays


def mir(rows): return [r[::-1] for r in rows]


# ---- ROUND 2 body (owner, Dec 16: "make them a little bit more dynamic ... match Malrec a little bit more ... they're all really similar").
# Malrec's parts, at the bottom of the ladder: his soot-black cloak (same three blacks), here a torn half-cape, over a robe in the
# zealot's old rust, rope for a belt, no gold. Robe cut to the knee and ragged, so he has legs and can stride; every other cultist is long.
# 19 wide, middle col 9, trunk rows 0-16, legs rows 17-20 (the crypt skeleton's tested steps, in wrapped boots).
S = ["........kkk........", ".......kLBBk.......", "......kLLBBbk......", ".....kLBBBBBbk.....", ".....kLaaaaabk.....", ".....kBfefefbk.....",
     ".....kBfffffbk.....", "....kLBafffabbk....", "...kLLBBaaaBBbbk...", "..kLBBkHaaadkBBbk..", "..kLBkkHaaadkkBbk..", "..kBbkkrrRrrkkbbk..",
     "..kkkkHaaRaadkkkk..", "....kkHaaRaadkk....", ".....kHaaaaadk.....", ".....kHadaadak.....", ".....kdkadkadk....."]
SE = [".........kkk.......", "........kLBBk......", "......kkLLBBbk.....", ".....kLLBBBBBbk....", ".....kLBaaaaabk....", "....kLBBfefefbk....",
      "....kLBBfffffbk....", "....kLBBafffabk....", "...kLLBBBaaaBbbk...", "..kLLBBBkHaadkBbk..", "..kLBBBkkHaadkkbk..", "..kBBbbkkrRrrkkkk..",
      "..kkbbkkHaRaadk....", "....kkkHaaRaadk....", ".....kkHaaaaadk....", ".....kHaadaadak....", ".....kdakadkadk...."]
E = [".........kkk.......", ".......kkLBBk......", "......kLLBBBBk.....", ".....kLLBBBBaak....", ".....kLBBBBaffk....", ".....kLBBBBafek....",
     ".....kLBBBBaffk....", ".....kLBBBBBaak....", "....kLLBBBBBBk.....", "...kLLBBBBBkadk....", "...kLBBBBBbkadk....", "..kLBBBBbbkrrk.....",
     "..kBBbbkkHaaadk....", "..kkkk.kHaaaadk....", "......kHaaaaadk....", "......kHadaadak....", "......kdkadkadk...."]
N = ["........kkk........", ".......kLBBk.......", "......kLLBBbk......", ".....kLBBbBBbk.....", ".....kLBBbBBbk.....", ".....kLBBbBBbk.....",
     ".....kLBBbBBbk.....", "....kLBBBbBBBbk....", "...kLLBBBBBBBbbk...", "..kLBBBBBbBBBBbbk..", "..kLBBBBBbBBBBbbk..", "..kLBBbBBBBBbBbbk..",
     "..kBBkbBBkBBbkBbk..", "..kkkkHkkaakkdkkk..", ".....kHaaaaadk.....", ".....kHadaadak.....", ".....kdkadkadk....."]
NE = [".........kkk.......", "........kLBBk......", "......kkLLBBbk.....", ".....kLLBBBbBbk....", ".....kLBBBBbBak....", "....kLBBBBBbBak....",
      "....kLBBBBBbBak....", "....kLBBBBBbBbk....", "...kLLBBBBBBBbbk...", "..kLBBBBBBbBBBbbk..", "..kLBBBBBBbBBBbbk..", "..kLBBbBBBBBbBbbk..",
      "..kBBkbBBkBBbkBbk..", "..kkkkHkkaakkdkkk..", ".....kHaaaaaadk....", ".....kHaadaadak....", ".....kdakadkadk...."]
# First try had the cloak's black on the hood too: it read as long hair. So the hood is his robe's rust with a peak, like Malrec's cowl, and a
# hard edge at the collar; only the torn cape under it is black.
S[:8] = ['.........kk........', '........kHak.......', '.......kHaadk......', '......kHaaadk......', '.....kHdddddak.....', '.....kafefefdk.....', '.....kafffffdk.....', '....kHadfffdadk....']
SE[:8] = ['.........kk........', '........kHak.......', '.......kHaadk......', '......kHaaaadk.....', '.....kHaddddddk....', '....kHaadfefefk....', '....kHaadfffffk....', '....kdaaadfffdk....']
E[:8] = ['.......kkk.........', '......kHaakk.......', '......kHaaaak......', '.....kHaaaaaak.....', '.....kHaaaadffk....', '.....kHaaaadfek....', '.....kdaaaadffk....', '.....kddaaaadk.....']
N[:8] = ['.........kk........', '........kHak.......', '.......kHaadk......', '......kHaaadk......', '.....kHaadaadk.....', '.....kHaadaadk.....', '.....kHaadaadk.....', '....kdHaadaaddk....']
NE[:8] = ['.........kk........', '........kHak.......', '.......kHaadk......', '......kHaaaadk.....', '.....kHaaaadadk....', '....kHaaaaadadk....', '....kHaaaaadadk....', '....kdHaaaadadk....']
S, SE, E, N, NE = ([r.replace('L', 'C') for r in q] for q in (S, SE, E, N, NE))      # C = the cape's light edge (L is the sickle's steel)
BODY = {'s': S, 'se': SE, 'e': E, 'ne': NE, 'n': N, 'nw': mir(NE), 'w': mir(E), 'sw': mir(SE)}
PAL.update(B='#2e2127', b='#1a1216', C='#4b3742', U='#2e241c', u='#5a4838', a='#6e2c24', H='#9c4c3e', d='#471812', s='#b09a88')
import dir_skel as SK


def legs(v, beat):
    """The skeleton's leg rows (its last four), as boots: near leg lit, far leg dark. beat 0-3 = the walk, None = standing."""
    r = SK.LEGS[v]['st'] if beat is None else SK.LEGS[v]['walk'][beat]
    return [('..' + q + '..').replace('W', 'u').replace('w', 'u').replace('b', 'U') for q in r[2:]]


def hem(v, beat): return BODY[v] + legs(v, beat)
def dip(rows): return ['.' * BW] + rows[:13] + rows[14:]      # everything above the robe's skirt sinks a pixel as a foot lands


# ---- drawing on the work canvas ----
def blank(): return [['.'] * CW for _ in range(CH)]


def put(c, rows, x=0, y=0, lean=0):
    for j, r in enumerate(rows):
        for i, ch in enumerate(r):
            if ch != '.': c[OY + y + j][OX + x + i + (lean if j < 13 else 0)] = ch
    return c


def lay(c, px, under=False, rim=True):
    out = dict(px)
    if rim:
        for x, y in px:
            for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)): out.setdefault(q, 'k')
    for (x, y), ch in out.items():
        X, Y = OX + x, OY + y
        if 0 <= X < CW and 0 <= Y < CH and not (under and c[Y][X] != '.'): c[Y][X] = ch
    return c


def line(a, b):
    n = max(abs(b[0] - a[0]), abs(b[1] - a[1]), 1)
    return [(round(a[0] + (b[0] - a[0]) * i / n + 1e-6), round(a[1] + (b[1] - a[1]) * i / n + 1e-6)) for i in range(n + 1)]


def sleeve(*pts):
    """His arm: a 2 px sleeve (lit on top), the bare hand at the end."""
    px = {}
    for a, b in zip(pts, pts[1:]):
        for x, y in line(a, b): px[(x, y + 1)] = 'd'
    for a, b in zip(pts, pts[1:]):
        for q in line(a, b): px[q] = 'm'
    px[pts[-1]] = 's'
    return px


def sickle(hx, hy, deg, turn):
    """The same sickle at any angle for the swing: handle from the hand along deg (0 right, 90 up), the blade curling toward turn
    (+1 counter-clockwise, -1 clockwise), as long and as wide as the approved one."""
    d = math.radians(deg); u = (math.cos(d), -math.sin(d)); p = (-math.sin(d) * turn, -math.cos(d) * turn)      # p: the side it curls to
    px = {}
    for t in (-1, 0, 1, 2, 3): px[(round(hx + u[0] * t), round(hy + u[1] * t))] = 'o'
    cx, cy = hx + u[0] * 4.6 + p[0] * 2.4, hy + u[1] * 4.6 + p[1] * 2.4
    for i in range(0, 41):
        a = math.radians(-35 + 215 * i / 40); q = (round(cx - p[0] * 2.5 * math.cos(a) + u[0] * 2.5 * math.sin(a)), round(cy - p[1] * 2.5 * math.cos(a) + u[1] * 2.5 * math.sin(a)))
        if px.get(q) != 'o': px[q] = 'L' if i < 12 else 'l'
    px[(hx, hy)] = 's'
    return px


def sweep(cx, cy, r, w, a0, a1):
    """The cut: one solid crescent, pale inside, steel outside, thickest at a1 where the blade is."""
    px = {}; lo, hi = min(a0, a1), max(a0, a1)
    for y in range(-13, 26):
        for x in range(-16, 33):
            d = math.hypot(x - cx, y - cy); a = math.degrees(math.atan2(cy - y, x - cx)) % 360
            if a < lo - 1e-6: a += 360
            if a - 360 >= lo: a -= 360
            if not lo <= a <= hi: continue
            f = abs(a - a0) / (hi - lo); t = w * (0.2 + 0.8 * min(1, f * 1.4))
            if r - t <= d <= r: px[(x, y)] = 'w' if d < r - t * 0.5 else 'l'
    return px


# where the sickle rests: hand spot, which picture, behind the body?, the sleeve's points
# The sickle at rest (owner, Dec 16: going east and west "it looks like he's holding the sickle towards him ... it shouldn't be like that"; he
# picked the rounder one): always the swing's own sickle, tipped AWAY from him with the point outward, the same tilt in every view.
# hand, angle, which way it curls, behind the body?, the sleeve's points
HOLD = {'s': ((2, 12), 118, 1, 0, [(4, 10), (2, 12)]), 'se': ((2, 12), 118, 1, 0, [(4, 10), (2, 12)]), 'sw': ((2, 12), 118, 1, 0, [(6, 10), (2, 12)]),
        'e': ((14, 12), 38, -1, 0, [(8, 10), (11, 12), (14, 12)]), 'w': ((4, 12), 142, 1, 1, [(6, 11), (4, 12)]),
        'ne': ((16, 12), 58, -1, 0, [(14, 10), (16, 12)]), 'n': ((16, 12), 62, -1, 1, [(14, 10), (16, 12)]), 'nw': ((15, 12), 62, -1, 1, [(14, 10), (15, 12)])}


def figure(v, beat=None, down=False, turn=0):
    (hx, hy), deg, way, under, pts = HOLD[v]; rows = hem(v, beat); k = int(down)
    c = put(blank(), dip(rows) if down else rows)
    held = sickle(hx, hy + k, deg - turn * way, way); arm = {(x, y + k): ch for (x, y), ch in sleeve(*pts).items()}
    if under: return lay(lay(c, arm, True), held, True)
    return lay(lay(c, held), arm)


# Idle (owner: "add some flavor because everything else does"): he breathes, and rolls the sickle in his hand, out and back.
IDLE = [(0, 0), (0, 0), (1, 0), (1, 10), (1, 22), (0, 22), (0, 22), (0, 10), (1, 0), (1, 0)]
IDLE_MS = [320, 320, 320, 130, 130, 320, 320, 130, 320, 320]
def stand(v): return figure(v)
def walk(v): return [figure(v, b, d) for b, d in ((0, True), (1, False), (2, True), (3, False))]
def idle(v): return [figure(v, None, d, t) for d, t in IDLE]


def attack(v):
    """[wind, smear, hit, rec]. One chop: up over his shoulder with the point forward, down in an arc, the hook dragged through you."""
    f = {}
    if v in 'ew':
        s = 1 if v == 'e' else -1; far = s < 0    # going left his right arm is the far one, so it passes behind him
        X = lambda x: x if s > 0 else BW - 1 - x; F = lambda px: {(X(x), y): ch for (x, y), ch in px.items()}
        def pic(beat, lean, down, pts, hand, deg, cut=None):
            pts = [(x + 1, y) for x, y in pts]; hand = (hand[0] + 1, hand[1]); rows = hem(v, beat); c = put(blank(), dip(rows) if down else rows, lean=lean * s)
            lay(c, F(sickle(*hand, deg, -1)), far); lay(c, F(sleeve(*pts, hand)), far)
            return lay(c, F(cut), True, False) if cut else c
        f['wind'] = pic(None, -1, False, [(7, 10), (10, 5)] if not far else [(8, 9), (12, 5)], (9, -1) if not far else (12, 0), 112)
        f['smear'] = pic(2, 1, True, [(8, 10), (12, 8)], (16, 6), 8, sweep(10, 7, 15, 5, 105, 12)) if not far else \
            pic(2, 1, True, [(8, 11), (12, 11)], (16, 9), 8, sweep(10, 10, 15, 5, 105, 12))     # the far arm comes out below his cowl, not out of his face
        f['hit'] = pic(2, 1, True, [(8, 10), (12, 12)], (15, 13), -30)
        f['rec'] = pic(None, 0, False, [(7, 10), (10, 12)], (14, 12), 35)
    elif v == 's':
        def pic(beat, down, pts, hand, deg, turn, cut=None):
            pts = [(x + 1, y) for x, y in pts]; hand = (hand[0] + 1, hand[1]); rows = hem(v, beat); c = put(blank(), dip(rows) if down else rows)
            if cut: lay(c, cut, False, False)
            lay(c, sickle(*hand, deg, turn)); lay(c, sleeve(*pts, hand)); return c
        f['wind'] = pic(None, False, [(4, 9), (1, 5)], (0, 1), 100, -1)
        f['smear'] = pic(0, True, [(4, 10), (2, 12)], (5, 15), 268, 1, sweep(9, 8, 13, 5, 160, 268))
        f['hit'] = pic(0, True, [(4, 10), (5, 13)], (9, 15), 300, 1)
        f['rec'] = pic(None, False, [(4, 10), (2, 12)], (1, 12), 125, -1)
    else:
        def pic(beat, pts, hand, deg, turn, cut=None, lean=0):
            pts = [(x + 1, y) for x, y in pts]; hand = (hand[0] + 1, hand[1]); c = put(blank(), hem(v, beat), lean=lean)
            lay(c, sleeve(*pts, hand), True); lay(c, sickle(*hand, deg, turn), True)
            return lay(c, cut, True, False) if cut else c
        f['wind'] = pic(None, [(13, 9), (16, 5)], (16, 2), 62, 1, lean=1)
        f['smear'] = pic(2, [(12, 9), (13, 3)], (9, -3), 128, 1, sweep(9, 7, 15, 5, 15, 128))
        f['hit'] = pic(2, [(12, 8), (8, -1)], (3, 0), 165, 1, lean=-1)
        f['rec'] = pic(None, [(13, 10), (15, 8)], (16, 7), 80, 1)
    return f


VIEWS = {v: {'stand': stand(v), 'walk': walk(v), 'idle': idle(v)} for v in BODY}
BITES = {v: attack(v) for v in 'ewsn'}


def crop(c, x0, x1, y1=None):
    ys = [y for y, q in enumerate(c) if set(q) != {'.'}]
    return [''.join(q[x0:x1]) for q in c[ys[0]:(y1 if y1 is not None else ys[-1]) + 1]]


def export():
    L, R, g = OX - 10, OX + BW + 10, OY + GROUND; b = {}
    v = {k: {'stand': crop(V['stand'], L, R, g), 'walk': [crop(f, L, R, g) for f in V['walk']]} for k, V in VIEWS.items()}
    for k, F in BITES.items():
        b[k] = {}
        for n, c in F.items():
            xs = [x for q in c for x, ch in enumerate(q) if ch != '.']; ys = [y for y, q in enumerate(c) if set(q) != {'.'}]
            b[k][n] = {'rows': crop(c, min(xs), max(xs) + 1), 'ox': min(xs) - L, 'by': max(ys) - g}
    patch = __import__('wolf_export').patch      # his idle in every view, saved as what differs from the stand
    for k, V in VIEWS.items(): v[k]['idle'] = [patch(v[k]['stand'], crop(f, L, R, g)) for f in V['idle']]
    return {'por': 1, 'pal': PAL, 't': T, 'v': v, 'b': b, 'ms': IDLE_MS}


BG = (112, 138, 92, 255)
RGB = {k: tuple(int(h[i:i + 2], 16) for i in (1, 3, 5)) + (255,) for k, h in PAL.items()}
ORDER = ['s', 'se', 'e', 'ne', 'n', 'nw', 'w', 'sw']
PLACE = {'nw': (0, 0), 'n': (1, 0), 'ne': (2, 0), 'w': (0, 1), 'e': (2, 1), 'sw': (0, 2), 's': (1, 2), 'se': (2, 2)}


def img(c):
    im = Image.new('RGBA', (len(c[0]), len(c)), (0, 0, 0, 0)); p = im.load()
    for y, r in enumerate(c):
        for x, ch in enumerate(r):
            if ch != '.': p[x, y] = RGB[ch]
    return im


def sheet(path, grid, k, box=(0, 0, CW, CH)):
    w, h = box[2] - box[0], box[3] - box[1]; s = Image.new('RGBA', (w * k * max(map(len, grid)), h * k * len(grid)), BG)
    for j, row in enumerate(grid):
        for i, c in enumerate(row): s.alpha_composite(img(c).crop(box).resize((w * k, h * k), Image.NEAREST), (i * w * k, j * h * k))
    s.save(path); return s


def gif(path, frames, ms):
    """Merge equal neighbours, one shared palette, no dithering."""
    F, D = [], []
    for f, d in zip(frames, ms):
        f = f.convert('RGB')
        if F and F[-1].tobytes() == f.tobytes(): D[-1] += d
        else: F.append(f); D.append(d)
    tall = Image.new('RGB', (F[0].width, F[0].height * len(F)))
    for i, f in enumerate(F): tall.paste(f, (0, i * f.height))
    q = tall.quantize(255, dither=Image.Dither.NONE); Q = [f.quantize(palette=q, dither=Image.Dither.NONE) for f in F]
    Q[0].save(path, save_all=True, append_images=Q[1:], duration=[int(round(d / 10)) * 10 for d in D], loop=0, optimize=False)


def compass(get, k=8, cw=38, ch=31):
    s = Image.new('RGBA', (cw * 3, ch * 3), BG)
    for v, (i, j) in PLACE.items(): s.alpha_composite(img(get(v)).crop((OX + MID - 19, OY - 6, OX + MID + 19, OY + 25)), (i * cw, j * ch))
    return s.resize((s.width * k, s.height * k), Image.NEAREST)


def clips(out, name):
    gif(out + '/%s-walk.gif' % name, [compass(lambda v: VIEWS[v]['walk'][i]) for i in range(4)], [170, 170, 160, 170])
    gif(out + '/%s-stand.gif' % name, [compass(lambda v: VIEWS[v]['idle'][i]) for i in range(len(IDLE))], IDLE_MS)
    A, D = [], []
    for step, ms in (('stand', 700), ('wind', T[0] * 1000), ('smear', T[1] * 1000), ('hit', T[2] * 1000), ('rec', T[3] * 1000), ('stand', 660)):
        s = Image.new('RGBA', (CW * 2, 40 * 2), BG)
        for v, (i, j) in {'n': (0, 0), 's': (1, 0), 'w': (0, 1), 'e': (1, 1)}.items():
            s.alpha_composite(img(VIEWS[v]['stand'] if step == 'stand' else BITES[v][step]).crop((0, 2, CW, 42)), (i * CW, j * 40))
        A.append(s.resize((s.width * 8, s.height * 8), Image.NEAREST)); D.append(ms)
    gif(out + '/%s-attack.gif' % name, A, D)


if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    for v, r in BODY.items(): assert len(r) == 17 and all(len(q) == BW for q in r), (v, [(i, len(q)) for i, q in enumerate(r) if len(q) != BW])
    t = sheet(out + '/turntable.png', [[VIEWS[v]['stand'] for v in ORDER[:4]], [VIEWS[v]['stand'] for v in ORDER[4:]]], 10, (7, 10, 46, 37))
    for j in range(2):
        for row in (0, 5, 8, 12, 18, 20):
            for x in range(0, t.width, 5): t.putpixel((x, (j * 27 + OY - 10 + row) * 10), (255, 80, 200, 255))
    t.save(out + '/turntable.png')
    sheet(out + '/walk.png', [[c for v in p for c in VIEWS[v]['walk']] for p in (('s', 'n'), ('se', 'sw'), ('e', 'w'), ('ne', 'nw'))], 5, (7, 10, 46, 37))
    sheet(out + '/attack.png', [[BITES[v][k] for k in ('wind', 'smear', 'hit', 'rec')] for v in 'ewsn'], 6)
    clips(out, 'zealot')
