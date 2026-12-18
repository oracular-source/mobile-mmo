"""Brother Malrec, redesign take B "the high priest" (Art, owner Dec 18 00:27: "another pass at Malrec ... free reign ... a couple different
drafts"). DRAFT ONLY, not in the game (another chat owns js/malrec.js).
IDEA: the grandest figure of the chapel cult, a towering processional silhouette. A tall mitre-hood of three stacked gold-edged plates with a
little living flame on top (the deacon wears one plate; he wears three), a high stiff red collar fanning up behind the hood to frame the eye,
a heavy soot cope spread like a bell with wide gold-embroidered front bands and hem, the red under-robe showing down the front, and a long gold
chain to the cult's sigil (a gold almond eye: his demon's own eye, no real-world symbol). Still a hollow robe: sleeves, no hands, no staff.
His two fires circle him like censers of living flame he conducts with his sleeves; candles float above dripping wax that hangs in the air.
At half health the cope splits open down the back (an ember-lit rift rises behind the collar, the cope halves flare) and the second pair of
sleeves unfolds out of it; two candle flames drop down and join the ring.
TECHNIQUE (looked at pixel priest / cult-leader boss sprites on itch.io and OpenGameArt; technique only, design is ours):
 1. Grand figures read by one big simple mass: a bell/triangle body under a tall narrow head piece. Detail lives only on the bands (gold
    orphreys, hem, collar edge); the big cloth fields stay flat with one or two fold lines, so the 1x squint still shows the shape.
 2. Gold trim in two tones only: the bright tone on the side facing the light, the darker tone on the shadow side, dots spaced every 3 px
    for "embroidery" instead of noisy patterns.
 3. Symmetry by building one half and mirroring the numbers (one width table per row), then breaking it only with light and motion.
 Light: the room is dark; colours dim away from the fire and warm up in two steps near it (stepped, no blending, no dithering).
  python3 tools/malrec_take_b.py <out folder>"""
import math, os, sys
from PIL import Image

PAL = {'k': '#0b0a0f', 'h': '#0e0a0c', 'B': '#2a1d22', 'b': '#160e12', 'L': '#43303a', 'R': '#8a1e24', 'r': '#5a1418', 'M': '#6e1a20',
       'Y': '#f0d070', 'y': '#c9a227', 'o': '#7a5a1a', 'H': '#3a0e0c', 'x': '#8a2414', 'X': '#ff5a2a', 'f': '#ff8a3c', 'F': '#ffd070',
       'W': '#fff6d8', 'P': '#fff6e4', 'G': '#e8e0cc', 'T': '#c2b89c', 'V': '#b02a28', 'I': '#8a1e24', 'Z': '#ff7a3c', 'N': '#2a0a0c',
       'w': '#d8ccb8', 'v': '#9a8a7a', 'u': '#6a5e54', 'z': '#5a5458', 'g': '#2a2a30', 'q': '#1d1c22'}
GLOW = set('xXfFWZ')                      # light sources: never dimmed
BG = '#2a2a30'; S = 6
X0, Y0, CW, CH = -40, -66, 80, 80          # canvas in figure space: x -40..39, y -66..13 (ground line y=0)


def rim(px):
    out = dict(px)
    for x, y in px:
        for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)): out.setdefault(q, 'k')
    return out


# ---------------------------------------------------------------- body parts (each returns its own pixel dict)
def cope(i, flare=0.0, slit=0.0):
    """The bell-shaped cope over the red under-robe. flare: 0..1, the halves spreading once it has split at half health."""
    px = {}; ph = i / 12 * 2 * math.pi
    for y in range(-29, 0):
        t = y + 29
        w = (8, 10, 12, 13)[t] if t < 4 else 13 + round((t - 3) * 7.5 / 25 + flare * 2.5 * (t - 3) / 25)
        op = 0 if y < -22 else round(1 + (y + 22) * 0.3)
        for x in range(-w, w + 1):
            ax = abs(x); e = w - ax
            yb = -1 - round(2 * (ax / w) ** 2) + (round(0.7 * math.sin(ax * 0.55 + ph * (1 if x < 0 else -1))) if ax > 5 else 0)
            if y > yb: continue
            hem = yb - y                                    # rows above this column's bottom edge
            if y >= -22 and ax <= op: c = 'r' if ax in (3, 6) else 'R'
            elif y >= -22 and ax <= op + 2: c = ('Y' if x < 0 else 'y') if ax == op + 1 else ('y' if (y % 3 == 0) else 'o')
            elif hem == 0: c = 'o'
            elif hem == 1: c = 'Y' if (x % 3 == 0 and x < 0) else 'y'
            elif hem == 2 and x % 2 == 0: c = 'o'
            elif x < 0 and e <= 1: c = 'L'
            elif x > 0 and e <= 2: c = 'b'
            elif y > -18 and ax == op + 6 or y > -9 and ax == op + 11: c = 'b'
            elif t >= 2 and e == 2 and x < 0: c = 'B'
            else: c = 'B'
            if y < -22 and t >= 1 and ax == w - 3 and x < 0: c = 'L'      # light catching the left shoulder
            if slit > 0 and -24 <= y <= -24 + round(10 * slit) and e in (3, 4):     # the flank seams tear open, lit from inside
                c = 'F' if e == 3 and y < -24 + round(8 * slit) else 'X'
            px[(x, y)] = c
    for x in range(-2, 3):                                   # the morse (clasp) at the top of the opening
        for y in (-23, -22):
            px[(x, y)] = 'X' if (x, y) == (0, -22) else 'Y' if x < 0 else 'y'
    return rim(px)


def collar(flare=0.0):
    """The high stiff collar: a fan standing up behind the hood, narrow at the neck, wide and rounded at the top, framing the eye.
    Red ribs, a gold edge."""
    px = {}
    for y in range(-43, -26):
        w = 8 + round(8 * ((-26 - y) / 17) ** 1.1)
        for x in range(-w, w + 1):
            ytop = -43 + round((x / 15) ** 2 * 5)
            if y < ytop: continue
            e = w - abs(x)
            if e == 0 or y == ytop: c = 'Y' if x < 0 else 'y'
            elif e == 1 or y == ytop + 1: c = 'o'
            elif abs(x) % 3 == 0: c = 'r' if x < 0 else 'N'
            else: c = 'R' if x < 0 else 'M'
            px[(x, y)] = c
    return rim(px)


EYE = ["..GPPPG..", ".GPVVVPG.", "GPVIkIVPG", "PVIZkZIVP", "GPVIkIVPG", ".GPVVVPG.", "..GPPPG.."]
def hood(look=0):
    """The hood shell with its deep face opening and the one big eye; the brim covers the eye's top."""
    px = {}; HW = {-37: 4, -36: 5, -35: 6, -34: 7, -33: 7, -32: 7, -31: 7, -30: 7, -29: 7, -28: 8, -27: 8, -26: 9, -25: 9}
    FO = {-34: 4, -33: 5, -32: 5, -31: 5, -30: 5, -29: 4, -28: 3}
    for y, w in HW.items():
        for x in range(-w, w + 1):
            e = w - abs(x); fo = FO.get(y, -1)
            if abs(x) < fo: c = 'h'
            elif abs(x) == fo: c = 'r'
            elif x < 0 and e == 0: c = 'L'
            elif x > 0 and e <= 1: c = 'b'
            else: c = 'B'
            px[(x, y)] = c
    px = rim(px); px = {q: c for q, c in px.items() if not (c == 'k' and q[1] > -26)}     # no hard line where the hood falls on the cope
    for j, row in enumerate(EYE):
        y = -35 + j
        if y not in FO: continue
        for a, c in enumerate(row):
            if c == '.': continue
            x = a - 4
            if abs(x) >= FO[y]: continue
            if c in 'kZ': x += look
            if y == -34: c = {'G': 'T', 'P': 'G', 'V': 'I', 'I': 'N'}.get(c, c)       # brim shadow over the eye's top
            px[(x, y)] = c
    return px


def mitre(i):
    """A tall pointed mitre rising out of the hood: red panels banded in gold three times (layered), a gold centre seam, narrowing like a
    spire to a small living flame. (The deacon's is short and plain; his is twice as tall and banded.)"""
    px = {}; top, bot = -48, -37
    for y in range(top, bot + 1):
        u = (y - top) / (bot - top); w = round(5.6 * u ** 0.75)
        for x in range(-w, w + 1):
            e = w - abs(x)
            if y in (bot, -41, -45): c = 'Y' if x < 0 else 'y'
            elif y in (bot - 1, -42) and e > 0: c = 'o'
            elif e == 0: c = 'y' if x < 0 else 'o'
            elif x == 0: c = 'y'
            else: c = 'R' if x < 0 else 'r'
            px[(x, y)] = c
    for x, y in ((-3, -39), (3, -39), (-2, -43), (2, -43)): px[(x, y)] = 'o'      # embroidered dots on the panels
    px = rim(px)
    f = i // 2 % 2
    px.update({(0, -49): 'X', (0, -50): 'F', (0, -51): 'W' if f else 'F', (f, -52): 'f', (-1, -50): 'f', (1, -50): 'x'})
    return px


def chain_sigil():
    """A long gold chain from the collar down to the sigil: a gold almond eye with an ember pupil."""
    px = {}
    for s in (-1, 1):
        for j in range(15):
            u = j / 14; x = s * round(6 - 6 * u + 1.5 * math.sin(u * math.pi)); y = round(-27 + 14 * u ** 1.3)
            px[(x, y)] = 'y' if j % 2 else 'o'
    sig = ["..yYy..", ".yNXNy.", "YNXkXNy", ".yNXNy.", "..yoy..", "...o..."]
    for j, row in enumerate(sig):
        for a, c in enumerate(row):
            if c != '.': px[(a - 3, -14 + j)] = c
    return px


def sleeve(sh, cuff, r0=2.2, r1=5.2):
    """One great hollow bell sleeve from the shoulder to its open cuff: soot outside, lit on top, a gold cuff band and a dark mouth."""
    (sx, sy), (cx, cy) = sh, cuff; dx, dy = cx - sx, cy - sy; L2 = dx * dx + dy * dy; Ln = math.sqrt(L2)
    nx, ny = -dy / Ln, dx / Ln                              # normal; make it point "up" (negative y) for the lit side
    if ny > 0: nx, ny = -nx, -ny
    px = {}
    for y in range(int(min(sy, cy) - 8), int(max(sy, cy) + 9)):
        for x in range(int(min(sx, cx) - 8), int(max(sx, cx) + 9)):
            t = ((x - sx) * dx + (y - sy) * dy) / L2
            if t < 0 or t > 1.06: continue
            d = (x - sx) * nx + (y - sy) * ny; r = r0 + (r1 - r0) * min(1, t) ** 1.4
            if abs(d) > r: continue
            if t > 0.93: c = 'N' if abs(d) < r - 1 else 'y'
            elif t > 0.8: c = 'Y' if d > 0 else 'y'
            elif t > 0.74 and abs(d) < r - 1: c = 'o'
            elif d > r - 1.2: c = 'L'
            elif d < -(r - 1.5): c = 'b'
            else: c = 'B'
            px[(x, y)] = c
    return rim(px)


def fireball(cx, cy, vx, vy, i, big=0):
    """A round fireball with a coal centre and a short flame tail streaming behind it (against its motion)."""
    px = {}; R = 3.8 + big
    sp = math.hypot(vx, vy) or 1; ux, uy = -vx / sp, -vy / sp
    tail = min(7, 2 + sp * 1.2)
    for k in range(int(tail * 3)):                           # the tail first, so the ball sits on top of it
        s = R - 0.5 + k / 3; w = max(0.6, (R - 0.4) * (1 - k / (tail * 3)))
        for o in range(-3, 4):
            if abs(o) > w: continue
            q = (round(cx + ux * s - uy * o * 0.9), round(cy + uy * s + ux * o * 0.9))
            px[q] = 'f' if k < tail else 'X' if k < tail * 2 else 'x'
    fl = i % 2
    for y in range(int(cy - R - 1), int(cy + R + 2)):
        for x in range(int(cx - R - 1), int(cx + R + 2)):
            d = math.hypot(x - cx, y - cy)
            if d > R: continue
            if d <= 1.2 + 0.3 * big: c = 'H' if (x + y + fl) % 3 else 'x'
            elif d <= 2.2 + 0.5 * big: c = 'X'
            elif d <= 3.0 + 0.7 * big: c = 'F' if (x - cx) + (y - cy) < 0 else 'f'
            else: c = 'W' if (x - cx) + (y - cy) < -1 else 'F' if (x - cx) + (y - cy) < 1 else 'f'
            px[(x, y)] = c
    px[(round(cx), round(cy))] = 'F' if fl else 'H'           # a crack of light in the coal
    return px


CANDLES = [(-24, -55, 0), (-11, -60, 1), (11, -60, 2), (24, -55, 3)]
def candles(i, lit=(1, 1, 1, 1)):
    """Floating candles over him, each bobbing; thin strands of wax drip off them and hang in the air, swaying."""
    px = {}
    for (x, y, j) in CANDLES:
        y += round(math.sin(i / 12 * 2 * math.pi + j * 1.7))
        c = {}
        for d in range(5): c[(x, y + d)] = 'w'; c[(x + 1, y + d)] = 'v'
        c[(x - 1, y + 1)] = 'w'                                           # a run of wax down the side
        c = rim(c)
        sway = round(0.7 * math.sin(i / 12 * 2 * math.pi + j))
        for sx, n in ((0, 3 + j % 2), (1, 5 - j % 2)):                    # two thin strands hanging in the air, no outline
            for m in range(n):
                c[(x + sx + (sway if m >= n - 2 else 0), y + 6 + m)] = 'v' if m < n - 1 else 'w'
        if lit[j]:
            fl = (i + j) % 3
            c.update({(x, y - 1): 'X', (x, y - 2): 'F', (x, y - 3): 'W' if fl else 'F', (x + (fl == 2), y - 4): 'f'})
        else:
            c.update({(x, y - 1): 'u', (x, y - 2): 'z'})
        px.update(c)
    return px


def back_rift(open_, i=0):
    """At half health the cope splits down the back: fire bursts up out of the split behind him, a crown of flame tongues rising above his
    shoulders and around the collar, tallest in the middle, with a bright seam up the centre."""
    px = {}
    if open_ <= 0: return px
    W = round(4 + 14 * open_)
    for x in range(-W, W + 1):
        u = abs(x) / (W + 1)
        tongue = 0.86 + 0.18 * math.cos(abs(x) * 0.8 - i * 0.9)                        # broad licks, flickering
        h = round((4 + 24 * open_) * (1 - u * u) ** 0.5 * tongue)
        for k in range(h):
            y = -24 - k; v = k / max(1, h)
            px[(x, y)] = 'x' if v > 0.9 else 'X' if v > 0.72 or u > 0.8 else 'f' if v > 0.5 or u > 0.6 else 'F'
    return px


# ---------------------------------------------------------------- one frame
ORB = (0, -21, 27, 9)                     # orbit centre x, y, radius x, radius y (an ellipse in 3/4 view)
def orbit(a): cx, cy, rx, ry = ORB; return cx + rx * math.cos(a), cy + ry * math.sin(a)


def figure(i, fires, up_cuffs=None, low=0.0, rift=0.0, flare=0.0, look=0, lean=0, lit=(1, 1, 1, 1), extra=(), cand=True):
    """fires: list of (x, y, vx, vy, big, front). up_cuffs: (left cuff, right cuff) of the raised sleeves. low: 0..1 how far the
    second pair has unfolded. Returns pixel dict and the list of light sources."""
    px = {}; br = round(0.5 + 0.5 * math.sin(i / 12 * 2 * math.pi))
    def put(d, over=True, dx=0, dy=0):
        for (x, y), c in d.items():
            q = (x + dx, y + dy)
            if over or q not in px: px[q] = c
    for f in fires:
        if not f[5]: put(fireball(f[0], f[1], f[2], f[3], i, f[4]))
    if cand: put(candles(i, lit))
    put(back_rift(rift, i))
    if low > 0:                                              # the second pair of sleeves, unfolding out of the split cope
        for s in (-1, 1):
            put(sleeve((s * 9, -19), (s * (9 + 17 * low), -19 + 4 * low - br), 2.0, 2.0 + 2.6 * low))
    cu = up_cuffs or ((-21, -40 - br), (21, -40 - br))
    for s, c in zip((-1, 1), cu):                            # raised sleeves come out from under the cope's shoulders
        if c[1] <= -30: put(sleeve((s * 9 + lean, -25), c))
    body = {}
    for d in (cope(i, flare, rift), collar(), hood(look), mitre(i), chain_sigil()): body.update(d)
    put(body, dy=0, dx=lean)
    for s, c in zip((-1, 1), cu):                            # a sleeve swung down and forward (the fling) passes in front of the cope
        if c[1] > -30: put(sleeve((s * 10 + lean, -26), c))
    for f in fires:
        if f[5]: put(fireball(f[0], f[1], f[2], f[3], i, f[4]))
    for e in extra: put(e)
    for j in range(5 if cand else 0):                        # embers drifting up off the fires' path
        u = (j / 5 + i / 12) % 1; q = ((-18, 14, -9, 20, -24)[j] + round(math.sin(u * 6 + j)), -14 - round(u * 22))
        px.setdefault(q, 'Z' if u < 0.5 else 'x')
    lights = [(f[0], f[1], 1.0 + 0.3 * f[4]) for f in fires] + ([(-12, -42, 0.8 * rift), (12, -42, 0.8 * rift)] if rift > 0 else [])
    lights += [(x, y - 2, 0.45) for (x, y, j) in CANDLES if lit[j]]
    return px, lights


def hexrgb(h): return tuple(int(h[k:k + 2], 16) for k in (1, 3, 5))


def shade(key, lvl):
    r, g, b = hexrgb(PAL[key])
    if key in GLOW or key in 'PGTVIZ' and False: return (r, g, b)
    f = (0.66, 0.9, 1.12)[lvl]; add = ((0, 0, 0), (14, 5, 0), (30, 12, 0))[lvl]
    return tuple(min(255, int(v * f + a)) for v, a in zip((r, g, b), add))


def render(px, lights, scale=S, shadow=True):
    img = Image.new('RGB', (CW, CH), BG); P = img.load()
    def level(x, y):
        s = 0
        for lx, ly, k in lights: s += k * max(0, 1 - math.hypot(x - lx, (y - ly) * 1.2) / 21)
        return 0 if s < 0.22 else 1 if s < 0.6 else 2
    for yy in range(CH):                                     # floor: dark, warmed near the fire, his shadow under him
        for xx in range(CW):
            x, y = xx + X0, yy + Y0
            if shadow and (x / 22) ** 2 + ((y + 0.5) / 3) ** 2 < 1: P[xx, yy] = shade('q', 0); continue
            lv = level(x, y); P[xx, yy] = ('#2a2a30', '#332e30', '#3e3530')[lv] and hexrgb(('#2a2a30', '#332e30', '#3e3530')[lv])
    for (x, y), c in px.items():
        xx, yy = x - X0, y - Y0
        if 0 <= xx < CW and 0 <= yy < CH:
            lv = level(x, y)
            if c in 'PGTVIZ': lv = max(lv, 1)              # the eye glows on its own a little: it is the demon
            P[xx, yy] = shade(c, lv)
    return img.resize((CW * scale, CH * scale), Image.NEAREST)


def save_gif(frames, durs, path):
    pal = [f.convert('P', palette=Image.ADAPTIVE, colors=255, dither=Image.Dither.NONE) for f in frames]
    pal[0].save(path, save_all=True, append_images=pal[1:], duration=durs, loop=0, disposal=2, optimize=False)


# ---------------------------------------------------------------- animations
def conduct(fires, br):
    """The raised cuffs lean a little toward the fire on their side: he conducts them."""
    out = []
    for s in (-1, 1):
        side = [f for f in fires if f[0] * s > 0]
        dx = dy = 0
        if side:
            f = min(side, key=lambda f: abs(f[0] - s * 21)); dx = max(-2, min(2, round((f[0] - s * 21) / 6))); dy = 1 if f[5] else -1
        out.append((s * 21 + dx, -40 - br + dy))
    return out


def ring(a, n, speed=1.0):
    fs = []
    for k in range(n):
        b = a + k * 2 * math.pi / n; x, y = orbit(b)
        fs.append((x, y, -math.sin(b) * 27 * speed * 0.15, math.cos(b) * 9 * speed * 0.15, 0, math.sin(b) > 0))
    return fs


def idle_frames(n_fires=2, low=0.0, rift=0.0, flare=0.0, n=12):
    out = []
    for i in range(n):
        a = i / n * 2 * math.pi; br = round(0.5 + 0.5 * math.sin(a)); fs = ring(a, n_fires)
        px, li = figure(i, fs, conduct(fs, br), low, rift, flare); out.append(render(px, li))
    return out


def toss_frames():
    """The sling toss: the left fire whirls faster while the left sleeve chases it, he flings it out toward the front-left, it leaves the
    picture, then the fire comes curving back into his ring."""
    fr, du = [], []
    ang = 0.0; plan = [0.5, 0.5, 0.7, 0.9, 1.1, 1.3]          # radians per frame for the thrown fire during the wind-up
    other = 0.0
    # wind-up: fire A spins faster and tighter on the left, sleeve follows it
    for k, sp in enumerate(plan):
        ang += sp; other += 0.5
        r = 1 - 0.3 * k / 5
        ax, ay = -26 + 7 * r * math.cos(ang), -34 + 7 * r * math.sin(ang)      # a fast tight circle out past his left shoulder
        A = (ax, ay, -math.sin(ang) * 8 * sp, math.cos(ang) * 6 * sp, 0, True)
        ox, oy = orbit(other); B = (ox, oy, -math.sin(other) * 4, math.cos(other) * 1.4, 0, math.sin(other) > 0)
        lc = (round(-9 + (ax + 9) * 0.72), round(-26 + (ay + 26) * 0.72) - 1)   # the cuff chases the fire round
        px, li = figure(k, [A, B], (lc, (21, -40)), look=-1); fr.append(render(px, li)); du.append(90 if k < 3 else 70)
    # the fling: straight out to the front-left, growing as it comes toward you
    path = [(-31, -11, 1), (-35, -1, 1), (-40, 9, 2), (-48, 20, 2)]
    for k, (x, y, big) in enumerate(path):
        other += 0.5; ox, oy = orbit(other); B = (ox, oy, -math.sin(other) * 4, math.cos(other) * 1.4, 0, math.sin(other) > 0)
        lc = (-22, -21) if k == 0 else (-21, -19)
        px, li = figure(6 + k, [(x, y, -7, 11, big, True), B], (lc, (21, -40)), look=-1, lean=-1 if k < 2 else 0)
        fr.append(render(px, li)); du.append(60)
    # recover: the sleeve rises back; the fire curves back in from the left edge into the ring
    back = [(-40, -2), (-36, -12), (-31, -18)]
    for k, (x, y) in enumerate(back):
        other += 0.5; ox, oy = orbit(other); B = (ox, oy, -math.sin(other) * 4, math.cos(other) * 1.4, 0, math.sin(other) > 0)
        lc = (-23 + k // 2, -30 - 4 * k)
        px, li = figure(10 + k, [(x, y, 5, -6, 0, True), B], (lc, (21, -40)))
        fr.append(render(px, li)); du.append(90)
    for k in range(3):                                       # settle back into the slow orbit before the loop restarts
        other += 0.5; a = math.radians(178 + 16 * k); x, y = orbit(a)
        ox, oy = orbit(other); B = (ox, oy, -math.sin(other) * 4, math.cos(other) * 1.4, 0, math.sin(other) > 0)
        fs = [(x, y, -math.sin(a) * 4, math.cos(a) * 1.4, 0, math.sin(a) > 0), B]
        px, li = figure(k, fs, conduct(fs, 0)); fr.append(render(px, li)); du.append(110)
    return fr, du


def reveal_frames():
    fr, du = [], []
    a = 0.0
    def step(i, n_f, low, rift, flare, lit=(1, 1, 1, 1), extra_fires=(), look=0, shake=0, d=100):
        nonlocal a
        a += 0.45; fs = ring(a, n_f) + list(extra_fires); br = round(0.5 + 0.5 * math.sin(a))
        px, li = figure(i, fs, conduct(fs, br), low, rift, flare, look, shake, lit)
        fr.append(render(px, li)); du.append(d)
    for i in range(3): step(i, 2, 0, 0, 0)
    for i, sh in enumerate((1, -1, 1, -1)): step(3 + i, 2, 0, 0.15 * (i + 1), 0, shake=sh, d=70)      # he shudders; the rift opens
    for i, lo in enumerate((0.2, 0.45, 0.7, 0.9, 1.0)): step(7 + i, 2, lo, 0.6 + 0.08 * i, lo, d=80)      # cope splits, sleeves unfold
    # two candle flames drop down to the new cuffs, then join the ring
    drops = [((-11, -63), (-26, -15)), ((11, -63), (26, -15))]
    for k in range(4):
        u = (k + 1) / 4; ex = []
        for (sx, sy), (tx, ty) in drops: ex.append((sx + (tx - sx) * u, sy + (ty - sy) * u * u, (tx - sx) / 4, 6, 0, True))
        step(12 + k, 2, 1, 1, 1, lit=(1, 0, 0, 1), extra_fires=ex, d=80)
    # now idle with four fires (the dropped ones relight their candles slowly)
    for k in range(10):
        step(16 + k, 4, 1, 1, 1, lit=(1, k > 6, k > 6, 1), d=100)
    return fr, du


def static(i=0, n_f=0, low=0, rift=0, flare=0):
    fs = ring(0.3, n_f) if n_f else []
    return figure(i, fs, None, low, rift, flare)


def lineup(path):
    ims = []
    z = Image.open('/tmp/ref/zealot_real.png').convert('RGBA'); ims.append(z)
    for f in ('prior_new_6x', 'bell_new_6x'):
        im = Image.open(f'/tmp/ref/{f}.png').convert('RGBA'); im = im.resize((im.width // 6, im.height // 6), Image.NEAREST)
        bgc = im.getpixel((0, 0)); im.putdata([(0, 0, 0, 0) if p == bgc else p for p in im.get_flattened_data()]); ims.append(im)
    ims.append(Image.open('/tmp/ref/malrec_real.png').convert('RGBA'))
    px, _ = figure(0, [], None, cand=False)                               # ours, plain light, no fires, no candles
    px = {q: c for q, c in px.items() if q[1] > -52 and abs(q[0]) < 30}
    xs = [q[0] for q in px]; ys = [q[1] for q in px]; w, h = max(xs) - min(xs) + 1, max(ys) - min(ys) + 1
    me = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    for (x, y), c in px.items(): me.putpixel((x - min(xs), y - min(ys)), hexrgb(PAL[c]) + (255,))
    ims.append(me)
    W = sum(m.width for m in ims) + 6 * (len(ims) + 1); H = max(m.height for m in ims) + 8
    out = Image.new('RGBA', (W, H), (112, 122, 118, 255)); x = 6
    for m in ims:
        bb = m.getbbox(); m = m.crop(bb); out.alpha_composite(m, (x, H - 4 - m.height)); x += m.width + 6
    for xx in range(W): out.putpixel((xx, H - 4), (90, 98, 95, 255))
    out.convert('RGB').resize((W * 4, H * 4), Image.NEAREST).save(path)
    print('heights: zealot/prior/bell/today/ours', [m.getbbox()[3] - m.getbbox()[1] for m in ims])


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '/tmp/malrec_b'; os.makedirs(out, exist_ok=True)
    px, li = figure(0, ring(0.35, 2), None); render(px, li).save(os.path.join(out, 'front.png'))
    fr = idle_frames(); save_gif(fr, [100] * len(fr), os.path.join(out, 'idle.gif'))
    fr, du = toss_frames(); save_gif(fr, du, os.path.join(out, 'toss.gif'))
    fr, du = reveal_frames(); save_gif(fr, du, os.path.join(out, 'reveal.gif'))
    lineup(os.path.join(out, 'lineup.png'))
