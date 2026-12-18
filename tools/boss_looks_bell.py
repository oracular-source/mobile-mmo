"""The Bellringer, new looks round 1 (Art 2, owner Dec 17: "With the context we have now, I think we can do better like the other chapel adds
and Malrec"). Three front-view takes with an idle loop and a maul-smash sketch each, beside today's Bellringer, two cultists and Malrec.
DRAFT, not in the game.

Family ties (tools/cult_looks.py): soot-black cloak hanging open over a coloured robe, a lined hood, ember eyes in a black face, trim on the
edges. His robe is VERDIGRIS (old bell bronze goes green), trimmed in BRONZE: above the cultists' plain trim and the deacon's thin gold, below
Malrec's red-and-gold. What he keeps from his fight: bells, the great bell's iron clapper as a maul (RIGHT hand = viewer's left), the Toll ring.
  A  BELL-HELM   a cracked great bell rammed down over his head, eyes burning through a slit, a hunched brute; sound ripples hum off the bell.
  B  BELL-BACK   the great bell strapped to his hunched back like a shell, towering over his hood, its ropes trailing to the floor and swaying.
  C  ROPE-WOUND  a tall gaunt ringer, a very tall hood, the bell-rope coiled round him, handbells hanging from his belt, a handbell held up.
Each is told apart by its OUTLINE: A = a bell on shoulders, B = a bell behind a man, C = a tall spike with bells along the hem.

Reference notes (technique only, Dec 17; searched "pixel art bell ringer boss sprite", "video game brute boss pixel sprite", metal shading):
  1. Metal reads by CONTRAST, not colour: a dark rim, a mid body and one hard near-white specular where the light hits (gamedevacademy
     "metallic pixel art"); a round thing (a bell dome) gets a highlight streak down its lit side, and an animated glint is the specular moving
     along the edge between frames. Used on every bell and the clapper bulb, light from the top-left.
  2. Idle loops move 1-4 px per frame, the body bobs 1 px, and the faster downward half sells weight (Slynyrd Pixelblog 52); secondary things
     (ropes, hanging bells, cloth) trail the body by a frame. Our idles: 10 frames, the chest sinks 1 px, the flair lags.
  3. Brute bosses (pixeljoint "The Brute", itch boss packs) read big because the head sits LOW between raised shoulders and the hands hang
     at the knees; the weapon's head is the biggest, brightest shape away from the body. Used for A and B; C is the opposite (gaunt, tall).
ROUND 2 (owner, Dec 18): B picked. Smaller (was 37x46 with ropes, nearly Malrec's bulk; real Malrec stands 42 tall x 48 wide, a zealot 21
tall), rust robe instead of verdigris (so he isn't the sea-green Drowned Prior's twin), ropes tucked in, rim stubs show past his arms.
MODEL SHEET, take B front (x = 0 his middle, y = 0 his foot row; sizes without the black outline unless said):
  total       33 rows (crown loop top y=-32 to feet y=0); 36 tall x 33 wide with the black outline, maul and ropes included
  bell        dome rows y=-30..-12 (19 rows), half-widths 4,6,8,9,10,11,11,12,12,12,12,13,13,13,13,13,14,14,15 -> 31 wide at the lip;
              crown loop y=-32..-31 (3 wide); lip band y=-12, dark mouth y=-11 (29 wide); ring-bands at y=-24 and y=-17;
              sits on his back: its top is 5 rows over his hood, the lip at his elbows, stubs show at |x| 12..15 outside his arms
  hood        rows y=-25..-17 (9 rows), half-widths 1,2,3,4,4,5,5,5,4 (11 wide); face y=-23..-17, 5 wide; eyes (-1,-21) and (1,-21)
  shoulders   hump row y=-20 at |x| 5..9; arm roots (+-9, -17); cloak 19 wide at y=-19, 21 wide to y=-10, 25 wide at the hem
  robe        top y=-18, belt y=-10, hem trim y=-2; half-width 5 -> 7 (15 wide at the hem); opening 5 -> 11 wide; feet |x| 2..6, rows -1..0
  maul        right hand (viewer's left) fist 4x4 at (-10, -12); clapper 9 px from fist to bulb centre (+3 above the fist to the
              bronze eye-loop), bulb radius 2.8 (6 px), resting at y=-3; off hand fist at (10, -8)
  ropes       one off each side of the rim at |x| = 14, y=-10..0, sway +-1, end curls 1 px inward on the floor
  python3 tools/boss_looks_bell.py [out folder]  -> fronts.png, shapes.png, idle_A/B/C.gif, smash_A/B/C.gif
  python3 tools/boss_looks_bell.py [out folder] --b2  -> front_B.png, idle_B.gif, smash_B.gif, scale.png (round 2)"""
import json, math, os, re, sys
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)

P = {'k': '#0b0a0f', 'B': '#2e2127', 'b': '#1a1216', 'C': '#4b3742',                       # soot cloak, as the cult (dir_cult PAL)
     'a': '#2f5a52', 'H': '#4a8274', 'd': '#1e3a35', 'D': '#13241f',                       # verdigris robe
     't': '#9a6a2c', 'y': '#c08a34', 'Y': '#f0c870', 'o': '#5e3a16',                       # bronze trim / hood lining
     'n': '#8e5c26', 'N': '#c88e40', 'M': '#f6e0a0', 'Q': '#55321a', 'q': '#24140a',        # bell bronze, dark inside
     'v': '#5e9a86', 'V': '#3e6e5e',                                                        # verdigris on the bells
     'f': '#100c0e', 'e': '#ff5a2a', 'g': '#ff8a3c', 'G': '#ffe0a0',                       # face, ember eyes, glow
     's': '#9a8e84', 'S': '#665a54',                                                        # ashen skin
     'l': '#b4b4c0', 'L': '#74747e', 'i': '#40404a',                                        # iron clapper
     'r': '#a08a5a', 'R': '#62502e', 'u': '#3a2a20', 'z': '#6a6670', 'Z': '#a29ea6', 'w': '#f4eedc'}
GROUND = (112, 122, 118)


# ---------- little drawing kit: a picture is a dict {(x, y): colour letter}, x = 0 is his middle, y = 0 his foot row ----------
def rim(px):
    out = dict(px)
    for x, y in px:
        for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)): out.setdefault(q, 'k')
    return out


def lay(base, part, outline=True):
    """Put a part on top, with its own black outline (so an arm in front of the cloak is still edged)."""
    base.update(rim(part) if outline else part); return base


def line(a, b):
    (x0, y0), (x1, y1) = a, b; n = max(abs(x1 - x0), abs(y1 - y0), 1)
    return [(round(x0 + (x1 - x0) * t / n), round(y0 + (y1 - y0) * t / n)) for t in range(n + 1)]


def disc(cx, cy, r):
    return {(x, y) for x in range(math.floor(cx - r), math.ceil(cx + r) + 1) for y in range(math.floor(cy - r), math.ceil(cy + r) + 1)
            if (x - cx) ** 2 + (y - cy) ** 2 <= r * r + 0.35}


def metal(pts, dark, mid, lit, spec=None):
    """Round metal lit from the top-left: lit band on the upper-left, dark on the lower-right edge, one specular pixel."""
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]; cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    hw, hh = max(1, (max(xs) - min(xs)) / 2), max(1, (max(ys) - min(ys)) / 2); out = {}
    for x, y in pts:
        v = -(x - cx) / hw * 0.8 - (y - cy) / hh * 0.45
        if (x + 1, y) not in pts or (x, y + 1) not in pts: v -= 0.7
        out[(x, y)] = lit if v > 0.4 else mid if v > -0.2 else dark
    if spec:
        sx, sy = min(pts, key=lambda p: (p[0] - cx + hw * 0.45) ** 2 + (p[1] - cy + hh * 0.5) ** 2); out[(sx, sy)] = spec
    return out


def bell(cx, top, hws, lip='lit', crack=None):
    """A bell from a list of half-widths (top row first): bronze dome, a bright lip band, verdigris drips on the shade side."""
    pts = {(cx + x, top + j) for j, hw in enumerate(hws) for x in range(-hw, hw + 1)}
    out = metal(pts, 'Q', 'n', 'N')
    bot = top + len(hws) - 1
    for x in range(-hws[-1], hws[-1] + 1): out[(cx + x, bot)] = 'N' if x < -hws[-1] // 3 else 'n' if x < hws[-1] // 2 else 'Q'
    for j, hw in enumerate(hws[:-2]):                                    # highlight streak down the lit side (rule 1)
        if j >= 1: out[(cx - max(1, hw * 2 // 3), top + j)] = 'M' if j in (2, 3) else 'N'
    for j, hw in enumerate(hws[1:-1], 1):                                # green drips down the shade side
        if (j * 3) % 5 < 2: out[(cx + hw - 1, top + j)] = 'v' if j % 2 else 'V'
    return out


def sleeve(pts, w=3, cloth=('H', 'a', 'd')):
    """A thick robe sleeve along the points, w px across (measured square to the arm): lit on its upper-left side, dark on the other,
    a bronze cuff at the wrist."""
    out = {}
    r = w / 2 - 0.25 if w > 2 else 0.55; cen = []
    for a, b in zip(pts, pts[1:]):
        dx, dy = b[0] - a[0], b[1] - a[1]; L = math.hypot(dx, dy) or 1; nx, ny = -dy / L, dx / L     # normal
        if nx + ny * 0.6 > 0: nx, ny = -nx, -ny                                                  # normal points up-left (the lit side)
        for x, y in line(a, b):
            cen.append((x, y, nx, ny))
            for q in disc(x, y, r): out[q] = None
    for q in out:                                                         # shade by which side of the arm's middle line it is on
        x, y, nx, ny = min(cen, key=lambda c: (c[0] - q[0]) ** 2 + (c[1] - q[1]) ** 2)
        v = (q[0] - x) * nx + (q[1] - y) * ny
        out[q] = cloth[0] if v > 0.4 else cloth[2] if v < -0.4 else cloth[1]
    hx, hy = pts[-1]; px_, py_ = pts[-2]; d = math.hypot(hx - px_, hy - py_) or 1
    cx, cy = hx - (hx - px_) / d * 2, hy - (hy - py_) / d * 2
    for q in disc(cx, cy, w / 2 - 0.2 if w > 2 else 0.8): out[q] = 'y' if (q[0] - cx) + (q[1] - cy) < 0 else 'o'
    return out


def fist(x, y, big=True):
    """A big ashen fist: 4x4 for the brutes (3x3 for C), lit top-left, knuckle line dark."""
    n = 4 if big else 3; o = -(n // 2); out = {}
    for i in range(n):
        for j in range(n):
            out[(x + o + i, y + o + j)] = 's' if i + j < n - 1 else 'S'
    if big: out.pop((x + o, y + o)); out.pop((x + o + n - 1, y + o + n - 1))
    return out


def clapper(hx, hy, deg, L=12, r=3.0, top=3):
    """The great bell's iron clapper: a shaft through his fist, an eye-loop at the top, a heavy bulb at the far end."""
    c, s = math.cos(math.radians(deg)), -math.sin(math.radians(deg))
    end = (hx + c * L, hy + s * L); back = (round(hx - c * top), round(hy - s * top)); out = {}
    for x, y in line(back, (round(end[0]), round(end[1]))):
        out[(x, y)] = 'L'
        q = (x + 1, y) if abs(s) > abs(c) else (x, y + 1); out[q] = 'i'
    for x, y in line(back, (round(end[0]), round(end[1])))[:len(line(back, (round(end[0]), round(end[1])))) // 2]:
        out[(x, y)] = 'l'
    for q in disc(back[0] - c * 1.2, back[1] - s * 1.2, 1.2): out[(round(q[0]), round(q[1]))] = 't'   # the bronze eye-loop
    bulb = disc(end[0], end[1], r); out.update(metal(bulb, 'i', 'L', 'l', 'w'))
    neck = (round(end[0] - c * (r + 0.5)), round(end[1] - s * (r + 0.5))); out[neck] = 'y'          # a bronze collar where the bulb starts
    return out


def handbell(x, y, sw=0, big=False):
    """A handbell hanging from (x, y), swung sw pixels: small ones on a cord at his belt, the big one by its handle in his fist."""
    if big:
        rows = ["..R..", ".NnQ.", ".NnQ.", "NNnnQ", "YyynQ"]; out = {}
        for j, r in enumerate(rows):
            for i, ch in enumerate(r):
                if ch != '.': out[(x + sw * j // 4 - 2 + i, y + 1 + j)] = ch
        out[(x + sw, y + 1 + len(rows))] = 'q'; return out
    rows = [".n.", "NnQ", "NnQ", "YnQ"]; out = {(x, y): 'R', (x + (sw > 0) - (sw < 0), y + 1): 'R'}
    bx = x + sw
    for j, r in enumerate(rows):
        for i, ch in enumerate(r):
            if ch != '.': out[(bx - 1 + i, y + 2 + j)] = ch
    out[(bx, y + 2 + len(rows))] = 'q'
    return out


def shift_upper(px, s, cut):
    """Breathing / crouch: everything above row cut moves down s (or up -s); the robe below stays planted."""
    if not s: return dict(px)
    out = {q: c for q, c in px.items() if q[1] >= cut}
    if s > 0:
        for (x, y), c in px.items():
            if y < cut: out[(x, y + s)] = c
    else:
        for (x, y), c in px.items():
            if y < cut: out[(x, y + s)] = c
            if y == cut - 1: out[(x, y)] = c        # stretch: the row just above the cut doubles
    return out


# ---------- the shared brute body (A and B) ----------
def feet(px, spread=6):
    for sx in (-1, 1):
        for x in range(spread - 3, spread + 2):
            px[(sx * x, 0)] = 'u'; px[(sx * x, -1)] = 'u' if x != spread - 3 else 'k'
        px[(sx * (spread - 2), -1)] = 'o'


def robe(px, top, hw0, hw1, belt=None, folds=(-3, 2)):
    for y in range(top, -1):
        hw = round(hw0 + (hw1 - hw0) * (y - top) / max(1, -2 - top))
        for x in range(-hw, hw + 1):
            px[(x, y)] = 'H' if x <= -hw + 1 else 'd' if x >= hw - 1 else 'a'
        if y > belt + 1 if belt else y > top + 4:
            for f in folds: px[(f, y)] = 'd'
            px[(folds[0] - 1, y)] = 'H' if y % 3 else 'a'
    hw = hw1
    for x in range(-hw, hw + 1): px[(x, -2)] = 'Y' if x < -hw // 2 else 'y' if x < hw // 2 else 'o'      # bronze hem
    if belt:
        for x in range(-hw0, hw0 + 1): px[(x, belt)] = 'r' if (x + 20) % 2 else 'R'
        px[(0, belt)] = 'y'; px[(-1, belt)] = 'Y'; px[(1, belt)] = 'o'


def cloak(px, top, hws, open_top, open0, open1, ragged=True):
    """Soot cloak hanging open. hws(y) = outer half-width; the robe shows between +-opening; a bronze edge on the opening."""
    for y in range(top, 0):
        hw = hws(y); ih = -1 if y < open_top else round(open0 + (open1 - open0) * (y - open_top) / max(1, -1 - open_top))
        for x in range(-hw, hw + 1):
            if abs(x) <= ih: continue
            if ragged and y == -1 and (x + 30) % 3 == 0: continue
            if abs(x) == ih + 1: c = 'k'
            elif abs(x) == ih + 2: c = 't' if x < 0 else 'o'               # bronze-lined opening (his rank)
            elif x <= -hw + 1: c = 'C'
            elif x >= hw - 1: c = 'b'
            else: c = 'B'
            px[(x, y)] = c
        for f in (-hw + 4, hw - 4):                                          # two deep folds
            if y > top + 5 and abs(f) > ih + 2 and (f, y) in px: px[(f, y)] = 'b'


def hood(px, cx, top, hws, face_top, face_hw, eyes, lining='t'):
    """A lined hood: soot cloth, the lining showing round a black face, two ember eyes."""
    for j, hw in enumerate(hws):
        y = top + j
        for x in range(-hw, hw + 1): px[(cx + x, y)] = 'C' if x <= -hw + 1 else 'b' if x >= hw - 1 else 'B'
    for j in range(len(hws) - (face_top - top)):
        y = face_top + j; fw = face_hw if j else face_hw - 1
        if y >= top + len(hws): break
        for x in range(-fw - 1, fw + 2): px[(cx + x, y)] = lining if x < 0 or j == 0 else 'o'
        for x in range(-fw, fw + 1): px[(cx + x, y)] = 'f'
    for ex, ey in eyes: px[(cx + ex, ey)] = 'e'


# ---------- the three takes: body (still), and the parts that move ----------
# Every take: dict with the body painter, right shoulder, the idle hand/maul pose, its own idle flair, and the cut row for breathing.
def body_A():
    px = {}; feet(px, 6)
    robe(px, -22, 6, 9, belt=-14)
    cloak(px, -23, lambda y: 14 if y < -16 else 13 + max(0, (y + 13)) // 5, -21, 2, 7)
    for x in range(-14, 15):                                                  # big shoulders hunched up on both sides of the bell
        for y in range(-27, -21):
            ax = abs(x); top = {6: -24, 7: -25, 8: -26, 9: -27, 10: -27, 11: -27, 12: -26, 13: -25, 14: -23}.get(ax, 0)
            if top and y >= top: px[(x, y)] = 'C' if (x < 0 and (y == top or ax >= 13)) else 'b' if x > 0 and ax >= 12 else 'B'
    for x in range(-9, 10): px[(x, -21)] = 't' if x < 0 else 'o'              # his hood, pushed down: a lined cowl round the bell's lip
    for x in range(-8, 9): px[(x, -22)] = 'B' if abs(x) < 8 else 'C'
    hws = [3, 5, 6, 6, 6, 6, 6, 7, 8, 9, 10]                              # the cracked great bell, rammed down to his shoulders
    b = bell(0, -33, hws); px.update(b)
    for x in range(-4, 5): px[(x, -27)] = 'f'                                 # eye slit
    for x in range(-3, 4): px[(x, -28)] = 'q'
    px[(-2, -27)] = px[(2, -27)] = 'e'
    for x in range(-9, 10): px[(x, -23)] = 'Y' if x < -4 else 'y' if x < 4 else 'n'    # the bell's lip
    for q in ((7, -23), (8, -23), (9, -23), (8, -24)): px.pop(q, None)         # a chunk broken out of the lip
    px[(7, -24)] = px[(6, -23)] = 'q'
    px[(-1, -34)] = px[(1, -34)] = 'n'; px[(0, -35)] = 'N'; px[(-1, -35)] = 'N'; px[(1, -35)] = 'n'; px[(0, -34)] = 'q'   # the crown loop
    return px


CRACK_A = [(6, -24), (5, -25), (5, -26), (6, -27), (5, -28), (4, -29), (4, -30)]


def flair_A(px, i, dn):
    for j, (x, y) in enumerate(CRACK_A):                                     # the crack breathes: a hot pulse climbs it
        h = (j - i) % 10
        px[(x, y + dn)] = 'G' if h < 2 else 'g' if h < 5 else 'e'
    if i in (2, 3, 7): px[(-2, -27 + dn)] = px[(2, -27 + dn)] = 'G'             # eyes flare with the breath
    t = i / 10                                                                # a hum: a faint ring swells off the bell and fades
    for k in (0, 0.5):
        u = (t + k) % 1; r = 11 + u * 6; col = 'M' if u < 0.25 else 'N' if u < 0.6 else 'Q'
        for a in range(-30, 31, 10):
            for sx in (-1, 1):
                x = round(sx * r * math.cos(math.radians(a))); y = round(-29 + dn + r * 0.8 * math.sin(math.radians(a)))
                if (x, y) not in px and (x + 1, y) not in px and (x - 1, y) not in px: px[(x, y)] = col


# ---- B, round 2 (owner, Dec 18: picked B; "too big next to Malrec"; rust robe so he isn't mistaken for the sea-green Drowned Prior) ----
# Drawn pixel by pixel at the new size (never big-and-shrunk). Model sheet in the docstring at the top of this file.
B_BELL = [4, 6, 8, 9, 10, 11, 11, 12, 12, 12, 12, 13, 13, 13, 13, 13, 14, 14, 15]    # rows -30..-12, half-widths
B_TOP = -30


def body_B():
    px = bell(0, B_TOP, B_BELL)                                                 # the great bell on his back, mouth down
    px[(-1, -31)] = px[(1, -31)] = 'n'; px[(0, -31)] = 'Q'; px[(-1, -32)] = 'N'; px[(0, -32)] = 'n'; px[(1, -32)] = 'Q'   # crown
    px[(0, -31)] = 'q'
    for x in range(-15, 16): px[(x, -12)] = 'Y' if x < -7 else 'y' if x < 5 else 'n'      # lip band, bright on the lit side
    for x in range(-14, 15): px[(x, -11)] = 'q'                                           # dark mouth under the rim
    for j, hw in enumerate(B_BELL):                                             # two old ring-bands round the waist of the bell
        if j in (6, 13):
            for x in range(-hw, hw + 1): px[(x, B_TOP + j)] = 'Q' if x > -hw + 2 else 'n'
    body = {}; feet(body, 5)
    robe(body, -18, 5, 7, belt=-10, folds=(-2, 2))
    cloak(body, -19, lambda y: 9 if y == -19 else 10 if y == -18 else 11 + max(0, (y + 10)) // 5, -17, 2, 5)
    for x in range(-10, 11):                                                    # shoulders hunched under the weight
        if 5 <= abs(x) <= 9: body[(x, -20)] = 'C' if x < -7 else 'b' if x > 7 else 'B'
    for sx in (-1, 1):                                                          # rope harness over the shoulders down to the belt
        for x, y in line((sx * 6, -20), (sx * 3, -11)): body[(x, y)] = 'r' if y % 2 else 'R'
    hood(body, 0, -25, [1, 2, 3, 4, 4, 5, 5, 5, 4], -23, 2, [(-1, -21), (1, -21)])
    lay(px, body)
    return px


def flair_B(px, i, dn):
    path = [(-B_BELL[j] + 1, B_TOP + j) for j in range(1, 12)]                 # a glint slides down the bell's lit side
    j = i % 10
    for n, q in enumerate(path[j:j + 2]):
        if q in px and px[q] not in 'kq': px[q] = 'M' if n == 0 else 'N'
    for sx in (-1, 1):                                                          # a rope off each side of the rim, swaying, ends tucked
        sw = math.sin((i / 10 + (0.3 if sx > 0 else 0)) * 2 * math.pi) * 1.2; rope = {}
        for k in range(11):
            y = -10 + k; x = sx * 14 + round(sw * (k / 10) ** 1.3); rope[(x, y)] = 'r' if k % 2 else 'R'
        rope[(x - sx, 0)] = 'R'                                                 # the end curls inward on the floor
        lay(px, rope)
    for x in range(-15, 16):                                                    # a low hum shimmering under the rim stubs
        if abs(x) >= 12 and (x + i) % 3 == 0 and (x, -10) not in px: px[(x, -10)] = 'N' if (x + i) % 6 else 'M'


def body_C():
    px = {}; feet(px, 4)
    robe(px, -26, 5, 7, belt=-15, folds=(-2, 2))
    cloak(px, -26, lambda y: 7 if y == -26 else 9 if y < -18 else 9 + (y + 18) // 6, -25, 1, 6)
    hood(px, 0, -36, [0, 1, 1, 1, 2, 2, 3, 3, 4, 4, 5, 5, 5, 5], -31, 3, [(-1, -29), (1, -29)])
    px[(0, -36)] = 'C'; px[(1, -35)] = 'b'
    for x, y in line((-8, -22), (8, -18)) + line((-9, -12), (9, -8)):        # the bell-rope wound round him, twisted
        for k in (0, 1):
            if (x, y + k) in px or abs(x) <= 9: px[(x, y + k)] = ('r' if (x + k) % 2 else 'R') if k == 0 else ('R' if x % 2 else 'r')
    return px


def flair_C(px, i, dn):
    for n, x in enumerate((-6, 0, 6)):                                         # handbells along the belt, swinging one after another
        ph = (i / 10 + n * 0.3) % 1; sw = round(math.sin(ph * 2 * math.pi) * 1.2)
        lay(px, handbell(x, -14 + dn, sw))
        if abs(math.sin(ph * 2 * math.pi)) > 0.95: px.setdefault((x + 3 * (1 if sw > 0 else -1), -10 + dn), 'w')   # a chime spark


TAKES = {
    'A': dict(body=body_A, cut=-12, sh=(-11, -21), off=((11, -21), (14, -15), (14, -9)), flair=flair_A, L=11, r=3.2, hand=(-14, -14), deg=-92),
    'B': dict(body=body_B, cut=-9, sh=(-9, -17), off=((9, -17), (11, -13), (10, -8)), flair=flair_B, L=9, r=2.8, hand=(-10, -12), deg=-92,
              fx=0.75, smash=[((-2, 0), -120, 0, 110, -5), ((-4, 4), 195, -1, 100, None), ((-3, -1), 140, -1, 100, None),
                              ((0, -5), 105, -1, 100, None), ((2, -7), 82, -1, 110, None), ((-3, 3), 200, 1, 50, None),
                              ((-3, 0), -100, 1, 100, -3), ((-3, 0), -100, 1, 110, -3), ((-2, 0), -97, 0, 120, -3), (None, None, 0, 150, None)],
              pal={'a': '#7a3e22', 'H': '#a85a30', 'd': '#4a2410', 'D': '#2c140a'}),
    'C': dict(body=body_C, cut=-14, sh=(-8, -24), off=((8, -24), (12, -26), (12, -31)), flair=flair_C, L=14, r=2.6, hand=(-11, -17), deg=-92),
}


def arm_pts(sh, hand, out=-1):
    mx, my = (sh[0] + hand[0]) / 2, (sh[1] + hand[1]) / 2
    dx, dy = hand[0] - sh[0], hand[1] - sh[1]; n = math.hypot(dx, dy) or 1
    px_, py_ = -dy / n, dx / n                                                # perpendicular; push the elbow outward (away from the body)
    if px_ * out < 0: px_, py_ = -px_, -py_
    return [sh, (round(mx + px_ * 2.5), round(my + py_ * 2.5)), hand]


def figure(k, dn=0, hand=None, deg=None, extra=None, off=None, i=0, flair=True):
    """One frame of take k: body (breathing by dn), the flair, the off arm, the maul arm and clapper in front."""
    T = TAKES[k]; px = rim(shift_upper(T['body'](), dn, T['cut']))             # the whole body gets the black outline
    if flair: T['flair'](px, i, min(dn, 1))
    sx, sy = T['sh']; sh = (sx, sy + (dn if dn > 0 else dn))
    o = off or T['off']; o = [(x, y + dn) for x, y in o]
    if k == 'C':                                                              # his off hand holds a handbell up, ringing
        sw = round(math.sin(i / 10 * 2 * math.pi) * 1.4)
        lay(px, sleeve([o[0], o[1], o[2]], 2)); lay(px, handbell(o[2][0], o[2][1] - 1, sw, True)); lay(px, fist(o[2][0], o[2][1] - 1, False))
        if abs(sw) == 1 and i in (2, 7): px.setdefault((o[2][0] + 4 * (1 if sw > 0 else -1), o[2][1] + 4), 'w')
    else:
        lay(px, sleeve(o, 3)); lay(px, fist(*o[2]))
    hand = hand or (T['hand'][0], T['hand'][1] + dn); deg = T['deg'] if deg is None else deg
    if extra: extra(px, 'back')
    lay(px, clapper(hand[0], hand[1], deg, T['L'], T['r']))
    lay(px, sleeve(arm_pts(sh, hand), 3 if k != 'C' else 2)); lay(px, fist(*hand, big=k != 'C'))
    if extra: extra(px, 'front')
    return px


# ---------- idle and smash ----------
IDLE_DN = [0, 0, 0, 1, 1, 1, 1, 0, 0, 0]
IDLE_MS = [170, 160, 150, 110, 150, 160, 150, 110, 150, 160]                 # down fast, up slow (rule 2); none over 0.2 s


def idle(k): return [figure(k, IDLE_DN[i], i=i) for i in range(10)]


# The smash: wind-up keeps moving for 5 frames (the maul swings back, up and over), a fast strike with a smear, a short impact with a
# small floor ring (his Toll), and a 3-frame recover. Hand positions are offsets from the idle hand; deg = which way the clapper points.
SMASH = [  # (hand dx, dy from shoulder, clapper deg, body dn, ms, bulb y): with a bulb y the hand height is solved so the bulb sits there
    ((-3, 0), -120, 0, 110, -5),
    ((-5, 5), 195, -1, 100, None),
    ((-3, -1), 140, -1, 100, None),
    ((0, -6), 105, -1, 100, None),
    ((2, -8), 82, -1, 110, None),
    ((-4, 3), 200, 1, 50, None),
    ((-5, 0), -100, 1, 100, -3),
    ((-5, 0), -100, 1, 110, -3),
    ((-4, 0), -97, 0, 120, -3),
    (None, None, 0, 150, None),
]


def smash(k):
    T = TAKES[k]; frames, ms = [], []
    for n, (d, deg, dn, t, by) in enumerate(T.get('smash', SMASH)):
        hand = None if d is None else (T['sh'][0] + d[0] + (2 if k == 'C' else 0), T['sh'][1] + d[1] + dn)
        if by is not None: hand = (hand[0], round(by + math.sin(math.radians(deg)) * T['L']))
        def extra(px, layer, n=n, hand=hand, deg=deg):
            if layer != 'front' or hand is None: return
            c, s = math.cos(math.radians(deg)), -math.sin(math.radians(deg)); L = T['L']
            bx, by = round(hand[0] + c * L), round(hand[1] + s * L)
            if n == 5:                                                         # strike smear: the arc the bulb just travelled
                for a in range(82, 200, 6):
                    for rr in (L - 1, L, L + 1):
                        x = round(hand[0] + math.cos(math.radians(a)) * rr); y = round(hand[1] - math.sin(math.radians(a)) * rr)
                        px.setdefault((x, y), 'w' if rr == L else 'Z')
            if n in (6, 7, 8):                                                 # impact: dust, cracks, and a small Toll ring on the floor
                gx = bx; fx = T.get('fx', 1); r = round(((n - 5) * 4 + 1) * fx)
                for a in range(0, 360, 8):
                    x = round(gx + r * math.cos(math.radians(a))); y = round(-1 + r * 0.38 * math.sin(math.radians(a)))
                    if (x + y) % 2 == 0 or n == 6: px.setdefault((x, y), 'G' if n == 6 else 'g' if n == 7 else 'N')
                for j, (dx, h) in enumerate(((-6, 2), (-3, 4), (3, 4), (6, 2), (-8, 1), (8, 1))):   # dust thrown up both sides
                    x = round(gx + dx * fx * (0.7 + (n - 6) * 0.35)); y = -2 - round(h * fx) - (n - 6) * 2
                    c = 'Z' if n < 8 else 'z'
                    for q in ((0, 0), (1, 0), (0, 1)) if n < 8 or j < 4 else ((0, 0),): px.setdefault((x + q[0], y + q[1]), c)
                if n in (6, 7):
                    for q in ((gx - 4, 0), (gx - 5, 1), (gx - 6, 1), (gx + 4, 0), (gx + 5, 0), (gx + 6, 1), (gx - 1, 1), (gx, 2)): px.setdefault(q, 'k')
        frames.append(figure(k, dn, hand, deg, extra, i=n % 10)); ms.append(t)
    return frames, ms


# ---------- output ----------
RGB = {c: tuple(int(h[j:j + 2], 16) for j in (1, 3, 5)) for c, h in P.items()}
def rgb(k): return {**RGB, **{c: tuple(int(h[j:j + 2], 16) for j in (1, 3, 5)) for c, h in TAKES[k].get('pal', {}).items()}}


def canvas(px, w=72, h=54, ox=38, gy=48, bg=GROUND, pal=RGB):
    im = Image.new('RGB', (w, h), bg)
    for (x, y), c in px.items():
        X, Y = ox + x, gy + y
        if 0 <= X < w and 0 <= Y < h: im.putpixel((X, Y), pal[c])
    return im


def up(im, s): return im.resize((im.width * s, im.height * s), Image.NEAREST)


def gif(path, frames, ms):
    """One shared palette, no dithering, equal neighbours merged."""
    F, D = [], []
    for f, d in zip(frames, ms):
        if F and F[-1].tobytes() == f.tobytes(): D[-1] += d
        else: F.append(f); D.append(d)
    tall = Image.new('RGB', (F[0].width, F[0].height * len(F)))
    for i, f in enumerate(F): tall.paste(f, (0, i * f.height))
    pal = tall.quantize(colors=255, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    Q = [f.quantize(palette=pal, dither=Image.Dither.NONE) for f in F]
    Q[0].save(path, save_all=True, append_images=Q[1:], duration=D, loop=0, disposal=1, optimize=False)


def old_bellringer():
    s = open(os.path.join(HERE, '..', 'js', 'data', 'sprites.js')).read()
    spr = json.loads(re.search(r'const MONASTERY_SPR=(\{.*?\});\n', s).group(1))['bellringer']
    pal = json.loads(re.search(r'const MONASTERY_PAL=(\{.*?\});\n', s).group(1))['bellringer']
    h = len(spr); px = {(x - 10, y - h + 1): c for y, r in enumerate(spr) for x, c in enumerate(r) if c != '.'}
    return px, {c: tuple(int(v[j:j + 2], 16) for j in (1, 3, 5)) for c, v in pal.items()}


def lineup(flat=False):
    """Two cultists, today's Bellringer, A, B, C and Malrec on one ground line."""
    items = []
    try:
        import cult_looks as CL
        for name in ('zealot', 'deacon'):
            px = CL.zealot(0) if name == 'zealot' else CL.frame(name, 0); pal = CL.Z.PAL if name == 'zealot' else CL.PALS[name]
            px = {(x - CL.W // 2 - 4, y - CL.GY): c for (x, y), c in px.items()}
            items.append((name, px, {c: tuple(int(v[j:j + 2], 16) for j in (1, 3, 5)) for c, v in pal.items()}, 30))
    except Exception as ex: print('cultists skipped:', ex); CL = None
    o, opal = old_bellringer(); items.append(('today', o, opal, 36))
    for k in 'ABC': items.append((k, figure(k), rgb(k), 46))
    if CL:
        m = {(x - CL.W // 2, y - CL.GY): c for (x, y), c in CL.malrec(0).items()}
        items.append(('Malrec', m, {c: tuple(int(v[j:j + 2], 16) for j in (1, 3, 5)) for c, v in CL.MAL['pal'].items()}, 34))
    W = sum(w for *_, w in items) + 8; H = 52; gy = 46
    im = Image.new('RGB', (W, H), (190, 186, 178) if flat else GROUND); x0 = 4
    for name, px, pal, w in items:
        ox = x0 + w // 2 + (4 if name in 'ABC' else 0)
        for (x, y), c in px.items():
            X, Y = ox + x, gy + y
            if 0 <= X < W and 0 <= Y < H: im.putpixel((X, Y), (14, 12, 18) if flat else pal.get(c, (255, 0, 255)))
        x0 += w
    S = 5; big = up(im, S); dr = ImageDraw.Draw(big); x0 = 4
    for name, px, pal, w in items:
        lab = name if name in 'ABC' else name
        dr.text(((x0 + w // 2) * S - len(lab) * 3, (gy + 2) * S), lab, fill=(20, 20, 24) if flat else (240, 236, 220))
        x0 += w
    return big


def scale_sheet():
    """Zealot, the new B and Malrec at TRUE relative size on one ground line (from the real in-game pictures), 6x."""
    ref = lambda f: Image.open(f).convert('RGBA')
    z, m = ref('/tmp/ref/zealot_real.png'), ref('/tmp/ref/malrec_real.png')
    z = z.crop(z.getbbox()); m = m.crop(m.getbbox())
    b = canvas(figure('B'), w=40, h=40, ox=20, gy=38, pal=rgb('B'))
    gy, W = 44, 4 + z.width + 6 + 40 + 6 + m.width + 4; im = Image.new('RGB', (W, 48), GROUND)
    x = 4; im.paste(z, (x, gy + 1 - z.height), z); x += z.width + 6
    im.paste(b, (x, gy - 38)); x += 40 + 6
    im.paste(m, (x, gy + 1 - m.height), m)
    return up(im, 6)


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '/tmp/looks_bell'; os.makedirs(out, exist_ok=True)
    if '--b2' in sys.argv:                                   # round 2: take B alone, smaller, rust robe
        k = 'B'; up(canvas(figure(k), w=48, h=44, ox=24, gy=39, pal=rgb(k)), 6).save(out + '/front_B.png')
        gif(out + '/idle_B.gif', [up(canvas(p, w=48, h=44, ox=24, gy=39, pal=rgb(k)), 6) for p in idle(k)], IDLE_MS)
        fr, ms = smash(k); gif(out + '/smash_B.gif', [up(canvas(p, w=48, h=44, ox=24, gy=39, pal=rgb(k)), 6) for p in fr], ms)
        scale_sheet().save(out + '/scale.png')
        p = figure(k); xs = [q[0] for q in p]; ys = [q[1] for q in p]
        print('B size with outline: w', max(xs) - min(xs) + 1, 'h', max(ys) - min(ys) + 1); sys.exit()
    lineup().save(out + '/fronts.png'); lineup(True).save(out + '/shapes.png')
    for k in 'ABC':
        gif(f'{out}/idle_{k}.gif', [up(canvas(p, pal=rgb(k)), 6) for p in idle(k)], IDLE_MS)
        fr, ms = smash(k); gif(f'{out}/smash_{k}.gif', [up(canvas(p, pal=rgb(k)), 6) for p in fr], ms)
    print('wrote', out)
