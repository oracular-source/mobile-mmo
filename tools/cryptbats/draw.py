"""The free crypt bats (CBATS, Art 2 helper, Dec 23): the Skeleton King's plain crypt bat (tools/king2/cryptbats.py) plus what a
monster needs: back and side views, asleep under a wall top, waking, a flinch, and a death that tumbles down onto the floor.
  python3 tools/cryptbats/draw.py   -> js/data/cryptbats.js + /tmp/cryptbats/sheet.png (12x)
Every picture is anchored on the middle of its skull (ax, ay); death pictures on the floor under it, `by` = pixels up or down.
Side pictures face right (the game mirrors them)."""
import json, os, re
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..', '..')
KB = json.loads(re.search(r'KINGBATS2=(.*);', open(os.path.join(ROOT, 'js/data/kingbats2.js')).read()).group(1))
PAL = dict(KB['pal']); PAL['d'] = '#5c4c56'   # d: fur in shade (his back)
F = {}   # name -> rows, ax, ay, eyes
def add(n, rows, ax, ay, eyes=()):
    w = len(rows[0]); assert all(len(r) == w for r in rows), (n, [len(r) for r in rows]); F[n] = dict(r=rows, ax=ax, ay=ay, e=[list(e) for e in eyes])
def trim(rows, ax, ay):
    while set(rows[0]) == {'.'}: rows = rows[1:]; ay -= 1
    while set(rows[-1]) == {'.'}: rows = rows[:-1]
    return rows, ax, ay

# ---- front: the King's own five pictures ----
FRONT = ['up', 'mid', 'flat', 'down', 'dive']
for n in FRONT: r, ax, ay = trim(KB['f'][n], KB['ox'], KB['oy']); add('s_' + n, r, ax, ay, KB['eyes'])
# ---- back: the same wings, no face, a darker stripe of fur down his back ----
for n in FRONT[:4]:
    r, ax, ay = trim(KB['f'][n], KB['ox'], KB['oy']); o = []
    for y, s in enumerate(r):
        s = s.replace('e', 'f').replace('w', 'f'); c = s[ax]
        o.append(s[:ax] + ('d' if c in 'fF' and y >= ay else c) + s[ax + 1:])
    add('n_' + n, o, ax, ay)
# ---- side (facing right): one body, the near wing over it, the far wing behind and a shade darker ----
W, H, EX, EY = 15, 15, 10, 7   # the grid; his eye
BODY = {-3: '.........k.....', -2: '........kFkk...', -1: '....kkkkFFFFk..', 0: '..kkfffffFfeFk.', 1: '.kdkdfffffFFwk.', 2: '..k.kdddfffkk..', 3: '.....kkkkkk....'}
WING = {   # (dx, dy) of the grid's top-left from his shoulder (8, 7); near wing
    'up': (-7, -7, ['.kk......', 'kbbk.....', 'kmmbk....', '.kmmbk...', '.kMmmbk..', '..kmmmbk.', '...kMmmbk', '....kkMk.']),
    'mid': (-8, -3, ['.kkkk....', 'kbbbbkkk.', 'kmmmmbbbk', '.kMkmmmmk', '..k.kMkk.']),
    'flat': (-8, -1, ['kkkkkkkk.', 'kbbbbbbbk', '.kmmmmmmk', '..kMkkMk.', '...k..k..']),
    'down': (-5, 0, ['..kkkk', '.kbmmk', '.kbmmk', 'kbmmMk', 'kbmMk.', 'kmkMk.', 'kk.k..'])}
def side(n, w, tilt=0):
    G = {}
    def put(rows, x0, y0, far=False):
        for y, r in enumerate(rows):
            for x, c in enumerate(r):
                if c == '.': continue
                if far: c = {'b': 'c', 'm': 'n', 'M': 'M'}.get(c, c)
                G[(x0 + x, y0 + y)] = c
    dx, dy, wr = WING[w]
    if w in ('up', 'down'): put(wr, 8 + dx + 3, EY + dy, True)
    for dyb, r in BODY.items(): put([r], 0, EY + dyb)
    put(wr, 8 + dx, EY + dy)
    if tilt:   # nose down: each column further forward drops a pixel per three
        G = {(x, y + (x - 6) // 3 if x > 6 else y - (6 - x) // 3): c for (x, y), c in G.items()}
        # the shear can leave one-pixel gaps in the outline's corners: none in the fur, the outline still closes
    ys = [y for x, y in G]; xs = [x for x, y in G]; x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    rows = [''.join(G.get((x, y), '.') for x in range(x0, x1 + 1)) for y in range(y0, y1 + 1)]
    ex = [(x, y) for (x, y), c in G.items() if c == 'e'][0]
    add('e_' + n, rows, ex[0] - 1 - x0, ex[1] - y0, [(1, 0)])
for w in ('up', 'mid', 'flat', 'down'): side(w, w)
side('dive', 'up', 1)
# ---- asleep: hanging by his feet, wings wrapped round him like a cloak. Anchor: the feet (row 0) ----
add('sleep', ["..k.k..", ".kfkdk.", ".kbmnk.", "kbmknnk", "kbmMnnk", "kmmMnnk", "kbmMnMk", "kmmMnnk", ".kmMnk.", ".kFFfk.", ".kkFkk.", ".kFffk.", ".kfkfk.", "..k.k.."], 3, 0)
add('sleep2', ["..k.k..", ".kfkdk.", ".kbmnk.", "kbmknnk", "kbmMnnk", "kbmMnnk", "kmmMnMk", "kbmMnnk", "kmmMnnk", ".kmMnk.", ".kFFfk.", ".kkFkk.", ".kfkfk.", "..k.k.."], 3, 0)   # breathing in: the cloak a pixel longer
add('wake1', ["..k.k..", ".kfkdk.", ".kbmnk.", "kbmknnk", "kbmMnnk", "kmmMnnk", "kbmMnMk", "kmmMnnk", ".kmMnk.", ".kFFfk.", ".keFek.", ".kFffk.", ".kfkfk.", "..k.k.."], 3, 0, [(-1, 10), (1, 10)])
add('wake2', ["....k.k....", "...kfkdk...", ".kkbfffckk.", "kbbmkfkncck", "kmmmkffnnnk", "kmmkfffknnk", "kMkkffdkkMk", ".k.kfFfk.k.", "...kFFfk...", "...keFek...", "...kFwfk...", "...kfkfk...", "....k.k...."], 5, 0, [(-1, 9), (1, 9)])
# ---- hit: wings crumple in, one up and one down, eyes squeezed shut ----
add('hurt', ["..kk.........", ".kbbk.k.k....", ".kmmkkFkfk...", "..kmmkFfffkk.", "...kmkkFkfcck", "....kkfFffnck", ".....kfffknnk", ".....kfffkknk", "......kkk..k."], 7, 4)

# ---- death: hit, over on his back with the wings trailing up, onto the floor, a wing twitches, still ----
def spin(n):   # the same picture turned right round (his wings trail up as he falls on his back), shut eyes
    r = [s[::-1] for s in F[n]['r'][::-1]]; return [s.replace('e', 'k') for s in r]
def turn(n): r = F[n]['r']; return [''.join(r[len(r) - 1 - y][x] for y in range(len(r))).replace('e', 'k') for x in range(len(r[0]))]   # a quarter turn
D = [
    (F['hurt']['r'], 7, -11, .10), (turn('s_flat'), 6, -8, .08), (spin('s_mid'), 7, -5, .08), (spin('s_down'), 7, -1, .07),
    (["....kk.k.......", "..kkFkFkk..kkk.", "kkbbkFFfkkkccck", "kbmmmkffknnnnk.", ".kMkmmffknkMk..", "..k.kkkkkk.k..."], 7, 2, .09),   # flat out
    ([".........kk....", "........kck....", "...kk.kkcnk....", ".kkFkFkknnk....", "kbbkFFfknk.....", "kmmmkffkMkk....", ".kMkmmfffdk....", "..k.kkkkkk....."], 7, 2, .12),   # the far wing jerks up
    (["...kk.k........", ".kkFkFkk.kk....", "kbbkFFfkkcckk..", "kmmmkffknnncck.", ".kMkmmffdkkMk..", "..k.kkkkkk.k..."], 7, 2, .22),
    (["...kk.k........", ".kkFkFkkk......", "kbbkFFfkcckk...", "kmmmkffknncck..", ".kMkmmffdkMnk..", "..k.kkkkkkkk..."], 7, 2, .5)]   # settles
for r, *_ in D: assert all(len(s) == len(r[0]) for s in r), r
ICON = ["................", "...kk...........", "..kHHk..........", "..kHkHkk........", "...kVVHHkk......", "...kVNVVHHkk....", "..kVVVNVVVHHk...", "..kVVVVNVVVVHk..",
        "..kVvVVVNNVVVHk.", "...kvvVVvvNNVVk.", "...kvkvvvvvvNVk.", "....k.kvvkvvvNk.", ".......kk.kvvk..", "...........kk...", "................", "................"]   # his torn wing, 16x16 like every bag picture
out = {'pal': PAL, 'f': F, 'death': {'t': [d[3] for d in D], 'hold': 2.2, 'fade': 0.8, 'f': [{'rows': d[0], 'ax': d[1], 'by': d[2]} for d in D]}}
open(os.path.join(ROOT, 'js/data/cryptbats.js'), 'w').write("// The free crypt bats (CBATS; pictures only; written by tools/cryptbats/draw.py, drawn by js/cryptbats.js).\n'use strict';\nconst CRYPTBATS=" + json.dumps(out, separators=(',', ':')) + ";\nITEM_ICONS.batwing=" + json.dumps(['|'.join(ICON), {'V': PAL['m'], 'v': PAL['n'], 'N': PAL['M'], 'H': PAL['b']}], separators=(',', ':')) + "; // the bag picture\n")

from PIL import Image
for r in ICON: assert len(r) == 16, r
os.makedirs('/tmp/cryptbats', exist_ok=True)
L = [[F[k]['r'] for k in F if k[:2] == p] for p in ('s_', 'n_', 'e_')] + [[F[k]['r'] for k in ('sleep', 'sleep2', 'wake1', 'wake2', 'hurt')], [d[0] for d in D]]
im = Image.new('RGB', (8 * 18, 5 * 18), (44, 44, 52))
for j, row in enumerate(L):
    for i, r in enumerate(row):
        for y, s in enumerate(r):
            for x, c in enumerate(s):
                if c != '.': im.putpixel((i * 18 + 1 + x, j * 18 + 1 + y), tuple(int(PAL[c][k:k + 2], 16) for k in (1, 3, 5)))
im.resize((im.width * 9, im.height * 9), 0).save('/tmp/cryptbats/sheet.png'); print('ok', len(F))
