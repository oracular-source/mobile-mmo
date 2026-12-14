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


# ---------- Drowned Prior, Dec 13 (owner): the lantern swings again, slow and airy on a ghostly current ----------
# Takes the owner-approved loop in prior.json (one eye glance and back, jaw sag, weed drift; no drip, no seal), widens
# every frame by PADX empty columns on BOTH sides (the game centres the picture, so the body and feet stay put), then
# lifts the lantern and its chain off and hangs them again each ~110 ms on a pendulum: one full swing per loop, out
# 1 px / in 1 px around a rest point 1 px out from today's (v0.387; v0.384 was 2 out / 1 in), rising 1 px at each end (an arc), so sin() itself gives the long eased holds at the ends.
import math
PADX = 2


def prior_swing(src, rest=1):
    F, ms0, pal = src['frames'], src['ms'], src['pal']
    pad = lambda f: ['.' * PADX + r + '.' * PADX for r in f]
    base = [list(r) for r in pad(F[0])]
    X = lambda x: x + PADX                          # original column -> padded column
    lamp = {(x, y): base[y][X(x)] for y in range(18, 25) for x in range(20, 25) if base[y][X(x)] != '.'}
    lamp = {p: c for p, c in lamp.items() if not (p[0] == 20 and p[1] >= 23)}   # x20 below the lantern is his robe's edge

    def hang(f, dx, dy):
        g = [list(r) for r in pad(f)]
        for y in range(14, 25):                     # lift the old chain + lantern off (keep robe edge x20, hand x19-21)
            for x in range(21 if y >= 18 else 22, 25):
                g[y][X(x)] = '.'
        g[16][X(21)] = g[17][X(21)] = 'k'           # robe's own outline under the hand
        for (x, y), c in lamp.items():
            if c != 'k' or g[y + dy][X(x + dx)] in '.k' or x != 20:
                g[y + dy][X(x + dx)] = c
            else:
                g[y + dy][X(x + dx)] = 'k'
        top, cap = 14, 18 + dy                      # chain from the hand (x22, row 14) to the lantern cap
        chain = []
        for y in range(top, cap):
            t = (y - top) / (cap - top - 1)        # first link stays at the hand
            chain.append((22 + int(math.floor(dx * t + 0.5)), y))
        for (x, y) in chain:
            g[y][X(x)] = 'm'
        for (x, y) in chain:                        # outline the chain where it meets empty ground
            for ox in ((1,) if y == top else (-1, 1)):
                if g[y][X(x + ox)] == '.':
                    g[y][X(x + ox)] = 'k'
        if g[13][X(22)] == '.':
            g[13][X(22)] = 'k'
        return [''.join(r) for r in g]

    T = sum(ms0); step = 110; n = round(T / step); step = T / n
    starts = [sum(ms0[:i]) for i in range(len(ms0))]
    out, oms = [], []
    for i in range(n):
        t = i * step
        bi = max(j for j in range(len(F)) if starts[j] <= t)
        s = math.sin(2 * math.pi * t / T)
        dx = rest + int(math.floor(0.5 + s))      # Dec 13 owner: even swing, +-1 px around a rest moved 1 px out of the robe
        dy = -1 if abs(s) > 0.82 else 0            # rises a pixel at each end of the swing
        fr = hang(F[bi], dx, dy)
        if out and fr == out[-1]:
            oms[-1] += step
        else:
            out.append(fr); oms.append(step)
    oms = [int(round(m)) for m in oms]
    return out, oms, pal, pad(F[0])


if __name__ == '__main__':
    # Bellringer only (owner-approved v0.366). The Prior's live loop is prior.json (owner rounds through v0.383 were
    # edited there); the Dec 13 lantern swing was made once from that loop with prior_swing() into v0.384. Don't re-run
    # prior_swing on the saved prior.json: it is already widened and would pad it again.
    key, frames, ms, pal, base = bellringer()
    _, tpal = load_today(key)
    print(save_clip('v0.366-idle-' + key, frames, pal, ms, scale=4, today=base, today_pal=tpal))
    json.dump({'frames': frames, 'ms': ms, 'pal': pal}, open(os.path.join(HERE, key + '.json'), 'w'), indent=1)
