#!/usr/bin/env python3
"""Writes docs/spells.md: every class's abilities (level 10+ choice sides included) with their real numbers.

  python3 tools/spells_doc.py                                   regenerate docs/spells.md
  python3 tools/spells_doc.py --chrome /usr/bin/google-chrome   use this browser instead of Playwright's own

Why: the owner wants spell numbers somewhere easy to do math with, at all times. The numbers come from the game itself:
it opens index.html?debug headless (like tools/check.py), once per class, and asks __game.spellInfo, the same helper the
in-game spell detail card uses (js/spellinfo.js), which works everything out from js/data/classes.js through the fight
code's own formulas. So this file can't drift from the game: rerun it after any balance change.
Needs: pip install playwright (python3 -m playwright install chromium, or pass --chrome).
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from check import serve  # the same tiny local web server the checks use
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'docs', 'spells.md')
LEVELS = [1, 5, 10, 15]

# Runs in the page: every ability (and fork side) at each reference level, no gear.
JS = """(levels)=>{const G=__game,C=G.CLASS(),rows=[];
  const one=(a,fork,from)=>{const by={};levels.forEach(L=>{by[L]=L<Math.max(a.lvl,from||0)?null:G.spellInfo(a,{L:L,gear:false})});
    const ref=by[levels.find(L=>by[L])]||G.spellInfo(a,{L:Math.max(a.lvl,from||1),gear:false});
    const ml=Math.max(a.lvl,from||1);
    rows.push({name:a.name,fork:fork||'',lvl:a.lvl,from:from||0,kind:a.kind,tag:a.tag,
      mana:[G.spellInfo(a,{L:ml,gear:false}).doc.mana,G.spellInfo(a,{L:15,gear:false}).doc.mana],
      cast:a.cast||0,cd:a.cd?[G.spellInfo(a,{L:ml,gear:false}).doc.cd,a.cd[1]]:null,range:ref.doc.range,
      dur:[G.spellInfo(a,{L:ml,gear:false}).doc.dur,G.spellInfo(a,{L:15,gear:false}).doc.dur],
      stack:ref.doc.stack,area:ref.doc.area,what:ref.what,rules:ref.rules,
      at:levels.map(L=>by[L]?by[L].main:null),rowsAt15:G.spellInfo(a,{L:15,gear:false}).rows})};
  G.AB.forEach(a=>one(G.BASE_AB[a.id]));
  G.FORKS().forEach(f=>f.opts.forEach(o=>one(G.forkSide(f,o),o.name+' (lv '+f.lvl+' choice for '+G.BASE_AB[f.ab].name+')',f.lvl)));
  return {cls:C.name,role:C.role,desc:C.desc,hp:C.hp,mana:C.mana,dotStack:C.dotStack||0,intX:C.intX||1,rows:rows}}"""

HEADER = """# Spells: every ability's real numbers

Made by `python3 tools/spells_doc.py` from the game itself (the same helper as the in-game spell card, Menu → Spells → tap a
spell). Rerun it after any change to `js/data/classes.js` or the fight formulas; never edit this file by hand.

How to read it:
- **Lv** the level you learn it. **Mana** the cost when learned → at level 15 (costs grow with your mana bar).
- **Cast** seconds standing still (0 = instant, works on the move). **CD** cooldown when learned → its floor (it shrinks a
  little every level). **Range** in tiles (16 px = 1 tile; melee is about 1 tile). **Dur** how long it lasts when learned →
  at level 15 (timers grow from the level you learn them).
- **Lv 1 / 5 / 10 / 15**: damage or healing at that level with **no gear**, before the mob's armor, as the min–max roll
  (`×2` = that many hits). DoTs, heals over time and ground circles show per tick × ticks ≈ total. `—` = not learned yet
  (fork sides: before the choice level). Gear adds STR (melee, bows) or INT (spells, heals, pets) on top; crit is 1.5×.
- Fork sides ("lv 10 choice for ...") are the full ability with that side picked.
- **Rules** under each class: what it does in plain words, stacking, area, and the special rules from the code.

Rules for every ability (from the code, not repeated below):
{common}
"""

def cell(x):
    return '—' if x in (None, '') else str(x).replace('|', '/')

def fmt(cls):
    o = ['', '## ' + cls['cls'], '', '*' + cls['role'] + '.* ' + cls['desc'], '']
    o.append('| Ability | Kind | Lv | Mana | Cast | CD | Range | Dur | ' + ' | '.join('Lv %d' % L for L in LEVELS) + ' |')
    o.append('|' + '---|' * (8 + len(LEVELS)))
    for r in cls['rows']:
        nm = r['name'] + (' → **' + r['fork'].split(' (')[0] + '**' if r['fork'] else '')
        mana = (str(r['mana'][0]) + ('→' + str(r['mana'][1]) if r['mana'][1] != r['mana'][0] else '')) if r['mana'][0] else '0'
        cd = (str(r['cd'][0]) + ('→' + str(r['cd'][1]) if r['cd'][1] != r['cd'][0] else '')) if r['cd'] else '—'
        d0, d1 = r['dur']
        dur = cell(d0) + ('→' + str(d1) if d1 not in ('', None) and d1 != d0 else '')
        o.append('| ' + ' | '.join([nm, r['kind'], str(max(r['lvl'], r['from'])), mana, str(r['cast']), cd,
                 cell(r['range'] or ''), dur] + [cell(x) for x in r['at']]) + ' |')
    o += ['', '### ' + cls['cls'] + ': rules', '']
    for r in cls['rows']:
        nm = r['name'] + (' → ' + r['fork'] if r['fork'] else '')
        bits = [r['what']]
        if r['stack']: bits.append('Stacking: ' + r['stack'])
        if r['area']: bits.append('Area: ' + r['area'] + '.')
        o.append('- **' + nm + '** (' + r['tag'] + '). ' + ' '.join(bits))
        for t in r['rules']:
            o.append('  - ' + t)
    return '\n'.join(o)

def main():
    chrome = None
    if '--chrome' in sys.argv: chrome = sys.argv[sys.argv.index('--chrome') + 1]
    srv = serve(); url = 'http://127.0.0.1:%d/' % srv.server_address[1]
    out = [HEADER]  # the header is filled in once the game is open (its numbers come from the code too)
    with sync_playwright() as p:
        b = p.chromium.launch(**({'executable_path': chrome} if chrome else {}))
        # Class list straight from the game, so a new class shows up by itself.
        ctx = b.new_context(); pg = ctx.new_page(); pg.goto(url + 'index.html?debug'); pg.wait_for_function('window.__game')
        ids = pg.evaluate('Object.keys(CLASSES)')
        k = pg.evaluate('''()=>({gcd:GCD,r0:resistAt(0),r1:resistAt(1)-resistAt(0),rmin:resistAt(-99),push:CAST_PUSH,critx:CRIT.x,
          crit:CRIT.base,cls:CRIT.cls,root:ROOT_BREAK,dlo:durX(99),dhi:durX(-99),dex:STATS.dex,dstep:1-durX(1),dot:DOT_TICK,hot:HOT_TICK})''')
        ctx.close()
        pc = lambda x: '%g%%' % round(x * 100, 1)
        out[0] = HEADER.format(common='\n'.join('- ' + t for t in [
            'Every ability starts a %gs global wait before the next one (unless it says otherwise).' % k['gcd'],
            'Spells on a target can be resisted and weapon skills can miss: %s on an even-level mob, +%s per level it is above you, down to %s on much lower mobs. Mana is still spent.' % (pc(k['r0']), pc(k['r1']), pc(k['rmin'])),
            'Cast-time spells: moving cancels the cast, and each hit you take has a %s chance to interrupt it.' % pc(k['push']),
            'Direct hits, DoT ticks and pet hits can crit for %g×: %s base chance (%s), +0.5%% per DEX point. Heals crit too; heal ticks, songs and damage shields never do.' % (k['critx'], pc(k['crit']), ', '.join('%s %s' % (c, pc(v)) for c, v in k['cls'].items())),
            'Damage numbers are before the mob\'s armor (each mob takes its armor share off).',
            'Roots, snares, slows, stuns, fears, sleeps and DoTs last %s shorter per level the mob is above you (down to ×%g) and longer on lower mobs (up to ×%g). The table shows an even-level mob.' % (pc(k['dstep']), k['dlo'], k['dhi']),
            'A direct hit breaks a root 1 time in %d; DoT ticks never do. DoTs tick every %gs, heals over time every %gs.' % (round(1 / k['root']), k['dot'], k['hot'])]))
        for cid in ids:
            ctx = b.new_context()
            ctx.add_init_script("localStorage.setItem('ashfen-class',JSON.stringify(%s))" % json.dumps(cid))
            pg = ctx.new_page(); errs = []
            pg.on('pageerror', lambda e: errs.append(str(e)))
            pg.goto(url + 'index.html?debug'); pg.wait_for_function('window.__game')
            data = pg.evaluate(JS, LEVELS)
            if errs: print('  errors in', cid, errs)
            out.append(fmt(data)); print('  ok', data['cls'], len(data['rows']), 'rows', flush=True)
            ctx.close()
        b.close()
    srv.shutdown()
    open(OUT, 'w').write('\n'.join(out) + '\n')
    print('wrote', os.path.relpath(OUT, ROOT))

if __name__ == '__main__':
    main()
