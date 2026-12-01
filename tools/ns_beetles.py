"""Beetles, FRONT (south: walking toward the camera) and BACK (north: walking away) views, DRAFT (not in the game yet).
Same beetles as the side views the game draws (REDO_SPR.beetle / ironshell in js/data/sprites.js, REDO_PAL colours), seen
from the front or back and a little above (3/4 top-down), so a lot of the shell top shows. Follows the horse north/south
approach (docs/area-rules.md): hand-drawn at real size, feet on the bottom row, centred, never mirrored, light from above.

How a frame is built: parts are stamped back to front; each part first lays its own black outline ring (the 4 pixels
around every pixel of it), then its colours. A part in front therefore cuts a clean black line into the part behind it
(head over shell, shell over the far legs), and every outer edge is closed by construction.

Walk: legs move in alternating triplets (front-left, middle-right, back-left vs the other three), like a real beetle.
Frames: stand, A (triplet A reaching, B pushing back), stand, B. The feelers twitch on A and B.

python3 tools/ns_beetles.py -> GIF clips in docs/media/clips/ (v0.292-ns-*.gif; copied to v0.297r2-* for the pincer round), after checking every frame's outline is closed
Import: S_FRAMES / N_FRAMES = {'beetle': {'stand','A','B'}, 'ironshell': {...}}, each a list of text rows
(same letters as REDO_PAL, '.' empty)."""
import json, os, sys
from PIL import Image

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')

def _redo():
    s = open(os.path.join(ROOT, 'js', 'data', 'sprites.js')).read()
    a = s.index('const REDO_SPR=') + 15; spr = json.JSONDecoder().raw_decode(s[a:])[0]
    b = s.index('const REDO_PAL=') + 15; pal = json.JSONDecoder().raw_decode(s[b:])[0]
    return spr, pal
REDO_SPR, REDO_PAL = _redo()
PALS = {'beetle': REDO_PAL['beetle'], 'ironshell': REDO_PAL['ironshell']}

def side(k):
    """The live side-view frames, for the clips."""
    return {'stand': REDO_SPR[k], 'step': REDO_SPR[k + 'step']}

# ---------------------------------------------------------------- frame building
class Frame:
    def __init__(self, w, h):
        self.w, self.h = w, h; self.g = [['.'] * w for _ in range(h)]
    def put(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h: self.g[y][x] = c
    def part(self, px, ring=True):
        """px: {(x, y): letter}. Lays the outline ring, then the colours (letter 'k' inside a part = a drawn line)."""
        if ring:
            for (x, y) in px:
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    if (x + dx, y + dy) not in px: self.put(x + dx, y + dy, 'k')
        for (x, y), c in px.items(): self.put(x, y, c)
    def rows(self):
        """Close the outline: any empty pixel touching a colour (thin hand-placed bits like mandibles and feeler tips) goes black."""
        g = self.g; add = []
        for y in range(self.h):
            for x in range(self.w):
                if g[y][x] in '.k': continue
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    X, Y = x + dx, y + dy
                    if 0 <= X < self.w and 0 <= Y < self.h and g[Y][X] == '.': add.append((X, Y))
        for X, Y in add: g[Y][X] = 'k'
        return [''.join(r) for r in g]

def art(rows, ox, oy):
    """A hand-drawn piece (text rows, '.' = not part of it) placed at (ox, oy)."""
    return {(ox + x, oy + y): c for y, r in enumerate(rows) for x, c in enumerate(r) if c != '.'}

def line(pts, c): return {p: c for p in pts}

def mirror(px, w): return {(w - 1 - x, y): c for (x, y), c in px.items()}

# ---------------------------------------------------------------- mire beetle (side 21 x 11; front/back 19 x 11)
BW, BH = 19, 11

# Shell from the front: the dome rising behind the head, lit on top, sheen top-left, the wing-case seam down the middle
# coming toward us, darker lower edge.
B_SHELL_S = [
    "...cHhcCCc...",
    ".cChHCcCCCCc.",
    "cChHCCcCCCCCc",
    "cCChCCcCCCCcc",
    "ccCCCCcCCCCcc",
    ".ccccDcDcccc.",
]
# Head in front of the shell: dark grey plates, a red eye on each side, the mandibles below curving in.
B_HEAD_S = [
    ".QQQQQ.",
    "eQqQqQe",
    ".qqqqq.",
]
B_MAND = [   # owner (v0.297): pincers must read from the front: a root under each eye, then hooking in to pale tips
    "Q.....Q",   # mandible roots at the head's corners, under the red eyes
    ".Qh.hQ.",   # curving in toward each other, pale tips with a 1-px gap between
]
# Legs, picture's left side, each with three hand-placed paths from the body out to the foot: 'mid' (standing), 'fwd'
# (reaching the way it walks) and 'bck' (pushed back). The right side is the mirror (x -> w-1-x). Feet that are further
# away sit higher on the screen (3/4 ground plane): from the front the back pair is highest and the front pair stands on
# the bottom row. The last pixel is the foot (a lighter Q, like the side view's).
B_LEGS_S = {
    'back':  {'mid': [(2, 4), (1, 4)], 'fwd': [(2, 4), (1, 5)], 'bck': [(2, 4), (1, 3)]},
    'mid':   {'mid': [(2, 6), (1, 6), (1, 7)], 'fwd': [(2, 6), (1, 7), (1, 8)], 'bck': [(2, 6), (1, 6)]},
    'front': {'mid': [(5, 7), (4, 8), (4, 9)], 'fwd': [(5, 7), (4, 8), (3, 9)], 'bck': [(5, 7), (4, 8)]},
}

# Triplet A = front-left, mid-right, back-left; B = the rest. 'L' is the picture's left.
TRIPOD = {'A': {('front', 'L'), ('mid', 'R'), ('back', 'L')}, 'B': {('front', 'R'), ('mid', 'L'), ('back', 'R')}}

def _legs(legset, w, pose, foot2=False):
    """{leg name: pixels of both legs of that pair} for a pose ('stand', 'A', 'B'). foot2: 2-px feet (Ironshell)."""
    out = {}
    for name, paths in legset.items():
        px = {}
        for side in 'LR':
            path = paths['mid'] if pose == 'stand' else paths['fwd' if (name, side) in TRIPOD[pose] else 'bck']
            one = {q: 'q' for q in path}; fx, fy = path[-1]; one[(fx, fy)] = 'Q'
            if foot2: one[(fx - 1, fy)] = 'Q'                     # the second foot pixel, on the outside
            px.update(one if side == 'L' else mirror(one, w))
        out[name] = px
    return out

def beetle_s(pose):
    f = Frame(BW, BH)
    L = _legs(B_LEGS_S, BW, pose)
    f.part(L['back']); f.part(L['mid'])                   # far and side legs, behind the shell
    f.part(art(B_SHELL_S, 3, 1))
    f.part(L['front'])                                    # front pair, from under the head
    f.part(art(B_HEAD_S, 6, 6))
    f.part(art(B_MAND, 6, 8), ring=False)                 # thin, no ring: rows() closes the outline into empty space
    f.put(7, 8, 'k'); f.put(11, 8, 'k')                   # a black line between each root and the head's chin
    # feelers: thin black stalks from the head's top corners up and out over the shell (black on the lit blue reads
    # far better than grey), a grey club at the tip that flicks a pixel on the steps
    tw = {'stand': 0, 'A': -1, 'B': 1}[pose]
    for sgn, x0 in ((-1, 6), (1, 12)):
        t = tw * sgn
        for p in ((x0, 5), (x0 + sgn, 4)): f.put(p[0], p[1], 'k')
        f.put(x0 + 2 * sgn + (sgn if t > 0 else 0), 3 + (1 if t > 0 else 0) - (1 if t < 0 else 0), 'Q')
    return f.rows()

# Shell from behind: the whole round back, the seam running from the far end (top) to the rear tip (bottom, near us),
# lit on top, darker round the rear.
B_SHELL_N = [
    "...cHhcCCc...",
    ".cChHCcCCCCc.",
    "cChHCCcCCCCCc",
    "cChCCCcCCCCCc",
    "cCCCCCcCCCCcc",
    "ccCCCCcCCCccc",
    ".cccccDcccDc.",
    "...DDDDDDD...",
]
B_LEGS_N = {   # from behind: the front pair furthest (highest), the back pair nearest, feet on the bottom row; 'fwd' = up
    'front': {'mid': [(2, 3), (1, 2)], 'fwd': [(2, 3), (1, 1)], 'bck': [(2, 3), (1, 3)]},
    'mid':   {'mid': [(2, 6), (1, 6), (1, 7)], 'fwd': [(2, 6), (1, 6)], 'bck': [(2, 6), (1, 7), (1, 8)]},
    'back':  {'mid': [(4, 8), (3, 8), (3, 9)], 'fwd': [(4, 8), (3, 8)], 'bck': [(4, 8), (3, 9), (2, 9)]},
}

def beetle_n(pose):
    f = Frame(BW, BH)
    L = _legs(B_LEGS_N, BW, pose)
    tw = {'stand': 0, 'A': -1, 'B': 1}[pose]
    f.part(L['front']); f.part(L['mid'])
    f.part(art(B_SHELL_N, 3, 1))
    f.part(L['back'])
    # feeler tips peeking out past the front of the shell (the head is hidden under it), twitching on the steps
    f.put(5 - (tw < 0), 0, 'Q'); f.put(13 + (tw > 0), 0, 'Q')
    return f.rows()

# ---------------------------------------------------------------- Ironshell (side 34 x 17; front/back 31 x 17)
IW, IH = 31, 17

# Same beetle, much bigger and older: the dome cracked (x) and grown over with moss (m/M), a dull grey-green shell.
I_SHELL_S = [
    ".....cCCmMmCcCC.....",
    "...cCHhmMMmcCxCCc...",
    "..cCHhCCmCCcCxCCCc..",
    ".cCHhCCCCCCcCCxmMCc.",
    "cCChCCCxxCCcCCCMmmCc",
    "cCCCCCCCxCCcCCCCCCCc",
    "cmCCCCCCCmMcCCCxCCcc",
    "cMmCCCCCCCmcCCCxxCcc",
    ".ccmMcccccccccccccc.",
]
I_HEAD_S = [
    "..QQQQQQQ..",
    ".QqQQqQQqQ.",
    "eeQqqqqqQee",
    ".qqqqqqqqq.",
]
I_MAND = [   # owner (v0.297): 2 px thick (the legs are 1 px, so they don't read as more legs), hooking in to pale tips
    "Q.........Q",
    "Qh.......hQ",   # a pale inner edge (lit from above) so the curve stands off the dark head
    ".Qh.....hQ.",
    "..QhH.HhQ..",
]
I_LEGS_S = {
    'back':  {'mid': [(4, 4), (3, 4), (2, 5), (2, 6)], 'fwd': [(4, 4), (3, 5), (2, 6), (2, 7)], 'bck': [(4, 4), (3, 4), (2, 4), (2, 5)]},
    'mid':   {'mid': [(4, 8), (3, 8), (2, 9), (2, 10), (2, 11)], 'fwd': [(4, 8), (3, 9), (2, 10), (2, 11), (2, 12)],
              'bck': [(4, 8), (3, 8), (2, 8), (2, 9), (2, 10)]},
    'front': {'mid': [(9, 12), (8, 12), (7, 13), (7, 14), (7, 15)], 'fwd': [(9, 12), (8, 13), (7, 14), (6, 15)],
              'bck': [(9, 12), (8, 12), (7, 12), (7, 13), (7, 14)]},
}

def ironshell_s(pose):
    f = Frame(IW, IH)
    L = _legs(I_LEGS_S, IW, pose, foot2=True)
    f.part(L['back']); f.part(L['mid'])
    f.part(art(I_SHELL_S, 5, 1))
    f.part(L['front'])
    f.part(art(I_HEAD_S, 10, 9))
    f.part(art(I_MAND, 10, 12), ring=False)              # no ring (it would cut the eyes); rows() closes the outline
    tw = {'stand': 0, 'A': -1, 'B': 1}[pose]
    for sgn, x0 in ((-1, 11), (1, 19)):      # feelers: grey stalks up and out over the dome, a black edge on the outer
        t = tw * sgn                         # side so they don't sink into the shell (all-black ones read as cracks)
        stalk = [(x0, 8), (x0 + sgn, 7), (x0 + sgn, 6), (x0 + 2 * sgn, 5)]
        tip = [(x0 + 3 * sgn + sgn * (t > 0), 4 - (t < 0)), (x0 + 3 * sgn + sgn * (t > 0), 3 - (t < 0))]
        for (x, y) in stalk + tip: f.put(x + sgn, y, 'k')
        f.put(tip[1][0], tip[1][1] - 1, 'k')
        for (x, y) in stalk + tip: f.put(x, y, 'Q')
    return f.rows()

I_SHELL_N = [
    ".....cCCmMmCcCC.....",
    "...cCHhmMMmcCxCCc...",
    "..cCHhCCmCCcCxCCCc..",
    ".cCHhCCCCCCcCCxmMCc.",
    "cCChCxxCCCCcCCCMmmCc",
    "cCCCCCxCCCCcCCCCCCCc",
    "cmCCCCCCCmMcCCCxCCcc",
    "cMmCCCCCCCmcCCCxxCcc",
    "cmMCCCCCCCCcCCCCxCcc",
    ".ccmMcccccccccccmcc.",
    "..cDDDDDDDDDDDDDDDc.",
    "....DDDDDDDDDDDD....",
]
I_LEGS_N = {   # from behind; 'fwd' = up the screen
    'front': {'mid': [(4, 4), (3, 4), (2, 3), (2, 2)], 'fwd': [(4, 4), (3, 3), (2, 2), (2, 1)], 'bck': [(4, 4), (3, 4), (2, 4), (2, 3)]},
    'mid':   {'mid': [(4, 8), (3, 8), (2, 9), (2, 10), (2, 11)], 'fwd': [(4, 8), (3, 8), (2, 8), (2, 9), (2, 10)],
              'bck': [(4, 8), (3, 9), (2, 10), (2, 11), (2, 12)]},
    'back':  {'mid': [(7, 12), (6, 13), (5, 14), (5, 15)], 'fwd': [(7, 12), (6, 12), (5, 13), (5, 14)],
              'bck': [(7, 12), (6, 13), (5, 14), (4, 15)]},
}

def ironshell_n(pose):
    f = Frame(IW, IH)
    L = _legs(I_LEGS_N, IW, pose, foot2=True)
    tw = {'stand': 0, 'A': -1, 'B': 1}[pose]
    f.part(L['front']); f.part(L['mid'])
    f.part(art(I_SHELL_N, 5, 1))
    f.part(L['back'])
    # feeler tips past the front of the shell: a grey club each side in its own outline, twitching on the steps
    for sgn, x0 in ((-1, 8), (1, 22)):
        t = tw * sgn
        x = x0 + sgn * (t > 0)
        for q in ((x, 0), (x + sgn, 1), (x - sgn, 1)):
            if f.g[q[1]][q[0]] == '.': f.put(q[0], q[1], 'k')
        f.put(x, 1, 'Q')
    return f.rows()

POSES = ('stand', 'A', 'B')
S_FRAMES = {'beetle': {p: beetle_s(p) for p in POSES}, 'ironshell': {p: ironshell_s(p) for p in POSES}}
N_FRAMES = {'beetle': {p: beetle_n(p) for p in POSES}, 'ironshell': {p: ironshell_n(p) for p in POSES}}

# ---------------------------------------------------------------- export
def to_img(rows, pal):
    im = Image.new('RGBA', (len(rows[0]), len(rows)), (0, 0, 0, 0))
    for y, r in enumerate(rows):
        for x, c in enumerate(r):
            if c != '.':
                v = pal.get(c, '#ff00ff'); im.putpixel((x, y), tuple(int(v[i:i + 2], 16) for i in (1, 3, 5)) + (255,))
    return im

GROUND = (128, 146, 116, 255)       # bright plain mid grey-green ground, so the dark outline and legs read
FRAME_MS = 167                      # the game's walk: a new frame every 1/6 s of walking (js/render.js walkFrame)

def walk_cycle(k):
    """[side, front, back] lists of 4 frames in the game's order: stand, step, stand, step."""
    sd, S, N = side(k), S_FRAMES[k], N_FRAMES[k]
    return [[sd['stand'], sd['step'], sd['stand'], sd['step']],
            [S['stand'], S['A'], S['stand'], S['B']],
            [N['stand'], N['A'], N['stand'], N['B']]]

def _shadow(c, cx, y, w):
    sh = Image.new('RGBA', (w, 2), (0, 0, 0, 60)); c.alpha_composite(sh, (cx - w // 2, y))

def _gif(frames, durs, path):
    frames[0].save(path, save_all=True, append_images=frames[1:], duration=durs, loop=0, disposal=1)

def panel_clip(k, S, path, slow=1.0):
    """side walk | front walk | back walk, each standing on the same ground line, enlarged S times (nearest pixel)."""
    pal = PALS[k]; cyc = walk_cycle(k)
    cw = max(len(fr[0][0]) for fr in cyc) + 6; ch = max(len(fr[0]) for fr in cyc) + 5
    out = []
    for i in range(4):
        c = Image.new('RGBA', (cw * 3, ch), GROUND)
        for j, fr in enumerate(cyc):
            im = to_img(fr[i], pal); cx = cw * j + cw // 2
            _shadow(c, cx, ch - 3 - 1, im.width - 4)
            c.alpha_composite(im, (cx - im.width // 2, ch - 2 - im.height))
        out.append(c.resize((c.width * S, c.height * S), Image.NEAREST).convert('RGB').quantize(colors=255, dither=Image.Dither.NONE))
    _gif(out, [int(FRAME_MS * slow)] * 4, path)

def turn_clip(k, S, path, speed=22):
    """A walk round a rounded loop on plain ground: side-on along the top and bottom (mirrored going left, as the game
    does for side views), the front view walking down the right side, the back view walking up the left. The view
    switches the way the horse's does: front/back only when moving steeper than 60 deg, back to side-on under 50 deg."""
    import math
    pal = PALS[k]; cyc = walk_cycle(k)
    W, H, R = 150, 104, 16                       # ground size and corner radius (game pixels)
    x0, y0, x1, y1 = 34, 28, 116, 88             # the loop (feet positions)
    segs = []                                    # (length, point(t))
    def straight(ax, ay, bx, by): segs.append((math.hypot(bx - ax, by - ay), lambda t: (ax + (bx - ax) * t, ay + (by - ay) * t)))
    def arc(cx, cy, a0):
        segs.append((math.pi * R / 2, lambda t: (cx + R * math.cos(a0 + t * math.pi / 2), cy + R * math.sin(a0 + t * math.pi / 2))))
    straight(x0 + R, y0, x1 - R, y0); arc(x1 - R, y0 + R, -math.pi / 2)
    straight(x1, y0 + R, x1, y1 - R); arc(x1 - R, y1 - R, 0)
    straight(x1 - R, y1, x0 + R, y1); arc(x0 + R, y1 - R, math.pi / 2)
    straight(x0, y1 - R, x0, y0 + R); arc(x0 + R, y0 + R, math.pi)
    total = sum(L for L, _ in segs)
    def at(d):
        d %= total
        for L, f in segs:
            if d <= L: return f(d / L)
            d -= L
    step = 0.08                                  # 80 ms a GIF frame; the walk frame still changes every 1/6 s
    n = int(round(total / speed / step)); view, face = 'side', 1; out = []
    for i in range(n):
        t = i * step; d = t * speed
        (x, y), (nx, ny) = at(d), at(d + 1.0)
        dx, dy = nx - x, ny - y; ang = math.degrees(math.atan2(abs(dy), abs(dx)))
        if view == 'side' and ang > 60: view = 'front' if dy > 0 else 'back'
        elif view != 'side' and ang < 50: view = 'side'
        if view != 'side': view = 'front' if dy > 0 else 'back'
        if abs(dx) > 0.05: face = 1 if dx > 0 else -1
        fi = int(t * 6) % 4
        g = cyc[{'side': 0, 'front': 1, 'back': 2}[view]][fi]
        im = to_img(g, pal)
        if view == 'side' and face < 0: im = im.transpose(Image.FLIP_LEFT_RIGHT)
        c = Image.new('RGBA', (W, H), GROUND)
        X, Y = int(round(x)), int(round(y))
        _shadow(c, X, Y - 1, im.width - 4)
        c.alpha_composite(im, (X - im.width // 2, Y - im.height + 1))
        out.append(c.resize((W * S, H * S), Image.NEAREST).convert('RGB').quantize(colors=255, dither=Image.Dither.NONE))
    _gif(out, [int(step * 1000)] * len(out), path)

def check(rows):
    """Closed outline: no coloured pixel may touch empty space or the frame edge (feeler tips at the top row excepted)."""
    bad = []
    h, w = len(rows), len(rows[0])
    for y in range(h):
        for x in range(w):
            if rows[y][x] in '.k': continue
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                X, Y = x + dx, y + dy
                if not (0 <= X < w and 0 <= Y < h):
                    if Y >= 0: bad.append((x, y))
                elif rows[Y][X] == '.': bad.append((x, y))
    return bad

if __name__ == '__main__':
    D = os.path.join(ROOT, 'docs', 'media', 'clips')
    for V in (S_FRAMES, N_FRAMES):
        for k, fr in V.items():
            for p, g in fr.items():
                assert all(len(r) == len(g[0]) for r in g), (k, p)
                b = check(g)
                if b: print('open outline', k, p, b)
    panel_clip('beetle', 8, os.path.join(D, 'v0.292-ns-beetle.gif'))
    panel_clip('ironshell', 6, os.path.join(D, 'v0.292-ns-ironshell.gif'))
    turn_clip('ironshell', 4, os.path.join(D, 'v0.292-ns-beetleturn.gif'))
    print('wrote v0.292-ns-beetle.gif, v0.292-ns-ironshell.gif, v0.292-ns-beetleturn.gif')
