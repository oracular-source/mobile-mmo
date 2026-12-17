"""Card M8 draft (Art 2, Dec 15): the Weeping Bride in 8 directions: standing (with her idle), gliding, and her two-handed claw.
Same VIEWS / BITES / export() as tools/dir_skel.py, so tools/wolf_export.py can take it after the owner's OK. DRAFT, not in the game.

MODEL SHEET, measured off the approved picture (REDO_SPR.bride, js/data/sprites.js), read from the file, never retyped:
  22 rows. Crown row 0, 5 px wide; face opening rows 3-7, 5 px wide, eyes on row 4 with a dark hollow under each on row 5;
  veil 11 px wide at the eyes, 15 at the chest; roses (3 x 3, dusty red, one green leaf) on rows 10-12, on her middle line;
  gown starts under the veil and flares to 17 px; mud on the hem rows 18-20; loose tatters row 21. No legs and no hands showing
  (standing and gliding her hands stay under the veil; the claws come out only for the attack).
  Light from the left. Both eyes, face and roses sit on one middle line, so this picture really is the FRONT view: S is the approved
  picture pixel for pixel , with her train swept to one side. Every other view is drawn from these numbers on the same middle line.

GAIT: she has no step frames in the game, the whole picture dips 1 px every other beat: a glide. Kept: head, veil and waist dip 1 px,
the hem stays on the ground row and the tatters and train drag behind her.

HANDS: she holds nothing (the roses are pinned to the gown). Her attack is both bare hands out of the veil. Her RIGHT hand always leads
(higher and longer): viewer's left from the front, viewer's right from behind, the near arm going right, the far arm going left.
Today's one attack picture has the long arm on the viewer's right, so the front attack is the other way round from it.

REFERENCES looked at for technique only: small RPG women in long gowns in 4 directions (OpenGameArt: "Vampires Rework", "Gypsy").
Taken: from the side the chest is narrow and the skirt runs back into a point; from behind the hair or veil is one big plain mass that
covers most of the gown; the face opening is what tells front, side and back apart.
BRIDE1 (owner, Dec 16: "have her pull them out fast and swipe ... in like one motion"): a new first picture, 'rise', with the claws
coming out from under the veil on their way up; no picture is held, so out, up and across read as one move. Claws, arms and glide unchanged.
ROUND 4 (v0.618, owner: claws bigger, "middle ground", "some claws out"): round 2's thin hands kept, nails 3 px instead of 1, splayed, in her
eyes' cold white against a hand one shade greyer, with a dark edge where they cross her gown. From the front her hands hang straight with the
claws down (round 2 curled them sideways over the gown, where they tangled). Standing and gliding, two nails of each visible hand hang
past the veil's edge (2 px); her body, veil, timing, arm paths and claw marks are unchanged.
  python3 tools/dir_bride.py <out folder>   -> turntable.png, walk.png, attack.png (sheets) and the owner's GIFs"""
import math, os, re, sys, json
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = open(os.path.join(HERE, '..', 'js', 'data', 'sprites.js'), encoding='utf8').read()
APPROVED = json.loads(re.search(r'const REDO_SPR=.*?"bride":(\[.*?\])', SRC).group(1))
PAL = json.loads(re.search(r'const REDO_PAL=.*?"bride":(\{.*?\})', SRC).group(1))
BW, MID, GROUND, H = 23, 11, 21, 22          # body grid: 23 wide, her middle line on col 11, tatters on row 21
CW, CH, OX, OY = 53, 46, 15, 13              # work canvas, and where the body grid sits on it
T = [0.16, 0.08, 0.08, 0.12]                 # EATK_T.bride, js/anim.js (BRIDE1: was 0.54 / 0.05, a held pose and then a swipe)
RISE = 0.5                                   # the first half of the wind-up is 'rise': the claws already on their way up
BEAT = 1 / 6                                 # walkFrame, js/render.js: six beats a second


def pad(rows): return [r.ljust(BW, '.')[:BW] for r in rows]
def mir(rows): return [r[::-1] for r in rows]


S = pad(['....' + r for r in APPROVED])
SE = pad([
    ".........kkkkk.........",
    "........kvVVVvk........",
    ".......kvVVVVVvk.......",
    "......kvVVVffffvk......",
    "......kvVVffefeFk......",
    "......kvVVfftfFtk......",
    ".....kvVVvvfFFFfvk.....",
    ".....kvVVvvvfFfvvk.....",
    "....kvVVvvvgggggvvk....",
    "....kvVVvvGggggGgvk....",
    "....kvVvvvGggbBgGvk....",
    "....kvvvvGggbBLbGvk....",
    "....kvVvvGgggbbgGvk....",
    "...kvVvvvGgggggggGk....",
    "...kvvvvGggggggggGk....",
    "..kvvvvvGgggggggggGk...",
    "..kvvGGGggGggggGgggk...",
    ".kggGgggGgggGggggGgk...",
    ".kgMggMgggMgggMggMgk...",
    ".kMMgMMgMMMgMMMgMMMk...",
    "..kMkkMkkkMkkkMkkMk....",
    "...k..k...k...k..k....."])
E = pad([
    ".........kkkkk.........",
    "........kvVVVvk........",
    ".......kvVVVVVvk.......",
    "......kvVVVVVvfFk......",
    "......kvVVVVvffeFk.....",
    "......kvVVVvvfftFk.....",
    ".....kvVVVVvvffFFk.....",
    ".....kvVVVvvvvFFk......",
    "....kvVVVvvvvGgvk......",
    "....kvVVvvvvGggggk.....",
    "....kvVVvvvvGgggbBk....",
    "...kvVVvvvvGgggbLbk....",
    "...kvVvvvvvGggggbbk....",
    "...kvVvvvvGgggggGk.....",
    "..kvVvvvvvGgggggggk....",
    "..kvvvvvvGggggggggk....",
    ".kvvvvGGGgggGgggGggk...",
    ".kggGGggggGggggGgggk...",
    "kgMggMgggMgggMgggMgk...",
    "kMMgMMgMMMgMMMgMMMMk...",
    ".kMkkMkkkMkkkMkkkMk....",
    "..k..k...k...k...k....."])
N = pad([
    ".........kkkkk.........",
    "........kvVVVvk........",
    ".......kvVVVVVvk.......",
    "......kvVVVVVVvvk......",
    "......kvVVvVVVvvk......",
    "......kvVVvVVvvvk......",
    ".....kvVVvVVVvvvvk.....",
    ".....kvVVvVVvvGvvk.....",
    "....kvVVvVVVvvGvvvk....",
    "....kvVVvVVvvvGvvvk....",
    "....kvVGvVVvvGvvvvk....",
    "....kvVGvVVvvGvGvvk....",
    "....kvVGvVvvvGvGvvk....",
    "....kvVGvVvvvvGGvvk....",
    "...kvvGvvvvGvvGvvvvk...",
    "...kGvGGvvvGGvvGGvGk...",
    "...kgGGgGGGggGGggGgk...",
    "..kggGgggGgggGgggGggk..",
    "..kgMggMggMgggMggMgMk..",
    "..kMMgMMgMMMgMMMgMMMk..",
    "...kMkkMkkkMkkkMkkMk...",
    "....k..k...k...k..k...."])
NE = pad([
    ".........kkkkk.........",
    "........kvVVVvk........",
    ".......kvVVVVVvk.......",
    "......kvVVVVVVvvk......",
    "......kvVVVvVVvfFk.....",
    "......kvVVvVVvvfFk.....",
    ".....kvVVVvVVvvfFk.....",
    ".....kvVVvVVvvGvvk.....",
    "....kvVVvVVvvvGvvk.....",
    "....kvVVvVVvvGvvggk....",
    "...kvVVGvVvvvGvvGgk....",
    "...kvVGvVVvvGvvvGgk....",
    "...kvVGvVvvvGvvGggk....",
    "..kvVvGvVvvGvvvGggk....",
    "..kvvGvvvvvGvvGggggk...",
    "..kGvvGGvvGGvvGggggk...",
    ".kgGGgggGGggGGggGggk...",
    ".kggGgggGgggGggggGgk...",
    "kgMggMgggMggMgggMgMk...",
    "kMMgMMgMMMgMMgMMMgMk...",
    ".kMkkMkkkMkkMkkkMkk....",
    "..k..k...k..k...k......"])
BODY = {'s': S, 'se': SE, 'e': E, 'ne': NE, 'n': N, 'nw': mir(NE), 'w': mir(E), 'sw': mir(SE)}
BACK = {'e': -1, 'se': -1, 'ne': -1, 'w': 1, 'sw': 1, 'nw': 1, 's': 0, 'n': 0}     # which side her train is on
TEAR = {'s': 10, 'se': 12, 'e': 15, 'w': 7, 'sw': 10}                              # the column the tear runs down; none from behind


# ---- her hem: the tatters (rows 20-21) swing, the train drags. Only these move, as in her approved idle ----
def tatters(rows, move):
    """move(col) -> how far each loose end shifts this frame."""
    r20, r21 = rows[20], rows[21]; x0, x1 = r20.index('k'), r20.rindex('k')
    a = ['.'] * BW; b = ['.'] * BW
    for x in range(x0, x1 + 1): a[x] = 'k'
    for x, ch in enumerate(r21):
        if ch == 'k': q = max(x0 + 1, min(x1 - 1, x + move(x))); a[q] = 'M'; b[q] = 'k'
    return rows[:20] + [''.join(a), ''.join(b)]


def drag(rows, side):
    """The skirt's rear edge trails one pixel further (rows 17-19)."""
    out = list(rows)
    for y in (17, 18, 19):
        r = rows[y]; x = r.index('k') if side < 0 else r.rindex('k')
        if side < 0 and x > 0: out[y] = r[1:x + 2] + r[x + 1:]
        elif side > 0 and x < BW - 1: out[y] = r[:x] + r[x - 1:-1]
    return out


def dip(rows): return ['.' * BW] + rows[:15] + rows[16:]       # everything above the skirt sinks 1 px, the hem stays down


def glide(v):
    r = BODY[v]; b = BACK[v]
    if b: return [r, dip(tatters(r, lambda x: b)), tatters(drag(r, b), lambda x: b), dip(tatters(drag(r, b), lambda x: 0))]
    return [r, dip(tatters(r, lambda x: -1)), r, dip(tatters(r, lambda x: 1))]


def idle(v):
    """Her approved idle in every view: 12 frames of 0.24 s, tatters drawn in on frames 3-8, a tear on 6-8."""
    r = BODY[v]; out = []
    inn = tatters(r, lambda x: 1 if x < MID + 1 else -1)
    for i in range(12):
        f = list(inn if 3 <= i <= 8 else r)
        if v in TEAR and 6 <= i <= 8: y, x = i - 1, TEAR[v]; f[y] = f[y][:x] + 'e' + f[y][x + 1:]
        out.append(f)
    return out


# ---- drawing on the work canvas ----
def canvas(rows=None, lean=0):
    c = [['.'] * CW for _ in range(CH)]
    if rows:
        for y, r in enumerate(rows):
            for x, ch in enumerate(r):
                if ch != '.': c[OY + y][OX + x + (lean if y < 15 else 0)] = ch
    return c


def line(a, b):
    n = max(abs(b[0] - a[0]), abs(b[1] - a[1]), 1)
    return [(round(a[0] + (b[0] - a[0]) * i / n + 1e-6), round(a[1] + (b[1] - a[1]) * i / n + 1e-6)) for i in range(n + 1)]


def paint(c, px, under=False):
    for (x, y), ch in px.items():
        X, Y = OX + x, OY + y
        if 0 <= X < CW and 0 <= Y < CH and not (under and c[Y][X] != '.'): c[Y][X] = ch
        if ch == 'e' and not under:             # a nail over her own pale gown gets a dark edge, or it melts into it
            for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                if (x + i, y + j) not in px and c[Y + j][X + i] in 'gGvVMbBL': c[Y + j][X + i] = 'k'
    return c


# Round 4 (owner, Dec 15: "I want her claws to be bigger ... kind of middle ground ... I do want some claws out"; the motion stays).
# The hand is round 2's, unchanged: 5 px across, a 1 px wrist. What grew is the nails: 3 px each instead of 1, the same on both hands and in
# every view. They are her eyes' cold white ('e') with the hand one shade down in sleeve grey ('v'), because her ground is dark: dark nails
# vanished there. One px of ground always shows between two nails, so they never join into a mitt; over her own pale gown that gap is
# drawn black (see paint).
# Cells are (out along the hand, sideways toward where the claw is going): skin, the grey between, then the nails, root to tip.
HAND = {'spread': ([(0, 0), (1, -1), (1, 0), (1, 1), (2, 0)], [(2, -1), (2, 1)],
                   [[(2, -2), (3, -2), (4, -3)], [(3, 0), (4, 0), (5, 0)], [(2, 2), (3, 2), (4, 3)]]),        # wide open: wind-up and mid-swipe
        'hook': ([(0, 0), (1, -1), (1, 0), (1, 1), (2, -1)], [(2, 0)],
                 [[(3, -1), (4, -1), (5, 0)], [(2, 1), (3, 1), (4, 2)], [(1, 2), (1, 3), (2, 4)]])}           # bent: the hit, and drawing back


def arm(pts, aim, pose, to, wide=False):
    """A veiled arm through pts, 1 px of grey sleeve (wide: 2 px, for arms held out toward you, thin again at the wrist), then her hand
    pointing along aim, its claws curling toward to. Gives the pixels and the three nail roots (the claw marks run from there, as before)."""
    px = {}; pts = [tuple(q) for q in pts]
    for a, b in zip(pts, pts[1:]):
        for q in line(a, b): px[q] = 'v'
    (x, y), (ax, ay), (tx, ty) = pts[-1], aim, to
    if wide:
        for y0 in range(pts[0][1], y - 2): px[(x + 1, y0)] = 'G'
    at = lambda q: (x + ax * q[0] + tx * q[1], y + ay * q[0] + ty * q[1]); skin, gap, nails = HAND[pose]
    for q in skin: px[at(q)] = 'v'
    edge = [(a + i, b + j) for a, b in px for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1))]          # the outline goes round sleeve and skin only
    for q in gap: px[at(q)] = 'G'
    for n in nails:
        for q in n: px[at(q)] = 'e'
    for q in edge: px.setdefault(q, 'k')
    return px, [at(n[0]) for n in nails]


def rake(cx, cy, tips, a0, a1):
    """The claw marks: one thin broken pale arc per finger, each on its own nail's path, over the same sweep (a0 to a1) as round 1."""
    px = {}
    R = sorted((math.hypot(x - cx, y - cy) for x, y in tips), reverse=True)
    for i in (1, 2): R[i] = min(R[i], R[i - 1] - 2)          # never so close that the three lines run together
    for i, r in enumerate(R[::-1]):
        n = int(abs(a1 - a0) / 180 * math.pi * r * 1.4)
        for k in range(n + 1):
            f = k / n
            if f < 0.12 * i or (f < 0.45 and k % 3 == 2): continue
            a = math.radians(a0 + (a1 - a0) * f)
            px[(round(cx + r * math.cos(a)), round(cy - r * math.sin(a)))] = 'V' if f > 0.6 else 'g'
    return px


UP, DOWN, LEFT, RIGHT = (0, -1), (0, 1), (-1, 0), (1, 0)


def attack(v):
    r = BODY[v]; f = {}
    if v in 'ew':
        s = 1 if v == 'e' else -1; X = lambda x: x if s > 0 else 2 * MID - x; out = (s, 0)
        P = lambda *q: [(X(x), y) for x, y in q]
        # near / far arm: going right her right arm is the near one, going left it is the far one. The right arm always leads.
        def arms(c, lead, low, aim, pose, to, marks=False):
            A, B = arm(P(*lead), aim, pose, to), arm(P(*low), aim, pose, to)
            near, far = (A, B) if s > 0 else (B, A)
            paint(c, near[0]); paint(c, far[0], True)
            if marks: paint(c, rake(X(10), 9, A[1], 62 if s > 0 else 118, -28 if s > 0 else 208), True)     # last and behind, so the claws stay clear
            return c
        f['rise'] = arms(canvas(r), [(13, 12), (19, 12)], [(13, 14), (18, 15)], out, 'spread', UP)
        f['wind'] = arms(canvas(r, -s), [(13, 10), (19, 7), (20, 1)], [(13, 12), (21, 11), (25, 8)], UP, 'spread', out)
        f['smear'] = arms(canvas(dip(r), s), [(13, 10), (19, 6), (24, 6)], [(13, 13), (20, 13)], DOWN, 'spread', out, True)
        f['hit'] = arms(canvas(dip(r), s), [(14, 9), (21, 9)], [(13, 15), (19, 16)], out, 'hook', DOWN)
        f['rec'] = arms(canvas(r), [(14, 10), (19, 10)], [(13, 15), (19, 17)], out, 'hook', DOWN)
    elif v == 's':
        # her right hand is on the viewer's left
        c = canvas(r); paint(c, arm([(5, 11), (1, 10)], LEFT, 'spread', UP)[0], True); f['rise'] = paint(c, arm([(17, 11), (21, 11)], RIGHT, 'spread', UP)[0], True)
        c = canvas(r); paint(c, arm([(6, 9), (3, 5), (2, 0)], UP, 'spread', RIGHT)[0], True); f['wind'] = paint(c, arm([(17, 9), (20, 6), (20, 3)], UP, 'spread', RIGHT)[0], True)
        # coming at you the sleeves are closer, so 2 px wide, and they hang over the gown either side of the roses with the claws below
        A, tips = arm([(5, 11), (4, 18)], DOWN, 'spread', RIGHT, True)[0], [(4, 20), (6, 20), (6, 18)]        # the arcs run where they did
        c = canvas(dip(r)); paint(c, arm([(17, 11), (17, 14)], DOWN, 'spread', LEFT, True)[0]); f['smear'] = paint(paint(c, A), rake(14, 10, tips, 165, 300), True)
        c = canvas(dip(r)); paint(c, arm([(16, 11), (16, 16)], DOWN, 'spread', LEFT, True)[0]); f['hit'] = paint(c, arm([(8, 11), (8, 20)], DOWN, 'spread', RIGHT, True)[0])
        c = canvas(r); paint(c, arm([(16, 11), (16, 14)], DOWN, 'spread', LEFT, True)[0]); f['rec'] = paint(c, arm([(5, 11), (5, 15)], DOWN, 'spread', RIGHT, True)[0])
    else:
        # away: both arms go up past her veil on either side, her right hand on the viewer's right; the rake crosses above her head
        up = lambda c, right, left, pose, aim=UP: (paint(c, arm(right, aim, pose, LEFT if aim == UP else UP)[0], True), paint(c, arm(left, aim, pose, RIGHT if aim == UP else UP)[0], True))[0]
        c = canvas(r); paint(c, arm([(17, 11), (21, 10)], RIGHT, 'spread', UP)[0], True); f['rise'] = paint(c, arm([(5, 11), (1, 11)], LEFT, 'spread', UP)[0], True)
        f['wind'] = up(canvas(r), [(17, 10), (21, 8), (23, 4)], [(5, 10), (2, 9), (0, 7)], 'spread')
        R = [(17, 9), (20, 2), (18, -4)]
        f['smear'] = paint(up(canvas(r), R, [(5, 9), (3, 5), (3, 2)], 'spread', LEFT), rake(11, 7, arm(R, LEFT, 'spread', UP)[1], -5, 125), True)
        f['hit'] = up(canvas(r), [(17, 9), (18, 3), (16, -3)], [(5, 9), (4, 3), (5, 0)], 'hook')
        f['rec'] = up(canvas(r), [(17, 10), (20, 7), (20, 5)], [(5, 10), (2, 8), (2, 7)], 'hook')
    return f



VIEWS = {v: {'stand': canvas(BODY[v]), 'walk': [canvas(q) for q in glide(v)],
             'idle': [canvas(q) for q in idle(v)]} for v in BODY}
BITES = {v: attack(v) for v in 'ewsn'}


# ---- for the game: the same shape as dir_skel.export(), plus her idle in the two side views ('idle': e / w rows, 'ms') ----
def crop(c, x0, x1, y1=None):
    ys = [y for y, q in enumerate(c) if set(q) != {'.'}]
    return [''.join(q[x0:x1]) for q in c[(OY if y1 is not None else ys[0]):(y1 if y1 is not None else ys[-1]) + 1]]


def export():
    L, R, g = OX, OX + BW, OY + GROUND; b = {}
    v = {k: {'stand': crop(V['stand'], L, R, g), 'walk': [crop(f, L, R, g) for f in V['walk']]} for k, V in VIEWS.items()}
    for k, F in BITES.items():
        b[k] = {}
        for n, c in F.items():
            xs = [x for q in c for x, ch in enumerate(q) if ch != '.']; ys = [y for y, q in enumerate(c) if set(q) != {'.'}]
            b[k][n] = {'rows': crop(c, min(xs), max(xs) + 1), 'ox': min(xs) - L, 'by': max(ys) - g}
    return {'por': 1, 'pal': PAL, 't': T, 'v': v, 'b': b, 'idle': {k: [crop(f, L, R, g) for f in VIEWS[k]['idle']] for k in 'ew'}, 'ms': [240] * 12}


# ---- sheets and clips ----
BG = (112, 138, 92, 255)
RGB = {k: tuple(int(h[i:i + 2], 16) for i in (1, 3, 5)) + (255,) for k, h in PAL.items()}
ORDER = ['s', 'se', 'e', 'ne', 'n', 'nw', 'w', 'sw']
PLACE = {'nw': (0, 0), 'n': (1, 0), 'ne': (2, 0), 'w': (0, 1), 'e': (2, 1), 'sw': (0, 2), 's': (1, 2), 'se': (2, 2)}


def img(c, k=1):
    im = Image.new('RGBA', (len(c[0]), len(c)), (0, 0, 0, 0)); p = im.load()
    for y, r in enumerate(c):
        for x, ch in enumerate(r):
            if ch != '.': p[x, y] = RGB[ch]
    return im.resize((im.width * k, im.height * k), Image.NEAREST)


def sheet(path, grid, k, box=(0, 0, CW, CH)):
    w, h = box[2] - box[0], box[3] - box[1]; s = Image.new('RGBA', (w * k * max(map(len, grid)), h * k * len(grid)), BG)
    for j, row in enumerate(grid):
        for i, c in enumerate(row): s.alpha_composite(img(c).crop(box).resize((w * k, h * k), Image.NEAREST), (i * w * k, j * h * k))
    s.save(path); return s


def gif(path, frames, ms):
    """Merge equal neighbours, one shared palette, no dithering."""
    F, D = [], []
    for f, d in zip(frames, ms):
        f = f.convert('RGB')
        if F and F[-1].tobytes() == f.tobytes(): D[-1] += d
        else: F.append(f); D.append(d)
    tall = Image.new('RGB', (F[0].width, F[0].height * len(F)))
    for i, f in enumerate(F): tall.paste(f, (0, i * f.height))
    q = tall.quantize(255, dither=Image.Dither.NONE)
    Q = [f.quantize(palette=q, dither=Image.Dither.NONE) for f in F]
    Q[0].save(path, save_all=True, append_images=Q[1:], duration=[int(round(d / 10)) * 10 for d in D], loop=0, optimize=False)


def compass(get, k=5, cw=33, ch=30):
    s = Image.new('RGBA', (cw * 3, ch * 3), BG)
    for v, (i, j) in PLACE.items(): s.alpha_composite(img(get(v)), (i * cw + cw // 2 - MID - OX, j * ch + 4 - OY))
    return s.resize((s.width * k, s.height * k), Image.NEAREST)


def clips(out):
    W = []
    for i in range(4): W.append(compass(lambda v: VIEWS[v]['walk'][i]))
    gif(out + '/bride-walk.gif', W, [170, 170, 160, 170])
    gif(out + '/bride-stand.gif', [compass(lambda v: VIEWS[v]['idle'][i]) for i in range(12)], [240] * 12)
    A, D = [], []
    for step, ms in (('stand', 900), ('rise', T[0] * RISE * 1000), ('wind', T[0] * (1 - RISE) * 1000), ('smear', T[1] * 1000), ('hit', 80), ('rec', 120), ('stand', 660)):
        s = Image.new('RGBA', (CW * 2, 42 * 2), BG)
        for v, (i, j) in {'n': (0, 0), 's': (1, 0), 'w': (0, 1), 'e': (1, 1)}.items():
            s.alpha_composite(img(VIEWS[v]['stand'] if step == 'stand' else BITES[v][step]).crop((0, 2, CW, 44)), (i * CW, j * 42))
        A.append(s.resize((s.width * 5, s.height * 5), Image.NEAREST)); D.append(ms)
    gif(out + '/bride-attack.gif', A, D)
    F = []
    old = [canvas(S), canvas(['.' * BW] + S)]     # today: one picture, the whole of it dips a pixel
    for i in range(4):
        s = Image.new('RGBA', (64, 30), BG)
        for c, x in ((old[i % 2], 16), (VIEWS['se']['walk'][i], 47)): s.alpha_composite(img(c), (x - MID - OX, 4 - OY))
        F.append(s.resize((s.width * 8, s.height * 8), Image.NEAREST))
    gif(out + '/bride-today.gif', F, [170, 170, 160, 170])


if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    for v, r in BODY.items(): assert len(r) == H and all(len(q) == BW for q in r), v
    t = sheet(out + '/turntable.png', [[VIEWS[v]['stand'] for v in ORDER[:4]], [VIEWS[v]['stand'] for v in ORDER[4:]]], 9, (11, 10, 42, 38))
    for j in range(2):
        for row in (0, 3, 8, 15, 21):           # crown, face, shoulders, skirt, ground
            for x in range(0, t.width, 5): t.putpixel((x, (j * 28 + OY - 10 + row) * 9), (255, 80, 200, 255))
        for i in range(4):
            for y in range(j * 252, j * 252 + 252, 5): t.putpixel(((i * 31 + OX - 11 + MID) * 9 + 4, y), (80, 200, 255, 255))
    t.save(out + '/turntable.png')
    sheet(out + '/walk.png', [[c for v in p for c in VIEWS[v]['walk']] for p in (('s', 'n'), ('se', 'sw'), ('e', 'w'), ('ne', 'nw'))], 4, (11, 10, 42, 38))
    sheet(out + '/attack.png', [[BITES[v][k] for k in ('wind', 'smear', 'hit', 'rec')] for v in 'ewsn'], 6, (0, 2, CW, 44))
    clips(out); export()
