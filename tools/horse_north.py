"""Draft: the horse seen from BEHIND (north view, walking away from the camera), to sit beside the side view in
tools/horse_draft.py. 21 x 26 grid, hooves on the bottom row (the black outline on row 25), centred on column 10.
Camera above and behind (3/4 top-down): a big round rump with the tail down the middle, the two hind legs (hocks toward
us) with the front legs peeking out between them a row higher, the barrel a touch wider than the rump at the belly,
the back going away from us and the neck, mane and ear tips small beyond it. Same coats, tack colours, outline and light
from above as the side horse.
python3 tools/horse_north.py -> /tmp/h2/north/ (GIF clips at true speed, a still sheet, grids.json)
Rider: there is no back-view picture of the characters, so rider_frame() makes one from the 15 x 18 front picture
(mirrored, face -> back of the head in the hair / hood / hat colour, front details dropped) and seats it in the saddle,
legs down both sides of the barrel."""
import json, math, os, sys
from collections import Counter
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import horse_draft as hd

W, H = 21, 26
UP = 10                    # headroom above the grid for the rider (same as the side view)
K = '#0b0a0f'
COATS, TACK = hd.COATS, hd.TACK
GREY_TAIL, GREY_TAIL_LIT = '#4a4644', '#6e6a66'   # grey coat only: darker than the coat so the tail stands out
GROUND = 24                # hind hoof row (outline under it on row 25); the front hooves stand a row higher (further away)

def mirror(px): return {(20 - x, y) for (x, y) in px}
def shift(px, dy): return {(x, y + dy) for (x, y) in px} if dy else set(px)

def lift_of(ph, st, top):
    """How high a hoof is off the ground at this point of its stride (0 on the ground): 1, top, 1 for a walk swing."""
    if ph is None or ph < st: return 0
    t = (ph - st) / (1 - st)
    return int(round(math.sin(min(1, t + 0.17) * math.pi) * top))

def body(pose):
    """Shapes for one frame, as pixel sets, before colour."""
    by = pose.get('by', 0); hy = pose.get('hy', 0)
    rl, rr = pose.get('hip', (0, 0))                 # haunch rise (negative = up) left / right
    P = {}
    # neck and head beyond the back: a narrow neck going away and up, the mane down its crest, the poll and two ear tips
    neck = hd.poly([(8.4, 7.5), (9.0, 2.0), (12.0, 2.0), (12.6, 7.5)])
    P['neck'] = shift(neck, by + hy)
    P['ears'] = shift({(8, 1), (8, 2), (12, 1), (12, 2)}, by + hy)
    P['mane'] = shift({(11, 3), (11, 4), (11, 5), (12, 6)}, by + hy)
    # the back from above, narrow at the withers and widening toward the rump; the barrel bulges out past the thighs
    back = hd.poly([(8.2, 6.0), (12.8, 6.0), (16.2, 9.6), (4.8, 9.6)])
    belly = hd.ellipse(10.5, 12.6, 7.3, 4.4)
    P['barrel'] = shift({p for p in back | belly if p[1] >= 5}, by)
    # the rump: two round haunches meeting at the top, thighs parting below the tail and tapering to the hocks
    def haunch(r):
        e = hd.ellipse(7.8, 11.6, 3.1, 3.9)
        thigh = hd.poly([(4.9, 11.5), (10.2, 11.8), (7.6, 15.2), (6.6, 17.4), (4.2, 17.4), (4.4, 14.4)])
        return shift(e | thigh, r)
    hl = haunch(0); hr = mirror(haunch(0))
    mid = hd.poly([(8.0, 8.6), (13.0, 8.6), (12.0, 12.6), (9.0, 12.6)])
    P['hl'] = shift(hl, by + rl); P['hr'] = shift(hr, by + rr)
    P['rump'] = P['hl'] | P['hr'] | shift(mid, by + min(rl, rr))
    # legs: (lift) for left front, right front, left hind, right hind
    lf, rf, lh, rh = pose['lift']
    P['legs'] = {}
    for side, l in (('l', lh), ('r', rh)):            # hind: gaskin out of the haunch, the hock (pointing at us), cannon, hoof
        r = rl if side == 'l' else rr
        hock = 18 + by + (r if r < 0 else 0) - (1 if l else 0)
        hoof = GROUND - l
        gas = {(x, y) for y in range(16 + by + r, hock) for x in (4, 5)}
        cannon = {(x, y) for y in range(hock, hoof) for x in (4, 5)}
        hoofpx = {(4, hoof), (5, hoof)} if not l else {(4, hoof), (5, hoof), (4, hoof - 1), (5, hoof - 1)}
        pts = dict(gas=gas, hock={(4, hock), (5, hock)}, cannon=cannon - {(4, hock), (5, hock)}, hoof=hoofpx,
                   heel={(4, hoof - 1), (5, hoof - 1)} if l else set())
        if side == 'r': pts = {k: mirror(v) for k, v in pts.items()}
        P['legs']['h' + side] = pts
    for side, l in (('l', lf), ('r', rf)):            # front: thin dark legs just inside the hind ones, a row higher
        hoof = GROUND - 1 - l
        top = 15 + by
        cannon = {(7, y) for y in range(top, hoof)}       # one pixel wide, so the gap between the hind legs stays open
        hoofpx = {(7, hoof)}
        pts = dict(cannon=cannon, hoof=hoofpx, sole={(7, hoof - 1)} if l else set())
        if side == 'r': pts = {k: mirror(v) for k, v in pts.items()}
        P['legs']['f' + side] = pts
    # tail: the dock at the top of the rump, hair falling down the middle, the tip swaying (sway) and bouncing (tipy)
    sw = pose.get('tail', 0); ty = pose.get('tipy', 0)
    top = 9 + by + min(rl, rr)
    tail = set()
    for y in range(top, 18 + int(round(ty))):          # ends just below the thighs: it hangs into the top of the leg gap
        t = (y - top) / max(1, 17 - top)
        x0 = 9.5 + sw * t * t * 1.6                    # the bottom swings most
        w = 1 if y < top + 2 else 3 if y < top + 7 else 2          # a thin dock, the hair fanning out, then narrowing
        if y >= 16 + int(round(ty)): w = 2 if y < 17 + int(round(ty)) else 1
        xs = [int(math.floor(x0 + (3 - w) * 0.5)) + k for k in range(w)]
        tail |= {(x, y) for x in xs}
    P['tail'] = tail
    P['tail_top'] = top
    P['by'] = by
    return P

def paint(P, coat, tack=None):
    C = COATS[coat]
    g = [[None] * W for _ in range(H)]
    def put(px, col):
        for (x, y) in px:
            if 0 <= x < W and 0 <= y < H: g[y][x] = col
    def ring(px, col, skip=()):
        """A contour round a part, drawn over the parts behind it (not over empty ground: the outer outline does that).
        col may be a function of the contour pixel (a soft shade where two parts flow into each other)."""
        for (x, y) in px:
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                q = (x + dx, y + dy)
                if q not in px and q not in skip and 0 <= q[0] < W and 0 <= q[1] < H and g[q[1]][q[0]] is not None:
                    g[q[1]][q[0]] = col(q) if callable(col) else col
    sock = C['s']
    # 1. neck, mane and ears (furthest away)
    put(P['neck'], C['c'])
    top = {}
    for (x, y) in P['neck']: top[x] = min(top.get(x, 99), y)
    put({(x, y) for (x, y) in P['neck'] if y == top[x]}, C['C'])
    put(P['ears'], C['c']); put({p for p in P['ears'] if p[1] == min(q[1] for q in P['ears'])}, C['d'])
    put(P['mane'], C['M']); put({p for p in P['mane'] if p[1] <= min(q[1] for q in P['mane'])}, C['Mh'])
    # 2. front legs: darker (far side of the body), dark hooves; a lifted one shows its sole
    for k in ('fl', 'fr'):
        L = P['legs'][k]
        put(L['cannon'], C['d'])
        if sock: put({p for p in L['cannon'] if p[1] >= 19}, sock)
        put(L['hoof'], C['H']); put(L['sole'], C['H'])
    ring(P['legs']['fl']['cannon'] | P['legs']['fl']['hoof'], K); ring(P['legs']['fr']['cannon'] | P['legs']['fr']['hoof'], K)
    # 3. barrel / back: lit along the top (spine), shade low on the sides, belly darkest
    B = P['barrel']
    ring(B, K, skip=P['neck'])
    put(B, C['C'])
    cols = {}
    for (x, y) in B: cols.setdefault(x, []).append(y)
    for x, ys in cols.items():
        ys.sort(); put({(x, ys[0])}, C['L'] if abs(x - 10) <= 5 else C['c'])
        if abs(x - 10) <= 2: put({(x, ys[0] + 1)}, C['L'])
        put({(x, y) for y in ys if y >= 12}, C['c'])
        put({(x, y) for y in ys if y >= 15}, C['d'])
    put({(10, y) for (x, y) in B if x == 10 and y <= min(cols[10]) + 3}, C['L'])
    if tack: tack(g, P, 'blanket')
    # 4. hind legs (the upper leg is the haunch's own colour; outlined against the front legs and barrel)
    rump = P['rump']
    for k in ('hl', 'hr'):
        L = P['legs'][k]
        allp = L['gas'] | L['hock'] | L['cannon'] | L['hoof'] | L['heel']
        ring(allp, K, skip=rump)
        put(L['gas'], C['c']); put(L['hock'], C['C']); put(L['cannon'], C['C'])
        put({p for p in L['cannon'] if p[1] >= max(q[1] for q in L['cannon'] | L['hock']) - 1}, C['c'])
        if sock: put({p for p in L['cannon'] | L['hock'] if p[1] >= 19 + P['by'] - 1} | L['hock'], sock)
        inner = {p for p in L['cannon'] | L['hock'] if abs(p[0] - 10) == 5}
        put(inner, C['c'] if not sock else sock)
        put({p for p in L['hock'] if abs(p[0] - 10) == 6}, C['L'] if not sock else C['Mh'] if coat == 'bay' else C['L'])   # point of the hock catches the light
        put(L['hoof'], C['H'])
        if L['heel']: put(L['heel'], C['n'] if not sock else '#2c2630')   # a lifted hind hoof turns its heel and sole to us
    # 5. rump: two haunches, light top edge, faint centre line, shaded underneath and toward the legs
    rtop = min(y for (x, y) in rump)
    legs_h = set().union(*(v for k in ('hl', 'hr') for v in P['legs'][k].values()))
    ring(rump, lambda q: C['c'] if q[1] <= rtop + 1 else K, skip=legs_h)   # the croup flows into the back; the haunches stand out below
    put(rump, C['C'])
    rc = {}
    for (x, y) in rump: rc.setdefault(x, []).append(y)
    for x, ys in rc.items():
        ys.sort()
        put({(x, ys[0])}, C['L'] if abs(x - 10) <= 5 else C['c'])
        if 6 <= x <= 8 or 12 <= x <= 14: put({(x, ys[0] + 1)}, C['L'])       # each haunch's round top catches the light
        put({(x, y) for y in ys if y >= ys[-1] - 1}, C['c'])                 # under the thighs
        if x in (4, 5, 15, 16): put({(x, y) for y in ys if y >= ys[0] + 3}, C['c'])  # the outer curve turns away from the light
    put({(10, y) for y in rc.get(10, []) if y > min(rc[10])}, C['c'])        # the line between the haunches
    if coat == 'grey':
        # dapples, but none on the strip either side of the tail (its black edge would melt into them), and that strip
        # kept the plain light coat, so the tail always has clean light grey round its outline (owner, Nov 30)
        T0 = P['tail']
        def near_tail(x, y): return any(abs(x - tx) <= 3 and ty == y for (tx, ty) in T0)
        put({(x, y) for (x, y) in rump if (x * 5 + y * 3) % 9 == 0 and 10 <= y <= 15 and abs(x - 10) >= 2
             and not near_tail(x, y)}, C['c'])
        put({(x, y) for (x, y) in rump if near_tail(x, y) and g[y][x] == C['c'] and y < max(rc[x]) - 1}, C['C'])
    if tack: tack(g, P, 'cantle')
    # 6. tail down the middle, over the rump
    T = P['tail']
    ring(T, lambda q: K if q[1] > 15 or coat != 'chestnut' else C['d'])   # soft on the rump, black below it
    tt = P['tail_top']
    lit = {(x, y) for (x, y) in T if y <= tt + 2 or (x == min(xx for (xx, yy) in T if yy == y) and y < tt + 8)}
    if coat == 'grey':
        # the grey's mane colour is too close to its coat: a darker tail (still lit down one side) reads as its own shape
        put(T, GREY_TAIL); put(lit, GREY_TAIL_LIT)
    else:
        put(T, C['M']); put(lit, C['Mh'])
    # outer outline
    out = [r[:] for r in g]
    for y in range(H):
        for x in range(W):
            if g[y][x] is None:
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    X, Y = x + dx, y + dy
                    if 0 <= X < W and 0 <= Y < H and g[Y][X] not in (None, K):
                        out[y][x] = K; break
    return out

def ridden_tack(g, P, stage):
    """Saddle blanket showing on both sides of the back (purple, gold trim), and the cantle at the back of the seat."""
    T = TACK
    def s(x, y, c):
        if 0 <= x < W and 0 <= y < H: g[y][x] = c
    by = P['by']
    if stage == 'blanket':
        for x in range(8, 13): s(x, 5 + by, T['seat']); s(x, 6 + by, T['seat'])   # the seat on the back
    else:
        y0 = min(y for (x, y) in P['rump'] if x == 10) - 2
        for y in range(y0 + 1, y0 + 6):          # the saddle pad's flaps hanging down both sides, past the croup
            for x in range(3, 7):
                if (x == 6 and y > y0 + 2) or (x == 3 and y == y0 + 1): continue
                for X in (x, 20 - x):
                    s(X, y, T['trim'] if (y == y0 + 5 or x == 3 or (x == 6 and y == y0 + 2)) else T['blanket'])
        for x in range(8, 13): s(x, y0 + 1, T['seat'])
        for x in range(9, 12): s(x, y0, T['seatL'])          # the cantle: the back of the saddle, nearest us
        s(8, y0, K); s(12, y0, K)

def walk_pose(i):
    ph = hd.walk_phases(8)[i]                           # (front near, front far, hind near, hind far); near = the horse's left
    lf, rf, lh, rh = (lift_of(p, 0.62, 2) for p in ph)
    def rock(j):
        p = hd.walk_phases(8)[j % 8]
        a, b = lift_of(p[2], 0.62, 2), lift_of(p[3], 0.62, 2)
        return (1 if a else 0) - (1 if b else 0)           # +1: the left hind is up, so the right haunch (pushing) rises
    r = rock(i)
    return dict(lift=(lf, rf, lh, rh), by=hd.WALK_BY[i], hy=hd.WALK_HY[i], hip=(-1 if r < 0 else 0, -1 if r > 0 else 0),
                tail=rock(i - 1), tipy=0.6 * (hd.WALK_BY[(i + 7) % 8] - hd.WALK_BY[i]))

def trot_pose(i):
    t = i / 6
    ph = (t, (t + .5) % 1, (t + .5) % 1, t)
    lf, rf, lh, rh = (lift_of(p, 0.45, 3) for p in ph)
    r = (1 if lh else 0) - (1 if rh else 0)
    return dict(lift=(lf, rf, lh, rh), by=hd.TROT_BY[i], hy=-hd.TROT_BY[(i + 5) % 6] if hd.TROT_BY[(i + 5) % 6] else 0,
                hip=(-1 if r < 0 else 0, -1 if r > 0 else 0), tail=0,
                tipy=1.6 * (hd.TROT_BY[(i + 5) % 6] - hd.TROT_BY[i]) - 0.6 * hd.TROT_BY[i])

def frames(coat, tack=None):
    if tack == 'ridden': tack = ridden_tack
    return {'stand': [paint(body(dict(lift=(0, 0, 0, 0))), coat, tack)],
            'walk': [paint(body(walk_pose(i)), coat, tack) for i in range(8)],
            'trot': [paint(body(trot_pose(i)), coat, tack) for i in range(6)]}

def to_img(grid, S=1, bg=None):
    w, h = len(grid[0]), len(grid)
    im = Image.new('RGBA', (w, h), bg or (0, 0, 0, 0))
    for y in range(h):
        for x in range(w):
            if grid[y][x]: im.putpixel((x, y), tuple(int(grid[y][x][i:i + 2], 16) for i in (1, 3, 5)) + (255,))
    return im.resize((w * S, h * S), Image.NEAREST) if S > 1 else im

# ---------- the rider, from behind ----------
SKIN = {(217, 167, 124), (240, 201, 154)}
EYE = (26, 24, 32)
KK = (11, 10, 15)
def hexc(s): return tuple(int(s[i:i + 2], 16) for i in (1, 3, 5))
FACE_EXTRA = {'wizard': ['#d6d0be'], 'rogue': ['#a32a34'], 'necro': ['#b08ae0', '#221e1b']}   # beard, mask, hood shadow
FRONT_ONLY = {'wizard': ['#d6d0be'], 'rogue': ['#a32a34'], 'necro': ['#e4dccb'], 'paladin': ['#c9a227']}  # beard, mask, clasp, emblem
HAIR = {'wizard': '#b4ae9e', 'paladin': '#9a9eac'}      # grey hair under the hat; the back of the steel helm
def cls_of(path): return os.path.basename(path)[6:-4]
def ride_leg(cls):
    src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'js', 'data', 'horses.js')).read()
    i = src.index('const RIDE_LEG=') + 15
    return json.loads(src[i:src.index(';', i)]).get(cls, [2, 2])

def rider_back(png):
    """15 x 18 back view made from the front picture: mirrored (the staff swaps hands), the face filled with the back of
    the head (hair, hood or hat colour), front details (beard, mask, emblem, clasp) covered with the clothing round them."""
    cls = cls_of(png)
    R = Image.open(png).convert('RGBA').transpose(Image.FLIP_LEFT_RIGHT)
    px = {(x, y): R.getpixel((x, y)) for x in range(15) for y in range(18)}
    op = lambda p: p in px and px[p][3] > 0
    extra = {hexc(c) for c in FACE_EXTRA.get(cls, [])}
    seeds = {p for p in px if p[1] <= 8 and op(p) and (px[p][:3] in SKIN or px[p][:3] == EYE or px[p][:3] in extra)
             and px[p][:3] != (240, 201, 154)}
    seeds = {p for p in seeds if p[1] <= 8}
    if not seeds: return R
    x0, x1 = min(p[0] for p in seeds), max(p[0] for p in seeds)
    y0, y1 = min(p[1] for p in seeds), max(p[1] for p in seeds)
    face = set(seeds)
    for y in range(y0, y1 + 1):          # the dark inside of a hood / the outline round eyes and chin, inside the face box
        for x in range(x0, x1 + 1):
            if op((x, y)) and px[(x, y)][:3] == KK and all(op((x + dx, y + dy)) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                face.add((x, y))
    if cls in HAIR: hair = hexc(HAIR[cls])
    else:
        votes = Counter()
        for (x, y) in face:
            for dx, dy, w in ((1, 0, 2), (-1, 0, 2), (0, -1, 1)):
                q = (x + dx, y + dy)
                if q not in face and op(q) and px[q][:3] != KK: votes[px[q][:3]] += w
        hair = votes.most_common(1)[0][0] if votes else (60, 50, 44)
    dark = tuple(int(c * 0.72) for c in hair)
    for p in face: px[p] = hair + (255,)
    for x in range(x0, x1 + 1):          # the nape in shadow under the hair
        ys = [y for (X, y) in face if X == x]
        if ys and max(ys) == y1 and len(ys) > 1: px[(x, y1)] = dark + (255,)
    # front-only details below the face: covered by the colour beside them (belt stays a belt), rare chest bits too
    drop = {hexc(c) for c in FRONT_ONLY.get(cls, [])}
    torso = [p for p in px if y1 < p[1] <= 14 and 3 <= p[0] <= 11 and op(p)]
    cnt = Counter(px[p][:3] for p in torso)
    bad = {p for p in torso if px[p][:3] in drop or (cnt[px[p][:3]] <= 3 and px[p][:3] not in SKIN and px[p][:3] != KK)}
    for _ in range(4):
        for p in sorted(bad):
            x, y = p
            l, r = px.get((x - 1, y)), px.get((x + 1, y))
            ok = lambda c: c and c[3] and c[:3] != KK and c[:3] not in drop
            if ok(l) and ok(r) and (x - 1, y) not in bad and (x + 1, y) not in bad and l[:3] == r[:3]: px[p] = l; bad.discard(p); continue
            n = Counter(px[q][:3] for q in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1), (x - 1, y - 1), (x + 1, y + 1), (x - 1, y + 1), (x + 1, y - 1))
                        if q in px and op(q) and q not in bad and px[q][:3] != KK and px[q][:3] not in SKIN)
            if n: px[p] = n.most_common(1)[0][0] + (255,); bad.discard(p)
    out = Image.new('RGBA', (15, 18), (0, 0, 0, 0))
    for p, c in px.items(): out.putpixel(p, c)
    return out

def rider_frame(horse, rider_png, bob=0):
    """The horse grid with the rider's back in the saddle (over the neck and head: the rider is nearer the camera),
    legs down both sides of the barrel, boots in thin dark stirrups, the cantle in front of the seat.
    bob: the rider's own height offset (the body bob a frame late). Returns an RGBA image W x (H + UP)."""
    cls = cls_of(rider_png)
    im = Image.new('RGBA', (W, H + UP), (0, 0, 0, 0)); im.alpha_composite(to_img(horse), (0, UP))
    R0 = Image.open(rider_png).convert('RGBA')
    B = rider_back(rider_png)
    def solid(c): return c[3] and sum(c[:3]) > 45
    feet = max(y for y in range(18) for x in range(15) if solid(R0.getpixel((x, y))))
    n, above = ride_leg(cls)
    crotch = feet - above + 1                        # rows 0 .. crotch-1 sit in the saddle
    def pick(rows):
        c = Counter(R0.getpixel((x, r)) for r in rows for x in range(15)
                    if 0 <= r < 18 and solid(R0.getpixel((x, r))) and R0.getpixel((x, r))[:3] not in SKIN)
        return c.most_common(1)[0][0] if c else (60, 50, 44, 255)
    trou = pick(range(crotch, feet)); boot = pick([feet]); hem = pick([crotch - 1, crotch - 2])
    robe = n <= 2 or cls in hd.ROBED
    seat = UP + 6 + bob                              # the rider's lowest row sits on the seat, the cantle just behind it
    # legs first (they hang down the far side of the cantle line, beside the haunches)
    # legs: only a short bit shows below the saddle pad's flap (it hides the thigh), hugging the barrel; same for every class
    flap = max((y for y in range(H) if horse[y][3] == TACK['trim']), default=11) + UP
    pts = {}
    for side in (-1, 1):
        def X(x): return x if side < 0 else 20 - x
        for x in (2, 3): pts[(X(x), flap + 1)] = hem if robe else trou
        for x in (2, 3): pts[(X(x), flap + 2)] = boot
    for (x, y) in list(pts):
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            q = (x + dx, y + dy)
            if q not in pts and q[1] > flap and 0 <= q[0] < W and (im.getpixel(q)[3] == 0 or abs(q[0] - 10) >= 7):
                im.putpixel(q, KK + (255,))
    for p, c in pts.items(): im.putpixel(p, c)
    for side in (-1, 1):                                                 # a thin dark stirrup under the boot
        for x in (2, 3): im.putpixel((x if side < 0 else 20 - x, flap + 3), (90, 86, 82, 255))
    crop = B.crop((0, 0, 15, crotch))
    im.alpha_composite(crop, (3, seat - crotch + 1))
    # the cantle again, over the seat of the rider's trousers
    for y in range(H):
        for x in range(W):
            if horse[y][x] in (TACK['seatL'],) or (horse[y][x] == TACK['seat'] and y >= 7):
                c = hexc(horse[y][x]) + (255,); im.putpixel((x, y + UP), c)
                for dx in (-1, 1):
                    if horse[y][x + dx] == K: im.putpixel((x + dx, y + UP), KK + (255,))
    return im

RIDERS = ['druid', 'warrior', 'wizard', 'paladin', 'necro', 'rogue']
if __name__ == '__main__':
    D = '/tmp/h2/north'; os.makedirs(D, exist_ok=True)
    out = {c: frames(c) for c in COATS}
    out['ridden'] = {k: v for k, v in frames('chestnut', 'ridden').items() if k in ('stand', 'trot')}
    json.dump(out, open(D + '/grids.json', 'w'))
    WALK, TROT = 110, 70
    for c in COATS:
        F = out[c]; fr, du = [to_img(F['stand'][0])], [700]
        for g in F['walk'] * 3: fr.append(to_img(g)); du.append(WALK)
        for g in F['trot'] * 4: fr.append(to_img(g)); du.append(TROT)
        hd.clip(fr, du, '%s/north-%s.gif' % (D, c))
    for cls in RIDERS:
        png = '/tmp/h2/rider-%s.png' % cls
        fr = [rider_frame(out['ridden']['stand'][0], png)] + \
             [rider_frame(g, png, bob=hd.TROT_BY[(i + 5) % 6]) for i, g in enumerate(out['ridden']['trot'])] * 5
        hd.clip(fr, [700] + [TROT] * (len(fr) - 1), '%s/north-ridden-%s.gif' % (D, cls))
    # still sheet: every frame (3 coats + ridden tack), then the six riders on the stand frame and their backs vs fronts
    S, gap = 6, 2
    rows = [[to_img(g) for k in ('stand', 'walk', 'trot') for g in out[c][k]] for c in COATS]
    rows.append([to_img(g) for k in ('stand', 'trot') for g in out['ridden'][k]])
    rr = []
    for cls in RIDERS:
        png = '/tmp/h2/rider-%s.png' % cls
        rr.append(rider_frame(out['ridden']['stand'][0], png))
        f = Image.open(png).convert('RGBA'); b = rider_back(png)
        pair = Image.new('RGBA', (W, H + UP), (0, 0, 0, 0)); pair.alpha_composite(f, (0, 0)); pair.alpha_composite(b, (0, 18))
        rr.append(pair)
    rows.append(rr)
    cw = max(len(r) for r in rows) * (W + gap) + gap
    ch = sum((max(i.height for i in r) + gap) for r in rows) + gap
    sheet = Image.new('RGBA', (cw, ch), (85, 112, 74, 255)); y = gap
    for r in rows:
        x = gap; hh = max(i.height for i in r)
        for i in r: sheet.alpha_composite(i, (x, y + hh - i.height)); x += W + gap
        y += hh + gap
    sheet.resize((cw * S, ch * S), Image.NEAREST).save(D + '/north-sheet.png')
    print('ok')
