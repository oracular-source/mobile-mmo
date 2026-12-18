"""Brother Malrec, take A: "the puppet" (Art, owner Dec 18 00:27: "another pass at Malrec ... free reign now that we have context.
Maybe a couple different drafts"). DRAFT, not in the game; never touches js/.

THE IDEA: the robe is empty and the demon works it like a marionette. Malrec floats a few pixels off the floor (his shadow stays on the
ground), hung from thin threads of ember light that rise from his hood tip, shoulders and cuffs into the dark above and draw together
toward one hidden hand. His sleeves are up because the threads lift them by the cuffs, not because anything is inside: each cuff hangs
from its thread with the open mouth facing down. The great eye glares out of a tall deep hood whose opening is rimmed in a gold crown
(teeth and a red jewel), its brim covering the top of the eye. Vestments: soot cloak over red robe, a pointed red tabard with a gold eye
sigil, a long gold stole down both edges, a gold hem band; the cloak's hem rags drift because nothing stands in it.
Half health: the threads go taut, two more threads drop and rip a second pair of sleeves out of his back; two candle flames fall into
the ring.

TECHNIQUE (research Dec 18, for technique only: floating spirits, cultist bosses and puppet enemies on itch.io / OpenGameArt):
 1. Sell the float with a gap: the floor shadow stays put and narrows when the body bobs up, so the eye reads "hovering", not "short".
 2. Strings are 1 px lines whose colour steps from bright at the attach point to dark red, then stops: they light only where they pull,
    and the tension shows as a small pinch (the cloth tents up a pixel) at each attach point.
 3. Light only from a visible source: fire lights the cloth in two hard steps (no smoothing, no dithering), plus a stepped floor pool;
    the base cloth itself is shaded from the top-left with hue-shifted ramps (soot goes purple-grey, red goes orange in the light).
  python3 tools/malrec_take_a.py <out folder>   -> front.png, lineup.png, idle.gif, toss.gif, reveal.gif"""
import math, os, sys
from PIL import Image

OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/malrec_a'
os.makedirs(OUT, exist_ok=True)
PAL = {
    'k': '#0b0a0f', 'h': '#0e0a0c',
    'S0': '#110a0f', 'S1': '#2a1c24', 'S2': '#46323e', 'S3': '#5e4858',               # soot cloak, cool-purple highlight
    'R0': '#3e0a10', 'R1': '#5e141a', 'R2': '#8a1e24', 'R3': '#b8362a',               # red, warmer as it lightens
    'Y0': '#7a5a1a', 'Y1': '#c9a227', 'Y2': '#f0d070', 'Y3': '#fff2b0',               # gold
    'E1': '#e6dcc0', 'E0': '#a8977e', 'EV': '#b8483c', 'I0': '#6a0e10', 'I1': '#d8401c', 'I2': '#ffb050', 'EW': '#fff6e0',
    'W': '#fff6d8', 'F': '#ffd070', 'f': '#ff8a3c', 'X': '#ff5a2a', 'x': '#8a2414', 'c': '#2e0c0c',
    'T3': '#ffd070', 'T2': '#ff8a3c', 'T1': '#c8402a', 'T0': '#5e1812',
}
GROUND = (0x2a, 0x2a, 0x30)
RGB = {k: tuple(int(v[i:i + 2], 16) for i in (1, 3, 5)) for k, v in PAL.items()}
H = 46                       # hood tip to hem (today 42 with sleeves; Prior 36, Bellringer 33)
CW, CH, FLOOR = 80, 80, 74   # canvas and floor row
CX = 40


def rim(px):
    out = dict(px)
    for (x, y) in px:
        for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            out.setdefault(q, 'k')
    return out


def poly(pts, c):
    px = {}; xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    for y in range(math.floor(min(ys)), math.ceil(max(ys)) + 1):
        for x in range(math.floor(min(xs)), math.ceil(max(xs)) + 1):
            ins = False; X, Y = x + .5, y + .5
            for (x1, y1), (x2, y2) in zip(pts, pts[1:] + pts[:1]):
                if (y1 > Y) != (y2 > Y) and X < (x2 - x1) * (Y - y1) / (y2 - y1) + x1: ins = not ins
            if ins: px[(x, y)] = c
    return px


# ---------- the body (body coords: x from centre, r = row from hood tip) ----------
HOOD_HW = [0, 1, 1, 2, 2, 3, 4, 5, 6, 7, 8, 9, 9, 10, 10, 11, 11, 11]
EYE_C = (0, 12.4)


def sil(r):
    if r < len(HOOD_HW): return HOOD_HW[r]
    if r < 21: return (13, 14, 14)[r - 18]
    return round(15 + (r - 21) * 0.18)


def opening(x, r):           # the hood's mouth: an oval, its top cut flat by the brim so the eye is partly hidden
    return r >= 9 and ((x + .0) / 6.4) ** 2 + ((r - 12.3) / 5.0) ** 2 <= 1


def ow(r): return 3 + (r - 18) * 0.3   # half-width of the cloak's front opening


def eye(px, look, t):
    """The one big eye inside the hood: pale ball, red iris, slit pupil; it stares (no blink)."""
    ex, ey = EYE_C
    for (x, r) in list(px):
        if px[(x, r)] != 'h': continue
        d = ((x - ex) / 6.0) ** 2 + ((r - ey) / 4.7) ** 2
        if d > 1: continue
        c = 'E1' if (x - ex) < 2 and (r - ey) < 1 else 'E0'
        if d > .7: c = 'E0'
        if (x, r) in ((-5, 13), (5, 12), (-4, 15), (4, 15), (-5, 11), (5, 14)): c = 'EV'
        ix, iy = x - look - ex, r - ey - .2
        di = math.hypot(ix, iy * 1.05)
        if di <= 3.3:
            c = 'I1' if di < 2.4 else 'I0'
            if di < 1.6 and iy > 0: c = 'I2'
            if abs(ix) < .6 and abs(iy) < 2.6: c = 'k'
            if (round(ix), round(iy)) == (-2, -1): c = 'EW'
        px[(x, r)] = c


def body(t=0., look=0, rag_phase=0., four=0.):
    px = {}
    for r in range(H):
        w = sil(r)
        for x in range(-w, w + 1):
            e = w - abs(x)
            if r < 18:                                   # the hood
                c = 'S2' if x <= -w + 2 else 'S0' if x >= w - 1 else 'S1'
                if x <= -w and r > 3: c = 'S3'
                if opening(x, r): c = 'h'
            else:
                o = ow(r)
                if abs(x) > o:                           # the soot cloak, open at the front
                    c = 'S2' if x < 0 and e < 3 else 'S0' if e < 2 else 'S1'
                    if x < 0 and e == 0: c = 'S3'
                    for f in (4, 8):                     # folds, lit on their left
                        if r >= 26 and abs(x) == round(o) + f: c = 'S0'
                        if r >= 26 and x == -(round(o) + f) - 1 or (r >= 26 and x == round(o) + f - 1): c = 'S2' if c != 'S0' else c
                elif abs(x) > o - 2 and r < 42:          # the long stole along both edges
                    c = 'Y2' if x < 0 and abs(x) > o - 1 else 'Y1' if abs(x) > o - 1 else 'Y0'
                    if r in (36, 37): c = 'R3' if x < 0 else 'R2'   # a red band near its end
                else:                                    # the red robe
                    c = 'R2'
                    if r > 28 and abs(x) in (5, 8): c = 'R1'
                    if r > 28 and (x in (-6, -9, 4, 7)): c = 'R3'
                    if x <= -o + 3 and r < 30: c = 'R1'  # shadow under the stole
                    if r == 42 or r == 43: c = 'Y1' if r == 42 else 'Y0'
                    if r > 43: c = 'R1'
                # the pointed tabard over the robe (layered), gold-edged, with the eye sigil
                tw = 4 if r < 34 else 4 - (r - 33)
                if 18 <= r <= 37 and abs(x) <= tw:
                    c = 'Y1' if abs(x) == tw or r == 18 else 'R1'
                    if abs(x) == tw and x < 0: c = 'Y2'
                    if r > 18 and abs(x) < tw:
                        dx, dy = abs(x), abs(r - 25)
                        if dx + dy == 2: c = 'Y1'
                        if (x, r) == (0, 25): c = 'R3'
                        if x == 0 and r in (29, 30, 31): c = 'Y0'
                if r == 18 and abs(x) > tw and abs(x) <= o: c = 'Y1'   # yoke
            px[(x, r)] = c
    for x in range(-11, 12):                       # the hood's shadow falls on the shoulders
        if abs(x) > 4: px[(x, 18)] = 'k'; px[(x, 19)] = 'S0' if abs(x) > ow(19) + 1 else px[(x, 19)]
    # shoulder pinches where the threads pull (cloth tents up)
    for s in (-1, 1):
        for dx in (-1, 0, 1):
            px.setdefault((s * 12 + dx, 17), 'S2' if s < 0 else 'S1')
        px[(s * 12, 16)] = 'S2' if s < 0 else 'S1'
    for x in range(-sil(H - 2), sil(H - 2) + 1):    # a torn gold hem-trim on the cloak
        if abs(x) > ow(H - 2) and (x * 5) % 7 not in (0, 3): px[(x, H - 2)] = 'Y0' if x > 0 else 'Y1'
    # drifting rags on the hem
    for x in range(-sil(H - 1), sil(H - 1) + 1):
        o = ow(H - 1)
        if abs(x) <= o: n = 1 if math.sin(x * 2.1 + rag_phase) > .3 else 0
        else: n = max(0, round(1.0 + 1.3 * math.sin(x * 1.3 + rag_phase) + (x % 3 == 0)))
        for j in range(n):
            px[(x, H + j)] = ('R1' if abs(x) <= o else 'S0') if j < n - 1 else ('R0' if abs(x) <= o else 'S1')
    # hood opening rim: the gold crown
    rimpx = {}
    for (x, r), c in px.items():
        if r < 18 and c != 'h':
            if any(px.get((x + dx, r + dy)) == 'h' for dx in (-1, 0, 1) for dy in (-1, 0, 1)):
                rimpx[(x, r)] = 'Y2' if (x < 0 and r < 13) else 'Y0' if (x > 2 and r > 12) or r > 15 else 'Y1'
    px.update(rimpx)
    for x in range(-5, 6): px[(x, 8)] = 'Y1' if x > -3 else 'Y2'           # a solid brim band (covers the eye's top)
    for tx, ht in ((-5, 1), (-3, 2), (0, 3), (3, 2), (5, 1)):                                 # crown teeth
        for j in range(1, ht + 1): px[(tx, 8 - j)] = 'Y2' if tx <= 0 else 'Y1'
    px[(0, 6)] = 'R3'; px[(0, 5)] = 'Y3'; px[(0, 7)] = 'R2'                                     # red jewel under a gold point
    eye(px, look, t)
    return rim(px)


def sleeve(s, sx, sy, wx, wy, droop=0):
    """One empty sleeve, hung by its cuff from a thread like a puppet's wrist: (sx,sy) shoulder, (wx,wy) the thread point (right side
    coords; s mirrors). The arm-cloth runs up to the thread, and the bell cuff droops straight down from it, mouth facing the floor:
    black inside, red lining, gold edge."""
    m = lambda P: [(s * a, b) for a, b in P]
    bl = 11 + droop                                # how far the bell hangs below the thread point
    cl = poly(m([(sx - 2, sy - 3), (wx - 1, wy - 1), (wx + 1, wy + 3), (wx - 1, wy + 6), (sx, sy + 5)]), 'S1')
    # the drape: loose cloth hanging under the raised arm, from the cuff back to his side, its lower edge torn
    dr = poly(m([(wx - 1, wy + 2), (wx - 2, wy + bl - 2), ((wx + sx) / 2, (wy + bl + sy + 8) / 2 + 1), (sx, sy + 8), (sx - 1, sy + 4)]), 'S0')
    for (x, y) in list(dr):
        if (x, y + 1) not in dr and (x * 7) % 3 == 0: dr[(x, y + 1)] = 'S0'   # rags
    for (x, y) in list(dr):
        if (x, y - 2) in dr and (x, y - 1) in dr and abs(x) % 4 == 1: dr[(x, y)] = 'S1'  # folds catching light
    for (x, y) in list(cl):
        if (x, y - 1) not in cl: cl[(x, y)] = 'S2' if s < 0 else 'S1'
    bell = poly(m([(wx - 1, wy - 1), (wx + 2, wy - 1), (wx + 6, wy + bl), (wx - 3, wy + bl)]), 'S1')
    for (x, y) in list(bell):
        out = s * x > s * (s * wx + s * 1.5) if False else (s * x) > wx + 1
        bell[(x, y)] = ('S3' if s < 0 else 'S2') if (x - s, y) not in bell and s * x < wx + 1 else 'S0' if (x + s, y) not in bell else 'S1'
        if y - wy in (bl - 4, bl - 3): bell[(x, y)] = 'Y2' if (y - wy == bl - 4 and s < 0) else 'Y1' if y - wy == bl - 4 else 'Y0'
    cl.update(bell)
    mcx, mcy = s * (wx + 1.5), wy + bl
    for y in range(round(mcy) - 2, round(mcy) + 3):
        for x in range(round(mcx) - 5, round(mcx) + 6):
            q = ((x - mcx) / 4.6) ** 2 + ((y - mcy) / 1.7) ** 2
            if q <= 1: cl[(x, y)] = 'h' if (q < .45 and y <= mcy) else 'R2' if q < .75 and y <= mcy else 'Y1' if y >= mcy else 'R1'
    cl[(s * wx, wy - 2)] = 'S2'                    # the pinch where the thread holds the cuff
    cl[(s * (wx + 1), wy - 2)] = 'S1'
    return rim(cl)


def back_sleeve(s, k):
    """The second pair (half health): ripped out of his back, lower and wider; k 0..1 how far out."""
    sx, sy = 9, 25
    wx = round(10 + k * 18); wy = round(26 - k * 2)
    return sleeve(s, sx, sy, wx, wy, droop=-1)


# ---------- fire ----------
def fire(cx, cy, t, rad=3, vel=(0, 0)):
    px = {}
    sp = math.hypot(*vel)
    if sp > .1:                                   # flame tail streams behind it
        ux, uy = -vel[0] / sp, -vel[1] / sp
        n = min(7, 2 + round(sp * 1.2))
        for i in range(1, n + 1):
            d = rad + i * .9
            px[(round(cx + ux * d), round(cy + uy * d))] = 'f' if i < 2 else 'X' if i < n * .6 else 'x'
            if i < n - 2: px[(round(cx + ux * d + uy * .9), round(cy + uy * d - ux * .9))] = 'X' if i < 3 else 'x'
    for y in range(-rad - 1, rad + 2):
        for x in range(-rad - 1, rad + 2):
            d = math.hypot(x, y)
            if d > rad + .25: continue
            if d > rad - .8: c = 'f' if (x + y) < 0 else 'X'
            elif d > 1.3: c = 'F' if (x + y) < 1 else 'f'
            else: c = 'c'
            if c == 'f' and (x * 3 + y * 5 + int(t)) % 7 == 0: c = 'F'
            px[(round(cx) + x, round(cy) + y)] = c
    px[(round(cx), round(cy))] = 'X' if int(t) % 2 else 'x'          # the coal glows
    px[(round(cx) - 1, round(cy) - 2)] = 'W'
    lick = (int(t) % 3) - 1                                           # a flick of flame on top
    px[(round(cx) + lick, round(cy) - rad - 1)] = 'F'
    return px


# ---------- scene ----------
def line(x0, y0, x1, y1):
    pts = []; n = max(abs(x1 - x0), abs(y1 - y0), 1)
    for i in range(n + 1):
        pts.append((round(x0 + (x1 - x0) * i / n), round(y0 + (y1 - y0) * i / n)))
    return pts


def scene(t, fires, look=0, bob=0, sleeves=None, backk=0., taut=0, extra_threads=(), shake=0, sparks=()):
    """t: animation clock (frames); fires: list of (angle or None, x, y, rad, vel). Returns an RGB image at 1x."""
    lift = 5 + bob
    oy = FLOOR - lift - H                         # canvas y of body row 0
    ox = CX + shake
    layers = []                                   # (dict in canvas coords, is_light_source)
    def put(d, bx=ox, by=oy): return {(x + bx, y + by): c for (x, y), c in d.items()}
    wl, wr = sleeves or ((22, 4), (22, 4))
    bodypx = put(body(t, look, t * .7))
    slv = {}
    if backk > 0:
        for s in (-1, 1): slv.update(put(back_sleeve(s, backk)))
    for s, (wx, wy) in ((-1, wl), (1, wr)): slv.update(put(sleeve(s, 13, 18, wx, wy)))
    back_f = [f for f in fires if f[0] is not None and math.sin(f[0]) < 0]
    front_f = [f for f in fires if not (f[0] is not None and math.sin(f[0]) < 0)]
    firepx_b, firepx_f = {}, {}
    for f in back_f: firepx_b.update(fire(f[1], f[2], t, f[3], f[4]))
    for f in front_f: firepx_f.update(fire(f[1], f[2], t, f[3], f[4]))
    # threads: hood tip, shoulders, cuffs (and the back pair) up to one hidden hand above
    hand = (CX + round(2 * math.sin(t * 2 * math.pi / 10)), -30)
    pts = [(ox, oy - 1), (ox - 12, oy + 15), (ox + 12, oy + 15), (ox - wl[0], oy + wl[1] - 2), (ox + wr[0], oy + wr[1] - 2)]
    if backk > 0:
        for s in (-1, 1): pts.append((ox + s * round(10 + backk * 18), oy + round(26 - backk * 2) - 2))
    pts += list(extra_threads)
    thr = {}
    for (ax, ay) in pts:
        hx = hand[0] + (ax - CX) * .45           # the threads draw together but never quite meet in view
        for i, p in enumerate(line(ax, ay - 1, round(hx), hand[1])):
            if p[1] < 0: break
            c = 'T3' if i < 2 else 'T2' if i < 6 + taut * 4 else 'T1' if i < 14 + taut * 8 else 'T0'
            if c is None: break
            thr.setdefault(p, c)
    # compose
    img = Image.new('RGB', (CW, CH), GROUND)
    P = img.load()
    lights = [(f[1], f[2]) for f in fires]
    front_l = [(f[1], f[2]) for f in front_f]       # a fire behind him lights only the floor, not his front
    # floor: his shadow (stays on the floor, narrower when he rises) and a stepped pool of firelight
    sw = 15 - bob
    for y in range(FLOOR - 2, FLOOR + 3):
        for x in range(CX - 22, CX + 23):
            if 0 <= x < CW and 0 <= y < CH:
                if ((x - CX) / sw) ** 2 + ((y - FLOOR) / 2.2) ** 2 <= 1: P[x, y] = (0x1a, 0x18, 0x1e)
    for (lx, ly) in lights:
        gy = FLOOR - 1 + round((ly - (oy + 26)) * .3)
        for y in range(gy - 4, gy + 5):
            for x in range(round(lx) - 12, round(lx) + 13):
                if not (0 <= x < CW and 0 <= y < CH): continue
                q = ((x - lx) / 11) ** 2 + ((y - gy) / 3.6) ** 2
                if q <= 1 and P[x, y] == GROUND: P[x, y] = (0x3a, 0x2c, 0x2c) if q < .4 else (0x32, 0x2b, 0x2e)
    def lit(c, x, y):
        rgb = RGB[c]
        if c in ('k', 'h') or c.startswith('T') or c in 'WFfXxc': return rgb
        d = min((math.hypot(x - lx, y - ly) for lx, ly in front_l), default=99)
        a = .34 if d < 7 else .12 if d < 11 else 0
        warm = (255, 150, 80)
        return tuple(round(rgb[i] + (warm[i] - rgb[i]) * a * (.6 if c.startswith('Y') else 1)) for i in range(3))
    for d in (firepx_b, thr if False else {}, slv, bodypx):
        for (x, y), c in d.items():
            if 0 <= x < CW and 0 <= y < CH: P[x, y] = lit(c, x, y)
    for (x, y), c in thr.items():                 # threads over the cloth (they are light)
        if 0 <= x < CW and 0 <= y < CH and not (c in ('T0',) and (x, y) in bodypx): P[x, y] = RGB[c]
    for (x, y), c in firepx_f.items():
        if 0 <= x < CW and 0 <= y < CH: P[x, y] = RGB[c]
    for (x, y, c) in sparks:
        if 0 <= x < CW and 0 <= y < CH: P[x, y] = RGB[c]
    return img


def orbit(a, rad=4, vel=(0, 0), rx=28, ry=7, oy_off=26, bob=0):
    oy = FLOOR - 5 - bob - H
    return (a, CX + rx * math.cos(a), oy + oy_off + ry * math.sin(a), rad, vel)


def x6(img, n=6): return img.resize((img.width * n, img.height * n), Image.NEAREST)


def save_gif(frames, durs, name):
    big = [x6(f).convert('P', palette=Image.ADAPTIVE, colors=255, dither=Image.Dither.NONE) for f in frames]
    big[0].save(os.path.join(OUT, name), save_all=True, append_images=big[1:], duration=durs, loop=0, disposal=1)


BOB = [0, 0, 1, 1, 1, 0, 0, -0, 1, 1]           # a slow hover (in pixels up)
def idle_frames(n=10, four=False, look=0):
    out = []
    for i in range(n):
        a = i / n * 2 * math.pi
        b = 1 if i in (2, 3, 4, 7, 8) else 0
        sway = round(math.sin(a))
        fs = [orbit(a + k * math.pi, bob=b) for k in range(2)]
        if four: fs = [orbit(a + k * math.pi / 2, rad=4 if k % 2 == 0 else 3, rx=31, bob=b) for k in range(4)]
        out.append(scene(i, fs, look=look, bob=b, sleeves=((22, 4 + sway), (22, 4 - sway)), backk=1. if four else 0))
    return out


def main():
    fr = idle_frames()
    save_gif(fr, [110] * len(fr), 'idle.gif')
    front = scene(0, [orbit(math.pi * .15), orbit(math.pi * 1.15)])
    x6(front).save(os.path.join(OUT, 'front.png'))
    # ---- toss: fire A spins faster, the left cuff is dragged along, flung toward front-left, B keeps circling, A re-lights at the cuff
    frames, durs = [], []
    a = math.pi * .9; b_ang = a + math.pi
    speeds = [.35, .45, .6, .8, 1.0, 1.25, 1.5]
    for i, sp in enumerate(speeds):
        a += sp; b_ang += .35
        pull = min(1, i / 5)
        fA = orbit(a, rad=3, vel=(-math.sin(a) * sp * 6, math.cos(a) * sp * 2))
        wl = (round(22 - pull * 3 + 3 * math.cos(a) * pull), round(4 + pull * 3 + 2 * math.sin(a) * pull))
        frames.append(scene(i, [fA, orbit(b_ang)], look=-pull, sleeves=(wl, (22, 4)), taut=pull)); durs.append(100 if i < 4 else 80)
    # release: from the front-left of the ring, out toward the viewer
    rx0, ry0 = CX - 20, FLOOR - 5 - H + 26 + 5
    for j in range(5):
        b_ang += .35
        fx, fy = rx0 - 7 * (j + 1), ry0 + 6 * (j + 1)
        frames.append(scene(7 + j, [(None, fx, fy, 3 + (j > 1), (-7, 6)), orbit(b_ang)], look=-2,
                            sleeves=((16 if j < 2 else 19, 12 if j < 2 else 8), (22, 4)), taut=1 if j < 2 else 0)); durs.append(70)
    for j in range(6):                            # recover: a new flame grows at the cuff and swings back into the ring
        b_ang += .35
        k = j / 5
        ang = math.pi * (1.0 - .25 * k)
        o = orbit(ang)
        cx, cy = CX - 22 + (o[1] - (CX - 22)) * k, FLOOR - 5 - H + 10 + (o[2] - (FLOOR - 5 - H + 10)) * k
        frames.append(scene(12 + j, [(ang if k > .5 else None, cx, cy, 1 + round(2 * k), (0, 0)), orbit(b_ang)], look=-1 + k,
                            sleeves=((22, 4 + (1 if j < 3 else 0)), (22, 4)))); durs.append(100)
    save_gif(frames, durs, 'toss.gif')
    # ---- reveal: two-arm idle beat, threads go taut and shake, two new threads drop and rip the back sleeves out, candle flames fall in
    frames, durs = [], []
    for f in idle_frames(4): frames.append(f); durs.append(110)
    base = lambda a: [orbit(a), orbit(a + math.pi)]
    for i in range(3):                            # strain
        ex = [(CX + s * 10, FLOOR - 5 - H + 23) for s in (-1, 1)]
        frames.append(scene(20 + i, base(i * .4), look=0, taut=1, shake=(-1, 1, 0)[i], extra_threads=ex[:1 + (i > 0)],
                            sleeves=((21, 3), (21, 3)))); durs.append(90)
    for i, k in enumerate((.25, .55, .85, 1.0)):  # rip out
        sp = []
        for s in (-1, 1):
            for q in range(5):
                ang = q * 1.3 + i
                sp.append((CX + s * round(10 + k * 14 + math.cos(ang) * (3 + i)), FLOOR - 5 - H + 22 + round(math.sin(ang) * (2 + i)), 'F' if q % 2 else 'X'))
        frames.append(scene(23 + i, base(1.2 + i * .4), look=0, taut=1, backk=k, shake=(1, -1, 1, 0)[i], sparks=sp,
                            sleeves=((22, 3), (22, 3)))); durs.append(80)
    for i in range(4):                            # two candle flames fall from above into the ring
        a0 = 2.8 + i * .4
        drop = [(None, CX + s * 13, -2 + i * 9, 2 + (i > 1), (0, 5)) for s in (-1, 1)]
        if i == 3: drop = [orbit(a0 + math.pi / 2, rad=3, rx=31), orbit(a0 + 3 * math.pi / 2, rad=3, rx=31)]
        frames.append(scene(27 + i, base(a0) + drop, backk=1, sleeves=((22, 4), (22, 4)))); durs.append(90)
    for f in idle_frames(10, four=True): frames.append(f); durs.append(110)
    save_gif(frames, durs, 'reveal.gif')
    x6(idle_frames(1, four=True)[0]).save(os.path.join(OUT, 'front_four.png'))
    # ---- lineup at true size, one ground line, 4x
    mine = scene(0, [orbit(math.pi * .15), orbit(math.pi * 1.15)])
    def crop_fg(im, bg):
        im = im.convert('RGB'); px = im.load(); xs, ys = [], []
        for y in range(im.height):
            for x in range(im.width):
                if px[x, y] != bg: xs.append(x); ys.append(y)
        return im.crop((min(xs), min(ys), max(xs) + 1, max(ys) + 1))
    def rgba_crop(path):
        im = Image.open(path).convert('RGBA'); return im.crop(im.getbbox())
    def from6(path):
        im = Image.open(path).convert('RGB'); im = im.resize((im.width // 6, im.height // 6), Image.NEAREST)
        bg = im.getpixel((0, 0)); im = im.convert('RGBA'); d = im.load()
        for y in range(im.height):
            for x in range(im.width):
                if d[x, y][:3] == bg: d[x, y] = (0, 0, 0, 0)
        return im.crop(im.getbbox())
    mine_c = mine.crop((0, 0, CW, FLOOR + 3)).convert('RGBA'); d = mine_c.load()
    for y in range(mine_c.height):
        for x in range(mine_c.width):
            if d[x, y][:3] == GROUND: d[x, y] = (0, 0, 0, 0)
    mine_c = mine_c.crop(mine_c.getbbox())
    figs = [rgba_crop('/tmp/ref/zealot_real.png'), from6('/tmp/ref/prior_new_6x.png'), from6('/tmp/ref/bell_new_6x.png'),
            rgba_crop('/tmp/ref/malrec_real.png'), mine_c]
    W = sum(f.width for f in figs) + 8 * (len(figs) + 1); Hh = max(f.height for f in figs) + 8
    line_img = Image.new('RGBA', (W, Hh), GROUND + (255,))
    x = 8
    for f in figs:
        line_img.alpha_composite(f, (x, Hh - 4 - f.height)); x += f.width + 8
    x6(line_img.convert('RGB'), 4).save(os.path.join(OUT, 'lineup.png'))


if __name__ == '__main__':
    main()
