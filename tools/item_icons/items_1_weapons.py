"""Item pictures, round 2, set 1: one picture per weapon item (IC1 round 2, Dec 13).
How they're drawn: each weapon TYPE has a drawing per LOOK TIER (the item's own `look`, 1..4), whose steps echo the
game's WEAPON_LOOKS: look 1 plain wood and dull iron, look 2 adds a brass band or guard (or bone, where the game uses
bone), look 3 a gold fitting and a gem, look 4 a bigger head, wider guard and a gem set in gold.
Drawings use mid-tone letters (metal i, trim g, wood y, gem p, leather l, bone b, cloth c, leaf m, rust r);
shade() lights the top/left edge of each part and darkens its bottom/right edge (light from the top-left), and
outline() adds the black edge. Colours come per item from WEAPON_PAL: the look tier's metal (l/i/I), trim (y/Y) and
gem (g), and for boss weapons (WEAPON_MAKER) the maker's colours: Skeleton King = bone trim and grip, violet gem;
Malrec = dark iron, ember-orange trim, gold-yellow gem, black wood. So two items of one type and tier differ only by
colour; tiers differ in shape. Long weapons lie on the diagonal (grip bottom-left, tip top-right).
Scepter (owner, Dec 13: round 1 read like a gold trident): a short rod with a round head (flanged knob, gem orb,
gold cage, ornate crowned orb), never prongs."""

# ---------- colour helpers ----------
def _rgb(h): return [int(h[i:i + 2], 16) for i in (1, 3, 5)]
def _hex(c): return '#' + ''.join('%02x' % max(0, min(255, int(round(v)))) for v in c)
def _mix(a, b, t): return _hex([x + (y - x) * t for x, y in zip(_rgb(a), _rgb(b))])
def _lt(h, t=0.35): return _mix(h, '#ffffff', t)
def _dk(h, t=0.35): return _mix(h, '#000000', t)

# Gem colour for look 2 (the game uses the class colour from look 2; one per type here, from its first class).
TYPE_GEM2 = {'staff': '#7dbbff', 'scepter': '#ff9a4a', 'crook': '#7dffa6', 'spear': '#7de0d0', 'sword': '#ffd27a',
             'mace': '#fff0b0', 'rapier': '#ff7dc8', 'dagger': '#9aff7d', 'bow': '#7dffa6', 'wraps': '#ffd27a'}
# A few named-for-their-look rares get their own gem colour (inspired by the name; the game draws them like any look 3).
ITEM_GEM = {'emberscep': '#ff8a3a', 'lowmoon': '#d8e4ff', 'mosscrook': '#7dffa6', 'waxscep': '#f4e4b0'}

def palette(key, it, G):
    P = G['WEAPON_PAL']; look = str(it.get('look', 1)); mk = G['WEAPON_MAKER'].get(key)
    c = dict(P['base']); c.update(P['look'][look])
    if int(look) >= 2: c['g'] = ITEM_GEM.get(key, c['g'] if int(look) >= 3 else TYPE_GEM2.get(it['wt'], c['g']))
    if mk: c.update(P['named'][mk])
    p = {
        'W': _lt(c['l'], 0.55), 'I': c['l'], 'i': c['i'], 'j': c['I'],        # metal: shine, light, mid, dark
        'G': _lt(c['y'], 0.3), 'g': c['y'], 'o': c['Y'],                     # trim / fittings
        'Y': _lt(c['o'], 0.3), 'y': c['o'], 'u': c['O'],                     # wood grip / shaft
        'P': _lt(c['g'], 0.45), 'p': c['g'], 'h': _dk(c['g'], 0.45),          # gem
        'R': '#b06a3e', 'r': '#8a4a2a', 'q': '#5a2e1a',                      # rust
    }
    if mk == 'mal': p.update({'Y': '#6a5a5e', 'y': '#4a3a3e', 'u': '#2a1e22'})   # soot-black wood, lifted to read
    if it['wt'] == 'bow': p.update({'C': '#d8d0bc', 'c': '#d8d0bc', 'x': '#8a8070'})   # bow string (game's s)
    if mk == 'sk' and it['wt'] == 'wraps':                                   # bone and grave-violet
        p.update({'C': '#e4dccb', 'c': '#b9b0a0', 'x': '#857c6e', 'L': '#a89c84', 'l': '#6e6458', 'd': '#3e3830'})
    if mk == 'mal' and it['wt'] == 'wraps':                                  # Malrec: soot black, ember glow
        p.update({'C': '#6a5a5e', 'c': '#4a3c40', 'x': '#2a2024', 'L': '#ff8a3a', 'l': '#c0502a', 'd': '#6a2414'})
    if look == '1' and not mk:          # plain: brighter blade, dark iron fittings so the guard shows (game: III)
        p.update({'W': _lt(c['l'], 0.45), 'I': _lt(c['l'], 0.15), 'i': c['l'], 'j': c['i'],
                  'G': c['i'], 'g': c['I'], 'o': '#2e2c36'})
    return p

# ---------- drawing helpers ----------
SH = {'i': ('I', 'j'), 'y': ('Y', 'u'), 'l': ('L', 'd'), 'c': ('C', 'x'), 'g': ('G', 'o'), 'b': ('B', 'n'),
      'r': ('R', 'q'), 'm': ('M', 'v'), 'p': ('P', 'h')}
FAM = {}
for _k, (_a, _b) in SH.items():
    for _ch in (_k, _a, _b): FAM[_ch] = _k
FAM['W'] = 'i'
SAME = {'r': 'i', 'i': 'i'}   # rust specks sit in the blade: count as blade for lighting

def shade(g):
    out = [list(r) for r in g]
    def fam(y, x):
        if not (0 <= y < 16 and 0 <= x < 16): return '.'
        f = FAM.get(g[y][x], g[y][x]); return SAME.get(f, f)
    for y in range(16):
        for x in range(16):
            c = g[y][x]
            if c not in SH: continue
            f = SAME.get(FAM[c], FAM[c])
            if fam(y - 1, x) != f or fam(y, x - 1) != f: out[y][x] = SH[c][0]
            elif fam(y + 1, x) != f or fam(y, x + 1) != f: out[y][x] = SH[c][1]
    return [''.join(r) for r in out]

def outline(g):
    out = [list(r) for r in g]
    for y in range(16):
        for x in range(16):
            if g[y][x] != '.': continue
            for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                yy, xx = y + dy, x + dx
                if 0 <= yy < 16 and 0 <= xx < 16 and g[yy][xx] != '.': out[y][x] = 'k'; break
    return [''.join(r) for r in out]

class C:
    """A 16x16 canvas. Fills stay inside 2..13 so the outline (1 and 14) leaves the 1-px empty margin."""
    def __init__(s): s.g = [['.'] * 16 for _ in range(16)]; s.fix = {}
    def px(s, x, y, ch, fixed=False):
        if 2 <= x <= 13 and 2 <= y <= 13:
            s.g[y][x] = ch
            if fixed: s.fix[(x, y)] = ch
            else: s.fix.pop((x, y), None)
    def rows(s, x0, y0, rows, fixed=False):
        for dy, r in enumerate(rows):
            for dx, ch in enumerate(r):
                if ch != '.': s.px(x0 + dx, y0 + dy, ch, fixed)
    def band(s, y0, y1, pat, off=0):
        """Diagonal band: row y gets pat starting at x = 14 - y + off (the long-weapon diagonal)."""
        for y in range(y0, y1 + 1):
            for i, ch in enumerate(pat):
                if ch != '.': s.px(14 - y + off + i, y, ch)
    def cross(s, cx, cy, n0, n1, ch, fixed=False):
        """Line at right angles to the weapon (down-right), through cx, cy, steps n0..n1."""
        for n in range(n0, n1 + 1): s.px(cx + n, cy + n, ch, fixed)
    def done(s):
        g = shade(s.g)
        g = [list(r) for r in g]
        for (x, y), ch in s.fix.items(): g[y][x] = ch
        return outline([''.join(r) for r in g])

def shaft(c, k0, k1):
    """3-wide wooden shaft on the main diagonal x+y=15, from k0 (bottom-left) to k1 (top-right) along it."""
    for s_ in (14, 15, 16):
        for k in range(k0, k1 + 1):
            if (s_ + k) % 2 == 0: c.px((s_ + k) // 2, (s_ - k) // 2, 'y')


# ---------- bladed weapons share one hilt: blade axis on x+y=14, guard across it at (5,9), grip down to the corner ----
def blade(c, w, ytip, ybase=9):
    """Blade pointing up-right. w=1 needle, 2 thin, 3 broad; the tip tapers to one pixel."""
    ss = {1: (14,), 2: (14, 15), 3: (13, 14, 15)}[w]
    c.px(14 - ytip, ytip, 'i')
    for y in range(ytip + 1, ybase + 1):
        for s_ in (ss if y > ytip + 1 else [x for x in ss if x >= 14]): c.px(s_ - y, y, 'i')

def guard(c, n0, n1, mid=False, ch='g', cx=5, cy=9):
    """Crossguard at right angles to the blade, a 2-pixel staircase; mid (look 3+) curls both ends toward the blade
    (a swept guard, like the game's wide yYgYy)."""
    for n in range(n0, n1 + 1):                    # two pixels wide: a one-pixel diagonal breaks into dots
        c.px(cx + n, cy + n, ch)
        if n < n1 or mid: c.px(cx + 1 + n, cy + n, ch)
    if mid: c.px(cx + n0 - 1 + 1, cy + n0 - 1, ch); c.px(cx + n1 + 1, cy + n1 + 1, ch)

def hilt(c, pommel='small', gem=False):
    for x, y in ((4, 10), (3, 11), (4, 11), (3, 12)): c.px(x, y, 'y')
    if pommel == 'small': c.px(2, 12, 'g'); c.px(2, 13, 'g')
    else: c.px(2, 12, 'g'); c.px(2, 13, 'g'); c.px(3, 13, 'g'); c.px(3, 12, 'g')
    if gem: c.px(2, 13, 'p', True)

# ---------- sword: 1 thin rusty blade, dark iron bar / 2 broad blade, brass guard / 3 fuller, wide gold guard, pommel /
# ---------- 4 longest blade, gem in guard and pommel ----------
def sword(t):
    c = C()
    if t == 1:
        blade(c, 2, 3)
        for x, y in ((9, 5), (8, 7), (6, 8)): c.px(x, y, 'r')
        hilt(c); guard(c, -2, 2)
    else:
        blade(c, 3, 3 if t < 4 else 2)
        if t >= 3:
            for y in range(4, 9): c.px(14 - y, y, 'j', True)        # fuller down the middle
        hilt(c, 'small' if t == 2 else 'big', gem=(t == 4))
        guard(c, -2, 2, mid=(t >= 3))
        if t == 4: c.px(5, 9, 'p', True); c.px(6, 9, 'p', True)
    return c.done()

# ---------- dagger: short blade on the same hilt; 1 chipped + rust / 2 bone guard and pommel / 3 wavy kris, gold guard /
# ---------- 4 long ritual knife, fuller, gem guard ----------
def dagger(t):
    c = C()
    if t == 1:
        blade(c, 2, 5); c.px(8, 7, 'r'); c.px(7, 7, '.'); hilt(c); guard(c, -1, 1)
    elif t == 2:
        blade(c, 3, 5); hilt(c); guard(c, -1, 1, ch='b'); c.px(2, 12, 'b'); c.px(2, 13, 'b')
    elif t == 3:
        blade(c, 3, 4); c.px(8, 6, '.'); c.px(6, 8, '.'); c.px(10, 6, 'i'); c.px(8, 8, 'i')   # wavy edges
        hilt(c); guard(c, -2, 1)
    else:
        blade(c, 3, 3)
        for y in range(5, 9): c.px(14 - y, y, 'j', True)
        hilt(c, 'big', gem=True); guard(c, -1, 1, mid=True); c.px(5, 9, 'p', True); c.px(6, 9, 'p', True)
    return c.done()

# ---------- rapier: one-pixel needle to the corner; guard: plain bar / brass cross + knuckle bow / gold swept cup /
# ---------- bigger cup, gem ----------
def rapier(t):
    c = C()
    for y in range(2, 10): c.px(14 - y, y, 'W' if y % 2 == 0 else 'I', True)
    c.px(12, 2, '.'); c.fix.pop((12, 2), None)
    if t == 1:
        hilt(c); guard(c, -1, 1)
    else:
        hilt(c, 'small' if t < 4 else 'big', gem=(t == 4))
        guard(c, -2, 2 if t == 4 else 1, mid=(t >= 3))                      # 3+: the cup over the hand
        for x, y in ((7, 12), (6, 13), (5, 13), (4, 13)): c.px(x, y, 'g')     # knuckle bow round the hand
        if t == 4: c.px(5, 9, 'p', True); c.px(6, 9, 'p', True)
    return c.done()

# ---------- mace: haft, head grows: plain iron ball / ball with knobs, brass collar / flanged / bigger flanged, gem, spike ----
def mace(t):
    c = C()
    shaft(c, -9, -1)
    c.rows(3, 11, ['ll', 'll'])                                   # leather grip wrap at the base
    if t == 1: c.rows(8, 3, ['..i..', '.iii.', 'iiiii', '.iii.', '..i..']); c.px(8, 7, 'i')   # knobbed iron head
    elif t == 2:                                                                  # bigger knobbed head, brass core
        c.rows(7, 2, ['...i...', '..iii..', '.iiiii.', 'iiigiii', '.iiiii.', '..iii..', '...i...'])
        c.px(10, 5, 'g', True); c.px(8, 8, 'g'); c.px(7, 8, 'g')
    else:
        head = ['..W.I...', '.WWkIi..', 'WWIkiij.', '.IkIkij.', '..Iiij..', '...ij...']
        if t == 4: head = ['....W...', '..W.I.I.', '.WWkIkij', 'WWIkpkij', '.IkIkij.', '..Iiij..', '...ij...']
        c.rows(6, 3 if t == 3 else 2, head, True); c.px(7, 8, 'g'); c.px(8, 8, 'g')
        if t == 4: c.px(6, 9, 'g'); c.px(7, 9, 'g'); c.px(10, 5, 'P', True)
    return c.done()

# ---------- spear: corner to corner; head: two-prong fishing fork / bone point / long iron leaf + gold collar /
# ---------- long leaf with lugs and a gem ----------
def spear(t):
    c = C()
    shaft(c, -11, -1 if t == 1 else 1)
    if t == 1:
        guard(c, -1, 1, ch='i', cx=8, cy=7)                             # crossbar, then two prongs
        for n in range(1, 5): c.px(7 + n, 6 - n, 'i'); c.px(9 + n, 8 - n, 'i')
        c.px(6, 9, 'l'); c.px(5, 10, 'l')
    elif t == 2:
        c.rows(9, 2, ['....b', '..bbb', '.bbb.', 'bbbb.', '.bb..']); c.px(7, 8, 'l'); c.px(6, 9, 'l')
    else:
        c.rows(7, 2, ['.....i', '...iii', '..iiii', '.iiii.', 'iiii..', '.ii...'])
        c.px(7, 8, 'g'); c.px(6, 8, 'g'); c.px(7, 9, 'g')
        if t == 4: c.px(5, 7, 'g'); c.px(8, 10, 'g'); c.px(6, 8, 'p', True); c.px(7, 8, 'p', True)
    return c.done()

# ---------- staff: long shaft; head: knob / knot holding a small gem / iron cup holding a gem / gold claw round a big gem ----
def staff(t):
    c = C()
    if t == 1:
        shaft(c, -11, 5); c.px(6, 8, 'y'); c.rows(10, 2, ['.y..', 'yyyy', 'yyyy', 'yyy.', 'yy..'])
    elif t == 2:
        shaft(c, -11, 3); c.rows(10, 2, ['.y..', 'yyyy', 'yppy', 'ypp.', 'yy..']); c.px(8, 8, 'g'); c.px(7, 8, 'g')
    else:
        shaft(c, -11, 3)
        if t == 3: c.rows(8, 2, ['..pp.', '.pppp', 'ipppi', '.iii.', '..i..', '.....'])
        else: c.rows(8, 2, ['g....g', '.gppg.', 'gpppp.', '.pppg.', 'g.ggg.', '..gg..'])
        c.px(7, 8, 'g'); c.px(6, 8, 'g'); c.px(3, 12, 'g'); c.px(2, 12, 'g')
        if t == 4: c.px(5, 10, 'g'); c.px(4, 10, 'g')
    return c.done()

# ---------- crook: shaft with a curled hook; leaf at look 2, gem in the curl at 3, bigger hook and gold bands at 4 ----
def crook(t):
    c = C()
    shaft(c, -11, -1)
    if t < 4:
        c.rows(7, 2, ['..yyyy.', '.yyyyyy', '.yy..yy', 'yy...yy', 'yy..yy.', 'y......'])
        if t >= 2: c.rows(9, 2, ['mm']); c.px(7, 7, 'm')
        if t >= 3: c.rows(10, 4, ['pp']); c.px(4, 11, 'g'); c.px(3, 11, 'g')
    else:
        c.rows(6, 2, ['..yyyyy.', '.yyyyyyy', 'yyy...yy', 'yy..pp.y', 'yy..ppyy', 'yy....y.', 'y.......'])
        c.rows(9, 2, ['mm']); c.px(6, 8, 'm'); c.px(5, 8, 'm'); c.px(13, 4, 'm')
        c.px(4, 11, 'g'); c.px(3, 11, 'g'); c.px(6, 9, 'g'); c.px(5, 9, 'g')
    return c.done()

# ---------- scepter (redo): short rod, round head; never prongs ----------
def scepter(t):
    c = C()
    for s_ in (14, 15, 16):                                  # short rod: from (3,12) to (7,8)
        for k in range(-9, -2 if t == 4 else 0):
            if (s_ + k) % 2 == 0: c.px((s_ + k) // 2, (s_ - k) // 2, 'y')
    c.rows(2, 11, ['gg', 'gg'] if t >= 3 else ['ii', 'ii'])                     # end cap
    if t == 1:                                                                   # small iron orb with a finial
        c.rows(8, 3, ['.ii.', 'iiii', 'iiii', '.ii.']); c.px(11, 2, 'i'); c.px(8, 7, 'i')
    elif t == 2:                                                                 # iron orb with a gem, collar
        c.rows(8, 2, ['.iii.', 'iiiii', 'iippi', 'iippi', '.iii.']); c.px(7, 8, 'g'); c.px(8, 7, 'g')
    elif t == 3:                                                                 # gold cage round a gem orb
        c.rows(8, 2, ['.ggg.', 'gpgpg', 'gpppg', 'gpgpg', '.ggg.']); c.px(7, 8, 'g'); c.px(8, 7, 'g')
    else:                                                                        # crowned ornate orb, flanges
        c.rows(7, 2, ['...g...', '..ggg..', '.gpppg.', 'gpppppg', 'ggpppgg', '.gpppg.', '..ggg..'])
        c.px(7, 9, 'g'); c.px(8, 9, 'g'); c.px(6, 9, 'g')
    return c.done()


# ---------- bow: wooden arc and string; tips: plain / dark horn tips / gold tips and grip / curled recurve, gem grip ----
def bow(t, frayed=False):
    c = C()
    c.rows(2, 2, [
        '.......yyyy.',
        '.....yyyy...',
        '....yyy.....',
        '...yy.......',
        '..yy........',
        '..ll........',
        '.yy.........',
        '.yy.........',
        '.y..........',
        'yy..........',
        'yy..........',
    ])
    for i in range(10): c.px(12 - i, 3 + i, 'c', True)                           # string, tip to tip
    if frayed:
        for (x, y) in ((8, 7), (7, 8), (6, 9)): c.px(x, y, '.')
        c.px(7, 9, 'c', True); c.px(9, 7, 'x', True)
    if t == 2: c.px(12, 2, 'D', True); c.px(11, 2, 'D', True); c.px(2, 12, 'D', True); c.px(3, 12, 'D', True)
    if t >= 3:
        c.rows(11, 2, ['.g'], True); c.px(12, 2, 'g', True); c.px(2, 12, 'g', True); c.px(2, 13, 'g', True)
        c.rows(4, 7, ['gg'])
    if t == 4:                                                                   # recurve: tips curl outward
        for x, y in ((12, 2), (13, 2), (13, 3), (2, 12), (2, 13), (3, 13)): c.px(x, y, 'g', True)
        c.px(4, 7, 'p', True); c.px(4, 8, 'p', True)
    return c.done()

# ---------- fist wraps: cloth fist + wrist band; iron knuckle bar at 2; studs and gold band at 3; at 4 plates + gem ----
def wraps(t):
    c = C()
    c.rows(2, 2, [
        '..cc.cc.cc..',
        '.cccccccccc.',
        '.cccccccccc.',
        '.cccccccccc.',
        '.cccccccccc.',
        'cccccccccc..',
        'cccccccccc..',
        'llllllllll..',
        'llllllllll..',
        '.ccccccc.c..',
        '..ccccc..c..',
        '...ccc...c..',
    ])
    for x in (4, 7, 10): c.px(x, 4, 'x', True); c.px(x, 5, 'x', True)             # finger gaps
    if t >= 2: c.rows(3, 4, ['.iiiiiiiiii', '.iiiiiiiiii'])                        # iron knuckle bar
    if t >= 3: c.rows(2, 9, ['gggggggggg', 'gggggggggg']); [c.px(x, 4, 'W', True) for x in (4, 7, 10)]
    if t == 4: c.px(6, 9, 'p'); c.px(7, 9, 'p'); c.px(6, 10, 'p'); c.px(7, 10, 'p'); c.rows(4, 6, ['iiiiiiii'])
    return c.done()

DRAW = {'sword': sword, 'dagger': dagger, 'rapier': rapier, 'mace': mace, 'spear': spear, 'staff': staff,
        'crook': crook, 'scepter': scepter, 'bow': bow, 'wraps': wraps}

def item_icons(G):
    out = {}
    for k, it in G['ITEMS'].items():
        if it.get('retired') or it.get('slot') != 'weapon' or it.get('wt') not in DRAW: continue
        t = max(1, min(4, int(it.get('look', 1))))
        rows = bow(t, frayed=(k == 'frayedbow')) if it['wt'] == 'bow' else DRAW[it['wt']](t)
        out[k] = (rows, palette(k, it, G))
    return out
