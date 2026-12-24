"""HR1, the horse love pass: DRAFTS of the riding horse from the side (Art 2, Dec 23). Nothing here is in the game.
The owner saw janky bowed legs and a stray lump on the body (the lump: two pixels of rump standing a row above the back).
Two takes, both 35 x 26 like today, same seat row and columns, six trot pictures with the body up on 1 and 4 (so the game's
rider, reins and 70 ms steps fit unchanged):
  a  today's horse corrected: head, neck, mane, tail and tack as they are; one clean back, a belly line that tucks up at
     the flank, and new legs.
  b  a fresh, finer build: smaller tapered head, arched neck, shallower barrel, a row more leg.
LEGS (both): each leg is hand-set joints, not worked-out bends. Front: elbow, knee, fetlock, hoof; the leg is one straight
column when it carries weight and the knee only folds forward in the air. Hind: stifle (forward), hock (points back, the
one real corner), fetlock, hoof; the cannon under the hock hangs upright standing.
TROT (real gait): diagonal pairs, near front + far hind, then far front + near hind, half a cycle apart, a moment with
every hoof off the ground between them. Per leg: 0 lands reaching, 1 under the body, 2 pushes off behind, 3 folds,
4 swings through with the joint high, 5 reaches.
References (searched Dec 23: horse sprite side views, animating four-legged animals, trot phases): technique only.
python3 tools/horse2/draw.py [preview.png] -> tools/horse2/frames.json {a|b: {stand, trot, bare_stand, bare_trot}} (hex or null)"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import horse_draft as hd
from horse_draft import W, H, poly, line, COATS, GROUND
K = '#0b0a0f'; DY = 1

def seg(a, b, wa, wb):
    """A tapering piece of leg from a to b: across the rows when it's steep, across the columns when it's flat."""
    out = set(); dx, dy = b[0] - a[0], b[1] - a[1]; n = max(1, int(max(abs(dx), abs(dy)) * 2 + .5))
    for i in range(n + 1):
        t = i / n; x, y = a[0] + dx * t, a[1] + dy * t; w = int(round(wa + (wb - wa) * t))
        if abs(dy) >= abs(dx) * 0.8: out |= {(int(x // 1) + k - (w - 1) // 2, int(y // 1)) for k in range(w)}
        else: out |= {(int(x // 1), int(y // 1) + k - (w - 1) // 2) for k in range(w)}
    return out

def leg(j, w, up=0, flat=None):
    """j = joints top to bottom, the last one the hoof. Returns (skin pixels, joint pixels, hoof pixels)."""
    pts = [(j[0][0], j[0][1] + up)] + [(x, y) for x, y in j[1:]]
    skin = set()
    for i in range(len(pts) - 2): skin |= seg(pts[i], pts[i + 1], w[i], w[i + 1])
    f, h = pts[-2], pts[-1]
    skin |= seg(f, (h[0], h[1] - 1), w[-1], w[-1])
    hx, hy = int(h[0] // 1), int(h[1] // 1)
    hoof = {(hx, hy), (hx + 1, hy)} | ({(hx + 2, hy)} if flat else set())
    kn = pts[-3]; back = len(j) == 5; kx, ky = int(kn[0] // 1), int(kn[1] // 1)
    if w[-1] == 1: skin |= {(kx, ky), (kx + (-1 if back else 1), ky)}              # b: a two-pixel knee / hock on a one-pixel cannon
    elif back and up == 0: skin |= {(kx - 1, ky)}                                  # a: the point of the hock
    return skin - hoof, hoof, (kx + (0 if back else 1), ky)

# Joints per beat of the trot, x from the leg's own root column, y in rows (GROUND = 23 = the hoof row on the ground).
FRONT = {'stand': ([(0, 14), (0, 18), (0, 21), (0, 23)], 1),
         0: ([(0, 14), (2, 17), (4, 21), (5, 23)], 1), 1: ([(0, 14), (0, 18), (0, 21), (0, 23)], 1),
         2: ([(0, 14), (-1, 18), (-3, 21), (-4, 22)], 0), 3: ([(0, 14), (1, 18), (-2, 20), (-4, 20)], 0),
         4: ([(0, 14), (3, 16), (2, 19), (0, 21)], 0), 5: ([(0, 14), (3, 16), (5, 19), (6, 21)], 0)}
HIND = {'stand': ([(1, 13), (2, 15), (-1, 18), (-1, 21), (-1, 23)], 1),
        0: ([(1, 13), (2, 15), (1, 18), (3, 21), (4, 23)], 1), 1: ([(1, 13), (1, 15), (-1, 18), (0, 21), (0, 23)], 1),
        2: ([(1, 13), (0, 15), (-3, 18), (-4, 20), (-5, 22)], 0), 3: ([(1, 13), (1, 15), (-2, 17), (-3, 20), (-5, 21)], 0),
        4: ([(1, 13), (2, 15), (0, 17), (0, 20), (-1, 21)], 0), 5: ([(1, 13), (3, 15), (2, 17), (4, 20), (5, 21)], 0)}
FW, HW = (3, 2, 2), (5, 4, 2, 2)

def legs(take, beats, by):
    """beats: (near front, far front, near hind, far hind)."""
    fx, hx = (21, 7) if take == 'a' else (21, 7)
    st = beats[0] == 'stand'; o = {}; fw = lambda w: w[:-1] + (1,) if take == 'b' else w   # b: one-pixel cannons
    for name, tab, w, x, b in (('nf', FRONT, FW, fx, beats[0]), ('ff', FRONT, (2, 2, 2), fx + ((-1 if take == 'a' else -2) if st else 1), beats[1]),
                               ('nh', HIND, HW, hx, beats[2]), ('fh', HIND, (4, 3, 2, 2), hx + ((1 if take == 'a' else 2) if st else 1), beats[3])):
        j, flat = tab[b]; o[name] = leg([(x + a, y) for a, y in j], fw(w), by, flat and take == 'a')
    return o

def span(top, bot): return {(x, y) for x in top for y in range(top[x], bot[x] + 1)}
def cols(s, x0=4):  # rows per column, from x0
    return {x0 + i: v for i, v in enumerate(s)}
#          x: 4  5  6  7  8  9 10 11 12 13 14 15 16 17 18 19 20 21 22 23 24
A_TOP = cols([10, 8, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 8, 8, 8, 8, 9])
A_BOT = cols([12,14,15,15,15,15,14,14,14,14,14,15,15,15,15,15,15,15,15,14,12])
B_TOP = cols([11, 9, 8, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 8, 8, 8, 8, 9])
B_BOT = cols([12,13,14,14,14,13,12,12,12,13,13,14,14,14,14,14,14,14,14,13,11])

def parts(take, pose):
    P = hd.body(dict(pose, ph=(None,) * 4)); by, hy = pose.get('by', 0), pose.get('hy', 0)
    top, bot = (A_TOP, A_BOT) if take == 'a' else (B_TOP, B_BOT)
    P['body'] = {(x, y + by) for x, y in span(top, bot)}
    if take == 'b':
        d = by + hy; sh = lambda px: {(x, y + d) for x, y in px}
        P['neck'] = sh(poly([(17.0, 8.0), (19.0, 6.6), (21.0, 4.0), (23.0, 1.9), (25.6, 1.6), (26.4, 4.4), (25.0, 7.2), (24.6, 12.0), (20.5, 12.6)]))
        P['head'] = sh(poly([(24.2, 1.6), (26.6, 1.0), (28.2, 2.8), (31.0, 6.4), (31.6, 8.2), (30.2, 9.2), (28.4, 7.8), (26.6, 6.6), (25.0, 5.0)]))
        P['ear'] = sh({(25, -1), (25, 0), (26, 0)}); P['forelock'] = sh({(26, 1), (27, 2)}); P['eye'] = sh({(27, 3)})
        P['nostril'] = sh({(30, 7)}); P['muzzle'] = sh({(30, 8), (31, 8), (29, 8), (30, 7), (31, 7)}); P['jaw'] = sh({(26, 6), (26, 5)})
        lt = pose.get('lift', 0); ty = pose.get('tipy', 0)       # the tail: off the croup in a small arch, thick in the middle, a thin end
        m = (2.4 - lt * 1.0, 10.8 - lt * .6 + ty * .4); e = (2.2 - lt * 1.6, 16.0 - lt * 2.6 + ty * 1.4)
        P['tail'] = {(x, y + by) for x, y in line((4.4, 8.4), m, 2) | line(m, e, 2) | line(e, (e[0] + .8, e[1] + 3), 1)}
    P['legs'] = legs(take, pose['beats'], by)
    return P

def paint(P, take, coat='chestnut', tack=None):
    C = COATS[coat]; g = [[None] * W for _ in range(H)]
    def put(px, col):
        for x, y in px:
            if 0 <= x < W and 0 <= y + DY < H: g[y + DY][x] = col
    hd.GROUND = GROUND
    for n in ('fh', 'ff'):
        s, h, _ = P['legs'][n]; put(s, C['d']); put(h, C['H'])
    put(P['tail'], C['M']); put({p for p in P['tail'] if p[1] < 12}, C['Mh'])
    if take == 'b': put({(x, y) for x, y in P['tail'] if (x + 1, y) not in P['tail'] and y >= 12}, '#a88850')
    for k in ('body', 'neck', 'head'): put(P[k], C['C'])
    solid = P['body'] | P['neck'] | P['head']
    for x in range(W):                                                           # light from above, one clean band
        c = sorted(y for X, y in solid if X == x)
        if c: put({(x, c[0])}, C['L'])
        if c and x < 19: put({(x, c[0] + 1)}, C['L'] if 5 <= x <= 9 else C['C'])
        b = sorted(y for X, y in P['body'] if X == x)
        if b and 9 <= x <= 21: put({(x, b[-1]), (x, b[-1] - 1)} if 10 <= x <= 20 else {(x, b[-1])}, C['c'])
    put({p for p in P['body'] if p[0] <= 4}, C['c'])
    by = P.get('by2', 0)
    put({(10, 11 + by), (10, 12 + by), (9, 13 + by)}, C['c'])                    # the crease in front of the thigh
    put({(20, 9 + by), (19, 10 + by), (19, 11 + by), (20, 12 + by)}, C['c'])     # the back of the shoulder
    for n in ('nh', 'nf'):
        s, h, kn = P['legs'][n]; put(s, C['C'])
        rows = {}
        for x, y in s: rows.setdefault(y, []).append(x)
        for y, xs in rows.items():                                               # each leg: lit in front, shaded behind
            if y >= 15 and len(xs) > 1: put({(min(xs), y)}, C['c'])
        put({kn} & s, C['L']); put(h, C['H'])                                     # the knee / hock catches the light
    mane = set()
    for x in P['crest']:
        c = sorted(y for X, y in P['neck'] if X == x)
        if c: mane |= {(x, y) for y in c[:(3 if len(c) > 4 else 2)]}
    if P.get('mf') is not None:
        t = {x: min(y for X, y in mane if X == x) for x, _ in mane}
        mane |= {(x - 1, y - 1) for x, y in t.items() if (x + P['mf']) % 3 == 0 and x < 23 and (x - 1, y - 1) not in P['neck']}
    put(P['ear'], C['c']); put(mane, C['M']); put({(x, y - 1) for x, y in mane if x % 2 and (x, y - 1) not in P['neck']}, C['Mh']); put(P['forelock'], C['M'])
    d = P['hdy']
    bl = line((27, 1.6), (31.2, 7.2)) if take == 'a' else line((27, 1.8), (30.4, 6.4))
    put({(x, y + d) for x, y in bl if (x, y + d) in P['head']}, C['b'])
    put(P['jaw'], C['c']); put(P['muzzle'], C['n']); put(P['nostril'], K); put(P['eye'], K)
    if tack: tack(g, P)
    out = [r[:] for r in g]
    for y in range(H):
        for x in range(W):
            if g[y][x] is None and any(0 <= x + a < W and 0 <= y + b < H and g[y + b][x + a] not in (None, K) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))): out[y][x] = K
    return out

BY = hd.TROT_BY
def trot_pose(i):
    q = hd.trot_pose(i); a, b = (i + 1) % 6, (i + 4) % 6                          # near front + far hind on beat a, the others half a cycle on
    q['beats'] = (a, b, b, a); return q
def frames(take, tack=None):
    def one(pose): P = parts(take, pose); P['by2'] = pose.get('by', 0); return paint(P, take, tack=tack)
    return {'stand': [one(dict(beats=('stand',) * 4))], 'trot': [one(trot_pose(i)) for i in range(6)]}
def main():
    out = {}
    for t in 'ab':
        hd.RIDER_ON = True; r = frames(t, hd.ridden_tack); b = frames(t)
        out[t] = {**r, 'bare_stand': b['stand'], 'bare_trot': b['trot']}
    json.dump(out, open(os.path.join(HERE, 'frames.json'), 'w'), separators=(',', ':')); return out
if __name__ == '__main__':
    o = main()
    if len(sys.argv) > 1:
        from PIL import Image
        im = Image.new('RGB', (7 * 37, 4 * 28), (85, 112, 74))
        for r, (t, p) in enumerate((t, p) for t in 'ab' for p in ('', 'bare_')):
            for c, g in enumerate(o[t][p + 'stand'] + o[t][p + 'trot']): f = hd.to_img(g); im.paste(f, (c * 37 + 1, r * 28 + 1), f)
        im.resize((im.width * 6, im.height * 6), 0).save(sys.argv[1])
