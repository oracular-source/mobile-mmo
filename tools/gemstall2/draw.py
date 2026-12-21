"""GEM CUTTER'S STALL golden example (Art 1, STALL1, Dec 20): three takes as pixel pictures, drawn at true size.
Run from the repo root: python3 tools/gemstall2/draw.py
  -> js/data/gemstall2.js, tools/gemstall2/out/sheet.png (6x, not shipped).
Coordinates are from the stall's top-left tile corner (X, Y); the footprint is 2 x 1 tiles, x 0..31, ground line y 16.
Fixed in every take, so hitbox and light don't move: posts at x 0-1 and 30-31, counter top y 2..6, its front down to 14,
the lamp's glass at x 26..28, y -7..-4 (LAMP). The canopy narrows toward its top so the street lantern (x -4..1, y -22..-14)
always hangs clear of it.
References (technique only, "pixel market stall", medieval market stalls): the canopy is seen from above and in front, so it
is a tall sloped face with a short hanging edge, not a flat strip; wares sit on a cloth in a contrasting dark so they pop;
one hero piece bigger than the rest says what is sold.
Rulebook: light from the top left, 3 shades + highlight, shadows lean purple, edges in the material's own dark (no black)."""
import json, os

PAL = {'h': '#17131c', 'H': '#221c28',                                  # the shade inside
       'e': '#241812', 'd': '#3e2c1e', 'b': '#5e422a', 'B': '#7a583a', 'L': '#9a7550',   # wood: edge, dark, mid, lit, lip
       'x': '#0f2a30', 't': '#1c4a50', 'T': '#2a6a6c', 'U': '#3c8684',                   # teal cloth
       'z': '#4e4650', 'c': '#8c8272', 'C': '#b8ac90', 'D': '#d4c8a8',                   # cream cloth
       'v': '#1e1226', 'p': '#35203f', 'P': '#4c2e58', 'Q': '#664074',                   # plum velvet
       'g': '#6e4c1c', 'G': '#b08434', 'Y': '#e8c868',                                   # brass, gold
       'q': '#3a241c', 'r': '#56362a', 's': '#6e4632', 'S': '#8a5a40', 'm': '#3a4d2c', 'M': '#4d6640',  # shingles, moss
       'k': '#3a3540', 'K': '#5a5464', 'j': '#7c7688',                                   # rock (geode rind)
       'l': '#ffb860', 'o': '#ffe0a0', 'i': '#2b2738', 'w': '#ffffff',
       '1': '#6a1230', '2': '#c02c50', '3': '#f0708c',   # ruby
       '4': '#0f4a2c', '5': '#2a9a50', '6': '#78dc90',   # emerald
       '7': '#182e78', '8': '#3a6cd0', '9': '#8cb8f8',   # sapphire
       'a': '#7a4a10', 'A': '#d89a28', 'E': '#f8dc80',   # topaz
       'n': '#3c1c60', 'N': '#8448c0', 'O': '#c494f0'}   # amethyst

GEMS = {'r': '123', 'e': '456', 's': '789', 't': 'aAE', 'm': 'nNO'}
CUT = ['.322.', '3w221', '.221.', '..1..']               # a brilliant cut, 5 x 4: table lit top left, point down
SMALL = ['32.', 'w21', '.1.']                              # 3 x 3
BIG = ['.332222.', '3ww32221', '.332211.', '..3221..', '...21...']  # the hero stone / sign, 8 x 5


class C:
    def __init__(s): s.g = {}
    def p(s, x, y, c): s.g[(x, y)] = c
    def r(s, x, y, w, h, c):
        for yy in range(y, y + h):
            for xx in range(x, x + w): s.g[(xx, yy)] = c
    def art(s, x, y, rows, key=None):
        for j, row in enumerate(rows):
            for i, ch in enumerate(row):
                if ch != '.': s.g[(x + i, y + j)] = key[int(ch) - 1] if key and ch in '123' else ch
    def out(s):
        xs = [x for x, _ in s.g]; ys = [y for _, y in s.g]; x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
        return dict(ox=x0, oy=y0, rows=[''.join(s.g.get((x, y), '.') for x in range(x0, x1 + 1)) for y in range(y0, y1 + 1)])


def posts(c, top):
    for x in (0, 30): c.r(x, top, 2, 16 - top, 'd'); c.r(x, top, 1, 16 - top, 'b')
    for x in (-1, 29): c.r(x, 15, 4, 1, 'e')


def lamp(c, top):
    c.r(27, top, 1, -9 - top, 'g'); c.r(26, -9, 3, 1, 'G'); c.r(25, -8, 5, 1, 'g')
    c.r(25, -7, 5, 4, 'i'); c.r(26, -7, 3, 4, 'l'); c.r(27, -6, 1, 2, 'o'); c.r(25, -3, 5, 1, 'g')


def velvet_counter(c, cloth=('v', 'p', 'P', 'Q'), trim=True):
    """a counter under a cloth: lit top face y 2..6, then the drop in soft folds with a gold fringe"""
    v, p, P, Q = cloth
    c.r(-1, 1, 34, 6, v); c.r(0, 2, 32, 4, P); c.r(0, 2, 32, 1, Q); c.r(0, 5, 32, 1, p)
    for x in range(-1, 33):
        f = (x + 1) % 7
        c.r(x, 6, 1, 6, Q if f == 1 and x < 20 else P if f in (0, 1, 2) else p if f in (3, 4, 5) else v)
    c.r(-1, 6, 34, 1, v)
    if trim:
        for x in range(-1, 33): c.p(x, 11, 'G' if x < 22 else 'g'); c.p(x, 12, 'g' if x % 2 else v)
    c.r(0, 13, 32, 2, 'h')


def canopy(c, top, eave, inset, colour):
    """the sloped cloth: `colour(x01, row)` gives light/mid/dark; narrower at the back edge"""
    for y in range(top, eave + 1):
        t = (y - top) / (eave - top); i = round(inset * (1 - t))
        a, b = -2 + i, 33 - i
        for x in range(a, b + 1): c.p(x, y, colour((x - a) / (b - a + 1), y - top, t))
        yield y, a, b


WARES = [(1, 'r', CUT), (7, 'e', CUT), (13, 's', CUT), (19, 't', CUT), (25, 'm', SMALL), (29, 'r', SMALL)]


def take_A():
    """A: today's striped awning, done properly: a sloped canvas with a scalloped edge, a back cloth, plum velvet.
    The owner's pick (Dec 20 19:54), with C's crystals: this is the one in the game."""
    c = C(); posts(c, -10)
    c.r(2, -10, 28, 12, 'h'); c.r(2, -4, 28, 5, 'H')
    # the wares climb in steps (owner: "a step up in the crystals on the display of A", C's big cluster): two standing
    # crystal clusters on a raised step at the back, tall amethyst then a smaller sea-blue one, the cut stones in front
    c.r(2, -1, 22, 1, 'L'); c.r(2, 0, 22, 2, 'b'); c.r(2, 1, 22, 1, 'd')
    c.art(3, -9, ['....O......', '...wON.....', '.O.ONn..O..', '.ONONnONn..', '.ONONnONnO.', 'kONONnONnNk', 'jKNNnkNnkNk', '.jKkKkkKkk.'])
    c.art(15, -7, ['...9....', '..w98.9.', '.9.98.98', '.989879k', 'j8K87k8k', '.jKkKkk.'])
    def stripe(u, r, t):
        k = int(u * 8) % 2
        band = 0 if t < .3 else 1 if t < .75 else 2
        return ('DCc' if k == 0 else 'UTt')[band]
    for y, a, b in canopy(c, -26, -14, 5, stripe):
        c.p(a, y, 'x' if y > -26 else 'z'); c.p(b, y, 'x')
    c.r(3, -27, 26, 1, 'z'); c.r(4, -27, 14, 1, 'c')
    for n in range(9):                                      # scallops, each its own stripe colour, 4 px wide
        x = -2 + n * 4; k = n % 2; m, dk, ed = ('C', 'c', 'z') if k == 0 else ('T', 't', 'x')
        c.r(x, -13, 4, 2, m); c.r(x, -13, 4, 1, dk); c.r(x, -11, 4, 1, dk); c.r(x + 1, -10, 2, 1, ed); c.p(x, -11, ed); c.p(x + 3, -11, ed)
    lamp(c, -10); velvet_counter(c)
    # the cut stones lie straight on the velvet, one row, each with its own soft shadow
    for x, k, a in WARES: c.r(x + 1, 5 if a is CUT else 4, len(a[0]) - 1, 1, 'v'); c.art(x, 1, a, GEMS[k])
    return c.out()


def take_B():
    """B: a little timber shop: shingle roof like the stable, a cut-gem sign, a cabinet of drawers behind, a glass case"""
    c = C(); posts(c, -12)
    c.r(2, -12, 28, 14, 'd')                                # plank back with the drawers
    c.r(2, -12, 28, 3, 'h')
    for j in range(2):
        for i in range(5):
            x = 3 + i * 4 + i; y = -8 + j * 4
            c.r(x, y, 4, 3, 'b'); c.r(x, y, 4, 1, 'B'); c.p(x + 1, y + 1, 'G')
    cuts = [{0, 5, 11, 15, 22, 27, 31}, {3, 8, 14, 19, 24, 30}, {0, 6, 10, 17, 21, 28, 32}, {4, 9, 13, 20, 25, 29}]
    for y in range(-28, -13):
        t = (y + 28) / 14; i = round(5 * (1 - t)); a, b = -2 + i, 33 - i; row = (y + 28) // 4; ry = (y + 28) % 4
        for x in range(a, b + 1):
            col = 'S' if ry == 0 else 's' if row < 2 else 'r'
            if ry == 3: col = 'q' if (x * 5 + row) % 3 == 0 else 'r'
            if (x + 1) in cuts[row] and ry < 3: col = 'q'
            c.p(x, y, col)
        c.p(a, y, 'S'); c.p(b, y, 'q')
    c.r(2, -30, 28, 1, 'L'); c.r(2, -29, 28, 1, 'd'); c.r(-2, -14, 36, 1, 'q'); c.r(-2, -13, 36, 1, 'e')
    for x, y in ((25, -17), (28, -16), (22, -15), (29, -19), (30, -15)): c.p(x, y, 'M'); c.p(x + 1, y, 'm')
    # the sign: a board on the roof's front with one big cut stone
    c.r(10, -25, 12, 10, 'e'); c.r(11, -24, 10, 8, 'd'); c.r(11, -24, 10, 1, 'B'); c.r(11, -24, 1, 8, 'b')
    c.art(12, -23, BIG, GEMS['s'])
    lamp(c, -12)
    # counter: plank top, panelled front
    c.r(-1, 1, 34, 14, 'e'); c.r(0, 2, 32, 4, 'B'); c.r(0, 2, 32, 1, 'L'); c.r(0, 5, 32, 1, 'b')
    c.r(0, 7, 32, 7, 'd')
    for x in (1, 12, 23): c.r(x, 8, 8, 5, 'b'); c.r(x, 8, 8, 1, 'B'); c.r(x + 7, 9, 1, 4, 'e')
    # glass case: brass frame, velvet floor, three stones; a brass balance on the right
    c.r(1, -2, 20, 6, 'g'); c.r(2, -1, 18, 4, 'v'); c.r(1, -2, 20, 1, 'G'); c.r(1, -2, 6, 1, 'Y')
    for x, k in ((2, 'r'), (8, 'e'), (14, 't')): c.art(x, -1, CUT, GEMS[k])
    c.r(26, -1, 1, 5, 'G'); c.r(23, -1, 7, 1, 'G'); c.p(26, -2, 'Y'); c.r(22, 2, 3, 1, 'Y'); c.r(28, 2, 3, 1, 'Y'); c.p(23, 1, 'g'); c.p(29, 1, 'g'); c.r(25, 4, 3, 1, 'g')
    return c.out()


def take_C():
    """C: a velvet tent: plum canopy with gold trim, curtains tied back at the posts, a split geode as the hero"""
    c = C(); posts(c, -10)
    c.r(2, -10, 28, 12, 'v'); c.r(5, -9, 20, 10, 'h')
    def cloth(u, r, t):
        f = int(u * 14) % 3
        return ('Q' if f == 0 and u < .7 else 'P' if f < 2 else 'p') if t < .8 else ('P' if f < 2 else 'p')
    for y, a, b in canopy(c, -28, -14, 6, cloth): c.p(a, y, 'p'); c.p(b, y, 'v')
    c.r(4, -29, 24, 1, 'v'); c.r(5, -30, 22, 1, 'G'); c.r(5, -30, 9, 1, 'Y'); c.r(5, -29, 22, 1, 'g')
    c.r(-2, -14, 36, 1, 'G'); c.r(-2, -14, 12, 1, 'Y')
    for n in range(6):                                      # pointed swags with a gold drop
        x = -2 + n * 6
        c.r(x, -13, 6, 1, 'P'); c.r(x + 1, -12, 4, 1, 'p'); c.r(x + 2, -11, 2, 1, 'v'); c.p(x + 2, -10, 'Y'); c.p(x + 3, -10, 'g')
    for y in range(-11, 2):                                 # tied curtains: full at the top, pulled in at the tie
        w = 5 if y < -8 else 4 if y < -6 else 3 if y < -3 else 2 if y < -1 else 3
        for i in range(w):
            c.p(i, y, 'Q' if i == 0 else 'P' if i % 2 else 'p'); 
        if y < -9 or y > -3:
            for i in range(w): c.p(31 - i, y, 'p' if i % 2 else 'v')
    c.r(0, -2, 3, 1, 'Y'); c.r(29, -2, 3, 1, 'G')
    lamp(c, -9); velvet_counter(c, ('x', 't', 'T', 'U'))
    # the hero: a standing amethyst cluster on its lump of rock (a round split geode read as the wizard's orb)
    c.art(3, -7, ['....O......', '...wON.....', '.O.ONn..O..', '.ONONnONn..', '.ONONnONnO.', 'kONONnONnNk', 'jKNNnkNnkNk', '.jKkKkkKkk.', '..kkkkkkk..'])
    c.r(5, 2, 8, 1, 'x')
    for x, k in ((15, 'r'), (20, 'e')): c.art(x, 0, CUT, GEMS[k])
    c.r(15, 4, 10, 1, 'x'); c.art(26, 1, SMALL, GEMS['t']); c.art(29, 2, SMALL, GEMS['s'])
    return c.out()


# Live bits, drawn after the light (js/world.js): the lamp's flame flickering in its glass, and a sparkle that now and then
# opens and closes on one of the stones (dot, small star, big star; 5 x 5 round the spot).
LAMP = {'x': 27, 'y': -3, 'f': [['lol', 'ooo', 'lol', 'rlr'], ['ooo', 'lol', 'lol', 'rlr'], ['lll', 'lol', 'ooo', 'rlr'], ['lol', 'lol', 'ooo', 'lrl'], ['rlr', 'lol', 'lol', 'lll']]}
STAR = [['.....', '.....', '..w..', '.....', '.....'], ['.....', '..o..', '.owo.', '..o..', '.....'], ['..o..', '..w..', 'owwwo', '..w..', '..o..']]


def main():
    here = os.path.dirname(os.path.abspath(__file__)); root = os.path.dirname(os.path.dirname(here))
    out = {'pal': PAL, **take_A(), 'lamp': LAMP, 'star': STAR,
           'glints': [[x + 1, 2] for x, _, _ in WARES] + [[7, -8], [18, -6]]}
    open(os.path.join(root, 'js/data/gemstall2.js'), 'w').write(
        "// STALL1 gem cutter's stall (Art 1, Dec 20; take A with C's crystals), made by tools/gemstall2/draw.py (do not hand-edit).\n"
        '// rows = the stall; lamp = its flame, 4-high pictures; star = the sparkle; glints = where a stone can sparkle.\n'
        'const GEMSTALL2=' + json.dumps(out, separators=(',', ':')) + ';\n')


if __name__ == '__main__': main()
