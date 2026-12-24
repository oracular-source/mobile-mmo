"""CHAPELPROPS1 (Art 2, Dec 23): what the cult left in the chapel yard, as pixel pictures at true size. Run from the repo root:
python3 tools/chap3/draw.py -> js/data/chap3props.js (read by js/chap3.js) and /tmp/chap3-sheet.png (6x, to look at).
(0,0) of every picture = its footprint's top-left. No black outlines: edges are each material's own darkest shade; light from the top left."""
import sys, os, math, random
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
import picdata
from PIL import Image
def H(h, a=255): return (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), a)
class P:
    def __init__(s): s.d = {}
    def px(s, x, y, c):
        if c: s.d[(int(x), int(y))] = H(c) if isinstance(c, str) else c
    def rect(s, x, y, w, h, c):
        for j in range(h):
            for i in range(w): s.px(x + i, y + j, c)
    def art(s, x, y, pal, rows):
        for j, r in enumerate(rows):
            for i, ch in enumerate(r):
                if ch in pal: s.px(x + i, y + j, pal[ch])
    def shade(s, x, y, a=0.35):   # a shadow lying on the ground: only where nothing is drawn yet
        if (int(x), int(y)) not in s.d: s.d[(int(x), int(y))] = (8, 7, 14, int(a * 255))
    def ell(s, cx, cy, rx, ry, a):
        for y in range(int(cy - ry), int(cy + ry) + 1):
            for x in range(int(cx - rx), int(cx + rx) + 1):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1: s.shade(x, y, a)
def dark(c, k): c = H(c); return tuple(int(v * k) for v in c[:3]) + (255,)
WOOD = {'k': '#2a1f18', 'd': '#46332433'[:7], 'm': '#5f4632', 'l': '#7d5f44'}
WAX = {'w': '#d8cfae', 'v': '#b3a685', 'u': '#857a62', 'k': '#1c181a'}

def pole(p, x, y0, y1):
    for y in range(y0, y1 + 1): p.px(x, y, WOOD['l']); p.px(x + 1, y, WOOD['d'] if y % 7 else WOOD['k'])
    p.px(x, y0, '#94745a'); p.px(x - 1, y1, '#2c2a28'); p.px(x + 2, y1, '#2c2a28')   # earth heaped at its foot

# ---------- the prayer ring: five straw mats in an arc, open toward the chapel door (east), burnt-down candles before each ----------
def mat(p, x, y, seed, skew=0):
    r = random.Random(seed); st = ['#7b6c4c', '#6d5f43', '#756749']
    for j in range(9):
        o = round(skew * (j - 4) / 4)
        for i in range(14):
            c = st[(i // 2 + (j // 2)) % 3]                                  # plaited straw: short blocks, offset each course
            if j == 0: c = '#92825d'
            if j == 8: c = '#3d3425'
            if i in (0, 13): c = '#6a332c' if j < 8 else '#3c1f1d'           # bound ends in the cult's dull red
            if i in (1, 12) and 0 < j < 8: c = '#54291f' if j % 2 else '#60302a'
            if (j in (2, 3) or j in (5, 6)) and 5 <= i <= 8: c = '#51462f' if (j in (2, 5)) else '#5c5038'   # two hollows worn by knees
            if j == 0 and i in (0, 13): continue
            p.px(x + i + o, y + j, c)
        if r.random() < 0.35: p.px(x + 14 + o, y + j, '#6d5f43')               # a loose straw
    for i in range(1, 15): p.shade(x + i, y + 9, 0.35)
def stub(p, x, y, big=0):   # a candle burnt right down: a puddle of wax, a low stump, a black wick
    if big:
        p.art(x - 4, y - 4, WAX, ['....k....', '..k.wv...', '..wvwv.k.', '.wwvwvwv.', 'vwwwwwwwv', 'uvvwvvvuu', '..uuuuu..'])
    else:
        p.art(x - 2, y - 2, WAX, ['..k..', '.wv..', 'wwwv.', 'uvvvu', '.uuu.'])
def prayer_ring():
    p = P()
    # the cult's ring, daubed on the ground in front of the mats, scuffed
    r = random.Random(4)
    for a in range(0, 360, 2):
        if r.random() < 0.2: continue
        x, y = 55 + 13 * math.cos(math.radians(a)), 29 + 8 * math.sin(math.radians(a))
        p.px(round(x), round(y), '#6a2a27' if r.random() < 0.7 else '#4e2321')
    for x, y, s, k in ((34, 1, 1, 1), (15, 10, 2, 0), (8, 24, 3, 0), (14, 39, 4, -1), (34, 48, 5, 1)): mat(p, x, y, s, k)
    for x, y in ((53, 6), (34, 15), (27, 29), (33, 43), (53, 53)): stub(p, x, y)
    stub(p, 55, 29, 1); stub(p, 62, 32); stub(p, 48, 26)
    return p
# ---------- the eye, half painted on the wall's face, and its bucket ----------
def painted_eye():
    p = P(); pal = {'r': '#8e2f2a', 'd': '#5c1f22', 'w': '#a3a0a6', 'v': '#84828c', 'k': '#1a151c', 'c': '#b9b6bd', 'R': '#a83c34'}
    p.art(4, 5, pal, [
        '......rrrRrr.c..........',
        '...rrRwwrrrrw..c.c......',
        '.rrwwwwrkkkrw......c.c..',
        'rRwwwwwrkkkkr.........c.',
        '.rrvwwwrkkkr.........c..',
        '...rrvvwrrr......c.c....',
        '.....rrrrRr..c.c........',
        '......d....r............',
        '......r.................',
        '..........d.............'][:9])
    return p
def paint_bucket():
    p = P(); p.ell(8, 12, 7, 2, 0.35)
    pal = {'k': '#2a1f18', 'd': '#46332a', 'm': '#5f4632', 'l': '#7d5f44', 'i': '#4a4e5a', 'I': '#70747f', 'r': '#8e2f2a', 'R': '#b04a3e', 'q': '#5c1f22', 'b': '#a39a80'}
    p.art(3, 1, pal, [
        '........b.', '.......l..', '..lllll...', '.lrRRlrl..', '.lqrrrqd..', '.lllllld..', '.IiiiiiI..', '.lmmdmdk..', '.lrmdmdk..', '.IiiiiiI..', '..mmddk...'])
    for x, y, c in ((1, 5, '#6a2a27'), (2, 5, '#8e2f2a'), (13, 9, '#6a2a27'), (12, 13, '#7a2b28'), (13, 13, '#7a2b28'), (-1, 8, '#6a2a27')): p.px(x, y, c)
    return p
# ---------- the sleeping corner: three bedrolls side by side, heads to the wall, under a torn canvas on two poles ----------
def roll(p, x, y, w, L, c, seed, back=0):   # c: light, mid, dark, darkest of the blanket
    r = random.Random(seed)
    for j in range(L):
        for i in range(w):
            if (i in (0, w - 1)) and j in (0, L - 1): continue
            if j < 6:   # sack pillow, a dent where the head lay
                col = '#a39676' if j == 0 or i == 0 else '#5c5340' if j == 5 or i == w - 1 else '#7a6e55' if 4 <= i <= w - 4 and 2 <= j <= 3 else '#8f8367'
            elif j < 8 + back: col = c[0] if j == 6 else '#8b7f68' if back and j < 7 + back else c[1]   # the turned-back fold
            else:
                col = c[1]
                if i == 0: col = c[0]
                if i >= w - 2: col = c[2]
                f = math.sin(j * 0.55 + i * 0.7 + seed)                                                # folds where someone lay
                if f > 0.86: col = c[0]
                elif f < -0.8: col = c[2]
                if L - 6 <= j <= L - 5: col = '#8f8367' if i < w - 2 else '#6b604a'                      # one pale stripe
                if j == L - 1: col = c[3]
            p.px(x + i + (1 if back and j > L - 5 else 0), y + j, col)
    for i in range(1, w + 1): p.shade(x + i, y + L, 0.35)
    for j in range(3, L + 1): p.shade(x + w, y + j, 0.3)
RED, GREY, VIO = ('#84523f', '#6a4234', '#4f3128', '#32201c'), ('#66625e', '#514e4c', '#3d3b3b', '#282728'), ('#5b526c', '#474058', '#352f43', '#221f2c')
PX = (-4, 51); FOOT = 22      # the two poles
def sleep_rolls():
    p = P()
    roll(p, 1, 3, 12, 21, RED, 1); roll(p, 17, 5, 12, 21, GREY, 2, 2); roll(p, 34, 3, 12, 21, VIO, 3)
    boots = {'l': '#6a4e38', 'm': '#4a3526', 'k': '#2a1e17'}
    p.art(30, 22, boots, ['.l.l', 'lmlm', 'kkkk'])                                                       # a pair of boots by the middle one
    p.art(13, 17, {'l': '#8a7252', 'm': '#5f4a34', 'k': '#33271d', 's': '#29211b'}, ['.ll.', 'lssm', 'kmmk', '.kk.'][:4])   # a wooden bowl
    # deep shade under the canvas, softer toward its front
    for y in range(-2, 18):
        k = 0.42 if y < 9 else 0.3 if y < 13 else 0.16
        for x in range(-3 + (y > 12) * 2, 52 - (y > 12) * 2):
            q = p.d.get((x, y))
            if q is None: p.d[(x, y)] = (8, 7, 14, int(k * 255))
            elif q[3] == 255: p.d[(x, y)] = tuple(int(v * (1 - k * 0.85)) for v in q[:3]) + (255,)
    return p
def torn_canvas():
    p = P(); C = ['#7c705a', '#6b604d', '#5a5041', '#463e33', '#312b25']   # light to dark
    for x in PX: pole(p, x, -2, FOOT)
    rag = random.Random(12); hem = [0] * 80
    for i in range(80): hem[i] = max(0, min(5, (hem[i - 1] if i else 2) + rag.choice((-1, 0, 0, 1))))
    for x in range(PX[0] - 2, PX[1] + 4):
        u = (x - PX[0]) / (PX[1] - PX[0]); sag = 4 * math.sin(max(0, min(1, u)) * math.pi)
        tie = min(abs(((u * 3) % 1) - 0), abs(1 - ((u * 3) % 1)))            # held at four points along the wall's top, it dips between
        y0 = -15 + 2.2 * min(1, tie * 3); y1 = -4 + sag * 0.8                         # back edge, front edge
        for y in range(round(y0), round(y1) + 1):
            v = (y - y0) / (y1 - y0)
            fold = math.sin(u * 19 + v * 1.6) * 0.5 + math.sin(u * 7.3 - v * 2.2 + 1) * 0.6 - sag * 0.08 * v
            c = C[0] if fold > 0.62 else C[1] if fold > -0.15 else C[2] if fold > -0.75 else C[3]
            if y == round(y0): c = C[0]
            p.px(x, y, c)
        h = 3 + hem[x + 10] // 2 + (2 if 18 < x < 23 else 0)
        for k in range(1, h + 1): p.px(x, round(y1) + k, C[2] if k == 1 else C[3] if k < h else C[4])   # the front edge hangs down, ragged
    # torn: a long rip with the sheet's dark edge round it (what lies under shows through), and a patch sewn on
    rip = {(27, -9): 2, (28, -8): 4, (29, -7): 6, (30, -7): 7, (31, -6): 8, (32, -5): 7, (33, -4): 6, (34, -2): 4, (35, -1): 2}
    hole = set((x, y + k) for (x, y), n in rip.items() for k in range(n))
    for x, y in hole:
        p.d.pop((x, y), None)
        for dx, dy in ((-1, 0), (1, 0), (0, 1), (0, -1)):
            if (x + dx, y + dy) not in hole and p.d.get((x + dx, y + dy)): p.px(x + dx, y + dy, C[0] if dy == 1 or dx == 1 else C[4])
    p.rect(9, -10, 7, 6, '#5f4a40'); p.rect(9, -10, 7, 1, '#775e50'); p.rect(9, -5, 7, 1, '#40322c')
    for i in range(0, 7, 2): p.px(9 + i, -11, '#9a8d72'); p.px(9 + i, -4, '#9a8d72')
    for x in PX: p.px(x, -3, '#94745a'); p.px(x + 1, -3, WOOD['m']); p.px(x, -2, '#a39676'); p.px(x + 1, -2, '#a39676')   # poles poke through, lashed
    return p
def canvas_pole(x):
    p = P(); pole(p, x, 4, FOOT); return p
# ---------- robes drying: three of the cult's robes pegged on a line between two poles ----------
LX = (3, 74); LFOOT = 31
def robe(p, x, y, c, seed, w=13, L=20):   # c: light, mid, dark, darkest, lining
    r = random.Random(seed)
    for j in range(L):
        half = 6 if j < 4 else 5 if j < 6 else 4.4 + j * 0.12
        for i in range(-7, 8):
            if abs(i) > half: continue
            f = math.sin(i * 1.25 + j * 0.06 + seed)
            col = c[0] if f > 0.6 else c[1] if f > -0.25 else c[2]
            if i <= -half + 1: col = c[0]
            if i >= half - 1: col = c[3]
            if j == L - 1 and (i + seed) % 3 == 0: continue               # frayed, still wet and dark at the hem
            if j > L - 5: col = c[3] if col in (c[2], c[3]) else c[2]
            if j == 9 and abs(i) < half - 1: col = '#8a7a58' if i % 3 else '#5f5238'   # the rope belt left in its loops
            p.px(x + i, y + j, col)
    for s in (-1, 1):                                                    # sleeves hang straight down from the pegs
        for j in range(11):
            for i in range(3):
                X = x + s * (6 + i) - (0 if s > 0 else 0); col = c[0] if (i == 0) == (s > 0) and s < 0 else c[1] if i < 2 else c[2 if s < 0 else 3]
                if j == 10: col = c[3]
                p.px(X, y + j - (1 if i == 2 else 0) + 1, col)
        p.px(x + s * 7, y - 1, '#b8926a'); p.px(x + s * 7, y, '#76563c')   # pegs
    for j, hw in enumerate((2, 3, 3, 3, 2, 1)):                            # the hood, fallen forward, its dark lining showing
        for i in range(-hw, hw + 1): p.px(x + i, y + j, c[0] if i == -hw or j == 0 else c[4] if abs(i) < hw and 1 <= j <= 3 else c[2])
def robe_line():
    p = P()
    for x in LX: pole(p, x, 0, LFOOT)
    rope = lambda x: 3 + 4 * math.sin((x - LX[0]) / (LX[1] - LX[0]) * math.pi)
    for x in range(LX[0] + 1, LX[1] + 1): p.px(x, round(rope(x)), '#8a7a58'); p.px(x, round(rope(x)) + 1, '#4a3f2c') if x % 2 else None
    R1 = ('#8a4334', '#6e3228', '#51241f', '#351816', '#1c0f10'); R2 = ('#77747a', '#5e5b62', '#48464d', '#312f36', '#19181c'); R3 = ('#665a86', '#50466c', '#3c3452', '#28233a', '#16131f')
    robe(p, 17, round(rope(17)) + 1, R1, 1); robe(p, 37, round(rope(37)) + 1, R2, 2, L=21); robe(p, 57, round(rope(57)) + 1, R3, 3, L=19)
    for cx, w in ((18, 7), (38, 7), (58, 7), (4, 3), (75, 3)): p.ell(cx, LFOOT, w, 2, 0.32)
    return p
def line_pole(x):
    p = P(); pole(p, x, 0, LFOOT); return p

PICS = {'prayer_ring': prayer_ring(), 'painted_eye': painted_eye(), 'paint_bucket': paint_bucket(), 'sleep_rolls': sleep_rolls(), 'torn_canvas': torn_canvas(),
        'canvas_pole0': canvas_pole(PX[0]), 'canvas_pole1': canvas_pole(PX[1]), 'robe_line': robe_line(), 'line_pole0': line_pole(LX[0]), 'line_pole1': line_pole(LX[1])}
if __name__ == '__main__':
    open('js/data/chap3props.js', 'w').write(picdata.js('CHAP3PROPS', {k: picdata.encode(v.d) for k, v in PICS.items()}, "The chapel cult's leavings (CHAPELPROPS1): written by tools/chap3/draw.py. Do not edit by hand."))
    im = Image.new('RGBA', (290, 90), '#333236'); at = {'prayer_ring': (4, 8), 'painted_eye': (75, 0), 'paint_bucket': (85, 18), 'sleep_rolls': (118, 22), 'torn_canvas': (118, 22), 'robe_line': (190, 10)}
    def put(k, ox, oy):
        for (x, y), c in PICS[k].d.items():
            X, Y = x + ox, y + oy
            if 0 <= X < im.width and 0 <= Y < im.height:
                b = im.getpixel((X, Y)); a = c[3] / 255; im.putpixel((X, Y), tuple(int(b[i] * (1 - a) + c[i] * a) for i in range(3)) + (255,))
    for k, (x, y) in at.items(): put(k, x, y)
    put('sleep_rolls', 80, 55) ; im.resize((im.width * 6, im.height * 6), 0).save('/tmp/chap3-sheet.png')
