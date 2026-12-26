#!/usr/bin/env python3
"""Web baseline for the Godot port check (GODOT2 "How we'll know it works": per-class numbers within ~5% of the web game).

  python3 tools/godot_web_baseline.py                 Warrior duels + 5-minute crossroads walk -> /tmp/web_sim_warrior.json
                                                     and docs/research/godot2/web_baseline_warrior.json
  python3 tools/godot_web_baseline.py --seeds 5       quicker
  python3 tools/godot_web_baseline.py --cls druid,monk --seeds 10
                                                     other classes ("all" = every one but the Warrior): duels against
                                                     same-level crossroads monsters (CLASS_DUELS) and one pair, merged into
                                                     docs/research/godot2/web_baseline_classes.json (sim_class.gd reads it)

Drives the game's own sim (js/sim.js: simBegin / simFight / simEnd, the Warrior bot in BOTS) headless in Chrome.
Nothing in js/ or index.html is changed: the counters (abilities used, monster swings that land, damage dealt) are
wrappers this script puts around cast / hurtPlayer / hitMob inside the page for the run, then takes off again.
The bot's decision order is written out in docs/research/godot2/web_baseline_warrior.md for the Godot runner to copy.
"""
import json, os, re, sys, subprocess, argparse, statistics as stats
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from check import serve
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ap = argparse.ArgumentParser()
ap.add_argument('--seeds', type=int, default=20)
ap.add_argument('--pace-seeds', type=int, default=5)
ap.add_argument('--pace-secs', type=float, default=300)
ap.add_argument('--cls', default='warrior', help='warrior, or a comma list of other classes, or all')
ap.add_argument('--chrome', default='/usr/bin/google-chrome')
ap.add_argument('--out', default='/tmp/web_sim_warrior.json')
ap.add_argument('--doc', default=os.path.join(ROOT, 'docs', 'research', 'godot2', 'web_baseline_warrior.json'))
ap.add_argument('--classes-doc', default=os.path.join(ROOT, 'docs', 'research', 'godot2', 'web_baseline_classes.json'))
a = ap.parse_args()

SEED0 = 1000  # the same seeds runSim uses: fight s uses seedRng(1000+s)
# Scenario 1 grid. Rat and beetle at the levels in their mobs.js entry (rat lv [1,2], beetle lv [2,3]);
# Ironshell at its crossroads spawn level 7 (map line "named ironshell 7 12 4") against a Warrior at 5, 6, 7.
DUELS = [(wl, t, ml) for wl in (1, 2, 3, 4, 5) for t, mls in (('rat', (1, 2)), ('beetle', (2, 3))) for ml in mls] + \
        [(wl, 'ironshell', 7) for wl in (5, 6, 7)]

# The other classes: [level, monster, monster level, how many]. Four levels, so most of the kit is in by the last one.
CLASS_DUELS = [(l, t, l, 1) for l in (2, 5, 8, 12) for t in ('rat', 'beetle')] + [(8, 'rat', 8, 2)]
ALL = ['paladin', 'shadowknight', 'cleric', 'druid', 'shaman', 'rogue', 'monk', 'ranger', 'bard', 'wizard', 'necro',
       'magician', 'enchanter']

JS = r"""
(o)=>{
  // KILLSPEED1: the web's Rogue bot looks for a Backstab on the very tick its 6 s cooldown ends (four 1.5 s waits after the opener) and
  // misses it by one tick, then Stabs instead. A tap waits that tick out (cast() queues it), so here the bot does too.
  if(BOTS.rogue&&!BOTS.rogue.waits){const T0=BOTS.rogue.think;BOTS.rogue.waits=1;BOTS.rogue.think=function(st){const t=B.target();
    if(t&&(t.stun>0||t.lost>0)&&player.cds.backstab>0&&player.cds.backstab<0.1&&!(player.gcd>0))return;return T0.call(this,st)}}
  const keep=simBegin(),C0=cast,H0=hurtPlayer,M0=hitMob;let on=false,cnt={},hits=0,dealt=0;
  cast=function(ab,q){const r=C0(ab,q);if(on&&r&&ab)cnt[ab.id]=(cnt[ab.id]||0)+1;return r};
  hurtPlayer=function(m){if(on)hits++;return H0(m)};
  hitMob=function(m,d,k,l,s){const h=m.hp;M0(m,d,k,l,s);if(on&&s!=='pet'&&s!=='npc')dealt+=Math.max(0,h-Math.max(0,m.hp))};
  const fight=(type,lv,L,seed,n)=>{cnt={};hits=0;dealt=0;on=true;
    let r;try{r=simFight({id:type,mobs:Array(n||1).fill(type),lv:lv},L,seed,'')}finally{on=false}
    return{win:!!r.win,death:!!r.death,timeout:!!r.timeout,t:r.t,dmg:r.dmg,rest:r.rest||0,
      xp:r.win?xpPay(lv,TYPES[type],L,'crossroads'):0,swings:cnt[loadout[0]]||0,abilities:Object.assign({},cnt),mobHits:hits,dealt:dealt}};
  const out={duels:[],pace:[],meta:{}};
  try{
    o.duels.forEach(d=>{const rs=[];for(let s=0;s<o.seeds;s++)rs.push(fight(d[1],d[2],d[0],o.seed0+s,d[3]));out.duels.push({warrior:d[0],mob:d[1],mobLv:d[2],n:d[3]||1,runs:rs})});
    // Scenario 2: the pace sim's crossroads rules (paceRun in js/sim.js), from the start spot, cut at o.secs game seconds.
    const A=buildArea('crossroads'),list=paceList('crossroads'),st=MAPS.crossroads.startAt;
    out.meta.start={x:st[0]*T+8,y:st[1]*T+8};out.meta.spawns=list.map(sp=>[sp.type,sp.lv,Math.round(sp.x),Math.round(sp.y),sp.named?1:0]);
    for(let ps=1;ps<=o.paceSeeds;ps++){
      let L=1,xp=0,time=0,deaths=0,fights=0,kills=0,walk=0,px=out.meta.start.x,py=out.meta.start.y,lap=0;const log=[],lost={};
      const gain=n=>{xp+=n;while(L<LEVEL_CAP&&xp>=need(L)){xp-=need(L);L++}};
      while(time<o.secs&&lap<20){lap++;let any=false;
        for(const sp of list){if(time>=o.secs)break;
          seedRng(ps*7919+fights*31+kills*17+1);const lv=sp.lv[0]+Math.floor(rng()*(sp.lv[1]-sp.lv[0]+1));
          if(lv>L+(sp.named?1:2)||lv<L-3)continue;if(sp.named&&lost[sp.type]>=L)continue;any=true;
          const w=Math.hypot(sp.x-px,sp.y-py)*1.4/PSPEED;time+=w;walk+=w;px=sp.x;py=sp.y;let won=false;
          for(let tr=0;tr<2&&!won;tr++){fights++;const L0=L,r=fight(sp.type,lv,L,ps*104729+fights);time+=r.t+r.rest;
            if(r.win){won=true;kills++;gain(r.xp)}else if(r.death){deaths++;xp=Math.max(0,xp-Math.floor(need(L)*0.1));time+=PACE_DEATH}
            log.push(Object.assign({at:Math.round(time*10)/10,L:L0,mob:sp.type,mobLv:lv},r))}
          if(!won&&sp.named)lost[sp.type]=L}
        if(!any)break}
      out.pace.push({seed:ps,secs:time,walk:walk,level:L,xpInLevel:xp,deaths:deaths,kills:kills,fights:fights,laps:lap,log:log})}
    out.meta.version=(document.body.innerHTML.match(/Prototype (v[0-9.]+)/)||[])[1]||null;
    out.meta.consts={SIM_DT:SIM_DT,GCD:GCD,PSPEED:PSPEED,PACE_DEATH:PACE_DEATH,T:T,areaXP:areaXP('crossroads'),
      need:[1,2,3,4,5,6,7,8].map(need),starter:STARTER[CLS]||{},warrior:CLASSES.warrior};
  }finally{cast=C0;hurtPlayer=H0;hitMob=M0;simEnd(keep)}
  return out}
"""


def summ(runs):
    def ms(k, rs):
        v = [r[k] for r in rs]
        if not v: return None
        return {'mean': round(stats.mean(v), 2), 'sd': round(stats.pstdev(v), 2), 'min': round(min(v), 2), 'max': round(max(v), 2)}
    wins = [r for r in runs if r['win']]
    ab = {}
    for r in runs:
        for k, n in r['abilities'].items(): ab[k] = ab.get(k, 0) + n
    return {'runs': len(runs), 'wins': len(wins), 'deaths': sum(r['death'] for r in runs), 'timeouts': sum(r['timeout'] for r in runs),
            'ttk_s_wins': ms('t', wins), 'dmg_taken': ms('dmg', runs), 'xp': ms('xp', runs), 'swings': ms('swings', runs),
            'mob_hits_landed': ms('mobHits', runs), 'dealt': ms('dealt', runs), 'rest_s_wins': ms('rest', wins),
            'abilities_mean_per_fight': {k: round(n / len(runs), 2) for k, n in sorted(ab.items())}}


def run_classes(names):
    """Duels for classes other than the Warrior, one fresh page each (the web game fixes its class when it loads)."""
    srv = serve(); url = 'http://127.0.0.1:%d/index.html?debug' % srv.server_address[1]
    try: doc = json.load(open(a.classes_doc))
    except Exception: doc = {'what': 'Web kill times per class for the Godot port check: tools/godot_web_baseline.py --cls all', 'classes': {}}
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=a.chrome or None, args=['--no-sandbox'])
        for cls in names:
            ctx = b.new_context()
            ctx.add_init_script("try{localStorage.setItem('ashfen-class',JSON.stringify('%s'))}catch(e){}" % cls)
            pg = ctx.new_page()
            pg.on('pageerror', lambda e: print('PAGE ERROR', e))
            pg.goto(url); pg.wait_for_function('window.__game'); pg.set_default_timeout(0)
            raw = pg.evaluate(JS, {'duels': CLASS_DUELS, 'seeds': a.seeds, 'seed0': SEED0, 'paceSeeds': 0, 'secs': 0})
            ctx.close()
            rows = []
            for d in raw['duels']:
                r = summ(d['runs'])
                rows.append({'level': d['warrior'], 'mob': d['mob'], 'mobLv': d['mobLv'], 'n': d['n'], 'runs': r['runs'],
                             'wins': r['wins'], 'deaths': r['deaths'], 'ttk': r['ttk_s_wins'], 'dmg_taken': r['dmg_taken'],
                             'swings': r['swings'], 'abilities': r['abilities_mean_per_fight']})
                print('%-12s L%-2d vs %d %-7s win %2d/%d  ttk %s  dmg %s  %s' % (cls, d['warrior'], d['n'], d['mob'], r['wins'],
                      r['runs'], r['ttk_s_wins'] and r['ttk_s_wins']['mean'], r['dmg_taken']['mean'], r['abilities_mean_per_fight']), flush=True)
            doc['classes'][cls] = {'game_version': raw['meta'].get('version'), 'seeds': a.seeds, 'duels': rows}
        b.close()
    srv.shutdown()
    json.dump(doc, open(a.classes_doc, 'w'), indent=1, sort_keys=True)


if a.cls != 'warrior':
    run_classes(ALL if a.cls == 'all' else a.cls.split(','))
    sys.exit(0)

srv = serve(); url = 'http://127.0.0.1:%d/' % srv.server_address[1]
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=a.chrome or None, args=['--no-sandbox'])
    ctx = b.new_context()
    ctx.add_init_script("try{localStorage.setItem('ashfen-class',JSON.stringify('warrior'))}catch(e){}")
    pg = ctx.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(url + 'index.html?debug'); pg.wait_for_function('window.__game')
    pg.set_default_timeout(0)
    raw = pg.evaluate(JS, {'duels': DUELS, 'seeds': a.seeds, 'seed0': SEED0, 'paceSeeds': a.pace_seeds, 'secs': a.pace_secs})
    b.close()
srv.shutdown()

try: commit = subprocess.check_output(['git', 'rev-parse', '--short', 'HEAD'], cwd=ROOT, text=True).strip()
except Exception: commit = None
meta = raw['meta']
duels = [dict(warrior=d['warrior'], mob=d['mob'], mobLv=d['mobLv'], seeds=[SEED0, SEED0 + a.seeds - 1], **summ(d['runs'])) for d in raw['duels']]
pace = []
for r in raw['pace']:
    ab = {}
    for f in r['log']:
        for k, n in f['abilities'].items(): ab[k] = ab.get(k, 0) + n
    pace.append({k: (round(v, 2) if isinstance(v, float) else v) for k, v in r.items() if k != 'log'} |
                {'dmg_taken': round(sum(f['dmg'] for f in r['log']), 1), 'swings': sum(f['swings'] for f in r['log']),
                 'xp_total': sum(f['xp'] for f in r['log']), 'abilities': ab,
                 'fight_log': [{k: (round(v, 2) if isinstance(v, float) else v) for k, v in f.items()} for f in r['log']]})
header = {
    'what': 'Web game reference numbers for the Godot port check (GODOT2: per-class sim numbers within ~5%). Warrior, solo.',
    'game_version': meta.get('version'), 'commit': commit,
    'tool': 'python3 tools/godot_web_baseline.py --seeds %d --pace-seeds %d --pace-secs %g' % (a.seeds, a.pace_seeds, a.pace_secs),
    'bot': ('js/sim.js BOTS.warrior via simFight, decision order in docs/research/godot2/web_baseline_warrior.md. '
            'B.counter() (boss telegraphs) runs first each tick, then BOTS.warrior.think. No separate auto-attack: settings.autoCast is '
            'off during sims and the bot taps Strike itself whenever the global cooldown is free ("swings" = Strike casts).'),
    'kit': 'simBegin: inv.equip = STARTER.warrior (the starter kit) only; no other gear, no forks, no gap (simGap 0), dev.god off.',
    'fight_rules': ('simFight: fixed step SIM_DT=1/30 s; arena zone; player reset to the level with full HP, xp frozen (no level-ups '
                    'mid-fight); mob spawned 80 px east of the player at the given level; timeout 240 s (420 s for named). '
                    'Kill time counts from the spawn to the last mob dead. After a win, sit until 80% health (rest_s).'),
    'seeds': 'duel fight s uses seedRng(%d+s), s=0..%d. Pace seed k: pick roll seedRng(k*7919+fights*31+kills*17+1), fight seedRng(k*104729+fights).' % (SEED0, a.seeds - 1),
    'xp': "xpPay(mobLv, def, warriorLv, 'crossroads') on a win (the game's own pay rule, crossroads area knob), 0 on a loss.",
    'fields': {'ttk_s_wins': 'kill time, wins only', 'dmg_taken': 'health lost during the fight', 'swings': 'Strike casts',
               'mob_hits_landed': 'monster melee hits that reached hurtPlayer', 'dealt': 'damage the Warrior dealt (capped at the mob health left)',
               'abilities_mean_per_fight': 'successful casts per fight, by ability id'},
    'pace': ('Scenario 2 is not a real walk: the web sim has no scripted map route. It is paceRun\'s crossroads rule: spawns in '
             'paceList order (lowest level first, named last), skip if mob level > L+2 (named L+1) or < L-3, walk straight-line x1.4 '
             'at PSPEED from the previous spot (first leg from the map start spot), one arena simFight per spawn (2 tries), death '
             '= +PACE_DEATH s and -10%% of the level\'s XP, real levelling between fights, cut once %g game seconds pass. Respawns '
             'are assumed (loops over the list again).' % a.pace_secs),
    'consts': meta['consts'], 'start': meta['start'], 'crossroads_spawns[type,lv,x,y,named]': meta['spawns'], 'page_errors': errs[:5]}
res = {'header': header, 'duels': duels, 'pace': pace}
for path in (a.out, a.doc):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    json.dump(res, open(path, 'w'), indent=1)
for d in duels:
    t = d['ttk_s_wins']
    print('War %d vs %-9s %d  win %2d/%d deaths %2d  ttk %6s (sd %5s)  dmg %6.1f  xp %5.1f  swings %5.1f  %s' % (
        d['warrior'], d['mob'], d['mobLv'], d['wins'], d['runs'], d['deaths'], t and t['mean'], t and t['sd'], d['dmg_taken']['mean'],
        d['xp']['mean'], d['swings']['mean'], d['abilities_mean_per_fight']))
for r in pace:
    print('pace seed %d: %.0fs  L%d  kills %d deaths %d  xp %d  swings %d  %s' % (r['seed'], r['secs'], r['level'], r['kills'], r['deaths'], r['xp_total'], r['swings'], r['abilities']))
if errs: print('PAGE ERRORS', errs[:5])
