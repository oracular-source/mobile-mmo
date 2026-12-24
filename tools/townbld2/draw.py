"""TOWN 1 FORGE AND BANK in the no-black-line style (Art 2, LINES1, Dec 23; owner: "let's get rid of all of the black ...
use that style"). Pixel pictures at true size, a love pass on today's two code-drawn buildings, not new buildings.
Run from the repo root: python3 tools/townbld2/draw.py -> js/data/townbld2.js (+ /tmp/townbld2_sheet.png, 6x, not shipped).
Coordinates are from the object's top-left tile corner (X, Y), the same as drawObj; the ground shadow stays in code.

FORGE, 4 x 2 tiles (x 0..63, ground line B = 32). Kept from the old drawing so nothing in play moves: posts x 1..4 and
60..63, the hearth x 4..24 from y 13 down (hitbox [0,8,24,32]), the firebox's coals on y 24..26 round x 14 (A.flames
x+14, y+26; A.lights x+14, y+24), the chimney x 11..18 up to y -22, the quench barrel x 57..64 from y 20 (hitbox
[56,20,64,32]), the roof over y -10..8. Between the posts it stays open: you walk in under the awning.
BANK, 5 x 3 tiles (x 0..79, B = 48). Same temple front: slate roof back to y -28 with a gold ridge, pediment apex y -20 with
the coin at (40, -8), cornice y 0..8, four columns centred x 12, 30, 49, 67 (mirrored), windows x 17..25 and 54..62, bronze doors
x 33..46 from y 15, three steps from y 39. Its lamp light (x+24, y+40) is unchanged.
How it's drawn (rulebook, area-rules.md): no black anywhere; each material's edge is its own darkest shade; light from the
top left; 3 shades + a highlight; shadows lean purple. Shingles and stones are uneven, each with a lit top and left, the
joint only a step darker and not on every one. References, technique only: "pixel blacksmith", "video game blacksmith
forge", "pixel bank building", the gate and gem stall golden examples."""
import json, math, os, random

PAL = {'0': '#1b1924', '1': '#2a2834', '2': '#3b3944', '3': '#4c4a54', '4': '#5e5b63', '5': '#73706f', '6': '#8f8a80', '7': '#aba493',  # town stone (gate)
       'h': '#17131c', 'H': '#221c28',                                                            # shade
       'e': '#241812', 'd': '#3e2c1e', 'b': '#5e422a', 'B': '#7a583a', 'L': '#9a7550',               # wood
       'f': '#26130e', 'F': '#2e120a', 'k': '#5a1e0a', 'K': '#7a2a0c', 'c': '#e0602a', 'C': '#ffb840', 'y': '#ffe0a0', 'n': '#a8704a',  # fire
       'i': '#23222b', 'j': '#3f3d49', 'J': '#64616c',                                              # iron
       'w': '#132028', 'x': '#22404e', 'X': '#4a7480',                                              # water
       'm': '#2b3f25', 'M': '#3f5a33',                                                              # moss
       'g': '#6e4c1c', 'G': '#b08434', 'Y': '#e8c868', 'W': '#fff2b0',                              # gold
       'o': '#3a2414', 'O': '#5a3a18', 'p': '#8a5e28', 'P': '#b4803e',                              # bronze
       'l': '#ffb860', 'Z': '#c87a38',                                                              # lamplight
       # pale bank limestone, dark edge to warm highlight (shadows purple)
       'A': '#3a3646', 'D': '#56526a', 'E': '#7a7690', 'I': '#9e9aae', 'N': '#c0bccc', 'Q': '#dcd8e4', 'R': '#f0ebe6',
       # slate (forge A, bank), edge to highlight
       'q': '#1e1d2a', 'r': '#2a2a3a', 's': '#363850', 't': '#454a64', 'u': '#58607c', 'U': '#727a92',
       # wooden shakes (forge B)
       'S': '#2c1d16', 'T': '#402a1e', 'V': '#56392a', 'a': '#6c4a34', 'v': '#865e42', 'z': '#a27852'}
SLATE = 'qrstuU'; SHAKE = 'STVavz'; STONE = '1234567'; LIME = 'ADEINQR'


class C(dict):
    def p(s, x, y, c): s[(int(x), int(y))] = c
    def r(s, x, y, w, h, c):
        for j in range(h):
            for i in range(w): s.p(x + i, y + j, c)
    def out(s):
        xs = [x for x, _ in s]; ys = [y for _, y in s]; x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
        return dict(ox=x0, oy=y0, rows=[''.join(s.get((x, y), '.') for x in range(x0, x1 + 1)) for y in range(y0, y1 + 1)])


def shingles(c, keys, y0, y1, span, seed, tone=lambda x, y: 0, ch=3, widths=(4, 5, 5, 6, 7)):
    """courses of uneven shingles: lit top row and left edge, the bottom row and the joint only a step darker"""
    R = random.Random(seed); top = len(keys) - 1
    for n, y in enumerate(range(y0, y1, ch)):
        a, b = span(y); x = a - R.randrange(5)
        while x <= b:
            w = R.choice(widths); base = R.choice([2, 2, 3, 3, 3, 1]); joint = R.random() < .6
            for yy in range(min(ch, y1 - y)):
                for xx in range(w):
                    px = x + xx; py = y + yy; aa, bb = span(py)
                    if not (aa <= px <= bb): continue
                    k = base + (1 if yy == 0 else 0) + (1 if xx == 0 and yy < ch - 1 else 0)
                    if yy == ch - 1: k = base - 1
                    if joint and xx == w - 1 and yy < ch - 1: k = base - 1
                    c.p(px, py, keys[max(0, min(top, round(k + tone(px, py))))])
            x += w


def masonry(c, keys, x0, x1, y0, y1, seed, tone=lambda x, y: 0, hs=(3, 4, 4, 5), ws=(4, 5, 6, 7, 8)):
    R = random.Random(seed); y = y0; top = len(keys) - 1
    while y < y1:
        h = min(R.choice(hs), y1 - y); x = x0 - R.randrange(4)
        while x < x1:
            w = R.choice(ws); base = R.choice([2, 3, 3, 3, 4])
            for yy in range(h):
                for xx in range(w):
                    px = x + xx
                    if not (x0 <= px < x1): continue
                    k = base + (yy == 0) + (xx == 0 and yy < h - 1)
                    if xx == w - 1 or yy == h - 1: k = base - 1
                    c.p(px, y + yy, keys[max(0, min(top, round(k + tone(px, y + yy))))])
            x += w
        y += h


# ---------------------------------------------------------------- FORGE
def forge(keys, seed, shakes=False):
    c = C()
    # posts (left one mostly behind the hearth), knee braces up to the eave beam
    for x in (1, 60):
        c.r(x, 8, 4, 24, 'b'); c.r(x, 8, 1, 24, 'B'); c.r(x + 1, 8, 1, 24, 'L' if x == 1 else 'B'); c.r(x + 3, 8, 1, 24, 'd')
        c.r(x, 31, 4, 1, 'e')
    for i in range(5):
        c.p(5 + i, 15 - i, 'B'); c.p(5 + i, 16 - i, 'd')          # left brace (behind the hearth's top, lit side)
        c.p(59 - i, 15 - i, 'b'); c.p(59 - i, 16 - i, 'e')        # right brace
    # eave beam under the roof's front edge, and its shadow line
    c.r(0, 8, 64, 2, 'b'); c.r(0, 8, 64, 1, 'B'); c.r(0, 8, 20, 1, 'L'); c.r(0, 10, 64, 1, 'd')
    for x in (0, 63): c.r(x, 8, 1, 3, 'd')
    # the smith's tools hung from the beam: tongs, a hammer, two horseshoes
    c.r(30, 11, 1, 6, 'j'); c.r(32, 11, 1, 6, 'i'); c.p(31, 11, 'J'); c.p(30, 11, 'J'); c.r(30, 17, 1, 1, 'i'); c.p(32, 17, 'i')
    c.r(38, 11, 1, 5, 'B'); c.r(36, 16, 5, 2, 'j'); c.r(36, 16, 2, 1, 'J'); c.p(40, 17, 'i')
    for x in (45, 51):
        c.p(x + 1, 11, 'i'); c.r(x, 12, 1, 3, 'J'); c.r(x + 3, 12, 1, 3, 'j'); c.p(x + 1, 12, 'J'); c.p(x + 2, 12, 'j'); c.p(x, 15, 'j'); c.p(x + 3, 15, 'i')
    # roof: a sloped face seen from above, narrowing to its ridge; the front edge hangs over the beam
    span = lambda y: (-4 + round(3 * (5 - y) / 15), 67 - round(3 * (5 - y) / 15))
    if shakes:
        shingles(c, keys, -10, 5, span, seed, ch=3, widths=(3, 3, 4, 4, 5),
                 tone=lambda x, y: (.7 if x < 14 else 0) - (.6 if x > 52 else 0) + (.4 if y < -6 else 0))
    else:
        shingles(c, keys, -10, 5, span, seed, ch=3,
                 tone=lambda x, y: (.7 if x < 14 else 0) - (.6 if x > 52 else 0) + (.4 if y < -6 else 0))
    for y in range(-10, 5):
        a, b = span(y); c.p(a, y, keys[3]); c.p(b, y, keys[0])
    c.r(-1, -11, 66, 1, keys[4]); c.r(-1, -11, 30, 1, keys[5]); c.r(64, -11, 1, 1, keys[2])    # ridge cap, lit
    c.r(-4, 5, 72, 1, keys[2]); c.r(-4, 6, 72, 2, keys[1]); c.r(-4, 7, 72, 1, keys[0])        # the hanging eave in shade
    for x in range(-4, 68, 5): c.p(x, 6, keys[0])
    c.r(-4, 5, 20, 1, keys[3])
    # soot round the chimney's foot and a little moss where the rain runs off the right side
    R = random.Random(seed + 7)
    for y in range(-9, 2):
        for x in range(8, 23):
            d = abs(x - 14.5) / 8 + abs(y + 6) / 9
            if (x, y) in c and R.random() < .75 - d * .7: c.p(x, y, keys[max(0, keys.index(c[(x, y)]) - 1)])
    for x, y, w in ((48, 3, 5), (55, 1, 4), (40, 4, 3), (60, 3, 3)):
        for i in range(w): c.p(x + i, y, 'M' if i % 2 == 0 else 'm')
    # chimney: rough stone rising out of the roof, capped, with a warm-dark mouth
    masonry(c, STONE, 11, 19, -20, -6, seed + 3, tone=lambda x, y: (1 if x < 13 else -1 if x > 17 else 0) - .3, hs=(3, 3, 4), ws=(3, 4, 5))
    c.r(11, -6, 8, 1, keys[0])                                    # where it meets the roof
    c.r(10, -23, 10, 3, '5'); c.r(10, -23, 9, 1, '7'); c.r(10, -22, 1, 2, '6'); c.r(19, -22, 1, 2, '3'); c.r(10, -20, 10, 1, '2')
    c.r(12, -22, 6, 1, 'F'); c.r(13, -22, 4, 1, 'f')
    # the hearth: a stone block, its top showing, an arched firebox you look into
    masonry(c, STONE, 4, 25, 16, 32, seed + 5, tone=lambda x, y: (.8 if x < 7 else -.8 if x > 22 else 0) + (.4 if y > 26 else 0))
    c.r(4, 13, 21, 3, '6'); c.r(4, 13, 20, 1, '7'); c.r(24, 13, 1, 3, '4'); c.r(4, 15, 21, 1, '4')    # top slab
    for x in (9, 16, 21): c.p(x, 14, '5')
    c.r(4, 31, 21, 1, '1')
    # the firebox: recess, arch of lit wedge stones, soot, glow, coals, lit sill (flame goes on the coals at x 14, y 26)
    c.r(9, 18, 11, 9, 'f'); c.r(10, 17, 9, 1, 'f')
    c.r(8, 18, 1, 9, '2'); c.r(20, 18, 1, 9, '2'); c.r(9, 16, 11, 1, '6'); c.r(9, 16, 4, 1, '7'); c.p(8, 17, '6'); c.p(20, 17, '4')
    for x in (11, 14, 17): c.p(x, 16, '4')
    c.p(9, 17, '5'); c.p(19, 17, '3')
    c.r(10, 20, 9, 2, 'F'); c.r(9, 22, 11, 2, 'k'); c.r(9, 21, 1, 3, 'k'); c.r(19, 21, 1, 3, 'F')
    c.r(9, 24, 11, 3, 'K')
    for x, y in ((10, 24), (13, 25), (16, 24), (11, 26), (15, 26), (18, 25)): c.r(x, y, 2, 1, 'c')
    c.r(12, 25, 2, 1, 'C'); c.p(16, 25, 'C'); c.p(14, 24, 'y')
    c.r(8, 27, 13, 2, '5'); c.r(8, 27, 13, 1, '7'); c.r(10, 27, 9, 1, 'n'); c.r(8, 29, 13, 1, '2')
    # quench barrel in front of the right post: staves, two iron hoops, dark water lit by a glint
    for y in range(20, 32):
        for x in range(57, 65):
            c.p(x, y, 'B' if x == 57 else 'L' if x == 58 else 'd' if x in (61, 64) else 'b')
    c.r(57, 20, 8, 2, 'e'); c.r(58, 20, 6, 1, 'w'); c.r(58, 21, 5, 1, 'x'); c.r(58, 20, 2, 1, 'X')
    c.r(57, 19, 8, 1, 'L'); c.p(64, 19, 'b'); c.r(57, 22, 8, 1, 'd')
    for y in (23, 29): c.r(57, y, 8, 1, 'j'); c.p(57, y, 'J'); c.p(58, y, 'J'); c.p(64, y, 'i')
    c.r(57, 31, 8, 1, 'e')
    return c.out()


# ---------------------------------------------------------------- BANK
def bank():
    c = C(); W, B, cx = 80, 48, 40; st, top, pb = 39, 8, 0
    # slate roof running back from the pediment: left half lit, right half in shade, a gold ridge straight up
    span = lambda y: (2, 77)
    shingles(c, SLATE, -27, 0, span, 41, tone=lambda x, y: .6 if x < cx else -.7)
    c.r(2, -28, 76, 1, 'u'); c.r(2, -28, 38, 1, 'U'); c.r(1, -28, 1, 29, 's'); c.r(78, -28, 1, 29, 'q')
    c.r(39, -28, 2, 9, 'G'); c.r(39, -28, 1, 9, 'Y'); c.r(38, -28, 1, 9, 'g'); c.r(41, -28, 1, 9, 'g'); c.p(39, -28, 'W')
    # pediment: raking cornice round a recessed tympanum
    for yy in range(20):
        y = -20 + yy; H = round(39 * yy / 19) + 1
        Ht = round(39 * (yy - 3) / 19) - 1 if yy >= 3 else -1
        for x in range(cx - H, cx + H):
            dx = x + .5 - cx; inner = abs(dx) < Ht
            if inner:
                edge = abs(dx) > Ht - 2 and dx < 0 or yy == 3 + (abs(dx) < 4)
                k = 'E' if edge else 'I'
                if (yy in (9, 15)) and abs(dx) < Ht - 2: k = 'E'
            else:
                outer = abs(dx) > H - 1.5
                k = ('R' if outer else 'Q') if dx < 0 else ('N' if outer else 'I')
                if abs(dx) <= Ht + 1 and yy >= 3: k = 'D' if dx > 0 else 'E'   # the band's inner lip
            c.p(x, y, k)
    # corner finials and the apex finial
    for x in (1, 75):
        c.r(x, -5, 4, 5, 'g'); c.r(x + 1, -5, 2, 4, 'G'); c.p(x + 1, -5, 'Y'); c.p(x + 1, -4, 'Y')
    c.r(38, -25, 4, 5, 'g'); c.r(39, -25, 2, 4, 'G'); c.p(39, -25, 'W'); c.p(39, -24, 'Y')
    # the big gold coin, lit top left, with its stamped mark
    for y in range(-16, 1):
        for x in range(32, 48):
            d = math.hypot(x + .5 - cx, y + .5 + 7.5)
            if d > 7.2: continue
            lit = math.hypot(x + .5 - cx + 1.5, y + .5 + 9)
            c.p(x, y, 'g' if d > 6.2 else 'Y' if lit < 3.6 else 'G')
    c.r(37, -12, 2, 2, 'W'); c.r(39, -11, 2, 6, 'g'); c.r(38, -10, 4, 1, 'g'); c.r(38, -7, 4, 1, 'g'); c.p(39, -11, 'G')
    # cornice with dentils, frieze with a gilded band, architrave
    c.r(0, 0, 80, 1, 'Q'); c.r(0, 0, 40, 1, 'R'); c.r(0, 1, 80, 1, 'N'); c.r(0, 2, 80, 1, 'E')
    for x in range(0, 80): c.p(x, 3, 'I' if x % 3 else 'D')
    c.r(1, 4, 78, 1, 'Q'); c.r(1, 5, 78, 1, 'G'); c.r(1, 5, 30, 1, 'Y'); c.r(1, 6, 78, 1, 'I'); c.r(0, 7, 80, 1, 'D')
    for x in (0, 79): c.r(x, 0, 1, 8, 'N' if x == 0 else 'D')
    c.r(3, 8, 74, 1, 'E'); c.r(3, 8, 30, 1, 'I')
    # back wall in shade between the columns, deepest under the entablature
    masonry(c, STONE, 6, 74, 9, st, 43, tone=lambda x, y: -1 - (1 if y < 12 else 0), hs=(4, 4, 5), ws=(5, 6, 7, 8, 10))
    # barred windows with warm lamplight inside
    for wx in (17, 54):
        c.r(wx, 15, 9, 14, 'A'); c.r(wx + 1, 16, 7, 12, 'Z'); c.r(wx + 1, 16, 7, 7, 'l'); c.r(wx + 1, 16, 7, 3, 'y')
        for bx in (2, 4, 6): c.r(wx + bx, 16, 1, 12, 'i')
        c.r(wx + 1, 22, 7, 1, 'i'); c.r(wx - 1, 29, 11, 1, 'N'); c.r(wx - 1, 29, 5, 1, 'Q'); c.r(wx - 1, 30, 11, 1, 'D')
    # bronze double doors with gold studs under a lintel with a gold key
    c.r(32, 15, 16, 3, 'E'); c.r(32, 15, 16, 1, 'N'); c.r(39, 15, 2, 3, 'G'); c.p(39, 15, 'Y')
    c.r(32, 18, 2, 21, 'A'); c.r(46, 18, 2, 21, 'A'); c.r(32, 18, 1, 21, 'D')
    for px in (34, 40):
        c.r(px, 18, 6, 21, 'p'); c.r(px, 18, 2, 21, 'P'); c.r(px + 5, 18, 1, 21, 'O')
    c.r(39, 18, 1, 21, 'o'); c.r(34, 18, 12, 1, 'O')
    for y in (21, 28, 35):
        c.r(34, y, 12, 1, 'O')
        for x in (35, 37, 42, 44): c.p(x, y - 1, 'Y')
    c.r(37, 26, 1, 2, 'Y'); c.r(42, 26, 1, 2, 'Y')
    # four pale fluted columns, each casting a shadow to its right on the wall
    for cc in (12, 30, 49, 67):   # mirrored round the door's middle (owner, Dec 23: "make the doors and the windows on the bank even")
        x = cc - 3
        c.r(x + 7, 11, 2, st - 11, 'A')
        for i, k in enumerate('QRNQIED'): c.r(x + i, 11, 1, st - 14, k)
        c.r(x - 1, 9, 9, 1, 'R'); c.r(x - 1, 10, 9, 1, 'I'); c.p(x + 7, 9, 'I'); c.p(x + 7, 10, 'D')   # capital
        c.r(x - 1, 36, 9, 1, 'N'); c.r(x - 1, 37, 9, 1, 'Q'); c.r(x - 1, 38, 9, 1, 'E'); c.p(x + 7, 37, 'E')  # base
    # the stepped plinth: three wide steps, lit treads, risers in shade
    for x0, y, w in ((5, st, 70), (2, st + 3, 76), (0, st + 6, 80)):
        c.r(x0, y, w, 1, 'Q'); c.r(x0, y, w // 3, 1, 'R'); c.r(x0, y + 1, w, 1, 'I'); c.r(x0, y + 2, w, 1, 'D')
        c.p(x0, y + 1, 'N'); c.r(x0 + w - 1, y, 1, 3, 'A')
    c.r(0, B - 1, 80, 1, 'A')
    return c.out()


def main():
    here = os.path.dirname(os.path.abspath(__file__)); root = os.path.dirname(os.path.dirname(here))
    out = {'pal': PAL, 'forge': {'A': forge(SLATE, 11), 'B': forge(SHAKE, 11, shakes=True)}, 'bank': {'A': bank()}}
    open(os.path.join(root, 'js/data/townbld2.js'), 'w').write(
        "// LINES1 Town 1 forge and bank, no black lines (Art 2, Dec 23), made by tools/townbld2/draw.py (do not hand-edit).\n"
        '// Each picture: ox, oy from the object\'s top-left tile corner; rows of pal keys, "." = nothing. Forge A slate, B wooden shakes.\n'
        'const TOWNBLD2=' + json.dumps(out, separators=(',', ':')) + ';\n')
    sheet(out)


def sheet(out):
    """old code drawing (if /tmp/tb2/old.json was made by the helper) beside each new take, 6x, on dusk dirt"""
    try: from PIL import Image
    except ImportError: return
    hexc = lambda h: tuple(int(h.lstrip('#')[i:i + 2], 16) for i in (0, 2, 4))
    bg = (0x2f, 0x2d, 0x22); pics = []
    old = {}
    try: old = json.load(open('/tmp/tb2/old.json'))
    except Exception: pass
    def from_old(px):
        xs = [p[0] for p in px]; ys = [p[1] for p in px]; x0, y0 = min(xs), min(ys)
        im = Image.new('RGB', (max(xs) - x0 + 1, max(ys) - y0 + 1), bg); P = im.load()
        for x, y, col in px:
            if col.startswith('rgba'):
                a = float(col.split(',')[3].rstrip(')')); q = P[x - x0, y - y0]; col = tuple(round(v * (1 - a)) for v in q)
            else: col = hexc(col)
            P[x - x0, y - y0] = col
        return im
    def from_new(t):
        im = Image.new('RGB', (len(t['rows'][0]), len(t['rows'])), bg); P = im.load()
        for y, r in enumerate(t['rows']):
            for x, ch in enumerate(r):
                if ch != '.': P[x, y] = hexc(out['pal'][ch])
        return im
    row1 = ([from_old(old['forge'])] if 'forge' in old else []) + [from_new(out['forge']['A']), from_new(out['forge']['B'])]
    row2 = ([from_old(old['bank'])] if 'bank' in old else []) + [from_new(out['bank']['A'])]
    G = 6; pad = 8
    wd = max(sum(i.width + pad for i in r) for r in (row1, row2)) + pad
    ht = max(i.height for i in row1) + max(i.height for i in row2) + pad * 3
    S = Image.new('RGB', (wd, ht), bg); y = pad
    for r in (row1, row2):
        x = pad
        for i in r: S.paste(i, (x, y)); x += i.width + pad
        y += max(i.height for i in r) + pad
    S.resize((S.width * G, S.height * G), Image.NEAREST).save('/tmp/townbld2_sheet.png')


if __name__ == '__main__': main()
