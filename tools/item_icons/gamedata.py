"""Loads the game's item and look data into Python for the item pictures (IC1 round 2).
from gamedata import G   ->  G['ITEMS'], G['GEAR_LOOKS'], G['LEG_LOOKS'], G['GEAR_MAKER'], G['WEAPON_LOOKS'], G['WEAPON_PAL'],
G['WEAPON_MAKER'], G['WEAPON_HEAD45'], G['CLASS_WEAPON'], G['OFFHAND_LOOKS'], G['CLASS_GEAR'] ({class: [gear groups]}), G['RAR'].
Owner (Dec 13 23:35): each item's picture is INSPIRED by how that item looks on the character (colours, tier, boss colours),
not copied 1:1. White/green stay plain; pinks look a little better; rings/necklaces plain for now with room for stones later."""
import json, re, subprocess, os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
def _load():
    src = ''.join(open(os.path.join(ROOT, 'js/data', f)).read() for f in ('items.js', 'looks.js', 'weapons.js', 'offhands.js'))
    src = re.sub(r'\bconst ([A-Z_0-9]+)\s*=', r'global.\1=', src)
    cls = open(os.path.join(ROOT, 'js/data/classes.js')).read()
    js = src + """;const C={};const re=/([a-z]+):\\{name:'[^']*'[^\\n]*?gear:(\\[[^\\]]*\\])/g;let m;const t=""" + json.dumps(cls) + """;
while((m=re.exec(t)))C[m[1]]=eval(m[2]);
const names=['ITEMS','RAR','GEAR_LOOKS','LEG_LOOKS','GEAR_MAKER','WEAPON_LOOKS','WEAPON_PAL','WEAPON_MAKER','WEAPON_HEAD45','CLASS_WEAPON','OFFHAND_LOOKS'];
const o={CLASS_GEAR:C};for(const n of names)if(typeof global[n]!=='undefined')o[n]=global[n];console.log(JSON.stringify(o))"""
    r = subprocess.run(['node', '-e', js], capture_output=True, text=True)
    if r.returncode: raise SystemExit(r.stderr[:2000])
    return json.loads(r.stdout)
G = _load()
if __name__ == '__main__':
    for k, v in G.items(): print(k, len(v), json.dumps(v)[:300])
