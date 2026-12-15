"""Card M8 pilot (Art 2, Dec 15): the plain crypt skeleton in 8 directions: standing, walking and his sword swing.
Same VIEWS / BITES idea as the animal tools (tools/dir_boar.py ...), so tools/wolf_export.py can take it after the owner's OK.

MODEL SHEET, measured off the approved picture (UNDEAD_SPR.skel, js/data/sprites.js), which is really a three-quarter view:
  whole body 20 rows; skull 9 wide with its outline (cols 3-11), rows 0-6; neck row 7; shoulders row 8; ribs rows 9-12;
  hips row 13; legs rows 14-17, 1 px of bone each; feet rows 18-19. Spine on col 7.
  Sword: upright, 8 px of blade, 3 px guard, hand and grip under it (blade on col 13). Shield: 6 x 8, iron rim, broken top.
So SE (down-right) IS the approved picture, pixel for pixel, and every other view is built from the same numbers.

HANDS: the approved picture has the sword in his LEFT hand and the shield on his right arm, so that is true in every view:
from the front the sword is on the viewer's right, from behind on the viewer's left. West is its own drawing, not a mirror
(a mirror would make him swap hands as he turns).
  python3 tools/dir_skel.py <out folder>   -> turntable.png (guide lines), compass walk, swings (GIFs)"""
import os, sys
from PIL import Image

PAL = {"k": "#0b0a0f", "h": "#1c1418", "W": "#e4dccb", "w": "#bdb39c", "b": "#857b69", "e": "#ff3b30", "g": "#9a9ca4", "G": "#c4c6cc",
       "r": "#8a5232", "y": "#b08a3a", "o": "#5a3a24", "s": "#7a5a3a", "S": "#5a4028", "i": "#8a8a90"}
BW, GROUND = 15, 19          # body grid: 15 wide, spine col 7, feet's last row 19
CW, CH, OX, OY = 47, 37, 16, 14   # work canvas (room for the swings) and where the body grid sits on it


def mir(rows): return [r[::-1] for r in rows]


# ---- skull + trunk, rows 0-13 ----
SE = [".....kkkkk.....", "....kwWWWwk....", "...kwWWWWWwk...", "...kwWheWhek...", "...kbWWWhWWk...", "....kbWhWhWk...", ".....kbwwwk....",
      "....kkkbkkkk...", "...kwWWWWWWwk..", "....kWWbWWWkk..", "....kkkbkkkk...", ".....kWWbWWk...", "....kkkbkkkk...", "....kwWWWWwk..."]
S = [".....kkkkk.....", "....kwWWWwk....", "...kwWWWWWwk...", "...kWheWehWk...", "...kbWWhWWbk...", "....kWhWhWk....", ".....kwwwk.....",
     "....kkkbkkk....", "..kwWWWWWWWwk..", "...kkWWbWWkk...", "....kkkbkkk....", "....kWWbWWk....", "....kkkbkkk....", "....kwWWWwk...."]
N = [".....kkkkk.....", "....kwWWWwk....", "...kwWWWWWwk...", "...kwWWWWWwk...", "...kbwWWWwbk...", "....kbwwwbk....", ".....kbwbk.....",
     "....kkkWkkk....", "..kwWWwWwWWwk..", "...kkwwWwwkk...", "....kkkWkkk....", "....kwwWwwk....", "....kkkWkkk....", "....kbwWwbk...."]
NE = [".....kkkkk.....", "....kwWWWwk....", "...kwWWWWWwk...", "...kwWWWWWWk...", "...kbwWWWWhk...", "....kbwwWhWk...", ".....kbwbwk....",
      "....kkWkkkk....", "..kwWwWwWWWwk..", "...kkwWwwwkk...", "....kkWkkkk....", "....kwWwwwk....", "....kkWkkkk....", "....kbWwwbk...."]
E = ["....kkkkkk.....", "...kwWWWWwk....", "..kwWWWWWWWk...", "..kwWWWWheWk...", "..kbwWWWWWhk...", "...kbbwWhWWk...", "....kkkbwwwk...",
     ".....kkbkkk....", "....kwWWWwk....", "....kwbWWWk....", ".....kbkkkk....", "....kwbWWWk....", ".....kbkkk.....", "....kwWWWk....."]
BODY = {'se': SE, 'sw': mir(SE), 's': S, 'n': N, 'ne': NE, 'nw': mir(NE), 'e': E, 'w': mir(E)}

# ---- legs, rows 14-19: stand, a (his one leg on), b (the other) ----
F_ST = ["....kkbkbkk....", "....kwk.kwk....", "....kWk.kWk....", "....kwk.kwk....", "...kwwk.kwwk...", "....kk...kk...."]
F_A = ["....kkbkbkk....", "....kwk.kwk....", "....kWk.kWk....", "....kwk.kwwk...", "...kwwk..kk....", "....kk........."]   # one foot planted, the other lifted
SE_ST = ["....kbkkkbk....", "....kwk.kwk....", "....kWk.kWk....", "....kwk.kwk....", "....kwwkkwwk...", ".....kk..kk...."]
SE_A = ["...kkbkkkkkbk..", "...kwk...kwk...", "..kWk.....kWk..", "..kwk.....kwk..", "..kwwk....kwwk.", "...kk......kk.."]
SE_Q = ["....kkbkkkbk...", "....kwk.kwk....", "...kwWk.kWk....", "..kwwk..kwk....", "...kk...kwwk...", ".........kk...."]
SE_P = ["....kkbkkkbk...", "....kwk.kwk....", "....kWk.kWwk...", "....kwk..kwwk..", "....kwwk..kk...", ".....kk........"]
N_ST = ["....kkbkbkk....", "....kwk.kwk....", "....kWk.kWk....", "....kwk.kwk....", "....kbk.kbk....", ".....k...k....."]
N_A = ["....kkbkbkk....", "....kwk.kwk....", "....kWk.kbk....", "....kwk..k.....", "....kbk........", ".....k........."]
E_ST = [".....kbkbk.....", ".....kwkbk.....", ".....kWkbk.....", ".....kwkbk.....", ".....kwwkbk....", "......kk.k....."]
E_A = ["....kkwkbkk....", "....kwkkkbk....", "...kWk...kbk...", "..kwk....kbk...", "..kwwk...kbbk..", "...kk.....kk..."]   # near leg back, far leg ahead
E_B = ["....kkbkwkk....", "....kbkkkwk....", "...kbk...kWk...", "..kbk....kwk...", "..kbbk...kwwk..", "...kk.....kk..."]   # near leg ahead
E_P = [".....kbkbk.....", ".....kwkbk.....", ".....kWkkbk....", ".....kwkkbbk...", ".....kwwkkk....", "......kk......."]
E_Q = [".....kbkbk.....", ".....kbkwk.....", ".....kbkkWk....", ".....kbkkwwk...", ".....kbbkkk....", "......kk......."]


def front(st, a): return {'st': st, 'walk': [a, st, mir(a), st]}


LEGS = {'s': front(F_ST, F_A), 'n': front(N_ST, N_A), 'ne': front(N_ST, N_A), 'nw': front(N_ST, N_A),
        'se': {'st': SE_ST, 'walk': [SE_A, SE_P, SE_A, SE_Q]}, 'e': {'st': E_ST, 'walk': [E_A, E_P, E_B, E_Q]}}
LEGS['sw'] = {'st': mir(SE_ST), 'walk': [mir(x) for x in LEGS['se']['walk']]}
LEGS['w'] = {'st': mir(E_ST), 'walk': [mir(x) for x in LEGS['e']['walk']]}

# ---- what he carries. Each: rows, where its left edge and top row sit on the body grid ----
SHIELD = ["..kkk.", ".kib..", "kisSi.", "kisSsk", "kiSsSk", "kisSsk", ".kiSk.", "..kk.."]          # its painted face
SHIELD_IN = ["..kkk.", ".kkbik", "kSsSik", "kSwbik", "kSwbik", "kSsSik", ".kSik.", "..kk.."]       # the inside: planks and the arm bone through the strap
SHIELD_EDGE = [".kk", "kik", "kik", "kSk", "kSk", "kik", "kik", ".kk"]                              # side-on, far arm
# the sword upright: cols: hand side ... blade is col 1
SWORD = [".k.", "kGk", "kgk", "krk", "kgk", "kgk", "krk", "kgk", "kgk", "yyyk", "Wok", "kok", "kyk", ".k."]


def put(c, rows, x, y, under=False):
    for j, r in enumerate(rows):
        for i, ch in enumerate(r):
            if ch == '.': continue
            X, Y = OX + x + i, OY + y + j
            if under and c[Y][X] != '.': continue
            c[Y][X] = ch


ARM = {  # sword arm, from the shoulder to the hand (bone between outlines), left edge x, top y
 'r': (["w", "w"], 12, 9), 'l': (["w", "w"], 2, 9)}
HOLD = {  # view: sword (x of its left col, y, under the body?, hand side), shield (picture, x, y, under?)
 'se': ((12, 2, 0, 'r'), (SHIELD, 0, 7, 0)), 's': ((12, 2, 0, 'r'), (SHIELD, -1, 7, 0)), 'sw': ((12, 2, 0, 'r'), (SHIELD, 0, 7, 0)),
 'n': ((0, 2, 0, 'l'), (SHIELD_IN, 10, 7, 1)), 'ne': ((0, 2, 1, 'l'), (SHIELD_IN, 10, 7, 0)), 'nw': ((0, 2, 0, 'l'), (SHIELD_IN, 10, 7, 1)),
 'e': ((12, 2, 1, 'r'), (SHIELD, 2, 7, 0)), 'w': ((0, 2, 0, 'l'), (SHIELD_EDGE, 2, 7, 1))}


def blank(): return [['.'] * CW for _ in range(CH)]


def body(view, legs, dy=0, sword=True, lean=0):
    """One picture on the work canvas. dy: the trunk's bob; lean: the trunk's push sideways in a swing."""
    c = blank()
    (sx, sy, su, side), (sh, hx, hy, hu) = HOLD[view]
    put(c, legs, 0, 14)
    put(c, BODY[view], lean, dy)
    if sword:
        sw = SWORD if side == 'r' else mir([q.ljust(4, '.') for q in SWORD])
        a, ax, ay = ARM[side]
        if view in 'ew': a, ax = ((["kkkk", "wwWk", "kkkk"], 10) if view == 'e' else (["kkkkkk", "kWwwwk", "kkkkkk"], 1)); ay = 10
        if su: put(c, a, ax + lean, ay + dy, su)   # under the body: first in line wins, so the arm goes before the sword
        put(c, sw, sx + lean - (side == 'l'), sy + dy, su)
        if not su: put(c, a, ax + lean, ay + dy)
    put(c, sh, hx + lean, hy + dy, hu)
    return c


def over(c, rows, x, y, under=False): put(c, rows, x, y, under); return c


def stand(v): return body(v, LEGS[v]['st'])
def walk(v): return [body(v, l, dy) for l, dy in zip(LEGS[v]['walk'], (1, 0, 1, 0))]   # the trunk drops a pixel as each foot lands


# ---- the swing (wind, smear, hit, rec), to the side, front and back. Side: the approved arm and sword on the new side body ----
SMEAR_E = ["........GGGGGGG............", ".....GGGGGGGGGGGGG.........", ".....GGGGGGGGGGGGGGG.......", ".....GGGGWWWWWWGGGGGG......", "......WWWWWWWWWWWGGGGG.....",
           ".......WWWWWWWWWWWGGGGG....", ".......WW.....WWWWWGGGG....", "................WWWWGGGG...", ".................WWWWGGG...", "..................WWWGGG...",
           "..................WWWWGGGG.", "..................kkkkkkkk.", "...............kkkygGGgGgGk", ".............kkwkoykkkkkkk.", "...........kkwwkkkyk.......", "..........kwwkk...k........", "...........kk.............."]
HIT_E = ["kkkk...........", "kwwwkkk........", "kkkkwwWk.k.....", "...kkkkokyk....", ".......kyk.....", "......kykgk....", ".......k.kGk...", "..........kGk..", "...........kgk.", "............kGk", ".............k."]
# toward you: up over the sword shoulder, a crescent down across him, the blade out in front low, back up
SMEAR_S = ["..............GGG..", "...............GGG.", "...............GGGG", "...............WGGG", "...............WGGG", "...............WWGG", "..............WWGGG", ".............WWWGG.",
           "...........WWWWGGG.", ".kwwkk...WWWWWGGG..", "..kkwykWWWWWWGGG...", "...kkgGkWWWGGGG....", "....kgGkWGGGG......", "....kgGkGGG........", "....kgGk...........", ".....kk............"]
HIT_S = ["......kkk", "...kkwwwk", "..kWwkkk.", ".kyyyk...", "..krk....", "..kGk....", "..kgk....", "..kGk....", "..krk....", "..kGk....", "..kgk....", "..kGk....", "...k....."]
REC_S = ["..........", ".kkkwk....", ".kwwk.....", "kWkkkkkkk.", "koygrgGgGk", ".kykkkkkk.", "..k......."]

# Round 2 (owner, Dec 15 15:01: the swing away from you "does not read the best"; the tip of the sword on the left swing "goes curved").
# Cause of the bent tip: the hand-typed wind-up had lost its last blade pixels. So every raised blade is now one straight full-length
# piece laid at an angle (blade()), and the arm is drawn from shoulder to elbow to hand (bone()), never typed by hand.
import math


def line(a, b):
    n = max(abs(b[0] - a[0]), abs(b[1] - a[1]), 1)
    return [(round(a[0] + (b[0] - a[0]) * i / n + 1e-6), round(a[1] + (b[1] - a[1]) * i / n + 1e-6)) for i in range(n + 1)]


def lay(c, px, under=False):
    """px {(x, y): letter} on the body grid, with a black outline round it."""
    out = dict(px)
    for x, y in px:
        for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)): out.setdefault(q, 'k')
    for (x, y), ch in out.items():
        X, Y = OX + x, OY + y
        if not (under and c[Y][X] != '.'): c[Y][X] = ch
    return c


def blade(hx, hy, deg, n=9):
    """Straight sword from the hand at (hx, hy), pointing deg (0 right, 90 up): pommel, grip, guard across, then the blade."""
    dx, dy = math.cos(math.radians(deg)), -math.sin(math.radians(deg)); m = max(abs(dx), abs(dy)); ux, uy = dx / m, dy / m
    k = max(6, round(n * m)); at = lambda t: (round(hx + ux * t), round(hy + uy * t)); px = {}
    for t in range(2, k + 2): px[at(t)] = 'G' if t in (2, k + 1, k) else 'r' if t in (4, 7) else 'g' if t % 2 else 'G'
    gx, gy = at(1); ox, oy = (0, 1) if abs(dx) > 0.9 else (1, 0) if abs(dy) > 0.9 else (1, 1 if dx * dy < 0 else -1)
    for q in (-1, 0, 1): px[(gx + ox * q, gy + oy * q)] = 'y'
    px[at(-1)] = 'y'; px[(hx, hy)] = 'W'
    return px


def bone(*pts):
    px = {}
    for a, b in zip(pts, pts[1:]):
        for q in line(a, b): px[q] = 'w'
    px[pts[-1]] = 'W'
    return px


def sweep(cx, cy, r0, r1, a0, a1):
    """The slash: a solid crescent from angle a0 to a1 (it thickens toward a1, where the blade is), pale inside, steel outside."""
    px = {}
    for y in range(-14, 24):
        for x in range(-15, 30):
            d = math.hypot(x - cx, y - cy); a = math.degrees(math.atan2(cy - y, x - cx)) % 360
            lo, hi = min(a0, a1), max(a0, a1)
            if a < lo - 1e-6: a += 360
            if not lo <= a <= hi: continue
            f = (a - a0) / (a1 - a0); w = (r1 - r0) * (0.25 + 0.75 * min(1, f * 1.5))
            if r1 - w <= d <= r1: px[(x, y)] = 'W' if d < r1 - w * 0.5 else 'G'
    return px


def paint(c, px, under=False):
    for (x, y), ch in px.items():
        if not (under and c[OY + y][OX + x] != '.'): c[OY + y][OX + x] = ch
    return c


def trunk(view, legs, look, dy=0, lean=0):
    """A body whose trunk twists toward another view (look) while the feet stay put."""
    keep = BODY[view]; BODY[view] = BODY[look]; c = body(view, legs, dy, False, lean); BODY[view] = keep
    return c


def swing_n():
    """Away from you: the sword cocked over his head, then a wide slash across the top from right to left, as wide as the side swings,
    so his own body never hides it. His trunk twists with it and one foot lifts. (A chop up over the shoulder was tried and dropped:
    the blade ends behind his skull.)"""
    st, step = LEGS['n']['st'], LEGS['n']['walk'][0]; f = {}
    f['wind'] = lay(lay(trunk('n', st, 'ne', 1), blade(4, -2, 27), True), bone((2, 9), (0, 4), (4, -2)), True)
    c = trunk('n', step, 'n', 0); paint(c, sweep(7, 6, 8, 14.6, 12, 138), True)
    f['smear'] = lay(lay(c, blade(0, 0, 135), True), bone((2, 9), (0, 5), (0, 0)), True)
    f['hit'] = lay(lay(trunk('n', step, 'nw', 0, -1), blade(-3, 4, 135)), bone((1, 9), (-1, 7), (-3, 4)))
    f['rec'] = lay(lay(trunk('n', st, 'n', 0), blade(-2, 7, 90)), bone((2, 9), (0, 10), (-2, 7)))
    return f


def swing(v):
    st = LEGS[v]['st']; f = {}
    if v in 'ew':
        s = 1 if v == 'e' else -1; m = (lambda r: r) if v == 'e' else mir
        F = lambda px: px if v == 'e' else {(BW - 1 - x, y): ch for (x, y), ch in px.items()}
        step = LEGS[v]['walk'][2]
        f['wind'] = lay(lay(body(v, st, 0, False, -s), F(blade(13, 1, 135))), F(bone((10, 9), (14, 6), (13, 1))))
        for k, art, x, y in (('smear', SMEAR_E, 0, -7), ('hit', HIT_E, 10, 7)):
            c = body(v, step, 0, False, s)
            f[k] = over(c, m(art), x + 1 if v == 'e' else BW - (x + 1) - len(art[0]), y)
        f['rec'] = lay(lay(body(v, st, 0, False), F(blade(15, 8, 90))), F(bone((10, 9), (12, 10), (15, 8))))
    elif v == 's':
        f['wind'] = lay(lay(body(v, st, 0, False), blade(14, 3, 63)), bone((12, 9), (14, 7), (14, 3)))
        f['smear'] = over(body(v, st, 1, False), SMEAR_S, 3, 0)
        f['hit'] = over(body(v, st, 1, False), HIT_S, 4, 10)
        f['rec'] = over(body(v, st, 0, False), REC_S, 9, 9)
    else: f = swing_n()
    return f


VIEWS = {v: {'stand': stand(v), 'walk': walk(v)} for v in BODY}
BITES = {v: swing(v) for v in ('e', 'w', 's', 'n')}


# ---- for the game (js/data/mob_dirs.js format, see tools/wolf_export.py). Standing and walking share one crop centred on the
# spine, so he never shifts as he turns; a swing is cropped to itself and says where it sits (ox, by).
def crop(c, x0, x1, y1=None):
    ys = [y for y, q in enumerate(c) if set(q) != {'.'}]
    return [''.join(q[x0:x1]) for q in c[ys[0]:(y1 if y1 is not None else ys[-1]) + 1]]


def export():
    L, R = OX - 2, OX + 17; g = OY + GROUND
    v = {k: {'stand': crop(V['stand'], L, R, g), 'walk': [crop(f, L, R, g) for f in V['walk']]} for k, V in VIEWS.items()}
    b = {}
    for k, F in BITES.items():
        b[k] = {}
        for n, c in F.items():
            xs = [x for q in c for x, ch in enumerate(q) if ch != '.']; ys = [y for y, q in enumerate(c) if set(q) != {'.'}]
            b[k][n] = {'rows': crop(c, min(xs), max(xs) + 1), 'ox': min(xs) - L, 'by': max(ys) - g}
    return {'por': 1, 'pal': PAL, 't': [0.48, 0.05, 0.08, 0.11], 'v': v, 'b': b}


def img(c, k=1, bg=None):
    im = Image.new('RGBA', (CW, CH), bg or (0, 0, 0, 0)); p = im.load()
    for y, r in enumerate(c):
        for x, ch in enumerate(r):
            if ch != '.': p[x, y] = tuple(int(PAL[ch][i:i + 2], 16) for i in (1, 3, 5)) + (255,)
    return im.resize((CW * k, CH * k), Image.NEAREST)


if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True); K = 8; G = (92, 98, 84, 255)
    order = ['s', 'se', 'e', 'ne', 'n', 'nw', 'w', 'sw']
    sh = Image.new('RGBA', (CW * K * 4, CH * K * 2), G)
    for i, v in enumerate(order): sh.alpha_composite(img(VIEWS[v]['stand'], K), ((i % 4) * CW * K, (i // 4) * CH * K))
    for r in range(2):
        for row in (0, 7, 13, 20):
            for x in range(0, sh.width, 4): sh.putpixel((x, r * CH * K + (OY + row) * K), (255, 80, 200, 255))
    sh.save(out + '/turntable.png')
    for name, get in (('walk', lambda v: VIEWS[v]['walk']),):
        s2 = Image.new('RGBA', (CW * 5 * 4, CH * 5 * 8), G)
        for j, v in enumerate(order):
            for i, c in enumerate(get(v)): s2.alpha_composite(img(c, 5), (i * CW * 5, j * CH * 5))
        s2.save(out + '/walk.png')
    s3 = Image.new('RGBA', (CW * 7 * 4, CH * 7 * 4), G)
    for j, v in enumerate(('e', 'w', 's', 'n')):
        for i, k in enumerate(('wind', 'smear', 'hit', 'rec')): s3.alpha_composite(img(BITES[v][k], 7), (i * CW * 7, j * CH * 7))
    s3.save(out + '/swing.png')
