#!/usr/bin/env python3
"""Training dummy (DUMMY1, BAL2 step 6b): every class's bot hits a dummy that never dies, walks or swings (runDummy in js/sim.js).

  python3 tools/dummy.py                       every class, level 9, even to +3, 60 s and 180 s -> out/dummy.json
  python3 tools/dummy.py --only enchanter,warrior --lvl 12 --kit
  python3 tools/dummy.py --back 20             a steady 20 damage a second on you: how long you last, healing per second
  python3 tools/dummy.py --lvgap 0.1,1,0       BAL2 step 7 switch: -10%/level, pets too, no miss (option A)

Logs damage per second (you / pet), mana per second, when you'd run dry, healing per second. Bots play perfectly,
so it's a ceiling, not what a person gets. Backend only: nothing in the game shows it.
"""
import json, os, sys, time, argparse
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from check import serve
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ap = argparse.ArgumentParser()
ap.add_argument('--only', default='')
ap.add_argument('--lvl', type=int, default=9)
ap.add_argument('--gaps', default='0,1,2,3')
ap.add_argument('--secs', default='60,180')
ap.add_argument('--back', type=float, default=0)
ap.add_argument('--seeds', type=int, default=1)
ap.add_argument('--sit', type=float, default=0, help='sit when dry until mana is back to this share, e.g. 0.6 (group play: the tank holds threat)')
ap.add_argument('--kit', action='store_true')
ap.add_argument('--forks', default='')
ap.add_argument('--lvgap', default='', help='x,pet,miss e.g. 0.1,1,0')
ap.add_argument('--jobs', type=int, default=2)
ap.add_argument('--chrome', default='/usr/bin/google-chrome')
ap.add_argument('--out', default=os.path.join(ROOT, 'out', 'dummy.json'))
a = ap.parse_args()
lvgap = None
if a.lvgap:
    x, pet, miss = (a.lvgap.split(',') + ['0', '0'])[:3]
    lvgap = {'x': float(x), 'pet': int(float(pet)), 'miss': float(miss)}
opts = {'lvl': a.lvl, 'gaps': [int(g) for g in a.gaps.split(',')], 'secs': [int(s) for s in a.secs.split(',')],
        'back': a.back, 'sit': a.sit, 'seeds': a.seeds, 'kit': a.kit, 'forks': a.forks or None, 'lvgap': lvgap}
srv = serve(); url = 'http://127.0.0.1:%d/' % srv.server_address[1]

def one(cls):
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=a.chrome or None, args=['--no-sandbox'])
        ctx = b.new_context()
        ctx.add_init_script("try{localStorage.setItem('ashfen-class',JSON.stringify(%s))}catch(e){}" % json.dumps(cls))
        pg = ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto(url + 'index.html?debug'); pg.wait_for_function('window.__game')
        r = pg.evaluate('o=>runDummy(o)', opts) or {'cls': cls, 'rows': []}
        b.close()
    r['errors'] = errs[:5]
    for x in r['rows']:
        dry = ','.join('-' if d < 0 else '%g' % d for d in x['dry'])
        died = ','.join('-' if d < 0 else '%g' % d for d in x['died'])
        print('%-13s +%d %3ds  dps %6.1f (you %6.1f pet %5.1f)  mana/s %5.2f  dry %-6s  heal/s %5.1f  taken/s %5.1f  died %s  sat %ds'
              % (cls, x['gap'], x['secs'], x['dps'], x['you'], x['pet'], x['mps'], dry, x['hps'], x['tps'], died, x.get('sitT', 0)), flush=True)
    return r

with sync_playwright() as p:
    b = p.chromium.launch(executable_path=a.chrome or None, args=['--no-sandbox']); pg = b.new_page()
    pg.goto(url + 'index.html?debug'); pg.wait_for_function('window.__game')
    classes = pg.evaluate('Object.keys(CLASSES)'); b.close()
if a.only: classes = [c for c in classes if c in a.only.split(',')]
with ThreadPoolExecutor(a.jobs) as ex: res = list(ex.map(one, classes))
os.makedirs(os.path.dirname(a.out), exist_ok=True)
json.dump({'opts': opts, 'classes': res}, open(a.out, 'w'), indent=1)
srv.shutdown()
