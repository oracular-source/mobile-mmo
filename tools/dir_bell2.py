"""Card (Art 1, Dec 18): the Bellringer (take B, owner OK'd Dec 18 "this looks better, let's go with it") in 8 directions: stand, idle,
walk, maul smash, Toll, and front-only wail, vanish and death. DRAFT, not in the game. Colours and the bell come from
tools/boss_looks_bell.py (take B), never retyped.

HOW IT IS BUILT: one measured model, turned. Every part sits at a point on his body in his own terms (f = forward, r = toward his RIGHT
hand, h = height) and each view turns those into the screen with the way he faces (F) and his right (R). So the bell, the hood, the arms
and the maul are the same size in every view, and the LIGHT is always worked out on the screen (lit on the left), so the left-facing views
are relit, never flipped. Cloak and hood are painted row by row as round cross-sections, nearest surface wins (a face only shows where it
really faces you; from the side one eye at the hood's edge, from behind none).

MODEL SHEET (off the approved front, tools/boss_looks_bell.py docstring; y = -h on screen, x = 0 his middle):
  total 33 rows: crown loop to feet. Feet rows h 0-1, boots 5 long x 4 wide at r = +-4.
  cloak rows h 1-19, half-width across him (A): 12 at the hem (h 1-5), 11 for h 6-17, 10 at h 18, 9 at h 19; half-depth front-to-back
     (D) 7 below the belt, 8 above; ragged hem h 1. The upper body leans forward up to 2 px at the shoulders (h 10 -> 19).
  hump row h 20 (A 9, D 7). Robe shows in the cloak's opening: half-width 2 at h 17 -> 5 at h 2; black edge, then a bronze trim line;
     rope belt h 10; bronze hem h 2. Rope harness from the shoulders (r +-6, h 20) to the belt (r +-3, h 11).
  hood rows h 17-25, half-widths 4,5,5,5,4,4,3,2,1 (bottom to top), round, centred 5 px forward of his middle (his head hangs forward of his chest: shows side-on). Face h 17-23,
     5 wide (3 at h 23), bronze lining round it, eyes at r +-1, h 21.
  bell on his back: centre 5 px behind his middle, dome 19 rows, half-widths 4..15 (B_BELL), top h 28 (shows at row -30 from the front,
     because the back of him sits higher on screen, -28 side-on, -26 from behind); crown loop 2 rows over it; lip band and dark mouth
     under it; rope band round its waist. In front of him when he faces away (n, ne, nw), behind him otherwise.
  arms: shoulders r +-9, h 17. Right fist (maul) rests at f 1, r 10, h 12; left fist at f 1, r -10, h 8. Fists 4 x 4.
  maul (the clapper): 9 px from fist to the bulb's middle, bulb radius 2.8, bronze eye-loop 3 px past the fist; resting, it hangs
     straight down and its bulb sits at h 3.
  ropes: one off each side of the bell's rim (r +-14 of the bell), hanging to the floor, ends tucked in.
RIGHT-HANDED: the maul is in his right hand: screen left facing s, toward you (drawn over him) facing e, screen right facing n, behind
  him facing w. Diagonals follow from the same turn.
HEAVY: idle breathes 1 px; the walk lumbers (dips on every step, shoulders roll, the bell bobs a beat late, ropes swing, the maul swings
  like a pendulum); the smash and the Toll never hold a frame over 0.2 s.
  python3 tools/dir_bell2.py [out folder]   -> turntable.png, idle/walk/smash/smash-slow/toll.gif, wail/vanish/death.gif, bell8.json"""
import json, math, os, sys
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import boss_looks_bell as BL
from boss_looks_bell import rim, lay, line, disc, metal, bell, sleeve, fist, clapper, shift_upper, B_BELL

PAL = {**BL.P, **BL.TAKES['B']['pal']}
RGBP = BL.rgb('B')
ORDER = ['s', 'se', 'e', 'ne', 'n', 'nw', 'w', 'sw']
ANG = {'e': 0, 'ne': 45, 'n': 90, 'nw': 135, 'w': 180, 'sw': 225, 's': 270, 'se': 315}     # facing, map degrees (north up)
KY = 0.3                                    # how much nearer things sit lower on screen (feet, hands, maul, floor effects)
L_MAUL, R_BULB = 13, 4.2                     # round 4 (owner Dec 18): the clapper 1.5x (was 9 and 2.8) so the Toll smack is dramatic


def axes(v):
    a = math.radians(ANG[v]); F = (math.cos(a), math.sin(a)); R = (F[1], -F[0]); return F, R


def proj(v, f, r, h, ky=KY):
    """His own (forward, right, height) -> screen (x, y) and depth (bigger = nearer the camera)."""
    F, R = axes(v); wx = F[0] * f + R[0] * r; wy = F[1] * f + R[1] * r
    return wx, -h - ky * wy, -wy


# ---------- cloak, robe and hood: round cross-sections, nearest surface wins ----------
def A_of(h): return 12 if h <= 5 else 11 if h <= 17 else 10 if h == 18 else 9
def D_of(h): return 7 if h < 10 or h == 20 else 8
def lean(h): return 0 if h < 10 else min(3, (h - 10) * 3 / 9)              # round 2: 3 px at the shoulders (hunched under the bell)
def open_of(h): return 2 + (17 - h) * 3 / 15                               # robe opening half-width, 2 at h 17 -> 5 at h 2
HOOD = {17: 4, 18: 5, 19: 5, 20: 5, 21: 4, 22: 4, 23: 3, 24: 2, 25: 1}
HOOD_F = 5.0


def section(v, A, D, cf, mat, n=240):
    """One row: sample round the cross-section, keep the nearest sample per screen column. mat(r, front, t) -> material."""
    F, R = axes(v); best = {}
    for k in range(n):
        t = 2 * math.pi * k / n; f = cf + D * math.cos(t); r = A * math.sin(t)
        wx = F[0] * f + R[0] * r; dep = -(F[1] * f + R[1] * r); col = math.floor(wx + 0.5)
        if col not in best or dep > best[col][0]: best[col] = (dep, r, math.cos(t))
    return {c: mat(r, fr) for c, (d, r, fr) in best.items()}


def shade_row(row, y, out, lit='C', mid='B', dark='b'):
    """Soot cloth: the two left columns lit, the two right ones dark (light from the top-left, on screen, every view)."""
    cs = sorted(row); lo, hi = cs[0], cs[-1]; wide = hi - lo >= 4
    for c in cs:
        m = row[c]
        if m is None: m = lit if c - lo < (2 if wide else 1) else dark if hi - c < (2 if wide else 1) else mid
        out[(c, y)] = m


def body_layer(v, dn=0, roll=0, sway=0):
    """Cloak + robe + harness + hood. dn: chest sinks (breath/steps); roll: shoulders tip (+1 = his right shoulder up); sway: sideways."""
    F, R = axes(v); out = {}
    for h in range(1, 21):
        A, D, o = A_of(h), D_of(h), open_of(h)
        def mat(r, fr, h=h, o=o):
            sr = R[0] * r                                          # where along the screen-x this point lies (left = lit)
            if 11 <= h <= 16 and fr > 0.2:                           # round 3: the harness, two 2-px ropes crossing on his chest (round 4: below the hood only)
                for sg in (1, -1):
                    d = r - sg * (6 - (20 - h) * 1.0)
                    if abs(d) < 1.0: return 'r' if d * sg * R[0] >= 0 else 'R'
                    if abs(d) < 1.35: return 'k'
            if h <= 19 and h >= 2 and fr > 0.25:
                ar = abs(r)
                if ar <= o:
                    if h == 2: return 'Y' if sr < -o / 2 else 'y' if sr < o / 2 else 'o'
                    if h == 10: return 'r' if int(r * 2) % 2 else 'R'
                    if h < 9 and abs(ar - 2) < 0.35: return 'd'
                    return 'H' if sr < -o + 1.2 else 'd' if sr > o - 1.2 else 'a'
                if ar <= o + 0.9: return 'k'
                if ar <= o + 1.9: return 't' if sr < 0 else 'o'
            if fr < -0.85 and h >= 4 and abs(r) < 0.8: return 'b'   # the long fold down his back
            return None
        cf = lean(h) + (sway if h >= 9 else 0) * 0
        row = section(v, A, D, cf, mat)
        y = -h + (dn if h >= 9 else 0)
        if h >= 15 and roll:                                       # shoulders roll: the side of his right shoulder rises
            row2 = {}
            for c, m in row.items(): row2[c] = m
            row = row2
        shade_row({c + round(sway * R[0]) if h >= 9 else c: m for c, m in row.items()}, y, out)
        if h == 9 and dn < 0:                                      # rearing up: stretch the waist instead of leaving a gap (round 2 fix)
            for yy in range(y + 1, -8): shade_row(dict(row), yy, out)
    for (x, y) in [q for q in out if q[1] == -1]:                  # ragged hem
        xs = [q[0] for q in out if q[1] == -1]
        if (x + 30) % 3 == 0 and min(xs) < x < max(xs): out.pop((x, y))
    for h, hw in HOOD.items():
        fw = 2 if h <= 22 else 1
        def mat(r, fr, h=h, fw=fw):
            sr = R[0] * r
            if fr > 0.2 and h <= 23:
                if abs(r) <= fw + 0.4: return 'f'
                if abs(r) <= fw + 1.4: return 't' if sr < 0 else 'o'
            if fr < -0.85 and abs(r) < 0.7 and h <= 23: return 'b'
            return None
        row = section(v, hw, hw, HOOD_F + 0.5 * (h - 17) / 8, mat)
        shade_row({c + round(sway * R[0]): m for c, m in row.items()}, -h + dn, out)
    ey = -21 + dn; fs = sorted(x for (x, y), c in out.items() if y == ey and c == 'f')
    if fs:                                                         # eyes: two toward you, one at the hood's edge side-on
        lo, hi = fs[0], fs[-1]; w = hi - lo + 1
        eyes = [lo + 1, hi - 1] if w >= 5 else ([hi, hi - 2] if F[0] > 0 else [lo, lo + 2]) if w >= 3 else [hi if F[0] > 0 else lo]
        for x in eyes: out[(x, ey)] = 'e'
    if roll:                                                       # shoulders roll: one side of the hump lifts a pixel
        side = 1 if R[0] * roll > 0 else -1
        for (x, y), c in list(out.items()):
            if -21 + dn <= y <= -15 + dn and x * side > 4 and (x, y - 1) not in out: out[(x, y - 1)] = c
    return out


def feet_layer(v, step=(0, 0), lift=(0, 0)):
    """Boots: 5 long, 4 wide, at r +-4; step moves each foot forward/back, lift raises it a pixel."""
    out = []
    for side, s, l in ((1, step[0], lift[0]), (-1, step[1], lift[1])):
        px = {}
        for f in [i * 0.5 for i in range(-3, 6)]:
            for r in [i * 0.5 for i in range(-4, 5)]:
                x, y, d = proj(v, 1 + s + f * 0.8, side * 4 + r * 0.5, 0)
                for hh in (0, 1):
                    px[(math.floor(x + 0.5), math.floor(y + 0.5) - hh - l)] = 'u' if hh == 0 else ('o' if f > 1.5 else 'u')
        out.append((proj(v, 1 + s, side * 4, 0)[2], px))
    return out


# ---------- the bell on his back ----------
B_F = -5; B_TOPH = 28


def bell_f(F): return B_F - 6 * F[0] ** 4                          # side-on it sits further back (-11), behind him over his hump
def bell_tilt(F): return 0                                          # round 4 (owner Dec 18): upright in every view; was round(30 * F[0] ** 5)                      # side-on its crown leans 30 deg forward over his shoulders, mouth down-back


def bell_tilted(cx, cy, deg, flash=False):
    """The bell drawn straight from its shape at a tilt (a solid of turning: every slice across its axis is a line side-on), so the
    outline stays clean; shaded like the upright one: lit top-left on screen, a highlight streak on the lit side, green drips on the dark."""
    a = math.radians(deg); ax = (math.sin(a), -math.cos(a)); pw = (math.cos(a), math.sin(a))        # axis (crown-ward), across
    n = len(B_BELL); half = (n - 1) / 2
    def rho(u):
        if u < 0 or u > n - 1: return -1
        i = int(u); f = u - i; return B_BELL[i] * (1 - f) + B_BELL[min(i + 1, n - 1)] * f
    info = {}
    for x in range(cx - 24, cx + 25):
        for y in range(cy - 24, cy + 25):
            dx, dy = x - cx, y - cy; u = half - (dx * ax[0] + dy * ax[1]); w = dx * pw[0] + dy * pw[1]
            if -2.5 <= u < -0.5 and abs(w) <= 1.2: info[(x, y)] = ('crown', u, w); continue
            r = rho(min(max(u, 0), n - 1)) if -0.5 <= u <= n - 0.5 else -1
            if r >= 0 and abs(w) <= r + 0.5: info[(x, y)] = ('body', u, w)
            elif n - 0.5 < u <= n + 0.5 and abs(w) <= 14: info[(x, y)] = ('mouth', u, w)
    body = {q for q, t in info.items() if t[0] == 'body'}
    px = metal(body, 'Q', 'n', 'N')
    left = -1 if pw[0] >= 0 else 1                                   # which way along 'across' is screen-left
    for q, (t, u, w) in info.items():
        r = rho(min(max(u, 0), n - 1))
        if t == 'crown': px[q] = 'n' if w * left > 0 else 'Q'
        elif t == 'mouth': px[q] = 'q'
        elif u >= n - 1.5: px[q] = 'Y' if w * left > r / 3 else 'y' if w * left > -r / 3 else 'n'
        elif abs(u - 8.5) < 0.5: px[q] = 'k'
        elif abs(u - 9.5) < 0.5: px[q] = 'r' if (q[0] + q[1]) % 4 else 'R'
        elif abs(u - 10.5) < 0.5: px[q] = 'R'
        elif abs(u - 11.5) < 0.5: px[q] = 'k'
        elif abs(u - 6) < 0.5 or abs(u - 13) < 0.5: px[q] = {'M': 'N', 'N': 'n', 'n': 'Q'}.get(px[q], px[q])
        elif 1 <= u <= 10 and abs(w * left - r * 2 / 3) < 0.55: px[q] = 'M' if 2 <= u <= 4 else 'N'
    return px


def bell_at(cx, top, deg):
    if not deg: return bell(cx, top, B_BELL)
    return bell_tilted(cx, top + 9, deg)


def rotate_px(px, cx, cy, deg):
    if not deg: return dict(px)
    a = math.radians(deg); ca, sa = math.cos(a), math.sin(a); out = {}
    xs = [q[0] for q in px]; ys = [q[1] for q in px]; m = 4
    for x in range(min(xs) - m, max(xs) + m + 1):
        for y in range(min(ys) - m, max(ys) + m + 1):
            dx, dy = x - cx, y - cy; sx = cx + dx * ca + dy * sa; sy = cy - dx * sa + dy * ca
            q = (math.floor(sx + 0.5), math.floor(sy + 0.5))
            if q in px: out[(x, y)] = px[q]
    return out


def rot_pt(x, y, cx, cy, deg):
    a = math.radians(deg); dx, dy = x - cx, y - cy
    return cx + dx * math.cos(a) - dy * math.sin(a), cy + dx * math.sin(a) + dy * math.cos(a)


def bell_layer(v, bdn=0, flash=False, glint=None, cracks=None):
    F, R = axes(v)
    cx = round(F[0] * bell_f(F)); top = -B_TOPH - 2 + bdn                                     # round 4: same rows in every view (dome -30, wrap -21/-20, lip -12)
    deg = bell_tilt(F)
    px = bell(cx, top, B_BELL)
    px[(cx - 1, top - 1)] = px[(cx + 1, top - 1)] = 'n'; px[(cx, top - 1)] = 'q'
    px[(cx - 1, top - 2)] = 'N'; px[(cx, top - 2)] = 'n'; px[(cx + 1, top - 2)] = 'Q'
    rimy = top + len(B_BELL) - 1
    for x in range(-15, 16): px[(cx + x, rimy)] = 'Y' if x < -7 else 'y' if x < 5 else 'n'
    for x in range(-14, 15): px[(cx + x, rimy + 1)] = 'q'
    for j, hw in enumerate(B_BELL):
        if j in (6, 13):
            dk = {'M': 'N', 'N': 'n', 'n': 'Q', 'Q': 'Q', 'v': 'V'}
            for x in range(-hw + 1, hw + 1):
                if (cx + x, top + j) in px: px[(cx + x, top + j)] = dk.get(px[(cx + x, top + j)], px[(cx + x, top + j)])
        if j == 9:                                                  # round 3: the rope wrapped round its waist, 2 px, light over dark
            for x in range(-hw - 1, hw + 2):
                px[(cx + x, top + 8)] = 'k'; px[(cx + x, top + 9)] = 'r' if (x + 20) % 4 else 'R'
                px[(cx + x, top + 10)] = 'R'; px[(cx + x, top + 11)] = 'k'
            if F[1] > 0.3:                                          # from behind: the knot, and the two straps up over his shoulders
                for x0 in (-6, 6):
                    for k_, (x, y) in enumerate(line((cx + x0, top + 8), (cx + x0 - (1 if x0 < 0 else -1), top + 1))):
                        px[(x - 1, y)] = 'k'; px[(x, y)] = 'r'; px[(x + 1, y)] = 'R'; px[(x + 2, y)] = 'k'
                for (dx, dy), c in {(-1, 8): 'k', (0, 8): 'r', (1, 8): 'k', (-2, 9): 'r', (-1, 9): 'r', (0, 9): 'R', (1, 9): 'R', (2, 9): 'R',
                                    (-1, 10): 'R', (0, 10): 'R', (1, 10): 'k', (-1, 11): 'r', (0, 12): 'R', (1, 11): 'R'}.items():
                    px[(cx + dx, top + dy)] = c
    if glint is not None:
        path = [(cx - B_BELL[j] + 1, top + j) for j in range(1, 12) if j != 6 and j != 9]
        for n, q in enumerate(path[glint % 10:glint % 10 + 2]):
            if q in px and px[q] not in 'kqrR': px[q] = 'M' if n == 0 else 'N'
    if cracks is not None:
        for n, (x, y) in enumerate(CRACKS):
            px[(cx + x, top + y)] = 'G' if (n + cracks) % 4 == 0 else 'g' if (n + cracks) % 4 == 1 else 'e'
    if flash:
        up = {'Q': 'n', 'n': 'N', 'N': 'M', 'q': 'Q', 'V': 'v', 'R': 'r'}
        px = {q: up.get(c, c) for q, c in px.items()}
    if deg:                                                        # side and diagonals: drawn tilted from its shape (no turned pixels)
        tl = bell_tilted(cx, top + 9, deg)
        if glint is not None:
            g = sorted((q for q, c in tl.items() if c in 'MN'), key=lambda q: (q[1], q[0]))
            if g: tl[g[(glint * 2) % len(g)]] = 'M'
        if cracks is not None:
            for n, (x, y) in enumerate(CRACKS):
                q = rot_pt(cx + x, top + y, cx, top + 9, deg); tl[(round(q[0]), round(q[1]))] = 'G' if (n + cracks) % 4 == 0 else 'g' if (n + cracks) % 4 == 1 else 'e'
        if flash: tl = {q: {'Q': 'n', 'n': 'N', 'N': 'M', 'q': 'Q', 'V': 'v', 'R': 'r'}.get(c, c) for q, c in tl.items()}
        px = tl
    px = {q: ('Q' if c in 'vV' else c) for q, c in px.items()}       # round 3: no blue/green drips, bronze only
    depth = -F[1] * bell_f(F)
    return depth, px, (cx, top, rimy)


CRACKS = [(-2, 0), (-3, 1), (-4, 2), (-6, 3), (-7, 4), (-8, 5), (-9, 6), (-10, 7), (-11, 8), (3, 1), (5, 2), (6, 3), (8, 4), (9, 5), (10, 6), (11, 7), (12, 8), (12, 9)]


def rope_layers(v, rimy, i=0, amp=1.2, phase=0.0, top=None):
    F, R = axes(v); out = []; bf = bell_f(F); cx = round(F[0] * bf)
    for s in (1, -1):
        bx = F[0] * bf + R[0] * 14 * s; dep = -(F[1] * bf + R[1] * 14 * s)
        if top is not None: bx, ry = rot_pt(bx, rimy, cx, top + 9, bell_tilt(F)); rimy_s = round(ry)
        else: rimy_s = rimy
        sw = math.sin((i / 10 + phase + (0.3 if s > 0 else 0)) * 2 * math.pi) * amp; px = {}
        n = -rimy_s + 1; x = bx
        for k in range(n):
            y = rimy_s + 1 + k; x = bx + sw * (k / max(1, n - 1)) ** 1.3
            px[(math.floor(x + 0.5), y)] = 'r' if k % 2 else 'R'
        inward = -1 if bx > 0 else 1
        px[(math.floor(x + 0.5) + inward, 0)] = 'R'
        out.append((dep, px))
    return out


# ---------- arms and the maul ----------
SH = (0.5, 9, 17); REST_R = (1, 10, 12); REST_L = (1, -10, 8)


def rest_maul(hand, lo=-90):
    """The big clapper's head resting on the floor ahead of the fist (it is too long to hang straight down now)."""
    s_ = max(-1, min(1, (R_BULB - hand[2]) / L_MAUL)); return maul_from(hand, max(lo, math.degrees(math.asin(s_))))


def arm_layer(v, sh, hand, dn=0, maul=None, big=True):
    """An arm from the shoulder to the fist (his own coordinates), elbow pushed out; with maul = (bulb f, r, h) the clapper in it."""
    el = ((sh[0] + hand[0]) / 2 - 1, (sh[1] + hand[1]) / 2 * 1.15, (sh[2] + hand[2]) / 2)
    pts = []
    for p in (sh, el, hand):
        x, y, d = proj(v, *p); pts.append((math.floor(x + 0.5), math.floor(y + 0.5) + dn))
    hx, hy, hd = proj(v, *hand); hx, hy = pts[-1]
    px = {}
    if maul is not None:
        bx, by, bd = proj(v, *maul); by += dn
        Ls = max(2.0, math.hypot(bx - hx, by - hy)); deg = math.degrees(math.atan2(-(by - hy), bx - hx))
        lay(px, clapper(hx, hy, deg, Ls, R_BULB))
    lay(px, sleeve(pts, 3)); lay(px, fist(hx, hy, big))
    return hd, px


def maul_from(hand, psi):
    return (hand[0] + L_MAUL * math.cos(math.radians(psi)), hand[1], hand[2] + L_MAUL * math.sin(math.radians(psi)))


def compose(v, dn=0, bdn=0, roll=0, sway=0, step=(0, 0), lift=(0, 0), hand=REST_R, maul=None, off=REST_L, i=0, rope_amp=1.2,
            flash=False, cracks=None, fx=None, glint=True, shdn=(0, 0)):
    """One frame of view v. Layers drawn far to near, each with its own outline."""
    F, R = axes(v)
    maul = maul if maul is not None else rest_maul(hand)
    shR = (SH[0], SH[1], SH[2] + shdn[0]); shL = (SH[0], -SH[1], SH[2] + shdn[1])
    layers = []
    bd, bpx, (bcx, btop, rimy) = bell_layer(v, bdn, flash, i if glint else None, cracks)
    bell_front = F[1] > 0.3
    layers.append((10 if bell_front else -10, rim(bpx)))
    for d, p in rope_layers(v, rimy, i, rope_amp, top=btop): layers.append((d + (12 if bell_front else -9), rim(p)))
    for d, p in feet_layer(v, step, lift): layers.append((-8, rim(p)))
    layers.append((0, rim(body_layer(v, dn, roll, sway))))
    if abs(F[0]) > 0.9:                                            # side-on: the harness strap from the bell over his shoulder, down his chest
        rn = 4 if -R[1] > 0 else -4; st = {}
        segs = [[(-6, rn, 20), (-1, rn, 21)], [(lean(16) + D_of(16) + 0.3, rn, 16.5), (D_of(11) + 0.3, rn, 10.5)]]   # over the hump behind his hood, then down his chest
        for pts in segs:
          sp = [proj(v, *q, ky=0) for q in pts]
          for a, b in zip(sp, sp[1:]):
            for k, (x, y) in enumerate(line((math.floor(a[0] + 0.5), math.floor(a[1] + 0.5) + dn), (math.floor(b[0] + 0.5), math.floor(b[1] + 0.5) + dn))):
                st[(x, y)] = 'r'; st[(x, y + 1)] = 'R'
        layers.append((0.5, rim(st)))
    for sh, hd, mp in ((shR, hand, maul), (shL, off, None)):
        d, p = arm_layer(v, sh, hd, dn, mp)
        layers.append((1 if d > -2.5 else -5, p))
    layers.sort(key=lambda q: q[0]); px = {}
    for d, p in layers: px.update(p)
    if fx: fx(px, dict(bell=(bcx, btop, rimy), v=v))
    return px


# ---------- states ----------
IDLE_DN = BL.IDLE_DN; IDLE_MS = BL.IDLE_MS


def stand(v): return compose(v, i=0)
def idle(v): return [compose(v, dn=IDLE_DN[n], bdn=IDLE_DN[n - 1], i=n) for n in range(10)]


WALK_MS = [150] * 6
def walk(v):
    out = []
    for n in range(6):
        p = n / 6; s = math.sin(2 * math.pi * p); c = math.cos(2 * math.pi * p)
        dn = [1, 0, 0, 1, 0, 0][n]; bdn = [0, 1, 0, 0, 1, 0][n]                  # bell bobs a beat late
        step = (2.2 * s, -2.2 * s); lift = (1 if c > 0.4 and n % 3 == 1 else 0, 1 if c < -0.4 and n % 3 == 1 else 0)
        hand = (REST_R[0] + 1.2 * s, REST_R[1], REST_R[2]); off = (REST_L[0] - 1.2 * s, REST_L[1], REST_L[2])
        rp = math.degrees(math.asin((R_BULB - hand[2]) / L_MAUL)); psi = rp + 7 * (1 + math.sin(2 * math.pi * p - 1.2))   # dragged, bumping
        out.append(compose(v, dn=dn, bdn=bdn, roll=1 if n < 3 else -1, shdn=(-1 if n < 3 else 0, 0 if n < 3 else -1), step=step,
                           lift=lift, hand=hand, maul=maul_from(hand, psi), off=off, i=n * 2, rope_amp=2.0))
    return out


def ground_hand(f, r, psi, bh=R_BULB): return (f, r, bh - L_MAUL * math.sin(math.radians(psi)))


# smash toward the way he faces: (hand f, r, h or None = solved onto the floor, maul angle psi in his forward/up plane, dn, ms)
SMASH = [((0, 10, 14), -120, 0, 110), ((-2, 10, 18), 200, -1, 100), ((-2, 9, 23), 150, -1, 100), ((-1, 8, 27), 112, -1, 100),
         ((0, 8, 28), 95, -1, 110), ((4, 8, 20), 10, 1, 50), ((6, 8, None), -40, 1, 100), ((6, 8, None), -40, 1, 110),
         ((4, 9, None), -62, 0, 120), (None, None, 0, 150)]


def floor_ring(px, v, f, r, rad, col, every=1, ky=KY):
    x0, y0, _ = proj(v, f, r, 0)
    for a in range(0, 360, 6):
        x = math.floor(x0 + rad * math.cos(math.radians(a)) + 0.5); y = math.floor(y0 + rad * 0.4 * math.sin(math.radians(a)) + 0.5)
        if (a // 6) % every == 0: px.setdefault((x, y), col)


def smash(v):
    frames, ms = [], []
    for n, (hd, psi, dn, t) in enumerate(SMASH):
        if hd is None: frames.append(stand(v)); ms.append(t); continue
        hand = hd if hd[2] is not None else ground_hand(hd[0], hd[1], psi)
        mp = maul_from(hand, psi)
        def fx(px, ctx, n=n, hand=hand, mp=mp):
            if n == 5:                                                       # the smear: the arc the bulb just swept down
                for a in range(10, 100, 5):
                    for dl in (-1, 0, 1):
                        q = (hand[0] + (L_MAUL + dl) * math.cos(math.radians(a)), hand[1], hand[2] + (L_MAUL + dl) * math.sin(math.radians(a)))
                        x, y, d = proj(v, *q); px.setdefault((math.floor(x + 0.5), math.floor(y + 0.5) + 1), 'w' if dl == 0 else 'Z')
            if n in (6, 7, 8):
                away = axes(v)[0][1] > 0.3                                      # facing away: the bell hides the blow, so the dust rises past it
                rad = ((n - 5) * 3 + 1) * (1.6 if away else 1)
                x0, y0, _ = proj(v, mp[0], mp[1], 0)
                for j, (dx, hh) in enumerate(((-5, 2), (-2, 4), (2, 4), (5, 2))):
                    x = math.floor(x0 + dx * (0.8 + (n - 6) * 0.4) * (2.4 if away else 1) + 0.5); y = math.floor(y0 - hh - (n - 6) * 2 - (14 if away else 0) + 0.5)
                    for q in ((0, 0), (1, 0), (0, 1)) if n < 8 else ((0, 0),): px.setdefault((x + q[0], y + q[1]), 'Z' if n < 8 else 'z')
                if n < 8:
                    for q in ((-4, 1), (-5, 1), (4, 0), (5, 1), (0, 2), (-1, 2)): px.setdefault((math.floor(x0 + 0.5) + q[0], math.floor(y0 + 0.5) + q[1]), 'k')
        frames.append(compose(v, dn=dn, bdn=dn, hand=hand, maul=mp, i=n, fx=fx)); ms.append(t)
    return frames, ms


# the Toll (round 2, owner Dec 18: "he should hit the bell behind him and ring the bell off of his back"): raise the maul in front (2),
# a moving 4-frame hold while the bar fills (shown twice), then UP AND BACK over his own right shoulder, the blow lands on the top of the
# bell on his back, the bell flashes and the ring leaves its mouth and spreads over the floor. No ground strike in any direction.
def toll_target(v):
    F, R = axes(v); return (bell_f(F) + 1, 5, 28)                           # top of the bell, on his right-hand side


def mouth_of(v, ctx):
    F, R = axes(v); cx, top, rimy = ctx['bell']; return rot_pt(cx, rimy + 1, cx, top + 9, bell_tilt(F))


def toll(v):
    frames, ms = [stand(v)], [150]
    for hand, psi in (((3, 9, 18), 40), ((3, 8, 22), 70)):
        frames.append(compose(v, hand=hand, maul=maul_from(hand, psi), i=len(frames))); ms.append(120)
    for rep in range(2):
        for n in range(4):
            hand = (3, 8, 23 + (0, 1, 2, 1)[n]); psi = (70, 78, 86, 78)[n]
            def fx(px, ctx, n=n, hand=hand, psi=psi):
                mx, my = mouth_of(v, ctx)
                for x in range(-14, 15):                                     # the bell hums: sparks crawl along its mouth
                    if (x + n * 2) % 5 == 0: px.setdefault((round(mx + x), round(my + 1)), 'N' if (x + n) % 2 else 'M')
                bx, by, _ = proj(v, *maul_from(hand, psi))
                for k in range(3):                                           # the clapper gathers glow
                    a = (n * 90 + k * 120); px.setdefault((math.floor(bx + 4 * math.cos(math.radians(a)) + 0.5), math.floor(by + 4 * math.sin(math.radians(a)) + 0.5)), 'g' if k else 'G')
            frames.append(compose(v, dn=-1 if n in (1, 2) else 0, hand=hand, maul=maul_from(hand, psi), i=len(frames), fx=fx)); ms.append(130)
    up = (0, 8, 27)                                                           # up and back over his shoulder (the swing you can read)
    def fx_up(px, ctx):
        for a in range(78, 112, 4):                                           # short trail from the hold to overhead
            x, y, _ = proj(v, *maul_from((1.5, 8, 26.5), a)); px.setdefault((math.floor(x + 0.5), math.floor(y + 0.5)), 'w')
    frames.append(compose(v, dn=-1, hand=up, maul=maul_from(up, 104), i=len(frames), fx=fx_up)); ms.append(80)
    tg = toll_target(v); want = (6, 8, 20); d = [w - t for w, t in zip(want, tg)]; L = math.sqrt(sum(q * q for q in d))
    hand = tuple(t + L_MAUL * q / L for t, q in zip(tg, d))
    for n in range(5):                                                        # the blow, then the ring leaves the bell's mouth to the floor
        def fx(px, ctx, n=n):
            cx, top, rimy = ctx['bell']; mx, my = mouth_of(v, ctx)
            if n == 0:                                                        # the trail from overhead down onto the bell
                for a in range(0, 6):
                    q = (0.5 * a / 5, 8, 30 - a * 0.4); x, y, _ = proj(v, *maul_from(q, 104 + a * 14))
                    px.setdefault((math.floor(x + 0.5), math.floor(y + 0.5)), 'w')
            if n <= 1:                                                        # the bell sings: short arcs off its dome
                bx, by, _ = proj(v, *tg)
                for r in (4, 7):
                    for a in range(200, 341, 20):
                        px.setdefault((math.floor(bx + r * math.cos(math.radians(a)) + 0.5), math.floor(by + r * 0.8 * math.sin(math.radians(a)) + 0.5)), 'M' if r == 4 else 'N')
            if n >= 1:
                t = (n - 1) / 3; cyr = my + (1 - my) * t; rx = 9 + 15 * t      # from the bell's mouth down to the floor round his feet
                for a in range(0, 360, 4):
                    x = math.floor(mx * (1 - t) + rx * math.cos(math.radians(a)) + 0.5); y = math.floor(cyr + rx * 0.35 * math.sin(math.radians(a)) + 0.5)
                    if n < 3 or a % 8 == 0: px.setdefault((x, y), 'G' if n == 1 else 'M' if n == 2 else 'g' if n == 3 else 'N')
        frames.append(compose(v, dn=1 if n < 2 else 0, bdn=1 if n == 1 else 0, hand=hand, maul=tg, flash=n in (0, 1), i=len(frames), fx=fx))
        ms.append((70, 110, 110, 120, 120)[n])
    frames.append(compose(v, hand=(2, 9, 16), maul=maul_from((2, 9, 16), -60), i=len(frames))); ms.append(130)
    frames.append(stand(v)); ms.append(150)
    return frames, ms


# ---------- front only: wail, vanish, death ----------
def wail():
    """Round 2 (owner Dec 18: "he's clipping in the middle"): one steady rear-up (the waist stretches, no gap), both arms flung up and
    out clear of the hood, the maul held straight up in his right fist; only the arms quiver, the cracks crawl and the rings roll off."""
    frames = []
    for n in range(8):
        q = (0, 1, 1, 0, 0, 1, 1, 0)[n]
        def fx(px, ctx, n=n):
            for x in (-1, 1): px[(x, -23)] = 'G'
        hand = (1, 13, 27 + q); off = (1, -13, 28 - q)
        frames.append(compose('s', dn=-2, bdn=-2, hand=hand, maul=maul_from(hand, 92), off=off, i=n, cracks=n, fx=fx, rope_amp=2))
    return frames, [130] * 8


def fade(px, a):
    """a: 1 = solid, 0 = gone. Colour letters stay; the renderer blends to the ground."""
    return {q: (c, a) for q, c in px.items()}


def vanish():
    """Round 2 (owner Dec 18: pixels of him peeked out): he pulls the maul in to his chest and ducks low; the bell lifts off his back,
    swings over him and comes down; every pixel of him above the bell's rim that the bell doesn't cover is gone (he is inside it)."""
    frames, ms = [], []
    chest = (2, 3, 13)
    for n, dn in enumerate((2, 4)):
        frames.append(compose('s', dn=dn, bdn=dn, i=n, hand=chest, maul=maul_from(chest, 15), off=(2, -4, 12))); ms.append(120)
    _, bpx, (cx, top, rimy) = bell_layer('s', 0)
    body = compose_nobell('s', dn=5, hand=chest, off=(2, -4, 11))
    for n, (lift, front, drop) in enumerate(((5, False, None), (11, True, None), (None, True, -12), (None, True, -5), (None, True, 0))):
        sh = -lift if drop is None else drop - rimy
        b = rim({(x, y + sh): c for (x, y), c in bpx.items()}); ry = rimy + sh
        px = {}
        if front:
            px.update({q: c for q, c in body.items() if q[1] > ry + 1})      # only what's below the rim stays (his legs, while it comes down)
            px.update(b)
        else: px.update(b); px.update(body)
        frames.append(px); ms.append(110)
    b = rim({(x, y - rimy): c for (x, y), c in bpx.items()})
    for n in range(5):                                                         # fades, soot and embers rising
        a = 1 - (n + 1) / 5; px = fade(b, a)
        frames.append(px); ms.append(140)
    frames.append({}); ms.append(400)
    return frames, ms


def compose_nobell(v, dn=0, hand=(1, 10, 10), off=(1, -10, 6)):
    """The figure without the bell or its ropes (for the vanish)."""
    layers = []
    for d, p in feet_layer(v): layers.append((-8, rim(p)))
    layers.append((0, rim(body_layer(v, dn))))
    for sh, hd, mp in ((SH, hand, maul_from(hand, 15)), ((SH[0], -SH[1], SH[2]), off, None)):         # maul held across his chest
        d, p = arm_layer(v, sh, hd, dn, mp); layers.append((1, p))
    px = {}
    for d, p in sorted(layers, key=lambda q: q[0]): px.update(p)
    return px


def rot_bell(angle, cx, cy):
    """The bell on its side (angle 90 = mouth to the right), rolled: points turned, shading worked out again (lit top-left)."""
    _, bpx, (bcx, top, rimy) = bell_layer('s', 0, glint=None)
    mid = ((top + rimy) / 2); src = {(x - bcx, y - mid): c for (x, y), c in bpx.items()}
    a = math.radians(angle); ca, sa = math.cos(a), math.sin(a); out = {}
    for x in range(-22, 23):
        for y in range(-22, 23):
            sx = ca * x + sa * y; sy = -sa * x + ca * y; q = (math.floor(sx + 0.5), math.floor(sy + 0.5))
            if q in src: out[(x, y)] = ('mouth' if q[1] > 5 and abs(q[0]) < 12 and src[q] not in 'yY' else src[q])
    body = {q for q, c in out.items() if c not in 'qyYrR' and c != 'mouth'}
    sh = metal(body, 'Q', 'n', 'N', 'M') if body else {}
    out.update(sh)
    for q, c in out.items():
        if c == 'mouth': out[q] = 'q'
    return {(x + cx, y + cy): c for (x, y), c in out.items()}


def death():
    """Round 4 (owner Dec 18: "the bell ringer is also a soul"): he reels, his knees go, and the soul leaves: the robe crumples to an
    empty heap on the floor (no hands, no boots, the hood's empty opening facing us), the bell slides off his back and lands on its side
    beside the heap, partly on its edge, and rocks to a stop. The heap and the hood's opening stay in view. No particles."""
    frames, ms = [], []
    seq = [dict(dn=-1, hand=(2, 13, 20), off=(2, -13, 19)), dict(dn=2, hand=(3, 10, 9), off=(3, -10, 7)), dict(dn=4, hand=(4, 10, 6), off=(4, -10, 5))]
    for n, s_ in enumerate(seq):
        frames.append(compose('s', dn=s_['dn'], bdn=s_['dn'], i=n, hand=s_['hand'], maul=rest_maul(s_['hand'], -60), off=s_['off'])); ms.append((140, 120, 100)[n])
    _, bpx, _ = bell_layer('s', 0)
    steps = [(0, None), (1, (25, 9, -20)), (2, (70, 15, -15)), (2, (100, 18, -14)), (2, (84, 18, -14)), (2, (92, 18, -14))]
    for n, (k, roll) in enumerate(steps):
        heap = robe_heap(k); px = {}
        if roll is None:                                                     # the bell still on what's left of his back, sinking
            px.update(rim({(x, y + 9): c for (x, y), c in bpx.items()})); px.update(heap)
        else:
            ang, bx, by = roll; px.update(heap); px.update(rim(rot_bell(ang, bx, by)))
        frames.append(px); ms.append((110, 100, 100, 120, 150, 700)[n])
    return frames, ms


def robe_heap(k):
    """The empty robe, crumpling: k 0 = slumped (the hood still up, eyes dying), 1 = sinking, 2 = flat on the floor."""
    H = (13, 9, 6)[k]; px = {}
    for y in range(-H, 1):
        t = (y + H) / H; hw = round(8 + 5 * t ** 0.7)
        for x in range(-hw, hw + 1):
            if y == -H and (x + 40) % 4 == 0: continue                      # a lumpy top edge (folds)
            px[(x, y)] = 'C' if x < -hw + 2 else 'b' if x > hw - 2 else 'B'
    for f0 in (-7, 6):                                                      # two deep folds
        for y in range(-H + 2, 0): px[(f0 + (y % 3 == 0) * (1 if f0 > 0 else -1), y)] = 'b'
    for y in range(-min(5, H - 1), 1):                                       # the rust robe spilling out in front, bronze hem
        hw = 4 + (y + 5) // 2
        for x in range(-hw, hw + 1): px[(x, y)] = 'H' if x < -hw + 2 else 'd' if x > hw - 2 else 'a'
    for x in range(-6, 7): px[(x, 0)] = 'Y' if x < -2 else 'y' if x < 3 else 'o'
    for x in range(-12, 13):                                                # the harness rope, gone slack across the heap
        y = -H // 2 - 1 + round(1.5 * math.sin(x / 3.0))
        if (x, y) in px: px[(x, y)] = 'r'; px[(x, y + 1)] = 'R'
    out = rim(px)
    hood = {}; hy = -H - (4 if k == 0 else 2)                               # the hood: up and dying (k 0), then slumped forward on the heap
    hws = [2, 3, 4, 5, 5, 5, 4] if k == 0 else [3, 4, 5, 5, 5]
    for j, hw in enumerate(hws):
        for x in range(-hw, hw + 1): hood[(x, hy + j)] = 'C' if x < -hw + 2 else 'b' if x > hw - 1 else 'B'
    oy = hy + (2 if k == 0 else 1)                                           # its empty opening, lined, facing us
    for x in range(-3, 4): hood[(x, oy)] = 't' if x < 0 else 'o'
    for j in (1, 2):
        for x in range(-3, 4): hood[(x, oy + j)] = 'f' if abs(x) <= 2 - (j == 2) else ('t' if x < 0 else 'o')
    if k == 0: hood[(-1, oy + 1)] = hood[(1, oy + 1)] = 'g'                  # the last of his eyes
    lay(out, hood)
    for sx in (-1, 1):                                                      # empty sleeves, flat, no hands in them
        sl = {}
        for x in range(9, 15):
            sl[(sx * x, -2)] = 'H' if sx < 0 else 'a'; sl[(sx * x, -1)] = 'd'
        sl[(sx * 15, -1)] = 'y'; sl[(sx * 15, -2)] = 'y'
        lay(out, sl)
    lay(out, clapper(-14, -3, 190, L_MAUL - 1, R_BULB))                     # the clapper dropped beside him
    return out


# ---------- output ----------
CW, CH, OX, GY = 56, 56, 28, 48
BGc = BL.GROUND


def render(px, w=CW, h=CH, ox=OX, gy=GY):
    im = Image.new('RGB', (w, h), BGc)
    for (x, y), c in px.items():
        a = 1.0
        if isinstance(c, tuple): c, a = c
        X, Y = ox + x, gy + y
        if 0 <= X < w and 0 <= Y < h:
            col = RGBP[c]; im.putpixel((X, Y), tuple(round(col[j] * a + BGc[j] * (1 - a)) for j in range(3)))
    return im


PLACE = {'nw': (0, 0), 'n': (1, 0), 'ne': (2, 0), 'w': (0, 1), 'e': (2, 1), 'sw': (0, 2), 's': (1, 2), 'se': (2, 2)}


def compass(per_view, k=6):
    s = Image.new('RGB', (CW * 3, CH * 3), BGc)
    for v, (i, j) in PLACE.items(): s.paste(render(per_view[v]), (i * CW, j * CH))
    d = ImageDraw.Draw(s)
    for i in (1, 2): d.line([(i * CW, 0), (i * CW, CH * 3)], fill=(98, 108, 104)); d.line([(0, i * CH), (CW * 3, i * CH)], fill=(98, 108, 104))
    return BL.up(s, k)


def turntable(k=6):
    s = Image.new('RGB', (CW * 4, CH * 2), BGc)
    for n, v in enumerate(ORDER): s.paste(render(stand(v)), (n % 4 * CW, n // 4 * CH))
    big = BL.up(s, k); d = ImageDraw.Draw(big)
    for j in range(2):
        for name, row in (('dome', -30), ('wrap', -21), ('hood', -25), ('lip', -12), ('belt', -10), ('feet', 0)):
            y = (j * CH + GY + row) * k
            for x in range(0, big.width, 10): d.line([(x, y), (x + 4, y)], fill=(255, 80, 200))
            d.text((2, y - 11), name, fill=(255, 80, 200))
    for n, v in enumerate(ORDER): d.text(((n % 4) * CW * k + 6, (n // 4) * CH * k + 4), v, fill=(240, 236, 220))
    return big


def frame_rows(px):
    px = {q: (c[0] if isinstance(c, tuple) else c) for q, c in px.items()}
    if not px: return {'rows': [], 'ax': 0, 'by': 0}
    xs = [q[0] for q in px]; ys = [q[1] for q in px]; x0, y0 = min(xs), min(ys)
    rows = [''.join(px.get((x, y), '.') for x in range(x0, max(xs) + 1)) for y in range(y0, max(ys) + 1)]
    return {'rows': rows, 'ax': -x0, 'by': max(ys)}


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '/tmp/bell8'; os.makedirs(out, exist_ok=True)
    turntable().save(out + '/turntable.png')
    V = {v: {'stand': [stand(v)], 'idle': idle(v), 'walk': walk(v)} for v in ORDER}
    T = {}
    for v in ORDER:
        V[v]['smash'], T['smash'] = smash(v)
        V[v]['toll'], T['toll'] = toll(v)
    BL.gif(out + '/idle.gif', [compass({v: V[v]['idle'][n] for v in ORDER}) for n in range(10)], IDLE_MS)
    BL.gif(out + '/walk.gif', [compass({v: V[v]['walk'][n] for v in ORDER}) for n in range(6)], WALK_MS)
    for st in ('smash', 'toll'):
        fr = [compass({v: V[v][st][n] for v in ORDER}) for n in range(len(T[st]))]
        BL.gif(out + '/%s.gif' % st, fr, T[st])
        if st == 'smash': BL.gif(out + '/smash-slow.gif', fr, [t * 3 for t in T[st]])
    F = {}
    for st, fn in (('wail', wail), ('vanish', vanish), ('death', death)):
        fr, ms = fn(); F[st] = fr
        BL.gif(out + '/%s.gif' % st, [BL.up(render(p, 64, 62, 32, 52), 6) for p in fr], ms)
    data = {'pal': PAL, 'ms': {'idle': IDLE_MS, 'walk': WALK_MS, **T}, 'views': {v: {s: [frame_rows(p) for p in fr] for s, fr in V[v].items()} for v in ORDER},
            'front': {s: [frame_rows(p) for p in fr] for s, fr in F.items()}}
    json.dump(data, open(out + '/bell8.json', 'w'))
    print('wrote', out)
