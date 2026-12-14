"""Round 3 of the Oren's Heart app icon (board NM1): A3's big veiny eye inside Malrec's FULL hood (A2's real look).
The owner picked A3 (big veiny eye, red iris) but its hood didn't read as Malrec's. So the hood is redrawn from his
real stand frame (js/data/malrec.js MALREC_BODY.stand rows 1-11), bigger and with more detail, keeping its marks:
 - a pointed tip leaning a little left, capped in gold (Y over y);
 - the lit left side (L) and the gold trim (y) down the edge; here trimmed on both sides so it reads as trim at
   icon size, the left trim lit (Y highlights), the right in shade (o inner line);
 - B cloth with b fold creases and an L highlight beside each crease;
 - the dark opening (h) with a dark-red glow (r / N) round the eye, its lip a 1 px b shadow;
 - the gold collar band (yyyy with Y glints and an o lower edge) at the hood's foot, the crimson robe front (R) with
   gold edges, a Y centre stripe and an X ember clasp below it.
No lantern (owner). Eye as in A3: white ball, bloodshot rim (q), thick branching veins (v/V, 2 px at the root),
crimson iris (I/J) with a black slit and one ember pixel (Z).
 R3a hood only (tip to the collar, a hint of shoulders at the corners); R3b hood + collar + top of the robe front;
 R3c the hood tipped (lean to the left like his sprite), the lid lowered and the iris down: the eye glaring down.
Canvas 36 x 36 (1 icon pixel = about 1.3 screen px at 48 px), enlarged only by whole numbers.
"""
import math, os
from PIL import Image
from icons import bg_canvas, outline, export, preview, hx, OUT
from icons_r2 import Pix, MP

def hood(P, tipx, tipy, boty, cx, HW, ow_k=0.62, m=0, endy=None):
    """Malrec's cowl: a pointed tip (at tipx, leaning toward it from the centre line cx), rounded sides that fall
    straight at the foot (a cowl, not a pyramid), a cloth margin with a lit left side and fold creases, gold trim on
    the outer edge, and an oval opening that runs down to the collar. Below boty the cloth goes on over the
    shoulders to endy. Returns the opening's centre x, its centre y and half-width."""
    H = boty - tipy; endy = endy if endy is not None else boty
    otop = tipy + H * 0.34; ocy = tipy + H * 0.62; ow = HW * ow_k
    def geom(y):
        t = min(1, max(0, (y - tipy) / H))
        hw = HW * math.sin(math.pi / 2 * t ** 0.85) + 0.6 + max(0, y - boty) * 0.9
        c = cx + (tipx + .5 - cx) * (1 - t) ** 2
        return c - hw, c + hw
    def oinside(c, y):
        if y < otop: return 99
        if y < ocy:
            e = ((c - cx) / ow) ** 2 + ((y - ocy) / (ocy - otop)) ** 2
            return (math.sqrt(e) - 1) * ow
        return abs(c - cx) - ow * (1 - 0.12 * (y - ocy) / max(1, boty - ocy))
    for y in range(tipy, endy + m + 1):
        xl, xr = geom(y + .5)
        for x in range(int(xl) - 1, int(xr) + 2):
            c = x + .5
            if not (xl <= c <= xr): continue
            dl, dr = c - xl, xr - c
            do = oinside(c, y + .5) if y <= boty else 99
            if y <= tipy + 1: k = 'Y' if dl <= dr else 'y'                    # gold tip
            elif y == tipy + 2: k = 'y'
            elif dl < 1.1: k = 'Y' if y % 4 == 1 else 'y'                      # left trim, lit (glints)
            elif dr < 1.1: k = 'y'                                             # right trim
            elif dr < 2.1: k = 'o'                                             # its inner line, in shade
            elif do < 0: k = 'h'                                               # the opening
            elif do < 1.1: k = 'L' if c < cx else 'b'                          # the lip: lit left, shaded right
            elif dl < 3.1: k = 'L'                                             # lit left cloth
            elif 4.3 <= dl < 5.2 or 4.3 <= dr < 5.2: k = 'b'                   # fold creases along the sides
            elif dr < 4.3: k = 'b' if (x + y) % 2 == 0 and dr > 3 else 'B'
            else: k = 'B'
            P.put(x, y, k, True)
    return cx, ocy, ow

def red_glow(P, cx, cy, rx, ry):
    """The dark-red light the eye throws on the inside of the hood (only over h pixels)."""
    for y in range(int(cy - ry - 4), int(cy + ry + 5)):
        for x in range(int(cx - rx - 4), int(cx + rx + 5)):
            if P.get(x, y) != hx(MP['h']): continue
            e = ((x + .5 - cx) / (rx + 2.6)) ** 2 + ((y + .5 - cy) / (ry + 2.6)) ** 2
            if e <= 1: P.put(x, y, 'N' if e > 0.55 else 'r')

def gen_veins(cx, cy, rx, ry, ir, roots):
    """Branching veins: from a root on the eye's edge (angle, length share) toward the iris; 2 px thick at the root,
    1 px after; one side branch each. Returns [(x, y, thick)] paths for draw_eye."""
    out = []
    for ang, share, br in roots:
        a = math.radians(ang); sx, sy = cx + math.cos(a) * rx * .97, cy + math.sin(a) * ry * .97
        ex, ey = cx + math.cos(a) * (ir + 1.2), cy + math.sin(a) * (ir + 1.2)
        L = math.hypot(ex - sx, ey - sy) * share; n = max(2, int(L * 1.4))
        path = []; seen = set()
        for i in range(n + 1):
            t = i / n; wob = math.sin(t * 5 + ang) * 0.6
            x = sx + (ex - sx) * t * share + wob * math.sin(a); y = sy + (ey - sy) * t * share - wob * math.cos(a) * .5
            p = (int(x), int(y))
            if p in seen: continue
            seen.add(p); path.append((p[0], p[1], 2 if t < .45 else 1))
        out.append(path)
        if br:   # branch from the middle, turned by br degrees
            mx, my, _ = path[len(path) // 2]; b = a + math.pi + math.radians(br); bp = []
            for i in range(1, int(L * .45) + 1):
                q = (int(mx + .5 + math.cos(b) * i), int(my + .5 + math.sin(b) * i * .7))
                if q not in seen: bp.append((q[0], q[1], 1)); seen.add(q)
            out.append(bp)
    return out

def eye(P, cx, cy, rx, ry, ir, veins, iris_dy=0.0, lid=0.0):
    """A3's eye: almond white, bloodshot rim, veins, crimson iris with slit; lid > 0 lowers the upper lid (glare)."""
    white = set()
    for y in range(int(cy - ry - 3), int(cy + ry + 3)):
        for x in range(int(cx - rx - 2), int(cx + rx + 2)):
            dx, dy = x + .5 - cx, y + .5 - cy
            lens = ry * (1 - (dx / rx) ** 2)
            top = -lens * (1 - lid)
            if top <= dy <= lens:
                k = 'P'
                if dy > lens - 1.2: k = 'T'
                if dy > lens - 1.0 or dy < top + 1.0 or abs(dx) > rx * .8: k = 'q'
                P.put(x, y, k); white.add((x, y))
            elif -lens - 1.1 <= dy < top and lens > -0.6: P.put(x, y, 'M' if dy > top - 1.2 and lid else 'N')  # the lid
            elif lens < dy <= lens + 1.1 and lens > -0.6: P.put(x, y, 'M')
    for path in veins:
        for x, y, t in path:
            for dx, dy in ([(0, 0)] if t == 1 else [(0, 0), (0, 1)]):
                if (x + dx, y + dy) in white: P.put(x + dx, y + dy, 'v' if t == 2 and dy == 0 else 'V')
    icy = cy + iris_dy
    for y in range(int(icy - ir - 1), int(icy + ir + 2)):
        for x in range(int(cx - ir - 1), int(cx + ir + 2)):
            dx, dy = x + .5 - cx, y + .5 - icy
            r = math.hypot(dx * 1.05, dy)
            if r <= ir and (x, y) in white: P.put(x, y, 'J' if dy > ir * .45 or r > ir * .78 else 'I')
    sx = int(cx)
    for y in range(int(icy - ir * .8), int(icy + ir * .8) + 1):
        if (sx, y) in white: P.put(sx, y, 'k')
    zx, zy = sx - 1, int(icy - ir * .45)
    if (zx, zy) in white: P.put(zx, zy, 'Z'); P.put(zx, zy + 1, 'I')

def collar(P, y, xl, xr):
    """The gold band at the hood's foot, under the opening (as in his sprite: narrower than the hood)."""
    for x in range(int(xl), int(xr) + 1):
        P.put(x, y, 'Y' if x % 4 == 1 else 'y', True); P.put(x, y + 1, 'o', True)

def robe(P, y0, y1, cx, xl, xr, m):
    """Shoulders and the crimson robe front below the collar."""
    for y in range(y0, y1 + m):
        t = y - y0
        for x in range(int(xl - t * 1.2) - 1, int(xr + t * 1.2) + 2):
            c = x + .5
            if not (xl - t * 1.2 <= c <= xr + t * 1.2): continue
            d = c - cx; w = 1.5 + t * 1.0
            if abs(d) <= 0.6: k = 'Y'
            elif abs(d) <= w: k = 'R' if abs(d) < w - 1.5 or t < 1 else 'r'
            elif abs(d) <= w + 1: k = 'y'
            elif c < xl - t * 1.2 + 2: k = 'L'
            else: k = 'B'
            P.put(x, y, k, True)
    P.put(int(cx), y0, 'X'); P.put(int(cx), y0 + 3, 'X')

N = 36
def build(kind, m=0):
    bands = [(17.5, '#0e080b'), (14.5, '#160a0f')]
    P = Pix(N, m, bands, (18, 17))
    if kind == 'a':   # hood only: tip to the foot of the hood, its cloth running on over the shoulders a little
        ocx, ocy, ow = hood(P, 17, 1, 32, 18, 16.2, endy=N - 1, m=m)
        collar(P, 32, 18 - ow - 1, 18 + ow)
        lid, idy = 0, 0
    elif kind == 'b':  # hood + collar + top of the robe front
        robe(P, 28, N, 18, 6, 30, m)
        ocx, ocy, ow = hood(P, 17, 1, 27, 18, 14.6)
        collar(P, 27, 18 - ow - 1, 18 + ow)
        lid, idy = 0, 0
    else:              # tipped hood (tip well to the left, like his sprite), lid lowered, iris down: glaring down
        ocx, ocy, ow = hood(P, 10, 1, 32, 18.5, 16.2, endy=N - 1, m=m)
        collar(P, 32, 18.5 - ow - 1, 18.5 + ow)
        lid, idy = 0.4, 1.4
    rx = ow - 0.9; ry = rx * 0.52; ir = rx * 0.38; ey = ocy + 1.5
    red_glow(P, ocx, ey, rx, ry)
    v = gen_veins(ocx, ey, rx, ry, ir, [(180, 1, 35), (0, 1, -35), (215, .8, 0), (325, .8, 0), (145, .7, 0), (35, .7, 0), (250, .5, 0), (290, .5, 0)])
    eye(P, ocx, ey, rx, ry, ir, v, iris_dy=idy, lid=lid)
    outline(P.px, P.N, P.mask, MP['k'])
    return P.im

VARIANTS = {'R3a': lambda m=0: build('a', m), 'R3b': lambda m=0: build('b', m), 'R3c': lambda m=0: build('c', m)}

def maskable(fn):
    base = fn(0).width; m = 0
    while base / (base + 2 * m) > 0.72: m += 1
    return fn(m)

if __name__ == '__main__':
    for t, fn in VARIANTS.items():
        a = fn(0)
        a.resize((a.width * 8, a.height * 8), Image.NEAREST).save(f'{OUT}/_work-{t}-x8.png')
        for s in (512, 192, 180): export(a, s, f'{OUT}/take{t}-icon-{s}.png')
        export(maskable(fn), 512, f'{OUT}/take{t}-icon-maskable-512.png')
        preview(t, f'{OUT}/take{t}-icon-192.png')
    c = Image.new('RGB', (3 * 60 + 12, 60), (20, 24, 36))
    for i, t in enumerate(VARIANTS):
        c.paste(Image.open(f'{OUT}/take{t}-icon-192.png').resize((48, 48), Image.BOX), (6 + i * 60, 6))
    c.save(f'{OUT}/_squint48_r3.png')
    w = [Image.open(f'{OUT}/_work-{t}-x8.png') for t in VARIANTS]
    s = Image.new('RGB', (sum(i.width + 8 for i in w), max(i.height for i in w)), (30, 30, 30)); x = 0
    for i in w: s.paste(i, (x, 0)); x += i.width + 8
    s.save(f'{OUT}/_work_r3.png')
