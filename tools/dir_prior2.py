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


# Round 2 (owner, Dec 18): the right arm stays on ITS OWN side of the body in every view and frame, and on the far-side views it is drawn
# behind him and never crosses in front. Near views: s, se, e, ne; far: n, nw, w, sw. SIDE = which screen side his right arm is on
# (0 = side-on: e near, in front of him; w far, behind him).
SIDE = {'s': -1, 'se': -1, 'e': 0, 'ne': 1, 'n': 1, 'nw': 1, 'w': 0, 'sw': -1}
NEAR = {'s', 'se', 'e', 'ne'}
L_HANG = 5                                                     # hand to lantern centre when it hangs still


def lim(y): return radius(y) + 2 if -33 <= y <= 0 else 5


def keep_side(view, x, y, pad=0):
    s_ = SIDE[view]
    if s_ and s_ * x < lim(y) + pad: x = s_ * (lim(y) + pad)
    return x


def hand3(view, az, r, y):
    """A hand point turned with him, then kept out on its own side of the body."""
    (x, y), _ = proj(az, r, y, VIEWS[view]); return (keep_side(view, x, y), y)


def shoulder(view):
    s_ = SIDE[view]
    return (s_ * 8, -19) if s_ else (round(math.sin(math.radians(VIEWS[view]))), -19)


def draw_arm(view, sh, hand):
    """A rounded shoulder cap the sleeve leaves from (no notch), a 2 px sleeve (lit on top), a pale hand. Outlined as one piece."""
    s_ = SIDE[view] or 1
    arm = {}
    mid = ((sh[0] + hand[0]) / 2 + s_ * (1 if SIDE[view] else 0), (sh[1] + hand[1]) / 2)
    pts = [sh, (round(mid[0]), round(mid[1])), hand]
    for a, b in zip(pts, pts[1:]):
        for x, y in B.line(a, b): arm[(x, y)] = 'H'; arm.setdefault((x, y + 1), 'a')
    sx, sy = sh
    for q, c in (((sx, sy - 1), 'H'), ((sx - 1, sy), 'H'), ((sx + 1, sy), 'H'), ((sx - 1, sy + 1), 'a'), ((sx, sy + 1), 'a'), ((sx + 1, sy + 1), 'a'),
                 ((sx, sy + 2), 'D')):
        arm[q] = c
    hx, hy = hand
    arm[(hx, hy)] = arm[(hx + 1, hy)] = 's'; arm[(hx, hy + 1)] = arm[(hx + 1, hy + 1)] = 'S'
    return arm


# Round 3 (owner, Dec 18): the arm NEVER stretches: shoulder to fist is at most ARM px (his standing arm), in every pose. The lantern is
# held SHORT by its handle (take A), so it can't whip or bounce; take B swaps it for a heavy rusted anchor held by the shank, with a small
# green lantern hung on his cord at the hip (it gives Grasp its glow).
ARM = 6
TAKE = 'B'                                                       # owner, Dec 19: the anchor (take B) it is; no lantern
PAL.update(R='#9a5a34', r='#5a3424', Z='#c8844c')            # rusted iron for the anchor
for k_ in 'RrZ': B.RGB[k_] = tuple(int(PAL[k_][i:i + 2], 16) for i in (1, 3, 5))


def reach(sh, hand, n=ARM):
    v = (hand[0] - sh[0], hand[1] - sh[1]); d = math.hypot(*v)
    return hand if d <= n + 0.5 else (round(sh[0] + v[0] / d * n), round(sh[1] + v[1] / d * n))


def anchor_px(fist, axis):
    """A rusted anchor held by its shank: ring just above the fist, stock (cross bar) below it, a 10 px shank, curved flukes at the end."""
    u = B.unit(axis) if hasattr(B, 'unit') else unit(axis); pp = (-u[1], u[0])
    at = lambda a, b: (round(fist[0] + u[0] * a + pp[0] * b), round(fist[1] + u[1] * a + pp[1] * b))
    px = {}
    px[at(-2, 0)] = 'r'; px[at(-2, 1)] = 'r'; px[at(-2, -1)] = 'r'            # ring
    for a in range(1, 11): px[at(a, 0)] = 'R'; px.setdefault(at(a, 1), 'r')  # shank, lit side and dark side
    for b in range(-3, 4): px[at(2, b)] = 'Z' if b < 0 else 'R'             # stock
    for b, a in ((-1, 11), (-2, 11), (-3, 10), (-4, 9), (-4, 8), (1, 11), (2, 11), (3, 10), (4, 9), (4, 8)):
        px[at(a, b)] = 'R' if b < 0 else 'r'                                  # the flukes curl back up
    px[at(7, -5)] = px[at(7, 5)] = 'Z'                                        # fluke tips
    return px


def mini_lantern(cx, top, t, bright=False):
    rows = [".L.", "lGl", "l" + ('W' if t % 2 or bright else 'G') + "l", "lgl", ".l."]
    return B.stamp(rows, cx - 1, top)


def arm_and_lantern(view, pose, t, dy=0):
    """pose (screen points): 'hand', 'lan' (lantern centre), 'held' (lantern on top of the fist), 'axis' (anchor direction),
    'lag' (x nudge). Returns (arm, held object, handle pixels, near)."""
    sh = (shoulder(view)[0], shoulder(view)[1] + dy)
    hand = pose.get('hand') or hand3(view, -70, 14, -17)
    hand = reach(sh, (hand[0], hand[1] + dy))
    arm = draw_arm(view, sh, hand)
    fx = {}
    if pose.get('nolan'): return arm, {}, fx, view in NEAR
    if TAKE == 'B':
        if 'axis' in pose: return arm, anchor_px(hand, pose['axis']), fx, view in NEAR
        a_ = anchor_px(hand, (0, 1))                           # hanging: always straight down, so the flukes stay whole;
        lg = pose.get('lag', 0)                                # the walk's lag moves it as one rigid piece
        return arm, ({(x + lg, y): c for (x, y), c in a_.items()} if lg else a_), fx, view in NEAR
    if pose.get('held'):
        lan_c = (hand[0], hand[1] - 7); fx[(hand[0], hand[1] - 1)] = fx[(hand[0], hand[1] - 2)] = fx[(hand[0], hand[1] - 3)] = 'c'
    elif 'lan' in pose:
        lan_c = (pose['lan'][0], pose['lan'][1] + dy); B.chain(fx, hand, lan_c)
    else:                                                       # held short by the handle, right under the fist
        lan_c = (hand[0] + pose.get('lag', 0) + pose.get('tilt', 0), hand[1] + 5)
        fx[(hand[0], hand[1] + 2)] = 'c'
    lan = lantern_px(lan_c[0], lan_c[1] - 3, t)
    return arm, lan, fx, view in NEAR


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


def figure(view, t=0, n=8, pose=None, sway=0, slump=False, slosh=0, rings=(), smear=None, extra=None, eyes=True, drips=True, rx=15, shear=0, lift=0):
    phi = VIEWS[view]; pose = pose or {}
    bd = body(phi, t, eyes)
    bd = shift(bd, lambda y: sway if y <= -8 else (sway // 2 if y <= -3 else slosh))
    bd = B.slump(bd, -18, slump)
    arm, lan, cfx, near = arm_and_lantern(view, pose, t, dy=1 if slump else 0); z = 1 if near else -1
    arm = shift(arm, lambda y: sway); lan = shift(lan, lambda y: sway); cfx = shift(cfx, lambda y: sway)
    # the belly hand (his left)
    (bx, _), bz = proj(25, 12, -10, phi)
    if bz > 0.3:
        for q, c in (((bx, -10), 's'), ((bx - 1, -10), 's'), ((bx, -9), 'S'), ((bx - 1, -9), 'S')): bd[(q[0] + sway // 2, q[1])] = c
    fx = stream(phi, t, wide=pose.get('surge')) if pose.get('stream', True) else {}
    fx = shift(fx, lambda y: sway if y <= -8 else 0)
    if shear or lift:                                          # the WHOLE body leans (each row by its height) and rises: never a slid strip
        T = lambda d: {(x + round(shear * (-y) / 34), y - lift): c for (x, y), c in d.items()}
        bd, arm, lan, cfx, fx = T(bd), T(arm), T(lan), T(cfx), T(fx)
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
    if smear and smear[0] == 'path':                           # a thick fading streak along a list of points, behind the held thing
        pts = smear[1]; keep = set(B.rim(lan)); solid = B.rim(bd)
        for j, (a, b) in enumerate(zip(pts, pts[1:])):
            u = j / max(1, len(pts) - 2)
            for q in B.line(a, b):
                for d in ((0, 0),):                            # one subtle 1 px streak, fading in toward the anchor
                    r_ = (q[0] + d[0], q[1] + d[1])
                    if r_ in keep or (z < 0 and r_ in solid) or u < 0.3: continue
                    out[r_] = 'G' if u > 0.7 else 'g'
        smear = None
    if smear:
        if z >= 0:
            B.smear(out, smear[0], smear[1], smear[2], set(B.rim(lan)))
            if pose.get('thick'): B.smear(out, (smear[0][0], smear[0][1] - 1), (smear[1][0], smear[1][1] - 1), (smear[2][0], smear[2][1] - 1), set(B.rim(lan)))
            out.update(B.rim(lan))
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


# The lantern is a weight on a chain (owner, Dec 18: "the lantern wouldn't stay in that direction"): it trails behind the hand on the
# wind-up, is flung up past it at the top, lags above it as the arm whips down, overtakes it and slams the ground, swings back, settles.
SLAM_H = [(-70, 14, -17), (-100, 12, -24), (-110, 9, -31), (-95, 6, -37), (-50, 11, -26), (-40, 15, -13), (-45, 14, -14), (-60, 14, -16), (-70, 14, -17)]
SLAM_SF = [0, -1, -1, 1, -1, 1, -0.7, 0.35, 0]               # -1 trails the hand's motion, +1 flung ahead of it, 0 hangs straight down
SLAM_L = [5, 6, 6, 6, 6, 8, 6, 5, 5]
SLAM_MS = [130, 150, 150, 150, 60, 70, 140, 150, 160]


def unit(v):
    n = math.hypot(*v); return (v[0] / n, v[1] / n) if n > 0.01 else (0, 1)


def pendulum(view, H, SF, Ls, still_from):
    """Screen hands and lantern centres for a swing; frames from still_from on keep the strike's direction (the hand has stopped)."""
    hands = [hand3(view, *h) for h in H]; lans = []; d_last = (0, 1)
    for i, h in enumerate(hands):
        d = unit((h[0] - hands[i - 1][0], h[1] - hands[i - 1][1])) if i and i < still_from else d_last if i else (0, 1)
        if i and i < still_from: d_last = d
        sf = SF[i]; v = unit((d[0] * sf, (1 - abs(sf)) + d[1] * sf))
        c = (round(h[0] + v[0] * Ls[i]), round(h[1] + v[1] * Ls[i]))
        lans.append((keep_side(view, c[0], c[1], 1), min(c[1], -3)))
    return hands, lans


def arc_ctrl(phi, p0, p1):
    """Bend the streak outward: over the top and down in side views, out past his right side facing toward or away."""
    sn = abs(math.sin(math.radians(phi))); rs = math.sin(math.radians(phi - 90)); rs = -1 if abs(rs) < 0.3 else (1 if rs > 0 else -1)
    side = (p0[0] + 9 * rs, (p0[1] + p1[1]) // 2); over = (p1[0], p0[1] - 2)
    return (round(over[0] * sn + side[0] * (1 - sn)), round(over[1] * sn + side[1] * (1 - sn)))


def slam(view, i):
    phi = VIEWS[view]; sm = None
    hands, lans = pendulum(view, SLAM_H, SLAM_SF, SLAM_L, 6)
    if i in (4, 5):
        p0, p1 = lans[i - 1], lans[i]
        sm = (p0, arc_ctrl(phi, p0, p1), p1)
    def splash(px, v, t):
        if i in (5, 6):
            fx_ = lans[5][0]; fy = 0 if view in NEAR else -1
            pts = ((-4, 0), (-3, -1), (-5, -2), (4, 0), (5, -1), (6, -2), (-2, -3), (2, -3)) if i == 5 else ((-6, -1), (-7, -3), (6, -1), (7, -3), (-8, 1), (8, 1))
            for dx, dy in pts: put(px, (fx_ + dx, fy + dy), 'X' if i == 5 else 'Q', phi)
    return figure(view, i, 9, pose={'hand': hands[i], 'lan': lans[i]}, smear=sm, extra=splash, drips=False)[0]


def grasp_hold(view, i):
    """His arm straight up (owner, Dec 18), the lantern held high over his hood on top of the fist; a 1 px bob keeps it alive."""
    s_ = SIDE[view]; x = s_ * 9 if s_ else (9 if VIEWS[view] == 90 else -9)
    y = -35 - (0, 1, 1, 0)[i % 4]
    return {'hand': (x, y), 'lan': (x, y - 6), 'held': True}


def grasp(view, i):
    """0-3 = the hold (loops, pulsing), 4-5 = the release thrust down."""
    phi = VIEWS[view]
    if i < 4:
        pose = grasp_hold(view, i)
        def glow(px, v, t):
            cx, cy = pose['lan']
            r = (4, 5, 6, 5)[i]
            for k in range(24):
                a = k * math.pi / 12 + i * 0.25
                q = (cx + round(r * math.cos(a)), cy + round(r * math.sin(a)))
                if px.get(q) not in ('l', 'L', 'G', 'W', 'g', 's', 'S', 'H', 'a', 'c'): px[q] = 'G' if (k + i) % 6 == 0 else 'g'
            for j, sd in enumerate((-8, 0, 8)):                # ghost hands starting to rise from the pool ahead of him
                hx, gy = ahead(phi, 14, sd); h = 1 + (i + j) % 3
                for yy in range(h): put(px, (hx, gy - yy), 'g', phi)
                put(px, (hx - 1, gy - h), 'G', phi); put(px, (hx + 1, gy - h), 'G', phi)
        return figure(view, i, 4, pose=pose, extra=glow, drips=False)[0]
    top = grasp_hold(view, 0)
    H = [None, (-45, 12, -22), (-40, 15, -13)]
    h1, h2 = hand3(view, *H[1]), hand3(view, *H[2])
    hand = h1 if i == 4 else h2
    d = unit((hand[0] - (top['hand'] if i == 4 else h1)[0], hand[1] - (top['hand'] if i == 4 else h1)[1]))
    sf, L = (-1, 6) if i == 4 else (1, 8)
    v = unit((d[0] * sf, (1 - abs(sf)) + d[1] * sf)); lan = (keep_side(view, round(hand[0] + v[0] * L), round(hand[1] + v[1] * L), 1), min(-3, round(hand[1] + v[1] * L)))
    def burst(px, v_, t):
        sx, fy = (lan[0], 0 if view in NEAR else -1)
        rr = 4 if i == 4 else 8
        for k in range(20):
            a = k * math.pi / 10; put(px, (sx + round(rr * math.cos(a)), fy + round(rr * 0.35 * math.sin(a))), 'G' if k % 2 else 'g', phi)
    sm = (top['lan'], arc_ctrl(phi, top['lan'], lan), lan) if i == 4 else None
    return figure(view, i, 4, pose={'hand': hand, 'lan': lan}, extra=burst, smear=sm, drips=False)[0]


# ---------- round 3: the side swing (owner, Dec 18: "winds it up from the side and smacks, like the paladin swings the mace from the
# side ... it hits him and kind of falls back a little") ----------
# Motion idea from the player Paladin/Warrior cut (tools/player_dirs_group1.py): weapon cocked back at his side, a flat swing round
# in front, a short stop on the hit, the arm sagging back. The fist moves on a flat circle of ARM px round his right shoulder:
# beta = 0 straight ahead, 90 out to his right, 155 drawn back behind him.
SIDE_B = [None, 100, 135, 160, 100, 10, -40, -15, 30, None]
SIDE_Y = [None, -19, -22, -24, -21, -16, -14, -15, -16, None]   # a tilted circle: high and back, low and ahead
SIDE_MS = [110, 110, 120, 130, 50, 60, 120, 110, 110, 120]   # wind-up 0.36 s, strike 0.11, hit 0.12, recover 0.34


def side_hand(view, beta, y):
    xb = -8 - ARM * math.sin(math.radians(beta)); f = ARM * math.cos(math.radians(beta))
    az = math.degrees(math.atan2(xb, f)); r = math.hypot(xb, f)
    (x, _), _ = proj(az, r, y, VIEWS[view]); return (x, y)


def side_pose(view, i):
    if SIDE_B[i] is None: return {}
    h = side_hand(view, SIDE_B[i], SIDE_Y[i]); sh = shoulder(view)
    d = (h[0] - sh[0], h[1] - sh[1])
    if TAKE == 'B':                                            # cocked up behind him on the wind-up, out and down through the strike
        ax = (d[0] * 0.5, -2) if i in (1, 2, 3) else (d[0], d[1] + (2 if i in (4, 5, 6) else 4))
        return {'hand': h, 'axis': ax}
    u = unit((d[0], d[1] + 1)) if i in range(2, 8) else (0, 1)  # held short by the handle: it rides out along the arm like a mace head
    return {'hand': h, 'lan': (round(h[0] + u[0] * 4), round(h[1] + u[1] * 4 + 2))}


def tip_at(view, beta, y):
    h = side_hand(view, beta, y); sh = shoulder(view); h = reach(sh, h)
    d = unit((h[0] - sh[0], h[1] - sh[1] + 2))
    if TAKE == 'B': return (round(h[0] + d[0] * 10), round(h[1] + d[1] * 10))
    return (round(h[0] + d[0] * 7), round(h[1] + d[1] * 7 + 2))       # just past the lantern, so the streak trails off its far side


def tip_of(view, i):
    """Where the business end is (lantern middle or anchor flukes), for the streak."""
    _, held, _, _ = arm_and_lantern(view, side_pose(view, i) or {}, i)
    return B.lcenter(held)


def side_swing(view, i, take='B'):
    global TAKE; TAKE = take
    phi = VIEWS[view]; sm = None
    if i in (4, 5, 6):                                         # the streak follows the real path of the lantern / flukes
        sm = ('path', [tip_at(view, SIDE_B[i - 1] + (SIDE_B[i] - SIDE_B[i - 1]) * u / 8, SIDE_Y[i - 1] + (SIDE_Y[i] - SIDE_Y[i - 1]) * u / 8)
                       for u in range(9)] if i < 6 else [tip_at(view, SIDE_B[4] + (SIDE_B[6] - SIDE_B[4]) * u / 12, SIDE_Y[4] + (SIDE_Y[6] - SIDE_Y[4]) * u / 12) for u in range(4, 13)])
    def hit(px, v, t):
        hx, hy = tip_of(view, 6); hx += round(math.sin(math.radians(phi)) * 3) + lean
        if i == 6:                                              # the smack: a burst of water where it lands, ahead of him
            for k in range(12):
                a = k * math.pi / 6; r_ = 4 + k % 2
                put(px, (hx + round(r_ * math.cos(a)), hy + round(r_ * 0.8 * math.sin(a))), 'X' if k % 2 else 'Q', phi)
        if i == 7:
            for k in range(8):
                a = k * math.pi / 4 + 0.4; put(px, (hx + round(7 * math.cos(a)), hy + round(5 * math.sin(a))), 'Q', phi)
    f_ = math.sin(math.radians(phi)); fwd = (1 if f_ > 0 else -1) if abs(f_) > 0.5 else -SIDE[view]
    lean = {2: -1, 3: -1, 5: 1, 6: 1}.get(i, 0) * fwd               # he twists back into the wind-up and leans into the hit
    out = figure(view, i, 10, pose=side_pose(view, i), smear=sm, extra=None, drips=False, sway=lean)[0]   # no splash on the hit (owner, Dec 19: clean)
    TAKE = 'B'; return out


def grasp2(view, i, take='B'):
    """Grasp with his real arm: straight up from the shoulder, ARM px long; the lantern rides on top of the fist (take A) or the anchor
    is raised overhead and the hip lantern blazes (take B). 0-3 hold (looping, the light pulsing, 1 px bob), 4-5 the release."""
    global TAKE; TAKE = take
    phi = VIEWS[view]; sh = shoulder(view); bob = (0, 1, 1, 0)[i % 4]
    if i < 4:
        f_ = math.sin(math.radians(phi)); fw = (1 if f_ > 0 else -1) if not SIDE[view] else 0
        hand = (sh[0] + 3 * fw, sh[1] - (ARM - 1 if fw else ARM) + bob)       # side-on he lifts it up and a little ahead
        pose = {'hand': hand, 'held': True} if take == 'A' else {'hand': hand, 'axis': (0, -1), 'glow': True}
        def glow(px, v, t):
            if take == 'A': cx, cy = hand[0], hand[1] - 7
            else:                                               # the anchor glows: a ghost-green rim on it, a soft pulsing glow round the flukes
                # owner, Dec 19: no orb, no heavy outline: the anchor keeps its own colours, its lit (left/top) edge turns ghost green
                # and a faint 1 px halo breathes around it
                iron = {q for q, c in px.items() if c in 'RrZ'}
                rim_on = i in (1, 2)
                for (x, y) in iron:                              # only the lit (left) edge, and only on the lit-colour pixels
                    if (x - 1, y) not in iron and px[(x, y)] in 'RZ' and (x + y) % 2 == (0 if rim_on else 1): px[(x, y)] = 'G' if rim_on else 'g'
                halo = set()
                for (x, y) in iron:
                    for q in ((x + 2, y), (x - 2, y), (x, y + 2), (x, y - 2)):
                        if q not in iron and px.get(q, 'p') not in 'kRrZsSHaDGg' : halo.add(q)
                for q in halo:                                    # a faint dotted halo that thickens a little on the pulse
                    if (q[0] + q[1] + i) % (2 if rim_on else 3) == 0: px[q] = 'g'
                cx = None
            if cx is not None:
                r = (4, 5, 6, 5)[i]
                for k in range(28):
                    a = k * math.pi / 14 + i * 0.25
                    q = (cx + round(r * math.cos(a)), cy + round(r * 0.9 * math.sin(a)))
                    if px.get(q) not in ('l', 'L', 'G', 'W', 'g', 's', 'S', 'H', 'a', 'c', 'R', 'r', 'Z'): px[q] = 'G' if (k + i) % 7 == 0 else 'g'
            for j, sd in enumerate((-8, 0, 8)):
                hx, gy = ahead(phi, 14, sd); h = 1 + (i + j) % 3
                for yy in range(h): put(px, (hx, gy - yy), 'g', phi)
                put(px, (hx - 1, gy - h), 'G', phi); put(px, (hx + 1, gy - h), 'G', phi)
        out = figure(view, i, 4, pose=pose, extra=glow, drips=False)[0]
    else:
        hand = side_hand(view, 0, -18) if i == 4 else side_hand(view, 0, -14)
        pose = {'hand': hand} if take == 'A' else {'hand': hand, 'axis': (0, 1)}
        def burst(px, v, t):
            sx, fy = ahead(phi, 12); rr = 4 if i == 4 else 8
            for k in range(20):
                a = k * math.pi / 10; put(px, (sx + round(rr * math.cos(a)), fy + round(rr * 0.35 * math.sin(a))), 'G' if k % 2 else 'g', phi)
        out = figure(view, i, 4, pose=pose, extra=burst, drips=False)[0]
    TAKE = 'B'; return out


# ---------- the wail, round 2 (owner, Dec 19: "flail his anchor a little bit up in the air from left to right, so it's not straight up";
# rule: never animate by sliding a few lines of pixels, move the whole body) ----------
# He rises off the water, his whole body leans back and sways after the anchor, which he waves overhead at his normal arm length in two
# sweeps, his left to his right and back; his lights flare and the water surges out of the hood. It flows straight into the vanish.
# Round 3 (owner, Dec 18 21:51: the sweeps looked like he bonked himself on the head; "just raise it up straight"): the anchor goes
# up from his side (never across his face) and stays high, just clear of the hood, a small shake at the top only; the lean back, rise, flare and surge stay.
WAIL_A = [None, -70, -40, -18, -14, -12, -16, -14, -14, -20]                # arm angle from straight up, + toward his left (kept off his face)
WAIL_MS = [110, 110, 110, 100, 100, 110, 100, 100, 110, 160]


def wail8(view, i):
    phi = VIEWS[view]; c, sn = math.cos(math.radians(phi)), math.sin(math.radians(phi))
    sweep = (1 if c > 0 else -1) if abs(c) > 0.3 else (1 if sn > 0 else -1)   # screen direction of his left (side-on: forward)
    back = -(1 if sn > 0 else -1) if abs(sn) > 0.3 else 0                    # leaning back, away from where he faces
    if WAIL_A[i] is None: return figure(view, 0, 8, drips=False)[0]
    a = math.radians(WAIL_A[i]); sh = shoulder(view)
    hand = (round(sh[0] + sweep * ARM * math.sin(a)), round(sh[1] - ARM * math.cos(a)))
    axis = (hand[0] - sh[0], hand[1] - sh[1] - 1)
    pose = {'hand': hand, 'axis': axis, 'surge': 5 if i in (3, 4, 5, 6) else None}
    shear = back * (2 if 2 <= i <= 8 else 1)                   # leans back (no sway: the anchor goes straight up)
    lift = 2 if 3 <= i <= 7 else 1
    def flare(px, v, t):
        if 3 <= i <= 6:                                           # the lights flare white-green
            for q, ch in list(px.items()):
                if ch == 'e':
                    px[q] = 'E'
                    for d in ((1, 0), (-1, 0)):
                        r_ = (q[0] + d[0], q[1] + d[1])
                        if px.get(r_) in ('h', 'j'): px[r_] = 'e'
    return figure(view, i, 10, pose=pose, drips=False, shear=shear, lift=lift, extra=flare,
                  rx=15 + (2 if 4 <= i <= 7 else 0), rings=[(-8, 1, (i - 3) % 4), (8, 1, (i - 2) % 4)] if i >= 3 else ())[0]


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


def to_water(c):
    """The colour of water nearest in brightness to a pixel of him."""
    r, g, b = B.RGB[c]; v = 0.3 * r + 0.55 * g + 0.15 * b
    return 'P' if v < 45 else 'p' if v < 85 else 'q' if v < 140 else 'Q' if v < 200 else 'X'


VANISH_MS = [110, 110, 110, 110, 120, 120, 120, 130, 140, 140, 150, 400]
def vanish(i):
    """He turns into water (owner, Dec 18): his colours shift to the pool's, he melts down into it, then the water goes away. Nothing else."""
    frac = (0, 0.35, 0.7, 1, 1, 1, 1, 1, 1, 1, 1, 1)[i]
    sink = (0, 0, 1, 2, 5, 9, 14, 20, 27, 36, 36, 36)[i]
    rx = (15, 15, 15, 15, 16, 17, 18, 18, 15, 10, 5, 0)[i]
    px, lan, z = figure('s', i, 8, eyes=i < 3, drips=False, rx=15)
    out = B.pool(i, 8, rx, 2, [], deep=2 if rx > 6 else 1, off=0) if rx else {}
    for (x, y), c in px.items():
        if c in 'pPqQX' and y >= -2: continue
        ny = y + sink
        if ny > 0 - (1 if sink else 0) or i >= 9: continue
        if frac and (frac >= 1 or _hash(x, y, 1) % 100 < frac * 100): c = to_water(c)
        out[(x, ny)] = c
    return out


HEAP = ['...kkkkk...................',
        '..kCBBBbk..................',
        '.kCyhhhyBk....kkkkk........',
        '.kCyhhhyBbkkkkBBBBBkk......',
        '..kCyyyBBBBBBBBBBBBBbkk....',
        '..kCCBBBBBByHaaaaadoBBBbbk.',
        '.kCCBBBnBByHaaaaaaadoBBnbbk',
        'kCCBBBBBByHaaaaaaaaadoBBBbb']   # the hood has fallen on its side, its empty mouth toward you
DEATH_MS = [120, 120, 120, 120, 120, 120, 130, 160, 200, 900]


def heap(i):
    """The empty robe lying in a small puddle, its hollow hood on top, the gold edge of the robe showing (Malrec's idea, our own shape)."""
    out = B.pool(i, 8, 13, 2, [(-3, 1, i % 4)] if i < 9 else [], deep=2, off=0)
    w = len(HEAP[0])
    for j, r in enumerate(HEAP):
        for x, c in enumerate(r):
            if c != '.': out[(x - w // 2, j - len(HEAP) + 1)] = c
    if i in (7, 8):                                           # the last water runs out of the hood's mouth
        for q in ((-9, -3), (-9, -2), (-10, -1), (-10, 0)): out[q] = 'q' if (q[1] + i) % 2 else 'Q'
    return out


def death(i):
    """He collapses (rows leave the middle of the robe, never squashed), the water drains out of the hood, the lights go out, and a
    sodden empty robe is left in a small puddle; the lantern falls and rolls away, dimming."""
    if i >= 7: out = heap(i)
    else:
        k = (0, 0, 2, 5, 9, 13, 17)[i]
        pose = {'stream': i < 6}
        if i == 1: pose['lan'] = hand3('s', -70, 14, -17); pose['lan'] = (pose['lan'][0], pose['lan'][1] + 7)
        if i >= 2: pose['hand'] = (-11, -13); pose['nolan'] = True                     # dropped: drawn on its own below
        px, lan, z = figure('s', i, 8, pose=pose, eyes=i < 1 or (i == 1 and False), drips=False, rx=15 if i < 4 else 14)
        out = {}
        for (x, y), c in px.items():
            if c in 'pPqQX' and y >= -2: out[(x, y)] = c; continue
            if i >= 3 and c in 'hj': c = 'b' if i >= 4 or y < -26 else c            # the hood drains
            if -2 - k < y <= -2: continue                                          # the middle rows leave
            out[(x, y + k if y <= -2 - k else y)] = c
        if i == 1: out[(2, -26)] = 'j'                                             # one light goes out first
    if i >= 2:                                                 # the anchor falls from his hand and topples over beside the robe
        A = {2: ((-15, -13), (0, 1)), 3: ((-17, -11), (-0.6, 1)), 4: ((-21, -8), (0.3, 1))}.get(i, ((-23, -4), (1, 0.12)))
        for q, c in B.rim(anchor_px(*A)).items():
            if c != 'k' or q not in out or out[q] in 'pPqQX': out[q] = c
    return out


# ---------- output ----------
CW, CH, OX, OY = 50, 54, 25, 46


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
    if not px: return {'x0': 0, 'y0': 0, 'rows': []}
    xs = [q[0] for q in px]; ys = [q[1] for q in px]; x0, y0 = min(xs), min(ys)
    g = [['.'] * (max(xs) - x0 + 1) for _ in range(max(ys) - y0 + 1)]
    for (x, y), c in px.items(): g[y - y0][x - x0] = c
    return {'x0': x0, 'y0': y0, 'rows': [''.join(r) for r in g]}


if __name__ == '__main__' and '--wail' in sys.argv:
    out = [a for a in sys.argv[1:] if not a.startswith('--')]; out = out[0] if out else '/tmp/prior8g'; os.makedirs(out, exist_ok=True)
    wl = [compass(lambda v: wail8(v, i)) for i in range(10)]
    B.gif(out + '/wail.gif', wl, WAIL_MS); B.gif(out + '/wail-slow.gif', wl, [m * 3 for m in WAIL_MS])
    B.gif(out + '/wail_vanish.gif', [up(img(wail8('s', i))) for i in range(10)] + [up(img(vanish(i))) for i in range(1, 12)],
          WAIL_MS[:-1] + [110] + VANISH_MS[1:])
    print('wrote', out); sys.exit()
if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '/tmp/prior8e'; os.makedirs(out, exist_ok=True)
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
    sl = [compass(lambda v: side_swing(v, i)) for i in range(10)]
    B.gif(out + '/slam.gif', sl, SIDE_MS); B.gif(out + '/slam-slow.gif', sl, [m * 3 for m in SIDE_MS])
    gseq = [0, 1, 2, 3, 0, 1, 2, 3, 4, 5]
    B.gif(out + '/grasp.gif', [compass(lambda v: side_swing(v, 0))] + [compass(lambda v: grasp2(v, i)) for i in gseq], [300] + [140] * 8 + [80, 160])
    B.gif(out + '/wail.gif', [up(img(wail(i))) for i in range(8)], [120, 110, 110, 110, 120, 110, 120, 300])
    B.gif(out + '/vanish.gif', [up(img(vanish(i))) for i in range(12)], VANISH_MS)
    B.gif(out + '/death.gif', [up(img(death(i))) for i in range(10)], DEATH_MS)
    data = {'pal': PAL, 'origin': 'x 0 = his middle, y 0 = hem bottom row', 'views': {}}
    for v in order:
        data['views'][v] = {'stand': [rows_of(stand(v))], 'idle': [rows_of(figure(v, i, 8, slump=i in (3, 4, 5, 6))[0]) for i in range(8)],
                            'walk': [rows_of(walk(v, i)) for i in range(6)], 'slam': [rows_of(side_swing(v, i)) for i in range(10)], 'grasp': [rows_of(grasp2(v, i)) for i in range(6)]}
    data['front'] = {'wail': [rows_of(wail(i)) for i in range(8)], 'vanish': [rows_of(vanish(i)) for i in range(12)], 'death': [rows_of(death(i)) for i in range(10)]}
    data['ms'] = {'idle': 160, 'walk': 150, 'slam': SIDE_MS, 'grasp': [140] * 4 + [80, 160]}
    json.dump(data, open(out + '/prior8.json', 'w'))
    print('wrote', out)
