"""Card 3 (Art 2): idle loops for the thornback boar and the Ironshell beetle, made by nudging small parts of today's picture.
Body and feet stay planted; only the back bristles, an ear and the snout (boar) or the two feelers and the shell (beetle) move.
Round 2 (owner): belly sag removed (read wrong), breath moved to the back; mandible click removed (pincers stay still).
Round 3 (owner): boar back breath and sniff made subtler; boar saved as v0.367, the Ironshell clip is left as it was (v0.366).
Run from tools/idle: python3 boar_beetle.py  -> docs/media/clips/v0.390-idle-boar.gif (round 8) and tools/idle/<key>.json"""
import json, os
from clip import load_today, save_clip
HERE = os.path.dirname(os.path.abspath(__file__))


def grid(rows):
    return [list(r) for r in rows]


def put(g, pts):
    """pts: list of (x, y, letter)."""
    for x, y, ch in pts:
        g[y][x] = ch


def done(g):
    return [''.join(r) for r in g]


# ---------- Thornback boar ----------
# Round 8 (owner): going down didn't work; he now RAISES his nose instead: the head lifts 1 px, then 2 px into the
# headroom above it (rigid, tusk untouched), sniffs the air with quick 1-px rocks, and settles. Tail flicks 4x per loop.
# Round 7 (owner, Dec 13): motion liked; the tusk must stay whole and straight in every frame, so the dip now moves the
# whole head (columns 22-27: eye, snout and tusk) down 1-2 px as one rigid piece instead of bending it. Ear wiggle kept
# (head up only). New: a quick tail flick at the rump (up, then down), offset from the ear wiggle.
# Body, back, bristles, legs and feet never move.
TAIL = {'up': [(0, 6, 'k'), (0, 5, 'k')], 'down': [(0, 9, 'k'), (0, 10, 'k')]}


def outline_gaps(g):
    """Any empty pixel touching a coloured one becomes outline (closes the neck a dip opens; no-op on today)."""
    H, W = len(g), len(g[0]); add = []
    for y in range(H):
        for x in range(W):
            if g[y][x] == '.' and any(0 <= x + dx < W and 0 <= y + dy < H and g[y + dy][x + dx] not in '.k'
                                      for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                add.append((x, y))
    for x, y in add:
        g[y][x] = 'k'
    return add


def boar_frame(base, tilt=0, ear=None, tail=None):
    g = grid(base); old = grid(base)
    if tilt:  # the head (rows 4-10, columns 22-27) moves as one rigid block (negative = raised), so the tusk keeps today's exact shape
        for y in range(4, 11):
            for x in range(22, 28):
                g[y][x] = '.'
        for y in range(4, 11):
            for x in range(22, 28):
                if old[y][x] != '.':
                    g[y + tilt][x] = old[y][x]
        if tilt < 0:  # raised: today's shoulder-to-head outline pixel would now cut across the neck; it becomes back colour
            g[4][21] = 'd'
    if ear == 'up':  # ear tip pricks up 1 px
        put(g, [(21, 3, 'k'), (21, 4, 'd')])
    if ear == 'fwd':  # ear tip flops forward 1 px
        put(g, [(22, 3, 'k'), (22, 4, 'd'), (23, 4, 'k')])
    if tail:  # short dark tail flicks up, then down
        put(g, TAIL[tail])
    outline_gaps(g)
    return done(g)


def boar():
    rows, pal = load_today('boar')
    F = lambda **k: boar_frame(rows, **k)
    seq = [  # tail flick, ear wiggle, nose up + 3 sniffs (1-px rocks) with a tail flick, two more tail flicks; ~3.7 s
        (F(), 400), (F(tail='up'), 80), (F(tail='down'), 80), (F(), 300),
        (F(ear='up'), 120), (F(), 100), (F(ear='fwd'), 130), (F(), 300),
        (F(tilt=-1), 120), (F(tilt=-2), 250), (F(tilt=-1), 80), (F(tilt=-2), 110), (F(tilt=-1), 80), (F(tilt=-2), 110),
        (F(tilt=-2, tail='up'), 80), (F(tilt=-2, tail='down'), 80), (F(tilt=-2), 150), (F(tilt=-1), 120),
        (F(), 300), (F(tail='up'), 80), (F(tail='down'), 80), (F(), 200),
        (F(tail='up'), 80), (F(tail='down'), 80), (F(), 250),
    ]
    tusk = lambda f: sorted((x, y) for y, r in enumerate(f) for x, ch in enumerate(r) if ch == 'h')
    t0 = tusk(rows)
    for f, _ in seq:  # the tusk must be today's exact shape in every frame, only shifted as a whole
        t = tusk(f); dy = t[0][1] - t0[0][1]
        assert t == [(x, y + dy) for x, y in t0], ('tusk changed', t)
    print('tusk check: %d cream pixels, same shape in all %d frames' % (len(t0), len(seq)))
    return seq, pal, rows


# ---------- Ironshell ----------
def beetle_frame(base, lift=False, lean=0, flick=False):
    g = grid(base)
    if lift:  # shell rises a hair on the breath: the shell moves up 1 px, more underside shows
        old = [r[:] for r in g]
        for y in range(2, 12):  # columns 0-24: the whole shell incl. its right outline; the head (25+) stays
            for x in range(0, 25):
                g[y - 1][x] = old[y][x]
        for x in range(0, 25):  # the gap under the raised rim shows the dark underside
            g[11][x] = old[12][x]
    if lean:  # long feeler's top leans 1 px forward (lean=1) or back (lean=-1); its base stays put
        for y, (x0, x1) in {0: (28, 28), 1: (27, 29), 2: (26, 28)}.items():
            seg = g[y][x0:x1 + 1]
            for x in range(x0, x1 + 1):
                g[y][x] = '.'
            for i, ch in enumerate(seg):
                if ch != '.':
                    g[y][x0 + lean + i] = ch
        if lean > 0:
            g[2][26] = '.'; g[2][27] = 'k'
        else:
            g[2][28] = 'k'
    if flick:  # short feeler's tip flicks up 1 px
        put(g, [(32, 0, 'k'), (32, 1, 'a'), (31, 1, 'k'), (33, 1, 'k')])
    return done(g)


def beetle():
    rows, pal = load_today('ironshell')
    F = lambda **k: beetle_frame(rows, **k)
    seq = [  # shell breathes slowly; feelers move on their own beats; both twitch often; about 3.3 s
        (F(), 400), (F(lean=1), 250), (F(lift=True, lean=1), 500),
        (F(lift=True, flick=True), 150), (F(lift=True), 350), (F(lift=True, lean=-1), 250),
        (F(lean=-1, flick=True), 120), (F(lean=-1), 300), (F(), 300),
        (F(flick=True), 120), (F(), 150), (F(flick=True), 120), (F(), 300),
    ]
    return seq, pal, rows


def main(sheet=None):
    out = {}
    for key, make in (('boar', boar),):  # rounds 4-8 redo only the boar; the Ironshell (v0.366) is final for now
        seq, pal, rows = make()
        frames = [f for f, _ in seq]; ms = [m for _, m in seq]
        for f in frames:
            assert len(f) == len(rows) and all(len(r) == len(rows[0]) for r in f), key
        if key == 'boar':  # never overwrite an older round's clip
            print(save_clip('v0.390-idle-' + key, frames, pal, ms, scale=4, today=rows, today_pal=pal))
        json.dump({'frames': frames, 'ms': ms, 'pal': pal}, open(os.path.join(HERE, key + '.json'), 'w'), indent=1)
        out[key] = (frames, pal)
    return out


if __name__ == '__main__':
    import sys
    res = main()
    if len(sys.argv) > 1:  # contact sheet of every frame at 6x
        from PIL import Image
        S = 6; rows_im = []
        W = max(len(fr) * (len(fr[0][0]) + 2) for fr, _ in res.values()) * S
        H = sum((len(fr[0]) + 2) for fr, _ in res.values()) * S
        im = Image.new('RGB', (W, H), (122, 138, 92)); oy = 0
        for fr, pal in res.values():
            w, h = len(fr[0][0]), len(fr[0])
            for i, f in enumerate(fr):
                for y, r in enumerate(f):
                    for x, ch in enumerate(r):
                        if ch != '.':
                            c = tuple(int(pal[ch][j:j + 2], 16) for j in (1, 3, 5))
                            for dy in range(S):
                                for dx in range(S):
                                    im.putpixel(((i * (w + 2) + 1 + x) * S + dx, (oy + 1 + y) * S + dy), c)
            oy += h + 2
        im.save(sys.argv[1])
