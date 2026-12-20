"""TREE1: write js/data/trees2.js from the tree picture tools (leafy.py, and conifer.py once it exists).
Run from the repo root: python3 tools/trees2/export.py   (also writes a preview sheet to out/trees2_sheet.png)
Each picture is cropped to what it draws; ox/oy say where the trunk tile's top-left sits in it (as the old code-drawn trees)."""
import os, sys, json
sys.path.insert(0, os.path.dirname(__file__))
from common import SLOTS, rle, to_png
import leafy
mods = [leafy]
import conifer, deadoak
mods += [conifer, deadoak]
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
pics, pals = {}, {}
for m in mods + ['big']:
    for (kind, size, v), (P, pal) in (deadoak.make_big() if m == 'big' else m.make_all()).items():
        x0, y0, x1, y1 = P.crop_box()
        g = P.g[y0:y1 + 1, x0:x1 + 1]
        rows = [rle(''.join(SLOTS[i] for i in r)) for r in g]
        pics['%s|%d|%d' % (kind, size, v)] = {'w': int(x1 - x0 + 1), 'h': int(y1 - y0 + 1), 'ox': int(P.ox - x0), 'oy': int(P.oy - y0), 'sh': int(P.sh), 'rows': rows}
        pals[kind] = {k: c for k, c in pal.items() if k != '.'}
src = ("// TREE1 (Art 2, Dec 19): the new trees as pixel pictures (numbers only; written by tools/trees2/export.py from tools/trees2/).\n"
       "// pal: colour per letter for each kind; pics['kind|size|variant']: w, h, ox/oy (the trunk tile's top-left), sh (shadow), rows (run-length: '3a' = aaa).\n"
       "'use strict';\nconst TREES2=" + json.dumps({'pal': pals, 'pics': pics}, separators=(',', ':')) + ";\n")
open(os.path.join(ROOT, 'js/data/trees2.js'), 'w').write(src)
print('trees2.js', len(src) // 1024, 'KB,', len(pics), 'pictures')
