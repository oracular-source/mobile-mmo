"""Brother Malrec pass, his staff swing on the new body (Art 2 lane, v0.285 DRAFT, not wired into the game).
Owner rules: long wind-up, fast strike, a very short hold on the hit; a physical attack gets no glow and no trail (no arc
at all here: the pose carries the motion); how hard it lands shows on the target.
What happens, frame by frame (MOB_POSES format: wind, wind2, smear, hit, rec; the game shows wind2 for the last 45% of
the wind-up, like Greyfang's tell):
  - wind:  he starts to heave the censer-staff up; his arm comes out from under the mantle, the hood tips back a pixel,
           the lantern lags behind on its chain.
  - wind2: the staff is held high over his head, hood up (he draws himself tall), the lantern swings forward under the
           crook. This is the tell: the long, readable hold before the blow.
  - smear: the staff comes down hard in front of him; the hood and mantle lean in, the lantern trails up and back.
  - hit:   the staff is out flat in front at head height, crook curled down onto the target; he is hunched into the blow,
           the lantern is flung up and back over the crook on a taut chain, clear of the target's head (owner, Nov 30:
           flung forward it went through his head). (Owner, Nov 30: no mantle flare on the back side any more; it
           popped his shoulder out, so his back edge only leans with him, like the strike frame.)
  - rec:   the staff lifts back toward upright, the lantern still rides up behind the crook; the next frame (idle) has it
           hanging still again, so it settles.
How it's drawn (the malrec_swing.py approach, no shearing): the staff is rebuilt every frame as one clean 1-pixel wood line
through his fist at the frame's angle, with a 1-pixel black outline all round; the crook is a short curve in the staff's own
direction (so it turns with it); the lantern and its cage are copied pixel for pixel from the base picture and only moved,
always hanging from the crook's tip on a short chain. The body is the base picture (cols 0-22) with the old fist and staff
removed and the outline closed again; leaning moves the hood (rows 0-10) and the mantle (rows 11-17) sideways by whole
pixels, and the upper robe (rows 18-22) follows the mantle by up to 1 pixel so the back edge steps down smoothly (owner,
Nov 30); the lower skirt, hem and feet never move. Draw order: staff, body, sleeve, lantern, fist.
Outputs: tools/malrec/swing.json (MOB_POSES-style entry) and draft clips in /tmp/malrec_swing (new.gif, target.gif; the v0.288
clips came from older takes of this tool; x6, nearest pixel, full colour, no dithering, true timings, idle between swings).
Run from the repo root: python3 tools/malrec_pass_swing.py"""
import json, math, os, sys
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import malrec_pass_base as base

ROOT = base.ROOT
B = json.load(open(os.path.join(ROOT, 'tools', 'malrec', 'base.json')))
PAL = dict(B['palette'])
STAND, IDLE, IDLE_T = B['stand'], B['idle'], B['idle_t']
W0, H0 = len(STAND[0]), len(STAND)
T = [0.63, 0.05, 0.08, 0.14]     # js/anim.js EATK_T.malrec: wind-up, strike, hit hold, recover
TELL = 0.75                      # owner (Nov 30, 18:15): quick lift to overhead, long hold, then smack down. wind2 shows for the last 75%
                                 # of the wind-up (the game's GF_TELL is 45%; the build gives Malrec his own 'tell': 0.75, saved in swing.json)

# Work grid: the base picture sits at (OX, OY) so the raised staff and the far reach both fit.
OX, OY, GW, GH = 16, 18, 74, H0 + 18   # v0.309: 12 more columns behind him for the staff held back over his head

def blank(): return [['.'] * GW for _ in range(GH)]

# ---- the body: base cols 0-22, old fist and shaft taken out ----
def body_layer(rows, lean_hood=0, lean_mantle=0, flare=0):
    g = blank()
    for r in range(H0):
        sh = lean_hood if r <= 10 else lean_mantle if r <= 17 else robe_lean(lean_mantle, r)
        for c in range(0, 23):
            ch = rows[r][c]
            if ch == '.': continue
            if c == 22 and 14 <= r <= 16: continue          # the old fist's outline and knuckle
            g[OY + r][OX + c + sh] = ch
    if flare:                                               # mantle's back edge swings out behind him
        for r in range(13, 18):
            row = g[OY + r]
            c0 = next(c for c in range(GW) if row[c] != '.')
            for _ in range(flare):
                row[c0 - 1] = row[c0 + 1] if row[c0 + 1] not in 'k.' else 'L'
                row[c0 - 2] = 'k'; row[c0] = row[c0 + 1] if row[c0] == 'k' else row[c0]
                c0 -= 1
    close_outline(g)
    return g

def robe_lean(m, r):
    """The robe below the mantle carries the lean down and tapers it off (owner, Nov 30: the mantle moving on its own
    left a hard step in his back edge). The upper robe (belt to mid-skirt, rows 18-22) moves with the mantle, at most
    1 pixel and always one less than a mantle that moved 2; the lower skirt, hem and feet stay planted. Leaning forward
    the taper ends after row 22 (the base's back edge already steps out a pixel at row 23 to 24, so it hides there);
    drawing back it ends after row 23 instead (else row 23 pokes out as a one-pixel notch)."""
    last = 22 if m > 0 else 23
    if 18 <= r <= last and m: return m if abs(m) <= 1 else m - (1 if m > 0 else -1)
    return 0

def close_outline(g):
    """Any empty cell next to a coloured (non-outline) cell becomes outline, so cut edges are sealed."""
    add = []
    for r in range(GH):
        for c in range(GW):
            if g[r][c] != '.': continue
            for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                rr, cc = r + dr, c + dc
                if 0 <= rr < GH and 0 <= cc < GW and g[rr][cc] not in '.k': add.append((r, c)); break
    for r, c in add: g[r][c] = 'k'

# ---- the staff ----
def line(p0, p1):
    (x0, y0), (x1, y1) = p0, p1
    n = max(abs(x1 - x0), abs(y1 - y0), 1e-9)
    n = int(math.ceil(n))
    return [(int(round(x0 + (x1 - x0) * i / n)), int(round(y0 + (y1 - y0) * i / n))) for i in range(n + 1)]

def thin(pts):
    """Keep the line 1 pixel wide: drop a pixel that only makes an L-corner between its neighbours."""
    out = []
    for p in pts:
        if out and p == out[-1]: continue
        out.append(p)
    i = 1
    while i < len(out) - 1:
        a, b, c = out[i - 1], out[i], out[i + 1]
        if abs(a[0] - c[0]) <= 1 and abs(a[1] - c[1]) <= 1: out.pop(i)
        else: i += 1
    return out

UP, DOWN = 14, 15                # wood above the fist (to the crook) and below it (to the foot), as in the base
CROOK = [(14, 0), (14.6, 1.1), (14.6, 2.5), (14.0, 3.5), (13.0, 4.0)]   # (along, across) from the fist; last = tip

def staff(hand, ang, up=UP, down=DOWN):
    """Wood pixels (x, y, ch) for the shaft and crook, and the crook tip, in base coordinates. ang 0 = upright,
    positive = top tipped forward (right). up/down: wood above and below the fist (v0.309: for the overhead hold he grips
    near the foot, so nearly all of the staff is behind him; the total length stays 29)."""
    hx, hy = hand
    CK = [(a - UP + up, b) for a, b in CROOK]
    u = (math.sin(ang), -math.cos(ang)); v = (math.cos(ang), math.sin(ang))
    P = lambda a, b: (hx + a * u[0] + b * v[0], hy + a * u[1] + b * v[1])
    shaft = thin(line(P(-down, 0), P(up, 0)))
    crook = []
    for a, b in zip(CK, CK[1:]): crook += line(P(*a), P(*b))
    crook = [p for p in thin(crook) if p not in shaft]
    cells = [(x, y, 's') for x, y in shaft] + [(x, y, 'S' if i < 2 else 's') for i, (x, y) in enumerate(crook)]
    tip = crook[-1]
    return cells, tip, shaft[-1]

# the lantern, copied as is from the base (rows 5-12, cols 26-30), hung by its top ring (28, 5)
LANT = [(c - 28, r - 5, STAND[r][c]) for r in range(5, 13) for c in range(26, 31) if STAND[r][c] != '.']
LANT_IDLE = {i: [(c - 28, r - 5, IDLE[i][r][c]) for r in range(5, 13) for c in range(26, 31) if IDLE[i][r][c] != '.'] for i in range(len(IDLE))}

def arm(put, g, sh, hand):
    """A sleeve from the shoulder sh to the wrist at hand: blue robe cloth, shaded underside, rim light, gold cuff, outline."""
    sx, sy = sh; hx, hy = hand
    path = line((sx, sy), (hx - 0.6 * math.copysign(1, hx - sx) if hx != sx else hx, hy + 0.8))
    fill = set()
    for x, y in path:
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                if abs(dx) + abs(dy) <= 1: fill.add((x + dx, y + dy))
    for x, y in fill: put(x, y, 'B')
    for x, y in path[:-1]: put(x, y + 1, 'b')                       # underside shade
    for x, y in path[1:-2]: put(x, y - 1, 'L')                      # rim light on top, so the arm reads on the mantle
    cuff = path[-2:] if len(path) > 2 else path
    for x, y in cuff: put(x, y, 'y')                                # gold cuff, like the mantle's hem
    for x, y in fill:
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            X, Y = OX + x + dx, OY + y + dy
            if (x + dx, y + dy) not in fill and g[Y][X] in '.s':
                g[Y][X] = 'k'

def frame(hand, ang, lean=(0, 0), flare=0, swing=0, body=None, sleeve=True, lant=None, up=False, fling=None,
          grip=(UP, DOWN), hand2=None, sleeve2=None, shoulder=None):
    rows = body or (base.breathe(STAND, 1) if up else STAND)
    g = blank()
    def put(x, y, ch, over=True):
        X, Y = OX + x, OY + y
        if 0 <= X < GW and 0 <= Y < GH and (over or g[Y][X] == '.'): g[Y][X] = ch
    # 1. staff, with its own outline
    cells, tip, top = staff(hand, ang, *grip)
    wood = {(x, y) for x, y, _ in cells}
    for x, y, ch in cells: put(x, y, ch)
    for x, y in wood:
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if (x + dx, y + dy) not in wood: put(x + dx, y + dy, 'k', False)
    # 1b. the back arm (v0.309 overhead hold): a sleeve rising from behind his hood to the back fist; the hood covers its root
    if hand2 and sleeve2:
        arm(put, g, sleeve2, hand2)
    # 2. body over it (the lower shaft passes behind his robe)
    bl = body_layer(rows, *lean, flare=flare)
    for r in range(GH):
        for c in range(GW):
            if bl[r][c] != '.': g[r][c] = bl[r][c]
    hx, hy = hand
    # 3. sleeve from the shoulder to the wrist, over the mantle (only when the arm is lifted out)
    if sleeve:
        sx, sy = shoulder or (16 + lean[1], 13)
        arm(put, g, (sx, sy), hand)
    # 4. lantern on its chain from the crook tip: ring 3 below the tip, pushed sideways by the swing (-left, +right)
    # fling (dx, dy): on the blow and the recover the lantern's momentum carries it up and back over the crook (owner,
    # Nov 30: "the lantern goes through your head" when it was flung forward onto the target), so the chain runs taut
    # from the top of the crook's bend back toward Malrec and the lantern rides above the shaft, clear of anyone in reach.
    # fling is where the lantern's bottom ends up from the crook top; the taut chain pulls on its underside.
    tx, ty = top if fling else tip
    if fling:
        rx, ry = tx + fling[0], ty + fling[1] - 7
        chain = line((tx, ty), (rx, ry + 8))[1:-1]
    else:
        rx, ry = tx + swing, ty + 3
        chain = line((tx, ty), (rx, ry))[1:-1]
    # chain links alternate grey and black so a slanted chain still reads on a grey floor; a taut chain never covers wood
    for i, (x, y) in enumerate(chain): put(x, y, 'm' if i % 2 == 0 else 'k', not fling)
    for dx, dy, ch in (lant or LANT): put(rx + dx, ry + dy, ch)
    # 5. fist last, closing over the shaft: two knuckles, a shaded heel, outline
    fist = [(hx - 1, hy, 'w'), (hx, hy, 'w'), (hx - 1, hy + 1, 'v'), (hx, hy + 1, 'w')]
    if hand2:                                   # both hands on the staff (overhead hold)
        h2x, h2y = hand2
        fist += [(h2x - 1, h2y, 'w'), (h2x, h2y, 'w'), (h2x - 1, h2y + 1, 'v'), (h2x, h2y + 1, 'w')]
    fset = {(x, y) for x, y, _ in fist}
    for x, y, ch in fist: put(x, y, ch)
    for x, y in fset:
        for dx, dy in ((1, 0), (-1, 0), (0, -1), (0, 1)):
            X, Y = OX + x + dx, OY + y + dy
            if (x + dx, y + dy) not in fset and g[Y][X] in '.Bb': g[Y][X] = 'k'
    return g

def trim(g, ax0):
    rows = [''.join(r) for r in g]
    top = next(i for i, r in enumerate(rows) if r.strip('.'))
    left = min(len(r) - len(r.lstrip('.')) for r in rows if r.strip('.'))
    right = max(len(r.rstrip('.')) for r in rows)
    rows = [r[left:right] for r in rows[top:]]
    return {'rows': rows, 'ax': ax0 - left, 'by': 0}

AX = OX + (W0 >> 1)              # his body centre in the work grid (the base is drawn centred on w>>1 = 15)

# Key poses: fist position (base coordinates) and staff angle (radians), lean (hood, mantle), mantle flare, lantern swing.
POSES = {
    # v0.309 (owner, Nov 30 19:07: "it jitters ... goes to hold it over his head and then snaps back down"): the old wind2
    # had the staff standing up beside his hood with its lower half hanging down to his belt, so the long hold read as the
    # staff dropping again. Now: a quick lift (wind, the staff sliding up through his fist and tipping back), then both
    # fists over his hood with the staff laid back behind him, gripped near its foot, crook and lantern hanging behind his
    # back: one still frame for the whole hold, then it comes over the top in the smear.
    'wind':  dict(hand=(21, 4), ang=-0.55, lean=(-1, 0), swing=-2, grip=(20, 9)),        # quick lift; lantern lags behind
    'wind2': dict(hand=(17, -3), ang=-1.72, lean=(-1, -1), swing=0, up=True, grip=(25, 4),
                  hand2=(14, -2), sleeve2=(13, 5), shoulder=(18, 11)),                     # held back over his head; the tell
    'smear': dict(hand=(24, 7),  ang=0.75,  lean=(1, 1), swing=-3),           # coming down; lantern trails back
    'hit':   dict(hand=(24, 14), ang=1.35,  lean=(2, 1), flare=0, fling=(-8, -4)),  # out flat at head height; hunched in (no back flare); lantern flung up and back
    'rec':   dict(hand=(24, 13), ang=0.32,  lean=(1, 0), fling=(-3, -1)),           # easing back near upright (v0.309: closer to idle, so the hand-off back to standing is small); lantern still trailing up behind the crook
}

def build():
    out = {'t': T, 'pal': PAL}
    grids = {}
    for k, p in POSES.items():
        g = frame(**p)
        grids[k] = g
        out[k] = trim(g, AX)
    return out, grids

def idle_grid(i):
    """An idle frame placed in the same work grid (for the clips)."""
    g = blank()
    for r in range(H0):
        for c in range(W0):
            if IDLE[i][r][c] != '.': g[OY + r][OX + c] = IDLE[i][r][c]
    return g

# ---- clips ----
def to_img(g, pal=PAL):
    return base.to_img([''.join(r) for r in g], pal)

def scene_frames(grids, target=None, impact=None):
    """grids: work grids. target: (rows, pal); impact: per-frame dict with target offset and dust specks."""
    CW, CH = GW + 2, GH + 4
    FY = OY + H0 - 1 + 2            # his feet row in the canvas
    out = []
    for i, g in enumerate(grids):
        bg = base.floor(CW, CH)
        base.shadow(bg, OX + 11, FY, 11)
        if target:
            trow, tpal = target
            im = base.to_img(trow, tpal).transpose(Image.FLIP_LEFT_RIGHT)   # he faces Malrec
            off = (impact[i] if impact else None) or {}
            tx, ty = TX + off.get('dx', 0), FY - im.height + 1 + off.get('dy', 0)
            base.shadow(bg, TX + 7, FY, 6)
            if off.get('squash'):    # knocked down a pixel: the top row is cut and the rest shifts down
                im = im.crop((0, 0, im.width, im.height - 1)); ty += 1
            bg.paste(im, (tx, ty), im)
        im = to_img(g); bg.paste(im, (0, 2), im)
        if impact and impact[i]:
            px = bg.load()
            for (x, y, col) in impact[i].get('specks', []): px[x, y] = col
        out.append(bg)
    return out

def timeline():
    """Frames and seconds for one loop: ~0.6 s of idle, then the swing at true timing."""
    names = [('idle', 0, 0.32), ('idle', 1, 0.18), ('idle', 5, 0.12),
             ('wind', None, round(T[0] * (1 - TELL), 2)), ('wind2', None, round(T[0] * TELL, 2)),
             ('smear', None, T[1]), ('hit', None, T[2]), ('rec', None, T[3])]
    return names

TX = OX + 26                     # the target's left edge in the canvas (stands in reach of the crook)

def main():
    pose, grids = build()
    pose['tell'] = TELL
    json.dump(pose, open(os.path.join(ROOT, 'tools', 'malrec', 'swing.json'), 'w'), indent=1)
    os.makedirs('/tmp/malrec_swing', exist_ok=True)
    names = timeline()
    gs = [idle_grid(i) if n == 'idle' else grids[n] for n, i, _ in names]
    ts = [t for _, _, t in names]
    clips = os.path.join(ROOT, 'docs', 'media', 'clips')
    base.save_gif(scene_frames(gs), ts, '/tmp/malrec_swing/new.gif')
    # with a Warrior in reach: on the hit he just gets bonked (owner, Nov 30: no knock-back or squash, the target never moves), standard grey hit specks fly off his helm
    d = base.game_data()
    wrows, wpal = d['wr'], d['wp']
    # contact point: where the shaft crosses the top of his helm
    cx, cy = OX + 33, OY + 12 + 2      # where the shaft comes down on his helm (base x 33, row 12), in canvas pixels
    G1, G2 = (232, 228, 220), (150, 146, 140)
    hitfx = {'dx': 0, 'dy': 0,
             'specks': [(cx - 4, cy - 1, G1), (cx - 3, cy - 2, G2), (cx + 4, cy - 1, G1), (cx + 5, cy - 2, G2),
                        (cx - 5, cy + 1, G2), (cx + 6, cy + 1, G2), (cx - 1, cy - 3, G1)]}
    recfx = {'dx': 0, 'dy': 0, 'specks': [(cx - 6, cy - 2, G2), (cx + 7, cy - 2, G2), (cx - 2, cy - 5, G2)]}
    imp = [None] * len(names)
    imp[[n for n, _, _ in names].index('hit')] = hitfx
    imp[[n for n, _, _ in names].index('rec')] = recfx
    base.save_gif(scene_frames(gs, (wrows, wpal), imp), ts, '/tmp/malrec_swing/target.gif')
    # stills for checking (not shipped)
    os.makedirs('/tmp/malrec_swing', exist_ok=True)
    fr = scene_frames(gs, (wrows, wpal), imp)
    strip = Image.new('RGB', (fr[0].width * len(fr), fr[0].height))
    for i, f in enumerate(fr): strip.paste(f, (i * f.width, 0))
    strip.resize((strip.width * 4, strip.height * 4), Image.NEAREST).save('/tmp/malrec_swing/strip.png')
    for k in POSES:
        print(k, 'ax', pose[k]['ax'], 'size', len(pose[k]['rows'][0]), 'x', len(pose[k]['rows']))
        print('\n'.join(pose[k]['rows']))

if __name__ == '__main__':
    main()
