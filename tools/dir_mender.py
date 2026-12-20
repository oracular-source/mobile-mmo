"""Card M8 (Art 1, Dec 19): the fen mender in 8 directions: standing, his bent-over shuffle, the flask jab and his Mend cast.
Live in the game since CULT8 (Dec 20, tools/wolf_export.py). Same recipe as the ashcaller (tools/dir_ashcaller.py, copied here, not imported); colours, flask, bubbles and breathing
come straight from his approved front (LOOK.mender in tools/cult_looks.py, frame('mender', i)), never retyped.

Drawn on points like cult_export.py: x = 0 the middle of his body, y = 0 the row his feet stand on. 21 px canvas (the approved 19 + a column
each side), 20 rows, T = -19 = the top row.

MODEL SHEET, off the approved front (LOOK.mender), used in every view:
  20 rows. Hood/hump top row 0 (the hump is the highest point from the side and behind), hump shoulder rows 1-2, bandaged face rows 3-8
  (trim row 3, bandage 5 px wide, eyes row 5, chin trim row 8), shoulders row 9 (16 px with the hump), bandage belt row 12, hem row 17
  14 px wide (cols 4-17) from the front, 12 from the side, boots rows 18-19 at x -3 and +3, 2 px each.
  Face sits 2 px LEFT of his middle in the approved front (a three-quarter view); the hump hangs over his left shoulder (viewer's right).
  Arm: shoulder row 11, elbow row 13, hand row 13; upper arm 3.6 px, forearm 3 px (shorter when it points toward or away from you).
  The flask (VIAL, 4x6) stands on his hand: rows 7-12; bubbles rise 8-15 rows above the hand.
HANDS: right-handed. The flask is on the viewer's left from the front (s, se, sw), on the viewer's right from behind (n, ne, nw), and held out
  AHEAD of him going e and w (near arm going east, far arm, drawn behind him, going west).
LIGHT from the left in every view: w, nw, se are e, ne, s turned round and lit again (relit), so the hand never swaps.
TOWARD or AWAY: two red eyes = toward you, one at the hood's edge = side, none and a fold down the hump = away.

HIS WAY OF MOVING: a bent-over shuffle. Short sliding steps (each boot moves a pixel or two, never lifts far), the whole top dips on each
  step and the hump rocks side to side (front/back) or nods forward (side on), the ragged hem sways, and the flask swings a pixel with his
  hand while its bubbles keep rising and trail back behind him. Idle = the approved idle (breath + bubbles) in every view.
STRIKE: the flask drawn up, jabbed where he faces (from behind, n/ne/nw: lifted up over the hump, then swung over and DOWN ahead of him
  out of sight, the slop splashing on the ground ahead; the ashcaller's from-behind rule) with a slop of green, a splash, the hand back down. CAST (Mend): the shared straight-up
  hold: flask lifted on a bent elbow (never a long arm) while green motes are drawn in, then the approved green ring goes out twice.

REFERENCES, technique only (searched "pixel art hunchback sprite 8 directions walk", "video game hunchback plague doctor potion flask sprite"):
  1. a hunchback's head sits FORWARD and BELOW the hump line from the side; from behind the head disappears into the hump, so the back view
     is one round mass with a single fold;
  2. an 8-direction set keeps one ground row and the same boot size in every view, the silhouette width changes, the height doesn't;
  3. a shuffle reads by the body bob and a short foot slide, not by long leg swings.
PICTURES, NOT CODE: every frame is a pixel picture, bubbles included (baked into idle and walk frames). Nothing here needs live code.
  python3 tools/dir_mender.py <out folder>   -> turntable.png, walk.png, attack.png, cast.png and the owner's GIFs"""
import math, os, sys
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import cult_looks as L
import cult_export as X
import dir_cult as Z
from dir_cult import gif
from cult_export import over, ball, sparks, motes, BURST
from cult_looks import rim, stamp, VIAL

PAL = L.PALS['mender']; W = 21; S = ['.' + r + '.' for r in L.LOOK['mender']]; H = len(S); T = 1 - H


def fit(rows):
    """Pad each row with dots to W (the drafts are typed without their trailing dots)."""
    out = []
    for r in rows:
        assert len(r) <= W and set(r[W:]) <= {'.'}, r
        out.append((r + '.' * W)[:W])
    return out


# the approved front, turned one step further to his right (viewer's left): face a pixel further out, one more column of hump behind it
SW = list(S)
for i, p in ((3, 11), (4, 12), (5, 12), (6, 12), (7, 11), (8, 10)): SW[i] = S[i][1:p] + 'B' + S[i][p:]
E = fit([".....kkkkk", "....kCBBBBkk", "...kCBBBBBBBkk", "..kCBBBBBBBBBBkkk", "..kCBBBBBBBBBBtttk", "..kCBBBBBBBBBtwwwk",
         "..kCBBBBBBBBBtwwek", "..kCBBBBBBBBBtwwwk", "..kCBBBBBBBBBBtWtk", "...kCBBBBBBBBkttk", "...kCBBBBkHaaaadk", "...kCBBBkHaaaaadk",
         "...kCBBkwWwWwWwWk", "....kCBkHaaaaaadk", "....kbkHaadaaaadk", "...kbkHaaadaadadk", "....kkHaaadaaadadk", "....kkDddDdddDddDk",
         ".....kkuukkkkuukk", ".......kk....kk"])
NE = fit(["......kkkkk", ".....kCBBBBkk", "....kCBBBBBBBkk", "...kCBBBBBBBBBBk", "...kCBBBBBBBBbBBk", "..kCBBBBBBBBBbBBk",
          "..kCBBBBBBBBBbBBbk", "..kCBBBBBBBBBbBBbk", "..kCBBBBBBBBBBbbk", "..kCBBBBBBBBBBkHdk", "..kCBBBBBBBBBkHaadk", "..kCBBBBBBBBbkHaadk",
          "..kCBBBBBBBBbkwWwWk", "..kbBBbBBbBbkHaaadk", "...kbkHkbkaakHaadak", "...kHaaadaaadaadak", "...kHaaadaaadaadak", "....kkDddDdddDddDk",
          ".....kkuukkkkuukk", ".......kk....kk"])
N = fit([".....kkkkk", "....kCBBBBkkk", "...kCBBBBBBBBkk", "...kCBBBBBBBBBBk", "..kCBBBBBBBBBBBbk", "..kCBBBBBBbBBBBbk",
         "..kCBBBBBBbBBwWbk", "..kCBBBBBBbBBBwbk", "..kCBBBBBBbBBBBbk", "..kCBBBBBBBbBBBBbk", "..kCBBBBBBBbBBBBbk", "..kCBBBBBBbBBBBBbk",
         "..kCBBBBBBbBBBBbbk", "..kbBBbBBbBBbBBbk", "...kbkHkbkaakbkadk", "...kHaaadaaadaadk", "...kHaaadaaadaadkk", "....kDddDddddDddDk",
         ".....kkuukkkkuukk", ".......kk....kk"])


def relit(rows):
    """The other side of him, with the light still coming from the left."""
    out = []
    for r in rows:
        r = r[::-1]
        for a, b in (('kd', 'kH'), ('Hk', 'dk'), ('kb', 'kC'), ('Ck', 'bk')): r = r.replace(a, b)
        out.append(r)
    return out


BODY = {'s': S, 'se': relit(S), 'e': E, 'ne': NE, 'n': N, 'nw': relit(NE), 'w': relit(E), 'sw': SW}
for v, r in BODY.items(): assert len(r) == H and all(len(q) == W for q in r), (v, [(i, len(q)) for i, q in enumerate(r) if len(q) != W])
ORDER = ['s', 'se', 'e', 'ne', 'n', 'nw', 'w', 'sw']
V = {'s': (0, 1), 'se': (1, 1), 'e': (1, 0), 'ne': (1, -1), 'n': (0, -1), 'nw': (-1, -1), 'w': (-1, 0), 'sw': (-1, 1)}      # the way he faces
FAR = {'n', 'nw', 'w'}                                       # his right arm is on the far side: drawn behind him
REST = {'s': [(-5, 11), (-8, 13), (-11, 13)], 'sw': [(-6, 11), (-9, 13), (-12, 13)], 'se': [(-3, 11), (-6, 13), (-9, 13)],
        'e': [(4, 11), (7, 13), (10, 13)], 'w': [(-4, 11), (-7, 13), (-10, 13)],
        'ne': [(5, 11), (8, 13), (11, 13)], 'n': [(5, 11), (8, 13), (10, 13)], 'nw': [(4, 11), (7, 13), (10, 13)]}       # y counted down from the top row
UPPER, FORE = 3.61, 3.2
for v, (sh, el, hd) in REST.items(): assert math.dist(sh, el) <= UPPER and math.dist(el, hd) <= FORE, v


def body(v, dn=0, lean=0, beat=None):
    """His robe, no arm. dn: a pixel down. lean: the top (hump and hood) goes this far across. beat 0-3: a shuffling step."""
    r = L.breathe(BODY[v], H - 6) if dn else BODY[v]; px = L.grid(r, W); dx = V[v][0]; side = v in ('e', 'w'); out = {}
    if beat is not None: lean = (dx * (0, 1, 0, 1)[beat]) if side else (0, 1, 0, -1)[beat]     # side on the hump nods forward, else it rocks
    for (x, y), c in px.items():
        if beat is not None and y == 0: continue                                # boots are put in below
        s = 0 if y > -H * 0.42 else max(-1, min(1, lean)) if y > X.HOODN['mender'] - H else lean
        if beat is not None and -2 <= y <= -1 and not side: s = (1, 0, -1, 0)[beat] if y == -2 else 0        # the ragged hem sways
        out[(x + s, y)] = c
    if beat is not None:                                                        # short sliding steps, the boots never far apart
        F = [(-3, 3), (-2, 3), (-3, 2), (-3, 3)][beat] if not side else [(-4, 2), (-3, 3), (-2, 2), (-3, 3)][beat]
        if side and dx < 0: F = tuple(-f - 1 for f in F)
        for f in F:
            for e in range(2): out[(f + e, 0)] = 'k'
    return out


def flask(hx, hy, i, trail=0):
    """The approved flask on his hand: VIAL, his fingers under it, the bubble inside and three rising out (trail: bent back as he walks).
    -> (flask with hand, bubbles)"""
    fl = rim(stamp(VIAL, hx - 2, hy - 6)); fl[(hx, hy)] = fl[(hx - 1, hy)] = 's'; f = i // 2 % 2; fl[(hx - 1 + f, hy - 3)] = 'J'; bub = {}
    for j in range(3):
        t = (j / 3 + i / 12) % 1; bub[(hx - 1 + round(math.sin(t * 7 + j) * 1.6) - round(trail * t * 3), hy - 8 - round(t * 7))] = 'J' if t < 0.4 else 'j'
    return fl, bub


def figure(v, i, dn=0, beat=None):
    """Standing (beat None: the approved 12-frame idle) or shuffling, with the bubbles still rising."""
    B = body(v, dn, beat=beat); P = [(x, T + y + dn) for x, y in REST[v]]
    if beat is not None:                                                        # the flask swings a pixel with his hand
        sw = (0, 1, 0, -1)[beat]; P = [P[0]] + ([(x + sw, y) for x, y in P[1:]] if v not in ('e', 'w') else [(x, y - sw) for x, y in P[1:]])
    arm = L.arm(*P); fl, bub = flask(*P[-1], i, V[v][0] if beat is not None else 0)
    if v in FAR: return over(bub, fl, arm, B)
    return over(B, arm, fl, bub)


IDLE_MS = [160] * 12
def idle(v): return [figure(v, i, int(3 <= i <= 8)) for i in range(12)]
def walk(v): return [figure(v, b * 3, (1, 0, 1, 0)[b], b) for b in range(4)]          # 4 steps; the bubbles go round once in them


# ---- the strike and the cast: one arm, never longer than his front arm (UPPER, FORE), one bend, clean slopes ----
POSE = {'s':  dict(wind=[(-5, 11), (-7, 8), (-8, 5)],  hit=[(-5, 11), (-5, 14), (-3, 16)],  rec=[(-5, 11), (-7, 14), (-8, 16)],  lift=[(-5, 11), (-7, 8), (-7, 5)]),
        'sw': dict(wind=[(-6, 11), (-8, 8), (-9, 5)],  hit=[(-6, 11), (-8, 14), (-10, 16)], rec=[(-6, 11), (-8, 14), (-9, 16)],  lift=[(-6, 11), (-8, 8), (-8, 5)]),
        'se': dict(wind=[(-3, 11), (-5, 8), (-6, 5)],  hit=[(-3, 11), (0, 13), (2, 15)],    rec=[(-3, 11), (-5, 14), (-6, 16)],  lift=[(-3, 11), (-5, 8), (-5, 5)]),
        'e':  dict(wind=[(3, 11), (1, 8), (0, 5)],     hit=[(3, 11), (6, 12), (9, 12)],     rec=[(3, 11), (5, 14), (7, 15)],     lift=[(3, 11), (5, 8), (6, 5)]),
        'w':  dict(wind=[(-3, 11), (-1, 8), (0, 5)],   hit=[(-3, 11), (-6, 12), (-9, 12)],  rec=[(-3, 11), (-5, 14), (-7, 15)],  lift=[(-3, 11), (-5, 8), (-6, 5)]),
        'ne': dict(wind=[(5, 11), (7, 14), (8, 16)],   hit=[(5, 11), (7, 8), (9, 6)],       rec=[(5, 11), (8, 13), (10, 14)],    lift=[(5, 11), (7, 8), (7, 5)]),
        'n':  dict(wind=[(5, 11), (7, 14), (8, 16)],   hit=[(5, 11), (6, 8), (6, 5)],       rec=[(5, 11), (7, 14), (9, 15)],     lift=[(5, 11), (7, 8), (7, 5)]),
        'nw': dict(wind=[(4, 11), (6, 14), (7, 16)],   hit=[(4, 11), (2, 8), (0, 6)],       rec=[(4, 11), (6, 14), (8, 15)],     lift=[(4, 11), (6, 8), (6, 5)])}
for v, q in POSE.items():
    for k, (sh, el, hd) in q.items(): assert math.dist(sh, el) <= UPPER and math.dist(el, hd) <= FORE, (v, k, 'the arm is longer than his front arm')


def limb(P, lean=0):
    """Shoulder, elbow, hand: a 2 px sleeve, lit edge on top (flat) or on the left (steep), the elbow filled, the bare hand, outlined."""
    P = [(x + lean, T + y) for x, y in P]; px = {}
    for a, b in zip(P, P[1:]):
        steep = abs(b[1] - a[1]) > abs(b[0] - a[0])
        for x, y in Z.line(a, b): px.setdefault((x + 1, y) if steep else (x, y + 1), 'd')
    ex, ey = P[1]
    for q in ((ex + 1, ey), (ex, ey + 1), (ex + 1, ey + 1)): px.setdefault(q, 'd')
    for a, b in zip(P, P[1:]):
        for q in Z.line(a, b): px[q] = 'm'
    px[P[-1]] = 's'
    return rim(px), P


def mid(P): return P[-1][0] - 1, P[-1][1] - 3                    # the flask's middle, standing on the hand


def swing(P, a, b, sh):
    """The bend of the slop's path: the hand turns about his shoulder, so it bows out away from it."""
    m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); u = (m[0] - sh[0], m[1] - sh[1]); l = math.hypot(*u)
    if l < 1.5: u = (-(b[1] - a[1]), b[0] - a[0]); l = math.hypot(*u)
    R = (math.dist(a, sh) + math.dist(b, sh)) / 2
    return round(sh[0] + u[0] / l * R * 1.45), round(sh[1] + u[1] / l * R * 1.45)


def streak(a, m, b, w, hot, cool):
    """The slop's path from a to b, pulled toward m: a crescent, thin where it starts, bright on the inside."""
    px = {}
    for j in range(201):
        t = j / 200; u = 1 - t; x, y = (u * u * a[q] + 2 * u * t * m[q] + t * t * b[q] for q in (0, 1))
        d = [2 * u * (m[q] - a[q]) + 2 * t * (b[q] - m[q]) for q in (0, 1)]; l = math.hypot(*d) or 1; n = (d[1] / l, -d[0] / l)
        if n[0] * (m[0] - (a[0] + b[0]) / 2) + n[1] * (m[1] - (a[1] + b[1]) / 2) < 0: n = (-n[0], -n[1])
        k = w * (0.15 + 0.85 * min(1, t * 1.3))
        for e in range(int(k * 2) + 1):
            p = (round(x + n[0] * (e / 2 - k / 2)), round(y + n[1] * (e / 2 - k / 2))); c = hot if e / 2 < k * 0.5 else cool
            if p[1] <= 0 and px.get(p) != hot: px[p] = c
    return px


def held(P, i=0):
    """The flask (no rising bubbles) on the hand at the end of P."""
    return flask(*P[-1], i)[0]


def lay(v, B, arm, fl, *fire):
    """Going away or west the arm and flask are behind him, the slop too; toward you all in front."""
    if v in FAR: return over(*fire, fl, arm, B)
    return over(B, arm, fl, *fire)


def attack(v):
    """[wind, smear, hit, rec]: the flask drawn up and jabbed where he faces, a slop of green thrown off it, a splash, the hand back down."""
    q = POSE[v]; dx, dy = V[v]
    if dy < 0: return away(v)
    wa, wp = limb(q['wind'], -dx); ha, hp = limb(q['hit'], dx); ra, rp = limb(q['rec'])
    w, h = mid(wp), mid(hp); l = math.hypot(dx, dy); out = (round(h[0] + dx / l * 4), min(-1, round(h[1] + dy / l * 4)))
    return {'wind': lay(v, body(v, lean=-dx), wa, held(wp, 2), sparks(*w, [(0, -5), (-2, -4), (2, -6)], 'jJj')),
            'smear': lay(v, body(v, 1, dx), ha, held(hp, 4), streak(w, swing(hp, w, out, hp[0]), out, 4, 'J', 'j')),
            'hit': lay(v, body(v, 1, dx), ha, held(hp, 4), {(out[0] + (x if dx >= 0 else -x), out[1] + y): 'jJj'[j % 3] for j, (x, y) in enumerate(BURST) if out[1] + y <= 0}),
            'rec': lay(v, body(v), ra, held(rp, 6), sparks(*rp[-1], [(dx * 3, 3), (dx * 4 - 1, 5), (dx * 2, 6)], 'jJj'))}


# From behind (owner, Dec 20: "jabbing upwards instead of swinging down" from n/ne/nw), the ashcaller's from-behind rule: the flask goes UP
# over his hump on a bent elbow (arm in front, beside the hump), then swings over and DOWN in front of him, away from the camera: the arm
# foreshortens forward, hand and flask drop out of sight behind the hump, and the green slop lands on the ground ahead of him (above his
# head on screen), splashing there. The empty hand then comes back down beside him. Shoulder per view = REST[v][0].
# Round 3 (owner, Dec 20 00:03: "the arm ... is clipping through on northwest. And north it's clipping through the hood"): on n and nw his
# right arm is on the far side, so it is drawn BEHIND his body and rises at the shoulder BESIDE the hood, outside its outline (wind), then
# tips forward so the flask sinks behind the hood's shoulder (smear) and is gone (hit). ne keeps the round-2 arm (in front, not reported).
AWAY = {'n':  dict(wind=[(6, 11), (8, 8), (9, 5)],  smear=[(6, 11), (7, 8), (6, 6)], hit=[(5, 11), (5, 9), (4, 10)], rec=[(5, 11), (8, 13), (9, 15)]),
        'ne': dict(wind=[(5, 11), (7, 8), (8, 5)],  smear=[(5, 11), (6, 9), (5, 8)], hit=[(5, 11), (6, 9), (5, 10)], rec=[(5, 11), (8, 13), (10, 15)]),
        'nw': dict(wind=[(6, 11), (8, 8), (9, 5)],  smear=[(6, 11), (8, 8), (7, 6)], hit=[(4, 11), (4, 9), (3, 10)], rec=[(4, 11), (7, 13), (8, 15)])}
for v, q in AWAY.items():
    for k, (sh, el, hd) in q.items(): assert math.dist(sh, el) <= UPPER and math.dist(el, hd) <= FORE, (v, k, 'the arm is longer than his front arm')


def away(v):
    """[wind, smear, hit, rec] facing away: up over the hump, over and down out of sight ahead of him, the slop splashing on the ground ahead."""
    q = AWAY[v]; dx = V[v][0]
    wa, wp = limb(q['wind'], 0 if v in FAR else -1); sa, sp = limb(q['smear']); ha, hp = limb(q['hit']); ra, rp = limb(q['rec'])
    w = mid(wp); to = (dx * 3 - 1, T - 3); top = ((w[0] + to[0]) / 2 + 1, T - 9)          # the slop's path bows up over the hump
    drops = {(to[0] + (x if dx >= 0 else -x), to[1] + y // 2): 'jJj'[j % 3] for j, (x, y) in enumerate(BURST) if to[1] + y // 2 <= T + 1}
    drops.update({(to[0] + x, to[1] + 1): 'j' if abs(x) > 1 else 'J' for x in range(-2, 4)})                              # the slop puddle it lands as
    up = sparks(*w, [(0, -5), (-2, -4), (2, -6)], 'jJj')
    wind = over(held(wp, 2), wa, body(v, lean=int(v != 'nw')), up) if v in FAR else over(body(v, lean=1), wa, held(wp, 2), up)   # far arm: behind him, beside the hood
    return {'wind': wind,
            'smear': over(streak(w, top, to, 3, 'J', 'j'), held(sp, 4), sa, body(v, 1, -1)),                           # over and down behind the hump
            'hit': over(drops, held(hp, 4), ha, body(v, 1)),                                                            # gone ahead of him, the splash
            'rec': lay(v, body(v), ra, held(rp, 6), sparks(to[0], to[1] + 1, [(-2, 0), (2, 0), (0, 1)], 'jJj'))}


CAST_TO = {}                                                  # where the flask's light is when Mend goes out, per view
def glow(c, n): return {(c[0] + round(math.cos(a / 8 * math.pi) * n), c[1] + round(math.sin(a / 8 * math.pi) * n)): 'J' if a % 2 else 'j' for a in range(16)
                        if c[1] + round(math.sin(a / 8 * math.pi) * n) <= 0}


def cast(v):
    """Mend, the shared straight-up hold: the flask lifted on a bent elbow, green motes drawn into it as the bar fills (4 held frames, he
    breathes, the bubble inside rocks), then the approved green ring goes out twice (r=7, r=10) and the hand comes down."""
    arm, P = limb(POSE[v]['lift']); c = mid(P); CAST_TO[v] = c; h = []
    for i in range(4):
        a2, P2 = limb([(x, y + i % 2) for x, y in POSE[v]['lift']])
        h.append(lay(v, body(v, i % 2), a2, held(P2, i * 2), motes(c[0], c[1] + i % 2, 8, i, 3 + i * 3, 'Jj')))
    r = [lay(v, body(v), arm, held(P, 0), glow(c, 7)), lay(v, body(v, 1), *limb([(x, y + 1) for x, y in POSE[v]['lift']])[:1], held(limb([(x, y + 1) for x, y in POSE[v]['lift']])[1], 2), glow((c[0], c[1] + 1), 10))]
    return h, r


VIEWS = {v: {'stand': figure(v, 0), 'idle': idle(v), 'walk': walk(v)} for v in ORDER}
BITES = {v: attack(v) for v in ORDER}
CASTS = {v: cast(v) for v in ORDER}
EATK = [0.35, 0.05, 0.07, 0.12]                               # EATK_T.mender, js/anim.js
CAST_T = 1.5; REL_T = [0.12, 0.14]                            # js/data/mobs.js Mend dur, cult_export.py casts()
GAME_VIEWS = ('e', 'w', 's', 'n')                             # js/render.js dirBite picks only these four for a strike


def export():
    """For the game (tools/wolf_export.py), same keys as dir_ashcaller.export(): v (stand, walk x4, idle patches; bubbles baked in),
    b (strikes), c {dir: {h, r}} Mend in all 8 views, wh {dir: [hand x, hand y]}, far, ho {dir: [x, y]} the flask's light on the cast.
    x = 0 his middle, y = 0 the row his feet stand on."""
    patch = __import__('wolf_export').patch
    frames = [f for v in ORDER for f in [VIEWS[v]['stand']] + VIEWS[v]['walk'] + VIEWS[v]['idle']]
    half = max(abs(x) for f in frames for x, y in f)
    out = {'por': 1, 'pal': PAL, 't': EATK, 'ms': IDLE_MS, 'v': {}, 'b': {}, 'c': {}, 'wh': {}, 'far': sorted(FAR), 'ho': {}}
    grid = lambda f: X.cut([f], half)[0]
    def pose(f): p = X.pose(f); return {'rows': p['rows'], 'ox': half - p['ax'], 'by': p['by']}
    for v in ORDER:
        st = grid(VIEWS[v]['stand']); wk = [grid(f) for f in VIEWS[v]['walk']]
        def same(g):                                   # idle frames on the stand's own canvas height
            n = max(len(st), len(g)); pad = lambda q: ['.' * len(q[0])] * (n - len(q)) + q; return pad(g)
        out['v'][v] = {'stand': st, 'walk': wk, 'idle': [patch(same(st), same(grid(f))) for f in VIEWS[v]['idle']]}
        if v in GAME_VIEWS: out['b'][v] = {k: pose(f) for k, f in BITES[v].items()}
        out['c'][v] = {k: [pose(f) for f in q] for k, q in zip('hr', CASTS[v])}
        out['wh'][v] = [REST[v][-1][0], T + REST[v][-1][1]]; out['ho'][v] = list(CAST_TO[v])
    return out


# ---- pictures ----
BG = (40, 42, 38); RGB = {k: tuple(int(h[i:i + 2], 16) for i in (1, 3, 5)) for k, h in PAL.items()}       # plain dark ground, true colours
NAMES = dict(s='South', se='South-east', e='East', ne='North-east', n='North', nw='North-west', w='West', sw='South-west')
def draw(im, f, cx, gy, box):
    for (x, y), c in f.items():
        if box[0] <= cx + x < box[2] and box[1] <= gy + y < box[3]: im.putpixel((cx + x, gy + y), RGB[c])


def board(get, k, views=ORDER, cw=46, ch=40, gy=34, cols=4, guide=False, label=True):
    """Cells of cw x ch game pixels, enlarged k times (nearest), the compass name big in each corner."""
    im = Image.new('RGB', (cw * cols, ch * -(-len(views) // cols)), BG)
    for j, v in enumerate(views):
        x, y = j % cols * cw, j // cols * ch; draw(im, get(v), x + cw // 2, y + gy, (x, y, x + cw, y + ch))
        if guide:
            for r in (0, 3, 5, 9, 12, 17, 19):
                for q in range(0, cw, 3): im.putpixel((x + q, y + gy + T + r), (255, 80, 200))
    im = im.resize((im.width * k, im.height * k), Image.NEAREST)
    if label:
        d = ImageDraw.Draw(im); d.fontmode = '1'; font = ImageFont.load_default(size=48)
        for j, v in enumerate(views): d.text((j % cols * cw * k + 8, j // cols * ch * k + 6), NAMES.get(v, '') if isinstance(v, str) else '', fill=(240, 236, 220), font=font)
    return im


def clips(out):
    B = lambda get: board(get, 10, cols=2)                    # owner Dec 20: bigger, 2 x 4 (s|se, e|ne, n|nw, w|sw), 10x
    gif(out + '/mender-stand.gif', [B(lambda v: VIEWS[v]['idle'][i]) for i in range(12)], IDLE_MS)
    gif(out + '/mender-walk.gif', [B(lambda v: VIEWS[v]['walk'][i % 4]) for i in range(12)], [170] * 12)
    F, D = [], []
    for i in range(4): F.append(B(lambda v: VIEWS[v]['idle'][i])); D.append(160)
    for k, t in zip(('wind', 'smear', 'hit', 'rec'), EATK): F.append(B(lambda v: BITES[v][k])); D.append(t * 1000)
    for i in range(8, 12): F.append(B(lambda v: VIEWS[v]['idle'][i])); D.append(160)
    gif(out + '/mender-attack.gif', F, D)
    F, D = [], []
    for i in range(3): F.append(B(lambda v: VIEWS[v]['idle'][i])); D.append(160)
    for i in range(4): F.append(B(lambda v: CASTS[v][0][i])); D.append(CAST_T * 250)
    for i in range(2): F.append(B(lambda v: CASTS[v][1][i])); D.append(REL_T[i] * 1000)
    for i in range(8, 12): F.append(B(lambda v: VIEWS[v]['idle'][i])); D.append(160)
    gif(out + '/mender-cast.gif', F, D)


if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    for i in range(12):
        un = {(x - L.W // 2 - 4, y - L.GY): c for (x, y), c in L.frame('mender', i).items()}; assert un == VIEWS['s']['idle'][i], ('the front must stay the approved picture', i)
    board(lambda v: VIEWS[v]['stand'], 8, guide=True).save(out + '/turntable.png')
    strip = lambda name, fs, n, k=5: board(lambda q: fs(q[0])[q[1]], k, [(v, i) for v in ORDER for i in range(n)], cols=n * 2, label=False).save(out + '/' + name)
    strip('walk.png', lambda v: VIEWS[v]['walk'], 4); strip('attack.png', lambda v: list(BITES[v].values()), 4); strip('cast.png', lambda v: [CASTS[v][0][0], CASTS[v][0][3]] + CASTS[v][1], 4)
    used = {c for v in ORDER for f in VIEWS[v]['idle'] + VIEWS[v]['walk'] + list(BITES[v].values()) + CASTS[v][0] + CASTS[v][1] for c in f.values()}; assert used <= set(PAL), used - set(PAL)
    clips(out); export(); print('ok', out)
