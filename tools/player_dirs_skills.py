"""Card P8b (Art 1, Dec 15): skills in 8 directions, class by class. Pilot: the Warrior's weapon moves, each its own drawing
(PLAYER_DIRS.warrior.arm.sk[ability id], played by p8Pose in js/render.js) instead of the old shared side thrust, where the sword
changed hands. Same bodies, sword arm rules and steel trail as his approved swing. Looks only: every first beat lasts exactly
ATK_T.warrior.skill[0] (0.28 s), when the hit lands.
  bash   he pulls the shield in, then drives it at the enemy with his weight behind it; the sword stays back out of the way
  ham    a low cut across the legs: he drops, the blade sweeps flat at shin height
  cleave one huge swing across his whole front; whirl (the Whirlwind upgrade) a full spin
  throw  sword on his back, an overarm throw with the right hand, a real stone in the air
  wtaunt shield held up, two bangs on it (from behind: the shield shaken at them)
  mv p1 p2 p3: bare fists: straight right, low right, left cross
Run: python3 tools/player_dirs_skills.py <out.js>   (no path = the game's own file, after the owner's OK)"""
import copy, json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from player_dirs_group1 import ORDER, SRC, line

KEYS = ['e', 'se', 's', 'sw', 'w', 'nw', 'n', 'ne']
RS = {'e': (7, 8), 'se': (4, 8), 's': (4, 8), 'sw': (4, 8), 'w': (7, 8), 'nw': (10, 8), 'n': (10, 8), 'ne': (10, 8)}   # right shoulder
LS = {'e': (8, 8), 'se': (10, 8), 's': (10, 8), 'sw': (10, 8), 'w': (6, 8), 'nw': (4, 8), 'n': (4, 8), 'ne': (4, 8)}    # left shoulder
LEAN = {'e': (1, 0), 'se': (1, 0), 's': (0, 1), 'sw': (-1, 0), 'w': (-1, 0), 'nw': (-1, 0), 'n': (0, -1), 'ne': (1, 0)}
LEG = {'e': 1, 'se': 1, 's': 1, 'sw': 2, 'w': 1, 'nw': 1, 'n': 1, 'ne': 2}


def tops(sw):
    """His body rows 0-12 without the sword arm (from the swing) and without either arm."""
    T, T2 = {}, {}
    for v in ORDER:
        t = sw['v'][v]['top']; T[v] = t; u = [list(r) for r in t]
        for y in (7, 8, 9):
            if v in ('s', 'se', 'sw') and u[y][10] in 'sdx': u[y][10] = 'N'
            if v in ('n', 'ne', 'nw') and u[y][4] in 'sdx': u[y][4] = 'H'
            if v in ('n', 'ne', 'nw') and u[y][5] == 'd': u[y][5] = 'n'
        if v in ('s', 'se', 'sw'): u[10][10] = 'k'; u[10][11] = '.'
        if v in ('n', 'ne', 'nw'): u[10][4] = 'k'; u[10][3] = '.'
        if v == 'w': u[10][7] = 'y'
        T2[v] = [''.join(r) for r in u]
    return T, T2


def add(p, s): return (p[0] + s[0], p[1] + s[1])


def right(v, fist, deg, f, s=(0, 0), l=0, h=0, t=None, **k):
    b = {'a': line(add(RS[v], s), add(fist, s)), 'd': deg, 'f': f, 's': list(s), 'l': l}
    if h: b['h'] = 1
    if t is not None: b['t'] = t
    b.update(k); return b


# ---------- Shield Bash. (shield form, x, y of the hand, in front) pulled in / driven out; the sword: (fist, angle, front, behind) ----------
BASH = {'e': (('side', 9, 10, 1), ('side', 15, 10, 1), ((4, 9), -117, 1, 0)), 'se': (('face', 10, 10, 1), ('face', 13, 13, 1), ((2, 8), -27, 0, 0)),
        's': (('face', 9, 10, 1), ('face', 8, 15, 1), ((2, 8), -18, 0, 0)), 'sw': (('face', 9, 10, 1), ('face', 1, 13, 1), ((1, 8), -27, 0, 0)),
        'w': (('sidew', 5, 10, 1), ('sidew', -1, 10, 1), ((9, 10), 117, 0, 1)), 'nw': (('back', 3, 9, 0), ('back', 0, 4, 0), ((12, 9), 135, 1, 0)),
        'n': (('back', 5, 7, 0), ('back', 6, 0, 0), ((13, 9), 162, 1, 0)), 'ne': (('back', 5, 7, 0), ('back', 14, 3, 0), ((12, 10), 198, 1, 0))}


def bash(T, T2):
    o = {}
    for v in ORDER:
        a, b, (fist, deg, f, h) = BASH[v]; L = LEAN[v]; back = (-L[0], 0); mid = (round(a[1] * .4 + b[1] * .6), round(a[2] * .4 + b[2] * .6))

        def beat(form, x, y, fr, s, l):
            q = right(v, fist, deg, f, s, l, h); q['o'] = [form, x, y, fr, 0]
            q['a2'] = line(add(LS[v], s), add((x, y), s)); q['f2'] = fr
            if not fr: q['h2'] = 1
            return q
        o[v] = {'top': T[v], 'top2': T2[v], 'b': [beat(*a, back, 0), beat(*b, L, LEG[v]), beat(b[0], mid[0], mid[1], b[3], (0, 0), LEG[v])]}
    return {'T': [0.28, 0.1, 0.12], 'v': o}


# ---------- Hamstring: low and flat. (fist, angle, front, arm behind, trail back to) wind / cut / through ----------
HAM = {'e': (((4, 11), 252, 1, 0, None), ((11, 13), 117, 1, 0, 215), ((12, 12), 72, 1, 0, 135)),
       'se': (((1, 10), 225, 0, 0, None), ((6, 14), 153, 1, 0, 240), ((10, 13), 108, 1, 0, 170)),
       's': (((0, 10), 252, 0, 0, None), ((4, 14), 198, 1, 0, 262), ((9, 13), 117, 1, 0, 195)),
       'sw': (((6, 10), 135, 1, 0, None), ((3, 14), 207, 1, 0, 130), ((0, 12), 252, 0, 0, 200)),
       'w': (((9, 11), 108, 0, 1, None), ((3, 13), 243, 0, 0, 145), ((1, 12), 288, 0, 0, 225)),
       'nw': (((13, 9), 72, 0, 0, None), ((6, 11), 297, 0, 1, 380), ((2, 12), 252, 0, 1, 310)),
       'n': (((13, 9), 90, 0, 0, None), ((12, 7), 27, 0, 0, 90), ((4, 8), 297, 0, 1, 380)),
       'ne': (((10, 9), -18, 0, 0, None), ((13, 9), 63, 1, 0, -20), ((12, 12), 117, 1, 0, 45))}


def ham(T):
    o = {}
    for v in ORDER:
        L = LEAN[v]; low = (L[0], 1); B = []
        for i, (fist, deg, f, h, t) in enumerate(HAM[v]): B.append(right(v, (fist[0], fist[1] - (1 if i else 0)), deg, f, low if i else (-L[0], 1), LEG[v] if i else 0, h, t))
        o[v] = {'top': T[v], 'b': B}
    return {'T': [0.28, 0.08, 0.14], 'v': o}


# ---------- Cleave (owner, Dec 15: "do a big cleave and save whirlwind for the upgrade"): one huge swing from far right to far
# left, the whole front half of the circle, with a wide trail. Whirlwind ('whirl', the level 12 upgrade) is the full spin: two
# eighths at a time from whichever way he already faces, never turning to the target ("it's a 360 anyways, some fun flavor").
OUT = {'e': ((12, 9), 90, 1, 0), 'se': ((7, 12), 135, 1, 0), 's': ((4, 12), 180, 1, 0), 'sw': ((1, 11), 225, 1, 0), 'w': ((1, 9), 270, 0, 0),
       'nw': ((4, 5), 315, 0, 1), 'n': ((12, 4), 360, 0, 0), 'ne': ((13, 7), 45, 1, 0)}
FACE = {'n': 0, 'ne': 45, 'e': 90, 'se': 135, 's': 180, 'sw': 225, 'w': 270, 'nw': 315}


def reach(v, deg, r=5):
    """Where the fist is when the blade points at deg: out from his chest that way, never further than an arm from his shoulder."""
    a = math.radians(deg); x, y = 7 + math.sin(a) * r, 9 - math.cos(a) * r * 0.8; S = RS[v]; dx, dy = x - S[0], y - S[1]; n = math.hypot(dx, dy)
    if n > 6: x, y = S[0] + dx * 6 / n, S[1] + dy * 6 / n
    return round(x), round(y)


def cleave(T):
    o = {}
    for v in ORDER:
        D = FACE[v]; L = LEAN[v]; B = []
        for k, (off, back, s, l) in enumerate([(118, None, (-L[0], 0), 0), (50, 118, L, LEG[v]), (-18, 62, L, LEG[v]), (-72, 0, L, LEG[v])]):
            deg = (D + off) % 360; up = deg < 80 or deg > 280
            front = 1 if v == 'e' else 0 if up or (v == 'w' and k == 0) or v in ('n', 'nw') and deg > 180 else 1
            hide = 1 if v in ('w', 'nw') and not front else 1 if v == 'n' and deg > 180 else 0
            if v in ('s', 'se') and front and k == 3: front = 2
            b = right(v, reach(v, deg), deg, front, s, l, hide, None if back is None else deg + (back - off))
            if back is not None: b['tw'] = 1
            B.append(b)
        o[v] = {'top': T[v], 'b': B}
    return {'T': [0.28, 0.06, 0.07, 0.16], 'v': o}


def whirl(T, sw):
    o = {}; n = 8
    for v in ORDER:
        wind = copy.deepcopy(sw['v'][v]['b'][0]); fist, deg, f, h = OUT[v]
        spin = [right(v, fist, deg, f, (0, 0), 1 + k % 2, h, deg - 100, tw=1) for k in range(n)]
        o[v] = {'top': T[v], 'b': [wind] + spin + [right(v, fist, deg, f, (0, 0), 0, h)]}
    return {'T': [0.28] + [0.045] * n + [0.12], 'turn': [0] + [k for k in range(n)] + [0], 'free': 1, 'v': o}


# ---------- Throw Stone: (fist drawn back, fist at release, fist after, front, behind). Owner, Dec 15: "have him put his sword on his
# back when he does the throw": hilt over the right shoulder, blade down his back (seen whole from behind, its ends from the front).
STONE = {'e': ((3, 4), (12, 5), (12, 11), 1, 0), 'se': ((1, 4), (6, 8), (8, 13), 1, 0), 's': ((0, 4), (3, 11), (6, 14), 1, 0), 'sw': ((5, 3), (0, 8), (2, 13), 1, 0),
         'w': ((10, 4), (1, 5), (2, 11), 0, 1), 'nw': ((13, 4), (5, 1), (3, 5), 0, 1), 'n': ((13, 5), (11, 0), (9, 4), 0, 0), 'ne': ((9, 4), (13, 2), (14, 8), 1, 0)}
REST = {'e': [3, 6, 180, 0], 'se': [2, 6, 153, 0], 's': [2, 6, 153, 0], 'sw': [2, 6, 153, 0], 'w': [11, 6, 180, 0], 'nw': [11, 6, 207, 1], 'n': [11, 6, 207, 1], 'ne': [11, 6, 207, 1]}


def throw(T):
    o = {}
    for v in ORDER:
        bk, rel, aft, f, h = STONE[v]; L = LEAN[v]

        def beat(p, s, l, stone):
            w = REST[v]; b = {'a': line(add(RS[v], s), add(p, s)), 'f': f, 's': list(s), 'l': l, 'w': [w[0] + s[0], w[1] + s[1], w[2], w[3]]}
            if h: b['h'] = 1
            if stone:
                x, y = add(p, s); b['x'] = [[x, y - 1, '#a8a6b0'], [x + 1, y - 1, '#7a7882'], [x, y - 2, '#7a7882'], [x + 1, y - 2, '#7a7882']]
                b['x'] += [[x + i, y + j, '#14121a'] for i, j in ((-1, -1), (-1, -2), (2, -1), (2, -2), (0, -3), (1, -3))]
            return b
        o[v] = {'top': T[v], 'b': [beat(bk, (-L[0], 0), 0, 1), beat(rel, L, LEG[v], 0), beat(aft, L, LEG[v], 0)]}
    return {'T': [0.28, 0.1, 0.14], 'v': o}


# ---------- Taunt. Owner, Dec 15: "have him hold up his shield", and the sword must never look like it hits the monster. Shield
# held up high and kept there. In every direction he bangs the sword on it twice (owner, Dec 15: also on the top row). From behind the
# blade goes flat across over his head and in behind the raised shield: it strikes the shield's front, which faces away from us
# (owner, Dec 15), and the shield jolts a pixel toward us.
# view: shield (form, x, y, in front), sword ready (fist, angle), on the shield (fist, angle, front)
CALL = {'e': (('side', 14, 7, 1), ((4, 10), -27), ((10, 10), 18, 2)), 'se': (('face', 14, 7, 1), ((2, 9), -27), ((4, 10), 63, 2)), 's': (('face', 13, 7, 1), ((2, 9), -27), ((3, 10), 63, 2)),
        'sw': (('face', 14, 7, 1), ((2, 9), -27), ((4, 10), 63, 2)), 'w': (('sidew', 0, 7, 1), ((10, 10), 27), ((4, 10), -18, 2)),
        'nw': (('back', 1, -1, 1), ((14, 6), 45), ((12, 0), -78, 0)), 'n': (('back', 1, -1, 1), ((14, 6), 45), ((12, 0), -78, 0)), 'ne': (('back', 1, -1, 1), ((14, 8), 108), ((12, 0), -78, 0))}


def taunt(T, T2):
    o = {}
    for v in ORDER:
        (form, x, y, fr), (fist, deg), hit = CALL[v]

        def beat(bang, dy=0):
            f, d, ft = hit if bang else (fist, deg, 1 if v in ('e', 'w', 'n', 'ne', 'nw') else 0)
            dy = 1 if bang and form == 'back' else 0; b = right(v, f, d, ft); b['o'] = [form, x, y + dy, fr, 0]; b['a2'] = line(LS[v], (x, y + dy)); b['f2'] = fr
            return b
        o[v] = {'top': T[v], 'top2': T2[v], 'b': [beat(0), beat(1), beat(0), beat(1), beat(0)]}
    return {'T': [0.28, 0.1, 0.11, 0.1, 0.2], 'v': o}


# ---------- bare fists (2x2 skin, top-left pixel): drawn back, straight, low; left: drawn back, cross ----------
P_R = {'e': ((3, 9), (13, 7), (13, 10)), 'se': ((1, 9), (10, 10), (9, 12)), 's': ((1, 9), (4, 12), (6, 13)), 'sw': ((3, 10), (0, 10), (0, 12)),
       'w': ((9, 8), (0, 7), (0, 10)), 'nw': ((12, 8), (0, 3), (0, 6)), 'n': ((13, 8), (11, 1), (12, 3)), 'ne': ((11, 10), (14, 3), (14, 6))}
P_L = {'e': ((8, 9), (14, 7)), 'se': ((11, 9), (13, 11)), 's': ((12, 9), (8, 12)), 'sw': ((11, 9), (2, 11)),
       'w': ((9, 9), (-1, 8)), 'nw': ((2, 9), (-1, 4)), 'n': ((1, 8), (2, 1)), 'ne': ((1, 9), (13, 2))}


def punch(T, bare, left, low=0):
    o = {}
    for v in ORDER:
        S = (LS if left else RS)[v]; q = (P_L if left else P_R)[v]; hit = q[1 + low]; L = LEAN[v]
        hide = v in (('e', 'ne') if left else ('w', 'nw')); front = 0 if hide or (v == 'n') else 1
        mid = (round((hit[0] + q[0][0]) / 2), round((hit[1] + q[0][1]) / 2)); K = {'a': 'a2', 'f': 'f2', 'h': 'h2'} if left else {'a': 'a', 'f': 'f', 'h': 'h'}

        def beat(p, s, l):
            x, y = add(p, s); sh = add(S, s); near = min(((x + i, y + j) for i in (0, 1) for j in (0, 1)), key=lambda t: (t[0] - sh[0]) ** 2 + (t[1] - sh[1]) ** 2)
            b = {'a': line(sh, near), 'f': front, 's': list(s), 'l': l, 'p': [[x, y, 'S'], [x + 1, y, 'S'], [x, y + 1, 's'], [x + 1, y + 1, 's']]}
            if hide: b['h'] = 1
            return b
        o[v] = {'top': bare['r' if left else 'l'][v], 'b': [beat(q[0], (0, 0), 0), beat(hit, L, LEG[v]), beat(mid, (0, 0), LEG[v])]}
    return {'T': [0.2, 0.08, 0.1], 'v': o}


def one_arm(D, v, keep):
    """The empty-handed body (both arms drawn at his sides) keeping only one: 'l' or 'r'."""
    t = [list(r) for r in D[v]['s'][:13]]; front = v in ('s', 'se', 'sw'); viewer_left = (keep == 'r') == front   # his right is the viewer's left from the front
    if v in 'ew':
        near = 'r' if v == 'e' else 'l'
        if keep != near:
            for y in (7, 8, 9): t[y] = list('....kHnnnNk....')
            t[10][7] = 'y'
        return [''.join(r) for r in t]
    for y in (7, 8, 9, 10):
        xs = [x for x, c in enumerate(t[y]) if c != '.']; a, b = xs[0], xs[-1]
        if viewer_left:   # drop the one on the viewer's right
            if y == 10: t[y][b] = '.'; t[y][b - 1] = 'k'
            else: t[y][b - 1] = 'N'
        else:
            if y == 10: t[y][a] = '.'; t[y][a + 1] = 'k'
            else: t[y][a + 1] = 'H'
    return [''.join(r) for r in t]


def shield_forms(O):
    """Extra pictures of every Round shield look: seen from his side while he drives it forward (side = facing east, sidew =
    west: rim and planks, the boss sticking out) and its plain inner face from behind (back)."""
    out = {'side': [], 'sidew': [], 'back': []}
    for L in O['warrior']['looks']:
        g = L['g']; n = len(g); hy = next(i for i, r in enumerate(g) if 'H' in r); boss = 'g' if 'g' in L['p'] else 'b'; by = next(i for i, r in enumerate(g) if boss in r)
        rim = lambda y: next(c for c in g[y] if c not in '.H')
        E = [('H' if y == hy else rim(y)) + ('p' if 0 < y < n - 1 else '.') + (boss if y == by else '.') for y in range(n)]
        out['side'].append(E); out['sidew'].append([r[::-1] for r in E])
        out['back'].append([r.replace('x', 'p').replace(boss, 'q') for r in g])
    return out


def build(D, O):
    d = copy.deepcopy(D['warrior']); A = d['arm']; T, T2 = tops(A['sw']); bare = {k: {v: one_arm(d, v, k) for v in ORDER} for k in 'lr'}
    A['sh'].update(shield_forms(O)); p1 = punch(T, bare, 0)
    A['sk'] = {'bash': bash(T, T2), 'ham': ham(T), 'cleave': cleave(T), 'whirl': whirl(T, A['sw']), 'throw': throw(T), 'wtaunt': taunt(T, T2)}
    A['mv'] = {'p1': p1, 'p2': punch(T, bare, 0, 1), 'p3': punch(T, bare, 1), 'main': p1}
    for m in list(A['sk'].values()) + list(A['mv'].values()):
        for v, t in m['v'].items():
            for k in ('top', 'top2'):
                if k in t: assert len(t[k]) == 13 and all(len(r) == 15 for r in t[k]), (v, t[k])
            assert len(t['b']) == len(m['T'])
    return d


def main(out):
    import subprocess
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    head, body = open(SRC).read().split('const PLAYER_DIRS=', 1); D = json.loads(body.rstrip().rstrip(';'))
    O = json.loads(subprocess.check_output(['node', '-e', "const s=require('fs').readFileSync(process.argv[1],'utf8').replace(/^const /gm,'global.');(0,eval)(s);process.stdout.write(JSON.stringify(OFFHAND_LOOKS))",
                                            os.path.join(root, 'js/data/offhands.js')]))
    D['warrior'] = build(D, O)
    if 'player_dirs_skills' not in head: head = head.rstrip() + '\n// arm.sk (each skill its own move, by ability id): tools/player_dirs_skills.py.\n'
    open(out, 'w').write(head + 'const PLAYER_DIRS=' + json.dumps(D, separators=(',', ':')) + ';\n'); print('wrote', out, os.path.getsize(out) // 1024, 'KB')


if __name__ == '__main__': main(sys.argv[1] if len(sys.argv) > 1 else SRC)
