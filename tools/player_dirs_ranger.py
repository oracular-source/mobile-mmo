"""Card P8, the Ranger (Art 1, Dec 14) in 8 directions: standing, walking, his bow shot and the bare-handed rock throw.

Model sheet (off his approved south-east look, PLAYER15.ranger.ne.s, moved one pixel right so his legs sit on cols 4-10
like every other class): hood 9 wide, cols 3-11, rows 0-5, its cowl on the shoulders row 6; sleeves rows 7-9; belt row 10
with a hand at each end; tunic to row 12, split twice at the hem; feet on row 16. The hood is green all round, the face is
the opening: a head turn is where the opening sits. The belt's wrap (the two-pixel knot above it) is on his LEFT hip.
Bow: a right-handed archer holds it in the LEFT hand and draws with the right, so it rides the left hand in all 8 views,
string toward him, carried low. The quiver is the off-hand item: feathers over his RIGHT shoulder, as in the approved look
(viewer's left from the front), worn on his back from behind, down his back side-on. QUIVER = 'left' swaps the shoulder.
Shot (3 beats, same 0.29 s as before, the arrow leaves at 0.13 s): full draw, release, lowering. The bow's own straight
string can't be left out by the drawing code, so the draw paints ink over it and draws the bent string on top.
Run: python3 tools/player_dirs_ranger.py <out.js>   writes a copy of player_dirs.js with the Ranger added."""
import json, math, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE)
SRC = os.path.join(ROOT, 'js', 'data', 'player_dirs.js')
from player_dirs_group1 import ORDER, line
QUIVER = 'right'
INK, STR, SHAFT, STEEL = '#0b0a0f', '#e8e2cf', '#9a7448', '#d8dde4'

# ---------- the body ----------
TOP = [".....kkkkk.....", "....kAAAAAk....", "...kAAAaaaQk..."]
HEAD = {
 's': TOP + ["...kAsssssak...", "...kAsesesQk...", "...kAsssssQk...", "..kAAsssssQQk.."],
 'se': TOP + ["...kAAssssak...", "...kAsessesk...", "...kAssssssk...", "...kAAssssQQk.."],
 'sw': TOP + ["...kAssssaQk...", "...ksessesQk...", "...kssssssQk...", "..kAAssssQQk..."],
 'n': TOP + ["...kAAaaaaQk...", "...kAAaaaaQk...", "...kAaaaaQQk...", "..kAQQQQQQQQk.."],
 'ne': TOP + ["...kAAaaaaQk...", "...kAAaaaask...", "...kAaaaaQsk...", "..kAQQQQQQQQk.."],
 'nw': TOP + ["...kAAaaaaQk...", "...ksAaaaaQk...", "...ksAaaaQQk...", "..kAQQQQQQQQk.."],
 'e': ["......kkkk.....", ".....kAAAAk....", "....kAAAaaQk...", "....kAAasssk...", "....kAAasesk...", "....kAAassssk..", "....kAAaQssk..."],
 'w': [".....kkkk......", "....kAAAAk.....", "...kAAaaaQk....", "...ksssaQQk....", "...ksesaQQk....", "..kssssaQQk....", "...kssAaQQk...."]}
HEM = ["..kHnnnnnnNNk..", "..kHnkNnNkNdk.."]
# rows 7-12: both arms / no arms (the swings draw their own); a single missing arm is the two halves put together
BODY = {
 's': ["..kAHnnnnnNQk..", ".kHHnnnnnnNNNk.", ".kHnnnnnyynNNk.", ".ksyyyyyyyyNSk."] + HEM,
 'se': ["...kAHnnnnNQk..", "..kHHnnnnnNNNk.", "..kHnnnnyynNNk.", "..ksyyyyyyyNSk.", "...kHnnnnnNNk..", "...kHnkNnkNdk.."],
 'sw': ["..kAHnnnnNQk...", ".kHHHnnnnnNNk..", ".kHHnyynnnnNk..", ".ksHyyyyyyySk..", "..kHHnnnnnNk...", "..kHnkNnkNdk..."],
 'n': ["..kAHAaaaQNQk..", ".kHHnnAaQnNNNk.", ".kHnnnnnnnnNNk.", ".ksyyyyyyyyNSk."] + HEM,
 'e': ["....kAHnnNQk...", "...kHnNHndNk...", "...kHnNHndNk...", "...kyydSsdyk...", "...kHnnnnNNk...", "...kHnkNnNdk..."],
 'w': ["...kAHnnNQk....", "...kHnHndnNk...", "...kHnHndnNk...", "...kydsSdyyk...", "...kHHnnnnNk...", "...kHnNnkNdk..."]}
NONE = {
 's': ["..kAHnnnnnNQk..", "...kHnnnnnNk...", "...kHnnnyyNk...", "...kyyyyyyNk..."] + HEM,
 'se': ["...kAHnnnnNQk..", "....kHnnnnNk...", "....kHnnyyNk...", "....kyyyyyNk..."] + BODY['se'][4:],
 'sw': ["..kAHnnnnNQk...", "...kHnnnnNk....", "...kHyynnNk....", "...kHyyyyyk...."] + BODY['sw'][4:],
 'n': ["..kAHAaaaQNQk..", "...kHnAaQnNk...", "...kHnnnnnNk...", "...kyyyyyyNk..."] + HEM,
 'e': ["....kAHnnNQk...", "....kHnnnNk....", "....kHnnnNk....", "...kyyyyyyyk..."] + BODY['e'][4:],
 'w': ["...kAHnnNQk....", "....kHnnnNk....", "....kHnnnNk....", "...kyyyyyyyk..."] + BODY['w'][4:]}
for T in (BODY, NONE): T['ne'] = T['nw'] = T['n']
# the bow hand (his left): most views hold it where the hand already hangs; side-on it comes forward
ARMED = dict(BODY)
ARMED['e'] = BODY['e'][:2] + ["...kHnNHndNkkk.", "...kyydSsdyNNSk", "...kHnnnnNNkkk.", BODY['e'][5]]
ARMED['w'] = ["...kAHnnNQk....", "...kHnHndnNk...", "..kkHHndnnNk...", ".kSsNdyyyyyk...", "..kkHHnnnnNk...", BODY['w'][5]]


def half(v, right):   # one arm gone: right = his right arm (viewer's left from the front, right from behind)
    left_side = (v in ('s', 'se', 'sw')) == right
    if v == 'e': return NONE[v] if right else BODY[v]
    if v == 'w': return BODY[v] if right else NONE[v]
    return [(n[:7] + b[7:]) if left_side else (b[:7] + n[7:]) for b, n in zip(BODY[v], NONE[v])]


def views(B, W):   # W: the Warrior's finished views, for the trousers and boots (rows 13-17, the same on both)
    V = {}
    for v in ORDER:
        V[v] = {f: HEAD[v] + B[v] + W[v][f][13:] for f in 'sab'}
    return V


# ---------- the bow, turned exactly like js/render.js tiltRows / p8Turn (blade kind), to know where its string goes ----------
def turn(pts, deg):
    k = math.floor(deg / 90 + 0.5); r = deg - k * 90; n = 1; sg = 0
    if abs(r) > 1e-6:
        sg = 1 if r > 0 else -1
        for m in (2, 3, 4):
            if abs(math.atan(1 / m) - math.radians(abs(r))) < abs(math.atan(1 / n) - math.radians(abs(r))): n = m
    out = []
    for x, y in pts:
        d = -y; u, v = x + (sg * ((d + (n >> 1)) // n) if sg else 0), y
        for _ in range(k % 4): u, v = -v, u
        out.append((u, v))
    return out


def drawn(fist, deg, hand, aim, head, hide=None):
    """Loose pixels of a full draw: ink over the straight string, the bent string to the hand, the arrow from the hand to
    past the bow. The string never crosses his face (head). aim = one step toward the enemy. hide = pixels his body covers (a bow held beyond him)."""
    at = lambda q: [(fist[0] + x, fist[1] + y) for x, y in turn(q, deg)]
    top, bot = at([(-2, -6), (-2, 3)]); P = {}
    for q in line(top, hand) + line(hand, bot):
        if q not in head: P[q] = STR
    n = max(abs(fist[0] - hand[0]), abs(fist[1] - hand[1])) + 3
    for i in range(1, n + 1): P[(hand[0] + aim[0] * i, hand[1] + aim[1] * i)] = STEEL if i >= n - 1 else SHAFT
    P[hand] = STR
    return [[x, y, c] for (x, y), c in P.items() if not hide or (x, y) not in hide]


# ---------- the shot: per view [draw, release, lower]; each: bow arm path, angle, front, drawing arm path, front, lean, legs ----------
AIM = {'e': (1, 0), 'se': (1, 1), 's': (0, 1), 'sw': (-1, 1), 'w': (-1, 0), 'nw': (-1, -1), 'n': (0, -1), 'ne': (1, -1)}
DEG = {'e': 0, 'se': 45, 's': 90, 'sw': 135, 'w': 180, 'nw': 225, 'n': 270, 'ne': 315}
SHOT = {
 'e': dict(a=[(10, 8), (14, 8)], f=1, hand=(7, 7), a2=[(4, 8), (6, 8), (7, 7)], f2=1, rel=[(5, 8), (3, 8), (2, 7)], low=([(10, 8), (13, 9)], 27), down=[(6, 8), (6, 10)], l='a'),
 'se': dict(a=[(11, 8), (14, 11)], f=1, hand=(8, 6), a2=[(4, 8), (6, 8), (8, 6)], f2=1, rel=[(4, 8), (2, 7), (2, 6)], low=([(12, 8), (13, 10)], 27), down=[(4, 8), (3, 10)], l='a'),
 's': dict(a=[(11, 8), (8, 12)], f=1, hand=(7, 7), a2=[(3, 8), (5, 8), (7, 7)], f2=1, rel=[(3, 8), (2, 7), (2, 6)], low=([(11, 8), (12, 11)], 63), down=[(3, 8), (2, 10)], l='a'),
 'sw': dict(a=[(9, 8), (1, 11)], f=1, hand=(6, 6), a2=[(11, 8), (9, 8), (6, 6)], f2=1, rel=[(11, 8), (12, 7), (12, 6)], low=([(11, 8), (11, 10)], 180), down=[(3, 8), (2, 10)], l='b'),
 'w': dict(a=[(6, 8), (0, 8)], f=1, hand=(6, 7), a2=[(6, 7)], f2=1, rel=[(10, 8), (12, 7)], low=([(7, 8), (1, 9)], 153), down=[(10, 8), (11, 10)], l='a'),
 'nw': dict(a=[(3, 8), (0, 4)], f=0, hand=(5, 8), a2=[(11, 8), (13, 8), (12, 7)], f2=0, rel=[(11, 8), (13, 7), (13, 6)], low=([(3, 8), (1, 9)], 207), down=[(11, 8), (12, 10)], l='a'),
 'n': dict(a=[(2, 7), (2, 4), (7, -1)], f=0, hand=(7, 6), a2=[(11, 8), (13, 8), (12, 7)], f2=0, rel=[(11, 8), (13, 7), (13, 6)], low=([(3, 8), (1, 9)], 207), down=[(11, 8), (12, 10)], l='a'),
 'ne': dict(a=[(9, 8), (14, 3)], f=0, hand=(9, 7), a2=[(11, 8), (13, 9), (11, 10)], f2=1, rel=[(11, 8), (14, 10)], low=([(3, 8), (2, 9)], 333), down=[(11, 8), (12, 10)], l='b')}
ROCK = {  # bare hands: over the right shoulder, thrown, follow-through (fist points)
 'e': [[(6, 8), (3, 5)], [(7, 8), (13, 6)], [(8, 8), (12, 11)]], 'se': [[(4, 8), (2, 4)], [(5, 8), (15, 11)], [(5, 8), (10, 13)]],
 's': [[(4, 8), (2, 4)], [(4, 8), (5, 14)], [(4, 8), (7, 12)]], 'sw': [[(4, 8), (2, 6), (2, 4)], [(4, 8), (-1, 10)], [(4, 8), (2, 13)]],
 'w': [[(10, 8), (12, 5), (12, 2)], [(4, 8), (-1, 7)], [(4, 8), (0, 11)]], 'nw': [[(10, 8), (13, 5)], [(10, 8), (3, 5), (0, 2)], [(5, 8), (0, 6)]],
 'n': [[(11, 8), (13, 9), (14, 8)], [(11, 8), (12, 4), (10, -1)], [(11, 8), (13, 5)]], 'ne': [[(11, 8), (13, 7), (13, 5)], [(11, 8), (15, 3)], [(11, 8), (15, 8)]]}


def path(pts):
    o = [pts[0]]
    for a, b in zip(pts, pts[1:]): o += line(a, b)[1:]
    return [list(p) for p in o]


def shots():
    V = {}
    for v in ORDER:
        S = SHOT[v]; top = HEAD[v] + NONE[v]; deg = DEG[v]; fist = S['a'][-1]; solid = None
        head = {(x, y) for y, r in enumerate(HEAD[v][:6]) for x, c in enumerate(r) if c != '.'}
        if not S['f']: solid = {(x, y) for y, r in enumerate(top) for x, c in enumerate(r) if c != '.'}
        g = {'a': path(S['a']), 'd': deg, 'f': S['f'], 's': [0, 0], 'l': 'sab'.index(S['l'])}
        if not S['f'] or v in ('w',): g['h'] = 1 - S['f']
        b0 = dict(g, ns=1, a2=path(S['a2']), f2=S['f2'], x=drawn(fist, deg, S['hand'], AIM[v], head, solid))
        b1 = dict(g, a2=path(S['rel']), f2=0)
        lo, ld = S['low']; b2 = dict(g, a=path(lo), d=ld, a2=path(S['down']), f2=1, l=0)
        for b in (b0, b1, b2):
            if not b['f2']: b['h2'] = 1
        V[v] = {'top': top, 'top2': top, 'b': [b0, b1, b2]}
    return {'T': [0.13, 0.09, 0.07], 'arm': 'H', 'v': V}


def throws():
    V = {}
    for v in ORDER:
        bs = []
        for i, p in enumerate(ROCK[v]):
            away = v in ('n', 'ne', 'nw'); b = {'a': path(p), 'f': 0 if away or (v == 'w' and i == 0) else 1, 's': [0, 0], 'l': [0, 1, 1][i]}
            if not b['f'] or v == 'w': b['h'] = 1; b['f'] = 0
            bs.append(b)
        V[v] = {'top': HEAD[v] + half(v, True), 'b': bs}
    return {'T': [0.07, 0.08, 0.08], 'arm': 'H', 'v': V}


# ---------- the quiver ----------
# F feather, G the bright feather of the better ones, T leather, B its trim. H = the spot it hangs from.
BACK = ["....G.G", "....FGF", "...BTT.", "...TTT.", "..THT..", "..TTT..", ".BTT..."]     # worn across his back, feathers over the viewer's right
THIN = [".....F.", "....F.F", "....TT.", "...TT..", "...HT..", "..TT...", "..TT..."]     # the plain one
SIDE = ["GFG.", "FGT.", "BTT.", "TTT.", ".HTT", ".TTT", "..TB"]                           # facing east: down his back
SIDE0 = ["F...", ".F..", "TT..", "TT..", ".HT.", ".TT.", "..T."]


def quiver(looks):
    sh = {'back': [], 'backL': [], 'side': [], 'sideW': [], 'peek': [], 'peekR': []}; fl = lambda g: [r[::-1] for r in g]
    for i, L in enumerate(looks):
        c = lambda t: [''.join({'F': 'f', 'G': 'g' if 'g' in L['p'] else 'f', 'T': 't', 'B': 'b' if 'b' in L['p'] else 't'}.get(q, q) for q in r) for r in t]
        b, s = c(BACK if i else THIN), c(SIDE if i else SIDE0)
        sh['back'].append(b); sh['backL'].append(fl(b)); sh['side'].append(s); sh['sideW'].append(fl(s)); sh['peek'].append(L['g']); sh['peekR'].append(fl(L['g']))
    return sh


OFF = {'s': ['peek', 4, 6, 0, 0], 'se': ['peek', 4, 6, 0, 0], 'sw': ['peek', 4, 6, 0, 0], 'e': ['side', 3, 8, 0, 0], 'w': ['sideW', 11, 8, 0, 0],
       'n': ['back', 8, 8, 1, 0], 'ne': ['back', 9, 9, 1, 0], 'nw': ['back', 8, 8, 1, 0]}
OFF_L = {'s': ['peekR', 10, 6, 0, 0], 'se': ['peekR', 11, 6, 0, 0], 'sw': ['peekR', 10, 6, 0, 0], 'e': OFF['e'], 'w': OFF['w'],
         'n': ['backL', 6, 8, 1, 0], 'ne': ['backL', 5, 9, 1, 0], 'nw': ['backL', 6, 8, 1, 0]}
# the bow at rest: [x, y, in front, angle]
CARRY = {'s': [12, 10, 1, 27], 'se': [13, 10, 1, 27], 'e': [13, 10, 1, 27], 'sw': [11, 10, 1, 207], 'w': [2, 10, 1, 153],
         'n': [2, 10, 0, 207], 'ne': [2, 10, 0, 333], 'nw': [2, 10, 0, 207]}


def build(D, O):
    E = dict(views(BODY, D['warrior']), arm={'V': views(ARMED, D['warrior']), 'w': CARRY, 'o': OFF if QUIVER == 'right' else OFF_L, 'sh': quiver(O['ranger']['looks']),
                               'sw': shots(), 'mv': {'main': throws()}})
    for V in (E, E['arm']['V']):
        for v in ORDER:
            for f in 'sab':
                g = V[v][f]; assert len(g) == 18 and all(len(r) == 15 for r in g), (v, f, [(i, len(r)) for i, r in enumerate(g) if len(r) != 15])
    for m in (E['arm']['sw'], E['arm']['mv']['main']):
        for v in ORDER: assert len(m['v'][v]['top']) == 13 and all(len(r) == 15 for r in m['v'][v]['top']), v
    return E


def main(out):
    s = open(SRC).read(); head, body = s.split('const PLAYER_DIRS=', 1); D = json.loads(body.rstrip().rstrip(';'))
    O = json.loads(subprocess.check_output(['node', '-e', "const s=require('fs').readFileSync(process.argv[1],'utf8').replace(/^const /gm,'global.');(0,eval)(s);"
                                            "process.stdout.write(JSON.stringify(OFFHAND_LOOKS))", os.path.join(ROOT, 'js/data/offhands.js')]))
    D['ranger'] = build(D, O)
    open(out, 'w').write(head + 'const PLAYER_DIRS=' + json.dumps(D, separators=(',', ':')) + ';\n'); print('wrote', out)


if __name__ == '__main__':
    if len(sys.argv) < 2: sys.exit('give an output path')
    main(sys.argv[1])
