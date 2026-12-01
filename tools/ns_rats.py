"""Big rat family, FRONT (south: walking toward the camera) and BACK (north: walking away) views, draft (Art 1, v0.292).
Old Gnawbone (boss), the big tunnel rat (brat) and the Pale Rat (the brat's white colourway). Not in the game yet.
Same approach as the horse north/south views (tools/horse_south.py / horse_north.py): hand-drawn grids at real size,
one letter per pixel, feet on the bottom row, centred, never mirrored; same colours, outline and light from above as
the side views (SPR.gnaw with RAT_PAL.gnaw; REDO_SPR.brat with REDO_PAL.brat / REDO_PAL.palerat in js/data/sprites.js).
python3 tools/ns_rats.py            -> GIF clips in docs/media/clips/ (v0.292-ns-*.gif) and stills in /tmp/ns_rats/
python3 tools/ns_rats.py --stills   -> only the stills (for checking)

Grids: S_FRAMES[rat][pose] / N_FRAMES[rat][pose], rat in ('gnaw', 'brat'), pose 'stand' (1 frame) or 'walk' (4 frames:
step A, stand, step B, stand). The Pale Rat uses the brat grids with PALS['palerat'].
Drawing: the symmetric part of each body is written as its left half (the last letter is the centre column) and
mirrored by mirror(); the lopsided details (torn ear, scars, the bone in Gnawbone's tail, the tail swing) are stamped
on top afterwards, so the finished frames are not mirror images."""
import json, os, re, sys
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..')
K = '#0b0a0f'

# Palettes: the side views' colours (RAT_PAL.gnaw, REDO_PAL.brat, REDO_PAL.palerat), plus D (a deeper shade for the far
# legs and the inside of the ears from behind) where the side palette has none.
PALS = {
    'gnaw': {'k': K, 'A': '#7a665a', 'a': '#56463d', 'd': '#352a24', 'D': '#261e1a', 'p': '#b07a76', 'P': '#8a5a56',
             'S': '#a87a72', 'Y': '#ecd890', 'e': '#ff2a20', 'w': '#ece4d0', 'W': '#a89e88', 'c': '#8a8a92', 'C': '#8a5232'},
    'brat': {'k': K, 'A': '#6e5c4e', 'a': '#54463c', 'd': '#3a302a', 'D': '#2a221e', 'p': '#c98a86', 'P': '#9a6a66',
             'e': '#ff3b30', 'y': '#e0c070', 'm': '#7e6e60', 'S': '#a88880'},
    'palerat': {'k': K, 'A': '#ece6e0', 'a': '#c8c0b8', 'd': '#968c86', 'D': '#706864', 'p': '#c98a86', 'P': '#9a6a66',
                'e': '#ff2020', 'y': '#e0c070', 'm': '#d8cec8', 'S': '#e0a0a0'},
}

def mirror(half):
    """Left half (centre column last) -> full row."""
    return [r + r[-2::-1] for r in half]

def stamp(g, x, y, s):
    """Write string s into grid g (list of lists) at x, y ('.' in s = leave as is, ' ' = clear)."""
    for i, ch in enumerate(s):
        if ch == '.': continue
        if 0 <= y < len(g) and 0 <= x + i < len(g[0]): g[y][x + i] = '.' if ch == ' ' else ch

def grid(rows): return [list(r) for r in rows]
def rows(g): return [''.join(r) for r in g]

def outline(g):
    """Close the outline: any empty pixel touching a coloured (non-outline) pixel becomes outline."""
    H, W = len(g), len(g[0]); add = []
    for y in range(H):
        for x in range(W):
            if g[y][x] != '.': continue
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                X, Y = x + dx, y + dy
                if 0 <= X < W and 0 <= Y < H and g[Y][X] not in '.k': add.append((x, y)); break
    for x, y in add: g[y][x] = 'k'
    return g

def leg(g, x, top, foot, w=2, col='d', toe='p'):
    """A rat leg: short and straight down (area-rules 'Legs and feet'), w px wide, a small pink foot on row `foot`."""
    for y in range(top, foot):
        for i in range(w): g[y][x + i] = col
    for i in range(w): g[foot][x + i] = toe

# ---------------------------------------------------------------------------------------------------------------- GNAWBONE
# Drawn on a 27 x 25 canvas centred on column 13, then padded to 37 x 25 (centred on column 18, room for the tail and
# bone from behind); feet outline on row 24 (the side view is 48 x 23 with ~21 rows of rat).
GW, GH = 27, 25
PAD = 5                                  # room either side for the bone and the tail swinging

def pad(g, n=PAD): return [['.'] * n + r + ['.'] * n for r in g]

def spike(g, x, top, h):
    """A spike h px tall standing on row `top`, light with a black outline on both sides (so it reads over fur too)."""
    for i in range(1, h + 1):
        y = top - i
        if y < 0: continue
        g[y][x] = 'A'; g[y][x - 1] = 'k'; g[y][x + 1] = 'k'
    if top - h - 1 >= 0: g[top - h - 1][x] = 'k'

def ell(cx, cy, rx, ry, W, H):
    """Pixels inside an ellipse; cx = 13.5 puts the middle on column 13."""
    return {(x, y) for y in range(H) for x in range(W) if ((x + .5 - cx) / rx) ** 2 + ((y + .5 - cy) / ry) ** 2 <= 1}

def fill(g, px, top, bot, lit='A', base='a', shade='d', fur=True):
    """Fill pixels with light from above: lit on the top rows, shade on the bottom rows; `fur` dapples the boundary."""
    for x, y in px:
        k = (y - top) / max(1, bot - top)
        c = lit if k < 0.18 else shade if k > 0.78 else base
        if fur and 0.18 <= k < 0.26 and (x + y) % 2: c = lit          # bristly edge between light and base
        if fur and 0.70 <= k <= 0.78 and (x + y) % 2: c = shade
        g[y][x] = c

def ring(g, px, col='k'):
    """Outline the outer edge of a shape inside the grid (used where the shape sits on top of another one)."""
    for x, y in px:
        if any((x + dx, y + dy) not in px for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))): g[y][x] = col

def put(g, pts, c):
    for x, y in pts:
        if 0 <= y < len(g) and 0 <= x < len(g[0]): g[y][x] = c

def line(g, pts, c):
    """A 1-px line through the points (Bresenham, diagonal steps allowed, as the side view's tail)."""
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        dx, dy = abs(x1 - x0), -abs(y1 - y0); sx = 1 if x1 > x0 else -1; sy = 1 if y1 > y0 else -1; e = dx + dy
        while True:
            put(g, [(x0, y0)], c)
            if (x0, y0) == (x1, y1): break
            e2 = 2 * e
            if e2 >= dy: e += dy; x0 += sx
            if e2 <= dx: e += dx; y0 += sy

def blank(g): return [['.'] * len(g[0]) for _ in g]

def over(bot, top, sep=True):
    """Lay `top` over `bot`. sep: where a top pixel touches a pixel left showing from bot, that bot pixel turns
    outline, so the two shapes stay apart (the bone tucked behind his hip, the tail behind a leg)."""
    H, W = len(bot), len(bot[0]); g = [r[:] for r in bot]
    for y in range(H):
        for x in range(W):
            if top[y][x] != '.': g[y][x] = top[y][x]
    if sep:
        for y in range(H):
            for x in range(W):
                if top[y][x] in '.k': continue
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    X, Y = x + dx, y + dy
                    if 0 <= X < W and 0 <= Y < H and top[Y][X] == '.' and g[Y][X] not in '.k': g[Y][X] = 'k'
    return g

def bone_v(g, bx, top, h=7):
    """A bone standing up: shaft h px from row `top`, a two-knob end above and below, bone-shadow on the knob middles
    and one shadow pixel low on the shaft (light from above)."""
    put(g, [(bx, y) for y in range(top, top + h)], 'w'); put(g, [(bx, top + h - 2)], 'W')
    for y in (top - 1, top + h):
        put(g, [(bx - 1, y), (bx + 1, y)], 'w'); put(g, [(bx, y)], 'W')

def head_fill(g, px, top, bot):
    """The head faces up toward the light: lit over the top half, base below, shade on the chin."""
    for x, y in px:
        k = (y - top) / max(1, bot - top)
        g[y][x] = 'A' if k < 0.36 else 'd' if k > 0.86 else 'a'

def bone_h(g, x, y):
    """A small bone lying flat, 5 px long, knobs at both ends (x = left knob, y = shaft row)."""
    put(g, [(x, y - 1), (x, y + 1), (x + 4, y - 1), (x + 4, y + 1)], 'w')
    put(g, [(x, y), (x + 4, y)], 'W'); put(g, [(x + 1, y), (x + 2, y), (x + 3, y)], 'w'); put(g, [(x + 3, y)], 'W')

def gnaw_s(phase, tail=0):
    """FRONT. phase: 0 stand, 1 step A (our left front paw and his right hind lifted), 2 step B (the other pair).
    The spiky hump rising behind the head, round pink ears, the head in front with beady red eyes on the sides, the
    snout tapering down to a pink nose and the two long yellow incisors (nearest the camera, so lowest), short front
    legs under the shoulders, the hind feet further out, darker and a row higher (further away)."""
    g = [['.'] * GW for _ in range(GH)]
    # legs (behind the body): short, straight down, small pink feet
    lf = {1: (1, 0), 2: (0, 1)}.get(phase, (0, 0)); lh = {1: (0, 1), 2: (1, 0)}.get(phase, (0, 0))
    leg(g, 7, 19, 23 - lf[0]); leg(g, 18, 19, 23 - lf[1])
    leg(g, 4, 18, 22 - lh[0], 1, 'D', 'P'); leg(g, 22, 18, 22 - lh[1], 1, 'D', 'P')
    # body: the hump seen from the front and above
    body = ell(13.5, 12.8, 11.3, 8.4, GW, GH)
    fill(g, body, 4, 21)
    # spikes along the top of the hump, shaggier bristles out at the shoulders
    for x, h in ((4, 1), (6, 2), (9, 2), (11, 3), (13, 3), (15, 3), (17, 2), (20, 2), (22, 1)):
        top = min(y for X, y in body if X == x)
        put(g, [(x, top - i) for i in range(1, h + 1)], 'A')
    put(g, [(1, 10), (25, 11), (1, 14)], 'a')
    # scars across the hump and his left shoulder
    put(g, [(6, 8), (7, 9), (8, 9)], 'S'); put(g, [(20, 14), (21, 15), (22, 16)], 'S')
    # ears: round, pink inside, standing out past the sides of the head; his left (our right) torn
    for cx in (8.5, 18.5):
        e = ell(cx, 8.0, 2.7, 2.6, GW, GH); put(g, e, 'P'); put(g, ell(cx, 8.4, 1.6, 1.5, GW, GH), 'p'); ring(g, e)
    put(g, [(19, 6), (20, 7), (19, 7)], 'k'); put(g, [(20, 6)], 'A')
    # head
    head = ell(13.5, 12.8, 5.6, 4.6, GW, GH)
    snout = {(x, y) for y, (a, b) in zip(range(15, 21), ((10, 16), (10, 16), (11, 15), (11, 15), (12, 14), (12, 14))) for x in range(a, b + 1)}
    hs = head | snout
    head_fill(g, hs, 8, 20)
    put(g, [(13, y) for y in range(10, 18)], 'A')                     # the ridge of the snout catches the light
    ring(g, hs)
    put(g, [(12, 18), (13, 18), (14, 18)], 'p'); put(g, [(12, 18), (14, 18)], 'P')     # nose
    put(g, [(13, 19)], 'k')
    put(g, [(12, 19), (14, 19), (12, 20), (14, 20)], 'Y'); put(g, [(13, 20)], 'k')     # two long incisors
    put(g, [(11, 20), (15, 20)], 'k'); put(g, [(12, 21), (13, 21), (14, 21)], 'k')
    put(g, [(10, 12), (16, 12)], 'e')                                 # beady red eyes on the sides of the head
    put(g, [(10, 11), (16, 11)], 'k')                                 # brow over each eye
    put(g, [(17, 10), (15, 9)], 'S')                                  # scar across his brow (his left)
    g = pad(g)
    # the bone, curled in his tail, standing up behind his right hip (our left), on its own layer under the body (padded
    # coords, centre 18). The tail runs out from behind his hind leg and wraps once round the middle of the bone; bone
    # and curl sway together a frame behind the hips (tail -1 / 0 / 1) while the root stays put, so the tail flexes.
    b = blank(g); bx = 3 + tail
    bone_v(b, bx, 13)
    line(b, [(10, 18), (bx + 2, 17), (bx + 1, 16)], 'P')               # from under the hip to the bone
    put(b, [(bx, 16), (bx - 1, 16), (bx - 1, 17)], 'P')               # the wrap across the front of the bone, tip tucked
    return outline(over(outline(b), g))

def gnaw_n(phase, tail):
    """BACK. tail: -1, 0, 1 = the tail's curl and the bone swung left / middle / right (they lag a frame behind the hips).
    Pear-shaped from behind: the back of the head with the ears peeking over the far side of the hump (further away =
    higher on screen), spikes along the top of the hump and a bristly ridge down the spine toward us, a big round rump,
    hind feet with pink soles, and the long tail out from under the rump, across his right foot and curling up round
    his bone (as in the side view)."""
    g = [['.'] * GW for _ in range(GH)]
    lh = {1: (1, 0), 2: (0, 1)}.get(phase, (0, 0))
    # hind legs: short and thick, the pink sole showing when the foot lifts (the front legs are hidden by the rump)
    for x, l in ((6, lh[0]), (19, lh[1])):
        leg(g, x, 19, 23 - l, 2)
    # head and ears (behind the hump, peeking over it); torn ear on his left = our left from behind
    for cx in (8.0, 19.0):
        e = ell(cx, 3.0, 2.3, 2.3, GW, GH); put(g, e, 'P'); put(g, ell(cx, 2.6, 1.2, 1.2, GW, GH), 'p'); ring(g, e)
    put(g, [(6, 1), (7, 1)], '.'); put(g, [(6, 2), (7, 2), (8, 1)], 'k')
    head = ell(13.5, 4.6, 5.4, 3.6, GW, GH); head_fill(g, head, 1, 9); ring(g, head)
    # body: narrower shoulders, big round rump
    body = ell(13.5, 10.6, 9.0, 4.8, GW, GH) | ell(13.5, 14.6, 11.4, 7.0, GW, GH)
    fill(g, body, 6, 21)
    ring(g, body)
    # spikes: a crest down the middle where the spine curves over the hump, bristles out on the shoulders
    for x, h in ((11, 2), (13, 3), (15, 2)):
        spike(g, x, min(y for X, y in body if X == x) + 1, h)
    for x, h in ((7, 1), (20, 1)):
        spike(g, x, min(y for X, y in body if X == x) + 1, h)
        # spine: a bristly ridge down the middle of the back toward us (light tufts with dark between)
    for y in range(8, 18):
        put(g, [(13, y)], 'A' if y % 3 != 1 else 'd')
    for y in (9, 12, 15): put(g, [(12, y), (14, y)], 'A')
    put(g, [(19, 12), (20, 13), (21, 13)], 'S'); put(g, [(6, 10), (7, 10)], 'S')
    g = pad(g)
    # tail (padded coords, centre 18): out from under the rump, over his right ankle (it's nearer us), then curling up
    # round the bone, which stands just outside his right hip; the curl sways a frame behind the hips
    # The whole tail swings: the root under the rump stays put, the middle moves 1 px, the curl and the bone 2 px.
    # The bone sits on its own layer (it tucks behind his hip when it swings in); the tail lies over everything.
    t = tail; bx = 31 + 2 * t
    b = blank(g); bone_v(b, bx, 16)
    g = over(outline(b), g)
    tl = blank(g)
    line(tl, [(18, 21), (20, 23), (22, 23), (24 + t, 22), (bx - 2, 22), (bx - 1, 21)], 'P')
    put(tl, [(bx - 1, 20), (bx - 1, 19), (bx, 19), (bx + 1, 19), (bx + 1, 18)], 'P')   # wrapped round the bone, tip up
    return outline(over(g, tl, sep=False))

# ------------------------------------------------------------------------------------------------- BIG TUNNEL RAT / PALE
# A small Gnawbone: drawn on a 17 x 15 canvas centred on column 8, padded to 25 x 15 (centred on column 12) for the
# tail from behind; feet outline on row 14 (the side view is 29 x 13).
BW, BH, BPAD = 17, 15, 4

def brat_s(phase, tail=0):
    """FRONT: shaggy spikes on the hump, round ears, red eyes, a pointed snout with a pink nose and long yellow teeth,
    a mangy bald patch on his right shoulder (our left), short legs, pink feet."""
    g = [['.'] * BW for _ in range(BH)]
    lf = {1: (1, 0), 2: (0, 1)}.get(phase, (0, 0)); lh = {1: (0, 1), 2: (1, 0)}.get(phase, (0, 0))
    leg(g, 4, 11, 13 - lf[0], 1); leg(g, 12, 11, 13 - lf[1], 1)
    leg(g, 2, 10, 12 - lh[0], 1, 'D', 'P'); leg(g, 14, 10, 12 - lh[1], 1, 'D', 'P')
    body = ell(8.5, 8.0, 7.2, 4.5, BW, BH)
    fill(g, body, 4, 12)
    for x, h in ((3, 1), (5, 1), (7, 1), (9, 1), (11, 1), (13, 1)):       # spikes in the base colour, as on the side view
        top = min(y for X, y in body if X == x); put(g, [(x, top - i) for i in range(1, h + 1)], 'a')
    put(g, [(2, 7), (3, 7), (3, 8), (2, 9)], 'm')                     # the mangy patch (bald, lighter skin)
    for cx in (5.0, 12.0):
        e = ell(cx, 5.4, 1.8, 1.8, BW, BH); put(g, e, 'P'); put(g, ell(cx, 5.6, 1.0, 1.0, BW, BH), 'p'); ring(g, e)
    head = ell(8.5, 7.8, 3.6, 2.6, BW, BH)
    snout = {(x, y) for y, (a, b) in zip(range(9, 12), ((6, 10), (7, 9), (7, 9))) for x in range(a, b + 1)}
    hs = head | snout
    head_fill(g, hs, 5, 12)
    put(g, [(8, y) for y in range(7, 11)], 'A')
    ring(g, hs, 'D')                                                  # small head: a dark edge, not black (black clogs it)
    put(g, [(x, y) for x, y in hs if y >= 10 and any((x + d, y) not in hs for d in (-1, 1))], 'k')   # black only round the snout tip
    put(g, [(7, 11), (8, 11), (9, 11)], 'p'); put(g, [(7, 11), (9, 11)], 'P')          # nose
    put(g, [(7, 12), (9, 12), (7, 13), (9, 13)], 'y'); put(g, [(8, 12), (8, 13)], 'k')  # long yellow teeth
    put(g, [(6, 12), (10, 12), (6, 13), (10, 13)], 'k'); put(g, [(7, 14), (8, 14), (9, 14)], 'k')
    put(g, [(6, 7), (10, 7)], 'e')
    put(g, [(13, 9), (14, 10)], 'S')                                  # an old scar on his left flank
    g = pad(g, BPAD)
    # the bare tail peeking out behind his right hind leg (our left), its tip swaying a frame behind the hips
    b = blank(g); line(b, [(6, 10), (3, 10), (2 + tail, 9)], 'P')
    return outline(over(outline(b), g))

def brat_n(phase, tail):
    """BACK: ears peeking over the hump, a shaggy spiky crest and spine ridge, round rump, the mangy patch on his right
    side (our right from behind), hind feet with pink soles, the bare tail out from under the rump and trailing off to
    one side on the ground, its tip swaying a frame behind the hips (tail -1 / 0 / 1)."""
    g = [['.'] * BW for _ in range(BH)]
    lh = {1: (1, 0), 2: (0, 1)}.get(phase, (0, 0))
    for x, l in ((3, lh[0]), (12, lh[1])): leg(g, x, 11, 13 - l, 2)
    for cx in (5.0, 12.0):
        e = ell(cx, 2.9, 1.7, 1.7, BW, BH); put(g, e, 'P'); put(g, ell(cx, 2.6, 0.9, 0.9, BW, BH), 'p'); ring(g, e)
    head = ell(8.5, 3.6, 3.6, 2.4, BW, BH); head_fill(g, head, 1, 6)
    body = ell(8.5, 7.2, 5.8, 3.0, BW, BH) | ell(8.5, 9.2, 7.3, 4.0, BW, BH)
    fill(g, body, 5, 13); ring(g, body, 'D')
    for x, h in ((6, 1), (8, 1), (10, 1)):
        spike(g, x, min(y for X, y in body if X == x) + 1, h)
        put(g, [(x, min(y for X, y in body if X == x) - i) for i in range(h)], 'a')
    for y in (6, 8, 10): put(g, [(8, y)], 'A')                       # light tufts down the spine
    put(g, [(13, 8), (14, 8), (13, 9), (14, 10)], 'm')                # the mangy patch
    g = pad(g, BPAD)
    # the tail drapes over his right ankle (it's nearer us than the leg, the foot still shows under it) and runs out
    # to the side; padded coords, centre 12. Root fixed, middle swings 1 px, the tip 1 px more and lifts as it swings out
    t = tail
    tl = blank(g)
    line(tl, [(12, 12), (13, 13), (14, 13), (16 + t, 12), (19 + t, 12), (20 + t + (t < 0), 11 - (t > 0))], 'P')
    return outline(over(g, tl, sep=False))

def to_img(g, pal):
    im = Image.new('RGBA', (len(g[0]), len(g)), (0, 0, 0, 0))
    for y, r in enumerate(g):
        for x, c in enumerate(r):
            if c != '.': im.putpixel((x, y), tuple(int(pal[c][i:i + 2], 16) for i in (1, 3, 5)) + (255,))
    return im

TAILS = ((1, 0), (0, 1), (2, 0), (0, -1))      # (step, tail sway) per walk frame: the tail lags a frame behind the hips
S_FRAMES = {'gnaw': {'stand': [rows(gnaw_s(0))], 'walk': [rows(gnaw_s(p, t)) for p, t in TAILS]},
            'brat': {'stand': [rows(brat_s(0))], 'walk': [rows(brat_s(p, t)) for p, t in TAILS]}}
N_FRAMES = {'gnaw': {'stand': [rows(gnaw_n(0, 0))], 'walk': [rows(gnaw_n(p, t)) for p, t in TAILS]},
            'brat': {'stand': [rows(brat_n(0, 0))], 'walk': [rows(brat_n(p, t)) for p, t in TAILS]}}

# ------------------------------------------------------------------------------------------------------------- EXPORT
BG = (112, 128, 104, 255)       # bright plain mid grey-green ground
SHADOW = (0, 0, 0, 60)
WALK_MS = 180                   # the game swaps walk frames every 1/6 s (167 ms, js/render.js walkFrame); a touch slower
SCALE = 6
CLIPS = os.path.join(ROOT, 'docs', 'media', 'clips')

def side_frames():
    """Today's side views from js/data/sprites.js: (stand, step) grids and palettes for gnaw, brat and palerat."""
    src = open(os.path.join(ROOT, 'js', 'data', 'sprites.js')).read()
    gn = json.loads(re.search(r'\n  gnaw:(\[.*?\]),\n', src).group(1))
    gs = json.loads(re.search(r'\n  gnawstep:(\[.*?\]),\n', src).group(1))
    i = src.index('const REDO_SPR=') + 15; R = json.loads(src[i:src.index(';\nconst REDO_PAL', i)])
    i = src.index('const REDO_PAL=') + 15; RP = json.loads(src[i:src.index(';', i)])
    return {'gnaw': ((gn, gs), PALS['gnaw']), 'brat': ((R['brat'], R['bratstep']), RP['brat']),
            'palerat': ((R['palerat'], R['paleratstep']), RP['palerat'])}

def shadow_under(c, cx, by, w):
    sh = Image.new('RGBA', (w, 2), SHADOW); c.alpha_composite(sh, (cx - w // 2, by - 1))

def panel_frames(rat, pal, side, i):
    """The i-th frame of each of side / front / back walking (side: stand, step, stand, step like the game)."""
    big = rat if rat == 'gnaw' else 'brat'
    sd = side[i % 2]                                     # 0 stand, 1 step
    fr = S_FRAMES[big]['walk'][i % 4]; bk = N_FRAMES[big]['walk'][i % 4]
    return [to_img(sd, pal), to_img(fr, pal), to_img(bk, pal)]

def strip_clip(rats, path, n=12):
    """Rows of side | front | back walking, feet on one baseline per row; a stand frame held first."""
    SF = side_frames()
    rows_ = []
    for r in rats:
        (sd, pal) = SF[r]
        stand = [to_img(sd[0], pal), to_img(S_FRAMES['gnaw' if r == 'gnaw' else 'brat']['stand'][0], pal),
                 to_img(N_FRAMES['gnaw' if r == 'gnaw' else 'brat']['stand'][0], pal)]
        rows_.append([stand] + [panel_frames(r, pal, sd, i) for i in range(n)])
    pw = [max(rw[0][k].width for rw in rows_) for k in range(3)]
    rh = max(rw[0][0].height for rw in rows_) + 4
    W = sum(pw) + 6 * 4; H = rh * len(rats) + 2
    out = []
    for f in range(n + 1):
        c = Image.new('RGBA', (W, H), BG)
        for ri, rw in enumerate(rows_):
            x = 4; base = rh * (ri + 1) - 1
            for k in range(3):
                im = rw[f][k]
                cx = x + pw[k] // 2
                shadow_under(c, cx, base, max(8, im.width * 2 // 3 if k else im.width // 2))
                c.alpha_composite(im, (cx - im.width // 2, base - im.height))
                x += pw[k] + 8
        out.append(c)
    save_gif(out, [700] + [WALK_MS] * n, path)

def save_gif(frames, durs, path, S=SCALE):
    q = [f.resize((f.width * S, f.height * S), Image.NEAREST).convert('RGB').quantize(colors=255, dither=Image.Dither.NONE) for f in frames]
    q[0].save(path, save_all=True, append_images=q[1:], duration=durs, loop=0, disposal=1)
    print('wrote', os.path.relpath(path, ROOT), q[0].size, len(q), 'frames', os.path.getsize(path) // 1024, 'KB')

def turn_clip(path, S=4):
    """Gnawbone walking a loop on plain ground: side-on along the top and bottom, front walking down the right side,
    back walking up the left. View rule as the horses: front/back only while moving steeper than 60 degrees from
    horizontal, back to side-on under 50 degrees (diagonals stay side-on, no flicker)."""
    import math
    SF = side_frames(); (sd, pal) = SF['gnaw']
    side = [to_img(sd[0], pal), to_img(sd[1], pal)]
    sideL = [im.transpose(Image.FLIP_LEFT_RIGHT) for im in side]      # the game flips side views to face left
    front = [to_img(g, pal) for g in S_FRAMES['gnaw']['walk']]
    back = [to_img(g, pal) for g in N_FRAMES['gnaw']['walk']]
    W, H = 170, 120
    # path: a rounded rectangle (stadium corners), feet position
    x0, y0, x1, y1, r = 40, 40, 130, 100, 22
    pts = []
    def seg(ax, ay, bx, by_, n):
        for i in range(n): pts.append((ax + (bx - ax) * i / n, ay + (by_ - ay) * i / n))
    def arc(cx, cy, a0, a1, n):
        for i in range(n):
            a = a0 + (a1 - a0) * i / n; pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    step = 0.5                                                         # px of path per sample
    L = lambda a, b: int(abs(b - a) / step)
    seg(x0 + r, y0, x1 - r, y0, L(x0 + r, x1 - r)); arc(x1 - r, y0 + r, -math.pi / 2, 0, int(r * math.pi / 2 / step))
    seg(x1, y0 + r, x1, y1 - r, L(y0 + r, y1 - r)); arc(x1 - r, y1 - r, 0, math.pi / 2, int(r * math.pi / 2 / step))
    seg(x1 - r, y1, x0 + r, y1, L(x1 - r, x0 + r)); arc(x0 + r, y1 - r, math.pi / 2, math.pi, int(r * math.pi / 2 / step))
    seg(x0, y1 - r, x0, y0 + r, L(y1 - r, y0 + r)); arc(x0 + r, y0 + r, math.pi, 3 * math.pi / 2, int(r * math.pi / 2 / step))
    speed = 26.0                                                       # px a second at 1x (a slow boss amble)
    dt = 0.06
    total = len(pts) * step / speed
    out, durs = [], []
    view, facing = 'side', 1
    t = 0.0
    while t < total:
        i = int(t * speed / step) % len(pts)
        j = (i + 4) % len(pts)
        dx, dy = pts[j][0] - pts[i][0], pts[j][1] - pts[i][1]
        ang = math.degrees(math.atan2(abs(dy), abs(dx)))
        if view == 'side' and ang > 60: view = 'front' if dy > 0 else 'back'
        elif view != 'side' and ang < 50: view = 'side'
        if abs(dx) > 0.01: facing = 1 if dx > 0 else -1
        f = int(t * 6) % 4
        if view == 'side': im = (side if facing > 0 else sideL)[1 if f % 2 else 0]
        elif view == 'front': im = front[f]
        else: im = back[f]
        c = Image.new('RGBA', (W, H), BG)
        fx, fy = round(pts[i][0]), round(pts[i][1])
        shadow_under(c, fx, fy + 1, 24)
        c.alpha_composite(im, (fx - im.width // 2, fy - im.height + 1))
        out.append(c); durs.append(int(dt * 1000)); t += dt
    save_gif(out, durs, path, S)

def stills(D):
    """Every frame at 1x and 6x, plus a 3x sheet, for the squint test."""
    SF = side_frames(); sheet = []
    for r in ('gnaw', 'brat', 'palerat'):
        big = r if r == 'gnaw' else 'brat'; pal = SF[r][1]
        fr = [SF[r][0][0]] + S_FRAMES[big]['stand'] + S_FRAMES[big]['walk'] + N_FRAMES[big]['stand'] + N_FRAMES[big]['walk']
        sheet.append([to_img(g, pal) for g in fr])
    cw = max(im.width for row in sheet for im in row) + 2; ch = max(im.height for row in sheet for im in row) + 2
    sh = Image.new('RGBA', (cw * len(sheet[0]), ch * len(sheet)), BG)
    for ri, row in enumerate(sheet):
        for i, im in enumerate(row): sh.alpha_composite(im, (cw * i + 1, ch * (ri + 1) - 1 - im.height))
    sh.save(D + '/sheet-1x.png')
    for s in (3, 6): sh.resize((sh.width * s, sh.height * s), Image.NEAREST).save(D + '/sheet-%dx.png' % s)

if __name__ == '__main__':
    D = '/tmp/ns_rats'; os.makedirs(D, exist_ok=True)
    stills(D)
    json.dump({'S_FRAMES': S_FRAMES, 'N_FRAMES': N_FRAMES}, open(D + '/grids.json', 'w'))
    if '--stills' not in sys.argv:
        os.makedirs(CLIPS, exist_ok=True)
        strip_clip(['gnaw'], os.path.join(CLIPS, 'v0.292-ns-gnawbone.gif'))
        strip_clip(['brat', 'palerat'], os.path.join(CLIPS, 'v0.292-ns-bigrat.gif'))
        turn_clip(os.path.join(CLIPS, 'v0.292-ns-ratturn.gif'))
