"""The chapel cult's new looks, round 1 (Art 2, owner Dec 16: "a little bit more dynamic ... match Malrec a little bit more ... they're all
really similar to one another, and this would be the time"). Front views with their idles, beside Malrec. DRAFT, not in the game.

What ties them to Malrec: his soot-black cloak hanging open over a coloured robe, a lined hood with a point, trim at the edges.
A LADDER: rope (zealot) -> plain trim in their own colour -> gold only from the deacon up. So Malrec still outranks everyone.
What tells them apart is the OUTLINE, not the colour (squint test: fill them black and you can still name them):
  zealot    short ragged robe, cape, legs, sickle out           ashcaller  tall bent hood, long cloak, a live ember over his palm
  chanter   round and wide, big shoulder cape, swinging censer  mender     bent over with a hump, bandaged face, flask of green light
  summoner  a crown of three lit candles, making a wisp           deacon     tall gold-edged mitre, plain dark cassock, stole, scepter
  Acolyte   pale and plain, a great bowl of ash
ROUND 2 (owner, Dec 16 18:13): the censer and the mender's book didn't read (a 5 px book is just a box): the censer hangs clear of him at
twice the size with smoke, the mender holds a lit flask. Two torches was one too many: the ashcaller whirls ash, the summoner has wisps.
The deacon was "too samey" with Malrec: he keeps the hat, loses the gold-trimmed cloak and red robe, and the pole is a short scepter.
No eye anywhere on them: the eye belongs to Malrec's reveal.
  python3 tools/cult_looks.py <out folder>   -> line.png, shapes.png, lineup.gif"""
import json, math, os, subprocess, sys
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import dir_cult as Z

BASE = dict(Z.PAL); ORIG = {'ashcaller': {'s': '#a89c8c', 'f': '#100c0e', 'e': '#ff4a30'}, 'chanter': {'s': '#a89c8c', 'f': '#100c0e', 'e': '#ff4a30'}, 'mender': {'s': '#a89c8c', 'f': '#100c0e', 'e': '#ff4a30'}, 'summoner': {'s': '#a89c8c', 'f': '#100c0e', 'e': '#ffb060'}, 'deacon': {'s': '#a89c8c', 'f': '#100c0e', 'e': '#ff4a30'}, 'acolyte': {'s': '#a89c8c', 'f': '#100c0e', 'e': '#ffb060'}}
LOOK = {}
LOOK['ashcaller'] = [
    "..........kk.......", ".........kCk.......", "........kCBk.......", "........kCBbk......", ".......kCBBbk......", "......kCBBBbk......",
    ".....kCtttttbk.....", ".....kBfefefbk.....", ".....kBfffffbk.....", ".....kbtffftbk.....", "....kCBBtttBBbk....", "...kCBBaaHaaBBbk...",
    "..kCBBkaaHaadkBbk..", "..kCBkaaaHaaadkbk..", "..kBBktttttttbkbk..", ".kCBBkHaaaaadkBbk..", ".kCBbkHaadaadkBBbk.", ".kCBbkHaadaadkBBbk.",
    ".kBBkHaaadaaadkBbk.", "kCBbkHaadaaadadkBbk", "kCBbkHaadaaadadkBbk", "kBzkzHzaZazaZzdzkbk", ".kkZkkzkkzkZkkzkkk.", ".....kk.....kk....."]
LOOK['chanter'] = [
    "......kkkkkkk......", ".....kCCBBBBbk.....", "....kCBtttttBbk....", "....kBtffffftbk....", "....kBtfefeftbk....", "....kBbtffftbbk....",
    "..kkCBBbtttbBBbkk..", ".kCCBBBBBtBBBBBbbk.", ".kCBBBBBBtBBBBBBbk.", ".kCBBBBBtttBBBBBbk.", ".kbtttttbtbtttttbk.", "..kkHaakktkkaadkk..",
    "..kHaadkaaakdaadk..", "..kHaadkaaakdaadk..", "..kkssdkrrrkdsskk..", "...kkkHaaaaadkkk...", "...kHaadaaadaadk...", "...kHaadaaadaadk...",
    "..kHaadaaaaadaadk..", "..kDddDddddDdddDk..", "...kkkuukkkuukkk...", "......kk...kk......"]
LOOK['mender'] = [
    "........kkkkkk.....", ".....kkkCBBBBbk....", "....kCBBCCBBBBbk...", "...kCtttttBBBBBbk..", "...ktwwwwwtBBBBbk..", "...ktwewewtBBBBBbk.",
    "...ktwwwwwtBBBBBbk.", "...kBtwWwtBBBBBBbk.", "...kkBtttBBBBBBBbk.", "..kCBBBBBBBBaaBBbk.", "..kCBkHaaaaaaadkBbk", "..kkskHaaaaaaadkBbk",
    "...kkkwWwWwWwWwkbbk", "....kHaaaaaaaadkBbk", "....kHaadaaadadkbbk", "...kHaaadaaadaadkbk", "...kHaadaaaadaadkkk", "...kDddDddddDddDk..",
    "....kkuukkkkuukk...", "......kk....kk....."]
LOOK['summoner'] = [
    "......g..G..g......", ".....kGkkGkkGk.....", ".....kwkkwkkwk.....", ".....kwkkwkkwk.....", ".....kyyyyyyyk.....", ".....kCBBBBBbk.....",
    ".....kCtttttbk.....", ".....kBfefefbk.....", ".....kBfffffbk.....", "....kCBtffftBbk....", "...kCBBBtttBBBbk...", "..kCBBaaaHaaaBBbk..",
    "..kCBBkaaHaadkBbk..", "..kCBkaaaHaaadkbk..", "..kBBkrrrrrrrdkbk..", ".kCBBkHaaaaadkBbk..", ".kCBbkHaadaadkBBbk.", ".kCBbkHaadaadkBBbk.",
    ".kBBkHaaadaaadkBbk.", "kCBbkHaadaaadadkBbk", "kCBbkHaadaaadadkBbk", "kBbkyyyyyyyyyyykbbk", ".kkkkkuukkkuukkkkk.", "......kk...kk......"]
LOOK['deacon'] = [
    "..........kkk..........", ".........kyYyk.........", "........kyBYBok........", ".......kyBBYBBok.......", ".......kyBBYBBok.......", ".......kyyyYyyok.......", ".......kfffffffk.......", ".......kffefeffk.......", ".......kkfffffkk.......", "......kCBkfffkBbk......", ".....kCBBbkkkbBBbk.....", "....kCBBBwWdwWBBBbk....", "....kCBkawWdwWakBbk....", "....kkkHawWdwWadkbk....", ".....kkHawWdwWadkkk....", ".....kkrrrrrrrrrssk....", ".....kHaawWdwWaadk.....", ".....kHaawWdwWaadk.....", "....kHaaawWdwWaaadk....", "....kHadawWdwWadadk....", "....kHadayYdyYadadk....", "...kHaadaaadaaadaadk...", "...kDddDdddDdddDddDk...", "...kkkkuukkkkkuukkkk...", ".......kk.....kk......."]
# The Acolyte, round 3 (owner, Dec 16 18:18: "I didn't really get why there was a hole in the robe with fire ... is he made of embers? ... I don't
# really like the design either"): one idea you can name, no fire inside him. A = a monk with a branding iron (he is the one who burns a
# ring under your feet, Ember Brand), B = an empty robe trailing off into smoke, C = a monk spilling ash from a burial urn.
ACO = {}
ACO['A'] = ACO['C'] = [
    "........kkk........", ".......kHaak.......", "......kHaaadk......", ".....kHaaaaadk.....", ".....kHdddddak.....", ".....kafefefdk.....", ".....kafffffdk.....", ".....kdafffadk.....", "....kBBCdddBBbk....", "...kCBBBBBBBBBbk...", "...kbkBbkBkbBkbk...", "....kHaaaaaaadk....", "....kHaaaaaaadk....", "....kHrrrrrrrdk....", "....kHaaadaaadk....", "....kHaaadaaadk....", "....kHaadadaadk....", "....kHaadadaadk....", "...kHaaadadaaadk...", "...kHaaadadaaadk...", "...kHaadaaadaadk...", "...kDddDdddDddDk...", "....kkuukkkuukk....", "......kk...kk......"]
ACO['B'] = [
    "........kkk........", ".......kHaak.......", "......kHaaadk......", ".....kHaaaaadk.....", ".....kHfffffak.....", ".....kafefefdk.....", ".....kafffffdk.....", ".....kdfffffdk.....", "...kkHaadddaadkk...", "..kHaaaaaaaaaaadk..", ".kHaadkaaaaaakaadk.", ".kHadkkHaaaadkkadk.", ".kdddk.kHaadk.kdddk", ".kZkzk.kHaadk.kzkZk", "..Z.z...kaadk..z.Z.", ".......kaaadk......", "......kHaadk.......", ".....kaadZk........", "....kdaZzk.........", ".....ZzZz.Z........", "...zZ.Zz.z.........", "..z..z..Z.........."]
ACO['D'] = ACO['A']; ACO['E'] = [
    "........kkk........", ".......kHaak.......", "......kHaaadk......", ".....kHaaaaadk.....", ".....kHdddddak.....", ".....kafefefdk.....", ".....kafffffdk.....", ".....kdafffadk.....", "....kBBCdddBBbk....", "...kCBBBBBBBBBbk...", "...kbkBbkBkbBkbk...", "....kHaaaaaaadk....", "....kHrrrrrrrdk....", "....kHaaadaaadk....", "....kHaadadaadk....", "...kHaaadadaaadk...", "...kHaaadadaaadk...", "...kHaadaaadaadk...", "...kDddDdddDddDk...", "....kkuukkkuukk....", "......kk...kk......"]
# Round 4 (owner, Dec 16 18:31: "the bowl of ash is the better direction", the iron "doesn't really make sense"): D = the bowl hugged in front, he
# scoops a fistful and throws it; E = carries the bowl over his head, ash pouring off the rim all round him like a veil.
LOOK['acolyte'] = ACO['A']
GOLD = dict(y='#c9a227', Y='#f0d070', o='#7a5a1a')
EXTRA = {'ashcaller': dict(a='#6a666c', H='#98929a', d='#45434b', t='#b0562c'), 'chanter': dict(a='#48427a', H='#6e66a6', d='#2c2850', t='#9a94b4'),
         'mender': dict(a='#56704e', H='#82a074', d='#374a34', t='#86987a', w='#d8cfb8', W='#a89c84', j='#58d878', J='#d8ffe0', B='#33342c', b='#1c1d18', C='#50523f'),
         'summoner': dict(F='#ffd070', a='#8a4a1e', H='#c07038', d='#5a2c0e', t='#c07038', y='#8a6a34', w='#e8e0c8', e='#ffb060'),
         'deacon': dict(a='#56202a', H='#823c44', d='#34121a', w='#cfc4aa', W='#988c74', r='#7a5a2a', **GOLD), 'acolyte': dict(D='#2e2a2a', a='#96918c', H='#cec6bc', d='#67645f', e='#ffb060', b='#1a1012')}
PALS = {k: {**BASE, **{q: ORIG[k][q] for q in 'sfe'}, **EXTRA[k]} for k in LOOK}
for p in PALS.values(): p.update(m=p['a'], D=p['d'])            # sleeves and hems in their own robe's colour
W, H_, GY = 44, 42, 38                     # each figure's box; GY = ground row
EMB = ["..G..", ".gG..", ".gGg.", "gGGg.", ".gg.."], [".G...", "..Gg.", ".gGg.", ".gGGg", "..gg."]
CENS = ["...n...", "..nNn..", ".nNNNn.", "nGgGgGn", "ngGgGgn", ".nnnnn.", "..nnn.."]          # round 2: domed lid, glowing windows, foot
BELL = ["..o..", "..o..", ".nNn.", ".nNn.", ".nNn.", "nNNNn", "nnnnn"]
VIAL = [".oo.", ".ww.", "wjjw", "wJjjw"[:4], "wjjw", ".ww."]
WISP = ["..F..", ".FFF.", "FkWkF", "FWWWF", ".FFF."]
TAKE = {'chanter': 'A', 'acolyte': 'E', 'summoner': 'A'}                    # A = censer, B = handbell


def grid(rows, w): return {(x - w // 2, y - len(rows) + 1): c for y, r in enumerate(rows) for x, c in enumerate(r) if c != '.'}
def stamp(rows, x, y): return {(x + i, y + j): c for j, r in enumerate(rows) for i, c in enumerate(r) if c != '.'}
def rim(px):
    out = dict(px)
    for x, y in px:
        for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)): out.setdefault(q, 'k')
    return out


def breathe(rows, cut): return ['.' * len(rows[0])] + rows[:cut] + rows[cut + 1:]
def arm(*p): return rim(Z.sleeve(*p))


def frame(k, i):
    """One of 12 idle frames (0.16 s each): everyone breathes, and each does their own small thing."""
    rows = ACO[TAKE['acolyte']] if k == 'acolyte' else LOOK[k]; h = len(rows); dn = int(i in (3, 4, 5, 6, 7, 8)); w = len(rows[0]); px = {}; f = i // 2 % 2
    if k == 'acolyte' and TAKE[k] == 'B':              # the smoke tail streams away under him
        rows = [q if y < h - 5 else q[(i // 2 + y) % 3 // 2:] + q[:(i // 2 + y) % 3 // 2] for y, q in enumerate(rows)] + ['.' * w] * (3 + (i in (2, 3, 4, 5, 6)))
        h = len(rows); dn = 0
    if k == 'summoner': rows = [r.replace('G', '1').replace('g', '2').replace('1', 'gG'[(y + f) % 2]).replace('2', 'Gg'[(y + f) % 2]) for y, r in enumerate(rows)]
    px.update(grid(breathe(rows, h - 6) if dn else rows, w)); T = -h + 1 + dn
    ph = i / 12 * 2 * math.pi
    if k == 'ashcaller':                               # round 2: no torch; ash and embers whirl up out of his open palm
        hx, hy = -11, T + 13; px.update(arm((-5, T + 13), (-9, T + 15), (hx, hy)))
        px.update({(hx, hy - 2): 'G', (hx - 1, hy - 2): 'g', (hx + 1, hy - 2): 'g', (hx, hy - 3): 'g'})
        for n in range(22):
            up = (n / 22 + i / 12) % 1; y = hy - 3 - round(up * 15); a = up * 9 + n * 2.1; x = hx + round(math.sin(a) * (1 + up * 4.2))
            c = 'G' if up < 0.2 else 'g' if up < 0.5 else 'Z' if up < 0.8 else 'z'
            if (x, y) not in px or c in 'gG': px[(x, y)] = c
            if n % 3 == 0 and up > 0.25: px[(x + 1, y)] = 'Z' if up > 0.5 else 'g'
    if k == 'chanter':                                 # round 2: held out at arm's length so it hangs clear of him; or a handbell
        hx, hy = -13, T + 8; px.update(arm((-7, T + 10), (hx, hy)))
        if TAKE['chanter'] == 'A':
            sw = round(2.4 * math.sin(ph)); cx, cy = hx + sw, hy + 5
            for e in (-2, 0, 2): px.update({q: 'c' for q in Z.line((hx, hy + 1), (cx + e, cy + abs(e) // 2))})
            px.update(rim(stamp(CENS, cx - 3, cy)))
            for j in range(4):                         # fat puffs of smoke, rising and drifting off
                t = (j / 4 + i / 12) % 1; x, y = cx - 2 - round(t * 4 + math.sin(t * 6)), cy + 1 - round(t * 13)
                for q in ((0, 0), (1, 0), (0, 1), (1, 1)) if t < 0.6 else ((0, 0), (1, 0)): px.setdefault((x + q[0], y + q[1]), 'Z' if t < 0.45 else 'z')
        else:
            sw = (0, 1, 2, 1, 0, -1, -2, -1, 0, 0, 0, 0)[i]
            px.update(rim({(hx + x - 2 + round(sw * y / 6), hy + y): c for y, q in enumerate(BELL) for x, c in enumerate(q) if c != '.'})); px[(hx, hy)] = 's'
            px[(hx + sw * 2 // 2, hy + 8)] = 'G'
            if abs(sw) == 2:
                for y in (3, 4, 5): px[(hx - 6, hy + y)] = 'G'
    if k == 'mender':                                  # round 2: a flask of green light held out in front of him, bubbles rising
        hx, hy = -11, T + 13; px.update(arm((-5, T + 11), (-8, T + 13), (hx, hy))); px.update(rim(stamp(VIAL, hx - 2, hy - 6))); px[(hx, hy)] = px[(hx - 1, hy)] = 's'
        px[(hx - 1 + f, hy - 3)] = 'J'
        for j in range(3):
            t = (j / 3 + i / 12) % 1; px[(hx - 1 + round(math.sin(t * 7 + j) * 1.6), hy - 8 - round(t * 7))] = 'J' if t < 0.4 else 'j'
    if k == 'summoner':                                # round 3 (owner, Dec 16 18:31: the spinning fire belongs to Malrec): he makes a wisp
        big = [["..F..", ".FWF.", ".FFF."], WISP, ["...F...", "..FFF..", ".FFWFF.", "FFkWkFF", "FWWWWWF", "FFWWWFF", ".FFFFF."]]
        if TAKE[k] == 'A':                             # cupped between both raised hands it grows from a spark to a wisp, then flies up and away
            px.update(arm((-5, T + 12), (-9, T + 9), (-7, T + 3 - (i > 8)))); px.update(arm((5, T + 12), (9, T + 9), (7, T + 3 - (i > 8))))
            if i < 10:
                g = big[0] if i < 3 else big[1] if i < 6 else big[2]; y = T - 4 - len(g) - max(0, i - 8) * 4; px.update(rim(stamp(g, -(len(g[0]) // 2), y)))
            for j in range(6):                         # motes drawn in from his hands and candles
                t = (j / 6 + i / 12) % 1; sx = 1 if j % 2 else -1; px.setdefault((sx * round(11 * (1 - t)), T - 2 - round(4 * t) - j % 3), 'G' if t > 0.5 else 'g')
        else:                                          # his three candles' flames hop up as little wisps, one after another, and land again
            px.update(arm((-5, T + 12), (-9, T + 11), (-10, T + 7))); px.update(arm((5, T + 12), (9, T + 11), (10, T + 7)))
            for j, x in enumerate((-3, 0, 3)):
                t = ((i - j * 4) % 12) / 12; hop = math.sin(min(1, t * 1.6) * math.pi) if t < 0.625 else 0
                if hop > 0.05: px.update(rim(stamp(WISP, x - 2 + round((x or -1) * hop * 2), T - 4 - round(hop * 9))))
    if k == 'deacon':                                  # round 2: a short gold scepter, not a mace on a pole
        hx, hy = -10, T + 13; px.update(rim({(hx, y): 'o' for y in range(hy - 5, hy + 3)})); px.update(rim(stamp([".Y.", "yYy", "yry", "yYy", ".o."], hx - 1, hy - 10)))
        px.update(arm((-6, T + 12), (hx, hy)))
        if i in (9, 10): px[(hx, hy - 9)] = 'W'
    if k == 'acolyte' and TAKE[k] == 'A':              # the iron's ring glows white to orange and smokes
        hx, hy = -10, T + 14; px.update(rim({(hx, y): 'L' if y < hy - 1 else 'o' for y in range(T + 5, hy + 5)}))
        ring = ['.ggg.', 'g...g', 'g...g', 'g...g', '.ggg.'] if 3 < i < 9 else ['.gGg.', 'G...G', 'g...G', 'G...g', '.GgG.']
        hot = stamp(ring, hx - 2, T); px.update(rim(hot)); px.update(arm((-5, T + 12), (-7, T + 14), (hx, hy)))
        for j in range(3):
            t = (j / 3 + i / 12) % 1; px.setdefault((hx + round(math.sin(t * 6 + j) * 1.6), T - 3 - round(t * 7)), 'Z' if t < 0.5 else 'z')
        t = (i / 12) % 1; px.setdefault((hx - 3, T + 4 + round(t * 12)), 'G' if t < 0.4 else 'g')
    if k == 'acolyte' and TAKE[k] in 'DE':
        big = ['nnnnnnnnnnn', 'nNNNNNNNNnn', '.nNNNNNNnn.', '..nNNNNnn..', '...nnnnn...']; heap = ['....ZZZ....', '..ZlZZZzZ..', '.ZZZgZZZzzz']
        if TAKE[k] == 'D':                             # scoop (0-3), arm back (4-5), throw (6-8): the ash flies in an arc and settles
            by = T + 15; px.update(rim(stamp(heap, -7, by - 3))); px.update(rim(stamp(big, -7, by))); px[(4, by + 1)] = px[(4, by + 2)] = 's'
            hand = [(-5, by - 2), (-5, by - 2), (-5, by - 3), (-5, by - 3), (-9, by - 8), (-9, by - 9), (-14, by - 6), (-14, by - 5), (-13, by - 3), (-10, by - 2), (-7, by - 2), (-5, by - 2)][i]
            px.update(arm((-5, T + 11), ((-5 + hand[0]) // 2 - 1, (T + 12 + hand[1]) // 2), hand))
            if 4 <= i <= 5: px[(hand[0], hand[1] - 1)] = 'Z'; px[(hand[0] - 1, hand[1] - 1)] = 'z'
            if 6 <= i:
                a = i - 5
                for j in range(16):
                    x = -14 - round(a * (0.5 + (j * 7 % 11) * 0.22)); y = by - 7 + round((j * 5 % 7) * 0.8 - a * (0.3 + j % 3 * 0.4) + a * a * 0.4)
                    if y <= 0 and (x, y) not in px: px[(x, y)] = 'ZzlZ'[j % 4] if j % 7 else 'g'
        else:                                          # both arms up, the rim spilling on both sides
            by = T - 4
            for sx in (-1, 1): px.update(arm((sx * 5, T + 10), (sx * 8, T + 5), (sx * 5, by + 4)))
            px.update(rim(stamp(heap, -5, by - 3))); px.update(rim(stamp(big, -5, by)))
            for sx in (-1, 1):
                for j in range(3):
                    for y in range(by + 1 + j, 1):
                        if (y * 5 + j * 3 - i) % (3 + j) < 2: px.setdefault((sx * (7 + j + (y - by) // 9), y), 'Z' if (y + i + j) % 3 else 'l' if y < by + 8 else 'z')
                for j in range(5): px.setdefault((sx * (7 + j), 0), 'Z' if (j + i // 3) % 2 else 'z')
    if k == 'acolyte' and TAKE[k] == 'C':              # ash runs over the urn's lip and heaps by his feet
        for y in range(T + 13, 0): px[(-7 - (y - T > 15), y)] = 'Zz'[(y + i) % 3 == 0]; px[(-8 - (y - T > 15), y)] = 'zZ'[(y + i) % 4 == 0]
        for x, y in ((-12, 0), (-11, 0), (-10, 0), (-9, 0), (-8, 0), (-7, 0), (-6, 0), (-10, -1), (-9, -1), (-8, -1), (-7, -1)): px[(x, y)] = 'Zz'[(x + y) % 3 == 0]
        urn = ['nnnnnnn', '.nNNNn.', 'nNNNNNn', 'nNNNNnn', '.nNNnn.', '..nnn..']; px.update(rim(stamp(urn, -6, T + 12)))
        for q in ((-6, T + 15), (0, T + 16)): px[q] = 's'
    return {(x + W // 2 + 4, y + GY): c for (x, y), c in px.items()}


def zealot(i):
    c = Z.VIEWS['s']['idle'][i * len(Z.IDLE) // 12]; return {(x - Z.OX - Z.MID + W // 2 + 4, y - Z.OY - Z.GROUND + GY): ch for y, r in enumerate(c) for x, ch in enumerate(r) if ch != '.'}


MAL = json.loads(subprocess.run(['node', '-e', "const s=require('fs').readFileSync(process.argv[1],'utf8');console.log(JSON.stringify(new Function(s+';return MALREC_BODY')()))", os.path.join(HERE, 'malrec', 'old_body.js')], capture_output=True, text=True).stdout)
def malrec(i): return {(x - MAL['ax'] + W // 2, y - len(MAL['stand']) + 1 + GY): c for y, r in enumerate(MAL['stand']) for x, c in enumerate(r) if c != '.'}


def draw(im, px, pal, x0, y0, flat=False):
    for (x, y), c in px.items():
        if 0 <= x0 + x < im.width and 0 <= y0 + y < im.height: im.putpixel((x0 + x, y0 + y), (14, 12, 18) if flat else tuple(int(pal[c][j:j + 2], 16) for j in (1, 3, 5)))


ORDER = ['zealot', 'ashcaller', 'chanter', 'mender', 'summoner', 'deacon', 'acolyte', 'malrec']
def scene(i, bg=(96, 92, 100), flat=False, cols=4, show=ORDER):
    n = len(show); im = Image.new('RGB', (W * cols, H_ * ((n + cols - 1) // cols)), bg)
    for j, k in enumerate(show):
        px, pal = (zealot(i), Z.PAL) if k == 'zealot' else (malrec(i), MAL['pal']) if k == 'malrec' else (frame(k, i), PALS[k])
        draw(im, px, pal, j % cols * W, j // cols * H_, flat)
    return im


if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    for k, r in LOOK.items(): assert all(len(q) == len(r[0]) for q in r), (k, [(i, len(q)) for i, q in enumerate(r) if len(q) != len(r[0])])
    up = lambda im, k: im.resize((im.width * k, im.height * k), Image.NEAREST)
    up(scene(0), 8).save(out + '/line.png'); up(scene(0, (190, 186, 178), True), 8).save(out + '/shapes.png')
    Z.gif(out + '/lineup.gif', [up(scene(i), 8) for i in range(12)], [160] * 12)
