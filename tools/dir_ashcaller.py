"""Card M8 (Art 2, Dec 17): the fen ashcaller in 8 directions: standing, walking, his fistful of embers and his Ash Bolt cast.
DRAFT, not in the game. Same recipe as the zealot (tools/dir_cult.py); colours, sleeve, ball, sparks and breathing come straight from his
approved front pictures (tools/cult_looks.py, tools/cult_export.py), never retyped.

Drawn on points like cult_export.py: x = 0 the middle of his body, y = 0 the row his feet stand on.

MODEL SHEET, off the approved front (LOOK.ashcaller), used in every view:
  24 rows. Hood tip row 0, hood 9 px wide from row 6, rust trim over the face row 6, eyes row 7, chin row 9, shoulders rows 10-11, rope-thin
  rust belt row 14, ash on the hem row 21, boots row 23. Hem 19 px wide from the front, 18 on the diagonals, 16 from the side.
  The hood's tip bends BACK and a little to his left: one bend in space, so on screen it sits at +1.5 s, -1 se, -3 e, -3 ne, -1.5 n, +1 nw, +3 w, +3 sw.
  Open palm 11 px out, 10 px up (row 13), the same height in every view.
HANDS: right-handed. The ember is on the viewer's left from the front (s, se, sw), on the viewer's right from behind (n, ne, nw), and held out
  AHEAD of him going e and w (near arm going east, far arm, behind him, going west).
LIGHT from the left in every view: the left views share the right ones' outline but are lit again (relit), with their own hood tip and hand.
TOWARD or AWAY: two eyes = toward you, one at the edge = side, none and a fold down the hood with the rust collar line = away.

HIS WAY OF MOVING: he carries a live fire, so he glides. The palm stays dead level while his body dips, the long hem swings like a bell, and
  the whirl of ash and embers keeps turning and streams out behind him.
  python3 tools/dir_ashcaller.py <out folder>   -> turntable.png, walk.png, attack.png, cast.png and the owner's GIFs"""
import math, os, re, sys
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import cult_looks as L
import cult_export as X
import dir_cult as Z
from dir_cult import gif
from cult_export import over, ball, sparks, motes, BURST

PAL = L.PALS['ashcaller']; S = L.LOOK['ashcaller']; W = 19; H = len(S); T = 1 - H
SE = ["........kk.........", "........kCk........", "........kCBk.......", ".......kCBbk.......", ".......kCBBbk......", "......kCBBBbk......",
      ".....kCBBttttk.....", ".....kCBBefefk.....", ".....kCBBffffk.....", ".....kCBbtfftk.....", "....kCBBBBtttbk....", "...kCBBBBaaHaabk...",
      "..kCBBBBkaHaadkbk..", "..kCBBBkaaHaadkbk..", "..kBBBBkttttttkbk..", ".kCBBBBkHaaaadkbk..", ".kCBBBbkHaadadkbk..", ".kCBBBbkHaadadkbk..",
      ".kBBBBkHaaadaadkbk.", ".kCBBbkHaadaaaddkbk", ".kCBBbkHaadaaaddkbk", ".kBzBkzHzaZazaZdzkk", "..kkZkkzkkzkZkkzkk.", "......kk.....kk...."]
E = ["........kk.........", "........kCk........", "........kCBk.......", ".......kCBbk.......", ".......kCBBbk......", "......kCBBBbk......",
      ".....kCBtttttk.....", ".....kCBfefefk.....", ".....kCBfffffk.....", ".....kCbtffftk.....", "....kCBBBtttBbk....", "...kCBBBaaHaaBbk...",
      "..kCBBBkaaHaadkbk..", "..kCBBkaaaHaadkbk..", "..kBBBktttttttkbk..", ".kCBBBkHaaaaadkbk..", ".kCBBbkHaadaadkbk..", ".kCBBbkHaadaadkbk..",
      ".kBBBkHaaadaaadkbk.", ".kCBbkHaadaaadadkbk", ".kCBbkHaadaaadadkbk", ".kBzkzHzaZazaZzdzkk", "..kkZkkzkkzkZkkzkk.", "......kk.....kk...."]
E = [".....kk............", ".....kCk...........", ".....kCBk..........", "......kCBbk........", "......kCBBbk.......", "......kCBBBbk......",
     ".....kCBBBtttk.....", ".....kCBBBtfek.....", ".....kCBBBtffk.....", ".....kCBBBbttk.....", "....kCBBBBBttk.....", "...kCBBBBBaHaak....",
     "...kCBBBBkaHadk....", "...kCBBBBkHaadk....", "...kCBBBBkttttk....", "..kCBBBBbkHaadk....", "..kCBBBBbkHaadk....", "..kCBBBBbkHadadk...",
     "..kCBBBBbkHadadk...", ".kCBBBBBbkHaadadk..", ".kCBBBBBbkHaadadk..", ".kBzBBzBbkZzazZzk..", "..kkZkkzkkkzkZkk...", "......kk...kk......"]
NE = ["......kk...........", "......kCk..........", "......kCBk.........", "......kCBBk........", "......kCBBbk.......", "......kCBBBbk......",
      ".....kCBBBBBbk.....", ".....kCBBBbBbk.....", ".....kCBBBbBbk.....", ".....kCBBBbBbk.....", "....kCBBBBbBbbk....", "...kCBBttttttBbk...",
      "..kCBBBBBBBBBBbdk..", "..kCBBBbBBBBbBbdk..", "..kCBBBbBBBBbBbtk..", ".kCBBBBbBBbBbBbdk..", ".kCBBBBbBBbBbBbdk..", ".kCBBBBbBBbBbBbdk..",
      ".kCBBBBbBBBbBBbadk.", ".kCBBBBbBBBbBBBbadk", ".kCBBBBbBBBbBBBbadk", ".kBzBBbzBBZbBzBbzzk", "..kkZkkzkkzkZkkzkk.", ".....kk.....kk....."]
N = [".......kk..........", ".......kCk.........", ".......kCBk........", "......kCBbk........", "......kCBBbk.......", "......kCBBBbk......",
     ".....kCBBBBBbk.....", ".....kCBBbBBbk.....", ".....kCBBbBBbk.....", ".....kCBBbBBbk.....", "....kCBBBbBBBbk....", "...kCBtttttttBbk...",
     "..kCBBBBBBBBBBBbk..", "..kCBBbBBBBBbBBbk..", "..kCBBbBBBBBbBBbk..", ".kCBBBbBBbBBbBBBbk.", ".kCBBBbBBbBBbBBBbk.", ".kCBBBbBBbBBbBBBbk.",
     ".kCBBBbBBbBBbBBBbk.", "kCBBBbBBBbBBBbBBBbk", "kCBBBbBBBbBBBbBBBbk", "kBzBbzBBZbBzBbBzbbk", ".kkZkkzkkzkZkkzkkk.", ".....kk.....kk....."]


def relit(rows):
    """The other side of him, with the light still coming from the left."""
    out = []
    for r in rows:
        r = r[::-1]
        for a, b in (('kd', 'kH'), ('Hk', 'dk'), ('kb', 'kC'), ('Ck', 'bk')): r = r.replace(a, b)
        out.append(r)
    return out


BODY = {'s': S, 'se': SE, 'e': E, 'ne': NE, 'n': N, 'nw': relit(SE[:6] + NE[6:]), 'w': relit(E), 'sw': relit(NE[:6] + SE[6:])}
# owner, Dec 18 19:52: from the north-west the grey gown edge down his left side "looks like an arm" dragging: from behind it's all robe.
BODY['nw'] = [r[:4].replace('H', 'C').replace('a', 'B') + r[4:] if 12 <= i <= 21 else r for i, r in enumerate(BODY['nw'])]
for v, r in BODY.items(): assert len(r) == H and all(len(q) == W for q in r), (v, [(i, len(q)) for i, q in enumerate(r) if len(q) != W])
ORDER = ['s', 'se', 'e', 'ne', 'n', 'nw', 'w', 'sw']
V = {'s': (0, 1), 'se': (1, 1), 'e': (1, 0), 'ne': (1, -1), 'n': (0, -1), 'nw': (-1, -1), 'w': (-1, 0), 'sw': (-1, 1)}      # the way he faces, on screen
FAR = {'n', 'nw', 'w'}                                       # his right arm is on the far side: drawn behind him
REST = {'s': [(-5, 13), (-9, 15), (-11, 13)], 'se': [(-4, 13), (-8, 15), (-10, 13)], 'sw': [(-5, 13), (-9, 15), (-11, 13)],
        'e': [(0, 13), (5, 16), (11, 13)], 'w': [(-3, 13), (-7, 15), (-11, 13)],
        'ne': [(6, 13), (9, 15), (11, 13)], 'n': [(5, 13), (9, 15), (11, 13)], 'nw': [(5, 13), (8, 15), (10, 13)]}        # y counted down from his hood's tip


def body(v, dn=0, lean=0, beat=None):
    """His robe, no arm. dn: a pixel down (a breath, or a foot landing). lean: his top half goes this far across. beat 0-3: a step."""
    r = L.breathe(BODY[v], H - 6) if dn else BODY[v]; px = L.grid(r, W); dx = V[v][0]; out = {}
    side = v in 'ew'
    for (x, y), c in px.items():
        if beat is not None and y == 0: continue              # the boots are put in below
        s = 0 if y > -H * 0.42 else max(-1, min(1, lean)) if y > X.HOODN['ashcaller'] - H else lean
        if beat is not None and y >= -5:
            if not side: s = (1, 0, -1, 0)[beat] if y >= -4 else 0                  # the bell swings to one side and back
            elif beat % 2 == 0 and y >= -4 and x * dx < -1:                         # side on: the cloak's tail kicks out behind on each step
                s = -dx
                if x == -2 * dx: out.setdefault((x, y), c)
            elif beat % 2 == 0 and y >= -3 and x * dx >= 5: s = dx; out.setdefault((x, y), 'a' if c == 'k' else c)
        out[(x + s, y)] = c
    if beat is not None:                                      # boots: one planted, the other lifted out of sight under the hem
        if side: F = [(-5, 5), (0, 2), (-5, 5), (0, 2)][beat] if dx > 0 else [(-6, 4), (-2, 0), (-6, 4), (-2, 0)][beat]; w = 3 if beat % 2 == 0 else 2
        else: F = [(-4,), (-4, 3), (3,), (-4, 3)][beat]; w = 2
        for f in F:
            for e in range(w): out[(f + e, 0)] = 'k'
    return out


def whirl(hx, hy, i, blow=(0, 0)):
    """Ash and embers whirling up out of his palm: the approved idle, dot for dot, bent back by blow as he moves. -> (near his palm, the rest)"""
    a, b = {(hx, hy - 2): 'G', (hx - 1, hy - 2): 'g', (hx + 1, hy - 2): 'g', (hx, hy - 3): 'g'}, {}
    for n in range(22):
        up = (n / 22 + i / 12) % 1; y = hy - 3 - round(up * (15 - 4 * abs(blow[0]) + 3 * blow[1])); t = up * 9 + n * 2.1
        x = hx + round(math.sin(t) * (1 + up * (4.2 - 1.4 * abs(blow[0])))) - round(blow[0] * 13 * up ** 1.4)
        c = 'G' if up < 0.2 else 'g' if up < 0.5 else 'Z' if up < 0.8 else 'z'; q = a if up < 0.3 or not blow[0] else b
        if (x, y) not in q or c in 'gG': q[(x, y)] = c
        if n % 3 == 0 and up > 0.25: q[(x + 1, y)] = 'Z' if up > 0.5 else 'g'
    return a, b


def pts(v, P, dn=0, hold=False): return [(x, T + y + (dn if j < len(P) - 1 or not hold else 0)) for j, (x, y) in enumerate(P)]


def figure(v, i, dn=0, beat=None):
    """Standing (beat None: the approved 12-frame idle) or walking with the whirl still turning."""
    B = body(v, dn, beat=beat); P = pts(v, REST[v], dn, beat is not None); go = V[v] if beat is not None else (0, 0)
    n = math.hypot(*go) or 1; near, back = whirl(*P[-1], i, (go[0] / n, go[1] / n)); arm = L.arm(*P)
    if v in FAR: return over(back, near, arm, B)
    out = over(back, B, arm)
    for p, c in near.items():
        if p not in out or c in 'gG': out[p] = c
    return out


IDLE_MS = [160] * 12
def idle(v): return [figure(v, i, int(3 <= i <= 8)) for i in range(12)]
def walk(v): return [figure(v, i, (1, 0, 1, 0)[i % 4], i % 4) for i in range(12)]          # three strides to one turn of the whirl


# ---- the strike and the cast (round 3, Dec 17: "when he casts, his arm gets way too long and squiggly. Tidy that up.") ----
# ONE ARM, measured off the approved front (REST['s']): shoulder (-5,13) -> elbow (-9,15) is 4.5 px, elbow -> hand (-11,13) is 2.8 px. Every cast and
# strike pose uses at most UPPER for the upper arm and FORE for the forearm (shorter when it points toward or away from you), drawn as one straight
# line or one bend (shoulder, elbow, hand) on clean slopes (flat, 1:1, 1:2, upright), 2 px thick, outlined. The ember sits IN the hand at the end of
# it, never beyond; for the cast he lifts it on a bent elbow, and from behind (n, ne, nw) the forearm is short, coming up past the hood's side.
# Every y is counted down from the hood's tip.
UPPER, FORE = 4.5, 3.2
#        wind: the ember drawn back           hit: arm out where he faces      rec: on its way back down       cast: the ember lifted
POSE = {'s':  dict(wind=[(-5, 13), (-8, 10), (-8, 7)],  hit=[(-5, 13), (-7, 17), (-5, 19)],   rec=[(-5, 13), (-7, 17), (-7, 19)], lift=[(-5, 13), (-8, 10), (-8, 7)]),
        'se': dict(wind=[(-4, 13), (-7, 10), (-7, 7)],  hit=[(-4, 13), (-2, 17), (0, 19)],    rec=[(-4, 13), (-6, 17), (-6, 19)], lift=[(-4, 13), (-7, 10), (-7, 7)]),
        'e':  dict(wind=[(0, 13), (-3, 10), (-3, 7)],   hit=[(0, 13), (4, 13), (7, 13)],      rec=[(0, 13), (4, 15), (6, 17)],    lift=[(0, 13), (4, 11), (6, 9)]),
        'ne': dict(wind=[(6, 13), (8, 17), (10, 18)],   hit=[(6, 13), (10, 11), (12, 9)],     rec=[(6, 13), (10, 15), (12, 15)],  lift=[(6, 13), (8, 9), (8, 7)]),
        'n':  dict(wind=[(5, 13), (7, 17), (9, 18)],    hit=[(5, 13), (7, 9), (7, 6)],        rec=[(5, 13), (9, 15), (10, 17)],   lift=[(5, 13), (7, 9), (7, 7)]),
        'nw': dict(wind=[(5, 13), (7, 17), (9, 18)],    hit=[(5, 13), (7, 9), (6, 6)],        rec=[(5, 13), (9, 15), (10, 17)],   lift=[(5, 13), (7, 9), (7, 7)]),
        'w':  dict(wind=[(-3, 13), (-6, 10), (-6, 7)],  hit=[(-3, 13), (-7, 13), (-10, 13)],  rec=[(-3, 13), (-7, 15), (-9, 17)], lift=[(-3, 13), (-7, 11), (-9, 9)]),
        'sw': dict(wind=[(-5, 13), (-8, 10), (-8, 7)],  hit=[(-5, 13), (-9, 15), (-11, 17)],  rec=[(-5, 13), (-7, 17), (-7, 19)], lift=[(-5, 13), (-8, 10), (-8, 7)])}
for v, q in POSE.items():
    for k, (sh, el, hd) in q.items():
        assert math.dist(sh, el) <= UPPER + 0.01 and math.dist(el, hd) <= FORE + 0.01, (v, k, 'the arm is longer than his front arm')


def limb(P, lean=0):
    """The cast and strike arm: shoulder, elbow, hand. A 2 px sleeve, lit edge on top (flat runs) or on the left (steep runs, light from the left),
    the elbow filled so the bend has no notch, the bare hand at the end, outlined."""
    P = [(x + lean, T + y) for x, y in P]; px = {}
    for a, b in zip(P, P[1:]):
        steep = abs(b[1] - a[1]) > abs(b[0] - a[0])
        for x, y in Z.line(a, b): px.setdefault((x + 1, y) if steep else (x, y + 1), 'd')
    ex, ey = P[1]
    for q in ((ex + 1, ey), (ex, ey + 1), (ex + 1, ey + 1)): px.setdefault(q, 'd')
    for a, b in zip(P, P[1:]):
        for q in Z.line(a, b): px[q] = 'm'
    px[P[-1]] = 's'
    return L.rim(px), P


def held(P, r):
    """Where the ember sits: on the hand, carried on along the forearm so its edge is in his fingers."""
    (ex, ey), (hx, hy) = P[-2], P[-1]; l = math.hypot(hx - ex, hy - ey) or 1; d = max(1, r * 0.8)
    return round(hx + (hx - ex) / l * d), round(hy + (hy - ey) / l * d)


def swing(P, a, b, sh):
    """The bend of the streak: the hand turns about his shoulder, so the fire's path bows out away from it."""
    m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); u = (m[0] - sh[0], m[1] - sh[1]); l = math.hypot(*u)
    if l < 1.5: u = (-(b[1] - a[1]), b[0] - a[0]); l = math.hypot(*u)              # the ends face each other across him: bow to one side
    R = (math.dist(a, sh) + math.dist(b, sh)) / 2
    return round(sh[0] + u[0] / l * R * 1.45), round(sh[1] + u[1] / l * R * 1.45)


def streak(a, m, b, w, hot, cool):
    """The fire's path from a to b, pulled toward m: a crescent, thin where it starts, hot on the inside."""
    px = {}
    for j in range(201):
        t = j / 200; u = 1 - t; x, y = (u * u * a[q] + 2 * u * t * m[q] + t * t * b[q] for q in (0, 1))
        d = [2 * u * (m[q] - a[q]) + 2 * t * (b[q] - m[q]) for q in (0, 1)]; l = math.hypot(*d) or 1; n = (d[1] / l, -d[0] / l)
        if n[0] * (m[0] - (a[0] + b[0]) / 2) + n[1] * (m[1] - (a[1] + b[1]) / 2) < 0: n = (-n[0], -n[1])      # outward = toward the bend
        k = w * (0.15 + 0.85 * min(1, t * 1.3))
        for e in range(int(k * 2) + 1):
            p = (round(x + n[0] * (e / 2 - k / 2)), round(y + n[1] * (e / 2 - k / 2))); c = hot if e / 2 < k * 0.5 else cool
            if px.get(p) != hot: px[p] = c
    return px


def lay(v, B, arm, *fire):
    """Going away or west the fire and the far arm are behind him; toward you they are in front."""
    if v in FAR: return over(*fire, arm, B)
    return over(*[f for f in fire], B, arm) if v == 'ne' else over(B, *fire, arm)


def attack(v):
    """[wind, smear, hit, rec]: a fistful of embers drawn back and swung into you, toward wherever he faces; the ember never leaves his hand."""
    q = POSE[v]; dx = V[v][0]
    wa, wp = limb(q['wind'], -dx); ha, hp = limb(q['hit'], dx); ra, rp = limb(q['rec'])
    w, h = held(wp, 2.3), held(hp, 2.6); b = swing(hp, w, h, hp[0])
    return {'wind': lay(v, body(v, lean=-dx), wa, sparks(*w, [(-2, -3), (1, -5), (3, -2), (-3, 0)], 'gG'), ball(*w, 2.3, 'G', 'g')),
            'smear': lay(v, body(v, 1, dx), ha, streak(w, b, h, 5, 'G', 'g'), ball(*h, 1.6, 'G', 'g')),
            'hit': lay(v, body(v, 1, dx), ha, {(h[0] + (x if dx >= 0 else -x), h[1] + y): 'gGg'[j % 3] for j, (x, y) in enumerate(BURST)}, ball(*h, 2.6, 'G', 'g')),
            'rec': lay(v, body(v), ra, sparks(*rp[-1], [(dx * 3, 3), (dx * 5, 5), (dx * 2 - 1, 6), (4, 1)], 'gzgz'))}


CAST_TO = {}                                          # where the bolt sits as it leaves him, per view: the game's Ash Bolt starts there (ASH9)
AWAY_HIT = {'ne': [(6, 13), (8, 9), (8, 6)]}          # north-east: the arm goes up like the others from behind, not out sideways
AWAY_REC = {'n': [(5, 13), (8, 12), (9, 15)], 'nw': [(5, 13), (8, 12), (9, 15)], 'ne': [(6, 13), (9, 12), (10, 15)]}   # from behind: the empty hand comes back down beside him, not out of his hem


def cast(v):
    """Ash Bolt, the approved idea from every side: the ember lifted on a bent elbow swells in his palm as the bar fills, sparks drawn in (4 held
    frames); then his arm snaps out where he faces and the bolt leaves his hand (the release), and the empty hand comes down. The bolt is the game's."""
    q = POSE[v]; dx, dy = V[v]; arm, P = limb(q['lift']); h = []
    for i in range(4):
        r = 1.2 + i * 0.75; e = held(P, r + 1)
        h.append(lay(v, body(v, i % 2), arm, motes(*e, 9, i, 5 + i * 2, 'Gg'), ball(*e, r, 'G', 'g')))
    if dy < 0:      # owner, Dec 18 19:52: from behind he was lifting it up at their face; like the front, the throw comes over the top and DOWN
        ha, hp = limb(AWAY_HIT.get(v, q['hit'])); e = held(P, 3.2); to = (round(dx * 3), T - 3); top = ((e[0] + to[0]) / 2, T - 15)
        r = lay(v, body(v, 1), ha, streak(e, top, to, 2.5, 'g', 'z'), ball(*to, 3, 'G', 'g')); CAST_TO[v] = to
        ra, _ = limb(AWAY_REC[v]); return h, [r, lay(v, body(v, 0), ra)]
    ha, hp = limb(q['hit'], dx * 2); e = held(P, 3.2); hand = hp[-1]; l = math.hypot(dx, dy)
    to = (round(hand[0] + dx / l * 7), min(T + 21, round(hand[1] + dy / l * 7) - (3 if dy == 0 else 0)))      # just off his hand, never under his feet
    r = lay(v, body(v, 1, dx * 2), ha, streak(e, swing(hp, e, to, hp[0]), to, 2.5, 'g', 'z'), ball(*to, 3, 'G', 'g')); CAST_TO[v] = to
    return h, [r, attack(v)['rec']]



VIEWS = {v: {'stand': figure(v, 0), 'idle': idle(v), 'walk': walk(v)} for v in ORDER}
BITES = {v: attack(v) for v in ORDER}
CASTS = {v: cast(v) for v in ORDER}
EATK = [0.33, 0.05, 0.07, 0.12]                               # EATK_T.ashcaller, js/anim.js
CAST_T = 1.0; REL_T = [0.1, 0.13]                             # js/data/mobs.js Ash Bolt, cult_export.py casts()


def plain(v, dn=0, beat=None):
    """figure() without the whirl: his robe and resting arm. The game draws the whirl itself (js/render.js ashWhirl), so it isn't stored 36 times over."""
    B = body(v, dn, beat=beat); arm = L.arm(*pts(v, REST[v], dn, beat is not None))
    return over(arm, B) if v in FAR else over(B, arm)


def lay_whirl(v, base, i, dn=0, moving=False):
    """The game's way of putting the whirl on plain(): must give exactly figure(). Behind him from the far side; from the near side the rest
    of it behind, the part at his palm in front (fire over anything, ash only where nothing is drawn)."""
    hx, hy = REST[v][-1][0], T + REST[v][-1][1] + (0 if moving else dn); go = V[v] if moving else (0, 0); n = math.hypot(*go) or 1
    near, back = whirl(hx, hy, i, (go[0] / n, go[1] / n))
    if v in FAR: return over(back, near, base)
    out = over(back, base)
    for p, c in near.items():
        if p not in out or c in 'gG': out[p] = c
    return out


GAME_VIEWS = ('e', 'w', 's', 'n')                             # js/render.js dirBite picks only these four for a strike


def export():
    """For the game (tools/wolf_export.py, ASH9), same shape as dir_cult.export(): v (stand, walk x4, idle patches: his breathing), b (strikes),
    plus wh {dir: [hand x, hand y]} where the whirl rises from (js/render.js draws it in code, on its own clock, standing or walking),
    far (views where it's behind him), c {dir: {h, r}} his Ash Bolt cast in all 8 views, ho {dir: [x, y]} where the bolt leaves his hand.
    x = 0 his middle, y = 0 the row his feet stand on (the game's m.y + 1)."""
    patch = __import__('wolf_export').patch
    for v in ORDER:                                            # the split must give back the reviewed pictures exactly
        for i in range(12):
            assert lay_whirl(v, plain(v, int(3 <= i <= 8)), i, int(3 <= i <= 8)) == VIEWS[v]['idle'][i], (v, i)
            assert lay_whirl(v, plain(v, (1, 0, 1, 0)[i % 4], i % 4), i, moving=True) == VIEWS[v]['walk'][i], (v, 'walk', i)
    bodies = [plain(v, dn, b) for v in ORDER for dn in (0, 1) for b in (None, 0, 1, 2, 3)]
    half = max(abs(x) for f in bodies for x, y in f)
    out = {'por': 1, 'pal': PAL, 't': EATK, 'ms': IDLE_MS, 'v': {}, 'b': {}, 'c': {}, 'wh': {}, 'far': sorted(FAR), 'ho': {}}
    grid = lambda f: X.cut([f], half)[0]
    def pose(f): p = X.pose(f); return {'rows': p['rows'], 'ox': half - p['ax'], 'by': p['by']}
    for v in ORDER:
        st = grid(plain(v)); wk = [grid(plain(v, (1, 0, 1, 0)[b], b)) for b in range(4)]
        out['v'][v] = {'stand': st, 'walk': wk, 'idle': [patch(st, grid(plain(v, int(3 <= i <= 8)))) for i in range(12)]}
        if v in GAME_VIEWS: out['b'][v] = {k: pose(f) for k, f in BITES[v].items()}
        out['c'][v] = {k: [pose(f) for f in q] for k, q in zip('hr', CASTS[v])}
        out['wh'][v] = [REST[v][-1][0], T + REST[v][-1][1]]; out['ho'][v] = list(CAST_TO[v])
    return out


# ---- pictures ----
BG = (112, 118, 104); RGB = {k: tuple(int(h[i:i + 2], 16) for i in (1, 3, 5)) for k, h in PAL.items()}
NAMES = dict(s='South', se='South-east', e='East', ne='North-east', n='North', nw='North-west', w='West', sw='South-west')   # spelled out and big: owner couldn't read the small letters (Dec 18)
def draw(im, f, cx, gy, box):
    for (x, y), c in f.items():
        if box[0] <= cx + x < box[2] and box[1] <= gy + y < box[3]: im.putpixel((cx + x, gy + y), RGB[c])


def board(get, k, views=ORDER, cw=46, ch=42, gy=36, cols=4, guide=False, label=True):
    """Cells of cw x ch game pixels, enlarged k times (nearest), the compass name in each corner."""
    im = Image.new('RGB', (cw * cols, ch * -(-len(views) // cols)), BG)
    for j, v in enumerate(views):
        x, y = j % cols * cw, j // cols * ch; draw(im, get(v), x + cw // 2, y + gy, (x, y, x + cw, y + ch))
        if guide:
            for r in (0, 6, 7, 14, 21, 23):
                for q in range(0, cw, 3): im.putpixel((x + q, y + gy + T + r), (255, 80, 200))
    im = im.resize((im.width * k, im.height * k), Image.NEAREST)
    if label:
        d = ImageDraw.Draw(im); d.fontmode = '1'; font = ImageFont.load_default(size=34)
        for j, v in enumerate(views): d.text((j % cols * cw * k + 8, j // cols * ch * k + 6), NAMES[v] if isinstance(v, str) and v in NAMES else '', fill=(240, 236, 220), font=font)
    return im


def clips(out):
    B = lambda get: board(get, 8)
    gif(out + '/ash-walk.gif', [B(lambda v: VIEWS[v]['walk'][i]) for i in range(12)], [170] * 12)
    F, D = [], []
    for i in range(4): F.append(B(lambda v: VIEWS[v]['idle'][i])); D.append(160)
    for k, t in zip(('wind', 'smear', 'hit', 'rec'), EATK): F.append(B(lambda v: BITES[v][k])); D.append(t * 1000)
    for i in range(8, 12): F.append(B(lambda v: VIEWS[v]['idle'][i])); D.append(160)
    gif(out + '/ash-attack.gif', F, D)
    F, D = [], []
    for i in range(3): F.append(B(lambda v: VIEWS[v]['idle'][i])); D.append(160)
    for i in range(4): F.append(B(lambda v: CASTS[v][0][i])); D.append(CAST_T * 250)
    for i in range(2): F.append(B(lambda v: CASTS[v][1][i])); D.append(REL_T[i] * 1000)
    for i in range(8, 12): F.append(B(lambda v: VIEWS[v]['idle'][i])); D.append(160)
    gif(out + '/ash-cast.gif', F, D)
    gif(out + '/ash-turn.gif', [board(lambda v: VIEWS[v]['idle'][(j * 6 + i) % 12], 12, [o], cols=1, cw=52, ch=44, gy=39) for j, o in enumerate(ORDER) for i in range(6)], [160] * 48)


if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    un = {(x - L.W // 2 - 4, y - L.GY): c for (x, y), c in L.frame('ashcaller', 5).items()}; assert un == VIEWS['s']['idle'][5], 'the front must stay the approved picture'
    board(lambda v: VIEWS[v]['stand'], 8, guide=True).save(out + '/turntable.png')
    strip = lambda name, fs, n, k=5: board(lambda q: fs(q[0])[q[1]], k, [(v, i) for v in ORDER for i in range(n)], cols=n * 2, label=False).save(out + '/' + name)
    strip('walk.png', lambda v: VIEWS[v]['walk'], 4); strip('attack.png', lambda v: list(BITES[v].values()), 4); strip('cast.png', lambda v: [CASTS[v][0][0], CASTS[v][0][3]] + CASTS[v][1], 4)
    used = {c for v in ORDER for f in VIEWS[v]['idle'] + VIEWS[v]['walk'] + list(BITES[v].values()) + CASTS[v][0] + CASTS[v][1] for c in f.values()}; assert used <= set(PAL), used - set(PAL)
    clips(out); export()
