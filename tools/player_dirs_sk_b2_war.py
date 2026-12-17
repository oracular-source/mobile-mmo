"""Card P8b, batch 2 (Art 1, Dec 16): the Warrior's two skills that had no pose, and two upgrades' looks, in 8 directions. Same body,
arms and shield pictures as tools/player_dirs_skills.py.
  cs.bandage  his 2 s cast bar: down on one knee, sword laid on the ground on one side, shield standing against him on the other. His left
              arm is held out at shoulder height and a white band grows on it, one turn at a time (three): the right hand goes over the top
              once a turn and holds in between, the loose end hangs. Then one hard tug on the knot, and he stands up (end).
              at = when each beat starts, as a share of the bar; dull = made by hand, so no light and no sparks (js/anim.js dullCast)
  stance      one heavy stamp: shield up, then its bottom edge slammed into the ground in front of him, feet wide, weight down behind it,
              sword held back ready. no = the same move with no shield: the sword held crosswise (arm.sk) or the forearms crossed in front of
              his face (arm.ske). dust = where it flies up [x, y from his feet, 1 = only with a shield] (js/anim.js stompDraw)
  sunder      the level 12 Cleave upgrade: one heavy slanted chop, the same as the knights' big hits (skills2 heavy)
  sweep       the level 10 Shield Bash upgrade: the same wind-up, then the shield swung across his whole front
Run: python3 tools/player_dirs_sk_b2_war.py <out.js>   (a draft: the whole drawing file with these added)"""
import copy, json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from player_dirs_group1 import ORDER, SRC, line
from player_dirs_skills import RS, LS, LEAN, LEG, FACE, tops, add, right
from player_dirs_skills2 import heavy
from player_dirs_sk_ranger import KNEE, CROUCH, off

INK, SHADE = '#0b0a0f', '#3a2022'
SKIN, DARK, FIST = '#d9a77c', '#b07f5c', '#f0c99a'
SLEEVE = '#6d4742'
CLOTH, FOLD = '#f6f1e4', '#c9c0ac'
BACKV = ('n', 'ne', 'nw')
LEFTOUT = ('w', 'n', 'ne', 'nw')         # his left arm is on the viewer's left in these
NEARS = [(1, 0), (-1, 0), (0, 1), (0, -1)]


def way(p):
    out = []
    for a, b in zip(p, p[1:]): out += [t for t in (tuple(q) for q in line(a, b)) if t not in out]
    return out


def head(T, dx=0, dy=0):
    """Only his head and collar (rows 0-6) move; the shirt and belt stay over the legs."""
    up = [(('.' * dx + r)[:15] if dx >= 0 else r[-dx:] + '.' * -dx) for r in T[:7]]
    return (['.' * 15] * dy + up[:7 - dy]) + T[7:]


class Pix:
    """Loose pixels laid one over the other, each piece with its own dark edge where it crosses something."""
    def __init__(s): s.P = {}

    def put(s, pts, edge=None, keep=()):
        pts = dict(pts)
        if edge:
            for x, y in list(pts):
                for i, j in NEARS:
                    q = (x + i, y + j)
                    if q not in pts and q not in keep: s.P[q] = edge
        s.P.update(pts); return s

    def out(s, o=(0, 0)): return [[x + o[0], y + o[1], c] for (x, y), c in s.P.items()]


# ---------- Bandage ----------
DOWN = (0, 3)
G_SWORD = {'s': (2, 18, 270), 'se': (2, 18, 270), 'sw': (2, 18, 270), 'e': (9, 20, 90), 'w': (5, 20, 270), 'n': (13, 18, 90), 'ne': (13, 18, 90), 'nw': (13, 18, 90)}
G_SHIELD = {'s': ('face', 15, 16), 'se': ('face', 15, 16), 'sw': ('face', 15, 16), 'e': ('face', 2, 16), 'w': ('face', 12, 16), 'n': ('face', -1, 16), 'ne': ('face', -1, 16), 'nw': ('face', -1, 16)}


def bandage(T2):
    o = {}
    for v in ORDER:
        m = (lambda p: (14 - p[0], p[1])) if v in LEFTOUT else (lambda p: tuple(p)); bk = v in BACKV; side = v in 'ew'; k = 1 if side else 0
        mm = lambda L: [m(p) for p in L]; d = -1 if v in LEFTOUT else 1
        rs = m((6, 8)) if side else m((4, 8)) if not bk else m((3, 8))
        arm = mm([(10, 8), (16, 8)])                                        # held straight out at shoulder height, the fist at the end
        hold, over = m((8, 7)), m((13, 4)); tug = m((3, 8)) if not side else m((5, 8))
        if bk: hold, over, tug = m((10, 7)), m((13, 4)), m((12, 1))

        def beat(turns, where, knot=0, dx=0):
            """turns: how many times round; where: the free hand's place."""
            X = Pix(); A = way(arm); X.put({q: SKIN for q in A[1:]}, INK, keep={tuple(A[0])})
            X.put({A[-1]: FIST, (A[-1][0] - d, A[-1][1]): FIST, (A[-1][0], 9): SKIN, (A[-1][0] - d, 9): SKIN}, INK, keep=set(A))
            cols = [m((13 - i, 0))[0] for i in range(turns)]
            if turns:
                B = {}
                for i, x in enumerate(cols):
                    for y in (7, 8, 9): B[(x, y)] = FOLD if y == 9 or (i % 2 and y == 8) else CLOTH
                X.put(B, INK, keep=set(A))
                e = m((13, 0))[0]; X.put({(e, 10): CLOTH, (e, 11): FOLD})       # the loose end
            at = {'hold': hold, 'over': over, 'tug': tug}[where]; x0 = cols[-1] if turns else m((13, 0))[0]; top = (x0, 8 if knot and not bk else 7)
            S = [q for q in way([at, top])][1:]                              # the strip from his hand to the arm
            if where != 'hold' or turns and not bk: X.put({q: CLOTH for q in S if q not in X.P or where != 'hold'})
            if not bk:
                el = {'hold': (5, 10), 'over': (6, 10), 'tug': (3, 10)}[where] if not side else {'hold': (7, 10), 'over': (9, 9), 'tug': (3, 9)}[where]
                W = way([rs, m(el), at]); up = len(way([rs, m(el)])) if not side else 0; X.put({q: SLEEVE if i < up else SKIN for i, q in enumerate(W)});   # one arm, not two: the upper half is sleeve
                X.P.update({(x, y + 1): SHADE for x, y in W[1:] if (x, y + 1) not in X.P and 3 < x < 11})
            hx = -d
            if not (bk and where == 'hold'): X.put({at: FIST, (at[0] + hx, at[1]): FIST, (at[0], at[1] + 1): SKIN, (at[0] + hx, at[1] + 1): SKIN}, INK if where != 'hold' or bk else SHADE, keep=set(S) | (set(W) if not bk else set()))
            if knot: X.put({(cols[-1], 6): CLOTH, (cols[-1] + d, 5): CLOTH})
            b = {'a2': [list(q) for q in off(way(arm), DOWN)], 'f2': 1, 's': list(DOWN), 'l': 3, 'lg': KNEE[v], 'tp': head(T2[v], dx if where != 'over' else 0, 0), 'x': X.out(DOWN)}
            if bk: b['a'] = off([m((3, 8))], DOWN); b['f'] = 0      # from behind: nothing sticks out on that side (owner, Dec 16: his elbow looked like another arm); the hand only shows as it comes over the top
            w = G_SWORD[v]; s = G_SHIELD[v]; b['w'] = [w[0], w[1], w[2], 1]; b['o'] = [s[0], s[1], s[2] - 3, 1, 0]
            return b

        def low(band):
            """Bending down to lay them on the ground, and the same on the way up."""
            R = mm([(3, 8), (2, 11)]) if not side else mm([(7, 8), (9, 11)]); L = mm([(11, 8), (13, 11)]) if not side else mm([(8, 8), (5, 11)]); s = (0, 2); w = G_SWORD[v]; g = G_SHIELD[v]
            b = {'a': off(way(R), s), 'f': 0 if bk else 1, 'a2': off(way(L), s), 'f2': 0 if bk else 1, 's': list(s), 'l': 3, 'lg': CROUCH, 'tp': head(T2[v], 0, 1),
                 'w': [w[0], w[1] - 2, w[2], 1], 'o': [g[0], g[1], g[2] - 4, 1, 0]}
            return b
        dx = d
        B = [low(0), beat(0, 'hold', 0, dx)]
        for t in (1, 2, 3): B += [beat(t - 1, 'over', 0, dx), beat(t, 'hold', 0, dx)]
        B += [beat(3, 'tug', 1, -d if not bk else 0), low(1)]
        o[v] = {'top': T2[v], 'top2': T2[v], 'b': B}
    return {'v': o, 'at': [0, .06, .14, .2, .38, .44, .62, .68, .86], 'end': {'T': [.1], 'b': [9]}, 'dull': 1}


# ---------- Defensive Stance ----------
# the shield on the ground: form, x, y of its hand mark, in front; the sword held back: fist, angle, in front, arm behind him
PLANT = {'e': ('side', 13, 16, 1), 'se': ('face', 12, 17, 1), 's': ('face', 8, 18, 1), 'sw': ('face', 2, 17, 1), 'w': ('sidew', 1, 16, 1),
         'nw': ('back', 0, 14, 0), 'n': ('back', 2, 12, 0), 'ne': ('back', 14, 14, 0)}
BACK = {'e': ((3, 8), -54, 1, 0), 'se': ((1, 7), -36, 0, 0), 's': ((1, 7), -36, 0, 0), 'sw': ((1, 6), -18, 0, 0), 'w': ((11, 8), 54, 0, 1),
        'nw': ((14, 7), 45, 1, 0), 'n': ((14, 7), 45, 1, 0), 'ne': ((13, 6), 36, 1, 0)}
STRIDE_E = ["...............", "...............", "...kwwwkwwwk...", "..kOOOk.kOOOk..", "...kkk...kkk..."]
WIDE = {v: CROUCH for v in ORDER}; WIDE['e'] = STRIDE_E; WIDE['w'] = [r[::-1] for r in STRIDE_E]
# sword only, held crosswise: fist, angle, in front; the left palm on the flat of the blade (elbow, palm)
GUARD = {'s': ((1, 9), 90, 1, (13, 9), (10, 10)), 'se': ((1, 9), 90, 1, (13, 9), (10, 10)), 'sw': ((1, 9), 90, 1, (13, 9), (10, 10)), 'e': ((12, 10), 0, 1, (11, 8), (12, 5)), 'w': ((2, 10), 0, 1, (3, 8), (2, 5)),
         'n': ((13, -1), -90, 0, (1, 6), (2, 2)), 'ne': ((13, -1), -90, 0, (1, 6), (2, 2)), 'nw': ((13, -1), -90, 0, (1, 6), (2, 2))}
# bare hands: each forearm from elbow to fist; from behind only the elbows show (raised hands there looked like giving up)
CROSS = {'s': ([(4, 8), (4, 7), (10, 3)], [(10, 8), (10, 7), (4, 3)]), 'e': ([(7, 8), (11, 8), (13, 3)], [(8, 8), (14, 7), (11, 2)]),
         'n': ([(11, 8), (13, 8), (13, 6), (12, 5)], [(3, 8), (1, 8), (1, 6), (2, 5)])}
for _v, _u in (('se', 's'), ('sw', 's'), ('ne', 'n'), ('nw', 'n')): CROSS[_v] = CROSS[_u]
CROSS['w'] = tuple([(14 - x, y) for x, y in p] for p in CROSS['e'])


def stance(T, T2, kind):
    o = {}; dust = {}
    for v in ORDER:
        L = LEAN[v]; bk = v in BACKV; hd = head(T2[v], L[0], int(bk == (kind == 'bare')))

        def pose(up, dy, lg=1):
            s = (0, dy); b = {'s': list(s), 'l': 0, 'tp': hd if not up else T2[v]}
            if lg: b['l'] = 3; b['lg'] = WIDE[v]
            if kind in ('shield', 'nosword'):
                form, x, y, f = PLANT[v]; y -= up; fist, deg, sf, h = BACK[v]
                b.update(a=line(add(RS[v], s), add(fist, s)), d=deg, f=sf, a2=line(add(LS[v], s), (x, y)), f2=f, o=[form, x - s[0], y - s[1], f, 0])
                if h: b['h'] = 1
                if not f: b['h2'] = 1
            elif kind == 'sword':
                fist, deg, f, el, palm = GUARD[v]; e = 2 if up else 0; q = lambda p: (p[0] + s[0], p[1] + s[1] + e)
                b.update(a=line(q(RS[v]) if not e else add(RS[v], s), q(fist)), d=deg, f=f, a2=way([add(LS[v], s), q(el), q(palm)]), f2=1 if f else 0)
                b['a2'] = [list(t) for t in b['a2']]
                if not f: b['h2'] = 0
            else:
                r, l = CROSS[v]; e = 3 if up and not bk else 0; X = Pix()
                fix = lambda p: [p[0]] + [(x, y + (e if y < 7 else 0)) for x, y in p[1:]]
                if bk: b.update(a=off(way(r), s), f=0, a2=off(way(l), s), f2=0)
                else:
                    for p in (l, r):
                        W = way(fix(p)); thick = {q: SKIN for q in W}; fx, fy = W[-1]; sd = 1 if fx < 7 else -1
                        if v in 'ew': sd = 1 if v == 'w' else -1
                        thick.update({(x, y + 1): DARK for x, y in W[1:-1] if (x, y + 1) not in thick}); thick.update({(fx, fy): FIST, (fx + sd, fy): FIST, (fx + sd, fy + 1): SKIN, (fx, fy + 1): SKIN}); X.put(thick, INK, keep={W[0]})
                    b['x'] = X.out(s); b.update(a=[list(add(r[0], s))], f=1, a2=[list(add(l[0], s))], f2=1)
            return b
        o[v] = {'top': T2[v], 'top2': T2[v], 'b': [pose(7, 0, 0), pose(0, 3), pose(0, 2), pose(3, 1, 0)]}
        p = PLANT[v]; dust[v] = [[-6, 0, 0], [6, 0, 0], [p[1] - 7, p[2] + 1 - 17, 1]]
    return {'T': [0.15, 0.07, 0.34, 0.09], 'v': o, 'dust': dust}


# ---------- Shield Sweep: the Bash's wind-up, then the shield swung from his right across his front to his left ----------
def sweep(bash):
    o = {}
    for v in ORDER:
        q = bash['v'][v]; B = [copy.deepcopy(q['b'][0])]; L = LEAN[v]; last = None
        for off_ in (48, 0, -62):     # from behind it rides higher, or his head hides it
            deg = (FACE[v] + off_) % 360; r = math.radians(deg); s = L; x = round(7 + math.sin(r) * 7.5); y = round(9.5 - math.cos(r) * 6.5)
            form = 'side' if 68 <= deg <= 112 else 'sidew' if 248 <= deg <= 292 else 'face' if 112 < deg < 248 else 'back'; f = 0 if form == 'back' else 1; y -= 0 if f else 2
            b = copy.deepcopy(q['b'][1]); b['o'] = [form, x, y, f, 0]; b['a2'] = line(add(LS[v], s), add((x, y), s)); b['f2'] = f; b.pop('h2', None)
            if not f: b['h2'] = 1
            if last is not None:     # two thin steel streaks behind the rim, like his blade's trail
                X = []
                for i in range(19):
                    a = math.radians(deg + (last - deg + (360 if last < deg else 0)) * (0.3 + 0.7 * i / 18))
                    for R, c in ((8.5, '#a8a4b4'), (6, '#6e6a7a')): X.append([round(7 + math.sin(a) * R) + s[0], round(10 - math.cos(a) * R * .85) + s[1], c])
                b['x'] = X; b['xb'] = 1
            B.append(b); last = deg
        B.append(dict(copy.deepcopy(B[-1]), s=[0, 0])); B[-1].pop('x')
        o[v] = {'top': q['top'], 'top2': q['top2'], 'b': B}
    return {'T': [0.28, 0.05, 0.06, 0.1, 0.1], 'v': o}


def build(D, O=None):
    d = copy.deepcopy(D['warrior']); A = d['arm']; T, T2 = tops(A['sw']); K = A['sk']; E = A.setdefault('ske', {})
    st = lambda a, b: dict(stance(T, T2, a), no={k: x for k, x in stance(T, T2, b).items() if k in 'Tv'})
    K['stance'] = st('shield', 'sword'); E['stance'] = st('nosword', 'bare'); E['stance'].pop('dust')
    A.setdefault('cs', {})['bandage'] = bandage(T2)
    K['sunder'] = heavy(T); K['sweep'] = sweep(K['bash'])
    for m in (K['stance'], K['stance']['no'], E['stance'], E['stance']['no'], A['cs']['bandage'], K['sunder'], K['sweep']):
        for v in ORDER:
            t = m['v'][v]; assert len(t['b']) == len(m.get('T', t['b']))
            for b in t['b']:
                for k, n in (('tp', 13), ('lg', 5)):
                    if k in b: assert len(b[k]) == n and all(len(r) == 15 for r in b[k]), (v, k, b[k])
                for k in ('a', 'a2'):
                    if k in b: b[k] = [list(p) for p in b[k]]
    D['warrior'] = d; return d


def main(out):
    s = open(SRC).read().split('const PLAYER_DIRS=', 1); D = json.loads(s[1].rstrip().rstrip(';')); build(D)
    h = s[0] if 'player_dirs_sk_b2_war' in s[0] else s[0].rstrip() + '\n// warrior Bandage, Defensive Stance, Sunder, Shield Sweep: tools/player_dirs_sk_b2_war.py.\n'
    open(out, 'w').write(h + 'const PLAYER_DIRS=' + json.dumps(D, separators=(',', ':')) + ';\n'); print('wrote', out, os.path.getsize(out) // 1024, 'KB')


if __name__ == '__main__': main(sys.argv[1])
