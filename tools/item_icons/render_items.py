"""Round 2 (owner, Dec 13 23:35): ONE picture per item, matching its look on the character. Each items_*.py defines
item_icons(G) -> {item_key: (rows, pal)}: rows = 16 strings of 16 chars; pal = {letter: '#hex'} for this item's own colours
(letters not in pal come from pal.PAL; '.' clear). Draws items.png (every live item, grouped by slot, name under, rarity border)
and missing.txt. python3 tools/item_icons/render_items.py out_dir"""
import sys, os, glob, importlib.util
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from pal import PAL
from gamedata import G
from render import slot, hx
RB = {'common': 'white', 'uncommon': 'green', 'rare': 'blue', 'named': 'pink'}
def build(rows, pal):
    assert len(rows) == 16 and all(len(r) == 16 for r in rows), 'icon must be 16x16'
    im = Image.new('RGBA', (16, 16), (0, 0, 0, 0))
    for y, r in enumerate(rows):
        for x, ch in enumerate(r):
            if ch != '.': im.putpixel((x, y), hx(pal.get(ch) or PAL[ch]) + (255,))
    return im
def collect():
    got = {}
    for f in sorted(glob.glob(os.path.join(HERE, 'items_*.py'))):
        sp = importlib.util.spec_from_file_location(os.path.basename(f)[:-3], f); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
        for k, (rows, pal) in m.item_icons(G).items(): got[k] = build(rows, pal)
    return got
ORDER = ['weapon', 'head', 'chest', 'legs', 'hands', 'feet', 'offhand', 'ring', 'neck', None]
def main(out):
    os.makedirs(out, exist_ok=True); got = collect(); I = G['ITEMS']
    live = [k for k, v in I.items() if not v.get('retired')]
    try: font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 11); fb = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 15)
    except Exception: font = fb = ImageFont.load_default()
    cols, cw, chh = 8, 92, 96; secs = []
    for s in ORDER:
        ks = [k for k in live if I[k].get('slot') == s]
        if s == 'weapon': ks.sort(key=lambda k: (I[k].get('wt', ''), I[k].get('look', 0)))
        elif s: ks.sort(key=lambda k: (I[k].get('cls', ''), ['common', 'uncommon', 'rare', 'named'].index(I[k]['rar']) if I[k]['rar'] in RB else 9))
        if ks: secs.append((s or 'drops, keys, orbs', ks))
    H = sum(28 + ((len(ks) + cols - 1) // cols) * chh for _, ks in secs) + 10
    sh = Image.new('RGB', (cols * cw + 20, H), (21, 19, 26)); d = ImageDraw.Draw(sh); y = 10; miss = []
    for s, ks in secs:
        d.text((10, y), s.capitalize(), fill=(214, 176, 58), font=fb); y += 28
        for i, k in enumerate(ks):
            x = 10 + (i % cols) * cw; yy = y + (i // cols) * chh
            if k in got: sh.paste(slot(got[k], 4, RB.get(I[k]['rar'])), (x + 10, yy))
            else: miss.append(k); d.rectangle([x + 10, yy, x + 81, yy + 71], outline=(120, 40, 40)); d.text((x + 30, yy + 28), '?', fill=(200, 80, 80), font=fb)
            nm = I[k]['name']; d.text((x + 4, yy + 74), nm[:15], fill=(200, 194, 180), font=font)
            if len(nm) > 15: d.text((x + 4, yy + 85), nm[15:30], fill=(200, 194, 180), font=font)
        y += ((len(ks) + cols - 1) // cols) * chh
    sh.save(os.path.join(out, 'items.png')); open(os.path.join(out, 'missing.txt'), 'w').write('\n'.join(miss))
    print(len(got), 'item pictures;', len(miss), 'missing')
if __name__ == '__main__': main(sys.argv[1] if len(sys.argv) > 1 else 'out/items')
