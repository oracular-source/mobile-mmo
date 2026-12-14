"""Gear item pictures (IC1 draft, Dec 13): head, chest, legs, feet, hands, jewellery, off hands.
How they're drawn: each picture is sketched below as flat MID tones (lower-case letters: i y l c g b r m p f t).
shade() then lights every mid pixel whose top/left neighbour is another material (light from the top-left)
and darkens it where the bottom/right neighbour is another material; hand-placed light/dark letters stay.
outline() adds the 1-px black 'k' round every shape (4 neighbours). Fills stay inside columns/rows 2-13
so the outline sits inside the 1-px empty margin."""
SH = {'i': ('I', 'j'), 'y': ('Y', 'u'), 'l': ('L', 'd'), 'c': ('C', 'x'), 'g': ('G', 'o'), 'b': ('B', 'n'),
      'r': ('R', 'q'), 'm': ('M', 'v'), 'p': ('P', 'h'), 'f': ('F', 'w'), 't': ('T', 'z')}
FAM = {}
for k, (a, b) in SH.items():
    for ch in (k, a, b): FAM[ch] = k
FAM['W'] = 'i'


def shade(g):
    H, W = len(g), len(g[0]); out = [list(r) for r in g]
    fam = lambda y, x: FAM.get(g[y][x], g[y][x]) if 0 <= y < H and 0 <= x < W else '.'
    for y in range(H):
        for x in range(W):
            c = g[y][x]
            if c not in SH: continue
            f = FAM[c]
            if fam(y - 1, x) != f or fam(y, x - 1) != f: out[y][x] = SH[c][0]
            elif fam(y + 1, x) != f or fam(y, x + 1) != f: out[y][x] = SH[c][1]
    return [''.join(r) for r in out]


def outline(g):
    H, W = len(g), len(g[0]); out = [list(r) for r in g]
    for y in range(H):
        for x in range(W):
            if g[y][x] != '.': continue
            for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                yy, xx = y + dy, x + dx
                if 0 <= yy < H and 0 <= xx < W and g[yy][xx] != '.': out[y][x] = 'k'; break
    return [''.join(r) for r in out]


def ic(rows):
    rows = [r.ljust(16, '.') for r in rows] + ['.' * 16] * (16 - len(rows))
    assert len(rows) == 16 and all(len(r) == 16 for r in rows), rows
    o = outline(shade(rows))
    assert o[0] == o[15] == '.' * 16 and all(r[0] == r[15] == '.' for r in o), 'margin broken'
    return o


ICONS = {}
def add(key, label, rows): ICONS[key] = (label, ic(rows))

# ---------------- head ----------------
add('hood', 'Cloth hood', [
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
])
add('helm', 'Helm', [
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
])
add('feathered_hat', 'Feathered hat', [
 '................',
 '................',
 '...........R....',
 '..........RRr...',
 '.........RRr....',
 '.....llllRr.....',
 '....lllllrl.....',
 '....lllllll.....',
 '....llllllll....',
 '....gggggggg....',
 '..llllllllllll..',
 '..llllllllllll..',
 '...dddddddddd...',
])
add('mitre', 'Mitre', [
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
])
add('antlers', 'Antler headdress', [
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
 '...lRllggllRl...',
 '...llllllllll...',
 '....r......r....',
 '....R......R....',
])

# ---------------- chest ----------------
add('robe', 'Robe', [
 '................',
 '................',
 '.....ppDDpp.....',
 '....pppDDppp....',
 '...pppppppppp...',
 '..pppppppppppp..',
 '..ppp.pppp.ppp..',
 '..ppp.gggg.ppp..',
 '..ppp.ppgp.ppp..',
 '..ggg.ppgp.ggg..',
 '....pppppppp....',
 '....pppppppp....',
 '...pppppppppp...',
 '...pppppppppp...',
])
add('mail', 'Mail shirt', [
 '................',
 '................',
 '...iii....iii...',
 '..iiiiiDDiiiii..',
 '..iiiiiiiiiiii..',
 '..ii.WiIiIi.ii..',
 '.....IiIiIi.....',
 '.....iIiIiI.....',
 '.....IiIiIi.....',
 '.....llglll.....',
 '.....iIiIiI.....',
 '.....IiIiIi.....',
 '.....iiiiii.....',
])
add('jerkin', 'Leather jerkin', [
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
 '................',
])
add('hide_mantle', 'Hide mantle', [
 '................',
 '................',
 '.....ffffff.....',
 '....ffDDDDff....',
 '...ffffffffff...',
 '..llllllllllll..',
 '..l.llllllll.l..',
 '....llllllll....',
 '....lllldlll....',
 '....llllllll....',
 '....llldllll....',
 '...llllllllll...',
 '..ll.llllll.ll..',
 '..l...llll...l..',
])
add('gi', 'Gi', [
 '................',
 '................',
 '....ccADDAcc....',
 '..ccccADDAcccc..',
 '..cccccAAccccc..',
 '..cc.cAcccc.cc..',
 '..cc.Accccc.cc..',
 '..cc.cccccc.cc..',
 '.....DDDDDD.....',
 '.....ccDDcc.....',
 '.....cDccDc.....',
 '.....cccccc.....',
])

# ---------------- legs / feet / hands ----------------
add('trousers', 'Trousers', [
 '................',
 '................',
 '....DDDDDDDD....',
 '....ccccccccc...',
 '....ccccccccc...',
 '....ccccxcccc...',
 '....cccc.cccc...',
 '....cccc.cccc...',
 '....cccc.cccc...',
 '....cccc.cccc...',
 '....cccc.cccc...',
 '....cccc.cccc...',
 '....llll.llll...',
 '................',
])
add('greaves', 'Greaves', [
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
])
add('boots', 'Boots', [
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
])
add('gloves', 'Gloves', [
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
 '................',
])
add('bracers', 'Bracers', [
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
])

# ---------------- jewellery ----------------
add('ring', 'Ring', [
 '................',
 '................',
 '................',
 '.......R........',
 '......RRr.......',
 '.....gRrqg......',
 '...ggggqgggg....',
 '..gggg...gggg...',
 '..gg.......gg...',
 '..gg.......gg...',
 '..gggg...gggg...',
 '...gggggggggg...',
 '.....gggggg.....',
 '................',
])
add('amulet', 'Necklace', [
 '................',
 '................',
 '..g.........g...',
 '..g.........g...',
 '...g.......g....',
 '...g.......g....',
 '....g.....g.....',
 '.....g...g......',
 '......ggg.......',
 '.....ggggg......',
 '....ggPpPgg.....',
 '....gPPpphg.....',
 '....ggphhgg.....',
 '.....gghgg......',
])

# ---------------- off hands ----------------
add('charm', 'Charm', [
 '................',
 '................',
 '......lll.......',
 '.....l...l......',
 '....l.....l.....',
 '....l.....l.....',
 '.....l...l......',
 '......rrr.......',
 '......rRr.......',
 '.....bbbbb......',
 '....bbnbnbb.....',
 '....bbbbbbb.....',
 '.....bbnbb......',
 '......bbb.......',
])
add('lantern', 'Lantern', [
 '................',
 '................',
 '......iii.......',
 '.....i...i......',
 '.....i...i......',
 '.....iiiii......',
 '....iiiiiii.....',
 '....iEEEeei.....',
 '....iEEEeei.....',
 '....iEEeeai.....',
 '....iEeeeai.....',
 '....iiiiiii.....',
 '.....iiiii......',
])
add('shield', 'Round shield', [
 '................',
 '................',
 '.....iiiiii.....',
 '...iiyyyyyyii...',
 '...iyyyyyyyyi...',
 '..iyyyuyyuyyyi..',
 '..iyyyuiiuyyyi..',
 '..iyyyiWiiyyyi..',
 '..iyyyiiijyyyi..',
 '..iyyyujjuyyyi..',
 '...iyyuyyuyyi...',
 '...iiyyyyyyii...',
 '.....iiiiii.....',
 '................',
])
add('tower_shield', 'Tower shield', [
 '................',
 '................',
 '....iiiiiiii....',
 '....iWIIiiij....',
 '....iIIIiiij....',
 '....iIIIiiij....',
 '....iIIIiiij....',
 '....iiiiiiii....',
 '....iIIIiiij....',
 '....iIIIiiij....',
 '....iIIIiiij....',
 '.....iIIiij.....',
 '......iiij......',
 '.......ij.......',
])
add('ward', 'Holy ward', [
 '................',
 '................',
 '....gggggggg....',
 '....gCCCGCCg....',
 '....gCCGGGcg....',
 '....gCCCGccg....',
 '....gGGGGGGg....',
 '....gCCCGccg....',
 '....gCCCGccg....',
 '.....gCCGcg.....',
 '.....gccgcg.....',
 '......gcgg......',
 '.......gg.......',
 '................',
])
add('quiver', 'Quiver', [
 '................',
 '................',
 '...RR..CC..RR...',
 '...RR..CC..RR...',
 '.....y.y..y.....',
 '......y.y.y.....',
 '.....gggggg.....',
 '.....llllll.....',
 '.....lllldl.....',
 '.....llldll.....',
 '.....lldlll.....',
 '.....llllll.....',
 '.....gggggg.....',
 '......llll......',
])
add('idol', 'Spirit idol', [
 '................',
 '................',
 '.....R...R......',
 '.....yyyyy......',
 '....yyyyyyy.....',
 '....yEuyuEy.....',
 '....yyyyyyy.....',
 '....yyuuuyy.....',
 '....yyuBuyy.....',
 '.....yyyyy......',
 '....yyyyyyy.....',
 '....yuyyyuy.....',
 '.....yyyyy......',
 '......yyy.......',
])
add('lute', 'Lute', [
 '................',
 '................',
 '..........yy....',
 '.........yuy....',
 '........yuy.....',
 '.......yuy......',
 '...yyyyuy.......',
 '..yyyyyyyy......',
 '..yyyuuyyy......',
 '..yyuuuuyy......',
 '..yyyuuyyy......',
 '..yyyyyyyy......',
 '...yyyyyy.......',
 '....yyyy........',
])
add('parry_dagger', 'Parrying dagger', [
 '................',
 '................',
 '...........Wi...',
 '..........Wi....',
 '.........Wi.....',
 '........Wi......',
 '...ii..Wi.......',
 '...i.iii........',
 '....iiiii.......',
 '.....uii.i......',
 '....yuu.ii......',
 '...yu....i......',
 '..yu............',
 '..g.............',
])
add('pendulum', 'Pendulum', [
 '................',
 '................',
 '.....ggg........',
 '......g.........',
 '......i.........',
 '.......i........',
 '.......i........',
 '........i.......',
 '........i.......',
 '.........i......',
 '........ppp.....',
 '.......pPPpp....',
 '........pPp.....',
 '.........p......',
])
add('scroll', 'Scroll', [
 '................',
 '................',
 '...........xx...',
 '..........xCcx..',
 '.........cccx...',
 '........ccccx...',
 '.......cccc.....',
 '......crrrc.....',
 '.....ccccc......',
 '....ccccc.......',
 '...xcccc........',
 '..xccc..........',
 '..xCx...........',
 '...x............',
])
