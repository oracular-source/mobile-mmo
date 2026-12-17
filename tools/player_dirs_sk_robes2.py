"""Card P8b, robes 2 (Art 1, Dec 15): one signature spell each for the Magician, the Druid and the Shaman, its own body move in
8 directions. Every other spell keeps the shared cast hold (arm.cx). Bodies, heads and shoulders come from each class's own tool.
  detonate  (Magician, arm.sk / ske) scepter tucked in his belt, his right hand thrust out toward the pet, closed slowly into a
            fist that lights up, then flung open. rel = when the hand opens (the light peaks there, js/anim.js spellLight)
  root      (Druid, arm.cs / cse: the ten cast-hold beats) 0 crook up, 3/4 down in a crouch with the crook's foot driven into the
            ground on the enemy's side, grinding; 5 a hard twist that levers it over. He holds it higher up the shaft (r) and its
            end is in the ground (bt), so it never crosses his face. Bare: his open hand pressed to the ground, then twisted
  totem     (Shaman, arm.sk / ske) spear on his back; his left hand lifts the totem high, then both hands slam it into the ground
            in front of him. From behind it goes down beside him on the side of his left hand, or it would be hidden by his body
Run: python3 tools/player_dirs_sk_robes2.py <out.js>   (no path = the game's own file, after the owner's OK)"""
import copy, json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import player_dirs_magician as MG, player_dirs_shaman as SH
from player_dirs_group1 import ORDER, SRC, SHOULDER, line
from player_dirs_skills import REST

# a robe in a crouch: the upper body comes down and the hem spreads on the ground (rows 13-17)
POOL = ["..kHnnnnNNNdk..", ".kHnNnnnNnNddk.", ".kkHnnnnNNddkk.", "...kkOOkOOkk...", ".....kk.kk....."]
EPOOL = ["..kHnnnnnNdk...", ".kHnnNnnNNdk...", ".kkHnnnnNddkk..", "...kkOOOOkk....", ".....kkkk......"]
POOLS = {v: EPOOL if v == 'e' else [r[::-1].translate(str.maketrans('Hd', 'dH')) for r in EPOOL] if v == 'w' else POOL for v in ORDER}
WAY = {'e': (1, 0), 'se': (1, 1), 's': (0, 1), 'sw': (-1, 1), 'w': (-1, 0), 'nw': (-1, -1), 'n': (0, -1), 'ne': (1, -1)}


def add(a, b): return (a[0] + b[0], a[1] + b[1])


def palm(q, c='Ss'): x, y = q; return [[x, y, c[0]], [x + 1, y, c[0]], [x, y + 1, c[1]], [x + 1, y + 1, c[1]]]


def near(q, S): return min(((q[0] + i, q[1] + j) for i in (0, 1) for j in (0, 1)), key=lambda t: (t[0] - S[0]) ** 2 + (t[1] - S[1]) ** 2)


# ---------- Magician: Detonate ----------
REACH = {'e': (14, 10), 'se': (7, 14), 's': (4, 14), 'sw': (0, 13), 'w': (-1, 10), 'nw': (-1, 5), 'n': (13, 3), 'ne': (15, 6)}   # the hand, its top-left pixel
TUCK = {'s': [2, 13, -20, 0], 'se': [2, 13, -20, 0], 'sw': [2, 13, -20, 0], 'e': [4, 13, -35, 0], 'w': [10, 13, 35, 0],
        'n': [9, 12, 90, 1], 'ne': [9, 12, 90, 1], 'nw': [9, 12, 90, 1]}   # from behind it lies through his belt, clear of the raised hand
HOT, MID, RED = '#ffe08a', '#ff9a4a', '#ff5a2a'


def spread(q, w):
    """Fingers flung open past the palm, and sparks beyond them, the way he points."""
    cx, cy = q[0] + 0.5, q[1] + 0.5; n = math.hypot(*w); ux, uy = w[0] / n, w[1] / n
    at = lambda f, s: [round(cx + ux * f - uy * s), round(cy + uy * f + ux * s)]
    return [at(1.6, 0) + ['S'], at(1.3, 1.7) + ['S'], at(1.3, -1.7) + ['S']], [at(3.4, 0) + [HOT], at(3, 2.6) + [MID], at(3, -2.6) + [MID], at(4.6, 1.5) + [RED], at(4.6, -1.5) + [RED]]


def detonate():
    T = {v: t['top'] for v, t in MG.casts()['v'].items()}; o = {}
    for v in ORDER:
        w = WAY[v]; f = 1 if v in ('e', 'se', 's', 'sw', 'ne') else 0; S = MG.WZ.SHOULDER[v]

        def beat(q, lean=0, pts=None, x=None):
            s = (w[0] * lean, 0); q = add(q, s); S1 = add(S, s)   # he only leans sideways: his belt is the last row of the upper body
            b = {'a': line(S1, near(q, S1)), 'f': f, 's': list(s), 'l': 0, 'p': palm(q) + (pts(q) if pts else []), 'w': [TUCK[v][0] + s[0]] + TUCK[v][1:]}
            if not f and v in ('w', 'nw'): b['h'] = 1
            if x: b['x'] = x(q)
            return b
        q = REACH[v]; far = (q[0], q[1] + w[1]); back = (q[0] - w[0], q[1] - w[1])
        lit = lambda c: lambda q: [[t[0], t[1], c[0] if t[2] == 'S' else c[1]] for t in palm(q)]
        o[v] = {'top': T[v], 'b': [beat(q, 0, lambda q: spread(q, w)[0][:1]), beat(back, 0, None, lit((MID, RED))), beat(back, 0, None, lit((HOT, MID))),
                                   beat(far, 1, lambda q: spread(q, w)[0], lambda q: spread(q, w)[1]), beat(far, 1, lambda q: spread(q, w)[0])]}
    return {'T': [0.08, 0.09, 0.09, 0.14, 0.12], 'arm': 'n', 'glow': 1, 'rel': 0.26, 'v': o}


def point(cx):
    """The shared aimed cast as a quick move: raised, pointed and shaken, snapped forward as the pet blows up."""
    m = {'T': [0.07, 0.06, 0.06, 0.07, 0.14, 0.12], 'glow': 1, 'rel': 0.26, 'v': {v: dict(t, b=[copy.deepcopy(t['b'][i]) for i in (0, 3, 4, 3, 5, 0)]) for v, t in cx['v'].items()}}
    if 'arm' in cx: m['arm'] = cx['arm']
    return m


# ---------- Druid: Rootgrip ----------
DOWN = 3
# driven in: (fist, angle, pixels past the fist, pixels below it, in front, arm behind him); then the twist the same way
DRIVE = {'e': (((14, 12), 14, 9, 5, 1, 0), ((15, 13), 45, 9, 5, 1, 0)), 'w': (((0, 12), -14, 9, 5, 0, 1), ((-1, 13), -45, 9, 5, 0, 1)),
         's': (((1, 13), -14, 9, 5, 1, 0), ((-1, 14), -45, 9, 5, 1, 0)), 'se': (((7, 13), -40, 3, 8, 1, 0), ((10, 13), -14, 3, 7, 1, 0)),
         'sw': (((1, 13), 40, 3, 8, 1, 0), ((-2, 13), 14, 3, 7, 1, 0)), 'n': (((15, 8), -14, 9, 4, 0, 0), ((15, 8), 27, 9, 4, 0, 0)),
         'ne': (((15, 8), -14, 9, 4, 1, 0), ((16, 8), 45, 9, 4, 1, 0)), 'nw': (((-2, 7), -14, 9, 4, 0, 1), ((-2, 7), -45, 9, 4, 0, 1))}
PRESS = {'e': (13, 15), 'w': (0, 15), 's': (3, 17), 'se': (7, 17), 'sw': (0, 16), 'n': (14, 9), 'ne': (15, 10), 'nw': (-2, 9)}
SOIL, LEAF, DARK = '#9b7b3a', '#6f9a3e', '#6b4f2a'


def soil(p, big):
    x, y = p; a = [[x - 1, y, DARK], [x + 1, y, SOIL], [x, y + 1, DARK]]
    return a + ([[x - 2, y - 1, LEAF], [x + 2, y - 2, SOIL], [x - 3, y, SOIL], [x + 3, y, LEAF], [x + 1, y - 3, LEAF]] if big else [[x - 2, y - 1, LEAF]])


def root(A):
    cs, cse = {}, {}
    for v in ORDER:
        L = WAY[v][0]; st = {'lg': POOLS[v], 'l': 0}; up, upe = A['cx']['v'][v], A['cxe']['v'][v]; ten = lambda b0, aim, shake, snap: [b0, b0, b0, aim, shake, snap] + [b0] * 4

        def crook(k, jit=0):
            (fist, deg, r, bt, f, h), s = DRIVE[v][k], (L * k, DOWN); S = add(SHOULDER[v], s); a = deg * math.pi / 180; m = max(abs(math.sin(a)), abs(math.cos(a)))
            foot = (round(fist[0] - math.sin(a) / m * bt), round(fist[1] + math.cos(a) / m * bt)); fist = (fist[0] + jit, fist[1])
            b = dict(st, a=line(S, fist), d=deg, r=r, bt=bt, f=f, s=list(s), x=soil(foot, k))
            if h: b['h'] = 1
            return b

        def hand(k, jit=0):
            s = (L, DOWN + 1); S = add(SHOULDER[v], s); q = add(PRESS[v], (jit + L * k, 0)); f = 1 if v in ('e', 'se', 's', 'sw', 'ne') else 0
            p = palm(q) if not k else [[q[0] - 1, q[1], 'S'], [q[0], q[1], 'S'], [q[0] + 1, q[1], 'S'], [q[0] + 2, q[1], 'S'], [q[0], q[1] + 1, 's'], [q[0] + 1, q[1] + 1, 's']]   # twisted: fingers dug in wide
            b = dict(st, a=line(S, near(q, S)), p=p, f=f, s=list(s), x=[t for t in soil((q[0] + (0 if L < 0 else 1), q[1] + 1), k) + ([[q[0] - 3, q[1] + 1, SOIL], [q[0] + 4, q[1] + 1, SOIL], [q[0] - 2, q[1] + 2, DARK], [q[0] + 3, q[1] + 2, DARK]] if k else [[q[0] + 2, q[1] + 2, SOIL]]) if [t[0], t[1]] not in [u[:2] for u in p]])
            if not f and v in ('w', 'nw'): b['h'] = 1
            return b
        cs[v] = {'top': up['top'], 'b': ten(up['b'][2], crook(0), crook(0, 1), crook(1))}
        cse[v] = {'top': upe['top'], 'b': ten(upe['b'][2], hand(0), hand(0, 1), hand(1))}
    return {'arm': 'n', 'v': cs}, {'arm': 'n', 'v': cse}


# ---------- Shaman: Venom Totem ----------
LS = SH.LSH   # his left shoulder
# lifted: (the totem's grip, in front, arm behind him); planted: (grip, its arm in front, hidden; the right hand on the shaft, in front, hidden)
LIFT = {'s': ((15, 3), 1, 0), 'se': ((15, 3), 1, 0), 'sw': ((15, 3), 1, 0), 'w': ((12, 1), 1, 0), 'e': ((13, 2), 0, 1), 'n': ((-1, 3), 0, 0), 'ne': ((-1, 3), 0, 0), 'nw': ((-1, 3), 0, 0)}
PLANT = {'s': ((7, 18), 1, 0, (7, 16), 1, 0), 'se': ((11, 18), 1, 0, (10, 17), 1, 0), 'sw': ((3, 18), 1, 0, (3, 16), 1, 0), 'e': ((14, 15), 1, 1, (14, 13), 1, 0),
         'w': ((0, 15), 1, 0, (0, 13), 0, 1), 'n': ((0, 11), 0, 0, (1, 9), 0, 1), 'nw': ((-1, 11), 0, 0, (0, 9), 0, 1), 'ne': ((14, 11), 0, 1, (14, 9), 0, 0)}
GREEN, PALE, DUST = '#7a9a3a', '#9be37a', '#8a7a5a'


def noarms(v): return SH.top(v, 'topL') if v == 'w' else SH.top(v, 'top') if v == 'e' else [
    r if y not in (8, 9, 10) else SH.top(v, 'topL')[y][:8] + SH.top(v, 'top')[y][8:] if v in ('n', 'ne', 'nw') else SH.top(v, 'top')[y][:8] + SH.top(v, 'topL')[y][8:] for y, r in enumerate(SH.top(v, 'top'))]


def totem(bare):
    o = {}
    for v in ORDER:
        R = SHOULDER[v]; (lg, lf, lh), (pg, pf, ph, rf, f, h) = LIFT[v], PLANT[v]; rest = REST[v]

        def beat(s, g, f2, h2, fist=None, f=0, h=0, x=None, **k):
            b = dict({'a2': line(add(LS[v], s), g), 'f2': f2, 's': list(s), 'l': 0, 'w': [rest[0] + s[0], rest[1] + s[1], rest[2], rest[3]]}, **k)
            if h2: b['h2'] = 1
            if fist: b.update(a=line(add(R, s), fist), f=f)
            if fist and h: b['h'] = 1
            if x: b['x'] = x; b['xb'] = 1
            return b
        gx, gy = lg; light = [[gx - 3, gy - 4, GREEN], [gx + 3, gy - 5, PALE], [gx, gy - 8, GREEN], [gx + 3, gy - 2, GREEN]]
        if bare:
            hi = {'e': (3, 2), 'w': (1, 2)}.get(v, (-1, 2) if R[0] < 7 else (14, 2)); up = beat((0, -1), lg, lf, lh, hi, 0, 1 if v in 'w' else 0); up['p'] = palm((hi[0] - (R[0] >= 7 and v != 'e'), hi[1] - 1)) + ([] if lh else palm((gx - (gx > 7), gy - 1)))
        else: up = beat((0, -1), lg, lf, lh, x=light, tp=SH.top(v, 'topL'))
        px, py = pg; fy = py + 1
        dust = lambda w: [[px - w - 1, fy + 1, DUST], [px + w, fy + 1, DUST]] + [[px - w, fy, DUST], [px + w, fy, DUST], [px - w - 1, fy - 1, GREEN], [px + w + 1, fy - 1, PALE]] + ([[px - w - 2, fy, DUST], [px + w + 2, fy + 1, DUST], [px + w, fy - 3, GREEN]] if w > 2 else [])

        def down(w):
            b = beat((WAY[v][0], 2), pg, pf, ph, rf, f, h, dust(w), lg=POOLS[v])
            if bare: b['a'] = line(add(R, b['s']), (px - 1 if R[0] < 7 else px + 1, py - 1)); b['p'] = palm((px - 2, py - 1)) + palm((px + 1, py - 1))
            return b
        o[v] = {'top': noarms(v), 'top2': noarms(v), 'b': [up, down(2), down(3)]}
    return {'T': [0.26, 0.1, 0.22], 'arm': 'n', 'free': 1, 'v': o}


def build(D, O):
    for c in ('magician', 'druid', 'shaman'): D[c] = copy.deepcopy(D[c])
    A = D['magician']['arm']
    for g, cx in (('sk', A['cx']), ('ske', A['cxe'])): A.setdefault(g, {})['detonate'] = point(cx)   # owner, Dec 16: just use the scepter
    A = D['druid']['arm']; a, b = root(A); A.setdefault('cs', {})['root'] = a; A.setdefault('cse', {})['root'] = b
    A = D['shaman']['arm']; A.setdefault('sk', {})['totem'] = totem(0); A.setdefault('ske', {})['totem'] = totem(1)
    for c in ('magician', 'druid', 'shaman'):
        A = D[c]['arm']
        for g in ('sk', 'ske', 'cs', 'cse'):
            for k, m in A.get(g, {}).items():
                for v, t in m['v'].items():
                    assert len(t['b']) == (len(m['T']) if 'T' in m else 10), (c, k, v)
                    for rows, n in [(t[q], 13) for q in ('top', 'top2') if q in t] + [(b[q], n) for b in t['b'] for q, n in (('tp', 13), ('lg', 5)) if q in b]:
                        assert len(rows) == n and all(len(r) == 15 for r in rows), (c, k, v, rows)


def main(out):
    head, body = open(SRC).read().split('const PLAYER_DIRS=', 1); D = json.loads(body.rstrip().rstrip(';')); build(D, None)
    if 'player_dirs_sk_robes2' not in head: head = head.rstrip() + '\n// magician, druid, shaman signature spells: tools/player_dirs_sk_robes2.py (after their own tools).\n'
    open(out, 'w').write(head + 'const PLAYER_DIRS=' + json.dumps(D, separators=(',', ':')) + ';\n'); print('wrote', out, os.path.getsize(out) // 1024, 'KB')


if __name__ == '__main__': main(sys.argv[1] if len(sys.argv) > 1 else SRC)
