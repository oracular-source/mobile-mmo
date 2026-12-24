"""KING2 take A ("the fallen king", owner picked Dec 23): the measured model sheet and his standing pose in all 8 directions.
DRAFT, pictures only (nothing in the game changes). Every view is drawn at true size with the same kit as draw.py, lit from
the top left in every view (the game's boss1 format draws all 8 views; none is a mirror, he is right-handed).
  python3 tools/king2/dirs.py   -> /tmp/king2/a_sheet.png, a_dirs.png, a_turn.gif

MODEL SHEET (measured off the approved front, draw.take_a idle 1; rows count down from the crown tip = row 0, feet = row 32):
  crown rows 0-5 (13 wide, three points + a purple gem in front), skull rows 6-12 (13 wide), ermine collar rows 9-14,
  ribs rows 11-20, pelvis rows 19-23, legs rows 22-31, feet row 32. Collar 27 wide front/back, 23 at 3/4, 15 side;
  ribs 13 / 11 / 9; mantle 23 wide at the shoulders, 35 at the floor (front/back), 3/4 x0.9, side 19 (trailing behind).
  Greatsword: 21 tall (pommel row 12 to tip on the floor), guard 11, blade 4 wide, grip 4; always shown flat to the camera.
His right hand holds the sword in every view: viewer's left from the front (s, se, sw), viewer's right from behind
(n, ne, nw), in front of him facing right (e), behind him facing left (w). Eyes glow only where the face shows (s, se, sw, e, w)."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from PIL import Image, ImageDraw
from eng import Fig, ell, rect, poly, line, thick, shift, shade, K
import draw as D
from draw import BONE, GOLD, CRIM, LINE, FUR, HP, W, H, GY, CX, TOP, blade, arm, hem, folds, glow_eyes, HEAD_A
from common import BG, gif, shadow
import sword
blade = D.blade = sword.blade            # the battered greatsword everywhere (owner, Dec 23), the approved front too
OUT = '/tmp/king2'
ORDER = ['s', 'se', 'e', 'ne', 'n', 'nw', 'w', 'sw']

# ---- heads: 13 x 13, rows 0-5 crown, 6-12 skull. Right-facing ones hand drawn; left-facing ones are mirrored then relit ----
H_SE = [
    ".......k.....",
    "..k...kYk..k.",
    ".kyk.kYyGkkGk",
    "kyyyGkyvGGGgk",
    "kYyyyGyyGGUgk",
    "kGoGgGgGgUugk",
    "kWoWwwwwwUeek",
    "kWwkkkwwwkkdk",
    "kwwpVpwewpVdk",
    "kwwkkkwkwkkdk",
    ".kwwwekkkedk.",
    ".kwWkWkWkWek.",
    "..kwwwwweedk.",
]
H_E = [
    ".......k.....",
    "..k...kYk..k.",
    ".kyk.kYyGkkyk",
    "kyyGkyyyGGvyk",
    "kYyyGyyGGGyGk",
    "kGoGgGgGgUGgk",
    "kWoWwwwwwwUek",
    "kWwwwwwwkkkwk",
    "kwwwwwwkpVpek",
    "kwwwwwekkkkek",
    ".kwwwekwewkk.",
    ".kdkwkkWkWkk.",
    "..kkkwwwwek..",
]
H_NE = [
    ".k...k.....k.",
    ".Y..kYk....y.",
    "kyk.kYyGk.kGk",
    "kyyGkyyGkGGgk",
    "kYyyGyyGGGUgk",
    "kGoGgGgGgUugk",
    "kWoWwwwwwUeek",
    "kWWwwwewwwwek",
    "kWwwwwwewwwek",
    "kwwwwwweweedk",
    ".kwwwwwwwedkk",
    ".kkwwwweedkWk",
    "...kkeeedkwk.",
]
H_N = [
    ".k....k....k.",
    ".Y...kYk...y.",
    "kyk.kYyGk.kGk",
    "kyyGkyyGkGGgk",
    "kYyyGyyGGGUgk",
    "kGoGgGgGgUugk",
    "kWoWwwwwwUeek",
    "kWWwwwewwwwek",
    "kWwwwwwewwwek",
    "kwwwwwweweedk",
    ".kwwwwwwweedk",
    ".kkwwwweeedk.",
    "...kkeeedkk..",
]
CLS = [set('WwedB'), set('YyGg'), set('oUu')]


def relit(rows):
    """Mirror a head grid but keep the light on the top left: each bone/gold/rust pixel takes the shade the unmirrored grid
    has at that spot (or the nearest pixel of the same stuff on that row)."""
    m = [r[::-1] for r in rows]; out = []
    for y, r in enumerate(m):
        o = rows[y]; s = ''
        for x, c in enumerate(r):
            cl = next((C for C in CLS if c in C), None)
            if cl is None: s += c; continue
            if o[x] in cl: s += o[x]; continue
            near = sorted((abs(i - x), o[i]) for i in range(len(o)) if o[i] in cl)
            s += near[0][1] if near else c
        out.append(s)
    return out


HEADS = {'s': HEAD_A, 'se': H_SE, 'e': H_E, 'ne': H_NE, 'n': H_N, 'sw': relit(H_SE), 'w': relit(H_E), 'nw': relit(H_NE)}
HX = {'s': -6, 'se': -6, 'sw': -6, 'e': -5, 'w': -7, 'ne': -6, 'nw': -6, 'n': -6}   # head's left col from his middle (profiles lead by 1)


def eyes_of(rows, x0, y0): return [(x0 + i, y0 + j) for j, r in enumerate(rows) for i, c in enumerate(r) if c == 'V']


# ---- per view: f = which way he's turned (-1 left, 0, +1 right), back = we see his back, wx = width factor of the body ----
V = {'s': (0, False, 1.), 'se': (1, False, .88), 'sw': (-1, False, .88), 'e': (1, False, .6), 'w': (-1, False, .6),
     'ne': (1, True, .9), 'nw': (-1, True, .9), 'n': (0, True, 1.)}
SIDE = ('e', 'w')


def mantle(f, v):
    fx, back, wx = V[v]
    if v in SIDE:                                            # hangs off his shoulders and trails behind him
        b = -fx; o = lambda x, y: (CX + x * fx, y)
        outer = poly([o(-5, 23), o(3, 23), o(4, 31), o(5, GY + 1), o(-14, GY + 1), o(-10, 32)])
        outer = hem(outer, GY, 3)
        lin = poly([o(1, 28), o(3, 28), o(5, GY + 1), o(2, GY + 1)]) & outer
        mp = folds(outer, CRIM, 4, 1); hc = o(-8, 40)
        for q in ell(hc[0], hc[1], 1.2, 1.6):
            if q in mp: mp[q] = '#120e16'
        f.draw(mp, 'mantle', edge=True); f.draw(shade(lin, LINE, mode='v'), 'lining')
        tr = set(line(o(1, 28), o(2, GY)))
        f.draw({q: GOLD[1] if fx < 0 else GOLD[0] for q in tr if q in outer}, 'trim')
        return
    t, m, b = 11 * wx, 14 * wx, 17 * wx
    if not back:
        outer = poly([(CX - 11, 24), (CX + 11, 24), (CX + 14, 31), (CX + 17, GY + 1), (CX - 17, GY + 1), (CX - 14, 31)]) if v == 's' else \
            poly([(CX - t + fx, 24), (CX + t + fx, 24), (CX + m + fx, 31), (CX + b + fx, GY + 1), (CX - b + fx, GY + 1), (CX - m + fx, 31)])
        outer = hem(outer, GY, 3)
        o2 = 3 * fx                                           # the opening turns with him
        lining = poly([(CX - 6 + o2, 28), (CX + 6 + o2, 28), (CX + 9 + o2, GY + 1), (CX - 9 + o2, GY + 1)]) & outer
        f.draw(folds(outer, CRIM, 4, 1), 'mantle'); f.draw(shade(lining, LINE, mode='v'), 'lining')
        trim = set(line((CX - 6 + o2, 28), (CX - 9 + o2, GY))) | set(line((CX + 6 + o2, 28), (CX + 9 + o2, GY)))
        f.draw({q: GOLD[1] if q[0] < CX + o2 else GOLD[0] for q in trim if q in outer}, 'trim')
    else:                                                     # from behind: the whole mantle, one long middle fold, hem lifted a row
        b += 1
        outer = poly([(CX - t + 2 - fx, 23), (CX + t - 2 - fx, 23), (CX + t + 1 - fx, 26), (CX + m - fx, 31), (CX + b - fx, GY + 1), (CX - b - fx, GY + 1), (CX - m - fx, 31), (CX - t - 1 - fx, 26)])
        outer = hem(outer, GY - 1, 3)
        nx = CX + 4 - fx; outer -= {(x, y) for y in range(GY - 6, GY + 2) for x in range(nx - 3, nx + 4) if abs(x - nx) <= (y - (GY - 6)) // 2}   # a ragged notch torn up from the hem
        px = folds(outer, CRIM, 4, 1)
        for c in ((CX - 7 - fx, 37), (CX + 9 - fx, 41)):            # two moth-eaten holes: the dark floor shows through
            hole = ell(c[0], c[1], 1.2, 1.6) | {(c[0] + 1, c[1] + 2)}
            for q in hole:
                if q in px: px[q] = '#120e16'
            for q in hole:
                for n in ((q[0] + 1, q[1]), (q[0] - 1, q[1]), (q[0], q[1] - 1), (q[0], q[1] + 1)):
                    if n in px and n not in hole: px[n] = CRIM[0] if n[1] < q[1] or n[0] < q[0] else CRIM[1]
        for y in range(30, GY):
            q = (CX - fx, y)
            if q in px: px[q] = CRIM[0]
        f.draw(px, 'mantle', edge=True)
        if fx:                                                # the opening's gold edge just shows on the side he's turned to
            ex = [(x, y) for y in range(26, GY) for x in [max([p[0] for p in outer if p[1] == y] or [None]) if fx > 0 else
                                                          min([p[0] for p in outer if p[1] == y] or [None])] if x is not None]
            f.draw({q: GOLD[1] for q in ex}, 'trim')


def legs(f, v):
    fx, back, wx = V[v]
    if v in SIDE:
        for k, (h, kn, ft) in enumerate(((0, 1, 1), (-1, -1, -2))):   # near leg straight, far leg a step back
            hip = (CX + h * fx, 36); knee = (CX + kn * fx, 40); foot = (CX + ft * fx, GY - 1)
            s = thick(hip, knee, 2) | thick(knee, foot, 2)
            px = shade(s, BONE if k == 0 else [BONE[0], BONE[0], BONE[1], BONE[2]])
            f.draw(px, 'leg%d' % k, edge=True)
            f.draw({knee: BONE[0]}, 'leg%d' % k)
            x0 = foot[0] if fx > 0 else foot[0] - 2
            ft_ = rect(x0, GY, 4, 1) | {(foot[0], GY - 1), (foot[0] + (1 if fx > 0 else 1), GY - 1)}
            f.draw(shade(ft_, BONE, mode='v', bias=.4), 'foot%d' % k, edge=True)
        return
    sp = 3 if v in ('s', 'n') else 2.5
    for sx in (-1, 1):
        hx = CX + round(sp * sx + .5 * fx); kx = CX + round((sp + 1) * sx + .5 * fx)
        hip = (hx, 36); knee = (kx, 40); foot = (kx, GY - 1)
        s = thick(hip, knee, 2) | thick(knee, foot, 2)
        f.draw(shade(s, BONE), 'leg', edge=True)
        f.draw({knee: BONE[0], (knee[0] + 1, knee[1]): BONE[1]}, 'leg')
        if back: ft = rect(foot[0] - (1 if sx < 0 else 0), GY, 3, 1)
        else:
            d = sx if not fx else (sx if sx == fx else 0) or fx          # toes splay out, or point the way he's turned
            ft = rect(min(foot[0], foot[0] + 3 * d), GY, 4, 1) | {(foot[0], GY - 1), (foot[0] + d, GY - 1)}
        f.draw(shade(ft, BONE, mode='v', bias=.4), 'foot', edge=True)


def torso(f, v):
    fx, back, wx = V[v]
    if back: return
    if v in SIDE:
        cx = CX + fx
        pel = poly([(cx - 3, 33), (cx + 3, 33), (cx + 3 * fx, 37), (cx - 2 * fx, 37)]) | poly([(cx - 3, 33), (cx + 3, 33), (cx + 2, 36), (cx - 2, 36)])
        pp = shade(pel, BONE); pp[(cx, 35)] = BONE[0]; f.draw(pp, 'pelvis', edge=True)
        cage = ell(cx, 29.5, 4, 4.6); rp = shade(cage, BONE)
        sx = cx - 3 * fx                                          # spine at the back of the cage, the breastbone at the front
        for (x, y) in cage:
            if y % 2 == 0: rp[(x, y)] = K if abs(x - sx) > 0 and x != cx + 3 * fx else BONE[1]
        for y in range(25, 34): rp[(sx, y)] = BONE[2] if y % 2 else BONE[1]
        f.draw(rp, 'ribs', edge=True); return
    o = fx; hw = 5 if v == 's' else 4
    pel = poly([(CX - hw + o, 33), (CX + hw + o, 33), (CX + hw - 1 + o, 36), (CX + 1 + o, 37), (CX - 1 + o, 37), (CX - hw + 1 + o, 36)])
    pp = shade(pel, BONE); pp[(CX - 2 + o, 35)] = BONE[0]; pp[(CX + 2 + o, 35)] = BONE[0]; pp[(CX + o, 36)] = BONE[0]
    f.draw(pp, 'pelvis', edge=True)
    cage = ell(CX + o, 29.5, 6.2 if v == 's' else 5.4, 4.6); rp = shade(cage, BONE); sp = CX + 2 * o
    for (x, y) in cage:
        if y % 2 == 0: rp[(x, y)] = K if x != sp else BONE[1]
    for y in range(25, 34): rp[(sp, y)] = BONE[2] if y % 2 else BONE[1]
    f.draw(rp, 'ribs', edge=True)
    f.fill({(sp, 32), (sp, 33)}, BONE[1], 'spine')


SPOTS = ((-10, 24), (-8, 27), (-12, 26), (9, 24), (11, 26), (7, 27), (-3, 27), (3, 27), (-6, 25), (5, 25))
SPOTS_B = ((-11, 24), (-8, 27), (-13, 26), (10, 24), (12, 26), (7, 27), (-4, 28), (3, 28), (-7, 24), (6, 24), (-1, 25), (0, 28), (-3, 25), (3, 25))


def collar(f, v):
    fx, back, wx = V[v]
    if v == 's': col = ell(CX, 25, 12.5, 2.6) | ell(CX - 9, 26, 4, 2.6) | ell(CX + 9, 26, 4, 2.6) | ell(CX, 26.5, 5, 1.6); sp = SPOTS
    elif v in SIDE:
        c = CX + fx; col = ell(c, 25, 7, 2.6) | ell(c - 4 * fx, 26, 3.5, 2.6) | ell(c + 4 * fx, 26.5, 3, 2.4); sp = ((-5, 24), (-2, 27), (3, 25), (5, 27), (-6, 26))
        sp = tuple((x * fx, y) for x, y in sp)
    elif back:                                                # the ermine cape: lower down his back
        c = CX - fx; r = 12.5 * wx
        col = ell(c, 25, r, 2.6) | ell(c - 9 * wx, 26, 4, 2.6) | ell(c + 9 * wx, 26, 4, 2.6) | ell(c, 27.5, 7 * wx, 2.4); sp = tuple((round(x * wx), y) for x, y in SPOTS_B)
        cx_ = c
    else:
        c = CX + fx; r = 12.5 * wx
        col = ell(c, 25, r, 2.6) | ell(c - 8, 26, 3.6, 2.6) | ell(c + 8, 26, 3.6, 2.6) | ell(c + fx, 26.5, 4.5, 1.6); sp = tuple((round(x * wx), y) for x, y in SPOTS)
    base = CX if v == 's' else (CX - fx if back else CX + fx)
    cp = shade(col, FUR)
    for sx, sy in sp:
        q = (base + sx, sy)
        if q in col and (q[0], q[1] + 1) in col:
            cp[q] = K; cp[(q[0], q[1] + 1)] = '#2a2228'
            for n in ((q[0] - 1, q[1]), (q[0] + 1, q[1]), (q[0], q[1] - 1)):
                if n in col: cp[n] = FUR[3]
    for x in range(CX - 16, CX + 17):
        if x % 3 == 0:
            for y in range(20, 32):
                if (x, y) in col and (x, y + 1) not in col: cp[(x, y + 1)] = FUR[1]; break
    f.draw(cp, 'collar', edge=True)
    if back:                                                  # ermine tails hang off the cape's back edge, black tips
        for tx in (-8, -2, 5, 10):
            x = base + round(tx * wx); ys = [y for (a, y) in col if a == x]
            if not ys: continue
            y = max(ys) + 1; f.draw({(x, y): FUR[1], (x, y + 1): FUR[0], (x, y + 2): K}, 'tail', edge=True)


NOTCH = {(5, 1), (6, 1), (10, -1)}
# sword arm (shoulder, elbow, hand) per view; the blade's grip sits 1 px left of the hand on the viewer's left, 2 px right on the right
SARM = {'s': ((-8, 27), (-12, 29), (-14, 30)), 'se': ((-7, 27), (-10, 29), (-12, 30)), 'sw': ((-7, 27), (-10, 29), (-12, 30)),
        'e': ((0, 27), (3, 31), (6, 30)), 'w': ((0, 27), (-2, 30), (-5, 30)),
        'n': ((7, 27), (10, 29), (11, 30)), 'ne': ((7, 27), (10, 29), (12, 30)), 'nw': ((7, 27), (10, 29), (11, 30))}
FAR_SWORD = ('sw', 'w', 'nw')                                # his right hand is on his far side: the sword goes behind him
FREE = {'s': ((8, 27), (10, 31), (8, 34)), 'se': ((7, 27), (8, 31), (7, 34)), 'sw': ((7, 27), (9, 31), (7, 34)),
        'w': ((0, 26), (-1, 30), (0, 34)), 'nw': ((-8, 27), (-10, 31), (-9, 34))}
FAR_FREE = ('se',)                                           # drawn behind the ribs; e, n, ne: his left arm is hidden


def sword(f, v):
    a = [(CX + x, y) for x, y in SARM[v]]; arm(f, a, 'rarm')
    hx = a[-1][0]; gx = hx - 1 if hx < CX or (v == 'w') else hx + 2
    blade(f, (gx, 30), 270, 16, notch=NOTCH, guard=11, wide=4)


def king(v, g=0, fig=False):
    f = Fig(W, H, TOP); gl = {}; fx, back, wx = V[v]
    if back:
        legs(f, v)
        sword(f, v)                                           # from behind the cape hides the sword (owner, Dec 23): pommel, guard and a sliver peek out
        mantle(f, v)
    else:
        if v == 'w': sword(f, v)                              # facing left the far-hand sword sits behind the cape's front edge
        mantle(f, v)
        if v in FAR_SWORD and v != 'w': sword(f, v)
        if v in FAR_FREE: arm(f, [(CX + x, y) for x, y in FREE[v]], 'larm')
        legs(f, v)
    torso(f, v)
    if v in FREE and v not in FAR_FREE: arm(f, [(CX + x, y) for x, y in FREE[v]], 'larm')
    collar(f, v)
    rows = HEADS[v]; x0 = CX + HX[v]
    f.stamp(rows, x0, 14, HP, 'head', edge=True)
    gl.update(glow_eyes(f, eyes_of(rows, x0, 14), g))
    if v not in FAR_SWORD and not back: sword(f, v)
    if fig: return f
    f.outline()
    return f.img(gl)


def measure(v):
    """Real sizes off the drawn parts: {part: (width, first row, last row)}, rows counted from the crown tip."""
    f = king(v, fig=True); out = {}
    for name, keys in (('head', ('head',)), ('collar', ('collar',)), ('ribs', ('ribs',)), ('pelvis', ('pelvis',)), ('mantle', ('mantle', 'lining', 'trim')), ('sword', ('sword',))):
        q = [p for p, n in f.part.items() if n in keys and f.c.get(p) != K]
        if q: xs = [a for a, b in q]; ys = [b for a, b in q]; out[name] = (max(xs) - min(xs) + 1, min(ys) - 14, max(ys) - 14)
    return out


# ---- boards ----
def cut(im): return im.crop((0, 0, W, GY + TOP + 2))


def lab(d, xy, t, col=(200, 200, 210)): d.text(xy, t, fill=col + (255,))


def sheet(path, k=6):
    """Front, back, side, the two 3/4 views at true size, enlarged k times, with the measured rows and widths beside them."""
    views = ['s', 'n', 'e', 'se', 'ne']; ims = [cut(king(v)) for v in views]
    T = 14 + TOP                                                    # crown tip row in picture coords
    rows = [('crown tip', 0), ('crown band', 5), ('skull top', 6), ('collar', 9), ('ribs', 11), ('jaw', 12), ('pelvis', 19),
            ('legs', 22), ('knee', 26), ('feet', 32)]
    lw = 120; pad = 4; cw = W * k
    im = Image.new('RGBA', (lw + len(views) * (cw + pad * k) , (GY + TOP + 2) * k + 120), BG + (255,)); d = ImageDraw.Draw(im)
    for name, r in rows:
        y = (T + r) * k
        d.line([(lw - 10, y), (im.width, y)], fill=(70, 70, 82, 255)); lab(d, (4 + 58 * (name in ('skull top', 'jaw')), y - 6), '%s r%d' % (name, r))
    W_ = {}
    for v in views:
        M = measure(v); W_[v] = ' | '.join('%s %d' % (n, M[n][0]) for n in ('head', 'collar', 'ribs', 'mantle') if n in M)
        print(v, M)
    for i, (v, p) in enumerate(zip(views, ims)):
        x = lw + i * (cw + pad * k)
        sh = Image.new('RGBA', p.size, (0, 0, 0, 0)); shadow(sh, CX, GY + TOP, 10); sh.alpha_composite(p)
        im.alpha_composite(sh.resize((p.width * k, p.height * k), Image.NEAREST), (x, 0))
        lab(d, (x + 8, (GY + TOP + 3) * k), {'s': 'FRONT (s)', 'n': 'BACK (n)', 'e': 'SIDE (e)', 'se': '3/4 front (se)', 'ne': '3/4 back (ne)'}[v])
        lab(d, (x + 8, (GY + TOP + 3) * k + 16), W_[v])
    lab(d, (lw, (GY + TOP + 3) * k + 44), 'sword 21 tall (pommel r12 - tip r32), guard 11, blade 4, grip 4: same in every view, flat to the camera.')
    lab(d, (lw, (GY + TOP + 3) * k + 76), 'widths = visible pixels, no outline (skull 13 with it). heights are the same in every view; only the widths turn. True size, 6x nearest, game colours, not brightened.')
    im.save(path)


def row(path, k=6):
    ims = [cut(king(v)) for v in ORDER]; b = [p.getbbox() for p in ims]; x0 = min(q[0] for q in b) - 1; x1 = max(q[2] for q in b) + 1
    ims = [p.crop((x0, 0, x1, p.height)) for p in ims]; w = ims[0].width
    im = Image.new('RGBA', (len(ims) * (w + 2), ims[0].height), BG + (255,))
    for i, p in enumerate(ims):
        s = Image.new('RGBA', p.size, (0, 0, 0, 0)); shadow(s, CX - x0, GY + TOP, 10); s.alpha_composite(p); im.alpha_composite(s, (i * (w + 2), 0))
    im = im.resize((im.width * k, im.height * k), Image.NEAREST); d = ImageDraw.Draw(im)
    for i, v in enumerate(ORDER): lab(d, (i * (w + 2) * k + 6, 6), v.upper())
    im.save(path)
    return ims, x0


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    s0 = D.take_a('idle', 0, 0, 0); s1 = king('s')
    print('front matches take A (with the battered sword):', list(s0.getdata()) == list(s1.getdata()))
    sheet(OUT + '/a_sheet.png')
    ims, x0 = row(OUT + '/a_dirs.png')
    fr = []
    for p in ims:
        s = Image.new('RGBA', p.size, (0, 0, 0, 0)); shadow(s, CX - x0, GY + TOP, 10); s.alpha_composite(p); fr.append(s.crop((0, 12, p.width, p.height)))
    gif(OUT + '/a_turn.gif', fr, 300, 6)
    print('ok')
