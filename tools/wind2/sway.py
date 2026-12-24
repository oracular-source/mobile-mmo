"""WIND2 (Art 2, Dec 23): which part of each tree picture moves in a gust. Run from the repo root:
  python3 tools/wind2/sway.py            writes js/data/wind2.js
  python3 tools/wind2/sway.py sheet DIR  also contact sheets (every frame of some trees) to look at
  python3 tools/wind2/sway.py png DIR    every tree's frames as plain PNG strips (for Godot)
It rebuilds the trees with their own tools (tools/trees2), so it knows which leaf clump every pixel belongs to. Each whole clump
gets one letter: how far it swings (inner ring, light, full), when the gust reaches it (4 steps, west to east) and which way (sideways, or up and
down for flat dead twigs). The trunk, limbs and heart of the crown get no letter and never move. js/wind.js makes the frames from
picture + letters + FRAMES (the same few lines as frame() below), so all four leaf shades come free and nothing is stored twice.
WINDALL (Dec 24, owner: "make sure that all trees get blown by the wind"): firs, spruces, pines and every dead tree bend as a whole
instead ("bend" maps): each letter says where that pixel is at the height of the gust, (across 0..4, up or down -2..2), and BEND turns
that into each frame. A conifer is a pole that bends (top most, foot never), every bough riding along in one piece and rocking with it.
A dead tree is worked out as real wood: thick wood hardly gives, thin wood gives a lot, and a branch carries everything further out."""
import os, sys, json, re
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'trees2'))
import numpy as np
from common import SLOTS, IX, rle
import leafy, conifer, deadoak
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
# How far the full swingers lean at each of the 4 steps (west to east), per frame. Frame 0 is the tree at rest.
FRAMES = [[0,0,0,0],[1,0,0,0],[2,2,1,0],[3,3,2,1],[2,2,3,3],[0,1,1,2],[-1,-1,0,0],[1,1,1,1]]
LET = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdef'   # axis*16 + amp*4 + step ; amp 0 inner (1 px at the peak), 1 stiff (1 px), 2 light (2 px), 3 full (3 px)
# Bends: how far each step of the way (0..4 px at the peak) is along in each frame; the far ends come a beat late and spring back past rest.
BEND = [[0,0,0,0,0],[0,0,1,1,1],[0,1,1,2,2],[0,1,2,3,4],[0,1,2,2,3],[0,0,1,1,2],[0,0,0,-1,-1],[0,1,1,2,2]]
def bletter(dx, dy):
    dx = max(0, min(4, int(dx))); dy = max(-2, min(2, int(dy)))
    return '.' if dx == 0 and dy == 0 else LET[dx * 5 + dy + 2]
def boff(c, fr):
    i = LET.index(c); dx, dy = i // 5, i % 5 - 2; return BEND[fr][dx], (1 if dy > 0 else -1) * BEND[fr][abs(dy)]
LEAF = set('abcdefg')
def off(c, fr):
    i = LET.index(c); v = FRAMES[fr][i % 4]; a = i // 4 % 4
    d = (1 if v >= 2 else 0) if a == 0 else (v > 0) - (v < 0) if a == 1 else min(v, 2 if v == 3 else 1) if a == 2 else v
    return (0, d) if i >= 16 else (d, 0)

def near(own, mask):
    """pixels of mask with no owner take the nearest owner (spreads out one pixel at a time)"""
    own = own.copy(); todo = mask & (own < 0)
    for _ in range(12):
        if not todo.any(): break
        n = own.copy()
        for dy, dx in ((0,1),(0,-1),(1,0),(-1,0)):
            s = np.roll(own, (dy, dx), (0, 1)); n = np.where(todo & (n < 0) & (s >= 0), s, n)
        own = n; todo = mask & (own < 0)
    return own

def leafmap(P, kind, size):
    g = P.g; lf = (g >= IX['a']) & (g <= IX['g']); own = near(np.where(lf, P.own, -1), lf); own[~lf] = -1
    M = np.full(g.shape, '.', object); ys, xs = np.nonzero(lf)
    x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max(); cx = P.ox + 8
    con = kind in ('fir', 'spruce', 'pine')
    for o in np.unique(own[lf]):
        yy, xx = np.nonzero(own == o); mx, my = xx.mean(), yy.mean()
        up = (y1 - my) / max(1, y1 - y0); out = abs(mx - cx) / max(1, (x1 - x0) / 2)
        st = min(3, int((mx - x0) / max(1, x1 - x0) * 4))
        if con: a = 1 if kind == 'pine' and (out > .3 or up > .7) or out > .42 or up > .84 else -1       # firs and spruces only ever move a pixel, a pine's pads two at the ends
        if con and kind == 'pine' and a == 1 and out > .55: a = 2
        if con: pass
        elif kind == 'poplar': a = 3 if up > .74 else 2 if up > .52 else 0 if up > .34 else -1
        else:
            r = max(out, 0) ** 2 + max(0, (up - .35) / .65) ** 2; r = r ** .5
            a = 3 if r > .8 else 2 if r > .6 else 0 if r > .38 else -1
            if size == 0: a = min(a, 2)
        if a >= 0: M[own == o] = LET[a * 4 + st]
    return M

def twigmap(P):
    g = P.g; m = g > IX['o']; H, W = m.shape
    sq = lambda a, f: f(np.stack([a, np.roll(a, -1, 0), np.roll(a, -1, 1), np.roll(a, (-1, -1), (0, 1))]), 0)
    k = sq(m, np.all); thick = k | np.roll(k, 1, 0) | np.roll(k, 1, 1) | np.roll(k, (1, 1), (0, 1))  # anything two pixels wide holds still
    thin = m & ~thick; thin[[0, -1], :] = False; thin[:, [0, -1]] = False; M = np.full(g.shape, '.', object)
    dist = np.where(thick, 0, 999); 
    for _ in range(60):
        n = dist.copy()
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1): n = np.minimum(n, np.roll(dist, (dy, dx), (0, 1)) + 1)
        dist = np.where(m, np.minimum(dist, n), 999)
    ys, xs = np.nonzero(m); x0, x1 = xs.min(), xs.max(); seen = np.zeros_like(m); foot = P.oy + 6
    for y, x in zip(*np.nonzero(thin)):
        if seen[y, x]: continue
        st = [(y, x)]; seen[y, x] = 1; comp = []
        while st:
            a, b = st.pop(); comp.append((a, b))
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    if thin[a + dy, b + dx] and not seen[a + dy, b + dx]: seen[a + dy, b + dx] = 1; st.append((a + dy, b + dx))
        c = np.array(comp)
        if len(c) < 4 or c[:, 0].max() > foot: continue
        ax = 16 if np.ptp(c[:, 1]) > np.ptp(c[:, 0]) * 1.3 else 0; s = min(3, int((c[:, 1].mean() - x0) / max(1, x1 - x0) * 4))
        for a, b in comp:
            if dist[a, b] >= 3: M[a, b] = LET[ax + (8 if dist[a, b] >= 8 else 4) + s]      # the root of the twig stays put
    o = g == IX['o']                                                       # a dead tree's dark edge isn't all the way round: it rides along with its twig
    for y, x in zip(*np.nonzero(o)):
        nb = [M[y + b, x + a] for a, b in ((-1,0),(1,0),(0,-1),(0,1)) if 0 <= y + b < H and 0 <= x + a < W and m[y + b, x + a]]
        if nb and '.' not in nb: M[y, x] = nb[0]
    return M

def bendmap(P, kind, size):
    """a conifer: a pole that bends, its boughs (the clumps they were drawn as) each in one piece"""
    g = P.g; own = np.where((g >= IX['a']) & (g <= IX['g']), P.own, -1); m = g > IX['o']; M = np.full(g.shape, '.', object)
    ys, xs = np.nonzero(m); top, foot = ys.min(), P.oy + 13; cx = P.ox + 8; A = [4, 4, 3][size]; H = foot - top
    def at(x, y):
        u = max(0, min(1, (foot - y) / H)); return A * u ** 1.4, 1.4 * A / H * u ** .4 * (x - cx) * .8      # leaning right: right side dips, left side lifts
    for y, x in zip(ys, xs):
        if own[y, x] < 0: M[y, x] = bletter(round(at(x, y)[0]), 0)
    for o in np.unique(own[own >= 0]):
        yy, xx = np.nonzero(own == o); dx, dy = at(xx.mean(), yy.mean()); M[yy, xx] = bletter(round(dx), max(-1, min(1, round(dy))))
    return M

def woodmap(P, kind, size):
    """a dead tree: walk the wood from the foot outward; every step turns a little, thin wood more than thick, and the turn adds up"""
    import heapq
    g = P.g; m = g > 0; H, W = m.shape; ys, xs = np.nonzero(m); foot = ys.max(); M = np.full(g.shape, '.', object)
    th = np.zeros(m.shape); k = m.copy()                                   # how far inside the wood: 1 at its edge
    while k.any():
        th += k; q = np.pad(k, 1); k = k & q[2:, 1:-1] & q[:-2, 1:-1] & q[1:-1, 2:] & q[1:-1, :-2]
    big = th.copy()                                                        # the thickness of the limb a pixel belongs to
    for _ in range(3):
        q = np.pad(big, 1); n = np.max([q[1+a:H+1+a, 1+b:W+1+b] for a in (-1,0,1) for b in (-1,0,1)], 0); big = np.where(m, np.maximum(big, n - .34), 0)
    dist = np.full(m.shape, 1e9); st = {}; Q = []
    for x in xs[ys >= foot - 3]:
        for y in range(foot - 3, foot + 1):
            if m[y, x]: dist[y, x] = 0; st[y, x] = (0., 0., 0.); heapq.heappush(Q, (0., y, x))
    while Q:
        d, y, x = heapq.heappop(Q)
        if d > dist[y, x]: continue
        a, X, Y = st[y, x]
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                v, u = y + dy, x + dx
                if not (0 <= v < H and 0 <= u < W and m[v, u]): continue
                n = d + (abs(dx) + abs(dy)) ** .5 / th[v, u] ** 1.5
                if n < dist[v, u] - 1e-9:
                    t = a + 1 / big[v, u] ** 1.7; dist[v, u] = n; st[v, u] = (t, X - t * dy, Y + t * dx); heapq.heappush(Q, (n, v, u))
    D = np.array([(X, Y) for a, X, Y in st.values()]); A = (2 if 'snag' in kind else 3 if size == 2 or 'big' in kind or 'giant' in kind else 4)
    k = A / max(np.percentile(D[:, 0], 96), 1e-6)
    for (y, x), (a, X, Y) in st.items(): M[y, x] = bletter(round(X * k), max(-1 if A < 4 else -2, min(1 if A < 4 else 2, round(Y * k * .7))))
    return M

def frame(rows, M, fr, con=False, bend=''):
    """rows: picture letters without the outline; M: movement letters. Same rules as windFrame in js/wind.js."""
    if bend: return bframe(rows, M, fr, bend == 'dead')
    h, w = len(rows), len(rows[0]); out = [['.'] * w for _ in range(h)]; best = [[9] * w for _ in range(h)]; gone = []
    for y in range(h):
        for x in range(w):
            c = rows[y][x]
            if c == '.': continue
            dx, dy = off(M[y][x], fr) if M[y][x] != '.' else (0, 0); n = abs(dx) + abs(dy)
            if n: gone.append((x, y, dx, dy, n))
            X, Y = x + dx, y + dy
            if 0 <= X < w and 0 <= Y < h and n < best[Y][X]: best[Y][X] = n; out[Y][X] = chr(ord(c) + 1) if n > 1 and c in 'cdef' and not con else c   # bent right over, a clump shows its paler side
    for x, y, dx, dy, n in gone:            # what a moving clump leaves behind: sky at the crown's edge, dark leaves inside it
        if out[y][x] != '.': continue
        sx, sy = (dx > 0) - (dx < 0), (dy > 0) - (dy < 0)
        if all(0 <= x - sx * k < w and 0 <= y - sy * k < h and rows[y - sy * k][x - sx * k] != '.' for k in range(1, n + 1)):
            c = rows[y][x]; out[y][x] = chr(max(97, ord(c) - 1)) if c in LEAF else c
    return out

def bframe(rows, M, fr, dead):
    """the same for a bend map (windBend in js/wind.js): of a conifer's boughs the higher one stays in front; dead wood never comes apart"""
    h, w = len(rows), len(rows[0]); out = [['.'] * w for _ in range(h)]; best = [[-1] * w for _ in range(h)]; gone = []
    O = [[boff(c, fr) if c != '.' else (0, 0) for c in r] for r in M]; n_ = lambda dx, dy: 9 - abs(dx) - abs(dy) if dead else abs(dx) * 2 + abs(dy)
    def put(X, Y, n, c):
        if 0 <= X < w and 0 <= Y < h and n > best[Y][X]: best[Y][X] = n; out[Y][X] = c
    for y in range(h):
        for x in range(w):
            c = rows[y][x]
            if c == '.': continue
            dx, dy = O[y][x]; put(x + dx, y + dy, n_(dx, dy), c)
            if dx or dy: gone.append((x, y, dx, dy))
            if dead:
                for a, b in ((1, 0), (0, 1), (1, 1), (-1, 1)):             # two pixels that touched still touch: the gap between them is filled
                    if not (0 <= x + a < w and y + b < h) or rows[y + b][x + a] == '.': continue
                    ex, ey = a + O[y + b][x + a][0] - dx, b + O[y + b][x + a][1] - dy; n = max(abs(ex), abs(ey))
                    if n < 4:
                        for k in range(1, n): put(x + dx + int(ex * k / n + (.5 if ex > 0 else -.5)), y + dy + int(ey * k / n + (.5 if ey > 0 else -.5)), 0, c)
    if not dead:
        for x, y, dx, dy in gone:
            if out[y][x] != '.': continue
            sx, sy = (dx > 0) - (dx < 0), (dy > 0) - (dy < 0)
            if all(0 <= x + a * k < w and 0 <= y + b * k < h and rows[y + b * k][x + a * k] != '.' for a, b, n in ((-sx, 0, abs(dx)), (0, -sy, abs(dy))) for k in range(1, n + 1)):
                c = rows[y][x]; out[y][x] = chr(max(97, ord(c) - 1)) if c in LEAF else c
    return out

def outline(G):
    h, w = len(G), len(G[0]); R = [r[:] for r in G]
    for y in range(h):
        for x in range(w):
            if G[y][x] == '.' and any(0 <= x + a < w and 0 <= y + b < h and G[y + b][x + a] != '.' for a, b in ((1,0),(-1,0),(0,1),(0,-1))): R[y][x] = 'o'
    return R

CON = ('fir', 'spruce', 'pine')
bent = lambda k: 'dead' if k.startswith('dead') else 'con' if k.split('|')[0] in CON else ''
def build():
    src = open(os.path.join(ROOT, 'js/data/trees2.js')).read(); T = json.loads(src[src.index('{'):src.rindex('}') + 1])
    res = {}
    for m in (leafy, conifer, deadoak, 'big'):
        for (kind, size, v), (P, pal) in (deadoak.make_big() if m == 'big' else m.make_all()).items():
            if kind == 'deadstump': continue
            key = '%s|%d|%d' % (kind, size, v); D = T['pics'][key]
            x0, y0, x1, y1 = P.crop_box(); g = P.g[y0:y1 + 1, x0:x1 + 1]
            if [rle(''.join(SLOTS[i] for i in r)) for r in g] != D['rows']: print('differs from the live picture, skipped:', key); continue
            M = (woodmap(P, kind, size) if kind.startswith('dead') else bendmap(P, kind, size) if kind in CON else leafmap(P, kind, size))[y0:y1 + 1, x0:x1 + 1]
            res[key] = (g, M, T['pal'][kind], D)
    return res

def rows_of(g, pad=3, dead=False):
    h, w = g.shape; e = ['.' * (w + pad * 2)] * pad
    return e + ['.' * pad + ''.join('.' if i == 0 or i == 1 and not dead else SLOTS[i] for i in r) + '.' * pad for r in g] + e
def mrows(M, pad=3):
    e = ['.' * (M.shape[1] + pad * 2)] * pad
    return e + ['.' * pad + ''.join(r) + '.' * pad for r in M] + e
def pic(G, pal):
    from PIL import Image
    mix = lambda a, b: tuple((int(a[i:i+2], 16) + int(b[i:i+2], 16)) // 2 for i in (1, 3, 5))
    im = Image.new('RGBA', (len(G[0]), len(G))); px = im.load(); h, w = len(G), len(G[0])
    for y in range(h):
        for x in range(w):
            c = G[y][x]
            if c == '.': continue
            if c == 'o':
                nb = [G[y+b][x+a] for a, b in ((1,0),(-1,0),(0,1),(0,-1),(1,1),(-1,-1),(1,-1),(-1,1)) if 0 <= x+a < w and 0 <= y+b < h]
                L = sum(n in LEAF for n in nb); K = sum(n in 'hijklpqrs' for n in nb)
                rgb = mix(pal['i'], pal['i']) if K > L else mix(pal['b'], pal['c'])
            else: rgb = mix(pal[c], pal[c])
            px[x, y] = rgb + (255,)
    return im

if __name__ == '__main__':
    R = build()
    data = {'frames': FRAMES, 'bend': BEND, 'bent': [k for k in R if bent(k)], 'maps': {k: [rle(''.join(r).rstrip('.') or '.') for r in M] for k, (g, M, p, D) in R.items() if (M != '.').any()}}
    out = ("// WIND2 (Art 2, Dec 23): which leaf clumps and twigs of each tree picture (js/data/trees2.js) move in a gust, and how far in each\n"
           "// frame. Written by tools/wind2/sway.py; read by js/wind.js. maps['kind|size|variant']: one letter a pixel (run-length: '3A' = AAA).\n"
           "'use strict';\nconst WIND2_DATA=" + json.dumps(data, separators=(',', ':')) + ";\n")
    open(os.path.join(ROOT, 'js/data/wind2.js'), 'w').write(out); print('wind2.js', len(out) // 1024, 'KB', len(data['maps']), 'trees')
    for k, (g, M, p, D) in R.items():      # at rest, a leafy tree or conifer must come out exactly as the picture in the game
        if not k.startswith('dead'): assert [''.join(r)[1:-1] for r in outline(frame(rows_of(g, 1), mrows(M, 1), 0, bend=bent(k)))][1:-1] == [''.join(SLOTS[i] for i in r) for r in g], k
    if len(sys.argv) > 2:
        from PIL import Image
        d = sys.argv[2]; os.makedirs(d, exist_ok=True); sheet = sys.argv[1] == 'sheet'
        keys = [k for k in data['maps'] if not sheet or k in ('oak|1|0','oak|2|2','birch|1|1','poplar|1|0','fir|1|0','pine|2|1','spruce|1|0','spruce|2|1','fir|2|1','pine|0|0','deadoak|0|1','deadoak|1|1','deadoak|2|3','deadfir|1|1','deadfir|2|0','deadsnag|1|0','deadoakbig|0|0','deadgiant|0|0')]
        for k in keys:
            g, M, pal, D = R[k]; dead = k.startswith('dead'); r, m = rows_of(g, dead=dead), mrows(M)
            F = [pic((lambda G: G if dead else outline(G))(frame(r, m, f, bend=bent(k))), pal) for f in range(8)]; w, h = F[0].size
            S = Image.new('RGBA', (w * 8, h), (58, 62, 48, 255) if sheet else (0, 0, 0, 0))
            for i, f in enumerate(F): S.paste(f, (i * w, 0), f)
            if sheet: S = S.resize((S.width * 3, S.height * 3), 0)
            S.save(os.path.join(d, k.replace('|', '_') + '.png'))
