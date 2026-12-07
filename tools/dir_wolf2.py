"""Draft (Art 1, Dec 7, wolf pilot round 2, "wolf2"): the blight wolf ('wolf') redrawn as ONE animal in every view,
walks and bites, from one model sheet; Old Scar ('oldscar') is the same drawings in his palette with his marks.
Not in the game. Drawn pixel by pixel at real size as text grids (fill only, letters from ns_wolves.PALS), the black
outline added by ns_wolves.outline().

REFERENCES (Dec 7) and the rules taken from them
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

python3 tools/dir_wolf2.py      -> previews in /tmp/wp/wolf2/ (turntable, compass, loop, bites per mob)
import dir_wolf2 as D; D.VIEWS['wolf']['se']['walk'] / D.BITES['oldscar']['e']['smear'] -> rows with the outline."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ns_wolves as W

MOBS = ('wolf', 'oldscar')

def _w(rows):
    w = len(rows[0])
    for r in rows: assert len(r) == w, (r, len(r), w)
    return list(rows)

def compose(WD, H, body, head=None, legs=(), lift=(), tail=None, extra=None):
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
    if head:
        hx, hy, hr = head
        for y, row in enumerate(hr):
            for x, c in enumerate(row):
                if c != '.': g[hy + y][hx + x] = c
    for (x, y), c in (extra or {}).items(): g[y][x] = c
    return [''.join(r) for r in g]

# =====================================================================================================================
# SIDE ('e', facing right): fill 27 x 15. We see his RIGHT flank (blight patch). Hind legs under the rump (cols 6-9),
# fore legs under the chest (15-18), far legs one 'D' column behind the near pair. Head carried a row above the back.
# =====================================================================================================================
E_BODY = _w([
    "...........................",
    "...........................",
    "...........................",
    "...........A.A.A...........",   # hackles over the withers
    ".......AAAAAAAAAAAAA.......",   # the back, lit
    "......AAaaaaaaaaaaaaa......",
    ".....aAaaaaaabBbaaaaa......",   # blight patch behind the shoulder
    ".....daaaaaadbbaaaaaa......",
    "......daad.....daaaad......",   # thigh | tucked waist | deep chest
    "......ddd......ddaaa.......",
])
E_HEAD_CLOSED = _w([
    ".....dA....",   # ear tips (far ear dark behind the near one)
    "....dAAa...",
    "....dAdA...",   # near ear, dark inside
    "...dAAAAA..",   # skull
    "..daAAAeAAA",   # eye, the lit top of the muzzle
    ".daaaaaaaaN",   # muzzle, black nose
    ".ddaaaddd..",   # closed jaw (dark underside)
    "..ddd......",   # throat
])
E_HX, E_HY = 16, 0
E_TAILS = {   # anchored at (0, 5): hanging off the top of the rump; tip mid / up / down
    0: ["....aA.", "...aad.", "..aad..", ".add...", ".dD....", "......."],
    -1: ["...aaA.", "..aad..", ".add...", ".dD....", ".......", "......."],
    1: ["....aA.", "....ad.", "...aad.", "..add..", "..dd...", "..D...."],
}
E_LEGS = [('fh', 6, 'D', 10, 14), ('ff', 15, 'D', 10, 14), ('nh', 8, 'aD', 10, 14), ('nf', 17, 'aD', 10, 14)]

def side(lift=(), tail=0, head=None, extra=None):
    return compose(27, 15, E_BODY, (E_HX, E_HY, head or E_HEAD_CLOSED), E_LEGS, lift, (0, 5, E_TAILS[tail]), extra)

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
SE_HEAD_CLOSED = _w([
    "..A...A.....",   # his right ear (near, on our left), left ear
    ".dAa.dAa....",
    ".dAdAAAdA...",
    ".aAAAAAAAa..",
    ".ddeAAAeAAa.",   # both eyes, the muzzle starts
    "..dddaaaAAAa",
    "....dddaaAAN",   # nose
    "......ddddd.",   # closed jaw
])
SE_HX, SE_HY = 12, 0
SE_TAILS = {   # anchored at (0, 6): a brush hanging LOW off the rump's end, clear of the hind legs; sways
    0: ["...a", "..ad", ".ad.", "dD.."],
    1: ["..aa", ".ad.", "dD..", "...."],
    -1: ["...a", "...d", "..ad", ".dD."],
}
SE_LEGS = [('fh', 9, 'D', 7, 11), ('nh', 6, 'aD', 8, 12), ('ff', 17, 'D', 9, 13), ('nf', 13, 'aD', 10, 14)]

def se(lift=(), tail=0, extra=None):
    return compose(24, 15, SE_BODY, (SE_HX, SE_HY, SE_HEAD_CLOSED), SE_LEGS, lift, (0, 6, SE_TAILS[tail]), extra)

# =====================================================================================================================
# UP-RIGHT ('ne'): fill 21 x 15. The back view turned: rump nearest (down-left, the two lit tops), the spine running
# up-right to the shoulders and the back of the head (ears like the back view, a sliver of muzzle past the right
# cheek, no face); his right flank faces down-right toward us (blight there). Feet: near hind lowest (14), far hind 13,
# near fore 13, far fore 12. Tail: a brush hanging off the rump's back end, clear of the hind leg, swaying.
# =====================================================================================================================
NE_BODY = _w([
    ".....................",
    ".....................",
    ".....................",
    "..........AAAd.......",
    "........AAAAAAad.....",
    "......AAAAAAaaBbd....",   # blight on the flank facing us
    ".....AAAAaaaaabbd....",
    "....AAAaaaaaaaad.....",
    "...AAaaaaaaaddd......",
    "..aAaaaaaaad.........",   # rump
    "..daaaaaadd..........",
    "...dddddd............",
])
NE_HEAD = _w([
    "..A....A...",   # ears: left (far), right (near)
    "..AA..dAA..",
    "..aAAAAAAaa",   # back of the skull, muzzle peeking out right
    "...daAAAAaN",   # nose tip past the cheek
    "....ddAAd..",   # nape
    "....dAAd...",
])
NE_HX, NE_HY = 10, 0
NE_TAILS = {   # anchored at (0, 9), off the rump's back end
    0: [".aA", "aad", "ad.", "dD."],
    -1: ["aaA", "ad.", "dD.", "..."],
    1: ["..A", ".ad", ".ad", ".dD"],
}
NE_LEGS = [('ff', 15, 'D', 7, 12), ('nf', 12, 'aD', 8, 13), ('fh', 8, 'D', 9, 13), ('nh', 4, 'aD', 10, 14)]

def ne(lift=(), tail=0, extra=None):
    return compose(21, 15, NE_BODY, (NE_HX, NE_HY, NE_HEAD), NE_LEGS, lift, (0, 9, NE_TAILS[tail]), extra)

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
          (10, 5): 'S', (11, 6): 'S', (12, 6): 'S', (13, 7): 'S'},                   # flank scar
    'se': {(15, 4): 'G', (14, 3): 'S', (16, 5): 'S', (14, 0): '.',                   # his right eye/ear = our left
           (5, 6): 'S', (6, 7): 'S', (7, 7): 'S', (8, 8): 'S'},
    'ne': {(17, 0): '.',                                                             # his right ear = our right
           (10, 6): 'S', (11, 7): 'S', (12, 7): 'S', (13, 8): 'S'},
}

def _os(rows):
    return [''.join(NO_BLIGHT.get(c, c) for c in r) for r in rows]

def walk_views(mob):
    os_ = mob == 'oldscar'
    def fin(rows, view):
        if not os_: return W.outline(rows)
        return W.outline(W.mark(_os(rows), OS_MARKS[view]))
    v = {}
    st = fin(side(), 'e')
    v['e'] = {'stand': st, 'walk': [st, fin(side(A_LIFT, -1), 'e'), st, fin(side(B_LIFT, 1), 'e')]}
    st = fin(se(), 'se')
    v['se'] = {'stand': st, 'walk': [st, fin(se(A_LIFT, -1), 'se'), st, fin(se(B_LIFT, 1), 'se')]}
    st = fin(ne(), 'ne')
    v['ne'] = {'stand': st, 'walk': [fin(ne((), 0), 'ne'), fin(ne(A_LIFT, -1), 'ne'), st, fin(ne(B_LIFT, 1), 'ne')]}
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
OUT = '/tmp/wp/wolf2'
ORDER = [('e', False), ('se', False), ('s', False), ('se', True), ('e', True), ('ne', True), ('n', False), ('ne', False)]

def _img(w, h):
    from PIL import Image
    return Image.new('RGB', (w, h), W.GROUND)

def turntable(mob, path):
    """The 8 standing frames in a row (E, SE, S, SW, W, NW, N, NE) at x4, and the same row at x1 under it."""
    from PIL import Image
    fr = [(VIEWS[mob][d]['stand'], f) for d, f in ORDER]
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
            v, fl = src.get(d, (d, False))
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
E_HEAD_PINNED = _w([
    "...........",
    "...........",
    "...ddAa....",   # ears laid flat back along the skull
    "..dAAAAA...",
    "..daAAAeAAA",
    ".daaaaaaaaN",
    ".ddaaaddd..",   # mouth closed
    "..ddd......",
])
E_HEAD_OPEN = _w([
    ".............",
    ".............",
    "...ddAa......",
    "..dAAAAAA....",
    "..daAAAeAAAA.",   # upper jaw raised and reaching
    ".daaaaaaaaaaN",
    ".ddaaadwNwNw.",   # upper fangs
    "..ddaadrrrr..",   # the open mouth
    "...dddawNwN..",   # lower fangs
    "....ddddddd..",   # lower jaw dropped
])
E_HEAD_CLAMP = _w([
    ".............",
    ".............",
    "...ddAa......",
    "..dAAAAAA....",
    "..daAAAeAAAA.",
    ".daaaaaaaaaaN",
    ".ddaaadwNwNw.",   # upper fangs down...
    "..ddddNwNwN..",   # ...lower fangs up between them: clamped
    "...ddddddd...",
])
E_TAIL_LEVEL = ["...aaA.", "..aad..", "aad....", "dD.....", ".......", "......."]
E_TAIL_STREAM = ["..aaaA.", "aaadd..", "dD.....", ".......", ".......", "......."]

def _col(x, top, foot): return [(x, y) for y in range(top, foot + 1)]

def side_bite(body_dy, head, hx, hy, legs, tail, marks=None):
    """legs: [(colours, [(x, y) top -> paw])], painted in order; the last point of each is the paw."""
    body = ['.' * 27] * body_dy + E_BODY
    g = [list(r.ljust(BW, '.')) for r in body] + [['.'] * BW for _ in range(15 - len(body))]
    for y, row in enumerate(tail):
        for x, c in enumerate(row):
            if c != '.' and g[5 + body_dy + y][x] == '.': g[5 + body_dy + y][x] = c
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
        for x, y in ((10, 5), (11, 6), (12, 6), (13, 7)): m[(x, y + body_dy)] = 'S'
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
    ".dAkwNwNwkAd.",   # upper fangs down...
    ".dAkNwNwNkAd.",   # ...lower fangs up between them: the jaws clamped, as wide as the gape
    "..dkkkkkkkd..",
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
