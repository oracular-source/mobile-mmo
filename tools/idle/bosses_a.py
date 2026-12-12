"""Card 3 (Art 2): idle loops for the two Dungeon 1 bosses (Bellringer, Drowned Prior), drawn by editing today's still.
Run from tools/idle: python3 bosses_a.py  -> docs/media/clips/v0.366-idle-<key>.gif and tools/idle/<key>.json"""
import json, os
from clip import load_today, save_clip
HERE = os.path.dirname(os.path.abspath(__file__))


def grid(rows):
    return [list(r) for r in rows]


def flat(g):
    return [''.join(r) for r in g]


# ---------- Bellringer (round 2, owner): breath only, plus a quick eye blink ----------
def bellringer():
    base, pal = load_today('bellringer')

    def make(up=False, blink=False):
        g = grid(base)
        if up:   # the hump of his back (cols 0-5) lifts one pixel; head, maul and feet stay put
            for y in range(5, 12):
                for x in range(0, 6):
                    g[y][x] = base[y + 1][x]
        if blink:  # ember eyes shut: same dark as the face under the hood
            g[11][10] = g[11][14] = 'j'
        return flat(g)

    frames = [make(), make(up=True), make(up=True, blink=True), make(up=True), make(), make(blink=True), make()]
    ms = [800, 550, 110, 550, 700, 110, 300]
    return 'bellringer', frames, ms, pal, base


# ---------- Drowned Prior (round 2): jaw sags (kept connected), lantern swings, eyes glance, weed drift, hem drip ----------
def prior():
    base, pal = load_today('prior')

    def make(eyes=0, lamp=0, weed=False, jaw=False, drop=0):
        g = grid(base)
        if eyes == -1:   # glance left: both pale eyes one pixel back in their sockets
            g[6][7], g[6][8], g[6][11], g[6][12] = 'f', 'd', 'f', 'd'
        elif eyes == 1:  # glance right: right eye slides to the socket's far side (left eye is already there)
            g[6][11], g[6][12], g[6][13] = 'e', 'd', 'f'  # inner dark pixel turns to skin so only one dark sits beside the eye (owner round 2)
        if lamp:  # lantern swings on its chain: -1 = bottom swings in, +1 = top tips in (bottom out)
            rows = (21, 22) if lamp == -1 else (18, 19)
            for y in rows:
                g[y][19:24] = list(base[y][20:25]); g[y][24] = '.'
            if lamp == -1:
                g[23][20:24] = list(base[23][21:24]) + ['.']; g[24][21] = 'k'; g[24][22] = '.'
        if weed:   # lower tips of the two hanging strands drift one pixel with the water
            g[23][4] = g[24][4] = 'r'; g[23][5] = g[24][5] = 'j'; g[25][3] = 'r'; g[25][4] = 'h'
            g[23][16] = g[24][16] = 'r'; g[23][17] = g[24][17] = 'j'; g[25][17] = 'r'; g[25][18] = 'h'
        if jaw:    # slack jaw: mouth opens a pixel, the whole chin (3 px) drops with skin down both cheeks
            g[10][8] = 'e'; g[10][9] = g[10][10] = 'd'; g[10][11] = 'e'
            g[11][8] = 'd'; g[11][9] = g[11][10] = 'e'; g[11][11] = 'i'; g[11][12] = 'd'
        if drop == 1:   # drop lets go of the hem
            g[27][7] = 'k'; g[28][7] = 'x'
        elif drop == 2:  # gone; hem empty for a beat before it swells again
            g[27][7] = 'k'; g[28][7] = '.'
        return flat(g)

    frames = [make(), make(eyes=-1, lamp=-1), make(eyes=-1, weed=True), make(weed=True, jaw=True),
              make(eyes=1, lamp=1, weed=True, jaw=True, drop=1), make(eyes=1, lamp=1, weed=True, jaw=True, drop=2),
              make(eyes=1, drop=2), make()]
    ms = [500, 500, 450, 450, 150, 350, 450, 450]
    return 'prior', frames, ms, pal, base


if __name__ == '__main__':
    for fn in (bellringer, prior):
        key, frames, ms, pal, base = fn()
        assert all(len(f) == len(base) and all(len(r) == len(base[0]) for r in f) for f in frames)
        _, tpal = load_today(key)
        print(save_clip(('v0.367-idle-' if key == 'prior' else 'v0.366-idle-') + key, frames, pal, ms, scale=4, today=base, today_pal=tpal))
        json.dump({'frames': frames, 'ms': ms, 'pal': pal}, open(os.path.join(HERE, key + '.json'), 'w'), indent=1)
