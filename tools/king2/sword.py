"""KING2: his battered greatsword (owner, Dec 23: "keep the crinkly looking sword"). Same size and colours as draw.blade, but
worn on purpose and drawn on the sword itself, so it reads the same in every pose and direction: nicks cut out of both
edges, a pitted line down the middle, a rust spot just below the guard. Steps along the blade (t) are counted from the hand."""
import math
from draw import STEEL, GOLD, LEATH, RUST

NICKS = {(4, -1), (9, -1), (13, -1), (6, 2), (11, 2), (5, 1)}    # (t, o): pixels chipped out of the edges
PITS = {(5, 0), (8, 0), (10, 1), (12, 0), (7, 1)}                 # dark pits along the middle
RUSTS = {(2, 0): RUST[1], (3, 1): RUST[0], (2, 1): RUST[2], (3, 0): RUST[1]}


def blade(f, hand, deg, n, part='sword', notch=(), w3=True, pal=STEEL, guard=9, edge=True, grip=3, wide=3):
    dx, dy = math.cos(math.radians(deg)), -math.sin(math.radians(deg)); m = max(abs(dx), abs(dy)); ux, uy = dx / m, dy / m
    nx, ny = (0, 1) if abs(dx) > abs(dy) else (1, 0)
    if abs(abs(dx) - abs(dy)) < .2: nx, ny = (1, 0)
    at = lambda t, o=0: (round(hand[0] + ux * t + nx * o), round(hand[1] + uy * t + ny * o))
    px = {}
    for t in range(2, n + 1):
        tip = t >= n - 1
        for o, c in ((-1, pal[3]), (0, pal[2]), (1, pal[1]), (2, pal[0]))[:wide]:
            if tip and o: continue
            if t == n - 2 and o == 2: continue
            if (t, o) in NICKS and not tip: continue
            if (t, o) in PITS: c = pal[0] if o else pal[1]
            if (t, o) in RUSTS: c = RUSTS[(t, o)]
            px[at(t, o)] = c
    g = at(1); half = guard // 2
    for q in range(-half, half + 1):
        px[(g[0] + nx * q, g[1] + ny * q)] = GOLD[2] if q < 0 else GOLD[1] if q < half else GOLD[0]
    px[(g[0] + nx * (half - 1), g[1] + ny * (half - 1))] = RUST[1]   # a dent of rust on the guard
    for t in range(-grip, 1): px[at(t)] = LEATH[2] if t % 2 else LEATH[1]
    px[at(-grip - 1)] = GOLD[3]; px[at(-grip - 1, -1)] = GOLD[2]; px[at(-grip - 1, 1)] = GOLD[1]
    f.draw(px, part, edge=edge)
    return px
