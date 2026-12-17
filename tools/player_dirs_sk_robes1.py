"""Card P8b, robes 1 (Art 1, Dec 15): one signature spell each for the Wizard, the Necromancer and the Enchanter, in 8 directions.
  nova   Frost Nova (arm.sk / ske): the staff hauled up in both hands, then its foot slammed on the ground ahead of him; he jolts
         a pixel, ice-blue pixels at the foot. No staff: both palms high, then pushed down and out.
  raise  Raise Bones (arm.cs / cse, the ten beats of cx; a summon plays 9, then 7 / 6 turn about for the whole bar, then 8, 9):
         hunched over the ground, staff held off to the side, the free hand clawing low (7) and dragging up (6); 8 = both arms
         flung up. No staff: the two hands claw in turn, hand over hand. The skull hangs at his belt while that hand is busy.
  flash  Color Flash (arm.sk / ske): arms gathered in to the chest, then thrown wide, the pendulum swinging out, coloured pixels.
Everything after the cast (sparks, freeze, the skeleton climbing out) is the game's own and untouched. The first beat of nova and
flash is as long as the shared cast hold they replace (0.07 + about 0.2 s).
Run: python3 tools/player_dirs_sk_robes1.py <out.js>   (no path = the game's own file, after the owner's OK)"""
import copy, json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from player_dirs_group1 import ORDER, EHEM, SRC, line
import player_dirs_wizard as WZ, player_dirs_necro as NC, player_dirs_enchanter as EN
relit = WZ.relit
FRONT, BACK = ('s', 'se', 'sw'), ('n', 'ne', 'nw')
L_SH = {'s': (10, 8), 'se': (10, 8), 'sw': (10, 8), 'e': (9, 9), 'w': (7, 8), 'n': (4, 8), 'ne': (4, 8), 'nw': (4, 8)}   # his left shoulder
R_SH = WZ.SHOULDER

# rows 7-10 with neither arm, so the robe closes at both sides
WIZ0 = {'s': ["..kHsWWWWWsdk..", "..kHnWWWWWndk..", "..kHnnWWWnndk..", "..kHyyyWyyyNk.."],
        'se': ["..kHHsWWWWsdk..", "..kHnnWWWWndk..", "..kHnnnWWWndk..", "..kHyyyyWyyNk.."],
        'sw': ["..kHsWWWWsddk..", "..kHnWWWWnndk..", "..kHnWWWnnndk..", "..kHyyWyyyyNk.."],
        'n': ["..kHnWWWWBNdk..", "..kHnnWWBnNdk..", "..kHnnnnnnNdk..", "..kHyyyyyyyNk.."], 'e': WZ.BODY['e']['top'], 'w': relit(WZ.BODY['e']['top'])}
for v in ('ne', 'nw'): WIZ0[v] = [WZ.BODY[v]['top'][0]] + WIZ0['n'][1:]
NEC0 = {'s': ["..kHHakkkaNdk..", "..kHnnnnnnNdk..", "..kHnnnbnnNdk..", "..kHyyyyyyyNk.."], 'n': ["..kHAaaaaQNdk..", "..kHnnnnnnNdk..", "..kHnnnnnnNdk..", "..kHyyyyyyyNk.."],
        'e': NC.BODY['e']['top'], 'w': relit(NC.BODY['e']['top'])}
NEC0['se'] = [r.replace('nbnn', 'nnbn') for r in NEC0['s']]; NEC0['sw'] = [r.replace('nbnn', 'bnnn') for r in NEC0['s']]; NEC0['ne'] = NEC0['nw'] = NEC0['n']
E0 = [r.replace('kk..', 'k...').replace('ysSk.', 'yk...') for r in EN.E['top']]
ENC0 = {v: [EN.COLLAR[v], "..kHnnnnnnNdk..", "..kHnnnnnnNdk..", "..kHyyyyyyyNk.."] for v in ORDER if v not in 'ew'}; ENC0['e'] = E0; ENC0['w'] = relit(E0)
TOPS = {'wizard': {v: WZ.HEAD[v] + WIZ0[v] + (EHEM if v == 'e' else relit(EHEM) if v == 'w' else WZ.W_HEM)[:2] for v in ORDER},
        'necro': {v: NC.HEAD[v] + NEC0[v] + NC.hem(v)[:2] for v in ORDER}, 'enchanter': {v: EN.HEAD[v] + ENC0[v] + EN.hem(v)[:2] for v in ORDER}}


def add(p, s): return (p[0] + s[0], p[1] + s[1])
def path(*pts):
    o = [pts[0]]
    for a, b in zip(pts, pts[1:]): o += line(a, b)[1:]
    return o
def palm(p): x, y = p; return [[x, y, 'S'], [x + 1, y, 'S'], [x, y + 1, 's'], [x + 1, y + 1, 's']]
def near(S, q): return min(((q[0] + i, q[1] + j) for i in (0, 1) for j in (0, 1)), key=lambda t: (t[0] - S[0]) ** 2 + (t[1] - S[1]) ** 2)


def beat(right, deg, f, h, left, f2, h2, s=(0, 0), **kw):
    """right / left: the arm's corner points, last = the fist. Points are where they end up on the picture (the lean is not added)."""
    b = {'a': path(*right), 'f': f, 'a2': path(*left), 'f2': f2, 's': list(s), 'l': 0}
    if deg is not None: b['d'] = deg
    if h: b['h'] = 1
    if h2: b['h2'] = 1
    b.update(kw); return b


# ---------- Frost Nova ----------
ICE = ('#e8f8ff', '#bfe6ff', '#7dbbff')
# right fist, angle, left fist beside the shaft: lifted, then planted. Layers: right f, h, left f2, h2. Last: where the staff's foot lands.
NOVA = {'s': (((1, 3), -27, (5, 9)), ((2, 12), -18, (4, 14)), (1, 0, 1, 0), (4, 18)),
        'se': (((1, 3), -27, (5, 9)), ((4, 12), -27, (6, 14)), (1, 0, 1, 0), (7, 18)),
        'sw': (((1, 3), -27, (5, 9)), ((0, 12), 0, (2, 13)), (1, 0, 1, 0), (0, 18)),
        'e': (((14, 4), 14, (14, 7)), ((14, 11), 0, (13, 13)), (1, 0, 0, 1), (14, 17)),
        'w': (((0, 4), -14, (1, 7)), ((0, 11), 0, (1, 13)), (0, 1, 1, 0), (0, 17)),
        'nw': (((0, 2), -14, (1, 5)), ((0, 8), 0, (1, 10)), (0, 1, 1, 0), (0, 14)),
        'n': (((13, 2), 14, (11, 4)), ((13, 8), 0, (11, 9)), (0, 0, 0, 1), (13, 14)),
        'ne': (((13, 2), 14, (11, 4)), ((14, 8), 0, (12, 9)), (0, 0, 0, 1), (14, 14))}
ORB = {'s': (12, 13, 1), 'se': (12, 13, 1), 'sw': (12, 13, 1), 'e': (12, 13, 0), 'w': (9, 13, 1), 'n': (2, 12, 1), 'ne': (2, 12, 1), 'nw': (4, 13, 1)}   # the orb at his belt


def ice(p, r):
    """A few loose ice pixels round a point on the ground: a flat ring, wider on the next beat."""
    x, y = p; q = [(-2, 0, 0), (2, 0, 0), (-1, 1, 1), (1, 1, 1), (-3, -1, 2), (3, -1, 2)] if r == 1 else [(-4, 0, 0), (4, 0, 0), (-2, 2, 1), (2, 2, 1), (-3, -2, 2), (3, -2, 2)]
    return [[x + i, y + j, ICE[c]] for i, j, c in q]


def nova(T):
    o = {}
    for v in ORDER:
        (u, ud, ul), (d, dd, dl), (f, h, f2, h2), foot = NOVA[v]; k = list(ORB[v])
        R = lambda p, s: [add(R_SH[v], s), (11, 8), p] if v == 'e' and p[1] < 7 else [add(R_SH[v], s), p]
        one = lambda r, deg, l, s, **kw: beat(R(r, s), deg, f, h, [(10, 9) if v in FRONT and s[1] < 0 else add(L_SH[v], s), l], f2, h2, s, k=[k[0] + s[0], k[1] + s[1], k[2]], **kw)
        xb = 1 if v in BACK else 0
        o[v] = {'top': T[v], 'top2': T[v], 'b': [one(u, ud, ul, (0, -1)), one(d, dd, dl, (0, 1), x=ice(foot, 1), xb=xb), one(d, dd, dl, (0, 0), x=ice(foot, 2), xb=xb)]}
    return {'T': [0.27, 0.1, 0.16], 'arm': 'n', 'free': 1, 'glow': 1, 'v': o}


# bare: palms high, then pushed down and out. (right, left) top-left pixel of each hand
BARE = {'s': (((0, 4), (13, 4)), ((0, 12), (13, 12))), 'se': (((0, 4), (13, 4)), ((1, 13), (13, 11))), 'sw': (((0, 4), (13, 4)), ((0, 11), (12, 13))),
        'e': (((13, 4), (15, 6)), ((12, 13), (14, 10))), 'w': (((-2, 6), (0, 4)), ((-1, 10), (1, 13))),
        'n': (((13, 4), (0, 4)), ((13, 10), (0, 10))), 'ne': (((13, 4), (0, 4)), ((13, 9), (0, 11))), 'nw': (((13, 4), (0, 4)), ((13, 11), (0, 9)))}


def nova_bare(T):
    o = {}
    for v in ORDER:
        B = []; far_r, far_l = v == 'w', v == 'e'
        for i, s in ((0, (0, -1)), (1, (0, 1)), (1, (0, 0))):
            r, l = BARE[v][i]; A, L = add(R_SH[v], s), add(L_SH[v], s); up = i == 0
            ra = [A, (11, 8), near((11, 8), r)] if v == 'e' and up else [A, near(A, r)]; la = [L, (3, 8), near((3, 8), l)] if v == 'w' and up else [L, near(L, l)]
            kw = {}
            if i: p = [(r[0], r[1] + 3), (l[0], l[1] + 3)]; n = len(B); kw['x'] = [[x + (a if n == 1 else 2 * a), y + c, ICE[q]] for x, y in p for a, c, q in ((-1, 0, 1), (2, 0, 1), (0, 1, 0 if n == 1 else 2))]; kw['xb'] = 1
            B.append(beat(ra, None, 0 if far_r else 1, far_r, la, 0 if far_l else 1, far_l, s, p=palm(r), p2=palm(l), **kw))
        o[v] = {'top': T[v], 'top2': T[v], 'b': B}
    return {'T': [0.27, 0.1, 0.16], 'arm': 'n', 'free': 1, 'glow': 1, 'v': o}


# ---------- Raise Bones ----------
def claw(p, up=1):
    """Three fingers round the palm: pointing up while it pulls, down while it digs. p = the palm's middle pixel."""
    x, y = p; t = -1 if up else 1; return [[x - 1, y, 'S'], [x, y, 'S'], [x + 1, y, 's'], [x - 1, y + t, 'S'], [x + 1, y + t, 's']]


def hunch(T, v):
    """Bent over: the head a row further down into the shoulders (the lean adds another)."""
    g = T[v]; return ['.' * 15] + g[:8] + g[9:13]


SIDE = {'s': ((0, 10), -18, 1, 0), 'se': ((0, 10), -18, 1, 0), 'sw': ((0, 10), -18, 1, 0), 'e': ((3, 11), -27, 1, 0), 'w': ((11, 11), 27, 0, 1),
        'n': ((14, 10), 18, 0, 0), 'ne': ((14, 10), 18, 0, 0), 'nw': ((14, 10), 18, 0, 0)}   # the staff held off to the side
DIG = {'s': ((8, 16), (8, 11)), 'se': ((11, 16), (11, 11)), 'sw': ((4, 16), (4, 11)), 'e': ((15, 15), (15, 9)), 'w': ((-1, 15), (-1, 9)),
       'n': ((0, 13), (0, 7)), 'ne': ((0, 13), (0, 7)), 'nw': ((-1, 13), (-1, 7))}   # the claw low, then pulled up
SKULL = {'s': (13, 13, 1), 'se': (13, 13, 1), 'sw': (12, 13, 1), 'e': (11, 14, 0), 'w': (9, 13, 1), 'n': (5, 13, 1), 'ne': (5, 13, 1), 'nw': (5, 13, 1)}
BEND = {'s': (0, 1), 'se': (1, 1), 'sw': (-1, 1), 'e': (1, 1), 'w': (-1, 1), 'n': (0, 1), 'ne': (1, 1), 'nw': (-1, 1)}
FLUNG = {'s': ((0, 2), -14, (14, 2)), 'se': ((0, 2), -14, (14, 2)), 'sw': ((0, 2), -14, (14, 2)), 'e': ((3, 3), -14, (14, 3)), 'w': ((11, 3), 14, (0, 3)),
         'n': ((14, 2), 14, (0, 2)), 'ne': ((14, 2), 14, (0, 2)), 'nw': ((14, 2), 14, (0, 2))}
MID = {'s': ((0, 6), -14, (14, 7)), 'se': ((0, 6), -14, (14, 7)), 'sw': ((0, 6), -14, (14, 7)), 'e': ((3, 7), -18, (14, 8)), 'w': ((11, 7), 18, (0, 8)),
       'n': ((14, 6), 14, (0, 7)), 'ne': ((14, 6), 14, (0, 7)), 'nw': ((14, 6), 14, (0, 7))}
BONE = ('#e4dccb', '#8f8674')


def raise_bones(T, cx, bare=0):
    o = {}
    for v in ORDER:
        far_l = v == 'e'; f2, h2 = (0, 1) if far_l else (1, 0); sd, deg, f, h = SIDE[v]; k = SKULL[v]
        L = lambda s, p: [add(L_SH[v], s), (3, 8 + s[1]), p] if v == 'w' and p[1] < 6 else [add(L_SH[v], s), p]

        def pull(low, s=BEND[v]):
            p = DIG[v][0 if low else 1]; kw = {'tp': hunch(T, v), 'k': [k[0] + s[0], k[1] + s[1], k[2]], 'p2': claw(p, not low)}
            if not low: g = DIG[v][0]; kw['x'] = [[g[0] - 1, g[1] - 1, BONE[0]], [g[0] + 1, g[1], BONE[1]], [g[0] + 1, g[1] - 3, BONE[0]]]; kw['xb'] = 0 if v in FRONT else 1   # grit coming up after the hand
            if not bare: return beat([add(R_SH[v], s), sd], deg, f, h, L(s, p), f2, h2, s, **kw)
            q = DIG[v][1 if low else 0]; q = (q[0] - (4 if v not in BACK + ('e', 'w') else 0), q[1])   # the other hand, on the other half of the pull
            if v in BACK: q = (14 - DIG[v][0][0] - (1 if v == 'nw' else 0), q[1])
            if v == 'e': q = (12, q[1] + (3 if low else 0))   # below his face
            if v == 'w': q = (-2, q[1])
            kw['p'] = claw(q, low); return beat([add(R_SH[v], s), q], None, 0 if v == 'w' else 1, v == 'w', L(s, p), f2, h2, s, **kw)

        def arms(tab, s):
            r, d, l = tab[v]; kw = {'k': [k[0] + s[0], k[1] + s[1], k[2]], 'p2': claw(l)}
            if bare: kw['p'] = claw(r)
            return beat([add(R_SH[v], s), r], None if bare else d, (1 if v != 'w' else 0) if bare or v == 'e' else 0 if v in BACK + ('w',) else 1, v == 'w', L(s, l), f2, h2, s, **kw)
        b = list(cx['v'][v]['b']); b[9], b[7], b[6], b[8] = arms(MID, (0, 0)), pull(1), pull(0), arms(FLUNG, (0, -1))
        o[v] = {'top': T[v], 'top2': T[v], 'b': b}
    return {'arm': 'n', 'v': o}


# ---------- Color Flash ----------
COL = ('#ff7d9c', '#ffd86a', '#8fe8ff', '#b48cff', '#9aff8d', '#ffffff')
# gathered: right fist, angle, left fist; open: right fist, angle, left fist, the pendulum's swing. Layers: right f, h, left f2, h2 for each
GATHER = {'s': ((2, 10), 0, (9, 10), (1, 0, 1, 0)), 'se': ((2, 10), 0, (9, 10), (1, 0, 1, 0)), 'sw': ((2, 10), 0, (9, 10), (1, 0, 1, 0)), 'e': ((13, 10), 0, (12, 11), (1, 0, 0, 1)),
          'w': ((1, 10), 0, (3, 11), (0, 1, 1, 0)), 'n': ((12, 9), 0, (2, 10), (0, 1, 0, 1)), 'ne': ((12, 9), 0, (2, 10), (0, 1, 0, 1)), 'nw': ((12, 9), 0, (2, 10), (0, 1, 0, 1))}
# the scepter stays bolt upright all through (owner, Dec 16: tilted, its head looked bent)
OPEN = {'s': ((-2, 7), 0, (15, 6), -63), 'se': ((-2, 8), 0, (15, 5), -63), 'sw': ((-2, 6), 0, (15, 7), -63), 'e': ((2, 7), 0, (15, 7), -63),
        'w': ((-2, 8), 0, (12, 6), -63), 'n': ((16, 7), 0, (-1, 6), 63), 'ne': ((16, 6), 0, (-1, 7), 63), 'nw': ((16, 8), 0, (-1, 5), 63)}


def sparks(r):
    q = [(-5, 1), (-2, -4), (7, -6), (16, -4), (19, 1), (17, 11), (7, 19), (-3, 12)] if r == 1 else [(-8, 4), (-5, -6), (3, -9), (12, -8), (20, -5), (21, 8), (12, 19), (1, 19), (-6, 13)]
    return [[x, y, COL[i % 6]] for i, (x, y) in enumerate(q)]


def flash(T, bare=0):
    o = {}
    for v in ORDER:
        g, gd, gl, (f, h, f2, h2) = GATHER[v]; r, d, l, sw = OPEN[v]; B = []; of, oh, of2, oh2 = (0, 1, 1, 0) if v == 'w' else (1, 0, 0, 1) if v == 'e' else (1, 0, 1, 0)
        for i, s in enumerate(((0, 1), (0, -1), (0, 0))):
            R, L = add(R_SH[v], s), add(L_SH[v], s); kw = {}
            if not i:
                if bare: kw = {'p': [[g[0], g[1] - 1, 'S']], 'p2': [[gl[0], gl[1] - 1, 'S']]}
                B.append(beat([R, g], None if bare else gd, f, h, [L, gl], f2, h2, s, d2=0, **kw)); continue
            dr = i - 1; rr, ll = (r[0], r[1] + dr), (l[0], l[1] + dr)   # the arms sink a pixel as the light goes out
            kw = {'x': sparks(i), 'xb': 1, 'd2': sw if i == 1 else sw / 63 * 27}
            if bare: sx = lambda p: p[0] if p[0] > 7 else p[0] - 1; kw['p'] = palm((sx(rr), rr[1] - 1)); kw['p2'] = palm((sx(ll), ll[1] - 1))
            B.append(beat([R, rr], None if bare else d, of, oh, [L, ll], of2, oh2, s, **kw))
        o[v] = {'top': T[v], 'top2': T[v], 'b': B}
    return {'T': [0.27, 0.12, 0.15], 'arm': 'N', 'free': 1, 'glow': 1, 'v': o}


def build(D, O=None):
    for c in TOPS: D[c] = copy.deepcopy(D[c])
    W, N, E = (D[c]['arm'] for c in ('wizard', 'necro', 'enchanter'))
    put = lambda A, k, i, m: A.setdefault(k, {}).__setitem__(i, m)
    put(W, 'sk', 'nova', nova(TOPS['wizard'])); put(W, 'ske', 'nova', nova_bare(TOPS['wizard']))
    put(N, 'cs', 'raise', raise_bones(TOPS['necro'], N['cx'])); put(N, 'cse', 'raise', raise_bones(TOPS['necro'], N['cxe'], 1))
    put(E, 'sk', 'flash', flash(TOPS['enchanter'])); put(E, 'ske', 'flash', flash(TOPS['enchanter'], 1))
    for c in TOPS:
        for v, t in TOPS[c].items(): assert len(t) == 13 and all(len(r) == 15 for r in t), (c, v, [(i, r) for i, r in enumerate(t) if len(r) != 15])
    for m in (N['cs']['raise'], N['cse']['raise']): assert all(len(t['b']) == 10 for t in m['v'].values())


def main(out):
    head, body = open(SRC).read().split('const PLAYER_DIRS=', 1); D = json.loads(body.rstrip().rstrip(';')); build(D)
    if 'player_dirs_sk_robes1' not in head: head = head.rstrip() + '\n// wizard nova, necro raise, enchanter flash: tools/player_dirs_sk_robes1.py (after their own tools).\n'
    open(out, 'w').write(head + 'const PLAYER_DIRS=' + json.dumps(D, separators=(',', ':')) + ';\n'); print('wrote', out, os.path.getsize(out) // 1024, 'KB')


if __name__ == '__main__': main(sys.argv[1] if len(sys.argv) > 1 else SRC)
