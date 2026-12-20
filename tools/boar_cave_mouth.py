"""Boar cave mouth in Wolfwood, at Greyfang's old den spot (`obj wolf_den 26 4`): pilot, 2 takes (Art 2, BOAR1, Dec 20).

A PICTURE drawn pixel by pixel at game size (1 px = 1 game px, tiles 16 px), in full colour; the game's own light does the
rest. Not game code. The old den's footprint stays (4x2 tiles, blocking, top-left = tile 26,4); the picture spills a little
round it like the old den did (it drew from 14 px above the footprint to 8 px below).

  python3 tools/boar_cave_mouth.py            -> /tmp/boarmouth/take_a.png, take_b.png (1x, transparent) + _x4 copies
  python3 tools/boar_cave_mouth.py --film     -> also films the real Wolfwood around tile 26,4 three times (old den, A, B)
                                                 and writes docs/media/clips/v0.865-boarcave-mouth.gif (4x)
Filming opens the real game headless (like tools/prop_crop.py) and, in the page only, swaps the wolf_den's drawing for the
take's pixels (js/ is not changed), so the ground, trees, fog, hero and light are the game's own at true light.

Owner's notes (Dec 20): no glowing eyes; the rock round the mouth is real broken-rock boulders (flat faces, cracks, chunky),
not cobblestone or pillows; it plainly reads as a way IN (dark opening, a worn dirt path to it); dark inside, light only
seeping in at the lip; Wolfwood's needles, moss and roots round it; nothing overlapping wrong.

  A  "rock-ringed hole": a low needle-and-moss hump of hillside with a packed-earth face; a squat dark hole in it, a flat
     lintel slab across its top, two big broken boulders either side and small ones at its feet, a worn path in.
  B  "split in a rock face": two tall broken blocks leaning together, the dark split between them under a capstone,
     a back row of blocks peeking over with moss on the ledges, fallen boulders at the foot, a worn path in.

How it's drawn (recipe): every rock is a chunky polygon of straight cuts with three flat faces (lit top, mid front, dark
right side), black outline, a 1 px pale rim on the top face's front edge, a dark crease where front meets side, a crack or
two (dark zigzag with a lit pixel on its upper-left), a dark band where it sits in the dirt, chips at its foot and a soft
contact shadow pushed right (same recipe as the approved boulders in tools/boar_cave_mock.py). The opening is near-black
with a slightly lighter band under the lintel, and the floor shows only at the lip: dirt that fades to black over 4-5 rows
(daylight seeping in). The path is dirt in 2x2 clumps, widest at the bottom, ragged edges into the needles, split-hoof
prints going in. Needles/moss specks and fern sprigs sit on top faces and at feet; roots hang over the lintel.

References (technique only, nothing copied): searches "pixel art cave entrance top down", "video game cave entrance top
down rocks", "pixel art boulder tutorial" (Slynyrd Pixelblog 13 - rocks: outline + hard angular lines for big stones,
block in flat colour then chisel), photos "rocky cave mouth hillside forest" (Bicchu crack-like cave entrance: a tall narrow
split between leaning slabs; a cave in rocks with trees on top: roots over the lip, moss on the ledges).
 1. An opening reads as a way in when its bottom edge shows a sliver of lit floor going into black (depth), and the
    rock above it overhangs (a lintel with a dark underside), so the black isn't just a painted blob.
 2. Rocks read as rocks, not cobbles, by being few and big with clear planes; small chips only at the feet.
 3. A worn path that narrows into the opening pulls the eye in and says "walk here".
ROUND 2 (owner, Dec 20 14:13: "I like A and B mix, but B is like way too rocky, but I do like a little more rocks. It's too
symmetrical right now ... you can move the tree."):
  python3 tools/boar_cave_mouth.py --round2   -> docs/media/clips/v0.869-boarcave-mouth2.gif (A, C, D in Wolfwood, 4x)
                                                 and v0.869-boarcave-mouth2-close.png (A, C, D at 4x on flat needles, no fog)
  C  "shoulder left": A's hillside hole moved left of centre under a stepped broken shoulder (a low front block walling the
     hole's left side, a taller one behind and further out, moss spilling down it) on the LEFT only; the lintel is one slab
     leaning down to the right; the right side is plain hillside, earth face and roots with one squat half-buried boulder;
     fallen chunks only at the shoulder's foot; the path bends in from the lower right.
  D  "shoulder right, toppled slab": the hole right of centre against a stepped shoulder on the RIGHT; no lintel: a long
     slab has toppled and leans across the hole's top-left, foot in the needles; the left is open hillside with one low
     block fallen on its side; the path bends in from the lower left.
  Recipe changes from A: (1) the hill is lopsided (crest off-centre, steeper on the shoulder side, its earth face tilted and
  steeper on one side: hill()); (2) rock on one side only, built as a stepped pair (front block low, back block taller and
  set further out, overlapping so it reads as one broken mass, never stacked on top) plus moss_drape() tongues over its
  ledge; the other side stays hillside with one small boulder; (3) the path curves in at an angle (path_bent(): the middle
  line bends sideways with the square of the distance), hole and lit floor off-centre (dark_hole lit_x).
  THE TREE (film only, js/ untouched): two firs stood in front of the mouth's lower-left, both 'F' letters in
  js/data/maps/wolfwood.js `tiles` (row 0 = the line after "tiles: ["):
    - row 9 (file line 29 today, starting 'FFnnnnnFFFFnnnnnFFnnnFFFnFnvnktvF...'), column 25: its crown hid A's left boulder and the
      mouth. Change that 'F' to 'n' and put the tree at row 10, column 22 (that letter is 'n' now: change it to 'F').
    - row 10 (file line 30 today, starting 'FFFnFnnnnnnnnnnnnnnFfnnnFnFknvkkk...'), column 26: the one right behind it; once the first
      went, its crown hid the shoulder's foot and the bottom of the path. Change that 'F' to 'n' and put it at row 11,
      column 22 (now 'n': change it to 'F').
    Both new spots are on the needles west of the den, in the existing tree cluster there (no prop, mob, track or road on
    them; wolf_tracks 24 11 stays clear), and their crowns end left of the picture (world x < 400). TREE_MOVE below.
"""
import asyncio, math, os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = '/tmp/boarmouth'
T = 16
OX, OY = -16, -40          # picture origin relative to the den footprint's top-left (X, Y)
PW, PH = 96, 96            # picture size

def hx(h):
    h = h.lstrip('#'); return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))

# colours: the game's AP table (js/area.js) and Wolfwood's ground (js/data/tiles.js)
C = {k: hx(v) for k, v in dict(
    out='#0b0a0f', bould='#5a5a55', bouldHi='#7c7b73', bouldDk='#36362f', bouldDk2='#2a2a25', rim='#97968a', frontDk='#4c4c47',
    earth='#0e0b09', earthFace='#57442f', earthFace2='#3e3024', earthHi='#2a221a',
    cave='#3a3127', caveHi='#4c4032', caveDk='#1f1a15', mud='#28241b', mudDk='#1c1a14',
    path='#5a4c3d', pathHi='#6e5a48', pathDk='#4a3e31',
    needles='#3a3a2a', needleDk='#221f16', needleHi='#4a3c26', moss='#34452c', mossTop='#4d6640', mossHi='#3a4d2c', mossDk='#1e2a1a',
    fern='#2e4a2a', fernHi='#4a6a3e', root='#5a4632', rootHi='#7a6248',
    black='#030202', black2='#0a0807', lintelDk='#120e0c').items()}

def ah(x, y, s):  # stable hash 0..1 per pixel
    n = (x * 374761393 + y * 668265263 + s * 2246822519) & 0xffffffff
    n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff
    return ((n ^ (n >> 16)) & 0xffff) / 65535.0

def in_poly(x, y, pts):
    inside = False
    for i in range(len(pts)):
        (x1, y1), (x2, y2) = pts[i], pts[i - 1]
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1: inside = not inside
    return inside

def lerp_line(pts, x):
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        if x1 <= x <= x2: return y1 + (y2 - y1) * (x - x1) / max(1e-6, x2 - x1)
    return pts[0][1] if x < pts[0][0] else pts[-1][1]


class Pic:
    """An RGBA picture in den coordinates (x, y relative to the footprint's top-left)."""
    def __init__(self):
        self.px = {}
    def put(self, x, y, c, a=255):
        if not (OX <= x < OX + PW and OY <= y < OY + PH): return
        if a >= 255: self.px[(x, y)] = c + (255,); return
        old = self.px.get((x, y))
        if old is None or old[3] < 255:   # shadow on nothing yet: keep it see-through (the game's ground shows through)
            ex = old[3] / 255 if old else 0
            na = 1 - (1 - ex) * (1 - a / 255)
            self.px[(x, y)] = (0, 0, 0, int(round(na * 255))) if c == (0, 0, 0) else c + (a,)
        else:
            f = a / 255
            self.px[(x, y)] = tuple(int(round(old[i] * (1 - f) + c[i] * f)) for i in range(3)) + (255,)
    def get(self, x, y):
        return self.px.get((x, y))
    def image(self):
        im = Image.new('RGBA', (PW, PH), (0, 0, 0, 0))
        for (x, y), c in self.px.items(): im.putpixel((x - OX, y - OY), c)
        return im
    def css(self):  # [x, y, 'css colour'] for the page
        out = []
        for (x, y), c in sorted(self.px.items(), key=lambda t: (t[0][1], t[0][0])):
            col = '#%02x%02x%02x' % c[:3] if c[3] >= 255 else 'rgba(%d,%d,%d,%.3f)' % (c[0], c[1], c[2], c[3] / 255)
            out.append([x, y, col])
        return out


# ---------------- pieces ----------------
SHAPES = [  # silhouettes as fractions of (rw, hgt), round from the bottom left (several kinds so no two match)
    [(-1.0, 0), (-1.05, -0.42), (-0.72, -0.86), (-0.12, -1.0), (0.48, -0.92), (0.92, -0.58), (1.0, -0.2), (0.9, 0)],
    [(-1.0, 0), (-0.9, -0.55), (-0.45, -0.95), (0.25, -1.0), (0.8, -0.78), (1.02, -0.35), (0.95, 0)],
    [(-0.95, 0), (-1.02, -0.3), (-0.8, -0.72), (-0.3, -0.92), (0.05, -1.0), (0.62, -0.88), (1.0, -0.45), (0.98, 0)],
    [(-1.0, 0), (-1.0, -0.6), (-0.6, -1.0), (0.7, -0.95), (1.0, -0.62), (1.0, 0)],                    # a blocky slab
]

def rock(P, cx, cy, rw, hgt, s, shape=0, pts=None, ridge_f=0.5, split_f=None, moss=0.0, shadow=True, chips=True,
         underside=False, cracks=None, lean=0.18):
    """One broken rock: straight-cut silhouette, three flat faces, cracks, foot band, chips, contact shadow.
    cy = the y it sits on. pts = an explicit silhouette (den coords) instead of a SHAPES kind. underside = an overhang
    (no dirt band, a dark underside instead: for the lintel)."""
    j = lambda i, k: (ah(i, k, s) - 0.5) * 3
    if pts is None:
        pts = [(cx + fx * rw + j(i, 1), cy + fy * hgt + (j(i, 2) if fy < -0.1 else 0)) for i, (fx, fy) in enumerate(SHAPES[shape])]
    top = min(p[1] for p in pts)
    ridge = [(cx - rw - 3, cy - hgt * (ridge_f - 0.05 + ah(1, s, 90) * 0.1)), (cx - rw * 0.35, cy - hgt * (ridge_f + 0.05 + ah(2, s, 90) * 0.08)),
             (cx + rw * 0.3, cy - hgt * (ridge_f + ah(3, s, 90) * 0.1)), (cx + rw + 3, cy - hgt * (ridge_f - 0.15 + ah(4, s, 90) * 0.1))]
    split = rw * (split_f if split_f is not None else 0.25 + ah(5, s, 90) * 0.2)
    def face(x, y):
        if y < lerp_line(ridge, x): return 'top'
        if x > cx + split + (y - top) * lean: return 'side'
        return 'front'
    if shadow:
        for y in range(0, 3):
            for x in range(-rw - 1, rw + 6):
                if (x - 2) ** 2 / ((rw + 3) ** 2) + y * y / 5 <= 1: P.put(cx + x, cy + y + 1, (0, 0, 0), 90)
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    inside = {(x, y) for y in range(int(min(ys)) - 1, int(max(ys)) + 2) for x in range(int(min(xs)) - 1, int(max(xs)) + 2)
              if in_poly(x + 0.5, y + 0.5, pts)}
    for (x, y) in inside:
        if any((x + ox, y + oy) not in inside for ox, oy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
            P.put(x, y, C['out']); continue
        f = face(x, y); band = y >= cy - 2
        if f == 'top':
            c = C['bouldHi'] if ah(x, y, s + 5) > 0.06 else C['bould']
            if face(x, y + 1) != 'top': c = C['rim']
            if x > cx + rw * 0.55: c = C['bould']
        elif f == 'front':
            c = C['bould'] if ah(x // 2, y, s + 6) > 0.12 else C['frontDk']
            if band: c = C['bouldDk2'] if underside else C['bouldDk']
        else:
            c = C['bouldDk'] if ah(x // 2, y, s + 7) > 0.1 else C['bouldDk2']
            if band: c = C['bouldDk2']
        if underside and y >= cy - 1: c = C['bouldDk2']
        P.put(x, y, c)
    for y in range(int(top), cy):   # the crease where the front turns into the side
        x = int(round(cx + split + (y - top) * lean))
        if (x, y) in inside and face(x, y) != 'top' and (x + 1, y) in inside and (x - 1, y) in inside: P.put(x, y, C['bouldDk2'])
    nc = cracks if cracks is not None else 1 + (rw > 10)
    for k in range(nc):
        x = cx + int((ah(k, s, 91) - 0.6) * rw * 0.9); y = int(lerp_line(ridge, x)) - 2 - int(ah(k, s, 92) * 3)
        for i in range(5 + int(ah(k, s, 93) * min(8, hgt / 2))):
            if (x, y) not in inside or (x, y + 1) not in inside: break
            if any((x + ox, y) not in inside for ox in (-1, 1)): break
            P.put(x, y, C['bouldDk2'])
            if (x - 1, y) in inside and face(x - 1, y) != 'side': P.put(x - 1, y, C['rim'] if face(x - 1, y) == 'top' else C['bouldHi'])
            y += 1
            if ah(k, i, s + 94) < 0.4: x += 1 if ah(k, i, s + 95) < 0.6 else -1
    if moss:   # moss and fallen needles caught on the lit top face, in little clumps
        for (x, y) in sorted(inside):
            if face(x, y) != 'top' or (x, y - 1) not in inside or (x, y + 1) not in inside: continue
            if (x + 1, y) not in inside or (x - 1, y) not in inside: continue
            r = ah(x // 2, y // 2, s + 60)
            if r < moss: P.put(x, y, C['mossTop'] if ah(x, y, s + 61) < 0.45 else C['mossHi'])
            elif r < moss + 0.05 and ah(x, y, s + 62) < 0.5: P.put(x, y, C['needleHi'])
    if chips and not underside:
        for i in range(2 + (rw > 9)):
            side = -1 if i % 2 == 0 else 1
            w = 2 + int(ah(i, s, 98) * 2)
            x = (cx - rw - w - int(ah(i, s, 96) * 3)) if side < 0 else (cx + rw + 1 + int(ah(i, s, 96) * 3)); y = cy + int(ah(i, s, 97) * 2)
            for xx in range(w): P.put(x + xx, y + 1, C['out']); P.put(x + xx, y, C['bouldDk']); P.put(x + xx, y - 1, C['bouldHi'] if xx < w - 1 else C['bould'])
            for yy in (y - 1, y): P.put(x - 1, yy, C['out']); P.put(x + w, yy, C['out'])
            for xx in range(0, w): P.put(x + xx, y - 2, C['out'])
    return inside

def fern(P, x, y, s, big=False):
    """A fern sprig: a few fronds fanning up from one spot, dark under, lit on the upper-left tips."""
    fr = [(-3, -2), (-2, -3), (0, -4), (2, -3), (3, -1)] if big else [(-2, -2), (0, -3), (2, -2)]
    for i, (dx, dy) in enumerate(fr):
        n = max(abs(dx), abs(dy))
        for t in range(1, n + 1):
            px, py = x + round(dx * t / n), y + round(dy * t / n)
            P.put(px, py, C['fernHi'] if t == n and dx <= 0 else C['fern'])
    P.put(x, y, C['mossDk'])

def roots_hang(P, pts):
    """Roots coming over a lip and hanging down: 1 px strands, lit pixel on the left, a pale tip."""
    for (x, y, l) in pts:
        for k in range(l):
            xx = x + (1 if k > l // 2 and ah(x, k, 7) < 0.3 else 0)
            P.put(xx, y + k, C['rootHi'] if k == l - 1 else C['root'])
            if k < l - 1: P.put(xx + 1, y + k, C['out'])

def path(P, x_top, y_top, w_top, y_bot, w_bot, s, skew=0.0):
    """A worn dirt path from the lip down: 2x2 clumps of dirt, widest at the bottom, ragged edges into the needles,
    a paler worn line up the middle, a few pebbles and split-hoof prints going in."""
    for y in range(y_top, y_bot + 1):
        t = (y - y_top) / max(1, y_bot - y_top)
        hw = (w_top + (w_bot - w_top) * t) / 2; cx = x_top + skew * (y - y_top)
        for x in range(int(cx - hw - 3), int(cx + hw + 4)):
            d = abs(x + 0.5 - cx) - hw + (ah(x // 2, y // 2, s) - 0.5) * 3
            if y > y_bot - 4: d += (y - (y_bot - 4)) * 0.9                      # fades out into the needles at the bottom
            if d > 1: continue
            if d > 0:
                if ah(x, y, s + 1) < 0.5: P.put(x, y, C['pathDk'])
                continue
            c = C['path'] if ah(x // 2, y // 2, s + 2) < 0.7 else C['pathDk']
            if abs(x + 0.5 - cx) < hw * 0.35 and ah(x // 2, y // 2, s + 3) < 0.45: c = C['pathHi']
            if ah(x, y, s + 4) < 0.03: c = C['needleHi']
            P.put(x, y, c)
    # pebbles
    for i in range(4):
        y = y_top + 3 + int(ah(i, 1, s + 5) * (y_bot - y_top - 6)); cx = x_top + skew * (y - y_top)
        x = int(cx + (ah(i, 2, s + 5) - 0.5) * (w_top + 4))
        P.put(x, y, C['pathHi']); P.put(x, y + 1, C['mudDk'])
    # split-hoof prints, a boar's, going in (pairs of dents, the point toward the cave)
    for i in range(3):
        y = y_top + 4 + i * 4; cx = x_top + skew * (y - y_top); x = int(cx + (-3 if i % 2 else 2))
        for dx in (0, 2):
            P.put(x + dx, y, C['mudDk']); P.put(x + dx, y + 1, C['mudDk']); P.put(x + dx, y + 2, C['pathHi'])

def dark_hole(P, poly, lip_y, s, lit_x=None):
    """The opening: near-black, a shade lighter in a band under the top edge (the overhang's underside), and the floor
    showing only at the lip: dirt fading to black over a few rows, brightest in the middle where the daylight falls."""
    xs = [p[0] for p in poly]; ys = [p[1] for p in poly]
    cells = [(x, y) for y in range(int(min(ys)), int(max(ys)) + 1) for x in range(int(min(xs)), int(max(xs)) + 1) if in_poly(x + 0.5, y + 0.5, poly)]
    top = {}
    for x, y in cells: top[x] = min(top.get(x, 99), y)
    lx = lit_x if lit_x is not None else (min(xs) + max(xs)) / 2; hw = (max(xs) - min(xs)) / 2
    for x, y in cells:
        c = C['black']
        if y - top[x] < 2: c = C['lintelDk']
        elif y - top[x] < 3: c = C['black2']
        up = lip_y - y                                            # rows above the lip
        if 0 <= up < 6:
            k = (1 - up / 6) * (1 - (abs(x - lx) / (hw + 1)) ** 2)
            if k > 0.62: c = C['caveDk'] if ah(x // 2, y, s) < 0.6 else C['mud']
            elif k > 0.38: c = C['mudDk'] if ah(x, y, s + 1) < 0.7 else C['caveDk']
            elif k > 0.18: c = C['black2'] if ah(x, y, s + 2) < 0.6 else C['mudDk']
        P.put(x, y, c)
    return cells

def ground_lump(P, x0, x1, top_fn, y_face, s):
    """Needle-and-moss ground on top of a hump (2x2 clumps like the game's grain), lit lip row at its front edge."""
    for x in range(x0, x1 + 1):
        t = top_fn(x)
        if t is None: continue
        for y in range(int(t), y_face):
            if y == int(t): P.put(x, y, C['needleDk']); continue    # soft dark edge against the ground behind
            r = ah(x // 2, y // 2, s)
            c = C['needles'] if r < 0.55 else C['moss'] if r < 0.85 else C['mossHi']
            if ah(x, y, s + 1) < 0.05: c = C['needleHi']
            if y == y_face - 1: c = C['mossTop'] if ah(x, y, s + 2) < 0.5 else C['needleHi']   # the lit lip
            P.put(x, y, c)

def earth_face(P, x0, x1, y0_fn, y1, s):
    """Packed-earth front face of the hump: soil layers, lit left, darker right, damp dark foot line."""
    for x in range(x0, x1 + 1):
        y0 = y0_fn(x)
        if y0 is None: continue
        for y in range(int(y0), y1 + 1):
            band = (y + int(ah(x // 6, 1, s) * 3)) % 5
            c = C['earthFace2'] if band else C['earthHi']
            if band == 1 and x < 30 and ah(x, y, s + 1) < 0.6: c = C['earthFace']
            if ah(x, y, s + 2) < 0.04: c = C['caveHi']                       # a bedded pebble
            if y >= y1 - 1: c = C['mudDk']
            P.put(x, y, c)


# ---------------- take A: a low rock-ringed hole in the hillside ----------------
def take_a():
    P = Pic(); s = 300
    # the hump of hillside: a rounded needle-and-moss top, an earth face where the hole is
    hump = lambda x: (-6 + 30 * ((x - 32) / 40) ** 2 + (ah(x // 4, 0, s) - 0.5) * 2) if abs(x - 32) <= 40 else None
    for x in range(-8, 74):        # soft shadow the hump throws to its right
        if hump(x) is not None and x > 20: P.put(x + 3, 32, (0, 0, 0), 70); P.put(x + 3, 33, (0, 0, 0), 40)
    face_top = lambda x: (7 + abs(x - 32) * 0.35 + (ah(x // 3, 5, s) - 0.5) * 2) if abs(x - 32) <= 30 else None
    ground_lump(P, -8, 72, hump, 33, s)
    earth_face(P, 2, 62, face_top, 31, s + 10)
    # lip of the hump over the face: a lit row of moss, roots poking out under it
    for x in range(2, 63):
        t = face_top(x)
        if t is not None: P.put(x, int(t) - 1, C['mossTop'] if ah(x, 1, s + 11) < 0.5 else C['needleHi']); P.put(x, int(t), C['earth'])
    roots_hang(P, [(6, 10, 3), (11, 9, 5), (55, 9, 4), (58, 11, 3)])
    # the opening, a squat arch, bottom on the footprint's last row
    hole = [(19, 31), (18, 25), (20, 19), (25, 15), (32, 14), (39, 15), (44, 19), (46, 25), (45, 31)]
    dark_hole(P, hole, 31, s + 20)
    path(P, 32, 31, 20, 45, 28, s + 30, skew=0.15)
    # half-buried rocks up on the hump
    rock(P, 14, 4, 6, 6, s + 12, shape=3, moss=0.3, chips=False, cracks=0)
    rock(P, 50, 3, 5, 5, s + 13, shape=1, moss=0.3, chips=False, cracks=0)
    # rocks, back to front: lintel slab, the two big broken ones either side, small ones at the feet
    rock(P, 32, 18, 15, 9, s + 1, pts=[(15, 18), (14, 13), (18, 9), (31, 7), (44, 8), (49, 12), (48, 18), (40, 16), (32, 15), (23, 16)],
         ridge_f=0.55, split_f=0.55, moss=0.35, shadow=False, chips=False, underside=True, cracks=1)
    roots_hang(P, [(27, 16, 3), (38, 16, 4)])
    rock(P, 10, 32, 10, 17, s + 2, pts=[(0, 32), (-1, 24), (2, 18), (7, 15), (15, 16), (19, 20), (21, 26), (20, 32)],
         ridge_f=0.62, split_f=0.35, moss=0.25)
    rock(P, 54, 32, 10, 15, s + 14, pts=[(44, 32), (43, 25), (47, 18), (56, 17), (62, 19), (65, 25), (64, 32)],
         ridge_f=0.6, split_f=0.3, moss=0.2)
    rock(P, 1, 36, 5, 6, s + 4, pts=[(-4, 36), (-4, 32), (-1, 30), (4, 30), (6, 33), (6, 36)], ridge_f=0.55, chips=False, cracks=0)
    rock(P, 22, 35, 3, 4, s + 5, shape=3, chips=False, cracks=0)
    rock(P, 64, 37, 5, 6, s + 6, shape=3, chips=False, cracks=0)
    for (x, y, b) in [(-4, 29, True), (67, 30, False), (27, 5, False), (40, 3, True), (45, 35, False)]: fern(P, x, y, s + x, b)
    return P

# ---------------- take B: a taller split in a rock face, fallen boulders at its feet ----------------
def take_b():
    P = Pic(); s = 500
    # back row peeking over the top (behind everything), mossy ledges
    rock(P, 12, 0, 12, 20, s + 1, pts=[(0, 0), (-1, -12), (4, -19), (14, -22), (22, -19), (25, -9), (24, 0)], ridge_f=0.75, moss=0.45, shadow=False, chips=False)
    rock(P, 51, -2, 13, 20, s + 2, pts=[(39, -2), (38, -13), (45, -21), (56, -22), (64, -15), (65, -2)], ridge_f=0.75, moss=0.45, shadow=False, chips=False)
    # the split: dark wedge between the blocks
    split = [(26, 31), (28, 20), (29, 10), (30, 2), (33, 2), (35, 12), (37, 22), (39, 31)]
    dark_hole(P, split, 31, s + 20, lit_x=32.5)
    # upper blocks, set back (their feet hidden behind the lower ones): a stepped, broken face, not standing stones
    rock(P, 15, 13, 13, 24, s + 3, pts=[(3, 13), (1, 2), (2, -4), (8, -10), (17, -12), (22, -9), (27, -6), (30, 0), (30, 2), (29, 10), (28.6, 13)],
         ridge_f=0.88, split_f=0.5, moss=0.5, shadow=False, chips=False, lean=0.0, cracks=1)
    rock(P, 50, 16, 13, 24, s + 4, pts=[(34.6, 16), (35, 12), (33, 2), (34, -2), (39, -4), (46, -9), (54, -8), (60, -3), (62, 4), (61, 16)],
         ridge_f=0.88, split_f=0.45, moss=0.5, shadow=False, chips=False, lean=0.0, cracks=1)
    # capstone wedged over the top of the split
    rock(P, 31, 5, 7, 9, s + 6, pts=[(25, 4), (25, -1), (29, -5), (36, -4), (38, 0), (36, 5), (31, 3)], ridge_f=0.55, moss=0.4,
         shadow=False, chips=False, underside=True, cracks=0)
    roots_hang(P, [(28, 5, 3), (35, 5, 4)])
    # lower blocks, jutting forward with a ledge on top; their inner sides are the split's walls
    rock(P, 14, 32, 14, 21, s + 7, pts=[(0, 32), (-2, 24), (-1, 18), (4, 13), (10, 14), (17, 11), (25, 12), (28.6, 14), (28, 20), (26, 31)],
         ridge_f=0.8, split_f=0.6, moss=0.4, chips=False, lean=0.0, cracks=2)
    rock(P, 51, 32, 13, 17, s + 8, pts=[(39, 31), (37, 22), (36, 17), (41, 16), (47, 13), (55, 16), (61, 15), (65, 21), (66, 32)],
         ridge_f=0.8, split_f=0.5, moss=0.4, chips=False, lean=0.0, cracks=2)
    path(P, 32.5, 31, 12, 46, 24, s + 30, skew=-0.1)
    # fallen boulders at the feet, clear of the path
    rock(P, 13, 40, 9, 10, s + 9, pts=[(4, 40), (3, 35), (7, 31), (15, 30), (21, 33), (22, 40)], ridge_f=0.55, moss=0.15)
    rock(P, 51, 39, 8, 9, s + 10, pts=[(43, 39), (43, 34), (47, 30), (55, 31), (59, 35), (58, 39)], ridge_f=0.55, moss=0.15)
    rock(P, 63, 37, 4, 5, s + 11, shape=3, chips=False, cracks=0)
    rock(P, 24, 42, 3, 3, s + 12, shape=3, chips=False, cracks=0)
    for (x, y, b) in [(-4, 31, True), (67, 31, False), (22, 34, False), (42, 34, True)]: fern(P, x, y, s + x, b)
    return P


# ---------------- round 2 (owner, Dec 20 14:13): A and B mixed, A's hillside hole with a bit of B's rock, NOT symmetrical ----------------
def path_bent(P, x_top, y_top, w_top, y_bot, w_bot, s, bend):
    """The worn path, curving in at an angle: its middle line bends sideways by `bend` px at the bottom (a curve, not a
    straight ramp), so the way in comes from one side. Same clumps, ragged edges and hoof prints as path()."""
    off = lambda y: bend * ((y - y_top) / max(1, y_bot - y_top)) ** 2
    for y in range(y_top, y_bot + 1):
        t = (y - y_top) / max(1, y_bot - y_top)
        hw = (w_top + (w_bot - w_top) * t) / 2; cx = x_top + off(y)
        for x in range(int(cx - hw - 3), int(cx + hw + 4)):
            d = abs(x + 0.5 - cx) - hw + (ah(x // 2, y // 2, s) - 0.5) * 3
            if y > y_bot - 4: d += (y - (y_bot - 4)) * 0.9
            if d > 1: continue
            if d > 0:
                if ah(x, y, s + 1) < 0.5: P.put(x, y, C['pathDk'])
                continue
            c = C['path'] if ah(x // 2, y // 2, s + 2) < 0.7 else C['pathDk']
            if abs(x + 0.5 - cx) < hw * 0.35 and ah(x // 2, y // 2, s + 3) < 0.45: c = C['pathHi']
            if ah(x, y, s + 4) < 0.03: c = C['needleHi']
            P.put(x, y, c)
    for i in range(3):
        y = y_top + 4 + int(ah(i, 1, s + 5) * (y_bot - y_top - 8)); x = int(x_top + off(y) + (ah(i, 2, s + 5) - 0.5) * (w_top + 2))
        P.put(x, y, C['pathHi']); P.put(x, y + 1, C['mudDk'])
    for i in range(3):
        y = y_top + 3 + i * 4; x = int(x_top + off(y) + (-3 if i % 2 else 2))
        for dx in (0, 2):
            P.put(x + dx, y, C['mudDk']); P.put(x + dx, y + 1, C['mudDk']); P.put(x + dx, y + 2, C['pathHi'])

def hill(P, s, peak, left_w, right_w, rise, face_c, face_l, face_r, face_y, x0, x1, tilt=0.0):
    """A lopsided hump of hillside: its crest sits off-centre and falls away faster on one side; the earth face under the
    lip is tilted (`tilt` px per px) and steeper on one side, so nothing mirrors."""
    def hump(x):
        w = left_w if x < peak else right_w
        if abs(x - peak) > w: return None
        return -rise + (rise + 24) * ((x - peak) / w) ** 2 + (ah(x // 4, 0, s) - 0.5) * 2.5
    def face_top(x):
        if not (x0 <= x <= x1): return None
        k = face_l if x < face_c else face_r
        return face_y + abs(x - face_c) * k + (x - face_c) * tilt + (ah(x // 3, 5, s) - 0.5) * 2.5
    for x in range(peak - left_w, peak + right_w):  # soft shadow thrown to the right
        if hump(x) is not None and x > peak - 4: P.put(x + 3, 32, (0, 0, 0), 70); P.put(x + 3, 33, (0, 0, 0), 40)
    ground_lump(P, peak - left_w, peak + right_w, hump, 33, s)
    earth_face(P, x0, x1, face_top, 31, s + 10)
    for x in range(x0, x1 + 1):
        t = face_top(x)
        if t is not None: P.put(x, int(t) - 1, C['mossTop'] if ah(x, 1, s + 11) < 0.5 else C['needleHi']); P.put(x, int(t), C['earth'])
    return face_top

def moss_drape(P, x0, x1, y0, depth, s):
    """Moss spilling over a ledge and down a rock's front in uneven tongues (only over rock that's already drawn)."""
    for x in range(x0, x1 + 1):
        d = int(depth * ah(x // 2, 3, s))
        for y in range(y0, y0 + d):
            c = P.get(x, y)
            if c is None or c[:3] == C['out'] or c[3] < 255: continue
            P.put(x, y, C['moss'] if y < y0 + d - 1 else C['mossDk'])

def take_c():
    """C  "shoulder left": the hole sits left of centre under a broken rock shoulder that rises on its LEFT only; the lintel
    is a slab leaning down to the right; the right side is just hillside with one squat half-buried boulder; the path
    curves in from the lower right."""
    P = Pic(); s = 700
    hill(P, s, peak=14, left_w=32, right_w=56, rise=11, face_c=25, face_l=0.5, face_r=0.28, face_y=6, x0=-2, x1=62, tilt=0.06)
    roots_hang(P, [(42, 9, 5), (47, 10, 3), (53, 10, 4), (57, 12, 2)])
    hole = [(12, 31), (11, 24), (13, 17), (18, 13), (24, 11), (30, 13), (35, 17), (38, 23), (39, 31)]
    dark_hole(P, hole, 31, s + 20, lit_x=24)
    path_bent(P, 25, 31, 15, 47, 24, s + 30, bend=16)
    # the shoulder: a back block set into the hill, a front block that walls the hole's left side (stepped, broken)
    rock(P, -5, 20, 10, 22, s + 1, pts=[(-13, 20), (-14, 9), (-11, 0), (-4, -3), (3, -1), (6, 6), (5, 20)], ridge_f=0.62,
         split_f=0.45, moss=0.45, shadow=False, chips=False, cracks=1)
    rock(P, 3, 32, 10, 19, s + 2, pts=[(-7, 32), (-8, 24), (-4, 16), (4, 13), (10, 14), (14, 19), (13.6, 24), (12, 31)],
         ridge_f=0.6, split_f=0.5, moss=0.3, lean=0.1, cracks=1)
    moss_drape(P, -14, 2, 2, 4, s + 40)
    # the lintel: one slab leaning down to the right, its left end resting on the shoulder
    rock(P, 26, 17, 13, 10, s + 3, pts=[(11, 16), (11, 11), (17, 7), (28, 6), (37, 10), (41, 15), (39, 19), (31, 16), (21, 14)],
         ridge_f=0.6, split_f=0.5, moss=0.35, shadow=False, chips=False, underside=True, cracks=1, lean=0.3)
    roots_hang(P, [(23, 14, 4), (33, 17, 2)])
    # right side: hillside, one squat half-buried boulder well off the hole, a pebble beside it
    rock(P, 51, 31, 7, 8, s + 4, pts=[(44, 31), (44, 27), (47, 24), (54, 23), (58, 26), (58, 31)], ridge_f=0.55, moss=0.2, cracks=1)
    rock(P, 62, 34, 3, 3, s + 5, shape=3, chips=False, cracks=0)
    # fallen chunks at the shoulder's foot (bigger near it, smaller further out)
    rock(P, -3, 39, 5, 5, s + 6, pts=[(-8, 39), (-8, 36), (-5, 34), (0, 34), (2, 37), (1, 39)], ridge_f=0.5, chips=False, cracks=0)
    rock(P, 7, 37, 3, 4, s + 7, shape=1, chips=False, cracks=0)
    rock(P, 46, 2, 4, 4, s + 8, shape=1, moss=0.3, chips=False, cracks=0)    # half-buried up on the hill, right of the crest
    for (x, y, b) in [(15, -6, False), (30, 3, True), (40, 31, False), (60, 30, True), (66, 31, False), (-12, 35, False)]: fern(P, x, y, s + x, b)
    return P

def take_d():
    """D  "shoulder right, toppled slab": the hole sits right of centre against a broken rock shoulder on its RIGHT; instead
    of a lintel, a long slab has toppled and leans across the hole's top-left, its foot in the needles; the left is open
    hillside with a low fallen block; the path curves in from the lower left."""
    P = Pic(); s = 900
    hill(P, s, peak=48, left_w=56, right_w=30, rise=10, face_c=38, face_l=0.26, face_r=0.5, face_y=8, x0=2, x1=66, tilt=-0.05)
    roots_hang(P, [(5, 12, 3), (9, 11, 5), (14, 12, 2)])
    hole = [(25, 31), (24, 26), (27, 20), (32, 16), (38, 14), (43, 15), (47, 19), (49, 25), (48, 31)]
    dark_hole(P, hole, 31, s + 20, lit_x=38)
    path_bent(P, 37, 31, 14, 47, 24, s + 30, bend=-15)
    # the shoulder on the right: back block peeking over, front block walling the hole's right side
    rock(P, 68, 22, 9, 23, s + 1, pts=[(59, 22), (58, 10), (61, 1), (68, -2), (75, 2), (78, 11), (77, 22)], ridge_f=0.62,
         split_f=0.35, moss=0.4, shadow=False, chips=False, cracks=1)
    rock(P, 57, 32, 9, 19, s + 2, pts=[(48.6, 32), (49, 25), (47, 18), (51, 14), (58, 13), (64, 16), (67, 23), (66, 32)],
         ridge_f=0.62, split_f=0.35, moss=0.3, lean=0.1, cracks=2)
    moss_drape(P, 60, 76, 3, 4, s + 40)
    # the toppled slab: long, leaning down to the left across the hole's top-left, its foot planted in the needles
    rock(P, 28, 22, 18, 10, s + 3, pts=[(9, 25), (9, 21), (13, 17), (27, 12), (41, 9), (49, 11), (50, 15), (37, 17), (24, 21), (16, 25)],
         ridge_f=0.55, split_f=0.75, moss=0.3, shadow=False, chips=False, underside=True, cracks=2, lean=0.1)
    roots_hang(P, [(41, 16, 3)])
    # left: a low block that fell on its side, and chunks; the right foot gets one small chunk by the shoulder
    rock(P, 4, 36, 9, 7, s + 4, pts=[(-6, 36), (-6, 32), (-2, 29), (10, 28), (14, 31), (13, 36)], ridge_f=0.6, moss=0.25, cracks=1)
    rock(P, 18, 38, 2, 3, s + 5, shape=3, chips=False, cracks=0)
    rock(P, 64, 37, 4, 4, s + 6, shape=0, chips=False, cracks=0)
    rock(P, 18, 1, 4, 4, s + 7, shape=2, moss=0.3, chips=False, cracks=0)   # half-buried up on the hill, left of the crest
    for (x, y, b) in [(-8, 30, True), (2, 27, False), (22, 33, False), (52, 34, True), (30, 2, False), (44, -4, False)]: fern(P, x, y, s + x, b)
    return P

# ---------------- filming in the real game ----------------
BOX = (26 * T - 56, 4 * T - 46, 176, 140)           # world px: x, y, w, h (11 x ~9 tiles round the den)
HERO = (26 * T + 54, 4 * T + 50)                     # the hero stands just right of the path, below the mouth

def map_with(edits):
    """js/data/maps/wolfwood.js as text with some tiles changed (in the page only; the real file isn't touched).
    edits = [(tile x, tile y, new letter)]; the tile rows start on the line after 'tiles: ['."""
    lines = open(os.path.join(ROOT, 'js/data/maps/wolfwood.js'), encoding='utf-8').read().split('\n')
    r0 = next(i for i, l in enumerate(lines) if l.strip().startswith('tiles: [')) + 1
    for (x, y, ch) in edits:
        l = lines[r0 + y]; q = l.index("'") + 1 + x
        lines[r0 + y] = l[:q] + ch + l[q + 1:]
    return '\n'.join(lines)

async def film(takes, edits=(), hero=HERO):
    from playwright.async_api import async_playwright
    shots = []
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=os.environ.get("CHROME") or None)
        for name, P in takes:
            pg = await b.new_page(viewport={'width': 1000, 'height': 900}, device_scale_factor=1)
            errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
            if P is not None:
                hook = ('\n;(function(){const M=%s;const _d=drawObj;drawObj=function(g,R,o){if(o.kind===\'boar_cave_mouth\'){'
                        'const X=o.x*T,Y=o.y*T;for(const q of M)R(X+q[0],Y+q[1],1,1,q[2]);return}return _d(g,R,o)}})();\n') % json.dumps(P.css())
                async def route(r, *_, hook=hook):
                    body = open(os.path.join(ROOT, 'js/area.js'), encoding='utf-8').read() + hook
                    await r.fulfill(status=200, content_type='application/javascript', body=body)
                await pg.route('**/js/area.js*', route)
            if edits:
                async def mroute(r, *_, body=map_with(edits)):
                    await r.fulfill(status=200, content_type='application/javascript', body=body)
                await pg.route('**/js/data/maps/wolfwood.js*', mroute)
            await pg.goto('file://' + ROOT + '/index.html?debug&film&area=wolfwood')
            await pg.wait_for_timeout(1500)
            try: await pg.click('text=Play', timeout=1500)
            except Exception: pass
            await pg.wait_for_timeout(1200)
            await pg.evaluate('([x,y])=>{const P=__game.player;P.x=x;P.y=y;P.tx=null;__game.mobs.length=0;'
                              'document.querySelectorAll("body *").forEach(e=>e.style.visibility="hidden");document.getElementById("c").style.visibility="visible"}', list(hero))
            await pg.wait_for_timeout(1500)
            info = await pg.evaluate('()=>{const c=document.getElementById("c");const r=c.getBoundingClientRect();'
                                     'return {camX:camX,camY:camY,S:S,l:r.left,t:r.top,cw:c.width,rw:r.width}}')
            k = info['rw'] / info['cw'] * info['S']
            L = info['l'] + (BOX[0] - info['camX']) * k; Tp = info['t'] + (BOX[1] - info['camY']) * k
            tmp = os.path.join(OUT, name + '_full.png'); await pg.screenshot(path=tmp)
            im = Image.open(tmp).convert('RGB')
            # sample each game pixel at its centre (k css px per game px)
            out = Image.new('RGB', (BOX[2], BOX[3]))
            for y in range(BOX[3]):
                for x in range(BOX[2]):
                    out.putpixel((x, y), im.getpixel((int(L + (x + 0.5) * k), int(Tp + (y + 0.5) * k))))
            out.save(os.path.join(OUT, name + '_scene.png')); shots.append((name, out))
            print(name, 'zoom', round(k, 2), 'errors:', errs)
            await pg.close()
        await b.close()
    return shots

LABELS = {'old': 'old den (cut)', 'a': 'A  rock-ringed hole', 'b': 'B  split in a rock face'}
LABELS2 = {'a': 'A  (round one)', 'c': 'C  shoulder left', 'd': 'D  shoulder right  toppled slab'}
# Round 2: the fir whose crown hid A's left boulder and the path ('F' at tile 25,9 of wolfwood.js) moves to tile 22,10.
TREE_MOVE = [(25, 9, 'n'), (22, 10, 'F'), (26, 10, 'n'), (22, 11, 'F')]
HERO2 = (26 * T + 74, 4 * T + 58)                    # the hero stands off to the right, clear of both bent paths

def gif_of(frames, path):
    """One palette for all frames, no dithering, so every pixel stays the game's own colour."""
    allpix = Image.new('RGB', (frames[0].width, frames[0].height * len(frames)))
    for i, f in enumerate(frames): allpix.paste(f, (0, i * f.height))
    pal = allpix.quantize(colors=255, method=Image.Quantize.MAXCOVERAGE, dither=Image.Dither.NONE)
    q = [f.quantize(palette=pal, dither=Image.Dither.NONE) for f in frames]
    q[0].save(path, save_all=True, append_images=q[1:], duration=1500, loop=0)

def round2():
    """Round 2: A (for reference), C, D filmed in Wolfwood with the tree moved, and a 4x close-up of the three on their own."""
    takes = [('a', take_a()), ('c', take_c()), ('d', take_d())]
    S = 4
    # close-up: each picture at 4x on flat Wolfwood needles (no fog, no game light), caption under each
    cw = PW * S; close = Image.new('RGB', ((cw + 4 * S) * 3 - 4 * S, (PH + 9) * S), (20, 18, 24))
    for i, (name, P) in enumerate(takes):
        im = P.image(); bg = Image.new('RGBA', im.size, C['needles'] + (255,)); bg.alpha_composite(im)
        close.paste(bg.convert('RGB').resize((cw, PH * S), Image.NEAREST), (i * (cw + 4 * S), 0))
        close.paste(label_bar(LABELS2[name].split('  toppled')[0], PW, S), (i * (cw + 4 * S), PH * S))
    close.save(os.path.join(ROOT, 'docs/media/clips/v0.869-boarcave-mouth2-close.png'))
    shots = asyncio.run(film(takes, TREE_MOVE, HERO2))
    frames = []
    for name, im in shots:
        f = Image.new('RGB', (BOX[2] * S, (BOX[3] + 9) * S))
        f.paste(im.resize((BOX[2] * S, BOX[3] * S), Image.NEAREST), (0, 0))
        f.paste(label_bar(LABELS2[name], BOX[2], S), (0, BOX[3] * S))
        f.save(os.path.join(OUT, 'frame2_%s.png' % name)); frames.append(f)
    gif_of(frames, os.path.join(ROOT, 'docs/media/clips/v0.869-boarcave-mouth2.gif'))
    print('round 2 written')

def label_bar(text, w, scale):
    """A plain caption bar under the picture (never drawn on the game's pixels), in a 3x5 pixel font."""
    F = {'A': '010101111101101', 'B': '110101110101110', 'C': '011100100100011', 'D': '110101101101110', 'E': '111100110100111',
         'F': '111100110100100', 'G': '011100101101011', 'H': '101101111101101', 'I': '111010010010111', 'K': '101101110101101',
         'L': '100100100100111', 'N': '110101101101101', 'O': '010101101101010', 'P': '110101110100100', 'R': '110101110101101',
         'S': '011100010001110', 'T': '111010010010010', 'U': '101101101101111', 'W': '101101101111101', 'X': '101101010101101',
         'Y': '101101010010010', 'M': '101111111101101', 'V': '101101101101010', '(': '010100100100010', ')': '010001001001010', ' ': '000000000000000'}
    bar = Image.new('RGB', (w, 9), (20, 18, 24))
    x = 3
    for ch in text.upper():
        g = F.get(ch, F[' '])
        for i, b in enumerate(g):
            if b == '1': bar.putpixel((x + i % 3, 2 + i // 3), (200, 196, 186))
        x += 4
    return bar.resize((w * scale, 9 * scale), Image.NEAREST)

def export():
    """--export: take C (approved Dec 20 14:32) into the game as a picture, js/data/boarcave_mouth.js. Two layers so the
    path can lie in the ground: `path` (the worn dirt and hoof prints, painted flat, you walk over it) and `rock` (hill,
    shoulder, lintel, hole: sorted like a building, you pass behind it). Split by drawing C again without its path: every
    pixel that changes is path. Coordinates: game px from the object's footprint top-left (boar_cave_mouth, tile 26,4)."""
    import picdata
    full = take_c().px
    g = globals(); keep = g['path_bent']; g['path_bent'] = lambda *a, **k: None
    try: bare = take_c().px
    finally: g['path_bent'] = keep
    path = {k: v for k, v in full.items() if bare.get(k) != v}
    rock = {k: v for k, v in full.items() if k not in path}
    # the path object sits one row lower (tile 26,6), so its pixels shift up by 2 tiles
    path2 = {(x, y - 2 * T): v for (x, y), v in path.items()}
    out = os.path.join(ROOT, 'js/data/boarcave_mouth.js')
    open(out, 'w').write(picdata.js('BOARCAVE_MOUTH', {'rock': picdata.encode(rock), 'path': picdata.encode(path2)},
        'The boar cave mouth in Wolfwood (BOAR1, take C, owner Dec 20 14:32): a picture, written by tools/boar_cave_mouth.py --export. Do not edit by hand.'))
    print('wrote', out, len(rock), 'rock px', len(path), 'path px')

def main():
    os.makedirs(OUT, exist_ok=True)
    if '--export' in sys.argv: return export()
    takes = [('a', take_a()), ('b', take_b())]
    for name, P in takes:
        im = P.image(); im.save(os.path.join(OUT, 'take_%s.png' % name))
        im.resize((PW * 4, PH * 4), Image.NEAREST).save(os.path.join(OUT, 'take_%s_x4.png' % name))
    if '--round2' in sys.argv: return round2()
    if '--film' not in sys.argv: print('pictures in', OUT); return
    shots = asyncio.run(film([('old', None)] + takes))
    S = 4; frames = []
    for name, im in shots:
        f = Image.new('RGB', (BOX[2] * S, (BOX[3] + 9) * S))
        f.paste(im.resize((BOX[2] * S, BOX[3] * S), Image.NEAREST), (0, 0))
        f.paste(label_bar(LABELS[name], BOX[2], S), (0, BOX[3] * S))
        f.save(os.path.join(OUT, 'frame_%s.png' % name)); frames.append(f)
    # one palette for all frames, no dithering, so every pixel stays the game's own colour
    allpix = Image.new('RGB', (frames[0].width, frames[0].height * 3))
    for i, f in enumerate(frames): allpix.paste(f, (0, i * f.height))
    pal = allpix.quantize(colors=255, method=Image.Quantize.MAXCOVERAGE, dither=Image.Dither.NONE)
    q = [f.quantize(palette=pal, dither=Image.Dither.NONE) for f in frames]
    gif = os.path.join(ROOT, 'docs/media/clips/v0.865-boarcave-mouth.gif')
    q[0].save(gif, save_all=True, append_images=q[1:], duration=1500, loop=0)
    print('gif', gif, frames[0].size)

if __name__ == '__main__':
    main()
