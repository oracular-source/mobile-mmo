"""Check pictures: python3 tools/drowned8/sheet.py <folder> -> turn.png, walk.png, grab.png, idle.png, death.png"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import monk8 as K
from PIL import Image
RGB = {k: tuple(int(v[i:i + 2], 16) for i in (1, 3, 5)) for k, v in K.PAL.items()}
def img(c, k, bg=(88, 86, 92)):
    im = Image.new('RGB', (K.CW, K.CH), bg); p = im.load()
    for y, r in enumerate(c):
        for x, ch in enumerate(r):
            if ch != '.': p[x, y] = RGB[ch]
    return im.resize((K.CW * k, K.CH * k), 0)
def sheet(rows, k, box, path):
    w, h = (box[2] - box[0]) * k, (box[3] - box[1]) * k; S = Image.new('RGB', (w * max(map(len, rows)), h * len(rows)))
    for j, R in enumerate(rows):
        for i, c in enumerate(R): S.paste(img(c, k).crop([b * k for b in box]), (i * w, j * h))
    S.save(path)
if __name__ == '__main__':
    o = sys.argv[1]; os.makedirs(o, exist_ok=True); b = (K.OX - 4, K.OY - 3, K.OX + 21, K.OY + 24)
    T = [K.stand(v) for v in K.DIRS]; sheet([T[:4], T[4:]], 10, b, o + '/turn.png')
    W = [K.walk(v) for v in K.DIRS]; sheet(W[:4], 5, b, o + '/walk1.png'); sheet(W[4:], 5, b, o + '/walk2.png')
    sheet([[K.grab(v)[n] for n in ('wind', 'smear', 'hit', 'rec')] for v in 'ewsn'], 6, (4, 0, 58, 42), o + '/grab.png')
    sheet([K.idle(v) for v in K.DIRS], 4, b, o + '/idle.png')
    sheet([K.fall('e'), K.fall('w'), K.sink('e'), K.sink('s')], 4, (0, 6, 61, 42), o + '/death.png')
