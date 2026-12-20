#!/usr/bin/env python3
"""BAL2 step 7 table: real arena fights with the mobs 0-3 levels above you, today vs the level-gap options (LVGAP).

  python3 tools/gapsim.py --only enchanter,warrior,wizard --lvl 9 --seeds 5 -> out/gapsim.json
Options: off (before Dec 20), D (live: -10%/level on spells, DoTs, pets; melee whole), A -10%/level pets too, B -20%/level pets too, C = A + 5%/level miss.
"""
import json, os, sys, argparse
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from check import serve
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ap = argparse.ArgumentParser()
ap.add_argument('--only', default='enchanter,warrior,wizard')
ap.add_argument('--lvl', type=int, default=9)
ap.add_argument('--seeds', type=int, default=5)
ap.add_argument('--fights', default='skel,pair')
ap.add_argument('--opts', default='off,D,A,B,C')
ap.add_argument('--jobs', type=int, default=2)
ap.add_argument('--out', default=os.path.join(ROOT, 'out', 'gapsim.json'))
a = ap.parse_args()
OPTS = {'off': {'x': 0, 'pet': 0, 'miss': 0, 'melee': 1}, 'D': None,  # D = the game's own LVGAP (live since Dec 20)
        'A': {'x': 0.1, 'pet': 1, 'miss': 0, 'melee': 1}, 'B': {'x': 0.2, 'pet': 1, 'miss': 0, 'melee': 1}, 'C': {'x': 0.1, 'pet': 1, 'miss': 0.05, 'melee': 1}}
srv = serve(); url = 'http://127.0.0.1:%d/' % srv.server_address[1]

def one(cls):
    out = []
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox']); ctx = b.new_context()
        ctx.add_init_script("try{localStorage.setItem('ashfen-class',JSON.stringify(%s))}catch(e){}" % json.dumps(cls))
        pg = ctx.new_page(); pg.goto(url + 'index.html?debug'); pg.wait_for_function('window.__game')
        for name, lg in [(k, v) for k, v in OPTS.items() if k in a.opts.split(',')]:
            for gap in range(4):
                if name != 'off' and gap == 0: continue  # even level is the same in every option
                r = pg.evaluate('o=>runSim(o)', {'seeds': a.seeds, 'levels': [a.lvl], 'fights': a.fights.split(','), 'gap': gap, 'lvgap': lg})
                for row in r['rows']:
                    row.update(cls=cls, opt=name, gap=gap); out.append(row)
                    print('%-10s %-5s +%d %-14s wins %d/%d deaths %d  kill %5.1fs  taken %5.0f' % (cls, name, gap, row['fight'], row['wins'], row['runs'], row['deaths'], row['kill'], row['dmg']), flush=True)
        b.close()
    return out

with ThreadPoolExecutor(a.jobs) as ex: res = sum(ex.map(one, a.only.split(',')), [])
os.makedirs(os.path.dirname(a.out), exist_ok=True); json.dump(res, open(a.out, 'w'), indent=1); srv.shutdown()
