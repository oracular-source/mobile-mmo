"""Draft (Art 2, Dec 20): "Boar boss" look, ONE view (side, facing right), three takes. Not in the game.

Owner (Dec 20): "do an art pass to come up with a new boar look. We have a lot more pixels to play around with to
make him look cool." He lives at the back of the dark boar cave in Wolfwood; three tougher boars with him.
His fight: lowers his head, aims, charges in a straight line; miss = skids, open 2 s; hits a pillar = stunned 3 s.
So the head and tusks are the hero, and the wind-up has to read.

Rule kept: look first, from one view. No model sheet / 8 directions until a take is picked.

HOW IT'S DRAWN (at game size, 1 px = 1 game pixel, never drawn big and shrunk)
- Every part is placed in game pixels on a 64 x 36 grid: the body and head are filled polygons whose corners are
  game-pixel coordinates, the legs are tapered columns from a shoulder/hip joint to a hoof pixel, and the tusks,
  eye, ear, scars, thorns and mud cracks are hand-placed pixel lists. Shading is by rule per pixel (top-left
  light): top edge 'A', belly rows 'd'/'D', a dark jowl under the head, hair strokes as short dark dashes sloping
  back. The black outline 'k' is added last, 1 px around the silhouette (same as every monster).
- Poses move parts, not pixels: head drop (the snout end drops up to 5 px, the neck pivots), body bob, leg hooves.
- Colours: the thornback boar's own family (REDO_PAL.boar: same browns, pale thorn mane, pink-grey snout disc,
  red eye #ff3b30, bone tusks) so he reads as the same species; each take adds 2-4 colours of its own.

REFERENCES (Dec 20; technique only, nothing copied)
- "pixel art boar boss" / "pixel art wild boar" (PixelJoint "Flaming Boar Boss Attack", Heirey's top-down boar
  boss, Wolfie's pixel boar enemy, Elthen's wild boar sheet, Sanctum Pixel / pixelmotion boars):
  (1) a boss boar is ONE wedge: a towering shoulder hump with the mane, the back falling steeply to a small rump,
      and the head slung LOW in front of the shoulders, so the silhouette points at you like a ram;
  (2) the tusk is the brightest, cleanest pixel run on the sprite and it is drawn 2 px thick at the root so it
      survives at size; the eye stays tiny (1-2 px) and red, never a big glow;
  (3) charge anticipation: the head drops first, the rump rises, one fore hoof scrapes back twice, dirt kicks
      out behind; the run is a 4-frame gallop with the head locked low and dust puffs at the back hooves.
- "video game giant boar boss" (Immortals Fenyx Rising's legendary boar, Toram's giant boar, the Lost Crown
  boar): bosses get ONE extra feature that the normal kind doesn't have (scars and a broken tusk, a ridge of
  spikes, plates of armour) rather than a different body; size + that feature = "the king of them".
- Wild boar anatomy (photo searches returned nothing visual here, so from the boar8 notes in tools/dir_boar.py):
  long wedge head, flat forehead, flat snout disc, lower tusks curving UP and back beside the snout, small high
  ears, eye halfway from ear to snout, short thin legs under a deep chest, small hindquarters.

ROUNDS 2-3 (take A family, picked Dec 20 02:23): 'a2' = A + four of B's briar-wrapped bone thorns in the grey mane,
the charge tilting the whole head ~3 px; 'a3' / 'a3b' = spikes only (the mane replaced by a dark hide crest and 5
bone spikes, see spike_ridge); pose 'flank': 'L' draws his left side (stub near, big tusk far, the long gash).
Round 4 (owner Dec 20 13:03, "His tail just isn't reading"): a3 / a3b get the one model-sheet tail (TAILS /
draw_tail, shared with tools/dir_boarboss.py): 2 px shaft with a lit edge, a 3 x 3 light bristle tuft, black outline,
7 px root to tip; it hangs clear of the rump standing, flicks up level on the idle's ear-flick frame (tail=1) and
sticks straight out back in the charge (tail=2). 'a' / 'a2' keep their old tail.
'a2' here was rebuilt Dec 20 12:30 after its code was lost (the repo kept only round 1): its standing pose and both
flanks match the passed round-2 pictures pixel for pixel; the charge tilt is a close fit (TILT), not exact.
Run:  python3 tools/boar_boss_looks.py a3 a3b  ->  /tmp/boarboss4/a3_x4.gif, a3b_x4.gif (+ _1x.png stills)
Run:  python3 tools/boar_boss_looks.py   ->  /tmp/boarboss/take_a_x4.gif, take_b_x4.gif, take_c_x4.gif,
      /tmp/boarboss/lineup_x4.png (needs /tmp/film/cavegnaw001.png for the player; film.py cavegnaw).
"""
import json, os, re, random
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = '/tmp/boarboss'
W, H = 64, 36          # boss canvas (game px)
GROUND = 31            # hoof bottom row

# ---- the thornback boar's family colours (REDO_PAL.boar / MOB_DIRS.boar) + per-take extras -------------------
BASE = {'k': '#0b0a0f', 'A': '#8a6448', 'a': '#6a4a34', 'd': '#43301f', 'D': '#2e2016', 'T': '#e0d4b4',
        't': '#a8987a', 'p': '#a0706a', 'P': '#7a5050', 'e': '#ff3b30', 'w': '#efe6cc', 'W': '#b8ab8c',
        'h': '#3a2a1e', 'u': '#8a7f70', 'U': '#6e6458', 'H': '#9a7656'}
TAKES = {
    # A: old scarred tusker. Greyed muzzle and mane, huge curling near tusk, far tusk snapped, scars, nicked ear.
    'a': dict(BASE, A='#86664e', a='#655041', d='#41332a', D='#2b221c', T='#d8d2c4', t='#9e978a', S='#b98a7c',
              H='#97785e'),
    # B: thornback giant. Bone-pale thorn spines down the back, briar and blight moss on the shoulders.
    'b': dict(BASE, m='#56603a', M='#7c8a4a', n='#3a4128', v='#5a2a3a', V='#7d3c4e'),
    # C: mud-caked brute. Dried mud plates on shoulders, neck and brow, cracked; thick short tusks.
    'c': dict(BASE, m='#7a6a54', M='#9b8a6c', c='#3a3026', n='#5c4f3e'),
}
# A round 2 (picked, Dec 20 02:23): A + four of B's bone thorns set into the grey mane, each with a dark-red briar
# twist; the charge tilts the whole head down ~3 px (was 6: "a bit long ... exaggerated").
TAKES['a2'] = dict(TAKES['a'], v='#5a2a3a', V='#7d3c4e')
# A round 3 (owner Dec 20 12:24: "too much spikes and hair mixed ... I'm leaning spikes ... maybe not blood"):
# the grey hair mane is gone; a ridge of bone spikes raked back along the withers and spine, dark hide under it.
# a3: plain bone spikes; a3b: the same with the tips a shade darker (old, stained bone, no blood).
TAKES['a3'] = dict(TAKES['a'], g='#d2c6a6', G='#93866a', b='#b0946f', B='#6f5641')   # b / B: the tail tuft (round 4)
TAKES['a3b'] = dict(TAKES['a3'], z='#a3916f', Z='#7a6a50')
AFAM = ('a', 'a2', 'a3', 'a3b')   # the take-A family: same body, head, tusks, scars
TILT = (2, 35, 20, 0.6)   # head tilt on the charge (fit to the passed round-2 clip)
PAD = 5                            # rows above row 0 for thorn/spike tips (a2/a3 images are 64 x 41)


# ---- tiny raster helpers (everything in game pixels) ---------------------------------------------------------
def poly_fill(pts):
    """Pixels whose centres fall inside the polygon (even-odd)."""
    out = set()
    ys = [p[1] for p in pts]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        cy = y + 0.5
        xs = []
        for i in range(len(pts)):
            (x1, y1), (x2, y2) = pts[i], pts[(i + 1) % len(pts)]
            if (y1 <= cy < y2) or (y2 <= cy < y1):
                xs.append(x1 + (cy - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            for x in range(int(round(xs[i])), int(round(xs[i + 1]))):
                out.add((x, y))
    return out


class Spr:
    def __init__(s):
        s.px = {}       # (x,y) -> letter
        s.reg = {}      # (x,y) -> region name
    def put(s, x, y, c, r=None):
        if 0 <= x < W and -PAD <= y < H:
            s.px[(x, y)] = c
            if r: s.reg[(x, y)] = r
    def fill(s, pts, c, r):
        for (x, y) in pts: s.put(x, y, c, r)
    def outline(s):
        add = []
        for (x, y) in list(s.px):
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                q = (x + dx, y + dy)
                if q not in s.px: add.append(q)
        for (x, y) in add: s.put(x, y, 'k', 'k')


def leg(s, top, hoof, w0, w1, near, knee=None):
    """A tapered leg from joint `top` to hoof pixel `hoof` (bottom-left of a 2-row hoof). Near legs lit on the
    front edge; far legs all dark. Optional knee for a lifted/bent leg."""
    segs = [(top, knee), (knee, hoof)] if knee else [(top, hoof)]
    total = sum(abs(b[1] - a[1]) + 1 for a, b in segs)
    n = 0
    for (x0, y0), (x1, y1) in segs:
        rows = max(1, abs(y1 - y0))
        for i in range(rows + 1):
            t = i / rows
            y = round(y0 + (y1 - y0) * t)
            cx = x0 + (x1 - x0) * t
            ww = round(w0 + (w1 - w0) * (n + i) / total)
            xl = round(cx - ww / 2)
            for x in range(xl, xl + ww):
                last = (x == xl + ww - 1)
                if near:
                    c = 'd' if last or x == xl + ww - 2 and ww > 2 else 'a'
                    if x == xl: c = 'A' if ww > 3 else 'a'
                else:
                    c = 'D'
                # inside the body only the bottom 2 rows of the leg top show (the leg grows out of the belly)
                if s.reg.get((x, y)) == 'body' and s.reg.get((x, y + 1)) == 'body': continue
                s.put(x, y, c, 'leg')
        n += rows
    # hoof: 2 rows, a little wider at the toe
    hx, hy = hoof
    ww = max(2, round(w1))
    xl = round(hx - ww / 2)
    for x in range(xl, xl + ww + 1):
        s.put(x, hy, 'h' if near else 'k', 'hoof')
        s.put(x, hy + 1, 'h' if near else 'k', 'hoof')
    if near: s.put(xl + ww, hy, 'U', 'hoof')


# ---- the boar --------------------------------------------------------------------------------------------------
def boar(take, pose):
    """pose: dict(drop=head drop 0..5, bob=body dy, ear=0/1, legs={name:(hoof dx, lift)}, snort=0/1,
    rump=rump raise px, mouth=0/1)."""
    s = Spr()
    drop = pose.get('drop', 0); bob = pose.get('bob', 0); rump = pose.get('rump', 0)
    lg = pose.get('legs', {})
    flank = pose.get('flank', 'R')    # 'L' = drawn showing his LEFT flank (for the left-facing views, mirrored)
    sub = take
    if take in AFAM: take = 'a'
    C = take == 'c'
    by = bob
    # body polygon: withers hump high at the front, back falling to a small rump (rump can rise in the wind-up)
    if take == 'c':   # brute: lower, longer, squarer
        body = [(7, 17 - rump), (10, 13 - rump), (17, 11), (25, 8), (32, 6), (38, 7), (41, 11), (42, 20),
                (39, 26), (28, 27), (16, 26), (10, 24), (6, 21)]
    else:            # tall wedge: withers hump, back falling steeply to a small rump
        body = [(8, 17 - rump), (11, 13 - rump), (17, 11), (23, 8), (28, 5), (32, 4), (36, 5), (39, 8), (41, 18),
                (38, 26), (28, 26), (17, 25), (12, 24), (8, 21)]
    body = [(x, y + by) for x, y in body]
    # legs (far first, behind the body). joints sit inside the body.
    def L(name, top, hoof, w0, w1, near):
        dx, lift = lg.get(name, (0, 0))
        hx, hy = hoof[0] + dx, hoof[1] - lift
        knee = None
        if lift >= 2:
            knee = (round((top[0] + hx) / 2 + 2), round((top[1] + by + hy) / 2))
        leg(s, (top[0], top[1] + by), (hx, hy), w0, w1, near, knee)
    L('ff', (32, 24), (33, GROUND - 1), 5, 2, False)
    L('fb', (13, 22), (11, GROUND - 1), 5, 2, False)
    s.fill(poly_fill(body), 'a', 'body')
    L('nf', (36, 23), (37, GROUND - 1), 6, 2, True)
    L('nb', (17, 21), (15, GROUND - 1), 7, 2, True)

    # head: a long wedge from the neck down to the snout disc. drop shears the far end down (pivot at x=38).
    def hd(x, y):
        if sub != 'a':   # round 2 on: the head tilts as one piece, the snout end ~3 px at most
            t = drop / 5 * max(0, x - TILT[1])
            return (x - round(TILT[3] * t * t / 100), y + by + round(TILT[0] * t / TILT[2]))
        return (x, y + by + round(drop * max(0, x - 38) / 14))
    # the head hangs LOW: flat forehead sloping down to a snout disc near knee height
    if C:
        head = [(35, 8), (41, 8), (47, 13), (53, 18), (55, 20), (55, 27), (50, 28), (44, 28), (37, 25)]
    else:
        head = [(35, 7), (40, 7), (46, 12), (52, 18), (55, 20), (55, 26), (51, 27), (45, 27), (38, 25)]
    head = [hd(*p) for p in head]
    s.fill(poly_fill(head), 'a', 'head')

    # ---- shading by rule (top-left light, hue-shifted ramp A > a > d > D) ----
    filled = dict(s.px)
    for (x, y), c in filled.items():
        r = s.reg.get((x, y))
        if r not in ('body', 'head'): continue
        above = (x, y - 1) in filled and s.reg.get((x, y - 1)) in ('body', 'head')
        above2 = (x, y - 2) in filled and s.reg.get((x, y - 2)) in ('body', 'head')
        below = (x, y + 1) in filled and s.reg.get((x, y + 1)) in ('body', 'head')
        below2 = (x, y + 2) in filled and s.reg.get((x, y + 2)) in ('body', 'head')
        left = (x - 1, y) in filled
        col = 'a'
        if not above or not above2 or not left: col = 'A'
        if not below2: col = 'd'
        if not below: col = 'D'
        s.put(x, y, col, r)
    # lit shoulder hump: a warm band 2-3 rows under the top edge over the withers (the light hits it first)
    for (x, y), r in list(s.reg.items()):
        if r == 'body' and 24 <= x <= 38 and s.px[(x, y)] == 'a':
            up = [(x, y - k) in s.reg and s.reg[(x, y - k)] == 'body' for k in (1, 2, 3, 4)]
            if up[0] and up[1] and not all(up): s.put(x, y, 'H', 'body')
    # rump in a little shade, belly/chest shadow under the head
    for (x, y), r in list(s.reg.items()):
        if r == 'body' and x >= 37 and y >= 18 + by and s.px[(x, y)] in 'Aa': s.put(x, y, 'd', r)
        if r == 'body' and x <= 9 and s.px[(x, y)] == 'a': s.put(x, y, 'd', r)
    # shoulder crease: a dark curve behind the shoulder so the front reads as one big muscle mass
    for (x, y) in ((27, 9), (27, 10), (26, 11), (26, 12), (26, 13), (26, 14), (27, 15), (27, 16), (28, 17),
                   (28, 18), (29, 19), (29, 20), (30, 21), (30, 22)):
        q = (x, y + by)
        if s.reg.get(q) == 'body' and s.px[q] != 'D': s.put(q[0], q[1], 'd', 'body')
    # haunch line: the thigh curve over the hind leg
    for (x, y) in ((13, 15), (14, 16), (15, 17), (16, 18), (17, 19), (18, 20), (18, 21)):
        q = (x, y + by)
        if s.reg.get(q) == 'body' and s.px[q] != 'D': s.put(q[0], q[1], 'd', 'body')
    # a few long bristle strokes running down-back off the mane
    for (x0, y0, n) in ((33, 8, 4), (30, 8, 3), (22, 11, 3), (36, 11, 3), (19, 13, 2)):
        for k in range(n):
            q = (x0 - k, y0 + k + by)
            if s.reg.get(q) == 'body' and s.px[q] == 'a': s.put(q[0], q[1], 'd', 'body')
    # jowl: dark cheek under the eye, sloping back into the neck
    for (x, y), r in list(s.reg.items()):
        if r == 'head' and 39 <= x <= 47:
            yb = hd(x, 0)[1] - by
            if y >= 21 + yb + by and s.px[(x, y)] != 'D': s.put(x, y, 'd', 'head')
    # neck seam: a dark line where the head meets the shoulder (reads the head as its own mass)
    for y in range(11, 23):
        q = (38, y + by + (1 if y > 17 else 0) * 0)
        if s.reg.get(q) in ('head', 'body') and s.px[q] in 'Aa': s.put(q[0], q[1], 'd', 'head')
    # snout disc: flat pink-grey disc at the very front
    sx = 55
    sy0, sy1 = hd(sx, 20)[1], hd(sx, 26)[1]
    for y in range(sy0, sy1 + 1):
        s.put(sx - 1, y, 'P', 'snout'); s.put(sx, y, 'p', 'snout'); s.put(sx + 1, y, 'P' if y in (sy0, sy1) else 'p', 'snout')
    s.put(sx + 1, sy0 + 2, 'D', 'snout'); s.put(sx + 1, sy0 + 3, 'D', 'snout')   # nostril
    s.put(sx - 1, sy0, 'A', 'head')
    # mouth line
    for x in range(45, 54):
        q = hd(x, 25)
        if s.reg.get(q) == 'head': s.put(q[0], q[1], 'D', 'head')

    # eye: small, high, halfway from ear to snout. 2 px (a bright core and a dark socket under the brow).
    ex, ey = hd(43, 13)
    s.put(ex, ey, 'e', 'eye'); s.put(ex + 1, ey, 'e', 'eye')
    s.put(ex - 1, ey - 1, 'D', 'brow'); s.put(ex, ey - 1, 'D', 'brow'); s.put(ex + 1, ey - 1, 'D', 'brow')
    s.put(ex + 2, ey - 1, 'D', 'brow')
    # ear: small and pointed, set high and back. ear=1 flicks it back/down.
    ear = pose.get('ear', 0)
    if ear == 0:
        epx = [(38, 7), (39, 7), (40, 7), (38, 6), (39, 6), (39, 5), (39, 4), (40, 6)]
    else:
        epx = [(38, 7), (39, 7), (40, 7), (37, 6), (38, 6), (36, 5), (37, 5), (35, 5)]
    for (x, y) in epx:
        s.put(x, y + by + (drop > 2), 'a' if y >= 6 else 'A', 'ear')
    s.put(39 if ear == 0 else 38, 6 + by + (drop > 2), 'P', 'ear')   # inside of the ear

    # ---- per-take hero details --------------------------------------------------------------------------------
    if take == 'a':
        # mane: long shaggy grizzled mane from crown to mid-back, longest over the withers, tips sweeping back
        for x in (range(20, 41) if sub in ('a', 'a2') else ()):
            top = min(y for (xx, y) in s.px if xx == x and s.reg.get((xx, y)) in ('body', 'head', 'ear'))
            L_ = max(0, 5 - abs(x - 32) // 3) if x < 38 else 2
            if x % 2 == 0: L_ += 1
            for k in range(L_):
                if sub != 'a' and top - 1 - k < 0: break     # the hair stops at the mane-top row
                s.put(x - k // 2, top - 1 - k, 'T' if k >= L_ - 2 else 't', 'mane')
        # grey muzzle: snout end of the head greys out
        for (x, y), r in list(s.reg.items()):
            if r == 'head' and x >= 48:
                s.put(x, y, {'A': 'u', 'a': 'U', 'd': 'h', 'D': 'D'}.get(s.px[(x, y)], s.px[(x, y)]), 'head')
        if flank == 'L':
            # his LEFT flank: one long old gash over the shoulder, the ear whole, the snapped stub near and the big
            # right tusk on the far side of the snout (darker, it is in the snout's shadow)
            for k in range(9):
                q = (27 + k // 2, 9 + k + by)
                if s.reg.get(q) == 'body': s.put(q[0], q[1], 'S', 'body')
            base = hd(51, 26)
            for dx, dy in ((5, -11), (5, -10), (6, -9), (6, -8), (7, -7), (7, -6), (7, -5), (6, -4), (6, -3)):
                if (base[0] + dx, base[1] + dy) not in s.px: s.put(base[0] + dx, base[1] + dy, 'W', 'tusk')
            for dx, dy in ((2, -2), (1, -1), (2, -1), (0, 0), (1, 0)): s.put(base[0] + dx, base[1] + dy, 'w', 'tusk')
            for dx, dy in ((3, -2), (0, 1), (1, 1)): s.put(base[0] + dx, base[1] + dy, 'W', 'tusk')
        # scars: three pale claw lines across the shoulder, one across the brow
        for (x0, y0) in (((28, 11), (31, 12), (34, 13)) if flank == 'R' else ()):
            for k in range(5):
                q = (x0 + k // 2, y0 + k + by)
                if s.reg.get(q) == 'body': s.put(q[0], q[1], 'S', 'body')
        b = hd(45, 13)
        if flank == 'R': s.put(b[0], b[1], 'S', 'head'); s.put(b[0] + 1, b[1] + 1, 'S', 'head')
        # nicked ear tip
        s.px.pop((39, 4 + by + (drop > 2)), None) if ear == 0 and flank == 'R' else None
        # HUGE near tusk: 2 px at the root, curling up in front of the cheek, past the snout top, tip hooking back
        base = hd(51, 26)
        curl = [(0, 0), (1, 0), (2, 0), (1, 1), (2, 1), (3, 0), (3, -1), (4, -1), (4, -2), (5, -2), (5, -3),
                (5, -4), (6, -4), (5, -5), (6, -5), (5, -6), (5, -7), (4, -8), (4, -9), (3, -9), (3, -10)]
        if flank == 'L': curl = []
        for dx, dy in curl:
            s.put(base[0] + dx, base[1] + dy, 'w', 'tusk')
        for dx, dy in (((0, 1), (3, 1), (4, 0), (6, -3), (6, -6), (5, -8)) if flank == 'R' else ()):
            s.put(base[0] + dx, base[1] + dy, 'W', 'tusk')
        # far tusk snapped: a short ragged stub
        fb = hd(48, 25)
        if flank == 'R':
            s.put(fb[0], fb[1], 'W', 'tusk'); s.put(fb[0] + 1, fb[1] - 1, 'W', 'tusk'); s.put(fb[0] + 1, fb[1], 't', 'tusk')
        if sub == 'a2':
            # four of B's bone thorns set into the mane over the withers, raked back, a briar twist on each
            for x0, y0, L_ in ((25, 6, 6), (29, 4, 8), (33, 3, 8), (37, 5, 6)):
                pts = []
                for k in range(L_):
                    q = (x0 - (k * 2) // 3, y0 - k + by)
                    pts.append(q)
                    s.put(q[0], q[1], 'w' if k >= L_ - 3 else 'W', 'thorn')
                    if k < L_ - 2: s.put(q[0] + 1, q[1], 'h', 'thorn')
                wx, wy = pts[L_ - 4]
                s.put(wx - 1, wy, 'v', 'thorn'); s.put(wx, wy, 'V', 'thorn'); s.put(wx + 1, wy - 1, 'v', 'thorn')
        if sub in ('a3', 'a3b'):
            spike_ridge(s, sub, by)
    elif take == 'b':
        # thorns: a row of tall bone-pale spines down the back, longest over the withers, raked back
        tops = {}
        for (xx, y), r in s.reg.items():
            if r in ('body', 'head'): tops[xx] = min(tops.get(xx, 99), y)
        for x0, L_ in ((12, 3), (16, 4), (20, 5), (24, 7), (28, 8), (32, 9), (35, 7), (38, 5), (41, 3)):
            ty = tops.get(x0, 20)
            for k in range(L_):
                xx = x0 - (k * 2) // 3 if L_ > 4 else x0 - k // 2
                yy = ty - k
                s.put(xx, yy, 'T' if k < L_ - 1 else 'w', 'thorn')
                if k < L_ // 2: s.put(xx + 1, yy, 't', 'thorn')
            # a little briar wrap at each thorn's base
            s.put(x0 + 1, ty, 'v', 'body'); s.put(x0 + 2, ty + 1, 'V', 'body')
        # short bristle between thorns
        for x in range(13, 40):
            if x in tops and (x % 4) in (1, 2) and (x, tops[x] - 1) not in s.px:
                s.put(x, tops[x] - 1, 't', 'mane')
        # blight moss: a ragged mat along the spine between the thorns, strands hanging down the flank
        for x in range(13, 39):
            if x not in tops: continue
            t0 = tops[x]
            depth = 2 if (x * 7) % 5 else 1
            for k in range(1, 1 + depth):
                q = (x, t0 + k)
                if s.reg.get(q) == 'body': s.put(q[0], q[1], 'M' if k == 1 else 'm', 'body')
            if x % 4 == 1:
                for k in range(depth + 1, depth + 2 + (x % 3)):
                    q = (x, t0 + k)
                    if s.reg.get(q) == 'body': s.put(q[0], q[1], 'n', 'body')
        # tusks: a clean long pair, the near one sweeping up past the snout
        base = hd(51, 26)
        for dx, dy in ((0, 0), (1, 0), (2, 0), (2, -1), (3, -1), (3, -2), (4, -3), (4, -4), (4, -5), (4, -6),
                       (3, -7)):
            s.put(base[0] + dx, base[1] + dy, 'w', 'tusk')
        for dx, dy in ((0, 1), (1, 1), (3, 0), (5, -4)): s.put(base[0] + dx, base[1] + dy, 'W', 'tusk')
        fb = hd(48, 25)
        for dx, dy in ((0, 0), (1, -1), (1, -2), (2, -3)):
            s.put(fb[0] + dx, fb[1] + dy, 'W', 'tusk')
    else:
        # mud plates: cracked dried-mud armour over the shoulder, neck and brow (lit plate top 'M', mud 'm')
        rag = [0, 1, 1, 0, -1, 0, 1, 2, 1, 0, 0, 1, -1, 0, 1, 1, 0, 2, 1, 0]
        plates = [(25, 8, 41, 19), (40, 10, 49, 15), (16, 11, 25, 16)]
        for pi, (x0, y0, x1, y1) in enumerate(plates):
            for (x, y), r in list(s.reg.items()):
                yy = y - (by if r == 'body' else 0)
                if r in ('body', 'head') and x0 <= x <= x1:
                    yt = y0 if r == 'body' else hd(x, y0)[1] - by
                    yb = (y1 if r == 'body' else hd(x, y1)[1] - by) + rag[(x + pi * 7) % len(rag)]
                    if x in (x0, x1): yb -= 2
                    if yt <= yy <= yb:
                        up = (x, y - 1) not in s.reg or s.reg[(x, y - 1)] not in ('body', 'head')
                        c = 'M' if up or yy == yt else ('n' if yy == yb else 'm')
                        if c == 'm' and (x * 5 + yy * 3) % 7 == 0: c = 'M'      # lumpy dried clods catching light
                        if c == 'm' and (x * 3 + yy * 5) % 11 == 0: c = 'n'
                        s.put(x, y, c, r)
        # cracks: a jagged dark network; plate edges with a dark lip underneath
        cracks = [(30, 10), (31, 11), (31, 12), (32, 13), (33, 13), (34, 14), (34, 15), (35, 16), (29, 14),
                  (30, 15), (31, 15), (36, 11), (37, 12), (37, 13), (38, 14), (22, 12), (23, 13), (23, 14),
                  (27, 16), (28, 17), (28, 18), (39, 17), (40, 18)]
        for (x, y) in cracks:
            q = (x, y + by)
            if s.reg.get(q) == 'body': s.put(q[0], q[1], 'c', 'body')
        for x in range(26, 42):
            q = (x, 21 + by)
            if s.reg.get(q) == 'body' and x % 3: s.put(q[0], q[1], 'c', 'body')
        for (x, y) in ((19, 13), (20, 14), (21, 14), (26, 12), (25, 13), (33, 9), (34, 10), (40, 15), (39, 16)):
            q = (x, y + by)
            if s.reg.get(q) == 'body': s.put(q[0], q[1], 'c', 'body')
        for (x, y) in ((43, 12), (44, 13), (46, 12)):
            q = hd(x, y)
            if s.reg.get(q) == 'head': s.put(q[0], q[1], 'c', 'head')
        # mud drips hanging off the plate's lower edge
        for x in (28, 32, 35, 39):
            s.put(x, 22 + by, 'n', 'body'); s.put(x, 23 + by, 'n', 'body')
        # short stiff mane, mud-clumped into blunt spikes
        tops = {}
        for (xx, y), r in s.reg.items():
            if r in ('body', 'head'): tops[xx] = min(tops.get(xx, 99), y)
        for x0, L_ in ((14, 2), (18, 2), (22, 3), (26, 3), (30, 4), (34, 4), (37, 3)):
            ty = tops.get(x0, 20)
            for k in range(L_):
                s.put(x0 - k // 2, ty - 1 - k, 'M' if k == L_ - 1 else 'n', 'mane')
                s.put(x0 + 1 - k // 2, ty - 1 - k, 'm', 'mane')
        # thick short tusks: blunt ivory hooks, 2 px wide all the way
        base = hd(50, 25)
        for dx, dy in ((0, 0), (1, 0), (1, -1), (2, -1), (2, -2), (3, -2), (3, -3), (2, -3), (3, -4)):
            s.put(base[0] + dx, base[1] + dy, 'w', 'tusk')
        s.put(base[0], base[1] + 1, 'W', 'tusk'); s.put(base[0] + 1, base[1] + 1, 'W', 'tusk')
        s.put(base[0] + 4, base[1] - 3, 'W', 'tusk')
        fb = hd(47, 25)
        for dx, dy in ((0, 0), (1, 0), (1, -1), (2, -2)):
            s.put(fb[0] + dx, fb[1] + dy, 'W', 'tusk')

    # tail: thin, a tuft at the end; flicks with the ear
    tx, ty = 7, 15 - rump + by
    if sub in ('a3', 'a3b'):   # round 4: the one model-sheet tail (see TAILS): hangs / swishes / straight back
        draw_tail(s, (9, 14 - rump + by), ('side', 'swish', 'run')[pose.get('tail', 0)])
    elif pose.get('tail', 0) in (0, 2):   # older takes: no run pose for the tail
        for (x, y) in ((tx - 1, ty), (tx - 2, ty + 1), (tx - 2, ty + 2), (tx - 3, ty + 3)): s.put(x, y, 'd', 'tail')
        s.put(tx - 3, ty + 4, 'D', 'tail'); s.put(tx - 4, ty + 4, 'D', 'tail')
    else:
        for (x, y) in ((tx - 1, ty), (tx - 2, ty), (tx - 3, ty - 1)): s.put(x, y, 'd', 'tail')
        s.put(tx - 4, ty - 1, 'D', 'tail'); s.put(tx - 4, ty - 2, 'D', 'tail')
    s.outline()
    # snort puff / dust (drawn after the outline: loose particles, no outline)
    fx = []
    if pose.get('snort'):
        n = hd(57, 24)
        for (dx, dy, c) in pose['snort']:
            fx.append((n[0] + dx, n[1] + dy, c))
    for (x, y, c) in pose.get('dust', []):
        fx.append((x, y, c))
    for (x, y, c) in fx:
        if (x, y) not in s.px and 0 <= x < W and 0 <= y < H: s.px[(x, y)] = c
    return s


# ---- the tail (round 4, owner Dec 20 13:03: "His tail just isn't reading. Make sure that all the tails stay
# consistent in size and look from different views.") ---------------------------------------------------------------
# ONE tail, measured, used by every view (tools/dir_boarboss.py too). A thin tail from the top of the rump with a flat
# tufted tip (a little flag of bristles):
# - shaft 2 px thick: lit edge 'A' on the light side, 'd' on the other; tuft 3 px wide x 3 rows of bristle ('b' light,
#   'B' its dark side), the last row ragged (two tips); black outline 'k' all round, also where it lies on the hide.
# - 7 px from the root to the tuft tip in every view (root + 3 shaft rows + 3 tuft rows hanging; 7 columns straight
#   back), N only 6 (it hangs toward the camera: one shaft row foreshortened).
# 'O' / 'o' = the root (lit / shade), the pixel touching the rump; templates face right, light from the top-left
# (the left-facing views are mirrored, the light flips with them as everywhere else).
TAILS = {
    'side': """
...AAAO
.AAdddd
Ad.....
Ad.....
bbB....
bbB....
b.B....""",            # E / W / SE / SW: out back off the rump's top, a kink, then hanging clear of the rump
    'swish': """
..AAAAO
.Adddd.
bbB....
bbB....
b.B....""",            # idle flick: the same tail flicked up level, the tuft dropping off its end (one frame)
    'run': """
bbbAAAO
.bbdddd
BBB....""",            # the charge: straight out back, the tuft flagging behind
    'hang': """
Od.
Ad.
Ad.
Ad.
bbB
bbB
b.B""",                # NE / NW: hanging down the crease between the haunches
    'hang_n': """
Od.
Ad.
Ad.
bbB
bbB
b.B""",                # N: the same, one shaft row foreshortened
}


def tail_px(kind):
    """The template as (dx, dy, colour) from its root."""
    rows = TAILS[kind].strip('\n').split('\n')
    pts, root = [], None
    for y, r in enumerate(rows):
        for x, c in enumerate(r):
            if c in 'Oo': root = (x, y); c = 'A' if c == 'O' else 'd'
            if c != '.': pts.append((x, y, c))
    return [(x - root[0], y - root[1], c) for x, y, c in pts]


def draw_tail(s, root, kind, ring=False):
    """Paint the tail with its root at `root`. ring=True (it lies over the hide: N / NE / NW): a black outline round
    it where it sits on the body, except above the root (it grows out of the rump there)."""
    pts = [(root[0] + dx, root[1] + dy, c) for dx, dy, c in tail_px(kind)]
    own = {(x, y) for x, y, c in pts}
    for x, y, c in pts: s.put(x, y, c, 'tail')
    if ring:
        for x, y, c in pts:
            for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if q not in own and q[1] >= root[1] and q in s.px: s.put(q[0], q[1], 'k', 'tail')


SPIKES = ((21, 2), (25, -1), (29, -3), (33, -4), (37, -1))   # (x where it leaves the ridge, tip row)


def spike_ridge(s, sub, by):
    """Round 3 (a3 / a3b): no hair. Where the grey mane sat, a crest of dark bare hide (same outline height, half
    as tall: it keeps his high shoulder hump), and out of it five bone spikes raked back along the spine, longest
    over the withers (tip on the thorn-tip row -4, as in round 2), short at the crown and mid-back. Each spike is a
    raked cone: 3 px at the root, 2 px for its lower two-thirds (lit left 'g', shade right 'G'), 1 px tip. a3b: the top
    2 px stained a shade darker ('z', the tip 'Z'), no blood."""
    tops = {}
    for (xx, y), r in s.reg.items():
        if r in ('body', 'head', 'ear'): tops[xx] = min(tops.get(xx, 99), y)
    # dark hide crest: half the old mane's height, lit top edge 'a', the rest 'd', a 'D' seam at its foot
    crest = {}
    for x in range(20, 41):
        L_ = (max(0, 5 - abs(x - 32) // 3) if x < 38 else 2) // 2 + 1
        t = tops[x]
        for k in range(L_):
            y = t - 1 - k
            if y < 0: break
            s.put(x, y, 'a' if k == L_ - 1 else 'd', 'crest')
            crest[x] = y
        if s.reg.get((x, t)) == 'body' and x < 38: s.put(x, t, 'd', 'body')
    for x0, tip in SPIKES:
        root = crest.get(x0, tops[x0]) + by * 0
        L_ = root - (tip + by)
        for k in range(L_):
            q = (x0 - (k + 1) // 2, root - 1 - k)
            c = 'g'
            if sub == 'a3b' and k >= L_ - 2: c = 'Z' if k == L_ - 1 else 'z'
            s.put(q[0], q[1], c, 'thorn')
            if k < (2 * L_) // 3: s.put(q[0] + 1, q[1], 'G', 'thorn')
        s.put(x0 - 1, root, 'G', 'thorn'); s.put(x0, root, 'g', 'thorn'); s.put(x0 + 1, root, 'G', 'thorn')
        s.put(x0 + 2, root, 'h', 'thorn')


# ---- animations (true game timings, ms) ------------------------------------------------------------------------
DUSTC = 'Y'
def anims():
    idle = [  # breathing, ear flick + tail, snort
        (dict(), 600),
        (dict(bob=1), 550),
        (dict(), 500),
        (dict(ear=1, tail=1), 110),
        (dict(ear=0, tail=0), 400),
        (dict(drop=1, snort=[(1, 0, 'Q'), (2, 1, 'q')]), 120),
        (dict(drop=0, snort=[(3, 0, 'q'), (4, 1, 'q'), (5, 0, 'Q')]), 140),
    ]
    paw = lambda dx, lift: {'nf': (dx, lift)}
    wind = [  # head lowers, rump rises, near fore hoof scrapes back twice, dirt kicks out behind it
        (dict(drop=2, rump=1), 170),
        (dict(drop=4, rump=2, bob=1, legs=paw(2, 3)), 150),
        (dict(drop=5, rump=2, bob=1, legs=paw(-3, 0), dust=[(31, GROUND, 'q'), (29, GROUND - 1, 'Q'), (27, GROUND - 2, 'q')]), 130),
        (dict(drop=5, rump=2, bob=1, legs=paw(2, 3), dust=[(26, GROUND - 2, 'q'), (24, GROUND - 3, 'q')]), 150),
        (dict(drop=5, rump=2, bob=1, legs=paw(-3, 0), dust=[(31, GROUND, 'q'), (29, GROUND - 1, 'Q'), (27, GROUND - 2, 'q')]), 130),
        (dict(drop=5, rump=2, bob=2, legs=paw(0, 0), dust=[(25, GROUND - 2, 'q')]), 260),   # the held aim
    ]
    run = [  # gallop, head locked low; dust puffs off the back hooves; the tail straight out back (a3 on)
        (dict(drop=5, tail=2, bob=1, legs={'nf': (5, 2), 'ff': (3, 1), 'nb': (-5, 0), 'fb': (-4, 0)},
              dust=[(6, GROUND, 'Q'), (4, GROUND - 1, 'q')]), 90),
        (dict(drop=5, tail=2, bob=0, legs={'nf': (2, 0), 'ff': (5, 2), 'nb': (-2, 1), 'fb': (-1, 2)},
              dust=[(3, GROUND - 2, 'q'), (1, GROUND - 3, 'q')]), 90),
        (dict(drop=5, tail=2, bob=2, legs={'nf': (-4, 0), 'ff': (-2, 0), 'nb': (3, 2), 'fb': (4, 3)}), 90),
        (dict(drop=5, tail=2, bob=1, legs={'nf': (-1, 1), 'ff': (0, 2), 'nb': (1, 0), 'fb': (-2, 0)},
              dust=[(8, GROUND, 'q')]), 90),
    ]
    return idle, wind, run


FX = {'Q': '#5a4c3c', 'q': '#463b2f', 'Y': '#5a4c3c'}   # dust / snort breath, dim (cave light)


def to_img(s, pal, pad=0):
    """pad: extra rows on top (round 2 on: the thorn / spike tips go up to row -4), image 64 x (36 + pad)."""
    im = Image.new('RGBA', (W, H + pad), (0, 0, 0, 0))
    for (x, y), c in s.px.items():
        if y + pad < 0: continue
        col = pal.get(c) or FX.get(c)
        im.putpixel((x, y + pad), tuple(int(col[i:i + 2], 16) for i in (1, 3, 5)) + (255,))
    return im


# ---- the normal thornback boar (side 'e', from the game data) and the player (from a film still) ---------------
def normal_boar():
    src = open(os.path.join(ROOT, 'js/data/mob_dirs.js')).read()
    i = src.index('boar:{') + 5
    depth = 0
    for j in range(i, len(src)):
        if src[j] == '{': depth += 1
        elif src[j] == '}':
            depth -= 1
            if depth == 0: break
    d = json.loads(src[i:j + 1])
    rows, pal = d['v']['e']['stand'], d['pal']
    im = Image.new('RGBA', (len(rows[0]), len(rows)), (0, 0, 0, 0))
    for y, r in enumerate(rows):
        for x, c in enumerate(r):
            if c != '.':
                col = pal[c]
                im.putpixel((x, y), tuple(int(col[k:k + 2], 16) for k in (1, 3, 5)) + (255,))
    bb = im.getbbox()
    return im.crop(bb)


def player():
    p = '/tmp/film/cavegnaw001.png'
    src = Image.open(p).convert('RGB')
    box = (114, 101, 128, 119)
    out = Image.new('RGBA', (box[2] - box[0], box[3] - box[1]), (0, 0, 0, 0))
    for y in range(box[1], box[3]):
        row = [src.getpixel((x, y)) for x in range(box[0], box[2])]
        ks = [i for i, c in enumerate(row) if sum(c) < 40]
        for i, c in enumerate(row):
            keep = (ks and ks[0] <= i <= ks[-1]) or (not ks and sum(c) > 200)
            if keep: out.putpixel((i, y - box[1]), c + (255,))
    return out.crop(out.getbbox())


# ---- the dim cave floor --------------------------------------------------------------------------------------
def floor(w, h, seed=3):
    rnd = random.Random(seed)
    im = Image.new('RGB', (w, h), (0x24, 0x1f, 0x19))
    cols = [(0x2a, 0x24, 0x1d), (0x2e, 0x28, 0x1f), (0x1f, 0x1a, 0x15), (0x33, 0x2b, 0x22)]
    for _ in range(w * h // 14):
        x, y = rnd.randrange(w), rnd.randrange(h)
        c = rnd.choice(cols)
        im.putpixel((x, y), c)
        if rnd.random() < 0.3 and x + 1 < w: im.putpixel((x + 1, y), c)
    for _ in range(w * h // 260):   # pebbles
        x, y = rnd.randrange(w - 2), rnd.randrange(h - 1)
        im.putpixel((x, y), (0x3b, 0x31, 0x28)); im.putpixel((x + 1, y), (0x30, 0x29, 0x21))
        im.putpixel((x, y + 1), (0x1a, 0x16, 0x12))
    return im


def shadow(im, x, y, w):
    """A soft oval of darker floor under a creature (2 rows)."""
    for dy, ww in ((0, w), (1, w - 4)):
        for xx in range(x + (w - ww) // 2, x + (w + ww) // 2):
            if 0 <= xx < im.width and 0 <= y + dy < im.height:
                r, g, b = im.getpixel((xx, y + dy))[:3]
                im.putpixel((xx, y + dy), (int(r * 0.6), int(g * 0.6), int(b * 0.6)))


def scene(boss_img, nb, pl, w=150, h=46, dx_boss=0, pad=0):
    """Player, then the normal boar, then the boss, all on one ground line."""
    bg = floor(w, h)
    gy = h - 6                    # ground row (feet bottom)
    px_, bx_, sx_ = 4, 24, 60 + dx_boss
    shadow(bg, px_ + 1, gy - 1, pl.width - 2)
    shadow(bg, bx_ + 2, gy - 1, nb.width - 4)
    bb = boss_img.getbbox()
    shadow(bg, sx_ + bb[0] + 2, gy - 1, bb[2] - bb[0] - 6)
    bg = bg.convert('RGBA')
    bg.alpha_composite(pl, (px_, gy - pl.height))
    bg.alpha_composite(nb, (bx_, gy - nb.height))
    bg.alpha_composite(boss_img, (sx_, gy - (GROUND + 2) - pad))
    return bg


def save_gif(frames, durs, path, k=4):
    big = [f.convert('RGB').resize((f.width * k, f.height * k), Image.NEAREST) for f in frames]
    # one shared palette over every frame, max coverage, no dithering
    strip = Image.new('RGB', (big[0].width, big[0].height * len(big)))
    for i, f in enumerate(big): strip.paste(f, (0, i * big[0].height))
    pq = strip.quantize(colors=255, method=Image.Quantize.MAXCOVERAGE, dither=Image.Dither.NONE)
    q = [f.quantize(palette=pq, dither=Image.Dither.NONE) for f in big]
    q[0].save(path, save_all=True, append_images=q[1:], duration=durs, loop=0, disposal=1, optimize=False)


def main():
    os.makedirs(OUT, exist_ok=True)
    nb, pl = normal_boar(), player()
    idle, wind, run = anims()
    lineup = []
    for take in 'abc':
        pal = TAKES[take]
        frames, durs = [], []
        seq = idle * 2 + wind + [(dict(drop=5, rump=2, bob=2), 120)] + run * 4
        for i, (pose, ms) in enumerate(seq):
            img = to_img(boar(take, pose), pal)
            frames.append(scene(img, nb, pl)); durs.append(ms)
        save_gif(frames, durs, f'{OUT}/take_{take}_x4.gif')
        st = to_img(boar(take, {}), pal)
        st.save(f'{OUT}/take_{take}_1x.png')
        bb = st.getbbox()
        print(take, 'boss size (with outline):', bb[2] - bb[0], 'x', bb[3] - bb[1])
        lineup.append(st)
    # line-up: player, normal boar, then the three takes standing
    w = 4 + pl.width + 6 + nb.width + 8 + 3 * 60
    bg = floor(w, 46, seed=9)
    gy = 40
    shadow(bg, 5, gy - 1, pl.width - 2)
    shadow(bg, 4 + pl.width + 8, gy - 1, nb.width - 4)
    bg = bg.convert('RGBA')
    bg.alpha_composite(pl, (4, gy - pl.height))
    x = 4 + pl.width + 6
    bg.alpha_composite(nb, (x, gy - nb.height))
    x += nb.width + 4
    for st in lineup:
        bb = st.getbbox()
        bg.alpha_composite(st.crop(bb), (x, gy - (GROUND + 2 - bb[1])))
        x += bb[2] - bb[0] + 4
    bg = bg.crop((0, 0, x, 46))
    bg.convert('RGB').resize((bg.width * 4, bg.height * 4), Image.NEAREST).save(f'{OUT}/lineup_x4.png')


def main_round(takes, out):
    """The take-A family from round 2 on (a2, a3, a3b): the same clip as round 2 (idle x2, wind-up, aim, gallop),
    beside the player and the normal boar, plus a 1x still."""
    os.makedirs(out, exist_ok=True)
    nb, pl = normal_boar(), player()
    idle, wind, run = anims()
    for take in takes:
        pal = TAKES[take]
        frames, durs = [], []
        for pose, ms in idle * 2 + wind + [(dict(drop=5, rump=2, bob=2), 120)] + run * 4:
            frames.append(scene(to_img(boar(take, pose), pal, PAD), nb, pl, pad=PAD)); durs.append(ms)
        save_gif(frames, durs, f'{out}/{take}_x4.gif')
        to_img(boar(take, {}), pal, PAD).save(f'{out}/{take}_1x.png')


if __name__ == '__main__':
    import sys
    if len(sys.argv) > 1:     # e.g. python3 tools/boar_boss_looks.py a3 a3b  ->  /tmp/boarboss3/a3_x4.gif ...
        main_round(sys.argv[1:], '/tmp/boarboss4')
    else:
        main()
