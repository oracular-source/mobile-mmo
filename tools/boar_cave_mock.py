"""Boar cave, inside: pilot mock-up (Art 2, Dec 20; owner picked inside feel "C").

A still picture drawn pixel by pixel at game size (1 image px = 1 game px, tiles 16 px), for the owner to OK the
look before anything is built. Not game code.

  python3 tools/boar_cave_mock.py      ->  /tmp/boarmock2/room.png (1x), room_x3.gif / room_x3.png (3x, nearest pixel),
                                           rocks_x4.png (pillar + two boulders cut from the room at true light, 4x)

Round 2 (owner, Dec 20): pillars are solid packed earth-and-rock (layers, bedded stones), not twisted roots; boulders are
broken angular rock with flat faces (they read as pillows); back of the room a step darker; boars keep the game's red
eyes; 3 normal boars (a pair west, a single east); the two back pillars moved down and inward toward the middle.

The room: one big dirt burrow, about 2/3 of Gnawbone's den. The way in is at the bottom (south): daylight seeps in
from the mouth and fades, so the back (north), where the boss sleeps, is dim. No torches, no glow caps, no glowing eyes.
Solid things to bait the charging boss into: 3 thick earth pillars (floor to ceiling) and 4 boulders, open floor between.

Colours and wall recipe follow the game: the AP table and paintEarthWalls in js/area.js (soil face 10 px, dark foot line,
lit lip, wavy darker layer, damp shadow at the foot, hanging roots), the earth tint (amb 0.34, darkness colour 6,8,8),
the boar sprite and palette from REDO_SPR / REDO_PAL in js/data/sprites.js, the player lifted from a true-light film still.

References (technique only, nothing copied; searches "pixel art cave interior top down roots dirt",
"pixel art top down cave entrance light dark interior", "video game boar den burrow interior"):
 1. Light from a cave mouth is drawn as a wedge/pool that widens inward from the opening and falls off with distance,
    rather than an even ambient; the far end stays readable as silhouettes (edges and rims), not detail.
 2. Big solid props are shaded as a few large flat planes (lit top, mid body, dark base, contact shadow) so they read
    as boulders against busy ground texture; small pebbles/specks stay 1-2 px so the two never blur together
    (the owner's "cobblestone, not boulders" note on Cave Hill).
 3. Roots as 1-2 px strands with a one-sided highlight, braided into a thick trunk with dark gaps between strands,
    flaring into tendrils where they meet floor and ceiling, so a pillar reads as "roots", not a tree or a stone column.
"""
import math, os, random, re, json
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = '/tmp/boarmock2'
T = 16
TW, TH = 18, 14            # picture size in tiles
W, H = TW * T, TH * T
EARTH_FACE = 10

def hx(h):
    h = h.lstrip('#'); return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))

# --- colours (AP in js/area.js) ---
AP = dict(out='#0b0a0f', cave=['#3a3127', '#362e25', '#3e3429', '#332b22'], caveHi='#4c4032', caveDk='#1f1a15',
          mud='#28241b', mudDk='#1c1a14', earth='#0e0b09', earthHi='#2a221a', earthFace='#57442f', earthFace2='#3e3024',
          root='#5a4632', rootHi='#7a6248', bould='#5a5a55', bouldHi='#7c7b73', bouldDk='#36362f', bouldDk2='#2a2a25',
          pebble='#8a7460', straw='#8a7848', strawDk='#5e5034', strawHi='#a89460', leafDk='#3e3324', leaf='#4f3f26',
          gg=['#222a1e', '#242c20', '#28301f', '#262c20'], ggTuft='#33402c', path='#5a4c3d', pathHi='#6e5a48')
for k, v in list(AP.items()):
    AP[k] = [hx(c) for c in v] if isinstance(v, list) else hx(v)

rnd = random.Random(20)
def ah(x, y, s):  # stable hash 0..1 per pixel
    n = (x * 374761393 + y * 668265263 + s * 2246822519) & 0xffffffff
    n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff
    return ((n ^ (n >> 16)) & 0xffff) / 65535.0

def vnoise(x, y, sc, s):  # smooth value noise
    gx, gy = x / sc, y / sc; x0, y0 = math.floor(gx), math.floor(gy); fx, fy = gx - x0, gy - y0
    fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    a, b, c, d = ah(x0, y0, s), ah(x0 + 1, y0, s), ah(x0, y0 + 1, s), ah(x0 + 1, y0 + 1, s)
    return (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy

# ---------------- the room shape ----------------
CX, CY = 9.0 * T, 6.4 * T    # room centre (px)
RX, RY = 6.8 * T, 4.3 * T    # half sizes
MOUTH_X = 9.0 * T            # the passage out, south

def is_floor(px, py):
    w = (vnoise(px, py, 22, 3) - 0.5) * 0.34 + (vnoise(px, py, 7, 4) - 0.5) * 0.10
    dx, dy = (px - CX) / RX, (py - CY) / RY
    # a slightly lumpy burrow: squarer at the back, a bulge to the west
    d = (abs(dx) ** 2.3 + abs(dy) ** 2.2) ** (1 / 2.2) - 0.06 * math.exp(-((px - 3.5 * T) ** 2 + (py - 7 * T) ** 2) / (900))
    if d + w < 1.0: return True
    # the way in: a passage from the room to the bottom edge, widening a little toward the outside
    if py > CY + RY * 0.6:
        half = 1.35 * T + (py - 11 * T) * 0.12 + (vnoise(px, py, 9, 5) - 0.5) * 6
        if abs(px - MOUTH_X - (py - 11 * T) * 0.08) < half: return True
    return False

M = [[0 if is_floor(x, y) else 1 for x in range(W)] for y in range(H)]
def wall(x, y):
    if x < 0 or x >= W or y < 0: return 1
    if y >= H: return 0 if abs(x - MOUTH_X) < 2 * T else 1
    return M[y][x]

# ---------------- light: daylight from the mouth only ----------------
AMB_BACK, DARK = 0.15, (6, 8, 8)   # earth tint darkness colour; back of the room much darker than the game's 0.34
SUN = (1.0, 0.97, 0.90)            # pale daylight
def light(px, py):
    sx, sy = MOUTH_X, H + 4
    dx, dy = px - sx, py - sy
    dist = math.hypot(dx, dy)
    ang = abs(math.atan2(dx, -dy))                     # 0 = straight up into the room
    cone = max(0.0, 1 - (ang / 1.05) ** 2)             # a soft wedge spreading in
    fall = math.exp(-(dist / 75.0) ** 1.3)
    spill = 0.06 * math.exp(-dist / 120.0)             # bounce light softening the whole front half
    t = max(0.0, min(1.0, (8 * T - py) / (4.5 * T))); back = 0.09 * t * t * (3 - 2 * t)   # round 2: a step darker at the back only
    L = AMB_BACK + 1.25 * fall * (0.3 + 0.7 * cone) + spill - back
    if py > H - 16: L += (py - (H - 16)) / 16 * 0.35   # the mouth itself: open daylight
    return min(1.6, L)

def shade(c, L):
    return tuple(max(0, min(255, int(round(c[i] * L * SUN[i] + DARK[i] * max(0.0, 1 - L))))) for i in range(3))

img = Image.new('RGB', (W, H))
P = img.load()
base = [[AP['earth'] for _ in range(W)] for _ in range(H)]   # unlit colours; lit at the end per pixel

def put(x, y, c):
    if 0 <= x < W and 0 <= y < H: base[y][x] = c

# ---------------- floor: trampled dirt and mud ----------------
for y in range(H):
    for x in range(W):
        if M[y][x]: continue
        n = vnoise(x, y, 11, 7); r = ah(x // 2, y // 2, 8)   # 2x2 clumps, the game's ground grain
        c = AP['cave'][int(r * 4) % 4]
        if n < 0.30: c = AP['mud'] if ah(x, y, 9) < 0.85 else AP['mudDk']        # trampled mud patches
        elif n > 0.72 and ah(x, y, 10) < 0.25: c = AP['caveHi']
        if ah(x, y, 11) < 0.012: c = AP['caveDk']
        if y > H - 12 and abs(x - MOUTH_X) < 3 * T:                               # outside: a little grass at the mouth
            if ah(x // 2, y // 2, 12) < (y - (H - 12)) / 14: c = AP['gg'][int(ah(x, y, 13) * 4)]
            if ah(x, y, 14) < 0.05 and y > H - 7: c = AP['ggTuft']
        base[y][x] = c

def floor_ok(x, y, pad=0):
    return all(not wall(x + dx, y + dy) for dx in (-pad, 0, pad) for dy in (-pad, 0, pad))

# rooted-up ground: short furrows (dark trench with a lit kicked-up lip above)
furrows = [(4.2, 8.2, 10), (6.3, 5.3, 8), (11.8, 5.9, 12), (13.6, 8.6, 9), (8.2, 9.6, 7), (10.6, 7.6, 6), (3.6, 4.8, 7), (15.2, 6.2, 6)]
for fx, fy, ln in furrows:
    x0, y0 = int(fx * T), int(fy * T); slope = (ah(x0, y0, 15) - 0.5) * 0.5
    for i in range(ln):
        x, y = x0 + i, y0 + int(i * slope)
        if not floor_ok(x, y, 2): continue
        put(x, y, AP['caveDk']); put(x, y + 1, AP['mudDk'] if i % 3 else AP['caveDk'])
        put(x, y - 1, AP['caveHi'] if ah(x, y, 16) < 0.7 else AP['pebble'])
        if ah(x, y, 17) < 0.3: put(x, y - 2, AP['caveHi'])
# hoof prints in the mud: little split pairs
for i in range(70):
    x, y = int(ah(i, 1, 18) * W), int(ah(i, 2, 18) * H)
    if not floor_ok(x, y, 2) or y > H - 20: continue
    put(x, y, AP['mudDk']); put(x + 2, y, AP['mudDk']); put(x, y + 1, AP['caveDk']); put(x + 2, y + 1, AP['caveDk'])
# specks and pebbles (kept 1 px so they never compete with the boulders)
for i in range(160):
    x, y = int(ah(i, 3, 19) * W), int(ah(i, 4, 19) * H)
    if floor_ok(x, y, 1): put(x, y, AP['pebble'] if ah(i, 5, 19) < 0.4 else AP['caveHi'])

# straw and leaf beds (the boars sleep here): an oval of crossed strands, darker trodden middle
def nest(cx, cy, rw, rh, s):
    for y in range(-rh - 1, rh + 2):
        for x in range(-rw - 1, rw + 2):
            d = x * x / (rw * rw) + y * y / (rh * rh)
            if d > 1.05: continue
            px, py = cx + x, cy + y
            r = ah(px, py, s)
            if d < 0.35: c = AP['strawDk'] if r < 0.6 else AP['leafDk']
            elif d < 0.8: c = AP['straw'] if r < 0.45 else AP['strawDk'] if r < 0.75 else AP['leaf']
            else: c = AP['strawDk'] if r < 0.5 else (AP['leaf'] if r < 0.8 else None)
            if c: put(px, py, c)
    for i in range(rw + rh):  # loose strands sticking out
        a = ah(i, s, 21) * math.tau; L = 2 + int(ah(i, s, 22) * 4)
        x0, y0 = cx + math.cos(a) * rw * 0.9, cy + math.sin(a) * rh * 0.9
        for k in range(L):
            put(int(x0 + math.cos(a) * k), int(y0 + math.sin(a) * k * 0.5), AP['strawHi'] if k == 0 else AP['straw'])

NESTS = [(9.0, 3.4, 22, 8), (4.6, 8.0, 12, 4), (14.2, 8.0, 8, 3)]
for i, (tx, ty, rw, rh) in enumerate(NESTS): nest(int(tx * T), int(ty * T), rw, rh, 30 + i)

# ---------------- walls: one shape, soil face, rims (paintEarthWalls recipe) ----------------
down = [[0] * W for _ in range(H)]
for x in range(W):
    n = 255
    for y in range(H - 1, -1, -1):
        if not M[y][x]: n = 0; continue
        n = 255 if n >= EARTH_FACE else n + 1
        down[y][x] = n if n <= EARTH_FACE else 0
def N1(x, y): return vnoise(x, y, 6, 40)
for y in range(H):
    for x in range(W):
        if not wall(x, y):
            if wall(x, y - 1) and y > 0 and ah(x, y, 41) < 0.8: put(x, y, hx('#241e17'))
            elif y > 1 and wall(x, y - 2) and ah(x, y, 42) < 0.4: put(x, y, hx('#2a231b'))
            continue
        k = down[y][x]
        if k:
            if k == 1: c = AP['out']
            elif k == EARTH_FACE: c = hx('#46382a')
            else:
                r = ah(x, y, 43); band = 5 + round((N1(x * 3 + 16, y + 16) - 0.5) * 4)
                c = hx('#33281e') if k == band else AP['earthFace'] if r < 0.05 else hx('#241c15') if r < 0.09 else hx('#4a3b2b') if (k > 7 and r < 0.5) else AP['earthFace2']
            put(x, y, c); continue
        if y > 0 and not wall(x, y - 1): c = AP['earthHi']
        elif y > 1 and not wall(x, y - 2): c = AP['out']
        elif not wall(x - 1, y) or not wall(x + 1, y): c = hx('#1f1913')
        else: c = hx('#211b15') if ah(x, y, 44) < 0.02 else AP['earth']
        put(x, y, c)

def foot_at(x, y0, y1):  # the last wall pixel above the floor with a full face over it
    for y in range(y0, min(y1, H - 1)):
        if wall(x, y) and not wall(x, y + 1):
            if all(wall(x, y - s) for s in range(1, EARTH_FACE)): return y
            return -1
    return -1

# roots hanging out of the face (more than the rat tunnel: this is a burrow under the woods), stones in the soil
for x in range(2, W - 2, 3):
    f = foot_at(x, 0, H - 30)
    if f < 0 or ah(x, 0, 45) < 0.35: continue
    top = f - EARTH_FACE + 1; ln = 4 + int(ah(x, 1, 45) * 9); jog = 1 if ah(x, 2, 45) < 0.5 else -1
    for s in range(ln):
        xx = x + (jog if s > ln // 2 else 0)
        put(xx, top + s, AP['rootHi'] if s == ln - 1 or (s % 4 == 0) else AP['root'])
        if s > 2 and ah(x, s, 46) < 0.12: put(xx + jog, top + s, AP['root'])   # a side hair
    if ah(x, 3, 45) < 0.25:
        sx = x + 1; put(sx, f - 6, AP['out']); put(sx + 1, f - 6, AP['out']); put(sx, f - 5, AP['bouldDk']); put(sx + 1, f - 5, AP['bould'])
# roots snaking across the dark wall tops (the ceiling seen from above), so the burrow reads as "under the trees"
def snake(x, y, ln, s):
    a = ah(s, 0, 47) * math.tau
    for i in range(ln):
        a += (ah(s, i, 48) - 0.5) * 0.7
        x += math.cos(a); y += math.sin(a) * 0.6
        xi, yi = int(x), int(y)
        near = any(not wall(xi + ox, yi + oy) for ox in (-14, 0, 14) for oy in (-10, 0, 14))
        if near and wall(xi, yi) and down[min(H - 1, max(0, yi))][min(W - 1, max(0, xi))] == 0 and wall(xi, yi + 2):
            put(xi, yi, AP['earthFace2'] if i % 5 else AP['root'])
for s in range(26):
    snake(ah(s, 9, 49) * W, ah(s, 8, 49) * H, 18 + int(ah(s, 7, 49) * 20), s)

# ---------------- props, drawn back to front ----------------
props = []   # (foot y, draw fn)

def in_poly(x, y, pts):
    inside = False
    for i in range(len(pts)):
        (x1, y1), (x2, y2) = pts[i], pts[i - 1]
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1: inside = not inside
    return inside

def lerp_line(pts, x):  # y of a piecewise straight line at x
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        if x1 <= x <= x2: return y1 + (y2 - y1) * (x - x1) / max(1e-6, x2 - x1)
    return pts[0][1] if x < pts[0][0] else pts[-1][1]

def boulder(cx, cy, rw, hgt, s, shape=0):
    """A big broken rock (round 2, owner: the round domes read as pillows). An angular silhouette of straight cuts, and
    three flat faces with hard edges: a lit top face, a mid front face, a dark right side face, a darker band where it
    sits in the dirt. A bright 1 px rim along the top face's front edge sells the hard edge. A crack or two, chips at
    the foot, a contact shadow and dirt banked against it."""
    j = lambda i, k: (ah(i, k, s) - 0.5) * 3
    shapes = [  # silhouettes as fractions of (rw, hgt), going round from the bottom left; a few kinds so they differ
        [(-1.0, 0), (-1.05, -0.42), (-0.72, -0.86), (-0.12, -1.0), (0.48, -0.92), (0.92, -0.58), (1.0, -0.2), (0.9, 0)],
        [(-1.0, 0), (-0.9, -0.55), (-0.45, -0.95), (0.25, -1.0), (0.8, -0.78), (1.02, -0.35), (0.95, 0)],
        [(-0.95, 0), (-1.02, -0.3), (-0.8, -0.72), (-0.3, -0.92), (0.05, -1.0), (0.62, -0.88), (1.0, -0.45), (0.98, 0)],
    ][shape]
    pts = [(cx + fx * rw + j(i, 1), cy + fy * hgt + (j(i, 2) if fy < -0.1 else 0)) for i, (fx, fy) in enumerate(shapes)]
    ridge = [(cx - rw - 2, cy - hgt * (0.42 + ah(1, s, 90) * 0.1)), (cx - rw * 0.35, cy - hgt * (0.55 + ah(2, s, 90) * 0.08)),
             (cx + rw * 0.3, cy - hgt * (0.5 + ah(3, s, 90) * 0.1)), (cx + rw + 2, cy - hgt * (0.32 + ah(4, s, 90) * 0.1))]
    split = rw * (0.25 + ah(5, s, 90) * 0.2)       # front face | side face, leaning right as it goes down
    def face(x, y):
        rx, ry = lerp_line(ridge, x), cx + split + (y - (cy - hgt)) * 0.18
        if y < rx: return 'top'
        if x > ry: return 'side'
        return 'front'
    def draw():
        for y in range(0, 3):  # contact shadow, pushed right (light from the top left)
            for x in range(-rw, rw + 5):
                if (x - 2) ** 2 / ((rw + 2) ** 2) + y * y / 5 <= 1: put(cx + x, cy + y + 1, AP['mudDk'])
        inside = {(x, y) for y in range(cy - hgt - 3, cy + 1) for x in range(cx - rw - 3, cx + rw + 4) if in_poly(x + 0.5, y + 0.5, pts)}
        for (x, y) in inside:
            edge = any((x + ox, y + oy) not in inside for ox, oy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            if edge: put(x, y, AP['out']); continue
            f = face(x, y)
            base_band = y >= cy - 2
            if f == 'top':
                c = AP['bouldHi'] if ah(x, y, s + 5) > 0.06 else AP['bould']
                if face(x, y + 1) != 'top': c = hx('#97968a')                 # the hard front edge catches the light
                if x > cx + rw * 0.55: c = AP['bould']                         # top face turning away at the right
            elif f == 'front':
                c = AP['bould'] if ah(x // 2, y, s + 6) > 0.12 else hx('#4c4c47')
                if base_band: c = AP['bouldDk']
            else:
                c = AP['bouldDk'] if ah(x // 2, y, s + 7) > 0.1 else AP['bouldDk2']
                if base_band: c = AP['bouldDk2']
            put(x, y, c)
        # side face's front edge: a darker crease where front meets side
        for y in range(cy - hgt, cy):
            x = int(round(cx + split + (y - (cy - hgt)) * 0.18))
            if (x, y) in inside and face(x, y) != 'top' and (x + 1, y) in inside and (x - 1, y) in inside: put(x, y, AP['bouldDk2'])
        # cracks: a dark zigzag with a lit pixel on its upper-left side
        for k in range(1 + (rw > 12)):
            x = cx + int((ah(k, s, 91) - 0.6) * rw * 0.9); y = int(lerp_line(ridge, x)) - 3 - int(ah(k, s, 92) * 3)
            for i in range(6 + int(ah(k, s, 93) * 6)):
                if (x, y) not in inside or (x, y + 1) not in inside: break
                put(x, y, AP['bouldDk2'])
                if (x - 1, y) in inside and face(x - 1, y) != 'side': put(x - 1, y, hx('#97968a') if face(x - 1, y) == 'top' else AP['bouldHi'])
                y += 1
                if ah(k, i, s + 94) < 0.4: x += 1 if ah(k, i, s + 95) < 0.6 else -1
        # chips and broken bits at the foot: little angular stones, each with its own edge and shadow
        for i in range(2 + (rw > 13)):
            side = -1 if i % 2 == 0 else 1
            w = 2 + int(ah(i, s, 98) * 2)
            x = (cx - rw - w - int(ah(i, s, 96) * 3)) if side < 0 else (cx + rw + 1 + int(ah(i, s, 96) * 3)); y = cy + int(ah(i, s, 97) * 2)
            for xx in range(w): put(x + xx, y + 1, AP['out']); put(x + xx, y, AP['bouldDk']); put(x + xx, y - 1, AP['bouldHi'] if xx < w - 1 else AP['bould'])
            for yy in (y - 1, y): put(x - 1, yy, AP['out']); put(x + w, yy, AP['out'])
            for xx in range(1, w): put(x + xx - (side > 0), y - 2, AP['out'])
        # dirt banked against the foot in a few clumps (a dotted row read as a rail)
        for k in range(3 + (rw > 12)):
            x0 = cx - rw + 2 + int((k + ah(k, s, 2)) * (2 * rw - 4) / (3 + (rw > 12))); w = 3 + int(ah(k, s, 3) * 3)
            for x in range(x0, x0 + w):
                put(x, cy, AP['cave'][2] if ah(x, cy, s + 4) < 0.6 else AP['caveHi'])
                if x0 < x < x0 + w - 1: put(x, cy - 1, AP['caveHi'] if x < x0 + 2 else AP['cave'][2])
    props.append((cy, draw))

def earth_pillar(cx, cy, s, h=None):
    """A solid pillar of packed earth and rock (round 2, owner: the root braid read as "good pillars for dirt or rocks",
    so make them that). Chunky layers of packed dirt stacked up, each layer jutting a pixel in or out so the edges step
    like a cut bank; lit left, dark right, black outline; stones bedded in the layers; flaring wide where it meets floor
    and ceiling; one or two roots poking out; the top dissolving into the ceiling dark."""
    hgt = h or 44; half = 8
    # layers: (height, edge jut left, edge jut right, tone)
    layers, y = [], 0
    i = 0
    while y < hgt + 4:
        lh = 2 + int(ah(i, s, 100) * 7)
        layers.append((y, lh, int(round((ah(i, s, 101) - 0.5) * 5)), int(round((ah(i, s, 102) - 0.5) * 5)), ah(i, s, 103)))
        y += lh; i += 1
    def layer_at(dy):
        for L in layers:
            if L[0] <= dy < L[0] + L[1]: return L
        return layers[-1]
    def edges(dy):  # dy = height above the foot
        t = dy / hgt
        foot = (1 - t / 0.25) ** 2 * (t < 0.25); top = max(0, t - 0.7) ** 2 * 70
        L = layer_at(dy); n = (vnoise(cx, cy - dy, 3, s) - 0.5) * 2      # a little crumble row to row
        return int(round(cx - half - foot * 8 - top + L[2] + n)), int(round(cx + half + foot * 5 + top * 0.8 + L[3] - n))
    def draw():
        before = [row[:] for row in base]
        for y in range(-2, 3):   # contact shadow
            for x in range(-half - 9, half + 12):
                if (x - 2) ** 2 / ((half + 9) ** 2) + y * y / 6 <= 1: put(cx + x, cy + y + 1, AP['mudDk'])
        for dy in range(0, hgt + 1):
            yy = cy - dy; xl, xr = edges(dy)
            for x in range(xl, xr + 1):
                dw = dy + int(round((vnoise(x, 0, 5, s + 3) - 0.5) * 4))   # wavy, uneven seams, not planks
                L = layer_at(dw); top_row = dw == L[0] + L[1] - 1; bot_row = dw == L[0]
                u = (x - xl) / max(1, xr - xl)
                if x in (xl, xr): put(x, yy, AP['out']); continue
                if u < 0.2: c = AP['earthFace'] if ah(x, yy, s + 10) > 0.15 else hx('#4a3b2b')
                elif u < 0.6: c = hx('#4a3b2b') if (L[4] > 0.45) else AP['earthFace2']
                elif u < 0.84: c = AP['earthFace2'] if L[4] > 0.3 else hx('#33281e')
                else: c = hx('#241c15')
                if bot_row and dy > 0 and ah(x // 3, L[0], s + 12) > 0.2: c = hx('#241c15') if u > 0.5 else hx('#33281e')   # seam (broken)
                elif top_row and u < 0.75: c = AP['pathHi'] if u < 0.25 else AP['earthFace']    # its lit lip
                if ah(x, yy, s + 11) < 0.05: c = hx('#241c15')                                    # grit
                put(x, yy, c)
            # where a layer juts past the one above, its top gets a lit ledge
            if dy > 0:
                pxl, pxr = edges(dy + 1) if dy < hgt else (xl, xr)
                for x in range(xl + 1, min(pxl, xr) + 1):
                    if x < xr: put(x, yy - 0, AP['pathHi'])
        mine = {(x, y) for y in range(H) for x in range(W) if base[y][x] is not before[y][x]}
        # stones bedded in the layers
        for k in range(9):
            dy = 3 + int(ah(k, s, 104) * (hgt - 14)); xl, xr = edges(dy)
            w, hh = 3 + int(ah(k, s, 106) * 4), 2 + int(ah(k, s, 107) * 3)
            sx = xl + int(ah(k, s, 105) * max(1, xr - xl - w + 3)) - 1; sy = cy - dy   # some sit proud of the edge
            for y in range(hh):
                for x in range(w):
                    if (x in (0, w - 1)) and (y in (0, hh - 1)): continue
                    c = AP['bouldHi'] if (y == 0 and x < w - 1) else AP['bouldDk'] if (x == w - 1 or y == hh - 1) else AP['bould']
                    if sx + x >= cx + 3: c = AP['bouldDk'] if c != AP['bouldDk'] else AP['bouldDk2']   # shaded side
                    put(sx + x, sy + y, c)
            for x in range(1, w - 1): put(sx + x, sy + hh, AP['out']); put(sx + x, sy - 1, AP['out'] if ah(x, k, s) < 0.5 else base[sy - 1][sx + x])
            for y in range(1, hh - 1): put(sx - 1, sy + y, AP['out']); put(sx + w, sy + y, AP['out'])
        # a root or two poking out of the side and hanging a little
        for k in range(2):
            side = -1 if k == 0 else 1; dy = int(hgt * (0.3 + 0.35 * ah(k, s, 108))); xl, xr = edges(dy)
            x = xl if side < 0 else xr; y = cy - dy
            for i in range(3 + int(ah(k, s, 109) * 3)):
                x += side; put(x, y, AP['root']); put(x, y - 1, AP['out']); put(x, y + 1, AP['out'])
            for i in range(2 + int(ah(k, s, 110) * 3)):
                y += 1; put(x, y, AP['root'] if i % 2 else AP['rootHi']); put(x + side, y, AP['out'])
        # crumbs and clods fallen at the foot
        for k in range(10):
            x = cx + int((ah(k, s, 111) - 0.5) * (half * 2 + 20)); y = cy - 1 + int(ah(k, s, 112) * 4)
            if (x, y) in mine and abs(x - cx) < half + 4: continue
            put(x, y, AP['earthFace'] if ah(k, s, 113) < 0.5 else AP['caveHi']); put(x + 1, y, AP['earthFace2']); put(x, y + 1, AP['out'])
        # the top dissolves into the ceiling dark (only the pillar's own pixels)
        for y in range(-hgt - 1, -hgt + 18):
            for x in range(-half - 24, half + 25):
                X, Y = cx + x, cy + y
                if (X, Y) not in mine: continue
                f = max(0.0, min(1.0, ((-hgt + 18) - y) / 19 + (vnoise(X, 0, 3, 58) - 0.5) * 0.5))
                if f <= 0: continue
                if ah(X, Y, 52) < f * f: put(X, Y, AP['earth'] if f > 0.75 else hx('#1a140f'))
                else: put(X, Y, tuple(int(base[Y][X][i] * (1 - 0.6 * f) + AP['earth'][i] * 0.6 * f) for i in range(3)))
    props.append((cy, draw))

# boulders (foot x,y in tiles, half width, height px, shape) and pillars (foot x,y in tiles, height); open lanes between
BOULDERS = [(3.6, 5.9, 14, 18, 0), (14.7, 6.3, 13, 19, 1), (6.4, 9.5, 14, 16, 2), (12.4, 9.8, 13, 16, 0)]
PILLARS = [(6.6, 5.5, 46), (11.9, 5.2, 46), (10.4, 7.0, 46)]
for i, (tx, ty, rw, hg, sh) in enumerate(BOULDERS): boulder(int(tx * T), int(ty * T), rw, hg, 60 + i, sh)
boulder(int(3.6 * T) + 17, int(5.9 * T) + 3, 6, 7, 80, 1); boulder(int(12.4 * T) - 17, int(9.8 * T) + 2, 5, 6, 81, 2)   # broken-off pieces
for i, (tx, ty, h) in enumerate(PILLARS): earth_pillar(int(tx * T), int(ty * T), 70 + i, h)

# ---------------- --export: the room's props into the game as pictures (BOAR1 build, Dec 20) ----------------
# Each pillar, boulder (with its broken-off piece) and straw bed is drawn alone on an empty picture and written to
# js/data/boarcave_props.js in the game's own coordinates for js/data/maps/boar_cave.js (same tiles as this mock: the map
# is this room, rows 0-13, plus the slope out at the bottom). Each picture is placed from its object's footprint
# top-left, so it sits exactly where the approved mock put it. The flat contact shadows (mudDk under the foot) become
# see-through shadow so the game's floor shows through; everything else is unlit full colour (the game lights it).
# The furrows, hoof prints and specks become one flat floor picture (`floor`), painted into the ground.
EXPORT = '--export' in __import__('sys').argv
if EXPORT:
    import sys as _s; _s.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import picdata
    def _alone(fn):
        global base
        base = [[None] * W for _ in range(H)]
        fn(); px = {(x, y): base[y][x] for y in range(H) for x in range(W) if base[y][x] is not None}
        return px
    # object footprints (tile x, y, w, h) for each prop, in the order they were added to props
    # (the two broken-off pieces, props 4 and 5, go into the picture of the boulder they broke from: 0 and 3)
    FOOT = [('boulder0', 3, 5, 2, [4]), ('boulder1', 14, 6, 2, []), ('boulder2', 5, 9, 2, []), ('boulder3', 11, 9, 2, [5]),
            ('pillar0', 6, 5, 2, [6]), ('pillar1', 11, 5, 2, [7]), ('pillar2', 9, 6, 2, [8])]
    pics = {}
    for name, tx, ty, tw, more in FOOT:
        i = int(name[-1]) if name.startswith('boulder') else None
        parts = [props[i]] if i is not None else []
        parts += [props[j] for j in more]
        px = {}; cy = parts[0][0]
        for pcy, fn in parts:
            for k, v in _alone(fn).items():
                if v == AP['mudDk'] and k[1] >= pcy - 1 and k in px: continue   # a shadow never covers the rock beside it
                px[k] = v
        out = {}
        for (x, y), c in px.items():
            a = 255
            if c == AP['mudDk'] and y >= cy - 1: c, a = (0, 0, 0), 92          # contact shadow: see-through
            out[(x - tx * T, y - ty * T)] = tuple(c) + (a,)
        pics[name] = picdata.encode(out)
    # the straw beds: the boss's (summon spot) and the two boars' nests, each its own object
    for name, (ntx, nty, rw, rh), (tx, ty) in zip(['bed', 'nest0', 'nest1'], NESTS, [(8, 3), (4, 8), (13, 8)]):
        px = _alone(lambda: nest(int(ntx * T), int(nty * T), rw, rh, 30 + NESTS.index((ntx, nty, rw, rh))))
        pics[name] = picdata.encode({(x - tx * T, y - ty * T): tuple(c) + (255,) for (x, y), c in px.items()})
    open(os.path.join(ROOT, 'js/data/boarcave_props.js'), 'w').write(picdata.js('BOARCAVE_PROPS', pics,
        'The boar cave room\'s props (BOAR1, room round 2, owner Dec 20): pictures written by tools/boar_cave_mock.py --export. Do not edit by hand.'))
    print('wrote js/data/boarcave_props.js:', ', '.join('%s %dx%d' % (k, v['w'], v['h']) for k, v in pics.items()))
    # the tile map this room becomes: E wall, d floor (a tile is floor when most of it is), for js/data/maps/boar_cave.js
    for ty in range(TH):
        print("    '" + ''.join('d' if sum(1 - M[y][x] for y in range(ty * T, ty * T + T) for x in range(tx * T, tx * T + T)) > T * T // 2 else 'E' for tx in range(TW)) + "',")
    _s.exit(0)

# ---------------- creatures ----------------
src = open(os.path.join(ROOT, 'js/data/sprites.js')).read()
redo = json.loads(re.search(r'const REDO_SPR=(\{.*?\});\n', src).group(1))
pal = json.loads(re.search(r'const REDO_PAL=(\{.*?\});\n', src).group(1))
BOAR, BOARSTEP = redo['boar'], redo['boarstep']
BPAL = {k: hx(v) for k, v in pal['boar'].items()}

def sprite_pixels(rows, flip=False):
    out = []
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch == '.': continue
            out.append(((len(row) - 1 - x) if flip else x, y, ch))
    return out, len(rows[0]), len(rows)

def upscale_15(rows):
    """Placeholder boss: the boar redrawn at 1.5x by doubling every other pixel, then the outline thinned back to 1 px
    where doubling made it thick, and the tusks lengthened a pixel."""
    src_w, src_h = len(rows[0]), len(rows)
    mapx = [i * 2 // 3 for i in range(int(src_w * 1.5))]
    mapy = [i * 2 // 3 for i in range(int(src_h * 1.5))]
    g = [[rows[sy][sx] for sx in mapx] for sy in mapy]
    h, w = len(g), len(g[0])
    for y in range(1, h - 1):
        for x in range(1, w - 1):
            if g[y][x] != 'k': continue
            nb = [g[y - 1][x], g[y + 1][x], g[y][x - 1], g[y][x + 1]]
            if '.' in nb: continue
            body = [c for c in nb if c not in 'k.']
            if body: g[y][x] = body[0]
    return [''.join(r) for r in g]

BOSS = upscale_15(BOAR)

def draw_sprite(rows, fx, fy, flip=False, pal=BPAL, shadow=True):
    """Foot at (fx, fy); lit by the light at its feet (no glow: eyes take the room light like everything else)."""
    pix, w, h = sprite_pixels(rows, flip)
    ox, oy = fx - w // 2, fy - h + 1
    L = light(fx, fy)
    if shadow:
        for x in range(-w // 2 + 1, w // 2):
            for y in (0, 1):
                if (x / (w / 2)) ** 2 + (y / 2) ** 2 < 1: sprite_layer.append((fx + x, fy + y - 1, shade(AP['mudDk'], L * 0.8)))
    for x, y, ch in pix:
        c = pal[ch] if ch in pal else AP['out']
        sprite_layer.append((ox + x, oy + y, shade(c, L)))

sprite_layer = []
# the player: lifted from a true-light film still of the game, un-lit back to full colour (the den's light was ~0.62)
def player_rows():
    fr = Image.open('/tmp/film/cavegnaw001.png').convert('RGB')
    pts = []
    for y in range(101, 121):
        row = [(x, fr.getpixel((x, y))) for x in range(112, 130)]
        darks = [x for x, c in row if max(c) < 0x13]
        if y == 101: darks = [116, 118]
        if not darks: continue
        for x, c in row:
            if darks[0] <= x <= darks[-1]: pts.append((x - 120, y - 120, c))
    return pts
PLAYER = player_rows()
def draw_player(fx, fy):
    L = light(fx, fy)
    for x in range(-6, 7):
        for y in (0, 1):
            if (x / 7) ** 2 + (y / 2) ** 2 < 1: sprite_layer.append((fx + x, fy + y, shade(AP['mudDk'], L * 0.8)))
    for x, y, c in PLAYER:
        full = tuple(min(255, int(v / 0.62)) for v in c) if max(c) > 0x13 else AP['out']
        sprite_layer.append((fx + x, fy + y, shade(full, L)))

# ---------------- paint ----------------
props.sort(key=lambda p: p[0])
creatures = [  # (foot y, fn) so they sort with props
    (int(3.7 * T), lambda: draw_sprite(BOSS, int(9.0 * T), int(3.7 * T), flip=True)),           # boss asleep-ish on the big bed
    (int(8.2 * T), lambda: draw_sprite(BOAR, int(5.2 * T), int(8.2 * T))),                      # the pair (west)
    (int(7.7 * T), lambda: draw_sprite(BOARSTEP, int(3.7 * T), int(7.7 * T), flip=True)),
    (int(8.1 * T), lambda: draw_sprite(BOAR, int(14.2 * T), int(8.1 * T), flip=True)),          # the single (east)
    (int(11.6 * T), lambda: draw_player(int(9.0 * T), int(11.6 * T))),                         # player in the mouth
]
# floor and walls first, lit per pixel
for y in range(H):
    for x in range(W):
        P[x, y] = shade(base[y][x], light(x, y))
# props: drawn into base, then lit per pixel (pillars grow up the light like the walls do), interleaved with creatures
order = sorted([(fy, 0, fn) for fy, fn in props] + [(fy, 1, fn) for fy, fn in creatures], key=lambda t: (t[0], t[1]))
for fy, kind, fn in order:
    if kind == 0:
        snap = [row[:] for row in base]
        fn()
        for y in range(H):
            for x in range(W):
                if base[y][x] is not snap[y][x]: P[x, y] = shade(base[y][x], light(x, max(y, fy - 4)))
    else:
        sprite_layer.clear(); fn()
        for x, y, c in sprite_layer:
            if 0 <= x < W and 0 <= y < H: P[x, y] = c

os.makedirs(OUT, exist_ok=True)
img.save(os.path.join(OUT, 'room.png'))
big = img.resize((W * 3, H * 3), Image.NEAREST)
# max coverage keeps every pixel within 2 levels of the PNG (median cut washed out the player)
img.quantize(colors=255, method=Image.Quantize.MAXCOVERAGE, dither=Image.Dither.NONE).resize((W * 3, H * 3), Image.NEAREST).save(os.path.join(OUT, 'room_x3.gif'))
big.save(os.path.join(OUT, 'room_x3.png'))
floor = sum(1 for y in range(H) for x in range(W) if not M[y][x] and y < H - 2 * T) / (T * T)
# close-up for judging the rocks: middle pillar and the two front boulders, cut from the room at true light, 4x
crops = [(int(10.4 * T) - 22, int(7.0 * T) - 52, 44, 58), (int(6.4 * T) - 20, int(9.5 * T) - 22, 44, 28), (int(12.4 * T) - 24, int(9.8 * T) - 22, 44, 28)]
sheet = Image.new('RGB', (sum(c[2] for c in crops) + 4 * (len(crops) + 1), 58 + 8), AP['out'])
ox = 4
for x0, y0, w, h in crops:
    sheet.paste(img.crop((x0, y0, x0 + w, y0 + h)), (ox, 4 + (58 - h))); ox += w + 4
sheet.resize((sheet.width * 4, sheet.height * 4), Image.NEAREST).save(os.path.join(OUT, 'rocks_x4.png'))
print('room', W, 'x', H, 'px; open floor about', round(floor), 'tiles (inside the room, passage excluded)')
