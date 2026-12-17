"""Brother Malrec's new fight as an idea film, round 1 (Art 2, owner Dec 16 19:02), in his real room at true size and true speed. DRAFT.
  First half: two fires circle him. BASIC: he snaps one out at you and it comes back. BIG MOVE: both sweep the room and return.
  Second half (owner: "he pulls the candles from where they are ... they surround him ... he just heals himself every once in a while"; "a mixture
  of C and A"; "we could make the demon have 4 arms eventually"): a second pair of sleeves tears out of the robe, the room's candles fly to him,
  the room goes darker, and every few seconds one candle burns out and heals him a little.
DODGE CHECK (owner: "make sure his attack isn't super super fast so that we can still walk through it"): the little player here is not scripted. He
walks at the game's own speed (PSPEED 34), looks one second ahead, and has to get through by himself. The tool prints how close it was.
  python3 tools/malrec/fight_film_draft.py <room0.png> <room1.png> <out folder>"""
import math, os, subprocess, sys
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import malrec_looks as M, cult_looks as C, family_anims_draft as F

X0, Y0, W, H = 136, 14, 272, 172           # the piece of the world we film
FPS, SPEED, K = 30, 34, 4
P = F.player(F.load()); PH = max(y for _, y, _ in P['px']); PL = {(x - 7, y - PH): c for x, y, c in P['px']}
CAN = [(168, 104), (376, 104), (200, 56), (344, 56), (200, 152), (344, 152)]        # the six floor candles (map: candle x y)
TRIO = [".....W...", ".W...F.W.", ".F...f.F.", ".f...w.f.", ".w...w.w.", ".w...w.w.", "ooooooooo"]
HOME = (272, 99)                           # where he fights from: the middle of the room, so the sweep fits


def room(a, b):
    def grab(f, cx, cy):
        im = np.array(Image.open(f).convert('RGB')); ys = ((np.arange(Y0, Y0 + H) - cy) * K + 2).astype(int); xs = ((np.arange(X0, X0 + W) - cx) * K + 2).astype(int)
        ok = (ys >= 0) & (ys < im.shape[0]); out = im[np.clip(ys, 0, im.shape[0] - 1)][:, xs]; return out, ok
    A, oa = grab(a, 122, -38.25); B, ob = grab(b, 122, 30.5); A[~oa] = B[~oa]
    y, x = slice(60 - Y0, 92 - Y0), slice(258 - X0, 288 - X0); A[y, x] = B[y, x]        # the hero stood here in the first picture
    bare = A.copy()
    for cx, cy in CAN:                     # the same floor with the candles gone: the next tile along, copied over
        y, x = slice(cy - 12 - Y0, cy + 10 - Y0), slice(cx - 9 - X0, cx + 9 - X0); s = 18 if cx < 272 else -18
        bare[y, x] = A[y, slice(cx - 9 - X0 + s, cx + 9 - X0 + s)]
    return A, bare


def lifted(A, bare, t):                    # each candle leaves its own empty spot behind, as it goes
    im = A.copy()
    for j, (cx, cy) in enumerate(CAN):
        if t > 2.4 + j * 0.28: y, x = slice(cy - 12 - Y0, cy + 10 - Y0), slice(cx - 9 - X0, cx + 9 - X0); im[y, x] = bare[y, x]
    return im


BALLS = M.BALL
ease = lambda q: max(0, min(1, q)) ** 2 * (3 - 2 * max(0, min(1, q)))


def put(im, px, pal, ox, oy):
    for (x, y), c in px.items():
        X, Y = round(x + ox - X0), round(y + oy - Y0)
        if 0 <= X < W and 0 <= Y < H: im[Y, X] = [int(pal[c][j:j + 2], 16) for j in (1, 3, 5)]


def glow(im, spots, dark):
    f = np.full((H, W, 1), 1 - dark, dtype=np.float32); yy, xx = np.mgrid[0:H, 0:W]
    for x, y, r, s in spots: f[..., 0] += s * np.clip(1 - np.hypot(xx - (x - X0), (yy - (y - Y0)) * 1.25) / r, 0, 1)
    return np.clip(im * np.minimum(f, 1.5) * np.array([1.0, 0.97, 0.92]), 0, 255).astype(np.uint8)


def ball(px_list, hist, r=1):
    """A fire as one item to draw: a ribbon through where it has been, then the ball. hist = recent (x, y on the ground, height)."""
    px = {}; x, y, h = hist[-1]; n = len(hist)
    for (x1, y1, h1), (x2, y2, h2), j in zip(hist, hist[1:], range(n)):
        c = 'xxfffFFF'[min(7, j * 8 // n)]
        for k in range(6):
            q = k / 6; a, b = round(x1 + (x2 - x1) * q), round(y1 - h1 + (y2 - h2 - y1 + h1) * q)
            for d in range(1 + (j > n * 0.4) + (j > n * 0.75)): px[(a, b + d - 1)] = c
    px.update(M.rim({(round(x) + i - 3, round(y - h) + j - 3): c for j, q in enumerate(BALLS) for i, c in enumerate(q) if c != '.'}))
    px_list.append((y, px, M.PAL))


def malrec(t, lower, up, look, cast=0):
    """His body with the upper pair of sleeves (up 0..1) and the lower pair (lower 0..1: how far out of the robe it has come)."""
    px = M.body(look); br = round(0.5 + 0.5 * math.sin(t * 2.4)); lerp = lambda a, b, q: tuple(round(u + (v - u) * q) for u, v in zip(a, b))
    for s in (-1, 1):
        for q, c in M.sleeve(s, lerp((13, -24), (21, -35 - br), up), round(9 + 4 * up)).items():
            if abs(q[0]) > 9 or q not in px or up < 0.6: px[q] = c
    if lower > 0:
        for s in (-1, 1):
            for q, c in M.sleeve(s, lerp((9, -14), (23, -13 + br), lower), round(5 + 6 * lower), (9, -20)).items():
                if abs(q[0]) > 10 or q not in px: px[q] = c
    return px


def film(second, A, bare, out):
    n = int((15 if second else 20) * FPS); spin = 0.0; pl = [272.0, 146.0]; hist = [[], []]; clear = 99; frames = []; dodge = []
    def orbs(t, spin, look_ahead=False):
        """Ground spot and height of both fires at time t. Returns (list, radius)."""
        r, hgt = 27, 22
        if not second and t > 7.2:         # the big move: pull in, then 5.5 s out, 5.5 s back
            u = t - 7.2
            if u < 1.3: r = 27 - 12 * ease(u / 1.3)
            elif u < 6.8: r = 15 + 75 * ease((u - 1.3) / 5.5); hgt = 22 - 14 * ease((u - 1.3) / 2)
            elif u < 12.3: r = 90 - 63 * ease((u - 6.8) / 5.5); hgt = 8 + 14 * ease((u - 10.3) / 2)
        sq = 0.3 + 0.32 * ease((r - 27) / 40); return [(HOME[0] + r * math.cos(spin + o), HOME[1] + 2 + r * sq * math.sin(spin + o), hgt) for o in (0, math.pi)], r
    def rate(t): return 2 * math.pi / (5.0 if not second and 8.2 < t < 19 else 3.2)
    for i in range(n):
        t = i / FPS; spin += rate(t) / FPS; O, r = orbs(t, spin); lash = None
        if not second:
            for s0, k in ((1.6, 0), (4.4, 1)):          # basic: one fire stops by a sleeve, snaps out to you, and swings back
                u = t - s0
                if 0 <= u < 1.7:
                    side = -1 if k == 0 else 1; rest = (HOME[0] + side * 25, HOME[1] + 1, 30); hit = (pl[0], pl[1] + 1, 8)
                    mix = lambda a, b, q: tuple(x + (y - x) * q for x, y in zip(a, b))
                    if u < 0.35: p = mix(O[k], rest, ease(u / 0.35))
                    elif u < 0.75: p = (rest[0] + side * 2, rest[1], rest[2] + 3)
                    elif u < 0.95: p = mix(rest, hit, (u - 0.75) / 0.2)
                    elif u < 1.05: p = hit; lash = k
                    else: p = mix(hit, O[k], ease((u - 1.05) / 0.65))
                    O[k] = p
        sweep = not second and 8.4 < t < 19.6
        if sweep:                          # the player decides for himself: best of 16 ways (or standing still) over the next second
            best = None
            for d in [None] + [j * math.pi / 8 for j in range(16)]:
                near = 99; sp = spin
                for j in range(1, 31, 3):
                    q, _ = orbs(t + j / FPS, spin + rate(t) * j / FPS); x = pl[0] + (0 if d is None else math.cos(d) * SPEED * j / FPS); y = pl[1] + (0 if d is None else math.sin(d) * SPEED * j / FPS)
                    near = min([near] + [math.hypot(x - a, y - b) for a, b, _ in q])
                bx = pl[0] + (0 if d is None else math.cos(d) * 10); by = pl[1] + (0 if d is None else math.sin(d) * 10)
                if math.hypot((bx - HOME[0]) / 1.2, by - HOME[1]) < 24 or not (160 < bx < 385 and 66 < by < 172): near -= 50
                score = min(near, 24) - 0.06 * math.hypot(bx - 272, by - 146) - (0.4 if d is not None else 0)
                if best is None or score > best[0]: best = (score, d)
            if best[1] is not None: pl[0] += math.cos(best[1]) * SPEED / FPS; pl[1] += math.sin(best[1]) * SPEED / FPS
            near = min(math.hypot(pl[0] - a, pl[1] - b) for a, b, _ in O); clear = min(clear, near); dodge.append(near)
        for k in (0, 1): hist[k] = (hist[k] + [O[k]])[-16:]
        lower = ease((t - 1.6) / 0.9) if second else 0; dark = 0.34 * ease((t - 2.4) / 2) if second else 0
        arms = 1 if second or t < 7.2 or t > 8.4 else 1 - ease((t - 7.2) / 0.5) if t < 8.0 else ease((t - 8.0) / 0.3)
        im = lifted(A, bare, t) if second else A.copy(); items = []; spots = [(a, b - h, 46, 0.5) for a, b, h in O]
        if second:
            left = len(CAN)
            for j, (cx, cy) in enumerate(CAN):
                u = (t - 2.4 - j * 0.28) / 1.9; a = t * 0.7 + j * math.pi / 3; ring = (HOME[0] + 34 * math.cos(a), HOME[1] + 3 + 17 * math.sin(a), 10 + 1.5 * math.sin(t * 2 + j)); q = ease(u)
                burn = [7.2, 10.6, 13.8].index(next((b for b in (7.2, 10.6, 13.8) if 0 <= t - b < 1.2), 7.2)) if any(0 <= t - b < 1.2 for b in (7.2, 10.6, 13.8)) else -1
                order = [0, 3, 4]; dead = any(j == o and t > b + 0.7 for o, b in zip(order, (7.2, 10.6, 13.8)))
                x, y, h = (cx + (ring[0] - cx) * q, cy + (ring[1] - cy) * q, ring[2] * q + 26 * math.sin(math.pi * max(0, min(1, u))) * 0.8)
                if dead or u <= 0: continue
                hot = burn >= 0 and order[burn] == j; g = [r.replace('F', 'fF'[(i // 4 + j) % 2]) for r in TRIO]
                if hot: g = ['.....W...', '.W...F.W.', '.F..FWFF.'] + g[0:]
                items.append((y, M.rim({(round(x) + a2 - 4, round(y - h) + b2 - len(g) + 1): c for b2, r2 in enumerate(g) for a2, c in enumerate(r2) if c != '.'}), M.PAL)); spots.append((x, y - h, 34 if not hot else 60, 0.42 if not hot else 0.8))
                if hot:                    # its light runs into his chest
                    v = t - (7.2, 10.6, 13.8)[burn]
                    for m in range(7):
                        z = ease((v - m * 0.07) / 0.6)
                        if 0 < z < 1: items.append((HOME[1] + 9, {(round(x + (HOME[0] - x) * z), round(y - h - 4 + (HOME[1] - 18 - y + h + 4) * z - 8 * math.sin(z * math.pi))): 'W' if m % 2 else 'F'}, M.PAL))
        items.append((HOME[1], {(round(a), round(b)): c for (a, b), c in malrec(t, lower, arms, round(1.6 * max(-1, min(1, (pl[0] - HOME[0]) / 40)))).items()}, M.PAL, HOME))
        items.append((pl[1], PL, P['pal'], tuple(pl)))
        for k in (0, 1): ball(items, hist[k])
        sh = im.astype(np.float32)
        for x, y, rx, ry in [(HOME[0], HOME[1], 21, 5), (pl[0], pl[1], 7, 2.5)] + [(a, b, 4.5, 2) for a, b, _ in O]:
            yy, xx = np.mgrid[0:H, 0:W]; sh[((xx - x + X0) / rx) ** 2 + ((yy - y + Y0) / ry) ** 2 < 1] *= 0.55
        im = sh.astype(np.uint8); im = glow(im, spots + [(HOME[0], HOME[1] - 20, 60, 0.25)], dark)
        for it in sorted(items, key=lambda q: q[0]):
            put(im, it[1], it[2], *(it[3] if len(it) > 3 else (0, 0)))
        if lash is not None:
            for a in range(8): put(im, {(round(9 * math.cos(a * 0.785)), round(-8 + 7 * math.sin(a * 0.785))): 'F'}, M.PAL, *pl)
        frames.append(im)
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (W, H), '-r', str(FPS), '-i', '-', '-vf', 'scale=%d:%d:flags=neighbor' % (W * 4, H * 4),
                          '-c:v', 'libx264', '-crf', '17', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
    for f in frames: p.stdin.write(f.tobytes())
    p.stdin.close(); p.wait()
    if dodge: print('closest a fire came to the player: %.1f px (a hit is under 11)' % clear)
    return frames


def reveal(out):
    """Close up: two arms, then the second pair tears out from under the first."""
    import dir_cult as Z
    G, D = [], []
    for i in range(60):
        t = i / 15; q = ease((t - 1.1) / 0.25) * 1.12 - 0.12 * ease((t - 1.35) / 0.3) if t < 3.5 else 1 - ease((t - 3.5) / 0.4); im = Image.new('RGB', (76, 52), (96, 92, 100)); shake = (i % 2) * 2 - 1 if 1.0 < t < 1.4 else 0
        px = malrec(t, max(0, q), 1, 0)
        if 1.1 < t < 1.9:                  # scraps of cloth and embers
            for j in range(16): a = j * 0.39; v = (t - 1.1) * (26 + j % 5 * 7); px[(round((1 if j % 2 else -1) * (10 + v * abs(math.cos(a)))), round(-16 - v * 0.5 * math.sin(a) + 22 * (t - 1.1) ** 2))] = 'bCfF'[j % 4]
        ph = t * 2 * math.pi / 2.0
        for o in (0, math.pi): M.fire(px, lambda a: (29 * math.cos(a), -23 + 8 * math.sin(a)), ph + o, math.sin(ph + o) > 0)
        C.draw(im, {(x + 38 + shake, y + 48): c for (x, y), c in px.items()}, M.PAL, 0, 0); G.append(im.resize((76 * 14, 52 * 14), 0)); D.append(67)
    Z.gif(out + '/malrec-reveal.gif', G, D); s = Image.new('RGB', (76 * 14, 52 * 7)); s.paste(G[10].resize((76 * 7, 52 * 7), 0), (0, 0)); s.paste(G[34].resize((76 * 7, 52 * 7), 0), (76 * 7, 0)); s.save(out + '/reveal.png')


if __name__ == '__main__':
    reveal(sys.argv[3])
    A, bare = room(sys.argv[1], sys.argv[2]); out = sys.argv[3]; os.makedirs(out, exist_ok=True)
    for name, sec, picks in (('first', False, (20, 66, 72, 150, 238, 300, 360, 420, 480)), ('second', True, (20, 62, 95, 115, 150, 200, 222, 232, 330))):
        f = film(sec, A, bare, out + '/malrec-%s.mp4' % name); s = np.vstack([np.hstack([f[k] for k in picks[r:r + 3]]) for r in (0, 3, 6)]); Image.fromarray(s).resize((s.shape[1] * 2, s.shape[0] * 2), 0).save(out + '/%s.png' % name)
