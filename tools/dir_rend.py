"""Draft (Art, Dec 13): Old Scar's rend in every direction. Not in the game (js/ and tools/wolf_export.py untouched).

Today (js/data/sprites.js ROUND_FX.rend.oldscar, played by js/anim.js every third bite) the rend is his OLD side-only
picture: a lunge with the jaws open, then he clamps on and shakes (the whole wolf rocks 2 px back and forth), blood
dripping from the jaws to the ground, then he lets go with blood on his mouth. 7 frames, [0.06, 0.11, 0.08, 0.08,
0.08, 0.09, 0.17] s. Between his new 8-direction bites it flips side-on, so here it is redrawn on his approved bite
model (tools/dir_wolf3.py BITES['oldscar'] 'e' / 's' / 'n': same size, same body, same anchors, same marks) with the
same 7 beats and the same timings:
  0 lunge  (the approved smear: jaws wide, the near fore one step forward)
  1 clamp  (the approved hit: jaws clamped, the near fore planted a step forward), driving in
  2 shake  yank: the head a row up, the wolf rocks back a pixel, the first drop of blood leaves the jaw
  3 shake  head down, rocks forward, the drop half way down
  4 shake  yank again, rocks back, the drop hits the ground (a splat)
  5 hold   clamped, still
  6 let go (the approved rec: mouth closed, the fore back under him), blood on the lip
Front ('s', target below): the same beats, the shake is sideways (a head-toss rocking the whole wolf 1 px left / right),
the drops fall from the jaws down his chest between the front legs. Back ('n', target above): the mouth is out of
sight, so the shake throws a drop off the side of the muzzle each yank (left, right, left).
Left ('w'): HIS OWN drawings, not the right-facing ones mirrored (the dir_wolf3 OS_MARKS_MIRROR approach): we see his
LEFT side (good red eye, no flank scar, no blight), only the far ear's tip is gone (his right ear); then mirrored.
Owner rule kept from the wolf bites: the front foot steps forward (near fore in front of the far fore), no big kick.

References (Dec 13): "pixel wolf bite sprite" (Elthen's 2D wolf, Time Fantasy "Wolf Pack", LPC wolf, Pigrider's
animated wolf), "video game wolf attack animation" (OpenGameArt wolf monsters animated / winter wolf, Inugames' wolf
demo) and snarling-wolf photos (stock close-ups; Animal Diversity Web carnivore skulls). Taken: small game wolves sell
a bite with the HEAD (snap, then a hold and a sideways head shake), the body barely moves and the feet stay planted;
the shake reads at this size as a 1 px rock with the head bobbing, plus something flying off (blood drops); in photos
of a snarl what reads is the two big canines top and bottom with dark gums and a dark lip line between, the small
front teeth barely show (used for the teeth fix in dir_wolf3 / dir_greyfang3 too).

API: RENDS['oldscar'][dir] = [frame x7], dir in 'e', 'w', 's', 'n'; frame = {'rows': outlined rows, 'ox': px, 'by': 0}.
  ox: the shake, added to the bite's own placement (side 'e': left edge on the stand's left edge, as the side bites;
  'w': right edge on the stand's right edge; 's' / 'n': centred on the stand, as the front / back bites); + is to the
  right on screen. REND_T: seconds per frame (today's). REND_PAL: ns_wolves PALS['oldscar'] + 'R' (fresh blood, today's
  #8f2630); 'r' is the dark blood (#7a1a22, already in his palette). Blood drops are bare pixels (no outline), as today.
python3 tools/dir_rend.py -> /tmp/wp/rend/rend-oldscar.gif (side | left | front | back, 6x, true timing) + strip PNG."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ns_wolves as W
import dir_wolf3 as D

MOB = 'oldscar'
REND_T = [0.06, 0.11, 0.08, 0.08, 0.08, 0.09, 0.17]   # today's (ROUND_FX.rend.oldscar.t)
REND_PAL = dict(W.PALS[MOB], R='#8f2630')

# ---------------------------------------------------------------------------------------------------------------------
# SIDE: the approved side bite (dir_wolf3.side_bite) rebuilt as FILL, so the left-facing frames can get his left-side
# marks before the outline. The legs are the approved bite legs.
# ---------------------------------------------------------------------------------------------------------------------
def _col(x, top, foot): return [(x, y) for y in range(top, foot + 1)]
REACH = [('D', _col(6, 10, 14)), ('D', _col(15, 10, 14)), ('aD', _col(8, 10, 14)),
         ('aD', [(17, 10), (18, 11), (19, 12), (20, 13)])]
BRACE = [('D', _col(6, 10, 14)), ('D', _col(15, 10, 14)), ('aD', _col(8, 10, 14)),
         ('aD', [(17, 10), (18, 11), (18, 12), (19, 13), (19, 14)])]
BACK = [('D', _col(6, 10, 14)), ('D', _col(15, 10, 14)), ('aD', _col(8, 10, 14)),
        ('aD', [(17, 10), (17, 11), (18, 12), (18, 13), (18, 14)])]

def side_fill(head, hx, hy, legs, tail, view):
    """The fill of dir_wolf3.side_bite (body_dy 0) with Old Scar's marks for view 'e' (his right side: milky eye,
    scars, near ear notched) or 'w' (his left side, drawn facing right before the mirror: only the far ear notched)."""
    g = [list(r.ljust(D.BW, '.')) for r in D.E_BODY] + [['.'] * D.BW for _ in range(15 - len(D.E_BODY))]
    ty = 0 if tail is D.E_TAILS[0] else 4
    for y, row in enumerate(tail):
        for x, c in enumerate(row):
            if c != '.' and g[ty + y][x] == '.': g[ty + y][x] = c
    for cs, pts in legs:
        for j, (x, y) in enumerate(pts):
            for i, c in enumerate(cs):
                g[y][x + i] = ('a' if len(cs) == 2 else 'd') if j == len(pts) - 1 else c
    for y, row in enumerate(head):
        for x, c in enumerate(row):
            if c != '.': g[hy + y][hx + x] = c
    rows = D._os([''.join(r) for r in g])
    closed = head is D.E_HEAD_CLOSED
    if view == 'e':
        m = {(hx + 7, hy + 4): 'G', (hx + 6, hy + 3): 'S', (hx + 8, hy + 5): 'S'}
        m[(hx + 6, hy) if closed else (hx + 6, hy + 2)] = '.'
        for x, y in ((10, 4), (11, 5), (12, 5), (13, 6)): m[(x, y)] = 'S'
    else:   # far ear = his right ear: its tip gone (as OS_MARKS_MIRROR 'w')
        m = {(hx + 5, hy) if closed else (hx + 3, hy + 2): '.'}
    return W.mark(rows, m)

def bare(rows, drops):
    """Blood drops on empty pixels after the outline (no outline round them, as today's rend)."""
    g = [list(r) for r in rows]
    for (x, y), c in drops.items():
        if g[y][x] == '.': g[y][x] = c
    return [''.join(r) for r in g]

def side_frames(view):
    """7 frames facing right; 'w' gets its left-side marks and is mirrored. Drops in outlined coords (fill + 1)."""
    S = D.E_TAILS[0]; ST = D.E_TAIL_STREAM
    beats = [   # head, hx, hy, legs, tail, ox, drops (outlined coords, facing right)
        (D.E_HEAD_OPEN, 18, 0, REACH, ST, 0, {}),                                   # 0 lunge
        (D.E_HEAD_CLAMP, 18, 1, BRACE, ST, 1, {}),                                  # 1 clamp, driving in
        (D.E_HEAD_CLAMP, 18, 0, BRACE, ST, -1, {(28, 11): 'R'}),                    # 2 yank up: the first drop
        (D.E_HEAD_CLAMP, 18, 1, BRACE, ST, 1, {(28, 13): 'R'}),                     # 3 head down: the drop falls
        (D.E_HEAD_CLAMP, 18, 0, BRACE, ST, -1, {(28, 11): 'R', (27, 15): 'r', (28, 15): 'R', (29, 15): 'r'}),  # 4 splat
        (D.E_HEAD_CLAMP, 18, 1, BRACE, ST, 0, {(27, 15): 'r', (28, 15): 'r'}),     # 5 hold
        (D.E_HEAD_CLOSED, 17, 0, BACK, S, 0, {}),                                   # 6 let go
    ]
    out = []
    for i, (head, hx, hy, legs, tail, ox, drops) in enumerate(beats):
        fill = side_fill(head, hx, hy, legs, tail, view)
        if i == 6: fill = W.mark(fill, {(hx + 9, 6): 'R', (hx + 10, 7): 'r'})      # blood on the lip
        rows = W.outline(fill)
        if view == 'e' and i in (0, 1, 6):   # the approved bites, pixel for pixel (apart from the lip blood)
            ref = D.BITES[MOB]['e'][('smear', 'hit', 'rec')[(0, 1, 6).index(i)]]
            assert i == 6 or rows == ref, 'side rend frame %d drifted from the approved bite' % i
        rows = bare(rows, drops)
        if view == 'w': rows, ox = [r[::-1] for r in rows], -ox
        out.append({'rows': rows, 'ox': ox, 'by': 0})
    return out

# ---------------------------------------------------------------------------------------------------------------------
# FRONT ('s', target below) and BACK ('n', target above): his approved front / back bites (marks included), the shake
# a 1 px sideways rock. Front drops (fill coords of the 13-wide bite, outlined + 1) run from the jaws down the chest.
# ---------------------------------------------------------------------------------------------------------------------
def _fb(rows, drops, marks=None):
    if marks: rows = W.mark(rows, marks)
    return bare(W.outline(rows), {(x + 1, y + 1): c for (x, y), c in drops.items()})

def front_frames():
    F = D.OS_FRONT
    hit = F['hit']   # jaws clamp rows 8-10, chest rows 11+, front paws on row 14
    return [
        {'rows': _fb(F['smear'], {}), 'ox': 0, 'by': 0},
        {'rows': _fb(hit, {}), 'ox': 0, 'by': 0},
        {'rows': _fb(hit, {}, {(6, 11): 'R'}), 'ox': -1, 'by': 0},                   # a drop on the chest under the jaw
        {'rows': _fb(hit, {(6, 13): 'R'}, {(6, 11): 'r'}), 'ox': 1, 'by': 0},         # falling between the front legs
        {'rows': _fb(hit, {(5, 14): 'r', (6, 14): 'R', (7, 14): 'r'}, {(6, 11): 'R'}), 'ox': -1, 'by': 0},  # splat, next drop
        {'rows': _fb(hit, {(5, 14): 'r', (6, 14): 'r'}, {(6, 11): 'r'}), 'ox': 0, 'by': 0},
        {'rows': _fb(F['rec'], {}, {(6, 9): 'R', (6, 10): 'r'}), 'ox': 0, 'by': 0},  # let go: blood on the chin
    ]

def back_frames():
    B = D.OS_BACK
    hit = B['hit']   # muzzle tip at the top (rows 0-1, cols 5-7)
    return [
        {'rows': _fb(B['smear'], {}), 'ox': 0, 'by': 0},
        {'rows': _fb(hit, {}), 'ox': 0, 'by': 0},
        {'rows': _fb(hit, {(3, 1): 'R'}), 'ox': -1, 'by': 0},                        # a drop flung off to the left
        {'rows': _fb(hit, {(2, 3): 'r', (9, 1): 'R'}), 'ox': 1, 'by': 0},            # ...falls; one flung right
        {'rows': _fb(hit, {(10, 3): 'r', (3, 1): 'R'}), 'ox': -1, 'by': 0},
        {'rows': _fb(hit, {}), 'ox': 0, 'by': 0},
        {'rows': _fb(B['rec'], {}), 'ox': 0, 'by': 0},
    ]

RENDS = {MOB: {'e': side_frames('e'), 'w': side_frames('w'), 's': front_frames(), 'n': back_frames()}}
for d, fr in RENDS[MOB].items():
    assert len(fr) == len(REND_T), d
    for f in fr:
        assert all(len(r) == len(f['rows'][0]) for r in f['rows']), d
        assert {c for r in f['rows'] for c in r} <= set(REND_PAL) | {'.'}, d

# ---------------------------------------------------------------------------------------------------------------------
# PREVIEW: side | left | front | back, each: stand 0.6 s -> the 7 rend frames at their true timings. Side frames sit on
# the stand's left edge (left: right edge), front / back centred, each + its ox shake; feet on one line. A grey post in
# front of each (where the target stands) so the lunge has something to land on.
# ---------------------------------------------------------------------------------------------------------------------
OUT = '/tmp/wp/rend'

def preview(path, scale=6):
    from PIL import Image
    V = D.VIEWS[MOB]
    cols = [('e', V['e']['stand']), ('w', V['w']['stand']), ('s', V['s']['stand']), ('n', V['n']['stand'])]
    cw = {'e': 40, 'w': 40, 's': 20, 'n': 20}
    gap = 6; H = 26; base = H - 4
    Wd = gap + sum(cw[d] + gap for d, _ in cols)
    seq = [None] + list(range(7)); durs = [600] + [int(t * 1000) for t in REND_T]
    frames = []
    for k in seq:
        im = Image.new('RGB', (Wd, H), W.GROUND); x = gap
        for d, stand in cols:
            sw = len(stand[0])
            if d in 'ew': sx = x + 1 if d == 'e' else x + cw[d] - sw - 1
            else: sx = x + (cw[d] - sw) // 2
            W.shadow(im, sx + sw // 2, base, max(4, sw // 3))
            if k is None: rows, px = stand, sx
            else:
                f = RENDS[MOB][d][k]; rows = f['rows']; fw = len(rows[0])
                if d == 'e': px = sx + f['ox']
                elif d == 'w': px = sx + sw - fw + f['ox']
                else: px = sx + (sw - fw) // 2 + f['ox']
            W.paste(im, rows, REND_PAL, px, base - len(rows) + 1)
            x += cw[d] + gap
        frames.append(im)
    W.save_gif(frames, path, scale, durs)
    return frames

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    fr = preview(os.path.join(OUT, 'rend-oldscar.gif'))
    from PIL import Image
    s = Image.new('RGB', (fr[0].width, fr[0].height * len(fr)))
    for i, f in enumerate(fr): s.paste(f, (0, i * f.height))
    s.save(os.path.join(OUT, 'rend-strip-1x.png'))
    s.resize((s.width * 4, s.height * 4), Image.NEAREST).save(os.path.join(OUT, 'rend-strip-oldscar.png'))
    print({d: ['%dx%d%+d' % (len(f['rows'][0]), len(f['rows']), f['ox']) for f in v] for d, v in RENDS[MOB].items()})
    print('wrote', OUT)
