#!/usr/bin/env python3
"""Export the Godot game for the web with a fresh build id (GODOT2: every build gets its own file name).

  python3 tools/godot_export_web.py            # needs `godot` 4.8 stable + its web export templates

1. Picks a build id (s + UTC date-time, e.g. s2612201532) and writes it into godot/version.gd (the one build stamp).
2. Exports the "Web" preset to godot-web/slice-<id>.html (+ .js .wasm .pck ...), so phones and GitHub Pages can't serve a
   stale cached copy under an old name.
3. Removes older builds in godot-web/ and writes godot-web/index.html: a tiny page that sends you to the newest build.
"""
import datetime, pathlib, re, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
GODOT = ROOT / "godot"
OUT = ROOT / "godot-web"
STAMP = GODOT / "version.gd"


def main() -> int:
    build = "s" + datetime.datetime.now(datetime.timezone.utc).strftime("%y%m%d%H%M")
    text = STAMP.read_text()
    STAMP.write_text(re.sub(r'const ID := "[^"]*"', f'const ID := "{build}"', text))
    OUT.mkdir(exist_ok=True)
    name = f"slice-{build}"
    r = subprocess.run(["godot", "--headless", "--path", str(GODOT), "--export-release", "Web", str(OUT / f"{name}.html")])
    if r.returncode != 0 or not (OUT / f"{name}.wasm").exists():
        print("export failed", file=sys.stderr)
        return 1
    for f in OUT.iterdir():
        if f.is_file() and not f.name.startswith(name + ".") and (f.name.startswith("slice-") or f.name.startswith("index.")):
            f.unlink()
    (OUT / "index.html").write_text(f"""<!doctype html>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="cache-control" content="no-cache">
<title>Oren's Eye (Godot)</title>
<!-- Written by tools/godot_export_web.py: always sends you to the newest build, {name}.html -->
<script>location.replace("{name}.html" + location.search + location.hash);</script>
<p><a href="{name}.html">Open the game (build {build})</a></p>
""")
    print(f"build {build}: godot-web/{name}.html")
    return 0


if __name__ == "__main__":
    sys.exit(main())
