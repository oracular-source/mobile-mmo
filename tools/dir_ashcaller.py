"""Card M8 (Art 2, Dec 17): the fen ashcaller in 8 directions: standing, walking, his fistful of embers and his Ash Bolt cast.
DRAFT, not in the game. Same recipe as the zealot (tools/dir_cult.py); colours, sleeve, ball, sparks and breathing come straight from his
approved front pictures (tools/cult_looks.py, tools/cult_export.py), never retyped.

Drawn on points like cult_export.py: x = 0 the middle of his body, y = 0 the row his feet stand on.

MODEL SHEET, off the approved front (LOOK.ashcaller), used in every view:
  24 rows. Hood tip row 0, hood 9 px wide from row 6, rust trim over the face row 6, eyes row 7, chin row 9, shoulders rows 10-11, rope-thin
  rust belt row 14, ash on the hem row 21, boots row 23. Hem 19 px wide from the front, 18 on the diagonals, 16 from the side.
  The hood's tip bends BACK and a little to his left: one bend in space, so on screen it sits at +1.5 s, -1 se, -3 e, -3 ne, -1.5 n, +1 nw, +3 w, +3 sw.
  Open palm 11 px out, 10 px up (row 13), the same height in every view.
HANDS: right-handed. The ember is on the viewer's left from the front (s, se, sw), on the viewer's right from behind (n, ne, nw), and held out
  AHEAD of him going e and w (near arm going east, far arm, behind him, going west).
LIGHT from the left in every view: the left views share the right ones' outline but are lit again (relit), with their own hood tip and hand.
TOWARD or AWAY: two eyes = toward you, one at the edge = side, none and a fold down the hood with the rust collar line = away.

HIS WAY OF MOVING: he carries a live fire, so he glides. The palm stays dead level while his body dips, the long hem swings like a bell, and
  the whirl of ash and embers keeps turning and streams out behind him.
  python3 tools/dir_ashcaller.py <out folder>   -> turntable.png, walk.png, attack.png, cast.png and the owner's GIFs"""
import math, os, re, sys
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import cult_looks as L
import cult_export as X
from dir_cult import gif
from cult_export import over, ball, sparks, motes, BURST

PAL = L.PALS['ashcaller']; S = L.LOOK['ashcaller']; W = 19; H = len(S); T = 1 - H
SE = ["........kk.........", "........kCk........", "........kCBk.......", ".......kCBbk.......", ".......kCBBbk......", "......kCBBBbk......",
      ".....kCBBttttk.....", ".....kCBBefefk.....", ".....kCBBffffk.....", ".....kCBbtfftk.....", "....kCBBBBtttbk....", "...kCBBBBaaHaabk...",
      "..kCBBBBkaHaadkbk..", "..kCBBBkaaHaadkbk..", "..kBBBBkttttttkbk..", ".kCBBBBkHaaaadkbk..", ".kCBBBbkHaadadkbk..", ".kCBBBbkHaadadkbk..",
      ".kBBBBkHaaadaadkbk.", ".kCBBbkHaadaaaddkbk", ".kCBBbkHaadaaaddkbk", ".kBzBkzHzaZazaZdzkk", "..kkZkkzkkzkZkkzkk.", "......kk.....kk...."]
E = ["........kk.........", "........kCk........", "........kCBk.......", ".......kCBbk.......", ".......kCBBbk......", "......kCBBBbk......",
      ".....kCBtttttk.....", ".....kCBfefefk.....", ".....kCBfffffk.....", ".....kCbtffftk.....", "....kCBBBtttBbk....", "...kCBBBaaHaaBbk...",
      "..kCBBBkaaHaadkbk..", "..kCBBkaaaHaadkbk..", "..kBBBktttttttkbk..", ".kCBBBkHaaaaadkbk..", ".kCBBbkHaadaadkbk..", ".kCBBbkHaadaadkbk..",
      ".kBBBkHaaadaaadkbk.", ".kCBbkHaadaaadadkbk", ".kCBbkHaadaaadadkbk", ".kBzkzHzaZazaZzdzkk", "..kkZkkzkkzkZkkzkk.", "......kk.....kk...."]
E = [".....kk............", ".....kCk...........", ".....kCBk..........", "......kCBbk........", "......kCBBbk.......", "......kCBBBbk......",
     ".....kCBBBtttk.....", ".....kCBBBtfek.....", ".....kCBBBtffk.....", ".....kCBBBbttk.....", "....kCBBBBBttk.....", "...kCBBBBBaHaak....",
     "...kCBBBBkaHadk....", "...kCBBBBkHaadk....", "...kCBBBBkttttk....", "..kCBBBBbkHaadk....", "..kCBBBBbkHaadk....", "..kCBBBBbkHadadk...",
     "..kCBBBBbkHadadk...", ".kCBBBBBbkHaadadk..", ".kCBBBBBbkHaadadk..", ".kBzBBzBbkZzazZzk..", "..kkZkkzkkkzkZkk...", "......kk...kk......"]
NE = ["......kk...........", "......kCk..........", "......kCBk.........", "......kCBBk........", "......kCBBbk.......", "......kCBBBbk......",
      ".....kCBBBBBbk.....", ".....kCBBBbBbk.....", ".....kCBBBbBbk.....", ".....kCBBBbBbk.....", "....kCBBBBbBbbk....", "...kCBBttttttBbk...",
      "..kCBBBBBBBBBBbdk..", "..kCBBBbBBBBbBbdk..", "..kCBBBbBBBBbBbtk..", ".kCBBBBbBBbBbBbdk..", ".kCBBBBbBBbBbBbdk..", ".kCBBBBbBBbBbBbdk..",
      ".kCBBBBbBBBbBBbadk.", ".kCBBBBbBBBbBBBbadk", ".kCBBBBbBBBbBBBbadk", ".kBzBBbzBBZbBzBbzzk", "..kkZkkzkkzkZkkzkk.", ".....kk.....kk....."]
N = [".......kk..........", ".......kCk.........", ".......kCBk........", "......kCBbk........", "......kCBBbk.......", "......kCBBBbk......",
     ".....kCBBBBBbk.....", ".....kCBBbBBbk.....", ".....kCBBbBBbk.....", ".....kCBBbBBbk.....", "....kCBBBbBBBbk....", "...kCBtttttttBbk...",
     "..kCBBBBBBBBBBBbk..", "..kCBBbBBBBBbBBbk..", "..kCBBbBBBBBbBBbk..", ".kCBBBbBBbBBbBBBbk.", ".kCBBBbBBbBBbBBBbk.", ".kCBBBbBBbBBbBBBbk.",
     ".kCBBBbBBbBBbBBBbk.", "kCBBBbBBBbBBBbBBBbk", "kCBBBbBBBbBBBbBBBbk", "kBzBbzBBZbBzBbBzbbk", ".kkZkkzkkzkZkkzkkk.", ".....kk.....kk....."]


def relit(rows):
    """The other side of him, with the light still coming from the left."""
    out = []
    for r in rows:
        r = r[::-1]
        for a, b in (('kd', 'kH'), ('Hk', 'dk'), ('kb', 'kC'), ('Ck', 'bk')): r = r.replace(a, b)
        out.append(r)
    return out


BODY = {'s': S, 'se': SE, 'e': E, 'ne': NE, 'n': N, 'nw': relit(SE[:6] + NE[6:]), 'w': relit(E), 'sw': relit(NE[:6] + SE[6:])}
for v, r in BODY.items(): assert len(r) == H and all(len(q) == W for q in r), (v, [(i, len(q)) for i, q in enumerate(r) if len(q) != W])
ORDER = ['s', 'se', 'e', 'ne', 'n', 'nw', 'w', 'sw']
V = {'s': (0, 1), 'se': (1, 1), 'e': (1, 0), 'ne': (1, -1), 'n': (0, -1), 'nw': (-1, -1), 'w': (-1, 0), 'sw': (-1, 1)}      # the way he faces, on screen
FAR = {'n', 'nw', 'w'}                                       # his right arm is on the far side: drawn behind him
REST = {'s': [(-5, 13), (-9, 15), (-11, 13)], 'se': [(-4, 13), (-8, 15), (-10, 13)], 'sw': [(-5, 13), (-9, 15), (-11, 13)],
        'e': [(0, 13), (5, 16), (11, 13)], 'w': [(-3, 13), (-7, 15), (-11, 13)],
        'ne': [(6, 13), (9, 15), (11, 13)], 'n': [(5, 13), (9, 15), (11, 13)], 'nw': [(5, 13), (8, 15), (10, 13)]}        # y counted down from his hood's tip


def body(v, dn=0, lean=0, beat=None):
    """His robe, no arm. dn: a pixel down (a breath, or a foot landing). lean: his top half goes this far across. beat 0-3: a step."""
    r = L.breathe(BODY[v], H - 6) if dn else BODY[v]; px = L.grid(r, W); dx = V[v][0]; out = {}
    side = v in 'ew'
    for (x, y), c in px.items():
        if beat is not None and y == 0: continue              # the boots are put in below
        s = 0 if y > -H * 0.42 else max(-1, min(1, lean)) if y > X.HOODN['ashcaller'] - H else lean
        if beat is not None and y >= -5:
            if not side: s = (1, 0, -1, 0)[beat] if y >= -4 else 0                  # the bell swings to one side and back
            elif beat % 2 == 0 and y >= -4 and x * dx < -1:                         # side on: the cloak's tail kicks out behind on each step
                s = -dx
                if x == -2 * dx: out.setdefault((x, y), c)
            elif beat % 2 == 0 and y >= -3 and x * dx >= 5: s = dx; out.setdefault((x, y), 'a' if c == 'k' else c)
        out[(x + s, y)] = c
    if beat is not None:                                      # boots: one planted, the other lifted out of sight under the hem
        if side: F = [(-5, 5), (0, 2), (-5, 5), (0, 2)][beat] if dx > 0 else [(-6, 4), (-2, 0), (-6, 4), (-2, 0)][beat]; w = 3 if beat % 2 == 0 else 2
        else: F = [(-4,), (-4, 3), (3,), (-4, 3)][beat]; w = 2
        for f in F:
            for e in range(w): out[(f + e, 0)] = 'k'
    return out


def whirl(hx, hy, i, blow=(0, 0)):
    """Ash and embers whirling up out of his palm: the approved idle, dot for dot, bent back by blow as he moves. -> (near his palm, the rest)"""
    a, b = {(hx, hy - 2): 'G', (hx - 1, hy - 2): 'g', (hx + 1, hy - 2): 'g', (hx, hy - 3): 'g'}, {}
    for n in range(22):
        up = (n / 22 + i / 12) % 1; y = hy - 3 - round(up * (15 - 4 * abs(blow[0]) + 3 * blow[1])); t = up * 9 + n * 2.1
        x = hx + round(math.sin(t) * (1 + up * (4.2 - 1.4 * abs(blow[0])))) - round(blow[0] * 13 * up ** 1.4)
        c = 'G' if up < 0.2 else 'g' if up < 0.5 else 'Z' if up < 0.8 else 'z'; q = a if up < 0.3 or not blow[0] else b
        if (x, y) not in q or c in 'gG': q[(x, y)] = c
        if n % 3 == 0 and up > 0.25: q[(x + 1, y)] = 'Z' if up > 0.5 else 'g'
    return a, b


def pts(v, P, dn=0, hold=False): return [(x, T + y + (dn if j < len(P) - 1 or not hold else 0)) for j, (x, y) in enumerate(P)]


def figure(v, i, dn=0, beat=None):
    """Standing (beat None: the approved 12-frame idle) or walking with the whirl still turning."""
    B = body(v, dn, beat=beat); P = pts(v, REST[v], dn, beat is not None); go = V[v] if beat is not None else (0, 0)
    n = math.hypot(*go) or 1; near, back = whirl(*P[-1], i, (go[0] / n, go[1] / n)); arm = L.arm(*P)
    if v in FAR: return over(back, near, arm, B)
    out = over(back, B, arm)
    for p, c in near.items():
        if p not in out or c in 'gG': out[p] = c
    return out


IDLE_MS = [160] * 12
def idle(v): return [figure(v, i, int(3 <= i <= 8)) for i in range(12)]
def walk(v): return [figure(v, i, (1, 0, 1, 0)[i % 4], i % 4) for i in range(12)]          # three strides to one turn of the whirl


# ---- the strike and the cast. Every y is counted down from the hood's tip ----
#        wind: arm to the hand, the ember     bend of the streak   hit: arm, where the ember lands
HITS = {'s':  ([(-5, 13), (-12, 8), (-11, 0)], (-11, -3), (-21, 16), [(-5, 13), (-7, 17), (-3, 19)], (-1, 23)),
        'se': ([(-4, 13), (-11, 8), (-10, 0)], (-10, -3), (18, -8),  [(-4, 13), (2, 15), (8, 17)], (11, 20)),
        'e':  ([(0, 13), (-9, 8), (-10, 0)], (-10, -3), (15, -11),     [(0, 13), (5, 14), (11, 13)], (15, 12)),
        'ne': ([(6, 13), (9, 5), (3, -2)], (1, -5), (16, -12),       [(6, 13), (10, 11), (13, 7)], (15, 4)),
        'n':  ([(5, 13), (12, 10), (12, 4)], (13, 1), (12, -12),     [(5, 13), (9, 6), (4, -1)], (1, -5)),
        'nw': ([(5, 13), (11, 8), (10, 0)], (10, -3), (-2, -15),     [(2, 12), (-7, 9), (-11, 4)], (-13, 0)),
        'w':  ([(2, 13), (9, 8), (9, 0)], (9, -3), (-15, -11),       [(-2, 13), (-6, 14), (-11, 13)], (-15, 12)),
        'sw': ([(-5, 13), (-12, 8), (-11, 0)], (-11, -3), (-21, 5),  [(-5, 13), (-9, 16), (-10, 17)], (-12, 20))}
REC = {'s': [(-5, 13), (-8, 17), (-7, 19)], 'se': [(-4, 13), (-4, 17), (2, 18)], 'e': [(0, 13), (4, 17), (9, 17)], 'ne': [(6, 13), (9, 12), (12, 10)],
       'n': [(5, 13), (10, 11), (10, 7)], 'nw': [(4, 13), (8, 12), (9, 8)], 'w': [(-3, 13), (-6, 17), (-10, 17)], 'sw': [(-5, 13), (-9, 17), (-10, 18)]}
#       cast: the ember lifted over his head
LIFT = {'s': [(-5, 13), (-12, 9), (-11, 1)], 'se': [(-4, 13), (-11, 9), (-10, 1)], 'e': [(0, 13), (8, 11), (9, 1)], 'ne': [(6, 13), (12, 9), (11, 1)],
        'n': [(5, 13), (12, 9), (11, 1)], 'nw': [(5, 13), (11, 9), (10, 1)], 'w': [(-3, 13), (-9, 10), (-9, 1)], 'sw': [(-5, 13), (-12, 9), (-11, 1)]}


def streak(a, m, b, w, hot, cool):
    """The fire's path from a to b, pulled toward m: a crescent, thin where it starts, hot on the inside."""
    px = {}
    for j in range(201):
        t = j / 200; u = 1 - t; x, y = (u * u * a[q] + 2 * u * t * m[q] + t * t * b[q] for q in (0, 1))
        d = [2 * u * (m[q] - a[q]) + 2 * t * (b[q] - m[q]) for q in (0, 1)]; l = math.hypot(*d) or 1; n = (d[1] / l, -d[0] / l)
        if n[0] * (m[0] - (a[0] + b[0]) / 2) + n[1] * (m[1] - (a[1] + b[1]) / 2) < 0: n = (-n[0], -n[1])      # outward = toward the bend
        k = w * (0.15 + 0.85 * min(1, t * 1.3))
        for e in range(int(k * 2) + 1):
            p = (round(x + n[0] * (e / 2 - k / 2)), round(y + n[1] * (e / 2 - k / 2))); c = hot if e / 2 < k * 0.5 else cool
            if px.get(p) != hot: px[p] = c
    return px


def lay(v, B, arm, *fire):
    """Going away or west the fire and the far arm are behind him; toward you they are in front."""
    if v in FAR: return over(*fire, arm, B)
    return over(*[f for f in fire], B, arm) if v == 'ne' else over(B, *fire, arm)


def down(p): return (p[0], T + p[1])
def attack(v):
    """[wind, smear, hit, rec]: a fistful of embers, over the top and into you, toward wherever he faces."""
    wa, we, bend, ha, he = HITS[v]; dx = V[v][0]; arm = lambda P, lean=0: L.arm((P[0][0] + lean, T + P[0][1]), *[down(p) for p in P[1:]])
    w, b, h = down(we), down(bend), down(he); hand = down(ha[-1])
    return {'wind': lay(v, body(v, lean=-dx), arm(wa, -dx), sparks(*w, [(-2, -3), (1, -5), (3, -2), (-3, 0)], 'gG'), ball(*w, 2.3, 'G', 'g')),
            'smear': lay(v, body(v, 1, dx), arm(ha, dx), streak(w, b, h, 5, 'G', 'g')),
            'hit': lay(v, body(v, 1, dx), arm(ha, dx), {(h[0] + (x if dx >= 0 else -x), h[1] + y): 'gGg'[j % 3] for j, (x, y) in enumerate(BURST)}, ball(*h, 2.6, 'G', 'g')),
            'rec': lay(v, body(v), arm(REC[v]), sparks(hand[0], hand[1], [(dx * 3, 3), (dx * 5, 5), (dx * 2 - 1, 6), (4, 1)], 'gzgz'))}


def cast(v):
    """Ash Bolt, the approved idea from every side: the ember lifted high swells as the bar fills, sparks drawn in (4 held frames); then it is flung where he
    faces (the release), and the empty hand comes down. The bolt itself is the game's."""
    P = [down(p) for p in LIFT[v]]; hx, hy = P[-1]; dx, dy = V[v]; _, _, bend, ha, he = HITS[v]
    h = [lay(v, body(v, i % 2), L.arm(*P), motes(hx, hy - 5, 9, i, 5 + i * 2, 'Gg'), ball(hx, hy - 4 - i // 2, 1.2 + i * 0.75, 'G', 'g')) for i in range(4)]
    to = (he[0] + dx * 2, T + he[1] + dy * 2 - (4 if dy == 0 else 0)); arm = [(ha[0][0] + dx, T + ha[0][1])] + [down(p) for p in ha[1:]]
    r = lay(v, body(v, 1, dx * 2), L.arm(*arm), streak((hx, hy - 4), down(bend), to, 2.5, 'g', 'z'), ball(*to, 3, 'G', 'g'))
    return h, [r, attack(v)['rec']]


VIEWS = {v: {'stand': figure(v, 0), 'idle': idle(v), 'walk': walk(v)} for v in ORDER}
BITES = {v: attack(v) for v in ORDER}
CASTS = {v: cast(v) for v in ORDER}
EATK = [0.33, 0.05, 0.07, 0.12]                               # EATK_T.ashcaller, js/anim.js
CAST_T = 1.0; REL_T = [0.1, 0.13]                             # js/data/mobs.js Ash Bolt, cult_export.py casts()


def export():
    """For the game, same shape as dir_cult.export(): v (stand, walk x4, idle patches), b (all 8 strikes), and what the zealot hasn't got: v.<dir>.stroll (the
    whirl over each walking beat, 12 patches) and c (casts {dir: {h, r}} as {rows, ox, by})."""
    patch = __import__('wolf_export').patch; half = 24; out = {'por': 1, 'pal': PAL, 't': EATK, 'ms': IDLE_MS, 'v': {}, 'b': {}, 'c': {}}
    grid = lambda f: X.cut([f], half)[0]
    def pose(f): p = X.pose(f); return {'rows': p['rows'], 'ox': half - p['ax'], 'by': p['by']}
    for v in ORDER:
        st = grid(VIEWS[v]['stand']); wk = [grid(f) for f in VIEWS[v]['walk']]
        out['v'][v] = {'stand': st, 'walk': wk[:4], 'idle': [patch(st, grid(f)) for f in VIEWS[v]['idle']], 'stroll': [patch(wk[i % 4], f) for i, f in enumerate(wk)]}
        out['b'][v] = {k: pose(f) for k, f in BITES[v].items()}; out['c'][v] = {k: [pose(f) for f in q] for k, q in zip('hr', CASTS[v])}
    return out


# ---- pictures ----
BG = (112, 118, 104); RGB = {k: tuple(int(h[i:i + 2], 16) for i in (1, 3, 5)) for k, h in PAL.items()}
NAMES = dict(s='S', se='SE', e='E', ne='NE', n='N', nw='NW', w='W', sw='SW')
def draw(im, f, cx, gy, box):
    for (x, y), c in f.items():
        if box[0] <= cx + x < box[2] and box[1] <= gy + y < box[3]: im.putpixel((cx + x, gy + y), RGB[c])


def board(get, k, views=ORDER, cw=46, ch=42, gy=36, cols=4, guide=False, label=True):
    """Cells of cw x ch game pixels, enlarged k times (nearest), the compass name in each corner."""
    im = Image.new('RGB', (cw * cols, ch * -(-len(views) // cols)), BG)
    for j, v in enumerate(views):
        x, y = j % cols * cw, j // cols * ch; draw(im, get(v), x + cw // 2, y + gy, (x, y, x + cw, y + ch))
        if guide:
            for r in (0, 6, 7, 14, 21, 23):
                for q in range(0, cw, 3): im.putpixel((x + q, y + gy + T + r), (255, 80, 200))
    im = im.resize((im.width * k, im.height * k), Image.NEAREST)
    if label:
        d = ImageDraw.Draw(im); d.fontmode = '1'; font = ImageFont.load_default(size=20)
        for j, v in enumerate(views): d.text((j % cols * cw * k + 8, j // cols * ch * k + 6), NAMES[v] if isinstance(v, str) and v in NAMES else '', fill=(240, 236, 220), font=font)
    return im


def clips(out):
    B = lambda get: board(get, 8)
    gif(out + '/ash-walk.gif', [B(lambda v: VIEWS[v]['walk'][i]) for i in range(12)], [170] * 12)
    F, D = [], []
    for i in range(4): F.append(B(lambda v: VIEWS[v]['idle'][i])); D.append(160)
    for k, t in zip(('wind', 'smear', 'hit', 'rec'), EATK): F.append(B(lambda v: BITES[v][k])); D.append(t * 1000)
    for i in range(8, 12): F.append(B(lambda v: VIEWS[v]['idle'][i])); D.append(160)
    gif(out + '/ash-attack.gif', F, D)
    F, D = [], []
    for i in range(3): F.append(B(lambda v: VIEWS[v]['idle'][i])); D.append(160)
    for i in range(4): F.append(B(lambda v: CASTS[v][0][i])); D.append(CAST_T * 250)
    for i in range(2): F.append(B(lambda v: CASTS[v][1][i])); D.append(REL_T[i] * 1000)
    for i in range(8, 12): F.append(B(lambda v: VIEWS[v]['idle'][i])); D.append(160)
    gif(out + '/ash-cast.gif', F, D)
    gif(out + '/ash-turn.gif', [board(lambda v: VIEWS[v]['idle'][(j * 6 + i) % 12], 12, [o], cols=1, cw=52, ch=44, gy=39) for j, o in enumerate(ORDER) for i in range(6)], [160] * 48)


if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    un = {(x - L.W // 2 - 4, y - L.GY): c for (x, y), c in L.frame('ashcaller', 5).items()}; assert un == VIEWS['s']['idle'][5], 'the front must stay the approved picture'
    board(lambda v: VIEWS[v]['stand'], 8, guide=True).save(out + '/turntable.png')
    strip = lambda name, fs, n, k=5: board(lambda q: fs(q[0])[q[1]], k, [(v, i) for v in ORDER for i in range(n)], cols=n * 2, label=False).save(out + '/' + name)
    strip('walk.png', lambda v: VIEWS[v]['walk'], 4); strip('attack.png', lambda v: list(BITES[v].values()), 4); strip('cast.png', lambda v: [CASTS[v][0][0], CASTS[v][0][3]] + CASTS[v][1], 4)
    used = {c for v in ORDER for f in VIEWS[v]['idle'] + VIEWS[v]['walk'] + list(BITES[v].values()) + CASTS[v][0] + CASTS[v][1] for c in f.values()}; assert used <= set(PAL), used - set(PAL)
    clips(out); export()
