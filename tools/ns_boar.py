"""Draft (Art 1, v0.292): the thornback boar seen from the FRONT (south: walking toward the camera) and from BEHIND
(north: walking away), to sit beside the side view the game draws today (REDO_SPR.boar / boarstep, 28 x 15).
Not in the game yet. Follows the horse north/south views (docs/area-rules.md, "Horse north/south views").

Frames are 15 x 17 text grids, drawn pixel by pixel at real size (never drawn big and shrunk), hooves on the bottom
rows, centred on column 7, never mirrored in the game. Same colours, black outline and light from above as the side boar
(palette = REDO_PAL.boar). Camera a little above, so the back shows above the head (front) or beyond the rump (back).

South (toward you): the thorn ridge comes down the middle of the back toward you and ends between the ears; a wedge head
(wide at the brow, narrowing to the snout), two red eyes on the sides, ears out at the top corners, a pink snout disc with
two nostrils low down, and two white tusks curving up beside it; short front legs under the shoulders, the hind hooves
peeking out a row higher (further away) just inside them.
North (going away): ear tips beyond the bristly mane, the thorn ridge running down the far half of the back, then two
round haunches with lit tops and a thin tail with a tuft hanging down the middle; short hind legs with the thin front legs
showing a row higher in the gap between them. The tail swings a frame behind the steps.

Walk = 4 frames (stand, step A, stand, step B) like the game's walkFrame (a frame every 1/6 s, so 167 ms):
step A lifts the left front and right hind hoof, step B the other pair.

python3 tools/ns_boar.py   -> docs/media/clips/v0.292-ns-boar.gif, v0.292-ns-boarturn.gif, stills in /tmp/ns_boar/
"""
import math, os, re, json
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..')

# REDO_PAL.boar from js/data/sprites.js (same colours as the side view)
PAL = {'k': '#0b0a0f', 'A': '#8a6448', 'a': '#6a4a34', 'd': '#43301f', 'D': '#2e2016', 'T': '#e0d4b4', 't': '#a8987a',
       'p': '#a0706a', 'e': '#ff3b30', 'w': '#efe6cc', 'h': '#3a2a1e'}
W, H = 15, 17
WALK_MS = 167          # js/render.js walkFrame: floor(walk*6)%4, walk += dt -> a frame every 1/6 s
GROUND = (85, 112, 74)  # the same plain ground as the horse clips

def mirror(rows): return [r[::-1] for r in rows]

# ---------- south: coming toward you ----------
def M(half):
    """Rows drawn as their left half up to the middle column; the right half is the same picture reversed (a symmetric
    body, light from above). Only the step rows, which differ left and right, are written out in full."""
    return [r + r[-2::-1] for r in half]

# ---------- south: coming toward you ----------
S_STAND = M([
    ".......k",
    "......kT",     # the thorn ridge, nearest thorn at the bottom, ending on the top of the head
    "...kkkTt",
    ".kkAhAkT",
    "kAhAAhTt",
    "khkaAkkT",     # ear tips break the outline at the top corners
    "khhkkAAA",
    "kdkkaeaA",     # red eyes on the sides of the brow
    "kdakaaaa",
    "kddkaaaa",
    "kdkwkaaa",     # tusk tips, curving up beside the snout
    "kDkwkphp",     # the snout disc with two nostrils
    "kDkkwkpp",
    ".kdDkkkk",
    ".kdDkhk.",     # front legs under the shoulders; hind hooves a row higher, just inside
    ".khhkk..",
    "..kk....",
])
S_STEP_A = S_STAND[:14] + [   # the left front hoof up a row, the right hind tucked up out of sight
    ".khhkhk.kkkDdk.",
    "..kk.k....khhk.",
    "...........kk..",
]
S_STEP_B = mirror(S_STEP_A)

# ---------- north: going away ----------
N_BASE = M([            # without the tail (drawn per frame so it can swing)
    ".......k",
    "....k.kT",     # ear tips just beyond the mane, beside the ridge
    "..kkhkTt",
    ".kAhAhkT",     # the bristly mane and the thorn ridge on the far half of the back
    "kAhAAhTt",
    "kahAAhkT",
    "kdaAhAAh",
    "kdaaAAAa",
    ".kdaaaaa",     # a waist: shoulders and rump read as two masses
    "kdaAAAaa",     # two round haunches with lit tops, the rump's widest row
    "kaAAAAaa",
    "kdaAAaad",
    ".kdaaadd",
    ".kdDdkkk",     # thighs parting below the tail
    ".kdDkhk.",     # short hind legs; the front hooves show in the gap, a row higher
    ".khhkk..",
    "..kk....",
])
N_LEGS_A = [             # rows 13-16 for step A: left hind and right front hooves up
    ".kdDdkkkkhdDdk.",
    ".khhkhk..kkDdk.",
    "..kk.k....khhk.",
    "...........kk..",
]
def with_tail(rows, sway):
    """The tail: a thin dark stalk from the top of the rump, a tuft at the end that swings sway px (-1, 0, 1)."""
    g = [list(r) for r in rows]
    for y in (9, 10): g[y][7] = 'h'
    g[11][7 + sway] = 'h'                   # the lower stalk leans toward the tuft
    for x in (6, 7, 8): g[12][x + sway] = 'h'
    g[13][7 + sway] = 'h'                   # the tip hangs into the top of the gap between the thighs
    if g[14][7 + sway] == '.': g[14][7 + sway] = 'k'   # keep the outline closed under it
    return [''.join(r) for r in g]
N_STEP_A_BASE = N_BASE[:13] + N_LEGS_A
N_STEP_B_BASE = N_BASE[:13] + mirror(N_LEGS_A)

S_FRAMES = {'stand': [S_STAND], 'walk': [S_STAND, S_STEP_A, S_STAND, S_STEP_B]}
# the tail swings a frame behind the steps: left after step B, centre on A, right after A, centre on B
N_FRAMES = {'stand': [with_tail(N_BASE, 0)],
            'walk': [with_tail(N_BASE, -1), with_tail(N_STEP_A_BASE, 0), with_tail(N_BASE, 1), with_tail(N_STEP_B_BASE, 0)]}

def side_frames():
    """Today's side boar from js/data/sprites.js (REDO_SPR.boar / boarstep), facing right."""
    src = open(os.path.join(ROOT, 'js', 'data', 'sprites.js')).read()
    i = src.index('const REDO_SPR='); spr = json.loads(src[i + 15:src.index(';\n', i)])
    return {'stand': [spr['boar']], 'walk': [spr['boar'], spr['boarstep'], spr['boar'], spr['boarstep']]}

def check(rows):
    assert len(rows) == H and all(len(r) == W for r in rows), [len(r) for r in rows]
    assert all(c == '.' or c in PAL for r in rows for c in r)

def rgb(h): return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
def to_img(rows, flip=False):
    im = Image.new('RGBA', (len(rows[0]), len(rows)), (0, 0, 0, 0))
    for y, r in enumerate(rows):
        for x, c in enumerate(r):
            if c != '.': im.putpixel((x, y), rgb(PAL[c]) + (255,))
    return im.transpose(Image.FLIP_LEFT_RIGHT) if flip else im

def shadow(canvas, cx, by, w):
    sh = Image.new('RGBA', canvas.size, (0, 0, 0, 0))
    for x in range(cx - w // 2, cx + w - w // 2):
        sh.putpixel((x, by), (0, 0, 0, 70))
    for x in range(cx - w // 2 + 2, cx + w - w // 2 - 2):
        sh.putpixel((x, by + 1), (0, 0, 0, 50))
    canvas.alpha_composite(sh)

def save_gif(frames, durs, path, S):
    out = [f.resize((f.width * S, f.height * S), Image.NEAREST).convert('RGB').quantize(colors=255, dither=Image.Dither.NONE)
           for f in frames]
    out[0].save(path, save_all=True, append_images=out[1:], duration=durs, loop=0, disposal=1)

def side_by_side():
    """side walk | front walk | back walk, in place: a stand hold, then four walk cycles."""
    sd = side_frames()
    sets = [sd, S_FRAMES, N_FRAMES]
    widths = [28, W, W]; gap = 6
    CW = sum(widths) + gap * 4; CH = H + 4
    def frame(k, i):
        c = Image.new('RGBA', (CW, CH), GROUND + (255,)); x = gap
        for s, w in zip(sets, widths):
            g = s[k][i % len(s[k])]; im = to_img(g)
            shadow(c, x + w // 2, CH - 3, w - 6 if w > 20 else w - 4)
            c.alpha_composite(im, (x, CH - 2 - im.height)); x += w + gap
        return c
    fr, du = [frame('stand', 0)], [700]
    for _ in range(4):
        for i in range(4): fr.append(frame('walk', i)); du.append(WALK_MS)
    return fr, du

def turn_clip():
    """The boar walking a loop: side-on on the flat legs, front view walking down, back view walking up. The view swaps
    to front/back above 60 degrees from horizontal and back to side-on under 50 (so the 45 degree corner stays side-on)."""
    pts = [(24, 26), (88, 26), (112, 50), (114, 100), (30, 104), (24, 26)]   # feet positions (sprite pixels)
    SPD = 27.0                     # px a second (js/data/mobs.js boar spd)
    DT = 0.04                      # 40 ms a GIF frame
    CW, CH = 140, 116
    bg = Image.new('RGBA', (CW, CH), GROUND + (255,))
    trail = Image.new('RGBA', (CW, CH), (0, 0, 0, 0))   # a faint worn trail so the path shows
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        n = int(max(abs(x1 - x0), abs(y1 - y0)))
        for j in range(n + 1):
            x = round(x0 + (x1 - x0) * j / n); y = round(y0 + (y1 - y0) * j / n)
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    trail.putpixel((x + dx, y + dy), (98, 126, 86, 255))
    bg.alpha_composite(trail)
    sd = side_frames()
    view, face = 'side', 1
    t = 0.0; walk = 0.0; frames = []; durs = []
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        L = math.hypot(x1 - x0, y1 - y0); ang = math.degrees(math.atan2(abs(y1 - y0), abs(x1 - x0)))
        if view == 'side' and ang > 60: view = 'ns'
        elif view == 'ns' and ang < 50: view = 'side'
        if x1 != x0: face = 1 if x1 > x0 else -1
        d = 0.0
        while d < L:
            fx = x0 + (x1 - x0) * d / L; fy = y0 + (y1 - y0) * d / L
            f = int(walk * 6) % 4
            if view == 'side': g = sd['walk'][f]; flip = face < 0
            elif y1 > y0: g = S_FRAMES['walk'][f]; flip = False
            else: g = N_FRAMES['walk'][f]; flip = False
            im = to_img(g, flip)
            c = bg.copy(); cx = round(fx); by = round(fy)
            shadow(c, cx, by - 1, im.width - 6 if im.width > 20 else im.width - 4)
            c.alpha_composite(im, (cx - im.width // 2, by - im.height))
            frames.append(c); durs.append(int(DT * 1000))
            d += SPD * DT; walk += DT
    return frames, durs

def sheet(path, S):
    """All frames on one strip (side stand/step, south 4, north 4) for the squint test."""
    sd = side_frames()
    gl = [sd['walk'][0], sd['walk'][1]] + S_FRAMES['walk'] + N_FRAMES['walk']
    CW = sum(len(g[0]) + 3 for g in gl) + 3; CH = H + 4
    c = Image.new('RGBA', (CW, CH), GROUND + (255,)); x = 3
    for g in gl:
        im = to_img(g); c.alpha_composite(im, (x, CH - 2 - im.height)); x += im.width + 3
    c.resize((CW * S, CH * S), Image.NEAREST).convert('RGB').save(path)

if __name__ == '__main__':
    for s in (S_FRAMES, N_FRAMES):
        for fr in s.values():
            for g in fr: check(g)
    D = os.path.join(ROOT, 'docs', 'media', 'clips')
    T = '/tmp/ns_boar'; os.makedirs(T, exist_ok=True)
    fr, du = side_by_side(); save_gif(fr, du, os.path.join(D, 'v0.292-ns-boar.gif'), 6)
    fr[0].resize((fr[0].width * 6, fr[0].height * 6), Image.NEAREST).convert('RGB').save(T + '/sbs-stand.png')
    fr, du = turn_clip(); save_gif(fr, du, os.path.join(D, 'v0.292-ns-boarturn.gif'), 4)
    for i in (5, 60, 110, 170, 230):
        if i < len(fr): fr[i].resize((fr[i].width * 4, fr[i].height * 4), Image.NEAREST).convert('RGB').save('%s/turn-%03d.png' % (T, i))
    sheet(T + '/sheet-1x.png', 1); sheet(T + '/sheet-3x.png', 3); sheet(T + '/sheet-8x.png', 8)
    print('ok', len(fr), 'turn frames')
