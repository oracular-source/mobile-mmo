#!/usr/bin/env python3
"""Brother Malrec's one white eye in the game (and his empty sleeves: no hands, see hollow()) (Art 2, v0.317; owner picked draft 3, Nov 30): a post-pass on his frames.

The hood is the same shape in every frame where his face shows (only moved), so one recipe fits all of them:
  1. find the hood's eye row (old two ember eyes: "kLBBBh?hh?hyk" under "kLBBBBhhhhyk"; ? = e/E/o/h),
  2. open the hood like draft 2's A2 (the changes from his idle frame, applied only where the frame still matches that
     idle frame, so a staff or arm across the hood is never painted over); this also removes the old ember eyes and
     the red glow under them,
  3. put draft 3's 7x5 white eye in the dark of the hood (white ball, red veins, small crimson iris with a black slit
     and one ember pixel), with a dark red rim where it meets the dark.
apply(rows, state) -> (rows, eye box top-left [x, y] in the frame, or None). state: 'c' open, 'half', 'shut', or
'none' (the opened hood with no eye: the death frames after the eye has left).
The blink and glances are drawn by js/malrec.js on top of the open eye: OVERLAY gives the pixels that change.
Used by tools/malrec_wire.py; run directly it does the entrance frames in js/data/malrec_entrance.js in place
(praying: shut; the first rise frame with his eyes lit dim: half; then wide open).  python3 tools/malrec_eye.py
"""
import json, os, re

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
PAL = {'P': '#fff6e4', 'G': '#e8e0cc', 'T': '#c2b89c', 'V': '#b02a28', 'I': '#8a1e24', 'J': '#5a1418',
       'Z': '#ff7a3c', 'M': '#6a1e22', 'N': '#2a0a0c'}
# Draft 3's eye (P white, G off-white, T shade, V vein; I/J crimson iris, Z the ember pixel, k the slit).
BALL = ["_GPPPG_", "VPPPPPG", "GPPPPPV", "GVPPPGT", "_TTGTT_"]
IRIS = ["IkI", "ZkI", "JkJ"]
IX = {'c': 2, 'l': 1, 'r': 3}
IY = {'u': -1, 'd': 1}  # owner Dec 6: in his swing the eye looks up at the floating staff, then down as it strikes
# Draft 2's A2 hood, rows eye-4 .. eye+2, columns 0..17 of his idle frame (eye row 9, hood outline 'k' at column 4).
HOOD = ["......kLBhhyk.....", ".....kLhhhhhyk....", ".....kLhhhhhhyk...", "....kLhhhhhhhhyk..",
        "....kLhhhhhhhhhyk.", "...kkLhhhhhhhhhyk.", "..kLLkByyyyyyyyBkk"]
REF = ["......kLBBBBk.....", ".....kLBBBBBBk....", ".....kLBBBBhhyk...", "....kLBBBBhhhhyk..",
       "....kLBBBhehhehyk.", "...kkLBBBhhHHhhyk.", "..kLLkBBBByyyyyBkk"]  # his idle frame's rows 5..11
EYE_ROW = re.compile(r'kLBBBh[eEoh]hh[eEoh]h[yY]k')  # Y: the hood rim lit gold (Rite of Mending)
ANY_EYE = set('eEoHxXh')  # old eyes and the glow under them: any of these counts as the idle frame's eye pixels


def find(rows):
    for y, r in enumerate(rows):
        for mt in EYE_ROW.finditer(r):
            x = mt.start()
            if y > 0 and rows[y - 1][x:x + 12].replace('Y', 'y') == 'kLBBBBhhhhyk':
                return x - 4, y, 'Y' in mt.group()
    return None


def ball(state):
    b = [list(r) for r in BALL]
    h, w = len(b), len(b[0])
    ix = IX.get(state, IX['c'])
    iy = 1 + IY.get(state, 0)
    for y, line in enumerate(IRIS):
        for x, c in enumerate(line):
            if b[iy + y][ix + x] != '_':
                b[iy + y][ix + x] = c
    if state in ('half', 'shut'):  # lids: half leaves the middle two rows open, shut is all lid with a dark crease
        for y in range(h):
            for x in range(w):
                if b[y][x] == '_':
                    continue
                if state == 'shut':
                    b[y][x] = 'N' if y == h // 2 else 'M'
                elif y not in (h // 2 - 1, h // 2):
                    b[y][x] = 'M'
    return b


def hollow(rows):
    """Owner, Nov 30: he is a hollow robe, no hands. The fist on the staff ('w' bone, 'v' its shade) becomes the empty
    sleeve cuff: a robe lip on its top edge and the shade side ('L'), dark inside ('h'), so the staff floats in the sleeve."""
    R = [list(r) for r in rows]
    hand = {(x, y) for y, r in enumerate(rows) for x, c in enumerate(r) if c in 'wv'}
    for x, y in hand:
        R[y][x] = 'L' if rows[y][x] == 'v' or (x, y - 1) not in hand else 'h'
    return [''.join(r) for r in R]


def apply(rows, state='c'):
    rows = hollow(rows)
    f = find(rows)
    if not f:
        return rows, None
    dx, ey, lit = f
    R = [list(r) for r in rows]
    H, W = len(R), len(R[0])
    for i in range(7):
        # the shoulder row only where it is his standing shoulders (bowed in prayer, that row is his belt)
        if i == 6 and (ey + 2 >= H or ''.join(R[ey + 2][dx + 2:dx + 18]).replace('Y', 'y') != REF[6][2:18]):
            continue
        for c in range(18):
            t, o = HOOD[i][c], REF[i][c]
            Y, X = ey - 4 + i, c + dx
            if t == o or not (0 <= Y < H and 0 <= X < W):
                continue
            cur = R[Y][X].replace('Y', 'y') if lit else R[Y][X]
            if cur == o or (o in 'eEH' and cur in ANY_EYE):
                R[Y][X] = 'Y' if lit and t == 'y' else t
    box = [7 + dx, ey - 3]
    if state != 'none':
        b = ball(state)
        placed = set()
        for y in range(5):
            for x in range(7):
                Y, X = box[1] + y, box[0] + x
                if b[y][x] != '_' and R[Y][X] == 'h':
                    R[Y][X] = b[y][x]
                    placed.add((Y, X))
        for Y, X in placed:  # dark red rim where the eye meets the hood's dark
            for dy, dxx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                if R[Y + dy][X + dxx] == 'h':
                    R[Y + dy][X + dxx] = 'r'
    return [''.join(r) for r in R], (box if state != 'none' else None)


def overlay():
    """The blink and glance pictures for js/malrec.js: 7x5 rows ('.' = keep the open eye's pixel)."""
    base = json.load(open(os.path.join(ROOT, 'tools', 'malrec', 'base.json')))['idle'][0]
    o, box = apply(base, 'c')
    out = {}
    for s in ('l', 'r', 'u', 'd', 'half', 'shut'):
        r, _ = apply(base, s)
        out[s] = [''.join(r[box[1] + y][box[0] + x] if r[box[1] + y][box[0] + x] != o[box[1] + y][box[0] + x] else '.'
                          for x in range(7)) for y in range(5)]
    out['open'] = [''.join(o[box[1] + y][box[0] + x] if o[box[1] + y][box[0] + x] in PAL or o[box[1] + y][box[0] + x] == 'k'
                           else '.' for x in range(7)) for y in range(5)]  # the eye alone, for the finale eye leaving the hood
    return out


def entrance():
    P = os.path.join(ROOT, 'js', 'data', 'malrec_entrance.js')
    src = open(P).read()
    if '"P": "#fff6e4"' not in src:
        src = re.sub(r'(pal:\{[^}]*)\}', lambda m: m.group(1) + ''.join(', "%s": "%s"' % kv for kv in PAL.items()) + '}', src, count=1)
    out, n, lit = [], 0, False
    for line in src.split('\n'):
        m = re.match(r'(\s*\{t:[^,]+,stage:\d+,lamp:\d+,.*?)(?:eb:\[[^\]]*\],)?rows:(\[.*?\])(\}.*)$', line)
        if m:
            rows = json.loads(m.group(2))
            seen = ''.join(rows)
            st = 'c' if ('e' in seen or 'E' in seen) else 'half' if 'o' in seen else 'shut'
            if 'P' in seen or 'M' in seen:  # already done (re-run): keep it
                st = None
                rows = hollow(rows)
            if st:
                rows, box = apply(rows, st)
                n += 1
            line = m.group(1) + 'rows:' + json.dumps(rows) + m.group(3)
        out.append(line)
    open(P, 'w').write('\n'.join(out))
    print('entrance: eye on %d frames' % n)


if __name__ == '__main__':
    entrance()
