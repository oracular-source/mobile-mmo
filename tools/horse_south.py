"""Horse, SOUTH view (walking toward the camera), draft. Same horse as tools/horse_draft.py (side view, owner-approved),
seen from the front and a little above (3/4 top-down): long face foreshortened toward us with the ears up top, the
forelock and eyes on the sides of the head, the neck and mane rising behind it, a broad chest, the barrel a little wider
behind it, two front legs and the two hind legs peeking out behind them (darker, a row higher: further away).
python3 tools/horse_south.py -> /tmp/h2/south/ (GIF clips at true speed, a still sheet of every frame, grids.json)"""
import json, os, sys
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import horse_draft as hd

W, H = 21, 26          # grid; horse centred on column 10, hoof outline on row 25 (same height as the side horse)
K = '#0b0a0f'
COATS, TACK = hd.COATS, hd.TACK
WALK_BY, TROT_BY, WALK_HY = hd.WALK_BY, hd.TROT_BY, hd.WALK_HY

# The head, drawn by hand (columns 7..13 of the grid, rows from the ear tips down). Letters: L light, C base, c shade,
# d deep, M mane, m mane light, n muzzle, k black (eye / nostril), b blaze (chestnut only; other coats get C), e ear inside
HEAD = [
    ".L...L.",   # ear tips, pricked up
    ".Le.eL.",   # ears, dark inside
    ".LMmML.",   # poll, forelock between the ears
    ".CLMLC.",   # forehead (faces up: lit)
    "CkLbLkC",   # eyes on the sides, the widest part of the head
    ".cCbCc.",   # cheeks
    "..CbC..",   # the long narrow face, foreshortened
    "..CbC..",
    "..cbc..",
    "..nbn..",   # muzzle
    "..kbk..",   # nostrils
    "..nnn..",   # chin
]
HX = 7                 # head column offset
HY = 1                 # head row offset in the shapes below
OY = 1                 # everything above the hooves sits a row lower, so the ears keep their outline when the trot lifts the body

def ellipse(cx, cy, rx, ry):
    return {(x, y) for y in range(H) for x in range(W) if ((x + .5 - cx) / rx) ** 2 + ((y + .5 - cy) / ry) ** 2 <= 1}

# body parts (stand pose, before the bob)
BARREL = ellipse(10.5, 11.0, 6.3, 4.4)                # back seen from above and the sides of the barrel, cols 5..15
CHEST = ellipse(10.5, 13.0, 4.4, 4.2)                 # the broad chest in front, cols 6..14
NECK = {(x, y) for y in range(3, 10) for x in range(6, 15) if not (y < 6 and x in (6, 14))}
MANE = {(7, 3), (7, 4), (7, 5), (6, 6), (7, 6), (6, 7), (7, 7), (6, 8), (13, 3), (13, 4)}  # falls on the horse's right (our left)

# legs: (x of the left column, top row, hoof row, far?) ; front legs 2 wide, hind legs 2 wide further out and a row higher
LEGS = {'FL': (7, 16, 24, False), 'FR': (12, 16, 24, False), 'HL': (4, 15, 23, True), 'HR': (15, 15, 23, True)}

def ch_seam(by):
    ch = shift(CHEST, by); return {(x - 1, y) for (x, y) in ch if x == min(X for X, Y in ch if Y == y) and y >= 12 + by} | \
        {(x + 1, y) for (x, y) in ch if x == max(X for X, Y in ch if Y == y) and y >= 12 + by}

class Grid(list):
    """A frame (rows of hex colours or None) that also remembers which pixels are in front of a rider."""

def stamp(g, px, col):
    for x, y in px:
        if 0 <= x < W and 0 <= y < H: g[y][x] = col

def shift(px, dy): return {(x, y + dy) for x, y in px}

def frame(lift=None, by=0, hy=0, coat='chestnut', tack=None, ear=0):
    """One frame. lift: dict leg -> hoof lift in pixels (0 = on the ground). by: body bob, hy: extra head nod."""
    C = COATS[coat]; lift = lift or {}; g = [[None] * W for _ in range(H)]
    by += OY
    # far (hind) legs first: darker, peeking out behind the front legs
    def leg(name, near):
        x0, top, hoof, far = LEGS[name]; l = lift.get(name, 0)
        hy_ = hoof - l
        top_ = top + by
        upper = C['d'] if far else C['C']; lower = C['d'] if far else C['c']
        if C['s']: lower = C['s']
        rows = list(range(top_, hy_))
        for y in rows:
            k = (y - top_) / max(1, (hoof - top_))
            col = upper if k < 0.5 else lower
            if far: stamp(g, {(x0 + (1 if name == 'HL' else 0), y)}, col)   # thin and darker; no black notch near the top (owner, Nov 30: it read as clipped)
            else: stamp(g, {(x0, y), (x0 + 1, y)}, col)
        if far:
            hx = x0 + (1 if name == 'HL' else 0)
            stamp(g, {(hx, hy_)}, C['H'])
        else:
            stamp(g, {(x0, hy_), (x0 + 1, hy_)}, K if l >= 2 else C['H'])   # a lifted hoof shows its sole (dark)
            if l >= 2: stamp(g, {(x0, hy_ - 1), (x0 + 1, hy_ - 1)}, C['H'])
    leg('HL', False); leg('HR', False)
    # tail: hidden behind the horse in this view (a wisp at the side read as a stray pixel)
    # barrel: sides in shade, the back on top lit
    bar = shift(BARREL, by); stamp(g, bar, C['c'])
    for x in range(W):
        col = sorted(y for (X, y) in bar if X == x)
        if col:
            stamp(g, {(x, col[0])}, C['L'])
            if len(col) > 3: stamp(g, {(x, col[1])}, C['C'])
            stamp(g, {(x, col[-1])}, C['d'] if 6 <= x <= 14 else C['c'])
    for (x, y) in ch_seam(by): stamp(g, {(x, y)}, C['d'])          # the elbow: where the chest meets the barrel
    # no saddle from the front (owner, Nov 30: it's draped over the back, the rider hides it; only the side view shows it)
    # chest
    ch = shift(CHEST, by); stamp(g, ch, C['C'])
    for x in range(W):
        col = sorted(y for (X, y) in ch if X == x)
        if col:
            stamp(g, {(x, col[-1])}, C['c'])
            if len(col) > 5 and x not in (6, 14): stamp(g, {(x, col[-2])}, C['c'] if x in (7, 13, 10) else C['C'])
    stamp(g, shift({(10, 14), (10, 15), (10, 16)}, by), C['c'])            # the groove between the two halves of the chest
    stamp(g, shift({(6, 13), (6, 14), (14, 13), (14, 14)}, by), C['c'])  # chest rounds away at the sides
    # front legs over the chest bottom
    leg('FL', True); leg('FR', True)
    # neck behind the head, mane down our left side
    nk = shift(NECK, by + hy); stamp(g, nk, C['C'])
    for x in range(W):
        col = sorted(y for (X, y) in nk if X == x)
        if col: stamp(g, {(x, col[0])}, C['L'])
    stamp(g, shift({(14, y) for y in range(7, 12)}, by + hy), C['c'])   # far side of the neck in shade
    mn = shift(MANE, by + hy); stamp(g, mn, C['M']); stamp(g, {(x, y) for (x, y) in mn if (x + y) % 3 == 0}, C['Mh'])
    # head
    pal = dict(L=C['L'], C=C['C'], c=C['c'], d=C['d'], M=C['M'], m=C['Mh'], n=C['n'], k=K, b=C['b'] or C['C'], e=C['d'])
    for r, row in enumerate(HEAD):
        for i, ch_ in enumerate(row):
            if ch_ == '.': continue
            x, y = HX + i, HY + r + by + hy
            if ear and r == 0 and i in (1, 5): x += (-1 if i == 1 else 1) * (ear == 2)
            stamp(g, {(x, y)}, pal[ch_])
    hp = set()
    for r, row in enumerate(HEAD):
        for i, ch_ in enumerate(row):
            if ch_ != '.': hp.add((HX + i, HY + r + by + hy))
    for (x, y) in hp:     # the head's own outline, so the long face stands out against the neck and chest behind it
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            q = (x + dx, y + dy)
            if q not in hp and 0 <= q[0] < W and 0 <= q[1] < H and g[q[1]][q[0]] is not None and q[1] >= HY + 4 + by + hy: g[q[1]][q[0]] = K
    if tack: tack_bridle(g, by + hy, C)
    # outline
    out = [r[:] for r in g]
    for y in range(H):
        for x in range(W):
            if g[y][x] is None:
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    X, Y = x + dx, y + dy
                    if 0 <= X < W and 0 <= Y < H and g[Y][X] not in (None, K):
                        out[y][x] = K; break
    # the parts closer to the camera than a rider (neck, mane, head) with their outline, for rider_frame
    fr = nk | mn | hp
    front = fr | {(x + dx, y + dy) for (x, y) in fr for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))
                  if 0 <= x + dx < W and 0 <= y + dy < H and out[y + dy][x + dx] == K}
    res = Grid(out); res.front = front; res.by = by
    return res

def tack_blanket(g, bar, by):
    """Saddle blanket showing on both sides of the back (purple, a gold edge along the bottom); the rider covers the seat."""
    T = TACK
    for (x, y) in bar:
        if x <= 6 or x >= 14:
            if by + 8 <= y <= by + 11: stamp(g, {(x, y)}, T['blanket'])
            elif y == by + 12: stamp(g, {(x, y)}, T['trim'])
    for x in range(7, 14): stamp(g, {(x, by + 7)}, T['seat'])   # the seat's back edge, mostly hidden behind the neck

def tack_bridle(g, d, C):
    """Browband across the forehead (under the forelock), cheek pieces, a noseband, the bit rings at both mouth corners."""
    T = TACK; y0 = HY + d
    for x in (8, 9, 11, 12): stamp(g, {(x, y0 + 3)}, T['strap'])           # browband, the forelock falls over its middle
    stamp(g, {(8, y0 + 5), (12, y0 + 5)}, T['strap'])                         # cheek pieces down the sides of the face
    stamp(g, {(9, y0 + 6), (11, y0 + 6), (9, y0 + 7), (11, y0 + 7)}, T['strap'])
    for x in (9, 10, 11): stamp(g, {(x, y0 + 8)}, T['strap'])                 # noseband
    stamp(g, {(8, y0 + 10), (12, y0 + 10)}, T['iron'])                        # the bit rings, just outside the mouth

# ---------- gaits ----------
def lift_walk(ph, maxl=2, st=0.62):
    if ph < st: return 0
    import math
    t = (ph - st) / (1 - st); return int(round(math.sin(t * math.pi) * maxl))

def walk_lifts(i):
    # hd.walk_phases order: near front, far front, near hind, far hind. Facing us, the horse's near (left) side is our right.
    nf, ff, nh, fh = hd.walk_phases(8)[i]
    return {'FR': lift_walk(nf), 'FL': lift_walk(ff), 'HR': lift_walk(nh, 1), 'HL': lift_walk(fh, 1)}

def trot_lifts(i):
    import math
    t = i / 6
    def l(ph, m): return 0 if ph < 0.45 else int(round(math.sin((ph - 0.45) / 0.55 * math.pi) * m))
    a, b = t, (t + .5) % 1
    return {'FR': l(a, 3), 'HL': l(a, 2), 'FL': l(b, 3), 'HR': l(b, 2)}   # diagonal pairs together

def frames(coat, tack=None):
    F = {'stand': [frame(coat=coat, tack=tack)]}
    F['walk'] = [frame(walk_lifts(i), WALK_BY[i], WALK_HY[i], coat, tack) for i in range(8)]
    F['trot'] = [frame(trot_lifts(i), TROT_BY[i], -TROT_BY[(i + 5) % 6] if TROT_BY[(i + 5) % 6] else 0, coat, tack) for i in range(6)]
    return F

def to_img(grid, S=1):
    im = Image.new('RGBA', (W, len(grid)), (0, 0, 0, 0))
    for y, row in enumerate(grid):
        for x, c in enumerate(row):
            if c: im.putpixel((x, y), tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) + (255,))
    return im.resize((im.width * S, im.height * S), Image.NEAREST) if S > 1 else im

# ---------- the rider ----------
UP = 10
RIDE_LEG = {"druid": [2, 2], "cleric": [2, 2], "enchanter": [2, 2], "wizard": [2, 2], "magician": [2, 2], "shaman": [2, 2], "rogue": [3, 3],
            "necro": [2, 3], "bard": [2, 3], "warrior": [3, 4], "paladin": [4, 4], "shadowknight": [3, 4], "ranger": [3, 4], "monk": [3, 4]}  # js/data/horses.js

SEAT = 6                # grid row of the rider's seat (before OY and the bob): high enough that the face clears the ears
def rider_frame(grid, rider_png, bob=0):
    """Seat a real 15 x 18 character (front view, from the game) on the horse's back: everything above the legs sits in
    the saddle, centred; the horse's neck and head are closer to the camera, so they go back on top of the rider's lower
    body (the rider's head and shoulders show above the ears). A short leg hangs down each side of the barrel in the
    character's own trouser and boot colours, the boot in a thin dark stirrup. Returns an RGBA image W x (H + UP)."""
    from collections import Counter
    cls = hd.cls_of(rider_png)
    im = Image.new('RGBA', (W, H + UP), (0, 0, 0, 0)); im.paste(to_img(grid), (0, UP))
    R = Image.open(rider_png).convert('RGBA')
    def px(x, y): return R.getpixel((x, y))
    def solid(c): return c[3] and sum(c[:3]) > 45
    def pick(*rows):   # the most common colour in these rows (outline and skin left out), as horse_draft does
        n = Counter(px(x, r) for r in rows for x in range(15) if solid(px(x, r)) and px(x, r)[:3] not in ((217, 167, 124), (240, 201, 154)))
        return n.most_common(1)[0][0] if n else (60, 50, 44, 255)
    feet = max(y for y in range(18) if any(solid(px(x, y)) for x in range(15)))
    n, up = RIDE_LEG.get(cls, [2, 2])            # owner-approved seat: leg rows, and where the body ends above the feet
    crotch = feet - up
    trou, boot, hem = (pick(*range(crotch + 1, feet)) if feet - crotch > 1 else pick(crotch + 1)), pick(feet), pick(crotch, crotch - 1)
    robe = n <= 2 or cls in hd.ROBED
    seat_y = UP + SEAT + OY + bob
    im.alpha_composite(R.crop((0, 0, 15, crotch + 1)), (10 - 7, seat_y - crotch))
    # legs (owner, Nov 30: the old 2-px blocks read as saddle flaps). Each leg, left side (the right is the mirror,
    # x -> 20 - x): thigh comes out from under the body over the barrel's edge (row s+1 cols 4-5, row s+2 cols 3-4),
    # then a 1-px shin hangs just outside the horse at col 3 for n+2 rows, down past the belly, then a 2-px boot with
    # the toe turned out (cols 2-3) and a thin dark stirrup under it. Black outline round the whole leg, over the horse.
    def dark(c, k=0.7): return tuple(int(v * k) for v in c[:3]) + (255,)
    if sum(boot[:3]) >= sum(trou[:3]) - 30: boot = dark(boot)      # the boot always reads darker than the trousers
    pts = {}
    for m in (lambda x: x, lambda x: 20 - x):
        pts[(m(4), seat_y + 1)] = pts[(m(5), seat_y + 1)] = hem if robe else trou       # thigh, out from under the body
        pts[(m(3), seat_y + 2)] = pts[(m(4), seat_y + 2)] = trou                       # knee, over the barrel's edge
        for i in range(n + 2): pts[(m(3), seat_y + 3 + i)] = trou                      # shin, just outside the horse
        yb = seat_y + 3 + n + 2
        pts[(m(3), yb)] = pts[(m(2), yb)] = boot                                       # boot, toe turned out
    Kc = (11, 10, 15, 255)
    for (x, y) in list(pts):
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            q = (x + dx, y + dy)
            if q not in pts and q[1] > seat_y and 0 <= q[0] < W: im.putpixel(q, Kc)
    for (x, y), c in pts.items(): im.putpixel((x, y), c)
    for x in (2, 3, 17, 18): im.putpixel((x, yb + 1), (90, 86, 82, 255))   # thin dark stirrup bar under each boot
    # the horse's neck and head in front of the rider
    for (x, y) in grid.front:
        c = grid[y][x]
        if c: im.putpixel((x, y + UP), tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) + (255,))
    return im

RIDERS = ['druid', 'warrior', 'wizard', 'paladin', 'necro', 'rogue']
if __name__ == '__main__':
    D = '/tmp/h2/south'; os.makedirs(D, exist_ok=True)
    WALK, TROT = 110, 70
    out = {c: frames(c) for c in COATS}
    out['ridden'] = frames('chestnut', 'ridden')
    json.dump({c: {k: out[c][k] for k in ('stand', 'walk', 'trot')} for c in COATS} | {'ridden': {k: out['ridden'][k] for k in ('stand', 'trot')}},
              open(D + '/grids.json', 'w'))
    for c in COATS:
        F = out[c]; fr = [to_img(F['stand'][0])] + [to_img(g) for g in F['walk'] * 3] + [to_img(g) for g in F['trot'] * 4]
        hd.clip(fr, [700] + [WALK] * 24 + [TROT] * 24, '%s/south-%s.gif' % (D, c))
    rid = {}
    for cls in RIDERS:
        png = '/tmp/h2/rider-%s.png' % cls
        st = rider_frame(out['ridden']['stand'][0], png)
        tr = [rider_frame(g, png, bob=TROT_BY[(i + 5) % 6]) for i, g in enumerate(out['ridden']['trot'])]
        rid[cls] = [st] + tr
        hd.clip([st] + tr * 5, [700] + [TROT] * 30, '%s/south-ridden-%s.gif' % (D, cls))
    # still sheet of every frame, 6x: one row per coat (stand, walk 1-8, trot 1-6), then the ridden frames per class
    S = 6; rows = [[to_img(g) for g in out[c]['stand'] + out[c]['walk'] + out[c]['trot']] for c in COATS]
    rows += [[to_img(g) for g in out['ridden']['stand'] + out['ridden']['walk'] + out['ridden']['trot']]]
    rows += [rid[c] for c in RIDERS]
    cw, chh = W + 3, H + UP + 2
    sh = Image.new('RGBA', (cw * 15 * S, chh * len(rows) * S), (85, 112, 74, 255))
    for r, row in enumerate(rows):
        for i, im in enumerate(row):
            sh.alpha_composite(im.resize((im.width * S, im.height * S), Image.NEAREST), (cw * i * S + S, (chh * r + chh - 1 - im.height) * S))
    sh.save(D + '/south-sheet.png')
    print('\n'.join(sorted(os.listdir(D))))
