"""Item pictures, set 1: the ten plain Zone-1 weapon types (IC1 draft, Dec 13).
How they're drawn: each icon is painted as fill colours on a 16x16 grid, then a 1-px black outline is added
round every filled shape (4-way, so diagonals close). Long weapons lie on the diagonal x+y=15 (grip bottom-left,
tip top-right); 'k' (distance along the weapon) runs from -11 (bottom-left) to +11 (top-right), 's' (= x+y) is
across it: smaller s = upper-left edge (lit), bigger s = lower-right edge (shade). Sword/dagger/rapier differ by
blade length and width; rapier gets a swept brass guard."""

def _new():
    return [['.'] * 16 for _ in range(16)]

def _px(g, x, y, ch):
    if 1 <= x <= 14 and 1 <= y <= 14: g[y][x] = ch

def _d(g, s, k0, k1, ch):
    """Paint the cells of diagonal x+y=s whose x-y is between k0 and k1."""
    for k in range(k0, k1 + 1):
        if (s + k) % 2 == 0: _px(g, (s + k) // 2, (s - k) // 2, ch)

def _p(g, x0, y0, rows):
    """Paste hand-drawn rows (fill letters, '.' = skip) with top-left at x0, y0."""
    for dy, r in enumerate(rows):
        for dx, ch in enumerate(r):
            if ch != '.': _px(g, x0 + dx, y0 + dy, ch)

def _done(g):
    """Add the black outline round every filled pixel, return 16 strings."""
    out = [r[:] for r in g]
    for y in range(16):
        for x in range(16):
            if g[y][x] != '.': continue
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                xx, yy = x + dx, y + dy
                if 0 <= xx < 16 and 0 <= yy < 16 and g[yy][xx] not in '.k':
                    out[y][x] = 'k'; break
    return [''.join(r) for r in out]

# ---------- sword: 3-wide steel blade, gold crossguard, wood grip, gold pommel ----------
def sword():
    g = _new()
    _p(g, 0, 0, [
        '................',
        '................',
        '............WI..',
        '...........WIi..',
        '..........WIi...',
        '.........WIi....',
        '........WIi.....',
        '...G...WIi......',
        '....G.WIi.......',
        '.....gIi........',
        '....yugo........',
        '...yu..o........',
        '..Gu............',
        '..go............',
    ])
    return _done(g)

# ---------- dagger: short leaf-wide blade, small guard, short grip; sits smaller in the slot ----------
def dagger():
    g = _new()
    _p(g, 0, 0, [
        '................',
        '................',
        '................',
        '................',
        '...........I....',
        '..........WIi...',
        '.........WIIi...',
        '........WIIi....',
        '....G..WIii.....',
        '.....GgIi.......',
        '.....yugo.......',
        '....yu..........',
        '...Gu...........',
        '...go...........',
    ])
    return _done(g)

# ---------- rapier: one-line needle blade to the corner, swept brass cup guard round the hand ----------
def rapier():
    g = _new()
    _p(g, 0, 0, [
        '................',
        '................',
        '.............I..',
        '............I...',
        '...........W....',
        '..........I.....',
        '.........W......',
        '....G...I.......',
        '.....GgI........',
        '.....ygg........',
        '....yu..g.......',
        '...yu...o.......',
        '..Gu..ooo.......',
        '..go............',
    ])
    return _done(g)

# ---------- mace: wood haft, iron flanged head top-right ----------
def mace():
    g = _new()
    _d(g, 15, -9, -1, 'y'); _d(g, 16, -8, -2, 'u'); _d(g, 14, -8, -8, 'y')
    _d(g, 15, -9, -7, 'l'); _d(g, 16, -8, -8, 'd')                     # leather grip wrap at the base
    _p(g, 6, 3, [
        '..W.I...',
        '.WWkIi..',
        'WWIkiij.',
        '.IkIkij.',
        '..Iiij..',
        '...ij...',
        '........',
    ])
    return _done(g)

# ---------- spear: long shaft corner to corner, leaf head, leather binding ----------
def spear():
    g = _new()
    _d(g, 15, -11, 1, 'y'); _d(g, 16, -10, 0, 'u'); _d(g, 14, -10, 0, 'Y')
    _p(g, 0, 0, [
        '................',
        '................',
        '............WI..',
        '..........WWIi..',
        '.........WWIij..',
        '.........WIijj..',
        '........lIij....',
        '.......lLd......',
    ])
    return _done(g)

# ---------- staff: long gnarled wood staff, knotted head ----------
def staff():
    g = _new()
    _d(g, 15, -11, 5, 'y'); _d(g, 16, -10, 4, 'u'); _d(g, 14, -10, 4, 'Y')
    _px(g, 6, 8, 'y'); _px(g, 7, 9, 'u')                                  # knot bump mid shaft
    _p(g, 10, 2, [
        '.Y..',
        'YYYy',
        'YYyu',
        'Yyyu',
        'yuu.',
    ])
    _px(g, 13, 2, 'y')                                                    # little twig at the crown
    return _done(g)

# ---------- crook: druid's shaft with a curled hook, moss on the bend ----------
def crook():
    g = _new()
    _d(g, 15, -11, -1, 'y'); _d(g, 16, -10, -2, 'u'); _d(g, 14, -10, -2, 'Y')
    _p(g, 7, 3, [
        '..YYYY.',
        '.YYyyyu',
        '.Yy..yu',
        'Yy...yu',
        'Yy..uu.',
        'yu.....',
    ])
    _px(g, 8, 3, 'M'); _px(g, 9, 2, 'M'); _px(g, 10, 2, 'm'); _px(g, 7, 7, 'm'); _px(g, 6, 7, 'M')
    return _done(g)

# ---------- scepter: short dark rod, ornate gold cup head with prongs ----------
def scepter():
    g = _new()
    _d(g, 15, -7, -1, 'y'); _d(g, 16, -6, -2, 'u'); _d(g, 14, -6, -6, 'y')
    _px(g, 4, 11, 'G'); _px(g, 5, 11, 'g'); _px(g, 4, 12, 'o'); _px(g, 5, 12, 'g')   # gold end cap
    _d(g, 14, 0, 0, 'G'); _d(g, 15, 1, 1, 'g'); _d(g, 16, 0, 0, 'o')                 # collar
    _p(g, 7, 2, [
        'G..G..G',
        'Gg.g.go',
        '.GgGgo.',
        '.GGggo.',
        '..Ggo..',
        '..go...',
    ])
    return _done(g)

# ---------- bow: wooden arc bulging upper-left, light string tip to tip, leather grip ----------
def bow():
    g = _new()
    _p(g, 0, 0, [
        '................',
        '................',
        '.........YYYYu..',
        '.......YYyyuuC..',
        '......Yyyu..C...',
        '.....Yyu...C....',
        '....LLu...C.....',
        '....Lld..C......',
        '...Yyu..C.......',
        '...Yy..C........',
        '...Yu.C.........',
        '..Yy.C..........',
        '..YuC...........',
        '..Yu............',
    ])
    return _done(g)

# ---------- fist wraps: a cloth-wrapped fist, leather wrist band, trailing strip ----------
def wraps():
    g = _new()
    _p(g, 0, 0, [
        '................',
        '................',
        '....CC.CC.CC....',
        '...CCcCCcCCcC...',
        '...CcxCcxCcxcx..',
        '...CCcCCcCCcCx..',
        '...CccxccxccCx..',
        '..CCCCCCCCcccx..',
        '..Ccccccccccx...',
        '..LLLLLLLLldC...',
        '..lllllllldCc...',
        '...CcCCcCCx.Cx..',
        '....CcCCcCx.cx..',
        '.....cxxcx...x..',
    ])
    return _done(g)

ICONS = {
    'sword': ('Sword', sword()),
    'dagger': ('Dagger', dagger()),
    'rapier': ('Rapier', rapier()),
    'mace': ('Mace', mace()),
    'spear': ('Spear', spear()),
    'staff': ('Staff', staff()),
    'crook': ('Crook', crook()),
    'scepter': ('Scepter', scepter()),
    'bow': ('Bow', bow()),
    'wraps': ('Fist wraps', wraps()),
}
