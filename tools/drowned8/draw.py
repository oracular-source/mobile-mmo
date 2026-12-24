"""The drowned monk (Dungeon 1's cistern): writes js/data/drowned8.js from monk8.py. Drawn by js/render.js (8 directions) and js/rise2.js.
  python3 tools/drowned8/draw.py"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import monk8
m, x = monk8.export(); p = os.path.join(HERE, '../../js/data/drowned8.js'); j = lambda o: json.dumps(o, separators=(',', ':'))
open(p, 'w').write("// Written by tools/drowned8/draw.py (Art 2, Dec 24): the drowned monk, Dungeon 1's cistern dead, in 8 directions (stand, sway, walk, grab),\n"
                   "// in js/data/mob_dirs.js's shape; DROWNED8 = his deaths (sink: in water, fall: on stone) and the puddle he rises from on stone.\n"
                   "'use strict';\nMOB_DIRS.drown=" + j(m) + ";\nconst DROWNED8=" + j(x) + ";\n")
print(os.path.getsize(p), 'bytes')
