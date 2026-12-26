#!/usr/bin/env python3
"""The interface's small pictures for Godot (screen/ui/ui_icons.gd): every spell and effect shape, the Menu's and the buttons'.

  python3 tools/godot_export_ui.py          # writes godot/assets/ui/icons.json (needs node)"""
import json, pathlib, re, subprocess

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / 'godot/assets/ui/icons.json'
JS = r"""
const fs=require('fs'),vm=require('vm');
const src=fs.readFileSync('js/data/icons.js','utf8').replace(/^'use strict';/m,'');
const ui=fs.readFileSync('js/ui.js','utf8');
const menu=ui.match(/Object\.assign\(ICON_SHAPES,(\{[\s\S]*?\n\s*m_scroll:.*?\]\})\);/)[1].replace(/^\{\s*\/\/.*$/m,'{');
const hud=ui.match(/const HUD_ICONS=(\{[\s\S]*?\]\}),HUD_COL=(\{.*?\});/);
const S=vm.runInNewContext(src+';ICON_SHAPES'),M=vm.runInNewContext('('+menu+')'),H=vm.runInNewContext('('+hud[1]+')'),C=vm.runInNewContext('('+hud[2]+')');
const out={};for(const k in S)out[k]={rows:S[k]};for(const k in M)out[k]={rows:M[k]};for(const k in H)out['h_'+k]={rows:H[k],colors:C};
console.log(JSON.stringify(out));
"""


def main() -> None:
    d = json.loads(subprocess.run(['node', '-e', JS], cwd=ROOT, capture_output=True, text=True, check=True).stdout)
    for k, v in d.items():
        w = max(len(r) for r in v["rows"])
        v["rows"] = [r.ljust(w, ".") for r in v["rows"]]
        assert len({len(r) for r in v['rows']}) == 1 and len(v['rows'][0]) <= 18 and len(v["rows"]) <= 18, k
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(d, separators=(',', ':')) + '\n')
    print(f'{OUT.relative_to(ROOT)}: {len(d)} pictures')


if __name__ == '__main__':
    main()
