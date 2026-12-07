"""Draft (Art 1, wolf pilot round 2, Dec 7): GREYFANG love pass. Every view and every bite from ONE model sheet. Not in
the game. Drawn by hand at real size, pixel by pixel, in the greyfang palette (tools/ns_wolves.py PALS['greyfang']),
fill only; the black outline is added by ns_wolves.outline(). Left-facing views (w, sw, nw) are the right ones mirrored.

  import dir_greyfang2 as G
  G.VIEWS['greyfang']['se']['walk']    -> 4 frames [stand, A, stand, B] (text rows, outline applied)
  G.BITES['greyfang']['s']['wind2']    -> the gape tell from the front
  python3 tools/dir_greyfang2.py      -> previews in /tmp/wp/gf2/

REFERENCES (round 2): pixel wolf packs (LPC wolf, Elthen's / finalbossblues' wolf sheets: 4/8-direction walk + bite),
real wolf anatomy and snarl-drawing notes. Rules taken from them:
  * The head is a WEDGE: skull + a long narrow muzzle (about half the head length), tall triangle ears set back on the
    skull. The jaw hinges far back, under/behind the eye, so an open mouth is a long V: the upper jaw (nose, upper
    canines) stays put or tips up a little and the LOWER jaw drops down from the hinge. Inside is dark (throat) with the
    tongue low; canines are the longest teeth, at the FRONT corners, top and bottom. Lips pull back, no round "O".
  * From the front the muzzle is foreshortened: nose on top, a short lit bridge, and an open mouth reads TALL (lower jaw
    hanging below the nose), not wide; fangs hang from the upper corners and rise from the lower jaw.
  * Deep narrow chest, thin legs, small paws, hind leg with a backward hock, tail hangs low with a brush.
  * Walk: diagonal pairs (near fore + far hind, then the other pair); a lifted paw rises one row and reaches forward;
    the body stays the same size; the tail swings.

MODEL SHEET (fill pixels, before the 1 px outline). One animal, every view:
  * height 19 rows, paws on row 18 (nearest paw), legs 6 rows incl. the 2 px paw (upper 3, lower 2, paw 1)
  * body depth 9 rows (back to belly), lit back 'A', dark saddle 'd' along the spine, mid flank 'a', dark belly 'd'
  * body length: side 21 px (rump to chest) -> diagonals 12 px (length trimmed only) -> front/back 0
  * head: 14 px long in the side view (ear base to nose), skull 6 rows deep, muzzle 8 px long and 3 rows deep
    (top lit 'A', side 'a', lip line 'd'), black nose 'N' at the tip; diagonal muzzle 5 px; front muzzle 3 px wide
  * eyes: ice blue 'm' in a dark mask 'd' (front: both; side: one; diagonal: both, the far one by the muzzle)
  * ears: 2 wide x 3 tall, dark inside 'd'
  * ruff: pale 'w'/'A' band 5 px wide framing the face, from the ears to the chest
  * tail: 3 px wide at the root -> 1 px light tip 'w', 7 rows, hangs low; sways 1 px in the walk
  * arrows: two broken shafts 's' with pale fletching 'f' standing out of his RIGHT side (seen: side, se, ne; our left
    in the front view, our right in the back view); pink scar 'S' slanting across the right flank
  * mouth CLOSED in every walk: black nose, a dark lip line, no red, no teeth
"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ns_wolves as W

MOB = 'greyfang'
PAL = W.PALS[MOB]
H = 19          # fill rows, paws on row 18

def row(w, *segs):
    """A fill row of width w from (column, text) pieces; '.' in a piece leaves what's there."""
    r = ['.'] * w
    for x, s in segs:
        for i, c in enumerate(s):
            if c != '.': r[x + i] = c
    return ''.join(r)

def grid(rows, w):
    out = []
    for r in rows:
        assert len(r) == w, (r, len(r), w)
        out.append(r)
    return out

def put_legs(top, legs, lifted=(), back=(), drop=0, h=H, reach=()):
    """Paint legs under (and over the bottom of) a top block.
    legs: list of (name, x, top_row, foot_row, colours, fwd, bend, wide) drawn in order (far legs first).
      colours = (lit column, shade column, paw); fwd = +1/-1 the way he faces (a lifted paw reaches that way);
      bend = per-row x offsets from the top row down (the hind hock); wide = 1 or 2 columns.
    lifted: names whose paw is up one row and forward one column (lower half). back: planted legs pushing back
    (lower half one column behind). drop: shift the whole top block down (crouch)."""
    Wd = len(top[0])
    g = [['.'] * Wd for _ in range(h)]
    for y, r in enumerate(top):
        if 0 <= y + drop < h:
            for x, c in enumerate(r):
                if c != '.': g[y + drop][x] = c
    for name, x0, t, f, (lit, sh, paw), fwd, bend, wide in legs:
        t += drop
        up = name in lifted
        foot = f - (1 if up else 0)
        n = foot - t
        for i, y in enumerate(range(t, foot + 1)):
            dx = bend[min(i, len(bend) - 1)] if bend else 0
            if i > n // 2:
                if up: dx += fwd
                elif name in back: dx -= fwd
                elif name in reach: dx += fwd
            for j in range(wide):
                x = x0 + dx + j
                c = paw if y == foot else (lit if j == 0 else sh)
                if 0 <= x < Wd and (g[y][x] == '.' or y > t + 1): g[y][x] = c
    return [''.join(r) for r in g]

def overlay(rows, pts):
    g = [list(r) for r in rows]
    for (x, y), c in pts.items():
        if 0 <= y < len(g) and 0 <= x < len(g[0]): g[y][x] = c
    return [''.join(r) for r in g]

# =====================================================================================================================
# SIDE (east, facing right). Fill 39 x 19. His RIGHT flank: two arrows, the scar.
# =====================================================================================================================
SW_ = 39
# Built on the live side view's silhouette (js/data/sprites.js WOLF_SPR.greyfang: the owner knows it), with the mouth
# closed, the dark mask round the eye (as the front view), a lit skull, and new legs and tail.
SIDE_TOP = grid([
    row(SW_, (26, 'A'), (29, 'A')),                                                            # 0 ear tips
    row(SW_, (9, 'f'), (15, 'f'), (26, 'Ad'), (29, 'Ad')),                                     # 1 fletching | ears
    row(SW_, (9, 's'), (15, 's'), (25, 'AAdAAdA')),                                            # 2 shafts | ears dark inside
    row(SW_, (10, 's'), (12, 'A'), (15, 's'), (17, 'A'), (19, 'A'), (21, 'A'), (23, 'wAAAAAAAAA')),  # 3 back tufts | skull
    row(SW_, (8, 'AAsAAAAsAAAAAAAAAw'), (26, 'AAAdmdAAAA')),                                   # 4 back | eye in the mask
    row(SW_, (6, 'AAddddddddddddd'), (21, 'AwAAAAaddda'), (32, 'AAAAAA'), (38, 'N')),          # 5 saddle | muzzle, nose
    row(SW_, (5, 'Aadddddddddddddd'), (21, 'wAAAAAadaa'), (31, 'addddddd')),                   # 6 lip line: closed
    row(SW_, (4, 'Aaaaddddddddddda'), (20, 'wAAAAAAaaa'), (30, 'aaaaaa')),                     # 7 | lower jaw
    row(SW_, (3, 'Aaaaa'), (8, 'Saaaaaaaaaa'), (19, 'wAAAAAAAad'), (29, 'd')),                 # 8 scar | throat
    row(SW_, (3, 'Aaaaaa'), (9, 'Saaaaaaaaa'), (19, 'wAAAAAAdd')),                             # 9
    row(SW_, (3, 'Aaaaaaa'), (10, 'Saaaaaaa'), (18, 'wAAAAAAdd')),                             # 10 chest ruff
    row(SW_, (3, 'Aaddaaaaaaaaaaa'), (18, 'wAAAAAAd')),                                        # 11
    row(SW_, (3, 'Aad'), (7, 'dddddddddd'), (17, 'w'), (19, 'A'), (21, 'A'), (23, 'A')),         # 12 belly, fur tufts
    row(SW_, (4, 'd'), (6, 'd'), (8, 'd'), (10, 'd'), (12, 'd'), (14, 'ddd'), (18, 'd')),         # 13 belly fringe
], SW_)
# the tail: a pale brush hanging off the rump, its lower half swinging up/down a row (sway -1 / +1)
SIDE_TAIL = [(3, 6, 'a'), (2, 7, 'a'), (1, 8, 'a'), (2, 8, 'd'), (0, 9, 'a'), (1, 9, 'd'), (2, 9, 'D'),
             (0, 10, 'a'), (1, 10, 'd'), (2, 10, 'D'), (0, 11, 'a'), (1, 11, 'd'), (2, 11, 'D'), (0, 12, 'd'), (1, 12, 'D'),
             (0, 13, 'd'), (1, 13, 'D'), (0, 14, 'D')]   # coloured as the back view's tail: lit edge, dark brush
def side_tail(rows, sway):
    pts = {}
    for x, y, c in SIDE_TAIL:
        if y >= 10: y += sway
        if y <= 9 + sway and y >= 10: continue
        if 0 <= y < len(rows) and rows[y][x] == '.': pts[(x, y)] = c
    return overlay(rows, pts)

HOCK = [0, 0, -1, -1, -1]
SIDE_LEGS = [  # name, x, top row, foot row, colours, fwd, bend, wide  (far legs first: darker, drawn behind)
    ('fh', 11, 14, 18, ('D', 'D', 'D'), 1, HOCK, 2),
    ('ff', 23, 14, 18, ('D', 'D', 'D'), 1, None, 2),
    ('nh', 7, 14, 18, ('a', 'd', 'a'), 1, HOCK, 2),
    ('nf', 19, 14, 18, ('a', 'd', 'a'), 1, None, 2),
]

def side_frame(lifted=(), back=(), sway=0, top=None, drop=0):
    g = put_legs(top or SIDE_TOP, SIDE_LEGS, lifted, back, drop)
    return side_tail(g, sway)

# =====================================================================================================================
# SE (walking down-right, toward the camera). Fill 31 x 19. The side body trimmed in LENGTH only (21 -> 12 px), the same
# depth, legs and head size; the head between the side head and the front head: both ears, both ice-blue eyes in the
# mask (the far one past the muzzle ridge), the muzzle 5 px angled down-right to the nose, mouth closed; the ruff;
# his right flank toward us with the two arrows and the scar; rump up-left, the tail hanging behind it.
# Legs (the approved diagonal legs): near fore lowest, far fore a row up and right, near hind higher, far hind highest.
# =====================================================================================================================
EW = 31
def erow(*segs, w=EW, off=2): return row(w, *[(x + off, t) for x, t in segs])
SE_BODY = grid([
    erow((8, 'f'), (12, 'f')),                                                             # 0 fletching
    erow((8, 's'), (12, 's')),                                                             # 1 shafts
    erow((8, 's'), (12, 's')),                                                             # 2
    erow((2, 'AAAAAA'), (8, 's'), (9, 'AAA'), (12, 's'), (13, 'AAw')),                     # 3 back
    erow((1, 'AAddddddddddddw')),                                                          # 4 saddle
    erow((0, 'Aadddddddddddw')),                                                           # 5
    erow((0, 'Aaaaa'), (5, 'S'), (6, 'aaaaaaw')),                                          # 6 scar
    erow((0, 'Aaaaaa'), (6, 'S'), (7, 'aaaaaw')),                                          # 7
    erow((0, 'aaaaaaa'), (7, 'S'), (8, 'aaaaw')),                                          # 8
    erow((0, 'daaaaaaaaaaaw')),                                                            # 9
    erow((1, 'ddaaaaaaaaaw')),                                                             # 10
    erow((2, 'dddddddaaaw')),                                                              # 11 belly
    erow((3, 'd'), (5, 'd'), (7, 'dddd'), (11, 'd')),                                      # 12 belly fringe
    erow(),                                                                                # 13
], EW)
# the head: the front head turned 45 degrees: near eye full, far eye by the muzzle ridge, the muzzle running
# down-right to the black nose, its underside a dark lip line (closed), the chin; the pale ruff round it all
SE_HEAD = [
    ".......A....A......",   # 0 ear tips
    ".......Aa..aA......",   # 1
    "......AdaAAadA.....",   # 2 ears dark inside
    "....wwAAAAAAAA.....",   # 3 skull
    "...wwAdkmAAmkA.....",   # 4 eyes in the dark mask, the far one tucked by the muzzle ridge
    "...wAAaddAAAAa.....",   # 5 muzzle root
    "..wAAaaad.aAAAa....",   # 6 muzzle running down-right (the gap: its own outline)
    "..wAAAaadaaaAAAa...",   # 7
    "..wAAAAaddaaaaaAN..",   # 8 black nose at the tip
    "..wAAAAAaddddddd...",   # 9 lip line: closed
    "..wwAAAAAddaaaa....",   # 10 chin
    "...wAAAAAAww.......",   # 11 ruff, chest
    "...wAAAAAAAd.......",   # 12
    "....dAAAAAd........",   # 13
]
SE_TOP = overlay(SE_BODY, {(x + 12, y + 0): c for y, r in enumerate(SE_HEAD) for x, c in enumerate(r) if c != '.'})
SE_TAIL = [(1, 5, 'd'), (1, 6, 'D'), (0, 7, 'aD'), (0, 8, 'aD'), (0, 9, 'aD'), (0, 10, 'dD'), (0, 11, 'dD'), (0, 12, 'D')]
def se_tail(rows, sway):
    pts = {}
    for x, y, t in SE_TAIL:
        if y >= 9: x += sway
        for i, c in enumerate(t):
            if 0 <= x + i < EW and rows[y][x + i] == '.': pts[(x + i, y)] = c
    return overlay(rows, pts)
SE_LEGS = [
    ('fh', 11, 11, 15, ('D', 'D', 'D'), 1, None, 2),
    ('ff', 21, 13, 17, ('D', 'D', 'D'), 1, None, 2),
    ('nh', 7, 12, 16, ('a', 'd', 'a'), 1, None, 2),
    ('nf', 17, 14, 18, ('a', 'd', 'a'), 1, None, 2),
]
def se_frame(lifted=(), back=(), sway=0, top=None, drop=0):
    return se_tail(put_legs(top or SE_TOP, SE_LEGS, lifted, back, drop), sway)

# =====================================================================================================================
# NE (walking up-right, away). Fill 31 x 19. Back of the head and both ears upper-right, a sliver of muzzle and the nose
# past the near cheek, the dark nape and the ruff round the neck; the saddle down the spine to the rump nearest us
# (lower-left, lit top); his right flank under the spine with the arrows and the scar; the tail hanging between the
# hind legs, swinging. Legs: near hind lowest, far hind a row up and left, near fore higher, far fore highest.
# =====================================================================================================================
NE_TOP = grid([
    row(EW, (20, 'A'), (25, 'A')),                                                         # 0 ear tips
    row(EW, (20, 'AA'), (24, 'AA')),                                                       # 1
    row(EW, (19, 'aAAAAAAa')),                                                             # 2 back of the head
    row(EW, (11, 'f'), (14, 'f'), (18, 'wAAAAAAAAA')),                                     # 3 fletching
    row(EW, (11, 's'), (14, 's'), (17, 'wAAaddddaAAaN')),                                  # 4 shafts | nape, nose tip
    row(EW, (12, 's'), (15, 's'), (16, 'wAAdDDDDdaAw')),                                   # 5 ruff
    row(EW, (8, 'AAAA'), (12, 's'), (13, 'AA'), (15, 's'), (16, 'wAadDDDdaAw')),           # 6 shoulders
    row(EW, (6, 'AAAAAddddddDDDDDDdaAw')),                                                 # 7 saddle down the spine
    row(EW, (4, 'AAAAdddDDDDDDDDDDdaaAw')),                                                # 8
    row(EW, (3, 'AAAdDDDDDDDDDDddaaAd')),                                                  # 9
    row(EW, (2, 'AAadDDDDDdddaaaaad')),                                                    # 10 right flank
    row(EW, (2, 'AaaaaaaSaaaaaadd')),                                                      # 11 scar
    row(EW, (2, 'AaaaaaaaSaaadd')),                                                        # 12
    row(EW, (2, 'adaaaaddddd')),                                                           # 13 rump nearest us, thighs
], EW)
# the tail, as in the back view: it hangs over the rump's back face with its own black edge, then down between the
# hind legs, the lower half swinging a column left/right
NE_TAIL = [(4, 10, 'kAk'), (4, 11, 'kaDk'), (4, 12, 'kaDk'), (4, 13, 'kaDk'), (5, 14, 'aD'), (5, 15, 'aD'), (5, 16, 'dD'),
           (5, 17, 'D')]
def ne_tail(rows, sway):
    pts = {}
    for x, y, t in NE_TAIL:
        if y >= 15: x += sway
        for i, c in enumerate(t): pts[(x + i, y)] = c
    return overlay(rows, pts)
NE_LEGS = [
    ('fh', 2, 13, 17, ('D', 'D', 'D'), 1, None, 2),
    ('ff', 14, 11, 15, ('D', 'D', 'D'), 1, None, 2),
    ('nf', 17, 12, 16, ('a', 'd', 'a'), 1, None, 2),
]
NE_NEAR_HIND = [('nh', 8, 14, 18, ('a', 'd', 'a'), 1, None, 2)]
def ne_frame(lifted=(), back=(), sway=0, top=None, drop=0):
    g = put_legs(top or NE_TOP, NE_LEGS, lifted, back, drop)
    g = ne_tail(g, sway)                                   # the tail hangs in front of the far hind ...
    g2 = put_legs(['.' * EW] * len(g), NE_NEAR_HIND, lifted, back, drop)
    return overlay(g, {(x, y): c for y, r in enumerate(g2) for x, c in enumerate(r) if c != '.'})   # ... behind the near one

# =====================================================================================================================
# FRONT / BACK: the kept walks (ns_wolves GF_S_*/GF_N_*). Front: the mouth is now CLOSED (the old wrw / r teeth showed
# red while walking): a dark lip line under the nose and a pale chin.
# =====================================================================================================================
S_TOP = list(W.GF_S_TOP)
S_TOP[10] = ".wAaAaaddaddaaAaAw."
S_TOP[11] = "..wAaAaadwdaaAaAw.."
def s_frame(leg='s'):
    return S_TOP + W.GF_S_LEGS[leg]
def n_frame(leg='s', tail=0):
    return W.GF_N_TOP + W.gf_n_bottom(leg, tail)

# =====================================================================================================================
# Assemble the walks: [stand, A, stand, B]. A = near fore + far hind up, B = the other pair. Tail out of phase.
# =====================================================================================================================
def walks():
    v = {}
    o = W.outline
    v['e'] = {'stand': o(side_frame()),
              'walk': [o(side_frame(sway=0)), o(side_frame(('nf', 'fh'), ('ff', 'nh'), sway=-1)),
                       o(side_frame(sway=0)), o(side_frame(('ff', 'nh'), ('nf', 'fh'), sway=1))]}
    v['se'] = {'stand': o(se_frame()),
               'walk': [o(se_frame(sway=-1)), o(se_frame(('nf', 'fh'))), o(se_frame(sway=1)), o(se_frame(('ff', 'nh')))]}
    v['ne'] = {'stand': o(ne_frame()),
               'walk': [o(ne_frame(sway=-1)), o(ne_frame(('nf', 'fh'))), o(ne_frame(sway=1)), o(ne_frame(('ff', 'nh')))]}
    v['s'] = {'stand': o(s_frame()), 'walk': [o(s_frame('s')), o(s_frame('a')), o(s_frame('s')), o(s_frame('b'))]}
    v['n'] = {'stand': o(n_frame()), 'walk': [o(n_frame('s', -1)), o(n_frame('a', 0)), o(n_frame('s', 1)), o(n_frame('b', 0))]}
    return v

VIEWS = {MOB: walks()}
BITES = {MOB: {}}

# =====================================================================================================================
# BITES. The approved behaviour: legs stay down in every frame (no rear-up, the body never shifts back); he coils low
# (wind), his jaws gape wide as the tell (wind2), lunges (smear) and clamps on the target's face, held (hit), settles
# (rec). A wolf's jaw: the long muzzle hinges far back under the eye; the upper jaw (nose, upper fangs) stays put or
# tips up, the LOWER jaw drops; dark throat, the tongue low, fangs top and bottom; never a round or flat lips shape.
# =====================================================================================================================
BW = 42          # side bite frames: 3 columns of room in front for the lunge
def _widen(rows, w): return [r + '.' * (w - len(r)) for r in rows]

# ---- side heads: column 0 = x 25 of the side view, row 0 = row 0 ----
HEAD_CLOSED = [
    ".A..A...........",
    ".Ad.Ad..........",
    "AAdAAdA.........",
    "..AAAAAA........",
    "..AAdmdAAAA.....",
    "..adddaAAAAAAN..",
    "..adaaaddddddd..",
    "..aaaaaaaaa.....",
    "..add...........",
]
HEAD_LOW = [       # coiled: head low, mouth shut, a snarl wrinkle on the muzzle
    ".A..A...........",
    ".Ad.Ad..........",
    "AAdAAdA.........",
    "..AAAAAA........",
    "..AAdmdAAdA.....",
    "..adddaAAAAAAN..",
    "..adaaaddddddd..",
    "..aaaaaaaaa.....",
    "..add...........",
]
HEAD_GAPE = [      # the tell: the upper jaw (nose, upper fangs) tips up a little, the lower jaw drops from the hinge
    ".A..A...........",   # under the eye: a V open to the front, dark throat and tongue at the hinge, fangs at both tips
    ".Ad.Ad..........",
    "AAdAAdA.........",
    "..AAAAAAAA......",
    "..AAdmdAAAAAA...",
    "..adddaaaaaaaAN.",
    "..adaNNaaawaaw..",
    "..aaNNrr.....w..",
    "..aaaNrrr.w.....",
    "..aaaaarrrw.....",
    "...aaaaaaaa.....",
    "....dddddd......",
]
HEAD_WIDE = [      # the lunge: the upper jaw tipped up further, the lower jaw dropped further, the head stretched out
    "................",
    "Ad.Ad...........",
    "AAdAAdA.........",
    "..AAAAAAAAAAN...",
    "..AAdmdaaaaaaN..",
    "..adddaNNawaw...",
    "..adaNNN....w...",
    "..aaNNrr........",
    "..aaaNrrr..w....",
    "..aaaaarrrrw....",
    "...aaaaaaaaa....",
    "....ddddddd.....",
]
HEAD_CLAMP = [     # clamped shut on the face: lips pulled back, the upper fang down over the lower jaw, the lower fang
    "................",   # up over the upper lip, small teeth between, snarl wrinkles on the muzzle; held
    "Ad.Ad...........",
    "AAdAAdA.........",
    "..AAAAAAA.......",
    "..AAdmdAdAdAA...",
    "..adddaAAAAwAAAN",
    "..adaadwwdwdddwN",
    "..aaaaaaaaaaaaw.",
    "..aadaaaaaaaa...",
    "..add...........",
]

def side_bite(head, hx=0, hy=0, drop=0, back=(), reach=(), sway=0):
    body = [list(r) for r in _widen(SIDE_TOP, BW)]
    for y in range(len(body)):
        for x in range(BW):
            if x >= 27 and y <= 11 and body[y][x] != '.' and not (x <= 30 and y >= 8): body[y][x] = '.'
            if 25 <= x <= 26 and y <= 2: body[y][x] = '.'
    top = [''.join(r) for r in body]
    legs = [(n, x, t, f, c, fw, b, w) for n, x, t, f, c, fw, b, w in SIDE_LEGS]
    g = put_legs(top, legs, (), back, drop, H, reach)
    g = side_tail(g, sway)
    pts = {}
    for y, r in enumerate(head):
        xs = [x for x, c in enumerate(r) if c != '.']
        if not xs: continue
        if y >= 3:   # the neck stretches to follow the head forward (no hole behind it)
            for k in range(hx): pts[(xs[0] + 25 + k, y + hy + drop)] = r[xs[0]]
        for x in xs: pts[(x + 25 + hx, y + hy + drop)] = r[x]
    return overlay(g, pts)

def side_bites():
    o = W.outline
    return {
        'wind': o(side_bite(HEAD_LOW, 0, 1, drop=1, sway=1)),
        'wind2': o(side_bite(HEAD_GAPE, 0, 1, drop=1, sway=1)),
        'smear': o(side_bite(HEAD_WIDE, 2, 1, drop=1, back=('nh', 'fh'), reach=('nf', 'ff'), sway=-1)),
        'hit': o(side_bite(HEAD_CLAMP, 2, 1, drop=1, back=('nh', 'fh'), reach=('nf', 'ff'), sway=-1)),
        'rec': o(side_bite(HEAD_CLOSED, 1, 0)),
    }
BITES[MOB]['e'] = side_bites()

# ---- front (s): the kept front head; the jaw opens TALL, never wide: nose on top, the upper fangs hanging from the
# upper jaw's corners, the dark throat and tongue, the narrower lower jaw dropped below with its fangs rising ----
def _c(rows, w=19):
    for r in rows: assert len(r) == w, (r, len(r))
    return list(rows)
S_LEG4 = [W.GF_S_LEGS['s'][i] for i in (0, 2, 3, 4)]        # crouched: the legs a row shorter (bent)
S_SPLAY = _c(["....D.aD...aD.D....",                          # the lunge: forelegs braced out to the sides
              "...D.ad.....ad.D...",
              "...D.ad.....ad.D...",
              "...D.aa.....aa.D..."])
S_COIL = ['.' * 19] + S_TOP + S_LEG4                         # 19 rows: the whole front a row lower
def _face(base, rows, at):
    g = list(base)
    for i, r in enumerate(rows):
        g[at + i] = ''.join(c if c != '_' else g[at + i][x] for x, c in enumerate(r))
    return g
S_B_WIND = _face(S_COIL, _c([      # coiled, the ears laid out to the sides
    "...................",
    "....f..............",
    "..f.s.A.........A..",
    "..s.sAAdaAAAAAadAA.",
]), 0)
# the open mouth from the front: the muzzle's black-edged column carries on down past the nose and opens TALL:
#   . N N N .   nose on top (the muzzle foreshortened above it)
#   w N N N w   upper fangs hanging at the corners, the dark mouth between, black edges outside them
#   w N N N w
#   . N r N .   throat, tongue
#   . w r w .   lower fangs rising from the narrower lower jaw
#   . a A a .   the lower jaw, dropped, lit; the chin under it
S_B_WIND2 = _face(S_B_WIND, _c([   # the tell: the gape (rows from the nose down)
    "..AAaad.NNN.daaAA..",
    ".wAaAaa.ada.aaAaAw.",
    "..wAaA.wNNNw.AaAw..",
    "...wAa.wNNNw.aAw...",
    "....aA..NrN..Aa....",
    "....D.aDwrwDD.D....",
    "....D.aDaAaDd.D....",
    "......aD.d.Dd......",
    "......aa...aa......",
]), 10)
S_B_SMEAR = _face(S_COIL[:15] + S_SPLAY, _c([   # the lunge: head thrust down at you, jaws at their widest
    "...................",
    "....f..............",
    "..f.s.A.........A..",
    "..s.sAAdaAAAAAadAA.",
    "..sDDaAAAAAAAAAaDD.",
    "..DDDdaAAAAAAAadDD.",
    "..DDddkeaAAAaekddD.",
    ".aADddd.aAa.dddDAa.",
    ".AaaDdd.ada.ddDaaA.",
    ".wAaaDd.aAa.dDaaAw.",
    "..AAaad.NNN.daaAA..",
    ".wAaAaa.ada.aaAaAw.",
    "..wAaA.wNNNw.AaAw..",
    "...wAa.wNNNw.aAw...",
    "....aA.NNNNN.Aa....",
    "...D.ad.NrN..d.D...",
    "...D.ad.wrw..d.D...",
    "...D.ad.aAa..d.D...",
    "...D.aa..d...a.D...",
]), 0)
S_B_HIT = _face(S_COIL[:15] + S_SPLAY, _c([     # clamped: jaws shut on your face, fangs interlocking, held
    "...................",
    "....f..............",
    "..f.s.A.........A..",
    "..s.sAAdaAAAAAadAA.",
    "..sDDaAAAAAAAAAaDD.",
    "..DDDdaAAAAAAAadDD.",
    "..DDddkeaAAAaekddD.",
    ".aADddd.aAa.dddDAa.",
    ".AaaDdd.ada.ddDaaA.",
    ".wAaaDd.ada.dDaaAw.",
    "..AAaad.NNN.daaAA..",
    ".wAaAaa.ada.aaAaAw.",
    "..wAaA.wNwNw.AaAw..",
    "...wAa.NwNwN.aAw...",
    "....aAa.aAa.aAa....",
    "...D.ad..d...d.D...",
]), 0)
S_B_REC = ['.' * 19] + S_TOP + S_LEG4[:1] + [W.GF_S_LEGS['s'][i] for i in (2, 3, 4)]
S_B_REC = S_B_REC[:19]

# ---- back (n): 22 rows (3 empty on top of the stand) so the head has room to surge up/away ----
NH = 22
def _npad(rows): return ['.' * 19] * (NH - len(rows)) + rows
N_B_WIND = _npad(_c([   # head dipped between the shoulders, ears flat back, the ruff bunched up at both sides
    ".....aA.....Aa.....",
    "...wwAaAAAAAaAww...",
    "..wwAaaAAAAAaaAww..",
]) + W.GF_N_TOP[4:] + W.gf_n_bottom('s', 0))
N_B_WIND2 = _npad(_c([  # the tell from behind: the head sunk lower still, shoulders bunched high past it, jaws open:
    "..w.............w..",   # the ruff bristling past each cheek
    "..wwaA.......Aaww..",
    "..wAwAaAAAAAaAwAw..",
    "..wAaaAAAAAAAaaAw..",
]) + W.GF_N_TOP[5:] + W.gf_n_bottom('s', 0))
N_BOT_STREAM = _c([".daAAadkdDDkdaAAad.",   # the tail streams out behind him (toward us)
                   ".ddaaad.adD.daaadd.",
                   "..dadd..adD..ddad..",
                   "...ad...adD...da...",
                   "...ad...dDD...da...",
                   "...ad...dDD...da...",
                   "...aa....D....aa..."])
N_B_SMEAR = _npad(_c([  # the surge: head and muzzle thrust up past his body, seen from behind: the nose at the far tip,
    ".........N.........",   # the jaws spread open (dark mouth corners either side of the muzzle, a fang in each),
    "........aAa........",   # ears pinned flat
    ".......NaAaN.......",
    "......NwaAawN......",
    ".....aAAAAAAAa.....",
    "....AaaAAAAAaaA....",
    "...wAadDDDDDdaAw...",
    "..wAaaDDDDDDDaaAw..",
]) + W.GF_N_TOP[5:] + N_BOT_STREAM)
N_B_HIT = _npad(_c([    # the snap: the jaws shut tight (fangs close in at the sides, no gap), the head a row lower
    "...................",
    ".........N.........",
    "........aAa........",
    "........aAa........",
    ".....aAAAAAAAa.....",
    "....AaaAAAAAaaA....",
    "...wAadDDDDDdaAw...",
    "..wAaaDDDDDDDaaAw..",
]) + W.GF_N_TOP[5:] + N_BOT_STREAM)
N_B_REC = _npad(W.GF_N_TOP[1:] + W.gf_n_bottom('s', 0))

def _o(d): return {k: W.outline(v) for k, v in d.items()}
BITES[MOB]['s'] = _o({'wind': S_B_WIND, 'wind2': S_B_WIND2, 'smear': S_B_SMEAR, 'hit': S_B_HIT, 'rec': S_B_REC})
BITES[MOB]['n'] = _o({'wind': N_B_WIND, 'wind2': N_B_WIND2, 'smear': N_B_SMEAR, 'hit': N_B_HIT, 'rec': N_B_REC})

# =====================================================================================================================
# Previews (x6, true timings, exact colours): python3 tools/dir_greyfang2.py -> /tmp/wp/gf2/
# =====================================================================================================================
OUT = '/tmp/wp/gf2'
TURN = [('e', False), ('se', False), ('s', False), ('se', True), ('e', True), ('ne', True), ('n', False), ('ne', False)]

def _img(w, h):
    from PIL import Image
    return Image.new('RGB', (w, h), W.GROUND)

def turntable(path):
    """The 8 standing frames in a row, E SE S SW W NW N NE, at x4 with an x1 strip under it."""
    from PIL import Image
    fr = [(VIEWS[MOB][v]['stand'], f) for v, f in TURN]
    gap = 4; h = max(len(g) for g, _ in fr) + 6
    w = sum(len(g[0]) + gap for g, _ in fr) + gap
    im = _img(w, h); x = gap
    for g, f in fr:
        W.shadow(im, x + len(g[0]) // 2, h - 3, len(g[0]) // 3)
        W.paste(im, g, PAL, x, h - 3 - len(g) + 1, f); x += len(g[0]) + gap
    big = im.resize((w * 4, h * 4), Image.NEAREST)
    out = Image.new('RGB', (big.width, big.height + h + 4), W.GROUND)
    out.paste(big, (0, 0)); out.paste(im, (0, big.height + 2))
    out.save(path)

def compass(path, scale=6):
    cells = {'n': (1, 0), 'ne': (2, 0), 'e': (2, 1), 'se': (2, 2), 's': (1, 2), 'sw': (0, 2), 'w': (0, 1), 'nw': (0, 0)}
    src = {'n': ('n', 0), 'ne': ('ne', 0), 'e': ('e', 0), 'se': ('se', 0), 's': ('s', 0), 'sw': ('se', 1),
           'w': ('e', 1), 'nw': ('ne', 1)}
    cw, ch = 46, 26
    frames = []
    for i in range(4):
        im = _img(cw * 3, ch * 3)
        for d, (gx, gy) in cells.items():
            v, f = src[d]; g = VIEWS[MOB][v]['walk'][i]
            cx, base = gx * cw + cw // 2, gy * ch + ch - 3
            W.shadow(im, cx, base, len(g[0]) // 3)
            W.paste(im, g, PAL, cx - len(g[0]) // 2, base - len(g) + 1, f)
        frames.append(im)
    W.save_gif(frames, path, scale, W.BEAT)

def loop(path, scale=5):
    """Walking an oval: the view picked from the heading (side / diagonal / front-back), as tools/dir_wolf_loop.py."""
    Wd, Hh, cx, cy, R = 170, 120, 85, 62, (34, 26)
    frames, dt, n = [], 50, 160
    for i in range(n):
        t = 2 * math.pi * i / n
        x = cx + R[0] * 2 * math.cos(t) * 0.85; y = cy + R[1] * math.sin(t) * 1.3
        dx, dy = -math.sin(t) * R[0], math.cos(t) * R[1]
        a = math.degrees(math.atan2(abs(dy), abs(dx))); beat = (i * dt // W.BEAT) % 4; flip = dx < 0
        if a < 25: v = 'e'
        elif a < 65: v = 'se' if dy > 0 else 'ne'
        else: v = 's' if dy > 0 else 'n'; flip = False
        g = VIEWS[MOB][v]['walk'][beat]
        im = _img(Wd, Hh); X, Y = int(round(x)), int(round(y))
        W.shadow(im, X, Y, len(g[0]) // 3); W.paste(im, g, PAL, X - len(g[0]) // 2, Y - len(g) + 1, flip)
        frames.append(im)
    W.save_gif(frames, path, scale, dt)

def bites(path, scale=6):
    """Side | front | back biting together: stand 0.6 s, wind, wind2 (the gape tell), smear, hit (held), rec."""
    seq = [('stand', 600), ('wind', 150), ('wind2', 150), ('smear', 80), ('hit', 180), ('rec', 140)]
    cols = [('e', 46), ('s', 24), ('n', 24)]
    Hh = 30; base = Hh - 3
    frames, durs = [], []
    for k, ms in seq:
        im = _img(sum(c for _, c in cols) + 8, Hh); x0 = 4
        for v, cw in cols:
            g = VIEWS[MOB][v]['stand'] if k == 'stand' else BITES[MOB][v][k]
            sw = len(VIEWS[MOB][v]['stand'][0])
            left = x0 + (cw - sw) // 2               # anchored like the stand: the side view never slides back
            W.shadow(im, left + sw // 2, base, sw // 3)
            W.paste(im, g, PAL, left, base - len(g) + 1)
            x0 += cw
        frames.append(im); durs.append(ms)
    W.save_gif(frames, path, scale, durs)
    return frames

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    turntable(os.path.join(OUT, 'turntable-greyfang.png'))
    compass(os.path.join(OUT, 'compass-greyfang.gif'))
    loop(os.path.join(OUT, 'loop-greyfang.gif'))
    fr = bites(os.path.join(OUT, 'bites-greyfang.gif'))
    from PIL import Image
    strip = Image.new('RGB', (fr[0].width, fr[0].height * len(fr)))
    for i, f in enumerate(fr): strip.paste(f, (0, i * f.height))
    strip.resize((strip.width * 4, strip.height * 4), Image.NEAREST).save(os.path.join(OUT, 'bites-strip.png'))
    for v in VIEWS[MOB]:
        g = VIEWS[MOB][v]['stand']; print('walk', v, len(g[0]), 'x', len(g))
    for v in BITES[MOB]:
        print('bite', v, {k: '%dx%d' % (len(g[0]), len(g)) for k, g in BITES[MOB][v].items()})
