"""Card 3 (Art 2): idle loops for the thornback boar and the Ironshell beetle, made by nudging small parts of today's picture.
Body and feet stay planted; only the back bristles, an ear and the snout (boar) or the two feelers and the shell (beetle) move.
Round 2 (owner): belly sag removed (read wrong), breath moved to the back; mandible click removed (pincers stay still).
Round 3 (owner): boar back breath and sniff made subtler; boar saved as v0.367, the Ironshell clip is left as it was (v0.366).
Run from tools/idle: python3 boar_beetle.py  -> docs/media/clips/v0.377-idle-boar.gif (round 4) and tools/idle/<key>.json"""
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
# Round 4 (owner, Dec 13): breath and snout twitch removed (didn't read); new idle = he lowers his head, snuffles the
# ground by his front feet and lifts it again. The head (columns 22-27) moves as one block so the eye, snout and tusk
# keep today's exact shape; only the neck in front of the shoulder is redrawn. Body, back, legs and feet never move.
NECK = {  # (x, y, letter) drawn after the head is lowered by dy rows: outline from the shoulder down to the head's top
    2: [(22, 5, 'k')],
    3: [(22, 5, 'k'), (22, 6, 'd'), (23, 6, 'k'), (22, 7, 'd'), (23, 7, 'k'), (23, 8, 'd'), (21, 9, 'e')],
    4: [(22, 5, 'k'), (22, 6, 'd'), (23, 6, 'k'), (22, 7, 'd'), (23, 7, 'k'), (22, 8, 'e'), (23, 8, 'd'), (24, 8, 'k'),
        (23, 9, 'd'), (21, 9, 'e')],  # (21, 9): today's dark throat pixel is now mid-neck, so it takes the body colour
}


def outline_gaps(g):
    """Safety net: any empty pixel touching a coloured one becomes outline (no-op on today's picture)."""
    H, W = len(g), len(g[0]); add = []
    for y in range(H):
        for x in range(W):
            if g[y][x] == '.' and any(0 <= x + dx < W and 0 <= y + dy < H and g[y + dy][x + dx] not in '.k'
                                      for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                add.append((x, y))
    for x, y in add:
        g[y][x] = 'k'
    return add


def boar_frame(base, dy=0, ear=False):
    g = grid(base); old = grid(base)
    if dy:
        for y in range(4, 11):  # lift the head out (it sits in rows 4-10, columns 22-27)...
            for x in range(22, 28):
                g[y][x] = '.'
        for y in range(4, 11):  # ...and set it back dy rows lower (dy 4 puts the tusk tip on the ground line)
            for x in range(22, 28):
                if old[y][x] != '.':
                    g[y + dy][x] = old[y][x]
        put(g, NECK[dy])
    if ear:  # ear tip pricks up 1 px on top of the head (head up only)
        put(g, [(21, 3, 'k'), (21, 4, 'd')])
    assert not outline_gaps(g), ('outline gap', dy)
    return done(g)


def boar():
    rows, pal = load_today('boar')
    F = lambda **k: boar_frame(rows, **k)
    seq = [  # head up ~1.8 s (one ear prick), down in 2 steps, 3 quick snuffles (head rocks 1 px), hold, up in 2 steps
        (F(), 900), (F(ear=True), 140), (F(), 800),
        (F(dy=2), 120), (F(dy=4), 180),
        (F(dy=3), 90), (F(dy=4), 110), (F(dy=3), 90), (F(dy=4), 110), (F(dy=3), 90), (F(dy=4), 500),
        (F(dy=2), 130),
    ]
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
    for key, make in (('boar', boar),):  # round 4 redoes only the boar; the Ironshell (v0.366) is final for now
        seq, pal, rows = make()
        frames = [f for f, _ in seq]; ms = [m for _, m in seq]
        for f in frames:
            assert len(f) == len(rows) and all(len(r) == len(rows[0]) for r in f), key
        if key == 'boar':  # never overwrite an older round's clip
            print(save_clip('v0.377-idle-' + key, frames, pal, ms, scale=4, today=rows, today_pal=pal))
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
