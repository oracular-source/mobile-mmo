"""TB1 round 2 (owner, Dec 14 16:44: "hard to picture"): builds a real Town 1 map for layout take B or C so it can be
filmed in the game. Writes js/data/maps/town1.js in a SCRATCH copy of the repo only (never pushed as the game map).
Run in the scratch copy: python3 tools/town_layout_draft.py b   (or c)
Shapes: wall ring, flagstone square + street, worn dirt paths, herb garden with a bush hedge, rail-fence paddock."""
import sys, math, random

N = 42
random.seed(7)

def blank():
    g = [['T' if random.random() < 0.72 else ',' for _ in range(N)] for _ in range(N)]
    return g

def fill(g, test, ch):
    for y in range(N):
        for x in range(N):
            if test(x + 0.5, y + 0.5): g[y][x] = ch

def ell(cx, cy, rx, ry): return lambda x, y: ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1

def line(g, pts, ch, w=1):
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        n = int(max(abs(bx - ax), abs(by - ay)) * 3) + 1
        for i in range(n + 1):
            x = ax + (bx - ax) * i / n; y = ay + (by - ay) * i / n
            for dx in range(w):
                for dy in range(w):
                    xi, yi = int(x + dx - (w - 1) / 2), int(y + dy - (w - 1) / 2)
                    if 0 <= xi < N and 0 <= yi < N and g[yi][xi] in ',e:': g[yi][xi] = ch

def rect(g, x0, y0, x1, y1, ch, border=None, gap=()):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            edge = x in (x0, x1) or y in (y0, y1)
            if border and edge: g[y][x] = ',' if (x, y) in gap else border
            elif not border: g[y][x] = ch
            elif ch: g[y][x] = ch

def ring(g, inside):
    """Grass inside, a one-tile stone wall where inside meets outside (8-way), forest beyond."""
    ins = [[inside(x + 0.5, y + 0.5) for x in range(N)] for y in range(N)]
    for y in range(N):
        for x in range(N):
            if ins[y][x]: g[y][x] = ','
            elif any(0 <= x + dx < N and 0 <= y + dy < N and ins[y + dy][x + dx] for dx in (-1, 0, 1) for dy in (-1, 0, 1)):
                g[y][x] = 'W'
    # a clear strip of grass hugging the outside of the wall (trees don't grow into masonry)
    for y in range(N):
        for x in range(N):
            if g[y][x] == 'T' and any(0 <= x + dx < N and 0 <= y + dy < N and g[y + dy][x + dx] == 'W' for dx in (-1, 0, 1) for dy in (-1, 0, 1)):
                g[y][x] = ','

def road_in(g, gate_x, gate_bottom):
    for y in range(0, gate_bottom + 1):
        g[y][gate_x + 2] = '='; g[y][gate_x + 3] = '='
        for x in (gate_x + 1, gate_x + 4):
            if g[y][x] == 'T': g[y][x] = ','
    for y in range(gate_bottom - 3, gate_bottom + 1):   # the gatehouse footprint and its towers
        for x in range(gate_x, gate_x + 6): g[y][x] = '=' if x in (gate_x + 2, gate_x + 3) else ','

HEAD = """// Town 1 layout DRAFT {take} (TB1 round 2, Art 2, Dec 14). Scratch only: filmed for the owner, never shipped as the game map.
'use strict';
MAPS.town1 = {{
  name: 'Town 1', zone: [53, 113], tint: 'dusk', start: 'north', rules: '', startAt: [{sx}, {sy}],
  wake: 'You wake by the hearth in Town 1.',
  enter: 'Town 1. Everyone you need is round the square.',
  tiles: [
{rows}
  ],
  things: `
{things}
`
}};
"""

def take_b():
    g = blank()
    ring(g, lambda x, y: 10 <= x <= 31 and 9 <= y <= 35 and not (min(x - 10, 31 - x) < 3 and min(y - 9, 35 - y) < 3 and math.hypot(3 - min(x - 10, 31 - x), 3 - min(y - 9, 35 - y)) > 3))
    road_in(g, 18, 9)
    fill(g, lambda x, y: 20 <= x < 22 and 10 <= y < 21, 's')            # the main street, gate to square
    fill(g, ell(20.5, 23.5, 4.6, 3.8), 's')                             # the square round the hearth
    rect(g, 14, 27, 21, 33, 'e')   # the wizard's garden, open to the square
    rect(g, 14, 27, 21, 33, None, border='b', gap={(17, 27), (18, 27), (19, 27)})
    rect(g, 11, 19, 15, 25, None, border='j'); g[22][15] = 'Q'           # paddock, gate on its square side
    for y in range(20, 25):
        for x in range(12, 15): g[y][x] = ','
    line(g, [(18.5, 27.2), (18.5, 28.6)], ':', 2)
    line(g, [(24.6, 24.5), (26.5, 28.5)], ':', 2)                       # square to the stable door
    line(g, [(16.2, 22.5), (15.6, 22.5)], ':', 1)                       # square to the paddock gate
    line(g, [(19.5, 16.2), (15.5, 16.4)], ':', 2)                       # street to the smith
    line(g, [(21.5, 18.6), (25.5, 18.4)], ':', 2)                       # street to the bank steps
    line(g, [(19.5, 12.4), (17.5, 12.4)], ':', 1)                       # street to the gem stall
    line(g, [(21.5, 14.2), (26.5, 14.4)], ':', 1)                       # street to the townhouse
    things = """obj town_gate 18 6
exit north 20 7 to=crossroads land=26,37.2 lit
exit north2 21 7 to=crossroads land=26,37.2
obj campfire 20 23 half
obj bench 17 25
obj bench 23 25
# down the street, west side: the gem cutter, then the smith (tour 1, 2)
obj gem_table 16 11
obj lantern 18 11
obj forge 13 14
obj barrels 18 14
# east side: the townhouse, then the bank on the corner of the square, Marrow's wagon beside it (tour 3, 4)
obj townhouse 25 11
obj bank 23 15
obj wagon 25 19
# the end of the street: the wizard's tower in his garden, orb at the garden gate (tour 5); stable beside it (tour 6)
obj wizard_tower 16 29 half
obj orb_stand 20 28 half
obj stable 23 28
obj hay_bale 12 20
obj trough 12 24
obj well 17 19
critter horse 13.6 22.4
npc gems 16.8 12.7
npc smith 15.5 16.8
npc bank 25.5 18.9
npc marrow 26.4 21.7
npc wizard 19.4 28.9
critter dog 12.6 15.9
critter crow 26.2 27.6 1 high
label 21 4 Gate
label 17 10 Gems
label 15 13 Smith
label 25 14 Bank
label 26 19 Marrow
label 20 35 Wizard
label 26 27 Stable"""
    return g, things, (20, 21)

def take_c():
    g = blank()
    ring(g, ell(20.5, 21.5, 15.2, 15.4))
    road_in(g, 18, 6)
    fill(g, lambda x, y: 20 <= x < 22 and 7 <= y < 12, 's')
    fill(g, ell(20.5, 15.5, 5.4, 4.3), 's')                             # the market square
    for x in range(6, 36):                                               # the inner wall between the two quarters, an arch in the middle
        if g[23][x] in ',T': g[23][x] = 'W' if x not in (19, 20, 21, 22) else 's'
    rect(g, 15, 25, 24, 33, 'e')
    rect(g, 15, 25, 24, 33, None, border='b', gap={(19, 25), (20, 25), (21, 25), (22, 25)})
    rect(g, 8, 25, 13, 31, None, border='j'); g[25][11] = 'Q'
    for y in range(26, 31):
        for x in range(9, 13): g[y][x] = ','
    line(g, [(20.5, 19.6), (20.5, 26)], 's', 2)                          # square through the arch to the garden
    line(g, [(22.5, 24.5), (28.5, 28.5)], ':', 2)                       # to the stable door
    line(g, [(18.5, 24.5), (11.5, 25.2)], ':', 1)                       # to the paddock gate
    line(g, [(15.5, 14.5), (13.5, 14.6)], ':', 2)                       # square to the smith
    line(g, [(16, 17.5), (12.5, 18.4)], ':', 1)                         # square to the gems
    line(g, [(25.8, 16.4), (28.5, 16.6)], ':', 2)                       # square to the bank steps
    things = """obj town_gate 18 3
exit north 20 4 to=crossroads land=26,37.2 lit
exit north2 21 4 to=crossroads land=26,37.2
obj campfire 20 15 half
obj bench 17 13
obj bench 23 13
# market square, west: smith and gem cutter (tour 1, 2); east: bank with Marrow's wagon beside it (tour 3, 4)
obj forge 11 12
obj barrels 16 12
obj gem_table 11 17
obj lantern 13 17
obj townhouse 23 9
obj bank 27 13
obj wagon 29 17
obj well 15 18
# through the arch: the wizard's grounds (tour 5, 6)
obj wizard_tower 19 30 half
obj orb_stand 21 26 half
obj stable 26 25
obj hay_bale 9 26
obj trough 10 30
critter horse 10.6 28.2
npc smith 13.5 14.8
npc gems 12.6 18.7
npc bank 29.5 16.9
npc marrow 31.0 19.6
npc wizard 20.3 26.9
critter dog 8.6 13.9
critter crow 30.2 24.6 1 high
label 21 1 Gate
label 11 11 Smith
label 12 16 Gems
label 29 12 Bank
label 31 17 Marrow
label 20 34 Wizard
label 30 24 Stable"""
    return g, things, (20, 13)

if __name__ == '__main__':
    k = sys.argv[1]
    g, things, (sx, sy) = take_b() if k == 'b' else take_c()
    rows = '\n'.join("    '%s'," % ''.join(r) for r in g)
    open('js/data/maps/town1.js', 'w').write(HEAD.format(take=k.upper(), sx=sx, sy=sy, rows=rows, things=things))
    print('wrote town1.js take', k)
