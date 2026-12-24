#!/usr/bin/env python3
"""BAL3 step 2: the level 10/12/14 skill picks ("forks"). At level 14 with the end-of-Zone-1 kit, per class:
  - all picks 'a', all 'b', and each single pick swapped to 'b' (the rest 'a')  -> option A vs B at each pick
  - each forked skill left out (picks 'a')                                     -> what the skill adds (dead button check)
  - damage share per skill (from the all-'a' run)                              -> carry skill check (no skill over ~35%)
Fights: rat, beetle, skeleton, two skeletons (runSim), at even level.

  python3 tools/picksim.py                      every class -> out/picksim.json
  python3 tools/picksim.py --only wizard --seeds 4
Measuring only: the damage counter and "leave a skill out" are patched in from here (nothing in js/ changes).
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
ap.add_argument('--level', type=int, default=14)
ap.add_argument('--seeds', type=int, default=4)
ap.add_argument('--fights', default='rat,beetle,skel,pair')
ap.add_argument('--noleave', action='store_true', help='skip the leave-one-skill-out runs')
ap.add_argument('--jobs', type=int, default=1)
ap.add_argument('--out', default=os.path.join(ROOT, 'out', 'picksim.json'))
a = ap.parse_args()
srv = serve(); url = 'http://127.0.0.1:%d/' % srv.server_address[1]

# Page-side helpers: a damage log by label (wraps hitMob) and a skill switch-off (wraps B.ready). Measuring only.
PATCH = r"""()=>{
  window.__dlog={};const h0=hitMob;
  hitMob=function(m,d,k,label,src){const b=m.hp;h0.apply(this,arguments);if(src==='npc'||src==='ally'||src==='allypet')return;
    const key=src==='pet'?'(pet)':(label||k);window.__dlog[key]=(window.__dlog[key]||0)+Math.max(0,b-Math.max(0,m.hp))};
  window.__skip=null;const r0=B.ready;B.ready=id=>id!==window.__skip&&r0(id);
}"""

def run(pg, forks, skip=None):
    pg.evaluate('o=>{forkPick=o.f;window.__skip=o.s;window.__dlog={}}', {'f': forks, 's': skip})
    r = pg.evaluate('o=>runSim(o)', {'seeds': a.seeds, 'levels': [a.level], 'fights': a.fights.split(',')})
    rows = r['rows']; dl = pg.evaluate('window.__dlog')
    w = [x for x in rows if x['wins']]
    return {'forks': forks, 'skip': skip, 'kill': sum(x['kill'] for x in w) / len(w) if w else None,
            'dmg': sum(x['dmg'] for x in rows) / len(rows), 'deaths': sum(x['deaths'] for x in rows),
            'byfight': {x['fight']: [round(x['kill'], 1), round(x['dmg'])] for x in rows}, 'dlog': dl}

def one(cls):
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox']); ctx = b.new_context()
        ctx.add_init_script("try{localStorage.setItem('ashfen-class',JSON.stringify(%s))}catch(e){}" % json.dumps(cls))
        pg = ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto(url + 'index.html?debug'); pg.wait_for_function('window.__game'); pg.evaluate(PATCH)
        pg.evaluate('()=>{inv.equip=Object.assign({},STARTER[CLS]||{},simKit());inv.ench={};inv.lv={}}')
        fk = pg.evaluate("MYFORKS.map(f=>({lvl:f.lvl,ab:f.ab,a:f.opts[0].name,b:f.opts[1].name}))")
        allA = {str(f['lvl']): 'a' for f in fk}
        res = {'cls': cls, 'forks': fk, 'allA': run(pg, allA), 'allB': run(pg, {k: 'b' for k in allA}), 'swap': {}, 'leave': {}}
        for f in fk:
            res['swap'][f['lvl']] = run(pg, dict(allA, **{str(f['lvl']): 'b'}))
            if not a.noleave: res['leave'][f['lvl']] = run(pg, allA, f['ab'])
        res['errors'] = errs[:5]; b.close()
    A = res['allA']
    print('== %s  all-a kill %.1fs dmg %.0f deaths %d | all-b kill %.1fs dmg %.0f' % (cls, A['kill'], A['dmg'], A['deaths'], res['allB']['kill'], res['allB']['dmg']), flush=True)
    for f in fk:
        s = res['swap'][f['lvl']]; l = res['leave'].get(f['lvl'])
        print('  L%d %-10s A %-16s %.1fs/%4.0f  B %-16s %.1fs/%4.0f  (B/A kill %+.0f%%, dmg %+.0f%%)%s' % (
            f['lvl'], f['ab'], f['a'], A['kill'], A['dmg'], f['b'], s['kill'], s['dmg'], (s['kill'] / A['kill'] - 1) * 100,
            (s['dmg'] / max(A['dmg'], 1) - 1) * 100,
            ('  left out: %.1fs/%4.0f' % (l['kill'], l['dmg'])) if l else ''), flush=True)
    tot = sum(A['dlog'].values()) or 1
    print('  share: ' + ', '.join('%s %.0f%%' % (k, v / tot * 100) for k, v in sorted(A['dlog'].items(), key=lambda kv: -kv[1])), flush=True)
    return res

with ThreadPoolExecutor(a.jobs) as ex: res = list(ex.map(one, a.only.split(',')))
os.makedirs(os.path.dirname(a.out), exist_ok=True); json.dump(res, open(a.out, 'w'), indent=1); srv.shutdown()
print('saved', a.out)
