"""KING2 drawing kit: shapes are pixel sets drawn at true size, shaded from the top left (3 shades + a highlight), then the
whole figure gets a 1 px black outline. Hand-drawn grids (faces, crowns) are stamped on top pixel by pixel."""
import math
from PIL import Image

K = '#0b0a0f'


def hexrgb(h): return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


# ---- shapes: sets of (x, y) ----
def ell(cx, cy, rx, ry):
    return {(x, y) for y in range(math.floor(cy - ry), math.ceil(cy + ry) + 1) for x in range(math.floor(cx - rx), math.ceil(cx + rx) + 1)
            if ((x - cx) / (rx + .01)) ** 2 + ((y - cy) / (ry + .01)) ** 2 <= 1}


def rect(x, y, w, h): return {(x + i, y + j) for i in range(w) for j in range(h)}


def poly(pts):
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]; out = set()
    for y in range(math.floor(min(ys)), math.ceil(max(ys)) + 1):
        for x in range(math.floor(min(xs)), math.ceil(max(xs)) + 1):
            px, py = x + .5, y + .5; inside = False; j = len(pts) - 1
            for i in range(len(pts)):
                (xi, yi), (xj, yj) = pts[i], pts[j]
                if (yi > py) != (yj > py) and px < (xj - xi) * (py - yi) / (yj - yi + 1e-9) + xi: inside = not inside
                j = i
            if inside: out.add((x, y))
    return out


def line(a, b):
    n = max(abs(b[0] - a[0]), abs(b[1] - a[1]), 1)
    return [(round(a[0] + (b[0] - a[0]) * i / n + 1e-6), round(a[1] + (b[1] - a[1]) * i / n + 1e-6)) for i in range(n + 1)]


def thick(a, b, w=2):
    out = set()
    for x, y in line(a, b):
        for i in range(w):
            for j in range(w): out.add((x + i - (w - 1) // 2, y + j - (w - 1) // 2))
    return out


def path(pts, w=1):
    out = set()
    for a, b in zip(pts, pts[1:]): out |= thick(a, b, w) if w > 1 else set(line(a, b))
    return out


def shift(s, dx, dy): return {(x + dx, y + dy) for x, y in s}


def mirror(s, cx): return {(2 * cx - x, y) for x, y in s}


# ---- shading ----
def shade(s, tones, mode='round', light=(-.6, -.8), rim=True, bias=0.):
    """tones = [dark, mid, light, hi] colours. round: lit toward the top left of the shape; 'v' top-to-bottom; 'flat' mid only.
    rim: pixels on the bottom/right edge drop a shade; the top-left-most edge pixels get the highlight."""
    if not s: return {}
    xs = [p[0] for p in s]; ys = [p[1] for p in s]; cx = (min(xs) + max(xs)) / 2; cy = (min(ys) + max(ys)) / 2
    rx = max(1, (max(xs) - min(xs)) / 2); ry = max(1, (max(ys) - min(ys)) / 2); out = {}
    for x, y in s:
        if mode == 'flat': v = .1
        elif mode == 'v': v = -(y - cy) / ry * .8
        else: v = ((x - cx) / rx * light[0] + (y - cy) / ry * light[1])
        v += bias
        t = 3 if v > .95 else 2 if v > .2 else 1 if v > -.6 else 0
        if rim and ((x + 1, y) not in s or (x, y + 1) not in s): t = min(t, 1) if t > 1 else 0
        if t == 3 and not ((x - 1, y) not in s or (x, y - 1) not in s): t = 2
        out[(x, y)] = tones[t]
    return out


class Fig:
    def __init__(s, w, h, top=0): s.w, s.h, s.top, s.c, s.part = w, h + top, top, {}, {}

    def draw(s, px, part=None, edge=False, under=False):
        """px: {(x,y): colour}. edge: a black line where this piece sits over what's already drawn (it reads as in front)."""
        if edge:
            for (x, y) in px:
                for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                    if q not in px and q in s.c and s.part.get(q) != part: s.c[q] = K; s.part[q] = part
        for q, col in px.items():
            if under and q in s.c: continue
            if col is None: s.c.pop(q, None); s.part.pop(q, None); continue
            s.c[q] = col; s.part[q] = part

    def fill(s, shape, col, part=None, edge=False, under=False): s.draw({q: col for q in shape}, part, edge, under)

    def erase(s, shape):
        for q in shape: s.c.pop(q, None); s.part.pop(q, None)

    def stamp(s, rows, x0, y0, pal, part=None, edge=False):
        px = {}
        for j, r in enumerate(rows):
            for i, ch in enumerate(r):
                if ch in '. ': continue
                px[(x0 + i, y0 + j)] = pal[ch] if ch != '_' else None
        s.draw(px, part, edge)

    def outline(s):
        add = {}
        for (x, y) in s.c:
            for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if q not in s.c: add[q] = K
        s.c.update(add)

    def img(s, glow=None):
        im = Image.new('RGBA', (s.w, s.h), (0, 0, 0, 0)); p = im.load()
        T = s.top
        for (x, y), col in s.c.items():
            y += T
            if 0 <= x < s.w and 0 <= y < s.h: p[x, y] = hexrgb(col) + (255,)
        for (x, y), col in (glow or {}).items():            # glows: no outline, drawn last
            y += T
            if 0 <= x < s.w and 0 <= y < s.h:
                if isinstance(col, tuple):                    # (colour, alpha): soft light over what's there
                    c, a = col; b = p[x, y]; rgb = hexrgb(c)
                    if b[3] == 0: p[x, y] = rgb + (int(255 * a),)
                    else: p[x, y] = tuple(min(255, int(b[i] + rgb[i] * a)) for i in range(3)) + (255,)
                else: p[x, y] = hexrgb(col) + (255,)
        return im
