"""CRYPTDOOR1 (Art 2, Dec 20): the crypt's back way out in Wolfwood, 3 takes. DRAFT: js/ and the maps are not changed.
Owner: "change what the crypt exit looks like ... like a hole in the ground, or some stone ... a stone entrance that's worn down".

  python3 tools/cryptdoor/draw.py          -> /tmp/cryptdoor/{a,b,c}.png (1 px = 1 game px, see-through) + *_x5.png on flat needles
  python3 tools/cryptdoor/draw.py --film   -> also films the real Wolfwood: film_{today,a,b,c}.png (200x180 game px at 5x, true light)
  python3 tools/cryptdoor/draw.py --film b -> only that one

Coordinates: 0,0 = top-left of hill_face's footprint (tile 5,10; 144x96 px). The way in is tiles 9-10,16 = x 64..96 just under
y 96, so every opening is centred on x 80 (today's mouth sits 8 px left of its own exit).

  A  "worn stone doorway": a squat burial-vault front of crypt stone set in a low bank; sagging cracked lintel under a worn
     capstone, right jamb slumped outward, low broken wing walls, an iron gate hanging off its last hinge, steps into black.
  B  "stair in the ground": no hill. A stone-lined stairwell, broken kerb on three sides, treads going north and down into a
     low black doorway in the end wall, the cover slab toppled off to the right, roots and needles over the edge.
  C  "broken open vault": the ground fell into a small vault: torn sod, soil, a broken arch of vault stone over the dark,
     rubble down the right, a few steps left, a leaning grave marker on the lip.

  D  (round 2, owner: "a mixture of A and C ... the gate ... the mound of dirt ... a little bit more unearthed at the top"): take A
     with the top of its bank torn open: a ragged sod lip, bare soil over and beside the lintel, roots hanging out of it, a few
     stones working loose; the bank's edge crumbles into the needles. The gate's bars are 2 px (lit left, dark right).
  python3 tools/cryptdoor/draw.py --export -> js/data/cryptdoor.js (take D). The game draws it with ?cryptdoor=D.
  python3 tools/cryptdoor/draw.py --film d -> film_d.png through that switch, nothing swapped in the page.

How it's drawn (recipe): crypt stone is a few BIG dressed blocks placed by hand (8-20 px, no two alike, never a grid): lit
top row and left column, dark right and bottom, corners knocked off, a shade up or down per block, damp and moss at the foot.
Steps: a lit nosing on each tread's near edge, treads get shorter and a shade darker with each one down, broken by chips and
drifted needles, the last lost in near-black: the nosings are what say "stairs", the shrinking is what says "down". No light
inside. Scenery edges are the material's own darkest shade (no black outline). Light top left, shadows lean blue-purple.
References, technique only: the approved chapel front, Gnawbone's hole and boar cave recipes in this repo (web picture searches
for burial vaults and pixel crypt stairs were run but gave no usable pictures)."""
import asyncio, json, math, os, sys
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = '/tmp/cryptdoor'; T = 16
OX, OY, PW, PH = -24, -30, 196, 150

def hx(h): return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
C = {k: hx(v) for k, v in dict(
    s0='#15141d', s1='#23222e', s2='#343441', s3='#474855', s4='#5a5c68', s5='#72747b', s6='#8c8c8a',   # crypt stone, blue-grey
    e0='#120f14', e1='#1d181b', e2='#2b2322', e3='#3d3028', e4='#514031', e5='#66523c',                 # soil
    n0='#1c1b16', n1='#28261c', n2='#37362a', n3='#454030', n4='#5a4c33',                               # needles
    m0='#1b2619', m1='#28371f', m2='#374c2b', m3='#4b643a', m4='#627c49',                               # moss
    r1='#33271f', r2='#53402f', r3='#735c43', i0='#131217', i1='#25232b', i2='#3f3b42', i3='#6b5348', i4='#8a6a52', i5='#a58262',
    bk='#040306', b1='#0a090e', b2='#111018').items()}
S = ['s0', 's1', 's2', 's3', 's4', 's5', 's6']; E = ['e0', 'e1', 'e2', 'e3', 'e4', 'e5']

def ah(x, y, s):
    n = (int(x) * 374761393 + int(y) * 668265263 + int(s) * 2246822519) & 0xffffffff
    n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff
    return ((n ^ (n >> 16)) & 0xffff) / 65535.0

class Pic(dict):
    def p(s, x, y, c):
        if c is not None: s[(int(x), int(y))] = (C[c] if isinstance(c, str) else c) + (255,)
    def r(s, x, y, w, h, c):
        for j in range(h):
            for i in range(w): s.p(x + i, y + j, c)
    def shade(s, x, y, a):   # a soft shadow: darkens what is drawn, or lies see-through on the game's ground
        q = (int(x), int(y)); o = s.get(q); sh = (8, 7, 14)
        if o is None: s[q] = sh + (round(a * 20) * 255 // 20,)
        elif o[3] < 255: s[q] = sh + (max(o[3], int(a * 255)),)
        else: s[q] = tuple(int(o[i] * (1 - a) + sh[i] * a) for i in range(3)) + (255,)
    def image(s):
        im = Image.new('RGBA', (PW, PH), (0, 0, 0, 0))
        for (x, y), c in s.items():
            if 0 <= x - OX < PW and 0 <= y - OY < PH: im.putpixel((x - OX, y - OY), c)
        return im
    def rows(s): return [[x, y, '#%02x%02x%02x' % c[:3] if c[3] == 255 else 'rgba(%d,%d,%d,%.2f)' % (c[0], c[1], c[2], c[3] / 255)]
                         for (x, y), c in s.items() if 0 <= x - OX < PW and 0 <= y - OY < PH]

# ---- pieces
def block(P, x, y, w, h, b=3, seed=0, lean=0.0, sag=0.0, top=0, chip=1):
    """One dressed stone. top = rows of its upper face you see (lit); lean = x shift per row; sag = y shift per column."""
    for j in range(h):
        for i in range(w):
            cx, cy = min(i, w - 1 - i), min(j, h - 1 - j)
            if chip and cx + cy < (1 if ah(i > w / 2, j > h / 2, seed) < 0.6 else 2): continue
            v = b
            if j < top: v = b + 1 if j < top - 1 or i % 7 else b + 2
            elif j == top or i == 0: v = b + 1
            if j == h - 1 or i == w - 1: v = b - 2
            elif i == w - 2 and w > 6: v = b - 1
            t = ah(i // 2, j // 2, seed + 3)
            if v == b and t < 0.13: v -= 1
            elif v == b and t > 0.94: v += 1
            P.p(math.floor(x + i + lean * (h - j) + .5), math.floor(y + j + sag * i + .5), S[max(0, min(6, v))])

def crack(P, x, y, steps, seed):
    for k in range(steps):
        P.p(x, y, 's0')
        if ah(k, 0, seed) < 0.5 and P.get((x - 1, y)): P.p(x - 1, y, 's5')
        y += 1; x += (0, 1, -1, 1)[int(ah(k, 1, seed) * 4)]

def moss(P, x, y, w, seed, drip=3):   # a pad of moss sitting on an edge, with uneven tongues down the face
    for i in range(w):
        d = 1 + int(ah((x + i) // 2, 1, seed) * drip)
        for j in range(d): P.p(x + i, y + j, 'm3' if j == 0 and ah(x + i, 2, seed) < 0.6 else 'm2' if j < d - 1 else 'm1')

def root(P, x, y, path):   # a root following (dx,dy) legs, lit on top, dark under
    for dx, dy in path:
        n = max(abs(dx), abs(dy))
        for k in range(n):
            px, py = round(x + dx * k / n), round(y + dy * k / n)
            P.p(px + (1 if dy else 0), py + (0 if dy else 1), 'r1'); P.p(px, py, 'r3' if ah(px, py, 5) < 0.35 else 'r2')
        x += dx; y += dy

def fern(P, x, y, big=1):
    for dx, dy in ((-4, -2), (-3, -4), (0, -5), (3, -4), (4, -1)) if big else ((-2, -2), (0, -3), (2, -2)):
        n = max(abs(dx), abs(dy))
        for k in range(1, n + 1): P.p(x + round(dx * k / n), y + round(dy * k / n), 'm3' if k == n and dx <= 0 else 'm2' if k > 1 else 'm1')
    P.p(x, y, 'm0')

def litter(P, x0, x1, y0, y1, n, seed):   # fallen needles: 2 px dashes
    for k in range(n):
        x = x0 + int(ah(k, 1, seed) * (x1 - x0)); y = y0 + int(ah(k, 2, seed) * (y1 - y0)); c = 'n4' if ah(k, 3, seed) < 0.5 else 'n3'
        P.p(x, y, c); P.p(x + 1, y + (ah(k, 4, seed) < 0.4), c)

def chunk(P, x, y, w, h, b=3, seed=0):   # a fallen lump of dressed stone: flat lit top, darker front, own contact shadow
    for i in range(-1, w + 3): P.shade(x + i, y + h, .5); P.shade(x + i + 1, y + h + 1, .25)
    block(P, x, y, w, h, b, seed, top=max(1, h // 2))

def turf(P, inside, x0, x1, y0, y1, shade, seed):   # needles and moss in clumps, like Wolfwood's floor
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if not inside(x, y): continue
            v = shade(x, y) + (ah(x // 2, y // 2, seed) - 0.5) * 1.1
            g = ah(x // 4 + y // 5, y // 3, seed + 1) + (ah(x, y, seed + 2) - .5) * .5 < 0.36
            P.p(x, y, (['m0', 'm1', 'm2', 'm3'] if g else ['n0', 'n1', 'n2', 'n3'])[max(0, min(3, int(round(v))))])

def stairs(P, x0, x1, ys, narrow=0.0, base=4, seed=0):
    """Treads going north and down. ys = the near edge (nosing) of each, first = top step. Each a shade darker."""
    for k in range(len(ys) - 1):
        a, b = x0 + round(k * narrow), x1 - round(k * narrow); v = base - k * 0.75
        for y in range(ys[k + 1] + 1, ys[k] + 1):
            for x in range(a, b + 1):
                worn = abs(x - (x0 + x1) / 2) < (x1 - x0) * 0.22
                f = v + (1.1 if y == ys[k] else 0) + (0.4 if worn else -0.3) - (1.6 if y == ys[k + 1] + 1 else 0) - (0.8 if x > b - 3 else 0) - (1.2 if x < a + 2 else 0)
                f += (ah(x // 3, y // 2, seed + k) - 0.5) * 0.7
                if y == ys[k] and ah(x // 3, k, seed + 9) < 0.14: f -= 1.8      # a knocked nosing
                P.p(x, y, S[max(0, min(6, int(round(f))))] if f > -0.4 else 'b2' if f > -1.2 else 'bk')

# ---- A: the worn stone doorway
def take_a(d=False):   # d = take D: the torn-open top, crumbling edges, the stronger gate
    P = Pic(); s = 40
    top = lambda x: 26 + (30 * ((74 - x) / 66) ** 2 if x < 74 else 34 * ((x - 74) / 72) ** 2.4) + (ah(x // 5, 0, s) - .5) * 3
    bot = lambda x: 94 - (22 * max(0, (34 - x) / 26) ** 2 if x < 34 else 18 * max(0, (x - 116) / 28) ** 2) + (ah(x // 4, 9, s) - .5) * 2
    for x in range(20, 150):                                           # the bank's shadow, thrown right
        for k in range(3): P.shade(x + 3, bot(min(x, 143)) + k, .32 - k * .09)
    hill = lambda x, y: 8 <= x <= 144 and top(x) <= y <= bot(x)
    def sh(x, y):
        t = (y - top(x)) / max(1, bot(x) - top(x)); v = 2.0 - 1.5 * t - max(0, x - 84) * .008
        return 2.9 if y - top(x) < 2 and x < 90 else v
    turf(P, hill, 8, 144, 18, 97, sh, s)
    for x in range(8, 145):                                            # its edge crumbles into the needles
        for y in (round(top(x)), round(bot(x))):
            if ah(x, y, s + 4) < .4: P.pop((x, y), None)
    litter(P, 26, 128, 34, 88, 40, s + 5)
    if d:
        for x in range(4, 149):                                        # the edge breaks up: gaps inside it, crumbs outside it
            for e, way in ((top(x), 1), (bot(x), -1)):
                if not 8 <= x <= 144 and ah(x, 3, s) < .5: continue
                for k in range(-5, 6):
                    y = round(e + k * way); r = ah(x // 2, y, s + 7)
                    if k >= 0 and r < .55 - k * .1: P.pop((x, y), None)
                    elif k < 0 and r < .3 + k * .05: P.p(x, y, 'n3' if ah(x, y, s) < .3 else 'n1' if way > 0 else 'e2')
        # the torn top: bare soil from a ragged sod lip down to the stone, biggest right of the middle, through the skyline there
        tear = lambda x: 27 - 4 * (78 < x < 99) + (.55 * (66 - x) if x < 66 else 0) + max(0, x - 100) * 1.05 + (ah(x // 4, 5, s) - .5) * 7 + (ah(x // 2, 6, s) - .5) * 3
        for x in range(36, 128):
            t0 = max(tear(x), top(x) - 1)
            for y in range(round(t0), 80):
                if not hill(x, max(y, round(top(x)) + 1)): continue
                k = y - t0; v = 4.7 - k * .1 - max(0, x - 92) * .02 + (ah(x // 3, y // 2, s + 8) - .5) * 1.7
                if k < 1.5: v = .4                                     # dark right under the sod
                P.p(x, y, E[max(0, min(5, round(v)))])
            n = round(ah(x // 3, 8, s) * 5)                            # sod hanging over it in torn tongues, lit where it folds
            for j in range(-2, n):
                if hill(x, round(t0) + 2): P.p(x, round(t0) + j, 'm3' if j == -2 and x < 90 and ah(x, 9, s) < .6 else 'm2' if j < 1 else 'm1' if j < n - 1 else 'n1')
        for x, y, w, h, b in ((101, 34, 7, 5, 2), (50, 47, 6, 5, 2), (112, 47, 8, 6, 2)): chunk(P, x, y, w, h, b, s + x)   # stones working loose
        for k in range(26):                                            # clods and grit
            x = 46 + int(ah(k, 1, s + 9) * 74); y = round(max(tear(x), top(x)) + 4 + ah(k, 2, s + 9) * 14); P.p(x, y, 'e5'); P.p(x + 1, y + 1, 'e1')
    # soil cut round the front, darkest right against the stone
    for x in range(36, 126):
        t = 47 + abs(x - 80) * .62 + (ah(x // 3, 3, s) - .5) * 4
        for y in range(int(t), 95):
            if hill(x, y) and not (d and y < 66): P.p(x, y, E[1 if y < t + 2 else 2 if ah(x // 3, y // 2, s + 6) < .7 else 3])
    # wing walls: low, broken, stepping down away from the door
    for a in ((31, 80, 9, 15, 3, 3), (23, 87, 9, 8, 3, 4),
              (105, 72, 11, 10, 2, 5), (104, 82, 14, 13, 2, 6), (118, 85, 9, 10, 1, 7)): block(P, *a[:4], b=a[4], seed=a[5] + s, top=3)
    # the opening, then the steps: lit only where daylight gets in at the sill
    P.r(66, 58, 28, 38, 'bk')
    for x in range(66, 94): P.p(x, 63, 'b1'); P.p(x, 64, 'b1')
    stairs(P, 67, 93, [95, 89, 84, 80, 77, 75], .5, 3.6, s)
    # jambs: the left one still true, the right one slumped outward and broken
    block(P, 57, 80, 10, 15, 3, s + 11); block(P, 56, 69, 11, 11, 4, s + 12); block(P, 57, 60, 10, 9, 3, s + 13)
    block(P, 93, 82, 11, 13, 3, s + 14); block(P, 94, 73, 11, 10, 2, s + 15, lean=.2); block(P, 97, 64, 10, 10, 3, s + 16, lean=.22)
    for y in range(64, 95): P.p(67, y, 's1' if y > 84 else 's0'); P.p(92 + (y < 82) + (y < 73) * 2, y, 's3' if y > 70 else 's2')   # the reveals
    # the lintel, cracked through and sagging to the right; worn capstone over it with a cross cut in it
    block(P, 53, 50, 27, 11, 4, s + 20, sag=.08); block(P, 79, 52, 31, 11, 3, s + 21, sag=.11)
    crack(P, 79, 52, 10, s + 22); crack(P, 80, 53, 5, s + 23)
    block(P, 59, 38, 36, 13, 3, s + 24, sag=.05, top=3); block(P, 52, 44, 8, 7, 3, s + 25, top=2); block(P, 95, 45, 10, 8, 2, s + 26, top=2)
    P.r(76, 43, 2, 7, 's1'); P.r(73, 45, 8, 2, 's1'); P.r(78, 44, 1, 1, 's5'); P.r(78, 47, 1, 3, 's5'); P.r(73, 47, 3, 1, 's5')   # the cut cross
    for x in range(66, 94): P.shade(x, 63, .5); P.shade(x, 64, .3)
    # moss, roots, needles over the top
    moss(P, 58, 37, 13, s + 30, 4); moss(P, 84, 39, 11, s + 31, 5); moss(P, 52, 50, 9, s + 32, 5); moss(P, 98, 54, 9, s + 33, 4)
    moss(P, 31, 80, 7, s + 34, 4); moss(P, 107, 82, 10, s + 35, 4)
    root(P, 90, 36, [(4, 6), (3, 9), (-2, 8), (1, 6)]); root(P, 62, 35, [(-4, 5), (-3, 9), (2, 7)])
    # the gate: off its top hinge, swung out against the left jamb and leaning
    for y in range(61, 95):                                            # a dark hollow behind it so the bars stand out
        for x in range(39, 57):
            if x > 39 + ah(y // 3, 1, s) * 4 + max(0, 68 - y) * .9 and y > 62 + ah(x // 3, 2, s) * 3: P.p(x, y, 'e1' if ah(x // 2, y // 2, s + 41) < .6 else 'e2' if ah(x, y // 2, s + 42) < .5 else 'e0')
    if d:
        root(P, 69, 30, [(-3, 5), (2, 6), (-1, 6)]); root(P, 105, 41, [(2, 7), (-3, 8), (1, 9)]); root(P, 52, 40, [(-3, 6), (2, 6), (-2, 5)])
        root(P, 84, 29, [(9, 3), (6, 6), (5, 2)]); root(P, 113, 53, [(4, 6), (-1, 8)]); root(P, 97, 33, [(-2, 6), (2, 8)])
        gx, gy = 37, 60
        for j in range(36):
            L = gx + round(j * .1)
            for i in range(18):
                y = gy + j + round(i * .2); bar = i % 5 in (0, 1) and i < 17; rail = j in (5, 6, 18, 19, 31, 32) and i < 17
                if (i in (10, 11) and 20 <= j <= 29) or not (bar or rail): continue        # one bar rusted through
                c = ('i5' if ah(i, j // 3, s + 40) < .35 else 'i4') if (bar and i % 5 == 0) or j in (5, 18, 31) else 'i2'
                P.p(L + i, y, c)
        for i in (0, 5, 10, 15): y = gy + round(i * .2); P.p(gx + i, y - 1, 'i5'); P.p(gx + i, y - 2, 'i4'); P.p(gx + i - 1, y, 'i4'); P.p(gx + i + 2, y, 'i2')
    else:
        gx, gy = 40, 62
        for j in range(33):
            L = gx + round(j * .12)
            for i in range(15):
                y = gy + j + round(i * .2); bar = i in (0, 1, 5, 9, 13, 14); rail = j in (4, 5, 17, 28, 29)
                if (not bar and not rail) or (i == 9 and 19 <= j <= 26) or (rail and j == 17 and i > 9 and not bar): continue
                c = 'i4' if ah(i, j // 3, s + 40) < .3 else 'i3'
                if i in (1, 14) or j in (5, 29) and not bar: c = 'i2'
                P.p(L + i, y, c)
        for i in (0, 5, 9, 13): P.p(gx + i - 1, gy + 1 + round(i * .2), 'i3'); P.p(gx + i + 1, gy + 1 + round(i * .2), 'i3'); P.p(gx + i, gy - 1 + round(i * .2), 'i4')
    P.p(61, 90, 'i4'); P.p(62, 90, 'i3'); P.p(63, 90, 'i1'); P.r(58, 66, 3, 1, 'i3'); P.p(58, 67, 'i0')   # the last hinge, the torn one
    # fallen stones and forest at its foot (clear of the way in)
    chunk(P, 108, 91, 12, 8, 3, s + 50); chunk(P, 122, 95, 6, 5, 2, s + 51); chunk(P, 30, 95, 7, 5, 3, s + 52); P.p(100, 97, 's3'); P.p(101, 97, 's2')
    fern(P, 19, 92); fern(P, 128, 90); fern(P, 118, 58, 0); fern(P, 42, 48, 0); litter(P, 66, 95, 86, 97, 9, s + 60)
    return P

# ---- B: the stair in the ground
def take_b():
    P = Pic(); s = 140
    x0, x1, yt, yb = 61, 99, 38, 97            # the well
    # bare trodden soil and needles round it
    for y in range(yt - 14, yb + 7):
        for x in range(x0 - 20, x1 + 20):
            d = max(x0 - 9 - x, x - x1 - 9, yt - 9 - y, y - yb + 2) + (ah(x // 3, y // 3, s) - .5) * 9
            if d < 1: P.p(x, y, 'e2' if ah(x // 2, y // 2, s + 1) < .55 else 'n1' if ah(x // 2, y // 2, s + 2) < .6 else 'e3')
    P.r(x0, yt, x1 - x0 + 1, yb - yt + 1, 'bk')
    # side walls: thin inner faces, big stones, going dark as they go down (north end = deepest)
    for y in range(yt, yb + 1):
        for k in range(5):
            row = (y - yt + (k > 2)) // 11; v = 3.4 - (yb - y) * .05 - k * .3
            if (y - yt) % 11 == 10 or k == 4: v -= 1.4
            P.p(x1 - k, y, S[max(0, min(6, round(v + .3)))])            # the right wall faces the light
            P.p(x0 + k, y, S[max(0, min(6, round(v - 1.3)))])
    # end wall: courses of big stone with a low black doorway in it
    block(P, x0 + 1, yt, 17, 9, 2, s + 3); block(P, x0 + 18, yt, 20, 9, 2, s + 4); block(P, x0 + 2, yt + 9, 7, 13, 1, s + 5); block(P, x1 - 8, yt + 9, 7, 13, 2, s + 6)
    for y in range(yt + 9, yt + 24):
        for x in range(x0 + 9, x1 - 8):
            if y > yt + 9 or x0 + 11 < x < x1 - 10: P.p(x, y, 'b1' if y < yt + 11 else 'bk')
    block(P, x0 + 7, yt + 6, 25, 5, 3, s + 7); crack(P, x0 + 21, yt + 6, 5, s + 8)
    for x in range(x0 + 9, x1 - 7): P.p(x, yt + 11, 'b2')
    stairs(P, x0 + 5, x1 - 5, [yb, yb - 8, yb - 15, yb - 21, yb - 26, yb - 30, yb - 33, yb - 36], .35, 4.4, s)
    for y in range(yt, yb):                                            # the left kerb's shadow falls in on the steps
        for k in range(7 - (yb - y) // 20): P.shade(x0 + 5 + k, y, .4 - k * .05)
    # the kerb: big coping stones on three sides, standing a hand high, one gone on the left, one knocked askew
    for a in ((51, 27, 18, 13, 3, 1), (69, 29, 15, 10, 3, 2), (84, 26, 20, 13, 3, 3)): block(P, *a[:4], b=a[4], seed=s + 20 + a[5], top=6, sag=(.06, 0, -.04)[a[5] - 1])
    for a in ((50, 40, 11, 16, 3, 4), (52, 74, 9, 11, 3, 6), (50, 85, 12, 14, 3, 7), (100, 40, 10, 19, 3, 8), (100, 59, 11, 13, 2, 9)):
        block(P, *a[:4], b=a[4], seed=s + 20 + a[5], top=a[3] - 5)
    block(P, 103, 74, 10, 12, 3, s + 31, lean=.25, top=7); block(P, 100, 88, 11, 11, 3, s + 32, top=6)
    for j in range(57, 73):                                            # the missing stone: soil and roots spilling through
        for x in range(50, 64 + int(ah(j, 1, s) * 5)):
            if ah(x // 2, j // 2, s + 33) < .88: P.p(x, j, E[3 if x < 59 and ah(x // 2, j // 2, s + 34) < .5 else 2])
    for x, y, w, h in ((101, 26, 4, 4), (50, 26, 4, 3), (50, 53, 3, 4), (109, 41, 2, 5), (50, 95, 4, 4), (69, 29, 3, 2)):   # corners broken off
        for i in range(w):
            for j in range(h):
                if ah(i, j, s + x) < .8: P.p(x + i, y + j, 'e2' if ah(x + i, y + j, s) < .6 else 's1')
    crack(P, 94, 27, 11, s + 35); crack(P, 104, 46, 8, s + 36)
    root(P, 40, 60, [(12, 3), (9, 1), (4, 8), (1, 7)]); root(P, 44, 69, [(10, -2), (7, 2), (3, 7)])
    # the slab that covered it, toppled off to the right: long, one end on the kerb, cracked, a worn cross on it
    for y in range(48, 99):
        for x in range(112, 146): 
            if 0 <= (x - 116) + (y - 52) * .28 - 4 < 26 and y > 54: P.shade(x + 2, y + 2, .4)
    for j in range(42):
        for i in range(24):
            if min(i, 23 - i) + min(j, 41 - j) < 2 + (ah(i > 12, j > 20, s + 40) < .5): continue
            if 24 < j < 27 and i > 15: continue
            v = 3 + (i < 1 or j < 1) + (ah(i // 3, j // 3, s + 41) > .85) - (ah(i // 3, j // 3, s + 42) < .15)
            if i in (2, 21) and 2 < j < 39 or j in (2, 39) and 2 < i < 21: v = 2
            if j > 36: v -= 0
            P.p(round(116 + i - j * .22), 48 + j + round(i * .18), S[v])
    for i in range(1, 23):                                             # its thickness, on the near edge
        for k in range(4): P.p(round(116 + i - 42 * .22), 90 + k + round(i * .18) - (i in (1, 22)), S[1 if k < 3 else 0])
    for j in range(42): P.p(round(140 - j * .22), 52 + j, 's1'); P.p(round(141 - j * .22), 53 + j, 's0')
    for k in range(24): P.p(116 + k - 6, 72 + round(k * .18) + (k % 5 == 2) - (k % 7 == 3), 's0'); P.p(116 + k - 6, 71 + round(k * .18), 's4')
    for k in range(17): P.p(round(125 - k * .22), 55 + k, 's1'); P.p(round(126 - k * .22), 55 + k, 's1'); P.p(round(127 - k * .22), 55 + k, 's5')
    for k in range(11): P.p(119 + k, 59 + round(k * .18), 's1'); P.p(119 + k, 60 + round(k * .18), 's5')
    # moss and forest
    moss(P, 52, 28, 10, s + 50, 5); moss(P, 88, 29, 12, s + 51, 4); moss(P, 101, 60, 8, s + 52, 6); moss(P, 51, 87, 6, s + 53, 5); moss(P, 127, 80, 9, s + 54, 6); moss(P, 116, 49, 6, s + 55, 3)
    chunk(P, 40, 80, 8, 6, 3, s + 60); chunk(P, 44, 90, 5, 4, 2, s + 61); fern(P, 46, 52); fern(P, 108, 38); fern(P, 42, 98, 0); fern(P, 113, 97, 0)
    litter(P, 66, 95, 72, 97, 13, s + 62); litter(P, 38, 122, 22, 102, 34, s + 63)
    return P

# ---- C: the broken open vault
def take_c():
    P = Pic(); s = 240
    CX, CY, RX, RY = 82, 66, 40, 32
    def rad(x, y, g=0):
        dx, dy = (x + .5 - CX) / (RX + g), (y + .5 - CY) / (RY + g); a = math.atan2(dy, dx)
        return (abs(dx) ** 2.5 + abs(dy) ** 2.5) ** .4 / (1 + .07 * math.sin(3 * a + 1.1) + .05 * math.sin(5 * a + 2.2) + .035 * math.sin(11 * a))
    box = [(x, y) for y in range(20, 112) for x in range(28, 140)]
    hole = {q for q in box if rad(*q) <= 1 and q[1] <= 98}
    for (x, y) in box:                                                 # torn, slumped sod round it
        if (x, y) in hole: continue
        r = rad(x, y, 5 + 5 * ah(x // 4, y // 4, s))
        if r <= 1 and y < 101: P.p(x, y, 'e2' if ah(x // 2, y // 2, s + 1) < .5 else 'e3' if x < 90 else 'e1')
    for x in range(28, 140):                                           # the far wall: sod, dark topsoil, soil, black
        col = sorted(y for (xx, y) in hole if xx == x)
        if not col: continue
        t = col[0]; d = 13 + round(4 * ah(x // 5, 3, s))
        for y in col:
            k = y - t; v = 4 - k * .27 - max(0, x - 84) * .02 + (ah(x // 3, y // 2, s + 2) - .5) * 1.5
            P.p(x, y, ('m2' if ah(x // 4, 1, s) < .3 else 'n3' if ah(x, 1, s) < .5 else 'e4') if k < 1 else 'n1' if k == 1 else 'e0' if k == 2 else E[max(0, min(5, round(v)))] if k < d else 'b1' if k < d + 3 else 'bk')
    # the vault: a broken arch of big wedge stones in the far wall, its left foot standing, its right side fallen in
    ax, ay = 78, 68
    n = 7; stones = [(k, math.pi + k * math.pi / n) for k in range(n)]
    for (x, y) in hole:
        dx, dy = x + .5 - ax, (y + .5 - ay) * 1.08; q = math.hypot(dx, dy); a = math.atan2(dy, dx) % (2 * math.pi)
        if y < ay and q <= 17: P.p(x, y, 'b1' if q > 14 else 'bk')
        elif y >= ay and abs(dx) < 17: P.p(x, y, 'bk')
        if a >= math.pi and 17 < q <= 28 + (int((a - math.pi) / math.pi * n) % 2) * 1.6:
            f = (a - math.pi) / math.pi * n; k = int(f); f -= k
            if k == 6 or (k == 5 and q > 24): continue                 # the ones that fell
            v = 4.2 - k * .28 + (ah(k, 1, s + 3) - .5)
            if f < .1: v -= 2.2
            elif f < .2 and k < 4: v += .8
            if q > 26.5: v += .9
            if q < 18.4: v -= 1.7
            v += (ah(x // 2, y // 2, s + 4) - .5) * .8
            P.p(x, y, S[max(0, min(6, round(v)))])
    block(P, 50, 68, 12, 9, 3, s + 10); block(P, 51, 77, 10, 10, 2, s + 11); block(P, 97, 73, 11, 9, 2, s + 12)
    # steps down from the near lip, the right ends buried in rubble
    stairs(P, 64, 95, [97, 90, 84, 79, 75, 72], .8, 4.2, s)
    for y in range(72, 98): P.shade(64, y, .4); P.shade(65, y, .3)
    # rubble slide on the right, from the lip down onto the steps: soil with big broken stones in it
    for (x, y) in hole:
        if y > 58 and x > 97 - (y - 58) * .12 + (ah(x // 3, y // 3, s + 5) - .5) * 7:
            v = 1 + (y - 58) * .06 + (ah(x // 3, y // 2, s + 6) - .5) * 1.6; P.p(x, y, E[max(0, min(4, round(v)))])
    for a in ((100, 60, 9, 8, 2), (107, 65, 12, 10, 3), (96, 71, 9, 7, 2), (113, 76, 7, 6, 2), (98, 80, 9, 7, 3), (104, 83, 15, 11, 3), (95, 89, 9, 7, 3), (90, 94, 4, 3, 3)): chunk(P, *a[:4], b=a[4], seed=s + a[0])
    # the near lip left of the steps: soil and sod
    for (x, y) in hole:
        if y > 88 and x < 62: P.p(x, y, 'e1' if y < 91 else 'e2' if ah(x // 2, y // 2, s) < .6 else 'n2')
    # sod tongues and roots over the far edge
    for (x, y) in hole:                                                # the west side: soil slumped in from the lip, fading down
        if x < 52 + (y - 62) * .32 and y > 60 and x < 64:
            v = (y - 58) * .08 + (48 - x) * .06 + (ah(x // 3, y // 2, s + 8) - .5) * 1.4; P.p(x, y, E[max(0, min(3, round(v)))])
    block(P, 50, 68, 12, 9, 3, s + 10); block(P, 52, 77, 10, 9, 2, s + 11, lean=-.1); chunk(P, 48, 89, 8, 6, 3, s + 13); chunk(P, 57, 92, 5, 4, 2, s + 14)
    for x, w, d in ((52, 7, 5), (66, 9, 4), (88, 6, 6), (103, 9, 5)):
        t = min(y for (xx, y) in hole if xx == x)
        for i in range(w):
            for j in range(-2, int(d * (1 - abs(i - w / 2) / w * 1.4) + 4 * ah((x + i) // 2, 1, s) - 1.5)): P.p(x + i, min(y for (xx, y) in hole if xx == x + i) + j, 'm2' if j < 0 and ah(i, x, s) < .5 else 'n3' if j < 1 and ah(i, j, s) < .5 else 'm1' if j < 4 else 'm0')
    root(P, 97, 38, [(2, 8), (-3, 9), (1, 8)]); root(P, 60, 40, [(-2, 6), (2, 8)]); root(P, 112, 44, [(-2, 7), (1, 8)])
    # the grave marker on the left lip, leaning into the hole: round-topped, a worn cross
    gx, gy, gh = 38, 32, 27
    for i in range(20): P.shade(gx + 3 + i, gy + gh + (i > 14), .4); P.shade(gx + 5 + i, gy + gh + 1, .3)
    for j in range(gh):
        half = 7 if j > 5 else (2, 4, 5, 6, 6, 7)[j]
        for i in range(-half, half + 3):
            v = 1 if i > half else 4 if i == -half or (j < 2) else 2 if i == half else 3 + (ah(i // 2, j // 2, s + 60) > .88) - (ah(i // 2, j // 2, s + 61) < .14)
            if j > gh - 5: v -= 1
            P.p(round(gx + 7 + i + (gh - j) * .24), gy + j, S[v])
    for j in range(6, 17): P.p(round(gx + 7 + (gh - j) * .24), gy + j, 's1'); P.p(round(gx + 8 + (gh - j) * .24), gy + j, 's5')
    for i in range(-3, 4): P.p(round(gx + 7 + i + 17 * .24), gy + 9, 's1')
    moss(P, 40, 54, 9, s + 62, 4); moss(P, 46, 32, 5, s + 63, 4); moss(P, 52, 68, 7, s + 64, 5); moss(P, 105, 84, 7, s + 65, 4)
    chunk(P, 126, 88, 9, 7, 3, s + 70); chunk(P, 120, 98, 5, 4, 2, s + 71); fern(P, 34, 64); fern(P, 128, 58); fern(P, 118, 34, 0); fern(P, 54, 100, 0)
    litter(P, 66, 92, 80, 97, 8, s + 72); litter(P, 34, 132, 26, 104, 26, s + 73)
    return P

TAKES = {'a': take_a, 'b': take_b, 'c': take_c, 'd': lambda: take_a(True)}

# ---- filming the real game (in the page only)
BOX = (60, 128, 200, 180); HERO = (160, 285)
async def film(names):
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=os.environ.get('CHROME') or '/usr/bin/google-chrome')
        for name in names:
            pg = await b.new_page(viewport={'width': 1000, 'height': 1300}, device_scale_factor=1)
            errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
            if name not in ('today', 'd'):
                # swap the drawing, and drop the mouth's cold light
                hook = ("\n;(function(){const M=%s;const _d=drawObj;drawObj=function(g,R,o){if(o.kind==='hill_face'){"
                        "for(const q of M)R(o.x*T+q[0],o.y*T+q[1],1,1,q[2]);return}return _d(g,R,o)}})();\n") % json.dumps(TAKES[name]().rows())
                js = open(os.path.join(ROOT, 'js/area.js'), encoding='utf-8').read()
                assert "if(o.kind==='hill_face'){A.lights.push" in js
                js = js.replace("if(o.kind==='hill_face'){A.lights.push", "if(0){A.lights.push") + hook
                # the "eyes" in the mouth are two pale moths (critter moth 9.5 15.6 2) flying in the dark of it
                mp = open(os.path.join(ROOT, 'js/data/maps/wolfwood.js'), encoding='utf-8').read()
                assert 'critter moth 9.5 15.6 2\n' in mp; mp = mp.replace('critter moth 9.5 15.6 2\n', '')
                async def r1(r, *_, body=js): await r.fulfill(status=200, content_type='application/javascript', body=body)
                async def r2(r, *_, body=mp): await r.fulfill(status=200, content_type='application/javascript', body=body)
                await pg.route('**/js/area.js*', r1); await pg.route('**/js/data/maps/wolfwood.js*', r2)
            await pg.goto('file://' + ROOT + '/index.html?debug&film&area=wolfwood' + ('&cryptdoor=D' if name == 'd' else '')); await pg.wait_for_timeout(1500)
            try: await pg.click('text=Play', timeout=1500)
            except Exception: pass
            await pg.wait_for_timeout(1200)
            await pg.evaluate('([x,y])=>{const P=__game.player;P.x=x;P.y=y;P.tx=null;__game.mobs.length=0;'
                              'document.querySelectorAll("body *").forEach(e=>e.style.visibility="hidden");document.getElementById("c").style.visibility="visible"}', list(HERO))
            await pg.wait_for_timeout(1800)
            q = await pg.evaluate('()=>{const c=document.getElementById("c"),r=c.getBoundingClientRect();return {camX,camY,S,l:r.left,t:r.top,cw:c.width,rw:r.width,area:curArea&&curArea.id}}'
                                  .replace(',area:curArea&&curArea.id', ''))
            k = q['rw'] / q['cw'] * q['S']; tmp = OUT + '/full_%s.png' % name; await pg.screenshot(path=tmp); im = Image.open(tmp).convert('RGB')
            L, Tp = q['l'] + (BOX[0] - q['camX']) * k, q['t'] + (BOX[1] - q['camY']) * k; out = Image.new('RGB', BOX[2:]); lost = 0
            for y in range(BOX[3]):
                for x in range(BOX[2]):
                    a, c = int(L + (x + .5) * k), int(Tp + (y + .5) * k)
                    if 0 <= a < im.width and 0 <= c < im.height: out.putpixel((x, y), im.getpixel((a, c)))
                    else: lost += 1
            out.resize((BOX[2] * 5, BOX[3] * 5), Image.NEAREST).save(OUT + '/film_%s.png' % name)
            print(name, 'zoom', round(k, 2), 'off-screen px', lost, 'errors', errs); await pg.close()
        await b.close()

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True); args = [a for a in sys.argv[1:] if a[0] != '-']
    for n, f in TAKES.items():
        im = f().image(); im.save(OUT + '/%s.png' % n); bg = Image.new('RGBA', im.size, C['n2'] + (255,)); bg.alpha_composite(im)
        bg.convert('RGB').resize((PW * 5, PH * 5), Image.NEAREST).save(OUT + '/%s_x5.png' % n)
    if '--export' in sys.argv:
        sys.path.insert(0, os.path.join(ROOT, 'tools')); import picdata
        pic = picdata.encode(TAKES['d']()); out = os.path.join(ROOT, 'js/data/cryptdoor.js')
        open(out, 'w', encoding='utf-8').write(picdata.js('CRYPTDOOR', {'D': pic},
            "The crypt's back way out in Wolfwood (CRYPTDOOR1, take D): a picture, written by tools/cryptdoor/draw.py --export. Do not edit by hand."))
        print('wrote', out, len(pic['pal']), 'colours')
    if '--film' in sys.argv: asyncio.run(film(args or ['today', 'a', 'b', 'c']))
