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
- Tail (round 4, owner Dec 20 13:03: "His tail just isn't reading. Make sure that all the tails stay consistent in
  size and look from different views."): ONE tail, the templates in boar_boss_looks.TAILS, drawn by
  boar_boss_looks.draw_tail in every view and in the side clip. Thin, from the top of the rump, a flat tufted tip:
    * shaft 2 px thick: lit edge 'A' on the light side, 'd' on the other (light from the top-left; flips with the
      mirrored views);
    * tuft 3 px wide x 3 rows of bristle, lighter than the hide ('b' #b0946f, its dark side 'B' #6f5641), the last
      row ragged (two tips) so it reads as a little flag;
    * black outline 'k' all round, also where it lies on the hide (N / NE / NW: draw_tail ring=True);
    * 7 px from the root to the tuft tip (root + 3 shaft rows + 3 tuft rows), N 6 (hangs toward the camera, one
      shaft row foreshortened).
  Where: E / W (and the side clip): root at the rump's top-back corner (side 9,14), 3 px out back along the top, a
  kink, hanging clear of the rump with a 1 px gap of floor ('side'); SE / SW: the same template off the rump's
  top-left corner (5,14), peeking out behind the rump; NE / NW: 'hang' down the crease between the haunches,
  root (13,11) at the haunches' top, tuft rows 15-17, clear of the hind legs (from row 25); N: 'hang_n' down the
  middle of the rump, root (23,13), tuft rows 16-18; S: hidden (the rump is behind the shoulders and head, so the
  tail is too: no tuft peeking, it would have to grow out of his hip). Side clip: 'swish' (flicked up level, the
  tuft dropping off its end) on the idle's ear-flick frame, 'run' (straight out back, tuft flagging) in the charge.
- Round 3 (owner Dec 20 12:23-12:24): SPIKES ONLY, no hair ("too much spikes and hair mixed ... I'm leaning spikes").
  Where the mane sat: a crest of dark bare hide, half the mane's height (lit top 'a', the rest 'd', the hide-top row
  under it 'd'), so the shoulder hump keeps its height. Out of it 5 bone spikes raked back along the spine, rump end
  to crown: tip rows 2, -1, -3, -4, -1 (side view: 7, 8, 7, 7, 6 px tall counting the 3 px root row; the withers one on the
  thorn-tip row -4 as before). Each a raked cone: 3 px root ('G g G' + dark 'h'), 2 px wide ('g' lit / 'G' shade)
  for its lower two-thirds, 1 px above, drifting 1 px back per 2 rows. Front / back: the same 5 as an end-on fan.
  a3b: the top 2 px stained a shade darker ('z', tip 'Z'), no blood.
- NE / NW (round 3 fix, "the haunches ... aren't reading ... like he has 3 legs ... no tail"): the rump's back
  face is two round haunches (far x 5-14, near x 14-27) split by a dark crease under the tail; far hind leg under
  the far haunch (x 8-10, a row higher), near hind under the near one (x 17-20), ground between them; near fore
  x 30-33, far fore x 36-38 peeking past it: 4 legs in every back 3/4 view.

python3 tools/dir_boarboss.py  ->  /tmp/boarboss4/turntable_x4.png, turntable_x4.gif, tails_x8.png (the rump /
tail of all 8 views at 8x) (LOOK picks the round)
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import boar_boss_looks as B
from PIL import Image, ImageDraw

OUT = '/tmp/boarboss4'
LOOK = 'a3'                   # 'a2' = round 2's grey mane + 4 briar thorns; 'a3' / 'a3b' = round 3, spikes only
PAL = B.TAKES[LOOK]
SPIKY = LOOK != 'a2'
TOP, GROUND = -4, 31          # thorn-tip row and hoof-bottom row, every view
poly = B.poly_fill
# Walk hooks (tools/dir_boarboss_walk.py sets these per frame; empty = the standing pose, pixel-identical):
# LIFT = {leg name: (rows up, columns forward for the hoof's lower row)}; SWAY = tail tuft shift in x (+ = screen-right
# in the drawn, right-facing source views).
LIFT, SWAY = {}, 0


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


def leg(s, x0, top, foot, w, near, toe=0, name=None):
    """A straight leg, columns x0..x0+w-1 from row top to the hoof (2 rows ending on row `foot`). Near: lit front
    column 'a', shade 'd'; far: all 'D'. Only paints over empty pixels when far (it stays behind).
    name: key into LIFT (walk): the hoof ends `rows` higher, its lower row shifted `fwd` columns (tipped forward)."""
    lift, fwd = LIFT.get(name, (0, 0))
    foot -= lift
    for y in range(top, foot - 1):
        for i in range(w):
            c = ('a' if i == 0 else 'd') if near else 'D'
            if not near and (x0 + i, y) in s.px: continue
            s.put(x0 + i, y, c, 'leg')
    hw = w + (1 if near else 0)
    for y in (foot - 1, foot):
        for i in range(hw + toe):
            xx = x0 + i + (fwd if y == foot else 0)
            if not near and (xx, y) in s.px: continue
            s.put(xx, y, 'h', 'hoof')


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


def crest(s, xs, height, regions=('body',), spine=True):
    """Round 3: where the mane sat, a crest of dark bare hide (lit top 'a', the rest 'd'), `height(x)` rows over
    the hide top, kept at or under row 0; spine=True darkens the hide-top row under it too."""
    for x in xs:
        tops = [y for (xx, y), r in s.reg.items() if xx == x and r in regions]
        if not tops: continue
        t0 = min(tops); L = height(x)
        if spine: s.put(x, t0, 'd', s.reg[(x, t0)])
        for k in range(L):
            y = t0 - 1 - k
            if y < 0: break
            s.put(x, y, 'a' if k == L - 1 or y == 0 else 'd', 'crest')


def top_at(s, x):
    return min(y for (xx, y) in s.px if xx == x)


def spike_row(s, specs, lean):
    """specs: (x, tip row) from the rump end to the crown; each spike's root is the top of whatever is under it."""
    for x0, tip in specs: spike(s, x0, top_at(s, x0), tip, lean)


def spike(s, x0, root, tip, lean=-1):
    """Round 3: one bone spike from row `root` up to row `tip`, a raked cone: 3 px at the root, 2 px for its lower
    two-thirds (lit left 'g', shade right 'G'), 1 px above; drifts `lean` px per 2 rows (raked back). a3b: the top
    2 px stained ('z', the tip 'Z')."""
    L = root - tip
    for k in range(L):
        xx = x0 + lean * ((k + 1) // 2); y = root - 1 - k
        c = 'g'
        if LOOK == 'a3b' and k >= L - 2: c = 'Z' if k == L - 1 else 'z'
        s.put(xx, y, c, 'thorn')
        if k < (2 * L) // 3: s.put(xx + 1, y, 'G', 'thorn')
    s.put(x0 - 1, root, 'G', 'thorn'); s.put(x0, root, 'g', 'thorn'); s.put(x0 + 1, root, 'G', 'thorn')
    s.put(x0 + 2, root, 'h', 'thorn')


def tail(s, root, kind, ring=False):
    """B.draw_tail with the walk's SWAY: the tuft rows and the shaft row above them shifted SWAY px (0 = as is)."""
    if not SWAY: return B.draw_tail(s, root, kind, ring)
    pts = B.tail_px(kind)
    tuft = min(dy for dx, dy, c in pts if c in 'bB') - 1
    pts = [(root[0] + dx + (SWAY if dy >= tuft else 0), root[1] + dy, c) for dx, dy, c in pts]
    own = {(x, y) for x, y, c in pts}
    for x, y, c in pts: s.put(x, y, c, 'tail')
    if ring:
        for x, y, c in pts:
            for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if q not in own and q[1] >= root[1] and q in s.px: s.put(q[0], q[1], 'k', 'tail')


def tusk(s, base, path, shade_pts=(), col='w', shcol='W'):
    for dx, dy in path: s.put(base[0] + dx, base[1] + dy, col, 'tusk')
    for dx, dy in shade_pts: s.put(base[0] + dx, base[1] + dy, shcol, 'tusk')


# =====================================================================================================================
# SIDE: the approved side view itself (boar_boss_looks.boar('a2')). flank='L' = his left flank (for 'w').
# =====================================================================================================================
def side(flank='R'):
    pose = {'flank': flank}
    if LIFT:   # walk: (rows, fwd) per leg -> boar()'s legs {name: (hoof dx, lift)}
        pose['legs'] = {{'nh': 'nb', 'fh': 'fb'}.get(k, k): (f, n) for k, (n, f) in LIFT.items()}
    if SWAY:   # boar() draws the tail through B.draw_tail: point it at the swayed one for this call
        keep = B.draw_tail; B.draw_tail = tail
        try: b = B.boar(LOOK, pose)
        finally: B.draw_tail = keep
    else:
        b = B.boar(LOOK, pose)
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
    leg(s, 16, 26, 30, 3, False, name='lh'); leg(s, 30, 26, 30, 3, False, name='rh')
    leg(s, 11, 24, GROUND, 4, True, name='lf'); leg(s, 33, 24, GROUND, 4, True, name='rf')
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
    for x in (range(14, 35) if not SPIKY else ()):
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
    if not SPIKY:
        thorn(s, 20, 5, 6, 0); thorn(s, 27, 5, 9, 0); thorn(s, 23, 4, 9, 0); thorn(s, 30, 7, 6, 0)
    else:   # the ridge seen end-on: a fan, the withers spike tallest in the middle
        crest(s, range(15, 34), lambda x: max(1, 5 - abs(x - 24) // 3) // 2 + 1)
        spike_row(s, ((18, 2), (21, -1), (27, -3), (30, 1)), 0); spike(s, 24, top_at(s, 24), -4, 0)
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
    leg(s, 10, 22, 29, 3, False, name='lf'); leg(s, 35, 22, 29, 3, False, name='rf')   # fore legs, far, a row and more higher
    shade(s, ('body',), dark=0)
    # the big tusk's tip past the right cheek, low (head hangs in front of the shoulders)
    tusk(s, (39, 22), [(0, 0), (1, -1), (1, -2), (2, -3), (2, -4), (1, -5)], [(0, 1), (1, 0)])
    rump = [(14, 16), (18, 13), (24, 12), (30, 13), (34, 16), (35, 22), (33, 27), (15, 27), (13, 22)]
    s.fill(poly(rump), 'a', 'rump')
    leg(s, 15, 26, GROUND, 4, True, name='lh'); leg(s, 29, 26, GROUND, 4, True, name='rh')
    shade(s, ('rump',))
    # the crease between the shoulders and the rump (the back dipping), haunch split under the tail
    for x in range(15, 34):
        q = (x, min(y for (xx, y), r in s.reg.items() if xx == x and r == 'rump') - 1)
        if s.reg.get(q) == 'body': s.put(q[0], q[1], 'd', 'body')
    for y in range(21, 28): s.put(24, y, 'd', 'rump')
    # mane: hair on the hump up to row 0, and a strip of it running down the spine onto the rump
    for x in (range(13, 36) if not SPIKY else ()):
        t0 = min([y for (xx, y), r in s.reg.items() if xx == x and r == 'body'] or [99])
        if t0 == 99: continue
        L = max(1, 5 - abs(x - 24) // 3) + (x % 2)
        for k in range(L):
            if t0 - 1 - k >= 0: s.put(x, t0 - 1 - k, 'T' if k >= L - 2 else 't', 'mane')
    for x in (range(18, 31) if not SPIKY else ()):   # the mane lying back over the hump, ragged strands at the rump
        end = 11 - abs(x - 24) // 2 + (x % 2)
        for y in range(4, end):
            if s.reg.get((x, y)) == 'body': s.put(x, y, 'h' if x % 3 == 0 and y > 6 else 't', 'mane')
    # scars: right shoulder (screen-right) claw lines, left shoulder (screen-left) the long gash
    for x0 in (33, 35):
        for k in range(4): s.put(x0 + k // 2, 9 + k, 'S', 'body')
    for k in range(6): s.put(11 + k // 3, 9 + k, 'S', 'body')
    # thorns, seen from behind (raked back toward us: they lean a touch down-out)
    if not SPIKY:
        thorn(s, 21, 5, 6, 0); thorn(s, 25, 4, 9, 0); thorn(s, 28, 5, 9, 0); thorn(s, 31, 7, 5, 0)
    else:
        crest(s, range(14, 35), lambda x: max(1, 5 - abs(x - 24) // 3) // 2 + 1)
        spike_row(s, ((18, 2), (21, -1), (27, -3), (30, 1)), 0); spike(s, 24, top_at(s, 24), -4, 0)
    # tail (round 4, the model-sheet tail): from the top of the rump, down its middle, one shaft row foreshortened
    tail(s, (23, 13), 'hang_n', ring=True)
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
    leg(s, 9, 22, 29, 3, False, name='fh')       # far hind, highest
    leg(s, 33, 24, 30, 3, False, name='ff')      # far fore
    leg(s, 12, 23, 30, 4, True, name='nh')       # near hind
    shade(s, ('body',))
    for (x, y), r in list(s.reg.items()):   # the near flank's lower edge in shade (it turns away from the light)
        if r == 'body' and y >= 21 and s.px[(x, y)] == 'a': s.put(x, y, 'd', 'body')
    # head: 3/4 front face, brow under the hump, the snout coming out down-right
    head = [(27, 12), (30, 10), (38, 10), (42, 13), (45, 18), (47, 23), (45, 28), (37, 29), (31, 27), (27, 21)]
    s.fill(poly(head), 'a', 'head')
    leg(s, 25, 26, GROUND, 4, True, name='nf')    # near fore, lowest, in front of the chest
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
    for x in (range(14, 38) if not SPIKY else ()):
        t0 = min([y for (xx, y), r in s.reg.items() if xx == x and r == 'body'] or [99])
        if t0 == 99: continue
        L = max(1, 5 - abs(x - 28) // 3) + (x % 2)
        for k in range(L):
            if t0 - 1 - k >= 0: s.put(x - k // 2, t0 - 1 - k, 'T' if k >= L - 2 else 't', 'mane')
    for (x, y), r in list(s.reg.items()):   # hair lying back on the crown and withers: strands sloping back
        if not SPIKY and r == 'body' and 22 <= x <= 37 and y <= 8 + (x % 2) and s.px[(x, y)] in 'Aa':
            s.put(x, y, 'h' if (x + y // 2) % 3 == 0 and y > 5 else 't', 'mane')
    # scars on the near shoulder: claw lines (right flank) or the long gash (left flank)
    if big_near:
        for x0 in (19, 22, 25):
            for k in range(4): s.put(x0 + k // 2, 11 + k, 'S', 'body')
        s.put(34, 12, 'S', 'head'); s.put(35, 11, 'S', 'head')
    else:
        for k in range(8): s.put(18 + k // 2, 10 + k, 'S', 'body')
    # thorns over the withers, raked back (up-left)
    if not SPIKY:
        thorn(s, 22, 6, 6, -1); thorn(s, 26, 5, 8, -1); thorn(s, 30, 4, 9, -1); thorn(s, 34, 5, 6, -1)
    else:
        crest(s, range(16, 38), lambda x: (max(1, 5 - abs(x - 28) // 3) // 2 + 1) if x < 36 else 1)
        spike_row(s, ((20, 2), (24, -1), (28, -3), (32, -4), (36, -1)), -1)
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
    # tail (round 4, the model-sheet tail): out back off the rump's top-left corner, hanging clear of the rump
    tail(s, (5, 14), 'side')
    s.outline()
    return s


# =====================================================================================================================
# UP-RIGHT ('ne'): the back view turned (round 3 fix, owner Dec 20 12:23: "the haunches ... aren't reading ... like
# he has 3 legs ... there's no tail"). Seen from behind-right, so the rump is nearest (down-left) and the clearest
# part: its back face as TWO round haunches split by a dark crease, the thin dark tail hanging from the top of the
# crease with its tuft, and under each haunch its own hind leg with ground showing between them (far hind a row
# higher). The near flank runs up-right from the near haunch (a thigh line where it turns) to the high shoulder
# hump with the spikes; the two fore legs beyond, the near one clear, the far one peeking past it. The head is
# mostly hidden behind the hump: ear tips, the near cheek and (big_near) the big tusk's curl past it.
# big_near=False ('nw' source): no tusk on the near side, just the cheek; the left shoulder's long gash.
# =====================================================================================================================
def ne(big_near=True):
    s = Spr()
    sh = [(14, 10), (19, 6), (26, 4), (33, 5), (38, 9), (41, 15), (40, 22), (34, 26), (22, 25), (14, 18)]
    s.fill(poly(sh), 'a', 'body')
    leg(s, 36, 23, 29, 3, False, name='ff')      # far fore, highest, peeking past the near one
    leg(s, 30, 24, 30, 4, True, name='nf')       # near fore
    # the head's back and near cheek showing right of the hump, low
    cheek = [(37, 13), (41, 11), (44, 14), (45, 20), (42, 24), (38, 23)]
    s.fill(poly(cheek), 'a', 'head')
    shade(s, ('body',)); shade(s, ('head',), dark=1)
    # the rump's back face: two haunches split at x 14, the near (his right, screen-right) one bigger and nearer
    far_h = [(5, 17), (7, 13), (10, 11), (14, 11), (14, 26), (7, 26), (5, 22)]
    near_h = [(14, 11), (19, 10), (23, 12), (26, 15), (27, 21), (25, 27), (14, 27)]
    s.fill(poly(far_h), 'a', 'hl'); s.fill(poly(near_h), 'a', 'hr')
    leg(s, 8, 25, 30, 3, False, name='fh')       # far hind under the far haunch, a row higher
    leg(s, 17, 26, GROUND, 4, True, name='nh')   # near hind under the near haunch, lowest; ground shows between the two
    shade(s, ('hl',)); shade(s, ('hr',))
    for (x, y), r in list(s.reg.items()):
        if r == 'hr' and s.px[(x, y)] == 'a' and x >= 25: s.put(x, y, 'd', r)                 # near haunch turning
    for y in range(22, 27): s.put(14, y, 'D', 'hl')                                            # the crease
    for y in range(21, 27):                                                                     # its soft sides
        if s.px.get((13, y)) in ('a', 'A'): s.put(13, y, 'd', 'hl')
        if s.px.get((15, y)) in ('a', 'A'): s.put(15, y, 'd', 'hr')
    for (x, y) in ((23, 12), (24, 13), (25, 14), (26, 16), (26, 17)):                         # thigh line
        if s.reg.get((x, y)) == 'hr': s.put(x, y, 'd', 'hr')
    for (x, y) in ((27, 12), (28, 13), (28, 14)):                                              # back dipping to the rump
        if s.reg.get((x, y)) == 'body': s.put(x, y, 'd', 'body')
    # ear tips over the cheek
    for (x, y) in ((41, 11), (42, 10), (42, 9), (44, 12), (45, 11)): s.put(x, y, 'a', 'ear')
    if not SPIKY:   # round 2: mane on the hump up to row 0
        for x in range(15, 41):
            t0 = min([y for (xx, y), r in s.reg.items() if xx == x and r in ('body', 'hl', 'hr')] or [99])
            if t0 == 99: continue
            L = max(1, 5 - abs(x - 28) // 3) + (x % 2)
            for k in range(L):
                if t0 - 1 - k >= 0: s.put(x - k // 2, t0 - 1 - k, 'T' if k >= L - 2 else 't', 'mane')
    else:
        crest(s, range(17, 40), lambda x: max(1, 5 - abs(x - 29) // 3) // 2 + 1, ('body',))
    # scars on the near shoulder
    if big_near:
        for x0 in (31, 34, 37):
            for k in range(4): s.put(x0 + k // 2, 10 + k, 'S', 'body')
    else:
        for k in range(8): s.put(31 + k // 2, 9 + k, 'S', 'body')
    if not SPIKY:
        thorn(s, 23, 7, 6, 1); thorn(s, 27, 5, 9, 1); thorn(s, 31, 4, 9, 1); thorn(s, 35, 7, 6, 1)
    else:
        spike_row(s, ((21, 2), (25, -1), (29, -3), (33, -4), (37, -1)), -1)
    if big_near:   # the big tusk curling up past the near cheek
        tusk(s, (42, 24), [(0, 0), (1, 0), (2, -1), (3, -2), (3, -3), (4, -4), (4, -5), (4, -6), (3, -7), (3, -8)],
             [(0, 1), (1, 1), (4, -3)])
    # tail (round 4, the model-sheet tail): from the top of the crease, hanging down over it, outlined in black on
    # the hide (like every loose part) so it reads as its own thing over the haunches; the tuft clear of the legs
    tail(s, (13, 11), 'hang', ring=True)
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
    for m, name, col in ((TOP, 'thorn tips', (120, 60, 70)), (0, 'crest top', (150, 140, 110)),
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
    # round 4: just the rump / tail of every view, two rows of four at 8x, so the tails can be compared (S: hidden)
    cw_, ch_, k8 = 26, 24, 8
    strip = Image.new('RGB', (4 * (cw_ + 2) * k8, 2 * (ch_ * k8 + 24)), (20, 17, 14))
    dd = ImageDraw.Draw(strip)
    for i, dname in enumerate(ORDER):
        sp, im = v[dname], ims[dname]
        x0 = min(x for x, y in sp.px); y0 = TOP - 1
        tp = [p for p, r in sp.reg.items() if r == 'tail' and sp.px[p] != 'k']
        if tp:
            cx = (min(p[0] for p in tp) + max(p[0] for p in tp)) // 2 - x0
            cy = (min(p[1] for p in tp) + max(p[1] for p in tp)) // 2 - y0
        else:   # S: no tail; show the middle of his back end (the hips) to say so
            cx, cy = im.width // 2, 20 - y0
        f = B.floor(cw + 2 * cw_, frames[i].height, seed=7).convert('RGBA')   # floor past the cell's edges
        f.alpha_composite(frames[i], (cw_, 0))
        ox = cw_ + (cw - im.width) // 2
        box = (ox + cx - cw_ // 2, base + 1 - im.height + cy - ch_ // 2)
        crop = f.crop((box[0], box[1], box[0] + cw_, box[1] + ch_)).convert('RGB')
        px_, py_ = (i % 4) * (cw_ + 2) * k8, (i // 4) * (ch_ * k8 + 24)   # two rows of four
        strip.paste(crop.resize((cw_ * k8, ch_ * k8), Image.NEAREST), (px_, py_))
        dd.text((px_ + 4, py_ + ch_ * k8 + 6), dname.upper() + ('' if tp else ' (tail hidden behind him)'),
                fill=(230, 220, 200))
    strip.save(f'{OUT}/tails_x8.png')


if __name__ == '__main__':
    main()
