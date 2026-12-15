"""Card M8 (Art 2, DRAFT, not in the game): the shambling corpse (mob 'dead') in 8 directions: standing, shambling and his claw.
Recipe and data shape of tools/dir_skel.py (VIEWS / BITES / export()).

MODEL SHEET, measured off the approved picture (UNDEAD_SPR.corpse, js/data/sprites.js), a three-quarter view facing down-right:
  whole body 20 rows; bald head 9 wide with its outline, 7 rows, hung 1 px forward of the trunk (he stoops); trunk 9 wide
  (cols 3-11), rows 7-13, spine col 7; legs rows 14-19, 2 px inside the outline; arms 2 px thick, held out in front at chest
  height, hands drooping. Light comes from the right: d, s, S across the skin, q, c, C across the shirt.
  Marks: his RIGHT eye is an empty socket, his LEFT one glows yellow; his LEFT foot is bare, the right one dark; ribs in a hole
  in the shirt with blood under it; jaw hanging, two teeth.
So SE IS the approved picture, pixel for pixel. Left views are never plain mirrors: the marks stay on their own side.

HANDS: he carries nothing. Both arms reach; the RIGHT one leads the grab (owner: right-handed): viewer's left from the
front, viewer's right from behind.
GAIT: he steps with the right leg and drags the bare left one behind, flat on the ground; the trunk lurches over the good leg.
ATTACK: a two-armed grab (owner; his right hand leads by a pixel). The game has no drawn attack for him today (a 6 px slide and a floating slash). With drawn frames the game's poseLunge
slides them 0.5 / 1 / 0.35 of lunge 6 on smear / hit / recover, so the pictures keep the feet put and only the trunk leans.
REFERENCES (technique only, CC0 zombie sheets on OpenGameArt): from the front the face is the biggest thing and the arms frame the
chest; from the side the jaw juts past the brow; from behind the skull is one clean pale shape with nothing on it.
ROUND 2 (owner: north arms too long, no shoulders): back(), ARM_MAX, and shoulder caps on N / NE / NW.
  python3 tools/dir_corpse.py <out folder>   -> turntable.png, walk.png, attack.png, the owner's GIFs"""
import math, os, sys
from PIL import Image

PAL = {"k": "#0b0a0f", "h": "#1c1418", "S": "#9cae86", "s": "#748a62", "d": "#4f6243", "e": "#ffd23a", "c": "#857a60", "C": "#a39478",
       "q": "#5a4e3c", "x": "#d8cfb8", "m": "#6a1c1c", "t": "#3e3a48", "T": "#2a2732", "W": "#d8cfb8"}
BW, GROUND = 15, 19
CW, CH, OX, OY = 49, 37, 17, 14
ATK_T = [0.54, 0.05, 0.08, 0.14]     # wind, smear, hit, rec: the game's 'heavy' undead numbers (EATK_T bride / skel); he has none yet
LUNGE, PF = 6, {'wind': 0, 'smear': 0.5, 'hit': 1, 'rec': 0.35}

APPROVED = ["......kkkkk.....", ".....kdsSSsk....", "....kdsSSSSsk...", "....kdsShSeSk...", "....kdssSSSsk...", ".....kdsshhhk...",
            ".....kkdsWhWk...", "....kqcCCcdkkkk.", "...kqcCCCCCsSSsk", "...kqcCCCCdssSSk", "...kqcCxCcqddddk", "...kqcxhxcqkkddk",
            "...kqcCCmCqk.kk.", "...kqkcmckqk....", "...ktTttTtk.....", "...ktTkkttk.....", "...ktTk.kttk....", "...kddk..ktsk...",
            "...kddk..ksSk...", "....kk....kk...."]


def mir(rows, w=BW): return [r.ljust(w, '.')[::-1] for r in rows]


# ---- heads: rows, top row ----
HEAD = {
 's': ([".....kkkkk.....", "....kdsSSsk....", "...kdsSSSSsk...", "...kdShSeSsk...", "...kdsSSSssk...", "....kshhhsk....", "....kdWhWsk....", ".....kdsdk....."], 1),
 'n': ([".....kkkkk.....", "....kdsSssk....", "...kdsSSsssk...", "...kdssssssk...", "...kddssssdk...", "....kddssdk....", ".....kdddk....."], 0),
 'ne': ([".......kkkkk...", "......kdsSSsk..", ".....kdsSSSSsk.", ".....kdssSSSSk.", ".....kddsssSSk.", "......kddsssk..", ".......kkkkk..."], 0),
 'e': ([".......kkkkk...", "......kdsSSsk..", ".....kdsSSSSsk.", ".....kdssSShSk.", ".....kddsSSSSk.", "......kddsshk..", "......kkdsWhk..", "........kdssk..", ".........kkk..."], 1)}
TRUNK = {
 's': (["...kkkkkkkkk...", "...kqcCCCcqk...", "...kqCCCCCqk...", "...kqCCxCCqk...", "...kqcxhxCqk...", "...kqCCmCcqk...", "...kqkcmckqk..."], 7),
 # Round 2 (owner: from the north the arms were too long and he had no shoulders). The back now has bare shoulder caps on the front
 # view's shoulder row and width (cols 0-14), and the upper arms hang from them, elbows out. The forearms go away from us, so
 # they are in front of him: the shoulders and elbows show, never the hands.
 'n': (["....kkkkkkk....", "..kkqcCCCcqkk..", ".kdsqCCCCCqsSk.", "kdskqCCcCCqksSk", "kdskqcCcCCqksSk", "kddkqcCcCcqkssk", ".kkkqcCCcCqkkk.", "...kqkcCckqk..."], 6),
 'ne': (["....kkkkkk.....", "..kkqcCCCCkk...", ".kdsqcCCCCsSk..", ".kdkqcCcCCsSk..", ".kkkqcCcCCqk...", "...kqcCCcCqk...", "...kqcCCcCqk...", "...kqkcCckqk..."], 6),
 'e': (["....kkkk.......", "...kqcCck......", "...kqcCCck.....", "...kqcCCCck....", "...kqcCCCck....", "...kqcCCxck....", "...kqcCxhqk....", "...kqcCCmqk....", "....kqcmqk....."], 5)}

# ---- legs, rows 14-19. Right leg: tT and a dark foot. Left leg: tt and a bare pale foot, the one he drags. ----
S_ST = ["...ktTtttTtk...", "...ktTtkttTk...", "...ktTk.kttk...", "...kddk.ktsk...", "...kddk.ksSk...", "....kk...kk...."]
S_W = [["...ktTtttTtk...", "...ktTtkkttk...", "...ktTk..kttk..", "...kddk..ksSk..", "...kddk...kk...", "....kk........."],   # good foot out in front, the bare one left behind (higher up)
       ["...ktTtttTtk...", "...ktTtkkttk...", "...ktTk..kttk..", "...kddk..ktsk..", "...kddk..kSSk..", "....kk....kk..."],   # it scrapes up after him
       S_ST,
       ["...ktTtttTtk...", "...ktTtkttTk...", "...kddk.kttk...", "...kddk.ktsk...", "....kk..ksSk...", ".........kk...."]]   # a short hop on the bad leg
N_ST = ["...ktTtttTtk...", "...kttTktTtk...", "...kttk.ktTk...", "...kstk.kddk...", "...kSsk.kddk...", "....kk...kk...."]
N_W = [["...ktTtttTtk...", "...kttkktTtk...", "..kttk..ktTk...", "..kttk..kddk...", "..kSsk...kk....", "...kk.........."],
       ["...ktTtttTtk...", "...kttkktTtk...", "..kttk..ktTk...", "..kstk..kddk...", "..kSSk..kddk...", "...kk....kk...."],
       N_ST,
       ["...ktTtttTtk...", "...kttTktTtk...", "...kttk.kddk...", "...kstk.kddk...", "...kSsk..kk....", "....kk........."]]
E_ST = ["....kttTTk.....", "....kttktTk....", "....kttktTk....", "....ktskddk....", "....ksSkdddk...", ".....kk.kkk...."]
E_W = [["....kttTTk.....", "...kttkktTk....", "..kttk..ktTk...", ".kttk...kddk...", ".ksSk...kdddk..", "..kk.....kkk..."],
       ["....kttTTk.....", "....kttktTk....", "...kttk.ktTk...", "..kttk..kddk...", "..ksSk..kdddk..", "...kk....kkk..."],
       ["....kttTTk.....", "....kttTTk.....", "....kttktTk....", "...kttskddk....", "...ksSSkdddk...", "....kkk.kkk...."],
       ["....kttTTk.....", "....kttktTk....", "....kttkktTk...", "....ktsk.kdddk.", "....ksSSk.kkk..", ".....kkk......."]]
NE_ST = ["...ktTtttTtk...", "...kttkktTtk...", "...kttk.ktTk...", "...kstk.kddk...", "...kSsk..kddk..", "....kk....kk..."]
NE_W = [["...ktTtttTtk...", "..kttkkktTtk...", ".kttk...ktTk...", ".kttk....kddk..", ".kSsk.....kk...", "..kk..........."],
        ["...ktTtttTtk...", "..kttkkktTtk...", "..kttk..ktTk...", "..kstk..kddk...", "..kSsk...kddk..", "...kk.....kk..."],
        NE_ST,
        ["...ktTtttTtk...", "...kttkktTtk...", "...kttk..ktTk..", "...kstk..kddk..", "...kSsk...kk...", "....kk........."]]
SE_ST = APPROVED[14:]
SE_W = [["...ktTttTtk.....", "...kttkktTk.....", "..kttk..ktTk....", "..ksSk..kddk....", "...kk...kddk....", ".........kk....."],
        ["...ktTttTtk.....", "...kttkktTk.....", "...kttk.ktTk....", "...ktsk.kddk....", "...ksSk.kddk....", "....kk...kk....."],
        ["...ktTttTtk.....", "...ktTkkttk.....", "...ktTk.kttk....", "...kddk.ktsk....", "...kddk.ksSk....", "....kk...kk....."],
        ["...ktTttTtk.....", "...ktTkkttk.....", "...kddk.kttk....", "...kddk..ktsk...", "....kk...ksSk...", "..........kk...."]]
BOB = [1, 0, 1, 0]
LEAN = {'s': [-1, -1, 0, 0], 'n': [1, 1, 0, 0]}                        # he throws himself over the good leg
LEGS = {'s': (S_ST, S_W), 'n': (N_ST, N_W), 'e': (E_ST, E_W), 'ne': (NE_ST, NE_W), 'se': (SE_ST, SE_W)}


def blank(): return [['.'] * CW for _ in range(CH)]


def put(c, rows, x, y, under=False):
    for j, r in enumerate(rows):
        for i, ch in enumerate(r):
            if ch == '.' or (under and c[OY + y + j][OX + x + i] != '.'): continue
            c[OY + y + j][OX + x + i] = ch
    return c


def lay(c, px, under=False):
    out = dict(px)
    for x, y in px:
        for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)): out.setdefault(q, 'k')
    for (x, y), ch in out.items():
        if not (under and c[OY + y][OX + x] != '.'): c[OY + y][OX + x] = ch
    return c


def paint(c, px, under=False):
    for (x, y), ch in px.items():
        if not (under and c[OY + y][OX + x] != '.'): c[OY + y][OX + x] = ch
    return c


def line(a, b):
    n = max(abs(b[0] - a[0]), abs(b[1] - a[1]), 1)
    return [(round(a[0] + (b[0] - a[0]) * i / n + 1e-6), round(a[1] + (b[1] - a[1]) * i / n + 1e-6)) for i in range(n + 1)]


def arm(pts, hand, lit=True):
    """An arm 2 px thick along pts (shoulder, elbow, wrist), then the open hand: hand = list of finger pixels from the wrist."""
    hi, lo = ('S', 's') if lit else ('s', 'd'); px = {}
    for a, b in zip(pts, pts[1:]):
        steep = abs(b[1] - a[1]) > abs(b[0] - a[0])
        for x, y in line(a, b):
            q = (x + 1, y) if steep else (x, y + 1)
            if steep: px[(x, y)] = lo; px[q] = hi
            else: px[(x, y)] = hi; px[q] = lo
    wx, wy = pts[-1]
    for dx, dy in hand: px[(wx + dx, wy + dy)] = hi
    return px


HAND_N = {(12, 5): 's', (13, 5): 'S', (12, 6): 's', (13, 6): 'S'}


def flip(px): return {(BW - 1 - x, y): ch for (x, y), ch in px.items()}
def move(px, dx, dy): return {(x + dx, y + dy): ch for (x, y), ch in px.items()}


# ---- arms half-raised. From the front the hands come at you (low and big), from behind they reach up past his shoulders ----
CLAW_S = [".kkk.", "kssqk", "ksSsk", "kSSSk", "kSSSk", "kskSk", ".k.k."]
REACH = [(1, -1), (1, 0), (2, 0), (2, 1), (1, 1)]                          # a closed, drooping hand: spread fingers are kept for the claw
DN, UP, FW = [(0, 1), (1, 1), (0, 2), (1, 2)], [(-1, 0), (-1, -1), (0, -1), (1, -1), (0, -2)], [(1, 0), (1, 1), (1, 2), (0, 2)]


def arms(c, v, dy, lean, sag=0, right=True, left=True, part=None):
    """part: 'under' before the body, 'over' after it."""
    if v == 's' and part == 'over':
        if right: put(c, CLAW_S, lean, 7 + dy + sag)
        if left: put(c, [r.replace('S', 'z').replace('s', 'd').replace('z', 's') if i < 3 else r for i, r in enumerate(mir(CLAW_S, 5))], 10 + lean, 8 + dy + sag)
    if v == 'n' and part == 'under':
        return   # his hands reach away from us, so his own shoulders hide them (the fingertips read as lumps on the shoulders)
        if right: lay(c, move(HAND_N, lean, dy + sag))
        if left: lay(c, move({(14 - x, y + 1): {'S': 's', 's': 'd'}[ch] for (x, y), ch in HAND_N.items()}, lean, dy + sag))
    if v in ('ne', 'nw'):     # the far arm is behind his head and the near one: only its fingertips show
        f = (lambda p: p) if v == 'ne' else flip
        near, far = arm([(11, 8), (13, 9), (15, 8)], REACH), {(14, 7): 'd', (15, 7): 's', (15, 6): 'd', (16, 6): 's'}
        rn = v == 'ne'    # facing up-right his near arm is the right one, facing up-left the left one
        if part == 'under' and (left if rn else right): lay(c, move(f(far), lean, dy + sag))
        if part == 'over' and (right if rn else left): lay(c, move(f(near), lean, dy + sag))
    if v in 'ew':
        f = (lambda p: p) if v == 'e' else flip; rn = v == 'e'
        if part == 'under' and (left if rn else right): lay(c, move(f(arm([(8, 10), (14, 10)], FW, False)), lean, dy + sag))
        if part == 'over' and (right if rn else left): lay(c, move(f(arm([(8, 8), (15, 8)], FW)), lean, dy + sag))


E_FACE_W = [r.replace('h', 'e', 1) if i == 3 else r for i, r in enumerate(HEAD['e'][0])]     # from his left side you see the good eye


def body(v, legs, dy=0, lean=0, sag=0, right=True, left=True, head=(0, 0), hold=True):
    c = blank()
    if v in ('se', 'sw'):
        # down-left: mirrored about the spine, then the eyes changed back over (the empty socket is always his right one)
        g = APPROVED[:14] if v == 'se' else [r[::-1] for r in APPROVED[:3] + ["....kdsSeShSk..."] + APPROVED[4:14]]
        x0 = 0 if v == 'se' else -1
        put(c, legs, x0, 14)
        put(c, g[7:], x0 + lean, 7 + dy); put(c, g[:7], x0 + lean + head[0], dy + head[1])
        return c
    b = v if v in HEAD else {'w': 'e', 'nw': 'ne'}[v]; m = (lambda r: r) if v == b else mir
    arms(c, v, dy, lean, sag, right, left, 'under')
    put(c, legs, 0, 14)
    hd = E_FACE_W if v == 'w' else HEAD[b][0]
    H = lambda: put(c, m(hd), lean + head[0], HEAD[b][1] + dy + head[1])
    if b in ('n', 'ne'): H()
    put(c, m(TRUNK[b][0]), lean, TRUNK[b][1] + dy)
    if b in ('s', 'e'): H()
    arms(c, v, dy, lean, sag, right, left, 'over')
    return c


# legs of the left views: the bare foot is still his left one, so they are drawn, not mirrored
SW_ST = [".....ktTttTtk...", ".....ktTkkttk...", "....ktTk.kttk...", "...kddk..ktsk...", "...kddk..ksSk...", "....kk....kk...."]
SW_W = [[".....ktTttTtk...", "....ktTtkkttk...", "...ktTk...kttk..", "..kddk....ksSk..", "..kddk.....kk...", "...kk..........."],
        [".....ktTttTtk...", "....ktTtkkttk...", "...ktTk..kttk...", "..kddk...ktsk...", "..kddk...kSSk...", "...kk.....kk...."],
        SW_ST,
        [".....ktTttTtk...", ".....ktTkkttk...", "...kddk..kttk...", "...kddk..ktsk...", "....kk...ksSk...", "..........kk...."]]
NW_ST = ["...ktTtttTtk...", "...kttTkkTtk...", "...kttk.ktTk...", "..kstk..kddk...", "..kSsk..kddk...", "...kk....kk...."]
NW_W = [mir(NE_W[0]), mir(NE_W[1]), NW_ST, ["...ktTtttTtk...", "...kttTkkTtk...", "...kttk.kddk...", "..kstk..kddk...", "..kSsk...kk....", "...kk.........."]]
LEGS['sw'], LEGS['w'], LEGS['nw'] = (SW_ST, SW_W), (mir(E_ST), [mir(x) for x in E_W]), (NW_ST, NW_W)
DIRS = ['s', 'se', 'e', 'ne', 'n', 'nw', 'w', 'sw']
SIDE = {'e': 1, 'ne': 1, 'se': 1, 'w': -1, 'nw': -1, 'sw': -1, 's': 0, 'n': 0}


def stand(v): return body(v, LEGS[v][0])


def walk(v):
    """The shamble: the good leg goes out and he falls onto it (trunk down and over), the bare foot scrapes up after him."""
    ln = LEAN.get(v) or [SIDE[v], SIDE[v], 0, 0]; sag = (0, 1, 0, 1)
    return [body(v, LEGS[v][1][i], BOB[i], ln[i], sag[i]) for i in range(4)]


def idle(v):
    """Standing: he sags and the head lolls to one side, then rights itself. Feet stay put."""
    return [stand(v), body(v, LEGS[v][0], 1, 0, 0), body(v, LEGS[v][0], 1, 0, 1, head=(1 if SIDE[v] >= 0 else -1, 0)), body(v, LEGS[v][0], 1, 0, 0)]


IDLE_MS = [900, 260, 700, 260]


def sweep(cx, cy, r0, r1, a0, a1):
    """The rake: a solid crescent from a0 to a1, thickening toward a1 where the hand is, pale inside, skin outside."""
    px = {}; lo, hi = min(a0, a1), max(a0, a1)
    for y in range(-13, 22):
        for x in range(-16, 31):
            d = math.hypot(x - cx, y - cy); a = math.degrees(math.atan2(cy - y, x - cx))
            while a < lo: a += 360
            while a - 360 >= lo: a -= 360
            if a > hi: continue
            f = (a - a0) / (a1 - a0); w = (r1 - r0) * (0.25 + 0.75 * min(1, f * 1.5))
            if r1 - w <= d <= r1: px[(x, y)] = 'W' if d < r1 - w * 0.5 else 'S'
    return px


OPEN_FW = [(1, -1), (1, 0), (1, 1), (1, 2), (2, -1), (3, 0), (2, 2)]


ARM_MAX = 10     # shoulder to fingertip, measured along the side view's arm (cols 8-16, hand drooping 2)


def back(legs, dy, right, left, hand, rake=()):
    """The back view with both arms thrown away from us. Shoulders stay put; each arm grows out of its cap (the left one a pixel
    behind the right), and the head stays in front of them."""
    for pts in (right, left):
        n = sum(max(abs(b[0] - a[0]), abs(b[1] - a[1])) for a, b in zip(pts, pts[1:])) + max(max(abs(x), abs(y)) for x, y in hand)
        assert n <= ARM_MAX, n
    c = blank()
    for px in rake: paint(c, px)
    put(c, legs, 0, 14)
    T = [list(r) for r in TRUNK['n'][0]]
    for j in range(3, 7):                                     # the upper arms are in the air: only the sides of the shirt there
        T[j][3] = T[j][11] = 'k'
        for i in (0, 1, 2, 12, 13, 14): T[j][i] = '.'
    T[3][2] = T[3][12] = 'k'
    put(c, [''.join(r) for r in T], 0, 6 + dy)
    lay(c, flip(arm(left, hand, False))); lay(c, arm(right, hand))
    put(c, HEAD['n'][0][:6], 0, dy)
    return c


# jaws dropped for the wind-up
ROAR_S = HEAD['s'][0][:5] + ["....kshhhsk....", "....kdhhhsk....", "....kdWhWsk....", ".....kdsdk....."]
ROAR_E = HEAD['e'][0][:5] + ["......kddshhk..", "......kkdhhhk..", "......kkdsWhk..", "........kdssk..", ".........kkk..."]
HOOK_UP = [(1, 0), (2, 0), (1, 1), (2, 1), (3, 0), (3, -1)]      # the near hand, closing upward
HOOK_DN = [(1, 0), (2, 0), (1, 1), (3, 0), (3, 1), (3, 2)]       # the far hand, closing down over it
HOOK_IN = [(1, 0), (2, 0), (1, 1), (2, 1), (1, -1), (3, 1)]
UP_HAND = [(-1, -1), (0, -1), (1, -1), (2, -1), (-1, -2), (1, -2)]
OVER_HAND = [(0, -1), (-1, -1), (-1, 0), (1, -1)]      # held clear of the head, or he seems to clutch his own skull


def claw(v):
    """The two-armed grab (owner, Dec 15: both arms). wind: both arms thrown up, trunk back, jaw dropped; smear: both coming down;
    hit: trunk thrown forward, the hands clutching toward each other, the right one a pixel ahead; rec: arms sagging."""
    st, step = LEGS[v][0], LEGS[v][1][0]; f = {}
    if v in 'ew':
        s = 1 if v == 'e' else -1; F = (lambda p: p) if v == 'e' else flip
        lead, lag = (1, 0) if v == 'e' else (0, 1)            # near arm is his right one facing right, his left one facing left

        def two(c, near, far, hn, hf):
            lay(c, F(move(arm(far, hf, False), lag, 0)), True)
            return lay(c, F(move(arm(near, hn), lead, 0)))
        c = body(v, st, 0, -s, 0, False, False)
        R = ROAR_E if v == 'e' else mir([r.replace('h', 'e', 1) if i == 3 else r for i, r in enumerate(ROAR_E)]); put(c, R, -s, 1)
        f['wind'] = two(c, [(6, 8), (3, 5), (3, 1)], [(8, 6), (7, 2), (7, -2)], UP_HAND, UP_HAND)
        c = body(v, step, 0, s, 0, False, False); paint(c, F(sweep(8, 8, 10.5, 13.5, 100, 38)), True)
        f['smear'] = two(c, [(9, 8), (13, 7), (16, 6)], [(10, 7), (14, 4), (16, 2)], OPEN_FW, OPEN_FW)
        f['hit'] = two(body(v, step, 1, 2 * s, 0, False, False), [(10, 9), (13, 12), (16, 13)], [(10, 8), (14, 8), (17, 9)], HOOK_UP, HOOK_DN)
        f['rec'] = body(v, st, 1, s, 2)
    elif v == 's':
        def two(c, right, left, hand):
            lay(c, flip(arm(left, hand, False)))
            return lay(c, arm(right, hand))
        c = body(v, st, 0, 0, 0, False, False); put(c, ROAR_S, 0, 0)
        f['wind'] = two(c, [(3, 8), (0, 6), (-1, 2)], [(3, 9), (0, 7), (-1, 3)], UP_HAND)
        c = body(v, step, 1, 0, 0, False, False); arc = sweep(6, 7, 8, 10, 160, 215); paint(c, arc); paint(c, flip(arc))
        f['smear'] = two(c, [(2, 9), (-1, 11), (1, 14)], [(2, 9), (-1, 10), (1, 13)], HOOK_IN)
        f['hit'] = two(body(v, step, 2, 0, 0, False, False), [(2, 10), (1, 13), (4, 16)], [(2, 10), (1, 12), (4, 15)], HOOK_IN)
        f['rec'] = body(v, st, 1, 0, 2)
    else:
        arc = sweep(9, 6, 8.5, 11, -15, 25)
        f['wind'] = back(st, 1, [(12, 9), (13, 6), (13, 3)], [(12, 9), (13, 6), (13, 4)], [(0, -1), (1, -1), (2, -1), (0, -2), (2, -2)])
        f['smear'] = back(step, 0, [(12, 8), (14, 4), (14, 0)], [(12, 8), (14, 4), (14, 1)], UP_HAND, (arc, flip(arc)))
        f['hit'] = back(step, 1, [(12, 8), (12, 3), (11, -1)], [(12, 8), (12, 4), (11, 0)], OVER_HAND)
        f['rec'] = body(v, st, 1, 0, 0)
    return f


VIEWS = {v: {'stand': stand(v), 'walk': walk(v)} for v in DIRS}
BITES = {v: claw(v) for v in ('e', 'w', 's', 'n')}


def crop(c, x0, x1, y1=None):
    ys = [y for y, q in enumerate(c) if set(q) != {'.'}]
    return [''.join(q[x0:x1]) for q in c[ys[0]:(y1 if y1 is not None else ys[-1]) + 1]]


def export():
    """js/data/mob_dirs.js shape (as dir_skel.py). 28 wide, centred where today's 16-wide picture is, so he doesn't shift."""
    L, R = OX - 6, OX + 22; g = OY + GROUND
    v = {k: {'stand': crop(V['stand'], L, R, g), 'walk': [crop(f, L, R, g) for f in V['walk']]} for k, V in VIEWS.items()}; b = {}
    for k, F in BITES.items():
        b[k] = {}
        for n, c in F.items():
            xs = [x for q in c for x, ch in enumerate(q) if ch != '.']; ys = [y for y, q in enumerate(c) if set(q) != {'.'}]
            b[k][n] = {'rows': crop(c, min(xs), max(xs) + 1), 'ox': min(xs) - L, 'by': max(ys) - g}
    return {'por': 1, 'pal': PAL, 't': ATK_T, 'v': v, 'b': b}


# ---- pictures for checking and for the owner ----
BG = (186, 176, 152, 255)   # plain and bright; not green, or his skin sinks into it


def img(c, k=1, bg=None):
    im = Image.new('RGBA', (CW, CH), bg or (0, 0, 0, 0)); p = im.load()
    for y, r in enumerate(c):
        for x, ch in enumerate(r):
            if ch != '.': p[x, y] = tuple(int(PAL[ch][i:i + 2], 16) for i in (1, 3, 5)) + (255,)
    return im.resize((CW * k, CH * k), Image.NEAREST)


def ground(w, h): return Image.new('RGBA', (w, h), BG)


def place(im, c, cx, gy):
    """Spine at cx, feet's last row on gy, with the game's soft shadow."""
    for dx in range(-6, 7):
        for dy in range(-1, 2):
            if (dx / 6.5) ** 2 + (dy / 1.6) ** 2 <= 1: im.putpixel((cx + dx, gy + dy), (150, 140, 118, 255))
    im.alpha_composite(img(c), (cx - OX - 7, gy - OY - GROUND))


def gif(path, frames, ms, k):
    """frames at 1x, ms each; one shared palette, no dithering."""
    big = [f.convert('RGB').resize((f.width * k, f.height * k), Image.NEAREST) for f in frames]
    tall = Image.new('RGB', (frames[0].width, frames[0].height * len(frames)))
    for i, f in enumerate(frames): tall.paste(f.convert('RGB'), (0, i * f.height))
    pal = tall.quantize(255, dither=Image.Dither.NONE)
    q = [b.quantize(palette=pal, dither=Image.Dither.NONE) for b in big]
    q[0].save(path, save_all=True, append_images=q[1:], duration=ms, loop=0, disposal=1, optimize=False)


COMPASS = {'nw': (0, 0), 'n': (1, 0), 'ne': (2, 0), 'w': (0, 1), 'e': (2, 1), 'sw': (0, 2), 's': (1, 2), 'se': (2, 2)}


def compass(get):
    im = ground(120, 102)
    for v, (x, y) in COMPASS.items(): place(im, get(v), 22 + 38 * x, 27 + 33 * y)
    return im


def main(out):
    os.makedirs(out, exist_ok=True); K = 7
    sh = ground(CW * K * 4, CH * K * 2)
    for i, v in enumerate(DIRS): sh.alpha_composite(img(VIEWS[v]['stand'], K), ((i % 4) * CW * K, (i // 4) * CH * K))
    for r in range(2):
        for row in (0, 7, 14, 20):
            for x in range(0, sh.width, 4): sh.putpixel((x, r * CH * K + (OY + row) * K), (255, 80, 200, 255))
    sh.convert('RGB').save(out + '/turntable.png')
    s2 = ground(CW * 4 * 4 * 2, 28 * 4 * 4)
    for j, v in enumerate(DIRS):
        for i, c in enumerate(VIEWS[v]['walk']):
            s2.alpha_composite(img(c, 4).crop((0, 36, CW * 4, 148)), ((i + 4 * (j // 4)) * CW * 4, (j % 4) * 112))
    s2.convert('RGB').save(out + '/walk.png')
    s3 = ground(CW * 6 * 4, CH * 6 * 4)
    for j, v in enumerate(('e', 'w', 's', 'n')):
        for i, k in enumerate(('wind', 'smear', 'hit', 'rec')): s3.alpha_composite(img(BITES[v][k], 6), (i * CW * 6, j * CH * 6))
    s3.convert('RGB').save(out + '/attack.png')
    # the owner's clips. Walk: the game's 6 pictures a second. Attack: its own timing, slid by the game's lunge.
    gif(out + '/corpse-walk.gif', [compass(lambda v: VIEWS[v]['walk'][i]) for i in range(4)], [170, 160, 170, 170], 6)
    gif(out + '/corpse-stand.gif', [compass(lambda v: idle(v)[i]) for i in range(4)], IDLE_MS, 6)
    way = {'n': (0, -1), 's': (0, 1), 'e': (1, 0), 'w': (-1, 0)}; spot = {'n': (34, 40), 'e': (100, 40), 'w': (34, 84), 's': (100, 84)}
    fr = []
    for k in ('stand', 'wind', 'smear', 'hit', 'rec'):
        im = ground(134, 106)
        for v, (x, y) in spot.items():
            L = LUNGE * PF.get(k, 0); dx, dy = round(way[v][0] * L), round(way[v][1] * L * 0.7)
            place(im, VIEWS[v]['stand'] if k == 'stand' else BITES[v][k], x + dx, y + dy)
        fr.append(im)
    gif(out + '/corpse-attack.gif', fr, [700] + [round(t * 100) * 10 for t in ATK_T], 6)
    S0 = blank(); put(S0, APPROVED, 0, 0)
    step = "...ktTttTtk.....|...ktTkttk......|..ktTk.kttk.....|..kddk.ktsk.....|..kddk.ksSk.....|...kk...kk......".split('|')
    S1 = blank(); put(S1, APPROVED[:14] + step, 0, 0); fr = []
    for i in range(4):   # left: today (stand and step), right: the new down-right shamble
        im = ground(84, 36); place(im, (S0, S1, S0, S1)[i], 22, 29); place(im, VIEWS['se']['walk'][i], 60, 29); fr.append(im)
    gif(out + '/corpse-today.gif', fr, [170, 160, 170, 170], 8)


if __name__ == '__main__': main(sys.argv[1])
