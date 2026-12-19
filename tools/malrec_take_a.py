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
ROUND 2 (owner Dec 18, picked take A): fire is a round head (bright core, small dark coal, flickering skin) with a SHORT tail that
follows its motion, between Art 2's in-game fire and a plain ball, never a meteor streak. The crown is a real circlet (band + five
teeth) and the hood mouth is lined red, so the gold reads as a crown, not a ring. The toss wind-up sweeps the front and both sides on
a widening circle (one fast frame behind him). The back pair are long sagging sleeves held out sideways, open end facing out.

MODEL SHEET (true pixels; x from his centre line, r = row from the hood tip, 0..45; draw every direction/pose from these)
  height     46 rows hood tip to hem (+ rags 0-3 rows) ; floats 5 px above the floor (+1 on the bob), shadow 31x5 stays on the floor
  hood       rows 0-17, half-width per row 0,1,1,2,3,4,5,6,7,8,9,9,10,10,11,11,11,11 (23 wide); soot, lit edge left
  crown      band rows 7-8, x -7..7 (wraps 1 px past the hood); teeth at x -6,-3,0,3,6, heights 2,3,4,3,2 above row 7, tips pale
             gold, soot gaps between; red jewel at (0,7)
  opening    oval centre (0,12.3), rx 6.4, ry 5.0, top cut flat at row 9 (brim covers the eye's top); lined red, no gold
  eye        oval centre (0,12.4), rx 6.0, ry 4.7 (13 x ~9, sides tucked under the cloth); iris r 3.3, slit pupil 1x5, one glint
  body       half-width: row 18 = 13, 19-20 = 14, then 15 + (r-21)*0.18 (hem 39 wide); black outline all round
  front      cloak opening half-width 3 + (r-18)*0.3; gold stole 2 px along both edges, red band rows 36-37, ends row 41;
             pointed tabard half-width 4 rows 18-33, point at row 37, gold edge, gold eye-diamond at (0,25);
             gold hem band rows 42-43 on the robe, torn gold trim row 44 on the cloak, rags drift below row 45
  threads    1 px, from: hood tip (0,-1), shoulders (+-12,15), raised cuffs (+-22,2), back cuffs (+-31,18); they lean in toward
             one point 30 px above the frame top (x pulled 55% toward the middle); colour steps 2 px bright gold, to 6 orange,
             to 14 red, then dark red (taut: bright parts 4-8 px longer); the cloth tents up 1 px at each anchor
  sleeves    raised pair: shoulder (+-13,18), cuff thread point (+-22,4), bell hangs 11 rows below it, 9-10 wide at the mouth,
             gold band 3-4 rows above the mouth, mouth oval rx 4.6 ry 1.7 facing the floor (black, red lining, gold lip)
             back pair (half health, round 3): the SAME puppet sleeve, from (+-12,24) to a thread point at (+-31,20): a gentle
             arch (rises 4 rows vs the top pair's 14), lower and wider so a clear gap sits under the top bells; bell 9 rows
             (2 shorter than the top pair's), mouth facing the floor; anchor (+-31,18)
             casting: the cuff tips toward you (bell 4 rows shorter, mouth a rounder oval ry 3.5) and fire grows inside the mouth
  fire       orbit centre at body row 26, rx 28 (31 with four fires / when winding up), ry 7 (front half drawn over him);
             head radius 4 (9 px; the second pair's two are radius 3), tail at most 5 px (+1 on flicker), coal 2x2
  ROUND 4    (owner Dec 18 20:02: two fire sizes, slower) orbit fires radius 7 (15 px; the half-health pair 6 = 13 px), coal 3x3
             (corners off), ring rx 33 (36 with four) ry 7, centred on body row 37 (low round his robe, under the lower cuffs), idle half a lap
             per 12 frames (half round 3's speed), spin peaks at ~4x idle; the cast shot stays radius 3-4. Canvas 96 x 80.
             Lower sleeves 3 rows lower: shoulder row 27, thread point (+-31,23), same arch.
  ROUND 5    big circling fires get their own style (no streaming tail; draft i ember wheel / ii coal orb, big_fire()); the cast
             shot is unchanged. Floats 8 px (was 5). Ring centre body row 47, ry 6 (rx 33 / 36, spin +3): the big fires pass
             below the lower bells' tips. scene() logs fire-on-sleeve pixels in OVERLAP. Canvas 96 x 84.
  ROUND 8    first orbs drop from the TOP cuffs (spawn), half-health orbs from the LOWER cuffs (reveal default); the whole
             puppet reacts: threads pull the arm up taut, body lifts, then the arm jolts down as the orb drops, body sways
  ROUND 7    new orbs come out of him (emerge()): from under the hem (default) or out of the lower cuffs; spawn.gif
  ROUND 6    owner picked ii (coal orb): every circling orb radius 7 (15 px), steady outline (only cracks/skin flicker).
ROUND 3 (owner Dec 18 evening: "maybe he just summons fire out of his sleeves and throws a fireball at you, and the ones that are
surrounding him spin around him every once in a while as a move ... kinda cheat a little"): the sling toss is gone. Two moves:
cast (a cuff tips at you, fire gathers in its mouth, the shot flies out with its tail trailing opposite its flight, the cuff
recoils) and spin (the ring speeds up, swings out wide for ~2.5 laps, draws back in). The lower pair now match the top pair.
  python3 tools/malrec_take_a.py <out folder>
     -> styles.png, idle_/idle_four_/spin_/spin_four_ <i|ii>.gif, cast.gif, cast_four.gif, reveal.gif, front.png, front_four.png, lineup.png"""
import math, os, sys
from PIL import Image

OUT = '/tmp/malrec_a2'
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
CW, CH, FLOOR = 96, 84, 74   # canvas and floor row (round 4: 96 wide; round 5: 84 tall for the low ring)
LIFT = 8                      # float gap above the floor (round 5: 8, was 5)
STYLE = 'ii'                  # the big circling fires' style: 'ii' coal orb (owner's pick, round 6); 'i' ember wheel kept for reference
OVERLAP = []                  # per scene: how many fire pixels land on a sleeve (round 5 check: must be 0)
CX = 48
ORAD, ORAD2 = 7, 7           # orbit fires: 15 px heads (13 px for the half-health pair); the cast shot stays 7-9 px
RX2, RX4, ORY, OYO = 33, 36, 6, 47   # ring half-width (two fires / four), half-height, centre row (low, round his hips, under the arms)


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
HOOD_HW = [0, 1, 1, 2, 3, 4, 5, 6, 7, 8, 9, 9, 10, 10, 11, 11, 11, 11]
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
                rimpx[(x, r)] = 'R2' if (x < 0 and r < 14) else 'R0' if (x > 2 and r > 12) or r > 15 else 'R1'   # red lining; the gold is the crown
    px.update(rimpx)
    # the crown: a gold circlet round the hood just above the eye, wider than the hood so it wraps it, five teeth with soot gaps
    for x in range(-7, 8):
        px[(x, 8)] = 'Y2' if x < -2 else 'Y1' if x < 4 else 'Y0'
        px[(x, 7)] = 'Y1' if x < 0 else 'Y0'
    for tx, ht in ((-6, 2), (-3, 3), (0, 4), (3, 3), (6, 2)):
        for j in range(1, ht + 1): px[(tx, 7 - j)] = 'Y3' if j == ht else 'Y2' if tx <= 0 else 'Y1'
    for gx in (-5, -4, -2, -1, 1, 2, 4, 5):                 # dark gaps between teeth so they read apart
        if (gx, 6) in px: px[(gx, 6)] = 'S0'
    px[(0, 7)] = 'R3'; px[(-1, 7)] = px[(1, 7)] = 'Y2'      # the red jewel
    eye(px, look, t)
    return rim(px)


def sleeve(s, sx, sy, wx, wy, droop=0, tip=0., glow=0, T=0):
    """One empty sleeve, hung by its cuff from a thread like a puppet's wrist: (sx,sy) shoulder, (wx,wy) the thread point (right side
    coords; s mirrors). The arm-cloth runs up to the thread, and the bell cuff droops straight down from it, mouth facing the floor:
    black inside, red lining, gold edge."""
    m = lambda P: [(s * a, b) for a, b in P]
    bl = round(11 + droop - 4 * tip)               # how far the bell hangs below the thread point (shorter when tipped at you)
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
    ry = 1.7 + 1.8 * tip; rx = 4.6 - .4 * tip; mcy -= tip * 1.5     # tipped toward you: the mouth opens into a rounder oval
    for y in range(round(mcy) - 4, round(mcy) + 5):
        for x in range(round(mcx) - 5, round(mcx) + 6):
            q = ((x - mcx) / rx) ** 2 + ((y - mcy) / ry) ** 2
            if q > 1: continue
            up = y <= mcy or tip > .5
            cl[(x, y)] = 'h' if (q < .45 and up) else 'R2' if q < .75 and up else 'Y1' if y >= mcy else 'R1'
            if glow and q < .45:                     # fire gathering in the dark mouth: grows from the middle out
                g = q / .45
                if g < glow * .25: cl[(x, y)] = 'W' if g < glow * .07 else 'F' if g < glow * .14 else 'f' if (x + y + T) % 3 else 'F'
                elif g < glow * .25 + .25: cl[(x, y)] = 'x' if glow < 3 else 'X'
    cl[(s * wx, wy - 2)] = 'S2'                    # the pinch where the thread holds the cuff
    cl[(s * (wx + 1), wy - 2)] = 'S1'
    return rim(cl)


LOW = (31, 23)                                     # the lower cuffs' thread point when fully out (upper pair: (22, 4))
LOW_SH = 27                                        # the lower pair's back-shoulder row (round 4: 3 rows lower, same arch)
def low_pt(k): return (round(12 + k * (LOW[0] - 12)), round(LOW_SH - k * (LOW_SH - LOW[1])))


def back_sleeve(s, k, at=None, tip=0., glow=0, T=0):
    """The second pair (half health): ripped out of his back, the same puppet sleeves as the top pair (hung from a thread by the
    cuff, bell mouth facing down), in a gentler arch: lower, wider, a shorter bell. k 0..1: how far out; at: its own thread point."""
    wx, wy = at or low_pt(k)
    return sleeve(s, 12, LOW_SH, wx, wy, droop=-2, tip=tip, glow=glow, T=T)


# ---------- fire ----------
def fire(cx, cy, t, rad=4, vel=(0, 0)):
    """Round fireball (owner Dec 18: like Art 2's in-game fire but "not a meteor"): a round head with a dark coal in a bright core,
    an orange skin whose edge flickers, and a SHORT tail licking behind it along its motion (at most ~0.6 of the head's width,
    about a third of Art 2's streak). Standing still, the tail licks upward like a flame."""
    px = {}; T = int(t); X0, Y0 = round(cx), round(cy)
    vx, vy = vel; sp = math.hypot(vx, vy)
    ux, uy = ((-vx / sp, -vy / sp) if sp > .3 else (0, -1))          # the tail points away from where it's going
    L = (2 if sp <= .3 else min(5 + (rad >= 6), 2 + round(sp * .5) + (rad >= 6))) + (T % 3 == 1)
    R = rad + L + 1
    for y in range(-R, R + 1):                                      # the tail, tapering: filled per pixel so it has no holes
        for x in range(-R, R + 1):
            al = x * ux + y * uy; ac = abs(x * uy - y * ux)
            if al < rad - 1 or al > rad - .5 + L: continue
            k = (al - (rad - 1)) / (L + .5); w = (rad - .3) * (1 - k)
            if ac > w: continue
            c = 'F' if ac < w * .4 and k < .45 else 'f' if ac < w * .75 and k < .8 else 'X' if k < .9 else 'x'
            px[(X0 + x, Y0 + y)] = c
    for y in range(-rad - 1, rad + 2):
        for x in range(-rad - 1, rad + 2):
            d = math.hypot(x, y)
            edge = rad + .3 - (.8 if (x * 7 + y * 3 + T) % 5 == 0 else 0)   # flickering rim
            if d > edge: continue
            lead = x * -ux + y * -uy                                 # >0 on the front (leading) side
            if rad >= 6:                                             # big orbit fire: skin, flame, a hot halo round a big coal
                if d > rad - 1.4: c = 'f' if lead > 0 or (x + y) < 0 else 'X'
                elif d > 2.7: c = 'F' if (x * 3 + y * 5 + T) % 4 else 'f'
                elif d > 1.7: c = 'W' if (x + y) < 1 else 'F'
                else: c = 'c'
            elif d > rad - .9: c = 'f' if lead > 0 or (x + y) < 0 else 'X'
            elif d > rad - 2.2: c = 'F'
            else: c = 'W' if (x + y) < 0 else 'F'                    # a bright core
            px[(X0 + x, Y0 + y)] = c
    if rad < 6:
        for q in ((0, 0), (1, 0), (0, 1), (1, 1)): px[(X0 + q[0], Y0 + q[1])] = 'c'   # the coal: a small dark lump, off-centre, glowing
    px[(X0 + (1 if T % 2 else 0), Y0 + (0 if T % 2 else 1))] = 'x'
    return px


def big_fire(cx, cy, t, rad=7, style='i'):
    """The big circling fires (round 5, owner: "make the fireballs different styles so we can differentiate them"): no streaming
    tail (that belongs to the cast shot), each turns on the spot as it circles.
    i  EMBER WHEEL: a flaming ring with a dark hot hollow and a coal at its hub; four bright flame spokes spin round it and lick
       out past its rim, so it reads as a rolling, spinning wheel of fire.
    ii COAL ORB: a big dark coal with molten cracks that slowly turn, wrapped in a thin skin of deep red-orange flame whose tongues
       curl up and round it."""
    px = {}; T = int(t); X0, Y0 = round(cx), round(cy)
    if style == 'i':
        spin = T * .55
        for y in range(-rad - 2, rad + 3):
            for x in range(-rad - 2, rad + 3):
                d = math.hypot(x, y); ang = math.atan2(y, x)
                seg = math.cos(4 * (ang - spin))           # four bright spokes going round
                if d <= rad + .3:
                    if d > rad - 2.6:                       # the burning ring
                        c = 'W' if seg > .75 and d < rad - .8 else 'F' if seg > .2 else 'f' if seg > -.5 else 'X'
                        if d > rad - .7 and c in 'WF': c = 'f'
                    elif d > 1.6: c = 'x' if seg < .6 else 'X'    # the dark hot hollow, spokes glowing across it
                    else: c = 'c'
                    px[(X0 + x, Y0 + y)] = c
                elif d <= rad + 1.8 and seg > .85:           # flame licking out where a spoke meets the rim
                    px[(X0 + x, Y0 + y)] = 'X' if d > rad + 1 else 'f'
        px[(X0, Y0)] = 'X' if T % 2 else 'x'
    else:
        swirl = T * .3
        for y in range(-rad - 3, rad + 2):
            for x in range(-rad - 2, rad + 3):
                d = math.hypot(x, y); ang = math.atan2(y, x)
                if d > rad + .3: continue                                                       # round 6: a steady outline, no pulsing
                if d > rad: c = 'X' if y < 0 else 'x'                                          # tongues past the rim
                elif d > rad - 1.3: c = 'X' if math.sin(3 * ang + swirl * 2) > 0 else 'x'    # the flame skin, deep red-orange
                elif d > rad - 2.2: c = 'R0'                                                    # the coal's dark crust
                else:                                                                           # the coal, cracks of molten light
                    c = 'c'
                    for kk in range(3):                                                         # three slow-turning molten cracks
                        th = swirl * .25 + kk * 2.1; dl = abs(x * math.sin(th) - y * math.cos(th) - (kk - 1) * 1.6)
                        along = x * math.cos(th) + y * math.sin(th)
                        if abs(along) > rad - 2.5 - kk * .5: continue
                        if dl < .5: c = 'F'
                        elif dl < 1.0 and c == 'c': c = 'X'
                    if (x + y) < -rad * .9 and c == 'c': c = 'x'                                 # lit edge of the coal, top-left
                if d > rad - 1.3 and y < -rad * .5 and (x + T) % 3 == 0: c = 'f'               # tongue tips catch the light
                px[(X0 + x, Y0 + y)] = c
    return px


def tangent(a, sp, rx=33, ry=8): return (-math.sin(a) * rx * sp, math.cos(a) * ry * sp)


# ---------- scene ----------
def line(x0, y0, x1, y1):
    pts = []; n = max(abs(x1 - x0), abs(y1 - y0), 1)
    for i in range(n + 1):
        pts.append((round(x0 + (x1 - x0) * i / n), round(y0 + (y1 - y0) * i / n)))
    return pts


def scene(t, fires, look=0, bob=0, sleeves=None, backk=0., taut=0, extra_threads=(), shake=0, sparks=(), low=None, cuff=None, glows=()):
    """low: the lower cuffs' thread points ((l),(r)); cuff: (which, tip, glow) with which in 'L','R','l','r' (upper/lower)."""
    """t: animation clock (frames); fires: list of (angle or None, x, y, rad, vel). Returns an RGB image at 1x."""
    lift = LIFT + bob
    oy = FLOOR - lift - H                         # canvas y of body row 0
    ox = CX + shake
    layers = []                                   # (dict in canvas coords, is_light_source)
    def put(d, bx=ox, by=oy): return {(x + bx, y + by): c for (x, y), c in d.items()}
    wl, wr = sleeves or ((22, 4), (22, 4))
    bodypx = put(body(t, look, t * .7))
    slv = {}
    cw, ctip, cg = cuff or ('', 0, 0)
    lows = low or (low_pt(backk), low_pt(backk))
    if backk > 0:
        for s, at, nm in ((-1, lows[0], 'l'), (1, lows[1], 'r')):
            slv.update(put(back_sleeve(s, backk, at, *((ctip, cg, t) if nm in cw else (0, 0, t)))))
    for s, (wx, wy), nm in ((-1, wl, 'L'), (1, wr, 'R')):
        slv.update(put(sleeve(s, 13, 18, wx, wy, 0, *((ctip, cg, t) if nm in cw else (0, 0, t)))))
    back_f = [f for f in fires if f[0] is not None and math.sin(f[0]) < 0]
    front_f = [f for f in fires if not (f[0] is not None and math.sin(f[0]) < 0)]
    firepx_b, firepx_f = {}, {}
    pick = lambda f: big_fire(f[1], f[2], t, f[3], STYLE) if f[3] >= 6 or (len(f) > 5 and f[5]) else fire(f[1], f[2], t, f[3], f[4])   # f[5]: a coal orb at any size
    for f in back_f: firepx_b.update(pick(f))
    for f in front_f: firepx_f.update(pick(f))
    OVERLAP.append((len(set(firepx_f) & set(slv)), len(set(firepx_b) & set(slv))))   # (in front of a sleeve, behind one)
    # threads: hood tip, shoulders, cuffs (and the back pair) up to one hidden hand above
    hand = (CX + round(2 * math.sin(t * 2 * math.pi / 10)), -30)
    pts = [(ox, oy - 1), (ox - 12, oy + 15), (ox + 12, oy + 15), (ox - wl[0], oy + wl[1] - 2), (ox + wr[0], oy + wr[1] - 2)]
    if backk > 0:
        for s, at in ((-1, lows[0]), (1, lows[1])): pts.append((ox + s * at[0], oy + at[1] - 2))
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
    front_l = [(f[1], f[2]) for f in front_f] + list(glows)
    lights = lights + list(glows)       # a fire behind him lights only the floor, not his front
    # floor: his shadow (stays on the floor, narrower when he rises) and a stepped pool of firelight
    sw = 15 - bob
    for y in range(FLOOR - 2, FLOOR + 3):
        for x in range(CX - 22, CX + 23):
            if 0 <= x < CW and 0 <= y < CH:
                if ((x - CX) / sw) ** 2 + ((y - FLOOR) / 2.2) ** 2 <= 1: P[x, y] = (0x1a, 0x18, 0x1e)
    for (lx, ly) in lights:
        gy = FLOOR - 1 + round((ly - (oy + OYO)) * .3)
        for y in range(gy - 4, gy + 5):
            for x in range(round(lx) - 12, round(lx) + 13):
                if not (0 <= x < CW and 0 <= y < CH): continue
                q = ((x - lx) / 11) ** 2 + ((y - gy) / 3.6) ** 2
                if q <= 1 and P[x, y] == GROUND: P[x, y] = (0x3a, 0x2c, 0x2c) if q < .4 else (0x32, 0x2b, 0x2e)
    def lit(c, x, y):
        rgb = RGB[c]
        if c in ('k', 'h') or c.startswith('T') or c in 'WFfXxc' or (c == 'R0' and False): return rgb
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


def orbit(a, rad=ORAD, vel=None, rx=RX2, ry=ORY, oy_off=OYO, bob=0, sp=.05):
    oy = FLOOR - LIFT - bob - H
    if vel is None: vel = tangent(a, sp, rx, ry)
    return (a, CX + rx * math.cos(a), oy + oy_off + ry * math.sin(a), rad, vel)


def x6(img, n=6): return img.resize((img.width * n, img.height * n), Image.NEAREST)


def save_gif(frames, durs, name):
    big = [x6(f).convert('P', palette=Image.ADAPTIVE, colors=255, dither=Image.Dither.NONE) for f in frames]
    big[0].save(os.path.join(OUT, name), save_all=True, append_images=big[1:], duration=durs, loop=0, disposal=1)


BOB = [0, 0, 1, 1, 1, 0, 0, -0, 1, 1]           # a slow hover (in pixels up)
def idle_frames(n=12, four=False, look=0, a0=0.):
    out = []
    for i in range(n):
        a = a0 + i / n * math.pi                     # half a lap per loop: half round 3's speed
        b = 1 if i in (2, 3, 4, 5, 8, 9, 10) else 0
        sway = round(math.sin(2 * a))
        fs = ring(a, False, sp=math.pi / n, b=b)
        if four: fs = ring(a, True, sp=math.pi / n, b=b)
        out.append(scene(i, fs, look=look, bob=b, sleeves=((22, 4 + sway), (22, 4 - sway)), backk=1. if four else 0))
    return out


def ring(a, four, sp=.3, rx=None, ry=ORY, b=0):
    if four: return [orbit(a + k * math.pi / 2, rad=ORAD if k % 2 == 0 else ORAD2, rx=rx or RX4, ry=ry, bob=b, sp=sp) for k in range(4)]
    return [orbit(a + k * math.pi, rx=rx or RX2, ry=ry, bob=b, sp=sp) for k in range(2)]


def mouth_xy(at, tip, lower=False, bob=0):
    """Canvas spot of a LEFT cuff's mouth centre (where the cast fire is born)."""
    wx, wy = at; bl = round((9 if lower else 11) - 4 * tip)
    return CX - (wx + 1.5), FLOOR - LIFT - bob - H + wy + bl - tip * 1.5


def cast_frames(four):
    """His basic attack (owner Dec 18: "he just summons fire out of his sleeves and throws a fireball at you"): the thread jerks the
    left cuff so its mouth tips toward you, fire gathers inside the dark mouth, a fireball shoots out at the viewer (front-left),
    its short tail always trailing opposite its flight, and the cuff recoils up. The ring keeps its slow orbit throughout."""
    frames, durs = [], []
    # (left cuff thread point, tip, glow, taut, look, ms)
    plan = [((22, 4), 0, 0, 0, 0, 110), ((21, 6), .5, 0, 1, -1, 90), ((20, 8), 1, 1, 1, -1, 90), ((20, 8), 1, 2, .5, -2, 90),
            ((20, 9), 1, 3, .5, -2, 90), ((20, 9), 1, 4, 1, -2, 80)]
    a = .67                                          # the ring drifts slowly across his front/back, clear of the shot's path
    for i, (at, tip, g, taut, look, ms) in enumerate(plan):
        a += .1
        mx, my = mouth_xy(at, tip)
        sp = []
        if g >= 3:                                   # sparks spitting from the mouth
            for q in range(3 + g):
                ang = q * 2.1 + i; r = 3 + (q + i) % 3
                sp.append((round(mx + math.cos(ang) * r), round(my + math.sin(ang) * r * .6), 'F' if q % 2 else 'X'))
        frames.append(scene(i, ring(a, four, sp=.1), look=look, sleeves=(at, (22, 4)), taut=taut, backk=1. if four else 0,
                            cuff=('L', tip, g), glows=[(mx, my)] if g >= 2 else [], sparks=sp)); durs.append(ms)
    # the shot: born at the mouth, flying front-left and speeding up; the cuff snaps back up and settles
    fx, fy = mouth_xy((20, 9), 1); v = (-4.0, 5.0)
    recoil = [(24, 1), (23, 2), (22, 3), (22, 4), (22, 4), (22, 4)]
    for j, at in enumerate(recoil):
        a += .1
        fl = []
        if j < 4:
            m = (1.0, 1.4, 1.8, 2.2)[j]; dv = (v[0] * m, v[1] * m)
            if four: dv = ((-6, 1), (-8, 2), (-7, 6), (-6, 9))[j]   # four arms: out over the lower sleeve first, then down at you
            fx += dv[0]; fy += dv[1]
            fl = [(None, fx, fy, 3 + (j > 0), dv)]
        frames.append(scene(6 + j, ring(a, four, sp=.1) + fl, look=-2 if j < 3 else -1, sleeves=(at, (22, 4)), taut=1 if j < 2 else 0,
                            backk=1. if four else 0, cuff=('L', max(0, .3 - j * .15), 0))); durs.append(70 if j < 4 else 110)
    return frames, durs


def spin_frames(four, n=28):
    """The ring move: the circling fires speed up and swing out into a wide fast circle (about two and a half laps), tails trailing
    round the circle, then draw back in to the slow orbit. Threads go taut and the cuffs lift and sway with the swing."""
    frames, durs = [], []
    a = .3
    for i in range(n):
        e = math.sin(math.pi * i / (n - 1)) ** 1.5    # 0 -> 1 -> 0: how far into the spin
        sp = .12 + .42 * e                           # round 4: gentler (idle is ~.13)
        a += sp
        rx = (RX4 if four else RX2) + round(3 * e); ry = ORY
        sway = round(1.5 * e * math.cos(a))
        cuffs = ((22 - sway, 4 - round(2 * e)), (22 + sway, 4 - round(2 * e)))
        low = ((LOW[0] - sway, LOW[1] - round(e)), (LOW[0] + sway, LOW[1] - round(e)))
        frames.append(scene(i, ring(a, four, sp=sp, rx=rx, ry=ry), look=round(2 * math.cos(a) * e), sleeves=cuffs, taut=1 if e > .4 else 0,
                            backk=1. if four else 0, low=low if four else None)); durs.append(90)
    return frames, durs


HEM = H - 1                                        # body row of the hem's bottom edge


def emerge(frames, durs, how, base_four=False, spawn=False):
    """New coal orbs come out of Malrec (round 7). how='hem': they glow through the hem first, then slide out from under the robe
    at both sides and swing up into the ring, growing to full size. how='sleeves': they glow in the lower cuffs' mouths and drop
    out into the ring. spawn=True: the fight's first two orbs (no ring yet, no lower arms). Ends with the ring at a = pi/2, where
    idle_frames(a0=pi/2) picks up."""
    oy = FLOOR - LIFT - H
    four = not spawn
    n = 8; aE = math.pi / 2
    for i in range(n):
        a = aE - (n - 1 - i) * .13                      # the old orbs keep their slow drift and land on aE
        base = [] if spawn else ring(a, False, sp=.13)
        g = min(4, i + 1)                               # how hot the source glows (frames 0-2)
        k = max(0., (i - 2) / (n - 3))                  # 0..1: out and into place
        ke = k * k * (3 - 2 * k)
        new, glows, sp = [], [], []
        jerk, bobs, sway = (-1, -2, -2, 2, 1, 0, 0, 0), (0, 1, 1, 0, 0, 0, 0, 0), (0, 0, 0, -1, 1, 0, 0, 0)
        for sgn, ang in ((-1, a + math.pi / 2), (1, a + 3 * math.pi / 2)) if not spawn else ((-1, a + math.pi / 2), (1, a - math.pi / 2)):
            tx = CX + (RX4 if four else RX2) * math.cos(ang); ty = oy + OYO + ORY * math.sin(ang)
            if how == 'hem': sx, sy = CX + sgn * 7, oy + HEM + 1
            elif how == 'top': sx, sy = CX + sgn * (22 + 1.5), oy + 4 + 11 + jerk[i]
            else:
                lw = low_pt(1.); sx, sy = CX + sgn * (lw[0] + 1.5), oy + lw[1] + 9 + jerk[i]
            if i < 3:                                   # the glow before it appears
                glows.append((sx, sy - 1))
                if how == 'hem':
                    for q in range(2 + i):
                        sp.append((round(sx + (q * 3 % 7) - 3), oy + HEM + 1 + (q + i) % 2, 'F' if (q + i) % 2 else 'X'))
                continue
            x = sx + (tx - sx) * ke; y = sy + (ty - sy) * ke - (math.sin(math.pi * ke) * (3 if how == 'hem' else -2))
            rad = round(3 + 4 * ke)
            depth = ang if ke > .7 else math.pi / 2      # stays in front until it has nearly reached its place in the ring
            new.append((depth, x, y, rad, (0, 0), True))
        # whole-body reaction (owner: more than the cuff): the threads pull the arm up taut while the fire gathers, the shoulders
        # and robe lift with it, then the arm drops with a jolt as the orb falls out, the body sways and settles
        top = how == 'top'
        cuff = (('LR' if top else 'lr'), 0, g) if i < 4 else None
        up_slv = ((22, 4 + jerk[i]), (22, 4 + jerk[i])) if top else ((22, 4 - (i < 3)), (22, 4 - (i < 3)))
        lw = low_pt(1.); low = ((lw[0], lw[1] + jerk[i]), (lw[0], lw[1] + jerk[i])) if not top and how != 'hem' else None
        frames.append(scene(40 + i, base + new, backk=1. if four else 0, glows=glows, sparks=sp, cuff=cuff, low=low,
                            look=(0, 0, -1, 1, 0, 0, 0, 0)[i], sleeves=up_slv, taut=1 if i < 3 else 0, bob=bobs[i], shake=sway[i]))
        durs.append(100 if i < 3 else 90)


def spawn_frames():
    """The fight starts: an empty-handed beat, the first two coal orbs rise out from under his robe and settle into the slow ring."""
    frames, durs = [], []
    for i in range(3):
        frames.append(scene(i, [], look=0, sleeves=((22, 4), (22, 4)))); durs.append(120)
    emerge(frames, durs, 'top', spawn=True)   # owner, round 8: the first orbs drop out of his top sleeves
    for f in idle_frames(12, a0=0.)[1:]: frames.append(f); durs.append(110)   # the orbs landed at the sides = idle's a=0
    return frames, durs


def reveal_frames(how='sleeves'):   # round 8: the lower sleeves are the default
    # ---- reveal: two-arm idle beat, threads go taut and shake, two new threads drop and rip the back sleeves out, candle flames fall in
    frames, durs = [], []
    for f in idle_frames(4): frames.append(f); durs.append(110)
    base = lambda a: ring(a, False, sp=.1)
    for i in range(3):                            # strain
        ex = [(CX + s * 10, FLOOR - LIFT - H + 23) for s in (-1, 1)]
        frames.append(scene(20 + i, base(i * .4), look=0, taut=1, shake=(-1, 1, 0)[i], extra_threads=ex[:1 + (i > 0)],
                            sleeves=((21, 3), (21, 3)))); durs.append(90)
    for i, k in enumerate((.25, .55, .85, 1.0)):  # rip out
        sp = []
        for s in (-1, 1):
            for q in range(5):
                ang = q * 1.3 + i
                sp.append((CX + s * round(10 + k * 14 + math.cos(ang) * (3 + i)), FLOOR - LIFT - H + 22 + round(math.sin(ang) * (2 + i)), 'F' if q % 2 else 'X'))
        frames.append(scene(23 + i, base(1.2 + i * .4), look=0, taut=1, backk=k, shake=(1, -1, 1, 0)[i], sparks=sp,
                            sleeves=((22, 3), (22, 3)))); durs.append(80)
    # round 7 (owner: "dropping from the sky doesn't make sense"): the two new orbs come out of HIM, then the four-orb idle
    emerge(frames, durs, how)
    for f in idle_frames(12, four=True, a0=math.pi / 2)[1:]: frames.append(f); durs.append(110)
    return frames, durs


def main():
    OVERLAP.clear()
    fr, du = spawn_frames(); save_gif(fr, du, 'spawn.gif'); o1 = list(OVERLAP); OVERLAP.clear()
    fr, du = reveal_frames('sleeves'); save_gif(fr, du, 'reveal.gif'); o2 = list(OVERLAP)
    for nm, o in (('spawn', o1), ('reveal', o2)):
        print(nm, 'frames with fire in front of a sleeve:', [i for i, q in enumerate(o) if q[0]], ' behind:', [i for i, q in enumerate(o) if q[1]])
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
    if len(sys.argv) > 1: OUT = sys.argv[1]
    os.makedirs(OUT, exist_ok=True)
    main()
