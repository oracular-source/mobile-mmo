"""Card M8 (Art 1, Dec 19): the cult summoner in 8 directions: standing (the approved wisp idle), walking, his flame slam and his Cinder Lash cast.
Live in the game since CULT8 (Dec 20, tools/wolf_export.py). Same recipe as the zealot and the ashcaller (tools/dir_cult.py, tools/dir_ashcaller.py; the ashcaller's helpers are
copied here, not imported). Colours, crown, robe and the wisp idle come straight from his approved front (LOOK/PALS.summoner in
tools/cult_looks.py, its frame() idle, and cult_export.py), never retyped: the front view IS that picture, checked pixel for pixel.

Drawn on points: x = 0 the middle of his body, y = 0 the row his feet stand on. Rows below are counted down from his top (flame tips).

MODEL SHEET, off the approved front (LOOK.summoner), used in every view:
  24 rows, 19 wide. CROWN rows 0-4: flame tips row 0, flames row 1, wax rows 2-3, a dull bronze band row 4 (9 px with its outline); three
  candles 3 px apart (x -3, 0, +3). The crown is a ring, so it is the same in every view: only the face under it turns.
  HOOD rows 5-9, 9 px wide; orange trim row 6, eyes row 7 (x -1/+1 front, 0/+2 three-quarter, one at the edge +3 side, none from behind with
  a fold down the middle), chin row 9 (11 px). SHOULDERS rows 10-11 (13 / 15 px). ROPE BELT row 14. HEM: bronze trim row 21, 19 px from the
  front and the diagonals, 17 from the side. BOOTS rows 22-23, 2 px each.
  ARMS (front): shoulder (5, 12), elbow (9, 9), hand (7, 3): upper arm 5.0 px, forearm 6.3 px; every pose keeps to those (checked below).
  Both hands are raised to candle height, cupping the wisp that grows above his crown.
HANDS: he uses both hands together (cupping, then thrusting), so nothing swaps sides; his right hand leads every thrust and cast, and the arm
  on the far side of him is drawn behind his body (se, e, ne far arm = his left; sw, w, nw far arm = his right).
LIGHT from the left in every view: the left views are the right ones' outline lit again (relit), never a mirrored picture.

HIS WAY OF MOVING (owner OK'd own movement per cultist, Dec 16): upright and careful so his candle crown never spills. No bob at all while
  walking (the ashcaller and zealot dip; he doesn't), small shuffling steps under a hem that sways a pixel, both hands kept up, and the three
  flames lean back away from where he goes. His idle keeps playing as he walks: the wisp keeps growing between his hands and flies off behind him.

REFERENCES, technique only (searched "pixel art robed caster 8 directions", "video game candle crown monk sprite"; itch.io robed-mage 8-dir
  sheets, OpenGameArt candle flames): 1) a long robe walks by its hem and feet only, the torso stays put; 2) small 2-pixel candle flames read
  best as a bright core under a darker tip, and lean as one piece, the tip a pixel back; 3) raised arms on a side view sit along the near side
  of the head with the far arm mostly hidden behind it. Our own design kept; nothing copied.
PICTURES, not code: every frame here is a pixel picture, wisp, motes and lash included. Nothing needs to be drawn live.
  python3 tools/dir_summoner.py <out folder>   -> turntable.png, walk.png, attack.png, cast.png and the owner's GIFs"""
import math, os, sys
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import cult_looks as L
import cult_export as X
import dir_cult as Z
from dir_cult import gif
from cult_export import over, ball, sparks, motes, BURST, WISP
from cult_looks import rim, stamp

PAL = L.PALS['summoner']; S = L.LOOK['summoner']; W = 19; H = len(S); T = 1 - H
CROWN = S[:5]
SE = CROWN + [
    ".....kCBBBBBbk.....", ".....kCBtttttk.....", ".....kCBfefefk.....", ".....kCBfffffk.....", "....kCBBtffftbk....",
    "...kCBBBBBtttBbk...", "..kCBBBBBaaHaaBbk..", "..kCBBBBkaHaadkbk..", "..kCBBBkaaHaadkbk..", "..kBBBBkrrrrrrkbk..",
    ".kCBBBBkHaaaadkbk..", ".kCBBBbkHaadadkbk..", ".kCBBBbkHaadadkbk..", ".kBBBBkHaaadaadkbk.", ".kCBBbkHaadaaaddkbk",
    ".kCBBbkHaadaaaddkbk", ".kBbBkyyyyyyyyyykbk", "..kkkkuukkkkkuukkk.", "......kk.....kk...."]
E = CROWN + [
    ".....kCBBBBBbk.....", ".....kCBBBtttk.....", ".....kCBBBtfek.....", ".....kCBBBtffk.....", "....kCBBBBbttk.....",
    "....kCBBBBBBttk....", "...kCBBBBBaHaak....", "...kCBBBBkaHadk....", "...kCBBBBkHaadk....", "...kCBBBBkrrrrk....",
    "..kCBBBBbkHaadk....", "..kCBBBBbkHaadk....", "..kCBBBBbkHadadk...", "..kCBBBBbkHadadk...", ".kCBBBBBbkHaadadk..",
    ".kCBBBBBbkHaadadk..", ".kBbBBbBbkyyyyyyk..", "..kkkkuukkkuukk....", "......kk...kk......"]
NE = CROWN + [
    ".....kCBBBBBbk.....", ".....kCBBBbBbk.....", ".....kCBBBbBbk.....", ".....kCBBBbBbk.....", "....kCBBBBbBbbk....",
    "...kCBBBBBbBBbbk...", "..kCBBttttttttBbk..", "..kCBBBBBBBBBBbdk..", "..kCBBBbBBBBbBbdk..", "..kCBBBbBBBBbBbrk..",
    ".kCBBBBbBBbBbBbdk..", ".kCBBBBbBBbBbBbdk..", ".kCBBBBbBBbBbBbdk..", ".kCBBBBbBBBbBBbadk.", ".kCBBBBbBBBbBBBbadk",
    ".kCBBBBbBBBbBBBbadk", ".kBbBBbBBBbBBbBbyyk", "..kkkkuukkkkkuukkk.", "......kk.....kk...."]
N = CROWN + [
    ".....kCBBBBBbk.....", ".....kCBBbBBbk.....", ".....kCBBbBBbk.....", ".....kCBBbBBbk.....", "....kCBBBbBBBbk....",
    "...kCBBBBbBBBBbk...", "..kCBtttttttttBbk..", "..kCBBBBBBBBBBBbk..", "..kCBBbBBBBBbBBbk..", "..kCBBbBBBBBbBBbk..",
    ".kCBBBbBBbBBbBBBbk.", ".kCBBBbBBbBBbBBBbk.", ".kCBBBbBBbBBbBBBbk.", ".kCBBBbBBbBBbBBBbk.", "kCBBBbBBBbBBBbBBBbk",
    "kCBBBbBBBbBBBbBBBbk", "kBbBbbBBBbBBBbBBbbk", ".kkkkkuukkkuukkkkk.", "......kk...kk......"]


def relit(rows):
    """The other side of him, with the light still coming from the left (copied from dir_ashcaller.py)."""
    out = []
    for r in rows:
        r = r[::-1]
        for a, b in (('kd', 'kH'), ('Hk', 'dk'), ('kb', 'kC'), ('Ck', 'bk')): r = r.replace(a, b)
        out.append(r)
    return out


BODY = {'s': S, 'se': SE, 'e': E, 'ne': NE, 'n': N, 'nw': relit(NE), 'w': relit(E), 'sw': relit(SE)}
for v, r in BODY.items(): assert len(r) == H and all(len(q) == W for q in r), (v, [(i, len(q)) for i, q in enumerate(r) if len(q) != W])
ORDER = ['s', 'se', 'e', 'ne', 'n', 'nw', 'w', 'sw']
V = {'s': (0, 1), 'se': (1, 1), 'e': (1, 0), 'ne': (1, -1), 'n': (0, -1), 'nw': (-1, -1), 'w': (-1, 0), 'sw': (-1, 1)}
MIRROR = {'sw': 'se', 'w': 'e', 'nw': 'ne'}                  # left views take the right view's arm geometry, x turned round
UPPER, FORE = 5.0, 6.4                                       # his front arm: 5.0 and 6.3 px


def mx(v, P): return [(-x, y) for x, y in P] if v in MIRROR else P
def base(v): return MIRROR.get(v, v)


# ---- arms raised, cupping the wisp: [(points, near?)], y counted down from his top. Far arms are drawn behind his body. ----
UP = {'s':  [([(-5, 12), (-9, 9), (-7, 3)], 1), ([(5, 12), (9, 9), (7, 3)], 1)],
      'se': [([(-4, 12), (-8, 9), (-6, 3)], 1), ([(5, 12), (8, 9), (7, 4)], 0)],
      'e':  [([(1, 12), (5, 9), (6, 3)], 1), ([(0, 12), (4, 9), (4, 3)], 0)],     # side on: both hands up ahead of his face, the far one behind
      'ne': [([(5, 12), (9, 9), (7, 3)], 1), ([(-4, 12), (-7, 9), (-6, 4)], 0)],
      'n':  [([(-5, 12), (-9, 9), (-7, 3)], 1), ([(5, 12), (9, 9), (7, 3)], 1)]}
WX = {'s': 0, 'se': 1, 'e': 3, 'ne': 1, 'n': 0}             # where the wisp floats over his crown
SPREAD = {'s': 11, 'se': 9, 'e': 5, 'ne': 9, 'n': 11}         # how wide the motes come in from
for q in UP.values():
    for P, _ in q: assert math.dist(P[0], P[1]) <= UPPER + 0.01 and math.dist(P[1], P[2]) <= FORE + 0.01, P


def arms(v, sets, dn=0, lift=0, lean=0):
    """-> (near arms, far arms) as pixels: the sleeve from cult_looks (lit on top), outlined; lift raises the hands, lean shifts the shoulders."""
    near, far = {}, {}
    for P, n in sets:
        P = mx(v, P); pts = [(x + (lean if j else 0), T + y + dn - (lift if j == 2 else 0)) for j, (x, y) in enumerate(P)]
        (near if n else far).update(L.arm(*pts))
    return near, far


def flick(rows, f, tip=0, short=False):
    """His three flames: core and tip trade places every other beat (the approved flicker); tip leans the tips back, short pulls them low."""
    out = [r.replace('G', '1').replace('g', '2').replace('1', 'gG'[(y + f) % 2]).replace('2', 'Gg'[(y + f) % 2]) for y, r in enumerate(rows)]
    if short: out[0] = '.' * W
    elif tip: out[0] = out[0][-tip:] + out[0][:-tip]          # tip +1 leans the tips right, -1 left
    return out


def feet_runs(rows):
    r = rows[-1]; runs = []; x = 0
    while x < W:
        if r[x] == 'k':
            s = x
            while x < W and r[x] == 'k': x += 1
            runs.append((s - W // 2, x - s))
        else: x += 1
    return runs


def body(v, dn=0, beat=None, f=0, lean=0, tip=0, short=False):
    """His robe and crown, no arms. dn: a breath (the approved idle); beat 0-3: a small careful step (no dip, the crown stays level);
    lean: his top half goes this far across (strikes only)."""
    rows = flick(BODY[v], f, tip, short); px = L.grid(L.breathe(rows, H - 6) if dn else rows, W); out = {}
    dx = V[v][0]; side = v in ('e', 'w')
    for (x, y), c in px.items():
        if beat is not None and y >= -1: continue             # boots drawn below
        s = 0 if y > -H * 0.42 else max(-1, min(1, lean)) if y > X.HOODN['summoner'] - H else lean
        if beat is not None and y >= -3:
            if not side: s += (1, 0, -1, 0)[beat]             # the hem sways a pixel to one side and back
            elif beat % 2 == 0 and x * dx < -2: s -= dx       # side on: the cloak's tail trails a pixel behind on each step
        out[(x + s, y)] = c
    if beat is not None:
        a, b = sorted(feet_runs(BODY[v]))
        if side: F = [(a[0] - 1, b[0] + 1), (a[0], b[0]), (a[0] - 1, b[0] + 1), (a[0], b[0])][beat]
        else: F = [(a[0],), (a[0], b[0]), (b[0],), (a[0], b[0])][beat]
        sway = 0 if side else (1, 0, -1, 0)[beat]
        for x, c in enumerate(BODY[v][-2]):                    # the boot-top row: lifted boots go dark under the hem
            if c != '.': out[(x - W // 2 + sway, -1)] = 'k'
        for fx in F:
            for e in range(2): out[(fx + e + sway * (not side), -1)] = 'u'; out[(fx + e, 0)] = 'k'
    return out


def wisp_at(g, x, bottom): return rim(stamp(X.BIG[g], x - len(X.BIG[g][0]) // 2, bottom - len(X.BIG[g]) + 1))


def figure(v, i, beat=None):
    """Idle phase i (0-11, the approved 12-frame idle), standing (beat None) or walking (beat 0-3, idle still playing)."""
    walking = beat is not None; dx = V[v][0]; dn = 0 if walking else int(3 <= i <= 8); f = i // 2 % 2
    tip = -dx if walking else 0; short = walking and dx == 0 and beat % 2 == 1
    B = body(v, dn, beat, f, tip=tip, short=short); Tn = T + dn
    near, far = arms(v, UP[base(v)], dn, int(i > 8))
    wx = (-1 if v in MIRROR else 1) * WX[base(v)]; sp = SPREAD[base(v)]
    if walking: wx -= dx                                       # the wisp trails a pixel behind him
    ws = {}
    if i < 10:
        gi = 0 if i < 3 else 1 if i < 6 else 2                 # spark, wisp, big wisp; from phase 9 it flies up (and back, walking)
        ws = wisp_at(gi, wx - (dx * 2 * max(0, i - 8) if walking else 0), Tn - 5 - max(0, i - 8) * 4)
    out = over(far, B, near, ws) if far else over(B, near, ws)
    for j in range(6):                                         # motes drawn in from his hands and candles
        t = (j / 6 + i / 12) % 1; sx = 1 if j % 2 else -1
        out.setdefault((wx + sx * round(sp * (1 - t)), Tn - 2 - round(4 * t) - j % 3), 'G' if t > 0.5 else 'g')
    return out


IDLE_ORDER = [(i + 4) % 12 for i in range(12)]                # the game's order: he stands with the wisp already between his hands
IDLE_MS = [160] * 12
def idle(v): return [figure(v, p) for p in IDLE_ORDER]
def walk(v): return [figure(v, IDLE_ORDER[i], i % 4) for i in range(12)]          # three small steps to one turn of the idle


# ---- the strike and the cast. Every arm keeps to his front arm's lengths (asserted). y counted down from his top. ----
#        thrust: both hands pushed where he faces             rec: hands coming back in to his chest
POSE = {'s':  dict(hit=[([(-5, 12), (-8, 15), (-9, 19)], 1), ([(5, 12), (2, 15), (-3, 17)], 1)],
                   rec=[([(-5, 12), (-8, 14), (-4, 15)], 1), ([(5, 12), (8, 14), (4, 15)], 1)]),
        'se': dict(hit=[([(-4, 12), (-1, 15), (4, 17)], 1), ([(5, 12), (8, 14), (7, 17)], 0)],
                   rec=[([(-4, 12), (-6, 15), (-2, 16)], 1), ([(5, 12), (8, 14), (5, 16)], 0)]),
        'e':  dict(hit=[([(-1, 12), (3, 12), (9, 11)], 1), ([(0, 12), (4, 11), (10, 10)], 0)],
                   rec=[([(-1, 12), (2, 15), (6, 14)], 1), ([(0, 12), (3, 14), (7, 13)], 0)]),
        'ne': dict(hit=[([(5, 12), (8, 8), (10, 3)], 1), ([(-4, 12), (-1, 8), (4, 4)], 0)],
                   rec=[([(5, 12), (9, 14), (7, 16)], 1), ([(-4, 12), (-7, 14), (-5, 16)], 0)]),
        'n':  dict(hit=[([(-5, 12), (-5, 7), (-1, 2)], 1), ([(5, 12), (5, 7), (2, 2)], 1)],
                   rec=[([(-5, 12), (-8, 14), (-5, 16)], 1), ([(5, 12), (8, 14), (5, 16)], 1)])}
for v, q in POSE.items():
    for k, sets in q.items():
        for P, _ in sets: assert math.dist(P[0], P[1]) <= UPPER + 0.01 and math.dist(P[1], P[2]) <= FORE + 0.01, (v, k, P, 'longer than his front arm')
BOW = {'s': (-15, 4), 'n': (-11, -9)}                       # front and back: the slam bows out on his right side, not over his face
TO = {'s': (-9, 19), 'se': (7, 18), 'e': (13, 10), 'ne': (11, 0), 'n': (0, -7)}      # where the slammed flame lands, per view
LASH = {'s': (-1, 0.25), 'se': (1, 0.3), 'e': (1, 0), 'ne': (0.8, -0.7), 'n': (0.2, -1)}     # the Cinder Lash's way out of his hands


def to(v, dy=0):
    x, y = TO[base(v)]; return ((-x if v in MIRROR else x), T + y + dy)


def swing(a, b, sh):
    """The bend of the streak: bows out away from his shoulders (copied from dir_ashcaller.py)."""
    m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); u = (m[0] - sh[0], m[1] - sh[1]); l = math.hypot(*u)
    if l < 1.5: u = (-(b[1] - a[1]), b[0] - a[0]); l = math.hypot(*u)
    R = (math.dist(a, sh) + math.dist(b, sh)) / 2
    return round(sh[0] + u[0] / l * R * 1.45), round(sh[1] + u[1] / l * R * 1.45)


def streak(a, m, b, w, hot, cool):
    """The fire's path from a to b, pulled toward m: a crescent, thin where it starts, hot on the inside (copied from dir_ashcaller.py)."""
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


def lay(v, B, A, *fire):
    near, far = A
    if V[v][1] < 0 and v != 'ne' and v != 'nw': return over(far, B, near, *fire)
    return over(far, B, *fire, near) if V[v][1] > 0 else over(far, B, near, *fire)


def burst(v, c):
    s = -1 if V[v][0] < 0 else 1
    return {(c[0] + s * x, c[1] + y): 'gFG'[j % 3] for j, (x, y) in enumerate(BURST) if c[1] + y <= 0}


def attack(v):
    """[wind, smear, hit, rec]: the flame between his raised hands grows to a wisp, then both hands slam it where he faces."""
    dx = V[v][0]; P = POSE[base(v)]; wx = (-1 if v in MIRROR else 1) * WX[base(v)]; c = to(v)
    top = (wx, T - 6); hand = lambda k: arms(v, P[k], 0, 0, dx); sgn = -1 if v in MIRROR else 1
    bow = (sgn * BOW[base(v)][0], T + BOW[base(v)][1]) if base(v) in BOW else swing(top, c, (0, T + 12))
    un, uf = arms(v, UP[base(v)], 0, 1, -dx)
    return {'wind': over(uf, body(v, lean=-dx), un, wisp_at(1, wx - dx, T - 5)),
            'smear': lay(v, body(v, 1, lean=dx), hand('hit'), streak(top if base(v) != 'n' else (-10, T + 4), bow, c, 5, 'G', 'F'), ball(*c, 1.8, 'G', 'F', 'g')),
            'hit': lay(v, body(v, 1, lean=dx), hand('hit'), burst(v, c), ball(*c, 3.2, 'G', 'F', 'g')),
            'rec': lay(v, body(v), arms(v, P['rec']), sparks(c[0], c[1] + 2, [(0, 0), (3 * (dx or 1), 2), (-2, 3), (4, -3)], 'gz'))}


CAST_TO = {}                                                  # where the lash reaches, per view: the game's Cinder Lash leaves from there
def cast(v):
    """Cinder Lash (the approved idea from every side): an orb of fire swells between his raised hands as the bar fills, motes drawn in
    (4 held frames); then both hands thrust where he faces and the orb lashes out as a whip of fire (the release), then the empty hands come in."""
    dx = V[v][0]; wx = (-1 if v in MIRROR else 1) * WX[base(v)]; h = []
    for i in range(4):
        near, far = arms(v, UP[base(v)], i % 2, i // 2)
        h.append(over(far, body(v, i % 2), near, motes(wx, T - 6, 10, i, 5 + 2 * i, 'Gg'), ball(wx, T - 5 - i // 2 + i % 2, 1.5 + i * 0.8, 'G', 'F', 'g')))
    c = to(v); lx, ly = LASH[base(v)]; lx = -lx if v in MIRROR else lx; l = math.hypot(lx, ly); u = (lx / l, ly / l); n = (-u[1], u[0]); lash = {}
    for q in range(61):                                       # a whip of fire, 15 px, waving, hot core with a darker edge under it
        j = q / 4; w = math.sin(j * 0.75) * 2 * min(1, j / 4); x, y = c[0] + u[0] * j + n[0] * w, c[1] + u[1] * j + n[1] * w
        if round(y) <= -1: lash[(round(x), round(y))] = 'F'
    for (x, y) in list(lash):
        for e in ((0, 1), (1, 0)):
            if y + e[1] <= -1: lash.setdefault((x + e[0], y + e[1]), 'g')
    end = max(lash, key=lambda p: (p[0] - c[0]) * u[0] + (p[1] - c[1]) * u[1]); CAST_TO[v] = end
    r = lay(v, body(v, 1, lean=dx), arms(v, POSE[base(v)]['hit'], 1, 0, dx), lash, ball(*c, 2.2, 'G', 'F', 'g'))
    return h, [r, attack(v)['rec']]


VIEWS = {v: {'stand': figure(v, IDLE_ORDER[0]), 'idle': idle(v), 'walk': walk(v)} for v in ORDER}
BITES = {v: attack(v) for v in ORDER}
CASTS = {v: cast(v) for v in ORDER}
EATK = [0.33, 0.05, 0.07, 0.12]                               # EATK_T.summoner, js/anim.js
CAST_T = 1.2; REL_T = [0.12, 0.12]                            # js/data/mobs.js Cinder Lash dur, cult_export.py casts()
GAME_VIEWS = ('e', 'w', 's', 'n')                             # js/render.js dirBite picks only these four for a strike


def export():
    """For the game (tools/wolf_export.py, after the owner's OK), same keys as dir_ashcaller.export(): v (stand, walk x4 step pictures,
    idle patches over the stand, plus wi: 12 walking pictures as patches over walk[i % 4], since his wisp idle keeps playing as he walks and
    is drawn as pictures, not in code), b (strikes), c {dir: {h, r}} his Cinder Lash in all 8 views, ho {dir: [x, y]} where the lash reaches.
    wh is empty and far lists no views: nothing of his is drawn live. x = 0 his middle, y = 0 the row his feet stand on."""
    patch = __import__('wolf_export').patch
    allf = [f for v in ORDER for f in VIEWS[v]['idle'] + VIEWS[v]['walk']]
    half = max(abs(x) for f in allf for x, y in f)
    out = {'por': 1, 'pal': PAL, 't': EATK, 'ms': IDLE_MS, 'v': {}, 'b': {}, 'c': {}, 'wh': {}, 'far': [], 'ho': {}}
    top = min(y for f in allf for x, y in f)
    grid = lambda f: [''.join(f.get((x, y), '.') for x in range(-half, half + 1)) for y in range(top, 1)]
    def pose(f): p = X.pose(f); return {'rows': p['rows'], 'ox': half - p['ax'], 'by': p['by']}
    for v in ORDER:
        st = grid(VIEWS[v]['stand']); wk = [grid(VIEWS[v]['walk'][b]) for b in range(4)]
        out['v'][v] = {'stand': st, 'walk': wk, 'idle': [patch(st, grid(f)) for f in VIEWS[v]['idle']],
                       'wi': [patch(wk[i % 4], grid(f)) for i, f in enumerate(VIEWS[v]['walk'])]}
        if v in GAME_VIEWS: out['b'][v] = {k: pose(f) for k, f in BITES[v].items()}
        out['c'][v] = {k: [pose(f) for f in q] for k, q in zip('hr', CASTS[v])}
        out['ho'][v] = list(CAST_TO[v])
    return out


# ---- pictures (copied from dir_ashcaller.py; taller cells for the wisp flying off) ----
BG = (112, 118, 104); RGB = {k: tuple(int(h[i:i + 2], 16) for i in (1, 3, 5)) for k, h in PAL.items()}
NAMES = dict(s='South', se='South-east', e='East', ne='North-east', n='North', nw='North-west', w='West', sw='South-west')
CW, CH, GY = 46, 52, 47


def draw(im, f, cx, gy, box):
    for (x, y), c in f.items():
        if box[0] <= cx + x < box[2] and box[1] <= gy + y < box[3]: im.putpixel((cx + x, gy + y), RGB[c])


def board(get, k, views=ORDER, cw=CW, ch=CH, gy=GY, cols=4, guide=False, label=True):
    im = Image.new('RGB', (cw * cols, ch * -(-len(views) // cols)), BG)
    for j, v in enumerate(views):
        x, y = j % cols * cw, j // cols * ch; draw(im, get(v), x + cw // 2, y + gy, (x, y, x + cw, y + ch))
        if guide:
            for r in (0, 4, 7, 10, 14, 21, 23):
                for q in range(0, cw, 3): im.putpixel((x + q, y + gy + T + r), (255, 80, 200))
    im = im.resize((im.width * k, im.height * k), Image.NEAREST)
    if label:
        d = ImageDraw.Draw(im); d.fontmode = '1'; font = ImageFont.load_default(size=34)
        for j, v in enumerate(views): d.text((j % cols * cw * k + 8, j // cols * ch * k + 6), NAMES.get(v, '') if isinstance(v, str) else '', fill=(240, 236, 220), font=font)
    return im


def clips(out):
    B = lambda get: board(get, 8)
    gif(out + '/summoner-stand.gif', [B(lambda v: VIEWS[v]['idle'][i]) for i in range(12)], IDLE_MS)
    gif(out + '/summoner-walk.gif', [B(lambda v: VIEWS[v]['walk'][i]) for i in range(12)], [170] * 12)
    F, D = [], []
    for i in range(4): F.append(B(lambda v: VIEWS[v]['idle'][i])); D.append(160)
    for k, t in zip(('wind', 'smear', 'hit', 'rec'), EATK): F.append(B(lambda v: BITES[v][k])); D.append(t * 1000)
    for i in range(8, 12): F.append(B(lambda v: VIEWS[v]['idle'][i])); D.append(160)
    gif(out + '/summoner-attack.gif', F, D)
    F, D = [], []
    for i in range(3): F.append(B(lambda v: VIEWS[v]['idle'][i])); D.append(160)
    for i in range(4): F.append(B(lambda v: CASTS[v][0][i])); D.append(CAST_T * 250)
    for i in range(2): F.append(B(lambda v: CASTS[v][1][i])); D.append(REL_T[i] * 1000)
    for i in range(8, 12): F.append(B(lambda v: VIEWS[v]['idle'][i])); D.append(160)
    gif(out + '/summoner-cast.gif', F, D)


if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    for i in range(12):
        un = {(x - L.W // 2 - 4, y - L.GY): c for (x, y), c in L.frame('summoner', i).items()}
        assert un == figure('s', i), ('the front must stay the approved picture', i, set(un.items()) ^ set(figure('s', i).items()))
    board(lambda v: VIEWS[v]['stand'], 8, guide=True).save(out + '/turntable.png')
    strip = lambda name, fs, n, k=5: board(lambda q: fs(q[0])[q[1]], k, [(v, i) for v in ORDER for i in range(n)], cols=n * 2, label=False).save(out + '/' + name)
    strip('walk.png', lambda v: VIEWS[v]['walk'], 4); strip('attack.png', lambda v: list(BITES[v].values()), 4); strip('cast.png', lambda v: [CASTS[v][0][0], CASTS[v][0][3]] + CASTS[v][1], 4)
    used = {c for v in ORDER for f in VIEWS[v]['idle'] + VIEWS[v]['walk'] + list(BITES[v].values()) + CASTS[v][0] + CASTS[v][1] for c in f.values()}; assert used <= set(PAL), used - set(PAL)
    clips(out); export(); print('ok', out)
