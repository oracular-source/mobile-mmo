#!/usr/bin/env python3
"""Pack an area's thing pictures (trees, buildings, props) into one sheet for Godot.

Why: the phone's graphics chip gets one "draw call" per run of pictures that share a texture. With 380 separate PNGs,
every tree is its own call (his S23+ report, Dec 20: 150-300 calls a frame, 60-90 fps). From one sheet, Godot draws
runs of trees in a single call. Pixels are copied 1:1 with a 1 px clear gap, nothing scaled.

    python3 tools/godot_pack_atlas.py crossroads
writes godot/assets/<area>/things_atlas.png and adds "atlas": [x, y, w, h] to every entry of things.json.
Re-run after tools/godot_export_area.py (it writes things.json fresh, without the sheet places).
"""
import json, pathlib, sys
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent


def pack(area: str) -> None:
    d = ROOT / "godot" / "assets" / area
    things = json.loads((d / "things.json").read_text())
    imgs = sorted({t["img"] for t in things})
    pics = {n: Image.open(d / n).convert("RGBA") for n in imgs}
    W, GAP = 1024, 1
    order = sorted(imgs, key=lambda n: (-pics[n].height, -pics[n].width))
    x = y = row_h = 0
    spot = {}
    for n in order:
        w, h = pics[n].size
        if x + w > W:
            x, y, row_h = 0, y + row_h + GAP, 0
        spot[n] = (x, y, w, h)
        x += w + GAP
        row_h = max(row_h, h)
    H = y + row_h
    H = 1 << (H - 1).bit_length()          # power of two height: safest on older phones' WebGL
    sheet = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for n, (x, y, w, h) in spot.items():
        sheet.paste(pics[n], (x, y))
    sheet.save(d / "things_atlas.png")
    for t in things:
        t["atlas"] = list(spot[t["img"]])
    (d / "things.json").write_text(json.dumps(things, separators=(",", ":")))
    print(f"{area}: {len(imgs)} pictures -> things_atlas.png {W}x{H}")


if __name__ == "__main__":
    for a in sys.argv[1:] or ["crossroads"]:
        pack(a)
