"""HR1 built out (Art 2, Dec 24): take B of the riding horse in every view and state the game uses, for ?horse2=1.
python3 tools/horse2/build.py  ->  js/data/horses2.js (HORSE2_PAL, HORSES2). Never edit that file by hand.

ONE MEASURED HORSE. The side view is the approved take B (draw.py), untouched. Every other view is worked out from one
set of sizes read off that side view (MODEL below, in game pixels: u = along the horse from under the saddle, v = across,
z = up from the ground), looked at from the front, the back and both diagonals. So the head, neck, barrel and legs are the
same size in all of them. Left and right are one half mirrored, never two drawings.
LEGS are hand-set joints per beat (tables FRONT / HIND in draw.py for the trot, WF / WH here for the walk), the same table
for every view, so the footfall is the same whichever way it's going:
  trot: two beats, near front with far hind, then the other pair, a moment off the ground between.
  walk: four beats, near hind, near front, far hind, far front (today's walk had the fronts the wrong way round).
VIEWS: side 35 x 26 (toss 28 tall); s (toward you) and n (away) 21 wide; se and ne 31 wide, mirrored in the game for sw / nw."""
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.dirname(HERE)]
import draw as B, horse_draft as hd
from horse_draft import COATS, TACK, poly, line
K = '#0b0a0f'; GR = 24                                    # GR: the hoof row in a finished frame
DEPTH = .2                                                # how many rows lower a thing stands per pixel nearer to you

# ---------- the walk, joint by joint (x from the leg's root column, y in draw.py's rows, 23 = on the ground) ----------
WF = {0: ([(0, 14), (1, 18), (2, 21), (3, 23)], 1), 1: ([(0, 14), (1, 18), (1, 21), (2, 23)], 1), 2: ([(0, 14), (0, 18), (0, 21), (0, 23)], 1),
      3: ([(0, 14), (0, 18), (-1, 21), (-1, 23)], 1), 4: ([(0, 14), (-1, 18), (-2, 21), (-3, 23)], 1), 5: ([(0, 14), (1, 18), (-1, 20), (-3, 21)], 0),
      6: ([(0, 14), (2, 17), (1, 20), (0, 21)], 0), 7: ([(0, 14), (2, 17), (3, 20), (3, 22)], 0)}
WH = {0: ([(1, 13), (2, 15), (0, 18), (1, 21), (2, 23)], 1), 1: ([(1, 13), (2, 15), (0, 18), (0, 21), (1, 23)], 1), 2: ([(1, 13), (2, 15), (-1, 18), (-1, 21), (-1, 23)], 1),
      3: ([(1, 13), (1, 15), (-2, 18), (-2, 21), (-2, 23)], 1), 4: ([(1, 13), (0, 15), (-3, 18), (-3, 21), (-4, 23)], 1), 5: ([(1, 13), (1, 15), (-1, 17), (-3, 20), (-4, 21)], 0),
      6: ([(1, 13), (2, 15), (0, 17), (-1, 20), (-2, 21)], 0), 7: ([(1, 13), (3, 15), (1, 17), (1, 20), (2, 22)], 0)}
for i in range(8): B.FRONT['w%d' % i] = WF[i]; B.HIND['w%d' % i] = WH[i]
def walk_pose(i):
    q = hd.walk_pose(i); w = lambda n: 'w%d' % ((i + n) % 8)
    q['beats'] = (w(6), w(2), w(0), w(4)); return q                               # near front, far front, near hind, far hind
STILL = dict(beats=('stand',) * 4)

# ---------- side view: take B's own code, plus the paddock poses it didn't have ----------
B_NECK = [(17.0, 8.0), (19.0, 6.6), (21.0, 4.0), (23.0, 1.9), (25.6, 1.6), (26.4, 4.4), (25.0, 7.2), (24.6, 12.0), (20.5, 12.6)]
B_HEAD = [(24.2, 1.6), (26.6, 1.0), (28.2, 2.8), (31.0, 6.4), (31.6, 8.2), (30.2, 9.2), (28.4, 7.8), (26.6, 6.6), (25.0, 5.0)]
FACE = dict(ear={(25, -1), (25, 0), (26, 0)}, forelock={(26, 1), (27, 2)}, eye={(27, 3)}, nostril={(30, 7)}, muzzle={(30, 8), (31, 8), (29, 8), (30, 7), (31, 7)}, jaw={(26, 6), (26, 5)})
BLAZE = ((27, 1.8), (30.4, 6.4))
def side(pose, coat, tack=None, grow=0):
    """grow: extra rows on top (the toss), the hooves stay on the bottom row."""
    P = B.parts('b', dict(pose, neck=None)); P['by2'] = pose.get('by', 0); d = P['hdy']; bl = None
    sw = pose.get('tail', 0)
    if sw:                                                                       # the swish: the same tail, swung out from the dock
        P['tail'] = line((4.4, 8.4), (2.4 - sw * .7, 10.8), 2) | line((2.4 - sw * .7, 10.8), (2.2 - sw * 1.1, 15.6 - abs(sw) * .9), 2) | line((2.2 - sw * 1.1, 15.6 - abs(sw) * .9), (3 - sw * 1.2, 19 - abs(sw) * 1.4), 1)
    if pose.get('up'):                                                           # looking up: neck and head a row higher
        P['neck'] = poly([(x, y - 1 if y < 6 else y) for x, y in B_NECK]); d = -1
        P['head'] = {(x, y - 1) for x, y in poly(B_HEAD)}
        for k, v in FACE.items(): P[k] = {(x, y - 1) for x, y in v}
        if pose.get('ear'): P['ear'] = {(24, -2), (24, -1), (25, -1)}
        P['hdy'] = -1
    if pose.get('toss'):                                                         # HS1's toss: the same head turned round the poll, same angles
        ang, dx, dy, st = pose['toss']; a = math.radians(ang); ca, sa = math.cos(a), math.sin(a)
        tf = lambda x, y: (26 + (x - 26) * ca - (y - 1 - 1) * sa + dx * .4, 1 + (x - 26) * sa + (y - 1 - 1) * ca + dy)
        px = lambda s: {tuple(int(math.floor(v)) for v in tf(x + .5, y + .5)) for x, y in s}
        P['head'] = poly([tf(x, y) for x, y in B_HEAD])
        P['neck'] = poly([(17.0, 8.0), (19.0, 6.6), (20.6, 4.2), tf(23.0, 1.9), tf(25.6, 1.6), tf(26.4, 4.4), tf(25.4, 6.4), (25.0, 8.0), (24.6, 12.0), (20.5, 12.6)])
        F = dict(FACE); F['ear'] = {(24, -1), (24, 0), (25, 0)} if st else FACE['ear']
        for k, v in F.items(): P[k] = px(v)
        P['head'] |= P['muzzle'] | P['jaw']; bl = line(tf(*BLAZE[0]), tf(*BLAZE[1]))
        P['head'] |= {q for q in P['ear'] if (q[0], q[1] + 1) in P['neck']}
        if st in (1, 2): P['nostril'] |= px({(31, 7)})                            # flared
    if pose.get('graze'):                                                        # nose in the grass: take B's small head
        P['neck'] = poly([(17.0, 8.0), (21.4, 8.0), (24.6, 11.6), (26.6, 15.2), (25.0, 17.4), (23.0, 14.6), (20.5, 13.0)])
        P['head'] = poly([(24.0, 15.2), (26.8, 14.0), (28.6, 17.0), (30.0, 21.0), (29.4, 22.9), (27.4, 22.9), (26.2, 20.2), (24.4, 18.2)])
        P.update(ear={(25, 14), (24, 14), (24, 13)}, forelock={(26, 15)}, eye={(26, 17)}, nostril={(29, 21)}, muzzle={(27, 22), (28, 22), (29, 22), (29, 21), (28, 21)}, jaw={(25, 18)}, crest=range(18, 27))
        bl = line((27.4, 15.8), (29.0, 20.2))
    keep, H0, D0, L0 = B.hd.line, B.H, B.DY, B.line
    B.H, B.DY = H0 + grow, D0 + grow; hd.H, hd.DY = B.H, B.DY
    def tacked(g, Q):
        C = COATS[coat]; dY = B.DY
        def put(s, col):
            for x, y in s:
                if 0 <= x < B.W and 0 <= y + dY < B.H: g[y + dY][x] = col
        put({p for p in Q['tail'] if g[p[1] + dY][p[0]] == '#a88850'}, {'chestnut': '#a88850', 'bay': '#16121a', 'grey': '#55514d', 'black': '#8a857c'}[coat])
        if C['s']:                                                               # the bay's dark lower legs
            for n in ('fh', 'ff', 'nh', 'nf'):
                s, h, kn = Q['legs'][n]; put({p for p in s if p[1] >= 17 and p not in Q['body'] and g[p[1] + dY][p[0]] in (C['C'], C['c'], C['L'], C['d'])}, C['s'])
        if C.get('a'):
            for n in ('fh', 'ff', 'nh', 'nf'):
                s, h, kn = Q['legs'][n]; put({p for p in ankle(s, h) if p not in Q['body'] and g[p[1] + dY][p[0]] in (C['C'], C['c'], C['L'], C['d'])}, C['a'] if n[0] == 'n' else C['H'])   # the far pair's ankles a step darker
        if coat == 'grey': put({p for p in Q['body'] if (p[0] * 7 + p[1] * 3) % 11 == 0 and 9 <= p[1] <= 12 and p[0] < 21}, C['c'])
        if bl is not None and C['b']: put({p for p in bl if p in Q['head'] and p not in Q['eye'] | Q['muzzle'] | Q['forelock']}, C['b'])
        if tack: tack(g, Q)
    try:
        if bl is not None: B.line = lambda a, b, w=1: set()                      # a turned head draws its own blaze
        if not COATS[coat]['b']: B.COATS[coat] = dict(COATS[coat], b=COATS[coat]['C'])
        return B.paint(P, 'b', coat, tacked)
    finally: B.H, B.DY, hd.H, hd.DY, B.line = H0, D0, H0, D0, L0; B.COATS[coat].update(b=BASE_B[coat])
BASE_B = {c: v['b'] for c, v in COATS.items()}

# ---------- the measured model (read off take B's side view; u 0 = column 14 of the side frame) ----------
# Each lump: (part, centre u v z, radii u v z, lean of the long axis in degrees). z: 0 = the hoof row, so side row r = 24 - z.
MODEL = [('body', (-1.5, 0, 12.6), (8.6, 5.3, 3.5), 0), ('body', (5.6, 0, 12.4), (4.6, 4.7, 3.9), 0), ('body', (-6.8, 0, 12.6), (4.0, 5.2, 3.7), 0),
         ('thigh', (-6.6, 3.2, 10.9), (2.7, 1.9, 4.2), 0), ('thigh', (-6.6, -3.2, 10.9), (2.7, 1.9, 4.2), 0),
         ('neck', (6.6, 0, 14.6), (4.4, 3.2, 3.0), 45), ('neck', (8.4, 0, 17.4), (4.4, 2.3, 2.4), 58), ('neck', (10.0, 0, 20.0), (3.2, 1.7, 2.2), 55),
         ('head', (12.0, 0, 20.6), (2.6, 2.3, 2.1), -50), ('head', (13.6, 0, 18.4), (3.0, 1.5, 1.6), -53), ('head', (15.2, 0, 16.2), (1.9, 1.35, 1.35), -53)]
ROOT = dict(front=(7, 2.7), hind=(-7, 3.2))               # leg roots: u of the root column, v from the middle line
DIRS = dict(s=(0, 1), n=(0, -1), se=(.72, .7), ne=(.72, -.7))   # which way forward points: (across the screen, toward you)
CX = dict(s=10, n=10, se=14, ne=14); WID = dict(s=21, n=21, se=31, ne=31); HT = 32
DROP = dict(s=0, n=2, se=0, ne=1)                       # from behind, the head and neck sink a little beyond the back
FEET = dict(s=1.4, n=1.4, se=1.4, ne=1.4)                 # rows the nearest hoof stands below the middle of the horse

def screen(view, u, v, z):
    """Where a point of the horse lands: (column, row, how near it is). v is + on the side you see in se / ne."""
    fx, fy = DIRS[view]; a = v if view in ('se', 's') else -v
    if view in ('s', 'n'): X, D = -a, u * fy
    else: X, D = (fx * u - fy * v if view == 'se' else fx * u - fy * v), (fy * u + fx * v)
    return CX[view] + X, (HT - 2) - FEET[view] - z + DEPTH * D, D

def cast(view, by, hy, tipz=0):
    """Every pixel of the body, neck and head in this view: (x, y) -> (nearness, part, normal, u, v, z)."""
    fx, fy = DIRS[view]; hit = {}
    for part, (cu, cv, cz), (ru, rv, rz), lean in MODEL:
        a = math.radians(lean); ca, sa = math.cos(a), math.sin(a); cz2 = cz - by - (hy + DROP[view] if part != 'body' and part != 'thigh' else 0)
        for y in range(HT):
            for x in range(WID[view]):
                X = x - CX[view]; Z0 = (HT - 2) - FEET[view] - y                    # points on this pixel's line of sight: D free, z = Z0 + DEPTH * D
                def at(D):
                    if view in ('s', 'n'): u, v = D * fy, -X * fy
                    else: n = fx * fx + fy * fy; u, v = (fx * X + fy * D) / n, (-fy * X + fx * D) / n
                    return u, v, Z0 + DEPTH * D
                def loc(p): du, dv, dz = p[0] - cu, p[1] - cv, p[2] - cz2; return ((du * ca + dz * sa) / ru, dv / rv, (-du * sa + dz * ca) / rz)
                o, q = loc(at(0)), loc(at(1)); d = [q[i] - o[i] for i in range(3)]
                A = sum(t * t for t in d); Bq = sum(o[i] * d[i] for i in range(3)); C = sum(t * t for t in o) - 1; disc = Bq * Bq - A * C
                if disc < 0: continue
                D = (-Bq + math.sqrt(disc)) / A; p = at(D); l = loc(p)
                nu, nv, nz = l[0] / ru, l[1] / rv, l[2] / rz; nu, nz = nu * ca - nz * sa, nu * sa + nz * ca; m = math.sqrt(nu * nu + nv * nv + nz * nz)
                if (x, y) not in hit or D > hit[(x, y)][0]: hit[(x, y)] = (D, part, (nu / m, nv / m, nz / m), p[0], p[1], p[2] + by + (DROP[view] if part in ('neck', 'head') else 0), l)
    return hit

# the horse's face from the front (s strap and i bit ring only when ridden)
FRONT_FACE = [".C...C.", ".CMmMC.", ".CLmLC.", ".sMbMs.", ".kCbCk.", ".cCbCc.", "..CbC..", "..CbC..", "..sss..", "..cbc..", ".iknki.", "..nnn.."]
def legpix(view, kind, side, beat, by):
    """One leg from its joints: (skin, hoof, lit joint). side +1 = the side you see in se / ne (your left in s, your right in n)."""
    j, _ = (B.FRONT if kind == 'front' else B.HIND)[beat]; ru, rv = ROOT[kind]
    pts = [screen(view, ru + x, side * rv, 23 - y - (by if k == 0 else 0))[:2] for k, (x, y) in enumerate(j)]
    if view in ('s', 'n'):                                                       # one half worked out, the other its mirror
        left = pts[0][0] < CX[view]; pts = [(CX[view] - abs(x - CX[view]) + .001, y) for x, y in pts]
    pts = [(int(math.floor(x + .5)), int(math.floor(y + .5))) for x, y in pts]
    w = [(2, 2, 1), (3, 3, 2, 1)][kind == 'hind']; skin = set()
    for i in range(len(pts) - 2): skin |= B.seg(pts[i], pts[i + 1], w[i], w[i + 1])
    f, h = pts[-2], pts[-1]; h = (h[0], max(h[1], f[1] + 1)); skin |= B.seg(f, (h[0], h[1] - 1), 1, 1); hoof = {h, (h[0] + 1, h[1])}
    kn = pts[-3]; skin |= {kn, (kn[0] + (1 if view in ('s', 'n') or kind == 'front' else -1), kn[1])}
    if view in ('s', 'n'):
        hoof = {h, (h[0] - 1, h[1])}; skin |= {(h[0] - 1, h[1] - 1)}
        if not left: m = lambda s: {(2 * CX[view] - x, y) for x, y in s}; skin, hoof, kn = m(skin), m(hoof), (2 * CX[view] - kn[0], kn[1])
    return skin - hoof, hoof, kn

def turned(view, pose, coat, tacked=False):
    if view in ('s', 'n'): return straight(view, pose, coat, tacked)
    C = COATS[coat]; by, hy = pose.get('by', 0), pose.get('hy', 0); W = WID[view]; g = [[None] * W for _ in range(HT)]; hit = cast(view, by, hy)
    def put(px, col):
        for x, y in px:
            if 0 <= x < W and 0 <= y < HT: g[y][x] = col
    pt = lambda u, v, z, h=1: tuple(int(math.floor(q + .5)) for q in screen(view, u, v, z - by - (hy + DROP[view] if h else 0))[:2])
    nf, ff, nh, fh = pose['beats']; back = view in ('n', 'ne')
    legs = {('front', 1): nf, ('front', -1): ff, ('hind', 1): nh, ('hind', -1): fh}
    if view in ('s', 'n'): first = [(k, s) for k in ('hind' if view == 's' else 'front',) for s in (1, -1)]
    else: first = [('hind', -1), ('front', -1)] if view == 'se' else [('front', -1), ('hind', -1)]
    last = [k for k in legs if k not in first]
    if view == 'se': last = [('hind', 1), ('front', 1)]
    if view == 'ne': last = [('front', 1), ('hind', 1)]
    LP = {k: legpix(view, k[0], k[1], b, by) for k, b in legs.items()}
    def leg(k, far):
        s, h, kn = LP[k]
        if far and view in ('s', 'n'):                                           # the pair behind: a pixel slimmer at the foot
            ox = min(x for x, y in h) if min(x for x, y in h) < CX[view] else max(x for x, y in h); h = {p for p in h if p[0] != ox}; s = {p for p in s if p[0] != ox}
        put(s, C['d'] if far else C['C'])
        if not far:
            rows = {}
            for x, y in s: rows.setdefault(y, []).append(x)
            for y, xs in rows.items():
                if len(xs) > 1 and y >= HT - 11: put({((max(xs) if view in ('s', 'n') and max(xs) < CX[view] else min(xs)), y)}, C['c'])
            put({kn}, C['L'])
        if C['s']: put({p for p in s if p[1] >= max(q[1] for q in h) - 6 and p[1] >= HT - 10}, C['s'])
        if C.get('a'): put(ankle(s, h), C['H'] if far else C['a'])
        put(h, C['H'])
    # tail, away from you: behind everything when it comes toward you, over the rump when it goes away
    sw, ty, lt = pose.get('tail', 0), pose.get('tipy', 0), pose.get('lift', 0)
    def tail():
        t0 = pt(-10.2, 0, 15.2, 0)
        if view == 'n':
            T = {}; n = 11 + int(round(ty * .6))
            for k in range(n):
                w = 1 if k < 2 or k > n - 4 else 3; x0 = t0[0] - (w - 1) / 2 + sw * 1.5 * (k / n) ** 2
                for q in range(w): T[(int(math.floor(x0 + q + .5)), t0[1] + k)] = k
            T = set(T)
        else:
            m = pt(-12.2 - lt * .8, 0, 12.6 + lt * .4 - ty * .3, 0); e = pt(-12.4 - lt * 1.3 - sw, 0, 7.4 + lt * 2 - ty, 0)
            T = line(t0, m, 2) | line(m, e, 2) | line(e, (e[0] + .6, e[1] + 2), 1)
        for x, y in T:                                                           # its own soft edge where it lies on the coat
            for a, b in ((1, 0), (-1, 0), (0, 1)):
                q = (x + a, y + b)
                if q not in T and 0 <= q[0] < W and 0 <= q[1] < HT and g[q[1]][q[0]] not in (None, K): put({q}, C['d'])
        dk = coat == 'grey'; put(T, '#4a4644' if dk else C['M']); lo = min(y for x, y in T)
        put({p for p in T if p[1] <= lo + (3 if view != 'n' else 1) or (p[0] - 1, p[1]) not in T and p[1] < lo + 8}, '#6e6a66' if dk else C['Mh'])
        return T
    if view == 'se': tail()
    for k in first: leg(k, True)
    # the coat, lit from above
    front = set()
    for (x, y), (D, part, n, u, v, z, l) in hit.items():
        s = n[2] + .12 * (n[0] if view == 's' else 0)
        col = C['L'] if s > .8 else C['C'] if s > -.28 else C['c']
        if part in ('neck', 'head'): col = C['L'] if s > .72 else C['C'] if s > -.45 else C['c']
        g[y][x] = col
        if part in ('neck', 'head'): front.add((x, y))
    # the edge where a nearer part passes in front of one behind it (head over chest, haunch over barrel)
    for (x, y), q in hit.items():
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            o = hit.get((x + a, y + b))
            if o and o[0] - q[0] > 3.2: put({(x, y)}, C['d'] if o[1] == 'head' else C['c']); break
    if view == 'n': put({p for p in hit if p[0] == CX['n'] and hit[p][1] in ('body', 'thigh') and hit[p][3] < -8}, C['c'])
    if view == 's':
        ch = [p for p in hit if hit[p][1] == 'body' and p[0] == 10]; put({p for p in ch if p[1] >= max(q[1] for q in ch) - 2}, C['c'])   # the crease of the chest
    if coat == 'grey': put({p for p in hit if hit[p][1] in ('body', 'thigh') and (p[0] * 7 + p[1] * 3) % 11 == 0 and hit[p][5] > 10.5 and g[p[1]][p[0]] == C['C']}, C['c'])
    # saddle blanket and girth, seen on the diagonals only (from the front and back the rider hides it: owner, Nov 30)
    if tacked and view in ('se', 'ne'):
        q = set(); x0, x1 = pt(-3.8, 3.2, 13, 0)[0], pt(3.2 if view == 'se' else 1.6, 3.2, 13, 0)[0]
        for x in range(x0, x1 + 1): y0 = pt(-3.8 + 7 * (x - x0) / (x1 - x0), 3, 15.4, 0)[1]; q |= {(x, y0 + k) for k in range(4)}
        put(q, TACK['blanket']); put({p for p in q if p[0] in (x0, x1) or (p[0], p[1] + 1) not in q}, TACK['trim'])
        put({p for p, h in hit.items() if h[1] == 'body' and p not in q and -3.8 <= h[3] <= 3 and h[5] > 15}, TACK['seat'])
        put({p for p, h in hit.items() if h[1] == 'body' and p not in q and 0 <= h[3] <= 1.2 and h[5] < 12.4}, TACK['strap'])
    for k in last: leg(k, False)
    if back: T = tail()
    # mane: hair along the crest, falling on the side you see
    mane = {p for p, h in hit.items() if h[1] == 'neck' and (h[6][2] > dict(se=.1, ne=.35, n=.2, s=9)[view]) and h[5] > 14.4}
    if view == 's': mane = set()
    if view == 'n': mane = {p for p in mane if p[0] == CX['n']}
    mf = pose.get('mf')
    if mf is not None and view != 's': mane |= {(x - 1, y) for x, y in mane if (y + mf) % 3 == 0 and (x - 1, y) not in hit and view in ('se', 'ne')}
    put(mane, C['M']); put({(x, y) for x, y in mane if ((x - 1, y) not in mane if view != 'n' else y % 3 == 0)}, C['Mh'])
    front |= mane
    tuft = set()
    if view == 's':                                                              # toward you: hair showing either side of the poll
        for sgn in (-1, 1):
            for k, (z, v) in enumerate(((20.6, 3), (19.6, 3), (18.6, 3), (17.6, 4))): p = pt(9, sgn * v, z); put({p}, C['M'] if k else C['Mh']); front.add(p); tuft.add(p)
    # the face
    hd_px = {p for p, h in hit.items() if h[1] == 'head'}
    if view == 's':                                                              # the face, head on: the same length and widths as the side head
        o = pt(11.4, 0, 24); front -= hd_px; face = set()
        pal = dict(C=C['C'], L=C['L'], c=C['c'], M=C['M'], m=C['Mh'], n=C['n'], k=K, b=C['b'] or C['L'], s=TACK['strap'] if tacked else None, i=TACK['iron'] if tacked else None)
        for k, row in enumerate(FRONT_FACE):
            for i, ch in enumerate(row):
                q = (o[0] - 3 + i, o[1] + k)
                if ch == '.' or ch == 'i' and not tacked: continue
                put({q}, pal[ch] or (C['C'] if k < 5 else C['c'])); face.add(q)
        put({(x + a, y + b) for x, y in face for a, b in ((1, 0), (-1, 0), (0, 1)) if y > o[1] + 2 and (x + a, y + b) not in face | tuft and g[y + b][x + a] is not None}, C['d'])
        front |= face; hd_px = set()
    if view == 'se':
        for p in hd_px:
            h = hit[p]
            if C['b'] and abs(h[4]) < .62 and h[6][2] > 0 and h[5] > 15.4: put({p}, C['b'])
        put({p for p in hd_px if hit[p][5] < 16.6 - (0 if view == 'se' else .1) and hit[p][3] > 14}, C['n'])
        for sgn in (1,):
            put({pt(12.9, sgn * 2, 20.1)}, K); put({pt(16.6, sgn * 1, 15.8)}, K)
        fl = {pt(12.6, 0, 22.4), pt(13.2, 0, 21.6)} | ({pt(12.4, 1, 22.6), pt(12.4, -1, 22.6)} if view == 's' else set()); put(fl, C['M']); front |= fl
    if view == 'ne': put({pt(11.8, 1.2, 19.8)}, K); put({p for p in hd_px if hit[p][5] < 16.6 and hit[p][3] > 14}, C['n'])
    ears = set()
    for sgn in (1, -1) if view != 's' else ():
        e = pt(10.8, sgn * 1.7, 23); ears |= {e, (e[0], e[1] - 1), (e[0], e[1] + 1)}
    put(ears, C['c']); put({(x, y) for x, y in ears if (x, y - 1) not in ears}, C['C']); front |= ears
    if tacked and view == 'se':
        for p in hd_px:
            t = hit[p][3] * .6 - hit[p][5] * .8                                    # along the face, from the poll to the nose
            if g[p[1]][p[0]] in (K, C['b'], C['n'], C['M']): continue
            if -5.7 < t < -4.7: put({p}, TACK['strap'])
        for sgn in (1,): b = pt(14.8, sgn * 1.9, 15.2); put({b}, TACK['iron']); front.add(b)
    out = [r[:] for r in g]
    for y in range(HT):
        for x in range(W):
            if g[y][x] is None and any(0 <= x + a < W and 0 <= y + b < HT and g[y + b][x + a] not in (None, K) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))): out[y][x] = K
    edge = {(x + a, y + b) for x, y in front for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)) if 0 <= x + a < W and 0 <= y + b < HT and out[y + b][x + a] == K}
    mask = [[out[y][x] if (x, y) in front | edge else None for x in range(W)] for y in range(HT)]
    return out, mask

# ---------- straight on, by hand (owner, Dec 24: "the north and south is bad, everything else looks good") ----------
# The model above gives a tube at this size, so these two are drawn: the camera looks down, so his back runs away up the screen
# behind him; a wide chest or wide haunches; a lifted leg folds up under him and never swings out sideways; the far pair of legs
# shows between the near ones. C coat, L lit, c shade, M m mane, b blaze, n nose, k eye / nostril, s strap, i bit ring.
S_BODY = (9, """
......LCCCCCCCL......
.....LCCCCCCCCCc.....
.....CCCCCCCCCCc.....
.....CCCCCCCCCcc.....
.....cLCCCCCCCLc.....
....LLCCCCCCCCCLc....
....LCCCCCCCCCCCc....
....CCCCCCCCCCCCc....
....CCCCCCCCCCCcc....
....CCCCCCcCCCCcc....
....cCCCCCcCCCCcc....
.....CCCCCcCCCcc.....
.....cCCCccccCCc.....""")
S_HEAD = (6, """
.......C.....C.......
.......CC...CC.......
.......CCmMmCC.......
......MLCMmMCLM......
.....MMLCCbCCLMM.....
.....MmksLbLskmM.....
......McsCbCscM......
........CCbCC........
........CCbCC........
........sssss........
.......iCnbnCi.......
........knnnk........
.........nnn.........""")
N_BODY = (9, """
.......LCCCCCc.......
.......CCCCCCC.......
......LCCCCCCCc......
.....LCCCCCCCCCc.....
.....CCCCCCCCCCc.....
.....CCCCCCCCCcc.....
.....CCCCLLCCCcc.....
....LCCLLLLLLCCCc....
....LCCLLLLLLLCCc....
....LCCLLLLLLCCCc....
....CCCCCCCCCCCcc....
....CCCCCcCcCCCcc....
....cCCCCcCcCCCcc....
.....CCCccCccCCc.....
.....cCCc...cCCc.....""")
N_HEAD = (3, """
.......C.....C.......
.......CC...CC.......
.......cCMMMCc.......
........CMmMC........
........CmMMC........
........CMMmC........
.......LCMmMCc.......
.......CCmMMCc.......
.........MMm.........
.........mM..........""")
def grid(t, dy):
    y0, s = t; return {(x, y0 + dy + k): ch for k, r in enumerate(s.strip('\n').split('\n')) for x, ch in enumerate(r) if ch != '.'}
ANKLE = 2                                                                        # how tall a white ankle is
def ankle(s, h):
    """The band of leg just above the hoof, on a planted, bent or lifted leg alike: what touches the hoof, or the next pixel up."""
    return {p for p in s if any(abs(p[0] - q[0]) <= 1 and abs(p[1] - q[1]) <= ANKLE - (p[0] != q[0]) for q in h)}
def leg_ns(view, kind, sgn, beat, by, near):
    """One leg from straight on: (skin, hoof, lit knee, top row). It only shortens and lifts; planted it is one straight column."""
    j, _ = (B.FRONT if kind == 'front' else B.HIND)[beat]; hx, hy = j[-1]; lift = max(0, 23 - hy)
    fwd = int(round(hx * .3)) * (1 if view == 's' else -1); base = 29 if near else 27
    y1 = min(30, base - int(round(lift * 1.1)) + (max(-1, min(1, fwd)) if lift < 2 else 0) + (beat == 'stand' or beat == 1) * 1) if near else base - (lift > 1); y0 = 21 + by if near else 20 + by
    X = lambda *q: [10 + sgn * a for a in q]                                    # columns out from the middle line
    skin = set(); knee = 25 - (1 if lift > 1 else 0) if near else 24
    for y in range(y0, y1 - 1):
        for x in (X(2, 3, 4) if y < knee - 1 else X(3, 4)) if near else X(1): skin.add((x, y))
    hoof = {(x, y) for x in (X(3, 4) if near else X(0, 1)) for y in ((y1 - 1, y1) if near else (y1,))} if lift < 2 else {(x, y1 - 1) for x in (X(3, 4) if near else X(0, 1))} | {(x, y1) for x in (X(3, 4) if near else X(0, 1))}
    return skin - hoof, hoof, (X(3)[0], knee), lift
def straight(view, pose, coat, tacked=False):
    C = COATS[coat]; by, hy = pose.get('by', 0), pose.get('hy', 0); W = 21; g = [[None] * W for _ in range(HT)]
    def put(px, col):
        for x, y in px:
            if 0 <= x < W and 0 <= y < HT: g[y][x] = col
    nf, ff, nh, fh = pose['beats']; L = {('front', 1): nf, ('front', -1): ff, ('hind', 1): nh, ('hind', -1): fh}
    dk = coat == 'grey'; pal = dict(C=C['C'], L=C['L'], c=C['c'], M=C['M'], m=C['Mh'], n=C['n'], k=K, b=C['b'] or C['L'], s=TACK['strap'] if tacked else C['C'], i=TACK['iron'] if tacked else None)
    kindn = 'front' if view == 's' else 'hind'; kindf = 'hind' if view == 's' else 'front'
    if view == 's':                                                              # a swishing tail shows past his flank
        sw = pose.get('tail', 0)
        if sw: put({(10 + (6 if sw > 0 else -6), y + by) for y in range(13, 19)} | {(10 + (7 if sw > 0 else -7), y + by) for y in range(16, 21)}, C['M'] if not dk else '#4a4644')
    for s in (1, -1):
        sk, hf, _, _ = leg_ns(view, kindf, s, L[(kindf, s)], by, False); put(sk, C['d'] if coat == 'black' else C['s'] or C['d']); put(hf, C['d'] if coat == 'black' else C['H'])
    body = grid(S_BODY if view == 's' else N_BODY, by)
    for p, ch in body.items(): put({p}, pal[ch])
    if dk: put({p for p, ch in body.items() if ch == 'C' and (p[0] * 7 + (p[1] - by) * 3) % 11 == 0}, C['c'])
    for s in (1, -1):
        sk, hf, kn, lift = leg_ns(view, kindn, s, L[(kindn, s)], by, True); put(sk, C['C'])
        put({p for p in sk if p[0] == max(q[0] for q in sk if q[1] == p[1])}, C['c'])   # lit from the left
        if C['s']: put({p for p in sk if p[1] >= 25}, C['s'])
        if C.get('a') and lift < 2: put(ankle(sk, hf), C['a'])
        put({kn} & sk, C['L']); put(hf, C['H'])
        if view == 's' and lift < 2: put({p for p in hf if p[1] == max(q[1] for q in hf)}, '#5a5450' if dk else '#8a857c' if coat == 'black' else '#4a3c30')     # the toe catches the light: he steps toward you, never out to the side (owner, Dec 24: "like a duck")
        if lift > 1: put({p for p in sk if p[1] >= max(q[1] for q in sk) - 1}, C['s'] or C['c'])                          # folded under: in shade
    if view == 'n':                                                              # the tail: off the top of the rump, full in the middle, over the hocks
        sw, ty, lt = pose.get('tail', 0), pose.get('tipy', 0), pose.get('lift', 0); T = {}; n = 12
        for k in range(n):
            w = 1 if k == 0 or k == n - 1 else 2 if k == 1 or k == n - 2 else 3; x0 = 10 - (w - 1) / 2 + (sw * 2.2 + (ty * .7)) * (k / n) ** 1.7
            for q in range(w): T[(int(math.floor(x0 + q + .5)), 17 + by + k)] = (k, q, w)
        put({(x + a, y) for x, y in T for a in (1, -1) if (x + a, y) not in T and 0 <= x + a < W and g[y][x + a] is not None}, C['c'])
        for p, (k, q, w) in T.items(): put({p}, ('#6e6a66' if dk else C['Mh']) if q == 1 and k < n - 3 or k == 0 else '#4a4644' if dk else C['M'])
    hd_ = grid(S_HEAD if view == 's' else N_HEAD, by + hy); hd_ = {p: ch for p, ch in hd_.items() if pal[ch] is not None}
    put({(x + a, y + b) for x, y in hd_ for a, b in ((1, 0), (-1, 0), (0, 1)) if (x + a, y + b) not in hd_ and view == 's' and 0 <= y + b < HT and g[y + b][x + a] is not None}, '#7c7870' if dk else C['d'])
    for p, ch in hd_.items(): put({p}, ('#6e6a66' if ch == 'm' else '#4a4644') if dk and ch in 'Mm' and view == 'n' else pal[ch])
    out = [r[:] for r in g]
    for y in range(HT):
        for x in range(W):
            if g[y][x] is None and any(0 <= x + a < W and 0 <= y + b < HT and g[y + b][x + a] not in (None, K) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))): out[y][x] = K
    front = set(hd_); edge = {(x + a, y + b) for x, y in front for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)) if 0 <= x + a < W and 0 <= y + b < HT and out[y + b][x + a] == K}
    return out, [[out[y][x] if (x, y) in front | edge else None for x in range(W)] for y in range(HT)]

def rows(g):
    """Drop empty rows off the top: the game stands every frame on its bottom row."""
    return g
def main():
    hd.RIDER_ON = True; sets = {}
    for c in COATS:
        F = {'stand': [side(STILL, c)], 'alert': [side(dict(STILL, up=1, ear=e), c) for e in (0, 1)], 'swish': [side(dict(STILL, tail=s), c) for s in (0, 1, 2, 1, 0, -1, 0)],
             'graze': [side(dict(STILL, graze=1, tail=t), c) for t in (0, 0, 1, 0)], 'walk': [side(walk_pose(i), c) for i in range(8)],
             'toss': [side(dict(STILL, toss=t), c, grow=hd.TOSS_UP) for t in hd.TOSS]}
        for v in DIRS: F[v + '_stand'] = [turned(v, STILL, c)[0]]; F[v + '_walk'] = [turned(v, walk_pose(i), c)[0] for i in range(8)]
        sets[c] = F
    for coat in COATS:                                                           # every colour can be ridden (owner, Dec 24)
      R = {'stand': [side(STILL, coat, hd.ridden_tack)], 'trot': [side(B.trot_pose(i), coat, hd.ridden_tack) for i in range(6)]}
      for v in DIRS:
        S, T = turned(v, STILL, coat, True), [turned(v, B.trot_pose(i), coat, True) for i in range(6)]
        R[v + '_stand'] = [S[0]]; R[v + '_trot'] = [t[0] for t in T]
        if v in ('s', 'se'): R[v + '_front_stand'] = [S[1]]; R[v + '_front_trot'] = [t[1] for t in T]
      sets['ridden' if coat == 'chestnut' else 'ridden_' + coat] = R
    R = sets['ridden']
    ok = json.load(open(os.path.join(HERE, 'frames.json')))['b']                    # the approved side view, pixel for pixel
    assert R['stand'] == ok['stand'] and R['trot'] == ok['trot'] and sets['chestnut']['stand'] == ok['bare_stand'], 'the side view drifted from approved take B'
    CH = 'abcdefghijlmnopqrstuvwxyzABCDEFGHIJLMNOPQRSTUVWXYZ0123456789'; key = {K: 'k'}
    for s in sets.values():
        for fr in s.values():
            for g in fr:
                for r in g:
                    for v in r:
                        if v and v not in key: key[v] = CH[len(key) - 1]
    js = ["// HR1, the riding and paddock horse redrawn (live since Dec 24). Made by tools/horse2/build.py; don't edit by hand. Facing right,", '// hooves on the bottom row. s_ toward you, n_ away, se_ / ne_ the diagonals (mirrored for the left); *_front_: what passes in front of a rider.', "'use strict';",
          'const HORSE2_PAL=' + json.dumps({v: k for k, v in key.items()}, separators=(',', ':')) + ';', 'const HORSES2={']
    for s, F in sets.items():
        js.append('  %s:{' % s)
        for k, fr in F.items(): js.append('    %s:%s,' % (k, json.dumps([[''.join(key[v] if v else '.' for v in r) for r in g] for g in fr], separators=(',', ':'))))
        js.append('  },')
    p = os.path.join(HERE, '..', '..', 'js', 'data', 'horses2.js'); open(p, 'w').write('\n'.join(js + ['};']) + '\n'); print(os.path.getsize(p), 'bytes', len(key), 'colours')
if __name__ == '__main__': main()
