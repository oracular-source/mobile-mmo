#!/usr/bin/env python3
"""BAL2 passive pass: what each class's main-attack passive adds today.

Runs the normal even-level sim fights (rat, beetle, skeleton, two skeletons) twice per class:
passive on (the game as it is) and passive off (C.pass, the Monk's combo and Thornlash's vsRoot/vsSnare removed),
and prints time to kill and damage taken for each. The target (owner, Dec 20): base = before the passives,
passive used well = about 10% on top.

  python3 tools/passsim.py --only druid,bard --seeds 4      -> out/passsim.json
  python3 tools/passsim.py --set "bard.pass.x=1.8"          try a number without editing the data
"""
import json, os, sys, argparse
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from check import serve
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PASSIVE = 'warrior,cleric,enchanter,paladin,shadowknight,ranger,shaman,bard,monk,druid'
ap = argparse.ArgumentParser()
ap.add_argument('--only', default=PASSIVE)
ap.add_argument('--seeds', type=int, default=4)
ap.add_argument('--levels', default='1,2,3,4,5,6,7,8,9,10')
ap.add_argument('--fights', default='rat,beetle,skel,pair')
ap.add_argument('--set', default='', help='class.key.path=value;... applied before the "on" run')
ap.add_argument('--pre', default='', help='JS run before both runs, e.g. "BARD_SET=[\'discord\',\'dirge\']"')
ap.add_argument('--jobs', type=int, default=2)
ap.add_argument('--out', default=os.path.join(ROOT, 'out', 'passsim.json'))
a = ap.parse_args()
srv = serve(); url = 'http://127.0.0.1:%d/' % srv.server_address[1]

OFF = """cls=>{const C=CLASSES[cls];C.pass=null;C.combo=null;
  [ABI.thorn,BASE_AB.thorn].forEach(x=>{if(x){delete x.vsRoot;delete x.vsSnare}})}"""  # BASE_AB: applyForks rebuilds from it
SET = """s=>{s.split(';').filter(Boolean).forEach(kv=>{const [k,v]=kv.split('=');const p=k.split('.');
  const set=root=>{let o=root;for(let i=1;i<p.length-1;i++)o=o[p[i]];o[p[p.length-1]]=JSON.parse(v)};
  if(p[1]==='ab'){p.splice(0,2,'x');set(ABI);set(BASE_AB)}else set(CLASSES[p[0]])})}"""  # cls.ab.<id>.<key> edits an ability

def one(cls):
    out = {}
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox']); ctx = b.new_context()
        ctx.add_init_script("try{localStorage.setItem('ashfen-class',JSON.stringify(%s))}catch(e){}" % json.dumps(cls))
        pg = ctx.new_page(); pg.goto(url + 'index.html?debug'); pg.wait_for_function('window.__game')
        o = {'seeds': a.seeds, 'levels': [int(x) for x in a.levels.split(',')], 'fights': a.fights.split(',')}
        if a.pre: pg.evaluate('()=>{%s}' % a.pre)
        if a.set: pg.evaluate(SET, a.set)
        out['on'] = pg.evaluate('o=>runSim(o)', o)['rows']
        pg.evaluate(OFF, cls)
        out['off'] = pg.evaluate('o=>runSim(o)', o)['rows']
        b.close()
    on, off = out['on'], out['off']
    def tot(rows, k): return sum(r[k] for r in rows)
    both = [(x, y) for x, y in zip(on, off) if x['wins'] and y['wins']]
    kon = sum(x['kill'] for x, _ in both); koff = sum(y['kill'] for _, y in both)
    don = sum(x['dmg'] for x, _ in both); doff = sum(y['dmg'] for _, y in both)
    s = dict(cls=cls, fights=len(both), kill_off=koff / max(1, len(both)), kill_on=kon / max(1, len(both)),
             faster=(1 - kon / koff) * 100 if koff else 0, taken_less=(1 - don / doff) * 100 if doff else 0,
             deaths_on=tot(on, 'deaths'), deaths_off=tot(off, 'deaths'))
    print('%-13s fights %2d  kill off %5.1fs on %5.1fs  faster %5.1f%%  taken less %5.1f%%  deaths off %d on %d' % (
        cls, s['fights'], s['kill_off'], s['kill_on'], s['faster'], s['taken_less'], s['deaths_off'], s['deaths_on']), flush=True)
    return dict(summary=s, rows=out)

with ThreadPoolExecutor(a.jobs) as ex: res = list(ex.map(one, a.only.split(',')))
os.makedirs(os.path.dirname(a.out), exist_ok=True); json.dump(res, open(a.out, 'w'), indent=1); srv.shutdown()
