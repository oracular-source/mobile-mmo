"""OLD3 (Art 1, Dec 24): the Sunken Graveyard's buildings as pixel pictures at true size: two mausoleums, the bell tower, the
gravedigger's shack and the crypt's way down. Run from the repo root: python3 tools/old3/graveb.py [sheet.png]
-> writes js/data/o3_graveb.js (and, with a path, a sheet at 5x). Coordinates are pixels from the object's tile corner.

RECIPE. Light from the top left; no black, each edge is the darkest shade of its own material. Stone: courses of uneven height
 (4-6 px), stones 5-11 px wide, lit top and left, a joint one or two steps darker, one stone in five a shade off, damp at the foot.
 Moss: pads that sit on ledges, bright on top, with uneven tongues hanging down the face.
FIXED BY THE GAME (don't move): the bell tower's arch inside is x 17..30, y -11..-2 in ARCH colour, because the swinging bell is
 painted over exactly that box (bellPic, js/area.js); the resting bell is the same 14 x 10 drawing the swing starts from. The shack's
 window sits round (15, 27) for its light, its chimney top round (59, -12) for the smoke. The crypt's cold light and motes are at (40, 38)."""
import json, math, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
C = dict(
    s0='#1d1a27', s1='#2b2836', s2='#3d3a49', s3='#514f5e', s4='#666472', s5='#807f8a', s6='#a09ea6', s7='#bdbab8',   # graveyard stone
    m0='#1d2b1d', m1='#2f4429', m2='#446035', m3='#5f7f45', m4='#7f9c58',                                          # moss
    d1='#3a3428', d2='#57503a', d3='#776c4c',                                                                  # dead ivy, dead stalks
    w0='#21161a', w1='#33231f', w2='#4a3328', w3='#614534', w4='#7b5a42', w5='#9a7556',                          # timber
    g1='#3b3436', g2='#5a5050', g3='#7c706a', g4='#9c8f82',                                                    # weathered grey boards
    i0='#16151d', i1='#262631', i2='#3b3c4a', i3='#5b5e6e', i4='#858a99', ru='#5b3526', rv='#7d4a2f',             # iron, rust
    b0='#2a2008', b1='#42340f', b2='#5a4810', b3='#6e5814', b4='#8a6f1a', b5='#c9a227', bp='#4f7a5a',             # the bell (BELL_INK)
    au='#8a6a28', av='#c79a3e',                                                                                # old gilding
    ar='#120f16', k='#0c0a12', k1='#13111b',                                                                   # the dark inside things
    c0='#141a33', c1='#20305c', c2='#324a8c', c3='#5474c4', c4='#8fb0ee',                                      # the crypt's cold light
    l1='#c06a30', l2='#e8923e', l3='#ffb860', l4='#ffe0a0',                                                    # lamplight
    e1='#2c211d', e2='#43342a', e3='#5e4a37', x1='#16242c', x2='#2a4452', x3='#5a7d8a',                       # earth, barrel water
    bn='#b9b0a0', bm='#857c6e')
S = ['s0', 's1', 's2', 's3', 's4', 's5', 's6', 's7']; W = ['w0', 'w1', 'w2', 'w3', 'w4', 'w5']
def ah(x, y, s):
    n = (int(x) * 374761393 + int(y) * 668265263 + int(s) * 2246822519) & 0xffffffff
    n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff
    return ((n ^ (n >> 16)) & 0xffff) / 65535.0
cl = lambda v, a, b: max(a, min(b, int(math.floor(v + .5))))

class Pic(dict):
    def p(s, x, y, c): s[(int(x), int(y))] = c
    def r(s, x, y, w, h, c):
        for j in range(h):
            for i in range(w): s.p(x + i, y + j, c)
    def rows(s, x, y, rows, key):
        for j, r in enumerate(rows):
            for i, ch in enumerate(r):
                if ch != '.': s.p(x + i, y + j, key[ch])
    def dark(s, x, y, n=1):   # a soft shadow on what's already drawn: n steps down its own ramp
        c = s.get((x, y))
        if c and c[0] in 'swmgdi' and c[1:].isdigit(): s[(x, y)] = c[0] + str(max(1 if c[0] in 'gd' else 0, int(c[1:]) - n))

def stone(P, inside, x0, x1, y0, y1, base, seed, hs=(5, 4, 5, 6), ws=(5, 6), tone=lambda x, y: 0, damp=9):
    """coursed stone; base = middle shade; tone(x, y) shifts it (a side in shade, soot...)"""
    y = y0; c = 0
    while y <= y1:
        h = min(hs[int(ah(c, 1, seed) * len(hs))], y1 - y + 1); x = x0 - int(ah(c, 2, seed) * 6); n = 0
        while x <= x1:
            w = ws[0] + int(ah(c, n, seed + 2) * ws[1]); t = ah(c, n, seed + 3); b = base + (.8 if t > .82 else -.8 if t < .2 else 0)
            deep = 1.8 if ah(c, n, seed + 4) < .55 else 1.1
            for j in range(h):
                for i in range(w):
                    xx, yy = x + i, y + j
                    if xx < x0 or xx > x1 or not inside(xx, yy): continue
                    v = b - deep if j == h - 1 or i == w - 1 else b + 1 if j == 0 and i < w - 2 else b + .6 if i == 0 else b
                    if h > 3 and i == 0 and j == 0 and t < .35: v = b - 1          # a knocked corner
                    if y1 - yy < damp and ah(xx // 2, yy // 2, seed + 5) < .5 * (1 - (y1 - yy) / damp): v -= 1
                    P.p(xx, yy, S[cl(v + tone(xx, yy), 0, 7)])
            x += w; n += 1
        y += h; c += 1

def moss(P, x, y, w, seed, drip=3, up=1):
    """a pad of moss on a ledge: a bumpy bright top, uneven tongues hanging down the face"""
    for i in range(w):
        edge = min(i, w - 1 - i); u = up if edge > 0 and ah((x + i) // 2, 7, seed) < .6 else 0
        d = 1 + int(ah((x + i) // 2, 1, seed) * drip * (1 if edge else .4))
        for j in range(-u, d): P.p(x + i, y + j, 'm4' if j == -u and ah(x + i, 2, seed) < .35 else 'm3' if j == -u else 'm1' if j == d - 1 else 'm2')

def ivy(P, pts, n, spread, seed, cols=('m1', 'm2', 'm1', 'm3')):
    """leaves in small clumps along a path of points; lit leaves on the left of a clump"""
    for i in range(n):
        t = ah(i, 1, seed) * (len(pts) - 1); a = int(t); f = t - a; (x0, y0), (x1, y1) = pts[a], pts[min(a + 1, len(pts) - 1)]
        x = x0 + (x1 - x0) * f + (ah(i, 2, seed) - .5) * spread * (1.2 - .7 * t / len(pts)); y = y0 + (y1 - y0) * f + (ah(i, 3, seed) - .5) * 3
        x, y = int(round(x)), int(round(y))
        if (x, y) not in P: continue
        c = cols[i % 4]; P.p(x, y, c)
        if (x + 1, y) in P: P.p(x + 1, y, cols[0])
        if (x, y + 1) in P and i % 3 == 0: P.p(x, y + 1, 'm0' if c[0] == 'm' else cols[0])

def crack(P, x, y, steps, seed):
    for k in range(steps):
        if (x, y) in P: P.p(x, y, 's0' if k < steps - 2 else 's1')
        if (x + 1, y) in P and k % 2 == 0: P.p(x + 1, y, 's5')
        y += 1; x += (0, 1, -1, 0)[int(ah(k, 1, seed) * 4)]

def bars(P, xs, y0, y1, rails, rust=0):
    for x in xs:
        for y in range(y0, y1 + 1): P.p(x, y, 'rv' if ah(x, y // 2, 77) < rust else 'i4' if y < y0 + 5 else 'i3'); P.p(x + 1, y, 'i1')
    for y in rails: 
        for x in range(xs[0] - 1, xs[-1] + 3): P.p(x, y, 'i3'); P.p(x, y + 1, 'i1')

# -------------------------------------------------------------------------------------------------- mausoleum A
def maus_a():
    """The family that still had money: a gabled front on two pilasters, a wreath over the door, the iron gate chained shut
    from outside, and an urn whose flowers died long ago. x -2..49, y -17..31."""
    P = Pic(); F = 31; cx = 24
    gable = lambda x: -16 + abs(x - 23.5) * .44                    # the pediment's top edge
    stone(P, lambda x, y: True, 0, 47, 0, F, 3, 11, tone=lambda x, y: .4 if x < 6 else -.8 if x > 41 else 0)
    for x in range(1, 47): P.dark(x, 1, 2); P.dark(x, 2, 1)          # the cornice's shadow
    # pilasters, lit on the left
    for px in (1, 40):
        for y in range(1, F - 3):
            for i in range(7): P.p(px + i, y, S[cl((6 if i == 0 else 5 if i < 4 else 4 if i < 5 else 2) - (.9 if px > 9 else 0) - (1.6 if (y + (3 if px > 9 else 0)) % 9 == 8 else 0) - (1.2 if y < 3 else 0), 0, 7)])
        P.r(px - 1, F - 3, 9, 1, 's6' if px < 9 else 's5'); P.r(px - 1, F - 2, 9, 2, 's4' if px < 9 else 's3'); P.r(px - 1, F, 9, 1, 's1')
    # pediment: the slab roof's edge, a raking cornice, a sunk field with a carved wreath
    for x in range(-2, 50):
        t = int(gable(x)); lit = x < 24
        for y in range(t, -3):
            k = y - t
            P.p(x, y, ('s7' if lit else 's5') if k == 0 else ('s5' if lit else 's4') if k == 1 else ('s4' if lit else 's3') if k == 2 else 's0' if k == 3 else 's2' if k == 4 and lit else 's3')
        if x % 9 == 4:
            for k in range(3): P.p(x, t + k, 's3' if lit else 's2')
    P.r(-2, -3, 52, 1, 's6'); P.r(24, -3, 26, 1, 's5'); P.r(-2, -2, 52, 2, 's4'); P.r(30, -2, 20, 2, 's3'); P.r(-1, 0, 50, 1, 's0')
    for x in (7, 19, 33, 43): P.r(x, -2, 1, 2, 's2')
    for a in range(28):                                             # wreath
        t = a / 28 * 6.283; x, y = 23.5 + 3.5 * math.cos(t), -8 + 2.9 * math.sin(t)
        P.p(round(x), round(y), 's6' if math.cos(t) + math.sin(t) < -.2 else 's4' if a % 2 else 's5'); 
    P.p(22, -4, 's5'); P.p(25, -4, 's4'); P.r(23, -8, 2, 1, 's1')
    # door: lintel with the worn name, dark inside, two steps going down, iron gate, chain and lock
    P.r(14, 3, 20, 1, 's7'); P.r(14, 4, 20, 3, 's5'); P.r(14, 7, 20, 1, 's0')
    for x, w in ((16, 2), (19, 1), (21, 3), (26, 1), (28, 2), (31, 1)): P.r(x, 5, w, 1, 's2')
    P.r(15, 8, 2, F - 7, 's6'); P.r(17, 8, 1, F - 7, 's1'); P.r(30, 8, 1, F - 7, 's5'); P.r(31, 8, 2, F - 7, 's3')
    for y in (14, 21, 27): P.r(15, y, 2, 1, 's3'); P.r(31, y, 2, 1, 's1')
    P.r(18, 8, 12, F - 7, 'k')
    P.r(20, 21, 8, 1, 's1'); P.r(19, 24, 10, 1, 's2'); P.r(19, 25, 10, 2, 'k1'); P.r(18, 28, 12, 1, 's3'); P.r(18, 29, 12, 2, 's1')
    bars(P, (18, 21, 24, 27), 8, F - 1, (11, 20), .16)
    P.r(29, 8, 1, F - 8, 'i1'); 
    for x, y in ((21, 17), (22, 18), (23, 18), (25, 18), (26, 18), (27, 17)): P.p(x, y, 'i4'); P.p(x, y + 1, 'i1')
    P.r(23, 19, 3, 3, 'au'); P.p(23, 19, 'av'); P.p(24, 20, 'k'); P.p(25, 21, 'b1'); P.p(24, 18, 'i3')
    P.r(14, F, 20, 1, 's6'); 
    # rain streaks, a crack, moss
    for x, n in ((9, 9), (12, 5), (36, 12), (38, 7)):
        for j in range(n): P.dark(x, 3 + j)
    crack(P, 36, 9, 13, 5)
    moss(P, -1, -3, 11, 3, 5); moss(P, 34, -3, 7, 4, 3); moss(P, 13, -12, 6, 5, 2); moss(P, 40, -9, 5, 6, 2)
    moss(P, 1, F - 1, 6, 7, 2, 2); moss(P, 42, F - 1, 6, 8, 2, 2); moss(P, 29, 3, 5, 9, 3)
    # the urn, its flowers long dead
    for x in range(7, 14):
        for y in range(F - 13, F): P.dark(x, y, 2 if x > 8 else 1)
    P.rows(6, F - 13, ['..d..d..', '.3d.d..d', '..d3d.d.', '...dd3..', '.655543.', '..5543..', '.655432.', '.654432.', '..5432..', '...42...', '..5443..', '.655432.', '.000000.'],
           {'d': 'd3', '3': 'd2', '6': 's7', '5': 's5', '4': 's4', '2': 's2', '0': 's0'} | {'3': 'd2'})
    return P

# -------------------------------------------------------------------------------------------------- mausoleum B
def maus_b():
    """The one that didn't stay shut: a round barrel roof of stone, a round-headed door, and its gate bent OUT by whoever was
    inside: one leaf torn off and lying against the wall, grave dirt trailed over the sill, scratches in the jamb. The flooded
    corner's damp has climbed the wall. x -2..49, y -17..31."""
    P = Pic(); F = 31
    stone(P, lambda x, y: True, 0, 47, 1, F, 3, 31, tone=lambda x, y: (.4 if x < 6 else -.8 if x > 41 else 0), damp=14)
    # barrel roof: big curved slabs from the front rim back to the ridge
    top = lambda x, h: -2 - h * math.sqrt(max(0, 1 - ((x - 23.5) / 26.2) ** 2))
    for x in range(-2, 50):
        a = top(x, 15); b = top(x, 9.5); lx = (x - 23.5) / 26
        for y in range(int(math.ceil(a - .5)), -2):
            if y < b - .5:                                         # the vault's back, seen from above
                v = 4.4 - 2.2 * lx - (1.4 if (x + 40) % 13 == 0 else 0) + (.9 if y < a + .7 else 0) + (.7 if (x + 40) % 13 == 1 else 0)
            else:                                                  # its front rim, arch stones
                u = (x + 41) // 6; u2 = (x + 42) // 6 if y - b < 3.6 else u
                rim = y - b
                v = (6.3 if rim < .7 else 4.6) - .9 * lx - (2 if u != u2 else 0)
                if rim > 3.6: v = 0.6 if rim < 5 else 2.2 - .4 * lx
            P.p(x, y, S[cl(v, 0, 7)])
    P.r(-2, -2, 52, 1, 's6'); P.r(26, -2, 24, 1, 's5'); P.r(-2, -1, 52, 2, 's4'); P.r(30, -1, 20, 2, 's3'); P.r(-1, 1, 50, 1, 's0')
    for x in (4, 17, 29, 41): P.r(x, -1, 1, 2, 's2')
    for x in range(1, 47): P.dark(x, 2, 2); P.dark(x, 3, 1)
    # a stone hourglass in the round field: time ran out
    P.rows(21, -8, ['65554', '.543.', '..5..', '.654.', '65554'], {'6': 's7', '5': 's6', '4': 's5', '3': 's4'})
    # corner blocks
    for y in range(2, F):
        j = (y - 2) % 6; w = 6 if ((y - 2) // 6) % 2 else 4
        for i in range(w): P.p(i, y, S[3 if j == 5 or i == w - 1 else 6 if j == 0 or i == 0 else 5])
        for i in range(w): P.p(47 - i, y, S[1 if j == 5 or i == 0 else 4 if j == 0 else 3])
    # round-headed door
    cx, sp = 24.5, 13
    def ar(x, y, r): return abs(x - cx) <= r if y >= sp else (x - cx) ** 2 + (y - sp) ** 2 <= (r + .3) ** 2
    for y in range(2, F + 1):
        for x in range(14, 36):
            if ar(x, y, 9.5):
                u = (int(math.atan2(sp - y, x - cx) * 3.3 + 20) if y < sp else (y - sp) // 6)
                u2 = (int(math.atan2(sp - y - 1, x - cx) * 3.3 + 20) if y + 1 < sp else (y + 1 - sp) // 6)
                P.p(x, y, S[cl((6 if not ar(x - 1, y - 1, 9.5) else 5) - (1.3 if x > cx + 2 else 0) - (2 if u != u2 else 0), 0, 7)])
            if ar(x, y, 7.5): P.p(x, y, 's0' if x < cx + 4 else 's2')
            if ar(x, y, 6.5): P.p(x, y, 'k')
    P.r(23, 3, 4, 4, 's6'); P.r(23, 6, 4, 1, 's3'); P.r(26, 3, 1, 4, 's4')     # keystone
    # inside: an emptied coffin's end on its shelf, steps
    P.r(20, 17, 9, 1, 'w3'); P.r(20, 18, 9, 3, 'w1'); P.r(23, 18, 3, 3, 'k'); P.r(21, 16, 3, 1, 'w4'); P.r(19, 21, 11, 1, 's2'); P.r(19, 22, 11, 1, 's0')
    P.r(18, 26, 13, 1, 's2'); P.r(18, 27, 13, 2, 'k1'); P.r(18, 29, 13, 1, 's3'); P.r(18, 30, 13, 1, 's1')
    # the leaf still hanging: bent outward
    for y in range(9, F):
        b = 1 if 15 < y < 24 else 0
        P.p(27 + b, y, 'i4' if y < 18 else 'i3'); P.p(28 + b, y, 'i1'); P.p(30, y, 'i3'); P.p(31, y, 'i1')
    P.r(27, 12, 5, 1, 'i3'); P.r(27, 13, 5, 1, 'i1'); P.r(28, 22, 4, 1, 'i3'); P.r(28, 23, 4, 1, 'i1')
    # the leaf torn off, leaning against the wall on the left
    for k in range(4):
        for y in range(15, F + 1): x = 5 + k * 2 + (F - y) // 7; P.p(x, y, 'rv' if ah(k, y // 2, 9) < .2 else 'i4' if y < 20 else 'i3'); P.p(x + 1, y, 'i1')
    for y in (18, 26): x = 5 + (F - y) // 7; P.r(x, y, 8, 1, 'i4'); P.r(x, y + 1, 8, 1, 'i1')
    for y, x in ((17, 34), (19, 33), (20, 34)): P.p(x, y, 's1')                 # scratches in the jamb
    P.r(33, 18, 2, 1, 's2'); P.r(33, 21, 2, 1, 's1')
    # sill and trailed grave dirt
    P.r(14, F, 21, 1, 's5'); 
    for x, y, c in ((19, F, 'e3'), (20, F, 'e2'), (22, F, 'e3'), (23, F, 'e3'), (24, F, 'e2'), (26, F, 'e2'), (21, 30, 'e2'), (23, 30, 'e3'), (25, 30, 'e2'), (22, 29, 'e2'), (24, 28, 'e2')): P.p(x, y, c)
    # damp and moss: this one is the greener of the two
    for x in range(1, 47):
        for y in range(F - 7 - int(ah(x // 3, 1, 44) * 5), F + 1):
            c = P.get((x, y), '')
            if c in ('s2', 's3') and ah(x // 2, y // 2, 45) < .45: P.p(x, y, 'm0' if c == 's2' else 'm1')
    moss(P, 30, -2, 14, 13, 6); moss(P, -1, -2, 7, 14, 3); moss(P, 9, -13, 8, 15, 2); moss(P, 33, -13, 9, 16, 3); moss(P, 37, F - 1, 10, 17, 3, 2); moss(P, 0, F - 1, 5, 18, 2, 2)
    ivy(P, [(44, 30), (43, 18), (45, 4), (40, -8)], 60, 7, 19)
    return P

# -------------------------------------------------------------------------------------------------- bell tower
ARCH_BELL = ['.....hhhd.....', '....hhbbbd....', '....hhbbbd....', '....hhbbbd....', '...hhbbbbgd...', '...hhbbbcbd...', '..hhggbbbcgd..', '..llllllllll..', '......kk......', '..............']
def tower():
    """The ruined bell tower: its right shoulder has come down, so you see into the hollow top; the bell still hangs and still
    rings. Somebody nailed the door up to stop whoever rings it: two boards, one already prised off and lying at the step.
    Moss everywhere (the owner loves it): thick on every ledge, hanging, and ivy up the shady side. x -1..48, y -36..47."""
    P = Pic(); F = 47
    prof = lambda x: -35 + (0 if x < 17 else 1 if x < 24 else 0 if x < 27 else 3 if x < 30 else 7 if x < 34 else 8 if x < 37 else 13 if x < 41 else 15 if x < 45 else 19)
    # the hollow top behind the broken front: inner face of the back wall
    stone(P, lambda x, y: y >= -35 + (0 if x < 36 else 4 if x < 40 else 9 if x < 44 else 14) and y < prof(x) + 4, 26, 45, -35, -10, 1.6, 71, damp=0)
    stone(P, lambda x, y: y >= prof(x), 0, 47, -35, F, 3.1, 61, hs=(5, 5, 6, 4), ws=(6, 6), tone=lambda x, y: (.5 if x < 8 else -.5 if x > 36 else 0) - (.3 if y > 30 else 0), damp=12)
    for x in range(0, 48):                                            # the wall's broken top: lit, two deep
        t = prof(x); P.p(x, t, 's7' if x < 24 else 's6'); P.p(x, t + 1, 's5'); P.p(x, t + 2, 's2')
        if prof(x + 1) > t and x < 47:
            for y in range(t, prof(x + 1)): P.p(x, y, 's2' if y > t else 's5')
    for y in range(-32, F - 5):                                        # corner stones
        j = (y + 32) % 7; n = ((y + 32) // 7) % 2; w = 8 if n else 5
        for i in range(w): P.p(i, y, S[3 if j == 6 or i == w - 1 else 7 if i == 0 and j < 3 else 6 if j == 0 or i == 0 else 5])
        w = 7 if n else 4
        for i in range(w):
            if y >= prof(47 - i) + 2: P.p(47 - i, y, S[1 if j == 6 or i == 0 else 4 if j == 0 else 2 if i < 3 else 3])
    # string courses: under the top, under the bell, and a sloped plinth
    def band(y, x0, x1, h=3):
        for x in range(x0, x1 + 1):
            d = 1 if x > 34 else 0
            for k in range(h): P.p(x, y + k, S[(7 if k == 0 else 5 if k < h - 1 else 4) - d - (1 if x % 11 == 6 else 0)])
            P.p(x, y + h, 's0' if 0 <= x <= 47 else None) if 0 <= x <= 47 else None; P.dark(x, y + h + 1)
    band(-24, -1, 33); band(4, -1, 48)
    for x in range(-1, 49):
        d = 1 if x > 34 else 0
        for k, v in enumerate((7, 6, 4, 4, 3, 2)): P.p(x, F - 5 + k, S[max(0, v - d - (2 if k > 1 and (x + 3) % 10 == 0 else 0))])
    # belfry arch: ring of arch stones, dark inside, beam, bell
    cx, sp = 23.5, -11
    def ar(x, y, r): return abs(x - cx) <= r if y >= sp else ((x - cx) / r) ** 2 + ((y - sp) / (r * .93)) ** 2 <= 1.06
    for y in range(-23, 1):
        for x in range(12, 36):
            if ar(x, y, 10.6) and y < 1:
                u = int(math.atan2(sp - y, x - cx) * 3.6 + 20) if y < sp else (y - sp) // 5
                u2 = int(math.atan2(sp - y - 1, x - cx) * 3.6 + 20) if y + 1 < sp else (y + 1 - sp) // 5
                P.p(x, y, S[cl((7 if not ar(x - 1, y - 1, 10.6) else 5.4) - (1.2 if x > cx else 0) - (2.2 if u != u2 else 0), 0, 7)])
            if ar(x, y, 7.9): P.p(x, y, 's1' if x < cx + 4 or y < sp else 's3')
            if ar(x, y, 6.6) or (17 <= x <= 30 and -11 <= y <= -1): P.p(x, y, 'ar')
    P.r(17, -14, 14, 1, 'w4'); P.r(17, -13, 14, 1, 'w2'); P.r(17, -12, 14, 1, 'w1'); P.r(23, -14, 2, 3, 'i3'); P.p(24, -12, 'i2')
    P.rows(17, -11, ARCH_BELL, dict(h='b5', b='b4', d='b2', l='b3', g='bp', c='b0', k='b2'))
    P.r(14, -1, 20, 1, 's7'); P.r(14, 0, 20, 2, 's5'); P.r(26, -1, 8, 1, 's6'); P.r(14, 2, 20, 1, 's0')
    # slit windows
    for x, y in ((8, 11), (38, 15)): P.r(x - 1, y - 1, 5, 10, 's5'); P.r(x + 2, y - 1, 2, 10, 's3'); P.r(x, y, 2, 8, 'k'); P.r(x - 1, y + 8, 5, 1, 's6'); P.r(x - 1, y + 9, 5, 1, 's1')
    # the door under a round stone head, two steps
    cx, sp = 23.5, 24
    for y in range(12, F + 1):
        for x in range(12, 36):
            if ar(x, y, 10.2) :
                u = int(math.atan2(sp - y, x - cx) * 3.2 + 20) if y < sp else (y - sp) // 6
                u2 = int(math.atan2(sp - y - 1, x - cx) * 3.2 + 20) if y + 1 < sp else (y + 1 - sp) // 6
                P.p(x, y, S[cl((7 if not ar(x - 1, y - 1, 10.2) else 5.2) - (1.2 if x > cx else 0) - (2 if u != u2 else 0), 0, 7)])
            if ar(x, y, 7.6): P.p(x, y, 's0')
            if ar(x, y, 6.7):
                i = (x - 17) % 4; c = 'w1' if i == 3 else 'w4' if i == 0 else 'w3'
                if ah(x, y // 5, 66) < .18: c = 'w2'
                P.p(x, y, 'w0' if not ar(x, y - 3, 6.7) else c)
    for y in (24, 38): P.r(17, y, 11, 1, 'i3'); P.r(17, y + 1, 11, 1, 'i1'); P.p(18, y, 'i4'); P.p(22, y, 'i4'); P.p(26, y, 'i4')
    P.rows(27, 32, ['.4.', '4.3', '.3.'], {'4': 'i4', '3': 'i3'})
    # nailed-up boards, grey and weathered: one across, one slanting
    for k, (y0, sl, a, b) in enumerate(((27, .16, 14, 33), (36, -.2, 13, 30))):
        for x in range(a, b + 1):
            y = int(round(y0 + sl * (x - a)))
            for j in range(3): P.p(x, y + j, ('g4' if x < 27 else 'g3') if j == 0 else 'g2' if (x + k * 3) % 7 == 0 else 'g3' if j == 1 else 'g1')
            P.dark(x, y + 3, 2)
        for x in (a + 1, b - 1): P.p(x, int(round(y0 + sl * (x - a))) + 1, 'i0')
    P.r(13, F - 1, 22, 1, 's7'); P.r(13, F, 22, 1, 's3'); P.r(28, F - 1, 7, 1, 's5')
    crack(P, 36, -20, 17, 3); crack(P, 9, 27, 8, 8)
    # moss: every ledge
    moss(P, 1, -35, 13, 1, 4); moss(P, 18, -34, 5, 2, 2); moss(P, 29, -28, 5, 3, 3); moss(P, 37, -22, 5, 4, 3); moss(P, 43, -18, 5, 5, 4)
    moss(P, -1, -24, 12, 6, 7); moss(P, 24, -24, 8, 7, 4); moss(P, 0, 4, 11, 8, 6); moss(P, 19, 5, 6, 9, 4); moss(P, 33, 4, 15, 10, 8)
    moss(P, 14, -1, 5, 11, 3); moss(P, -1, F - 5, 12, 12, 4, 2); moss(P, 35, F - 5, 14, 13, 5, 2); moss(P, 14, 16, 4, 14, 3); moss(P, 6, 19, 5, 15, 3)
    for x in range(0, 48):                                             # and creeping in the joints near the foot
        for y in range(28, F - 5):
            if P.get((x, y)) in ('s1', 's2') and ah(x // 3, y // 3, 90) < .34: P.p(x, y, 'm1')
    ivy(P, [(43, 45), (45, 30), (41, 18), (44, 2), (43, -14)], 150, 8, 21)
    return P

# -------------------------------------------------------------------------------------------------- the crypt mouth
def mouth():
    """The way down into the King's crypt. The wall is a frame round one wide opening; the stair starts at the grass and drops
    away north: every tread narrower, thinner and darker, between two side walls that close in, to a small arch far below with
    the crypt's cold light in it. His crown stands over it, the gilding almost gone. The stone door that sealed it lies
    broken against the wall: it was pushed out from inside. x -3..82, y -23..47."""
    P = Pic(); F = 47
    stone(P, lambda x, y: True, 0, 79, -3, F, 2.9, 81, hs=(6, 5, 6, 7), ws=(8, 6), tone=lambda x, y: .4 if x < 6 else -.7 if x > 72 else 0, damp=12)
    # stepped gable of big slabs
    gab = lambda x: -17 + abs(x - 39.5) * .29
    for x in range(-3, 83):
        t = int(gab(x)); lit = x < 40
        for y in range(t, -5):
            k = y - t; P.p(x, y, ('s7' if lit else 's5') if k == 0 else ('s6' if lit else 's4') if k == 1 else ('s4' if lit else 's3') if k == 2 else 's0' if k == 3 else 's2' if k == 4 and lit else 's3')
        if x % 13 == 6:
            for k in range(3): P.p(x, t + k, 's2')
    P.r(-3, -5, 86, 1, 's7'); P.r(40, -5, 43, 1, 's5'); P.r(-3, -4, 86, 3, 's5'); P.r(-3, -2, 86, 1, 's4'); P.r(46, -4, 37, 2, 's4'); P.r(46, -2, 37, 1, 's3'); P.r(-2, -1, 84, 1, 's0')
    for x in (8, 21, 35, 47, 60, 73): P.r(x, -4, 1, 3, 's2')
    for x in range(0, 80): P.dark(x, 0, 2); P.dark(x, 1, 1)
    # the crown, carved and once gilded
    # it stands on the peak, clear against the dark, so its points read (set into the gable, the gaps looked like eyes)
    P.rows(33, -23, ['6.....66.....5', '66...6655...55', '.65..6655..55.', '.6556655555555', '.655555555554.', '.6aAAaaAAaa44.', '.655555555544.', '..4444444444..'],
           {'6': 's7', '5': 's5', '4': 's3', 'a': 'au', 'A': 'av'})
    # square piers
    for px in (4, 66):
        for y in range(0, F - 4):
            for i in range(10):
                v = 7 if i == 0 else 5.6 if i < 5 else 4.4 if i < 7 else 2.6 if i < 9 else 1
                if (y + (4 if px > 9 else 0)) % 13 == 12: v -= 2
                elif (y + (4 if px > 9 else 0)) % 13 == 0: v += .8
                if y < 2: v -= 1.6
                P.p(px + i, y, S[cl(v - (.8 if px > 9 else 0), 0, 7)])
        P.r(px - 1, F - 4, 12, 1, 's7' if px < 9 else 's6'); P.r(px - 1, F - 3, 12, 3, 's5' if px < 9 else 's4'); P.r(px + 7, F - 3, 4, 3, 's3'); P.r(px - 1, F, 12, 1, 's1')
    # the opening: arch stones, then the shaft
    cx, sp = 39.5, 17
    def ar(x, y, r, s=sp): return abs(x - cx) <= r if y >= s else ((x - cx) / r) ** 2 + ((y - s) / (r * .8)) ** 2 <= 1.03
    for y in range(-1, F + 1):
        for x in range(16, 64):
            if ar(x, y, 20.5) and y > 0:
                u = int(math.atan2(sp - y, x - cx) * 3.9 + 30) if y < sp else (y - sp) // 7
                u2 = int(math.atan2(sp - y - 1, x - cx) * 3.9 + 30) if y + 1 < sp else (y + 1 - sp) // 7
                P.p(x, y, S[cl((7 if not ar(x - 1, y - 1, 20.5) else 5.5) - (1.1 if x > cx + 4 else 0) - (2.4 if u != u2 else 0), 0, 7)])
            if ar(x, y, 16.6): P.p(x, y, 's1' if x < cx else 's3')
    # looking down: the vault's ceiling drops ring by ring and the stair falls away, both into a small black hole far below;
    # only a breath of cold light comes round the last bend, brightest on the edges of the lowest steps
    B0, B1 = F, 27                                                     # nearest nosing, the last step you can see
    hw = lambda y: 6 + 10 * max(0, (y - B1) / (B0 - B1)) ** .8
    rings = [(15.6, 4, 2.6), (13.4, 9, 1.7), (11.2, 14, 1.0), (9.0, 18, .4), (7.2, 21, -.2)]   # half width, top, shade
    for r_, top_, v_ in rings:
        for y in range(top_, F + 1):
            for x in range(22, 58):
                d = abs(x - cx); arc = top_ + r_ * .62
                if d > r_ or (y < arc and (d / r_) ** 2 + ((y - arc) / (arc - top_ + .3)) ** 2 > 1): continue
                edge = y <= top_ + 1 or d > r_ - 1.1 or (y < arc and (d / r_) ** 2 + ((y - 1.6 - arc) / (arc - top_ + .3)) ** 2 > 1)
                v = v_ + (.8 if edge else 0) + .55 * max(-1, min(1, (x - cx) / 7)) - (.9 if (y + int(r_)) % 6 == 0 and y > arc else 0)
                P.p(x, y, S[cl(v, 0, 7)] if v > .3 else 'k1' if v > -.5 else 'k')
    for y in range(22, B1 + 1):                                        # the hole at the bottom
        for x in range(33, 47):
            d = math.hypot((x - cx) / 5.6, (min(y, 27) - 27) / 4.6)
            if d <= 1: P.p(x, y, 'c1' if d < .55 and y > 25 else 'c0' if d < .85 and y > 23 else 'k')
    y = B0
    for k, ht in enumerate((6, 5, 4, 3, 2, 1)):
        for j in range(ht):
            yy = y - j; h = hw(yy)
            for x in range(22, 58):
                if abs(x - cx) > h: continue
                worn = abs(x - cx) < h * .5
                v = 6 - k * 1.05 + (1 if j == 0 else -.5 if j < ht - 1 else -2.6) + (.4 if worn and j else 0) - (.8 if x > cx + h * .7 else 0) - (1 if x < cx - h * .8 else 0)
                if j == 0 and k < 3 and abs(x - cx) < 4: v -= 1.2       # the middle worn hollow
                if j == 0 and ah(x // 2, k, 88) < .12: v -= 1.6
                if j == ht - 1 and k < 5: v = min(v, 1.2 - k * .3)      # the drop behind each edge
                c = S[cl(v, 0, 7)]
                if k >= 3 and j == 0: c = ('c1', 'c2', 'c3')[k - 3] if abs(x - cx) < h - 2 else 'c0'
                elif k >= 4: c = 'c0'
                P.p(x, yy, c)
        y -= ht
    # the broken door slab leaning on the pier to the right, a cross cut in it
    for yy in range(19, F + 1):
        for x in range(57, 72):
            i = x - 58 - (F - yy) // 8; t = 20 + abs(((i * 5 + 3) % 7) - 3) + (4 if i < 3 else 0)
            if not -1 <= i <= 10 or yy < t: continue
            v = .6 if i in (-1, 10) else 7 if i == 0 or yy == t else 2.4 if i == 9 else 4.6 if i > 6 else 5.6
            if (i in (4, 5) and 28 < yy < 42) or (1 < i < 8 and yy in (32, 33)): v = 2 if i == 4 or yy == 32 else 3.4
            P.p(x, yy, S[cl(v, 0, 7)])
    P.r(53, F - 3, 4, 3, 's4'); P.r(53, F - 3, 3, 1, 's6'); P.r(53, F, 5, 1, 's1')
    # sill on the grass
    P.r(21, F, 38, 1, 's6'); P.r(48, F, 9, 1, 's5')
    for x in (29, 41, 50): P.p(x, F, 's2')
    # moss, dead ivy down the left pier, a crack in the right one
    crack(P, 70, 6, 16, 12); crack(P, 27, -3, 7, 4)
    moss(P, -2, -5, 14, 21, 5); moss(P, 44, -5, 8, 22, 4); moss(P, 66, -5, 15, 23, 6); moss(P, 14, -11, 8, 24, 2); moss(P, 55, -13, 6, 25, 2)
    moss(P, 3, F - 4, 6, 26, 4, 2); moss(P, 69, F - 4, 8, 27, 4, 2); moss(P, 20, 9, 4, 28, 4); moss(P, 14, F - 1, 7, 29, 2, 2)
    ivy(P, [(9, -4), (8, 12), (11, 26), (8, 38)], 80, 7, 31, ('d1', 'd2', 'd1', 'd3'))
    return P

# -------------------------------------------------------------------------------------------------- the gravedigger's shack
def shack():
    """Home for one: a low timber hut under a big shake roof, lamp lit, stove going. His day is round the door: the spade against
    the corner, two blank grave crosses waiting for names, muddy boots left on the step, logs, a saw, the rain barrel.
    x -7..70, y -23..48."""
    P = Pic(); F = 47
    # stone footing
    stone(P, lambda x, y: True, -1, 64, 42, F, 3.6, 41, hs=(6,), ws=(6, 5), damp=4)
    # board wall
    x = 0; n = 0
    while x < 64:
        w = 4 + int(ah(n, 1, 42) * 3); b = (2.6, 3, 2.3, 3.4)[int(ah(n, 2, 42) * 4)]
        for i in range(w):
            if x + i > 63: break
            for y in range(12, 42):
                v = b + (.9 if i == 0 else -1.7 if i == w - 1 else 0) - (.8 if y > 36 else 0) - (.8 if x > 54 else 0)
                if 0 < i < w - 1 and ah(x + i, y // 6, 43) < .16: v -= .7
                P.p(x + i, y, W[cl(v, 0, 5)])
        P.p(x + 1, 39, 'w0'); P.p(x + 1, 33, 'w0'); x += w; n += 1
    P.r(0, 31, 64, 1, 'w4'); P.r(0, 32, 64, 1, 'w2'); P.r(0, 33, 64, 1, 'w0')           # the rail across
    for px in (-1, 61):                                                # corner posts
        for i, c in enumerate(('w5', 'w3', 'w2', 'w0') if px < 0 else ('w4', 'w3', 'w2', 'w0')): P.r(px + i, 12, 1, 30, c)
    # the roof
    R0, R1 = -6, 69
    y = -20; row = 0
    while y < 14:
        x = R0 - int(ah(row, 1, 51) * 4); n = 0
        while x <= R1:
            w = 4 + int(ah(row, n, 52) * 4); t = ah(row, n, 53); b = 2.5 + (.9 if t > .8 else -.7 if t < .22 else 0); drop = 1 if ah(row, n, 54) < .16 else 0
            for i in range(w):
                for j in range(4 + drop):
                    xx, yy = x + i, y + j
                    if not R0 <= xx <= R1: continue
                    v = b + (1.3 if j == 0 else 0) - (1.6 if j >= 3 else 0) - (1 if i == w - 1 else 0) + (.4 if xx < 12 else -.5 if xx > 56 else 0) + (.4 if yy < -12 else 0)
                    P.p(xx, yy, W[cl(v, 0, 5)])
            x += w; n += 1
        y += 4; row += 1
    P.r(R0 - 1, -23, R1 - R0 + 3, 1, 'w5'); P.r(40, -23, 31, 1, 'w4'); P.r(R0 - 1, -22, R1 - R0 + 3, 1, 'w3'); P.r(R0 - 1, -21, R1 - R0 + 3, 1, 'w1')
    for yy in range(-20, 16): P.p(R0, yy, 'w4'); P.p(R1, yy, 'w0')
    P.r(R0, 14, R1 - R0 + 1, 1, 'w3'); P.r(R0, 15, R1 - R0 + 1, 1, 'w1'); P.r(R0, 16, R1 - R0 + 1, 1, 'w0')
    for x in range(-1, 65): P.dark(x, 17, 2); P.dark(x, 18, 1)
    # a hole patched with a coffin lid's boards, and a gap showing the rafter
    P.r(6, -3, 13, 9, 'g1')
    for k in range(3): P.r(6, -3 + k * 3, 13, 1, 'g4'); P.r(6, -2 + k * 3, 13, 1, 'g3'); P.r(6, -1 + k * 3, 13, 1, 'g1')
    for yy in (-2, 1, 4): P.p(7, yy, 'i1'); P.p(17, yy, 'i1')
    P.r(19, -2, 1, 9, 'w0'); P.r(7, 6, 13, 1, 'w0'); P.r(33, 1, 5, 4, 'k'); P.r(35, 1, 1, 4, 'w2'); P.r(33, 1, 5, 1, 'w0'); P.r(35, 6, 5, 3, 'w4'); P.r(35, 8, 5, 1, 'w1')
    # moss on the roof
    moss(P, -5, 11, 14, 31, 4); moss(P, 23, -21, 10, 32, 4); moss(P, 43, 8, 9, 33, 4); moss(P, 60, 12, 8, 34, 3); moss(P, -5, -9, 7, 35, 3); moss(P, 25, 13, 6, 36, 2)
    # chimney
    stone(P, lambda x, y: True, 54, 61, -13, 4, 4, 55, hs=(3, 4), ws=(3, 3), damp=0, tone=lambda x, y: .6 if x < 56 else -1 if x > 59 else 0)
    P.r(53, -16, 10, 1, 's7'); P.r(53, -15, 10, 2, 's5'); P.r(60, -15, 3, 2, 's3'); P.r(53, -13, 10, 1, 's1'); P.r(55, -16, 6, 2, 'k'); P.r(55, -14, 6, 1, 's4')
    P.r(53, 5, 10, 1, 'w0'); 
    for yy in range(-12, 5): P.p(62, yy, 'w0'); 
    moss(P, 54, 3, 5, 37, 2)
    # window: lamp inside on the sill, a cross bar, a mug's shape; one shutter open, the other hanging by a hinge
    wx, wy = 9, 20
    P.r(wx - 2, wy - 2, 16, 14, 'w1'); P.r(wx - 2, wy - 2, 16, 1, 'w5'); P.r(wx - 2, wy - 2, 1, 13, 'w4')
    for y in range(wy, wy + 10):
        for x in range(wx, wx + 12):
            d = math.hypot(x - wx - 7.5, (y - wy - 6) * 1.1); P.p(x, y, 'l4' if d < 2.6 else 'l3' if d < 5.2 else 'l2' if d < 7.6 else 'l1')
    P.r(wx + 5, wy, 1, 10, 'w2'); P.r(wx, wy + 4, 12, 1, 'w2'); P.r(wx + 1, wy + 7, 3, 3, 'w1'); P.p(wx + 4, wy + 8, 'w1'); 
    P.r(wx - 3, wy + 10, 18, 1, 'w5'); P.r(wx - 3, wy + 11, 18, 1, 'w3'); P.r(wx - 2, wy + 12, 16, 1, 'w0')
    P.r(wx - 7, wy - 1, 5, 12, 'w2'); P.r(wx - 7, wy - 1, 1, 12, 'w5'); P.r(wx - 5, wy - 1, 1, 12, 'w1'); P.r(wx - 7, wy + 1, 5, 1, 'w4'); P.r(wx - 7, wy + 8, 5, 1, 'w4'); P.r(wx - 3, wy - 1, 1, 12, 'w0')
    for k in range(12): 
        o = k // 4; P.r(wx + 15 - o, wy + k + 1, 5, 1, 'w2'); P.p(wx + 15 - o, wy + k + 1, 'w4'); P.p(wx + 17 - o, wy + k + 1, 'w1'); P.p(wx + 19 - o, wy + k + 1, 'w0')
    P.r(wx + 15, wy + 3, 5, 1, 'w4'); P.r(wx + 13, wy + 10, 5, 1, 'w4')
    # door: planks, ledges, a horseshoe, a ring; frame and step
    dx, dy = 36, 18
    P.r(dx - 2, dy - 2, 18, 1, 'w5'); P.r(dx - 2, dy - 1, 18, 1, 'w3'); P.r(dx - 2, dy, 2, 24, 'w4'); P.r(dx - 1, dy, 1, 24, 'w2'); P.r(dx + 14, dy, 1, 24, 'w3'); P.r(dx + 15, dy, 1, 24, 'w0')
    for i in range(14):
        c = 'w0' if i in (4, 9) else 'w5' if i in (0, 5, 10) else 'w3' if i < 10 else 'w4'
        for y in range(dy, dy + 24): P.p(dx + i, y, 'w1' if y == dy else 'w2' if c == 'w3' and ah(i, y // 5, 57) < .3 else c)
    for y in (dy + 4, dy + 17): P.r(dx, y, 12, 1, 'i3'); P.r(dx, y + 1, 12, 1, 'i1'); P.p(dx + 1, y, 'i4'); P.p(dx + 7, y, 'i4')
    P.rows(dx + 5, dy + 7, ['4..3', '4..3', '4..3', '.43.'], {'4': 'i4', '3': 'i3'}); P.r(dx + 11, dy + 11, 2, 2, 'av'); P.p(dx + 12, dy + 12, 'au')
    P.r(dx - 3, 42, 20, 1, 's7'); P.r(dx - 3, 43, 20, 2, 's5'); P.r(dx - 3, 45, 20, 2, 's3'); P.r(dx - 3, 47, 20, 1, 's1'); P.r(dx + 11, 43, 6, 2, 's4')
    P.rows(dx + 1, 38, ['43.43.', '32.32.', '322322', 'e1ee1e'], {'4': 'w5', '3': 'w2', '2': 'w1', 'e': 'e3', '1': 'e2'})      # muddy boots
    P.p(dx + 4, 42, 'e2'); P.p(dx + 8, 42, 'e3'); P.p(dx + 9, 43, 'e2'); P.p(dx + 6, 44, 'e2')
    # rain barrel at the left corner
    for y in range(33, F + 1):
        b = 1 if 37 < y < 44 else 0
        for i in range(-b, 10 + b - 1): P.p(-4 + i, y, 'w5' if i == 0 else 'w4' if i in (1, 2) else 'w1' if i in (4, 7) else 'w2' if i > 5 else 'w3')
        if b: P.p(-5, y, 'w4')
    for y in (36, 44): P.r(-5, y, 10, 1, 'i3'); P.r(-4, y, 2, 1, 'i4'); P.r(-5, y + 1, 10, 1, 'i0')
    P.r(-4, 32, 9, 1, 'w5'); P.r(-4, 33, 9, 2, 'x1'); P.r(-3, 33, 5, 1, 'x2'); P.r(-2, 33, 2, 1, 'x3'); P.r(-4, F, 9, 1, 'w0'); moss(P, -4, F, 4, 38, 1, 1)
    # woodpile under the window: logs end on, some long, pale cuts
    for x, y, w, e in ((8, 44, 13, 0), (22, 44, 11, 1), (9, 40, 9, 1), (19, 40, 12, 0), (11, 36, 14, 0), (13, 33, 9, 1)):
        P.r(x, y, w, 1, 'w5'); P.r(x, y + 1, w, 1, 'w4'); P.r(x, y + 2, w, 1, 'w2'); P.r(x, y + 3, w, 1, 'w0')
        for k in range(3, w - 3, 4): P.p(x + k + y % 3, y + 1, 'w2')
        ex = x if e == 0 else x + w - 3
        P.rows(ex, y, ['.b.', 'bcb', '.d.'], {'b': 'bn', 'c': 'bm', 'd': 'bm'}); P.p(ex if e else ex + 2, y, 'w4'); P.p(ex + (0 if e else 2), y + 2, 'w1')
    # a blank grave cross leaning on the wall, waiting for its name, and the spade at the corner
    for y in range(24, F + 1):
        x = 56 + (y - 24) // 12; P.p(x - 1, y, 'w0'); P.p(x, y, 'g4'); P.p(x + 1, y, 'g3'); P.p(x + 2, y, 'g1'); P.dark(x + 3, y, 2)
    P.r(53, 27, 9, 1, 'w0'); P.r(53, 28, 9, 1, 'g4'); P.r(53, 29, 9, 2, 'g3'); P.r(53, 31, 9, 1, 'w0'); P.p(57, 29, 'i0')
    for y in range(24, 41): P.p(64, y, 'w5'); P.p(65, y, 'w1')
    P.r(62, 23, 6, 1, 'w5'); P.r(62, 24, 6, 1, 'w2'); P.r(64, 24, 2, 1, 'w3')
    P.rows(62, 40, ['434433', '4.33.2', '444332', '443332', '443322', '.4332.', '.e32e.', '..ee..'], {'4': 's7', '3': 's5', '2': 's3', 'e': 'e3'})
    P.p(63, 41, 's5'); P.p(66, 41, 's4')
    return P

LET = 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789'
def out(P, **kw):
    P = {k: v for k, v in P.items() if v}; xs = [k[0] for k in P]; ys = [k[1] for k in P]; x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    use = sorted(set(P.values())); L = {c: LET[i] for i, c in enumerate(use)}
    return dict(pal={L[c]: C[c] for c in use}, rows=[''.join(L[P[(x, y)]] if (x, y) in P else '.' for x in range(x0, x1 + 1)) for y in range(y0, y1 + 1)], ox=x0, oy=y0, **kw)
SET = {'o3_maus_a': out(maus_a(), sh=[[3, 30, 48, 4]]), 'o3_maus_b': out(maus_b(), sh=[[3, 30, 48, 4]]),
       'o3_tower': out(tower(), sh=[[3, 45, 49, 5]]), 'o3_mouth': out(mouth(), sh=[[60, 46, 24, 4], [2, 46, 20, 3]]), 'o3_shack': out(shack(), sh=[[-3, 46, 70, 5]])}
# (x*7+y*3)%3 at the two spots: (16,10) -> 1, (27,15) -> 0
USE = {'mausoleum': ['o3_maus_b', 'o3_maus_a', 'o3_maus_b'], 'bell_tower': ['o3_tower'], 'crypt_mouth': ['o3_mouth'], 'shack': ['o3_shack']}
if __name__ == '__main__':
    with open(os.path.join(ROOT, 'js/data/o3_graveb.js'), 'w') as f:
        f.write("// OLD3 props, made by tools/old3/graveb.py (do not hand-edit). Format: see js/data/d1p_tables.js and d1Prop in js/area.js.\n'use strict';\n")
        for n, t in SET.items(): f.write('D1SET[%s]=%s;\n' % (json.dumps(n), json.dumps(t, separators=(',', ':'))))
        for k, l in USE.items(): f.write('O3USE[%s]=%s;\n' % (json.dumps('graveyard/' + k), json.dumps(l)))
    if len(sys.argv) > 1:
        from PIL import Image
        ims = []
        for t in SET.values():
            im = Image.new('RGB', (len(t['rows'][0]) + 4, len(t['rows']) + 4), (44, 46, 38))
            for y, r in enumerate(t['rows']):
                for x, c in enumerate(r):
                    if c != '.': im.putpixel((x + 2, y + 2), tuple(int(t['pal'][c][i:i + 2], 16) for i in (1, 3, 5)))
            ims.append(im)
        sh = Image.new('RGB', (sum(i.width for i in ims), max(i.height for i in ims)), (44, 46, 38)); x = 0
        for i in ims: sh.paste(i, (x, sh.height - i.height)); x += i.width
        sh.resize((sh.width * 5, sh.height * 5), 0).save(sys.argv[1])
