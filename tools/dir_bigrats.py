"""Draft (Art 1, Dec 13, big rats in 8 directions, after the wolf pilot tools/dir_wolf3.py): the big tunnel rat
('brat'), the Pale Rat ('palerat' = the brat's drawings in its white palette) and Old Gnawbone ('gnaw'). Not in the
game. Same API as the wolves: VIEWS[mob][dir] = {'stand': rows, 'walk': [rows x4]} for 'e', 'se', 's', 'ne', 'n'
(w / sw / nw = the right-facing ones mirrored, except Gnawbone, who has his own 'w', 'sw', 'nw' so his marks stay on
the same side of HIS body), and BITES[mob][dir] = {'wind','smear','hit','rec'} for 'e', 's', 'n'. All frames are
finished rows with the black outline, one letter per pixel (palettes PALS below = tools/ns_rats.py PALS + the bite
colours), feet on the bottom row.

REFERENCES (Dec 13) and what was taken from them
- "pixel rat sprite 8 direction" (smallmak "Rats", Imogia 8-bit rat monster, gamedeveloperstudio 4-direction rat,
  OpenGameArt "rodents rat rework" / "top down rat, animated") and "video game giant rat" (OGA "rat and rat king,
  antifarea style", summerengine giant dungeon rat): a rat's diagonal is a TEARDROP, not a box: the heavy haunch
  up the screen at the far end, the body narrowing to the shoulders and the head a cone that points the way he goes.
  The head reads by its wedge (nose = the lowest, most forward point), the ears are two round pink discs sitting
  BEHIND the eyes, the tail is a thin pink line that trails on the ground from the base of the rump.
- Rat photos at 3/4 (stock / fancy-rat head shots): the snout is long and narrow with no real stop, the near eye sits
  well back on the side of the cone, the far eye just shows at the top edge of the cone above the snout root; the
  near ear is the bigger one, the far ear peeks over the skull; the head is held low, chin near the ground.
- Round 3 research (owner rule Dec 13: research after 2-3 passes; techniques only, our design unchanged): itch.io
  smallmak "Rats" and Summer Engine / CraftPix "giant rat 4-direction" sheets (most rat packs ship only 4 directions,
  so a diagonal must be the side drawing turned, never a new animal), OpenGameArt "rat and rat king (antifarea)",
  "LPC rat, cat and dog", "top down rat, animated" (pages only: the image files could not be downloaded here),
  SLYNYRD Pixelblog 55 "top down character animation" (draw front, side and back first, diagonals last; a symmetric
  figure's paired parts are drawn identical; check every view together as a rotation) and Game Developer "animating
  four-legged beasts" (hips and chest move as two offset balls; footfalls hind, fore, other hind, other fore).
  Taken: (1) the body as two ovals, a big haunch and a smaller chest, with the hind legs under the haunch and the front
  legs under the chest, far legs a row higher and darker; (2) both ears one identical stamp, both eyes on one line
  across the face, the far eye a row higher and 4 px from the near one; (3) every view checked side by side in the
  turntable so the diagonal stays the same rat as the side and front.
So here: diagonals keep the side view's colours, spikes, scars and leg length; the head is a cone pointing down-right
(SE) with both eyes on a line across the cone, a lit ridge, the pink nose at the tip and (brat) the yellow teeth under
it; from up-right (NE) only the back of the skull, both ears and a pink nose tip past the cheek (no face).

MODEL SHEET (fill pixels before the outline; the same in every view so he never looks like a new animal)
- Big tunnel rat (side 29 x 13, front/back 25 x 15, diagonals 28 / 29 x 15): body ~11 rows deep including the bristle
  row; legs 2 rows + a pink foot, near legs 2 px 'd' (diagonals) / 1 px (front), far legs 1 px 'D' with a 'P' foot,
  one row higher. Colours: lit back 'A', flank 'a', belly 'd', bristles 'a' standing up along the spine, the mangy
  patch 'mm' high on his RIGHT shoulder, a scar 'S' on the flank, red eyes 'e', round pink ears 'p' with a dark
  inside 'P', pink nose, two yellow incisors 'y' that always show, pink tail 'P' (5 px, root fixed, tip swinging).
- Old Gnawbone (side 48 x 23, front/back 37 x 25, diagonals 44 / 42 x 25): a hunched, spiky hump (light 'A' spikes),
  scars 'S' across his back, a scar through his RIGHT eye, his LEFT ear torn (notched), short stubby legs, and his
  bone (pale 'w'/'W') curled in his tail on his right hip. No yellow at the mouth anywhere (owner, Dec 11: it read as
  a bone in his mouth): the walks, stands and closed-mouth bite frames show a shut mouth; only the open bite shows
  two small amber incisors 'i' (darker than the old yellow, a tooth colour, not bone).
- Which side his marks are on (Gnawbone): right eye scarred, left ear torn, bone on the right. Side 'e' (we see his
  right side) is today's picture (eye scar). Front 's': today's approved front with the brow scar moved from our right
  to our left (it was on his left, the side view has it on his right; the side view is the one players see most).
  Back 'n': today's approved back (torn ear on our left = his left). 'w', 'sw', 'nw' are drawn with the marks where
  his right / left really are, then mirrored (as Old Scar in dir_wolf3).

Walk: 4 beats at the game's 1/6 s (previews 170 ms). Side: today's frames (brat: stand, step, stand, step, with the
tail tip now swinging up / down; Gnawbone: stand, step, stand, step2 as today). Front/back: tools/ns_rats.py
S_FRAMES / N_FRAMES unchanged (Gnawbone deboned as js/data/mob_ns.js). Diagonals: [stand, A, stand, B], A = near fore
+ far hind lifted a row, B = the other pair; the tail root stays put and the tip swings every beat.
Bites (MOB_POSES t for both rats: wind 0.32 s, smear 0.06, hit 0.15, rec 0.12): side = today's MOB_POSES side bites
(owner-approved: head reared back with the mouth open, then the lunge) with Gnawbone's two incisors added to the open
mouth; front = crouch with ears pinned (wind), body up a row, front paws braced out and the jaws open in a V with
upper and lower incisors (smear), jaws clamped on the incisors (hit), settling (rec); back = rump drops and head
tucks (wind), head and neck thrust up past the shoulders with the open jaw tips showing (smear), snapped shut (hit),
settling (rec). Feet never leave their row; the body never moves backwards.

python3 tools/dir_bigrats.py      -> previews in /tmp/wp/bigrats/ (turntable, compass, loop, bites per mob)
import dir_bigrats as D; D.VIEWS['gnaw']['se']['walk'][1] / D.BITES['brat']['s']['smear'] -> rows."""
import json, math, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ns_rats as R
import ns_wolves as W

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
MOBS = ('brat', 'palerat', 'gnaw')
BODY_OF = {'brat': 'brat', 'palerat': 'brat', 'gnaw': 'gnaw'}
# ns_rats palettes + 'r' (inside of the mouth, as MOB_POSES) + 'i' (Gnawbone's incisors, only in an open bite).
PALS = {k: dict(R.PALS[k], r='#7a1a22', i='#c99a4a') for k in MOBS}

def _w(rows):
    w = len(rows[0])
    for r in rows: assert len(r) == w, (r, len(r), w)
    return list(rows)

def _pad(rows):
    w = max(len(r) for r in rows); return [r.ljust(w, '.') for r in rows]

def G(rows): return [list(r) for r in rows]
def S(g): return [''.join(r) for r in g]

def mark(rows, marks):
    g = G(rows)
    for (x, y), c in marks.items(): g[y][x] = c
    return S(g)

def flip(rows): return [r[::-1] for r in rows]

def legs(rows, spec, lift=()):
    """spec: [(name, x, top, foot, width, colour, toe)]; far legs (width 1) only fill empty pixels (behind the body).
    A lifted leg's foot sits one row higher."""
    g = G(rows)
    for name, x, top, foot, w, col, toe in spec:
        f = foot - (1 if name in lift else 0)
        for y in range(top, f + 1):
            for i in range(w):
                if w == 1 and g[y][x + i] != '.': continue
                g[y][x + i] = toe if y == f else col
    return S(g)

def paint(rows, x0, y0, part, only_empty=False):
    g = G(rows)
    for j, r in enumerate(part):
        for i, c in enumerate(r):
            if c != '.' and 0 <= y0 + j < len(g) and 0 <= x0 + i < len(g[0]) and (not only_empty or g[y0 + j][x0 + i] == '.'):
                g[y0 + j][x0 + i] = c
    return S(g)

def dots(rows, pts, c, only_empty=True):
    g = G(rows)
    for x, y in pts:
        if 0 <= y < len(g) and 0 <= x < len(g[0]) and (not only_empty or g[y][x] == '.'): g[y][x] = c
    return S(g)

def tidy(rows):
    """After the outline: a black pixel boxed in by fill on 3-4 sides (a notch between a leg and the belly, a pinhole)
    becomes dark fur 'D', so the silhouette is one shape (wolf pilot lesson: fewer black pixels inside)."""
    g0 = G(rows); g = G(rows); H, Wd = len(g), len(g[0])
    for y in range(H):
        for x in range(Wd):
            if g0[y][x] != 'k': continue
            n = sum(1 for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))
                    if 0 <= x + dx < Wd and 0 <= y + dy < H and g0[y + dy][x + dx] not in '.k')
            if n >= 3: g[y][x] = 'D'
    return S(g)

def fin(rows): return tidy(W.outline(rows))

# =====================================================================================================================
# TODAY'S SIDE VIEWS (js/data/sprites.js) and side bites (MOB_POSES)
# =====================================================================================================================
_SRC = open(os.path.join(ROOT, 'js', 'data', 'sprites.js')).read()
_DEC = json.JSONDecoder()
def _grab(key):
    i = _SRC.index(key) + len(key); return _DEC.raw_decode(_SRC[i:])[0]
_REDO = _grab('const REDO_SPR=')
_POSES = _grab('const MOB_POSES=')
def _spr(key): return json.loads(re.search(r'\n  %s:(\[.*?\]),\n' % key, _SRC).group(1))

def brat_side_tail(rows, t):
    """The brat's side tail (row 7, x 1-4, outlined) with its tip swung: t -1 up, 0 level (today), 1 down. The root
    (x 4, next to the rump's 'd') never moves."""
    g = G(rows)
    for y in range(5, 10):
        for x in range(0, 5):
            if g[y][x] in 'Pk' and not (y == 9 and x >= 4): g[y][x] = '.'
    pts = {-1: [(4, 7), (3, 7), (2, 6), (1, 6)], 0: [(4, 7), (3, 7), (2, 7), (1, 7)], 1: [(4, 7), (3, 7), (2, 8), (1, 8)]}[t]
    for x, y in pts: g[y][x] = 'P'
    for x, y in pts:
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            X, Y = x + dx, y + dy
            if 0 <= X < len(g[0]) and 0 <= Y < len(g) and g[Y][X] == '.': g[Y][X] = 'k'
    return S(g)

# Gnawbone's side head, round 2 (owner, Dec 13: "make the head bigger and the ears a little bigger, with the ear
# hole"): drawn facing right (E: we see his RIGHT side: the near ear is his right ear, the far ear peeking behind it is
# his torn LEFT ear with the hole, the eye scarred above and below). Fill only; swap_head clears the old head, pastes
# this one and redraws the outline round it. The eye sits at (13, 7): placed 4 px right of and 1 px above the old eye.
GNAW_E_HEAD = [
    "....ppp...........",
    "...pPkPp..ppp.....",
    "...pPPPp.pPPPp....",
    "....pPp..pPPPp....",
    ".....aAAAApPpAA...",
    "....aAAAAAAAAAAA..",
    "...aAAAAAAAASAAAA.",
    "..aaAAAAAAAAAeAAAA",
    ".aaaaAAAAAAAASAAAAp",
    "aaaaaaaAAAAAaSAAApp",
    "aaaaaaaaaaaaaddddd.",
    "aaaaaaaaaaaddd.....",
    "aaaaaaaaaadd.......",
]
# Bite heads (round 3, owner Dec 13: "looks like he's smiling: make him meaner, give him big buck teeth"). The round 2
# gape slanted up toward the eye (a grin). Now, on every bite frame: a heavy black brow slanting DOWN toward the snout
# over a narrowed 2 px slit eye (the scar below it stays), and two big amber incisors hanging 3 rows from the front of
# the upper jaw right under the nose, side by side with a dark line between (as his front view's pair). Open (wind /
# smear): the gape is level, the lower jaw dropped well clear with its small incisor at the tip. Closed (hit / rec):
# the buck teeth stay out over the shut lower jaw.
GNAW_MEAN = {(11, 5): 'D', (12, 5): 'k', (12, 6): 'k', (13, 6): 'k', (14, 6): 'k', (15, 7): 'k',
             (13, 7): 'e', (14, 7): 'e'}
GNAW_E_HEAD_OPEN = mark([r.ljust(19, '.') for r in GNAW_E_HEAD[:10]] + [
    "aaaaaaaaaaaaaddiDi.",
    "aaaaaaaaaaaaarriDi.",
    "aaaaaaaaaaaarrrikk.",
    "aaaaaaaaaaadrrrk...",
    "aaaaaaaaaadddddi...",
], GNAW_MEAN)
GNAW_E_HEAD_BITE = mark([r.ljust(19, '.') for r in GNAW_E_HEAD[:10]] + [
    "aaaaaaaaaaaaaddiDi.",
    "aaaaaaaaaaadddDiDi.",
    "aaaaaaaaaadd...kk..",
], GNAW_MEAN)
def _gnaw_w_head(h):
    """His LEFT side (drawn facing right, then mirrored): no eye scar, the near ear (his left) has the hole, the far
    ear (his right) is whole."""
    g = G([r.ljust(19, '.') for r in h])
    for y, r in enumerate(g):
        for x, c in enumerate(r):
            if c == 'S': g[y][x] = 'A'
    g[1][5] = 'P'; g[2][11] = 'k'
    return S(g)
GNAW_W_HEAD, GNAW_W_HEAD_OPEN, GNAW_W_HEAD_BITE = (_gnaw_w_head(h) for h in (GNAW_E_HEAD, GNAW_E_HEAD_OPEN, GNAW_E_HEAD_BITE))
GNAW_HEAD_DX, GNAW_HEAD_DY = 13, 7   # the eye inside the head grids

def reoutline(rows, x0):
    """From column x0 rightwards: outline every empty pixel touching fill, drop outline pixels touching none."""
    g = G(rows); H, Wd = len(g), len(g[0])
    def isf(x, y): return 0 <= x < Wd and 0 <= y < H and g[y][x] not in '.k'
    for y in range(H):
        for x in range(x0, Wd):
            n = any(isf(x + dx, y + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            if g[y][x] == '.' and n: g[y][x] = 'k'
            elif g[y][x] == 'k' and not n: g[y][x] = '.'
    return S(g)

def swap_head(rows, head, top=0, wide=48):
    """Gnawbone's old side head out, the new one in, placed by the old eye (the head moves with every bite pose).
    top: empty rows added above (the reared bite heads need room for the bigger ears)."""
    g = G(['.' * wide] * top + [r.ljust(wide, '.') for r in rows])
    ey, ex = next((y, r.index('e')) for y, r in enumerate(S(g)) if 'e' in r)
    for y in range(len(g)):
        for x in range(32, wide):
            if y <= ey + 3 or (y <= ey + 7 and x >= 36 and g[y][x] in 'rik'): g[y][x] = '.'
    x0, y0 = ex + 4 - GNAW_HEAD_DX, ey - 1 - GNAW_HEAD_DY
    for j, r in enumerate(head):
        for i, c in enumerate(r):
            if c != '.': g[y0 + j][x0 + i] = c
    return reoutline(S(g), 30)

# Gnawbone's side walk (round 3, owner Dec 13: round 2's feet were animated wrong). The game's gnawstep frames carry
# eight feet (the lifted ones on the row above the planted ones) and a fringe of belly hair, so the steps are rebuilt
# from his stand: the same four legs leave the body at the same columns, and only the feet slide along the ground row,
# diagonal pairs together (near hind + far fore forward while the other pair pushes back, then the other way round).
GNAW_SIDE_LEGS = ((11, 11), (15, 16), (28, 28), (32, 33))   # (column the leg leaves the body on row 20, foot on row 21)
GNAW_SIDE_STEP = {'A': (1, -1, -1, 1), 'B': (-1, 1, 1, -1)}

def gnaw_side_step(stand, step):
    g = G(stand)
    for y in (21, 22):
        for x in range(9, 38): g[y][x] = '.'
    for (top, foot), o in zip(GNAW_SIDE_LEGS, GNAW_SIDE_STEP[step]):
        f = foot + o
        g[21][f] = 'p'
        for X, Y in ((f - 1, 21), (f + 1, 21), (f, 22)):
            if g[Y][X] == '.': g[Y][X] = 'k'
    return S(g)

def side_views(mob):
    if BODY_OF[mob] == 'brat':
        st, sp = _REDO['brat'], _REDO['bratstep']
        return {'stand': st, 'walk': [st, brat_side_tail(sp, -1), st, brat_side_tail(sp, 1)]}
    st = swap_head(_spr('gnaw'), GNAW_E_HEAD)
    return {'stand': st, 'walk': [st, gnaw_side_step(st, 'A'), st, gnaw_side_step(st, 'B')]}

# The brat's open side bite (wind / smear, as MOB_POSES: head reared back): round 1's teeth sat over an unoutlined red
# block and read as floating. Now: the upper jaw ends in the nose, the two yellow incisors hang from its front right
# under the nose (attached), the red mouth behind them is outlined, the lower jaw is dropped with its incisor at the tip.
BRAT_OPEN_MOUTH = {   # (x, y): colour, over MOB_POSES brat wind / smear (cols 22-28, rows 4-9)
    (22, 4): 'a', (23, 4): 'a', (24, 4): 'a', (25, 4): 'a', (26, 4): 'a', (27, 4): 'p', (28, 4): 'k',
    (22, 5): 'a', (23, 5): 'd', (24, 5): 'd', (25, 5): 'd', (26, 5): 'y', (27, 5): 'y', (28, 5): 'k',
    (22, 6): 'a', (23, 6): 'r', (24, 6): 'r', (25, 6): 'r', (26, 6): 'y', (27, 6): 'k', (28, 6): '.',
    (22, 7): 'a', (23, 7): 'r', (24, 7): 'r', (25, 7): 'r', (26, 7): 'k', (27, 7): '.', (28, 7): '.',
    (22, 8): 'a', (23, 8): 'd', (24, 8): 'd', (25, 8): 'y', (26, 8): 'k', (27, 8): '.', (28, 8): '.',
    (22, 9): 'k', (23, 9): 'k', (24, 9): 'k', (25, 9): 'k', (26, 9): '.', (27, 9): '.', (28, 9): '.',
}

def side_bites(mob):
    P = _POSES[BODY_OF[mob]]
    out = {k: list(P[k]['rows']) for k in ('wind', 'smear', 'hit', 'rec')}
    if mob == 'gnaw':   # the bigger head on every pose: open (incisors hanging from the upper jaw) when reared back
        for k in out:
            out[k] = swap_head(out[k], GNAW_E_HEAD_OPEN if k in ('wind', 'smear') else GNAW_E_HEAD_BITE, top=2)
    else:
        for k in ('wind', 'smear'):
            out[k] = mark(out[k], BRAT_OPEN_MOUTH)
    return out

def gnaw_w_bites():
    """His own left-facing side bites (W): his left side's head, then mirrored."""
    P = _POSES['gnaw']
    return {k: flip(swap_head(list(P[k]['rows']), GNAW_W_HEAD_OPEN if k in ('wind', 'smear') else GNAW_W_HEAD_BITE, top=2))
            for k in ('wind', 'smear', 'hit', 'rec')}

SIDE_BY = {m: {k: _POSES[BODY_OF[m]][k]['by'] for k in ('wind', 'smear', 'hit', 'rec')} for m in MOBS}

# =====================================================================================================================
# BIG TUNNEL RAT DIAGONALS (round 3, owner notes Dec 13: round 2 "wasn't the move"). Same rat as the side and front
# views (colours, bristles, mangy patch on his right shoulder, flank scar, red eyes, two yellow incisors), turned:
# the body is two overlapping ovals (haunch big, chest smaller: the "two bouncing balls" of a quadruped), shaded per
# column (lit back, flank, dark belly) so the back reads as a top surface; the head is a separate, smaller piece set
# on the chest with a dark cheek line where it meets the shoulder. Four legs: near pair 2 px 'd' with pink feet,
# far pair 1 px 'D' a row higher (further away); hind legs under the haunch, front legs under the chest, clear of the
# mouth. Both ears are the same 4 x 3 round shape.
# =====================================================================================================================
TM = 5   # spare columns on the left for the tail

def colshade(g, px, lit=0.34, shade=0.74):
    """Light from above, per column: the top of each column lit, the bottom in shade (the back reads as a surface)."""
    cols = {}
    for x, y in px: cols.setdefault(x, []).append(y)
    for x, y in px:
        t, b = min(cols[x]), max(cols[x]); k = (y - t) / max(1, b - t)
        g[y][x] = 'A' if k < lit else 'd' if k > shade else 'a'

def diag_build(Wd, H, ovals, cut, legs, head, hxy, bristles, marks, tails, step, tail, lit=(0.34, 0.74)):
    """ovals: [(cx, cy, rx, ry)] body (cut: lowest body row). legs: {name: (x, top, foot, w)}; far legs (w 1) drawn
    first (behind the body), near legs (w 2) after. step 'A' lifts near fore + far hind a row, 'B' the other pair."""
    g = [['.'] * (Wd + TM) for _ in range(H)]
    lift = {'A': ('nf', 'fh'), 'B': ('ff', 'nh')}.get(step, ())
    def leg(k):
        x, top, foot, w = legs[k]; f = foot - (1 if k in lift else 0)
        for y in range(top, f + 1):
            for i in range(w): g[y][x + TM + i] = ('p' if w == 2 else 'P') if y == f else ('d' if w == 2 else 'D')
    for k in legs:
        if legs[k][3] == 1: leg(k)
    body = set()
    for cx, cy, rx, ry in ovals: body |= R.ell(cx + TM, cy, rx, ry, Wd + TM, H)
    body = {(x, y) for x, y in body if y <= cut}
    colshade(g, body, *lit)
    for x in bristles:
        t = min(y for X, y in body if X == x + TM); g[t - 1][x + TM] = 'a'
    for (x, y), c in marks.items(): g[y][x + TM] = c
    for k in legs:
        if legs[k][3] == 2: leg(k)
    rows = paint(S(g), hxy[0] + TM, hxy[1], head)
    rows = dots(rows, [(x + TM, y) for x, y in tails[tail]], 'P')
    return fin(rows)

# DOWN-RIGHT ('se'): we see his RIGHT flank. Face turned 3/4: near ear (his right) back-left, far ear up-right of it,
# near eye on the cheek, far eye a row higher at the snout root, the snout narrowing to the pink nose (lowest right
# point) with the two incisors right under it.
BRAT_SE_HEAD = _pad([
    "..pp...pp.....",
    ".pPPp.pPPp....",
    ".pPPpApPPp....",
    ".DAAAAAAAAA...",
    "DaAAAAAAeAAA..",
    "DaaAeAAAAAAAA.",
    "DaaaaaAAAAAAAp",
    ".Ddaaaaaaaaapp",
    "..DDddddddd.yy",
    "............yy",
])
BRAT_SE = dict(Wd=34, H=17, ovals=[(11, 6.6, 9.0, 5.2), (18, 9.2, 6.4, 3.9)], cut=13,
               legs={'fh': (14, 10, 14, 1), 'ff': (23, 11, 14, 1), 'nh': (7, 11, 15, 2), 'nf': (18, 12, 15, 2)},
               head=BRAT_SE_HEAD, hxy=(19, 3), bristles=(5, 7, 9, 11, 13, 15),
               marks={(17, 7): 'm', (18, 7): 'm', (17, 8): 'm', (7, 8): 'S', (8, 9): 'S', (11, 9): 'S', (12, 10): 'S'},
               tails={-1: [(2, 9), (1, 9), (0, 8), (-1, 8), (-2, 7), (-3, 7)],
                      0: [(2, 9), (1, 9), (0, 9), (-1, 8), (-2, 8), (-3, 8)],
                      1: [(2, 9), (1, 9), (0, 9), (-1, 9), (-2, 9), (-3, 9)]})

# UP-RIGHT ('ne'): the haunch nearest (lower left), the back rising to the chest and the back of the head: two even
# ears, the skull, the nose tip just past the right cheek (no face); his right flank (mangy patch) toward us.
BRAT_NE_HEAD = [
    ".pp...pp...",
    "pPPp.pPPp..",
    "pPPpApPPp..",
    "DAAAAAAAAD.",
    "DaAAAAAAAap",
    ".DaaaaaaaD.",
]
BRAT_NE = dict(Wd=32, H=17, ovals=[(9.5, 8.4, 8.4, 4.5), (17, 6.0, 6.2, 3.4)], cut=14,
               legs={'fh': (12, 11, 14, 1), 'ff': (19, 8, 12, 1), 'nh': (5, 11, 15, 2), 'nf': (14, 9, 13, 2)},
               head=BRAT_NE_HEAD, hxy=(17, 0), bristles=(6, 8, 10, 12, 14, 16, 18), lit=(0.42, 0.76),
               marks={(19, 6): 'm', (20, 6): 'm', (20, 7): 'm'},
               tails={-1: [(1, 10), (0, 12), (-1, 12), (-2, 12), (-3, 11), (-4, 11)],
                      0: [(1, 10), (0, 12), (-1, 12), (-2, 13), (-3, 13), (-4, 13)],
                      1: [(1, 10), (0, 12), (-1, 13), (-2, 13), (-3, 14), (-4, 14)]})

def brat_se(step=0, tail=0): return diag_build(step=step, tail=tail, **BRAT_SE)
def brat_ne(step=0, tail=0): return diag_build(step=step, tail=tail, **BRAT_NE)

# =====================================================================================================================
# OLD GNAWBONE, DOWN-RIGHT ('se'): fill 42 x 23. Built like his front / back views (tools/ns_rats.py): the body from
# two ellipses (haunch up-left, shoulders down-right) shaded with ns_rats.fill (light from above, bristly edge), light
# spikes along the top of the hump, scars on the flank facing us (his right), the head hand-drawn on top, the bone
# standing behind his right hip with the tail wrapped round it (as the front view), swaying with the walk.
# =====================================================================================================================
GW, GH = 42, 23
# Round 2 (owner, Dec 13: "the face is too big"): a smaller head built like the small rats' down-diagonal: the back
# runs into the skull (no separate block stuck on), near ear (his right) back on the skull, far ear (his left) up-right
# of it with the hole in it (the torn ear: owner likes the hole), near eye scarred (his right), both eyes on one line,
# the snout narrowing to the nose, the lowest right point; mouth shut, no teeth.
# Round 3 (owner, Dec 13: "the eyes are too far apart"): the near eye moved forward onto the cheek (scar above and
# below it), the far eye a row higher at the snout root, 4 px apart (round 2: 6 px, the near eye at the back of the skull).
GNAW_SE_HEAD = _pad([
    "........ppp....",
    "..ppp..pPkPp...",
    ".pPPPp.pPPPp...",
    ".pPPPpApPPp....",
    ".apPpAAAAAAA...",
    ".aAAASAAAeAAA..",
    "aaAAAeAAAAAAAA.",
    "aaaaaSAAAAAAAAA",
    "daaaaaAAAAAAAAp",
    ".ddaaaaaaaaAApp",
    "...dddddddddd..",
])
GNAW_SE_HX, GNAW_SE_HY = 25, 9
# Round 3 (owner, Dec 13: "make the feet more even"): all four feet planted on one ground row (22), evenly spaced
# 7 px apart (near hind, far hind, near fore, far fore); the far legs stay 1 px and dark, behind the body.
GNAW_SE_LEGS = [('fh', 16, 19, 22, 1, 'D', 'P'), ('ff', 30, 19, 22, 1, 'D', 'P'),
                ('nh', 9, 18, 22, 2, 'd', 'p'), ('nf', 23, 20, 22, 2, 'd', 'p')]
SPIKES_SE = ((9, 1), (12, 2), (15, 2), (18, 2), (21, 2), (24, 1))

def _gnaw_body(body, top, bot, spikes, scars):
    g = [['.'] * GW for _ in range(GH)]
    R.fill(g, body, top, bot)
    for x, h in spikes:
        t = min(y for X, y in body if X == x)
        R.put(g, [(x, t - i) for i in range(1, h + 1)], 'A')
    R.put(g, scars, 'S')
    return g

def _bone_tail(rows, bx, by, tail_pts, wrap):
    """The bone standing up at column bx (shaft from row by) with the tail line tail_pts running to it and wrapping
    round it (wrap pixels), on its own layer under the body (ns_rats.over keeps the two apart with outline)."""
    g = G(rows); b = R.blank(g)
    R.bone_v(b, bx, by)
    R.line(b, tail_pts, 'P'); R.put(b, wrap, 'P')
    return S(R.over(R.outline(b), g))

def gnaw_se(lift=(), tail=0, head=None):
    body = R.ell(16, 11.5, 10.5, 8.2, GW, GH) | R.ell(24, 14.0, 7.0, 5.8, GW, GH)
    g = _gnaw_body(body, 3, 20, SPIKES_SE, [(13, 8), (14, 9), (15, 9), (16, 10), (20, 7), (21, 8), (10, 12), (11, 13)])
    rows = paint(S(g), GNAW_SE_HX, GNAW_SE_HY, head or GNAW_SE_HEAD)
    rows = legs(rows, GNAW_SE_LEGS, lift)
    bx = 3 + tail
    return _bone_tail(rows, bx, 13, [(10, 18), (bx + 2, 17), (bx + 1, 16)], [(bx, 16), (bx - 1, 16), (bx - 1, 17)])

# OLD GNAWBONE, UP-RIGHT ('ne'): fill 40 x 23. Rump nearest (down-left), the hump and spine running up-right to the
# shoulders, the back of his head with both ears (his left = the far, left one, torn) and his nose tip past the
# right cheek; a bristly ridge of light tufts down the spine; the bone behind his rump on the left.
GNW, GNH = 40, 23

def gnaw_ne(lift=(), tail=0, torn='left'):
    g = [['.'] * GNW for _ in range(GNH)]
    # head behind the shoulders (drawn first): ears, the back of the skull, the nose tip
    for cx, cy, r in ((25.5, 3.0, 2.2), (32.5, 3.6, 2.4)):
        e = R.ell(cx, cy, r, r, GNW, GNH); R.put(g, e, 'P'); R.put(g, R.ell(cx, cy - .3, r - 1.1, r - 1.1, GNW, GNH), 'p')
    head = R.ell(29.0, 6.4, 4.6, 3.0, GNW, GNH) | {(33, 7), (34, 7)}
    R.head_fill(g, head, 3, 9)
    R.put(g, [(34, 7)], 'p')                       # the nose tip just past his right cheek
    g = R.outline(g)
    if torn == 'left': R.put(g, [(25, 0), (26, 0)], '.'); R.put(g, [(25, 1), (26, 1)], 'k')
    else: R.put(g, [(32, 1), (33, 1)], '.'); R.put(g, [(32, 2), (33, 2)], 'k')
    # body over the head's lower edge
    body = R.ell(15.5, 14.2, 11.0, 7.4, GNW, GNH) | R.ell(23.5, 11.8, 7.6, 5.8, GNW, GNH)
    b = _gnaw_body(body, 4, 21, ((10, 1), (13, 2), (16, 2), (19, 2), (22, 2), (25, 1)), [])
    for i in range(9):   # spine: light tufts with dark between, running from the withers down-left to the rump
        x, y = 25 - i * 1.4, 7 + i
        R.put(b, [(int(x), int(y))], 'A' if i % 3 != 1 else 'd')
    R.put(b, [(28, 12), (29, 13), (30, 13)], 'S'); R.put(b, [(9, 12), (10, 12)], 'S'); R.put(b, [(20, 16), (21, 17)], 'S')
    rows = S(R.over(g, b))
    rows = legs(rows, [('fh', 7, 19, 21, 1, 'D', 'P'), ('ff', 29, 16, 19, 1, 'D', 'P'),
                       ('nh', 19, 19, 22, 2, 'd', 'p'), ('nf', 26, 16, 20, 2, 'd', 'p')], lift)
    bx = 2 + tail
    return _bone_tail(rows, bx, 13, [(6, 19), (bx + 2, 18), (bx + 1, 17)], [(bx, 17), (bx - 1, 17), (bx - 1, 18)])

# =====================================================================================================================
# FRONT and BACK walks: ns_rats S_FRAMES / N_FRAMES (approved), Gnawbone deboned like the game (ns_export.debone) and
# his brow scar moved to his right (our left) to match the side view's scarred right eye.
# =====================================================================================================================
def debone(rows):
    """ns_export.debone for one frame: the old yellow incisors ('Y', #ecd890) out, and outline that only edged them."""
    g = G(rows); H, Wd = len(g), len(g[0])
    for y in range(H):
        for x in range(Wd):
            if g[y][x] == 'Y': g[y][x] = '.'
    for _ in range(2):
        for y in range(H):
            for x in range(Wd):
                if g[y][x] == 'k':
                    nb = [g[a][b] for a, b in ((y-1, x), (y+1, x), (y, x-1), (y, x+1), (y-1, x-1), (y-1, x+1), (y+1, x-1), (y+1, x+1))
                          if 0 <= a < H and 0 <= b < Wd]
                    if not any(c not in '.k' for c in nb): g[y][x] = '.'
    return S(g)

def gnaw_front_fix(rows):
    """Brow scar from his left (our right: padded (22, 10), (20, 9)) to his right (our left, above the eye at (15, 12))."""
    return mark(debone(rows), {(22, 10): 'A', (20, 9): 'A', (14, 10): 'S', (16, 11): 'S'})

# Gnawbone's front / back walks with BIGGER EARS (round 3, owner Dec 13: match the bigger ears of his side and
# diagonal views). The approved ns_rats drawings are re-run with only the ear lines changed (and, on the front, the
# brow scar on his right as gnaw_front_fix): ears about 7 x 6 standing up and out past the skull (were about 5 x 5,
# half hidden by the head), both the same shape, the torn one (his LEFT: our right from the front, our left from
# behind) with its outer top corner bitten out and the hole through it, as the side view.
def _rerun(fn, subs):
    import inspect
    src = inspect.getsource(fn)
    for a, b in subs:
        assert a in src, a
        src = src.replace(a, b)
    ns = dict(vars(R)); exec(src, ns); return ns[fn.__name__]

def _torn(g, cx, cy, rx, ry, side, hole):
    """Bite the outer top corner out of an ear drawn by R.ell(cx, cy, rx, ry) and punch the hole (k) through it."""
    e = R.ell(cx, cy, rx, ry, len(g[0]), len(g)); top = min(y for x, y in e)
    xs = sorted(x for x, y in e if y == top); cut = xs[-2:] if side == 'right' else xs[:2]
    R.put(g, [(x, top) for x in cut], '.'); R.put(g, [(x, top + 1) for x in cut], 'k'); R.put(g, [hole], 'k')

GNAW_EAR_S = (6.6, 3.3, 3.3)    # front ears: centre row, rx, ry; centres at x 7.5 / 19.5 (were 8.5 / 18.5, row 8, 2.7 x 2.6)
GNAW_EAR_N = (3.3, 3.0, 2.9)    # back ears: centre row, rx, ry; centres at x 7.0 / 20.0 (were 8.0 / 19.0, row 3, 2.3)
_gnaw_s_big = _rerun(R.gnaw_s, [
    ("for cx in (8.5, 18.5):\n        e = ell(cx, 8.0, 2.7, 2.6, GW, GH); put(g, e, 'P'); put(g, ell(cx, 8.4, 1.6, 1.5, GW, GH), 'p'); ring(g, e)",
     "for cx in (7.5, 19.5):\n        e = ell(cx, 6.6, 3.3, 3.3, GW, GH); put(g, e, 'P'); put(g, ell(cx, 7.0, 2.1, 2.1, GW, GH), 'p'); ring(g, e)"),
    ("put(g, [(19, 6), (20, 7), (19, 7)], 'k'); put(g, [(20, 6)], 'A')", "_TORN(g, 19.5, 6.6, 3.3, 3.3, 'right', (19, 6))"),
    ("put(g, [(17, 10), (15, 9)], 'S')", "put(g, [(9, 10), (11, 9)], 'S')"),
])
_gnaw_s_big.__globals__['_TORN'] = _torn
_gnaw_n_big = _rerun(R.gnaw_n, [
    ("for cx in (8.0, 19.0):\n        e = ell(cx, 3.0, 2.3, 2.3, GW, GH); put(g, e, 'P'); put(g, ell(cx, 2.6, 1.2, 1.2, GW, GH), 'p'); ring(g, e)",
     "for cx in (7.0, 20.0):\n        e = ell(cx, 3.3, 3.0, 2.9, GW, GH); put(g, e, 'P'); put(g, ell(cx, 2.9, 1.9, 1.7, GW, GH), 'p'); ring(g, e)"),
    ("put(g, [(6, 1), (7, 1)], '.'); put(g, [(6, 2), (7, 2), (8, 1)], 'k')", "_TORN(g, 7.0, 3.3, 3.0, 2.9, 'left', (6, 3))"),
])
_gnaw_n_big.__globals__['_TORN'] = _torn

def ns_views(mob):
    if mob == 'gnaw':
        Sf = {'stand': [R.rows(_gnaw_s_big(0))], 'walk': [R.rows(_gnaw_s_big(p, t)) for p, t in R.TAILS]}
        Nf = {'stand': [R.rows(_gnaw_n_big(0, 0))], 'walk': [R.rows(_gnaw_n_big(p, t)) for p, t in R.TAILS]}
        return ({'stand': debone(Sf['stand'][0]), 'walk': [debone(f) for f in Sf['walk']]},
                {'stand': debone(Nf['stand'][0]), 'walk': [debone(f) for f in Nf['walk']]})
    Sf, Nf = R.S_FRAMES[mob if mob in R.S_FRAMES else BODY_OF[mob]], R.N_FRAMES[BODY_OF[mob]]
    return ({'stand': Sf['stand'][0], 'walk': list(Sf['walk'])},
            {'stand': Nf['stand'][0], 'walk': list(Nf['walk'])})

# =====================================================================================================================
# WALK VIEWS
# =====================================================================================================================
A_LIFT, B_LIFT = ('nf', 'fh'), ('ff', 'nh')

# Gnawbone facing left: his own pictures, marked where his right / left really are, then mirrored.
# W: we see his LEFT side: his own side head (GNAW_W_HEAD: no eye scar, the near ear with the hole), then mirrored.
# SW (drawn as SE, then mirrored): his right eye is the FAR eye (scar there), his left ear the NEAR ear (torn).
GNAW_SW_HEAD = _pad([   # his right eye = the FAR eye (scar above and below it), his left ear = the NEAR ear (hole)
    "........ppp....",
    "..ppp..pPPPp...",
    ".pPkPp.pPPPp...",
    ".pPPPpApPPp....",
    ".apPpAAAASAA...",
    ".aAAAAAAAeAAA..",
    "aaAAAeAAASAAAA.",
    "aaaaAAAAAAAAAAA",
    "daaaaaAAAAAAAAp",
    ".ddaaaaaaaaAApp",
    "...dddddddddd..",
])

def walk_views(mob):
    v = {}
    v['e'] = side_views(mob)
    s, n = ns_views(mob)
    v['s'], v['n'] = s, n
    if BODY_OF[mob] == 'brat':
        st = brat_se()
        v['se'] = {'stand': st, 'walk': [st, brat_se('A', -1), st, brat_se('B', 1)]}
        st = brat_ne()
        v['ne'] = {'stand': st, 'walk': [st, brat_ne('A', -1), st, brat_ne('B', 1)]}
        return v
    st = fin(gnaw_se())
    v['se'] = {'stand': st, 'walk': [st, fin(gnaw_se(A_LIFT, -1)), st, fin(gnaw_se(B_LIFT, 1))]}
    st = fin(gnaw_ne())
    v['ne'] = {'stand': st, 'walk': [st, fin(gnaw_ne(A_LIFT, -1)), st, fin(gnaw_ne(B_LIFT, 1))]}
    # his own left-facing pictures
    st = swap_head(_spr('gnaw'), GNAW_W_HEAD)
    sw = [flip(st), flip(gnaw_side_step(st, 'A')), flip(gnaw_side_step(st, 'B'))]
    v['w'] = {'stand': sw[0], 'walk': [sw[0], sw[1], sw[0], sw[2]]}
    st = flip(fin(gnaw_se(head=GNAW_SW_HEAD)))
    v['sw'] = {'stand': st, 'walk': [st, flip(fin(gnaw_se(A_LIFT, -1, GNAW_SW_HEAD))), st,
                                     flip(fin(gnaw_se(B_LIFT, 1, GNAW_SW_HEAD)))]}
    st = flip(fin(gnaw_ne(torn='right')))
    v['nw'] = {'stand': st, 'walk': [st, flip(fin(gnaw_ne(A_LIFT, -1, 'right'))), st,
                                     flip(fin(gnaw_ne(B_LIFT, 1, 'right')))]}
    return v

# =====================================================================================================================
# FRONT and BACK BITES: the ns_rats front/back drawings rebuilt with a body offset (crouch / rise), ears pinned or up,
# front paws braced out, and the mouth closed / open in a V / clamped. Feet stay on the bottom row.
# =====================================================================================================================
def brat_front(dy=0, mouth='closed', brace=False, flat=False):
    BW, BH = R.BW, R.BH
    g = [['.'] * BW for _ in range(BH)]
    fx = (3, 13) if brace else (4, 12)
    R.leg(g, fx[0], 11 + dy, 13, 1); R.leg(g, fx[1], 11 + dy, 13, 1)
    R.leg(g, 2, 10 + dy, 12, 1, 'D', 'P'); R.leg(g, 14, 10 + dy, 12, 1, 'D', 'P')
    body = R.ell(8.5, 8.0 + dy, 7.2, 4.5, BW, BH)
    R.fill(g, body, 4 + dy, 12 + dy)
    for x in (3, 5, 7, 9, 11, 13):
        t = min(y for X, y in body if X == x); R.put(g, [(x, t - 1)], 'a')
    R.put(g, [(2, 7 + dy), (3, 7 + dy), (3, 8 + dy), (2, 9 + dy)], 'm')
    for cx in (5.0, 12.0):   # ears; pinned = flatter, pressed out to the sides and a row lower
        ex = cx + ((-1 if cx < 8 else 1) if flat else 0)
        ry = 1.2 if flat else 1.8; ey = 5.4 + dy + (0.6 if flat else 0)
        e = R.ell(ex, ey, 1.8, ry, BW, BH); R.put(g, e, 'P'); R.put(g, R.ell(ex, ey + .2, 1.0, max(.6, ry - .8), BW, BH), 'p'); R.ring(g, e)
    head = R.ell(8.5, 7.8 + dy, 3.6, 2.6, BW, BH)
    snout = {(x, y + dy) for y, (a, b) in zip(range(9, 12), ((6, 10), (7, 9), (7, 9))) for x in range(a, b + 1)}
    hs = head | snout
    R.head_fill(g, hs, 5 + dy, 12 + dy)
    R.put(g, [(8, y + dy) for y in range(7, 11)], 'A')
    R.ring(g, hs, 'D')
    R.put(g, [(x, y) for x, y in hs if y >= 10 + dy and any((x + d, y) not in hs for d in (-1, 1))], 'k')
    n = 11 + dy
    R.put(g, [(7, n), (8, n), (9, n)], 'p'); R.put(g, [(7, n), (9, n)], 'P')
    if mouth == 'closed':      # as the stand: two incisors, two rows
        R.put(g, [(7, n + 1), (9, n + 1), (7, n + 2), (9, n + 2)], 'y'); R.put(g, [(8, n + 1), (8, n + 2)], 'k')
        R.put(g, [(6, n + 1), (10, n + 1), (6, n + 2), (10, n + 2)], 'k'); R.put(g, [(7, n + 3), (8, n + 3), (9, n + 3)], 'k')
    elif mouth == 'tuck':      # chin tucked: only the tips of the incisors show
        R.put(g, [(7, n + 1), (9, n + 1)], 'y'); R.put(g, [(8, n + 1), (6, n + 1), (10, n + 1)], 'k')
        R.put(g, [(7, n + 2), (8, n + 2), (9, n + 2)], 'k')
    elif mouth == 'open':      # the two incisors hang 2 rows from the upper jaw, right under the nose (attached, as the
        # stand's teeth), the red mouth between and below them, the dropped lower jaw with its incisor at the tip
        R.put(g, [(6, n + 1), (10, n + 1), (6, n + 2), (10, n + 2), (6, n + 3), (10, n + 3), (7, n + 4), (9, n + 4)], 'k')
        R.put(g, [(7, n + 1), (9, n + 1), (7, n + 2), (9, n + 2)], 'y')
        R.put(g, [(8, n + 1), (8, n + 2), (7, n + 3), (8, n + 3), (9, n + 3)], 'r')
        R.put(g, [(8, n + 4)], 'y')
    elif mouth == 'clamp':     # jaws shut hard: upper and lower incisors meeting, the lower lip under them
        R.put(g, [(7, n + 1), (8, n + 1), (9, n + 1)], 'y'); R.put(g, [(7, n + 2), (9, n + 2)], 'y'); R.put(g, [(8, n + 2)], 'k')
        R.put(g, [(6, n + 1), (10, n + 1), (6, n + 2), (10, n + 2), (7, n + 3), (8, n + 3), (9, n + 3)], 'k')
    eyes = [(6, 7 + dy), (10, 7 + dy)]
    R.put(g, eyes, 'e')
    if flat: R.put(g, [(x, y - 1) for x, y in eyes], 'D')     # narrowed: a dark lid over each eye
    R.put(g, [(13, 9 + dy), (14, 10 + dy)], 'S')
    g = [r[:BW] for r in g[:BH]]
    g = R.pad(g, R.BPAD)
    b = R.blank(g); R.line(b, [(6, 10), (3, 10), (2, 9)], 'P')
    return S(R.outline(R.over(R.outline(b), g)))

def brat_back(hd=0, bd=0, jaw=None, flat=False, T=3):
    """BACK bite frame on a canvas T rows taller (room for the head thrust up). hd: head offset, bd: body offset (+ =
    lower). jaw: None, 'open' (jaw tips past the skull, apart), 'shut' (nose tip only)."""
    BW, BH = R.BW, R.BH + T
    g = [['.'] * BW for _ in range(BH)]
    for x in (3, 12): R.leg(g, x, 11 + T + bd, 13 + T, 2)
    for cx in (5.0, 12.0):
        ex = cx + ((-1 if cx < 8 else 1) if flat else 0); ry = 1.2 if flat else 1.7
        ey = 2.9 + T + hd + (0.6 if flat else 0)
        e = R.ell(ex, ey, 1.7, ry, BW, BH); R.put(g, e, 'P'); R.put(g, R.ell(ex, ey - .3, .9, max(.5, ry - .8), BW, BH), 'p'); R.ring(g, e)
    head = R.ell(8.5, 3.6 + T + hd, 3.6, 2.4, BW, BH); R.head_fill(g, head, 1 + T + hd, 6 + T + hd)
    top = min(y for x, y in head)
    if jaw == 'open':
        # the snout tip (nose) past the skull, the two incisors right under it (attached), red mouth either side
        R.put(g, [(7, top - 2), (8, top - 2), (9, top - 2)], 'p'); R.put(g, [(7, top - 1), (9, top - 1)], 'y')
        R.put(g, [(8, top - 1), (6, top - 1), (10, top - 1)], 'r')
    elif jaw == 'shut':
        R.put(g, [(8, top - 1)], 'p'); R.put(g, [(7, top - 1), (9, top - 1)], 'y')
    body = R.ell(8.5, 7.2 + T + bd, 5.8, 3.0, BW, BH) | R.ell(8.5, 9.2 + T + bd, 7.3, 4.0, BW, BH)
    body = {(x, y) for x, y in body if y <= 13 + T}
    if hd < -1:   # the neck stretched up between the shoulders and the head
        body |= {(x, y) for x in (7, 8, 9, 10) for y in range(top + 3, 6 + T + bd)}
    R.fill(g, body, 5 + T + bd, 13 + T + bd); R.ring(g, body, 'D')
    for x in (6, 8, 10):
        t = min(y for X, y in body if X == x)
        R.spike(g, x, t + 1, 1); R.put(g, [(x, t)], 'a')
    for y in (6, 8, 10): R.put(g, [(8, y + T + bd)], 'A')
    R.put(g, [(13, 8 + T + bd), (14, 8 + T + bd), (13, 9 + T + bd), (14, 10 + T + bd)], 'm')
    g = R.pad(g, R.BPAD)
    tl = R.blank(g)
    R.line(tl, [(12, 12 + T), (13, 13 + T), (14, 13 + T), (16, 12 + T), (19, 12 + T), (20, 11 + T)], 'P')
    return S(R.outline(R.over(g, tl, sep=False)))

def _notch(g, ear, side):
    """His torn ear: the outer two pixels of the ear's top row bitten out (the final outline closes the edge)."""
    top = min(y for x, y in ear); xs = sorted(x for x, y in ear if y == top)
    cut = xs[:2] if side == 'left' else xs[-2:]
    R.put(g, [(x, top) for x in cut], '.')
    R.put(g, [(x, top + 1) for x in cut if (x, top + 1) in ear], 'k')

def gnaw_front(dy=0, mouth='closed', brace=False, flat=False):
    GW_, GH_ = R.GW, R.GH
    g = [['.'] * GW_ for _ in range(GH_)]
    fx = (6, 19) if brace else (7, 18)
    R.leg(g, fx[0], 19 + dy, 23); R.leg(g, fx[1], 19 + dy, 23)
    R.leg(g, 4, 18 + dy, 22, 1, 'D', 'P'); R.leg(g, 22, 18 + dy, 22, 1, 'D', 'P')
    body = R.ell(13.5, 12.8 + dy, 11.3, 8.4, GW_, GH_)
    R.fill(g, body, 4 + dy, 21 + dy)
    for x, h in ((4, 1), (6, 2), (9, 2), (11, 3), (13, 3), (15, 3), (17, 2), (20, 2), (22, 1)):
        t = min(y for X, y in body if X == x); R.put(g, [(x, t - i) for i in range(1, h + 1)], 'A')
    R.put(g, [(1, 10 + dy), (25, 11 + dy), (1, 14 + dy)], 'a')
    R.put(g, [(6, 8 + dy), (7, 9 + dy), (8, 9 + dy)], 'S'); R.put(g, [(20, 14 + dy), (21, 15 + dy), (22, 16 + dy)], 'S')
    for cx in (7.5, 19.5):   # the walk's bigger ears (GNAW_EAR_S); pinned = flatter, out to the sides, lower
        ex = cx + ((-1 if cx < 13 else 1) if flat else 0); ry = 2.2 if flat else 3.3; ey = 6.6 + dy + (1.4 if flat else 0)
        e = R.ell(ex, ey, 3.3, ry, GW_, GH_); R.put(g, e, 'P'); R.put(g, R.ell(ex, ey + .4, 2.1, max(.7, ry - 1.2), GW_, GH_), 'p'); R.ring(g, e)
    ex, ey, ry = 19.5 + (1 if flat else 0), 6.6 + dy + (1.4 if flat else 0), 2.2 if flat else 3.3
    _torn(g, ex, ey, 3.3, ry, 'right', (int(ex), int(ey) + (1 if flat else 0)))
    head = R.ell(13.5, 12.8 + dy, 5.6, 4.6, GW_, GH_)
    snout = {(x, y + dy) for y, (a, b) in zip(range(15, 21), ((10, 16), (10, 16), (11, 15), (11, 15), (12, 14), (12, 14))) for x in range(a, b + 1)}
    hs = head | snout
    R.head_fill(g, hs, 8 + dy, 20 + dy)
    R.put(g, [(13, y + dy) for y in range(10, 18)], 'A')
    R.ring(g, hs)
    n = 18 + dy
    R.put(g, [(12, n), (13, n), (14, n)], 'p'); R.put(g, [(12, n), (14, n)], 'P')
    if mouth == 'closed':      # shut, no teeth (as the deboned walk)
        R.put(g, [(13, n + 1)], 'k'); R.put(g, [(12, n + 1), (14, n + 1)], 'd'); R.put(g, [(12, n + 2), (13, n + 2), (14, n + 2)], 'k')
    elif mouth == 'open':      # two incisors hanging 2 rows from the upper jaw under the nose (attached), red mouth,
        # the lower jaw dropped and narrowing to one lower incisor at its point
        R.put(g, [(11, n + 1), (15, n + 1), (11, n + 2), (15, n + 2), (11, n + 3), (15, n + 3), (12, n + 4), (14, n + 4),
                  (13, n + 5)], 'k')
        R.put(g, [(12, n + 1), (14, n + 1), (12, n + 2), (14, n + 2)], 'i')
        R.put(g, [(13, n + 1), (13, n + 2), (12, n + 3), (13, n + 3), (14, n + 3)], 'r'); R.put(g, [(13, n + 4)], 'i')
    elif mouth == 'clamp':
        R.put(g, [(12, n + 1), (13, n + 1), (14, n + 1)], 'i'); R.put(g, [(11, n + 1), (15, n + 1)], 'k')
        R.put(g, [(12, n + 2), (13, n + 2), (14, n + 2)], 'k')
    eyes = [(10, 12 + dy), (16, 12 + dy)]
    R.put(g, eyes, 'e'); R.put(g, [(x, y - 1) for x, y in eyes], 'D' if flat else 'k')
    R.put(g, [(9, 10 + dy), (11, 9 + dy)], 'S')   # the brow scar on his right (our left)
    g = R.pad(g)
    b = R.blank(g); bx = 3
    R.bone_v(b, bx, 13)
    R.line(b, [(10, 18), (bx + 2, 17), (bx + 1, 16)], 'P'); R.put(b, [(bx, 16), (bx - 1, 16), (bx - 1, 17)], 'P')
    return S(R.outline(R.over(R.outline(b), g)))

def gnaw_back(hd=0, bd=0, jaw=None, flat=False, T=4):
    GW_, GH_ = R.GW, R.GH + T
    g = [['.'] * GW_ for _ in range(GH_)]
    for x in (6, 19): R.leg(g, x, 19 + T + bd, 23 + T, 2)
    for cx in (7.0, 20.0):   # the walk's bigger ears (GNAW_EAR_N)
        ex = cx; ry = 2.3 if flat else 2.9; ey = 3.3 + T + hd + (0.6 if flat else 0)
        e = R.ell(ex, ey, 3.0, ry, GW_, GH_); R.put(g, e, 'P'); R.put(g, R.ell(ex, ey - .4, 1.9, max(.6, ry - 1.2), GW_, GH_), 'p'); R.ring(g, e)
    ey = 3.3 + T + hd + (0.6 if flat else 0)
    _torn(g, 7.0, ey, 3.0, 2.3 if flat else 2.9, 'left', (6, int(ey)))
    head = R.ell(13.5, 4.6 + T + hd, 5.4, 3.6, GW_, GH_); R.head_fill(g, head, 1 + T + hd, 9 + T + hd); R.ring(g, head)
    top = min(y for x, y in head)
    if jaw == 'open':
        R.put(g, [(12, top - 2), (13, top - 2), (14, top - 2)], 'p'); R.put(g, [(12, top - 1), (14, top - 1)], 'i')
        R.put(g, [(13, top - 1), (11, top - 1), (15, top - 1)], 'r')
    elif jaw == 'shut':
        R.put(g, [(13, top - 1)], 'p'); R.put(g, [(12, top - 1), (14, top - 1)], 'd')
    body = R.ell(13.5, 10.6 + T + bd, 9.0, 4.8, GW_, GH_) | R.ell(13.5, 14.6 + T + bd, 11.4, 7.0, GW_, GH_)
    body = {(x, y) for x, y in body if y <= 21 + T}
    if hd < -1:
        body |= {(x, y) for x in range(11, 17) for y in range(top + 5, 7 + T + bd)}
    R.fill(g, body, 6 + T + bd, 21 + T + bd); R.ring(g, body)
    for x, h in ((11, 2), (13, 3), (15, 2)):
        R.spike(g, x, min(y for X, y in body if X == x) + 1, h)
    for x, h in ((7, 1), (20, 1)):
        R.spike(g, x, min(y for X, y in body if X == x) + 1, h)
    for y in range(8, 18): R.put(g, [(13, y + T + bd)], 'A' if y % 3 != 1 else 'd')
    for y in (9, 12, 15): R.put(g, [(12, y + T + bd), (14, y + T + bd)], 'A')
    R.put(g, [(19, 12 + T + bd), (20, 13 + T + bd), (21, 13 + T + bd)], 'S'); R.put(g, [(6, 10 + T + bd), (7, 10 + T + bd)], 'S')
    g = R.pad(g)
    bx = 31
    b = R.blank(g); R.bone_v(b, bx, 16 + T)
    g = R.over(R.outline(b), g)
    tl = R.blank(g)
    R.line(tl, [(18, 21 + T), (20, 23 + T), (22, 23 + T), (24, 22 + T), (bx - 2, 22 + T), (bx - 1, 21 + T)], 'P')
    R.put(tl, [(bx - 1, 20 + T), (bx - 1, 19 + T), (bx, 19 + T), (bx + 1, 19 + T), (bx + 1, 18 + T)], 'P')
    return S(R.outline(R.over(g, tl, sep=False)))

def front_back_bites(mob):
    if BODY_OF[mob] == 'brat':
        s = {'wind': brat_front(1, 'tuck', False, True), 'smear': brat_front(-1, 'open', True, True),
             'hit': brat_front(0, 'clamp', True, False), 'rec': brat_front(0, 'closed', False, False)}
        n = {'wind': brat_back(1, 1, None, True), 'smear': brat_back(-2, 0, 'open', True),
             'hit': brat_back(-2, 0, 'shut', False), 'rec': brat_back(-1, 0, None, False)}
    else:
        s = {'wind': gnaw_front(1, 'closed', False, True), 'smear': gnaw_front(-1, 'open', True, True),
             'hit': gnaw_front(0, 'clamp', True, False), 'rec': gnaw_front(0, 'closed', False, False)}
        n = {'wind': gnaw_back(1, 1, None, True), 'smear': gnaw_back(-3, 0, 'open', True),
             'hit': gnaw_back(-3, 0, 'shut', False), 'rec': gnaw_back(-1, 0, None, False)}
    return s, n

VIEWS = {m: walk_views(m) for m in MOBS}
BITES = {}
for _m in MOBS:
    _s, _n = front_back_bites(_m)
    BITES[_m] = {'e': side_bites(_m), 's': _s, 'n': _n}
BITES['gnaw']['w'] = gnaw_w_bites()   # his own left-facing side bites (marks on his own side)
BITE_T = [0.32, 0.06, 0.15, 0.12]   # wind, smear, hit, rec (MOB_POSES brat / gnaw t)

# =====================================================================================================================
# PREVIEWS (x6 nearest-pixel, true timings, exact colours)
# =====================================================================================================================
OUT = '/tmp/wp/bigrats'
BEAT = 170
GROUND = W.GROUND
MIR = {'e': 'w', 'se': 'sw', 'ne': 'nw'}

def _img(w, h):
    from PIL import Image
    return Image.new('RGB', (w, h), GROUND)

def _view(mob, d):
    """(frames dict, flip) for any of the 8 directions."""
    if d in VIEWS[mob]: return VIEWS[mob][d], False
    src = {'w': 'e', 'sw': 'se', 'nw': 'ne'}[d]
    return VIEWS[mob][src], True

ORDER = ['e', 'se', 's', 'sw', 'w', 'nw', 'n', 'ne']

def turntable(mob, path):
    from PIL import Image
    fr = [(_view(mob, d)[0]['stand'], _view(mob, d)[1]) for d in ORDER]
    gap = 6
    Wd = gap + sum(len(r[0]) + gap for r, _ in fr); H = max(len(r) for r, _ in fr) + 5; base = H - 3
    im = _img(Wd, H); x = gap
    for rows, fl in fr:
        w = len(rows[0]); W.shadow(im, x + w // 2, base, max(4, w // 3))
        W.paste(im, rows, PALS[mob], x, base - len(rows) + 1, fl); x += w + gap
    big = im.resize((im.width * 4, im.height * 4), Image.NEAREST)
    out = Image.new('RGB', (big.width, big.height + im.height + 6), GROUND)
    out.paste(big, (0, 0)); out.paste(im, (gap, big.height + 3)); out.save(path)

def compass(mob, path, scale=6):
    cells = {'nw': (0, 0), 'n': (1, 0), 'ne': (2, 0), 'w': (0, 1), 'e': (2, 1), 'sw': (0, 2), 's': (1, 2), 'se': (2, 2)}
    cw = max(len(_view(mob, d)[0]['stand'][0]) for d in cells) + 6
    ch = max(len(_view(mob, d)[0]['stand']) for d in cells) + 6
    frames = []
    for i in range(4):
        im = _img(cw * 3, ch * 3)
        for d, (gx, gy) in cells.items():
            v, fl = _view(mob, d)
            g = v['walk'][i]; w, h = len(g[0]), len(g)
            cx, base = gx * cw + cw // 2, gy * ch + ch - 3
            W.shadow(im, cx, base, max(4, w // 3)); W.paste(im, g, PALS[mob], cx - w // 2, base - h + 1, fl)
        frames.append(im)
    W.save_gif(frames, path, scale, BEAT)

def loop(mob, path, scale=6):
    big = BODY_OF[mob] == 'gnaw'
    Wd, H = (220, 140) if big else (150, 100)
    cx, cy, rx, ry = Wd // 2, H // 2 + 8, Wd // 2 - 34, H // 2 - 26
    frames, dt, n = [], 50, 200 if big else 160
    for i in range(n):
        t = 2 * math.pi * i / n
        x, y = cx + rx * math.cos(t), cy + ry * math.sin(t)
        dx, dy = -rx * math.sin(t), ry * math.cos(t)
        a = math.degrees(math.atan2(abs(dy), abs(dx))); beat = (i * dt // BEAT) % 4
        if a < 22.5: d = 'e' if dx > 0 else 'w'
        elif a < 67.5: d = ('se' if dx > 0 else 'sw') if dy > 0 else ('ne' if dx > 0 else 'nw')
        else: d = 's' if dy > 0 else 'n'
        v, fl = _view(mob, d)
        g = v['walk'][beat]
        im = _img(Wd, H); w, h = len(g[0]), len(g); X, Y = int(round(x)), int(round(y))
        W.shadow(im, X, Y, max(4, w // 3)); W.paste(im, g, PALS[mob], X - w // 2, Y - h + 1, fl)
        frames.append(im)
    W.save_gif(frames, path, scale, dt)

def bites(mob, path, scale=6):
    """side | front | back: stand 0.6 s -> wind -> smear -> hit -> rec, true timings. Side frames anchored on the
    left edge (as the game) with MOB_POSES 'by'; front/back centred; feet on one baseline."""
    seq = [('stand', 600)] + list(zip(('wind', 'smear', 'hit', 'rec'), [int(t * 1000) for t in BITE_T]))
    def get(v, k): return VIEWS[mob][v]['stand'] if k == 'stand' else BITES[mob][v][k]
    cols = ['e', 'w', 's', 'n'] if 'w' in BITES[mob] else ['e', 's', 'n']
    widths = [max(len(get(v, k)[0]) for k, _ in seq) for v in cols]
    hmax = max(len(get(v, k)) for v in cols for k, _ in seq)
    gap = 8; H = hmax + 7; Wd = gap + sum(w + gap for w in widths); base = H - 4
    frames, durs = [], []
    for k, d in seq:
        im = _img(Wd, H); x = gap
        for v, w in zip(cols, widths):
            rows = get(v, k); fw = len(rows[0])
            side = v in ('e', 'w')
            by = SIDE_BY[mob][k] if (side and k != 'stand') else 0
            W.shadow(im, x + (w // 2 if not side else len(VIEWS[mob]['e']['stand'][0]) // 2) + (w - len(VIEWS[mob]['e']['stand'][0]) if v == 'w' else 0), base, max(4, w // 3))
            x0 = x if v == 'e' else x + w - fw if v == 'w' else x + (w - fw) // 2
            W.paste(im, rows, PALS[mob], x0, base - len(rows) + 1 + by)
            x += w + gap
        frames.append(im); durs.append(d)
    W.save_gif(frames, path, scale, durs)
    return frames

def strip(frames, path, scale=4):
    from PIL import Image
    s = Image.new('RGB', (frames[0].width, frames[0].height * len(frames)))
    for i, f in enumerate(frames): s.paste(f, (0, i * f.height))
    s.resize((s.width * scale, s.height * scale), Image.NEAREST).save(path)

def check():
    for m in MOBS:
        for d, v in VIEWS[m].items():
            for f in [v['stand']] + v['walk']:
                _w(f); bad = {c for r in f for c in r if c != '.' and c not in PALS[m]}
                assert not bad, (m, d, bad)
                if m == 'gnaw': assert not any('Y' in r for r in f), (m, d)
        for d, v in BITES[m].items():
            for k, f in v.items():
                _w(f); bad = {c for r in f for c in r if c != '.' and c not in PALS[m]}
                assert not bad, (m, d, k, bad)

if __name__ == '__main__':
    check()
    os.makedirs(OUT, exist_ok=True)
    for mob in MOBS:
        turntable(mob, os.path.join(OUT, 'turntable-%s.png' % mob))
        compass(mob, os.path.join(OUT, 'compass-%s.gif' % mob))
        loop(mob, os.path.join(OUT, 'loop-%s.gif' % mob))
        strip(bites(mob, os.path.join(OUT, 'bites-%s.gif' % mob)), os.path.join(OUT, 'bites-strip-%s.png' % mob))
        print(mob, {v: '%dx%d' % (len(VIEWS[mob][v]['stand'][0]), len(VIEWS[mob][v]['stand'])) for v in VIEWS[mob]},
              {v: {k: '%dx%d' % (len(f[0]), len(f)) for k, f in BITES[mob][v].items()} for v in BITES[mob]})
    print('wrote previews to', OUT)
