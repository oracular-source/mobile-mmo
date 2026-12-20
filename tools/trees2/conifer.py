"""TREE1 love pass (Art 2, Dec 19): the conifers of the woods (fir, spruce, pine, dead fir) as pixel pictures, three sizes,
four variants each, in the same box and style as leafy.py. Technique (from pixel-conifer references, technique only):
crowns are tiers of overlapping drooping boughs; each bough is a curved band of needles lit on its upper-left side and dark
on its underside, with needle tufts hanging off its lower edge and short spikes on its upper edge; upper tiers sit in front
of lower ones (seen from above), so the dark underside of each tier lands on the lit top of the one below and the tiers part.
Light from the upper left; ramps shift cooler in the shadows and warmer in the light; one black outline on the silhouette."""
import math, random, sys, os
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
from common import *
from leafy import W, H, OX, OY, BASE, CX

# Needle ramps (deepest .. rim). Fir keeps the old fir greens, spruce the dark blue-teal, pine the warmer olive green;
# the dead fir's few clinging needles are rust.
CON = {
 'fir':     ['#08110f', '#0e1a16', '#15261e', '#1d3427', '#284531', '#385a3d', '#4e7249'],
 'spruce':  ['#060e11', '#0a1619', '#102121', '#172d2b', '#203d39', '#2e5048', '#446654'],
 'pine':    ['#0b130e', '#121c13', '#1a2919', '#253921', '#324d2a', '#456535', '#5f7e44'],
 'deadfir': ['#160f0a', '#22160e', '#2f1d11', '#412714', '#55331a', '#6e4423', '#88592e'],
}
PINE_BARK = {'p': '#2e1b12', 'q': '#4e301f', 'r': '#74472d', 's': '#93603c'}     # the Scots pine's orange upper bark
DEAD_TRUNK = ['#1c1b19', '#2e2c28', '#46423b', '#625c52', '#80786b']               # bleached grey wood

LIGHT = (-0.6, -0.8)

def _lvl(lit):
    return 0 if lit < -1.35 else 1 if lit < -0.85 else 2 if lit < -0.35 else 3 if lit < 0.15 else 4 if lit < 0.6 else 5 if lit < 1.05 else 6

def bough(P, rnd, idx, x0, y0, x1, y1, lift, wa, wb, gl, bias=0.0, tuft=2.6, spike=0.35, hang=1.0):
    """One bough: a quadratic curve from its root (x0,y0) out to its tip (x1,y1), bowed up by `lift` so it arcs out and
    droops at the end. Needles: `wa` px on its lit (upper-left) side, `wb` px on its shadow side, both thinning to the tip;
    the shadow edge is cut into hanging tufts every `tuft` px, the lit edge into short spikes. Painted over what's behind."""
    cxp = x0 + (x1 - x0) * 0.45; cyp = y0 + (y1 - y0) * 0.15 - lift
    L = math.hypot(x1 - x0, y1 - y0) + lift
    N = max(8, int(L * 2.5))
    t = np.linspace(0, 1, N)
    bx = (1 - t) ** 2 * x0 + 2 * (1 - t) * t * cxp + t * t * x1
    by = (1 - t) ** 2 * y0 + 2 * (1 - t) * t * cyp + t * t * y1
    tx = np.gradient(bx); ty = np.gradient(by); tl = np.hypot(tx, ty) + 1e-6; tx /= tl; ty /= tl
    nx, ny = -ty, tx                                   # a normal; flip it so +n points to the shadow (away from the light)
    flip = (nx * LIGHT[0] + ny * LIGHT[1]) > 0
    nx = np.where(flip, -nx, nx); ny = np.where(flip, -ny, ny)
    arc = np.concatenate([[0], np.cumsum(np.hypot(np.diff(bx), np.diff(by)))])
    ph = rnd.random() * tuft
    m = max(wa, wb) + 2
    xa, xb = int(min(bx.min(), x1) - m), int(max(bx.max(), x1) + m) + 1
    ya, yb = int(by.min() - m), int(by.max() + m * hang) + 2
    xs = np.arange(max(0, xa), min(P.w, xb + 1)); ys = np.arange(max(0, ya), min(P.h, yb + 1))
    if len(xs) == 0 or len(ys) == 0: return
    X, Y = np.meshgrid(xs, ys)
    d = (X[..., None] - bx) ** 2 + (Y[..., None] - by) ** 2
    k = d.argmin(-1)
    ox = X - bx[k]; oy = Y - by[k]
    off = ox * nx[k] + oy * ny[k]                      # + = shadow side
    along = ox * tx[k] + oy * ty[k]
    tt = t[k]
    taper = (1 - tt) ** 0.6 * 0.85 + 0.15
    saw = ((arc[k] + ph) / tuft) % 1.0                 # 0..1 along each tuft
    tri = 1 - np.abs(saw - 0.5) * 2                    # 1 in the middle of a tuft, 0 between two
    lo = wb * taper * (0.35 + 0.95 * tri) * hang + 0.4
    hi = wa * taper * (1 - spike + spike * tri) + 0.4
    inside = (off <= lo) & (off >= -hi)
    inside &= ~((k == N - 1) & (along > 0.8))          # no blob past the tip
    inside &= ~((k == 0) & (along < -0.5))
    # shade: lit side light, shadow side dark, plus the crown's overall light (upper left of the tree) and the bough's bias
    s = np.where(off < 0, off / np.maximum(hi, 0.5), off / np.maximum(lo, 0.5))   # -1 lit rim .. +1 shadow rim
    gx, gy, gr = gl
    lit = -s * 1.25 + (-(X - gx) * 0.55 - (Y - gy) * 0.6) / gr + bias
    for (y, x), v, sv in zip(np.argwhere(inside), lit[inside], s[inside]):
        L_ = _lvl(v)
        if sv > 0.75: L_ = min(L_, 2)                  # the very underside is always deep
        if sv < -0.7 and L_ >= 3: L_ = min(6, L_ + 1)  # rim light on the upper edge
        X_, Y_ = xs[x], ys[y]
        P.put(X_, Y_, 'abcdefg'[max(0, min(6, L_))]); P.own[Y_, X_] = idx

def core(P, idx, cx, ytop, ybot, hw, slot='b'):
    """The dark mass inside a tier (behind its boughs), so there are no see-through holes except where we leave them."""
    for y in range(int(ytop), int(ybot) + 1):
        f = (y - ytop) / max(1, ybot - ytop)
        w = hw * f
        for x in range(int(round(cx - w)), int(round(cx + w)) + 1):
            P.put(x, y, slot); P.own[y, x] = idx

def stem(P, cx, ytop, ybot, w, lean=0.0, cols=('k', 'j', 'i')):
    for y in range(int(ytop), int(ybot) + 1):
        x0 = cx + lean * (ybot - y) - w / 2
        for i in range(max(1, int(round(w)))):
            P.put(x0 + i, y, cols[0] if i == 0 and w > 1 else cols[1] if i < w - 1 else cols[2])

def finish(P):
    lone_specks(P); P.outline()

def tiered(P, rnd, cx, top, bot, tiers, hwmax, gl, narrow=False, lean=0.0, v_=0):
    """A conifer crown of `tiers` tiers from `top` (the leader's tip) down to `bot`. Each tier: a dark core, then side
    boughs from the back out (longest first, alternating sides), then a couple of short front boughs hanging toward us.
    Drawn bottom tier first: upper tiers are nearer the eye, so their dark undersides fall over the tier below."""
    Ht = bot - top
    # tier tops spaced with a little randomness, tighter near the top
    ws = [0.55 + 0.45 * (i / max(1, tiers - 1)) for i in range(tiers)]
    tot = sum(ws); ys = []; acc = 0
    for w_ in ws:
        ys.append(top + 3 + (Ht - 3) * acc / tot); acc += w_
    ys = [y + (rnd.random() - 0.5) * 2 if i else y for i, y in enumerate(ys)]
    idx = 1000
    bots = []
    for i in reversed(range(tiers)):
        f = (i + 1) / tiers
        yt = ys[i]
        yb = ys[i + 1] + (3 if narrow else 4) if i + 1 < tiers else bot
        if i + 1 < tiers: yb += (ws[i] * 2)
        hw = hwmax * (0.22 + 0.78 * f ** (0.95 if narrow else 0.85)) * (0.9 + rnd.random() * 0.2)
        sh = (rnd.random() - 0.5) * (1.6 if i else 0) + lean * (bot - yt)   # tiers sit a px or two off the axis
        tcx = cx + sh
        th = yb - yt
        idx -= 40
        bots.append((tcx, yb, hw))
        core(P, idx, tcx, yt + 1, yb - th * 0.25, hw * 0.75)
        n = 2 + int(hw / (4.0 if narrow else 5.5))
        # side boughs: per side, from the back (higher, shorter, darker) to the front (lower, longer); each side of a
        # tier gets its own reach so the tiers aren't mirror images
        boughs = []
        for sd in (-1, 1):
            sk = 1 + (rnd.random() - 0.5) * (0.22 if narrow else 0.34)
            for j in range(n):
                g = j / max(1, n - 1)
                rl = hw * sk * ((0.35 + 0.65 * g) if narrow else (0.6 + 0.4 * g)) * (0.88 + rnd.random() * 0.22)
                ry = yt + 1 + th * (0.08 + 0.25 * g) + rnd.random()
                tipx = tcx + sd * rl
                drop = th * (0.55 + 0.45 * g) * (1.0 if narrow else 0.85) + rnd.random() * 1.5
                boughs.append((g + rnd.random() * 0.15, sd, ry, tipx, ry + drop, g))
        boughs.sort(key=lambda b: b[0])
        wa = (1.3 if narrow else 1.6) + hw * 0.04
        wb = (2.0 if narrow else 2.6) + hw * (0.10 if narrow else 0.14)
        for (_, sd, ry, tipx, tipy, g) in boughs:
            idx += 1
            if narrow and g > 0.6:   # spruce: the front boughs' needle tips poke out past the tier as stiff spikes
                for k in range(1, 3 + int(hw > 10)):
                    P.put(tipx + sd * k * 0.7, tipy + k * 0.8, 'c' if sd < 0 else 'b'); P.own[int(tipy + k * 0.8), int(round(tipx + sd * k * 0.7))] = idx
            lift = (th * (0.15 if narrow else 0.3)) * (0.6 + rnd.random() * 0.6)
            bough(P, rnd, idx, tcx, ry, tipx, tipy, lift, wa, wb * (0.85 + 0.3 * g), gl, bias=-0.35 + 0.4 * g,
                  tuft=2.2 if narrow else 2.8, spike=0.55 if narrow else 0.35)
        # front boughs: short, hanging toward us in the middle of the tier
        nf = 2 if hw < 9 else 3 if hw < 16 else 4
        for j in range(nf):
            idx += 1
            sd = -1 if (j + v_) % 2 == 0 else 1
            rl = hw * (0.3 + 0.3 * rnd.random())
            ry = yt + th * (0.3 + 0.25 * j / nf) + rnd.random()
            x0 = tcx + sd * rnd.random() * 1.5
            bough(P, rnd, idx, x0, ry, x0 + sd * rl, ry + th * (0.45 + 0.2 * rnd.random()),
                  th * 0.12, wa, wb * 0.85, gl, bias=0.15, tuft=2.4 if narrow else 2.8, spike=0.45)
    return bots[::-1]

def windows(P, rnd, bots, n, lean=0.0):
    """Dark gaps under the middle of a tier or two where the trunk shows through (big trees only)."""
    cand = bots[1:-1]
    rnd.shuffle(cand)
    for (tcx, yb, hw) in cand[:n]:
        y0 = int(yb) + 1; x0 = int(round(tcx)) + rnd.choice([-1, 0, 1])
        for y in range(y0, y0 + 2):
            for x in range(x0 - 1 - (y == y0), x0 + 2 + (y == y0)):
                if IX['a'] <= P.get(x, y) <= IX['g']: P.put(x, y, 'a')
        P.put(x0, y0, 'i'); P.put(x0, y0 + 1, 'i')

def leader(P, cx, top, n, gl_bias=0):
    """A thin top shoot: 1 px wide, a lit left pixel or two, standing above the first tier."""
    for k in range(n):
        P.put(cx, top + k, 'f' if k < n // 2 else 'e')
        if k >= n // 2: P.put(cx + 1, top + k, 'c')

def fir(size, v):
    """Fir: broad drooping tiers (4-6) of heavy boughs on a short trunk, the tips of each tier hanging down at the ends."""
    rnd = random.Random(5000 + size * 10 + v)
    P = Pic(W, H, OX, OY)
    Ht = [56, 76, 98][size] + rnd.randint(-3, 3)
    top = BASE - Ht
    tv = [5, 6, 8][size] + rnd.randint(0, 1)
    bot = BASE - tv
    hw = [16, 22, 29][size] * (0.9 + rnd.random() * 0.2)
    lean = (rnd.random() - 0.5) * 0.03
    tw = [2, 3, 4][size]
    trunk(P, rnd, CX, BASE, top + 10, tw, 1, roots=[1, 1, 2][size], moss=size > 0)
    gl = (CX - hw * 0.8, top + Ht * 0.25, hw * 2.2)
    tiers = [4, 5, 6][size] + (1 if v % 2 and size else 0)
    bots = tiered(P, rnd, CX, top + 2, bot, tiers, hw, gl, lean=lean, v_=v)
    windows(P, rnd, bots, size)
    leader(P, CX, top, 4 + size)
    finish(P)
    P.sh = [8, 12, 16][size]
    return P

def spruce(size, v):
    """Spruce: taller and much narrower than the fir, many short tiers of stiff downswept boughs with spiky tips, a
    dark blue-teal spire with a thin leader."""
    rnd = random.Random(6000 + size * 10 + v)
    P = Pic(W, H, OX, OY)
    Ht = [60, 82, 104][size] + rnd.randint(-3, 3)
    top = BASE - Ht
    tv = [4, 5, 6][size]
    bot = BASE - tv
    hw = [10, 12, 15][size] * (0.9 + rnd.random() * 0.2)
    lean = (rnd.random() - 0.5) * 0.025
    trunk(P, rnd, CX, BASE, top + 8, [2, 2, 3][size], 1, roots=1, moss=size == 2)
    gl = (CX - hw, top + Ht * 0.2, hw * 3.0)
    tiers = [5, 7, 8][size] + (v % 2)
    tiered(P, rnd, CX, top + 3, bot, tiers, hw, gl, narrow=True, lean=lean, v_=v)
    leader(P, CX, top, 5 + size)
    finish(P)
    P.sh = [6, 8, 10][size]
    return P

def pine(size, v):
    """Scots pine: a tall bare trunk, dark grey-brown at the foot turning orange up high (flaky bark), a few snapped
    branch stubs, and a ragged flat-topped crown in the top third: flat pads of needles, each a row of two or three
    small clumps, held out on crooked branches, the highest ones merging into a broad head; sometimes one low pad on a
    long branch below the crown."""
    rnd = random.Random(7000 + size * 10 + v)
    P = Pic(W, H, OX, OY)
    Ht = [58, 80, 100][size] + rnd.randint(-3, 3)
    top = BASE - Ht
    cb = top + int(Ht * [0.44, 0.38, 0.36][size])       # the crown's lowest pad
    tw = [3, 3, 4][size]
    lean = (rnd.random() - 0.5) * 0.12
    tx = lambda y: CX + lean * (BASE - y)
    split = BASE - int(Ht * 0.34)
    trunk(P, rnd, CX, BASE, split - 4, tw, tw - 0.6, lean=lean, roots=[1, 2, 2][size], moss=size > 0)
    for y in range(top + 6, split + 6):
        w = max(2 if size == 0 else 3, round(tw - 0.4 - (split - y) / Ht * 1.2))
        x0 = tx(y) - w / 2
        mix = (y - (split - 6)) / 12.0                     # 0 above the blend .. 1 below it
        for i in range(w):
            if y >= split - 6 and rnd.random() < mix: continue    # keep the lower bark here: the colour change is ragged
            c = 's' if i == 0 else 'r' if i < w - 1 else 'q'
            if w >= 3 and i == w - 1 and rnd.random() < 0.3: c = 'p'
            P.put(x0 + i, y, c)
        if rnd.random() < 0.14 and w >= 3 and y < split - 6: P.put(x0 + 1, y, 'q')   # flaky bark plates
    # old branch stubs on the bare stretch
    for i in range(2 + size):
        y = int(cb + 8 + (split - cb) * (i + rnd.random() * 0.6) / (2 + size))
        sd = -1 if (i + v) % 2 else 1
        x = tx(y) + (sd * (tw / 2 + 0.5) if sd > 0 else -tw / 2 - 0.5)
        for k in range(1 + rnd.randint(1, 2)):
            P.put(x + sd * k, y - k // 2, 'r' if y < split else 'j')
    wd = [13, 18, 22][size] * (0.9 + rnd.random() * 0.2)
    m = [3, 4, 5][size]
    pads = []
    s0 = 1 if v % 2 else -1
    for i in range(m):
        f = i / max(1, m - 1)
        py = cb - f * (cb - top - 9) + (rnd.random() - 0.5) * 2
        side = s0 if i % 2 == 0 else -s0
        reach = wd * (0.45 + rnd.random() * 0.3) * (1 - f * 0.4)
        pads.append((tx(py) + side * reach, py, wd * (0.36 + rnd.random() * 0.14), side))
    # the head: a broad, flat, ragged top
    pads.append((tx(top) + (rnd.random() - 0.5) * 4, top + 6, wd * 0.62, 0))
    pads.append((tx(top) - s0 * wd * 0.35, top + 8 + rnd.random() * 2, wd * 0.4, -s0))
    if size and v in (1, 2):   # one low pad on a long branch, below the crown
        py = cb + Ht * 0.12
        pads.append((tx(py) - s0 * wd * 0.55, py, wd * 0.3, -s0))
    for (px, py, rx, side) in pads:
        if side == 0: continue
        x0, y0 = tx(py + 5), py + 5
        mx = x0 + (px - x0) * 0.45
        limb(P, x0, y0, mx, py + 2.5, 2 if size else 1, 'q', 'r')
        limb(P, mx, py + 2.5, px, py + 1, 1, 'q', 'q')
    for y in range(top + 3, top + 8): P.put(tx(y), y, 'r'); P.put(tx(y) + 1, y, 'q')
    pads.sort(key=lambda p: -p[1])   # lower pads first: the higher ones sit in front, seen from above
    gl = (CX - wd * 0.6, top, wd * 1.6)
    pf = [1.6, 1.8, 2.0][size]
    idx = 100
    for (px, py, rx, side) in pads:
        # a pad: a flat row of 2-3 small clumps, the middle one highest, so its top is lumpy and its underside flat
        k = 2 if rx < 6 else 3
        subs = []
        for j in range(k):
            u = (j / (k - 1) - 0.5) * 2
            subs.append((px + u * rx * 0.55 + (rnd.random() - 0.5) * 2, py - (1 - abs(u)) * 1.5 + rnd.random(),
                         rx * (0.55 + rnd.random() * 0.15), max(2.2, rx * 0.3 + rnd.random())))
        subs.sort(key=lambda c: c[1])
        for (x, y, a_, b_) in subs:
            clump(P, rnd, x, y, a_, b_, idx, puff=pf, gl=gl, bias=-0.15); idx += 1
        # needle fringe: short dark tufts under the pad
        for x in range(int(px - rx * 0.85), int(px + rx * 0.85) + 1):
            col = [yy for yy in range(int(py - 8), int(py + 8)) if 0 <= yy < H and P.own[yy, x] >= idx - k]
            if col and rnd.random() < 0.5:
                yy = max(col) + 1
                if P.get(x, yy) == 0 or P.own[yy, x] < idx - k: P.put(x, yy, 'b'); P.own[yy, x] = idx - 1
    ragged(P, rnd, 0.2)
    separate(P)
    finish(P)
    P.sh = [8, 11, 14][size]
    return P

def deadfir(size, v):
    """Dead fir: a bleached grey pole, snapped at the top, with short broken twigs hanging down both sides (shorter up
    high), a few rusty tufts of needles still clinging, and a dark split or two in the wood."""
    rnd = random.Random(8000 + size * 10 + v)
    P = Pic(W, H, OX, OY)
    Ht = [50, 70, 90][size] + rnd.randint(-3, 3)
    top = BASE - Ht
    tw = [2, 3, 4][size]
    lean = (rnd.random() - 0.5) * 0.06
    tx = lambda y: CX + lean * (BASE - y)
    trunk(P, rnd, CX, BASE, top + 2, tw, max(1.5, tw - 1.5), lean=lean, roots=[1, 1, 2][size], moss=False)
    # snapped top: a jagged spike
    for k in range(3): P.put(tx(top) - 0.5 + (k % 2), top + k - 1, 'k' if k % 2 else 'l')
    # a dark split down the wood
    sx = rnd.choice([-0.3, 0.2])
    y0 = top + 10 + rnd.randint(0, 8)
    for y in range(y0, y0 + int(Ht * 0.3)):
        P.put(tx(y) + sx * tw, y, 'h')
    # twigs: snapped branches sloping down from the pole, alternating sides; longest about a third of the way down,
    # short near the top and only broken stubs low down (the lower ones fell long ago). Some are snapped short, some
    # carry a side spur; a few still hold a small rusty tuft of needles near the tip.
    y = top + 4
    i = 0
    while y < BASE - 8:
        f = (y - top) / Ht
        prof = min(1.0, f / 0.4) if f < 0.4 else max(0.15, 1 - (f - 0.4) / 0.45)
        L = int(1.5 + prof * [8, 10, 12][size] * (0.55 + rnd.random() * 0.6))
        if rnd.random() < 0.2: L = max(1, L // 3)          # snapped short
        sd = 1 if (i + v) % 2 else -1
        if rnd.random() < 0.15: sd = -sd
        x0 = tx(y) + sd * (tw / 2 - 0.5)
        drop = 0.45 + rnd.random() * 0.45 + f * 0.3
        for kx in range(1, L + 1):
            xx = x0 + sd * kx; yy = y + kx * drop
            P.put(xx, yy, 'k' if kx == 1 else 'j' if kx < L - 1 else 'i')
            if kx < L * 0.35 and size == 2 and L > 6: P.put(xx, yy - 1, 'k')   # a big twig's thick base has a lit top
        if L > 5 and rnd.random() < 0.55:   # a side spur, pointing up and out
            bx_ = x0 + sd * (L * 0.55); by_ = y + L * 0.55 * drop
            for kx in range(1, 3): P.put(bx_ + sd * kx, by_ - kx * 0.6, 'i')
        if L > 4 and rnd.random() < 0.16:   # a rusty tuft of dead needles hanging under the twig
            cxp = x0 + sd * L * 0.6; cyp = y + L * 0.6 * drop
            for kx in range(-1 - size // 2, 2 + size // 2):
                hgt = 1 + (rnd.random() < 0.6) + (size == 2 and abs(kx) < 1)
                for kk in range(1, hgt + 1):
                    P.put(cxp + sd * kx, cyp + kx * drop * sd + kk, 'e' if kk == 1 and kx <= 0 else 'c' if kk == 1 else 'b')
        y += rnd.choice([2, 3, 3, 4])
        i += 1
    finish(P)
    P.sh = [5, 7, 9][size]
    return P

KINDS = {'fir': fir, 'spruce': spruce, 'pine': pine, 'deadfir': deadfir}

def pal_for(kind):
    if kind == 'pine': return full_pal(CON['pine'], extra=PINE_BARK)
    if kind == 'deadfir': return full_pal(CON['deadfir'], trunk=DEAD_TRUNK)
    return full_pal(CON[kind])

def make_all():
    out = {}
    for k, f in KINDS.items():
        pal = pal_for(k)
        for size in range(3):
            for v in range(4):
                out[(k, size, v)] = (f(size, v), pal)
    return out

if __name__ == '__main__':
    from PIL import Image
    k = sys.argv[1] if len(sys.argv) > 1 else 'fir'
    pal = pal_for(k)
    sheet = Image.new('RGBA', (W * 4, H * 3), (46, 50, 38, 255))
    for size in range(3):
        for v in range(4):
            P = KINDS[k](size, v); sheet.alpha_composite(to_png(P, pal), (v * W, size * H))
    sheet.resize((sheet.width * 2, sheet.height * 2), Image.NEAREST).save('/home/claude/work/con_%s.png' % k)
    print('ok')
