"""The Boar boss's plain swing (a tusk gore, 8 directions) and his death (side-on, one each way). Card BOAR1's gaps,
Dec 23. Built from the approved model sheet (tools/dir_boarboss.py, look 'a3'); nothing about his look changes.

THE GORE (GORE = {dir: [6 frames]}): his big tusk is on his RIGHT, so he drops his head, turns it away and hooks it UP and
to his right. The whole body goes with it, never the head alone:
  0 dip     head drops, weight starts back over the haunches
  1 coil    head lowest and turned, body furthest back on planted hooves (the tell, held until the hit)
  2 swipe   he throws his weight forward, a fore hoof steps, the tusk is on its way up
  3 hook    head thrown up, shoulders up after it: the hit
  4 follow  the head past its top, the body still forward
  5 settle  head coming down, weight back to the middle
THE DEATH (DEATH = {'e'|'w': [frames]}, DEATH_MS): rocked by the blow, the forelegs buckle, the chest hits (dust), the rump
follows, he tips over toward you onto his side (spikes along
the near edge, legs stiff behind him), one last breath, still. The game then fades him.

HOW IT'S DRAWN
1. The head turns as ONE piece (head, snout, tusk, eye, brow, ear): every view keeps what was painted under each pixel, the
   head is lifted off, turned in whole-pixel steps (three slides, so no pixel is lost or blended) round the neck, and put
   back in its own drawing order. The body is then slid / tipped over planted legs that are re-hung from the moved joints.
2. Side views use boar_boss_looks.boar, the others dir_boarboss's own views with dir_boarboss_charge's hooks.
3. From behind his head is hidden while he stands; thrown up it shows past his shoulder, so N / NE / NW get the back of the
   head and the tusk drawn BEHIND the body for the swipe, hook and follow.
4. Lying down is its own drawing (lying()): the standing body measured off and laid flat (same 30 px length, its 22 px depth
   seen from above as 16), same colours, scars, spikes, tusk and tail. Legs drawn toward you always read as standing or
   running, so he falls TOWARD you: the back and spikes on the near edge, the legs poking out behind.
python3 tools/dir_boarboss_gore.py            -> /tmp/boargore/*.png contact sheets
python3 tools/dir_boarboss_gore.py --export   -> js/data/boarboss_gore8.js (same patch format as boarboss8.js)
"""
import json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import boar_boss_looks as B
import dir_boarboss as D
import dir_boarboss_charge as C
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TMP = '/tmp/boargore'
G = D.GROUND
HEAD = C.HEAD
PAL = C.PAL


def turn(s, group, deg, cx, cy, dx=0, dy=0):
    """Turn the group's pixels `deg` degrees (+ = the right-hand end goes up) round (cx, cy) by three whole-pixel slides,
    then move it (dx, dy). Each keeps its drawing order, and what was under it comes back."""
    a = math.radians(deg); t = math.tan(a / 2); sn = math.sin(a)
    r = lambda v: int(math.floor(v + 0.5))
    def fn(x, y):
        X, Y = x - cx, y - cy
        X = X + r(t * Y); Y = Y - r(sn * X); X = X + r(t * Y)
        return cx + X + dx - x, cy + Y + dy - y
    C._move(s, group, fn)


def behind(s, pts):
    for x, y, c, r in pts: C._put(s, x, y, c, r, seq=-1)


def backhead(deg, ax, ay, tusk):
    """His thrown-up head from behind (N / NE / NW), drawn behind the shoulders: neck at (ax, ay), turned `deg` up.
    tusk 'near' = the big one on this side of the snout, 'far' = its tip past the other side. -> [(x, y, colour, region)]"""
    s = D.Spr()
    if tusk == 'far':
        for q in ((12, -1), (13, -1), (13, -2), (14, -2), (14, -3), (15, -3), (15, -4), (15, -5), (14, -5), (15, -6), (14, -6), (14, -7), (13, -7), (13, -8)): s.put(q[0], q[1], 'W', 'tusk')
    s.fill(D.poly([(-6, -6), (4, -6), (9, -3), (14, 0), (14, 6), (9, 7), (-6, 9)]), 'a', 'head')
    D.shade(s, ('head',))
    for (x, y), r in list(s.reg.items()):
        if r == 'head' and x >= 9: s.put(x, y, {'A': 'u', 'a': 'U', 'd': 'h', 'D': 'D'}[s.px[(x, y)]], 'head')
    for y in range(0, 6): s.put(13, y, 'P', 'snout'); s.put(14, y, 'P' if y in (0, 5) else 'p', 'snout')
    for q in ((1, -7), (2, -7), (3, -7), (1, -8), (2, -8), (1, -9), (0, -9)): s.put(q[0], q[1], 'a', 'ear')
    s.put(2, -7, 'P', 'ear')
    if tusk == 'near':
        for q in ((10, 6), (11, 6), (12, 6), (12, 5), (13, 5), (14, 4), (14, 3), (15, 2), (15, 1), (15, 0), (15, -1), (14, -2),
                  (14, -3), (13, -4)): s.put(q[0], q[1], 'w', 'tusk')
        for q in ((11, 7), (12, 7), (13, 6), (14, 5), (15, 3), (16, 1)): s.put(q[0], q[1], 'W', 'tusk')
    a = math.radians(deg); t = math.tan(a / 2); sn = math.sin(a); r = lambda v: int(math.floor(v + 0.5)); out = {}
    for (x, y), c in s.px.items():
        X = x + r(t * y); Y = y - r(sn * X); X = X + r(t * Y); out[(ax + X, ay + Y)] = (c, s.reg[(x, y)])
    return [(x, y, c, g) for (x, y), (c, g) in out.items()]


# ---- side views ---------------------------------------------------------------------------------------------------
def side(p, flank='R'):
    """p: hr / hdx / hdy = the head's turn and slide; sway (+ = forward), bob, tilt (+ = front up, about x 26), legs."""
    ST = C.ST; ST.update(view='e', pose=p, seq=0)
    keep_put, keep_out, keep_tail = B.Spr.put, B.Spr.outline, B.draw_tail
    box = {}
    def put(s, x, y, c, r=None):
        if 0 <= x < B.W + 8 and -B.PAD <= y < B.H: C._put(s, x, y, c, r)
    def out(s):
        turn(s, HEAD, p.get('hr', 0), 38, 17, p.get('hdx', 0), p.get('hdy', 0)); box['s'] = s
    B.Spr.put, B.Spr.outline = put, out
    try: B.boar(D.LOOK, {'flank': flank, 'ear': p.get('ear', 0), 'tail': p.get('tail', 0)})
    finally: B.Spr.put, B.Spr.outline = keep_put, keep_out
    b = box['s']
    tilt, sway, bob = p.get('tilt', 0), p.get('sway', 0), p.get('bob', 0)
    sh = lambda x: round(-(x - 26) * tilt)
    t = D.Spr(); lg = p.get('legs', {})
    def hang(name):
        (jx, jy), (hx, hy), w0, w1, near = C.LEGS[name]
        dx, lift = lg.get(name, (0, 0))
        B.leg(t, (jx + sway, jy + bob + sh(jx)), (hx + dx, hy - lift), w0, w1, near)
    hang('ff'); hang('fb')
    for (x, y), h in b.hist.items():
        top = [e for e in h if e[2] not in ('leg', 'hoof')]
        if top: t.put(x + sway, y + bob + sh(x), 'E' if p.get('dim') and top[-1][1] == 'e' else top[-1][1], top[-1][2])
    hang('nf'); hang('nb')
    t.outline()
    for x, y, c in p.get('fx', ()):
        if (x, y) not in t.px: t.px[(x, y)] = c
    return t


L4 = lambda nf, ff, nb, fb: {'nf': nf, 'ff': ff, 'nb': nb, 'fb': fb}
Z = (0, 0)
SIDE = [
    dict(hr=-6, hdx=-1, hdy=1, sway=-1, tilt=-0.03, ear=1, legs=L4(Z, Z, Z, Z)),
    dict(hr=-10, hdx=-2, hdy=1, sway=-3, tilt=-0.05, ear=1, legs=L4(Z, Z, (-1, 0), (-1, 0))),
    dict(hr=8, hdx=0, hdy=1, sway=1, tilt=0, ear=1, tail=1, legs=L4((3, 1), Z, (-1, 0), (-1, 0))),
    dict(hr=32, hdx=1, hdy=-1, sway=3, tilt=0.07, ear=1, tail=1, legs=L4((4, 0), (1, 0), (-1, 0), (-1, 0))),
    dict(hr=24, hdx=0, hdy=0, sway=3, tilt=0.05, ear=1, legs=L4((4, 0), (1, 0), (-1, 0), (-1, 0))),
    dict(hr=8, hdx=0, hdy=0, sway=1, tilt=0.02, legs=L4((2, 0), Z, Z, Z)),
]

# ---- the death (side-on) -----------------------------------------------------------------------------------------
def slab(s, x0, y0, x1, y1, near):
    """A limp leg on the floor from its joint (x0, y0) to the hoof (x1, y1), 4 px thick at the joint, 3 at the hoof."""
    n = max(1, abs(y1 - y0))
    for i in range(n + 1):
        f = i / n; x = round(x0 + (x1 - x0) * f); y = round(y0 + (y1 - y0) * f); hoof = i >= n - 1; w = 4 if f < 0.4 or hoof else 3
        for j in range(w):
            s.put(x + j, y, ('h' if near else 'D') if hoof else (('A', 'a', 'd', 'd')[j] if near else 'D'), 'hoof' if hoof else 'leg')


BELLY = dict(   # k 0: down on his belly, seen from the side
    body=[(8, 23), (11, 19), (17, 16), (23, 13), (28, 11), (32, 10), (36, 11), (39, 14), (41, 23), (38, 31), (28, 31), (17, 31), (11, 30), (8, 27)],
    head=[(35, 12), (40, 12), (46, 17), (52, 22), (55, 24), (55, 30), (51, 31), (45, 31), (38, 30)])
SAG = dict(     # the weight lands: belly spread a pixel wider, back a row lower, chin on the floor
    body=[(7, 24), (10, 20), (16, 17), (23, 14), (28, 12), (32, 11), (36, 12), (39, 15), (42, 24), (40, 31), (28, 32), (17, 32), (10, 31), (7, 28)],
    head=[(35, 14), (40, 14), (46, 19), (52, 24), (55, 26), (55, 32), (51, 32), (45, 32), (38, 31)])
ROLL = dict(    # half way: he tips toward you, the back coming over
    body=[(8, 21), (11, 17), (17, 14), (24, 13), (30, 13), (36, 14), (40, 17), (42, 24), (40, 30), (34, 32), (25, 32), (16, 31), (10, 29), (7, 25)],
    head=[(36, 15), (42, 15), (48, 18), (54, 21), (57, 23), (57, 30), (52, 32), (45, 32), (38, 31)])
FLAT = dict(    # on his side: belly and legs away from you, the spine and its spikes along the near edge
    body=[(7, 20), (11, 17), (17, 16), (24, 17), (30, 17), (36, 16), (40, 18), (42, 23), (41, 29), (36, 32), (27, 33), (17, 32), (10, 29), (7, 25)],
    head=[(37, 18), (43, 18), (49, 20), (54, 21), (57, 22), (57, 28), (53, 30), (47, 32), (40, 32)])


def lying(shape, up='L', breath=0, shut=False, fx=(), wag=0):
    """Down on the floor. shape: BELLY / ROLL / FLAT; up: the flank you see ('R' = claw scars and the big tusk; tipping toward
    you turns the OTHER flank up). breath 1 = the ribs lift a row."""
    s = D.Spr(); flat, roll = shape is FLAT, shape is ROLL
    body = [(x, y - (breath if 14 <= x <= 37 and y < 19 else 0)) for x, y in shape['body']]
    big = lambda: None
    if flat:   # the four legs, stiff, pointing away from you past his belly
        slab(s, 19, 19, 23, 11, False); slab(s, 38, 18, 43, 11, False)
        slab(s, 12, 19, 15, 10, True); slab(s, 32, 19, 36, 9, True)
    if roll: slab(s, 13, 17, 14, 12, True); slab(s, 33, 17, 35, 11, True)
    if flat and up == 'L':     # the big tusk lies under his cheek, its curl past the snout on the floor
        for q in ((50, 31), (51, 32), (52, 33), (53, 33), (54, 33), (55, 33), (56, 32), (57, 32), (58, 31), (59, 30), (59, 29), (60, 28), (60, 27)):
            s.put(q[0], q[1], 'w', 'tusk')
        for q in ((51, 33), (52, 34), (53, 34), (54, 34), (57, 33), (58, 32), (60, 29)): s.put(q[0], q[1], 'W', 'tusk')
    s.fill(D.poly(body), 'a', 'body'); s.fill(D.poly(shape['head']), 'a', 'head')
    pts = {p for p, r in s.reg.items() if r in ('body', 'head')}
    for (x, y) in pts:                                     # lit along the top, dark along the floor
        up2 = (x, y - 1) in pts and (x, y - 2) in pts; dn, dn2, dn4 = ((x, y + i) in pts for i in (1, 2, 4))
        s.put(x, y, 'A' if not up2 or (x - 1, y) not in pts else 'D' if not dn else 'd' if not dn2 or (flat and not dn4) else 'a', s.reg[(x, y)])
    top = lambda x: min(y for (xx, y), r in s.reg.items() if xx == x and r in ('body', 'head'))
    bot = lambda x: max(y for (xx, y), r in s.reg.items() if xx == x and r in ('body', 'head'))
    for x in range(24, 37):                                # the lit shoulder
        for j in (2, 3):
            if s.px.get((x, top(x) + j)) == 'a': s.put(x, top(x) + j, 'H', 'body')
    for (x, y) in ((27, 3), (26, 4), (26, 5), (26, 6), (27, 7), (27, 8), (28, 9), (29, 10), (13, 4), (14, 5), (15, 6), (16, 7), (17, 8), (17, 9)):
        q = (x, top(x) + y)                                # shoulder and haunch creases
        if s.reg.get(q) == 'body' and s.px[q] != 'D': s.put(q[0], q[1], 'd', 'body')
    for y in range(top(38) + 2, 30):
        if s.reg.get((38, y)) and s.px[(38, y)] in 'Aa': s.put(38, y, 'd', 'head')     # neck seam
    if up == 'R':
        for x0, y0 in ((28, 4), (31, 5), (34, 6)):
            for j in range(4): s.put(x0 + j // 2, top(x0) + y0 + j, 'S', 'body')
    else:
        for j in range(7): s.put(28 + j // 2, top(28) + 3 + j, 'S', 'body')
    sx = 57 if shape in (ROLL, FLAT) else 55; sy = min(y for (x, y), r in s.reg.items() if r == 'head' and x == sx - 1)
    for (x, y), r in list(s.reg.items()):
        if r == 'head' and x >= sx - 7: s.put(x, y, {'A': 'u', 'a': 'U', 'd': 'h', 'D': 'D'}.get(s.px[(x, y)], 'U'), 'head')
    for y in range(sy, sy + 6):
        s.put(sx - 1, y, 'P', 'snout'); s.put(sx, y, 'p', 'snout'); s.put(sx + 1, y, 'P' if y in (sy, sy + 5) else 'p', 'snout')
    s.put(sx + 1, sy + 2, 'D', 'snout'); s.put(sx + 1, sy + 3, 'D', 'snout')
    ex, ey = (45, 26) if flat else (45, 22) if roll else (43, 18) if shape is BELLY else (43, 20)   # on his side the brow is toward you, so the eye sits low
    for j in range(-1, 3): s.put(ex + j, ey + (1 if flat else -1), 'D', 'brow')
    for j in (0, 1): s.put(ex + j, ey, 'D' if shut else 'E', 'eye')
    if flat:
        for q in ((39, 30), (40, 30), (41, 30), (39, 31), (40, 31), (38, 31), (38, 32), (37, 32), (39, 32), (37, 33)): s.put(q[0], q[1], 'a', 'ear')
        s.put(39, 31, 'P', 'ear')
    else:
        tx = 38 if not roll else 39; t0 = top(tx) + (3 if roll else 0)
        for q in ((tx, t0), (tx + 1, t0), (tx - 1, t0 - 1), (tx, t0 - 1), (tx - 2, t0 - 2), (tx - 1, t0 - 2), (tx - 3, t0 - 2)): s.put(q[0], q[1], 'a', 'ear')
        s.put(tx, t0 - 1, 'P', 'ear')
    if not flat and not roll:      # his near legs folded under him: the thigh tucked against the flank, the hoof out in front of it
        f0 = 31 if shape is BELLY else 32
        for y0, x0, x1, c in ((f0 - 5, 13, 17, 'd'), (f0 - 4, 12, 19, 'A'), (f0 - 3, 12, 20, 'a'), (f0 - 2, 13, 21, 'a'), (f0 - 1, 14, 21, 'd')):
            for x in range(x0, x1 + 1): s.put(x, y0, c if x not in (x0,) else 'd', 'leg')
        for x in range(18, 25): s.put(x, f0, 'a' if x < 22 else 'h', 'leg'); s.put(x, f0 + 1, 'd' if x < 22 else 'h', 'leg')
        for y0, x0, x1, c in ((f0 - 4, 32, 35, 'd'), (f0 - 3, 31, 37, 'A'), (f0 - 2, 31, 38, 'a'), (f0 - 1, 32, 39, 'd')):
            for x in range(x0, x1 + 1): s.put(x, y0, c if x != x0 else 'd', 'leg')
        for x in range(35, 45): s.put(x, f0, 'a' if x < 42 else 'h', 'leg'); s.put(x, f0 + 1, 'd' if x < 42 else 'h', 'leg')
    # crest + the five spikes: over the back (BELLY), coming at you (ROLL), along the floor toward you (FLAT)
    for x in range(20, 38):
        if flat:
            b0 = bot(x); s.put(x, b0, 'D', 'crest'); s.put(x, b0 - 1, 'd', 'crest'); s.put(x, b0 - 2, 'd', 'crest')
        elif roll:
            for j in (4, 5, 6): s.put(x, top(x) + j, 'd', 'crest')
        else:
            t0 = top(x); s.put(x, t0, 'd', 'body')
            if 24 <= x <= 36: s.put(x, t0 - 1, 'd', 'crest')
    for x0, L in ((21, 6), (25, 7), (29, 8), (33, 8), (37, 6)):
        if flat:
            r0 = bot(x0) - 1
            for q in (-1, 0, 1): s.put(x0 + q, r0, 'g' if q == 0 else 'G', 'thorn')
            for j in range(1, L - 1):
                s.put(x0 - j // 2, r0 + j, 'g', 'thorn')
                if j < L - 3: s.put(x0 - j // 2 + 1, r0 + j, 'G', 'thorn')
        elif roll:
            r0 = top(x0) + 5
            for j in range(4):
                s.put(x0 - j // 2, r0 + j - 1, 'g', 'thorn')
                if j < 3: s.put(x0 - j // 2 + 1, r0 + j - 1, 'G', 'thorn')
        else:
            r0 = min(y for (xx, y), r in s.reg.items() if xx == x0 and r in ('body', 'head', 'crest', 'ear')); D.spike(s, x0, r0, r0 - L, -1)
    # tusks (flat: they come out of the jaw, which is the far edge now)
    if flat:
        if up == 'R':
            for q in ((50, 21), (50, 20), (51, 19), (51, 18), (52, 17), (53, 16), (54, 16), (55, 16), (56, 16), (57, 17), (58, 18), (59, 19), (59, 20), (60, 21)):
                s.put(q[0], q[1], 'w', 'tusk')
            for q in ((51, 21), (51, 20), (52, 19), (52, 18), (53, 17), (54, 17), (57, 18), (58, 19)): s.put(q[0], q[1], 'W', 'tusk')
        else:
            for q in ((50, 21), (50, 20), (51, 20), (51, 19)): s.put(q[0], q[1], 'w', 'tusk')
            s.put(51, 21, 'W', 'tusk')
    else:
        bx, by = sx - 4, sy + 5
        if up == 'R':
            for dx, d in ((0, 0), (1, 0), (2, 0), (3, 0), (3, -1), (4, -1), (4, -2), (5, -2), (5, -3), (5, -4), (6, -4), (5, -5), (5, -6), (4, -7), (4, -8), (3, -8)):
                s.put(bx + dx, by + d, 'w', 'tusk')
            for dx, d in ((0, 1), (1, 1), (2, 1), (4, 0), (6, -3)): s.put(bx + dx, by + d, 'W', 'tusk')
        else:
            for dx, d in ((2, -2), (1, -1), (2, -1), (0, 0), (1, 0)): s.put(bx + dx, by + d, 'w', 'tusk')
            for dx, d in ((3, -2), (0, 1), (1, 1)): s.put(bx + dx, by + d, 'W', 'tusk')
            for dx, d in ((5, -9), (5, -8), (6, -7), (6, -6), (6, -5)):
                if (bx + dx, by + d) not in s.px: s.put(bx + dx, by + d, 'W', 'tusk')
    # tail: limp on the floor behind him, or still wagging (wag 1 = flicked up, 2 = half way; owner, Dec 24: "wiggle his tail as he dies a little bit more")
    TAIL = {0: ((0, 0, 'A'), (0, 1, 'd'), (-1, 1, 'A'), (-1, 2, 'd'), (-2, 2, 'A'), (-2, 3, 'd'), (-3, 3, 'b'), (-4, 3, 'b'), (-3, 4, 'B'), (-4, 4, 'b'), (-5, 4, 'b'), (-5, 5, 'B'), (-6, 5, 'b')),
            2: ((0, 0, 'A'), (0, 1, 'd'), (-1, 0, 'A'), (-1, 1, 'd'), (-2, 0, 'A'), (-2, 1, 'd'), (-3, 0, 'A'), (-3, 1, 'd'), (-4, 0, 'b'), (-4, 1, 'B'), (-5, 0, 'b'), (-5, 1, 'b'), (-6, 1, 'b')),
            1: ((0, 0, 'A'), (0, 1, 'd'), (-1, -1, 'A'), (-1, 0, 'd'), (-2, -2, 'A'), (-2, -1, 'd'), (-3, -3, 'A'), (-3, -2, 'd'), (-3, -4, 'b'), (-4, -4, 'b'), (-4, -5, 'b'), (-3, -5, 'B'), (-4, -6, 'b'), (-5, -5, 'b'))}
    for dx, d, c in TAIL[wag]: s.put(7 + dx, 23 + d, c, 'tail')
    s.outline()
    for x, y, c in fx:
        if (x, y) not in s.px: s.px[(x, y)] = c
    return s


cl = C.cloud
def death(fl):
    ot = 'L' if fl == 'R' else 'R'     # tipping toward you turns his other flank up
    S = lambda **p: side(p, fl)
    return [
        S(hr=16, hdx=-1, hdy=-1, sway=-2, tilt=0.07, dim=1, ear=1, legs=L4((-1, 0), Z, (2, 0), (2, 0))),
        S(hr=-4, sway=0, bob=2, tilt=-0.14, dim=1, ear=1, legs=L4((-4, 0), (-6, 0), Z, Z)),
        S(hr=14, hdy=-2, sway=2, bob=3, tilt=-0.2, dim=1, ear=1, legs=L4((-7, 0), (-9, 0), (1, 0), Z),
          fx=cl(44, G - 1, 2, 21) + cl(50, G - 1, 1, 22) + cl(26, G - 1, 1, 23)),
        lying(BELLY, fl, fx=cl(4, G - 1, 2, 24) + cl(49, G + 1, 2, 25, G + 2) + cl(61, G - 1, 1, 26)),
        lying(SAG, fl, fx=cl(1, G - 2, 2, 28) + cl(14, G + 4, 2, 29, G + 6) + cl(61, G - 1, 2, 30) + cl(43, G + 5, 2, 31, G + 6)),
        lying(BELLY, fl, fx=cl(-2, G - 4, 1, 32) + cl(64, G - 3, 1, 35) + cl(26, G + 6, 1, 33, G + 7)),
        lying(SAG, fl, wag=1), lying(SAG, fl, wag=2), lying(SAG, fl), lying(SAG, fl, wag=2),
        lying(SAG, fl, wag=1), lying(SAG, fl, wag=2), lying(SAG, fl), lying(SAG, fl, wag=2),
        lying(SAG, fl, wag=1, breath=1), lying(SAG, fl, wag=2, breath=1), lying(SAG, fl, breath=1),
        lying(SAG, fl, wag=2, fx=[(60, 28, 'X'), (61, 28, 'Q'), (62, 27, 'q'), (63, 28, 'Q'), (64, 26, 'q')]),
        lying(SAG, fl), lying(SAG, fl, shut=True),
    ]


DEATH_MS = [170, 140, 120, 90, 130, 100] + [80, 60, 80, 60] * 2 + [150, 110, 260, 180, 380, 500]   # owner, Dec 24: "just drop to its belly. That shouldn't flip."   # then the game holds him and fades
DEATH = {'e': death('R'), 'w': [f.mirror(C._AXL) for f in death('L')]}

# ---- the other six ------------------------------------------------------------------------------------------------
# hr turns the picture of the head: on the diagonals + = snout up; S: + = screen-right up (so - lifts his big tusk side).
DG, EN = C.DIAG, C.ENDS
VIEW = {
    'seR': ((31, 17), [
        dict(hr=-6, hdx=-1, hdy=1, sway=-1), dict(hr=-10, hdx=0, hdy=2, sway=-2, bob=0),
        dict(hr=8, hdx=0, hdy=1, sway=1, bob=1, legs=DG(2, 0, 0, 0)), dict(hr=30, hdx=0, hdy=0, sway=2, tilt=0.06, bob=1, legs=DG(3, 1, 0, 0)),
        dict(hr=22, hdx=0, hdy=0, sway=2, tilt=0.04, bob=1, legs=DG(3, 1, 0, 0)), dict(hr=8, sway=1, legs=DG(1, 0, 0, 0))]),
    'neR': ((36, 16), [
        dict(hr=-6, hdx=-1, hdy=2, sway=-1), dict(hr=-10, hdx=-1, hdy=3, sway=-2, bob=1),
        dict(back=(12, 36, 14), sway=1, legs=DG(1, 1, 0, 0)), dict(back=(38, 34, 11), sway=2, tilt=0.06, legs=DG(2, 1, 0, 0)),
        dict(back=(28, 35, 12), sway=2, tilt=0.04, legs=DG(2, 1, 0, 0)), dict(hr=6, hdx=1, sway=1, legs=DG(1, 0, 0, 0))]),
    's': ((24, 15), [
        dict(hr=8, hdx=1, hdy=1), dict(hr=16, hdx=3, hdy=2, bob=-1),
        dict(hr=-6, hdx=0, hdy=2, bob=1, legs=EN(0, 0, 0, 0)), dict(hr=-24, hdx=-3, hdy=-3, bob=1, legs=EN(-1, 0, 0, 0)),
        dict(hr=-18, hdx=-3, hdy=-2, bob=1, legs=EN(-1, 0, 0, 0)), dict(hr=-6, hdx=-1, hdy=0)]),
    'n': ((39, 20), [
        dict(hr=0, hdx=-1, hdy=1), dict(hr=0, hdx=-2, hdy=2, bob=1),
        dict(back=(20, 31, 15)), dict(back=(48, 30, 13), bob=-1), dict(back=(36, 30, 13), bob=-1), dict(hr=0, hdx=0, hdy=-2)]),
}
VIEW['seL'], VIEW['neL'] = VIEW['seR'], VIEW['neR']


def _outline(s):
    v, p = C.ST['view'], C.ST['pose']
    (cx, cy), _ = VIEW[C.ST['src']]
    if p.get('back'):   # his head goes up behind the shoulders: the standing picture's bit of cheek comes off
        for q in list(s.hist):
            h = [e for e in s.hist[q] if e[2] not in HEAD]
            if h: s.hist[q] = h; s.px[q], s.reg[q] = h[-1][1], h[-1][2]
            else: del s.hist[q]; s.px.pop(q); s.reg.pop(q, None)
        behind(s, backhead(*p['back'], {'n': 'near', 'neR': 'near', 'neL': 'far'}[C.ST['src']]))
    else: turn(s, HEAD, p.get('hr', 0), cx, cy, p.get('hdx', 0), p.get('hdy', 0))
    allreg = set(s.reg.values()) - {'leg', 'hoof'}
    sw, bob = p.get('sway', 0), p.get('bob', 0)
    C._move(s, allreg, lambda x, y: (sw, bob + C._sh(p, x)))
    C._orig_outline(s)


def view(src, p):
    v = src.rstrip('RL')
    C.ST['src'] = src
    keep = C._outline2; C._outline2 = _outline
    try: s = C.build2(src, p)
    finally: C._outline2 = keep
    return s


def gore():
    out = {'e': [side(p) for p in SIDE], 'w': [side(p, 'L').mirror(C._AXL) for p in SIDE]}
    for d, src, mir in (('s', 's', None), ('n', 'n', None), ('se', 'seR', None), ('ne', 'neR', None),
                        ('sw', 'seL', D.se), ('nw', 'neL', D.ne)):
        fr = [view(src, p) for p in VIEW[src][1]]
        out[d] = [f.mirror(C._axis(mir(False))) for f in fr] if mir else fr
    return out


GORE = gore()
DIRS = ['s', 'se', 'e', 'ne', 'n', 'nw', 'w', 'sw']


def sheet(A, path, k=4, cw=74, ch=56, row0=None):
    ds = [d for d in DIRS if d in A]; n = max(len(A[d]) for d in ds)
    im = Image.new('RGB', (n * cw, len(ds) * ch), (46, 40, 36))
    for r, d in enumerate(ds):
        x0 = min(x for x, y in C.STAND[d].px)
        for i, s in enumerate(A[d]):
            for (x, y), c in s.px.items():
                X, Y = i * cw + x - x0 + 10, r * ch + y + 14
                if 0 <= X < im.width and 0 <= Y < im.height:
                    col = PAL.get(c) or C.FX.get(c); im.putpixel((X, Y), tuple(int(col[j:j + 2], 16) for j in (1, 3, 5)))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    im.resize((im.width * k, im.height * k), Image.NEAREST).save(path)


def export():
    """js/data/boarboss_gore8.js: the same origins and patches as boarboss8.js (tools/boarboss_export.py), laid on its stand."""
    import boarboss_export as X
    pal, V, DV = {}, {}, {}
    def pack(d, frames):
        st = C.STAND[d].px; x0 = min(x for x, y in st); base = X.to_origin(st, x0); fr = [X.to_origin(f.px, x0) for f in frames]
        allx = [q for f in fr + [base] for q in f]
        X0, X1 = min(x for x, y in allx), max(x for x, y in allx); Y0, Y1 = min(y for x, y in allx), max(y for x, y in allx)
        for f in fr:
            for c in f.values(): pal[c] = X.colour(c)
        P = [X.patches(base, f) for f in fr]
        v = {'stand': [''.join(base.get((x, y), '.') for x in range(max(a for a, b in base) + 1)) for y in range(min(b for a, b in base), 1)], 'k': P}
        for i, f in enumerate(fr): assert X.decode(v, 'k', i) == f, (d, i)
        return {'box': [X0, Y0, X1 - X0 + 1, Y1 - Y0 + 1], 'f': P}
    for d in DIRS: V[d] = pack(d, GORE[d])
    for d in ('e', 'w'): DV[d] = pack(d, DEATH[d])
    M = {'pal': dict(sorted(pal.items())), 'gore': V, 'deathMs': DEATH_MS, 'death': DV}
    out = os.path.join(ROOT, 'js/data/boarboss_gore8.js')
    open(out, 'w').write("// The Boar boss's tusk gore (8 directions: dip, coil, swipe, hook, follow, settle) and his death (side-on, e / w).\n"
                         "// DATA ONLY, written by tools/dir_boarboss_gore.py --export: patches over BOARBOSS8's stand, the same origins. Used by js/boar2.js.\n"
                         "'use strict';\nconst BOARGORE8=" + json.dumps(M, separators=(',', ':')) + ";\n")
    print('wrote', out, os.path.getsize(out) // 1024, 'KB')


if __name__ == '__main__':
    if '--export' in sys.argv: export(); sys.exit()
    sheet({d: GORE[d] for d in ('s', 'se', 'e', 'ne')}, TMP + '/gore1.png')
    sheet({d: GORE[d] for d in ('n', 'nw', 'w', 'sw')}, TMP + '/gore2.png')
    sheet({'e': DEATH['e'][:5], 'w': DEATH['w'][:5]}, TMP + '/death1.png'); sheet({'e': DEATH['e'][5:12], 'w': DEATH['w'][5:12]}, TMP + '/death2.png')
