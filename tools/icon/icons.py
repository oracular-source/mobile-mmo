"""Oren's Heart app icon takes (board NM1, Art 2 helper, Dec 13).
Every take is composed on a small pixel canvas and enlarged only by whole-number nearest-neighbour scaling;
icon sizes that don't divide evenly are padded with the flat background colour (never resampled).
Technique notes from references (pixune game-icon guide, gamineai pixel readability rules):
 1. one focal subject on the strongest value contrast; the background is a flat dark with a soft stepped glow only;
 2. silhouette first: shrink to 1x and squint, drop any detail that doesn't help recognition, group pixels into clusters;
 3. test at the real display size (48 px) next to other icons, not on the big working file.
"""
import math, os, re, json
from PIL import Image, ImageDraw, ImageFont

D = os.path.dirname(os.path.abspath(__file__)); OUT = f'{D}/out'; os.makedirs(OUT, exist_ok=True)
def hx(h, a=255): h = h.lstrip('#'); return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)
BG = '#050507'

def bg_canvas(n, cx, cy, bands):
    """Flat #050507 with stepped (hard-edged) glow rings, outside in."""
    im = Image.new('RGBA', (n, n), hx(BG)); px = im.load()
    for y in range(n):
        for x in range(n):
            d = math.hypot(x + .5 - cx, y + .5 - cy)
            for r, c in bands:
                if d <= r: px[x, y] = hx(c)
    return im

def outline(px, n, mask, col):
    """Put col on every empty pixel that touches mask (4-neighbour)."""
    add = []
    for y in range(n):
        for x in range(n):
            if mask[y][x]: continue
            if any(0 <= x + dx < n and 0 <= y + dy < n and mask[y + dy][x + dx] for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))): add.append((x, y))
    for x, y in add: px[x, y] = hx(col)

# ---------------- Take A: Malrec's hood with the one big white eye ----------------
# Colours are Malrec's own (js/data/malrec.js MALREC_BODY.pal and the eye in tools/malrec_eye.py).
MP = {'k': '#0b0a0f', 'h': '#0e0a0c', 'B': '#2a1d22', 'b': '#160e12', 'L': '#43303a', 'R': '#8a1e24', 'r': '#5a1418',
      'Y': '#f0d070', 'y': '#c9a227', 'o': '#7a5a1a', 'X': '#ff5a2a', 'P': '#fff6e4', 'G': '#e8e0cc', 'T': '#c2b89c',
      'V': '#b02a28', 'I': '#8a1e24', 'J': '#5a1418', 'Z': '#ff7a3c', 'M': '#6a1e22', 'N': '#2a0a0c'}

def take_a(m=0):
    n = 32 + 2 * m; c = 16.5 + m
    im = bg_canvas(n, c, 14 + m, [(15.5, '#0e080b'), (12.5, '#170b10')]); px = im.load()
    put = lambda x, y, k: px.__setitem__((x + m, y + m), hx(MP[k])) if 0 <= x + m < n and 0 <= y + m < n else None
    mask = [[0] * n for _ in range(n)]
    def fill(x, y, k):
        put(x, y, k)
        if 0 <= x + m < n and 0 <= y + m < n: mask[y + m][x + m] = 1
    cx = 16.5
    # hood: a cone from a tip at row 2, flaring to the shoulders; the tip leans a little left like his sprite
    for y in range(2, 32 + m):  # the robe runs on to the edge, also in the wider maskable canvas
        if y < 23: hw = min(12.2, 0.9 + (y - 2) * 1.05)
        else: hw = 12.2 + (y - 23) * 0.42
        off = -max(0, (8 - y)) * 0.25        # lean of the tip
        for x in range(-m, 32 + m):
            d = x + .5 - (cx + off)
            if abs(d) <= hw:
                k = 'B'
                if d <= -hw + 2.1: k = 'L'                  # rim light, left (2 px so it holds at 48 px)
                elif d >= hw - 1.1 and y < 23: k = 'y'      # gold trim, right (as on his hood)
                fill(x, y, k)
    # gold tip
    put(15, 2, 'Y'); put(16, 2, 'y'); put(15, 3, 'y')
    # the hood's dark opening and the eye inside it
    ecx, ecy = cx, 14.5
    for y in range(5, 24):
        for x in range(-m, 32 + m):
            dx, dy = x + .5 - ecx, y + .5 - ecy
            e = (dx / 9.0) ** 2 + (dy / 7.2) ** 2
            if e <= 1: put(x, y, 'h')
            elif e <= 1.32 and dy < 5: put(x, y, 'b')
    for y in range(8, 22):
        for x in range(-m, 32 + m):
            dx, dy = x + .5 - ecx, y + .5 - ecy
            lens = 4.3 * (1 - (dx / 7.6) ** 2)               # almond: pointed corners
            if abs(dy) <= lens:
                k = 'P'
                if dy > lens - 1.2: k = 'T' if dy > 0 else 'G'
                elif abs(dx) > 5.2: k = 'G'
                put(x, y, k)
            elif abs(dy) <= lens + 1.1 and lens > -0.6: put(x, y, 'N' if dy < 0 else 'M')
    # veins (a few red strands from the corners) and the crimson iris with its black slit and one ember pixel
    for x, y in ((10, 14), (11, 14), (11, 13), (22, 15), (21, 15), (21, 16), (12, 16)): put(x, y, 'V')
    for y in range(12, 18):
        for x in range(13, 20):
            dx, dy = x + .5 - ecx, y + .5 - 14.6
            r = math.hypot(dx * 1.05, dy)
            if r <= 3.05: put(x, y, 'J' if dy > 1.2 or r > 2.4 else 'I')
    for y in range(12, 18): put(16, y, 'k')
    put(15, 13, 'Z'); put(17, 13, 'I')
    # collar and the front of his robe: gold band, crimson panel, gold edges, the ember clasp
    for x in range(-m, 32 + m):
        d = x + .5 - cx
        if abs(d) <= 11.5: put(x, 23, 'y' if abs(d) < 11 else 'o')
    for y in range(24, 32 + m):
        w = 1.5 + (y - 24) * 0.95
        for x in range(-m, 32 + m):
            d = x + .5 - cx
            if abs(d) <= w: put(x, y, 'R' if abs(d) > 0.6 else 'Y')
            elif abs(d) <= w + 1: put(x, y, 'y')
    put(16, 24, 'X'); put(16, 27, 'X')
    outline(px, n, mask, MP['k'])
    return im

# ---------------- Take B: the Necromancer in his best Zone 1 gear ----------------
# Real game picture (tools/icon/grab.py -> src/p_qg_cast1.png): Cowl of Quiet Graves, Malrec's Vesper Robe,
# Malrec's Censer-staff, casting pose (purple-lit hand).
def ember_tip(spr):
    px = spr.load(); pts = [(x, y) for y in range(spr.height) for x in range(spr.width)
                            if px[x, y][3] and px[x, y][0] > 200 and 90 < px[x, y][1] < 220 and px[x, y][2] < 110 and y < 8]
    return (sum(p[0] for p in pts) / len(pts) + .5, sum(p[1] for p in pts) / len(pts) + .5)

def glow(im, cx, cy, rings):
    px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            d = math.hypot(x + .5 - cx, y + .5 - cy)
            for r, c, a in rings:
                if d <= r:
                    o = px[x, y]; k = a / 255; t = hx(c)
                    px[x, y] = tuple(int(o[i] * (1 - k) + t[i] * k) for i in range(3)) + (255,)

def take_b(m=0):
    """Whole figure (casting frame) on a 24 px canvas, the feet just off the bottom edge. Behind him a cold
    crypt-green disc a few steps lighter than the night, so his dark robe and purple cowl read as a silhouette."""
    spr = Image.open(f'{D}/src/p_qg_cast1.png').convert('RGBA')
    n = 24 + 2 * m
    im = bg_canvas(n, 11.5 + m, 12 + m, [(11.0, '#0a1011'), (9.6, '#122022'), (7.6, '#1a2e30'), (5.4, '#223b3c')])
    x, y = 2 + m, 1 + m
    tx, ty = ember_tip(spr); glow(im, x + tx, y + ty, [(3.6, '#ff8a2a', 34), (2.0, '#ffb45a', 50)])
    glow(im, x + 3, y + 11, [(2.4, '#b08ae0', 40)])   # the casting hand's purple light
    im.alpha_composite(spr, (x, y))
    return im

# ---------------- Take C: Oren's Heart, the demon heart you chase ----------------
# Drawn at icon size in the finale's demon-soul colours (art/palette.md "Malrec finale": #3a0e0c edge, #5a1418,
# #8a1e24, #ff5a2a core, #2c1420 smoke) plus the eye's flesh/nerve reds (#3a1418, #6a2a2e).
HP = {'k': '#0b0a0f', 'e': '#3a0e0c', '1': '#5a1418', '2': '#8a1e24', '3': '#c8301c', '4': '#ff5a2a', '5': '#ff9a4a',
      '6': '#ffe0a0', 'n': '#6a2a2e', 'f': '#3a1418', 's': '#2c1420', 'S': '#1c0e16'}
def heart_mask(w=22, h=20):
    """Classic heart from the curve (x^2+y^2-1)^3 = x^2 y^3, sampled once per pixel (symmetric, no smoothing)."""
    M = []
    for y in range(h):
        row = []
        for x in range(w):
            X = (x + .5 - w / 2) / (w / 2) * 1.16; Y = -((y + .5) / h * 2.3 - 1.25)
            row.append((X * X + Y * Y - 1) ** 3 - X * X * Y ** 3 <= 0)
        M.append(row)
    return M


def take_c(m=0):
    n = 32 + 2 * m
    im = bg_canvas(n, 16 + m, 16.5 + m, [(15.5, '#0b0609'), (13.0, '#12080c'), (11.0, '#1a0a0f')]); px = im.load()
    w, h = 22, 20; ox, oy = 5 + m, 6 + m; M = heart_mask(w, h)
    inside = lambda x, y: 0 <= x < w and 0 <= y < h and M[y][x]
    for y in range(h):
        for x in range(w):
            if not M[y][x]: continue
            edge = not all(inside(x + a, y + b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            dx, dy = x + .5 - w / 2, y + .5
            k = '2'
            if edge: k = 'e'
            elif (x - 5) ** 2 + (y - 4) ** 2 <= 4.5 or (x - 15) ** 2 + (y - 3) ** 2 <= 2: k = '3'   # light on the lobes
            elif dx + dy * 0.6 > 13.5 or (dx > 7.5) or dy > 15.5: k = '1'                           # shade, lower right
            px[ox + x, oy + y] = hx(HP[k])
    # the ember core burning through from inside (a soul's core colours), and dark nerve strands over it
    for y in range(h):
        for x in range(w):
            if not inside(x, y) or px[ox + x, oy + y] == hx(HP['e']): continue
            r = math.hypot(x + .5 - 10.5, (y + .5 - 9.0) * 1.1)
            k = '6' if r <= 1.3 else '5' if r <= 2.4 else '4' if r <= 3.5 else '3' if r <= 4.6 else None
            if k: px[ox + x, oy + y] = hx(HP[k])
    # vessel stubs between the lobes, and soul smoke rising (the finale's smoke colour)
    for x, y, k in ((9, 1, 'n'), (9, 0, 'n'), (9, -1, 'f'), (10, 0, 'f'), (12, 1, 'f'), (12, 0, 'f'), (13, -1, 'e'),
                    (8, -3, 's'), (9, -4, 's'), (13, -3, 's'), (14, -4, 's'), (13, -5, 's')):
        px[ox + x, oy + y] = hx(HP[k])
    return im

TAKES = {'A': take_a, 'B': take_b, 'C': take_c}

def export(img, size, out):
    """Whole-number nearest-neighbour zoom; pad with the flat corner colour when the size doesn't divide."""
    k = size // img.width; big = img.resize((img.width * k, img.height * k), Image.NEAREST)
    c = Image.new('RGBA', (size, size), img.getpixel((0, 0)))
    c.alpha_composite(big, ((size - big.width) // 2, (size - big.height) // 2)); c.convert('RGB').save(out)

def maskable(fn):
    """Same art with a wider background margin, so the art sits in the centre 80 % circle (Android masks)."""
    base = fn(0).width; m = 0
    while base / (base + 2 * m) > 0.72: m += 1
    return fn(m)

def rounded(img, r):
    mk = Image.new('L', img.size, 0); ImageDraw.Draw(mk).rounded_rectangle((0, 0, img.width - 1, img.height - 1), r, fill=255)
    o = Image.new('RGBA', img.size, (0, 0, 0, 0)); o.paste(img, (0, 0), mk); return o

def preview(tag, icon192):
    """A fake phone home-screen strip at real size (1x = phone points), then x2 by whole numbers."""
    W, H = 4 * 96 + 5 * 24, 96 + 60
    s = Image.new('RGBA', (W, H), hx('#14161c')); d = ImageDraw.Draw(s)
    for y in range(H): d.line((0, y, W, y), fill=hx('#141a24') if y % 2 else hx('#13182a'))  # plain dark wallpaper
    try: font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 12)
    except Exception: font = ImageFont.load_default()
    ic = rounded(Image.open(icon192).convert('RGBA').resize((96, 96), Image.NEAREST), 22)  # 192 -> 96 is exactly 1/2
    labels = ['Mail', "Oren's Heart", 'Photos', 'Maps']
    for i in range(4):
        x = 24 + i * (96 + 24); y = 16
        if i == 1: s.alpha_composite(ic, (x, y))
        else:
            g = Image.new('RGBA', (96, 96), hx('#7a7d84')); s.alpha_composite(rounded(g, 22), (x, y))
        tw = d.textlength(labels[i], font=font); d.text((x + 48 - tw / 2, y + 102), labels[i], font=font, fill=(235, 235, 240, 255))
    s = s.resize((W * 2, H * 2), Image.NEAREST); s.convert('RGB').save(f'{OUT}/preview-{tag}.png')

if __name__ == '__main__':
    for t, fn in TAKES.items():
        a = fn(0)
        a.resize((a.width * 8, a.height * 8), Image.NEAREST).save(f'{OUT}/_work-{t}-x8.png')
        for s in (512, 192, 180): export(a, s, f'{OUT}/take{t}-icon-{s}.png')
        mk = maskable(fn); export(mk, 512, f'{OUT}/take{t}-icon-maskable-512.png')
        preview(t, f'{OUT}/take{t}-icon-192.png')
        print(t, a.size, 'maskable canvas', mk.size)
