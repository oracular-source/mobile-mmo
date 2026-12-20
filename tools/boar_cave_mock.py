"""Boar cave, inside: pilot mock-up (Art 2, Dec 20; owner picked inside feel "C").

A still picture drawn pixel by pixel at game size (1 image px = 1 game px, tiles 16 px), for the owner to OK the
look before anything is built. Not game code.

  python3 tools/boar_cave_mock.py      ->  /tmp/boarmock/room.png (1x) and /tmp/boarmock/room_x3.gif (3x, nearest pixel)

The room: one big dirt burrow, about 2/3 of Gnawbone's den. The way in is at the bottom (south): daylight seeps in
from the mouth and fades, so the back (north), where the boss sleeps, is dim. No torches, no glow caps, no glowing eyes.
Solid things to bait the charging boss into: 3 thick root pillars (floor to ceiling) and 4 boulders, open floor between.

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
OUT = '/tmp/boarmock'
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
    L = AMB_BACK + 1.25 * fall * (0.3 + 0.7 * cone) + spill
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

NESTS = [(9.0, 3.4, 22, 8), (4.4, 8.0, 10, 4), (13.8, 7.4, 10, 4), (6.6, 4.9, 7, 3)]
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

def boulder(cx, cy, rw, rh, s):
    """A big rock: a lumpy dome cut into a few flat facets (lit top-left, body, dark side, darker base band), a black
    edge, a contact shadow and dirt banked at its foot. Facets are big on purpose so it never reads as cobbles."""
    seeds = [(cx + (ah(i, s, 53) - 0.5) * rw * 1.6, cy - rh * (0.3 + ah(i, s, 54) * 1.2), (ah(i, s, 55) - 0.5) * 0.7) for i in range(6)]
    top = int(rh * 1.9)
    def draw():
        for y in range(-2, 3):  # contact shadow
            for x in range(-rw - 2, rw + 4):
                if x * x / ((rw + 3) ** 2) + (y * y) / 6 <= 1: put(cx + x + 1, cy + y + 1, AP['mudDk'])
        for y in range(-top - 1, 2):
            for x in range(-rw - 1, rw + 2):
                yy = (y + top * 0.45) / (top * 0.55 + 1)
                if yy > 0: yy *= 1.6                       # flat-ish bottom where it sits in the dirt
                lump = (vnoise(cx + x, cy + y, 7, s) - 0.5) * 0.35 + (vnoise(cx + x, cy + y, 3, s + 9) - 0.5) * 0.12
                d = (x / rw) ** 2 + yy ** 2 + lump
                if d > 1.0: continue
                px, py = cx + x, cy + y
                if d > 0.84 or (y >= 0): put(px, py, AP['out']); continue
                f = min(seeds, key=lambda q: (q[0] - px) ** 2 + ((q[1] - py) * 1.3) ** 2)[2]   # facet offset
                lit = (-x / rw * 0.7 - yy * 1.0) + f
                c = AP['bouldHi'] if lit > 0.55 else AP['bould'] if lit > -0.25 else AP['bouldDk'] if lit > -0.95 else AP['bouldDk2']
                if y > -3 and c != AP['bouldDk2']: c = AP['bouldDk'] if c != AP['bouldHi'] else AP['bould']   # base band
                put(px, py, c)
        # a crack running down from the top
        x0 = cx + int((ah(cx, cy, s) - 0.3) * rw * 0.6)
        for i in range(5):
            put(x0 + (1 if i in (2, 3) else 0), cy - top + 4 + i, AP['bouldDk2'])
        # dirt banked against the foot
        for x in range(-rw + 1, rw):
            if ah(cx + x, cy, s + 2) < 0.55: put(cx + x, cy + 1, AP['caveHi'] if ah(cx + x, cy, s + 3) < 0.5 else AP['cave'][2])
            if ah(cx + x, cy, s + 4) < 0.25: put(cx + x, cy, AP['cave'][2])
    props.append((cy, draw))

def root_pillar(cx, cy, s, h=None):
    """A thick braid of roots from the floor up into the dark: 4 strands winding round each other (lit left edge, dark
    right, black gaps), knotted side roots, a flared foot with tendrils across the floor, and the top splaying out and
    dissolving into the ceiling dark."""
    hgt = h or 44; half = 7
    def draw():
        before = [row[:] for row in base]
        for y in range(-2, 3):   # shadow
            for x in range(-half - 6, half + 8):
                if (x * x) / ((half + 6) ** 2) + y * y / 6 <= 1: put(cx + x + 1, cy + y + 1, AP['mudDk'])
        # tendrils spreading on the floor (drawn first, under the foot)
        for i in range(8):
            a = math.pi * (-0.02 + 1.04 * i / 7) + (ah(i, s, 50) - 0.5) * 0.25
            L = 6 + int(ah(i, s, 51) * 9)
            x, y = cx + math.cos(a) * half, cy - 2 + math.sin(a) * 1.5
            for k in range(L):
                x += math.cos(a) * 1.0; y += math.sin(a) * 0.35 + (ah(i, k, s) - 0.5) * 0.4
                put(int(x), int(y), AP['root'] if k < L - 2 else AP['earthFace2'])
                if k < L - 3: put(int(x), int(y) - 1, AP['rootHi'] if k < 4 else AP['root'])
                if k < 4: put(int(x), int(y) + 1, AP['out'])
        N = 4
        for y in range(-hgt, 1):
            t = -y / hgt
            spread = (1 - t) ** 5 * 7 + max(0, t - 0.7) ** 2 * 60   # flared foot, splayed top
            sway = math.sin(t * 4 + s) * 1.5
            cells = []
            for i in range(N):
                ph = t * 9.0 + i * math.tau / N + s
                off = math.sin(ph) * (half - 2 + spread * 0.8) * (0.55 + 0.45 * ((i % 2) * 2 - 1) * 0.2) + (i - 1.5) * spread * 0.5
                depth = math.cos(ph)                           # strands at the back drawn first
                cells.append((depth, cx + sway + off, i))
            cells.sort()
            for depth, x, i in cells:
                wdt = 3.4 - t * 1.0 + (1.0 if t < 0.12 else 0)
                for dx in range(int(-wdt) - 1, int(wdt) + 2):
                    px = int(round(x + dx)); u = dx / wdt
                    if abs(u) > 1.25: continue
                    if abs(u) > 1.0: c = AP['out']
                    elif u < -0.4: c = AP['rootHi'] if depth > -0.3 else AP['root']
                    elif u < 0.4: c = AP['root'] if depth > -0.5 else AP['earthFace2']
                    else: c = AP['earthFace2'] if depth > 0 else hx('#2e2419')
                    put(px, cy + y, c)
        mine = {(x, y) for y in range(H) for x in range(W) if base[y][x] is not before[y][x]}
        # knots and short side roots
        for i in range(4):
            ky = cy - int(hgt * (0.25 + 0.5 * ah(i, s, 56))); side = 1 if i % 2 else -1
            for k in range(3 + int(ah(i, s, 57) * 4)):
                put(cx + side * (half + k), ky + k // 2, AP['root']); put(cx + side * (half + k), ky + k // 2 - 1, AP['out'])
        # the top dissolves into the ceiling dark (only the pillar's own pixels)
        for y in range(-hgt - 1, -hgt + 20):
            for x in range(-half - 14, half + 15):
                X, Y = cx + x, cy + y
                if (X, Y) not in mine: continue
                f = max(0.0, min(1.0, ((-hgt + 20) - y) / 21 + (vnoise(X, 0, 3, 58) - 0.5) * 0.5))   # 1 at the top
                if f <= 0: continue
                if ah(X, Y, 52) < f * f: put(X, Y, AP['earth'] if f > 0.75 else hx('#1a140f'))
                else: put(X, Y, tuple(int(base[Y][X][i] * (1 - 0.6 * f) + AP['earth'][i] * 0.6 * f) for i in range(3)))
    props.append((cy, draw))

# boulders (foot x,y in px) and pillars; open floor kept between for dodging
BOULDERS = [(3.8, 5.7, 15, 9), (14.5, 5.4, 14, 10), (7.0, 9.0, 14, 8), (12.1, 9.7, 13, 8)]
PILLARS = [(5.6, 3.5, 42), (12.6, 3.6, 42), (10.4, 7.0, 46)]
for i, (tx, ty, rw, rh) in enumerate(BOULDERS): boulder(int(tx * T), int(ty * T), rw, rh, 60 + i)
boulder(int(3.8 * T) + 15, int(5.7 * T) + 3, 6, 4, 80); boulder(int(12.1 * T) - 13, int(9.7 * T) + 2, 5, 3, 81)   # rubble beside two of them
for i, (tx, ty, h) in enumerate(PILLARS): root_pillar(int(tx * T), int(ty * T), 70 + i, h)

# ---------------- creatures ----------------
src = open(os.path.join(ROOT, 'js/data/sprites.js')).read()
redo = json.loads(re.search(r'const REDO_SPR=(\{.*?\});\n', src).group(1))
pal = json.loads(re.search(r'const REDO_PAL=(\{.*?\});\n', src).group(1))
BOAR, BOARSTEP = redo['boar'], redo['boarstep']
BPAL = {k: hx(v) for k, v in pal['boar'].items()}
BPAL['e'] = hx('#2a1410')   # owner (Dec 20): no glowing eyes in here; a dark eye that just catches the room light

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
    (int(7.9 * T), lambda: draw_sprite(BOAR, int(5.0 * T), int(7.9 * T))),                      # pack A (west)
    (int(7.2 * T), lambda: draw_sprite(BOARSTEP, int(3.8 * T), int(7.2 * T), flip=True)),
    (int(7.6 * T), lambda: draw_sprite(BOAR, int(13.0 * T), int(7.6 * T), flip=True)),          # pack B (east)
    (int(8.3 * T), lambda: draw_sprite(BOARSTEP, int(14.4 * T), int(8.3 * T), flip=True)),
    (int(6.8 * T), lambda: draw_sprite(BOAR, int(14.2 * T), int(6.8 * T), flip=False)),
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
print('room', W, 'x', H, 'px; open floor about', round(floor), 'tiles (inside the room, passage excluded)')
