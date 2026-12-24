"""The Skeleton King's second look (KING2) in the game: writes js/data/king8.js (BOSS8.boss1, loaded right after boss8.js) from
tools/king2/moves8.py (every move in 8 directions) and tools/king2/moves.py (front only: head-off, the two deaths).
Same idea as tools/boss8_export.py: a stand picture per view, then only what differs ([row, col, letters]; '.' wipes a pixel).
x 0 = his middle, y 0 = the row his feet stand on. gap: the same kind of patches, laid over a frame once 1, 2 or 3 ribs are gone.
  python3 tools/king2_export.py"""
import collections, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, 'king2'))
import moves8 as E8, moves as M  # noqa: E402
from draw import GY  # noqa: E402
OUT = os.path.join(HERE, '..', 'js', 'data', 'king8.js')


def pix(im, cx, top):
    p = im.load(); out = {}
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = p[x, y]
            if a: out[(x - cx, y - top - GY)] = (r, g, b, 255 if a > 247 else round(a / 26) * 26 or 13)
    return out


def snap(frames):
    """Soft purples blended over many colours make hundreds of near twins: rare colours take the nearest common one."""
    n = collections.Counter(c for f in frames for c in f.values()); keep = []; to = {}
    for c, k in n.most_common():
        near = next((q for q in keep if (q[3] == 255) == (c[3] == 255) and sum(abs(a - b) for a, b in zip(q, c)) <= (9 if k > 60 else 16)), None)
        if near: to[c] = near
        else: keep.append(c); to[c] = c
    return to, keep


def box_of(fs):
    xs = [q[0] for f in fs for q in f]; ys = [q[1] for f in fs for q in f]
    return [min(xs), min(ys), max(xs) - min(xs) + 1, max(ys) - min(ys) + 1]


def canvas(px, B, L):
    g = [['.'] * B[2] for _ in range(B[3])]
    for (x, y), c in px.items(): g[y - B[1]][x - B[0]] = L[c]
    return [''.join(r) for r in g]


def patches(a, b):
    """Runs that differ, one patch per run (gaps of up to 3 same pixels are swallowed)."""
    out = []
    for y, (p, q) in enumerate(zip(a, b)):
        x = 0
        while x < len(p):
            if p[x] == q[x]: x += 1; continue
            e = x
            for i in range(x, min(len(p), x + 400)):
                if p[i] != q[i]: e = i
                elif i - e > 3: break
            out.append([y, x, q[x:e + 1]]); x = e + 1
    return out


def lay(rows, P):
    o = list(rows)
    for y, x, s in P: o[y] = o[y][:x] + s + o[y][x + len(s):]
    return o


def build():
    V = {v: {n: [[pix(im, E8.CC, E8.CT) for im in fr] for fr in fn(v)] for n, fn in E8.MOVES.items()} for v in E8.ORDER}
    keepb = M.bats; M.bats = lambda pts: (lambda f, gl: None)                      # the game's own bats fly out
    # the head-off and the deaths with ribs gone too, while he still has a ribcage
    F = {}; ms = dict(E8.MS)
    for n in ('headoff', 'death', 'death_on'):
        fr, t = getattr(M, n)(); ms[n] = t
        big = [pix(im, M.C, M.TOP2) for im in fr]; levels = [[b, b, b, b] for b in big]
        k = 7 if n == 'headoff' else 3
        for i, p in enumerate(_poses(n)[:k]): levels[i] = [pix(im, E8.CC, E8.CT) for im in E8.front(**p)]; assert levels[i][0] == big[i], (n, i)
        F[n] = levels
    fr, ms['dsword'] = M.sword_fall(); F['dsword'] = [[pix(im, M.C + 4, M.TOP2)] * 4 for im in fr]   # the falling sword, laid over both deaths
    M.bats = keepb
    every = [f for d in V.values() for m in d.values() for fr in m for f in fr] + [f for m in F.values() for fr in m for f in fr]
    to, keep = snap(every); every = None
    fix = lambda f: {q: to[c] for q, c in f.items()}
    V = {v: {n: [[fix(f) for f in fr] for fr in m] for n, m in d.items()} for v, d in V.items()}; F = {n: [[fix(f) for f in fr] for fr in m] for n, m in F.items()}
    chars = [chr(i) for i in range(33, 127) if chr(i) not in '."\'\\`<&'] + [chr(i) for i in range(0xa1, 0x17f) if i != 0xad]
    assert len(keep) <= len(chars), len(keep); L = dict(zip(keep, chars))
    d = {'pal': {L[c]: '#%02x%02x%02x' % c[:3] if c[3] == 255 else 'rgba(%d,%d,%d,%.2f)' % (*c[:3], c[3] / 255) for c in keep}, 'ms': ms, 'hit': 4, 'swordHit': M.SWORD_HIT, 'wind': 3, 'aimUp': 8,
         'tip': {v: E8.tip_of(v) for v in E8.ORDER}, 'htip': {v: E8.tip_of(v, True) for v in E8.ORDER}, 'hand': {v: E8.hand_of(v) for v in E8.ORDER},
         'hhand': {v: E8.hand_of(v, True) for v in E8.ORDER}, 'neck': {}, 'v': {}, 'f': {}}
    want = []
    for v in E8.ORDER:
        fx = E8.FACE[v]; d['neck'][v] = [fx if v not in E8.BACK else -fx, 21 - GY]
        B = box_of([f for m in V[v].values() for fr in m for f in fr]); st = canvas(V[v]['idle'][0][0], B, L); q = {'box': B, 'stand': st, 'gap': {}}
        for n, m in V[v].items():
            rows = [[canvas(f, B, L) for f in fr] for fr in m]; q[n] = [patches(st, r[0]) for r in rows]; q['gap'][n] = [[patches(r[0], r[k]) for k in (1, 2, 3)] for r in rows]
            want.append((v, n, rows))
        d['v'][v] = q
    for n, m in F.items():
        B = box_of([f for fr in m for f in fr]); rows = [[canvas(f, B, L) for f in fr] for fr in m]; b0 = rows[0][0]
        d['f'][n] = {'box': B, 'rows': b0, 'p': [patches(b0, r[0]) for r in rows[1:]], 'gap': [[patches(r[0], r[k]) for k in (1, 2, 3)] for r in rows]}
        want.append((None, n, rows))
    return d, want


def _poses(n):
    """The king(...) poses behind a front move, heaps left out."""
    got = []; k = M.king

    def rec(**p): got.append(p); return k(**p)
    M.king = rec
    try: getattr(M, n)()
    finally: M.king = k
    return got[-3:] if n == 'death_on' else got                                      # death_on first runs death() for its heaps


def check(d, want):
    n = 0
    for v, name, rows in want:
        for i, r in enumerate(rows):
            if v: q = d['v'][v]; a = lay(q['stand'], q[name][i]); g = q['gap'][name][i]
            else: q = d['f'][name]; a = q['rows'] if i == 0 else lay(q['rows'], q['p'][i - 1]); g = q['gap'][i]
            assert a == r[0], (v, name, i)
            for k in range(3): assert lay(a, g[k]) == r[k + 1], (v, name, i, k); n += 1
    return n


if __name__ == '__main__':
    data, want = build(); s = json.dumps(data, separators=(',', ':'), ensure_ascii=True)
    print('rebuilt from the data and compared:', check(json.loads(s), want), 'pictures, all the same;', len(data['pal']), 'colours')
    t = OUT + '.tmp'
    open(t, 'w').write("// The Skeleton King's second look, every move in 8 directions (KING2; numbers only; written by tools/king2_export.py from tools/king2/moves8.py and moves.py).\n"
                       "'use strict';\nBOSS8.boss1=" + s + ";\n"); os.replace(t, OUT); print('wrote', os.path.normpath(OUT), os.path.getsize(OUT), 'bytes')
