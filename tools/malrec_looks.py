"""Brother Malrec, new looks round 1 (Art 2, owner Dec 16 18:31: "we just gave Malrec a stick ... have him bigger and just give him more flavor
... lift his roby arms up and have the fire spin around him ... a unique attack, because he is the boss"). DRAFT, not in the game.
KEPT from the approved Malrec: the soot cloak, gold trim and red robe, the pointed cowl, the one big eye, and that he is a hollow robe with
nothing inside (so: sleeves, never hands). GONE: the staff and lantern.
LESSON from Dec 6: one half-raised sleeve "didn't read". So both go all the way up, as wide as wings, with the dark inside of the cuff showing.
A = arms up, two fires circling him. B = arms folded, a wheel of candles turning behind his head. C = four sleeves, a flame over each.
  python3 tools/malrec_looks.py <out folder>"""
import math, os, sys
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import cult_looks as C

PAL = dict(C.MAL['pal'], C=C.MAL['pal']['L'], z='#6a6670', Z='#9a96a0', n='#c9a227'); rim = C.rim
HOOD = [
    "..................k..................", ".................kYk.................", "................kyYyk................", "...............kyBBByk...............",
    "..............kyCBBBByk..............", ".............kyCBBBBBByk.............", ".............kyCrrrrrByk.............", "............kyCrGPPPGrByk............",
    "............kyBVPPIPPVByk............", "............kyrGPIkIPGryk............", "............kyrGPIkIPGryk............", "............kyBVPPIPPVByk............",
    "............kyBrGPPPGrByk............", ".............kyyrrrrryyk............."]
HOOD = [r if len(r) == 37 else r for r in HOOD]
H = 38                                     # crown to floor (today 31)


def body(look=0, up=0):
    """Hood, shoulders and the long flared robe, built row by row so both sides match. look: the pupil's shift; up: the breath."""
    px = {}; top = -H + 1
    for y in range(13, H):                 # 13-17 shoulders, 18 the gold yoke, then the robe
        t = y - 18; w = (6, 9, 11, 12, 13)[y - 13] if y < 18 else 13 if t == 0 else round(10 + t * 0.42)
        for x in range(-w, w + 1):
            e = w - abs(x); fold = round(2 + max(0, t) * 0.5)
            if y < 18: c = 'C' if x < -w + 4 and e > 0 else 'b' if x > w - 3 else 'B'; c = 'y' if abs(x) == y - 12 and y > 14 else 'R' if abs(x) < y - 12 and y > 14 else c
            elif t == 0: c = 'y'
            elif y == H - 4: c = 'y'
            elif y > H - 4: c = 'R' if y == H - 3 and e > 0 else 'b'
            elif abs(x) > fold + 1: c = 'C' if x < 0 and e < 3 else 'b' if e < 2 or (abs(x) == fold + 3 and t > 4) else 'B'
            elif abs(x) == fold + 1: c = 'y'
            else: c = 'r' if abs(x) in (3, 6) and t > 3 else 'R'
            if x == 0 and 14 < y < H - 3: c = 'X' if y % 6 == 3 else 'Y'
            px[(x, top + y)] = c
    px = rim(px)
    for y, r in enumerate(HOOD):
        for i, c in enumerate(r):
            if c != '.': px[(i - 18, top + y)] = c
    for y in (8, 9, 10, 11): 
        for x in range(-4, 5):
            if px[(x, top + y)] in 'Ik': px[(x, top + y)] = 'P'
    for dx, dy, c in ((0, 8, 'I'), (0, 11, 'I'), (-1, 9, 'I'), (1, 9, 'I'), (-1, 10, 'I'), (1, 10, 'I'), (0, 9, 'k'), (0, 10, 'k')): px[(dx + look, top + dy)] = c
    if up: px = {(x, y - up if y < -8 else y): c for (x, y), c in sorted(px.items(), key=lambda q: -q[0][1])} | {(x, -8 - j): px[(x, -8)] for x in range(-20, 21) for j in range(up) if (x, -8) in px}
    return px


def poly(pts, c):
    px = {}; ys = [p[1] for p in pts]; xs = [p[0] for p in pts]
    for y in range(math.floor(min(ys)), math.ceil(max(ys)) + 1):
        for x in range(math.floor(min(xs)), math.ceil(max(xs)) + 1):
            ins = False
            for (x1, y1), (x2, y2) in zip(pts, pts[1:] + pts[:1]):
                if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1: ins = not ins
            if ins: px[(x, y)] = c
    return px


def sleeve(s, wrist, drop, sh=(10, -22)):
    """One great empty sleeve, shoulder to cuff: soot outside, the cuff's mouth black with a red lining and a gold edge, cloth hanging off it."""
    (wx, wy), (sx, sy) = wrist, sh; m = lambda p: [(s * a, b) for a, b in p]
    cloth = poly(m([(sx - 3, sy - 2), (wx - 1, wy - 3), (wx + 3, wy), (wx + 1, wy + drop), (wx - 3, wy + drop + 1), (sx, sy + 7)]), 'B')
    lit = {q: 'C' for q in cloth if (q[0], q[1] - 1) not in cloth}; cloth.update(lit)
    mouth = poly(m([(wx - 1, wy - 2), (wx + 3, wy), (wx + 1, wy + drop), (wx - 2, wy + drop)]), 'h')
    edge = {q: 'R' for q in mouth if any((q[0] + a, q[1] + b) not in mouth for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))}
    cloth.update(mouth); cloth.update(edge)
    for q in list(edge):
        if (q[0] + s, q[1]) not in cloth: cloth[q] = 'y'
    return rim(cloth)


BALL = ["..FFF..", ".FWWWF.", "FWWWWWF", "FWWWWFf", "fFWWFFf", ".fFFff.", "..fff.."]
def fire(px, path, a, front, big=True):
    """A ball of fire at path(a) with a burning tail behind it. Drawn only on its own half: in front of him or behind."""
    x, y = path(a); new = {}
    for j in range(180, 0, -1):                        # one solid ribbon, thick at the ball, thin and dark at the end
        u, v = path(a - 0.05 - j * 0.0078); c = 'FFFffffxxx'[min(9, j * 10 // 181)]
        for d in range(3 if j < 48 else 2 if j < 112 else 1): new[(round(u), round(v) + d - 1)] = c
    g = BALL if big else [q[1:6] for q in BALL[1:6]]; n = len(g) // 2; new.update(rim({(round(x) + i - n, round(y) + j - n): c for j, q in enumerate(g) for i, c in enumerate(q) if c != '.'}))
    for q, c in new.items():
        if front or q not in px: px[q] = c


N = 16
def take(t, i):
    ph = i / N * 2 * math.pi; br = round(0.5 + 0.5 * math.sin(ph)); look = round(1.4 * math.sin(ph)); px = body(look if t != 'B' else 0)
    if t in 'AC':
        for s in (-1, 1):
            for q, c in sleeve(s, (20, -33 - br), 13).items():
                if abs(q[0]) > 9 or q not in px: px[q] = c
    if t == 'A':
        path = lambda a: (27 * math.cos(a), -22 + 8 * math.sin(a))
        for o in (0, math.pi): fire(px, path, ph + o, math.sin(ph + o) > 0)
    if t == 'B':
        back = {}
        for j in range(8):                             # eight candles in a wheel, each flame flaring as it passes the top
            a = ph / 8 + j * math.pi / 4; x, y = round(16 * math.cos(a)), -27 + round(15 * math.sin(a)); hi = math.sin(a) < -0.5
            cd = {(x, y + d): 'w' for d in range(4)} | {(x + 1, y + d): 'v' for d in range(4)}; fl = {(x, y - 1): 'f', (x, y - 2): 'F' if (i + j) % 2 else 'W', (x + 1, y - 1): 'F'}
            if hi: fl[(x, y - 3)] = 'F'; fl[(x, y - 4)] = 'f'
            back.update(rim(cd | fl))
        for j in range(44):
            a = j / 44 * 2 * math.pi; back.setdefault((round(16 * math.cos(a)), -25 + round(15 * math.sin(a))), 'y' if j % 2 else 'o')
        for q, c in back.items(): px.setdefault(q, c)
        for s in (-1, 1):                              # sleeves folded into each other in front, one hollow cuff into the other
            cl = poly([(s * 13, -21), (s * 14, -14), (s * 6, -9 - br), (0, -9 - br), (0, -16 - br), (s * 7, -17 - br)], 'B'); cl.update({q: 'C' for q in cl if (q[0], q[1] - 1) not in cl}); px.update(rim(cl))
        for y in range(-16 - br, -8 - br): px[(0, y)] = 'y'; px[(-1, y)] = px[(1, y)] = 'R'
    if t == 'C':
        for s in (-1, 1):
            for q, c in sleeve(s, (17, -15 + br), 9, (9, -19)).items(): px[q] = c
            for x, y, big in ((21, -39 - br, 1), (20, -21 + br, 0)):
                g = [["...F...", "..FF...", ".FWFF..", ".FWWF..", ".fFFf..", "..ff..."], ["...F...", "...FF..", "..FWF..", ".FWWF..", ".fFFf..", "..ff..."]][(i // 2 + big) % 2]
                px.update(rim({(s * x + a - 3, y + b - 2): c for b, q in enumerate(g) for a, c in enumerate(q) if c != '.'}))
    for j in range(5):                                 # ash drifting off his hem
        u = (j / 5 + i / N) % 1; px.setdefault(((-15, 13, -11, 16, -18)[j] + round(math.sin(u * 6 + j)), -round(u * 12)), 'Z' if u < 0.5 else 'z')
    return px


def attack(i, n=40):
    """Idea for take A's own attack: he pulls both fires in tight, they spin up, he throws his sleeves wide and they sweep out round the whole
    room in a widening ring, then swing back to him. Step over or between them."""
    t = i / n; ease = lambda q: q * q * (3 - 2 * q)
    if t < 0.3: r, arms, spin = 27 - 13 * ease(t / 0.3), 0, t * 7
    elif t < 0.65: q = (t - 0.3) / 0.35; r, arms, spin = 14 + 52 * ease(q), 1, 2.1 + q * 6.2
    else: q = (t - 0.65) / 0.35; r, arms, spin = 66 - 39 * ease(q), 1, 8.3 + q * 5.2
    spin *= (6 * math.pi) / 13.5; k = max(0, (r - 27) / 39)
    px = body(0); wr = (12, -24) if not arms and t > 0.12 else (20, -33)
    for s in (-1, 1):
        for q, c in sleeve(s, wr, 13 if wr[1] < -30 else 9).items():
            if abs(q[0]) > 9 or q not in px or wr[1] > -30: px[q] = c
    cy = -22 + 18 * k; path = lambda a: (r * math.cos(a), cy + r * (0.3 + 0.16 * k) * math.sin(a))
    for o in (0, math.pi): fire(px, path, spin + o, math.sin(spin + o) > 0)
    return px


def today(i): return {(x - C.MAL['ax'], y - 30): c for y, r in enumerate(C.MAL['stand']) for x, c in enumerate(r) if c != '.'}


if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True); W, HH = 66, 56
    im = Image.new('RGB', (W * 4, HH * 2), (96, 92, 100))
    for r, i in enumerate((1, 6)):
        for j, f in enumerate((today, *(lambda i, t=t: take(t, i) for t in 'ABC'))): C.draw(im, {(x + W // 2, y + 50): c for (x, y), c in f(i).items()}, PAL, j * W, r * HH)
    im.resize((im.width * 5, im.height * 5), 0).save(out + '/malrec.png')
    im = Image.new('RGB', (150 * 3, 80 * 2), (96, 92, 100))
    for j, i in enumerate((2, 10, 15, 20, 26, 34)): C.draw(im, {(x + 75, y + 54): c for (x, y), c in attack(i).items()}, PAL, j % 3 * 150, j // 3 * 80)
    im.resize((im.width * 3, im.height * 3), 0).save(out + '/attack.png')
