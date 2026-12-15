"""Card P8, the Monk (Art 1, Dec 14 late): standing, walking and his three bare-hand punches in 8 directions.

Drawn from his approved picture (PLAYER15.monk.s): shaved head, small topknot, dark headband that stands out a pixel each
side, sleeveless wrap, thick bare arms, dark sash with a tail, wrapped hands. The approved body is an even number of
pixels wide; one column is added to head and body so both centre on column 7 like every other class.
Model sheet: head cols 3-11 (headband 2-12), rows 0-7; shoulders row 8; sash row 11; feet row 16; arms 2 px thick.
Same side of his BODY as he turns: the sash tail hangs on his left hip (viewer's right from the front, viewer's left from
behind, over the near hip facing west, hidden behind him facing east and north-east); the headband's knot and two short
ends are at the back of his head.
Drawn here: s, se, n, ne, e. sw, nw, w are those mirrored, then re-lit (light top-left), with the tail put on afterwards.
Punches (js/anim.js punchPose): p1 right straight, p2 right body shot (low, he crouches into it), p3 left cross. Each beat
is a whole drawn upper body (tp) with the bare arms in it; the game's arm layer is only the wrapped fist (W.arm = W.fist =
'W'), so a fist is 2x2 (3x2 coming at us) and stays visible over an enemy standing in front of him. Facing west his right
arm is the far one, so a west p1 is the east LEFT straight mirrored, and so on: four punches per drawn view (R/L, S/B =
straight/body) give all 8 directions. No trail, no glow.
Run: python3 tools/player_dirs_monk.py <out.js>; check with tools/showcase/dirs_sheet.py and dirs_game.py."""
import json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); SRC = os.path.join(ROOT, 'js', 'data', 'player_dirs.js')
ORDER = ['n', 'ne', 'e', 'se', 's', 'sw', 'w', 'nw']
BASE = {'sw': 'se', 'nw': 'ne', 'w': 'e'}


def flip(rows): return [r[::-1] for r in rows]


def relit(rows): return [''.join({'H': 'N', 'N': 'H', 'S': 's'}.get(c, c) for c in r[::-1]) for r in rows]


# ---------- heads, rows 0-7 (his skin is the head's colour, so the headband and the topknot carry the turn) ----------
HEAD = {
 's': ["......kkk......", "....kkhhhkk....", "...ksSsssssk...", "..kTTTTTTTTTk..", "...ksssssssk...", "...kssesessk...", "...ksssssssk...", "...kkssssskk..."],
 'se': ["......kkk......", "....kkhhhkk....", "...ksSsssssk...", "..kTTTTTTTTTk..", "...ksssssssk...", "...kssessesk...", "...ksssssssk...", "...kkssssskk..."],
 'n': ["......kkk......", "....kkhhhkk....", "...ksSsssssk...", "..kTTTTTTTTTk..", "...kssTTTssk...", "...ksssTsssk...", "...ksssTssxk...", "...kkssTsxkk..."],
 'ne': ["......kkk......", "....kkhhhkk....", "...ksSsssssk...", "..kTTTTTTTTTk..", "...kTTTssssk...", "...ksTsssssk...", "...ksTssssxk...", "...kkTsssxkk..."],
 'e': [".....kkk.......", "....khhhkkk....", "....kSsssssk...", "..kTTTTTTTTTk..", "..kTkssssssk...", "...kksxssesk...", "....kssssssk...", "....kkksssk...."]}
HEAD['sw'] = flip(HEAD['se']); HEAD['sw'][2] = HEAD['s'][2]
HEAD['nw'] = flip(HEAD['ne']); HEAD['nw'][2] = HEAD['s'][2]; HEAD['nw'][6] = '...kssssxTsk...'; HEAD['nw'][7] = '...kksssxTkk...'   # a long cloth end hangs from the knot to his shoulders: a lone knot read as an eye on a bare head
HEAD['w'] = flip(HEAD['e']); HEAD['w'][2] = "...ksSssssk...."

# ---------- bodies, rows 8-12: both arms hanging, and no arms at all ----------
BARE = {
 's': ["..ksHnnnnnNsk..", ".kssHnnnnnNssk.", ".kskHnnnnnNksk.", ".kWTTTTTTTTTWk.", "..kkHnnnnnNkk.."],
 'e': ["....kHssnNk....", "....kHssdNk....", "....kHxsdNk....", "....kTWWTTk....", "....kHnnnNk...."]}
NONE = {
 's': ["...kHnnnnnNk...", "...kHnnnnnNk...", "...kHnnnnnNk...", "...kTTTTTTTk...", "...kHnnnnnNk..."],
 'e': ["....kHnnnNk....", "....kHnnnNk....", "....kHnnnNk....", "....kTTTTTk....", "....kHnnnNk...."]}
for V in (BARE, NONE):
    V['n'] = V['s']; V['se'] = [r.replace('nnN', 'nNN') for r in V['s']]; V['ne'] = [r.replace('Hnn', 'HHn') for r in V['s']]
    V['sw'] = relit(V['se']); V['nw'] = relit(V['ne']); V['w'] = relit(V['e'])
    V['sw'] = [r.replace('HHnnnnN', 'HnnnnnN') for r in V['sw']]
# the sash tail on his left hip: pixels on rows 12-14, per frame (it swings a pixel as he walks)
TAIL = {'s': [(11, 12), (11, 13)], 'se': [(11, 12), (11, 13)], 'sw': [(10, 12), (10, 13), (10, 14)], 'w': [(7, 12), (7, 13), (7, 14)],
        'n': [(3, 12), (3, 13)], 'nw': [(3, 12), (3, 13)], 'ne': [(3, 12)], 'e': []}
SWING = {'w': {'a': [(7, 12), (7, 13), (8, 14)], 'b': [(7, 12), (7, 13), (6, 14)]},
         'sw': {'b': [(10, 12), (10, 13), (9, 14)]}}


def paint(rows, pts, ch, behind=False, keep=()):
    """Pixels onto the picture like the game does it: the dark outline only where it's empty."""
    g = [list(r) for r in rows]; P = {p for p in pts if 0 <= p[0] < 15 and 0 <= p[1] < len(g)}; had = {(x, y) for y, r in enumerate(g) for x, c in enumerate(r) if c != '.'}
    for x, y in P:
        for u, v in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if 0 <= u < 15 and 0 <= v < len(g) and g[v][u] == '.' and (u, v) not in P and (u, v) not in keep: g[v][u] = 'k'
    for x, y in P:
        if not behind or (x, y) not in had: g[y][x] = ch
    return [''.join(r) for r in g]


def view(v, legs, f):
    return paint(HEAD[v] + BARE[v] + legs[v][f][13:], SWING.get(v, {}).get(f, TAIL[v]), 'T')


# ---------- punches ----------
def box(x, y, w=2, h=2): return [(x + i, y + j) for j in range(h) for i in range(w)]


def P(*xy): return list(zip(xy[::2], xy[1::2]))


# A beat in a drawn view: r / l = his right / left arm: (skin pixels, fist pixels, behind him?) or 'rest' (hanging) or None
# (out of sight); s = lean, g = legs, ring = the fist gets its own dark edge over his body (a punch coming at us).
CH_S = (P(3, 8, 2, 9, 3, 9, 1, 10, 2, 10), box(3, 10), 0)                        # right fist back at his hip, elbow out
GU_S = (P(11, 8, 11, 9, 12, 9, 11, 10), box(9, 9), 0)                              # left fist guards his chest
CH_E = (P(7, 8, 6, 8, 6, 9, 5, 9, 4, 10), box(5, 10), 0)
CH_N = (P(11, 8, 11, 9, 12, 9, 12, 10, 13, 10), box(11, 11), 0)
GU_N = (P(3, 8, 2, 8, 2, 9), [], 0)                                                # from behind: the elbow, his fist is in front of him


def mir(a): return a if a in ('rest', None) else tuple([(14 - x, y) for x, y in q] for q in a[:2]) + (a[2],)


MOVES = {
 's': {'RS': [dict(r=CH_S, l=GU_S, s=(0, -1), g=0),
              dict(r=(P(3, 8, 3, 9, 4, 9, 4, 10, 5, 10, 5, 11, 6, 11, 5, 12, 6, 12), box(5, 13, 3, 2), 0), l='rest', s=(0, 1), g=1, ring=1),
              dict(r=(P(3, 8, 2, 9, 3, 9, 3, 10), box(4, 10), 0), l='rest', s=(0, 0), g=1)],
       'RB': [dict(r=CH_S, l=GU_S, s=(0, 0), g=0),
              dict(r=(P(3, 8, 2, 9, 3, 9, 2, 10, 3, 10, 2, 11, 3, 11, 3, 12, 4, 12), box(3, 13, 3, 2), 0), l=GU_S, s=(0, 1), g=1, ring=1),
              dict(r=(P(3, 8, 2, 9, 3, 9, 2, 10), box(3, 11), 0), l=GU_S, s=(0, 1), g=1)]},
 'se': {'RS': [dict(r=CH_S, l=GU_S, s=(-1, 0), g=0),
               dict(r=(P(3, 8, 4, 8, 4, 9, 5, 9, 6, 9, 7, 10, 8, 10, 9, 10, 10, 11, 11, 11, 12, 11, 13, 11), box(14, 11), 0), l=(P(11, 8, 12, 8), [], 1), s=(1, 0), g=1, ring=1),
               dict(r=(P(3, 8, 3, 9, 4, 9, 5, 10, 6, 10), box(7, 10), 0), l='rest', s=(1, 0), g=1)],
        'RB': [dict(r=CH_S, l=GU_S, s=(-1, 1), g=0),
               dict(r=(P(3, 8, 3, 9, 4, 9, 4, 10, 5, 10, 6, 10, 7, 11, 8, 11, 9, 12, 10, 12, 11, 12), box(12, 12), 0), l=(P(11, 8, 12, 8, 12, 9), [], 1), s=(1, 1), g=1, ring=1),
               dict(r=(P(3, 8, 3, 9, 4, 10, 3, 10), box(5, 11), 0), l=GU_S, s=(0, 1), g=1)],
        'LS': [dict(r=(P(3, 8, 2, 8, 2, 9, 3, 10), box(5, 9), 0), l=(P(11, 8, 12, 8, 12, 9, 13, 10), box(11, 10), 0), s=(-1, 0), g=0),
               dict(r=CH_S, l=(P(11, 8, 11, 9, 12, 9, 13, 9, 13, 10, 14, 10), box(15, 10), 0), s=(1, 0), g=2),
               dict(r=CH_S, l=(P(11, 8, 11, 9, 12, 9), box(12, 10), 0), s=(1, 0), g=2)],
        'LB': [dict(r=(P(3, 8, 2, 8, 2, 9, 3, 10), box(5, 9), 0), l=(P(11, 8, 12, 8, 12, 9, 13, 10), box(11, 10), 0), s=(-1, 1), g=0),
               dict(r=(P(3, 8, 2, 8, 2, 9, 3, 10), box(5, 9), 0), l=(P(11, 8, 11, 9, 12, 9, 12, 10, 12, 11), box(13, 12), 0), s=(1, 1), g=2),
               dict(r=(P(3, 8, 2, 8, 2, 9, 3, 10), box(5, 9), 0), l=(P(11, 8, 11, 9, 12, 9, 12, 10), box(11, 11), 0), s=(0, 1), g=2)]},
 'e': {'RS': [dict(r=CH_E, l=(P(9, 9, 10, 9), box(11, 8), 0), s=(-1, 0), g=0),
              dict(r=(P(6, 8, 7, 8, 8, 8, 9, 8, 10, 8, 11, 8, 12, 8, 6, 9, 7, 9, 8, 9), box(13, 8), 0), l=None, s=(1, 0), g=1),
              dict(r=(P(6, 8, 7, 8, 6, 9, 7, 9, 8, 9, 9, 9), box(10, 8), 0), l=None, s=(1, 0), g=1)],
       'RB': [dict(r=CH_E, l=(P(9, 9, 10, 9), box(11, 8), 0), s=(-1, 1), g=0),
              dict(r=(P(6, 8, 7, 8, 6, 9, 7, 9, 8, 10, 9, 10, 10, 11), box(11, 11), 0), l=None, s=(1, 1), g=1),
              dict(r=(P(6, 8, 7, 8, 6, 9, 7, 9, 7, 10), box(8, 10), 0), l=None, s=(0, 1), g=1)],
       'LS': [dict(r=(P(6, 8, 7, 8, 6, 9, 7, 9, 8, 9), box(9, 8), 0), l=(P(3, 9, 3, 10), box(2, 10), 1), s=(-1, 0), g=0),
              dict(r=CH_E, l=(P(10, 8, 11, 8, 12, 8), box(13, 8), 1), s=(1, 0), g=2),
              dict(r=CH_E, l=(P(10, 8), box(11, 8), 1), s=(1, 0), g=2)],
       'LB': [dict(r=(P(6, 8, 7, 8, 6, 9, 7, 9, 8, 9), box(9, 8), 0), l=(P(3, 9, 3, 10), box(2, 10), 1), s=(-1, 1), g=0),
              dict(r=(P(6, 8, 7, 8, 6, 9, 7, 9, 8, 9), box(9, 8), 0), l=(P(10, 10, 11, 10), box(12, 11), 1), s=(1, 1), g=2),
              dict(r=(P(6, 8, 7, 8, 6, 9, 7, 9, 8, 9), box(9, 8), 0), l=(P(10, 10), box(11, 10), 1), s=(0, 1), g=2)]},
 'n': {'RS': [dict(r=CH_N, l=GU_N, s=(0, 1), g=0),
              dict(r=(P(11, 8, 12, 8, 12, 7, 12, 6, 13, 6, 13, 5), box(12, 2), 1), l='rest', s=(0, -1), g=1),
              dict(r=(P(11, 8, 12, 8, 12, 9, 13, 8, 13, 7), box(12, 5), 1), l='rest', s=(0, 0), g=1)],
       'RB': [dict(r=CH_N, l=GU_N, s=(0, 1), g=0),
              dict(r=(P(11, 8, 11, 9, 12, 9, 13, 8), box(13, 6), 0), l=GU_N, s=(0, 0), g=1),
              dict(r=(P(11, 8, 11, 9, 12, 9, 12, 10), box(12, 8), 0), l=GU_N, s=(0, 1), g=1)]},
 'ne': {'RS': [dict(r=CH_N, l=GU_N, s=(-1, 0), g=0),
               dict(r=(P(10, 8, 11, 8, 11, 9, 12, 8, 12, 7, 13, 7), box(14, 5), 0), l='rest', s=(1, 0), g=2),
               dict(r=(P(10, 8, 11, 8, 11, 9, 12, 9, 12, 8), box(12, 6), 0), l='rest', s=(1, 0), g=2)],
        'RB': [dict(r=CH_N, l=GU_N, s=(-1, 1), g=0),
               dict(r=(P(10, 8, 11, 8, 11, 9, 12, 9, 13, 9), box(14, 8), 0), l=GU_N, s=(1, 1), g=2),
               dict(r=(P(10, 8, 11, 8, 11, 9, 12, 10), box(12, 8), 0), l=GU_N, s=(0, 1), g=2)],
        'LS': [dict(r=(P(11, 8, 12, 8, 12, 9), box(12, 6), 1), l=(P(3, 8, 2, 9, 3, 9, 1, 10, 2, 10), box(2, 11), 0), s=(-1, 0), g=0),
               dict(r=CH_N, l=(P(12, 6, 12, 5), box(13, 3), 1), s=(1, 0), g=1),
               dict(r=CH_N, l=(P(12, 6), box(12, 5), 1), s=(1, 0), g=1)],
        'LB': [dict(r=(P(11, 8, 12, 8, 12, 9), box(12, 6), 1), l=(P(3, 8, 2, 9, 3, 9, 1, 10, 2, 10), box(2, 11), 0), s=(-1, 1), g=0),
               dict(r=(P(11, 8, 12, 8, 12, 9), [], 0), l=(P(12, 8, 13, 8), box(14, 7), 1), s=(1, 1), g=1),
               dict(r=(P(11, 8, 12, 8, 12, 9), [], 0), l=(P(12, 8), box(12, 7), 1), s=(0, 1), g=1)]}}
for v in ('s', 'n'):
    for k in 'SB': MOVES[v]['L' + k] = [dict(b, r=mir(b['l']), l=mir(b['r']), s=(-b['s'][0], b['s'][1]), g=(0, 2, 1)[b['g']]) for b in MOVES[v]['R' + k]]
PUNCH = {'p1': 'RS', 'p2': 'RB', 'p3': 'LS'}


def beat(v, b):
    """One beat as the game wants it: the drawn upper body (tp) and the two fists."""
    none = HEAD[v] + NONE[v]; bare = HEAD[v] + BARE[v]; side = v in 'ew'; rx = v in ('n', 'ne', 'nw')   # rx: his right is on the viewer's right
    g = none
    for arm, right in ((b['r'], rx), (b['l'], not rx)):                                                 # hanging arms, copied from the standing view
        if arm == 'rest' and not side:
            g = [(q[:11] + c[11:] if right else c[:4] + q[4:]) if y > 7 else q for y, (q, c) in enumerate(zip(g, bare))]
    g = paint(g, [t for t in TAIL[v] if t[1] < 13], 'T')
    arms = sorted([a for a in (b['r'], b['l']) if a not in ('rest', None)], key=lambda a: -a[2])
    fists = {q for a in arms for q in a[1]}                                                            # left clear: the fist layer brings its own outline
    for skin, fist, behind in arms: g = paint(g, skin, 's', behind, fists)
    sx, sy = b['s']; o = {'tp': g, 's': [sx, sy], 'l': b['g']}
    mv = lambda q: [[x + sx, y + sy] for x, y in q]
    if b['r'] not in ('rest', None) and b['r'][1]: o['a'] = mv(b['r'][1]); o['f'] = 0 if b['r'][2] else 1; o['h'] = b['r'][2]
    if b['l'] not in ('rest', None) and b['l'][1]: o['a2'] = mv(b['l'][1]); o['f2'] = 0 if b['l'][2] else 1; o['h2'] = b['l'][2]
    if 'a' in o and 'a2' not in o: o['f'] = o['f'] and 2                                                 # his punch passes in front of the scroll at his hip
    if b.get('ring'):                                                                                  # a dark edge round the fist where it crosses his own body
        lead = max((q for q in (b['r'], b['l']) if q not in ('rest', None)), key=lambda q: max([y for _, y in q[1]] or [0])); taken = set(lead[0]) | set(lead[1])
        o['x'] = [[x + sx, y + sy, '#0b0a0f'] for x, y in sorted({(x + i, y + j) for x, y in lead[1] for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1))} - taken)]
    return o


def moves():
    mv = {}
    for k, m in PUNCH.items():
        vs = {}
        for v in ORDER:
            B = MOVES[v][m] if v in MOVES else [dict(b, r=mir(b['l']), l=mir(b['r']), s=(-b['s'][0], b['s'][1]), g=(0, 2, 1)[b['g']])
                                                for b in MOVES[BASE[v]][{'R': 'L', 'L': 'R'}[m[0]] + m[1]]]
            vs[v] = {'top': HEAD[v] + NONE[v], 'b': [beat(v, b) for b in B]}
        mv[k] = {'T': [0.16, 0.08, 0.1], 'arm': 'W', 'fist': 'W', 'v': vs}
    mv['main'] = mv['p1']
    return mv


# the scroll: [x, y, in front, drop, angle]: in his left hand, the far one facing east, the near one facing west
SCROLL = {'s': ['held', 12, 11, 1, 0, 0], 'se': ['held', 12, 11, 1, 0, 0], 'sw': ['held', 12, 11, 1, 0, 0], 'e': ['held', 10, 11, 0, 0, 0],
          'w': ['held', 7, 11, 1, 0, 0], 'n': ['held', 2, 11, 0, 0, 0], 'ne': ['held', 2, 11, 0, 0, 0], 'nw': ['held', 2, 11, 1, 0, 0]}


def build(D, O):
    legs = {v: D['warrior'][v] for v in ORDER}                       # the same plain trousers and boots, same letters
    V = {v: {f: view(v, legs, f) for f in 'sab'} for v in ORDER}
    for v in ORDER:
        for f in 'sab': assert len(V[v][f]) == 18 and all(len(r) == 15 for r in V[v][f]), (v, f, [len(r) for r in V[v][f]])
    return dict(V, arm={'V': V, 'o': SCROLL, 'sh': {}, 'mv': moves()})


def main(out):
    head, body = open(SRC).read().split('const PLAYER_DIRS=', 1); D = json.loads(body.rstrip().rstrip(';'))
    O = json.loads(subprocess.check_output(['node', '-e', "const s=require('fs').readFileSync(process.argv[1],'utf8').replace(/^const /gm,'global.');(0,eval)(s);"
                                            "process.stdout.write(JSON.stringify(OFFHAND_LOOKS))", os.path.join(ROOT, 'js/data/offhands.js')]))
    D['monk'] = build(D, O)
    if 'player_dirs_monk' not in head: head = head.rstrip() + '\n// monk: tools/player_dirs_monk.py (run it after the Warrior\'s tools).\n'
    open(out, 'w').write(head + 'const PLAYER_DIRS=' + json.dumps(D, separators=(',', ':')) + ';\n'); print('wrote', out, os.path.getsize(out) // 1024, 'KB')


if __name__ == '__main__':
    if len(sys.argv) < 2: sys.exit('give the file to write, e.g. /tmp/monk_dirs.js')
    main(sys.argv[1])
