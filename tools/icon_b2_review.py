"""B2 icon review pictures (Art 1, Dec 14): for each new spell, take A and take B shown big, and each sitting in its
class's real 8-spell bar (the class's default loadout from js/data/classes.js, the new icon in its own slot), at the
game's look (tools/icon_sheet.py draws exactly what js/ui.js draws).

  python3 tools/icon_b2_review.py out_dir drafts1.json [drafts2.json ...]   -> out_dir/v<ver>-b2-icon-<spell>.png
Draft keys are <ability id>_<take>, e.g. starfire_a (ability ids from classes.js).
"""
import json, subprocess, sys, os
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from icon_sheet import load_shapes, tile, ROOT

VER = 'v0.434'  # drafts are named after the live version (no game change)


def classes():
    js = open(os.path.join(ROOT, 'js/data/classes.js')).read()
    code = ("global.window={};" + js.replace('const CLASSES', 'global.CLASSES') +
            ";const o={};for(const k in CLASSES){const C=CLASSES[k];o[k]={name:C.name,loadout:C.loadout,ab:{}};"
            "(C.abilities||[]).forEach(a=>o[k].ab[a.id]={icon:a.icon,col:a.col,name:a.name,short:a.short})}"
            "process.stdout.write(JSON.stringify(o))")
    return json.loads(subprocess.run(['node', '-e', code], capture_output=True, text=True, check=True).stdout)


def main(out, files):
    shapes = load_shapes(); C = classes(); D = {}
    for f in files:
        D.update(json.load(open(f)))
    spells = {}
    for k, d in D.items():
        sid, take = k.rsplit('_', 1); spells.setdefault(sid, {})[take] = d
    made = []
    for sid, takes in spells.items():
        cls = next(c for c in C.values() if sid in c['ab'])
        lo = list(cls['loadout'])
        if sid not in lo:
            lo[-1] = sid  # a spell not in the default bar takes the last slot for the picture
        S = 3; cell = 16 * S + 6
        rows = []
        for t in sorted(takes):
            d = takes[t]
            r = Image.new('RGB', (16 * 8 + 20 + 8 * cell + 10, 16 * 8 + 26), (24, 22, 28)); g = ImageDraw.Draw(r)
            r.paste(tile(d['rows'], d['col'], 8), (0, 20))
            g.text((0, 2), 'Take ' + t.upper(), fill=(235, 235, 235))
            for i, a in enumerate(lo):
                ab = cls['ab'][a]
                rr, col = (d['rows'], d['col']) if a == sid else (shapes.get(ab['icon']), ab['col'])
                x = 16 * 8 + 20 + i * cell
                if rr:
                    r.paste(tile(rr, col, S), (x, 20 + 32))
                if a == sid:
                    g.rectangle((x - 2, 20 + 30, x + 16 * S + 1, 20 + 32 + 16 * S + 1), outline=(255, 214, 90))
                g.text((x, 20 + 32 + 16 * S + 3), ab['short'][:7], fill=(200, 200, 200))
            g.text((16 * 8 + 20, 22), cls['name'] + ' bar (real size x3)', fill=(160, 160, 170))
            rows.append(r)
        W = max(r.width for r in rows); H = sum(r.height + 10 for r in rows)
        im = Image.new('RGB', (W, H), (24, 22, 28)); y = 0
        for r in rows:
            im.paste(r, (0, y)); y += r.height + 10
        p = os.path.join(out, '%s-b2-icon-%s.png' % (VER, sid)); im.save(p); made.append(p)
    print('\n'.join(made))


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2:])
