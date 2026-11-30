"""Skeleton King: head off, bats out (Art card S, draft for the owner, Nov 29). Drawn from the live King picture
(UNDEAD_SPR.king 24x29 and his MOB_POSES attack frames), pixel by pixel at that size, never drawn big and shrunk.

At half health: the tell (he lets go of his planted greatsword, grips his crowned skull with both hands; violet light
leaks between his ribs where the bats are stirring and his eye-fire flares; he shudders), the rip (the skull lifts off
the neck, goes up overhead, then down into his left hand), bats pour out of the open neck. While they're out he is
headless, carrying the head by its crown at his side (stand + his four attack frames, headless). Ending 1: the bats swarm
back in and he sets the head back on (eye-fire flashes white as it settles). Ending 2: he fights on carrying it.
The bat: 9x6, front-on (both eyes, two ear points, wide wings with a scalloped trailing edge), a 4-frame flap; the same
bat is the crypt bat mob (red eyes) and the King's swarm (violet eyes, his eye-fire).

Run:  python3 tools/king_bats_draft.py         -> js/data/king_fx.js (KING_FX) + out/king_fx_sheet.png (contact sheet)
      python3 tools/king_bats_draft.py --gif   -> also the bat close-up clip docs/media/clips/v0.268-king-bat-flap.gif
"""
import json, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def load():
    s = open(os.path.join(ROOT, 'js/data/sprites.js')).read()
    king = json.loads(re.search(r'\n  king:(\[.*?\]),?\n', s).group(1))
    pal = json.loads(re.search(r'\n  king:(\{.*?\}),?\n', s).group(1))
    i = s.index('const MOB_POSES='); j = s.index('\n', i)
    poses = json.loads(s[i + len('const MOB_POSES='):j].rstrip(';'))['boss1']
    return king, pal, poses

# A frame = dict {(x, y): char} in the standing picture's coordinates (x 0-23, y 0-28, ground row 28); it may reach
# outside that box (the head carried at his side), and to_rows() works out ax/by so the body stays put.
def grid(rows, ox=0, oy=0):
    return {(x + ox, y + oy): c for y, r in enumerate(rows) for x, c in enumerate(r) if c != '.'}

def to_rows(F):
    xs = [p[0] for p in F]; ys = [p[1] for p in F]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    rows = [''.join(F.get((x, y), '.') for x in range(x0, x1 + 1)) for y in range(y0, y1 + 1)]
    return {'rows': rows, 'ax': 12 - x0, 'by': y1 - 28}

def outline(F, pts):
    """Black outline round newly drawn pixels, only on empty spots."""
    for (x, y) in pts:
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            q = (x + dx, y + dy)
            if q not in F: F[q] = 'k'

def paint(F, pix, ol=True):
    """pix: list of (x, y, char). Paints over, then outlines."""
    for x, y, c in pix: F[(x, y)] = c
    if ol: outline(F, [(x, y) for x, y, c in pix])

HEAD_BOX = (5, 0, 17, 9)  # skull + crown in the standing picture (cols 5-17, rows 0-9)
SWORD = set('gGl')

def head_of(king):
    return {(x, y): king[y][x] for y in range(0, 10) for x in range(5, 18) if king[y][x] != '.'}

def remove_head(F, oy=0, keep_sword=True):
    for y in range(oy, oy + 10):
        for x in range(5, 18):
            if (x, y) in F and not (keep_sword and F[(x, y)] in SWORD): del F[(x, y)]

def stump(F, oy=0, lit='V'):
    """The open neck where the head was: the collar's top line closes over, a short neck bone pokes up, its hollow top
    glowing violet (the bats are in there)."""
    for x in range(8, 15): F[(x, oy + 10)] = 'k'
    paint(F, [(10, oy + 10, 'b'), (11, oy + 10, 'W'), (12, oy + 10, 'b'), (11, oy + 9, 'W')], ol=False)
    F[(10, oy + 9)] = 'k'; F[(12, oy + 9)] = 'k'; F[(11, oy + 8)] = lit
    F[(10, oy + 8)] = 'k'; F[(12, oy + 8)] = 'k'; F[(11, oy + 7)] = 'k'

def put_head(F, H, dx, dy, eyes=None):
    for (x, y), c in H.items():
        if eyes and c in 'eE': c = eyes[c]
        F[(x + dx, y + dy)] = c

# Ribcage gaps (the dark rows between his ribs) that glow while the bats stir inside.
RIB_GAPS = [(x, 15) for x in range(6, 14)] + [(x, 17) for x in range(6, 15)] + [(x, 19) for x in range(7, 11)] + [(x, 19) for x in range(12, 14)] + [(x, 22) for x in range(8, 14)]

def rib_glow(F, level, phase=0):
    """level 1: dim violet in every other gap pixel; 2: full; 3: full + bright flecks (wings) moving with phase."""
    for i, (x, y) in enumerate(RIB_GAPS):
        if F.get((x, y)) != 'k': continue
        if level == 1 and (i + phase) % 2: continue
        F[(x, y)] = 'V' if level >= 3 and (i + phase) % 3 == 0 else 'v'

def free_sword_hand(F):
    """His right hand leaves the hilt; the sword stays planted point-down where it stands."""
    F[(19, 13)] = 'k'; F[(18, 14)] = 'Q'; F[(19, 14)] = 'k'; F[(18, 15)] = 'k'

# Arms (bone, 1 px, outlined). Shoulders at the collar's ends (3,11) and (19,11).
def seg(a, b):
    (x0, y0), (x1, y1) = a, b; n = max(abs(x1 - x0), abs(y1 - y0)) or 1
    return [(round(x0 + (x1 - x0) * i / n), round(y0 + (y1 - y0) * i / n)) for i in range(n + 1)]

def arm(F, pts, grip=None):
    """A bone arm along the points (shoulder, elbow, hand), 1 px, light and dark bone in turn, outlined; grip = the
    finger pixels that close over what the hand holds (drawn over it)."""
    path = []
    for a, b in zip(pts, pts[1:]): path += [q for q in seg(a, b) if q not in path]
    pix = [(x, y, 'W' if i % 3 else 'w') for i, (x, y) in enumerate(path)] + [(x, y, 'W') for x, y in (grip or [])]
    paint(F, pix)

def arms_reach(F):  # half raised, elbows out, hands coming up beside the jaw
    arm(F, [(3, 10), (1, 9), (3, 7)]); arm(F, [(19, 10), (21, 9), (19, 7)])

def arms_grip(F, dy=0):  # elbows out, hands on the sides of the skull, fingers over its edge
    arm(F, [(3, 10), (1, 8 + min(0, dy // 2)), (4, 6 + dy)], [(5, 6 + dy), (5, 7 + dy)])
    arm(F, [(19, 10), (21, 8 + min(0, dy // 2)), (18, 6 + dy)], [(17, 6 + dy), (17, 7 + dy)])

def arms_up(F, top):  # both arms up, elbows a little out, hands holding the skull's sides at row top
    mid = (10 + top) // 2
    arm(F, [(3, 10), (2, mid), (4, top)], [(5, top), (5, top + 1)]); arm(F, [(19, 10), (20, mid), (18, top)], [(17, top), (17, top + 1)])

# Carrying: his left arm hangs down outside the cloak, the hand round the crown's points; the head hangs beside his
# knee, eye-fire still burning. Head drawn at dx=-11 (cols -6..6), crown top at row 15.
CARRY_DX, CARRY_DY = -13, 14
def arm_carry(F, oy=0, dx=CARRY_DX, dy=CARRY_DY):
    hx = 11 + dx  # the crown's middle point (col 11 in the head) = where the hand closes
    arm(F, [(3, oy + 10), (1, oy + 11), (hx + 1, oy + dy - 1)], [(hx, oy + dy - 1), (hx - 1, oy + dy - 1), (hx, oy + dy)])

def carried(base, H, oy=0, eyes=None, glow='V'):
    F = dict(base); remove_head(F, oy); stump(F, oy, glow)
    put_head(F, H, CARRY_DX, oy + CARRY_DY, eyes); arm_carry(F, oy)
    return F

def build():
    king, pal, poses = load()
    S = grid(king); H = head_of(king)
    FLARE = {'e': 'V', 'E': 'x'}   # eye-fire flaring (tell)
    WHITE = {'e': 'x', 'E': 'x'}   # the flash when the head goes back on
    out = {}
    # --- tell ---
    F = dict(S); free_sword_hand(F); arms_reach(F); rib_glow(F, 1); out['tell1'] = F
    for k, (lv, ph, sh) in enumerate([(2, 0, 0), (3, 1, 1), (3, 2, -1)]):  # grip, then shudder with the glow building
        F = dict(S); free_sword_hand(F); remove_head(F); put_head(F, H, 0, 0, FLARE); arms_grip(F); rib_glow(F, lv, ph)
        if sh: F = {(x + sh, y): c for (x, y), c in F.items() if not (c in SWORD or (x >= 19 and y >= 10 and c in 'yoYk' and False))}
        out['tell%d' % (k + 2)] = F
    # shaking moves the whole body a pixel, sword too: put the sword back where it was planted
    for k in ('tell3', 'tell4'):
        F = out[k]
        for (x, y), c in S.items():
            if c in SWORD or (x >= 19 and 10 <= y <= 15): F[(x, y)] = c
        free_sword_hand(F)
    # --- rip ---
    F = dict(S); free_sword_hand(F); remove_head(F); stump(F, 0, 'x'); put_head(F, H, 0, -4, FLARE); arms_grip(F, -4); rib_glow(F, 3, 0)
    for y in range(6, 9): F[(11, y)] = 'x' if y % 2 else 'V'  # the glowing thread between jaw and neck
    out['rip1'] = F
    F = dict(S); free_sword_hand(F); remove_head(F); stump(F, 0, 'x'); put_head(F, H, 0, -11, FLARE); arms_up(F, -6); rib_glow(F, 2, 1); out['rip2'] = F
    # rip3: on its way down to his left side (half way)
    F = dict(S); free_sword_hand(F); remove_head(F); stump(F, 0, 'x'); put_head(F, H, -9, 2, FLARE)
    arm(F, [(3, 10), (-1, 7), (1, 1)], [(2, 1), (3, 1), (2, 2)])
    rib_glow(F, 1, 0); out['rip3'] = F
    # --- headless, carrying the head ---
    out['carry'] = carried(S, H)
    out['carry2'] = carried(S, H, glow='v')  # the neck's glow flickers (and on the step frame)
    out['carrystep'] = carried(grid(json.loads(re.search(r'\n  kingstep:(\[.*?\]),?\n', open(os.path.join(ROOT, 'js/data/sprites.js')).read()).group(1))), H)
    # headless attack frames: his own four, head off, carried at his side
    offs = {'wind': 12, 'smear': 10, 'hit': 0, 'rec': 0}
    hpose = {}
    for n, oy in offs.items():
        P = poses[n]
        F = carried(grid(P['rows'], 0, -oy), H, 0)  # crown moved up to row 0: the body sits on the standing picture's rows
        r = to_rows(F); x0 = min(x for x, y in F); r['ax'] = P['ax'] - x0; hpose[n] = r
    # --- ending 1: head goes back on ---
    F = dict(S); free_sword_hand(F); remove_head(F); stump(F, 0, 'x'); put_head(F, H, 0, -8); arms_up(F, -3); out['on1'] = F
    F = dict(S); free_sword_hand(F); remove_head(F); put_head(F, H, 0, -2, WHITE); arms_grip(F, -2); out['on2'] = F
    F = dict(S); remove_head(F); put_head(F, H, 0, 0, WHITE); out['on3'] = F
    frames = {k: to_rows(v) for k, v in out.items()}
    # attack frames keep their own ax (the lunge lines up with his normal swing); shift by the frame's own anchor
    for n in offs: frames['h' + n] = hpose[n]
    kpal = dict(pal); kpal.update(poses['pal']); kpal.update({'v': '#6a3cc0', 'V': '#b48cff', 'x': '#f4ecff'})
    return frames, kpal, poses

# The bat: 9x6 front-on. d body, m wing skin, n wing bone (lighter edge), k outline, e eye (violet for the King's swarm,
# red for the crypt bat), f fang.
BAT = {
    'up':   ['k.......k', 'nk.k.k.kn', 'mnkdkdknm', 'kmkedekmk', '.kkdddkk.', '...kfk...'],
    'mid':  ['...k.k...', 'kk.kdk.kk', 'nmkedekmn', 'kmmdddmmk', '.kmkfkmk.', '..k...k..'],
    'flat': ['...k.k...', '.k.kdk.k.', 'knnedennk', 'kmmdddmmk', 'k.mkfkm.k', '..k...k..'],
    'down': ['...k.k...', '...kdk...', '.kkedekk.', 'knmdddmnk', 'kmmkfkmmk', '.k.k.k.k.'],
}
BAT_CYCLE = ['up', 'mid', 'flat', 'down', 'flat', 'mid']  # a flap loop: down-stroke and back up
BAT_T = 0.06  # seconds per flap frame (about 2.8 flaps a second, a fast flutter)
BAT_PAL = {'k': '#0b0a0f', 'd': '#2a2034', 'm': '#4a3660', 'n': '#7a62a0', 'f': '#e8e0d0'}
BAT_EYES = {'swarm': '#d8b8ff', 'crypt': '#ff3b30'}

def write_js(frames, kpal):
    data = {'king': {'pal': kpal, 'f': frames,
                     't': {'tell': [0.22, 1.1], 'rip': [0.12, 0.2, 0.14], 'out': 3.2, 'on': [0.18, 0.16, 0.34]}},
            'bat': {'pal': BAT_PAL, 'eyes': BAT_EYES, 'f': BAT, 'cycle': BAT_CYCLE, 't': BAT_T}}
    js = ("// The Skeleton King's head-off, bats-out move and the bat (DRAFT, Art card S, Nov 29; tools/king_bats_draft.py).\n"
          "// Numbers only: pixel grids (one character per pixel) for js/kinghead.js; ax = the column under his middle, by = rows below the ground.\n"
          "'use strict';\nconst KING_FX=" + json.dumps(data, separators=(',', ':')) + ";\n")
    open(os.path.join(ROOT, 'js/data/king_fx.js'), 'w').write(js)

def sheet(frames, kpal, path, scale=4):
    from PIL import Image, ImageDraw
    def rgb(h): return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
    items = list(frames.items()) + [('bat_' + k, {'rows': v, 'ax': 4, 'by': 0}) for k, v in BAT.items()]
    W = sum(max(len(f['rows'][0]), 10) + 3 for _, f in items); Hh = max(len(f['rows']) for _, f in items) + 8
    im = Image.new('RGB', (W, Hh), (150, 140, 120)); x = 1
    for name, f in items:
        p = dict(BAT_PAL, e=BAT_EYES['swarm']) if name.startswith('bat_') else kpal
        h = len(f['rows'])
        for yy, r in enumerate(f['rows']):
            for xx, c in enumerate(r):
                if c != '.': im.putpixel((x + xx, Hh - 6 - h + yy + f['by']), rgb(p[c]))
        x += max(len(f['rows'][0]), 10) + 3
    im = im.resize((W * scale, Hh * scale), Image.NEAREST)
    os.makedirs(os.path.dirname(path), exist_ok=True); im.save(path)
    print('sheet', path, [n for n, _ in items])

def bat_gif(path, scale=8):
    """Close-up: the swarm bat (violet eyes) and the crypt bat (red eyes) flapping side by side, hovering with a little
    bob, on the crypt floor colour. True speed (BAT_T per frame)."""
    from PIL import Image
    def rgb(h): return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
    W, Hh = 32, 16; frames = []
    for i in range(len(BAT_CYCLE) * 4):
        im = Image.new('RGB', (W, Hh), (74, 66, 58))
        for b, (kind, bx) in enumerate([('swarm', 3), ('crypt', 19)]):
            rows = BAT[BAT_CYCLE[(i + b * 2) % len(BAT_CYCLE)]]; bob = [0, 0, 1, 1, 1, 0][(i // 2 + b) % 6]
            for x in range(bx + 1, bx + 8):  # its shadow on the floor
                im.putpixel((x, 13), (50, 44, 40))
            p = dict(BAT_PAL, e=BAT_EYES[kind])
            for yy, r in enumerate(rows):
                for xx, c in enumerate(r):
                    if c != '.': im.putpixel((bx + xx, 3 + bob + yy), rgb(p[c]))
        frames.append(im.resize((W * scale, Hh * scale), Image.NEAREST).quantize(colors=255, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE))
    frames[0].save(path, save_all=True, append_images=frames[1:], duration=round(BAT_T * 1000), loop=0, disposal=1)
    print('gif', path, len(frames))

if __name__ == '__main__':
    frames, kpal, _ = build()
    write_js(frames, kpal)
    sheet(frames, kpal, os.path.join(ROOT, 'out/king_fx_sheet.png'))
    if '--gif' in sys.argv: bat_gif(os.path.join(ROOT, 'docs/media/clips/v0.268-king-bat-flap.gif'))
