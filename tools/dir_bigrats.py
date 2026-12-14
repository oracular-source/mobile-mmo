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
- Round 4 research (owner, Dec 13: "it looks like a different animal in every single pass"; technique only, our design
  unchanged): SLYNYRD Pixelblog 55 (rough every direction in one scene and measure them against each other; hold limb
  thickness and length the same in every view, one pixel changes the look; play all views as a rotation to catch
  errors) and a Pixel Joint 8-direction thread (rebuild rather than patch; shift paired parts by depth only).
  Taken: (1) ONE model sheet measured off the approved side drawing, every view built from those numbers (below);
  (2) limbs identical everywhere: 1 px legs, 1 leg row + 1 foot row, every foot 1 px on one ground row; (3) the 8-view
  model sheet with guide lines (ear top, back, belly, feet) checked before finishing.
- Round 5 (owner, Dec 13), no new research: Gnawbone side walk studied frame by frame at 10x (stand, A, stand, B):
  legs rebuilt as his diagonal views' legs (near 2 px 'd' + 'pp' foot, far 1 px 'D' + 'P' foot, solid from body to
  foot), his side tail redrawn as his other views' upright bone with the tail wrapped round it, swinging with the walk;
  only his two buck teeth kept. Big rat / Pale Rat bites rebuilt on the walk's own drawings (BRAT_SIDE_BITE,
  brat_front5, brat_back): head arched back on the wind, two big teeth and a small red mouth on smear / hit.
- Round 6 (owner, Dec 13 22:29), no new research: (1) Old Gnawbone's face "a little bit fat" in E / W and SE / SW:
  slimmed by one row (side: the chin row under the buck teeth is gone, GNAW_E_HEAD and so his W head, walk and the
  closed bite heads; SE / SW: the full-width cheek row under the eyes is gone, GNAW_SE_HEAD / GNAW_SW_HEAD). Teeth,
  eyes, scar on his right eye, torn left ear unchanged; N / S / NE / NW and his open bite heads untouched. (2) Big rat
  / Pale Rat bites ("looks like the rat's spitting"; Gnawbone's looks good) rebuilt as Gnawbone's: side = head up a
  row with the jaw dropped (red wedge INSIDE the mouth behind the hanging teeth, held through smear), then down a row
  shut (hit), then the walk head (rec), no forward lunge; front = crouch with narrowed eyes (wind), body up and paws
  braced with the teeth hanging over a V-shaped open mouth (smear), teeth bitten short (hit), walk (rec); back = head
  and rump drop (wind), head thrust up 2 rows with the nose over the teeth and red mouth (smear), shut (hit), settling
  (rec). Walk head size, pink ears and yellow incisors every frame; frame sizes unchanged (side 34 x 15, front 25 x 15,
  back 25 x 18). Small rats (dir_smallrats.py) unchanged.
- Round 7 (owner, Dec 13 22:51: "a little slimmer on the left and right ... make the head a little bit less fat ...
  southeast, southwest and south ... pretty skinny"), no new research: his side head measured against SE (fill rows,
  ear top -> eye 6, eye -> jaw bottom 5, nose 2 rows under the eye, snout top stepping down 1 row per column). E / W
  were ear -> eye 7, eye -> jaw 5 with the jaw running straight into the chest. Now GNAW_E_HEAD (and so his W head,
  walk, stand, closed and open bite heads, BITES['gnaw']['w'] too): one skull row out (ear -> eye 6, GNAW_HEAD_DY 7 -> 6),
  the cheek row under the eye merged into the nose row (eye -> jaw 4, the nose the lowest, most forward point of a
  snout that narrows 1 px per row), and a cut under the jaw (',' in a head grid clears pixels in swap_head) so the chin
  ends short behind the buck teeth with outline between jaw and throat. Open heads (wind / smear) built on the same
  rows. Teeth, eye, scar through his right eye, torn left ear, ear size, body, legs, tail, bite motion and
  S / SE / SW / N / NE / NW unchanged. Before / after: /tmp/wp/r7/gnaw-heads.png.
- Round 8 (owner, Dec 13 23:14: "you gotta connect his chin ... it looks like a second mouth almost"), no new
  research: round 7's cut under the jaw (',' clearing the throat under the chin) left the chin as a small lower-lip
  island with black outline behind and under it, a second mouth under the real one. GNAW_E_HEAD's last rows now: the
  mouth line 3 px (was 4) running into the teeth, the chin row filled back to the throat, and the clear row starting
  one column behind it, so the underside is one outline from behind the buck teeth sloping down into the chest, as
  his S / SE chin. Every E / W frame takes it (walk, stand, closed bites, BITES['gnaw']['w']); the open heads were
  already continuous. Round 7's slimmer head (ear -> eye 6, eye -> jaw 4, tapered snout), teeth, eye, scar, torn ear,
  body, legs, tail and bite motion unchanged. Before / after: /tmp/wp/r8/gnaw-chin.png.
Round 1-3 notes: diagonals keep the side view's colours, spikes, scars and leg length; the head is a cone pointing down-right
(SE) with both eyes on a line across the cone, a lit ridge, the pink nose at the tip and (brat) the yellow teeth under
it; from up-right (NE) only the back of the skull, both ears and a pink nose tip past the cheek (no face).

MODEL SHEET (fill pixels before the outline; the same in every view so he never looks like a new animal)
- Big tunnel rat, ROUND 4 MODEL SHEET (fill pixels, from today's side drawing; frames side 31 x 13, front/back
  25 x 15, diagonals 31 / 32 x 14): body rump-to-neck 16 long x 8 tall + a bristle row (diagonals: 13 across, same
  height, far end 1-2 rows higher); head 9 long x 8 tall (ears 2 + skull 6) in side and diagonals (side was 7 x 7,
  round 3's diagonal 14 x 10); ear = one 2 x 2 stamp everywhere; eye 1 px, nose 1 px, incisors 2 x 2; legs 1 px wide,
  2 rows (leg + foot), 4 feet of 1 px on one ground row (side pairs 3 apart with 7 between, diagonals 3 apart with 6
  between); tail 4 px. Colours: lit back 'A', flank 'a', belly 'd', bristles 'a', mangy patch 'mm' on his RIGHT
  shoulder, flank scar 'S', red eyes 'e', pink ears / nose / feet / tail, yellow incisors 'y' that always show. The
  side bites' closed poses (hit, rec) carry the same head; the reared open-mouth poses (wind, smear) still have the
  old smaller head.
- Old Gnawbone (side 48 x 23, front/back 37 x 25, diagonals 44 / 42 x 25): a hunched, spiky hump (light 'A' spikes),
  scars 'S' across his back, a scar through his RIGHT eye, his LEFT ear torn (notched), short stubby legs, and his
  bone (pale 'w'/'W') curled in his tail on his right hip. Round 4 (owner, Dec 13): his teeth show ALL the time
  (walk, stand and every bite frame, in every view where the mouth shows: side, diagonals, front): two big amber buck
  teeth 'i' under the nose (3 rows, a dark amber line 'j' between them) and sharp amber teeth along the mouth (upper
  ones over the black mouth line, lower ones under it, interlocking); amber, never the bone's pale yellow. No angry
  brows on the bite frames (removed round 4). Side walk feet: each leg moves as one piece, diagonal pairs take turns
  stepping forward, feet never cross or touch (round 4 fix of round 3's clipping).
- Which side his marks are on (Gnawbone): right eye scarred, left ear torn, bone on the right. Side 'e' (we see his
  right side) is today's picture (eye scar). Front 's': today's approved front with the brow scar moved from our right
  to our left (it was on his left, the side view has it on his right; the side view is the one players see most).
  Back 'n': today's approved back (torn ear on our left = his left). 'w', 'sw', 'nw' are drawn with the marks where
  his right / left really are, then mirrored (as Old Scar in dir_wolf3).

Walk: 4 beats at the game's 1/6 s (previews 170 ms). Side: today's frames (brat: stand, step, stand, step, with the
tail tip now swinging up / down; Gnawbone: stand, step, stand, step2 as today). Front/back: tools/ns_rats.py
S_FRAMES / N_FRAMES unchanged (Gnawbone deboned as js/data/mob_ns.js). Brat diagonals (round 4): as the
side walk: [stand, step, stand, step], each leg pair spread a pixel apart on the step, the tail tip swinging.
Gnawbone diagonals: [stand, A, stand, B], A = near fore + far hind lifted a row, B = the other pair.
Bites, round 6 (big rat / Pale Rat): see BRAT_SIDE_BITE (the walk's body and model-sheet head in every frame; wind /
smear = head up a row, jaw open as Gnawbone's, hit = head down a row shut, rec = the walk; side frames 34 x 15, all
on the walk's ground row, 'by' 0). Gnawbone, and the older notes:
Bites (MOB_POSES t for both rats: wind 0.32 s, smear 0.06, hit 0.15, rec 0.12): side = today's MOB_POSES side bites
(owner-approved: head reared back with the mouth open, then the lunge) with Gnawbone's two incisors added to the open
mouth; front = crouch with ears pinned (wind), body up a row, front paws braced out and the jaws open in a V with
upper and lower incisors (smear), jaws clamped on the incisors (hit), settling (rec); back = rump drops and head
tucks (wind), head and neck thrust up past the shoulders with the open jaw tips showing (smear), snapped shut (hit),
settling (rec). Feet never leave their row; the body never moves backwards.

python3 tools/dir_bigrats.py      -> previews in /tmp/wp/bigrats/ (turntable, compass, loop, bites per mob,
                                     modelsheet-brat.png: the 8 brat views on one ground line with guide lines)
import dir_bigrats as D; D.VIEWS['gnaw']['se']['walk'][1] / D.BITES['brat']['s']['smear'] -> rows."""
import json, math, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ns_rats as R
import ns_wolves as W

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
MOBS = ('brat', 'palerat', 'gnaw')
BODY_OF = {'brat': 'brat', 'palerat': 'brat', 'gnaw': 'gnaw'}
# ns_rats palettes + 'r' (inside of the mouth, as MOB_POSES) + 'i' (Gnawbone's incisors, only in an open bite).
PALS = {k: dict(R.PALS[k], r='#7a1a22', i='#c99a4a', j='#7a5626') for k in MOBS}   # j: the line between his buck teeth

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
# Gnawbone's side pictures in the game were replaced by this tool's own output in v0.428 (W5), so his drafts build from
# the frozen v0.421 copy (tools/data/gnaw_side_v0421.json); everything else still reads the live sprites.js.
_GNAW_OLD = json.load(open(os.path.join(ROOT, 'tools', 'data', 'gnaw_side_v0421.json')))
def _spr(key):
    if key in _GNAW_OLD: return _GNAW_OLD[key]
    return json.loads(re.search(r'\n  %s:(\[.*?\]),\n' % key, _SRC).group(1))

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
    "....ppp............",
    "...pPkPp..ppp......",
    "...pPPPp.pPPPp.....",
    "....pPp..pPPPp.....",
    "....aAAAAApPpAAA...",
    "...aAAAAAAAASAAAA..",
    "..aaAAAAAAAAAeAAAA.",
    "aaaaaaaAAAAAaSAAApp",
    "aaaaaaaaadddddkiji.",
    "aaaaaaaaadddkkkiji.",
    "aaaaaaaaaaddddkiji.",
    "aaaaaaaaaa,,,,,,,,,",
]
GNAW_E_HEAD_OPEN = [r.ljust(19, '.') for r in GNAW_E_HEAD[:8]] + [
    "aaaaaaaaaaaaaddiji.",
    "aaaaaaaaaaaaarriji.",
    "aaaaaaaaaaaarrrikk.",
    "aaaaaaaaaaadrrrk...",
    "aaaaaaaaaddddk.....",
    "aaaaaaaa,,,,,,.....",
]
GNAW_E_HEAD_BITE = list(GNAW_E_HEAD)
# W5b (owner, Dec 14: facing east, biting, "for a moment he looked like he had no eye"). The red eye 'e' (#ff2a20) is
# about as bright as the mid-brown 'A' round it and the pink brow scar 'S' above / below it, so once the head rears,
# drops 3 px on the hit and lunges, the lone red pixel smears into the scar line in the tunnel's dark. Every bite head
# gets a dark socket pixel ('d') just behind the eye (head (12, 6)), so it reads as an eye on every beat; the scar and
# everything else are unchanged. His own left bites (W) take it too through _gnaw_w_head. Stand / walk unchanged.
def _eye_socket(h):
    h = list(h); r = h[6]; assert r[13] == 'e' and r[12] == 'A'
    h[6] = r[:12] + 'd' + r[13:]; return h
GNAW_E_HEAD_OPEN, GNAW_E_HEAD_BITE = _eye_socket(GNAW_E_HEAD_OPEN), _eye_socket(GNAW_E_HEAD_BITE)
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
GNAW_HEAD_DX, GNAW_HEAD_DY = 13, 6   # the eye inside the head grids (round 7: a skull row less, was 13, 7)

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
            if c == ',': g[y0 + j][x0 + i] = '.'     # round 7: ',' clears (the cut under his jaw)
            elif c != '.': g[y0 + j][x0 + i] = c
    return reoutline(S(g), 30)

# Gnawbone's side walk. Round 3 slid only the feet along the ground row under legs that stayed put; round 4 moved
# whole 1 px legs but kept today's leg tops in the belly row (forked stubs at the front: "his front two legs still
# clip weirdly"). Round 5 (owner, Dec 13), studied frame by frame at 10x: the belly row under the body is cleared and
# every leg is redrawn as ONE solid piece as his diagonal views' legs: near legs 2 px wide ('dd' x 2 rows, 'pp' foot),
# far legs 1 px and darker ('D' x 2 rows, 'P' foot), straight down from the body (row 18) to one ground row (21).
# Diagonal pairs: step A the near hind and far fore reach a pixel forward while the far hind and near fore push a pixel
# back; step B the other way round. In each pair the near and far leg never swap order, so feet never meet or pass
# (always at least one outline column between them), and the hind pair stays clear of the bone and tail.
GNAW_SIDE_LEGS = {'nh': (11, 2), 'fh': (17, 1), 'ff': (25, 1), 'nf': (30, 2)}   # stand: left column, width
GNAW_SIDE_STEP = {None: {}, 'A': {'nh': 1, 'ff': 1, 'fh': -1, 'nf': -1}, 'B': {'nh': -1, 'ff': -1, 'fh': 1, 'nf': 1}}

def gnaw_side_tail(g, tail=0, top=12):
    """Round 5 (owner, Dec 13: the side tail "isn't animated and looks different" from his other views' tail, which he
    loves): the same bone and tail as the diagonal / front views (ns_rats.bone_v standing up, the 1 px pink tail line
    from the base of the rump wrapping round it), behind his rump, swinging a pixel back / forward with the walk
    (tail -1 on step A, +1 on step B, as gnaw_se). Drawn on its own layer under the body (the body's outline stays)."""
    b = R.blank(g); bx = 3 + tail
    R.bone_v(b, bx, top)
    R.line(b, [(10, top + 5), (bx + 2, top + 4), (bx + 1, top + 3)], 'P')
    R.put(b, [(bx, top + 3), (bx - 1, top + 3), (bx - 1, top + 4)], 'P')
    return R.over(R.outline(b), g)

def gnaw_side(stand, step=None, tail=0, legs=True):
    """One side frame: today's body and the round 2 head, the old tail / bone (and, with legs, the legs) taken off,
    then the round 5 legs and the bone tail. legs=False keeps the frame's own legs (the lunging bite poses)."""
    g = G(stand); H = len(g)
    for y in range(11, H):
        for x in range(0, 10):
            if x <= 8 or y >= 18 or g[y][x] in 'PWwCck': g[y][x] = '.'
    if legs:
        for y in range(19, H):
            for x in range(9, 41): g[y][x] = '.'
        off = GNAW_SIDE_STEP[step]
        for name in ('fh', 'ff', 'nh', 'nf'):          # far legs first, near legs over them
            x0, w = GNAW_SIDE_LEGS[name]; x0 += off.get(name, 0)
            col, toe = ('d', 'p') if w == 2 else ('D', 'P')
            for i in range(w):
                g[19][x0 + i] = col; g[20][x0 + i] = col; g[21][x0 + i] = toe
    g = G(reoutline(S(g), 0))
    return S(gnaw_side_tail(g, tail))

def gnaw_side_step(stand, step): return gnaw_side(stand, step, {'A': -1, 'B': 1}[step])

def side_views(mob):
    if BODY_OF[mob] == 'brat':
        st, sp = brat_side(_REDO['brat']), brat_side(_REDO['bratstep'])
        return {'stand': st, 'walk': [st, brat_side_tail(sp, -1), st, brat_side_tail(sp, 1)]}
    h = swap_head(_spr('gnaw'), GNAW_E_HEAD); st = gnaw_side(h)
    return {'stand': st, 'walk': [st, gnaw_side_step(h, 'A'), st, gnaw_side_step(h, 'B')]}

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
            out[k] = gnaw_side(swap_head(out[k], GNAW_E_HEAD_OPEN if k in ('wind', 'smear') else GNAW_E_HEAD_BITE, top=2),
                               legs=k in ('wind', 'rec'))
    else:   # round 5: every pose built on the walk's own body and 9 x 8 model-sheet head (brat_side_bite)
        out = {k: brat_side_bite(BRAT_SIDE_BITE[k]) for k in out}
    return out

def gnaw_w_bites():
    """His own left-facing side bites (W): his left side's head, then mirrored."""
    P = _POSES['gnaw']
    return {k: flip(gnaw_side(swap_head(list(P[k]['rows']), GNAW_W_HEAD_OPEN if k in ('wind', 'smear') else GNAW_W_HEAD_BITE, top=2),
                              legs=k in ('wind', 'rec')))
            for k in ('wind', 'smear', 'hit', 'rec')}

SIDE_BY = {m: {k: _POSES[BODY_OF[m]][k]['by'] for k in ('wind', 'smear', 'hit', 'rec')} for m in MOBS}
for _m in ('brat', 'palerat'): SIDE_BY[_m] = {k: 0 for k in SIDE_BY[_m]}   # round 5: feet stay on the walk's ground row

# =====================================================================================================================
# BIG TUNNEL RAT, ROUND 4: ONE MODEL SHEET (owner, Dec 13: "it looks like a different animal in every single pass").
# Every view is built from the numbers measured on today's approved side drawing (REDO_SPR.brat), fill pixels:
#   body (rump to neck)   16 long x 8 tall (+ a bristle row), lit back row 'A', belly row 'd'
#   head                  9 long x 8 tall: ears 2 rows + skull 6 rows (side was 7 x 7: made a little bigger, round 3's
#                         diagonal head was 14 x 10, more than twice the side's); the diagonals use the same 9 x 8
#   ear                   one 2 x 2 stamp ('pp' over 'Pp'), the same for every ear in every view
#   eye 1 px red, nose 1 px pink at the tip, incisors 2 x 2 yellow under the nose
#   legs                  4 legs, 1 px wide, 1 leg row + 1 foot row, every foot 1 px pink on ONE ground row
#                         (side: pairs 3 px apart, 7 px between hind and fore; diagonals: 3 px, 6 px = 7 foreshortened)
#   tail                  4 px pink line from the base of the rump
# Diagonals: body length foreshortened (16 -> 13 px across), same body height, the far end 1-2 rows higher (the back
# slopes toward the far end), the same head stamp size, all four feet on the bottom row, near legs 'd', far 'D'.
# Walk as the approved side walk: stand, step (each pair spread 1 px apart), stand, step, the tail tip swinging.
TM = 4   # spare columns on the left for the tail

# Side head, 9 long (x 21-29), ears raised a row, the nose 2 px further out, incisors 2 x 2 under the nose.
BRAT_SIDE_HEAD = {   # (row): fill from x 21 to x 30, '.' = empty (old head cleared first)
    0: "..........",
    1: "..pp......",
    2: "..Pp......",
    3: "AAAAAa....",
    4: "AAAAAAa...",
    5: "aaaAAeAa..",
    6: "aaaaaAAAp.",
    7: "aaaaaayy..",
    8: "aaaad.yy..",
}

def _strip(rows): return [r.replace('k', '.') for r in rows]

def _outline_inplace(rows):
    g = G(rows); H, Wd = len(g), len(g[0]); o = G(rows)
    for y in range(H):
        for x in range(Wd):
            if g[y][x] != '.': continue
            if any(0 <= x + dx < Wd and 0 <= y + dy < H and g[y + dy][x + dx] not in '.k'
                   for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))): o[y][x] = 'k'
    return S(o)

def brat_side(rows, dy=0):
    """Today's side frame with the model-sheet head (body, legs and walk untouched). dy: the head a row lower (the
    side bite's 'hit' pose)."""
    g = G([r + '..' for r in _strip(rows)])
    for y, r in BRAT_SIDE_HEAD.items():
        for i, c in enumerate(r): g[y + dy][21 + i] = c
    if not dy: g[1][20] = '.'; g[2][21] = '.'
    return _outline_inplace(S(g))

# DOWN-RIGHT ('se'), fill 25 x 12: rump up-left, the back sloping down to the shoulders, the head stamp in front of
# the chest (lower right). His right flank toward us: flank scar, mangy patch on the right shoulder.
BRAT_SE_BODY = [
    ".....a.a.a.a.............",
    "....aAAAAAAAAa...........",
    "...aAAAAAAAAAAAa.........",
    "..aAAAAAAAAAAAAAa........",
    "..aaaaAAAAAAAAAAAa.......",
    "..aaaaaaaaaaaammaaa......",
    "..aaaaaSaaaaaamaaaa......",
    "..daaaaaSaaaaaaaaaa......",
    "...ddaaaaaaaaaaaaad......",
    "....ddddddddddddddd......",
]
BRAT_SE_HEAD = [     # 9 x 9: both ears the same stamp, far eye a row above the near eye, the snout narrowing to the nose
    ".pp.pp...",
    ".Pp.Pp...",
    "aAAAAAa..",
    "aAAAAeAa.",
    "aAeAAAAAa",
    "daaaaAAAa",
    ".dddaaaAp",
    "....ddyy.",
    "......yy.",
]
# UP-RIGHT ('ne'), fill 25 x 12: rump nearest (left, lower, lit), the back rising to the shoulders, the back of the
# head behind them (upper right): both ears, the skull, the pink nose tip just past the right cheek. No face.
BRAT_NE_BODY = [
    "..........................",
    "..........................",
    ".....a.a.a.a.a............",
    "....aAAAAAAAAAAa..........",
    "...aAAAAAAAAAAAAa.........",
    "..aAAAAAAAAAAAmmaa........",
    "..aaAAAAAAAAAaamaa........",
    "..aaaaaaaaaaaaaaaa........",
    "..daaaaaaaaaaaaadd........",
    "...dddddddddddddd.........",
]
BRAT_NE_HEAD = [     # 9 x 6, the same size as the SE head stamp without the teeth
    ".pp..pp..",
    ".PP..PP..",
    "aAAAAAAa.",
    "aAAAAAAAa",
    "aaaaaaaAp",
    ".aaaaaaa.",
]
BRAT_DIAG = {
    'se': dict(body=BRAT_SE_BODY, head=BRAT_SE_HEAD, hxy=(16, 1), head_front=True,
               legs=[(5, 'd'), (8, 'D'), (14, 'd'), (17, 'D')],          # near hind, far hind, near fore, far fore
               tails={-1: [(1, 6), (0, 5), (-1, 5), (-2, 4)], 0: [(1, 6), (0, 6), (-1, 5), (-2, 5)],
                      1: [(1, 7), (0, 7), (-1, 7), (-2, 7)]}),
    'ne': dict(body=BRAT_NE_BODY, head=BRAT_NE_HEAD, hxy=(14, 0), head_front=False,
               legs=[(4, 'D'), (7, 'd'), (13, 'D'), (16, 'd')],          # far hind, near hind, far fore, near fore
               tails={-1: [(1, 8), (0, 9), (-1, 9), (-2, 9)], 0: [(1, 8), (0, 9), (-1, 10), (-2, 10)],
                      1: [(1, 9), (0, 10), (-1, 11), (-2, 11)]}),
}

def brat_diag(d, step=False, tail=0):
    m = BRAT_DIAG[d]; body = m['body']; Wd = len(body[0]) + TM; H = len(body) + 2
    g = [['.'] * Wd for _ in range(H)]
    def layer(part, x0, y0):
        for j, r in enumerate(part):
            for i, c in enumerate(r):
                if c != '.': g[y0 + j][x0 + i] = 'a' if c == ',' else c
    hx, hy = m['hxy']
    if not m['head_front']: layer(m['head'], hx + TM, hy)
    layer(body, TM, 0)
    if m['head_front']: layer(m['head'], hx + TM, hy)
    belly = len(body) - 1
    for i, (x, c) in enumerate(m['legs']):
        if step: x += -1 if i % 2 == 0 else 1          # each pair spread a pixel apart, as the side step
        x += TM
        g[belly][x] = 'd' if g[belly][x] == '.' else g[belly][x]
        g[belly + 1][x] = c; g[belly + 2][x] = 'p'
    for x, y in m['tails'][tail]:
        if g[y][x + TM] == '.': g[y][x + TM] = 'P'
    return W.outline(S(g))   # no tidy: the bristles and leg gaps stay black, as the side view

def brat_se(step=False, tail=0): return brat_diag('se', step, tail)
def brat_ne(step=False, tail=0): return brat_diag('ne', step, tail)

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
    ".ddaaaaaaaaAApp",     # round 6 (owner, Dec 13 22:29: "a little bit fat"): the cheek row "daaaaaAAAAAAAAp" is gone
    "...ddddddddkiji",     # round 5: only the two buck teeth under the nose (round 4's sharp teeth gone)
    ".....ddkkkkkiji",
    ".....ddddddkiji",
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

def _front_teeth(g, x, n):
    """Round 4 (owner, Dec 13: teeth visible all the time): under the nose (its left pixel at (x, n)) the two big buck
    teeth, 3 rows, a dark line between. Round 5: only those two (round 4's sharp jowl teeth are fur again)."""
    R.put(g, [(x - 4, n + 1), (x - 3, n + 1), (x - 2, n + 1), (x + 4, n + 1), (x + 5, n + 1), (x + 6, n + 1)], 'd')
    R.put(g, [(x - 1, n + 1), (x + 3, n + 1)], 'k')
    for y in (n + 1, n + 2, n + 3):                                                        # the buck teeth
        R.put(g, [(x, y), (x + 2, y)], 'i'); R.put(g, [(x + 1, y)], 'j')
        if y > n + 1: R.put(g, [(x - 1, y), (x + 3, y)], 'k')
    R.put(g, [(x, n + 4), (x + 1, n + 4), (x + 2, n + 4)], 'k')

def gnaw_front_teeth(rows):
    """The front walk / stand frame with its teeth: finds the nose ('kPpPk' low in the middle) and adds them."""
    y = max(i for i, r in enumerate(rows) if 'kPpPk' in r); x = rows[y].index('kPpPk') + 1
    g = G(rows); _front_teeth(g, x, y); return S(g)

def ns_views(mob):
    if mob == 'gnaw':
        Sf = {'stand': [R.rows(_gnaw_s_big(0))], 'walk': [R.rows(_gnaw_s_big(p, t)) for p, t in R.TAILS]}
        Nf = {'stand': [R.rows(_gnaw_n_big(0, 0))], 'walk': [R.rows(_gnaw_n_big(p, t)) for p, t in R.TAILS]}
        return ({'stand': gnaw_front_teeth(debone(Sf['stand'][0])), 'walk': [gnaw_front_teeth(debone(f)) for f in Sf['walk']]},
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
    ".ddaaaaaaaaAApp",     # round 6 (owner, Dec 13 22:29: "a little bit fat"): the cheek row "daaaaaAAAAAAAAp" is gone
    "...ddddddddkiji",     # round 5: only the two buck teeth under the nose (round 4's sharp teeth gone)
    ".....ddkkkkkiji",
    ".....ddddddkiji",
])

def walk_views(mob):
    v = {}
    v['e'] = side_views(mob)
    s, n = ns_views(mob)
    v['s'], v['n'] = s, n
    if BODY_OF[mob] == 'brat':
        st = brat_se()
        v['se'] = {'stand': st, 'walk': [st, brat_se(True, -1), st, brat_se(True, 1)]}
        st = brat_ne()
        v['ne'] = {'stand': st, 'walk': [st, brat_ne(True, -1), st, brat_ne(True, 1)]}
        return v
    st = fin(gnaw_se())
    v['se'] = {'stand': st, 'walk': [st, fin(gnaw_se(A_LIFT, -1)), st, fin(gnaw_se(B_LIFT, 1))]}
    st = fin(gnaw_ne())
    v['ne'] = {'stand': st, 'walk': [st, fin(gnaw_ne(A_LIFT, -1)), st, fin(gnaw_ne(B_LIFT, 1))]}
    # his own left-facing pictures
    h = swap_head(_spr('gnaw'), GNAW_W_HEAD)
    sw = [flip(gnaw_side(h)), flip(gnaw_side_step(h, 'A')), flip(gnaw_side_step(h, 'B'))]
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
    if jaw == 'up':      # round 5 wind: head reared up and back, the nose tip pointing up over the skull
        R.put(g, [(8, top - 1)], 'p')
    elif jaw in ('open', 'snap'):   # round 5: the two big front teeth over the skull, a small red mouth under them
        R.put(g, [(8, top - 3)], 'p'); R.put(g, [(7, top - 2), (9, top - 2)], 'y'); R.put(g, [(8, top - 2)], 'k')
        R.put(g, [(7, top - 1), (9, top - 1)], 'y'); R.put(g, [(8, top - 1)], 'r' if jaw == 'open' else 'k')
    elif jaw == 'gape':   # round 6, Gnawbone's back smear at the brat's size: the nose over the skull, the two teeth
        # under it with the red mouth between and beside them
        R.put(g, [(7, top - 2), (8, top - 2), (9, top - 2)], 'p')
        R.put(g, [(7, top - 1), (9, top - 1)], 'y'); R.put(g, [(6, top - 1), (8, top - 1), (10, top - 1)], 'r')
    elif jaw == 'gshut':  # round 6, Gnawbone's back hit: shut, only the nose tip over the skull
        R.put(g, [(8, top - 1)], 'p'); R.put(g, [(7, top - 1), (9, top - 1)], 'd')
    elif jaw == 'open_old':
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

# =====================================================================================================================
# BIG TUNNEL RAT / PALE RAT BITES, ROUND 5 (owner, Dec 13: "the bites don't read"). Every frame is the walk's own
# drawing (same body, the same 9 x 8 model-sheet head, so the head never jumps in size), only the head moves:
#   wind  = the head arched up and BACK (as the boar's wind-up), mouth shut, nose tipped up
#   smear = the lunge: the head forward, the mouth open with the TWO big front teeth bared (the big thing, 2 x 3 from
#           the side, 2 px each from the front) and a small red mouth under them; no other teeth
#   hit   = the snap: the two teeth over a smaller mouth (side: the head a row lower)
#   rec   = settling back to the walk's head.
# Ears are always the walk's ear stamp in ear colours (round 4's pinned ears went to black blobs); feet never move.
# Side head blocks: columns x 21-31 of the side frame, canvas rows 0-11 (2 spare rows on top for the reared head;
# the walk's head sits on rows 2-10 here). '.' clears; fill only, the outline is drawn after.
# Round 6 (owner, Dec 13 22:29: the round 5 bite "looks like the rat's spitting", Gnawbone's bite looks good: do the
# same to the other rats). Rebuilt as Gnawbone's side bite, studied frame by frame: no forward lunge, the head only
# goes UP a row with the jaw dropped open (wind, held through smear), then DOWN a row shut (hit), then back to the
# walk (rec). His open mouth is a gape: the buck teeth stay hanging from the upper jaw under the nose and the red is
# INSIDE the mouth, behind the teeth, a wedge closed by the dropped lower jaw (round 5 put a red bar UNDER the teeth
# at the snout tip: the "spit"). Same here at the brat's scale: the walk's 9 x 8 head every frame, its 2 x 2 yellow
# incisors under the nose, a 2 x 2 red wedge behind them, the lower jaw a row under it.
_BRAT_OPEN = [           # the walk head one row UP, jaw dropped: lip 'd', teeth hanging, red wedge behind, lower jaw
    "............",
    "..pp........",
    "..Pp........",
    "AAAAAa......",
    "AAAAAAa.....",
    "aaaAAeAa....",
    "aaaaaAAAp...",
    "aaaaadyy....",
    "aaaarryy....",
    "aaadrr......",
    "aaddd.......",
    "d...........",
]
BRAT_SIDE_BITE = {
    'wind': _BRAT_OPEN,
    'smear': _BRAT_OPEN,  # held open, as Gnawbone's wind / smear
    'hit': [              # the snap: the walk head a row DOWN, mouth shut on the teeth (the back line kept at x 21-22)
        "............",
        "............",
        "............",
        "............",
        "..pp........",
        "AAPp........",
        "AAAAAa......",
        "AAAAAAa.....",
        "aaaAAeAa....",
        "aaaaaAAAp...",
        "aaaaaayy....",
        "aaaad.yy....",
    ],
    'rec': [              # back to the walk head
        "............",
        "............",
        "............",
        "..pp........",
        "..Pp........",
        "AAAAAa......",
        "AAAAAAa.....",
        "aaaAAeAa....",
        "aaaaaAAAp...",
        "aaaaaayy....",
        "aaaad.yy....",
        "d...........",
    ],
}

def brat_side_bite(block, T=2):
    g = G(['.' * 34] * T + [r.ljust(34, '.') for r in _strip(brat_side(_REDO['brat']))])
    for j, r in enumerate(block):            # rows 0-11 clear the old head; lower rows only add (the jaw)
        for i, c in enumerate(r):
            if j < 12 or c != '.': g[j][21 + i] = c
    return _outline_inplace(S(g))

def brat_front5(dy=0, hd=0, mouth='closed', short=False, brace=False, lids=False):
    """FRONT bite frame, drawn exactly as the front walk (ns_rats.brat_s: the same body, ears, head and snout) with the
    body dy rows up / down (legs stretch, feet stay on their row) and the head (ears with it) hd rows more.
    short: the snout a row shorter (the head reared back, nose tipped up toward us)."""
    BW, BH = R.BW, R.BH
    g = [['.'] * BW for _ in range(BH)]
    fx = (3, 13) if brace else (4, 12)          # round 6: front paws braced out on the snap, as Gnawbone's
    R.leg(g, fx[0], 11 + dy, 13, 1); R.leg(g, fx[1], 11 + dy, 13, 1)
    R.leg(g, 2, 10 + dy, 12, 1, 'D', 'P'); R.leg(g, 14, 10 + dy, 12, 1, 'D', 'P')
    body = R.ell(8.5, 8.0 + dy, 7.2, 4.5, BW, BH)
    R.fill(g, body, 4 + dy, 12 + dy)
    for x in (3, 5, 7, 9, 11, 13):
        t = min(y for X, y in body if X == x); R.put(g, [(x, t - 1)], 'a')
    R.put(g, [(2, 7 + dy), (3, 7 + dy), (3, 8 + dy), (2, 9 + dy)], 'm')
    h = dy + hd
    for cx in (5.0, 12.0):       # the walk's ears, always (never pinned flat: that drew black blobs)
        e = R.ell(cx, 5.4 + h, 1.8, 1.8, BW, BH); R.put(g, e, 'P'); R.put(g, R.ell(cx, 5.6 + h, 1.0, 1.0, BW, BH), 'p'); R.ring(g, e)
    head = R.ell(8.5, 7.8 + h, 3.6, 2.6, BW, BH)
    rows_ = ((6, 10), (7, 9)) if short else ((6, 10), (7, 9), (7, 9))
    snout = {(x, y + h) for y, (a, b) in zip(range(9, 12), rows_) for x in range(a, b + 1)}
    hs = head | snout
    R.head_fill(g, hs, 5 + h, 12 + h)
    R.put(g, [(8, y + h) for y in range(7, 11 - short)], 'A')
    R.ring(g, hs, 'D')
    tip = 10 - short + h
    R.put(g, [(x, y) for x, y in hs if y >= tip and any((x + d, y) not in hs for d in (-1, 1))], 'k')
    n = 11 - short + h
    R.put(g, [(7, n), (8, n), (9, n)], 'p'); R.put(g, [(7, n), (9, n)], 'P')
    if mouth == 'closed':      # the walk's two teeth, two rows
        R.put(g, [(7, n + 1), (9, n + 1), (7, n + 2), (9, n + 2)], 'y'); R.put(g, [(8, n + 1), (8, n + 2)], 'k')
        R.put(g, [(6, n + 1), (10, n + 1), (6, n + 2), (10, n + 2)], 'k'); R.put(g, [(7, n + 3), (8, n + 3), (9, n + 3)], 'k')
    elif mouth == 'tips':      # head reared back: just the tips of the two teeth under the nose
        R.put(g, [(7, n + 1), (9, n + 1)], 'y'); R.put(g, [(8, n + 1), (6, n + 1), (10, n + 1)], 'k')
        R.put(g, [(7, n + 2), (8, n + 2), (9, n + 2)], 'k')
    elif mouth == 'gape':      # round 6, Gnawbone's open front mouth at the brat's size: the walk's two teeth (1 px,
        # 2 rows) hanging from the upper jaw under the nose, the red mouth between them running down into the lower
        # jaw, which narrows to a point (a V of lip and outline), no lower teeth. Smear lifts the head a row more
        # than the body (h = dy + hd = -2) so the whole open jaw fits the 15-row frame at the walk's head size.
        R.put(g, [(6, n + 1), (10, n + 1), (6, n + 2), (10, n + 2), (6, n + 3), (10, n + 3), (7, n + 4), (9, n + 4)], 'k')
        R.put(g, [(7, n + 1), (9, n + 1), (7, n + 2), (9, n + 2)], 'y')
        R.put(g, [(8, n + 1), (8, n + 2), (8, n + 3)], 'r'); R.put(g, [(7, n + 3), (9, n + 3), (8, n + 4)], 'd')
    elif mouth == 'clamp':     # round 6, as Gnawbone's clamp: the two teeth bitten short (1 row) over the shut jaw
        R.put(g, [(7, n + 1), (9, n + 1)], 'y'); R.put(g, [(8, n + 1)], 'j')
        R.put(g, [(6, n + 1), (10, n + 1), (7, n + 2), (8, n + 2), (9, n + 2)], 'k')
    else:                      # open / snap: the TWO big front teeth bared (2 px wide each, 2 rows), a small red
        # mouth under them (open: 3 px, snap: 1 px), the lower lip under that
        R.put(g, [(6, n + 1), (7, n + 1), (9, n + 1), (10, n + 1), (6, n + 2), (7, n + 2), (9, n + 2), (10, n + 2)], 'y')
        R.put(g, [(8, n + 1), (8, n + 2), (5, n + 1), (11, n + 1), (5, n + 2), (11, n + 2)], 'k')
        R.put(g, [(6, n + 3), (7, n + 3), (8, n + 3), (9, n + 3), (10, n + 3)], 'k')
        R.put(g, [(7, n + 3), (8, n + 3), (9, n + 3)] if mouth == 'open' else [(8, n + 3)], 'r')
        R.put(g, [(7, n + 4), (8, n + 4), (9, n + 4)], 'k')
    eyes = [(6, 7 + h), (10, 7 + h)]
    R.put(g, eyes, 'e')
    if lids: R.put(g, [(x, y - 1) for x, y in eyes], 'D')   # narrowed eyes on the wind-up, as Gnawbone's
    R.put(g, [(13, 9 + dy), (14, 10 + dy)], 'S')
    g = [r[:BW] for r in g[:BH]]
    g = R.pad(g, R.BPAD)
    b = R.blank(g); R.line(b, [(6, 10), (3, 10), (2, 9)], 'P')
    return S(R.outline(R.over(R.outline(b), g)))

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
    if mouth == 'closed':      # shut, every tooth showing (round 4, as the walk: gnaw_front_teeth)
        _front_teeth(g, 12, n)
    elif mouth == 'open':      # two incisors hanging 2 rows from the upper jaw under the nose (attached), red mouth,
        # the lower jaw dropped and narrowing to one lower incisor at its point
        R.put(g, [(11, n + 1), (15, n + 1), (11, n + 2), (15, n + 2), (11, n + 3), (15, n + 3), (12, n + 4), (14, n + 4),
                  (13, n + 5)], 'k')
        R.put(g, [(12, n + 1), (14, n + 1), (12, n + 2), (14, n + 2)], 'i')
        R.put(g, [(13, n + 1), (13, n + 2), (12, n + 3), (13, n + 3), (14, n + 3)], 'r'); R.put(g, [(13, n + 4)], 'd')
    elif mouth == 'clamp':     # round 5: only the two buck teeth, clamped short (2 rows) over the shut jaw
        R.put(g, [(12, n + 1), (14, n + 1), (12, n + 2), (14, n + 2)], 'i'); R.put(g, [(13, n + 1), (13, n + 2)], 'j')
        R.put(g, [(11, n + 1), (15, n + 1), (11, n + 2), (15, n + 2)], 'k'); R.put(g, [(12, n + 3), (13, n + 3), (14, n + 3)], 'k')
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
        # round 6: Gnawbone's front / back bites at the brat's size (same body moves, same mouth shapes); the brat
        # keeps its walk ears (round 4's pinned ears drew black blobs) and its walk head size every frame
        s = {'wind': brat_front5(1, 0, 'closed', lids=True), 'smear': brat_front5(-1, -1, 'gape', brace=True, lids=True),
             'hit': brat_front5(0, 0, 'clamp', brace=True), 'rec': brat_front5(0, 0, 'closed')}
        n = {'wind': brat_back(1, 1, None), 'smear': brat_back(-2, 0, 'gape'),      # -2: the brat's neck is shorter,
             'hit': brat_back(-2, 0, 'gshut'), 'rec': brat_back(-1, 0, None)}         # and the nose stays on the canvas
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

def modelsheet(mob, path, scale=6):
    """All 8 standing views side by side on one ground line, same scale, with faint guide lines across every view at the
    side view's ear top, back, belly and ground rows (each view should touch the same lines), then the 1x row."""
    from PIL import Image, ImageDraw
    fr = [(_view(mob, d)[0]['stand'], _view(mob, d)[1]) for d in ORDER]
    gap = 5; Wd = gap + sum(len(r[0]) + gap for r, _ in fr); H = max(len(r) for r, _ in fr) + 4; base = H - 2
    im = _img(Wd, H); x = gap
    for rows, fl in fr:
        W.paste(im, rows, PALS[mob], x, base - len(rows) + 1, fl); x += len(rows[0]) + gap
    big = im.resize((Wd * scale, H * scale), Image.NEAREST); dr = ImageDraw.Draw(big)
    side = VIEWS[mob]['e']['stand']; top = base - len(side) + 1
    for row in (top + 1, top + 3, top + 10, base - 1):      # ear top, back, belly, foot row of the side view
        y = row * scale + scale // 2; dr.line([(0, y), (big.width, y)], fill=(110, 128, 100), width=1)
    out = Image.new('RGB', (big.width, big.height + H + 4), GROUND)
    out.paste(big, (0, 0)); out.paste(im, (0, big.height + 2)); out.save(path)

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
        if mob == 'brat': modelsheet(mob, os.path.join(OUT, 'modelsheet-brat.png'))
        compass(mob, os.path.join(OUT, 'compass-%s.gif' % mob))
        loop(mob, os.path.join(OUT, 'loop-%s.gif' % mob))
        strip(bites(mob, os.path.join(OUT, 'bites-%s.gif' % mob)), os.path.join(OUT, 'bites-strip-%s.png' % mob))
        print(mob, {v: '%dx%d' % (len(VIEWS[mob][v]['stand'][0]), len(VIEWS[mob][v]['stand'])) for v in VIEWS[mob]},
              {v: {k: '%dx%d' % (len(f[0]), len(f)) for k, f in BITES[mob][v].items()} for v in BITES[mob]})
    print('wrote previews to', OUT)
