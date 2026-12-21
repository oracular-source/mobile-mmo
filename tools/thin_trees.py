"""THIN1 (Dec 20): thin a map's tree tiles (T) into clumps and lines; showcase drafts only until the owner picks.
Run: python3 tools/thin_trees.py js/data/maps/crossroads.js tools/drafts/thin1/crossroads_A.js 0.42 7  (keep share, seed). Joined border rows/cols and the owl's birch are kept; then mapcheck the result."""
import re, sys, random, math
src, dst, keep, seed = sys.argv[1], sys.argv[2], float(sys.argv[3]), int(sys.argv[4])
s = open(src).read()
rows = re.findall(r"^    '([^']*)',$", s, re.M)
H, W = len(rows), len(rows[0]); g = [list(r) for r in rows]
rnd = random.Random(seed)
# smooth value noise: a few blobs per map so kept trees form clumps with clearings between
pts = [(rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(-1, 1)) for _ in range(38)]
def noise(x, y):
    a = b = 0
    for px, py, v in pts:
        w = math.exp(-((x-px)**2 + (y-py)**2) / 18.0); a += w*v; b += w
    return a / (b + 1e-6)
protect = set()
for y in range(H):
    for x in range(W):
        if y < 3 or y >= H-3 or x < 3: protect.add((x, y))      # joined borders stay 1 for 1
for x, y in [(28, 21)]: protect.add((x, y))                        # the owl's birch
cand = [(x, y) for y in range(H) for x in range(W) if g[y][x] == 'T' and (x, y) not in protect]
def score(x, y):
    sc = noise(x, y) + rnd.uniform(-0.25, 0.25)
    if x >= W-3: sc += 0.6                                          # the closed east edge stays a tree line
    if any(0 <= y+dy < H and 0 <= x+dx < W and g[y+dy][x+dx] in 'WH' for dx in (-1,0,1) for dy in (-1,0,1)): sc += 0.4
    return sc
ranked = sorted(cand, key=lambda p: -score(*p))
cut = ranked[int(len(ranked)*keep):]
for x, y in cut:
    r = rnd.random()
    g[y][x] = 'f' if r < 0.12 else 'v' if r < 0.22 else 'b' if r < 0.27 else ','
new = ["".join(r) for r in g]
it = iter(new)
s2 = re.sub(r"^    '([^']*)',$", lambda m: "    '" + next(it) + "',", s, flags=re.M)
open(dst, 'w').write(s2)
print('trees', len(cand), '-> kept', len(cand)-len(cut))
