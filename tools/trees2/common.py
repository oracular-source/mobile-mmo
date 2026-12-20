"""TREE1 (Art 2, Dec 19): shared kit for the new tree pictures. Trees are drawn here once as pixel pictures (palette grids),
exported to js/data/trees2.js and drawn by the game as pictures (owner, Dec 19: pictures, not code, where there's a choice).
Technique (from the research pass, kept to technique only): crowns are clusters of clumps, each clump made of small leaf puffs with
a scalloped edge, lit from the upper left on a 6-step ramp that shifts cooler in the shadows and warmer in the light; the dark
bottom of an upper clump sits against the lit top of the one in front, so the crown reads as bunches, not one ball. Dark gaps low in
the crown show limbs. Trunks flare into roots, bark has vertical streaks, a lit left edge and a moss side. One black outline on the
silhouette only (as every tree in the game has); never inside."""
import math, random
import numpy as np

OUT = '#0b0a0f'
# Palette slots shared by every tree picture (index 0 = see-through). Each kind fills its own leaf ramp into L0..L6.
SLOTS = ['.', 'o',  # 1 outline
         'a', 'b', 'c', 'd', 'e', 'f', 'g',  # 2..8 leaves: deepest .. rim
         'h', 'i', 'j', 'k', 'l',  # 9..13 trunk: deep, dark, base, lit, hi
         'm', 'n',  # 14,15 moss dark, moss lit
         'p', 'q', 'r', 's']  # 16..19 extra (birch bark, marks, pine bark)
IX = {c: i for i, c in enumerate(SLOTS)}
TRUNK = ['#1e1813', '#2c241d', '#3b3128', '#4f4234', '#66553f']
MOSS = ['#2c3a22', '#435630']

def hx(c):
    c = c.lstrip('#'); return tuple(int(c[i:i+2], 16) for i in (0, 2, 4))

class Pic:
    def __init__(s, w, h, ox, oy):
        s.w, s.h, s.ox, s.oy = w, h, ox, oy
        s.g = np.zeros((h, w), np.uint8)       # palette slot per pixel
        s.own = np.full((h, w), -1, np.int32)  # which clump owns a leaf pixel (-1 none)
        s.pal = {}
    def put(s, x, y, slot):
        x, y = int(round(x)), int(round(y))
        if 0 <= x < s.w and 0 <= y < s.h: s.g[y, x] = IX[slot] if isinstance(slot, str) else slot
    def get(s, x, y):
        return s.g[y, x] if 0 <= x < s.w and 0 <= y < s.h else 0
    def outline(s):
        m = s.g > 0; o = np.zeros_like(m)
        o[1:, :] |= m[:-1, :]; o[:-1, :] |= m[1:, :]; o[:, 1:] |= m[:, :-1]; o[:, :-1] |= m[:, 1:]
        s.g[o & ~m] = IX['o']
    def crop_box(s):
        ys, xs = np.nonzero(s.g); return xs.min(), ys.min(), xs.max(), ys.max()

def trunk(P, rnd, cx, base, top, w0, w1, lean=0.0, roots=2, moss=True, bark='brown'):
    """A tapering trunk from base (w0 wide) up to top (w1 wide), leaning, with a root flare, bark streaks and a moss side."""
    H = base - top
    cols = ['h', 'i', 'j', 'k', 'l'] if bark == 'brown' else ['p', 'q', 'r', 's', 's']
    for y in range(top, base + 1):
        f = (base - y) / max(1, H)          # 0 at the foot, 1 at the top
        w = w0 + (w1 - w0) * f
        fl = (roots * 1.9 * max(0.0, 1 - (base - y) / (roots * 2 + 2)) ** 2) if roots else 0   # flare at the foot
        x0 = cx + lean * (base - y) - w / 2 - fl
        x1 = cx + lean * (base - y) + w / 2 + fl
        xa, xb = int(math.floor(x0)), int(math.ceil(x1)) - 1
        for x in range(xa, xb + 1):
            t = (x - xa) / max(1, xb - xa)
            sl = 'k' if t < 0.22 else 'j' if t < 0.62 else 'i'
            if xb - xa >= 3 and t < 0.1 and f < 0.9: sl = 'l' if (y + x) % 5 else 'k'
            P.put(x, y, sl)
        # bark streaks: short dark dashes that wander up the trunk
        if xb - xa >= 3:
            for k in range(1, xb - xa):
                if rnd.random() < 0.10: P.put(xa + k, y, 'h' if (xa + k) > (xa + xb) / 2 else 'i')
        if moss and xb - xa >= 3 and f < 0.35 and rnd.random() < 0.55: P.put(xb - (1 if rnd.random() < 0.6 else 0), y, 'm' if rnd.random() < 0.6 else 'n')
    # roots: the foot swells smoothly (above) and a dark notch or two in the swell splits it into root buttresses
    if roots:
        for sd in (-1, 1):
            for k in range(roots):
                nx_ = cx + sd * (w0 / 2 + 0.5 + k * 1.7)
                for d in range(0, k + 2): P.put(nx_, base - d, 'h')

def limb(P, x0, y0, x1, y1, w, sl='i', hi='k'):
    n = int(max(abs(x1 - x0), abs(y1 - y0))) or 1
    for i in range(n + 1):
        t = i / n; ww = max(1, round(w * (1 - 0.5 * t)))
        x = x0 + (x1 - x0) * t; y = y0 + (y1 - y0) * t
        for k in range(ww): P.put(x - ww // 2 + k, y, hi if k == 0 and ww > 1 else sl)

def clump(P, rnd, cx, cy, rx, ry, idx, puff=3.2, light=(-0.62, -0.78), gl=None, holes=0.0, bias=0.0):
    """One leaf clump: an ellipse (rx, ry) filled with small round leaf puffs (so its edge is scalloped). Clumps are drawn
    back to front and paint over what's behind. Each puff takes one shade from where it sits on the clump (lit from the upper
    left, plus the crown's overall light gl = (gx, gy, gr)), then lights its own upper-left rim a step and darkens its
    lower-right rim a step: the crown reads as bunches of leaves with clear light and shadow, never noise."""
    lx, ly = light
    puffs = []
    n = max(5, int((rx * ry) / (puff * puff) * 2.2))
    for i in range(n):
        a = rnd.random() * 6.283; r = math.sqrt(rnd.random())
        puffs.append((cx + math.cos(a) * r * (rx - puff * 0.6), cy + math.sin(a) * r * (ry - puff * 0.6), puff * (0.8 + rnd.random() * 0.45)))
    m = max(7, int((rx + ry) * 1.1))
    for i in range(m):
        a = i / m * 6.283 + rnd.random() * 0.25
        puffs.append((cx + math.cos(a) * (rx - puff * 0.5), cy + math.sin(a) * (ry - puff * 0.5), puff * (0.65 + rnd.random() * 0.4)))
    puffs.sort(key=lambda p: p[1])
    def level(x, y):
        nx = (x - cx) / rx; ny = (y - cy) / ry
        lit = (nx * lx + ny * ly) * 0.95 + bias
        if gl:
            gx, gy, gr = gl; lit += (-(x - gx) * 0.45 - (y - gy) * 0.95) / gr * 0.85
        return lit
    xa, xb = int(cx - rx - puff * 1.6), int(cx + rx + puff * 1.6); ya, yb = int(cy - ry - puff * 1.6), int(cy + ry + puff * 1.6)
    for y in range(ya, yb + 1):
        for x in range(xa, xb + 1):
            if not (0 <= x < P.w and 0 <= y < P.h): continue
            best = None
            for (px, py, pr) in puffs:
                d = ((x - px) ** 2 + (y - py) ** 2) / (pr * pr)
                if d <= 1: best = (px, py, pr, d)   # the last (front-most) puff over it
            if not best: continue
            px, py, pr, d = best
            lit = level(px, py)
            L = 1 if lit < -0.9 else 2 if lit < -0.45 else 3 if lit < -0.05 else 4 if lit < 0.35 else 5 if lit < 0.72 else 6
            q = ((x - px) * lx + (y - py) * ly) / pr   # >0 = this pixel is on the puff's lit side
            if q > 0.45 and d > 0.25: L += 1
            elif q < -0.5 and d > 0.35: L -= 1
            L = max(0, min(6, L))
            P.put(x, y, 'abcdefg'[L]); P.own[y, x] = idx

def separate(P):
    """Contact shade: a leaf pixel of a clump just above/left of a nearer clump's edge gets one step darker, so clumps part."""
    g = P.g.copy(); own = P.own
    for y in range(1, P.h - 1):
        for x in range(1, P.w - 1):
            o = own[y, x]
            if o < 0: continue
            below = own[y + 1, x]
            if below > o and g[y, x] >= IX['b'] and g[y, x] <= IX['g']:
                P.g[y, x] = max(IX['a'], g[y, x] - 2)
    return P

def ragged(P, rnd, p=0.22):
    """Leafy edge: here and there a 1-2 px sprig of leaves sticks out of the crown's silhouette (top and sides), so the edge
    isn't a run of perfect circles."""
    g = P.g.copy(); lv = (g >= IX['a']) & (g <= IX['g'])
    for y in range(2, P.h - 2):
        for x in range(2, P.w - 2):
            if not lv[y, x]: continue
            for dx, dy in ((0, -1), (-1, 0), (1, 0)):
                if g[y + dy, x + dx] == 0 and rnd.random() < p:
                    v = g[y, x]; P.put(x + dx, y + dy, int(v)); P.own[y + dy, x + dx] = P.own[y, x]
                    if dy == -1 and rnd.random() < 0.3 and g[y - 2, x] == 0: P.put(x, y - 2, int(max(IX['a'], v - 1)))

def lone_specks(P):
    """Clean up: single stray pixels of a shade that differs from all 4 neighbours get the neighbours' shade (no noise)."""
    g = P.g.copy()
    for y in range(1, P.h - 1):
        for x in range(1, P.w - 1):
            v = g[y, x]
            if v < IX['a'] or v > IX['g']: continue
            nb = [g[y - 1, x], g[y + 1, x], g[y, x - 1], g[y, x + 1]]
            if all(n != v for n in nb) and all(IX['a'] <= n <= IX['g'] for n in nb):
                P.g[y, x] = max(set(nb), key=nb.count)

def rle(row):
    out = []; i = 0
    while i < len(row):
        j = i
        while j < len(row) and row[j] == row[i]: j += 1
        n = j - i; out.append((str(n) if n > 1 else '') + row[i]); i = j
    return ''.join(out)

def to_png(P, pal, scale=1, bg=None):
    from PIL import Image
    h, w = P.g.shape
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0) if bg is None else bg)
    px = im.load()
    for y in range(h):
        for x in range(w):
            v = P.g[y, x]
            if v: px[x, y] = hx(pal[SLOTS[v]]) + (255,)
    if scale > 1: im = im.resize((w * scale, h * scale), Image.NEAREST)
    return im

def full_pal(leaves, trunk=TRUNK, extra=None):
    pal = {'o': OUT}
    for k, c in zip('abcdefg', leaves): pal[k] = c
    for k, c in zip('hijkl', trunk): pal[k] = c
    pal['m'], pal['n'] = MOSS
    pal.update(extra or {})
    for k in 'pqrs': pal.setdefault(k, '#000000')
    return pal
