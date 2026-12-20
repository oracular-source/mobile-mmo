"""Brother Iris's entrance, three takes as the puppet (Art 1, card MALREC12 part 2, DRAFT, showcase only: no game file changes).

The owner's entrance rules (MALREC4/7, Dec 16-19): the sanctum is dark and no light shows before its source (the room stays
dark until his fires catch); he can be hit the whole time (the first hit wakes him, as today); his eye never blinks, it stares;
the move flows and the whole body moves (never a couple of rows stretched); pictures, not code (ENG1): every frame of him here
is a pixel picture built from the same parts as his game pictures (tools/malrec_take_a.py, via tools/malrec_export.py's
figure()): his body, hood, crown, eye, sleeves and threads, posed and re-drawn per frame; only the light, his two coal orbs'
flight (the game's own orb paths, as in the live entrance) and the candle ripple are the game's code.

  A  "hauled up"   the empty robe sits slumped in a heap at the altar, hood bowed, threads slack and dark. When you come near
                   the threads draw taut one by one and haul him up off the floor into his hover (the hood comes up last, a beat
                   behind the shoulders, the sleeves are lifted by their cuffs a beat after that); the eye opens and stares,
                   fire glows in both cuff mouths and the two coal orbs drop out, and the candles catch in a ripple toward you.
  B  "the hanged"  he hangs high and limp from two threads in the dark, swaying a little, sleeves dangling, robe hanging long
                   and narrow. When you come near only the eye lights, in the dark, and stares at you (a held beat); then the
                   threads flare and he drops into his hover, bouncing on the threads, the robe flaring and the sleeves flung
                   up; fire spills out of both cuffs, then the candle ripple.
  C  "stitched"    the robe lies flat in a pile on the floor, no eye in the hood. When you come near the eye rolls in across the
                   floor and into the hood; ember threads come down from the dark and stitch into the cloth; the robe fills from
                   the hem up (hem, then body, then the hood stands up last), the sleeves are lifted, and the orbs come out from
                   under his hem; then the candle ripple.

Filmed in the real sanctum (Dungeon 1 floor 2) by the real game at its true light: the page is opened like tools/showcase/film.py
and, in the page only, the entrance's draw and timings are swapped for the take being filmed (nothing in js/ is changed). The
player walks in from the south and wakes him; the take plays, then about a second of the fight's idle.
  python3 tools/malrec_entrance_takes.py            -> docs/media/clips/v<ver>-iris-entrance-a/b/c.gif, strips in /tmp/iris_ent/
  python3 tools/malrec_entrance_takes.py --strips   -> just the frame strips (no filming)"""
import asyncio, base64, io, json, math, os, re, sys
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
ROOT = os.path.dirname(HERE)
import malrec_take_a as A        # noqa: E402  (his parts)
import malrec_export as X        # noqa: E402  (the letters his game pictures use)

TMP = '/tmp/iris_ent'
CLIPS = os.path.join(ROOT, 'docs', 'media', 'clips')
TOP = -74                         # the top of his game box: threads stop here like in his game pictures
RAISED = (22, 4)                  # the top cuffs' thread point in his hover (model sheet)
HANG = (14, 25)                   # a sleeve hanging limp: the cuff by his side, the bell down along the robe


def ease(u): u = max(0., min(1., u)); return u * u * (3 - 2 * u)
def lerp(a, b, u): return a + (b - a) * u


# ---------------- one picture of him ----------------
def eye_level(px, lvl):
    """lvl 0: empty dark hood; 1: only the iris glows dimly in the dark; 2: the iris lit, the ball still dark; 3: the full eye."""
    if lvl >= 3: return px
    for p, c in list(px.items()):
        if c in ('E1', 'E0', 'EV', 'EW', 'I2'):
            px[p] = 'h' if lvl < 2 or c != 'I2' else 'I1'
        if c in ('I1',) and lvl < 2: px[p] = 'I0'
        if lvl == 0 and c in ('I0', 'I1', 'I2'): px[p] = 'h'
        if lvl == 0 and c == 'k' and A.opening(p[0], p[1]): px[p] = 'h'
    return px


def pose(t=0, *, lift=8., look=1, eye=3, bow=0., lean=0., sink=0., sy=1., sx_hem=1., sx_mid=1., fill=1.,
         sl=(RAISED, RAISED), tip=0., glow=0, threads=None, sparks=(), rag=None, hood_on=True):
    """His picture in game pixels {(x, y): letter} (y 0 = the floor). Parts are drawn in his body coords (x from his middle,
    r = rows from the hood tip, the model sheet), then posed as a whole:
      lift    float gap under the hem (8 in his hover, 0 = the hem on the floor)
      sy      height of the robe below the hood (1 = as drawn; smaller = sagging/heaped, the rows fold down together)
      sx_hem / sx_mid   width at the hem / at the waist (wider = cloth pooling on the floor, narrower = hanging limp)
      fill    0..1 how far up the robe has filled (C: the hem fills first; rows above the fill line lie folded flat)
      bow     0..1 the hood tipped forward (its opening goes under the brim, it sinks into the shoulders)
      lean    px the hood tip leans sideways (the hood tips over, the shoulders follow a little)
      sink    rows the whole hood sinks into the shoulders
      sl      the two cuffs' thread points (sleeve shapes from the model sheet)
      threads list of (anchor name, glow 0..2, slack 0..1, reach 0..1), drawn after the pose; None = the usual five, lit
    Returns (pixels, anchors)."""
    bpx = A.body(t, look, (t * .7) if rag is None else rag)
    bpx = eye_level(bpx, eye)
    hood = {p: c for p, c in bpx.items() if p[1] < 18}
    # sleeves go under the body: re-lay the body's own lower pixels over them
    sle = {p: c for p, c in A.sleeve(-1, 13, 18, *sl[0], 0, tip, glow, t).items()}
    sle.update(A.sleeve(1, 13, 18, *sl[1], 0, tip, glow, t))
    low_body = {p: c for p, c in bpx.items() if p[1] >= 18}
    lowlayer = dict(sle); lowlayer.update(low_body)
    # ---- the lower body: rows fold down toward the hem (sy), width follows sx_mid..sx_hem, fill folds the top flat ----
    hem_r = A.H + 3                                      # bottom of the rags
    base_y = -lift                                       # game row just under the rags' bottom
    rows_src = sorted(set(r for (_, r) in lowlayer))
    r0 = min(rows_src); r1 = max(rows_src)
    def fwd_y(r):                                        # source row -> game row (from the bottom up)
        d = (hem_r - r) * sy
        if fill < 1:                                     # rows above the fill line are folded flat on top
            fl = (hem_r - 18) * fill
            if hem_r - r > fl: d = fl * sy + (hem_r - r - fl) * sy * .18
        return base_y - d
    def wscale(r):
        u = max(0., min(1., (r - 18) / (hem_r - 18)))
        return lerp(sx_mid, sx_hem, u)
    out = {}
    ys = {}
    for r in range(r0, r1 + 1): ys[r] = fwd_y(r)
    # inverse: every game row between the top and bottom picks the nearest source row (no holes)
    ytop, ybot = math.floor(min(ys.values())), math.ceil(max(ys.values()))
    for y in range(ytop, ybot + 1):
        r = min(ys, key=lambda q: abs(ys[q] - y))
        if abs(ys[r] - y) > 1.2: continue
        k = wscale(r)
        xs = [x for (x, rr) in lowlayer if rr == r]
        if not xs: continue
        for x in range(math.floor(min(xs) * k) - 1, math.ceil(max(xs) * k) + 2):
            sx = round(x / k)
            c = lowlayer.get((sx, r))
            if c is not None: out[(x, y)] = c
    shoulder_y = ys[18]
    # ---- the hood: squashed by the bow, its opening under the brim, sunk and leaning ----
    hy = 1 - .38 * bow
    hood_b = {}
    for (x, r), c in hood.items():
        if bow > 0 and A.opening(x, r) and r < 9 + 7 * bow: c = 'S1' if x > -6 else 'S2'
        if bow > .5 and A.opening(x, r) and c not in ('S1', 'S2'): c = 'h'
        hood_b[(x, r)] = c
    hood_px = {}
    bottom = shoulder_y + 1 + sink + 2 * bow
    rows_h = sorted(set(r for (_, r) in hood_b))
    yh = {r: bottom - (18 - r) * hy for r in rows_h}
    for y in range(math.floor(min(yh.values())), math.ceil(max(yh.values())) + 1):
        r = min(yh, key=lambda q: abs(yh[q] - y))
        if abs(yh[r] - y) > 1: continue
        sh = round(lean * (1 - r / 18.))
        for (x, rr), c in hood_b.items():
            if rr == r: hood_px[(x + sh, y)] = c
    if hood_on: out.update({p: c for p, c in hood_px.items()})
    # anchors for the threads (game coords)
    top_y = min(y for (_, y) in hood_px) if hood_px else shoulder_y
    an = {'hood': (round(lean), round(top_y) - 1), 'shL': (-12 + round(lean * .3), round(shoulder_y - 3)),
          'shR': (12 + round(lean * .3), round(shoulder_y - 3))}
    for s, nm, (wx, wy) in ((-1, 'cL', sl[0]), (1, 'cR', sl[1])):
        k = wscale(wy) if wy >= 18 else sx_mid
        an[nm] = (round(s * wx * k), round(fwd_y(wy) - 2) if wy >= 18 else round(shoulder_y - (18 - wy) * sy - 2))
    out = {(x, round(y)): c for (x, y), c in out.items()}
    out = A.rim(out)
    # threads
    thr = {}
    for nm, g, slack, reach in (threads if threads is not None else [(n, 1, 0, 1) for n in ('hood', 'shL', 'shR', 'cL', 'cR')]):
        if nm not in an or reach <= 0: continue
        ax, ay = an[nm]
        hx = round(ax * .55)                              # they draw together toward one hidden hand far above
        pts = A.line(ax, ay - 1, hx, TOP)
        n = len(pts)
        show = max(1, round(n * reach))
        for i, (px_, py) in enumerate(pts):
            j = n - 1 - i                                 # j: from the top down (a thread coming down shows its top first)
            if j >= show: continue
            u = i / max(1, n - 1)
            dx = round(slack * 5 * math.sin(math.pi * u) * (1 if ax >= 0 else -1))   # a slack thread bows out and sags
            if g <= 0: c = 'T0'
            elif g < 1: c = 'T1' if i < 3 else 'T0'
            else:
                L = 1 if g < 2 else 2
                c = 'T3' if i < 2 * L else 'T2' if i < 6 * L else 'T1' if i < 14 * L else 'T0'
            if reach < 1 and j == show - 1: c = 'T3'      # the bright tip of a thread coming down
            p = (px_ + dx, py)
            if c == 'T0' and p in out: continue
            thr.setdefault(p, c)
    out.update(thr)
    for (x, y, c) in sparks: out[(x, y)] = c
    return out, an


def to_rows(px):
    """{(x,y): letter} -> (box, rows) in his game letters (malrec8.js palette)."""
    xs = [p[0] for p in px]; ys = [p[1] for p in px]
    x0 = min(min(xs), -max(xs)); x1 = -x0                 # symmetric round x 0, odd width (drawPose never shifts it)
    y0, y1 = min(ys), max(ys)
    rows = []
    for y in range(y0, y1 + 1):
        rows.append(''.join(X.KEY[px[(x, y)]] if (x, y) in px else '.' for x in range(x0, x1 + 1)))
    return [x0, y0, x1 - x0 + 1, y1 - y0 + 1], rows


# the little eye that rolls in (take C): a 7x7 ball, pale with his red iris, turning as it rolls
def eyeball(ph, look=0):
    px = {}
    for y in range(-3, 4):
        for x in range(-3, 4):
            d = math.hypot(x, y)
            if d > 3.3: continue
            c = 'E0' if d > 2.4 else 'E1'
            ix = x - (math.cos(ph) * 1.6 if look is None else look); iy = y - (math.sin(ph) * .9 if look is None else 0)
            di = math.hypot(ix, iy)
            if di < 1.9: c = 'I1' if di > .8 else 'k'
            if (x, y) == (-1, -2): c = 'EW'
            px[(x, y)] = c
    return A.rim(px)


# ---------------- the takes ----------------
# A frame: {'px': pixels, 't': seconds, 'stage': candle ripple 0-4, 'lamp': his light radius, 'eyel': the eye's own little light
#           (0/1), 'shadow': floor shadow half-width}. 'fire': the game's orbs come out (0..1) at this point in time.
def F(px, t, stage=0, lamp=0, eyel=0, sh=17, **kw):
    d = {'px': px, 't': t, 'stage': stage, 'lamp': lamp, 'eyel': eyel, 'shadow': sh}; d.update(kw); return d


SLACK5 = lambda g=0, s=1.: [(n, g, s, 1) for n in ('hood', 'shL', 'shR', 'cL', 'cR')]


def tail(t0, frames, settle_from, n_idle=0):
    """The common end: the fight's raised hover, cuffs glowing, the orbs drop out (the game draws them), the candles ripple."""
    return frames


def take_a(look=1):
    """Slumped at the altar, hauled up by the threads. look: where the open eye looks (-2..2; the game picks it live)."""
    pray, rise = [], []
    slump = dict(lift=0, sy=.52, sx_hem=1.22, sx_mid=1.08, bow=1., sink=2, look=0, eye=0, sl=(HANG, HANG))
    for i in range(8):                                    # praying: the heap breathes, the hood nods a pixel, threads hang dark
        b = (0, 0, 1, 1, 1, 0, 0, 0)[i]; ln = (0, 0, 0, -1, -1, -1, 0, 0)[i]
        px, _ = pose(i, **dict(slump, sink=2 - b, lean=ln), threads=SLACK5(0, 1.))
        pray.append(F(px, .16, sh=21))
    # the haul: (t, lift, sy, hem, mid, bow, sink, lean, cuff u 0..1, eye, taut threads lit, s)
    # a = which threads have pulled: 1 hood only ... the shoulders first, then the hood, then the cuffs (follow-through)
    plan = [
        # threads draw taut one after another, the heap twitches
        (.10, 0, .52, 1.22, 1.08, 1., 2, 0, 0, 0, {'shL': (1, 0), 'shR': (0, .8), 'hood': (0, 1), 'cL': (0, 1), 'cR': (0, 1)}),
        (.10, 0, .55, 1.20, 1.08, 1., 2, 1, 0, 0, {'shL': (1, 0), 'shR': (1, 0), 'hood': (0, .7), 'cL': (0, 1), 'cR': (0, 1)}),
        (.10, 1, .62, 1.15, 1.06, 1., 2, 1, 0, 0, {'shL': (2, 0), 'shR': (2, 0), 'hood': (1, .3), 'cL': (0, .8), 'cR': (0, .8)}),
        # hauled up: the shoulders lead, the robe unfolds from the floor, the hood still hangs bowed
        (.08, 3, .74, 1.08, 1.03, 1., 1, 1, .1, 0, {'shL': (2, 0), 'shR': (2, 0), 'hood': (1, 0), 'cL': (1, .5), 'cR': (1, .5)}),
        (.08, 6, .88, 1.02, 1.0, .9, 1, 0, .25, 0, {'shL': (2, 0), 'shR': (2, 0), 'hood': (2, 0), 'cL': (1, .3), 'cR': (1, .3)}),
        (.08, 9, .98, .97, .98, .7, 0, -1, .45, 0, {'shL': (2, 0), 'shR': (2, 0), 'hood': (2, 0), 'cL': (2, 0), 'cR': (2, 0)}),
        (.10, 11, 1.03, .95, .98, .4, 0, -1, .7, 0, {'shL': (2, 0), 'shR': (2, 0), 'hood': (2, 0), 'cL': (2, 0), 'cR': (2, 0)}),
        # overshoot, the hood snaps up, the sleeves swing up past their place
        (.10, 10, 1.01, 1.0, 1.0, .1, 0, 0, 1.08, 1, {'shL': (2, 0), 'shR': (2, 0), 'hood': (2, 0), 'cL': (2, 0), 'cR': (2, 0)}),
        (.12, 8, .99, 1.02, 1.0, 0, 0, 0, .96, 2, {'shL': (1, 0), 'shR': (1, 0), 'hood': (1, 0), 'cL': (1, 0), 'cR': (1, 0)}),
        (.16, 8, 1.0, 1.0, 1.0, 0, 0, 0, 1.0, 3, {'shL': (1, 0), 'shR': (1, 0), 'hood': (1, 0), 'cL': (1, 0), 'cR': (1, 0)}),
    ]
    for i, (t, lift, sy, hem, mid, bow, sink, lean, cu, eye, th) in enumerate(plan):
        sl = tuple((round(lerp(HANG[0], RAISED[0], min(cu, 1.1))), round(lerp(HANG[1], RAISED[1], cu))) for _ in (0, 1))
        thr = [(n, th[n][0], th[n][1], 1) for n in ('hood', 'shL', 'shR', 'cL', 'cR')]
        px, _ = pose(20 + i, lift=lift, sy=sy, sx_hem=hem, sx_mid=mid, bow=bow, sink=sink, lean=lean, sl=sl, look=look, eye=eye, threads=thr)
        rise.append(F(px, t, sh=round(lerp(21, 17, min(1, lift / 8))), eyel=1 if eye >= 1 else 0))
    rise += fire_and_ripple(30, look=look)
    return pray, rise


def fire_and_ripple(t0, from_='top', look=1):
    """The shared end of A and B: fire glows in both cuff mouths, the whole puppet jolts as the orbs drop out (the game's orbs
    take over from here), then the candles catch one pair at a time toward you while he settles into his hover."""
    out = []
    jerk = (-1, -2, -2, 2, 1, 0)
    for i in range(6):
        g = min(4, i + 1) if i < 4 else 0
        cu = ((22, 4 + jerk[i]), (22, 4 + jerk[i]))
        b = (0, 1, 1, 0, 0, 0)[i]
        px, _ = pose(t0 + i, lift=8 + b, look=look, eye=3, sl=cu, glow=g if from_ == 'top' else 0,
                     threads=[(n, 2 if i < 3 else 1, 0, 1) for n in ('hood', 'shL', 'shR', 'cL', 'cR')])
        out.append(F(px, .1 if i < 3 else .09, stage=0, lamp=(6, 10, 14, 20, 26, 30)[i], eyel=1, fire=i >= 3))
    for i, st in enumerate((1, 2, 3, 4, 4)):
        b = (0, 0, 1, 1, 1)[i]; sw = round(math.sin(i * .9))
        px, _ = pose(t0 + 6 + i, lift=8 + b, look=look, eye=3, sl=((22, 4 + sw), (22, 4 - sw)))
        out.append(F(px, (.16, .16, .16, .16, .2)[i], stage=st, lamp=(34, 32, 30, 28, 26)[i], eyel=1, fire=True))
    return out


def take_b():
    """Hanging limp from two threads, the eye first, then the drop."""
    pray, rise = [], []
    hang = dict(lift=17, sy=1.06, sx_hem=.86, sx_mid=.94, bow=.85, sink=1, look=0, eye=0, sl=(HANG, HANG))
    two = lambda g, cu=0: [('hood', g, 0, 1), ('shL', g, 0, 1), ('shR', g, 0, 1), ('cL', cu, .9, 1), ('cR', cu, .9, 1)]
    sway = (0, 1, 1, 1, 0, -1, -1, -1)
    for i in range(8):                                    # a slow sway on the threads (the hood leans, the robe follows)
        px, _ = pose(i, **dict(hang, lean=sway[i], rag=i * .4), threads=two(0))
        pray.append(F(px, .2, sh=12))
    # the eye first: the hood lifts a little in the dark, the iris glows, then the whole eye: a held stare
    seq = [(.14, .7, 1, 0, 0), (.14, .55, 1, 1, 0), (.16, .45, 2, 1, 0), (.5, .4, 3, 1, 0)]
    for i, (t, bow, eye, eyel, ln) in enumerate(seq):
        px, _ = pose(10 + i, **dict(hang, bow=bow, eye=eye, look=1, lean=ln), threads=two(0))
        rise.append(F(px, t, sh=12, eyel=eyel))
    # the threads flare and he drops: falls past his hover, bounces on the threads, the robe flares, the sleeves are flung up
    drop = [  # (t, lift, sy, hem, mid, bow, cuff u, thread glow)
        (.06, 14, 1.06, .88, .95, .3, .1, 2), (.06, 8, 1.03, .94, .97, .2, .3, 2), (.06, 3, .9, 1.1, 1.03, .1, .55, 2),
        (.08, 5, .94, 1.06, 1.02, 0, .9, 2), (.08, 10, 1.04, .96, .99, 0, 1.12, 2), (.09, 9, 1.01, .99, 1.0, 0, 1.05, 2),
        (.1, 7, .99, 1.01, 1.0, 0, .97, 1), (.1, 8, 1.0, 1.0, 1.0, 0, 1.0, 1)]
    for i, (t, lift, sy, hem, mid, bow, cu, g) in enumerate(drop):
        sl = tuple((round(lerp(HANG[0], RAISED[0], min(cu, 1.1))), round(lerp(HANG[1], RAISED[1], cu))) for _ in (0, 1))
        px, _ = pose(20 + i, lift=lift, sy=sy, sx_hem=hem, sx_mid=mid, bow=bow, sl=sl, look=1, eye=3,
                     threads=[(n, g, 0, 1) for n in ('hood', 'shL', 'shR', 'cL', 'cR')])
        rise.append(F(px, t, sh=round(lerp(12, 17, min(1, (17 - lift) / 9))), eyel=1, lamp=4 if g == 2 else 0))
    rise += fire_and_ripple(40)
    return pray, rise


def take_c():
    """A flat pile; the eye rolls in; threads come down and stitch him upright from the hem."""
    pray, rise = [], []
    pile = dict(lift=0, sy=.2, sx_hem=1.36, sx_mid=1.3, bow=1., sink=1, look=0, eye=0, sl=(HANG, HANG), fill=.15, lean=-3)
    for i in range(6):                                    # the pile lies still; only its rags stir a little
        px, _ = pose(0, **dict(pile, rag=i * .6), threads=[])
        pray.append(F(px, .22, sh=22))
    # the eye rolls in from his right along the floor and hops into the hood
    hood_x, hood_y = -3, None
    base_px, an = pose(0, **pile, threads=[])
    top = min(y for (x, y) in base_px if abs(x - hood_x) < 3)
    roll = [(30, -4), (25, -4), (20, -4), (15, -4), (10, -5), (5, -8), (1, top + 5)]
    for i, (ex, ey) in enumerate(roll):
        px = dict(pose(0, **dict(pile, rag=6 * .6 + i * .3), threads=[])[0])
        ball = eyeball(-ex * .35, None if i < 6 else 1)
        for (x, y), c in ball.items(): px[(ex + x, ey + y)] = c
        rise.append(F(px, (.09, .08, .08, .08, .08, .1, .12)[i], sh=22, eyel=1))
    # the eye settles into the hood (the hood opening shows it, in the dark), threads come down from above, find the cloth
    for i in range(4):
        reach = (.3, .6, .85, 1.)[i]
        thr = [(n, 1, 0, reach) for n in ('hood', 'shL', 'shR', 'cL', 'cR')]
        px, _ = pose(0, **dict(pile, bow=.3, eye=3, look=1, rag=8), threads=thr)
        rise.append(F(px, .08, sh=22, eyel=1))
    # stitched upright from the hem: the hem fills and lifts first, then the body, the hood stands up last, the sleeves go up
    fillp = [  # (t, fill, sy, hem, mid, lift, bow, lean, cuff u, stitch sparks)
        (.09, .3, .42, 1.3, 1.24, 0, .3, -3, 0, 1), (.09, .45, .58, 1.22, 1.18, 0, .3, -3, 0, 1),
        (.09, .62, .72, 1.12, 1.1, 1, .3, -2, .1, 1), (.09, .8, .86, 1.04, 1.04, 2, .25, -2, .25, 1),
        (.09, .95, .96, 1.0, 1.0, 4, .2, -1, .45, 0), (.09, 1., 1.02, .98, .99, 6, .2, 0, .7, 0),
        (.1, 1., 1.02, .99, 1.0, 9, 0, 1, 1.08, 0), (.12, 1., 1.0, 1.0, 1.0, 8, 0, 0, 1., 0)]
    for i, (t, fl, sy, hem, mid, lift, bow, ln, cu, st) in enumerate(fillp):
        sl = tuple((round(lerp(HANG[0], RAISED[0], min(cu, 1.1))), round(lerp(HANG[1], RAISED[1], cu))) for _ in (0, 1))
        sp = []
        if st:                                            # stitches: bright points where the threads pull the cloth up the seam
            ytop = -lift - (A.H + 3 - 18) * fl * sy
            for k in range(6):
                sx = (-1 if k % 2 else 1) * (10 + (k * 5 + i * 3) % 7); sy_ = round(-lift - 3 - (k * 4 + i * 2) % max(3, int(-ytop - lift - 2)))
                sp.append((sx, sy_, 'T3' if (k + i) % 2 else 'T2'))
        px, _ = pose(30 + i, fill=fl, sy=sy, sx_hem=hem, sx_mid=mid, lift=lift, bow=bow, lean=ln, sl=sl, look=1, eye=3,
                     threads=[(n, 2, 0, 1) for n in ('hood', 'shL', 'shR', 'cL', 'cR')], sparks=sp)
        rise.append(F(px, t, sh=round(lerp(22, 17, min(1, lift / 8))), eyel=1, lamp=3))
    rise += fire_and_ripple(50, from_='hem')
    return pray, rise


TAKES = {'a': take_a, 'b': take_b, 'c': take_c}


def pic(px, scale=1, bg=None):
    box, rows = to_rows(px)
    pal = {X.KEY[k]: A.RGB[k] for k in A.PAL}
    im = Image.new('RGBA', (box[2], box[3]), bg or (0, 0, 0, 0))
    for j, r in enumerate(rows):
        for i, c in enumerate(r):
            if c != '.': im.putpixel((i, j), (*pal[c], 255))
    return box, im


def strip(frames, name):
    """All frames side by side on one floor line, on plain mid-grey (for squint tests only; the clips are at true light)."""
    ims = [pic(f['px']) for f in frames]
    w = 84; H = 90
    s = Image.new('RGB', (w * len(ims), H), (58, 56, 62))
    for i, (box, im) in enumerate(ims):
        s.paste(im, (i * w + 42 + box[0], 82 + box[1]), im)
    s.save(f'{TMP}/{name}_strip1.png')
    s.resize((s.width * 3, s.height * 3), Image.NEAREST).save(f'{TMP}/{name}_strip.png')


# ---------------- filming in the real sanctum ----------------
def version():
    return re.search(r'\?v=([0-9.]+)', open(os.path.join(ROOT, 'index.html')).read()).group(1)


def js_frames(frames):
    out = []
    for f in frames:
        box, rows = to_rows(f['px'])
        ir = [p for p, c in f['px'].items() if c in ('I0', 'I1', 'I2')]
        ex, ey = (sum(p[0] for p in ir) / len(ir), sum(p[1] for p in ir) / len(ir)) if ir else (0, -40)
        out.append({'rows': rows, 'ax': -box[0], 'by': box[1] + box[3] - 1, 't': f['t'], 'stage': f['stage'], 'lamp': f['lamp'],
                    'sh': f['shadow'], 'fire': bool(f.get('fire')), 'ex': round(ex), 'ey': round(ey), 'eyel': f['eyel'] if ir else 0})
    return out


# In the page only (nothing in js/ changes): the entrance's draw, its timings and its light are swapped for the take's.
PAGE = r"""async (D)=>{const G=__game,P=G.player;simState.busy=true;const m=G.mobs.find(m=>m.type==='malrec');
  G.mobs.forEach(o=>{if(o!==m)o.dead=true});P.lvl=15;P.maxhp=P.hp=9999;run.malStage=0;m.entSeen=0;m.ent=null;m.mf=null;m.malIn=0;
  if(D.hem)MALREC8.pts.top=[10,-6];                       // take C: the orbs come out from under the hem
  const mkF=L=>L.map(f=>Object.assign({},f,{im:m8Im(f.rows)}));const PR=mkF(D.pray),RI=mkF(D.rise),RT=RI.reduce((a,f)=>a+f.t,0);
  let acc=0,f0=null;RI.forEach(f=>{if(f.fire&&f0==null)f0=acc;acc+=f.t});
  MALREC_ENTRANCE.rise=RI.map(f=>({t:f.t,stage:f.stage,lamp:f.lamp}));MALREC_ENTRANCE.pose.fire=[f0,f0+0.3];
  const at=(L,t,loop)=>{const tot=L.reduce((a,f)=>a+f.t,0);if(loop)t=t%tot;let a=0;for(const f of L){a+=f.t;if(t<a)return f}return L[L.length-1]};
  window.malrecEntDraw=function(m){const e=m.ent;if(!e)return false;const f=e.st==='pray'?at(PR,e.t,true):at(RI,e.t,false);
    shadow(m.x,m.y,f.sh);drawPose(malSet(m,{im:f.im,ax:f.ax,by:f.by}),m.x,m.y+1,1);return true};
  const L0=malrecEntLights;window.malrecEntLights=function(){const o=L0();if(m.ent){const f=m.ent.st==='pray'?at(PR,m.ent.t,true):at(RI,m.ent.t,false);
    if(f.eyel)o.push({x:m.x+f.ex,y:m.y+f.ey,r:7,w:5})}return o};   // the eye's own small glow, once it is lit
  window.malEntRise=function(m,e,dt){e.t+=dt;const f=mentFrame(MALREC_ENTRANCE.rise,e.t,false);
    if(f.stage>(run.malStage|0)){const A=curArea();run.malStage=f.stage;if(A)A.flames.forEach(l=>{if(l.ent===f.stage)burst(l.x,l.y-2,'#ffd27a',4,true)})}
    if(e.t<RT)return;m.ent=null;run.malStage=4;mobs.forEach(o=>{if(o.entHold===m)o.entHold=null});engage(m)};
  P.x=m.x+6;P.y=m.y+88;P.tx=null;P.dir=1;
  for(let i=0;i<60;i++){P.hp=P.maxhp;time+=1/30;update(1/30);render()}floats.length=0;   // settle: he is praying in the dark, no banner
  const cv=document.querySelector('canvas'),out=[],dt=1/30,FX={x:m.x,y:m.y-20},CW=176,CH=104;let woke=-1;
  for(let i=0;i<600;i++){P.hp=P.maxhp;if(i===D.walk){P.tx=m.x+6;P.ty=m.y+40}
    time+=dt;update(dt);floats.length=0;render();
    const k=document.createElement('canvas');k.width=CW;k.height=CH;const g=k.getContext('2d');g.imageSmoothingEnabled=false;
    g.drawImage(cv,Math.round((FX.x-CW/2-camX)*S),Math.round((FX.y-CH/2-camY)*S),CW*S,CH*S,0,0,CW,CH);out.push(k.toDataURL());
    if(woke<0&&m.ent&&m.ent.st==='rise')woke=i;if(woke>=0&&i>woke+Math.round(RT*30)+D.after)break}
  return {shots:out,woke:woke,m:[m.x,m.y]}}"""


async def film(pray, rise, hem):
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg = await b.new_page(viewport={'width': 1200, 'height': 1500}, device_scale_factor=1)
        errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto('file://' + ROOT + '/index.html?debug&film')
        await pg.evaluate("c=>{localStorage['ashfen-class']=JSON.stringify(c)}", 'warrior')
        await pg.goto('file://' + ROOT + '/index.html?debug&film&level=15&area=dungeon1_f2')
        await pg.wait_for_timeout(1500)
        try: await pg.click('text=Play', timeout=1500)
        except Exception: pass
        await pg.wait_for_timeout(1500)
        res = await pg.evaluate(PAGE, {'pray': js_frames(pray), 'rise': js_frames(rise), 'hem': hem, 'walk': 36, 'after': 36})
        await b.close()
        if errs: print('page errors:', errs)
        return res


def save_gif(ims, path, scale=3):
    big = [im.resize((im.width * scale, im.height * scale), Image.NEAREST) for im in ims]
    sheet = Image.new('RGB', (big[0].width, big[0].height * len(big)))
    for i, f in enumerate(big): sheet.paste(f, (0, i * big[0].height))
    pal = sheet.quantize(colors=255, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    q = [f.quantize(palette=pal, dither=Image.Dither.NONE) for f in big]
    durs = [(30, 40, 30)[i % 3] for i in range(len(q))]      # 30 frames a second, true speed (GIF counts in 10 ms steps)
    q[0].save(path, save_all=True, append_images=q[1:], duration=durs, loop=0, disposal=1, optimize=False)


# ---------------- take A into the game (owner, Dec 19 22:31: "the draft A for the entrance") ----------------
ENT_OUT = os.path.join(ROOT, 'js', 'data', 'malrec_ent.js')


def export_a():
    """Writes js/data/malrec_ent.js (numbers only): take A's frames as pictures on one canvas, so the game plays exactly what
    was reviewed. pray: the slumped heap's loop; rise: the haul-up. Frame 0 of each is full rows, later frames are patches over
    it (as malrec8.js's death). The eye: rise frames are drawn looking 1; eyes[look] holds, per rise frame, the patches that turn
    it to look -2..2 (empty where the eye isn't open yet), so the game keeps his eye on you as in the fight."""
    looks = {L: take_a(L) for L in (-2, -1, 0, 1, 2)}
    pray, rise = looks[1]
    allpx = [f['px'] for L in looks.values() for fs in L for f in fs]
    xs = [p[0] for px in allpx for p in px]; ys = [p[1] for px in allpx for p in px]
    x0 = min(min(xs), -max(xs)); y0, y1 = min(ys), max(ys)
    B = [x0, y0, 1 - 2 * x0, y1 - y0 + 1]
    cv = lambda px: X.canvas({p: X.KEY[c] for p, c in px.items()}, B)
    def pack(fs):
        r = [cv(f['px']) for f in fs]
        return r, {'rows': r[0], 'p': [X.patches(r[0], q) for q in r[1:]], 'ms': [round(f['t'] * 1000) for f in fs],
                   'sh': [f['shadow'] for f in fs]}
    _, P = pack(pray)
    rr, R = pack(rise)
    R['stage'] = [f['stage'] for f in rise]; R['fire'] = [1 if f.get('fire') else 0 for f in rise]
    R['eyes'] = {str(L): [X.patches(rr[i], cv(f['px'])) for i, f in enumerate(looks[L][1])] for L in (-2, -1, 0, 2)}
    d = {'box': B, 'pray': P, 'rise': R}
    s = json.dumps(d, separators=(',', ':'))
    open(ENT_OUT, 'w').write("// Brother Iris's entrance, take A \"hauled up\" (owner, Dec 19), as pictures: numbers only; written by "
                             "tools/malrec_entrance_takes.py --export. Played by js/malrec_entrance.js.\n'use strict';\nconst MALREC_ENTA=" + s + ";\n")
    print('wrote', ENT_OUT, len(s), 'bytes; box', B, 'rise', sum(R['ms']), 'ms')


if __name__ == '__main__':
    os.makedirs(TMP, exist_ok=True)
    if '--export' in sys.argv: export_a(); sys.exit()
    v = 'v' + version()
    for k, fn in TAKES.items():
        if len(sys.argv) > 1 and sys.argv[1] in TAKES and sys.argv[1] != k: continue
        p, r = fn(); strip(p[:2] + r, k)
        print(k, 'rise', round(sum(f['t'] for f in r), 2), 's')
        if '--strips' in sys.argv: continue
        res = asyncio.run(film(p, r, k == 'c'))
        ims = [Image.open(io.BytesIO(base64.b64decode(s.split(',')[1]))).convert('RGB') for s in res['shots']]
        for i, im in enumerate(ims): im.save(f'{TMP}/{k}{i:03d}.png')
        out = os.path.join(CLIPS, f'{v}-iris-entrance-{k}.gif')
        save_gif(ims, out)
        print(k, len(ims), 'frames, woke at', res['woke'], '->', out, os.path.getsize(out) // 1024, 'KB')
