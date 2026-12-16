"""Card P8b (Art 1, Dec 15): the Ranger's skills in 8 directions (Shoot itself is tools/player_dirs_ranger.py, same bodies).
Bow in the LEFT hand, the right one draws; arm.sk = with the bow, arm.ske = without one.
  ensnare    down on one knee, a long low draw with a teal cord on the arrow's tip; the arrow leaves at 0.13 s like Shoot.
             No bow: the last turn of the bola over his head, then his arm goes out after it (the bola leaves at the press)
  volley     bow steep up, three quick looses (js/anim.js arrowVolley flies the arrows: up off the bow, down on each tick).
             No bow: a deep underarm scoop that sends the handful of rocks up
  rapid      right hand back to the quiver, out with a fan of three arrows, then a set stance with them ready.
             No bow: a stone out of his belt, tossed up and caught
  mark       right arm straight at the enemy, two fingers out; the bow hangs low
  trap       bow on his back, one knee down, both hands press the trap into the ground
  disengage  a backward hop: leaning away, boots tucked up in front, arms out, a crouched landing (hop = seconds in the air)
  cs.salve   its cast bar: bow on his back, the right hand rubs salve along his left forearm (beats 1 and 2 = up and down it)
Run: python3 tools/player_dirs_sk_ranger.py <out.js>   (no path = the game's own file, after the owner's OK)"""
import copy, json, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from player_dirs_ranger import ORDER, SRC, ROOT, HEAD, NONE, DEG, AIM, STR, SHAFT, STEEL, turn, path, half, line
from player_dirs_skills import LEAN, LEG

SKIN, INK = '#d9a77c', '#0b0a0f'
TEAL, TEAL2 = '#9fd0d0', '#5f9ea0'
BOTH = {v: HEAD[v] + NONE[v] for v in ORDER}        # no arms: every beat here draws both
BACKV = ('n', 'ne', 'nw')
LS = {'s': (11, 8), 'se': (11, 8), 'sw': (10, 8), 'e': (9, 8), 'w': (6, 8), 'n': (3, 8), 'ne': (3, 8), 'nw': (3, 8)}     # left (bow) shoulder
RS = {'s': (3, 8), 'se': (4, 8), 'sw': (3, 8), 'e': (6, 8), 'w': (9, 8), 'n': (11, 8), 'ne': (11, 8), 'nw': (11, 8)}    # right
# the bow slung across his back: [x, y, angle, 1 in front]
SLUNG = {'s': [12, 7, 27, 0], 'se': [12, 7, 27, 0], 'sw': [11, 7, 27, 0], 'e': [2, 8, 180, 1], 'w': [12, 8, 0, 1], 'n': [5, 8, 333, 1], 'ne': [5, 8, 333, 1], 'nw': [5, 8, 333, 1]}

# ---------- legs drawn for a beat (rows 13-17): down on one knee, tucked up in the air ----------
fl = lambda rows: [r[::-1] for r in rows]
KNEE_E = ["...............", ".........kwwk..", ".........kkwk..", "..kOwwwkkkOOk..", "...kkkkk.kkkk.."]
KNEE_S = ["...............", "........kwwwk..", "....kkkkkwwwk..", "....kwwwkkOOk..", ".....kkk..kk..."]
KNEE_N = ["...............", "........kwwwk..", "....kkkkkwwwk..", "....kOOOkkwwk..", ".....kkk..kk..."]
KNEE = {'e': KNEE_E, 'w': fl(KNEE_E), 's': KNEE_S, 'se': KNEE_S, 'sw': fl(KNEE_S), 'n': KNEE_N, 'ne': KNEE_N, 'nw': fl(KNEE_N)}
NO = '.' * 15
TUCK_E = ["......kwwwwkk..", "......kkwwwOk..", "........kkOOk..", "..........kk...", NO]
TUCK_S = ["....kwwkwwk....", "....kOOkOOk....", ".....kk.kk.....", NO, NO]
TUCK = {'e': TUCK_E, 'w': fl(TUCK_E), 's': TUCK_S, 'se': TUCK_S, 'sw': TUCK_S, 'n': TUCK_S, 'ne': TUCK_S, 'nw': TUCK_S}


def off(pts, s): return [[x + s[0], y + s[1]] + list(r) for x, y, *r in pts]


def beat(v, left, right, deg=None, s=(0, 0), l=0, f=None, f2=None, x=(), lg=None, **k):
    """left / right: each arm's way from shoulder to fist, in his standing pose (s shifts everything). f / f2: that arm in
    front (default: from the front yes, from behind no; side-on the near arm)."""
    f = (0 if v in BACKV else 1) if f is None else f; f2 = (0 if v in BACKV or v == 'w' else 1) if f2 is None else f2
    b = {'a': off(path(left), s), 'f': f, 'a2': off(path(right), s), 'f2': f2, 's': list(s), 'l': l}
    if deg is not None: b['d'] = deg
    if not f: b['h'] = 1
    if not f2: b['h2'] = 1
    if x: b['x'] = off(x, s)
    if lg: b['lg'] = lg; b['l'] = 3
    if 'w' in k: w = k.pop('w'); b['w'] = [w[0] + s[0], w[1] + s[1], w[2], w[3]]
    b.update(k); return b


def solid(v, rows=13): return {(x, y) for y, r in enumerate(BOTH[v][:rows]) for x, c in enumerate(r) if c != '.'}


def pull(v, fist, deg, hand, over=3, tip=STEEL, behind=False, cord=None):
    """The bent string to his hand and the arrow from the hand through the fist. Never over his head; behind = hidden by his body too."""
    at = lambda q: (fist[0] + turn([q], deg)[0][0], fist[1] + turn([q], deg)[0][1]); top, bot = at((-2, -6)), at((-2, 3)); hide = solid(v, 13 if behind else 6); P = {}
    for q in line(top, hand) + line(hand, bot): P[q] = STR
    dx, dy = fist[0] - hand[0], fist[1] - hand[1]; n = max(abs(dx), abs(dy)); end = (round(hand[0] + dx * (n + over) / n), round(hand[1] + dy * (n + over) / n)); A = line(hand, end)
    for i, q in enumerate(A[1:]): P[q] = tip if i >= len(A) - 3 else SHAFT
    if cord:     # a cord wound behind the head, its ends loose
        P[A[-4]] = cord
        ux, uy = A[-1][0] - A[-2][0], A[-1][1] - A[-2][1]
        for k in (1, -1): P[(A[-3][0] - uy * k, A[-3][1] + ux * k)] = cord
    P[tuple(hand)] = STR
    return [[x, y, c] for (x, y), c in P.items() if (x, y) not in hide]


# ---------- Ensnaring Shot: the same arms as Shoot, the string a pixel or two further back, down on one knee ----------
# bow arm, bow angle, string hand, right arm on the string, right hand after the loose
LOW = {'e': ([(10, 8), (14, 7)], 0, (6, 7), [(4, 8), (5, 8), (6, 7)], [(5, 8), (2, 6)]),
       'se': ([(11, 8), (14, 10)], 45, (7, 6), [(4, 8), (5, 8), (7, 6)], [(4, 8), (1, 5)]),
       's': ([(11, 8), (8, 12)], 108, (6, 7), [(3, 8), (5, 8), (6, 7)], [(3, 8), (0, 6)]),
       'sw': ([(9, 8), (1, 10)], 135, (7, 6), [(11, 8), (9, 8), (7, 6)], [(11, 8), (13, 5)]),
       'w': ([(6, 8), (0, 7)], 180, (8, 7), [(8, 7)], [(10, 8), (13, 6)]),
       'nw': ([(3, 8), (0, 4)], 225, (5, 8), [(11, 8), (13, 8), (12, 7)], [(11, 8), (14, 5)]),
       'n': ([(2, 7), (2, 4), (7, -1)], 270, (7, 6), [(11, 8), (13, 8), (12, 7)], [(11, 8), (14, 6)]),
       'ne': ([(9, 8), (14, 3)], 315, (9, 7), [(11, 8), (13, 9), (11, 10)], [(11, 8), (14, 10)])}


def ensnare():
    o = {}
    for v in ORDER:
        bow, deg, hand, dr, rel = LOW[v]; s = (-LEAN[v][0], 3); bk = v in BACKV; fr = dict(f=0 if bk else 1, lg=KNEE[v]); r2 = {} if v != 'ne' else {'f2': 1}
        o[v] = {'top': BOTH[v], 'top2': BOTH[v], 'b': [
            beat(v, bow, dr, deg, s, x=pull(v, bow[-1], deg, hand, 3, TEAL, bk, TEAL2), ns=1, **fr, **r2),
            beat(v, bow, rel, deg, s, **dict(fr, f2=0)),
            beat(v, bow, rel, deg, (0, 3), **dict(fr, f2=0)),
            beat(v, *REST[v], deg=CARRY[v], s=(0, 1), f=0 if bk else 1)]}
    return {'T': [0.13, 0.09, 0.2, 0.09], 'arm': 'H', 'low': 3, 'v': o}


# both arms hanging, the bow carried as he stands
REST = {'s': ([(11, 8), (12, 10)], [(3, 8), (2, 10)]), 'se': ([(12, 8), (13, 10)], [(4, 8), (3, 10)]), 'sw': ([(11, 8), (11, 10)], [(3, 8), (2, 10)]),
        'e': ([(10, 8), (13, 10)], [(6, 8), (6, 10)]), 'w': ([(6, 8), (2, 10)], [(10, 8), (11, 10)]), 'n': ([(3, 8), (2, 10)], [(11, 8), (12, 10)]),
        'ne': ([(3, 8), (2, 10)], [(11, 8), (12, 10)]), 'nw': ([(3, 8), (2, 10)], [(11, 8), (12, 10)])}
CARRY = {'s': 27, 'se': 27, 'sw': 207, 'e': 27, 'w': 153, 'n': 207, 'ne': 333, 'nw': 207}

# ---------- the bola: right hand up in the middle of the last turn, then flung out after it, then low ----------
FLING = {'e': ([(6, 8), (4, 5), (4, 1)], [(7, 8), (13, 6)], [(8, 8), (12, 11)]), 'se': ([(4, 8), (2, 5), (2, 1)], [(5, 8), (12, 11)], [(5, 8), (9, 13)]),
         's': ([(3, 8), (1, 5), (2, 1)], [(4, 8), (5, 13)], [(4, 8), (8, 12)]), 'sw': ([(3, 8), (1, 5), (2, 1)], [(4, 8), (-1, 10)], [(4, 8), (3, 13)]),
         'w': ([(9, 8), (11, 5), (10, 1)], [(5, 8), (-1, 7)], [(5, 8), (1, 11)]), 'nw': ([(11, 8), (13, 5), (12, 1)], [(10, 7), (5, 2), (1, 1)], [(4, 8), (0, 6)]),
         'n': ([(11, 8), (13, 5), (12, 1)], [(11, 8), (12, 4), (10, -1)], [(11, 8), (13, 4)]), 'ne': ([(11, 8), (13, 5), (12, 1)], [(11, 8), (15, 3)], [(11, 8), (15, 8)])}
LEFT_OUT = {'s': [(11, 8), (13, 9)], 'se': [(11, 8), (14, 8)], 'sw': [(10, 8), (12, 10)], 'e': [(9, 8), (12, 8)], 'w': [(6, 8), (3, 8)], 'n': [(3, 8), (1, 9)], 'ne': [(3, 8), (1, 9)], 'nw': [(3, 8), (0, 7)]}


def ring(c, rx=7, ry=2):
    """The blur of a cord going round over his head: most of a flat ring, fading toward its tail."""
    import math
    P = {}
    for i in range(60):
        a = math.radians(200 - i * 5); P.setdefault((round(c[0] + math.cos(a) * rx), round(c[1] + math.sin(a) * ry)), '#c8b07a' if i < 38 else '#8f7c54')
    return [[x, y, q] for (x, y), q in P.items()]


def bola():
    o = {}
    for v in ORDER:
        up, out, aft = FLING[v]; L = LEAN[v]; h = up[-1]
        o[v] = {'top': BOTH[v], 'top2': BOTH[v], 'b': [
            beat(v, LEFT_OUT[v], up, None, (-L[0], 0), x=ring((h[0], h[1] - 3)), f2=0 if v in BACKV + ('w',) else 1),
            beat(v, REST[v][0], out, None, L, LEG[v]), beat(v, REST[v][0], aft, None, L, LEG[v])]}
    return {'T': [0.1, 0.12, 0.16], 'arm': 'H', 'v': o}


# ---------- Volley: bow arm up, angle, string hand, right arm ----------
SKY = {'e': ([(9, 8), (12, 6), (15, 1)], 315, (11, 7), [(6, 8), (9, 8), (11, 7)]), 'se': ([(11, 8), (14, 6), (16, 0)], 297, (13, 7), [(4, 8), (11, 8), (13, 7)]),
       's': ([(11, 8), (14, 6), (14, -1)], 270, (14, 7), [(3, 8), (11, 9), (14, 7)]), 'sw': ([(9, 8), (2, 7), (-2, 0)], 243, (1, 7), [(3, 8), (1, 7)]),
       'w': ([(5, 8), (2, 6), (-1, 1)], 225, (3, 7), [(9, 8), (5, 8), (3, 7)]), 'nw': ([(3, 8), (1, 4), (3, -1)], 252, (5, 6), [(11, 8), (13, 7), (11, 6)]),
       'n': ([(3, 8), (1, 4), (6, -2)], 270, (6, 6), [(11, 8), (13, 7), (11, 5)]), 'ne': ([(4, 7), (8, 2), (11, -1)], 288, (9, 6), [(11, 8), (13, 8), (12, 6)])}


def volley():
    o = {}
    for v in ORDER:
        bow, deg, hand, dr = SKY[v]; bk = v in BACKV; L = LEAN[v]; s = (-L[0], 1); lg = LEG[v]; x = pull(v, bow[-1], deg, hand, 3, behind=bk); rel = [RS[v], (RS[v][0] + (2 if RS[v][0] > 7 else -2), 10)]
        if v == 'w': rel = [(9, 8), (12, 9)]
        dr_ = beat(v, bow, dr, deg, s, lg, x=x, ns=1, f=0 if bk else 1, f2=0 if bk else 1); dr_['h'] = 1 if not dr_['f'] else 0
        ls_ = beat(v, bow, rel, deg, (s[0], 0), lg, f=dr_['f'], f2=0)
        o[v] = {'top': BOTH[v], 'top2': BOTH[v], 'up': [bow[-1][0] - 7 + s[0], bow[-1][1] - 18], 'b': [dr_, ls_, dr_, ls_, dr_, ls_, beat(v, *REST[v], deg=CARRY[v], f=0 if bk else 1)]}
    return {'T': [0.13, 0.06, 0.09, 0.06, 0.09, 0.1, 0.1], 'arm': 'H', 'v': o}


# the scoop: right hand low behind him with the handful, swung up toward them, high
SCOOP = {'e': ([(6, 8), (3, 12)], [(7, 8), (13, 6)], [(7, 8), (12, 2)]), 'se': ([(4, 8), (1, 12)], [(5, 8), (12, 10)], [(5, 8), (13, 4)]),
         's': ([(3, 8), (1, 12)], [(4, 8), (5, 13)], [(3, 8), (1, 4), (3, 1)]), 'sw': ([(3, 8), (5, 13)], [(3, 8), (-1, 10)], [(3, 8), (-1, 4)]),
         'w': ([(9, 8), (12, 12)], [(5, 8), (-1, 6)], [(5, 8), (1, 2)]), 'nw': ([(11, 8), (14, 12)], [(11, 8), (13, 5), (11, 1)], [(10, 7), (5, 1), (1, -1)]),
         'n': ([(11, 8), (14, 12)], [(11, 8), (13, 4)], [(11, 8), (12, 3), (10, -2)]), 'ne': ([(11, 8), (10, 13)], [(11, 8), (15, 5)], [(11, 8), (15, 1)])}


def stones(p, n=3):
    c = ['#a8a6b0', '#7a7882', '#a8a6b0', '#7a7882']; q = [(-1, 0), (1, 0), (0, -1), (1, -1)][:n]; S = {(p[0] + i, p[1] + j) for i, j in q}
    ink = {(x + i, y + j) for x, y in S for i, j in ((1, 0), (-1, 0), (0, -1))} - S - {tuple(p)}
    return [[x, y, '#14121a'] for x, y in ink] + [[p[0] + i, p[1] + j, c[k]] for k, (i, j) in enumerate(q)]


def scoop():
    o = {}
    for v in ORDER:
        lo, mid, hi = SCOOP[v]; L = LEAN[v]
        o[v] = {'top': BOTH[v], 'top2': BOTH[v], 'b': [
            beat(v, LEFT_OUT[v], lo, None, (-L[0], 3), x=stones(lo[-1]), lg=KNEE[v]), beat(v, LEFT_OUT[v], mid, None, (L[0], 1), LEG[v], x=stones(mid[-1], 2)),
            beat(v, REST[v][0], hi, None, (L[0], 0), LEG[v]), beat(v, *REST[v])]}
    return {'T': [0.07, 0.08, 0.18, 0.07], 'arm': 'H', 'v': o}


# ---------- Rapid Fire: hand back to the quiver, a fan of arrows out to the side, the bow raised with them ready ----------
TO_QUIVER = {'e': [(6, 8), (3, 6), (3, 4)], 'se': [(4, 8), (1, 6), (2, 4)], 's': [(3, 8), (0, 6), (2, 4)], 'sw': [(3, 8), (0, 6), (2, 4)],
             'w': [(9, 8), (12, 6), (11, 4)], 'nw': [(11, 8), (13, 6), (12, 4)], 'n': [(11, 8), (13, 6), (12, 4)], 'ne': [(11, 8), (14, 6), (12, 4)]}
FAN = {'e': [(6, 8), (2, 7)], 'se': [(4, 8), (0, 6)], 's': [(3, 8), (-1, 6)], 'sw': [(3, 8), (-1, 6)], 'w': [(9, 8), (13, 7)], 'nw': [(11, 8), (15, 6)], 'n': [(11, 8), (15, 6)], 'ne': [(11, 8), (15, 6)]}
READY = {'s': [(11, 8), (14, 8)], 'se': [(11, 8), (15, 8)], 'sw': [(10, 8), (14, 8)], 'e': [(9, 8), (14, 8)], 'w': [(6, 8), (0, 8)], 'n': [(3, 8), (0, 8)], 'ne': [(3, 8), (0, 8)], 'nw': [(3, 8), (0, 8)]}
READY_D = {'s': 0, 'se': 0, 'sw': 0, 'e': 0, 'w': 180, 'n': 180, 'ne': 180, 'nw': 180}


def arrows(v, p):
    """Three arrows fanned out of his fist: steel up, feathers below."""
    P = {}
    for k in (-1, 0, 1):
        sh = line((p[0], p[1]), (p[0] + 3 * k, p[1] - (6 if not k else 5)))[1:]
        for i, q in enumerate(sh): P[q] = STEEL if i == len(sh) - 1 else SHAFT
        P[(p[0] - k, p[1] + 1)] = SHAFT; P[(p[0] - 2 * k, p[1] + 2)] = STR
    head = solid(v, 6); ink = {(x + i, y + j) for x, y in P for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1))} - set(P) - {tuple(p)}; body = solid(v)
    return [[x, y, INK] for x, y in sorted(ink - body)] + [[x, y, c] for (x, y), c in P.items() if (x, y) not in head]


def rapid(bow=True):
    o = {}
    for v in ORDER:
        bk = v in BACKV; f = 0 if bk else 1; r = REST[v]; q = TO_QUIVER[v]; fan = FAN[v]; wide = 1
        if bow:
            hold = [RS[v], (RS[v][0] + (1 if RS[v][0] > 7 else -1), 9), (RS[v][0] + (3 if RS[v][0] > 7 else -3), 8)]
            B = [beat(v, r[0], q, CARRY[v], f=f, f2=1 if bk or v != 'w' else 0), beat(v, r[0], fan, CARRY[v], (0, -1), f=f, f2=1 if v != 'w' else 0, x=arrows(v, fan[-1])),
                 beat(v, READY[v], hold, READY_D[v], (0, 1), wide, f=f, f2=1 if v != 'w' else 0, x=arrows(v, hold[-1])), beat(v, READY[v], hold, READY_D[v], (0, 0), wide, f=f, f2=1 if v != 'w' else 0, x=arrows(v, hold[-1]))]
        else:
            sd = 1 if RS[v][0] > 7 else -1; p = (RS[v][0] + (4 if v == 'e' else 3) * sd, 8); a = [RS[v], (RS[v][0] + sd, 9), p]; belt = [RS[v], (RS[v][0] + sd, 9), (RS[v][0], 11)]
            up = lambda h: [[p[0] + i, p[1] - h + j, c] for i, j, c in ((0, 0, '#7a7882'), (0, -1, '#a8a6b0'), (1, 0, '#7a7882'), (1, -1, '#7a7882'), (-1, 0, '#14121a'), (-1, -1, '#14121a'), (2, 0, '#14121a'), (2, -1, '#14121a'), (0, -2, '#14121a'), (1, -2, '#14121a'), (0, 1, '#14121a'), (1, 1, '#14121a'))]
            k = dict(f=f, f2=0 if v == 'w' else 1); hi = [RS[v], (RS[v][0] + 2 * sd, 7), (p[0], 4)]
            B = [beat(v, r[0], belt, **k), beat(v, r[0], a, x=up(6), **k), beat(v, r[0], a, (0, 0), x=up(2), **k) if 0 else beat(v, LEFT_OUT[v], a, None, (0, 0), wide, x=up(3), **k), beat(v, LEFT_OUT[v], hi, None, (0, 1), wide, **k)]
        o[v] = {'top': BOTH[v], 'top2': BOTH[v], 'b': B}
    return {'T': [0.16, 0.18, 0.08, 0.22], 'free': 1, 'arm': 'H', 'v': o}


# ---------- Hunter's Mark: hand at his brow, then straight at them, two fingers past the fist ----------
BROW = {'e': [(6, 8), (9, 7)], 'se': [(4, 8), (2, 7), (3, 5)], 's': [(3, 8), (1, 7), (2, 5)], 'sw': [(3, 8), (1, 7), (2, 5)], 'w': [(9, 8), (6, 7)], 'nw': [(11, 8), (13, 7), (12, 5)], 'n': [(11, 8), (13, 7), (12, 5)], 'ne': [(11, 8), (13, 7), (12, 5)]}
POINT = {'e': ([(7, 8), (12, 7)], [(13, 7), (14, 7)]), 'se': ([(5, 8), (10, 11)], [(11, 12), (12, 13), (13, 14)]), 's': ([(3, 8), (1, 9), (1, 12)], [(1, 13), (1, 14)]), 'sw': ([(4, 8), (-1, 11)], [(-2, 12), (-3, 13)]),
         'w': ([(6, 7), (1, 7)], [(0, 7), (-1, 7)]), 'nw': ([(7, 7), (3, 6), (1, 4)], [(0, 3), (-1, 2)]), 'n': ([(11, 8), (13, 7), (13, 3)], [(13, 2), (13, 1)]), 'ne': ([(11, 8), (14, 4)], [(15, 3), (16, 2)])}


# the bow held low and out of the way of the pointing arm: bow arm, angle, in front
ASIDE = {v: (REST[v][0], CARRY[v], 0 if v in BACKV else 1) for v in ORDER}
ASIDE.update({'e': ([(8, 8), (9, 11)], 108, 0), 'se': ([(12, 8), (14, 6)], 18, 0), 's': ([(11, 8), (13, 10)], 18, 1), 'w': ([(6, 8), (5, 11)], 252, 1)})


def mark():
    o = {}
    for v in ORDER:
        bk = v in BACKV; L = LEAN[v]; arm, fing = POINT[v]; s = (L[0], 0); f = 0 if bk else 1; f2 = 0 if v in ('n', 'nw', 'w') else 1
        pt = lambda: dict(q for q in beat(v, ASIDE[v][0], arm, ASIDE[v][1], s, LEG[v], f=ASIDE[v][2], f2=f2).items())
        b = pt(); ink = set(); F = [(x + s[0], y + s[1]) for x, y in fing]; own = {tuple(p) for p in b['a2']}
        for x, y in F:
            for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                if (x + i, y + j) not in F and (x + i, y + j) not in own: ink.add((x + i, y + j))
        b['x'] = [[x, y, '#0b0a0f'] for x, y in sorted(ink)] + [[x, y, '#f0c99a'] for x, y in F]
        o[v] = {'top': BOTH[v], 'top2': BOTH[v], 'b': [beat(v, ASIDE[v][0], BROW[v], ASIDE[v][1], f=ASIDE[v][2], f2=0 if v == 'w' or bk else 1), b, beat(v, *REST[v], deg=CARRY[v], f=f)]}
    return {'T': [0.11, 0.34, 0.08], 'arm': 'H', 'v': o}


# ---------- Spike Trap: both hands to the ground in front of his knee ----------
SET = {'e': ([(9, 8), (12, 12)], [(6, 8), (10, 12)]), 'se': ([(11, 8), (10, 12)], [(4, 8), (7, 12)]), 's': ([(11, 8), (8, 12)], [(3, 8), (6, 12)]), 'sw': ([(10, 8), (7, 12)], [(3, 8), (4, 12)]),
       'w': ([(5, 8), (2, 12)], [(8, 8), (4, 12)]), 'n': ([(3, 8), (2, 11)], [(11, 8), (12, 11)]), 'ne': ([(3, 8), (3, 11)], [(11, 8), (14, 11)]), 'nw': ([(3, 8), (0, 11)], [(11, 8), (11, 11)])}


def trap():
    o = {}
    for v in ORDER:
        a, b = SET[v]; k = dict(w=SLUNG[v]); L = LEAN[v]; up = lambda p: [p[0], (p[-1][0], p[-1][1] - 2)]
        o[v] = {'top': BOTH[v], 'top2': BOTH[v], 'b': [beat(v, up(a), up(b), None, (0, 2), **k), beat(v, a, b, None, (L[0], 3), lg=KNEE[v], **k), beat(v, a, b, None, (L[0], 4), lg=KNEE[v], **k),
                                                       beat(v, up(a), up(b), None, (L[0], 3), lg=KNEE[v], **k), beat(v, *REST[v], s=(0, 1), **k)]}
    return {'T': [0.08, 0.1, 0.16, 0.14, 0.08], 'free': 1, 'arm': 'H', 'v': o}


# ---------- Disengage: (bow arm, bow angle, right arm) thrown wide while he is in the air ----------
WIDE = {'e': ([(9, 8), (14, 6)], 27, [(6, 8), (2, 5)]), 'se': ([(11, 8), (15, 6)], 27, [(4, 8), (-1, 6)]), 's': ([(11, 8), (15, 6)], 27, [(3, 8), (-1, 6)]), 'sw': ([(10, 8), (15, 6)], 27, [(3, 8), (-1, 6)]),
        'w': ([(6, 8), (0, 6)], 153, [(9, 8), (13, 5)]), 'n': ([(3, 8), (-1, 6)], 333, [(11, 8), (15, 6)]), 'ne': ([(3, 8), (-1, 6)], 333, [(11, 8), (15, 6)]), 'nw': ([(3, 8), (-1, 6)], 333, [(11, 8), (15, 6)])}


def disengage():
    o = {}
    for v in ORDER:
        bow, deg, r = WIDE[v]; L = LEAN[v]; f = 0 if v in BACKV else 1; air = lambda n, y: beat(v, bow, r, deg, (-L[0] * n, y), f=f, lg=TUCK[v]); land = KNEE[v]
        o[v] = {'top': BOTH[v], 'top2': BOTH[v], 'b': [beat(v, *REST[v], deg=CARRY[v], s=(L[0], 2), f=f), air(1, 0), air(2, 0), air(2, 0), beat(v, bow, r, deg, (-L[0], 2), LEG[v], f=f), beat(v, *REST[v], deg=CARRY[v], f=f)]}
    return {'T': [0.05, 0.07, 0.09, 0.07, 0.14, 0.06], 'hop': 0.28, 'arm': 'H', 'v': o}


# ---------- Salve: sleeve rolled up, left forearm across his chest, the right hand going up and down it ----------
# left forearm (the last run of it bare skin), the two places the rubbing hand goes
FORE = {'s': [(11, 8), (11, 10), (5, 10)], 'se': [(11, 8), (12, 10), (6, 10)], 'sw': [(10, 8), (10, 10), (4, 10)], 'e': [(9, 8), (9, 9), (14, 9)], 'w': [(6, 8), (5, 9), (0, 9)],
        'n': [(3, 8), (1, 9), (2, 10)], 'ne': [(3, 8), (1, 9), (2, 10)], 'nw': [(3, 8), (0, 8), (-2, 8)]}
RUB = {'s': [(6, 9), (9, 9)], 'se': [(7, 9), (10, 9)], 'sw': [(5, 9), (8, 9)], 'e': [(13, 8), (10, 8)], 'w': [(1, 8), (4, 8)], 'n': [(13, 10), (13, 8)], 'ne': [(14, 9), (13, 8)], 'nw': [(-1, 7), (1, 7)]}


def salve():
    o = {}
    for v in ORDER:
        bk = v in BACKV; R = RS[v]; F = [tuple(p) for p in path(FORE[v])]; bare = F[-5:-1] if v not in ('n', 'ne') else F[-2:-1]

        def rub(p, hot=True):
            way = [(5, 7), (3, 7), p] if v == 'nw' else [R, p] if bk else [R, (R[0] + (2 if v == 'w' else -1), 9) if v not in 'ew' else (R[0], 8), (p[0], p[1])]
            q = beat(v, way, FORE[v], None, f=0 if bk or v == 'w' else 1, f2=0 if bk else 1, w=SLUNG[v])   # his right hand is arm a here: the spell's light sits on it
            X = {t: SKIN for t in bare}
            if not bk: X.update({(x, 11 if v not in 'ew' else 10): INK for x, y in F[-5:] if v not in 'ew'})
            if hot: X.update({(p[0] + i, p[1] + (0 if v in ('n', 'ne') else 1)): c for i, c in ((-1, '#4fb878'), (1, '#7dffa6'))})
            X[p] = '#f0c99a'; q['x'] = [[x, y, c] for (x, y), c in X.items()]
            return q
        lo, hi = rub(RUB[v][0]), rub(RUB[v][1]); st = rub(RUB[v][0], False)
        o[v] = {'top': BOTH[v], 'top2': BOTH[v], 'b': [st, lo, hi, lo, hi, hi, lo, hi, hi, st]}
    return {'arm': 'H', 'v': o}


def build(D, O):
    d = copy.deepcopy(D['ranger']); A = d['arm']
    A['sk'] = {'ensnare': ensnare(), 'volley': volley(), 'rapid': rapid(), 'mark': mark(), 'trap': trap(), 'disengage': disengage()}
    A['ske'] = {'ensnare': bola(), 'volley': scoop(), 'rapid': rapid(False)}     # the rest read the same with empty hands
    A['cs'] = {'salve': salve()}
    for m in list(A['sk'].values()) + list(A['ske'].values()) + list(A['cs'].values()):
        for v in ORDER:
            t = m['v'][v]; assert len(t['top']) == 13 and all(len(r) == 15 for r in t['top']), v
            assert len(t['b']) == len(m.get('T', range(10)))
            for b in t['b']:
                if 'lg' in b: assert len(b['lg']) == 5 and all(len(r) == 15 for r in b['lg']), (v, b['lg'])
                for k in ('a', 'a2'): b[k] = [list(p) for p in b[k]]
    return d


def main(out):
    head, body = open(SRC).read().split('const PLAYER_DIRS=', 1); D = json.loads(body.rstrip().rstrip(';'))
    O = json.loads(subprocess.check_output(['node', '-e', "const s=require('fs').readFileSync(process.argv[1],'utf8').replace(/^const /gm,'global.');(0,eval)(s);process.stdout.write(JSON.stringify(OFFHAND_LOOKS))",
                                            os.path.join(ROOT, 'js/data/offhands.js')]))
    D['ranger'] = build(D, O)
    if 'player_dirs_sk_ranger' not in head: head = head.rstrip() + '\n// ranger skills and Salve: tools/player_dirs_sk_ranger.py (after tools/player_dirs_ranger.py).\n'
    open(out, 'w').write(head + 'const PLAYER_DIRS=' + json.dumps(D, separators=(',', ':')) + ';\n'); print('wrote', out, os.path.getsize(out) // 1024, 'KB')


if __name__ == '__main__': main(sys.argv[1] if len(sys.argv) > 1 else SRC)
