"""Draft (Art 2, Dec 20): the Boar boss (take A round 2: the old scarred tusker + a few briar-wrapped bone thorns in the
mane) STANDING in 8 directions, built from one measured model sheet off the approved side view. Not in the game.

Rule kept: look first (side view, tools/boar_boss_looks.py 'a2'), then this model sheet, then the 8 directions.
Only idle frame 1 here (a turntable to check he is the same animal in every view); walks, wind-up and charge per
direction come after the owner passes this.

CONVENTIONS (from tools/dir_boar.py, the normal thornback boar)
- 3/4 top-down, camera to the south. Drawn: e, se, s, ne, n; w / sw / nw are the right-facing ones mirrored (the
  game flips them), EXCEPT what is his own one-sided detail: the left-facing views are drawn from a LEFT-flank
  variant first and then mirrored, so:
    * the big curling tusk is his RIGHT tusk, the snapped stub his LEFT one, in every view
      (e / se / ne: big tusk near; w / sw / nw: stub near, the big tusk on the far side of the snout;
       s: big tusk on screen-left; n: its tip curls out past his right cheek, screen-right),
    * his RIGHT shoulder carries the three claw scars and the nicked ear; his LEFT shoulder one long old gash.
- Same height in every view: thorn tip to hoof, so he never grows or shrinks when he turns.
- Light from above (top-left in the right-facing views; the mirrored ones flip with it, as the normal boar does).
- Fill first, the black outline 'k' 1 px all round last (same as every monster).

MODEL SHEET (fill pixels before the outline; measured off the approved side view, rows counted from the mane top = 0)
- Thorn tips row -4 (tallest, over the withers); mane top row 0; hide top at the withers row 4; eye row 13;
  belly row 25 (chest) / 23 (flank); leg rows 26-29; hooves rows 30-31 (2 rows, 3 px wide); ground row 31.
  Total 36 rows fill, 38 with the outline, in every view.
- Body (side): 30 px rump-to-chest (x 8-37), 22 rows deep at the shoulder (4-25), 8 at the rump (16-23).
  Front/back: 29 px across the shoulders, the rump 21 px across (narrower: a wedge).
- Shoulder hump = the highest hide point in every view; the mane sits on it (up to 4-5 px of hair over the hide,
  grizzled 't'/'T'), running from the crown over the withers to mid-back.
- Head (side): 20 rows tall at the neck (7-26), 20 px long + the 3 px snout disc (7 rows). Front: 15 px across
  the brow, narrowing to a 9 x 6 snout disc (2 nostrils); the snout end greyed (old muzzle 'u'/'U').
- Big tusk (his right): 10 rows tall, 2 px at the root, curling up past the snout top and hooking back. Snapped
  tusk (his left): a 3 px ragged stub.
- Eye: 2 px red 'e' under a dark brow, halfway from ear to snout; ears small, pointed, high and back (right one
  nicked).
- Legs: 4 rows from belly to hoof, near legs 5-6 px at the top tapering to 2-3, hooves 3 px; far legs dark 'D'.
- Thorns: 4, set into the mane over the withers (side x 25, 29, 33, 37; lengths 6, 8, 8, 6 from the hide), bone
  'w' / 'W' with a dark back edge 'h', each with one dark-red briar twist ('v' / 'V') where it leaves the hair.
- Scars: right shoulder 3 claw lines + 1 across the right brow; left shoulder 1 long gash.
- Tail: thin, dark, a tuft, from the top of the small rump.

python3 tools/dir_boarboss.py  ->  /tmp/boarboss2/turntable_x4.png, turntable_x4.gif
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import boar_boss_looks as B
from PIL import Image, ImageDraw

OUT = '/tmp/boarboss2'
PAL = B.TAKES['a2']
TOP, GROUND = -4, 31          # thorn-tip row and hoof-bottom row, every view
poly = B.poly_fill


class Spr:
    """Unclipped pixel dict with regions (same idea as boar_boss_looks.Spr)."""
    def __init__(s): s.px, s.reg = {}, {}
    def put(s, x, y, c, r=None):
        s.px[(x, y)] = c
        if r: s.reg[(x, y)] = r
    def fill(s, pts, c, r):
        for p in pts: s.put(p[0], p[1], c, r)
    def outline(s):
        add = [q for (x, y) in s.px for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)) if q not in s.px]
        for q in add: s.put(q[0], q[1], 'k', 'k')
    def mirror(s, cx2):
        t = Spr()
        for (x, y), c in s.px.items(): t.put(cx2 - x, y, c, s.reg.get((x, y)))
        return t


def shade(s, regions, dark=0, light_left=True):
    """Top-lit ramp per region set: top edge 'A', the left edge 'A' (light from top-left), mid 'a', 2nd row from the
    bottom 'd', bottom 'D'. dark=1 shifts everything one step down (a far mass)."""
    ramp = ['A', 'a', 'd', 'D']
    pts = {p for p, r in s.reg.items() if r in regions}
    for (x, y) in pts:
        up, up2 = (x, y - 1) in pts, (x, y - 2) in pts
        dn, dn2 = (x, y + 1) in pts, (x, y + 2) in pts
        side = (x - 1, y) in pts if light_left else (x + 1, y) in pts
        i = 1
        if not up or not up2 or not side: i = 0
        if not dn2: i = 2
        if not dn: i = 3
        s.put(x, y, ramp[min(3, i + dark)], s.reg[(x, y)])


def leg(s, x0, top, foot, w, near, toe=0):
    """A straight leg, columns x0..x0+w-1 from row top to the hoof (2 rows ending on row `foot`). Near: lit front
    column 'a', shade 'd'; far: all 'D'. Only paints over empty pixels when far (it stays behind)."""
    for y in range(top, foot - 1):
        for i in range(w):
            c = ('a' if i == 0 else 'd') if near else 'D'
            if not near and (x0 + i, y) in s.px: continue
            s.put(x0 + i, y, c, 'leg')
    hw = w + (1 if near else 0)
    for y in (foot - 1, foot):
        for i in range(hw + toe):
            if not near and (x0 + i, y) in s.px: continue
            s.put(x0 + i, y, 'h', 'hoof')


def mane_strands(s, xs, height, base_rows=None, lean=0):
    """Grizzled hair: for each x a strand rising from the hide top `height(x)` px (pale tips 'T', 't' below), kept at
    or under the mane-top row 0; lean = x drift per 2 rows (hair swept back)."""
    for x in xs:
        tops = [y for (xx, y), r in s.reg.items() if xx == x and r in base_rows]
        if not tops: continue
        t0 = min(tops); L = height(x)
        for k in range(L):
            y = t0 - 1 - k
            if y < 0: break
            s.put(x + (k // 2) * lean, y, 'T' if k >= L - 2 else 't', 'mane')


def thorn(s, x, base, L, lean=0, wrap=True):
    """A bone thorn standing up out of the mane from row `base`, L px long, tip 'w', shaft 'W' with a dark back edge
    'h' on its right (light from the left), drifting `lean` px per 3 rows; a briar twist 3 px under the tip."""
    pts = []
    for k in range(L):
        xx = x + (k * lean) // 3
        pts.append((xx, base - k))
        s.put(xx, base - k, 'w' if k >= L - 3 else 'W', 'thorn')
        if k < L - 2: s.put(xx + 1, base - k, 'h', 'thorn')
    if wrap and L >= 4:
        wx, wy = pts[L - 4]
        s.put(wx - 1, wy, 'v', 'thorn'); s.put(wx, wy, 'V', 'thorn'); s.put(wx + 1, wy - 1, 'v', 'thorn')


def tusk(s, base, path, shade_pts=(), col='w', shcol='W'):
    for dx, dy in path: s.put(base[0] + dx, base[1] + dy, col, 'tusk')
    for dx, dy in shade_pts: s.put(base[0] + dx, base[1] + dy, shcol, 'tusk')


# =====================================================================================================================
# SIDE: the approved side view itself (boar_boss_looks.boar('a2')). flank='L' = his left flank (for 'w').
# =====================================================================================================================
def side(flank='R'):
    b = B.boar('a2', {'flank': flank})
    s = Spr()
    for p, c in b.px.items(): s.put(p[0], p[1], c, b.reg.get(p))
    return s


# =====================================================================================================================
# FRONT ('s', coming toward you): canvas x 0-48, centre 24. The head hangs low in the middle, the shoulder hump and
# its mane rise behind and above it, the thorns stand up out of the mane; fore legs at the shoulder corners, hind
# hooves a row higher just inside them. His right side is screen-left: big tusk, claw scars, nicked ear there.
# =====================================================================================================================
def front():
    s = Spr()
    # hind legs (far, dark), a row higher, just inside the fore legs
    # shoulders: the widest, highest hide mass, 29 px across
    body = [(10, 14), (12, 8), (17, 5), (24, 4), (31, 5), (36, 8), (38, 14), (39, 22), (37, 27), (11, 27), (9, 22)]
    s.fill(poly(body), 'a', 'body')
    leg(s, 16, 26, 30, 3, False); leg(s, 30, 26, 30, 3, False)
    leg(s, 11, 24, GROUND, 4, True); leg(s, 33, 24, GROUND, 4, True)
    shade(s, ('body',))
    # head: brow 15 px across (17-31), narrowing to the snout disc at knee height
    head = [(16, 13), (18, 11), (30, 11), (32, 13), (33, 18), (31, 23), (30, 29), (18, 29), (17, 23), (15, 18)]
    s.fill(poly(head), 'a', 'head')
    shade(s, ('head',))
    for (x, y), r in list(s.reg.items()):   # old grey muzzle: the snout half of the face
        if r == 'head' and y >= 21: s.put(x, y, {'A': 'u', 'a': 'U', 'd': 'h', 'D': 'D'}[s.px[(x, y)]], 'head')
    for (x, y), r in list(s.reg.items()):   # dark jowls down the cheeks
        if r == 'head' and y >= 17 and (x <= 18 or x >= 30) and s.px[(x, y)] in 'aU': s.put(x, y, 'd', 'head')
    # snout disc 9 x 6, two nostrils
    for y in range(24, 30):
        for x in range(20, 29):
            if (y in (24, 29)) and x in (20, 28): continue
            s.put(x, y, 'P' if y in (24, 29) or x in (20, 28) else 'p', 'snout')
    for q in ((22, 26), (22, 27), (26, 26), (26, 27)): s.put(q[0], q[1], 'D', 'snout')
    # eyes high on the sides of the brow, under a dark brow ridge
    for ex in (19, 28):
        s.put(ex, 15, 'e', 'eye'); s.put(ex + 1, 15, 'e', 'eye')
        for dx in (-1, 0, 1, 2): s.put(ex + dx, 14, 'D', 'brow')
    s.put(18, 13, 'S', 'head'); s.put(19, 12, 'S', 'head')   # the brow scar over his right eye
    # ears: small, pointed, up at the head's top corners; his right one (screen-left) nicked
    for (x, y) in ((16, 11), (17, 11), (15, 10), (16, 10), (15, 9)): s.put(x, y, 'a', 'ear')
    for (x, y) in ((31, 11), (32, 11), (32, 10), (33, 10), (33, 9), (33, 8)): s.put(x, y, 'a', 'ear')
    s.put(16, 11, 'P', 'ear'); s.put(32, 10, 'P', 'ear')
    # the mane over the hump: grizzled hair from the crown up to row 0, swept up and back
    for x in range(14, 35):
        t0 = min([y for (xx, y), r in s.reg.items() if xx == x and r == 'body'] or [99])
        if t0 == 99: continue
        L = max(1, 5 - abs(x - 24) // 3) + (x % 2)
        for k in range(L):
            if t0 - 1 - k >= 0: s.put(x, t0 - 1 - k, 'T' if k >= L - 2 else 't', 'mane')
        for y in range(t0, 10 + (x * 5) % 3):    # hair lying over the hump between the ears: strands, ragged end
            if s.reg.get((x, y)) == 'body' and 17 <= x <= 31:
                s.put(x, y, 'h' if x % 3 == 0 and y > t0 + 1 else ('T' if y <= t0 and x % 2 else 't'), 'mane')
    # scars on the shoulders: right (screen-left) 3 claw lines, left (screen-right) one long gash
    for x0 in (11, 13, 15):
        for k in range(4): s.put(x0 + k // 2, 15 + k + (x0 - 11) // 2, 'S', 'body')
    for k in range(7): s.put(37 - k // 3, 13 + k, 'S', 'body')
    # thorns: 4 standing up out of the mane, the withers ones tallest (seen end-on they barely lean)
    thorn(s, 20, 5, 6, 0); thorn(s, 27, 5, 9, 0); thorn(s, 23, 4, 9, 0); thorn(s, 30, 7, 6, 0)
    # tusks: big right one (screen-left) out of the jaw beside the disc, curling up and out past the cheek
    tusk(s, (19, 28), [(0, 0), (-1, 0), (-1, -1), (-2, -1), (-2, -2), (-3, -2), (-3, -3), (-4, -3), (-4, -4),
                        (-4, -5), (-5, -5), (-5, -6), (-5, -7), (-5, -8), (-4, -9), (-4, -10), (-3, -10)],
         [(0, 1), (-1, 1), (-2, 0), (-3, -1), (-5, -4), (-6, -6)])
    tusk(s, (29, 28), [(0, 0), (1, -1)], [(1, 0), (2, -1), (2, -2)])   # the snapped left stub
    s.outline()
    return s


# =====================================================================================================================
# BACK ('n', going away): the small round rump nearest at the bottom, the wider shoulder hump beyond it and higher,
# the mane and thorns on top; the tail hangs from the rump; fore legs (far) peek out at the sides a row higher; the
# big tusk's tip curls out past his right cheek (screen-right).
# =====================================================================================================================
def back():
    s = Spr()
    sh = [(9, 14), (12, 8), (17, 5), (24, 4), (31, 5), (36, 8), (39, 14), (39, 23), (9, 23)]
    s.fill(poly(sh), 'a', 'body')
    leg(s, 10, 22, 29, 3, False); leg(s, 35, 22, 29, 3, False)   # fore legs, far, a row and more higher
    shade(s, ('body',), dark=0)
    # the big tusk's tip past the right cheek, low (head hangs in front of the shoulders)
    tusk(s, (39, 22), [(0, 0), (1, -1), (1, -2), (2, -3), (2, -4), (1, -5)], [(0, 1), (1, 0)])
    rump = [(14, 16), (18, 13), (24, 12), (30, 13), (34, 16), (35, 22), (33, 27), (15, 27), (13, 22)]
    s.fill(poly(rump), 'a', 'rump')
    leg(s, 15, 26, GROUND, 4, True); leg(s, 29, 26, GROUND, 4, True)
    shade(s, ('rump',))
    # the crease between the shoulders and the rump (the back dipping), haunch split under the tail
    for x in range(15, 34):
        q = (x, min(y for (xx, y), r in s.reg.items() if xx == x and r == 'rump') - 1)
        if s.reg.get(q) == 'body': s.put(q[0], q[1], 'd', 'body')
    for y in range(21, 28): s.put(24, y, 'd', 'rump')
    # mane: hair on the hump up to row 0, and a strip of it running down the spine onto the rump
    for x in range(13, 36):
        t0 = min([y for (xx, y), r in s.reg.items() if xx == x and r == 'body'] or [99])
        if t0 == 99: continue
        L = max(1, 5 - abs(x - 24) // 3) + (x % 2)
        for k in range(L):
            if t0 - 1 - k >= 0: s.put(x, t0 - 1 - k, 'T' if k >= L - 2 else 't', 'mane')
    for x in range(18, 31):     # the mane lying back over the hump, ending in ragged strands at the rump
        end = 11 - abs(x - 24) // 2 + (x % 2)
        for y in range(4, end):
            if s.reg.get((x, y)) == 'body': s.put(x, y, 'h' if x % 3 == 0 and y > 6 else 't', 'mane')
    # scars: right shoulder (screen-right) claw lines, left shoulder (screen-left) the long gash
    for x0 in (33, 35):
        for k in range(4): s.put(x0 + k // 2, 9 + k, 'S', 'body')
    for k in range(6): s.put(11 + k // 3, 9 + k, 'S', 'body')
    # thorns, seen from behind (raked back toward us: they lean a touch down-out)
    thorn(s, 21, 5, 6, 0); thorn(s, 25, 4, 9, 0); thorn(s, 28, 5, 9, 0); thorn(s, 31, 7, 5, 0)
    # tail: from the top of the rump, hanging down the middle, a tuft
    for y in range(14, 21): s.put(24, y, 'h', 'tail')
    s.put(23, 21, 'D', 'tail'); s.put(24, 21, 'D', 'tail'); s.put(25, 21, 'D', 'tail'); s.put(24, 22, 'D', 'tail')
    s.outline()
    return s


# =====================================================================================================================
# DOWN-RIGHT ('se'): the side view turned toward us. Rump up-left (further, higher), the shoulder hump and mane in the
# middle, the head down-right below the hump with the FRONT face turned 3/4: both eyes (the far one at the snout's
# root), the disc pointing down-right, the near (right, big) tusk in front of the near cheek, the far one past the
# disc. near=False: the left-flank variant (stub near, big tusk on the far side) used mirrored for 'sw'.
# =====================================================================================================================
def se(big_near=True):
    s = Spr()
    body = [(5, 15), (8, 12), (14, 10), (20, 7), (26, 4), (33, 4), (37, 8), (39, 16), (37, 24), (30, 27), (21, 27),
            (13, 25), (7, 22), (5, 19)]
    s.fill(poly(body), 'a', 'body')
    leg(s, 9, 22, 29, 3, False)       # far hind, highest
    leg(s, 33, 24, 30, 3, False)      # far fore
    leg(s, 12, 23, 30, 4, True)       # near hind
    shade(s, ('body',))
    for (x, y), r in list(s.reg.items()):   # the near flank's lower edge in shade (it turns away from the light)
        if r == 'body' and y >= 21 and s.px[(x, y)] == 'a': s.put(x, y, 'd', 'body')
    # head: 3/4 front face, brow under the hump, the snout coming out down-right
    head = [(27, 12), (30, 10), (38, 10), (42, 13), (45, 18), (47, 23), (45, 28), (37, 29), (31, 27), (27, 21)]
    s.fill(poly(head), 'a', 'head')
    leg(s, 25, 26, GROUND, 4, True)    # near fore, lowest, in front of the chest
    shade(s, ('head',))
    for (x, y), r in list(s.reg.items()):
        if r == 'head' and x + y >= 61: s.put(x, y, {'A': 'u', 'a': 'U', 'd': 'h', 'D': 'D'}.get(s.px[(x, y)], 'U'), 'head')
        if r == 'head' and x <= 32 and y >= 18 and s.px[(x, y)] in 'aA': s.put(x, y, 'd', 'head')   # near jowl
    # disc, pointing down-right
    disc = [(41, 23), (44, 21), (47, 22), (48, 25), (46, 28), (42, 28)]
    for (x, y) in poly(disc): s.put(x, y, 'p', 'snout')
    for q in ((44, 23), (46, 25)): s.put(q[0], q[1], 'D', 'snout')
    s.put(41, 23, 'P', 'snout'); s.put(42, 27, 'P', 'snout'); s.put(43, 27, 'P', 'snout')
    # eyes: near one on the brow, far one at the snout's root
    s.put(31, 14, 'e', 'eye'); s.put(32, 14, 'e', 'eye'); s.put(39, 14, 'e', 'eye')
    for x in range(30, 34): s.put(x, 13, 'D', 'brow')
    s.put(38, 13, 'D', 'brow'); s.put(39, 13, 'D', 'brow'); s.put(40, 13, 'D', 'brow')
    # ears: near one up-left over the brow, far one over the snout's root
    for (x, y) in ((28, 10), (29, 10), (28, 9), (27, 8)): s.put(x, y, 'a', 'ear')
    for (x, y) in ((37, 9), (38, 9), (38, 8), (39, 7)): s.put(x, y, 'a', 'ear')
    s.put(28, 9, 'P', 'ear'); s.put(38, 8, 'P', 'ear')
    # mane over the hump, swept back up-left; hair lying on the crown
    for x in range(14, 38):
        t0 = min([y for (xx, y), r in s.reg.items() if xx == x and r == 'body'] or [99])
        if t0 == 99: continue
        L = max(1, 5 - abs(x - 28) // 3) + (x % 2)
        for k in range(L):
            if t0 - 1 - k >= 0: s.put(x - k // 2, t0 - 1 - k, 'T' if k >= L - 2 else 't', 'mane')
    for (x, y), r in list(s.reg.items()):   # hair lying back on the crown and withers: strands sloping back
        if r == 'body' and 22 <= x <= 37 and y <= 8 + (x % 2) and s.px[(x, y)] in 'Aa':
            s.put(x, y, 'h' if (x + y // 2) % 3 == 0 and y > 5 else 't', 'mane')
    # scars on the near shoulder: claw lines (right flank) or the long gash (left flank)
    if big_near:
        for x0 in (19, 22, 25):
            for k in range(4): s.put(x0 + k // 2, 11 + k, 'S', 'body')
        s.put(34, 12, 'S', 'head'); s.put(35, 11, 'S', 'head')
    else:
        for k in range(8): s.put(18 + k // 2, 10 + k, 'S', 'body')
    # thorns over the withers, raked back (up-left)
    thorn(s, 22, 6, 6, -1); thorn(s, 26, 5, 8, -1); thorn(s, 30, 4, 9, -1); thorn(s, 34, 5, 6, -1)
    # tusks
    near = [(0, 0), (1, 0), (1, -1), (2, -1), (2, -2), (2, -3), (3, -3), (3, -4), (3, -5), (3, -6), (2, -7),
            (2, -8), (1, -8)]
    if big_near:
        tusk(s, (36, 28), near, [(0, 1), (1, 1), (4, -4), (4, -5)])
        tusk(s, (47, 27), [(0, 0), (1, -1)], [(1, 0)], col='W', shcol='t')          # far stub past the disc
    else:
        tusk(s, (36, 28), [(0, 0), (1, -1)], [(1, 0), (2, -1)])                    # near stub
        tusk(s, (47, 27), [(0, 0), (1, 0), (1, -1), (2, -2), (2, -3), (2, -4), (2, -5), (1, -6), (1, -7)],
             [(2, -1), (3, -4)], col='W', shcol='t')                                # big far tusk past the disc
    # tail: up-left off the rump's top
    for (x, y) in ((5, 16), (4, 17), (4, 18), (3, 19)): s.put(x, y, 'h', 'tail')
    s.put(3, 20, 'D', 'tail'); s.put(2, 20, 'D', 'tail')
    s.outline()
    return s


# =====================================================================================================================
# UP-RIGHT ('ne'): the back view turned. The rump nearest (down-left, round, lit on top), the back rising up-right to
# the mane hump and its thorns; the head mostly behind the hump: only the near (right, big) tusk's curl past the
# near cheek and the ear tips. big_near=False ('nw' source): no tusk on the near side, just the cheek.
# =====================================================================================================================
def ne(big_near=True):
    s = Spr()
    sh = [(14, 10), (19, 6), (26, 4), (33, 5), (38, 9), (41, 15), (40, 22), (34, 26), (20, 24), (14, 18)]
    s.fill(poly(sh), 'a', 'body')
    leg(s, 35, 23, 29, 3, False)      # far fore, highest
    leg(s, 29, 24, 30, 4, True)       # near fore (beyond the rump, still on our side)
    # the head's back and near cheek showing right of the hump, low
    cheek = [(37, 13), (41, 11), (44, 14), (45, 20), (42, 24), (38, 23)]
    s.fill(poly(cheek), 'a', 'head')
    shade(s, ('body',)); shade(s, ('head',), dark=1)
    leg(s, 9, 24, 30, 3, False)       # far hind
    rump = [(6, 17), (9, 13), (15, 11), (22, 12), (26, 16), (27, 22), (24, 27), (10, 27), (6, 23)]
    s.fill(poly(rump), 'a', 'rump')
    leg(s, 12, 26, GROUND, 4, True)   # near hind, lowest
    shade(s, ('rump',))
    for (x, y), r in list(s.reg.items()):
        if r == 'rump' and x >= 22 and s.px[(x, y)] == 'a': s.put(x, y, 'd', 'rump')   # the haunch turning away
    for (x, y) in ((22, 13), (23, 14), (24, 15), (25, 16)):
        if s.reg.get((x, y)) == 'rump': s.put(x, y, 'd', 'rump')
    # ear tips over the cheek
    for (x, y) in ((41, 11), (42, 10), (42, 9), (44, 12), (45, 11)): s.put(x, y, 'a', 'ear')
    # mane on the hump up to row 0, strip down the spine toward the rump
    for x in range(15, 41):
        t0 = min([y for (xx, y), r in s.reg.items() if xx == x and r in ('body', 'rump')] or [99])
        if t0 == 99: continue
        L = max(1, 5 - abs(x - 28) // 3) + (x % 2)
        for k in range(L):
            if t0 - 1 - k >= 0: s.put(x - k // 2, t0 - 1 - k, 'T' if k >= L - 2 else 't', 'mane')
    for (x, y) in ((16, 11), (17, 10), (18, 10), (18, 9), (19, 9), (20, 8), (21, 8), (21, 7), (22, 7)):
        if s.reg.get((x, y)) in ('body', 'rump'): s.put(x, y, 't', 'mane')
    # scars on the near shoulder
    if big_near:
        for x0 in (31, 34, 37):
            for k in range(4): s.put(x0 + k // 2, 10 + k, 'S', 'body')
    else:
        for k in range(8): s.put(31 + k // 2, 9 + k, 'S', 'body')
    thorn(s, 23, 7, 6, 1); thorn(s, 27, 5, 9, 1); thorn(s, 31, 4, 9, 1); thorn(s, 35, 7, 6, 1)
    if big_near:   # the big tusk curling up past the near cheek
        tusk(s, (42, 24), [(0, 0), (1, 0), (2, -1), (3, -2), (3, -3), (4, -4), (4, -5), (4, -6), (3, -7), (3, -8)],
             [(0, 1), (1, 1), (4, -3)])
    # tail from the rump's back end, hanging
    for (x, y) in ((6, 16), (5, 17), (5, 18), (5, 19)): s.put(x, y, 'h', 'tail')
    s.put(4, 20, 'D', 'tail'); s.put(5, 20, 'D', 'tail')
    s.outline()
    return s


# =====================================================================================================================
def views():
    """dir -> Spr, all facing as named. Left-facing ones = the left-flank variant mirrored."""
    v = {'e': side('R'), 'se': se(True), 's': front(), 'ne': ne(True), 'n': back()}
    for d, src in (('w', side('L')), ('sw', se(False)), ('nw', ne(False))):
        xs = [x for x, y in src.px]
        v[d] = src.mirror(min(xs) + max(xs))
    return v


def to_img(s):
    xs = [x for x, y in s.px]; ys = [y for x, y in s.px]
    x0, y0 = min(xs), TOP - 1
    im = Image.new('RGBA', (max(xs) - x0 + 1, GROUND + 2 - y0), (0, 0, 0, 0))
    for (x, y), c in s.px.items():
        col = PAL.get(c) or B.FX.get(c)
        im.putpixel((x - x0, y - y0), tuple(int(col[i:i + 2], 16) for i in (1, 3, 5)) + (255,))
    return im


ORDER = ['s', 'se', 'e', 'ne', 'n', 'nw', 'w', 'sw']


def main():
    os.makedirs(OUT, exist_ok=True)
    v = views()
    ims = {d: to_img(v[d]) for d in ORDER}
    for d, im in ims.items():
        bb = im.getbbox(); print(d, 'size with outline:', bb[2] - bb[0], 'x', bb[3] - bb[1], 'rows', bb[1], bb[3] - 1)
    gap, k = 6, 4
    hgt = max(im.height for im in ims.values())
    Wd = gap + sum(im.width + gap for im in ims.values())
    bg = B.floor(Wd, hgt + 6, seed=5)
    base = hgt + 1                         # ground row in the strip
    x = gap
    pos = {}
    for d in ORDER:
        im = ims[d]
        B.shadow(bg, x + 3, base - 1, im.width - 6)
        pos[d] = x; x += im.width + gap
    bg = bg.convert('RGBA')
    for d in ORDER:
        bg.alpha_composite(ims[d], (pos[d], base + 1 - ims[d].height))
    big = bg.convert('RGB').resize((bg.width * k, bg.height * k), Image.NEAREST)
    # guide lines: thorn tips, mane top, hide top at the withers, belly (chest), hooves
    top = base + 1 - hgt                    # strip row of the image's row 0 (= model row TOP-1)
    def row(m): return (top + (m - (TOP - 1))) * k
    out = Image.new('RGB', (big.width, big.height + 44), (20, 17, 14))
    out.paste(big, (0, 18))
    d = ImageDraw.Draw(out)
    for m, name, col in ((TOP, 'thorn tips', (120, 60, 70)), (0, 'mane top', (150, 140, 110)),
                         (4, 'back (withers)', (110, 150, 110)), (26, 'belly', (110, 130, 170)),
                         (GROUND + 1, 'hooves', (170, 110, 90))):
        y = row(m) + 18
        for xx in range(0, out.width, 6): d.line([(xx, y), (xx + 2, y)], fill=col)
        d.text((2, y - 11), name, fill=col)
    for dname in ORDER:
        d.text((pos[dname] * k + ims[dname].width * k // 2 - 6, big.height + 24), dname.upper(), fill=(230, 220, 200))
    out.save(f'{OUT}/turntable_x4.png')
    # the 8 views cycling, 400 ms each, on one cell
    cw = max(im.width for im in ims.values()) + 8
    frames = []
    for dname in ORDER:
        f = B.floor(cw, hgt + 6, seed=5)
        B.shadow(f, (cw - ims[dname].width) // 2 + 3, base - 1, ims[dname].width - 6)
        f = f.convert('RGBA'); f.alpha_composite(ims[dname], ((cw - ims[dname].width) // 2, base + 1 - ims[dname].height))
        frames.append(f)
    B.save_gif(frames, [400] * len(frames), f'{OUT}/turntable_x4.gif', k=4)


if __name__ == '__main__':
    main()
