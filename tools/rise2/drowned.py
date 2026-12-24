"""Drowned victims, DRAFT, one view only (Art 2, Dec 23; card "Drowned victims"): two takes for the cistern's dead, front view, at
true size next to the corpse (15 x 20). Each: a standing picture, a slow idle (the body hangs and sways, water drips off the
sleeves), and a rise out of the water. Only the front view on purpose: his rule is one approved view first, then the 8.
  monk: a brother of the monastery in his soaked habit: bald crown, a wet fringe hanging over his face, sleeves longer than his
        hands, the belly swollen over the rope, pond weed over one shoulder, silt on the hem.
  villager: a drowned woman: a curtain of black hair to the chest, one eye in it, a pale clinging shift, weed round one arm."""
PAL = {'k': '#0b0a0f', 'S': '#b3bfae', 's': '#8a9a8a', 'd': '#5f7068', 'H': '#15191c', 'h': '#28302f', 'j': '#4b5a56', 'C': '#5f6152', 'c': '#474a40',
       'q': '#32352f', 'W': '#5f8f48', 'w': '#3c6336', 'm': '#6e6046', 'r': '#94875e', 'e': '#d6ecc8', 'L': '#a3a797', 'l': '#7b8278', 'Q': '#565e58', 'a': '#9fd8c0', 'A': '#4f8078'}
GW, GH = 27, 30                                  # work grid: the body's col 8 is his spine; row 27 = the ground
MONK = [".....kkkkk.......",
        "...kkSSSSskk.....",
        "..kjSSSSSSsjk....",
        ".khHSSSSsHshHk...",
        ".kHhSSSSsHhhHk...",
        ".khSqqSsqHHsHk...",
        ".kHSqeSssHHdHk...",
        ".kHSSSssshHdhk...",
        ".kHhsqqqshHkHk...",
        "..kHksqqdkkqk....",
        ".kccqqqqqqqcwwk..",
        "kcCCccqqqqcCWwqk.",
        "kcCkCCCcccCWwkqk.",
        "kcCkCCCCCccwWkcqk",
        "kccCkCCCCCcckwcqk",
        "kccqkrrrrrrkWkcqk",
        "kqcqkcCcrcqkkcqqk",
        ".kqk.kcCrccqk.kqk",
        "..k..kcccqcqk..k.",
        "....kmcqmmqmmk...",
        ".....kSsk.ksdk...",
        "......kk...kk...."]
VILL = ["......kkkkk......",
        ".....kHhjhHk.....",
        "....kHhjjhhHk....",
        "....khjhhHhHk....",
        "....khhHhHhHk....",
        "....khHsHhdHk....",
        "....khHhHeHHk....",
        "...kkhHhHdHhkk...",
        "..kSkhhHhHhHksk..",
        ".kSskhHhLHhHksdk.",
        ".kSskhHLLHhHlksk.",
        ".kSkLhHLLLHLlkwk.",
        ".kSkLLHLLLLLlkWk.",
        ".kSkLLLLLLLllkwk.",
        ".kSkLLLLLLLllkSk.",
        ".kSk.kLLLLllk.kSk",
        ".kssk.kLLlllk.kWk",
        "..kdk.kLlLlQk.kwk",
        "...k..kQLQlQk..k.",
        "......ksk.kdk....",
        ".....kSSk.kssk...",
        "......kk...kk...."]


def grid(): return [['.'] * GW for _ in range(GH)]


def put(g, rows, x, y, clip=GH):
    for j, r in enumerate(rows):
        for i, ch in enumerate(r):
            if ch != '.' and 0 <= y + j < clip and 0 <= x + i < GW: g[y + j][x + i] = ch
    return g


X0, Y0 = 4, 6                                    # where the body sits: 22 rows, its last one on row 27
SPLIT = {'monk': (9, 14), 'vill': (7, 14)}       # rows: end of the head, the waist


def pose(rows, kind, lean=0, bow=0, sag=0, y=0, clip=GH, head=None):
    """The whole body moves: the head goes furthest, the shoulders less, the feet stay. bow: the head hangs lower over the chest."""
    a, b = SPLIT[kind]; g = grid(); hl = lean if head is None else head
    put(g, rows[b:], X0, Y0 + b + y, clip)
    put(g, rows[a:b], X0 + lean, Y0 + a + sag + y, clip)
    put(g, rows[:a], X0 + hl, Y0 + sag + bow + y, clip)
    return g


def drip(g, pts):
    for x, y in pts:
        if 0 <= y < GH: g[y][x] = 'a'
    return g


DR = {'monk': ((X0 + 2, 25), (X0 + 15, 24)), 'vill': ((X0 + 4, 24), (X0 + 15, 25))}


def idle(rows, kind):
    (x1, y1), (x2, y2) = DR[kind]
    f = [drip(pose(rows, kind), [(x1, y1)]), drip(pose(rows, kind, 0, 0, 0, head=1), [(x1, y1 + 2)]), drip(pose(rows, kind, 1, 0, 1), [(x2, y2)]),
         drip(pose(rows, kind, 1, 1, 1), [(x2, y2 + 2)]), pose(rows, kind, 0, 1, 1), pose(rows, kind, 0, 0, 1, head=-1)]
    return f, [420, 220, 420, 520, 260, 320]


WL = 25                                          # the water line: two rows of him stay under when he stands


def ring(g, w, brk=0):
    """Water broken round him: a thin uneven ring, open where the body is."""
    cx = X0 + 8
    for x in range(cx - w, cx + w + 1):
        if 0 <= x < GW and (x + brk) % 4 and g[WL][x] in '.': g[WL][x] = 'A' if (x + brk) % 3 else 'a'
    for x in (cx - w + 1, cx - w + 2, cx + w - 2, cx + w - 1):
        if 0 <= x < GW and g[WL + 1][x] == '.': g[WL + 1][x] = 'A'
    return g


FAN = {'monk': ["...hH.Hhj.Hh...", "..HhjHhhHhjHhH.", ".hHhHssSshHhHh.", "...HhH.hH.Hh..."], 'vill': [".h.Hhj.hH.Hh.h.", "hHhjHhhjhHhjhHh", ".HhHhjhhHhjhHhH", "h.Hh.HhH.hH.h.H"]}


def stream(g, seed):
    """Water running off him: a few pale runs, longest under the sleeves and hair."""
    for i in range(6):
        x = X0 + 2 + (i * 5 + seed * 3) % 13
        ys = [y for y in range(WL) if g[y][x] not in '.k']
        if ys:
            y = ys[len(ys) * ((i + seed) % 3 + 1) // 4]
            for q in range(2):
                if g[min(y + q, WL - 1)][x] not in '.kH': g[min(y + q, WL - 1)][x] = 'a' if q else 'A'
    return g


def rise(rows, kind):
    f = []
    g = grid(); put(g, FAN[kind][1:3], X0 + 1, WL - 1); f.append(ring(g, 6))                        # hair spreading on the water
    g = grid(); put(g, FAN[kind], X0 + 1, WL - 2); f.append(ring(g, 9, 1))
    for y, bow, w, b in ((16, 1, 8, 2), (12, 2, 9, 0), (8, 3, 10, 1), (4, 3, 9, 2), (1, 3, 8, 0)):   # head bowed, straight up, streaming
        f.append(ring(stream(pose(rows, kind, 0, bow, 0, y, WL), y), w, b))
    f.append(ring(stream(pose(rows, kind, 0, 1, 0, 0, WL), 5), 8, 1))
    return f, [120, 110, 110, 110, 110, 120, 130, 90]
