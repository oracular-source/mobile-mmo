"""Card P8, the light fighters (Art 1, Dec 14 late): the Bard in 8 directions, right-handed: standing, walking, the rapier
thrust, bare punches, the lute on his back while he fights, and a second whole set with the lute in his hands while calm.

Model sheet, off the approved south-east look (PLAYER15.bard.e.s, moved one column right so his legs stand on cols 4-10 like
every other class): cap 9 wide on row 3, gold row 4, face rows 5-6, chin row 7; shoulders row 8, belt and hands row 11,
tunic hem row 13, legs rows 14-15, feet row 16. Arms in puffed sleeves: 12 wide turned, 13 wide square on.
Asymmetric things stay on his side: the feather and the gold pin are on his LEFT (viewer's right from the front, left from
behind; facing west the feather is on the near side of the cap, facing east only its top shows over it).
Rapier: worn as today, low in his right hand at the hip, point down and back (27 degrees under level).
Attack: today's is a level lunge, so it's a lunge here: hand drawn back with the point already on the enemy, a long thrust
with a lean and a stride, then a small flick outward (the only beat with the steel trail; a stab has none).
Lute: calm = in both hands, neck toward his LEFT hand (right-handed player; today's picture has it the other way round).
Fighting = slung across his back, neck over his left shoulder, body at his right hip, like today's .B.s.
Run: python3 tools/player_dirs_bard.py <out.js>   writes a copy of player_dirs.js with the Bard added."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
SRC = os.path.join(ROOT, 'js', 'data', 'player_dirs.js')
ORDER = ['n', 'ne', 'e', 'se', 's', 'sw', 'w', 'nw']

HEAD = {
 'se': ["..........kk...", "......kkkkYYk..", ".....kAAAAYk...", "....kAAaaaAAk..", "....khhhhhhk...", "....ksessesk...", "....kssssssk...", "....kksssskk..."],
 's':  ["..........kk...", ".....kkkkkYYk..", "....kAAAAAYk...", "...kAAaaaAAk...", "...khhhhhhhk...", "...kssesessk...", "...ksssssssk...", "...kkssssskk..."],
 'sw': ["........kk.....", "....kkkkYYk....", "...kAAAAYk.....", "..kAAaaaAAk....", "...khhhhhhk....", "...ksessesk....", "...kssssssk....", "...kksssskk...."],
 'e':  [".......kk......", ".....kkYYkk....", "....kAAAAAAk...", "....kAaaaAAAk..", "....kaahhhhk...", "....khhssesk...", "....kyysssssk..", "....kkyssskk..."],
 'w':  [".........kk....", "....kkkkYYk....", "...kAAAAYAk....", "..kAAAaYaAk....", "...khhhhaak....", "...ksesshhk....", "..ksssssyyk....", "...kksssykk...."],
 'n':  ["...kk..........", "..kYYkkkkk.....", "...kYAAAAAk....", "...kAAAAAAAk...", "...kAAaaaaak...", "...khhhhhhhk...", "...kyyyyyyyk...", "...kkysssykk..."],
 'ne': ["....kk.........", "...kYYkkkk.....", "....kYAAAAk....", "...kAAAAAAAk...", "...kAAaaaahk...", "...khhhhhhsk...", "...kyyyyyssk...", "...kkyyssskk..."],
 'nw': ["...kk..........", "..kYYkkkk......", "...kYAAAAk.....", "..kAYAAAAAk....", "...khaaaaaak...", "...kshhhhhhk...", "...kssyyyyyk...", "...kksssyykk..."]}

# rows 8-13. bare = both arms; top = without his right arm (the moves draw it); top2 = without either arm
TORSO = {
 'se': {'bare': ["...kHHnnnnNNk..", "..kHHnnnnnRNNk.", "..kHnnnnnnnNNk.", "..ksyyyyyyyNSk.", "...kkHnnnnnNk..", "....kHnnnnNNk.."],
        'top':  ["....kHnnnnNNk..", "....kHnnnnRNNk.", "....kHnnnnnNNk.", "....kyyyyyyNSk.", "....kHnnnnnNk..", "....kHnnnnNNk.."],
        'top2': ["....kHnnnnNk...", "....kHnnnnRNk..", "....kHnnnnnNk..", "....kyyyyyyyk..", "....kHnnnnnNk..", "....kHnnnnNNk.."]},
 's':  {'bare': ["..kHHnnnnnNNk..", ".kHHnnnnnnRNNk.", ".kHnnnnnnnnNNk.", ".ksyyyyyyyyNSk.", "..kkHnnnnnNkk..", "...kHnnnnnNk..."],
        'top':  ["...kHnnnnnNNk..", "...kHnnnnnRNNk.", "...kHnnnnnnNNk.", "...kyyyyyyyNSk.", "...kHnnnnnNkk..", "...kHnnnnnNk..."],
        'top2': ["...kHnnnnnNk...", "...kHnnnnnRk...", "...kHnnnnnNk...", "...kyyyyyyyk...", "...kHnnnnnNk...", "...kHnnnnnNk..."]},
 'sw': {'bare': ["..kHHnnnnNNk...", ".kHHnnnnnRNNk..", ".kHnnnnnnnNNk..", ".ksyyyyyyyNSk..", "..kHnnnnnNkk...", "..kHHnnnnNk...."],
        'top':  ["...kHnnnnNNk...", "..kHnnnnnRNNk..", "..kHnnnnnnNNk..", "..kyyyyyyyNSk..", "..kHnnnnnNkk...", "..kHHnnnnNk...."],
        'top2': ["...kHnnnnNk....", "..kHnnnnnRk....", "..kHnnnnnNk....", "..kyyyyyyyk....", "..kHnnnnnNk....", "..kHHnnnnNk...."]},
 'n':  {'bare': ["..kHHnnnnnNNk..", ".kHHnnnnnnnNNk.", ".kHnnnnnnnnNNk.", ".kSHyyyyyyyysk.", "..kkHnnnnnNkk..", "...kHnnnnnNk..."],
        'top':  ["..kHHnnnnnNk...", ".kHHnnnnnnNk...", ".kHnnnnnnnNk...", ".kSHyyyyyyyk...", "..kkHnnnnnNk...", "...kHnnnnnNk..."],
        'top2': ["...kHnnnnnNk...", "...kHnnnnnNk...", "...kHnnnnnNk...", "...kyyyyyyyk...", "...kHnnnnnNk...", "...kHnnnnnNk..."]},
 'ne': {'bare': ["...kHHnnnnNNk..", "..kHHnnnnnnNNk.", "..kHnnnnnnnNNk.", "..kSHyyyyyyysk.", "...kkHnnnnnNk..", "....kHnnnnNNk.."],
        'top':  ["...kHHnnnnNk...", "..kHHnnnnnnNk..", "..kHnnnnnnnNk..", "..kSHyyyyyyyk..", "...kkHnnnnnNk..", "....kHnnnnNNk.."],
        'top2': ["....kHnnnnNk...", "....kHnnnnnNk..", "....kHnnnnnNk..", "....kyyyyyyyk..", "....kHnnnnnNk..", "....kHnnnnNNk.."]},
 'nw': {'bare': ["..kHHnnnnNNk...", ".kHHnnnnnnNNk..", ".kHnnnnnnnNNk..", ".kSHyyyyyyysk..", "..kHnnnnnNkk...", "..kHHnnnnNk...."],
        'top':  ["..kHHnnnnNk....", ".kHHnnnnnNk....", ".kHnnnnnnNk....", ".kSHyyyyyyk....", "..kHnnnnnNk....", "..kHHnnnnNk...."],
        'top2': ["...kHnnnnNk....", "..kHnnnnnNk....", "..kHnnnnnNk....", "..kyyyyyyyk....", "..kHnnnnnNk....", "..kHHnnnnNk...."]},
 'e':  {'bare': ["....kHHHnNk....", "...kHHHHNnNk...", "...kHHnnNnNk...", "...kyySSNyyk...", "...kHnnnnnNk...", "...kHnnnnNNk..."],
        'top':  ["....kHnnnNk....", "...kHnnnnnNk...", "...kHnnnnnNk...", "...kyyyyyyyk...", "...kHnnnnnNk...", "...kHnnnnNNk..."]},
 'w':  {'bare': ["....kHHHnNk....", "...kHHHHnNNk...", "...kHHnnnNNk...", "...kyyNSSyyk...", "...kHnnnnnNk...", "...kHHnnnnNk..."],
        'top2': ["....kHnnnNk....", "...kHnnnnnNk...", "...kHnnnnnNk...", "...kyyyyyyyk...", "...kHnnnnnNk...", "...kHHnnnnNk..."]}}
TORSO['e']['top2'] = TORSO['e']['top']; TORSO['w']['top'] = TORSO['w']['bare']   # the far arm never shows on the standing body

# the calm set: the lute across his body
LUTE_HEAD = {   # rows 5-7 where the lute's neck passes his head
 'se': ["....ksessesk.k.", "....ksssssskkQk", "....kksssskkok."], 's': ["...kssesessk.k.", "...ksssssssckQk".replace('c', 'k'), "...kkssssskkok."],
 'sw': ["...ksessesk.k..", "...kssssssckQk.".replace('c', 'k'), "...kksssskkok.."],
 'e': HEAD['e'][5:], 'w': HEAD['w'][5:],
 'n': [".k.khhhhhhhk...", "kQkkyyyyyyyk...", ".kokkysssykk..."], 'ne': [".k.khhhhhhsk...", "kQkkyyyyyssk...", ".kokkyyssskk..."],
 'nw': [".k.kshhhhhhk...", "kQkkssyyyyyk...", ".kokksssyykk..."]}
LUTE = {
 'se': ["...kHHnnnnnoSk.", "..kHHnnnnnonNk.", "..kHnnooooRNNk.", "..kNsSoQoonNk..", "...kkooooonNk..", "....kHnnnnNNk.."],
 's':  ["..kHHnnnnnnoSk.", ".kHHnnnnnnonNk.", ".kHHnnooooRNNk.", "..kNsSoQoonNk..", "...kkooooonk...", "...kHnnnnnNk..."],
 'sw': ["..kHHnnnnnoSk..", ".kHHnnnnnonNk..", ".kHHnooooRNNk..", "..ksSoQoonNk...", "..kkooooonk....", "..kHHnnnnNk...."],
 'e':  ["....kHHHnNNSok.", "...kHHHHnNNok..", "...kHHnnNnook..", "...kyNnsSoQook.", "...kHnnnoooook.", "...kHnnnnNkkk.."],
 'w':  [".koSNHHHnNk....", "..koHHHHnNNk...", "..kooHHnnNNk...", ".kooQoSnnyyk...", ".koooonnnnNk...", "..kkkHHnnnNk..."],
 'n':  ["..koHnnnnnNNk..", ".kHHnnnnnnnNNk.", ".kHHnnnnnnnNNk.", "..kHyyyyyyyNok.", "...kHnnnnnNkok.", "...kHnnnnnNkk.."],
 'ne': ["..koHHnnnnNNk..", "..kHHnnnnnnNNk.", "..kHHnnnnnnNNk.", "...kHyyyyyyNok.", "....kHnnnnnNook", "....kHnnnnNNkk."],
 'nw': ["..koHnnnnNNk...", ".kHHnnnnnnNNk..", ".kHHnnnnnnNNk..", ".kokyyyyyyNk...", ".koHnnnnnNk....", "..kHHnnnnNk...."]}
for v, o in (('e', [".......kk......", ".....kkYYkk....", "....kAAAAAAk...", "", "", "....khhssesk...", "....kyysssssk..", "....kkyssskkkQk"]),
             ('w', [".........kk....", "....kkkkYYk....", "...kAAAAYAk....", "", "", "...ksesshhk....", "..ksssssyyk....", "kQkkksssykk...."])): LUTE_HEAD[v] = o[5:]

LEGS = {'s': ["....kwwkwwk....", "....kwwkwwk....", "....kOOkOOk....", ".....kk.kk....."], 'a': ["....kwwkwwk....", "....kOOkwwk....", ".....kkkOOk....", "........kk....."],
        'b': ["....kwwkwwk....", "....kwwkOOk....", "....kOOkkk.....", ".....kk........"]}
ELEGS = {'s': [".....kwwwk.....", ".....kwwwk.....", ".....kOOOOk....", "......kkkk....."], 'a': ["....kwwkwwk....", "....kwk.kwk....", "...kOOk.kOOk...", "....kk...kk...."],
         'b': [".....kwwwwk....", "...kOwwkkwk....", "...kOkk.kOOk...", "....k....kk...."]}


def legs(v, f):
    if v == 'e': return ELEGS[f]
    if v == 'w': return [r[::-1] for r in ELEGS[f]]
    return LEGS[f]


def views(head, body): return {v: {f: head[v] + body[v] + legs(v, f) for f in 'sab'} for v in ORDER}


def line(a, b):
    n = max(abs(b[0] - a[0]), abs(b[1] - a[1]), 1)
    return [[round(a[0] + (b[0] - a[0]) * i / n), round(a[1] + (b[1] - a[1]) * i / n)] for i in range(n + 1)]


# ---------- the lunge: (fist, weapon angle, layer, lean, legs, arm hidden behind him, angle the trail runs back to) ----------
RSH = {'e': (6, 9), 'se': (4, 9), 's': (3, 9), 'sw': (3, 9), 'w': (4, 9), 'nw': (10, 9), 'n': (11, 9), 'ne': (12, 9)}   # right shoulder
LSH = {'e': (9, 9), 'se': (11, 9), 's': (11, 9), 'sw': (10, 9), 'w': (7, 9), 'nw': (3, 9), 'n': (3, 9), 'ne': (4, 9)}  # left shoulder
LUNGE = {
 'e':  [((3, 10), 90, 1, (-1, 0), 's', 0, None), ((13, 9), 90, 1, (1, 0), 'a', 0, None), ((12, 8), 63, 1, (1, 0), 'a', 0, 90)],
 'se': [((2, 7), 135, 1, (0, 0), 's', 0, None), ((10, 12), 135, 1, (1, 0), 'a', 0, None), ((10, 11), 108, 1, (1, 0), 'a', 0, 135)],
 's':  [((1, 7), 162, 1, (0, 0), 's', 0, None), ((5, 14), 180, 1, (0, 1), 'a', 0, None), ((4, 13), 207, 1, (0, 1), 'a', 0, 180)],
 'sw': [((4, 8), 225, 1, (0, 0), 's', 0, None), ((0, 13), 225, 1, (-1, 0), 'b', 0, None), ((0, 12), 252, 1, (-1, 0), 'b', 0, 225)],
 'w':  [((7, 9), 270, 0, (1, 0), 's', 1, None), ((0, 9), 270, 0, (-1, 0), 'a', 1, None), ((0, 8), 297, 0, (-1, 0), 'a', 1, 270)],
 'nw': [((13, 10), 315, 0, (0, 0), 's', 0, None), ((2, 5), 315, 0, (-1, 0), 'a', 1, None), ((1, 6), 288, 0, (-1, 0), 'a', 1, 315)],
 'n':  [((13, 10), -18, 1, (0, 1), 's', 0, None), ((12, 2), -18, 0, (0, -1), 'a', 0, None), ((12, 3), 27, 0, (0, -1), 'a', 0, -18)],
 'ne': [((10, 11), 45, 1, (0, 0), 's', 0, None), ((14, 5), 45, 1, (1, 0), 'b', 0, None), ((14, 6), 72, 1, (1, 0), 'b', 0, 45)]}
GRIP = {'s': [2, 11, 1, 243], 'se': [3, 11, 1, 243], 'sw': [2, 11, 1, 243], 'e': [6, 11, 1, 243], 'w': [8, 11, 0, 117], 'n': [12, 11, 1, 117], 'ne': [12, 11, 1, 117], 'nw': [11, 11, 1, 117]}

# ---------- bare hands: straight, low body shot, left cross: (drawn-back fist, struck fist, in front, lean, legs, hidden) ----------
P_R = {'e': ((5, 10), (15, 9), 1, (1, 0), 'a', 0), 'se': ((4, 10), (14, 12), 1, (1, 0), 'a', 0), 's': ((3, 10), (5, 13), 1, (0, 1), 'a', 0), 'sw': ((3, 10), (-1, 12), 1, (-1, 0), 'b', 0),
       'w': ((4, 10), (-2, 9), 0, (-1, 0), 'a', 1), 'nw': ((11, 10), (-1, 5), 0, (-1, 0), 'a', 1), 'n': ((12, 10), (12, 1), 0, (0, -1), 'a', 0), 'ne': ((12, 10), (15, 4), 1, (1, 0), 'b', 0)}
P_L = {'e': ((9, 10), (15, 9), 0, (1, 0), 'a', 1), 'se': ((11, 10), (15, 12), 1, (1, 0), 'a', 0), 's': ((11, 10), (9, 13), 1, (0, 1), 'a', 0), 'sw': ((10, 10), (1, 13), 1, (-1, 0), 'b', 0),
       'w': ((9, 10), (-2, 9), 1, (-1, 0), 'a', 0), 'nw': ((2, 10), (-2, 4), 1, (-1, 0), 'a', 0), 'n': ((2, 10), (2, 1), 0, (0, -1), 'a', 0), 'ne': ((3, 10), (14, 4), 0, (1, 0), 'b', 1)}
LOW = {'e': (0, 3), 'w': (0, 3), 'se': (-2, 2), 'sw': (2, 2), 's': (1, 2), 'n': (0, 2), 'ne': (0, 3), 'nw': (0, 3)}



def knuckles(v, f, arm):
    """a struck fist is 2 x 2 with its own dark edge (one pixel vanished against the tunic and on grass)"""
    bx = 1 if v in ('w', 'sw', 'nw') else -1; B = [(f[0] + i, f[1] + j) for i in (0, bx) for j in (0, -1)]; arm = [tuple(q) for q in arm]
    ring = {(x + i, y + j) for x, y in B for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1))} - set(B) - set(arm)
    return [[x, y, '#0b0a0f'] for x, y in sorted(ring)] + [[x, y, '#f0c99a' if y < f[1] else '#d9a77c'] for x, y in B]


# ---------- the lute on his back, one picture per view on his own 15-wide grid; the mark H sits at (7,9) ----------
BACK = {
 'n':  {3: "tQ", 4: "kQo", 5: ".kok", 6: "..kok", 7: "...kok", 8: "....koook", 9: "....kooHook", 10: "....koooook", 11: "....kooQook", 12: ".....koook", 13: "......kkk"},
 'ne': {3: "tQ", 4: "kQo", 5: ".kok", 6: "..kok", 7: "...kok", 8: "....kkook", 9: ".....koHook", 10: ".....koooook", 11: ".....kooQook", 12: "......koook", 13: ".......kkk"},
 'nw': {3: "tQ", 4: "kQo", 5: ".kok", 6: "..kok", 7: "...kok", 8: "...koook", 9: "...koooHok", 10: "...koooook", 11: "...kooQook", 12: "....koook", 13: ".....kkk"}}


def lute_back(v):
    """absolute 15 x 18 grid. From behind: the whole lute, neck over his left shoulder. From the front: only the neck's end
    past his left shoulder and the round edge of its body past his right hip (today's .B.s); from the side: its edge."""
    P = {}
    if v in BACK:
        for y, r in BACK[v].items():
            for x, c in enumerate(r):
                if c != '.': P[(x + 1, y + 1)] = c
    else:
        for x, y, c in {
            'se': [(13, 3, 'Q'), (14, 3, 't'), (12, 4, 'o'), (13, 4, 'Q'), (12, 5, 'o'), (11, 6, 'o'), (1, 10, 'o'), (1, 11, 'o'), (1, 12, 'Q'), (2, 12, 'o'), (2, 13, 'o'), (3, 13, 'o')],
            's': [(13, 3, 'Q'), (14, 3, 't'), (12, 4, 'o'), (13, 4, 'Q'), (12, 5, 'o'), (12, 6, 'o'), (0, 10, 'o'), (0, 11, 'o'), (0, 12, 'Q'), (1, 12, 'o'), (1, 13, 'o'), (2, 13, 'o')],
            'sw': [(12, 3, 'Q'), (13, 3, 't'), (11, 4, 'o'), (12, 4, 'Q'), (11, 5, 'o'), (11, 6, 'o'), (0, 10, 'o'), (0, 11, 'o'), (0, 12, 'Q'), (1, 12, 'o'), (1, 13, 'o')],
            'e': [(3, 4, 'Q'), (3, 5, 'o'), (3, 6, 'o'), (3, 7, 'o'), (3, 8, 'o'), (2, 9, 'o'), (1, 10, 'o'), (2, 10, 'o'), (1, 11, 'o'), (2, 11, 'o'), (1, 12, 'Q'), (2, 12, 'o'), (2, 13, 'o')],
            'w': [(11, 4, 't'), (11, 5, 'Q'), (11, 6, 'o'), (11, 7, 'o'), (11, 8, 'o'), (12, 9, 'o'), (12, 10, 'o'), (13, 10, 'o'), (12, 11, 'o'), (13, 11, 'o'), (12, 12, 'o'), (13, 12, 'Q'), (12, 13, 'o')]}[v]: P[(x, y)] = c
        P[(7, 9)] = 'H'; P[(6, 9)] = 'o'   # the mark, hidden behind him
    y0, y1 = min(y for _, y in P), max(y for _, y in P)
    return [''.join(P.get((x, y), '.') for x in range(15)) for y in range(y0, y1 + 1)]


# wood as today's lute ladder (OFFHAND_LUTE), plus one metal pixel on the peg head: plain, brass, steel, gold
WOOD = [("#b88a5a", "#7a5230", "#7a5230"), ("#b07e4e", "#6e4a2a", "#c2a050"), ("#a8744a", "#6a4428", "#b8bcc8"), ("#a06c42", "#64402a", "#ffd27a")]


def build(D, O):
    head = {v: HEAD[v] for v in ORDER}; T = {k: {v: HEAD[v] + TORSO[v][k][:5] for v in ORDER} for k in ('top', 'top2')}
    out = views(head, {v: TORSO[v]['bare'] for v in ORDER})
    sw = {}
    for v in ORDER:
        bs = []
        for fist, deg, f, s, l, h, t in LUNGE[v]:
            S = RSH[v]; b = {'a': line((S[0] + s[0], S[1] + s[1]), fist), 'd': deg, 'f': f, 's': list(s), 'l': 'sab'.index(l)}
            if h: b['h'] = 1
            if t is not None: b['t'] = t
            bs.append(b)
        sw[v] = {'top': T['top'][v], 'b': bs}
    mv = {}
    for k, P, low in (('p1', P_R, 0), ('p2', P_R, 1), ('p3', P_L, 0)):
        m = {}
        for v in ORDER:
            back, hit, f, s, l, h = P[v]
            if low: hit = (hit[0] + LOW[v][0], hit[1] + LOW[v][1])
            S = (LSH if k == 'p3' else RSH)[v]; A, H, F = ('a2', 'h2', 'f2') if k == 'p3' else ('a', 'h', 'f')
            half = (round((back[0] + hit[0]) / 2), round((back[1] + hit[1]) / 2)); bs = []
            for fist, lean, lg in ((back, (0, 0), 's'), (hit, s, l), (half, s, l)):
                b = {A: line((S[0] + lean[0], S[1] + lean[1]), fist), F: f, 's': list(lean), 'l': 'sab'.index(lg)}
                if h: b[H] = 1
                if fist is hit: b['x'] = knuckles(v, fist, b[A])
                bs.append(b)
            m[v] = {'top': T['top'][v], 'b': bs}
            if k == 'p3': # the left arm punches, the right one stays on the body
                both = TORSO[v]['bare']; one = TORSO[v]['top2']; r = []
                for x, y in zip(both, one): # right half of him as it stands, left half without its arm
                    c = 7; right = v in ('n', 'ne', 'nw'); r.append(y[:c] + x[c:] if right else x[:c] + y[c:])
                if v == 'e': r = both
                if v == 'w': r = one
                m[v]['top2'] = HEAD[v] + r[:5]
        mv[k] = {'T': [0.2, 0.08, 0.08], 'arm': 'n', 'v': m}
    sv = {}
    for v in ORDER:
        fist, f, h = SHEATH[v]; q = {'a': line(RSH[v], fist), 'd': HIP[v][3], 'f': f, 's': [0, 0], 'l': 0, 'hip': HIP[v]}
        if h: q['h'] = 1
        sv[v] = {'top': T['top'][v], 'b': [q]}
    mv['sheath'] = {'T': [0.1], 'arm': 'n', 'v': sv}
    g = {v: lute_back(v) for v in ORDER}
    looks = [{'g': g['n'], 'p': dict(o=a, Q=b, t=c)} for a, b, c in WOOD]
    off = {v: ['face' if v == 'n' else 'b_' + v, 7, 9, 1 if v in BACK else 0, 0] for v in ORDER}
    # calm: the lute in his hands; the strum only moves the strumming hand, down and up across the strings
    Lh = {v: HEAD[v][:5] + LUTE_HEAD[v] for v in ORDER}; out['L'] = views(Lh, LUTE); st = {}
    for v in ORDER:
        up = Lh[v] + LUTE[v][:5]; down = list(up)
        if v in STRUM:
            for x, y, c in STRUM[v]: down[y] = down[y][:x] + c + down[y][x + 1:]
        st[v] = {'top': up, 'b': [{'tp': down, 'l': 0}, {'l': 0}, {'tp': down, 'l': 0}, {'l': 0}]}
    out['L']['arm'] = {'hip': HIP, 'mv': {'strum': {'T': [0.13, 0.12, 0.13, 0.12], 'v': st}}}
    out['arm'] = {'V': views(head, {v: TORSO[v]['bare'] for v in ORDER}), 'w': GRIP, 'o': off, 'off': {'looks': looks},
                  'sh': {'b_' + v: [g[v]] * 4 for v in ORDER if v != 'n'}, 'sw': {'T': [0.2, 0.08, 0.12], 'arm': 'n', 'v': sw}, 'mv': mv}
    for V in (out, out['arm']['V'], out['L']):
        for v in ORDER:
            for f in 'sab':
                bad = [(i, len(r)) for i, r in enumerate(V[v][f]) if len(r) != 15]; assert len(V[v][f]) == 18 and not bad, (v, f, bad)
    for v in ORDER:
        for k in ('top', 'top2'): assert all(len(r) == 15 for r in T[k][v]), (v, k)
    return out


# the sheathed rapier on his left hip while he plays: [x, y, in front, angle of the scabbard]; and the one quick beat that puts
# it away or pulls it out: his right hand over at that hip, the blade half in (fist, in front, arm hidden behind him)
HIP = {'s': [11, 12, 1, 117], 'se': [11, 12, 1, 117], 'sw': [10, 12, 1, 117], 'e': [7, 12, 0, 243], 'w': [8, 12, 1, 117], 'n': [3, 12, 1, 243], 'ne': [4, 12, 1, 243], 'nw': [3, 12, 1, 243]}
SHEATH = {'s': ((7, 10), 1, 0), 'se': ((7, 10), 1, 0), 'sw': ((6, 10), 1, 0), 'e': ((11, 10), 0, 0), 'w': ((4, 10), 1, 0), 'n': ((7, 10), 0, 1), 'ne': ((8, 10), 0, 1), 'nw': ((7, 10), 0, 1)}
# strumming hand: from its place at the strings' top edge down to the lower edge
STRUM = {'se': [(5, 11, 'o'), (5, 12, 'S')], 's': [(5, 11, 'o'), (5, 12, 'S')], 'sw': [(4, 11, 'o'), (4, 12, 'S')],
         'e': [(8, 11, 'o'), (8, 12, 'S'), (7, 12, 's')], 'w': [(6, 11, 'o'), (6, 12, 'S')], 'n': [], 'ne': [], 'nw': []}


def main(out):
    s = open(SRC).read(); head, body = s.split('const PLAYER_DIRS=', 1); D = json.loads(body.rstrip().rstrip(';')); D['bard'] = build(D, None)
    if 'player_dirs_bard' not in head: head = head.rstrip() + '\n// bard: tools/player_dirs_bard.py.\n'
    open(out, 'w').write(head + 'const PLAYER_DIRS=' + json.dumps(D, separators=(',', ':')) + ';\n'); print('wrote', out, len(json.dumps(D['bard'], separators=(',', ':'))) // 1024, 'KB for the Bard')


if __name__ == '__main__':
    if len(sys.argv) < 2 or os.path.abspath(sys.argv[1]) == SRC: sys.exit('give an output path (not the game\'s own file)')
    main(sys.argv[1])
