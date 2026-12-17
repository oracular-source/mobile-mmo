"""Card P8b, batch 3, part B (Art 1, Dec 16): five instant spells on himself or his pet, each its own body move in 8 directions.
He never turns to the target (free), and self = his own light instead of the stock sparks, and it lands on no enemy.
  bark     Barkskin (Druid, arm.sk / ske): crook lifted, then planted at his side as he sinks into the ground behind one folded arm;
           bark grows up his robe from the hem, he stands up tall in it, and it flakes off. No crook: both arms crossed on his chest.
  aura     Divine Aura (Cleric): the mace goes in his belt; palms together, hood bowed, then both arms open low and wide,
           palms up, and the gold ring opens out of them (js/anim.js auraOpen). The halo over his hood and the ring are drawn by the game (js/render.js buffLook), for as long as it lasts.
  canni    Spirit Offering (Shaman): spear leaned back out of the way, totem held low against him, then drawn out to arm's length with
           one thin red thread of life running from his chest into it; the thread ends and the totem shines mana blue.
           Nothing in that hand: his open hand draws it out. (Venom Totem lifts it overhead and slams it down.)
  burnout  Burnout (Magician): the scepter drawn back, then whirled round in his fist like a fire-wheel beside him, and stopped dead,
           head out and alight. No scepter: his fist circles with the fire in it. Embers race round the pet (emberDraw).
  elink    Elemental Link (Magician): scepter in his belt; fists together, pulled apart with a gold thread tight between them, then
           the right fist knocked on his chest. The chain to the pet is linkDraw.
From behind the arms that work in front of him are simply not drawn (no stray hand or elbow): the body stays closed, the light or the
prop shows past his edge. x pixels with a 4th value come in at that step of the spell's growth (js/anim.js growStep).
fx = seconds until the effect starts. Run: python3 tools/player_dirs_sk_b3_b.py <out.js>   (no path = the game's own file, after the owner's OK)"""
import copy, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from player_dirs_group1 import ORDER, SRC, line
from player_dirs_sk_robes1 import R_SH, L_SH, add, beat, palm, near
from player_dirs_sk_robes2 import POOLS, noarms
BACK = ('n', 'ne', 'nw')


def shut(rows, at):
    """The plain standing body with its hands gone: from behind, his forearms are in front of him. at = the belt row."""
    o = [list(r) for r in rows[:13]]; b = ''.join(o[at])
    o[at] = list({'.ksH': '..kH'}.get(b[:4], b[:4]) + b[4:10] + {'yNSk.': 'yNk..'}.get(b[10:], b[10:])); return [''.join(r) for r in o]


def body(top, lg, s):
    """The letters of the drawn body where the game puts them: upper rows leaned by s, then rows 13-17."""
    P = {}
    for y, r in enumerate(top + lg):
        for x, c in enumerate(r):
            if c != '.': P[(x + (s[0] if y < 13 else 0), y + (s[1] if y < 13 else 0))] = c
            if c != '.' and y == 12 and s[1] < 0: P[(x, 12)] = c     # standing tall: the game stretches this row to close the gap
    return P


# ---------- Druid: Barkskin ----------
LITE, MID, DARK = '#b98f5e', '#8a6440', '#553a26'
T_BARK = [0.24, 0.07, 0.08, 0.08, 0.2, 0.1]
CROOK = {v: ((14, 6), (14, 9), 14, 0) if v in BACK else ((13, 6), (13, 9), 14, 1) if v == 'e' else ((0, 6), (0, 9), -14, 0) for v in ORDER}
FOLD = {'s': ((12, 11), (6, 11)), 'se': ((12, 11), (7, 11)), 'sw': ((12, 11), (5, 11)), 'w': ((9, 12), (3, 11))}   # left elbow and fist, in the crouch
CROSS = {'s': ((2, 11), (8, 10)), 'se': ((2, 11), (9, 10)), 'sw': ((2, 11), (7, 10)), 'e': ((6, 12), (11, 11))}    # no crook: right elbow and fist


def grow(P, low, keep, skip):
    """Bark on the robe from row low down: upright ridges with gaps and knots, light on the left like everything else. Plates all
    round the skirt when learned, up to the chest at the second step, everything but his eyes at the top (owner, Dec 16). keep 1 = all of it, 2 = flaking off."""
    o = []
    for (x, y), c in sorted(P.items()):
        cloth = c in 'HnNdyGLh' and y >= low and (x, y) not in skip
        if not cloth and not (c in 'HnNdyGLhsSo' and (y >= low or low <= 9)): continue     # his head and hands too, but only at the top step (never the eyes)
        k = (x * 5 + (y // 3) * 7 + x * (y // 3)) % 8; ridge = (x + (y // 3 % 2)) % 3; step = 2 if not cloth or y < 8 else 0 if (x + y // 4 * 2) % 5 < 3 and y >= 11 else 1 if k < 6 else 2
        if keep == 2 and (x * 3 + y * 5) % 4: continue
        o.append([x, y, DARK if ridge == 2 or (y % 3 == 2 and k % 3 == 0) else LITE if ridge == 0 else MID] + ([step] if step else []))
    return o


def bark(D, bare=0):
    A = D['arm']; o = {}
    for v in ORDER:
        T, B = A['cx']['v'][v]['top'], D[v]['s'][:13]; legs = D[v]['s'][13:]; up, down, deg, f = CROOK[v]; s = (0, 3); S = add(R_SH[v], s); h = {'h': 1} if v == 'w' else {}
        N = [r for r in T[:7]] + [T[7]] + ["..kHnnnnnnNdk..", "..kHnnnnnnNdk..", "..kHyyyyyyyNk.."] + T[11:] if v in ('s', 'se', 'sw') else T
        back = shut(B, 10) if v in BACK else None

        def hold(fist, s, **k): b = {'a': line(add(R_SH[v], s), fist), 'd': deg, 'f': f, 's': list(s), 'l': 0}; b.update(h); b.update(k); return b

        def low(row):
            if bare:
                b = {'s': list(s), 'l': 0}; skip = set()
                if v in BACK: b['tp'] = back
                elif v == 'w': e, q = FOLD['w']; b.update(a2=line(add(L_SH[v], s), e) + line(e, q)[1:], f2=1, tp=T); skip = set(b['a2'])
                else:
                    e, q = CROSS[v]; b.update(a=line(S, e) + line(e, q)[1:], f=1, tp=N); skip = set(b['a'])
                    if v != 'e': e, q = FOLD[v]; q = (q[0], q[1] + 1); b.update(a2=line(add(L_SH[v], s), e) + line(e, q)[1:], f2=1); skip |= set(b['a2'])
            else:
                b = hold(down, s); skip = set(b['a'])
                if v in FOLD: e, q = FOLD[v]; b.update(a2=line(add(L_SH[v], s), e) + line(e, q)[1:], f2=1, tp=N); skip |= set(b['a2'])
            g = b.get('tp', T); b['lg'] = POOLS[v]
            if 'a2' in b: b['k'] = [13, 14, 1] if v != 'w' else [9, 15, 1]; skip |= ({(x, y) for x in range(11, 16) for y in range(8, 16)} if v != 'w' else {(x, y) for x in range(8, 11) for y in range(11, 16)}) if not bare else set()
            if row < 18: b['x'] = grow(body(g, POOLS[v], s), row, 1, skip)
            return b

        def tall(s, keep):
            if bare: g = B; b = {'s': list(s), 'l': 0, 'tp': B}
            else: g = T; b = hold(add(down, (0, 0)), s)
            b['x'] = grow(body(g, legs, s), 7 + s[1], keep, set(b.get('a', []))); return b
        if bare:   # arms out low and wide first, then folded in
            r, l = {'e': ((2, 11), None), 'w': (None, (12, 11))}.get(v, ((-1, 10), (15, 10)) if v not in BACK else ((15, 10), (-1, 10))); up0 = {'s': [0, -1], 'l': 0, 'tp': N if v not in BACK else A['cx']['v'][v]['top']}
            if v in BACK: up0['tp'] = shut(B, 10)
            elif r: up0.update(a=line(add(R_SH[v], (0, -1)), r), f=1)
            if l and v not in BACK: up0.update(a2=line(add(L_SH[v], (0, -1)), l), f2=1)
            first = up0
        else: first = hold(up, (0, -1))
        o[v] = {'top': T, 'b': [first, low(14), low(11), low(8), tall((0, -1), 1), tall((0, 0), 2)]}
    return {'T': T_BARK, 'arm': 'n', 'self': 1, 'free': 1, 'glow': 0 if bare else 1, 'fx': 0.24, 'v': o}


# ---------- Cleric: Divine Aura ----------
GOLD, PALE = '#ffd27a', '#fff3c4'
T_AURA = [0.08, 0.24, 0.07, 0.34, 0.09]
BELT = {'s': [2, 9, 198, 0], 'se': [2, 9, 198, 0], 'sw': [2, 9, 198, 0], 'e': [5, 9, 206, 1], 'w': [9, 9, 154, 0], 'n': [12, 9, 162, 0], 'ne': [12, 9, 162, 0], 'nw': [12, 9, 162, 0]}   # hung head down at his hip, clear of his open hand
# palms together (right hand, left hand), then open: right elbow and palm, left elbow and palm, where the shield goes (form, x, y, front)
PRAY = {'s': (6, 8), 'se': (7, 9), 'sw': (5, 7), 'e': (11, 11), 'w': (3, 3)}
WIDE = {'s': ((2, 10), (-2, 9), (12, 10), (15, 9), ('face', 15, 10, 1)), 'se': ((2, 10), (-2, 10), (12, 10), (15, 8), ('face', 15, 9, 1)), 'sw': ((2, 10), (-2, 8), (12, 10), (15, 10), ('face', 15, 11, 1)),
        'e': ((5, 10), (2, 10), (11, 10), (14, 8), ('edge', 14, 10, 0)), 'w': ((2, 10), (-1, 8), (9, 10), (11, 10), ('face', 11, 11, 1)),
        'n': ((12, 10), (15, 9), (2, 10), (-2, 9), ('rim', -4, 10, 1)), 'ne': ((12, 10), (15, 8), (2, 10), (-2, 10), ('rim', -4, 11, 1)), 'nw': ((12, 10), (15, 10), (2, 10), (-2, 8), ('sliver', -4, 9, 1))}


def aura(D):
    A = D['arm']; o = {}
    for v in ORDER:
        T, B = A['cx']['v'][v]['top'], D[v]['s'][:13]; st = {'s': 'nnYnYn', 'se': 'nnnYYn', 'sw': 'nnYYnn'}.get(v)
        N = T[:8] + ['..kH' + st + 'Ndk..'] * 2 + ["..kHyyyyyyyNk.."] + T[11:] if st else T
        bow = lambda g: ['.' * 15] + g[:6] + g[7:]
        w = BELT[v]; re, r, le, l, sh = WIDE[v]; fr = 1 if v not in BACK else 0

        def pray(s):
            b = {'s': list(s), 'l': 0, 'w': w[:]}
            if v in BACK: b['tp'] = bow(shut(B, 10)); return b
            b['tp'] = bow(N); a, c = PRAY[v]; y = 9 + s[1]
            if v != 'w': b.update(a=line(add(R_SH[v], s), (a, y + 1)), f=1, p=[[a, y, 'S'], [a, y - 1, 'S']] if v == 'e' else [[a, y, 'S']])
            if v != 'e': b.update(a2=line(add(L_SH[v], s), (c, y + 1)), f2=1, p2=[[c, y, 'S'], [c, y - 1, 'S']] if v == 'w' else [[c, y, 's']])
            if v in ('s', 'se', 'sw'): b['p'] += [[a + 1, y - 1, 'S'], [a + 1, y, 'S'], [a + 1, y + 1, 's']]
            return b

        def wide(s, lit, i):
            R, L = add(R_SH[v], s), add(L_SH[v], s); rr, ll = add(r, (0, i)), add(l, (0, i)); hr, hl = (v == 'w'), (v == 'e')
            b = beat([R, re, near(re, rr)], None, 0 if hr or not fr else 1, hr, [L, le, near(le, ll)], 0 if hl or not fr else 1, hl, s, p=palm(rr), p2=palm(ll), w=w[:], tp=N if fr else T[:8] + ["..kHnNnnnnNdk.."] * 2 + ["..kHyyyyyyyNk.."] + T[11:])
            b['o'] = [sh[0], sh[1], sh[2] + i, sh[3], 0]
            if lit: b['x'] = [[q[0] + j, q[1] - 1, c] for q in (rr, ll) for j, c in ((0, PALE), (1, GOLD))]
            return b
        o[v] = {'top': T, 'top2': N if fr else T, 'b': [pray((0, 0)), pray((0, 1)), wide((0, 0), 1, 1), wide((0, -1), 2, 0), wide((0, 0), 0, 1)]}
        for b in o[v]['b']:
            for q in b.get('tp', []): assert len(q) == 15, (v, q)
    return {'T': T_AURA, 'arm': 'n', 'self': 1, 'free': 1, 'fx': 0.32, 'v': o}


# ---------- Shaman: Spirit Offering ----------
RED, RED2, BLUE, BLUE2 = '#f0686a', '#a3303a', '#bfe0ff', '#5a9cf0'
T_CAN = [0.24, 0.08, 0.1, 0.22, 0.1]
SPEAR = {'s': ((0, 10), -14, 0, 0), 'se': ((0, 10), -14, 0, 0), 'sw': ((0, 10), -14, 0, 0), 'e': ((3, 11), -22, 1, 0), 'w': ((11, 11), 22, 0, 1), 'n': ((14, 10), 14, 0, 0), 'ne': ((14, 10), 14, 0, 0), 'nw': ((14, 10), 14, 0, 0)}
# the totem's fist: held low against him, half way, at arm's length; its layer and hidden; where the thread leaves his chest
DRAW = {'s': ((10, 13), (13, 11), (16, 8), 1, 0, (7, 9)), 'se': ((10, 13), (13, 11), (16, 8), 1, 0, (8, 9)), 'sw': ((10, 13), (13, 11), (16, 9), 1, 0, (6, 9)),
        'e': ((12, 12), (14, 11), (15, 9), 0, 1, (10, 9)), 'w': ((4, 13), (1, 12), (0, 9), 1, 0, (5, 9)),
        'n': ((1, 10), (-1, 10), (-2, 8), 0, 0, (2, 9)), 'ne': ((1, 10), (-1, 10), (-2, 9), 0, 0, (2, 9)), 'nw': ((1, 10), (-1, 9), (-2, 7), 0, 0, (2, 9))}


def thread(a, b, part):
    """One thin thread from his chest to the totem: broken when learned, closed at the second step, a lit core near the totem at the third."""
    P = line(a, b)[1:-1]; n = len(P); return [[x, y, RED if (i + part) % 3 == 0 else RED2 if (i + part) % 3 == 1 else RED] + ([1] if (i + part) % 3 == 2 else []) for i, (x, y) in enumerate(P)]


def canni(D, bare=0):
    import player_dirs_shaman as SH
    o = {}
    for v in ORDER:
        g0, g1, g2, f2, h2, ch = DRAW[v]; sp, sd, sf, sh = SPEAR[v]; top = noarms(v); right = SH.top(v, 'topL') if v != 'e' else SH.top(v, 'bare')   # right = only his right arm, at rest

        def b_(g, s, x, **k):
            S = add(L_SH[v], s); g = add(g, s); b = {'a2': line(S, g), 'f2': f2, 's': list(s), 'l': 0}
            if h2: b['h2'] = 1
            if bare: b['tp'] = right; q = (g[0] - (1 if g[0] < 7 else 0), g[1] - 1); b['p2'] = palm(q)
            else:
                b.update(a=line(add(R_SH[v], s), add(sp, s)), d=sd, f=sf)
                if sh: b['h'] = 1
            if x: b['x'] = x(g, add(ch, s)); b['xb'] = 0 if v not in BACK else 1
            b.update(k); return b
        glow = lambda g, c: [] if v in BACK else [[c[0], c[1], RED], [c[0] + 1, c[1], RED2], [c[0], c[1] + 1, RED2], [c[0] - 1, c[1], RED2, 1], [c[0] + 1, c[1] + 1, RED2, 2]]
        pull = lambda i: lambda g, c: glow(g, c)[:3] + thread(c, (g[0], g[1]), i) if v not in BACK else thread((1, 12), (g[0], g[1] + 3), i)   # from behind it runs under his arm, round his side
        d = -1 if g2[0] < 7 else 1
        blue = lambda g, c: [[g[0] + j, g[1] - 5, BLUE] for j in (-1, 0, 1)] + [[g[0], g[1] - 4, BLUE2], [g[0], g[1] - 8, BLUE2], [g[0] + d * 3, g[1] - 5, BLUE2, 1], [g[0] - d * 3, g[1] - 7, BLUE2, 1], [g[0] + d * 2, g[1] - 8, BLUE, 2], [g[0] - d * 2, g[1] - 3, BLUE, 2]] if not bare else [
            [g[0], g[1] - 3, BLUE2], [g[0] + d, g[1] - 2, BLUE], [g[0] + d * 2, g[1], BLUE2], [g[0] - d, g[1] - 4, BLUE, 1], [g[0] + d * 2, g[1] - 4, BLUE2, 2]]
        lean = (-d, 0) if v not in ('n', 's') else (0, 0)
        first = b_(g0, (0, 1), glow)
        if v in BACK: first = dict(first, xb=1); first.pop('a2'); first.pop('f2'); first.pop('p2', None); first['tp'] = SH.top(v, 'top') if not bare else SH.top(v, 'bare')
        o[v] = {'top': top, 'top2': top, 'b': [first, b_(g1, (0, 0), pull(0)), b_(g2, lean, pull(1)), b_(g2, lean, blue), b_(g1, (0, 0), None)]}
    return {'T': T_CAN, 'arm': 'n', 'self': 1, 'free': 1, 'fx': 0.42, 'v': o}


# ---------- Magician ----------
FIRE = ('#ffb347', '#c8501e')
M_R = {'e': (10, 11), 'w': (4, 11), **{v: (4, 11) for v in ('s', 'se', 'sw')}, **{v: (10, 11) for v in BACK}}
M_L = {'e': (10, 12), 'w': (8, 11), **{v: (10, 11) for v in ('s', 'se', 'sw')}, **{v: (4, 11) for v in BACK}}
BOOK = {'s': [12, 12, 0], 'se': [12, 12, 0], 'sw': [12, 12, 0], 'e': [11, 12, 0], 'w': [10, 12, 0], 'n': [1, 13, 1], 'ne': [1, 13, 1], 'nw': [1, 13, 1]}


def mtops(D, v):
    T = D['arm']['cx']['v'][v]['top']
    if v in ('e', 'w'): return T
    if v in BACK: return T[:10] + ["..kHnRRRRrNdk..", "..kHnNnnnnNdk..", "..kHyyyyyyyNk.."]
    m = {'s': 'nRnnnR', 'se': 'nnRnnR', 'sw': 'nRnnRn'}[v]; return T[:11] + ['..kH' + m + 'Ndk..', '..kH' + m.replace('n', 'y') + 'yNk..']


T_BURN = [0.22] + [0.045] * 6 + [0.22, 0.08]
HUB = {'s': (-1, 12), 'se': (-1, 12), 'sw': (-2, 12), 'e': (15, 12), 'w': (-1, 12), 'n': (15, 11), 'ne': (16, 11), 'nw': (15, 11)}


def burnout(D, bare=0):
    o = {}
    for v in ORDER:
        T = D['arm']['cx']['v'][v]['top']; S, h0 = M_R[v], HUB[v]; out = -1 if h0[0] < 7 else 1; hid = v == 'w'; B = []
        back = (h0[0] - out * (1 if v != 'e' else 5), h0[1] + (1 if v != 'e' else 0))   # drawn back and down first
        spin = [out * (150 - 90 * i) for i in range(7)]   # head low and behind, then round and round

        def b_(q, deg, i=None, s=(0, 0), t=None):
            S1 = add(S, s); a = ((deg + 180) % 360) - 180; inward = -80 < a * out < 0   # its head would cross him: behind the body
            f = 0 if v in BACK or hid or inward else 1
            b = {'a': line(S1, q), 'f': 1 if bare and not (v in BACK or hid) else f, 's': list(s), 'l': 0}
            if hid: b['h'] = 1
            if not bare:
                b['d'] = deg
                if t is not None: b['t'] = t; b['tc'] = FIRE
            else: b['p'] = palm((q[0] - (1 if q[0] < 7 else 0), q[1] - 1)) if i is None else [[q[0] + out, q[1], 's']]
            return b
        first = b_(back, spin[0] + out * 30)
        if bare: first['p'] = [[back[0], back[1] - 1, 'S']]
        B.append(first)
        for i in range(6):
            q = h0
            if bare:
                ring = [(0, 2), (1, 0), (0, -2), (-1, 0)]; dx, dy = ring[i % 4]; q = (h0[0] + out * dx, h0[1] + dy - 1); px, py = ring[(i - 1) % 4]; w = (h0[0] + out * px, h0[1] + py - 1)
                b = b_(q, 0, i); b['x'] = [[q[0] + out, q[1] - 1, '#fff0b8'], [w[0] + out, w[1], FIRE[0]], [w[0] + out * 2, w[1] + (1 if py > 0 else -1), FIRE[1], 1]]
            else: b = b_(q, spin[i + 1], i, t=spin[i + 1] + out * 90 if i != 2 else None)   # no trail where it would cross his face
            B.append(b)
        end = out * 48; s = (out, 0) if v not in ('n', 's') else (0, 0); q = (h0[0] + s[0] * 0, h0[1] - 2)
        for k in (0, 1):
            b = b_(q if not k else h0, end, None, s if not k else (0, 0))
            if bare and not k: b['x'] = [[q[0] + out, q[1] - 2, '#fff0b8'], [q[0] + out, q[1] - 3, FIRE[0]], [q[0] + out * 2, q[1] - 4, FIRE[1], 1], [q[0], q[1] - 4, FIRE[0], 2]]
            B.append(b)
        o[v] = {'top': T, 'b': B}
    return {'T': T_BURN, 'arm': 'n', 'self': 1, 'free': 1, 'glow': 0 if bare else 1, 'rel': 0.49, 'fx': 0.3, 'v': o}


T_LINK = [0.2, 0.06, 0.24, 0.07, 0.16]
TUCK = {'s': [2, 13, -20, 0], 'se': [2, 13, -20, 0], 'sw': [2, 13, -20, 0], 'e': [4, 13, -35, 0], 'w': [10, 13, 35, 0], 'n': [12, 13, 20, 0], 'ne': [12, 13, 20, 0], 'nw': [12, 13, 20, 0]}
# fists together, then pulled apart: right, left; then the right fist on his chest
TOGE = {'s': ((6, 14), (8, 14)), 'se': ((7, 14), (9, 14)), 'sw': ((5, 14), (7, 14)), 'e': ((13, 13), (14, 13)), 'w': ((0, 13), (2, 13))}
APART = {'s': ((-1, 14), (15, 14)), 'se': ((-1, 15), (15, 13)), 'sw': ((-1, 13), (15, 15)), 'e': ((5, 15), (16, 13)), 'w': ((-2, 13), (11, 15)), 'n': ((15, 13), (-1, 13)), 'ne': ((15, 12), (-1, 14)), 'nw': ((15, 14), (-1, 12))}
KNOCK = {'s': (7, 12), 'se': (8, 12), 'sw': (6, 12), 'e': (12, 12)}


def elink(D):
    o = {}
    for v in ORDER:
        T, B = D['arm']['cx']['v'][v]['top'], D[v]['s'][:13]; N = mtops(D, v); R, L = M_R[v], M_L[v]; w, k = TUCK[v], BOOK[v]; hr, hl = v == 'w', v == 'e'; fr = v not in BACK; base = {'s': [0, 0], 'l': 0, 'w': w, 'k': k}

        def two(r, l, x=None, shake=0):
            b = beat([R, r], None, 0 if hr or not fr else 1, hr, [L, l], 0 if hl or not fr else 1, hl, (0, 0), w=w, k=k, tp=N)
            if x: b['x'] = x; b['xb'] = 0 if fr else 1
            return b

        def tie(r, l, thick):
            P = line(r, l)[1:-1]; y2 = [[x, y + 1, '#c98f3a', 2] for i, (x, y) in enumerate(P) if i % 3 == 0]
            return [[x, y, PALE if thick and i % 4 == 1 else GOLD] + ([1] if i % 4 == 3 else []) for i, (x, y) in enumerate(P)] + (y2 if thick else [])
        r, l = APART[v]
        if fr:
            (a, b0) = TOGE[v]; mid = (tuple((p + q) // 2 for p, q in zip(a, r)), tuple((p + q) // 2 for p, q in zip(b0, l)))
            first = two(a, b0); gap = two(*mid, tie(mid[0], mid[1], 0))
        else:
            first = dict(base, tp=shut(B, 12)); mid = ((r[0] - 2, r[1]), (l[0] + 2, l[1])); gap = two(*mid, [])
        wide = two(r, l, tie(r, l, 1) if fr else [[r[0] - 1, r[1] + 1, GOLD], [l[0] + 1, l[1] + 1, GOLD], [r[0], r[1] + 1, GOLD, 1], [l[0], l[1] + 1, GOLD, 1]])
        if v in KNOCK:
            q = KNOCK[v]; hit = {'a': line(R, (R[0] - 1 if v != 'e' else 9, 13)) + line((R[0] - 1 if v != 'e' else 9, 13), q)[1:], 'f': 1, 's': [0, 0], 'l': 0, 'w': w}; lite = [[q[0] + i, q[1] + j, GOLD] for i, j in ((1, -1), (-1, -1))] + [[q[0] + i, q[1] + j, PALE, 2] for i, j in ((2, 0), (-2, 0))]
            half = {'a': line(R, (q[0] - 3, q[1] + 1)), 'f': 1, 's': [0, 0], 'l': 0, 'w': w}
        else: hit = {'s': [0, 0], 'l': 0, 'w': w, 'tp': T if fr else shut(B, 12)}; half, lite = dict(hit), []   # west his right arm is the far one
        o[v] = {'top': T, 'top2': N, 'b': [first, gap, wide, half, dict(hit, x=lite) if lite else hit]}
    return {'T': T_LINK, 'arm': 'n', 'self': 1, 'free': 1, 'fx': 0.22, 'v': o}


def build(D, O=None):
    for c in ('druid', 'cleric', 'shaman', 'magician'): D[c] = copy.deepcopy(D[c])
    put = lambda c, k, i, m: D[c]['arm'].setdefault(k, {}).__setitem__(i, m)
    put('druid', 'sk', 'bark', bark(D['druid'])); put('druid', 'ske', 'bark', bark(D['druid'], 1))
    put('cleric', 'sk', 'aura', aura(D['cleric']))
    put('shaman', 'sk', 'canni', canni(D['shaman'])); put('shaman', 'ske', 'canni', canni(D['shaman'], 1))
    put('magician', 'sk', 'burnout', burnout(D['magician'])); put('magician', 'ske', 'burnout', burnout(D['magician'], 1))
    put('magician', 'sk', 'elink', elink(D['magician']))
    for c, i in (('druid', 'bark'), ('cleric', 'aura'), ('shaman', 'canni'), ('magician', 'burnout'), ('magician', 'elink')):
        for g in ('sk', 'ske'):
            m = D[c]['arm'].get(g, {}).get(i)
            for v, t in (m['v'] if m else {}).items():
                assert len(t['b']) == len(m['T']), (i, v)
                for rows, n in [(t[q], 13) for q in ('top', 'top2') if q in t] + [(b[q], n) for b in t['b'] for q, n in (('tp', 13), ('lg', 5)) if q in b]:
                    assert len(rows) == n and all(len(r) == 15 for r in rows), (i, g, v, [(y, r, len(r)) for y, r in enumerate(rows) if len(r) != 15], len(rows))


def main(out):
    head, body_ = open(SRC).read().split('const PLAYER_DIRS=', 1); D = json.loads(body_.rstrip().rstrip(';')); build(D)
    if 'player_dirs_sk_b3_b' not in head: head = head.rstrip() + '\n// druid Barkskin, cleric Divine Aura, shaman Spirit Offering, magician Burnout and Elemental Link: tools/player_dirs_sk_b3_b.py.\n'
    open(out, 'w').write(head + 'const PLAYER_DIRS=' + json.dumps(D, separators=(',', ':')) + ';\n'); print('wrote', out, os.path.getsize(out) // 1024, 'KB')


if __name__ == '__main__': main(sys.argv[1] if len(sys.argv) > 1 else SRC)
