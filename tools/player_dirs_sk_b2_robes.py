"""Card P8b, batch 2, robes (Art 1, Dec 16): two instant spells in 8 directions, after the Wizard's and Enchanter's own tools.
  fwall     Flame Wall (Wizard, arm.sk / ske): the staff dipped low at his right side, its head by the ground, then one big lift:
            swept up and over toward the enemy with a thin trail of fire on the moving beats only, held high. Side-on it scoops under and up in front of him,
            so it never crosses his face. No staff: both palms low and wide, then heaved up, palms to the sky (Frost Nova's backwards).
  phantasm  Phantasm (Enchanter, arm.sk / ske): hands together at his chest, scepter upright, then both arms part, elbows bent, like
            opening a curtain, while he steps half a pace away (step: pixels per beat) from the side his double comes out on.
            Color Flash throws straight arms out wide and swings the pendulum; here the elbows stay bent and nothing swings.
The fire (fireWall) and the double sliding out of him (ghostDraw) are in js/anim.js. Looks only.
fx = seconds until the effect starts; tc on a beat = the trail's colours (js/render.js p8Swing).
Flame technique, from looking at pixel flame sheets (a pear-shaped body, widest a quarter of the way up; a pale core low down, dark red
only at the rim; the tip bends one way while the belly bends the other; loose pixels break off the tip): shapes and colours are ours.
Run: python3 tools/player_dirs_sk_b2_robes.py <out.js>   (no path = the game's own file, after the owner's OK)"""
import copy, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from player_dirs_group1 import ORDER, SRC
from player_dirs_sk_robes1 import TOPS, R_SH, L_SH, ORB, BARE, FRONT, BACK, add, beat, palm, near

# ---------- Flame Wall ----------
FIRE = ('#ffb347', '#c8501e')
T_WALL = [0.2, 0.06, 0.06, 0.34]
SAG = [(0, 1), (0, 0), (0, 0), (0, -1)]   # bent into the dip, then up on his toes
# per beat: right fist, staff angle (clockwise from up). Layers: right f, h.
LIFT = {'s': (((0, 11), 225), ((-1, 8), 270), ((-1, 5), 315), ((0, 3), 0)),
        'se': (((0, 11), 225), ((-1, 8), 270), ((-1, 5), 315), ((1, 3), 45)),
        'sw': (((0, 11), 225), ((-1, 8), 270), ((-1, 5), 315), ((0, 3), -45)),
        'e': (((6, 12), 225), ((12, 11), 135), ((14, 8), 90), ((14, 4), 45)),
        'w': (((8, 12), 135), ((2, 11), 225), ((0, 8), 270), ((0, 4), -45)),
        'n': (((14, 11), 135), ((15, 8), 90), ((15, 5), 45), ((14, 3), 0)),
        'ne': (((14, 11), 135), ((15, 8), 90), ((15, 5), 45), ((14, 3), 45)),
        'nw': (((14, 11), 135), ((15, 8), 90), ((15, 5), 45), ((13, 3), -45))}
LAYER = {'e': (1, 0), 'w': (0, 1)}


def lift(T, cx):
    o = {}
    for v in ORDER:
        f, h = LAYER.get(v, (0, 0)); B = []
        for i, ((p, d), s) in enumerate(zip(LIFT[v], SAG)):
            S = add(R_SH[v], s); arm = [S, (11, 8), p] if v == 'e' and p[1] < 7 else [S, p]
            kw = {}
            if i: kw['t'] = LIFT[v][i - 1][1]; kw['tc'] = FIRE
            if i and abs(kw['t'] - d) > 180: kw['t'] -= 360 if kw['t'] > d else -360
            b = beat(arm, d, f, h, [(0, 0)], 0, 0, s, **kw)
            for k in ('a2', 'f2'): b.pop(k)
            B.append(b)
        for k in ('t', 'tc'): B[-1].pop(k)   # the hold: a bare, straight staff (a trail left there looked like a pickaxe's hook)
        t = cx['v'][v]['top']; o[v] = {'top': t, 'b': B}
    return {'T': T_WALL, 'arm': 'n', 'glow': 1, 'fx': 0.2, 'v': o}


def heave(T):
    o = {}
    for v in ORDER:
        lo, hi = BARE[v][1], BARE[v][0]; mid = tuple((a[0] + (b[0] - a[0]) // 2 + (1 if i == (0 if v in BACK else 1) else -1) * (0 if v in 'ew' else 1), (a[1] + b[1]) // 2) for i, (a, b) in enumerate(zip(lo, hi)))
        up = tuple((x, y - 1) for x, y in hi); B = []; far_r, far_l = v == 'w', v == 'e'
        for (r, l), s in zip((lo, mid, hi, up), SAG):
            A, L = add(R_SH[v], s), add(L_SH[v], s); high = r[1] < 7
            ra = [A, (11, 8), near((11, 8), r)] if v == 'e' and high else [A, near(A, r)]; la = [L, (3, 8), near((3, 8), l)] if v == 'w' and high else [L, near(L, l)]
            B.append(beat(ra, None, 0 if far_r else 1, far_r, la, 0 if far_l else 1, far_l, s, p=palm(r), p2=palm(l)))
        o[v] = {'top': T[v], 'top2': T[v], 'b': B}
    return {'T': T_WALL, 'arm': 'n', 'glow': 1, 'fx': 0.2, 'v': o}


# ---------- Phantasm ----------
T_PH = [0.2, 0.1, 0.24, 0.08]
STEP = [0, 2, 3, 1]
# hands together: right fist, left fist; parted: right elbow, fist, left elbow, fist. Layers: right f, h, left f2, h2 for each
JOIN = {'s': ((2, 9), (5, 9), (1, 0, 1, 0)), 'se': ((2, 9), (5, 9), (1, 0, 1, 0)), 'sw': ((2, 9), (5, 9), (1, 0, 1, 0)), 'e': ((13, 9), (12, 10), (1, 0, 0, 1)),
        'w': ((1, 9), (3, 10), (0, 1, 1, 0)), 'n': ((12, 9), (2, 10), (0, 1, 0, 1)), 'ne': ((12, 9), (2, 10), (0, 1, 0, 1)), 'nw': ((12, 9), (2, 10), (0, 1, 0, 1))}
PART = {'s': ((1, 11), (-1, 8), (13, 11), (15, 8)), 'se': ((1, 11), (-1, 8), (13, 11), (15, 8)), 'sw': ((1, 11), (-1, 8), (13, 11), (15, 8)),
        'e': ((5, 11), (2, 9), (12, 10), (14, 7)), 'w': ((2, 10), (0, 7), (9, 11), (12, 9)),
        'n': ((13, 11), (15, 8), (1, 11), (-1, 8)), 'ne': ((13, 11), (15, 8), (1, 11), (-1, 8)), 'nw': ((13, 11), (15, 8), (1, 11), (-1, 8))}
VIO = ('#f2e8ff', '#c8a0ff')


def part(T, bare=0):
    o = {}
    for v in ORDER:
        r0, l0, (f, h, f2, h2) = JOIN[v]; re, r, le, l = PART[v]; of, oh, of2, oh2 = (0, 1, 1, 0) if v == 'w' else (1, 0, 0, 1) if v == 'e' else (1, 0, 1, 0); B = []
        for i, s in enumerate(((0, 1), (0, 0), (0, 0), (0, 0))):
            R, L = add(R_SH[v], s), add(L_SH[v], s); kw = {}
            if not i:
                if bare: kw = {'p': [[r0[0], r0[1] - 1, 'S']], 'p2': [[l0[0], l0[1] - 1, 'S']]}
                B.append(beat([R, r0], None if bare else 0, f, h, [L, l0], f2, h2, s, d2=0, **kw)); continue
            dy = 1 if i == 3 else 0; rr, ll = (r[0], r[1] + dy), (l[0], l[1] + dy)
            if bare: out = lambda p: p[0] if p[0] > 7 else p[0] - 1; kw['p'] = palm((out(rr), rr[1] - 1)); kw['p2'] = palm((out(ll), ll[1] - 1))
            B.append(dict(beat([R, re, rr], None if bare else 0, of, oh, [L, le, ll], of2, oh2, s, d2=0, **kw), l=2 if i == 1 else 0))
        o[v] = {'top': T[v], 'top2': T[v], 'b': B}
    return {'T': T_PH, 'arm': 'N', 'free': 1, 'glow': 1, 'fx': 0.2, 'step': STEP, 'v': o}


def build(D, O=None):
    for c in ('wizard', 'enchanter'): D[c] = copy.deepcopy(D[c])
    W, E = D['wizard']['arm'], D['enchanter']['arm']; put = lambda A, k, i, m: A.setdefault(k, {}).__setitem__(i, m)
    put(W, 'sk', 'fwall', lift(TOPS['wizard'], W['cx'])); put(W, 'ske', 'fwall', heave(TOPS['wizard']))
    put(E, 'sk', 'phantasm', part(TOPS['enchanter'])); put(E, 'ske', 'phantasm', part(TOPS['enchanter'], 1))


def main(out):
    head, body = open(SRC).read().split('const PLAYER_DIRS=', 1); D = json.loads(body.rstrip().rstrip(';')); build(D)
    if 'player_dirs_sk_b2_robes' not in head: head = head.rstrip() + '\n// wizard fwall, enchanter phantasm: tools/player_dirs_sk_b2_robes.py (after their own tools).\n'
    open(out, 'w').write(head + 'const PLAYER_DIRS=' + json.dumps(D, separators=(',', ':')) + ';\n'); print('wrote', out, os.path.getsize(out) // 1024, 'KB')


if __name__ == '__main__': main(sys.argv[1] if len(sys.argv) > 1 else SRC)
