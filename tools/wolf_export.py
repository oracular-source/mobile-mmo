"""Writes js/data/mob_dirs.js: the owner-approved wolf pilot (round 4) 8-direction art for the three wolves, taken straight
from the draft tools so the game draws exactly what was reviewed: tools/dir_wolf3.py (the blight wolf 'wolf' and Old Scar
'oldscar') and tools/dir_greyfang3.py ('greyfang'); palettes from tools/ns_wolves.py PALS.
Re-run after changing any of those tools: python3 tools/wolf_export.py

Output per game image key (the mob's def.img):
  pal: {letter: colour}
  t:   [wind, smear, hit, rec] seconds the drafts were reviewed at (the game plays the enemy timing pass, js/anim.js mobT)
  v:   walk views {dir: {stand: rows, walk: [rows x4]}} for 'e' (side, facing right), 'se', 'ne', 's' (front), 'n' (back);
       Old Scar also has his own left views 'w', 'sw', 'nw' (his blind eye is always his right eye). Every other view
       facing left is the right one mirrored.
  b:   bites {dir: {wind|smear|hit|rec: {rows, ox, by}}} for 'e', 's', 'n'. ox = where the bite's left edge sits against
       the standing picture's left edge (side bites share it; front/back bites are centred on the stand), by = 0 (feet on
       the stand's ground row). So the body never jumps between the stand and the bite."""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import ns_wolves as W  # noqa: E402
import dir_wolf3 as DW  # noqa: E402
import dir_greyfang3 as DG  # noqa: E402

OUT = os.path.join(HERE, '..', 'js', 'data', 'mob_dirs.js')
KEYS = ('wind', 'smear', 'hit', 'rec')


def rows(g):
    return [r if isinstance(r, str) else ''.join(r) for r in g]


def check(f, what):
    assert f and all(len(r) == len(f[0]) for r in f), 'ragged frame: ' + what


def build():
    M = {}
    for mob, src in (('wolf', DW), ('oldscar', DW), ('greyfang', DG)):
        pal = dict(W.PALS[mob])
        V = {}
        for d, v in src.VIEWS[mob].items():
            s = rows(v['stand']); w = [rows(f) for f in v['walk']]
            assert len(w) == 4, mob + d
            for i, f in enumerate([s] + w):
                check(f, '%s %s %d' % (mob, d, i))
                assert len(f[0]) == len(s[0]) and len(f) == len(s), 'walk frames must match the stand: %s %s' % (mob, d)
            V[d] = {'stand': s, 'walk': w}
        B = {}
        for d, fr in src.BITES[mob].items():
            sw = len(V[d]['stand'][0])
            col = max([sw] + [len(fr[k][0]) for k in KEYS])
            B[d] = {}
            for k in KEYS:
                f = rows(fr[k]); check(f, '%s bite %s %s' % (mob, d, k))
                # previews: side bites anchored on the stand's left edge; front / back bites centred in one column
                ox = 0 if d == 'e' else (col - len(f[0])) // 2 - (col - sw) // 2
                B[d][k] = {'rows': f, 'ox': ox, 'by': 0}
        for d in V:
            for f in [V[d]['stand']] + V[d]['walk']:
                bad = {c for r in f for c in r if c != '.' and c not in pal}
                assert not bad, '%s %s: no colour for %s' % (mob, d, sorted(bad))
        for d in B:
            for k in KEYS:
                bad = {c for r in B[d][k]['rows'] for c in r if c != '.' and c not in pal}
                assert not bad, '%s bite %s %s: no colour for %s' % (mob, d, k, sorted(bad))
        M[mob] = {'pal': pal, 't': list(src.BITE_T), 'v': V, 'b': B}
    return M


def main():
    M = build()
    out = ['// 8-direction walks and bites for the three wolves (numbers only; written by tools/wolf_export.py).',
           "'use strict';", 'const MOB_DIRS={']
    for k, d in M.items():
        out.append('  %s:%s,' % (k, json.dumps(d, separators=(',', ':'))))
    out.append('};')
    with open(OUT, 'w') as fh:
        fh.write('\n'.join(out) + '\n')
    for k, d in M.items():
        print(k, 'views', sorted(d['v']), 'bites', {v: {s: (len(f['rows'][0]), len(f['rows']), f['ox']) for s, f in b.items()}
                                                     for v, b in d['b'].items()})
    print('wrote', os.path.relpath(OUT))


if __name__ == '__main__':
    main()
