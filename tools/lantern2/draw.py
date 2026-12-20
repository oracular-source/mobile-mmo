"""LANTERN love pass pilot (Art 1, Dec 20): three takes of the lamp post as pixel pictures, drawn at true size.
Run from the repo root: python3 tools/lantern2/draw.py  -> writes tools/lantern2/lantern2.json and out/lantern2-sheet.png (10x).
Coordinates are from the object's tile top-left (tile = 16 px; the post stands on the tile, the top pokes above it like today's).
Base picture: post, arm, cage, footing; the glass is left dark ('g'/'G') so the flame frames show through.
Flame: 5 looping pictures that fill the glass; '.' = see-through (cage bars, soot stay visible).
(ox, oy) = the base picture's top-left from the tile top-left. (fx, fy) = the flame picture's bottom-middle:
its left = fx - width//2, its rows run fy-height .. fy-1.  'w' (arm hung out west) = mirror the picture
across the tile's middle (x -> 15 - x), so ox_w = 16 - ox - width and fx_w = 16 - fx - (width % 2 == 0)."""
import json, os

PAL = {'o': '#0b0a0f',
       'L': '#7a5a42', 'l': '#5a4030', 'k': '#3b2a1e', 'K': '#2a1e16',   # wood: lit, mid, dark, rot/wet
       'I': '#8a8a90', 'i': '#5a5a64', 'j': '#3a3a42', 'q': '#6e4a32',   # iron: lit, mid, dark, rust
       'S': '#8d8692', 's': '#6b6470', 'd': '#4d4752',                   # stone
       'r': '#a08a5c', 'R': '#6e5c3a',                                    # rope
       'e': '#2e2620', 'm': '#3a502f', 'M': '#4e6a3c',                    # dirt, moss/grass
       'g': '#1c1612', 'G': '#2a2018', 'z': '#40302a',                    # empty glass, soot, soot streak
       'Y': '#ffe9a8', 'y': '#ffd27a', 'F': '#ffb347', 'O': '#e0611f'}    # flame


class C:
    """Canvas in tile coordinates (x -6..21, y -18..17); crop() gives rows + (ox, oy)."""
    X0, Y0, W, H = -6, -18, 28, 36

    def __init__(s): s.g = {}

    def p(s, x, y, c): s.g[(x, y)] = c

    def r(s, x, y, w, h, c):
        for yy in range(y, y + h):
            for xx in range(x, x + w): s.p(xx, yy, c)

    def outline(s, keep=()):
        # 1 px black ring round every drawn pixel (8 neighbours), so every part reads on dark ground
        add = []
        for (x, y) in list(s.g):
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    if (x + dx, y + dy) not in s.g: add.append((x + dx, y + dy))
        for q in add:
            if q not in keep: s.g[q] = 'o'

    def crop(s):
        xs = [x for x, _ in s.g]; ys = [y for _, y in s.g]
        x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
        rows = [''.join(s.g.get((x, y), '.') for x in range(x0, x1 + 1)) for y in range(y0, y1 + 1)]
        return dict(rows=rows, ox=x0, oy=y0)


def ground(c, x0, x1, y=15, stones=()):
    # trodden dirt round the foot, a few grass blades and pebbles, so the post sits IN the ground
    c.r(x0, y, x1 - x0 + 1, 1, 'e')
    for (x, col) in stones: c.p(x, y - 1, col); c.p(x, y, 'd')


def flames(w, h, soot_rows=0, dim=False, holes=()):
    """5 looping glass fills: warm glow, brighter core low in the middle, a flame tongue that sways one px.
    soot_rows: the top rows stay see-through (soot shows); holes: (x, y) left see-through (cage bars)."""
    out = []
    sway = [0, 1, 0, -1, 0]
    tall = [2, 3, 2, 2, 3]
    for f in range(5):
        g = [['.'] * w for _ in range(h)]
        for y in range(h):
            for x in range(w):
                if y < soot_rows: continue
                t = y / max(1, h - 1)
                edge = x in (0, w - 1)
                c = ('O' if dim else 'F') if edge else ('F' if dim else 'y')
                if y == soot_rows and soot_rows: c = 'O'
                if dim and edge and y < h // 2: c = 'O'
                g[y][x] = c
        mid = (w - 1) / 2 + sway[f] * 0.6
        cx = min(w - 2, max(1, int(round(mid))))  # the tongue never touches the cage frame
        base = h - 2
        for k in range(tall[f]):
            yy = base - k
            if soot_rows <= yy < h:
                g[yy][min(w - 1, max(0, cx))] = 'Y' if k < tall[f] - 1 else ('y' if dim else 'Y')
        if w >= 4 and not dim:  # wide glass: the core is 2 px
            g[base][min(w - 1, cx + 1 if mid <= (w - 1) / 2 else cx - 1)] = 'Y'
        if f == 3 and h > 2: g[h - 1][cx] = 'Y'  # flare frame
        for (x, y) in holes: g[y][x] = '.'
        out.append([''.join(r) for r in g])
    return out


def take_A():
    # A, the waystation post: square-hewn post with a cut top, a crossarm on top with a diagonal brace,
    # an iron hook, a 4-bar cage lantern (peaked cap, drip tray), pebbles and a dirt patch at the foot.
    c = C()
    # post x6..7, y -11..15; lit left face, dark right face, grain + a crack + a knot, wet rot at the foot
    c.r(6, -11, 1, 27, 'L'); c.r(7, -11, 1, 27, 'l')
    for y in (-4, 3, 9): c.p(6, y, 'l')
    for y in (0, 1, 2, 6): c.p(7, y, 'k')
    c.p(6, 5, 'k')  # knot
    c.r(6, 12, 2, 4, 'k'); c.p(6, 12, 'l'); c.p(7, 15, 'K'); c.p(6, 15, 'K')
    c.p(6, -11, 'l'); c.p(7, -11, 'k')  # sawn end, darker
    # crossarm y -9..-8, x 3..15, sticks out past the post on both sides; top lit, underside dark, end grain
    c.r(3, -9, 13, 1, 'L'); c.r(3, -8, 13, 1, 'l')
    for x in (5, 10, 13): c.p(x, -8, 'k')
    c.p(3, -9, 'l'); c.p(3, -8, 'k'); c.p(15, -9, 'l'); c.p(15, -8, 'k')
    c.p(6, -9, 'l'); c.p(7, -9, 'k')  # the post shows through the joint
    c.p(7, -10, 'i')  # iron peg through the joint
    # brace: diagonal from the post up to the arm
    for i, (x, y) in enumerate([(8, -3), (9, -4), (10, -5), (11, -6), (12, -7)]): c.p(x, y, 'l' if i % 2 else 'L')
    # hook + ring
    c.p(14, -7, 'j'); c.p(14, -6, 'i')
    # lantern: cap peak y-5, rim y-4 (x12..16), body y-3..0 (frame x12, x16; glass x13..15), tray y1, drip y2
    c.p(14, -5, 'I'); c.p(13, -5, 'i'); c.p(15, -5, 'j')
    c.r(12, -4, 5, 1, 'i'); c.p(12, -4, 'I'); c.p(16, -4, 'j')
    c.r(12, -3, 1, 4, 'I'); c.r(16, -3, 1, 4, 'j')
    c.r(13, -3, 3, 4, 'g')
    c.r(12, 1, 5, 1, 'i'); c.p(12, 1, 'I'); c.p(16, 1, 'q'); c.p(14, 2, 'j'); c.p(15, 1, 'q')
    # foot: dirt, pebbles, a tuft
    ground(c, 3, 10, 15, stones=[(4, 's'), (9, 'S')])
    c.p(5, 14, 'm'); c.p(8, 14, 'M'); c.p(8, 13, 'm')
    c.outline()
    b = c.crop()
    return dict(base=b, flame=flames(3, 4), fx=14, fy=1)


def take_B():
    # B, the iron lamp: cast-iron post with two collar rings, a four-sided caged lantern on top with a peaked cap and
    # finial ring, scroll brackets under the tray, stood in a cracked, chipped stone footing with moss in the crack.
    c = C()
    # stone footing y 11..15, x 3..12: top face lit, front darker, crack zigzag, a chipped top-right corner
    c.r(3, 11, 10, 1, 'S'); c.r(3, 12, 10, 3, 's'); c.r(3, 14, 10, 1, 'd'); c.r(12, 12, 1, 3, 'd')
    c.p(3, 12, 'S')
    for (x, y) in [(9, 11), (9, 12), (10, 13), (9, 14)]: c.p(x, y, 'o')  # crack
    c.p(10, 12, 'm'); c.p(11, 13, 'd'); c.p(5, 13, 'd'); c.p(4, 13, 'd')
    del c.g[(12, 11)]; c.p(11, 11, 's')  # chipped corner
    # plinth step y 9..10, x 5..10
    c.r(5, 9, 6, 1, 'S'); c.r(5, 10, 6, 1, 's'); c.p(10, 10, 'd'); c.p(10, 9, 's')
    # iron post x 7..8, y -1..8; collars at y 7 and y 1
    c.r(7, -1, 1, 10, 'I'); c.r(8, -1, 1, 10, 'j')
    c.r(6, 7, 4, 1, 'i'); c.p(6, 7, 'I'); c.p(9, 7, 'j')
    c.r(6, 1, 4, 1, 'i'); c.p(6, 1, 'I'); c.p(9, 1, 'j')
    c.p(8, 4, 'q'); c.p(7, 8, 'q'); c.p(8, 8, 'q')  # rust streaks
    # scroll brackets under the tray
    c.p(5, -2, 'i'); c.p(6, -1, 'i'); c.p(10, -2, 'j'); c.p(9, -1, 'j')
    # tray y -3, x 4..11
    c.r(4, -3, 8, 1, 'i'); c.p(4, -3, 'I'); c.p(11, -3, 'j')
    # body y -9..-4: corner bars x 5 and 10, glass x 6..9, middle bar x 7..8? no: one bar at x 8 would split 2/1;
    # the glass is 4 wide with a cross band at y -7 (see-through gaps in the flame)
    c.r(5, -9, 1, 6, 'I'); c.r(10, -9, 1, 6, 'j')
    c.r(6, -9, 4, 6, 'g'); c.r(6, -6, 4, 1, 'j'); c.p(6, -6, 'i')
    # cap: rim y -10 (x 4..11), slope y -11 (x 5..10), y -12 (x 6..9), peak y -13 (x 7..8), ring y -15..-14
    c.r(4, -10, 8, 1, 'i'); c.p(4, -10, 'I'); c.p(11, -10, 'j')
    c.r(5, -11, 6, 1, 'i'); c.p(5, -11, 'I'); c.p(6, -11, 'I'); c.p(10, -11, 'j')
    c.r(6, -12, 4, 1, 'i'); c.p(6, -12, 'I'); c.p(9, -12, 'j')
    c.p(7, -13, 'I'); c.p(8, -13, 'j')
    c.p(7, -14, 'i'); c.p(8, -14, 'j')
    ground(c, 2, 13, 15, stones=[(2, 's')]); c.p(13, 14, 'M')
    c.outline()
    b = c.crop()
    # glass rows y -9..-4 (6 tall), x 6..9: top row stays soot-dark, the cage band at y -6 shows through
    fl = flames(4, 6, soot_rows=1, holes=[(0, 3), (1, 3), (2, 3), (3, 3)])
    return dict(base=b, flame=fl, fx=8, fy=-3)


def take_C():
    # C, the old crooked post: a leaning, split post mended with a lashed splint (two rope bands), a bent arm tied on
    # with rope, a short chain, a squat tin lantern with soot-darkened glass (dim glow, soot band at the top).
    c = C()
    # post: leans; x shifts right by 1 going up at y 6 and y -4
    def post(y0, y1, x):
        c.r(x, y0, 1, y1 - y0 + 1, 'L'); c.r(x + 1, y0, 1, y1 - y0 + 1, 'l')
    post(7, 15, 5); post(-3, 6, 6); post(-10, -4, 7)
    c.p(6, 6, 'k'); c.p(7, -4, 'k')
    for y in (10, 11, 1, -6): c.p(6 if y > 6 else 7 if y > -4 else 8, y, 'k')  # grain
    c.r(5, 13, 2, 3, 'k'); c.p(5, 15, 'K'); c.p(6, 15, 'K')
    c.p(7, -10, 'k'); c.p(8, -10, 'k')  # rotten top
    # splint, lashed on the left, y 3..12 x 4
    c.r(4, 3, 1, 10, 'k'); c.p(4, 3, 'l')
    for y in (5, 10):
        c.r(4, y, 3, 1, 'r'); c.p(6, y, 'R')
        c.p(4, y + 1, 'R')
    # bent arm: out of the post at y -8, kinks up one then droops at the end
    for (x, y) in [(9, -8), (10, -8), (11, -9), (12, -9), (13, -9), (14, -8)]:
        c.p(x, y, 'L'); c.p(x, y + 1, 'l')
    c.p(14, -7, 'k')
    # rope lashing at the arm joint
    c.p(8, -8, 'r'); c.p(8, -7, 'R'); c.p(9, -7, 'r'); c.p(9, -6, 'R')
    # chain: 2 links
    c.p(14, -6, 'j'); c.p(14, -5, 'i')
    # lantern: dome y -4..-3, rim y -2, body y -1..2 (glass x 13..15), base y 3 (x 12..16), x 12..16
    c.r(13, -4, 3, 1, 'i'); c.p(13, -4, 'I')
    c.r(12, -3, 5, 1, 'i'); c.p(12, -3, 'I'); c.p(16, -3, 'j')
    c.r(12, -2, 1, 5, 'i'); c.r(16, -2, 1, 5, 'j'); c.p(12, -2, 'I')
    c.r(13, -2, 3, 4, 'G'); c.p(15, -2, 'z')  # soot streak in the top corner
    c.r(12, 2, 5, 1, 'i'); c.p(12, 2, 'I'); c.p(16, 2, 'q'); c.p(13, 2, 'q')
    c.p(14, 3, 'j')
    # foot: dirt, a stone the post leans on, weeds
    ground(c, 2, 10, 15, stones=[(8, 's')])
    c.p(3, 14, 'm'); c.p(3, 13, 'M'); c.p(7, 14, 'm')
    c.outline()
    b = c.crop()
    # owner (Dec 20): the crooked lanterns read unlit; a full warm glow now, soot only as one streak in the top corner
    fl = flames(3, 4, holes=[(2, 0)])
    return dict(base=b, flame=fl, fx=14, fy=2)


TAKES = {'A': take_A(), 'B': take_B(), 'C': take_C()}


def rgb(c): return tuple(int(PAL[c][i:i + 2], 16) for i in (1, 3, 5))


if __name__ == '__main__':
    here = os.path.dirname(os.path.abspath(__file__)); root = os.path.dirname(os.path.dirname(here))
    with open(os.path.join(here, 'lantern2.json'), 'w') as f:
        json.dump({'pal': PAL, 'takes': TAKES}, f, separators=(',', ':'))
    from PIL import Image
    S = 10; tiles = []
    for k, t in TAKES.items():
        b = t['base']; rows = b['rows']; w, h = len(rows[0]), len(rows)
        for withf in (False, True):
            im = Image.new('RGB', (w + 4, h + 4), (32, 30, 26))
            for y, r in enumerate(rows):
                for x, c in enumerate(r):
                    if c != '.': im.putpixel((x + 2, y + 2), rgb(c))
            if withf:
                fl = t['flame'][0]; fw, fh = len(fl[0]), len(fl)
                bx = t['fx'] - fw // 2 - b['ox'] + 2; by = t['fy'] - fh - b['oy'] + 2
                for y, r in enumerate(fl):
                    for x, c in enumerate(r):
                        if c != '.': im.putpixel((bx + x, by + y), rgb(c))
            tiles.append(im.resize((im.width * S, im.height * S), Image.NEAREST))
    W = sum(t.width + 20 for t in tiles); H = max(t.height for t in tiles)
    sh = Image.new('RGB', (W, H), (10, 10, 12)); x = 0
    for t in tiles: sh.paste(t, (x, 0)); x += t.width + 20
    os.makedirs(os.path.join(root, 'out'), exist_ok=True); sh.save(os.path.join(root, 'out/lantern2-sheet.png'))
    for k, t in TAKES.items(): print(k, 'base', len(t['base']['rows'][0]), 'x', len(t['base']['rows']), 'at', t['base']['ox'], t['base']['oy'], 'flame', t['fx'], t['fy'])

# Art 1 (Dec 20): also write the game's copy, js/data/lantern2.js (shown only with ?lamp=A|B|C until he picks).
if __name__ == '__main__':
    import json as _j, os as _o
    _r=_o.path.dirname(_o.path.dirname(_o.path.dirname(_o.path.abspath(__file__))))
    _d=_j.load(open(_o.path.join(_r,'tools/lantern2/lantern2.json')))
    open(_o.path.join(_r,'js/data/lantern2.js'),'w').write("// OLD1 lantern pilot (Art 1 DRAFT, Dec 20): three takes as pixel pictures (numbers only; written by tools/lantern2/draw.py).\n'use strict';\nconst LANTERN2="+_j.dumps(_d,separators=(',',':'))+";\n")
