"""SINK2 love pass (Art 2, Dec 20): Gnawbone's sinkhole and the crossroads signpost as pixel pictures, drawn at game size.
Run from the repo root: python3 tools/sink2/draw.py -> writes js/data/sink2.js and out/sink2-sheet.png (8x, on grass colour).
Coordinates: 0,0 = the object's footprint top-left (sinkhole 64x48, signpost 16x16). Scenery: no black outline, each material's
dark edge is its own colour; light from the top left; shadows lean purple.

SINKHOLE: the ground has caved in and rats have moved in. Today's round pit (same footprint, hitbox and exit) seen in 3/4 view:
only the far wall shows (torn sod, dark topsoil, clay, then purple-black), the near lip just cuts off to black. A mudslide pours in over the
west lip, where the way in is, and fills the west and south-west side all the way down into the dark. Rats: a burrow gnawed into the wall with its
crumbs under it, a paw-worn track over the lip, a gnawed skull and bones beside it.
SIGNPOST: a hewn post, one board a road, each board its own wood: west (graveyard) grey with a pale painted cross and lichen, east (the
sinkhole) gnawed along its edge, north (Wolfwood) short and going away from you, south (Town 1) short, on its last nail.
Its top stays where the bird stands: feet on row -17, x 6..13."""
import math, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import picdata
from PIL import Image

def hx(h): return (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)
def ah(x, y, s):
    n = (x * 374761393 + y * 668265263 + s * 2246822519) & 0xffffffff
    n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff
    return ((n ^ (n >> 16)) & 0xffff) / 65535.0

C = {k: hx(v) for k, v in dict(
    e6='#8a6e50', e5='#6e563e', e4='#574331', e3='#413228', e2='#2e2424', e1='#1f181e', e0='#130f16', bk='#070509',
    t4='#5c7442', t3='#475c36', t2='#34452b', t1='#242f22', t0='#191f1c',
    s4='#9a93a0', s3='#77707c', s2='#544e5a', s1='#37323f',
    r3='#8a7050', r2='#66503a', r1='#40302a',
    b3='#d0c6b0', b2='#a89d8a', b1='#6a6068', b0='#2c2630',
    w5='#a88462', w4='#86664a', w3='#684c38', w2='#4a3530', w1='#2f2228', edge='#1d141a',
    g5='#9c9488', g4='#7c7470', g3='#5e5658', g2='#443c44', g1='#2c2630',
    n1='#8a8a94', n0='#3a3844').items()}

class Pic(dict):
    def p(s, x, y, c): s[(int(x), int(y))] = C[c]
    def r(s, x, y, w, h, c):
        for yy in range(y, y + h):
            for xx in range(x, x + w): s.p(xx, yy, c)
    def grid(s, x, y, rows, key):
        for j, row in enumerate(rows):
            for i, ch in enumerate(row):
                if ch != '.': s.p(x + i, y + j, key[ch])

# ------------------------------------------------------------------ sinkhole
def hole_r(a):  # the torn edge: a few bites and bulges, never a clean oval
    return 1 + 0.035 * math.sin(3 * a + 0.8) + 0.04 * math.sin(5 * a + 2.4) + 0.025 * math.sin(11 * a + 1)

def in_hole(x, y, grow=0):
    dx, dy = (x + 0.5 - 32) / (31 + grow), (y + 0.5 - 24) / (22.5 + grow)
    a = math.atan2(dy, dx)
    return (abs(dx) ** 2.3 + abs(dy) ** 2.3) ** (1 / 2.3) <= hole_r(a)

def stone(P, x, y, w, h):  # a half-buried field stone: lit top left, dark lower right
    for j in range(h):
        for i in range(w):
            if (i in (0, w - 1)) and (j in (0, h - 1)): continue
            t = i / w + j / h
            P.p(x + i, y + j, 's4' if t < 0.35 else 's3' if t < 0.85 else 's2' if t < 1.35 else 's1')

def sinkhole():
    P = Pic()
    hole = {(x, y) for x in range(-6, 70) for y in range(-6, 54) if in_hole(x, y)}
    # bare crumbled soil round the edge, ragged, wider on the west where the feet go
    for y in range(-8, 57):
        for x in range(-12, 76):
            if (x, y) in hole: continue
            west = max(0, 1 - math.hypot((x + 3) / 9, (y - 24) / 11))
            g = 1.6 + 2.6 * ah(x // 3, y // 3, 1) + 5 * west
            if in_hole(x, y, g):
                P.p(x, y, 'e3' if ah(x // 2, y // 2, 2) < 0.55 else 'e4' if west > 0.2 or y < 10 else 'e2')
    # the far wall, column by column
    ramp = ['bk', 'e0', 'e1', 'e2', 'e3', 'e4', 'e5']
    for x in range(-6, 70):
        col = sorted(y for (xx, y) in hole if xx == x)
        if not col: continue
        top, hgt = col[0], len(col)
        D = min(20 + 3 * math.sin(x * 0.33) + 2 * ah(x // 3, 0, 5), hgt * 0.72)
        side = (x - 32) / 32                         # light from the top left: the east wall catches it, the west one doesn't
        for y in col:
            d = y - top
            v = 6.0 * (1 - d / D) + 1.1 * side + (ah(x // 2, y // 2, 3) - 0.5) * 1.1
            if d < D and d >= 2 and abs(d - (7 + 1.5 * math.sin(x * 0.21))) < 0.8 and ah(x // 4, 1, 6) < 0.75: v += 1   # a pale clay seam
            if d <= 3: v = min(v, 2.6 + 0.4 * side)  # topsoil in the shade of the sod
            P.p(x, y, ramp[max(0, min(6, int(v)))] if d < D else 'bk')
    # torn sod hanging over the far lip, blades over the near lip
    for x in range(-2, 67):
        col = sorted(y for (xx, y) in hole if xx == x)
        if not col: continue
        top, bot = col[0], col[-1]
        if 8 < x < 60:
            n = 1 + int(ah(x // 2, 0, 11) * 2.2) + (1 if ah(x, 0, 12) < 0.2 else 0)
            for k in range(-2, n): P.p(x, top + k, 't4' if k == -2 and ah(x // 2, 3, 13) < 0.6 else 't3' if k < 0 else 't2' if k < n - 1 else 't1')
            P.p(x, top - 3, 't2') if ah(x // 2, 5, 14) < 0.6 else None
        if 10 < x < 58:                                # the near lip: a lit sod edge right against the black
            P.p(x, bot + 1, 't3' if ah(x // 3, 2, 15) < 0.7 else 'e4'); P.p(x, bot + 2, 't2')
            if ah(x, 1, 16) < 0.4: P.p(x, bot, 't2'); 
            if ah(x, 1, 16) < 0.16: P.p(x, bot - 1, 't3')
    # the way down (owner, Dec 20 18:00: "like a big mudslide kind of all the way down", no black left in the south-west): one
    # slide of wet earth pouring in over the west lip, filling the whole west and south-west side, sinking into the dark by the
    # middle. Curved slump folds (lit crest, shaded foot) and clods carry the flow; the tongue's end is ragged.
    mud = ['e0', 'e1', 'e2', 'e3', 'e4', 'e5', 'e6']
    for y in range(8, 54):
        for x in range(-6, 50):
            dx, dy = x + 4, (y - 19) * 1.15
            d = math.hypot(dx, dy); a = math.atan2(dy, dx)
            if (x, y) not in hole and d > 9: continue
            top = 14.5 + 0.40 * x + 1.6 * math.sin(x * 0.45)
            if y < top: continue
            end = 45 + 5 * math.sin(a * 7 + 1) + 4 * (ah(int(a * 14), 0, 40) - 0.5)
            if d > end: continue
            fold = (d + 2.2 * math.sin(a * 5 + d * 0.12)) / 6.2; f = fold - math.floor(fold)
            v = 5.6 - 5.4 * (d / end) ** 1.15 + (0.9 if f < 0.22 else -1.0 if f > 0.82 else 0) + (ah(x // 2, y // 2, 41) - 0.5) * 0.9
            if y - top < 1.6: v += 0.7                              # the slide's upper edge catches the light
            if (x, y + 2) not in hole and (x, y) in hole: v -= 0.8   # tucked under the near lip
            P.p(x, y, mud[max(0, min(6, int(round(v))))])
    for x, y, w, h in [(9, 34, 4, 3), (17, 30, 3, 2), (24, 38, 4, 3), (14, 40, 3, 2), (28, 33, 3, 2)]:   # clods riding on it
        if (x, y) in hole: 
            P.r(x, y, w, h, 'e3'); P.r(x, y, w - 1, 1, 'e5' if x < 20 else 'e4'); P.r(x + 1, y + h, w - 1, 1, 'e1')
    # the rats' track: paired paw dents coming over the lip and down
    for i, (x, y) in enumerate([(-9, 21), (-6, 24), (-3, 20), (0, 23), (3, 20), (6, 24), (10, 23), (13, 27)]):
        P.p(x, y, 'e2'); P.p(x + 1, y, 'e3')
    # a burrow gnawed into the wall, worn pale round its rim, crumbs spilling under it
    P.grid(41, 6, ['..aaaa...', '.a0000b..', 'a000000b.', 'a000000b.', 'c000000c.', '.cbbbbc..', '..bcbbc..', '...c.b...', '....c....'],
           {'a': 'e2', '0': 'bk', 'b': 'e5', 'c': 'e4'})
    # stones: two in the wall, some on the lip
    stone(P, 21, 9, 5, 4); stone(P, 53, 14, 5, 4); stone(P, 54, -2, 8, 6); stone(P, 61, 3, 4, 3); stone(P, 12, 43, 6, 4)
    P.r(55, 4, 7, 1, 'e1')
    # roots out of the wall: one thick, a few thin
    for x, y, l, lean, big in [(30, 2, 17, 0.25, 1), (36, 2, 8, -0.2, 0), (17, 5, 9, 0.2, 0), (26, 3, 6, 0, 0)]:
        for k in range(l):
            xx = x + int(round(lean * k + math.sin(k * 0.6) * (1 if big else 0.4)))
            deep = k > l * 0.7
            P.p(xx, y + k, 'r2' if deep else 'r3')
            if big and k < l - 5: P.p(xx + 1, y + k, 'r2')
            P.p(xx + (2 if big and k < l - 5 else 1), y + k, 'r1' if not deep else 'e0')
    # cracks in the ground, where the next piece will go
    for pts in ([(48, 48), (50, 49), (51, 51), (53, 52), (56, 52)], [(65, 27), (67, 28), (68, 30), (71, 31)], [(18, -2), (16, -4), (13, -4), (11, -6)]):
        for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
            n = max(abs(x2 - x1), abs(y2 - y1))
            for t in range(n + 1): P.p(round(x1 + (x2 - x1) * t / n), round(y1 + (y2 - y1) * t / n), 'e1')
    # what the rats left: a small skull and two gnawed bones by the north-west lip, off the way in
    P.grid(1, -3, ['.aaa...', 'aaaab..', 'a0a0b..', 'baabb..', '.0b0...'], {'a': 'b3', 'b': 'b2', '0': 'b0'})
    P.grid(-6, 6, ['a....a', 'baaaab', 'b0000b'], {'a': 'b3', 'b': 'b2', '0': 'b0'})
    P.grid(9, -1, ['a..', 'ba.', '.ba', '..b'], {'a': 'b2', 'b': 'b1'})
    return P

# ------------------------------------------------------------------ signpost
def board(P, x0, x1, y, h, tip, pal, tilt=0.0, seed=0, bites=()):
    """A plank from x0 to x1, its pointed end at tip ('w' or 'e'); lit top edge, grain, dark lower edge in its own colour."""
    hi, mid, dk, ed = pal
    n = x1 - x0
    for x in range(x0, x1 + 1):
        far = (x - x0) if tip == 'w' else (x1 - x)    # distance from the point
        cut = max(0, (h // 2) - far)
        yy = y + int(round(tilt * (x - (x0 + x1) / 2)))
        a, b = cut, h - 1 - cut
        if x in bites: b -= 1 + (ah(x, 1, seed) < 0.5)
        for j in range(a, b + 1):
            c = hi if j == a else ed if j == b else mid
            if a < j < b and ah(x // 4, j, seed) < 0.3: c = dk
            if (x == x1 and tip == 'w') or (x == x0 and tip == 'e'): c = dk if j < b else ed
            P.p(x, yy + j, c)

def signpost():
    P = Pic()
    W = ('w5', 'w4', 'w3', 'w1'); G = ('g5', 'g4', 'g3', 'g1'); D = ('w4', 'w3', 'w2', 'w1')
    # north board, behind the post: going away from you, so it is short, darker and slants up and back
    for i in range(8):
        x, h = 5 - i, 4 if i < 6 else 2
        yy = -10 - (i + 1) // 3 + (4 - h) // 2
        for j in range(h): P.p(x, yy + j, 'w3' if j == 0 else 'w2')
    # the post: 4 px, hewn square, lit left face, dark right face, sawn top the bird sits on
    for y in range(-16, 15):
        P.p(6, y, 'w4' if ah(0, y // 3, 40) < 0.8 else 'w3'); P.p(7, y, 'w4' if ah(1, y // 4, 41) < 0.45 else 'w3')
        P.p(8, y, 'w3' if ah(2, y // 3, 42) < 0.7 else 'w2'); P.p(9, y, 'w2'); P.p(10, y, 'w1')
    for y in range(-3, 4): P.p(8, y, 'w1')              # a long split
    P.r(5, -17, 7, 1, 'w5'); P.r(5, -16, 7, 1, 'w3'); P.p(11, -16, 'w1'); P.r(6, -15, 5, 1, 'w1'); P.p(5, -17, 't3'); P.p(6, -17, 't3'); P.p(5, -16, 't2')
    # east board (the sinkhole): brown, gnawed along the bottom, tilting up toward the hole
    board(P, 4, 23, -13, 5, 'e', W, tilt=-0.08, seed=7, bites=(14, 15, 18, 19))
    # west board (the graveyard): grey old wood, a pale painted cross, lichen
    board(P, -10, 12, -6, 5, 'w', G, seed=9)
    P.r(-3, -6, 1, 4, 'b3'); P.r(-4, -5, 3, 1, 'b3'); P.p(9, -6, 't4'); P.p(10, -6, 't3'); P.p(10, -5, 't3'); P.p(-7, -2, 't3')
    for x in (13, 16): P.p(x, -11, 'w1'); P.p(x + 1, -12, 'w1')   # worn scratches where the name was
    # south board (Town 1): short, slipped on its last nail, its point hanging toward the road south
    board(P, -4, 11, 0, 5, 'w', W, tilt=-0.13, seed=12)   # its lowest pixel stays above row 7: from there down the drawing is the hitbox
    for x, y in ((7, -11), (7, -4), (9, 2)): P.p(x, y, 'n1'); P.p(x + 1, y + 1, 'n0')
    # shade each board throws on the post
    for y in (-8, -1, 5): P.r(7, y, 3, 1, 'w1')
    # every wooden edge gets the wood's own darkest shade, so it stands off the road it's the colour of
    for (x, y) in [q for q in P if q[1] < 13]:
        for q in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if q not in P: P.p(q[0], q[1], 'edge')
    # the foot: packed stones, moss, grass
    stone(P, 4, 11, 4, 4); stone(P, 9, 11, 4, 3); P.r(7, 13, 4, 2, 's2'); P.p(7, 13, 's3'); P.p(10, 14, 's1')
    for x, y, c in ((3, 14, 't3'), (3, 13, 't2'), (12, 14, 't2'), (12, 13, 't3'), (5, 11, 't4'), (6, 11, 't3'), (9, 14, 't2')): P.p(x, y, c)
    return P

def sheet(pics):
    S = 8; W = sum(p['w'] + 8 for p in pics); H = max(p['h'] for p in pics) + 8
    im = Image.new('RGB', (W, H), (36, 44, 32)); x = 4
    for p in pics:
        for j, row in enumerate(p['rows']):
            for i, ch in enumerate(row):
                if ch != '.': h = p['pal'][picdata.KEY.index(ch)]; im.putpixel((x + i, 4 + j), hx(h)[:3])
        x += p['w'] + 8
    os.makedirs(os.path.join(ROOT, 'out'), exist_ok=True)
    im.resize((W * S, H * S), Image.NEAREST).save(os.path.join(ROOT, 'out', 'sink2-sheet.png'))

if __name__ == '__main__':
    pics = {'sinkhole': picdata.encode(sinkhole()), 'signpost': picdata.encode(signpost())}
    open(os.path.join(ROOT, 'js', 'data', 'sink2.js'), 'w').write(picdata.js('SINK2', pics, "SINK2 draft: Gnawbone's sinkhole and the crossroads signpost as pictures, written by tools/sink2/draw.py. Do not edit by hand."))
    sheet(list(pics.values()))
    print({k: (p['w'], p['h'], len(p['pal'])) for k, p in pics.items()})
