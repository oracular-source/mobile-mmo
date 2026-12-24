"""KING2 look pilot (Art, Dec 23, DRAFT, pictures only): the Skeleton King redrawn, three takes, front view only
(look before directions). Each take: a standing idle (slow breath, purple eye flicker), the 3-frame wind-up of his swing,
and the headless pose holding his skull up. Writes /tmp/king2/{a,b,c}_idle.gif and {a,b,c}_board.png.
  python3 tools/king2/draw.py
Recipe, all three: drawn at true size (player 15 x 18, the King about 1.8x), light from the top left, 3 shades + a highlight
per material, shadows lean purple, a 1 px black outline round him and round each piece in front of another (arms, sword)."""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from eng import Fig, ell, rect, poly, line, thick, path, shift, shade, K
from common import board, gif
OUT = '/tmp/king2'

# ---- the crypt family ----
BONE = ['#4e4658', '#8c8272', '#c8bfa6', '#ece4cc']
GOLD = ['#4e3c1c', '#806630', '#b4943e', '#e4cc74']
RUST = ['#3c2218', '#6e3c22', '#a05e30', '#c8844c']
STEEL = ['#34364a', '#5e6278', '#9298ac', '#d4d8e2']
CRIM = ['#2a1222', '#4c1c30', '#74303e', '#9a4a50']          # rotted royal red
LINE = ['#160d1c', '#21142a', '#2e1c38', '#3c2648']          # the mantle's lining, in shadow
FUR = ['#7c7478', '#b0a8a2', '#dcd4c6', '#f4eee2']
PURP = ['#2a1d45', '#3d2a63', '#6a4aa8', '#b48cff']
LEATH = ['#24161a', '#3e2622', '#5e3a2a', '#7e5236']
PLATE = ['#141219', '#24212c', '#3a3644', '#5e5a6c']
GLOW = ['#b48cff', '#d8c4ff', '#f2eaff', '#8a64d0']         # eye flicker steps
HP = {'W': BONE[3], 'w': BONE[2], 'e': BONE[1], 'd': BONE[0], 'p': PURP[0], 'q': PURP[1], 'r': PURP[2], 'v': PURP[3], 'V': GLOW[1],
      'Y': GOLD[3], 'y': GOLD[2], 'G': GOLD[1], 'g': GOLD[0], 'o': RUST[2], 'U': RUST[1], 'u': RUST[0], 'k': K,
      'S': STEEL[3], 's': STEEL[2], 'i': STEEL[1], 'I': STEEL[0], 'A': PLATE[3], 'a': PLATE[2], 'b': PLATE[1], 'c': PLATE[0]}
W, H, GY, CX = 52, 50, 46, 26
TOP = 6                                 # extra rows above row 0 (a raised mace goes over the top)          # canvas, ground row (his feet's last row), his middle column

# idle: 6 beats. breath = how far the upper body sinks; glow = eye colour step
IDLE = [dict(dy=0, g=0), dict(dy=0, g=1), dict(dy=1, g=2), dict(dy=1, g=1), dict(dy=1, g=0), dict(dy=0, g=3)]


def blade(f, hand, deg, n, part='sword', notch=(), w3=True, pal=STEEL, guard=9, edge=True, grip=3, wide=3):
    """A sword from the hand: pommel and grip behind the hand, a gold guard, a three-tone blade along deg (0 = right, 90 = up)."""
    dx, dy = math.cos(math.radians(deg)), -math.sin(math.radians(deg)); m = max(abs(dx), abs(dy)); ux, uy = dx / m, dy / m
    nx, ny = (0, 1) if abs(dx) > abs(dy) else (1, 0)
    if abs(abs(dx) - abs(dy)) < .2: nx, ny = (1, 0)
    at = lambda t, o=0: (round(hand[0] + ux * t + nx * o), round(hand[1] + uy * t + ny * o))
    px = {}
    for t in range(2, n + 1):
        tip = t >= n - 1
        for o, c in ((-1, pal[3]), (0, pal[2]), (1, pal[1]), (2, pal[0]))[:wide]:
            if tip and o: continue
            if t == n - 2 and o == 2: continue
            if w3 is False and o == 1: continue
            if (t, o) in notch: continue
            px[at(t, o)] = c
    g = at(1); half = guard // 2
    for q in range(-half, half + 1):
        px[(g[0] + nx * q, g[1] + ny * q)] = GOLD[2] if q < 0 else GOLD[1] if q < half else GOLD[0]
    for t in range(-grip, 1): px[at(t)] = LEATH[2] if t % 2 else LEATH[1]
    px[at(-grip - 1)] = GOLD[3]; px[at(-grip - 1, -1)] = GOLD[2]; px[at(-grip - 1, 1)] = GOLD[1]
    f.draw(px, part, edge=edge)
    return px


def arm(f, pts, part, w=2, tones=BONE):
    """A bone arm: upper arm and forearm 2 px, a darker knob at the elbow, a bony hand."""
    s = set()
    for a, b in zip(pts, pts[1:]): s |= thick(a, b, w)
    px = shade(s, tones, rim=True)
    for p in pts[1:-1]: px[p] = tones[0]
    h = pts[-1]; px.update({h: tones[3], (h[0] + 1, h[1]): tones[2], (h[0], h[1] + 1): tones[1], (h[0] + 1, h[1] + 1): tones[1]})
    f.draw(px, part, edge=True)


def hem(s, gy, seed, depth=(0, 0, 1, 0, 2, 1, 0, 0, 3, 1, 0, 2)):
    """Tear a cloth's bottom edge: per column, cut 0-3 rows off the floor line."""
    return {(x, y) for x, y in s if y <= gy - depth[(x * 7 + seed) % len(depth)]}


def folds(s, tones, period=4, phase=0, lit=-1):
    """Cloth: lit toward the top left, plus vertical folds (a light and a dark column every few pixels)."""
    px = shade(s, tones, rim=True)
    order = {c: i for i, c in enumerate(tones)}
    for (x, y), c in px.items():
        k = (x + phase) % period
        if k == 0: px[(x, y)] = tones[max(0, order[c] - 1)]
        elif k == 1 and order[c] < 3: px[(x, y)] = tones[min(2, order[c] + 1)]
    return px


def glow_eyes(f, eyes, g, halo=True):
    gl = {}
    for e in eyes:
        gl[e] = GLOW[g]
        if halo:
            for q in ((e[0] - 1, e[1]), (e[0] + 1, e[1]), (e[0], e[1] - 1), (e[0], e[1] + 1)):
                gl.setdefault(q, ('#6a4aa8', .35 if g in (1, 2) else .2))
    return gl


# ======================================================================================= TAKE A: the fallen king
# Rusted crown fused to the skull, a rotted crimson mantle with an ermine collar, a big notched greatsword he leans on.
HEAD_A = [
    "......k......",
    ".k...kYk...k.",
    "kyk.kYyGk.kGk",
    "kyyGkyvGkGGgk",
    "kYyyGyyGGGUgk",
    "kGoGgGgGgUugk",
    "kWoWwwwwwUeek",
    "kWkkkwwwkkkek",
    "kwpVpwewpVpdk",
    "kwkkkekekkkdk",
    ".kwwekkkewdk.",
    ".kWkWkwkwkek.",
    "..kwwwwwedk..",
]
EYES_A = [(3, 8), (9, 8)]


def head_a(f, x0, y0, part='head'):
    f.stamp(HEAD_A, x0, y0, HP, part, edge=True)
    return [(x0 + a, y0 + b) for a, b in EYES_A]


def take_a(pose='idle', dy=0, g=0, beat=0):
    f = Fig(W, H, TOP); gl = {}
    up = lambda s: shift(s, 0, dy)                           # upper body sinks with the breath; the feet and hem stay
    lean = {'w1': 0, 'w2': -1, 'w3': -1}.get(pose, 0); U = lambda s: shift(s, 0, dy + lean)
    # mantle (behind): outer cloth, gold-trimmed front edges, dark lining between them
    outer = poly([(15, 24), (37, 24), (40, 31), (43, GY + 1), (9, GY + 1), (12, 31)])
    outer = hem(outer, GY, 3 + beat // 3)
    lining = poly([(20, 28), (32, 28), (35, GY + 1), (17, GY + 1)]) & outer
    f.draw(folds(U(outer) - set(), CRIM, 4, 1), 'mantle')
    f.draw(shade(U(lining) if False else lining, LINE, mode='v'), 'lining')
    trim = set(line((20, 28 + dy), (17, GY))) | set(line((32, 28 + dy), (35, GY)))
    f.draw({q: GOLD[1] if q[0] < CX else GOLD[0] for q in trim if q in outer}, 'trim')
    # legs and feet (bone), pelvis, spine, ribs
    for sx in (-1, 1):
        hip = (CX + 3 * sx, 36 + dy); knee = (CX + 4 * sx, 40); foot = (CX + 4 * sx, GY - 1)
        s = thick(hip, knee, 2) | thick(knee, foot, 2)
        f.draw(shade(s, BONE), 'leg', edge=True)
        f.draw({knee: BONE[0], (knee[0] + 1, knee[1]): BONE[1]}, 'leg')
        ft = rect(min(foot[0], foot[0] + 3 * sx), GY, 4, 1) | {(foot[0], GY - 1), (foot[0] + sx, GY - 1)}
        f.draw(shade(ft, BONE, mode='v', bias=.4), 'foot', edge=True)
    pel = up(poly([(CX - 5, 33), (CX + 5, 33), (CX + 4, 36), (CX + 1, 37), (CX - 1, 37), (CX - 4, 36)]))
    pp = shade(pel, BONE); pp[(CX - 2, 35 + dy)] = BONE[0]; pp[(CX + 2, 35 + dy)] = BONE[0]; pp[(CX, 36 + dy)] = BONE[0]
    f.draw(pp, 'pelvis', edge=True)
    cage = up(ell(CX, 29.5, 6.2, 4.6))
    rp = shade(cage, BONE)
    for (x, y) in cage:
        if (y - dy) % 2 == 0: rp[(x, y)] = K if abs(x - CX) > 0 else BONE[1]     # gaps between ribs
    for y in range(25, 34): rp[(CX, y + dy)] = BONE[2] if y % 2 else BONE[1]      # spine
    f.draw(rp, 'ribs', edge=True)
    f.fill(up({(CX, 32), (CX, 33)}), BONE[1], 'spine')
    # the free arm (his left, our right): hangs and clutches the mantle's edge
    if pose != 'headless': arm(f, [(CX + 8, 27 + dy), (CX + 10, 31 + dy), (CX + 8, 34 + dy)], 'larm')
    # ermine collar: big, lumpy, with black tail spots
    col = up(ell(CX, 25, 12.5, 2.6) | ell(CX - 9, 26, 4, 2.6) | ell(CX + 9, 26, 4, 2.6) | ell(CX, 26.5, 5, 1.6))
    cp = shade(col, FUR)
    for sx, sy in ((-10, 24), (-8, 27), (-12, 26), (9, 24), (11, 26), (7, 27), (-3, 27), (3, 27), (-6, 25), (5, 25)):
        q = (CX + sx, sy + dy)
        if q in col and (q[0], q[1] + 1) in col:
            cp[q] = K; cp[(q[0], q[1] + 1)] = '#2a2228'
            for n in ((q[0] - 1, q[1]), (q[0] + 1, q[1]), (q[0], q[1] - 1)):
                if n in col: cp[n] = FUR[3]
    for x in range(CX - 16, CX + 17):
        if x % 3 == 0:
            for y in range(20, 32):
                if (x, y + dy) in col and (x, y + dy + 1) not in col: cp[(x, y + dy + 1)] = FUR[1]; break
    f.draw(cp, 'collar', edge=True)
    # head
    if pose != 'headless':
        hx = CX - 6 + (lean if pose == 'w3' else 0); eyes = head_a(f, hx, 14 + dy + lean)
        gl.update(glow_eyes(f, eyes, g))
    else:
        nk = up({(CX - 1, 23), (CX, 23), (CX + 1, 23), (CX, 22)})
        f.draw(shade(nk, BONE), 'neck', edge=True)
        gl.update({(CX, 21 + dy): ('#b48cff', .9), (CX - 1, 22 + dy): ('#8a64d0', .6), (CX + 1, 22 + dy): ('#8a64d0', .6),
                   (CX, 20 + dy): ('#6a4aa8', .5), (CX + 1, 19 + dy): ('#6a4aa8', .3)})
        arm(f, [(CX + 9, 26 + dy), (CX + 13, 20 + dy), (CX + 11, 14 + dy)], 'larm')
        eyes = head_a(f, CX + 5, 1 + dy, 'held')
        f.draw({(CX + 10, 14 + dy): BONE[3], (CX + 12, 14 + dy): BONE[2], (CX + 13, 13 + dy): BONE[1]}, 'hand', edge=True)
        gl.update(glow_eyes(f, eyes, g))
    # sword arm + greatsword (his right, our left)
    if pose in ('idle', 'headless'):
        arm(f, [(CX - 8, 27 + dy), (CX - 12, 29 + dy), (CX - 14, 30)], 'rarm')
        blade(f, (CX - 15, 30), 270, 16, notch={(5, 1), (6, 1), (10, -1)}, guard=11, wide=4)
    elif pose == 'w1':
        arm(f, [(CX - 8, 27), (CX - 12, 29), (CX - 13, 27)], 'rarm')
        blade(f, (CX - 14, 27), 243.43, 16, notch={(5, 1), (6, 1), (10, -1)}, guard=11, wide=4)
    elif pose == 'w2':
        arm(f, [(CX - 8, 26), (CX - 13, 25), (CX - 13, 20)], 'rarm')
        blade(f, (CX - 13, 20), 116.57, 16, notch={(5, 1), (6, 1), (10, -1)}, guard=11, wide=4)
    elif pose == 'w3':
        arm(f, [(CX - 8, 25), (CX - 12, 18), (CX - 9, 12)], 'rarm')
        blade(f, (CX - 9, 12), 63.43, 16, notch={(5, 1), (6, 1), (10, -1)}, guard=11, wide=4)
    f.outline()
    return f.img(gl)


# ======================================================================================= TAKE B: the armoured lord
# Blackened plate half fallen away (his left side bare bone), a great helm with the crown riveted round it, a torn purple
# tabard, a broad sword planted in front with both hands on the pommel. Headless: he lifts the whole helm off.
BP = dict(HP, c='#16141e', b='#2e2c3c', a='#504e64', A='#827f96', H='#b4b2c4', x='#1e1a28', t='#2e1f4c', T='#4a3376', P='#6a4e9e')
HELM_B = [
    ".k.k.k.k.k.",
    "kYkYkYkykGk",
    "kyyyyvyyGgk",
    "kGgGgGgGggk",
    "kHAAAaaabbk",
    "kAAaaAaabck",
    "kHaaaAaabck",
    "kAkkkAkkkck",
    "kpVpkAkpVpk",
    "kAkkkAkkkck",
    "kAaaaAaxaxk",
    "kAaaaAaaxbk",
    "kaaaaAaxaxk",
    ".kbbbbbbbk.",
    "..kkkkkkk..",
]
EYES_B = [(2, 8), (8, 8)]
PLB = ['#16141e', '#2e2c3c', '#504e64', '#827f96']
TAB = ['#1d1330', '#2e1f4c', '#4a3376', '#6a4e9e']


def take_b(pose='idle', dy=0, g=0, beat=0):
    f = Fig(W, H, TOP); gl = {}; up = lambda s: shift(s, 0, dy)
    lean = {'w2': -1, 'w3': -1}.get(pose, 0)
    # a torn half-cape hanging behind, to the knees
    cape = hem(poly([(CX - 10, 26), (CX + 9, 26), (CX + 12, 41), (CX - 13, 41)]), 41, 5 + beat // 3, (0, 1, 3, 0, 2, 4, 1, 0, 2))
    f.draw(folds(up(cape), TAB, 3, 0), 'cape')
    # legs: his right (our left) in a plate greave, his left bare bone with only the knee cop left
    lg = thick((CX - 4, 38 + dy), (CX - 5, 41), 3) | thick((CX - 5, 41), (CX - 5, GY - 1), 3)
    gp = shade(lg, PLB); gp.update({(CX - 6, 41): PLB[3], (CX - 5, 41): PLB[3], (CX - 4, 41): PLB[1]})
    f.draw(gp, 'legr', edge=True)
    f.draw(shade(rect(CX - 8, GY, 5, 1) | rect(CX - 7, GY - 1, 3, 1), PLB, mode='v', bias=.5), 'footr', edge=True)
    lb = thick((CX + 4, 38 + dy), (CX + 5, 41), 2) | thick((CX + 5, 41), (CX + 5, GY - 1), 2)
    f.draw(shade(lb, BONE), 'legl', edge=True)
    f.draw(shade(rect(CX + 4, 40, 3, 2), PLB, bias=.4), 'kneecop', edge=True)
    f.draw(shade(rect(CX + 4, GY, 4, 1) | {(CX + 5, GY - 1)}, BONE, mode='v', bias=.4), 'footl', edge=True)
    # torso: plate on his right half (our left), ribs bare on the rest, a jagged broken edge between
    cage = up(ell(CX + 1, 31, 6, 4.2)); rp = shade(cage, BONE)
    for (x, y) in cage:
        if (y - dy) % 2 == 0: rp[(x, y)] = K if x != CX + 1 else BONE[1]
    f.draw(rp, 'ribs', edge=True)
    jag = [(CX + 1, 26), (CX + 3, 28), (CX + 1, 30), (CX + 3, 32), (CX + 2, 34)]
    plate = up(poly([(CX - 8, 26)] + jag + [(CX + 2, 36), (CX - 7, 36), (CX - 9, 31)]))
    f.draw(shade(plate, PLB, bias=.25), 'plate', edge=True)
    belt = up(rect(CX - 8, 35, 16, 2)); bp = shade(belt, LEATH, mode='v'); bp.update({q: GOLD[2] for q in up({(CX - 1, 35), (CX, 35), (CX - 1, 36), (CX, 36)})})
    f.draw(bp, 'belt', edge=True)
    # tabard below the belt with the crown sign, torn
    tab = hem(poly([(CX - 4, 37), (CX + 4, 37), (CX + 5, 44), (CX - 5, 44)]), 44, 2, (0, 2, 1, 3, 0, 1))
    tp = folds(up(tab), TAB, 3, 1)
    sign = ["y.y.y", "yyYyy", "GyyyG"]                                          # a small gold crown
    for j, r in enumerate(sign):
        for i, ch in enumerate(r):
            if ch != '.': tp[(CX - 2 + i, 38 + j + dy)] = {'y': GOLD[2], 'Y': GOLD[3], 'G': GOLD[1]}[ch]
    f.draw(tp, 'tabard', edge=True)
    f.draw(shade(up(ell(CX, 26, 4.5, 1.5)), PLB, bias=.3), 'gorget', edge=True)
    # shoulders: a huge pauldron in three lames on his right (our left), bare bone on his left with a snapped strap
    pl = up(ell(CX - 9, 27, 5.5, 3.4) | ell(CX - 10, 30, 4.5, 2))
    pa = shade(pl, PLB, bias=.3)
    for x in range(CX - 15, CX - 3):
        for yy, c in ((28, K), (29, PLB[3]), (31, K), (32, PLB[2])):
            if (x, yy + dy) in pl and (x, yy + dy - 1) in pl: pa[(x, yy + dy)] = c
    pa[(CX - 11, 25 + dy)] = '#b4b2c4'; pa[(CX - 10, 24 + dy)] = '#b4b2c4'
    f.draw(pa, 'pauldron', edge=True)
    f.draw(shade(up(ell(CX + 8, 27, 2.4, 1.8)), BONE), 'lshoulder', edge=True)
    f.draw({q: LEATH[2] for q in up({(CX + 6, 26), (CX + 7, 25), (CX + 5, 27)})}, 'strap')
    hy = 13 + dy + lean
    if pose != 'headless':
        f.stamp(HELM_B, CX - 5, hy, BP, 'helm', edge=True); gl.update(glow_eyes(f, [(CX - 5 + a, hy + b) for a, b in EYES_B], g))
        arm(f, [(CX + 8, 28 + dy), (CX + 10, 32 + dy), (CX + 9, 36 + dy)], 'larm')           # bare arm hangs by the belt
    else:
        for (x, y, a) in ((CX, 24, .9), (CX - 1, 24, .6), (CX + 1, 24, .6), (CX, 23, .8), (CX - 1, 22, .5), (CX + 1, 21, .45),
                          (CX, 20, .35), (CX - 1, 19, .25), (CX, 18, .18)):
            gl[(x, y + dy)] = ('#b48cff', a)                                    # soul-light pours out of the empty gorget
        arm(f, [(CX + 8, 28 + dy), (CX + 13, 22 + dy), (CX + 11, 17 + dy)], 'larm')
        f.stamp(HELM_B, CX + 6, 3 + dy, BP, 'held', edge=True); gl.update(glow_eyes(f, [(CX + 6 + a, 3 + dy + b) for a, b in EYES_B], g))
        f.draw({(CX + 10, 17 + dy): BONE[3], (CX + 12, 17 + dy): BONE[2], (CX + 13, 16 + dy): BONE[1]}, 'hand', edge=True)
    # the broadsword in his plate fist: resting back on his shoulder, then up, over and cocked
    gaunt = lambda pts: arm(f, pts, 'rarm', 3, PLB)
    N = dict(notch={(8, -1), (9, -1)}, guard=9, wide=4, grip=3)
    if pose in ('idle', 'headless'):
        gaunt([(CX - 8, 30 + dy), (CX - 6, 34 + dy), (CX - 3, 32 + dy)])
        blade(f, (CX - 4, 32 + dy), 116.57, 18, **N)
    elif pose == 'w1':
        gaunt([(CX - 8, 30), (CX - 9, 33), (CX - 6, 29)]); blade(f, (CX - 7, 29), 104.04, 18, **N)
    elif pose == 'w2':
        gaunt([(CX - 8, 29), (CX - 12, 26), (CX - 11, 20)]); blade(f, (CX - 11, 20), 90, 18, **N)
    else:
        gaunt([(CX - 8, 28), (CX - 11, 20), (CX - 7, 14)]); blade(f, (CX - 7, 14), 63.43, 18, **N)
    f.outline()
    return f.img(gl)


# ======================================================================================= TAKE C: the bone throne-king
# Thin and tall: a long skull under a tall crown of bone spikes, an open ribcage with his purple soul burning inside,
# a ragged purple cloak, a long sceptre-mace (gold flanged head, a soul gem) in his right hand.
HEAD_C = [
    "..k...k...k..",
    ".kWk.kWk.kek.",
    ".kwk.kwk.kek.",
    "kWwk.kwek.kek",
    "kwekkWwekkdek",
    "kYyyyyvyyGGgk",
    "kGgGgGgGgGggk",
    ".kWWwwwwwwek.",
    ".kWwwwwwwwek.",
    ".kwkkkwkkkdk.",
    ".kwpVpepVpdk.",
    ".kwkpkekpkdk.",
    "..kwekkkwek..",
    "..kwwwkweek..",
    "..kWkWkWkek..",
    "...kwwwwek...",
    "....kkkkk....",
]
EYES_C = [(4, 10), (8, 10)]
CLOAK = ['#1d1330', '#2e1f4c', '#46306e', '#5e4490']


def mace(f, base, top, part='mace', g=0):
    """The sceptre-mace: a gold shaft, a round flanged head (four ridges, a spike on top), a soul gem in its face."""
    px = {}
    for i, q in enumerate(line(base, top)):
        px[q] = GOLD[2] if i % 3 else GOLD[1]; px[(q[0] + 1, q[1])] = GOLD[0]
    f.draw(px, part, edge=True)
    hx, hy = top; head = ell(hx + .5, hy - 3, 2.7, 3.2)
    hp = shade(head, GOLD)
    for x in (hx - 1, hx + 2):                                # the flanges' dark grooves
        for y in range(hy - 5, hy):
            if (x, y) in head: hp[(x, y)] = GOLD[0]
    f.draw(hp, part, edge=True)
    f.draw({(hx, hy - 7): GOLD[3], (hx + 1, hy - 7): GOLD[2], (hx, hy - 8): GOLD[2], (hx - 3, hy - 3): GOLD[2], (hx + 4, hy - 3): GOLD[1],
            (hx, hy + 1): GOLD[1], (hx + 1, hy + 1): GOLD[0]}, part, edge=True)
    return {(hx, hy - 3): GLOW[g], (hx + 1, hy - 3): GLOW[3], (hx, hy - 4): GLOW[3], (hx + 1, hy - 4): GLOW[0]}


def take_c(pose='idle', dy=0, g=0, beat=0):
    f = Fig(W, H, TOP); gl = {}; up = lambda s: shift(s, 0, dy)
    lean = {'w2': -1, 'w3': -1}.get(pose, 0)
    # ragged cloak: narrow at the shoulders, long tatters
    cl = poly([(CX - 7, 23), (CX + 7, 23), (CX + 11, 34), (CX + 12, GY + 1), (CX - 12, GY + 1), (CX - 11, 34)])
    cl = hem(cl, GY, 2 + beat // 2, (0, 3, 5, 1, 0, 4, 2, 6, 0, 3, 1, 5))
    inner = poly([(CX - 4, 34), (CX + 4, 34), (CX + 6, GY + 1), (CX - 6, GY + 1)]) & cl
    f.draw(folds(up(cl - inner) | (cl - inner) if False else shift(cl - inner, 0, 0), CLOAK, 3, 0), 'cloak')
    f.draw(shade(inner, LINE, mode='v'), 'lining')
    # long thin legs
    for sx in (-1, 1):
        s = thick((CX + 2 * sx, 37 + dy), (CX + 3 * sx, 41), 2) | thick((CX + 3 * sx, 41), (CX + 3 * sx, GY - 1), 1)
        f.draw(shade(s, BONE), 'leg', edge=True)
        f.draw(shade(rect(min(CX + 3 * sx, CX + 3 * sx + 2 * sx), GY, 3, 1), BONE, mode='v', bias=.4), 'foot', edge=True)
    pel = up(poly([(CX - 4, 35), (CX + 4, 35), (CX + 3, 37), (CX - 3, 37)])); f.draw(shade(pel, BONE), 'pelvis', edge=True)
    # the open cage: the soul burns between the ribs
    cage = up(ell(CX, 29.5, 5.2, 5.4)); hollow = up(ell(CX, 29.5, 2.6, 3.6))
    rp = shade(cage, BONE)
    for (x, y) in cage:
        if (y - dy) % 2 == 0: rp[(x, y)] = K
    for q in hollow: rp[q] = PURP[0]
    for y in range(24, 36): rp[(CX, y + dy)] = BONE[1] if y % 2 else BONE[0]          # spine at the back of the hollow
    f.draw(rp, 'ribs', edge=True)
    for y in range(26, 34, 2):
        for x in (CX - 3, CX - 2, CX + 2, CX + 3): f.draw({(x, y + dy): BONE[2] if x < CX else BONE[1]}, 'ribs')   # ribs across the front
    pulse = [.55, .7, .9, 1., .8, .6][beat % 6] if pose != 'headless' else 1.
    for (x, y) in hollow:
        d = math.hypot(x - CX, (y - dy - 29.5) * .8)
        if d < 1.3: gl[(x, y)] = GLOW[2] if pulse > .85 else GLOW[1]
        elif d < 2.4: gl[(x, y)] = ('#b48cff', .55 * pulse + .2)
        else: gl[(x, y)] = ('#6a4aa8', .35 * pulse)
    # bone spaulders and collarbone
    for sx in (-1, 1):
        f.draw(shade(up(ell(CX + 6 * sx, 24.5, 2.6, 1.8)), BONE), 'sh', edge=True)
        f.draw({q: BONE[1] for q in up({(CX + 7 * sx, 23), (CX + 8 * sx, 24)})}, 'sh')
    f.draw(shade(up(rect(CX - 1, 22, 3, 2)), BONE), 'neck', edge=True)
    hy = 7 + dy + lean
    if pose != 'headless':
        f.stamp(HEAD_C, CX - 6, hy, HP, 'head', edge=True); gl.update(glow_eyes(f, [(CX - 6 + a, hy + b) for a, b in EYES_C], g))
        # left hand: long fingers clawed open at the hip
        arm(f, [(CX + 7, 25 + dy), (CX + 9, 30 + dy), (CX + 9, 35 + dy)], 'larm', 1)
        f.draw({(CX + 10, 36 + dy): BONE[2], (CX + 9, 37 + dy): BONE[1], (CX + 8, 37 + dy): BONE[1], (CX + 10, 38 + dy): BONE[1]}, 'fingers', edge=True)
    else:
        for (x, y, a) in ((CX, 21, .8), (CX, 20, .6), (CX - 1, 19, .4), (CX, 18, .3), (CX + 1, 17, .2)): gl[(x, y + dy)] = ('#b48cff', a)
        arm(f, [(CX + 7, 25 + dy), (CX + 12, 19 + dy), (CX + 11, 18 + dy)], 'larm', 1)
        f.stamp(HEAD_C, CX + 5, 1 + dy, HP, 'held', edge=True); gl.update(glow_eyes(f, [(CX + 5 + a, 1 + dy + b) for a, b in EYES_C], g))
        f.draw({(CX + 9, 17 + dy): BONE[3], (CX + 13, 17 + dy): BONE[2], (CX + 14, 16 + dy): BONE[1], (CX + 8, 16 + dy): BONE[2]}, 'fingers', edge=True)
    # the sceptre-mace in his right hand (our left)
    if pose in ('idle', 'headless'):
        arm(f, [(CX - 7, 25 + dy), (CX - 9, 30 + dy), (CX - 11, 31 + dy)], 'rarm', 1)
        gl.update(mace(f, (CX - 12, GY), (CX - 12, 18), g=g))
        f.draw({(CX - 12, 31 + dy): BONE[3], (CX - 11, 32 + dy): BONE[2], (CX - 12, 32 + dy): BONE[2]}, 'rhand', edge=True)
    elif pose == 'w1':
        arm(f, [(CX - 7, 25), (CX - 10, 29), (CX - 11, 27)], 'rarm', 1); gl.update(mace(f, (CX - 6, 39), (CX - 15, 15), g=g))
    elif pose == 'w2':
        arm(f, [(CX - 7, 24), (CX - 12, 23), (CX - 12, 18)], 'rarm', 1); gl.update(mace(f, (CX - 9, 26), (CX - 17, 8), g=g))
    else:
        arm(f, [(CX - 7, 24), (CX - 11, 17), (CX - 8, 11)], 'rarm', 1); gl.update(mace(f, (CX - 11, 18), (CX - 1, 2), g=g))
    f.outline()
    return f.img(gl)


TAKES = {'a': take_a, 'b': take_b, 'c': take_c}


def frames(fn):
    idle = [fn('idle', b['dy'], b['g'], i) for i, b in enumerate(IDLE)]
    wind = [fn(p, 0, 1) for p in ('w1', 'w2', 'w3')]
    hl = [fn('headless', 0, 1), fn('headless', 1, 2)]
    return idle, wind, hl


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for k in (sys.argv[1:] or TAKES):
        idle, wind, hl = frames(TAKES[k])
        gif('%s/%s_idle.gif' % (OUT, k), idle, 150)
        board([idle[0]] + wind + [hl[0]], '%s/%s_board.png' % (OUT, k), GY + TOP, ['idle 1', 'wind 1', 'wind 2', 'wind 3 (held)', 'headless'])
        print(k, 'ok')
