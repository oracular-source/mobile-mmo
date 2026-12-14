#!/usr/bin/env python3
"""Pace check (XP1, Dec 14): how much of a level one sweep of an area gives (every spawn killed once), at a few player levels.

  python3 tools/sweep.py            Zone 1 areas
Rule (docs/pace.md): at an area's middle level one sweep should give about 0.6-1.0 of a level. Much more and players blow
through it; much less and they loop the same packs too often (add packs, or raise their level). Named, rares and bosses
are counted only when listed as spawns. Edit PLAN when a new area is added.
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from check import serve
from playwright.sync_api import sync_playwright
PLAN = {'crossroads': [1, 2, 3], 'rat_tunnel': [3, 4, 5], 'graveyard': [5, 6, 7], 'crypt': [5, 6, 7], 'wolfwood': [8, 9, 10], 'chapel': [11, 12, 13]}
JS = '''plan=>{const out={};for(const id in plan){const A=buildArea(id);out[id]={n:A.spawns.length,lv:{}};
 for(const L of plan[id]){let xp=0,c=0;A.spawns.forEach(sp=>{const lv=(sp.lv[0]+sp.lv[1])/2;if(lv>L+2||lv<L-3)return;c++;
  xp+=xpFor(Math.round(lv),TYPES[sp.type],L)*areaXP(id)});out[id].lv[L]={fights:c,share:+(xp/need(L)).toFixed(2)}}}return out}'''
srv = serve(); url = 'http://127.0.0.1:%d/index.html?debug' % srv.server_address[1]
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox']); pg = b.new_page()
    pg.goto(url); pg.wait_for_function('window.__game'); r = pg.evaluate(JS, PLAN); b.close()
print('area          spawns   level: share of a level per sweep (spawns in range)')
for id, v in r.items():
    print('%-13s %4d   ' % (id, v['n']) + '   '.join('L%s %.2f (%d)' % (L, x['share'], x['fights']) for L, x in v['lv'].items()))
