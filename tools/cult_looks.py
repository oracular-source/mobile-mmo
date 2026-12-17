"""The chapel cult's new looks, round 1 (Art 2, owner Dec 16: "a little bit more dynamic ... match Malrec a little bit more ... they're all
really similar to one another, and this would be the time"). Front views with their idles, beside Malrec. DRAFT, not in the game.

What ties them to Malrec: his soot-black cloak hanging open over a coloured robe, a lined hood with a point, trim at the edges.
A LADDER: rope (zealot) -> plain trim in their own colour -> gold only from the deacon up. So Malrec still outranks everyone.
What tells them apart is the OUTLINE, not the colour (squint test: fill them black and you can still name them):
  zealot    short ragged robe, cape, legs, sickle out           ashcaller  tall bent hood, long cloak, a live ember over his palm
  chanter   round and wide, big shoulder cape, swinging censer  mender     bent over with a hump, bandaged face, open book
  summoner  a crown of three lit candles, coal held high        deacon     tall gold-edged mitre, broad shoulders, red robe, mace
  Acolyte   tall, thin and pale, burning from the hem up
No eye anywhere on them: the eye belongs to Malrec's reveal.
  python3 tools/cult_looks.py <out folder>   -> line.png, shapes.png, lineup.gif"""
import json, os, subprocess, sys
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import dir_cult as Z

BASE = dict(Z.PAL); ORIG = json.loads(__import__('re').search(r'const REDO_PAL=(\{.*?\});?\n', Z.SRC).group(1))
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
    "..........kkk..........", ".........kyYyk.........", "........kyBYBok........", ".......kyBBYBBok.......", ".......kyBBYBBok.......", ".......kyyyYyyok.......",
    "......kCfffffffbk......", "......kBffefeffbk......", "......kBfffffffbk......", "....kkCBbfffffbBbkk....", "..kkCCBBByyYyyBBBbbkk..", ".kCCBBBBBByYyBBBBBBbbk.",
    ".kCBBBBBByRYRyBBBBBBbk.", ".kyyyyyyyRRYRRyyyyyyyk.", "..kBBBbkyRRYRRykbBBbk..", "..kCBBbkyRrYRRykBBBbk..", "..kCBBkyRRrYrRRykBBbk..", "..kkskkyRRrYrRRykkskk..",
    "...kkkyRRRrYrRRRykkk...", "...kCByRRRrYrRRRyBbk...", "..kCBByRRrRYRrRRyBBbk..", "..kCByRRRrRYRrRRRyBbk..", "..kByyyyyyyyyyyyyyybk..", "...kkkkuukkkkkuukkkk...",
    ".......kk.....kk......."]
LOOK['acolyte'] = [
    "........kkkk.......", ".......kHaaak......", "......kHaaaadk.....", "......kHaaaadk.....", ".....kHaaaaaddk....", ".....kHafffffdk....",
    ".....kHfefefddk....", ".....kaafffadk.....", ".....kHaaaadk......", "....kHaaaaaadk.....", "...kHaabbbbaadk....", "...kHakbgbbkadk....",
    "...kHakbbgbkadk....", "...kHakbGbbkadk....", "...kHakbgbbkadk....", "...kkskbbgbkskk....", "....kHkbbGbkadk....", "....kHkbgbbkadk....",
    "...kHakbbgbbkadk...", "...kHakbgbbbkadk...", "..kHaakbbgbbkaadk..", "..kHazkbgbGbkzadk..", ".kzazZkbbgbbkzazdk.", ".zZzkzzZkbbkzzZkzzZ",
    "Z.z.Zz.zZ.Zz.zZ.z.Z", "..Z...z...Z...z...."]
GOLD = dict(y='#c9a227', Y='#f0d070', o='#7a5a1a')
EXTRA = {'ashcaller': dict(a='#6a666c', H='#98929a', d='#45434b', t='#b0562c'), 'chanter': dict(a='#48427a', H='#6e66a6', d='#2c2850', t='#9a94b4'),
         'mender': dict(a='#56704e', H='#82a074', d='#374a34', t='#86987a', w='#d8cfb8', W='#a89c84', B='#33342c', b='#1c1d18', C='#50523f'),
         'summoner': dict(a='#8a4a1e', H='#c07038', d='#5a2c0e', t='#c07038', y='#8a6a34', w='#e8e0c8', e='#ffb060'),
         'deacon': dict(R='#7a1c22', r='#521218', **GOLD), 'acolyte': dict(a='#96918c', H='#cec6bc', d='#67645f', e='#ffb060', b='#1a1012')}
PALS = {k: {**BASE, **{q: ORIG[k][q] for q in 'sfe'}, **EXTRA[k]} for k in LOOK}
for p in PALS.values(): p.update(m=p['a'], D=p['d'])            # sleeves and hems in their own robe's colour
W, H_, GY = 44, 42, 38                     # each figure's box; GY = ground row
EMB = ["..G..", ".gG..", ".gGg.", "gGGg.", ".gg.."], [".G...", "..Gg.", ".gGg.", ".gGGg", "..gg."]
CENS = [".nnn.", "ngGgn", "ngGgn", ".nnn."]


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
    rows = LOOK[k]; h = len(rows); dn = int(i in (3, 4, 5, 6, 7, 8)); w = len(rows[0]); px = {}; f = i // 2 % 2
    if k == 'acolyte':                                 # the smoke crawls up and away, the cracks glow in turn
        rows = [(''.join({'g': 'Gg'[(y + i // 2) % 3 > 0]}.get(c, c) for c in r)) for y, r in enumerate(rows)]
        rows = rows[:h - 3] + [rows[q][i // 3 % 4:] + rows[q][:i // 3 % 4] for q in range(h - 3, h)]
    if k == 'summoner': rows = [r.replace('G', '1').replace('g', '2').replace('1', 'gG'[(y + f) % 2]).replace('2', 'Gg'[(y + f) % 2]) for y, r in enumerate(rows)]
    px.update(grid(breathe(rows, h - 6) if dn else rows, w)); T = -h + 1 + dn
    if k == 'ashcaller':                               # the ember floats over his open palm and bobs, a spark leaves it
        px.update(arm((-5, T + 13), (-10, T + 14), (-11, T + 12))); b = (0, 0, 1, 1, 0, 0)[i // 2]
        px.update(rim(stamp(EMB[f], -14, T + 5 - b)))
        if i % 6 < 4: px[(-11 + f, T + 2 - i % 6)] = 'G'
    if k == 'chanter':                                 # the censer swings on its long chain and trails smoke
        sw = (0, 1, 2, 3, 3, 2, 0, -1, -2, -2, -1, 0)[i]; hx, hy = -6, T + 14; cx, cy = hx - 5 - sw, hy + 2 - abs(sw) // 3
        px.update(arm((-5, T + 12), (hx, hy))); ch = {q: 'c' for q in Z.line((hx, hy + 1), (cx, cy))}; px.update(ch); px.update(rim(stamp(CENS, cx - 2, cy + 1)))
        for j in range(3): px[(cx + (1, 2, 1)[j] + sw // 2, cy - 1 - j * 2 - i % 2)] = 'Zzz'[j]
    if k == 'mender':                                  # reads from an open book; a page turns
        px.update(arm((-5, T + 11), (-9, T + 13)))
        px.update(rim(stamp(["wwWww", "wWwWw", "ooooo"] if i not in (5, 6) else ["w.W..", "wWwWw", "ooooo"], -13, T + 10)))
    if k == 'summoner':                                # a live coal held high
        px.update(arm((-5, T + 12), (-10, T + 10), (-11, T + 6))); px.update(rim(stamp(EMB[1 - f], -13, T)))
    if k == 'deacon':                                  # leans on his mace, its head by his shoulder
        mx = -11; shaft = {(mx, y): 'o' for y in range(T + 8, 0)}; px.update(rim(shaft)); px.update(rim(stamp(["..Y..", ".LlL.", "LlllL", "LlllL", ".LlL."], mx - 2, T + 3)))
        px[(mx, T + 17)] = px[(mx + 1, T + 17)] = 's'
    return {(x + W // 2 + 4, y + GY): c for (x, y), c in px.items()}


def zealot(i):
    c = Z.VIEWS['s']['idle'][i * len(Z.IDLE) // 12]; return {(x - Z.OX - Z.MID + W // 2 + 4, y - Z.OY - Z.GROUND + GY): ch for y, r in enumerate(c) for x, ch in enumerate(r) if ch != '.'}


MAL = json.loads(subprocess.run(['node', '-e', "const s=require('fs').readFileSync(process.argv[1],'utf8');console.log(JSON.stringify(new Function(s+';return MALREC_BODY')()))", os.path.join(HERE, '..', 'js', 'data', 'malrec.js')], capture_output=True, text=True).stdout)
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
