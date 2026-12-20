"""TREE1: the leafy trees of the crossroads (oak, birch, poplar) as pixel pictures, three sizes, four variants each.
Box: 128 x 144, trunk tile's top-left at (56, 124); the trunk's foot is row 138 (as the game's trees: tile top + 14)."""
import math, random, sys, os
sys.path.insert(0, os.path.dirname(__file__))
from common import *

W, H, OX, OY = 128, 144, 56, 124
BASE, CX = OY + 14, OX + 8
# Leaf ramps (deepest .. rim): shadows lean blue-green, lights lean yellow-green; all dusk-dark like today's trees.
LEAF = {
 'oak':    ['#0f1812', '#172317', '#1f2e1c', '#2a3d24', '#3a502f', '#4f6a3c', '#6a8550'],
 'birch':  ['#121b13', '#1b2818', '#25361e', '#334a27', '#456033', '#5d7b42', '#7d9a58'],
 'poplar': ['#0c1611', '#132018', '#1a2b1f', '#243a28', '#324d33', '#456545', '#5d7e57'],
}
BIRCH_BARK = {'p': '#2a2620', 'q': '#9b968a', 'r': '#c9c3b4', 's': '#e6e1d4'}

def oak(size, v):
    """Round oak: a broad crown of big distinct clumps in three tiers (a top cap, a wide middle, a low front row that hangs
    past the trunk), on a thick trunk with roots, so it reads as an old broadleaf at a glance; a dark window or two with a limb."""
    rnd = random.Random(1000 + size * 10 + v)
    P = Pic(W, H, OX, OY)
    R = [17, 24, 31][size] + rnd.randint(0, 2)      # crown half-width
    tv = [12, 16, 20][size]                          # trunk showing under the crown
    cy = BASE - tv - int(R * 0.95)                   # crown centre
    tw = [3, 5, 7][size]
    lean = (rnd.random() - 0.5) * 0.08
    trunk(P, rnd, CX, BASE, cy + 4, tw, max(2, tw - 2), lean=lean, roots=[1, 2, 3][size])
    top = (CX + lean * (BASE - cy), cy + 6)
    for i in range(2 + size):
        a = -math.pi / 2 + (i - (1 + size) / 2) * 0.6 + (rnd.random() - 0.5) * 0.3
        L = R * (0.55 + rnd.random() * 0.3)
        limb(P, top[0], top[1] + 6, top[0] + math.cos(a) * L, top[1] + math.sin(a) * L * 0.8, max(1, tw - 2))
    gl = (CX - R * 0.5, cy - R * 0.75, R * 1.7)
    cl = []
    # clumps scattered over a lumpy dome (wider than tall), more of them near the rim so it bulges in bunches;
    # one or two stick out further (a heavy bough), so no two oaks share an outline
    n = [7, 10, 13][size]
    for i in range(n):
        a = rnd.random() * 6.283 if i else -1.9
        r = 0.35 + 0.55 * math.sqrt(rnd.random())
        x = CX + math.cos(a) * r * R * 0.78; y = cy + math.sin(a) * r * R * 0.6
        rr = R * (0.30 + rnd.random() * 0.16)
        cl.append((x, y, rr * 1.1, rr * 0.85))
    for k in range(1 + size // 2):
        a = (-0.35 if rnd.random() < 0.5 else -2.8) + (rnd.random() - 0.5) * 0.6
        cl.append((CX + math.cos(a) * R * 0.85, cy + math.sin(a) * R * 0.55 + R * 0.1, R * 0.3, R * 0.25))
    cl.append((CX, cy - R * 0.05, R * 0.62, R * 0.5))     # heart behind everything
    cl.sort(key=lambda c: c[1])
    pf = [2.1, 2.5, 2.8][size]
    for i, (x, y, rx, ry) in enumerate(cl):
        clump(P, rnd, x, y, rx, ry, i, puff=pf, gl=gl)
    ragged(P, rnd)
    separate(P)
    for k in range(size + 1):   # dark windows low in the crown, a limb across each
        wx = CX + (rnd.random() - 0.5) * R * 1.0; wy = cy + R * (0.18 + rnd.random() * 0.15)
        for y in range(int(wy) - 1, int(wy) + 2):
            for x in range(int(wx) - 2, int(wx) + 3):
                if P.own[y, x] >= 0 and not (abs(y - wy) > 1 and abs(x - wx) > 1): P.put(x, y, 'a')
        limb(P, wx - 2, wy + 1, wx + 2, wy - 1, 1, 'i', 'i')
    lone_specks(P); P.outline()
    P.sh = [9, 14, 18][size]
    return P

def birch(size, v):
    """Birch: slim white trunks with black marks (often two stems leaning apart), thin dark branches reaching up and out,
    and small loose leaf clumps strung along them with sky between: light and airy next to the heavy oaks."""
    rnd = random.Random(2000 + size * 10 + v)
    P = Pic(W, H, OX, OY)
    tall = [46, 62, 78][size] + rnd.randint(0, 5)
    stems = 2 if size > 0 and rnd.random() < 0.6 else 1
    tw = [2, 3, 3][size]
    stemsxy = []
    for s in range(stems):
        lean = (0.12 if s else -0.1) if stems == 2 else (rnd.random() - 0.5) * 0.1
        x = CX - 1 + ((1 if s else -1) if stems == 2 else 0)
        yt = BASE - tall + (7 if s else 0)
        for y in range(yt, BASE + 1):
            sx = round(x + lean * (BASE - y))
            for k in range(tw):
                c = 's' if k == 0 else 'r' if k < tw - 1 else 'q'
                P.put(sx + k, y, c)
            if rnd.random() < 0.14:
                for k in range(rnd.randint(1, tw)): P.put(sx + k, y, 'p')
        P.put(round(x - 1), BASE, 'q'); P.put(round(x + tw), BASE, 'q')
        stemsxy.append((x, lean, yt))
    # branches: from the upper two thirds of each stem, angled up and out, each ending in a run of small clumps
    tips = []
    for (x, lean, yt) in stemsxy:
        nb = [4, 6, 7][size]
        for i in range(nb):
            f = 0.05 + i / nb * 0.6
            y0 = yt + (BASE - yt) * f
            x0 = x + lean * (BASE - y0) + 1
            sd = 1 if i % 2 else -1
            L = (5 + f * 16) * [0.8, 1.0, 1.15][size]
            a = -math.pi / 2 + sd * (0.75 + rnd.random() * 0.55)
            x1, y1 = x0 + math.cos(a) * L, y0 + math.sin(a) * L * 0.7
            limb(P, x0, y0, x1, y1, 1, 'p', 'p')
            tips.append((x0, y0, x1, y1))
        tips.append((x + lean * (BASE - yt) + 1, yt + 6, x + lean * (BASE - yt) + 1, yt - 1))
    # leaves: many small clumps inside a loose oval crown over the stems, packed near the branches, with sky left between
    cl = []
    tops = [(x + lean * (BASE - yt) + 1, yt) for (x, lean, yt) in stemsxy]
    tx = sum(t[0] for t in tops) / len(tops); ty = min(t[1] for t in tops)
    ch = tall * 0.68; cw = [9, 13, 16][size] + (4 if stems == 2 else 0)
    ccy = ty + ch * 0.45
    n = [14, 22, 30][size]
    tries = 0
    while len(cl) < n and tries < 500:
        tries += 1
        x = tx + (rnd.random() * 2 - 1) * cw; y = ty - 2 + rnd.random() * ch
        e = ((x - tx) / cw) ** 2 + ((y - ccy) / (ch * 0.55)) ** 2
        if e > 1: continue
        # near a branch tip? (birches leaf out along their twigs)
        dmin = min(math.hypot(x - t[2], y - t[3]) for t in tips)
        if dmin > 7 and rnd.random() < 0.7: continue
        r = [2.6, 3.0, 3.4][size] + rnd.random() * 1.1
        cl.append((x, y, r * 1.1, r * 0.95))
    cl.sort(key=lambda c: c[1])
    gl = (CX - 8, BASE - tall, tall * 0.55)
    for i, (x, y, rx, ry) in enumerate(cl): clump(P, rnd, x, y, rx, ry, i, puff=[1.9, 2.1, 2.3][size], gl=gl)
    ragged(P, rnd, 0.12)
    # hanging tips: a few 1-2 px drops of leaves under clumps (birches droop)
    g = P.g.copy()
    for y in range(2, P.h - 3):
        for x in range(2, P.w - 2):
            if IX['a'] <= g[y, x] <= IX['g'] and g[y + 1, x] == 0 and rnd.random() < 0.18:
                P.put(x, y + 1, 'b'); P.put(x, y + 2, 'b') if rnd.random() < 0.4 and g[y + 2, x] == 0 else None
    separate(P); lone_specks(P); P.outline()
    P.sh = [5, 8, 11][size]
    return P

def poplar(size, v):
    """Poplar: a tall narrow flame of leaves on a short trunk, the one that breaks up a row of round crowns. Built from many
    small clumps scattered inside a flame-shaped outline (widest a third of the way up, a pointed top), lit down its left side."""
    rnd = random.Random(3000 + size * 10 + v)
    P = Pic(W, H, OX, OY)
    Ht = [54, 74, 96][size] + rnd.randint(0, 6)
    hw = [6, 8, 10][size]
    tv = [6, 8, 9][size]
    top = BASE - Ht; bot = BASE - tv
    lean = (rnd.random() - 0.5) * 0.06
    trunk(P, rnd, CX, BASE, bot - 6, [2, 3, 4][size], 2, roots=1, moss=False)
    def half(f):  # f = 0 top .. 1 bottom of the crown
        return hw * (0.25 + 0.75 * math.sin(min(1.0, f * 1.35) * 1.75)) * (1 - max(0, f - 0.85) * 2.2)
    cl = []
    n = [16, 26, 36][size]
    for i in range(n):
        f = rnd.random() ** 0.9
        y = top + 3 + f * (bot - top - 3)
        hwf = half(f)
        x = CX + lean * (BASE - y) + (rnd.random() * 2 - 1) * hwf * 0.6
        r = max(2.4, hwf * (0.45 + rnd.random() * 0.25))
        cl.append((x, y, r, r * 1.15))
    cl.append((CX + lean * (BASE - top), top + 4, 3, 4))
    cl.sort(key=lambda c: c[1])
    gl = (CX - hw, top + Ht * 0.25, hw * 3.2)
    for i, (x, y, rx, ry) in enumerate(cl): clump(P, rnd, x, y, rx, ry, i, puff=[1.9, 2.2, 2.5][size], gl=gl)
    ragged(P, rnd, 0.25); separate(P); lone_specks(P); P.outline()
    P.sh = [5, 7, 9][size]
    return P

KINDS = {'oak': oak, 'birch': birch, 'poplar': poplar}

def make_all():
    out = {}
    for k, f in KINDS.items():
        pal = full_pal(LEAF[k], extra=BIRCH_BARK if k == 'birch' else None)
        for size in range(3):
            for v in range(4):
                out[(k, size, v)] = (f(size, v), pal)
    return out

if __name__ == '__main__':
    from PIL import Image
    k = sys.argv[1] if len(sys.argv) > 1 else 'oak'
    pal = full_pal(LEAF[k], extra=BIRCH_BARK if k == 'birch' else None)
    sheet = Image.new('RGBA', (W * 4, H * 3), (40, 44, 34, 255))
    for size in range(3):
        for v in range(4):
            P = KINDS[k](size, v); sheet.alpha_composite(to_png(P, pal), (v * W, size * H))
    sheet.resize((sheet.width * 2, sheet.height * 2), Image.NEAREST).save('/home/claude/work/sheet_%s.png' % k)
    print('ok')
