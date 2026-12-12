"""Card 3 (Art 2): dumps today's side-view standing picture of each big creature from the real game as a letter grid
(tools/idle/today.json) so the idle-motion drafts start from exactly what the game draws. python3 tools/idle/export.py"""
import json, os, sys
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..', '..')
KEYS = sys.argv[1:] or ['gnaw', 'brat', 'palerat', 'boar', 'ironshell', 'prior', 'bellringer', 'boss1', 'bride']
JS = """keys=>{const out={};for(const k of keys){const im=IMG[k];if(!im){out[k]=null;continue}
 const c=im.c||im;const w=c.width,h=c.height,d=c.getContext('2d').getImageData(0,0,w,h).data;const px=[];
 for(let i=0;i<w*h;i++)px.push(d[i*4+3]<128?null:'#'+[d[i*4],d[i*4+1],d[i*4+2]].map(v=>v.toString(16).padStart(2,'0')).join(''));
 out[k]={w,h,px,steps:!!im.steps}}return out}"""
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--allow-file-access-from-files'])
    pg = b.new_page(); pg.goto('file://' + os.path.abspath(os.path.join(ROOT, 'index.html')) + '?debug&dev=0'); pg.wait_for_timeout(2500)
    raw = pg.evaluate(JS, KEYS); b.close()
LET = '.abcdefghijmnopqrstuvwxyzABCDEFGHIJLMNOPQRSTUVWXYZ0123456789'
res = {}
for k, v in raw.items():
    if not v: print('missing', k); continue
    pal, inv, rows = {}, {}, []
    for y in range(v['h']):
        r = ''
        for x in range(v['w']):
            c = v['px'][y * v['w'] + x]
            if c is None: r += '.'; continue
            if c == '#0b0a0f': ch = 'k'
            else:
                if c not in inv: inv[c] = LET[1 + len(inv)]
                ch = inv[c]
            pal[ch] = c; r += ch
        rows.append(r)
    res[k] = {'w': v['w'], 'h': v['h'], 'rows': rows, 'pal': pal}
    print(k, v['w'], 'x', v['h'], len(pal), 'colours')
json.dump(res, open(os.path.join(HERE, 'today.json'), 'w'), indent=0)
