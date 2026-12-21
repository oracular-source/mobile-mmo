"""THIN1 (Dec 20): spread a map's trees out so each one reads (owner: "too many trees clumped together").
Round 1 (clumps) read as crammed; round 2 spreads them: every tree tile (T) inside the map is lifted, then trees are planted back
one by one with room round each (a random spacing, so it never looks like a grid), mostly on old tree spots, some out on open
grass away from roads, water and anything placed, right up to the map edge. Joined border rows/cols and the owl's birch stay.
Run: python3 tools/thin_trees.py <map in> <map out> <count> <seed>, then python3 tools/mapcheck.py <map out>."""
import re, sys, random, math
src, dst, count, seed = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
SPACE = tuple(float(v) for v in (sys.argv[5] if len(sys.argv) > 5 else "1.9,2.9").split(","))  # room round each tree, tiles
s = open(src).read()
rows = re.findall(r"^    '([^']*)',$", s, re.M)
H, W = len(rows), len(rows[0]); g = [list(r) for r in rows]
rnd = random.Random(seed)
# anything placed (spawns, objects, critters, npcs, chests): keep trees 2 tiles off them
busy = set()
for m in re.finditer(r"^(?:spawn \S+ \S+|obj \S+|critter \S+|npc \S+|chest|named \S+|exit \S+) (-?[\d.]+) (-?[\d.]+)", s, re.M):
    bx, by = float(m.group(1)), float(m.group(2))
    for dx in range(-2, 3):
        for dy in range(-2, 3): busy.add((int(bx)+dx, int(by)+dy))
keep = {(28, 21)}                                                  # the owl's birch
fixed = lambda x, y: y < 3 or y >= H-3 or x < 3 or (x, y) in keep  # joined borders stay 1 for 1
OPEN = set(',fvn')
old = [(x, y) for y in range(H) for x in range(W) if g[y][x] == 'T' and not fixed(x, y)]
for x, y in old:                                                    # lift every inside tree
    r = rnd.random(); g[y][x] = 'f' if r < 0.12 else 'v' if r < 0.22 else ','
def clear_round(x, y):
    return all(0 <= x+dx < W and 0 <= y+dy < H and g[y+dy][x+dx] in OPEN|{'T','b'} for dx in (-1,0,1) for dy in (-1,0,1))
grass = [(x, y) for y in range(3, H-3) for x in range(3, W) if g[y][x] in OPEN and (x, y) not in busy and clear_round(x, y) and (x, y) not in old]
cand = [(p, 1.0) for p in old] + [(p, 0.35) for p in grass]       # old spots first, some open grass
rnd.shuffle(cand); cand.sort(key=lambda c: -c[1] * rnd.random())
placed = [(x, y) for y in range(H) for x in range(W) if g[y][x] == 'T']
gap = {}
n = 0
for (x, y), _ in cand:
    if n >= count: break
    r = rnd.uniform(*SPACE)                                       # its own room: never a grid
    if any((x-px)**2 + (y-py)**2 < (max(r, gap.get((px, py), SPACE[0])))**2 for px, py in placed): continue
    g[y][x] = 'T'; placed.append((x, y)); gap[(x, y)] = r; n += 1
for (x, y) in old:                                                  # a few bushes where trees were, for low cover
    if g[y][x] in OPEN and rnd.random() < 0.06: g[y][x] = 'b'
it = iter("".join(r) for r in g)
open(dst, 'w').write(re.sub(r"^    '([^']*)',$", lambda m: "    '" + next(it) + "',", s, flags=re.M))
print('inside trees', len(old), '-> planted', n)
