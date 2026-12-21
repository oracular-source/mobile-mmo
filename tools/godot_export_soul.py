#!/usr/bin/env python3
"""Export the death soul's pictures for Godot, pixel for pixel from js/data/sprites.js (SOUL_FR, SOUL_PAL, SOUL_FX.light).

  python3 tools/godot_export_soul.py
Writes godot/assets/soul/soul.png (4 frames of 7x10 side by side) and pool.png (the light on the ground, 2 strengths of 15x6
side by side, to be added). The pool is js/anim.js soulImgs' own formula."""
import json, pathlib, subprocess
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
JS = "const fs=require('fs'),vm=require('vm');const s=fs.readFileSync('js/data/sprites.js','utf8');" \
     "const a=s.indexOf('const SOUL_PAL='),b=s.indexOf('};',s.indexOf('const SOUL_FX='))+2;" \
     "console.log(vm.runInNewContext(s.slice(a,b)+';JSON.stringify({p:SOUL_PAL,f:SOUL_FR,l:SOUL_FX.light})'))"
d = json.loads(subprocess.run(["node", "-e", JS], cwd=ROOT, capture_output=True, text=True, check=True).stdout)
out = ROOT / "godot" / "assets" / "soul"
out.mkdir(parents=True, exist_ok=True)
rgb = lambda h: tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
w, h = len(d["f"][0][0]), len(d["f"][0])
im = Image.new("RGBA", (w * len(d["f"]), h))
for n, rows in enumerate(d["f"]):
    for y, r in enumerate(rows):
        for x, k in enumerate(r):
            if k != ".":
                im.putpixel((n * w + x, y), rgb(d["p"][k]) + (255,))
im.save(out / "soul.png")
pool = Image.new("RGB", (30, 6))
for n, k in enumerate((1, 0.85)):
    for dy in range(-3, 3):
        for dx in range(-7, 8):
            q = (dx / 6.5) ** 2 + ((dy + 0.5) / 2.6) ** 2
            ring = 3 if q < 0.15 else 2 if q < 0.45 else 1 if q < 1 else 0
            if ring:
                pool.putpixel((n * 15 + dx + 7, dy + 3), tuple(int(c * ring * k + 0.5) for c in d["l"]))
pool.save(out / "pool.png")
print("soul:", im.size, "pool:", pool.size)
