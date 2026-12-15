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
CW, CH, OX, OY = 47, 33, 16, 10   # work canvas (room for the swings) and where the body grid sits on it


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
WIND_E = ["k........", "Gk.......", "gk.......", "kGk......", ".kGk.k...", "..kgkyk..", "...kkyk..", "...kykok.", "....kwkWk", "......kwk", "......kwk", "......kwk", ".....kwk.", "....kwk..", "....kk..."]
SMEAR_E = ["........GGGGGGG............", ".....GGGGGGGGGGGGG.........", ".....GGGGGGGGGGGGGGG.......", ".....GGGGWWWWWWGGGGGG......", "......WWWWWWWWWWWGGGGG.....",
           ".......WWWWWWWWWWWGGGGG....", ".......WW.....WWWWWGGGG....", "................WWWWGGGG...", ".................WWWWGGG...", "..................WWWGGG...",
           "..................WWWWGGGG.", "..................kkkkkkkk.", "...............kkkygGGgGgGk", ".............kkwkoykkkkkkk.", "...........kkwwkkkyk.......", "..........kwwkk...k........", "...........kk.............."]
HIT_E = ["kkkk...........", "kwwwkkk........", "kkkkwwWk.k.....", "...kkkkokyk....", ".......kyk.....", "......kykgk....", ".......k.kGk...", "..........kGk..", "...........kgk.", "............kGk", ".............k."]
REC_E = [".......k.", "......kGk", "......kGk", "......kgk", ".....kGk.", "..kk.kGk.", "kkwwkkgk.", "kwwkkyyyk", ".kkWWkokk", "...kkkkk."]
# toward you: up over the sword shoulder, a crescent down across him, the blade out in front low, back up
WIND_S = ["......k.", ".....kGk", ".....kGk", "....kGk.", "....kgk.", "...krk..", "...kgk..", "..kgk...", "..kyyk..", "..kWok..", "..kwk...", "..kwk...", "..kwk...", ".kwk....", ".kk....."]
SMEAR_S = ["..............GGG..", "...............GGG.", "...............GGGG", "...............WGGG", "...............WGGG", "...............WWGG", "..............WWGGG", ".............WWWGG.",
           "...........WWWWGGG.", ".kwwkk...WWWWWGGG..", "..kkwykWWWWWWGGG...", "...kkgGkWWWGGGG....", "....kgGkWGGGG......", "....kgGkGGG........", "....kgGk...........", ".....kk............"]
HIT_S = ["......kkk", "...kkwwwk", "..kWwkkk.", ".kyyyk...", "..krk....", "..kGk....", "..kgk....", "..kGk....", "..krk....", "..kGk....", "..kgk....", "..kGk....", "...k....."]
REC_S = ["..........", ".kkkwk....", ".kwwk.....", "kWkkkkkkk.", "koygrgGgGk", ".kykkkkkk.", "..k......."]
WIND_N = mir(["..........", ".kkkwk....", ".kwwk.....", "kWkkkkkkk.", "koygrgGgGk", ".kykkkkkk.", "..k......."])
SMEAR_N = ["......GGGGGk..", "....GGGGGGkGk.", "...GGGGWWWkgk.", "..GGGGWWWWkGk.", "..GGGWWWWkrk..", ".GGGWWWW.kGk..", ".GGGWWW..kgk..", "GGGWWW..kyyyk.", "GGGWWW...kWk..", "GGGWW...kwwk..",
           "GGGWW..kwwk...", "GGGWW.kwwk....", ".GGWW.kwk.....", ".GGWW.kwk.....", "..GW..kk......"]
HIT_N = ["....k..", "...kGk.", "...kgk.", "...kGk.", "...krk.", "...kGk.", "...kgk.", "...kGk.", "..kyyyk", "...kWk.", "..kwwk.", ".kwwk..", "kwwk...", "kwk....", "kwk....", "kk....."]
REC_N = ["kk........", "kGk.......", "kgGk......", ".kgGk.....", "..krk.....", "...kgk....", "...kyyk...", "....kWk...", "....kwk...", "....kwk...", ".....k...."]


def swing(v):
    st = LEGS[v]['st']; f = {}
    if v in 'ew':
        m = (lambda r: r) if v == 'e' else mir
        step = LEGS[v]['walk'][2]
        for k, art, x, y, lean, legs in (('wind', WIND_E, 8, -6, -1, st), ('smear', SMEAR_E, 0, -7, 1, step), ('hit', HIT_E, 10, 7, 1, step), ('rec', REC_E, 9, 1, 0, st)):
            s = 1 if v == 'e' else -1
            c = body(v, legs, 0, False, lean * s)
            X = x + lean if v == 'e' else BW - (x + lean) - len(art[0])
            f[k] = over(c, m(art), X, y)
    elif v == 's':
        f['wind'] = over(body(v, st, 0, False), WIND_S, 10, -5)
        f['smear'] = over(body(v, st, 1, False), SMEAR_S, 3, 0)
        f['hit'] = over(body(v, st, 1, False), HIT_S, 4, 10)
        f['rec'] = over(body(v, st, 0, False), REC_S, 9, 9)
    else:
        f['wind'] = over(body(v, st, 1, False), WIND_N, -5, 7)
        f['smear'] = over(body(v, st, 0, False), SMEAR_N, -5, -7, True)
        f['hit'] = over(body(v, st, 0, False), HIT_N, 1, -8, True)
        f['rec'] = over(body(v, st, 0, False), REC_N, -2, 0, True)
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
    return {'pal': PAL, 't': [0.48, 0.05, 0.08, 0.11], 'v': v, 'b': b}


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
