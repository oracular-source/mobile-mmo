"""Card ID3 (Dec 14, owner's play note via Desk): Ironshell's feelers moved only at the tip and looked unnatural; move the
whole feeler. Each long feeler is a centre line (A = front, B = back) that turns round its base where it meets the head
(rotation, then a 1-px line with a 4-neighbour black outline, which redraws today's picture exactly at 0 degrees), so the
base barely moves and the tip moves most. Negative angles lean back (the picture's right edge leaves no room forward).
The shell breath is the old loop's (tools/idle/ironshell_d8.json, frame 4); pincers and the short front feeler stay still.
Two takes: a = both sway back together, B a beat behind, then B tastes twice; b = one feeler at a time, then both dip on
the breath. Checks: frame 0 = the stand, the two feelers never touch, nothing leaves the picture.
Round 2: front feeler uses hand-set poses (A_POSE): base pixel still, top 4 lean.
Run: python3 tools/idle/dir_ironshell_feelers.py -> tools/idle/feelers_<a|b>/ironshell_d8.json + clips v0.442-id3-*"""
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from clip import save_clip

OLD = json.load(open(os.path.join(HERE, 'ironshell_d8_id1.json')))  # the ID1 loop (tip-only feelers) this was built from
BODY = {0: OLD['frames'][0], 1: OLD['frames'][4]}   # 0 = rest, 1 = shell breath up (old loop frame 4: shell only)
H, W = len(BODY[0]), len(BODY[0][0])
A = [(26, 5), (26, 4), (27, 3), (27, 2), (28, 1)]     # front feeler centre line, base to tip
B = [(28, 5), (29, 4), (30, 3), (31, 3), (32, 2)]     # back feeler
PIV = {'A': (26.5, 6.6), 'B': (27.5, 6.6)}           # where each feeler meets the head (row 6 'qq')
ROOT = {'A': (26, 6), 'B': (27, 6)}


def line(p, q):
    (x0, y0), (x1, y1) = p, q; pts = []
    dx = abs(x1 - x0); dy = -abs(y1 - y0); sx = 1 if x0 < x1 else -1; sy = 1 if y0 < y1 else -1; e = dx + dy
    while True:
        pts.append((x0, y0))
        if (x0, y0) == (x1, y1):
            return pts
        e2 = 2 * e
        if e2 >= dy: e += dy; x0 += sx
        if e2 <= dx: e += dx; y0 += sy


def rot(pts, piv, deg):
    t = math.radians(deg); c, s = math.cos(t), math.sin(t)
    return [(round(piv[0] + (x - piv[0]) * c - (y - piv[1]) * s), round(piv[1] + (x - piv[0]) * s + (y - piv[1]) * c))
            for x, y in pts]


# Round 2 (owner, Dec 14: take A picked, but the front feeler's rotation kinked near its base at full lean): the front
# feeler's bottom pixel (26,5) stays still and only the 4 above it lean, set by hand so the line never zigzags.
# x for rows 5,4,3,2,1 at each lean (take A's angles map onto these).
A_POSE = {0: (26, 26, 27, 27, 28), -6: (26, 26, 26, 27, 27), -12: (26, 26, 26, 26, 26), -16: (26, 26, 25, 25, 24)}


def feeler(key, deg):
    if key == 'A' and deg in A_POSE:
        pts = [ROOT['A']] + [(x, 5 - i) for i, x in enumerate(A_POSE[deg])]
    else:
        pts = [ROOT[key]] + rot(A if key == 'A' else B, PIV[key], deg)
    cl = []
    for i in range(len(pts) - 1):
        seg = line(pts[i], pts[i + 1]); cl += seg if not cl else seg[1:]
    return [(x, y) for x, y in cl if y < 6]   # row 6+ is the head: the base pixels stay as drawn


def frame(shell, a, b):
    g = [list(r) for r in BODY[shell]]
    for y in range(6):                        # wipe both long feelers
        for x in range(24, W): g[y][x] = '.'
    fa, fb = feeler('A', a), feeler('B', b)
    near = [p for p in fb if p[1] <= 3 and any((p[0] + dx, p[1] + dy) in fa for dx in (-1, 0, 1) for dy in (-1, 0, 1))]
    assert not near, ('feelers touch', a, b, near)
    for cl in (fa, fb):
        for x, y in cl:
            assert 0 <= x < W and 1 <= y, ('off picture', x, y)
            g[y][x] = 'Q'
    for x, y in fa + fb:
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            X, Y = x + dx, y + dy
            if 0 <= X < W and 0 <= Y < H and g[Y][X] == '.': g[Y][X] = 'k'
    return [''.join(r) for r in g]


CLIP = 'v0.446-id3r2-ironshell-take'  # round 1 clips were v0.442-id3-ironshell-take<a|b>
TAKES = {  # (shell up?, front feeler deg, back feeler deg, ms)
    'a': [(0, 0, 0, 400), (0, -6, 0, 140), (0, -12, -6, 140), (1, -16, -12, 450), (1, -12, -14, 220), (1, -6, -10, 150),
          (1, 0, -4, 150), (0, 0, 0, 350), (0, 0, -10, 90), (0, 0, 0, 90), (0, 0, -10, 90), (0, 0, 0, 450)],
    'b': [(0, 0, 0, 400), (0, -8, 0, 120), (0, -16, 0, 350), (0, -8, 0, 120), (0, 0, 0, 300), (0, 0, -6, 120),
          (0, 0, -12, 350), (0, 0, -6, 120), (0, 0, 0, 300), (1, -8, -8, 180), (1, -12, -12, 400), (1, -8, -8, 180),
          (0, 0, 0, 400)],
}


def main():
    pal = OLD['pal']
    assert frame(0, 0, 0) == BODY[0] and frame(1, 0, 0) == BODY[1], 'rotation must redraw today exactly'
    for k, seq in TAKES.items():
        fr = [frame(s, a, b) for s, a, b, _ in seq]; ms = [m for *_, m in seq]
        os.makedirs(os.path.join(HERE, 'feelers_' + k), exist_ok=True)
        json.dump({'frames': fr, 'ms': ms, 'pal': pal, 'd8': 1},
                  open(os.path.join(HERE, 'feelers_' + k, 'ironshell_d8.json'), 'w'), indent=1)
        print(save_clip(CLIP + k, fr, pal, ms, scale=6))


if __name__ == '__main__':
    main()
