"""CROSSROADS GATE AND TOWN WALL golden example (Art 1, GATE1, Dec 20; owner: "Our own pass on the gate, in the new
no-black-line style"). Pixel pictures at true size. Run from the repo root: python3 tools/gate2/draw.py -> js/data/gate2.js
Gate: coordinates from the gatehouse's top-left tile corner, 6 x 4 tiles, x 0..95, ground line B = 64. Kept from the old one so
walking, light and exits don't move: towers x -2..21 and 74..97, arch middle 48, 30 wide, its crown at y 30, the lamps' glass
at x 24..26 and 69..71, y 37..41. Wall: one 16 px tile per shape (which sides carry on) and four variants.
How it's drawn: no black anywhere, no brick grid. Stones are big, uneven, laid in courses 4-6 px high; each has a lit top and
left, the joint is only the stone's own darker shade, a few stones are a step lighter or darker. Depth comes from seeing the
TOPS: every merlon has a pale cap, the tower's walkway shows behind its front merlons, the wall has a broad lit coping. Light
top left, shadows lean purple, highlights lean warm. References, technique only ("pixel castle gate", top-down castle tilesets)."""
import json, math, os, random

PAL = {'0': '#1b1924', '1': '#2a2834', '2': '#3b3944', '3': '#4c4a54', '4': '#5e5b63', '5': '#73706f', '6': '#8f8a80', '7': '#aba493',
       'a': '#14100f', 'b': '#241a16', 'c': '#3a2a1f', 'd': '#574030', 'e': '#785c42', 'f': '#9c7a54', 'g': '#c49a66',   # passage, wood
       'i': '#23222b', 'j': '#3f3d49', 'k': '#64616c',                                                                   # iron
       'l': '#ffb860', 'm': '#ffe0a0',                                                                                   # light
       'n': '#1c2b1a', 'o': '#2b3f25', 'p': '#3f5a33', 'q': '#577544',                                                   # ivy, moss
       'r': '#1b2238', 's': '#2a3557', 't': '#3b4a75', 'u': '#7c5c1e', 'v': '#b98c2e', 'w': '#e8c868'}                   # banner
B = 64; MID = 48
def ah(*a): return random.Random(hash(a)).random()   # hash of a tuple of ints is stable


class C(dict):
    def p(s, x, y, c): s[(int(x), int(y))] = c
    def r(s, x, y, w, h, c):
        for j in range(h):
            for i in range(w): s.p(x + i, y + j, c)
    def out(s):
        xs = [x for x, _ in s]; ys = [y for _, y in s]; x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
        return dict(ox=x0, oy=y0, rows=[''.join(s.get((x, y), '.') for x in range(x0, x1 + 1)) for y in range(y0, y1 + 1)])


def courses(seed, y0, y1, hs=(4, 5, 5, 6)):
    R = random.Random(seed); out = []; y = y0
    while y < y1: h = min(R.choice(hs), y1 - y); out.append((y, h)); y += h
    if len(out) > 1 and out[-1][1] < 3: a = out.pop(); y, h = out.pop(); out.append((y, h + a[1]))
    return out


def masonry(c, x0, x1, y0, y1, seed, tone=lambda x, y: 0, inside=lambda x, y: True, bend=lambda x: 0):
    """uneven coursed stone; tone shifts the shade (cylinders, shade side), bend drops the courses (round towers)"""
    R = random.Random(seed)
    for n, (y, h) in enumerate(courses(seed, y0, y1)):
        x = x0 - R.randrange(6)
        while x < x1:
            w = R.choice([6, 7, 8, 9, 10, 12]); base = R.choice([3, 3, 3, 4, 4, 2]); chip = R.random() < .3; crack = R.random() < .12
            for yy in range(h):
                for xx in range(w):
                    px = x + xx; py = y + yy + bend(px)
                    if not (x0 <= px < x1) or not inside(px, py): continue
                    k = base
                    if yy == 0: k += 1
                    if xx == 0 and yy < h - 1: k += 1
                    if xx == w - 1 or yy == h - 1: k = base - 1 if base > 2 else 1
                    if chip and xx == 0 and yy == 0: k = base - 1
                    if crack and xx == w // 2 + (yy > h // 2) and 0 < yy < h - 1: k = base - 1
                    c.p(px, py, str(max(1, min(7, round(k + tone(px, py))))))
            x += w


def merlon(c, x, y, w, h, dim=0):
    """a tooth of the battlements with its top showing: pale cap 2 px, face, shaded right side"""
    c.r(x, y, w, 2, str(6 - dim)); c.r(x, y, w - 1, 1, str(7 - dim))
    c.r(x, y + 2, w, h - 2, str(4 - dim)); c.r(x, y + 2, 1, h - 2, str(5 - dim)); c.r(x + w - 1, y + 1, 1, h - 1, str(2 - (dim > 0)))
    c.r(x, y + h - 1, w - 1, 1, str(3 - dim))


def moss(c, spots):
    for x, y, w in spots:
        for i in range(w):
            c.p(x + i, y, 'p' if i % 3 else 'q')
            if i % 2 == 0: c.p(x + i, y + 1, 'o')


def ivy(c, x, y, w, seed, longest=16):
    """leaves in clumps, not stripes: strands of different length, lit upper left, gaps showing stone"""
    R = random.Random(seed)
    for i in range(w):
        n = int(longest * (0.35 + .65 * R.random()) * (1 - abs(i - w / 2) / w))
        for j in range(n):
            if R.random() < .82 - .35 * j / max(1, n): c.p(x + i, y + j, R.choice('oopp' if j > 2 else 'ppq') if i < w * .7 else R.choice('noo'))


def window(c, x, y):
    """round-topped, warm; a stone surround, no black frame"""
    c.r(x - 1, y + 1, 8, 10, '2'); c.r(x, y, 6, 1, '2'); c.r(x, y + 1, 6, 9, 'l'); c.r(x + 1, y + 1, 4, 2, 'm'); c.p(x, y + 1, '2'); c.p(x + 5, y + 1, '2')
    c.r(x + 3, y + 1, 1, 9, 'c'); c.r(x, y + 5, 6, 1, 'c'); c.r(x - 1, y + 10, 8, 1, '6')


def slit(c, x, y):
    c.r(x, y, 2, 9, '0'); c.r(x - 1, y + 3, 4, 2, '0'); c.r(x + 2, y, 1, 3, '5'); c.r(x + 2, y + 5, 1, 4, '5')


def crest(c, x, y):
    """the town's blue and gold, as a small hanging cloth"""
    c.r(x - 1, y - 1, 12, 1, 'u'); c.r(x, y, 10, 11, 's'); c.r(x, y, 1, 11, 't'); c.r(x + 9, y, 1, 11, 'r'); c.r(x + 1, y, 3, 1, 't')
    c.r(x + 4, y + 2, 2, 7, 'v'); c.r(x + 2, y + 4, 6, 2, 'v'); c.p(x + 4, y + 2, 'w'); c.p(x + 2, y + 4, 'w')
    for i in (0, 1, 8, 9): c.pop((x + i, y + 10), None)


def crest_back(c, x, y):   # stone behind the cut corners
    c.r(x, y + 10, 10, 1, '2')


def bracket_lamp(c, x):
    c.r(x - 1, B - 30, 5, 1, 'j'); c.p(x + 1, B - 29, 'j'); c.r(x - 1, B - 28, 5, 1, 'k'); c.r(x - 1, B - 27, 5, 4, 'i'); c.r(x, B - 27, 3, 4, 'l'); c.r(x, B - 27, 3, 1, 'm'); c.r(x - 1, B - 23, 5, 1, 'j')


def arch(c):
    r = 15; top = B - 34; cy = top + r
    half = lambda y, q: q if y >= cy else (math.sqrt(max(0, q * q - (cy - y - .5) ** 2)))
    # ring of wedge stones, 4 px, each its own shade, the keystone tallest
    for y in range(top - 5, B):
        for x in range(MID - 20, MID + 20):
            dx = x + .5 - MID; dy = cy - y - .5
            d = math.hypot(dx, dy) if dy > 0 else abs(dx)
            if r <= d < r + 4:
                if dy > 0: k = int((math.atan2(dy, dx) / math.pi) * 11); a = (math.atan2(dy, dx) / math.pi * 11) % 1; joint = a < .12
                else: k = 20 + (y - cy) // 5 + (100 if dx > 0 else 0); joint = (y - cy) % 5 == 4
                s = 5 if ah(k, 7) < .6 else 4
                if dx < 0 and d >= r + 3: s += 1
                if dx > 0 and d >= r + 3: s -= 1
                c.p(x, y, '2' if joint else str(s))
    c.r(MID - 3, top - 6, 6, 7, '5'); c.r(MID - 3, top - 6, 5, 1, '7'); c.r(MID - 3, top - 5, 1, 6, '6'); c.r(MID + 2, top - 5, 1, 6, '3')
    # the passage: dark under the vault, flagstones lit from the square
    for y in range(top, B):
        for x in range(MID - r, MID + r):
            if abs(x + .5 - MID) > half(y, r): continue
            t = (y - top) / 34; edge = r - abs(x + .5 - MID)
            col = 'a' if t < .42 else 'b' if t < .6 else 'c' if t < .7 else 'd'
            if t >= .7:
                row = int((y - top - 24) // 3); off = 3 if row % 2 else 0
                col = 'c' if (y - top - 24) % 3 == 2 or (x + off) % 8 == 0 else ('e' if edge > 5 else 'd')
                if 7 < edge and row in (1, 2) and col == 'e': col = 'f' if edge < 11 else 'g'
            c.p(x, y, col)
    # portcullis, drawn up: two bars and its row of spikes
    for y in (top + 4, top + 5):
        for x in range(MID - 13, MID + 13):
            if abs(x + .5 - MID) < half(y, r) - 1: c.p(x, y, 'k' if y == top + 4 else 'j')
    for x in range(MID - 10, MID + 11, 4): c.r(x, top + 1, 1, 7, 'j'); c.p(x, top + 7, 'k'); c.p(x, top + 8, 'k')
    # doors folded back against the sides
    for sd in (-1, 1):
        x = MID - r if sd < 0 else MID + r - 5
        for y in range(top + 13, B - 1):
            for i in range(5): c.p(x + i, y, ('e' if sd > 0 else 'd') if i in (1, 3) else 'c')
        for y in (top + 16, top + 27): c.r(x, y, 5, 1, 'j')
        c.p(x + (3 if sd < 0 else 1), top + 21, 'v'); c.p(x + (3 if sd < 0 else 1), top + 22, 'u')


def curtain(c, top, seed, teeth=True):
    """the wall between the towers with its walkway and teeth"""
    masonry(c, 20, 76, top + 3, B, seed, tone=lambda x, y: -.6 if x < 25 else 0)
    c.r(20, top - 3, 56, 3, '1'); c.r(20, top, 56, 2, '6'); c.r(20, top, 40, 1, '7'); c.r(20, top + 2, 56, 1, '2')
    if teeth:
        for i in range(5): merlon(c, 24 + i * 10, top - 7, 7, 8)


def square_tower(c, x, seed, top=4, shade=0, broken=False):
    w = 24
    masonry(c, x, x + w, top, B, seed, tone=lambda px, py: shade + (1 if px < x + 2 else -1 if px >= x + w - 3 else 0) + (.4 if py < 26 else 0))
    c.r(x - 1, B - 6, w + 2, 6, '3'); c.r(x - 1, B - 6, w + 1, 1, '6'); c.r(x + w - 1, B - 5, 2, 5, '2')   # foot
    for i in (5, 12, 18): c.r(x + i, B - 5, 1, 5, '2')
    c.r(x - 1, B - 1, w + 2, 1, '1')
    if broken: return
    # the platform seen from above: far teeth, the dark walkway, the near parapet on little corbels
    for i in range(3): merlon(c, x + i * 9, top - 15, 6, 5, 1)
    c.r(x - 1, top - 10, w + 2, 5, '1'); c.r(x + 1, top - 9, w - 5, 2, '2'); c.r(x - 1, top - 10, 2, 5, '5'); c.r(x + w - 1, top - 10, 2, 5, '2')
    for i in range(3): merlon(c, x - 1 + i * 10, top - 9, 6 if i < 2 else 6, 8)
    c.r(x - 1, top - 2, w + 2, 2, '6'); c.r(x - 1, top - 2, w - 2, 1, '7'); c.r(x - 1, top, w + 2, 1, '4'); c.r(x, top + 1, w, 1, '1')
    for i in range(x, x + w - 1, 4): c.r(i, top + 1, 2, 2, '4')


def round_tower(c, x, seed, top=6):
    w = 26; cx = x + w / 2
    f = lambda px: (px + .5 - cx) / (w / 2)
    def tone(px, py):   # lit band left of the middle, then it rolls off to the right a little at a time, checkered at the steps
        v = f(px); t = .9 - 1.9 * abs(v + .4) ** 1.5 if v > -.4 else .9 - 1.6 * abs(v + .4)
        return t - (.25 if (px + py) % 2 else 0)
    bend = lambda px: round(2.4 * math.sqrt(max(0, 1 - f(px) ** 2)))
    masonry(c, x, x + w, top - 2, B, seed, tone=tone, inside=lambda px, py: py < B - 2 + bend(px) - 1, bend=bend)
    W = w + 4; X = x - 2; g = lambda px: (px + .5 - cx) / (W / 2); bd = lambda px: round(3 * math.sqrt(max(0, 1 - g(px) ** 2)))
    for px in range(X, X + W):   # flared parapet, its walkway an oval seen from above
        q = math.sqrt(max(0, 1 - g(px) ** 2)); hi = 1 if g(px) < .1 else 0
        for py in range(round(top - 7 - 5 * q), round(top - 7 + 4 * q) + 1): c.p(px, py, '1' if g(px) > -.75 else '2')
        for k in range(7): c.p(px, top - 7 + bd(px) + k, str(max(2, (6 if k == 0 else 4 if k < 5 else 2) + (hi if k < 5 else 0) - (1 if g(px) > .6 else 0))))
        if (px - X) % 4 < 2: c.p(px, top + bd(px), '4' if g(px) < .5 else '3')
        else: c.p(px, top + bd(px), '1')
    for a, dim in ((-.62, 1), (0, 1), (.62, 1)): merlon(c, round(cx + a * W / 2 - 2), round(top - 16 + 4 * abs(a)), 5, 5, dim)
    for a in (-.8, -.27, .27, .8): merlon(c, round(cx + a * W / 2 - 3), round(top - 14 + 3 * math.sqrt(1 - a * a)), 6, 8, 1 if a > .7 else 0)


def take_A():
    """A: the gate you know in proper stone: square towers, platforms you can see the top of, a cloth crest"""
    c = C(); curtain(c, 14, 31); arch(c); crest_back(c, 43, 17); crest(c, 43, 13)
    for x, s in ((-2, 41), (74, 57)):
        square_tower(c, x, s); slit(c, x + 11, 12); window(c, x + 9, 29)
    for x in (24, 69): bracket_lamp(c, x)
    ivy(c, 23, 17, 8, 3, 17); ivy(c, 88, 40, 9, 9, 14); moss(c, [(0, B - 7, 5), (14, B - 7, 4), (78, B - 7, 6), (31, 13, 4), (62, 13, 3), (76, 2, 5)])
    return c.out()


def take_B():
    """B: round drum towers: the shading rolls round them, flared tops"""
    c = C(); curtain(c, 16, 33); arch(c); crest_back(c, 43, 18); crest(c, 43, 14)
    for x, s in ((-4, 43), (74, 59)):
        round_tower(c, x, s); slit(c, x + 11, 15); window(c, x + 9, 31)
    for x in (24, 69): bracket_lamp(c, x)
    ivy(c, 64, 18, 7, 5, 14); ivy(c, 76, 44, 8, 11, 12); moss(c, [(0, B - 4, 6), (86, B - 4, 6), (33, 15, 4)])
    return c.out()


def take_C():
    """C: an old gate that has seen trouble: the right tower's top came down and was patched with timber, ivy has the wall"""
    c = C(); curtain(c, 14, 35, teeth=False)
    for i, h in enumerate((8, 8, 5, 8, 3)):   # teeth, two of them worn down
        merlon(c, 24 + i * 10, 15 - h, 7, h)
    arch(c); crest_back(c, 43, 17); crest(c, 43, 13); c.p(50, 23, '2'); c.p(51, 22, '2'); c.p(49, 22, 'r')
    square_tower(c, -2, 41); slit(c, 9, 12); window(c, 7, 29)
    square_tower(c, 74, 61, top=14, broken=True)
    R = random.Random(8)
    for x in range(74, 98):   # the broken edge, stepped like stones, pale where it broke
        h = [0, 0, 3, 3, 3, 6, 6, 5, 5, 8, 8, 8, 6, 6, 3, 3, 4, 4, 4, 1, 1, 1, 0, 0][x - 74]
        for y in range(14 - h, 14): c.p(x, y, '4' if x < 90 else '3')
        c.p(x, 14 - h, '6'); c.p(x, 15 - h, '5')
    # timber lookout built over it: four posts, a plank rail, a small lean-to of shingles
    for x in (76, 94): c.r(x, -9, 2, 24, 'd'); c.r(x, -9, 1, 24, 'e')
    c.r(74, 3, 24, 2, 'e'); c.r(74, 3, 24, 1, 'f'); c.r(74, 5, 24, 1, 'c')
    for x in range(78, 94, 4): c.r(x, 5, 3, 5, 'd'); c.r(x, 5, 1, 5, 'e')
    for y in range(-16, -6):
        a = 73 + (-7 - y) // 3; b = 99 - (-7 - y) // 3; row = (y + 16) // 3; ry = (y + 16) % 3
        for x in range(a, b):
            c.p(x, y, 'c' if ry == 2 or (x + row * 3) % 6 == 0 else ('e' if ry == 0 else 'd'))
    c.r(76, -17, 20, 1, 'f'); c.r(73, -6, 26, 1, 'b')
    slit(c, 85, 19); window(c, 83, 31)
    for x in (24, 69): bracket_lamp(c, x)
    ivy(c, 22, 15, 9, 3, 24); ivy(c, 62, 16, 8, 6, 14); ivy(c, 74, 22, 9, 12, 22); ivy(c, 0, 44, 8, 14, 12)
    moss(c, [(0, B - 7, 6), (78, B - 7, 8), (31, 13, 4), (80, 13, 3), (90, 14, 4)])
    return c.out()


def wall(n, s, e, w, v):
    """one tile of town wall: a broad lit coping (6 px deep) over a 10 px face; runs up and down show only the top. Nothing rises
    more than 1 px over the tile: where two maps join (js/join.js) the picture is cut on the tile line, so taller tops break."""
    c = C(); R = random.Random(n * 8 + s * 4 + e * 2 + w + v * 97 + 5); hz = e or w or not (n or s)
    L = 0 if w else 3; X = 16 if e else 13
    def face(a, b):
        for (y, h), J in zip(((6, 4), (10, 3), (13, 2)), ((5, 12), (1, 9), (6, 13))):   # a stone always runs across the tile's edge
            j = [q + R.choice([-1, 0, 0, 1]) for q in J]; mid = R.choice([2, 3, 3, 4]); cut = R.random() < .2
            for x in range(a, b):
                base = 3 if (x < j[0] or x > j[1]) else mid
                for yy in range(h):
                    q = base + (1 if yy == 0 else 0) + (1 if (x == j[0] + 1 or x == j[1] + 1) and yy < h - 1 else 0)
                    if yy == h - 1 or x in j: q = base - 1 if base > 2 else 1
                    if cut and x == j[0] + 4 and 0 < yy < h - 1: q = base - 1
                    c.p(x, y + yy, str(q))
        c.r(a, 15, b - a, 1, '1')
        if a: c.r(a, 6, 1, 9, '5')
        if b < 16: c.r(b - 1, 6, 1, 9, '2')
    def cope(a, b):
        j = 6 + R.randrange(4)
        c.r(a, -1, b - a, 6, '5'); c.r(a, -1, b - a, 1, '7'); c.r(a, 0, b - a, 1, '6'); c.r(a, 4, b - a, 1, '4'); c.r(a, 5, b - a, 1, '1')
        c.r(j, 0, 1, 5, '3'); c.r(j + 1, 0, 1, 4, '6')
        for _ in range(2): c.p(a + R.randrange(b - a), 1 + R.randrange(3), R.choice('46'))
        if a: c.r(a, -1, 1, 6, '6')
        if b < 16: c.r(b - 1, 0, 1, 5, '3')
    def run(y0, y1, joints):
        for y in range(y0, y1): c.r(3, y, 10, 1, '5'); c.p(3, y, '7'); c.p(4, y, '6'); c.p(11, y, '4'); c.p(12, y, '2')
        for y in joints: c.r(4, y, 8, 1, '3'); c.r(4, y + 1, 7, 1, '6')
    if hz: face(L, X)
    if n or s:
        if not s and not hz: face(3, 13)
        run(-1, 16 if s else 6, (2 + R.randrange(3), 10 + R.randrange(3)) if s else (1,))
        if not n: c.r(3, -1, 10, 1, '7')
        if not s and not hz: c.r(3, 5, 10, 1, '1')
    if hz: cope(L, X)
    if hz and s: run(5, 16, (9,))                              # the turn: the run goes on down over the face
    if v == 1: moss(c, [(L + 2, 1, 4)])
    if v == 3 and hz and not s: ivy(c, 5, 2, 8, 20 + e + w, 12)
    return c.out()


def main():
    root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    takes = {'A': take_A(), 'B': take_B(), 'C': take_C()}
    walls = {f'{m:x}{v}': wall(m & 1, m >> 1 & 1, m >> 2 & 1, m >> 3 & 1, v) for m in range(16) for v in range(4)}
    open(os.path.join(root, 'js/data/gate2.js'), 'w').write(
        "// GATE1 crossroads gate and town wall (Art 1, Dec 20): pictures made by tools/gate2/draw.py (do not hand-edit).\n"
        "// takes: the gatehouse; walls: one tile per shape (hex: 1 north, 2 south, 4 east, 8 west carry on) and variant 0-3.\n"
        'const GATE2=' + json.dumps({'pal': PAL, 'takes': takes, 'walls': walls}, separators=(',', ':')) + ';\n')
    from PIL import Image
    im = Image.new('RGB', (360, 104), (38, 36, 28))
    def put(t, X, Y):
        for y, r in enumerate(t['rows']):
            for x, ch in enumerate(r):
                if ch != '.' and 0 <= X + t['ox'] + x < 360: im.putpixel((X + t['ox'] + x, Y + t['oy'] + y), tuple(int(PAL[ch][i:i + 2], 16) for i in (1, 3, 5)))
    for n, k in enumerate('ABC'):
        X = 14 + n * 118; put(walls['c' + str(n)], X - 16, 78); put(walls['c3'], X + 96, 78); put(takes[k], X, 30)
    os.makedirs('/tmp/gs', exist_ok=True); im.resize((1800, 520), 0).save('/tmp/gs/gate.png')


if __name__ == '__main__': main()
