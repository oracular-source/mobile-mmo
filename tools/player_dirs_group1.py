"""Card P8, body type 1 (Art 1, Dec 14 late; owner OK'd the Warrior's swing and picked this group next): the Paladin, the
Shadow Knight and the Cleric in 8 directions, standing, walking and their main attack, right-handed.

Built from where the Warrior ENDED (rounds 1-7 + the swing), not from today's mirrored walk pictures (left-handed):
  * Paladin + Shadow Knight: their approved bodies are the Warrior's, pixel for pixel, so every view takes the Warrior's
    finished body, arms and legs from js/data/player_dirs.js; only the head (rows 0-6) is drawn here, per view.
  * Cleric: a robe, drawn here in 5 views (s, se, n, ne, e) and mirrored + re-lit for the other three (light top-left).
Model sheet (all three): head 9 wide, cols 3-11, rows 0-6; shoulders on row 7; belt on row 10; feet on row 16.
Head turn = where the eyes and the helmet's back sit (owner: a head turn is enough for SE vs SW).
Off hands: same spots as the Warrior's shield; side forms (rim, sliver, edge) cut from each shield's own drawing.
Swings (b: fist, angle clockwise from up, layer, lean, legs, arm hidden behind him, angle the trail runs back to):
  Paladin = the Warrior's cut with a mace. Shadow Knight = his own heavy hack: higher wind-up, straight down through the
  enemy at a slant, ends low and stays there. Cleric = a level swat from his right side across the front (owner, Nov 29).
Run: python3 tools/player_dirs_group1.py <out.js>   writes player_dirs.js with the three classes added (default: the game's
own file, after the owner's OK); tools/showcase/dirs_game.py films it in the real game."""
import json, os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
SRC = os.path.join(ROOT, 'js', 'data', 'player_dirs.js')
ORDER = ['n', 'ne', 'e', 'se', 's', 'sw', 'w', 'nw']
MIR = {'e': 'w', 'se': 'sw', 'ne': 'nw'}


def relit(rows): return [''.join({'H': 'd', 'd': 'H'}.get(c, c) for c in r[::-1]) for r in rows]


def flip(rows): return [r[::-1] for r in rows]


PAL_HEAD = {
 's': [".....kkkkk.....", "....kJJJJJk....", "...kJJJjJJJk...", "...khhhhhhhk...", "...kssesessk...", "...ksssssssk...", "...kkssssskk..."],
 'se': [".....kkkkk.....", "....kJJJJJk....", "...kJJJjjJJk...", "...khhhhhhhk...", "...kJsessesk...", "...kJssssssk...", "...kkksssskk..."],
 'n': [".....kkkkk.....", "....kJJJJJk....", "...kJJJjJJJk...", "...khhhhhhhk...", "...kJJJJJjjk...", "...kJJJJJjjk...", "...kkjjjjjkk..."],
 'ne': [".....kkkkk.....", "....kJJJJJk....", "...kJJJJjJJk...", "...khhhhhhhk...", "...kJJJJJjsk...", "...kJJJJjssk...", "...kkjjjsskk..."],
 'e': ["......kkkk.....", ".....kJJJJk....", "....kJJjjJJk...", "....khhhhhhk...", "....kJJssesk...", "....kJJsssssk..", ".....kjsssk...."]}
PAL_HEAD['sw'] = flip(PAL_HEAD['se']); PAL_HEAD['w'] = flip(PAL_HEAD['e'])
PAL_HEAD['nw'] = [".....kkkkk.....", "....kJJJJJk....", "...kJJjJJJJk...", "...khhhhhhhk...", "...ksJJJJjjk...", "...kssJJJjjk...", "...kkssjjjkk..."]
SK_HEAD = {
 's': [".....kkkkk.....", "....kJJJJJk....", "...kJJJJJjjk...", "...kJJJJJjjk...", "...kkkmkmkkk...", "...kjJJJJjjk...", "...kkjjjjjkk..."],
 'se': [".....kkkkk.....", "....kJJJJJk....", "...kJJJJJjjk...", "...kJJJJJjjk...", "...kJkmkkmkk...", "...kjJJJJjjk...", "...kkkjjjjkk..."],
 'sw': [".....kkkkk.....", "....kJJJJJk....", "...kJJJJJjjk...", "...kJJJJJjjk...", "...kkmkkmkjk...", "...kjJJJJjjk...", "...kkjjjjkkk..."],
 'n': [".....kkkkk.....", "....kJJJJJk....", "...kJJJjJjjk...", "...kJJJjJjjk...", "...kJJJjJjjk...", "...kjJJjJjjk...", "...kkjjjjjkk..."],
 'ne': [".....kkkkk.....", "....kJJJJJk....", "...kJJJJjjjk...", "...kJJJJjjjk...", "...kJJJJjjkk...", "...kjJJJjjjk...", "...kkjjjjjkk..."],
 'nw': [".....kkkkk.....", "....kJJJJJk....", "...kJJjJJjjk...", "...kJJjJJjjk...", "...kkJjJJjjk...", "...kjJjJJjjk...", "...kkjjjjjkk..."],
 'e': ["......kkkk.....", ".....kJJJJk....", "....kJJJJjjk...", "....kJJJJjjk...", "....kJJkkmkk...", "....kjJJJjjk...", ".....kjjjjk...."],
 'w': [".....kkkk......", "....kJJJJk.....", "...kJJJJjjk....", "...kJJJJjjk....", "...kkmkkJjk....", "...kjJJJjjk....", "....kjjjjk....."]}

# ---------- the Cleric's robe ----------
C_HEAD = {
 's': [".....kkkkk.....", "....kWWWWWk....", "...kWWWWWWWk...", "...kWWsssWWk...", "...kWsesesWk...", "...kWsssssWk...", "...kWWsssWWk..."],
 'se': [".....kkkkk.....", "....kWWWWWk....", "...kWWWWWWWk...", "...kWWWsssWk...", "...kWWsesesk...", "...kWWsssssk...", "...kWWWsssWk..."],
 'n': [".....kkkkk.....", "....kWWWWWk....", "...kWWWWWWWk...", "...kWWWWWWWk...", "...kWWWWWWNk...", "...kWWWWWWNk...", "...kWWWWWNNk..."],
 'ne': [".....kkkkk.....", "....kWWWWWk....", "...kWWWWWWWk...", "...kWWWWWWWk...", "...kWWWWWWsk...", "...kWWWWWNsk...", "...kWWWWWNNk..."],
 'nw': [".....kkkkk.....", "....kWWWWWk....", "...kWWWWWWWk...", "...kWWWWWWWk...", "...ksWWWWWNk...", "...ksWWWWWNk...", "...kWWWWWNNk..."],
 'e': ["......kkkk.....", ".....kWWWWk....", "....kWWWWWWk...", "....kWWWWssk...", "....kWWWsesk...", "....kWWWssssk..", "....kWWWWssk..."]}
# rows 7-14; bare = both arms hanging, arm = the weapon hand out to his right (viewer's left from the front), top = no
# right arm at all (the swing draws its own)
# a waist under the belt, then the skirt flares (an even width all the way down read as an egg)
HEM = ["...kHnnnnNdk...", "...kHnnnnNdk...", "..kHnNnnNnNdk..", "..kHnNnnNnNdk.."]
C_S = {'bare': ["..kHWWWWWWWNk..", ".kHnNnYnYndndk.", ".kHnNnYnYndndk.", ".ksHyyyyyyyNSk."] + HEM,
       'arm': [".kkHWWWWWWWNk..", "kSsnnnYnYndndk.", ".kkkNnYnYndndk.", "..kHyyyyyyyNSk."] + HEM,
       'top': ["..kHWWWWWWWNk..", "..kHnnYnYndndk.", "..kHnnYnYndndk.", "..kHyyyyyyyNSk."] + HEM}
C_SE = {k: [r.replace('YnY', 'nYY') for r in v] for k, v in C_S.items()}   # the stole hangs off-centre, toward where he looks
# from behind his weapon hand is on the viewer's right; no stole
C_N = {'bare': ["..kHWWWWWWWNk..", ".kHnNnnnnndndk.", ".kHnNnnnnndndk.", ".ksHyyyyyyyNSk."] + HEM,
       'arm': ["..kHWWWWWWWNkk.", ".kHnNnnnnnNnnSk", ".kHnNnnnnndkkk.", ".ksHyyyyyyyNk.."] + HEM,
       'top': ["..kHWWWWWWWNk..", ".kHnNnnnnnNdk..", ".kHnNnnnnnNdk..", ".ksHyyyyyyyNk.."] + HEM}
C_E = {'bare': ["....kHWWWNk....", "...kHnNHndNk...", "...kHnNHndNk...", "...kyyNSsNyk..."],
       'top': ["....kHWWWNk....", "...kHnnnnNdk...", "...kHnnnnNdk...", "...kyyyyyyyk..."]}
EHEM = ["...kHnnnnNdk...", "...kHnnnNNdk...", "..kHnnnnnNdk...", "..kHnNnnNNdk..."]
C_E = {k: v + EHEM for k, v in C_E.items()}
C_E['arm'] = C_E['bare']
# facing west his right arm is the far one: it reaches out ahead of him
C_W = {'bare': relit(C_E['bare']), 'top': relit(C_E['top'])}
C_W['arm'] = [".kkkkNWWWdk....", "kSnnnNnnnNdk...", ".kkkHNnnnNdk...", "...kyyyyyyyk..."] + relit(EHEM)
LEGS = {'s': ["...kkwwkwwkk...", "....kOOkOOk....", ".....kk.kk....."], 'a': ["...kkOOkwwkk...", ".....kkkOOk....", "........kk....."],
        'b': ["...kkwwkOOkk...", "....kOOkkk.....", ".....kk........"]}
ELEGS = {'s': ["....kkwwwkk....", ".....kOOOOk....", "......kkkk....."], 'a': ["....kwkkkwk....", "...kOOk.kOOk...", "....kk...kk...."],
         'b': ["....kdkkkwk....", "...kOOk.kOOk...", "....kk...kk...."]}


def cleric_views(kind):
    V = {}
    for v in ORDER:
        side = v in ('e', 'w')
        legs = {f: (relit(g) if v == 'w' else g) for f, g in (ELEGS if side else LEGS).items()}
        if v == 'w': legs['b'] = [r.replace('H', 'd') for r in legs['b']]
        head = C_HEAD[v] if v in C_HEAD else flip(C_HEAD[{'sw': 'se', 'w': 'e', 'nw': 'ne'}[v]])
        if v == 's': b = C_S[kind]
        elif v == 'se': b = C_SE[kind]
        elif v == 'sw': b = [r.replace('YnY', 'YYn') for r in C_S[kind]]
        elif side: b = (C_E if v == 'e' else C_W)[kind]
        else: b = C_N[kind]
        V[v] = {f: head + b + legs[f] for f in 'sab'}
    return V


# ---------- swings ----------
SHOULDER = {'e': (7, 8), 'se': (4, 8), 's': (4, 8), 'sw': (4, 8), 'w': (4, 8), 'nw': (10, 8), 'n': (10, 8), 'ne': (10, 8)}
HACK = {   # Shadow Knight
 'e': [((6, 3), -27, 1, (-1, 0), 's', 0, None), ((12, 8), 63, 1, (1, 0), 'a', 0, -20), ((11, 12), 117, 1, (1, 0), 'a', 0, 40)],
 'se': [((2, 3), -18, 0, (0, 0), 's', 0, None), ((8, 10), 117, 1, (1, 0), 'a', 0, 0), ((8, 13), 153, 1, (1, 0), 'a', 0, 80)],
 's': [((2, 3), 18, 0, (0, 0), 's', 0, None), ((2, 11), 207, 1, (0, 1), 'a', 0, 320), ((6, 12), 153, 2, (0, 1), 'a', 0, 225)],
 'sw': [((2, 3), 27, 0, (0, 0), 's', 0, None), ((0, 10), 252, 1, (-1, 0), 'b', 0, 345), ((1, 13), 207, 1, (-1, 0), 'b', 0, 275)],
 'w': [((4, 3), 27, 0, (1, 0), 's', 0, None), ((1, 8), 297, 0, (-1, 0), 'a', 1, 375), ((1, 12), 243, 0, (-1, 0), 'a', 1, 315)],
 'nw': [((12, 3), 45, 0, (0, 0), 's', 0, None), ((9, 2), -27, 0, (-1, 0), 'a', 1, 45), ((3, 7), -90, 0, (-1, 0), 'a', 1, -25)],
 'n': [((12, 5), 153, 1, (0, 1), 's', 0, None), ((11, 2), -18, 0, (0, -1), 'a', 0, 70), ((3, 6), -72, 0, (0, -1), 'a', 1, -10)],
 'ne': [((11, 3), -45, 1, (0, 0), 's', 0, None), ((13, 7), 45, 1, (1, 0), 'b', 0, -40), ((13, 11), 90, 1, (1, 0), 'b', 0, 20)]}
SWAT = {   # Cleric: starts out at his right side, sweeps level across the front
 'e': [((5, 11), 225, 1, (0, 0), 's', 0, None), ((12, 10), 108, 1, (1, 0), 'a', 0, 205), ((12, 8), 63, 1, (1, 0), 'a', 0, 100)],
 'se': [((1, 10), 252, 1, (0, 0), 's', 0, None), ((7, 12), 153, 1, (1, 0), 'a', 0, 245), ((11, 10), 90, 2, (1, 0), 'a', 0, 145)],
 's': [((0, 9), 288, 1, (0, 0), 's', 0, None), ((3, 12), 198, 1, (0, 1), 'a', 0, 285), ((10, 11), 117, 2, (0, 1), 'a', 0, 190)],
 'sw': [((1, 7), 333, 0, (0, 0), 's', 0, None), ((1, 11), 243, 1, (-1, 0), 'b', 0, 330), ((5, 12), 180, 1, (-1, 0), 'b', 0, 235)],
 'w': [((9, 4), 45, 0, (1, 0), 's', 0, None), ((1, 8), 288, 0, (-1, 0), 'a', 1, 380), ((2, 12), 225, 0, (-1, 0), 'a', 1, 280)],
 'nw': [((13, 6), 63, 0, (0, 0), 's', 0, None), ((9, 2), -27, 0, (-1, 0), 'a', 1, 60), ((2, 7), -90, 0, (-1, 0), 'a', 1, -35)],
 'n': [((14, 9), 90, 1, (0, 0), 's', 0, None), ((12, 5), 18, 0, (0, -1), 'a', 0, 90), ((3, 5), -72, 0, (0, -1), 'a', 1, 10)],
 'ne': [((13, 11), 135, 1, (0, 0), 's', 0, None), ((13, 7), 63, 1, (1, 0), 'b', 0, 135), ((11, 4), 0, 0, (1, 0), 'b', 0, 55)]}


def line(a, b):
    n = max(abs(b[0] - a[0]), abs(b[1] - a[1]), 1)
    return [(round(a[0] + (b[0] - a[0]) * i / n), round(a[1] + (b[1] - a[1]) * i / n)) for i in range(n + 1)]


def swing(tops, B, T, arm=None):
    o = {}
    for v in ORDER:
        bs = []
        for fist, deg, front, sh, legs, hide, tr in B[v]:
            S = SHOULDER[v]
            b = {'a': line((S[0] + sh[0], S[1] + sh[1]), (fist[0] + sh[0], fist[1] + sh[1])), 'd': deg, 'f': front, 's': sh, 'l': 'sab'.index(legs)}
            if hide or v == 'w': b['h'] = 1
            if tr is not None: b['t'] = tr
            bs.append(b)
        o[v] = {'top': tops[v], 'b': bs}
    d = {'T': T, 'v': o}
    if arm: d['arm'] = arm
    return d


# ---------- shields from the side ----------
def side_forms(looks):
    """rim (1 px, the outer column), sliver (2 px) and edge (1 px, at most 4 tall) of every shield look. The H stays on the
    hand's row. A pointed tip (one pixel wide) is left off the rim: edge-on it would hang below him."""
    sh = {'rim': [], 'sliver': [], 'edge': []}
    for L in looks:
        g = L['g']; hy = next(i for i, r in enumerate(g) if 'H' in r)
        rows = [r for r in g if len(r.replace('.', '')) > 1]
        out = [r.replace('.', '')[0] for r in rows]; inn = [r.replace('.', '')[1] for r in rows]
        hw = out[hy]
        sh['rim'].append([('H' if i == hy else c) for i, c in enumerate(out)])
        sl = []
        for i, r in enumerate(rows):
            ind = len(r) - len(r.lstrip('.'))
            a, b = out[i], (inn[i] if inn[i] != 'H' else out[i])
            s = ('.' + a) if ind else a + b
            sl.append(s)
        if sl[hy][0] == '.': sl[hy] = hw + sl[hy][1]
        sl[hy] = 'H' + sl[hy][1]
        sh['sliver'].append(sl)
        n = min(3, hy); body = [out[hy - n + i] for i in range(n)]
        sh['edge'].append(body + ['H'])
    return sh


def main(out):
    s = open(SRC).read(); head, body = s.split('const PLAYER_DIRS=', 1); D = json.loads(body.rstrip().rstrip(';')); W = D['warrior']
    O = json.loads(subprocess.check_output(['node', '-e', "const s=require('fs').readFileSync(process.argv[1],'utf8').replace(/^const /gm,'global.');(0,eval)(s);"
                                            "process.stdout.write(JSON.stringify(OFFHAND_LOOKS))", os.path.join(ROOT, 'js/data/offhands.js')]))
    wear = lambda V, H: {v: {f: H[v] + V[v][f][7:] for f in 'sab'} for v in ORDER}
    for cls, H in (('paladin', PAL_HEAD), ('shadowknight', SK_HEAD)):
        A = W['arm']; tops = {v: H[v] + A['sw']['v'][v]['top'][7:] for v in ORDER}
        w = {v: list(g) for v, g in A['w'].items()}
        if cls == 'paladin':
            w.update(MACE)
            sw = {'T': A['sw']['T'], 'v': {v: {'top': tops[v], 'b': A['sw']['v'][v]['b']} for v in ORDER}}
        else: sw = swing(tops, HACK, [0.2, 0.08, 0.16])
        D[cls] = dict(wear(W, H), arm={'V': wear(A['V'], H), 'w': w, 'o': A['o'], 'sh': side_forms(O[cls]['looks']), 'sw': sw})
    top = {v: g['s'][:13] for v, g in cleric_views('top').items()}
    o = {v: list(g) for v, g in W['arm']['o'].items()}; o.update(C_OFF)
    D['cleric'] = dict(cleric_views('bare'), arm={'V': cleric_views('arm'), 'w': C_GRIP, 'o': o, 'sh': side_forms(O['cleric']['looks']),
                                                  'sw': swing(top, SWAT, [0.19, 0.08, 0.12], 'n')})
    for c in ('paladin', 'shadowknight', 'cleric'):
        for V in (D[c], D[c]['arm']['V']):
            for v in ORDER:
                for f in 'sab':
                    g = V[v][f]; assert len(g) == 18 and all(len(r) == 15 for r in g), (c, v, f, [(i, len(r)) for i, r in enumerate(g) if len(r) != 15])
    if 'player_dirs_group1' not in head: head = head.rstrip() + '\n// paladin, shadowknight, cleric: tools/player_dirs_group1.py (run it after the Warrior\'s tools).\n'
    open(out, 'w').write(head + 'const PLAYER_DIRS=' + json.dumps(D, separators=(',', ':')) + ';\n'); print('wrote', out, os.path.getsize(out) // 1024, 'KB')


# weapon grips: [x, y, 1 = in front, angle]
# facing east the mace is held out ahead of him at a slant: upright, its head covers his face (a blade is thin, a mace isn't)
MACE = {'e': [8, 10, 1, 45]}
C_GRIP = {'s': [1, 8, 0], 'se': [1, 8, 1], 'sw': [1, 8, 0], 'e': [8, 10, 1, 45], 'w': [1, 8, 0], 'n': [13, 8, 0], 'ne': [13, 8, 1], 'nw': [13, 8, 0]}
C_OFF = {'s': ['face', 11, 10, 1, 1], 'se': ['face', 12, 10, 0, 1], 'sw': ['face', 11, 10, 1, 1], 'e': ['edge', 12, 10, 0, 2],
         'n': ['rim', 1, 10, 0, 1], 'ne': ['rim', 1, 10, 0, 1], 'nw': ['sliver', 1, 10, 0, 1], 'w': ['face', 7, 10, 1, 1]}

if __name__ == '__main__': main(sys.argv[1] if len(sys.argv) > 1 else SRC)
