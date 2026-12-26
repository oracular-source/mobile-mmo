"""Round 2 item pictures (IC1, Dec 13): every live off hand, ring and necklace, one picture each.
How they're matched to the game: off hands use the colours of the class's in-game off-hand look (js/data/offhands.js;
white/green items = look 0, blue = look 1, as offLook() picks them): warrior/cleric wood #7a5230/#5e3d22, cleric blue =
steel buckler, ranger quiver brown with pale (white/green) or grey (blue) fletching, shaman bone knob (green) and carved
face block (blue), bard lute woods from OFFHAND_LUTE, rogue grey dagger (white) and bone-guard steel (blue). The caster
items (charm, lantern) are drawn as what they are, in caster colours (necro bone/violet, druid green, wizard orb blue).
Rings and necklaces (owner): plain for now, room to grow. White/green/blue = a plain band in the metal of its name, a
cord or chain with at most a tiny pendant; pinks = gold band with a SMALL stone in the boss's colour (Gnawbone red eye,
Bellringer orange eye), Greyfang's Tooth carries a small tooth instead.
Drawn as flat mid tones; shade()/outline() from icons_2_gear.py add top-left light, bottom-right dark and the black
outline. Each icon's pal re-colours a letter family (mid + light + dark) for that item."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from icons_2_gear import ic


def fam(letter, light, mid, dark):
    """Re-colour a shade family: e.g. fam('y', ...) sets Y (light), y (mid), u (dark)."""
    trio = {'i': 'Iij', 'y': 'Yyu', 'l': 'Lld', 'c': 'Ccx', 'g': 'Ggo', 'b': 'Bbn', 'r': 'Rrq', 'm': 'Mmv',
            'p': 'Pph', 'f': 'Ffw', 't': 'Ttz'}[letter]
    return {trio[0]: light, trio[1]: mid, trio[2]: dark}


# Material ramps (light, mid, dark) taken from the in-game off-hand looks.
WOOD0 = fam('y', '#9a6c40', '#7a5230', '#5e3d22')          # warrior / cleric look 0
BOSS0 = fam('i', '#5e565c', '#3a3236', '#221e22')          # warrior look 0 boss
STEEL1 = fam('i', '#c8ccd4', '#a8adb5', '#6a6e76')         # cleric look 1 face
RIM1 = fam('f', '#9aa0a8', '#7c828e', '#5a5e68')           # cleric look 1 rim
COPPER = fam('g', '#f0a878', '#b8683a', '#723a1e')
EMBER = fam('g', '#ffb060', '#c2541e', '#6a2410')
TWINE = fam('c', '#d8c8a0', '#a8946a', '#6e5e40')


def P(*d):
    o = {}
    for x in d: o.update(x)
    return o


ICONS = {}
def add(key, pal, rows): ICONS[key] = (ic(rows), pal)

# ======================= OFF HANDS =======================
# Bone Charm (white, casters): a carved bone charm on a twine loop.
add('charm', P(TWINE), [
 '................',
 '................',
 '......ccc.......',
 '.....c...c......',
 '....c.....c.....',
 '....c.....c.....',
 '.....c...c......',
 '......ccc.......',
 '.....bbbbb......',
 '....bbnbnbb.....',
 '....bbbbbbb.....',
 '....bbbnbbb.....',
 '.....bbbbb......',
 '......bbb.......',
])
# Gravebloom Charm (green, casters): the bone charm with a pale grave flower and leaf (necro violet, druid green).
add('gravecharm', P(TWINE, fam('p', '#e0c8ff', '#b48cff', '#6a4ab0'), fam('m', '#8ac850', '#4f8a3a', '#2e4a22')), [
 '................',
 '................',
 '......ccc.......',
 '.....c...c......',
 '....c.....c.....',
 '.....c...c......',
 '......ccc.......',
 '.....bbbbb......',
 '....bbbbbbb.....',
 '...bbbpppbbb....',
 '...bbppPppbb....',
 '...bbbpppbmm....',
 '....bbbbbmm.....',
 '.....bbbbb......',
])
# Lantern of the Lost (blue, casters): iron lantern with a pale blue ghost flame (wizard orb blues; ember letters
# E/e/a re-coloured because shade() would relight the glass letters).
add('lantern', P(fam('i', '#a8a6b4', '#6e6a7a', '#3a3644'), {'E': '#dff2ff', 'e': '#5a96cc', 'a': '#2e5488'}), [
 '................',
 '................',
 '.......ii.......',
 '......i..i......',
 '.......ii.......',
 '......iiii......',
 '.....iiiiii.....',
 '....iiiiiiii....',
 '....ijeeEeji....',
 '....ijeEEeji....',
 '....ijEEEaji....',
 '....ijeEEaji....',
 '....iiiiiiii....',
 '.....iiiiii.....',
])
# Dented Shield (white, warrior): the round plank shield (look 0) with a dent bitten out of its rim.
add('ishield', P(WOOD0, BOSS0), [
 '................',
 '................',
 '.....yyyyyy.....',
 '...yyuyyuyy.....',
 '..yyyuyyuy......',
 '..yyyuyyuyyy....',
 '..yyyuiiuyyyy...',
 '..yyyiiiiyyyy...',
 '..yyyiiiiyyyy...',
 '..yyyuiiuyyyy...',
 '..yyyuyyuyyyy...',
 '..yyyuyyuyyyy...',
 '...yyuyyuyyy....',
 '.....yyyyyy.....',
])
# Kite Shield (green, warrior): plank kite, dark boss (look 0 wood).
add('kite', P(WOOD0, BOSS0), [
 '................',
 '................',
 '...yyyyyyyyyy...',
 '...yyyuyyuyyy...',
 '...yyyuyyuyyy...',
 '...yyyuiiuyyy...',
 '...yyyiiiiyyy...',
 '...yyyuiiuyyy...',
 '....yyuyyuyy....',
 '....yyuyyuyy....',
 '.....yuyyuy.....',
 '......uyyu......',
 '.......yy.......',
 '................',
])
# Wardstone Shield (green, cleric): small wooden buckler (look 0) with a grey ward stone set in it.
add('wardstone', P(WOOD0, fam('f', '#c8cad0', '#8a8c94', '#55575e')), [
 '................',
 '................',
 '................',
 '......yyyy......',
 '....yyyyyyyy....',
 '...yyyyyyyyyy...',
 '...yyyyffyyyy...',
 '..yyyyfFFfyyyy..',
 '..yyyyfFffyyyy..',
 '...yyyyffyyyy...',
 '...yyyyyyyyyy...',
 '....yyyyyyyy....',
 '......yyyy......',
 '................',
])
# Sanctuary Ward (blue, cleric): steel buckler (look 1) with a small gold sun.
add('sanctward', P(STEEL1, RIM1), [
 '................',
 '................',
 '................',
 '......ffff......',
 '....ffiiiiff....',
 '...fiiiiiiiif...',
 '...fiiiggiiif...',
 '..fiiiggggiiif..',
 '..fiiggggggiif..',
 '...fiiggggiif...',
 '...fiiiggiiif...',
 '....ffiiiiff....',
 '......ffff......',
 '................',
])
# Tower of the Vigil (blue, paladin/shadow knight): tall steel-rimmed tower shield, cream face, a dark watch slit.
add('towervigil', P(fam('i', '#b8bec6', '#8a9098', '#52565e'), fam('f', '#d8dce2', '#9aa0a8', '#6a6e78'), fam('c', '#f0ead8', '#d8d0c0', '#a89c84')), [
 '................',
 '................',
 '...iiiiiiiiii...',
 '...icccifccci...',
 '...icccifccci...',
 '...icccifccci...',
 '...iffffffffi...',
 '...icccifccci...',
 '...icccifccci...',
 '...icccifccci...',
 '...icccifccci...',
 '....iccifcci....',
 '.....icifci.....',
 '......iiii......',
])
# Parrying Dagger (white, rogue): plain dull dagger (look 0 grey blade, brown grip).
add('pdagger', P(fam('i', '#b4b0bc', '#8d8692', '#5e5a66'), fam('y', '#9a6c40', '#7a5232', '#4e3220')), [
 '................',
 '................',
 '................',
 '...........ii...',
 '..........iii...',
 '.........iii....',
 '........iii.....',
 '.......iii......',
 '....i.iii.......',
 '.....iii........',
 '.....yii........',
 '....yy..i.......',
 '...yy...........',
 '..yy............',
])
# Fenrunner Main-gauche (blue, rogue): bright steel blade, wide bone guard (look 1), fen-green grip wrap.
add('maingauche', P(fam('i', '#eceaf2', '#b8b4c4', '#6e6a7a'), fam('m', '#8aae52', '#557040', '#2e4226')), [
 '................',
 '................',
 '............ii..',
 '...........iii..',
 '..........iii...',
 '.........iii....',
 '........iii.....',
 '..bb...iii......',
 '...bb.iii.......',
 '....bbbi........',
 '....mbbbb.......',
 '...mm..bbb......',
 '..mm.....b......',
 '..b.............',
])
# Fletcher's Quiver (green, ranger): brown quiver, pale fletching (look 0).
add('quiver', P(fam('l', '#9a6a40', '#6e4a2a', '#4a301f'), fam('c', '#e8e0cc', '#c8c0a8', '#8a8270')), [
 '................',
 '................',
 '.....cc...cc....',
 '.....cc...cc....',
 '......y...y.....',
 '.....lllllll....',
 '.....lllllll....',
 '.....llllldl....',
 '.....lllldll....',
 '.....llldlll....',
 '.....lldllll....',
 '.....lllllll....',
 '.....lllllll....',
 '......lllll.....',
])
# Quiver of Grey Fletching (blue, ranger): fuller quiver, grey fletching, brass-buckled strap.
add('greyquiver', P(fam('l', '#a06e42', '#7a5230', '#4a301f'), fam('f', '#c8cad0', '#8a8c94', '#55575e')), [
 '................',
 '................',
 '....ff.ff.ff....',
 '....ff.ff.ff....',
 '.....y..y..y....',
 '....ggggggggg...',
 '.....lllllll....',
 '.....llllllll...',
 '.....lllllldd...',
 '.....llllldll...',
 '.....lllldlll...',
 '.....llldllll...',
 '.....lldlllll...',
 '......lllll.....',
])
# Spirit Idol (green, shaman): a little bone-headed idol on a wooden stick (look 0 bone knob).
add('fetish', P(fam('y', '#9a6c40', '#6e4a2a', '#4a301f')), [
 '................',
 '................',
 '.....b...b......',
 '.....bbbbb......',
 '....bbbbbbb.....',
 '....bkbbbkb.....',
 '....bbbbbbb.....',
 '.....bknkb......',
 '......bbb.......',
 '.......y........',
 '.......y........',
 '.......y........',
 '.......y........',
 '.......y........',
])
# Totem of the Fen (blue, shaman): carved wood face block on a stick (look 1), fen moss on top.
add('fentotem', P(fam('y', '#b07e4e', '#8a6038', '#5e3d22'), fam('m', '#8ac850', '#4f8a3a', '#2e4a22')), [
 '................',
 '................',
 '.....m.mm.m.....',
 '....yyyyyyyy....',
 '....yDDyyDDy....',
 '....yyyyyyyy....',
 '....yyyuuyyy....',
 '....yyDDDDyy....',
 '....yyyyyyyy....',
 '.....yyyyyy.....',
 '.......yy.......',
 '.......yy.......',
 '.......yy.......',
 '.......yy.......',
])
# Old Lute (white, bard): pale old wood (OFFHAND_LUTE look 0), plain.
add('lute', P(fam('y', '#d8aa78', '#b88a5a', '#7a5230')), [
 '................',
 '................',
 '..........uu....',
 '.........uyu....',
 '........yuy.....',
 '.......yuy......',
 '...yyyyuy.......',
 '..yyyyyyyy......',
 '..yyyuuyyy......',
 '..yyuDDuyy......',
 '..yyyuuyyy......',
 '..yyyyyyyy......',
 '...yyyyyy.......',
 '....yyyy........',
])
# Fine Lute (green, bard): richer wood, pale strings and gold pegs.
add('finelute', P(fam('y', '#d09e6a', '#b07e4e', '#6e4a2a')), [
 '................',
 '................',
 '..........gg....',
 '.........gyu....',
 '........yCy.....',
 '.......yCy......',
 '...yyyyCy.......',
 '..yyyyCyyy......',
 '..yyyCDyyy......',
 '..yyCDDDyy......',
 '..yyyDDyyy......',
 '..yyyyyyyy......',
 '...yyyyyy.......',
 '....yyyy........',
])
# Lute of Low Bells (blue, bard): darker wood, two small brass bells hung from the neck.
add('lowbells', P(fam('y', '#c8905e', '#a8744a', '#6a4428')), [
 '................',
 '................',
 '..........gg....',
 '.........gyu....',
 '........yCy.....',
 '.......yCygg....',
 '...yyyyCy.go....',
 '..yyyyCyyy.gg...',
 '..yyyCDyyy.go...',
 '..yyCDDDyy......',
 '..yyyDDyyy......',
 '..yyyyyyyy......',
 '...yyyyyy.......',
 '....yyyy........',
])

# ======================= RINGS =======================
BAND = [
 '................',
 '................',
 '................',
 '................',
 '................',
 '.....gggggg.....',
 '...gggggggggg...',
 '..gggg....gggg..',
 '..gg........gg..',
 '..gg........gg..',
 '..gggg....gggg..',
 '...gggggggggg...',
 '.....gggggg.....',
 '................',
]
def band(top=None, ex=None):
    rows = [list(r) for r in BAND]
    for (y, x, c) in (top or []) + (ex or []): rows[y][x] = c
    return [''.join(r) for r in rows]

# Copper Ring (white): plain copper band.
add('cring', COPPER, band())
# Ember-knot Ring (blue): ember-red copper band tied in a knot on top (no stone: blues stay plain).
add('emberring', EMBER, band([(4, 6, 'g'), (4, 7, 'g'), (4, 8, 'g'), (4, 9, 'g'), (3, 7, 'g'), (3, 8, 'g'), (4, 7, 'o'), (5, 8, 'o')]))
# Small stone setting for pinks: a 2x2 stone in a gold cup on the band's top.
def stone(c1, c2):
    return [(3, 7, c1), (3, 8, c1), (4, 7, c2), (4, 8, c2), (4, 6, 'g'), (4, 9, 'g')]
# Gnawed Ring (pink, Old Gnawbone): gold band, a small rat-eye red stone, tooth bites in the lower band.
add('gnawring', {'R': '#ff6a5a', 'r': '#e02a20', 'q': '#7a1410'},
    band(stone('R', 'r'), [(12, 6, '.'), (11, 9, '.'), (12, 9, '.')]))
# Greyfang's Tooth (pink, Greyfang): gold band carrying a small wolf tooth.
# (Greyfang's Tooth moved to the necklaces, owner Dec 13: too many pink rings, no pink necklace)
# Bellringer's Band (pink, the Bellringer): gold band, a small furnace-orange stone (his eyes).
add('bellband', {'E': '#ffc070', 'e': '#ff6a30', 'a': '#a8321a'}, band(stone('E', 'e')))

# Bell-bronze Ring (his stats-only pink): a dull bronze band with a rivet, no stone.
add('bellring', {'G': '#c89a5a', 'g': '#96683a', 'o': '#583a20', 'E': '#d8c8a0', 'e': '#8a7a5a'}, band(stone('E', 'e')))

# ======================= NECKLACES =======================
# The loop: a cord from the top corners down to a point near the bottom middle.
LOOP = [
 '................',
 '................',
 '..c..........c..',
 '..c..........c..',
 '...c........c...',
 '...c........c...',
 '....c......c....',
 '....c......c....',
 '.....c....c.....',
 '......cccc......',
 '................',
 '................',
 '................',
 '................',
]
def neck(mat, extra=(), cut=10):
    rows = [list(r.replace('c', mat)) for r in LOOP]
    for (y, x, c) in extra: rows[y][x] = c
    return [''.join(r) for r in rows]

# Twine Pendant (white, casters): twine cord, a tiny grey stone drop.
add('necktwine', P(TWINE, fam('f', '#a8aab2', '#6e7078', '#44464e')),
    neck('c', [(10, 7, 'f'), (10, 8, 'f'), (11, 6, 'f'), (11, 7, 'f'), (11, 8, 'f'), (11, 9, 'f'), (12, 7, 'f'), (12, 8, 'f')]))
# Grave-moss Locket (green, casters): twine cord, a small bronze locket with moss on it.
add('neckmoss', P(TWINE, fam('g', '#d8b070', '#a07a3a', '#5e4420'), fam('m', '#8ac850', '#4f8a3a', '#2e4a22')),
    neck('c', [(10, 7, 'g'), (10, 8, 'g'), (11, 6, 'g'), (11, 7, 'M'), (11, 8, 'm'), (11, 9, 'g'), (12, 6, 'g'), (12, 7, 'm'), (12, 8, 'g'), (12, 9, 'g'), (13, 7, 'g'), (13, 8, 'g')]))
# Mourner's Locket (blue, casters): gold chain, a small black-enamel locket in a gold rim.
add('neckmourn', {},
    neck('g', [(10, 7, 'g'), (10, 8, 'g'), (11, 6, 'g'), (11, 7, 'A'), (11, 8, 'A'), (11, 9, 'g'), (12, 6, 'g'), (12, 7, 'A'), (12, 8, 'D'), (12, 9, 'g'), (13, 7, 'g'), (13, 8, 'g')]))
# Bone-bead Necklace (white, melee): twine cord strung with bone beads.
add('neckbead', fam('c', '#8a6a48', '#5e4430', '#3a2a1e'),
    neck('c', [(5, 3, 'B'), (5, 4, 'b'), (5, 11, 'B'), (5, 12, 'b'), (8, 4, 'B'), (8, 5, 'b'), (8, 10, 'B'), (8, 11, 'b'),
               (10, 6, 'B'), (10, 7, 'b'), (10, 8, 'B'), (10, 9, 'b')]))
# Wolf-fang Necklace (green, melee): leather cord with one curved fang.
add('neckfang', fam('c', '#b07a50', '#7a5034', '#4a301f'),
    neck('c', [(10, 6, 'B'), (10, 7, 'B'), (10, 8, 'b'), (11, 6, 'B'), (11, 7, 'b'), (11, 8, 'b'), (12, 7, 'b'), (12, 8, 'n'), (13, 8, 'n')]))
# Greyfang's Tooth (pink, owner Dec 13: was a ring; now the only pink necklace): gold chain, a big curved fang in a gold cap.
add('fangring', {},
    neck('g', [(9, 6, 'g'), (9, 9, 'g'), (10, 6, 'B'), (10, 7, 'B'), (10, 8, 'b'), (10, 9, 'b'), (11, 6, 'B'), (11, 7, 'B'), (11, 8, 'b'), (11, 9, 'n'),
               (12, 7, 'B'), (12, 8, 'b'), (12, 9, 'n'), (13, 8, 'b'), (13, 9, 'n'), (7, 5, 'G'), (7, 10, 'G')]))
# Gravewarden's Torc (blue, melee): a solid iron neck ring, open at the front, bronze knob ends.
add('necktorc', P(fam('i', '#c8ccd4', '#8a8e98', '#4e525c'), fam('g', '#e0b070', '#b07a3a', '#6a4420')), [
 '................',
 '................',
 '................',
 '.....iiiiii.....',
 '...iiiiiiiiii...',
 '..iiii....iiii..',
 '..iii......iii..',
 '..iii......iii..',
 '..iiii....iiii..',
 '...iiii..iiii...',
 '....iig..gii....',
 '.....gg..gg.....',
 '................',
 '................',
])


def item_icons(G):
    I = G['ITEMS']
    return {k: v for k, v in ICONS.items() if k in I}
