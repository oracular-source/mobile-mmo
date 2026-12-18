"""Brother Malrec, take C: "the demon breaking through" (Art 2 helper, owner Dec 18: "another pass at Malrec ... free reign ... a couple
different drafts"). DRAFT ONLY, not in the game; never touches js/ or index.html.

THE IDEA: the red-and-gold robe is the demon's shell, and it is failing. Ember cracks run up from a scorched, smoking hem and down from
the hood; two short horns push the hood up from inside (three points against the dark: the hood's tip and two horns); the one big eye
stares out of the hood with veins of fire spreading from it into the lining; the empty sleeves glow inside like a furnace mouth; ash
flakes rise off him. At HALF HEALTH the robe tears open at both sides, the second pair of sleeves bursts out of the tears with fire
spilling after them, the cracks spread and thicken, the horn tips tear through the cloth, and the floating candles give up two more fires.

KEPT: soot cloak over the red robe, gold trim, the pointed lined hood, ONE big eye (brim covers its top, it just stares), hollow (sleeves,
never hands), no staff, no lantern, round fireballs with a coal centre that orbit him, floating candles overhead.

TECHNIQUE (researched Dec 18, "pixel art demon priest boss", "video game cult leader boss pixel", "pixel lava cracks"; technique only):
 1. Lava-crack pixel art keeps the crack ONE pixel wide with the hottest colour only at its core and at branch points, and lights the
    pixels right next to it one step warmer instead of drawing a wider line: the crack stays sharp at 1x but still glows.
 2. Cracks follow the cloth (rising up the folds from the hem, splitting in Y shapes), never straight cuts; a crack that branches reads
    as "spreading", so phase 2 = the same cracks, longer, plus branches.
 3. Emissive pixels (cracks, the eye, fire) ignore the top-left light; everything else is lit by the fires near it, one or two ramp steps
    warmer (hue-shifted toward orange), so his own fire is the visible light source.
  python3 tools/malrec_take_c.py <out folder>"""
import math, os, sys
from PIL import Image

PAL = {
    'k': '#0b0a0f', 'h': '#0e0a0c',                                   # outline, hollow dark
    'b': '#160e12', 'B': '#2a1d22', 'C': '#43303a', 'L': '#6a4644',   # soot cloak ramp (L = fire-lit, warm)
    'r': '#5a1418', 'R': '#8a1e24', 'V': '#b8362a',                   # red robe ramp
    'o': '#7a5a1a', 'y': '#c9a227', 'Y': '#f0d070',                   # gold
    'N': '#2a0a0c', 'x': '#8a2414', 'X': '#ff5a2a', 'f': '#ff8a3c', 'F': '#ffd070', 'W': '#fff6d8',  # ember/fire ramp
    'g': '#4a2622',                                                   # soot warmed by a crack's glow
    'n': '#241c20', 'q': '#4a3c3c',                                   # horn (charred bone)
    '1': '#e6dcc0', '2': '#fff6e0', '3': '#b5a78e', '4': '#b8483c',   # eye white, veins
    '8': '#4a0a0c', '9': '#f0481e', '0': '#ffd080',                   # iris
    'a': '#6a6670', 'A': '#8a8490', 's': '#45404a',                   # ash, smoke
    'w': '#d8ccb8', 'v': '#9a8e80',                                   # candle wax
    'D': '#1e1d23', 'G': '#352c2c', 'H': '#40322c',                   # floor shadow, floor lit by fire
}
BG = '#2a2a30'
EMIT = set('NxXfFW1234890')                 # never relit
LIT = {'b': 'BC', 'B': 'CL', 'C': 'LL', 'r': 'RV', 'R': 'VV', 'o': 'yY', 'y': 'YY', 'g': 'LL', 'n': 'qq'}
OX, OY, CW, CH = 44, 66, 89, 79             # canvas: world (0,0) = middle of his hem on the floor


def rim(px):
    o = dict(px)
    for (x, y) in px:
        for d in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if (x + d[0], y + d[1]) not in o: o[(x + d[0], y + d[1])] = 'k'
    return o


def line(p, q):
    (x0, y0), (x1, y1) = p, q; n = max(round(max(abs(x1 - x0), abs(y1 - y0))), 1)
    return [(round(x0 + (x1 - x0) * i / n), round(y0 + (y1 - y0) * i / n)) for i in range(n + 1)]


def path(pts):
    out = []
    for a, b in zip(pts, pts[1:]):
        for p in line(a, b):
            if not out or out[-1] != p: out.append(p)
    return out


def hw(y):                                   # robe half-width per row (bell flare)
    return {-31: 8, -30: 10, -29: 11, -28: 12}.get(y, round(12 + (y + 27) * 0.3))


def panel(y): return 2 + (y + 24) * 0.42    # the red robe showing between the open soot cloak


# Cracks: base ones (phase 1 shows the first 45 %), and branches that only come at half health.
CRACKS = [[(-6, 0), (-5, -4), (-7, -8), (-6, -12), (-8, -16)], [(4, 0), (5, -3), (3, -7), (5, -11), (4, -15), (6, -19)],
          [(12, 0), (11, -4), (13, -8), (12, -11)], [(-14, 0), (-12, -4), (-13, -8)],
          [(0, -22), (-2, -19), (-1, -16)], [(0, -22), (2, -20), (3, -17)]]
BRANCH = [[(-7, -8), (-10, -10), (-11, -14)], [(3, -7), (0, -9), (-1, -12)], [(12, -11), (14, -14)], [(-6, -12), (-3, -14), (-3, -18)],
          [(-6, -29), (-8, -26), (-7, -24)], [(6, -29), (9, -27)], [(-1, -16), (-1, -13), (1, -10)], [(17, -2), (16, -5)], [(-18, -1), (-17, -4)]]


def body(rev, t, shake=0):
    """The robe, capelet, hood and eye. rev: 0 = full health, 1 = half health (tears open, cracks spread); t: time in seconds."""
    px = {}
    for y in range(-31, 1):
        w = hw(y)
        for x in range(-w, w + 1):
            e = w - abs(x); pnl = panel(y)
            capy = -24 + (1 if abs(x) <= 2 else 0) - (1 if abs(x) >= 9 else 0)   # the capelet's lower edge, dipping at the middle
            if y < capy: c = 'C' if x < -w + 3 else 'b' if x > w - 2 else 'B'
            elif y == capy: c = 'Y' if x < -3 else 'y' if x < 6 else 'o'
            elif abs(x) <= pnl:
                c = 'r' if abs(x) == round(pnl * 0.55) and y > -18 else 'V' if x == -round(pnl) + 1 and y > -20 else 'R'
                if x == 0: c = 'Y' if y % 6 == 2 else 'y'
            elif abs(x) <= pnl + 1: c = 'Y' if x < 0 else 'y'
            else: c = 'C' if x < -w + 3 else 'b' if x > w - 2 or abs(x) == round(pnl) + 5 and y > -18 else 'B'
            if y == -3 and abs(x) <= pnl and x % 5 != 2: c = 'o' if x > 0 else 'y'           # scorched gold hem band
            if y >= -1:                                                                  # scorched, ragged hem
                if y == 0 and (x * 7 + 3) % 5 == 0: continue
                if y == 0 and e == 0: continue
                c = 'N' if (x * 3 + y) % 4 else 'x'
                if y == 0 and (x * 5 + int(t * 10)) % 9 == 0: c = 'X'
            px[(x, y)] = c
    # The hood: a pointed cone plus two horn points pushing it up from inside.
    HW = [0, 0, 1, 1, 2, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 11, 12, 12, 12, 12]
    hood = set()
    for hy, w in enumerate(HW):
        for x in range(-w, w + 1): hood.add((x, -49 + hy))
    for s in (-1, 1):
        for j in range(10):               # each horn: a curved point leaning outward, merging into the hood lower down
            cx, half = s * (8.6 - j * 0.45 - (0.6 if j < 2 else 0)), 0.2 + j * 0.5
            for x in range(math.floor(cx - half), math.ceil(cx + half) + 1):
                if abs(x - cx) <= half + 0.01: hood.add((x, -47 + j))
    for (x, y) in hood:
        w = max(abs(xx) for (xx, yy) in hood if yy == y)
        c = 'C' if x <= -w + 1 else 'b' if x >= w - 1 else 'B'
        px[(x, y)] = c
    for s in (-1, 1):                      # the cloth stretched over each horn: a lit ridge
        for j in range(2, 8): px[(s * round(8.6 - j * 0.45) - s, -47 + j)] = 'C' if s < 0 else 'b'
    # Opening, lining, gold ring, and the eye (the brim covers its top rows).
    ex, ey = 0, -35.0
    for y in range(-44, -27):
        for x in range(-11, 12):
            q = math.hypot(x / 6.4, (y - ey) / 4.4)
            if (x, y) not in px: continue
            if q < 1.0: px[(x, y)] = 'h'
            elif q < 1.2: px[(x, y)] = 'r' if not (y < ey and x < 0) else 'R'
            elif q < 1.36: px[(x, y)] = 'Y' if x < -2 and y < ey else 'y' if y < ey + 3 else 'o'
    for y in range(-38, -31):
        for x in range(-7, 8):
            q = math.hypot(x / 6.2, (y - ey - 0.4) / 4.2)
            if q > 1.0 or px.get((x, y)) != 'h': continue
            c = '1'
            if y == -38 or q > 0.86: c = '3'
            if x < -2 and y == -37: c = '2'
            px[(x, y)] = c
    for (x, y) in [(-5, -35), (-4, -34), (5, -36), (4, -35), (-5, -33), (5, -33)]:
        if px.get((x, y)) in ('1', '3'): px[(x, y)] = '4'                     # bloodshot veins from the eye's edge
    for y in range(-38, -32):                                                   # ember iris, slit pupil
        for x in range(-3, 4):
            d = math.hypot(x, (y + 35.2) * 1.05)
            if d < 2.9 and px.get((x, y)) in ('1', '2', '3', '4'):
                px[(x, y)] = '8' if d > 2.3 else '9' if d > 1.2 or x > 0 else '0'
    for y in (-36, -35, -34): px[(0, y)] = 'k'
    # Fire veins from the eye out into the lining (thin now, long at half health).
    VEINS = [[(-7, -36), (-9, -37), (-10, -39)], [(7, -36), (9, -37), (10, -39)], [(-6, -32), (-8, -31), (-10, -30)],
             [(6, -32), (8, -31), (10, -30)], [(-3, -40), (-4, -42), (-3, -44)], [(3, -40), (4, -42), (3, -44)]]
    for i, v in enumerate(VEINS):
        pts = path(v); n = 2 + round(rev * (len(pts) - 2))
        for j, p in enumerate(pts[:n]):
            if px.get(p) in (None, 'h', 'k') or px[p] in '1234890': continue
            px[p] = 'X' if (j + int(t * 8) + i) % 4 == 0 and rev > 0.5 else 'x' if j > 1 or rev < 0.5 else 'X'
    # The horn tips tear through at half health.
    if rev > 0.5:
        for s in (-1, 1):
            px[(s * 8, -47)] = 'q' if s < 0 else 'n'; px[(s * 8, -46)] = 'n'; px[(s * 7, -45)] = 'X'; px[(s * 8, -45)] = 'x'
    # Cracks.
    pulse = t * 14
    for i, cr in enumerate(CRACKS + (BRANCH if rev > 0 else [])):
        pts = path(cr); base = i < len(CRACKS)
        n = round(len(pts) * (0.55 + 0.45 * rev)) if base else round(len(pts) * rev)
        for j, p in enumerate(pts[:n]):
            if p not in px or px[p] in 'kh': continue
            hot = (j - pulse + i * 3) % 9
            if rev < 0.5: c = 'F' if hot < 1 else 'X'
            else: c = 'F' if hot < 1.5 else 'X' if hot < 7 else 'x'
            px[p] = c
            if rev >= 0.5:                                                        # warm halo next to a thick crack
                for d in ((1, 0), (-1, 0)):
                    q = (p[0] + d[0], p[1] + d[1])
                    if q in px and px[q] in 'bBC' and (j % 2 == 0): px[q] = 'g'
    # Side tears at half health: the robe splits from waist to thigh, ember-edged, fire inside.
    if rev > 0:
        for s in (-1, 1):
            for y in range(-21, -9):
                k = (y + 21) / 11; open_ = round(rev * 2.6 * math.sin(k * math.pi))
                if open_ <= 0: continue
                xc = s * (hw(y) - 3) + (1 if y % 3 == 0 else 0) * s
                for dx in range(-open_, open_ + 1):
                    p = (xc + dx, y)
                    if p not in px: continue
                    px[p] = 'X' if abs(dx) == open_ else 'F' if (y + int(t * 12)) % 3 == 0 else 'f'
    if shake: px = {(x + shake, y): c for (x, y), c in px.items()}
    return px


def sleeve(S, W, mouth_fire, t, crack=0):
    """One hollow bell sleeve from shoulder S to cuff W; its mouth glows inside like a furnace."""
    (sx, sy), (wx, wy) = S, W; L = math.hypot(wx - sx, wy - sy); dx, dy = (wx - sx) / L, (wy - sy) / L; nx, ny = -dy, dx
    if nx + ny > 0: nx, ny = -nx, -ny                 # n points to the lit (top-left) side
    px = {}
    for y in range(int(min(sy, wy)) - 8, int(max(sy, wy)) + 9):
        for x in range(int(min(sx, wx)) - 8, int(max(sx, wx)) + 9):
            a = (x - sx) * dx + (y - sy) * dy; b = (x - sx) * nx + (y - sy) * ny
            if a < -1 or a > L + 0.5: continue
            half = 2.4 + max(0, a / L) * 2.8 + (0.6 if a > L - 2 else 0)
            if abs(b) > half: continue
            c = 'C' if b > half - 1.6 else 'b' if b < -half + 1.3 else 'B'
            if L - 4.5 < a < L - 3.2: c = 'Y' if b > 0 else 'y'          # gold band
            elif L - 3.2 <= a < L - 1.8: c = 'R' if b > 0 else 'r'       # red lining band
            px[(x, y)] = c
    # the mouth: an ellipse across the cuff end, black inside with the demon's fire showing
    for y in range(int(wy) - 7, int(wy) + 8):
        for x in range(int(wx) - 7, int(wx) + 8):
            a = (x - wx) * dx + (y - wy) * dy; b = (x - wx) * nx + (y - wy) * ny
            q = math.hypot(a / 1.3, b / 4.4)
            if q < 1.0:
                f = math.hypot(a / 1.7, b / 2.6)
                fl = (int(t * 10) + x * 3) % 4
                px[(x, y)] = ('F' if f < 0.35 and fl else 'X' if f < 0.7 else 'x' if f < 1.0 else 'h') if mouth_fire else 'h'
            elif q < 1.35 and (x, y) in px or q < 1.25: px[(x, y)] = 'y' if b < 0 else 'Y'
    if crack:
        for j, p in enumerate(path([(sx + dx * 4, sy + dy * 4), (sx + dx * 7 + nx, sy + dy * 7 + ny), (sx + dx * 10, sy + dy * 10)])):
            if p in px: px[p] = 'X' if j % 3 else 'F'
    return rim(px)


def orb(px, cx, cy, vx, vy, t, big=1.0):
    """A round fireball with a coal centre and a flickering tail behind its motion."""
    cx, cy = round(cx), round(cy); sp = math.hypot(vx, vy)
    if sp > 0.01:
        ux, uy = -vx / sp, -vy / sp; n = min(9, 3 + int(sp * 1.6))
        for i in range(1, n + 1):
            wv = 3 if i < n * 0.3 else 2 if i < n * 0.7 else 1
            for o in range(-wv + 1, wv):
                p = (round(cx + ux * (i + 2) - uy * o), round(cy + uy * (i + 2) + ux * o))
                c = 'f' if i < 3 else 'X' if i < n * 0.7 else 'x'
                if (i + int(t * 20)) % 5 == 0: c = 'F' if i < 4 else 'X'
                px.setdefault(p, c)
    R = 3.9 * big
    for y in range(-7, 8):
        for x in range(-7, 8):
            d = math.hypot(x + 0.3, y + 0.3)
            if d > R: continue
            c = 'X' if d > R - 0.9 else 'f' if d > R - 1.7 else 'F'
            if d < 1.6: c = 'N' if (x + y) % 2 and (x, y) != (-1, -1) else 'x'     # the coal: dark with a glowing seam
            if (x, y) == (-1, 0): c = 'X'
            if (x, y) in ((-2, -2), (-3, -1)) and R > 3: c = 'W'
            px[(cx + x, cy + y)] = c


def relight(px, lights):
    out = {}
    for (x, y), c in px.items():
        if c in EMIT or c in 'kh' or c not in LIT: out[(x, y)] = c; continue
        d = min((math.hypot(x - lx, (y - ly) * 1.2) / s for lx, ly, s in lights), default=99)
        out[(x, y)] = LIT[c][1] if d < 3.5 else LIT[c][0] if d < 8 else c
    return out


def candle(px, cx, cy, t, flame=1):
    for y in range(5):
        px[(cx, cy + y)] = 'w'; px[(cx + 1, cy + y)] = 'v'
    for d in ((-1, 0), (2, 0)):
        for y in range(5): px.setdefault((cx + d[0], cy + y), 'k')
    for x in range(-1, 3): px.setdefault((cx + x, cy + 5), 'k')
    if flame:
        fl = int(t * 9) % 2
        px[(cx, cy - 1)] = 'F'; px[(cx + 1, cy - 1)] = 'f'; px[(cx, cy - 2)] = 'W' if fl else 'F'; px[(cx + fl, cy - 3)] = 'X'


def ash(px, t, rev, n=12):
    for i in range(n + int(rev * 8)):
        sx = ((i * 37) % 33) - 16; per = 2.2 + (i % 4) * 0.4; u = ((t / per) + i * 0.137) % 1.0
        y0 = -6 - (i * 13) % 26; y = round(y0 - u * 26); x = round(sx + math.sin(u * 6 + i) * 2 + u * (2 if sx > 0 else -2))
        c = 'X' if u < 0.12 else 'A' if u < 0.4 else 'a' if u < 0.75 else 's'
        px.setdefault((x, y), c)
    for i in range(6):                                                          # smoke off the scorched hem
        sx = ((i * 23) % 34) - 17; u = ((t / 1.6) + i * 0.29) % 1.0
        px.setdefault((round(sx + math.sin(u * 5) * 1.5), round(-1 - u * 9)), 's' if u < 0.6 else 'a')


def scene(t, rev=0.0, orbs=(), ups=None, lows=None, lowp=0.0, shake=0, candles=((-11, -60, 1), (10, -61, 1)), front_only=False):
    """One frame: floor light, back fires, lower sleeves, upper sleeves, body, front fires, ash. orbs: (x, y, vx, vy, front)."""
    img = {}
    breath = round(math.sin(t * math.pi) * 0.8)
    ups = ups or [(-24, -43 + breath), (24, -43 + breath)]
    lights = [(o[0], o[1], 1.0) for o in orbs] + [(u[0], u[1], 0.6) for u in ups]
    if not front_only:
        for (x, y) in [(x, y) for x in range(-22, 23) for y in range(-2, 4) if math.hypot(x / 21, (y - 0.5) / 3) < 1]: img[(x, y)] = 'D'
        for c in candles: candle(img, c[0], c[1] + round(math.sin(t * 2 + c[0]) * 0.8), t, c[2])
    fig = {}
    for o in orbs:
        if not o[4]: orb(fig, o[0], o[1], o[2], o[3], t, 0.85)
    for s, W in zip((-1, 1), ups): fig.update(relight(sleeve((s * 9, -29), W, 1, t, crack=rev > 0.5), lights))
    b = body(rev, t, shake)
    fig.update(relight(rim(b), lights + [(0, -35, 0.7)]))
    if lowp > 0:
        for s, W in zip((-1, 1), lows or [(-31, -21), (31, -21)]):
            S = (s * 14, -18); Wp = (S[0] + (W[0] - S[0]) * lowp, S[1] + (W[1] - S[1]) * lowp)
            if lowp > 0.15: fig.update(relight(sleeve(S, Wp, 1, t, crack=1), lights))
    if lowp > 0:                                                                  # fire spilling out of the tears
        for s in (-1, 1):
            for i in range(3):
                u = ((t * 2.2) + i * 0.2) % 1.0; x = s * (16 + i % 2) + round(s * u * 3); y = -18 + (i % 3) * 2 - round(u * 7)
                fig[(x, y)] = 'F' if u < 0.3 else 'f' if u < 0.6 else 'X'
    for o in orbs:
        if o[4]: orb(fig, o[0], o[1], o[2], o[3], t, o[5] if len(o) > 5 else 1.0)
    ash(fig, t, rev)
    img.update(fig)
    return img


def to_img(px, scale=6, crop=None):
    im = Image.new('RGB', (CW, CH), BG)
    for (x, y), c in px.items():
        X, Y = x + OX, y + OY
        if 0 <= X < CW and 0 <= Y < CH: im.putpixel((X, Y), hexrgb(PAL[c]))
    if crop: im = im.crop(crop)
    return im.resize((im.width * scale, im.height * scale), Image.NEAREST)


def hexrgb(h): return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def save_gif(frames, durs, path):
    cols = [hexrgb(BG)] + [hexrgb(v) for v in PAL.values()]
    pal = []; [pal.extend(c) for c in cols]; pal += [0] * (768 - len(pal))
    p = Image.new('P', (1, 1)); p.putpalette(pal)
    fr = [f.quantize(palette=p, dither=Image.Dither.NONE) for f in frames]
    fr[0].save(path, save_all=True, append_images=fr[1:], duration=durs, loop=0, disposal=1, optimize=False)


def ring(a, rx=25, ry=7, cy=-22):
    return (rx * math.cos(a), cy + ry * math.sin(a), -rx * math.sin(a), ry * math.cos(a), math.sin(a) > 0)


def main(out):
    os.makedirs(out, exist_ok=True)
    # front.png: alone, standing, 6x (two fires behind him so the light reads, kept out of the figure's way).
    px = scene(0.0, 0.0, orbs=[], front_only=True)
    xs = [p[0] for p in px]; ys = [p[1] for p in px]
    fig = {p: c for p, c in px.items() if c not in 'aAs'}
    box = (min(p[0] for p in fig) + OX - 2, min(p[1] for p in fig) + OY - 2, max(p[0] for p in fig) + OX + 3, max(p[1] for p in fig) + OY + 3)
    to_img(fig, 6, box).save(os.path.join(out, 'front.png'))
    # true-size picture for the lineup, and its height
    solid = {p: c for p, c in rim(body(0, 0)).items()}
    for s in (-1, 1): solid.update(sleeve((s * 9, -29), (s * 24, -43), 1, 0))
    solid.update(rim(body(0, 0)))
    tb = (min(p[0] for p in solid) + OX, min(p[1] for p in solid) + OY, max(p[0] for p in solid) + OX + 1, max(p[1] for p in solid) + OY + 1)
    mine = Image.new('RGBA', (CW, CH), (0, 0, 0, 0))
    for (x, y), c in solid.items(): mine.putpixel((x + OX, y + OY), hexrgb(PAL[c]) + (255,))
    mine = mine.crop(tb); print('take C size', mine.size)
    lineup(mine, out)
    # idle.gif: 12 frames, two fires orbiting, 100 ms each.
    fr = []
    for i in range(12):
        t = i * 0.1; a = i / 12 * 2 * math.pi
        fr.append(to_img(scene(t, 0, orbs=[ring(a), ring(a + math.pi)])))
    save_gif(fr, [100] * 12, os.path.join(out, 'idle.gif'))
    # toss.gif: fire A speeds round the ring (the left sleeve circling with it, like a sling), leaves the ring at the front-left
    # straight at you, growing as it comes; the sleeve follows through; A curves back in from the right and rejoins the ring.
    fr, du = [], []; t = 0.0; N = 21; bstep = 4 * math.pi / N; bt = 0.0
    rest = (-24, -43); rel = math.radians(140)
    def B_():
        return ring(bt)
    def add(A, W, d, shake=0):
        nonlocal t, bt
        t += d / 1000; bt += bstep
        fr.append(to_img(scene(t, 0, orbs=[A, B_()], ups=[(round(W[0]), round(W[1])), (24, -43)], shake=shake))); du.append(d)
    a = math.radians(95)
    for i, sp in enumerate([0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0, 1.05, 1.12]):       # wind-up: faster each frame
        a += sp; k = min(1, (i + 1) / 4); A = ring(a)
        A = (A[0], A[1], A[2] * sp, A[3] * sp, A[4])
        add(A, (rest[0] + k * 5 * math.cos(a), rest[1] + 2 + k * 3 * math.sin(a)), 80 if i < 5 else 60)
    P0 = ring(rel); x, y = P0[0], P0[1]
    for i, (vx, vy, big, W) in enumerate([(-3, 3, 1.05, (-27, -31)), (-5, 5, 1.15, (-27, -25)), (-7, 7, 1.25, (-25, -25)),
                                          (-9, 9, 1.35, (-24, -30)), (-12, 11, 1.5, (-24, -35))]):     # the fling
        x += vx; y += vy; add((x, y, vx, vy, True, big), W, 60, shake=-1 if i == 0 else 0)
    back = [(42, 14), (34, 5), (27, -4), (23, -12)]                                 # coming back round from the right
    prev = (50, 20)
    for i, p in enumerate(back):
        add((p[0], p[1], (p[0] - prev[0]) * 0.5, (p[1] - prev[1]) * 0.5, True), (-24, -39 - i), 80); prev = p
    for ang in (35, 55, 75):                                                         # back in the ring, slowing to the idle pace
        A = ring(math.radians(ang)); add(A, rest, 110)
    save_gif(fr, du, os.path.join(out, 'toss.gif'))
    # reveal.gif: idle, shudder as cracks spread, sides tear, second sleeves burst out with fire, candles give two more fires, idle x4.
    fr, du = [], []; t = 0.0
    for i in range(4):
        t += 0.1; a = i / 12 * 2 * math.pi
        fr.append(to_img(scene(t, 0, orbs=[ring(a), ring(a + math.pi)]))); du.append(100)
    for i in range(6):                             # shudder: the eye flares, cracks race outward
        t += 0.07; a = (4 + i * 0.5) / 12 * 2 * math.pi; rv = (i + 1) / 6 * 0.6
        fr.append(to_img(scene(t, rv, orbs=[ring(a), ring(a + math.pi)], shake=(1, -1)[i % 2]))); du.append(70)
    for i, lp in enumerate((0.3, 0.6, 0.9, 1.08, 1.0)):   # burst: tears open, sleeves punch out, overshoot, settle
        t += 0.06; a = (7 + i * 0.5) / 12 * 2 * math.pi
        fr.append(to_img(scene(t, 0.6 + 0.4 * min(1, (i + 1) / 4), orbs=[ring(a), ring(a + math.pi)], lowp=lp, shake=(1, -1, 1, 0, 0)[i]))); du.append(60 if i < 4 else 90)
    # the candles' flames drop into the ring as fires 3 and 4
    c3, c4 = (-11, -62), (10, -63)
    for i in range(6):
        t += 0.08; u = (i + 1) / 6; a = (10 + i) / 12 * 2 * math.pi
        t3 = ring(a + math.pi / 2); t4 = ring(a + 3 * math.pi / 2)
        p3 = (c3[0] + (t3[0] - c3[0]) * u * u, c3[1] + (t3[1] - c3[1]) * u)
        p4 = (c4[0] + (t4[0] - c4[0]) * u * u, c4[1] + (t4[1] - c4[1]) * u)
        orbs = [ring(a), ring(a + math.pi), (p3[0], p3[1], 0, 2, True), (p4[0], p4[1], 0, 2, u > 0.8 and t4[4])]
        fr.append(to_img(scene(t, 1, orbs=orbs, lowp=1, candles=((-11, -60, 0), (10, -61, 0))))); du.append(90)
    for i in range(12):                            # phase 2 idle, four fires, faster ring
        t += 0.1; a = (16 + i * 1.5) / 12 * 2 * math.pi
        orbs = [ring(a + k * math.pi / 2, rx=28, ry=8) for k in range(4)]
        fr.append(to_img(scene(t, 1, orbs=orbs, lowp=1, candles=((-11, -60, 0), (10, -61, 0))))); du.append(100)
    save_gif(fr, du, os.path.join(out, 'reveal.gif'))
    # stills for the report: half-health front, and an idle frame
    fr[-1].save(os.path.join(out, 'half_frame.png'))


def lineup(mine, out):
    def load6(f):
        im = Image.open(f).convert('RGB'); bg = im.getpixel((0, 0)); w, h = im.width // 6, im.height // 6
        o = Image.new('RGBA', (w, h), (0, 0, 0, 0))
        for y in range(h):
            for x in range(w):
                c = im.getpixel((x * 6 + 3, y * 6 + 3))
                if c != bg: o.putpixel((x, y), c + (255,))
        return o.crop(o.getbbox())
    ims = [Image.open('/tmp/ref/zealot_real.png').convert('RGBA'), load6('/tmp/ref/prior_new_6x.png'), load6('/tmp/ref/bell_new_6x.png'),
           Image.open('/tmp/ref/malrec_real.png').convert('RGBA'), mine]
    ims = [i.crop(i.getbbox()) for i in ims]
    W = sum(i.width for i in ims) + 8 * (len(ims) + 1); H = max(i.height for i in ims) + 10
    can = Image.new('RGBA', (W, H), hexrgb('#3a3a42') + (255,)); x = 8
    for i in ims:
        can.alpha_composite(i, (x, H - 4 - i.height)); x += i.width + 8
    for xx in range(W): can.putpixel((xx, H - 4), hexrgb('#55555f') + (255,))
    can.convert('RGB').resize((W * 4, H * 4), Image.NEAREST).save(os.path.join(out, 'lineup.png'))
    print('lineup heights', [i.size for i in ims])


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else '/tmp/malrec_c')
