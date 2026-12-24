"""LINES1 (Art 2, Dec 23; owner: "let's get rid of all of the black"): no-black copies of two pictures that already exist.
Run from the repo root: python3 tools/lines1/recolor.py
  reads  js/data/lantern2.js, js/data/stable2.js   (left untouched; their own tools still make them)
  writes js/data/lantern3.js (const LANTERN3, same shape as LANTERN2) and js/data/stable3.js (const STABLE3, same as STABLE2).
How: every black pixel ('o', #0b0a0f) becomes the darkest shade of the material it edges, found from its nearest neighbours
(3x3 first, then 5x5, 7x7). Thin lantern iron and wood get an edge a step darker than the body's own darkest shade, so the
cage bars and the hanging arm still read against dark ground (the rulebook's "thin things keep a strong line", without black).
Rulebook: docs/area-rules.md, "Art rulebook: read first" (3. Outlines) and the GATE1 / STALL1 recipes."""
import json, os
from collections import Counter

ROOT = os.path.join(os.path.dirname(__file__), '..', '..')


def load(name):
    s = open(os.path.join(ROOT, 'js', 'data', name)).read(); i = s.index('{', s.index('const ')); d = 0
    for k in range(i, len(s)):
        d += s[k] == '{'; d -= s[k] == '}'
        if not d: return s[:s.index('const ')], json.loads(s[i:k + 1])


# material of each key -> the key its edge takes (new keys are added to the palette below)
LANTERN = dict(pal={'w': '#251a12', 'n': '#25252f', 'c': '#2e2a35', 'x': '#22301c', 'b': '#3a2e1e'},
               mat={**{k: 'w' for k in 'LlkKq'}, **{k: 'n' for k in 'Iij'}, **{k: 'c' for k in 'Ssd'},
                    **{k: 'x' for k in 'mM'}, **{k: 'b' for k in 'rR'}, 'e': 'e', 'g': 'n', 'G': 'n', 'z': 'n',
                    **{k: 'n' for k in 'YyFO'}})
STABLE = dict(pal={'a': '#2a1d13', 'c': '#2e2a35', 'f': '#2c1a14', 'j': '#3a2e18', 'E': '#33302c', 'N': '#211f2a',
                   'D': '#1e2a18'},
              mat={**{k: 'a' for k in 'BbndpPRJVQ'}, **{k: 'E' for k in 'Wwv'}, **{k: 'c' for k in 'SskK'},
                   **{k: 'j' for k in 'TtuUxYy'}, **{k: 'f' for k in 'Ggrq'}, **{k: 'D' for k in 'Mmz'},
                   **{k: 'N' for k in 'IiLl'}, 'h': 'h', 'e': 'e'})


def recolor(rows, mat):
    g = [list(r) for r in rows]; H = len(g); W = len(g[0]); out = [r[:] for r in g]
    for y in range(H):
        for x in range(W):
            if g[y][x] != 'o': continue
            for rad in (1, 2, 3, 5):
                c = Counter()
                for j in range(-rad, rad + 1):
                    for i in range(-rad, rad + 1):
                        if 0 <= y + j < H and 0 <= x + i < W and g[y + j][x + i] not in 'o.':
                            c[mat.get(g[y + j][x + i], 'c')] += 1.0 / (abs(i) + abs(j))
                if c: out[y][x] = c.most_common(1)[0][0]; break
            else: out[y][x] = 'c'
    return [''.join(r) for r in out]


def walk(o, mat):
    if isinstance(o, list) and o and isinstance(o[0], str): return recolor(o, mat)
    if isinstance(o, list): return [walk(v, mat) for v in o]
    if isinstance(o, dict): return {k: walk(v, mat) for k, v in o.items()}
    return o


def make(src, dst, const, spec, note):
    _, d = load(src); pal = {k: v for k, v in d['pal'].items() if k != 'o'}
    for k in spec['pal']: assert k not in pal, k
    pal.update(spec['pal'])
    new = {'pal': pal, **{k: walk(v, spec['mat']) for k, v in d.items() if k != 'pal'}}
    s = json.dumps(new, separators=(',', ':'))
    assert '"o"' not in s.split('"takes"')[0]
    with open(os.path.join(ROOT, 'js', 'data', dst), 'w') as f:
        f.write(f"// {note} Made by tools/lines1/recolor.py from {src} (do not hand-edit).\n'use strict';\nconst {const}={s};\n")
    return new


if __name__ == '__main__':
    make('lantern2.js', 'lantern3.js', 'LANTERN3', LANTERN, 'LINES1 lanterns without black (Art 2, Dec 23): LANTERN2 with every black edge in its material\'s own dark.')
    make('stable2.js', 'stable3.js', 'STABLE3', STABLE, 'LINES1 stable without black (Art 2, Dec 23): STABLE2 with every black edge in its material\'s own dark.')
    print('wrote js/data/lantern3.js, js/data/stable3.js')
