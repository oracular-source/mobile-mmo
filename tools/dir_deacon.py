"""Card M8 (Art 1, Dec 19): the cult deacon in 8 directions: standing, walking and his bonk. Live in the game since CULT8 (Dec 20, tools/wolf_export.py).
Same recipe as the ashcaller (tools/dir_ashcaller.py) and the zealot (tools/dir_cult.py). Colours, the front picture, the scepter and the
idle (breath + glint on the scepter's head) come straight from the approved front (tools/cult_looks.py LOOK/PALS.deacon, cult_export.py),
never retyped. He has no cast (cult_export.casts gives him none), so there is no cast board.

Drawn on points: x = 0 the middle of his body (col 11 of 23), y counted down from the mitre's tip (row 0); row 24 is the row his feet stand on.

MODEL SHEET, off the approved front (LOOK.deacon, 23 x 25), used in every view:
  mitre rows 0-5: peak 3 px (row 0), 9 px wide from row 3 (7 wide from the side, it's a flat hat), gold band row 5.
  face rows 6-8, 9 px wide, eyes row 7 two px apart; neck row 9.  shoulder cape (mozzetta) rows 9-13, 15 px wide at row 11.
  stole two cream bands 5 px across the chest rows 11-20, gold tips row 20.  belt row 15.  hem row 22, 17 px wide (15 from the side).
  boots rows 23-24, 2 px, at x -4..-3 and 3..4.  Scepter hand at row 13, 4 px out from the shoulder (row 12), the same in every view;
  scepter rod 8 px (rows 8-15), head 3x5 (rows 3-7): the front's stamp in every resting view.
  Arms when he lifts the scepter: upper arm and forearm at most UPPER / FORE px (5 / 5), one bend, worked out from shoulder and hand.
HANDS: right-handed. The scepter is on the viewer's left from the front (s, se, sw), the viewer's right from behind (n, ne, nw), held up ahead
  of him going e (near arm) and w (far arm, behind him). His left hand rests on the belt toward you (s, se, sw).
LIGHT from the left in every view: nw, w, sw share ne, e, se's outline relit (relit(); mitre gold edge, stole and cape edges swapped back).
TOWARD or AWAY: two eyes = toward you, one at the front edge = side, none and the mitre's two gold lappets hanging down the back of the head = away.

HIS WAY OF MOVING (slow and heavy, stately): each step his whole top half rolls a pixel onto the planted foot (head and mitre go with it), the
  body dips as the foot lands, the hem swings like a bell the other way and the stole's lower end swings a beat behind it. The scepter is held
  upright the whole time, riding with his hand. The idle keeps playing while he walks (the glint on the scepter).
BONK (owner, Dec 16, kept): scepter lifted in his right hand (wind), both hands high over the mitre (wind2, the held tell), straight down onto
  your head where he faces (smear, hit with gold sparks), back up (rec). From behind the head of it drops just over his mitre.

REFERENCES, technique only (searched "pixel bishop mitre sprite 8 directions", "video game priest scepter staff walk cycle"):
  1. a mitre is flat front and back, so from the side it's a narrow wedge, not the front shape shifted; that alone tells side from front.
  2. long-robed walkers read by the hem and a body bob, not legs: feet only peek out, the robe edge swings opposite the lean.
  3. a staff carried upright stays vertical and moves with the hand's bob; only the hand moves, the rod never bends.
Pictures only: every frame is pixels; nothing here needs to be live code.
  python3 tools/dir_deacon.py <out folder>   -> turntable.png, walk.png, attack.png and the owner's GIFs"""
import math, os, sys
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import cult_looks as L
import cult_export as X
import dir_cult as Z
from dir_cult import gif
from cult_export import over, sparks, scepter, BONK
from cult_looks import rim, stamp

PAL = L.PALS['deacon']; S = L.LOOK['deacon']; W = 23; H = len(S); T = 1 - H

SE = ["...........kkk.........", "..........kyyYk........", ".........kyBBYok.......", "........kyBBBYBok......", "........kyBBBYBok......",
      "........kyyyyYyok......", "........kfffffffk......", "........kfffefefk......", "........kkfffffkk......", ".......kCBkfffkBk......",
      "......kCBBBkkkbBbk.....", "....kCBBBBBwWdwBBbk....", "....kCBBkHawWdwakbk....", "....kkkkHaawWdwadkk....", ".....kkkHaawWdwadkk....",
      ".....kkrrrrrrrrrssk....", ".....kHaaaawWdwadk.....", ".....kHaaaawWdwadk.....", "....kHaaaaawWdwaadk....", "....kHadaaawWdwadak....",
      "....kHadaaayYdyadak....", "...kHaadaaaadaadaadk...", "...kDddDdddDdddDddDk...", "...kkkkkuukkkkkuukkk...", "........kk.....kk......"]
E = ["..........kk...........", ".........kyYk..........", ".........kyBYk.........", "........kyBBBYk........", "........kyBBBYk........",
     "........kyyyyYk........", "........kBBfffk........", "........kBBffek........", "........kkBfffk........", "......kCBBkffk.........",
     ".....kCBBBBkkwk........", "....kCBBBBBBBwWk.......", "....kCBBBBBBkwWk.......", "....kkkkkkkHawWk.......", "....kHaaaaaaawWk.......",
     "....kkrrrrrrrrrk.......", "....kHaadaaaawWk.......", "....kHaadaaaawWk.......", "...kHaaadaaaaawWk......", "...kHadaadaaaawWk......",
     "...kHadaadaaaayYk......", "..kHaadaadaaaadaak.....", "..kDddDddDdddDddk......", "...kkkkkuukkkuuukk.....", "........kk...kkkk......"]
NE = ["...........kkk.........", "..........kyyyk........", ".........kyBBBok.......", "........kyBBBBBok......", "........kyBBBBBok......",
      "........kyyyyyyok......", "........kCBoBoBbk......", "........kCBoBoBbk......", "........kkBoBoBkk......", ".......kCBByByBBbk.....",
      "......kCBBBBBBBBBbk....", "....kCBBBBBBBBBBBbk....", "....kCBBBBbBBBBBBbk....", "....kkCBBBbBBBBBbkk....", ".....kkkkkkkkkkkkk.....",
      ".....kkrrrrrrrrrrk.....", ".....kHaaadaaaaadk.....", ".....kHaaadaaaaadk.....", "....kHaaaadaaaaaadk....", "....kHadaadaaadaadk....",
      "....kHadaadaaadaadk....", "...kHaadaaadaaadaadk...", "...kDddDdddDdddDddDk...", "...kkkkkuukkkkkuukkk...", "........kk.....kk......"]
N = ["..........kkk..........", ".........kyyyk.........", "........kyBBBok........", ".......kyBBBBBok.......", ".......kyBBBBBok.......",
     ".......kyyyyyyok.......", ".......kCBoBoBbk.......", ".......kCBoBoBbk.......", ".......kkBoBoBkk.......", "......kCBByByBBbk......",
     ".....kCBBBBBBBBBbk.....", "....kCBBBBBBBBBBBbk....", "....kCBBBBBbBBBBBbk....", "....kkCBBBBbBBBBbkk....", ".....kkkkkkkkkkkkk.....",
     ".....kkrrrrrrrrrrrk....", ".....kHaaaadaaaadk.....", ".....kHaaaadaaaadk.....", "....kHaaaaadaaaaadk....", "....kHadaaadaaadadk....",
     "....kHadaaadaaadadk....", S[21], S[22], S[23], S[24]]
# From the side the robe hangs a pixel behind the mitre: nudge rows 11 down one to the right so the hem sits under him, not trailing.
E = E[:11] + ['.' + r[:-1] for r in E[11:]]


def relit(rows):
    """The other side of him, with the light still coming from the left (outline edges, the mitre's gold edge, the stole's lit band)."""
    out = []
    for i, r in enumerate(rows):
        r = r[::-1]
        for a, b in (('kd', 'kH'), ('Hk', 'dk'), ('kb', 'kC'), ('Ck', 'bk'), ('ko', 'ky'), ('yk', 'ok')): r = r.replace(a, b)
        if i >= 11: r = r.replace('Ww', 'wW').replace('Yy', 'yY')
        out.append(r)
    return out


BODY = {'s': S, 'se': SE, 'e': E, 'ne': NE, 'n': N, 'nw': relit(NE), 'w': relit(E), 'sw': relit(SE)}
BODY['sw'][15] = S[15]                                         # his left hand on the belt stays on the side toward you
for v, r in BODY.items(): assert len(r) == H and all(len(q) == W for q in r), (v, [(i, len(q)) for i, q in enumerate(r) if len(q) != W])
ORDER = ['s', 'se', 'e', 'ne', 'n', 'nw', 'w', 'sw']
V = {'s': (0, 1), 'se': (1, 1), 'e': (1, 0), 'ne': (1, -1), 'n': (0, -1), 'nw': (-1, -1), 'w': (-1, 0), 'sw': (-1, 1)}
FAR = {'n', 'nw', 'w'}                                          # his right arm is on the far side: drawn behind him
REST = {'s': [(-6, 12), (-10, 13)], 'se': [(-5, 12), (-9, 13)], 'sw': [(-6, 12), (-10, 13)], 'e': [(0, 12), (3, 15), (7, 14)],
        'w': [(0, 12), (-3, 15), (-7, 14)], 'ne': [(5, 12), (9, 13)], 'n': [(6, 12), (10, 13)], 'nw': [(6, 12), (10, 13)]}
BOOTS = {'s': (-4, 3), 'n': (-4, 3), 'se': (-3, 4), 'ne': (-3, 4), 'sw': (-5, 2), 'nw': (-5, 2)}


def stole_swing(row, o):
    """Shift the stole's run in this row by o, robe filling where it was."""
    idx = [i for i, c in enumerate(row) if c in 'wWyY']
    if not idx or not o: return row
    a, b = idx[0], idx[-1]; seg = row[a:b + 1]; r = list(row)
    for i in range(a, b + 1): r[i] = 'a'
    for j, c in enumerate(seg):
        if r[a + j + o] not in 'k.': r[a + j + o] = c
    return ''.join(r)


def body(v, dn=0, lean=0, beat=None, hand=True):
    """His robe, no right arm. dn: a pixel down (a breath, or a foot landing). lean: his top half rolls this far across. beat 0-3: a step."""
    rows = list(BODY[v])
    if not hand: rows[15] = rows[15].replace('s', 'r')
    side = v in ('e', 'w'); dx = V[v][0]
    if beat is not None and not side:                         # the stole's lower end swings a beat behind the hem
        o = (0, -1, 0, 1)[beat]
        for y in range(17, 21): rows[y] = stole_swing(rows[y], o)
    r = L.breathe(rows, H - 6) if dn else rows; px = L.grid(r, W); out = {}
    for (x, y), c in px.items():
        if beat is not None and y == 0: continue              # the boots are put in below
        s = 0 if y > -H * 0.42 else max(-1, min(1, lean)) if y > X.HOODN['deacon'] - H else lean
        if beat is not None and y >= -4:
            if not side: s = (1, 0, -1, 0)[beat]                # the bell swings to one side and back
            elif beat % 2 == 0 and y >= -3 and x * dx < -1:     # side on: the hem's tail kicks out behind on each step
                s = -dx
                if x == -2 * dx: out.setdefault((x, y), c)
        if beat is not None and y == -1 and c == 'u': c = 'k'  # boot tops: only over a planted boot (put back below)
        out[(x + s, y)] = c
    if beat is not None and side:                             # side on: the stole's end swings forward on the passing steps
        if beat % 2 == 1:
            for (x, y), c in list(out.items()):
                if -7 <= y <= -4 and c in 'wWyY' and (x + dx, y) in out:
                    out[(x + dx, y)] = c; out[(x, y)] = 'a'
                    if (x + 2 * dx, y) not in out or out[(x + 2 * dx, y)] == '.': out[(x + 2 * dx, y)] = 'k'
    if beat is not None:                                      # boots: one planted, the other lifted out of sight under the hem
        if side: F = [(-5, 2), (2, 4)] if beat % 2 == 0 else [(-1, 3)]
        else: a, b = BOOTS[v]; F = [[(a, 2)], [(a, 2), (b, 2)], [(b, 2)], [(a, 2), (b, 2)]][beat]
        if side and dx < 0: F = [(-x0 - w + 1, w) for x0, w in F]
        for x0, w in F:
            for e in range(w): out[(x0 + e, 0)] = 'k'; out[(x0 + e, -1)] = 'u' if (x0 + e, -1) in out else 'k'
    return out


def rest_scepter(hx, hy, glint=False):
    """The approved front scepter, dot for dot (cult_looks.frame): an 8 px rod, the 3x5 head, the glint on frames 9-10."""
    px = rim({(hx, y): 'o' for y in range(hy - 5, hy + 3)}); px.update(rim(stamp([".Y.", "yYy", "yry", "yYy", ".o."], hx - 1, hy - 10)))
    if glint: px[(hx, hy - 9)] = 'W'
    return px


def figure(v, i, dn=0, beat=None):
    """Standing (beat None: the approved 12-frame idle) or walking with the idle's glint still on the scepter."""
    lean = (-1, 0, 1, 0)[beat] if beat is not None and v not in ('e', 'w') else 0      # his weight rolls onto the planted foot
    B = body(v, dn, lean, beat); y0 = T + dn
    P = [(x + (lean if j == 0 else 0), y0 + y) for j, (x, y) in enumerate(REST[v])]
    st = rest_scepter(*P[-1], i in (9, 10)); arm = L.arm(*P)
    if v in FAR: return over(st, arm, B)
    return over(B, st, arm)


IDLE_MS = [160] * 12
WALK_MS = 170                                                  # same speed as the ashcaller (spd 27): the weight is in the roll, not the rate
def idle(v): return [figure(v, i, int(3 <= i <= 8)) for i in range(12)]
def walk(v): return [figure(v, i, (1, 0, 1, 0)[i % 4], i % 4) for i in range(12)]


# ---- the bonk ----
UPPER, FORE = 5, 5
SH = {'s': ((-6, 11), (6, 11)), 'se': ((-5, 11), (6, 11)), 'sw': ((-6, 11), (5, 11)), 'e': ((0, 11), (1, 11)), 'w': ((0, 11), (-1, 11)),
      'ne': ((5, 11), (-5, 11)), 'n': ((6, 11), (-6, 11)), 'nw': ((5, 11), (-6, 11))}           # right shoulder, left shoulder
#        wind: right hand up beside the mitre, scepter upright   wind2: both hands over the mitre   hit: both hands, the head on you
POSE = {'s':  dict(wind=((-8, 5), 98),  up=((0, 4), 90),   hit=((0, 13), -90)),
        'se': dict(wind=((-7, 5), 100), up=((-1, 4), 96),  hit=((3, 13), -50)),
        'sw': dict(wind=((-8, 5), 98),  up=((1, 4), 84),   hit=((-3, 13), -130)),
        'e':  dict(wind=((-2, 5), 110), up=((-2, 4), 104), hit=((7, 10), 20)),
        'w':  dict(wind=((2, 5), 70),   up=((2, 4), 76),   hit=((-7, 10), 160)),
        'ne': dict(wind=((7, 5), 84),   up=((1, 4), 92),   hit=((3, 8), 62)),
        'n':  dict(wind=((8, 5), 88),   up=((0, 4), 90),   hit=((0, 8), 90)),
        'nw': dict(wind=((8, 5), 92),   up=((-1, 4), 88),  hit=((-3, 8), 118))}


# From behind (n, ne, nw): where the scepter's head lands (ahead of him, hidden behind his shoulders), his hands (right, left) low ahead of
# him, and the rod's angle (pointing down and away). Drawn behind his body, so only the sleeves on his shoulders and the sparks show.
AWAY_IMPACT = {'n': (0, 9), 'ne': (2, 9), 'nw': (-2, 9)}
AWAY_HANDS = {'n': ((-1, 10), (1, 10)), 'ne': ((0, 10), (2, 10)), 'nw': ((-2, 10), (0, 10))}
AWAY_FLARE = [(-8, -2), (8, -2), (-9, 0), (9, 0), (-8, -4), (8, -4), (-10, -3), (10, -3), (-8, 3), (8, 3)]   # wider, so the flare shows past his shoulders
AWAY_MID = {'n': ((1, 4), (-1, 4)), 'ne': ((2, 4), (0, 4)), 'nw': ((0, 4), (-2, 4))}   # hands mid-swing, hidden by the mitre
AWAY_DEG = {'n': -90, 'ne': -80, 'nw': -100}


def ik(sh, hd, v):
    """Elbow for an arm from sh to hd with UPPER / FORE: bent outward (front and back views) or down (side views)."""
    d = math.dist(sh, hd); assert d <= UPPER + FORE + 0.01, (v, sh, hd, 'out of reach')
    h = math.sqrt(max(0, UPPER ** 2 - (d / 2) ** 2)); m = ((sh[0] + hd[0]) / 2, (sh[1] + hd[1]) / 2)
    n = (-(hd[1] - sh[1]) / (d or 1), (hd[0] - sh[0]) / (d or 1))
    c = [(round(m[0] + s * h * n[0]), round(m[1] + s * h * n[1])) for s in (1, -1)]
    if v in ('e', 'w'): return max(c, key=lambda p: p[1])
    return max(c, key=lambda p: abs(p[0]) * (1 if p[0] * sh[0] >= 0 else -1))


def limb(P, dn=0):
    """A 2 px sleeve, lit edge on top (flat runs) or on the left (steep runs), elbow filled, bare hand at the end, outlined (dir_ashcaller)."""
    P = [(x, T + y + dn) for x, y in P]; px = {}
    for a, b in zip(P, P[1:]):
        steep = abs(b[1] - a[1]) > abs(b[0] - a[0])
        for x, y in Z.line(a, b): px.setdefault((x + 1, y) if steep else (x, y + 1), 'd')
    ex, ey = P[1]
    for q in ((ex + 1, ey), (ex, ey + 1), (ex + 1, ey + 1)): px.setdefault(q, 'd')
    for a, b in zip(P, P[1:]):
        for q in Z.line(a, b): px[q] = 'm'
    px[P[-1]] = 's'
    return L.rim(px)


def arm2(v, sh, hd, dn=0):
    if math.dist(sh, hd) <= UPPER: return limb([sh, ((sh[0] + hd[0]) // 2, (sh[1] + hd[1]) // 2), hd], dn)
    return limb([sh, ik(sh, hd, v), hd], dn)


def head_at(g, deg, dn=0):
    d = math.radians(deg); return round(g[0] + math.cos(d) * 8.4), round(T + g[1] + dn - math.sin(d) * 8.4)


def streak(a, m, b, w, hot, cool):
    """The scepter head's path from a to b, pulled toward m: thin where it starts, hot inside (dir_ashcaller)."""
    px = {}
    for j in range(201):
        t = j / 200; u = 1 - t; x, y = (u * u * a[q] + 2 * u * t * m[q] + t * t * b[q] for q in (0, 1))
        d = [2 * u * (m[q] - a[q]) + 2 * t * (b[q] - m[q]) for q in (0, 1)]; l = math.hypot(*d) or 1; n = (d[1] / l, -d[0] / l)
        k = w * (0.15 + 0.85 * min(1, t * 1.3))
        for e in range(int(k * 2) + 1):
            p = (round(x + n[0] * (e / 2 - k / 2)), round(y + n[1] * (e / 2 - k / 2))); c = hot if e / 2 < k * 0.5 else cool
            if p[1] <= 0 and px.get(p) != hot: px[p] = c
    return px


def lay(v, B, sc, ra, la, fx=None):
    """Behind him from the back; side on the far arm goes under; toward you everything is in front, hands over the rod."""
    fx = fx or {}
    if v in ('n', 'ne', 'nw'): return over(ra, la, sc, B, fx) if v != 'n' else over(sc, ra, la, B, fx)
    if v == 'e': return over(la, B, sc, ra, fx)
    if v == 'w': return over(ra, B, sc, la, fx)
    return over(B, fx, sc, ra, la)


def attack(v):
    """{wind, wind2, smear, hit, rec}: the approved bonk, turned to face every way."""
    q = POSE[v]; dx, dy = V[v]; rs, ls = SH[v]; g0 = q['up']; g1 = q['hit']
    (wh, wd) = q['wind']
    wind = lay(v, body(v, lean=-dx), scepter((wh[0], T + wh[1]), wd), arm2(v, rs, wh), {})
    wind2 = lay(v, body(v, lean=-dx, hand=False), scepter((g0[0][0], T + g0[0][1]), g0[1]),
                arm2(v, rs, (g0[0][0], g0[0][1] + 1)), arm2(v, ls, (g0[0][0], g0[0][1])))
    a = head_at(*g0); b = head_at(*g1, dn=1); mid = ((a[0] + b[0]) / 2 + (dx * 5 if dx else -9), (a[1] + b[1]) / 2 - (4 if dy >= 0 and dx else 0))      # straight toward you or away, it bows out past his scepter side so it never covers his face
    ra = arm2(v, rs, g1[0], 1); la = arm2(v, ls, (g1[0][0] - (dx or 0) * 0, g1[0][1] - 1), 1)
    smear = lay(v, body(v, 1, dx, hand=False), scepter((g1[0][0], T + g1[0][1] + 1), g1[1]), ra, la, streak(a, mid, b, 3, 'Y', 'y'))
    hit = lay(v, body(v, 1, dx, hand=False), scepter((g1[0][0], T + g1[0][1] + 1), g1[1]), ra, la,
              {(b[0] + x, b[1] + y): 'YYYYyy'[j % 6] for j, (x, y) in enumerate(BONK) if b[1] + y <= 0})
    if dy < 0:      # owner, Dec 20: from behind he was bonking his own mitre. From-behind rule (dir_ashcaller cast, AWAY_HIT): raised up over
        # the mitre, then brought DOWN in front of him, away from you: the head arcs over the top and drops out of sight behind his
        # shoulders; only the sparks flare out past his head where it lands. Hands end low ahead of him, so just the sleeves show.
        ih = AWAY_IMPACT[v]; c = (ih[0], T + ih[1] + 1); top = ((a[0] + c[0]) / 2 + 7 + dx * 2, T - 6)      # bows out on his scepter side as it comes over
        hd = AWAY_HANDS[v]; ra = arm2(v, rs, hd[0], 1); la = arm2(v, ls, hd[1], 1)
        sc = scepter((hd[0][0], T + hd[0][1] + 1), AWAY_DEG[v])
        mh = AWAY_MID[v]; smear = over(streak(a, top, c, 3, 'Y', 'y'), scepter((mh[0][0], T + mh[0][1] + 1), AWAY_DEG[v]),
                                       arm2(v, rs, mh[0], 1), arm2(v, ls, mh[1], 1), body(v, 1, dx, hand=False))   # mid-swing: elbows up and out
        burst = {(c[0] + x, c[1] + y): 'YYYYyy'[j % 6] for j, (x, y) in enumerate(BONK + AWAY_FLARE) if c[1] + y <= 0 and y >= -4}   # only below the mitre's band: never a halo on his hat
        hit = over(burst, sc, ra, la, body(v, 1, dx, hand=False))
    rh = (rs[0] + (4 if rs[0] > 0 else -4), 10) if dy < 0 else (rs[0] + (dx * 3 if dx else -2), 9); rd = 75 if dy < 0 else 90 - 35 * dx    # from behind it tips outward, never back across his mitre; from behind it comes back down outside him, where you can see it
    rec = lay(v, body(v), scepter((rh[0], T + rh[1]), rd), arm2(v, rs, rh), {})
    if dy < 0: rec = over(scepter((rh[0], T + rh[1]), rd), arm2(v, rs, rh), body(v))        # from behind: hand over the rod, like north
    return {'wind': wind, 'wind2': wind2, 'smear': smear, 'hit': hit, 'rec': rec}


VIEWS = {v: {'stand': figure(v, 0), 'idle': idle(v), 'walk': walk(v)} for v in ORDER}
BITES = {v: attack(v) for v in ORDER}
EATK = [0.42, 0.05, 0.1, 0.07]; TELL = X.TELL['deacon']      # EATK_T.deacon in js/anim.js; wind2 takes TELL of the wind-up
GAME_VIEWS = ('e', 'w', 's', 'n')                             # js/render.js dirBite picks only these four for a strike


def plain(v, dn=0, beat=None):
    """figure() without the idle's glint: the stand and walk pictures the game stores."""
    f = figure(v, 0, dn, beat); return f


def export():
    """For the game (tools/wolf_export.py), same shape as dir_cult.export() / dir_ashcaller.export(): v (stand, walk x4, idle patches: his
    breathing and the scepter's glint), b (strikes incl. wind2, the held tell), tell, far. x = 0 his middle, y = 0 the row his feet stand on."""
    patch = __import__('wolf_export').patch
    bodies = [plain(v, dn, b) for v in ORDER for dn in (0, 1) for b in (None, 0, 1, 2, 3)] + [f for v in ORDER for f in VIEWS[v]['idle']]
    half = max(abs(x) for f in bodies for x, y in f)
    out = {'por': 1, 'pal': PAL, 't': EATK, 'tell': TELL, 'ms': IDLE_MS, 'v': {}, 'b': {}, 'far': sorted(FAR)}
    grid = lambda f: X.cut([f], half)[0]
    top = min(y for f in bodies for x, y in f)
    grid = lambda f: [''.join(f.get((x, y), '.') for x in range(-half, half + 1)) for y in range(top, 1)]
    def pose(f): p = X.pose(f); return {'rows': p['rows'], 'ox': half - p['ax'], 'by': p['by']}
    for v in ORDER:
        st = grid(plain(v)); wk = [grid(plain(v, (1, 0, 1, 0)[b], b)) for b in range(4)]
        out['v'][v] = {'stand': st, 'walk': wk, 'idle': [patch(st, grid(f)) for f in VIEWS[v]['idle']]}
        if v in GAME_VIEWS: out['b'][v] = {k: pose(f) for k, f in BITES[v].items()}
    return out


# ---- pictures ----
BG = (70, 72, 64)                                             # plain dark ground; pictures at the game's own colours, never brightened
RGB = {k: tuple(int(h[i:i + 2], 16) for i in (1, 3, 5)) for k, h in PAL.items()}
NAMES = dict(s='South', se='South-east', e='East', ne='North-east', n='North', nw='North-west', w='West', sw='South-west')
CW, CH, GY = 50, 46, 38                                        # one cell in game pixels; GY = his feet row in the cell


def draw(im, f, cx, gy, box):
    for (x, y), c in f.items():
        if box[0] <= cx + x < box[2] and box[1] <= gy + y < box[3]: im.putpixel((cx + x, gy + y), RGB[c])


def board(get, k, views=ORDER, cw=CW, ch=CH, gy=GY, cols=4, guide=False, label=True):
    """Cells of cw x ch game pixels, enlarged k times (nearest), the compass name big in each corner."""
    im = Image.new('RGB', (cw * cols, ch * -(-len(views) // cols)), BG)
    for j, v in enumerate(views):
        x, y = j % cols * cw, j // cols * ch; draw(im, get(v), x + cw // 2, y + gy, (x, y, x + cw, y + ch))
        if guide:
            for r in (0, 6, 7, 11, 15, 22, 24):
                for q in range(0, cw, 3): im.putpixel((x + q, y + gy + T + r), (255, 80, 200))
    im = im.resize((im.width * k, im.height * k), Image.NEAREST)
    if label:
        d = ImageDraw.Draw(im); d.fontmode = '1'; font = ImageFont.load_default(size=34)
        for j, v in enumerate(views): d.text((j % cols * cw * k + 8, j // cols * ch * k + 6), NAMES.get(v, '') if isinstance(v, str) else '', fill=(240, 236, 220), font=font)
    return im


def clips(out, k=10):
    B = lambda get: board(get, k, cols=2)      # owner, Dec 20: bigger, 2 across (s|se, e|ne, n|nw, w|sw)
    gif(out + '/deacon-stand.gif', [B(lambda v: VIEWS[v]['idle'][i]) for i in range(12)], IDLE_MS)
    gif(out + '/deacon-walk.gif', [B(lambda v: VIEWS[v]['walk'][i]) for i in range(12)], [WALK_MS] * 12)
    F, D = [], []
    for i in range(4): F.append(B(lambda v: VIEWS[v]['idle'][i])); D.append(160)
    for n, t in (('wind', EATK[0] * (1 - TELL)), ('wind2', EATK[0] * TELL), ('smear', EATK[1]), ('hit', EATK[2]), ('rec', EATK[3])):
        F.append(B(lambda v: BITES[v][n])); D.append(t * 1000)
    for i in range(8, 12): F.append(B(lambda v: VIEWS[v]['idle'][i])); D.append(160)
    gif(out + '/deacon-attack.gif', F, D)


if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    for i in range(12):
        un = {(x - L.W // 2 - 4, y - L.GY): c for (x, y), c in L.frame('deacon', i).items()}
        assert un == VIEWS['s']['idle'][i], ('the front must stay the approved picture', i, set(un.items()) ^ set(VIEWS['s']['idle'][i].items()))
    board(lambda v: VIEWS[v]['stand'], 8, guide=True).save(out + '/turntable.png')
    strip = lambda name, fs, n, k=5: board(lambda q: fs(q[0])[q[1]], k, [(v, i) for v in ORDER for i in range(n)], cols=n * 2, label=False).save(out + '/' + name)
    strip('walk.png', lambda v: VIEWS[v]['walk'], 4); strip('attack.png', lambda v: list(BITES[v].values()), 5)
    used = {c for v in ORDER for f in VIEWS[v]['idle'] + VIEWS[v]['walk'] + list(BITES[v].values()) for c in f.values()}; assert used <= set(PAL), used - set(PAL)
    clips(out); export(); print('ok', out)
