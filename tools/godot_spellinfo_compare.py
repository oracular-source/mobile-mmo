#!/usr/bin/env python3
"""The spell card's text, web beside Godot, for every ability of every class at a few levels and both sides of every skill
choice, with no gear on. Prints each line that differs (nothing = the cards say the same).

  python3 tools/godot_spellinfo_compare.py [--levels 1,7,15] [--cls warrior,druid] [--out /tmp/spellinfo]"""
import argparse, json, os, subprocess, sys
from playwright.sync_api import sync_playwright
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import godot_export_area as area

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
area.PORT = int(os.environ.get('PORT', 8793))
WEB = """levels=>{const o={},card=i=>({what:i.what,rows:i.rows,rules:i.rules,common:i.common});inv.equip={};forkPick={};player.buffs={};
 for(const L of levels){player.lvl=L;applyForks();AB.forEach(a=>o[CLS+' '+a.id+' '+L]=card(spellInfo(a,{L})))}
 MYFORKS.forEach(f=>f.opts.forEach(q=>{const L=Math.max(15,f.lvl),k=CLS+' '+f.ab+' '+f.lvl+q.id;o[k]=card(spellInfo(forkSide(f,q),{L}));o[k+' changes']=forkDiff(f,q,{L})}));
 return o}"""


def web(classes, levels):
    out, srv = {}, area.serve()
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=area.CHROME)
        pg = b.new_page()
        pg.set_default_timeout(120000)
        for c in classes:
            pg.goto('http://127.0.0.1:%d/index.html?debug&class=%s' % (area.PORT, c), wait_until='load')
            pg.evaluate('c=>localStorage.setItem("ashfen-class",JSON.stringify(c))', c)
            pg.reload(wait_until='load')
            pg.wait_for_function('window.__game')
            assert pg.evaluate('CLS') == c, 'the web game opened as another class than ' + c
            out.update(pg.evaluate(WEB, levels))
        b.close()
    srv.shutdown()
    return out


def lines(card):
    if isinstance(card, list):
        return ['%s: %s' % tuple(r) for r in card]
    return ['what: ' + card['what']] + ['%s: %s' % tuple(r) for r in card['rows']] + ['rule: ' + t for t in card['rules']] + ['shared: ' + t for t in card['common']]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--levels', default='1,7,15')
    ap.add_argument('--cls', default='')
    ap.add_argument('--out', default='/tmp/spellinfo')
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    folder = os.path.join(ROOT, 'godot/game/data/generated/classes')
    classes = a.cls.split(',') if a.cls else sorted(f[:-5] for f in os.listdir(folder) if f.endswith('.tres'))
    path = os.path.join(a.out, 'godot.json')
    subprocess.run(['godot', '--headless', '--path', os.path.join(ROOT, 'godot'), '-s', 'res://game/tests/spellinfo_dump.gd', '--',
                    '--out', path, '--levels', a.levels], check=True)
    gd = {k: v for k, v in json.load(open(path)).items() if k.split()[0] in classes}
    wb = web(classes, [int(x) for x in a.levels.split(',')])
    json.dump(wb, open(os.path.join(a.out, 'web.json'), 'w'), indent=0)
    bad = 0
    for k in sorted(set(gd) | set(wb)):
        if k not in gd or k not in wb:
            print('%s: only in %s' % (k, 'the web' if k in wb else 'Godot'))
            bad += 1
            continue
        g, w = lines(gd[k]), lines(wb[k])
        if g != w:
            bad += 1
            print(k)
            for t in w:
                if t not in g:
                    print('   web   ' + t)
            for t in g:
                if t not in w:
                    print('   godot ' + t)
            if sorted(g) == sorted(w):
                print('   same lines, other order')
    print('%d cards, %d differ' % (len(set(gd) | set(wb)), bad))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
