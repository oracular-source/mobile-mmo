"""The Drowned Prior's approved 8-direction art in the game (PB8, owner passed every move Dec 18-19). Writes js/data/boss8.js
(numbers only), taken straight from the draft tool so the game draws exactly what was reviewed: tools/dir_prior2.py (take C at
36 px with the rusted anchor, take B). The Bellringer joins here the same way (tools/dir_bell2.py) once the Prior is checked in.

What's stored, per boss key (the mob's def.img):
  pal: {letter: colour}
  ms:  milliseconds per frame for every move (idle, walk, slam, grasp, wail, vanish, death), as reviewed
  tip: per view, the anchor's flukes on the hit frame (x, y from his feet), so the game can lunge him at whoever he hits
  hit: which slam frame the anchor lands on (the game's strike moment); gr: how many grasp frames are the held loop
  v:   per view (s, se, e, ne, n, nw, w, sw; each its own drawing, the left views relit, never mirrored):
       box [x0, y0, w, h] = the canvas every frame of that view sits on (x 0 = his middle, y 0 = the hem's bottom row),
       stand = rows on that canvas, and idle / walk / slam / grasp = lists of patches over the stand:
       [row, col, letters] ('.' wipes a pixel), so only what differs is stored.
  f:   facing you only (the owner, Dec 15): wail, vanish, death, each {box, first frame rows, patches for the rest}.
  python3 tools/boss8_export.py"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import dir_prior2 as P  # noqa: E402

OUT = os.path.join(HERE, '..', 'js', 'data', 'boss8.js')
ORDER = ['s', 'se', 'e', 'ne', 'n', 'nw', 'w', 'sw']


def box_of(frames):
    xs = [q[0] for f in frames for q in f]; ys = [q[1] for f in frames for q in f]
    return [min(xs), min(ys), max(xs) - min(xs) + 1, max(ys) - min(ys) + 1]


def canvas(px, B):
    g = [['.'] * B[2] for _ in range(B[3])]
    for (x, y), c in px.items(): g[y - B[1]][x - B[0]] = c
    return [''.join(r) for r in g]


def patches(base, rows):
    out = []
    for y, (a, b) in enumerate(zip(base, rows)):
        xs = [x for x in range(len(a)) if a[x] != b[x]]
        if xs: out.append([y, xs[0], b[xs[0]:xs[-1] + 1]])
    return out


def pack(base_px, lists):
    """base picture + {move: [pixel dicts]} on one canvas -> (box, base rows, {move: [patches]})."""
    B = box_of([base_px] + [f for fs in lists.values() for f in fs]); base = canvas(base_px, B)
    return B, base, {k: [patches(base, canvas(f, B)) for f in fs] for k, fs in lists.items()}


def prior():
    d = {'pal': P.PAL, 'ms': {'idle': [160] * 8, 'walk': [150] * 6, 'slam': P.SIDE_MS, 'grasp': [140] * 4 + [80, 160],
                              'wail': P.WAIL_MS, 'vanish': P.VANISH_MS, 'death': P.DEATH_MS},
         'hit': 6, 'gr': 4, 'v': {}, 'f': {}, 'tip': {}}
    for v in ORDER:
        st = P.figure(v, 0, 8, drips=False)[0]
        B, base, mv = pack(st, {'idle': [P.figure(v, i, 8, slump=i in (3, 4, 5, 6))[0] for i in range(8)],
                                'walk': [P.walk(v, i) for i in range(6)], 'slam': [P.side_swing(v, i) for i in range(10)],
                                'grasp': [P.grasp2(v, i) for i in range(6)]})
        d['v'][v] = dict(box=B, stand=base, **mv)
        d['tip'][v] = list(P.tip_of(v, 6))       # where the anchor's flukes are on the hit frame (his own x, y): the lunge aims this at you
    for k, fs in (('wail', [P.wail8('s', i) for i in range(10)]), ('vanish', [P.vanish(i) for i in range(12)]),
                  ('death', [P.death(i) for i in range(10)])):
        B, base, mv = pack(fs[0], {'p': fs[1:]}); d['f'][k] = {'box': B, 'rows': base, 'p': mv['p']}
    bad = {c for v in d['v'].values() for r in v['stand'] for c in r if c != '.' and c not in P.PAL}
    assert not bad, 'no colour for %s' % sorted(bad)
    return d


if __name__ == '__main__':
    data = {'prior': prior()}
    s = json.dumps(data, separators=(',', ':'))
    open(OUT, 'w').write("// The Drowned Prior in 8 directions (PB8; numbers only; written by tools/boss8_export.py from tools/dir_prior2.py).\n"
                         "'use strict';\nconst BOSS8=" + s + ";\n")
    print('wrote', OUT, len(s), 'bytes')
