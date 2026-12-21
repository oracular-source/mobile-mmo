"""STABLE love pass pilot (Art 1, BLD1, Dec 20; owner: "let's just do our own pass"): three takes of Town 1's stable as
pixel pictures, drawn at true size. Run from the repo root: python3 tools/stable2/draw.py
  -> tools/stable2/stable2.json, js/data/stable2.js, out/stable2-sheet.png (4x).
Coordinates are from the stable's top-left tile corner (X = o.x*16, Y = o.y*16); the footprint is 7 x 3 tiles, so the
wall runs x 0..111 and the ground line is y 48 (B). The layout matches today's stable so the game's stall heads, head
tosses, lantern flame and light keep working: wall top wt = B-30 = 18; three stall openings 18 x 10 at x 5, 56, 89
(rows wt+6 .. wt+15, painted the stall dark 'h' so the horse heads drawn over them sit inside); the big door x 29..51;
the lantern by the door at x 23..27; the sign at x 77..87.
References (helper, technique only): long low shape, a row of half doors with heads over them, a hay loft with a hoist
beam, roof shaded by face first with quiet texture, posts one shade darker than the boards, weathering low and sparse."""
import json, os, random

PAL = {'o': '#0b0a0f', 'h': '#160f0a',
       # boards: lit, mid, mid2, seam/dark, post
       'B': '#8a6a4a', 'b': '#6a4a30', 'n': '#5e422a', 'd': '#3e2c1e', 'p': '#3a2a1c', 'P': '#55402c',
       # grey weathered boards (C)
       'W': '#7a7066', 'w': '#5e554c', 'v': '#4a423a',
       # stone
       'S': '#8d8692', 's': '#6b6470', 'k': '#4d4752', 'K': '#3a3540',
       # thatch: light, mid, dark, shadow
       'T': '#c0a860', 't': '#a08848', 'u': '#8a7440', 'U': '#6a5830', 'x': '#4e4024',
       # shingles (B): light, mid, dark, seam
       'G': '#8a5a40', 'g': '#6e4632', 'r': '#56362a', 'q': '#3a241c',
       # moss
       'M': '#4d6640', 'm': '#3a4d2c', 'z': '#2a3a22',
       # hay, iron, gold, star, lantern glow, rope
       'Y': '#e0c870', 'y': '#c8a850', 'I': '#4a4256', 'i': '#2b2738', 'J': '#e8c850', 'V': '#b070ff', 'v2': '#9050e0',
       'L': '#ffb860', 'l': '#ffe0a0', 'R': '#a89060', 'e': '#2e2620'}
# one-letter keys only in the pictures: remap the two-letter star colour
PAL['Q'] = PAL.pop('v2')

WT = 18; B = 48; WALL_W = 112
STALLS = [5, 56, 89]; DOOR_X = 29


class C:
    def __init__(s): s.g = {}
    def p(s, x, y, c): s.g[(x, y)] = c
    def r(s, x, y, w, h, c):
        for yy in range(y, y + h):
            for xx in range(x, x + w): s.p(xx, yy, c)
    def get(s, x, y): return s.g.get((x, y))
    def rows(s):
        xs = [x for x, _ in s.g]; ys = [y for _, y in s.g]
        x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
        return dict(rows=[''.join(s.g.get((x, y), '.') for x in range(x0, x1 + 1)) for y in range(y0, y1 + 1)], ox=x0, oy=y0)


def rnd(seed): return random.Random(seed)


# ---------- walls ----------
def boards(c, x0, y0, w, h, cols, seed, every=4):
    """vertical boards: alternate two mids, a dark seam on each board's left, a lit first column on some (top-left light)"""
    R = rnd(seed)
    for x in range(x0, x0 + w):
        k = (x - x0) // every
        col = cols[1] if k % 2 else cols[0]
        for y in range(y0, y0 + h): c.p(x, y, col)
        if (x - x0) % every == 0:
            for y in range(y0, y0 + h): c.p(x, y, cols[2])
    # a few knots and one long grain line per few boards
    for _ in range(w // 10):
        c.p(x0 + R.randrange(w), y0 + R.randrange(h), cols[2])


def half_door(c, sx, col_lit, col, col_dk):
    # the open top (stall dark) and the braced bottom half: lit top rail separates door from horse
    c.r(sx - 1, WT + 5, 20, 22, 'o')
    c.r(sx, WT + 6, 18, 10, 'h')
    c.r(sx, WT + 16, 18, 10, col)
    c.r(sx, WT + 16, 18, 1, col_lit)
    for x in range(sx, sx + 18, 3): c.r(x, WT + 17, 1, 9, col_dk)
    for i in range(18):  # Z brace: top rail, diagonal, bottom rail
        c.p(sx + i, WT + 18, col_dk); c.p(sx + i, WT + 24, col_dk)
        c.p(sx + i, WT + 24 - round(i * 6 / 17), col_dk)
    c.p(sx + 15, WT + 21, 'I'); c.p(sx + 15, WT + 22, 'I')  # latch


def big_door(c, col_lit, col, col_dk, iron=True):
    dx = DOOR_X
    c.r(dx - 1, WT + 3, 24, 25, 'o')
    for o in (0, 11):
        c.r(dx + o, WT + 4, 10, 23, col)
        c.r(dx + o, WT + 4, 10, 1, col_lit)
        for x in range(dx + o, dx + o + 10, 3): c.r(x, WT + 5, 1, 22, col_dk)
        for i in range(10):  # X brace
            c.p(dx + o + i, WT + 5 + round(i * 21 / 9), col_dk); c.p(dx + o + i, WT + 26 - round(i * 21 / 9), col_dk)
        c.r(dx + o, WT + 4, 1, 23, col_dk); c.r(dx + o + 9, WT + 4, 1, 23, col_dk)
        if iron:  # strap hinges
            for yy in (WT + 7, WT + 22): c.r(dx + o + (0 if o == 0 else 3), yy, 7, 1, 'i')
    c.p(dx + 9, WT + 14, 'I'); c.p(dx + 9, WT + 15, 'I'); c.p(dx + 12, WT + 14, 'I'); c.p(dx + 12, WT + 15, 'I')


def lantern(c):
    c.r(23, WT + 2, 5, 2, 'o'); c.r(25, WT + 1, 1, 1, 'o')  # hook
    c.r(23, WT + 4, 5, 8, 'o'); c.r(24, WT + 5, 3, 6, 'L'); c.r(24, WT + 5, 3, 1, 'l'); c.p(25, WT + 8, 'l')


def sign(c, horseshoe_only=False):
    sx, sy = 79, WT + 5
    c.r(sx - 2, sy - 2, 10, 2, 'o'); c.r(sx - 1, sy - 2, 8, 1, 'I'); c.r(sx, sy, 1, 3, 'o'); c.r(sx + 6, sy, 1, 3, 'o')
    c.r(sx - 2, sy + 3, 11, 10, 'o'); c.r(sx - 1, sy + 4, 9, 8, 'b'); c.r(sx - 1, sy + 4, 9, 1, 'B')
    c.r(sx + 1, sy + 6, 1, 5, 'J'); c.r(sx + 5, sy + 6, 1, 5, 'J'); c.r(sx + 2, sy + 10, 3, 1, 'J')
    if not horseshoe_only:
        c.p(sx + 3, sy + 5, 'V'); c.r(sx + 2, sy + 6, 3, 1, 'Q'); c.p(sx + 3, sy + 7, 'V')


def ground_bits(c, seed):
    R = rnd(seed)
    c.r(-1, B - 1, WALL_W + 2, 2, 'o')
    for _ in range(9): c.r(DOOR_X + 1 + R.randrange(20), B - 1 + R.randrange(2), 2, 1, 'y')  # straw trodden out of the door


def walls(c, take, seed):
    c.r(-1, WT, WALL_W + 2, 30, 'o')
    if take == 'A':
        boards(c, 0, WT + 1, WALL_W, 26, ['b', 'n', 'd'], seed)
        c.r(0, B - 5, WALL_W, 4, 'k'); c.r(0, B - 5, WALL_W, 1, 's')  # stone footing
        for x in (0, 25, 53, WALL_W - 26, WALL_W - 3): c.r(x, WT + 1, 3, 25, 'p'); c.r(x, WT + 1, 1, 25, 'P')  # posts, lit left edge
        c.r(0, WT + 1, WALL_W, 2, 'p')
        for x in range(0, WALL_W, 7): c.p(x + 3, B - 6, 'U')  # damp line above the footing
    elif take == 'B':
        # stone ground storey (rough coursed rubble), a timber beam over it, boards in the strip above
        c.r(0, WT + 1, WALL_W, 26, 's')
        R = rnd(seed)
        y = WT + 1; row = 0
        while y < B - 1:
            hgt = 4 if row % 2 == 0 else 3
            x = -(row % 3) * 3
            while x < WALL_W:
                w = R.choice([5, 6, 7, 8])
                col = R.choice(['s', 's', 'S', 'k'])
                c.r(max(0, x), y, min(w, WALL_W - max(0, x)), hgt, col)
                c.r(max(0, x), y + hgt - 1, min(w, WALL_W - max(0, x)), 1, 'K')  # bed joint
                if 0 <= x + w - 1 < WALL_W: c.r(x + w - 1, y, 1, hgt, 'K')       # head joint
                if col != 'k' and 0 <= x < WALL_W: c.p(x, y, 'S')
                x += w
            y += hgt; row += 1
        c.r(0, WT + 1, WALL_W, 3, 'p'); c.r(0, WT + 1, WALL_W, 1, 'P')  # wall plate beam
        for x in (0, WALL_W - 3): c.r(x, WT + 1, 3, 26, 'k'); c.r(x, WT + 1, 1, 26, 'S')  # quoins at the corners
        for x in range(2, WALL_W - 2, 9): c.p(x, B - 2, 'm')  # moss at the foot, shady side heavier
        for x in range(70, WALL_W - 2, 4): c.p(x, B - 3, 'M')
    else:  # C: old grey weathered boards, a sagging wall plate, a broken board, moss low on the right
        boards(c, 0, WT + 1, WALL_W, 26, ['w', 'v', 'K'], seed, every=3)
        c.r(0, B - 4, WALL_W, 3, 'K')
        for x in (0, 25, 53, WALL_W - 26, WALL_W - 3): c.r(x, WT + 1, 3, 25, 'd'); c.r(x, WT + 1, 1, 25, 'n')
        for x in range(WALL_W):  # the plate sags a pixel in the middle of each bay
            sag = 1 if 8 < x % 28 < 20 else 0
            c.r(x, WT + 1, 1, 2 + sag, 'd')
        c.r(17, B - 9, 1, 4, 'o'); c.r(18, B - 8, 2, 3, 'o')  # broken board low on the left bay
        for x in range(60, WALL_W - 3):
            if (x * 7) % 5 < 2: c.p(x, B - 5, 'm')
            if (x * 3) % 7 == 0: c.p(x, B - 6, 'M')
    # doors (same layout every take)
    dcols = {'A': ('B', 'b', 'd'), 'B': ('B', 'b', 'd'), 'C': ('W', 'w', 'K')}[take]
    for sx in STALLS: half_door(c, sx, *dcols)
    big_door(c, *dcols, iron=(take != 'C'))
    lantern(c); sign(c, horseshoe_only=False)
    ground_bits(c, seed)
    if take == 'C':  # a horseshoe nailed over the big door for luck, points up
        hx = DOOR_X + 8
        c.r(hx, WT + 1, 1, 3, 'I'); c.r(hx + 4, WT + 1, 1, 3, 'I'); c.r(hx + 1, WT + 3, 3, 1, 'I')


# ---------- roofs ----------
EAVE = WT + 2        # the roof's lower edge overhangs the wall top by 2
RIDGE = -14          # the ridge line (picture top -16 with the cap)


def roof_shape(x0, x1, hip):
    """the front slope: a trapezoid whose top is pulled in by `hip` px each side (a hipped roof), eave overhanging 4"""
    pts = {}
    for y in range(RIDGE, EAVE + 1):
        t = (y - RIDGE) / (EAVE - RIDGE)
        inset = round(hip * (1 - t))
        pts[y] = (x0 + inset, x1 - inset)
    return pts


def roof_A(c, seed):
    """straw thatch: soft wavy courses every 4 px, 4 tones, lighter toward the top-left, a thick rounded eave with straw
    tips hanging, a rounded ridge cap, a dormer loft hatch with hay and a hoist beam"""
    R = rnd(seed); sh = roof_shape(-4, WALL_W + 3, 10)
    for y, (a, b) in sh.items():
        c.r(a - 1, y, b - a + 3, 1, 'o')
    for y, (a, b) in sh.items():
        for x in range(a, b + 1):
            course = (y - RIDGE + (1 if (x // 6) % 2 else 0)) % 4
            col = 't' if course in (1, 2) else ('T' if course == 0 else 'u')
            if x > (a + b) * 0.62 and course == 3: col = 'U'   # the right half falls into shade
            if R.random() < 0.05: col = 'U'
            c.p(x, y, col)
        if y > RIDGE: c.p(a, y, 'u'); c.p(b, y, 'U')          # the hipped ends: lit left, shaded right
    # thick eave: 3 rows of rolled straw, darker under, ragged tips
    a, b = sh[EAVE]
    for x in range(a, b + 1):
        c.p(x, EAVE - 2, 't'); c.p(x, EAVE - 1, 'u'); c.p(x, EAVE, 'U')
        if R.random() < 0.55: c.p(x, EAVE + 1, 'U' if R.random() < 0.6 else 'x')
        if R.random() < 0.15: c.p(x, EAVE + 2, 'x')
    for x in range(a, b + 1, 1): c.p(x, EAVE + 3, 'o') if c.get(x, EAVE + 3) is None else None
    # ridge cap: a rounded roll of bound straw
    ra, rb = sh[RIDGE]
    c.r(ra - 1, RIDGE - 2, rb - ra + 3, 3, 'o'); c.r(ra, RIDGE - 1, rb - ra + 1, 1, 'T'); c.r(ra, RIDGE, rb - ra + 1, 1, 'u')
    for x in range(ra + 2, rb, 6): c.p(x, RIDGE - 1, 'U')  # bindings
    dormer(c, 'thatch')


def roof_B(c, seed):
    """wood shingles: courses every 4 px, staggered by half a shingle, a dark seam under each course, a few odd shingles;
    the slope gets darker toward the eave; plain plank ridge board"""
    R = rnd(seed); sh = roof_shape(-4, WALL_W + 3, 8)
    for y, (a, b) in sh.items(): c.r(a - 1, y, b - a + 3, 1, 'o')
    # each course gets its own run of shingle widths (4-7 px), so the gaps never line up like brick joints
    cuts = {}
    for course in range(0, (EAVE - RIDGE) // 4 + 2):
        x = -8 - R.randrange(6); xs = set()
        while x < WALL_W + 12: xs.add(x); x += R.choice([4, 5, 5, 6, 7])
        cuts[course] = xs
    for y, (a, b) in sh.items():
        course = (y - RIDGE) // 4; row_y = (y - RIDGE) % 4
        for x in range(a, b + 1):
            col = 'G' if course < 2 else ('g' if course < 6 else 'r')
            if x in cuts[course] and row_y < 3: col = 'q'          # the gap between shingles
            if row_y == 3: col = 'r' if (x * 5 + course) % 3 else 'q'  # the soft shadow under the course
            if row_y == 0 and col != 'q' and course < 7: col = 'G' if course < 5 else 'g'  # each course's lit lip
            c.p(x, y, col)
        if y > RIDGE: c.p(a, y, 'G'); c.p(b, y, 'q')
    a, b = sh[EAVE]
    c.r(a, EAVE - 1, b - a + 1, 2, 'q'); c.r(a, EAVE + 1, b - a + 1, 1, 'o')  # fascia shadow
    ra, rb = sh[RIDGE]
    c.r(ra - 1, RIDGE - 2, rb - ra + 3, 3, 'o'); c.r(ra, RIDGE - 1, rb - ra + 1, 1, 'B'); c.r(ra, RIDGE, rb - ra + 1, 1, 'd')
    # moss on the shady lower right
    for _ in range(26):
        x = R.randrange(int(b * 0.6), b - 2); y = R.randrange(EAVE - 10, EAVE - 2)
        c.p(x, y, 'm'); c.p(x + 1, y, 'z')
    dormer(c, 'shingle')


def roof_C(c, seed):
    """old board roof: boards running down the slope every 4 px with dark seams, sagging in the middle, two boards
    patched in a lighter wood, moss creeping from the eave on the shady right, a gap where one board is missing"""
    R = rnd(seed); sh = roof_shape(-4, WALL_W + 3, 6)
    for y, (a, b) in sh.items(): c.r(a - 1, y, b - a + 3, 1, 'o')
    patched = {R.randrange(3, 25) * 4, R.randrange(3, 25) * 4}
    for y, (a, b) in sh.items():
        t = (y - RIDGE) / (EAVE - RIDGE)
        for x in range(a, b + 1):
            k = (x - a) // 4
            col = 'w' if k % 2 else 'v'
            if t < 0.25: col = 'W' if k % 2 else 'w'           # lit near the ridge
            if (x - a) % 4 == 0: col = 'K'
            if (x - a) - ((x - a) % 4) in patched: col = 'n' if (x - a) % 4 else 'd'
            c.p(x, y, col)
        if y > RIDGE: c.p(a, y, 'W'); c.p(b, y, 'K')
    # sag: a soft dark band across the middle of the slope
    for x in range(sh[EAVE][0] + 20, sh[EAVE][1] - 20):
        if R.random() < 0.5: c.p(x, RIDGE + 17, 'K')
    # a missing board near the left, the dark inside showing
    mx = sh[EAVE][0] + 15; mx -= (mx - sh[EAVE][0]) % 4
    c.r(mx + 1, EAVE - 12, 3, 7, 'h'); c.r(mx + 1, EAVE - 12, 3, 1, 'o')
    # moss creeping from the eave, heavier to the right
    a, b = sh[EAVE]
    for x in range(a, b + 1):
        f = (x - a) / (b - a)
        hgt = int(R.random() * 6 * f) + (1 if f > 0.4 else 0)
        for yy in range(EAVE - hgt, EAVE + 1): c.p(x, yy, 'm' if yy > EAVE - hgt else 'M')
    c.r(a, EAVE + 1, b - a + 1, 1, 'o')
    ra, rb = sh[RIDGE]
    c.r(ra - 1, RIDGE - 2, rb - ra + 3, 3, 'o'); c.r(ra, RIDGE - 1, rb - ra + 1, 1, 'W'); c.r(ra, RIDGE, rb - ra + 1, 1, 'K')
    dormer(c, 'board')


def dormer(c, kind):
    """the hay loft: a little gabled hatch in the middle of the slope, hay piled in it, stalks over the sill, and a hoist
    beam sticking out over it with a rope and hook"""
    cx = WALL_W // 2; top = RIDGE + 3; w = 16
    x0 = cx - w // 2
    # its own little gable roof
    for i in range(6):
        c.r(x0 - 2 + i, top + 5 - i, w + 4 - 2 * i, 1, 'o')
    roof_col = {'thatch': ('T', 'u'), 'shingle': ('G', 'r'), 'board': ('W', 'v')}[kind]
    for i in range(1, 5):
        c.r(x0 - 1 + i, top + 5 - i, (w + 2 - 2 * i) // 2, 1, roof_col[0])
        c.r(x0 - 1 + i + (w + 2 - 2 * i) // 2, top + 5 - i, (w + 2 - 2 * i) - (w + 2 - 2 * i) // 2, 1, roof_col[1])
    # the opening with hay
    c.r(x0 - 1, top + 5, w + 2, 12, 'o')
    c.r(x0 + 1, top + 6, w - 2, 9, 'h')
    c.r(x0, top + 6, 1, 10, 'p'); c.r(x0 + w - 1, top + 6, 1, 10, 'p')
    R = rnd(7)
    for i in range(w - 2):
        hh = 4 + R.randrange(3)
        c.r(x0 + 1 + i, top + 15 - hh, 1, hh, 'Y' if i % 2 else 'y')
        if R.random() < 0.45: c.r(x0 + 1 + i, top + 15, 1, 1 + R.randrange(3), 'y')
    c.r(x0, top + 15, w, 1, 'p')  # sill
    # hoist beam: sticks out of the dormer's peak toward you (down-right in 3/4), a rope with a hook hangs off it
    by = top
    c.r(cx - 1, by - 1, 3, 3, 'o'); c.p(cx, by, 'P')
    c.r(cx + 1, by - 1, 7, 3, 'o'); c.r(cx + 1, by, 6, 1, 'P')
    c.r(cx + 6, by + 1, 1, 7, 'R'); c.p(cx + 5, by + 8, 'I'); c.p(cx + 6, by + 9, 'I')


def take(t):
    c = C()
    walls(c, t, 11)
    {'A': roof_A, 'B': roof_B, 'C': roof_C}[t](c, 23)
    # dark shadow line under the eave on the wall
    for x in range(0, WALL_W):
        if c.get(x, EAVE + 2) not in (None, 'o', 'h') and c.get(x, EAVE + 2) not in ('L', 'l'):
            c.p(x, EAVE + 2, 'p' if t != 'C' else 'K')
    return c.rows()


def main():
    root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    out = {'pal': PAL, 'takes': {t: take(t) for t in 'ABC'}}
    here = os.path.dirname(os.path.abspath(__file__))
    json.dump(out, open(os.path.join(here, 'stable2.json'), 'w'))
    open(os.path.join(root, 'js/data/stable2.js'), 'w').write(
        '// BLD1 stable pilot (Art 1, Dec 20): three takes as pictures, made by tools/stable2/draw.py (do not hand-edit).\n'
        'const STABLE2=' + json.dumps(out, separators=(',', ':')) + ';\n')
    try:
        from PIL import Image
        os.makedirs(os.path.join(here, 'out'), exist_ok=True)
        ims = []
        for t in 'ABC':
            d = out['takes'][t]; rows = d['rows']; h = len(rows); w = len(rows[0])
            im = Image.new('RGBA', (w, h))
            for y, row in enumerate(rows):
                for x, ch in enumerate(row):
                    if ch != '.': im.putpixel((x, y), tuple(int(PAL[ch][i:i + 2], 16) for i in (1, 3, 5)) + (255,))
            ims.append(im)
        W = sum(i.width + 6 for i in ims); H = max(i.height for i in ims)
        sheet = Image.new('RGBA', (W, H), (40, 44, 32, 255)); x = 0
        for im in ims: sheet.paste(im, (x, 0), im); x += im.width + 6
        sheet.resize((W * 4, H * 4), Image.NEAREST).save(os.path.join(here, 'out', 'stable2-sheet.png'))
    except ImportError:
        pass
    for t in 'ABC': print(t, len(out['takes'][t]['rows'][0]), 'x', len(out['takes'][t]['rows']), 'at', out['takes'][t]['ox'], out['takes'][t]['oy'])


if __name__ == '__main__':
    main()
