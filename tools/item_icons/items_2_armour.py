"""Round 2 armour pictures (IC1, Art 2, Dec 13): one 16x16 picture per head, chest, legs, hands and feet item, matching
how that item looks on the character. item_icons(G) -> {item key: (rows, pal)}, drawn by render_items.py.
How they're drawn: each SHAPE is a flat sketch in MID letters of a few material families (c main cloth, g trim, l leather,
i iron/plate, f fur, b bone, r second colour, y wood/hide, t glow, m moss, D/A dark inside); icons_2_gear.shade() lights
top/left edges and darkens bottom/right ones, outline() adds the black edge. Each item then gives its colours per family:
- white/green: plain undyed rags colours (the base palette: undyed cloth, brown leather, plain iron), bland on purpose;
- blue: the class's Zone 1 look from GEAR_LOOKS (chest H/n/N = light/mid/dark, y/Y/R/T = trim; head letters for hats);
  one class stands for each gear group: caster = wizard, warrior = warrior, knight = paladin, rogue = rogue,
  ranger = ranger, cleric = cleric, monk = monk, shaman = shaman, bard = bard. Blue items for anyone take the colours
  of the named monster that drops them (Ironshell's mossy shell, the Pale Rat's white fur, the Weeping Bride's lace);
- pink: the colours of the boss that made it (GEAR_MAKER: Malrec's ash and ember, the Drowned Prior's sea green),
  with a little more dress: a trim edge, a clasp or gem. Old Scar's grips use his grey fur and pink scar.
Shapes follow round 1 (icons_2_gear.py) by type; items whose name says otherwise get a small tweak of their own
(cap, coif, cowl, veil, hawk cap, tabard, vest, cloak, coat, doublet, plate, breeches, bindings, sandals).
The hide mantle is redrawn (owner: round 1 didn't read): a fur collar across the top with a bone toggle and two ragged
hide flaps hanging down the front with the opening between them, so it reads as a cape, not a shield."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from icons_2_gear import ic

FAMS = {'c': 'Ccx', 'g': 'Ggo', 'l': 'Lld', 'i': 'Iij', 'r': 'Rrq', 'f': 'Ffw', 'b': 'Bbn', 'm': 'Mmv', 'p': 'Pph',
        'y': 'Yyu', 't': 'Ttz'}


def _rgb(h): return [int(h[i:i + 2], 16) for i in (1, 3, 5)]
def _hex(c): return '#' + ''.join('%02x' % max(0, min(255, int(round(v)))) for v in c)
def mix(h, to, a): return _hex([x + (y - x) * a for x, y in zip(_rgb(h), _rgb(to))])
def tri(mid, up=0.32, down=0.38):
    """light, mid, dark from one colour."""
    return (mix(mid, '#ffffff', up), mid, mix(mid, '#000000', down))


def texture(rows, mid='i', lit='I'):
    """Chain-mail rings: lights every other inside pixel of the mid letter (only where all 4 neighbours are the same)."""
    g = [list(r.ljust(16, '.')) for r in rows]; H = len(g)
    for y in range(1, H - 1):
        for x in range(1, 15):
            if g[y][x] == mid and all(g[y + dy][x + dx] in (mid, lit) for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1))) and (x + y) % 2 == 0:
                g[y][x] = lit
    return [''.join(r) for r in g]


def put(rows, marks):
    """marks = [(x, y, letter)] placed after the sketch (studs, clasps, gems)."""
    g = [list(r.ljust(16, '.')) for r in rows]
    for x, y, ch in marks: g[y][x] = ch
    return [''.join(r) for r in g]


# ============================== shapes ==============================
S = {}
# ---- head ----
S['cap'] = [
 '................',
 '................',
 '................',
 '.......cc.......',
 '.....cccccc.....',
 '....ccccxccc....',
 '...cccccxcccc...',
 '...ccccxccccc...',
 '..cccccxcccccc..',
 '..ccccxccccccc..',
 '..gggggggggggg..',
 '..gggggggggggg..',
 '...gggggggggg...',
]
S['hood'] = [            # round 1 hood: tip to the back, dark face
 '................',
 '................',
 '..........cc....',
 '........cccc....',
 '......cccccc....',
 '.....ccccccc....',
 '....ccccccccc...',
 '....ccDDDDDcc...',
 '...ccDDDDDDDcc..',
 '...ccDDAADDDcc..',
 '...ccDAAAADDcc..',
 '...cccDAADDccc..',
 '..cccccDDccccc..',
 '..cccccccccccc..',
]
S['cowl'] = [            # deep round cowl with a shoulder drape, clasp under the chin
 '................',
 '................',
 '......cccc......',
 '....cccccccc....',
 '...cccccccccc...',
 '...ccDDDDDDcc...',
 '...cDDDDDDDDc...',
 '...cDDAAAADDc...',
 '...cDAAAAAADc...',
 '...ccDAAAADcc...',
 '..cccDDDDDDccc..',
 '..ccccccgccccc..',
 '..cccccccccccc..',
 '...cc.cccc.cc...',
]
S['coif'] = [            # chain hood, round face hole
 '................',
 '................',
 '.....iiiiii.....',
 '....iiiiiiii....',
 '...iiiiiiiiii...',
 '...iiDDDDDDii...',
 '..iiDDDDDDDDii..',
 '..iiDDDDDDDDii..',
 '..iiDDDDDDDDii..',
 '..iiiDDDDDDiii..',
 '..iiiiiiiiiiii..',
 '..iiiiiiiiiiii..',
 '...iiiiiiiiii...',
]
S['helm'] = [            # round 1 helm: dome, band, cheek guards, nasal
 '................',
 '................',
 '.......ii.......',
 '.....Wiiiii.....',
 '....Wiiiiiii....',
 '...Wiiiiiiiii...',
 '...iiiiiiiiii...',
 '...gggggggggg...',
 '...iiiiiiiiii...',
 '...iDDDiiDDDi...',
 '...iiiiiiiiii...',
 '...iii.ii.iii...',
 '...iii.ii.iii...',
 '...jjj.jj.jjj...',
]
S['crest_helm'] = [      # the warrior's helm with a red crest
 '................',
 '................',
 '.....rrrrr......',
 '....rrrrrrr.....',
 '.....Wiiiii.....',
 '....Wiiiiiii....',
 '...Wiiiiiiiii...',
 '...gggggggggg...',
 '...iiiiiiiiii...',
 '...iDDDiiDDDi...',
 '...iiiiiiiiii...',
 '...iii.ii.iii...',
 '...iii.ii.iii...',
 '...jjj.jj.jjj...',
]
S['great_helm'] = [      # knight's flat-topped helm with a cross visor
 '................',
 '................',
 '....iiiiiiii....',
 '...Wiiiiiiiii...',
 '...iiiiiiiiii...',
 '...iiiiiiiiii...',
 '...iDDDDDDDDi...',
 '...iiiiDDiiii...',
 '...iiiiDDiiii...',
 '...iiiiDDiiii...',
 '...gggggggggg...',
 '...iiiiiiiiii...',
 '....iiiiiiii....',
]
S['mitre'] = [
 '................',
 '................',
 '.......c........',
 '......ccc.......',
 '.....ccgcc......',
 '....cgggggc.....',
 '....cccgccc.....',
 '...ccccgcccc....',
 '...ccccgcccc....',
 '..cccccgccccc...',
 '..cccccgccccc...',
 '..ggggggggggg...',
 '...rr.....rr....',
 '...rr.....rr....',
]
S['feathered_hat'] = [   # wide-brim minstrel's hat with a plume
 '................',
 '................',
 '...........r....',
 '..........rrr...',
 '.........rrr....',
 '.....ccccrr.....',
 '....ccccccc.....',
 '....ccccccc.....',
 '....cccccccc....',
 '....gggggggg....',
 '..cccccccccccc..',
 '..cccccccccccc..',
 '...cccccccccc...',
]
S['hawk_cap'] = [        # snug ranger cap, short peak, a barred hawk feather at the back
 '................',
 '................',
 '...........B....',
 '..........yBy...',
 '.........yBy....',
 '........yBy.....',
 '.....ccccyc.....',
 '....cccccccc....',
 '...cccccccccc...',
 '...cccccccccc...',
 '...gggggggggg...',
 '..cccccccccc....',
 '..ccccc.........',
]
S['antlers'] = [
 '................',
 '................',
 '..b..b....b..b..',
 '..b..b....b..b..',
 '..bb.b....b.bb..',
 '...bbb....bbb...',
 '....bb....bb....',
 '.....b....b.....',
 '.....b....b.....',
 '...llllllllll...',
 '...lrllggllrl...',
 '...llllllllll...',
 '....r......r....',
 '....g......g....',
]
S['veil'] = [            # mourning veil: small circlet, lace falling over the face and down to the shoulders
 '................',
 '................',
 '.....gggggg.....',
 '....gggTgggg....',
 '...cccccccccc...',
 '...ccAAAAAAcc...',
 '..cccAAAAAAccc..',
 '..ccAAAAAAAAcc..',
 '..ccAAAAAAAAcc..',
 '..cccAAAAAAccc..',
 '..ccccAAAAcccc..',
 '..cccccccccccc..',
 '..cc.cccccc.cc..',
 '..c...c..c...c..',
]

# ---- chest ----
S['robe'] = [
 '................',
 '................',
 '.....ccDDcc.....',
 '....cccDDccc....',
 '...cccccccccc...',
 '..cccccccccccc..',
 '..ccc.cccc.ccc..',
 '..ccc.gggg.ccc..',
 '..ccc.ccgc.ccc..',
 '..ggg.ccgc.ggg..',
 '....cccccccc....',
 '....cccccccc....',
 '...cccccccccc...',
 '...cccccccccc...',
]
S['robe_frayed'] = [     # rope belt, torn hem
 '................',
 '................',
 '.....ccDDcc.....',
 '....cccDDccc....',
 '...cccccccccc...',
 '..cccccccccccc..',
 '..ccc.cccc.ccc..',
 '..ccc.yyyy.ccc..',
 '..ccc.ccyc.ccc..',
 '..ccc.ccyc.ccc..',
 '....cccccccc....',
 '....cccccxcc....',
 '...ccxcccccc....',
 '...c.cc.ccc.c...',
]
S['robe_hem'] = [        # blue/pink robe: trimmed cuffs and hem
 '................',
 '................',
 '.....ccDDcc.....',
 '....cggDDggc....',
 '...cccccccccc...',
 '..cccccccccccc..',
 '..ccc.cccc.ccc..',
 '..ccc.gggg.ccc..',
 '..ccc.ccgc.ccc..',
 '..ggg.ccgc.ggg..',
 '....cccccccc....',
 '....cccccccc....',
 '...cccccccccc...',
 '...gggggggggg...',
]
S['vestments'] = [       # robe with a stole hanging down both sides of the front
 '................',
 '................',
 '.....cgDDgc.....',
 '....ccgDDgcc....',
 '...cccgccgccc...',
 '..ccccgccgcccc..',
 '..ccc.gccg.ccc..',
 '..ccc.gccg.ccc..',
 '..ccc.gccg.ccc..',
 '..ggg.gccg.ggg..',
 '....cgccccgc....',
 '....cgccccgc....',
 '...ccgccccgcc...',
 '...gggggggggg...',
]
S['mail'] = [            # mail shirt with sleeves and a belt
 '................',
 '................',
 '....iii..iii....',
 '...iiiiDDiiii...',
 '..iiiiiiiiiiii..',
 '..iiiiiiiiiiii..',
 '..ii.iiiiii.ii..',
 '..ii.iiiiii.ii..',
 '..ii.iiiiii.ii..',
 '..jj.llglll.jj..',
 '.....iiiiii.....',
 '.....iiiiii.....',
 '....iiiiiiii....',
]
S['mail_surcoat'] = [    # mail with a dyed panel down the front
 '................',
 '................',
 '....iii..iii....',
 '...iiiiDDiiii...',
 '..iiiiiiiiiiii..',
 '..iiiicccciiii..',
 '..ii.icccci.ii..',
 '..ii.icccci.ii..',
 '..ii.icccci.ii..',
 '..jj.gggggg.jj..',
 '.....icccci.....',
 '.....icccci.....',
 '....iicccci.....',
]
S['hauberk'] = [         # long mail coat, white tabard with a gold cross
 '................',
 '................',
 '....iii..iii....',
 '...iiiiDDiiii...',
 '..iiiiiiiiiiii..',
 '..iiicccccciii..',
 '..ii.ccggcc.ii..',
 '..ii.gggggg.ii..',
 '..ii.ccggcc.ii..',
 '..ii.ccggcc.ii..',
 '..jj.cccccc.jj..',
 '....iccccccii...',
 '....iccccccii...',
 '....iiiiiiiii...',
]
S['vest_mail'] = [       # sleeveless chain vest
 '................',
 '................',
 '....iii..iii....',
 '....iiiDDiii....',
 '...iiiiiiiiii...',
 '...iiiiiiiiii...',
 '....iiiiiiii....',
 '....iiiiiiii....',
 '....iiiiiiii....',
 '....llllglll....',
 '....iiiiiiii....',
 '....iiiiiiii....',
 '....iiiiiiii....',
]
S['tabard'] = [          # cloth shirt sleeves under a long squire's tabard
 '................',
 '................',
 '....xxx..xxx....',
 '...xxccDDccxx...',
 '..xxxccccccxxx..',
 '..xxxccccccxxx..',
 '..xx.cccccc.xx..',
 '..xx.cccccc.xx..',
 '..xx.llllll.xx..',
 '..ll.cccccc.ll..',
 '.....cccccc.....',
 '.....cccccc.....',
 '.....cccccc.....',
 '......cccc......',
]
S['tunic'] = [           # studded leather tunic
 '................',
 '................',
 '....lll..lll....',
 '...llllDDllll...',
 '..llllllllllll..',
 '..llllllllllll..',
 '..ll.llllll.ll..',
 '..ll.llllll.ll..',
 '..ll.llllll.ll..',
 '..dd.yyyyyy.dd..',
 '.....llllll.....',
 '.....llllll.....',
 '....llllllll....',
]
S['plate'] = [           # breastplate: round pauldrons, ridge, belt, split faulds
 '................',
 '................',
 '...iii....iii...',
 '..iiiiiDDiiiii..',
 '..iiiiiiiiiiii..',
 '..gggiiiiiiggg..',
 '....iiiIjiii....',
 '....iiiIjiii....',
 '....iiiIjiii....',
 '.....iiIjii.....',
 '....gggggggg....',
 '....iii..iii....',
 '....iii..iii....',
]
S['jerkin'] = [          # round 1 jerkin: laced front
 '................',
 '................',
 '....lll..lll....',
 '...llllDDllll...',
 '...lllldDllll...',
 '...lllllCllll...',
 '...lllldCdlll...',
 '....lllCClll....',
 '....llldCdll....',
 '....lllCClll....',
 '....llldCdll....',
 '....lllllllll...',
 '....llllllll....',
]
S['jerkin_buckle'] = [   # blue/pink leathers: buckled straps instead of laces
 '................',
 '................',
 '....lll..lll....',
 '...llllDDllll...',
 '...lllldDllll...',
 '...lllldDllll...',
 '...gggggggggg...',
 '....llldDlll....',
 '....llldDlll....',
 '....gggggggg....',
 '....llldDlll....',
 '....lllllllll...',
 '....llllllll....',
]
S['vest'] = [            # sleeveless open vest, dark shirt showing
 '................',
 '................',
 '....ll....ll....',
 '...lll.DD.lll...',
 '...lllDDDDlll...',
 '...lllDDDDlll...',
 '....llDDDDll....',
 '....llDDDDll....',
 '....lllDDlll....',
 '....lgllllgl....',
 '....llllllll....',
 '....llllllll....',
 '....llllllll....',
]
S['cloak'] = [           # cloak from the front: hood folded at the neck, clasp, open down the middle
 '................',
 '................',
 '.....rrrrrr.....',
 '....grrrrrrg....',
 '...ccrrrrrrcc...',
 '...cccrrrrccc...',
 '..ccccrrrrcccc..',
 '..cccccrrccccc..',
 '..cxccccccccxc..',
 '..cxccxccxccxc..',
 '..cxccxccxccxc..',
 '..cxccxccxccxc..',
 '..cxccxccxccxc..',
 '..gggggggggggg..',
]
S['gi'] = [
 '................',
 '................',
 '....ccADDAcc....',
 '..ccccADDAcccc..',
 '..cccccAAccccc..',
 '..cc.cAcccc.cc..',
 '..cc.Accccc.cc..',
 '..cc.cccccc.cc..',
 '.....rrrrrr.....',
 '.....ccrrcc.....',
 '.....crccrc.....',
 '.....cccccc.....',
]
S['long_gi'] = [         # robe of the still mind: wrap top, sash, long skirt
 '................',
 '................',
 '....ccADDAcc....',
 '..ccccADDAcccc..',
 '..cccccAAccccc..',
 '..cc.cAcccc.cc..',
 '..cc.Accccc.cc..',
 '..cc.cccccc.cc..',
 '.....rrrrrr.....',
 '.....ccrrcc.....',
 '....ccrccrcc....',
 '....cccccccc....',
 '...cccccccccc...',
 '...cccccccccc...',
]
S['mantle'] = [          # REDO: fur collar with bone toggle, two ragged hide flaps, open front
 '................',
 '................',
 '...f.ff..ff.f...',
 '...ffffffffff...',
 '..fffDDDDDDfff..',
 '..ffffDDDDffff..',
 '..fffffbbfffff..',
 '..yyyyyuuyyyyy..',
 '..yuyyyuuyyyuy..',
 '..yyyyyuuyyyyy..',
 '..yyyyyuuyyuyy..',
 '..yyyyy..yyyyy..',
 '..yy.yy..yy.yy..',
 '..y...y..y...y..',
]
S['mantle_paint'] = [    # blue/pink: painted bands on the hide, beads on the toggle
 '................',
 '................',
 '...f.ff..ff.f...',
 '...ffffffffff...',
 '..fffDDDDDDfff..',
 '..ffffDDDDffff..',
 '..fffffbbfffff..',
 '..yyyyyuuyyyyy..',
 '..ryryyuuyyryr..',
 '..yryyyuuyyyry..',
 '..yyyyyuuyyyyy..',
 '..yyyyy..yyyyy..',
 '..yy.yy..yy.yy..',
 '..y...y..y...y..',
]
S['doublet'] = [         # puffed shoulders, buttons, short flared skirt
 '................',
 '................',
 '..ccc..DD..ccc..',
 '..cccccDDccccc..',
 '..cccccggccccc..',
 '..cc.cccccc.cc..',
 '..cc.ccgccc.cc..',
 '..cc.cccccc.cc..',
 '..gg.ccgccc.gg..',
 '.....cccccc.....',
 '....ccgccccc....',
 '....cccccccc....',
]
S['coat'] = [            # long coat: lapels, buttons, cuffs, split tails
 '................',
 '................',
 '....ccc..ccc....',
 '...cccgDDgccc...',
 '..ccccgDDgcccc..',
 '..cccccgDccccc..',
 '..cc.ccgDcc.cc..',
 '..cc.ccDgcc.cc..',
 '..cc.ccgDcc.cc..',
 '..gg.ccDgcc.gg..',
 '....cccDccccc...',
 '....cccDcccccc..',
 '...cccc.ccccc...',
 '...ccc...cccc...',
]

# ---- legs ----
S['trousers'] = [
 '................',
 '................',
 '....DDDDDDDD....',
 '....cccccccc....',
 '....cccccccc....',
 '....ccccxccc....',
 '....cccc.ccc....',
 '....cccc.ccc....',
 '....cccc.ccc....',
 '....cccc.ccc....',
 '....cccc.ccc....',
 '....cccc.ccc....',
 '....llll.lll....',
]
S['patched'] = [         # patched leggings
 '................',
 '................',
 '....DDDDDDDD....',
 '....cccccccc....',
 '....cccccccc....',
 '....ccccxccc....',
 '....cyyc.ccc....',
 '....cyyc.ccc....',
 '....cccc.ccc....',
 '....cccc.cyy....',
 '....cccc.cyy....',
 '....cccc.ccc....',
 '....llll.lll....',
]
S['baggy'] = [           # monk's baggy trousers with a waist sash and wrapped ankles
 '................',
 '................',
 '....rrrrrrrr....',
 '...cccccccccc...',
 '...cccccccccc...',
 '...ccccxccccc...',
 '...ccccc.cccc...',
 '..cccccc.ccccc..',
 '..cccccc.ccccc..',
 '..cccccc.ccccc..',
 '...cccc...ccc...',
 '...gggg...ggg...',
 '...cccc...ccc...',
]
S['breeches'] = [        # knee breeches: baggy to the knee, cuffs, bare stockings, dirt
 '................',
 '................',
 '....DDDDDDDD....',
 '...cccccccccc...',
 '...cccccccccc...',
 '...ccccxccccc...',
 '...ccccc.cccc...',
 '...cxccc.ccxc...',
 '...gggg..gggg...',
 '....ff....ff....',
 '....ff....ff....',
 '....ff....ff....',
 '...lll...lll....',
]
S['greaves'] = [
 '................',
 '................',
 '...iiii..iiii...',
 '...llll..llll...',
 '..iiiii..iiiii..',
 '..iWiii..iWiii..',
 '..iiiii..iiiii..',
 '...iiii..iiii...',
 '...iiii..iiii...',
 '...llll..llll...',
 '...iiii..iiii...',
 '...iii...iii....',
 '...iiiii.iiiii..',
 '...jjjjj.jjjjj..',
]

# ---- hands ----
S['gloves'] = [
 '................',
 '................',
 '......l.l.......',
 '.....llllll.....',
 '.....llllll.....',
 '.....lllllll....',
 '..ll.lllllll....',
 '..llllllllll....',
 '...lllllllll....',
 '....llllllll....',
 '.....dddddd.....',
 '.....LLLLLL.....',
 '.....llllll.....',
]
S['fur_gloves'] = [      # gloves with a fur cuff
 '................',
 '................',
 '......l.l.......',
 '.....llllll.....',
 '.....llllll.....',
 '.....lllllll....',
 '..ll.lllllll....',
 '..llllllllll....',
 '...lllllllll....',
 '....llllllll....',
 '...f.ff..ff.f...',
 '...f.ff..ff.f...',
 '.....f.ff.f.....',
]
S['scar_gloves'] = [     # hide grips: thick fur cuff, a scar slash, tooth toggle
 '................',
 '................',
 '......l.l.......',
 '.....llllll.....',
 '.....lllrll.....',
 '.....llrllll....',
 '..ll.lrlllll....',
 '..llllllllll....',
 '...lllllllll....',
 '....llllllll....',
 '...f.ff..ff.f...',
 '....fffbbfff....',
 '...f.ff..ff.f...',
 '.....f.ff.f.....',
]
S['bracers'] = [
 '................',
 '................',
 '................',
 '..iiiii..iiiii..',
 '..iWiii..iWiii..',
 '..llgll..llgll..',
 '..iiiii..iiiii..',
 '..iiiii..iiiii..',
 '...iii....iii...',
 '...lgl....lgl...',
 '...iii....iii...',
 '...jjj....jjj...',
]
S['shell_bracers'] = [   # Ironshell: overlapping shell plates with moss in the seams
 '................',
 '................',
 '................',
 '..iiiii..iiiii..',
 '..iWiii..iWiii..',
 '..jmjjj..jjmjj..',
 '..iiiii..iiiii..',
 '..iiiii..iiiii..',
 '..jjmjj..jmjjj..',
 '...iii....iii...',
 '...iii....iii...',
 '...lll....lll...',
]
S['bindings'] = [        # wrapped fists: cloth strips, stone knuckles, trailing ties
 '................',
 '................',
 '......f.f.......',
 '.....ffffff.....',
 '.....cxccxc.....',
 '.....xccxccc....',
 '..cc.ccxccxc....',
 '..cxcxccxccc....',
 '...cccxccxcc....',
 '....cxccxccc....',
 '.....rrrrrr.....',
 '.....cccccc.....',
 '.....cxccxc.....',
 '......r..rr.....',
]

# ---- feet ----
S['boots'] = [
 '................',
 '................',
 '..lll...lll.....',
 '..lll...lll.....',
 '..ddd...ddd.....',
 '..lll...lll.....',
 '..lll...lll.....',
 '..lll...lll.....',
 '..llll..llll....',
 '..lllll.lllll...',
 '..lllll.lllll...',
 '..ddddd.ddddd...',
]
S['bog_boots'] = [       # tall boots, mud and moss caked at the foot
 '................',
 '................',
 '..lll...lll.....',
 '..lll...lll.....',
 '..ddd...ddd.....',
 '..lll...lll.....',
 '..lll...lll.....',
 '..lll...lll.....',
 '..llll..llll....',
 '..ymlyy.ylmyy...',
 '..yyyyy.yyyyy...',
 '..yyyyy.yyyyy...',
]
S['wallow_boots'] = [    # BOAR1: the Boar boss's pink: a pair of little ivory tusks curling off each cuff, dried mud splashed up the shaft
 '................',
 '................',
 '..b...b.b...b...',
 '..bb.bb.bb.bb...',
 '...lll...lll....',
 '...ddd...ddd....',
 '...lll...lll....',
 '...lyy...yly....',
 '...yyll..yyll...',
 '...yyyyl.lyyyy..',
 '...yyyyy.yyyyy..',
 '...yyyyy.yyyyy..',
]
S['fur_boots'] = [       # runner's boots with a pale fur cuff
 '................',
 '................',
 '..fff...fff.....',
 '..fff...fff.....',
 '..fff...fff.....',
 '..lll...lll.....',
 '..lll...lll.....',
 '..lgl...lgl.....',
 '..llll..llll....',
 '..lllll.lllll...',
 '..lllll.lllll...',
 '..ddddd.ddddd...',
]
S['sandals'] = [         # thong sandals seen from the side: straps up the ankle, sole, bare toes
 '................',
 '................',
 '................',
 '..l.l...l.l.....',
 '..l.l...l.l.....',
 '..lll...lll.....',
 '..l.l...l.l.....',
 '..lll...lll.....',
 '..l.l...l.l.....',
 '..lll...llll....',
 '..lSll..lSll....',
 '..yyyyy.yyyyy...',
]

# ============================== colours ==============================
REP = {'caster': 'wizard', 'warrior': 'warrior', 'knight': 'paladin', 'rogue': 'rogue', 'ranger': 'ranger',
       'cleric': 'cleric', 'monk': 'monk', 'shaman': 'shaman', 'bard': 'bard'}
PLAIN_IRON = None   # base palette iron
UNDYED = ('#ddd5c2', '#a39c8a', '#6a6458')
LINEN_DARK = ('#b8ae98', '#857c6e', '#5a5448')   # grubby undyed
BARK = ('#9a8466', '#6e5c44', '#4a3c2c')
ROPE = ('#c8b088', '#9a8060', '#5e4c34')
GREY_WOOL = ('#a8a4a0', '#7a7672', '#4e4a48')
HIDE = ('#b07a50', '#7a5034', '#4a301f')
FUR = ('#b4b6bc', '#7a7c84', '#4a4c54')
MAL = ('#5e5254', '#463c40', '#30282b')
EMBER = ('#ffc070', '#ff8a3a', '#a8421a')
PRIOR = ('#7e9a88', '#5e7a6a', '#3a5246')
PRIOR_GLOW = ('#c8f0e0', '#8fd0b4', '#4a8a70')


def build(G):
    GL = G['GEAR_LOOKS']
    def chest(cls, look='1'):
        p = GL[REP.get(cls, cls)]['chest'][look]
        return (p['H'], p['n'], p['N'])
    def trim(cls, look='1'):
        p = GL[REP.get(cls, cls)]['chest'][look]
        t = p.get('y') or p.get('Y') or p.get('R') or p.get('T')
        return tri(t)
    def head(cls, look='1'):
        p = GL[REP.get(cls, cls)]['head'][look]; v = list(p.values())
        return (v[0], v[1], v[2]) if len(v) >= 3 and cls not in ('cleric', 'warrior', 'knight', 'monk', 'magician') else tri(v[0])

    T = {}   # item: (shape, {family: (light, mid, dark)}, marks, texture letters or None)
    def item(k, shape, cols=None, marks=(), tex=None): T[k] = (shape, cols or {}, list(marks), tex)

    # ---------------- head ----------------
    item('cap', 'cap', {'g': LINEN_DARK})
    item('mosscap', 'cap', {'c': ('#bcb49c', '#8c8670', '#5c5848'), 'g': LINEN_DARK},
         marks=[(6, 6, 'm'), (9, 8, 'm'), (5, 9, 'M'), (11, 7, 'm')])
    item('hood', 'hood', {'c': GREY_WOOL})                                   # Cutpurse Hood (green: plain)
    item('nvhood', 'hood', {'c': head('rogue')}, marks=[(7, 12, 'g'), (8, 12, 'g')])
    item('qgcowl', 'cowl', {'c': head('caster'), 'g': trim('caster')})
    item('priorcowl', 'cowl', {'c': PRIOR, 'g': PRIOR_GLOW, 't': PRIOR_GLOW},
         marks=[(3, 13, 'g'), (4, 13, 'g'), (7, 13, 'g'), (8, 13, 'g'), (11, 13, 'g'), (12, 13, 'g'), (8, 11, 'T'),
                (4, 14, 't'), (11, 14, 't')])
    item('priorhood', 'cowl', {'c': ('#5e7a6a', '#46604f', '#2a3c33'), 'g': ('#6a8a7a', '#4a6a5a', '#33493f')},   # his pink: the same hood, no glow
         marks=[(4, 14, 'g'), (11, 14, 'g')])
    item('coif', 'coif', {}, tex='i')
    item('gwhelm', 'crest_helm', {'r': chest('warrior'), 'g': chest('warrior')})
    item('oathhelm', 'great_helm', {'g': HIDE})
    item('mitre', 'mitre', {'c': chest('cleric'), 'g': trim('cleric'), 'r': trim('cleric')})
    item('hawkcap', 'hawk_cap', {'c': head('ranger'), 'g': HIDE, 'y': ('#b08858', '#7a5a3a', '#4a3424')})
    item('minhat', 'feathered_hat', {'c': head('bard'), 'g': trim('bard'), 'r': ('#f4f0e4', '#ddd5c2', '#a39c8a')})
    item('antler', 'antlers', {'l': head('shaman'), 'r': chest('shaman'), 'g': trim('shaman')})
    item('brideveil', 'veil', {'c': ('#ece8f4', '#d9d5e6', '#b8b1c4'), 'g': ('#b8c4ac', '#97a68c', '#6c7a63'),
                               'A': '#4e4a58', 'T': '#b8f0ff'})

    # ---------------- chest ----------------
    item('robe', 'robe_frayed', {'y': ROPE})
    item('barkrobe', 'robe', {'c': BARK, 'g': ROPE})
    item('shroud', 'robe_hem', {'c': chest('caster'), 'g': trim('caster')})
    item('malrobe', 'robe_hem', {'c': MAL, 'g': EMBER}, marks=[(7, 3, 'E'), (8, 3, 'E')])
    item('vigil', 'vestments', {'c': chest('cleric'), 'g': trim('cleric')}, marks=[(7, 9, 'G'), (8, 9, 'G')])
    item('malvest', 'vestments', {'c': MAL, 'g': EMBER}, marks=[(7, 9, 'E'), (8, 9, 'E')])
    item('ringmail', 'mail', {}, tex='i')
    item('chainvest', 'vest_mail', {}, tex='i')
    item('gravemail', 'mail_surcoat', {'c': chest('warrior'), 'g': trim('warrior')}, tex='i')
    item('tunic', 'tunic', {'y': HIDE}, marks=[(6, 5, 'I'), (9, 5, 'I'), (6, 7, 'I'), (9, 7, 'I'), (6, 11, 'I'), (9, 11, 'I'),
                                               (3, 5, 'I'), (12, 5, 'I'), (7, 9, 'g'), (8, 9, 'g')])
    item('malplate', 'plate', {'i': MAL, 'W': '#8a7e80', 'g': EMBER}, marks=[(7, 3, 'E'), (8, 3, 'E')])
    item('tabard', 'tabard', {'x': None})
    item('oathhauberk', 'hauberk', {'c': chest('knight'), 'g': trim('knight')}, tex='i')
    item('jerkin', 'jerkin')
    item('rjerkin', 'jerkin', {'l': ('#a88a64', '#7a6448', '#4e3e2c')})
    item('shadowvest', 'vest', {'l': ('#6e5a4a', '#4e4036', '#302824'), 'g': PLAIN_IRON or ('#a8a6b4', '#6e6a7a', '#44404e')})
    item('nightleather', 'jerkin_buckle', {'l': chest('rogue'), 'g': trim('rogue')})
    item('maljerkin', 'jerkin_buckle', {'l': MAL, 'g': EMBER}, marks=[(7, 6, 'E'), (7, 9, 'E')])
    item('gcloak', 'cloak', {'c': chest('ranger'), 'r': tri(chest('ranger')[2]), 'g': trim('ranger')})
    item('malcloak', 'cloak', {'c': MAL, 'r': tri(MAL[2]), 'g': EMBER}, marks=[(7, 7, 'E'), (8, 7, 'E')])
    item('gi', 'gi', {'r': ('#6a6458', '#4e4a44', '#34302c')})
    item('stillrobe', 'long_gi', {'c': chest('monk'), 'r': trim('monk')},
         marks=[(3, 13, 'r'), (4, 13, 'r'), (5, 13, 'r'), (6, 13, 'r'), (7, 13, 'r'), (8, 13, 'r'), (9, 13, 'r'), (10, 13, 'r'), (11, 13, 'r'), (12, 13, 'r')])
    item('malgi', 'gi', {'c': MAL, 'r': EMBER, 'A': '#8a7e80'})
    item('mantle', 'mantle', {'y': HIDE, 'f': ('#b0a890', '#857c66', '#565040')})
    item('ancest', 'mantle_paint', {'y': chest('shaman'), 'f': head('shaman'), 'r': trim('shaman'), 'g': trim('shaman')}, marks=[(7, 7, 'g'), (8, 7, 'g')])
    item('malmantle', 'mantle_paint', {'y': MAL, 'f': ('#7a6e6c', '#5a4e50', '#3a3032'), 'r': EMBER, 'g': EMBER},
         marks=[(7, 6, 'E'), (8, 6, 'e')])
    item('doublet', 'doublet', {'c': ('#8a7a70', '#6a5c54', '#463c36'), 'g': ('#a8a6b4', '#6e6a7a', '#44404e')})
    item('tcoat', 'coat', {'c': chest('bard'), 'g': trim('bard')})
    item('malcoat', 'coat', {'c': MAL, 'g': EMBER}, marks=[(3, 13, 'g'), (4, 13, 'g'), (5, 13, 'g'), (10, 13, 'g'), (11, 13, 'g'), (12, 13, 'g')])

    # ---------------- legs ----------------
    item('legs', 'patched', {'c': LINEN_DARK, 'y': UNDYED})
    item('trousers', 'baggy', {'r': LINEN_DARK, 'g': LINEN_DARK})                     # Mountain Trousers (green: plain)
    ml = G['LEG_LOOKS']['monk']['1']
    item('windtrousers', 'baggy', {'c': (ml[1], ml[0], mix(ml[0], '#000000', 0.35)), 'r': trim('monk'), 'g': chest('monk')})
    item('gdbreeches', 'breeches', {'c': ('#8a8070', '#6a6254', '#46403a'), 'g': ('#6a6254', '#4e483e', '#34302a'), 'f': UNDYED})
    wl = G['LEG_LOOKS']['warrior']['1']
    item('barrowgreaves', 'greaves', {'i': (mix(wl[1], '#ffffff', 0.25), wl[1], wl[0]), 'l': chest('warrior')})

    # ---------------- hands ----------------
    item('gloves', 'gloves')
    item('wolfgloves', 'fur_gloves', {'f': FUR})
    item('scarhands', 'scar_gloves', {'l': ('#9a948c', '#726c66', '#45413d'), 'f': ('#b8b2a8', '#9a948c', '#5e5a54'),
                                      'r': ('#e0a8a4', '#c98a86', '#8a5a58'), 'b': ('#f0ead8', '#d8d0bc', '#a09884')})
    item('ironbracers', 'shell_bracers', {'i': ('#a0aa90', '#7d8670', '#454b40'), 'W': '#c4ccb4', 'm': ('#7a9a5c', '#55733d', '#3a5228')})
    item('stonefist', 'bindings', {'c': ('#fff0d0', chest('monk')[0], chest('monk')[1]), 'r': trim('monk'),
                                   'f': ('#c4c6cc', '#9a9ca4', '#5e6068')})

    # ---------------- feet ----------------
    item('sandals', 'sandals', {'l': ROPE})
    item('boots', 'bog_boots', {'y': ('#7a6a50', '#54483a', '#3a3028')})
    item('tunnelboots', 'fur_boots', {'f': ('#ece6e0', '#cfc6be', '#958a82'), 'l': ('#6e5a4a', '#4e4036', '#302824'),
                                      'g': ('#f0a8a8', '#c88a8a', '#8a5a5a')})
    item('wallowboots', 'wallow_boots', {'l': ('#6b4a34', '#4e3526', '#33221a'), 'y': ('#a58560', '#7d6145', '#54402e'),
                                         'b': ('#efe6cc', '#d2c6a6', '#93866a')})
    return T


def item_icons(G):
    out = {}
    for k, (shape, cols, marks, tex) in build(G).items():
        rows = S[shape]
        if tex: rows = texture(rows + ['.' * 16] * (16 - len(rows)), tex, tex.upper())
        rows = ic(rows)
        if marks: rows = put(rows, marks)
        pal = {}
        for fam, val in cols.items():
            if val is None: continue
            if isinstance(val, str): pal[fam] = val; continue
            for ch, col in zip(FAMS.get(fam, fam), val): pal[ch] = col
        out[k] = (rows, pal)
    live = {k for k, v in G['ITEMS'].items() if not v.get('retired') and v.get('slot') in ('head', 'chest', 'legs', 'hands', 'feet')}
    miss = live - set(out)
    assert not miss, 'no picture for ' + ', '.join(sorted(miss))
    return out
