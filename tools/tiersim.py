#!/usr/bin/env python3
"""BAL3 tiers table: every class's kill time in real arena fights (rat, beetle, skeleton, two skeletons)
at levels 5, 10 and 14, with the end-of-Zone-1 kit from level 10 (as a player would wear), pets counting.

  python3 tools/tiersim.py                       every class -> out/tiersim.json
  python3 tools/tiersim.py --only wizard,cleric --seeds 6
Prints each class's average kill time per level and how much slower it is than the fastest class.
"""
import json, os, sys, argparse
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from check import serve
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLASSES = 'druid,warrior,rogue,necro,cleric,enchanter,paladin,shadowknight,wizard,magician,ranger,monk,shaman,bard'
ap = argparse.ArgumentParser()
ap.add_argument('--only', default=CLASSES)
ap.add_argument('--levels', default='5,10,14')
ap.add_argument('--kitfrom', type=int, default=10, help='wear the end-of-Zone-1 kit from this level')
ap.add_argument('--seeds', type=int, default=4)
ap.add_argument('--fights', default='rat,beetle,skel,pair')
ap.add_argument('--jobs', type=int, default=2)
ap.add_argument('--out', default=os.path.join(ROOT, 'out', 'tiersim.json'))
a = ap.parse_args()
srv = serve(); url = 'http://127.0.0.1:%d/' % srv.server_address[1]

def one(cls):
    out = []
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox']); ctx = b.new_context()
        ctx.add_init_script("try{localStorage.setItem('ashfen-class',JSON.stringify(%s))}catch(e){}" % json.dumps(cls))
        pg = ctx.new_page(); pg.goto(url + 'index.html?debug'); pg.wait_for_function('window.__game')
        for L in [int(x) for x in a.levels.split(',')]:
            kit = L >= a.kitfrom
            pg.evaluate('k=>{inv.equip=k?Object.assign({},STARTER[CLS]||{},simKit()):Object.assign({},STARTER[CLS]||{});inv.ench={};inv.lv={}}', kit)
            r = pg.evaluate('o=>runSim(o)', {'seeds': a.seeds, 'levels': [L], 'fights': a.fights.split(',')})
            for row in r['rows']:
                row.update(cls=cls, kit=kit); out.append(row)
        b.close()
    return out

with ThreadPoolExecutor(a.jobs) as ex: res = sum(ex.map(one, a.only.split(',')), [])
os.makedirs(os.path.dirname(a.out), exist_ok=True); json.dump(res, open(a.out, 'w'), indent=1); srv.shutdown()
levels = [int(x) for x in a.levels.split(',')]
avg = {}
for c in a.only.split(','):
    for L in levels:
        rs = [r for r in res if r['cls'] == c and r['lvl'] == L and r['wins']]
        avg[(c, L)] = sum(r['kill'] for r in rs) / len(rs) if rs else float('nan')
        avg[(c, L, 'd')] = sum(r['deaths'] for r in res if r['cls'] == c and r['lvl'] == L)
best = {L: min(avg[(c, L)] for c in a.only.split(',')) for L in levels}
print('%-13s' % 'class' + ''.join('  L%-2d kill  x slower deaths' % L for L in levels))
for c in sorted(a.only.split(','), key=lambda c: sum(avg[(c, L)] / best[L] for L in levels)):
    print('%-13s' % c + ''.join('  %8.1fs %6.2f %5d' % (avg[(c, L)], avg[(c, L)] / best[L], avg[(c, L, 'd')]) for L in levels))
