"""Writes js/data/mob_ns.js: the owner-approved FRONT (south, 's') and BACK (north, 'n') walk views for the wolves, the boar,
the rats and the beetles, taken from the draft tools (ns_wolves, ns_boar, ns_rats, ns_smallrats, ns_beetles) so the game
draws exactly what was reviewed. Re-run after changing any of those tools: python3 tools/ns_export.py
Output per game image key (the mob's def.img): {s:{stand:rows, walk:[rows x4]}, n:{...}, pal:{letter:colour}}.
The walk is 4 beats in the game's order (js/render.js walkFrame: a frame every 1/6 s). Frames are never mirrored."""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import ns_wolves, ns_boar, ns_rats, ns_smallrats, ns_beetles  # noqa: E402

OUT = os.path.join(HERE, '..', 'js', 'data', 'mob_ns.js')


def rows(g):
    """A frame as a list of strings (some tools keep lists of letters)."""
    return [r if isinstance(r, str) else ''.join(r) for r in g]


def stand_of(v):
    """'stand' is one frame in some tools and a one-frame list in others."""
    return rows(v) if isinstance(v[0], str) else rows(v[0])


def view(stand, walk):
    s = rows(stand)
    w = [rows(f) for f in walk]
    assert len(w) == 4, 'walk must be 4 frames'
    for f in [s] + w:
        assert all(len(r) == len(f[0]) for r in f), 'ragged frame'
    return {'stand': s, 'walk': w}


def build():
    M = {}
    for k in ('wolf', 'oldscar', 'greyfang'):
        S, N = ns_wolves.S_FRAMES[k], ns_wolves.N_FRAMES[k]
        M[k] = {'s': view(stand_of(S['stand']), S['walk']), 'n': view(stand_of(N['stand']), N['walk']), 'pal': ns_wolves.PALS[k]}
    S, N = ns_boar.S_FRAMES, ns_boar.N_FRAMES
    M['boar'] = {'s': view(stand_of(S['stand']), S['walk']), 'n': view(stand_of(N['stand']), N['walk']), 'pal': ns_boar.PAL}
    for k, body in (('gnaw', 'gnaw'), ('brat', 'brat'), ('palerat', 'brat')):
        S, N = ns_rats.S_FRAMES[body], ns_rats.N_FRAMES[body]
        M[k] = {'s': view(stand_of(S['stand']), S['walk']), 'n': view(stand_of(N['stand']), N['walk']), 'pal': ns_rats.PALS[k]}
    sr = ns_smallrats
    sv = view(sr.s_frame('stand', 'c'), [sr.s_frame(b, t) for b, t in sr.S_WALK])
    nv = view(sr.n_frame('stand', 'c'), [sr.n_frame(b, t) for b, t in sr.N_WALK])
    for k in ('rat', 'trat', 'crat'):
        M[k] = {'s': sv, 'n': nv, 'pal': sr.PALS[k]}
    for k in ('beetle', 'ironshell'):
        S, N = ns_beetles.S_FRAMES[k], ns_beetles.N_FRAMES[k]
        M[k] = {'s': view(S['stand'], [S['stand'], S['A'], S['stand'], S['B']]),
                'n': view(N['stand'], [N['stand'], N['A'], N['stand'], N['B']]), 'pal': ns_beetles.PALS[k]}
    # every letter used must have a colour
    for k, d in M.items():
        for v in ('s', 'n'):
            for f in [d[v]['stand']] + d[v]['walk']:
                bad = {c for r in f for c in r if c != '.' and c not in d['pal']}
                assert not bad, '%s %s: no colour for %s' % (k, v, sorted(bad))
    debone(M['gnaw'])  # owner, Dec 11: Old Gnawbone no longer carries a bone in his mouth (every view)
    return M


def debone(V):
    """Takes the bone (its pale yellow) out of every front/back frame and drops the outline pixels that only edged it."""
    bone = [k for k, c in V['pal'].items() if c.lower() == '#ecd890']
    def one(rows):
        g = [list(r) for r in rows]; H, W = len(g), len(g[0])
        for y in range(H):
            for x in range(W):
                if g[y][x] in bone: g[y][x] = '.'
        for _ in range(2):
            for y in range(H):
                for x in range(W):
                    if g[y][x] == 'k':
                        nb = [g[a][b] for a, b in ((y-1, x), (y+1, x), (y, x-1), (y, x+1), (y-1, x-1), (y-1, x+1), (y+1, x-1), (y+1, x+1)) if 0 <= a < H and 0 <= b < W]
                        if not any(c not in '.k' for c in nb): g[y][x] = '.'
        return [''.join(r) for r in g]
    for v in ('s', 'n'):
        V[v]['stand'] = one(V[v]['stand']); V[v]['walk'] = [one(f) for f in V[v]['walk']]


def main():
    M = build()
    out = ['// Front (s) and back (n) walk views for the wolves, boar, rats and beetles (numbers only; written by tools/ns_export.py).',
           "'use strict';", 'const MOB_NS={']
    for k in sorted(M):
        d = M[k]
        out.append('  %s:{' % k)
        for v in ('s', 'n'):
            out.append('    %s:{stand:%s,' % (v, json.dumps(d[v]['stand'], separators=(',', ':'))))
            out.append('      walk:[%s]},' % ',\n        '.join(json.dumps(f, separators=(',', ':')) for f in d[v]['walk']))
        out.append('    pal:%s},' % json.dumps(dict(sorted(d['pal'].items())), separators=(',', ':')))
    out.append('};')
    open(OUT, 'w').write('\n'.join(out) + '\n')
    print('wrote', os.path.relpath(OUT), ', '.join('%s %dx%d' % (k, len(M[k]['s']['stand'][0]), len(M[k]['s']['stand'])) for k in sorted(M)))


if __name__ == '__main__':
    main()
