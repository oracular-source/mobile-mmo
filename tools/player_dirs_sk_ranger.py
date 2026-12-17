"""Card P8b (Art 1, Dec 15): the Ranger's skills in 8 directions (Shoot itself is tools/player_dirs_ranger.py, same bodies).
Bow in the LEFT hand, the right one draws; arm.sk = with the bow, arm.ske = without one.
  ensnare    down on one knee, a long low draw with a teal cord on the arrow's tip; the arrow leaves at 0.13 s like Shoot.
             No bow: down on the knee too, the arm drawn back with a stone, one hard throw (it leaves his hand at rel = 0.2 s)
  volley     bow steep up, three quick looses (js/anim.js arrowVolley flies the arrows: up off the bow, down on each tick).
             No bow: knees bent, arm wound far back and low, then the whole body goes up after the handful (rel = 0.2 s)
  rapid      right hand back to the quiver, out with a fan of three arrows, then a set stance with them ready.
             No bow: a stone out of his belt, tossed up and caught
  mark       one straight arm at the enemy, one finger out, held; the bow hangs low in the other hand
  trap       bow on his back, one knee down, both hands press the trap into the ground
  disengage  a backward hop: leaning away, boots tucked up in front, arms out, a crouched landing (hop = seconds in the air)
  cs.salve   its cast bar: down on one knee, bow on his back, a hand pressed to the far shoulder and held there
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

# ---------- a body that stays in one piece (owner, Dec 16: the torso broke off the legs, the shirt broke up) ----------
def lean(v, dx=0, bow=0):
    """His upper body leaning from the hips: only the head and collar (rows 0-6) move, the shirt, belt and hem stay over the legs.
    The hem's splits are closed: on a moving body they read as broken pixels. bow: the head dips a pixel too."""
    mv = lambda r: ('.' * dx + r)[:15] if dx >= 0 else r[-dx:] + '.' * -dx
    R = BOTH[v]; hem = R[12]; i, j = hem.index('k'), hem.rindex('k'); up = [mv(r) for r in R[:7]]
    if bow: up = ['.' * 15] + up[:6]
    return up + R[7:12] + [hem[:i + 1] + hem[i + 1:j].replace('k', 'n') + hem[j:]]


def whole(m, legs):
    """A body lowered a pixel or two on ordinary legs goes over them, not behind: else its hem sticks out at both sides."""
    for v in ORDER:
        for b in m['v'][v]['b']:
            if b['s'][1] > 0 and 'lg' not in b: b['lg'] = legs[v]['sab'[b['l']]][13:]; b['l'] = 3
    return m


# ---------- bare-handed throws (owner, Dec 16: no bola, one clear throw from the knee; a bigger throw for the handful) ----------
SHADE = '#1b1c14'


def bold(b, v, s, pts, pad=(), shade=True, skin=1, arm='a2'):
    """Give a beat's right arm some weight: the sleeve two pixels thick, the fist more than one pixel (skin = how many of the last
    ones are bare, pad = extra fist pixels), and a dark line under it where it crosses his legs, with shade='chest' his shirt too (the outline
    only falls on empty pixels, so there a sleeve would vanish)."""
    q = [tuple(t) for t in path(pts)]; bare = set(q[-skin:]) | {tuple(t) for t in pad}; P = {}
    for (x, y), (u, w) in zip(q, q[1:] + q[-1:]):
        if (x, y) in bare: continue
        flat = abs(q[-1][0] - q[0][0]) >= abs(q[-1][1] - q[0][1]); t = (x, y + 1) if flat else (x + (1 if v not in ('s', 'sw', 'w') else -1), y)
        if t not in q and t not in bare: P[t] = '+'
    for t in bare - {q[-1]}: P[t] = 'S'
    b[arm] = off(q, s); b['p' + arm[1:]] = off([[x, y, c] for (x, y), c in P.items()], s)
    if shade:
        A = set(q) | set(P); B = solid(v, 13) | {(x, y) for y in range(13, 18) for x in range(4, 11)}
        ring = {(x + i, y + j) for x, y in A for i, j in ((0, 1), (1, 0), (-1, 0)) if y >= 8 or j} - A
        b['x'] = off([[x, y, SHADE] for x, y in sorted(ring) if (x, y) in B and (x, y) != q[0] and (y > 12 or shade == 'chest' and y > 8)], s) + b.get('x', [])
    return b


def rock(p):
    """One stone in his hand, the same 2x2 as the one that flies (js/anim.js rockDraw)."""
    S = [(p[0], p[1]), (p[0] + 1, p[1]), (p[0], p[1] + 1), (p[0] + 1, p[1] + 1)]
    ink = {(x + i, y + j) for x, y in S for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1))} - set(S)
    return [[x, y, INK] for x, y in sorted(ink)] + [[x, y, '#d0ced8' if k == 0 else '#8e8c98'] for k, (x, y) in enumerate(S)]


def hand(v, s, p): return [p[0] - 7 + s[0], p[1] - 17 + s[1]]      # where a thrown thing leaves, from his feet


LEFT_OUT = {'s': [(11, 8), (13, 9)], 'se': [(11, 8), (14, 8)], 'sw': [(10, 8), (12, 10)], 'e': [(9, 8), (12, 8)], 'w': [(6, 8), (3, 8)], 'n': [(3, 8), (1, 9)], 'ne': [(3, 8), (1, 9)], 'nw': [(3, 8), (0, 7)]}
# per view: the left arm aimed at them, the right drawn right back with the stone (its top-left pixel), flung out, then past his knee
KNEEL = {'e': ([(9, 8), (14, 7)], [(6, 8), (1, 6)], (-1, 4), [(7, 8), (14, 6)], [(8, 8), (13, 11)]),
         'se': ([(11, 8), (15, 10)], [(4, 8), (0, 5)], (-2, 3), [(6, 8), (14, 10)], [(6, 8), (11, 12)]),
         's': ([(11, 8), (12, 12)], [(3, 8), (-1, 5)], (-3, 3), [(3, 8), (0, 11)], [(3, 8), (1, 12)]),
         'sw': ([(10, 8), (13, 10)], [(3, 8), (1, 6), (1, 2)], (1, 0), [(3, 8), (-2, 10)], [(3, 8), (1, 13)]),
         'w': ([(6, 8), (0, 7)], [(9, 8), (14, 6)], (14, 4), [(5, 8), (-1, 6)], [(5, 8), (0, 11)]),
         'nw': ([(3, 8), (-1, 5)], [(11, 8), (16, 9)], (16, 9), [(10, 8), (3, 5), (0, 2)], [(4, 8), (-1, 6)]),
         'n': ([(3, 8), (1, 4)], [(11, 8), (15, 10)], (15, 10), [(11, 8), (12, 4), (10, -1)], [(11, 8), (13, 4)]),
         'ne': ([(3, 8), (0, 8)], [(11, 8), (14, 12)], (14, 12), [(11, 8), (16, 3)], [(11, 8), (16, 8)])}


# the fist's extra pixels: holding the stone, open as it leaves, after
KPAD = {'e': ([(0, 6)], [(14, 7), (13, 7)], [(12, 11)]), 'se': ([(0, 6)], [(13, 10), (14, 11)], [(10, 12)]), 's': ([(-1, 6)], [(0, 12), (1, 11), (1, 12)], [(2, 12)]),
        'sw': ([(0, 2)], [(-1, 10), (-2, 11)], [(2, 13)]), 'w': ([(14, 7)], [(-1, 7), (0, 7)], [(1, 11)]), 'nw': ([(15, 9)], [(1, 2)], [(-1, 7)]),
        'n': ([(15, 11)], [(10, 0), (11, -1)], [(12, 4)]), 'ne': ([(13, 12)], [(15, 3)], [(15, 8)])}


def kneel():
    """Down on one knee, the arm drawn back, one flat hard throw. The stone leaves as the arm snaps through (rel)."""
    o = {}
    for v in ORDER:
        lead, back, st, out, aft = KNEEL[v]; L = LEAN[v]; bk = v in BACKV; lg = KNEE[v]; w = (0, 2); a = b = (0, 3); ba, fo_ = lean(v, -L[0]), lean(v, L[0]); fw = 0 if v == 'w' else 1; fo = 0 if bk else 1; pd = KPAD[v]
        o[v] = {'top': BOTH[v], 'top2': BOTH[v], 'out': hand(v, b, out[-1]), 'b': [
            bold(beat(v, REST[v][0], back, None, w, x=rock(st), f2=fw, lg=CROUCH, tp=ba), v, w, back, pd[0], False),
            bold(beat(v, lead, back, None, a, x=rock(st), f2=fw, lg=lg, tp=ba), v, a, back, pd[0], False),
            bold(beat(v, REST[v][0], out, None, b, f2=fo, lg=lg, tp=fo_), v, b, out, pd[1], fo),
            bold(beat(v, REST[v][0], aft, None, b, f2=fo, lg=lg, tp=fo_), v, b, aft, pd[2], fo),
            beat(v, *REST[v], s=(0, 1), tp=lean(v))]}
    return {'T': [0.07, 0.13, 0.09, 0.17, 0.07], 'rel': 0.2, 'arm': 'H', 'v': o}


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


# ---------- Volley with no bow: wound right back and low, knees bent, then the whole body goes up after the handful ----------
CROUCH = ["...............", "...............", "..kwwwkkkwwwk..", "..kOOk...kOOk..", "...kk.....kk..."]
# per view: left arm aimed up at the sky, right arm far back and low, flung high, through and down
HEAVE = {'e': ([(9, 8), (13, 6)], [(6, 8), (1, 11)], [(7, 8), (12, 6), (15, 2)], [(8, 8), (14, 9)]),
         'se': ([(11, 8), (15, 6)], [(4, 8), (-1, 11)], [(6, 8), (12, 7), (15, 3)], [(6, 8), (13, 11)]),
         's': ([(11, 8), (14, 5)], [(3, 8), (-2, 10)], [(3, 8), (1, 5), (2, 0)], [(3, 8), (0, 11)]),
         'sw': ([(10, 8), (12, 10)], [(3, 8), (4, 12)], [(3, 8), (-1, 5), (-2, 1)], [(3, 8), (-2, 11)]),
         'w': ([(6, 8), (1, 6)], [(9, 8), (14, 11)], [(5, 8), (2, 6), (-1, 2)], [(5, 8), (0, 9)]),
         'nw': ([(3, 8), (0, 5)], [(11, 8), (16, 11)], [(11, 8), (13, 4), (11, -1)], [(11, 8), (13, 5)]),
         'n': ([(3, 8), (1, 4)], [(11, 8), (16, 11)], [(11, 8), (13, 4), (12, -1)], [(11, 8), (14, 5)]),
         'ne': ([(3, 8), (0, 6)], [(11, 8), (13, 13)], [(11, 8), (14, 5), (16, 1)], [(11, 8), (16, 8)])}


def stones(p, sx):
    """The handful: pale stones heaped on his open palm (sx: the side away from his body)."""
    S = [(p[0] - sx, p[1] - 1), (p[0], p[1] - 1), (p[0] + sx, p[1] - 1), (p[0], p[1] - 2), (p[0] + sx, p[1])]
    ink = {(x + i, y + j) for x, y in S for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1))} - set(S) - {tuple(p), (p[0] - sx, p[1])}
    return [[x, y, INK] for x, y in sorted(ink)] + [[x, y, c] for (x, y), c in zip(S, ['#8e8c98', '#d0ced8', '#8e8c98', '#a8a6b0', '#6a6874'])]


def heave():
    o = {}
    for v in ORDER:
        lead, lo, hi, aft = HEAVE[v]; L = LEAN[v]; bk = v in BACKV; fw = 0 if v == 'w' else 1; fo = 0 if bk else 1; dn = [RS[v], lo[-1]]; sx = -1 if lo[-1][0] < 7 else 1
        a, b, c = (0, 2), (0, 0), (0, 1); ba, up, fr = lean(v, -L[0]), lean(v), lean(v, L[0]); lp = [(lo[-1][0] - sx, lo[-1][1])]; hp = [(hi[-1][0], hi[-1][1] + 1)]; ap = [(aft[-1][0], aft[-1][1] + 1)]
        o[v] = {'top': BOTH[v], 'top2': BOTH[v], 'out': hand(v, b, hi[-1]), 'b': [
            bold(beat(v, REST[v][0], dn, None, (0, 1), x=stones(lo[-1], sx), f2=fw, tp=up), v, (0, 1), dn, lp, v == 'sw'),
            bold(beat(v, lead, lo, None, a, x=stones(lo[-1], sx), lg=CROUCH, f2=fw, tp=ba), v, a, lo, lp, v == 'sw'),
            bold(beat(v, REST[v][0], hi, None, b, LEG[v], f2=fo, tp=up), v, b, hi, hp, fo),
            bold(beat(v, REST[v][0], aft, None, c, LEG[v], f2=fo, tp=fr), v, c, aft, ap, fo),
            beat(v, *REST[v], tp=up)]}
    return {'T': [0.06, 0.14, 0.11, 0.17, 0.06], 'rel': 0.2, 'arm': 'H', 'v': o}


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


# ---------- Hunter's Mark (owner, Dec 16: just have him point): one straight arm from the shoulder, a fist with one finger out ----------
# (the four slanted ones end in SLANT below; here only their raise) which arm points (1 right, 0 left: south-east and north-west are on his left side, so the bow changes hands and nothing
# crosses his body), the arm from shoulder to fingertip, the rest of the fist, then the bow arm, its angle, in front
POINT = {'e': (1, [(7, 8), (14, 8)], [(12, 9)], [(8, 8), (5, 11)], 240, 0), 'se': (0, [(11, 8), (14, 11)], [(13, 11)], [(3, 8), (0, 10)], 210, 1),
         's': (1, [(3, 8), (1, 15)], [(2, 13)], [(11, 8), (13, 10)], 18, 1), 'sw': (1, [(3, 8), (0, 11)], [(1, 11)], [(11, 8), (14, 10)], 150, 1),
         'w': (1, [(6, 8), (-1, 8)], [(1, 9)], [(8, 8), (11, 12)], 120, 1), 'nw': (0, [(3, 8), (0, 5)], [(0, 6)], [(11, 8), (13, 10)], 153, 0),
         'n': (1, [(11, 8), (14, 1)], [(14, 4)], [(3, 8), (2, 10)], 207, 0), 'ne': (1, [(11, 8), (14, 5)], [(14, 6)], [(3, 8), (2, 10)], 333, 0)}


# on the slant: a short thick sleeve, a square fist, one pixel of finger (owner: the long one looked like a deformity)
SLANT = ([(11, 8), (12, 8), (12, 9), (13, 9), (13, 10), (12, 10)], [(14, 10), (15, 10), (14, 11), (15, 11)], (16, 12))


def slant(b, v):
    fx = (lambda x: x) if v in ('se', 'ne') else (lambda x: 14 - x); fy = (lambda y: y) if v in ('se', 'sw') else (lambda y: 16 - y)
    f = lambda p: [fx(p[0]), fy(p[1])]; sl, fist, tip = SLANT
    b['a2'] = [f(sl[0]), f(tip)]; b['p2'] = [f(p) + ['+'] for p in sl[1:]] + [f(p) + ['S'] for p in fist]; return b


def mark():
    o = {}
    for v in ORDER:
        right, arm, pad, bow, deg, f = POINT[v]; bk = v in BACKV; L = LEAN[v]; way = path(arm); n = len(way)

        def go(s, half, l=0):     # his bow hand is arm a here, whichever hand it is; the pointing one always goes on top
            b = {'s': list(s), 'l': l, 'd': deg, 'a': off(path(bow), s), 'f': f, 'f2': 1}
            if not f: b['h'] = 1
            return bold(b, v, s, [arm[0], way[n // 2]] if half else arm, () if half else pad, 'chest' if v in ('e', 's', 'w') else False, 1 if half else 3)
        o[v] = {'top': BOTH[v], 'top2': BOTH[v], 'b': [go((0, 0), 1), go((L[0], 0), 0, LEG[v]), beat(v, *REST[v], deg=CARRY[v], f=0 if bk else 1)]}
        if len(v) == 2: q = go((0, 0), 0, LEG[v]); q['tp'] = lean(v, L[0]); o[v]['b'][1] = slant(q, v)
    return {'T': [0.06, 0.46, 0.07], 'arm': 'H', 'v': o}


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
        bow, deg, r = WIDE[v]; L = LEAN[v]; f = 0 if v in BACKV else 1; back = lean(v, -L[0])

        def out(s, **k):     # both arms flung wide, as thick as they hang
            return bold(bold(beat(v, bow, r, deg, s, f=f, tp=back, **k), v, s, bow, shade=False, arm='a'), v, s, r, shade=False)
        air, rest = out((0, 0), lg=TUCK[v]), dict(deg=CARRY[v], f=f, tp=lean(v))
        o[v] = {'top': BOTH[v], 'top2': BOTH[v], 'b': [beat(v, *REST[v], s=(0, 2), **rest), air, air, air, out((0, 2), l=LEG[v]), beat(v, *REST[v], **rest)]}
    return {'T': [0.05, 0.07, 0.09, 0.07, 0.14, 0.06], 'hop': 0.28, 'arm': 'H', 'v': o}


# ---------- Salve (owner, Dec 16: no rubbing): on one knee, he presses the herbs on at his far shoulder and holds the hand there ----------
# the arm that does it, shoulder to fist; more of the fist; more sleeve; the other arm, hanging at his side; its layer; the herbs;
# how the head bows toward it. Side-on it is the far arm that comes across, so the hand lies on the shoulder we see.
PRESS = {'s': ([(3, 8), (4, 9), (8, 9), (10, 8)], [(11, 8), (10, 9), (11, 9)], [], [(12, 9), (13, 12)], [(12, 8), (12, 9)], 1),
         'se': ([(4, 8), (5, 9), (8, 9), (10, 8)], [(11, 8), (10, 9), (11, 9)], [], [(12, 9), (13, 12)], [(12, 8), (12, 9)], 1),
         'sw': ([(3, 8), (4, 9), (7, 9), (9, 8)], [(10, 8), (9, 9), (10, 9)], [], [(11, 9), (12, 12)], [(11, 8), (11, 9)], 1),
         'e': ([(10, 9), (8, 8), (7, 7)], [(6, 7), (7, 8), (6, 8)], [(10, 8), (9, 9), (11, 9)], [(5, 9), (4, 13)], [(5, 7), (5, 8)], 0),
         'w': ([(4, 9), (6, 8), (7, 7)], [(8, 7), (7, 8), (8, 8)], [(4, 8), (5, 9), (3, 9)], [(9, 9), (10, 13)], [(9, 7), (9, 8)], 0)}
for _v in BACKV: PRESS[_v] = ([(4, 8)], [(3, 8), (4, 9), (3, 9)], [(12, 8), (13, 8), (12, 9), (13, 9), (14, 9)], [(2, 10), (1, 12)], [(2, 8), (2, 9)], -1)
SLUNG2 = {v: ([9, 8, 27, 1] if v in BACKV else SLUNG[v]) for v in ORDER}


def salve():
    o = {}
    for v in ORDER:
        bk = v in BACKV; way, fist, more, other, herb, dx = PRESS[v]; k = dict(w=SLUNG2[v], lg=KNEE[v], f=1, f2=0 if bk else 1)
        on = beat(v, way, other, None, (0, 3), tp=lean(v, dx, 1), **k); on = bold(on, v, (0, 3), other, shade=False)
        on['p'] = off([[x, y, 'S'] for x, y in fist] + [[x, y, '+'] for x, y in more], (0, 3)); under = [] if bk else [[x, y + 1, SHADE] for x, y in (tuple(t) for t in path(way)) if y == 9 - (v in 'ew') and 3 < x < 10 and (x, y + 1) not in {tuple(t) for t in path(way) + [list(t) for t in fist + more]}]
        if bk: on['a'] = off([way[0]], (0, 3)); on['p'] = []; on['f'] = 0      # from behind only the light shows (owner, Dec 16: the hand looked like it went through his body)
        on['x'] = off(under + [[x, y, c] for (x, y), c in zip(herb, ('#4fb878', '#3a8f5c'))], (0, 3))
        lo = {'s': [(3, 8), (1, 9), (1, 7)], 'se': [(4, 8), (2, 9), (2, 7)], 'sw': [(3, 8), (1, 9), (1, 7)], 'e': [(10, 9), (12, 8)], 'w': [(4, 9), (2, 8)]}.get(v, [(12, 8), (14, 9), (14, 7)])
        up = bold(beat(v, lo, other, None, (0, 3), tp=lean(v), **k), v, (0, 3), other, shade=False); up['f'] = 1
        o[v] = {'top': BOTH[v], 'top2': BOTH[v], 'b': [up, on, on, on, on, on, on, on, on, up]}
    return {'arm': 'H', 'faint': 1, 'v': o}     # faint: one small soft swell of light under his hand (js/anim.js castGlowDraw)


def build(D, O):
    d = copy.deepcopy(D['ranger']); A = d['arm']
    A['sk'] = {'ensnare': ensnare(), 'volley': volley(), 'rapid': rapid(), 'mark': mark(), 'trap': trap(), 'disengage': disengage()}
    A['ske'] = {'ensnare': kneel(), 'volley': heave(), 'rapid': rapid(False)}     # the rest read the same with empty hands
    A['cs'] = {'salve': salve()}
    for m in (A['ske']['ensnare'], A['ske']['volley'], A['sk']['disengage']): whole(m, d)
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
