"""Small rats, FRONT (south: walking toward the camera) and BACK (north: walking away) views, draft (Art 1, Nov 30).
Same rat as SPR.rat / SPR.ratstep (16x8 side view, owner likes it as is) and the same colourways (RAT_PAL rat / trat /
crat), seen from the front and from behind under the 3/4 top-down camera. Not in the game yet.

Front (toward you): the head is nearest the camera, so it sits at the bottom: pointed snout with a pink nose on the
bottom middle, two red eyes on the sides of the head, two small pink ears (1 px each, v0.297) either side of the head top,
the lit back of the body above it, and the tail tip trailing out behind (up the screen) and swaying.
Back (going away): the rounded rump is nearest, lit from above, with the head small beyond it (two 1-px ears, no
face), pink hind feet at the bottom corners and the tail trailing toward you down the middle between them, swinging a
frame behind the hips.

Frames are 9 x 11, feet on the bottom row, centred on column 4, never mirrored (light from above, as the side rat).
Walk = stand, a, stand, b at the game's own speed (js/render.js walkFrame: a frame every 1/6 s).

python3 tools/ns_smallrats.py            -> docs/media/clips/v0.292-ns-smallrats.gif, v0.292-ns-smallratturn.gif,
                                            plus stills in /tmp/ns_smallrats/ for checking
Keys: k outline, A fur light, a fur, d fur shadow, p pink (ear, nose, feet), P tail, e eye."""
import math, os
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT_CLIPS = os.path.join(ROOT, 'docs', 'media', 'clips')
TMP = '/tmp/ns_smallrats'

K = '#0b0a0f'
EYE = '#ff3b30'
# Same as RAT_PAL in js/data/sprites.js (grave rat, tunnel rat, crypt rat).
PALS = {
    'rat':  {'k': K, 'e': EYE, 'A': '#8a7a6e', 'a': '#6b5d52', 'd': '#463b34', 'p': '#c98a86', 'P': '#9a6a66'},
    'trat': {'k': K, 'e': EYE, 'A': '#8a6e56', 'a': '#6a5240', 'd': '#43342a', 'p': '#c98a86', 'P': '#9a6a66'},
    'crat': {'k': K, 'e': EYE, 'A': '#c4bfc8', 'a': '#9a94a0', 'd': '#6b6672', 'p': '#c98a86', 'P': '#9a6a66'},
}
NAMES = {'rat': 'grave rat', 'trat': 'tunnel rat', 'crat': 'crypt rat'}

# The side view, copied from SPR.rat / SPR.ratstep (faces right).
SIDE = {
    'stand': ["...........kk...", "......kkkkkkpk..", ".....kAAAAAAAAk.", "....kAaaaaaaAeAk",
              "P...kaaaaaaaaaAp", ".PPpkdaaaaaaddk.", "...kdkddddkddk..", "....kpk...kpk..."],
    'step':  ["...........kk...", "......kkkkkkpk..", ".....kAAAAAAAAk.", "....kAaaaaaaAeAk",
              "....kaaaaaaaaaAp", "PPPpkdaaaaaaddk.", "...kdkddddkddk..", "...kpk.....kpk.."],
}

W, H = 9, 11

# SOUTH (toward you). Tail tip drawn separately (TAIL_S) so it can sway a frame behind the steps.
S_FRAMES = {
    'stand': [
        ".........",
        "...kkk...",   # the far end of the back (rump, further away)
        "..kAAAk..",   # the back, lit from above
        ".kAaaaAk.",
        ".kaaaaak.",
        "kpkAAAkpk",   # two small ears (one pink pixel each) either side of the top of the head
        ".kkAaAkk.",   # top of the head, lit
        ".keaaaek.",   # red eyes on the sides of the head
        ".kdaaadk.",   # snout narrowing toward you
        "..kdadk..",
        ".pkkpkkp.",   # pink nose at the tip, front paws either side of the chin
    ],
    'a': [
        ".........",
        "...kkk...",
        "..kAAAk..",
        ".kAaaaAk.",
        ".kaaaaak.",
        "kpkAAAkpk",
        ".kkAaAkk.",
        ".keaaaek.",
        ".kdaaadk.",
        ".pkdadk..",
        "..kkpkkp.",
    ],   # left paw (screen left) lifted
    'b': [
        ".........",
        "...kkk...",
        "..kAAAk..",
        ".kAaaaAk.",
        ".kaaaaak.",
        "kpkAAAkpk",
        ".kkAaAkk.",
        ".keaaaek.",
        ".kdaaadk.",
        "..kdadkp.",
        ".pkkpkk..",
    ],
}
# tail tip peeking out behind the rump: centre, swung left, swung right (drawn only where empty)
TAIL_S = {'c': [(4, 0)], 'l': [(3, 0)], 'r': [(5, 0)]}

# NORTH (going away). Tail tip drawn separately (TAIL_N), trailing toward you between the hind legs.
N_FRAMES = {
    'stand': [
        ".........",
        "..kkkkk..",
        ".kPAAAPk.",   # back of the head, a small ear (one pixel) either side
        "..kaAak..",
        ".kAAAAAk.",   # shoulders widening into the back
        "kAAAAAAAk",
        "kAAAAAAAk",
        "kaAAAAAak",   # the round rump, lit on top
        ".kaaaaak.",
        ".kdkPkdk.",   # haunches part: open ground and the tail root between the hind legs
        ".kp...pk.",   # pink hind feet at the corners, tail tip between them
    ],
    'a': [
        ".........",
        "..kkkkk..",
        ".kPAAAPk.",
        "..kaAak..",
        ".kAAAAAk.",
        "kAAAAAAAk",
        "kAAAAAAAk",
        "kaAAAAAak",
        ".kaaaaak.",
        ".kpkPkdk.",
        "..k...pk.",
    ],   # left hind foot (screen left) tucked up
    'b': [
        ".........",
        "..kkkkk..",
        ".kPAAAPk.",
        "..kaAak..",
        ".kAAAAAk.",
        "kAAAAAAAk",
        "kAAAAAAAk",
        "kaAAAAAak",
        ".kaaaaak.",
        ".kdkPkpk.",
        ".kp...k..",
    ],
}
TAIL_N = {'c': [(4, 10)], 'l': [(3, 10)], 'r': [(5, 10)]}

# Walk cycles: (body frame, tail position). The tail answers the hips one frame late.
S_WALK = [('stand', 'r'), ('a', 'c'), ('stand', 'l'), ('b', 'c')]
N_WALK = [('stand', 'r'), ('a', 'c'), ('stand', 'l'), ('b', 'c')]
SIDE_WALK = ['stand', 'step', 'stand', 'step']
FRAME_MS = 170          # game: a new walk frame every 1/6 s (walkFrame in js/render.js)


def grid(rows, tail=None, tailpx=None):
    g = [list(r) for r in rows]
    if tail and tailpx:
        for (x, y) in tailpx[tail]:
            if g[y][x] == '.':
                g[y][x] = 'P'
    return g


def s_frame(body, tail='c'): return grid(S_FRAMES[body], tail, TAIL_S)
def n_frame(body, tail='c'): return grid(N_FRAMES[body], tail, TAIL_N)


def paste(img, g, pal, ox, oy, flip=False):
    w = len(g[0])
    for y, row in enumerate(g):
        for x, c in enumerate(row):
            if c != '.':
                X = ox + (w - 1 - x if flip else x)
                if 0 <= X < img.width and 0 <= oy + y < img.height:
                    img.putpixel((X, oy + y), hexrgb(pal[c]))


def hexrgb(h): return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


GROUND = '#7e8c72'      # bright plain mid grey-green
SHADOW = '#66725c'


def shadow(img, cx, by, w):
    # a flat oval under the feet, like the game's
    for x in range(cx - w // 2, cx + w - w // 2):
        img.putpixel((x, by), hexrgb(SHADOW))
    for x in range(cx - w // 2 + 1, cx + w - w // 2 - 1):
        img.putpixel((x, by + 1), hexrgb(SHADOW))


def up(img, s): return img.resize((img.width * s, img.height * s), Image.NEAREST)


def save_gif(frames, path, ms):
    pal_frames = [f.convert('RGB').quantize(colors=255, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE) for f in frames]
    pal_frames[0].save(path, save_all=True, append_images=pal_frames[1:], duration=ms, loop=0, disposal=1, optimize=False)


def sheet_clip(scale=8):
    """Three rows (grave, tunnel, crypt rat): side walk | front walk | back walk."""
    cw, ch = 22, 16
    frames = []
    for i in range(4):
        img = Image.new('RGB', (cw * 3, ch * 3), hexrgb(GROUND))
        for r, key in enumerate(('rat', 'trat', 'crat')):
            pal = PALS[key]
            base = r * ch + ch - 3       # feet row
            # side
            g = SIDE[SIDE_WALK[i]]
            shadow(img, 3 + 8, base, 10); paste(img, g, pal, 3, base - 7)
            # front
            b, t = S_WALK[i]
            shadow(img, cw + 7 + 4, base, 7); paste(img, s_frame(b, t), pal, cw + 7, base - 10)
            # back
            b, t = N_WALK[i]
            shadow(img, 2 * cw + 7 + 4, base, 7); paste(img, n_frame(b, t), pal, 2 * cw + 7, base - 10)
        frames.append(up(img, scale))
    return frames


def turn_clip(scale=6, fps=20):
    """A grave rat walking a rounded loop: side-on on the level stretches, front walking down, back walking up.
    View rule as the horse: front/back only steeper than 60 degrees from horizontal, side again under 50."""
    Wd, Hd = 96, 72
    x0, y0, x1, y1, rad = 16, 18, 80, 62, 12     # loop (feet positions), corner radius
    # build the path as points every 0.1 px: bottom left->right, up the right side, top right->left, down the left
    pts = []
    def line(ax, ay, bx, by):
        n = int(max(abs(bx - ax), abs(by - ay)) * 10)
        for j in range(n): pts.append((ax + (bx - ax) * j / n, ay + (by - ay) * j / n))
    def arc(cx, cy, a0, a1):
        n = int(abs(a1 - a0) * rad * 10)
        for j in range(n):
            a = a0 + (a1 - a0) * j / n
            pts.append((cx + rad * math.cos(a), cy + rad * math.sin(a)))
    line(x0 + rad, y1, x1 - rad, y1); arc(x1 - rad, y1 - rad, math.pi / 2, 0)
    line(x1, y1 - rad, x1, y0 + rad); arc(x1 - rad, y0 + rad, 0, -math.pi / 2)
    line(x1 - rad, y0, x0 + rad, y0); arc(x0 + rad, y0 + rad, -math.pi / 2, -math.pi)
    line(x0, y0 + rad, x0, y1 - rad); arc(x0 + rad, y1 - rad, math.pi, math.pi / 2)
    total = len(pts)
    speed = 30.0                                  # px per second (TYPES.rat.spd)
    step = int(speed / fps * 10)                  # path points per filmed frame
    n = total // step
    view, face = 'side', 1
    pal = PALS['rat']
    frames = []
    for f in range(n):
        i = f * step
        x, y = pts[i]
        nx, ny = pts[(i + 10) % total]
        dx, dy = nx - x, ny - y
        ang = math.degrees(math.atan2(abs(dy), abs(dx)))
        if view == 'side' and ang > 60: view = 'n' if dy < 0 else 's'
        elif view != 'side' and ang < 50: view = 'side'
        elif view != 'side': view = 'n' if dy < 0 else 's'
        if abs(dx) > 0.05: face = 1 if dx > 0 else -1
        ph = int(f / fps * 6) % 4
        img = Image.new('RGB', (Wd, Hd), hexrgb(GROUND))
        X, Y = int(round(x)), int(round(y))
        if view == 'side':
            g = SIDE[SIDE_WALK[ph]]
            shadow(img, X, Y + 1, 10); paste(img, g, pal, X - 8, Y - 7, flip=face < 0)
        elif view == 's':
            b, t = S_WALK[ph]; shadow(img, X, Y + 1, 7); paste(img, s_frame(b, t), pal, X - 4, Y - 10)
        else:
            b, t = N_WALK[ph]; shadow(img, X, Y + 1, 7); paste(img, n_frame(b, t), pal, X - 4, Y - 10)
        frames.append(up(img, scale))
    return frames, int(1000 / fps)


def check():
    """Every frame the right size, the outline closed (no fill pixel touching empty space), feet on the bottom row."""
    for name, F in (('S', S_FRAMES), ('N', N_FRAMES)):
        for k, rows in F.items():
            assert len(rows) == H and all(len(r) == W for r in rows), (name, k)
            for y, r in enumerate(rows):
                for x, c in enumerate(r):
                    if c in 'Aade':
                        for ddx, ddy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                            X, Y = x + ddx, y + ddy
                            assert 0 <= X < W and 0 <= Y < H and rows[Y][X] != '.', ('open outline', name, k, x, y)
            assert rows[-1].strip('.') or name == 'N', (name, k)


def stills():
    os.makedirs(TMP, exist_ok=True)
    # every frame of every view, all three colourways, at 1x and 3x (squint test)
    seqs = [('side', [SIDE['stand'], SIDE['step']]),
            ('front', [s_frame('stand', 'c'), s_frame('a', 'c'), s_frame('b', 'c')]),
            ('back', [n_frame('stand', 'c'), n_frame('a', 'c'), n_frame('stand', 'l'), n_frame('b', 'c'), n_frame('stand', 'r')])]
    img = Image.new('RGB', (130, 45), hexrgb(GROUND))
    for r, key in enumerate(('rat', 'trat', 'crat')):
        x = 2
        for _, fr in seqs:
            for g in fr:
                paste(img, g, PALS[key], x, r * 15 + 2); x += len(g[0]) + 3
            x += 4
    img.save(os.path.join(TMP, 'sheet1x.png'))
    up(img, 3).save(os.path.join(TMP, 'sheet3x.png'))
    up(img, 8).save(os.path.join(TMP, 'sheet8x.png'))


def main():
    check()
    stills()
    os.makedirs(OUT_CLIPS, exist_ok=True)
    fr = sheet_clip(8)
    p1 = os.path.join(OUT_CLIPS, 'v0.292-ns-smallrats.gif'); save_gif(fr, p1, FRAME_MS)
    fr[0].save(os.path.join(TMP, 'clip_f0.png'))
    tf, ms = turn_clip(6)
    p2 = os.path.join(OUT_CLIPS, 'v0.292-ns-smallratturn.gif'); save_gif(tf, p2, ms)
    for j in (0, len(tf) // 4 + 5, len(tf) // 2, 3 * len(tf) // 4 + 5):
        tf[j].save(os.path.join(TMP, 'turn_%03d.png' % j))
    print('wrote', p1, fr[0].size, len(fr), 'frames @', FRAME_MS, 'ms')
    print('wrote', p2, tf[0].size, len(tf), 'frames @', ms, 'ms')


if __name__ == '__main__':
    main()
