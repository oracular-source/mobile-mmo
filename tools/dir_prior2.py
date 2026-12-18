"""The Drowned Prior (take C, 36 px, owner OK'd Dec 18: "this looks better, let's go with it") in 8 directions. DRAFT, not in the game.
Stand, idle, walk, overhead lantern slam and the Grasp cast in all 8; his half-health wail, vanish and death facing you only.

HOW HE TURNS: he is a swollen bell of a robe, so every view is the SAME body of revolution, drawn row by row from the model sheet in
tools/boss_looks_prior.py (round 2). Each row is a circle of a measured radius; a pixel at screen x on that row looks at the surface point
at angle asin(x / r), and his facing (s 0, se 45, e 90, ne 135, n 180, nw 225, w 270, sw 315 degrees) says which part of the robe that is
(open robe front, trim, soot cloak, hood opening, back seam). So the outline, the hood, the hem and the pool are identical numbers in every
view, and only what faces you changes. Light is worked out on screen (top-left lit, right side dark) per view, so the left views are relit,
never mirrored. Anything on him (eyes, barnacles, weed, the belly hand, the water stream, the arm and lantern) is a point at an angle around
him, turned the same way; behind him (cos < 0) it is drawn before the body, so it hides or peeks out.
MODEL SHEET (from the approved front, y = 0 the hem's bottom row, x = 0 his middle):
  hood tip y-35 (bent point, 3 px), hood dome rows y-33..-23 half-widths 3,5,6,7,7,7,7,7,7,7,7; shoulders y-22..-21 half-width 8
  body bell y-20..0: half-width 8 at the shoulder growing to 12 by y-12 and staying 12 to the hem (25 wide), notched wet hem
  face-water opening rows y-29..-24 (half-angle from half-widths 2,4,4,4,4,3 on the 7 px hood), lining row y-30 and y-23, eyes at +-16 deg on y-26
  robe front: half-width 2 at y-20 to 6 at the hem, gold trim at its edges, cord y-11 (middle) / y-10 (sides)
  water stream 3 px from y-23 to the pool; pool 31 x 5 (rows y-2..2)
  right arm: shoulder (-90 deg, r 8, y-18), elbow (-80, 11, y-19), hand (-70, 14, y-17); lantern 5 x 7 hanging 2 rows under the hand
  left hand on the belly at (+25 deg, y-10)
WHO SEES WHAT: toward you (s, se, sw) = the water-filled hood with two green lights; side (e, w) = the opening edge-on, one light at the
  hood's edge, water sheeting down his front edge; away (n, ne, nw) = no lights, the hood's back seam. Right-handed: lantern on the viewer's
  left facing s, in front of him facing e (near), behind him facing w (far), on the viewer's right facing n.
HIS WAY OF MOVING: he drags, he doesn't step: the trunk sways and slumps, the hem sloshes the other way, the lantern lags a beat, the pool
  goes with him and ripples. The slam always lands toward the way he faces; no frame of it is held over 0.2 s. The Grasp hold keeps pulsing.
  python3 tools/dir_prior2.py [out]   -> turntable.png, idle/walk/slam/slam-slow/grasp .gif (compass), wail/vanish/death .gif, prior8.json"""
import json, math, os, sys
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import boss_looks_prior as B

PAL = B.PAL
VIEWS = {'s': 0, 'se': 45, 'e': 90, 'ne': 135, 'n': 180, 'nw': 225, 'w': 270, 'sw': 315}
HOOD = {-33: 3, -32: 5, -31: 6, -30: 7, -29: 7, -28: 7, -27: 7, -26: 7, -25: 7, -24: 7, -23: 7, -22: 8, -21: 8}
FACE = {-29: 2, -28: 4, -27: 4, -26: 4, -25: 4, -24: 3}
TIP = {'s': -3, 'se': -3, 'e': -2, 'ne': 0, 'n': 3, 'nw': 3, 'w': 2, 'sw': 0}        # the bent point leans to his right and back


def bell(y, a, b): return round(a + b * math.sin(min(1, max(0, (y + 21) / 21) * 1.25) * math.pi * 0.62))
def radius(y): return HOOD[y] if y in HOOD else bell(y, 8, 4.5)
def robe_r(y): return bell(y, 2, 4) if y >= -20 else 0
def wrap(a): return (a + 180) % 360 - 180
def proj(az, r, y, phi): return (round(r * math.sin(math.radians(az + phi))), y), math.cos(math.radians(az + phi))
def belly(y, phi): return round(math.sin(math.radians(phi))) if -16 <= y <= -3 else 0


def body(phi, t=0, eyes=True, lap=True):
    """The body of revolution for facing phi. Returns pixels (no outline)."""
    px = {}
    for y in range(-33, 1):
        r = radius(y); cx = belly(y, phi); row = {}
        for x in range(-r, r + 1):
            a = wrap(math.degrees(math.asin(max(-1, min(1, x / (r + 0.5))))) - phi)
            back = abs(wrap(a - 180))
            if y in FACE or y in (-30, -23):
                F = math.degrees(math.asin(min(1, (FACE.get(y, 2) + 0.5) / (r + 0.5))))
                if y in FACE and abs(a) < F: row[x] = 'h'; continue
                if abs(a) < F + 11 and (y in FACE or abs(a) < 20): row[x] = 'Y'; continue           # lining, coloured below
            A = math.degrees(math.asin(min(1, (robe_r(y) + 0.5) / (r + 0.5)))) if robe_r(y) else 0
            if A and abs(a) < A: row[x] = 'R'; continue
            if A and abs(a) < A + 10: row[x] = 'T'; continue
            if y <= -23 and back < 7: row[x] = '|'                           # the hood's back seam
            elif y >= -19 and (31 <= back <= 40 or 66 <= back <= 74): row[x] = '|'   # wet folds clinging down his back
            else: row[x] = 'K'
        xs = sorted(row)
        rx = [x for x in xs if row[x] == 'R']
        for x in xs:
            c = row[x]
            if c == 'K': c = 'C' if x <= xs[0] + 1 else 'b' if x >= xs[-1] - 1 else 'B'
            elif c == '|': c = 'b'
            elif c in 'YT': c = 'y' if x < 0 or (c == 'T' and rx and x < rx[0]) else 'o'
            elif c == 'R':
                c = 'H' if x <= rx[0] + 1 else 'd' if x >= rx[-1] else 'a'
                if y > -13 and len(rx) > 6 and x in (rx[0] + 3, rx[-1] - 2): c = 'd'
                if y == (-11 if abs(x - (rx[0] + rx[-1]) / 2) < len(rx) * 0.3 else -10): c = 'Y' if x == rx[0] + 2 else 'y' if x < (rx[0] + rx[-1]) / 2 else 'o'
            px[(x + cx, y)] = c
    for x in range(-12, 13):
        if x % 5 == 2: px.pop((x, 0), None)
    for x in range(-6, 7):                                   # a hard collar line under the hood, so the hood never reads as hair
        if px.get((x, -22)) in ('B', 'C', 'b'): px[(x, -22)] = 'k'
    if lap:                                                  # the water in the hood laps
        for x in range(-4, 5):
            y = -28 + (1 if (x + t) % 6 < 3 else 0)
            if px.get((x, y)) == 'h': px[(x, y)] = 'j'
    if eyes:
        for az in (-16, 16):
            (x, _), z = proj(az, 7, -26, phi)
            if z > 0.12 and px.get((x, -26)) in ('h', 'j'): px[(x, -26)] = 'j' if t % 8 == 5 else 'e'
    # the bent point
    d = TIP[next(k for k, v in VIEWS.items() if v == phi % 360)]
    for x in (-1, 0, 1): px[(x + (1 if d > 2 else -1 if d < -2 else 0), -34)] = 'B'
    for x in ([d, d - (1 if d > 0 else -1)] if d else [0]): px[(x, -35)] = 'C' if x < 0 else 'B'
    # barnacles, weed, glints: points round him
    for az, r, y, c in ((-55, 8, -21, 'n'), (-70, 8, -20, 'n'), (55, 8, -21, 'n'), (70, 8, -20, 'n'), (50, 6, -31, 'n'), (-66, 12, -10, 'n'),
                        (85, 12, -6, 'n'), (-55, 8, -20, 'N'), (75, 9, -19, 'N'), (-66, 12, -9, 'N'), (85, 12, -5, 'N'), (150, 12, -14, 'n'),
                        (160, 11, -13, 'N'), (-140, 8, -26, 'n')):
        (x, _), z = proj(az, r, y, phi)
        if z > 0.15 and (x, y) in px and px[(x, y)] in 'BCb': px[(x, y)] = c
    sw = (0, 0, 1, 1, 0, 0, -1, -1)[t % 8]
    for j, (r, y) in enumerate(((3, -32), (4, -31), (5, -30), (6, -29))):
        (x, _), z = proj(30, r + 0.5, y, phi)
        if z > 0.1: px[(x + (sw if j > 1 else 0), y)] = 'V' if j < 2 else 'w'
    for q in ((-5, -31), (-3, -32)):
        if px.get(q) in ('C', 'B'): px[q] = 'x'
    return px


def lantern_px(cx, top, fl, side=False):
    lan = {}
    if not side: B.lantern2(lan, cx, top, fl); return lan
    rows = ["..lll..", ".lLgLl.", "lLGWgLl"[:7], ".lLgLl.", "..lll.."]             # lying on its side, the flame guttering
    return B.stamp(rows, cx - 3, top)


def arm_and_lantern(phi, pose, t, dy=0):
    """pose: hand (az, r, y) and lantern ring (az, r, y) or None (hangs 2 under the hand). Returns (pixels, lantern, z, hand screen)."""
    hand = pose.get('hand', (-70, 14, -17)); ring = pose.get('ring')
    (hx, hy), z = proj(*hand, phi); hy += dy
    sh, _ = proj(-90, 8, -18 + dy, phi); el, _ = proj(-80, 11, -19 + dy, phi)
    pts = [sh, el, (hx, hy)] if abs(hx - sh[0]) > 3 and abs(el[0]) > abs(sh[0]) else [sh, (hx, hy)]
    arm = {}; B.sleeve(arm, pts, wide=2)
    if ring is None: rx, ry = hx, hy + 2
    else: (rx, ry), _ = proj(*ring, phi); ry += dy
    lan = lantern_px(rx + pose.get('lag', 0), ry, t)
    fx = {}
    if ring is None or ry > hy: B.chain(fx, (hx, hy + 1), (rx + pose.get('lag', 0), ry - 1))
    return arm, lan, fx, z, (hx, hy)


def stream(phi, t, top=-23, wide=None):
    fx = {}; s = math.sin(math.radians(phi)); c = math.cos(math.radians(phi))
    if c < -0.3: return fx
    for y in range(top, 1):
        xs = round((radius(y) + 0.6) * s) + belly(y, phi)
        cols = (xs - 1, xs, xs + 1) if abs(s) < 0.5 else (xs, xs + (1 if s > 0 else -1))
        if wide: cols = range(xs - wide // 2, xs + wide // 2 + 1)
        for i, x in enumerate(cols):
            k = (y - t * 2 + i) % 5
            fx[(x, y)] = ('X' if i == 0 else 'Q') if k == 0 else 'Q' if k == 1 else 'j' if i == len(cols) - 1 else 'q'
    if c > -0.3: fx[(round(12 * s) - 2, -1)] = fx[(round(12 * s) + 2, -1)] = 'Q' if t % 2 else 'q'
    return fx


def shift(px, dx_of_y):
    return {(x + dx_of_y(y), y): c for (x, y), c in px.items()}


def figure(view, t=0, n=8, pose=None, sway=0, slump=False, slosh=0, rings=(), smear=None, extra=None, eyes=True, drips=True, rx=15):
    phi = VIEWS[view]; pose = pose or {}
    bd = body(phi, t, eyes)
    bd = shift(bd, lambda y: sway if y <= -8 else (sway // 2 if y <= -3 else slosh))
    bd = B.slump(bd, -18, slump)
    arm, lan, cfx, z, hand = arm_and_lantern(phi, pose, t, dy=1 if slump else 0)
    arm = shift(arm, lambda y: sway); lan = shift(lan, lambda y: sway); cfx = shift(cfx, lambda y: sway)
    # the belly hand (his left)
    (bx, _), bz = proj(25, 12, -10, phi)
    if bz > 0.3:
        for q, c in (((bx, -10), 's'), ((bx - 1, -10), 's'), ((bx, -9), 'S'), ((bx - 1, -9), 'S')): bd[(q[0] + sway // 2, q[1])] = c
    fx = stream(phi, t) if pose.get('stream', True) else {}
    fx = shift(fx, lambda y: sway if y <= -8 else 0)
    rg = list(rings)
    if drips:
        src = [(-10, 0, 2, 1), (10, 0, 2, 5), (-5, 0, 2, 6)] + ([(lan and min(q[0] for q in lan) + 2, max(q[1] for q in lan) + 1, 2, 3)] if z > -0.2 else [])
        d, r2 = B.drips(src, t, n); fx.update(d); rg += r2
    if math.cos(math.radians(phi)) > -0.3: rg += [(-1, 1, t % 4), (1, 2, (t + 2) % 4)]
    base = B.pool(t, n, rx, 2, rg, deep=2, off=0)
    out = dict(base)
    if z < 0:                                                  # far arm and lantern: behind him
        out.update(B.rim(arm)); out.update(B.rim(lan)); out.update(cfx)
    out.update(B.rim(bd))
    for q, c in fx.items():
        if q not in bd or c in 'XQqj': out[q] = c
    if z >= 0:
        out.update(cfx); out.update(B.rim(arm)); out.update(B.rim(lan))
    if smear:
        if z >= 0: B.smear(out, smear[0], smear[1], smear[2], set(B.rim(lan))); out.update(B.rim(lan))
        else:                                                  # swinging away from you: the streak shows only past his outline
            tmp = {}; B.smear(tmp, *smear); solid = B.rim(bd)
            for q, c in tmp.items():
                if q not in solid: out[q] = c
    global SOLID; SOLID = B.rim(bd)
    if extra: extra(out, view, t)
    return out, lan, z


SOLID = {}
def put(px, q, c, phi):
    """Ground effects in front of him: hidden behind his body when he faces away."""
    if math.cos(math.radians(phi)) < -0.3 and q in SOLID: return
    px[q] = c


def ahead(phi, dist, side=0):
    """A ground spot dist px ahead of him (and side px to his left), on screen (the ground is seen at half height)."""
    f = math.radians(phi)
    return (round(math.sin(f) * dist + math.cos(f) * side), round(math.cos(f) * dist * 0.25 - math.sin(f) * side * 0.25) + 1)


def lc(lan): return B.lcenter(lan)


# ---------- animations ----------
IDLE = [dict(t=i, slump=i in (3, 4, 5, 6)) for i in range(8)]
WALK_S = (0, 1, 1, 0, -1, -1)
def walk(view, i):
    s = WALK_S[i]; lag = WALK_S[i - 1] - s
    phi = math.radians(VIEWS[view]); bx, by = -math.sin(phi), -math.cos(phi)
    rings = [(round(bx * 13) + (i % 2), 1 if by > 0 else -1, i % 3)]
    return figure(view, i, 6, pose={'lag': lag}, sway=s, slump=i in (1, 4), slosh=-s, rings=rings)[0]


SLAM = [{}, {'hand': (-80, 13, -22), 'ring': (-85, 16, -24)}, {'hand': (-60, 9, -28), 'ring': (-65, 12, -33)},
        {'hand': (-25, 6, -31), 'ring': (-20, 8, -40)}, {'hand': (-10, 9, -23), 'ring': (-5, 13, -15)}, {'hand': (0, 12, -13), 'ring': (0, 15, -7)},
        {'hand': (-15, 12, -11), 'ring': (-10, 14, -7)}, {'hand': (-50, 13, -15), 'ring': (-50, 14, -13)}, {}]
SLAM_MS = [130, 150, 150, 150, 60, 70, 140, 150, 160]


def arc_ctrl(phi, p0, p1):
    """Bend the streak outward: over the top and down in side views, out past his right side facing toward or away."""
    sn = abs(math.sin(math.radians(phi))); rs = math.sin(math.radians(phi - 90)); rs = -1 if abs(rs) < 0.3 else (1 if rs > 0 else -1)
    side = (p0[0] + 9 * rs, (p0[1] + p1[1]) // 2); over = (p1[0], p0[1] - 2)
    return (round(over[0] * sn + side[0] * (1 - sn)), round(over[1] * sn + side[1] * (1 - sn)))


def slam(view, i):
    phi = VIEWS[view]; sm = None
    if i in (4, 5):
        _, prev, _ = figure(view, i - 1, 9, pose=dict(SLAM[i - 1], stream=True), drips=False)
        _, cur, _ = figure(view, i, 9, pose=SLAM[i], drips=False)
        p0, p1 = lc(prev), lc(cur)
        sm = (p0, arc_ctrl(phi, p0, p1), p1)
    def splash(px, v, t):
        if i in (5, 6):
            (fx_, _), _ = proj(0, 15, 0, phi); fy = round(3 * math.cos(math.radians(phi)))
            pts = ((-4, 0), (-3, -1), (-5, -2), (4, 0), (5, -1), (6, -2), (-2, -3), (2, -3)) if i == 5 else ((-6, -1), (-7, -3), (6, -1), (7, -3), (-8, 1), (8, 1))
            away = math.cos(math.radians(phi)) < -0.3
            for dx, dy in pts:
                q = (fx_ + dx, fy + dy)
                if not away or px.get(q, 'p') in 'pPqQ': px[q] = 'X' if i == 5 else 'Q'
    return figure(view, i, 9, pose=SLAM[i], smear=sm, extra=splash, drips=False)[0]


GRASP_HOLD = {'hand': (-40, 7, -34), 'ring': (-40, 7, -42)}
def grasp(view, i):
    """0-3 = the hold (loops, pulsing), 4-5 = the release thrust down."""
    phi = VIEWS[view]
    if i < 4:
        def glow(px, v, t):
            (cx, _), _ = proj(-40, 7, 0, phi); cy = -39
            r = (4, 5, 6, 5)[i]
            for k in range(24):
                a = k * math.pi / 12 + i * 0.25
                q = (cx + round(r * math.cos(a)), cy + round(r * math.sin(a)))
                if px.get(q) not in ('l', 'L', 'G', 'W', 'g', 's', 'S'): px[q] = 'G' if (k + i) % 6 == 0 else 'g'
            for j, sd in enumerate((-8, 0, 8)):                # ghost hands starting to rise from the pool ahead of him
                hx, gy = ahead(phi, 14, sd); h = 1 + (i + j) % 3
                for yy in range(h): put(px, (hx, gy - yy), 'g', phi)
                put(px, (hx - 1, gy - h), 'G', phi); put(px, (hx + 1, gy - h), 'G', phi)
        return figure(view, i, 4, pose=dict(GRASP_HOLD), extra=glow, drips=False)[0]
    pose = [{'hand': (-10, 9, -23), 'ring': (-5, 13, -15)}, {'hand': (0, 12, -13), 'ring': (0, 15, -7)}][i - 4]
    def burst(px, v, t):
        sx, fy = ahead(phi, 14)
        rr = 4 if i == 4 else 8
        for k in range(20):
            a = k * math.pi / 10; put(px, (sx + round(rr * math.cos(a)), fy + round(rr * 0.35 * math.sin(a))), 'G' if k % 2 else 'g', phi)
    sm = None
    if i == 4:
        _, prev, _ = figure(view, 0, 4, pose=dict(GRASP_HOLD), drips=False); _, cur, _ = figure(view, 4, 4, pose=pose, drips=False)
        sm = (lc(prev), arc_ctrl(phi, lc(prev), lc(cur)), lc(cur))
    return figure(view, i, 4, pose=pose, extra=burst, smear=sm, drips=False)[0]


# ---------- front only ----------
def rear(px, r):
    """Rear back: everything above row -18 lifts r rows; the row at -18 is repeated to fill (never squashed)."""
    if not r: return px
    out = {}
    for (x, y), c in px.items():
        if y <= -18: out[(x, y - r)] = c
        else: out[(x, y)] = c
    row = {x: c for (x, y), c in px.items() if y == -17}
    for k in range(r):
        for x, c in row.items(): out.setdefault((x, -18 - k), c)
    return out


def wail(i):
    r = (0, 1, 2, 2, 2, 1, 0, 0)[i]; flare = i in (2, 3, 4)
    def fx(px, v, t):
        if flare:
            for ex in (-2, 2):
                for q in ((ex, -26 - r), (ex, -27 - r)): px[q] = 'E'
                px[(ex + (1 if ex > 0 else -1), -26 - r)] = 'e'
            for k in range(10):                                   # the lights flare: a ring of rays round the hood
                a = k * math.pi / 5 + i * 0.3; L = 10 + (i - 2) * 2
                q = (round(L * math.cos(a)), -26 - r + round(L * 0.8 * math.sin(a)))
                if q not in px or px[q] in 'pPqQ': px[q] = 'G' if k % 2 else 'g'
        if i in (3, 4, 5, 6):                                     # water surges out of the hood
            for y in range(-24 - r, 1):
                for x in range(-2, 3): px[(x, y)] = 'XQqQX'[(x + y + t) % 5]
    px, lan, z = figure('s', i, 8, pose={'stream': True}, extra=None, rx=15 + (2 if i in (4, 5, 6) else 0),
                        rings=[(-8, 1, (i - 3) % 4), (8, 1, (i - 2) % 4)] if i >= 3 else ())
    body_only = {q: c for q, c in px.items() if c not in 'pPqQX'}
    pool_ = {q: c for q, c in px.items() if c in 'pPqQX'}
    out = dict(pool_); out.update(rear(body_only, r)); fx(out, 's', i)
    return out


def _hash(x, y, k): return ((x * 73856093) ^ (y * 19349663) ^ (k * 83492791)) & 1023


def vanish(i):
    """He dissolves into water and sinks into his own pool."""
    sink = (0, 2, 4, 7, 10, 14, 19, 25, 31, 38)[i]
    px, lan, z = figure('s', i, 8, eyes=i < 6, rx=15 + min(4, i // 2), rings=[(-6, 1, i % 4), (6, 1, (i + 2) % 4), (0, 2, (i + 1) % 4)])
    pool_ = {q: c for q, c in px.items() if q[1] >= -2 and c in 'pPqQX'}
    out = dict(pool_)
    for (x, y), c in px.items():
        if c in 'pPqQX' and y >= -2: continue
        ny = y + sink
        if ny > 0: continue
        if i >= 2 and _hash(x, y, 1) % 10 < i - 1 and c != 'k': c = 'qQjp'[_hash(x, y, 2) % 4]     # cloth turning to water
        if i >= 4 and c == 'k' and _hash(x, y, 3) % 10 < i - 3: continue
        out[(x, ny)] = c
    for x in range(-12, 13):                                       # the line where he meets the water
        if i in range(1, 9) and (x + i) % 3: out[(x, 0)] = 'Q'
    for k in range(6):                                             # drops shed as he goes
        if i >= 2:
            x = -10 + _hash(k, i, 4) % 21; y = -30 + sink + _hash(k, i, 5) % 12
            if y < 0: out[(x, y)] = 'X'
    return out


def death(i):
    """He collapses into the pool: rows leave the middle of the robe (never squashed), the lights go out, the lantern rolls away."""
    k = (0, 2, 4, 7, 10, 13, 16, 18, 19, 19)[i]
    lan_pose = [None, {'ring': (-70, 14, -8)}, {'ring': (-70, 14, -7)}][min(i, 2)] if i < 3 else None
    pose = {'stream': i < 5}
    if lan_pose: pose.update(lan_pose)
    px, lan, z = figure('s', i, 8, pose=pose, eyes=i < 3, drips=False, rings=[(-4, 1, i % 4), (5, 2, (i + 1) % 4)])
    if i >= 3:                                                     # lantern rolled away on its side
        px = {q: c for q, c in px.items() if q not in B.rim(lan) or c in 'pPqQX'}
        pool_ = B.pool(i, 8, 15, 2, [], deep=2, off=0)
        for q in B.rim(lan):
            if q in pool_: px[q] = pool_[q]
        side = lantern_px((-15, -17, -19, -20, -20, -20, -20)[i - 3], -4, i, side=True)
        if i >= 7: side = {q: ('g' if c in 'GW' else c) for q, c in side.items()}
        for q, c in B.rim(side).items(): px[q] = c
    out = {}
    for (x, y), c in px.items():
        if c in 'pPqQX' and y >= -2: out[(x, y)] = c; continue
        if y < -2 and c in 'lLgGWc' and i >= 3: out[(x, y)] = c; continue
        if -2 - k < y <= -2 and c not in 'lLgGWc': continue           # the middle rows leave
        out[(x, y + k if y <= -2 - k else y)] = c
    if i >= 5:                                                     # water still runs out of the hollow hood onto the heap
        for y in range(-24 + k + 1, 1):
            if (y + i) % 3: out[(0, y)] = 'q'
    return out


# ---------- output ----------
CW, CH, OX, OY = 46, 54, 23, 46


def img(px, w=CW, h=CH, ox=OX, oy=OY): return B.render(px, None, w, h, ox, oy)
def up(im, k=6): return im.resize((im.width * k, im.height * k), Image.NEAREST)
PLACE = {'nw': (0, 0), 'n': (1, 0), 'ne': (2, 0), 'w': (0, 1), 'e': (2, 1), 'sw': (0, 2), 's': (1, 2), 'se': (2, 2)}


def compass(get, k=6):
    s = Image.new('RGB', (CW * 3, CH * 3), B.BG)
    for v, (i, j) in PLACE.items(): s.paste(img(get(v)), (i * CW, j * CH))
    s = up(s, k); d = ImageDraw.Draw(s)
    for v, (i, j) in PLACE.items(): d.text((i * CW * k + 6, j * CH * k + 6), v, fill=(30, 30, 34))
    for i in (1, 2):
        d.line([(i * CW * k, 0), (i * CW * k, s.height)], fill=(96, 104, 100)); d.line([(0, i * CH * k), (s.width, i * CH * k)], fill=(96, 104, 100))
    return s


def rows_of(px):
    xs = [q[0] for q in px]; ys = [q[1] for q in px]; x0, y0 = min(xs), min(ys)
    g = [['.'] * (max(xs) - x0 + 1) for _ in range(max(ys) - y0 + 1)]
    for (x, y), c in px.items(): g[y - y0][x - x0] = c
    return {'x0': x0, 'y0': y0, 'rows': [''.join(r) for r in g]}


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '/tmp/prior8b'; os.makedirs(out, exist_ok=True)
    order = ['s', 'se', 'e', 'ne', 'n', 'nw', 'w', 'sw']
    stand = lambda v: figure(v, 0, 8, drips=False)[0]
    # turntable with guide lines: hood top, shoulder row, cord row, hem
    tt = Image.new('RGB', (CW * 8, CH), B.BG)
    for i, v in enumerate(order): tt.paste(img(stand(v)), (i * CW, 0))
    tt = up(tt); d = ImageDraw.Draw(tt)
    for y, col in ((-35, (200, 80, 80)), (-21, (80, 80, 200)), (-11, (200, 170, 60)), (0, (40, 40, 40))):
        yy = (OY + y) * 6 + (0 if y else 6); d.line([(0, yy), (tt.width, yy)], fill=col)
    for i, v in enumerate(order): d.text((i * CW * 6 + 8, 8), v, fill=(20, 20, 24))
    tt.save(out + '/turntable.png')
    B.gif(out + '/idle.gif', [compass(lambda v: figure(v, i, 8, slump=i in (3, 4, 5, 6))[0]) for i in range(8)], [160] * 8)
    B.gif(out + '/walk.gif', [compass(lambda v: walk(v, i)) for i in range(6)], [150] * 6)
    sl = [compass(lambda v: slam(v, i)) for i in range(9)]
    B.gif(out + '/slam.gif', sl, SLAM_MS); B.gif(out + '/slam-slow.gif', sl, [m * 3 for m in SLAM_MS])
    gseq = [0, 1, 2, 3, 0, 1, 2, 3, 4, 5]
    B.gif(out + '/grasp.gif', [compass(lambda v: figure(v, 0, 8, drips=False)[0])] + [compass(lambda v: grasp(v, i)) for i in gseq],
          [300] + [140] * 8 + [80, 160])
    B.gif(out + '/wail.gif', [up(img(wail(i))) for i in range(8)], [120, 110, 110, 110, 120, 110, 120, 300])
    B.gif(out + '/vanish.gif', [up(img(vanish(i))) for i in range(10)], [110] * 9 + [500])
    B.gif(out + '/death.gif', [up(img(death(i))) for i in range(10)], [120] * 9 + [900])
    data = {'pal': PAL, 'origin': 'x 0 = his middle, y 0 = hem bottom row', 'views': {}}
    for v in order:
        data['views'][v] = {'stand': [rows_of(stand(v))], 'idle': [rows_of(figure(v, i, 8, slump=i in (3, 4, 5, 6))[0]) for i in range(8)],
                            'walk': [rows_of(walk(v, i)) for i in range(6)], 'slam': [rows_of(slam(v, i)) for i in range(9)],
                            'grasp': [rows_of(grasp(v, i)) for i in range(6)]}
    data['front'] = {'wail': [rows_of(wail(i)) for i in range(8)], 'vanish': [rows_of(vanish(i)) for i in range(10)], 'death': [rows_of(death(i)) for i in range(10)]}
    data['ms'] = {'idle': 160, 'walk': 150, 'slam': SLAM_MS, 'grasp': [140] * 4 + [80, 160]}
    json.dump(data, open(out + '/prior8.json', 'w'))
    print('wrote', out)
