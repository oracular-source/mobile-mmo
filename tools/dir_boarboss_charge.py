"""Draft (Art 2, Dec 20, card BOAR1): the Boar boss's CHARGE poses. Showcase draft only, not in the game.

His fight: he aims at you, charges in a straight line with his wide body, you sidestep early; a miss = he skids and is
open 2 s; hitting a tree or wall = stunned 3 s.

WHAT'S HERE
- Part 1, all 8 directions (built from the model sheet in tools/dir_boarboss.py, LOOK 'a3'):
    WIND = {dir: [2 frames]}  the wind-up while he aims, looping, WIND_MS = 250 ms a frame:
        f1 head lowered, haunches set, the pawing fore hoof lifted; f2 that hoof scraped back + a small dust puff.
    RUN  = {dir: [4 frames]}  the gallop, looping in place, RUN_MS = 90 ms a frame (he moves ~4 px a frame in game):
        extended / pushing / gathered / landing, head locked low, tail straight out back, dust kicks at the hooves.
- Part 2, PILOT, side view only ('e'; 'w' is the game's flip) until the owner passes it:
    SKID = {'e': [3 frames]}  a missed charge, SKID_MS = (90, 90, 120) then the last frame HELD (SKID_HOLD_MS 300):
        fore legs braced forward and locked, haunches dropped, body tipped back (head up, rump down), a growing dust
        spray in front and two furrows behind the fore hooves.
    OPEN = {'e': [2 frames]}  the 2 s "open" window after a skid, OPEN_MS = 300 ms a frame: panting (breath puffs),
        head low, sides heaving (the body sinks 1 row on the legs and back).
    STUN = {'e': [4 frames]}  hit a tree / wall, 3 s, STUN_MS = 300 ms a frame: head sagging, legs splayed, the body
        swaying 1 px left / right, eyes dimmed. STUN_HIT = the one entry frame (head rocked back, body knocked back 2 px),
        STUN_HIT_MS = 160. No cartoon stars: the game shows a monster's stun only as the yellow star ICON in the target
        frame's buff row (render.js 'Stunned'); in the world a stunned mob just freezes. These poses replace the freeze.

HOW IT'S DRAWN (recipe)
1. E / W are tools/boar_boss_looks.boar('a3', pose): the same pose knobs as the passed side clip (drop = head tilt,
   only ~3 px at the snout, negative tips it UP; bob; rump; legs = per-leg hoof dx / lift; tail 0 hang / 2 run; dust).
   WIND f1/f2 and the 4 RUN frames are the passed side wind-up / gallop poses as they are.
2. The other 6 views are dir_boarboss's own view functions run with three hooks (nothing redrawn by hand):
   the leg() call is re-aimed per frame (each leg call is mapped to nf / ff / nb / fb; its hoof slides dx * 0.5 on the
   diagonals and lifts `lift` rows), Spr.put keeps a per-pixel history so a part can be lifted off and the hide under it
   comes back, and just before the outline the head group (head, snout, tusk, eye, brow, ear) drops HEAD_DROP rows,
   the rump group (N / NE haunches + tail) rises 1, and everything but the legs bobs. Then the black outline, then dust.
3. Tail: the model-sheet tail templates (boar_boss_looks.TAILS); in the run 'side' -> 'run' (straight out back), and the
   back views' hanging tail -> 'hang_run' (lifted toward the camera: 1 shaft row + the tuft). S: hidden as standing.
4. Height: hooves stay on the ground row in every frame; only the body bobs. E / W keep the passed side gallop's bob
   (0-2 rows down); the other 6 views bob 1 / 0 / 1 / 0 (2 rows hid their short 3/4-view legs). Spike tips never go
   above the standing row -4. Hoof lifts capped at 2 rows in the 3/4 views.
6. Part 2 (side) frames use tipped(): boar('a3', pose) with its legs taken off, the body tipped (skid: front up / rump
   down, 0.04 -> 0.13 rows per px about x 30) or swayed (stun: -1 / 0 / +1 / 0 px), the 4 legs re-hung from the moved
   joints to braced / splayed hooves, re-outlined, the eye dimmed 'E' in the stun; dust clouds (cloud()) on top.
5. Dust is loose FX pixels after the outline (boar_boss_looks.FX 'Q' / 'q' plus 'X' a lit grain and 'f' a furrow),
   only on empty pixels, cave-dim like the rest.

Run: python3 tools/dir_boarboss_charge.py  ->  docs/media/clips/v0.860-boarboss-wind8.gif, -run8.gif,
     -charge-side.gif, -skidstun.gif (+ frame PNGs in /tmp/boarcharge for checks)
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import boar_boss_looks as B
import dir_boarboss as D
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLIPS = os.path.join(ROOT, 'docs/media/clips')
TMP = '/tmp/boarcharge'
LOOK = D.LOOK
PAL = dict(D.PAL, E='#7a2a24', X='#7a6852', f='#16120e')   # E dimmed eye (stun), X lit dust grain, f furrow
FX = B.FX
GROUND, TOP = D.GROUND, D.TOP

WIND_MS, RUN_MS = 250, 90
SKID_MS, SKID_HOLD_MS, OPEN_MS, STUN_MS, STUN_HIT_MS = (90, 90, 120), 300, 300, 300, 160

# extra tail templates (runtime only; boar_boss_looks keeps its own)
B.TAILS.setdefault('hang_run', """
Od.
Ad.
bbB
bBB""")

# ---- the passed side poses (boar_boss_looks.anims) ---------------------------------------------------------------
_idle, _wind, _run = B.anims()
SIDE_WIND = [dict(_wind[1][0], drop=5), dict(_wind[2][0])]           # hoof lifted / scraped back + dust
SIDE_RUN = [p for p, ms in _run]

# per-view leg calls in the order dir_boarboss draws them -> which leg it is
LEGMAP = {'s': ['nb', 'fb', 'nf', 'ff'], 'n': ['ff', 'nf', 'fb', 'nb'],
          'se': ['fb', 'ff', 'nb', 'nf'], 'ne': ['ff', 'nf', 'fb', 'nb']}
XS = {'s': 0, 'n': 0, 'se': 0.5, 'ne': 0.5}
HEAD = {'head', 'snout', 'tusk', 'eye', 'brow', 'ear'}
RUMP = {'n': {'rump', 'tail'}, 'ne': {'hl', 'hr', 'tail'}}
HEAD_DROP = {'s': 1, 'se': 1, 'ne': 1, 'n': 1}
# dust offsets from a hoof's bottom-centre, per view (behind him, kept on or above the ground row)
DUST = {'se': [(-3, -1, 'Q'), (-5, -2, 'q'), (-2, 0, 'q')], 'ne': [(-3, 0, 'Q'), (-5, 0, 'q'), (-4, -1, 'X')],
        's': [(-3, 0, 'Q'), (4, 0, 'q'), (-4, -1, 'q')], 'n': [(-2, 0, 'q'), (4, 0, 'Q'), (5, -1, 'q')]}

# 8-way poses for the non-side views (the side table's leg values, converted per view)
NS_WIND = [dict(bob=1, legs={'nf': (2, 3)}), dict(bob=1, legs={'nf': (-3, 0)}, dust=['nf'])]
# 1-row bob (the side's 2-row dip hid the short 3/4-view legs: he looked like he was lying down)
NS_RUN = [dict(bob=b, legs=p['legs'], dust=d) for p, b, d in zip(SIDE_RUN, (1, 0, 1, 0), (['nb'], ['fb'], [], ['nb']))]


# ---- hooks into dir_boarboss --------------------------------------------------------------------------------------
ST = {}
_orig_leg, _orig_put, _orig_outline, _orig_tail = D.leg, D.Spr.put, D.Spr.outline, B.draw_tail


def _leg(s, x0, top, foot, w, near, toe=0, name=None):   # name: dir_boarboss's walk key, unused here
    v = ST['view']; i = ST['calls']; ST['calls'] += 1
    name = LEGMAP[v][i]                          # by call order (same order as dir_boarboss draws them)
    dx, lift = ST['pose'].get('legs', {}).get(name, (0, 0))
    if v == 's' and dx <= -3: lift += 1          # swept back = further from the camera = higher on screen
    if v == 'n' and dx >= 3: lift += 1
    sx = round(dx * XS[v]); f = foot - min(lift, 2)
    ST['hooves'][name] = (x0 + sx + w // 2, f)
    _orig_leg(s, x0 + sx, top, f, w, near, toe)


def _put(s, x, y, c, r=None, seq=None):
    """Spr.put that keeps every layer of a pixel with the order it was drawn in (so a part can be moved and still sit
    behind whatever was drawn after it, e.g. SE's near fore leg in front of the lowered head)."""
    _orig_put(s, x, y, c, r)
    if not hasattr(s, 'hist'): s.hist = {}
    ST['seq'] += 1
    h = s.hist.setdefault((x, y), [])
    h.append((seq if seq is not None else ST['seq'], c, s.reg.get((x, y))))
    h.sort(key=lambda e: e[0])
    s.px[(x, y)], s.reg[(x, y)] = h[-1][1], h[-1][2]


def _shift(s, group, dx, dy):
    """Lift the top layers that belong to `group` off every pixel (the layer under comes back) and put them back moved
    by (dx, dy), each still in its drawing order."""
    if not dx and not dy: return
    moved = []
    for p in list(s.hist):
        h = s.hist[p]
        while h and h[-1][2] in group: moved.append((p, h.pop()))
        if h: s.px[p], s.reg[p] = h[-1][1], h[-1][2]
        else: s.px.pop(p, None); s.reg.pop(p, None); del s.hist[p]
    for (x, y), (q, c, r) in moved: _put(s, x + dx, y + dy, c, r, seq=q)


def _outline(s):
    v, pose = ST['view'], ST['pose']
    _shift(s, HEAD, 0, HEAD_DROP[v])
    if v in RUMP: _shift(s, RUMP[v], 0, -1)
    allreg = set(s.reg.values()) - {'leg', 'hoof'}
    _shift(s, allreg, 0, pose.get('bob', 0))
    _orig_outline(s)


def _tail(s, root, kind, ring=False):
    if ST.get('run'): kind = {'side': 'run', 'hang': 'hang_run', 'hang_n': 'hang_run'}.get(kind, kind)
    _orig_tail(s, root, kind, ring)


def build(view, pose, run=False):
    """One frame of a non-side view ('s', 'se', 'ne', 'n'; left-flank sources with big=False)."""
    v = view.rstrip('RL')
    fn = {'s': D.front, 'n': D.back, 'se': D.se, 'ne': D.ne}[v]
    ST.update(view=v, pose=pose, calls=0, hooves={}, run=run, seq=0)
    D.leg, D.Spr.put, D.Spr.outline, B.draw_tail = _leg, _put, _outline, _tail
    try:
        s = fn() if v == view else fn(view.endswith('R'))
    finally:
        D.leg, D.Spr.put, D.Spr.outline, B.draw_tail = _orig_leg, _orig_put, _orig_outline, _orig_tail
    for name in pose.get('dust', []):
        hx, hy = ST['hooves'][name]
        for ox, oy, c in DUST[v]:
            q = (hx + ox, min(GROUND, hy + oy))
            if q not in s.px: s.px[q] = c
    return s


def side_frame(pose, flank='R'):
    b = B.boar(LOOK, dict(pose, flank=flank))
    s = D.Spr()
    for p, c in b.px.items(): s.put(p[0], p[1], c, b.reg.get(p))
    return s


def _axis(src):
    xs = [x for x, y in src.px]
    return min(xs) + max(xs)


def eight(side_poses, ns_poses, run=False):
    """dir -> frames, every view facing as named; w / sw / nw = the left-flank source mirrored on its standing axis."""
    out = {'e': [side_frame(p) for p in side_poses]}
    ax = _axis(D.side('L'))
    out['w'] = [side_frame(p, 'L').mirror(ax) for p in side_poses]
    for d, src in (('s', 's'), ('n', 'n'), ('se', 'seR'), ('ne', 'neR')):
        out[d] = [build(src, p, run) for p in ns_poses]
    for d, src, fn in (('sw', 'seL', D.se), ('nw', 'neL', D.ne)):
        ax = _axis(fn(False))
        out[d] = [build(src, p, run).mirror(ax) for p in ns_poses]
    return out


WIND = eight(SIDE_WIND, NS_WIND)
RUN = eight(SIDE_RUN, NS_RUN, run=True)


# ---- Part 2: side pilot (skid, open, stun) ----------------------------------------------------------------------
def cloud(cx, cy, r, seed):
    """A dust puff: a rough disc of 'Q' with a lit top 'X', a dark underside 'q' and loose grains round its edge."""
    import random
    rnd = random.Random(seed); pts = []
    for y in range(cy - r, cy + r + 1):
        for x in range(cx - r - 1, cx + r + 2):
            d = ((x - cx) / (r + 0.8)) ** 2 + ((y - cy) / (r * 0.8 + 0.5)) ** 2
            if d <= 1 and y <= GROUND:
                pts.append((x, y, 'X' if y < cy - r // 2 and rnd.random() < 0.6 else 'q' if y > cy + r // 3 else 'Q'))
            elif d <= 1.6 and y <= GROUND and rnd.random() < 0.25:
                pts.append((x, y, 'q'))
    return pts


def spray(n, hx):
    """The skid's dust spray (side coords): kicked up forward off the braced fore hooves at x hx, growing over 3 frames,
    plus two furrows ploughed behind the hooves."""
    pts = []
    if n >= 1: pts += cloud(hx + 3, GROUND - 1, 1, 1) + cloud(hx + 6, GROUND - 1, 1, 2)
    if n == 2: pts += cloud(hx + 9, GROUND - 3, 2, 3) + cloud(hx + 5, GROUND - 2, 2, 4) + cloud(hx + 12, GROUND - 1, 1, 10)
    if n >= 3: pts += cloud(hx + 7, GROUND - 2, 2, 4) + cloud(hx + 13, GROUND - 5, 4, 5) + \
                      cloud(hx + 19, GROUND - 2, 3, 6) + cloud(hx + 10, GROUND - 9, 2, 7) + cloud(hx + 18, GROUND - 9, 2, 11)
    furrow = [(x, GROUND, 'f') for x in range(hx - 4 * n - 2, hx - 1)]
    furrow += [(x, GROUND - 1, 'f') for x in range(hx - 3 * n - 4, hx - 3)]
    return pts + furrow


# B.boar's legs (joint, hoof, widths, near) so a tipped body can get its legs re-hung
LEGS = {'ff': ((32, 24), (33, GROUND - 1), 5, 2, False), 'fb': ((13, 22), (11, GROUND - 1), 5, 2, False),
        'nf': ((36, 23), (37, GROUND - 1), 6, 2, True), 'nb': ((17, 21), (15, GROUND - 1), 7, 2, True)}


def tipped(pose, tilt=0.0, sway=0, dim=False, fx=()):
    """A side frame from boar_boss_looks.boar with the body (everything but the legs) tipped `tilt` rows per px about
    x 30 (front up, rump down: a braking boar) and/or swayed `sway` px, then the 4 legs re-hung from the moved joints
    to their hooves (pose['legs'] dx / lift), re-outlined; fx = loose dust pixels on top (not clipped)."""
    b = B.boar(LOOK, dict(pose, legs={}))
    keep = {p: (c, b.reg.get(p)) for p, c in b.px.items() if b.reg.get(p) not in (None, 'k', 'leg', 'hoof')}
    sh = lambda x: round(-(x - 30) * tilt)
    t = B.Spr()
    lg = pose.get('legs', {})
    def hang(name):
        (jx, jy), (hx, hy), w0, w1, near = LEGS[name]
        dx, lift = lg.get(name, (0, 0))
        B.leg(t, (jx + sway, jy + pose.get('bob', 0) + sh(jx)), (hx + dx, hy - lift), w0, w1, near)
    hang('ff'); hang('fb')
    for (x, y), (c, r) in keep.items():
        t.put(x + sway, y + sh(x), 'E' if dim and c == 'e' else c, r)
    hang('nf'); hang('nb')
    t.outline()
    s = D.Spr()
    for p, c in t.px.items(): s.put(p[0], p[1], c, t.reg.get(p))
    for x, y, c in list(fx) + [(x, y, c) for (x, y), c in b.px.items() if b.reg.get((x, y)) is None]:
        if (x, y) not in s.px: s.px[(x, y)] = c
    return s


BRACE = lambda f, b: {'nf': (f, 0), 'ff': (f - 1, 0), 'nb': (b, 0), 'fb': (b, 0)}
SIDE_SKID = [   # (pose, tilt, fore-hoof dx for the spray)
    (dict(drop=-2, rump=0, ear=1, tail=2, legs=BRACE(4, 2)), 0.04, 4),
    (dict(drop=-4, rump=-1, ear=1, tail=2, legs=BRACE(7, 3)), 0.08, 7),
    (dict(drop=-5, rump=-2, ear=1, tail=2, legs=BRACE(7, 4)), 0.13, 7),
]
_pant = lambda n: [(1 + n, 0, 'X'), (2 + n, 0, 'Q'), (2 + n, 1, 'q'), (3 + 2 * n, -1, 'Q'), (4 + 2 * n, 0, 'q')]
SIDE_OPEN = [
    dict(drop=4, bob=0, ear=1, legs=BRACE(2, 1), snort=_pant(0)),
    dict(drop=5, bob=1, ear=1, legs=BRACE(2, 1), snort=_pant(2)),
]
SPLAY = {'nf': (4, 0), 'ff': (2, 0), 'nb': (-4, 0), 'fb': (-2, 0)}
SIDE_STUN = [(dict(drop=5, bob=2, ear=1, legs=SPLAY), -1), (dict(drop=4, bob=1, ear=1, legs=SPLAY), 0),
             (dict(drop=5, bob=2, ear=1, legs=SPLAY), 1), (dict(drop=4, bob=1, ear=1, legs=SPLAY), 0)]
SIDE_HIT = dict(drop=-5, bob=0, ear=1, legs={'nf': (-1, 0), 'ff': (0, 0), 'nb': (3, 0), 'fb': (3, 0)})


SKID = {'e': [tipped(p, tl, fx=spray(i + 1, 38 + dx)) for i, (p, tl, dx) in enumerate(SIDE_SKID)]}
OPEN = {'e': [side_frame(p) for p in SIDE_OPEN]}
STUN = {'e': [tipped(p, 0, sw, dim=True) for p, sw in SIDE_STUN]}
STUN_HIT = {'e': [tipped(SIDE_HIT, 0.1, -2, fx=[(60, 19, 'X'), (61, 21, 'Q'), (62, 18, 'q'), (61, 24, 'q'), (60, 26, 'Q'), (62, 25, 'q')])]}
STAND = {'e': side_frame({})}


# ---- rendering ----------------------------------------------------------------------------------------------------
Y0, Y1 = TOP - 1, GROUND + 2            # image rows: thorn-tip outline .. 1 row under the hoof outline (low snout)


def img(s, x0, w):
    im = Image.new('RGBA', (w, Y1 - Y0 + 1), (0, 0, 0, 0))
    for (x, y), c in s.px.items():
        if not (x0 <= x < x0 + w and Y0 <= y <= Y1): continue
        col = PAL.get(c) or FX.get(c)
        im.putpixel((x - x0, y - Y0), tuple(int(col[i:i + 2], 16) for i in (1, 3, 5)) + (255,))
    return im


def frame_box(frames):
    xs = [x for f in frames for x, y in f.px]
    return min(xs), max(xs) - min(xs) + 1


GRID = [['nw', 'n', 'ne'], ['w', None, 'e'], ['sw', 's', 'se']]


def compass(anim, ms, path, k=5):
    boxes = {d: frame_box(anim[d]) for d in anim}
    cw = max(w for x0, w in boxes.values()) + 6
    ch = Y1 - Y0 + 1 + 4
    base = Y1 - Y0 + 2                                    # cell row of the image's top (+1 margin) ... ground under it
    n = len(next(iter(anim.values())))
    bg0 = B.floor(cw * 3, ch * 3, seed=11)
    frames = []
    for i in range(n):
        bg = bg0.copy()
        for r, row in enumerate(GRID):
            for c, d in enumerate(row):
                if not d: continue
                x0, w = boxes[d]
                im = img(anim[d][i], x0, w)
                ox, oy = c * cw + (cw - w) // 2, r * ch + 2
                B.shadow(bg, ox + 4, oy + (GROUND - Y0), w - 8)
        bg = bg.convert('RGBA')
        for r, row in enumerate(GRID):
            for c, d in enumerate(row):
                if not d: continue
                x0, w = boxes[d]
                bg.alpha_composite(img(anim[d][i], x0, w), (c * cw + (cw - w) // 2, r * ch + 2))
        frames.append(bg)
    B.save_gif(frames, [ms] * n, path, k=k)
    return frames


def player():
    """The player for scale: a 13 x 16 druid lifted from the passed round-1 line-up clip (4x, so every 4th pixel)."""
    im = Image.open(os.path.join(CLIPS, 'v0.839-boarboss-lineup.gif')).convert('RGB')
    sm = im.resize((im.width // 4, im.height // 4), Image.NEAREST).crop((2, 16, 22, 41))
    out = Image.new('RGBA', sm.size, (0, 0, 0, 0))
    for y in range(sm.height):
        row = [sm.getpixel((x, y)) for x in range(sm.width)]
        ks = [i for i, c in enumerate(row) if sum(c) < 40]
        for i, c in enumerate(row):
            if (ks and ks[0] <= i <= ks[-1]) or c[1] > c[0] + 12: out.putpixel((i, y), c + (255,))
    return out.crop(out.getbbox())


def snag():
    """A small dead snag from the Sunken Graveyard tree pass (tools/trees2), as the thing he runs into."""
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'trees2'))
    import deadoak, common
    im = common.to_png(deadoak.deadsnag(0, 1), deadoak.pal_for('deadsnag'))
    return im.crop(im.getbbox())


def side_scene(w=150, h=60):
    """The side sequence at true timings: wind-up, run (4 px a frame), skid, open 2 s; reset; run into a snag, stun
    3 s, recover. The player (pass 1) has sidestepped toward the camera: drawn in front, off his lane.
    Returns frames, durations."""
    pl, tr = player(), snag()
    gy = h - 16                                        # his ground row (hoof bottom) on the floor
    oy = gy - (GROUND - Y0)                            # his image's top row on screen
    floor = B.floor(w, h, seed=21)
    frames, durs = [], []
    PX, PY = 100, h - 2                                # the player's feet

    def put(s, bx, ms, tree=None, who=True):
        bg = floor.copy()
        im = img(s, -6, 76)
        bb = im.getbbox()
        if tree is not None: B.shadow(bg, tree + 2, gy - 1, tr.width - 4)
        B.shadow(bg, bx + bb[0] + 4, gy - 1, bb[2] - bb[0] - 10)
        if who: B.shadow(bg, PX + 1, PY - 1, pl.width - 2)
        bg = bg.convert('RGBA')
        if tree is not None: bg.alpha_composite(tr, (tree, gy + 2 - tr.height))
        bg.alpha_composite(im, (bx, oy))
        if who: bg.alpha_composite(pl, (PX, PY - pl.height))
        frames.append(bg); durs.append(ms)

    E = 'e'
    # pass 1: aim (wind-up 1 s), run, skid past where you stood, open 2 s
    x = 2
    put(STAND[E], x, 500)
    for i in range(4): put(WIND[E][i % 2], x, WIND_MS)
    for i in range(14):
        x += 4; put(RUN[E][i % 4], x, RUN_MS)
    for f, ms, dx in zip(SKID[E], SKID_MS, (3, 2, 1)):
        x += dx; put(f, x, ms)
    put(SKID[E][2], x, SKID_HOLD_MS)
    for i in range(6): put(OPEN[E][i % 2], x, OPEN_MS)
    put(STAND[E], x, 700)
    # pass 2: the same charge with a dead snag in his lane: he hits it, stunned 3 s, shakes it off
    x, tree = 2, 120
    put(STAND[E], x, 500, tree, False)
    for i in range(4): put(WIND[E][i % 2], x, WIND_MS, tree, False)
    i = 0
    while x + 4 + 64 <= tree + 4:                      # snout front (img x 64) stops at the trunk's edge
        x += 4; put(RUN[E][i % 4], x, RUN_MS, tree, False); i += 1
    x = tree + 4 - 64
    put(STUN_HIT[E][0], x, STUN_HIT_MS, tree, False)
    for i in range(10): put(STUN[E][i % 4], x - 2, STUN_MS, tree, False)
    put(side_frame(dict(drop=3, bob=1)), x - 2, 250, tree, False)
    put(STAND[E], x - 2, 900, tree, False)
    return frames, durs


def skidstun(k=6):
    """Skid + open (left) and the stun loop (right), side by side on one 2.4 s timeline."""
    left = [(SKID['e'][0], 90), (SKID['e'][1], 90), (SKID['e'][2], 120), (SKID['e'][2], 300)] + \
           [(OPEN['e'][i % 2], OPEN_MS) for i in range(6)]
    right = [(STUN['e'][i % 4], STUN_MS) for i in range(8)]
    def at(seq, t):
        for f, ms in seq:
            if t < ms: return f
            t -= ms
        return seq[-1][0]
    cuts = sorted({sum(ms for f, ms in left[:i]) for i in range(len(left))} |
                  {sum(ms for f, ms in right[:i]) for i in range(len(right))} | {2400})
    W1 = 76
    h = Y1 - Y0 + 1 + 6
    floor = B.floor(W1 * 2 + 4, h, seed=31)
    frames, durs = [], []
    for a, b in zip(cuts, cuts[1:]):
        bg = floor.copy()
        for i, f in enumerate((at(left, a), at(right, a))):
            bb = img(f, -6, W1).getbbox()
            B.shadow(bg, i * (W1 + 4) + bb[0] + 4, h - 4, bb[2] - bb[0] - 10)
        bg = bg.convert('RGBA')
        for i, f in enumerate((at(left, a), at(right, a))):
            bg.alpha_composite(img(f, -6, W1), (i * (W1 + 4), 2))
        frames.append(bg); durs.append(b - a)
    B.save_gif(frames, durs, os.path.join(CLIPS, 'v0.860-boarboss-skidstun.gif'), k=k)
    return frames


def main():
    os.makedirs(TMP, exist_ok=True)
    for name, anim, ms in (('wind8', WIND, WIND_MS), ('run8', RUN, RUN_MS)):
        fr = compass(anim, ms, os.path.join(CLIPS, f'v0.860-boarboss-{name}.gif'))
        for i, f in enumerate(fr): f.convert('RGB').resize((f.width * 4, f.height * 4), Image.NEAREST).save(f'{TMP}/{name}_{i}.png')
        print(name, 'frame', fr[0].size, 'x5')
    fr, du = side_scene()
    B.save_gif(fr, du, os.path.join(CLIPS, 'v0.860-boarboss-charge-side.gif'), k=6)
    print('side', fr[0].size, 'x6', len(fr), 'frames', sum(du), 'ms')
    for i in (12, 20, 25, 28, 40, 44, 46, 52):
        if i < len(fr): fr[i].convert('RGB').resize((fr[i].width * 4, fr[i].height * 4), Image.NEAREST).save(f'{TMP}/side_{i}.png')
    fr = skidstun()
    print('skidstun', fr[0].size, 'x6')
    for i, f in enumerate(fr): f.convert('RGB').resize((f.width * 5, f.height * 5), Image.NEAREST).save(f'{TMP}/ss_{i}.png')
    # height check: spike tip row and hoof row per frame (fill pixels)
    for nm, an in (('WIND', WIND), ('RUN', RUN)):
        for d, fs in an.items():
            tops = [min(y for (x, y), c in f.px.items() if c != 'k') for f in fs]
            print(nm, d, 'top rows', tops)


if __name__ == '__main__':
    main()
