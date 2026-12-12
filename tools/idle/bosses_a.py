"""Card 3 (Art 2): idle loops for the two Dungeon 1 bosses (Bellringer, Drowned Prior), drawn by editing today's still.
Run from tools/idle: python3 bosses_a.py  -> docs/media/clips/v0.365-idle-<key>.gif and tools/idle/<key>.json"""
import json, os
from clip import load_today, save_clip
HERE = os.path.dirname(os.path.abspath(__file__))


def grid(rows):
    return [list(r) for r in rows]


def flat(g):
    return [''.join(r) for r in g]


# ---------- Bellringer: heavy breathing (back hump rises 1 px), ember eyes flicker, belt handbell sways ----------
def bellringer():
    base, pal = load_today('bellringer')
    pal = dict(pal); pal['N'] = '#c4501e'   # dimmer ember for the flicker (same hue, no glow added)

    def make(up=False, dim=False, bell=0):
        g = grid(base)
        if up:   # the hump of his back (cols 0-5) lifts one pixel; head, fists and feet stay put
            for y in range(5, 12):
                for x in range(0, 6):
                    g[y][x] = base[y + 1][x]
        if dim:
            for x, y in ((10, 11), (14, 11)):
                g[y][x] = 'N'
        if bell:  # handle (row 19-20) stays; the bell body (rows 21-23) tips one pixel
            body = {(x, y): base[y][x] for y in (21, 22, 23) for x in (8, 9)}
            for (x, y) in body:
                g[y][x] = 'q'
            for (x, y), c in body.items():
                g[y][x + bell] = c
        return flat(g)

    frames = [make(), make(up=True, bell=1), make(up=True), make(up=True, dim=True), make(up=True),
              make(bell=-1), make(), make(dim=True)]
    ms = [600, 450, 500, 110, 290, 450, 450, 110]
    return 'bellringer', frames, ms, pal, base


# ---------- Drowned Prior: water drips from the hem, weed strands drift, slack jaw drops, lantern breathes ----------
def prior():
    base, pal = load_today('prior')
    pal = dict(pal); pal['U'] = '#d8a850'; pal['V'] = '#f0d890'   # lantern a shade dimmer

    def make(dim=False, weed=False, jaw=False, drop=0):
        g = grid(base)
        if dim:
            for y in range(19, 22):
                g[y][22] = {'u': 'U', 'v': 'V', 'w': 'w'}[base[y][22]]
        if weed:   # lower tips of the two hanging strands drift one pixel with the water
            g[23][4] = g[24][4] = 'r'; g[23][5] = g[24][5] = 'j'; g[25][3] = 'r'; g[25][4] = 'h'
            g[23][16] = g[24][16] = 'r'; g[23][17] = g[24][17] = 'j'; g[25][17] = 'r'; g[25][18] = 'h'
        if jaw:    # slack jaw sags: mouth opens a pixel, chin drops into the hood shadow
            g[10][9] = g[10][10] = 'd'; g[11][9] = 'e'; g[11][10] = 'e'
        if drop == 1:   # drop lets go of the hem
            g[27][7] = 'k'; g[28][7] = 'x'
        elif drop == 2:  # gone; hem empty for a beat before it swells again
            g[27][7] = 'k'; g[28][7] = '.'
        return flat(g)

    frames = [make(), make(dim=True), make(dim=True, weed=True), make(dim=True, weed=True, jaw=True),
              make(weed=True, jaw=True, drop=1), make(weed=True, jaw=True, drop=2), make(jaw=True, drop=2), make()]
    ms = [450, 450, 500, 350, 140, 300, 300, 450]
    return 'prior', frames, ms, pal, base


if __name__ == '__main__':
    for fn in (bellringer, prior):
        key, frames, ms, pal, base = fn()
        assert all(len(f) == len(base) and all(len(r) == len(base[0]) for r in f) for f in frames)
        _, tpal = load_today(key)
        print(save_clip('v0.365-idle-' + key, frames, pal, ms, scale=4, today=base, today_pal=tpal))
        json.dump({'frames': frames, 'ms': ms, 'pal': pal}, open(os.path.join(HERE, key + '.json'), 'w'), indent=1)
