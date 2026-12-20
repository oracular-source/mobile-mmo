"""Draft (Art 2, Dec 20): the Boar boss's WALK loop in 8 directions, built on his owner-approved standing model sheet
(tools/dir_boarboss.py, LOOK 'a3'). Showcase draft only, not in the game.

HOW IT'S DRAWN
- Every frame IS the standing view from dir_boarboss.views(), redrawn with two walk hooks set (dir_boarboss.LIFT,
  dir_boarboss.SWAY; both empty = the approved standing pose, pixel for pixel). Nothing is copied or re-drawn here.
- Loop [stand, A, stand, B], 170 ms a beat (the normal boar's convention, tools/dir_boar.py): a trot, so the legs move
  in diagonal pairs. A = near fore + far hind lifted, B = near hind + far fore (front / back: screen-left fore +
  screen-right hind, then the other pair).
- A lifted hoof: near legs 2 rows up, far legs 1 row up (his legs are 4 rows + 2 hoof rows, so a 2-row lift reads
  at his size where 1 row is lost). Side / diagonals: the hoof's lower row 1 column forward (the toe tips forward;
  the side view's own leg() bends the knee for a 2-row lift). Front / back: straight up (forward is toward or away
  from the camera there).
- No body bob: a trotting boar's back stays level, and the height (spike tip row -4 to hoof row 31, 38 rows with
  the outline) stays the same as standing in every frame of every view.
- Tail (the one model-sheet tail, boar_boss_looks.TAILS): one step a beat, the tuft + the shaft row above it moved
  1 px: hanging tails (N, NE, NW) swing 0, +1, 0, -1; the side tails (E, W, SE, SW) swing 0, out 1, 0, out 1 (in
  would close the 1 px of floor between tuft and rump). S: hidden, as standing.
- Left-facing views stay the left-flank variants mirrored (big tusk = his right in every view), as dir_boarboss.

import dir_boarboss_walk as W; W.WALK['se'][1] -> a dir_boarboss.Spr (px/reg dicts, fill + outline), same form as
dir_boarboss.views()['se'].
python3 tools/dir_boarboss_walk.py -> docs/media/clips/v0.860-boarboss-walk8.gif (compass, x5) and
v0.860-boarboss-walkturn.gif (one cell, x6, each direction 2 loops).
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dir_boarboss as D
import boar_boss_looks as B
from PIL import Image

BEAT = 170
ORDER = ['s', 'se', 'e', 'ne', 'n', 'nw', 'w', 'sw']
NEAR, FAR = 2, 1                        # lift rows

# per source view: (pair A, pair B, hoof forward, tail sways per beat)
SIDE_SW = [0, -1, 0, -1]
HANG_SW = [0, 1, 0, -1]
GAIT = {
    'side': (('nf', 'fh'), ('nh', 'ff'), 1, SIDE_SW),
    'se':   (('nf', 'fh'), ('nh', 'ff'), 1, SIDE_SW),
    'ne':   (('nf', 'fh'), ('nh', 'ff'), 1, HANG_SW),
    'front': (('lf', 'rh'), ('rf', 'lh'), 0, [0, 0, 0, 0]),
    'back':  (('lf', 'rh'), ('rf', 'lh'), 0, HANG_SW),
}
NEAR_LEGS = {'side': ('nf', 'nh'), 'se': ('nf', 'nh'), 'ne': ('nf', 'nh'),
             'front': ('lf', 'rf'), 'back': ('lh', 'rh')}   # front: fores are the near pair; back: hinds


def _src(d):
    """(gait key, draw function) for a direction; mirrored = left-facing."""
    return {'e': ('side', lambda: D.side('R')), 'w': ('side', lambda: D.side('L')),
            'se': ('se', lambda: D.se(True)), 'sw': ('se', lambda: D.se(False)),
            'ne': ('ne', lambda: D.ne(True)), 'nw': ('ne', lambda: D.ne(False)),
            's': ('front', D.front), 'n': ('back', D.back)}[d]


def frame(d, beat):
    key, draw = _src(d)
    A, Bp, fwd, sway = GAIT[key]
    up = {0: (), 1: A, 2: (), 3: Bp}[beat]
    D.LIFT = {n: (NEAR if n in NEAR_LEGS[key] else FAR, fwd) for n in up}
    D.SWAY = sway[beat]
    try:
        s = draw()
    finally:
        D.LIFT, D.SWAY = {}, 0
    if d in ('w', 'sw', 'nw'):   # mirror on the STANDING sprite's axis so the loop never slides sideways
        st = draw()
        xs = [x for x, y in st.px]
        s = s.mirror(min(xs) + max(xs))
    return s


WALK = {d: [frame(d, b) for b in range(4)] for d in ORDER}


# ---- previews --------------------------------------------------------------------------------------------------
def imgs(d):
    """The 4 frames as images on one fixed box per direction (union of the frames, so nothing shifts)."""
    fr = WALK[d]
    x0 = min(x for s in fr for x, y in s.px); x1 = max(x for s in fr for x, y in s.px)
    y0 = D.TOP - 1
    out = []
    for s in fr:
        im = Image.new('RGBA', (x1 - x0 + 1, D.GROUND + 2 - y0), (0, 0, 0, 0))
        for (x, y), c in s.px.items():
            col = D.PAL.get(c) or B.FX.get(c)
            im.putpixel((x - x0, y - y0), tuple(int(col[i:i + 2], 16) for i in (1, 3, 5)) + (255,))
        out.append(im)
    return out


def check():
    for d in ORDER:
        rows = [(min(y for x, y in s.px), max(y for x, y in s.px)) for s in WALK[d]]
        # spike tips never move; the box is anchored, so the body never moves (the bottom only rises when the
        # lowest hoof of the view is the lifted one: se's near fore)
        assert len({r[0] for r in rows}) == 1 and all(r[1] <= rows[0][1] for r in rows), (d, rows)
    return rows[0]


def cell(bg, im, ox, oy, cw, ch, stand):
    bb = stand.getbbox()
    x = ox + (cw - im.width) // 2
    base = oy + ch - 3                 # hoof bottom row in the cell
    B.shadow(bg, x + bb[0] + 3, base - 1, bb[2] - bb[0] - 6)
    return x, base + 1 - im.height


def main():
    top_bot = check()
    out = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'docs/media/clips')
    os.makedirs(out, exist_ok=True)
    I = {d: imgs(d) for d in ORDER}
    cw = max(i[0].width for i in I.values()) + 6
    ch = I['s'][0].height + 5
    # 1) compass, 3 x 3, empty centre
    grid = {'nw': (0, 0), 'n': (1, 0), 'ne': (2, 0), 'w': (0, 1), 'e': (2, 1), 'sw': (0, 2), 's': (1, 2), 'se': (2, 2)}
    frames = []
    for b in range(4):
        bg = B.floor(cw * 3, ch * 3, seed=5)
        pos = {d: cell(bg, I[d][b], gx * cw, gy * ch, cw, ch, I[d][0]) for d, (gx, gy) in grid.items()}
        bg = bg.convert('RGBA')
        for d, p in pos.items(): bg.alpha_composite(I[d][b], p)
        frames.append(bg)
    B.save_gif(frames, [BEAT] * 4, f'{out}/v0.860-boarboss-walk8.gif', k=5)
    # 2) one cell, each direction 2 full loops, then the next
    frames = []
    for d in ORDER:
        for b in list(range(4)) * 2:
            bg = B.floor(cw, ch, seed=5)
            p = cell(bg, I[d][b], 0, 0, cw, ch, I[d][0])
            bg = bg.convert('RGBA'); bg.alpha_composite(I[d][b], p)
            frames.append(bg)
    B.save_gif(frames, [BEAT] * len(frames), f'{out}/v0.860-boarboss-walkturn.gif', k=6)
    print('rows', top_bot, 'cell', cw, 'x', ch, {d: I[d][0].size for d in ORDER})


if __name__ == '__main__':
    main()
