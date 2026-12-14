"""Draft (Art 1, Dec 13, small-rat pilot): the small rats ('rat' grave rat, 'trat' tunnel rat, 'crat' crypt rat) in 8
directions with directional bites, built like the wolf pilot (tools/dir_wolf3.py): same API, VIEWS[mob][dir] {'stand',
'walk' x4} for 'e', 'se', 's', 'ne', 'n' (w / sw / nw = the right-facing ones mirrored) and BITES[mob][dir] {'wind',
'smear', 'hit', 'rec'} for 'e', 's', 'n'. ONE drawing, three palettes (RAT_PAL rat / trat / crat). Not in the game.
Rows are finished grids WITH the black outline ('k'), like SPR.rat.

KEPT AS THEY ARE (owner likes them): the side rat (SPR.rat / SPR.ratstep, 16 x 8) and the approved front / back walks
(tools/ns_smallrats.py S_FRAMES / N_FRAMES, 9 x 11, with their swinging tail tips). New here: the two diagonals and all
the bites.

REFERENCES (Dec 13) and what was taken from them
- "pixel rat sprite 8 direction" (itch.io rat packs: smallmak "Rats", phewcumber "Rat pack", rogarca "rat16", pixelmia
  "Rodents"; OpenGameArt "rodents rat rework", "top down rat, animated", LPC rat): at 16 px a rat is read from four
  things only: a pointed snout with a pink nose at the very tip, round pink ears on top, a lit back, and a long thin
  pink tail with no outline. Diagonals are the side rat shortened and tipped (rump up the screen, head down it), not a
  new animal; three legs are enough, a fourth makes a picket fence of black.
- "video game rat top down" (gamedeveloperstudio 4-direction rat, antifarea-style overworld rat): the back is the
  biggest lit area from above, the hips are the widest and highest point, the head is a wedge narrower than the body.
- Rat photos at 3/4 from above (stock / CDC PHIL brown rats, mindthegraph dorsal rat): the near eye sits back on the
  side of the head, the far eye right at the root of the snout; the snout sticks out past the cheek as a step in the
  outline; the tail drags on the ground behind, thick at the root, never held up; the incisors are two small yellowish
  front teeth under the nose (top) and a matching pair below, nothing like a row of teeth.

MODEL SHEET (every view, so it never turns into a new animal)
- Colours: back / skull 'A' (lit from above), flank 'a', belly and under-jaw 'd', ears, nose and feet 'p', tail 'P' with
  a 'p' root, red eyes 'e'; bites add 'w' incisors and 'r' mouth. Same letters and RAT_PAL colours as SPR.rat.
- Height: back 4 rows deep, 1 leg row 'd', 1 foot row 'p'; all feet on ONE ground row (the bottom row) in every walk
  frame; a step moves feet 1 px along the ground (as SPR.ratstep), never up and down.
- Head: lit skull row, two round pink ears on it (1 px each with their outline), eyes on the sides, the snout narrowing
  to a pink nose at the tip (front: bottom middle; SE: bottom right; side: right).
- Tail: about 5 px of 'P' off a fixed 'p' root on the rump, unoutlined, dragging behind; it swings 1 px a beat.
- Diagonals: tidy() turns outline pixels boxed in on 3 sides (notches between legs) into belly 'd', so the black
  outline stays on the outside.

Views: SE fill 11 x 6 + legs (rump upper left, head lower right, both eyes: near eye back on the cheek, far eye at the
snout root, nose the lowest right point); NE fill 10 x 6 + legs (round lit rump lower left nearest you, small head upper
right with two ears and the nose tip just showing, no face). Walk loop [stand, A, stand, B] at 170 ms a beat.
Bites (MOB_POSES rat t = 0.15, 0.06, 0.12, 0.10 s): wind = crouch, head down a row, ear pinned, mouth shut, tail level;
smear = head and shoulders 2 px forward, jaw open as a V (upper incisor under the nose, dark red mouth, lower incisor),
the front foot reaching forward; hit = head forward and down into the target, incisors clamped (one tooth pixel each,
meeting); rec = head 1 px forward, mouth shut, feet back under. Paws never move backwards.
Front / back bites carry the feet on row FOOT[dir][pose] (the rows below it in a front bite are the head lunging out
toward you, past the feet): line them up on that row, not on the bottom row.

python3 tools/dir_smallrats.py    -> previews in /tmp/wp/smallrats/ (turntable, compass, loop, bites per colourway)
import dir_smallrats as D; D.VIEWS['rat']['se']['walk'][1] / D.BITES['crat']['e']['smear'] -> rows; D.PALS[mob]."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ns_smallrats as NS

MOBS = ('rat', 'trat', 'crat')
TEETH, MOUTH = '#e8dcb0', '#7a1a22'   # incisors a touch yellow (rat teeth), mouth the game's dark red
PALS = {m: dict(NS.PALS[m], w=TEETH, r=MOUTH) for m in MOBS}

def _w(rows):
    w = len(rows[0])
    for r in rows: assert len(r) == w, (r, len(r), w)
    return list(rows)

def outline(rows):
    """Pad 1 px left, right and top; black outline on every empty pixel touching fill. The tail ('P') is never outlined
    (as SPR.rat) and nothing goes under the foot row (feet stand on the ground)."""
    W, H = len(rows[0]) + 2, len(rows) + 2
    g = [['.'] * W for _ in range(H)]
    for y, r in enumerate(rows):
        for x, c in enumerate(r): g[y + 1][x + 1] = c
    o = [r[:] for r in g]
    for y in range(H):
        for x in range(W):
            if g[y][x] != '.': continue
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                X, Y = x + dx, y + dy
                if 0 <= X < W and 0 <= Y < H and g[Y][X] not in '.kP':
                    o[y][x] = 'k'; break
    return [''.join(r) for r in o[:-1]]

def tidy(rows):
    """An outline pixel boxed in by fill on 3 sides (a notch between legs, under the chin) becomes belly 'd'."""
    g0 = [list(r) for r in rows]; g = [r[:] for r in g0]; H, W = len(g), len(g[0])
    for y in range(H - 1):
        for x in range(W):
            if g0[y][x] != 'k': continue
            n = sum(1 for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))
                    if 0 <= x + dx < W and 0 <= y + dy < H and g0[y + dy][x + dx] not in '.kP')
            if n >= 3: g[y][x] = 'd'
    return [''.join(r) for r in g]

TM = 5   # columns left of the body for the tail in the diagonals

def build(body, legs, feet, tail):
    """body: fill rows; legs: x of each leg pixel (row under the body); feet: x of each foot (ground row); tail: pixels
    (x, y) in body coordinates, the first is the root 'p', the rest 'P', painted only on empty pixels."""
    Wd = max(len(r) for r in body) + TM; H = len(body) + 2
    g = [['.'] * Wd for _ in range(H)]
    for y, r in enumerate(body):
        for x, c in enumerate(r):
            if c != '.': g[y][x + TM] = c
    for x in legs: g[H - 2][x + TM] = 'd'
    for x in feet: g[H - 1][x + TM] = 'p'
    for i, (x, y) in enumerate(tail):
        if g[y][x + TM] == '.': g[y][x + TM] = 'p' if i == 0 else 'P'
    return tidy(outline([''.join(r) for r in g]))

# ---- SE (down-right): rump upper left, head lower right ------------------------------------------------------------
SE_BODY = [
    ".AAA.......",    # the hips, highest and furthest
    "AAAAAAp.p..",    # ears: near ear (left) and far ear on the lit skull
    "aaAAAAAAA..",    # back running into the skull
    "daaaaAeAAe.",    # near eye back on the cheek, far eye at the snout root
    ".daaaaaaaaa",    # snout coming out past the cheek
    "..dddaadaap",    # under-jaw, nose the lowest right point
]
SE_LEGS = {'nh': 3, 'ff': 6, 'nf': 8}            # near hind under the rump, far fore, near fore under the chin
SE_TAIL = {   # root (-1, 3) on the rump's back edge every frame; drags left and up the screen (behind him)
    -1: [(-1, 3), (-2, 3), (-3, 2), (-4, 2), (-5, 1)],
    0:  [(-1, 3), (-2, 3), (-3, 3), (-4, 2), (-5, 2)],
    1:  [(-1, 3), (-2, 3), (-3, 3), (-4, 3), (-5, 3)],
}

# ---- NE (up-right): round lit rump lower left (nearest), small head upper right, no face --------------------------
NE_BODY = [
    ".....p.p..",     # two ears
    "....AAAAa.",     # back of the head
    "..AAAAAaAp",     # neck shade, nose tip just showing past the head
    "AAAAAAAAd.",
    "aAAAAAAdd.",     # the round rump, lit on top, nearest you
    ".aaaaddd..",
]
NE_LEGS = {'nh': 1, 'fh': 3, 'nf': 6}
NE_TAIL = {   # root (-1, 4) on the rump; drags left and down (behind him, toward you)
    -1: [(-1, 4), (-2, 5), (-3, 5), (-4, 5), (-5, 4)],
    0:  [(-1, 4), (-2, 5), (-3, 5), (-4, 6), (-5, 6)],
    1:  [(-1, 4), (-2, 5), (-3, 6), (-4, 6), (-5, 7)],
}

def diag(body, legs, tails, step, tail):
    """step: 0 stand, 'A' near pair stretched (near hind back, near fore forward), 'B' the middle leg forward and the
    near pair gathered. Feet only slide along the ground row."""
    x = dict(legs)
    feet = dict(x)
    if step == 'A':
        for k in x:
            if k == 'nh': feet[k] -= 1
            elif k == 'nf': feet[k] += 1
    elif step == 'B':
        for k in x:
            if k not in ('nh', 'nf'): feet[k] += 1
            elif k == 'nh': feet[k] += 0
    return build(body, list(x.values()), list(feet.values()), tails[tail])

def _side_rows(k): return list(NS.SIDE[k])
def _s(b, t): return [''.join(r) for r in NS.s_frame(b, t)]
def _n(b, t): return [''.join(r) for r in NS.n_frame(b, t)]

def walk_views():
    v = {}
    st = _side_rows('stand')
    v['e'] = {'stand': st, 'walk': [st, _side_rows('step'), st, _side_rows('step')]}
    v['se'] = {'stand': diag(SE_BODY, SE_LEGS, SE_TAIL, 0, 0),
               'walk': [diag(SE_BODY, SE_LEGS, SE_TAIL, 0, 1), diag(SE_BODY, SE_LEGS, SE_TAIL, 'A', 0),
                        diag(SE_BODY, SE_LEGS, SE_TAIL, 0, -1), diag(SE_BODY, SE_LEGS, SE_TAIL, 'B', 0)]}
    v['ne'] = {'stand': diag(NE_BODY, NE_LEGS, NE_TAIL, 0, 0),
               'walk': [diag(NE_BODY, NE_LEGS, NE_TAIL, 0, 1), diag(NE_BODY, NE_LEGS, NE_TAIL, 'A', 0),
                        diag(NE_BODY, NE_LEGS, NE_TAIL, 0, -1), diag(NE_BODY, NE_LEGS, NE_TAIL, 'B', 0)]}
    v['s'] = {'stand': _s('stand', 'c'), 'walk': [_s(b, t) for b, t in NS.S_WALK]}
    v['n'] = {'stand': _n('stand', 'c'), 'walk': [_n(b, t) for b, t in NS.N_WALK]}
    return v

_V = walk_views()
VIEWS = {m: _V for m in MOBS}      # one drawing, three palettes (PALS[mob])

# =====================================================================================================================
# BITES
# Side ('e'): 18 x 8, the body on the same columns as SPR.rat (anchor on the left edge, as the stand), 2 spare columns
# on the right for the head going forward. Hind feet never move.
# =====================================================================================================================
E_WIND = _w([
    "................",
    "......kkkkkkkk..",
    ".....kAAAAAAppk.",   # ear laid back flat on the skull: 2 px of pink, outline only at its edge (owner, Dec 13: never black)
    "....kAaaaaaaAAAk",
    "P...kaaaaaaaAeAk",   # head down a row, mouth shut
    ".PPpkdaaaaaadaAp",
    "...kdkddddkddkk.",
    "....kpk...kpk...",
])
E_SMEAR = _w([   # head and shoulders 2 px forward, ear pinned flat; V jaw: nose, upper incisor, red mouth, lower jaw + incisor; near fore reaching forward
    "..................",
    "......kkkkkkkkkk..",
    ".....kAAAAAAAppAk.",   # ear pinned flat: pink, outline only at the edge
    "....kAaaaaaaaaAeAk",
    "....kaaaaaaaaaaaAp",
    "PPPpkdaaaaaaaaddrw",
    "...kdkddddddkdkdwk",
    "....kpk.....kpkkk.",
])
E_HIT = _w([   # head 2 px forward and a row down into the target; jaws shut: the two incisors meet under the nose; near fore braced forward
    "..................",
    "......kkkkkkkkk...",
    ".....kAAAAAAAppk..",   # ear pinned flat: pink, outline only at the edge
    "....kAaaaaaaaaAAk.",
    "....kaaaaaaaaaAeAk",
    "PPPpkdaaaaaaaaaaAp",
    "...kdkddddkddkdddw",
    "...kpk.....kpkkkkw",
])
E_REC = _w([
    ".............kk..",
    "......kkkkkkkpk..",   # ear back up, head 1 px forward, mouth shut
    ".....kAAAAAAAAAk.",
    "....kAaaaaaaaAeAk",
    "P...kaaaaaaaaaaAp",
    ".PPpkdaaaaaaaddk.",
    "...kdkddddkddk...",
    "....kpk....kpk...",
])

def _pad(rows, w):
    return [r.ljust(w, '.') for r in rows]

SIDE_BITES = {k: _pad(v, 18) for k, v in (('wind', E_WIND), ('smear', E_SMEAR), ('hit', E_HIT), ('rec', E_REC))}

# Front ('s'): 11 wide (1 spare column each side for the paws), feet on row 10 like the walk; a lunge adds rows below.
S_WIND = _w([   # head drawn in a row, ears pinned flat out to the sides (pink against the skull, never black), mouth shut
    "...........",
    "...........",
    "....kkk....",
    "...kAAAk...",
    "..kAaaaAk..",
    ".kppAAAppk.",
    "..kkAaAkk..",
    "..keaaaek..",
    "..kdaaadk..",
    "...kdadk...",
    "..pkkpkkp..",
])
S_SMEAR = _w([  # head lunges a row toward you; jaw drops open: nose, upper incisor, red mouth, lower incisor; paws reach out on the ground row
    "...........",
    "....kkk....",
    "...kAAAk...",
    "..kAaaaAk..",
    "..kaaaaak..",
    "..kaaaaak..",
    ".kppAAAppk.",
    "..kkAaAkk..",
    "..keaaaek..",
    "..kdapadk..",
    "pkkkdwdkkkp",
    "...kdrdk...",
    "....kwk....",
])
S_HIT = _w([    # jaws clamped: the two incisors meet, a 2 px tooth under the nose
    "...........",
    "....kkk....",
    "...kAAAk...",
    "..kAaaaAk..",
    "..kaaaaak..",
    "..kaaaaak..",
    ".kppAAAppk.",
    "..kkAaAkk..",
    "..keaaaek..",
    "..kdapadk..",
    ".pkkkwkkkp.",
    "....kwk....",
])
S_REC = _w([
    "...........",
    "....kkk....",
    "...kAAAk...",
    "..kAaaaAk..",
    "..kaaaaak..",
    ".kpkAAAkpk.",
    "..kkAaAkk..",
    "..keaaaek..",
    "..kdaaadk..",
    "...kdadk...",
    "..pkkpkkp..",
])
FRONT = {'wind': S_WIND, 'smear': S_SMEAR, 'hit': S_HIT, 'rec': S_REC}

# Back ('n'): 11 wide; the head thrusts away (up the screen), the front paws show at the shoulders, a glint of the
# incisors past the head when the jaw opens. Feet on the bottom row.
N_WIND = _w([   # head sunk into the shoulders, ears pinned, rump bunched
    "...........",
    "...........",
    "...kkkkk...",
    "..kpAAApk..",
    "..kAAAAAk..",
    ".kAAAAAAAk.",
    ".kAAAAAAAk.",
    ".kaAAAAAak.",
    "..kaaaaak..",
    "..kdkPkdk..",
    "..kp...pk..",
])
N_SMEAR = _w([  # head and neck thrust away (up the screen), ears pinned, front paws out at the shoulders, tail flicks
    "....kkk....",
    "...kpApk...",
    "...kaAak...",
    "..pkaAakp..",
    "..kAAAAAk..",
    ".kAAAAAAAk.",
    ".kAAAAAAAk.",
    ".kaAAAAAak.",
    "..kaaaaak..",
    "..kdkPkdk..",
    "..kp.P.pk..",
])
N_HIT = _w([    # head ducked down onto the target, front paws braced out either side
    "...........",
    "...........",
    "....kkk....",
    "...kpApk...",
    "..pkAAAkp..",
    ".kAAAAAAAk.",
    ".kAAAAAAAk.",
    ".kaAAAAAak.",
    "..kaaaaak..",
    "..kdkPkdk..",
    "..kp...pk..",
])
N_REC = _w([
    "...........",
    "...kkkkk...",
    "..kPAAAPk..",
    "...kaAak...",
    "..kAAAAAk..",
    ".kAAAAAAAk.",
    ".kAAAAAAAk.",
    ".kaAAAAAak.",
    "..kaaaaak..",
    "..kdkPkdk..",
    "..kp...pk..",
])
BACK = {'wind': N_WIND, 'smear': N_SMEAR, 'hit': N_HIT, 'rec': N_REC}

_B = {'e': SIDE_BITES, 's': FRONT, 'n': BACK}
BITES = {m: _B for m in MOBS}
# the feet (ground) row of every bite frame; side / back: the bottom row
FOOT = {'e': {k: len(v) - 1 for k, v in SIDE_BITES.items()}, 's': {k: 10 for k in FRONT},
        'n': {k: len(v) - 1 for k, v in BACK.items()}}
BITE_T = [0.15, 0.06, 0.12, 0.10]   # wind, smear, hit, rec (MOB_POSES rat t)

def check():
    for d, v in _V.items():
        for k in ['stand'] + list(range(4)):
            rows = v['stand'] if k == 'stand' else v['walk'][k]
            _w(rows)
            assert set(''.join(rows)) <= set('.kAadpPe'), (d, k)
            assert 'p' in rows[-1], (d, k, 'feet on the bottom row')
    for d, b in _B.items():
        for k, rows in b.items():
            _w(rows); assert set(''.join(rows)) <= set('.kAadpPewr'), (d, k)
            assert 'p' in rows[FOOT[d][k]], (d, k, 'feet row')

# =====================================================================================================================
# PREVIEWS (x8, true timings, exact colours), only when run as a script
# =====================================================================================================================
OUT = '/tmp/wp/smallrats'
GROUND = (138, 156, 124)
SHADOW = (112, 128, 100)
BEAT = 170
SCALE = 8
ORDER = [('e', False), ('se', False), ('s', False), ('se', True), ('e', True), ('ne', True), ('n', False), ('ne', False)]

def hexrgb(h): return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))

def paste(im, rows, pal, x0, y0, flip=False):
    W = len(rows[0])
    for y, r in enumerate(rows):
        for x, c in enumerate(r):
            if c != '.':
                X = x0 + (W - 1 - x if flip else x)
                if 0 <= X < im.width and 0 <= y0 + y < im.height: im.putpixel((X, y0 + y), hexrgb(pal[c]))

def body_cx(rows, flip=False):
    """Centre column of the body (tail left out), so the shadow sits under the rat, not under rat + tail."""
    xs = [x for r in rows for x, c in enumerate(r) if c not in '.P']
    cx = (min(xs) + max(xs)) // 2
    return len(rows[0]) - 1 - cx if flip else cx

def shadow(im, cx, by, rx):
    for y in range(by - 1, by + 2):
        for x in range(cx - rx, cx + rx + 1):
            if ((x - cx) / (rx + .5)) ** 2 + ((y - by) / 1.4) ** 2 <= 1 and 0 <= x < im.width and 0 <= y < im.height:
                im.putpixel((x, y), SHADOW)

def save_gif(frames, path, scale, dur):
    from PIL import Image
    cols = []
    for f in frames:
        for c in f.getdata():
            if c not in cols: cols.append(c)
    assert len(cols) <= 255, len(cols)
    flat = [v for c in cols for v in c] + [0] * (768 - 3 * len(cols))
    idx = {c: i for i, c in enumerate(cols)}
    out = []
    for f in frames:
        p = Image.new('P', f.size); p.putpalette(flat); p.putdata([idx[c] for c in f.getdata()])
        out.append(p.resize((f.width * scale, f.height * scale), Image.NEAREST))
    out[0].save(path, save_all=True, append_images=out[1:], duration=dur, loop=0, disposal=1, optimize=False)

def _img(w, h):
    from PIL import Image
    return Image.new('RGB', (w, h), GROUND)

def turntable(path):
    """The 8 standing frames (E, SE, S, SW, W, NW, N, NE) for all three colourways at x8, and the rows at x1 under."""
    from PIL import Image
    gap = 5; rowh = 14
    Wd = gap + sum(len(_V[d]['stand'][0]) + gap for d, _ in ORDER)
    im = _img(Wd, rowh * 3)
    for r, mob in enumerate(MOBS):
        x = gap; base = r * rowh + rowh - 2
        for d, fl in ORDER:
            rows = _V[d]['stand']; w = len(rows[0])
            shadow(im, x + body_cx(rows, fl), base, 4); paste(im, rows, PALS[mob], x, base - len(rows) + 1, fl)
            x += w + gap
    big = im.resize((im.width * SCALE, im.height * SCALE), Image.NEAREST)
    out = Image.new('RGB', (big.width, big.height + im.height + 6), GROUND)
    out.paste(big, (0, 0)); out.paste(im, (gap, big.height + 3)); out.save(path)
    return im

def compass(path):
    """8 directions walking their loops, 3 x 3 grid per colourway, colourways side by side."""
    cells = {'nw': (0, 0), 'n': (1, 0), 'ne': (2, 0), 'w': (0, 1), 'e': (2, 1), 'sw': (0, 2), 's': (1, 2), 'se': (2, 2)}
    src = {'nw': ('ne', True), 'w': ('e', True), 'sw': ('se', True)}
    cw, ch = 22, 15
    frames = []
    for i in range(4):
        im = _img(cw * 9 + 8, ch * 3)
        for m, mob in enumerate(MOBS):
            for d, (gx, gy) in cells.items():
                v, fl = src.get(d, (d, False))
                g = _V[v]['walk'][i]; w, h = len(g[0]), len(g)
                cx, base = m * (cw * 3 + 4) + gx * cw + cw // 2, gy * ch + ch - 2
                shadow(im, cx, base, 4); paste(im, g, PALS[mob], cx - body_cx(g, fl), base - h + 1, fl)
        frames.append(im)
    save_gif(frames, path, SCALE, BEAT)

def loop(path):
    """All three walking an oval loop: side within 22 degrees of flat, front/back past 68, diagonals between; 50 ms a
    GIF frame, the walk beat 170 ms; 30 px/s (TYPES.rat.spd)."""
    Wd, H = 120, 80
    frames, dt = [], 50
    rx, ry = 44, 22
    per = 2 * math.pi * math.sqrt((rx * rx + ry * ry) / 2)
    n = int(per / 30 * 1000 / dt)
    for i in range(n):
        im = _img(Wd, H)
        t = 2 * math.pi * i / n
        for m, mob in enumerate(MOBS):
            tt = t + m * 2 * math.pi / 3
            x, y = Wd / 2 + rx * math.cos(tt), 42 + ry * math.sin(tt)
            dx, dy = -rx * math.sin(tt), ry * math.cos(tt)
            a = math.degrees(math.atan2(abs(dy), abs(dx))); beat = (i * dt // BEAT) % 4; flip = dx < 0
            if a < 22: v = 'e'
            elif a < 68: v = 'se' if dy > 0 else 'ne'
            else: v, flip = ('s' if dy > 0 else 'n'), False
            g = _V[v]['walk'][beat]; w, h = len(g[0]), len(g); X, Y = int(round(x)), int(round(y))
            shadow(im, X, Y, 4); paste(im, g, PALS[mob], X - body_cx(g, flip), Y - h + 1, flip)
        frames.append(im)
    # draw back-to-front would matter only if they overlapped; the 120-degree spacing keeps them apart
    save_gif(frames, path, SCALE, dt)

def bites(path):
    """side | front | back for each colourway (rows), stand 0.6 s -> wind -> smear -> hit -> rec, true timings; side
    anchored left like the game, front/back centred, feet on the ground line (FOOT)."""
    seq = [('stand', 600)] + list(zip(('wind', 'smear', 'hit', 'rec'), [int(t * 1000) for t in BITE_T]))
    def get(d, k):
        if k == 'stand':
            rows = _V[d]['stand']; return rows, len(rows) - 1
        return _B[d][k], FOOT[d][k]
    widths = {d: max(len(get(d, k)[0][0]) for k, _ in seq) for d in 'esn'}
    above = max(get(d, k)[1] for d in 'esn' for k, _ in seq)
    below = max(len(get(d, k)[0]) - 1 - get(d, k)[1] for d in 'esn' for k, _ in seq)
    gap = 6; rowh = above + below + 5
    Wd = gap + sum(widths[d] + gap for d in 'esn')
    frames, durs = [], []
    for k, dur in seq:
        im = _img(Wd, rowh * 3)
        for m, mob in enumerate(MOBS):
            base = m * rowh + above + 2; x = gap
            for d in 'esn':
                rows, fy = get(d, k); fw = len(rows[0]); w = widths[d]
                x0 = x if d == 'e' else x + (w - fw) // 2
                shadow(im, x0 + (8 if d == 'e' else fw // 2), base, 5 if d == 'e' else 3)
                paste(im, rows, PALS[mob], x0, base - fy)
                x += w + gap
        frames.append(im); durs.append(dur)
    save_gif(frames, path, SCALE, durs)
    return frames

def strip(frames, path, scale=4):
    from PIL import Image
    s = Image.new('RGB', (frames[0].width * len(frames) + 2 * (len(frames) - 1), frames[0].height), (60, 60, 60))
    for i, f in enumerate(frames): s.paste(f, (i * (f.width + 2), 0))
    s.resize((s.width * scale, s.height * scale), Image.NEAREST).save(path)

if __name__ == '__main__':
    check()
    os.makedirs(OUT, exist_ok=True)
    tt = turntable(os.path.join(OUT, 'turntable.png'))
    tt.save(os.path.join(OUT, 'turntable-1x.png'))
    compass(os.path.join(OUT, 'compass.gif'))
    loop(os.path.join(OUT, 'loop.gif'))
    strip(bites(os.path.join(OUT, 'bites.gif')), os.path.join(OUT, 'bites-strip.png'))
    print({d: '%dx%d' % (len(_V[d]['stand'][0]), len(_V[d]['stand'])) for d in _V},
          {d: {k: '%dx%d' % (len(f[0]), len(f)) for k, f in _B[d].items()} for d in _B})
    print('wrote previews to', OUT)
