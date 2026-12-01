"""Brother Malrec pass, his three casts on the new body (Art 2 lane, v0.285 DRAFT, not wired into the game).
Built on the phase-1 body (tools/malrec/base.json) and the swing helper's staff/sleeve/lantern drawing
(tools/malrec_pass_swing.py: the staff is redrawn each frame as a clean 1-px line through his fist, the lantern is the
base picture's cage copied pixel for pixel and only moved, always hanging from the crook's tip on its chain).
What each cast does (formats match the game's tables, so the frames can be dropped in later):
  1. Ash Bolt (MOB_CASTS.malrec.bolt, 2 s cast). Owner's offensive rule: raise, a fast shake, a steady aim, a fast shake,
     snap. He lifts the staff, then tips it at the target (27 deg) and jerks it between aim A and aim B (1 px further
     forward) every 0.08 s, holds aim A while the lantern's ember glow builds in three steps (and the demon under his hood
     stirs), shakes again in the last 0.4 s with the cage blazing, then thrusts the staff out to 45 deg: the lantern is
     flung forward on its chain and the bolt bursts out of the cage's front.
  2. Rite of Mending (MOB_CASTS.malrec.heal, 2 s cast). Owner's defensive rule: staff raised, a slow steady shake (one
     step every 0.4 s) with a gold glow pulsing in time, brightest on the higher pose; it goes off with a gold flare at the
     lantern and gold light falling over him.
  3. Candle Wake (BOSS_FX.casts.malrec.wake, played once when it triggers; the showpiece). He heaves the lantern high over
     his hood (drawing himself tall), his eyes go white-hot (the dim glow under them stays as it is; owner, Nov 30: no
     ember under the eyes, it read as a mouth), the cage blazes and gold motes stream from it to a candle;
     the candle's flame stretches up, flares white and a candle wisp tears free and drifts back to him. wakeheal: the
     wisp sinking into him (the clasp gem flares gold, the demon brightens).
Glow is drawn into the frames with digit colours (1-4 ember for the bolt, 5-8 gold for the rite and the wake), only on
empty cells round the cage, so it never covers his outline; every effect pixel is a whole pixel (no blending).
Outputs: tools/malrec/casts.json and draft clips in /tmp/malrec_casts (ashbolt.gif, rite.gif x6, candlewake.gif x4, wide
scene), full colour, no dithering, true timings. (v0.309: Candle Wake's staff goes straight up: bosses with staves follow
the player cast-hold rules.)
Run from the repo root: python3 tools/malrec_pass_casts.py"""
import json, math, os, sys
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import malrec_pass_base as base
import malrec_pass_swing as sw

ROOT = base.ROOT
CLIPS = os.path.join(ROOT, 'docs', 'media', 'clips')
STAND, IDLE, IDLE_T = sw.STAND, sw.IDLE, sw.IDLE_T
OX, OY, GW, GH, AX = sw.OX, sw.OY, sw.GW, sw.GH, sw.AX
FEET = OY + len(STAND) - 1                     # his feet row in the work grid

# One palette for every cast: the body's, plus 1-4 ember (Ash Bolt, as the old bolt) and 5-8 gold (Rite of Mending's
# #ffd27a and the Candle Wake motes).
PAL = dict(sw.PAL, **{"1": "#a0461e", "2": "#ff9a4a", "3": "#ffd08a", "4": "#fff4dc",
                      "5": "#a0802a", "6": "#ffd27a", "7": "#ffeaa8", "8": "#fff8e0"})

# ---------- body variants ----------
def demon(rows, lvl):
    """The demon under the hood. 0 dim (H), 1 stirs (x), 2 x and white-hot eyes (base), 3 eyes only: the eyes go
    white-hot and the glow below them stays dim (owner, Nov 30: a brighter glow under the eyes read as a mouth, so the
    Candle Wake does just the eyes)."""
    if lvl <= 2: return base.demon(rows, lvl)
    return base.setp(rows, [(c, r, 'E') for r in range(len(rows)) for c in range(22) if rows[r][c] == 'e'])

def body(lvl=0, up=False, gem=None, lit=None):
    rows = base.breathe(STAND, 1) if up else list(STAND)
    rows = demon(rows, lvl)
    if lit:   # gold light catching his gold trim: 'hood' = the hood's rim and tip only, 'all' = every gold edge
        top = 12 if lit == 'hood' else 31
        rows = base.setp(rows, [(c, r, 'Y' if rows[r][c] == 'y' else 'y') for r in range(top) for c in range(22)
                                if rows[r][c] == 'y' or (lit == 'all' and rows[r][c] == 'o')])
    if gem:   # the clasp and stole gems flare (wakeheal)
        rows = base.setp(rows, [(12, 13 - (1 if up else 0), gem), (12, 22, gem)])
    return rows

# ---------- lantern variants (cells relative to its top ring, as sw.LANT) ----------
def lant_from(rows):
    return [(c - 28, r - 5, rows[r][c]) for r in range(5, 13) for c in range(26, 31) if rows[r][c] != '.']
LANT = {'still': lant_from(STAND), 'dim': lant_from(base.flame(STAND, 1)), 'tall': lant_from(base.flame(STAND, 2))}
# blazing: the whole cage lit from inside, bars glowing (one beat at a time only: the snap, the wake peak)
_BLAZE = {6: "kfWfk", 7: "kFWFk", 8: "kWWWk", 9: "kFWFk", 10: "kfFfk"}
LANT['blaze'] = [(dx, dy, _BLAZE[dy + 5][dx + 2] if dy + 5 in _BLAZE else ('Y' if ch == 'y' else ch)) for dx, dy, ch in LANT['still']]

def ring_of(hand, ang, swing):
    """Where the lantern's top ring lands (same rule as sw.frame)."""
    _, tip, _ = sw.staff(hand, ang)
    tx, ty = tip
    return tx + swing, ty + 3 - (1 if abs(swing) >= 3 else 0)

# glow round the cage: (dx, dy from the ring, step) per level; 'lo' digit on the edge, 'hi' in the middle
HALO = {1: [(-3, 3, 'lo'), (3, 3, 'lo')],
        2: [(-3, 2, 'lo'), (-3, 3, 'hi'), (-3, 4, 'lo'), (3, 2, 'lo'), (3, 3, 'hi'), (3, 4, 'lo')],
        3: [(-3, 1, 'lo'), (-3, 2, 'hi'), (-3, 3, 'top'), (-3, 4, 'hi'), (-3, 5, 'lo'), (-4, 3, 'lo'),
            (3, 1, 'lo'), (3, 2, 'hi'), (3, 3, 'top'), (3, 4, 'hi'), (3, 5, 'lo'), (4, 3, 'lo'), (0, 8, 'lo')]}
EMBER = {'lo': '1', 'hi': '2', 'top': '3', 'core': '4'}
GOLD = {'lo': '5', 'hi': '6', 'top': '7', 'core': '8'}

def put(g, x, y, ch, over=True):
    X, Y = OX + x, OY + y
    if 0 <= X < GW and 0 <= Y < GH and (over or g[Y][X] == '.'): g[Y][X] = ch

def pose(hand, ang, lvl=0, up=False, swing=0, lean=(0, 0), lant='still', halo=0, hue=EMBER, sleeve=True, extra=(), lit=None):
    """One frame on the work grid. extra: (dx, dy, ch, over) effect pixels relative to the lantern ring, or
    ('abs', x, y, ch) in base coordinates (always drawn over)."""
    g = sw.frame(hand=hand, ang=ang, lean=lean, swing=swing, body=body(lvl, up, lit=lit), sleeve=sleeve, lant=LANT[lant])
    rx, ry = ring_of(hand, ang, swing)
    for dx, dy, step in HALO.get(halo, []): put(g, rx + dx, ry + dy, hue[step], False)
    for e in extra:
        if e[0] == 'abs': put(g, e[1], e[2], e[3])
        else: put(g, rx + e[0], ry + e[1], e[2], e[3] if len(e) > 3 else False)
    return g

def rows_grid(rows):
    g = sw.blank()
    for r in range(len(rows)):
        for c in range(len(rows[0])):
            if rows[r][c] != '.': g[OY + r][OX + c] = rows[r][c]
    return g

def stand_grid(lvl=0, gem=None, lant=None, halo=0, hue=GOLD, specks=()):
    """The plain standing picture (base staff untouched) with small edits: demon, gems, flame, halo, specks."""
    rows = body(lvl, False, gem)
    if lant == 'tall': rows = base.flame(rows, 2)
    if lant == 'dim': rows = base.flame(rows, 1)
    g = rows_grid(rows)
    for dx, dy, step in HALO.get(halo, []): put(g, 28 + dx, 5 + dy, hue[step], False)
    for x, y, ch in specks: put(g, x, y, ch)
    return g

# ---------- 1. Ash Bolt ----------
RAISE = dict(hand=(24, 13), ang=0.0)
AIM_A = dict(hand=(25, 13), ang=0.47)
AIM_B = dict(hand=(26, 13), ang=0.47)
SNAP = dict(hand=(27, 14), ang=0.80, lean=(1, 0))
BOLT_DUR, BOLT_N = 2.0, 25                    # mobs.js: Ash Bolt dur 2; 25 hold frames = one step every 0.08 s

def rising(i):
    """An ember drifting up off the cage (alternates sides; adds life to the hold)."""
    return [(-1 + 2 * (i % 2), -1 - (i % 3), '2' if i % 2 else '3')]

def bolt_frames():
    h = []
    for i in range(BOLT_N):
        if i == 0: h.append(pose(**RAISE, lant='still')); continue
        burst1, burst2 = 1 <= i <= 5, i >= 20
        if burst1 or burst2:
            p = AIM_A if i % 2 else AIM_B
            sw_ = 0 if i % 2 else -1          # on aim B the lantern lags a pixel behind the jerk
            if burst1: h.append(pose(**p, swing=sw_, lant='still', halo=1))
            else: h.append(pose(**p, swing=sw_, lvl=1, lant='blaze' if i % 2 == 0 else 'tall', halo=3, extra=rising(i)))
            continue
        step = 1 if i < 10 else 2 if i < 15 else 3   # glow builds a step at a time while he holds the aim
        h.append(pose(**AIM_A, lvl=0 if i < 10 else 1, lant='still' if i < 10 else 'tall', halo=step,
                      extra=rising(i) if step == 3 else ()))
    # release: the snap (bolt bursts from the cage's front), follow-through, settle back
    burst = [(3, 3, '4', True), (4, 3, '4', True), (5, 3, '3'), (6, 3, '2'), (7, 3, '1'), (3, 2, '3'), (3, 4, '3'),
             (4, 2, '2'), (4, 4, '2'), (5, 2, '1'), (5, 4, '1'), (-3, 3, '2'), (0, -1, '2')]
    r = [pose(**SNAP, swing=3, lvl=1, lant='blaze', halo=2, extra=burst),
         pose(**AIM_A, swing=1, lvl=1, lant='tall', halo=1, extra=[(4, 1, '2'), (5, 5, '1'), (-2, -2, '1')]),
         pose(hand=(24, 14), ang=0.12, swing=-2, lant='dim', sleeve=True)]
    return h, r, [0.08, 0.12, 0.16]

# ---------- 2. Rite of Mending ----------
# Raised higher than a player's 2/3/4 rows: he is ~1.7x as tall, so 3/5/6.
R_RAISE = dict(hand=(24, 12), ang=0.0)
HI_A = dict(hand=(24, 10), ang=0.0)
HI_B = dict(hand=(24, 9), ang=0.0)
RITE_DUR, RITE_N = 2.0, 10                    # 10 hold frames = 0.2 s each; the pose steps every 0.4 s

def rite_frames():
    seq = ['raise', 'A', 'A', 'B', 'B', 'A', 'A', 'B', 'B', 'B']
    h = []
    for i, s in enumerate(seq):
        if s == 'raise': h.append(pose(**R_RAISE, lant='still', halo=1, hue=GOLD)); continue
        if s == 'A': h.append(pose(**HI_A, lant='still', halo=2, hue=dict(GOLD, lo='5', hi='6', top='6')))   # ~65%
        else: h.append(pose(**HI_B, lant='tall', halo=3, hue=dict(GOLD, lo='6', hi='7', top='8'), lit='hood',
                            extra=[(0, -1, '7')] if i % 2 else ()))  # 100%: brightest, the light catches his hood rim
    # release: flare at the lantern, gold light falls over him (specks drawn over the body, a few pixels only)
    fall1 = [('abs', x, y, c) for x, y, c in [(6, 12, '8'), (15, 11, '7'), (10, 15, '7'), (18, 15, '6'), (4, 17, '6'), (13, 18, '8')]]
    fall2 = [('abs', x, y, c) for x, y, c in [(7, 18, '7'), (16, 19, '6'), (11, 21, '8'), (3, 23, '6'), (19, 24, '7')]]
    fall3 = [(5, 26, '6'), (14, 27, '7'), (20, 26, '5')]
    r = [pose(**HI_B, lant='blaze', halo=3, hue=dict(GOLD, lo='6', hi='7', top='8'), lit='all',
              extra=[(0, -1, '8'), (-2, -2, '7'), (2, -2, '7')] + fall1),
         pose(**R_RAISE, lant='tall', halo=1, hue=GOLD, lit='hood', extra=fall2),
         stand_grid(specks=fall3)]
    return h, r, [0.14, 0.16, 0.18]

# ---------- 3. Candle Wake ----------
# v0.309 (owner, Nov 30 19:09): Candle Wake is for himself, so it follows the player cast-hold rule for self/buff spells:
# the staff goes straight up and holds still (offensive = aimed with a shake, heal = raised high, summon = side-to-side
# wave). It used to tip 0.32 out toward the candle, which read as an attack.
LIFT = dict(hand=(23, 8), ang=0.0)
HIGH = dict(hand=(24, 3), ang=0.0, up=True)    # straight up over his hood, still

def wake_frames():
    seq = [  # (pose, demon level, lantern, halo, lantern swing, seconds)
        (LIFT, 0, 'tall', 1, -1, 0.12),       # heaving it up; the lantern lags on its chain
        (HIGH, 3, 'tall', 2, 0, 0.14),        # straight up over the hood; eyes white-hot (glow below stays dim)
        (HIGH, 3, 'blaze', 3, 0, 0.22),       # the peak: eyes white-hot, the cage blazes, the motes leave
        (HIGH, 3, 'tall', 2, 0, 0.22),        # held while the motes cross
        (LIFT, 0, 'still', 1, 1, 0.14),       # lowering; the lantern swings a pixel the other way
        (RAISE, 0, 'dim', 0, -1, 0.10),       # settling (the next frame is his idle)
    ]
    r, rt = [], []
    for p, lvl, lant, halo, swing, t in seq:
        kw = dict(p); up = kw.pop('up', False)
        r.append(pose(**kw, up=up, lvl=lvl, lant=lant, halo=halo, hue=GOLD, swing=swing)); rt.append(t)
    return r, rt, seq

def wakeheal_frames():
    r = [stand_grid(lvl=3, gem='8', lant='tall', halo=2, specks=[(10, 14, '7'), (14, 13, '6'), (12, 11, '7')]),
         stand_grid(lvl=3, gem='7', lant='tall', halo=1, specks=[(9, 16, '6'), (15, 15, '5')]),
         stand_grid(lvl=0, gem=None, lant=None)]
    return r, [0.12, 0.14, 0.16]

def trim(g): return sw.trim(g, AX)

# ---------- clips ----------
def grid_img(g): return base.to_img([''.join(r) for r in g], PAL)

def timeline_frames(segs, dt=0.02):
    """segs: list of (grid, seconds). Returns a function t -> grid and the total length."""
    total = sum(s for _, s in segs)
    def at(t):
        for g, s in segs:
            if t < s - 1e-9: return g
            t -= s
        return segs[-1][0]
    return at, total

def render(at, total, CW, CH, gx, gy, extra=None, dt=0.02):
    """Render every dt, merge identical neighbours (true timings, fewer frames)."""
    frames, times, last = [], [], None
    n = int(round(total / dt))
    for i in range(n):
        t = i * dt
        bg = base.floor(CW, CH)
        base.shadow(bg, gx + OX + 11, gy + FEET, 11)
        if extra: extra(bg, t, 'under')
        im = grid_img(at(t)); bg.paste(im, (gx, gy), im)
        if extra: extra(bg, t, 'over')
        b = bg.tobytes()
        if b == last: times[-1] += dt
        else: frames.append(bg); times.append(dt); last = b
    return frames, times

def idle_segs(ids):
    return [(sw.idle_grid(i), IDLE_T[i]) for i in ids]

def hexrgb(h): return (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16))

def bolt_clip(h, r, rt):
    segs = idle_segs([0, 1, 2, 3]) + [(g, BOLT_DUR / BOLT_N) for g in h] + list(zip(r, rt)) + idle_segs([4, 5, 0])
    at, total = timeline_frames(segs)
    t0 = sum(s for _, s in idle_segs([0, 1, 2, 3])) + BOLT_DUR
    rx, ry = ring_of(SNAP['hand'], SNAP['ang'], 3)
    sx, sy = OX + rx + 4, OY + ry + 3          # leaves from the cage's front
    CW, CH, gy = 104, GH - 7, -10
    C = {k: hexrgb(PAL[k]) for k in '1234'}
    def extra(bg, t, layer):
        if layer != 'over' or t < t0: return
        x = sx + (t - t0) * 190                # the bolt itself (the game draws its own; here so the clip reads)
        if x > CW + 4: return
        px = bg.load()
        for dx, dy, k in [(0, 0, '4'), (1, 0, '4'), (0, -1, '3'), (1, -1, '3'), (0, 1, '3'), (1, 1, '3'), (2, 0, '3'),
                          (-1, 0, '2'), (-2, 0, '2'), (-1, -1, '2'), (-1, 1, '2'), (-3, 0, '1'), (-4, 0, '1'), (-3, -1, '1')]:
            X, Y = int(x) + dx, sy + gy + dy
            if 0 <= X < CW and 0 <= Y < CH: px[X, Y] = C[k]
    return render(at, total, CW, CH, 0, gy, extra)

def rite_clip(h, r, rt):
    segs = idle_segs([0, 1, 2, 3]) + [(g, RITE_DUR / RITE_N) for g in h] + list(zip(r, rt)) + idle_segs([4, 5, 0])
    at, total = timeline_frames(segs)
    return render(at, total, 50, GH - 5, 0, -8)

# The candle on its iron stand (a floor pricket, about player height), drawn in the scene only; wick at (4, 0).
CANDLE = ["...k.....",
          "..kEEk...",
          "..kwwvk..",
          "..kwwvk..",
          "..kwwvk..",
          ".kkkkkkk.",
          ".kcCCCck.",
          "..kkckk..",
          "...kck...",
          "...kck...",
          "...kck...",
          "...kck...",
          "..kkCkk..",
          "...kck...",
          "...kck...",
          "..kcckk..",
          ".kc.k.ck.",
          "kc..k..ck",
          "k...k...k"]
CANDLE = [r.replace('..kEEk...', '..kEEEk..') for r in CANDLE]
CANDLE[1] = "..kEEEk.."
CPAL = dict(PAL, E="#efe6d0", w="#d8ccb4", v="#a89a80")

def wisp_img(i):
    pal = dict(base.PAL, k='#4a3a10', y='#ffd070', Y='#fff0b0', W='#fff6d8', s='#a89a70')
    return base.to_img(WISP_SPR[i], pal)
WISP_SPR = [["....k....", "...kyk...", "...kyk...", "..kyYyk..", "..kYWYk..", ".kyYWYyk.", ".kyYWWYk.", "kyYWWWYyk", "kyYWWWYyk", "kyyYWYyyk", ".kyyYyyk.", "..kkkkk..", "...ss....", "....s....", "...s....."],
            ["....k....", "...kyk...", "..kyYk...", "..kyYyk..", ".kyYWYk..", ".kyYWYyk.", ".kyYWWYk.", "kyYWWWYyk", "kyYWWWYyk", "kyyYWYyyk", ".kyyYyyk.", "..kkkkk..", "....ss...", "....s....", ".....s..."]]

WAKE_FORM = 0.94          # proposed: the wisp tears free as the pose ends (game today: WAKE.form = 0.5)
MOTE_T0, MOTE_T1 = 0.26, 0.62    # motes leave on the peak frame and reach the candle
STRETCH_T0 = 0.56                # candle flame stretches, flares white, tears
WISP_SPD, WISP_REACH = 11, 12    # mobs.js cwisp spd 11; world.js WAKE.reach 12

def wake_clip(r, rt, seq, hr, hrt):
    S = 4
    CW, CH = 112, 64
    gx, gy = -2, CH - 2 - (FEET + 1)            # his feet two pixels above the bottom edge
    mx, my = gx + AX, gy + FEET + 1              # his x and ground y in the canvas (game: m.x, m.y)
    cand_x = mx + 52                             # the candle about three tiles to his right
    cand = base.to_img(CANDLE, CPAL)
    ctop = my - len(CANDLE)                      # candle image top
    wick = (cand_x, ctop)                        # wick pixel; the flame sits above it
    intro = idle_segs([0, 1, 5])
    t_cast = sum(s for _, s in intro)
    cast_len = sum(rt)
    # flame (lantern) position in each wake frame, so motes leave from the cage
    flames = []
    for p, lvl, lant, halo, swing, t in seq:
        kw = dict(p); kw.pop('up', None)
        rx, ry = ring_of(kw['hand'], kw['ang'], swing)
        flames.append((gx + OX + rx, gy + OY + ry + 3))
    # the wisp: spawns at the candle at WAKE_FORM, drifts to him at 11 px/s, sinks in when within 12 px
    wx0, wy0 = cand_x, my - 1
    tx, ty = mx, my - 4
    dist = math.hypot(wx0 - tx, wy0 - ty) - WISP_REACH
    t_spawn = t_cast + WAKE_FORM
    t_arrive = t_spawn + dist / WISP_SPD
    SINK = 0.22
    t_heal = t_arrive + SINK
    segs = intro + list(zip(r, rt))
    idle_gap = t_arrive + 0.10 - (t_cast + cast_len)          # idle loop while the wisp drifts
    k = 0
    while idle_gap > 1e-6:
        i = k % len(IDLE); s = min(IDLE_T[i], idle_gap); segs.append((sw.idle_grid(i), s)); idle_gap -= s; k += 1
    segs += list(zip(hr, hrt)) + idle_segs([0, 1, 2])
    at, total = timeline_frames(segs)
    C = lambda h: hexrgb(h)
    GOLD1, GOLD2, WHITE, ORANGE, DIM = C('#ffd070'), C('#fff0b0'), C('#fff6d8'), C('#ff8a3c'), C('#a0802a')
    wimgs = [wisp_img(0), wisp_img(1)]

    def wisp_pos(t):
        L = math.hypot(wx0 - tx, wy0 - ty)
        f = min(dist, (t - t_spawn) * WISP_SPD) / L          # fraction of the way to him
        return wx0 + (tx - wx0) * f, wy0 + (ty - wy0) * f
    def extra(bg, t, layer):
        px = bg.load()
        tc = t - t_cast
        if layer == 'under':
            bx = cand_x - 4
            base.shadow(bg, cand_x, my - 1, 4)
            bg.paste(cand, (bx, ctop), cand)
            # candle flame: normal flicker, then the stretch, then out (a thread of smoke) while its wisp is loose
            if tc < STRETCH_T0 or t > t_heal + 0.3:
                lean = int(t * 6) % 3 == 0
                px[wick[0], wick[1] - 1] = GOLD2
                px[wick[0] + (1 if lean else 0), wick[1] - 2] = GOLD1
                px[wick[0], wick[1] - 3 + (1 if lean else 0)] = ORANGE if not lean else px[wick[0], wick[1] - 3 + 1]
            elif tc < WAKE_FORM:
                q = (tc - STRETCH_T0) / (WAKE_FORM - STRETCH_T0)
                n = 2 + int(round(q * 9))           # the flame stretches up to 11 px
                tear = q > 0.8                       # the top pulls away from the wick: one dark row splits it
                for i in range(n):
                    if tear and i == 2: continue
                    col = WHITE if (q > 0.45 and 0 < i < n - 1) else (GOLD2 if i < n / 2 else GOLD1)
                    px[wick[0], wick[1] - 1 - i] = col
                    if n > 3 and 0 < i < n - 1 and not (tear and i < 3):
                        px[wick[0] - 1, wick[1] - 1 - i] = GOLD1; px[wick[0] + 1, wick[1] - 1 - i] = GOLD1
                        if q > 0.4 and 1 < i < n - 2:   # a dim gold light round it as it flares
                            px[wick[0] - 2, wick[1] - 1 - i] = DIM; px[wick[0] + 2, wick[1] - 1 - i] = DIM
                if tear:                             # two sparks spit off as it tears
                    px[wick[0] - 2, wick[1] - 3] = GOLD2; px[wick[0] + 3, wick[1] - 4] = GOLD1
            else:   # out: a dark wick and a grey thread of smoke rising for a moment
                if t < t_spawn + 0.8:
                    s = int((t - t_spawn) * 10)
                    px[wick[0] + (s % 2), wick[1] - 2 - (s % 4)] = (110, 106, 116)
        if layer == 'over':
            # gold motes from the cage to the candle flame, on an arc
            if MOTE_T0 <= tc <= MOTE_T1 + 0.15:
                fi = min(len(seq) - 1, max(0, next((j for j in range(len(rt)) if tc < sum(rt[:j + 1])), len(rt) - 1)))
                sx, sy = flames[2]
                ex, ey = wick[0], wick[1] - 3
                for j in range(5):
                    u = (tc - MOTE_T0) / (MOTE_T1 - MOTE_T0) - j * 0.09
                    if u < 0 or u > 1: continue
                    x = sx + (ex - sx) * u; y = sy + (ey - sy) * u - math.sin(u * math.pi) * 9
                    px[int(round(x)), int(round(y))] = GOLD2 if j % 2 else GOLD1
                    if j == 0 and u < 1:   # the lead mote has a one-pixel tail
                        px[int(round(x - (ex - sx) * 0.04)), int(round(y))] = C('#a0802a')
            # the wisp drifting back, bobbing and flickering, then shrinking into his chest
            if t_spawn <= t < t_arrive:
                x, y = wisp_pos(t)
                bob = int(round(math.sin(t * 3) * 1.5))
                im = wimgs[int(t * 8) % 2]
                X, Y = int(round(x)), int(round(y))
                base.shadow(bg, X, Y, 3)
                bg.paste(im, (X - (im.width >> 1), Y - 5 + bob - im.height), im)
            elif t_arrive <= t < t_arrive + SINK:
                p = (t - t_arrive) / SINK
                x0, y0 = wisp_pos(t_arrive); y0 -= 10
                x = int(round(x0 + (mx - x0) * p)); y = int(round(y0 + (my - 14 - y0) * p))
                rr = max(0, int(round(2 * (1 - p))))
                for dx in range(-rr, rr + 1):
                    for dy in range(-rr, rr + 1): px[x + dx, y + dy] = GOLD1
                px[x, y] = WHITE
    return render(at, total, CW, CH, gx, gy, extra), S

def save(frames_times, path, scale):
    frames, times = frames_times
    base.save_gif(frames, times, path, scale)

def main():
    out = {"note": "v0.285 DRAFT (Art 2, Malrec pass). Formats match MOB_CASTS / BOSS_FX.casts: h = frames held while the cast "
                   "bar fills (spread evenly over the cast), r = frames played once when it goes off, rt = their seconds. "
                   "ax = his centre column (base is drawn centred on w>>1 = 15), by = 0 (bottom row = his feet).",
           "MOB_CASTS": {"malrec": {}}, "BOSS_FX_casts": {"malrec": {}}}
    h, r, rt = bolt_frames()
    out["MOB_CASTS"]["malrec"]["bolt"] = {"pal": PAL, "h": [trim(g) for g in h], "r": [trim(g) for g in r], "rt": rt}
    bolt_data = (h, r, rt)
    h2, r2, rt2 = rite_frames()
    out["MOB_CASTS"]["malrec"]["heal"] = {"pal": PAL, "h": [trim(g) for g in h2], "r": [trim(g) for g in r2], "rt": rt2}
    wr, wrt, seq = wake_frames()
    hr, hrt = wakeheal_frames()
    out["BOSS_FX_casts"]["malrec"]["wake"] = {"pal": PAL, "h": [], "r": [trim(g) for g in wr], "rt": wrt}
    out["BOSS_FX_casts"]["malrec"]["wakeheal"] = {"pal": PAL, "h": [], "r": [trim(g) for g in hr], "rt": hrt}
    # anchors for the code side, relative to (his x, his feet): x right (facing right; mirror for left), y up negative
    def rel(g_x, g_y): return [g_x - AX, g_y - (FEET + 1)]
    srx, sry = ring_of(SNAP['hand'], SNAP['ang'], 3)
    flames = []
    for p, lvl, lant, halo, swing, t in seq:
        kw = dict(p); kw.pop('up', None)
        rx, ry = ring_of(kw['hand'], kw['ang'], swing); flames.append(rel(OX + rx, OY + ry + 3))
    out["anchors"] = {
        "bolt_from": rel(OX + srx + 4, OY + sry + 3),
        "bolt_note": "Ash Bolt should leave from the front of the lantern on the snap frame (r[0]), not his chest.",
        "wake_flame": flames,
        "wake_note": "the lantern flame in each wake frame; motes should start from wake_flame[2] (the peak frame).",
        "lantern_flame_standing": rel(OX + 28, OY + 8)}
    out["timing"] = {
        "bolt": "h: 25 frames over the 2 s cast (0.08 s each): raise, 5 shake (aim A/B), 14 hold on aim A (glow steps up at "
                "frames 6, 10, 15), 5 shake; r: snap 0.08, follow 0.12, settle 0.16",
        "heal": "h: 10 frames over the 2 s cast (0.2 s each): raise, then high A/B swapping every 0.4 s, glow ~65% on A and "
                "full on B; r: flare 0.14, light falling 0.16, settle 0.18",
        "wake": "r: lift 0.12, high 0.14, peak 0.22, hold 0.22, lower 0.14, settle 0.10 = 0.94 s. Suggested effect timing "
                "(js/anim.js wakeDraw / world.js WAKE.form, code side): motes 0.26-0.62 s from wake_flame[2] to the candle, "
                "candle flame stretches 0.56-0.94 s and splits at the end, wisp appears at 0.94 s (WAKE.form 0.5 -> 0.94; "
                "the wisp shows up 0.44 s later than today, so the sim baseline may move).",
        "wakeheal": "r: 0.12, 0.14, 0.16 (clasp and stole gems flare gold, eyes flare white-hot)"}
    json.dump(out, open(os.path.join(ROOT, 'tools', 'malrec', 'casts.json'), 'w'), indent=1)

    os.makedirs('/tmp/malrec_casts', exist_ok=True)   # draft clips (the v0.288 clips came from older takes)
    save(bolt_clip(*bolt_data), '/tmp/malrec_casts/ashbolt.gif', 6)
    save(rite_clip(h2, r2, rt2), '/tmp/malrec_casts/rite.gif', 6)
    (wf, S) = wake_clip(wr, wrt, seq, hr, hrt)
    save(wf, '/tmp/malrec_casts/candlewake.gif', S)

    # stills for checking (not shipped)
    os.makedirs('/tmp/malrec_casts', exist_ok=True)
    def strip(gs, name, s=5):
        ims = [grid_img(g) for g in gs]
        bb = [im.getbbox() for im in ims]
        top = min(b[1] for b in bb) - 1; right = max(b[2] for b in bb) + 1
        w = right; hgt = GH - top
        sheet = Image.new('RGB', (w * len(ims), hgt), (92, 88, 98))
        for i, im in enumerate(ims): sheet.paste(im.crop((0, top, w, GH)), (i * w, 0), im.crop((0, top, w, GH)))
        sheet.resize((sheet.width * s, sheet.height * s), Image.NEAREST).save(f'/tmp/malrec_casts/{name}.png')
    strip([h[0], h[1], h[2], h[8], h[12], h[17]], 'bolt_h')
    strip([h[20], h[21]] + r, 'bolt_r')
    strip([h2[0], h2[1], h2[3]] + r2, 'rite')
    strip(wr, 'wake')
    strip(hr, 'wakeheal')
    print('wrote tools/malrec/casts.json and 3 gifs')

if __name__ == '__main__':
    main()
