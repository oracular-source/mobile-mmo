"""CHDOOR1 (Art 2, Dec 20; owner: "another pass at the ... chapel dungeon entrance in the chapel area"): the Ruined Chapel, whose
front door is Dungeon 1, as a pixel picture at game size. Same 7x9 footprint, door, tower and lit window as the code-drawn one.
Run: python3 tools/chapel2/draw.py -> js/data/chapel2.js + out/chapel2.png. 0,0 = footprint top-left; the front stands on y 143.
Light top left; each material's dark edge is its own colour (no black outline).
THE DOOR: a pointed stone portal, three recessed arches, a carved eye over it painted by the cult; the left leaf still shut, the
right one hanging open on a stair going down, ember light coming up it; two worn steps."""
import math, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'tools')); sys.path.insert(0, os.path.join(ROOT, 'tools/sink2'))
import picdata
from draw import hx, ah
C = {k: hx(v) for k, v in dict(
    s6='#a3a0a6', s5='#84828c', s4='#6a6872', s3='#55535f', s2='#423f4c', s1='#302c39', s0='#201d29',
    r5='#6b5c62', r4='#57494f', r3='#46393f', r2='#372c33', r1='#282028', r0='#1a151c',
    k='#0b090e', w5='#7a5a40', w4='#5f4432', w3='#483226', w2='#33231e', w1='#211718', i1='#25222e', i2='#3f3c4c', i3='#6a6778',
    g1='#c08a34', g2='#ffd070', g3='#fff0c8', m1='#2c3f2a', m2='#3f5736', m3='#587545',
    e1='#3a1a16', e2='#6b2c18', e3='#b4561f', e4='#ff9a48', p1='#5c1f22', p2='#8e2f2a').items()}
P = {}
def p(x, y, c): P[(int(x), int(y))] = C[c]
def r(x, y, w, h, c):
    for j in range(h):
        for i in range(w): p(x + i, y + j, c)
S = ['s0', 's1', 's2', 's3', 's4', 's5', 's6']
def wall(inside, x0, x1, y0, y1, base=3, seed=0, h=5):
    """Coursed stone: every course its own run of widths, a lit top-left on each stone, a dark joint, odd stones a shade off."""
    for y in range(y0, y1 + 1):
        c = (y - y0) // h; f = (y - y0) % h
        x = x0 - int(ah(c, 1, seed) * 6); n = 0
        while x <= x1:
            w = 6 + int(ah(c, n, seed + 2) * 5); t = ah(c, n, seed + 3); b = base + (1 if t > 0.82 else -1 if t < 0.2 else 0)
            for i in range(w):
                xx = x + i
                if xx < x0 or xx > x1 or not inside(xx, y): continue
                v = b - 2 if f == h - 1 or i == w - 1 else b + 1 if f == 0 or i == 0 else b
                if (y1 - y) < 10 and ah(xx // 2, y // 2, seed + 5) < 0.3: v -= 1      # damp at the foot
                p(xx, y, S[max(0, min(6, v))])
            x += w; n += 1
def slates(inside, x0, x1, y0, y1, shade, seed=0):
    R = ['r0', 'r1', 'r2', 'r3', 'r4', 'r5']
    for y in range(y0, y1 + 1):
        c = (y - y0) // 4; f = (y - y0) % 4; x = x0 - int(ah(c, 7, seed) * 5); n = 0
        while x <= x1:
            w = 4 + int(ah(c, n, seed + 1) * 4); t = ah(c, n, seed + 2)
            for i in range(w):
                xx = x + i
                if xx < x0 or xx > x1 or not inside(xx, y): continue
                v = shade(xx, y) + (0.8 if t > 0.85 else -0.8 if t < 0.12 else 0)
                v += 1 if f == 0 else -1.2 if f == 3 else -0.7 if i == w - 1 else 0
                p(xx, y, R[max(0, min(5, int(round(v))))])
            x += w; n += 1
FY, MID = 143, 56
def arch(cx, w, top, spring, x, y):  # a pointed arch, w = half width
    if abs(x - cx) > w or y < top: return False
    if y >= spring: return True
    t = (spring - y) / (spring - top); return abs(x - cx) <= w * (1 - t ** 2.3) + 0.3
def draw():
    # ---- the nave roof running back north, ridge in the middle, shingle courses, two holes with rafters, moss
    slates(lambda x, y: 4 <= x <= 108, 4, 108, 6, 110, lambda x, y: (3.6 - 0.018 * (x - 4) if x < MID else 2.1) - 0.006 * (y - 6), 10)
    for x in (4, 5, 107, 108): 
        for y in range(6, 111): p(x, y, 'r4' if x == 4 else 'r1' if x == 5 else 'r0')
    r(4, 5, 105, 1, 'r1')
    for y in range(6, 60): p(MID - 1, y, 'r5'); p(MID, y, 'r4'); p(MID + 1, y, 'r1')
    for hx_, hy, rw, rh, sd in ((85, 36, 11, 8, 1), (24, 66, 9, 7, 2)):
        for y in range(-rh - 1, rh + 2):
            for x in range(-rw - 1, rw + 2):
                q = math.hypot(x / rw, y / rh) + 0.35 * (ah(x // 3, y // 3, sd) - 0.5)
                if q < 1: p(hx_ + x, hy + y, 'w3' if x % 6 == 1 else 'w2' if x % 6 == 2 else 'w2' if y == 1 else 'k')
                elif q < 1.14: p(hx_ + x, hy + y, 'r4' if y > 0 else 'r0')
    for x, y, n in ((12, 98, 9), (70, 92, 8), (95, 80, 7), (40, 30, 5), (98, 100, 9)):
        for i in range(n * 3): p(x + int(ah(i, 1, x) * n), y + int(ah(i, 2, x) * 4), 'm1' if ah(i, 3, x) < .5 else 'm2')
    # ---- the front wall under its gable, with coping stones along the slopes
    gy = lambda x: 109 - (52 - abs(x - MID)) * 0.46
    ins = lambda x, y: 4 <= x <= 108 and y >= gy(x)
    for x in range(4, 109):
        for k in range(1, 4): p(x, gy(x) - k + 6, 'r0')
    wall(ins, 4, 108, 84, FY, 3, 20)
    for x in range(2, 111):
        y = int(gy(min(108, max(4, x)))); j = (x // 7) % 2
        for k, c in enumerate(('s6', 's5', 's4', 's1')): p(x, y - 2 + k, 's3' if x % 7 == 0 and k < 3 else c if x < MID else {'s6': 's5', 's5': 's4', 's4': 's3', 's1': 's0'}[c])
    # buttresses at the corners: sloped cap, lit left face
    for bx in (0, 101):
        for y in range(106, FY + 1):
            for x in range(bx, bx + 11):
                if y < 112 and x - bx > (y - 105) * 2 and bx == 0: continue
                if y < 112 and (bx + 10 - x) > (y - 105) * 2 and bx: continue
                joint = (y - 106) % 6 == 5 or (x - bx == (5 if ((y - 106) // 6) % 2 else 8))
                v = 5 if x - bx < 2 else 4 if x - bx < 7 else 2
                if y < 113: v += 1
                p(x, y, S[max(0, min(6, v - (2 if joint else 0) - (1 if x - bx == 10 else 0)))])
    # two lancet windows, their glass gone, one bar of tracery left in the left one
    for wx in (23, 89):
        for y in range(104, 133):
            for x in range(wx - 6, wx + 7):
                if arch(wx, 5, 105, 114, x, y) and y < 131: p(x, y, 's5' if x < wx else 's2')
                if arch(wx, 3, 108, 115, x, y) and y < 130: p(x, y, 'k')
        r(wx - 6, 130, 13, 2, 's5'); r(wx - 6, 132, 13, 1, 's1')
    r(23, 109, 1, 21, 's2'); r(20, 119, 7, 1, 's2'); p(87, 129, 's3'); p(88, 129, 's2'); p(90, 128, 's2')
    r(87, 112, 1, 4, 's2'); r(20, 128, 2, 2, 's2')
    # ivy up the east side, thick at the foot
    for i in range(210):
        t = ah(i, 1, 60); y = FY - int(t * 40); x = 99 + int(6 * math.sin(y * .22) + (ah(i, 2, 60) - .5) * 9 * (1.1 - t)); p(x, y, ('m1', 'm2', 'm1', 'm3')[i % 4] if ah(i, 3, 60) < .8 else 'm1')
    # ---- the tower over the door
    tx0, tx1, tt = 40, 72, 43
    for y in range(tt, FY): p(tx1 + 1, y, 's0'); p(tx1 + 2, y, 's0') if y > 90 else None
    wall(lambda x, y: True, tx0, tx1, tt, FY, 4, 30)
    for y in range(tt, FY + 1):
        c = ((y - tt) // 5) % 2
        for x in range(tx0, tx0 + (6 if c else 4)): p(x, y, 's3' if (y - tt) % 5 == 4 else 's6' if x == tx0 or (y - tt) % 5 == 0 else 's5')
        for x in range(tx1 - (5 if c else 3), tx1 + 1): p(x, y, 's1' if (y - tt) % 5 == 4 or x == tx1 else 's3' if (y - tt) % 5 == 0 else 's2')
    for y in (86, 41):                                               # string course and cornice
        r(tx0 - 2, y, 37, 1, 's6'); r(tx0 - 2, y + 1, 37, 2, 's4'); r(tx0 - 1, y + 3, 35, 1, 's0')
        for x in range(tx0 + 4, tx1, 7): p(x, y + 1, 's2'); p(x, y + 2, 's2')
    for x in range(tx0, tx1, 4): r(x, 45, 2, 2, 's5'); r(x, 47, 2, 1, 's1')       # little corbels
    # spire: shingled, patched, its iron cross knocked crooked
    sp = lambda x, y: abs(x - MID) <= 17 * (y + 12) / 52
    slates(sp, 38, 74, -12, 40, lambda x, y: 4.2 - 0.35 * max(0, (x - MID) / max(1, (y + 14) / 9)) * 1.6 - (1.0 if x > MID else 0), 40)
    for y in range(-12, 41):
        h = 17 * (y + 12) / 52; p(MID - h, y, 'r5'); p(MID + h, y, 'r0')
    for dx, dy in ((8, 22), (9, 22), (10, 23), (8, 23), (9, 24), (-5, 30), (-6, 30), (-5, 31)): p(MID + dx, dy, 'k')
    for k in range(9): p(MID + (k // 4), -13 - k, 'i3' if k > 5 else 'i2')
    for k in range(-3, 4): p(MID + 1 + k, -18 + (k > 1) - (k < -1), 'i2' if k > -2 else 'i3')
    # the lit window: gold lancet, stone surround, lead bars
    for y in range(50, 74):
        for x in range(46, 67):
            if arch(MID, 8, 50, 60, x, y) and y < 73: p(x, y, 's6' if x < MID - 3 else 's4' if x < MID + 4 else 's3')
            if arch(MID, 6, 52, 60, x, y) and y < 72: p(x, y, 'i1')
            if arch(MID, 5, 53, 60, x, y) and y < 71: p(x, y, 'g1' if x == MID or y in (61, 66) else 'g3' if x < MID and y < 60 else 'g2')
    r(46, 72, 21, 1, 's6'); r(46, 73, 21, 1, 's1')
    # the belfry slot below it, beam and a frayed rope
    r(48, 76, 17, 9, 's2'); r(49, 77, 15, 8, 'k'); r(49, 78, 15, 2, 'w3'); r(49, 78, 15, 1, 'w4'); r(57, 80, 1, 3, 'w5'); p(58, 83, 'w4')
    # ---- the portal: three pointed arches stepping in, voussoirs, a carved eye over the door
    top, spr = 91, 113
    orders = ((19, 0), (16, 4), (13, 8))
    inO = lambda o, x, y: arch(MID, orders[o][0], top + orders[o][1], spr, x, y)
    vo = lambda x, y: int((math.atan2(spr - y, abs(x - MID) + 0.01) if y < spr else -(y - spr) / 7) * 4.2 + 60)
    for y in range(top - 1, FY + 1):
        for x in range(36, 77):
            o = 2 if inO(2, x, y) else 1 if inO(1, x, y) else 0 if inO(0, x, y) else -1
            if o < 0: continue
            ix = x + (1 if x < MID else -1 if x > MID else 0)
            v = (5 if x <= MID else 4) - o
            if not (inO(o, x, y - 1) and inO(o, 2 * x - ix, y)): v += 1 if x <= MID else 0      # the band's lit outer edge
            if o < 2 and (inO(o + 1, ix, y) or inO(o + 1, x, y + 1)): v = 0                    # deep line where the next arch steps in
            elif vo(x, y) != vo(x, y + 1): v -= 2                                             # joints between the arch stones
            p(x, y, S[max(0, min(6, v))])
            if o == 0 and not inO(0, 2 * x - ix, y - 1) and y < spr: p(2 * x - ix, y - 1, 's0')
    for x0, c in ((37, 's6'), (69, 's4')): r(x0, spr - 1, 7, 3, c); r(x0, spr + 2, 7, 1, 's0'); r(x0, FY - 5, 7, 5, 's5' if x0 < 50 else 's3'); r(x0, FY - 6, 7, 1, c)
    inn = lambda x, y: arch(MID, 10.4, top + 11, spr, x, y)
    for y in range(top + 10, FY + 1):
        for x in range(44, 69):
            if inn(x, y): p(x, y, 'k')
    # tympanum: a slab over the door with the watching eye, daubed over in the cult's red
    for y in range(top + 11, 116):
        for x in range(45, 68):
            if inn(x, y): p(x, y, 's3' if x < MID + 3 else 's2')
    r(46, 115, 21, 1, 's5'); r(46, 116, 21, 1, 's0')
    for x in range(-7, 8):
        h = 3.6 * math.cos(x / 7.6 * 1.57)
        for y in range(-4, 5):
            if abs(y) <= h: p(MID + x, 110 + y, 's6' if abs(x) + abs(y) < 7 else 's5')
            elif abs(y) <= h + 1: p(MID + x, 110 + y, 'p2' if y < 0 else 'p1')
    r(55, 107, 3, 7, 'k'); r(54, 108, 5, 5, 'k'); p(55, 109, 's6')
    for x, y, l in ((50, 113, 4), (57, 115, 3), (62, 113, 5)): r(x, y, 1, l, 'p2'); p(x, y + l, 'p1')
    # through the gap: a stair going down, each step a little darker, ember light from below
    for y in range(117, FY):
        for x in range(57, 67): p(x, y, 'e1' if y > 128 else 'k')
    for k, (y, c, d) in enumerate(((139, 's3', 's1'), (135, 'e2', 's0'), (131, 'e3', 'e1'), (128, 'e4', 'e2'))):
        r(57 + 0, y, 10 - k, 1, c); r(57, y + 1, 10 - k, 3 if k < 3 else 2, d)
    for x, y in ((59, 126), (62, 125), (60, 124), (63, 127), (61, 122)): p(x, y, 'e3' if y < 126 else 'e4')
    # left leaf shut: heavy planks, iron straps with curled ends, studs; right leaf hanging open, seen edge-on
    for y in range(117, FY):
        for x in range(46, 57):
            i = x - 46; c = 'w1' if i % 4 == 3 else 'w4' if i % 4 == 0 else 'w3'
            if ah(x, y // 5, 70) < .14: c = 'w2'
            p(x, y, 'e2' if x == 56 and y > 122 else c)
    for y in (121, 129, 137):
        r(46, y, 9, 2, 'i2'); r(46, y, 9, 1, 'i3'); r(46, y + 2, 9, 1, 'w1'); p(47, y, 's6'); p(51, y, 's6'); p(55, y + 1, 'i2')
    r(53, 125, 2, 3, 'g1'); p(53, 125, 'g2')
    for y in range(117, FY + 1):
        o = (y - 117) // 9; 
        for x in range(64, 67): p(x, y, ('w4', 'w3', 'w1')[x - 64] if y % 8 not in (4, 5) else 'i2')
        p(63, y, 'w5' if y > 126 else 'w2')
    # two worn steps, chipped, light spilling over them
    for k, (x0, x1, y) in enumerate(((42, 70, FY - 1), (39, 73, FY + 2))):
        for x in range(x0, x1 + 1):
            dip = 1 if abs(x - MID) < 6 else 0; glow = 57 <= x <= 65
            p(x, y + dip, 'e3' if glow and not k else 's5' if x < MID + 8 else 's4')
            p(x, y + 1 + dip, 's4'); p(x, y + 2, 's1') if not dip else p(x, y + 2 + dip - 1, 's3')
            if (x + 3 * k) % 9 == 0: p(x, y + 1, 's1')
    # rubble and grass at the foot
    for i in range(16):
        x = 12 + int(ah(i, 1, 80) * 88)
        if 36 < x < 76: continue
        w = 2 + int(ah(i, 2, 80) * 3); r(x, FY - 1, w, 2, 's3'); r(x, FY - 1, w - 1, 1, 's5'); r(x, FY + 1, w, 1, 's0')
    return P
if __name__ == '__main__':
    draw(); from PIL import Image
    xs = [k[0] for k in P]; ys = [k[1] for k in P]; x0, y0 = min(xs), min(ys)
    im = Image.new('RGBA', (max(xs) - x0 + 1, max(ys) - y0 + 1), (0, 0, 0, 0))
    for (x, y), c in P.items(): im.putpixel((x - x0, y - y0), c)
    os.makedirs(os.path.join(ROOT, 'out'), exist_ok=True)
    bg = Image.new('RGBA', im.size, (46, 45, 46, 255)); bg.alpha_composite(im); bg.resize((im.width * 6, im.height * 6), 0).save(os.path.join(ROOT, 'out/chapel2.png'))
    im.save(os.path.join(ROOT, 'out/chapel2-raw.png')); print(im.size, -x0, -y0)
    open(os.path.join(ROOT, 'js', 'data', 'chapel2.js'), 'w').write(picdata.js('CHAPEL2', {'chapel': picdata.encode(P)}, "The Ruined Chapel as a picture (CHDOOR1 draft, shown with ?chapel2=A), written by tools/chapel2/draw.py. Do not edit by hand."))
