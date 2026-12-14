"""Spell icon preview (B2 new icons, Art 1 Dec 14): draws ICON_SHAPES the way js/ui.js does (12x12 shape tinted in the
spell's colour: '#' colour, '+' 55% toward white, 'o' 35% toward black, near-black outline on every empty pixel touching it)
on the grey spell-button colour, so drafts can be judged next to today's icons.

  python3 tools/icon_sheet.py out.png                 every icon in js/data/icons.js, each in a few spell colours
  python3 tools/icon_sheet.py out.png drafts.json     plus draft shapes: {"name": {"rows": [12 strings], "col": "#rrggbb",
                                                      "label": "Starfire"}, ...} shown first, at game size and enlarged
Use load_shapes() / icon() from another tool to render a shape.
"""
import json, re, subprocess, sys, os
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
BTN = (46, 44, 52)  # spell button grey


def load_shapes():
    js = open(os.path.join(ROOT, 'js/data/icons.js')).read()
    out = subprocess.run(['node', '-e', js.replace('const ICON_SHAPES', 'global.ICON_SHAPES') +
                          ';process.stdout.write(JSON.stringify(ICON_SHAPES))'], capture_output=True, text=True, check=True)
    return json.loads(out.stdout)


def icon(rows, col):
    """14x14 RGBA icon exactly as ui.js iconURL draws it."""
    c = [int(col[i:i + 2], 16) for i in (1, 3, 5)]
    mix = lambda t, to: tuple(round(v + (to - v) * t) for v in c)
    tint = {'#': tuple(c), '+': mix(.55, 255), 'o': mix(.35, 0)}
    im = Image.new('RGBA', (14, 14), (0, 0, 0, 0)); px = im.load(); on = set()
    for y, r in enumerate(rows):
        for x, ch in enumerate(r):
            if ch in tint:
                px[x + 1, y + 1] = tint[ch] + (255,); on.add((x + 1, y + 1))
    for (a, b) in on:
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            p = (a + dx, b + dy)
            if p not in on and 0 <= p[0] < 14 and 0 <= p[1] < 14:
                px[p] = (16, 16, 18, 255)
    return im


def tile(rows, col, s):
    t = Image.new('RGB', (16 * s, 16 * s), BTN)
    t.paste(icon(rows, col).resize((14 * s, 14 * s), Image.NEAREST), (s, s), icon(rows, col).resize((14 * s, 14 * s), Image.NEAREST))
    return t


def main(out, drafts=None):
    shapes = load_shapes()
    S = 4; cols = ['#ff7a2a', '#bfe6ff', '#8fbf5a', '#6a5aa8', '#e8e2cf']
    names = sorted(shapes)
    rows_img = []
    if drafts:
        D = json.load(open(drafts))
        for n, d in D.items():
            r = Image.new('RGB', (16 * S * 2 + 16 * 8 + 240, 16 * 8), (24, 22, 28))
            r.paste(tile(d['rows'], d['col'], 8), (0, 0))
            for k, s in enumerate((2, 3)):
                r.paste(tile(d['rows'], d['col'], s), (16 * 8 + 10 + k * 60, 40))
            ImageDraw.Draw(r).text((16 * 8 + 140, 50), d.get('label', n), fill=(230, 230, 230))
            rows_img.append(r)
    per = 8
    for i in range(0, len(names), per):
        r = Image.new('RGB', (per * (16 * S + 70), 16 * S + 14), (24, 22, 28)); d = ImageDraw.Draw(r)
        for j, n in enumerate(names[i:i + per]):
            r.paste(tile(shapes[n], cols[(i + j) % len(cols)], S), (j * (16 * S + 70), 0))
            d.text((j * (16 * S + 70), 16 * S + 1), n, fill=(200, 200, 200))
        rows_img.append(r)
    W = max(r.width for r in rows_img); H = sum(r.height + 6 for r in rows_img)
    sheet = Image.new('RGB', (W, H), (24, 22, 28)); y = 0
    for r in rows_img:
        sheet.paste(r, (0, y)); y += r.height + 6
    sheet.save(out)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
