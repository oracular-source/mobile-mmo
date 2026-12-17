"""Card P8b, the Monk (Art 1, Dec 15): his special moves in 8 directions (PLAYER_DIRS.monk.arm.mv[pose key], played by p8Pose).
Ideas and seconds are today's side-on moves (tools/monk_moves.py; owner: "everything on the Monk looks fantastic"): mend, fk
Flying Kick, tl Tiger Leap, ck Crane Kick, ls Leg Sweep, fl Flurry, hf Hundred Fists, wf Whirling Flurry, df Deflect, ds Dragon
Strike. Feign Death stays facing the front (the game falls back to the old pictures for fd, fdl, fdup, ps).
How it's drawn: a kick needs his whole body, so those beats are whole figures ('fr' in js/render.js p8Swing) built here from his
8-direction head and tunic (tools/player_dirs_monk.py, so the bandana, the sash tail and the light are right in every view)
plus hand-placed legs and arms. East is the approved side picture's limbs, pixel for pixel where the slimmer body allows.
Drawn: s se e ne n. sw w nw use the same limbs mirrored on their own head and body; the scroll always goes to his LEFT hand.
In the air he is drawn 3-4 px up; a kick toward us (s) is one long leg with the boot sole big, away from us (n) the leg goes
up past his right side. 'k' = the pixels that land (leg, palm), drawn again over an enemy standing in front of him.
Punch moves (fl hf wf) reuse his OK'd punches with the fist moved a little each time, so every real hit lands somewhere new.
Run: python3 tools/player_dirs_sk_monk.py <out.js>   (run after player_dirs_monk.py)"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import player_dirs_monk as M
from player_dirs_monk import HEAD, NONE, TAIL, ORDER, BASE, SRC, box, beat, mir

LEFT = {'s': 't', 'se': 'g', 'e': 't', 'ne': 't', 'n': 't', 'sw': 't', 'w': 't', 'nw': 'g'}   # which of the two hands (g guard, t trailing) is his left: it holds the scroll
VS = ['s', 'se', 'e', 'ne', 'n']


def P(s): return [tuple(int(n) for n in q.split(',')) for q in s.split()]


def stroke(a, b, way):
    """A 2-pixel-thick limb from a to b; way 'h' = mostly sideways (2 high), 'v' = mostly up and down (2 wide)."""
    n = max(abs(b[0] - a[0]), abs(b[1] - a[1]), 1); o = []
    for i in range(n + 1):
        x, y = round(a[0] + (b[0] - a[0]) * i / n), round(a[1] + (b[1] - a[1]) * i / n); o += [(x, y), (x, y + 1) if way == 'h' else (x + 1, y)]
    return o


def leg(w, boot, z=1, ring=0, k=0): return dict(pts=[(p, 'w') for p in w] + [(p, 'O') for p in boot], z=z, ring=ring, k=k)


# ---------- ordinary legs, rows 13-16 (feet on row 16): back leg, front leg as the left column of each 2-px leg per row ----------
def two(a, b, top):
    out = []
    for L in (a, b): out.append(leg([(x + i, top + y) for y, x in enumerate(L[:-1]) for i in (0, 1)], [(L[-1] + i, top + len(L) - 1) for i in (0, 1)]))
    return out


STANCE = {'s': ([5, 5, 4, 4], [8, 8, 9, 9]), 'se': ([5, 4, 4, 3], [8, 8, 9, 9]), 'e': ([5, 4, 3, 3], [7, 8, 8, 9]), 'ne': ([5, 4, 4, 4], [8, 9, 9, 10]), 'n': ([5, 5, 4, 4], [8, 8, 9, 9])}
EASY = {'s': ([5, 5, 5, 5], [8, 8, 8, 8]), 'se': ([5, 5, 5, 5], [8, 8, 8, 9]), 'e': ([5, 5, 4, 4], [7, 7, 8, 8]), 'ne': ([5, 5, 5, 5], [8, 8, 8, 9]), 'n': ([5, 5, 5, 5], [8, 8, 8, 8])}
CROUCH = {'s': ([4, 3, 3], [9, 10, 10]), 'se': ([4, 3, 3], [9, 10, 10]), 'e': ([4, 3, 3], [7, 8, 8]), 'ne': ([4, 3, 3], [9, 10, 10]), 'n': ([4, 3, 3], [9, 10, 10])}
LAND = {'s': ([4, 3, 2], [9, 10, 11]), 'se': ([4, 3, 2], [9, 10, 11]), 'e': ([4, 3, 2], [8, 9, 10]), 'ne': ([4, 3, 2], [9, 10, 11]), 'n': ([4, 3, 2], [9, 10, 11])}
SQUAT = {'s': ([3, 3], [10, 10]), 'se': ([3, 3], [10, 10]), 'e': ([3, 3], [8, 9]), 'ne': ([3, 3], [10, 10]), 'n': ([3, 3], [10, 10])}

# ---------- arms: (skin pixels, top-left of the 2x2 wrapped fist or None when his body hides it, in front?, scroll angle) ----------
# relative to the body. g = the hand toward the enemy, t = the trailing one.
A = lambda s, f, z=1, deg=0, kind='f': (P(s), f, z, deg, kind)
GUARD = {'s': (A('3,8 2,9 3,9 3,10', (4, 9)), A('11,8 11,9 12,9 11,10', (9, 9))),
         'se': (A('11,8 11,9 12,9 13,8', (13, 6), 1, 90), A('3,8 2,9 3,9 3,10', (4, 10))),
         'e': (A('9,8 10,8 11,8', (12, 6)), A('4,8 4,9 3,9', (3, 10), 0)),
         'ne': (A('11,8 12,8 12,9', (12, 6)), A('3,8 2,8 2,9', (1, 10), 0)),
         'n': (A('11,8 12,8 12,9', None), A('3,8 2,8 2,9', (1, 9), 0))}
FLING = {'s': (A('3,8 2,8 2,9 3,9', (4, 9)), A('11,8 12,8 13,7 14,7', (15, 6))),
         'se': (A('11,8 12,8 12,9', (12, 6), 1, 90), A('3,8 2,8 1,7 0,7', (-2, 6))),
         'e': (A('9,8 10,8 11,8', (11, 6)), A('4,8 3,8 2,8 1,8', (-1, 8), 0)),
         'ne': (A('11,8 12,8 12,9', (12, 6)), A('3,8 2,8 2,9 1,9', (-1, 9))),
         'n': (A('11,8 12,8 12,9', None), A('3,8 2,8 2,9 1,9', (-1, 9)))}
UP = {v: (A('11,8 11,7 12,7 12,6 12,5 12,4', (12, 2), 1, 90), A('3,8 3,7 2,7 2,6 2,5 2,4', (1, 2), 1, 90)) for v in VS}
UP['e'] = (A('10,8 11,7 12,6 12,5 12,4', (12, 2)), A('4,8 3,8 2,7 1,6 1,5 1,4', (0, 2), 0, 90))
CLAW = {'s': (A('3,8 2,9 2,10 2,11', (2, 12), 1, 90, 'd'), A('11,8 12,8 13,7 14,6', (14, 4))),
        'se': (A('11,8 12,9 13,9 13,10', (14, 10), 1, 90, 'd'), A('3,8 2,8 1,7 0,7', (-2, 6))),
        'e': (A('10,8 11,8 12,7', (12, 5), 1, 0, 'p'), A('4,8 3,8 2,8 1,8', (-1, 8), 0)),
        'ne': (A('11,8 12,8 13,7 13,6', (13, 4), 1, 90, 'p'), A('3,8 2,8 2,9 1,9', (-1, 9))),
        'n': (A('11,8 12,8 13,7 13,6', (13, 4), 0, 90, 'p'), A('3,8 2,8 2,9 1,9', (-1, 9)))}
HIP = {'s': (A('3,8 2,9 1,9 2,10', (3, 10)), A('11,8 12,9 13,9 12,10', (12, 11))),
       'se': (A('11,8 12,8 12,9', (11, 9)), A('3,8 2,8 1,9 0,9', (-1, 10))),
       'e': (A('9,8 9,9 8,9', (8, 10)), A('4,8 3,9 2,9 2,10', (0, 10), 0)),
       'ne': (A('11,8 12,9 13,9 12,10', (11, 10)), A('3,8 2,9 1,9 1,10', (0, 11))),
       'n': (A('11,8 12,9 13,9 12,10', (11, 10)), A('3,8 2,9 1,9 1,10', (0, 11)))}
G = lambda S: {v: {'g': S[v][0], 't': S[v][1]} for v in VS}
GUARD, FLING, UP, CLAW, HIP = map(G, (GUARD, FLING, UP, CLAW, HIP))


def fig(v, b, legs, arms, hd=(0, 0), up=0, shut=0):
    """One whole figure in view v (any of the 8). b = body moved, hd = head moved on top of that, up = everything raised (a leap)."""
    m = v in BASE; mx = (lambda x: 14 - x) if m else (lambda x: x); g, hits = {}, set()
    bx, by = (-b[0] if m else b[0]), b[1] - up; hx, hy = (-hd[0] if m else hd[0]), hd[1]

    def put(pts, ring=0):
        own = {p for p, _ in pts}
        if ring:
            for x, y in own:
                for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                    if q in g and q not in own: g[q] = 'k'
        g.update(pts)

    def put_leg(L):
        pts = [((mx(x), y - up), c) for (x, y), c in L['pts']]; put(pts, L['ring'])
        if L['k']: hits.update(p for p, _ in pts)

    def hand(role):
        skin, f, z, deg, kind = arms[role]; z = 1 - z if v == 'w' else z; X = lambda x, y: (mx(x) + bx, y + by)
        pts = [(X(*q), 's') for q in skin]; fist = []
        if f:
            fist = [(X(*q), 'W') for q in box(*f)]
            if kind in 'pd': fist += [(X(f[0] + i, f[1] + (-1 if kind == 'p' else 2)), 'S') for i in ((1,) if kind == 'p' else (0, 1))]   # open palm: fingers up, or toward us
        return dict(pts=pts + fist, fist=fist, z=z, deg=deg, at=X(*f) if f else X(*skin[-1]), hit=kind in 'pd', seen=bool(f))
    H = {r: hand(r) for r in 'gt'}
    for L in legs:
        if L['z'] < 1: put_leg(L)
    for h in H.values():
        if not h['z']: put(h['pts'])
    torso = [((x + bx, y + 8 + by), c) for y, r in enumerate(NONE[v]) for x, c in enumerate(r) if c not in '.k'] + [((x + bx, y + by), 'T') for x, y in TAIL[v]]
    for L in legs:
        if L['z'] == 1: put_leg(L)
    put(torso); put([((x + bx + hx, y + by + hy), 'x' if shut and c == 'e' else c) for y, r in enumerate(HEAD[v]) for x, c in enumerate(r) if c not in '.k'])
    for L in legs:
        if L['z'] == 2: put_leg(L)
    for h in H.values():
        if h['z']:
            put(h['pts']); put(h['fist'], 1 if h['fist'] and v not in 'ew' else 0)
            if h['hit']: hits.update(p for p, _ in h['pts'])
    for x, y in list(g):
        if g[(x, y)] != 'k':
            for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)): g.setdefault(q, 'k')
    xs, ys = [p[0] for p in g], [p[1] for p in g]; x0, y0 = min(xs), min(ys)
    rows = [''.join(g.get((x, y), '.') for x in range(x0, max(xs) + 1)) for y in range(y0, max(ys) + 1)]
    s = H[LEFT[v]]; sc = ['held', s['at'][0], s['at'][1], s['z'] if s['seen'] and v != 'nw' else 0, 0, s['deg']]
    o = {'fr': [x0, y0, rows], 'o': sc, 'l': 0}
    if hits: o['k'] = sorted(hits)
    return o


# ---------- the legs of every kick, per drawn view ----------
def knee(w, boot, z=2, ring=0): return leg(P(w), P(boot), z, ring)


# in the air, knee pulled up, the other leg hanging with the toe pointed (Flying Kick, Tiger Leap, Crane Kick: beat 1)
HANG = {'s': leg(P('8,13 9,13 8,14 9,14 8,15 9,15'), P('8,16 9,16 9,17')), 'se': leg(P('5,13 6,13 4,14 5,14 4,15 5,15'), P('3,16 4,16 3,17')),
        'e': leg(P('5,13 6,13 4,14 5,14 4,15 3,15'), P('3,16 4,16')), 'ne': leg(P('5,13 6,13 4,14 5,14 4,15 5,15'), P('3,16 4,16 3,17')),
        'n': leg(P('5,13 6,13 5,14 6,14 5,15 6,15'), P('5,16 6,16 5,17'))}
KNEE = {'s': knee('4,12 5,12 6,12 4,13 5,13 6,13 5,14 6,14', '5,15 6,15 5,16', 2, 1), 'se': knee('8,12 9,12 10,12 8,13 9,13 10,13 11,13 10,14 11,14', '10,15 11,15 11,16', 2, 1),
        'e': knee('7,13 8,13 9,13 7,14 8,14 9,14 9,15 10,15 9,16', '10,16 10,17 9,17'), 'ne': knee('8,13 9,13 9,12 10,12 11,12 10,11 11,11 11,13 11,14', '11,15 12,15 12,16'),
        'n': knee('8,13 9,13 10,12 11,12 10,13', '10,14 11,14 10,15', 0)}
# the tucked leg while the other one kicks
TUCK = {'s': leg(P('8,13 9,13 9,14 10,14'), P('10,15 11,15')), 'se': leg(P('5,13 6,13 4,14 5,14 3,15 4,15'), P('2,16 3,16')),
        'e': leg(P('5,13 6,13 4,14 5,14 3,15 4,15'), P('2,16 3,16')), 'ne': leg(P('5,13 6,13 4,14 5,14 3,14 3,15'), P('2,15 2,16 3,16')),
        'n': leg(P('5,13 6,13 4,14 5,14 4,15'), P('3,15 3,16 4,16'))}
kick = lambda a, b, way, boot, z=2, ring=0: leg(stroke(a, b, way), P(boot), z, ring, 1)
# Flying Kick: the leg flat out at hip height
FK = {'s': kick((5, 12), (5, 17), 'v', '4,18 5,18 6,18 7,18 4,19 5,19 6,19 7,19 4,20 5,20 6,20 7,20'), 'se': kick((7, 12), (13, 16), 'h', '14,15 15,15 14,16 15,16 14,17 15,17 14,18 13,18'),
      'e': kick((7, 12), (13, 12), 'h', '14,11 14,12 14,13 15,12 15,13'), 'ne': kick((8, 12), (13, 8), 'h', '14,6 15,6 14,7 15,7 14,8 15,8 15,5'),
      'n': kick((9, 12), (13, 6), 'v', '13,5 14,5 13,4 14,4 13,3 14,3 15,3', 0)}
# Crane Kick: first kick at hip height, second one higher, the boot at chest height
CK1 = {'s': kick((5, 12), (5, 16), 'v', '4,17 5,17 6,17 7,17 4,18 5,18 6,18 7,18 5,19 6,19'), 'se': kick((7, 12), (12, 15), 'h', '13,14 14,14 13,15 14,15 13,16 14,16 13,17'),
       'e': kick((7, 13), (13, 13), 'h', '14,12 14,13 14,14 15,13 15,14'), 'ne': kick((8, 12), (13, 10), 'h', '14,8 15,8 14,9 15,9 14,10 15,10 14,11'),
       'n': kick((9, 12), (14, 9), 'h', '15,7 16,7 15,8 16,8 15,9 16,9', 0)}
CK2 = {'s': kick((5, 12), (5, 13), 'v', '3,10 4,10 5,10 6,10 3,11 4,11 5,11 6,11 3,12 4,12 5,12 6,12 4,13 5,13', 2, 1), 'se': kick((7, 12), (13, 11), 'h', '14,9 15,9 14,10 15,10 14,11 15,11 14,12'),
       'e': leg(P('7,13 8,13 9,12 10,12 11,11 12,11 7,14 8,14 9,13 10,13 11,12 12,12'), P('13,9 13,10 13,11 14,10 14,11'), 2, 0, 1), 'ne': kick((8, 12), (14, 6), 'h', '15,4 16,4 15,5 16,5 15,6 16,6 16,3'),
       'n': kick((9, 12), (15, 5), 'h', '15,4 16,4 15,3 16,3 15,2 16,2', 0)}
SWITCH = {'s': [leg(P('8,13 9,13 8,14 9,14'), P('8,15 9,15')), KNEE['s']], 'se': [TUCK['se'], KNEE['se']], 'e': [TUCK['e'], knee('7,13 8,13 9,13 7,14 8,14 9,14 9,15 10,15', '9,16 10,16')],
          'ne': [TUCK['ne'], KNEE['ne']], 'n': [leg(P('5,13 6,13 5,14 6,14'), P('5,15 6,15')), KNEE['n']]}
# Tiger Leap: the knee leads, shin folded back under it
TL = {'s': leg(P('4,12 5,12 6,12 7,12 4,13 5,13 6,13 7,13 4,14 5,14 6,14 7,14 5,15 6,15'), P('6,16 7,16'), 2, 1, 1), 'se': leg(P('7,12 8,12 9,12 10,12 8,13 9,13 10,13 11,13 12,13 9,14 10,14 11,14 12,14 13,14 10,15 11,15 12,15'), P('9,16 10,16'), 2, 0, 1),
      'e': leg(P('8,13 9,13 10,13 9,12 10,12 11,12 11,11 12,11 12,12 13,11 11,13 12,13 11,14 10,14'), P('9,15 10,15'), 2, 0, 1), 'ne': leg(P('9,12 10,12 10,11 11,11 12,11 11,10 12,10 13,10 12,9 13,9 12,12 13,11 11,13'), P('10,14 11,14'), 2, 0, 1),
      'n': leg(P('9,12 10,12 10,11 11,11 11,10 12,10 12,9 13,9 12,11 13,10'), P('11,12 12,12'), 0, 0, 1)}
# Leg Sweep: down on the folded leg, the other one flat along the ground, the boot hooking the ankle
SWEEP = {'s': [leg(P('4,17 5,17 6,17 3,17 4,18 5,18'), P('2,18 3,18')), kick((7, 17), (11, 20), 'h', '12,19 12,20 12,21 13,20 13,21 13,19 13,18', 1)],
         'se': [leg(P('3,17 4,17 5,17 4,18 5,18'), P('2,18 3,18')), kick((7, 16), (13, 19), 'h', '14,18 14,19 14,20 15,18 15,19 15,17', 1)],
         'e': [leg(P('3,17 4,17 5,17 4,18 5,18'), P('2,18 3,18')), kick((7, 17), (13, 17), 'h', '14,16 14,17 14,18 15,17 15,18', 1)],
         'ne': [leg(P('3,17 4,17 5,17 4,18 5,18'), P('2,18 3,18')), kick((8, 16), (14, 13), 'h', '15,12 15,13 15,14 16,12 16,13 16,11', 1)],
         'n': [leg(P('4,17 5,17 6,17 3,17 4,18 5,18'), P('2,18 3,18')), kick((8, 16), (13, 11), 'h', '14,10 14,11 14,9 15,10 15,9 13,9', 0)]}
DOWN = {'s': {'g': A('3,8 2,9 2,10', (2, 11)), 't': A('11,8 12,8 12,9', (12, 10))}, 'se': {'g': A('11,8 12,9 12,10', (12, 11)), 't': A('3,8 2,8 1,9', (0, 10))},
        'e': {'g': A('9,8 10,8 11,9', (12, 10)), 't': A('4,8 3,8 2,9', (1, 10), 0)}, 'ne': {'g': A('11,8 12,8 12,9', (13, 10)), 't': A('3,8 2,8 2,9', (1, 10))},
        'n': {'g': A('11,8 12,8 12,9', (12, 10)), 't': A('3,8 2,8 2,9', (1, 10))}}
BRACE = {'s': {'g': GUARD['s']['g'], 't': A('11,8 12,8 13,8', (14, 9), 1, 90)}, 'se': {'g': GUARD['se']['g'], 't': A('3,8 2,8 1,9 1,10', (0, 11), 1, 90)},
         'e': {'g': A('9,8 10,8 11,7', (11, 5)), 't': A('4,8 3,8 2,9 1,10', (0, 11), 0, 90)}, 'ne': {'g': GUARD['ne']['g'], 't': A('3,8 2,8 1,9 1,10', (0, 11), 1, 90)},
         'n': {'g': GUARD['n']['g'], 't': A('3,8 2,8 1,9 1,10', (0, 11), 1, 90)}}
# Dragon Strike: feet on the ground. Standing leg, the knee chambered high, then the leg driven out
POST = {'s': leg(P('8,13 9,13 8,14 9,14 8,15 9,15'), P('8,16 9,16')), 'se': leg(P('5,13 6,13 5,14 6,14 4,15 5,15'), P('4,16 5,16')), 'e': leg(P('5,13 6,13 5,14 4,14 4,15 5,15'), P('3,16 4,16')),
        'ne': leg(P('5,13 6,13 5,14 6,14 4,15 5,15'), P('4,16 5,16')), 'n': leg(P('5,13 6,13 5,14 6,14 5,15 6,15'), P('5,16 6,16'))}
COIL = {'s': leg(P('4,11 5,11 6,11 4,12 5,12 6,12 4,13 5,13 6,13'), P('5,14 6,14 5,15'), 2, 1), 'se': leg(P('7,12 8,12 9,11 10,11 11,11 9,12 10,12 11,12 10,13 11,13'), P('10,14 11,14 11,15'), 2, 1),
        'e': leg(P('6,13 7,13 8,13 8,12 9,12 10,12 9,13 10,13 9,14 10,14 9,15'), P('10,15 10,16 9,16'), 2), 'ne': leg(P('8,12 9,12 9,11 10,11 11,11 10,10 11,10 12,10 11,12 12,11'), P('11,13 12,13 12,14'), 2),
        'n': leg(P('9,12 10,12 10,11 11,11 11,10 12,10 12,11'), P('11,12 12,12 12,13'), 0)}
DS = {'s': kick((4, 12), (4, 16), 'v', '3,17 4,17 5,17 6,17 3,18 4,18 5,18 6,18 3,19 4,19 5,19 6,19 3,16'), 'se': kick((7, 12), (13, 14), 'h', '14,12 14,13 14,14 14,15 14,16 15,13 15,14 15,15'),
      'e': kick((7, 12), (13, 12), 'h', '14,10 14,11 14,12 14,13 15,11 15,12 15,13'), 'ne': kick((8, 12), (13, 9), 'h', '14,6 14,7 14,8 14,9 14,10 15,7 15,8 15,9'),
      'n': kick((9, 12), (13, 7), 'v', '12,5 13,5 14,5 15,5 12,4 13,4 14,4 15,4 12,6', 0)}
# Deflect: forearms crossed, the front palm sweeps out, the scroll hand bats across, back to guard
CROSS = {'s': {'g': A('3,8 3,9 4,9 5,10 6,10 7,10', (8, 8)), 't': A('11,8 11,9 10,9 9,10 8,10 7,10', (5, 9), 1, 90)}, 'se': {'g': A('11,8 11,9 11,10 12,10', (12, 8), 1, 90), 't': A('3,8 4,9 5,9 6,10 7,10 8,10', (9, 9))},
         'e': {'g': A('9,8 10,8 11,8 12,7 12,6', (12, 4)), 't': A('5,9 6,9 7,9 8,9 9,9 10,9', (11, 9), 1, 90)}, 'ne': {'g': A('11,8 12,8 13,7', (13, 5)), 't': A('3,8 2,8 2,7', (1, 6), 0, 90)},
         'n': {'g': A('11,8 12,8 12,7', (12, 5), 0, 90), 't': A('3,8 2,8 2,7', (1, 5), 0, 90)}}
PARRY1 = {'s': {'g': A('3,8 2,9 1,9 1,10', (0, 11), 1, 90, 'd'), 't': GUARD['s']['t']}, 'se': {'g': A('11,8 12,8 13,9 14,9', (15, 9), 1, 90, 'd'), 't': HIP['se']['t']},
          'e': {'g': A('9,8 10,8 11,8 12,7', (13, 6), 1, 0, 'p'), 't': GUARD['e']['t']}, 'ne': {'g': A('11,8 12,8 13,7 14,7', (15, 5), 1, 90, 'p'), 't': GUARD['ne']['t']},
          'n': {'g': A('11,8 12,8 13,7 13,6', (14, 4), 1, 90, 'p'), 't': GUARD['n']['t']}}
PARRY2 = {'s': {'g': A('3,8 2,9 2,10', (3, 10)), 't': A('11,8 11,9 10,10 9,10', (7, 11), 1, 90)}, 'se': {'g': A('11,8 12,9 11,10', (10, 10), 1, 0), 't': A('3,8 4,9 5,9 6,9 7,10 8,10 9,11 10,11', (11, 11), 1, 90)},
          'e': {'g': A('9,8 9,9', (9, 10)), 't': A('5,8 6,8 7,8 8,8 10,8 11,8', (12, 7), 1, 90)}, 'ne': {'g': A('11,8 12,9 12,10', (11, 10)), 't': A('12,6 12,5', (13, 3), 0, 90)},
          'n': {'g': A('11,8 12,9 12,10', (11, 10)), 't': A('3,8 2,8 1,7 1,6', (0, 4), 0, 90)}}
# Mend: one palm upright at the chest, the scroll hand hanging, eyes shut (from behind: elbow out, head bowed)
REST = {'s': A('11,8 12,8 12,9 13,9', (12, 10)), 'se': A('11,8 12,8 12,9 13,9', (12, 10)), 'e': A('4,8 4,9 3,9', (3, 10), 0), 'ne': A('3,8 2,8 2,9 1,9', (1, 10), 0), 'n': A('3,8 2,8 2,9 1,9', (1, 10), 0)}
PRAY = {'s': A('3,8 2,9 3,9 3,10 4,10 5,10', (6, 9), 1, 0, 'p'), 'se': A('3,8 2,9 3,9 3,10 4,10 5,10 6,10', (7, 9), 1, 0, 'p'), 'e': A('9,8 10,8 11,8', (11, 7), 1, 0, 'p'),
        'ne': A('11,8 12,8 12,9', (12, 7), 1, 0, 'p'), 'n': A('11,8 12,8 12,9 11,9', None)}
EASE_IN = {'s': A('3,8 2,9 3,9 3,10', (4, 10)), 'se': A('3,8 2,9 3,9 3,10 4,10', (5, 10)), 'e': A('9,8 10,8', (11, 9), 1, 0, 'p'), 'ne': A('11,8 12,8 12,9', (12, 10)), 'n': A('11,8 12,8 12,9', (12, 10))}

FWD = {'s': (0, 1), 'se': (1, 0), 'e': (1, 0), 'ne': (1, 0), 'n': (0, -1)}
BACK = {'s': (1, 0), 'se': (-1, 0), 'e': (-1, 0), 'ne': (-1, 0), 'n': (-1, 1)}        # leaning away from a kick


def mend_arms(q, u):
    """Mend keeps the scroll in his left hand, so its two roles swap where his left is the near hand (sw, w, nw: mirrored views)."""
    return {'g': q[u], 't': REST[u]}


def one(v, name, side=0):
    u = BASE.get(v, v); L = lambda t, top: two(*t[u], top); B = BACK[u]
    H = (-1, 0) if u in ('e', 'se', 'ne', 'n') else (0, 0)
    if name == 'crouch': return fig(v, (0, 1), L(CROUCH, 14), GUARD[u])
    if name == 'land': return fig(v, (0, 1), L(LAND, 14), GUARD[u])
    if v == 'n' and name in ('chamber', 'fk') and side: return one('ne', name)          # straight away from us the leg hides behind him: he turns side-on, like the north-east one
    if name == 'chamber': return fig(v, (0, 0), [HANG[u], KNEE[u]], GUARD[u], up=3)
    if name == 'fk':
        o = fig(v, B, [TUCK[u], FK[u]], FLING[u], hd=H, up=3)
        if u in ('s', 'se'): o.pop('k', None)                                          # he is behind the enemy here: the boot meets the head, never drawn across it (owner, Dec 16)
        return o
    if name == 'tl': return fig(v, FWD[u], [TUCK[u], TL[u]], CLAW[u], up=3)
    if name == 'ck0': return fig(v, (0, 0), [HANG[u], KNEE[u]], UP[u], up=3)
    if name == 'ck1': return fig(v, (0, 0), [TUCK[u], CK1[u]], UP[u], up=3)
    if name == 'ckx': return fig(v, (0, 0), SWITCH[u], UP[u], up=4)
    if name == 'ck2': return fig(v, (0, 0), [TUCK[u], CK2[u]], UP[u], up=4)
    if name == 'ls0': return fig(v, (0, 3), L(SQUAT, 15), DOWN[u])
    if name == 'ls1': return fig(v, (0 if u == 's' else -1, 4), SWEEP[u], BRACE[u], hd=H)
    if name == 'ls2': return fig(v, (0, 1), L(CROUCH, 14), GUARD[u])
    if name == 'ds0': return fig(v, (B[0], 1), [POST[u], COIL[u]], HIP[u], hd=H)
    if name == 'ds1': return fig(v, (B[0] * 2 if u == 'e' else B[0], 1), [POST[u], DS[u]], {'g': GUARD[u]['g'], 't': HIP[u]['t']}, hd=H)
    if name == 'set': return fig(v, (0, 0), L(STANCE, 13), GUARD[u])
    if name == 'tuck': return fig(v, {'s': (0, 1), 'n': (0, 0)}.get(u, (1, 0)), L(STANCE, 13), GUARD[u])
    if name == 'cross': return fig(v, (0, 0), L(EASY, 13), CROSS[u])
    if name == 'par1': return fig(v, (0, 0), L(EASY, 13), PARRY1[u])
    if name == 'par2': return fig(v, (0, 0), L(EASY, 13), PARRY2[u])
    if name == 'guard': return fig(v, (0, 0), L(EASY, 13), GUARD[u])
    if name in ('pray0', 'pray1', 'mend'): return fig(v, (0, -int(name == 'pray1')), L({u: ([5] * 4, [8 if u != 'e' else 7] * 4)}, 13), mend_arms(EASE_IN if name == 'mend' else PRAY, u), shut=name != 'mend', hd=(0, 1 if u in ('n', 'ne') and name != 'mend' else 0))
    raise KeyError(name)


# ---------- the punches: his OK'd straights (p1 right, p3 left), the fist landing h pixels off the middle each time ----------
def jab(v, left, h, ghosts=()):
    """Strike beat of a straight with the fist moved h along the enemy (up and down side-on, side to side facing up or down)."""
    u = BASE.get(v); s = 'L' if left else 'R'
    if v in M.MOVES and s + 'S' in M.MOVES[v]: b = M.MOVES[v][s + 'S'][1]
    else: q = M.MOVES[u][('R' if left else 'L') + 'S'][1]; b = dict(q, r=mir(q['l']), l=mir(q['r']), s=(-q['s'][0], q['s'][1]), g=(0, 2, 1)[q['g']])
    key = 'l' if left else 'r'; skin, fist, behind = b[key]; side = v in ('s', 'n'); n = len(skin)
    mv = lambda q, k: (q[0] + k, q[1]) if side else (q[0], q[1] + k)
    bend = [mv(q, round(h * max(0, i - n // 2) / max(1, n - 1 - n // 2))) if n > 2 else q for i, q in enumerate(skin)]
    fill = []                                                                          # no gaps where the arm bends
    for p, q in zip(bend, bend[1:]):
        if abs(p[0] - q[0]) > 1 or abs(p[1] - q[1]) > 1: fill.append((round((p[0] + q[0]) / 2), round((p[1] + q[1]) / 2)))
    b = dict(b); b[key] = (bend + fill, [mv(q, h) for q in fist], behind); o = beat(v, b); now = {mv(q, h) for q in fist}; sx, sy = b['s']; X = o.setdefault('x', [])
    k = []
    for n, g in enumerate(ghosts):                                                     # the fists just gone: pale, the older one dimmer
        if abs(g - h) < 2: continue
        for q in fist:
            p = mv(q, g)
            if p not in now: X.append([p[0] + sx, p[1] + sy, '#f2e6c8' if n == len(ghosts) - 1 else '#a99c82']); k.append((p[0] + sx, p[1] + sy))
    if not X: o.pop('x')
    if k: o['k'] = k
    return o


def table(T, f): return {'T': T, 'arm': 'W', 'fist': 'W', 'v': {v: {'top': HEAD[v] + NONE[v], 'b': f(v)} for v in ORDER}}


SEQ = {'mend': ['mend', 'pray0', 'pray1', 'pray0', 'mend'], 'fk': ['crouch', 'chamber', 'fk', 'land'], 'tl': ['crouch', 'chamber', 'tl', 'land'], 'ck': ['crouch', 'ck0', 'ck1', 'ckx', 'ck2', 'land'],
       'ls': ['ls0', 'ls1', 'ls2'], 'df': ['cross', 'par1', 'par2', 'guard'], 'ds': ['ds0', 'ds1', 'set']}


def moves():
    import monk_moves
    T = {k: [t for _, t, _ in q] for k, q in monk_moves.MOVES.items()}                 # the same seconds as PLAYER15.monk.t
    mv = {k: table(T[k], lambda v, q=q: [one(v, n, k == 'fk') for n in q]) for k, q in SEQ.items()}
    mv['fl'] = table(T['fl'], lambda v: [b for i, (l, h) in enumerate([(0, 0), (1, 1), (0, 2), (1, -1), (0, 1)]) for b in (one(v, 'tuck'), jab(v, l, h))])
    H = [0, 2, -1, 1, 3, 0, 1]
    mv['hf'] = table(T['hf'], lambda v: [one(v, 'tuck')] + [jab(v, 0, h, H[max(0, i - 2):i]) for i, h in enumerate(H)] + [one(v, 'tuck')])
    W = [(0, 0), (1, 1), (0, 2), (1, 0), (0, 1), (1, 2)]                               # two whole spins, a punch every 3 eighths, first and last on the target
    mv['wf'] = dict(table(T['wf'], lambda v: [b for l, h in W for b in (one(v, 'tuck'), jab(v, l, h))]), turn=[7, 0, 2, 3, 5, 6, 0, 2, 4, 5, 7, 0])
    for k in ('mend', 'df'): mv[k]['free'] = 1                                         # for himself: he keeps the way he faces
    # how far back he is drawn while a kick is out, so the foot stops at the enemy (owner, Dec 16: it went through him); js leapOff
    far = lambda e, d, s, n: {'e': [-e, 0], 'w': [e, 0], 'se': [-d, -d], 'sw': [d, -d], 'ne': [-d, d - 1], 'nw': [d, d - 1], 's': [0, -s], 'n': [0, n]}
    mv['fk']['so'] = {'f': [0, 0, 1, 0.5], 'd': dict(far(1, 4, 17, 4), se=[-5, -7], sw=[5, -7], n=[-8, 2])}; mv['tl']['so'] = {'f': [0, 0, 1, 0.5], 'd': far(3, 2, 8, 2)}
    mv['ck']['so'] = {'f': [0, 0.5, 1, 0.5, 1, 0.5], 'd': far(4, 3, 10, 3)}; mv['ds']['so'] = {'f': [0.5, 1, 0.5], 'd': far(1, 2, 7, 1)}; mv['ls']['so'] = {'f': [0.5, 1, 0.5], 'd': far(0, 0, 5, 0)}
    for k, m in mv.items():
        for v, t in m['v'].items(): assert len(t['b']) == len(m['T']), (k, v)
    return mv


def build(D, O=None):
    D['monk']['arm']['mv'].update(moves()); return D['monk']


def main(out):
    head, body = open(SRC).read().split('const PLAYER_DIRS=', 1); D = json.loads(body.rstrip().rstrip(';')); build(D)
    if 'player_dirs_sk_monk' not in head: head = head.rstrip() + '\n// monk moves (arm.mv mend fk tl ck ls fl hf wf df ds): tools/player_dirs_sk_monk.py (after player_dirs_monk.py).\n'
    open(out, 'w').write(head + 'const PLAYER_DIRS=' + json.dumps(D, separators=(',', ':')) + ';\n'); print('wrote', out, os.path.getsize(out) // 1024, 'KB')


if __name__ == '__main__': main(sys.argv[1] if len(sys.argv) > 1 else SRC)
