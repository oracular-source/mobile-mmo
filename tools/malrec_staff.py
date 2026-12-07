#!/usr/bin/env python3
"""Brother Malrec's floating staff (Art 2, v0.336; owner Dec 6, card 0e; round 2 the same night).

Owner: he is a hollow robe; nothing holds the staff. Round 1 raised the empty sleeve "as if holding it up" with the
Force; round 2 (owner: it didn't read): **arms down**, just a big hooded figure, the old hanging cuff cleared so the
sleeve ends at his side, and the staff hovers beside him with a slow bob, longer so the crook shows whole. In his swing
and casts the body doesn't move at all: tools/malrec_wire.py keeps his standing body and only the staff moves (his eye
looks up at it on the wind-up and down on the strike). While he prays the staff lies on the floor (lie, tilt below).

strip(rows, ax, by, calm) takes the staff (wood 's'/'S') out of a frame and returns (rows, st):
  st = {'r': patch rows (the staff with a fresh outline all round, so a crook at the canvas edge is no longer cut off),
        'x', 'y': the patch's top-left relative to his feet and middle column (x forward, y up negative)}
  The staff is moved just far enough that its outline never touches what used to grip it (the sleeve cuff), leaving a
  one-pixel gap; standing frames (calm) keep clear of the whole body, so it truly floats.
raise_arm(rows) redraws his standing sleeve raised (cuff with a gold rim, dark opening, no hand) on the calm frames,
following the frame's bob (found from the hood's eye row).
Used by tools/malrec_wire.py; run directly it does the entrance frames in js/data/malrec_entrance.js in place:
  python3 tools/malrec_staff.py
"""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import malrec_eye

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
WOOD = set('sS')
LONGER = 2        # owner: the staff a bit longer so the crook shows whole (rows added under the crook, upright staffs)
HOVER = 2         # calm frames: the floating staff's foot rides this many pixels above the floor
STAND_EYE_ROW = 9  # the stand frame's eye row (malrec_eye.find), to follow each calm frame's bob
# The raised sleeve, drawn on the stand frame (staff and lantern already out): (row, first column, pixels; ' ' = keep).
ARM = [(7, 21, 'kk'), (8, 20, 'kyyk'), (9, 18, 'kLyhyk'), (10, 17, 'kLByyk'), (11, 18, 'LBBk'), (12, 18, 'LBk'),
       (13, 19, 'Bk')]
# The old hanging sleeve's cuff (and the fist on the shaft) on the stand frame: cleared.
ARM_CLEAR = [(15, 21, 'k...'), (16, 21, 'k...'), (17, 22, 'k..')]


def body_px(c):
    return c not in '.k' and c not in WOOD


def hanging(rows):
    """True if a frame still has the standing pose's hanging sleeve with the fist on the shaft (the first frames of a
    cast or his death): those get the raised sleeve too, so nothing jumps between standing and the move."""
    f = malrec_eye.find(rows)
    if not f:
        return False
    dx, dy = f[0], f[1] - STAND_EYE_ROW
    y = 15 + dy
    return 0 <= y < len(rows) and rows[y][23 + dx:25 + dx] == 'ww'


CHEST = 'kLLLBBkBBByXyBBBBBk'  # the stand frame's row 13 (shoulders and the top of the stole), at column 1


def raise_arm(rows, by_chest=False):  # name kept; round 2 only clears the hanging cuff (arms down)
    """Paint the raised sleeve on a calm (standing/idle/walk) frame, shifted by the frame's bob (found from the hood's
    eye row, or with by_chest from his chest row: the entrance frames, where the eye is shut or bowed)."""
    f = malrec_eye.find(rows)
    ox, dy = (f[0], f[1] - STAND_EYE_ROW) if f else (0, 0)
    if by_chest:
        y = next((y for y, r in enumerate(rows) if r.find(CHEST) == 1), None)
        if y is None:
            return rows
        ox, dy = 0, y - 13
    R = [list(r) for r in rows]
    for y, x0, s in ARM_CLEAR:  # owner Dec 6: arms down, the raised sleeve didn't read (ARM kept only for reference)
        for i, c in enumerate(s):
            Y, X = y + dy, x0 + i + ox
            if c != ' ' and 0 <= Y < len(R) and 0 <= X < len(R[0]) and R[Y][X] not in WOOD:
                R[Y][X] = c
    for y in range(len(R)):  # the fist on the shaft goes with the staff
        for x in range(len(R[0])):
            if R[y][x] in 'wv':
                R[y][x] = '.'
    return [''.join(r) for r in R]


def outline(cells):
    """A patch {(x,y): c} with a black outline round every wood pixel (8 neighbours), so nothing is cut off."""
    P = dict(cells)
    for (x, y) in list(cells):
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                q = (x + dx, y + dy)
                if q not in P:
                    P[q] = 'k'
    return P


def mend(wood):
    """The fist used to cover a stretch of the shaft: join the staff's pieces back up with a straight line of wood."""
    wood = dict(wood)
    def comps():
        left, out = set(wood), []
        while left:
            st = [left.pop()]; c = set(st)
            while st:
                x, y = st.pop()
                for dx in (-1, 0, 1):
                    for dy in (-1, 0, 1):
                        q = (x + dx, y + dy)
                        if q in left:
                            left.discard(q); c.add(q); st.append(q)
            out.append(c)
        return sorted(out, key=len, reverse=True)
    C = comps()
    while len(C) > 1:
        a, b = min(((p, q) for p in C[0] for q in C[1]), key=lambda pq: max(abs(pq[0][0] - pq[1][0]), abs(pq[0][1] - pq[1][1])))
        n = max(abs(a[0] - b[0]), abs(a[1] - b[1]))
        for i in range(1, n):
            wood[(round(a[0] + (b[0] - a[0]) * i / n), round(a[1] + (b[1] - a[1]) * i / n))] = 's'
        C = comps()
    return wood


def lengthen(wood):
    """Upright staff: add LONGER rows of shaft just under the crook (everything above moves up)."""
    xs = [x for x, y in wood]
    ys = sorted({y for x, y in wood})
    shaft = [y for y in ys if sum(1 for x, yy in wood if yy == y) == 1]
    if not shaft or max(xs) - min(xs) > 6:
        return wood
    sx = [x for x, y in wood if y in shaft]
    if max(sx) - min(sx) > 1:  # leaning: leave it
        return wood
    top = min(shaft)  # first shaft row under the crook
    out = {}
    for (x, y), c in wood.items():
        out[(x, y - LONGER if y < top else y)] = c
    col = [x for x, y in wood if y == top][0]
    for i in range(LONGER):
        out[(col, top - 1 - i)] = wood[(col, top)]
    return out


def strip(rows, ax, by, calm=False):
    R = [list(r) for r in rows]
    H, W = len(R), len(R[0])
    wood = {(x, y): R[y][x] for y in range(H) for x in range(W) if R[y][x] in WOOD}
    if not wood:
        return rows, None
    # what touched the staff (the old grip): body pixels next to it
    grip = {(x + dx, y + dy) for (x, y) in wood for dx in (-1, 0, 1) for dy in (-1, 0, 1)
            if 0 <= y + dy < H and 0 <= x + dx < W and body_px(R[y + dy][x + dx])}
    for (x, y) in wood:
        R[y][x] = '.'
    # the staff's own outline: black pixels left with no body pixel beside them
    for y in range(H):
        for x in range(W):
            if R[y][x] == 'k' and not any(body_px(R[j][i]) for j in range(max(0, y - 1), min(H, y + 2))
                                          for i in range(max(0, x - 1), min(W, x + 2))):
                R[y][x] = '.'
    wood = mend(wood)
    if calm:
        wood = lengthen(wood)
    P = outline(wood)
    solid = {(x, y) for y in range(H) for x in range(W) if R[y][x] != '.'} if calm else grip

    def clear(dx, dy):  # no staff pixel on, or beside (4 ways), anything it must keep clear of
        for (x, y) in P:
            for ex, ey in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
                if (x + dx + ex, y + dy + ey) in solid:
                    return False
        return True
    lift = -HOVER if calm else 0
    best = None
    for d in range(0, 7):  # nearest spot first; forward (away from his body) wins ties, then up
        for dx, dy in sorted({(a, b) for a in range(-d, d + 1) for b in range(-d, d + 1) if max(abs(a), abs(b)) == d},
                             key=lambda q: (-q[0], abs(q[1]), q[1])):
            if clear(dx, dy + lift):
                best = (dx, dy + lift)
                break
        if best:
            break
    if not best:
        best = (0, lift)
    dx, dy = best
    xs = [x for x, y in P]
    ys = [y for x, y in P]
    X0, Y0 = min(xs), min(ys)
    pr = [''.join(P.get((x, y), '.') for x in range(X0, max(xs) + 1)) for y in range(Y0, max(ys) + 1)]
    st = {'r': pr, 'x': X0 + dx - ax, 'y': Y0 + dy - H + by, 'd': [dx, dy]}
    return [''.join(r) for r in R], st


def turned(st, deg):
    """The upright staff patch st turned deg degrees clockwise about its foot (-90 = lying on the floor, crook toward
    him), rebuilt pixel by pixel with a fresh outline; x/y keep the foot where it was, bottom on the floor line."""
    import math
    R = st['r']
    wood = {(x, y): c for y, r in enumerate(R) for x, c in enumerate(r) if c in WOOD}
    fx = sum(x for x, y in wood if y == max(yy for _, yy in wood)) / max(1, sum(1 for x, y in wood if y == max(yy for _, yy in wood)))
    fy = max(y for _, y in wood)
    a = math.radians(deg); ca, sa = math.cos(a), math.sin(a)
    out = {}
    for (x, y), c in wood.items():
        dx, dy = x - fx, y - fy
        out[(round(fx + dx * ca - dy * sa), round(fy + dx * sa + dy * ca))] = c
    out = mend(out)
    P = outline(out)
    xs = [x for x, y in P]; ys = [y for x, y in P]
    X0, Y0 = min(xs), min(ys)
    pr = [''.join(P.get((x, y), '.') for x in range(X0, max(xs) + 1)) for y in range(Y0, max(ys) + 1)]
    return {'r': pr, 'x': st['x'] + X0, 'y': -len(pr) + 1}


def turn_about(st, deg, piv=0.5, dx=0, dy=0):
    """The upright staff patch st turned deg degrees clockwise (forward, for him facing right) about a point piv of the
    way down from its crook (0.5 = its middle: a floating staff spins like a baton), then moved dx, dy. Rebuilt pixel by
    pixel with a fresh outline; x/y relative to his feet and middle column like st."""
    import math
    R = st['r']
    wood = {(x, y): c for y, r in enumerate(R) for x, c in enumerate(r) if c in WOOD}
    ys = [y for _, y in wood]
    py = min(ys) + (max(ys) - min(ys)) * piv
    col = [x for x, y in wood if abs(y - py) < 1.5]
    px = sum(col) / len(col)
    a = math.radians(deg); ca, sa = math.cos(a), math.sin(a)
    out = {}
    for (x, y), c in wood.items():
        u, v = x - px, y - py
        out[(round(px + u * ca - v * sa), round(py + u * sa + v * ca))] = c
    out = mend(out)
    P = outline(out)
    xs = [x for x, y in P]; ys2 = [y for x, y in P]
    X0, Y0 = min(xs), min(ys2)
    pr = [''.join(P.get((x, y), '.') for x in range(X0, max(xs) + 1)) for y in range(Y0, max(ys2) + 1)]
    return {'r': pr, 'x': st['x'] + X0 + dx, 'y': st['y'] + Y0 + dy}


# His swing with nothing holding the staff (owner Dec 6, round 3: the drafted arm swing threw the staff off screen):
# the floating staff rises and leans back over his head on the wind-up, holds, then turns over the top like a baton so
# the crook comes down in front of him on the target (passing over his hood), and settles back beside him. (degrees forward, pivot, dx, dy) per swing frame.
# Round 4 (owner Dec 6, 21:10): it cracked down too fast and the 85-degree smear read upside down for a frame, so the
# strike now has two in-between pictures (smear0 coming up over his head, smear leaning forward high above it) and the
# hit stops at 110 degrees (was 115). Dec 7 (owner: it wasn't landing where it should): checked against your real spot
# (Malrec stops reach 20 px off you, no lunge), the crook now comes down on your head; the shaft passes behind his hood.
SWING = {'wind': (-30, 0.5, -2, -6), 'wind2': (-60, 0.5, -6, -12), 'smear0': (-25, 0.5, -4, -18), 'smear': (35, 0.5, 2, -18),
         'hit': (110, 0.5, -4, -6), 'rec': (25, 0.5, 4, -5)}  # leans back, up over his head, forward over the top, crook down in front, settles


def entrance():
    """The entrance frames in js/data/malrec_entrance.js, in place: the raised sleeve (found from his chest row), the
    staff out (st on each frame, floating clear of the whole body) and the lantern moved with it (lp)."""
    P = os.path.join(ROOT, 'js', 'data', 'malrec_entrance.js')
    src = open(P).read()
    ax = int(re.search(r'\bax:(\d+)', src).group(1))
    out, n = [], 0
    for line in src.split('\n'):
        m = re.match(r'(\s*\{t:[^,]+,stage:\d+,lamp:\d+,)(.*?)rows:(\[.*?\])(\}.*)$', line)
        if m and 'st:' not in m.group(2):
            rows = raise_arm(json.loads(m.group(3)), by_chest=True)
            r2, st = strip(rows, ax, 0, calm=True)
            mid = m.group(2)
            if st:  # the lantern moves with the staff so it still hangs beside the crook
                mid = re.sub(r'lp:\[(-?\d+),', lambda q: 'lp:[%d,' % (int(q.group(1)) + st['d'][0]), mid, count=1)
                mid += 'st:' + json.dumps(st, separators=(',', ':')) + ','
            line = m.group(1) + mid + 'rows:' + json.dumps(r2) + m.group(4)
            n += 1
        out.append(line)
    src = '\n'.join(out)
    st0 = json.loads(re.search(r'st:(\{.*?\}),rows:', src).group(1))  # the first prayer frame's (upright) staff
    # turned back over the foot (counter-clockwise): lying on the floor in front of him, crook to the left, hook up
    lie, tilt = turned(st0, -90), turned(st0, -45)
    turn = [turned(st0, a) for a in range(-80, 0, 10)]  # round 3: it swings up slowly, one picture per 10 degrees
    src = re.sub(r'stLie:\{.*?\},stTilt:\{.*?\},(stTurn:\[.*?\]\],)?', '', src)
    src = src.replace('glow:24,', 'glow:24,stLie:' + json.dumps(lie, separators=(',', ':')) + ',stTilt:' +
                      json.dumps(tilt, separators=(',', ':')) + ',stTurn:[' +
                      ','.join(json.dumps(t, separators=(',', ':')) for t in turn) + '],', 1)
    open(P, 'w').write(src)
    print('entrance: staff out of %d frames, lying/tilted staff added' % n)


if __name__ == '__main__':
    entrance()
