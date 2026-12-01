"""Brother Malrec pass: his death (Art 2 lane, v0.285 DRAFT, not wired into the game), drawn pixel by pixel on the new base body.
The beat, about 2.4 s: the killing blow rocks him back; he sags, the staff slips from his hand and he drops to his knees
(one hand on the floor); the staff topples and the lantern slips off its crook, hits the floor on its side and the
candle gutters out. Then the thing inside him wakes: the red glow under his eyes and both ember gems flare, and a small
dark ember-eyed wisp with two horn points tears up out of his hood and flees up and away (a hint of the Mire's demon,
Zone 2's boss: small and quick, not a reveal). With it gone his eyes and gems go dark, his hood drops to his chest and
he folds down into an empty heap of robes, the dead lantern smoking beside it. The heap lies where it fell.
No white flash: the brightest moment is the ember flare, using the same reds and golds as his idle.
References looked at first (owner rule): "pixel boss death animation", "pixel cultist death", "video game possessed
priest death / demon leaving body", photos of an empty cloak on the ground and a tipped-over candle lantern. What reads:
the kneel (a sudden drop in height), the dark shape leaving upward with two lit eyes, and the heap with the hood's gold
tip still showing.
Outputs: tools/malrec/death.json (palette, t list, frames {rows, ax, by} like BOSS_FX.deaths / MOB_POSES._deaths, so it
can be dropped in as MOB_DEATH_IMG.malrec later) and docs/media/clips/v0.288-malrec-death-new.gif (x6, true timings,
final pose held about 1 s before it loops). PNG frames for checking go to out/malrec_death/ (not committed).
Run from the repo root: python3 tools/malrec_pass_death.py"""
import json, math, os, sys
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import malrec_pass_base as base  # the body, palette, floor and GIF writer (phase 1)

ROOT = base.ROOT
OUT = os.path.join(ROOT, 'tools', 'malrec')
CLIPS = os.path.join(ROOT, 'docs', 'media', 'clips')
PNG = os.path.join(ROOT, 'out', 'malrec_death')

# His palette plus the wisp's smoke (q dark, Q its lit edge) and the lantern's smoke (u, U).
PAL = dict(base.PAL)
PAL.update({"q": "#2c1420", "Q": "#4e2030", "u": "#8a8690", "U": "#5e5a64"})

STAND = base.STAND
CW, CH = 54, 48          # canvas: room above for the wisp, room to the right for the fallen staff
OX, OY = 2, 11           # where the 31x31 body grid sits: its feet row (30) lands on canvas row 41
FEET = OY + 30           # canvas row of his feet outline
AX, BY = OX + 11, 6      # anchor: column under the middle of his body; the bottom 2 rows hang below his feet line


def blank():
    return [['.'] * CW for _ in range(CH)]


def stamp(g, rows, x, y):
    """Paste a sprite ('.' is see-through) with its top-left at canvas (x, y)."""
    for j, r in enumerate(rows):
        for i, ch in enumerate(r):
            if ch != '.' and 0 <= y + j < CH and 0 <= x + i < CW: g[y + j][x + i] = ch


def put(g, x, y, ch):
    if 0 <= y < CH and 0 <= x < CW: g[y][x] = ch


def recolor(rows, mp, cols=None):
    return [''.join(mp.get(c, c) if (cols is None or cols[0] <= i <= cols[1]) else c for i, c in enumerate(r)) for r in rows]


# ---------- the body without its staff ----------
def body_only(rows):
    """Stand with the staff and lantern removed; the fist (rows 15-17, cols 22-25) stays, now empty-handed."""
    out = []
    for j, r in enumerate(rows):
        if 15 <= j <= 17: out.append(r[:22] + (r[22:26].replace('s', 'w') if j < 17 else 'kkk.') + '.' * 5)
        else: out.append(r[:23] + '.' * 8)
    return out


BODY = body_only(STAND)


def shift_rows(rows, r0, r1, dx, dy, c0=0, c1=21):
    """Move the block rows r0..r1, cols c0..c1 by (dx, dy); what it uncovers keeps the row below (no holes)."""
    g = [list(r) for r in rows]
    block = [[rows[r][c] for c in range(c0, c1 + 1)] for r in range(r0, r1 + 1)]
    for r in range(r0, r1 + 1):
        for c in range(c0, c1 + 1): g[r][c] = '.'
    for j, br in enumerate(block):
        for i, ch in enumerate(br):
            if ch != '.':
                y, x = r0 + j + dy, c0 + i + dx
                if 0 <= y < len(g) and 0 <= x < len(g[0]): g[y][x] = ch
    return [''.join(r) for r in g]


def eyes(rows, lvl):
    """lvl 0 dark (eyes and glow gone), 1 normal, 2 flare (eyes E, glow X), 3 hot (glow X spreads under the eyes)."""
    if lvl == 1: return rows
    if lvl == 0: return _dark(rows)
    mp = {'e': 'E', 'H': 'X'}
    out = recolor(rows, mp, (0, 21))
    if lvl == 3:  # the glow bleeds sideways in the face shadow
        g = [list(r) for r in out]
        for j, r in enumerate(out):
            for i, ch in enumerate(r[:22]):
                if ch == 'X' and j < 14:
                    for di in (-1, 1):
                        if g[j][i + di] == 'h': g[j][i + di] = 'x'
        out = [''.join(r) for r in g]
    return out


def _dark(rows):
    """Eyes and demon glow out: only the face's shadow is left (rows 0-12 so the gems are handled apart)."""
    return [recolor([r], {'e': 'h', 'H': 'h', 'E': 'h'}, (0, 21))[0] if j <= 12 else r for j, r in enumerate(rows)]


def dead(rows):
    """The demon has gone: eyes and glow fade to the face's shadow, both gems go dull red (body columns only)."""
    return recolor(rows, {'e': 'h', 'E': 'h', 'H': 'h', 'x': 'h', 'X': 'r'}, (0, 21))


def gems(rows, lvl, gpos):
    """The two ember gems: 1 normal (X), 2 flare (X with an ember cross), 0 dead (o, dull gold-brown)."""
    g = [list(r) for r in rows]
    for (c, r) in gpos:
        if lvl == 0: g[r][c] = 'r'
        elif lvl == 2:
            g[r][c] = 'X'
            for dc, dr in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                if g[r + dr][c + dc] in 'yYRr': g[r + dr][c + dc] = 'f'
    return [''.join(r) for r in g]


# Kneeling: the robe's middle folds away (rows 19-21, 23-25 go), so he drops 6 px; the hem spreads on the floor, the head
# bows (hood rows down 1 and forward 1) and his free hand is pressed flat on the floor in front of him.
def kneel_body(bow=1):
    rows = BODY[:19] + [BODY[22]] + BODY[26:]
    rows = [r[:22].ljust(31, '.') if 15 <= j <= 17 else r for j, r in enumerate(rows)]   # fist leaves the shaft spot
    rows = [r[:22] + ('k' if j in (15, 16) else '.') + r[23:] if 15 <= j <= 16 else r for j, r in enumerate(rows)]
    pad = ['.' * 31] * 6
    rows = pad + rows                                     # 31 tall again, feet on the same row
    g = [list(r) for r in rows]
    # hem spreads: one more pixel out at the back and front on the bottom three rows
    for r in (27, 28, 29):
        line = ''.join(g[r]); a = len(line) - len(line.lstrip('.')); b = len(line.rstrip('.')) - 1
        if a > 0: g[r][a - 1] = 'k'; g[r][a] = 'b' if r < 29 else 'k'
        g[r][b + 1] = 'k'; g[r][b] = {27: 'y', 28: 'b', 29: 'b'}[r]
    g[30] = list('.' + 'k' * 24 + '.' * 6)
    rows = [''.join(r) for r in g]
    # the hand on the floor in front: a pale fist at the hem's front edge
    rows = [list(r) for r in rows]
    for (c, r, ch) in [(23, 26, 'k'), (24, 26, 'k'), (22, 27, 'k'), (23, 27, 'w'), (24, 27, 'w'), (25, 27, 'k'),
                       (22, 28, 'v'), (23, 28, 'w'), (24, 28, 'v'), (25, 28, 'k'), (23, 29, 'k'), (24, 29, 'k')]:
        rows[r][c] = ch
    rows = [''.join(r) for r in rows]
    if bow: rows = shift_rows(rows, 0, 17, bow, bow if bow < 2 else 2, 0, 21)
    return rows


KNEEL = kneel_body(1)
# gem spots: stand (12,13),(12,22); kneel: clasp moved down 6 (+bow 1 right, 1 down), stole gem now on row 25
KG = [(13, 20), (12, 25)]
SG = [(12, 13), (12, 22)]

# Head dropped to the chest (the possession has left): hood rows sink 3 more and lean 2 forward, cutting off the mantle top.
SLUMP = shift_rows(kneel_body(0), 0, 18, 2, 4, 0, 21)

# ---------- the heap of robes (drawn by hand, 31 wide grid like the body; feet row 30) ----------
PILE = [r.ljust(31, '.') for r in ["."] * 16 + [
    "..kk",                             # 16 the hood's point, flopped back
    ".kYyk",                            # 17 its gold tip
    ".kyBBkk",                          # 18
    "..kLBBBkkkkk",                     # 19
    "...kLBBBBBByykk",                  # 20
    "...kLBBBByhhhhyk",                 # 21 the hood's opening: gold rim round an empty dark hole
    "..kLLBBByhhhhhhyk..kkk",           # 22
    ".kLLLBBByhhhhhhykkkLLLkk",         # 23 the mantle slumped over the right
    ".kLoooBBByhhhhykLLLBBBBkk",        # 24
    "kLBoBoBBBByyyykBBBByryBBBk",       # 25 the clasp gem, dead
    "kbBBoBBBBBBBBBBBBByRYRyBbbk",      # 26 the red vestment and gold stole spilling out
    "kbyyyyyyyyyyyRRRRRRRYRRRRbbk",     # 27 the mantle's gold hem
    "kyyyyyyyyyyyyyyyyyyyyyyyyyyk",     # 28 the robe's gold band, spread flat
    "kbRRRRRRRRRRRRRRRRRRRRRRRbbk",     # 29
    ".kkkkkkkkkkkkkkkkkkkkkkkkkk",      # 30
]]
# halfway down: kneeling body crushed down onto itself (a pile with the slumped hood still sitting up)
HALF = shift_rows(SLUMP, 0, 22, 0, 4, 0, 23)


# ---------- the staff, drawn at any angle (pivots on its foot; leans forward = to the right) ----------
def staff_pts(fx, fy, ang, length=29, phi=42):
    """Shaft and crook pixels for a staff whose foot is at canvas (fx, fy), tipped ang degrees from upright (90 = lying),
    falling away from the camera at phi degrees off the facing direction; depth on the floor is squashed to 0.55
    (the 3/4 view), so a lying staff runs up and to the right instead of straight across."""
    a, p = math.radians(ang), math.radians(phi)
    dx, dy = math.sin(a) * math.cos(p), -math.cos(a) - math.sin(a) * 0.55 * math.sin(p)
    n = math.hypot(dx, dy); dx, dy = dx / n, dy / n          # shaft direction on screen (per pixel of length)
    nx, ny = -dy, dx                                          # its right-hand side (where the crook curls)
    L = length * n
    def w(u, v): return (fx + dx * u + nx * v, fy + dy * u + ny * v)
    shaft = [w(u * 0.5, 0) for u in range(0, int(2 * L) + 1)]
    crook = [w(L + 0.6, 0.6), w(L + 1, 1.5), w(L + 1, 2.5), w(L + 0.5, 3.4), w(L - 0.4, 3.8), w(L - 1.2, 4)]
    tip = w(L - 1.6, 4)
    return shaft, crook, tip


def draw_staff(g, fx, fy, ang):
    shaft, crook, tip = staff_pts(fx, fy, ang)
    pts = {(round(x), round(y)) for x, y in shaft + crook}
    for (x, y) in pts:  # outline first
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            if (x + dx, y + dy) not in pts and (0 <= y + dy < CH and 0 <= x + dx < CW) and g[y + dy][x + dx] == '.': put(g, x + dx, y + dy, 'k')
    for (x, y) in pts: put(g, x, y, 's')
    for (x, y) in {(round(x), round(y)) for x, y in shaft[-14:] + crook}: put(g, x, y, 'S')  # the lit upper part, like the stand
    return (round(tip[0]), round(tip[1]))


# ---------- the lantern ----------
LANT = [r[26:31] for r in STAND[5:13]]          # cage, 5 wide x 8 tall (rows 5-12 of the stand)
CHAIN = ['..m..', '..m..']


def lant_flame(rows, st):
    """st: 'lit' as drawn, 'low' small flame, 'gut' one spark, 'out' dark, smoking."""
    if st == 'lit': return rows
    g = [list(r) for r in rows]
    for j in range(len(g)):
        for i in range(len(g[0])):
            if g[j][i] in 'fFW':
                g[j][i] = {'low': {'W': 'F', 'F': 'f', 'f': 'c'}, 'gut': {'W': 'f', 'F': 'c', 'f': 'c'}, 'out': {'W': 'b', 'F': 'b', 'f': 'b'}}[st][g[j][i]]
    return [''.join(r) for r in g]


def lant_tipped(st):
    """The lantern lying on its side on the floor, top toward the left (rotated a quarter turn), 8 wide x 5 tall."""
    rows = lant_flame(LANT, st)
    return [''.join(rows[len(rows) - 1 - j][i] for j in range(len(rows))) for i in range(len(rows[0]))][::-1]


# ---------- the wisp (the lesser demon's shadow): tiny, two horn points, two ember eyes ----------
WISP_TEAR = [   # stretched, still tied to his face
    "k...k",
    "xk.kx",
    "kqqqk",
    "kXqXk",
    ".kqk.",
    ".kqk.",
    "..q..",
    "..x..",
    "..q..",
    "..x..",
    "..q..",
]
WISP = [
    ".k...k.",
    "kxk.kxk",
    "kqkkkqk",
    "kqQqQqk",
    "kqXqXqk",
    ".kqqqk.",
    "..kqk..",
    "...x...",
    "...q...",
]
WISP_FAR = [
    "k...k",
    "xk.kx",
    "kqqqk",
    "kXqXk",
    ".kqk.",
    "..x..",
]
WISP_GONE = ["x..", "...", "..x"]


# ---------- the frames ----------
FOOT = (OX + 24, FEET)          # the staff's foot, where it stands in the stand pose


def frame(body, bx=0, by=0, staff=None, lantern=None, wisp=None, extra=()):
    g = blank()
    stamp(g, body, OX + bx, OY + by)
    tip = None
    if staff is not None:
        tip = draw_staff(g, staff[0], staff[1], staff[2])
    if lantern is not None:
        kind, st, pos = lantern
        if kind == 'hang':                    # hangs straight down from the crook tip on its chain
            x, y = tip; stamp(g, CHAIN, x - 2, y + 1); stamp(g, lant_flame(LANT, st), x - 2, y + 3)
        elif kind == 'fall':
            stamp(g, lant_flame(LANT, st), pos[0], pos[1])
        else:
            stamp(g, lant_tipped(st), pos[0], pos[1])
    if wisp is not None: stamp(g, wisp[0], wisp[1], wisp[2])
    for (x, y, ch) in extra: put(g, x, y, ch)
    return [''.join(r) for r in g]


LAND = (OX + 28, FEET + 1)       # where the lantern comes to rest, tipped over, beside him
SMOKE1 = [(LAND[0] + 2, LAND[1] - 1, 'u')]
SMOKE2 = [(LAND[0] + 2, LAND[1] - 3, 'U'), (LAND[0] + 3, LAND[1] - 2, 'u')]
SMOKE3 = [(LAND[0] + 3, LAND[1] - 5, 'U'), (LAND[0] + 2, LAND[1] - 4, 'U')]
SMOKE4 = [(LAND[0] + 2, LAND[1] - 7, 'U')]

recoil = eyes(shift_rows(STAND, 0, 12, -1, 0), 1)                       # rocked back: hood snaps back, eyes flare
sag = eyes(shift_rows(BODY, 0, 14, 1, 1), 1)                            # sags forward, the hand opening
kneel_drop = eyes(kneel_body(0), 1)
kneel = eyes(KNEEL, 1)
flare = gems(eyes(KNEEL, 3), 2, KG)
dark = dead(KNEEL)
slump = dead(SLUMP)

# The wisp leaves from the face (kneeling face centre is about canvas col OX+12, row OY+16).
FX, FY = OX + 12, OY + 16

FRAMES = [
    # 0  the blow lands: rocked back, eyes flare; staff and lantern still in his grip, flame jolts
    frame(recoil, staff=(FOOT[0], FOOT[1], 0), lantern=('hang', 'lit', None)),
    # 1  sags forward, the staff slipping from his hand
    frame(sag, staff=(FOOT[0], FOOT[1], 12), lantern=('hang', 'low', None)),
    # 2  drops to his knees; the staff topples further
    frame(kneel_drop, staff=(FOOT[0], FOOT[1], 36), lantern=('hang', 'low', None)),
    # 3  knees land; the lantern slips off the crook
    frame(kneel, staff=(FOOT[0], FOOT[1], 62), lantern=('fall', 'gut', (OX + 29, FEET - 8))),
    # 4  the staff hits the floor, the lantern lands on its side and gutters; the glow under his eyes wakes
    frame(eyes(KNEEL, 2), staff=(FOOT[0], FOOT[1], 90), lantern=('tip', 'gut', LAND)),
    # 5  the flare: glow and gems blaze; the dark thing tears up out of his hood
    frame(flare, staff=(FOOT[0], FOOT[1], 90), lantern=('tip', 'out', LAND), wisp=(WISP_TEAR, FX - 2, FY - 13), extra=SMOKE1),
    # 6  it pulls free above him
    frame(gems(eyes(KNEEL, 2), 2, KG), staff=(FOOT[0], FOOT[1], 90), lantern=('tip', 'out', LAND), wisp=(WISP, FX - 5, FY - 19), extra=SMOKE2),
    # 7  it flees up and back; his eyes and gems go dark
    frame(dark, staff=(FOOT[0], FOOT[1], 90), lantern=('tip', 'out', LAND), wisp=(WISP_FAR, FX - 9, FY - 25), extra=SMOKE3),
    # 8  gone (two embers left); his head drops to his chest
    frame(slump, staff=(FOOT[0], FOOT[1], 90), lantern=('tip', 'out', LAND), wisp=(WISP_GONE, FX - 11, FY - 27), extra=SMOKE4),
    # 9  he folds down
    frame(dead(HALF), staff=(FOOT[0], FOOT[1], 90), lantern=('tip', 'out', LAND)),
    # 10 an empty heap of robes, the dead lantern beside it (lies there)
    frame(PILE, staff=(FOOT[0], FOOT[1], 90), lantern=('tip', 'out', LAND)),
]
T = [0.14, 0.16, 0.12, 0.16, 0.16, 0.22, 0.16, 0.16, 0.16, 0.14, 0.5]
HOLD = 1.0   # the heap lies there (the gif holds the final pose this long before looping)


def to_rgb(rows):
    bg = base.floor(CW, CH)
    base.shadow(bg, OX + 11, FEET, 11)
    if rows is not None and any(rows[LAND[1] + 2][LAND[0]:LAND[0] + 8].count(c) for c in 'cC'): base.shadow(bg, LAND[0] + 4, LAND[1] + 4, 4)
    im = base.to_img(rows, PAL)
    bg.paste(im, (0, 0), im)
    return bg


def main():
    os.makedirs(OUT, exist_ok=True); os.makedirs(PNG, exist_ok=True)
    for f in FRAMES: assert len(f) == CH and all(len(r) == CW for r in f)
    used = sorted({ch for f in FRAMES for r in f for ch in r} - {'.'})
    pal = {k: PAL[k] for k in used}
    data = {"t": T, "hold": HOLD, "fade": 0, "pal": pal,
            "f": [{"rows": f, "ax": AX, "by": BY} for f in FRAMES],
            "note": "Malrec's death (v0.285 draft). Same shape as MOB_POSES._deaths entries. The heap should stay (no fade) "
                    "until the finale; fade 0 here means 'not decided', the wiring decides. Length " + str(round(sum(T), 2)) + " s."}
    json.dump(data, open(os.path.join(OUT, 'death.json'), 'w'), indent=1)
    imgs = [to_rgb(f) for f in FRAMES]
    for i, im in enumerate(imgs): im.resize((CW * 6, CH * 6), Image.NEAREST).save(os.path.join(PNG, 'f%02d.png' % i))
    base.save_gif(imgs, T[:-1] + [T[-1] + HOLD], os.path.join(CLIPS, 'v0.288-malrec-death-new.gif'))
    # a contact sheet of every frame at x4 for quick checking
    s = 4; sheet = Image.new('RGB', (CW * s * 6, CH * s * 2), (0, 0, 0))
    for i, im in enumerate(imgs): sheet.paste(im.resize((CW * s, CH * s), Image.NEAREST), ((i % 6) * CW * s, (i // 6) * CH * s))
    sheet.save(os.path.join(PNG, 'sheet.png'))
    print('death:', len(FRAMES), 'frames,', round(sum(T), 2), 's + hold', HOLD, 's; canvas', CW, 'x', CH)


if __name__ == '__main__':
    main()
