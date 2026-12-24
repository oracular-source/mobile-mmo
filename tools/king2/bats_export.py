"""The King's new bone bats into the game: tools/king2/bats.py -> js/data/kingbats2.js (4 flap frames + the dive).
  python3 tools/king2/bats_export.py"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import bats as B
KEYS = 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789'
pal = {}; out = {}
for i, n in enumerate(B.FRAMES + ['dive']):
    im = B.bat(n, wisp=(i % 3) - 1); rows = []
    for y in range(im.height):
        r = ''
        for x in range(im.width):
            p = im.getpixel((x, y))
            if p[3] == 0: r += '.'; continue
            c = '#%02x%02x%02x' % p[:3] if p[3] == 255 else 'rgba(%d,%d,%d,%.2f)' % (*p[:3], p[3] / 255)
            r += pal.setdefault(c, KEYS[len(pal)])
        rows.append(r)
    out[n] = rows
json_ = json.dumps({'pal': {k: c for c, k in pal.items()}, 'ox': B.OX, 'oy': B.OY, 'eyes': B.EYES, 'f': out}, separators=(',', ':'))
open(os.path.join(HERE, '..', '..', 'js/data/kingbats2.js'), 'w').write("// The Skeleton King's bone bats (KING2; numbers only; written by tools/king2/bats_export.py).\n'use strict';\nconst KINGBATS2=" + json_ + ";\n")
print('ok', len(json_))
