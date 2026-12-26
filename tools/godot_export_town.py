#!/usr/bin/env python3
"""Town life for Godot: quests, the wizard's tour, what the townsfolk say, and the shop numbers, from the web game's own data.

  python3 tools/godot_export_town.py        # writes godot/game/data/town.json

Runs js/data/{items,quests,tutorial,townsfolk}.js in node (never a text parser), with the Godot names for areas and monsters.
Pictures of the townsfolk are tools/godot_export_folk.py's job.
"""
import json, pathlib, subprocess

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "godot/game/data/town.json"
# Lines that point at something this build has elsewhere. Drop each once the Grave-iron UI puts it back where the web has it.
WORDS = {
    "Your bags are on your portrait. When new loot comes in, it'll tell you.": "Your bags are down there, bottom right. When new loot comes in, they'll tell you.",
    "Tap your picture, top left. That opens your bags.": "Tap your bags, bottom right.",
    "Tap a thing to leave it with me, tap again to take it back. The ✕ closes it.": "Tap a thing to leave it with me, tap again to take it back. Close it when you're done.",
}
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
// The rest of the horse isn't in the data files: how fast it is (js/state.js), its colours and their names (js/world.js, js/mount.js).
const one=(f,re)=>vm.runInNewContext('('+fs.readFileSync('js/'+f,'utf8').match(re)[1]+')');
const speed=one('state.js',/const MOUNT_X=([\d.]+)/),names=one('mount.js',/const COAT_NAME=(\{.*?\})/),coats=one('world.js',/const HORSE_COATS=(\[.*?\])/).map(c=>[c,names[c]]);
console.log(JSON.stringify({quests:out.QUESTS,quest_xp:out.QUEST_XP,quest_split:out.QUEST_SPLIT,quest_cap:out.QUEST_CAP,tut:out.TUT,folk,shop,horse:{...out.HORSE,speed,coats}}));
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
    left = dict(WORDS)
    for stop in d["tut"]["tour"]:
        for line in stop["lines"]:
            line["text"] = left.pop(line["text"], line["text"])
    assert not left, f"the web changed these lines, look again: {list(left)}"
    OUT.write_text(json.dumps({"_source": "tools/godot_export_town.py", **d}, ensure_ascii=False, indent=1) + "\n")
    print(f"{OUT.relative_to(ROOT)}: {len(d['quests'])} quests, {len(d['folk'])} townsfolk, {len(d['tut']['tour'])} stops")


if __name__ == "__main__":
    main()
