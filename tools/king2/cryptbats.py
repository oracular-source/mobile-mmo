"""The Skeleton King's bats as plain crypt bats (owner, Dec 23 23:06: "I don't want to do bone bats. I want them to be just like
regular bats, like crypt bats"): dark fur, two ears, leather wings with a scalloped edge, small purple eyes. 15 wide, so a bit
bigger than the little ones flying round the crypt. The half drawings are mirrored round the middle column, then the right wing
drops a shade (light from the top left).
  python3 tools/king2/cryptbats.py   -> js/data/kingbats2.js + /tmp/king2/cryptbats.png"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
PAL = {'k': '#0b0a0f', 'f': '#77636c', 'F': '#a08a90', 'm': '#5e4a56', 'M': '#46363f', 'b': '#a28c92', 'c': '#7e6a74', 'n': '#4c3b46', 'e': '#d8b8ff', 'w': '#ece4cc'}   # lit fur: at the crypt's true light the darker first try was only a pair of eyes
H = {   # left half, last column = his middle; the row with 'e' is the eye row
    'up': [".k......", "kbk...k.", "kmbk.kFk", "kmmbkfFf", "kMmmbfeF", ".kMmmffF", "..kkMkfF", "....kkff", "......kk"],
    'mid': ["......k.", ".....kFk", ".kkkkfFf", "kbbbbfeF", "kmmmmffF", "kMkmmkfF", ".k.kkkff", "......kk"],
    'flat': ["......k.", ".....kFk", "kkkkkfFf", "kbbbbfeF", ".kmmmffF", "..kkmkfF", "....kkff", "......kk"],
    'down': ["......k.", ".....kFk", "...kkfFf", "..kbbfeF", ".kbmmffF", "kbmmkkfF", "kmMk.kff", "kMk...kk", ".k......"],
    'dive': ["..kk....", "..kbk...", "...kbkk.", "...kmbfk", "....kmfF", ".....kFk", ".....kfF", ".....keF", "......kw", ".......k"]}
SH = {'b': 'c', 'm': 'n', 'F': 'f'}
eye = {n: next(i for i, r in enumerate(R) if 'e' in r) for n, R in H.items()}
top = max(eye.values()); bot = max(len(R) - eye[n] for n, R in H.items()); out = {}
for n, R in H.items():
    full = [r + ''.join(SH.get(c, c) for c in r[-2::-1]) for r in R]
    assert all(len(r) == 15 for r in full), n
    out[n] = ['.' * 15] * (top - eye[n]) + full + ['.' * 15] * (bot - (len(R) - eye[n]))
d = {'pal': PAL, 'ox': 7, 'oy': top, 'eyes': [[-1, 0], [1, 0]], 'f': out}
open(os.path.join(HERE, '..', '..', 'js/data/kingbats2.js'), 'w').write("// The Skeleton King's crypt bats (KING2; numbers only; written by tools/king2/cryptbats.py).\n'use strict';\nconst KINGBATS2=" + json.dumps(d, separators=(',', ':')) + ";\n")
from PIL import Image
os.makedirs('/tmp/king2', exist_ok=True); im = Image.new('RGB', (17 * 5, top + bot + 2), (42, 42, 48))
for i, n in enumerate(out):
    for y, r in enumerate(out[n]):
        for x, c in enumerate(r):
            if c != '.': im.putpixel((i * 17 + x + 1, y + 1), tuple(int(PAL[c][j:j + 2], 16) for j in (1, 3, 5)))
im.resize((im.width * 12, im.height * 12), Image.NEAREST).save('/tmp/king2/cryptbats.png'); print('ok')
