"""Card 3 (Art 2): idle loops for the Skeleton King (boss1) and the Weeping Bride (bride), built by editing today's still.
Feet and body stay put; only small parts move. Run from tools/idle: python3 bosses_b.py"""
import json, os
from clip import load_today, save_clip
HERE = os.path.dirname(os.path.abspath(__file__))


def put(g, x, y, ch):
    g[y][x] = ch


def boss1():
    rows, pal = load_today('boss1')
    frames, ms = [], []
    # 10 beats of 260 ms (2.6 s). Eyes flicker every beat; the cloak's back hem lifts and settles; the jaw clacks once.
    hem = [0, 0, 1, 2, 2, 1, 0, 0, 0, 0]       # 0 hangs, 1 one tatter lifts, 2 hem swings back
    jaw = [0, 0, 0, 0, 0, 0, 0, 1, 0, 0]       # one quick clack
    flick = [0, 0, 1, 0, 1, 1, 0, 0, 1, 0]     # uneven flicker so it reads as fire, not a blink
    for f in range(10):
        g = [list(r) for r in rows]
        # violet socket fire: two shades swap, and now and then a lick of flame rises above a socket
        if flick[f]:                              # same socket shape, the two flame shades trade places
            for x in (8, 13):
                put(g, x + 1, 6, 'j'); put(g, x, 7, 'j'); put(g, x + 1, 7, 'i')
        if f in (3, 8):
            put(g, 9, 5, 'j')                    # flame licks up from the near socket
        if f == 4:
            put(g, 14, 5, 'j')                   # and from the far one
        # cloak hem (back, left side) stirring
        if hem[f] >= 1:
            put(g, 2, 28, 'k')                   # a tatter tip drops a pixel lower / sways back
        if hem[f] == 2:
            put(g, 1, 27, 'k'); put(g, 2, 27, 'q')
            put(g, 2, 28, 'k'); put(g, 3, 28, 'k'); put(g, 4, 28, 'k')
            put(g, 0, 25, 'k'); put(g, 1, 25, 'q')   # edge above follows the swing
        # jaw drops open one pixel: the teeth row goes dark in the middle
        if jaw[f]:
            for x in range(10, 13):                # middle teeth gape (a full dark bar read as a moustache)
                put(g, x, 9, 'h')
            put(g, 9, 9, 'g'); put(g, 13, 9, 'g')  # side teeth stay bone so the gape sits in the middle
        frames.append([''.join(r) for r in g]); ms.append(260 if not jaw[f] else 180)
    return 'boss1', frames, ms, pal, rows


def bride():
    rows, pal = load_today('bride')
    frames, ms = [], []
    n = 12                                        # 12 beats of 240 ms (2.9 s)
    sob = [0, 0, 0, 0, 0, 1, 0, 1, 0, 0, 0, 0]    # two quick sob hitches
    tear = {6: (6, 5), 7: (5, 6), 8: (5, 7)}      # a tear glints under the eye and runs down the cheek
    tips = [0, 0, 0, 1, 1, 1, 1, 1, 1, 0, 0, 0]   # hem tatters drift one way, then back
    for f in range(n):
        g = [list(r) for r in rows]
        if sob[f]:                               # shoulders hitch up a pixel beside the chin
            put(g, 5, 7, 'g'); put(g, 9, 7, 'g')
        if f in tear:
            x, y = tear[f]; put(g, x, y, 'd')
        # veil: a slow ripple travels down its back edge (one row tucks in a pixel)
        vr = 8 + (f // 2) % 6
        if vr <= 12:
            put(g, 0, vr, '.'); put(g, 1, vr, 'k')
        # muddy hem tatters (tips at columns 3 and 10 sway right a pixel, 6 and 13 the other beat)
        for x in ((3, 10) if tips[f] else (6, 13)):
            if g[20][x + 1] == 'k':
                put(g, x, 20, 'k'); put(g, x + 1, 20, 'n'); put(g, x, 21, '.'); put(g, x + 1, 21, 'k')
        frames.append([''.join(r) for r in g]); ms.append(240)
    return 'bride', frames, ms, pal, rows


def contact(sets, path, scale=6):
    from PIL import Image
    from clip import _paint
    W = max(len(fr) * (len(fr[0][0]) + 2) for _, fr, _, _, _ in sets) + 2
    H = sum(len(fr[0]) + 3 for _, fr, _, _, _ in sets)
    im = Image.new('RGB', (W, H), (122, 138, 92)); y = 1
    for _, fr, _, pal, _ in sets:
        for i, f in enumerate(fr):
            _paint(im, f, pal, 1 + i * (len(f[0]) + 2), y)
        y += len(fr[0]) + 3
    im.resize((W * scale, H * scale), Image.NEAREST).save(path)


if __name__ == '__main__':
    sets = [boss1(), bride()]
    for key, frames, ms, pal, rows in sets:
        assert all(len(f) == len(rows) and all(len(r) == len(rows[0]) for r in f) for f in frames)
        print(save_clip('v0.365-idle-' + key, frames, pal, ms, scale=4, today=rows, today_pal=pal))
        json.dump({'frames': frames, 'ms': ms, 'pal': pal}, open(os.path.join(HERE, key + '.json'), 'w'), indent=1)
    contact(sets, '/tmp/idle_bosses_b.png')
