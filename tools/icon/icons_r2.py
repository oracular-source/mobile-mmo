"""Round 2 of the Oren's Heart app icon (board NM1): the owner picked take A (Malrec's eye, red iris kept).
Four variants, each composed on a small pixel canvas and enlarged only by whole numbers (nearest neighbour):
 A1 take A with thick, branching veins creeping in from the eye's corners and edges, and a bloodshot rim;
 A2 Malrec as he really is in the game: his real 31x31 stand frame from js/data/malrec.js (hood, gold trim, the
    one eye, crimson robe front), cropped to hood and chest, with his real floating lantern (idle frame) brought in
    beside his hood, 1 game pixel = 1 icon pixel on an 18 px canvas;
 A3 extreme close-up: the veiny eye fills the icon, the hood's dark edge and gold trim framing it at the top;
 A4 the finale: the eye has left the empty hood and hangs over it, nerve strands trailing down into the dark.
Veins are drawn as clusters (2 px at the root, tapering, with a branch) so they read at 48 px, never single dots.
Colours: Malrec's own (MALREC_BODY.pal), the finale's watching eye (art/palette.md: f #3a1418, F #5a2228,
N #6a2a2e), plus one new tint for the bloodshot rim, q #d8a090 (dirty pink), only in the icon.
"""
import json, math, os, re
from PIL import Image
from icons import bg_canvas, outline, glow, export, rounded, preview, hx, OUT, D

MP = {'k': '#0b0a0f', 'h': '#0e0a0c', 'B': '#2a1d22', 'b': '#160e12', 'L': '#43303a', 'R': '#8a1e24', 'r': '#5a1418',
      'Y': '#f0d070', 'y': '#c9a227', 'o': '#7a5a1a', 'X': '#ff5a2a', 'P': '#fff6e4', 'G': '#e8e0cc', 'T': '#c2b89c',
      'V': '#b02a28', 'v': '#7a1a1c', 'I': '#8a1e24', 'J': '#5a1418', 'Z': '#ff7a3c', 'M': '#6a1e22', 'N': '#2a0a0c',
      'q': '#d8a090', 'f': '#3a1418', 'F': '#5a2228', 'n': '#6a2a2e', 'e': '#ff8a3c'}

class Pix:
    """A canvas with a margin m (for the maskable version), drawing in 'art' coordinates."""
    def __init__(self, n, m, bands, gc):
        self.m = m; self.N = n + 2 * m
        self.im = bg_canvas(self.N, gc[0] + m, gc[1] + m, bands); self.px = self.im.load()
        self.mask = [[0] * self.N for _ in range(self.N)]
    def put(self, x, y, k, solid=False):
        X, Y = x + self.m, y + self.m
        if 0 <= X < self.N and 0 <= Y < self.N:
            self.px[X, Y] = hx(MP[k]) if k in MP else hx(k)
            if solid: self.mask[Y][X] = 1
    def get(self, x, y):
        X, Y = x + self.m, y + self.m
        return self.px[X, Y] if 0 <= X < self.N and 0 <= Y < self.N else None

def draw_eye(P, ecx, ecy, rx, ry, iris_r, veins, rim=True):
    """Almond eye: white ball, shade under, red rim; returns the set of white cells."""
    white = set()
    for y in range(int(ecy - ry - 3), int(ecy + ry + 3)):
        for x in range(int(ecx - rx - 2), int(ecx + rx + 2)):
            dx, dy = x + .5 - ecx, y + .5 - ecy
            lens = ry * (1 - (dx / rx) ** 2)
            if abs(dy) <= lens:
                k = 'P'
                if dy > lens - 1.2: k = 'T' if dy > 0 else 'G'
                elif abs(dx) > rx * .68: k = 'G'
                if rim and (abs(dy) > lens - 1.0 or abs(dx) > rx * .8): k = 'q'     # bloodshot rim
                P.put(x, y, k); white.add((x, y))
            elif abs(dy) <= lens + 1.1 and lens > -0.6: P.put(x, y, 'N' if dy < 0 else 'M')
    for path in veins:                      # each vein: list of (x, y, thick) from the root inward
        for x, y, t in path:
            for dx, dy in ([(0, 0)] if t == 1 else [(0, 0), (0, 1)] if t == 2 else [(0, 0), (0, 1), (1, 0)]):
                if (x + dx, y + dy) in white: P.put(x + dx, y + dy, 'v' if t >= 2 and dy == 0 else 'V')
    # crimson iris, black slit, one ember pixel
    icx = int(ecx)
    for y in range(int(ecy - iris_r - 1), int(ecy + iris_r + 2)):
        for x in range(int(ecx - iris_r - 1), int(ecx + iris_r + 2)):
            dx, dy = x + .5 - ecx, y + .5 - (ecy + .1)
            r = math.hypot(dx * 1.05, dy)
            if r <= iris_r and (x, y) in white: P.put(x, y, 'J' if dy > iris_r * .4 or r > iris_r * .8 else 'I')
    for y in range(int(ecy - iris_r + .5), int(ecy + iris_r + .5)):
        if (icx, y) in white: P.put(icx, y, 'k')
    P.put(icx - 1, int(ecy - iris_r * .5), 'Z')
    return white

# veins for take A's eye (centre 16.5, 14.5, rx 7.6, ry 4.3): roots at the corners and edges, tapering inward
VEINS_A = [
    [(9, 14, 2), (10, 14, 2), (11, 14, 1), (12, 13, 1)], [(10, 15, 1), (11, 16, 1), (12, 16, 1)],   # left corner + branch
    [(11, 12, 1), (12, 12, 1)],
    [(23, 14, 2), (22, 14, 2), (21, 15, 1), (20, 15, 1)], [(21, 13, 1), (20, 12, 1)], [(22, 16, 1), (21, 17, 1)],
    [(14, 11, 2), (14, 12, 1)], [(19, 11, 1), (18, 12, 1)],
    [(13, 18, 1), (14, 17, 1)], [(19, 18, 1), (20, 17, 1)],
]

def hood_and_robe(P, n, cx=16.5):
    m = P.m
    for y in range(2, n + m):
        hw = min(12.2, 0.9 + (y - 2) * 1.05) if y < 23 else 12.2 + (y - 23) * 0.42
        off = -max(0, (8 - y)) * 0.25
        for x in range(-m, n + m):
            d = x + .5 - (cx + off)
            if abs(d) <= hw:
                k = 'B'
                if d <= -hw + 2.1: k = 'L'
                elif d >= hw - 1.1 and y < 23: k = 'y'
                P.put(x, y, k, True)
    P.put(15, 2, 'Y'); P.put(16, 2, 'y'); P.put(15, 3, 'y')
    for y in range(5, 24):
        for x in range(n):
            dx, dy = x + .5 - cx, y + .5 - 14.5
            e = (dx / 9.0) ** 2 + (dy / 7.2) ** 2
            if e <= 1: P.put(x, y, 'h')
            elif e <= 1.32 and dy < 5: P.put(x, y, 'b')
    for x in range(-m, n + m):
        d = x + .5 - cx
        if abs(d) <= 11.5: P.put(x, 23, 'y' if abs(d) < 11 else 'o')
    for y in range(24, n + m):
        w = 1.5 + (y - 24) * 0.95
        for x in range(-m, n + m):
            d = x + .5 - cx
            if abs(d) <= w: P.put(x, y, 'R' if abs(d) > 0.6 else 'Y')
            elif abs(d) <= w + 1: P.put(x, y, 'y')
    P.put(16, 24, 'X'); P.put(16, 27, 'X')

def a1(m=0):
    P = Pix(32, m, [(15.5, '#0e080b'), (12.5, '#170b10')], (16.5, 14))
    hood_and_robe(P, 32)
    draw_eye(P, 16.5, 14.5, 7.6, 4.3, 3.05, VEINS_A)
    outline(P.px, P.N, P.mask, MP['k'])
    return P.im

# ---- A2: the real sprite ----
def malrec_data():
    t = open('/home/claude/mobile-mmo/js/data/malrec.js').read()
    return json.loads(re.search(r'const MALREC_BODY=(\{.*?\});\s*\n', t, re.S).group(1))

def a2(m=0):
    """18x18 window of his real stand frame (sprite rows 0-17, cols 1-18), 1 game pixel = 1 icon pixel; his real
    lantern (idle frame 0) floats beside the hood top, a little closer than in the game (there it hangs ~13 px out)."""
    B = malrec_data(); pal = B['pal']; rows = B['stand']
    n = 18
    P = Pix(n, m, [(9.5, '#0e080b'), (7.5, '#170b10')], (8, 8))
    lan = B['lan']['idle'][0][1]['r']; lx, ly = 13, 1
    glow(P.im, lx + 2.5 + m, ly + 3.5 + m, [(4.5, '#ff8a3c', 24), (3.0, '#ffb060', 36)])
    for y, r in enumerate(rows):
        for x, c in enumerate(r):
            if c != '.' and c in pal and y - 0 < n + m: P.put(x - 1, y, pal[c])
    for y, r in enumerate(lan):
        for x, c in enumerate(r):
            if c != '.' and c in pal: P.put(lx + x, ly + y, pal[c])
    # veinier eye on the sprite's own 7x5 ball (sprite rows 6-10, cols 7-13): red vein pixels at the corners
    for sx, sy in ((8, 9), (13, 8), (12, 6)):
        P.put(sx - 1, sy, MP['V'])
    return P.im

# ---- A3: extreme close-up ----
VEINS_C = [
    [(2, 15, 3), (3, 15, 2), (4, 15, 2), (5, 14, 2), (6, 14, 1), (7, 13, 1), (8, 13, 1)], [(4, 16, 1), (5, 17, 1), (6, 17, 1), (7, 18, 1)],
    [(5, 13, 1), (6, 12, 1), (7, 11, 1)],
    [(29, 16, 3), (28, 16, 2), (27, 16, 2), (26, 15, 2), (25, 15, 1), (24, 14, 1), (23, 14, 1)], [(26, 17, 1), (25, 18, 1), (24, 18, 1)],
    [(26, 13, 1), (25, 12, 1), (24, 11, 1)],
    [(11, 9, 2), (11, 10, 1), (12, 11, 1)], [(20, 9, 2), (20, 10, 1), (19, 11, 1)],
    [(10, 21, 1), (11, 20, 1), (12, 20, 1)], [(21, 21, 1), (20, 20, 1)],
]

def a3(m=0):
    n = 32; P = Pix(n, m, [(30, '#0e080b')], (16, 16))
    # hood framing: the dark inside of the hood fills the icon, its gold-trimmed edge sweeps over the top corners
    for y in range(-m, n + m):
        for x in range(-m, n + m):
            d = math.hypot(x + .5 - 16, (y + .5 - 22) * 1.0)
            if d > 19.5: P.put(x, y, 'L' if x < 16 else 'B')
            elif d > 18.6: P.put(x, y, 'k' if x < 16 else 'y')
            else: P.put(x, y, 'h')
    draw_eye(P, 16, 15.5, 14.5, 7.4, 5.2, VEINS_C)
    return P.im

# ---- A4: the eye leaving the hood (finale) ----
def a4(m=0):
    n = 32; P = Pix(n, m, [(15.5, '#0b0709'), (11.5, '#12080c')], (16, 11))
    # the empty hood below, dark and hollow (no eye in it any more)
    for y in range(17, n + m):
        hw = min(10.5, 2 + (y - 17) * 1.2)
        for x in range(-m, n + m):
            d = x + .5 - 16
            if abs(d) <= hw:
                P.put(x, y, 'L' if d <= -hw + 1.6 else 'y' if d >= hw - 1.0 and y < 28 else 'B', True)
    for y in range(20, n + m):
        for x in range(n):
            dx, dy = x + .5 - 16, y + .5 - 26
            if (dx / 6.0) ** 2 + (dy / 5.0) ** 2 <= 1: P.put(x, y, 'h')
    for x in range(-m, n + m):
        if abs(x + .5 - 16) <= 10: P.put(x, 29, 'y')
    # nerve strands trailing from the eye down into the hood
    for path in ([(13, 17), (12, 18), (12, 19), (11, 20), (11, 21), (12, 22), (12, 23)],
                 [(16, 18), (16, 19), (17, 20), (17, 21), (16, 22), (16, 23), (16, 24)],
                 [(19, 17), (20, 18), (20, 19), (21, 20), (21, 21), (20, 22)]):
        for i, (x, y) in enumerate(path): P.put(x, y, 'n' if i % 3 else 'F'); P.put(x + 1, y, 'f')
    # the eye: a round ball now (out of the hood), flesh rim, veins
    ecx, ecy, R = 16, 10.5, 7.2
    for y in range(2, 19):
        for x in range(7, 26):
            r = math.hypot(x + .5 - ecx, y + .5 - ecy)
            if r <= R + 1.1 and r > R: P.put(x, y, 'f' if y < ecy + 3 else 'F', True)
    white = draw_eye(P, ecx, ecy, 7.2, 7.4, 3.6, [], rim=False)
    for y in range(2, 19):
        for x in range(7, 26):
            r = math.hypot(x + .5 - ecx, y + .5 - ecy)
            if r <= R and (x, y) not in white: P.put(x, y, 'G')
    for y in range(2, 19):
        for x in range(7, 26):
            r = math.hypot(x + .5 - ecx, y + .5 - ecy)
            if R - 1.2 < r <= R: P.put(x, y, 'q' if y < ecy + 2 else 'T')
    for path in ([(9, 10, 2), (10, 10, 2), (11, 10, 1), (12, 9, 1)], [(10, 13, 1), (11, 13, 1), (12, 12, 1)],
                 [(22, 10, 2), (21, 10, 2), (20, 11, 1), (20, 12, 1)], [(21, 7, 1), (20, 8, 1)],
                 [(13, 5, 2), (13, 6, 1), (14, 7, 1)], [(18, 15, 2), (17, 14, 1)], [(11, 7, 1), (12, 7, 1)]):
        for x, y, t in path:
            for dx, dy in ([(0, 0)] if t == 1 else [(0, 0), (0, 1)]):
                P.put(x + dx, y + dy, 'v' if t == 2 and dy == 0 else 'V')
    # iris over the veins again
    for y in range(5, 17):
        for x in range(10, 23):
            dx, dy = x + .5 - ecx, y + .5 - ecy
            r = math.hypot(dx * 1.05, dy)
            if r <= 3.6: P.put(x, y, 'J' if dy > 1.4 or r > 2.9 else 'I')
    for y in range(7, 14): P.put(16, y, 'k')
    P.put(15, 8, 'Z')
    outline(P.px, P.N, P.mask, MP['k'])
    return P.im

VARIANTS = {'A1': a1, 'A2': a2, 'A3': a3, 'A4': a4}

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
        print(t, a.size)
    # real-size check: the four at 48 px (box-averaged from 192, exactly 1/4) on a home-screen colour
    c = Image.new('RGB', (4 * 60 + 12, 60), (20, 24, 36))
    for i, t in enumerate(VARIANTS):
        c.paste(Image.open(f'{OUT}/take{t}-icon-192.png').resize((48, 48), Image.BOX), (6 + i * 60, 6))
    c.save(f'{OUT}/_squint48_r2.png')
    w = [Image.open(f'{OUT}/_work-{t}-x8.png') for t in VARIANTS]
    s = Image.new('RGB', (sum(i.width + 8 for i in w), max(i.height for i in w)), (30, 30, 30)); x = 0
    for i in w: s.paste(i, (x, 0)); x += i.width + 8
    s.save(f'{OUT}/_work_r2.png')
