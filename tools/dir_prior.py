"""Card PB8 (Art 1, Dec 17): the Drowned Prior in 8 directions: standing, idle, walking, his lantern swing and his Grasp.
DRAFT, not in the game. Built from his approved front picture (MONASTERY_SPR.prior in js/data/sprites.js), colours never retyped.

Right-handed like every monster after the crypt skeleton (owner, Dec 15): the lantern hangs from his RIGHT hand, so from the front it is
on the viewer's left. The front view is his approved picture turned round, which puts it there and keeps every pixel of him.

Drawn on points: x = 0 the middle of his body, y = 0 his ground row (the drips under his hem).

MODEL SHEET, measured off the approved front, used in every view:
  29 rows. Hood top row -27, hood 16 px wide at the face rows (-22 .. -18), face rows -23 .. -19 (pale, two dead eyes, a dropped jaw),
  hood hangs to row -18, shoulders row -17, robe 19 px wide from the front, 17 on the diagonals, 14 from the side; weed strands down him;
  dark wet cloth from row -9 down; ragged hem row -2, drips (b) row 0. Lantern: 5 x 6 px, hung on a 4 px silver chain from his hand at
  row -14, 11 px out from his middle; the hand the same height in every view.
TOWARD or AWAY: face with two eyes = toward you, one eye at the hood's edge = side, no face and a seam down the hood = away.
LIGHT: a highlight one third in from the lit edge, dark on both edges (the approved front's own shading), the lit side always the left.
HIS WAY OF MOVING: drowned, he doesn't step: he slumps forward and drags, the hem sloshes and drips, the lantern swings behind his pace.
  python3 tools/dir_prior.py <out folder>   -> turntable.png and the owner's GIFs"""
import json, math, os, re, sys
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
_src = open(os.path.join(ROOT, 'js/data/sprites.js')).read()
_SPR = json.loads(re.search(r'const MONASTERY_SPR=(\{.*?\});', _src, re.S).group(1))
PAL = dict(json.loads(re.search(r'const MONASTERY_PAL=(\{.*?\});', _src, re.S).group(1))['prior'])
PAL.update({'g': '#6ab89a', 'G': '#c2ecda', 'X': '#e4fff4'})        # Grasp's ghost green, the approved cast's own colours
FRONT = [r[::-1] for r in _SPR['prior']]                            # turned round: lantern in his right hand
FSTEP = [r[::-1] for r in _SPR['priorstep']]
FX = 15                                                             # the body's middle column in FRONT (cols 5..24 after the turn)
ORDER = ['s', 'se', 'e', 'ne', 'n', 'nw', 'w', 'sw']
TOP = -28                                                           # row 0 of a 29-row picture

# ---------- the robe and hood, painted from silhouettes in the approved front's own vocabulary ----------
# rows 0..9 hood, 10..25 robe, 26 the torn hem, 27 drips. (L, R) = filled pixels, x from his middle. Hood slumps forward (side views).
def _sil(hood, body): return {**{r: hood[r] for r in range(10)}, **{r: body(r) for r in range(10, 26)}}
SIDE = _sil({0: (-2, 1), 1: (-3, 3), 2: (-4, 4), 3: (-5, 5), 4: (-5, 6), 5: (-5, 6), 6: (-5, 6), 7: (-5, 6), 8: (-5, 6), 9: (-5, 5)},
            lambda r: (-7, 4) if r == 10 else (-7, 5) if r < 18 else (-7, 6))
BACK = _sil({0: (-2, 2), 1: (-3, 3), 2: (-4, 4), 3: (-5, 5), 4: (-5, 5), 5: (-5, 5), 6: (-6, 5), 7: (-6, 5), 8: (-6, 6), 9: (-6, 6)},
            lambda r: (-9, 8) if r > 10 else (-8, 8))
DIAG = _sil({0: (-1, 3), 1: (-2, 4), 2: (-3, 5), 3: (-4, 5), 4: (-4, 6), 5: (-4, 6), 6: (-5, 6), 7: (-5, 6), 8: (-5, 6), 9: (-5, 6)},
            lambda r: (-8, 7) if r > 10 else (-7, 7))
HOOD_END = 9


def paint(sil, weeds, edge_weed=True):
    """The front's shading: robe dark on both edges (3 px on the left, 2 on the right), one lit column a quarter in; the hood lighter;
    from row 18 the wet cloth (W left of the weed strand, w right of it); weed on both edges of the shoulders, two strands lower down."""
    g = {}
    for r, (L, R) in sil.items():
        w = R - L
        for x in range(L, R + 1):
            t = (x - L) / max(1, w)
            if r <= HOOD_END:
                c = 'h' if x <= L + 1 or x >= R - 1 else 'H' if r < 3 or t < 0.75 else 'h'
                if x == R and r >= 3: c = 'd'
            elif r < 18:
                h0, h1 = sil[HOOD_END]
                c = 'd' if x <= L + 2 or x >= R - 1 else 'H' if x == L + 4 and r < 15 else 'h'
                if r == 10 and h0 <= x <= h1: c = 'd'                       # the hood's shadow where it falls on his shoulders
            else:
                c = 'd' if x == L or x == R else 'W' if x < L + 2 + weeds[0][0] - L and x > L else 'w'
            g[(x, r)] = c
    if edge_weed:
        for r in range(9, 18):
            L, R = sil[r]
            if r >= 10: g[(R, r)] = 'v' if r % 4 else 'V'
            if r >= 11: g[(L, r)] = 'v'
    for x, r0, r1 in weeds:
        for r in range(r0, r1 + 1):
            if (x, r) in g: g[(x, r)] = 'V' if (r - r0) % 6 == 0 else 'v'
    return g


def hem(g, sil, beat, drip=True):
    """The torn hem (row 25 a few gaps, row 26 the rags) and the drips under it (row 27): rags and drips move with the beat."""
    L, R = sil[25]
    for x in range(L, R + 1):
        g[(x, 26)] = 'k' if (x + beat) % 4 else 'b'
        if (x + beat) % 3 == 0 and L < x < R: g[(x, 25)] = 'k'
    if drip:
        for x in range(L + 2, R, 5): g[(x + beat % 2, 27)] = 'b'
    return g


def outline(g):
    o = dict(g)
    for (x, y), c in g.items():
        if c == 'k': continue
        for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if q not in g: o[q] = 'k'
    return o


def put(g, rows, x0, y0, skip='.'):
    for j, row in enumerate(rows):
        for i, c in enumerate(row):
            if c != skip: g[(x0 + i, y0 + j)] = c


def face(g, rows, x0, y0, rim=None):
    put(g, rows, x0, y0)
    if rim: put(g, rim, x0, y0 - 1)


def side_body():
    g = paint(SIDE, [(-4, 18, 25), (2, 19, 25)])
    for r in range(3, 9): g[(6, r)] = 'h'                                # the hood's front rim
    put(g, ["ffp", "fep", "fpP", "ffp", "fpf"], 3, 4)                    # the face set back in the hood, one eye at its edge, jaw hanging
    g[(4, 9)] = 'f'; g[(5, 9)] = 'f'
    return g


def diag_body():
    g = paint(DIAG, [(-5, 18, 25), (2, 19, 25)])
    put(g, ["fpppf", "fefPe", "fppPP", "fpPff", "ffpff", "hfqpf"], 0, 4)   # the front's face turned a quarter: the far eye at the hood's edge
    for r in range(3, 10): g[(6, r)] = 'd'
    return g


def back_body(diag=False):
    sil = DIAG if diag else BACK
    g = paint(sil, [(-6, 18, 25), (3, 19, 25)] if not diag else [(-5, 18, 25), (3, 19, 25)])
    seam = 1 if diag else 0
    for r in range(1, 10): g[(seam, r)] = 'd'                              # the hood's back seam
    for r in range(4, 10): g[(seam - 1, r)] = 'h' if r % 2 else 'H'
    for x in range(sil[9][0] + 1, sil[9][1]): g[(x, 9)] = 'd'               # where the hood falls on his shoulders
    if diag:                                                               # a sliver of hood rim and cheek on the side he faces
        R = sil[6][1]
        for r in range(4, 9): g[(R, r)] = 'f'
        g[(R, 6)] = 'P'
    return g


def front_body(step=0):
    rows = FSTEP if step else FRONT; g = {}
    for y, row in enumerate(rows):
        for i, c in enumerate(row):
            if c != '.': g[(i - FX, y - 1)] = c
    for (x, y) in [q for q in g if q[0] < -10]:                    # the lantern, chain and hand come off: drawn as their own layer
        del g[(x, y)]
    for y in range(12, 26):                                        # mend the robe's edge where the hand and lantern were
        row = [x for x, yy in g if yy == y and g[(x, yy)] != 'k']
        if not row: continue
        L = min(row)
        for x in range(-10, L): g[(x, y)] = 'v' if x == -10 and y < 18 else 'd'
    for q in [q for q, c in g.items() if c == 'k' and q[1] < 25]: del g[q]
    return g


BASE = {'s': front_body, 'se': diag_body, 'e': side_body, 'ne': lambda: back_body(True), 'n': back_body}


def mirror(g, relight=True):
    o = {}
    for (x, y), c in g.items(): o[(-x, y)] = c
    if relight:                                                    # keep the light on the left: swap highlight to the other third
        rows = {}
        for (x, y) in o: rows.setdefault(y, []).append(x)
        for y, xs in rows.items():
            L, R = min(xs), max(xs)
            for x in xs:
                c = o[(x, y)]
                if c in 'hH' and y <= HOOD_END or c in 'hH' and y < 19:
                    t = (x - L) / max(1, R - L); o[(x, y)] = 'H' if 0.2 <= t <= 0.4 and (y <= HOOD_END or y < 14) else 'h'
                elif c in 'wW':
                    t = (x - L) / max(1, R - L); o[(x, y)] = 'W' if 0.2 <= t <= 0.4 else 'w'
    return o


def body(v, beat=0):
    if v == 's': g = front_body(beat % 2)
    elif v in BASE: g = BASE[v]()
    else: g = mirror({'nw': BASE['ne'], 'w': BASE['e'], 'sw': BASE['se']}[v]())
    if v != 's':
        sil = {r: (min(x for x, y in g if y == r), max(x for x, y in g if y == r)) for r in range(0, 26)}
        hem(g, sil, beat)
    return g


# ---------- the arm, chain and lantern ----------
LANTERN = ["kLLLk", "klzlk", "klylk", "klYlk", "kLLLk", ".kLk.", "..k.."]
LANTERN_LIT = ["kLLLk", "klGlk", "klXlk", "klGlk", "kLLLk", ".kLk.", "..k.."]
# where his right hand rests, per view (x, y from the top); FAR = the hand is behind his body
HAND = {'s': (-12, 13), 'se': (-9, 13), 'e': (3, 14), 'ne': (9, 13), 'n': (10, 13), 'nw': (10, 13), 'w': (-6, 14), 'sw': (-10, 13)}
# The camera looks from the south: facing east his right side is toward you (near), facing west it is away (far, behind him).
FAR = {'w', 'nw', 'sw'}
SHOULDER = {'s': (-9, 11), 'se': (-7, 11), 'e': (0, 11), 'ne': (7, 11), 'n': (8, 11), 'nw': (6, 11), 'w': (0, 11), 'sw': (-7, 11)}


def line(a, b):
    n = max(abs(b[0] - a[0]), abs(b[1] - a[1]), 1)
    return [(round(a[0] + (b[0] - a[0]) * i / n), round(a[1] + (b[1] - a[1]) * i / n)) for i in range(n + 1)]


def arm(g, v, hand, sway=0, chain=4, lit=False, under=None):
    """Sleeve from the shoulder to the hand, the pale hand, the silver chain hanging straight down (or out along `under` when swung)
    and the lantern, always upright. Drawn over the body, or behind it when the hand is on his far side."""
    far = v in FAR; layer = {}
    sh = SHOULDER[v]
    for p in line(sh, hand):
        for q in (p, (p[0], p[1] + 1)): layer[q] = 'h'
    layer[hand] = 'p'; layer[(hand[0], hand[1] + 1)] = 'P'
    end = under if under is not None else (hand[0] + sway, hand[1] + chain)
    for p in line((hand[0], hand[1] + 2), end)[:-1]: layer[p] = 's' if p[1] % 2 else 'S'
    put(layer, LANTERN_LIT if lit else LANTERN, end[0] - 2, end[1])
    lay(g, layer, behind=far)
    return g


def lay(g, layer, behind=False):
    for q, c in layer.items():
        if behind and q in g and g[q] != 'k': continue
        if c == '.': continue
        g[q] = c
    return g


def figure(v, beat=0, dn=0, sway=0, lit=False):
    g = body(v, beat)
    if dn:                                                         # slump: everything above the wet hem sinks a pixel
        g = {(x, y + (1 if y < 19 else 0)): c for (x, y), c in g.items() if not (y == 18 and False)}
    hx, hy = HAND[v]
    return outline(arm(g, v, (hx, hy + dn), sway, lit=lit))


# ---------- moves ----------
IDLE_MS = [330, 220, 550, 220, 330, 220, 550, 220]
def idle(v): return [figure(v, i // 2 % 2, dn=(1 if i in (2, 3) else 0), sway=(0, 1, 1, 0, 0, -1, -1, 0)[i]) for i in range(8)]
def walk(v): return [figure(v, b, dn=(1, 0, 1, 0)[b], sway=(-1, 0, 1, 0)[b]) for b in range(4)]

FWD = {'s': (0, 1), 'se': (1, 1), 'e': (1, 0), 'ne': (1, -1), 'n': (0, -1), 'nw': (-1, -1), 'w': (-1, 0), 'sw': (-1, 1)}


# Swing keyframes per view: (hand, lantern) for wind, smear, hit, rec. Underarm: back, up under the arm, out level onto you, back down.
# Toward the camera (s) "out" is lower on the screen and over his robe; away (n) it goes up past his shoulder, behind him.
SWING_KEYS = {'s': [((-13, 10), (-16, 9)), ((-10, 15), (-8, 19)), ((-6, 16), (-3, 18)), ((-11, 14), (-12, 18))],
              'n': [((11, 15), (12, 19)), ((10, 11), (12, 9)), ((8, 8), (9, 3)), ((10, 12), (11, 16))]}


def swing(v):
    """Underarm: the lantern goes back, comes up under the arm and out level onto you, then drops back down. It never tilts."""
    fx, fy = FWD[v]; hx, hy = HAND[v]; f = {}
    if v in SWING_KEYS: K = SWING_KEYS[v]
    else:
        back = (hx - 3 * fx, hy + 2 - 2 * fy)
        out = (hx + 4 * fx, hy - 1 + 2 * fy)
        K = [(back, (back[0] - 2 * fx, back[1] + 3)), ((hx + 2 * fx, hy - 1 + fy), (hx + 7 * fx, hy + 1 + fy)),
             (out, (out[0] + 5 * fx, out[1] + 1 + fy)), ((hx + fx, hy), (hx + 3 * fx, hy + 4))]
    def pic(hand, end, beat, dn):
        g = body(v, beat)
        if dn: g = {(x, y + (1 if y < 19 else 0)): c for (x, y), c in g.items()}
        return outline(arm(g, v, hand, under=end))
    for k, (hand, end), beat, dn in zip(('wind', 'smear', 'hit', 'rec'), K, (0, 1, 1, 0), (0, 1, 1, 0)): f[k] = pic(hand, end, beat, dn)
    return f


def grasp(v):
    """Grasp: he lifts the lantern high and it burns ghost green while the bar fills (4 frames, a slow pulse), then thrusts it down."""
    hx, hy = HAND[v]; fx, fy = FWD[v]
    up = (hx + fx, hy - 6)
    hold = [outline(arm(body(v, 0), v, up, sway=0, chain=3, lit=i % 2 == 1)) for i in range(4)]
    down = (hx + 2 * fx, hy + 1)
    rel = [outline(arm({(x, y + (1 if y < 19 else 0)): c for (x, y), c in body(v, 1).items()}, v, down, chain=2, lit=True)),
           outline(arm(body(v, 0), v, (hx + fx, hy), chain=3, lit=False))]
    return {'h': hold, 'r': rel}


VIEWS = {v: {'stand': figure(v), 'idle': idle(v), 'walk': walk(v)} for v in ORDER}
SWINGS = {v: swing(v) for v in ORDER}
GRASPS = {v: grasp(v) for v in ORDER}
EATK = [0.66, 0.05, 0.08, 0.16]                                    # EATK_T.prior, js/anim.js
GRASP_T = 1.4; REL_T = [0.12, 0.14]

# ---------- pictures for review ----------
BG = (112, 122, 118); RGB = {k: tuple(int(h[i:i + 2], 16) for i in (1, 3, 5)) for k, h in PAL.items()}
CW, CH, GY = 44, 42, 36                                            # cell, ground row in the cell


def draw(im, g, ox, oy):
    for (x, y), c in g.items():
        if c in RGB:
            px, py = ox + CW // 2 + x, oy + GY - 27 + y
            if 0 <= px < im.width and 0 <= py < im.height: im.putpixel((px, py), RGB[c])


def cell(g):
    im = Image.new('RGB', (CW, CH), BG)
    draw(im, g, 0, 0)
    return im


GRID = {'nw': (0, 0), 'n': (1, 0), 'ne': (2, 0), 'w': (0, 1), 'e': (2, 1), 'sw': (0, 2), 's': (1, 2), 'se': (2, 2)}


def compass(frames):
    im = Image.new('RGB', (CW * 3, CH * 3), (40, 44, 42))
    for v, (c, r) in GRID.items(): im.paste(cell(frames[v]), (c * CW, r * CH))
    return im


def gif(path, frames, ms, k=6):
    fr = [f.resize((f.width * k, f.height * k), 0) for f in frames]
    fr[0].save(path, save_all=True, append_images=fr[1:], duration=ms, loop=0, disposal=1)


def clips(out):
    os.makedirs(out, exist_ok=True)
    tt = Image.new('RGB', (CW * 8, CH), BG)
    for i, v in enumerate(ORDER): tt.paste(cell(VIEWS[v]['stand']), (i * CW, 0))
    tt.resize((tt.width * 5, tt.height * 5), 0).save(os.path.join(out, 'turntable.png'))
    gif(os.path.join(out, 'idle.gif'), [compass({v: VIEWS[v]['idle'][i] for v in ORDER}) for i in range(8)], IDLE_MS)
    gif(os.path.join(out, 'walk.gif'), [compass({v: VIEWS[v]['walk'][i % 4] for v in ORDER}) for i in range(8)], 190)
    sw = ['wind', 'smear', 'hit', 'rec']; ms = [int(t * 1000) for t in EATK]
    st = compass({v: VIEWS[v]['stand'] for v in ORDER})
    gif(os.path.join(out, 'swing.gif'), [st] + [compass({v: SWINGS[v][k] for v in ORDER}) for k in sw], [500] + ms)
    gif(os.path.join(out, 'swing-slow.gif'), [st] + [compass({v: SWINGS[v][k] for v in ORDER}) for k in sw], [700] + [max(250, m * 3) for m in ms])
    gr = [compass({v: GRASPS[v]['h'][i] for v in ORDER}) for i in range(4)] * 2 + [compass({v: GRASPS[v]['r'][i] for v in ORDER}) for i in range(2)]
    gif(os.path.join(out, 'grasp.gif'), [st] + gr, [500] + [175] * 8 + [int(t * 1000) for t in REL_T])


if __name__ == '__main__':
    clips(sys.argv[1] if len(sys.argv) > 1 else '/tmp/prior8')
    print('ok')
