"""OLD3 (Art 1, Dec 24): the Ruined Chapel grounds' old code-drawn props as pixel pictures at true size, no black outlines.
Run from the repo root: python3 tools/old3/chapel.py -> writes js/data/o3_chapel.js. In the game only with ?old3=1.
(x, y) = pixels from the object's (or tile's) top-left corner; a tile is 16 px. Light from the top left.

RECIPE. Every edge is the darkest shade of its own material. Each prop says who used it and what happened:
 Shrine: a gabled stone box on a short post and two steps; the niche glows warm behind the live candle (wick at 15, -9). The
  cult daubed its eye on the post, someone scratched it out again and went on leaving flowers and coins.
 Well: the ring of the town's well, dry and black. One post snapped, so the little roof has slid down on that side; the rope is
  cut, a rim stone lies in the ash, the cult's eye is painted on the front and has run.
 Ring of Ash: poured ash with grit in it, scuffed where they kneel, and inside it the cult's eye laid out in ash and red ochre;
  the ember heap is its pupil (embers breathe, `ember`).
 Bell: Dungeon 1's bell, gone greener, with grass up round it and earth dug out at the lip.
 Banners: the cult's red cloth thrown over the low wall and weighed down with stones, so the eye hangs down the front; on a wall
  running away from you it lies flat along the top.
 Dug graves: the headstone tips away from the hole; raw earth on the far side, black below, the heap on the right, drag marks.
 Wall: field stones in two courses under broad flat copings, each its own tone; ends are tumbled, never sawn off."""
import json, math, os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
LET = 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789!#$%&()*+,-/:;<=>?@[]^_{|}~'
def h(x, y, s=0):  # a fixed hash 0..1
    n = (int(x) * 374761393 + int(y) * 668265263 + int(s) * 982451653) & 0xffffffff
    n = (n ^ (n >> 13)) * 1274126177 & 0xffffffff
    return ((n ^ (n >> 16)) & 0xffff) / 65535
S = ['#1d1d28', '#2f303c', '#444552', '#5b5d6a', '#757783', '#9192a0'[:7], '#abacb2']   # the monks' stone, dark to lit
E = ['#1f1815', '#33271f', '#4a392b', '#64503b', '#826b4d', '#a08762']                  # dug earth
W = ['#231914', '#3a2a20', '#553e2d', '#735640', '#947252', '#b39068']                  # weathered wood
R = ['#22080f', '#3b0f18', '#571722', '#74222b', '#933437', '#ad4b45']                  # the cult's cloth
M = ['#22301f', '#34472b', '#4c6239', '#6c8049']                                        # moss
PALE, PALED, IRIS, IRISL, PUP = '#c9ac8c', '#8d6c5a', '#c22a22', '#ea5136', '#12070c'   # the cult's eye
DAUB, DAUBD = '#8e2622', '#5a1a1e'                                                      # its red paint on stone
WAX = ['#857a62', '#b3a685', '#e0d7b8']
IR = ['#1a1a24', '#33343f', '#54565f', '#7b7d87']
BR = ['#2b1f12', '#5a4220', '#8a6a2c', '#bb9440', '#e2c67c']
K = '#0b090d'

class C(dict):
    def p(s, x, y, c): s[(int(x), int(y))] = c
    def r(s, x, y, w, hh, c):
        for j in range(hh):
            for i in range(w): s.p(x + i, y + j, c)
    def line(s, x0, y0, x1, y1, c):
        n = max(abs(x1 - x0), abs(y1 - y0)) or 1
        for i in range(n + 1): s.p(round(x0 + (x1 - x0) * i / n), round(y0 + (y1 - y0) * i / n), c)
    def art(s, x, y, m, rows):  # '.' leaves what is there, '_' cuts it away
        for j, row in enumerate(rows):
            for i, ch in enumerate(row):
                if ch == '_': s.pop((x + i, y + j), None)
                elif ch != '.': s.p(x + i, y + j, m[ch])
    def cut(s, x, y): s.pop((x, y), None)

OUT = {}; USE = {}
def add(name, c, sh=(), floor=None, **kw):
    xs = [x for x, _ in c]; ys = [y for _, y in c]; x0, y0 = min(xs), min(ys)
    cols = sorted(set(c.values()) | set((floor or {}).values())); L = {k: LET[i] for i, k in enumerate(cols)}
    rows = [''.join(L[c[(x, y)]] if (x, y) in c else '.' for x in range(x0, max(xs) + 1)) for y in range(y0, max(ys) + 1)]
    t = dict(pal={v: k for k, v in L.items()}, rows=rows, ox=x0, oy=y0, sh=[list(q) for q in sh], **kw)
    if floor:
        t['floor'] = []
        for y in sorted({y for _, y in floor}):
            fx = [x for x, yy in floor if yy == y]
            t['floor'].append([min(fx), y, ''.join(L[floor[(x, y)]] if (x, y) in floor else '.' for x in range(min(fx), max(fx) + 1))])
    OUT['o3_ch_' + name] = t
def load(path, name):  # a picture Dungeon 1 already has
    for l in open(os.path.join(ROOT, 'js/data', path)):
        if l.startswith('D1SET.' + name + '='):
            t = json.JSONDecoder().raw_decode(l[l.index('=') + 1:])[0]; c = C()
            for y, r in enumerate(t['rows']):
                for x, ch in enumerate(r):
                    if ch != '.': c.p(t['ox'] + x, t['oy'] + y, t['pal'][ch])
            return c, t
    raise KeyError(name)

# ------------------------------------------------------------------ the wayside shrine (1 tile; old picture x 4..24, y -21..15)
def shrine():
    c = C()
    # two steps, their tops lit
    c.r(6, 12, 19, 4, S[2]); c.r(6, 12, 19, 1, S[5]); c.r(7, 13, 17, 1, S[4]); c.r(6, 15, 19, 1, S[0]); c.r(22, 13, 3, 2, S[1])
    c.r(9, 9, 13, 3, S[3]); c.r(9, 9, 13, 1, S[5]); c.r(9, 11, 13, 1, S[1]); c.r(20, 10, 2, 2, S[1])
    for x, y in ((12, 14), (19, 14), (15, 14)): c.p(x, y, S[1])
    for x, y in ((6, 14), (7, 14), (8, 15), (9, 14), (6, 13)): c.p(x, y, M[2] if x % 2 else M[1])
    # the post: a lit left arris, a dark right side
    c.r(11, -1, 9, 10, S[3]); c.r(11, -1, 1, 10, S[4]); c.r(12, -1, 1, 10, S[4]); c.r(17, -1, 2, 10, S[2]); c.r(19, -1, 1, 10, S[1]); c.r(11, -1, 9, 1, S[2])
    c.r(12, 8, 7, 1, S[2]); c.p(12, 8, M[1]); c.p(11, 8, M[2]); c.p(11, 7, M[1])
    # the cult's eye painted on it (OLD4: the same eye as on the well, whole enough to read), one long gouge of bare stone dragged across it
    c.art(11, 1, {'p': PALE, 'q': PALED, 'r': IRIS, 'k': PUP, 'd': DAUB, 'e': DAUBD, 's': S[6], 't': S[1]},
          ['..eeeee.s', '.eppppest', 'eqprrrste', 'epprkstpe', 'eqprrstqe', '.eppstpe.', '..estee..', '..std....'])
    # the box: moulded sill, side walls, an arched niche
    c.r(6, -14, 18, 13, S[3]); c.r(6, -14, 3, 12, S[5]); c.r(8, -14, 1, 12, S[4]); c.r(21, -14, 2, 12, S[2]); c.r(23, -14, 1, 12, S[1])
    c.r(5, -3, 20, 2, S[4]); c.r(5, -3, 19, 1, S[6]); c.r(5, -2, 20, 1, S[2]); c.r(23, -2, 2, 1, S[1])
    for x, y in ((7, -9), (22, -8), (6, -9), (21, -8)): c.p(x, y, S[2])
    for y in range(-13, -3):   # niche: x 10..20, round head; warm at the back, dark in its left jamb's shadow
        w = {-13: 3, -12: 4}.get(y, 5)
        for x in range(15 - w, 16 + w):
            d = math.hypot((x - 15) / 1.1, (y + 9) / 1.3)
            c.p(x, y, '#c98a3c' if d < 1.9 else '#99602e' if d < 3.1 else '#653c26' if d < 4.4 else '#3c2520')
    for y in range(-13, -3):
        w = {-13: 3, -12: 4}.get(y, 5); c.p(15 - w, y, '#241820')
    c.r(12, -14, 7, 1, S[1])
    # the candle in it (flame drawn live over its wick at 15, -9), wax run over the sill; a small wooden saint leaning beside it
    c.r(14, -8, 3, 5, WAX[1]); c.r(14, -8, 1, 5, WAX[2]); c.p(15, -9, '#3a2a20'); c.p(15, -8, WAX[2]); c.r(13, -4, 5, 1, WAX[1]); c.p(13, -3, WAX[2]); c.p(14, -3, WAX[2]); c.p(14, -2, WAX[1]); c.p(17, -3, WAX[1])
    c.p(18, -8, W[5]); c.r(18, -7, 2, 3, W[3]); c.p(18, -7, W[4])
    # the gable roof: two slabs meeting at the ridge, stone tympanum with the monks' gilt sun
    for j in range(9):
        y = -23 + j; a = 15 - 1 - round(j * 1.3); b = 15 + 1 + round(j * 1.3)
        c.r(a, y, b - a + 1, 1, S[2])
        for k, col in ((0, S[4]), (1, S[6]), (2, S[5]), (3, S[1])):
            if a + k <= 15: c.p(a + k, y, col)
        for k, col in ((0, S[0]), (1, S[2]), (2, S[3]), (3, S[1])):
            if b - k > 15: c.p(b - k, y, col)
    c.r(3, -14, 25, 1, S[1]); c.r(3, -15, 3, 1, S[6]); c.p(3, -14, S[2]); c.r(14, -24, 3, 1, S[5]); c.p(16, -24, S[3])
    c.p(15, -18, BR[4]); c.p(14, -17, BR[2]); c.p(16, -17, BR[2]); c.p(15, -17, BR[3]); c.p(15, -16, BR[2])
    for x, y in ((6, -16), (7, -17), (5, -15), (8, -17)): c.p(x, y, M[2]); 
    c.p(7, -16, M[1]); c.p(4, -15, M[1])
    # what people still leave: a tied bunch of flowers, a stub of candle, coins; a ribbon on the post
    c.art(8, 9, {'w': '#ded8e6', 'v': '#8f7fa8', 'g': M[2], 'd': M[1], 'r': '#7a5a86'}, ['w.v..', 'vwgw.', '.gdr.', '..dgg'])
    c.r(19, 9, 2, 3, WAX[1]); c.p(19, 9, WAX[2]); c.p(19, 8, '#3a2a20')
    c.p(17, 12, BR[4]); c.p(18, 12, BR[3]); c.p(16, 13, BR[3])
    c.r(11, 0, 9, 1, '#a9a4b8'); c.p(18, 0, '#7a758c'); c.p(19, 0, '#6a657c'); c.p(18, 1, '#a9a4b8'); c.p(19, 2, '#a9a4b8'); c.p(18, 2, '#7a758c')
    fl = {(3, 14): '#8f7fa8', (27, 15): '#ded8e6', (26, 13): BR[2], (2, 16): M[1], (4, 16): M[2], (25, 17): M[1]}
    add('shrine', c, [[6, 15, 22, 3]], fl)
    USE['chapel/shrine'] = ['o3_ch_shrine']

# ------------------------------------------------------------------ the censers hung from the cloister pillars (bowl x 10..16, y -7..)
def censer(v):
    c = C()
    # iron collar round the pillar's shaft, the arm out of it with a curled end, a strut below
    c.r(4, -18, 9, 3, IR[1]); c.r(4, -18, 9, 1, IR[3]); c.r(4, -16, 9, 1, IR[0]); c.p(6, -17, IR[3]); c.p(10, -17, IR[3])
    c.r(12, -18, 6, 2, IR[1]); c.r(12, -18, 6, 1, IR[3]); c.p(18, -19, IR[2]); c.p(18, -18, IR[1]); c.p(17, -20, IR[2])
    # three chains spread from the hook to the bowl's rim; the live flame burns between them
    c.p(13, -16, IR[2]); c.p(13, -15, IR[3]); c.p(12, -14, IR[2]); c.p(14, -14, IR[2]); c.p(12, -13, IR[3]); c.p(14, -13, IR[3]); c.p(11, -12, IR[2]); c.p(15, -12, IR[2]); c.p(11, -11, IR[3]); c.p(15, -11, IR[3])
    c.p(10, -10, IR[2]); c.p(16, -10, IR[2]); c.p(10, -9, IR[3]); c.p(16, -9, IR[3]); c.p(10, -8, IR[2]); c.p(16, -8, IR[2])
    # a pierced brass bowl on a little foot, coals showing over the rim and through the holes
    c.art(9, -8, {'e': '#ff8a3c', 'y': '#ffd27a', 'r': '#a83a1a', 'a': BR[0], 'b': BR[1], 'c': BR[2], 'd': BR[3], 'f': BR[4]},
          ['..reyer..', 'fffdddccb', '.dbdbdbb.', '.derdercb', '..dcccb..', '...cbb...', '..dccbb..'] if v == 0 else
          ['..eyrer..', 'fffdddccb', '.dfdcccb.', '.derdercb', '..dcccb..', '...cbb...', '..dccbb..'])
    c.cut(17, -5)
    if v == 0:   # the cult's rag knotted on the arm
        c.art(5, -16, {'1': R[1], '2': R[2], '3': R[3], '4': R[4]}, ['443', '432', '32.', '332', '.21', '.1.'])
    else:        # a monk's cord of beads with a small wooden cross
        c.p(6, -15, W[3]); c.p(5, -14, W[4]); c.p(7, -14, W[2]); c.p(5, -13, W[3]); c.p(7, -13, W[3]); c.p(6, -12, W[4]); c.r(5, -11, 3, 1, W[4]); c.p(6, -10, W[3]); c.p(6, -9, W[3])
    # soot and spilled ash on the stones below
    fl = {(11, 12): '#6e6a68', (12, 12): '#8a8580', (13, 12): '#5a5658', (14, 13): '#6e6a68', (12, 13): '#5a5658', (13, 13): '#a83a1a', (16, 12): '#5a5658', (10, 13): '#4a474a'}
    add('censer_' + 'ab'[v], c, [[10, 11, 8, 3]], fl)
USE['chapel/hung_censer'] = ['o3_ch_censer_a', 'o3_ch_censer_b']

# ------------------------------------------------------------------ the monks' well (2x2; ring centred 16, 19)
def well():
    c = C(); cx, cy, RX, RY, IX, IY, FACE = 16, 19, 13, 7, 8, 3.4, 6
    rim = lambda dx, dy: dx * dx / (RX * RX) + dy * dy / (RY * RY) <= 1
    hole = lambda dx, dy: dx * dx / (IX * IX) + (dy + 1) ** 2 / (IY * IY) <= 1
    for dx in range(-RX, RX + 1):   # the near face, two staggered courses
        yb = round(RY * math.sqrt(max(0, 1 - dx * dx / (RX * RX))))
        for j in range(FACE + 1):
            course = 0 if j < 3 else 1; s = dx + RX + (3 if course else 0); joint = s % 7 == 0; sh = 0 if dx < -4 else 1 if dx < 6 else 2
            t = 3 + (h(s // 7, course, 5) > .6)
            c.p(cx + dx, cy + yb + j, S[0] if j == FACE else S[1] if j == 3 or joint else S[max(1, (t + 1 if j in (0, 4) else t) - sh)])
    for dy in range(-RY, RY + 1):   # the rim: cut stones round the ring
        for dx in range(-RX, RX + 1):
            if not rim(dx, dy): continue
            if hole(dx, dy):
                top = not hole(dx, dy - 1) or not hole(dx, dy - 2)
                c.p(cx + dx, cy + dy, (S[1] if (dx + 20) % 4 else S[0]) if top else '#08070b'); continue
            an = math.atan2(dy / RY, dx / RX); q = (an + math.pi) / (2 * math.pi) * 12 + .5; seg = int(q) % 12; f = q % 1
            inner = hole(dx, dy + 1) or hole(dx + 1, dy) or hole(dx - 1, dy) or hole(dx, dy - 1)
            lit = dy < -2 or dx < -7; shade = dx > 6 and dy > -1
            t = (5 if lit else 4) - (seg % 3 == 1) - shade
            c.p(cx + dx, cy + dy, S[1] if f < .13 else S[2] if inner else S[t + 1] if (not rim(dx, dy - 1) or not rim(dx - 1, dy)) else S[t])
    # one rim stone gone (front right): the hole in the ring, the stone itself in the ash
    c.art(22, 20, {'0': S[0], '1': S[1], '2': S[2], 'k': '#08070b'}, ['.k1122', 'k11122', '011121', '.01110'])
    # moss, thick where nobody draws water any more, a fern out of a joint
    for dx, j, n in ((-12, 2, 2), (-12, 4, 3), (-9, 5, 3), (7, 5, 3), (10, 4, 2), (-6, 2, 1)):
        yb = round(RY * math.sqrt(1 - dx * dx / (RX * RX)))
        for i in range(n): c.p(cx + dx + i, cy + yb + j, M[1 + (i % 2)]); c.p(cx + dx + i, cy + yb + j - 1, M[2 + (i == 0)]) if i % 2 == 0 else 0
    for x, y in ((6, 15), (7, 14), (8, 14)): c.p(x, y, M[2])
    # the cult's eye painted on the front, run down the stones
    c.art(12, 26, {'p': PALE, 'q': PALED, 'r': IRIS, 'k': PUP, 'd': DAUB}, ['..qpppq..', 'qprrkrrpq', 'qprrkrrpq', '..qpppq..', '....d....'])
    # the right post whole, the left one snapped at head height
    def post(x, y0, y1):
        c.r(x, y0, 4, y1 - y0, W[2]); c.r(x, y0, 1, y1 - y0, W[4]); c.r(x + 1, y0, 1, y1 - y0, W[3]); c.r(x + 3, y0, 1, y1 - y0, W[0])
        for y in range(y0 + 3, y1, 6): c.p(x + 1, y, W[1]); c.p(x + 2, y + 2, W[1])
        c.r(x, y1 - 2, 3, 2, M[1]); c.p(x, y1 - 2, M[2]); c.p(x + 1, y1 - 3, M[1])
    post(3, 4, 22); post(27, -6, 22)
    c.art(3, 0, {'4': W[4], '5': W[5], '3': W[3], '1': W[1], '0': W[0]}, ['..5.', '.45.', '.431', '4430', '4310'])
    # the roller hangs by its right end; a frayed rope end
    for i in range(18):
        x = 9 + i; y = round(8 - i * .32); c.p(x, y - 1, W[4]); c.p(x, y, W[3]); c.p(x, y + 1, W[2]); c.p(x, y + 2, W[0])
    c.p(8, 8, W[5]); c.p(8, 9, W[4]); c.p(8, 10, W[2])
    for x in range(16, 22):
        y = round(8 - (x - 9) * .32)
        for k in range(-1, 3): c.p(x, y + k, ('#a89060', '#7a6844')[(x + k) % 2] if k < 2 else '#54462e')
    for y, x in ((8, 18), (9, 18), (10, 18), (11, 19), (12, 19), (13, 18), (14, 18)): c.p(x, y, '#a89060' if y % 2 else '#7a6844')
    c.p(17, 15, '#a89060'); c.p(19, 15, '#7a6844'); c.p(18, 16, '#7a6844')
    # the iron crank, rusted
    c.r(31, 0, 3, 1, IR[2]); c.p(33, 1, '#6a4030'); c.p(33, 2, IR[2]); c.p(33, 3, '#7a4a34'); c.p(33, 4, IR[1]); c.r(33, 5, 2, 2, W[3]); c.p(33, 5, W[4])
    # the little roof, slid down to the left: a slanting slab of shakes in three courses, holes showing the laths
    SH = ['#2c1a14', '#432a20', '#5a3a2b', '#714c38', '#8b6248']
    for x in range(-2, 35):
        b = round(-5 - (x - 28) * .36)       # the eave's line, low on the left
        if x < 0: b += 0
        for k in range(12):
            y = b - k; course = k // 4; s = x + course * 3 + 20; w = 5; stone = s // w; j = s % w == 0
            if h(stone, course, 31) < (.34 if x < 16 else .12) and k > 0: 
                if k % 4 == 1: c.p(x, y, W[1])   # a bare lath
                continue
            t = 2 + (h(stone, course, 33) > .5) - (x > 26)
            if course == 2 and x < 1: continue
            c.p(x, y, SH[0] if k % 4 == 0 else SH[1] if j else SH[min(4, t + (k % 4 == 3))])
    for x in range(3, 34):   # ridge board
        y = round(-5 - (x - 28) * .36) - 12; c.p(x, y, W[4] if x < 24 else W[3]); c.p(x, y + 1, W[2])
    for x, k in ((22, 6), (23, 6), (24, 6), (23, 7), (30, 2), (31, 2), (12, 9), (13, 9)): c.p(x, round(-5 - (x - 28) * .36) - k, M[2])
    fl = {}
    def f(x, y, m, rows):
        for j, r in enumerate(rows):
            for i, ch in enumerate(r):
                if ch != '.': fl[(x + i, y + j)] = m[ch]
    f(29, 30, {'5': S[4], '4': S[3], '3': S[2], '2': S[2], '1': S[1], '0': S[0]}, ['.554.', '54432', '44321', '02110'])       # the rim stone
    f(-3, 25, {'a': SH[3], 'b': SH[2], 'c': SH[0]}, ['.aab', 'aabc', '.cc.']); f(1, 32, {'a': SH[4], 'b': SH[2], 'c': SH[0]}, ['ab..', 'cabb', '..cc'])  # fallen shakes
    add('well', c, [[1, 30, 31, 3], [28, 27, 5, 3]], fl)
    USE['chapel/well'] = ['o3_ch_well']

# ------------------------------------------------------------------ the Ring of Ash (3x3, centre 24, 26; you walk over it)
def ring():
    c = C(); cx, cy = 24, 26
    ASH = ['#4b4849', '#6d6a68', '#8f8b85', '#b2ac9f', '#cdc7b8']
    for y in range(8, 45):      # ground scorched inside, in soft uneven steps
        for x in range(0, 49):
            d = math.hypot((x - cx) / 21, (y - cy) / 14.5) + (h(x // 3, y // 2, 3) - .5) * .16
            if d < .5: c.p(x, y, '#1a1718')
            elif d < .78 and h(x // 2, y, 4) < .75: c.p(x, y, '#211e20')
    for a in range(900):       # the poured line: thick and thin, scuffed through in three places
        an = a / 900 * 2 * math.pi; w = 1.0 + 1.1 * h(int(a / 30), 1, 9) + .5 * math.sin(an * 5)
        if any(abs((an - g + math.pi) % (2 * math.pi) - math.pi) < q for g, q in ((.35, .1), (2.75, .13), (4.9, .07))): continue
        rx, ry = 21.3 + .8 * math.sin(an * 3 + 1), 14.2 + .5 * math.sin(an * 4)
        for k in range(max(1, round(w))):
            x, y = round(cx + math.cos(an) * (rx + k)), round(cy + math.sin(an) * (ry + k * .8)); v = h(x, y, 11)
            c.p(x, y, ASH[4] if v > .72 and math.sin(an) < .3 else ASH[3] if v > .35 else ASH[2])
    for (g) in (.35, 2.75, 4.9):  # the scuffs drag ash outward
        for i in range(9):
            r = 20 + h(i, int(g * 10), 12) * 6; an = g + (h(i, int(g * 10), 13) - .5) * .34; c.p(cx + math.cos(an) * r, cy + math.sin(an) * r * .67, ASH[1] if i % 2 else ASH[0])
    # the eye laid inside it: an almond of pale ash, a red ochre iris, embers for the pupil
    for x in range(-16, 17):
        hh = 8.2 * (1 - (abs(x) / 16.5) ** 1.7)
        for sg in (-1, 1):
            y = round(cy + sg * hh); c.p(cx + x, y, ASH[3] if h(x, sg, 14) > .3 else ASH[2])
            if abs(x) < 10 and h(x, sg, 15) > .45: c.p(cx + x, y + sg, ASH[1])
    c.p(cx - 17, cy, ASH[3]); c.p(cx - 18, cy, ASH[2]); c.p(cx + 17, cy, ASH[3]); c.p(cx + 18, cy, ASH[2])
    for y in range(-6, 7):
        for x in range(-8, 9):
            d = math.hypot(x / 7.4, y / 5.4)
            if d <= 1: c.p(cx + x, cy + y, ('#9a2a22' if h(x, y, 16) > .35 else '#7a2020') if d > .74 else '#54181a' if d > .62 else '#1c1012')
    # the ember heap: charred ends and coals, burnt bones laid like spokes
    c.art(cx - 6, cy - 4, {'k': '#120c0e', 'c': '#2c1f1c', 'd': '#46302a', 'r': '#7a2412', 'o': '#c4471f', 'y': '#ff8a3c', 'b': '#a69a7c', 'n': '#6c604e', 'a': '#6d6a68'},
          ['...ad..k....', '..dckoc.bb..', '.bdoyrkbnca.', '.nborokrocd.', '.akcryorkbn.', '..dckorcknb.', '...a.ckda...'])
    # wax drips and a dropped page at the edge
    c.art(40, 36, {'P': '#c6ba9a', 'q': '#8d7655', 's': '#2c1f1c'}, ['.PP.', 'PqPs', '.Pss'])
    cols = [('#7a2412', '#c4471f', '#ff8a3c'), ('#a83a1a', '#ff8a3c', '#ffd27a')]
    pts = [(cx - 3, cy - 2, 0), (cx - 2, cy - 2, 1), (cx - 1, cy - 1, 1), (cx + 1, cy - 1, 0), (cx - 1, cy, 1), (cx, cy, 1), (cx - 3, cy - 1, 0), (cx + 2, cy - 1, 0), (cx, cy + 1, 0), (cx - 2, cy, 0)]
    emb = [[[x, y, cols[k][max(0, min(2, round(1 + 1.2 * math.sin(f * 1.57 + x * 2.1 + y))))]] for x, y, k in pts] for f in range(4)]
    add('ash_ring', c, ember=emb)
    USE['chapel/ash_circle'] = ['o3_ch_ash_ring']

# ------------------------------------------------------------------ the fallen bell (Dungeon 1's, out in the weather)
def bell():
    c, t = load('d1p_foundry.js', 'fd_bell'); G = ['#24443f', '#3b6c60', '#649a84']
    lum = lambda q: int(q[1:3], 16) * .3 + int(q[3:5], 16) * .6 + int(q[5:7], 16) * .1
    for (x, y), q in list(c.items()):   # bronze weathered: green in runs down from the crown and the rings
        r, b = int(q[1:3], 16), int(q[5:7], 16)
        if r - b > 40 and h(x // 3, y // 5, 21) * .7 + h(x, y // 3, 22) * .45 > .86: c.p(x, y, G[2] if lum(q) > 140 else G[1] if lum(q) > 75 else G[0])
    base = max(y for _, y in c)
    # grass grown up along its foot, moss on the shoulder
    for x in range(-1, 26):
        ys = [y for (a, y) in c if a == x]
        if not ys: continue
        n = 1 + int(h(x, 1, 24) * 3.4); b = max(ys)
        for k in range(n): c.p(x, b - k, M[1] if k < n - 1 else M[2 + (h(x, 2, 24) > .7)])
    for x, y in ((8, 14), (9, 14), (9, 13), (10, 13), (11, 13), (10, 12), (12, 12)):
        if (x, y) in c: c.p(x, y, M[2] if (x + y) % 2 else M[3])
    fl = {}
    for x in range(20, 33):     # earth scraped out under the lip
        for y in range(28, 34):
            if (x, y) in c: continue
            d = math.hypot((x - 27) / 6.5, (y - 31) / 2.8) + (h(x, y, 25) - .5) * .4
            if d < 1: fl[(x, y)] = E[1] if d < .5 else E[3] if y < 30 else E[2]
    for x, y in ((-3, 27), (-2, 28), (3, 33), (12, 33), (13, 32), (-2, 30)): fl[(x, y)] = M[2]
    add('bell', c, t['sh'], fl)
    USE['chapel/fallen_bell'] = ['o3_ch_bell']

# ------------------------------------------------------------------ the cult's banners on the wall
def fold(x): return (0, 1, 1, 0, -1, 0, 1, 0, -1, -1, 0, -1)[x % 12]
def banner(v):  # hung on a wall you see from the front: over the coping (rows -2..5), down the face (6..15)
    c = C(); x0 = 1; w = 14
    for i in range(w):
        for y in range(-2, 6): c.p(x0 + i, y, R[max(1, min(5, 3 + (fold(i) > 0) + (y < 0) - (fold(i) < 0)))])
        c.p(x0 + i, 5, R[5] if fold(i) >= 0 else R[4])                           # it breaks over the edge: a lit lip
        hem = 15 + (0, 1, 0, -1, 0, 1, 1, 0, -2, 0, 1, 0, 0, -1)[(i + v * 5) % 14]
        for y in range(6, hem + 1): c.p(x0 + i, y, R[max(0, min(4, 2 + fold(i) - (y >= hem) - (y == 6)))])
    for y in range(-2, 15): c.p(x0, y, R[1]); c.p(x0 + w - 1, y, R[0] if y > 5 else R[1])
    for i in range(1, w - 1): c.p(x0 + i, -2, R[2])
    c.art(3, 8, {'p': PALE, 'q': PALED, 'r': IRIS, 'R': IRISL, 'k': PUP}, ['..qppppq..', 'qppRkkrppq', 'pp.rkkr.pp', '.qpprrppq.'])
    c.p(5, 10, PALE); c.p(10, 10, PALE)
    if v == 1:   # a corner torn away
        for x, y in ((12, 15), (13, 15), (14, 15), (13, 14), (14, 14), (14, 13), (11, 16), (12, 16), (13, 16), (12, 14), (14, 12), (13, 13)): c.cut(x, y)
        for x, y in ((11, 15), (12, 13), (13, 12)): c.p(x, y, R[4])
    if v == 2:
        for x, y in ((5, 16), (5, 15), (5, 14), (6, 15), (6, 16), (4, 16)): c.cut(x, y)
    for x, y, q in ((1, -3, 0), (11, -2, 1)):   # stones off the wall hold it down
        c.art(x, y, {'5': S[5], '4': S[4], '3': S[3], '1': S[1]}, [['.55.', '5443', '4331', '.11.'], ['.554.', '54433', '43311', '.111.']][q])
    add('banner_' + 'abc'[v], c)
def bannerv(v):  # on a wall running away from you: flat along the top, a fringe of it down the right side
    c = C()
    for y in range(-3, 16):
        for x in range(2, 14):
            f = (0, 1, 0, 0, -1, 0, 1, 1, 0, -1, 0, 0)[(y + 3 + v * 3) % 12]
            if y == -3 and x % 3 == 0 or y == 15 and x % 4 == 1: continue
            c.p(x, y, R[max(1, min(5, 3 + f + (x < 5) - (x > 11)))] if x < 13 else R[1])
    for y in range(-2, 15): c.p(2, y, R[4])
    for y in range(-1, 14):
        n = 1 + (h(y // 2, v, 41) > .4)
        for k in range(n): c.p(14 + k, y + 1, R[1] if k == 0 else R[0])
    for x in range(3, 13): 
        if (x, 15) in c: c.p(x, 15, R[1])
    c.art(3, 4, {'p': PALE, 'q': PALED, 'r': IRIS, 'R': IRISL, 'k': PUP}, ['..qppppq..', '.qpRrrrpq.', 'qprRkkrrpq', 'qprrkkrrpq', '.qprrrrpq.', '..qppppq..'])
    for x, y in ((2, -4), (10, 12)) if v == 0 else ((9, -4), (2, 12)):
        c.art(x, y, {'5': S[5], '4': S[4], '3': S[3], '1': S[1]}, ['.55.', '5443', '4331', '.11.'])
    add('bannerv_' + 'ab'[v], c)

# ------------------------------------------------------------------ the monks' banner, torn down (Dungeon 1's, trodden into the ash)
def torn():
    c, t = load('d1p_sanctum.js', 'monkban_a'); d = C()
    for (x, y), q in c.items(): d.p(x, y + 4, q)
    mud = {'m': '#5a4c42', 'n': '#77695a'}   # a boot print across the cloth
    for x, y, k in ((20, 11, 'n'), (21, 10, 'm'), (22, 10, 'm'), (21, 11, 'm'), (23, 9, 'n'), (25, 8, 'm'), (25, 9, 'n'), (18, 14, 'n')):
        if (x, y) in d: d.p(x, y, mud[k])
    add('torn_banner', d, [[s[0], s[1] + 4, s[2], s[3]] for s in t['sh']], {(20, 20): '#4b4849', (24, 21): '#4b4849', (7, 21): W[2]})
    USE['chapel/torn_banner'] = ['o3_ch_torn_banner']

# ------------------------------------------------------------------ the pilgrim's pack
def pack():
    c = C(); m = {'k': '#2a1c16', 'b': '#442f22', 'c': '#5f4430', 'd': '#7b5a3e', 'e': '#987350', 'f': '#b48d63',
                  '1': '#26303a', '2': '#3a4a54', '3': '#526670', '4': '#6f858b', 'y': BR[3], 'Y': BR[4], 'p': '#cfc4a4', 'q': '#9b8e70', 's': '#1c1312', 'w': '#ded8e6'}
    # the staff first, leaning behind it: a crook with a pilgrim's ribbon
    for j in range(20):
        x = 15 - j // 6; c.p(x, -5 + j, W[4] if j % 7 else W[5]); c.p(x + 1, -5 + j, W[1])
    c.p(14, -6, W[4]); c.p(15, -6, W[3]); c.p(13, -7, W[5]); c.p(14, -7, W[3]); c.p(13, -5, W[4]); c.p(12, -6, W[3])
    c.p(15, -1, '#a9a4b8'); c.p(16, -1, '#7a758c'); c.p(16, 0, '#a9a4b8'); c.p(17, 1, '#7a758c')
    c.art(0, 1, m, [
        '..344443332...',     # rolled blanket on top, its spiral end showing
        '.34343433221..',
        '.43143433211..',
        '.13332222111..',
        '..kddddddcbk..',     # the flap over the top half, its strap and one buckle off centre
        '.kfeeeeddddck.',
        '.kfeeeedddcck.',
        '.kfeeeeddccbk.',
        '.kkeeeedcckkk.',
        '.kdkkkbbkkcbk.',
        '.kedddYYccbbk.',
        '.keddcyYccbbk.',
        '.kddcccccbbbk.',
        '..kkbbbbbbkk..'])
    c.r(6, 5, 2, 5, '#442f22'); c.r(6, 5, 1, 5, '#5f4430')            # the strap down the flap
    fl = {}
    for x, y, rows in ((15, 12, ['.fe.', 'feed', '.db.']), (-4, 11, ['.pp', 'ppq', 'pq.']), (4, 16, ['Y..y'])):   # bread, a letter, coins
        for j, r in enumerate(rows):
            for i, ch in enumerate(r):
                if ch != '.': fl[(x + i, y + j)] = m[ch]
    add('pack', c, [[1, 13, 14, 3]], fl)
    USE['chapel/pack'] = ['o3_ch_pack']

# ------------------------------------------------------------------ the spade in the grave dirt
def shovel():
    s, t = load('d1p_foundry.js', 'fd_shovel'); c = C()
    for (x, y), q in s.items():
        if y < 8: c.p(x, y, q)
    c.art(0, 4, {'0': E[0], '1': E[1], '2': E[2], '3': E[3], '4': E[4], '5': E[5], 'b': '#b9b0a0', 'n': '#7d7466', 's': S[3], 'g': M[2]}, [
        '................',
        '......5443......',
        '....55433333....',
        '...5433b32322...',
        '..543332b22321..',
        '..433s322232211.',
        '.543333222322120',
        '.4323222b2221110',
        '43322s22222b1210',
        '3222222112211100',
        '.01g1110011g000.'])
    # a monk's prayer cord left over the grip
    for x, y in ((9, -14), (8, -13), (8, -12), (9, -11), (8, -10)): c.p(x, y, '#8a6a3c')
    c.r(7, -9, 3, 1, BR[3]); c.p(8, -10, BR[4]); c.p(8, -8, BR[3]); c.p(8, -7, BR[2])
    add('shovel', c, [[1, 13, 15, 2]], {(-2, 13): E[3], (17, 12): E[2], (2, 15): E[2], (12, 16): E[3]})
    USE['chapel/shovel'] = ['o3_ch_shovel']

# ------------------------------------------------------------------ the monks' dug graves (a tile; stone at the head, pit, heap to the right)
def grave(v):
    c = C(); L = (1, 0, 2)[v]; H = ['#2b2833', '#48434f', '#625c68', '#7d7683', '#9a93a0']
    # headstone, tipped back from the hole
    for y, a, w in ((-3, 5, 4), (-2, 4, 6), (-1, 3, 8), (0, 3, 8), (1, 3, 8), (2, 3, 8), (3, 3, 8), (4, 3, 8), (5, 3, 8)):
        a += L if y < 0 else L // 2 if y < 3 else 0
        c.r(a, y, w, 1, H[2]); c.p(a, y, H[3]); c.p(a + w - 1, y, H[0]); c.p(a + w - 2, y, H[1])
        if y == -3: c.r(a, y, w, 1, H[4])
        if y == -2: c.p(a, y, H[4]); c.p(a + 1, y, H[3])
    q = L // 2
    if v == 2: c.art(4 + q, -1, {'r': DAUB, 'k': PUP, 'p': PALED, 'd': DAUBD}, ['.ppp.', 'prkrp', '.ppp.', '..d..'])       # the cult's eye on this one
    else: c.r(6 + q, -1, 1, 5, H[0]); c.r(5 + q, 0, 3, 1, H[0]); c.p(7 + q, -1, H[3]); c.p(7 + q, 2, H[3])
    if v != 1: c.p(5 + L, -3, M[2]); c.p(4 + L, -2, M[2]); c.p(6 + L, -3, M[1])
    # the pit: ragged rim, the far wall of raw earth in two bands, black below
    pit = ['.44434434433.', '4333233s3323', '32221222r222', '2121112r1121', '2kk1kkkrkkk1', '2kkkkkkkkkk1', '2kkkkkkkkkk1', '2kkkkkkkkkk1', '32kkkkkkkk21', '334323342332', '.3232232232.']
    c.art(0, 5, {'1': E[0], '2': E[1], '3': E[2], '4': E[4], 's': S[4], 'r': E[4], 'k': K}, pit)
    if v == 0:   # the coffin lid, prised up and left half in the hole
        c.art(1, 8, {'5': '#c39d72', '3': W[4], '2': W[2], '1': W[0], 'i': IR[3]}, ['.555....', '53325...', '1335325.', '.1i33233', '..113331', '....111.'])
    if v == 1:   # a monk's brown habit snagged on the lip
        c.art(5, 11, {'4': '#8a6a4c', '3': '#6b4f39', '2': '#4c3829', '1': '#2c2019'}, ['..343.', '.4332.', '43321.', '4321..', '.31...'])
    if v == 2:   # a bone left on the near edge
        for x, y in ((2, 14), (3, 14), (4, 15), (5, 15), (6, 15), (2, 16), (3, 16)): c.p(x, y, '#b9b0a0' if y < 16 else '#8d8472')   # a long bone and its knuckle
    # the heap on the right, lit from the top left, clods on it
    c.art(9, 6, {'0': E[0], '1': E[1], '2': E[2], '3': E[3], '4': E[4], '5': E[5]}, [
        '...54...', '..5433..', '.543332.', '.4332321', '54333221', '43232211', '33222110', '32221100', '.111000.'])
    fl = {(1, 16): E[2], (4, 17): E[3], (13, 16): E[2], (17, 16): E[3], (-1, 9): E[2], (-2, 13): E[3]}
    for i in range(4): fl[(3 + i // 2, 17 + i)] = E[1]; fl[(8 + i // 3, 16 + i)] = E[1]        # drag marks off to the south
    if v == 2: fl.update({(18, 10): '#8d8472', (19, 10): '#b9b0a0'})
    add('dug_' + 'abc'[v], c, [[1, 15, 16, 2]], fl)

# ------------------------------------------------------------------ the low wall, one tile per shape (mask 1 north 2 south 4 east 8 west) x 4
CO = ['#23232c', '#36363f', '#4a4a53', '#5b5b63', '#6c6c73', '#828187']   # a shade duller than the props that stand on it
def wall(n, s, e, w, v):
    c = C(); hz = e or w or not (n or s); L = 0 if w else 3; Rx = 16 if e else 13; key = v * 17 + 3
    if n or s:                                                       # the run away from you: flat copings across, lit left, dark right
        y0 = -2 if n else -2; y1 = 16 if s else 6
        cuts = [y for y in (3 + v % 3, 10 + (v * 3) % 4)]
        for y in range(y0, y1):
            k = sum(y >= q for q in cuts); t = 3 + (h(k, key, 1) > .5) if 0 < k < 2 else 3
            for x in range(3, 13): c.p(x, y, CO[1] if y in cuts else CO[t + 1] if x < 5 else CO[t - 1] if x > 10 else CO[t])
            c.p(2, y, CO[2] if h(y // 3, key, 2) > .3 else CO[1]); c.p(13, y, CO[0])
        if v == 1:                                                   # moss creeping in from the shady side, a crack, a chipped edge
            for x, y in ((12, 5), (12, 6), (11, 6), (12, 7), (11, 7), (10, 7), (12, 8), (11, 8)): c.p(x, y, M[2 if x < 12 else 1])
        if v == 2:
            for x, y in ((6, 8), (7, 9), (7, 10), (8, 11), (9, 11)): c.p(x, y, CO[1])
        if v == 3: c.cut(2, 7); c.cut(2, 8); c.p(3, 7, CO[1]); c.p(3, 8, CO[1]); c.p(4, 8, CO[2])
        if not s and not hz:                                         # it ends towards you: its cut end, two courses, tumbled
            face(c, 3, 13, v, key)
    if hz:
        face(c, L, Rx, v, key)
        cuts = [5 + v % 4, 12 + (v * 5) % 3]
        for x in range(L, Rx):
            k = sum(x >= q for q in cuts); t = 4 if k != 1 else 3 + (h(key, 5) > .4)
            dip = 1 if k == 1 and v == 2 else 0                      # a coping that has sunk
            for y in range(-2 + dip, 6): c.p(x, y, CO[1] if x in cuts else CO[5] if y == -2 + dip else CO[t] if y < 4 else CO[t - 1] if y < 5 else CO[2])
        if n or s:                                                   # a corner: the run away joins under one coping, no seam
            for y in range(-2, 0): c.r(3, y, 10, 1, CO[4])
            if s:
                for y in range(5, 16):
                    for x in range(3, 13): c.p(x, y, CO[4] if x < 5 else CO[2] if x > 10 else CO[3])
                    c.p(2, y, CO[1]); c.p(13, y, CO[0])
                c.r(3, 11, 10, 1, CO[1])
        if v == 1: c.p(8, -2, CO[2]); c.p(9, -2, CO[2]); c.p(9, -1, CO[2])   # a chip
        if v in (0, 3) and not (n or s):                             # ivy over the lip, leaf by leaf
            x0 = 3 + v
            for k in range(6):
                ln = (3, 6, 8, 5, 7, 2)[(k + v) % 6]
                for y in range(ln):
                    if h(x0 + k, y, 6 + v) < .78 and L <= x0 + k < Rx: c.p(x0 + k, 2 + y, M[2 + (h(k, y, 7) > .72)] if (k + y) % 2 else M[1])
        elif not (n or s):
            for i in range(3): c.p(2 + v * 4 + i, 13, M[1 + i % 2]); c.p(3 + v * 4, 12, M[2])
        # an end by a gap: the coping gone, the courses stepping down
        for side, on in ((-1, not w), (1, not e)):
            if not on or n or s: continue
            X = (lambda i: 3 + i) if side < 0 else (lambda i: 12 - i)
            for i, top in ((0, 7), (1, 6), (2, 3), (3, 3), (4, 0)):
                for y in range(-3, top): c.cut(X(i), y)
                c.p(X(i), top, CO[5 if side < 0 else 4]); c.p(X(i), top + 1, CO[4 if side < 0 else 3])
            for y in range(7, 15): c.p(X(0), y, CO[3] if side < 0 else CO[0])
    return c
def face(c, L, Rx, v, key):
    j1 = [4 + v, 11 + v % 3]; j2 = [2 + (v * 3) % 5, 9 + v % 4]     # joints stay inside the tile, so the edge stones run on into the next one
    for x in range(L, Rx):
        for y in range(6, 15):
            top = y < 10; js = j1 if top else j2; k = sum(x >= q for q in js); r0 = 6 if top else 11
            t = 2 + (h(k, key, 8 + top) > .45) if 0 < k < 2 else 2
            c.p(x, y, CO[1] if y == 10 or x in js else CO[0] if y == 14 else CO[t + 1] if y == r0 + (1 if top else 0) and h(x // 3, key, 9) > .25 else CO[1] if y == 6 else CO[t])


# ------------------------------------------------------------------ OLD4 (Dec 26): the cloister's columns (1 tile; shaft x 4..11, foot x 3..12, y 10..14 as before)
# Round shaft of stacked drums, lit left of centre; a cushion capital under a square slab; ring and plinth at the foot. Broken ones snap
# along a slope with the pale fresh stone showing in the break, and a lump of drum lies by the foot (never solid).
SH = [3, 5, 6, 5, 4, 3, 2, 1]
def column(name, top=None, joints=(-2, 4), ivy=0, chip=0, fl=None):
    c = C(); whole = top is None; tp = [-7] * 8 if whole else top
    for i in range(8):
        for y in range(tp[i], 10):
            t = SH[i]
            if y in joints: t = max(0, t - 2)
            elif y - 1 in joints: t = min(6, t + (i in (1, 3)))
            elif h(i // 2, y // 2, 40 + len(name)) < .1: t -= 1
            c.p(4 + i, y, S[max(0, t)])
        if not whole:
            c.p(4 + i, tp[i], S[6 if i < 6 else 5]); c.p(4 + i, tp[i] + 1, S[5 if i % 3 else 4])
    if whole:
        c.r(2, -13, 12, 1, S[6]); c.r(2, -12, 12, 1, S[4]); c.r(2, -11, 12, 1, S[1]); c.p(2, -12, S[5]); c.p(13, -13, S[5]); c.p(13, -12, S[2])
        for y, a, b in ((-10, 3, 12), (-9, 3, 12), (-8, 4, 11)):
            for x in range(a, b + 1): k = (x - a) / (b - a); c.p(x, y, S[4 if k < .12 else 6 if k < .4 else 5 if k < .55 else 3 if k < .8 else 1])
        c.p(6, -9, S[3]); c.p(7, -10, S[3]); c.p(8, -9, S[3]); c.p(10, -9, S[1])   # a worn leaf carved on the cushion
        for i in range(8): c.p(4 + i, -7, S[max(0, SH[i] - 2)])
    if chip == 1: c.cut(13, -13); c.cut(13, -12); c.cut(13, -11); c.p(12, -13, S[3]); c.p(12, -12, S[2]); c.p(11, 1, S[0]); c.p(10, 1, S[1]); c.p(10, 2, S[4])
    if chip == 2: c.cut(2, -13); c.p(2, -12, S[3]); c.line(7, -5, 9, -2, S[2]); c.line(9, -1, 8, 2, S[2])
    # foot: a rounded ring, then the square plinth
    for x in range(3, 13): k = x - 3; c.p(x, 9, S[[4, 6, 6, 6, 5, 5, 4, 3, 2, 1][k]]); c.p(x, 10, S[[3, 4, 5, 4, 4, 3, 3, 2, 1, 1][k]])
    c.r(3, 11, 10, 1, S[5]); c.r(3, 12, 10, 2, S[3]); c.r(3, 14, 10, 1, S[1]); c.r(12, 11, 1, 3, S[1]); c.p(3, 12, S[4]); c.p(3, 13, S[4]); c.p(8, 12, S[2]); c.p(8, 13, S[2])
    c.p(3, 14, M[1]); c.p(4, 14, M[2]); c.p(4, 13, M[2]); c.p(5, 14, M[1]); c.p(10, 14, M[1])
    if ivy:
        c.art(3, 0, {'d': M[0], 'g': M[1], 'l': M[2], 'h': M[3]}, ['..lhgd..', '.hlgd...', 'hlgdl...', '.gdlhl..', '..lhlgd.', '.hlgdd..', 'hlglhl..', 'lgdlggd.', 'gdgldgdd', 'dlhgdhld', '.gdgd.gd'])
    add('col_' + name, c, [[5, 14, 11, 2], [8, 16, 6, 1]], fl)
def drum(x, y):  # a lump of drum lying on its side
    d = C(); d.art(x, y, {'0': S[0], '1': S[1], '2': S[2], '3': S[3], '4': S[4], '5': S[5], '6': S[6]}, ['.5665.', '455431', '434321', '332210', '.1000.'])
    d.p(x - 2, y + 4, S[4]); d.p(x - 1, y + 5, S[2]); d.p(x + 7, y + 3, S[3]); return d
column('a'); column('b', joints=(-1, 5), chip=1); column('c', joints=(-3, 3), chip=2); column('ivy', joints=(-2, 4), ivy=1)
column('br_a', top=[-2, -2, -1, -1, 0, 0, 2, 2], joints=(5,), fl=drum(13, 11))
column('br_b', top=[3, 2, 2, 0, 0, -1, -2, -2], joints=(5,), fl=drum(-4, 12))
# stumps: only the foot and a hand's width of shaft left; they take turns with whole ones up the sides, so no column's top lands on the next one's foot
column('st_a', top=[5, 5, 6, 6, 6, 7, 7, 7], joints=(), fl=drum(13, 10)); column('st_b', top=[7, 7, 6, 6, 5, 5, 6, 6], joints=())

# ------------------------------------------------------------------ OLD4: the barred east gate, in a wall that runs up the screen (live in Godot: RoomGates)
# Two raised gateposts end the wall. Shut, you see the gate from its end: the plank tops between the posts and the bar in its iron hooks on the
# inside (left). Open, the leaf has swung in against the far post and turns its face to you, and the bar lies in the ash.
def gatepost(c, y, face):
    c.r(1, y, 14, 1, S[6]); c.r(1, y + 1, 14, 4, S[5]); c.r(1, y + 5, 14, 1, S[4]); c.r(14, y + 1, 1, 5, S[3]); c.r(1, y + 6, 14, 1, S[1])
    c.line(6, y + 1, 5, y + 4, S[3]); c.p(11, y + 2, S[4]); c.p(10, y + 3, S[4]); c.p(3, y + 3, S[4])
    for j in range(face):
        for x in range(2, 14):
            jo = j == 3 or (x == 7 and j < 3) or (x == 10 and j > 3); c.p(x, y + 7 + j, S[1] if jo or j == face - 1 else S[4] if x == 2 else S[2] if x == 13 else S[3])
    c.p(2, y + 1, M[2]); c.p(1, y + 2, M[2]); c.p(2, y + 2, M[1])
def bargate(o):
    c = C(); gatepost(c, -13, 9)
    if not o:
        for x, t in ((5, 5), (6, 4), (7, 2), (8, 4), (9, 3), (10, 1)):   # three planks' tops
            for y in range(-3, 14): c.p(x, y, W[t - ((y * 3 + x) % 11 == 0 and t > 1)])
        for y in (0, 9): c.r(4, y, 8, 1, IR[3]); c.r(4, y + 1, 8, 1, IR[1]); c.p(6, y, '#abacb2'); c.p(9, y, IR[2])
        for y in range(-2, 13): c.p(1, y, W[5]); c.p(2, y, W[4]); c.p(3, y, W[1])   # the bar
        c.r(1, -2, 3, 1, W[5]); c.r(1, 12, 3, 1, W[1])
        for y in (3, 7): c.r(0, y, 5, 1, IR[3]); c.r(0, y + 1, 5, 1, IR[0])
        c.p(4, 5, IR[0])
    gatepost(c, 12, 3)
    if o:
        for x in range(-13, 3):                                          # the leaf's face, boards uneven along the top
            b = (x + 13) // 4; f = (x + 13) % 4; tpy = -10 + (1, 0, 1, 0)[b]
            for y in range(tpy, 3): c.p(x, y, W[0] if y == 2 else W[1] if f == 3 else W[5] if y == tpy else W[(4, 3, 3)[f] - ((x * 5 + y * 3) % 9 == 0)])
        for y in (-7, -1): c.r(-12, y, 15, 1, IR[3]); c.r(-12, y + 1, 15, 1, IR[0]); [c.p(x, y, '#abacb2') for x in (-11, -7, -3, 1)]
        c.r(-12, -4, 2, 1, IR[2]); c.p(-12, -3, IR[1]); c.p(-11, -3, IR[2])
        c.r(-14, 11, 13, 1, W[5]); c.r(-14, 12, 13, 1, W[3]); c.r(-14, 13, 13, 1, W[0]); c.p(-14, 11, W[4]); c.p(-9, 11, W[3]); c.p(-5, 12, W[2])
    add('bar_' + ('open' if o else 'shut'), c, [[-13, 3, 14, 2]] if o else [[11, 2, 3, 10]])
bargate(0); bargate(1)

shrine(); censer(0); censer(1); well(); ring(); bell(); torn(); pack(); shovel()
for v in range(3): banner(v); grave(v)
bannerv(0); bannerv(1)
# five banners, picked by (x*7+y*3)%13: 14,3 -> 3; 22,3 -> 7; 32,3 -> 12 hang on the north wall; 10,13 -> 5 and 44,10 -> 0 lie on the side walls
B = ['o3_ch_banner_a'] * 13; B[7] = 'o3_ch_banner_b'; B[12] = 'o3_ch_banner_c'; B[5] = 'o3_ch_bannerv_a'; B[0] = 'o3_ch_bannerv_b'; USE['chapel/banner'] = B
walls = {}
for m in range(16):
    for v in range(4):
        c = wall(m & 1, m >> 1 & 1, m >> 2 & 1, m >> 3 & 1, v); xs = [x for x, _ in c]; ys = [y for _, y in c]
        walls[f'{m:x}{v}'] = c
cols = sorted({q for c in walls.values() for q in c.values()}); WL = {k: LET[i] for i, k in enumerate(cols)}
def rows(c):
    x0, y0 = min(x for x, _ in c), min(y for _, y in c)
    return dict(rows=[''.join(WL[c[(x, y)]] if (x, y) in c else '.' for x in range(x0, max(x for x, _ in c) + 1)) for y in range(y0, max(y for _, y in c) + 1)], ox=x0, oy=y0)
with open(os.path.join(ROOT, 'js/data/o3_chapel.js'), 'w') as f:
    f.write("// OLD3 props, made by tools/old3/chapel.py (do not hand-edit). Format: see js/data/d1p_tables.js and d1Prop in js/area.js.\n'use strict';\n")
    for k, t in OUT.items(): f.write('D1SET.' + k + '=' + json.dumps(t, separators=(',', ':')) + ';\n')
    for k, l in USE.items(): f.write('O3USE[' + json.dumps(k) + ']=' + json.dumps(l, separators=(',', ':')) + ';\n')
    f.write('// the low chapel wall: one tile per shape (hex: 1 north, 2 south, 4 east, 8 west carry on) and variant 0-3; o3_ch_dug_a/b/c are the dug graves (a tile)\n')
    f.write('const O3WALL=' + json.dumps({'pal': {v: k for k, v in WL.items()}, 'walls': {k: rows(c) for k, c in walls.items()}}, separators=(',', ':')) + ';\n')
