"""THIN1 (Dec 20): the crossroads' "each tree on its own" pass (thin_trees.py) for areas with big conifers and dead oaks.
Lifts every tree inside the map and replants them one at a time. A dead oak (t) is twice as wide as a fir, so it gets more room.
Nothing tall right below a path or a placed thing (a crown rises ~3 tiles and would hide it).
Run: python3 tools/spread_trees.py <map in> <map out> <settings json>   (settings: see tools/drafts/thin1/*.json)
 seed, count, dead (how many dead oaks), room {F:[min,max], t:[min,max]}, keep [[x,y],..], ground (letters laid where trees
 stood), open (letters a tree may stand on), skip [[x0,y0,x1,y1],..] (left alone), noplant [[..]] (cleared, nothing planted)."""
import re, sys, json, random
src, dst, cfg = sys.argv[1], sys.argv[2], json.load(open(sys.argv[3]))
s = open(src).read()
rows = re.findall(r"^    '([^']*)',$", s, re.M); H, W = len(rows), len(rows[0]); g = [list(r) for r in rows]
rnd = random.Random(cfg['seed']); TREES = set('TFt'); OPEN = set(cfg['open']); ROOM = cfg['room']
inside = lambda boxes, x, y: any(a <= x <= c and b <= y <= d for a, b, c, d in boxes)
keep = {tuple(k) for k in cfg.get('keep', [])}; skip = cfg.get('skip', []); nop = cfg.get('noplant', [])
busy = set()
for m in re.finditer(r"^(spawn \S+ \S+|obj \S+|critter \S+|npc \S+|chest|named \S+|exit \S+) (-?[\d.]+) (-?[\d.]+)", s, re.M):
    bx, by, sp = int(float(m[2])), int(float(m[3])), m[1].startswith('spawn')
    for dx in (range(-1, 2) if sp else range(-2, 3)):
        for dy in range(-1, 2 if sp else 4): busy.add((bx+dx, by+dy))
old = [(x, y) for y in range(H) for x in range(W) if g[y][x] in TREES and not (x, y) in keep and not inside(skip, x, y)]
for x, y in old: g[y][x] = rnd.choice(cfg['ground'])
at = lambda x, y: g[y][x] if 0 <= x < W and 0 <= y < H else 'n'
outside = None                                       # a walled place: only plant on the ground you reach from this tile
if 'outside' in cfg:
    outside = set(); todo = [tuple(cfg['outside'])]
    while todo:
        x, y = todo.pop()
        if (x, y) in outside or not (0 <= x < W and 0 <= y < H) or g[y][x] in 'Ws': continue
        outside.add((x, y)); todo += [(x+1, y), (x-1, y), (x, y+1), (x, y-1)]
def ok(x, y):
    if outside is not None and (x, y) not in outside: return False
    if g[y][x] not in OPEN or (x, y) in busy or inside(skip, x, y) or inside(nop, x, y): return False
    if any(at(x+dx, y+dy) in ':q' for dx in (-1, 0, 1) for dy in (-3, -2, -1, 0)): return False       # crown over a path
    return not any(at(x+dx, y+1) in ':q' for dx in (0,))
olds = set(old); cand = [(x, y) for y in range(H) for x in range(W) if ok(x, y)]
cand.sort(key=lambda p: -(1.0 if p in olds else 0.45) * rnd.random())
stood = [(x, y, g[y][x], ROOM[g[y][x]][0]) for y in range(H) for x in range(W) if g[y][x] in TREES]; n = {'F': 0, 't': 0, 'T': 0}
TALL = 0.7   # trees stand taller than wide, so two in a column need more room than two side by side
def plant(k, most):
    for x, y in cand:
        if n[k] >= most: break
        if g[y][x] in TREES: continue
        r = rnd.uniform(*ROOM[k])
        if any((x-a)**2 + ((y-b)*TALL)**2 < max(r, q)**2 for a, b, _, q in stood): continue
        g[y][x] = k; stood.append((x, y, k, r)); n[k] += 1
plant('t', cfg['dead']); plant(cfg.get('tree', 'F'), cfg['count'])   # the wide dead oaks first, then the firs round them
it = iter("".join(r) for r in g)
open(dst, 'w').write(re.sub(r"^    '([^']*)',$", lambda m: "    '" + next(it) + "',", s, flags=re.M))
print('inside trees', len(old), '-> planted', n); '-v' in sys.argv and print("\n".join("".join(r) for r in g))
