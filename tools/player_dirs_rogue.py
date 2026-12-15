"""Card P8, the Rogue (Art 1, Dec 14): 8 directions, standing, walking and fighting with two daggers, right-handed.

Model sheet (off his approved south-east view, PLAYER15.rogue.e.s moved one pixel right so his feet stand on cols 4-10):
hood's point on row 0 over col 7 (one pixel back on the side views), hood 9 wide square-on (cols 3-11) and 8 turned (4-11, as
approved), mask row 6, short cape rows 7-8, sleeves row 9, hands row 10, belt row 11, ragged hem row 13, feet row 16.
From behind: plain hood, no mask; the cape's shadow falls in a point down his back and shifts as he turns.
Drawn by hand: s, se, n, ne, e. Mirrored and re-lit (light top-left): sw, nw, w.
The steel glint at his right hip (letter l) is part of the approved look: shown from the front while that hand is empty.
Daggers: main in the right hand, off-hand in the left, low and ready, tips down and a little out; side views ahead and down.
Moves (a beat: right fist, its blade angle clockwise from up, layer; left fist the same way; lean; legs):
  sw    one thrust with the main dagger: drawn back to the hip, straight at the enemy, a short hold.
  dbl   Stab: right hand straight in, then the left from shoulder height, slanting down. Same seconds as today's pose, the
        hits on beats 1 and 4. With an empty left hand it is a fist, with an empty right hand likewise.
  p1-p3 right straight, low right, left cross; main = p1 (Backstab, Gouge... bare-handed); pdblb = right straight, then a
        left uppercut.
Facing away the thrust goes past his head or shoulder, behind him, so the blade shows. No trail: stabs don't sweep.
Run: python3 tools/player_dirs_rogue.py <out.js>   writes a copy of player_dirs.js with the Rogue added."""
import json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
SRC = os.path.join(ROOT, 'js', 'data', 'player_dirs.js')
ORDER = ['n', 'ne', 'e', 'se', 's', 'sw', 'w', 'nw']
SWAP = {'H': 'd', 'd': 'H', 'A': 'Q', 'Q': 'A'}


def relit(rows): return [''.join(SWAP.get(c, c) for c in r[::-1]) for r in rows]


# rows 0-8: hood, mask and cape
TOP = [".......k.......", "......kAk......", ".....kAAak.....", "....kAAaaQk...."]
HEAD = {
 's': TOP + ["...kAkkkkkQk...", "...kAsesesQk...", "...kARRRRRQk...", "..kAAaRRRaQQk..", "..kAAannnaaQk.."],
 'se': TOP + ["....kAkkkkQk...", "....kAseseQk...", "....kARRRRQk...", "...kAAaRRaQQk..", "..kAAaannaaQk.."],
 'n': TOP + ["...kAAAaaaQk...", "...kAAAaaaQk...", "...kAaaaaQQk...", "..kAaQQQQQaQk..", "..kAAAaaaaaQk.."],
 'ne': TOP + ["....kAAAaaQk...", "....kAAAaaQk...", "....kAaaaQQk...", "..kAaQQQQQaaQk.", "..kAAAaaaaaaQk."],
 'e': ["......k........", ".....kAk.......", ".....kAAkk.....", "....kAAAaak....", "....kAAakkkk...", "....kAAkssek...",
       "....kAAARRRk...", "...kAAAaRRQk...", "...kAAAaaaQk..."]}
HEAD['sw'] = TOP + relit(HEAD['se'])[4:]; HEAD['sw'][8] = "..kAaannaaQQk.."
HEAD['sw'][4:7] = ["...kAkkkkQk....", "...kAeseSQk....".replace('S', 's'), "...kARRRRQk...."]
HEAD['nw'] = TOP + ["...kAAaaaQk....", "...kAAaaaQk....", "...kAaaaQQk....", ".kAAaQQQQQaQk..", ".kAAAaaaaaaQk.."]
HEAD['w'] = ["........k......", ".......kAk.....", ".....kkAak.....", "....kAAaaQk....", "...kkkkAaQk....", "...kesskaQk....", "...kRRRaaQk....",
             "...kARRaaQQk...", "...kAaaaaQQk..."]
# rows 9-12 by kind: bare (both hands empty), arm (right hand holds the dagger), top (no right arm), top2 (no arms)
LOW = ["...kyyyyyyyNk..", "...kHnnnnnNdk.."]; GLINT = ["..klyyyyyyyNk..", "..klHnnnnnNdk.."]
S_ = {'bare': ["..kHHnnnnnNNk..", "..kSHnnnnnNSk.."], 'top': ["...kHnnnnnNNk..", "...kHnnnnnNSk.."], 'top2': ["...kHnnnnnNk...", "...kHnnnnnNk..."], 'topL': ["..kHHnnnnnNk...", "..kSHnnnnnNk..."]}
SE = {'bare': ["..kHHnnnnnNNNk.", "..kSHnnnnnNNSk."], 'top': ["...kHnnnnnNNNk.", "...kHnnnnnNNSk."], 'top2': ["...kHnnnnnNNk..", "...kHnnnnnNNk.."], 'topL': ["..kHHnnnnnNNk..", "..kSHnnnnnNNk.."]}
SW = {'bare': [".kHHHnnnnnNNk..", ".kSHHnnnnnNSk.."], 'top': ["..kHHnnnnnNNk..", "..kHHnnnnnNSk.."], 'top2': ["..kHHnnnnnNk...", "..kHHnnnnnNk..."], 'topL': [".kHHHnnnnnNk...", ".kSHHnnnnnNk..."]}
# from behind his right hand is on the viewer's right; the cape's shadow falls in a point down his back (chest letters, so
# it takes the colour of whatever he wears there)
N_ = {'bare': ["..kHHnNNNnNNk..", "..kSHnnNnnNSk.."], 'top': ["..kHHnNNNnNk...", "..kSHnnNnnNk..."], 'top2': ["...kHnNNNnNk...", "...kHnnNnnNk..."], 'topL': ["...kHnNNNnNNk..", "...kHnnNnnNSk.."]}
NE = {'bare': ["..kHHNNNnnNNNk.", "..kSHnNnnnNNSk."], 'top': ["..kHHNNNnnNNk..", "..kSHnNnnnNNk.."], 'top2': ["...kHNNNnnNNk..", "...kHnNnnnNNk.."], 'topL': ["...kHNNNnnNNNk.", "...kHnNnnnNNSk."]}
NW = {'bare': [".kHHHnnNNNNNk..", ".kSHHnnnNnNSk.."], 'top': [".kHHHnnNNNNk...", ".kSHHnnnNnNk..."], 'top2': ["..kHHnnNNNNk...", "..kHHnnnNnNk..."], 'topL': ["..kHHnnNNNNNk..", "..kHHnnnNnNSk.."]}
ELOW = ["....kyyyyyyk...", "....kHnnnNdk..."]; WLOW = ["...kyyyyyyk....", "...kHnnnNdk...."]
E_ = {'bare': ["....kHnHNnNkk..", "....kHnSsnNSk.."], 'arm': ["....kHnHNnNkk..", "....kHnHSnNSk.."],
      'top': ["....kHnnnnNkk..", "....kHnnnnNSk.."], 'top2': ["....kHnnnnNk...", "....kHnnnnNk..."], 'topL': ["....kHnHNnNk...", "....kHnSsnNk..."]}
W_ = {'bare': ["..kkHnHNnNk....", "..kSHnsSnNk...."], 'arm': [".kkkHnHNnNk....", ".kSHHnsSnNk...."],
      'top': ["...kHnHNnNk....", "...kHnsSnNk...."], 'top2': ["...kHnnnnNk....", "...kHnnnnNk...."], 'topL': ["..kkHnnnnNk....", "..kSHnnnnNk...."]}
MID = {'s': S_, 'se': SE, 'sw': SW, 'n': N_, 'ne': NE, 'nw': NW, 'e': E_, 'w': W_}
# rows 13-17: ragged hem and legs, standing and the two steps
FEET = {'s': ["....kwwkwwk....", "....kOOkOOk....", ".....kk.kk....."], 'a': ["....kOOkwwk....", ".....kkkOOk....", "........kk....."],
        'b': ["....kwwkOOk....", "....kOOkkk.....", ".....kk........"]}
EFEET = {'s': [".....kwwwk.....", ".....kOOOOk....", "......kkkk....."], 'a': ["....kwkkkwk....", "...kOOk.kOOk...", "....kk...kk...."],
         'b': ["....kdkkkwk....", "...kOOk.kOOk...", "....kk...kk...."]}
HEM = {'s': ["...kHnNnNNdk...", "....kwwkwwk...."], 'se': ["...kHnNnnNNdk..", "....kwwkwwkk..."], 'e': ["....kHnNnNdk...", ".....kwwwk....."],
       'w': ["...kHnNnNdk....", ".....kwwwk....."]}


def legs(v, f):
    if v in ('e', 'w'):
        g = EFEET[f] if v == 'e' else [r[::-1] for r in EFEET[f]]
        return HEM[v] + g
    return HEM['se' if v in ('se', 'ne') else 's'] + FEET[f]


def top(v, kind, glint=False):
    m = MID[v]; low = ELOW if v == 'e' else WLOW if v == 'w' else GLINT if glint and v in ('s', 'se', 'sw') else LOW
    return HEAD[v] + m.get(kind, m['bare']) + low


def views(kind, glint): return {v: {f: top(v, kind, glint) + legs(v, f) for f in 'sab'} for v in ORDER}


# grips: main [x, y, 1 = in front, angle clockwise from up]; off hand ['held', x, y, front, drop, turn from pointing down]
GRIP = {'s': [3, 10, 1, 205], 'se': [3, 10, 1, 195], 'sw': [2, 10, 1, 220], 'e': [8, 10, 1, 145], 'w': [2, 10, 0, 245],
        'n': [11, 10, 0, 150], 'ne': [12, 10, 1, 135], 'nw': [11, 10, 0, 160]}
OFF = {'s': ['held', 11, 10, 1, 0, -25], 'se': ['held', 12, 10, 1, 0, -20], 'sw': ['held', 11, 10, 1, 0, -15], 'e': ['held', 11, 10, 0, 0, -65],
       'w': ['held', 7, 10, 1, 0, 30], 'n': ['held', 3, 10, 0, 0, 30], 'ne': ['held', 3, 10, 0, 0, 20], 'nw': ['held', 2, 10, 1, 0, 15]}

# ---------- moves ----------
R_SH = {'s': (3, 9), 'se': (3, 9), 'sw': (3, 9), 'e': (7, 9), 'w': (7, 9), 'n': (11, 9), 'ne': (11, 9), 'nw': (11, 9)}
L_SH = {'s': (11, 9), 'se': (11, 9), 'sw': (11, 9), 'e': (8, 9), 'w': (7, 9), 'n': (3, 9), 'ne': (3, 9), 'nw': (3, 9)}
AIM = {'n': 345, 'ne': 45, 'e': 90, 'se': 115, 's': 165, 'sw': 235, 'w': 270, 'nw': 315}
LEAN = {'n': (0, -1), 'ne': (1, 0), 'e': (1, 0), 'se': (1, 0), 's': (0, 1), 'sw': (-1, 0), 'w': (-1, 0), 'nw': (-1, 0)}
STEP = {'n': 1, 'ne': 2, 'e': 1, 'se': 1, 's': 1, 'sw': 2, 'w': 1, 'nw': 1}
#        right hand: [drawn back], [at the enemy], [low punch]                left hand: [ready, up], [at the enemy], [rest]
R_BACK = {'s': (1, 9), 'se': (1, 10), 'sw': (4, 11), 'e': (4, 10), 'w': (11, 9), 'n': (13, 10), 'ne': (12, 11), 'nw': (13, 10)}
R_HIT = {'s': (4, 13), 'se': (11, 10), 'sw': (-1, 11), 'e': (13, 8), 'w': (1, 8), 'n': (12, 4), 'ne': (14, 6), 'nw': (2, 6)}
R_LOW = {'s': (5, 14), 'se': (10, 13), 'sw': (0, 13), 'e': (13, 11), 'w': (1, 11), 'n': (13, 6), 'ne': (14, 8), 'nw': (1, 8)}
P_HIT = dict(R_HIT, se=(12, 9), nw=(1, 5)); P_LOW = dict(R_LOW, se=(12, 11), nw=(0, 7))   # bare fists are shorter than a blade
R_REST = {'s': (2, 11), 'se': (2, 11), 'sw': (4, 11), 'e': (6, 11), 'w': (9, 11), 'n': (12, 11), 'ne': (13, 11), 'nw': (12, 11)}
L_UP = {'s': (13, 7), 'se': (14, 7), 'sw': (12, 7), 'e': (12, 6), 'w': (11, 8), 'n': (1, 7), 'ne': (1, 8), 'nw': (0, 7)}
L_HIT = {'s': (10, 13), 'se': (15, 11), 'sw': (3, 11), 'e': (13, 10), 'w': (1, 10), 'n': (2, 4), 'ne': (12, 5), 'nw': (0, 6)}
L_REST = {'s': (12, 10), 'se': (13, 10), 'sw': (11, 10), 'e': (11, 10), 'w': (8, 10), 'n': (2, 10), 'ne': (2, 10), 'nw': (1, 10)}
L_AIM = {'n': 15, 'ne': 45, 'e': 110, 'se': 140, 's': 195, 'sw': 240, 'w': 250, 'nw': 315}
BEHIND = {'n', 'ne', 'nw'}                            # what reaches at the enemy goes behind him
R_HID, L_HID = {'w', 'nw'}, {'e', 'ne'}               # arms that pass behind his body


def line(a, b):
    n = max(abs(b[0] - a[0]), abs(b[1] - a[1]), 1)
    return [[round(a[0] + (b[0] - a[0]) * i / n), round(a[1] + (b[1] - a[1]) * i / n)] for i in range(n + 1)]


def beat(v, right, rd=None, left=None, ld=None, lean=0, step=0):
    """right / left: where each fist goes (left None = the arm just hangs, drawn in the body); rd / ld: where the blade points."""
    s = [LEAN[v][0] * lean, LEAN[v][1] * lean]; mv = lambda p: (p[0] + s[0], p[1] + s[1])
    b = {'a': line(mv(R_SH[v]), mv(right)), 'f': 0 if v in BEHIND or v in R_HID else 2 if v == 'se' and step else 1, 's': s, 'l': STEP[v] if step else 0}
    if v in R_HID: b['h'] = 1
    if rd is not None: b['d'] = rd % 360
    if left:
        b['a2'] = line(mv(L_SH[v]), mv(left)); b['f2'] = 0 if v in BEHIND or v in L_HID else 1
        if v in L_HID: b['h2'] = 1
        if ld is not None: b['d2'] = ld - 180        # the off-hand dagger is drawn pointing down
    return b


def move(T, fn):
    return {'T': T, 'arm': 'H', 'v': {v: {'top': top(v, 'top'), 'top2': top(v, 'top2'), 'b': fn(v)} for v in ORDER}}


def jab(v, hand, to, lean=0, step=0):
    """One bare-handed beat: a sleeve drawn into the body's own rows (tp) as far as the wrist, then a 2x2 fist of skin, so it
    reads on his dark clothes. The other arm hangs. Reaching away from us, both only show where his body doesn't cover them."""
    right = hand == 'R'; back = v in BEHIND or v in (R_HID if right else L_HID); q = line((R_SH if right else L_SH)[v], to)
    g = [list(r) for r in top(v, 'top' if right else 'topL', True)]; n = max(1, len(q) - 2); sl = set()
    for x, y in q[:n]:
        for c in ((x, y), (x, y + 1) if abs(to[0] - q[0][0]) >= abs(to[1] - q[0][1]) else (x + 1, y)): sl.add(c)
    sl = {c for c in sl if 0 <= c[0] < 15 and 0 <= c[1] < 13 and not (back and g[c[1]][c[0]] != '.')}
    for x, y in sl:
        for a, b in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if 0 <= a < 15 and 0 <= b < 13 and (a, b) not in sl and (g[b][a] == '.' or not back): g[b][a] = 'k' if g[b][a] == '.' else g[b][a]
    for x, y in sl: g[y][x] = 'H' if (x, y - 1) not in sl else 'N'
    s = [LEAN[v][0] * lean, LEAN[v][1] * lean]; x, y = to[0] + s[0], to[1] + s[1]
    arm = [[x + 1, y], [x + 1, y + 1], [x, y + 1], [x, y]]
    if q[n:-1]: arm = [[a + s[0], b + s[1]] for a, b in q[n:-1]] + arm
    b = {'a': arm, 'f': 0 if back else 2, 's': s, 'l': STEP[v] if step else 0, 'tp': [''.join(r) for r in g]}
    if back and v not in ('n',): b['h'] = 1
    return b


def fists(T, fn): return {'T': T, 'arm': 's', 'v': {v: {'top': top(v, 'top', True), 'b': fn(v)} for v in ORDER}}


def moves():
    ready = lambda v: {'sw': 165}.get(v, GRIP[v][3]); off = lambda v: OFF[v][5] + 180
    sw = move([0.16, 0.08, 0.14], lambda v: [
        beat(v, R_BACK[v], AIM[v], lean=-1 if v != 'n' else 0), beat(v, R_HIT[v], AIM[v], lean=1, step=1), beat(v, R_HIT[v], AIM[v], lean=0, step=1)])
    dbl = move([0.06, 0.2, 0.14, 0.08, 0.22], lambda v: [
        beat(v, R_BACK[v], AIM[v], L_REST[v], off(v)), beat(v, R_HIT[v], AIM[v], L_REST[v], off(v), 1, 1),
        beat(v, R_REST[v], ready(v), L_UP[v], L_AIM[v]), beat(v, R_REST[v], ready(v), L_UP[v], L_AIM[v], 1),
        beat(v, R_REST[v], ready(v), L_HIT[v], L_AIM[v], 1, 1)])
    P = [0.16, 0.08, 0.1]; one = lambda to: lambda v: [jab(v, 'R', R_BACK[v]), jab(v, 'R', to[v], 1, 1), jab(v, 'R', to[v], 0, 1)]
    p1, p2 = fists(P, one(P_HIT)), fists(P, one(P_LOW))
    p3 = fists(P, lambda v: [jab(v, 'L', L_BACK[v]), jab(v, 'L', L_HIT[v], 1, 1), jab(v, 'L', L_HIT[v], 0, 1)])
    up = fists([0.06, 0.2, 0.14, 0.08, 0.22], lambda v: [
        jab(v, 'R', R_BACK[v]), jab(v, 'R', P_HIT[v], 1, 1), jab(v, 'L', L_BACK[v]), jab(v, 'L', L_LOW[v], 1), jab(v, 'L', L_TOP[v], 1, 1)])
    return sw, {'dbl': dbl, 'p1': p1, 'p2': p2, 'p3': p3, 'main': p1, 'pdblb': up}


# the left fist drawn back, and dropped low before the uppercut
L_BACK = {'s': (13, 9), 'se': (14, 10), 'sw': (12, 10), 'e': (4, 10), 'w': (9, 10), 'n': (0, 10), 'ne': (0, 10), 'nw': (0, 10)}
L_LOW = {'s': (10, 12), 'se': (13, 11), 'sw': (6, 12), 'e': (12, 11), 'w': (3, 11), 'n': (1, 9), 'ne': (0, 10), 'nw': (-1, 10)}
# the uppercut's top: in front of him at chin height, toward the enemy
L_TOP = {'s': (9, 8), 'se': (14, 6), 'sw': (2, 7), 'e': (13, 5), 'w': (1, 5), 'n': (2, 2), 'ne': (13, 3), 'nw': (0, 3)}


def build(D, O):
    sw, mv = moves()
    R = dict(views('bare', True), arm={'V': views('arm', False), 'w': GRIP, 'o': OFF, 'sh': {}, 'sw': sw, 'mv': mv})
    for V in (R, R['arm']['V']):
        for v in ORDER:
            for f in 'sab': assert len(V[v][f]) == 18 and all(len(r) == 15 for r in V[v][f]), (v, f, [(i, len(r)) for i, r in enumerate(V[v][f]) if len(r) != 15])
    for m in [sw] + list(mv.values()):
        for v in ORDER:
            for g in [m['v'][v][k] for k in ('top', 'top2') if k in m['v'][v]] + [q['tp'] for q in m['v'][v]['b'] if 'tp' in q]: assert len(g) == 13 and all(len(r) == 15 for r in g), v
    return R


def main(out):
    s = open(SRC).read(); head, body = s.split('const PLAYER_DIRS=', 1); D = json.loads(body.rstrip().rstrip(';'))
    O = json.loads(subprocess.check_output(['node', '-e', "const s=require('fs').readFileSync(process.argv[1],'utf8').replace(/^const /gm,'global.');(0,eval)(s);"
                                            "process.stdout.write(JSON.stringify(OFFHAND_LOOKS))", os.path.join(ROOT, 'js/data/offhands.js')]))
    D['rogue'] = build(D, O)
    if 'player_dirs_rogue' not in head: head = head.rstrip() + '\n// rogue: tools/player_dirs_rogue.py\n'
    open(out, 'w').write(head + 'const PLAYER_DIRS=' + json.dumps(D, separators=(',', ':')) + ';\n'); print('wrote', out, os.path.getsize(out) // 1024, 'KB')


if __name__ == '__main__':
    if len(sys.argv) < 2: sys.exit('usage: player_dirs_rogue.py <out.js>')
    main(sys.argv[1])
