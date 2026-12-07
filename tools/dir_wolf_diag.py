"""Draft (Art 1, Dec 6, wolf pilot): three-quarter DIAGONAL walk views for the blight wolf and Old Scar. Not in the game.
'se' = walking down-right (toward the camera): face three-quarter, muzzle down-right, his right flank and blight patch,
the far legs darker and a row higher, the hindquarters smaller and up-left, tail trailing up-left.
'ne' = walking up-right (away): back of the head and ears upper-right, the spine running down-left to the rump nearest
us, the tail hanging off the rump (swinging a beat late, like the back view), his right flank with the blight patch.
Left-facing diagonals (sw / nw) are these mirrored. Drawn pixel by pixel at real size in the game's colours, light from
above; the black outline is added by ns_wolves.outline(). Frames: stand, A (near fore + far hind up), B (the other
pair); walk loop [stand, A, stand, B]; a lifted paw ends a row higher.
python3 tools/dir_wolf_diag.py   -> compass previews in /tmp/wp/diag/
import dir_wolf_diag as D; D.DIAG['wolf']['se']['walk'] -> 4 frames of text rows (outline applied)"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ns_wolves as W

def rows_of(lines):
    w = len(lines[0])
    for l in lines: assert len(l) == w, (l, len(l), w)
    return list(lines)

# ---------------------------------------------------------------------------------------------------------------------
# SE (walking down-right). Fill 19 x 15, 21 x 17 with the outline (side 27 wide, front 13: it sits between them).
# Read it: two ears up top (his right ear nearer, on our left), the lit skull, his right eye left of the muzzle ridge and
# the left eye peeking past it, the muzzle angled down-right to the nose, teeth under it; the shoulders and flank in
# light, the blight patch mid-flank, the back sloping up-left to a smaller rump, the tail trailing off it up-left.
# Legs: near fore lowest (bottom row), far fore a row higher and darker, near hind higher again, far hind highest.
# ---------------------------------------------------------------------------------------------------------------------
SE_TOP = rows_of([   # pass 4 (main chat, Dec 6): tail low and thin, smooth rump line, belly up a row
    "...........A...A...",   # 0  ear tips (his right ear nearer, on our left)
    "...........Aa..aA..",   # 1
    "..........AdaAAadA.",   # 2  skull
    "...AAAAAAAAaAAAAAAa",   # 3  back, one smooth line to the rump | brow
    ".dAaaabBbaadeAAAAea",   # 4  tail root (dark) | flank, blight | right eye, muzzle ridge, left eye
    "d.ddaaabbaddaaAAAAA",   # 5  tail trailing back and down | muzzle angles down-right
    "a..daaaaaaadddaAAAN",   # 6  light tail tip | nose
    "...dd..ddaad..dwrw.",   # 7  thighs, chest (belly bottom) | teeth
])
# legs: (name, cols, top row, foot row, (upper, lower, paw), forward step dx when lifted)
SE_LEGS = [
    ('nh', (3, 4), 8, 12, ('a', 'd', 'a')),     # near (right) hind
    ('fh', (6,), 8, 11, ('D', 'D', 'd')),       # far (left) hind: darker, one wide, highest
    ('nf', (9, 10), 8, 14, ('a', 'd', 'a')),    # near (right) fore: the lowest paw
    ('ff', (12,), 8, 13, ('D', 'D', 'd')),      # far (left) fore
]

# ---------------------------------------------------------------------------------------------------------------------
# NE (walking up-right). Fill 19 x 15, 21 x 17 with the outline.
# Read it: ear tips and the back of the head upper-right (no face; a sliver of muzzle past the near cheek), a dark nape,
# the spine lit from above running down-left to the rump nearest us (two lit tops like the back view), his right flank
# below the spine in shade with the blight patch, the tail hanging off the rump's lower-left (swinging a beat late).
# Legs: near hind lowest (bottom row), far hind a row higher, near fore higher, far fore highest (furthest away).
# ---------------------------------------------------------------------------------------------------------------------
NE_TOP = rows_of([
    "............A...A..",   # 0  ear tips
    "............AA..AA.",   # 1
    "............aAAAAAa",   # 2  back of the head | muzzle top peeking out up-right
    "...........ddaAAAaN",   # 3  nape | nose tip past the cheek
    ".........AAAAdaAAd.",   # 4  withers | jaw
    "......AAAAAAaadd...",   # 5  spine (lit)
    "...AAAAAAaaaBbad...",   # 6  | flank, blight
    ".AAAAAaaaaaabbd....",   # 7  rump top
    "AAaAAAaaaaaaaad....",   # 8  rump (nearest us)
    "daaaadaadddddd.....",   # 9  thighs, belly
])
NE_LEGS = [
    ('fh', (4,), 10, 13, ('D', 'D', 'd')),      # far (left) hind, just behind the near one
    ('nh', (6, 7), 10, 14, ('a', 'd', 'a')),    # near (right) hind: the lowest paw
    ('ff', (10,), 10, 12, ('D', 'D', 'd')),     # far (left) fore: highest
    ('nf', (12, 13), 10, 13, ('a', 'd', 'a')),  # near (right) fore
]
NE_TAIL = [(10, 'a'), (11, 'd'), (12, 'D')]   # (row, colour) at column 1 (+ sway), hanging off the rump's back end

H = 15

def paint_legs(top, legs, lifted, fwd):
    """Rows below the top filled from the legs. A lifted leg ends a row higher, its paw one column forward."""
    g = [list(r) for r in top] + [['.'] * len(top[0]) for _ in range(H - len(top))]
    for name, cols, t, f, (up, lo, paw) in legs:
        up_ = name in lifted
        foot = f - 1 if up_ else f
        for y in range(t, foot + 1):
            for x in cols:
                i = cols.index(x)
                c = paw if y == foot else (up if i == 0 else lo)   # lit left column, shaded right, light paw
                if len(cols) == 1: c = paw if y == foot else up
                if y == foot and up_ and len(cols) > 1: x += fwd   # near paws reach forward
                if g[y][x] == '.' or y >= len(top): g[y][x] = c
    return g

def build(view, mob, lifted, tail=0):
    top = SE_TOP if view == 'se' else NE_TOP
    legs = SE_LEGS if view == 'se' else NE_LEGS
    g = paint_legs(top, legs, lifted, 1)
    if view == 'ne':
        for y, c in NE_TAIL:
            x = 1 + tail
            if g[y][x] in '.': g[y][x] = c
    if mob == 'oldscar':
        for (x, y), c in (OS_SE_MARKS if view == 'se' else OS_NE_MARKS).items(): g[y][x] = c
    return W.outline([''.join(r) for r in g])

# Old Scar: brown palette, the blight patch painted over with fur, a milky blind right eye with a scar through it, the
# right ear's tip gone, a long scar across his right flank.  SE: his right eye/ear are the near ones (our left).
# NE: no face; his right ear is the one on our right; flank scar below the spine.
OS_SE_MARKS = {(6, 4): 'a', (7, 4): 'a', (8, 4): 'a', (7, 5): 'a', (8, 5): 'a',      # no blight
               (12, 4): 'G', (12, 3): 'S', (12, 5): 'S', (11, 0): '.',              # milky eye + scar, notched ear
               (5, 5): 'S', (6, 6): 'S', (7, 6): 'S', (8, 7): 'S'}                   # flank scar
OS_NE_MARKS = {(12, 6): 'a', (13, 6): 'a', (12, 7): 'a', (13, 7): 'a',               # no blight
               (16, 0): '.',                                                         # notched right ear
               (9, 6): 'S', (10, 7): 'S', (11, 7): 'S', (12, 8): 'S'}                # flank scar

def views(mob):
    out = {}
    se = {k: build('se', mob, l) for k, l in (('s', ()), ('a', ('nf', 'fh')), ('b', ('ff', 'nh')))}
    out['se'] = {'stand': se['s'], 'walk': [se['s'], se['a'], se['s'], se['b']]}
    # back three-quarter: the tail lags the hips a beat (as ns_wolves.N_FRAMES)
    ne = {(l, t): build('ne', mob, lift, t) for l, lift, t in
          (('s', (), 0), ('s', (), -1), ('a', ('nf', 'fh'), 0), ('s', (), 1), ('b', ('ff', 'nh'), 0))}
    out['ne'] = {'stand': ne[('s', 0)], 'walk': [ne[('s', -1)], ne[('a', 0)], ne[('s', 1)], ne[('b', 0)]]}
    return out

DIAG = {mob: views(mob) for mob in ('wolf', 'oldscar')}
ATK = {}

# ---------------------------------------------------------------------------------------------------------------------
# Preview: an 8-direction compass per mob, each view walking its 4-beat loop at true speed (170 ms), x6, exact colours.
# ---------------------------------------------------------------------------------------------------------------------
def compass(mob, path, scale=6):
    from PIL import Image
    sf, spal = W.side_frames(mob)
    P = W.PALS[mob]
    # (rows per beat, palette, flip) for each compass point, laid out on a 3 x 3 grid around an empty centre
    dirs = {
        'n': ([W.N_FRAMES[mob]['walk'][i] for i in range(4)], P, False, (1, 0)),
        'ne': (DIAG[mob]['ne']['walk'], P, False, (2, 0)),
        'e': (sf, spal, False, (2, 1)),
        'se': (DIAG[mob]['se']['walk'], P, False, (2, 2)),
        's': ([W.S_FRAMES[mob]['walk'][i] for i in range(4)], P, False, (1, 2)),
        'sw': (DIAG[mob]['se']['walk'], P, True, (0, 2)),
        'w': (sf, spal, True, (0, 1)),
        'nw': (DIAG[mob]['ne']['walk'], P, True, (0, 0)),
    }
    cw, ch = 33, 22
    frames = []
    for i in range(4):
        im = Image.new('RGB', (cw * 3, ch * 3), W.GROUND)
        for d, (fr, pal, flip, (gx, gy)) in dirs.items():
            g = fr[i]; w, h = len(g[0]), len(g)
            cx, base = gx * cw + cw // 2, gy * ch + ch - 3
            W.shadow(im, cx, base, max(4, w // 3))
            W.paste(im, g, pal, cx - w // 2, base - h + 1, flip)
        frames.append(im)
    W.save_gif(frames, path, scale, W.BEAT)
    return frames

if __name__ == '__main__':
    os.makedirs('/tmp/wp/diag', exist_ok=True)
    for mob in ('wolf', 'oldscar'):
        p = '/tmp/wp/diag/compass-%s.gif' % mob
        compass(mob, p); print('wrote', p)
    for mob in DIAG:
        for v in DIAG[mob]:
            f = DIAG[mob][v]['stand']; print(mob, v, len(f[0]), 'x', len(f))
