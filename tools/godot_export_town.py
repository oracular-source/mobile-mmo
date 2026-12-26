#!/usr/bin/env python3
"""Town life for Godot: quests, the wizard's tour, what the townsfolk say, and the shop numbers, from the web game's own data.

  python3 tools/godot_export_town.py        # writes godot/game/data/town.json

Runs js/data/{items,quests,tutorial,townsfolk}.js in node (never a text parser), with the Godot names for areas and monsters.
Pictures of the townsfolk are tools/godot_export_folk.py's job.
"""
import json, pathlib, subprocess

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "godot/game/data/town.json"
KIND = {"malrec": "iris"}                       # as tools/godot_convert_data.py

JS = r"""
const vm=require('vm'),fs=require('fs');
const src=['items','quests','tutorial','townsfolk'].map(f=>fs.readFileSync('js/data/'+f+'.js','utf8').replace(/^'use strict';/m,'')).join('\n');
const any=new Proxy(function(){},{get:(t,k)=>k===Symbol.toPrimitive?()=>0:any,apply:()=>any});
const real={Math,JSON,Object,Array,console};
const box=new Proxy(real,{has:()=>true,get:(t,k)=>k in t?t[k]:k===Symbol.unscopables?undefined:any});
const out=vm.runInContext(src+`;({QUESTS,QUEST_XP,QUEST_SPLIT,QUEST_CAP,TUT,TOWNSFOLK,HORSE,LOOT,ILV})`,vm.createContext(box));
const folk={};for(const k in out.TOWNSFOLK){const f=out.TOWNSFOLK[k];folk[k]={name:f.name,job:f.job,lines:f.lines};if(f.walk)folk[k].pace=f.walk.pace}
const L=out.LOOT,shop={};['enchStep','enchMax','enchFee','moveFee','orbPrice','dustPerOrb','dust','smithDust','smithCopper','autoRar'].forEach(k=>shop[k]=L[k]);
console.log(JSON.stringify({quests:out.QUESTS,quest_xp:out.QUEST_XP,quest_split:out.QUEST_SPLIT,quest_cap:out.QUEST_CAP,tut:out.TUT,folk,shop,horse:out.HORSE}));
"""


def main() -> None:
    d = json.loads(subprocess.run(["node", "-e", JS], cwd=ROOT, capture_output=True, text=True, check=True).stdout)
    zones = json.loads((OUT.parent / "generated/tuning.json").read_text())["ZONE_OF"]
    area = {web: ours for ours, web in zones.items()}
    for q in d["quests"]:
        for part in (q["boss"], q["side"]):
            if part:
                part["kinds"] = [KIND.get(k, k) for k in part["kinds"]]
                part["mark"]["area"] = area[part["mark"]["area"]]
    OUT.write_text(json.dumps({"_source": "tools/godot_export_town.py", **d}, ensure_ascii=False, indent=1) + "\n")
    print(f"{OUT.relative_to(ROOT)}: {len(d['quests'])} quests, {len(d['folk'])} townsfolk, {len(d['tut']['tour'])} stops")


if __name__ == "__main__":
    main()
