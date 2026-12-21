"""THIN1 (Dec 20): spread the trees of Wolfwood, the graveyard's outside and the crossroads' two borders in ONE go.
The three maps share rows and columns and meet in a corner, so they are laid on one big grid, planted once, and written back to
each map: the borders then match one for one by themselves (rule and spacing as tools/spread_trees.py).
Run: python3 tools/spread_zone.py <out dir> [seed]      then mapcheck the three files it writes.
Trees in a shared strip only stand in its middle row: the outer rows are where you cross, and a tree there would end the way
through (js/join.js), leaving an edge you bump into. Where the three maps meet, a stretch of the graveyard's old iron fence
closes the one spot that can't be crossed."""
import re, sys, random, collections
out, seed = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 4
OFF = {'wolfwood': (0, 0), 'graveyard': (-14, 40), 'crossroads': (31, 45)}
src = {m: open(f'js/data/maps/{m}.js').read() for m in OFF}
rows = {m: re.findall(r"^    '([^']*)',$", s, re.M) for m, s in src.items()}
rnd = random.Random(seed); G = {}
ghost = lambda m, x, y: m == 'wolfwood' and x <= 30 and y >= 43            # Wolfwood's tiles nobody sees or walks
for m, (ox, oy) in OFF.items():
    for y, r in enumerate(rows[m]):
        for x, c in enumerate(r):
            if ghost(m, x, y): continue
            p = (x+ox, y+oy); assert G.get(p, c) == c, (m, p, c, G.get(p)); G[p] = c
def region(x, y):                                                          # which wood gets replanted, None = left alone
    gx, gy, cx, cy = x+14, y-40, x-31, y-45
    if y < 40 or (x >= 31 and y < 48):
        if y < 3 and 12 <= x <= 59: return None                            # the chapel's shared rows
        if y < 10 and 3 < x < 60 and y >= 3: return None                   # spread with the chapel already
        return 'wolf'
    if 0 <= gx < 48 and 0 <= gy < 44 and gx < 45: return None if 9 <= gx <= 41 and 5 <= gy <= 38 else 'grave'
    if cx >= 0 and cy < 8: return 'wolf'                                    # the way north: Wolfwood's density (owner: a bit denser there)
    if 0 <= cx < 3 and cy < 42: return 'cross'                             # rows 42 down are Town 1's too: done with the town
busy = set()
def box(x0, y0, x1, y1): busy.update((x, y) for x in range(x0, x1+1) for y in range(y0, y1+1))
for m, (ox, oy) in OFF.items():
    for k in re.finditer(r"^(spawn \S+ \S+|obj \S+|critter \S+|npc \S+|chest|named \S+ \S+|exit \S+) (-?[\d.]+) (-?[\d.]+)", src[m], re.M):
        bx, by = int(float(k[2]))+ox, int(float(k[3]))+oy
        if k[1].startswith('spawn') or 'firefly' in k[1]: box(bx-1, by-1, bx+1, by+1)
        elif k[1].startswith('exit') and 'crypt' not in k[1]: continue
        elif k[1].startswith('obj'): box(bx-2, by-1, bx+4, by+4)              # nothing in front of a log, a cart or a cave
        else: box(bx-2, by-1, bx+2, by+3)
box(4, 9, 14, 20); box(52, 25, 59, 37); box(-12, 66, -8, 72)               # the crypt cave, the hunter's camp, the gravedigger's shed
lines = lambda x, y: (y in (40, 42) and x <= 33) or (y in (45, 47) and x >= 31 and x < 64) or (x in (31, 33) and 45 <= y <= 83)
fence = [(30, y) for y in range(42, 48)]
forced = {(33, 44): 'F', (64, 45): 'F', (31, 84): 'T', (-1, 40): 'T', (31, 48): 'T'}   # where a way through has to end
snag = lambda p: G[p] == 't' and p[1] < 40                                  # the blight's dead trees stay
old = [p for p in G if G[p] in 'TFt' and region(*p) and not snag(p)]; kinds = {p: G[p] for p in old}
near = lambda x, y, d: [kinds[q] for q in ((x+a, y+b) for a in range(-d, d+1) for b in range(-d, d+1)) if q in kinds and kinds[q] != 't']
for p in old:
    G[p] = rnd.choice('nnnnnvf' if near(*p, 2).count('F')*2 >= len(near(*p, 2)) and p[1] < 48 else ',,,,,,,fv')
for p in fence: G[p] = '#'
for p, c in forced.items(): G[p] = c
for p in G:                                                                 # a bush on a crossing row ends the way through too
    if region(*p) and G[p] == 'b' and lines(*p): G[p] = ','
stood = [(x, y, 1.9) for (x, y), c in G.items() if c in 'TFt']
ROOM = {'wolf': (1.6, 2.3), 'grave': (2.0, 2.9), 'cross': (2.0, 2.9)}
at = lambda x, y: G.get((x, y), 'n')
def ok(x, y):
    if G[x, y] not in ',nvf' or (x, y) in busy or lines(x, y): return False
    if any(at(x+a, y+b) in ':=q' for a in (-1, 0, 1) for b in (-3, -2, -1, 0)) or at(x, y+1) in ':=': return False
    return at(x, y+1) != '#' and at(x-1, y) != '#' and at(x+1, y) != '#' and not any(at(x, y-b) == '#' for b in (1, 2))
cand = []
for p in G:
    if region(*p) and ok(*p):
        w = 1.0 if p in kinds else 0.5 if near(*p, 2) else 0
        cand.append((w*rnd.random() if w else -rnd.random(), p, bool(w)))
n = collections.Counter()
for _, (x, y), wood in sorted(cand, reverse=True):                          # the old woods first, then a few out on open ground
    lo, hi = ROOM[region(x, y)]; r = rnd.uniform(lo, hi) if wood else rnd.uniform(3.6, 5)
    if any((x-a)**2 + ((y-b)*0.7)**2 < max(r, q)**2 for a, b, q in stood): continue
    k = near(x, y, 3) or near(x, y, 8) or ['F']; G[x, y] = rnd.choice(k); stood.append((x, y, r)); n[region(x, y)] += 1
# Ironshell's glade (owner, Dec 20 18:50: "bring a couple more trees back around [Ironshell] ... next to that pond, a little sanctuary for
# him"): a loose ring round his pond, open to the south-east where you walk in. Planted last, so nothing else moves. Crossroads tiles.
GLADE = {(4, 1): 'T', (1, 5): 'T', (3, 8): 'T', (6, 9): 'T', (14, 3): 'F', (14, 7): 'T', (17, 3): 'F'}
for (x, y), c in GLADE.items():
    assert G[x+31, y+45] in ',nvfb', (x, y); G[x+31, y+45] = c
print('were', collections.Counter(region(*p) for p in old), 'now', n)
EDGE = {'wolfwood': "  edgeThin: [['west', -22, 70, 0.6, 0, 2], ['east', -22, 70, 0.6, 0, 2]],   // THIN1: the closed wood past the edges spread out too\n",
        'graveyard': "  edgeThin: [['west', -22, 66, 0.6, 0, 2.2], ['south', -22, 70, 0.6, 0, 2.2]],   // THIN1: the closed wood past the edges spread out too\n"}
for m, (ox, oy) in OFF.items():
    it = iter(''.join(c if ghost(m, x, y) and x < 30 else G[x+ox, y+oy] for x, c in enumerate(r)) for y, r in enumerate(rows[m]))
    s = re.sub(r"^    '([^']*)',$", lambda k: "    '" + next(it) + "',", src[m], flags=re.M)
    if m in EDGE and 'edgeThin' not in s: s = s.replace("  tiles: [\n", EDGE[m] + "  tiles: [\n", 1)
    if m == 'crossroads' and "['north', 33" not in s: s = s.replace("edgeThin: [", "edgeThin: [['north', 33, 70, 0.6, 0, 2.2], ['west', 39, 66, 0.6, 0, 2.2], ", 1)
    open(f'{out}/{m}.js', 'w').write(s)
    if '-v' in sys.argv: print(m, *re.findall(r"^    '([^']*)',$", s, re.M), sep='\n')
