"""Draft (Art 1, Dec 14, owner's Pixel notes 1-4 on Greyfang's east stand): Greyfang's SIDE views only (east, and west
as its mirror). Not in the game. Owner: "less triangle, more dog/wolf", "a more pronounced forehead", "shave some
pixels", "thin it out a little", and the hind leg's top "kind of looks like a second tail: tie that area up".
Blight wolf and Old Scar untouched (owner: "they look fantastic, we're not messing with those").

What changes (dir_greyfang3's walk, everything else kept):
  * Head: today the skull top runs in one straight slope from the ears to the nose (rows 3 -> 4 -> 5 each a step
    longer), which reads as a triangle. A wolf's profile has a forehead over the eye, a STOP (a step down just past the
    eye) and then a flat muzzle top to the nose. Take A: one-pixel stop, skull and brow end just past the eye, the
    muzzle's lit top is the nose row; jaw and chin a pixel shorter (thinner muzzle). Take B: the same with a rounder,
    higher forehead (skull top row pulled back a pixel more) and a slimmer jaw/chin still.
  * Rump: the bottom corner of the rump (rows 12-13 behind the near hind leg) hung below the body as a dark hook
    next to the leg, reading as a second tail. The rump now curves down into the thigh: the hook pixels go, the thigh
    starts one row higher so it joins the body cleanly.
Run: python3 tools/dir_greyfang_r5.py -> docs/media/clips/v0.485-gf5-*.gif"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image
import dir_greyfang3 as G
import ns_wolves as W

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'docs', 'media', 'clips')
GROUND = (122, 138, 92)

HEAD_A = [
    "...A..A........",   # 0 ear tips
    "...Ad.Ad.......",   # 1
    "..AAdAAdA......",   # 2 ears
    "wAAAAAAAAA.....",   # 3 skull top ends over the eye (was a pixel further: the slope)
    "wwAAAAdmdA.....",   # 4 brow over the eye, then the STOP
    "AAAAAAaddaAAANN",   # 5 flat muzzle top to the nose
    "AAAAaaaaaaaaaNN",   # 6
    "AAAaAaddddddd..",   # 7 lip line
    "AAAaaaaaaa.....",   # 8 jaw a step shorter
    "AAAAddd........",   # 9 chin shorter
]
HEAD_B = [
    "...A..A........",
    "...Ad.Ad.......",
    "..AAdAAdA......",
    "wAAAAAAAA......",   # 3 rounder forehead: the top row stops a pixel sooner
    "wwAAAAdmdA.....",   # 4 brow
    "AAAAAAaddaAAANN",   # 5 muzzle top
    "AAAAaaaaaaaaaNN",   # 6
    "AAAaAadddddd...",   # 7 lip a pixel shorter
    "AAAaaaaaa......",   # 8 slimmer jaw
    "AAAAdd.........",   # 9 chin
]

# The rump: rows 12-13 of the body grid had 'Aad' at 3-5 and fringe pixels at 4 and 6 hanging below the round of the
# rump, beside the near hind leg (body x7): together with the leg's dark outline they made a curl. Tied up: row 12
# starts at the leg, row 13's fringe starts after the leg.
BODY = list(G.SIDE_BODY)
BODY[12] = G.row(G.SW_, (5, 'ad'), (7, 'dddddddddd'), (17, 'w'), (19, 'A'), (21, 'A'), (23, 'A'))
BODY[13] = G.row(G.SW_, (8, 'd'), (10, 'd'), (12, 'd'), (14, 'ddd'), (18, 'd'))
BODY[11] = G.row(G.SW_, (3, 'Aaddaaaaaaaaaaa'), (18, 'wAAAAAAd'))


def frames(head, body):
    """The side walk (stand, A, stand, B) with this head and body, outlined."""
    old_body = G.SIDE_BODY
    G.SIDE_BODY = body
    try:
        f = lambda *a: W.outline(G.side_compose(head, *a[:0], lifted=a[0], back=a[1], tail=a[2]))
        st = f((), (), 'mid')
        return [st, f(G.A_LIFT, ('ff', 'nh'), 'up'), st, f(G.B_LIFT, ('nf', 'fh'), 'down')]
    finally:
        G.SIDE_BODY = old_body


def hexc(c): return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))


def paint(im, rows, ox, oy, flip=False):
    for y, r in enumerate(rows):
        for x, c in enumerate(r[::-1] if flip else r):
            if c != '.': im.putpixel((ox + x, oy + y), hexc(G.PAL[c]))


def strip(takes, i, pad=6):
    """Takes side by side (today, A, B), facing right on the top row and left below."""
    w, h = len(takes[0][0][0]), len(takes[0][0])
    im = Image.new('RGB', ((w + pad) * len(takes) + pad, (h + pad) * 2 + pad), GROUND)
    for k, fr in enumerate(takes):
        paint(im, fr[i], pad + k * (w + pad), pad)
        paint(im, fr[i], pad + k * (w + pad), pad * 2 + h, flip=True)
    return im


def save(name, fs, ms, S):
    big = [f.resize((f.width * S, f.height * S), Image.NEAREST) for f in fs]
    p = os.path.join(OUT, name)
    big[0].save(p, save_all=True, append_images=big[1:], duration=ms, loop=0, disposal=1)
    print(p)


def main():
    today = frames(G.HEAD_CLOSED, G.SIDE_BODY)
    A, B = frames(HEAD_A, BODY), frames(HEAD_B, BODY)
    for t in (today, A, B):
        for f in t: assert len(f) == len(today[0]) and len(f[0]) == len(today[0][0])
    save('v0.485-gf5-side-walk.gif', [strip([today, A, B], i) for i in range(4)], 180, 5)
    save('v0.485-gf5-side-stand.gif', [strip([today, A, B], 0)], 1000, 8)


if __name__ == '__main__':
    main()


def closeups():
    """Close-ups for review: the head (front half) and the rump/hind legs (back half), today / A / B, walking."""
    import dir_greyfang3 as G2
    T = [frames(G2.HEAD_CLOSED, G2.SIDE_BODY), frames(HEAD_A, BODY), frames(HEAD_B, BODY)]
    for name, x0, x1 in (('head', 20, 43), ('rump', 0, 20)):
        fs = []
        for i in range(4):
            parts = [[r[x0:x1] for r in t[i]] for t in T]
            w, h, pad = x1 - x0, len(parts[0]), 3
            im = Image.new('RGB', ((w + pad) * 3 + pad, h + pad * 2), GROUND)
            for k, p in enumerate(parts): paint(im, p, pad + k * (w + pad), pad)
            fs.append(im)
        save('v0.485-gf5-%s-close.gif' % name, fs, 180, 10)


if __name__ == '__main__' and '--close' in sys.argv:
    closeups()
