"""Card P8b (Art 1, Dec 15): the Bard's songs in 8 directions, each drawn twice: with a lute (PLAYER_DIRS.bard.L.arm.sk, his
playing set, the bare rapier at his hip) and without one (PLAYER_DIRS.bard.arm.sk, he whistles or sings; rapier in hand).
Both versions of a move share one timing. Looks only: songs, sleep and Crescendo still work the moment you press them.
  strum      starting Mending, Dirge, Travel or Chant: hand up by the shoulder, a big sweep down across the strings, back up.
             No lute: left hand up to his mouth, a whistle with a bob and a foot tap
  discord    the same strum, harsh: cap down over his brow, leaning in with a stride, two hacks at the strings
  lullaby    the lute held close, eyes shut, a slow sway with his head tilting. No lute: he leans toward them, whistles, and his
             hand opens toward them
  crescendo  his signature: arm flung up, one huge strum, then the lute swung up high in his left hand, right arm flung wide, head
             back, singing. No lute: both arms gathered in, then thrown wide (the rapier with them), head back, the last note
Which move a song plays: skillMove (js/anim.js). The lute stays in his hands for the whole move, even mid-fight: strumT there and
p8Gear in js/render.js. Extra beat fields used here (p8Swing): lu / lf a held lute, p '+' and p2 = more sleeve.
Run: python3 tools/player_dirs_sk_bard.py <out.js>   (no path = the game's own file, after the owner's OK)"""
import copy, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from player_dirs_bard import ORDER, SRC, HEAD, TORSO, LUTE, LUTE_HEAD, STRUM, RSH, LSH, GRIP, line

LEAN = {'e': (1, 0), 'se': (1, 0), 's': (0, 1), 'sw': (-1, 0), 'w': (-1, 0), 'nw': (-1, 0), 'n': (0, -1), 'ne': (1, 0)}
LEG = {'e': 1, 'se': 1, 's': 1, 'sw': 2, 'w': 1, 'nw': 1, 'n': 1, 'ne': 2}
BACKV = ('n', 'ne', 'nw')

# rows 8-12 playing, without his right (strumming) arm
PLAY = {
 'se': ["....kHnnnnnoSk.", "....kHnnnnonNk.", "....kHooooRNNk.", "....kooQoonNk..", "....kooooonNk.."],
 's':  ["...kHnnnnnnoSk.", "...kHnnnnnonNk.", "...kHnooooRNNk.", "...kHooQoonNk..", "...kkooooonk..."],
 'sw': ["...kHnnnnnoSk..", "..kHnnnnnonNk..", "..kHnooooRNNk..", "..kHooQoonNk...", "..kkooooonk...."],
 'e':  ["....kHnnnNNSok.", "...kHnnnnNNok..", "...kHnnnnnook..", "...kyyyyooQook.", "...kHnnnoooook."],
 'w':  [".koSNHHHnNk....", "..koHHHHnNNk...", "..kooHHnnNNk...", ".kooQoonnyyk...", ".koooonnnnNk..."],
 'n':  ["..koHnnnnnNk...", ".kHHnnnnnnNk...", ".kHHnnnnnnNk...", "..kHyyyyyyyook.", "...kHnnnnnNook."],
 'ne': ["..koHHnnnnNk...", "..kHHnnnnnnNk..", "..kHHnnnnnnNk..", "...kHyyyyyyook.", "....kHnnnnnoook"],
 'nw': ["..koHnnnnNk....", ".kHHnnnnnNk....", ".kHHnnnnnNk....", ".kokyyyyyyk....", ".koHnnnnnNk...."]}


# ---------- his head: cap pulled down over the brow (harsh), tilted (soft), thrown back with an open mouth (the big finish) ----------
def brow(h): return ['.' * 15] + h[:4] + h[5:]


def shift(r, d): return ('.' * d + r)[:15] if d > 0 else (r + '.' * -d)[-15:] if d else r


def tilt(h, d, shut=0):
    out = [shift(r, d) if i < 5 else r for i, r in enumerate(h)]
    if shut: out[5] = out[5].replace('e', 'x')
    return out


SING = {'se': 8, 's': 7, 'sw': 6}


def sing(v):
    h = HEAD[v]
    if v in BACKV: return ['.' * 15] + h[:7]
    if v in 'ew':
        d = -1 if v == 'e' else 1; out = [shift(r, d) for r in h]; r = list(out[7]); r[9 if v == 'e' else 5] = 'k'; out[7] = ''.join(r); return out
    a = h[1].index('k'); top = h[1][:a - 1] + 'k' + h[1][a:]; m = list(h[6]); m[SING[v]] = 'k'; m = ''.join(m)
    return [h[0], top, h[3], h[4], h[5], h[6], m, h[7]]


# ---------- arms ----------
def poly(pts, s=(0, 0)):
    o = []
    for a, b in zip(pts, pts[1:]): o += line(a, b)[(1 if o else 0):]
    return [[x + s[0], y + s[1]] for x, y in o]


def puff(a, v, n=3):
    """a puffed sleeve: the upper arm is two pixels thick"""
    have = {tuple(q) for q in a}; o = []
    for (x, y), (u, w) in list(zip(a, a[1:]))[:min(n, len(a) - 2)]:
        q = (x, y + 1) if abs(u - x) >= abs(w - y) else (x + (1 if x < 7 else -1), y)
        if q not in have: o.append([q[0], q[1], '+'])
    return o


def beat(v, tp, s=(0, 0), l=0, r=None, f=1, h=0, q=None, f2=1, h2=0, hand=1, **k):
    """r / q: his right and left arm as corner points, shoulder to fist (they lean with him)"""
    b = {'tp': tp, 's': list(s), 'l': l}
    if r:
        b['a'] = poly(r, s); b['f'] = f; b['p'] = puff(b['a'], v)
        if h: b['h'] = 1
    if q:
        b['a2'] = poly(q, s); b['f2'] = f2; b['p2'] = puff(b['a2'], v)
        if h2: b['h2'] = 1
    b.update(k); return b


def worn(v, s=(0, 0)): g = GRIP[v]; return [g[0] + s[0], g[1] + s[1], g[3], g[2]]


# the strumming arm: up by his shoulder, on the strings, through them, back at their top edge. (points, in front, behind him)
UP = {'s': ([(3, 9), (1, 8), (1, 5)], 1, 0), 'se': ([(4, 9), (2, 8), (2, 5)], 1, 0), 'sw': ([(3, 9), (1, 8), (0, 5)], 1, 0), 'e': ([(6, 9), (3, 9), (2, 6)], 1, 0),
      'w': ([(8, 9), (12, 8), (12, 5)], 0, 1), 'n': ([(11, 9), (13, 8), (14, 5)], 1, 0), 'ne': ([(12, 9), (14, 8), (14, 5)], 1, 0), 'nw': ([(10, 9), (12, 8), (13, 5)], 1, 0)}
ON = {'s': ([(3, 9), (3, 10), (6, 11)], 1, 0), 'se': ([(4, 9), (4, 10), (7, 11)], 1, 0), 'sw': ([(3, 9), (3, 10), (5, 11)], 1, 0), 'e': ([(6, 9), (6, 10), (9, 11)], 1, 0),
      'w': ([(6, 10), (4, 11)], 1, 0), 'n': ([(11, 9), (13, 10), (10, 11)], 0, 1), 'ne': ([(12, 9), (14, 10), (11, 11)], 0, 1), 'nw': ([(10, 9), (12, 10), (9, 11)], 0, 1)}
THRU = {'s': ([(3, 9), (1, 11), (1, 13)], 1, 0), 'se': ([(4, 9), (2, 11), (2, 13)], 1, 0), 'sw': ([(3, 9), (1, 11), (0, 13)], 1, 0), 'e': ([(6, 9), (4, 11), (3, 13)], 1, 0),
        'w': ([(6, 11), (2, 13)], 1, 0), 'n': ([(11, 9), (14, 11), (14, 12)], 1, 0), 'ne': ([(12, 9), (15, 11), (15, 12)], 1, 0), 'nw': ([(10, 9), (13, 11), (13, 12)], 1, 0)}


def arm(t): return dict(r=t[0], f=t[1], h=t[2])


def strum_lute(v, harsh):
    head = HEAD[v][:5] + LUTE_HEAD[v]; H = brow(head) if harsh else head
    open_, full = H + PLAY[v], head + LUTE[v][:5]
    if harsh:
        n = LEAN[v]; return [beat(v, open_, (0, 0), 0, **arm(UP[v])), beat(v, open_, n, LEG[v], **arm(THRU[v])), beat(v, open_, n, LEG[v], **arm(UP[v])),
                             beat(v, open_, n, LEG[v], **arm(THRU[v])), beat(v, open_, (0, 0), LEG[v], **arm(ON[v]))]
    return [beat(v, open_, (0, 0), 0, **arm(UP[v])), beat(v, open_, (0, 1), LEG[v], **arm(ON[v])), beat(v, open_, (0, 1), LEG[v], **arm(THRU[v])),
            beat(v, open_, (0, 0), 0, **arm(ON[v])), beat(v, full)]


# ---------- no lute: his left hand at his mouth (points, in front, behind him) / opened toward them ----------
MOUTH = {'s': ([(11, 9), (12, 9), (10, 8), (7, 7)], 1, 0), 'se': ([(11, 9), (13, 9), (11, 8), (9, 7)], 1, 0), 'sw': ([(10, 9), (12, 9), (10, 8), (6, 7)], 1, 0),
         'e': ([(11, 9), (12, 8), (11, 7)], 1, 0), 'w': ([(7, 9), (4, 9), (3, 7)], 1, 0),
         'n': ([(3, 9), (0, 8), (4, 6)], 0, 1), 'ne': ([(4, 9), (1, 8), (5, 6)], 0, 1), 'nw': ([(3, 9), (0, 8), (3, 6)], 0, 1)}
HALF = {'s': ([(11, 9), (13, 10), (11, 10)], 1, 0), 'se': ([(11, 9), (13, 10), (12, 10)], 1, 0), 'sw': ([(10, 9), (12, 10), (10, 10)], 1, 0),
        'e': ([(9, 9), (12, 10)], 0, 1), 'w': ([(7, 9), (6, 10), (3, 10)], 1, 0),
        'n': ([(3, 9), (1, 10), (3, 10)], 0, 1), 'ne': ([(4, 9), (2, 10), (4, 10)], 0, 1), 'nw': ([(3, 9), (1, 10), (3, 10)], 0, 1)}
TOWARD = {'s': ([(11, 9), (13, 10), (14, 12)], 1, 0), 'se': ([(11, 9), (14, 11)], 1, 0), 'sw': ([(10, 9), (8, 11), (3, 12)], 1, 0), 'e': ([(10, 9), (15, 8)], 1, 0),
          'w': ([(7, 9), (2, 9), (0, 8)], 1, 0), 'n': ([(3, 9), (1, 7), (1, 3)], 1, 0), 'ne': ([(4, 9), (1, 8), (1, 5)], 1, 0), 'nw': ([(3, 9), (0, 8), (-1, 4)], 1, 0)}


def left(t): return dict(q=t[0], f2=t[1], h2=t[2])


def whistle(v, body, harsh):
    """body: rows 8-12 with his left arm gone, the right one at his side round the rapier"""
    H = brow(HEAD[v]) if harsh else HEAD[v]; n = LEAN[v] if harsh else (0, 1)
    def b(t, s=(0, 0), l=0): return beat(v, H + body, s, l, w=worn(v, s), **left(t))
    return [b(HALF[v]), b(MOUTH[v], n, LEG[v]), b(MOUTH[v], (0, 0), LEG[v] if harsh else 0), b(MOUTH[v], n, LEG[v]), b(HALF[v])]


# ---------- Lullaby ----------
def lull_lute(v):
    full = LUTE[v][:5]; down = [list(r) for r in full]; head = HEAD[v][:5] + LUTE_HEAD[v]; o = []
    for x, y, c in STRUM[v]: down[y - 8][x] = c
    down = [''.join(r) for r in down]
    for k, (d, t) in enumerate(((-1, -1), (0, 0), (1, 1), (0, 0))): o.append(beat(v, tilt(head, t, 1) + (down if k % 2 else full), (d, 0), 0))
    return o


def lull_bare(v, body):
    n = LEAN[v]
    def b(t, s, d, l): return beat(v, tilt(HEAD[v], d, 1) + body, s, l, w=worn(v, s), **left(t))
    return [b(MOUTH[v], (0, 0), -1, 0), b(MOUTH[v], n, 0, LEG[v]), b(TOWARD[v], n, 1, LEG[v]), b(TOWARD[v], n, 0, LEG[v])]


# ---------- Crescendo ----------
HIGH = {'s': ([(3, 9), (1, 7), (0, 3)], 1, 0), 'se': ([(4, 9), (2, 7), (1, 3)], 1, 0), 'sw': ([(3, 9), (1, 7), (0, 3)], 1, 0), 'e': ([(6, 9), (3, 7), (2, 3)], 1, 0),
        'w': ([(8, 9), (12, 7), (12, 3)], 0, 1), 'n': ([(11, 9), (13, 7), (14, 3)], 1, 0), 'ne': ([(12, 9), (14, 7), (15, 3)], 1, 0), 'nw': ([(10, 9), (12, 7), (13, 3)], 1, 0)}
WIDE_R = {'s': ([(3, 9), (-2, 7)], 1, 0), 'se': ([(4, 9), (-1, 7)], 1, 0), 'sw': ([(3, 9), (-2, 7)], 1, 0), 'e': ([(6, 9), (1, 7)], 1, 0),
          'w': ([(9, 9), (14, 7)], 0, 1), 'n': ([(11, 9), (16, 7)], 1, 0), 'ne': ([(12, 9), (17, 7)], 1, 0), 'nw': ([(10, 9), (15, 7)], 1, 0)}
WIDE_L = {'s': ([(11, 9), (16, 7)], 1, 0), 'se': ([(11, 9), (16, 7)], 1, 0), 'sw': ([(10, 9), (15, 7)], 1, 0), 'e': ([(9, 9), (15, 7)], 0, 1),
          'w': ([(7, 9), (2, 9), (0, 7)], 1, 0), 'n': ([(3, 9), (-2, 7)], 1, 0), 'ne': ([(4, 9), (-1, 7)], 1, 0), 'nw': ([(3, 9), (-2, 7)], 1, 0)}
# the lute up high: its middle, which way the neck leans, and his left arm under it
ALOFT = {'s': ((15, 3), 1, [(11, 9), (13, 8), (14, 5)]), 'se': ((15, 3), 1, [(11, 9), (13, 8), (14, 5)]), 'sw': ((14, 3), 1, [(10, 9), (12, 8), (13, 5)]),
         'e': ((16, 3), 1, [(9, 9), (13, 8), (15, 5)]), 'w': ((-1, 3), -1, [(7, 9), (2, 9), (0, 5)]),
         'n': ((-1, 3), -1, [(3, 9), (1, 8), (0, 5)]), 'ne': ((0, 3), -1, [(4, 9), (2, 8), (1, 5)]), 'nw': ((-2, 3), -1, [(3, 9), (1, 8), (-1, 5)])}
SHAPE = {-6: "......Q", -5: ".....Q", -4: ".....o", -3: "....o", -2: ".ooo", -1: "ooooo", 0: "ooQoo", 1: "ooooo", 2: ".ooo"}   # the lute on his back, stood up


def lute(c, d):
    return [[c[0] + (x - 2) * d, c[1] + y, ch] for y, r in SHAPE.items() for x, ch in enumerate(r) if ch != '.']


def cres_lute(v):
    open_ = HEAD[v][:5] + LUTE_HEAD[v] + PLAY[v]; none = sing(v) + TORSO[v]['top2'][:5]; c, d, la = ALOFT[v]; fb = v in 'e'
    def up(dy): return beat(v, none, (0, 0), LEG[v], q=[la[0], la[1], (la[2][0], la[2][1] + dy)], f2=0 if fb else 1, h2=1 if fb else 0, lu=lute((c[0], c[1] + dy), d), lf=0 if fb else 1, **arm(WIDE_R[v]))
    return [beat(v, open_, (0, 0), 0, **arm(HIGH[v])), beat(v, open_, (0, 1), LEG[v], **arm(THRU[v])), up(0), up(1), beat(v, open_, (0, 0), 0, **arm(ON[v]))]


def cres_bare(v):
    N = TORSO[v]['top2'][:5]; right = v in BACKV or v == 'w'; g = GRIP[v]; flare = 45 if right else 315
    R0 = ([RSH[v], (g[0], g[1])], g[2], 1 if v == 'w' else 0)
    def b(head, s, l, r, q, d): return beat(v, head + N, s, l, d=d, **arm(r), **left(q))
    lo = lambda t: ([t[0][0]] + [(x, y + 2) for x, y in t[0][1:]], t[1], t[2])
    return [b(brow(HEAD[v]), (0, 1), 0, R0, HALF[v], g[3]), b(HEAD[v], (0, 0), LEG[v], lo(WIDE_R[v]), lo(WIDE_L[v]), 90 if right else 270),
            b(sing(v), (0, 0), LEG[v], WIDE_R[v], WIDE_L[v], flare), b(sing(v), (0, 0), LEG[v], WIDE_R[v], WIDE_L[v], flare), b(HEAD[v], (0, 0), 0, lo(WIDE_R[v]), lo(WIDE_L[v]), 90 if right else 270)]


TIMES = {'strum': [0.18, 0.08, 0.12, 0.08, 0.12], 'discord': [0.18, 0.08, 0.1, 0.08, 0.14], 'lullaby': [0.24, 0.2, 0.24, 0.2], 'crescendo': [0.22, 0.08, 0.2, 0.2, 0.12]}


def build(D, O=None):
    d = D['bard'] = copy.deepcopy(D['bard']); A, L = d['arm'], d['L']['arm']; rest = {v: A['mv']['p3']['v'][v]['top2'][8:13] for v in ORDER}
    bare = {'strum': lambda v: whistle(v, rest[v], 0), 'discord': lambda v: whistle(v, rest[v], 1), 'lullaby': lambda v: lull_bare(v, rest[v]), 'crescendo': cres_bare}
    play = {'strum': lambda v: strum_lute(v, 0), 'discord': lambda v: strum_lute(v, 1), 'lullaby': lull_lute, 'crescendo': cres_lute}
    for box, F in ((A, bare), (L, play)):
        box['sk'] = {}
        for k, T in TIMES.items():
            m = {'T': T, 'arm': 'n', 'v': {v: {'top': F[k](v)[0]['tp'], 'b': F[k](v)} for v in ORDER}}
            if k != 'lullaby': m['free'] = 1   # not aimed at anyone: he keeps the way he faces
            box['sk'][k] = m
            for v in ORDER:
                assert len(m['v'][v]['b']) == len(T), (k, v)
                for b in m['v'][v]['b']: assert len(b['tp']) == 13 and all(len(r) == 15 for r in b['tp']), (k, v, b['tp'])
    return d


def main(out):
    head, body = open(SRC).read().split('const PLAYER_DIRS=', 1); D = json.loads(body.rstrip().rstrip(';')); build(D)
    if 'player_dirs_sk_bard' not in head: head = head.rstrip() + '\n// bard songs: tools/player_dirs_sk_bard.py (after player_dirs_bard.py).\n'
    open(out, 'w').write(head + 'const PLAYER_DIRS=' + json.dumps(D, separators=(',', ':')) + ';\n'); print('wrote', out, os.path.getsize(out) // 1024, 'KB')


if __name__ == '__main__': main(sys.argv[1] if len(sys.argv) > 1 else SRC)
