"""Horse art pass, draft 1 (mounts lane, owner Nov 28: the paddock horses feel like placeholders, make them match).
Builds the horse from shapes on a small pixel grid (barrel, chest, rump, arched neck, long head, mane, tail) and works out
each leg's knee or hock for every frame, so the walk is a real four-beat walk. Then: fill colours, light from above
(top edge lighter, belly darker), far legs darker, and a 1-pixel black outline like the 15 x 18 characters.
python3 tools/horse_draft.py -> grids in /tmp/horse/grids.json and review clips in /tmp/horse/*.gif
References (owner rule, Nov 19/25): "pixel horse", "video game horse", real horse photos: long tapered head, arched neck
with a mane, deep barrel, thin legs (front knees bend forward, hind hocks point back), dark hooves, flowing tail; tack =
small saddle behind the withers on a blanket, girth strap, bridle with a bit and reins to the rider's hands."""
import json, math, os, sys
from PIL import Image

W, H = 35, 26          # grid, horse facing right; ground (hoof row) at y=25, a free row round the edge for the outline
GROUND = 23            # in shape coordinates; everything is drawn one row lower (DY) so the ears get their outline
DY = 1

def ellipse(cx, cy, rx, ry):
    out = set()
    for y in range(int(cy - ry) - 1, int(cy + ry) + 2):
        for x in range(int(cx - rx) - 1, int(cx + rx) + 2):
            if ((x + .5 - cx) / rx) ** 2 + ((y + .5 - cy) / ry) ** 2 <= 1: out.add((x, y))
    return out

def poly(pts):
    """Filled polygon (pixel centres inside)."""
    out = set(); xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    for y in range(int(min(ys)) - 1, int(max(ys)) + 2):
        for x in range(int(min(xs)) - 1, int(max(xs)) + 2):
            px, py = x + .5, y + .5; c = False; j = len(pts) - 1
            for i in range(len(pts)):
                xi, yi = pts[i]; xj, yj = pts[j]
                if (yi > py) != (yj > py) and px < (xj - xi) * (py - yi) / (yj - yi) + xi: c = not c
                j = i
            if c: out.add((x, y))
    return out

def line(a, b, w=1):
    out = set(); n = int(max(abs(b[0] - a[0]), abs(b[1] - a[1])) * 2) + 1
    for i in range(n + 1):
        t = i / n; x = a[0] + (b[0] - a[0]) * t; y = a[1] + (b[1] - a[1]) * t
        for dx in range(w): out.add((int(math.floor(x)) + dx, int(math.floor(y))))
    return out

def ik(root, hoof, a, b, forward):
    """Joint between root and hoof for segment lengths a, b; forward=True puts the joint toward the head (front knee)."""
    dx, dy = hoof[0] - root[0], hoof[1] - root[1]; d = math.hypot(dx, dy)
    if d >= a + b - 0.01: t = a / (a + b); return (root[0] + dx * t, root[1] + dy * t)
    ang = math.atan2(dy, dx); c = (a * a + d * d - b * b) / (2 * a * d); off = math.acos(max(-1, min(1, c)))
    s = -1 if forward else 1   # facing right: joint toward +x is "forward"
    return (root[0] + a * math.cos(ang + s * off), root[1] + a * math.sin(ang + s * off))

# Leg roots and lengths (upper to the knee/hock, lower to the fetlock; the hoof adds one row)
FRONT = dict(x=21.5, y=14.5, a=4.2, b=4.4, fwd=True)   # natural pass (owner, Nov 28): legs a touch shorter
HIND = dict(x=8.5, y=14.0, a=4.6, b=4.4, fwd=False)

def leg_hoof(L, phase, stride=2.6, lift=2.2, st=0.62):
    """Hoof spot for a gait phase 0..1 (stance slides back on the ground, swing comes forward lifted). Walk: long stance;
    trot: short stance, longer stride, higher lift."""
    if phase < st:
        t = phase / st; return (L['x'] + stride - 2 * stride * t, GROUND - 1)
    t = (phase - st) / (1 - st); return (L['x'] - stride + 2 * stride * t, GROUND - 1 - math.sin(t * math.pi) * lift)

def body(pose):
    """Pixel sets by part for one pose: dict part -> set. pose: neck ('up' / 'graze' / 'alert'), tail swish, ear flick."""
    P = {}
    barrel = ellipse(15, 12.2, 7.6, 3.9)
    chest = ellipse(20.6, 11.8, 3.4, 3.8)
    rump = ellipse(8.4, 11.2, 4.1, 3.8)
    back = poly([(5.0, 9.6), (7.6, 7.6), (10.5, 7.8), (14.0, 8.6), (17.0, 8.2), (19.4, 7.4), (22.4, 9.0), (22.4, 13.0), (5.0, 13.0)])  # one smooth topline: rump, a soft dip under the saddle, withers
    P['body'] = barrel | chest | rump | back
    neck_dn = pose.get('neck') == 'graze'
    if not neck_dn:
        hy = -1 if pose.get('neck') == 'alert' else 0
        P['ady'] = hy
        P['neck'] = poly([(17.4, 8.6), (20.0, 5.4), (22.8, 2.8 + hy), (25.4, 1.8 + hy), (27.0, 4.6 + hy), (25.6, 8.0), (24.6, 12.8), (20.5, 13.0)])
        P['head'] = poly([(24.4, 1.6 + hy), (26.6, 1.0 + hy), (28.4, 3.0 + hy), (32.0, 7.2 + hy), (32.0, 9.0 + hy), (30.2, 9.8 + hy), (27.2, 7.8 + hy), (25.4, 6.4 + hy)])
        ear = (25 if not pose.get('ear') else 24, -1 + hy)
        P['ear'] = {ear, (ear[0], ear[1] + 1), (ear[0] + 1, ear[1] + 1)}
        P['forelock'] = {(26, 1 + hy), (27, 2 + hy)}
        P['eye'] = {(27, 3 + hy)}
        P['nostril'] = {(31, 8 + hy)}
        P['muzzle'] = {(30, 9 + hy), (31, 9 + hy), (32, 8 + hy), (31, 8 + hy)}
        P['jaw'] = {(26, 6 + hy), (27, 7 + hy)}
        P['crest'] = range(18, 26)
    else:
        P['neck'] = poly([(17.4, 8.6), (21.4, 8.0), (25.0, 12.0), (27.0, 15.8), (25.2, 17.8), (23.2, 14.6), (20.5, 13.2)])
        P['head'] = poly([(24.6, 15.4), (27.0, 14.4), (29.0, 17.6), (30.0, 21.6), (29.2, 22.8), (27.2, 22.8), (26.2, 20.0), (25.0, 18.0)])
        P['ear'] = {(25, 14), (24, 14), (24, 13)}
        P['forelock'] = {(26, 15)}
        P['eye'] = {(27, 17)}
        P['nostril'] = {(29, 21)}
        P['muzzle'] = {(28, 22), (29, 22), (30, 21)}
        P['jaw'] = {(26, 19)}
        P['crest'] = range(18, 28)
    sw = pose.get('tail', 0); lt = pose.get('lift', 0); tp = pose.get('tip', 0); ty = pose.get('tipy', 0)   # ty: the tail's lag behind the body bob (owner: bounce with the body)
    # tail: the dock comes off the rump, the hair falls in a curve; lift carries it out (trot), the tip trails behind (follow-through)
    mid = (2.8 - sw - lt * 0.8, 12.0 - lt * 1.4 + ty * 0.5); low = (2.4 - sw * 1.6 - lt * 1.6 + tp, 17.0 - lt * 2.2 + ty * 1.6)
    P['tail'] = line((4.6, 8.6), mid, 2) | line(mid, low, 2) | line(low, (low[0] + 0.6 + tp, low[1] + 2.4 - lt * 0.4), 1)
    # legs: near pair (front + hind on our side) and far pair (darker, one pixel behind)
    legs = {'near': set(), 'far': set(), 'hoof': set(), 'hooffar': set()}
    for L, ph_near, ph_far in ((FRONT, pose['ph'][0], pose['ph'][1]), (HIND, pose['ph'][2], pose['ph'][3])):
        for side, ph in (('near', ph_near), ('far', ph_far)):
            root = (L['x'] + (0 if side == 'near' else 1.0), L['y'] + pose.get('by', 0))
            hoof = leg_hoof(dict(L, x=root[0]), ph, **pose.get('gait', {})) if ph is not None else (root[0] + (0.4 if L is FRONT else -0.6), GROUND - 1)
            j = ik(root, hoof, L['a'], L['b'], L['fwd'])
            legs[side] |= line(root, j, 2) | line((root[0] - 0.5, root[1] - 1), root, 3) | line(j, hoof, 1)   # owner notes: no knobbly joint bump
            hx, hy = int(math.floor(hoof[0])), int(math.floor(hoof[1])) + 1
            legs['hoof' if side == 'near' else 'hooffar'] |= {(hx, hy), (hx + 1, hy)}
    if pose.get('toss'): toss(P, pose['toss'])
    by, hy = pose.get('by', 0), pose.get('hy', 0)
    def sh(px, d): return {(x, y + d) for (x, y) in px} if d else px
    for k in ('body', 'tail'): P[k] = sh(P[k], by)
    for k in ('neck', 'head', 'ear', 'forelock', 'eye', 'nostril', 'muzzle', 'jaw'): P[k] = sh(P[k], by + hy)
    P['crest_dy'] = by + hy; P['hdy'] = by + hy
    P['mf'] = pose.get('mf')     # mane flow frame (None = still)
    P.update(legs)
    return P

# The snort and head toss (card HS1, owner Dec 14): built on the alert pose (head already up one row), the head swings
# up and back round the poll like a hinge (the nose comes up, the ears go back over the neck), the nostril flares and a
# little puff of breath blows out of it, then the head comes back down. Model sheet: the head is the SAME polygon and the
# same feature pixels as the stand/alert head, only turned and moved (never redrawn bigger or smaller); the neck's top
# edge follows the head so the two stay joined. References ("pixel horse idle", "video game horse snort", real horses):
# a snort goes with a raised head and flared nostrils; a head shake is a turn round the poll, not a straight lift.
TOSS_PIVOT = (26.0, 1.0)        # the poll, just behind the ear, in shape coordinates of the alert pose
def toss(P, t):
    """t = (angle in degrees, nose up is negative; dx; dy; puff stage 0-3). Turns and moves the head and its features."""
    ang, dx, dy, puff = t; a = math.radians(ang); ca, sa = math.cos(a), math.sin(a); cx, cy = TOSS_PIVOT
    hy = P.get('ady', 0)
    def tf(x, y): X, Y = x - cx, y - cy; return (cx + X * ca - Y * sa + dx, cy + X * sa + Y * ca + dy)
    def tpx(px): return {tuple(int(math.floor(v)) for v in tf(x + .5, y + .5)) for (x, y) in px}
    P['head'] = poly([tf(x, y) for (x, y) in [(24.4, 1.6 + hy), (26.6, 1.0 + hy), (28.4, 3.0 + hy), (32.0, 7.2 + hy), (32.0, 9.0 + hy), (30.2, 9.8 + hy), (27.2, 7.8 + hy), (25.4, 6.4 + hy)]])
    P['neck'] = poly([(17.4, 8.6), (20.0, 5.4), tf(22.8, 2.8 + hy), tf(25.4, 1.8 + hy), tf(27.0, 4.6 + hy), tf(26.2, 7.4 + hy), (25.6, 8.0), (24.6, 12.8), (20.5, 13.0)])
    for k in ('ear', 'forelock', 'eye', 'muzzle', 'jaw'): P[k] = tpx(P[k])
    P['head'] |= P['muzzle'] | P['jaw']
    n = tpx(P['nostril']); P['nostril'] = n
    if puff: n2 = tpx({(31, 7 + hy)}); P['flare'] = n2 - n   # flared: the nostril opens a pixel wider
    P['tf'] = tf
    # the breath: pale wisps just in front of and below the nostril, blowing forward and thinning out
    nx, ny = max(n)
    P['puff'] = [(nx + x, ny + y, e) for (x, y, e) in {1: [(2, 1, 0), (3, 1, 1)],
                 2: [(2, 1, 0), (3, 1, 0), (3, 2, 0), (2, 2, 1), (4, 1, 1), (4, 2, 1)],
                 3: [(2, 1, 1), (3, 2, 0), (3, 1, 1), (3, 3, 1)]}.get(puff, [])]
PUFF = ('#eef2f4', '#b4bcc4')
SHOW_PUFF = False   # owner Dec 14: no breath puff on the toss     # breath: bright core, thin edge

COATS = {   # C base, L light, c shade, d deep shade, M mane/tail, Mh mane light, H hoof, n muzzle, b blaze, s socks (lower leg)
    'chestnut': dict(C='#8c4a24', L='#b06a38', c='#6a3418', d='#4a220e', M='#c8a868', Mh='#e4cc90', H='#2a2018', n='#5a3428', b='#e8e0d0', s=None),
    'bay':      dict(C='#7a4a2a', L='#9c6640', c='#5a341c', d='#3c2210', M='#16121a', Mh='#2c2630', H='#16121a', n='#3a2a24', b=None, s='#1c171f'),
    'grey':     dict(C='#b8b4ac', L='#dcd8d0', c='#8e8a84', d='#6a6662', M='#6a6660', Mh='#8a8680', H='#3a3634', n='#6a625e', b=None, s=None),
    # owner, Dec 24: "a black horse ... with gray or off white accents"; Dec 26: "make the black horses legs black. Ankles can be white (smaller white portion)" = `a`, the band just above the hoof, and a grey hoof under it): a blue-black coat (never as dark as the outline), pale mane, tail and blaze
    'black':    dict(C='#2c2a35', L='#474553', c='#211f29', d='#1a1821', M='#b4afa4', Mh='#dcd7cb', H='#6e6a72', n='#4a444c', b='#dcd7cb', s=None, a='#c2bdb1'),
}

def pose_graze(P): return max(y for x, y in P['head']) > 15

def paint(P, coat, tack=None):
    """Colour every part, shade by light from above, add the outline. Returns a grid of hex colours (None = empty)."""
    C = COATS[coat]; g = [[None] * W for _ in range(H)]
    def put(px, col):
        for x, y in px:
            y += DY
            if 0 <= x < W and 0 <= y < H: g[y][x] = col
    put(P['far'], C['d']); put(P['hooffar'], C['H'])
    if C['s']: put({p for p in P['far'] if p[1] >= GROUND - 6}, C['s'])
    put(P['tail'], C['M']); put({p for p in P['tail'] if p[1] < 12}, C['Mh'])
    put(P['body'], C['C']); put(P['neck'], C['C']); put(P['head'], C['C'])
    # light from above: the top pixel of each column of body / neck / head lighter, the belly two rows darker
    solid = P['body'] | P['neck'] | P['head']
    o = DY - 1   # these rows were tuned at DY=1 (the shine sits a row up into the top edge); taller frames keep the same look
    for x in range(W):
        col = sorted(y for (X, y) in solid if X == x)
        if col:
            g[col[0] + o][x] = C['L']
            if len(col) > 2 and (x, col[0] + 1) in solid and x < 24: g[col[0] + 1 + o][x] = C['L'] if x % 3 else C['C']
        bel = sorted(y for (X, y) in P['body'] if X == x)
        if bel and bel[-1] >= 13:
            g[bel[-1] + o][x] = C['c']
            if bel[-1] - 1 >= 14: g[bel[-1] - 1 + o][x] = C['c']
    put({p for p in P['body'] if p[0] <= 5 and p[1] >= 12}, C['c'])     # back of the thigh in shadow
    put(P['near'], C['C']); put({p for p in P['near'] if p[1] >= GROUND - 4}, C['c'])
    if C['s']: put({p for p in P['near'] if p[1] >= GROUND - 6}, C['s'])
    put(P['hoof'], C['H'])
    mane = set()
    for x in P['crest']:
        col = sorted(y for (X, y) in P['neck'] if X == x)
        if col: mane |= {(x, y) for y in col[:3]} if len(col) > 4 else {(x, y) for y in col[:2]}   # thick and solid: no coat showing through (owner)
    if P.get('mf') is not None:   # flowing mane: a few strands stand off the crest and the wave travels back toward the withers
        mane |= {(x - 1, y - 1) for (x, y) in mane if (x + P['mf']) % 3 == 0 and (x - 1, y - 1) not in P['neck'] and y == min(yy for (xx, yy) in mane if xx == x)}
    put(P['ear'], C['c']); put(mane, C['M']); put({(x, y - 1) for (x, y) in mane if x % 2 and (x, y - 1) not in P['neck']}, C['Mh']); put(P['forelock'], C['M'])
    if C['b']:   # a blaze: one stripe from the forehead down the front of the face to the nose
        bl = line((27, 1.6), (31.2, 7.2)) if not pose_graze(P) else line((27.2, 15.6), (28.8, 20.6))
        dy = P.get('hdy', 0) + P.get('ady', 0)
        if P.get('tf'): bl = line(P['tf'](27, 1.6 + P['ady']), P['tf'](31.2, 7.2 + P['ady'])); dy = P.get('hdy', 0)   # turned with a tossed head
        put({(x, y + dy) for (x, y) in bl if (x, y + dy) in P['head']}, C['b'])   # moves with the head so the nose stays white (owner)
    put(P['jaw'], C['c']); put(P['muzzle'], C['n']); put(P['nostril'], '#0b0a0f'); put(P.get('flare', ()), '#0b0a0f'); put(P['eye'], '#0b0a0f')
    if coat == 'grey':   # a few dapples on the barrel and rump
        put({(x, y) for (x, y) in P['body'] if (x * 7 + y * 3) % 11 == 0 and 10 <= y <= 13}, C['c'])
    if tack: tack(g, P)
    # outline
    out = [r[:] for r in g]
    for y in range(H):
        for x in range(W):
            if g[y][x] is None:
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    X, Y = x + dx, y + dy
                    if 0 <= X < W and 0 <= Y < H and g[Y][X] not in (None, '#0b0a0f'):
                        out[y][x] = '#0b0a0f'; break
    # Breath puff removed (owner, Dec 14 19:55: "looks like they're throwing up out of their nose"); head toss kept.
    for x, y, e in (P.get('puff', ()) if SHOW_PUFF else ()):
        y += DY
        if 0 <= x < W and 0 <= y < H and out[y][x] is None: out[y][x] = PUFF[e]
    return out

# Riding tack: saddle on the back behind the withers, blanket under it, girth round the barrel, stirrup, bridle and reins.
TACK = dict(seat='#4a2c16', seatL='#7a5030', blanket='#4a2a6a', trim='#c9a227', strap='#2e1c10', iron='#a8a29a')
def saddle(g, P):
    T = TACK
    def s(x, y, c):
        y += DY
        if 0 <= x < W and 0 <= y < H: g[y][x] = c
    top = {x: min(y for (X, y) in P['body'] if X == x) for x in range(9, 20)}
    for x in range(11, 18):              # blanket: three rows down from the back, gold edge along the bottom and ends
        for k in range(0, 3): s(x, top[x] + k, T['blanket'])
        s(x, top[x] + 3, T['trim'])
    for k in range(0, 4): s(11, top[11] + k, T['trim']); s(17, top[17] + k, T['trim'])
    for x in range(12, 17): s(x, top[x] - 1, T['seat']); s(x, top[x], T['seatL'] if x == 13 else T['seat'])   # the seat on top of the back
    s(12, top[12] - 2, T['seat']); s(11, top[11] - 2, T['seat']); s(11, top[11] - 1, T['seat'])            # cantle rises at the back
    s(16, top[16] - 2, T['seatL']); s(17, top[17] - 1, T['seat'])                                          # pommel at the front
    for y in range(top[15] + 4, 15): s(15, y, T['strap'])                                                  # girth under the barrel
    if not RIDER_ON:
        for y in range(top[14] + 4, 14): s(14, y, T['strap'])                                              # stirrup hanging empty
        s(13, 14, T['iron']); s(14, 14, T['iron']); s(15, 14, T['iron'])
def bridle(g, P):
    """Headstall behind the ear, a browband, the noseband round the muzzle and the bit at the corner of the mouth."""
    T = TACK
    hd = P['head']; xs = sorted({x for x, y in hd})
    def s(x, y, c):
        y += DY
        if 0 <= x < W and 0 <= y < H and g[y][x] is not None: g[y][x] = c
    if pose_graze(P): return   # reins slack and bridle hidden in the grass pose (draft)
    x0 = xs[0] + 1
    for (x, y) in hd:
        if x == x0 + 1: s(x, y, T['strap'])                          # headstall down the cheek
    noseX = xs[-1] - 2
    for (x, y) in hd:
        if x == noseX: s(x, y, T['strap'])                           # noseband
    lo = max(y for (x, y) in hd if x == noseX - 1); s(noseX - 1, lo, T['iron'])   # the bit
RIDER_ON = False
def ridden_tack(g, P):
    saddle(g, P); bridle(g, P)

def to_img(grid, S=1, bg=None):
    im = Image.new('RGBA', (W, H), bg or (0, 0, 0, 0))
    for y in range(H):
        for x in range(W):
            if grid[y][x]: im.putpixel((x, y), tuple(int(grid[y][x][i:i + 2], 16) for i in (1, 3, 5)) + (255,))
    return im.resize((W * S, H * S), Image.NEAREST) if S > 1 else im

def walk_phases(n=8):
    """Four-beat walk: near hind, near front, far hind, far front, a quarter apart."""
    return [((i / n + .25) % 1, (i / n + .75) % 1, (i / n) % 1, (i / n + .5) % 1) for i in range(n)]
STAND = (None, None, None, None)
# Whole-body motion (owner, Nov 28: tail and mane should move; animate the full body, it's big enough). References:
# hips and chest bob as the legs pass; the head is another bouncing ball, a frame behind the body (follow-through);
# in a trot hips and shoulders rise and fall together, faster; the tail waves and its set follows the hips.
WALK_BY = [0, 1, 1, 0, 0, 1, 1, 0]          # body dips twice a cycle as each pair of legs passes
WALK_HY = [1, 0, 0, 0, 1, 0, 0, 0]          # the head nods as each front foot lands, after the body (overlap)
def walk_pose(i):
    t = i / 8
    return dict(ph=walk_phases(8)[i], by=WALK_BY[i], hy=WALK_HY[(i + 7) % 8] if False else WALK_HY[i],
                tipy=WALK_BY[(i + 7) % 8] - WALK_BY[i] + (WALK_BY[(i + 7) % 8] * 0.6), mf=i)   # the tail rides the body bob a frame late
TROT_BY = [0, -1, 0, 0, -1, 0]               # up in the moment of suspension, down as the diagonal pair lands
def trot_pose(i):
    t = i / 6
    return dict(ph=(t, (t + .5) % 1, (t + .5) % 1, t), gait=dict(stride=3.2, lift=3.0, st=0.45), by=TROT_BY[i], hy=-TROT_BY[(i + 5) % 6] if TROT_BY[(i + 5) % 6] else 0,
                lift=1, tipy=1.6 * (TROT_BY[(i + 5) % 6] - TROT_BY[i]) - 0.6 * TROT_BY[i], mf=i * 2)   # tail flips up as the body drops, settles as it lifts

def frames(coat, tack=None):
    F = {}
    F['stand'] = [paint(body(dict(ph=STAND)), coat, tack)]
    F['walk'] = [paint(body(walk_pose(i)), coat, tack) for i in range(8)]
    F['trot'] = [paint(body(trot_pose(i)), coat, tack) for i in range(6)]
    F['swish'] = [paint(body(dict(ph=STAND, tail=s)), coat, tack) for s in (0, 1, 2, 1, 0, -1, 0)]
    F['graze'] = [paint(body(dict(ph=STAND, neck='graze', tail=t)), coat, tack) for t in (0, 0, 1, 0)]
    F['alert'] = [paint(body(dict(ph=STAND, neck='alert', ear=e)), coat, tack) for e in (0, 1)]
    F['toss'] = toss_frames(coat, tack)
    return F

# The toss frames are two rows taller than the others (28, hooves still on the bottom row) so the lifted ears keep
# their outline; the game draws every frame from its bottom row, so nothing else moves.
TOSS_UP = 2
TOSS = [(-6, -1, -0.8, 0),      # 1 the head starts up and back, nostril about to flare (anticipation)
        (-18, -2.4, -1.4, 1),   # 2 tossed up and back: the snort, a first puff
        (-20, -2.6, -1.6, 2),   # 3 held at the top, the breath blows out
        (-8, -1, -0.6, 3)]      # 4 coming back down, the last of the breath drifting away
def toss_frames(coat, tack=None):
    global H, DY
    H0, D0 = H, DY; H, DY = H0 + TOSS_UP, D0 + TOSS_UP
    try: return [paint(body(dict(ph=STAND, neck='alert', ear=1 if t[3] else 0, toss=t)), coat, tack) for t in TOSS]
    finally: H, DY = H0, D0

# ---------- the rider ----------
LEG_FIX = {'shadowknight': 3, 'monk': 3, 'bard': 2, 'necro': 2, 'ranger': 3, 'warrior': 3}   # owner notes, Nov 28: these read a row too long
ROBED = {'necro'}                                                   # the Necromancer's robe drapes over his thigh
def cls_of(path): return os.path.basename(path)[6:-4]
def runs_n(runs, feet):
    n = 0
    while feet - n >= 0 and runs[feet - n] >= 2: n += 1
    return n
UP = 10   # rows of headroom above the horse grid for the rider
def rider_frame(horse, rider_png, bob=0):
    """Seat a real 15 x 18 character (picture from the game) in the saddle: upper body to the waist, one leg astride
    down the horse's side (thigh forward, shin down, boot in the stirrup, in the character's own trouser and boot colours),
    reins from the hand to the bit. Returns an RGBA image W x (H + UP)."""
    im = Image.new('RGBA', (W, H + UP), (0, 0, 0, 0)); im.paste(to_img(horse), (0, UP))
    R = Image.open(rider_png).convert('RGBA')
    def px(x, y): return R.getpixel((x, y))
    def solid(c): return c[3] and sum(c[:3]) > 45
    # colours: trousers from the hips (row 13), boots from the feet (row 16)
    def pick(*rows):   # the most common colour in these rows (outline and skin left out), so a shaded pixel can't win
        from collections import Counter
        n = Counter(px(x, r) for r in rows for x in range(15) if solid(px(x, r)) and px(x, r)[:3] not in ((217, 167, 124), (240, 201, 154)))
        return n.most_common(1)[0][0] if n else (60, 50, 44, 255)
    # Measure this character's own legs (owner, Nov 28: shorter characters get shorter legs and higher stirrups):
    # feet = lowest filled row; legs = rows at the bottom where the two legs stand apart; the body above that is seated.
    def fill(c): return c[3] and sum(c[:3]) > 45
    runs = []
    for y in range(18):
        r = []; cur = None
        for x in range(15):
            f = fill(px(x, y))
            if f and cur is None: cur = x
            if not f and cur is not None: r.append(cur); cur = None
        if cur is not None: r.append(cur)
        runs.append(len(r))
    feet = max(y for y in range(18) if runs[y]); n = 0
    while feet - n >= 0 and runs[feet - n] >= 2: n += 1
    n = LEG_FIX.get(cls_of(rider_png), n)   # owner notes, Nov 28: a few legs read too long
    crotch = feet - max(n, runs_n(runs, feet))  # the body still ends where the drawn legs start
    trou, boot, hem = pick(*range(crotch + 1, feet)) if feet - crotch > 1 else pick(crotch + 1), pick(feet), pick(crotch, crotch - 1)
    robe = n <= 2 or cls_of(rider_png) in ROBED
    K = (11, 10, 15, 255)
    seat_y = UP + 8 + DY + bob        # the top of the horse's back under the seat (bob = body bob + the rider's lag)
    rx0 = 15 - 7                      # rider's middle column over the seat
    crop = R.crop((0, 0, 15, crotch))  # everything above the legs sits in the saddle
    im.alpha_composite(crop, (rx0, seat_y - crotch + 1))
    # the leg on our side, as long as the character's own legs: thigh forward, then straight down, boot, stirrup under it
    pts = {}
    for i in range(1, n + 1):   # thigh: one step forward, then the shin hangs straight down (owner: no zig-zag)
        xa, xb = (15, 16) if i == 1 else (16, 17)
        col = hem if (i == 1 and robe) else trou   # a robe drapes over the thigh
        pts[(xa, seat_y + i)] = col; pts[(xb, seat_y + i)] = col
    bx = 15 if n == 1 else 16
    for x in (bx, bx + 1, bx + 2): pts[(x, seat_y + n + 1)] = boot
    for (x, y) in list(pts):          # outline round the leg
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            q = (x + dx, y + dy)
            if q not in pts and q[1] > seat_y: im.putpixel(q, K)
    for (x, y), c in pts.items(): im.putpixel((x, y), c)
    for x in (bx, bx + 1): im.putpixel((x, seat_y + n + 2), (90, 86, 82, 255))   # a thin dark stirrup bar under the boot (a bright one read as a hoof)
    # reins: from the hand (front of the body, waist height) in a soft curve to the bit
    hand = (rx0 + 11, seat_y - 3 - max(0, crotch - 12))
    bit = None
    for y in range(H):
        for x in range(W - 1, 0, -1):
            if horse[y][x] == TACK['iron'] and y < 14: bit = (x, y + UP)
    if bit:
        for i in range(1, 12):
            t = i / 12; x = round(hand[0] + (bit[0] - hand[0]) * t); y = round(hand[1] + (bit[1] - hand[1]) * t + math.sin(t * math.pi) * 1.5)
            if im.getpixel((x, y))[3] == 0 or True: im.putpixel((x, y), (30, 18, 10, 255))
        im.putpixel(hand, (217, 167, 124, 255))
    return im

def clip(frames, durs, path, S=6, bg=(85, 112, 74, 255), shadow=True):
    out = []
    for f in frames:
        c = Image.new('RGBA', (f.width + 8, f.height + 3), bg)
        if shadow:
            sh = Image.new('RGBA', (20, 2), (0, 0, 0, 70)); c.alpha_composite(sh, (f.width // 2 - 8, f.height - 1))
        c.alpha_composite(f, (4, 1))
        out.append(c.resize((c.width * S, c.height * S), Image.NEAREST).convert('RGB').quantize(colors=255, dither=Image.Dither.NONE))
    out[0].save(path, save_all=True, append_images=out[1:], duration=durs, loop=0, disposal=1)

def old_horse(state, coat):
    """Today's horse (js/world.js HORSE, 24 x 18) as an image, for the side-by-side."""
    src = open(os.path.join(os.path.dirname(__file__), '..', 'js', 'world.js')).read()
    G = json.loads(src[src.index('const HORSE=') + 12:src.index(';', src.index('const HORSE='))])[state]
    pal = [{'C':'#8a4a26','c':'#663218','L':'#a8643a','M':'#3a1e10','H':'#2a2018','k':'#0b0a0f'},{'C':'#6a4228','c':'#4a2c1a','L':'#86583a','M':'#141018','H':'#141018','k':'#0b0a0f'},
           {'C':'#b8b4ac','c':'#8e8a84','L':'#d8d4cc','M':'#5a5650','H':'#3a3634','k':'#0b0a0f'}][coat]
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    for y, row in enumerate(G):
        for x, ch in enumerate(row):
            if ch != '.': im.putpixel((x + 5, y + H - len(G)), tuple(int(pal[ch][k:k + 2], 16) for k in (1, 3, 5)) + (255,))
    return im

if __name__ == '__main__':
    os.makedirs('/tmp/horse', exist_ok=True)
    out = {c: frames(c) for c in COATS}
    RIDER_ON = False; out['saddled'] = frames('chestnut', ridden_tack)
    RIDER_ON = True; out['ridden'] = frames('chestnut', ridden_tack)
    json.dump(out, open('/tmp/horse/grids.json', 'w'))
    D = '/tmp/horse/clips'; os.makedirs(D, exist_ok=True)
    WALK, TROT = 110, 70   # owner, Nov 28: a faster trot
    for c in COATS:   # one loop per horse: stand and look, swish, walk a cycle twice, graze
        F = out[c]; fr, du = [], []
        for g in F['alert']: fr.append(to_img(g)); du.append(500)
        for g in F['swish']: fr.append(to_img(g)); du.append(90)
        for g in F['walk'] * 3: fr.append(to_img(g)); du.append(WALK)
        for g in F['trot'] * 4: fr.append(to_img(g)); du.append(TROT)
        for g in F['graze']: fr.append(to_img(g)); du.append(450)
        clip(fr, du, '%s/horse-%s.gif' % (D, c))
    # old vs new, walking: today's two-frame walk beside the new eight-frame walk
    fr = []
    for i in range(16):
        o = old_horse('walk' if i % 4 < 2 else 'stand', 0); n = to_img(out['chestnut']['walk'][i % 8])
        c2 = Image.new('RGBA', (W * 2 + 6, H), (0, 0, 0, 0)); c2.alpha_composite(o, (0, 0)); c2.alpha_composite(n, (W + 6, 0)); fr.append(c2)
    clip(fr, [WALK] * 16, D + '/old-vs-new.gif', shadow=False)
    # saddled, standing: tack on its own
    fr = [to_img(g) for g in out['saddled']['alert'] + out['saddled']['swish']]
    clip(fr, [500, 500] + [90] * 7, D + '/saddled.gif')
    # ridden walks for a few classes
    for cls in ['druid', 'warrior', 'paladin', 'shadowknight', 'rogue', 'necro', 'ranger', 'cleric', 'enchanter', 'wizard', 'magician', 'shaman', 'monk', 'bard']:
        # the rider rides the body bob a frame late (follow-through): down when the horse lands, up as it pushes off
        fr = [rider_frame(g, '/tmp/horse/rider-%s.png' % cls, bob=TROT_BY[(i + 5) % 6]) for i, g in enumerate(out['ridden']['trot'])] * 5
        stand = [rider_frame(out['ridden']['stand'][0], '/tmp/horse/rider-%s.png' % cls)]
        clip(stand + fr, [700] + [TROT] * len(fr), '%s/ridden-%s.gif' % (D, cls))
    print('ok')
