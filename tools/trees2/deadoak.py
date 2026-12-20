"""TREE1 love pass (Art 2, Dec 19): the Sunken Graveyard's dead oaks as pixel pictures (dead oak, broken snag, old stump),
three sizes, four variants each, in the same box as leafy.py. The owner likes the old gnarled dead-oak prop ("old, dead looking
trees that are more like dead oaks"), so these keep its vibe: a thick short trunk with a root swell that splits low into heavy
crooked limbs, forking again and again into thin twisting branches and fine twigs, wider than tall; never a straight pole.
Technique (from pixel bare-tree references, technique only): branches are tapering strokes along a stick skeleton grown by
recursive forking (each fork thinner, 20-45 degrees apart, a small kink every few px so the wood looks gnarled); every stroke
is shaded as a little cylinder lit from the upper left (1-px lit edge on the upper-left side, dark lower-right side), the trunk
gets bark grooves; one black outline on the silhouette only, and the 1-px twigs are drawn after the outline, dark and delicate."""
import math, random, sys, os
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
from common import *
from leafy import W, H, OX, OY, BASE, CX

# Weathered dead wood, cooler and greyer than the living oaks: deep, dark, mid, lit, bleached.
DEAD = ['#171615', '#272421', '#3a3631', '#544e45', '#7a7366']
EXTRA = {'m': '#353d31', 'n': '#4c5644',            # grey-green lichen
         'p': '#4a2a17', 'q': '#7a4422',            # hanging dead leaves (rust)
         'r': '#0c0a0c', 's': '#9a917f'}            # hollow's depth, bleached broken wood
LX, LY = -0.6, -0.8                                  # towards the light (upper left)

class Tree:
    """Skeleton: wood strokes (x0,y0,x1,y1,r0,r1,tag) and twigs (1-px polylines), plus breaks, holes and leaves to stamp."""
    def __init__(s): s.wood = []; s.twigs = []; s.breaks = []; s.holes = []; s.leaves = []; s.lichen = []
    def pts(s):
        for (x0, y0, x1, y1, *_r) in s.wood: yield x0, y0; yield x1, y1
        for tw in s.twigs:
            for p in tw: yield p
    def xform(s, f):
        s.wood = [(*f(a, b), *f(c, d), r0, r1, t) for (a, b, c, d, r0, r1, t) in s.wood]
        s.twigs = [[f(*p) for p in tw] for tw in s.twigs]
        s.breaks = [(*f(x, y), a, r) for (x, y, a, r) in s.breaks]
        s.holes = [(*f(x, y), w, h) for (x, y, w, h) in s.holes]
        s.leaves = [f(*p) for p in s.leaves]

def twig(T, rnd, x, y, ang, L, fork=True):
    """A fine twig: a crooked 1-px line, sometimes splitting once near its end."""
    p = [(x, y)]; n = max(1, int(L / 2.2))
    for i in range(n):
        ang += (rnd.random() - 0.5) * 0.7
        ang = min(-0.15, max(-math.pi + 0.15, ang))
        x += math.cos(ang) * L / n; y += math.sin(ang) * L / n; p.append((x, y))
    T.twigs.append(p)
    if fork and L > 3.5 and rnd.random() < 0.55:
        k = rnd.randint(len(p) // 2, len(p) - 1)
        twig(T, rnd, p[k][0], p[k][1], ang + rnd.choice((-1, 1)) * (0.5 + rnd.random() * 0.4), L * 0.5, False)
    if rnd.random() < T.leafp: T.leaves.append(p[-1])

def limb(T, rnd, x, y, ang, L, w, depth, pull, snap=False):
    """One crooked limb from (x,y): kinks every few px, drawn toward its own heading `pull`, tapering from w to ~0.7w; at the
    end it forks into two (an oak's limbs keep splitting), with a side shoot or two along the way. Below ~1.2 px it ends in
    twigs. snap: the limb is broken off with a pale end instead."""
    w = max(T.wmin, w)
    if L < T.minL:
        for k in range(rnd.choice((2, 2, 3))):
            twig(T, rnd, x, y, ang + (k - 1) * (0.4 + rnd.random() * 0.3), T.twl * (0.6 + rnd.random() * 0.6))
        return
    steps = max(1, int(L / T.step)); w1 = w * 0.72
    shoot_at = {rnd.randint(1, steps) for _ in range(rnd.choice((0, 1, 1, 2)))} if steps > 2 and depth < 4 else set()
    for i in range(1, steps + 1):
        ang += (rnd.random() - 0.5) * T.kink + (pull - ang) * 0.18
        ang = min(0.25, max(-math.pi - 0.25, ang))
        nx = x + math.cos(ang) * L / steps; ny = y + math.sin(ang) * L / steps
        wa = w + (w1 - w) * (i - 1) / steps; wb = w + (w1 - w) * i / steps
        T.wood.append((x, y, nx, ny, wa / 2, wb / 2, depth))
        if i in shoot_at and not snap:
            sd = rnd.choice((-1, 1)); sa = ang + sd * (0.6 + rnd.random() * 0.4)
            sa = min(-0.1, max(-math.pi + 0.1, sa))
            limb(T, rnd, nx, ny, sa, L * (0.38 + rnd.random() * 0.2), wb * 0.5, depth + 1, sa - sd * 0.1)
        if T.lich and wb > 2.5 and rnd.random() < 0.18: T.lichen.append((nx, ny, wb / 2, ang))
        x, y = nx, ny
    if snap:
        T.breaks.append((x, y, ang, w1 / 2)); return
    # fork: two children, the stronger one carrying on near the old heading (asymmetric like a real oak)
    spread = 0.35 + rnd.random() * 0.45
    bias = (rnd.random() - 0.5) * 0.4
    sg = rnd.choice((-1, 1))
    kids = [(ang - sg * spread * 0.45 + bias, 0.78, 0.8), (ang + sg * spread * 0.8 + bias, 0.66, 0.64)]
    if depth < 2 and rnd.random() < 0.3: kids.append((ang + (rnd.random() - 0.5) * 0.3, 0.5, 0.45))
    for a, lf, wf in kids:
        a = min(-0.08, max(-math.pi + 0.08, a))
        out = 1 if a > -math.pi / 2 else -1
        limb(T, rnd, x, y, a, L * lf * (0.85 + rnd.random() * 0.3), w1 * wf, depth + 1, a + out * T.outward)

def roots(T, rnd, cx, base, w, n):
    """Root swell: the foot flares, and short thick buttresses bulge out sideways and curve down into the ground."""
    T.wood.append((cx, base - w * 1.4, cx, base - 0.5, w * 0.5, w * 0.68, -1))
    for sd in (-1, 1):
        for k in range(n):
            x0 = cx + sd * w * (0.2 + 0.1 * k); y0 = base - w * (0.9 - 0.3 * k)
            xm = cx + sd * w * (0.62 + 0.25 * k + rnd.random() * 0.15); ym = base - w * (0.32 - 0.1 * k)
            x1 = xm + sd * (1.5 + rnd.random() * 1.5 + k); y1 = base + 0.6
            T.wood.append((x0, y0, xm, ym, w * (0.34 - 0.06 * k), w * (0.2 - 0.04 * k), -1))
            T.wood.append((xm, ym, x1, y1, w * (0.2 - 0.04 * k), 0.7, -1))

def render(T, size_trunk):
    P = Pic(W, H, OX, OY)
    # thin first, thick last: a parent paints cleanly over the start of its children
    order = sorted(T.wood, key=lambda s: max(s[4], s[5]))
    for (x0, y0, x1, y1, r0, r1, tag) in order:
        rm = max(r0, r1)
        xa, xb = int(math.floor(min(x0, x1) - rm - 1)), int(math.ceil(max(x0, x1) + rm + 1))
        ya, yb = int(math.floor(min(y0, y1) - rm - 1)), int(math.ceil(max(y0, y1) + rm + 1))
        xs = np.arange(max(0, xa), min(W, xb + 1)); ys = np.arange(max(0, ya), min(H, yb + 1))
        if not len(xs) or not len(ys): continue
        X, Y = np.meshgrid(xs, ys)
        dx, dy = x1 - x0, y1 - y0; L2 = dx * dx + dy * dy or 1e-6
        t = np.clip(((X - x0) * dx + (Y - y0) * dy) / L2, 0, 1)
        Cx = x0 + dx * t; Cy = y0 + dy * t
        r = r0 + (r1 - r0) * t
        ox, oy = X - Cx, Y - Cy
        inside = ox * ox + oy * oy <= (r + 0.08) ** 2 + 0.15
        ln = math.hypot(dx, dy) or 1e-6
        nx, ny = -dy / ln, dx / ln
        if nx * LX + ny * LY < 0: nx, ny = -nx, -ny          # n points to the light
        s = ox * nx + oy * ny                                 # px towards the light from the centre line
        g = np.full(X.shape, IX['j'], np.uint8)
        g[s < 0.05] = IX['i']
        g[s <= -(r - 1.05)] = IX['h'] if rm >= 1.4 else IX['i']
        g[s >= r - 0.95] = IX['k']
        if rm >= 3: g[(s >= r - 0.75) & ((Y + X // 3) % 7 < 3)] = IX['l']   # bleached glints on the trunk's lit edge
        if rm < 1.4: g[s >= -0.2] = IX['j'] if rm < 0.9 else g[s >= -0.2]
        sub = P.g[ys[0]:ys[-1] + 1, xs[0]:xs[-1] + 1]
        sub[inside] = g[inside]
    return P

def grooves(P, T, rnd, ybot, ytop, x_of, w_of):
    """Bark grooves: a few long wavy dark lines up the trunk (not speckles), on the middle and shadow side."""
    for lane in (-0.05, 0.3, -0.35):
        ph = rnd.random() * 6; y = ybot - 2
        while y > ytop + 2:
            run = rnd.randint(3, 7)
            for k in range(run):
                yy = y - k; w = w_of(yy)
                if w < 4: continue
                x = x_of(yy) + lane * w + math.sin((yy + ph) * 0.5) * 0.6
                xi, yi = int(round(x)), int(round(yy))
                if P.get(xi, yi) in (IX['j'], IX['i'], IX['k']):
                    P.put(xi, yi, 'h' if lane > 0 else 'i')
            y -= run + rnd.randint(2, 5)

def finish(P, T, rnd):
    # breaks (owner, Dec 19 23:21: some "look like they were cut clean off instead of snapping"): a snapped limb ends in
    # splinters of uneven length across its width, pale broken wood at the tips and a dark crack between, never a flat cut
    for (x, y, a, r) in T.breaks:
        ca, sa = math.cos(a), math.sin(a); R = max(1, int(round(r)))
        for k in range(-R, R + 1):
            ln = rnd.choice((0, 1, 1, 2, 3)) if abs(k) < R else rnd.choice((0, 1))
            if k == 0 or rnd.random() < 0.25: ln += 1                  # the longest spikes near the middle
            for d in range(ln + 1):
                bx, by = x + ca * d - sa * k * 0.9, y + sa * d + ca * k * 0.9
                P.put(bx, by, 's' if d == ln else ('l' if (k + d) % 2 else 'k'))
            if ln >= 2 and rnd.random() < 0.5: P.put(x + ca * (ln - 1) - sa * k * 0.9 + sa, y + sa * (ln - 1) + ca * k * 0.9 - ca, 'h')  # a crack
    # hollows / knot holes: a dark opening with a deep core and a lit lower lip
    for (x, y, w, h) in T.holes:
        for yy in range(int(y - h), int(y + h) + 1):
            for xx in range(int(x - w), int(x + w) + 1):
                e = ((xx - x) / (w + 0.3)) ** 2 + ((yy - y) / (h + 0.3)) ** 2
                if e <= 1 and P.get(xx, yy): P.put(xx, yy, 'r' if e < 0.45 else 'o')
        P.put(x, y + h + 1, 'k'); P.put(x - 1, y + h + 1, 'k') if w > 1 else None
        P.put(x + w + 1, y, 'h'); P.put(x - w - 1, y - 1, 'k')
    # lichen on the top of the heavy limbs
    for (x, y, r, a) in T.lichen:
        ca, sa = math.cos(a), math.sin(a)
        nx, ny = -sa, ca
        if nx * LX + ny * LY < 0: nx, ny = -nx, -ny
        for k in range(rnd.randint(2, 3)):
            px, py = x - ca * k + nx * (r - 0.6), y - sa * k + ny * (r - 0.6)
            if P.get(int(round(px)), int(round(py))) > 1: P.put(px, py, 'n' if k == 0 else 'm')
    P.outline()
    # twigs after the outline: delicate 1-px dark lines, the first pixel a touch lighter where it leaves the wood
    for tw in T.twigs:
        for i in range(len(tw) - 1):
            (x0, y0), (x1, y1) = tw[i], tw[i + 1]
            n = int(max(abs(x1 - x0), abs(y1 - y0))) or 1
            for j in range(n + 1):
                x, y = x0 + (x1 - x0) * j / n, y0 + (y1 - y0) * j / n
                cur = P.get(int(round(x)), int(round(y)))
                if cur in (0, IX['o']): P.put(x, y, 'i' if i == 0 else 'h')
    # dead leaves: a single rusty pixel hanging below a twig tip, now and then a pair
    for (x, y) in T.leaves:
        P.put(x, y + 1, 'q');
        if rnd.random() < 0.4: P.put(x + 1, y + 2, 'p')
    return P

def fit(T, height, spread, cx, base):
    """Scale the skeleton to the wanted height (base to the highest twig) and spread, keeping the trunk's foot in place
    and the whole tree inside the box."""
    ps = list(T.pts()); ys = [p[1] for p in ps]; xs = [p[0] for p in ps]
    h = base - min(ys); sy = height / h
    lo, hi = min(xs), max(xs)
    sx = sy
    if spread:
        sp = (hi - lo) * sx
        if sp > spread * 1.08: sx *= spread * 1.08 / sp
        if sp < spread * 0.92: sx *= spread * 0.92 / sp
    m = max(cx - lo, hi - cx) * sx
    if m > 61: sx *= 61 / m
    T.xform(lambda x, y: (cx + (x - cx) * sx, base - (base - y) * sy))

def deadoak(size, v):
    """Gnarled dead oak: a thick short trunk with a root swell splits low into two or three heavy crooked limbs that fork again
    and again out to fine twigs, wider than tall. Variants: 0 leans left with its heavy limb left, 1 heavy limb right,
    2 has one big limb snapped off, 3 has a split trunk (two leaders from just above the roots)."""
    rnd = random.Random(9000 + size * 10 + v)
    T = Tree(); T.step = 3.0; T.kink = 0.55; T.wmin = 1.25; T.minL = [5, 6, 7][size]; T.outward = 0.22; T.twl = [3.0, 3.6, 4.2][size]; T.leafp = [0.008, 0.012, 0.015][size]; T.lich = size > 0
    Ht = [50, 72, 95][size] + rnd.randint(-2, 2)
    spread = [Ht * 1.0, Ht * (1.0 + 0.25 * rnd.random()), Ht * (1.05 + 0.25 * rnd.random())][size]
    if v >= 4:   # owner (Dec 19 23:13): the extra ones branch their own way, not the same trees: twistier, reaching wider and lower
        T.kink = 0.8; T.outward = 0.34; T.step = 2.6; spread *= 1.12; Ht -= 4 * (v % 2)
    tw = [5.0, 7.0, 9.0][size]
    # Dec 19 (owner: "a couple more trees for the graveyard", not all with holes): 8 variants; 4-7 reuse 0-3's build mirrored
    # (heavy limb and lean to the other side) on their own seed, and only 3 of 8 have a hollow.
    b = v % 4; mir = -1 if v >= 4 else 1
    side = (-1 if b in (0, 2) else 1) * mir
    lean = [-0.18, 0.1, 0.05, -0.06][b] * mir
    # the trunk: short and stout, slightly crooked; it splits at about a third of the height
    split = Ht * (0.3 + rnd.random() * 0.06) * (0.75 if b == 3 else 1)
    x, y = CX, BASE; ang = -math.pi / 2 + lean; n = max(2, int(split / 3))
    for i in range(n):
        ang += (rnd.random() - 0.5) * 0.18 + (-math.pi / 2 + lean - ang) * 0.3
        nx, ny = x + math.cos(ang) * split / n, y + math.sin(ang) * split / n
        T.wood.append((x, y, nx, ny, tw / 2 * (1 - 0.12 * i / n), tw / 2 * (1 - 0.12 * (i + 1) / n), 0))
        x, y = nx, ny
    roots(T, rnd, CX, BASE, tw, 2 if size else 1)
    # a hollow low on the trunk, or a knot hole a little higher
    hy = BASE - split * (0.35 + rnd.random() * 0.25)
    if v in (0, 3, 6): T.holes.append((CX + lean * (BASE - hy) * 1.0 + (rnd.random() - 0.3) * tw * 0.25, hy, [0.6, 1, 1][size], [1, 1.5, 2][size]))
    L = Ht * 0.3
    w = tw * 0.82
    if b == 3:   # split trunk: two leaders rise from low down, each forking into its own crown
        for sd, wf in ((-1, 0.72), (1, 0.66)):
            a = -math.pi / 2 + sd * (0.32 + rnd.random() * 0.12)
            limb(T, rnd, x, y, a, L * 1.05, w * wf * 1.15, 1, a + sd * 0.28)
    else:
        # heavy limbs: the big one sweeps out to `side`, low and nearly level; another rises the other way; a third goes up
        heavy = -math.pi / 2 + side * (0.95 + rnd.random() * 0.2)
        other = -math.pi / 2 - side * (0.55 + rnd.random() * 0.25)
        up = -math.pi / 2 + (rnd.random() - 0.5) * 0.4
        limb(T, rnd, x, y, heavy, L * 1.0, w * 0.9, 1, heavy + side * 0.12)
        limb(T, rnd, x, y, other, L * (0.55 if b == 2 else 0.85), w * 0.75, 1, other - side * 0.05, snap=(b == 2))
        # (b == 2: the snapped limb stands alone; a limb growing up out of the break read as a second tree, owner Dec 19 23:21)
        limb(T, rnd, x, y, up, L * 0.75, w * 0.6, 1, up)
    # a broken-off stub of an old limb low on the trunk (bigger trees)
    if size > 0:
        sy_ = BASE - split * (0.55 + rnd.random() * 0.2); sd = -side
        a = -math.pi / 2 + sd * 1.2
        sx_ = CX + lean * (BASE - sy_)
        limb(T, rnd, sx_, sy_, a, [0, 4, 6][size], tw * 0.38, 2, a, snap=True)
    fit(T, Ht, spread if size else Ht * 0.95, CX, BASE)
    P = render(T, tw)
    grooves(P, T, rnd, BASE - 2, BASE - split, lambda yy: CX + lean * (BASE - yy) * 0.8, lambda yy: tw)
    finish(P, T, rnd)
    P.sh = [10, 15, 20][size]
    return P

def deadsnag(size, v):
    """Broken snag: a dead oak trunk snapped off high, a jagged pale break on top, two or three heavy limbs broken off short
    (pale ends), one still carrying a few twigs; a hollow in its side."""
    rnd = random.Random(9500 + size * 10 + v)
    T = Tree(); T.step = 3.0; T.kink = 0.45; T.wmin = 1.25; T.minL = 4; T.outward = 0.15; T.twl = [2.6, 3.0, 3.4][size]; T.leafp = 0.0; T.lich = size > 0
    Ht = [30, 42, 55][size] + rnd.randint(-1, 1)
    tw = [5.0, 7.0, 8.0][size]
    lean = [-0.08, 0.1, 0.03, -0.14][v]
    x, y = CX, BASE; ang = -math.pi / 2 + lean; n = max(3, int(Ht / 4)); top_w = tw * 0.72
    for i in range(n):
        ang += (rnd.random() - 0.5) * 0.14 + (-math.pi / 2 + lean - ang) * 0.3
        nx, ny = x + math.cos(ang) * Ht / n, y + math.sin(ang) * Ht / n
        T.wood.append((x, y, nx, ny, tw / 2 * (1 - 0.28 * i / n), tw / 2 * (1 - 0.28 * (i + 1) / n), 0))
        x, y = nx, ny
    top = (x, y)
    roots(T, rnd, CX, BASE, tw, 2 if size else 1)
    nl = 2 + (v % 2 or size == 2)
    sides = [-1, 1, -1] if v % 2 == 0 else [1, -1, 1]
    for i in range(nl):
        f = 0.45 + i * 0.17 + rnd.random() * 0.08
        ly = BASE - Ht * f; lx = CX + lean * (BASE - ly)
        sd = sides[i]; a = -math.pi / 2 + sd * (0.7 + rnd.random() * 0.4)
        Ln = Ht * (0.18 + rnd.random() * 0.1)
        keep = (i == 0 and size > 0)
        if keep: a = -math.pi / 2 + sd * (1.05 + rnd.random() * 0.2)
        limb(T, rnd, lx, ly, a, Ln * (0.8 if keep else 1), tw * (0.5 - 0.06 * i), 2, a + sd * 0.1, snap=not keep)
    T.holes.append((CX + lean * Ht * 0.3, BASE - Ht * 0.32, [0.6, 1, 1][size], [1, 1.5, 2][size]))
    P = render(T, tw)
    grooves(P, T, rnd, BASE - 2, top[1] + 2, lambda yy: CX + lean * (BASE - yy), lambda yy: tw * (1 - 0.28 * (BASE - yy) / Ht))
    # the jagged break on top: pale torn wood, longer splinters on the lit side
    r = top_w / 2; tx, ty = top
    for k in range(-int(r), int(r) + 1):
        hgt = [2, 4, 1, 3, 5, 2, 3, 1, 4][(k + v * 3) % 9] * (0.6 + 0.2 * size)
        for j in range(int(hgt) + 1):
            P.put(tx + k, ty - j, 'h' if k > r * 0.4 else 'j' if j < hgt - 1 else 's')
        P.put(tx + k, ty + 1, 's' if k < 0 else 'l')
    finish(P, T, rnd)
    P.sh = [6, 8, 10][size]
    return P

def deadstump(size, v):
    """Old stump: a wide low cylinder with roots spreading into the ground, a jagged rotten top showing pale wood (seen from
    above at 3/4, so its top is an oval), lit on the left, lichen on the shadow side."""
    rnd = random.Random(9800 + size * 10 + v)
    T = Tree(); roots(T, rnd, CX, BASE, ([6, 8, 10][size] + (v % 2)) * 1.5, 2); T.wood = T.wood[1:]; T.xform(lambda x, y: (x, BASE - (BASE - y) * 0.4))
    P = render(T, 0)
    Ht = [12, 16, 20][size]; hw = [6, 8, 10][size] + (v % 2)
    ry = max(2, hw // 3)                                    # the top oval's half-height
    jag = [rnd.choice((0, 1, 2, 3, 4)) for _ in range(2 * hw + 3)]
    for i in range(1, len(jag) - 1): jag[i] = (jag[i - 1] + jag[i] * 2 + jag[i + 1]) // 4 + (2 if rnd.random() < 0.2 else 0)
    ytop = BASE - Ht + ry + 2
    for x in range(-hw, hw + 1):
        e = math.sqrt(max(0, 1 - (x / (hw + 0.5)) ** 2))
        yb = BASE + e * 1.2
        yt = ytop - e * ry - jag[x + hw]                  # back rim higher; jagged top
        t = (x + hw) / (2 * hw)
        for y in range(int(round(yt)), int(round(yb)) + 1):
            sl = 'k' if t < 0.12 else 'j' if t < 0.45 else 'i' if t < 0.8 else 'h'
            P.put(CX + x, y, sl)
        # the front edge of the top face (oval) and the pale wood inside it
        yf = ytop + e * ry
        for y in range(int(round(ytop - e * ry)), int(round(yf)) + 1):
            if y > yt:
                inner = ((x / (hw - 1.5 + 1e-6)) ** 2 + ((y - ytop) / max(1, ry - 1)) ** 2) if hw > 2 else 2
                crack = abs(y - ytop - x * 0.25) < 0.5 and abs(x) < hw * 0.5
                P.put(CX + x, y, 'h' if crack else 'k' if inner >= 0.85 else 's' if (x < 0 and y <= ytop) else 'l')
        P.put(CX + x, int(round(yf)) + 1, 'i' if t > 0.3 else 'k')
    # bark grooves down the side
    for gx in range(-hw + 3, hw - 1, 4):
        gx += rnd.randint(-1, 0); y0 = int(ytop + ry + 2 + rnd.randint(0, 2)); y1 = BASE - rnd.randint(1, 3)
        for y in range(y0, y1): P.put(CX + gx + (1 if (y - y0) > (y1 - y0) // 2 else 0), y, 'h')
    # lichen on the shadow side
    for y in range(BASE - Ht // 2, BASE - 1):
        if rnd.random() < 0.5: P.put(CX + hw - 1 - (y % 2), y, 'm' if y % 3 else 'n')
    P.outline()
    P.sh = [8, 10, 12][size]
    return P

KINDS = {'deadoak': deadoak, 'deadsnag': deadsnag, 'deadstump': deadstump}

def pal_for(kind):
    return full_pal(['#000000'] * 7, trunk=DEAD, extra=EXTRA)

def make_all():
    out = {}
    for k, f in KINDS.items():
        pal = pal_for(k)
        for size in range(3):
            for v in range(8 if k == 'deadoak' else 4):
                out[(k, size, v)] = (f(size, v), pal)
    return out

def sheet(path='/home/claude/work/do_final.png', scale=3):
    """All three kinds at size 2 (variants 0-3), then dead oak at sizes 1 and 0; a 1x strip on the right side."""
    from PIL import Image
    rows = [[('deadoak', 2, v) for v in range(4)], [('deadsnag', 2, v) for v in range(4)] + [('deadstump', 2, v) for v in range(4)],
            [('deadoak', 1, v) for v in range(4)] + [('deadoak', 0, v) for v in range(4)]]
    pal = pal_for('deadoak')
    cw = W
    im = Image.new('RGBA', (cw * 8, H * 3), (46, 50, 38, 255))
    for r, row in enumerate(rows):
        for c, (k, s, v) in enumerate(row):
            P = KINDS[k](s, v); im.alpha_composite(to_png(P, pal), (c * cw, r * H))
    big = im.resize((im.width * scale, im.height * scale), Image.NEAREST)
    big.save(path)
    im.save(path.replace('.png', '_1x.png'))
    return path

if __name__ == '__main__':
    import time; t = time.time(); make_all(); print('make_all %.1fs' % (time.time() - t))
    print(sheet(*(sys.argv[1:2] or [])))


# ---- The two big one-off dead trees (owner, Dec 19 23:37: "the big oak definitely needs to be changed ... make sure all the
# trees get changed"): the graveyard's old dead oak by the crypt (obj dead_oak) and Wolfwood's dead giant (obj giant_tree).
# Same method as the dead oaks, drawn bigger in their own boxes. Box size and anchor are set while each is drawn.
BIG = {  # kind: (box w, box h, ox, oy, height, spread, trunk width, seed, owl-friendly low limb)
    'deadoakbig': (176, 156, 80, 136, 118, 150, 13.0, 9701),
    'deadgiant':  (224, 200, 80, 184, 170, 190, 22.0, 9711),
}

def big(kind):
    global W, H, OX, OY, BASE, CX
    keep = (W, H, OX, OY, BASE, CX)
    bw, bh, ox, oy, Ht, spread, tw, seed = BIG[kind]
    W, H, OX, OY = bw, bh, ox, oy; BASE = oy + 14
    CX = ox + (32 if kind == 'deadgiant' else 10)   # the prop's own trunk centre, where its shadow is drawn (x+32 / x+18)
    try:
        rnd = random.Random(seed)
        T = Tree(); T.step = 3.4; T.kink = 0.5; T.wmin = 1.25; T.minL = 9; T.outward = 0.2; T.twl = 5.0; T.leafp = 0.01; T.lich = True
        side = -1; lean = -0.04
        split = Ht * 0.3
        x, y = CX, BASE; ang = -math.pi / 2 + lean; n = max(3, int(split / 3))
        for i in range(n):
            ang += (rnd.random() - 0.5) * 0.14 + (-math.pi / 2 + lean - ang) * 0.3
            nx, ny = x + math.cos(ang) * split / n, y + math.sin(ang) * split / n
            T.wood.append((x, y, nx, ny, tw / 2 * (1 - 0.14 * i / n), tw / 2 * (1 - 0.14 * (i + 1) / n), 0))
            x, y = nx, ny
        roots(T, rnd, CX, BASE, tw, 3)
        T.holes.append((CX - tw * 0.1, BASE - split * 0.45, 1.4, 2.6))      # one big hollow at the foot of the trunk
        L = Ht * 0.32; w = tw * 0.8
        heavy = -math.pi / 2 + side * 1.05; other = -math.pi / 2 - side * 0.7; up = -math.pi / 2 + 0.12
        limb(T, rnd, x, y, heavy, L * 1.05, w * 0.85, 1, heavy + side * 0.1)
        limb(T, rnd, x, y, other, L * 0.95, w * 0.78, 1, other - side * 0.06)
        limb(T, rnd, x, y, up, L * 0.85, w * 0.62, 1, up)
        limb(T, rnd, x - side * 2, y + split * 0.2, other + 0.5, L * 0.5, w * 0.4, 2, other + 0.4, snap=True)  # an old broken bough
        fit(T, Ht, spread, CX, BASE)
        P = render(T, tw)
        grooves(P, T, rnd, BASE - 2, BASE - split, lambda yy: CX + lean * (BASE - yy) * 0.8, lambda yy: tw)
        finish(P, T, rnd)
        P.sh = int(spread * 0.22)
        if kind == 'deadgiant':   # the giant is pale, sun-bleached (as before): lift the bark ramp a step
            pass
        return P
    finally:
        W, H, OX, OY, BASE, CX = keep

def make_big():
    out = {}
    for k in BIG:
        pal = pal_for('deadoak')
        if k == 'deadgiant':
            pal = dict(pal); pal.update({'h': '#2a2724', 'i': '#45403a', 'j': '#625b51', 'k': '#857c6f', 'l': '#a69c8c'})
        out[(k, 0, 0)] = (big(k), pal)
    return out
