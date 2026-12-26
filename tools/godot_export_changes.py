#!/usr/bin/env python3
"""The newest days of the player changelog (js/data/changes.js) for the Godot start screen's "What's new". tools/godot_export_web.py
runs it on every build.   python3 tools/godot_export_changes.py [days]   -> godot/game/data/changes.json (needs node)"""
import json, pathlib, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / 'godot/game/data/changes.json'


def main(days: int = 4) -> None:
    js = "const fs=require('fs'),vm=require('vm');console.log(JSON.stringify(vm.runInNewContext(fs.readFileSync('js/data/changes.js','utf8')+';CHANGES')))"
    all_days = json.loads(subprocess.run(['node', '-e', js], cwd=ROOT, capture_output=True, text=True, check=True).stdout)
    OUT.write_text(json.dumps(all_days[:days], ensure_ascii=False, indent=1) + '\n')
    print(f'{OUT.relative_to(ROOT)}: {[d["date"] for d in all_days[:days]]}')


if __name__ == '__main__':
    main(*map(int, sys.argv[1:]))
