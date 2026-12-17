"""The chapel cult's new looks in the game (owner OK'd Dec 16: "Let's just put it in the game"). Writes js/data/cult.js (numbers only):
standing, two steps, the approved 12-frame idle, the attack, the cast poses and the death of the ashcaller, chanter, mender, summoner and
deacon (front views from tools/cult_looks.py), of Brother Tallow (the named summoner, built here on the summoner's take A), and the zealot's
plain front pictures and death (his 8 directions are tools/dir_cult.py via tools/wolf_export.py). js/render.js hands them to the shared paths.

HOW IT LINES UP. Everything is drawn on points (x, y): x = 0 is the middle of the body, y = 0 the row the feet stand on. Standing, stepping and
idle pictures are cut to an odd width with the body in the middle; poses carry ax (the body's column), so nothing jumps between them.
They hold their thing in the hand AWAY from you (x < 0, facing right) and bring it across on the strike, so it never hangs in your face between
swings; the mender is turned round (FLIP) because his own face and flask point the other way.
DEATH: the robe is empty. It drops by losing rows from its middle (never squashed), the eyes go out, and a heap with a hollow hood is left,
what he carried beside it.
  python3 tools/cult_export.py [sheet folder]"""
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import cult_looks as L
import dir_cult as Z
from cult_looks import rim, stamp, arm, CENS, VIAL, WISP

# ---- Brother Tallow: a size up (23 x 30 against 19 x 24), five candles stepped to a point, his cloak the red-black of a dying coal over the
# summoner's orange, a thin edge of dull bronze down both sides. No gold, no red robe, no eye: those are Malrec's.
def crown(w=23, mid=11):
    """Five candles a hand's width apart, stepped up to a tall middle one, on a bronze band: rows 0-9."""
    g = [['.'] * w for _ in range(10)]
    for c, top in ((-6, 5), (-3, 3), (0, 0), (3, 3), (6, 5)):
        for y in range(top + 1, 9):
            for s in (-1, 1): g[y][mid + c + s] = 'k'
        for y, ch in ((top, 'g'), (top + 1, 'G')): g[y][mid + c] = ch
        for y in range(top + 2, 9): g[y][mid + c] = 'w'
    g[9] = list('.' * 4 + 'k' + 'yyyyyyYyyyyyy' + 'k' + '.' * 4); return [''.join(r) for r in g]


L.LOOK['acolyte'] = crown() + [
    "......kCBBBBBBBbk......", "......kCtttttttbk......", "......kBffefeffbk......", "......kBfffffffbk......",
    ".....kCBtffffftBbk.....", "....kCBBBtttttBBBbk....", "...kCBBByaaHaayBBBbk...", "..kCBBBkyaaHaaykBBBbk..", "..kCBBkyaaaHaaaykBBbk..", "..kBBBkyaaaHaaaykBBbk..",
    "..kBBBkrrrrrrrrrkBBbk..", ".kCBBBkyHaaaaadykBBBbk.", ".kCBBbkyHaadaadykBBBbk.", ".kCBBbkyHaadaadykBBBbk.", ".kBBBbkyHaadaadykBBBbk.", "kCBBbkyHaaadaaadykBBBbk",
    "kCBBbkyHaaadaaadykBBBbk", "kCBBbkyHaaadaaadykBBBbk", "kBBbkyyyyyyyyyyyyykbbbk", ".kkkkkkuukkkkkuukkkkkk.", ".......kk.....kk......."]
L.PALS['acolyte'] = dict(L.PALS['summoner'], B='#451a18', b='#260d0e', C='#6e2a22', y='#80603c', Y='#b08a58', t='#a05c30', a='#96501e', H='#cc7a3c', d='#5e2c0e', m='#96501e', D='#5e2c0e', W='#fff6d8',
                         V='#ff8a3c', v='#b8441a', e='#ffc870')
L.PALS['chanter'].update(V='#c8a0ff', v='#8a6ac0'); L.PALS['deacon'].update(t='#c9a227')
BIG = [["..F..", ".FWF.", ".FFF."], WISP, ["...F...", "..FFF..", ".FFWFF.", "FFkWkFF", "FWWWWWF", "FFWWWFF", ".FFFFF."]]
FLIP = {'mender'}
HOODN = {'ashcaller': 11, 'chanter': 7, 'mender': 9, 'summoner': 11, 'deacon': 10, 'acolyte': 16, 'zealot': 8}       # rows of head and hood: they move in one piece
TOP = {k: 1 - len(r) for k, r in L.LOOK.items()}       # the row of his top pixel


def rows_of(k): return L.LOOK[k]
def mirror(px): return {(-x, y): c for (x, y), c in px.items()}
def over(*layers):
    out = {}
    for l in layers: out.update(l)
    return out


def body(k, dn=0, lean=0, step=None, eye=None):
    """His robe alone, hands empty. dn: breathes down a pixel; lean: his top half goes forward (2 = the head a pixel further); step: 0 / 1 = which foot is up."""
    r = L.LOOK[k]; h = len(r); w = len(r[0]); px = L.grid(L.breathe(r, h - 6) if dn else r, w); out = {}
    for (x, y), c in px.items():
        if step is not None and y >= -1 and (x < 0) == (step == 0):
            if y == 0: continue
            c = 'k' if c == 'u' else c
        if eye and c == 'e': c = eye
        s = 0 if y > -h * 0.42 else max(-1, min(1, lean)) if y > HOODN[k] - h else lean
        out[(x + s, y)] = c
    return out


def sleeve(lean, *p): return arm((p[0][0] + lean, p[0][1]), *p[1:])


def arc(cx, cy, r, w, a0, a1, hot, cool):
    """The strike: one solid crescent, hot inside, thickest at a1 (where the thing in his hand is)."""
    px = {}; lo, hi = min(a0, a1), max(a0, a1)
    for y in range(-60, 12):
        for x in range(-40, 41):
            d = math.hypot(x - cx, y - cy); a = math.degrees(math.atan2(cy - y, x - cx))
            if a < -90: a += 360
            if not lo <= a <= hi or y > 0: continue
            t = w * (0.15 + 0.85 * min(1, abs(a - a0) / (hi - lo) * 1.3))
            if r - t <= d <= r: px[(x, y)] = hot if d < r - t * 0.45 else cool
    return px


def ball(cx, cy, r, core, mid, edge=None):
    px = {}
    for y in range(-5, 6):
        for x in range(-5, 6):
            d = math.hypot(x, y)
            if d <= r: px[(cx + x, cy + y)] = core if d <= r * 0.55 else mid if d <= r - 0.6 or not edge else edge
    return rim(px)


def sparks(cx, cy, pts, cols): return {(cx + x, cy + y): cols[i % len(cols)] for i, (x, y) in enumerate(pts) if cy + y <= 0}
BURST = [(0, -4), (3, -3), (4, 0), (3, 3), (0, 4), (-2, -3), (6, -2), (5, 4), (2, -6), (7, 2)]
def motes(cx, cy, r, i, n, cols):
    """Specks drawn in toward (cx, cy)."""
    px = {}
    for j in range(n):
        t = (j / n + i * 0.23) % 1; a = j * 2.4 + i * 0.5; d = r * (1 - t) + 2; px[(cx + round(math.cos(a) * d), cy + round(math.sin(a) * d * 0.8))] = cols[0] if t > 0.5 else cols[1]
    return px


def swing_censer(hand, at):
    """Chain from his hand to the censer, whose middle is at `at`."""
    c = {q: 'c' for q in Z.line(hand, (at[0], at[1] - 2))}
    return over(c, rim(stamp(CENS, at[0] - 3, at[1] - 3)))


def scepter(h, deg):
    d = math.radians(deg); u = (math.cos(d), -math.sin(d)); rod = {(round(h[0] + u[0] * t), round(h[1] + u[1] * t)): 'o' for t in range(-2, 7)}
    cx, cy = round(h[0] + u[0] * 8.4), round(h[1] + u[1] * 8.4)
    head = {(cx + x, cy + y): 'r' if (x, y) == (0, 0) else 'Y' if x + y < -1 else 'y' for x in range(-2, 3) for y in range(-2, 3) if abs(x) + abs(y) <= 2}
    return rim(over(rod, head))


def drop(x, y0, y1):
    """A straight-down strike: a streak from y0 to y1, a point at the top, as wide as the scepter's head at the bottom, hot in the middle."""
    px = {}
    for y in range(y0, y1 + 1):
        t = (y - y0) / (y1 - y0); w = round(2 * t); b = round(3 * (1 - t) ** 2)                # b: it starts a little back, over him
        for e in range(-w, w + 1): px[(x - b + e, y)] = 'Y' if abs(e) < w or not w else 'y'
    return px
BONK = [(-4, -3), (4, -3), (-5, -4), (5, -4), (-6, -5), (6, -5), (-5, 1), (5, 1), (-6, 1), (6, 1), (-7, 2), (7, 2)]    # knocked out sideways from where it lands


def hands_up(k, lean=0, lift=0):
    T = TOP[k]
    P = [(5, 12), (9, 9), (7, 3)] if k == 'summoner' else [(7, 17), (12, 13), (10, 6)]
    return over(*[sleeve(lean, *[(s * x + (0 if j == 0 else lean), T + y - (lift if j == 2 else 0)) for j, (x, y) in enumerate(P)]) for s in (-1, 1)])


def hands_out(k, lean, dy=0):
    """Both hands thrown forward."""
    T = TOP[k]; q = 0 if k == 'summoner' else 5
    return over(sleeve(lean, (5 + q // 2, T + 12 + q), (10, T + 11 + q + dy // 2), (13, T + 8 + q + dy)), sleeve(lean, (-5 - q // 2, T + 13 + q), (2, T + 13 + q + dy // 2), (10, T + 11 + q + dy)))


def wisp(g, x, bottom): return rim(stamp(BIG[g], x - len(BIG[g][0]) // 2, bottom - len(BIG[g]) + 1))


# ---- the attack: wind (held; wind2 = a second wind-up picture), smear, hit, rec ----
def attack(k):
    T = TOP[k]; B = lambda **q: body(k, **q)
    if k == 'ashcaller':                               # a fistful of embers, over the top and into you
        return {'wind': over(B(lean=-1), sparks(-11, T - 4, [(-2, -2), (1, -4), (3, -1), (-3, 1)], 'gG'), ball(-11, T - 3, 2.3, 'G', 'g'), sleeve(-1, (-5, T + 13), (-12, T + 8), (-11, T))),
                'smear': over(B(dn=1, lean=1), arc(0, T + 10, 17, 5, 140, 5, 'G', 'g'), sleeve(1, (-4, T + 13), (4, T + 11), (11, T + 9))),
                'hit': over(B(dn=1, lean=1), ball(15, T + 12, 2.6, 'G', 'g'), sparks(16, T + 12, BURST, 'gGg'), sleeve(1, (-4, T + 14), (4, T + 14), (11, T + 13))),
                'rec': over(B(), sparks(13, T + 17, [(0, 0), (3, 2), (-3, 3), (5, -2)], 'gz'), sleeve(0, (-5, T + 13), (-2, T + 16), (5, T + 16)))}
    if k == 'chanter':                                 # the censer, round on its chain
        s = [(-4, 12), (4, 11), (12, 9)]
        return {'wind': over(B(lean=-1), swing_censer((-11, T), (-15, T - 8)), sleeve(-1, (-6, T + 10), (-12, T + 6), (-11, T))),
                'smear': over(B(dn=1, lean=1), arc(1, T + 8, 18, 5, 150, 10, 'G', 'n'), swing_censer((9, T + 5), (17, T + 5)), sleeve(1, (-6, T + 10), (2, T + 7), (9, T + 6))),
                'hit': over(B(dn=1, lean=1), swing_censer((9, T + 8), (16, T + 14)), sparks(18, T + 14, BURST, 'gGZ'), sleeve(1, (-6, T + 11), (2, T + 10), (9, T + 9))),
                'rec': over(B(), swing_censer((2, T + 10), (5, T + 16)), sleeve(0, (-6, T + 10), (-3, T + 12), (2, T + 11)))}
    if k == 'mender':                                  # drawn toward -x, then turned round: the flask jabbed and slopped over you
        fl = lambda x, y, *p, **q: over(rim(stamp(VIAL, x - 2, y - 6)), sleeve(q.get('lean', 0), *p, (x, y)), {(x - 1, y): 's'})
        slop = lambda x, y, pts: sparks(x, y, pts, 'jJj')
        return {'wind': over(B(lean=1), fl(-7, T + 2, (-4, T + 11), (-9, T + 8), lean=1), slop(-7, T - 5, [(0, 0), (-2, 1), (2, -2)])),
                'smear': over(B(dn=1, lean=-1), arc(0, T + 9, 16, 4, 100, 180, 'J', 'j'), fl(-13, T + 11, (-5, T + 12), (-9, T + 12), lean=-1)),
                'hit': over(B(dn=1, lean=-1), slop(-17, T + 9, [(-x, y) for x, y in BURST]), fl(-13, T + 13, (-5, T + 12), (-9, T + 14), lean=-1)),
                'rec': over(B(), slop(-15, T + 14, [(0, 0), (-2, 3), (1, 4)]), fl(-11, T + 13, (-5, T + 11), (-8, T + 13)))}
    if k == 'deacon':                                  # the bonk (owner, Dec 16): both hands, high over his own mitre, held, then straight down on top of your head
        hd = 17; two = lambda lean, h: over(sleeve(lean, (-6, T + 12), (-8, T + 6), (-6, T), (h[0] - 1, h[1])), sleeve(lean, (6, T + 12), (7, T + 6), (5, T), (h[0] + 1, h[1])))
        down = lambda lean, h: over(sleeve(lean, (-6, T + 13), (5, T + 11), (h[0] - 2, h[1] + 1)), sleeve(lean, (6, T + 12), (10, T + 9), (h[0], h[1] + 1)))
        return {'wind': over(B(), scepter((-8, T + 4), 100), sleeve(0, (-6, T + 12), (-12, T + 10), (-8, T + 5)), sleeve(0, (6, T + 12), (10, T + 14), (7, T + 11))),
                'wind2': over(B(lean=-1), scepter((-1, T - 4), 98), two(-1, (-1, T - 3))),
                'smear': over(B(dn=1, lean=1), drop(hd, T - 17, T), scepter((9, T), 8), down(1, (9, T))),
                'hit': over(B(dn=1, lean=1), scepter((9, T + 5), -8), sparks(hd, T + 6, BONK, 'YYYYyy'), down(1, (9, T + 5))),
                'rec': over(B(), scepter((8, T + 4), 48), down(0, (8, T + 4)))}
    q = 0 if k == 'summoner' else 5                    # the summoner and Tallow: the flame between their hands, slammed into you
    return {'wind': over(B(lean=-1), hands_up(k, -1, 1), wisp(1 if not q else 2, -1, T - 4)),
            'smear': over(B(dn=1, lean=1), arc(1, T + 8 + q, 18 + q // 2, 6, 120, 8, 'G' if not q else 'F', 'F' if not q else 'g'), hands_out(k, 1)),
            'hit': over(B(dn=1, lean=1), ball(17, T + 12 + q, 3.2, 'G', 'F', 'g'), sparks(18, T + 12 + q, BURST, 'gFG'), hands_out(k, 1, 4)),
            'rec': over(B(), sparks(13, T + 18 + q, [(0, 0), (3, 2), (-2, 3), (4, -3)], 'gz'), hands_out(k, 0, 7))}


# ---- casts: h = held while the bar fills, r = played once ----
def casts(k):
    T = TOP[k]; B = lambda **q: body(k, **q); q = 5 if k == 'acolyte' else 0
    if k == 'ashcaller':
        up = lambda: sleeve(0, (-5, T + 13), (-12, T + 9), (-11, T + 1))
        h = [over(B(dn=i % 2), motes(-11, T - 4, 9, i, 5 + i * 2, 'Gg'), ball(-11, T - 3 - i // 2, 1.2 + i * 0.75, 'G', 'g'), up()) for i in range(4)]
        a = attack(k); r = [over(B(dn=1, lean=2), arc(0, T + 10, 16, 3, 130, 30, 'g', 'z'), ball(16, T + 8, 3, 'G', 'g'), sleeve(1, (-4, T + 13), (4, T + 11), (11, T + 9))), a['rec']]
        return {'bolt': (h, r, [0.1, 0.13])}
    if k == 'chanter':                                 # the censer goes up and round his head, the smoke turns violet, his eyes with it
        f = []
        for i, (cx, cy) in enumerate(((-20, T - 1), (-17, T - 8), (-10, T - 11), (-18, T - 6))):
            puff = {}
            for j in range(4 + i * 2):
                t = j / (4 + i * 2); x, y = cx + round(math.sin(j * 1.9 + i) * (3 + t * 5)) + round(t * 8), cy - 4 - round(t * 9)
                for e in ((0, 0), (1, 0), (0, 1), (1, 1)) if j % 3 else ((0, 0),): puff[(x + e[0], y + e[1])] = 'V' if (j + i) % 3 else 'v'
            f.append(over(B(dn=i % 2, eye='V'), puff, swing_censer((-11, T), (cx, cy)), sleeve(0, (-6, T + 10), (-12, T + 6), (-11, T + 1))))
        return {'chant': ([], f, [0.22] * 4)}
    if k == 'mender':
        fl = lambda i, g: over(motes(-9, T - 6, 8, i, g, 'Jj'), rim(stamp(VIAL, -11, T - 7)), sleeve(0, (-5, T + 11), (-10, T + 7), (-9, T - 1)), {(-10, T - 1): 's'}, {(-10 + i % 2, T - 4): 'J'})
        h = [over(B(dn=i % 2), fl(i, 3 + i * 3)) for i in range(4)]
        glow = lambda n: {(-9 + round(math.cos(a / 8 * math.pi) * n), T - 5 + round(math.sin(a / 8 * math.pi) * n)): 'J' if a % 2 else 'j' for a in range(16)}
        return {'heal': (h, [over(B(), glow(7), fl(0, 3)), over(B(dn=1), glow(10), fl(1, 3))], [0.12, 0.14])}
    if k in ('summoner', 'acolyte'):
        orb = (lambda x, y, r: ball(x, y, r, 'W', 'V', 'v')) if q else (lambda x, y, r: ball(x, y, r, 'G', 'F', 'g'))
        col = 'Vv' if q else 'Gg'
        h = [over(B(dn=i % 2), motes(0, T - 6, 10, i, 5 + 2 * i, col), orb(0, T - 5 - i // 2, 1.5 + i * 0.8), hands_up(k, 0, i // 2)) for i in range(4)]
        lash = {}
        for x in range(12, 24 + q):                    # the Cinder Lash: a whip of fire; Tallow flings an ember orb
            y = T + 9 + q + round(math.sin(x * 0.75) * 2); lash[(x, y)] = 'F'; lash[(x, y + 1)] = 'g'
        out = over(hands_out(k, 1), orb(18, T + 10 + q, 3.2)) if q else over(lash, hands_out(k, 1))
        c = {'bolt': (h, [over(B(dn=1, lean=2), out), attack(k)['rec']], [0.12, 0.12])}
        if q:
            emb = lambda y0, n, s: {(8 + j * 5 % 13, min(0, y0 + j * 7 % s)): 'gGg'[j % 3] for j in range(n)}
            c['brand'] = ([], [over(B(lean=-1), motes(0, T - 5, 8, 1, 10, 'Gg'), ball(0, T - 5, 2.4, 'G', 'g'), hands_up(k, -1, 1)),
                               over(B(dn=1, lean=2), emb(-12, 14, 12), hands_out(k, 2, 8)), over(B(dn=1, lean=1), emb(-5, 18, 6), hands_out(k, 1, 10))], [0.14, 0.14, 0.2])
            f = [over(B(dn=int(0 < i < 4)), motes(0, T - 7, 12, i, 8, 'Gg'), wisp(g, 0, T - 4 - up), hands_up(k, 0, int(i > 2))) for i, (g, up) in enumerate(((0, 0), (0, 0), (1, 0), (2, 0), (2, 2)))]
            c['birth'] = ([], f, [0.18] * 5)
        return c
    return {}


# ---- the death: an empty robe coming down ----
HEAP = ["..........kkkkk..........", "........kkCBBBBkk........", ".......kCBtttttBbk.......", "..kkk.kCBtffffftBbkk.....", ".kCBBkkCBtffffftBbBHkkk..", ".kBBBBkBBtffffftbraaaadk.", "..kCBBBkBBtttttbrrHaadadk",
        ".kCBbBBBkkBBBBkHaaadaadak", "kCBBbBBbBBkkkkaaadaaadadk", "kkkkkkkkkkkkkkkkkkkkkkkkk"]
HEAPZ = [r.replace('C', 'H').replace('B', 'a').replace('t', 'd').replace('b', 'd') for r in HEAP]


def sink(k, drop, wide, lean, eyes):
    """The robe with `drop` rows gone from its middle and its skirt spread by `wide` a side; feet gone once it's falling."""
    r = (Z.hem('s', None) if k == 'zealot' else L.LOOK[k]); n = HOODN[k]; head, robe = r[:n], r[n:-2 if k != 'zealot' else -4]; m = max(3, len(robe) - drop); pick = [robe[round(i * (len(robe) - 1) / (m - 1))] for i in range(m)]; w = len(r[0]); px = {}
    h = n + m
    for j, q in enumerate(head + pick):
        y = j - h + 1; f = max(0, (j - n + 1) / m)
        ex = round(wide * f * f); xs = [x for x, c in enumerate(q) if c != '.']
        for x, c in enumerate(q):
            if c == '.': continue
            X = x - w // 2; c = c if eyes or c != 'e' else 'f'; X2 = X + (ex if X > 2 else -ex if X < -2 else 0) + (round(lean * (1 - j / h)))
            px[(X2, y)] = c
        for s in (-1, 1):                              # the cloth pulled out fills its gap
            for e in range(ex):
                c = q[w // 2 + s * 3]; px.setdefault((s * (3 + e), y), c if c not in 'k.' else 'a')
    for (x, y) in [p for p in px if p[1] == 0]: px[(x, y)] = 'k'
    return px


def lying(k):
    """What he carried, on the ground by the heap (x to the left of it)."""
    if k == 'zealot': return rim({**{(x, -1): 'o' for x in range(-19, -14)}, **{(-20, -1): 'l', (-21, -2): 'l', (-21, -3): 'l', (-20, -4): 'l', (-19, -5): 'l', (-18, -5): 'L'}})
    if k == 'ashcaller': return {(-19 + j * 5 % 9, -(j % 2)): 'ZgzGZzg'[j % 7] for j in range(9)}
    if k == 'chanter': return over(rim(stamp(["..nnn..", ".nNNNn.", "ngGgGgn", "nGgGgNn", ".nNnnn."], -20, -5)), {(-14, -1): 'c', (-13, 0): 'c', (-12, 0): 'c'})
    if k == 'mender': return over({(x, 0): 'j' for x in range(-21, -13)}, {(-19, -1): 'j', (-20, 0): 'J', (-16, -1): 'J'}, rim(stamp(["wwo", "wjo"], -18, -2)))
    if k == 'summoner': return over(rim({(x, -1): 'w' for x in range(-19, -15)}), {(-20, -1): 'G', (-21, -2): 'g'}, rim({(-17, -4): 'w', (-16, -4): 'w'}))
    if k == 'deacon': return rim(over({(x, -1): 'o' for x in range(-17, -11)}, stamp([".Y.", "yry", ".y."], -20, -2)))
    return stamp([r[4:19] for r in crown()[3:]], -28, -6)


def fall(k, i):
    """The thing dropping out of his hand, frame i of 3."""
    x, y = (-12, -10 + i * 3); T = TOP.get(k, -20)
    if k == 'zealot': return rim(Z.sickle(x - 1, y - (i == 2) * 1, 100 + i * 25, 1))
    if k == 'ashcaller': return {(x + (j * 5 % 7) - 3, min(0, y - 6 + j * 3 % 9 + i)): 'gGzZ'[j % 4] for j in range(10)}
    if k == 'chanter': return over({(x + 1, y - 5): 'c', (x, y - 4): 'c'}, rim(stamp(CENS, x - 5, y - 3)))
    if k == 'mender': return rim(stamp(VIAL, x - 2, y - 4))
    if k == 'deacon': return scepter((x, y), 120 + i * 30)
    return {(x + (j * 7 % 26), min(0, y - 12 + j * 5 % 14 + i)): 'gGF'[j % 3] for j in range(9)}


def death(k):
    heap = L.grid(HEAPZ if k == 'zealot' else HEAP, 25)
    if k == 'deacon': heap = over(heap, stamp(["..kkk...", ".kyYyk..", "kyBYBok.", "kyyYyyok", ".kkkkkk."], 3, -11))      # the mitre on top of the pile
    if k == 'summoner': heap = over(heap, {p: 'k' for p in rim(stamp(['wwwwwww'] * 2, 3, -9))}, stamp([".g.G.g.", "kwkwkwk", "kyyyyyk"], 3, -10))
    if k == 'mender': heap = {p: 'w' if c == 't' else c for p, c in heap.items()}
    n = len((Z.hem('s', None) if k == 'zealot' else L.LOOK[k])) - HOODN[k]
    f = [over(sink(k, 2, 0, -1, True), fall(k, 0)), over(sink(k, n // 2, 1, -1, True), fall(k, 1)), over(sink(k, n, 3, -2, False), fall(k, 2)), over(heap, lying(k))]
    t = [0.14, 0.12, 0.12, 0.7]; hold = 0.5
    if k == 'acolyte':                                 # Tallow: the candles gutter a moment before they go out
        out = {p: ('z' if c in 'gG' else c) for p, c in f[-1].items()}; f += [over(out, sparks(-18, -9, [(0, 0), (1, -2), (-3, -1), (4, -1)], 'zZ'))]; t = [0.2, 0.16, 0.14, 0.9, 0.5]; hold = 1.0
    return f, t, hold


# ---- cutting and writing ----
def walk_idle(k):
    un = lambda i: {(x - L.W // 2 - 4, y - L.GY): c for (x, y), c in L.frame(k, i).items()}
    order = [(i + (4 if k in ('summoner', 'acolyte') else 0)) % 12 for i in range(12)]                                    # they stand with the wisp already between their hands, so it doesn't flicker as they walk
    idle = [un(i) if k != 'acolyte' else tallow_idle(i) for i in order]
    s = {'chanter': (3, 9), 'ashcaller': (1, 11), 'mender': (1, 11)}.get(k, (order[1], order[-1]))
    steps = []
    for n, i in enumerate(s):                          # the same picture with a foot up, dipping a pixel as it lands
        f = un(i) if k != 'acolyte' else tallow_idle(i)
        for p in [p for p in f if p[1] >= -1 and abs(p[0]) < 12 and (p[0] < 0) == (n == 0)]:
            if p[1] == 0: del f[p]
            elif f[p] == 'u': f[p] = 'k'
        steps.append(f)
    return idle, steps


def tallow_idle(i):
    k = 'acolyte'; T = TOP[k]; dn = int(i in (3, 4, 5, 6, 7, 8)); g = 0 if i < 3 else 1 if i < 6 else 2; px = body(k, dn); fl = i // 2 % 2
    for (x, y), c in list(px.items()):                 # his five flames lick
        if c in 'gG' and y < T + 8: px[(x, y)] = 'gG'[(y + fl) % 2]
    px.update({(x, y + dn): c for (x, y), c in hands_up(k, 0, int(i > 8)).items()})
    if i < 10: px.update(wisp(g, 0, T + dn - 4 - max(0, i - 8) * 4))
    for j in range(8):
        t = (j / 8 + i / 12) % 1; s = 1 if j % 2 else -1; px.setdefault((s * round(13 * (1 - t)), T - 2 - round(5 * t) - j % 3), 'G' if t > 0.5 else 'g')
    return px


def cut(frames, half=None):
    """Rows of each frame on one odd-width canvas with x = 0 in the middle; feet row last."""
    h = half or max(max(abs(x) for x, y in f) for f in frames); top = min(y for f in frames for x, y in f)
    return [[''.join(f.get((x, y), '.') for x in range(-h, h + 1)) for y in range(top, 1)] for f in frames]


def pose(f):
    xs = [x for x, y in f]; ys = [y for x, y in f]; a, b = min(xs + [0]), max(xs + [0])
    return {'rows': [''.join(f.get((x, y), '.') for x in range(a, b + 1)) for y in range(min(ys), max(ys + [0]) + 1)], 'ax': -a, 'by': max(ys + [0])}


T_OLD = {'ashcaller': [0.18, 0.06, 0.14, 0.12], 'summoner': [0.18, 0.06, 0.14, 0.12], 'mender': [0.18, 0.06, 0.15, 0.12]}   # ?eatkt=0 only; the game plays js/anim.js EATK_T
TELL = {'deacon': 0.75}      # the share of the wind-up spent on wind2, the held lift (js/anim.js poseFrame)
def build(k):
    if k == 'zealot':
        g = lambda c: {(x - Z.OX - Z.MID, y - Z.OY - Z.GROUND): ch for y, r in enumerate(c) for x, ch in enumerate(r) if ch != '.'}
        V = Z.VIEWS['s']; idle, steps = [g(V['stand'])], [g(V['walk'][0]), g(V['walk'][2])]; at = {n: g(c) for n, c in Z.BITES['e'].items()}; cs = {}; pal = Z.PAL; ms = None
    else: idle, steps = walk_idle(k); at = attack(k); cs = casts(k); pal = L.PALS[k]; ms = [160] * 12
    D, t, hold = death(k); F = mirror if k in FLIP else (lambda f: f)
    idle, steps, D = ([F(f) for f in q] for q in (idle, steps, D)); at = {n: F(f) for n, f in at.items()}; cs = {n: ([F(f) for f in h], [F(f) for f in r], rt) for n, (h, r, rt) in cs.items()}
    st = cut([idle[0]] + steps); A = [idle[0]] + idle + steps + D + list(at.values()) + [f for h, r, _ in cs.values() for f in h + r]
    used = {c for f in A for c in f.values()}; assert used <= set(pal), (k, used - set(pal)); pal = {c: pal[c] for c in sorted(used)}
    o = {'pal': pal, 'stand': st[0], 'steps': st[1:], 'attack': {'t': T_OLD.get(k, [0.22, 0.06, 0.15, 0.13]), 'pal': pal, **{n: pose(f) for n, f in at.items()}}}
    if ms: o['idle'] = {'f': cut(idle), 'ms': ms, 'pal': pal}
    if cs: o['casts'] = {n: {'pal': pal, 'h': [pose(f) for f in h], 'r': [pose(f) for f in r], 'rt': rt} for n, (h, r, rt) in cs.items()}
    o['death'] = {'t': t, 'hold': hold, 'fade': 0.6, 'pal': pal, 'f': [pose(f) for f in D]}
    if 'wind2' in at: o['attack']['tell'] = TELL[k]
    return o, pal, dict(idle=idle, steps=steps, attack=list(at.values()), casts=[f for h, r, _ in cs.values() for f in h + r], death=D)


ORDER = ['zealot', 'ashcaller', 'chanter', 'mender', 'summoner', 'deacon', 'acolyte']
def main():
    out = {}; pics = {}
    for k in ORDER: out[k], pal, pics[k] = build(k); pics[k]['pal'] = pal
    s = ("// The chapel cult's pictures (numbers only; written by tools/cult_export.py, owner OK'd the looks Dec 16): standing, steps, 12-frame idle,\n"
         "// attack (wind, smear, hit, rec), cast poses and death, per monster. js/render.js hands them to the shared paths (IMG, MOB_IDLE, MOB_POSES,\n"
         "// MOB_CASTS). 'acolyte' is Brother Tallow (the id stays for saves and quests). The zealot's 8 directions are in js/data/mob_dirs.js.\n'use strict';\nconst CULT={\n"
         + ''.join('  %s:%s,\n' % (k, json.dumps(v, separators=(',', ':'))) for k, v in out.items()) + '};\n')
    open(os.path.join(HERE, '..', 'js', 'data', 'cult.js'), 'w').write(s); print('wrote js/data/cult.js', len(s) // 1024, 'KB')
    for k in ORDER: print(k, 'stand %dx%d' % (len(out[k]['stand'][0]), len(out[k]['stand'])), 'colours', len(out[k]['pal']))
    if len(sys.argv) > 1: sheets(sys.argv[1], pics)


def sheets(folder, pics, z=5, bg=(104, 112, 96)):
    from PIL import Image
    os.makedirs(folder, exist_ok=True); W, H, g = 62, 54, 50  # one cell
    for k, P in pics.items():
        rows = [P['idle'][::2] + P['steps'], P['attack'] + P['death'], P['casts']]; rows = [r for r in rows if r]; rows = [r[i:i + 8] for r in rows for i in range(0, len(r), 8)]; n = 8; im = Image.new('RGB', (W * n, H * len(rows)), bg)
        for j, r in enumerate(rows):
            for i, f in enumerate(r):
                for (x, y), c in f.items():
                    X, Y = i * W + W // 2 + x, j * H + g + y
                    if 0 <= X < im.width and 0 <= Y < im.height: im.putpixel((X, Y), tuple(int(P['pal'][c][q:q + 2], 16) for q in (1, 3, 5)))
                for q in range(0, W, 2): im.putpixel((i * W + q, j * H + g + 1), (80, 86, 74))
                im.putpixel((i * W + W // 2, j * H + g + 2), (255, 80, 200))
        im.resize((im.width * z, im.height * z), Image.NEAREST).save('%s/%s.png' % (folder, k))


if __name__ == '__main__': main()
