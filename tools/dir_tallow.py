"""Card M8 (Art 1, Dec 19): Brother Tallow, the named summoner (game id 'acolyte'), in 8 directions: standing (his 12-frame idle, the wisp
growing between his raised hands), walking, his slam of fire and his two casts (Ember Bolt with the cast bar, and the birth of a wisp).
Live in the game since CULT8 (Dec 20, tools/wolf_export.py). Same shape as tools/dir_ashcaller.py; his colours, crown, wisp, ball, sparks and breathing come straight from his
approved front (tools/cult_export.py: crown(), LOOK/PALS 'acolyte', tallow_idle, casts()), never retyped.

Drawn on points like cult_export.py: x = 0 the middle of his body, y = 0 the row his feet stand on. Every y below is counted down from his
top row (T = -30, the tall middle flame).

MODEL SHEET, off the approved front (LOOK.acolyte, 23 x 31), used in every view:
  CROWN rows 0-9: five candles on a ring of radius 6 round his head, at -90, -30, 0, +30, +90 degrees from where he faces; flame tops rows
    5, 3, 0, 3, 5 (stepped to the tall middle one), flame 2 px (g over G), wax 1 px between black outlines down to row 8, bronze band row 9
    one px past the outer candles (15 px from the front). From the side you see three (the near ones hide the far ones), the tall one at the
    front; from behind the same five. Positions per view in CANDLES.
  SIDE ARMS go up in front of the face, never over it: shoulder x+1, hand x+8 (the face is x 2-5).
  HOOD rows 10-15: 11 px wide rows 10-13, 13 px row 14, 15 px row 15; trim row 11, eyes row 12 (two = toward you, one at the edge = side,
    none and a fold down the hood = away).
  SHOULDERS rows 16-17: 17 then 19 px. BELT row 20 (19 px). Cloak 21 px rows 21-24, hem 23 px rows 25-28 (21 px from the side), bronze hem
    row 28, boots rows 29-30, 2 px each, 7 px apart.
  ARM (both, raised): shoulder row 17, elbow row 13, hand row 6, beside the outer candles. Upper arm 6.4 px, forearm 7.3 px (the front's);
    no pose anywhere is longer (asserted). The wisp floats over the crown, its bottom 4 px above his top row, between his hands.
HANDS: he holds the wisp in BOTH hands, so the pose is even; the right arm is the near one going south-east and east, the left going west
  and south-west, and from behind the right is on the viewer's right. The far arm is drawn behind him (FAR set per view), never through him.
LIGHT from the left in every view: the west views share the east ones' outline but are lit again (relit), crown and arms placed for that
  side, never a mirrored picture.

HIS WAY OF MOVING (grander than the summoner): a slow processional glide. His body never bobs; only the hem sways like a heavy bell, one
  boot peeking out at a time under it, 12 frames to two strides (slower than the ashcaller). The wisp stays lit over his head like a
  carried lantern and trails a pixel behind; the five candle flames lean back away from where he goes and keep licking.
CASTS: Ember Bolt (cast bar): the shared STRAIGHT-UP HOLD: both hands up, the orange orb swells over his crown, sparks drawn in (4 held
  frames), then both hands thrown where he faces and the orb leaves them (going away it goes over the top), the empty hands come down.
  Birth: the same hold, the spark grows to a wisp and lifts off (5 frames, 0.18 s). Ember Brand (instant, Dec 20): the front's three beats
  from every side, ember ball over the crown, then both hands thrown and the embers rain down where he faces.
REFERENCES, technique only (searched "pixel robed monk 8 directions", "video game procession candle bearer cultist walk"):
  1. Long-robed 8-direction sprites walk by the hem: the feet barely show and the body stays level, the hem swings as one piece.
  2. A crown of points on a ring shows fewer points side-on: keep the tallest at the facing edge and let near points hide far ones.
  3. Small flames read as motion by leaning their top pixel back against the walk and swapping their light/dark pixel each frame.
All pixel frames; the only thing the game must keep doing live is where the bolt flies (it starts at CAST_TO).
  python3 tools/dir_tallow.py <out folder>   -> turntable.png, walk.png, attack.png, cast.png and the owner's GIFs"""
import math, os, sys
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import cult_looks as L
import cult_export as X
import dir_cult as Z
from dir_cult import gif
from cult_export import over, ball, sparks, motes, BURST, wisp

K = 'acolyte'; PAL = L.PALS[K]; S = L.LOOK[K]; W = 23; H = len(S); T = 1 - H

# ---- the body below the crown (rows 10-30), hand-drawn per view off the front's widths ----
SB = S[10:]
SE = ["......kCBBBBBBBbk......", "......kCBBBtttttk......", "......kCBBtfefefk......", "......kCBBtfffffk......", ".....kCBBBBtffftbk.....",
      "....kCBBBBBBBtttBbk....", "...kCBBBBByaHaayBBbk...", "..kCBBBBBkyaHaaykBBbk..", "..kCBBBBkyaaHaaaykBbk..", "..kBBBBBkyaaHaaaykBbk..",
      "..kBBBBBkrrrrrrrrkBbk..", ".kCBBBBBkyHaaaaadykBbk.", ".kCBBBBbkyHaadaadykBbk.", ".kCBBBBbkyHaadaadykBbk.", ".kBBBBBbkyHaadaadykbbk.",
      "kCBBBBbkyHaaadaaadykBbk", "kCBBBBbkyHaaadaaadykBbk", "kCBBBBbkyHaaadaaadykBbk", "kBBBBbkyyyyyyyyyyyykbbk", ".kkkkkkkuukkkkkuukkkkk.", "........kk.....kk......"]
E = ["......kCBBBBBBBBk......", "......kCBBBBBtttk......", "......kCBBBBBtfek......", "......kCBBBBBtffk......", ".....kCBBBBBBBttk......",
     "....kCBBBBBBBBBBBk.....", "...kCBBBBBBBByaHk......", "..kCBBBBBBBBkyaadk.....", "..kCBBBBBBBkyaaadk.....", "..kBBBBBBBBkyaaadk.....",
     "..kBBBBBBBBkrrrrrk.....", ".kCBBBBBBBBkyHaaadk....", ".kCBBBBBBBbkyHaadadk...", ".kCBBBBBBBbkyHaadadk...", ".kBBBBBBBBbkyHaadadk...",
     "kCBBBBBBBbkyHaaadaadk..", "kCBBBBBBBbkyHaaadaadk..", "kCBBBBBBBbkyHaaadaadk..", "kBBBBBBBbkyyyyyyyyyyk..", ".kkkkkkkkkkuukkkkuukk..", "...........kk....kk...."]
NE = ["......kCBBBBBBBbk......", "......kCBBBBBBbtk......", "......kCBBBBbBBdk......", "......kCBBBBbBBdk......", ".....kCBBBBBbBBBbk.....",
      "....kCBBBBBBbBBBBbk....", "...kCBBBBBBBbBBBBBbk...", "..kCBBBBBBBBbBBBBBBbk..", "..kCBBBBBBBBbBBBBBBak..", "..kBBBBBBBBBbBBBBBBak..",
      "..kBBBBBBBBBbBBBBBBrk..", ".kCBBBBBBBBBbBBBBBBBak.", ".kCBBBBbBBBBbBBBBbBBak.", ".kCBBBBbBBBBbBBBBbBBak.", ".kBBBBBbBBBBbBBBBbBBak.",
      "kCBBBBBbBBBBbBBBBbBBBak", "kCBBBBBbBBBBbBBBBbBBBak", "kCBBBBBbBBBBbBBBBbBBBak", "kBBBBBbBBBBbBBBBbBBBbyk", ".kkkkkkuukkkkkuukkkkkk.", ".......kk.....kk......."]
N = ["......kCBBBBBBBbk......", "......kCBBBBBBBbk......", "......kCBBBbBBBbk......", "......kCBBBbBBBbk......", ".....kCBBBBbBBBBbk.....",
     "....kCBBBBBbBBBBBbk....", "...kCBBBBBBbBBBBBBbk...", "..kCBBBBBBBbBBBBBBBbk..", "..kCBBBBbBBBBBbBBBBbk..", "..kBBBBBbBBBBBbBBBBbk..",
     "..kBBBBBbBBBBBbBBBBbk..", ".kCBBBBBbBBBBBbBBBBBbk.", ".kCBBBBBbBBBBBbBBBBBbk.", ".kCBBBBBbBBBBBbBBBBBbk.", ".kBBBBBBbBBBBBbBBBBBbk.",
     "kCBBBBBbBBBBBBBbBBBBBbk", "kCBBBBBbBBBBBBBbBBBBBbk", "kCBBBBBbBBBBBBBbBBBBBbk", "kBBBBBbBBBBBBBBBbBBBbbk", ".kkkkkkuukkkkkuukkkkkk.", ".......kk.....kk......."]


def relit(rows):
    """The other side of him, with the light still coming from the left."""
    out = []
    for r in rows:
        r = r[::-1]
        for a, b in (('kd', 'kH'), ('Hk', 'dk'), ('kb', 'kC'), ('Ck', 'bk')): r = r.replace(a, b)
        out.append(r)
    return out


LOWER = {'s': SB, 'se': SE, 'e': E, 'ne': NE, 'n': N, 'nw': relit(NE), 'w': relit(E), 'sw': relit(SE)}
ORDER = ['s', 'se', 'e', 'ne', 'n', 'nw', 'w', 'sw']
V = {'s': (0, 1), 'se': (1, 1), 'e': (1, 0), 'ne': (1, -1), 'n': (0, -1), 'nw': (-1, -1), 'w': (-1, 0), 'sw': (-1, 1)}
# CANDLES: (x, flame top row) per view, far first (near ones drawn over them). Ring radius 6, spaced so no two share a column.
CANDLES = {'s': [(-6, 5), (6, 5), (-3, 3), (3, 3), (0, 0)],
           'se': [(5, 5), (3, 3), (1, 0), (-2, 3), (-5, 5)],
           'e': [(-2, 5), (1, 3), (4, 0)],
           'ne': [(3, 0), (1, 3), (-2, 5), (5, 3), (6, 5)],
           'n': [(0, 0), (-3, 3), (3, 3), (-6, 5), (6, 5)]}
for a, b in (('nw', 'ne'), ('w', 'e'), ('sw', 'se')): CANDLES[a] = [(-x, t) for x, t in CANDLES[b]]
for v, q in LOWER.items(): assert len(q) == 21 and all(len(r) == W for r in q), (v, [(i, len(r)) for i, r in enumerate(q) if len(r) != W])


def crown(v, lean=0, fl=0):
    """The five candles and their band, rows 0-9, as rows. lean: flames tip this way (walking); fl: which way the flames lick."""
    g = [['.'] * W for _ in range(10)]; mid = W // 2; xs = [x for x, t in CANDLES[v]]
    for x in range(min(xs) - 1, max(xs) + 2): g[9][mid + x] = 'y'
    g[9][mid + min(xs) - 1] = g[9][mid + max(xs) + 1] = 'k'; g[9][mid + [x for x, t in CANDLES[v] if t == 0][0]] = 'Y'
    for c, top in CANDLES[v]:
        for y in range(top + 1, 9):
            for s in (-1, 1): g[y][mid + c + s] = 'k'
        g[top + 1][mid + c] = 'G'
        for y in range(top + 2, 9): g[y][mid + c] = 'w'
        g[top][mid + c] = 'g'
        if lean: g[top][mid + c] = 'G' if g[top][mid + c - lean] == '.' else 'g'; g[top][mid + c - lean] = 'g' if g[top][mid + c - lean] == '.' else g[top][mid + c - lean]
    return [''.join(r) for r in g]


assert crown('s', fl=None) == X.crown(), 'the front crown must stay the approved one'
BODY = {v: crown(v, fl=None) + LOWER[v] for v in ORDER}
assert BODY['s'] == S


def body(v, dn=0, lean=0, beat=None, fl=0, tip=0):
    """His robe and crown, no arms. dn: a breath (a pixel down above the hem). lean: top half goes this far across. beat 0-3: a stride of
    the glide (the hem sways, one boot shows). fl: flame lick; tip: flames lean this way."""
    r = crown(v, tip, fl) + LOWER[v]; r = L.breathe(r, H - 6) if dn else r; px = L.grid(r, W); out = {}; dx = V[v][0]; side = v in ('e', 'w')
    for (x, y), c in px.items():
        if beat is not None and y >= -1: continue                         # boots put back below
        s = 0 if y > -H * 0.42 else max(-1, min(1, lean)) if y > X.HOODN[K] - H else lean
        if beat is not None and y >= -5:
            if not side: s = (1, 0, -1, 0)[beat] if y >= -4 else 0            # the heavy hem swings to one side and back, slowly
            elif beat % 2 == 0 and y >= -4 and x * dx < -2: s = -dx             # side on: the cloak's tail trails a pixel on each stride
        if fl is not None and c in 'gG' and y < T + 8: c = 'gG'[(y + fl) % 2]      # his five flames lick (the approved idle's rule)
        out[(x + s, y)] = c
    if beat is not None:
        hem = {(x, y): c for (x, y), c in px.items() if y == -1}
        sw = 0 if side else (1, 0, -1, 0)[beat]
        for (x, y), c in hem.items(): out[(x + sw, y)] = 'k' if c == 'u' else c
        boots = [x for (x, y), c in px.items() if y == 0]; bx = sorted(boots); half = [b for b in bx if (b < sum(bx) / len(bx)) == (beat < 2)]
        if beat in (1, 3): half = []                                      # mid-stride: both boots under the hem
        for b in half: out[(b + sw, 0)] = 'k'; out[(b + sw, -1)] = 'u'
    return out


# ---- arms: (points, behind him?) per view; points (x, row) counted down from his top row ----
UPPER, FORE = math.hypot(5, 4) + 0.01, math.hypot(2, 7) + 0.01
def mirrored(a): return [([(-x, y) for x, y in p], b) for p, b in a]
ARMS = {
    'up': {'s': [([(-7, 17), (-12, 13), (-10, 6)], 0), ([(7, 17), (12, 13), (10, 6)], 0)],
           'se': [([(6, 17), (10, 13), (9, 6)], 1), ([(-6, 17), (-11, 13), (-9, 6)], 0)],
           'e': [([(3, 16), (8, 13), (10, 6)], 1), ([(1, 17), (6, 14), (8, 7)], 0)],
           'ne': [([(-5, 17), (-9, 13), (-7, 6)], 1), ([(6, 17), (11, 13), (9, 6)], 0)],
           'n': [([(-7, 17), (-12, 13), (-10, 6)], 1), ([(7, 17), (12, 13), (10, 6)], 1)]},
    'out': {'s': [([(-7, 17), (-9, 21), (-5, 23)], 0), ([(7, 17), (9, 21), (5, 23)], 0)],
            'se': [([(6, 17), (10, 19), (11, 22)], 1), ([(-6, 17), (-4, 22), (1, 23)], 0)],
            'e': [([(3, 16), (8, 15), (13, 14)], 1), ([(1, 17), (6, 16), (12, 15)], 0)],
            'ne': [([(-5, 17), (-1, 13), (2, 9)], 1), ([(6, 17), (10, 14), (12, 9)], 0)],
            'n': [([(-7, 17), (-10, 13), (-8, 8)], 1), ([(7, 17), (10, 13), (8, 8)], 1)]},
    'low': {'s': [([(-7, 17), (-10, 21), (-8, 25)], 0), ([(7, 17), (10, 21), (8, 25)], 0)],
            'se': [([(6, 17), (10, 20), (11, 24)], 1), ([(-6, 17), (-6, 22), (-2, 25)], 0)],
            'e': [([(3, 16), (6, 20), (10, 22)], 1), ([(1, 17), (4, 21), (9, 23)], 0)],
            'ne': [([(-5, 17), (-8, 21), (-7, 25)], 1), ([(6, 17), (9, 21), (9, 25)], 0)],
            'n': [([(-7, 17), (-10, 21), (-9, 25)], 1), ([(7, 17), (10, 21), (9, 25)], 1)]}}
for q in ARMS.values():
    for a, b in (('nw', 'ne'), ('w', 'e'), ('sw', 'se')): q[a] = mirrored(q[b])
for k, q in ARMS.items():
    for v, arms in q.items():
        for (sh, el, hd), _ in arms: assert math.dist(sh, el) <= UPPER and math.dist(el, hd) <= FORE, (k, v, 'arm longer than his front arm')
WX = {'s': 0, 'se': 1, 'e': 8, 'ne': 1, 'n': 0, 'nw': -1, 'w': -8, 'sw': -1}            # the wisp's middle: between his hands, over the crown


def arms(v, pose, dn=0, lean=0, lift=0):
    """-> (behind him, in front). lift: the hands a pixel higher (the front's hands_up lift)."""
    back, front = {}, {}
    for p, b in ARMS[pose][v]:
        P = [(x + (lean if j else 0), T + y + dn - (lift if j == 2 else 0)) for j, (x, y) in enumerate(p)]
        (back if b else front).update(L.arm(*P))
    return back, front


def put(v, B, arm, *fx, fx_back=()):
    """Layers: things beyond him, the far arm, him, the near arm, the fire."""
    back, front = arm
    return over(*fx_back, back, B, front, *fx)


def ring(i, cx, cy):
    """The approved idle's specks: eight drawn in over his crown toward the wisp (cult_export.tallow_idle)."""
    out = {}
    for j in range(8):
        t = (j / 8 + i / 12) % 1; s = 1 if j % 2 else -1; out[(cx + s * round(13 * (1 - t)), cy - 2 - round(5 * t) - j % 3)] = 'G' if t > 0.5 else 'g'
    return out


def figure(v, i, beat=None):
    """Standing (beat None: the approved 12-frame idle, the wisp grows and lifts off) or gliding (the wisp held lit over him, trailing)."""
    dx, dy = V[v]; wx = WX[v]
    if beat is None:
        dn = int(i in (3, 4, 5, 6, 7, 8)); g = 0 if i < 3 else 1 if i < 6 else 2; fl = i // 2 % 2
        B = body(v, dn, fl=fl); a = arms(v, 'up', dn, lift=int(i > 8))
        w = wisp(g, wx, T + dn - 4 - max(0, i - 8) * 4) if i < 10 else {}
        px = put(v, B, a, w)
        for p, c in ring(i, wx, T).items(): px.setdefault(p, c)
        return px
    fl = i % 2; B = body(v, 0, beat=beat, fl=fl, tip=-dx); a = arms(v, 'up')
    w = wisp(2 if i % 4 < 2 else 1, wx - dx, T - 4 + (i % 6 == 3))                  # the carried light sways a pixel behind him
    px = put(v, B, a, w)
    for j in range(5):                                                          # a few specks stream off it, behind him
        t = (j / 5 + i / 12) % 1; p = (wx - dx * round(2 + 9 * t) + (j % 2), T - 6 - round(3 * t) + (round(5 * t) if dy < 0 else 0) - j % 2)
        px.setdefault(p, 'G' if t < 0.4 else 'g')
    return px


IDLE_MS = [160] * 12; WALK_MS = [170] * 12
def idle(v): return [figure(v, i) for i in range(12)]
def walk(v): return [figure(v, i, i // 3) for i in range(12)]                     # 12 frames, 4 beats: two slow strides


# ---- the slam (attack) and the casts ----
EATK = [0.39, 0.05, 0.07, 0.13]                                                 # EATK_T.acolyte, js/anim.js
CAST_T = 2.0; REL_T = [0.12, 0.12]; BIRTH_T = [0.18] * 5; BRAND_T = [0.14, 0.14, 0.2]                           # js/data/mobs.js Ember Bolt dur 2; cult_export casts()


def streak(a, m, b, w, hot, cool):
    """The fire's path from a to b, pulled toward m: a crescent, thin where it starts, hot on the inside (as the ashcaller's)."""
    px = {}
    for j in range(201):
        t = j / 200; u = 1 - t; x, y = (u * u * a[q] + 2 * u * t * m[q] + t * t * b[q] for q in (0, 1))
        d = [2 * u * (m[q] - a[q]) + 2 * t * (b[q] - m[q]) for q in (0, 1)]; l = math.hypot(*d) or 1; n = (d[1] / l, -d[0] / l)
        if n[0] * (m[0] - (a[0] + b[0]) / 2) + n[1] * (m[1] - (a[1] + b[1]) / 2) < 0: n = (-n[0], -n[1])
        k = w * (0.15 + 0.85 * min(1, t * 1.3))
        for e in range(int(k * 2) + 1):
            p = (round(x + n[0] * (e / 2 - k / 2)), round(y + n[1] * (e / 2 - k / 2))); c = hot if e / 2 < k * 0.5 else cool
            if p[1] <= 0 and px.get(p) != hot: px[p] = c
    return px


def hands(v, pose):
    """Middle of his two hands in a pose (game points)."""
    hs = [p[-1] for p, b in ARMS[pose][v]]; return (sum(x for x, y in hs) / 2, T + sum(y for x, y in hs) / 2)


def aim(v):
    """Where the fire goes as it leaves his hands, and whether that is beyond him (drawn behind)."""
    dx, dy = V[v]; hx, hy = hands(v, 'out')
    if dy < 0: return (round(dx * 6), T - 8), True                             # going away: up over the crown and on, beyond him
    l = math.hypot(dx, dy); return (round(hx + dx / l * 6), min(T + 26, round(hy + dy / l * 4) - (2 if dy == 0 else 0))), False


def attack(v):
    """[wind, smear, hit, rec]: the wisp swelled over his crown (hands lifted, leaning back), then slammed down where he faces in one arc of fire."""
    dx, dy = V[v]; wx = WX[v]; to, beyond = aim(v); top = (wx - dx * 2, T - 6)
    if beyond: to = (dx * 7, T - 3); mid = ((top[0] + to[0]) / 2 + (dx * 4 or 8), T - 17)     # going away: lobbed up and over, down beyond his crown
    elif dx == 0: mid = (top[0] - 16, T + 8)                                   # toward you: swept out past his right side, never down his face
    else: mid = (top[0] + dx * 12, top[1] + 4 + dy * 4)
    fire = lambda *f: dict(fx_back=f) if beyond else dict()
    def lay(B, a, *f): return put(v, B, a, fx_back=f) if beyond else put(v, B, a, *f)
    return {'wind': put(v, body(v, lean=-dx), arms(v, 'up', lean=-dx, lift=1), wisp(2, top[0], T - 4)),
            'smear': lay(body(v, 1, dx), arms(v, 'out', 1, dx), streak((top[0], top[1] - 2), mid, to, 5, 'F', 'g')),
            'hit': lay(body(v, 1, dx), arms(v, 'out', 1, dx), {(to[0] + (x if dx >= 0 else -x), to[1] + y): 'gFG'[j % 3] for j, (x, y) in enumerate(BURST) if to[1] + y <= 0}, ball(*to, 3.2, 'G', 'F', 'g')),
            'rec': lay(body(v), arms(v, 'low'), sparks(to[0], min(0, to[1] + 4), [(0, 0), (3 * (dx or 1), 2), (-2, 3), (4, -3)], 'gz'))}


CAST_TO = {}                                                                    # where the Ember Bolt sits as it leaves him, per view
def cast(v):
    """Ember Bolt (the shared straight-up hold, then both hands thrown) and the birth of a wisp, from every side. -> {'bolt': (h, r), 'birth': (h, r)}"""
    dx, dy = V[v]; wx = WX[v]; orb = lambda x, y, r: ball(x, y, r, 'W', 'V', 'v')
    h = [put(v, body(v, i % 2, fl=i % 2), arms(v, 'up', i % 2, lift=i // 2), motes(wx, T - 6, 10, i, 5 + 2 * i, 'Vv'), orb(wx, T - 5 - i // 2, 1.5 + i * 0.8)) for i in range(4)]
    to, beyond = aim(v); CAST_TO[v] = to; a = arms(v, 'out', 1, dx * 2)
    if beyond: rel = put(v, body(v, 1, dx * 2), a, fx_back=(streak((wx, T - 7), ((wx + to[0]) / 2, T - 14), to, 2, 'V', 'v'), orb(*to, 3.2)))
    else: rel = put(v, body(v, 1, dx * 2), a, orb(*to, 3.2))
    bolt = (h, [rel, attack(v)['rec']])
    f = [put(v, body(v, int(0 < i < 4), fl=i % 2), arms(v, 'up', int(0 < i < 4), lift=int(i > 2)), motes(wx, T - 7, 12, i, 8, 'Gg'), wisp(g, wx, T - 4 - up)) for i, (g, up) in enumerate(((0, 0), (0, 0), (1, 0), (2, 0), (2, 2)))]
    # Ember Brand (question 34, owner Dec 20: "fix both"): the front's three beats (cult_export casts()) from every side: leaning
    # back with an ember ball over his crown and both hands up, then both hands thrown where he faces and the embers rain down
    # there, then settle on the ground. Going away, the embers fall beyond him (drawn behind).
    ex = 14 if (dx, dy) == (0, 1) else dx * 13 if dy >= 0 else dx * 8               # where the embers land: off to his right facing you (as the front), else where he faces
    emb = lambda y0, n, sp: {(ex + (j * 5 % 13) - 6, min(0, y0 + j * 7 % sp)): 'gGg'[j % 3] for j in range(n)}
    def lay(B, a, f): return put(v, B, a, fx_back=(f,)) if dy < 0 else put(v, B, a, f)
    brand = [put(v, body(v, lean=-dx), arms(v, 'up', lift=1), motes(wx, T - 5, 8, 1, 10, 'Gg'), ball(wx, T - 5, 2.4, 'G', 'g')),
             lay(body(v, 1, dx * 2), arms(v, 'out', 1, dx * 2), emb(-12, 14, 12)),
             lay(body(v, 1, dx), arms(v, 'out', 1, dx), emb(-5, 18, 6))]
    return {'bolt': bolt, 'birth': ([], f), 'brand': ([], brand)}


VIEWS = {v: {'stand': figure(v, 0), 'idle': idle(v), 'walk': walk(v)} for v in ORDER}
BITES = {v: attack(v) for v in ORDER}
CASTS = {v: cast(v) for v in ORDER}
FAR = {'n', 'ne', 'nw'}                                                         # the bolt leaves him beyond, behind his crown
GAME_VIEWS = ('e', 'w', 's', 'n')


def export():
    """For the game (tools/wolf_export.py), same shape as dir_ashcaller.export(): v (stand, walk x12, idle patches), b (strikes), c {dir: {kind:
    {h, r}}} his casts in all 8 views, ho {dir: [x, y]} where the Ember Bolt leaves his hands. His wisp is part of every picture (no live
    whirl, unlike the ashcaller). x = 0 his middle, y = 0 the row his feet stand on."""
    patch = __import__('wolf_export').patch
    al = [f for v in ORDER for f in VIEWS[v]['idle'] + VIEWS[v]['walk']]; half = max(abs(x) for f in al for x, y in f)
    out = {'por': 1, 'pal': PAL, 't': EATK, 'ms': IDLE_MS, 'wms': WALK_MS, 'v': {}, 'b': {}, 'c': {}, 'far': sorted(FAR), 'ho': {}}
    grid = lambda f: X.cut([f], half)[0]
    def pose(f): p = X.pose(f); return {'rows': p['rows'], 'ox': half - p['ax'], 'by': p['by']}
    for v in ORDER:
        st = grid(VIEWS[v]['stand'])
        out['v'][v] = {'stand': st, 'walk': [grid(f) for f in VIEWS[v]['walk']], 'idle': [patch(st, grid(f)) for f in VIEWS[v]['idle']]}
        if v in GAME_VIEWS: out['b'][v] = {k: pose(f) for k, f in BITES[v].items()}
        out['c'][v] = {n: {k: [pose(f) for f in q] for k, q in zip('hr', hr)} for n, hr in CASTS[v].items()}
        out['ho'][v] = list(CAST_TO[v])
    return out


# ---- pictures (true light: his own colours on a plain dark ground, never brightened) ----
BG = (40, 42, 38); RGB = {k: tuple(int(h[i:i + 2], 16) for i in (1, 3, 5)) for k, h in PAL.items()}
NAMES = dict(s='South', se='South-east', e='East', ne='North-east', n='North', nw='North-west', w='West', sw='South-west')
def draw(im, f, cx, gy, box):
    for (x, y), c in f.items():
        if box[0] <= cx + x < box[2] and box[1] <= gy + y < box[3]: im.putpixel((cx + x, gy + y), RGB[c])


def board(get, k, views=ORDER, cw=52, ch=56, gy=50, cols=4, guide=False, label=True):
    """Cells of cw x ch game pixels, enlarged k times (nearest), the compass name big in each corner."""
    im = Image.new('RGB', (cw * cols, ch * -(-len(views) // cols)), BG)
    for j, v in enumerate(views):
        x, y = j % cols * cw, j // cols * ch; draw(im, get(v), x + cw // 2, y + gy, (x, y, x + cw, y + ch))
        if guide:
            for r in (0, 9, 12, 16, 20, 28, 30):
                for q in range(0, cw, 3): im.putpixel((x + q, y + gy + T + r), (255, 80, 200))
    im = im.resize((im.width * k, im.height * k), Image.NEAREST)
    if label:
        d = ImageDraw.Draw(im); d.fontmode = '1'; font = ImageFont.load_default(size=34)
        for j, v in enumerate(views): d.text((j % cols * cw * k + 8, j // cols * ch * k + 6), NAMES.get(v, '') if isinstance(v, str) else '', fill=(240, 236, 220), font=font)
    return im


def clips(out):
    B = lambda get: board(get, 6)
    gif(out + '/tallow-stand.gif', [B(lambda v: VIEWS[v]['idle'][i]) for i in range(12)], IDLE_MS)
    gif(out + '/tallow-walk.gif', [B(lambda v: VIEWS[v]['walk'][i]) for i in range(12)] * 2, WALK_MS * 2)
    F, D = [], []
    for i in range(4): F.append(B(lambda v: VIEWS[v]['idle'][i + 6])); D.append(160)
    for k, t in zip(('wind', 'smear', 'hit', 'rec'), EATK): F.append(B(lambda v: BITES[v][k])); D.append(t * 1000)
    for i in range(4): F.append(B(lambda v: VIEWS[v]['idle'][i + 6])); D.append(160)
    gif(out + '/tallow-attack.gif', F, D)
    F, D = [], []
    for i in range(3): F.append(B(lambda v: VIEWS[v]['idle'][i + 6])); D.append(160)
    for i in range(4): F.append(B(lambda v: CASTS[v]['bolt'][0][i])); D.append(CAST_T * 250)
    for i in range(2): F.append(B(lambda v: CASTS[v]['bolt'][1][i])); D.append(REL_T[i] * 1000)
    for i in range(3): F.append(B(lambda v: VIEWS[v]['idle'][i + 6])); D.append(160)
    gif(out + '/tallow-cast-bolt.gif', F, D)
    F, D = [], []
    for i in range(3): F.append(B(lambda v: VIEWS[v]['idle'][i])); D.append(160)
    for i in range(5): F.append(B(lambda v: CASTS[v]['birth'][1][i])); D.append(BIRTH_T[i] * 1000)
    for i in range(3): F.append(B(lambda v: VIEWS[v]['idle'][i + 9])); D.append(160)
    gif(out + '/tallow-cast-birth.gif', F, D)
    F, D = [], []
    for i in range(3): F.append(B(lambda v: VIEWS[v]['idle'][i])); D.append(160)
    for i in range(3): F.append(B(lambda v: CASTS[v]['brand'][1][i])); D.append(BRAND_T[i] * 1000)
    for i in range(4): F.append(B(lambda v: VIEWS[v]['idle'][i + 3])); D.append(160)
    gif(out + '/tallow-cast-brand.gif', F, D)


if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    for i in range(12): assert VIEWS['s']['idle'][i] == X.tallow_idle(i), ('the front idle must stay the approved one', i)
    board(lambda v: VIEWS[v]['stand'], 6, guide=True).save(out + '/turntable.png')
    strip = lambda name, fs, n, k=5: board(lambda q: fs(q[0])[q[1]], k, [(v, i) for v in ORDER for i in range(n)], cols=n * 2, label=False).save(out + '/' + name)
    strip('walk.png', lambda v: VIEWS[v]['walk'][::3], 4); strip('attack.png', lambda v: list(BITES[v].values()), 4)
    strip('cast.png', lambda v: [CASTS[v]['bolt'][0][0], CASTS[v]['bolt'][0][3]] + CASTS[v]['bolt'][1], 4)
    used = {c for v in ORDER for f in VIEWS[v]['idle'] + VIEWS[v]['walk'] + list(BITES[v].values()) + [f for h, r in CASTS[v].values() for f in h + r] for c in f.values()}
    assert used <= set(PAL), used - set(PAL)
    clips(out); print('ok', out)
