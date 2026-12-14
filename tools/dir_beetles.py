"""DRAFT (Art 2, Dec 13, beetle 8-direction pilot, after the wolf pilot tools/dir_wolf3.py): the mire beetle ('beetle')
and the named Ironshell ('ironshell') in 8 directions with directional pincer-snap attacks. Not in the game.
Same API as the wolf pilot: VIEWS[mob][dir] = {'stand': rows, 'walk': [4 x rows]} for 'e', 'se', 's', 'ne', 'n'
(w / sw / nw are the right-facing ones mirrored), BITES[mob][dir] = {'wind','smear','hit','rec'} for 'e', 's', 'n'.
Rows are text with the outline already in (letters from REDO_PAL beetle / ironshell, '.' empty).

REFERENCES (Dec 13) and what was taken from them
- "pixel beetle sprite 8 direction" (OpenGameArt LPC beetle, "3/4 view beetle", Red Beetle pixel sprites, itch.io
  16x16 crystal beetles): at this size a beetle is read from three things only: the round lit dome, the head as a
  dark block at ONE end, and the legs as short black ticks all round. Diagonals are the dome turned (an oval tilted
  along the walk line), the head tucked at its front end, never a new silhouette; the far legs are just stubs
  poking out from behind the dome.
- "video game beetle top down" (garden beetle, Bugger, beetle shooters): the mandibles are what says "this end is the
  front"; they get the lightest pixels on the head (pale tips) so they read on a dark head. Walk = legs ticking in
  two alternating sets of three, body steady (no bob).
- Stag beetle photos at 3/4 (NHM, Missouri field guide, Oxford museum): seen from the front-side, BOTH mandibles show,
  the near one lower and larger, curving in toward the far one so the tips meet on the walk line in front of the
  head; the near eye sits at the head's lower outer corner, the far eye up at its upper corner; the wing-case seam
  runs down the middle of the dome from the rear tip to the head; the near flank shows a thin dark underside edge.

MODEL SHEET (fill pixels; outline from each part's own ring, stamped back to front, as tools/ns_beetles.py)
- Mire beetle: dome 13 px long side-on, 12-13 across in the diagonals, 6-7 rows high; head a 4-5 px dark block with
  red eyes; pincers 1 px, grey 'Q' with a pale 'h' tip; feelers 1 px black stalks with a grey club; legs 1 px 'q',
  foot 'Q', 2 rows of leg below the dome edge, all near feet on the canvas's ground row.
- Ironshell: the same beetle about 2x: dome 20-23 px, 9-12 rows; cracks 'x' and moss 'm'/'M' in the same places on
  the dome in every view (the crack across the shoulder, moss on the rear and the far side); pincers 2 px thick with
  a pale inner edge; feet 2 px.
- Colours: light from the top-left: dome 'C', sheen 'H'/'h' top-left, edges 'c', underside 'D'; legs and head
  'q'/'Q'; eyes 'e'.
ROUND 2 (owner, Dec 13): NE/NW redrawn for both: the back of the head and the two pincers stick out past the far
(up-right) end of the dome, steady in the walk (no feelers there: their twitch read as the pincers jittering);
Ironshell NE loses its far-front leg spike (the 'spiky fringe' on top). Everything else as round 1.
ROUND 3 (owner, Dec 13: "looks a lot better, looking sick"; OK'd changing the approved back walk/attack for this):
- N (walking away): a little of the head (beetle 1 row, Ironshell 2) and the two jaws now show past the far end of the
  dome (back_raw: the approved back legs and dome, unchanged, plus HEAD_N / JAW_N; no feeler tips any more). The back
  pincer-snap reads on the jaws themselves: wind open, smear widest + lunge, hit snapped shut in one bar, rec closed.
- NE/NW: jaws shorter (3 px; Ironshell 7 px, 2 thick at the root tapering to a pale tip) and rounder (up off the
  head's front corner, then hooking in, a pixel of ground between the tips), the near jaw made as the far one
  mirrored across the walk line (refl), the head a diamond centred on that line; one red eye on the head's near
  (lower-right) corner beside the near jaw's root. Ironshell head wider (_diamond 2.2 x 4.2 steps).
REFERENCES round 3 (owner rule: research before a 3rd pass; techniques only, our design kept): searched "stag beetle
pixel art sprite top down", "pixel beetle sprite walking up back view" (OpenGameArt LPC beetle and 3/4 view beetle,
itch.io top-down stag beetle; the pages' images could not be opened from here, so these are the common top-down sprite
conventions those sheets follow): (1) seen from above-behind, the head and both mandibles stay visible past the
shell, just foreshortened (shorter), never hidden; (2) the mandibles are one shape and its exact mirror about the
body's axis, and on a diagonal the whole head + jaws unit is turned as one so it stays mirrored about the diagonal
axis (not two separately drawn jaws); (3) on a diagonal only the near eye shows, at the head's near side next to the
near jaw's base. At this size the 45-deg jaws must be solid staircases with a gap of ground between the tips: 1-px
checkered or pale-edged rings read as a 'grid' or a handle (tried and dropped).
ROUND 4 (owner, Dec 13): "can't you just almost copy-paste the other diagonal": NE/NW head and jaws rebuilt from the
SE's (which he likes): the head is the SE head flipped top to bottom (flip_front), relit from the top-left, eyes gone
but the one near (lower-right) eye beside the near jaw's root; the jaws are the SE's own curl (beetle: the far jaw's
'out, then down to the pale tip'; Ironshell: the near jaw's 2-thick hook, its root row dropped) and that same piece
mirrored below, so the pair closes straight ahead of the head. Head low and in line: tucked behind the dome's far
end, centred on its end (not perched above it), jaws pointing right = forward-down for a beetle walking up-right
(owner: the mire beetle "looks like it's holding its head up"). Ironshell head 2 columns and a row smaller than the
SE head (8 x 4, its back 2 columns behind the dome) to sit in proportion with the dome. The round-3 NE parts
(Round 4 is in git; replaced by round 5.)
ROUND 5 (owner, Dec 13, NE/NW only, every other view kept): (1) round 4's pincers "looked better before": back to
round 3's jaws (short, rounded: root, out, forward, hooking in to a pale tip; Ironshell 2 thick with a pale inner
edge), both jaws one shape and its exact mirror (flip_y about the walk line), a little ring of ground between them so
they read as an open pair at 1x. (2) He never meant "move the head down" (round 4's looked detached, about to break
off): the head is back where round 3 had it, on the dome's far upper-right end and overlapping it, but TILTED down:
its lit top edge steps down toward the front and the jaws point straight ahead (right) instead of up-right, so it
reads as nosing toward the ground. (3) Ironshell keeps round 4's smaller head (8 x 5, its back behind the dome), with
the same tilt and the round-3-style mirrored jaws scaled to it; head raised a row so the near front leg stays clear.
Canvases: beetle NE 24 x 13, Ironshell NE 37 x 19 (before the 1-column padding).
ROUND 6 (owner, Dec 13 22:29: "super close... move the head, make it symmetrical with the direction that it's walking.
The head should be facing diagonally. It's facing east and west. Same thing with Ironshell. And that eye is a little
bit off, move the eye up a bit. The bites look good."): NE/NW head + jaws turned to face up-right along the walk
diagonal (round 5's pointed straight right). Head = a square block (beetle 4 x 4, Ironshell 6 x 6) with its top-right
corner as the front and the two off-axis corners cut, so it is even about the 45-deg line x + y = s through that corner;
tucked behind the dome's far upper-right end (beetle line x + y = 19, Ironshell 28: the dome's NE tip, a touch low so
it noses down rather than holding the head up). Far jaw = round 5's hook turned 45 deg (beetle: root off the head's top
edge, out, forward, in to the pale tip; Ironshell: 2 thick at the root, pale inner edge, pale tip); near jaw = that jaw
mirrored across the line (flip_diag), tips 2 px apart with ground between. One red eye on the head's near (lower-right)
edge; Ironshell's NE eye now on the head's 3rd row (round 5's sat on the bottom edge) and its SE eyes a row higher too
(outline unchanged). SE/SW heads already face down-right: kept. Bites (side/front/back) untouched. Canvases: beetle NE
23 x 16 (25 x 16 padded), Ironshell NE 32 x 22 (34 x 22 padded) (3 spare rows on top for the jaws, feet on the bottom row).
ROUND 7 (owner, Dec 13 22:51: "do the little line thing ... on NE/NW the pincers could be a little wider, and they're
a little bit too long and straight"): new modelsheet(k) (modelsheet-<mob>.png): all 8 standing views side by side at
one scale, feet on one line, guide lines from the approved SE at shell top, pincer tip, belly and feet, each view's
pincers boxed with a yellow root-to-root line and a red tip-to-tip line and its numbers under it (pincer_numbers:
reach = straight root-to-tip px, bend = how far the prong bows off that line, spread = root to root, gap = tip to tip).
Measured before (round 6) -> after (round 7), the SE as the target:
  mire beetle  SE: reach 3.0/1.4, bend 1.0/0.7, spread 4.5, gap 2.2
               NE: reach 4.2 -> 3.6, bend 0.7 -> 0.6 (+ a hooked tip), spread 2.8 -> 4.2, gap 2.8; 5 px -> 4 px a jaw,
               4.2 -> 2.8 px past the head's front corner
  Ironshell    SE: reach 6.7/4.0, bend 1.8/2.0, spread 8.5, gap 2.8
               NE: reach 4.2 -> 3.6, bend 0.7 -> 1.1, root spread 2.8 -> 4.2 (5.7 across at the widest), gap 2.8;
               4.2 -> 2.8 px past the head's front corner
NE/NW jaws only (head, eye and position from round 6 kept; every other view and the attacks untouched): each jaw now
leaves the head's side edge 2 px back from the front corner (not the corner itself), runs forward along the diagonal
and hooks in to the pale tip, the near jaw still the far one mirrored across the walk diagonal (flip_diag), a pixel of
ground between the tips. Ironshell's stays 2 thick but solid grey with only the pale tip (a pale inner edge on a
45-deg staircase read as holes, as round 3 found). One less spare row on top (beetle NE 25 x 15, Ironshell NE 34 x 21
padded; feet still on the bottom row).
Kept as they are: the side stand (REDO_SPR, v0.306 straight pincers) and the approved front/back walks (tools/ns_beetles.py
S_FRAMES / N_FRAMES; the front/back attacks are rebuilt from the same parts and assert-equal to them at rest). New: the
side walk's two steps (the live single 'step' replaced by A / B triplet steps on the stand's body), both diagonals,
every attack. Ironshell's idle (js/data/mob_idle.js, Art 2) is the same side drawing breathing under the dome, so it
still fits: same shell, head, feelers and legs.
Anchors: side attack frames are E_EXTRA columns wider than the stand, anchored on the left like the stand; front
attack frames have FRONT_PAD empty-ish rows under the stand's ground row (for the pincers in the lunge): anchor them
FRONT_PAD rows lower; back frames (walk and attack) are taller than the old back walk (head and jaws on top), feet
on the bottom row: anchor them by the feet; the back attack frames are 1 row taller than the back walk (lunge + open
jaws). Diagonals are drawn on their own canvases (beetle SE 23 x 13 / NE 25 x 16, Ironshell SE 34 x 20 / NE 34 x 22, padded),
feet on the bottom rows.
Walk loop [stand, A, stand, B], 170 ms a beat; A and B = the two leg triplets. Attacks: wind (pincers open wide,
head up), smear (lunge forward 1 px, pincers at their widest), hit (pincers clamped, tips crossed, head down into
the target), rec (back to the stand, pincers closed). The body only goes forward, never back.

python3 tools/dir_beetles.py  -> previews in /tmp/wp/beetles/ (turntable, compass, loop, attacks per mob, x6)
import dir_beetles as D; D.VIEWS['beetle']['se']['walk'] / D.BITES['ironshell']['s']['hit']"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ns_beetles as NB
from ns_beetles import Frame, art, mirror

MOBS = ('beetle', 'ironshell')
PALS = NB.PALS

# Triplets: near front + far middle + near back step together on A, the other three on B (as ns_beetles TRIPOD).
TRI = {'A': {'nf', 'fm', 'nb'}, 'B': {'ff', 'nm', 'fb'}}

def legs(f, spec, pose, foot2=False):
    """spec: [(name, mid, fwd, bck[, sx])], paths of fill pixels from the root (under the dome) to the foot. pose
    'stand' uses mid; on 'A'/'B' the legs of that triplet take fwd (reaching), the others bck (pushing). Each leg is
    its own part (own outline ring), stamped in the order given (far legs first, behind the dome)."""
    for leg in spec:
        name, mid, fwd, bck = leg[:4]
        p = mid if pose == 'stand' else (fwd if name in TRI[pose] else bck)
        px = {q: 'q' for q in p}; fx, fy = p[-1]; px[(fx, fy)] = 'Q'
        if foot2: px[(fx + leg[4], fy)] = 'Q'                  # Ironshell: 2 px feet, the second on the outer side
        f.part(px)

def line(a, b):
    (x0, y0), (x1, y1) = a, b; n = max(abs(x1 - x0), abs(y1 - y0))
    return [(round(x0 + (x1 - x0) * i / n), round(y0 + (y1 - y0) * i / n)) for i in range(n + 1)]

def shell(spans, sheen, seam, marks):
    """A dome from row spans [(x0, x1)]: 'C' fill, 'c' rim round the edge, the lower lip (bottom 2 pixels of every
    column) 'D' with a 'c' row above it, so the dome has a visible near wall like the side and back views; then the
    sheen, the wing-case seam and marks (moss, cracks) on top."""
    W = max(b for a, b in spans) + 1; H = len(spans); g = [['.'] * W for _ in spans]
    inside = lambda x, y: 0 <= y < H and spans[y][0] <= x <= spans[y][1]
    for y, (a, b) in enumerate(spans):
        for x in range(a, b + 1):
            g[y][x] = 'c' if not all(inside(x + dx, y + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))) else 'C'
    for x in range(W):
        ys = [y for y in range(H) if g[y][x] != '.']
        if not ys: continue
        b = ys[-1]
        for y in (b, b - 1):
            if y >= ys[0]: g[y][x] = 'D'
        if b - 2 >= ys[0] and g[b - 2][x] == 'C': g[b - 2][x] = 'c'
    for (x, y) in seam:
        if g[y][x] == 'C': g[y][x] = 'c'
    for (x, y), c in list(sheen) + list(marks.items()):
        if g[y][x] != '.': g[y][x] = c
    return [''.join(r) for r in g]

def feelers_tw(pose): return {'stand': 0, 'A': -1, 'B': 1}.get(pose, 0)

# =====================================================================================================================
# MIRE BEETLE diagonals (hand-drawn, fill only; parts stamped back to front by ns_beetles.Frame)
# SE (down-right): the dome turned 45 deg: rear up-left (further, higher), front down-right; the head tucked under the
# front end with BOTH red eyes (near eye at its lower-left corner, far eye up-right), both pincers pointing down-right
# and curving in so their pale tips meet on the walk line, feelers up-right. Near legs (his right side) out of the
# lower-left flank, far legs as stubs behind the upper-right edge. Feet rise a row toward the far end (3/4 ground).
# =====================================================================================================================
B_SE_SHELL = [
    "..cHhCc.......",
    ".cHhCCCCc.....",
    "cChCCCCcCCc...",
    "cCHCCCCCcCCCc.",
    "cCCCCCCCCcCCCc",
    ".DCCCCCCCCcCCc",
    "..DDcCCCCCCcc.",
    "....DDDDccc...",
]
B_SE_HEAD = [
    "..QQQ",
    ".QqQe",   # far eye
    "eQqqq",   # near eye
    ".qqq.",
]
B_SE_LEGS = [
    ('fb', [(8, 2), (9, 1), (10, 1)], [(8, 2), (9, 1), (10, 0)], [(8, 2), (9, 2), (10, 2)]),
    ('fm', [(12, 3), (13, 2), (14, 2)], [(12, 3), (13, 2), (14, 1)], [(12, 3), (13, 3), (14, 3)]),
    ('nb', [(2, 7), (1, 8), (1, 9)], [(2, 7), (2, 8), (2, 9)], [(2, 7), (1, 8), (0, 9)]),
    ('nm', [(5, 8), (5, 9), (4, 10)], [(5, 8), (5, 9), (5, 10)], [(5, 8), (4, 9), (3, 10)]),
    ('nf', [(9, 9), (9, 10)], [(9, 9), (10, 10)], [(9, 9), (8, 10)]),
    ('ff', [(14, 6), (15, 6), (16, 6)], [(14, 6), (15, 6), (16, 5)], [(14, 6), (15, 7), (15, 8)]),
]

B_SE_HEAD_AT = (12, 6)
B_SE_NEAR = {(13, 10): 'Q', (14, 11): 'Q', (15, 11): 'Q', (16, 10): 'h'}
B_SE_FAR = {(17, 8): 'Q', (18, 8): 'Q', (18, 9): 'h'}

def beetle_se(pose):
    f = Frame(21, 13)
    legs(f, B_SE_LEGS, pose)
    f.part(art(B_SE_SHELL, 1, 1))
    f.part(art(B_SE_HEAD, *B_SE_HEAD_AT))
    f.part(B_SE_NEAR, ring=False)   # near pincer, curling up
    f.part(B_SE_FAR, ring=False)    # far pincer, curling down
    t = feelers_tw(pose)
    for p in ((15, 5), (16, 4)): f.put(p[0], p[1], 'k')
    f.put(17, 3 + (t > 0), 'Q')
    for p in ((17, 6), (18, 5)): f.put(p[0], p[1], 'k')
    f.put(19, 4 - (t < 0), 'Q')
    return f.rows()

# NE (up-right): the same dome turned the other way: rear down-left (nearer, lower, the dark underside of the rear
# showing). Round 2 (owner, Dec 13: "the head is long enough that it would show"): the back/top of the head pokes out
# past the far (up-right) end of the dome as a dark block lit on its top edge (no eyes: it faces away), and both
# pincers stick out beyond it toward the up-right, curving in so the pale tips nearly meet on the walk line. No
# feelers here (at 1x they were the "something weird moving on the pincers"); the head and pincers never move in the
# walk, only the legs tick. Near legs (his right side) out of the lower-right flank, far legs as stubs past the
# upper-left edge.
B_NE_SHELL = [   # B_SE_SHELL's outline mirrored (the same oval turned), lit from the top-left, the rear's dark
    ".......ccCCc..",   # underside at the lower left, the seam running from the rear tip up-right to the head
    ".....cChHCCCc.",
    "...cChHCCCCcCc",
    ".cCHhCCCCCcCCc",
    "cCHCCCCCCcCCCc",
    "cCCCCCCCcCCCD.",
    ".DCCCCCcCCCD..",
    "...DDDcDDD....",
]
B_NE_LEGS = [
    ('ff', [(12, 2), (12, 1)], [(12, 2), (11, 1)], [(12, 2), (13, 1)]),   # hidden behind the dome's front
    ('fm', [(7, 3), (6, 2), (5, 1), (4, 1)], [(7, 3), (6, 2), (5, 1), (5, 0)], [(7, 3), (6, 2), (5, 2), (4, 2)]),
    ('fb', [(3, 5), (2, 4), (1, 3), (0, 3)], [(3, 5), (2, 4), (1, 3), (1, 2)], [(3, 5), (2, 4), (1, 4), (0, 4)]),
    ('nf', [(14, 6), (15, 7), (16, 8), (16, 9)], [(14, 6), (15, 7), (16, 7), (17, 8)], [(14, 6), (15, 7), (15, 8), (15, 9)]),
    ('nm', [(12, 8), (13, 9), (13, 10)], [(12, 8), (13, 9), (14, 9)], [(12, 8), (12, 9), (12, 10)]),
    ('nb', [(8, 8), (8, 9), (7, 10)], [(8, 8), (9, 9), (9, 10)], [(8, 8), (7, 9), (6, 10)]),
]

def flip_diag(px, s):
    """Mirror pixels across the 45-degree walk line x + y = s (the line up-right through the head's front corner):
    (x, y) -> (s - y, s - x). Round 6: the near jaw is the far jaw mirrored this way, so the pair is even about the
    diagonal the beetle walks along."""
    return {(s - y, s - x): c for (x, y), c in px.items()}

def at(rel, fx, fy):
    """Pixels given relative to the head's front corner (0, 0) placed with that corner at (fx, fy)."""
    return {(fx + x, fy + y): c for (x, y), c in rel.items()}

def beetle_ne(pose):
    """Round 6: head and jaws face up-right along the walk diagonal (round 5's pointed right, i.e. east/west). The
    head is a 4 x 4 block turned so its top-right corner is its front (the two off-axis corners cut, so it is even
    about the diagonal), tucked behind the dome's far upper-right end, sitting a touch low (nosing down). The far jaw
    is round 5's short round hook turned 45 deg (root, out, forward, in to the pale tip), the near jaw that jaw mirrored
    across the diagonal (flip_diag), ground between them; one red eye on the head's near (lower-right) edge."""
    f = Frame(B_NE6_W, 13 + B_NE6_T); fx, fy = B_NE6_FRONT
    f.part(at(B_NE6_HEAD, fx, fy))
    jaw = at(B_NE6_JAW, fx, fy)
    for pin in (jaw, flip_diag(jaw, fx + fy)): f.part(pin, ring=False)
    legs(f, [(n, *[[(x, y + 1 + B_NE6_T) for x, y in path] for path in ps]) for n, *ps in B_NE_LEGS], pose)
    f.part(art(B_NE_SHELL, 2, 2 + B_NE6_T))
    return f.rows()

B_NE6_T = 2                       # spare rows on top for the jaws (round 7: 2, the shorter jaws need one less; feet on the bottom row)
B_NE6_W = 23                      # canvas width (was 24: the jaws no longer reach as far right)
B_NE6_FRONT = (17, 2 + B_NE6_T)   # the head's front corner; its walk line x + y = 19 runs through the dome's far end
B_NE6_HEAD = {(x - 3, y): c for y, r in enumerate([".QQQ",    # lit top edge
                                                    "Qqqq",
                                                    "qqqe",    # near eye on the near (lower-right) edge
                                                    "qqq."]) for x, c in enumerate(r) if c != '.'}
B_NE6_JAW = {(-2, -1): 'Q', (-1, -2): 'Q', (0, -3): 'Q', (1, -3): 'h'}   # round 7 far jaw: root off the head's
# upper-left side (not its front corner), forward along the diagonal, then hooking in (right) to the pale tip: roots
# 4.2 px apart (the SE's are 4.5), tips 2.8 apart with a pixel of ground between, 4 px long (round 6: 5 px, roots 2.8
# apart, two parallel rods)

# =====================================================================================================================
# IRONSHELL diagonals: the same layout about 2x, the dome built by shell() from row spans so SE and NE are the same
# oval turned (NE = SE's spans mirrored), the moss and cracks the same marks (NE = SE's flipped top to bottom, so the
# rear patch stays at the rear and the crack stays on the front shoulder).
# =====================================================================================================================
I_SE_SP = [(4, 11), (2, 14), (1, 16), (0, 18), (0, 19), (0, 20), (0, 21), (1, 21), (2, 21), (3, 21), (5, 20), (7, 19), (10, 17)]
I_NE_SP = [(21 - b, 21 - a) for a, b in I_SE_SP]
I_SE_MARKS = {(10, 1): 'm', (11, 1): 'M', (12, 1): 'm', (10, 2): 'M', (11, 2): 'm', (9, 2): 'm',     # moss on top
              (1, 5): 'm', (2, 6): 'M', (2, 7): 'm', (3, 7): 'M', (3, 6): 'm',                       # moss at the rear
              (17, 4): 'm', (18, 4): 'M', (18, 5): 'm', (19, 5): 'm', (19, 6): 'M',                  # far front side
              (9, 8): 'm', (10, 8): 'M', (10, 9): 'm',
              (15, 3): 'x', (15, 4): 'x', (16, 5): 'x', (17, 6): 'x', (17, 7): 'x',                  # the shoulder crack
              (5, 4): 'x', (6, 4): 'x', (6, 5): 'x', (13, 9): 'x', (14, 10): 'x'}
I_SE_SHELL = shell(I_SE_SP, [((4, 1), 'h'), ((5, 1), 'H'), ((3, 2), 'h'), ((4, 2), 'H'), ((2, 3), 'h'), ((3, 3), 'H'),
                             ((1, 4), 'h'), ((7, 1), 'h')], line((6, 1), (20, 8)), I_SE_MARKS)
I_NE_SHELL = shell(I_NE_SP, [((11, 1), 'h'), ((12, 1), 'H'), ((8, 2), 'h'), ((9, 2), 'H'), ((6, 3), 'h'), ((7, 3), 'H'),
                             ((4, 4), 'h'), ((5, 4), 'H'), ((3, 5), 'h')], line((3, 8), (16, 1)),
                   {(x, 12 - y): c for (x, y), c in I_SE_MARKS.items()})
I_SE_HEAD = [   # round 6: both eyes a row higher (owner: the eye sat too far down), outline kept
    "...QQQQ..",
    "..QqQQee.",   # far eye
    ".eeQqqQQq",   # near eye
    "qqqqqqqq.",
    ".qqqqqq..",
]
I_SE_LEGS = [
    ('fb', [(12, 3), (13, 2), (14, 1), (15, 1)], [(12, 3), (13, 2), (14, 1), (14, 0)], [(12, 3), (13, 2), (14, 2), (15, 2)], 1),
    ('fm', [(17, 4), (18, 3), (19, 3), (20, 2)], [(17, 4), (18, 3), (19, 2), (20, 1)], [(17, 4), (18, 4), (19, 4), (20, 4)], 1),
    ('ff', [(21, 7), (22, 6), (23, 6), (24, 6)], [(21, 7), (22, 6), (23, 5), (24, 5)], [(21, 7), (22, 7), (23, 7), (24, 7)], 1),
    ('nb', [(4, 11), (3, 12), (2, 13), (2, 14)], [(4, 11), (4, 12), (3, 13), (3, 14)], [(4, 11), (3, 12), (2, 13), (1, 14)], -1),
    ('nm', [(9, 13), (8, 14), (7, 15), (7, 16)], [(9, 13), (9, 14), (9, 15), (9, 16)], [(9, 13), (8, 14), (7, 15), (6, 16)], -1),
    ('nf', [(15, 14), (15, 15), (14, 16), (14, 17)], [(15, 14), (16, 15), (16, 16), (16, 17)], [(15, 14), (14, 15), (13, 16), (13, 17)], -1),
]

def ironshell_se(pose):
    f = Frame(32, 20)
    legs(f, I_SE_LEGS, pose, foot2=True)
    f.part(art(I_SE_SHELL, 1, 2))
    f.part(art(I_SE_HEAD, 19, 10))
    # pincers 2 px thick with a pale inner edge, the near one long and low, the far one curling down to meet it
    f.part(I_SE_NEAR, ring=False)
    f.part(I_SE_FAR, ring=False)
    t = feelers_tw(pose)
    for (x, y) in ((24, 9), (25, 8), (26, 7), (27, 6)): f.put(x + 1, y, 'k'); f.put(x, y, 'Q')
    f.put(27 + (t > 0), 5 - (t < 0), 'Q')
    return f.rows()

I_NE_LEGS = [   # round 2: no far-front leg (it stuck up over the dome as a spike: the "spiky fringe" on top); the
    # other far legs come out of the upper-LEFT edge, well away from the head and pincers
    ('fm', [(9, 5), (8, 4), (7, 3), (6, 3)], [(9, 5), (8, 4), (8, 3), (7, 2)], [(9, 5), (8, 5), (7, 4), (6, 4)], -1),
    ('fb', [(3, 8), (2, 7), (1, 6), (0, 6)], [(3, 8), (2, 7), (1, 6), (1, 5)], [(3, 8), (2, 8), (1, 8), (0, 8)], 1),
    ('nf', [(22, 9), (23, 9), (24, 10), (25, 11), (25, 12)], [(22, 9), (23, 9), (24, 9), (25, 10), (26, 11)],
     [(22, 9), (23, 10), (24, 11), (24, 12), (24, 13)], 1),
    ('nm', [(19, 12), (20, 12), (21, 13), (22, 14), (22, 15)], [(19, 12), (20, 12), (21, 12), (22, 13), (23, 14)],
     [(19, 12), (20, 13), (21, 14), (21, 15), (21, 16)], 1),
    ('nb', [(14, 14), (15, 15), (16, 16), (16, 17)], [(14, 14), (15, 15), (16, 15), (17, 16)], [(14, 14), (15, 15), (15, 16), (15, 17)], 1),
]
def ironshell_ne(pose):
    """Round 2: head and pincers out past the far end, steady in the walk; no feelers. Round 6: the small head turned
    to face up-right along the walk diagonal like the mire beetle's (a 6 x 6 block, top-right corner forward, off-axis
    corners cut), tucked behind the dome's far upper-right end; the far jaw 2 thick at the root with a pale inner edge
    and a pale tip, hooking in, the near jaw its mirror across the diagonal (flip_diag); the eye up on the head's near
    edge (owner: it sat too low)."""
    f = Frame(I_NE6_W, 19 + I_NE6_T); fx, fy = I_NE6_FRONT
    f.part(at(I_NE6_HEAD, fx, fy))
    jaw = at(I_NE6_JAW, fx, fy)
    for pin in (jaw, flip_diag(jaw, fx + fy)): f.part(pin, ring=False)
    legs(f, [(n, *[[(x, y + I_NE6_T) for x, y in path] for path in ps], sx) for n, *ps, sx in I_NE_LEGS], pose, foot2=True)
    f.part(art(I_NE_SHELL, 2, 3 + I_NE6_T))
    return f.rows()

I_NE6_T = 2                       # spare rows on top for the jaws (round 7: 2)
I_NE6_W = 32                      # canvas width (was 37)
I_NE6_FRONT = (26, 2 + I_NE6_T)   # the head's front corner; walk line x + y = 28 through the dome's far end
I_NE6_HEAD = {(x - 5, y): c for y, r in enumerate(["..QQQQ",    # lit top edge
                                                    ".Qqqqq",
                                                    "Qqqqee",    # near eye, up on the near edge (round 5's sat on the bottom)
                                                    "qqqqqq",
                                                    "qqqqq.",
                                                    "qqqq.."]) for x, c in enumerate(r) if c != '.'}
I_NE6_JAW = {(-5, 0): 'Q', (-4, 0): 'Q', (-5, -1): 'Q', (-4, -1): 'Q', (-4, -2): 'Q', (-3, -2): 'Q', (-3, -3): 'Q',
             (-2, -3): 'Q', (-1, -3): 'Q', (0, -2): 'H'}
# round 7b (coordinator: scale to the Ironshell's own sheet, not the mire beetle's): far jaw rooted 2 thick on the
# head's upper-left side, flaring out and forward as a solid 2-thick staircase, then hooking down-in to the pale tip
# (no pale inner edge: at 45 deg it read as holes); the near jaw its mirror (flip_diag). Root spread 7.1 (round 6:
# 2.8), 8.5 across at the widest, reach 5.4 (SE 6.7), tips 2.8 apart with ground between.

I_SE_HOOK = ["QQ.....", "QQh....", ".QQQh..", "..QQQQh"]
I_SE_NEAR = art(I_SE_HOOK, 19, 15)
I_SE_FAR = art(["Q..", "QQ.", ".QQ", ".hQ", "h.."], 27, 12)

# =====================================================================================================================
# SIDE ('e'): the stand is the live drawing (REDO_SPR, kept as it is). The walk steps are new: the body rows of the
# stand with the legs redrawn as two triplets (A: legs 1, 3, 5 reach forward, 2, 4, 6 push back; B the other way),
# so the side walk ticks like the front/back walks. Feet stay on the stand's ground row.
# =====================================================================================================================
SIDE = {   # leg top row, leg roots (x), offsets per leg row for a reaching / pushing leg, 2 px feet
    'beetle': dict(top=8, roots=[3, 6, 9, 12, 15], fwd=[0, 1], bck=[-1, -2], foot2=False, ax=17, ay=6, tip='h'),
    'ironshell': dict(top=13, roots=[4, 7, 11, 16, 20, 23], fwd=[0, 1, 1], bck=[0, -1, -2], foot2=True, ax=30, ay=9, tip='H'),
}

def side_body(k):
    """The stand's rows above the legs, the closed pincer taken out (so a pose can draw its own)."""
    st, S = NB.side(k)['stand'], SIDE[k]
    g = [list(r) for r in st[:S['top']]]
    for y in range(S['ay'] - 1, S['ay'] + 2):
        for x in range(S['ax'], len(g[0])):
            if k == 'ironshell' or y != S['ay'] - 2: g[y][x] = '.'
    return [''.join(r) for r in g]

def side_frame(k, phase='stand', dx=0, pincer='closed', W_extra=0):
    """phase: 'stand' legs as the stand, 'A'/'B' a walk step, 'push' every leg pushing back (the lunge: the body goes
    forward dx, the feet stay about where they were)."""
    S = SIDE[k]; st = NB.side(k)['stand']; W = len(st[0]) + W_extra; top = S['top']; h = len(S['fwd'])
    f = Frame(W, top + h + 1)
    body = side_body(k)
    for y, r in enumerate(body):
        for x, c in enumerate(r):
            if c != '.': f.g[y][x + dx] = c
    for i, rx in enumerate(S['roots']):
        if phase == 'stand': offs = None
        elif phase == 'push': offs = S['bck']
        else: offs = S['fwd'] if (i % 2 == 0) == (phase == 'A') else S['bck']
        if offs is None:   # the stand's own legs
            continue
        px = {(rx + dx + o, top + j): 'q' for j, o in enumerate(offs)}
        fx, fy = rx + dx + offs[-1], top + h - 1; px[(fx, fy)] = 'Q'
        if S['foot2']: px[(fx - 1, fy)] = 'Q'
        for (x, y), c in px.items(): f.g[y][x] = c
    if phase == 'stand':
        for y in range(top, len(st)):
            for x, c in enumerate(st[y]):
                if c not in '.k': f.g[y][x + dx] = c
    ax, ay, tip = S['ax'] + dx, S['ay'], S['tip']
    for (x, y, c) in PINCERS_E[k][pincer]:
        f.g[ay + y][ax + x] = tip if c == 't' else c
    # the outline: clear the old black, rebuild it round every coloured pixel (rows() closes it)
    for y in range(f.h):
        for x in range(f.w):
            if f.g[y][x] == 'k':
                # keep inner black lines (between parts) that touch colour on both sides; drop loose ones
                n = [f.g[y + dy][x + dx2] for dx2, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))
                     if 0 <= x + dx2 < f.w and 0 <= y + dy < f.h]
                if all(c in '.k' for c in n): f.g[y][x] = '.'
    return f.rows()

def _pin(up, down, root='q'):
    """Pincer pixels from (dx, dy) lists; the last pixel of each prong is the pale tip 't'."""
    out = [(0, 0, root)]
    for prong in (up, down):
        for i, (x, y) in enumerate(prong): out.append((x, y, 't' if i == len(prong) - 1 else 'Q'))
    return out

PINCERS_E = {
    'beetle': {
        'closed': [(0, 0, 'q'), (1, 0, 'Q'), (2, 0, 't')],
        'open': _pin([(0, -1), (1, -1), (2, -2)], [(0, 1), (1, 1), (2, 2)]),
        'wide': _pin([(0, -1), (1, -2), (2, -2), (3, -3)], [(0, 1), (1, 2), (2, 2), (3, 3)]),
        'clamp': _pin([(0, -1), (1, -1), (2, 0), (3, 1)], [(0, 1), (1, 1), (2, 0), (3, -1)]),
    },
    'ironshell': {
        'closed': [(0, 0, 'Q'), (1, 0, 'Q'), (2, 0, 't')],
        'open': _pin([(0, -1), (1, -1), (2, -2), (3, -2)], [(0, 1), (1, 1), (2, 2), (3, 2)], 'Q'),
        'wide': _pin([(0, -1), (1, -2), (2, -2), (3, -3), (4, -3)], [(0, 1), (1, 2), (2, 2), (3, 3), (4, 3)], 'Q'),
        'clamp': _pin([(0, -1), (1, -1), (2, 0), (3, 1), (4, 1)], [(0, 1), (1, 1), (2, 0), (3, -1), (4, -1)], 'Q'),
    },
}

# =====================================================================================================================
# FRONT ('s') and BACK ('n') attacks: rebuilt from ns_beetles' own parts (shell, head, legs, feelers) so they are the
# approved walks' drawings exactly, with the body moved for the lunge and the pincers redrawn. The legs stay planted.
# Front: the lunge is toward us (body 1 row down); the frames have FRONT_PAD (2) extra rows under the stand's ground row for the
# pincers (anchor their feet FRONT_PAD rows higher than the canvas bottom). Back: the lunge is away from us (body
# 1 row up); 2 extra rows on top for that and the pincer tips; feet on the bottom row as the stand.
# =====================================================================================================================
def _sh(px, dx, dy): return {(x + dx, y + dy): c for (x, y), c in px.items()}

def _mand(half, x0, y0, mirror_w, tip):
    """Left pincer from (dx, dy, letter) and its mirror image: letter 't' = the pale tip."""
    px = {}
    for (x, y, c) in half:
        c = tip if c == 't' else c
        px[(x0 + x, y0 + y)] = c; px[(x0 + mirror_w - x, y0 + y)] = c
    return px

MAND_S = {   # left half, origin = the mandible block's top-left (beetle 7 wide, Ironshell 11 wide)
    'beetle': {
        'closed': [(0, 0, 'Q'), (1, 1, 'Q'), (2, 1, 't')],
        'open': [(0, 0, 'Q'), (0, 1, 'Q'), (1, 2, 't')],                       # swung apart (tips 3 px apart)
        'wide': [(0, 0, 'Q'), (-1, 1, 'Q'), (-2, 2, 't')],                     # widest, in the lunge
        'clamp': [(0, 0, 'Q'), (1, 1, 'Q'), (2, 2, 'Q'), (3, 2, 't')],         # snapped shut: the tips meet
    },
    'ironshell': {
        'closed': [(0, 0, 'Q'), (0, 1, 'Q'), (1, 1, 'h'), (1, 2, 'Q'), (2, 2, 'h'), (2, 3, 'Q'), (3, 3, 'h'), (4, 3, 't')],
        'open': [(0, 0, 'Q'), (0, 1, 'Q'), (1, 1, 'h'), (0, 2, 'Q'), (1, 2, 'h'), (1, 3, 'Q'), (2, 3, 't')],
        'wide': [(0, 0, 'Q'), (-1, 0, 'Q'), (-2, 1, 'Q'), (-1, 1, 'h'), (-2, 2, 'Q'), (-1, 2, 'h'), (-2, 3, 'Q'), (-1, 3, 't')],
        'clamp': [(0, 0, 'Q'), (0, 1, 'Q'), (1, 1, 'h'), (1, 2, 'Q'), (2, 2, 'h'), (2, 3, 'Q'), (3, 3, 'Q'), (3, 4, 'Q'),
                  (4, 4, 'Q'), (5, 4, 't')],
    },
}
FRONT_PAD = 2

def front_frame(k, dy=0, mand='closed'):
    if k == 'beetle':
        W, H = NB.BW, NB.BH; f = Frame(W, H + FRONT_PAD)
        L = NB._legs(NB.B_LEGS_S, W, 'stand')
        f.part(L['back']); f.part(L['mid'])
        f.part(art(NB.B_SHELL_S, 3, 1 + dy))
        f.part(L['front'])
        f.part(art(NB.B_HEAD_S, 6, 6 + dy))
        f.part(_mand(MAND_S[k][mand], 6, 8 + dy, 6, 'h'), ring=False)
        if mand == 'closed': f.put(7, 8 + dy, 'k'); f.put(11, 8 + dy, 'k')
        for sgn, x0 in ((-1, 6), (1, 12)):
            for p in ((x0, 5), (x0 + sgn, 4)): f.put(p[0], p[1] + dy, 'k')
            f.put(x0 + 2 * sgn, 3 + dy, 'Q')
    else:
        W, H = NB.IW, NB.IH; f = Frame(W, H + FRONT_PAD)
        L = NB._legs(NB.I_LEGS_S, W, 'stand', foot2=True)
        f.part(L['back']); f.part(L['mid'])
        f.part(art(NB.I_SHELL_S, 5, 1 + dy))
        f.part(L['front'])
        f.part(art(NB.I_HEAD_S, 10, 9 + dy))
        f.part(_mand(MAND_S[k][mand], 10, 12 + dy, 10, 'H'), ring=False)
        for sgn, x0 in ((-1, 11), (1, 19)):
            stalk = [(x0, 8), (x0 + sgn, 7), (x0 + sgn, 6), (x0 + 2 * sgn, 5)]
            tip = [(x0 + 3 * sgn, 4), (x0 + 3 * sgn, 3)]
            for (x, y) in stalk + tip: f.put(x + sgn, y + dy, 'k')
            f.put(tip[1][0], tip[1][1] - 1 + dy, 'k')
            for (x, y) in stalk + tip: f.put(x, y + dy, 'Q')
    return f.rows()

# BACK ('n'), round 3 (owner, Dec 13: "it doesn't make sense for the head to disappear from that angle"): the approved
# back walk's legs and dome (ns_beetles B/I_LEGS_N, B/I_SHELL_N) with a little of the head showing past the far (top)
# end of the dome and the two jaws past it, mirrored left/right about the body's middle. No feeler tips any more (the
# head and jaws replace them; feelers twitching beside the jaws read as jitter, as on the diagonals). Head and jaws are
# steady in the walk. Coordinates are body coords: y 0 = the dome's top row, so the head and jaws have negative y; the
# frame is padded on top and trimmed to the common empty rows of its group (walk, or attack), feet on the bottom row.
HEAD_N = {   # the head's top rows, behind the dome's far edge (its last row sits under the dome's outline): only
    # a little shows (beetle 1 row, Ironshell 2), the jaws just past it
    'beetle': (7, ["qQQQq", "qqqqq"]),
    'ironshell': (11, [".QQQQQQQ.", "QqQQQQQqQ", "qqqqqqqqq"]),
}
JAW_N = {   # left jaw (x, y, letter), y up from the dome top; the right one is its mirror. 't' = the pale tip.
    # closed: off the head's corner hooking in, tips a pixel apart; open/wide: swung out; clamp: snapped shut in a bar
    'beetle': {'closed': [(7, -3, 'Q'), (8, -4, 't')],
               'open': [(7, -3, 'Q'), (6, -4, 't')],
               'wide': [(7, -3, 'Q'), (6, -3, 'Q'), (5, -4, 't')],
               'clamp': [(7, -3, 'Q'), (8, -3, 'Q'), (9, -3, 't')]},
    'ironshell': {'closed': [(11, -4, 'Q'), (12, -4, 'h'), (12, -5, 'Q'), (13, -5, 'Q'), (14, -5, 't')],
                  'open': [(11, -4, 'Q'), (12, -4, 'h'), (10, -5, 'Q'), (11, -5, 't')],
                  'wide': [(11, -4, 'Q'), (10, -4, 'Q'), (9, -5, 'Q'), (10, -5, 'h'), (9, -6, 't')],
                  'clamp': [(11, -4, 'Q'), (12, -4, 'Q'), (13, -4, 'Q'), (14, -4, 'Q'), (15, -4, 't')]},
}
TOP_N = 9   # spare rows on top while building (trimmed after)

def back_raw(k, pose='stand', up=0, jaw='closed'):
    """One back frame before trimming: legs as the approved walk's pose (planted), the body (head, jaws, dome) moved
    `up` rows for the lunge."""
    big = k == 'ironshell'
    W, H = (NB.IW, NB.IH) if big else (NB.BW, NB.BH)
    legset, shell, sx = (NB.I_LEGS_N, NB.I_SHELL_N, 5) if big else (NB.B_LEGS_N, NB.B_SHELL_N, 3)
    f = Frame(W, H + TOP_N); P = TOP_N; top = 1 + P - up          # top = the dome's top row in the frame
    L = NB._legs(legset, W, pose, foot2=big)
    hx, hrows = HEAD_N[k]
    f.part(art(hrows, hx, top - len(hrows)))            # its last row under the dome's outline
    f.part(_mand([(x, y, c) for x, y, c in JAW_N[k][jaw]], 0, top, W - 1, 'H' if big else 'h'), ring=False)
    f.part(_sh(L['front'], 0, P)); f.part(_sh(L['mid'], 0, P))
    f.part(art(shell, sx, top))
    f.part(_sh(L['back'], 0, P))
    return f.rows()

def trimmed(frames):
    """Drop the empty rows on top that every frame of the group shares (so they keep one anchor: feet at the bottom)."""
    n = min(next(i for i, r in enumerate(g) if set(r) != {'.'}) for g in frames)
    return [g[n:] for g in frames]

def back_walk(k):
    st, a, b = trimmed([back_raw(k, p) for p in ('stand', 'A', 'B')])
    return {'stand': st, 'A': a, 'B': b}

def back_bites(k):
    fr = trimmed([back_raw(k, 'stand', 0, 'open'), back_raw(k, 'stand', 1, 'wide'), back_raw(k, 'stand', 1, 'clamp'),
                  back_raw(k, 'stand', 1, 'closed')])
    return dict(zip(('wind', 'smear', 'hit', 'rec'), fr))

# =====================================================================================================================
# VIEWS and BITES
# =====================================================================================================================
DIAG = {'beetle': (beetle_se, beetle_ne), 'ironshell': (ironshell_se, ironshell_ne)}

def padded(fn):
    """A diagonal frame with 1 spare column each side, its outline closed again (feet and feeler clubs that touched
    the canvas edge get their black edge)."""
    def g(pose):
        rows = fn(pose); f = Frame(len(rows[0]) + 2, len(rows))
        for y, r in enumerate(rows):
            for x, c in enumerate(r): f.g[y][x + 1] = c
        return f.rows()
    return g

def walk_views(k):
    se_, ne_ = map(padded, DIAG[k]); v = {}
    st = NB.side(k)['stand']
    v['e'] = {'stand': st, 'walk': [st, side_frame(k, 'A'), st, side_frame(k, 'B')]}
    for d, fn in (('se', se_), ('ne', ne_)):
        st = fn('stand'); v[d] = {'stand': st, 'walk': [st, fn('A'), st, fn('B')]}
    for d, fr in (('s', NB.S_FRAMES[k]), ('n', back_walk(k))):
        v[d] = {'stand': fr['stand'], 'walk': [fr['stand'], fr['A'], fr['stand'], fr['B']]}
    return v

VIEWS = {k: walk_views(k) for k in MOBS}

E_EXTRA = 5   # side attack frames are this much wider than the stand (lunge + open pincers); anchored on the left
BITES = {k: {
    'e': {'wind': side_frame(k, 'stand', 0, 'open', E_EXTRA), 'smear': side_frame(k, 'push', 1, 'wide', E_EXTRA),
          'hit': side_frame(k, 'push', 2, 'clamp', E_EXTRA), 'rec': side_frame(k, 'stand', 1, 'closed', E_EXTRA)},
    's': {'wind': front_frame(k, 0, 'open'), 'smear': front_frame(k, 1, 'wide'), 'hit': front_frame(k, 1, 'clamp'),
          'rec': front_frame(k, 1, 'closed')},
    'n': back_bites(k),
} for k in MOBS}

def _mob_t(k):
    import json
    s = open(os.path.join(NB.ROOT, 'js', 'data', 'sprites.js')).read()
    a = s.index('const MOB_POSES=') + 16
    return json.JSONDecoder().raw_decode(s[a:])[0][k]['t']
BITE_T = {k: _mob_t(k) for k in MOBS}   # wind, smear, hit, rec seconds (the live MOB_POSES timings)

# =====================================================================================================================
# PREVIEWS (x6, nearest pixel, exact colours, true timings) in /tmp/wp/beetles/. Only when run as a script.
# =====================================================================================================================
OUT = '/tmp/wp/beetles'
ORDER = [('e', False), ('se', False), ('s', False), ('se', True), ('e', True), ('ne', True), ('n', False), ('ne', False)]
BEAT = 170

def _W():
    import ns_wolves as W
    return W

def _img(w, h):
    from PIL import Image
    return Image.new('RGB', (w, h), _W().GROUND)

def turntable(k, path):
    """The 8 standing frames in a row (E, SE, S, SW, W, NW, N, NE) at x6, the same row at x1 under it."""
    from PIL import Image
    W = _W(); fr = [(VIEWS[k][d]['stand'], f) for d, f in ORDER]
    gap = 5; Wd = gap + sum(len(r[0]) + gap for r, _ in fr); H = max(len(r) for r, _ in fr) + 4; base = H - 3
    im = _img(Wd, H); x = gap
    for rows, fl in fr:
        w = len(rows[0]); W.shadow(im, x + w // 2, base, max(4, w // 3))
        W.paste(im, rows, PALS[k], x, base - len(rows) + 2, fl); x += w + gap
    big = im.resize((im.width * 6, im.height * 6), Image.NEAREST)
    out = Image.new('RGB', (big.width, big.height + im.height + 6), W.GROUND)
    out.paste(big, (0, 0)); out.paste(im, (gap, big.height + 3)); out.save(path)

def compass(k, path, scale=6):
    """8 directions walking their 4-beat loops at 170 ms on a 3 x 3 grid round an empty centre."""
    W = _W()
    cells = {'nw': (0, 0), 'n': (1, 0), 'ne': (2, 0), 'w': (0, 1), 'e': (2, 1), 'sw': (0, 2), 's': (1, 2), 'se': (2, 2)}
    src = {'nw': ('ne', True), 'w': ('e', True), 'sw': ('se', True)}
    cw = max(len(VIEWS[k][d]['stand'][0]) for d in VIEWS[k]) + 6
    ch = max(len(VIEWS[k][d]['stand']) for d in VIEWS[k]) + 5
    frames = []
    for i in range(4):
        im = _img(cw * 3, ch * 3)
        for d, (gx, gy) in cells.items():
            v, fl = src.get(d, (d, False))
            g = VIEWS[k][v]['walk'][i]; w, h = len(g[0]), len(g)
            cx, base = gx * cw + cw // 2, gy * ch + ch - 3
            W.shadow(im, cx, base, max(4, w // 3)); W.paste(im, g, PALS[k], cx - w // 2, base - h + 2, fl)
        frames.append(im)
    W.save_gif(frames, path, scale, BEAT)

def loop(k, path, scale=6):
    """Walking an oval: side view within 22 deg of flat, front/back past 68, the diagonals between; 50 ms a GIF
    frame, the walk beat 170 ms (as the wolf pilot's loop)."""
    W = _W(); big = k == 'ironshell'
    Wd, H = (190, 130) if big else (150, 100); cx, cy = Wd // 2, H // 2 + 6; rx, ry = Wd // 2 - 20, H // 2 - 22
    frames, dt, n = [], 50, 200 if big else 160
    for i in range(n):
        t = 2 * math.pi * i / n
        x, y = cx + rx * math.cos(t), cy + ry * math.sin(t)
        dx, dy = -rx * math.sin(t), ry * math.cos(t)
        a = math.degrees(math.atan2(abs(dy), abs(dx))); beat = (i * dt // BEAT) % 4; flip = dx < 0
        if a < 22: v = 'e'
        elif a < 68: v = 'se' if dy > 0 else 'ne'
        else: v, flip = ('s' if dy > 0 else 'n'), False
        g = VIEWS[k][v]['walk'][beat]
        im = _img(Wd, H); w, h = len(g[0]), len(g); X, Y = int(round(x)), int(round(y))
        W.shadow(im, X, Y, max(4, w // 3)); W.paste(im, g, PALS[k], X - w // 2, Y - h + 2, flip)
        frames.append(im)
    W.save_gif(frames, path, scale, dt)

def attacks(k, path, scale=6):
    """side | front | back: stand 0.6 s -> wind -> smear -> hit -> rec -> stand 0.3 s, true timings. Side frames
    anchored on the left (as the stand), front/back centred; every view's feet on one ground line."""
    W = _W()
    seq = [('stand', 600)] + list(zip(('wind', 'smear', 'hit', 'rec'), [int(t * 1000) for t in BITE_T[k]])) + [('stand', 300)]
    get = lambda v, key: VIEWS[k][v]['stand'] if key == 'stand' else BITES[k][v][key]
    pad = lambda v, key: FRONT_PAD if (v == 's' and key != 'stand') else 0
    cols = ['e', 's', 'n']
    widths = [max(len(get(v, key)[0]) for key, _ in seq) for v in cols]
    hmax = max(len(get(v, key)) - pad(v, key) for v in cols for key, _ in seq)
    gap = 8; H = hmax + 6 + FRONT_PAD; Wd = gap + sum(w + gap for w in widths); base = H - 3 - FRONT_PAD
    frames, durs = [], []
    for key, d in seq:
        im = _img(Wd, H); x = gap
        for v, w in zip(cols, widths):
            rows = get(v, key); fw = len(rows[0]); sw = len(VIEWS[k][v]['stand'][0])
            W.shadow(im, x + (sw // 2 if v == 'e' else w // 2), base, max(4, sw // 3))
            x0 = x if v == 'e' else x + (w - fw) // 2
            W.paste(im, rows, PALS[k], x0, base - (len(rows) - pad(v, key)) + 2)
            x += w + gap
        frames.append(im); durs.append(d)
    W.save_gif(frames, path, scale, durs)
    return frames

def strip(frames, path, scale=4):
    from PIL import Image
    s = Image.new('RGB', (frames[0].width, frames[0].height * len(frames)))
    for i, f in enumerate(frames): s.paste(f, (0, i * f.height))
    s.resize((s.width * scale, s.height * scale), Image.NEAREST).save(path)

def _checks():
    """Every frame rectangular and its outline closed (ns_beetles.check), feeler/pincer tips at the top row aside."""
    bad = []
    for k in MOBS:
        allf = [(d, 'walk%d' % i, g) for d in VIEWS[k] for i, g in enumerate(VIEWS[k][d]['walk'])]
        allf += [(d, key, g) for d in BITES[k] for key, g in BITES[k][d].items()]
        for d, key, g in allf:
            assert all(len(r) == len(g[0]) for r in g), (k, d, key)
            b = NB.check(g)
            if b: bad.append((k, d, key, b[:4]))
    return bad

# =====================================================================================================================
# MODEL SHEET (round 7, owner Dec 13 22:51: "do the little line thing ... like for the rats"): every standing view side
# by side at one scale, feet on one ground line, guide lines across all of them at the approved SE view's shell top,
# pincer tip, belly and feet rows, and on each view its two pincers measured: root-to-root (yellow, how far apart they
# start), tip-to-tip (red, the gap they close on), and under the view the length / spread / tip gap / bend numbers.
# =====================================================================================================================
def _pale(c): return c in 'hHt'

def pincer_px(k, d):
    """The standing view's pincers as prongs [(pixels in frame coords, root, tip)], before any mirroring."""
    big = k == 'ironshell'
    def prong(px, root):
        tips = [p for p, c in px.items() if _pale(c)]
        tip = max(tips or list(px), key=lambda p: (p[0] - root[0]) ** 2 + (p[1] - root[1]) ** 2)
        return (set(px), root, tip)
    sh = lambda px: {(x + 1, y): c for (x, y), c in px.items()}          # the diagonals' 1-column padding
    if d == 'se':
        near, far = (I_SE_NEAR, I_SE_FAR) if big else (B_SE_NEAR, B_SE_FAR)
        return [prong(sh(near), min(sh(near))), prong(sh(far), min(sh(far), key=lambda p: (p[1], p[0])))]
    if d == 'ne':
        (fx, fy), rel = (I_NE6_FRONT, I_NE6_JAW) if big else (B_NE6_FRONT, B_NE6_JAW)
        jaw = sh(at(rel, fx, fy)); other = flip_diag(at(rel, fx, fy), fx + fy); other = sh(other)
        # root = the jaw pixel furthest back along the walk (lowest x - y), i.e. where it leaves the head
        rt = lambda px: min(px, key=lambda p: (p[0] - p[1], -p[1]))
        return [prong(jaw, rt(jaw)), prong(other, rt(other))]
    if d == 'e':
        S = SIDE[k]; px = {(S['ax'] + x, S['ay'] + y): c for x, y, c in PINCERS_E[k]['closed']}
        return [prong(px, (S['ax'], S['ay']))]
    if d == 's':
        (x0, y0, mw) = (10, 12, 10) if big else (6, 8, 6)
        half = MAND_S[k]['closed']
        L = {(x0 + x, y0 + y): c for x, y, c in half}; R = {(x0 + mw - x, y0 + y): c for x, y, c in half}
        return [prong(L, (x0, y0)), prong(R, (x0 + mw, y0))]
    if d == 'n':
        raw = back_raw(k); cut = len(raw) - len(VIEWS[k]['n']['stand']); top = 1 + TOP_N - cut
        Wd = len(raw[0]); half = JAW_N[k]['closed']
        L = {(x, top + y): c for x, y, c in half}; R = {(Wd - 1 - x, top + y): c for x, y, c in half}
        return [prong(L, (half[0][0], top + half[0][1])), prong(R, (Wd - 1 - half[0][0], top + half[0][1]))]

def pincer_numbers(k, d):
    """Length (straight root -> tip distance), spread (root to root) and tip gap (tip to tip)
    in px, bend = how far the prong bows off the straight root->tip line (0 = a straight rod)."""
    pr = pincer_px(k, d)
    def bend(px, a, b):
        (x0, y0), (x1, y1) = a, b; L = math.hypot(x1 - x0, y1 - y0) or 1
        return max(abs((x1 - x0) * (y0 - y) - (x0 - x) * (y1 - y0)) / L for x, y in px)
    lens = [round(math.hypot(t[0] - r[0], t[1] - r[1]), 1) for _, r, t in pr]
    out = {'len': lens, 'bend': [round(bend(*p), 1) for p in pr]}
    if len(pr) == 2:
        (_, r1, t1), (_, r2, t2) = pr
        out['spread'] = round(math.hypot(r1[0] - r2[0], r1[1] - r2[1]), 1)
        out['gap'] = round(math.hypot(t1[0] - t2[0], t1[1] - t2[1]), 1)
    return out

def modelsheet(k, path, scale=6):
    from PIL import Image, ImageDraw
    W = _W(); fr = [(d, VIEWS[k][d]['stand'], fl) for d, fl in ORDER]
    gap = 7; Wd = gap + sum(len(r[0]) + gap for _, r, _ in fr); H = max(len(r) for _, r, _ in fr) + 4; base = H - 2
    im = _img(Wd, H); x = gap; spots = []
    for d, rows, fl in fr:
        y0 = base - len(rows) + 1; W.paste(im, rows, PALS[k], x, y0, fl); spots.append((d, rows, fl, x, y0)); x += len(rows[0]) + gap
    lab = 30; big = im.resize((Wd * scale, H * scale), Image.NEAREST)
    sheet = Image.new('RGB', (big.width + 70, big.height + lab), W.GROUND)   # 70 px on the right for the line names
    sheet.paste(big, (0, 0)); dr = ImageDraw.Draw(sheet)
    c = lambda X, Y: (X * scale + scale // 2, Y * scale + scale // 2)
    # guide lines from the approved SE view: shell top, pincer tip, belly (lowest dome row), feet
    _, rows, fl, sx, sy = next(s for s in spots if s[0] == 'se' and not s[2])
    dome = [y for y, r in enumerate(rows) if 'C' in r]
    tipy = max(t[1] for _, _, t in pincer_px(k, 'se'))
    for name, Y, col in (('shell top', sy + dome[0], (60, 90, 150)), ('pincer tip', sy + tipy, (170, 60, 60)),
                         ('belly', sy + dome[-1], (90, 110, 80)), ('feet', base, (70, 80, 60))):
        yy = Y * scale + scale // 2; dr.line([(0, yy), (sheet.width, yy)], fill=col, width=1)
        dr.text((sheet.width - 62, yy - 11 if name != 'feet' else yy + 1), name, fill=col)   # labels at the right end
    for d, rows, fl, x0, y0 in spots:
        w = len(rows[0]); m = (lambda X: w - 1 - X) if fl else (lambda X: X)
        pr = pincer_px(k, d)
        for px, r, t in pr:   # outline each prong's pixels thinly so the shape reads apart from the head
            for (X, Y) in px:
                a = ((x0 + m(X)) * scale, (y0 + Y) * scale); dr.rectangle([a, (a[0] + scale - 1, a[1] + scale - 1)], outline=(230, 200, 90))
        if len(pr) == 2:
            (_, r1, t1), (_, r2, t2) = pr
            dr.line([c(x0 + m(r1[0]), y0 + r1[1]), c(x0 + m(r2[0]), y0 + r2[1])], fill=(250, 220, 60), width=2)
            dr.line([c(x0 + m(t1[0]), y0 + t1[1]), c(x0 + m(t2[0]), y0 + t2[1])], fill=(230, 40, 60), width=2)
        n = pincer_numbers(k, d); name = {'e': 'E', 'se': 'SE', 's': 'S', 'ne': 'NE', 'n': 'N'}[d]
        name = {'SE': 'SW', 'E': 'W', 'NE': 'NW'}[name] if fl else name
        txt = '%s reach %s bend %s' % (name, '/'.join(map(str, n['len'])), '/'.join(map(str, n['bend'])))
        txt2 = ('spread %.1f  gap %.1f' % (n['spread'], n['gap'])) if 'spread' in n else 'one pincer side-on'
        dr.text((x0 * scale, big.height + 2), txt, fill=(20, 24, 18)); dr.text((x0 * scale, big.height + 15), txt2, fill=(20, 24, 18))
    out = Image.new('RGB', (sheet.width, sheet.height + H + 4), W.GROUND)
    out.paste(sheet, (0, 0)); out.paste(im, (0, sheet.height + 2)); out.save(path)

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for b in _checks(): print('open outline', b)
    for k in MOBS:
        modelsheet(k, os.path.join(OUT, 'modelsheet-%s.png' % k))
        print(k, 'pincers', {d: pincer_numbers(k, d) for d in ('e', 'se', 's', 'ne', 'n')})
        turntable(k, os.path.join(OUT, 'turntable-%s.png' % k))
        compass(k, os.path.join(OUT, 'compass-%s.gif' % k))
        loop(k, os.path.join(OUT, 'loop-%s.gif' % k))
        strip(attacks(k, os.path.join(OUT, 'attacks-%s.gif' % k)), os.path.join(OUT, 'attacks-strip-%s.png' % k))
        print(k, {v: '%dx%d' % (len(VIEWS[k][v]['stand'][0]), len(VIEWS[k][v]['stand'])) for v in VIEWS[k]},
              {v: {key: '%dx%d' % (len(f[0]), len(f)) for key, f in BITES[k][v].items()} for v in BITES[k]})
    print('wrote previews to', OUT)
