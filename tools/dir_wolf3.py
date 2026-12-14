"""Draft (Art 1, Dec 11, wolf pilot round 3, "wolf3"): round 2 (tools/dir_wolf2.py) with the owner's four notes fixed;
same API (VIEWS[mob][dir]['walk'...], BITES[mob][dir][...]). Not in the game. The blight wolf ('wolf') drawn as ONE
animal in every view, walks and bites, from one model sheet; Old Scar ('oldscar') is the same drawings in his palette
with his marks. Drawn pixel by pixel at real size as text grids (fill only, letters from ns_wolves.PALS), the black
outline added by ns_wolves.outline().

ROUND 3 (Dec 11) references and what was taken from them
- "pixel wolf 8 direction sprite" (Time Fantasy "Wolf Pack", LPC wolf, Elthen's wolf, 8-direction animal bases) and
  "video game wolf top down" (Admurin top-down wolf, 32x32 wolves): the down-diagonal head is the FRONT face turned,
  not the side head with a second eye: both eyes as dots on a broad skull, and the muzzle a separate narrower block
  that sticks OUT of the head's outline toward the viewer's side, with a step in the silhouette (the stop) above it.
  Legs on diagonals read through colour (lit near leg, dark far leg) and a clean outer outline, not black lines inside.
- Wolf head photos at 3/4 (stock gray wolf portraits): the near eye sits further from the muzzle, the far eye right
  at the muzzle's root; the near cheek ruff is the lightest, widest area; the nose is the lowest, most forward point.
ROUND 3 changes (owner notes on round 2)
1. SE / SW face: new SE_HEAD_CLOSED (13 x 10): near ear a row taller, both red eyes with dark outer sockets, a light
   near cheek, the muzzle coming out below the far eye and pointing down-right to a 2 px black nose, mouth closed.
2. SE / NE less skinny / janky: tidy() turns black outline pixels boxed in on 3 sides (leg-to-belly notches) into dark
   fur; near paws get a dark toe (3 px); SE hind legs a row longer; the far fore a column nearer. Bodies not wider.
3. Side 1 row deeper (chest and waist) for walks AND side bites: the back raised a row (legs and feet unchanged).
4. Tails: side, SE and NE tails swing up / level / down with a fixed root pixel; the up beat puts the tip 2-4 rows
   above the back. NE canvas 2 columns wider on the left (fill 23, 25 with the outline) to make room for it.
Kept: NE heads, front and back walks, the gait, all bites (apart from the deeper side body), Old Scar's marks.
TEETH FIX (Dec 13, owner: the clamped teeth read as a row of white "piano keys"): references "pixel wolf bite sprite",
"video game wolf attack animation" and snarling-wolf photos (notes in tools/dir_rend.py): what reads in a snarl is the
two big canines top and bottom, dark gums and lip line, the small front teeth barely show. So the clamp (side, front)
and the side gape now show one upper and one lower canine (front: two of each, the lower ones inside the upper ones)
with the gap and the lip dark; everything else unchanged. The front gape keeps its 3 + 3 fangs (owner asked for them).
BUCK-TEETH FIX (Dec 13, owner: the side teeth of all three wolves read as a rodent's buck teeth): the side gape's and
clamp's canines moved one column BACK from the nose tip (under the muzzle's middle), the upper one hanging over the
lower lip, the lower one rising behind it; the snout's front is dark lip. Front and back bites unchanged (approved).

MORE-TEETH FIX (Dec 13, owner: one canine top and bottom reads like a rodent; "more teeth"). Research: wolf skull and
dentition (a-z-animals "wolf teeth", Animal Diversity Web carnivore teeth / carnassial side views, the wolf mandible
diagram), snarling-wolf profile photos (stock close-ups, how2drawanimals "wolf growling"), pixel wolves (OpenGameArt
LPC wolf / pixel wolf / fenrir sprite, pixie.haus snarling wolves). Learned: a wolf has 42 teeth; in profile, front to
back: small incisors, a gap, the big curved-back canine (the longest, upper and lower; the lower one sits IN FRONT of
the upper), then a row of smaller pointed premolars (the carnassial a long blade); the rows meet like scissors, so a
shut mouth is a zig-zag. Small pixel wolves show this as 1 px points alternating top and bottom with dark gaps (gums),
the canines 2 px at the root and a row longer. Applied ONLY to the teeth: the side gape and clamp keep their exact head
and mouth outline (owner: don't change the design); inside it the upper row hangs from a dark gum (premolar, canine,
small incisor), the lower row rises (premolar, lower canine in front), the clamp interlocks as a zig-zag with the
upper canine running down over the lower lip. Front and back bites unchanged.
SHORTER-TEETH FIX (Dec 13, owner: "much better", but one really long tooth in the middle read as top and bottom
teeth joined). Kept the rows (Greyfang's proportions as the guide) with three rules: no tooth spans jaw to jaw; the
canines only 1 row longer than the others; no column more than 2 px of white. Open: upper row (premolar, canine,
incisor) on the gum, only the canine's tip in the red; lower row (premolar, canine in front) set in the gaps so the red
mouth stays clear between. Clamp: the rows interlock in the gaps; the upper canine stops above the lip, the lower
canine's root sits in the lip.

ROUND 2 REFERENCES (Dec 7) and the rules taken from them
- Real wolf proportions (dimensions.com gray wolf; Creative Bloq "how to draw a wolf"): body about 3 heads long, the
  legs about as long as the chest is deep (long thin legs, elbow at mid height), a deep narrow chest and a tucked
  waist, a long narrow muzzle about as long as the skull with a big black nose, tall triangular ears, a thick tail
  that hangs low (to about the hock) and ends in a dark tip.
- 8-direction pixel wolves (LPC wolf, Time Fantasy "Wolf Pack", Admurin top-down wolf: 4-frame walks per direction):
  every view keeps the same head, the same leg length and the same colour blocks; a diagonal is the side view turned
  45 degrees, not a new drawing: the body gets SHORTER across and runs up the screen toward the far end; the far legs
  are darker and sit one row higher; the tail is a clear brush that sticks out past the body (never a 1 px line that
  could be read as a leg).
- So here: one model sheet (below) and every view built from it; mouths closed in every walk (black nose, no red, no
  teeth); jaws only open in a bite (closed -> wide open in the lunge -> clamped, fangs interlocking -> closed).

MODEL SHEET (fill pixels, before the outline)
- Height, ear tip to paw: 15 rows in every view (side, both diagonals, front, back) so he never grows or shrinks.
- Legs: 5 rows from the belly to the ground in side and diagonal views (4 rows of leg + the paw row); near legs 2 px
  wide (lit front column 'a', shade 'D'), far legs 1 px 'D' (darker, behind), paws 2 px 'a' near / 1 px 'd' far.
  A lifted paw: exactly 1 row up, its lower 2 rows one column forward. Planted paws stay on their ground row.
- Body depth: 6 rows at the chest, 4 at the tucked waist (side); the same in the diagonals. Body length, rump to
  chest: 16 px side, 11 px across in the diagonals (+4 rows up the screen toward the far end).
- Head: tall ears (3 rows, dark inside), skull 3 rows, muzzle 2 rows + the black nose, the jaw a dark row under it;
  11 px long side, 11 px wide in the diagonals (between the side head and the 9 px front head).
- Colour blocks, light from above: the back / spine 'A' (light), flank 'a' (mid), belly and under-jaw 'd' (dark),
  far legs 'D'; red eyes 'e'; the blight patch 'B'/'b' on his RIGHT flank just behind the shoulder (side: mid flank;
  SE/NE: the flank facing us; front: his right shoulder = our left; back: our right).
- Tail: a 2-3 px brush, light top 'a', shade 'd', dark tip 'D', about 6 px long, hanging from the top of the rump.
  It swings 1 px every beat of every walk (side: tip up/down; diagonals and back: sways left/right).
- Hackles: three short spikes over the withers in the side view only (in the diagonals they sat beside the ears and
  read as extra ears).

Views: 'e' side (facing right), 'se' down-right, 's' front, 'ne' up-right, 'n' back; w / sw / nw are the right-facing
ones mirrored. 's' and 'n' are ns_wolves S_FRAMES / N_FRAMES (owner: "look really good"), the only change: the front
mouth is closed in the walk (the red mouth pixel and the white tooth below the nose become fur), as every walk now is.
Walk loop [stand, A, stand, B], 170 ms a beat; A = near fore + far hind lifted, B = the other pair.
Bites (e, s, n): wind (coil, mouth closed), smear (lunge, jaws wide open), hit (jaws clamped, fangs interlocking),
rec (settling, mouth closed). Paws stay planted; the head and shoulders go forward, the body never moves backwards.

python3 tools/dir_wolf3.py      -> previews in /tmp/wp/wolf3/ (turntable, compass, loop, bites per mob)
import dir_wolf3 as D; D.VIEWS['wolf']['se']['walk'] / D.BITES['oldscar']['e']['smear'] -> rows with the outline."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ns_wolves as W

MOBS = ('wolf', 'oldscar')

def _w(rows):
    w = len(rows[0])
    for r in rows: assert len(r) == w, (r, len(r), w)
    return list(rows)

def compose(WD, H, body, head=None, legs=(), lift=(), tail=None, extra=None, paw3=False):
    """Build one fill grid. body: rows (padded to WD x H); tail = (x, y, rows) painted only on empty pixels; legs =
    [(name, x0, colours, top, foot)] painted back to front (colours 'aD' = near 2 px, 'D' = far 1 px); a leg named in
    lift ends 1 row higher with its lower 2 rows one column forward (far legs only fill empty pixels: behind); head = (x, y, rows) painted on top; extra =
    {(x, y): letter} last (marks)."""
    g = [list(r.ljust(WD, '.')) for r in body] + [['.'] * WD for _ in range(H - len(body))]
    if tail:
        tx, ty, tr = tail
        for y, row in enumerate(tr):
            for x, c in enumerate(row):
                if c != '.' and g[ty + y][tx + x] == '.': g[ty + y][tx + x] = c
    for name, x0, cs, top, foot in legs:
        up = name in lift
        f = foot - (1 if up else 0)
        for y in range(top, f + 1):
            dx = 1 if (up and y >= f - 1) else 0
            for i, c in enumerate(cs):
                if y == f: c = 'a' if len(cs) == 2 else 'd'
                if len(cs) == 1 and g[y][x0 + i + dx] != '.': continue   # a far leg stays behind the body
                g[y][x0 + i + dx] = c
            if paw3 and len(cs) == 2 and y == f and x0 + 2 + dx < WD:   # heavier near paw: a toe in front
                g[y][x0 + 2 + dx] = 'd'
    if head:
        hx, hy, hr = head
        for y, row in enumerate(hr):
            for x, c in enumerate(row):
                if c != '.': g[hy + y][hx + x] = c
    for (x, y), c in (extra or {}).items(): g[y][x] = c
    return [''.join(r) for r in g]

def tidy(rows):
    """Round 3 (diagonals): after ns_wolves.outline(), a black outline pixel boxed in by fill on 3 or 4 sides (a notch
    between a leg and the belly, a pinhole) becomes dark fur 'D', so the silhouette is one shape, not fragments."""
    g0 = [list(r) for r in rows]; g = [r[:] for r in g0]
    H, Wd = len(g), len(g[0])
    for y in range(H):   # one pass, judged on the untouched grid (so it never creeps down a gap between legs)
        for x in range(Wd):
            if g0[y][x] != 'k': continue
            n = sum(1 for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))
                    if 0 <= x + dx < Wd and 0 <= y + dy < H and g0[y + dy][x + dx] not in '.k')
            if n >= 3: g[y][x] = 'D'
    return [''.join(r) for r in g]

# =====================================================================================================================
# SIDE ('e', facing right): fill 27 x 15. We see his RIGHT flank (blight patch). Hind legs under the rump (cols 6-9),
# fore legs under the chest (15-18), far legs one 'D' column behind the near pair. Head carried a row above the back.
# =====================================================================================================================
E_BODY = _w([   # round 3: one row deeper (chest and waist) by raising the back a row; legs and feet unchanged
    "...........................",
    "...........................",
    "...........A.A.A...........",   # hackles over the withers
    ".......AAAAAAAAAAAAA.......",   # the back, lit
    "......AAaaaaaaaaaaaaa......",
    ".....aAaaaaaabBbaaaaa......",   # blight patch behind the shoulder
    ".....daaaaaadbbaaaaaa......",
    ".....daaaaaaaaaaaaaaa......",   # the new row: deeper chest and waist
    "......daad.....daaaad......",   # thigh | tucked waist | deep chest
    "......ddd......ddaaa.......",
])
E_HEAD_CLOSED = _w([   # round 3d (owner, Dec 11): a longer, bigger, more defined side face (matches the bite heads'
    # 13-px length and Greyfang's vibe): longer lit muzzle, brow shadow before the eye, a lip line, deeper jaw.
    ".....dA......",   # ear tips (far ear dark behind the near one)
    "....dAAa.....",
    "....dAdA.....",   # near ear, dark inside
    "...dAAAAAA...",   # skull and forehead
    "..daAAdeAAAA.",   # brow shadow, eye, the long lit top of the muzzle
    ".daaaaaaaaaaN",   # muzzle, black nose at the tip
    ".ddaaaakkkkN.",   # lip line running back from the nose (mouth closed)
    "..ddaaddddd..",   # jaw, a row deeper
    "...ddd.......",   # throat
])
E_HX, E_HY = 16, 0
E_TAILS = {   # round 3, anchored at (0, 0). The root, (4,4) (5,4) 'a' over (4,5) 'd' against the rump, is the same in
    # every frame; only the middle and the tip move: up (tip at row 1, above the back at row 3), level, down.
    -1: ["......", "Dd....", ".da...", "..daA.", "...daa", "....d."],
    0: ["......", "......", "......", "...aA.", ".aaaaa", "Ddddd."],
    1: ["......", "......", "......", "......", "....aa", "...ad.", "..ad..", "..ad..", ".ad...", ".D...."],
}
E_LEGS = [('fh', 6, 'D', 10, 14), ('ff', 15, 'D', 10, 14), ('nh', 8, 'aD', 10, 14), ('nf', 17, 'aD', 10, 14)]

def side(lift=(), tail=0, head=None, extra=None):
    return compose(29, 15, E_BODY, (E_HX, E_HY, head or E_HEAD_CLOSED), E_LEGS, lift, (0, 0, E_TAILS[tail]), extra)

# =====================================================================================================================
# DOWN-RIGHT ('se'): fill 24 x 15. The side view turned toward us: rump up-left (further away, higher), chest and head
# down-right (nearer). His right flank faces down-left toward us (blight there), the spine is the upper-right edge.
# Feet: near fore lowest (row 14), far fore 13, near hind 12, far hind 11 (round 1's legs, the owner's favourite).
# Head: halfway between the side head and the front head: both eyes, the long muzzle pointing down-right to the nose.
# =====================================================================================================================
SE_BODY = _w([   # round 2b (main chat): the back is one low smooth curve, no points, so the head is the only head
    "........................",
    "........................",
    "........................",
    "........................",
    ".......AAAAAA...........",   # shoulders, 2 rows under the skull: a neck dip between them and the head
    ".....AAAaaaaAA..........",   # the back sloping down and away
    "....aAaaBbaaaaA.........",   # rounded rump | blight on the flank facing us
    "....daabbaaaaaaa........",
    ".....ddaaaaaaaaa........",
    "......dd..ddaaaaa.......",   # thigh | waist | chest
    "............daaaa.......",
    "............ddaad.......",
])
SE_HEAD_CLOSED = _w([   # round 3b (owner, Dec 11: "slim out" the face, keep the profile): 2 columns out of the middle
    "..A........",   # near ear (his right, our left): a row taller than the far one
    ".dAa.A.....",
    ".dDadAa....",   # near ear dark inside; far ear behind
    ".aAAAAAa...",   # brow
    "dAdeAedA...",   # both eyes, one pixel apart, dark sockets on the outer sides
    "dAAAAAa....",   # the skull ends here: the step (the stop) in the outline above the muzzle, kept
    ".dAAAaAAa..",   # near cheek light | the muzzle comes out below the far eye...
    "..dAAAaAAAa",
    "...dAddaaNN",   # ...and points down-right to a 2 px black nose
    "....d..ddd.",   # chin under the near cheek, closed jaw under the muzzle
])
SE_HX, SE_HY = 11, 0
# Tails, painted on empty pixels, anchored at (0, 2): the root (3,6) 'a' over (3,7) 'd' against the rump is the same
# pixel in every frame; only the middle and the tip move. Up beat: tip at row 2, well above the rump line (row 5).
SE_TAILS = {
    -1: ["Da..", "dda.", ".daA", "..da", "...a", "...d", "....", "....", "...."],
    0: ["....", "....", "....", "....", "..aa", ".aad", "Dd..", "....", "...."],
    1: ["....", "....", "....", "....", "...a", "..ad", ".ad.", ".d..", "D..."],
}
# Round 3 legs: hind legs a row longer (feet 13 / 12), the far fore a column nearer, near paws with a dark toe in
# front (heavier); tidy() fills the black notches where a leg meets the belly.
SE_LEGS = [('fh', 9, 'D', 7, 12), ('nh', 6, 'aD', 8, 13), ('ff', 16, 'D', 9, 13), ('nf', 13, 'aD', 10, 14)]

def se(lift=(), tail=0, extra=None):
    return compose(24, 15, SE_BODY, (SE_HX, SE_HY, SE_HEAD_CLOSED), SE_LEGS, lift, (0, 2, SE_TAILS[tail]), extra,
                   paw3=True)

# =====================================================================================================================
# UP-RIGHT ('ne'): fill 23 x 15 (round 3: 2 more columns on the left for the tail's up beat). The back view turned: rump nearest (down-left, the two lit tops), the spine running
# up-right to the shoulders and the back of the head (ears like the back view, a sliver of muzzle past the right
# cheek, no face); his right flank faces down-right toward us (blight there). Feet: near hind lowest (14), far hind 13,
# near fore 13, far fore 12. Tail: a brush hanging off the rump's back end, clear of the hind leg, swaying.
# =====================================================================================================================
NE_BODY = _w([
    ".......................",
    ".......................",
    ".......................",
    "............AAAd.......",
    "..........AAAAAAad.....",
    "........AAAAAAaaBbd....",   # blight on the flank facing us
    ".......AAAAaaaaabbd....",
    "......AAAaaaaaaaad.....",
    ".....AAaaaaaaaddd......",
    "....aAaaaaaaad.........",   # rump
    "....daaaaaadd..........",
    ".....dddddd............",
])
NE_HEAD = _w([
    "..A....A...",   # ears: left (far), right (near)
    "..AA..dAA..",
    "..aAAAAAAaa",   # back of the skull, muzzle peeking out right
    "...daAAAAaN",   # nose tip past the cheek
    "....ddAAd..",   # nape
    "....dAAd...",
])
NE_HX, NE_HY = 12, 0
NE_TAILS = {   # anchored at (0, 5); root (3,9) 'a' over (3,10) 'd' at the rump's back end, the same every frame
    -1: ["Da..", "dda.", ".dda", "..da", "...a", "...d", "....", "....", "...."],   # up: tip 4 rows above the rump
    0: ["....", "....", "....", "....", "..aa", ".aad", "ad..", "D...", "...."],
    1: ["....", "....", "....", "....", "...a", "..ad", "..ad", ".ad.", ".D.."],
}
NE_LEGS = [('ff', 17, 'D', 7, 12), ('nf', 14, 'aD', 8, 13), ('fh', 10, 'D', 9, 13), ('nh', 6, 'aD', 10, 14)]

def ne(lift=(), tail=0, extra=None):
    return compose(23, 15, NE_BODY, (NE_HX, NE_HY, NE_HEAD), NE_LEGS, lift, (0, 5, NE_TAILS[tail]), extra, paw3=True)

# =====================================================================================================================
# FRONT ('s') and BACK ('n'): the kept ns_wolves views. Front walk: mouth closed (row 9: the red mouth pixel -> a dark
# chin line; row 10: the white tooth -> fur), so no walk shows red or teeth.
# =====================================================================================================================
S_TOP_CLOSED = W.mark(W.WOLF_S_TOP, {(5, 9): 'd', (5, 10): 'A'})

def front(leg='s', marks=None):
    top = W.mark(S_TOP_CLOSED, marks) if marks else S_TOP_CLOSED
    return top + W.WOLF_S_LEGS[leg]

def back(leg='s', tail=0, marks=None):
    top = W.mark(W.WOLF_N_TOP, marks) if marks else W.WOLF_N_TOP
    return top + W.wolf_n_bottom(leg, tail)

# =====================================================================================================================
# WALKS: [stand, A, stand, B]; the tail moves every beat (side: tip up, mid, down, mid; diagonals: sways).
# =====================================================================================================================
A_LIFT, B_LIFT = ('nf', 'fh'), ('ff', 'nh')

# Old Scar's marks per view (fill x, y): no blight; the milky blind RIGHT eye 'G' with a scar 'S' through it; the
# RIGHT ear's tip gone; a long scar across his right flank.
NO_BLIGHT = {'B': 'a', 'b': 'a'}
OS_MARKS = {
    'e': {(23, 4): 'G', (22, 3): 'S', (24, 5): 'S', (22, 0): '.',                    # eye + scar, notched near ear
          (10, 4): 'S', (11, 5): 'S', (12, 5): 'S', (13, 6): 'S'},                   # flank scar (a row up with the back)
    'se': {(14, 4): 'G', (13, 3): 'S', (15, 5): 'S', (13, 0): '.',                   # his right eye/ear = our left
           (5, 6): 'S', (6, 7): 'S', (7, 7): 'S', (8, 8): 'S'},
    'ne': {(19, 0): '.',                                                             # his right ear = our right
           (12, 6): 'S', (13, 7): 'S', (14, 7): 'S', (15, 8): 'S'},
}

def _os(rows):
    return [''.join(NO_BLIGHT.get(c, c) for c in r) for r in rows]

# Round 4 (owner, Dec 13): his blind eye stays HIS RIGHT eye in every direction. A plain mirror of the right-facing
# pictures would put the milky eye (and the notch and scars) on his left, so facing left he gets his own drawings:
# the same fill marked on the side that is really his right, then mirrored. W: we see his left side (good red eye,
# no scars), only the far ear's tip is gone. SW: his right eye is the FAR eye (our left once mirrored). NW: his right
# ear is the far one. (fill x, y, before the mirror)
OS_MARKS_MIRROR = {
    'w': {(21, 0): '.'},                                                             # far ear = his right ear
    'sw': {(16, 4): 'G', (16, 3): 'S', (17, 5): 'S', (16, 1): '.'},                  # far eye/ear = his right
    'nw': {(14, 0): '.'},                                                            # far ear = his right ear
}

def walk_views(mob):
    os_ = mob == 'oldscar'
    def fin(rows, view):
        out = W.outline(rows if not os_ else W.mark(_os(rows), OS_MARKS[view]))
        return tidy(out) if view in ('se', 'ne') else out
    v = {}
    st = fin(side(), 'e')
    v['e'] = {'stand': st, 'walk': [st, fin(side(A_LIFT, -1), 'e'), st, fin(side(B_LIFT, 1), 'e')]}
    st = fin(se(), 'se')
    v['se'] = {'stand': st, 'walk': [st, fin(se(A_LIFT, -1), 'se'), st, fin(se(B_LIFT, 1), 'se')]}
    st = fin(ne(), 'ne')
    v['ne'] = {'stand': st, 'walk': [fin(ne((), 0), 'ne'), fin(ne(A_LIFT, -1), 'ne'), st, fin(ne(B_LIFT, 1), 'ne')]}
    if os_:   # his own left-facing drawings (see OS_MARKS_MIRROR)
        def finm(rows, view):
            out = W.outline([r[::-1] for r in W.mark(_os(rows), OS_MARKS_MIRROR[view])])
            return tidy(out) if view in ('sw', 'nw') else out
        st = finm(side(), 'w')
        v['w'] = {'stand': st, 'walk': [st, finm(side(A_LIFT, -1), 'w'), st, finm(side(B_LIFT, 1), 'w')]}
        st = finm(se(), 'sw')
        v['sw'] = {'stand': st, 'walk': [st, finm(se(A_LIFT, -1), 'sw'), st, finm(se(B_LIFT, 1), 'sw')]}
        st = finm(ne(), 'nw')
        v['nw'] = {'stand': st, 'walk': [finm(ne((), 0), 'nw'), finm(ne(A_LIFT, -1), 'nw'), st, finm(ne(B_LIFT, 1), 'nw')]}
    fm = W.OS_S_MARKS if os_ else None
    fs = {k: W.outline(front(k, fm)) for k in 'sab'}
    v['s'] = {'stand': fs['s'], 'walk': [fs['s'], fs['a'], fs['s'], fs['b']]}
    bm = W.OS_N_MARKS if os_ else None
    fn = {(l, t): W.outline(back(l, t, bm)) for l, t in (('s', 0), ('s', -1), ('a', 0), ('s', 1), ('b', 0))}
    v['n'] = {'stand': fn[('s', 0)], 'walk': [fn[('s', -1)], fn[('a', 0)], fn[('s', 1)], fn[('b', 0)]]}
    return v

VIEWS = {mob: walk_views(mob) for mob in MOBS}

# =====================================================================================================================
# PREVIEWS (x6, true timings, exact colours): turntable, compass, loop, bites. Only when run as a script.
# =====================================================================================================================
OUT = '/tmp/wp/wolf3'
ORDER = [('e', False), ('se', False), ('s', False), ('se', True), ('e', True), ('ne', True), ('n', False), ('ne', False)]

def _img(w, h):
    from PIL import Image
    return Image.new('RGB', (w, h), W.GROUND)

def turntable(mob, path):
    """The 8 standing frames in a row (E, SE, S, SW, W, NW, N, NE) at x4, and the same row at x1 under it."""
    from PIL import Image
    MIR = {'e': 'w', 'se': 'sw', 'ne': 'nw'}
    fr = [((VIEWS[mob][MIR[d]]['stand'], False) if f and MIR.get(d) in VIEWS[mob] else (VIEWS[mob][d]['stand'], f))
          for d, f in ORDER]
    gap = 6
    Wd = gap + sum(len(r[0]) + gap for r, _ in fr); H = max(len(r) for r, _ in fr) + 5; base = H - 3
    im = _img(Wd, H); x = gap
    for rows, fl in fr:
        w = len(rows[0]); W.shadow(im, x + w // 2, base, max(4, w // 3))
        W.paste(im, rows, W.PALS[mob], x, base - len(rows) + 1, fl); x += w + gap
    big = im.resize((im.width * 4, im.height * 4), Image.NEAREST)
    out = Image.new('RGB', (big.width, big.height + im.height + 6), W.GROUND)
    out.paste(big, (0, 0)); out.paste(im, (gap, big.height + 3)); out.save(path)

def compass(mob, path, scale=6):
    """8 directions walking their 4-beat loops at 170 ms, on a 3 x 3 grid around an empty centre."""
    cells = {'nw': (0, 0), 'n': (1, 0), 'ne': (2, 0), 'w': (0, 1), 'e': (2, 1), 'sw': (0, 2), 's': (1, 2), 'se': (2, 2)}
    src = {'nw': ('ne', True), 'w': ('e', True), 'sw': ('se', True)}
    cw, ch = 36, 22
    frames = []
    for i in range(4):
        im = _img(cw * 3, ch * 3)
        for d, (gx, gy) in cells.items():
            v, fl = (d, False) if d in VIEWS[mob] else src.get(d, (d, False))
            g = VIEWS[mob][v]['walk'][i]; w, h = len(g[0]), len(g)
            cx, base = gx * cw + cw // 2, gy * ch + ch - 3
            W.shadow(im, cx, base, max(4, w // 3)); W.paste(im, g, W.PALS[mob], cx - w // 2, base - h + 1, fl)
        frames.append(im)
    W.save_gif(frames, path, scale, W.BEAT)

def loop(mob, path, scale=6):
    """Walking an oval loop (from tools/dir_wolf_loop.py): side view within 22 degrees of flat, front/back past 68,
    the diagonals between; 50 ms a GIF frame, the walk beat 170 ms."""
    Wd, H, cx, cy = 150, 100, 75, 54
    frames, dt, n = [], 50, 160
    for i in range(n):
        t = 2 * math.pi * i / n
        x, y = cx + 58 * math.cos(t), cy + 30 * math.sin(t)
        dx, dy = -58 * math.sin(t), 30 * math.cos(t)
        a = math.degrees(math.atan2(abs(dy), abs(dx))); beat = (i * dt // W.BEAT) % 4; flip = dx < 0
        if a < 22: v = 'e'
        elif a < 68: v = 'se' if dy > 0 else 'ne'
        else: v, flip = ('s' if dy > 0 else 'n'), False
        if flip and {'e': 'w', 'se': 'sw', 'ne': 'nw'}.get(v) in VIEWS[mob]:
            v, flip = {'e': 'w', 'se': 'sw', 'ne': 'nw'}[v], False
        g = VIEWS[mob][v]['walk'][beat]
        im = _img(Wd, H); w, h = len(g[0]), len(g); X, Y = int(round(x)), int(round(y))
        W.shadow(im, X, Y, max(4, w // 3)); W.paste(im, g, W.PALS[mob], X - w // 2, Y - h + 1, flip)
        frames.append(im)
    W.save_gif(frames, path, scale, dt)

# =====================================================================================================================
# BITES. Side ('e'): fill 31 x 15, the body at the same columns as the side stand (anchor the frames on the left edge,
# as the stand), 2 + 2 spare columns on the right for the head going forward. Paws stay planted; the body never moves
# back. wind: crouched a row (legs 4 rows), head down with the ears pinned flat, mouth CLOSED, tail out level.
# smear: head and neck thrust 2 px forward, jaws wide open (upper fangs, dark red gullet, lower fangs), the near fore
# reaching forward a row off the ground, tail streaming straight back. hit: head 2 px forward and a row down into the
# target, jaws clamped: upper and lower fangs interlocking in a zigzag (no red lips), the near fore braced forward on
# the ground. rec: head 1 px forward, mouth closed, ears back up, the near fore stepping back under him.
# =====================================================================================================================
BW = 31
E_HEAD_PINNED = _w([   # round 3d: the longer side face with the ears laid back
    ".............",
    ".............",
    "...ddAa......",   # ears laid flat back along the skull
    "..dAAAAAA....",
    "..daAAdeAAAA.",
    ".daaaaaaaaaaN",
    ".ddaaaakkkkN.",   # mouth closed
    "..ddaaddddd..",
    "...ddd.......",
])
E_HEAD_OPEN = _w([   # shorter-teeth fix (Dec 13): same outline; each row stays on its own jaw, the red mouth between
    ".............",
    ".............",
    "...ddAa......",
    "..dAAAAAA....",
    "..daAAAeAAAA.",   # upper jaw raised and reaching
    ".daaaaaaaaaaN",
    ".ddakwkwkkwN.",   # upper row from the dark gum: a premolar (5), the canine (7), a small incisor (10)
    "..ddrrrwrrk..",   # the red mouth; only the upper canine's tip (7) hangs into it: 1 row longer than the others
    "...dwrrrrwk..",   # lower row rising, clear of the upper teeth: a premolar (4), the lower canine (9) in front
    "....dddddwd..",   # the dropped lower jaw; the lower canine's root (9): 1 row longer than the premolar
])
E_HEAD_CLAMP = _w([   # shorter-teeth fix (Dec 13): same outline, the rows interlocking; no column over 2 px white
    ".............",
    ".............",
    "...ddAa......",
    "..dAAAAAA....",
    "..daAAAeAAAA.",
    ".daaaaaaaaaaN",
    ".ddakwkwkkwN.",   # upper row down: a premolar (5), the canine (7), a small incisor (10)
    "..ddwkkwkwkk.",   # lower row up in the gaps: a premolar (4), the lower canine (9); the upper canine's tip (7)
    "...ddddddw...",   # the lower canine's root (9) in the lower lip; the upper canine stops above the lip
])
E_TAIL_LEVEL = ["...aaA.", "..aad..", "aad....", "dD.....", ".......", "......."]
E_TAIL_STREAM = ["..aaaA.", "aaadd..", "dD.....", ".......", ".......", "......."]

def _col(x, top, foot): return [(x, y) for y in range(top, foot + 1)]

def side_bite(body_dy, head, hx, hy, legs, tail, marks=None):
    """legs: [(colours, [(x, y) top -> paw])], painted in order; the last point of each is the paw."""
    body = ['.' * 27] * body_dy + E_BODY
    g = [list(r.ljust(BW, '.')) for r in body] + [['.'] * BW for _ in range(15 - len(body))]
    ty, tail = (0, tail) if tail is E_TAILS[0] else (4, tail)   # bite tails ride a row higher with the back
    for y, row in enumerate(tail):
        for x, c in enumerate(row):
            if c != '.' and g[ty + body_dy + y][x] == '.': g[ty + body_dy + y][x] = c
    for cs, pts in legs:
        for j, (x, y) in enumerate(pts):
            for i, c in enumerate(cs):
                g[y][x + i] = ('a' if len(cs) == 2 else 'd') if j == len(pts) - 1 else c
    for y, row in enumerate(head):
        for x, c in enumerate(row):
            if c != '.': g[hy + y][hx + x] = c
    rows = [''.join(r) for r in g]
    if marks is not None:   # Old Scar
        m = {(hx + 7, hy + 4): 'G', (hx + 6, hy + 3): 'S', (hx + 8, hy + 5): 'S'}
        m[(hx + 6, hy) if head is E_HEAD_CLOSED else (hx + 6, hy + 2)] = '.'
        for x, y in ((10, 4), (11, 5), (12, 5), (13, 6)): m[(x, y + body_dy)] = 'S'
        rows = W.mark(_os(rows), m)
    return W.outline(rows)

def side_bites(os_):
    m = {} if os_ else None
    crouch = [('D', _col(6, 11, 14)), ('D', _col(15, 11, 14)), ('aD', _col(8, 11, 14)), ('aD', _col(17, 11, 14))]
    reach = [('D', _col(6, 10, 14)), ('D', _col(15, 10, 14)), ('aD', _col(8, 10, 14)),
             ('aD', [(17, 10), (18, 11), (19, 12), (20, 13)])]                     # straight out, paw off the ground
    brace = [('D', _col(6, 10, 14)), ('D', _col(15, 10, 14)), ('aD', _col(8, 10, 14)),
             ('aD', [(17, 10), (18, 11), (18, 12), (19, 13), (19, 14)])]           # planted forward, braced
    back = [('D', _col(6, 10, 14)), ('D', _col(15, 10, 14)), ('aD', _col(8, 10, 14)),
            ('aD', [(17, 10), (17, 11), (18, 12), (18, 13), (18, 14)])]
    return {
        'wind': side_bite(1, E_HEAD_PINNED, 16, 1, crouch, E_TAIL_LEVEL, m),
        'smear': side_bite(0, E_HEAD_OPEN, 18, 0, reach, E_TAIL_STREAM, m),
        'hit': side_bite(0, E_HEAD_CLAMP, 18, 1, brace, E_TAIL_STREAM, m),
        'rec': side_bite(0, E_HEAD_CLOSED, 17, 0, back, E_TAILS[0], m),
    }

# ---------------------------------------------------------------------------------------------------------------------
# FRONT bite ('s', target below): fill 13 wide (the stand's 11 + a free column each side for braced paws), feet on the
# bottom row. Round 1's motion kept (owner: "looks good"); fixed: no red at rest or in the coil (a black nose and a
# closed chin, as the walk), more fangs in the gape (three above, three below), and the clamp stays as WIDE as the gape
# with the fangs interlocking in a zigzag (not a thin white bar: that read as a small human mouth closing).
# ---------------------------------------------------------------------------------------------------------------------
S_WIND = _w([
    "...dAAAAAd...",   # head dropped between hunched shoulders, ears pinned out to the sides
    ".ddAaaaaaAdd.",
    ".BdaAdAdAadd.",
    ".bdAAAAAAAdd.",
    ".dadeAAAedad.",   # eyes narrowed
    "..dddaAaddd..",
    "...dAaAaAd...",
    "...dkNNNkd...",   # black nose
    "...dAkdkAd...",   # mouth closed
    "...DdaAadD...",
    "...DaD.aDD...",   # front legs bent (a row shorter)
    "...Dad.adD...",
    "....aa.aa....",
])
S_SMEAR = _w([
    "..d.......d..",
    ".dAa.....aAd.",
    ".BAaAAAAAaAd.",
    ".baAAAAAAAad.",
    "dadeAAAAAedad",
    "dd.daAAAad.dd",
    ".dA.kNNNk.Ad.",
    ".dAkwrwrwkAd.",   # three upper fangs
    ".dAkwrrrwkAd.",   # the canines are two rows long
    "..dkrrrrrkd..",
    "..dkwrrrwkd..",
    "..dkwrwrwkd..",   # three lower fangs
    "..DakkkkkaD..",
    "..Da.....aD..",   # front paws braced out
    "..Dad...daD..",
    "..ad.....da..",
    "..aa.....aa..",
])
S_HIT = _w([
    "..d.......d..",
    ".dAa.....aAd.",
    ".BAaAAAAAaAd.",
    ".baAAAAAAAad.",
    ".daAAAAAAAad.",
    "dadeAAAAAedad",
    "dd.daAAAad.dd",
    ".dA.kNNNk.Ad.",
    ".dAkwdddwkAd.",   # teeth fix (Dec 13): a dark upper lip under the nose, the two upper canines at its corners...
    ".dAkwwNwwkAd.",   # ...the two lower canines coming up inside them, crossing (one dark gap in the middle)...
    "..dkkwkwkkd..",   # ...their roots in the dark lower lip: clamped fangs, not a row of white keys
    "..DdaAAAadD..",
    "..Dad...daD..",
    "..ad.....da..",
    "..aa.....aa..",
])
S_REC = _w([
    "...A.....A...",
    "...Aa...aA...",
    "..AdaAAAadA..",
    "..aAAAAAAAa..",
    ".dadeAAAedad.",
    ".dd.daAad.dd.",
    "..BA.aAa.Ad..",
    "..bAkNNNkAd..",
    "...dAkdkAd...",   # mouth closed again
    "...daAAAad...",
    "...DaD.aDD...",
    "...Dad.adD...",
    "...ad...ad...",
    "...aa...aa...",
])
# BACK bite ('n', target above): round 1's frames (no notes from the owner on them): the rump drops and the shoulders
# hunch (wind), the head and neck thrust up past the skull with the tips of the open jaws showing (smear), the jaws
# snapped shut (hit), settling with the tail swinging back (rec).
N_WIND = _w([
    "..dA.....Ad..",
    "..daAaAaAad..",
    "..daAAAAAad..",
    "..daadAdaad..",
    ".ddaAAAAAadd.",
    ".daaAAAAABbd.",
    ".daaaAAAaabd.",
    ".daAAadaAAad.",
    ".dAAAkdkAAAd.",
    ".daaakdkaaad.",
    ".ddd..D..ddd.",
    ".aad.....daa.",
    ".aaa.....aaa.",
])
N_SMEAR = _w([
    ".....aNa.....",
    "....waAaw....",
    "..AdaAAAadA..",
    "...dAAAAAd...",
    "....dAAAd....",
    "...dAAAAAd...",
    "..daAAAAAad..",
    "..daaAAABbd..",
    "..daaAAAaad..",
    "..daAadaAad..",
    "..dAAkdkAAd..",
    "..daakdkaad..",
    "..dd..a..dd..",
    "..ad..d..da..",
    "..aa..D..aa..",
])
N_HIT = _w([
    ".....aNa.....",
    ".....dwd.....",
    "....daAad....",
    "..AdaAAAadA..",
    "...dAAAAAd...",
    "....dAAAd....",
    "...dAAAAAd...",
    "..daAAAAAad..",
    "..daaAAABbd..",
    "..daaAAAaad..",
    "..daAadaAad..",
    "..dAAkdkAAd..",
    "..daakdkaad..",
    "..dd..a..dd..",
    "..ad..d..da..",
    "..aa..D..aa..",
])
N_REC = _w([
    "...a.....a...",
    "...AA...AA...",
    "...aAAAAAa...",
    "....dAAAd....",
    "...dAAAAAd...",
    "..daAAAAAad..",
    "..daaAAABbd..",
    "..daaAAAaad..",
    "..daAadaAad..",
    "..dAAkdkAAd..",
    "..daakdkaad..",
    "..dd..a..dd..",
    "..ad...d.da..",
    "..ad...D.da..",
    "..aa.....aa..",
])
FRONT = {'wind': S_WIND, 'smear': S_SMEAR, 'hit': S_HIT, 'rec': S_REC}
BACK = {'wind': N_WIND, 'smear': N_SMEAR, 'hit': N_HIT, 'rec': N_REC}

# Old Scar on the front / back bites (as round 1): from the front his milky eye and notched ear on our left, the
# shoulder blight back to fur; from behind the notched ear on our right and the flank scar.
def _scar_front(rows, eye, ear):
    x, y = eye
    m = {(x, y): 'G', (x, y - 1): 'S', (x, y + 1): 'S'}
    if ear: m[ear] = '.'
    return [r.replace('B', 'd').replace('b', 'd') for r in W.mark(rows, m)]

def _scar_back(rows, ear, scar):
    m = {p: 'S' for p in scar}
    if ear: m[ear] = '.'
    return [r.replace('B', 'a').replace('b', 'a') for r in W.mark(rows, m)]

OS_FRONT = {'wind': _scar_front(S_WIND, (4, 4), None), 'smear': _scar_front(S_SMEAR, (3, 4), (2, 0)),
            'hit': _scar_front(S_HIT, (3, 5), (2, 0)), 'rec': _scar_front(S_REC, (4, 4), (3, 0))}
OS_BACK = {'wind': _scar_back(N_WIND, (10, 0), [(9, 5), (10, 6), (10, 7)]),
           'smear': _scar_back(N_SMEAR, None, [(9, 6), (10, 7), (10, 8)]),
           'hit': _scar_back(N_HIT, None, [(9, 7), (10, 8), (10, 9)]),
           'rec': _scar_back(N_REC, (9, 0), [(9, 6), (10, 7), (10, 8)])}

BITE_T = [0.16, 0.06, 0.14, 0.11]   # wind, smear, hit, rec (MOB_POSES wolf t)
BITES = {
    'wolf': {'e': side_bites(False), 's': {k: W.outline(v) for k, v in FRONT.items()},
             'n': {k: W.outline(v) for k, v in BACK.items()}},
    'oldscar': {'e': side_bites(True), 's': {k: W.outline(v) for k, v in OS_FRONT.items()},
                'n': {k: W.outline(v) for k, v in OS_BACK.items()}},
}

def bites(mob, path, scale=6):
    """side | front | back, each: stand 0.6 s -> wind -> smear -> hit -> rec, true timings; side frames anchored left
    (as the game anchors them on the body), front/back centred."""
    seq = [('stand', 600)] + list(zip(('wind', 'smear', 'hit', 'rec'), [int(t * 1000) for t in BITE_T]))
    cols = [('e', lambda k: VIEWS[mob]['e']['stand'] if k == 'stand' else BITES[mob]['e'][k]),
            ('s', lambda k: VIEWS[mob]['s']['stand'] if k == 'stand' else BITES[mob]['s'][k]),
            ('n', lambda k: VIEWS[mob]['n']['stand'] if k == 'stand' else BITES[mob]['n'][k])]
    widths = [max(len(c(k)[0]) for k, _ in seq) for _, c in cols]
    hmax = max(len(c(k)) for _, c in cols for k, _ in seq)
    gap = 8; H = hmax + 6; Wd = gap + sum(w + gap for w in widths); base = H - 3
    frames, durs = [], []
    for k, d in seq:
        im = _img(Wd, H); x = gap
        for (v, c), w in zip(cols, widths):
            rows = c(k); fw = len(rows[0])
            W.shadow(im, x + (14 if v == 'e' else w // 2), base, 9 if v == 'e' else 4)
            x0 = x if v == 'e' else x + (w - fw) // 2
            W.paste(im, rows, W.PALS[mob], x0, base - len(rows) + 1)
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
    for mob in MOBS:
        turntable(mob, os.path.join(OUT, 'turntable-%s.png' % mob))
        compass(mob, os.path.join(OUT, 'compass-%s.gif' % mob))
        loop(mob, os.path.join(OUT, 'loop-%s.gif' % mob))
        strip(bites(mob, os.path.join(OUT, 'bites-%s.gif' % mob)), os.path.join(OUT, 'bites-strip-%s.png' % mob))
        print(mob, {v: '%dx%d' % (len(VIEWS[mob][v]['stand'][0]), len(VIEWS[mob][v]['stand'])) for v in VIEWS[mob]},
              {v: {k: '%dx%d' % (len(f[0]), len(f)) for k, f in BITES[mob][v].items()} for v in BITES[mob]})
    print('wrote previews to', OUT)
