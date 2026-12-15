"""Writes js/data/mob_dirs.js: the owner-approved 8-direction art, taken straight from the draft tools so the game draws
exactly what was reviewed. Wolves (pilot round 4 + the W5 teeth fix): tools/dir_wolf3.py (the blight wolf 'wolf' and
Old Scar 'oldscar', plus his rend in 4 directions from tools/dir_rend.py) and tools/dir_greyfang3.py ('greyfang');
W5 (owner approved Dec 13, round 8): tools/dir_boar.py ('boar'), tools/dir_smallrats.py ('rat', 'trat', 'crat'),
tools/dir_bigrats.py ('brat', 'palerat', 'gnaw'; Gnawbone has his own left views AND left side bites 'w'),
tools/dir_beetles.py ('beetle', 'ironshell'); M8: tools/dir_skel.py ('skel', the crypt skeleton). Each tool's own preview anchoring is turned into the game's ox / by.
Re-run after changing any of those tools: python3 tools/wolf_export.py

Output per game image key (the mob's def.img):
  pal: {letter: colour}
  t:   [wind, smear, hit, rec] seconds the drafts were reviewed at (the game plays the enemy timing pass, js/anim.js mobT)
  v:   walk views {dir: {stand: rows, walk: [rows x4]}} for 'e' (side, facing right), 'se', 'ne', 's' (front), 'n' (back);
       Old Scar also has his own left views 'w', 'sw', 'nw' (his blind eye is always his right eye). Every other view
       facing left is the right one mirrored.
  b:   bites {dir: {wind|smear|hit|rec: {rows, ox, by}}} for 'e', 's', 'n' (Gnawbone also 'w'). ox = where the bite's
       left edge sits against the standing picture's left edge (side bites share it, 'w' bites share the right edge;
       front/back bites are centred on the stand), by = rows the picture hangs below the ground row (dust or pincers
       under the feet; most are 0). So the body never jumps between the stand and the bite.
  r, rt: Old Scar's rend {dir: [7 x {rows, ox, by}]} for 'e', 'w' (his own), 's', 'n', and its seconds per frame."""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import ns_wolves as W  # noqa: E402
import dir_wolf3 as DW  # noqa: E402
import dir_greyfang3 as DG  # noqa: E402
import dir_skel as DSk  # noqa: E402
import dir_boar as DBo, dir_smallrats as DSr, dir_bigrats as DBr, dir_beetles as DBe, dir_rend as DR  # noqa: E402

OUT = os.path.join(HERE, '..', 'js', 'data', 'mob_dirs.js')
KEYS = ('wind', 'smear', 'hit', 'rec')


def rows(g):
    return [r if isinstance(r, str) else ''.join(r) for r in g]


def check(f, what):
    assert f and all(len(r) == len(f[0]) for r in f), 'ragged frame: ' + what


def ground_by(src, mob, d, k, f):
    """How many rows of this bite frame hang below the ground row, from each draft tool's own preview anchoring."""
    if src is DBo: return DBo.BITE_GROUND[d][k]
    if src is DSr: return len(f) - 1 - DSr.FOOT[d][k]
    if src is DBe: return DBe.FRONT_PAD if d == 's' else 0
    if src is DBr: return DBr.SIDE_BY[mob][k] if d in ('e', 'w') else 0
    return 0


def check_pal(frames, pal, what):
    bad = {c for f in frames for r in f for c in r if c != '.' and c not in pal}
    assert not bad, '%s: no colour for %s' % (what, sorted(bad))


SOURCES = [('wolf', DW, W.PALS['wolf']), ('oldscar', DW, dict(W.PALS['oldscar'], **DR.REND_PAL)),
           ('greyfang', DG, W.PALS['greyfang']), ('boar', DBo, DBo.PALS['boar'])] + \
          [(m, DSr, DSr.PALS[m]) for m in DSr.MOBS] + [(m, DBr, DBr.PALS[m]) for m in DBr.MOBS] + \
          [(m, DBe, DBe.PALS[m]) for m in DBe.MOBS]


def build():
    M = {}
    for mob, src, pal in SOURCES:
        pal = dict(pal)
        V = {}
        for d, v in src.VIEWS[mob].items():
            s = rows(v['stand']); w = [rows(f) for f in v['walk']]
            assert len(w) == 4, mob + d
            for i, f in enumerate([s] + w):
                check(f, '%s %s %d' % (mob, d, i))
                assert len(f[0]) == len(s[0]) and len(f) == len(s), 'walk frames must match the stand: %s %s' % (mob, d)
            check_pal([s] + w, pal, '%s %s' % (mob, d))
            V[d] = {'stand': s, 'walk': w}
        B = {}
        for d, fr in src.BITES[mob].items():
            sw = len(V[d]['stand'][0])
            col = max([sw] + [len(fr[k][0]) for k in KEYS])
            B[d] = {}
            for k in KEYS:
                f = rows(fr[k]); check(f, '%s bite %s %s' % (mob, d, k)); check_pal([f], pal, '%s bite %s %s' % (mob, d, k))
                # side bites anchored on the stand's left edge ('w': right edge); front / back bites centred in one column
                ox = 0 if d == 'e' else sw - len(f[0]) if d == 'w' else (col - len(f[0])) // 2 - (col - sw) // 2
                B[d][k] = {'rows': f, 'ox': ox, 'by': ground_by(src, mob, d, k, f)}
        t = src.BITE_T[mob] if isinstance(src.BITE_T, dict) else src.BITE_T
        M[mob] = {'pal': pal, 't': list(t), 'v': V, 'b': B}
    # Old Scar's rend in 4 directions: the shake ox on top of the bite's own placement (same rules as above)
    R = {}
    for d, fr in DR.RENDS['oldscar'].items():
        sw = len(M['oldscar']['v'][d]['stand'][0])
        R[d] = []
        for F in fr:
            f = rows(F['rows']); check(f, 'rend ' + d); check_pal([f], M['oldscar']['pal'], 'rend ' + d)
            base = 0 if d == 'e' else sw - len(f[0]) if d == 'w' else (max(sw, len(f[0])) - len(f[0])) // 2 - (max(sw, len(f[0])) - sw) // 2
            R[d].append({'rows': f, 'ox': base + F['ox'], 'by': F['by']})
    M['oldscar']['r'] = R; M['oldscar']['rt'] = list(DR.REND_T)
    # Two-legged monsters (M8, Dec 15): their tool already gives ox / by, and they have their own left views and swings (sword hand)
    M['skel'] = DSk.export()
    for d, v in M['skel']['v'].items():
        for f in [v['stand']] + v['walk']: check(f, 'skel ' + d); check_pal([f], M['skel']['pal'], 'skel ' + d); assert (len(f[0]), len(f)) == (len(v['stand'][0]), len(v['stand'])) or f is not v['stand']
    for d, fr in M['skel']['b'].items():
        for k in KEYS: check(fr[k]['rows'], 'skel swing %s %s' % (d, k)); check_pal([fr[k]['rows']], M['skel']['pal'], 'skel swing ' + d)
    return M


def main():
    M = build()
    out = ['// 8-direction walks and bites for the wolves, boar, rats, Gnawbone and beetles (numbers only; written by tools/wolf_export.py).',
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
