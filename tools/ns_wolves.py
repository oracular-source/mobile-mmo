"""Draft (Art 1, Nov 30): FRONT (south: walking toward the camera) and BACK (north: walking away) views for the wolf
family: the blight wolf, Old Scar (same body, browner, scars, milky blind eye, notched ear) and Greyfang (the bigger
silver leader: big ruff, dark saddle, two arrows in his side, ice-blue eyes). Not in the game yet.
Same approach as the approved horse views (tools/horse_south.py / horse_north.py): drawn by hand at real size, pixel by
pixel, in the game's colours, light from above, the black outline added round the outside by outline().
Frames: stand, step A, step B (a 4-beat loop in the game: stand, A, stand, B), feet on the bottom row, centred, never
mirrored. Back view: the tail swings a beat behind the hips.
python3 tools/ns_wolves.py            -> GIF clips in docs/media/clips/ (v0.292-ns-*.gif) and stills in /tmp/nsw/
import ns_wolves; ns_wolves.S_FRAMES['wolf']['stand'] -> list of text rows (letters in ns_wolves.PALS['wolf'])"""
import json, os, re, sys
from PIL import Image

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
K = 'k'

# ---------- colours (copied from js/data/sprites.js: REDO_PAL.wolf / .oldscar, WOLF_PAL.greyfang over PAL) ----------
PALS = {
    'wolf': {'k': '#0b0a0f', 'N': '#24242a', 'A': '#a9acb0', 'a': '#7d8086', 'd': '#55585f', 'D': '#3e4046',
             'b': '#6f7a5c', 'B': '#9ab06a', 'e': '#ff3b30', 'w': '#e8e2d4', 'r': '#7a1a22'},
    'oldscar': {'k': '#0b0a0f', 'N': '#24242a', 'A': '#9a948c', 'a': '#726c66', 'd': '#45413d', 'D': '#33302d',
                'b': '#6f7a5c', 'B': '#9ab06a', 'e': '#ff3b30', 'w': '#d8d0bc', 'r': '#7a1a22', 'S': '#c98a86',
                'G': '#c8c4bc'},
    'greyfang': {'k': '#0b0a0f', 'N': '#24262c', 'A': '#dfe3e8', 'a': '#aeb4be', 'd': '#6c7280', 'D': '#4e5360',
                 'm': '#9fe8ff', 'w': '#f4efe2', 'e': '#9fe8ff', 'S': '#d89a9a', 's': '#6e4a2a', 'f': '#e8e0cc',
                 'r': '#7a1a22'},
}

def outline(rows):
    """Pad by one pixel all round and put the black outline on every empty pixel touching a coloured one."""
    W, H = len(rows[0]) + 2, len(rows) + 2
    g = [['.'] * W for _ in range(H)]
    for y, r in enumerate(rows):
        assert len(r) == W - 2, (y, r)
        for x, c in enumerate(r): g[y + 1][x + 1] = c
    o = [r[:] for r in g]
    for y in range(H):
        for x in range(W):
            if g[y][x] != '.': continue
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                X, Y = x + dx, y + dy
                if 0 <= X < W and 0 <= Y < H and g[Y][X] not in '.k':
                    o[y][x] = K; break
    return [''.join(r) for r in o]

def put(g, x, y, c):
    if 0 <= y < len(g) and 0 <= x < len(g[0]): g[y][x] = c

def build(top, legs, lift, W):
    """top: the hand-drawn rows above the legs (fill only). legs: list of (name, cols, top_row, foot_row, colours) where
    colours = (upper, lower, paw). lift: {name: px} for this frame. Rows below the top are filled from the legs."""
    H = max(l[3] for l in legs) + 1
    g = [list(r) for r in top] + [['.'] * W for _ in range(H - len(top))]
    for name, cols, t, f, (up, lo, paw) in legs:
        l = lift.get(name, 0); foot = f - l
        for y in range(t, foot + 1):
            for i, x in enumerate(cols):
                c = paw if y == foot else (up if y < t + (foot - t) // 2 else lo)
                if g[y][x] in '.D' or y >= len(top): g[y][x] = c
        if l:   # a lifted paw: the row under it shows the pad, dark
            for x in cols: put(g, x, foot, 'N' if l >= 1 else paw)
    return [''.join(r) for r in g]

def rows_of(lines):
    w = len(lines[0])
    for l in lines: assert len(l) == w, (l, len(l), w)
    return list(lines)

def mark(rows, marks):
    """Copy rows with single pixels changed: marks = {(x, y): letter} in fill coordinates (before the outline)."""
    g = [list(r) for r in rows]
    for (x, y), c in marks.items(): g[y][x] = c
    return [''.join(r) for r in g]

# =====================================================================================================================
# BLIGHT WOLF (and Old Scar): fill 11 x 15, 13 x 17 with the outline (narrowed from 15 x 17, Nov 30); the side view is 27 x 14.
# Light from above. Facing right the side view shows his RIGHT flank (the blight patch, Old Scar's scars and milky eye),
# so from the front those marks sit on our LEFT, from behind on our RIGHT.
# =====================================================================================================================
# FRONT (south). Read top down: two tall ears (dark inside), the flat lit skull, red eyes high on each side of the muzzle
# ridge, the long muzzle foreshortened toward us (lit ridge, its own outline) ending in the dark nose, bared teeth under
# it, the shoulders in shade behind the head, the chest, front legs straight down, the hind legs darker and a row
# shorter just outside them (further away), a dark belly between the front legs.
WOLF_S_TOP = rows_of([   # lean pass (owner, Nov 30): 2 px narrower, no shoulders past the cheeks, chest tapers
    "..A.....A..",
    "..Aa...aA..",
    ".AdaAAAadA.",
    ".aAAAAAAAa.",
    "dadeAAAedad",
    "dd.daAad.dd",
    ".BA.aAa.Ad.",
    ".bA.aAa.Ad.",
    ".dAkNNNkAd.",
    "..dAkrkAd..",
    "..daAwAad..",
])
WOLF_S_LEGS = {   # stand, step A (his right fore + left hind up), step B (the other pair); hind legs end a row higher
    's': ["..DaD.aDD..",
          "..Dad.adD..",
          "...ad.ad...",
          "...aa.aa...", ],
    'a': ["..DaD.aDD..",
          "..Dad.ad...",
          "...aa.ad...",
          "......aa...", ],
    'b': ["..DaD.aDD..",
          "...ad.adD..",
          "...ad.aa...",
          "...aa......", ],
}
# BACK (north). Two ear tips and the back of the head beyond the body, a dark nape, the shoulders and the back lit from
# above with the spine a shade darker, the blight patch on his right flank, the rump's two lit tops, the tail (darker,
# its own outline, a light tip) hanging down between the thighs, the hind legs.
WOLF_N_TOP = rows_of([   # lean pass (owner, Nov 30): body 9 px across instead of 11, head unchanged
    "..A.....A..",
    "..AA...AA..",
    "..aAAAAAa..",
    "...dAAAd...",
    "..dAAAAAd..",
    ".daAAAAAad.",
    ".daaAAABbd.",
    ".daaAAAaad.",
    ".daAadaAad.",
    ".dAAkdkAAd.",
])
WOLF_N_BOT = [".daakdkaad.",
              ".dd.....dd.",
              ".ad.....da.",
              ".ad.....da.",
              ".aa.....aa."]
WOLF_TAIL = ["", "a", "d", "D"]   # rows 1..3 of the bottom part, one pixel wide at column 5 (+ sway), so it never touches a leg

def wolf_n_bottom(leg, tail):
    """leg: 's' / 'a' (our left hind lifted) / 'b' (our right hind lifted); tail: -1 / 0 / +1 column sway."""
    a = [list(r) for r in WOLF_N_BOT]
    for r in (1, 2, 3):
        for i, c in enumerate(WOLF_TAIL[r]):
            if c != '.': a[r][5 + i + tail] = c
    # the lifted hind paw: the leg ends a row higher
    for side, (x0, x1) in (('a', (1, 2)), ('b', (8, 9))):
        if leg == side:
            a[4][x0] = a[4][x1] = '.'
            a[3][x0], a[3][x1] = 'a', 'a'
    return [''.join(r) for r in a]

# =====================================================================================================================
# GREYFANG: fill 19 x 19, 21 x 21 with the outline (side view 41 x 21): the same apparent scale as his side view, about
# one and a half blight wolves. Silver, a big pale ruff framing the face, a dark saddle down the back, ice-blue eyes in a
# dark mask, a snarl, two broken hunters' arrows in his right side (our left from the front, our right from behind).
# =====================================================================================================================
GF_S_TOP = rows_of([
    "....f..A.......A...",
    "..f.s..Aa.....aA...",
    "..s.s.AdaAAAAAadA..",
    "..sDDaAAAAAAAAAaDD.",
    "..DDDdaAAAAAAAadDD.",
    "..DDddkeaAAAaekddD.",
    ".aADddd.aAa.dddDAa.",
    ".AaaDdd.aAa.ddDaaA.",
    ".wAaaDd.aAa.dDaaAw.",
    "..AAaad.NNN.daaAA..",
    ".wAaAaadwrwdaaAaAw.",
    "..wAaAaadrdaaAaAw..",
    "...wAaAaadaaAaAw...",
    "....aAaAaAaAaAa....",
])
GF_S_LEGS = {
    's': ["....D.aD...aD.D....",
          "....D.aD...aD.D....",
          "....D.ad...ad.D....",
          "....D.ad...ad.D....",
          "......aa...aa......", ],
    'a': ["....D.aD...aD.D....",
          "....D.aD...aD......",
          "......ad...ad.D....",
          "......aa...ad......",
          "...........aa......", ],
    'b': ["....D.aD...aD.D....",
          "......aD...aD.D....",
          "....D.ad...ad......",
          "......ad...aa......",
          "......aa...........", ],
}
GF_N_TOP = rows_of([
    ".....A.......A.....",
    ".....AA.....AA.....",
    ".....AaAAAAAaA.....",
    "...wAaaAAAAAaaAw...",
    "..wAaAaDDDDDaAaAw..",
    ".wAaAaDDDDDDDaAaAw.",
    "..AAaadDDDDDdkfkA..",
    "..AAAaadDDDdakskf..",
    "..AAAaadDDDdaksks..",
    "..AAAaaadDdaaakska.",
    ".dAAAaaadDdaaaaAAd.",
    ".dAAAaadkDkdaaAAAd.",
])
GF_N_BOT = [".daAAadkdDDkdaAAad.",
            ".ddaaad.....daaadd.",
            "..dadd.......ddad..",
            "...ad.........da...",
            "...ad.........da...",
            "...ad.........da...",
            "...aa.........aa..."]
GF_TAIL = ["", ".adD", ".adD", ".dDD", ".DDk"]   # rows 1..4 of the bottom part, from column 7 (+ sway)

def gf_n_bottom(leg, tail):
    a = [list(r) for r in GF_N_BOT]
    for r in (1, 2, 3, 4):
        for i, c in enumerate(GF_TAIL[r]):
            if c != '.': a[r][7 + i + tail] = c
    for side, (x0, x1) in (('a', (3, 4)), ('b', (14, 15))):
        if leg == side:
            a[6][x0] = a[6][x1] = '.'
            a[5][x0], a[5][x1] = 'a', 'a'
    return [''.join(r) for r in a]

# Old Scar: the blight wolf's grids, browner (his palette), no blight; a milky blind right eye with a scar through it,
# the right ear's tip gone (our left from the front, our right from behind), a long scar across his right flank.
OS_S_MARKS = {(3, 4): 'G', (3, 3): 'S', (3, 5): 'S', (2, 0): '.', (1, 6): 'd', (1, 7): 'd'}
OS_N_MARKS = {(8, 0): '.', (7, 6): 'a', (7, 5): 'S', (8, 6): 'S', (9, 7): 'S'}

def build_views():
    S, N = {}, {}
    for mob in ('wolf', 'oldscar'):
        top_s = mark(WOLF_S_TOP, OS_S_MARKS) if mob == 'oldscar' else WOLF_S_TOP
        top_n = mark(WOLF_N_TOP, OS_N_MARKS) if mob == 'oldscar' else WOLF_N_TOP
        fs = {k: outline(top_s + WOLF_S_LEGS[k]) for k in 'sab'}
        fn = {(l, t): outline(top_n + wolf_n_bottom(l, t)) for l, t in (('s', 0), ('s', -1), ('a', 0), ('s', 1), ('b', 0))}
        S[mob] = {'stand': fs['s'], 'walk': [fs['s'], fs['a'], fs['s'], fs['b']]}
        # the tail lags the hips a beat: centre while the left hind swings, out to the right, centre, out to the left
        N[mob] = {'stand': fn[('s', 0)], 'walk': [fn[('s', -1)], fn[('a', 0)], fn[('s', 1)], fn[('b', 0)]]}
    fs = {k: outline(GF_S_TOP + GF_S_LEGS[k]) for k in 'sab'}
    fn = {(l, t): outline(GF_N_TOP + gf_n_bottom(l, t)) for l, t in (('s', 0), ('s', -1), ('a', 0), ('s', 1), ('b', 0))}
    S['greyfang'] = {'stand': fs['s'], 'walk': [fs['s'], fs['a'], fs['s'], fs['b']]}
    N['greyfang'] = {'stand': fn[('s', 0)], 'walk': [fn[('s', -1)], fn[('a', 0)], fn[('s', 1)], fn[('b', 0)]]}
    return S, N

S_FRAMES, N_FRAMES = build_views()

# =====================================================================================================================
# Export: GIF clips at true speed (the game's walk beat is 1/6 s: js/render.js walkFrame), enlarged by a whole number
# with nearest-pixel resizing, exact colours (an indexed palette built from the frames: no dithering, no smoothing).
# =====================================================================================================================
GROUND = (138, 156, 124)        # bright plain mid grey-green
SHADOW = (112, 128, 100)
BEAT = 170                      # ms a walk frame (game: 167)
CLIPS = os.path.join(ROOT, 'docs', 'media', 'clips')

def side_frames(mob):
    """The live side-view walk from js/data/sprites.js: REDO_SPR (wolf, oldscar) / WOLF_SPR.greyfang."""
    src = open(os.path.join(ROOT, 'js', 'data', 'sprites.js')).read()
    if mob == 'greyfang':
        def arr(key):
            m = re.search(r'\b%s:\[(.*?)\]' % key, src[src.index('const WOLF_SPR'):])
            return json.loads('[' + m.group(1) + ']')
        st, sp = arr('greyfang'), arr('greyfangstep')
        pal = PALS['greyfang']
    else:
        R = json.loads(re.search(r'const REDO_SPR=(\{.*?\});\n', src).group(1))
        P = json.loads(re.search(r'const REDO_PAL=(\{.*?\});\n', src).group(1))
        st, sp, pal = R[mob], R[mob + 'step'], P[mob]
    return [st, sp, st, sp], pal

def hexrgb(h): return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))

def paste(im, rows, pal, x0, y0, flip=False):
    W = len(rows[0])
    for y, r in enumerate(rows):
        for x, c in enumerate(r):
            if c != '.':
                X = x0 + (W - 1 - x if flip else x)
                if 0 <= X < im.width and 0 <= y0 + y < im.height: im.putpixel((X, y0 + y), hexrgb(pal[c]))

def shadow(im, cx, by, rx):
    for y in range(by - 1, by + 2):
        for x in range(cx - rx, cx + rx + 1):
            if ((x - cx) / (rx + .5)) ** 2 + ((y - by) / 1.6) ** 2 <= 1 and 0 <= x < im.width and 0 <= y < im.height:
                im.putpixel((x, y), SHADOW)

def save_gif(frames, path, scale, dur):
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

def clip_views(mob, path, scale=6):
    """Side walk | front walk | back walk, side by side, feet on one line, one 4-beat loop."""
    sf, spal = side_frames(mob)
    sw, sh = len(sf[0][0]), len(sf[0])
    fw, fh = len(S_FRAMES[mob]['stand'][0]), len(S_FRAMES[mob]['stand'])
    gap = 8; H = max(sh, fh) + 6; W = gap + sw + gap + fw + gap + fw + gap
    base = H - 3
    frames = []
    for i in range(4):
        im = Image.new('RGB', (W, H), GROUND)
        x = gap
        shadow(im, x + sw // 2, base, sw // 3); paste(im, sf[i], spal, x, base - sh + 1); x += sw + gap
        shadow(im, x + fw // 2, base, fw // 3); paste(im, S_FRAMES[mob]['walk'][i], PALS[mob], x, base - fh + 1); x += fw + gap
        shadow(im, x + fw // 2, base, fw // 3); paste(im, N_FRAMES[mob]['walk'][i], PALS[mob], x, base - fh + 1)
        frames.append(im)
    save_gif(frames, path, scale, BEAT)
    return frames

def clip_turn(path, mob='wolf', scale=5):
    """A blight wolf walking a rounded loop: side-on along the flat legs, front view walking down, back view walking up;
    the view changes past 60 degrees from flat and changes back under 50 (as the horses do), so the corners don't flicker."""
    import math
    sf, spal = side_frames(mob)
    W, H = 120, 84
    x0, y0, x1, y1, r = 26, 24, 94, 70, 12       # the loop the feet follow (rounded rectangle)
    pts = []
    def seg(a, b, n):
        for i in range(n): pts.append((a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n))
    def arc(cx, cy, a0, a1, n):
        for i in range(n):
            t = math.radians(a0 + (a1 - a0) * i / n); pts.append((cx + r * math.cos(t), cy + r * math.sin(t)))
    step = 1.4                                    # px per GIF frame at 50 ms = 28 px/s
    def L(a, b): return max(1, int(math.dist(a, b) / step))
    A = r * math.pi / 2
    seg((x0 + r, y0), (x1 - r, y0), L((x0 + r, y0), (x1 - r, y0))); arc(x1 - r, y0 + r, -90, 0, int(A / step))
    seg((x1, y0 + r), (x1, y1 - r), L((x1, y0 + r), (x1, y1 - r))); arc(x1 - r, y1 - r, 0, 90, int(A / step))
    seg((x1 - r, y1), (x0 + r, y1), L((x1 - r, y1), (x0 + r, y1))); arc(x0 + r, y1 - r, 90, 180, int(A / step))
    seg((x0, y1 - r), (x0, y0 + r), L((x0, y1 - r), (x0, y0 + r))); arc(x0 + r, y0 + r, 180, 270, int(A / step))
    view, face, frames = 'side', 1, []
    dt = 50
    for i, (x, y) in enumerate(pts):
        nx, ny = pts[(i + 1) % len(pts)]
        dx, dy = nx - x, ny - y
        ang = math.degrees(math.atan2(abs(dy), abs(dx)))
        if view == 'side' and ang > 60: view = 'ns'
        elif view == 'ns' and ang < 50: view = 'side'
        if abs(dx) > 0.05: face = 1 if dx > 0 else -1
        beat = (i * dt // BEAT) % 4
        im = Image.new('RGB', (W, H), GROUND)
        if view == 'side':
            g, pal, flip = sf[beat], spal, face < 0
        else:
            g, pal, flip = (S_FRAMES if dy > 0 else N_FRAMES)[mob]['walk'][beat], PALS[mob], False
        w, h = len(g[0]), len(g)
        X, Y = int(round(x)), int(round(y))
        shadow(im, X, Y, max(4, w // 3)); paste(im, g, pal, X - w // 2, Y - h + 1, flip)
        frames.append(im)
    save_gif(frames, path, scale, dt)
    return frames

def main():
    os.makedirs('/tmp/nsw', exist_ok=True)
    for mob, name in (('wolf', 'wolf'), ('oldscar', 'oldscar'), ('greyfang', 'greyfang')):
        p = os.path.join(CLIPS, 'v0.292-ns-%s.gif' % name)
        fr = clip_views(mob, p)
        for s in (1, 3, 6): fr[1].resize((fr[1].width * s, fr[1].height * s), Image.NEAREST).save('/tmp/nsw/still-%s-x%d.png' % (name, s))
        print('wrote', p)
    p = os.path.join(CLIPS, 'v0.292-ns-wolfturn.gif'); fr = clip_turn(p); print('wrote', p, len(fr), 'frames')
    strip = Image.new('RGB', (fr[0].width * 4, fr[0].height))
    for j, k in enumerate(range(0, len(fr), len(fr) // 4)):
        if j < 4: strip.paste(fr[k], (j * fr[0].width, 0))
    strip.resize((strip.width * 3, strip.height * 3), Image.NEAREST).save('/tmp/nsw/still-turn.png')

if __name__ == '__main__':
    main()
