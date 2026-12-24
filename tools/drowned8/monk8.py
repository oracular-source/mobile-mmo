"""The drowned monk in 8 directions (Art 2, Dec 24; owner picked take A). Everything is built from the approved front view (MONK in
tools/rise2/drowned.py), which stays pixel for pixel.

MODEL SHEET, measured off that front (17 wide with outline, 22 rows, spine col 8, last row = the ground):
  crown row 0, eyes rows 5-6, open mouth rows 8-9, shoulders row 10, rope row 15, hem row 19, bare feet row 20; head 13 wide, trunk 9,
  sleeves 5 wide and hanging to row 18 (longer than his hands), belly swollen over the rope. Light from the top left.
  Marks that stay on their own side: his RIGHT eye glows; the wet fringe hangs over his LEFT eye; pond weed over his LEFT shoulder.
So left views are drawn, never mirrored. Facing right the camera sees his right side (the eye), facing left his left (hair and weed).
WALK: a wading shuffle, 8 pictures. He drops onto each foot, the trunk goes over it, head and sleeves come a beat late, hem drags.
GRAB: today's corpse grab and its timing: both arms up out of the sleeves, down, clutch, sag.
DEATH: on stone he folds to his knees, pitches onto his face and the water runs out of him; in water he goes under where he stood."""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(HERE), 'rise2')]
import drowned as D
PAL = dict(D.PAL, P='#1b2a2c', p='#24393a')                 # P, p: his puddle on stone
CW, CH, OX, OY, G = 61, 42, 22, 15, 21                       # work grid; the man's col 0 / row 0 sits at OX, OY; G = his ground row
DIRS = ['s', 'se', 'e', 'ne', 'n', 'nw', 'w', 'sw']
GO = {'s': (0, 1), 'se': (.75, .7), 'e': (1, 0), 'ne': (.75, -.7), 'n': (0, -1), 'nw': (-.75, -.7), 'w': (-1, 0), 'sw': (-.75, .7)}
M = D.MONK


def cutout(r0, r1, keep): return [''.join(ch if keep(x, y) else '.' for x, ch in enumerate(M[y].ljust(17, '.'))) for y in range(r0, r1)]


# ---- heads: rows 0-9 (17 wide) ----
HEAD = {
 's': [r.ljust(17, '.') for r in M[:10]],
 'se': ["......kkkkk......", "....kkSSSSSkk....", "...kjSSSSSSSsk...", "..khHSSSSSSsHhk..", "..kHhjSSSSsHhHk..", "..khHhSqqSsqHHk..", "..kHhHSqeSssHdk..",
        "..kHhhSSSsshHhk..", "..khHhssqqqsHk...", "...kHkksqqdkHk..."],
 'e': ["......kkkkk......", "....kkSSSSSkk....", "...kjSSSSSSSsk...", "..khHhjSSSSSSk...", "..kHhHHjSSSSsk...", "..kHhHhHhSqqSk...", "..khHHhHHSqesSk..",
       "..kHhHhHhssssSk..", "..kHhHHhhsqqqk...", "...kHhHkkdqqk...."],
 'ne': [".......kkkkk.....", ".....kkSSSSSkk...", "....khSSSSSSSsk..", "...kHhjSSSSSSsk..", "...kHhHhSSSSssk..", "...khHhHhjhHssk..", "...kHhHhHhHhssk..",
        "...kHhHjHhHhHdk..", "...khHhHhHhHhdk..", "....kHhkHhHkkk..."],
 'n': [".......kkkkk.....", ".....kkSSSSskk...", "....khSSSSSSsjk..", "...kHhSSSSSssHhk.", "...kHhjSSSssHhHk.", "...khHhHjshHhHHk.", "...kHhHhHhHhHhHk.",
       "...kHhjHhHhHjHhk.", "...khHhHHhHhHhHk.", "....kHhkhHhkHhk.."],
 'nw': [".....kkkkk.......", "...kkSSSSskk.....", "..kSSSSSSSshk....", "..kSSSSSssjhHk...", "..kSSSSsHhHhHk...", "..kSHhHjHhHhhk...", "..kHhHhHhHhHhk...",
        "..kdHhHhHhjhHk...", "..kdHhHhHhHhhk...", "...kkHhHkHhHk...."],
 'w': ["......kkkkk......", "....kkSSSSSkk....", "...kSSSSSSSsjk...", "...kSSSSSsjhHhk..", "...kSSSSsHjHhHk..", "...kSSqqHhHhHHk..", "..kSSSqHhHhHHhk..",
       "..kSssshHhHhHhk..", "...kqqqHhhHHhHk..", "....kqqdkkHhHk..."],
 'sw': [".....kkkkk.......", "...kkSSSSSkk.....", "..kSSSSSSSsjk....", ".kSSSSSSsHhHhk...", ".kSSSSSsHhhHhk...", ".kqqSsqHhHhHHk...", ".keqSssHHdHhHk...",
        ".kSSSsshHhhHHk...", "..ksqqqshHkHhk...", "..kksqqdkHhkk...."]}
def strands(rows):
    """Wet hair hangs in locks: each keeps its shade from the scalp to the tip, a pale glint only where it leaves the scalp."""
    o = [list(r) for r in rows]
    for x in range(17):
        run = 0
        for y in range(len(o)):
            if x < len(o[y]) and o[y][x] in 'Hhj':
                o[y][x] = 'j' if run == 1 and x % 3 == 0 else 'Hh'[(x + (y > 6)) % 3 == 1]; run += 1
            else: run = 0
    return [''.join(r) for r in o]


for _v in HEAD:
    HEAD[_v] = [r.ljust(17, '.')[:17] for r in HEAD[_v]]
    if _v != 's': HEAD[_v] = strands(HEAD[_v])
# jaw dropped, head thrown back (the wind-up and the first moment of his death)
ROAR = {
 's': HEAD['s'][:7] + [".kHSqqqqsHdhk....", ".kHhqqqqqHkHk....", "..kHkqqqdkkqk...."],
 'e': HEAD['e'][:6] + ["..khHHhHHSqesSk..", "..kHhHhHhssqqqk..", "..kHhHHhhsqqqk...", "...kHhHkkdqqqk..."],
 'w': HEAD['w'][:6] + ["..kSSSqHhHHhHHk..", "..kqqqsHhHhHhHk..", "...kqqqHhhHHhHk..", "...kqqqdkkHhHk..."],
 'n': HEAD['n']}
for _v in 'ew': ROAR[_v] = strands(ROAR[_v])
# ---- trunk without arms: rows 10-15 (shoulders to rope) ----
TRUNK = {
 's': cutout(10, 16, lambda x, y: 3 < x < 13 and not (x == 12 and y > 13)),
 'se': ["....kcqqqqqcwk...", "....kCcqqqqcWwk..", "....kCCCcccCWwk..", "....kCCCCCCcwck..", "....kcCCCCCCcWk..", "....kqrrrrrrrck.."],
 'e': ["....kccqqqqk.....", "....kcCCcqqqk....", "....kcCCCCcqk....", "....kcCCCCCcqk...", "....kccCCCCCcqk..", "....kqrrrrrrrrk.."],
 'ne': ["....kqCqqqcqk....", "....kcCCqqcccqk..", "....kcCqCqcccqk..", "....kcCCqccccqk..", "....kccCccccccqk.", "....kqrrrrrrrrqk."],
 'n': ["....kqcqqqqcqk...", "....kcCqccqcqk...", "....kcCCqqcccqk..", "....kcCCCccccqk..", "....kccCCccccqk..", "....kqrrrrrrrqk.."],
 'nw': ["....kCcqqqcqk....", "..kccCCqcqccqk...", "..kcCCCqcqccqk...", "..kcCCCcqcccqk...", ".kccCCCCcccqqk...", ".kqrrrrrrrrrqk..."],
 'w': [".....kqqqccck....", "....kCqqcCccqk...", "....kCcCCCccqk...", "...kCCCCCcccqk...", "..kCCCCCccccqk...", "..krrrrrrrrqqk..."],
 'sw': ["...kwcqqqqqcqk...", "..kcCcqqqqcccqk..", "..kCCCCccccccqk..", "..kCCCCCCccccqk..", ".kCCCCCCcccccqk..", ".kcrrrrrrrrrqqk.."]}
TRUNK['sw'][0] = "...kccqqqqqcqk..."
# ---- hanging sleeves, rows 10-18: (rows, x of the first column). near ones over the trunk, far ones behind it ----
BIG = [".kCCk..", "kcCCck.", "kcCCck.", "kcCCck.", "kcCcck.", "kqcCcqk", "kqccCqk", ".kqcqk.", "..kkk.."]
RF = cutout(10, 19, lambda x, y: x <= 3 or (x == 4 and y >= 14))
LF = cutout(10, 19, lambda x, y: x >= 13 or (x == 12 and y > 13))
def mir(rows): return [r[::-1] for r in rows]
def dark(rows): return [r.replace('c', 'q').replace('C', 'c') for r in rows]
SM = [".kck", "kcCk", "kcCk", "kcCk", "kccCk", "kccqk", "kqcqk", ".kqk.", "..k.."]
SM = [r.ljust(5, '.') for r in SM]
SR = ["kck..", "kcqk.", "kcqk.", "kccqk", "kccqk", "kccqk", "kqcqk", ".kqk.", "..k.."]
WEEDY = [".kWwk..", "kcWWck.", "kcwWck.", "kcCwck.", "kcCWwk.", "kqcCWqk", "kqccwqk", ".kqcqk.", "..kkk.."]
#         right arm (rows, x, near)    left arm
ARMS = {'s': ((RF, 0, 1), (LF, 0, 1)), 'se': ((BIG, 1, 1), (dark(SR), 12, 0)), 'e': ((BIG, 4, 1), (dark(SR), 10, 0)), 'ne': ((BIG, 9, 1), (dark(SM), 1, 0)),
        'n': ((SR, 12, 1), (SM, 1, 1)), 'nw': ((dark(SR), 11, 0), (WEEDY, 1, 1)), 'w': ((dark(SM), 2, 0), (WEEDY, 6, 1)), 'sw': ((dark(SM), 0, 0), (WEEDY, 9, 1))}
WEED = {'n': [(5, 10, 'W'), (4, 10, 'w'), (5, 11, 'w'), (6, 12, 'W'), (5, 12, 'w'), (6, 13, 'w'), (3, 11, 'W'), (2, 12, 'w')], 'ne': [(5, 10, 'W'), (5, 11, 'w'), (6, 12, 'W')]}
#        right foot x, left foot x (first col of the 4-5 wide foot), their base rows
FEET = {'s': (5, 10, 0, 0), 'se': (5, 9, 0, -1), 'e': (6, 7, 0, -1), 'ne': (9, 5, 0, -1), 'n': (9, 5, 0, 0), 'nw': (9, 5, -1, 0), 'w': (6, 5, -1, 0), 'sw': (4, 8, -1, 0)}
FOOT = {'s': ["kSsk", ".kk."], 'n': ["ksdk", ".kk."], 'e': ["ksSSk", ".kkk."], 'w': ["kSSsk", ".kkk."], 'se': ["ksSk.", "kkSSk", "..kk."], 'sw': [".kSsk", "kSSkk", ".kk.."], 'ne': ["ksdk", ".kk."], 'nw': ["kSsk", ".kk."]}
FOOT['se'] = ["ksSSk", ".kkk."]; FOOT['sw'] = ["kSSsk", ".kkk."]


def blank(): return [['.'] * CW for _ in range(CH)]


def put(c, rows, x, y, shear=0, clip=99):
    """shear: the bottom row goes this many px sideways, the rows between follow (cloth that swings, not a sliding block)."""
    n = max(1, len(rows) - 1)
    for j, r in enumerate(rows):
        s = int(math.floor(shear * j / n + .5))
        for i, ch in enumerate(r):
            if ch != '.' and y + j <= clip: c[OY + y + j][OX + x + i + s] = ch
    return c


def close(c):
    """After parts have moved: no pinholes between them, and an unbroken black line round the lot."""
    for y in range(1, CH - 1):
        for x in range(1, CW - 1):
            if c[y][x] == '.' and c[y][x - 1] != '.' and c[y][x + 1] != '.' and c[y - 1][x] != '.': c[y][x] = 'k'
    add = [(x, y) for y in range(1, CH - 1) for x in range(1, CW - 1) if c[y][x] == '.' and any(c[y + b][x + a] not in '.k' for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))]
    for x, y in add: c[y][x] = 'k'
    return c


def skirt(c, v, x, y, feet, drag):
    """Rope to hem, hung over wherever his feet are: lit a third of the way in, dark at the back edge, silt on the hem."""
    top = TRUNK[v][5]; a0 = min(i for i, q in enumerate(top) if q != '.') + x; b0 = max(i for i, q in enumerate(top) if q != '.') + x
    fl = min(f[0] for f in feet); fr = max(f[0] + len(FOOT[v][0]) - 1 for f in feet); a1 = min(fl - 1, a0 + 2) if fl < a0 + 2 else a0 + 1; b1 = max(fr + 1, b0 - 2) if fr > b0 - 2 else b0 - 1
    for j in range(4):
        t = [0.35, 0.6, 0.85, 1][j]; s = drag * t; a = round(a0 + (a1 - a0) * t + s); b = round(b0 + (b1 - b0) * t + s); w = b - a; yy = OY + 16 + y + j
        if j == 3: yy = OY + 19
        for i in range(a, b + 1):
            f = (i - a) / w; ch = 'k' if i in (a, b) else 'c' if f < .25 else 'C' if f < .45 else 'c' if f < .7 else 'q'
            if ch == 'c' and (i + j // 2) % 5 == 2: ch = 'q'
            if j == 3 and ch != 'k': ch = 'mcqmmqcm'[(i - a) % 8]
            c[yy][OX + i] = ch
        if y and j == 2: c[OY + 18][OX + a:OX + b + 1] = c[yy][OX + a:OX + b + 1]
    if v in ('se', 'e', 'w', 'sw'):
        k = {'se': 9, 'e': 11, 'w': 4, 'sw': 6}[v] + x
        for j in range(2 if v in 'ew' else 3): c[OY + 16 + y + j][OX + k + round(drag * j / 3)] = 'r'


def man(v, tx=0, ty=0, hx=0, hy=0, ra=(0, 0), la=(0, 0), feet=((0, 0), (0, 0)), drag=0, head=None, arms=True):
    """One picture. t = trunk, h = head on top of it, ra / la = right and left sleeve (swing at the cuff, lift), feet = (dx, dy) each."""
    c = blank(); FX = FEET[v]; ff = [(FX[0] + feet[0][0], 20 + FX[2] + feet[0][1]), (FX[1] + feet[1][0], 20 + FX[3] + feet[1][1])]
    order = sorted(range(2), key=lambda i: ff[i][1])
    A = ARMS[v]
    def arm(i):
        rows, x, near = A[i]; sw, up = (ra, la)[i]; put(c, rows, x + tx, 10 + ty - up, sw)
    if arms:
        for i in (0, 1):
            if not A[i][2]: arm(i)
    for i in order: put(c, ["ksdk", ".kk."] if v == 's' and i else FOOT[v], ff[i][0], ff[i][1])
    H = lambda: put(c, head or HEAD[v], tx + hx, ty + hy)
    if v in ('s', 'n'):
        sk = cutout(16, 20, lambda x, y: 3 < x < (14 if y == 19 else 13) and not (y == 16 and x == 12)) if v == 's' else ["....kqcCcccqqk...", "....kcCccqcqk....", "....kccCcqqqk....", "...kmcqmcqmmqk..."]
        put(c, sk[:3], tx, 16 + ty, drag * .7); put(c, sk[3:], round(drag), 19)
    else: skirt(c, v, tx, ty, ff, drag)
    put(c, TRUNK[v], tx, 10 + ty)
    if v in ('s', 'se', 'sw', 'e', 'w'):
        if arms:
            for i in (0, 1):
                if A[i][2]: arm(i)
        H()
    else:
        if arms:
            for i in (0, 1):
                if A[i][2]: arm(i)
        H()
    for x, y, ch in WEED.get(v, ()):
        if c[OY + y + ty][OX + x + tx] not in '.kHhj': c[OY + y + ty][OX + x + tx] = ch
    return close(c)


def dots(c, pts):
    for x, y, ch in pts:
        if c[OY + y][OX + x] == '.': c[OY + y][OX + x] = ch
    return c


def stand(v):
    if v == 's':
        c = blank(); put(c, M, 0, 0); return c
    return man(v)


CUFF = {'s': (2, 15), 'se': (4, 15), 'e': (8, 13), 'ne': (12, 3), 'n': (15, 3), 'nw': (14, 4), 'w': (4, 9), 'sw': (2, 12)}
IDLE_MS = [420, 220, 420, 520, 260, 320]                      # the approved front loop's own


def idle(v):
    """The hanging sway: the head goes first and furthest, the trunk after it, feet planted; a drip off one cuff, then the other."""
    if v == 's':
        f, _ = D.idle(M, 'monk'); out = []
        for g in f:
            c = blank()
            for y in range(D.GH):
                for x in range(D.GW):
                    if g[y][x] != '.': c[OY + y - D.Y0][OX + x - D.X0] = g[y][x]
            out.append(c)
        return out
    d = 1 if GO[v][0] >= 0 else -1; a, b = CUFF[v]
    F = [man(v), man(v, hx=d), man(v, tx=d, ty=1, ra=(-d, 0), la=(-d, 0), drag=0), man(v, tx=d, ty=1, hy=1, ra=(0, 0), la=(-d, 0)), man(v, ty=1, hy=1, ra=(d, 0), la=(d, 0)), man(v, ty=1, hx=-d)]
    for i, p in ((0, (a, 19)), (1, (a, 21)), (2, (b, 19)), (3, (b, 21))): dots(F[i], [(p[0], p[1], 'a')])
    return F


STEP = [1, .5, 0, -.5, -1, -.4, .4, .9]                       # a foot along his way: planted and sliding back, then dragged forward
LIFT = [0, 0, 0, 0, 0, 1, 1, 0]
WALK_MS = [120, 110, 100, 100, 120, 110, 100, 100]


def walk(v):
    gx, gy = GO[v]; out = []; side = abs(gx) > .9; span = 3.4 if side else 2.6
    for i in range(8):
        j = (i + 4) % 8; r, l = STEP[i], STEP[j]
        fr = (round(r * gx * span), min(0, round(r * gy * 1.1)) - LIFT[i]); fl = (round(l * gx * span), min(0, round(l * gy * 1.1)) - (LIFT[j] if i == 1 else 0))
        dip = (1, 1, 0, 0)[i % 4]; over = (0, 1, 1, 0)[i % 4]; foot = 1 if i < 4 else -1     # he comes down over the planted foot
        rs = -1 if v in ('s', 'se') else 1 if v in ('n', 'nw') else 0; late = (0, 0, 1, 1)[i % 4]
        sx = rs * foot * over if not side else 0
        if v == 'sw': sx = -foot * over
        if v == 'ne': sx = foot * over
        fwd = (1, 1, 0, 0)[i % 4] * (1 if gx > 0 else -1 if gx < 0 else 0) if side else 0
        tx = sx + fwd; hx = (1 if gx > 0 else -1 if gx < 0 else 0) * (0, 1, 1, 0)[i % 4] if side else (rs * foot * late if v in ('s', 'n') else 0)
        sw = 2.4 if side else 1.2; q = STEP[(i - 1) % 8]; k = STEP[(j - 1) % 8]
        ra = (-q * gx * sw - sx * .8, max(0, round(-q * gy))); la = (-k * gx * sw - sx * .8, max(0, round(-k * gy)))
        out.append(man(v, tx, dip, hx, (0, 1, 0, 0)[i % 4], ra, la, (fr, fl), -tx * .9 if side else -sx))
    return out


# ---- the grab ----
def line(a, b):
    n = max(abs(b[0] - a[0]), abs(b[1] - a[1]), 1)
    return [(round(a[0] + (b[0] - a[0]) * i / n + 1e-6), round(a[1] + (b[1] - a[1]) * i / n + 1e-6)) for i in range(n + 1)]


def sleeve(sh, el, wr, hand, lit=True, sag=3, weed=False):
    """A soaked sleeve on a raised arm: 3 px round the arm, the cloth hanging off the forearm, longest near the wrist; then a pale hand."""
    hi, mid, lo = ('C', 'c', 'q') if lit else ('c', 'q', 'q'); px = {}
    for x, y in line(sh, el) + line(el, wr):
        for a, b, ch in ((0, -1, hi), (-1, 0, mid), (0, 0, mid), (1, 0, mid), (0, 1, lo)):
            if (x + a, y + b) not in px or ch == hi: px[(x + a, y + b)] = ch
    L = line(el, wr)
    for i, (x, y) in enumerate(L):
        d = round(sag * min(1, (i + 1) / max(1, len(L) - 1)))
        for q in range(1, d + 1):
            for a in (-1, 0): px.setdefault((x + a, y + 1 + q), lo if q > 1 else mid)
    if weed:
        for i, (x, y) in enumerate(line(sh, el)): px[(x, y)] = 'w'; px[(x, y - 1)] = 'W'
    for i, (dx, dy) in enumerate(hand): px[(wr[0] + dx, wr[1] + dy)] = ('S' if i % 3 else 's') if lit else ('s' if i % 3 else 'd')
    return px


def lay(c, px):
    for x, y in list(px):
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if (x + a, y + b) not in px: c[OY + y + b][OX + x + a] = 'k'
    for (x, y), ch in px.items(): c[OY + y][OX + x] = ch
    return c


def flp(p): return [(16 - x, y) for x, y in p]
def hnd(h): return [(-x, y) for x, y in h]
UP = [(0, -2), (1, -2), (-1, -2), (-1, -3), (1, -3), (0, -4), (2, -3)]
FW = [(1, 0), (2, 0), (1, 1), (2, 1), (3, -1), (4, 0), (3, 1), (3, 2)]
HOOK = [(1, 0), (2, 0), (1, 1), (2, 1), (3, 0), (4, 1), (4, 2), (3, 2)]
DOWN = [(0, 1), (1, 1), (0, 2), (1, 2), (-1, 2), (-1, 3), (1, 3), (2, 2)]
IN = [(0, 1), (1, 1), (0, 2), (1, 2), (2, 2), (2, 3), (0, 3), (3, 1)]


def spray(c, cx, cy, r, a0, a1, seed=0):
    """Water thrown off the sleeves along the way they came: a broken pale arc, no solid slash."""
    for i in range(0, 25):
        if (i * 7 + seed) % 5 == 4: continue
        a = math.radians(a0 + (a1 - a0) * i / 24); q = r + ((i * 5 + seed) % 3) - 1; x, y = round(cx + math.cos(a) * q), round(cy - math.sin(a) * q)
        if 0 <= OY + y < CH and 0 <= OX + x < CW and c[OY + y][OX + x] == '.': c[OY + y][OX + x] = 'a' if i % 3 else 'A'
    return c


def grab(v):
    """wind: both arms come up out of the water-heavy sleeves, head back, jaw down. smear: they crash down, water flying. hit: he hangs
    his whole weight on you, right hand a pixel ahead. rec: he sags off."""
    f = {}
    if v in 'ew':
        s = 1 if v == 'e' else -1; F = (lambda p: p) if v == 'e' else flp; HH = (lambda h: h) if v == 'e' else hnd
        def two(near, far, h, **kw):
            c = man(v, arms=False, **kw); t = blank(); tx = kw.get('tx', 0); ty = kw.get('ty', 0); mv = lambda p: [(x + tx, y + ty) for x, y in p]
            lay(t, sleeve(*mv(F(far)), HH(h), False, 4, weed=False))
            for y in range(CH):
                for x in range(CW):
                    if c[y][x] == '.': c[y][x] = t[y][x]
            return lay(c, sleeve(*mv(F(near)), HH(h), True, 4, weed=v == 'w'))
        ST = ((4 * s, 0), (-3 * s, 0)) if v == 'e' else ((-3 * s, 0), (4 * s, 0))
        f['wind'] = two([(8, 11), (13, 9), (15, 3)], [(10, 10), (15, 8), (18, 3)], UP, tx=-s, head=ROAR[v], feet=((-s, 0), (s, 0)))
        c = two([(8, 11), (12, 9), (16, 7)], [(10, 10), (14, 7), (17, 5)], FW, tx=s, feet=ST, drag=-s)
        f['smear'] = spray(c, 8 + (2 * s), 9, 13, 80 if s > 0 else 100, 20 if s > 0 else 160)
        f['hit'] = two([(8, 11), (12, 12), (16, 12)], [(10, 10), (13, 10), (15, 10)], HOOK, tx=2 * s, ty=1, hx=s, hy=1, feet=ST, drag=-s)
        f['rec'] = man(v, tx=s, ty=1, hy=1, ra=(2 * s, 1), la=(3 * s, 1), feet=((2 * s, 0), (-2 * s, 0)))
    elif v == 's':
        def two(right, left, h, sag=3, **kw):
            c = man('s', arms=False, **kw); ty = kw.get('ty', 0); mv = lambda p: [(x, y + ty) for x, y in p]
            lay(c, sleeve(*mv(flp(left)), hnd(h), False, sag, weed=True)); return lay(c, sleeve(*mv(right), h, True, sag))
        f['wind'] = two([(3, 11), (0, 8), (-1, 3)], [(3, 11), (0, 8), (-1, 4)], UP, 4, head=ROAR['s'])
        c = two([(3, 11), (-1, 12), (0, 15)], [(3, 11), (-1, 12), (0, 14)], DOWN, 1, ty=1, feet=((0, 0), (0, -1)))
        f['smear'] = spray(spray(c, 4, 9, 11, 120, 190), 12, 9, 11, 60, -10, 2)
        f['hit'] = two([(3, 11), (0, 12), (2, 13)], [(3, 11), (0, 11), (2, 12)], IN, 2, ty=2, hy=1, feet=((0, 0), (0, -1)))
        f['rec'] = man('s', ty=1, hy=1, ra=(1, 0), la=(-1, 0))
    else:
        def two(right, left, h, **kw):
            c = man('n', arms=False, **kw); t = blank(); ty = kw.get('ty', 0); mv = lambda p: [(x, y + ty) for x, y in p]
            lay(t, sleeve(*mv(left), hnd(h), True, 3, weed=True)); lay(t, sleeve(*mv(right), h, False, 3))
            hd = blank(); put(hd, HEAD['n'], 0, ty)
            for y in range(CH):                                   # arms over the trunk's edge, behind his head
                for x in range(CW):
                    if t[y][x] != '.' and hd[y][x] == '.': c[y][x] = t[y][x]
            return c
        f['wind'] = two([(13, 11), (16, 8), (17, 3)], [(4, 11), (1, 8), (0, 4)], UP, ty=1)
        c = two([(13, 10), (16, 6), (15, 1)], [(4, 10), (1, 6), (2, 2)], UP, feet=((0, -1), (0, 0)))
        f['smear'] = spray(spray(c, 13, 7, 10, -10, 60), 4, 7, 10, 190, 120, 2)
        f['hit'] = two([(13, 10), (15, 5), (12, 0)], [(4, 10), (2, 5), (5, 1)], UP, ty=0, feet=((0, -1), (0, 0)))
        f['rec'] = man('n', ty=1, ra=(-1, 1), la=(1, 1))
    return f


# ---- the death ----
SINK_MS = [120, 130, 130, 130, 130, 150, 200, 260]
WL = 18                                                       # the game's wading line: rows from here down are under water


def sink(v):
    """In the water: a jolt, then straight down where he stood, sleeves floating up, his hair left spreading, a last bubble."""
    out = []
    j = man(v, head=ROAR.get(v), ra=(-1, 1), la=(1, 1)); fr = [j]
    for y in (3, 7, 11, 15):
        fr.append(man(v, ra=(0, min(3, y // 3)), la=(0, min(3, y // 3)), hx=(0, 1, 0, -1)[(y // 4) % 4]))
    for c, y in zip(fr, (0, 3, 7, 11, 15)):
        g = blank()
        for r in range(CH):
            if r - OY < WL and 0 <= r - y: g[r] = c[r - y][:]
        out.append(wring(g, 7 + min(3, y // 4), y))
    g = blank(); put(g, D.FAN['monk'], 1, WL - 2); out.append(wring(g, 9, 1))
    g = blank(); put(g, D.FAN['monk'][1:3], 1, WL - 1); out.append(wring(g, 7, 2))
    g = blank(); dots(g, [(8, WL - 2, 'a'), (9, WL - 1, 'A'), (5, WL, 'A'), (11, WL, 'A'), (12, WL, 'A')]); out.append(g)
    return out


def wring(g, w, brk):
    for x in range(8 - w, 9 + w):
        if (x + brk) % 4 and g[OY + WL][OX + x] == '.': g[OY + WL][OX + x] = 'A' if (x + brk) % 3 else 'a'
    for x in (9 - w, 10 - w, 6 + w, 7 + w): g[OY + WL + 1][OX + x] = 'A'
    return g


KNEEL_E = [".....................", ".......kkkkkk........", ".....kkjSSSSSkk......", "....kHhHSSSSSSsk.....", "....khHhHSSSSSSk.....", "....kHhHhHSqeSsk.....", "...kkhHhHhsssSk......",
           "..kcCkHhHhsqqqk......", ".kccCCkHhkdqqk.......", ".kcCCCcqkkqqk........", ".kcCkCCkCccqk........", ".kqcckCCkCCcqk.......", "kqrckcCCkCCccqk......", "kccqkcCckccqkk.......", "kmcqckccqkqkssk......",
           ".kmmqmkkqkmmkssk.....", "..kkkkkkkkkkkkk......"]
PITCH_E = ["....kkkkkk...............", "..kkcCCCccckkkk..........", ".kccCCCccCCCkjSSkk.......", "kcccrccCCCCkHhSSSSk......", "kqccrcccCCkHhHSSSSSk.....", "kmcqrqcckcckHhHSqesk.....",
           "kmmqcqqkccCckhHhssSk.....", ".kssqmqkqcccqkHhkqqk.....", "..kkkkkkkqccqqkkssk......", ".........kkkkkkkkkk......"]
LIE_E = ["......kkkkkkkk...........", "...kkkccCCCccWkkkkk......", "kkkccrcCCCCCcWwkSSSkk....", "kskmccrcCCCCcckHhSSSSk...", "ksskmcrccccccckhHhSSsk...", "kkSsmqcrcqccqqkHhHhsHhk..", "..kkkmqqkkcccckkhHHhHk...",
         "....kkkkkqqccccckkkssk...", "........kkkkkkkkkkkkk...."]
FALL_MS = [130, 130, 140, 100, 90, 160, 190, 220]


def pool(c, cx, w, h, y0=G, seed=0):
    """Water run out of him: a flat uneven puddle, darker inside, one broken pale edge on the lit side."""
    for y in range(-h, h + 1):
        ww = w * math.sqrt(max(0, 1 - (y / (h + .6)) ** 2)) + ((y * 7 + seed) % 3) - 1
        for x in range(-round(ww), round(ww) + 1):
            Y, X = OY + y0 + y, OX + cx + x
            if c[Y][X] != '.': continue
            e = abs(x) > ww - 1.5
            c[Y][X] = ('A' if y < 0 and x < 0 and (x + y) % 3 else 'p') if e else 'P' if (x * 3 + y * 5 + seed) % 11 else 'p'
    return c


def fall(v):
    """On stone, facing right or left: jolt, knees, over onto his face; the water runs out of him and he lies in it."""
    e = v == 'e'; fl = (lambda rows, w: rows) if e else (lambda rows, w: [r.ljust(w, '.')[::-1] for r in rows])
    side = (lambda rows: rows) if e else (lambda rows: weedy(blind(rows))); out = []
    s = 1 if e else -1
    out.append(man(v, tx=-s, head=ROAR[v], ra=(-2 * s, 1), la=(-2 * s, 1)))
    out.append(dots(man(v, ty=2, hx=s, hy=1, ra=(s, 0), la=(s, 0)), [(15 if e else 1, 11, 'a'), (15 if e else 1, 14, 'a'), (14 if e else 2, 17, 'A')]))
    def fig(rows, w, x, low=0):
        rows = fl(side(rows), w); xx = x if e else 16 - x - (w - 1); c = blank(); put(c, rows, xx, G + low - len(rows) + 1); return c
    c = fig(KNEEL_E, 21, 1); out.append(pool(dots(c, [(15 if e else 1, 12, 'a'), (15 if e else 1, 16, 'a')]), 9 if e else 7, 6, 1))
    out.append(pool(fig(PITCH_E, 25, 0), 9 if e else 7, 10, 1))
    c = pool(fig(LIE_E, 25, 0, 1), 10 if e else 6, 13, 2)
    for x, y in ((-5, 15), (23, 14), (20, 11), (-3, 12), (25, 18), (8, 11)): dots(c, [(x if e else 16 - x, y, 'a')])
    out.append(c)
    for w, h, sd in ((15, 3, 1), (17, 4, 2), (18, 4, 2)): out.append(pool(fig(LIE_E, 25, 0, 1), 10 if e else 6, w, h, G - 1, sd))
    return out


HALF = 14                                                     # stand and walk share one crop, his spine in the middle (29 wide)


def box(c, by_ground=False):
    xs = [x for q in c for x, ch in enumerate(q) if ch != '.']; ys = [y for y, q in enumerate(c) if set(q) != {'.'}]
    return [''.join(c[y][min(xs):max(xs) + 1]) for y in range(min(ys), max(ys) + 1)], min(xs), max(ys)


def rows_of(c):
    y0 = min(y for y, q in enumerate(c) if set(q) != {'.'})
    assert all(set(q[:OX + 8 - HALF]) | set(q[OX + 9 + HALF:]) <= {'.'} for q in c), 'too wide'
    assert all(set(q) == {'.'} for q in c[OY + G + 1:]), 'below the ground'
    return [''.join(q[OX + 8 - HALF:OX + 9 + HALF]) for q in c[y0:OY + G + 1]]


def patch(stand, c):
    """What changes against the stand, as js/render.js dirPatch reads it: [rows up from the ground, left column, letters]."""
    h = max(len(stand), len(c)); w = len(stand[0]); up = lambda R: ['.' * w] * (h - len(R)) + R; o = []
    for y, (a, b) in enumerate(zip(up(stand), up(c))):
        d = [x for x in range(w) if a[x] != b[x]]
        if d: o.append([h - 1 - y, d[0], b[d[0]:d[-1] + 1]])
    return o


def spot(c):
    """A death frame: ax = the column on his x, by = rows below his ground line."""
    rows, x0, y1 = box(c); return {'rows': rows, 'ax': OX + 8 - x0, 'by': y1 - OY - G}


def export():
    """js/data/mob_dirs.js shape, plus sink (8 views, in water), fall (right and left, on stone) and pud (his puddle)."""
    v, b = {}, {}
    for d in DIRS:
        st = rows_of(stand(d)); v[d] = {'stand': st, 'walk': [rows_of(c) for c in walk(d)], 'idle': [patch(st, rows_of(c)) for c in idle(d)]}
    for d in 'ewsn':
        b[d] = {}
        for n, c in grab(d).items():
            rows, x0, y1 = box(c); b[d][n] = {'rows': rows, 'ox': x0 - (OX + 8 - HALF), 'by': y1 - OY - G}
    m = {'por': 1, 'pal': {k: q for k, q in PAL.items()}, 't': [0.54, 0.05, 0.08, 0.14], 'v': v, 'b': b, 'ims': IDLE_MS, 'wms': WALK_MS, 'sh': 7}
    x = {'sink': {'ms': SINK_MS, 'f': {d: [spot(c) for c in sink(d)] for d in DIRS}}, 'fall': {'ms': FALL_MS, 'f': {d: [spot(c) for c in fall(d)] for d in 'ew'}}, 'pud': [spot(c) for c in puddle()]}
    return m, x


def blind(rows): return [r.replace('qe', 'Hh') for r in rows]
def weedy(rows):
    o = []
    for j, r in enumerate(rows):
        r = list(r)
        hits = [i for i, ch in enumerate(r) if ch in 'Cc']
        if hits and 2 <= j <= len(rows) - 3: r[hits[len(hits) * 2 // 3]] = 'Ww'[j % 2]
        if len(hits) > 5 and j % 2: r[hits[len(hits) * 2 // 3] + 1] = 'W' if r[hits[len(hits) * 2 // 3] + 1] in 'Cc' else r[hits[len(hits) * 2 // 3] + 1]
        o.append(''.join(r))
    return o


def puddle():
    """Under him when he comes up out of dry stone: it seeps up, he rises from it, it stays a moment and dries."""
    return [pool(blank(), 8, w, h, G - 2, s) for w, h, s in ((5, 1, 0), (9, 2, 1), (12, 3, 2))]
