"""Card P8b, batch 2 (Art 1, Dec 16): one instant spell each for the Paladin and the Shadow Knight, its own body move in 8 directions.
Both wear the Warrior's body, so arms, shoulders, knees and stands are the approved ones. Both go off round him, so he never turns
to the target (free), and the effect is drawn by js/anim.js (holyOpen, bloodDraw), not here.
  consec  (Paladin, arm.sk / ske) the mace raised head-up, then its head set on the ground ahead of him and he goes down on one
          knee over it, head bowed; holds; gets up. No mace: his open hand, raised, then pressed to the ground.
          fx = the mace touches: the ring starts then. v[view].at = where it touches, pixels from his feet
  bdraw   (Shadow Knight, arm.sk; the same arms with or without a sword) sword arm low and out to the side, the free arm raised
          from the shoulder, plain open hand (a shield opens wide in that hand), then pulled in hard: the fist high on his own chest, head down.
          land = the fist closes: the streams of blood arrive then. v[view].gl = the glow on the fist, only drawn if he hit someone
Run: python3 tools/player_dirs_sk_b2_knights.py <out.js>   (no path = the game's own file, after the owner's OK)"""
import copy, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from player_dirs_group1 import ORDER, SRC, line
from player_dirs_skills import tops, add, RS, LS
from player_dirs_skills2 import palm
from player_dirs_sk_ranger import KNEE
BACK = ('n', 'ne', 'nw'); DX = {'e': 1, 'se': 0, 's': 0, 'sw': 0, 'w': -1, 'nw': 0, 'n': 0, 'ne': 0}


def slide(r, d): return ('.' * d + r)[:15] if d >= 0 else r[-d:] + '.' * -d


def bowed(t, v, band=0):
    """His head dipped: a row lower into the collar (side-on a pixel forward too). band: more helmet, less face, seen from the front."""
    up = t[:3] + [t[2]] + t[3:5] if band and v in ('s', 'se', 'sw') else t[:6]
    return ['.' * 15] + [slide(r, DX[v]) for r in up] + t[7:]


def way(*pts):
    o = [pts[0]]
    for a, b in zip(pts, pts[1:]): o += line(a, b)[1:]
    return o


def near(S, q): return min(((q[0] + i, q[1] + j) for i in (0, 1) for j in (0, 1)), key=lambda t: (t[0] - S[0]) ** 2 + (t[1] - S[1]) ** 2)


# ---------- Consecrate ----------
# raised: fist, angle / planted: fist, angle (clockwise from up) / in front, arm behind him / the open hand raised, pressed down
CON = {'s': (((1, 4), -9), ((2, 12), 180), 1, 0, (0, 3), (1, 16)), 'se': (((1, 4), -9), ((2, 12), 171), 1, 0, (0, 3), (2, 17)), 'sw': (((1, 4), -9), ((0, 12), 198), 1, 0, (0, 3), (-2, 15)),
       'e': (((12, 3), 14), ((14, 10), 180), 1, 0, (13, 3), (14, 15)), 'w': (((2, 3), -14), ((0, 10), 180), 0, 1, (0, 3), (-1, 15)),
       'n': (((14, 4), 9), ((15, 8), 180), 0, 0, (14, 3), (13, 13)), 'ne': (((14, 4), 9), ((16, 8), 180), 1, 0, (14, 3), (14, 12)), 'nw': (((14, 4), 9), ((-1, 8), 180), 0, 1, (14, 3), (-1, 12))}


def consec(T, bare=0):
    o = {}
    for v in ORDER:
        (u, ud), (d, dd), f, h, hi, lo = CON[v]; bow = bowed(T[v], v, 1); kn = (0, 3)

        def beat(fist, deg, s, f, h, **k):
            S = add(RS[v], s); b = {'f': f, 's': list(s), 'l': 0}
            if bare: b['a'] = line(S, near(S, fist)); b['p'] = palm(fist)
            else: b['a'] = line(S, fist); b['d'] = deg
            if h: b['h'] = 1
            b.update(k); return b
        a, b = (hi, lo) if bare else (u, d); up0 = 1 if v == 'e' else 0; uh = 1 if v == 'w' else 0
        mid = (b[0], b[1] - (3 if bare else 2))   # getting up
        o[v] = {'top': T[v], 'at': [(lo[0] if bare else d[0] + {171: 1, 198: -2}.get(dd, 0)) - 7, (lo[1] + 1 if bare else d[1] + 7) - 16], 'b': [
            beat(add(a, (0, 1)), ud, (0, 0), up0, uh), beat(a, ud, (0, -1), up0, uh), beat(b, dd, kn, f, h, lg=KNEE[v], l=3, tp=bow),
            beat(b, dd, kn, f, h, lg=KNEE[v], l=3, tp=bow), beat(mid, dd, (0, 1), f, h)]}
    return {'T': [0.07, 0.2, 0.08, 0.44, 0.1], 'fx': 0.28, 'free': 1, 'glow': 1, 'rel': 0.27, 'v': o}


# ---------- Blood Draw ----------
# the sword low and out: fist, angle, in front, arm behind / the free hand open (its palm, top-left) and its elbow / in front, behind
# then that hand closed on his chest (its palm) and its elbow, in front, behind / the shield: open, then pulled in (form, x, y, in front)
BLD = {'s': (((0, 11), 207, 1, 0), (13, 4), (12, 7), 1, 0, (6, 8), (13, 9), 1, 0, ('face', 14, 5, 1), ('face', 9, 9, 1)),
       'se': (((0, 11), 207, 1, 0), (13, 5), (12, 8), 1, 0, (7, 8), (13, 9), 1, 0, ('face', 14, 6, 1), ('face', 10, 9, 1)),
       'sw': (((0, 11), 207, 1, 0), (13, 4), (12, 7), 1, 0, (5, 8), (12, 9), 1, 0, ('face', 14, 5, 1), ('face', 8, 9, 1)),
       'e': (((3, 12), 207, 1, 0), (12, 4), (11, 7), 0, 1, (11, 8), (12, 10), 0, 1, ('side', 13, 5, 0), ('side', 12, 9, 0)),
       'w': (((11, 12), 153, 0, 1), (1, 4), (3, 7), 1, 0, (3, 8), (7, 10), 1, 0, ('sidew', 1, 5, 1), ('sidew', 3, 9, 1)),
       'n': (((14, 11), 153, 0, 0), (0, 4), (2, 7), 0, 0, (4, 8), (0, 9), 0, 1, ('back', 0, 5, 0), ('back', 3, 8, 0)),
       'ne': (((14, 11), 153, 1, 0), (0, 4), (2, 7), 0, 0, (4, 8), (0, 9), 0, 1, ('back', 0, 5, 0), ('back', 3, 8, 0)),
       'nw': (((14, 11), 153, 0, 0), (0, 5), (2, 8), 0, 0, (4, 8), (0, 9), 0, 1, ('back', 0, 6, 0), ('back', 3, 8, 0))}
HOT, MID, DIM = '#e83a34', '#b01822', '#6e0d18'


def bdraw(T, T2):
    o = {}
    for v in ORDER:
        (w, wd, wf, wh), op, el, f2, h2, ch, ce, cf, chh, so, sc = BLD[v]; R, L = RS[v], LS[v]

        def beat(s, q, e, f2, h2, sh, **k):
            S = add(L, s); e = add(e, s); q = add(q, s); b = {'a': line(add(R, s), add(w, s)), 'd': wd, 'f': wf, 'a2': way(S, e, near(e, q)), 'f2': f2, 's': list(s), 'l': 0, 'p2': palm(q)}
            on = {tuple(t) for t in b['a2']} | {(t[0], t[1]) for t in b['p2']}   # as thick as his other arms: a shaded underside, not a stick
            b['p2'] += [[x, y + 1, 'x'] for x, y in b['a2'][:-1] if (x, y + 1) not in on]
            if wh: b['h'] = 1
            if h2: b['h2'] = 1
            b['o'] = [sh[0], sh[1], sh[2], sh[3], 0]; b.update(k); return b
        hunch = bowed(T2[v], v); mid = (round((op[0] + ch[0]) / 2), round((op[1] + ch[1]) / 2)); sm = (so[0], round((so[1] + sc[1]) / 2), round((so[2] + sc[2]) / 2), so[3])
        x, y = ch[0], ch[1] + 1
        gl = [[x, y, HOT], [x + 1, y, HOT], [x, y + 1, MID], [x + 1, y + 1, MID], [x - 1, y, MID], [x + 2, y, MID], [x, y - 1, MID], [x + 1, y - 1, MID], [x - 1, y - 2, DIM], [x + 2, y - 2, DIM], [x - 2, y + 1, DIM], [x + 3, y + 1, DIM]]
        if v in BACK: gl = [[0, 9, DIM], [1, 7, MID], [0, 11, DIM], [2, 6, DIM]]   # his own back hides the fist: only a rim of light past the elbow
        o[v] = {'top': T[v], 'top2': T2[v], 'gl': [[a - 7, b - 16, c] for a, b, c in gl], 'b': [
            beat((0, 0), mid, (el[0], el[1] + 1), f2, h2, sm), beat((0, -1), op, el, f2, h2, so), beat((0, 0), mid, el, f2, h2, sm),
            beat((0, 1), ch, ce, cf, chh, sc, tp=hunch), beat((0, 0), ch, ce, cf, chh, sc)]}
    return {'T': [0.06, 0.23, 0.05, 0.28, 0.1], 'land': 0.34, 'free': 1, 'v': o}


def build(D, O=None):
    for c in ('paladin', 'shadowknight'): D[c] = copy.deepcopy(D[c])
    A = D['paladin']['arm']; T, _ = tops(A['sw']); A.setdefault('sk', {})['consec'] = consec(T); A.setdefault('ske', {})['consec'] = consec(T, 1)
    B = D['shadowknight']['arm']; T, T2 = tops(B['sw']); B.setdefault('sk', {})['bdraw'] = bdraw(T, T2)
    for m in (A['sk']['consec'], A['ske']['consec'], B['sk']['bdraw']):
        for v, t in m['v'].items():
            assert len(t['b']) == len(m['T'])
            for rows, n in [(t[q], 13) for q in ('top', 'top2') if q in t] + [(b[q], n) for b in t['b'] for q, n in (('tp', 13), ('lg', 5)) if q in b]:
                assert len(rows) == n and all(len(r) == 15 for r in rows), (v, rows)


def main(out):
    head, body = open(SRC).read().split('const PLAYER_DIRS=', 1); D = json.loads(body.rstrip().rstrip(';')); build(D, None)
    if 'player_dirs_sk_b2_knights' not in head: head = head.rstrip() + '\n// paladin Consecrate, shadowknight Blood Draw: tools/player_dirs_sk_b2_knights.py (after skills2).\n'
    open(out, 'w').write(head + 'const PLAYER_DIRS=' + json.dumps(D, separators=(',', ':')) + ';\n'); print('wrote', out, os.path.getsize(out) // 1024, 'KB')


if __name__ == '__main__': main(sys.argv[1] if len(sys.argv) > 1 else SRC)
