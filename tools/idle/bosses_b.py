"""Card 3 (Art 2): idle loops for the Skeleton King (boss1) and the Weeping Bride (bride), built by editing today's still.
Feet and body stay put; only small parts move. Run from tools/idle: python3 bosses_b.py"""
import json, os
from clip import load_today, save_clip
HERE = os.path.dirname(os.path.abspath(__file__))


def put(g, x, y, ch):
    g[y][x] = ch


REST = 2400  # ms he stands still before the action (owner: long rest between actions)


def king_base(pad=0):
    """Today's King with the free (left, no-sword) arm lifted out of the cloak: the cloak fills where it hung.
    pad = empty rows added on top (room to lift his head)."""
    rows, pal = load_today('boss1')
    g = [list('.' * len(rows[0])) for _ in range(pad)] + [list(r) for r in rows]
    for y in range(13, 23):
        put(g, 3, y + pad, 'o')
    put(g, 2, 22 + pad, 'o'); put(g, 4, 22 + pad, 'p')
    return g, pal, rows


def arm(g, hand, pad=0, reach=4):
    """Free arm raised: elbow out at the left edge, forearm straight up the left side, hand flat across to the skull.
    hand = the row the hand sits on (before pad); reach = the last column the fingers touch."""
    o = pad
    for x in range(1, reach + 1):                 # outline over the hand
        if g[hand - 1 + o][x] == '.': put(g, x, hand - 1 + o, 'k')
    put(g, 0, hand + o, 'k')
    for x in range(1, reach + 1):
        put(g, x, hand + o, 'f' if x == reach else 'g')   # fingertip a shade darker
    for x in range(2, reach + 1):                 # outline under the hand
        if g[hand + 1 + o][x] in '.': put(g, x, hand + 1 + o, 'k')
    if g[hand + 1 + o][reach] == 'k' and g[hand + 1 + o][reach + 1] == 'k' and g[hand + 2 + o][reach] in '.k':
        put(g, reach, hand + 1 + o, 'f')          # fingertips curl down onto the skull, so it reads as a hand
        if g[hand + 2 + o][reach] == '.': put(g, reach, hand + 2 + o, 'k')
    for y in range(hand + 1, 10):                 # forearm up the left side
        put(g, 0, y + o, 'k'); put(g, 1, y + o, 'g'); put(g, 2, y + o, 'k')
    put(g, 0, 10 + o, 'k'); put(g, 1, 10 + o, 'f'); put(g, 2, 10 + o, 'k')   # elbow
    put(g, 1, 11 + o, 'k'); put(g, 2, 11 + o, 'g')                             # upper arm into the shoulder
    put(g, 1, 12 + o, 'k'); put(g, 2, 12 + o, 'g')


def boss1_a():
    """Take A: he scratches his head with the free arm, then rests."""
    frames, ms = [], []
    rest, pal, rows = king_base()
    frames.append([''.join(r) for r in rest]); ms.append(REST)
    seq = [(8, 4, 110), (5, 5, 110), (4, 5, 120), (3, 5, 90), (4, 5, 90), (3, 5, 90), (4, 5, 90), (3, 5, 90),
           (4, 5, 140), (5, 5, 110), (8, 4, 110)]   # (hand row, reach, ms): rise, scratch scratch scratch, drop
    for hand, reach, t in seq:
        g, _, _ = king_base(); arm(g, hand, 0, reach)
        frames.append([''.join(r) for r in g]); ms.append(t)
    return 'boss1_a', frames, ms, pal, rows


def boss1_b(pad=4):
    """Take B: he grips his skull, lifts it off his neck, holds it a moment, sets it back. Grid is `pad` rows taller
    (empty on top) so the skull has room to rise; feet stay on the same bottom row."""
    frames, ms = [], []
    rest, pal, rows = king_base(pad)
    # resting frame keeps the hanging arm: today's picture with blank rows on top
    still = ['.' * len(rows[0])] * pad + rows
    frames.append(still); ms.append(REST)

    def lifted(d):
        g, _, _ = king_base(pad)
        head = [g[y][:] for y in range(pad, pad + 10)]          # crown + skull + teeth (rows 0-9)
        jaw = g[pad + 10][8:15]
        for y in range(pad, pad + 10):                          # clear the head
            g[y] = list('.' * len(g[y]))
        if d:
            for y, r in enumerate(head):
                for x, ch in enumerate(r):
                    if ch != '.': put(g, x, pad + y - d, ch)
            for x, ch in enumerate(jaw):                          # lower jaw comes up with the skull
                put(g, 8 + x, pad + 10 - d, ch)
            put(g, 7, pad + 10 - d, 'k'); put(g, 15, pad + 10 - d, 'k')   # close the jaw's outline
            for x in range(8, 15):
                if g[pad + 11 - d][x] == '.': put(g, x, pad + 11 - d, 'k')
            for x in range(8, 15):                                # open neck: dark ring with violet light inside
                put(g, x, pad + 10, 'k')
            put(g, 10, pad + 10, 'h'); put(g, 11, pad + 10, 'j'); put(g, 12, pad + 10, 'h')
            if d >= 2:
                put(g, 10, pad + 9, 'k'); put(g, 11, pad + 9, 'i'); put(g, 12, pad + 9, 'k')   # wisp of violet
            if d >= 3:
                put(g, 11, pad + 8, 'j')
        else:
            for y, r in enumerate(head):
                for x, ch in enumerate(r):
                    if ch != '.': put(g, x, pad + y, ch)
        arm(g, 6 - d, pad, 4)                                     # hand grips the skull's side and rises with it
        return [''.join(r) for r in g]

    for d, t in [(0, 130), (1, 90), (3, 90), (4, 500), (3, 90), (1, 90), (0, 140)]:
        frames.append(lifted(d)); ms.append(t)
    return 'boss1_b', frames, ms, pal, rows


def bride():
    rows, pal = load_today('bride')
    frames, ms = [], []
    n = 12                                        # 12 beats of 240 ms (2.9 s)
    tear = {6: (6, 5), 7: (5, 6), 8: (5, 7)}      # a tear glints under the eye and runs down the cheek
    tips = [0, 0, 0, 1, 1, 1, 1, 1, 1, 0, 0, 0]   # hem tatters drift one way, then back
    for f in range(n):
        g = [list(r) for r in rows]
        if f in tear:
            x, y = tear[f]; put(g, x, y, 'd')
        # muddy hem tatters (tips at columns 3 and 10 sway right a pixel, 6 and 13 the other beat)
        for x in ((3, 10) if tips[f] else (6, 13)):
            if g[20][x + 1] == 'k':
                put(g, x, 20, 'k'); put(g, x + 1, 20, 'n'); put(g, x, 21, '.'); put(g, x + 1, 21, 'k')
        frames.append([''.join(r) for r in g]); ms.append(240)
    return 'bride', frames, ms, pal, rows


def contact(sets, path, scale=6):
    from PIL import Image
    from clip import _paint
    W = max(len(fr) * (len(fr[0][0]) + 2) for _, fr, _, _, _ in sets) + 2  # one row per creature
    H = sum(len(fr[0]) + 3 for _, fr, _, _, _ in sets)
    im = Image.new('RGB', (W, H), (122, 138, 92)); y = 1
    for _, fr, _, pal, _ in sets:
        for i, f in enumerate(fr):
            _paint(im, f, pal, 1 + i * (len(f[0]) + 2), y)
        y += len(fr[0]) + 3
    im.resize((W * scale, H * scale), Image.NEAREST).save(path)


if __name__ == '__main__':
    sets = [boss1_a(), boss1_b(), bride()]
    for key, frames, ms, pal, rows in sets:
        assert len({len(f) for f in frames}) == 1 and all(len(r) == len(rows[0]) for f in frames for r in f)
        print(save_clip('v0.366-idle-' + key.replace('_', '-'), frames, pal, ms, scale=4, today=rows, today_pal=pal))
        json.dump({'frames': frames, 'ms': ms, 'pal': pal}, open(os.path.join(HERE, key + '.json'), 'w'), indent=1)
    contact(sets, '/tmp/idle_bosses_b.png')
