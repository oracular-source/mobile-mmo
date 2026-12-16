"""Writes js/data/item_icons.js from the approved item pictures (IC1, owner approved round 2 on Dec 13).
ITEM_ICONS[item] = [16 rows joined by '|', {letter: colour} for this item]; ITEM_ICON_PAL = the shared letters.
Drawn in the bag and gear squares by itemPic in js/ui.js (rarity = square border).
python3 tools/item_icons/export.py"""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); sys.path.insert(0, HERE)
from pal import PAL
from gamedata import G
import glob, importlib.util
out = {}
for f in sorted(glob.glob(os.path.join(HERE, 'items_*.py'))):
    sp = importlib.util.spec_from_file_location(os.path.basename(f)[:-3], f); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
    for k, (rows, pal) in m.item_icons(G).items():
        used = set(''.join(rows)) - {'.'}
        p = {c: pal[c] for c in sorted(used) if c in pal and pal[c] != PAL.get(c)}
        out[k] = ['|'.join(rows), p]
live = [k for k, v in G['ITEMS'].items() if not v.get('retired')]
miss = [k for k, v in G['ITEMS'].items() if k not in out and v.get('pic') not in out]   # `pic` = borrows another item's picture; retired pieces count too (UI2)
if miss: raise SystemExit('no picture for: ' + ', '.join(miss))
js = ("// DATA ONLY (written by tools/item_icons/export.py, do not edit by hand). Item pictures for the bag and gear squares\n"
      "// (IC1, owner approved Dec 13): one 16x16 picture per item, drawn from how it looks on the character. ITEM_ICONS[item] =\n"
      "// [16 rows joined by '|', {letter: colour} for this item]; letters it doesn't list come from ITEM_ICON_PAL; '.' is clear.\n"
      "// Rarity is shown by the square's border, not in the picture. Drawn by itemPic (js/ui.js).\n'use strict';\n"
      "const ITEM_ICON_PAL=" + json.dumps(PAL, separators=(',', ':')) + ";\n"
      "const ITEM_ICONS={\n" + ',\n'.join(' %s:%s' % (k, json.dumps(v, separators=(',', ':'))) for k, v in sorted(out.items())) + "\n};\n")
open(os.path.join(ROOT, 'js/data/item_icons.js'), 'w').write(js)
print(len(out), 'pictures,', len(js) // 1024, 'KB')
