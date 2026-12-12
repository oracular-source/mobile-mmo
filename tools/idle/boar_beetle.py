"""Card 3 (Art 2): idle loops for the thornback boar and the Ironshell beetle, made by nudging small parts of today's picture.
Body and feet stay planted; only the back bristles, an ear and the snout (boar) or the two feelers and the shell (beetle) move.
Round 2 (owner): belly sag removed (read wrong), breath moved to the back; mandible click removed (pincers stay still).
Round 3 (owner): boar back breath and sniff made subtler; boar saved as v0.367, the Ironshell clip is left as it was (v0.366).
Run from tools/idle: python3 boar_beetle.py  -> docs/media/clips/v0.367-idle-boar.gif (round 3) and tools/idle/<key>.json"""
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
def boar_frame(base, breathe=False, ear=False, sniff=False):
    g = grid(base)
    if breathe:  # out-breath (round 3, owner: the drop was too much): no shape change, bristles stay put;
        for x in range(10, 14):  # the lit strip under the bristles dims over 4 columns as the back settles
            g[3][x] = 'e'
    if ear:  # ear tip pricks up 1 px on top of the head
        put(g, [(21, 3, 'k'), (21, 4, 'd')])
    if sniff:  # round 3 (owner: too much): only the snout's pale tip twitches up 1 px
        put(g, [(26, 5, 'k'), (26, 6, 'h'), (27, 6, 'k'), (26, 7, 'g')])
    return done(g)


def boar():
    rows, pal = load_today('boar')
    F = lambda **k: boar_frame(rows, **k)
    seq = [  # (frame, ms): slow breaths, one ear flick, one double sniff; about 3.2 s
        (F(), 700), (F(breathe=True), 800),
        (F(), 300), (F(ear=True), 140), (F(), 360),
        (F(breathe=True), 800),
        (F(), 200), (F(sniff=True), 90), (F(), 90), (F(sniff=True), 90), (F(), 200),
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
    for key, make in (('boar', boar), ('ironshell', beetle)):
        seq, pal, rows = make()
        frames = [f for f, _ in seq]; ms = [m for _, m in seq]
        for f in frames:
            assert len(f) == len(rows) and all(len(r) == len(rows[0]) for r in f), key
        if key == 'boar':  # only the boar changed in round 3; never overwrite an older round's clip
            print(save_clip('v0.367-idle-' + key, frames, pal, ms, scale=4, today=rows, today_pal=pal))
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
