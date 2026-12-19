"""The Drowned Prior's approved 8-direction art in the game (PB8, owner passed every move Dec 18-19). Writes js/data/boss8.js
(numbers only), taken straight from the draft tool so the game draws exactly what was reviewed: tools/dir_prior2.py (take C at
36 px with the rusted anchor, take B). And the Bellringer (take B with his bigger maul), tools/dir_bell2.py, the same way.

What's stored, per boss key (the mob's def.img):
  pal: {letter: colour}
  ms:  milliseconds per frame for every move (idle, walk, slam, grasp, wail, vanish, death), as reviewed
  tip: per view, the anchor's flukes on the hit frame (x, y from his feet), so the game can lunge him at whoever he hits
  hit: which slam frame lands (the game's strike moment); wind: how many slam frames are the wind-up (played as his countdown nears
       the hit; the strike starts on the next one); aimUp: how high on you the lurch aims (px up from your feet)
  cast: his one cast (kind = the game's cast kind): loop = [first, end) frames looped while the bar fills; up = [first, end) frames
       played in the bar's last moments (the Bellringer's maul going up); the rest play once when it goes off
  v:   per view (s, se, e, ne, n, nw, w, sw; each its own drawing, the left views relit, never mirrored):
       box [x0, y0, w, h] = the canvas every frame of that view sits on (x 0 = his middle, y 0 = the hem's bottom row),
       stand = rows on that canvas, and idle / walk / slam / cast = lists of patches over the stand:
       [row, col, letters] ('.' wipes a pixel), so only what differs is stored.
  f:   facing you only (the owner, Dec 15): wail, vanish, death, each {box, first frame rows, patches for the rest}.
  python3 tools/boss8_export.py"""
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import dir_prior2 as P  # noqa: E402
import dir_bell2 as BB  # noqa: E402

OUT = os.path.join(HERE, '..', 'js', 'data', 'boss8.js')
ORDER = ['s', 'se', 'e', 'ne', 'n', 'nw', 'w', 'sw']


def solid(px):
    """A frame's pixels without fade (the Bellringer's vanish fades the bell out): -> (pixels, alpha 0..1)."""
    a = [c[1] for c in px.values() if isinstance(c, tuple)]
    return {q: (c[0] if isinstance(c, tuple) else c) for q, c in px.items()}, (min(a) if a else 1)


def box_of(frames):
    xs = [q[0] for f in frames for q in f] or [0]; ys = [q[1] for f in frames for q in f] or [0]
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
    d = {'pal': P.PAL, 'ms': {'idle': [160] * 8, 'walk': [150] * 6, 'slam': P.SIDE_MS, 'cast': [140] * 4 + [80, 160],
                              'wail': P.WAIL_MS, 'vanish': P.VANISH_MS, 'death': P.DEATH_MS},
         'hit': 6, 'wind': 4, 'cast': {'kind': 'grasp', 'loop': [0, 4]}, 'aimUp': 7, 'v': {}, 'f': {}, 'tip': {}}
    for v in ORDER:
        st = P.figure(v, 0, 8, drips=False)[0]
        B, base, mv = pack(st, {'idle': [P.figure(v, i, 8, slump=i in (3, 4, 5, 6))[0] for i in range(8)],
                                'walk': [P.walk(v, i) for i in range(6)], 'slam': [P.side_swing(v, i) for i in range(10)],
                                'cast': [P.grasp2(v, i) for i in range(6)]})
        d['v'][v] = dict(box=B, stand=base, **mv)
        d['tip'][v] = list(P.tip_of(v, 6))       # where the anchor's flukes are on the hit frame (his own x, y): the lunge aims this at you
    for k, fs in (('wail', [P.wail8('s', i) for i in range(10)]), ('vanish', [P.vanish(i) for i in range(12)]),
                  ('death', [P.death(i) for i in range(10)])):
        B, base, mv = pack(fs[0], {'p': fs[1:]}); d['f'][k] = {'box': B, 'rows': base, 'p': mv['p']}
    bad = {c for v in d['v'].values() for r in v['stand'] for c in r if c != '.' and c not in P.PAL}
    assert not bad, 'no colour for %s' % sorted(bad)
    return d


def bell():
    """The Bellringer (take B, 33 px, his bigger maul; every move passed Dec 18-19): stand, idle, walk, maul smash and the Toll in all 8
    views; wail, vanish and death facing you. The Toll: frames 1-6 the low rattle, looped while his bar fills; 7-9 the maul straight up,
    played in the bar's last 0.26 s; from 10 the maul lands on the bell as the toll rings out (the shockwave starts there)."""
    ORDER_ = ['s', 'se', 'e', 'ne', 'n', 'nw', 'w', 'sw']
    sm_ms = BB.smash('s')[1]; tl_ms = BB.toll('s')[1]
    d = {'pal': BB.PAL, 'ms': {'idle': BB.IDLE_MS, 'walk': BB.WALK_MS, 'slam': sm_ms, 'cast': tl_ms},
         'hit': 6, 'wind': 5, 'cast': {'kind': 'toll', 'loop': [1, 7], 'up': [7, 10]}, 'aimUp': 8, 'v': {}, 'f': {}, 'tip': {}}
    hand = (5, 8, 15); mp = BB.maul_from(hand, -15)                    # the head on the hit frame (round 6: level, at chest height)
    for v in ORDER_:
        B_, base, mv = pack(BB.stand(v), {'idle': BB.idle(v), 'walk': BB.walk(v), 'slam': BB.smash(v)[0], 'cast': BB.toll(v)[0]})
        d['v'][v] = dict(box=B_, stand=base, **mv)
        x, y, _ = BB.proj(v, *mp); d['tip'][v] = [math.floor(x + 0.5), math.floor(y + 0.5)]   # the maul's head at the hit
    for k, fn in (('wail', BB.wail), ('vanish', BB.vanish), ('death', BB.death)):
        fr, ms = fn(); sol = [solid(p) for p in fr]
        B_, base, mv = pack(sol[0][0], {'p': [q[0] for q in sol[1:]]})
        d['f'][k] = {'box': B_, 'rows': base, 'p': mv['p'], 'a': [q[1] for q in sol]}; d['ms'][k] = ms
    bad = {c for v in d['v'].values() for r in v['stand'] for c in r if c != '.' and c not in BB.PAL}
    assert not bad, 'no colour for %s' % sorted(bad)
    return d


if __name__ == '__main__':
    data = {'prior': prior(), 'bellringer': bell()}
    s = json.dumps(data, separators=(',', ':'))
    open(OUT, 'w').write("// The Drowned Prior and the Bellringer in 8 directions (PB8; numbers only; written by tools/boss8_export.py from tools/dir_prior2.py and tools/dir_bell2.py).\n"
                         "'use strict';\nconst BOSS8=" + s + ";\n")
    print('wrote', OUT, len(s), 'bytes')
