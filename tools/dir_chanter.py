"""Card M8 (Art 1, Dec 19): the fen chanter in 8 directions: standing (with his swinging censer), his slow rolling waddle, the censer strike
and his Chant. Live in the game since CULT8 (Dec 20, tools/wolf_export.py). Same shape as tools/dir_ashcaller.py; colours, censer, smoke and breathing come straight from his
approved front (LOOK.chanter / PALS.chanter in tools/cult_looks.py, the strike and Chant in tools/cult_export.py), never retyped.

Drawn on points like cult_export.py: x = 0 the middle of his body, y = 0 the row his feet stand on. Rows below are counted from his hood's top.

MODEL SHEET, off the approved front (LOOK.chanter, 19 x 22), used in every view:
  hood rows 0-5: 7 px crown on row 0, 9 px wide (11 with outline) rows 2-5, face opening trimmed, eyes row 4; shoulder cape rows 6-10,
  17 px wide rows 7-10 (the widest part of him in every view: he is round), trim along its bottom edge row 10 (and down the front from the
  front, gone from behind); robe rows 11-19, belt row 14, hem 15 px on row 19; boots rows 20-21.
  Front 17 px cape / 15 px hem, the diagonals the same, the side 16 / 15 (a round man is round from every side), behind 17 / 15.
  Censer: the approved CENS stamp (7 x 7, domed lid, glowing windows), always the same size, on a 5 px chain hanging from the hand.
  Censer hand 6.3 px from the shoulder (row 10), held up at row 8 or 9, out clear of the cape in every view:
    s (-7,10)->(-13,8)  se (-6,10)->(-12,9)  sw (-7,10)->(-13,8)  e (5,10)->(11,8)  w (-5,10)->(-11,8)  ne/n (7,10)->(13,8)  nw (7,10)->(12,9)
HANDS: right-handed. The censer is on the viewer's left from the front (s, se, sw), on the viewer's right from behind (n, ne, nw), and held
  out AHEAD of him going e (near arm, over him) and w (far arm, behind him).
LIGHT from the left in every view: w, sw, nw are the e, se, ne outlines relit (relit()), never a plain mirror, with their own hand.
TOWARD or AWAY: two eyes = toward you, one at the hood's edge = side, none and a fold down the hood (plus a sliver of the face trim at the
  edge on the back diagonals) = away.

HIS WAY OF MOVING: a slow rolling waddle. Two steps per 12 frames: his whole top (hood and cape) rolls a pixel over the planted foot, the other
  boot lifts out of sight under the hem, he dips as each foot lands; from the side he rocks forward onto each step instead. The censer never
  stops: one full pendulum swing per 12 frames, standing or walking, a quarter swing behind his roll (the roll drives it, like a weight on a
  chain), and walking its smoke streams out behind him instead of rising straight.
ATTACK (owner, Dec 20: "it kind of teleports to the top of his head"): 11 lift in-betweens first (0.025 s each, then the held wind 0.115 s:
  the same 0.39 s as EATK_T's wind), arm rising, body leaning into it, the censer swinging round his hand on a straight chain (never more than
  ~3 px a frame), round his outer side (side-on: up in front of him, never across his face). From behind (n, ne, nw): raised over his shoulder,
  then up over his hood and DOWN in front of him, landing past his hood with its lower half hidden behind it. Then:
  the censer drawn back over his shoulder on a short chain, swung round in an arc into wherever he faces (the chain let out, at most
  10 px), sparks and ash on the hit, then it swings back to hang in front of him.
CHANT (no cast bar, played once, 4 x 0.22 s like the live front): the censer goes up and round over his head on a raised arm, the smoke turns
  violet and his eyes with it. The approved front's four censer spots, turned to his hand's side in each view.

REFERENCES, technique only (searched "pixel censer swinging priest sprite 8 directions", "video game censer thurible priest enemy animation"):
  1. a weight on a chain is a pendulum: slowest at the ends, fastest through the bottom (a sine), the chain stays straight, the weight lags
     the hand that moves it, so the swing runs a quarter behind the body's roll;
  2. 8-direction robed figures keep the hood and cape mass identical between views and only slide the face opening and fold line across;
  3. smoke from a carried thing trails AWAY from the way it travels and thins as it rises (big puffs low, single pixels high).
Everything is pixel frames (no live code effect).
  python3 tools/dir_chanter.py <out folder>   -> turntable.png, walk.png, attack.png, cast.png and the owner's GIFs"""
import math, os, sys
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import cult_looks as L
import cult_export as X          # also adds the Chant's violet (V, v) to PALS.chanter
import dir_cult as Z
from dir_cult import gif
from cult_export import over, sparks, BURST
from cult_looks import rim, stamp, CENS

PAL = L.PALS['chanter']; S = L.LOOK['chanter']; W = 19; H = len(S); T = 1 - H
SE = ["......kkkkkkk......", ".....kCCBBBBbk.....", "....kCBBtttttbk....", "....kBBtffffftk....", "....kBBtfefeftk....", "....kBbbtffftbk....",
      "..kkCBBBbtttbBbkk..", ".kCCBBBBBBtBBBBbbk.", ".kCBBBBBBBtBBBBBbk.", ".kCBBBBBBtttBBBBbk.", ".kbttttttbtbttttbk.", "..kkHaaakktkkadkk..",
      "..kHaaadkaaakdadk..", "..kHaaadkaaakdadk..", "..kksssdkrrrkdskk..", "...kkkHaaaaaadkk...", "...kHaaadaaadadk...", "...kHaaadaaadadk...",
      "..kHaaadaaaaadadk..", "..kDdddDddddDddDk..", "...kkkuukkkuukkk...", "......kk...kk......"]
E = ["......kkkkkk.......", ".....kCCBBBBk......", "....kCBBBBBttk.....", "....kBBBBBtfffk....", "....kBBBBBtffek....", "....kBbBBBbtffk....",
     "..kkCBBBBBBbttkk...", ".kCCBBBBBBBBBtBbk..", ".kCBBBBBBBBBBtBbk..", ".kCBBBBBBBBBttBbk..", ".kbttttttttttbtbk..", "..kkkHaaaaaaaadkk..",
     "...kHaaaaaaaaadk...", "...kHaaaaaaaaadk...", "...kHaaaaaarrrrk...", "...kHaaaadaaaadk...", "...kHaaadaaaadak...", "..kHaaadaaaadadk...",
     "..kHaaadaaaadaadk..", "..kDdddDddddDddDk..", "...kkkkuukkuukkk...", ".......kk..kk......"]
NE = ["......kkkkkkk......", ".....kCCBBBBbk.....", "....kCBBBBBBBbk....", "....kBBBBBbBBbk....", "....kBBBBBbBBtk....", "....kBBBBBbBbtk....",
      "..kkCBBBBBbBBBbkk..", ".kCCBBBBBBbBBBBbbk.", ".kCBBBBBBBbBBBBBbk.", ".kCBBBBBBBbBBBBBbk.", ".kbtttttttttttttbk.", "..kkHaaaaaaaaadkk..",
      "..kHaaadaaaaadadk..", "..kHaaadaaaaadadk..", "..kkHaaadrrrdadkk..", "...kHaaadaaadadk...", "...kHaaadaaadadk...", "...kHaaadaaadadk...",
      "..kHaaaadaaadaadk..", "..kDdddDddddDddDk..", "...kkkuukkkuukkk...", "......kk...kk......"]
N = ["......kkkkkkk......", ".....kCCBBBBbk.....", "....kCBBBBBBBbk....", "....kBBBBbBBBbk....", "....kBBBBbBBBbk....", "....kBBBBbBBbbk....",
     "..kkCBBBBbBBBBbkk..", ".kCCBBBBBbBBBBBbbk.", ".kCBBBBBBbBBBBBBbk.", ".kCBBBBBBbBBBBBBbk.", ".kbtttttttttttttbk.", "..kkHaaaaaaaaadkk..",
     "..kHaadaaaaadaadk..", "..kHaadaaaaadaadk..", "..kkHaadrrrdaadkk..", "...kHaadaaadaadk...", "...kHaadaaadaadk...", "...kHaadaaadaadk...",
     "..kHaaadaaadaaadk..", "..kDdddDdddDdddDk..", "...kkkuukkkuukkk...", "......kk...kk......"]


def relit(rows):
    """The other side of him, with the light still coming from the left (copied from dir_ashcaller.py)."""
    out = []
    for r in rows:
        r = r[::-1]
        for a, b in (('kd', 'kH'), ('Hk', 'dk'), ('kb', 'kC'), ('Ck', 'bk')): r = r.replace(a, b)
        out.append(r)
    return out


BODY = {'s': S, 'se': SE, 'e': E, 'ne': NE, 'n': N, 'nw': relit(NE), 'w': relit(E), 'sw': relit(SE)}
for v, r in BODY.items(): assert len(r) == H and all(len(q) == W for q in r), (v, [(i, len(q)) for i, q in enumerate(r) if len(q) != W])
ORDER = ['s', 'se', 'e', 'ne', 'n', 'nw', 'w', 'sw']
V = {'s': (0, 1), 'se': (1, 1), 'e': (1, 0), 'ne': (1, -1), 'n': (0, -1), 'nw': (-1, -1), 'w': (-1, 0), 'sw': (-1, 1)}
FAR = {'n', 'nw', 'w'}                                       # his right arm is on the far side: drawn behind him
REST = {'s': [(-7, 10), (-13, 8)], 'se': [(-6, 10), (-12, 9)], 'sw': [(-7, 10), (-13, 8)], 'e': [(5, 10), (11, 8)], 'w': [(-5, 10), (-11, 8)],
        'ne': [(7, 10), (13, 8)], 'n': [(7, 10), (13, 8)], 'nw': [(7, 10), (12, 9)]}
for v, (a, b) in REST.items(): assert math.dist(a, b) <= 6.33, (v, 'arm longer than the front one')
SIDE = {v: (1 if REST[v][1][0] > 0 else -1) for v in ORDER}  # which side of him the censer hangs, on screen
CUT = H - 6                                                  # breathing: everything above this row sinks a pixel


def body(v, dn=0, roll=0, lean=0, feet=None, eye=None, hem=0):
    """His robe, no censer arm. dn: a pixel down (a breath or a foot landing). roll: hood and cape go this far across (the waddle);
    lean: the same for a strike. feet: which boots show (None = both; 'a' = only the -x one, 'b' = only the +x one). hem: the skirt's
    bottom rows flick this far (side views, as a foot lands)."""
    px = L.grid(L.breathe(BODY[v], CUT) if dn else BODY[v], W); out = {}
    for (x, y), c in px.items():
        if eye and c == 'e': c = eye
        if y == 0 and feet is not None:
            if (feet == 'a') != (x < 0 if v not in 'ew' else x * V[v][0] < 1): continue
        s = roll + lean if y <= T + 10 + dn else (max(-1, min(1, roll + lean)) if y <= -8 else 0)
        if -3 <= y <= -1: s += hem
        out[(x + s, y)] = c
    return out


def at_top(v, p, dn=0, roll=0): return (p[0] + roll, T + p[1] + dn)


def censer(hand, sw, rise=0):
    """The approved front's chain (three strands) and censer stamp, hanging 5 px under the hand, swung sw pixels across."""
    hx, hy = hand; cx, cy = hx + sw, hy + 5 - rise; px = {}
    for e in (-2, 0, 2): px.update({q: 'c' for q in Z.line((hx, hy + 1), (cx + e, cy + abs(e) // 2))})
    px.update(rim(stamp(CENS, cx - 3, cy)))
    return px, (cx, cy)


def smoke(c, i, side, go=(0, 0)):
    """The approved front's four fat puffs, rising and drifting off away from him; walking (go) they stream out behind."""
    cx, cy = c; px = {}
    for j in range(4):
        t = (j / 4 + i / 12) % 1
        if go == (0, 0): x, y = cx + side * (2 + round(t * 4 + math.sin(t * 6))), cy + 1 - round(t * 13)
        else:
            x = cx - go[0] * (2 + round(t * 9)) + side * round(math.sin(t * 6)); y = cy + 1 - round(t * (11 + 5 * go[1]))
        for q in ((0, 0), (1, 0), (0, 1), (1, 1)) if t < 0.6 else ((0, 0), (1, 0)): px.setdefault((x + q[0], y + q[1]), 'Z' if t < 0.45 else 'z')
    return px


def compose(v, B, arm, held, puffs, fx=()):
    """Toward you the arm and censer are over him; from the far side behind him. Smoke goes under everything."""
    out = dict(puffs)
    if v in FAR:
        for l in (*fx, arm, held): out.update(l)
        out.update(B); return out
    out.update(B)
    for l in (*fx, arm, held): out.update(l)
    return out


SWING = lambda ph: round(2.4 * math.sin(ph))
def figure(v, i, dn=0, walking=False):
    """Standing (the approved 12-frame idle) or walking (the waddle), the censer swinging on its 12-frame period either way."""
    ph = i / 12 * 2 * math.pi
    if walking:
        side_on = v in 'ew'; r = 0 if side_on else round(1.2 * math.sin(ph)); dn = int(i in (0, 1, 6, 7))
        lean = (V[v][0] if i in (2, 3, 4, 8, 9, 10) else 0) if side_on else 0
        feet = ('b' if i in (2, 3, 4) else 'a' if i in (8, 9, 10) else None) if side_on else ('b' if r > 0 else 'a' if r < 0 else None)
        hem = -V[v][0] if side_on and dn else 0
        B = body(v, dn, r + lean, 0, feet, hem=hem); sw = SWING(ph - math.pi / 2); go = V[v]
    else:
        r = lean = 0; B = body(v, dn); sw = SWING(ph); go = (0, 0)
    sh, hd = (at_top(v, p, dn, r + lean) for p in REST[v])
    held, c = censer(hd, sw)
    return compose(v, B, L.arm(sh, hd), held, smoke(c, i, SIDE[v], go))


IDLE_MS = [160] * 12
WALK_MS = [150] * 12                                          # two slow steps and one full swing: 1.8 s
def idle(v): return [figure(v, i, int(3 <= i <= 8)) for i in range(12)]
def walk(v): return [figure(v, i, walking=True) for i in range(12)]


# ---- the strike: the censer whirled into you ----
def limb(P):
    """A straight 2 px sleeve, shoulder to hand (the approved front arm), outlined."""
    return L.arm(*P)


def toward(a, b, d):
    l = math.dist(a, b) or 1; return (round(a[0] + (b[0] - a[0]) / l * d), round(a[1] + (b[1] - a[1]) / l * d))


def swung(hand, at):
    """Chain from hand straight to the censer whose middle is at `at` (the front strike's swing_censer)."""
    return X.swing_censer(hand, at)


def bow(a, b, sh):
    """The bend of the streak: the censer turns about his shoulder, so its path bows out away from it (dir_ashcaller.swing)."""
    m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); u = (m[0] - sh[0], m[1] - sh[1]); l = math.hypot(*u)
    if l < 1.5: u = (-(b[1] - a[1]), b[0] - a[0]); l = math.hypot(*u)
    R = (math.dist(a, sh) + math.dist(b, sh)) / 2
    return round(sh[0] + u[0] / l * R * 1.25), round(sh[1] + u[1] / l * R * 1.25)


def streak(a, m, b, w, hot, cool):
    """The censer's path from a to b, pulled toward m: a crescent, thin where it starts (dir_ashcaller.streak)."""
    px = {}
    for j in range(201):
        t = j / 200; u = 1 - t; x, y = (u * u * a[q] + 2 * u * t * m[q] + t * t * b[q] for q in (0, 1))
        d = [2 * u * (m[q] - a[q]) + 2 * t * (b[q] - m[q]) for q in (0, 1)]; l = math.hypot(*d) or 1; n = (d[1] / l, -d[0] / l)
        if n[0] * (m[0] - (a[0] + b[0]) / 2) + n[1] * (m[1] - (a[1] + b[1]) / 2) < 0: n = (-n[0], -n[1])
        k = w * (0.15 + 0.85 * min(1, t * 1.3))
        for e in range(int(k * 2) + 1):
            p = (round(x + n[0] * (e / 2 - k / 2)), round(y + n[1] * (e / 2 - k / 2))); c = hot if e / 2 < k * 0.5 else cool
            if px.get(p) != hot: px[p] = c
    return px


ARM = 6.3; CHAIN = 10
HIT = {'s': (-3, 20), 'se': (9, 18), 'e': (17, 12), 'ne': (3, 0), 'n': (0, 0), 'nw': (-3, 0), 'w': (-17, 12), 'sw': (-13, 18)}   # censer's middle as it lands
# From behind (owner rule, the ashcaller's fix): the censer goes up over his hood, then comes DOWN in front of him, away from you, and lands
# just past his hood (its lower half hidden behind it), never on his head or jabbing up and out.
LIFT_N = 12                                                     # in-between frames raising the censer (owner, Dec 20: it teleported up)


def sgn(x): return (x > 0) - (x < 0)


def lifts(rh, rc, wh, wc, way, n):
    """Hand from rh to wh, the censer from rc to wc swinging round the hand on its chain (a pendulum: slow off the bottom, the chain
    straight), going round by the `way` side (-1 = screen left) so it never passes through him. n frames, the last one is the wind."""
    a0 = math.atan2(rc[1] - rh[1], rc[0] - rh[0]); a1 = math.atan2(wc[1] - wh[1], wc[0] - wh[0]); r0 = math.dist(rh, rc); r1 = math.dist(wh, wc)
    best = None
    for d in (a1 - a0, a1 - a0 + 2 * math.pi, a1 - a0 - 2 * math.pi):
        if abs(d) > 1.6 * math.pi: continue
        mx = math.cos(a0 + d / 2)
        if best is None or mx * way > math.cos(a0 + best / 2) * way: best = d
    out = []
    for k in range(1, n + 1):
        t = k / n; e = 0.8 * t + 0.2 * t * t * (3 - 2 * t)     # a little ease in and out: he heaves it, it settles over his shoulder
        h = (rh[0] + (wh[0] - rh[0]) * e, rh[1] + (wh[1] - rh[1]) * e); ang = a0 + best * (0.8 * e + 0.2 * t * t)   # the censer lags the hand a little
        r = r0 + (r1 - r0) * e; out.append(((round(h[0]), round(h[1])), (round(h[0] + r * math.cos(ang)), round(h[1] + r * math.sin(ang)))))
    out[-1] = (wh, wc); return out


def compose2(v, B, arm, held, fx=(), behind=False):
    """compose(), but `behind` puts the censer (and its streak) behind him in any view: from behind it lands past his hood, out of sight."""
    if not behind: return compose(v, B, arm, held, {}, fx)
    out = {}
    for l in (*fx, held): out.update(l)
    if v in FAR: out.update(arm); out.update(B)
    else: out.update(B); out.update(arm)
    return out


def attack(v):
    """{lift: [LIFT_N-1 in-betweens], wind, smear, hit, rec}. From hanging, his arm comes up and the censer swings round on its chain up over
    his shoulder (lift), held there (wind), whirled round on the let-out chain into wherever he faces, back to hanging."""
    dx, dy = V[v]; side = SIDE[v]; sh = REST[v][0]; P = lambda p, dn=0, lean=0: (p[0] + lean, T + p[1] + dn)
    wl = side if dx == 0 else -dx                              # he leans back with it (straight on: toward the arm, a twist into it)
    if dy < 0:  # from behind: hand up beside the hood, the censer raised over that shoulder
        wh = (sh[0] + side, sh[1] - 6); wa = (wh[0], wh[1] - 7)
    else:
        wh = (sh[0] - dx * 2 + side, sh[1] - 6); wa = (wh[0] - dx * 4 + (side * 2 if dx == 0 else 0), wh[1] - 7)
    hat = HIT[v]; hh = toward(sh, hat, ARM)
    if math.dist(hh, hat) > CHAIN: hat = toward(hh, hat, CHAIN)
    if dy < 0: m = ((wa[0] + hat[0]) / 2, -12)                 # up and over the top, then down in front of him
    else: m = bow(wa, hat, sh)
    t = 0.78; u = 1 - t; sat = tuple(round(u * u * wa[q] + 2 * u * t * m[q] + t * t * hat[q]) for q in (0, 1)); sh2 = toward(sh, sat, ARM)
    rh = (sh[0] + dx * 3 + (side * 5 if dy < 0 else 0), sh[1] + 2); ra = (rh[0] + (dx * 2 if dy >= 0 else side), rh[1] + 6)
    # lift: from the standing pose (censer hanging straight, 8 px under the hand) to the wind
    r0 = REST[v][1]; c0 = (r0[0], r0[1] + 8)
    way = dx if dy == 0 and dx else side                       # round his outer side; side-on up in front of him: never across his face
    f = {'lift': []}
    for k, (h, c) in enumerate(lifts(r0, c0, wh, wa, way, LIFT_N)):
        ln = wl if k >= LIFT_N // 3 else 0
        fr = compose(v, body(v, lean=ln), limb([P(sh, 0, ln), P(h, 0, ln)]), swung(P(h, 0, ln), P(c, 0, ln)), {})
        if k < LIFT_N - 1: f['lift'].append(fr)
        else: f['wind'] = fr
    B1 = body(v, 1, lean=dx); far = dy < 0
    f['smear'] = compose2(v, B1, limb([P(sh, 1, dx), P(sh2, 1, dx)]), swung(P(sh2, 1, dx), P(sat, 1, dx)),
                          (streak(P(wa, 1, dx), P(m, 1, dx), P(sat, 1, dx), 4, 'G', 'n'),), behind=False)
    hc = P(hat, 1, dx)
    f['hit'] = compose2(v, B1, limb([P(sh, 1, dx), P(hh, 1, dx)]), over(swung(P(hh, 1, dx), hc), sparks(hc[0], hc[1], [(x * (dx or 1), y) for x, y in BURST], 'gGZ')), behind=far)
    f['rec'] = compose(v, body(v), limb([P(sh), P(rh)]), swung(P(rh), P(ra)), {})
    return f


# ---- the Chant (owner-approved front idea, all 8 views): censer up and round his head, violet smoke, violet eyes ----
ROUND = [(-9, -2), (-6, -9), (1, -12), (-7, -7)]              # the front's four censer spots from his raised hand (hand (-11,1) -> censer)
CHANT_T = [0.22] * 4


def chant(v):
    side = SIDE[v]; sh = REST[v][0]; pts = [(sh[0] - side, sh[1]), (sh[0] + side * 5, sh[1] - 4), (sh[0] + side * 4, 1)]
    arm = L.arm(*[(x, T + y) for x, y in pts]); hand = (pts[2][0], T + 1); out = []
    for i, (ox, oy) in enumerate(ROUND):
        cx, cy = hand[0] - side * ox, hand[1] + oy; puff = {}
        for j in range(4 + i * 2):
            t = j / (4 + i * 2); x, y = cx - side * round(math.sin(j * 1.9 + i) * (3 + t * 5)) - side * round(t * 8), cy - 4 - round(t * 9)
            for e in ((0, 0), (1, 0), (0, 1), (1, 1)) if j % 3 else ((0, 0),): puff[(x + e[0], y + e[1])] = 'V' if (j + i) % 3 else 'v'
        B = body(v, i % 2, eye='V'); held = X.swing_censer((hand[0], hand[1] + i % 2), (cx, cy + i % 2))
        A = {(x, y + i % 2): c for (x, y), c in arm.items()}
        if v in FAR: out.append(over(A, B, puff, held))
        else: out.append(over(B, puff, held, A))
    return out


VIEWS = {v: {'stand': figure(v, 0), 'idle': idle(v), 'walk': walk(v)} for v in ORDER}
BITES = {v: attack(v) for v in ORDER}
CASTS = {v: chant(v) for v in ORDER}
EATK = [0.39, 0.05, 0.07, 0.13]                               # EATK_T.chanter, js/anim.js (the game's four beats; total kept)
LIFT_T = [0.025] * (LIFT_N - 1)                                # the wind's 0.39 s split: the lift in-betweens, then the held wind
ATK_T = LIFT_T + [round(EATK[0] - sum(LIFT_T), 3)] + EATK[1:]   # every strike frame's time, lift first; sums to the same 0.64 s
ATK_K = ['lift'] * (LIFT_N - 1) + ['wind', 'smear', 'hit', 'rec']
def strike(v): return BITES[v]['lift'] + [BITES[v][k] for k in ('wind', 'smear', 'hit', 'rec')]
GAME_VIEWS = ('e', 'w', 's', 'n')                             # js/render.js dirBite picks only these four for a strike


def patch(base, frame):
    """What turns base into frame (copied from tools/wolf_export.py so this file doesn't import it)."""
    w = len(base[0]); assert all(len(r) == w for r in frame)
    out = []
    for up in range(max(len(base), len(frame))):
        a = base[-1 - up] if up < len(base) else '.' * w; b = frame[-1 - up] if up < len(frame) else '.' * w
        xs = [x for x in range(w) if a[x] != b[x]]
        if xs: out.append([up, xs[0], b[xs[0]:xs[-1] + 1]])
    return out


def export():
    """For the game (tools/wolf_export.py), the ashcaller's shape: v {dir: stand, walk (12 frames here, the censer is part of the picture,
    with wms their timings), idle patches}, b (strikes, the game's four views), c {dir: {h: [], r: [4 Chant poses]}} with crt their timings,
    far. No wh / ho: nothing of his is drawn in code. x = 0 his middle, y = 0 the row his feet stand on."""
    frames = [f for v in ORDER for f in VIEWS[v]['idle'] + VIEWS[v]['walk']]
    half = max(abs(x) for f in frames for x, y in f); top = min(y for f in frames for x, y in f)
    grid = lambda f: [''.join(f.get((x, y), '.') for x in range(-half, half + 1)) for y in range(top, 1)]
    def pose(f): p = X.pose(f); return {'rows': p['rows'], 'ox': half - p['ax'], 'by': p['by']}
    out = {'por': 1, 'pal': PAL, 't': [ATK_T[LIFT_N - 1]] + EATK[1:], 'lt': LIFT_T, 'ms': IDLE_MS, 'wms': WALK_MS, 'crt': CHANT_T, 'v': {}, 'b': {}, 'c': {}, 'far': sorted(FAR)}
    for v in ORDER:
        st = grid(VIEWS[v]['stand'])
        out['v'][v] = {'stand': st, 'walk': [grid(f) for f in VIEWS[v]['walk']], 'idle': [patch(st, grid(f)) for f in VIEWS[v]['idle']]}
        if v in GAME_VIEWS: out['b'][v] = {k: ([pose(f) for f in fr] if k == 'lift' else pose(fr)) for k, fr in BITES[v].items()}
        out['c'][v] = {'h': [], 'r': [pose(f) for f in CASTS[v]]}
    return out


# ---- pictures (board() copied from dir_ashcaller.py; plain dark ground, true colours) ----
BG = (66, 70, 60); RGB = {k: tuple(int(h[i:i + 2], 16) for i in (1, 3, 5)) for k, h in PAL.items()}
NAMES = dict(s='South', se='South-east', e='East', ne='North-east', n='North', nw='North-west', w='West', sw='South-west')
def draw(im, f, cx, gy, box):
    for (x, y), c in f.items():
        if box[0] <= cx + x < box[2] and box[1] <= gy + y < box[3]: im.putpixel((cx + x, gy + y), RGB[c])


def board(get, k, views=ORDER, cw=50, ch=48, gy=40, cols=4, guide=False, label=True):
    """Cells of cw x ch game pixels, enlarged k times (nearest), the compass name in each corner."""
    im = Image.new('RGB', (cw * cols, ch * -(-len(views) // cols)), BG)
    for j, v in enumerate(views):
        x, y = j % cols * cw, j // cols * ch; draw(im, get(v), x + cw // 2, y + gy, (x, y, x + cw, y + ch))
        if guide:
            for r in (0, 4, 7, 10, 14, 19, 21):
                for q in range(0, cw, 3): im.putpixel((x + q, y + gy + T + r), (255, 80, 200))
    im = im.resize((im.width * k, im.height * k), Image.NEAREST)
    if label:
        d = ImageDraw.Draw(im); d.fontmode = '1'; font = ImageFont.load_default(size=34)
        for j, v in enumerate(views): d.text((j % cols * cw * k + 8, j // cols * ch * k + 6), NAMES[v] if isinstance(v, str) and v in NAMES else '', fill=(240, 236, 220), font=font)
    return im


def clips(out):
    B = lambda get: board(get, 8)
    gif(out + '/chanter-stand.gif', [B(lambda v: VIEWS[v]['idle'][i]) for i in range(12)], IDLE_MS)
    gif(out + '/chanter-walk.gif', [B(lambda v: VIEWS[v]['walk'][i]) for i in range(12)], WALK_MS)
    F, D = [], []
    for i in range(6): F.append(B(lambda v: VIEWS[v]['idle'][i])); D.append(160)
    for j, t in enumerate(ATK_T): F.append(B(lambda v: strike(v)[j])); D.append(t * 1000)
    for i in range(6, 12): F.append(B(lambda v: VIEWS[v]['idle'][i])); D.append(160)
    gif(out + '/chanter-attack.gif', F, D)
    F, D = [], []
    for i in range(6): F.append(B(lambda v: VIEWS[v]['idle'][i])); D.append(160)
    for n in range(2):                                          # the Chant plays once; shown twice round so it can be seen
        for i in range(4): F.append(B(lambda v: CASTS[v][i])); D.append(CHANT_T[i] * 1000)
    for i in range(6, 12): F.append(B(lambda v: VIEWS[v]['idle'][i])); D.append(160)
    gif(out + '/chanter-chant.gif', F, D)


if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    for i in range(12):
        un = {(x - L.W // 2 - 4, y - L.GY): c for (x, y), c in L.frame('chanter', i).items()}
        assert un == VIEWS['s']['idle'][i], ('the front must stay the approved picture', i, set(un.items()) ^ set(VIEWS['s']['idle'][i].items()))
    board(lambda v: VIEWS[v]['stand'], 8, guide=True).save(out + '/turntable.png')
    strip = lambda name, fs, n, k=5: board(lambda q: fs(q[0])[q[1]], k, [(v, i) for v in ORDER for i in range(n)], cols=n * 2, label=False).save(out + '/' + name)
    strip('walk.png', lambda v: VIEWS[v]['walk'][::2], 6); strip('attack.png', strike, len(ATK_T)); strip('cast.png', lambda v: CASTS[v], 4)
    used = {c for v in ORDER for f in VIEWS[v]['idle'] + VIEWS[v]['walk'] + strike(v) + CASTS[v] for c in f.values()}; assert used <= set(PAL), used - set(PAL)
    clips(out); export(); print('ok', out)
