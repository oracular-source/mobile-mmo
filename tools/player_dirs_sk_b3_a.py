"""Card P8b, batch 3, part A (Art 1, Dec 16): four instant self spells in 8 directions, each with its own body move.
  blink    Blink (Wizard): crouched small round the staff, both hands on it, he whirls once round it and steps out of the turn on a
           wide foot, staff swung out to his side, free arm thrown out low for balance. The rules move him at the press, so the crouch
           is also what he leaves behind (a pale blue shape that narrows to a line: js/anim.js selfDraw).
  mshield  Mana Shield (Wizard): staff planted, knees soft, his orb hand starts low across his body and sweeps out, round and up
           in one big circle, as if drawing the shield round himself. Nova hauls the staff, Flame Wall lifts it; here only the left arm goes.
  shroud   Grave Shroud (Necromancer): the free arm flung up, sleeve out like a cape, then he drops straight down and pulls it over:
           a low huddle in a pool of robe, head sunk, staff leaning on him. lie: he stays so while the shroud lasts, facing the same way.
  bones    Bone Shield (Necromancer): arms wide and low, then snatched in and crossed on his chest like a body in a tomb, head bowed.
           (Color Flash goes the other way, from the chest out.)
Seen from behind, hands that are in front of him are not drawn: only the staff's head and an edge of the skull or orb.
Looks only. fx = seconds until the effect starts. All are free: he never turns to the target.
Run: python3 tools/player_dirs_sk_b3_a.py <out.js>   (no path = the game's own file, after the owner's OK)"""
import copy, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from player_dirs_group1 import ORDER, SRC
from player_dirs_sk_robes1 import TOPS, R_SH, L_SH, ORB, SKULL, FRONT, BACK, add, beat, palm, near, relit

VP = {'s': 0, 'se': 0, 'sw': 0, 'n': 1, 'ne': 1, 'nw': 1, 'e': 2, 'w': 3}   # which column of the tables below
pick = lambda tab, v: tab[VP[v]]


def open_palm(p):
    """An open 2x2 hand whose outer side is the point given."""
    return (p[0] if p[0] > 7 else p[0] - 1, p[1] - 1)


HID = (0, 1, 0, 1)   # both hands inside the robe


def sunk(T, v):
    """Head a row further down into the shoulders."""
    g = T[v]; return ['.' * 15] + g[:7] + g[8:13]


def pose(v, r, deg, l, s, bare, f=None, l2=None, **kw):
    """One beat: right arm's points after the shoulder, staff angle, left arm's points. f = (right f, h, left f, h)."""
    f = f or ((0, 1, 1, 0) if v == 'w' else (1, 0, 0, 1) if v == 'e' else (1, 0, 1, 0)); R, L = add(R_SH[v], s), add(L_SH[v], s)
    if bare and v == 'w' and r[-1][0] > 8: r = [(7, r[-1][1])]   # side-on west his far hand stays behind him
    if bare:
        if f[0]: kw['p'] = palm(open_palm(r[-1]))
        if f[2]: kw['p2'] = palm(open_palm(l[-1]))
    return beat([R] + list(r), None if bare else deg, f[0], f[1], [L] + list(l), f[2], f[3], s, d2=0, **kw)


# ---------- Blink ----------
HUG = (((2, 11), (5, 11), (1, 0, 1, 0)), ((12, 11), (2, 12), (0, 1, 0, 1)), ((13, 11), (12, 12), (1, 0, 0, 1)), ((1, 11), (3, 12), (0, 1, 1, 0)))
BELT = ([11, 15, 1], [3, 15, 1], [4, 15, 1], [10, 15, 1])   # his orb hangs low while that hand is on the staff
# stepped out: right fist, staff angle, left fist
OUT = (((-1, 9), -27, (15, 11)), ((15, 9), 27, (-1, 11)), ((3, 10), -27, (15, 10)), ((11, 10), 27, (-1, 10)))


def blink(T, bare=0):
    o = {}
    for v in ORDER:
        r, l, f = pick(HUG, v); R, d, L = pick(OUT, v); B = []
        for i in (0, 1): B.append(dict(pose(v, [add(r, (0, 1))], 0, [(9 if l[0] > 2 and v in FRONT else l[0], 13), add(l, (0, 2))], (0, 3), bare, f, tp=sunk(T, v), k=pick(BELT, v)), l=3))
        B.append(dict(pose(v, [R], d, [L], (0, 1), bare), l=1)); B.append(dict(pose(v, [add(R, (1 if R[0] < 7 else -1, 1))], d / 1.5, [add(L, (-1 if L[0] > 7 else 1, 1))], (0, 0), bare), l=0))
        o[v] = {'top': T[v], 'top2': T[v], 'b': B}
    return {'T': [0.07, 0.07, 0.24, 0.09], 'arm': 'n', 'free': 1, 'turn': [4, 6, 0, 0], 'v': o}


# ---------- Mana Shield ----------
STAFF = (((0, 10), 0), ((14, 10), 0), ((3, 11), -18), ((11, 11), 18))
# the orb hand: low across him, out low, out level, up. (elbow, fist) or (fist,)
ROUND = ((((6, 14),), ((14, 12),), ((15, 8),), ((14, 6), (14, 3))),
         (((7, 13),), ((0, 12),), ((-1, 8),), ((0, 6), (0, 3))),
         (((9, 13),), ((14, 12),), ((15, 8),), ((13, 8), (15, 4))),
         (((9, 13),), ((0, 12),), ((-1, 8),), ((1, 8), (-1, 4))))
DRAWN = [(0, 1), (0, 1), (0, 0), (0, -1)]


def mshield(T, bare=0):
    o = {}
    for v in ORDER:
        r, d = pick(STAFF, v); B = []; f = (0, 1, 1, 0) if v == 'w' else (1, 0, 0, 1) if v == 'e' else (0, 0, 1, 0) if v in BACK else (1, 0, 1, 0)
        for i, (s, l) in enumerate(zip(DRAWN, pick(ROUND, v))):
            g = (f[0], f[1], 0, 1) if v in BACK and not i else f   # from behind the low hand is in front of him: not drawn over his back
            if bare and v in BACK: r = (9, 11); g = (0, 1) + g[2:]   # no staff to hold: that hand stays in front of him
            B.append(pose(v, [r], d, l, s, bare, g))
        o[v] = {'top': T[v], 'top2': T[v], 'b': B}
    return {'T': [0.22, 0.07, 0.07, 0.32], 'arm': 'n', 'free': 1, 'fx': 0.22, 'v': o}


# ---------- Bone Shield ----------
WIDE = (((-2, 11), -45, (15, 11)), ((16, 11), 45, (-1, 11)), ((2, 11), -45, (14, 10)), ((12, 11), 45, (0, 10)))
CROSS = (((8, 11), 45, (5, 11), (1, 0, 1, 0)), ((6, 11), -45, (11, 11), (0, 1, 0, 1)), ((12, 10), 27, (14, 12), (1, 0, 0, 1)), ((2, 10), -27, (4, 12), (0, 1, 1, 0)))


def bones(T, bare=0):
    o = {}
    for v in ORDER:
        r, d, l = pick(WIDE, v); R, D, L, f = pick(CROSS, v); L = (11, 11) if bare and v == 'e' else L
        hang = lambda s: {'k': [SKULL[v][0] + s[0], SKULL[v][1] + s[1], SKULL[v][2]]} if v not in 'ew' else {}   # arms crossed: the skull hangs at his belt
        B = [pose(v, [r], d, [l], (0, -1), bare)]
        for s in ((0, 1), (0, 0)):
            q = pose(v, [add(R, s)], D, [add(L, s)], s, bare, f, tp=sunk(T, v), **hang(s))
            if bare: q.pop('p', 0); q.pop('p2', 0)   # fists on his chest
            B.append(q)
        B.append(pose(v, [R], D, [L], (0, 0), bare, f, **hang((0, 0)))); [B[-1].pop(k, 0) for k in (('p', 'p2') if bare else ())]
        o[v] = {'top': T[v], 'top2': T[v], 'b': B}
    return {'T': [0.24, 0.1, 0.24, 0.08], 'arm': 'n', 'free': 1, 'fx': 0.24, 'v': o}


# ---------- Grave Shroud ----------
CAPE = (((0, 10), 0, ((14, 6), (13, 3))), ((14, 10), 0, ((0, 6), (1, 3))), ((3, 11), -18, ((13, 8), (14, 4))), ((11, 11), 18, ((1, 8), (0, 4))))
FOLD = (((0, 12), -14, (6, 12)), ((14, 12), 14, (7, 13)), ((3, 13), -18, (13, 12)), ((11, 13), 18, (1, 12)))
SET = ([14, 17, 1], [0, 16, 0], [14, 17, 0], [0, 17, 1])   # the skull set down on the ground beside him
POOL = {'s': ["..kHnnnnnNNdk..", ".kHnnnnnnnNNdk.", ".kHnNnnnnNnNdk.", "kHnnNnnNnnNNndk", ".kkkkkkkkkkkkk."]}
POOL['e'] = ["..kHnnnnnNdk...", ".kHnnnnnnNNdk..", ".kHnNnnnnNNdk..", "kHnnNnnNnnNNdk.", ".kkkkkkkkkkkk.."]; POOL['w'] = relit(POOL['e'])


def shroud(T, bare=0):
    o = {}
    for v in ORDER:
        r, d, l = pick(CAPE, v); R, D, L = pick(FOLD, v); f = (0, 1, 1, 0) if v == 'w' else (1, 0, 0, 1) if v == 'e' else (0, 1, 0, 1) if v in BACK else (1, 0, 1, 0)
        pool = POOL.get(v, POOL['s']); g = HID if bare else f[:2] + (0, 1)   # down there only the hand on the staff shows
        if bare: R = (7, 12)
        L = (7, 12); B = [pose(v, [(9, 11)] if bare and v in BACK else [r], d, l, (0, -1), bare, (0, 1, 1, 0) if bare and v in BACK else None)]
        B.append(dict(pose(v, [add(R, (0, -1))], D, [add(L, (0, -1))], (0, 2), bare, g, tp=sunk(T, v), k=pick(SET, v)), l=3))
        B.append(dict(pose(v, [R], D, [L], (0, 4), bare, g, tp=sunk(T, v), k=pick(SET, v)), l=3, lg=pool))
        o[v] = {'top': T[v], 'top2': T[v], 'b': B}
    return {'T': [0.24, 0.07, 0.3], 'arm': 'n', 'free': 1, 'lie': 1, 'fx': 0.28, 'v': o}


def build(D, O=None):
    for c in ('wizard', 'necro'): D[c] = copy.deepcopy(D[c])
    W, N = D['wizard']['arm'], D['necro']['arm']; w, n = TOPS['wizard'], TOPS['necro']
    for A, T, i, m in ((W, w, 'blink', blink), (W, w, 'mshield', mshield), (N, n, 'shroud', shroud), (N, n, 'bones', bones)):
        A.setdefault('sk', {})[i] = m(T); A.setdefault('ske', {})[i] = m(T, 1)
        for M in (A['sk'][i], A['ske'][i]):
            for v, t in M['v'].items():
                assert len(t['b']) == len(M['T'])
                for b in t['b']: assert all(len(r) == 15 for r in b.get('tp', []) + b.get('lg', [])) and len(b.get('tp', t['top'])) == 13, (i, v)


def main(out):
    head, body = open(SRC).read().split('const PLAYER_DIRS=', 1); D = json.loads(body.rstrip().rstrip(';')); build(D)
    if 'player_dirs_sk_b3_a' not in head: head = head.rstrip() + '\n// wizard blink and mshield, necro shroud and bones: tools/player_dirs_sk_b3_a.py (after their own tools).\n'
    open(out, 'w').write(head + 'const PLAYER_DIRS=' + json.dumps(D, separators=(',', ':')) + ';\n'); print('wrote', out, os.path.getsize(out) // 1024, 'KB')


if __name__ == '__main__': main(sys.argv[1] if len(sys.argv) > 1 else SRC)
