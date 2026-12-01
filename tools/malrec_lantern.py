#!/usr/bin/env python3
"""Brother Malrec's floating lantern (Art 2, v0.317; owner Nov 30): take the hanging lantern and its chain out of a frame.

strip(rows, ax, by) finds the upright lantern cage in a frame (5 rows of a 3-wide core between two outline columns, a cap
above and below), removes it, its chain ('m') and the cast glow digits around it from the frame, and returns
  (rows without the lantern, lp, ln)
  lp = the cage centre relative to his feet and middle column ([x forward, y up negative]), or None if no upright lantern
  ln = {'r': patch rows, 'x': .., 'y': ..}: the lantern as it looked on that frame (flare colours and glow included),
       x/y = the patch's top-left relative to the cage centre. js/malrec.js draws it floating, easing after lp.
Used by tools/malrec_wire.py (body, swing, casts, wake, death) and, run directly, on js/data/malrec_entrance.js in place:
  python3 tools/malrec_lantern.py      (entrance frames that already have lp are left alone)
"""
import json, os, re

LANT = set('cCfFWuU')            # cage metal and flame
BODY = set('BLRrhbHx')           # robe colours: never part of a lantern core
DIG = set('0123456789')          # cast glow pixels


def find(rows):
    H, W = len(rows), len(rows[0])
    g = lambda x, y: rows[y][x] if 0 <= y < H and 0 <= x < W else '.'
    for y0 in range(1, H - 6):
        for x0 in range(1, W - 3):
            if not all(g(x0 - 1, y) == 'k' and g(x0 + 3, y) == 'k' for y in range(y0, y0 + 5)):
                continue
            core = [g(x, y) for y in range(y0, y0 + 5) for x in range(x0, x0 + 3)]
            if any(c in BODY or c == '.' or c == 'k' for c in core) or sum(c in LANT for c in core) < 8:
                continue
            if g(x0 + 1, y0 - 1) == '.' or g(x0 + 1, y0 + 5) == '.':
                continue
            return x0, y0
    return None


def strip(rows, ax, by):
    rows = [list(r) for r in rows]
    H, W = len(rows), len(rows[0])
    f = find(rows)
    for y in range(H):                      # the chain goes everywhere
        for x in range(W):
            if rows[y][x] == 'm':
                rows[y][x] = '.'
    if not f:
        return [''.join(r) for r in rows], None, None
    x0, y0 = f
    cx, cy = x0 + 1, y0 + 2
    tmpl = [(x, y) for y in range(y0 - 1, y0 + 6) for x in range(x0 - 1, x0 + 4)
            if not (y in (y0 - 1, y0 + 5) and x in (x0 - 1, x0 + 3))] + [(x0 + 1, y0 + 6)]
    patch = {}
    for x, y in tmpl:
        if 0 <= y < H and rows[y][x] != '.':
            patch[(x, y)] = rows[y][x]
            if rows[y][x] != 'k':
                rows[y][x] = '.'
    for y in range(max(0, y0 - 5), min(H, y0 + 11)):
        for x in range(max(0, x0 - 6), min(W, x0 + 10)):
            if rows[y][x] in DIG:
                patch[(x, y)] = rows[y][x]
                rows[y][x] = '.'
    # outline left with nothing to outline (the cage's own, the chain's): gone
    for y in range(max(0, y0 - 8), min(H, y0 + 8)):
        for x in range(max(0, x0 - 3), min(W, x0 + 6)):
            if rows[y][x] != 'k':
                continue
            nb = [rows[j][i] for j in range(y - 1, y + 2) for i in range(x - 1, x + 2)
                  if (i, j) != (x, y) and 0 <= j < H and 0 <= i < W]
            if not any(c not in '.k' for c in nb):
                rows[y][x] = '.'
    px = [p[0] for p in patch]; py = [p[1] for p in patch]
    X0, Y0 = min(px), min(py)
    pr = [''.join(patch.get((x, y), '.') for x in range(X0, max(px) + 1)) for y in range(Y0, max(py) + 1)]
    lp = [cx - ax, cy - H + by]
    return [''.join(r) for r in rows], lp, {'r': pr, 'x': X0 - cx, 'y': Y0 - cy}


def entrance():
    """Strip the entrance frames in js/data/malrec_entrance.js in place (adds lp and ln to each frame)."""
    P = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'js', 'data', 'malrec_entrance.js')
    src = open(P).read()
    ax = int(re.search(r'\bax:(\d+)', src).group(1))
    out, n = [], 0
    for line in src.split('\n'):
        m = re.match(r'(\s*\{t:[^,]+,stage:\d+,lamp:\d+,)rows:(\[.*?\])(\}.*)$', line)
        if m:
            rows = json.loads(m.group(2))
            r2, lp, ln = strip(rows, ax, 0)
            line = m.group(1) + 'lp:' + json.dumps(lp) + ',ln:' + json.dumps(ln, separators=(',', ':')) + ',rows:' + json.dumps(r2) + m.group(3)
            n += 1
        out.append(line)
    open(P, 'w').write('\n'.join(out))
    print('entrance: stripped %d frames' % n)


if __name__ == '__main__':
    entrance()
