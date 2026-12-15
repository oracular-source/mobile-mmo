"""Card M8 (Art 2, Dec 15, DRAFT): the Skeleton King in 8 directions, head on AND headless (skull held up high in his free
hand): standing, walking, his idle (the head pop) and his sword swing. Same recipe as tools/dir_skel.py.

MODEL SHEET, measured off the approved pictures (UNDEAD_SPR.king, MOB_POSES.boss1, js/data/mob_idle.js, KING_FX.king):
  24 x 29. Crown rows 0-3 (three points, jewel tips, red gem in the middle), skull rows 4-9, 13 wide with its outline, its
  middle on col 11; fur collar rows 11-12; ribs rows 13-18; hips rows 20-22; legs rows 22-28, 1 px of bone; feet on row 28.
  Cape from the collar to the floor, 5 wide one side and 3 the other. Sword planted point down: pommel row 11, hand 13-14,
  guard 15, blade 16-28. Held-up skull: its jaw on row 0, 13 px out from his middle, arm = shoulder, elbow, palm.
The face is dead front on (both eyes the same distance from the sides), so the approved picture is his DOWN view.

HANDS (owner, Dec 15: right-handed). The approved picture has the sword on the viewer's right, which from the front is his
LEFT hand. So the down view is the approved picture MIRRORED, pixel for pixel (the game already shows that picture whenever
he faces left). Sword in his right hand, skull in his left, in every view: from the front sword on the viewer's left and
skull on the right, from behind the other way round. No left view is a mirror of a right one.
  python3 tools/dir_king.py <out folder>"""
import json, math, os, re, sys
from PIL import Image

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
GROUND, BW = 28, 25                       # body grid: middle of the skull on col 12, feet's last row 28
CW, CH, OX, OY = 70, 58, 23, 20           # work canvas and where the body grid sits on it
T = [0.81, 0.05, 0.08, 0.16]              # js/anim.js EATK_T.boss1


def _js(f): return open(os.path.join(ROOT, 'js/data', f)).read()


_s = _js('sprites.js')
KING = json.loads(re.search(r'\n  king:(\[.*?\]),?\n', _s).group(1))
_i = _s.index('const MOB_POSES='); POSES = json.JSONDecoder().raw_decode(_s[_i + 16:])[0]['boss1']
_k = _js('king_fx.js'); FX = json.JSONDecoder().raw_decode(_k[_k.index('const KING_FX=') + 14:])[0]['king']
_m = _js('mob_idle.js'); IDLE = json.JSONDecoder().raw_decode(_m[_m.index('const MOB_IDLE=') + 15:])[0]['boss1']
PAL = dict(FX['pal'], **POSES['pal'])
_back = {v: k for k, v in PAL.items() if k not in 'f'}                     # the idle file has its own letters: back to ours by colour
POP = [[''.join('.' if c == '.' else _back[IDLE['pal'][c]] for c in r) for r in f] for f in IDLE['f'][:5]]
POP_MS = IDLE['ms']; LIFT = [0, 0, 1, 3, 4, 3, 1, 0]                        # how far the head is off its neck in each idle beat


def mir(rows): return [r[::-1] for r in rows]
def blank(): return [['.'] * CW for _ in range(CH)]


def put(c, rows, x, y, under=False):
    for j, r in enumerate(rows):
        for i, ch in enumerate(r):
            if ch == '.': continue
            X, Y = OX + x + i, OY + y + j
            if 0 <= X < CW and 0 <= Y < CH and not (under and c[Y][X] != '.'): c[Y][X] = ch
    return c


def paint(c, px, under=False):
    for (x, y), ch in px.items():
        X, Y = OX + x, OY + y
        if 0 <= X < CW and 0 <= Y < CH and not (under and c[Y][X] != '.'): c[Y][X] = ch
    return c


def lay(c, px, under=False):
    out = dict(px)
    for x, y in px:
        for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)): out.setdefault(q, 'k')
    return paint(c, out, under)


def line(a, b):
    n = max(abs(b[0] - a[0]), abs(b[1] - a[1]), 1)
    return [(round(a[0] + (b[0] - a[0]) * i / n + 1e-6), round(a[1] + (b[1] - a[1]) * i / n + 1e-6)) for i in range(n + 1)]


def bone(*pts):
    """An arm: light bone, a darker joint at each elbow, the hand bright."""
    px = {}
    for a, b in zip(pts, pts[1:]):
        for i, q in enumerate(line(a, b)): px[q] = 'W' if i % 3 else 'w'
    for p in pts[1:-1]: px[p] = 'b'
    px[pts[-1]] = 'W'
    return px


def blade(hx, hy, deg, n=13):
    """His sword from the hand, always straight and whole: gold pommel, brown grip, five-wide gold guard, two-tone blade."""
    dx, dy = math.cos(math.radians(deg)), -math.sin(math.radians(deg)); m = max(abs(dx), abs(dy)); ux, uy = dx / m, dy / m
    k = max(8, round(n * m)); at = lambda t: (round(hx + ux * t), round(hy + uy * t)); px = {}
    for t in range(3, k + 2): px[at(t)] = 'l' if t == k + 1 else 'G' if t % 2 else 'g'
    gx, gy = at(2); ox, oy = (0, 1) if abs(dx) > 0.9 else (1, 0) if abs(dy) > 0.9 else (1, 1 if dx * dy < 0 else -1)
    for q in ((-2, -1, 0, 1, 2) if not (ox and oy) else (-1, 0, 1)): px[(gx + ox * q, gy + oy * q)] = 'y'
    px[at(1)] = 'o'; px[at(-1)] = 'o'; px[at(-2)] = 'Y'; px[(hx, hy)] = 'W'
    return px


def sweep(cx, cy, r0, r1, a0, a1):
    """The slash: a solid two-tone crescent, thickening toward a1 where the blade is; broken specks on its outer rim like the approved one."""
    px = {}; lo, hi = min(a0, a1), max(a0, a1)
    for y in range(-20, 36):
        for x in range(-22, 46):
            d = math.hypot(x - cx, y - cy); a = math.degrees(math.atan2(cy - y, x - cx)) % 360
            if a < lo - 1e-6: a += 360
            if not lo <= a <= hi: continue
            f = (a - a0) / (a1 - a0); w = (r1 - r0) * (0.25 + 0.75 * min(1, f * 1.5))
            if r1 - w <= d <= r1 and not (d > r1 - 1 and (x * 3 + y * 5) % 7 == 0): px[(x, y)] = 'W' if d < r1 - w * 0.5 else 'G'
    return px


def cape(y0, y1, left, right, folds, hem=(0,), sway=0):
    """His cape: edges run from the shoulder to the floor (left/right = (top col, bottom col)), folds are columns of the three
    purples that fan out with it, the hem is torn (rows missing per column) and drags sway px by the floor."""
    px = {}; h = y1 - y0
    for y in range(y0, y1 + 1):
        t = (y - y0) / h; s = sway * t * t; e = min(1, t * 1.5) ** 0.8
        a = left[0] + (left[1] - left[0]) * e + s; b = right[0] + (right[1] - right[0]) * e + s; a, b = round(a), round(b)
        for x in range(a, b + 1):
            if y > y1 - hem[(x - a) % len(hem)]: continue
            px[(x, y)] = folds[min(len(folds) - 1, int((x - a + 0.5) / (b - a + 1) * len(folds)))]
    return px


# ---- the skull and crown, 13 wide, rows 0-10 (row 10 = the teeth that sit in the collar) ----
H_S = mir([r[5:18] for r in KING[:10]] + ['...bwWwWwb...'])
H_SE = [".kJk..kJk.kJk", ".kykkkkykkkyk", ".kyYyyyYyyyYk", ".koyyyyyRyyok", ".kwWWWWWWWWwk", "kwWWWWWWWWWwk", "kbwWWWhEWWhEk", "kbwWWWEeWWEek", "kbbwWWWWhWWwk",
        ".kbbWhWhWhWk.", "...bwwWwWwk.."]
H_E = [".kJk.kJk..kJk", ".kykkkykkkkyk", ".kyYyyyYyyyYk", ".kooyyyyyyRyk", ".kwWWWWWWWWwk", "kwWWWWWWWWWwk", "kbwWWWWWhEWwk", "kbwWWWWWEeWWk", "kbbwWWWWWWWhk",
       ".kbbbwWhWhWk.", "..kkkbwWwWwk."]
H_NE = [".kJk.kJk.kJk.", ".kykkkykkkyk.", ".kyYyyyYyyYk.", ".koyyyyyyyyk.", ".kwWWWWWWWWk.", "kwWWWWWWWWWwk", "kwWWWWWWWWWWk", "kbwWWWWWWWhEk", "kbbwWWWWWWWhk",
        ".kbbwwWWbWwk.", "...kbbwwbwk.."]
H_N = [".kJk.kJk.kJk.", ".kykkkykkkyk.", ".kyYyyYyyYyk.", ".koyyyyyyyok.", ".kwWWWWWWWwk.", "kwWWWWWWWWWwk", "kwWWWWWWWWWwk", "kbwWWWWWWWwbk", "kbbwWWWWWwbbk",
       ".kbbwwWwwbbk.", "...kkbwbkk..."]
HEAD = {'s': H_S, 'se': H_SE, 'sw': mir(H_SE), 'e': H_E, 'w': mir(H_E), 'ne': H_NE, 'nw': mir(H_NE), 'n': H_N}
# Headless, the skull he holds up is its own piece (owner, Dec 15: it looks at the PLAYER whichever way his body faces): 8 faces,
# all 13 x 10 with the jaw's middle on col 6 of the last row, which is the spot that sits on his palm.
_JAW = {'s': ".kwWWWhWWWbk.", 'se': ".kbWWWhWWWwk.", 'e': H_E[9], 'ne': ".kbbwwWwwbbk.", 'n': ".kbbwwWwwbbk."}
SKULL = {f: HEAD[f][:9] + [_JAW[f]] for f in _JAW}; SKULL.update({a: mir(SKULL[b]) for a, b in (('sw', 'se'), ('w', 'e'), ('nw', 'ne'))})
BACK = {}   # owner, Dec 15 16:36: walking and standing, the held skull looks where his body faces; only when he attacks does it look at the player
NECK = [".k.", "kVk", "kWk", "bWb"]                                         # headless: the open neck, violet inside (rows 7-10)

# ---- S: the approved body itself (mirrored at the end), sword taken off, legs taken off so he can walk ----
_hb = [r[:19] for r in POSES['rec']['rows']]; _hl = [r[7:26] for r in FX['f']['hrec']['rows'][9:]]


def _sbody(src):
    out = []
    for y in range(11, 29):
        r = list(src[y][:19] + '.....'); e = 18 if 14 <= y <= 19 else 19; r[e] = 'k'
        if y == 11: r[17:20] = 'Fk.'
        if y == 12: r[16:21] = 'FfFFk'
        if y == 13: r[16:20] = 'QppQ'; r[19] = 'k'
        if y >= 23:
            for x in range(6, 16 if y < 27 else 17): r[x] = '.'
        out.append(''.join(r))
    return out


S_ARM = mir(_sbody(_hb)); S_BARE = mir(_sbody(_hl))                          # with the hanging arm / without it (the arm is up)

# ---- trunks seen from the other sides: ribs and hips only, rows 13-22; the cape and collar are laid round them ----
RIB_SE = ["FFWWWbWWFk", "kkWWWbWWkk", "kkkkkkbkkk", "kWWWWWbWWk", "kkkkkkbkkk", "kkWWWbWWkk", ".kkkkkbkk.", "kwWWWWWwkk", "kwWWWbWWwk", "kbkkkkkkbk"]   # x 9
# side on (round 2, owner: the chest faced us): one narrow ribcage, spine at the back, ribs running to a short front edge, like dir_skel's E
RIB_E = [".kwWWWk", "kbkkkwk", "kbWWWWk", "kbkkkwk", "kbWWWWk", ".kbkkk.", ".kbWWk.", ".kkbkk.", ".kwWWwk", ".kkbkbk"]             # x 10
COLLAR = {'se': (["...kkkk.....kkkk..", ".kFFFfFFFFFFFfFFk.", "kFFfFFFFfFFFFFFfFk"], 3), 'e': (["..kkkkkk..", ".kFFfFFFk.", "kFFFFFfFFk", "kFfFFkkkk."], 7),
          'n': (["..kkkkk.....kkkkk..", ".kFFfFFFFfFFFFfFFk.", "kFFFFFfFFFFfFFFFFFk", ".kFfFFFFFFFFFFFfFk.", "..kkFFFfFFFFFFFkk.."], 3),
          # three-quarter from behind: the collar slants, far shoulder high and small, near shoulder low and round
          'ne': (["..kkkkkkk......", ".kFFfFFFFkkkk..", "kFFFFFfFFFFFFk.", "kFfFFFFFFfFFFFk", ".kkFFFfFFFFFFfk", "...kkkFFFFfFFFk", "......kkkkkkkk."], 5)}
# ---- legs from the hips down. Each: rows (the last one is row 28) and its left col ----
L_S = {'st': ["kwk....kwk", "kWk....kWk", "kwk....kwk", "kwk....kwk", "wwwk..kwww", "kkk....kkk"],
       'a': ["kwk....kwk", "kWk....kWk", "kwk....kbk", "kwk...kbwk", "kwk...kwwk", "kwwwk..kk.", ".kkk......"]}
L_SE = {'st': [".kwk..kwk..", ".kWk..kWk..", ".kwk..kwk..", ".kwk..kwk..", ".kwwwkkwwwk", "..kkk..kkk."],
        'a': ["kwk...kwk...", "kWk....kWk..", "kwk....kwk..", "kwwk....kwk.", ".kk.....kwk.", "........kwwk", ".........kk."],
        'b': [".kwk...kwk..", ".kWk...kWk..", ".kwk....kwk.", "..kwk...kwwk", "..kwk....kk.", "..kwwwk.....", "...kkk......"]}
L_E = {'st': ["..kwkbk...", "..kWkbk...", "..kwkbk...", "..kwkbbk..", "..kwwwkk..", "...kkk...."],
       'a': ["..kwkkbk....", ".kWk..kbk...", ".kwk...kbk..", "kwk....kbk..", "kwwk....kbbk", ".kk......kk."],           # near leg back, far leg ahead
       'b': ["..kbkkwk....", ".kbk..kWk...", ".kbk...kwk..", "kbk....kwk..", "kbbk....kwwwk", ".kk......kkk."],        # near leg ahead
       'p': ["..kwkbk...", "..kWkkbk..", "..kwkkbbk.", "..kwk.kk..", "..kwwwk...", "...kkk...."],
       'q': ["..kbkwk...", "..kbkkWk..", "..kbkkwwk.", "..kbk.kk..", "..kbbbk...", "...kkk...."]}
L_N = {'st': ["kwk....kwk", "kbk....kbk", "kbwk..kwbk", ".kk....kk."], 'a': ["kwk....kbk", "kwk...kbwk", "kbk....kk.", "kbwk......", ".kk......."]}   # the heels under the hem
LEGS = {'s': ([L_S['a'], L_S['st'], mir(L_S['a']), L_S['st']], L_S['st'], 8), 'se': ([L_SE['a'], L_SE['st'], L_SE['b'], L_SE['st']], L_SE['st'], 9),
        'e': ([L_E['a'], L_E['p'], L_E['b'], L_E['q']], L_E['st'], 10), 'n': ([L_N['a'], L_N['st'], mir(L_N['a']), L_N['st']], L_N['st'], 7),
        'ne': ([L_N['a'], L_N['st'], mir(L_N['a']), L_N['st']], L_N['st'], 8)}
SWORD = ["..k..", ".kYk.", ".kok.", ".kwW.", ".kWwk", "kyyyk"] + [".kgk.", ".kGk."] * 4 + [".kgk.", ".kGk.", ".klk.", ".klk.", "..k.."]   # planted, rows 10-28, blade on col 2
GRIP = {'s': (1, 0), 'se': (1, 0), 'sw': (-1, 1), 'e': (19, 0), 'w': (1, 1), 'n': (22, 1), 'ne': (19, 0), 'nw': (22, 1)}   # sword's left col, under his body?
# the skull held up: left col and top row of the skull, shoulder, elbow, behind him?
UP = {'s': (18, -9, (20, 10), (22, 6), 0), 'se': (17, -11, (18, 11), (21, 5), 1), 'sw': (18, -8, (19, 11), (22, 7), 0),
      'e': (-5, -10, (9, 11), (4, 5), 1), 'w': (17, -9, (14, 12), (19, 7), 0), 'n': (-7, -9, (4, 11), (1, 6), 0), 'ne': (-5, -11, (6, 11), (3, 5), 1), 'nw': (-6, -8, (6, 13), (3, 8), 0)}
BASE = {'s': 's', 'n': 'n', 'se': 'se', 'sw': 'se', 'e': 'e', 'w': 'e', 'ne': 'ne', 'nw': 'ne'}; FLIP = ('sw', 'w', 'nw')
HEM, HEM2 = (0, 0, 1, 0, 2, 1, 0, 1), (1, 0, 0, 1, 0, 0, 2)


def F(v, px): return {(24 - x, y): ch for (x, y), ch in px.items()} if v in FLIP else px


def putf(c, v, rows, x, y, under=False):
    return put(c, mir(rows), 24 - x - max(map(len, rows)) + 1, y, under) if v in FLIP else put(c, rows, x, y, under)


def skull_at(v, dy=0, jig=0):
    """Where the held skull sits: the body-grid spot of its last row's middle, just on top of his palm."""
    return UP[v][0] + 6, UP[v][1] + 9 + dy + jig


def with_skull(part, face):
    """part = (his headless picture, skull spot). Always drawn last, over arm and body."""
    c, (x, y) = part; return put([r[:] for r in c], SKULL[face], x - 6, y - 9)


def body(v, headless=False, beat=None, dy=0, lean=0, pop=0, arm=True, jig=0, head=True):
    """Him without his sword. beat: walking beat 0-3 or None; dy: the shoulders drop while the hem stays on the floor;
    pop: the idle, head this far up off the neck with his free hand on it (0.5 = only the hand)."""
    b = BASE[v]; c = blank(); walk, st, lx = LEGS[b]; legs = st if beat is None else walk[beat]; sway = 0 if beat is None else (-1, 0, 1, 0)[beat]
    L = lean; legy = GROUND - len(legs) + 1
    if b == 's':
        g = S_BARE if headless or pop else S_ARM
        if dy: g = ['.' * len(g[0])] + g[:-4] + g[-3:]
        put(c, g, L, 11); put(c, legs, lx, legy); put(c, ["kkkk.......kkkk"] if not headless else ["kkkkkkkkkkkkkkk"], 5 + L, 10 + dy)
    else:
        if b in ('se', 'e'):
            if b == 'se': lay(c, F(v, cape(13 + dy, 26, (15 + L, 16), (18 + L, 20), 'pQpq', HEM2, sway)))     # the strip of cape on his far side
            putf(c, v, legs, lx, legy); putf(c, v, RIB_SE if b == 'se' else RIB_E, 9 + L + (b == 'e'), 13 + dy)
            if b == 'se': lay(c, F(v, cape(13 + dy, 27, (5 + L, 2), (8 + L, 8), 'qppQpqpQQpq', HEM, sway)))
            else: lay(c, F(v, cape(13 + dy, 27, (7 + L, 1), (10 + L, 10), 'qppQpqppQpqpQQpq', HEM, 1.5 * sway - (beat is not None))))   # side: it trails behind him
        else:
            putf(c, v, legs, lx, legy)
            a, z = ((5 + L, 2), (19 + L, 22)) if b == 'n' else ((6 + L, 2), (17 + L, 18))
            side = -sway if v == 'nw' else sway                                                         # drags less toward the sword, so the blade always shows
            lay(c, F(v, cape(13 + dy, 26, a, z, 'qpQQpqppQQpqqpQQppqpQQpq' if b == 'n' else 'qppQQpqpQQppqpQQpqpQpq', HEM, (0.5 if side > 0 else 1.6) * sway)))
        rows, x = COLLAR['n' if b == 'n' else b]
        putf(c, v, rows, x + L, 10 + dy)
    # the free arm
    if headless:
        sh, el, far = UP[v][2:]; ax, ay = skull_at(v, dy, jig); palm = (ax, ay + 2)                      # the skull itself is added by with_skull()
        up = blank(); lay(up, bone((sh[0] + L, sh[1] + dy), (el[0] + L, el[1] + dy + jig), palm))
        paint(up, {(ax + i, ay + 1): ch for i, ch in zip(range(-2, 3), 'kWWWk')})
        c = [[(q if q != '.' else u) if far else (u if u != '.' else q) for q, u in zip(r, s)] for r, s in zip(c, up)]
        put(c, NECK, 11 + L, 7 + dy)
        return c
    if arm and not pop:
        if v == 'w': lay(c, bone((13 + L, 13 + dy), (15 + L, 17 + dy), (14 + L, 22 + dy)))      # near side: his free arm hangs down over the cape
        if v == 'sw': lay(c, bone((20 + L, 13 + dy), (21 + L, 17 + dy), (20 + L, 22 + dy)))
        if v == 'se': lay(c, bone((19 + L, 14 + dy), (20 + L, 17 + dy), (20 + L, 21 + dy)))
    if not head: return c
    hx = 6 + L + {'se': 1, 'e': 1, 'sw': -1, 'w': -1}.get(v, 0)                                    # the face leads the way he's turned
    lift = int(pop) if pop else 0; H = HEAD[v]; top = dy - lift
    if lift:
        put(c, NECK, 11 + L, 7 + dy)
        if lift < 4: paint(c, {(12 + L, 11 - lift + dy): 'E'})
    hand = blank()
    if pop:                                                                                        # his hand on the side of his skull, elbow out
        side = {'s': 1, 'se': 1, 'sw': 1, 'w': 1, 'e': -1, 'n': -1, 'ne': -1, 'nw': -1}[v]; X = lambda q: 12 + L + side * q
        lay(hand, bone((X({'e': 4, 'w': 2}.get(v, 8 if v != 'ne' else 6)), 12 + dy), (X(11), 9 + dy), (X(10), 6 + top), (X(7), 5 + top)))
    if v in ('e', 'se', 'ne'): put(c, ["".join(r[OX:OX + 30]) for r in hand[OY:OY + 20]], 0, 0, True); put(c, H, hx, top)
    else:
        put(c, H, hx, top); paint(c, {(x - OX, y - OY): ch for y, r in enumerate(hand) for x, ch in enumerate(r) if ch != '.'})
    return c


ARM = {'e': ((13, 13), (17, 15), (21, 14)), 'w': ((10, 14), (7, 15), (3, 14)), 'ne': ((17, 14), (19, 16), (21, 14)),
       'n': ((17, 13), (21, 15), (24, 14)), 'nw': ((17, 13), (21, 15), (24, 14)), 'sw': ((6, 13), (3, 15), (1, 14))}   # sword arm: shoulder, elbow, hand (w, n, nw, sw: the far arm, coming out from behind him)
CARRY = 2                                                                    # walking, he carries the sword this far up


def sword_arm(v, up=0):
    """Shoulder, arm, hand and sword as ONE piece, measured from his trunk. up: hand, elbow and sword raised together."""
    g = blank(); x, under = GRIP[v]
    if v in ARM: a, e, h = ARM[v]; lay(g, bone(a, (e[0], e[1] - up), (h[0], h[1] - up)))
    put(g, SWORD, x, 10 - up)
    if v in ('n', 'nw'): paint(g, {(x + 1, 13 - up): 'w', (x + 1, 14 - up): 'W', (x, 14 - up): 'k'})   # his fingers round the grip
    return g


def hold(c, v, dy=0, up=0):
    """Puts that one piece on him. It only ever moves with the trunk's own bob (dy), so the arm can't stretch or bounce."""
    return put(c, [''.join(r) for r in sword_arm(v, up)], -OX, dy - OY, GRIP[v][1])


def approved(rows, left, below=0):
    """An approved picture mirrored onto the body grid: left = the column of the 24-wide body where its own col 0 sits."""
    return put(blank(), mir(rows), 23 - left - len(rows[0]) + 1, GROUND - len(rows) + 1 + below)


def empty_hand(rows):
    """An approved headless picture with the skull taken out of his hand (cols 0-12, the ten rows from the crown's tips down)."""
    top = next(y for y, q in enumerate(rows) if 'J' in q[:13]); return approved([('.' * 13 + q[13:]) if top <= y < top + 10 else q for y, q in enumerate(rows)], -7)


def stand(v, hl=False, jig=0):
    if v == 's': return empty_hand(FX['f']['carry2' if jig else 'carry']['rows']) if hl else approved(KING, 0)
    return hold(body(v, hl, jig=jig), v)


def walk(v, hl=False): return [hold(body(v, hl, i, dy), v, dy, CARRY) for i, dy in enumerate((1, 0, 1, 0))]


def idle(v):
    if v == 's': return [approved(POP[i], 0) for i in (0, 1, 2, 3, 4, 3, 2, 1)]
    return [stand(v)] + [hold(body(v, pop=max(0.5, l)), v) for l in LIFT[1:]]


# ---- the swing. The side ones use the approved smear and the approved low blade, cut out of his own frames ----
def _cut(rows, off, keep): return {(x + 1, y - off): ch for y, r in enumerate(rows) for x, ch in enumerate(r) if ch != '.' and keep(x, y - off)}


SMEAR_E = _cut(POSES['smear']['rows'], 10, lambda x, y: y < 0 or x >= 22 or (x >= 19 and y < 11))
HIT_E = _cut(POSES['hit']['rows'], 0, lambda x, y: x >= 22 or (x >= 20 and y >= 14))
REC_E = _cut(POSES['rec']['rows'], 0, lambda x, y: x >= 20)
DUST = {(-3, 0): 'u', (-5, 1): 'U', (3, 0): 'u', (5, 2): 'U', (-2, 2): 'U', (4, -2): 'u'}


def swing(v, hl=False):
    f = {}; st = lambda dy=0, lean=0, beat=None, look=v: body(look, hl, beat, dy, lean, arm=True)
    if v in 'ew':
        m = (lambda p: p) if v == 'e' else (lambda p: {(24 - x, y): ch for (x, y), ch in p.items()}); s = 1 if v == 'e' else -1; u = v == 'w'
        f['wind'] = lay(lay(st(0, -s), m(blade(18, -3, 135)), True), m(bone((12, 13), (20, 6), (18, -3))), u)
        f['smear'] = lay(paint(st(0, s, 2), m(SMEAR_E), u), m(bone((13, 13), (20, 9))), u)
        f['hit'] = lay(paint(st(1, s, 2), m(HIT_E), u), m(bone((14, 13), (20, 13), (23, 16))), u)
        f['rec'] = lay(paint(st(), m(REC_E), u), m(bone((13, 13), (17, 15), (21, 14))), u)
    elif v == 's':
        f['wind'] = empty_hand(FX['f']['hwind']['rows']) if hl else approved(POSES['wind']['rows'], 0)
        c = paint(st(1, 0, 0), sweep(13, 12, 11.5, 19.5, 128, 258)); f['smear'] = lay(lay(c, blade(9, 17, 270, 12)), bone((5, 13), (5, 16), (9, 17)))
        c = lay(lay(st(1, 0, 0), blade(9, 18, 270, 13)), bone((5, 13), (5, 17), (9, 18))); f['hit'] = paint(c, {(9 + x, 31 + y): q for (x, y), q in DUST.items()}, True)
        f['rec'] = empty_hand(FX['f']['hrec']['rows']) if hl else approved(POSES['rec']['rows'], 0)
    else:
        # away from you: cocked over his head, then a wide slash across the top from his left to his right, so his own back never hides it
        f['wind'] = lay(lay(st(0, 0), blade(17, -3, 160), True), bone((19, 12), (22, 5), (17, -3)), True)
        c = paint(st(0, 0, 0), sweep(12, 8, 12, 21.5, 168 if not hl else 125, 40), True); f['smear'] = lay(lay(c, blade(23, 2, 42), True), bone((19, 12), (22, 8), (23, 2)), True)
        f['hit'] = lay(lay(st(1, 1, 0), blade(25, 8, 25), True), bone((20, 13), (23, 12), (25, 8)), True)
        f['rec'] = lay(lay(st(), blade(24, 13, 90, 12), True), bone((19, 13), (21, 15), (24, 13)), True)
    return f


ORDER = ['s', 'se', 'e', 'ne', 'n', 'nw', 'w', 'sw']; FOUR = ('e', 'w', 's', 'n')
VIEWS = {v: {'stand': stand(v), 'walk': walk(v), 'idle': idle(v)} for v in ORDER}
BITES = {v: swing(v) for v in FOUR}
# headless, in parts: (picture without the skull, skull spot)
HL_PARTS = {v: {'stand': (stand(v, True), skull_at(v)), 'stand2': (stand(v, True, 1), skull_at(v, 0, 1)),
                'walk': [(c, skull_at(v, dy)) for c, dy in zip(walk(v, True), (1, 0, 1, 0))]} for v in ORDER}
HL_SWING = {v: {k: (c, skull_at(v, 1 if k == 'hit' or (v == 's' and k == 'smear') else 0)) for k, c in swing(v, True).items()} for v in FOUR}
# put together for the clips: standing and walking it looks at you, swinging it looks at whoever he is hitting
HL_VIEWS = {v: {k: ([with_skull(q, BACK.get(v, v)) for q in x] if k == 'walk' else with_skull(x, BACK.get(v, v))) for k, x in P.items()} for v, P in HL_PARTS.items()}
HL_BITES = {v: {k: with_skull(x, v) for k, x in P.items()} for v, P in HL_SWING.items()}


# ---- for the game (js/data/mob_dirs.js format, same as dir_skel.export). Two sets: head on, and headless (its own keys) ----
def export(headless=False):
    """Head on: {por, pal, t, v: {view: {stand, walk[4], idle[8]}}, b: {e|w|s|n: {wind|smear|hit|rec: {rows, ox, by}}}}.
    Headless: the same v (stand, stand2 = the 1 px jiggle, walk[4]) and b WITHOUT the skull, plus
      skull: {8 faces: 10 rows of 13}, at: {v: {view: {stand: [x, y], stand2: [x, y], walk: [[x, y] x 4]}}, b: {view: {beat: [x, y]}}}, over: 1.
    at = where the middle of the skull's last row goes: x from his middle column (mid in every stand/walk row), y from the ground
    row (negative = up). over 1 = draw the skull last, over arm, body and sweep, in every frame."""
    g = OY + GROUND; mid = OX + 12; R = 15; L = mid - R; one = (lambda q: q[0]) if headless else (lambda q: q)
    V, B = (HL_PARTS, HL_SWING) if headless else (VIEWS, BITES); spot = lambda q: [q[1][0] - 12, q[1][1] - GROUND]
    def crop(c, x0, x1, y1):
        top = min(y for y, q in enumerate(c) if set(q) != {'.'}); return [''.join(q[x0:x1]) for q in c[top:y1 + 1]]
    v = {k: {n: ([crop(one(f), L, mid + R + 1, g) for f in x] if isinstance(x, list) and n in ('walk', 'idle') else crop(one(x), L, mid + R + 1, g)) for n, x in W.items()} for k, W in V.items()}; b = {}
    for k, fs in B.items():
        b[k] = {}
        for n, c in fs.items():
            c = one(c); xs = [x for q in c for x, ch in enumerate(q) if ch != '.']; bot = max(y for y, q in enumerate(c) if set(q) != {'.'})
            b[k][n] = {'rows': crop(c, min(xs), max(xs) + 1, bot), 'ox': min(xs) - L, 'by': bot - g}
    D = {'por': 1, 'pal': PAL, 't': T, 'mid': R, 'v': v, 'b': b}
    if headless:
        D.update(skull=SKULL, over=1, at={'v': {k: {n: [spot(q) for q in x] if n == 'walk' else spot(x) for n, x in W.items()} for k, W in HL_PARTS.items()},
                                          'b': {k: {n: spot(q) for n, q in W.items()} for k, W in HL_SWING.items()}})
    return D


def img(c, k=1):
    im = Image.new('RGBA', (CW, CH)); p = im.load()
    for y, r in enumerate(c):
        for x, ch in enumerate(r):
            if ch != '.': p[x, y] = tuple(int(PAL[ch][i:i + 2], 16) for i in (1, 3, 5)) + (255,)
    return im.resize((CW * k, CH * k), Image.NEAREST)


def rows_px(rows): return put(blank(), rows, 0, GROUND - len(rows) + 1)


# ---- clips for the owner ----
BG = (126, 138, 108, 255)


def gif(path, frames, ms):
    """frames: RGBA pictures at game size x whole number. 255 colours, no dithering."""
    pal = frames[0].convert('RGB')
    strip = Image.new('RGB', (pal.width, pal.height * min(len(frames), 8))); [strip.paste(f.convert('RGB'), (0, i * pal.height)) for i, f in enumerate(frames[:8])]
    P = strip.quantize(255, dither=Image.Dither.NONE); out = [f.convert('RGB').quantize(palette=P, dither=Image.Dither.NONE) for f in frames]
    out[0].save(path, save_all=True, append_images=out[1:], duration=ms, loop=0, disposal=1)


COMPASS = {'nw': (0, 0), 'n': (1, 0), 'ne': (2, 0), 'w': (0, 1), 'e': (2, 1), 'sw': (0, 2), 's': (1, 2), 'se': (2, 2)}


def compass(get, k, cw=50, ch=50, dx=10, dy=6):
    """get(view) -> canvas, at the 8 points of the compass on plain ground."""
    im = Image.new('RGBA', (cw * 3, ch * 3), BG)
    for v, (x, y) in COMPASS.items(): shadow(im, x * cw + OX + 12 - dx, y * ch + OY + GROUND - dy); im.alpha_composite(img(get(v)).crop((dx, dy, dx + cw, dy + ch)), (x * cw, y * ch))
    return im.resize((im.width * k, im.height * k), Image.NEAREST)


def shadow(im, x, y):
    for a in range(-10, 11):
        for b in range(-2, 3):
            if (a / 10.5) ** 2 + (b / 2.5) ** 2 <= 1: im.putpixel((x + a, y + b), (96, 106, 82, 255))


def fours(get, k):
    im = Image.new('RGBA', (CW * 2, 56 * 2), BG)
    for i, v in enumerate(('w', 'e', 'n', 's')):
        x, y = (i % 2) * CW, (i // 2) * 56; shadow(im, x + OX + 12, y + OY + GROUND); im.alpha_composite(img(get(v)).crop((0, 0, CW, 56)), (x, y))
    return im.resize((im.width * k, im.height * k), Image.NEAREST)


def sheets(out):
    g = (92, 98, 84, 255); K = 5
    sh = Image.new('RGBA', (CW * K * 4, CH * K * 4), g)
    for s, D in enumerate((VIEWS, HL_VIEWS)):
        for i, v in enumerate(ORDER): sh.alpha_composite(img(D[v]['stand'], K), ((i % 4) * CW * K, (i // 4 + s * 2) * CH * K))
    for r in range(4):
        for row in (0, 11, 22, 28):
            for x in range(0, sh.width, 4): sh.putpixel((x, (r * CH + OY + row) * K + (K - 1 if row == 28 else 0)), (255, 80, 200, 255))
    sh.save(out + '/turntable.png')
    for name, D in (('walk', VIEWS), ('headless-walk', HL_VIEWS)):
        s2 = Image.new('RGBA', (CW * 4 * 8, CH * 4 * 4), g)
        for j, v in enumerate(ORDER):
            for i, c in enumerate(D[v]['walk']): s2.alpha_composite(img(c, 4), ((i + 4 * (j // 4)) * CW * 4, (j % 4) * CH * 4))
        s2.save(out + '/sheet-%s.png' % name)
    for name, D in (('attack', BITES), ('headless-attack', HL_BITES)):
        s3 = Image.new('RGBA', (CW * 5 * 4, CH * 5 * 4), g)
        for j, v in enumerate(FOUR):
            for i, k in enumerate(('wind', 'smear', 'hit', 'rec')): s3.alpha_composite(img(D[v][k], 5), (i * CW * 5, j * CH * 5))
        s3.save(out + '/sheet-%s.png' % name)
    s4 = Image.new('RGBA', (CW * 4 * 4, CH * 4 * 2), g)
    for j, v in enumerate(ORDER): s4.alpha_composite(img(VIEWS[v]['idle'][4], 4), ((j % 4) * CW * 4, (j // 4) * CH * 4))
    s4.save(out + '/sheet-idle.png')
    s5 = Image.new('RGBA', (CW * 4 * 8, CH * 4 * 8), g)                        # every body view with every skull face, to see it sits on the hand
    for j, v in enumerate(ORDER):
        for i, f in enumerate(ORDER): s5.alpha_composite(img(with_skull(HL_PARTS[v]['stand'], f), 4), (i * CW * 4, j * CH * 4))
    s5.save(out + '/sheet-skull-faces.png')


def clips(out):
    k = 5
    gif(out + '/king-walk.gif', [compass(lambda v: VIEWS[v]['walk'][i], k) for i in range(4)], [170] * 4)
    gif(out + '/king-headless-walk.gif', [compass(lambda v: HL_VIEWS[v]['walk'][i], k, 56, 52, 7, 2) for i in range(4)], [170] * 4)
    gif(out + '/king-stand.gif', [compass(lambda v: VIEWS[v]['idle'][i], k) for i in range(8)], POP_MS)
    gif(out + '/king-headless-stand.gif', [compass(lambda v: HL_VIEWS[v][n], k, 56, 52, 7, 2) for n in ('stand', 'stand2')], [330, 170])
    for name, V, B in (('king-attack', VIEWS, BITES), ('king-headless-attack', HL_VIEWS, HL_BITES)):
        fr = [fours(lambda v: V[v]['stand'], k)] + [fours(lambda v: B[v][n], k) for n in ('wind', 'smear', 'hit', 'rec')]
        gif(out + '/%s.gif' % name, fr, [600] + [round(t * 1000) for t in T])
    im = Image.new('RGBA', (118, 104), BG)
    old = put(blank(), FX['f']['carry']['rows'], -7, GROUND - 37)
    for i, c in enumerate((rows_px(KING), VIEWS['se']['stand'], old, HL_VIEWS['se']['stand'])):
        x, y = (i % 2) * 58, (i // 2) * 52; shadow(im, x + 33, y + 48); im.alpha_composite(img(c).crop((2, 0, 60, 50)), (x, y))
    im.resize((im.width * 6, im.height * 6), Image.NEAREST).save(out + '/king-today.png')


def check_arms():
    """Proof for round 2: in all four walking beats the arm + hand + sword are the same pixels, at the same spot on the trunk."""
    for n, D in (('head on', VIEWS), ('headless', HL_VIEWS)):
        for v in ORDER:
            g = sword_arm(v, CARRY); px = [(x, y, ch) for y, r in enumerate(g) for x, ch in enumerate(r) if ch != '.']; hid = []
            for c, dy in zip(D[v]['walk'], (1, 0, 1, 0)): hid.append(sum(c[y + dy][x] != ch for x, y, ch in px))
            print('%-9s %-2s %3d px, covered by his body per beat: %s' % (n, v, len(px), hid))


if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True); sheets(out); clips(out)
