"""The Drowned Prior, new looks round 1 (Art 2, owner Dec 17: "with the context we have now, I think we can do better like the other
chapel adds and Malrec"). Front views with an idle loop and a lantern-swing sketch for three takes. DRAFT, not in the game.

He joins the chapel cult's family (tools/cult_looks.py): the same soot-black cloak hanging open over a coloured robe (his is drowned
sea-green), a lined pointed hood, a shadowed face with two glowing eyes (ghost green, the colour of his Grasp hands), trim on the edges.
On the cult's rank ladder (rope -> plain trim -> gold from the deacon up) he sits above every cultist and below Malrec: his gold is
TARNISHED, gone green with verdigris from the water. He is a boss, so he is bigger than any cultist (about 34 px tall) and has one
signature piece of flair the way Malrec has his circling fire: water that never stops pouring off him into a rippling pool at his feet,
and his lantern's drowned green flame (the lantern powers Grasp).
  A  the drowned abbot    wide soaked cloak, a limp cowl whose point flops over and drips, tarnished stole, lantern low on a chain
  B  the angler           tall and narrow, an anchor-footed crozier whose crook dangles the lantern over his head like a lure
  C  the hollow drowned   swollen bell of a robe, barnacles, the hood holds only black water and two pale lights; water pours from it

References first (owner rule). Searched "pixel art drowned monk ghost sprite" (OpenGameArt / itch.io ghost and monk sprites) and
"pixel art wet dripping cloth"; technique only, our own design:
  1. Wet cloth hangs STRAIGHT and clings: long vertical folds, a heavy pointed hem, no flare; highlights stay tight, 1 px wet glints
     only where it is wettest (shoulders, hood rim), never broad soft shading.
  2. Drips and splashes as a 4-step loop: a 1 px bead forms at an edge, falls 2-3 px a frame, hits as a 2 px line, opens into a hollow
     ring ~4 px wide and 1 px high, splits into two dots moving out, then is gone. Stagger the drops so nothing pops at once.
  3. Water surfaces read by horizontal 1 px highlight dashes that shift a pixel left/right between frames, darker than the lights
     above it, so the pool shimmers without strobing.
Swing rule (owner Dec 17, the old swing "freezes"): no held frame over 0.2 s; the wind-up keeps moving over 3 frames with the flame
trailing before the fast strike.
  python3 tools/boss_looks_prior.py [out folder]            -> round 2 (take C, new size): front_C.png, idle_C.gif, swing_C.gif, scale.png
  python3 tools/boss_looks_prior.py [out folder] --round1   -> round 1: fronts.png, idle_A/B/C.gif, swing_A/B/C.gif"""
import math, os, re, sys
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)

PAL = {
    'k': '#0b0a0f',
    # the cult's soot cloak (same three blacks), plus one wet glint
    'C': '#4b3742', 'B': '#2e2127', 'b': '#1a1216', 'x': '#8a8f9a',
    # drowned sea-green robe, hue-shifted: lights go yellow-green, darks go blue
    'H': '#5e8a6c', 'a': '#3d6656', 'd': '#264440', 'D': '#172a2c',
    # tarnished gold with verdigris
    'y': '#9a8a44', 'Y': '#cdbb6a', 'o': '#5a5230', 'v': '#4f9a84',
    # face, eyes
    'f': '#0a1112', 'e': '#a8ffd8', 'E': '#e8fff4',
    # pale drowned hands
    's': '#9aaca2', 'S': '#6a7e78',
    # lantern iron and ghost flame
    'l': '#3e3e3a', 'L': '#6e6c60', 'c': '#5a5a56', 'G': '#8fffc0', 'g': '#36c890', 'W': '#eafff6',
    # weed
    'w': '#3a5a32', 'V': '#6a8c44',
    # water: drops, stream, pool
    'X': '#cdeef2', 'q': '#5aa0b4', 'Q': '#8acfdc', 'p': '#3a6e7c', 'P': '#24485a',
    # barnacles
    'n': '#c8c0a8', 'N': '#7e7868',
    # hollow hood water
    'h': '#0e2430', 'j': '#2a5a6e',
}
RGB = {k: tuple(int(v[i:i + 2], 16) for i in (1, 3, 5)) for k, v in PAL.items()}
BG = (0x70, 0x7a, 0x76)
FW, FH, OX, OY = 52, 56, 26, 48         # figure box; (OX, OY) = where (0, 0), the middle of his hem on the ground, lands


# ---------- little drawing kit ----------
def line(a, b):
    n = max(abs(b[0] - a[0]), abs(b[1] - a[1]), 1)
    return [(round(a[0] + (b[0] - a[0]) * i / n + 1e-6), round(a[1] + (b[1] - a[1]) * i / n + 1e-6)) for i in range(n + 1)]


def rim(px, skip=()):
    out = dict(px)
    for (x, y), c in px.items():
        if c in skip: continue
        for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)): out.setdefault(q, 'k')
    return out


def stamp(rows, x, y):
    return {(x + i, y + j): c for j, r in enumerate(rows) for i, c in enumerate(r) if c != '.'}


def robe_col(x, x0, x1, folds):
    """Light from the top-left: lit left edge, mid body, dark right side; wet clinging folds are thin dark lines."""
    if x <= x0 + 1: return 'H'
    if x >= x1 - 1: return 'd'
    if x in folds: return 'd'
    return 'a'


def cloak_col(x, x0, x1, side):
    if side < 0: return 'C' if x <= x0 + 1 else 'B'       # his left-hand panel catches the light
    return 'b' if x >= x1 - 1 else 'B'


def sleeve(px, pts, wide=3):
    """A thick soaked sleeve in his robe's sea-green (lit on top, like the cult's robe-coloured sleeves) ending in a pale hand."""
    for a, b in zip(pts, pts[1:]):
        for x, y in line(a, b):
            for j in range(wide): px[(x, y + j)] = 'H' if j == 0 else 'a' if j < wide - 1 else 'D'
    for a, b in zip(pts, pts[1:]):                       # a dark seam under the sleeve so it lifts off the cloak behind it
        for x, y in line(a, b): px.setdefault((x, y + wide), 'k')
    hx, hy = pts[-1]; px[(hx, hy)] = px[(hx + 1, hy)] = 's'; px[(hx, hy + 1)] = px[(hx + 1, hy + 1)] = 'S'


LANTERN = ["..LL..", ".lLLl.", "lLLLLl", "lGWGgl", "lgGGgl", "lggggl", "lLLLLl", ".llll."]   # 6 wide; flame rows 3-5


def lantern(px, cx, top, fl, tilt=0):
    """Lantern hung with its ring at (cx, top). fl = flicker step; tilt shifts the flame (it trails when swung)."""
    rows = [r for r in LANTERN]
    flames = [["lGWGgl", "lgGGgl", "lggggl"], ["lgWGGl", "lGGWgl", "lggggl"], ["lGGWgl", "lgWGgl", "lgggGl"], ["lWGGgl", "lgGWgl", "lgGggl"]]
    rows[3:6] = flames[fl % 4]
    if tilt:
        rows[3:6] = [r[0] + (r[1:-1][-tilt:] + r[1:-1][:-tilt] if tilt > 0 else r[1:-1][-tilt:] + r[1:-1][:-tilt]) + r[-1] for r in rows[3:6]]
    px.update(stamp(rows, cx - 3, top))


def chain(fx, a, b):
    for i, q in enumerate(line(a, b)): fx[q] = 'L' if i % 2 else 'c'


# ---------- the pool, the drips (the flair) ----------
def pool(t, n, rx=17, ry=2, rings=(), deep=3, off=2):
    """A flat rippling pool on the ground under him. t = frame, n = frames in the loop."""
    px = {}
    ry = deep
    for y in range(-ry, ry + 1):
        hw = round(rx * math.sqrt(max(0, 1 - (y / (ry + 0.6)) ** 2)))
        for x in range(-hw, hw + 1):
            px[(x, y + off)] = 'P' if abs(x) > hw - 2 or y == ry else 'p'
    for j, (sx, sy) in enumerate(((-11, 0), (7, 1), (-3, 2), (12, -1))):      # shimmer dashes that slide 1 px
        s = (1 if (t // 2 + j) % 2 else 0)
        for d in range(2 + j % 2):
            q = (sx + s + d, min(sy + off, off + ry - 1))
            if q in px: px[q] = 'q'
    for (x, y, age) in rings:                                                  # ring: hit line -> hollow ring -> two dots -> gone
        if age == 0: pts = [(x, y), (x + 1, y)]
        elif age == 1: pts = [(x - 1, y), (x + 2, y), (x, y - 1), (x + 1, y - 1), (x, y + 1), (x + 1, y + 1)]
        elif age == 2: pts = [(x - 3, y), (x + 4, y)]
        else: pts = []
        for q in pts:
            if q in px: px[q] = 'Q' if age < 2 else 'q'
    return px


def drips(sources, t, n):
    """Each source (x, y_from, y_land, phase): a bead swells, falls, and lands as a ring in the pool. Returns (fx pixels, rings)."""
    fx, rings = {}, []
    for (x, y0, y1, ph) in sources:
        k = (t + ph) % n; fall = y1 - y0; steps = max(1, min(n - 4, math.ceil(fall / 3)))
        if k == 0: fx[(x, y0 + 1)] = 'q'                                          # bead forming
        elif k <= steps:
            y = y0 + 1 + round(fall * k / steps)
            if y < y1: fx[(x, y)] = 'X'; fx[(x, y - 1)] = 'q'
            else: rings.append((x, y1, 0))
        elif k - steps - 1 < 3: rings.append((x, y1, k - steps))
    return fx, rings


def compose(base, body, fx, glow=(), front=None):
    """Pool first, the outlined body over it, then loose water on top, then the lantern in front of everything."""
    out = dict(base); out.update(body)
    for q, c in fx.items():
        if q not in body or body[q] == 'k' or c in glow: out[q] = c
    if front: out.update(rim(front))
    return out


def slump(px, cut, on):
    """Breathing: everything above the cut row sinks 1 px (the row at the cut is swallowed), like the cult's breathe()."""
    if not on: return px
    out = {q: c for q, c in px.items() if q[1] > cut + 1}
    for (x, y), c in px.items():
        if y <= cut: out[(x, y + 1)] = c
    return out


# ---------- take A: the drowned abbot ----------
def body_A(t, pose):
    px = {}
    # cloak: shoulders 20 wide at y-23, flaring to 30 at the hem; soaked, so it hangs straight, hem in points
    for y in range(-23, 1):
        hw = 9 + (y + 23) * 6 // 23
        if y == -23: hw = 8
        for x in range(-hw, hw + 1): px[(x, y)] = cloak_col(x, -hw, hw, -1 if x < 0 else 1)
    for x in range(-15, 16):                                     # pointed wet hem: cut notches
        if x % 4 == 1: px.pop((x, 0), None)
    # robe showing in the open front: 8 wide at the neck, 14 at the hem
    for y in range(-22, 1):
        hw = 3 + (y + 22) * 4 // 22
        for x in range(-hw, hw + 1): px[(x, y)] = robe_col(x, -hw, hw, (-1 + (y > -12), 2))
        px[(-hw - 1, y)] = 'y'; px[(hw + 1, y)] = 'o' if y > -14 else 'y'      # tarnished trim down the cloak's front edges
    for x in range(-7, 8):
        if x % 3 == 0: px[(x, 0)] = 'D'
    # stole: two tarnished bands from the neck, verdigris spots, fringed ends
    for y in range(-22, -6):
        px[(-2, y)] = 'Y' if y < -18 else 'y'; px[(2, y)] = 'y' if y < -16 else 'o'
        if y in (-15, -10): px[(-2, y)] = 'v'
        if y == -12: px[(2, y)] = 'v'
    for x in (-3, -2, -1, 1, 2, 3): px[(x, -6)] = 'y' if x < 0 else 'o'
    for x in (-3, -1, 1, 3): px[(x, -5)] = 'o'
    # hood: a soaked cowl, its point flopped over to his left and hanging
    # hood: a soaked cowl whose point has gone limp and slumped over to his left, a sagging lobe that drips
    hood = {-37: (2, 5), -36: (-2, 7), -35: (-4, 9), -34: (-5, 10), -33: (-6, 10), -32: (-6, 11), -31: (-6, 11), -30: (-7, 11),
            -29: (-7, 11), -28: (-7, 10), -27: (-7, 8), -26: (-7, 7), -25: (-7, 7), -24: (-8, 8), -23: (-9, 9), -22: (-9, 9)}
    for y, (a, b) in hood.items():
        for x in range(a, b + 1): px[(x, y)] = 'C' if x <= a + 1 else 'b' if x >= b - 1 else 'B'
    for q in ((4, -36), (5, -35), (6, -34), (7, -33)): px[q] = 'b'               # the fold where the point bends over
    face = {-30: (-2, 2), -29: (-3, 3), -28: (-4, 4), -27: (-4, 4), -26: (-4, 4), -25: (-3, 3), -24: (-2, 2)}
    for y, (a, b) in face.items():
        for x in range(a, b + 1): px[(x, y)] = 'f'
        px[(a - 1, y)] = 'y'; px[(b + 1, y)] = 'o'             # lined with tarnished gold
    px[(-1, -31)] = px[(0, -31)] = px[(1, -31)] = 'y'; px[(-1, -23)] = px[(0, -23)] = px[(1, -23)] = 'o'
    px[(-2, -27)] = px[(2, -27)] = 'e'; px[(-2, -26)] = px[(2, -26)] = 'g' if t % 8 in (3, 4) else 'e'
    for q in ((1, -36), (-5, -21), (-12, -14)): px[q] = 'x'     # tight wet glints, top-left
    # weed hanging from both shoulders, swaying a pixel
    sw = (0, 0, 1, 1, 0, 0, -1, -1)[t % 8] if pose is None else 0
    for x0, ln in ((-8, 6), (7, 8), (11, 5)):
        for j in range(ln): px[(x0 + (sw if j > ln // 2 else 0), -22 + j)] = 'V' if j % 3 == 0 else 'w'
    # his left arm hangs inside the cloak: just a pale hand at the cloak's edge
    px[(12, -9)] = 's'; px[(12, -8)] = 'S'
    return px


def prior_A(t, n, pose=None):
    """pose None = idle; else (hand, lantern ring, tilt, lean)."""
    px = body_A(t, pose)
    if pose is None:
        hand, ring, tilt, lean = (-15, -13), (-17, -7 + (1 if t % 8 in (2, 3, 4, 5) else 0)), 0, 0
        ring = (ring[0] + (0, 0, -1, -1, 0, 0, 1, 1)[t % 8] // 1 * 0, ring[1])
    else: hand, ring, tilt, lean = pose
    sleeve(px, [(-9, -21), (-12, -17), hand])
    fig = slump(px, -18, pose is None and t % 8 in (3, 4, 5, 6))
    if pose is None and t % 8 in (3, 4, 5, 6): hand = (hand[0], hand[1] + 1); ring = (ring[0], ring[1] + 1)
    if lean: fig = {(x + (lean if y < -14 else lean // 2 if y < -6 else 0), y): c for (x, y), c in fig.items()}; hand = (hand[0] + lean, hand[1])
    lan = {}; lantern(lan, ring[0], ring[1], t, tilt)
    body = rim(fig); body.update(rim(lan))
    fx = {}; chain(fx, (hand[0], hand[1] + 1), (ring[0], ring[1] - 1))
    src = [(-7, 0, 3, 0), (5, 0, 4, 3), (10, -27, -22, 5), (-13, 0, 3, 6), (ring[0], ring[1] + 7, 3, 2)] if pose is None else []
    if pose is None:
        for y in range(-26, 1):
            hw = 9 + (y + 23) * 6 // 23 if y >= -23 else 10
            k = (y - t * 3) % 7                          # broken runs of water falling off the lobe, not a solid line
            if k < 4: fx[(hw + 2 if y >= -23 else 11, y)] = 'X' if k == 3 else 'Q' if k == 2 else 'q'
    d, rings = drips(src, t, n); fx.update(d)
    if pose is None: rings.append((14, 2, t % 4))
    return compose(pool(t, n, 17, 2, rings), body, fx, glow='Xq', front=lan), lan


# ---------- take B: the angler (anchor-footed crozier, lantern dangling from the crook like a lure) ----------
def body_B(t):
    px = {}
    for y in range(-24, 1):                                      # narrow, long, heavy: 18 wide at the shoulder, 22 at the hem
        hw = 8 + (y + 24) * 3 // 24
        if y == -24: hw = 7
        for x in range(-hw, hw + 1): px[(x, y)] = cloak_col(x, -hw, hw, -1 if x < 0 else 1)
    for x in range(-11, 12):
        if x % 3 == 2: px.pop((x, 0), None)
    for y in range(-23, 1):
        hw = 2 + (y + 23) * 3 // 23
        for x in range(-hw, hw + 1): px[(x, y)] = robe_col(x, -hw, hw, (1,))
        px[(-hw - 1, y)] = 'y'; px[(hw + 1, y)] = 'o' if y > -14 else 'y'
    for y in range(-23, -3): px[(0, y)] = 'Y' if y < -19 else 'v' if y in (-14, -8) else 'y'     # one long stole band down the middle
    for x in (-1, 0, 1): px[(x, -3)] = 'o'
    # tall upright hood, sharp point, deep face
    hood = {-40: (0, 0), -39: (-1, 1), -38: (-1, 1), -37: (-2, 2), -36: (-2, 2), -35: (-3, 3), -34: (-4, 4), -33: (-4, 4), -32: (-5, 5),
            -31: (-5, 5), -30: (-5, 5), -29: (-6, 6), -28: (-6, 6), -27: (-6, 6), -26: (-7, 7), -25: (-8, 8), -24: (-8, 8)}
    for y, (a, b) in hood.items():
        for x in range(a, b + 1): px[(x, y)] = 'C' if x <= a + (1 if b - a > 3 else 0) else 'b' if x >= b - (1 if b - a > 3 else 0) else 'B'
    face = {-31: (-1, 1), -30: (-2, 2), -29: (-3, 3), -28: (-3, 3), -27: (-3, 3), -26: (-2, 2)}
    for y, (a, b) in face.items():
        for x in range(a, b + 1): px[(x, y)] = 'f'
        px[(a - 1, y)] = 'y'; px[(b + 1, y)] = 'o'
    px[(0, -32)] = 'y'; px[(-1, -25)] = px[(0, -25)] = px[(1, -25)] = 'o'
    px[(-2, -28)] = px[(1, -28)] = 'e'
    for q in ((-1, -37), (-6, -22)): px[q] = 'x'
    px[(9, -10)] = 's'; px[(9, -9)] = 'S'
    return px


def crozier(px, hand, ang, crook=True):
    """Staff through the fist at angle ang (deg from straight up, + leans to his left / viewer's right). Anchor flukes at the foot,
    a hook crook at the top. Returns the crook's tip (where the lure's chain hangs)."""
    r = math.radians(ang); ux, uy = math.sin(r), -math.cos(r)
    top = (round(hand[0] + ux * 26), round(hand[1] + uy * 26)); foot = (round(hand[0] - ux * 12), round(hand[1] - uy * 12))
    for q in line(foot, top): px[q] = 'o'
    for q in line((foot[0] - 1, foot[1]), (top[0] - 1, top[1])): px.setdefault(q, 'Y' if q[1] < hand[1] else 'y')
    # anchor flukes at the foot
    fx_, fy = foot
    for q in ((fx_ - 4, fy - 2), (fx_ - 4, fy - 1), (fx_ - 3, fy), (fx_ - 2, fy + 1), (fx_ - 1, fy + 1), (fx_, fy + 1), (fx_ + 1, fy),
              (fx_ + 2, fy - 1), (fx_ + 2, fy - 2), (fx_ - 3, fy - 7), (fx_ - 2, fy - 7), (fx_ + 1, fy - 7)): px[q] = 'y'
    px[(fx_ - 4, fy - 3)] = px[(fx_ + 2, fy - 3)] = 'Y'
    # crook: a hook curling over toward his head, in the staff's frame
    hook = [(0, 1), (0, 2), (1, 3), (2, 4), (3, 4), (4, 4), (5, 3), (6, 2), (6, 1), (6, 0)]
    tip = top
    for i, (a, b) in enumerate(hook):
        # a = across (toward his head), b = along the staff upward
        q = (round(top[0] + ux * b + (-uy) * a * 1), round(top[1] + uy * b + ux * a))
        px[q] = 'y' if i < 7 else 'o'; px[(q[0], q[1] - 1)] = px.get((q[0], q[1] - 1), 'Y') if i in (2, 3, 4) else px.get((q[0], q[1] - 1), 'Y')
        tip = q
    for (x, y), c in list(px.items()):
        if c == 'Y' and (x, y + 1) not in px: px[(x, y)] = 'y'
    return tip


def prior_B(t, n, pose=None):
    px = body_B(t)
    if pose is None:
        ang, lure = -2, None
        hand = (-15, -14)
    else: hand, ang, lure, tilt, lean = pose
    if pose is None:
        dn = t % 8 in (3, 4, 5, 6)
    else: dn = False
    staff = {}
    tip = crozier(staff, hand, ang)
    for q in ((tip[0] - 1, tip[1] + 3), (tip[0], tip[1] + 2)): pass
    fig = dict(px); sleeve(fig, [(-7, -22), (-11, -19), (hand[0] + 1, hand[1] - 1) if pose is None else hand])
    fig = slump(fig, -19, dn)
    # weed snagged on the crook and the staff
    sw = (0, 1, 1, 0, 0, -1, -1, 0)[t % 8] if pose is None else 0
    for j in range(5): staff[(hand[0] - 1 + (sw if j > 2 else 0), hand[1] + 2 + j)] = 'V' if j == 0 else 'w'
    staff.update(fig) if False else None
    body = rim(staff); body.update(rim(fig))
    for q, c in staff.items():
        if q not in fig: body[q] = c
    sx = hand[0]
    fist = (hand[0], hand[1]); body[fist] = 's'
    # the lure: a chain from the crook's tip, swaying like bait
    if lure is None:
        sway = (0, 1, 1, 1, 0, -1, -1, -1)[t % 8]
        ring = (tip[0] + sway, tip[1] + 6)
    else: ring = lure
    lan = {}; lantern(lan, ring[0], ring[1], t, 0 if pose is None else tilt)
    body.update(rim(lan))
    fx = {}; chain(fx, (tip[0], tip[1] + 1), (ring[0], ring[1] - 1))
    src = [(-5, 0, 4, 0), (6, 0, 3, 4), (ring[0], ring[1] + 7, 3, 2), (-9, 0, 3, 6)] if pose is None else []
    d, rings = drips(src, t, n); fx.update(d)
    return compose(pool(t, n, 16, 2, rings), body, fx, glow='Xq', front=lan), lan


def staff_foot_x(hand, ang): return round(hand[0] - math.sin(math.radians(ang)) * 12) + 3


# ---------- take C: the hollow drowned ----------
def body_C(t, swell=0):
    px = {}
    for y in range(-24, 1):                                      # a swollen bell: narrow at the shoulder, belly bulging out, tucking in
        k = (y + 24) / 24
        hw = round(9 + 6.5 * math.sin(min(1, k * 1.25) * math.pi * 0.62)) + swell
        for x in range(-hw, hw + 1): px[(x, y)] = cloak_col(x, -hw, hw, -1 if x < 0 else 1)
    for x in range(-16, 17):
        if x % 5 == 2: px.pop((x, 0), None)
    for y in range(-23, 1):
        k = (y + 23) / 23; hw = round(3 + 5.5 * math.sin(min(1, k * 1.25) * math.pi * 0.62)) + swell
        for x in range(-hw, hw + 1): px[(x, y)] = robe_col(x, -hw, hw, (-3, 4) if y > -16 else ())
        px[(-hw - 1, y)] = 'y'; px[(hw + 1, y)] = 'o' if y > -12 else 'y'
    for x in range(-9, 10):                                      # a sagging tarnished cord round the swollen middle
        y = -13 + round((x * x) / 40); px[(x, y)] = 'y' if x < 0 else 'o'
        if x == -3: px[(x, y)] = 'Y'
    # big hood, its point flopped forward over the brow like a wet sack
    hood = {-37: (-3, 3), -36: (-5, 5), -35: (-7, 7), -34: (-8, 8), -33: (-8, 8), -32: (-9, 9), -31: (-9, 9), -30: (-9, 9), -29: (-9, 9),
            -28: (-9, 9), -27: (-9, 9), -26: (-9, 9), -25: (-10, 10), -24: (-10, 10)}
    for y, (a, b) in hood.items():
        for x in range(a, b + 1): px[(x, y)] = 'C' if x <= a + 1 else 'b' if x >= b - 1 else 'B'
    for q in ((-1, -38), (0, -38), (1, -38), (-2, -39), (-1, -39), (-3, -40), (-4, -40)): px[q] = 'B'     # the point, bent over
    px[(-4, -40)] = px[(-2, -39)] = 'C'
    face = {-31: (-3, 3), -30: (-5, 5), -29: (-5, 5), -28: (-5, 5), -27: (-5, 5), -26: (-5, 5), -25: (-4, 4)}
    for y, (a, b) in face.items():
        for x in range(a, b + 1): px[(x, y)] = 'h'
        px[(a - 1, y)] = 'y'; px[(b + 1, y)] = 'o'
    for x in range(-2, 3): px[(x, -32)] = 'y'
    # the dark water inside: a lapping surface line and two pale lights deep down
    lap = t % 8
    for x in range(-5, 6):
        y = -30 + (1 if (x + lap) % 6 < 3 else 0)
        if (x, y) in px and px[(x, y)] == 'h': px[(x, y)] = 'j'
    px[(-2, -27)] = px[(2, -27)] = 'e' if lap not in (5,) else 'j'
    px[(-2, -28)] = px[(2, -28)] = 'j'
    # barnacles crusting the shoulders and hood
    for q in ((-9, -24), (-8, -23), (-10, -22), (6, -34), (8, -23), (9, -23), (10, -21), (-12, -14), (13, -9)): px[q] = 'n'
    for q in ((-9, -23), (-9, -22), (8, -22), (11, -21), (-12, -13), (13, -8)): px[q] = 'N'
    for q in ((-7, -34), (-4, -36)): px[q] = 'x'
    # weed draped over the hood point
    sw = (0, 0, 1, 1, 0, 0, -1, -1)[t % 8]
    for j, q in enumerate(((3, -33), (4, -32), (4, -31), (5, -30), (5, -29))): px[(q[0] + (sw if j > 2 else 0), q[1])] = 'V' if j < 2 else 'w'
    return px


def prior_C(t, n, pose=None):
    breath = pose is None and t % 8 in (3, 4, 5, 6)
    px = body_C(t, 0)
    if pose is None: hand, ring, tilt, lean = (-17, -19), (-18, -16), 0, 0
    else: hand, ring, tilt, lean = pose
    # his right arm raised, the lantern held up at shoulder height (a lamp lifted to look); left arm a bloated hand on the belly
    sleeve(px, [(-10, -21), (-14, -22), hand] if hand[0] <= -14 else [(-10, -21), hand])
    px[(5, -12)] = px[(6, -12)] = 's'; px[(5, -11)] = px[(6, -11)] = 'S'; px[(7, -12)] = 'S'
    fig = slump(px, -20, breath)
    if breath: hand = (hand[0], hand[1] + 1); ring = (ring[0], ring[1] + 1)
    if lean: fig = {(x + (lean if y < -14 else lean // 2 if y < -6 else 0), y): c for (x, y), c in fig.items()}; hand = (hand[0] + lean, hand[1])
    lan = {}; lantern(lan, ring[0], ring[1], t, tilt)
    body = rim(fig); body.update(rim(lan))
    fx = {}; chain(fx, (hand[0], hand[1] + 1), (ring[0], ring[1] - 1))
    # the signature: black water forever spilling over the hood's lip, down his front, into the pool
    top = -24 + breath
    for y in range(top, 1):
        for x in (-1, 0, 1):
            c = 'j' if x == 1 else 'q'
            if (y - t * 2 + x) % 5 == 0: c = 'X' if x < 1 else 'Q'
            elif (y - t * 2 + x) % 5 == 1: c = 'Q'
            fx[(x, y)] = c
    fx[(-2, -1)] = fx[(2, -1)] = 'Q' if t % 2 else 'q'
    src = [(-12, 0, 3, 1), (12, 0, 4, 5), (ring[0], ring[1] + 7, 3, 3), (-6, 0, 4, 6)] if pose is None else []
    d, rings = drips(src, t, n); fx.update(d)
    rings.append((-1, 2, t % 4)); rings.append((1, 3, (t + 2) % 4))
    return compose(pool(t, n, 18, 2, rings), body, fx, glow='XQqj', front=lan), lan


# ---------- swings ----------
def smear(px, p0, c, p1, lan_keep=None):
    """The lantern's ghost-light trail along a curve (p0 -> p1 bent toward c), drawn in front of him: bright near the lantern, fading back."""
    pts = []
    for i in range(25):
        u = i / 24; pts.append((round((1 - u) ** 2 * p0[0] + 2 * (1 - u) * u * c[0] + u * u * p1[0]), round((1 - u) ** 2 * p0[1] + 2 * (1 - u) * u * c[1] + u * u * p1[1])))
    for i, q in enumerate(pts):
        u = i / 24
        for d in ((0, 0), (0, 1)) if u > 0.35 else ((0, 0),):
            r = (q[0] + d[0], q[1] + d[1])
            if lan_keep and r in lan_keep: continue
            px[r] = 'W' if u > 0.8 and d == (0, 0) else 'G' if u > 0.5 else 'g'


def arc(c, r, a0, a1, n=9):
    return [(round(c[0] + r * math.cos(math.radians(a0 + (a1 - a0) * i / (n - 1)))), round(c[1] + r * math.sin(math.radians(a0 + (a1 - a0) * i / (n - 1))))) for i in range(n)]


SWING_MS = [130, 150, 150, 150, 60, 70, 140, 150, 160]


def lcenter(lan): xs = [q[0] for q in lan]; ys = [q[1] for q in lan]; return (round(sum(xs) / len(xs)), round(sum(ys) / len(ys)))


def run_swing(make, poses, bends, i, extra=None):
    """Frame i of a swing; on the strike frames (keys of bends) a ghost-light trail runs from the lantern's last spot to its new one."""
    px, lan = make(i, 9, poses[i])
    if i in bends:
        _, prev = make(i - 1, 9, poses[i - 1])
        smear(px, lcenter(prev), bends[i], lcenter(lan), set(rim(lan)))
        px.update(rim(lan))
    if extra: extra(px, i)
    return px


# A: an underarm swing on the chain: drawn back and up over 3 frames (flame trailing), a fast low sweep across in front, recover
POSE_A = [((-15, -13), (-17, -7), 0, 0), ((-15, -14), (-19, -11), 1, 0), ((-16, -16), (-21, -16), 1, -1), ((-16, -19), (-21, -24), 2, -1),
          ((-11, -12), (-4, -3), -1, 1), ((-6, -14), (9, -12), -2, 1), ((-9, -14), (5, -7), -1, 1), ((-13, -13), (-11, -6), 0, 0), ((-15, -13), (-17, -7), 0, 0)]
def swing_A(i): return run_swing(prior_A, POSE_A, {4: (-19, 4), 5: (7, 4)}, i)


# B: the crozier whips over: staff leans back and the lure swings up behind it; the staff snaps over and the lure flies across his face
def _pose_B(i):
    P = [((-15, -14), -2, 0), ((-15, -15), -10, 1), ((-16, -16), -18, 1), ((-16, -17), -24, 2),
         ((-12, -16), 12, -1), ((-9, -15), 30, -2), ((-11, -15), 18, -1), ((-14, -14), 6, 0), ((-15, -14), -2, 0)][i]
    tip = crozier({}, P[0], P[1])
    off = [(0, 6), (2, 6), (4, 5), (6, 4), (-5, 3), (-4, 6), (-2, 7), (-1, 6), (0, 6)][i]
    return (P[0], P[1], (tip[0] + off[0], tip[1] + off[1]), P[2], 0)
POSE_B = [_pose_B(i) for i in range(9)]
def swing_B(i): return run_swing(prior_B, POSE_B, {4: (-14, -50), 5: (12, -40)}, i)


# C: an overhead clubbing swing: the lantern hauled up and over the hood over 3 frames, then slammed down in front of him with a splash
POSE_C = [((-17, -19), (-18, -16), 0, 0), ((-16, -25), (-20, -27), 1, 0), ((-13, -31), (-17, -36), 1, -1), ((-9, -36), (-12, -45), 2, -1),
          ((-5, -22), (-2, -14), -1, 1), ((-3, -12), (0, -5), -1, 1), ((-6, -13), (-3, -7), 0, 1), ((-13, -17), (-12, -13), 0, 0), ((-17, -19), (-18, -16), 0, 0)]
def _splash(px, i):
    if i == 5:
        for q in ((-6, 0), (-5, -1), (-7, -2), (5, 0), (6, -1), (7, -2), (-9, 1), (9, 1), (-4, -3), (4, -3)): px[q] = 'X'
    if i == 6:
        for q in ((-8, -1), (-9, -3), (8, -1), (9, -3), (-11, 1), (11, 1)): px[q] = 'Q'
def swing_C(i): return run_swing(prior_C, POSE_C, {4: (-2, -44), 5: (2, -12)}, i, _splash)


# ---------- today's Prior and two cultists, for scale ----------
def js_obj(name, path):
    s = open(path).read(); m = re.search(r'const ' + name + r'=(\{.*?\});\n', s, re.S)
    import json; return json.loads(m.group(1))


def old_prior():
    spr = js_obj('MONASTERY_SPR', os.path.join(HERE, '..', 'js', 'data', 'sprites.js'))['prior']
    pal = js_obj('MONASTERY_PAL', os.path.join(HERE, '..', 'js', 'data', 'sprites.js'))['prior']
    h = len(spr); return {(x - 12, y - h + 1): c for y, r in enumerate(spr) for x, c in enumerate(r) if c != '.'}, pal


def cultists():
    try:
        import cult_looks as K
        out = []
        for k in ('deacon', 'chanter'):
            px = {(x - K.W // 2 - 4, y - K.GY): c for (x, y), c in K.frame(k, 0).items()}
            out.append((px, K.PALS[k]))
        return out
    except Exception as e:
        print('cultists skipped:', e); return []


# ---------- output ----------
def render(px, pal=None, w=FW, h=FH, ox=OX, oy=OY, bg=BG):
    im = Image.new('RGB', (w, h), bg)
    for (x, y), c in px.items():
        X, Y = ox + x, oy + y
        if 0 <= X < w and 0 <= Y < h:
            v = (pal or PAL)[c]; im.putpixel((X, Y), v if isinstance(v, tuple) else tuple(int(v[j:j + 2], 16) for j in (1, 3, 5)))
    return im


def gif(path, frames, ms):
    tall = Image.new('RGB', (frames[0].width, frames[0].height * len(frames)))
    for i, f in enumerate(frames): tall.paste(f, (0, i * f.height))
    q = tall.quantize(255, dither=Image.Dither.NONE); Q = [f.quantize(palette=q, dither=Image.Dither.NONE) for f in frames]
    Q[0].save(path, save_all=True, append_images=Q[1:], duration=ms, loop=0, optimize=False, disposal=1)


# ---------- ROUND 2: take C picked (owner Dec 18, green eyes kept), redrawn SMALLER pixel by pixel ----------
# Round 1's C stood 47 px with pool and tip, taller than Malrec (42 px). Redrawn at the new size from its own spans (never shrunk).
# MODEL SHEET, front view (y = 0 is the hem's bottom row, x = 0 his middle; right hand = viewer's left):
#   total height   36 rows, hood tip y-35 to hem y0 (+2 pool rows below, y1..y2); Malrec 42, zealot 21
#   hood           15 wide (x-7..7) rows y-33..y-23 (dome; bent point 3 px at y-35..-34 leaning to viewer's left), 17 wide at shoulders y-22..-21
#   face water     opening 9 wide x 6 rows (y-29..-24: 5/9/9/9/9/7 wide), lining row y-30; lapping line y-28/-27; eyes 1 px at (-2,-26) (2,-26)
#   shoulder row   y-21 (body 17 wide); bell bulges to 25 wide (x-12..12) from y-12 down; hem 25 wide with notches
#   robe front     5 wide at y-20 widening to 13 at the hem; cord sags y-11 (middle) to y-10 (sides)
#   water stream   3 wide (x-1..1) from y-23 to the pool
#   lantern        5 wide x 7 tall, ring at (-13, -15) hanging from the hand at (-13, -17); flame rows 3-4
#   arm            2 px sleeve shoulder (-8,-18) -> elbow (-11,-19) -> hand (-13,-17); left hand on the belly at (4..5, -10..-9)
#   pool           31 wide (x-15..15) rows y-1..y2
#   overall width  30 with the lantern (x-16..13 incl. outline)
LANTERN2 = ["..L..", ".lLl.", "lLLLl", "lGWgl", "lgGgl", "lLLLl", ".lll."]


def lantern2(px, cx, top, fl):
    rows = list(LANTERN2)
    rows[3:5] = [["lGWgl", "lgGgl"], ["lgWGl", "lGgGl"], ["lGGWl", "lgGgl"], ["lWGgl", "lgGWl"]][fl % 4]
    px.update(stamp(rows, cx - 2, top))


def body_C2(t):
    px = {}
    bell = lambda y, a, b: round(a + b * math.sin(min(1, (y + 21) / 21 * 1.25) * math.pi * 0.62))
    for y in range(-21, 1):
        hw = bell(y, 8, 4.5)
        for x in range(-hw, hw + 1): px[(x, y)] = cloak_col(x, -hw, hw, -1 if x < 0 else 1)
    for x in range(-12, 13):
        if x % 5 == 2: px.pop((x, 0), None)
    for y in range(-20, 1):
        hw = bell(y, 2, 4)
        for x in range(-hw, hw + 1): px[(x, y)] = robe_col(x, -hw, hw, (-3, 3) if y > -13 else ())
        px[(-hw - 1, y)] = 'y'; px[(hw + 1, y)] = 'o' if y > -10 else 'y'
    for x in range(-7, 8):
        y = -11 + round(x * x / 40); px[(x, y)] = 'Y' if x == -3 else 'y' if x < 0 else 'o'
    hood = {-33: (-3, 3), -32: (-5, 5), -31: (-6, 6), -30: (-7, 7), -29: (-7, 7), -28: (-7, 7), -27: (-7, 7), -26: (-7, 7), -25: (-7, 7),
            -24: (-7, 7), -23: (-7, 7), -22: (-8, 8), -21: (-8, 8)}
    for y, (a, b) in hood.items():
        for x in range(a, b + 1): px[(x, y)] = 'C' if x <= a + 1 else 'b' if x >= b - 1 else 'B'
    for q in ((-1, -34), (0, -34), (1, -34), (-2, -35), (-3, -35)): px[q] = 'B'               # the point, bent over
    px[(-3, -35)] = px[(-1, -34)] = 'C'
    face = {-29: (-2, 2), -28: (-4, 4), -27: (-4, 4), -26: (-4, 4), -25: (-4, 4), -24: (-3, 3)}
    for y, (a, b) in face.items():
        for x in range(a, b + 1): px[(x, y)] = 'h'
        px[(a - 1, y)] = 'y'; px[(b + 1, y)] = 'o'
    for x in range(-1, 2): px[(x, -30)] = 'y'
    for x in range(-2, 3): px[(x, -23)] = 'o'
    lap = t % 8
    for x in range(-4, 5):                                   # the lapping surface of the water in his hood
        y = -28 + (1 if (x + lap) % 6 < 3 else 0)
        if px.get((x, y)) == 'h': px[(x, y)] = 'j'
    px[(-2, -26)] = px[(2, -26)] = 'j' if lap == 5 else 'e'
    for q in ((-7, -21), (-8, -20), (7, -21), (8, -20), (5, -31), (-11, -10), (12, -6)): px[q] = 'n'
    for q in ((-7, -20), (9, -19), (-11, -9), (12, -5)): px[q] = 'N'
    for q in ((-5, -31), (-3, -32)): px[q] = 'x'
    sw = (0, 0, 1, 1, 0, 0, -1, -1)[t % 8]
    for j, q in enumerate(((2, -32), (3, -31), (3, -30), (4, -29))): px[(q[0] + (sw if j > 1 else 0), q[1])] = 'V' if j < 2 else 'w'
    return px


def prior_C2(t, n, pose=None):
    breath = pose is None and t % 8 in (3, 4, 5, 6)
    px = body_C2(t)
    hand, ring = ((-13, -17), (-13, -15)) if pose is None else pose[:2]
    sleeve(px, [(-8, -18), (-11, -19), hand] if hand[0] <= -12 else [(-8, -18), hand], wide=2)
    px[(4, -10)] = px[(5, -10)] = 's'; px[(4, -9)] = px[(5, -9)] = 'S'
    fig = slump(px, -18, breath)
    if breath: hand = (hand[0], hand[1] + 1); ring = (ring[0], ring[1] + 1)
    lan = {}; lantern2(lan, ring[0], ring[1], t)
    body = rim(fig)
    fx = {}; chain(fx, (hand[0], hand[1] + 1), (ring[0], ring[1] - 1))
    for y in range(-23 + breath, 1):                          # water pouring out of the hood, down his front, into the pool
        for x in (-1, 0, 1):
            k = (y - t * 2 + x) % 5
            fx[(x, y)] = ('X' if x < 1 else 'Q') if k == 0 else 'Q' if k == 1 else 'j' if x == 1 else 'q'
    fx[(-2, -1)] = fx[(2, -1)] = 'Q' if t % 2 else 'q'
    src = [(-10, 0, 2, 1), (10, 0, 2, 5), (ring[0], ring[1] + 6, 2, 3), (-5, 0, 2, 6)] if pose is None else []
    d, rings = drips(src, t, n); fx.update(d)
    rings += [(-1, 1, t % 4), (1, 2, (t + 2) % 4)]
    return compose(pool(t, n, 15, 2, rings, deep=2, off=0), body, fx, glow='XQqj', front=lan), lan


POSE_C2 = [((-13, -17), (-13, -15)), ((-13, -22), (-16, -24)), ((-11, -27), (-14, -32)), ((-7, -31), (-9, -40)),
           ((-4, -19), (-2, -13)), ((-2, -10), (0, -6)), ((-5, -11), (-2, -7)), ((-11, -15), (-10, -13)), ((-13, -17), (-13, -15))]
def _splash2(px, i):
    if i == 5:
        for q in ((-5, 0), (-4, -1), (-6, -2), (4, 0), (5, -1), (6, -2), (-8, 1), (8, 1), (-3, -3), (3, -3)): px[q] = 'X'
    if i == 6:
        for q in ((-7, -1), (-8, -3), (7, -1), (8, -3), (-10, 1), (10, 1)): px[q] = 'Q'
def swing_C2(i): return run_swing(prior_C2, POSE_C2, {4: (-2, -40), 5: (2, -10)}, i, _splash2)


TAKES = {'A': prior_A, 'B': prior_B, 'C': prior_C2, 'C1': prior_C}
SWINGS = {'A': swing_A, 'B': swing_B, 'C': swing_C2, 'C1': swing_C}
IDLE_N, IDLE_MS = 8, 160

def round1(out):
    up = lambda im, k: im.resize((im.width * k, im.height * k), Image.NEAREST)
    S = 6
    for k, f in (('A', prior_A), ('B', prior_B), ('C', prior_C)):
        sw = {'A': swing_A, 'B': swing_B, 'C': swing_C}[k]
        gif(out + '/idle_%s.gif' % k, [up(render(f(i, IDLE_N)[0]), S) for i in range(IDLE_N)], [IDLE_MS] * IDLE_N)
        gif(out + '/swing_%s.gif' % k, [up(render(sw(i)), S) for i in range(9)], SWING_MS)
    cols = [('today', *old_prior())] + [(nm, p, pal) for nm, (p, pal) in zip(('deacon', 'chanter'), cultists())] + [(k, f(0, IDLE_N)[0], None) for k, f in (('A', prior_A), ('B', prior_B), ('C', prior_C))]
    cw = [34, 30, 30, 46, 46, 46][:len(cols)]
    lw, lh, gy = sum(cw), 60, 49
    im = Image.new('RGB', (lw, lh), BG); x0 = 0
    for (name, px, pal), w in zip(cols, cw):
        im.paste(render(px, pal, w, lh, w // 2, gy), (x0, 0)); x0 += w
    big = up(im, 6); d = ImageDraw.Draw(big); x0 = 0
    for (name, _, _), w in zip(cols, cw):
        d.text((x0 * 6 + w * 3 - 3 * len(name) * 2, (gy + 7) * 6), name, fill=(20, 20, 24)); x0 += w
    big.save(out + '/fronts.png')


def round2(out):
    """Take C at its new size: front_C.png, idle_C.gif, swing_C.gif, and scale.png (zealot, Prior C, Malrec at true relative size)."""
    up = lambda im, k: im.resize((im.width * k, im.height * k), Image.NEAREST)
    W2, H2, ox, oy = 40, 48, 22, 44
    up(render(prior_C2(0, IDLE_N)[0], None, W2, H2, ox, oy), 6).save(out + '/front_C.png')
    gif(out + '/idle_C.gif', [up(render(prior_C2(i, IDLE_N)[0], None, W2, H2, ox, oy), 6) for i in range(IDLE_N)], [IDLE_MS] * IDLE_N)
    gif(out + '/swing_C.gif', [up(render(swing_C2(i), None, W2, H2, ox, oy), 6) for i in range(9)], SWING_MS)
    ref = lambda f: Image.open(os.path.join('/tmp/ref', f)).convert('RGBA')
    zl, ml = ref('zealot_real.png'), ref('malrec_real.png')
    zl, ml = zl.crop(zl.getbbox()), ml.crop(ml.getbbox())
    pr = render(prior_C2(0, IDLE_N)[0], None, W2, H2, ox, oy)
    gy = 50; im = Image.new('RGB', (6 + zl.width + 8 + W2 + 8 + ml.width + 6, gy + 6), BG); x = 6
    im.paste(zl, (x, gy - zl.height + 1), zl); x += zl.width + 8
    im.paste(pr, (x, gy - oy)); x += W2 + 8
    im.paste(ml, (x, gy - ml.height + 1), ml)
    big = up(im, 6); d = ImageDraw.Draw(big)
    for t_, xx in (('zealot 21', 6), ('Prior C 36', 6 + zl.width + 8 + 8), ('Malrec 42', 6 + zl.width + 16 + W2)): d.text((xx * 6, (gy + 3) * 6), t_, fill=(20, 20, 24))
    big.save(out + '/scale.png')


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    out = args[0] if args else '/tmp/looks_prior2'; os.makedirs(out, exist_ok=True)
    round1(out) if '--round1' in sys.argv else round2(out)
    print('wrote', out)
