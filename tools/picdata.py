"""Pictures as game data (Art 2, BOAR1, Dec 20): turn a drawn picture into a small text grid the game paints pixel for
pixel (js/area.js drawPic), so a picture made in a draft tool goes into the game unchanged (and carries to Godot as a
picture, not as drawing code).

  encode(pixels, ox, oy) -> {ox, oy, w, h, pal, rows}
    pixels: {(x, y): (r, g, b, a)} in the object's own coordinates (0,0 = its footprint's top-left, game px)
    ox, oy: where the grid's top-left sits in those coordinates; pal: CSS colours; rows: one string per row,
    '.' = nothing, any other character = pal[KEY.index(char)].
Semi-see-through pixels (shadows) keep their alpha as an rgba() colour, so the ground shows through as in the draft.
"""
import json

KEY = '0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ!#$%&()*+,-/:;<=>?@[]^_`{|}~' + ''.join(chr(c) for c in range(0xC0, 0x180) if c not in (0xD7, 0xF7))  # past 90 colours: Latin letters (one character each)

def css(c):
    if len(c) == 3 or c[3] >= 255: return '#%02x%02x%02x' % tuple(c[:3])
    return 'rgba(%d,%d,%d,%.2f)' % (c[0], c[1], c[2], c[3] / 255)

def encode(pixels, ox=None, oy=None):
    xs = [x for x, y in pixels]; ys = [y for x, y in pixels]
    x0 = min(xs) if ox is None else ox; y0 = min(ys) if oy is None else oy
    w, h = max(xs) - x0 + 1, max(ys) - y0 + 1
    pal = []; rows = []
    for y in range(y0, y0 + h):
        s = ''
        for x in range(x0, x0 + w):
            c = pixels.get((x, y))
            if c is None: s += '.'; continue
            k = css(c)
            if k not in pal: pal.append(k)
            i = pal.index(k)
            if i >= len(KEY): raise ValueError('more than %d colours in one picture' % len(KEY))
            s += KEY[i]
        rows.append(s.rstrip('.'))
    return {'ox': x0, 'oy': y0, 'w': w, 'h': h, 'pal': pal, 'rows': rows}

def js(name, pics, note):
    """A js/data file: `const NAME={key: picture, ...};` with one picture row per line (readable diffs)."""
    out = ['// ' + note, "'use strict';", 'const %s={' % name]
    for k, p in pics.items():
        out.append('  %s:{ox:%d,oy:%d,w:%d,h:%d,pal:%s,rows:[' % (json.dumps(k), p['ox'], p['oy'], p['w'], p['h'], json.dumps(p['pal'], separators=(',', ':'))))
        out += ['    %s,' % json.dumps(r) for r in p['rows']]
        out.append('  ]},')
    out.append('};')
    return '\n'.join(out) + '\n'
