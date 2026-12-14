"""Draws the item-picture review sheets from every icons_*.py in this folder (each defines ICONS = {key: (label, rows)}).
python3 tools/item_icons/render.py out_dir   -> sheet.png (all icons in Grave-iron bag slots, labelled), bag.png (a bag mock), atlas.png (1x)"""
import sys, os, glob, importlib.util
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from pal import PAL
def hx(c): return tuple(int(c[i:i+2], 16) for i in (1, 3, 5))
def load():
    out = []
    for f in sorted(glob.glob(os.path.join(HERE, 'icons_*.py'))):
        sp = importlib.util.spec_from_file_location(os.path.basename(f)[:-3], f); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
        for k, (lab, rows) in m.ICONS.items(): out.append((os.path.basename(f)[6:-3], k, lab, rows))
    return out
def icon(rows):
    assert len(rows) == 16 and all(len(r) == 16 for r in rows), 'icon must be 16x16'
    im = Image.new('RGBA', (16, 16), (0, 0, 0, 0))
    for y, r in enumerate(rows):
        for x, ch in enumerate(r):
            if ch != '.': im.putpixel((x, y), hx(PAL[ch]) + (255,))
    return im
SLOT, EDGE, EDGE2 = (30, 28, 35), (58, 55, 67), (20, 19, 24)
RARE = {'white': (232, 226, 207), 'green': (95, 223, 111), 'blue': (95, 168, 255), 'pink': (255, 157, 226)}
def slot(ic, s=3, rare=None):
    W = 18 * s; im = Image.new('RGB', (W, W), SLOT); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W - 1, W - 1], outline=EDGE); d.rectangle([1, 1, W - 2, W - 2], outline=EDGE2)
    if rare: d.rectangle([0, 0, W - 1, W - 1], outline=RARE[rare]); d.rectangle([1, 1, W - 2, W - 2], outline=tuple(c // 2 for c in RARE[rare]))
    im.paste(ic.resize((16 * s, 16 * s), Image.NEAREST), (s, s), ic.resize((16 * s, 16 * s), Image.NEAREST)); return im
def main(out):
    os.makedirs(out, exist_ok=True); L = load()
    try: font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 13); fb = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 16)
    except Exception: font = fb = ImageFont.load_default()
    groups = []
    for g, k, lab, rows in L:
        if not groups or groups[-1][0] != g: groups.append((g, []))
        groups[-1][1].append((k, lab, icon(rows)))
    cols, cw, ch = 6, 120, 120 + 22
    H = sum(30 + ((len(it) + cols - 1) // cols) * ch for _, it in groups) + 10
    sh = Image.new('RGB', (cols * cw + 20, H), (21, 19, 26)); d = ImageDraw.Draw(sh); y = 10
    for g, it in groups:
        d.text((10, y), g.capitalize(), fill=(214, 176, 58), font=fb); y += 30
        for i, (k, lab, ic) in enumerate(it):
            x = 10 + (i % cols) * cw; yy = y + (i // cols) * ch
            sh.paste(slot(ic, 6), (x + 6, yy)); d.text((x + 6, yy + 112), lab, fill=(200, 194, 180), font=font)
        y += ((len(it) + cols - 1) // cols) * ch
    sh.save(os.path.join(out, 'sheet.png'))
    # bag mock: 6 x 3 at phone scale (3x) with a few rarities, like the UI round 3 bags
    flat = [ic for _, it in groups for _, _, ic in it]
    gear = [ic for g, it in groups if 'loot' not in g for _, _, ic in it]; loot = [ic for g, it in groups if 'loot' in g for _, _, ic in it]
    picks = [(gear[i * 5 % len(gear)], [None, 'green', None, 'blue', 'white', 'pink'][i % 6]) for i in range(12)] + [(l, None) for l in loot[:6]]
    bag = Image.new('RGB', (6 * 60 + 12, 3 * 60 + 12), (24, 22, 28))
    for i, (ic, r) in enumerate(picks): bag.paste(slot(ic, 3, r), (6 + (i % 6) * 60, 6 + (i // 6) * 60))
    bag.resize((bag.width * 2, bag.height * 2), Image.NEAREST).save(os.path.join(out, 'bag.png'))
    at = Image.new('RGBA', (16 * len(flat), 16)); [at.paste(ic, (16 * i, 0)) for i, ic in enumerate(flat)]; at.save(os.path.join(out, 'atlas.png'))
    print(len(flat), 'icons')
if __name__ == '__main__': main(sys.argv[1] if len(sys.argv) > 1 else 'out/icons')
