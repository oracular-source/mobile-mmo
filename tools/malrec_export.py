"""Brother Malrec, take A "the puppet", in the game as pictures (MALREC7; the owner passed every look Dec 18-19; pictures, not
code, ENG1/BAKE1). Writes js/data/malrec8.js (numbers only), taken straight from the draft tool tools/malrec_take_a.py (round A8),
so the game draws exactly what was reviewed. js/malrec.js turns it into pictures; js/malrec_fight.js and js/malrec_entrance.js
pick which one to show when. He always faces you (front only, as drafted), never mirrored (lit from his left).

What the draft's scene() draws is split in two:
  * PICTURES (here): his body, hood, crown, the eye, all four sleeves, the threads up into the dark, the glow in a cuff's mouth,
    the sparks of the rip; the coal orb (84 frames, one full turn of its cracks) and the cast shot (16 ways x 6 flickers).
  * LIVE (the game): where he is, his bob and the reveal's shake (frame offsets stored here), the orbs' and the shot's flight
    paths, his floor shadow and the firelight (the game's own lights), which way the eye looks (an overlay picture per look).

Stored (game pixels: x from his middle, y from his feet row, so y 0 = the floor and he hangs LIFT px above it):
  pal       {letter: colour}
  box       [x0, y0, w, h] the one canvas every body frame sits on (symmetric round x 0, odd width, so drawPose never shifts it)
  base      rows of idle frame 0; a sequence's frame 0 = base + patches [row, col, letters] ('.' wipes a pixel), its later
            frames = its frame 0 + patches
  seq       {name: [patches per frame]}; off {name: [[dx, dy] per frame]} (bob up = dy -1; the reveal's shake = dx)
            idle2 / idle4 (12, his hover, two or four sleeves), cast2L/cast2R/cast4L/cast4R (12: the cuff on that side tips at you,
            fire gathers, recoil), spin2 / spin4 (the spin poses, keyed by SPIN), strain (3) and rip (4) (half health), emerge (8,
            the half-health orbs drop out of the lower cuffs), spawn (8, the first orbs drop out of the top cuffs)
  ms        frame times as reviewed
  eye       {box, n (empty hood), -2..2 (where the iris looks)}: overlay rows on the hood opening
  pts       points (bob 0): mouth L/R = where the cast shot leaves on frame 6, top / low = the cuff mouths the orbs drop from
  orb       {r: {radius: [{box, rows}...]}}: the coal orb, radius 7 (84 frames) and 3-6 (12 each, while it grows out of a cuff)
  shot      [16 directions][6 flickers] {box, rows}: the cast fireball, its short tail trailing opposite its flight
  death     {box, rows, p, ms, eyeOut, eyeI}: GAP, no drawn death yet: his threads are cut, he drops to the floor and the robe sinks
            into a heap (the owner's Dec 16 death, "the robes fall into a pile ... the eye comes out", on the new body)
  por       [x, y, n] his portrait crop on IMG.malrec (written into js/data/portraits.js)
  python3 tools/malrec_export.py"""
import json, math, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import malrec_take_a as A  # noqa: E402

OUT = os.path.join(HERE, '..', 'js', 'data', 'malrec8.js')
POR = os.path.join(HERE, '..', 'js', 'data', 'portraits.js')
KEY = {'k': 'k', 'h': 'h', 'S0': 'a', 'S1': 'b', 'S2': 'c', 'S3': 'd', 'R0': 'e', 'R1': 'r', 'R2': 'R', 'R3': 's',
       'Y0': 'o', 'Y1': 'y', 'Y2': 'Y', 'Y3': 'z', 'E1': '1', 'E0': '2', 'EV': '3', 'I0': '4', 'I1': '5', 'I2': '6', 'EW': '7',
       'W': 'W', 'F': 'F', 'f': 'f', 'X': 'X', 'x': 'x', 'c': 'C', 'T3': 'T', 'T2': 't', 'T1': 'u', 'T0': 'v'}
OY = A.FLOOR - A.LIFT - A.H          # canvas row of body row 0 (bob 0)


def to_game(px):
    return {(x - A.CX, y - A.FLOOR): KEY[c] for (x, y), c in px.items()}


def figure(t, look=0, sleeves=None, backk=0., taut=0, extra_threads=(), sparks=(), low=None, cuff=None, eye=True, threads=True):
    """A.scene() without the floor, fires, firelight, bob and shake: the picture the game moves about. Same layers, same order:
    sleeves, then the body over them, then the threads over the cloth (the darkest end never over the body), then sparks."""
    ox, oy = A.CX, OY
    put = lambda d: {(x + ox, y + oy): c for (x, y), c in d.items()}
    wl, wr = sleeves or ((22, 4), (22, 4))
    b = A.body(t, look, t * .7)
    if not eye:
        for (x, r) in list(b):
            if r < 18 and A.opening(x, r): b[(x, r)] = 'h'
    bodypx = put(b)
    slv = {}
    cw, ctip, cg = cuff or ('', 0, 0)
    lows = low or (A.low_pt(backk), A.low_pt(backk))
    if backk > 0:
        for s, at, nm in ((-1, lows[0], 'l'), (1, lows[1], 'r')):
            slv.update(put(A.back_sleeve(s, backk, at, *((ctip, cg, t) if nm in cw else (0, 0, t)))))
    for s, (wx, wy), nm in ((-1, wl, 'L'), (1, wr, 'R')):
        slv.update(put(A.sleeve(s, 13, 18, wx, wy, 0, *((ctip, cg, t) if nm in cw else (0, 0, t)))))
    thr = {}
    if threads:
        hand = (A.CX + round(2 * math.sin(t * 2 * math.pi / 10)), -30)
        pts = [(ox, oy - 1), (ox - 12, oy + 15), (ox + 12, oy + 15), (ox - wl[0], oy + wl[1] - 2), (ox + wr[0], oy + wr[1] - 2)]
        if backk > 0:
            for s, at in ((-1, lows[0]), (1, lows[1])): pts.append((ox + s * at[0], oy + at[1] - 2))
        pts += list(extra_threads)
        for (ax, ay) in pts:
            hx = hand[0] + (ax - A.CX) * .45
            for i, p in enumerate(A.line(ax, ay - 1, round(hx), hand[1])):
                if p[1] < 0: break
                thr.setdefault(p, 'T3' if i < 2 else 'T2' if i < 6 + taut * 4 else 'T1' if i < 14 + taut * 8 else 'T0')
    out = {}
    out.update(slv); out.update(bodypx)
    for p, c in thr.items():
        if not (c == 'T0' and p in bodypx): out[p] = c
    for (x, y, c) in sparks: out[(x, y)] = c
    return to_game(out)


# ---------- the sequences (each mirrors the draft function named) ----------
def idle(four):                      # A.idle_frames(12)
    fr, off = [], []
    for i in range(12):
        a = i / 12 * math.pi; b = 1 if i in (2, 3, 4, 5, 8, 9, 10) else 0; sway = round(math.sin(2 * a))
        fr.append(figure(i, sleeves=((22, 4 + sway), (22, 4 - sway)), backk=1. if four else 0)); off.append([0, -b])
    return fr, off


CAST_PLAN = [((22, 4), 0, 0, 0, 110), ((21, 6), .5, 0, 1, 90), ((20, 8), 1, 1, 1, 90), ((20, 8), 1, 2, .5, 90),
             ((20, 9), 1, 3, .5, 90), ((20, 9), 1, 4, 1, 80)]
RECOIL = [(24, 1), (23, 2), (22, 3), (22, 4), (22, 4), (22, 4)]
CAST_MS = [p[4] for p in CAST_PLAN] + [70, 70, 70, 70, 110, 110]


def cast(four, side):                # A.cast_frames: side 'L' (as drafted) or 'R' (the same move on his other cuff)
    fr = []; mir = (lambda x: 2 * A.CX - x) if side == 'R' else (lambda x: x)
    sl = (lambda at: (at, (22, 4))) if side == 'L' else (lambda at: ((22, 4), at))
    for i, (at, tip, g, taut, ms) in enumerate(CAST_PLAN):
        mx, my = A.mouth_xy(at, tip); sp = []
        if g >= 3:
            for q in range(3 + g):
                ang = q * 2.1 + i; r = 3 + (q + i) % 3
                sp.append((mir(round(mx + math.cos(ang) * r)), round(my + math.sin(ang) * r * .6), 'F' if q % 2 else 'X'))
        fr.append(figure(i, sleeves=sl(at), taut=taut, backk=1. if four else 0, cuff=(side, tip, g), sparks=sp))
    for j, at in enumerate(RECOIL):
        fr.append(figure(6 + j, sleeves=sl(at), taut=1 if j < 2 else 0, backk=1. if four else 0, cuff=(side, max(0, .3 - j * .15), 0)))
    return fr, [[0, 0]] * len(fr)


# the spin poses (A.spin_frames: e = how far into the spin, a = the ring's angle): lift = round(2e), lower lift = round(e),
# sway = round(1.5 e cos a); the game picks one from its own spin and the ring's angle
SPIN = [(1, 0, -1), (1, 0, 0), (1, 0, 1), (2, 1, -2), (2, 1, -1), (2, 1, 0), (2, 1, 1), (2, 1, 2)]


def spin(four):
    fr = []
    for (L, l, s) in SPIN:
        cuffs = ((22 - s, 4 - L), (22 + s, 4 - L)); low = ((A.LOW[0] - s, A.LOW[1] - l), (A.LOW[0] + s, A.LOW[1] - l))
        fr.append(figure(0, sleeves=cuffs, taut=1, backk=1. if four else 0, low=low if four else None))
    return fr, [[0, 0]] * len(fr)


def strain():                        # A.reveal_frames, the strain
    fr, off = [], []
    for i in range(3):
        ex = [(A.CX + s * 10, OY + 23) for s in (-1, 1)]
        fr.append(figure(20 + i, taut=1, extra_threads=ex[:1 + (i > 0)], sleeves=((21, 3), (21, 3)))); off.append([(-1, 1, 0)[i], 0])
    return fr, off


def rip():                           # A.reveal_frames, the rip out
    fr, off = [], []
    for i, k in enumerate((.25, .55, .85, 1.0)):
        sp = []
        for s in (-1, 1):
            for q in range(5):
                ang = q * 1.3 + i
                sp.append((A.CX + s * round(10 + k * 14 + math.cos(ang) * (3 + i)), OY + 22 + round(math.sin(ang) * (2 + i)), 'F' if q % 2 else 'X'))
        fr.append(figure(23 + i, taut=1, backk=k, sparks=sp, sleeves=((22, 3), (22, 3)))); off.append([(1, -1, 1, 0)[i], 0])
    return fr, off


JERK, BOBS, SWAY = (-1, -2, -2, 2, 1, 0, 0, 0), (0, 1, 1, 0, 0, 0, 0, 0), (0, 0, 0, -1, 1, 0, 0, 0)


def emerge(top):                     # A.emerge: top = the fight's first orbs (top cuffs), else the half-health pair (lower cuffs)
    fr, off = [], []
    for i in range(8):
        g = min(4, i + 1); cuff = (('LR' if top else 'lr'), 0, g) if i < 4 else None
        up = ((22, 4 + JERK[i]), (22, 4 + JERK[i])) if top else ((22, 4 - (i < 3)), (22, 4 - (i < 3)))
        lw = A.low_pt(1.); low = None if top else ((lw[0], lw[1] + JERK[i]), (lw[0], lw[1] + JERK[i]))
        fr.append(figure(40 + i, backk=0 if top else 1., cuff=cuff, low=low, sleeves=up, taut=1 if i < 3 else 0)); off.append([SWAY[i], -BOBS[i]])
    return fr, off


# ---------- his death (GAP: not drafted; the Dec 16 fall on the new body) ----------
DEATH_N = 19
DEATH_MS = [90 if i < 2 else 60 for i in range(DEATH_N - 1)] + [500]
EYE_I = 6                            # the eye leaves the hood on this frame (0.42 s in, MALREC_AT.eyeOutT as before)


def ease(u): u = max(0., min(1., u)); return u * u * (3 - 2 * u)


def death_frame(i):
    """Threads cut: he drops the 8 px to the floor, the four sleeves fall limp, then the empty robe caves in from the top
    (the hem keeps its rows and spreads) and the hood rides straight down on it, landing upright on the pile, opening to the front (owner, Dec 19)."""
    u = i / (DEATH_N - 1)
    drop = round(A.LIFT * min(1., (u / .28)) ** 2)
    fall = ease(u / .5)
    cave = ease((u - .3) / .65)
    tip = 0   # owner, Dec 19 22:17: the hood falls straight down onto the pile, its opening still facing you, so the two
              # souls come up out of it (was: tipped over to his left, ease((u - .62) / .38))
    b = A.body(0, 0, 0)
    if i >= EYE_I:
        for (x, r) in list(b):
            if r < 18 and A.opening(x, r): b[(x, r)] = 'h'
    # sleeves: thread points slide down and in as they go limp, onto the floor by the end
    up = (round(22 - 6 * fall), round(4 + 30 * fall + 8 * cave)); lo = (round(31 - 9 * fall), round(23 + 14 * fall + 4 * cave))
    slv = {}
    for s in (-1, 1):
        slv.update(A.back_sleeve(s, 1., lo))
        slv.update(A.sleeve(s, 13, 18, up[0], up[1], 0))
    # the robe rows (18..45 and the rags): keep the hem (40+), squeeze the rest from the top, widen as it settles
    robe_rows = list(range(18, 40)); keep = max(3, round(len(robe_rows) * (1 - .82 * cave)))
    rows = {}
    srcs = [robe_rows[round(j * (len(robe_rows) - 1) / max(1, keep - 1))] for j in range(keep)] + list(range(40, A.H + 4))
    top = A.H + 3 - len(srcs) + 1                      # new body row of the first kept robe row (the rags' last row stays put)
    wide = 1 + .28 * cave
    for j, sr in enumerate(srcs):
        nr = top + j; srcw = [x for (x, r) in b if r == sr]
        if not srcw: continue
        w0 = max(abs(x) for x in srcw); w = round(w0 * wide + (cave * 2 if sr < 40 else 0))
        for x in range(-w, w + 1):
            c = b.get((round(x * w0 / max(1, w)), sr))
            if c: rows[(x, nr)] = c
    # the hood rides the top of the robe down, then tips to his left and settles on the pile
    hood = {}
    sink = top - 18                                    # rows the hood has come down
    for (x, r), c in b.items():
        if r < 18:
            up_rows = 17 - r
            hx = x - round(9 * tip) - round(up_rows * .45 * tip); hy = r + sink + round(4 * tip) + round(x * .3 * tip)
            hood[(hx, hy)] = c
    px = {}
    for d in (slv, rows, hood): px.update(d)
    out = {}
    for (x, r), c in px.items():
        y = r + OY + drop - A.FLOOR
        if y <= 1: out[(x, y)] = KEY[c]
    eye_at = (0, round(12.4 + sink + OY + drop - A.FLOOR))
    return out, eye_at


# ---------- packing ----------
def box_of(frames):
    xs = [q[0] for f in frames for q in f]; ys = [q[1] for f in frames for q in f]
    hw = max(abs(min(xs)), abs(max(xs)))             # symmetric round his middle, odd width (drawPose never shifts it)
    return [-hw, min(ys), 2 * hw + 1, max(ys) - min(ys) + 1]


def canvas(px, B):
    g = [['.'] * B[2] for _ in range(B[3])]
    for (x, y), c in px.items():
        if B[0] <= x < B[0] + B[2] and B[1] <= y < B[1] + B[3]: g[y - B[1]][x - B[0]] = c
    return [''.join(r) for r in g]


def patches(base, rows):
    out = []
    for y, (a, b) in enumerate(zip(base, rows)):
        xs = [x for x in range(len(a)) if a[x] != b[x]]
        if xs: out.append([y, xs[0], b[xs[0]:xs[-1] + 1]])
    return out


def seqpack(base, frames):
    """Frame 0 of a sequence as patches over base; every later frame as patches over that sequence's frame 0."""
    return [patches(base, frames[0])] + [patches(frames[0], f) for f in frames[1:]]


def tight(px):
    xs = [q[0] for q in px]; ys = [q[1] for q in px]; B = [min(xs), min(ys), max(xs) - min(xs) + 1, max(ys) - min(ys) + 1]
    return {'box': B, 'rows': canvas(px, B)}


def orb_frames():
    o = {}
    for rad, n in ((7, 84), (6, 12), (5, 12), (4, 12), (3, 12)):
        o[rad] = [tight({k: KEY[c] for k, c in A.big_fire(0, 0, T, rad, 'ii').items()}) for T in range(n)]
    return o


def shot_frames():
    out = []
    for d in range(16):
        a = d * math.pi / 8; v = (8 * math.cos(a), 8 * math.sin(a))
        out.append([tight({k: KEY[c] for k, c in A.fire(0, 0, T, 4, v).items()}) for T in range(6)])
    return out


def build():
    seqs, offs = {}, {}
    for name, (fr, off) in (('idle2', idle(False)), ('idle4', idle(True)), ('cast2L', cast(False, 'L')), ('cast2R', cast(False, 'R')),
                            ('cast4L', cast(True, 'L')), ('cast4R', cast(True, 'R')), ('spin2', spin(False)), ('spin4', spin(True)),
                            ('strain', strain()), ('rip', rip()), ('emerge', emerge(False)), ('spawn', emerge(True))):
        seqs[name] = fr; offs[name] = off
    B = box_of([f for fs in seqs.values() for f in fs])
    base = canvas(seqs['idle2'][0], B)
    d = {'box': B, 'base': base, 'seq': {k: seqpack(base, [canvas(f, B) for f in fs]) for k, fs in seqs.items()}, 'off': offs,
         'ms': {'idle': 110, 'cast': CAST_MS, 'strain': 90, 'rip': 80, 'emerge': [100, 100, 100, 90, 90, 90, 90, 90]}, 'spin': SPIN}
    # the eye: overlay rows on the hood opening (bob 0, shake 0)
    op = [(x, r) for x in range(-12, 13) for r in range(18) if A.opening(x, r)]
    ex = [(x, r + OY - A.FLOOR) for (x, r) in op]
    EB = [min(q[0] for q in ex), min(q[1] for q in ex), max(q[0] for q in ex) - min(q[0] for q in ex) + 1, max(q[1] for q in ex) - min(q[1] for q in ex) + 1]
    eye = {'box': EB, 'n': canvas({(x, r + OY - A.FLOOR): 'h' for (x, r) in op}, EB)}
    for L in (-2, -1, 0, 1, 2):
        bb = A.body(0, L, 0); eye[str(L)] = canvas({(x, r + OY - A.FLOOR): KEY[bb[(x, r)]] for (x, r) in op}, EB)
    d['eye'] = eye
    mx, my = A.mouth_xy((20, 9), 1)
    lw = A.low_pt(1.)
    d['pts'] = {'L': [round(mx - A.CX), round(my - A.FLOOR)], 'R': [round(A.CX - mx), round(my - A.FLOOR)],
                'top': [round(22 + 1.5), 4 + 11 + OY - A.FLOOR], 'low': [round(lw[0] + 1.5), lw[1] + 9 + OY - A.FLOOR]}
    d['orb'] = orb_frames(); d['shot'] = shot_frames()
    # death
    dfr = [death_frame(i) for i in range(DEATH_N)]
    DB = box_of([f for f, _ in dfr]); drows = canvas(dfr[0][0], DB)
    d['death'] = {'box': DB, 'rows': drows, 'p': [patches(drows, canvas(f, DB)) for f, _ in dfr[1:]], 'ms': DEATH_MS,
                  'eyeI': EYE_I, 'eyeOut': list(dfr[EYE_I][1]), 'hoodOut': list(dfr[-1][1])}  # hoodOut: the hood's opening where it lies (the souls rise out of it)
    # his standing picture without threads, down to the floor: portraits, the name's height and the target ring go by it
    still = figure(0, threads=False)
    PB = box_of([still, {(0, 0): 'k'}]); d['still'] = {'box': PB, 'rows': canvas(still, PB)}
    d['por'] = [PB[2] // 2 - 9, 3, 18]
    pal = {KEY[k]: v for k, v in A.PAL.items() if k in KEY}
    bad = {c for r in base for c in r if c != '.' and c not in pal}
    assert not bad, bad
    d['pal'] = pal
    return d


if __name__ == '__main__':
    d = build()
    s = json.dumps(d, separators=(',', ':'))
    open(OUT, 'w').write("// Brother Malrec, take A the puppet, as pictures (MALREC7; numbers only; written by tools/malrec_export.py from tools/malrec_take_a.py).\n"
                         "'use strict';\nconst MALREC8=" + s + ";\n")
    print('wrote', OUT, len(s), 'bytes; box', d['box'], 'still', d['still']['box'], 'por', d['por'], 'eyeOut', d['death']['eyeOut'])
    t = open(POR).read(); t2 = re.sub(r'malrec:\[[-0-9,]+\]', 'malrec:' + json.dumps(d['por'], separators=(',', ':')), t, count=1)
    if t2 != t: open(POR, 'w').write(t2); print('portrait crop ->', d['por'])
    for k, v in d['seq'].items(): print(' ', k, len(json.dumps(v)))
