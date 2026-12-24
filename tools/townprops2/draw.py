"""TOWN PROPS without black (Art 2, LINES1, Dec 23; owner: "let's get rid of all of the black ... let's look at lanterns,
like old buildings, that kinda stuff"). The wizard's tower, the well, Marrow's wagon, the smith's barrels and the hearth
bench, redrawn as pixel pictures at true size in the STALL1 / GATE1 style. Same footprint, size and design as the
code-drawn ones they replace (js/area.js), love pass only. Run from the repo root: python3 tools/townprops2/draw.py
  -> js/data/townprops2.js
Coordinates are from the object's top-left tile corner (X = o.x*16 + o.ox, Y = o.y*16); ox/oy in the output say where each
picture's top-left pixel sits. Kept so nothing gameplay-related moves:
  wizard_tower 3x3: round tower x 6..41, ground line 48, glowing windows x 22..25 at y -17, -3, 19 (the light at 24, 20 sits
    in the lowest one), door x 18..29; hitbox [6, 0, 42, 48] untouched.
  well 2x2: the ring centred 16, 19 (13 x 7), posts x 3..6 and 27..30; hitbox [4, 12, 28, 32].
  wagon 3x2: box x 10..39, back wheel at 33, 23, crate x 38..46; hitbox [8, 12, 44, 32].
  barrels 1x1: x 0..15, y 3..15.  bench 2x1: x 2..29, y 6..15; hitbox [4, 8, 28, 16].
How it's drawn: no black anywhere. Every edge is its material's own darkest shade; light from the top left; 3 shades + a
highlight per material; shadows lean purple; stone in big uneven courses (GATE1), never an even grid with dark joints.
The soft ground shadows stay code (the game's shadow() rectangles), so they are not in the pictures."""
import json, math, os, random

PAL = {  # stone (the town wall's ramp, GATE1), darkest first
       '1': '#2a2834', '2': '#3b3944', '3': '#4c4a54', '4': '#5e5b63', '5': '#73706f', '6': '#8f8a80', '7': '#aba493',
       # wood: edge, dark, mid, lit, highlight
       'a': '#2a1d14', 'b': '#3e2c1e', 'c': '#574030', 'd': '#785c42', 'e': '#9c7a54', 'f': '#c49a66',
       # iron (grey-blue)
       'i': '#25252f', 'j': '#3f3d49', 'k': '#64616c', 'K': '#8a8794',
       # the wizard's roof: slate blue, edge to highlight
       'r': '#1c1f40', 's': '#28305e', 't': '#36427e', 'u': '#4c5ca8', 'U': '#6c7ec8',
       # gold
       'v': '#7c5c1e', 'w': '#b98c2e', 'W': '#e8c868', 'Y': '#fff2b0',
       # window glow (the wizard's blue)
       'g': '#2a6a9a', 'G': '#7ad0ff', 'H': '#c8f0ff',
       # the wizard's door, plum
       'p': '#261a3c', 'P': '#3c2c5e', 'Q': '#54407c',
       # moss
       'n': '#26381f', 'M': '#3f5a33', 'N': '#577544',
       # well water
       'x': '#0f1e28', 'X': '#16303e', 'y': '#3e6a7c', 'Z': '#8ab8c8',
       # canvas: edge, dark, mid, lit
       'C': '#5e5648', 'D': '#8a8270', 'E': '#b8ae94', 'F': '#d2c8ae',
       # rope
       'R': '#7a6844', 'S': '#a89060',
       # shingles (the well's little roof): edge, dark, mid, lit, highlight
       'q': '#2c1a12', 'z': '#45291a', 'A': '#56362a', 'B': '#6e4632', 'T': '#8a5a40',
       # sack
       'J': '#5e5240', 'I': '#8a7c5e', 'V': '#b0a080',
       # shade inside (the canvas tear, the well's throat)
       '0': '#1a1620'}


class C(dict):
    def p(s, x, y, c): s[(int(x), int(y))] = c
    def r(s, x, y, w, h, c):
        for j in range(h):
            for i in range(w): s.p(x + i, y + j, c)
    def line(s, x0, y0, x1, y1, c, w=1):
        n = max(abs(x1 - x0), abs(y1 - y0)) or 1
        for i in range(n + 1): s.r(round(x0 + (x1 - x0) * i / n) - w // 2, round(y0 + (y1 - y0) * i / n), w, 1, c)
    def art(s, x, y, rows):
        for j, row in enumerate(rows):
            for i, ch in enumerate(row):
                if ch != '.': s.p(x + i, y + j, ch)
    def out(s):
        xs = [x for x, _ in s]; ys = [y for _, y in s]; x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
        return dict(ox=x0, oy=y0, rows=[''.join(s.get((x, y), '.') for x in range(x0, x1 + 1)) for y in range(y0, y1 + 1)])


def masonry(c, x0, x1, y0, y1, seed, tone=lambda x, y: 0, inside=lambda x, y: True, hs=(4, 5, 5, 6)):
    """uneven coursed stone (GATE1): each stone a lit top and left, the joint only its own darker shade"""
    R = random.Random(seed); y = y0
    while y < y1:
        h = min(R.choice(hs), y1 - y); x = x0 - R.randrange(6)
        while x < x1:
            w = R.choice([5, 6, 7, 8, 9, 10]); base = R.choice([3, 3, 4, 4, 4, 5]); chip = R.random() < .3
            for yy in range(h):
                for xx in range(w):
                    px, py = x + xx, y + yy
                    if not (x0 <= px < x1) or not inside(px, py): continue
                    k = base + (yy == 0) + (xx == 0 and yy < h - 1)
                    if xx == w - 1 or yy == h - 1: k = base - 1
                    if chip and xx == 0 and yy == 0: k = base - 1
                    c.p(px, py, str(max(1, min(7, round(k + tone(px, py))))))
            x += w
        y += h


# ------------------------------------------------------------------------------------------------ the wizard's tower
def wizard_tower():
    c = C(); B = 48; X0, X1 = 6, 42; MIDX = 24; wt = B - 74
    bend = lambda x: round(1.5 * (1 - ((x + .5 - MIDX) / 18) ** 2))       # a cylinder's foot curves toward you
    def tone(x, y):   # round: a lit strip left of the middle, the right third falling into purple shade
        u = (x + .5 - X0) / (X1 - X0)
        return 1 if .1 < u < .3 else 0 if u < .62 else -1 if u < .86 else -2
    masonry(c, X0, X1, wt, B, 74, tone, lambda x, y: y < B - 1 + bend(x) - 1)
    for y in range(wt, B + 1):     # the tower's sides in the stone's own dark, never black
        if (X0, y) in c: c.p(X0, y, '2')
        if (X1 - 1, y) in c: c.p(X1 - 1, y, '1')
    # the plinth: a course of big footing stones, a step wider, a lit top lip
    for x in range(X0 - 2, X1 + 2):
        b = bend(x); u = (x - X0 + 2) / (X1 - X0 + 4)
        top = B - 5 + b
        lit = '6' if u < .55 else '5' if u < .8 else '4'
        c.p(x, top, lit); face = '4' if u < .55 else '3' if u < .8 else '2'
        for y in range(top + 1, B - 1 + b): c.p(x, y, face)
        c.p(x, B - 1 + b, '2' if u < .8 else '1')
    for x in (X0 - 2 + 7, X0 + 16, X0 + 27): c.r(x, B - 4 + bend(x), 1, 3, '2')     # joints in the footing
    c.p(X0 - 2, B - 5 + bend(X0 - 2), '5')
    # the string course half way up: a ledge you see the top of
    ly = wt + 34
    for x in range(X0 - 3, X1 + 3):
        u = (x - X0 + 3) / (X1 - X0 + 6)
        c.p(x, ly, '7' if u < .5 else '6' if u < .8 else '5'); c.p(x, ly + 1, '5' if u < .55 else '4' if u < .8 else '3')
        c.p(x, ly + 2, '2' if u < .8 else '1')
    c.p(X0 - 3, ly + 2, '3'); c.p(X1 + 2, ly + 2, '1')
    # glowing windows: an arched stone surround, blue glass, a pale sill, lit from inside
    for wy in (wt + 8, wt + 22, wt + 44):
        x = 21
        c.r(x, wy + 1, 6, 8, '2'); c.r(x + 1, wy, 4, 1, '2')
        c.r(x + 1, wy + 1, 4, 7, 'g'); c.r(x + 1, wy + 2, 4, 2, 'G'); c.r(x + 2, wy + 1, 2, 1, 'H'); c.p(x + 1, wy + 2, 'H')
        c.p(x + 1, wy + 1, '2'); c.p(x + 4, wy + 1, '2')
        c.r(x + 1, wy + 5, 4, 1, 'j')                                                       # the window's iron bar
        c.r(x, wy + 8, 6, 1, '6'); c.p(x + 5, wy + 8, '4')
        c.p(x - 1, wy + 3, '5'); c.p(x + 6, wy + 5, '2')                                   # the stones round it catch the glow
    # the door: an arch of wedge stones round a plum door, iron straps, a gold ring, a worn step
    dx, dw, dt = 18, 12, B - 18
    for y in range(dt - 2, B - 2):
        for x in range(dx - 1, dx + dw + 1):
            dy = y - dt - 5; ddx = x + .5 - (dx + dw / 2)
            d = math.hypot(ddx, min(0, dy) * 1.1)
            if d <= 7.5 and (d > 5.6 or y >= B - 3):
                a = math.atan2(min(0, dy), ddx); seg = int((a + math.pi) / math.pi * 7)
                c.p(x, y, ('6' if seg % 2 else '5') if ddx < 2 else '4' if dy < -2 else '3')
            elif d <= 5.6:
                k = x - dx - 1
                col = 'p' if k in (0, 5, 10) or y == dt - 2 else 'Q' if k in (1, 6) else 'P'
                if y - dt < 0 and d > 4.8: col = 'p'
                c.p(x, y, col)
    for yy in (dt + 4, dt + 11):
        c.r(dx + 1, yy, dw - 2, 1, 'j'); c.p(dx + 1, yy, 'k'); c.p(dx + 3, yy, 'k')
    c.r(dx + 8, B - 10, 1, 2, 'W'); c.p(dx + 9, B - 10, 'w'); c.p(dx + 8, B - 8, 'v')            # the ring pull
    c.r(dx - 1, B - 3, dw + 2, 1, '6'); c.r(dx - 1, B - 2, dw + 2, 1, '4'); c.r(dx + 8, B - 3, 5, 1, '5')
    # the tall pointed roof: slate in staggered courses, lit on its left face, deep blue on its right, eave overhang
    rt = wt - 34
    for yy in range(34):
        y = rt + yy; hw = round(22 * yy / 33)
        x0, x1 = MIDX - hw - 1, MIDX + hw + 1
        course = yy // 3; off = (course * 3) % 5
        for x in range(x0, x1):
            u = (x + .5 - x0) / max(1, x1 - x0)
            base = 4 if u < .3 else 3 if u < .5 else 2 if u < .8 else 1
            tile = (x - x0 + off) % 5
            k = base + (1 if yy % 3 == 0 and base < 4 else 0) - (1 if tile == 4 else 0)
            if yy % 3 == 2: k -= 1                                                       # each course's lower lip
            c.p(x, y, 'rstuU'[max(0, min(4, k))])
        c.p(x0, y, 'U' if yy > 1 else 'u'); c.p(x1 - 1, y, 'r')
        if hw > 4: c.p(x0 + 1, y, 'u')
    c.r(MIDX - 22, wt - 1, 46, 1, 'r'); c.r(MIDX - 21, wt - 1, 20, 1, 's')                 # the eave's dark lip
    c.r(X0, wt, X1 - X0, 2, '2'); c.r(X1 - 12, wt, 12, 2, '1')                           # shade under the eave, purple
    # painted stars and the moon on the roof, the gold star on top
    c.art(MIDX + 4, wt - 15, ['.W.', 'WYW', '.W.']); c.art(MIDX - 8, wt - 9, ['W.', '.w']); c.p(MIDX + 9, wt - 5, 'w')
    c.art(MIDX - 4, wt - 22, ['.W', 'W.', 'W.', '.W'])
    c.r(MIDX - 1, rt - 4, 2, 4, 'v'); c.p(MIDX - 1, rt - 4, 'w')
    c.art(MIDX - 3, rt - 9, ['..W..', '.WYW.', 'WWYWw', '.wWw.', '..w..'])
    # love pass: ivy climbing from the damp foot on the shaded side, moss on the plinth
    R = random.Random(9)
    for i in range(6):
        n = R.randint(4, 12)
        for j in range(n):
            if R.random() < .8: c.p(X1 - 7 + i, B - 6 - j, R.choice('nnM' if i > 2 else 'nMN'))
    for x, y, w in ((X0 - 1, B - 5, 4), (X0 + 14, B - 4, 3), (X1 - 4, B - 5, 5)):
        for i in range(w): c.p(x + i, y + bend(x + i), 'M' if i % 2 else 'N')
    return c.out()


# ------------------------------------------------------------------------------------------------------------- the well
def well():
    c = C(); cx, cy, RX, RY, IX, IY, FACE = 16, 19, 13, 7, 7.5, 3, 6
    rim = lambda dx, dy: dx * dx / (RX * RX) + dy * dy / (RY * RY) <= 1
    hole = lambda dx, dy: dx * dx / (IX * IX) + (dy + 1) ** 2 / (IY * IY) <= 1
    ST = '4545'
    # the near face: two staggered courses under the rim's front edge, its foot in the stone's darkest, shade on the right
    for dx in range(-RX, RX + 1):
        yb = round(RY * math.sqrt(max(0, 1 - dx * dx / (RX * RX))))
        for j in range(FACE + 1):
            course = 0 if j < 3 else 1; s = dx + RX + (3 if course else 0); bx = s // 6; joint = s % 6 == 0
            shade = 0 if dx < -4 else -1 if dx < 6 else -2
            if j == FACE: col = '1'
            elif abs(dx) == RX: col = '2' if dx < 0 else '1'
            elif j == 3 or joint: col = str(max(1, 2 + (shade > -2)))
            elif j in (0, 4): col = str(max(2, 6 + shade))
            else: col = str(max(2, int(ST[(bx + course) % 4]) + shade))
            c.p(cx + dx, cy + yb + j, col)
    # the rim: twelve cut stones round the ring, seen from above, a lit top-left edge, joints in their own dark
    for dy in range(-7, 8):
        for dx in range(-RX - 1, RX + 2):
            if not rim(dx, dy) or hole(dx, dy): continue
            out = not rim(dx - 1, dy) or not rim(dx + 1, dy) or not rim(dx, dy - 1) or not rim(dx, dy + 1)
            inner = hole(dx - 1, dy) or hole(dx + 1, dy) or hole(dx, dy - 1) or hole(dx, dy + 1)
            an = math.atan2(dy / RY, dx / RX); t = (an + math.pi) / (2 * math.pi) * 12 + .5; seg = int(t) % 12; f = t % 1
            lit = dy < -2 or dx < -8; shade = dx > 6 and dy > -1
            if out: col = '3' if lit else '2' if not shade else '1'
            elif inner: col = '2' if dy > -1 else '1'
            elif f < .14: col = '3' if not shade else '2'
            else:
                col = '5' if seg % 2 else '4'
                if lit and f < .45: col = '6' if dy > -6 else '7'
                if shade: col = '3'
            c.p(cx + dx, cy + dy, col)
    # inside: the far wall in shadow, then deep water, a glint, the rope's ripple
    for dy in range(-6, 4):
        for dx in range(-9, 10):
            if not hole(dx, dy): continue
            top = not hole(dx, dy - 1) or not hole(dx, dy - 2)
            c.p(cx + dx, cy + dy, ('2' if (dx + 20) % 4 == 0 else '1') if top else 'x' if not hole(dx, dy + 1) else 'X')
    c.r(cx - 5, cy, 3, 1, 'y'); c.p(cx - 4, cy, 'Z'); c.r(cx + 1, cy + 1, 2, 1, 'y')
    # moss at the foot, where it stays wet
    for dx, j in ((-12, 4), (-10, 5), (-8, 6), (-11, 6), (9, 6), (-4, 6)):
        yb = round(RY * math.sqrt(1 - dx * dx / (RX * RX))); c.r(cx + dx, cy + yb + j - 1, 2, 1, 'M'); c.p(cx + dx, cy + yb + j - 1, 'N')
    # two posts up from the rim: lit left, dark right, their own darkest as the edge, moss at their feet
    for i, px in enumerate((cx - 13, cx + 11)):
        c.r(px, cy - 21, 4, 24, 'a'); c.r(px + 1, cy - 21, 2, 23, 'c'); c.r(px + 1, cy - 21, 1, 23, 'd' if i else 'e')
        c.r(px + 2, cy - 21, 1, 23, 'b'); c.p(px + 1, cy - 14, 'b'); c.p(px + 2, cy - 6, 'a')
        c.r(px, cy + 1, 4, 2, 'n'); c.p(px + 1, cy + 1, 'M')
    # the roller between them with the rope wound round its middle
    c.r(cx - 10, cy - 16, 21, 5, 'a'); c.r(cx - 9, cy - 15, 19, 3, 'c'); c.r(cx - 9, cy - 15, 19, 1, 'e'); c.r(cx - 9, cy - 13, 19, 1, 'b')
    for x in range(cx - 4, cx + 4, 2): c.r(x, cy - 15, 1, 3, 'S'); c.r(x + 1, cy - 15, 1, 3, 'R')
    c.p(cx - 4, cy - 15, 'f')
    # the iron crank on the right
    c.r(cx + 15, cy - 15, 3, 3, 'i'); c.r(cx + 17, cy - 15, 3, 8, 'i'); c.r(cx + 15, cy - 14, 3, 1, 'k')
    c.r(cx + 18, cy - 14, 1, 6, 'K'); c.r(cx + 17, cy - 9, 3, 2, 'c'); c.p(cx + 17, cy - 9, 'd')
    # the rope off the roller down to the bucket on the rim (front right), the bucket wet and full
    c.line(cx + 3, cy - 12, cx + 7, cy - 2, 'S')
    bx, by = cx + 5, cy - 2
    c.r(bx - 1, by, 8, 8, 'a'); c.r(bx, by + 1, 6, 6, 'c'); c.r(bx, by + 1, 2, 6, 'e'); c.r(bx + 5, by + 1, 1, 6, 'b')
    c.r(bx, by + 2, 6, 1, 'j'); c.r(bx, by + 5, 6, 1, 'j'); c.p(bx, by + 2, 'k'); c.p(bx, by + 5, 'k')
    c.r(bx, by, 6, 2, 'b'); c.r(bx + 1, by + 1, 4, 1, 'X'); c.p(bx + 2, by + 1, 'Z')
    c.p(bx + 1, by - 2, 'j'); c.p(bx + 1, by - 1, 'j'); c.p(bx + 4, by - 2, 'j'); c.p(bx + 4, by - 1, 'j'); c.r(bx + 1, by - 3, 4, 1, 'k')
    c.r(bx + 7, by + 7, 2, 1, 'y')                                                     # a drip on the stone
    # the little roof: shakes in staggered rows (lit top lip, their own dark as the seam), ridge cap, eave lip in its darkest
    R = random.Random(91); rx0, rx1, rt, re = cx - 17, cx + 18, cy - 29, cy - 22
    c.r(rx0 - 1, rt - 1, rx1 - rx0 + 2, re - rt + 2, 'q')
    for row, y in enumerate(range(rt, re, 3)):
        x = rx0 + (2 if row % 2 else 0)
        if row % 2: c.r(rx0, y, 2, 3, 'z')
        while x < rx1:
            w = 4 + R.randrange(3); ww = min(w - 1, rx1 - x)
            col = R.choice('ABAz'); right = x > cx + 6
            if right: col = {'A': 'z', 'B': 'A', 'z': 'z'}[col]
            c.r(x, y, ww, 3, col); c.r(x, y, ww, 1, 'T' if not right and col == 'B' else 'B' if not right else 'A')
            if x + w - 1 < rx1: c.r(x + w - 1, y, 1, 3, 'q')
            x += w
        if y + 3 < re: c.r(rx0, y + 2, rx1 - rx0, 1, 'q')
    c.r(rx0 - 2, rt - 3, rx1 - rx0 + 4, 3, 'q'); c.r(rx0 - 1, rt - 2, rx1 - rx0 + 2, 1, 'B'); c.r(rx0 - 1, rt - 3, rx1 - rx0 + 2, 1, 'z')
    c.r(rx0 - 1, rt - 2, 12, 1, 'T')
    c.r(rx0, re, rx1 - rx0, 1, 'z'); c.r(rx0, re + 1, rx1 - rx0, 1, 'q')
    c.r(rx0 + 2, re - 3, 6, 2, 'M'); c.r(rx0 + 3, re - 3, 3, 1, 'N'); c.r(rx1 - 9, rt + 1, 4, 1, 'M')
    return c.out()


# ----------------------------------------------------------------------------------------------------- Marrow's wagon
def wagon():
    c = C(); H = 32
    def ring(cx, cy, r, col):
        for a in range(40):
            an = a / 40 * 6.283; c.p(round(cx + math.cos(an) * r), round(cy + math.sin(an) * r), col(an))
    # the shaft resting on the ground off the front (left), with its cross-bar
    c.line(1, H - 6, 12, H - 11, 'a', 2); c.line(1, H - 7, 12, H - 12, 'd'); c.r(0, H - 9, 2, 5, 'a'); c.r(0, H - 8, 1, 3, 'c')
    # the box, tipped down at the front: each plank column sits lower toward the left; top lit, a seam row, its own dark edge
    for i in range(30):
        x = 10 + i; drop = round((30 - i) * .18); top = 8 + drop; bot = H - 8 + round(drop * .4)
        c.r(x, top, 1, bot - top, 'a')
        if 0 < i < 29:
            body = 'b' if i % 6 == 0 else ('d' if i < 6 else 'c')
            c.r(x, top + 1, 1, bot - top - 2, body); c.p(x, top + 1, 'e' if i < 20 else 'd'); c.p(x, top + 5, 'b')
            if i % 6 == 3: c.p(x, top + 3, 'b')                                       # nail heads
    # canvas cover on three hoops: pale cloth, sagging between hoops, lit on top, shade under each sag
    for i in range(28):
        x = 11 + i; drop = round((28 - i) * .18); sag = round(2 * math.sin((i % 9) / 9 * math.pi)); top = -6 + drop + sag
        c.r(x, top, 1, 15 - sag, 'C')
        if 0 < i < 27:
            c.r(x, top + 1, 1, 13 - sag, 'D' if i % 9 == 0 else 'E'); c.r(x, top + 1, 1, 2, 'F' if i < 22 else 'E')
            c.r(x, top + 10 - sag, 1, 3, 'D')
    for x0 in (11, 20, 29, 38):
        drop = round((39 - x0) * .18); c.r(x0, -6 + drop, 1, 15, 'b'); c.p(x0, -6 + drop, 'c')
    c.r(14, 1, 5, 4, '0'); c.r(15, 5, 2, 2, '0'); c.p(13, 2, 'F'); c.p(13, 3, 'F'); c.p(18, 1, 'C')   # the tear, the dark inside
    # the back wheel, still on: rim, spokes, hub (iron)
    wx, wy = 33, H - 9
    ring(wx, wy, 6, lambda an: 'a'); ring(wx, wy, 5, lambda an: 'd' if math.sin(an) < -.2 or math.cos(an) < -.5 else 'c')
    for a in range(6):
        an = a / 6 * 6.283 + .3; c.line(wx, wy, round(wx + math.cos(an) * 4), round(wy + math.sin(an) * 4), 'b')
    c.r(wx - 1, wy - 1, 3, 3, 'i'); c.p(wx, wy, 'K'); c.p(wx - 1, wy - 1, 'k')
    # the broken front wheel lying flat: a squashed ring, two spokes snapped
    for a in range(36):
        an = a / 36 * 6.283; c.p(round(8 + math.cos(an) * 7), round(H - 3 + math.sin(an) * 2.5), 'a' if a % 9 == 4 else 'c' if math.sin(an) > 0 else 'd')
    c.r(7, H - 4, 3, 2, 'i'); c.p(8, H - 4, 'K'); c.line(3, H - 3, 13, H - 3, 'b')
    # a crate slid out the back and split open (gold latch), and a tied sack in the grass
    c.r(38, H - 12, 9, 9, 'a'); c.r(39, H - 11, 7, 7, 'd'); c.r(39, H - 11, 7, 1, 'e'); c.r(39, H - 8, 7, 1, 'b'); c.r(42, H - 11, 1, 7, 'b')
    c.r(45, H - 10, 1, 6, 'c'); c.r(44, H - 12, 3, 3, '0'); c.p(45, H - 11, 'W'); c.p(46, H - 12, 'a')
    c.r(20, H - 4, 8, 5, 'J'); c.r(21, H - 3, 6, 3, 'I'); c.r(21, H - 3, 4, 1, 'V'); c.r(26, H - 2, 1, 2, 'J'); c.r(23, H - 5, 2, 2, 'R')
    return c.out()


# ------------------------------------------------------------------------------------------------- the smith's barrels
def barrels():
    c = C(); B = 16
    # the crate behind: lit top edge, a board seam, its own darkest as the edge
    c.r(8, B - 9, 8, 8, 'a'); c.r(9, B - 8, 6, 6, 'c'); c.r(9, B - 8, 6, 1, 'e'); c.r(9, B - 5, 6, 1, 'b'); c.p(9, B - 7, 'd')
    def bar(x, y):
        # staves bulge: a pixel narrower at top and bottom; lit staves left, shade right; iron hoops; the lid seen from above
        for yy in range(12):
            inset = 1 if yy in (0, 11) else 0
            for xx in range(inset, 9 - inset):
                edge = xx == inset or xx == 8 - inset or yy == 11
                col = 'a' if edge else 'e' if xx == 1 + inset and yy > 1 else 'd' if xx <= 4 else 'c' if xx <= 6 else 'b'
                c.p(x + xx, y + yy, col)
        for hy in (3, 8):
            c.r(x, y + hy, 9, 1, 'i'); c.r(x + 1, y + hy, 7, 1, 'j'); c.r(x + 1, y + hy, 2, 1, 'k')
        c.r(x + 2, y, 5, 1, 'd'); c.p(x + 2, y, 'e'); c.r(x + 1, y + 1, 7, 1, 'b'); c.p(x + 4, y + 1, 'a')   # lid seen from above, its rim
    bar(0, B - 13); bar(6, B - 12)
    c.p(8, B - 9, 'M'); c.p(9, B - 1, 'n')
    return c.out()


# ------------------------------------------------------------------------------------------------------- the bench
def bench():
    c = C(); B = 16; W = 32
    # two thick legs first, so the seat sits over them; dark under the seat, their own darkest as the edge
    for lx in (5, W - 8):
        c.r(lx, B - 7, 4, 6, 'a'); c.r(lx + 1, B - 7, 2, 5, 'c'); c.p(lx + 1, B - 6, 'b'); c.r(lx + 1, B - 7, 2, 1, 'b')
    # the plank seat: a lit top (seen from above), a front edge in shade, grain and a knot
    c.r(2, B - 10, W - 4, 4, 'a'); c.r(3, B - 10, W - 6, 1, 'e'); c.r(3, B - 9, W - 6, 1, 'd'); c.r(3, B - 8, W - 6, 1, 'c')
    c.r(2, B - 10, 1, 3, 'b'); c.p(3, B - 10, 'f')
    for x in (9, 18): c.r(x, B - 9, 3, 1, 'c')
    c.p(22, B - 9, 'b'); c.p(23, B - 9, 'c')
    c.r(W - 9, B - 10, 5, 1, 'd')                                                      # worn where people sit
    return c.out()


def main():
    root = os.path.join(os.path.dirname(__file__), '..', '..')
    out = {'pal': PAL, 'wizard_tower': wizard_tower(), 'well': well(), 'wagon': wagon(), 'barrels': barrels(), 'bench': bench()}
    for k, v in out.items():
        if k == 'pal': continue
        used = set(''.join(v['rows'])) - {'.'}
        assert used <= set(PAL), (k, used - set(PAL))
    for col in PAL.values():
        assert not all(int(col[i:i + 2], 16) <= 0x11 for i in (1, 3, 5)), col                    # no black
    with open(os.path.join(root, 'js', 'data', 'townprops2.js'), 'w') as f:
        f.write('// LINES1 town props without black (Art 2, Dec 23): wizard tower, well, wagon, barrels, bench, made by '
                'tools/townprops2/draw.py (do not hand-edit).\n// Each: ox, oy = its top-left pixel from the object\'s '
                'top-left tile corner; rows, \'.\' see-through.\n\'use strict\';\nconst TOWNPROPS2=' +
                json.dumps(out, separators=(',', ':')) + ';\n')
    for k, v in out.items():
        if k != 'pal': print(k, 'ox', v['ox'], 'oy', v['oy'], 'size', len(v['rows'][0]), 'x', len(v['rows']))


if __name__ == '__main__':
    main()
