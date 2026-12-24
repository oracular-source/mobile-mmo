"""KING2 take A, his moves, FRONT VIEW ONLY (pilot, Dec 23; the 8 directions follow once the owner OKs these). DRAFT,
pictures only: nothing in the game changes.
  python3 tools/king2/moves.py   -> /tmp/king2/moves/{idle,walk,attack,throw,headoff,headless_idle,headless_attack,death}.gif
                                    + moves.png (contact sheet, frame numbers), 6x whole-number nearest, true colours.
Same kit, sizes and colours as the approved front (draw.take_a / dirs.king('s')): every pose moves the same measured parts
(skull 13, collar 27, ribs 13, legs, feet, the 21-tall greatsword). Timing follows heavy-weapon practice: a long held
wind-up (the telegraph), 50-60 ms smear, the impact held, a small rebound, a quick recovery."""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from PIL import Image, ImageDraw
from eng import Fig, ell, rect, poly, line, thick, shift, shade, K
from draw import BONE, GOLD, CRIM, LINE, FUR, STEEL, HP, GY, blade, arm, hem, folds, glow_eyes, HEAD_A, EYES_A, GLOW
from common import BG, shadow
import sword, draw as _D
blade = _D.blade = sword.blade           # the battered greatsword (owner, Dec 23)
OUT = '/tmp/king2/moves'
W2, H2, TOP2, C = 76, 50, 16, 38
CROWN, SKULL = HEAD_A[:6], HEAD_A[6:]
RIB = 29                                # the rib he tears out: the top lit bar, left of the spine
S0 = [(-8, 27), (-12, 29), (-14, 30)]; F0 = [(8, 27), (10, 31), (8, 34)]
DEF = dict(dy=0, bx=0, g=0, beat=0, sway=0, hdx=0, hdy=0, head='on', skull=None, sarm=S0, blade=((-15, 30), 270, 16),
           farm=F0, legs={}, rib_out=False, ribglow=0, neck=0, fx=(), mantle=True, sback=False, body=True)


def R(pts, bx=0, dy=0): return [(C + x + bx, y + dy) for x, y in pts]


def stamp_skull(f, x0, y0, g, gl, crown=True, part='held'):
    rows = HEAD_A if crown else SKULL; oy = 0 if crown else 6
    f.stamp(rows, x0, y0, HP, part, edge=True)
    gl.update(glow_eyes(f, [(x0 + a, y0 + b - oy) for a, b in EYES_A], g) if g is not None else {})


def bonebit(f, a, b, part='bits'):
    """A loose bone: a 1 px shaft with a knob at each end, outlined."""
    px = {q: BONE[2] for q in line(a, b)}
    for e in (a, b): px[e] = BONE[3]; px[(e[0], e[1] + 1)] = BONE[1]
    f.draw(px, part, edge=True)


def smear(gl, cx, cy, r0, r1, a0, a1):
    """The sword's path: a solid pale crescent, thickest at a1 (where the blade is now); drawn over him, no outline."""
    lo, hi = min(a0, a1), max(a0, a1)
    for y in range(cy - r1 - 1, cy + r1 + 2):
        for x in range(cx - r1 - 1, cx + r1 + 2):
            d = math.hypot(x - cx, y - cy); a = math.degrees(math.atan2(cy - y, x - cx))
            if not lo <= a <= hi: continue
            t = (a - a0) / (a1 - a0); w = (r1 - r0) * (.2 + .8 * t)
            if r1 - w <= d <= r1: gl[(x, y)] = STEEL[3] if d > r1 - w * .45 else ('#9298ac', .55)


def king(**P):
    P = dict(DEF, **P); f = Fig(W2, H2, TOP2); gl = {}
    bx, dy, sw = P['bx'], P['dy'], P['sway']; U = lambda s: shift(s, bx, dy)
    if P['sback']: _sword(f, P)
    for fn in [q for q in P['fx'] if getattr(q, 'behind', 0)]: fn(f, gl)
    if P['mantle']:
        outer = poly([(C - 11 + bx, 24 + dy), (C + 11 + bx, 24 + dy), (C + 14 + bx + sw // 2, 31 + dy // 2), (C + 17 + sw, GY + 1),
                      (C - 17 + sw, GY + 1), (C - 14 + bx + sw // 2, 31 + dy // 2)])
        outer = hem(outer, GY, 3 + P['beat'])
        lining = poly([(C - 6 + bx, 28 + dy), (C + 6 + bx, 28 + dy), (C + 9 + sw, GY + 1), (C - 9 + sw, GY + 1)]) & outer
        f.draw(folds(outer, CRIM, 4, 1 + P['beat'] % 2), 'mantle'); f.draw(shade(lining, LINE, mode='v'), 'lining')
        trim = set(line((C - 6 + bx, 28 + dy), (C - 9 + sw, GY))) | set(line((C + 6 + bx, 28 + dy), (C + 9 + sw, GY)))
        f.draw({q: GOLD[1] if q[0] < C + bx else GOLD[0] for q in trim if q in outer}, 'trim')
    if P['body']:
        for sx in (-1, 1):
            L = P['legs'].get(sx, {}); lift = L.get('lift', 0)
            hip = (C + 3 * sx + bx, 36 + dy); foot = (C + 4 * sx + L.get('fx', 0), GY - 1 - lift)
            knee = (C + 4 * sx + round(bx / 2) + sx * max(0, dy - 1) + L.get('kx', 0), (hip[1] + foot[1]) // 2 - (1 if lift else 0))
            s = thick(hip, knee, 2) | thick(knee, foot, 2)
            f.draw(shade(s, BONE), 'leg', edge=True); f.draw({knee: BONE[0], (knee[0] + 1, knee[1]): BONE[1]}, 'leg')
            ft = rect(min(foot[0], foot[0] + 3 * sx), GY - lift, 4, 1) | {(foot[0], GY - 1 - lift), (foot[0] + sx, GY - 1 - lift)}
            f.draw(shade(ft, BONE, mode='v', bias=.4), 'foot', edge=True)
        pel = U(poly([(C - 5, 33), (C + 5, 33), (C + 4, 36), (C + 1, 37), (C - 1, 37), (C - 4, 36)]))
        pp = shade(pel, BONE)
        for q in ((C - 2, 35), (C + 2, 35), (C, 36)): pp[(q[0] + bx, q[1] + dy)] = BONE[0]
        f.draw(pp, 'pelvis', edge=True)
        cage = U(ell(C, 29.5, 6.2, 4.6)); rp = shade(cage, BONE)
        for (x, y) in cage:
            if (y - dy) % 2 == 0: rp[(x, y)] = K if x != C + bx else BONE[1]
        for y in range(25, 34): rp[(C + bx, y + dy)] = BONE[2] if y % 2 else BONE[1]
        if P['rib_out']:                                          # the torn-out rib: a gap of soul-light in his ribs, left of the spine (our left, the lit side)
            for x in range(C - 7 + bx, C + bx):
                if (x, RIB + dy) in rp: rp[(x, RIB + dy)] = '#2a1d45'; gl[(x, RIB + dy)] = ('#b48cff', .85 if x > C - 4 + bx else .5)
        f.draw(rp, 'ribs', edge=True)
        f.fill(U({(C, 32), (C, 33)}), BONE[1], 'spine')
        if P['ribglow']:                                          # light leaks between the ribs
            for (x, y) in cage:
                if (y - dy) % 2 == 0 and x != C + bx and abs(x - C - bx) < 5: gl[(x, y)] = ('#b48cff', P['ribglow'])
    if P['farm'] and not P.get('farm_late'): arm(f, R(P['farm']), 'larm')
    col = U(ell(C, 25, 12.5, 2.6) | ell(C - 9, 26, 4, 2.6) | ell(C + 9, 26, 4, 2.6) | ell(C, 26.5, 5, 1.6))
    if P['body']:
        cp = shade(col, FUR)
        for sx, sy in ((-10, 24), (-8, 27), (-12, 26), (9, 24), (11, 26), (7, 27), (-3, 27), (3, 27), (-6, 25), (5, 25)):
            q = (C + sx + bx, sy + dy)
            if q in col and (q[0], q[1] + 1) in col:
                cp[q] = K; cp[(q[0], q[1] + 1)] = '#2a2228'
                for n in ((q[0] - 1, q[1]), (q[0] + 1, q[1]), (q[0], q[1] - 1)):
                    if n in col: cp[n] = FUR[3]
        for x in range(C - 16 + bx, C + 17 + bx):
            if (x - bx + C - 26) % 3 == 0:
                for y in range(20, 34):
                    if (x, y) in col and (x, y + 1) not in col: cp[(x, y + 1)] = FUR[1]; break
        f.draw(cp, 'collar', edge=True)
    if P['farm'] and P.get('farm_late'): arm(f, R(P['farm']), 'larm')
    if P['head'] == 'on':
        x0 = C - 6 + bx + P['hdx']; y0 = 14 + dy + P['hdy']
        f.stamp(HEAD_A, x0, y0, HP, 'head', edge=True); gl.update(glow_eyes(f, [(x0 + a, y0 + b) for a, b in EYES_A], P['g']))
    else:
        nk = U({(C - 1, 23), (C, 23), (C + 1, 23), (C, 22)}); f.draw(shade(nk, BONE), 'neck', edge=True)
        n = P['neck'] or .9
        gl.update({(C + bx, 21 + dy): ('#b48cff', n), (C - 1 + bx, 22 + dy): ('#8a64d0', n * .7), (C + 1 + bx, 22 + dy): ('#8a64d0', n * .7),
                   (C + bx, 20 + dy): ('#6a4aa8', n * .55), (C + 1 + bx, 19 + dy): ('#6a4aa8', n * .35)})
        if P['skull']: stamp_skull(f, C + P['skull'][0], P['skull'][1], P['g'], gl)
    if not P['sback']: _sword(f, P)
    for fn in [q for q in P['fx'] if not getattr(q, 'behind', 0)]: fn(f, gl)
    f.outline()
    return f.img(gl)


def _sword(f, P):
    if P['sarm']: arm(f, R(P['sarm']), 'rarm')
    if P['blade']:
        (hx, hy), deg, n = P['blade']
        blade(f, (C + hx, hy), deg, n, notch={(5, 1), (6, 1), (10, -1)}, guard=11, wide=4)


def held_hand(sk):
    """Fingers round the held skull's jaw (the palm under it)."""
    x, y = C + sk[0], sk[1] + 13
    def fn(f, gl): f.draw({(x + 5, y): BONE[3], (x + 7, y): BONE[2], (x + 8, y - 1): BONE[1]}, 'hand', edge=True)
    return fn


def dust(pts, a=.0):
    def fn(f, gl):
        for i, (x, y) in enumerate(pts): gl[(C + x, y)] = ('#8c8272', .55) if i % 3 else '#5e5662'
    return fn


def spark(pts, col='#f2eaff'):
    def fn(f, gl):
        for x, y in pts: gl[(C + x, y)] = col
    return fn


def rib_pixels():
    """His own rib bar, pixel for pixel: row RIB (29) of the ribcage, left of the spine (our left, the lit side), its own shading."""
    rp = shade(ell(C, 29.5, 6.2, 4.6), BONE); xs = [x for x in range(C - 7, C) if (x, RIB) in rp]
    return [(x - xs[0], rp[(x, RIB)]) for x in xs]


def rib_in_hand(hx, hy, up=False):
    """That same rib in his left hand: held level by its spine end (the hand's at its left), outlined like the cage."""
    def fn(f, gl):
        f.draw({(C + hx + 1 + i, hy - (1 if up else 0)): c for i, c in rib_pixels()}, 'rib', edge=True)
    return fn


def bats(pts):
    """The new bone bats (tools/king2/bats.py) bursting out of his neck: (x, y, frame) = where the bat's skull is."""
    import bats as BT
    def fn(f, gl):
        for p in pts:
            x, y = p[0], p[1]; n = p[2] if len(p) > 2 else 'up'; im = BT.bat(n); px = im.load()
            for j in range(im.height):
                for i in range(im.width):
                    c = px[i, j]
                    if c[3] == 0: continue
                    q = (C + x + i - BT.OX, y + j - BT.OY)
                    gl[q] = '#%02x%02x%02x' % c[:3] if c[3] == 255 else ('#%02x%02x%02x' % c[:3], c[3] / 255)
    return fn


# ============================================================ the moves
IDLE_B = [(0, 0, 0), (0, 1, 0), (1, 2, 1), (1, 1, 1), (1, 0, 2), (0, 0, 2), (0, 3, 3), (0, 0, 3)]   # (sink, eye glow, cape beat)


def idle():
    fr = []
    for i, (d, g, b) in enumerate(IDLE_B):
        fr.append(king(dy=d, g=g, beat=b, sway=(0, 0, 0, 1, 1, 0, 0, -1)[i] // 1, sarm=[(-8, 27 + d), (-12, 29 + d), (-14, 30)],
                       farm=[(8, 27 + d), (10, 31 + d), (8, 34 + d)]))
    return fr, [520, 260, 300, 420, 320, 260, 140, 300]


def walk():
    fr = []; P = [(dict(legs={-1: {'lift': 3, 'kx': -1, 'fx': 1}}), 0, 2), (dict(), 1, 0), (dict(legs={1: {'lift': 3, 'kx': 1, 'fx': -1}}), 0, -2), (dict(), 1, 0)]
    for i, (L, d, s) in enumerate(P):
        fr.append(king(dy=d, sway=s, beat=i, g=i % 2, **L, sarm=[(-8, 27 + d), (-11, 30 + d), (-13, 31 + d)], blade=((-14, 31 + d), 258, 15),
                       farm=[(8, 27 + d), (10 - s, 31 + d), (8 - s, 34 + d)]))
    return fr, [210, 190, 210, 190]


def grip(hand, deg, t=-2):
    """A point down the grip from the hand (toward the pommel): where his second hand goes."""
    dx, dy = math.cos(math.radians(deg)), -math.sin(math.radians(deg)); m = max(abs(dx), abs(dy))
    return (round(hand[0] + dx / m * t), round(hand[1] + dy / m * t))


# the swing: (right hand, blade angle, blade length, right elbow, left elbow, dy, bx, hdy, glow, sway)
SWING = [
    None,
    ((-13, 22), 135, 16, (-12, 26), (1, 30), 0, 0, 0, 1, 0),             # pull it up out of the floor, both hands on
    ((-7, 7), 120, 16, (-11, 17), (10, 13), -1, 1, -1, 1, -1),          # up over his right shoulder, arms framing his head
    ((-3, 5), 96, 16, (-10, 15), (10, 12), -2, 1, -1, 2, -1),           # the held telegraph: high, leaning back
    ((12, 28), 15, 16, (2, 30), (12, 32), 1, 0, 0, 1, 1),               # smear
    ((8, 35), 322, 13, (1, 33), (11, 33), 2, 1, 1, 2, 2),               # impact
    ((8, 33), 330, 14, (1, 31), (11, 31), 1, 1, 0, 1, 1),               # rebound
    ((-12, 32), 282, 14, (-11, 30), (0, 31), 0, 0, 0, 0, 0),            # recover
]


def attack(headless=False):
    """rest, pull up, over the shoulder, the held telegraph, smear, impact (held), rebound, recover. With his head on it's
    two-handed (owner, Dec 23: the free arm got lost when it went up); headless the other hand holds his skull up."""
    FX = {3: (spark([(-3, -11), (-4, -10), (-2, -10)]),), 4: (lambda f, gl: smear(gl, C - 4, 28, 12, 22, 20, 115),),
          5: (dust([(19, 45), (20, 44), (22, 45), (17, 44), (23, 44), (21, 43), (16, 45)]), spark([(18, 43), (22, 42)], '#d4d8e2')),
          6: (dust([(21, 44), (23, 43), (18, 44)]),)}
    out = []
    for i, S in enumerate(SWING):
        if S is None:
            p = dict()
        else:
            hand, deg, n, re, le, dy, bx, hdy, g, sw = S
            if headless and i in (4, 5, 6):                       # one hand: the blade comes across shorter
                hand = (hand[0] - 3, hand[1]) if i == 4 else hand
            p = dict(dy=dy, bx=bx, hdy=hdy, g=g, sway=sw, sarm=[(-8 + bx, 27 + dy), re, hand], blade=((hand[0] - 1, hand[1]), deg, n),
                     farm=[(8 + bx, 27 + dy), le, grip(hand, deg)], farm_late=True, fx=FX.get(i, ()))
        if headless:
            dy = p.get('dy', 0); bx = p.get('bx', 0); sk = (5 + bx, 1 + dy)
            p.pop('hdy', None)
            p.update(head='off', skull=sk, farm=[(9 + bx, 26 + dy), (13 + bx, 20 + dy), (11 + bx, 14 + dy)], farm_late=True,
                     fx=(held_hand(sk),) + tuple(p.get('fx', ()))); p['g'] = max(p.get('g', 0), 1)
        out.append(king(**p))
    return out, [420, 130, 150, 560, 60, 320, 90, 170]


def throw():
    poses = [
        dict(),
        dict(farm=[(8, 27), (4, 31), (-3, 29)], farm_late=True, ribglow=.25, g=1),
        dict(farm=[(8, 27), (11, 30), (11, 28)], farm_late=True, rib_out=True, g=2, fx=(rib_in_hand(11, 28), spark([(-4, 28), (-2, 30), (-5, 30)]))),
        dict(dy=-1, rib_out=True, g=2, farm=[(8, 26), (11, 19), (9, 13)], farm_late=True, sway=-1, fx=(rib_in_hand(8, 13, True),)),
        dict(dy=-1, rib_out=True, g=3, farm=[(8, 26), (11, 19), (9, 13)], farm_late=True, sway=-1, fx=(rib_in_hand(8, 13, True),)),
        dict(dy=1, rib_out=True, g=1, farm=[(8, 28), (11, 31), (8, 36)], sway=1, fx=(lambda f, gl: smear(gl, C + 9, 26, 8, 13, -70, 80),)),
        dict(rib_out=True, ribglow=.3, g=0),
    ]
    return [king(**p) for p in poses], [400, 260, 180, 380, 380, 70, 420]


def headoff():
    sk0 = None; out = []
    poses = [
        dict(),
        dict(farm=[(8, 27), (12, 24), (7, 19)], farm_late=True, g=1),
        dict(bx=-1, farm=[(7, 27), (11, 24), (6, 19)], farm_late=True, ribglow=.35, g=2, sarm=[(-9, 27), (-12, 29), (-14, 30)]),
        dict(bx=1, farm=[(9, 27), (13, 24), (8, 19)], farm_late=True, ribglow=.55, g=1, sarm=[(-7, 27), (-12, 29), (-14, 30)]),
        dict(head='off', skull=(-5, 11), farm=[(8, 26), (12, 22), (8, 16)], farm_late=True, neck=1., g=2, fx=(spark([(0, 20), (-1, 19), (1, 18)], '#d8c4ff'),)),
        dict(head='off', skull=(3, -4), farm=[(8, 26), (11, 18), (9, 9)], farm_late=True, neck=1., g=3, dy=-1,
             fx=(bats([(-9, 15, 'up'), (-1, 13, 'down'), (10, 17, 'flat')]),)),
        dict(head='off', skull=(5, 1), farm=[(9, 26), (13, 20), (11, 14)], neck=.9, g=1, fx=(held_hand((5, 1)), bats([(-13, 10, 'mid'), (-3, 4, 'flat'), (20, 16, 'up')]))),
    ]
    for p in poses: out.append(king(**p))
    return out, [300, 220, 110, 110, 140, 260, 340]


def headless_idle():
    out = []
    for i, (d, g, n) in enumerate(((0, 1, .8), (0, 2, 1.), (1, 1, .7), (1, 3, .9))):
        sk = (5, 1 + d)
        out.append(king(head='off', skull=sk, dy=d, g=g, neck=n, beat=i, farm=[(9, 26 + d), (13, 20 + d), (11, 14 + d)],
                        sarm=[(-8, 27 + d), (-12, 29 + d), (-14, 30)], fx=(held_hand(sk),)))
    return out, [320, 260, 320, 260]


def death():
    """Held skull, stagger, knees go (the skull slips, whole), collapse, the skull lands whole, cracks, crumbles to dust with
    its light going out, and only then the crown drops, hits the floor, bounces, settles, glints (owner, Dec 23)."""
    out = []; sk = (5, 1)
    out.append(king(head='off', skull=sk, g=1, farm=[(9, 26), (13, 20), (11, 14)], fx=(held_hand(sk),)))
    out.append(king(head='off', skull=(6, 4), dy=-1, bx=-1, g=1, neck=.5, farm=[(8, 26), (12, 22), (11, 18)], sway=-1,
                    sarm=[(-9, 26), (-12, 29), (-14, 30)], fx=(held_hand((6, 4)),)))
    out.append(king(head='off', skull=(12, 20), dy=4, g=1, neck=.3, farm=[(8, 30), (11, 34), (10, 37)], sway=1,
                    sarm=[(-8, 31), (-11, 35), (-11, 39)], blade=None))                  # his hand has let go: the sword is sword_fall's now
    SX = C + 12                                                   # where the skull comes to rest, right of the heap
    out.append(heap(0, skull=('fall', SX - 1, 26)))
    out.append(heap(1, skull=('whole', SX, GY - 12, 2)))
    out.append(heap(2, skull=('whole', SX, GY - 12, 2)))
    out.append(heap(2, skull=('crack', SX, GY - 12, 0)))
    out.append(heap(2, skull=('crumble', SX, 1)))
    out.append(heap(2, skull=('crumble', SX, 3)))
    out.append(heap(2, skull=('crumble', SX, 6, -4, 'fall')))    # dust; the crown falling
    out.append(heap(2, skull=('crumble', SX, 6, 0, 'hit')))
    out.append(heap(2, skull=('crumble', SX, 6, -2)))            # the bounce
    out.append(heap(2, skull=('crumble', SX, 6, 0, 'glint')))
    return out, [300, 260, 200, 170, 200, 260, 240, 150, 150, 100, 90, 90, 1500]


SWORD_HIT = 5                           # sword_fall's picture where it hits the floor (the clank)


def sword_fall():
    """His sword once he lets go (owner, Dec 24: "make sure that the sword shows more in the death animation"), its own pictures
    laid over the body's: it stays standing on its point while he drops, rocks toward him, tips away to the left, hits, bounces
    and lies flat in front of the cape with nothing over it. Same length, nicks and colours as in his hand. Runs from the
    moment his hand opens (the end of the deaths' second picture)."""
    # hand x (from his middle), hand y, angle hand -> tip, blade length, guard, shadow (left, right, row) once it leaves the upright
    S = [(-15, 30, 270, 16, 11, None), (-14, 30, 264, 16, 11, None), (-18, 31, 286, 16, 11, None), (-24, 36, 312, 12, 9, (-30, -13, 49)),
         (-30, 44, 340, 15, 9, (-35, -15, 52)), (-32, 53, 8, 16, 9, None), (-33, 49, 352, 16, 9, (-37, -17, 54)), (-33, 53, 8, 16, 9, None),
         (-34, 52, 4, 16, 9, (-38, -18, 55)), (-34, 53, 8, 16, 9, None)]
    out = []
    for x, y, deg, n, guard, sh in S:
        f = Fig(W2 + 8, H2 + 12, TOP2); blade(f, (C + 4 + x, y), deg, n, guard=guard, wide=4); f.outline(); gl = {}
        if sh: gl = {(C + 4 + q, sh[2] + r): ('#000000', .4) for q in range(sh[0] + 1, sh[1]) for r in (0, 1) if (C + 4 + q, sh[2] + r) not in f.c}
        out.append(f.img(gl))
    return out, [200, 140, 130, 80, 60, 60, 90, 60, 60, 1500]


def death_on():
    """Killed with his head still on: he staggers, his knees buckle and the head slips off his neck, whole; from there it's
    the same death (heap, crack, dust, then the crown)."""
    fr, ms = death()
    a = king(dy=-1, bx=-1, hdx=-1, hdy=-1, g=1, sway=-1, sarm=[(-9, 26), (-12, 29), (-14, 30)], farm=[(8, 26), (12, 28), (13, 23)], farm_late=True)
    b = king(dy=1, bx=1, hdx=1, hdy=1, g=2, sway=1, ribglow=.3, sarm=[(-7, 28), (-12, 30), (-14, 31)], farm=[(9, 28), (12, 31), (11, 35)])
    c = king(head='off', skull=(4, 14), dy=4, g=1, neck=.3, farm=[(8, 30), (11, 34), (10, 37)], sway=1,
             sarm=[(-8, 31), (-11, 35), (-11, 39)], blade=None)
    return [a, b, c] + fr[3:], [220, 220, 200] + ms[3:]


def heap(k, skull=None):
    """He falls apart under gravity (owner, Dec 23: "just a cape and bones ... make it look natural").
    0: knees gone, the pelvis drops, the ribcage folds forward onto it and breaks, the arms fall with the shoulders; the cape
       still half up round him. 1: the cape settling over the pile, a few bones sliding out. 2: settled: a flat pooled cape,
       loose bones lying flat and angled on it and poking out from under its edges, no figure left."""
    f = Fig(W2, H2, TOP2); gl = {}
    under = [((-15, 45), (-10, 44)), ((11, 45), (16, 46)), ((-4, 46), (0, 45))]          # bones the cape settles over: only their ends show
    if k >= 1:
        for a2, b2 in under: bonebit(f, (C + a2[0], a2[1]), (C + b2[0], b2[1]))
    top = (34, 38, 41)[k]; wide = (14, 16, 18)[k]
    pool = poly([(C - 9 + k, top), (C + 8 - k, top), (C + wide - 3, top + 3), (C + wide, GY + 1), (C - wide - 1, GY + 1), (C - wide + 2, top + 3)])
    pool = hem(pool, GY, 5 + k)
    f.draw(folds(pool, CRIM, 4, 1 + k), 'pool', edge=k >= 1)
    if k == 0:
        f.draw(shade(poly([(C - 4, 37), (C + 4, 37), (C + 7, GY + 1), (C - 6, GY + 1)]) & pool, LINE, mode='v'), 'lin')
        # the cage folded forward onto the pelvis and splitting: rib bars at angles, the spine bent
        pel = poly([(C - 4, 38), (C + 4, 38), (C + 3, 40), (C - 3, 40)]); f.draw(shade(pel, BONE), 'pelvis', edge=True)
        for a2, b2 in (((-5, 36), (-1, 35)), ((1, 35), (5, 36)), ((-6, 34), (-2, 33)), ((2, 33), (6, 35)), ((-4, 38), (-1, 39))):
            bonebit(f, (C + a2[0], a2[1]), (C + b2[0], b2[1]), 'rib')
        f.draw({(C, 34): BONE[1], (C + 1, 36): BONE[1], (C, 32): BONE[2]}, 'spine', edge=True)
        cp = shade(ell(C, 32, 6, 1.5), FUR); cp[(C - 3, 32)] = K; f.draw(cp, 'collar', edge=True)              # the ermine sliding down with the shoulders
        bonebit(f, (C - 9, 33), (C - 11, 39)); bonebit(f, (C + 8, 33), (C + 11, 38))                         # the arms dropping with the shoulders
        bonebit(f, (C - 3, 41), (C - 8, 44)); bonebit(f, (C + 3, 41), (C + 8, 44))                           # thighs folded under
    else:
        on = [((-7, 42), (-3, 41)), ((2, 43), (5, 42)), ((-2, 44), (1, 45)), ((6, 41), (9, 43)), ((-10, 43), (-8, 45))]   # ribs, every one at its own angle
        if k == 2: on += [((-13, 44), (-9, 42))]
        for a2, b2 in on[:4 if k == 1 else 6]: bonebit(f, (C + a2[0], a2[1]), (C + b2[0], b2[1]), 'rib')
        bonebit(f, (C + 4, 45), (C + 11, 43))                                                                # a long arm bone, flat and angled
        if k == 2: bonebit(f, (C - 7, 46), (C - 1, 46))                                                       # a thigh bone out from under the hem
        pel = poly([(C - 3, 40 + k), (C + 3, 40 + k), (C + 2, 42 + k), (C - 2, 42 + k)]); pp = shade(pel, BONE); pp[(C, 41 + k)] = BONE[0]
        f.draw(pp, 'pelvis', edge=True)
        f.draw(shade(ell(C - 6, 40.5 + k * .5, 3, 1), FUR), 'ermine', edge=True)                              # a scrap of ermine
        f.draw({(C - 1, 46): BONE[1], (C + 9, 46): BONE[0]}, 'bits')                                         # loose vertebrae on the floor
    if skull: _skull(f, gl, *skull)
    f.outline()
    return f.img(gl)


def _skull(f, gl, kind, x0, a=0, b=0, extra=None):
    """The fallen skull, always whole until it crumbles; the crown sits on it (never through it) and falls only after."""
    if kind == 'fall': stamp_skull(f, x0, a, 1, gl); return
    if kind in ('whole', 'crack'):
        y0 = a; f.stamp(HEAD_A, x0, y0, HP, 'skull', edge=True)
        ex = [(x0 + p, y0 + q) for p, q in EYES_A]
        if kind == 'whole': gl.update(glow_eyes(f, ex, b))
        else:
            gl.update({e: ('#6a4aa8', .8) for e in ex})
            f.draw({(x0 + 5, y0 + 6): K, (x0 + 6, y0 + 7): K, (x0 + 6, y0 + 8): K, (x0 + 7, y0 + 9): K, (x0 + 9, y0 + 6): K, (x0 + 9, y0 + 7): K}, 'crack')
        return
    lvl, cdy = a, b                                            # crumble: lvl rows of the skull gone to dust, crown cdy px off its rest
    rows = SKULL; top = GY - len(rows) + 1                     # skull rows sit on the floor
    for j, r in enumerate(rows):
        if j < lvl: continue
        for i, ch in enumerate(r):
            if ch in '. ': continue
            if lvl and j < lvl + 2 and (i * 3 + j) % 4 == 0: continue          # crumbling edge
            f.draw({(x0 + i, top + j + lvl // 2): HP[ch] if ch not in 'pV' else '#2a2228'}, 'skull')
    dust = ell(x0 + 6, GY - .5, 3 + lvl, .8 + lvl * .25)
    f.draw({q: (BONE[1] if (q[0] + q[1]) % 3 else BONE[0]) for q in dust if q[1] <= GY}, 'dust')
    if lvl < 3: gl.update({(x0 + p, top + q - 6 + lvl // 2): ('#6a4aa8', .5) for p, q in EYES_A})
    surf = min([y for (x, y) in f.c if x0 + 3 <= x <= x0 + 9 and f.part.get((x, y)) in ('skull', 'dust')] or [GY])
    crown = CROWN if extra != 'hit' else tilt(CROWN)
    cy = surf - len(CROWN) + cdy
    if extra in ('hit', 'glint', 'fall') or lvl >= 6: cy = GY - len(crown) + 1 + cdy       # on the floor itself once the skull is dust
    cx = x0 if lvl < 6 else x0 - 1
    f.stamp(crown, cx, cy, HP, 'crown', edge=True)
    if extra == 'hit': gl.update({(cx - 1, GY): ('#8c8272', .6), (cx + 13, GY): ('#8c8272', .6), (cx + 14, GY - 1): ('#8c8272', .4)})
    if extra == 'glint': gl.update({(cx + 3, cy + 1): '#f4ecff', (cx + 3, cy): ('#f4ecff', .6), (cx + 2, cy + 1): ('#f4ecff', .5), (cx + 4, cy + 1): ('#f4ecff', .5), (cx + 3, cy + 2): ('#f4ecff', .5)})


def tilt(rows):
    """The crown lying tipped on the heap: each column dropped a little toward the right."""
    w = len(rows[0]); out = [['.'] * w for _ in range(len(rows) + 2)]
    for y, r in enumerate(rows):
        for x, c in enumerate(r):
            if c != '.': out[y + x * 2 // w][x] = c
    return [''.join(r) for r in out]


MOVES = {'idle': idle, 'walk': walk, 'attack': attack, 'throw': throw, 'headoff': headoff, 'headless_idle': headless_idle,
         'headless_attack': lambda: attack(True), 'death': death, 'death_on': death_on}


# ============================================================ output
def framed(frames, k=6):
    bb = [f.getbbox() for f in frames]; x0 = min(b[0] for b in bb) - 2; y0 = min(b[1] for b in bb) - 2; x1 = max(b[2] for b in bb) + 2
    y1 = GY + TOP2 + 3; out = []
    for f in frames:
        b = Image.new('RGBA', f.size, BG + (255,)); shadow(b, C, GY + TOP2, 11); b.alpha_composite(f)
        out.append(b.crop((x0, y0, x1, y1)).convert('RGB').resize(((x1 - x0) * k, (y1 - y0) * k), Image.NEAREST))
    return out


def save_gif(path, frames, ms):
    strip = Image.new('RGB', (frames[0].width, frames[0].height * len(frames)))
    for i, o in enumerate(frames): strip.paste(o, (0, i * o.height))
    P = strip.quantize(255, dither=Image.Dither.NONE); q = [o.quantize(palette=P, dither=Image.Dither.NONE) for o in frames]
    q[0].save(path, save_all=True, append_images=q[1:], duration=ms, loop=0, disposal=1)


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True); rows = []
    for name in (sys.argv[1:] or MOVES):
        fr, ms = MOVES[name](); assert len(fr) == len(ms), name
        big = framed(fr); save_gif('%s/%s.gif' % (OUT, name), big, ms); rows.append((name, big, ms)); print(name, len(fr), 'frames', sum(ms), 'ms')
    if not sys.argv[1:]:
        k = 6; Wd = sum(max(b.width for b in r[1]) for r in rows[:1]); cw = max(b.width for r in rows for b in r[1]); ch = max(b.height for r in rows for b in r[1])
        n = max(len(r[1]) for r in rows); sheet = Image.new('RGB', (n * (cw + 12) + 12, len(rows) * (ch + 40) + 10), BG); d = ImageDraw.Draw(sheet)
        for j, (name, big, ms) in enumerate(rows):
            y = j * (ch + 40) + 24; d.text((12, y - 18), name, fill=(220, 220, 230))
            for i, (b, t) in enumerate(zip(big, ms)):
                x = 12 + i * (cw + 12); sheet.paste(b, (x, y)); d.text((x + 4, y + 4), '%d  %dms' % (i + 1, t), fill=(200, 200, 210))
        sheet.save(OUT + '/moves.png')
