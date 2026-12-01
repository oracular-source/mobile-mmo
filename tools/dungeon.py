#!/usr/bin/env python3
"""Dungeon 1 run for every class (Balance lane): runDungeon in js/sim.js, the whole monastery including Malrec's finale.

  python3 tools/dungeon.py                     every class, 1 seed, level 15 -> out/dungeon.json
  python3 tools/dungeon.py --only druid,rogue  just these
  python3 tools/dungeon.py --seeds 2 --lvl 14
  python3 tools/dungeon.py --kit --mix ABA,BAB,AAB,BBA   mixed level 10/12/14 picks

Keep it short (owner, Nov 28): one seed answers most questions.
"""
import json, os, sys, time, argparse
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from check import serve
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ap = argparse.ArgumentParser()
ap.add_argument('--only', default='')
ap.add_argument('--seeds', type=int, default=1)
ap.add_argument('--lvl', type=int, default=15)
ap.add_argument('--kit', action='store_true', help='wear a typical end-of-Zone-1 kit (best blues, 3 pinks)')
ap.add_argument('--forks', default='', help="level 10+ choices: '' none, a, b, or 'ab' (one run with every A, one with every B)")
ap.add_argument('--mix', default='', help="mixed level 10/12/14 picks, comma list, e.g. ABA,BAB,AAB,BBA (one run each)")
ap.add_argument('--wade-finale', action='store_true', help="Malrec's fight wades the whole time (finale flood)")
ap.add_argument('--jobs', type=int, default=4)
ap.add_argument('--chrome', default='/usr/bin/google-chrome')
ap.add_argument('--out', default=os.path.join(ROOT, 'out', 'dungeon.json'))
a = ap.parse_args()

srv = serve(); url = 'http://127.0.0.1:%d/' % srv.server_address[1]

def one(job):
    cls, fk = job
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=a.chrome or None, args=['--no-sandbox'])
        ctx = b.new_context()
        ctx.add_init_script("try{localStorage.setItem('ashfen-class',JSON.stringify(%s))}catch(e){}" % json.dumps(cls))
        pg = ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto(url + 'index.html?debug'); pg.wait_for_function('window.__game')
        t = time.time()
        # a 3-letter pattern (ABA) means level 10 / 12 / 14 picks; 'a' or 'b' alone picks that side everywhere
        fo = {str(l): c.lower() for l, c in zip((10, 12, 14), fk)} if fk and len(fk) == 3 else (fk or None)
        r = pg.evaluate('o=>runDungeon(o)', {'seeds': a.seeds, 'lvl': a.lvl, 'kit': a.kit, 'forks': fo, 'wadeFinale': a.wade_finale}) or {'cls': cls, 'runs': []}
        b.close()
    r['secs'] = round(time.time() - t); r['errors'] = errs[:5]; r['pat'] = fk

    for x in r['runs']:
        print('%-13s %-3s %5.1f min  deaths %d  %s' % (cls, fk or '-', x['min'], x['deaths'], ' | '.join('%s: %s' % (k, v.strip()) for k, v in x['named'].items())), flush=True)
    return r

with sync_playwright() as p:
    b = p.chromium.launch(executable_path=a.chrome or None, args=['--no-sandbox']); pg = b.new_page()
    pg.goto(url + 'index.html?debug'); pg.wait_for_function('window.__game')
    classes = pg.evaluate('Object.keys(CLASSES)'); b.close()
if a.only: classes = [c for c in classes if c in a.only.split(',')]
pats = (list(a.forks) if a.forks else []) + [m.strip().upper() for m in a.mix.split(',') if m.strip()]
jobs = [(c, f) for c in classes for f in (pats or [''])]
with ThreadPoolExecutor(a.jobs) as ex: res = list(ex.map(one, jobs))
os.makedirs(os.path.dirname(a.out), exist_ok=True)
json.dump(res, open(a.out, 'w'), indent=1)
srv.shutdown()
