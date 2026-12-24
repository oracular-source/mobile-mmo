"""The dead getting up (Art 2, Dec 23): writes js/data/rise2.js from corpse.py, skel.py and drowned.py. Drawn by js/rise2.js.
  python3 tools/rise2/draw.py
Each frame: rows (letters of the set's own palette), ax = the column that sits on the monster's x, gy = the row on its feet line."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); sys.path[:0] = [HERE, os.path.join(ROOT, 'tools')]
import corpse, skel, drowned, dir_corpse as DC, dir_skel as DS


def cut(c, cx, ground):
    xs = [x for q in c for x, ch in enumerate(q) if ch != '.']; ys = [y for y, q in enumerate(c) if any(ch != '.' for ch in q)]
    return {'rows': [''.join(c[y][min(xs):max(xs) + 1]) for y in range(min(ys), max(ys) + 1)], 'ax': cx - min(xs), 'gy': ground - min(ys)}


def used(pal, sets):
    seen = {ch for F in sets for f in F['f'] for r in f['rows'] for ch in r}; return {k: v for k, v in pal.items() if k in seen}


def pack(fr, cx, ground): f, ms = fr; return {'f': [cut(c, cx, ground) for c in f], 'ms': ms}


out = {}
cp = {v: pack(corpse.climb(v), DC.OX + 8, DC.OY + DC.GROUND) for v in ('se', 'sw')}
out['corpse'] = {'pal': used(DC.PAL, cp.values()), **cp}
sk = {}
for v in ('se', 'sw'):
    f, ms = skel.rise(v); sk[v] = pack((f[1:], ms), DS.OX + 7, DS.OY + DS.GROUND); sk[v]['heap'] = cut(f[0], DS.OX + 7, DS.OY + DS.GROUND)
    sk[v]['fall'] = pack(skel.fall(v), DS.OX + 7, DS.OY + DS.GROUND)
out['skel'] = {'pal': used(DS.PAL, [q for v in sk.values() for q in (v, v['fall'])]), **sk}
for k, R in (('monk', drowned.MONK), ('vill', drowned.VILL)):
    up = pack(drowned.rise(R, k), drowned.X0 + 8, 27); idl = pack(drowned.idle(R, k), drowned.X0 + 8, 27)
    out[k] = {'pal': used(drowned.PAL, [up, idl]), 'up': up, 'idle': idl}
for k in ('corpse', 'skel'):
    for v in ('se', 'sw'): assert abs(sum(out[k][v]['ms']) - 900) <= 6, (k, v, sum(out[k][v]['ms']))      # LIE.up, js/world.js
p = os.path.join(ROOT, 'js/data/rise2.js')
open(p, 'w').write('// Written by tools/rise2/draw.py (Art 2, Dec 23): the dead getting up. corpse = out of the open grave; skel = the cistern skeleton putting himself\n'
                   '// back together (heap, frames; fall = a death made of the same pieces, draft); monk / vill = two drafts of the drowned (front view only).\n'
                   'const RISE2_DATA=' + json.dumps(out, separators=(',', ':')) + ';\n')
print(os.path.getsize(p), 'bytes')
