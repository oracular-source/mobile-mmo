"""Draft (Art 1, Dec 13, boar pilot, "boar8"): the thornback boar ('boar') in 8 directions with directional gores, built
the same way as the wolf pilot (tools/dir_wolf3.py) and with the same API: VIEWS['boar'][dir] = {'stand', 'walk' x4}
for 'e', 'se', 'ne', 's', 'n' (w / sw / nw are the right-facing ones mirrored), BITES['boar'][dir] = {'wind', 'smear',
'hit', 'rec'} for 'e', 's', 'n' (his gore: the tusk hook that ends his charge, and his normal melee swing). Not in the
game. Drawn pixel by pixel at real size as text grids (fill only, letters from REDO_PAL.boar), the black outline added
by ns_wolves.outline(), diagonals cleaned by tidy() (no black boxed in between legs and belly).

REFERENCES (Dec 13) and what was taken from them
- "pixel boar sprite" (Elthen's 2D wild boar, pixelmotion boar, magicae "free pixel art boars", OpenGameArt boars):
  the boar reads from ONE shape: a big wedge of shoulders and mane at the front, the back sloping DOWN to a smaller
  rump, the head hung low in front of the shoulders, short thin legs, and two bright accents only: the pale tusk and
  the snout disc at the very front. The eye is a single tiny dot; detail goes in the mane, not the body.
- "video game boar top down" (Sanctum Pixel top-down boar, "pigs rework", 8-direction animal bases): on a diagonal
  the head is the FRONT face turned (snout disc becomes a small block pointing down-right, both eyes as dots, the
  far eye at the snout's root); the shoulders stay the widest, highest mass in every view; seen from behind, a narrow
  rump with a thin tail and the mane's hump rising beyond it, ear tips over the top.
- Wild boar photos at 3/4 (Wikipedia "Wild boar", National Geographic, wildlife stock portraits): the head is a long
  wedge, forehead flat, the snout ends in a flat pink-grey disc; the lower tusks curve UP and back out of the mouth
  beside the snout (the near one is the brightest pixel of the head); the ears are small, pointed, set high and back;
  the eye is small and sits high, halfway from ear to snout; the near cheek is a broad dark jowl.
- Round 3 research (Dec 13, up-diagonal on its third pass; searched "pixel art boar sprite sheet 8 directions",
  "pixel pig walking up diagonal back view": Sanctum Pixel / Elthen / pixelmotion / Anokolisa boar packs, OpenGameArt
  "pigs rework"; the sheets themselves could not be downloaded here, so this leans on their pages and the usual
  rear-3/4 quadruped convention): (1) from behind at 3/4 the legs stay SHORT and tucked under a body that is most of
  the sprite; spacing comes from small dark gaps, not from spreading the legs to the corners (that reads as a table);
  (2) the near legs are the heavy, lit ones and the far legs are thin dark stubs peeking out between them; (3) the
  back is the big lit mass, the spine ridge running up toward the mane hump, which stays the highest point.
- Round 4 (owner, Dec 13): feet kept. Up-diagonal head end: from behind at 3/4 you still see the near tusk, so a
  2 px white hook curls up just past a dark near jowl, under a short snout tip; the jowl slopes back into the neck.
  Front gore 'hit': the dark throat box under the chin read as an open mouth; now the head just tosses up (disc and
  tusks raised) over a solid lit chest.

MODEL SHEET (fill pixels, before the outline; the outline adds 1 px all round)
- Height, thorn tip to hoof: 15 rows in every view (side, diagonals, front, back), the same as the approved front /
  back walks (tools/ns_boar.py, 15 x 17 with the outline), so he never grows or shrinks when he turns.
- Legs: 3 rows from the belly to the ground in every view: 2 rows of leg + the hoof row. Near legs 2 px ('d' lit
  front column, 'D' shade) with a 2 px hoof 'hh' (diagonals: + a dark toe 'D' in front, heavier); far legs 'D',
  behind the body, hoof 'h'. All hooves of a standing boar on the same ground row (round 3: diagonals too).
  A lifted hoof: 1 row up, its lower row one column forward.
- Body (side): 9 rows deep at the shoulder, 7 at the rump, the back sloping down from the withers (row 2) to the rump
  (row 4); 20 px from rump to chest. Diagonals: 13 px across, 4 rows climbing toward the far end. Side view is one
  row deeper than today's game boar (owner on wolves: "side a touch thicker so it matches the diagonals").
- Head: a wedge, small dark pointed ear set high and back, one tiny red eye 'e', the long snout ending in the pink
  disc 'p' (nostril 'h'), the white tusk 'w' curving up out of the jaw beside the disc. Side 10 px long; front 7 px
  wide (kept); diagonals 9 px wide, slim.
- Colours (REDO_PAL.boar, light from above): the back 'A', flank 'a', belly and jowl 'd', legs 'd'/'D', hooves and
  bristles 'h', the thorn ridge 'T' (bone) / 't' (its shade) running along the spine from the withers to mid-back.
- Tail: thin dark 'h' stalk with a tuft, attached at a fixed root pixel at the top of the rump in every frame,
  swinging one step every beat (side: up / level / down; diagonals: sways).

Walk loop [stand, A, stand, B], 170 ms a beat (game: 167); A = near fore + far hind lifted, B = the other pair.
'n' and 's' are ns_boar.S_FRAMES / N_FRAMES unchanged (owner approved).
GORES (e, s, n), MOB_POSES boar t = wind 0.18, smear 0.06, hit 0.15, rec 0.12 s:
wind = head dropped, tusks low, haunches set (also the frame the game shows while he "lowers his head" before a
charge); smear = the near fore steps forward, head driving forward and up, a dust puff 'u'/'U' at the hooves; hit =
head hooked up at the end of the stroke, tusk at the top, the near fore planted ahead; rec = head coming back down,
the fore leg stepping back under him. Hooves stay planted apart from the one step; the body never moves backwards.

python3 tools/dir_boar.py   -> previews in /tmp/wp/boar/ (turntable png, compass gif, loop gif, gores gif + strip)
import dir_boar as D; D.VIEWS['boar']['se']['walk'] / D.BITES['boar']['e']['smear'] -> rows with the outline."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ns_wolves as W
import ns_boar as NB

MOBS = ('boar',)
PAL = dict(NB.PAL, u='#8a7f70', U='#6e6458')   # REDO_PAL.boar + the dust colours from MOB_POSES boar
PALS = {'boar': PAL}

def _w(rows):
    w = len(rows[0])
    for r in rows: assert len(r) == w, (r, len(r), w)
    return list(rows)

def compose(WD, H, body, head=None, legs=(), lift=(), tail=None, extra=None, toe=False):
    """One fill grid. body: rows padded to WD x H. tail = (x, y, rows) painted only on empty pixels (behind). legs =
    [(name, x0, colours, top, foot)], painted in order (far first); 2-px colours are near legs (painted over the
    body), 1/2-px 'D..' far legs fill only empty pixels. A leg named in lift ends 1 row higher with its lowest row one
    column forward. The foot row is the hoof 'h'. head = (x, y, rows) on top; extra = {(x, y): letter} last."""
    g = [list(r.ljust(WD, '.')) for r in body] + [['.'] * WD for _ in range(H - len(body))]
    if tail:
        tx, ty, tr = tail
        for y, row in enumerate(tr):
            for x, c in enumerate(row):
                if c != '.' and g[ty + y][tx + x] == '.': g[ty + y][tx + x] = c
    for name, x0, cs, top, foot in legs:
        up = name in lift
        near = cs[0] != 'D'
        f = foot - (1 if up else 0)
        for y in range(top, f + 1):
            dx = 1 if (up and y == f) else 0
            for i, c in enumerate(cs):
                if y == f: c = 'h'
                if not near and g[y][x0 + i + dx] != '.': continue   # a far leg stays behind
                g[y][x0 + i + dx] = c
            if toe and near and y == f and x0 + len(cs) + dx < WD and g[y][x0 + len(cs) + dx] == '.':
                g[y][x0 + len(cs) + dx] = 'D'   # heavier near hoof: a dark toe in front
    if head:
        hx, hy, hr = head
        for y, row in enumerate(hr):
            for x, c in enumerate(row):
                if c != '.': g[hy + y][hx + x] = c
    for (x, y), c in (extra or {}).items(): g[y][x] = c
    return [''.join(r) for r in g]

def tidy(rows, y0=8):
    """After outline(): a black pixel boxed in by fill on 3 or 4 sides (a notch between a leg and the belly, a
    pinhole) becomes dark 'D', so the silhouette is one shape (wolf round 3 rule). Only from row y0 down (the belly and
    legs), so the black notches between the thorns stay."""
    g0 = [list(r) for r in rows]; g = [r[:] for r in g0]
    H, Wd = len(g), len(g[0])
    for y in range(y0, H):
        for x in range(Wd):
            if g0[y][x] != 'k': continue
            n = sum(1 for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))
                    if 0 <= x + dx < Wd and 0 <= y + dy < H and g0[y + dy][x + dx] not in '.k')
            if n >= 3 and y > 0 and g0[y - 1][x] not in '.k': g[y][x] = 'D'   # a notch under the body, open below
    return [''.join(r) for r in g]

# =====================================================================================================================
# SIDE ('e', facing right): fill 30 x 15. Rump left (x 2-8), withers over the fore legs (x 14-19), head hung low in
# front (x 20-29). Hind legs under the rump, fore legs under the shoulders; far legs a 'D' column behind the near.
# =====================================================================================================================
E_BODY = _w([
    "..............................",
    "...........T.T.T.T.T..........",   # thorn tips (the outline puts black between them)
    "..........tTtTtTtTtTh.........",   # the thorn ridge on the spine, from mid-back to the withers
    ".........hAhAAhAAhAAAh........",   # mane bristles over the withers (the highest point)
    ".......hAAaaaaaaaaaaAAh.......",
    ".....hAAaaaaaaaaaaaaaaAA......",   # the back sloping down to the rump
    "...hAAaaaaaaaaaaaaaaaaaa......",
    "..hAaaaaaaaaaaaaaaaaaaaa......",
    "..Aaaaaaaaaaaaaaaaaaaaaa......",
    "..daaaaaaaaaaaaaaaaaaaad......",
    "..ddaaaaaaaaaaaaaaaaaadd......",
    "...dddddddddddddddddddd.......",   # belly
])
E_HEAD = _w([   # 11 x 9, placed at (19, 4): a dark crease behind the jowl splits head from shoulder; the ear high and
    # back, the eye halfway, the head hung low to the flat snout disc; the tusk hooks up out of the jaw beside it
    "..h........",
    ".hhAh......",   # small pointed ear
    "dAAAAAA....",   # flat forehead
    "daaeaaAAA..",   # the eye
    "daaaaaaaAAp",   # top of the snout sloping down to the disc
    "ddaaaaawaap",   # the tusk tip...
    "ddaaaaawdhp",   # ...curving up out of the jaw; nostril
    ".ddddwwdd..",   # jaw, the tusk's root
    "..ddd......",   # jowl
])
E_HX, E_HY = 19, 4
E_TAILS = {   # anchored at (0, 4); the root (2, 6) 'h' against the top of the rump is the same in every frame
    -1: ["h..", ".h.", "..h", "...", "...", "..."],
    0: ["...", "...", "hhh", "h..", "...", "..."],
    1: ["...", "...", "..h", ".h.", "h..", "h.."],
}
E_LEGS = [('fh', 5, 'DD', 12, 14), ('ff', 15, 'DD', 12, 14), ('nh', 7, 'dD', 12, 14), ('nf', 17, 'dD', 12, 14)]

def side(lift=(), tail=0, head=None, extra=None):
    return compose(30, 15, E_BODY, (E_HX, E_HY, head or E_HEAD), E_LEGS, lift, (0, 4, E_TAILS[tail]), extra)

# =====================================================================================================================
# DOWN-RIGHT ('se'): fill 24 x 15. The side view turned toward us: rump up-left (further, higher), shoulders and head
# down-right (nearer, lower). His right flank faces down-left toward us; the thorn ridge runs along the upper edge to
# the withers. Feet: near fore lowest (row 14), far fore 13, near hind 13, far hind 12.
# Head: the FRONT face (ns_boar) turned 3/4 and slimmed: both red eyes (the far one at the snout's root), a step in
# the outline where the skull ends and the snout comes out, the disc pointing down-right, the near tusk in front.
# =====================================================================================================================
SE_BODY = _w([
    "........................",
    "......T.T.T.T...........",   # thorn tips
    ".....tTtTtTtTh..........",   # the ridge running up-right to the withers
    "...hAhAAhAAhAAh.........",   # mane
    "..hAAaaaaaaaaAAh........",
    ".hAaaaaaaaaaaaaA........",
    ".Aaaaaaaaaaaaaaa........",   # rump up-left
    ".daaaaaaaaaaaaaa........",
    ".ddaaaaaaaaaaaaa........",
    "..ddaaaaaaaaaaaa........",
    "...dddaaaaaaaaaa........",
    ".......ddaaaaaad........",   # the near flank's lower edge coming toward us
    ".........ddddd..........",
])
SE_HEAD = _w([   # 13 x 9 at (11, 4): below the mane's hump. Round 2 (owner, Dec 13: "the tusk isn't reading"): the
    # near tusk is a 3 px white hook rising out of the jaw right beside the disc, with a dark line drawn round it inside
    # the face ('k') so it stands off the dark muzzle; the far tusk is one pixel peeking past the disc's right edge.
    ".h......h....",   # ears: near (our left), far
    "hhA....hAh...",
    "hAAAAAAAAA...",   # brow
    "daeAAAAeA....",   # near eye | far eye at the snout's root
    "daaaaaaakAA..",   # the skull ends: a step, the snout comes out down-right; the tusk's dark rim above its tip
    "ddaaaaakwkAp.",   # the near tusk's tip, hooked up and in toward the disc
    ".daaaakwkpppw",   # the tusk rising beside the disc | the disc, pointing down-right | the far tusk peeking
    "..dddddwdpph.",   # the tusk's root in the jaw | nostril
    "...dddd......",
])
SE_HX, SE_HY = 11, 4
SE_TAILS = {   # anchored at (0, 3); the root (1, 4) against the top of the rump, the same every frame
    -1: ["h..", "h..", "...", "...", "..."],
    0: ["...", "h..", "h..", "h..", "..."],
    1: ["...", "h..", "h..", ".h.", ".h."],
}
SE_LEGS = [('fh', 5, 'DD', 11, 12), ('ff', 16, 'DD', 12, 13), ('nh', 2, 'dD', 11, 13), ('nf', 9, 'dD', 12, 14)]

def se(lift=(), tail=0, extra=None):
    return compose(25, 15, SE_BODY, (SE_HX, SE_HY, SE_HEAD), SE_LEGS, lift, (0, 3, SE_TAILS[tail]), extra, toe=True)

# =====================================================================================================================
# UP-RIGHT ('ne'): fill 24 x 15. The back view turned: rump nearest (down-left, lit haunch top), the spine and thorn
# ridge running up-right to the mane; the head mostly behind the mane: ear tips and a sliver of snout past the right
# cheek, no face. His right flank faces down-right toward us. Feet: near hind lowest (14), far hind 13, near fore 13,
# far fore 12 (round 3: all on row 14). Tail: a thin stalk with a tuft off the rump's back end, swaying.
# =====================================================================================================================
NE_BODY = _w([
    "...............h..h......",   # ear tips beyond the mane
    "...........T..hAhhAh.....",
    ".........T.tThAAhAAAAa...",   # the hump of the mane: thorn tips, dark bristle streaks; the back of the head
    "........tTtThAhAAaaaaap..",   # round 4: the head rounds off into a short snout tip pointing up-right...
    "......hAtTtAAhAaaaaaddw..",   # ...the near cheek a dark jowl, the near tusk's tip hooking up just past it
    "....hAAAhtAAaaaaaaaddw...",   # the tusk's root under the jowl; a dip between the hump and the rump
    "...hAAAAAhaaaaaaaadd.....",   # round 4: the jowl sloping back into the neck under the tusk
    "..hAAAAAAAdaaaaaad.......",   # the near haunch, round and lit on top, a short crease in front of it
    "..AAAaaaaaadaaaaddd......",
    "..daaaaaaaadaaaaddd......",   # round 3: round 1's body, the chest one row deeper over the fore pair...
    "...ddaaaaadddddddd.......",   # ...so every leg is round 1's length (2 rows + hoof below the belly)
    ".....dddddd..............",   # the near haunch rounding down into the near hind leg
])
NE_TAILS = {   # anchored at (0, 7); root (1, 8) against the rump's back end, the same every frame
    -1: ["h..", ".h.", "...", "...", "..."],
    0: ["...", ".h.", ".h.", "hh.", "..."],
    1: ["...", ".h.", ".h.", ".h.", ".hh"],
}
# Round 1 (legs "too close together") -> round 2 spread them far apart ("table legs", owner Dec 13: "a step in the
# wrong direction") -> round 3, between the two: round 1's compact body and leg spots, every hoof on the ground row
# (14), legs not stretched; near legs 2 px with a dark toe, far legs a single darker 'D' column, so one pixel of
# ground shows between near and far hind, hind and fore pair, and near and far fore.
NE_LEGS = [('ff', 17, 'D', 11, 14), ('fh', 8, 'D', 11, 14), ('nf', 12, 'dD', 10, 14), ('nh', 3, 'dD', 11, 14)]

def ne(lift=(), tail=0, extra=None):
    return compose(25, 15, NE_BODY, None, NE_LEGS, lift, (0, 7, NE_TAILS[tail]), extra, toe=True)

# =====================================================================================================================
# WALKS: [stand, A, stand, B]; the tail moves every beat. Front / back: ns_boar's approved frames, unchanged.
# =====================================================================================================================
A_LIFT, B_LIFT = ('nf', 'fh'), ('ff', 'nh')

def walk_views(mob='boar'):
    v = {}
    fin = W.outline
    st = fin(side())
    v['e'] = {'stand': st, 'walk': [st, fin(side(A_LIFT, -1)), st, fin(side(B_LIFT, 1))]}
    st = tidy(fin(se()))
    v['se'] = {'stand': st, 'walk': [st, tidy(fin(se(A_LIFT, -1))), st, tidy(fin(se(B_LIFT, 1)))]}
    st = tidy(fin(ne()))
    v['ne'] = {'stand': st, 'walk': [st, tidy(fin(ne(A_LIFT, -1))), st, tidy(fin(ne(B_LIFT, 1)))]}
    v['s'] = {'stand': NB.S_FRAMES['stand'][0], 'walk': list(NB.S_FRAMES['walk'])}
    v['n'] = {'stand': NB.N_FRAMES['stand'][0], 'walk': list(NB.N_FRAMES['walk'])}
    return v

VIEWS = {'boar': walk_views()}

# =====================================================================================================================
# GORES. Side ('e'): fill 33 x 15, the body at the same columns as the side stand (frames anchored on the left edge,
# as the stand), spare columns on the right for the head going forward. Hooves stay planted except the near fore's one
# step; the body never moves back. wind: crouched a row, head dropped, ear laid back, tusk low (also his charge tell);
# smear: the near fore steps forward off the ground, head driving forward and down, a small dirt puff at the front hoof (round 2: nothing behind the rump); hit: the
# head hooked UP at the end of the stroke, snout and tusk high, the near fore planted ahead; rec: head back down a px
# ahead of the stand, the near fore stepping back under him.
# =====================================================================================================================
BW = 33
E_HEAD_LOW = _w([   # the side head with the ear laid flat back, for the wind-up
    "...........",
    "hhA........",   # ear pinned back
    "dAAAAAA....",
    "daaeaaAAA..",
    "daaaaaaaAAp",
    "ddaaaaawaap",
    "ddaaaaawdhp",
    ".ddddwwdd..",
    "..ddd......",
])
E_HEAD_UP = _w([   # the head hooked up: the snout swung up-right, the disc on top, the tusk hooking up beside it
    ".......pp.",   # the disc, pointing up
    "......Aaph",   # nostril
    "..h..AAaaw",   # the tusk's tip...
    ".hhAAAaaww",   # ...curving up out of the raised jaw
    "dAAAeaaad.",   # the eye
    "daaaaaaad.",
    "ddaaaaadd.",
    ".ddddddd..",
    "..ddd.....",
])

def _col(x, top, foot): return [(x, y) for y in range(top, foot + 1)]

def side_bite(body_dy, head, hx, hy, legs, tail, dust=()):
    """legs: [(colours, [(x, y) top -> hoof])] painted in order; the last point of each is the hoof 'h'. dust: [(x, y,
    letter)] puffs kicked up behind the hooves."""
    body = ['.' * 30] * body_dy + E_BODY
    g = [list(r.ljust(BW, '.')) for r in body] + [['.'] * BW for _ in range(15 - len(body))]
    for y, row in enumerate(tail):
        for x, c in enumerate(row):
            if c != '.' and g[4 + body_dy + y][x] == '.': g[4 + body_dy + y][x] = c
    for cs, pts in legs:
        for j, (x, y) in enumerate(pts):
            for i, c in enumerate(cs):
                if cs[0] == 'D' and g[y][x + i] != '.': continue
                g[y][x + i] = 'h' if j == len(pts) - 1 else c
    for y, row in enumerate(head):
        for x, c in enumerate(row):
            if c != '.': g[hy + y][hx + x] = c
    rows = W.outline([''.join(r) for r in g])
    for x, y, c in dust:   # dust sits on the ground, no outline
        r = list(rows[y + 1]); r[x + 1] = c; rows[y + 1] = ''.join(r)
    return rows

FAR = [('DD', _col(5, 12, 14)), ('DD', _col(15, 12, 14))]
def side_bites():
    crouch = [('DD', _col(5, 13, 14)), ('DD', _col(15, 13, 14)), ('dD', _col(7, 13, 14)), ('dD', _col(17, 13, 14))]
    step = FAR + [('dD', _col(7, 12, 14)), ('dD', [(17, 12), (18, 12), (19, 13)])]       # near fore forward, off the ground
    plant = FAR + [('dD', _col(7, 12, 14)), ('dD', [(17, 12), (18, 13), (19, 14)])]      # planted ahead, braced
    back = FAR + [('dD', _col(7, 12, 14)), ('dD', [(17, 12), (17, 13), (18, 14)])]       # stepping back under him
    # Round 2 (owner, Dec 13: something came out of his back end): no dust behind the rump; a small puff of dirt on
    # the ground at the front hoof as it digs in, fading on the next frame.
    dust = [(21, 14, 'U'), (22, 14, 'u')]
    dust2 = [(22, 14, 'u')]
    return {
        'wind': side_bite(1, E_HEAD_LOW, 19, 6, crouch, E_TAILS[0]),
        'smear': side_bite(0, E_HEAD, 21, 5, step, E_TAILS[-1], dust),
        'hit': side_bite(0, E_HEAD_UP, 21, 3, plant, E_TAILS[-1], dust2),
        'rec': side_bite(0, E_HEAD, 20, 4, back, E_TAILS[0]),
    }

# ---------------------------------------------------------------------------------------------------------------------
# FRONT gore ('s', target below): fill 15 x 16 (the stand's 13 + a column each side for the step and the tusks; row 15
# is free for the stepping hoof, so the planted hooves stay on row 14 in every frame, BITE_GROUND). Built from the
# approved front face: wind = head dropped a row (more back and forehead show), ears pinned out, tusks low; smear = the
# head driving at you, the disc bigger and lower, tusk tips wider, his right fore (our left) stepping toward you, dust;
# hit = the head hooked UP: the disc raised to the cheeks, both tusks thrown up beside the eyes, the throat and chest
# showing under the chin, the step planted; rec = back toward the stand, the step coming back.
# ---------------------------------------------------------------------------------------------------------------------
S_WIND = _w([
    ".......T.......",
    "......TtT......",
    "...AhA.T.AhA...",
    ".AhAAhTtThAAhA.",
    ".hAhAAhTtAAhAh.",   # the hump bulges: head down, more back shows
    "hh.aA..T..Aa.hh",   # ears pinned out to the sides
    ".h..AAAAAAA..h.",   # forehead seen from above
    ".d..aeaAaea..d.",
    ".da.aaaaaaa.ad.",
    ".dd.aaaaaaa.dd.",
    ".d.w.aaaaa.w.d.",
    ".D.w.phphp.w.D.",
    ".D..w.ppp.w..D.",   # tusks and disc low, near the ground
    "..dD.......Dd..",   # legs bent (crouched): the hind hooves hidden
    "..hh.......hh..",
    "...............",
])
S_SMEAR = _w([
    ".......T.......",
    "......TtT......",
    "...AhA.T.AhA...",
    ".AhAAhTtThAAhA.",
    ".h.aA..T..Aa.h.",
    ".hh..AAAAA..hh.",
    ".d..aeaAaea..d.",
    ".da.aaaaaaa.ad.",
    ".dd.aaaaaaa.dd.",
    ".d..aaaaaaa..d.",   # the head a row lower, driving at you...
    ".D.w.aaaaa.w.D.",
    ".D.w.ppppp.w.D.",   # ...the disc nearer: bigger
    "..dDwphphpwDd..",
    "..dD.ppppp.Dd..",
    ".dD........hh..",   # his right fore (our left) stepping toward you...
    ".hhu........u..",   # ...a row nearer; dust at the hooves
])
S_HIT = _w([
    ".......T.......",
    "......TtT......",
    "...AhA.T.AhA...",
    ".AhAAhTtThAAhA.",
    ".hw.A..T..A.wh.",   # both tusks thrown up beside the brow, clear of the face (no grin)
    ".hw..aAAAa..wh.",
    ".dw.aeaAaea.wd.",
    ".d.w.ppppp.w.d.",   # the disc raised, pointing up at the target
    ".da..phphp..ad.",
    # round 4 (owner, Dec 13: "looks like he opens his mouth"): no dark throat box under the chin; the head simply
    # tossed up, and below it the broad chest filling in solid between the shoulders, lit like the body.
    ".ddaa.ddd.aadd.",   # a short chin under the disc, the chest closing in beside it
    ".daaaaaaaaaaad.",   # the chest, one solid mass between the shoulders
    ".DdaaaaaaaaadD.",
    ".D.ddddddddd.D.",
    "..dD.......Dd..",
    ".dD........hh..",   # the step planted a row nearer
    ".hh.........u..",
])
S_REC = _w([
    ".......T.......",
    "......TtT......",
    "...AhA.T.AhA...",
    ".AhAAhTtThAAhA.",
    ".h.aA..T..Aa.h.",
    ".hh..AAAAA..hh.",
    ".d..aeaAaea..d.",
    ".da.aaaaaaa.ad.",
    ".dd.aaaaaaa.dd.",
    ".d.w.aaaaa.w.d.",
    ".D.w.phphp.w.D.",
    ".D..w.ppp.w..D.",
    "..dD.......Dd..",
    "..dD.h...h.Dd..",
    "..hh.......hh..",
    "...............",
])
# BACK gore ('n', target above): fill 15 x 17 (2 free rows on top for the tusks going up; hooves on row 16). wind = the
# head dropped out of sight behind the mane (no ear tips), the hump up, haunches set; smear = the head driving up past
# the mane: ear tips and both tusk tips show over it, the front hooves in the gap step up a row, dust behind; hit =
# the head hooked up high: the disc and both tusks over the mane; rec = ears back over the mane, the tail swinging.
N_STAND_FILL = [r[1:-1].replace('k', '.') for r in NB.N_FRAMES['stand'][0][1:-1]]
def _n(rows): return ['.' * 15] * (17 - len(rows)) + ['.' + r + '.' if len(r) == 13 else r for r in rows]
N_WIND = _n([
    "......T......",
    ".....TtT.....",
    ".AhAh.T.hAhA.",   # no ear tips: the head is down behind the mane
    "AhAAhTtThAAhA",
    "ahAAh.T.hAAha",
    "daAhAAhAAhAad",
    "daaAAAaAAAaad",
    "daaaaaaaaaaad",   # no waist: hunched
    "daAAAahaAAAad",
    "aAAAAahaAAAAa",
    "daAAaahaaAAad",
    ".daaahhhaaad.",
    ".dDd..h..dDd.",
    ".dD.......Dd.",
    ".hh.......hh.",
])
N_SMEAR = _n([
    "...w.....w...",   # tusk tips over the mane...
    "...wh.T.hw...",   # ...and the ear tips, the head driving up
    "....hTtTh....",
    ".AhAh.T.hAhA.",
    "AhAAhTtThAAhA",
    "ahAAh.T.hAAha",
    "daAhAAhAAhAad",
    "daaAAAaAAAaad",
    ".daaaaaaaaad.",
    "daAAAahaAAAad",
    "aAAAAahaAAAAa",
    "daAAaahaaAAad",
    ".daaahhhaaad.",
    ".dDdh.h.hdDd.",   # the front hooves stepping up a row in the gap
    ".dD...h...Dd.",
    "uhh.......hhu",   # dust kicked back at the hind hooves
])
N_HIT = [r for r in [
    "......ppp......",   # the snout disc hooked up over the mane
    "...w.hpppd.w...",   # tusks thrown up either side
    "...ww.hAh.ww...",
    "....h.TtT.h....",
    "..AhAh.T.hAhA..",
    ".AhAAhTtThAAhA.",
    ".ahAAh.T.hAAha.",
    ".daAhAAhAAhAad.",
    ".daaAAAaAAAaad.",
    "..daaaaaaaaad..",
    ".daAAAahaAAAad.",
    ".aAAAAahaAAAAa.",
    ".daAAaahaaAAad.",
    "..daaahhhaaad..",
    "..dDdh.h.hdDd..",
    "..dD...h...Dd..",
    "..hh.......hh..",
]]
N_REC = _n([
    "...h.....h...",   # ears back over the mane
    "...h..T..h...",
    "....hTtTh....",
    ".AhAh.T.hAhA.",
    "AhAAhTtThAAhA",
    "ahAAh.T.hAAha",
    "daAhAAhAAhAad",
    "daaAAAaAAAaad",
    ".daaaaaaaaad.",
    "daAAAahaAAAad",
    "aAAAAahaAAAAa",
    "daAAaahaaAAad",
    ".daaahhhaaad.",
    ".dDd..h..dDd.",
    ".dD.h..h.hDd.",   # the tail swinging back
    ".hh.......hh.",
])
FRONT = {'wind': S_WIND, 'smear': S_SMEAR, 'hit': S_HIT, 'rec': S_REC}
BACK = {'wind': N_WIND, 'smear': N_SMEAR, 'hit': N_HIT, 'rec': N_REC}

def _dusted(rows):
    """Outline, then dust pixels ('u'/'U') lose their outline: puffs on the ground, not solid things."""
    clean = [r.replace('u', '.').replace('U', '.') for r in rows]
    out = W.outline(clean)
    g = [list(r) for r in out]
    for y, r in enumerate(rows):
        for x, c in enumerate(r):
            if c in 'uU': g[y + 1][x + 1] = c
    return [''.join(r) for r in g]

BITE_T = [0.18, 0.06, 0.15, 0.12]   # wind, smear, hit, rec (MOB_POSES boar t)
BITES = {'boar': {'e': side_bites(), 's': {k: _dusted(v) for k, v in FRONT.items()},
                  'n': {k: _dusted(v) for k, v in BACK.items()}}}
# Rows under the planted hooves in each gore frame (outlined): front frames keep a free row for the stepping hoof.
BITE_GROUND = {'e': {k: 0 for k in FRONT}, 's': {k: 1 for k in FRONT}, 'n': {k: 0 for k in BACK}}

# =====================================================================================================================
# PREVIEWS (x6, true timings, exact colours): turntable, compass, loop, gores. Only when run as a script.
# =====================================================================================================================
OUT = '/tmp/wp/boar'
ORDER = [('e', False), ('se', False), ('s', False), ('se', True), ('e', True), ('ne', True), ('n', False), ('ne', False)]
BEAT = 170

def _img(w, h):
    from PIL import Image
    return Image.new('RGB', (w, h), W.GROUND)

def turntable(path):
    """The 8 standing frames in a row (E, SE, S, SW, W, NW, N, NE) at x4, and the same row at x1 under it."""
    from PIL import Image
    fr = [(VIEWS['boar'][d]['stand'], f) for d, f in ORDER]
    gap = 6
    Wd = gap + sum(len(r[0]) + gap for r, _ in fr); H = max(len(r) for r, _ in fr) + 5; base = H - 3
    im = _img(Wd, H); x = gap
    for rows, fl in fr:
        w = len(rows[0]); W.shadow(im, x + w // 2, base, max(4, w // 3))
        W.paste(im, rows, PAL, x, base - len(rows) + 1, fl); x += w + gap
    big = im.resize((im.width * 4, im.height * 4), Image.NEAREST)
    out = Image.new('RGB', (big.width, big.height + im.height + 6), W.GROUND)
    out.paste(big, (0, 0)); out.paste(im, (gap, big.height + 3)); out.save(path)

def compass(path, scale=6):
    """8 directions walking their 4-beat loops at 170 ms, on a 3 x 3 grid around an empty centre."""
    cells = {'nw': (0, 0), 'n': (1, 0), 'ne': (2, 0), 'w': (0, 1), 'e': (2, 1), 'sw': (0, 2), 's': (1, 2), 'se': (2, 2)}
    src = {'nw': ('ne', True), 'w': ('e', True), 'sw': ('se', True)}
    cw, ch = 38, 22
    frames = []
    for i in range(4):
        im = _img(cw * 3, ch * 3)
        for d, (gx, gy) in cells.items():
            v, fl = src.get(d, (d, False))
            g = VIEWS['boar'][v]['walk'][i]; w, h = len(g[0]), len(g)
            cx, base = gx * cw + cw // 2, gy * ch + ch - 3
            W.shadow(im, cx, base, max(4, w // 3)); W.paste(im, g, PAL, cx - w // 2, base - h + 1, fl)
        frames.append(im)
    W.save_gif(frames, path, scale, BEAT)

def loop(path, scale=6):
    """Walking an oval loop (as tools/dir_wolf3.py): side view within 22 degrees of flat, front/back past 68, the
    diagonals between; 50 ms a GIF frame, the walk beat 170 ms."""
    Wd, H, cx, cy = 150, 100, 75, 54
    frames, dt, n = [], 50, 160
    for i in range(n):
        t = 2 * math.pi * i / n
        x, y = cx + 56 * math.cos(t), cy + 30 * math.sin(t)
        dx, dy = -56 * math.sin(t), 30 * math.cos(t)
        a = math.degrees(math.atan2(abs(dy), abs(dx))); beat = (i * dt // BEAT) % 4; flip = dx < 0
        if a < 22: v = 'e'
        elif a < 68: v = 'se' if dy > 0 else 'ne'
        else: v, flip = ('s' if dy > 0 else 'n'), False
        g = VIEWS['boar'][v]['walk'][beat]
        im = _img(Wd, H); w, h = len(g[0]), len(g); X, Y = int(round(x)), int(round(y))
        W.shadow(im, X, Y, max(4, w // 3)); W.paste(im, g, PAL, X - w // 2, Y - h + 1, flip)
        frames.append(im)
    W.save_gif(frames, path, scale, dt)

def gores(path, scale=6):
    """side | front | back, each: stand 0.6 s -> wind -> smear -> hit -> rec, true timings; side frames anchored left
    (as the game anchors them on the body), front/back centred, every frame standing on its planted hooves."""
    seq = [('stand', 600)] + list(zip(('wind', 'smear', 'hit', 'rec'), [int(t * 1000) for t in BITE_T]))
    def get(v, k):
        if k == 'stand': return VIEWS['boar'][v]['stand'], 0
        return BITES['boar'][v][k], BITE_GROUND[v][k]
    views = ('e', 's', 'n')
    widths = [max(len(get(v, k)[0][0]) for k, _ in seq) for v in views]
    hmax = max(len(get(v, k)[0]) for v in views for k, _ in seq)
    gap = 8; H = hmax + 6; Wd = gap + sum(w + gap for w in widths); base = H - 3
    frames, durs = [], []
    for k, d in seq:
        im = _img(Wd, H); x = gap
        for v, w in zip(views, widths):
            rows, below = get(v, k); fw = len(rows[0])
            W.shadow(im, x + (15 if v == 'e' else w // 2), base, 10 if v == 'e' else 5)
            x0 = x if v == 'e' else x + (w - fw) // 2
            W.paste(im, rows, PAL, x0, base - len(rows) + 1 + below)
            x += w + gap
        frames.append(im); durs.append(d)
    W.save_gif(frames, path, scale, durs)
    return frames

def strip(frames, path, scale=4):
    from PIL import Image
    s = Image.new('RGB', (frames[0].width, frames[0].height * len(frames)))
    for i, f in enumerate(frames): s.paste(f, (0, i * f.height))
    s.resize((s.width * scale, s.height * scale), Image.NEAREST).save(path)

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    turntable(os.path.join(OUT, 'turntable-boar.png'))
    compass(os.path.join(OUT, 'compass-boar.gif'))
    loop(os.path.join(OUT, 'loop-boar.gif'))
    strip(gores(os.path.join(OUT, 'gores-boar.gif')), os.path.join(OUT, 'gores-strip-boar.png'))
    print({v: '%dx%d' % (len(VIEWS['boar'][v]['stand'][0]), len(VIEWS['boar'][v]['stand'])) for v in VIEWS['boar']},
          {v: {k: '%dx%d' % (len(f[0]), len(f)) for k, f in BITES['boar'][v].items()} for v in BITES['boar']})
    print('wrote previews to', OUT)
