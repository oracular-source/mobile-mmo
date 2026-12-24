"""KING2: every move of the Skeleton King in all 8 directions (Dec 23), built from the approved model sheet (dirs.py) and the
approved front-view moves (moves.py, used as they are for 's'). Pictures only.
  python3 tools/king2/moves8.py   -> /tmp/king2/final/<move>.gif (compass) + <move>.png (contact sheet)
A frame = (picture, 3 pictures with 1, 2 and 3 ribs torn out). He's right-handed in every view (no mirrors), light top left.
Arms and sword are given per view; the body (legs, cape, ribs, fur, head) bends from the shoulders down: the cape's and the legs'
floor end stays put while the shoulders lean and sink."""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from PIL import Image, ImageDraw
import dirs as D8, moves as M, sword as SW
from eng import Fig, thick, line, rect, ell, shade, K
from draw import BONE, HP, GY, STEEL, arm, glow_eyes, hem as _hem, folds as _folds
from common import BG, shadow
OUT = '/tmp/king2/final'
CX = D8.CX; CW, CC, CT = 100, 50, 26                 # the canvas: CC = his middle, CT = rows above row 0
ORDER = ['s', 'se', 'e', 'ne', 'n', 'nw', 'w', 'sw']
BACK = ('n', 'ne', 'nw'); SIDE = ('e', 'w')
FACE = {'s': 0, 'n': 0, 'e': 1, 'se': 1, 'ne': 1, 'w': -1, 'sw': -1, 'nw': -1}
RIBS3 = (29, 31, 33)                                 # the ribs he tears out, in order
_beat = [0]
D8.hem = lambda s, gy, seed, **k: _hem(s, gy, seed + _beat[0], **k)
D8.folds = lambda s, t, p=4, ph=0, lit=-1: _folds(s, t, p, ph + _beat[0] % 2, lit)


class F8(Fig):
    """Fig with a bend: xf(px) moves whatever is drawn."""
    xf = None

    def draw(s, px, part=None, edge=False, under=False):
        if s.xf: px = s.xf(px)
        Fig.draw(s, px, part, edge, under)


def moved(bx, dy): return lambda px: {(x + bx, y + dy): c for (x, y), c in px.items()}


def bent(bx, dy, sw, top=24):
    """Shoulders moved by (bx, dy), the floor end by sway only; rows in between eased, so cloth and legs bend instead of sliding."""
    def go(px):
        out = {}; ys = [y for x, y in px]
        for y in range(min(ys) - 3, max(ys) + 4):
            k = max(0., min(1., (GY - y) / (GY - top))); sy = y - round(dy * min(1, k * 1.6)); sx = round(bx * k + sw * (1 - k))
            for (a, b), c in px.items():
                if b == sy: out[(a + sx, y)] = c
        return out
    return go


# ---- legs that step ----
def legs(f, v, L, dy=0):
    """L = {-1/1 (or 'near'/'far' side-on): (foot dx, lift)}"""
    fx, back, wx = D8.V[v]
    if not L: return D8.legs(f, v)
    if v in SIDE:
        for k in (1, 0):
            dx, lift = L[('near', 'far')[k]]; base = (0, 1, 1) if k == 0 else (-1, -1, 0)
            hip = (CX + base[0] * fx, 36); foot = (CX + (base[2] + dx) * fx, GY - 1 - lift)
            knee = ((hip[0] + foot[0]) // 2 + fx * (2 if lift else 1), 40 - (1 if lift else 0))
            f.draw(shade(thick(hip, knee, 2) | thick(knee, foot, 2), BONE if k == 0 else [BONE[0], BONE[0], BONE[1], BONE[2]]), 'leg%d' % k, edge=True)
            f.draw({knee: BONE[0]}, 'leg%d' % k)
            x0 = foot[0] if fx > 0 else foot[0] - 2
            f.draw(shade(rect(x0, GY - lift, 4, 1) | {(foot[0], GY - 1 - lift), (foot[0] + 1, GY - 1 - lift)}, BONE, mode='v', bias=.4), 'foot%d' % k, edge=True)
        return
    sp = 3 if v in ('s', 'n') else 2.5
    for sx in (-1, 1):
        dx, lift = L[sx]; hx = CX + round(sp * sx + .5 * fx); kx = CX + round((sp + 1) * sx + .5 * fx)
        hip = (hx, 36); foot = (kx + dx, GY - 1 - lift); knee = (kx + (dx + sx * (1 if lift else 0)) // 2, 40 - (1 if lift else 0))
        f.draw(shade(thick(hip, knee, 2) | thick(knee, foot, 2), BONE), 'leg', edge=True)
        f.draw({knee: BONE[0], (knee[0] + 1, knee[1]): BONE[1]}, 'leg')
        if back: ft = rect(foot[0] - (1 if sx < 0 else 0), GY - lift, 3, 1)
        else:
            d = sx if not fx else fx
            ft = rect(min(foot[0], foot[0] + 3 * d), GY - lift, 4, 1) | {(foot[0], GY - 1 - lift), (foot[0] + d, GY - 1 - lift)}
        f.draw(shade(ft, BONE, mode='v', bias=.4), 'foot', edge=True)


# ---- his ribs: which pixels each torn rib leaves open ----
def rib_row(v, n):
    """The pixels of torn rib n (0..2) in this view, or [] (from behind none show; from his left side only its front end does)."""
    y = RIBS3[n]; fx = FACE[v]
    if v in BACK: return []
    if v == 'e': return [(CX + fx + i, y) for i in range(-1, 4)]
    if v == 'w': return [(CX - 1 - 3, y), (CX - 1 - 2, y)]
    return [(CX + 2 * fx - i, y) for i in range(1, 8)]


ARMREST_L = {v: D8.FREE.get(v) for v in ORDER}
R_LAY = {'se': 'top', 'e': 'top', 'sw': 'mid', 'w': 'back', 'n': 'mid', 'ne': 'mid', 'nw': 'mid'}
L_LAY = {'se': 'mid', 'sw': 'pre', 'w': 'pre', 'nw': 'pre', 'e': None, 'n': None, 'ne': None}
SKULL_AT = {'s': (5, 1), 'se': (5, 1), 'sw': (4, 1), 'e': (3, 1), 'w': (-15, 1), 'n': (-17, 1), 'ne': (-16, 1), 'nw': (-18, 1)}
HOLD = {'se': ((8, 26), (13, 20), (11, 14)), 'sw': ((8, 26), (12, 20), (10, 14)), 'e': ((1, 26), (8, 21), (9, 14)), 'w': ((-1, 26), (-8, 21), (-9, 14)),
        'n': ((-9, 26), (-13, 20), (-11, 14)), 'ne': ((-8, 26), (-12, 20), (-10, 14)), 'nw': ((-9, 26), (-14, 20), (-12, 14))}
HOLD_LAY = {'e': 'mid'}


def rest_blade(v):
    hx, hy = D8.SARM[v][-1]
    return ((hx - 1 if hx < 0 or v == 'w' else hx + 2, 30), 270, 16)


def king8(v, dy=0, bx=0, sway=0, beat=0, g=0, L=None, R=None, Rl=None, blade='rest', Bl=None, Lf='rest', Ll=None, headless=False,
          hdx=0, hdy=0, neck=.9, ribglow=0, rib=None, arc=None, glint=(), dust=()):
    """R / Lf: his right / left arm as (shoulder, elbow, hand); shoulders move with him, hands and elbows are given where they are.
    Rl, Bl, Ll: when they're drawn: back (behind the cape), mid (between cape and legs/body), pre (under the fur collar), post (over it),
    top (over his head). rib: (hand x, y, which way it sticks out). arc: (cx, cy, r0, r1, a0, a1, behind). -> (picture, [3 torn])"""
    _beat[0] = beat; f = F8(CW, 50, CT); gl = {}; fx, back, wx = D8.V[v]; off = CC - CX
    body = lambda: moved(off + bx, dy); cloth = lambda: _then(bent(bx, dy, sway), moved(off, 0)); fixed = lambda: moved(off, 0)
    R_ = D8.SARM[v] if R is None else R; Rl_ = Rl or R_LAY[v]; Bl_ = Bl or Rl_
    if blade == 'rest': blade = rest_blade(v)
    if headless: Lf_, Ll_ = HOLD[v] if Lf == 'rest' else Lf, HOLD_LAY.get(v, 'post')
    else: Lf_, Ll_ = (ARMREST_L[v], L_LAY[v]) if Lf == 'rest' else (Lf, Ll or 'post')
    P = lambda pts, fixhand: [(CX + pts[0][0] + bx, pts[0][1] + dy)] + [(CX + x + (0 if fixhand else bx), y + (0 if fixhand else dy)) for x, y in pts[1:]]

    def layer(n):
        f.xf = fixed()
        if Rl_ == n and R_: arm(f, P(R_, True), 'rarm')
        if Bl_ == n and blade:
            (hx, hy), deg, ln = blade; SW.blade(f, (CX + hx, hy), deg, ln, guard=11, wide=4)
        if Ll_ == n and Lf_:
            arm(f, P(Lf_, not (Lf == 'rest')), 'larm')
        if rib and rib[3] == n:
            hx, hy, way = rib[:3]; px = [c for i, c in M.rib_pixels()]; px = px if way > 0 else px[::-1]
            x0 = CX + hx + (2 if way > 0 else -len(px)); f.draw({(x0 + i, hy): c for i, c in enumerate(px)}, 'rib', edge=True)

    if back: f.xf = cloth(); legs(f, v, L); layer('back'); layer('mid'); f.xf = cloth(); D8.mantle(f, v)
    else:
        layer('back'); f.xf = cloth(); D8.mantle(f, v); layer('mid'); f.xf = cloth(); legs(f, v, L)
    f.xf = body(); D8.torso(f, v)
    layer('pre'); f.xf = body(); D8.collar(f, v)
    if not headless: layer('post')
    f.xf = body()
    if headless:
        nx = CX + (fx if not back else -fx)
        f.draw(shade({(nx - 1, 23), (nx, 23), (nx + 1, 23), (nx, 22)}, BONE), 'neck', edge=True)
        q = lambda x, y: (x + off + bx, y + dy)
        gl.update({q(nx, 21): ('#b48cff', neck), q(nx - 1, 22): ('#8a64d0', neck * .7), q(nx + 1, 22): ('#8a64d0', neck * .7),
                   q(nx, 20): ('#6a4aa8', neck * .55), q(nx + 1, 19): ('#6a4aa8', neck * .35)})
        layer('post'); f.xf = body(); sx, sy = SKULL_AT[v]; rows = D8.HEADS[v]; x0 = CX + sx
        f.stamp(rows, x0, sy, HP, 'held', edge=True)
        h = 5 if v in BACK else 5
        f.draw({(x0 + h, sy + 13): BONE[3], (x0 + h + 2, sy + 13): BONE[2], (x0 + h + 3, sy + 12): BONE[1]}, 'hand', edge=True)
        eyes = D8.eyes_of(rows, x0, sy)
    else:
        rows = D8.HEADS[v]; x0 = CX + D8.HX[v] + hdx; f.stamp(rows, x0, 14 + hdy, HP, 'head', edge=True); eyes = D8.eyes_of(rows, x0, 14 + hdy)
    layer('top')
    at = lambda s: [(x + off + bx, y + dy) for x, y in s]
    seen = ('head', 'held')
    gl.update({q: c for q, c in glow_eyes(f, at(eyes), g).items() if f.part.get(q) in seen})
    if ribglow and not back:
        for q, p in f.part.items():
            if p == 'ribs' and (q[1] - dy) % 2 == 0 and f.c[q] == K: gl[q] = ('#b48cff', ribglow)
    for x, y in glint: gl[(CC + x, y)] = '#f2eaff'
    for i, (x, y) in enumerate(dust): gl[(CC + x, y)] = ('#8c8272', .55) if i % 3 else '#5e5662'
    parts = dict(f.part); f.outline()
    if arc:
        a = {}; cx, cy, r0, r1, a0, a1, behind = arc; M.smear(a, CC + cx, cy, r0, r1, a0, a1)
        for q, c in a.items():
            if (q[0] - 1, q[1]) not in a and (q[0] + 1, q[1]) not in a: continue
            if (q in f.c) if behind else parts.get(q) in ('held', 'hand', 'sword'): continue
            gl[q] = c
    out = [f.img(gl)]
    for n in range(3):
        for q in at(rib_row(v, n)):
            if parts.get(q) != 'ribs' or q not in f.c: continue
            f.c[q] = '#2a1d45'; gl[q] = ('#b48cff', .85 if abs(q[0] - CC - bx) < 4 else .5)
        out.append(f.img(gl))
    return out


def _then(a, b): return lambda px: b(a(px))


# ---- the front: the approved drawings, plus the torn ribs ----
class _FS(Fig):
    last = None

    def img(s, glow=None):
        ok = lambda q, c: not (isinstance(c, tuple) and c[0] == '#b48cff' and c[1] in (.85, .5) and s.part.get(q) not in ('ribs', 'neck', None))
        _FS.last = s; return Fig.img(s, {q: c for q, c in (glow or {}).items() if ok(q, c)})


def front(**p):
    """moves.king with each rib torn out in turn, the gaps laid over each other; on the big canvas."""
    base = dict(p, rib_out=False); keep = M.RIB, M.Fig; M.Fig = _FS; out = [M.king(**base)]; cur = out[0].copy()
    for r in RIBS3:
        M.RIB = r; im = M.king(**dict(base, rib_out=True)); a, b, c = out[0].load(), im.load(), cur.load()
        for y in range(im.height):
            for x in range(im.width):
                if a[x, y] != b[x, y]: c[x, y] = b[x, y]
        out.append(cur.copy())
    M.RIB, M.Fig = keep; big = []
    for im in out:
        B = Image.new('RGBA', (CW, 50 + CT), (0, 0, 0, 0)); B.paste(im, (CC - M.C, CT - M.TOP2)); big.append(B)
    return big


def captured(fn, *a):
    """The poses an approved front move is made of (its king(...) calls)."""
    got = []; k = M.king; M.king = lambda **p: got.append(p)
    try: fn(*a)
    finally: M.king = k
    return got


# ---- the moves ----
IDLE_MS = [520, 260, 300, 420, 320, 260, 140, 300]; WALK_MS = [210, 190, 210, 190]; SLAM_MS = [130, 150, 560, 60, 320, 90, 170]
CAST_MS = [260, 180, 380, 380, 70, 420]; HIDLE_MS = [320, 260, 320, 260]
MS = dict(idle=IDLE_MS, walk=WALK_MS, slam=SLAM_MS, cast=CAST_MS, hidle=HIDLE_MS, hwalk=WALK_MS, hslam=SLAM_MS, hcast=CAST_MS)


def low(pts, d): return tuple((x, y + (d if i < 2 else 0)) for i, (x, y) in enumerate(pts))


def idle(v):
    if v == 's': return [front(**p) for p in captured(M.idle)]
    return [king8(v, dy=d, g=g, beat=b, sway=(0, 0, 0, 1, 1, 0, 0, -1)[i], R=(D8.SARM[v][0], (D8.SARM[v][1][0], D8.SARM[v][1][1] + d), D8.SARM[v][2]))
            for i, (d, g, b) in enumerate(M.IDLE_B)]


def steps(v):
    if v in SIDE: return [{'near': (0, 3), 'far': (0, 0)}, {'near': (4, 0), 'far': (-4, 0)}, {'near': (0, 0), 'far': (0, 3)}, {'near': (-4, 0), 'far': (4, 0)}]
    fx = FACE[v]; b = 2 * fx
    return [{-1: (fx or 1, 3), 1: (0, 0)}, {-1: (b, 0), 1: (-b, 0)}, {-1: (0, 0), 1: (fx or -1, 3)}, {-1: (-b, 0), 1: (b, 0)}]


def walk(v, h=False):
    if v == 's':
        P = captured(M.walk)
        if h:
            for p in P:
                d = p['dy']; sk = (5, 1 + d); p.update(head='off', skull=sk, farm=[(9, 26 + d), (13, 20 + d), (11, 14 + d)], neck=.9, g=1, fx=(M.held_hand(sk),))
        return [front(**p) for p in P]
    out = []; right = D8.SARM[v][-1][0] > 0
    for i, S in enumerate(steps(v)):
        d = i % 2; s = (2, 0, -2, 0)[i]; sh, el, ha = D8.SARM[v]; hand = (ha[0], 31 + d)
        (bx_, by), _, n = rest_blade(v)
        k = dict(dy=d, sway=s // (2 if v in BACK else 1) if v not in SIDE else -FACE[v] * (1, 0, 2, 0)[i], beat=i, g=1 if h else i % 2, L=S, R=(sh, (el[0], el[1] + 1 + d), hand),
                 blade=((bx_, by + 1 + d), 282 if right else 258, 15))
        if h: out.append(king8(v, headless=True, **k)); continue
        if ARMREST_L[v]:
            a, b, c = ARMREST_L[v]; w = -s if v not in SIDE else (3, 0, -3, 0)[i] * -FACE[v]
            k.update(Lf=(a, (b[0] + w // 2, b[1] + d), (c[0] + w, c[1] + d)), Ll=L_LAY[v])
        out.append(king8(v, **k))
    return out


# the chop, per view: hand, blade angle, length, right elbow, left elbow, dy, bx, glow, sway, layer of the arms and the blade
def A(hand, deg, n, re, le, dy, bx, g=1, sw=0, lay='top', ll=None): return dict(hand=hand, deg=deg, n=n, re=re, le=le, dy=dy, bx=bx, g=g, sw=sw, lay=lay, ll=ll or lay)


CHOP = {
    'se': [A((-12, 22), 135, 16, (-11, 26), (1, 30), 0, 0), A((-7, 7), 120, 16, (-10, 17), (10, 14), -1, -1, 1, -1), A((-4, 5), 100, 16, (-10, 15), (10, 13), -2, -1, 2, -1),
           A((13, 27), 12, 16, (3, 30), (13, 31), 1, 1, 1, 1), A((10, 34), 326, 14, (2, 33), (12, 32), 2, 2, 2, 2), A((10, 32), 334, 14, (2, 31), (12, 30), 1, 1, 1, 1), A((-11, 32), 280, 14, (-10, 30), (0, 31), 0, 0, 0, 0)],
    'sw': [A((-12, 21), 105, 16, (-12, 26), (-2, 30), 0, 0), A((-1, 6), 64, 16, (-10, 16), (10, 14), -1, 1, 1, 1), A((3, 5), 78, 16, (-9, 14), (11, 13), -2, 1, 2, 1),
           A((-13, 27), 168, 16, (-13, 31), (-3, 30), 1, -1, 1, -1), A((-10, 34), 214, 14, (-13, 32), (-2, 33), 2, -2, 2, -2), A((-10, 32), 206, 14, (-13, 30), (-2, 31), 1, -1, 1, -1), A((-12, 32), 262, 14, (-11, 30), (0, 32), 0, 0, 0, 0)],
    'e': [A((8, 21), 96, 16, (6, 27), (9, 25), 0, 0, 1, 0, 'top', 'mid'), A((6, 9), 118, 16, (11, 21), (12, 18), -1, -1, 1, -1, 'top', 'pre'), A((4, 7), 134, 16, (11, 20), (12, 17), -2, -2, 2, -1, 'top', 'pre'),
          A((12, 25), 8, 16, (6, 28), (9, 26), 1, 1, 1, 1, 'top', 'pre'), A((11, 33), 326, 14, (6, 33), (9, 31), 2, 2, 2, 2, 'top', 'pre'), A((11, 31), 334, 14, (6, 31), (9, 29), 1, 1, 1, 1, 'top', 'pre'), A((7, 32), 288, 14, (4, 31), (6, 29), 0, 0, 0, 0, 'top', 'mid')],
    'w': [A((-8, 21), 84, 16, (-9, 25), (-6, 27), 0, 0, 1, 0, 'pre', 'top'), A((-6, 9), 62, 16, (-13, 18), (-11, 21), -1, 1, 1, 1, 'pre', 'top'), A((-4, 7), 46, 16, (-13, 17), (-11, 20), -2, 2, 2, 1, 'pre', 'top'),
          A((-12, 25), 172, 16, (-9, 26), (-6, 28), 1, -1, 1, -1, 'pre', 'top'), A((-11, 33), 214, 14, (-9, 31), (-6, 33), 2, -2, 2, -2, 'pre', 'top'), A((-11, 31), 206, 14, (-9, 29), (-6, 31), 1, -1, 1, -1, 'pre', 'top'), A((-7, 32), 252, 14, (-5, 29), (-3, 31), 0, 0, 0, 0, 'pre', 'top')],
    'n': [A((13, 22), 50, 16, (12, 27), (4, 30), 0, 0, 0, 0, 'mid'), A((7, 7), 60, 16, (11, 17), (-10, 14), -1, 0, 0, -1, 'post'), A((3, 5), 84, 16, (10, 15), (-10, 13), -2, 0, 0, 1, 'post'),
          A((6, 17), 72, 17, (11, 22), (-6, 20), 0, 0, 0, 1, 'mid'), A((7, 22), 66, 17, (12, 26), (-2, 24), 2, 1, 0, 2, 'mid'), A((7, 20), 68, 17, (12, 25), (-2, 23), 1, 1, 0, 1, 'mid'), A((13, 31), 284, 14, (10, 30), (4, 31), 0, 0, 0, 0, 'mid')],
    'ne': [A((12, 21), 65, 16, (11, 27), (4, 30), 0, 0, 0, 0, 'mid'), A((3, 6), 104, 16, (11, 16), (-9, 14), -1, -1, 0, -1, 'post'), A((0, 5), 112, 16, (10, 14), (-9, 13), -2, -1, 0, -1, 'post'),
           A((14, 18), 40, 16, (12, 25), (6, 20), 0, 1, 0, 1, 'mid'), A((15, 24), 28, 15, (12, 29), (6, 26), 2, 2, 0, 2, 'mid'), A((15, 23), 34, 15, (12, 28), (6, 25), 1, 1, 0, 1, 'mid'), A((13, 31), 284, 14, (10, 30), (4, 31), 0, 0, 0, 0, 'mid')],
    'nw': [A((12, 22), 60, 16, (11, 27), (4, 30), 0, 0, 0, 0, 'mid'), A((5, 6), 66, 16, (10, 16), (-10, 14), -1, 1, 0, 1, 'post'), A((3, 5), 74, 16, (10, 14), (-10, 13), -2, 1, 0, 1, 'post'),
           A((-13, 18), 140, 16, (-2, 21), (-13, 24), 0, -1, 0, -1, 'mid'), A((-14, 24), 152, 15, (-2, 26), (-13, 29), 2, -2, 0, -2, 'mid'), A((-14, 23), 146, 15, (-2, 25), (-13, 28), 1, -1, 0, -1, 'mid'), A((12, 31), 284, 14, (10, 30), (-9, 32), 0, 0, 0, 0, 'mid')],
}
ARC = {'se': (0, 27, 14, 26, 20, 112, 0), 'sw': (0, 27, 14, 26, 160, 68, 0), 'e': (2, 25, 13, 25, 14, 125, 0), 'w': (-2, 25, 13, 25, 166, 55, 0),
       'n': (2, 21, 11, 21, 66, 112, 1), 'ne': (3, 21, 12, 25, 40, 112, 1), 'nw': (-3, 21, 12, 25, 140, 68, 1)}
ARC = {v: (a[0], a[1], a[2], a[3], a[5], a[4], a[6]) for v, a in ARC.items()}
# headless: one hand; only the frames where the two-handed version would hit the held skull differ
HCHOP = {
    'se': {}, 'sw': {1: dict(hand=(-10, 8), deg=74, re=(-13, 18)), 2: dict(hand=(-9, 6), deg=92, re=(-13, 16))},
    'e': {0: dict(hand=(8, 27), deg=28, re=(4, 31)), 1: dict(hand=(-6, 13), deg=112, re=(-8, 21)), 2: dict(hand=(-8, 12), deg=128, re=(-8, 20))},
    'w': {0: dict(hand=(-8, 27), deg=152, re=(-4, 31)), 1: dict(hand=(6, 13), deg=68, re=(8, 21)), 2: dict(hand=(8, 12), deg=52, re=(8, 20))},
    'n': {1: dict(hand=(10, 9), deg=62, re=(13, 18)), 2: dict(hand=(9, 7), deg=84, re=(13, 17))},
    'ne': {1: dict(hand=(8, 8), deg=92, re=(12, 17)), 2: dict(hand=(7, 7), deg=100, re=(12, 16))},
    'nw': {1: dict(hand=(9, 8), deg=66, re=(13, 17)), 2: dict(hand=(8, 7), deg=76, re=(13, 16)),
           3: dict(hand=(-1, 17), deg=104, re=(5, 22)), 4: dict(hand=(-2, 21), deg=104, re=(5, 25)), 5: dict(hand=(-2, 20), deg=100, re=(5, 24))},
}


def gripped(hand, deg, v):
    """The blade's hand point: on our side of his fist, like the approved front."""
    return (hand[0] - 1, hand[1])


def chop(v, i, h):
    c = dict(CHOP[v][i])
    if h: c.update(HCHOP[v].get(i, {}))
    return c


def tip_of(v, h=False):
    if v == 's': hand, deg, n = M.SWING[5][:3]; hand = (hand[0] - 1, hand[1])
    else: c = chop(v, 4, h); hand, deg, n = gripped(c['hand'], c['deg'], v), c['deg'], c['n']
    dx, dy = math.cos(math.radians(deg)), -math.sin(math.radians(deg)); m = max(abs(dx), abs(dy))
    return [round(hand[0] + dx / m * n), round(hand[1] + dy / m * n) - GY]


def slam(v, h=False):
    if v == 's': return [front(**p) for p in captured(M.attack, h)[1:]]
    out = []; rs = D8.SARM[v][0]; ls = (ARMREST_L[v] or {'e': ((1, 27),), 'n': ((-8, 27),), 'ne': ((-7, 27),)}[v])[0]
    for i in range(7):
        c = chop(v, i, h); hand, deg = c['hand'], c['deg']
        tx, ty = tip_of(v, h); ty += GY
        k = dict(dy=c['dy'], bx=c['bx'], g=max(c['g'], 1 if h else 0), sway=c['sw'], R=(rs, c['re'], hand), blade=(gripped(hand, deg, v), deg, c['n']), Rl=c['lay'], Bl=c['lay'])
        if v in SIDE and c['lay'] == 'pre': k['Bl'] = 'top'                              # facing left his right arm is the far one, the sword still in front
        if v == 'w' and h: k['Rl'] = 'mid' if i in (1, 2) else 'pre'
        if h and c['lay'] == 'post' and v in BACK: k['Rl'] = k['Bl'] = 'post'
        if not h: k.update(Lf=(ls, c['le'], M.grip(hand, deg)), Ll=c['ll'])
        if i == 3: k['arc'] = ARC[v] if not (h and v == 'nw') else (-1, 21, 11, 21, 70, 106, 1)
        if i == 2:
            dx, dy = math.cos(math.radians(deg)), -math.sin(math.radians(deg)); m = max(abs(dx), abs(dy)); x, y = round(hand[0] - 1 + dx / m * 16), round(hand[1] + dy / m * 16)
            k['glint'] = [(x, y), (x - 1, y + 1), (x + 1, y + 1)]
        if i in (4, 5) and v not in BACK: k['dust'] = [(tx + a, min(GY, ty + b)) for a, b in (((0, 2), (1, 1), (3, 2), (-3, 2), (4, 1), (2, 0), (-4, 3)) if i == 4 else ((2, 1), (4, 0), (-1, 1)))]
        if i in (4, 5) and v in BACK: k['dust'] = [(tx + a, ty + b) for a, b in (((2, 1), (-2, 0), (3, -1), (-3, 1)) if i == 4 else ((3, 0), (-3, -1)))]
        out.append(king8(v, headless=h, **k))
    return out


# the rib throw: his left arm (head on). reach, rip, up, up, hurl. way: which side of the hand the rib sticks out
T = {
    'se': [((5, 31), (-1, 29)), ((11, 30), (11, 27)), ((11, 19), (9, 13)), ((11, 19), (9, 13)), ((12, 30), (13, 34))],
    'sw': [((5, 32), (-3, 29)), ((11, 30), (11, 27)), ((11, 19), (9, 13)), ((11, 19), (9, 13)), ((3, 33), (-5, 35))],
    'e': [((7, 31), (4, 29)), ((9, 29), (10, 25)), ((10, 20), (9, 13)), ((9, 20), (8, 12)), ((8, 26), (15, 25))],
    'w': [((3, 31), (-3, 29)), ((-5, 31), (-9, 27)), ((-9, 21), (-9, 13)), ((-9, 21), (-8, 12)), ((-8, 30), (-14, 30))],
    'n': [((-13, 31), (-9, 33)), ((-14, 29), (-14, 24)), ((-12, 19), (-9, 13)), ((-12, 19), (-9, 12)), ((-12, 22), (-10, 16))],
    'ne': [((-12, 31), (-8, 33)), ((-13, 29), (-13, 24)), ((-11, 19), (-9, 13)), ((-11, 19), (-9, 12)), ((5, 24), (13, 19))],
    'nw': [((-13, 31), (-10, 33)), ((-14, 29), (-14, 24)), ((-12, 19), (-9, 13)), ((-12, 19), (-9, 12)), ((-14, 25), (-16, 19))],
}
WAY = {'se': 1, 'sw': 1, 'e': 1, 'w': -1, 'n': -1, 'ne': -1, 'nw': -1}
# headless: his right arm, the sword left standing in the floor
HT = {
    's': [((-11, 32), (-3, 30)), ((-13, 28), (-12, 24)), ((-13, 19), (-11, 12)), ((-13, 19), (-11, 12)), ((-11, 32), (-6, 36))],
    'se': [((-9, 32), (-2, 30)), ((-12, 28), (-11, 24)), ((-12, 19), (-10, 12)), ((-12, 19), (-10, 12)), ((-4, 33), (4, 35))],
    'sw': [((-10, 32), (-4, 30)), ((-12, 28), (-12, 24)), ((-12, 19), (-10, 12)), ((-12, 19), (-10, 12)), ((-13, 30), (-15, 35))],
    'e': [((-5, 31), (1, 30)), ((-7, 29), (-8, 24)), ((-8, 20), (-6, 12)), ((-8, 20), (-7, 11)), ((8, 28), (14, 28))],
    'w': [((-6, 32), (-4, 29)), ((7, 29), (8, 24)), ((8, 20), (6, 12)), ((8, 20), (7, 11)), ((-8, 29), (-14, 28))],
    'n': [((13, 31), (9, 33)), ((14, 29), (13, 24)), ((13, 19), (10, 13)), ((13, 19), (10, 12)), ((12, 22), (10, 16))],
    'ne': [((13, 31), (9, 33)), ((14, 29), (13, 24)), ((12, 19), (9, 13)), ((12, 19), (9, 12)), ((14, 25), (17, 20))],
    'nw': [((13, 31), (9, 33)), ((14, 29), (13, 24)), ((12, 19), (9, 13)), ((12, 19), (9, 12)), ((4, 20), (-1, 15))],
}
HWAY = {'s': -1, 'se': -1, 'sw': -1, 'e': -1, 'w': 1, 'n': 1, 'ne': 1, 'nw': 1}
THROW = [dict(dy=0, g=1, ribglow=.25), dict(dy=0, g=2), dict(dy=-1, g=2, sway=-1), dict(dy=-1, g=3, sway=-1), dict(dy=1, g=1, sway=1)]


def hand_of(v, h=False):
    """The middle of the rib while he holds it up over his head: the grave-light gathers there and the throw leaves from there."""
    (x, y), w = (HT[v][3][1], HWAY[v]) if h else ((8, 13), 1) if v == 's' else (T[v][3][1], WAY[v])
    return [x + 4 * w, y - 1 - GY]


def tarc(v, h):
    """The hurl's swipe: from overhead down to where the hand ends."""
    (x1, y1) = (HT if h else T)[v][3][1]; (x2, y2) = (HT if h else T)[v][4][1]; sx, sy = (D8.SARM[v][0] if h else LS(v)); sy = 25
    r = 14; a0 = math.degrees(math.atan2(sy - y1, x1 - sx)); a1 = math.degrees(math.atan2(sy - y2, x2 - sx))
    if a1 - a0 > 180: a1 -= 360
    if a0 - a1 > 180: a1 += 360
    return (sx, sy, r - 5, r, a0, a1, 1 if v in BACK or (v == 'se' and h) else 0)


def LS(v): return (ARMREST_L[v] or {'e': ((1, 27),), 'n': ((-8, 27),), 'ne': ((-7, 27),)}[v])[0]


def cast(v, h=False):
    if v == 's' and not h: return [front(**p) for p in captured(M.throw)[1:]]
    out = []
    if v == 's':
        sk = (5, 1)
        for i in range(6):
            p = dict(THROW[i]) if i < 5 else dict(g=1, ribglow=.3); d = p.get('dy', 0); sk = (5, 1 + d); fx = [M.held_hand(sk)]
            p.update(head='off', skull=sk, neck=.9, farm=[(9, 26 + d), (13, 20 + d), (11, 14 + d)])
            if i < 5: el, ha = HT[v][i]; p['sarm'] = [(-8, 27 + d), el, ha]
            if i in (1, 2, 3): fx.append(_rib_front(ha))
            if i == 4: fx.append(lambda f, gl: gl.update({q: c for q, c in _arc_front(tarc('s', True)).items() if f.part.get(q) not in ('held', 'hand')}))
            out.append(front(**p, fx=tuple(fx)))
        return out
    for i in range(6):
        p = dict(THROW[i]) if i < 5 else dict(g=1 if h else 0, ribglow=.3)
        fxv = FACE[v]; p['bx'] = (0, 0, -fxv, -fxv, fxv, 0)[i]
        if v in SIDE: p['sway'] = p.get('sway', 0) * fxv
        if h: p['headless'] = True
        if i == 0 and v in BACK: p.update(dy=1, hdy=0 if h else 1)          # from behind: he hunches over to reach in
        if i < 5:
            el, ha = (HT if h else T)[v][i]
            lay = {'back': ('mid', 'mid', 'post', 'post', 'mid')}.get('back' if v in BACK else '', ('post',) * 5)[i]
            if not h and v in ('e',): lay = 'mid' if i in (0,) else 'pre'
            if h and v == 'w': lay = 'pre'
            if h: p.update(R=(D8.SARM[v][0], el, ha), Rl=lay, Bl=R_LAY[v])
            else: p.update(Lf=(LS(v), el, ha), Ll=lay)
            if i in (1, 2, 3): p['rib'] = (ha[0], ha[1], (HWAY if h else WAY)[v], lay)
            if i == 4 and v not in ('n', 'ne') and (h or v != 'sw'): p['arc'] = tarc(v, h)
        out.append(king8(v, **p))
    return out


def _rib_front(ha):
    def fn(f, gl):
        px = [c for i, c in M.rib_pixels()][::-1]; f.draw({(M.C + ha[0] - len(px) + i, ha[1]): c for i, c in enumerate(px)}, 'rib', edge=True)
    return fn


def _arc_front(a): g = {}; M.smear(g, M.C + a[0], a[1], a[2], a[3], a[4], a[5]); return g


def hidle(v):
    if v == 's': return [front(**p) for p in captured(M.headless_idle)]
    return [king8(v, headless=True, dy=d, g=g, neck=n, beat=i, R=(D8.SARM[v][0], (D8.SARM[v][1][0], D8.SARM[v][1][1] + d), D8.SARM[v][2]))
            for i, (d, g, n) in enumerate(((0, 1, .8), (0, 2, 1.), (1, 1, .7), (1, 3, .9)))]


MOVES = {'idle': idle, 'walk': walk, 'slam': slam, 'cast': cast, 'hidle': hidle, 'hwalk': lambda v: walk(v, True), 'hslam': lambda v: slam(v, True), 'hcast': lambda v: cast(v, True)}
FROM_RIP = {'cast': 1, 'hcast': 1}                      # frames from here on show one rib more than before the throw


def shown(name, i, fr): return fr[1] if name in FROM_RIP and i >= FROM_RIP[name] else fr[0]


def boards(name, k=4):
    all_ = {v: [shown(name, i, fr) for i, fr in enumerate(MOVES[name](v))] for v in ORDER}
    bb = [im.getbbox() for fs in all_.values() for im in fs]; x0 = min(b[0] for b in bb) - 1; x1 = max(b[2] for b in bb) + 1; y0 = min(b[1] for b in bb) - 1; y1 = GY + CT + 3
    w, h = x1 - x0, y1 - y0

    def cell(im):
        b = Image.new('RGBA', im.size, BG + (255,)); shadow(b, CC, GY + CT, 10); b.alpha_composite(im); return b.crop((x0, y0, x1, y1)).convert('RGB')
    n = len(MS[name]); sh = Image.new('RGB', (n * (w + 1), 8 * (h + 1)), BG)
    for j, v in enumerate(ORDER):
        for i, im in enumerate(all_[v]): sh.paste(cell(im), (i * (w + 1), j * (h + 1)))
    q = 3 if n > 6 else 4; sh = sh.resize((sh.width * q, sh.height * q), Image.NEAREST); d = ImageDraw.Draw(sh)
    for j, v in enumerate(ORDER): d.text((3, j * (h + 1) * q + 3), v.upper(), fill=(200, 200, 210))
    sh.save('%s/%s.png' % (OUT, name))
    pos = {'nw': (0, 0), 'n': (1, 0), 'ne': (2, 0), 'w': (0, 1), 'e': (2, 1), 'sw': (0, 2), 's': (1, 2), 'se': (2, 2)}; fr = []
    for i in range(n):
        c = Image.new('RGB', (3 * w, 3 * h), BG)
        for v, (a, b) in pos.items(): c.paste(cell(all_[v][i]), (a * w, b * h))
        fr.append(c.resize((c.width * k, c.height * k), Image.NEAREST))
    M.save_gif('%s/%s.gif' % (OUT, name), fr, MS[name])


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for v in ORDER[1:]:                                    # the standing picture is still the approved one
        a = D8.king(v) if not _beat.__setitem__(0, 0) else None; b = idle(v)[0][0].crop((CC - CX, CT - D8.TOP, CC - CX + a.width, CT - D8.TOP + a.height))
        print(v, 'stand = approved:', a.tobytes() == b.tobytes())
    for name in sys.argv[1:] or MOVES: boards(name); print(name)
