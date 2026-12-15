"""Draft (Art 1, wolf pilot round 3, Dec 11): GREYFANG, owner's notes on round 2 fixed. Not in the game. Drawn by hand
at real size, pixel by pixel, in the greyfang palette (tools/ns_wolves.py PALS['greyfang']), fill only; the black
outline is added by ns_wolves.outline(). Left-facing views (w, sw, nw) are the right ones mirrored.

  import dir_greyfang3 as G
  G.VIEWS['greyfang']['se']['walk']    -> 4 frames [stand, A, stand, B] (text rows, outline applied)
  G.BITES['greyfang']['e']['smear']    -> side bite, jaws open; keys wind / smear / hit / rec (as the blight wolf)
  G.BITE_T                             -> seconds per bite frame, the blight wolf's [0.16, 0.06, 0.14, 0.11]
  python3 tools/dir_greyfang3.py      -> previews in /tmp/wp/gf3/

ROUND 3 (owner's notes on round 2):
  1. Side face was "a husky mixed with a duck": a long thin 3-row muzzle split by its lip line. New side head: muzzle
     about as long as the skull (6 px incl. the nose vs 8 px of skull), 5 rows deep from the muzzle top to the chin,
     a solid 2x2 black nose, a thick lower jaw under a short lip line that starts under the eye (the hinge), heavy
     cheeks running into the ruff. Body untouched.
  2. NE/NW were longer than SE/SW: the NE spine and head pulled 4 px in, so it spans the same as SE across.
  3. Tails: side and diagonal tails redrawn as three poses (UP, MID, DOWN) that share the same root pixels attached to
     the rump; the walk goes MID, UP, MID, DOWN (a clear up/down arc). The root never moves, only the middle and tip.
     North (back) tail kept as it was.
  4. Bites REBUILT from the blight wolf's approved bites (dir_wolf2 BITES['wolf']): the same 4 frames (wind, smear, hit,
     rec; round 2's extra 'wind2' tell is gone), the same timings (BITE_T), the same poses: wind = crouch a row, ears
     pinned, mouth shut, tail level; smear = head 3 px forward, jaws open as a V from the hinge under the eye (upper jaw
     stays, lower jaw drops; fangs top and bottom, dark throat, tongue), near foreleg reaching out, tail streaming
     back; hit = head forward and a row down, jaws clamped with the fangs interlocking; rec = head back 2, mouth shut,
     the foreleg stepping back. Every leg is painted from inside the chest down (two root rows), so the forelegs stay
     joined to the body in every frame; the tail is drawn from the same root every frame.
  Kept: front (s) and back (n) walks, the body, the legs.
TEETH FIX (Dec 13, owner: clamped teeth read as "piano keys"; references in tools/dir_rend.py): the side clamp shows
  one upper and one lower canine, staggered, the gap dark, the lip line as the closed mouth's; the front clamp a dark
  upper lip under the nose, the two upper canines at its corners and the two lower ones inside them. The side gape
  already showed canines only; the front gape keeps its 3 + 3 fangs. Everything else unchanged.
BUCK-TEETH FIX (Dec 13, owner: "kinda has buck teeth, almost like a rodent looking from the side"): the side gape's and
  clamp's canines moved BACK from the nose tip to under the eye-to-nose middle (as the blight wolf's in dir_wolf3), the
  upper one hanging over the lower lip, the lower one rising behind it; the front of the snout is dark lip, no tooth.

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

REFERENCES (round 3 quick check, Dec 11): searched "pixel wolf side view sprite" (LPC wolf, Elthen's and
finalbossblues' wolf packs, sanctumpixel), "video game wolf bite animation" (LPC wolf, zivatar / pigrider wolf
sheets), and grey wolf head-in-profile photos (worldatlas / PBS gray wolf pages, stock profile portraits). Taken:
  * A real wolf's muzzle in profile is about as long as the skull and DEEP (blunt, boxy), not a tapering beak: the top
    line runs nearly straight from the forehead to a big black nose; the jaw is thick and the cheeks are broad, so
    the head reads heavy. The lip line is short and sits low, ending under the eye.
  * Sprite wolves' bites: 3-4 frames, crouch -> lunge with the head forward and the jaws open (lower jaw drops from
    behind the eye) -> snap shut -> back; the legs stay planted and joined, the tail stays on the rump.
  * Tails swing as one piece from a fixed root: the base pixel stays, the tip travels the most.

MODEL SHEET (fill pixels, before the 1 px outline), unchanged from round 2 except the side head and the tails:
  * height 19 rows, paws on row 18, legs 5 rows from the belly; body depth 9 rows; side body 21 px; diagonals 12 px
  * eyes ice blue 'm'/'e' in a dark mask; ears 2 x 3 dark inside; pale ruff 'w'; dark saddle 'd'/'D' down the spine
  * arrows: two broken shafts 's' with fletching 'f' in his RIGHT side; pink scar 'S' across the right flank
  * mouth CLOSED in every walk
  * side frames have 3 spare columns on the left so the tail can rise up and back (fill 41 wide; bites 45)
"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ns_wolves as W

MOB = 'greyfang'
PAL = W.PALS[MOB]
H = 19          # fill rows, paws on row 18
L = 3           # spare columns left of the rump for the tail (side and diagonals)

def row(w, *segs):
    """A fill row of width w from (column, text) pieces; '.' in a piece leaves what's there."""
    r = ['.'] * w
    for x, s in segs:
        for i, c in enumerate(s):
            if c != '.': r[x + i] = c
    return ''.join(r)

def grid(rows, w):
    for r in rows: assert len(r) == w, (r, len(r), w)
    return list(rows)

def pad(rows, left=L, right=0):
    return ['.' * left + r + '.' * right for r in rows]

def blank(w, h): return [['.'] * w for _ in range(h)]

def paint(g, x0, y0, rows, only_empty=False):
    for y, r in enumerate(rows):
        for x, c in enumerate(r):
            X, Y = x0 + x, y0 + y
            if c != '.' and 0 <= Y < len(g) and 0 <= X < len(g[0]) and (not only_empty or g[Y][X] == '.'):
                g[Y][X] = c

def legs_paint(g, legs, lifted=(), back=(), drop=0, root=2):
    """legs: (name, x, top_row, foot_row, (lit, shade, paw), fwd, bend, wide), far legs first. Each leg also fills
    `root` rows above its top where empty (inside the chest / belly) so it is always joined to the body. A lifted paw
    is one row up with its lower half one column forward; `back` legs push their lower half one column back. Legs
    given as ('pts', [(x, y), ...], (lit, shade, paw)) are painted along those points (last one = the paw)."""
    for lg in legs:
        if lg[0] == 'pts':
            _, pts, (lit, sh, paw) = lg
            x0, y0 = pts[0]
            for k in range(1, root + 1):
                for j, c in enumerate((lit, sh)):
                    if g[y0 + drop - k][x0 + j] == '.': g[y0 + drop - k][x0 + j] = c
            for i, (x, y) in enumerate(pts):
                for j, c in enumerate((lit, sh)):
                    g[y + drop][x + j] = paw if i == len(pts) - 1 else c
            continue
        name, x0, t, f, (lit, sh, paw), fwd, bend, wide = lg
        t += drop
        up = name in lifted
        foot = f - (1 if up else 0)
        n = foot - t
        for k in range(1, root + 1):
            for j in range(wide):
                if g[t - k][x0 + j] == '.': g[t - k][x0 + j] = lit if j == 0 else sh
        for i, y in enumerate(range(t, foot + 1)):
            dx = bend[min(i, len(bend) - 1)] if bend else 0
            if i > n // 2:
                if up: dx += fwd
                elif name in back: dx -= fwd
            for j in range(wide):
                x = x0 + dx + j
                c = paw if y == foot else (lit if j == 0 else sh)
                if 0 <= x < len(g[0]) and (g[y][x] == '.' or y > t + 1): g[y][x] = c

def rows_of(g): return [''.join(r) for r in g]

# =====================================================================================================================
# SIDE (east, facing right). Body fill 38 x 14 (+3 spare columns on the left), legs under it. His RIGHT flank: two
# arrows, the scar. The body is round 2's, unchanged; the head is new (round 3) and drawn separately so the bites can
# move it.
# =====================================================================================================================
SW_ = 38
SIDE_BODY = grid([
    row(SW_),                                                                                  # 0
    row(SW_, (9, 'f'), (15, 'f')),                                                             # 1 fletching
    row(SW_, (9, 's'), (15, 's')),                                                             # 2 shafts
    row(SW_, (10, 's'), (12, 'A'), (15, 's'), (17, 'A'), (19, 'A'), (21, 'A')),                # 3 back tufts
    row(SW_, (8, 'AAsAAAAsAAAAAAA')),                                                          # 4 back
    row(SW_, (6, 'AAddddddddddddd'), (21, 'Aw')),                                              # 5 saddle | ruff
    row(SW_, (5, 'Aadddddddddddddd'), (21, 'ww')),                                             # 6
    row(SW_, (4, 'Aaaaddddddddddda'), (20, 'wAA')),                                            # 7
    row(SW_, (3, 'Aaaaa'), (8, 'Saaaaaaaaaa'), (19, 'wAAA')),                                  # 8 scar | throat
    row(SW_, (3, 'Aaaaaa'), (9, 'Saaaaaaaaa'), (19, 'wAAA')),                                  # 9
    row(SW_, (3, 'Aaaaaaa'), (10, 'Saaaaaaa'), (18, 'wAAAAAAdd')),                             # 10 chest ruff
    row(SW_, (3, 'Aaddaaaaaaaaaaa'), (18, 'wAAAAAAd')),                                        # 11
    row(SW_, (5, 'ad'), (7, 'dddddddddd'), (17, 'w'), (19, 'A'), (21, 'A'), (23, 'A')),         # 12 belly; GF5: no hook
    row(SW_, (8, 'd'), (10, 'd'), (12, 'd'), (14, 'ddd'), (18, 'd')),         # 13 belly fringe (GF5: rump runs into the thigh)
], SW_)
HX0 = 23        # the head grids' column 0 in the body's (unpadded) columns
# The head (columns 23..38, rows 0..9). Skull x24-31 (eye at x30 in the dark mask), muzzle x32-37: as long as the
# skull, 5 rows from its lit top to the chin; the 2x2 black nose; the lip line (row 7) starts under the eye (hinge)
# and stops short of the nose; a thick lower jaw (row 8) and the dark underside of the chin (row 9).
HEAD_CLOSED = [          # GF5 take A (owner, Dec 14 18:09, from his Pixel notes): forehead over the eye, a one-pixel
    "...A..A........",   # 0 ear tips   stop past it, flat snout to the nose, jaw and chin a pixel shorter (was one
    "...Ad.Ad.......",   # 1            straight slope ear to nose: "a triangle")
    "..AAdAAdA......",   # 2 ears, dark inside
    "wAAAAAAAAA.....",   # 3 skull top ends over the eye
    "wwAAAAdmdA.....",   # 4 eye in the dark mask under the brow, then the stop
    "AAAAAAaddaAAANN",   # 5 flat muzzle top, nose (2x2)
    "AAAAaaaaaaaaaNN",   # 6 muzzle side; the cheek's edge (a) behind it
    "AAAaAaddddddd..",   # 7 lip line from the hinge under the eye
    "AAAaaaaaaa.....",   # 8 lower jaw
    "AAAAddd........",   # 9 chin underside / throat
]
HEAD_PINNED = [          # wind: ears laid flat back along the skull, mouth shut, a snarl wrinkle on the muzzle
    "...............",
    ".AA.AA.........",
    ".AddAdAA.......",
    "wAAAAAAAAA.....",   # GF5: forehead + stop as HEAD_CLOSED
    "wwAAAAdmdA.....",
    "AAAAAAaddaAAANN",
    "AAAAaaaaaaaaaNN",
    "AAAaAaddddddd..",
    "AAAaaaaaaaaa...",
    "AAAAddddd......",
]
HEAD_OPEN = [            # smear: the jaws open as a V from the hinge under the eye; the upper jaw (nose, upper fangs)
    "................",  # stays, the lower jaw drops; dark throat. More-teeth fix (Dec 13): same outline, a ROW of
    ".AA.AA..........",  # teeth along each jaw (see the docstring)
    ".AddAdAA........",
    "wAAAAAAAAA......",  # GF5: forehead + stop
    "wwAAAAdmdA......",
    "AAAAAAaddaAAAANN",
    "AAAAaaaaaaaaaaNN",
    "AAAaAadwNwwNNwd.",  # upper row from the dark gum: a premolar (7), the canine's 2 px root (9-10), a small incisor (13)
    "AAAaAaaddwrrrrN.",  # the upper canine's point (9), the longest tooth, into the red mouth
    "AAAaaaaaawrwrNN.",  # lower row rising along the V: a premolar (9), the lower canine's point (11)
    "AAAAaaaaaaawwNd.",  # the lower canine's 2 px root (11-12); the jaw's tip dark lip
    ".AAAaaaaaaaaaaa.",  # the dropped lower jaw
    "....ddddddddddd.",  # its dark underside
]
HEAD_CLAMP = [           # hit: clamped shut on the face. More-teeth fix (Dec 13): same outline, the rows interlocking
    "................",
    ".AA.AA..........",
    ".AddAdAA........",
    "wAAAAAAAAA......",  # GF5: forehead + stop
    "wwAAAAdmdA......",
    "AAAAAAaddaAAANN.",
    "AAAAaaaaaaaaaNN.",
    "AAAaAadwNwwNwN..",  # upper row down: a premolar (7), the canine's 2 px root (9-10); the lower canine's point (12) up
    "AAAAAawNNwNwwk..",  # lower row up between them: a premolar (6), the lower canine's root (11-12); gums dark
    "AAAAaaaaawaaa...",  # the upper canine (9) runs on down over the lower lip: the longest tooth
    "AAAAddddddd.....",
]

# Side tails: grids at x -3 (the spare columns) and y 2; drawn only on empty pixels. Every pose shares the root:
# (3,6), (4,6), (3,7), joined side-on to the rump; only the middle and the tip move.
SIDE_TAILS = {
    'up': [".DD......",      # tip high, up and back
           "DaAa.....",
           "DdaAa....",
           ".ddaAaa..",
           "...ddaaa.",
           ".....dd..",
           "........."],
    'mid': [".........",
            ".........",
            ".........",
            ".........",
            "....aaaa.",
            "..aaaddd.",
            ".aaddD...",
            ".ddD.....",
            "DD......."],
    'down': [".........",
             ".........",
             ".........",
             ".........",
             ".....aaa.",
             "....aadd.",
             "...aadD..",
             "..aadD...",
             "..adD....",
             "..adD....",
             "..dD.....",
             "..D......"],
    'level': [".........",   # wind: held out straight behind
              ".........",
              ".........",
              ".........",
              "..aAAaaa.",
              ".Ddddddd.",
              "DD......."],
    'stream': [".........",  # smear / hit: streaming straight back, a little up
               ".........",
               ".........",
               "aaa......",
               "dddAAaaa.",
               "...ddddd."],
}
for _t in SIDE_TAILS.values():
    assert _t[4][6:8] == 'aa' and _t[5][6] == 'd', _t      # the shared root

HOCK = [0, 0, -1, -1, -1]
SIDE_LEGS = [  # name, x, top row, foot row, colours, fwd, bend, wide  (far legs first: darker, drawn behind)
    ('fh', 11, 14, 18, ('D', 'D', 'D'), 1, HOCK, 2),
    ('ff', 19, 14, 18, ('D', 'D', 'D'), 1, None, 2),   # round 4b (owner, Dec 13): near fore IN FRONT of the far
    ('nh', 7, 14, 18, ('a', 'd', 'a'), 1, HOCK, 2),     # fore, like the blight wolf and Old Scar (was swapped)
    ('nf', 23, 14, 18, ('a', 'd', 'a'), 1, None, 2),
]

def _shift_legs(legs, dx):
    out = []
    for lg in legs:
        if lg[0] == 'pts': out.append(('pts', [(x + dx, y) for x, y in lg[1]], lg[2]))
        else: out.append((lg[0], lg[1] + dx) + tuple(lg[2:]))
    return out

def side_compose(head, hx=0, hy=0, drop=0, legs=SIDE_LEGS, lifted=(), back=(), tail='mid', w=SW_ + L):
    """One side fill grid (w x 19): body (down `drop` rows), legs, tail, head at (HX0 + hx, hy + drop). When the head
    goes forward the gap between the neck and the head is filled with lit fur (the neck stretches)."""
    g = blank(w, H)
    paint(g, L, drop, SIDE_BODY)
    legs_paint(g, _shift_legs(legs, L), lifted, back, drop)
    paint(g, 0, 2 + drop, SIDE_TAILS[tail], only_empty=True)
    X0, Y0 = L + HX0 + hx, hy + drop
    for y, r in enumerate(head):
        xs = [x for x, c in enumerate(r) if c != '.']
        if not xs or y < 3: continue
        for x in range(X0 + xs[0] - 1, L + 17, -1):     # stretch the neck back to the body
            if g[Y0 + y][x] != '.': break
            g[Y0 + y][x] = 'A'
    paint(g, X0, Y0, head)
    return rows_of(g)

def side_frame(lifted=(), back=(), tail='mid'):
    return side_compose(HEAD_CLOSED, lifted=lifted, back=back, tail=tail)

# =====================================================================================================================
# SE (walking down-right, toward the camera). Fill 31 x 19 + 3 spare columns on the left for the tail. Round 2's body,
# head and legs; new tails (UP / MID / DOWN from one root on the rump's back end).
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
SE_HEAD = [
    ".......A....A......",   # 0 ear tips
    ".......Aa..aA......",   # 1
    "......AdaAAadA.....",   # 2 ears dark inside
    "....wwAAAAAAAA.....",   # 3 skull
    "...wwAdkmAAmkA.....",   # 4 eyes in the dark mask
    "...wAAaddAAAAa.....",   # 5 muzzle root
    "..wAAaaad.aAAAa....",   # 6 muzzle running down-right
    "..wAAAaadaaaAAAa...",   # 7
    "..wAAAAaddaaaaaAN..",   # 8 black nose at the tip
    "..wAAAAAaddddddd...",   # 9 lip line: closed
    "..wwAAAAAddaaaa....",   # 10 chin
    "...wAAAAAAww.......",   # 11 ruff, chest
    "...wAAAAAAAd.......",   # 12
    "....dAAAAAd........",   # 13
]
SE_TOP = W.mark(SE_BODY, {(x + 12, y): c for y, r in enumerate(SE_HEAD) for x, c in enumerate(r) if c != '.'})
# SE tails: grids at x -3, y 1, on empty pixels; shared root (1,5), (1,6) on the rump's back end
SE_TAILS = {
    'up': [".DD...",
           "DaAa..",
           "DdaAa.",
           ".ddaa.",
           "...da.",
           "....d."],
    'mid': ["......",
            "......",
            "......",
            "......",
            "....a.",
            "..aad.",
            ".aadD.",
            "DdD...",
            "D....."],
    'down': ["......",
             "......",
             "......",
             "......",
             "....a.",
             "...ad.",
             "...adD",
             "..adD.",
             "..adD.",
             "..dD..",
             "..D..."],
}
SE_LEGS = [
    ('fh', 11, 11, 15, ('D', 'D', 'D'), 1, None, 2),
    ('ff', 21, 13, 17, ('D', 'D', 'D'), 1, None, 2),
    ('nh', 7, 12, 16, ('a', 'd', 'a'), 1, None, 2),
    ('nf', 17, 14, 18, ('a', 'd', 'a'), 1, None, 2),
]
def se_frame(lifted=(), tail='mid'):
    g = blank(EW + L, H)
    paint(g, L, 0, SE_TOP)
    legs_paint(g, _shift_legs(SE_LEGS, L), lifted, (), 0, root=1)
    paint(g, 0, 1, SE_TAILS[tail], only_empty=True)
    return rows_of(g)

# =====================================================================================================================
# NE (walking up-right, away). Round 2's drawing with the spine and the head pulled 4 px in (it ran longer across than
# SE): the back of the head and both ears upper-right, the nose past the near cheek, the saddle down the spine to the
# rump nearest us (lower-left); his right flank with the arrows and the scar. Tail: hanging between the hind legs
# (DOWN, as round 2 and the back view), angled out down-left (MID), lifted up and back over the rump (UP); it has its
# own black edge where it crosses the body; the root on the rump never moves.
# =====================================================================================================================
NW_ = 27
NE_TOP = grid([
    row(NW_, (16, 'A'), (21, 'A')),                                                        # 0 ear tips
    row(NW_, (16, 'AA'), (20, 'AA')),                                                      # 1
    row(NW_, (15, 'aAAAAAAa')),                                                            # 2 back of the head
    row(NW_, (7, 'f'), (10, 'f'), (14, 'wAAAAAAAAA')),                                     # 3 fletching
    row(NW_, (7, 's'), (10, 's'), (13, 'wAAaddddaAAaN')),                                  # 4 shafts | nape, nose tip
    row(NW_, (8, 's'), (11, 's'), (12, 'wAAdDDDDdaAw')),                                   # 5 ruff
    row(NW_, (5, 'AAA'), (8, 's'), (9, 'AA'), (11, 's'), (12, 'wAadDDDdaAw')),             # 6 shoulders
    row(NW_, (4, 'AAAAAddddDDDDDDdaAw')),                                                  # 7 saddle down the spine
    row(NW_, (3, 'AAAAddDDDDDDDDdaaAw')),                                                  # 8
    row(NW_, (2, 'AAAdDDDDDDDDddaaAd')),                                                   # 9
    row(NW_, (2, 'AAadDDDDdddaaad')),                                                      # 10 right flank
    row(NW_, (2, 'AaaaaaSaaaaadd')),                                                       # 11 scar
    row(NW_, (2, 'AaaaaaaSaaadd')),                                                        # 12
    row(NW_, (2, 'adaaaaddddd')),                                                          # 13 rump nearest us, thighs
], NW_)
# (x, y, text) runs in the unpadded NE columns; 'k' is the tail's own black edge over the body
NE_TAILS = {
    'down': [(4, 10, 'kAk'), (4, 11, 'kaDk'), (4, 12, 'kaDk'), (4, 13, 'kaDk'), (5, 14, 'aD'), (5, 15, 'aD'),
             (5, 16, 'dD'), (5, 17, 'D')],
    'mid': [(4, 10, 'kAk'), (2, 11, 'kaaDk'), (0, 12, 'aaDk'), (-1, 13, 'dDk'), (-2, 14, 'D')],
    'up': [(-2, 5, 'DD'), (-3, 6, 'aAD'), (-2, 7, 'aAd'), (-1, 8, 'kaAdk'), (0, 9, 'kaAdk'), (2, 10, 'kaAAk')],
}
NE_LEGS = [
    ('fh', 2, 13, 17, ('D', 'D', 'D'), 1, None, 2),
    ('ff', 11, 11, 15, ('D', 'D', 'D'), 1, None, 2),
    ('nf', 14, 12, 16, ('a', 'd', 'a'), 1, None, 2),
]
NE_NEAR_HIND = [('nh', 8, 14, 18, ('a', 'd', 'a'), 1, None, 2)]
def ne_frame(lifted=(), tail='down'):
    g = blank(NW_ + L, H)
    paint(g, L, 0, NE_TOP)
    legs_paint(g, _shift_legs(NE_LEGS, L), lifted, (), 0, root=1)
    for x, y, t in NE_TAILS[tail]:                         # the tail hangs in front of the far hind ...
        for i, c in enumerate(t):
            X = x + L + i
            if c == 'k' and g[y][X] == '.': continue       # its black edge only where it crosses the body
            g[y][X] = c
    legs_paint(g, _shift_legs(NE_NEAR_HIND, L), lifted, (), 0, root=1)   # ... behind the near one
    return rows_of(g)

# =====================================================================================================================
# FRONT / BACK: the kept walks (round 2: front mouth closed).
# =====================================================================================================================
S_TOP = list(W.GF_S_TOP)
S_TOP[10] = ".wAaAaaddaddaaAaAw."
S_TOP[11] = "..wAaAaadwdaaAaAw.."
def s_frame(leg='s'):
    return S_TOP + W.GF_S_LEGS[leg]
def n_frame(leg='s', tail=0):
    return W.GF_N_TOP + W.gf_n_bottom(leg, tail)

# =====================================================================================================================
# Walks: [stand, A, stand, B]. A = near fore + far hind up, B = the other pair. Tail MID, UP, MID, DOWN.
# =====================================================================================================================
A_LIFT, B_LIFT = ('nf', 'fh'), ('ff', 'nh')
def walks():
    v = {}
    o = W.outline
    st = o(side_frame())
    v['e'] = {'stand': st, 'walk': [st, o(side_frame(A_LIFT, ('ff', 'nh'), 'up')), st,
                                    o(side_frame(B_LIFT, ('nf', 'fh'), 'down'))]}
    st = o(se_frame())
    v['se'] = {'stand': st, 'walk': [st, o(se_frame(A_LIFT, 'up')), st, o(se_frame(B_LIFT, 'down'))]}
    st = o(ne_frame())
    v['ne'] = {'stand': st, 'walk': [o(ne_frame((), 'mid')), o(ne_frame(A_LIFT, 'up')), o(ne_frame((), 'mid')),
                                     o(ne_frame(B_LIFT, 'down'))]}
    v['s'] = {'stand': o(s_frame()), 'walk': [o(s_frame('s')), o(s_frame('a')), o(s_frame('s')), o(s_frame('b'))]}
    v['n'] = {'stand': o(n_frame()), 'walk': [o(n_frame('s', -1)), o(n_frame('a', 0)), o(n_frame('s', 1)), o(n_frame('b', 0))]}
    return v

VIEWS = {MOB: walks()}
BITES = {MOB: {}}

# =====================================================================================================================
# BITES, rebuilt from the blight wolf's approved bites (dir_wolf2 BITES['wolf']): 4 frames at the same timings.
# =====================================================================================================================
BITE_T = [0.16, 0.06, 0.14, 0.11]   # wind, smear, hit, rec: the blight wolf's (MOB_POSES wolf t)
BW = SW_ + L + 4                    # side bite fill: 4 spare columns on the right for the head going forward

def _col(x, top, foot): return [(x, y) for y in range(top, foot + 1)]
NEAR, FAR = ('a', 'd', 'a'), ('D', 'D', 'D')
def _side_legs(nf_pts):
    """The blight wolf's bite legs at Greyfang's size: hinds and far fore straight and planted, the near fore along
    nf_pts (top -> paw)."""
    return [('fh', 11, 14, 18, FAR, 1, HOCK, 2), ('ff', 23, 14, 18, FAR, 1, None, 2),
            ('nh', 7, 14, 18, NEAR, 1, HOCK, 2), ('pts', nf_pts, NEAR)]

def side_bites():
    o = W.outline
    # Round 3c (owner, Dec 11): the near fore POUNCES forward like the blight wolf's (root at the chest, reaching out
    # under the head), not a kick from mid-body; the far fore steps forward a column behind it.
    def legs(nf_pts, ff_x=23):
        L_ = _side_legs(nf_pts); L_[1] = ('ff', ff_x, 14, 18, FAR, 1, None, 2); return L_
    # Round 4b (owner, Dec 13): not a big reach, "just a step forward": the near fore stands in front of the far fore
    # (as in his walk now and the blight wolf's bite) and steps a little further forward on the lunge.
    reach = legs([(23, 14), (24, 15), (25, 16), (26, 17)], 19)            # one step out, paw just off the ground
    brace = legs([(23, 14), (24, 15), (24, 16), (25, 17), (25, 18)], 19)  # planted a step forward
    step = legs([(23, 14), (23, 15), (23, 16), (23, 17), (23, 18)], 19)   # back under him
    return {
        'wind': o(side_compose(HEAD_PINNED, 0, 0, drop=1, tail='level', w=BW)),
        'smear': o(side_compose(HEAD_OPEN, 3, 0, legs=reach, tail='stream', w=BW)),
        'hit': o(side_compose(HEAD_CLAMP, 3, 1, legs=brace, tail='stream', w=BW)),
        'rec': o(side_compose(HEAD_CLOSED, 1, 0, legs=step, tail='mid', w=BW)),
    }
BITES[MOB]['e'] = side_bites()

# ---- front (s), 21 wide (the stand's 19 + a free column each side for braced paws); feet on the bottom row. The
# blight wolf's front bite at Greyfang's size: coil (head dropped between the hunched shoulders, ears pinned out,
# mouth shut, legs bent), the gape (ears out wide, a TALL open mouth: three upper fangs, the canines two rows long, red
# throat, three lower fangs; paws braced out), the clamp (as wide as the gape, the fangs interlocking), settle. ----
def _c(rows, w=19):
    for r in rows: assert len(r) == w, (r, len(r), w)
    return list(rows)
def _p(rows): return ['.' + r + '.' for r in rows]
S_LEG4 = [W.GF_S_LEGS['s'][i] for i in (0, 2, 3, 4)]        # bent: the legs a row shorter
S_WIND = _p(_c([
    "..f.s.A.........A..",   # ears pinned out to the sides, the head dropped between the shoulders
    "..s.sAAdaAAAAAadAA.",
] + S_TOP[3:5] + [
    "..DDddkeaAAAaekddD.",   # eyes
] + S_TOP[6:] + S_LEG4))
S_SMEAR = _p(_c([
    "...................",
    "....f..............",
    "..f.s.A.........A..",   # ears out wide
    "..s.sAAdaAAAAAadAA.",
    "..sDDaAAAAAAAAAaDD.",
    "..DDDdaAAAAAAAadDD.",
    "..DDddkeaAAAaekddD.",
    ".aADddd.aAa.dddDAa.",
    ".wAaaDd.aAa.dDaaAw.",
    "..AAaadkNNNkdaaAA..",   # black nose
    ".wAaAakwrwrwkaAaAw.",   # three upper fangs
    "..wAaAkwrrrwkAaAw..",   # the canines two rows long
    "...wAakrrrrrkaAw...",   # throat
    "....aAkwrrrwkAa....",   # lower canines
    "....aAkwrwrwkAa....",   # three lower fangs
    "....D.kkkkkkk.D....",   # the lower jaw
    "....D.aD...aD.D....",   # front paws braced out
    "...D.ad.....ad.D...",
    "...D.ad.....ad.D...",
    "...D.aa.....aa.D...",
]))
S_HIT = _p(_c([
    "...................",
    "....f..............",
    "..f.s.A.........A..",
    "..s.sAAdaAAAAAadAA.",
    "..sDDaAAAAAAAAAaDD.",
    "..DDDdaAAAAAAAadDD.",
    "..DDddkeaAAAaekddD.",
    ".aADddd.aAa.dddDAa.",
    ".wAaaDd.aAa.dDaaAw.",
    "..AAaadkNNNkdaaAA..",
    ".wAaAakwdddwkaAaAw.",   # teeth fix (Dec 13): a dark upper lip under the nose, the two upper canines at its corners ...
    "..wAaAkwwNwwkAaAw..",   # ... the two lower canines coming up inside them, crossing (one dark gap) ...
    "...wAakkwkwkkaAw...",   # ... their roots in the dark lower lip: clamped fangs, not a row of white keys
    "....aAaAaAaAaAa....",
    "....D.aD...aD.D....",
    "...D.ad.....ad.D...",
    "...D.ad.....ad.D...",
    "...D.aa.....aa.D...",
]))
S_REC = _p(_c(S_TOP + S_LEG4))                               # settling: mouth shut, ears up, legs still bent

# ---- back (n), 21 wide. The blight wolf's back bite at Greyfang's size: the rump drops and the shoulders hunch with
# the head dipped (wind), the head and neck thrust up past the skull with the open jaw tips showing (smear), the jaws
# snapped shut, the neck at full stretch (hit), settling (rec). The tail stays on the rump, as the walk's. ----
N_BOT_CROUCH = W.gf_n_bottom('s', 0)[:5] + W.gf_n_bottom('s', 0)[6:]     # legs a row shorter
N_WIND = _p(_c([
    "....wAa.......aAw..",   # ears flat, the head sunk between the shoulders, the ruff bunched up
    "..wwAaaAAAAAAAaaww.",
    ".wAaAaAAAAAAAAAaAw.",
] + W.GF_N_TOP[4:] + N_BOT_CROUCH))
N_SMEAR = _p(_c([
    "........aNa........",   # the muzzle thrust up and away, the nose at its tip
    ".......waAaw.......",   # the open jaws' fangs at the corners
    ".....AdaAAAadA.....",   # ears flattened out
    "....wAaAAAAAaAw....",
] + W.GF_N_TOP[3:] + W.gf_n_bottom('s', 0)))
N_HIT = _p(_c([
    "........aNa........",
    "........dwd........",   # jaws shut on the fang
    ".......daAad.......",
    ".....AdaAAAadA.....",
    "....wAaAAAAAaAw....",
] + W.GF_N_TOP[3:] + W.gf_n_bottom('s', 0)))
N_REC = _p(_c(W.GF_N_TOP + W.gf_n_bottom('s', 1)))

def _o(d): return {k: W.outline(v) for k, v in d.items()}
BITES[MOB]['s'] = _o({'wind': S_WIND, 'smear': S_SMEAR, 'hit': S_HIT, 'rec': S_REC})
BITES[MOB]['n'] = _o({'wind': N_WIND, 'smear': N_SMEAR, 'hit': N_HIT, 'rec': N_REC})

# =====================================================================================================================
# Previews (x6, true timings, exact colours): python3 tools/dir_greyfang3.py -> /tmp/wp/gf3/
# =====================================================================================================================
OUT = '/tmp/wp/gf3'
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
    cw, ch = 48, 26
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
    """Side | front | back biting together: stand 0.6 s, then wind, smear, hit, rec at the blight wolf's timings.
    Side frames anchored on the left edge (as the stand: the body never slides), front/back centred, feet on one line."""
    seq = [('stand', 600)] + list(zip(('wind', 'smear', 'hit', 'rec'), [int(t * 1000) for t in BITE_T]))
    cols = [('e', BW + 4), ('s', 25), ('n', 25)]
    Hh = 30; base = Hh - 3
    frames, durs = [], []
    for k, ms in seq:
        im = _img(sum(c for _, c in cols) + 8, Hh); x0 = 4
        for v, cw in cols:
            g = VIEWS[MOB][v]['stand'] if k == 'stand' else BITES[MOB][v][k]
            sw = len(VIEWS[MOB][v]['stand'][0])
            if v == 'e':
                left = x0
                W.shadow(im, left + L + 20, base, 12)
            else:
                left = x0 + (cw - len(g[0])) // 2
                W.shadow(im, x0 + cw // 2, base, sw // 3)
            W.paste(im, g, PAL, left, base - len(g) + 1)
            x0 += cw
        frames.append(im); durs.append(ms)
    W.save_gif(frames, path, scale, durs)
    return frames

def side_compare(path, scale=6):
    """Round 2's side head next to round 3's (stand), to check the face change."""
    import dir_greyfang2 as G2
    from PIL import Image
    a, b = G2.VIEWS[MOB]['e']['stand'], VIEWS[MOB]['e']['stand']
    im = _img(len(a[0]) + len(b[0]) + 12, max(len(a), len(b)) + 6)
    W.paste(im, a, PAL, 4, 3); W.paste(im, b, PAL, len(a[0]) + 8, 3)
    im.resize((im.width * scale, im.height * scale), Image.NEAREST).save(path)

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    turntable(os.path.join(OUT, 'turntable-greyfang.png'))
    compass(os.path.join(OUT, 'compass-greyfang.gif'))
    loop(os.path.join(OUT, 'loop-greyfang.gif'))
    side_compare(os.path.join(OUT, 'side-r2-vs-r3.png'))
    fr = bites(os.path.join(OUT, 'bites-greyfang.gif'))
    from PIL import Image
    strip = Image.new('RGB', (fr[0].width, fr[0].height * len(fr)))
    for i, f in enumerate(fr): strip.paste(f, (0, i * f.height))
    strip.resize((strip.width * 4, strip.height * 4), Image.NEAREST).save(os.path.join(OUT, 'bites-strip.png'))
    for v in VIEWS[MOB]:
        g = VIEWS[MOB][v]['stand']; print('walk', v, len(g[0]), 'x', len(g))
    for v in BITES[MOB]:
        print('bite', v, {k: '%dx%d' % (len(g[0]), len(g)) for k, g in BITES[MOB][v].items()})
