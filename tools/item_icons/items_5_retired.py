"""Item pictures, set 5: the 19 pieces that never drop again but older characters still own (UI2, Dec 15): the Skeleton
King's 18 armour and off-hand pieces and Greyfang's Ruff. How they're drawn: the approved shape for that kind of item
(items_2_armour.py, items_3_offhand.py) in the maker's colours from GEAR_LOOKS: the King = bone cloth and plate, dark grave
grey straps, violet trim and one violet gem; Greyfang = pale grey wolf fur with a fang clasp. New shapes only where no
approved one fits: the circlet, the horned helm and the ruff."""
import os, sys, importlib.util
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from icons_2_gear import ic
import items_2_armour as A2
import items_3_offhand as O3

BONE = ('#ece4d4', '#cfc5b0', '#9c927e')      # GEAR_LOOKS sk H / n / N
GRAVE = ('#6a6472', '#4a4652', '#2e2a34')     # sk d, lifted so it reads
VIOLET = ('#d8c4ff', '#b48cff', '#6a4ab0')    # sk y
WOOD = ('#7a7078', '#544c56', '#36303a')      # grave-dark wood
WOLF = ('#dfe3e8', '#aeb4be', '#6c7280')      # GEAR_LOOKS fang H / n / N

NEW = {
 'circlet': [            # a thin bone crown with three points and a violet stone
 '................',
 '................',
 '................',
 '.......bb.......',
 '.......bb.......',
 '..b....bb....b..',
 '..bb..bbbb..bb..',
 '..bb..bppb..bb..',
 '..bbbbbppbbbbb..',
 '..bbbbbbbbbbbb..',
 '...nnnnnnnnnn...',
 ],
 'bone_helm': [          # skull-shaped helm: short crown points, eye holes, cheek teeth
 '................',
 '................',
 '...b..bbbb..b...',
 '...bb.bbbb.bb...',
 '...bbbbppbbbb...',
 '...bbbbppbbbb...',
 '..bbbbbbbbbbbb..',
 '..bDDDbbbbDDDb..',
 '..bDDDbbbbDDDb..',
 '..bbbbbDDbbbbb..',
 '...bbbbDDbbbb...',
 '...bbbbbbbbbb...',
 '....b.bb.bb.b...',
 '....b.bb.bb.b...',
 ],
 'ruff': [               # a thick wolf-fur collar, open at the throat, two fangs on the clasp
 '................',
 '................',
 '.....ffffff.....',
 '...ffffffffff...',
 '..ffffDDDDffff..',
 '..fffDDDDDDfff..',
 '..fffDDDDDDfff..',
 '..fffDDDDDDfff..',
 '..ffffDDDDffff..',
 '..fffffllfffff..',
 '...ffffllffff...',
 '....ff.bb.ff....',
 '....f..bb..f....',
 '........b.......',
 ],
}
OFF = {}   # raw off-hand rows are stored finished (outlined), so they are re-coloured as they are
for k, (rows, pal) in O3.ICONS.items(): OFF[k] = (rows, pal)

# item: (shape, {family: colours}, marks)
ARM = {
 'b1robe': ('robe_hem', {'c': BONE, 'g': VIOLET}, [(7, 9, 'p'), (8, 9, 'p')]),
 'b1plate': ('plate', {'i': BONE, 'W': '#fbf6ea', 'g': GRAVE}, [(7, 4, 'p'), (8, 4, 'p'), (7, 5, 'h'), (8, 5, 'h')]),
 'b1jerkin': ('jerkin_buckle', {'l': GRAVE, 'g': BONE}, [(7, 6, 'p'), (7, 9, 'p')]),
 'b1hauberk': ('hauberk', {'i': GRAVE, 'c': BONE, 'g': VIOLET}, []),
 'b1cloak': ('cloak', {'c': BONE, 'r': GRAVE, 'g': VIOLET}, []),
 'b1gi': ('gi', {'c': BONE, 'r': VIOLET, 'A': '#4a4652'}, []),
 'b1hands': ('bindings', {'c': BONE, 'r': VIOLET, 'f': GRAVE}, []),
 'b1mantle': ('mantle_paint', {'y': GRAVE, 'f': BONE, 'r': VIOLET, 'g': VIOLET}, []),
 'b1coat': ('coat', {'c': BONE, 'g': VIOLET}, []),
}
HAND = {
 'b1charm': ('gravecharm', {'c': GRAVE, 'b': BONE, 'p': VIOLET, 'm': GRAVE}),
 'b1shield': ('towervigil', {'i': GRAVE, 'f': BONE, 'c': BONE, 'D': '#6a4ab0'}),
 'b1parry': ('maingauche', {'i': BONE, 'b': GRAVE, 'm': VIOLET}),
 'b1relic': ('sanctward', {'i': BONE, 'f': GRAVE, 'g': VIOLET}),
 'b1quiver': ('greyquiver', {'l': GRAVE, 'f': BONE, 'g': VIOLET}),
 'b1fetish': ('fetish', {'y': WOOD, 'b': BONE, 'r': VIOLET}),
 'b1lute': ('lowbells', {'y': WOOD, 'g': VIOLET, 'l': BONE}),
}
FRESH = {'b1helm': ('bone_helm', {'b': BONE, 'p': VIOLET}), 'b1circlet': ('circlet', {'b': BONE, 'p': VIOLET}),
         'fangruff': ('ruff', {'f': WOLF, 'l': GRAVE})}


def colours(cols, base=None):
    pal = dict(base or {})
    pal.update({'P': VIOLET[0], 'p': VIOLET[1], 'h': VIOLET[2]})
    for fam, v in cols.items():
        if isinstance(v, str): pal[fam] = v
        else:
            for ch, col in zip(A2.FAMS[fam], v): pal[ch] = col
    return pal


def item_icons(G):
    out = {}
    for k, (shape, cols, marks) in ARM.items(): out[k] = (A2.put(ic(A2.S[shape]), marks), colours(cols))
    for k, (src, cols) in HAND.items(): out[k] = (OFF[src][0], colours(cols, OFF[src][1]))
    for k, (shape, cols) in FRESH.items(): out[k] = (ic(NEW[shape]), colours(cols))
    return {k: v for k, v in out.items() if k in G['ITEMS']}
