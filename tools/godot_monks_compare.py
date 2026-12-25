#!/usr/bin/env python3
"""The Drowned Prior's and the Bellringer's moves side by side, web game above, Godot below, at the same moments, true light.
  python3 tools/godot_monks_compare.py --out /tmp/monks [--only prior_cast,bell]
The Godot half is godot/screen/tests/boss_monks_shots.tscn, which reads the same scene list (scenes.json in --out)."""
import argparse, io, json, os, subprocess, sys
from PIL import Image
from playwright.sync_api import sync_playwright

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import godot_export_area as area
from godot_fx_compare import STEP

area.PORT = 8787
P = {'area': 'dungeon1', 'type': 'prior', 'at': [360, 154], 'z': 4, 'cell': [88, 72]}
B = {'area': 'dungeon1_f2', 'type': 'bellringer', 'at': [280, 538], 'z': 4, 'cell': [88, 72]}
# you: where you stand from him; do: what happens at frame 0; frames: which 1/60 s after it; look: the middle of the picture from him
SCENES = {
    'prior_cast': dict(P, you=[0, 40], do='cast', frames=[10, 40, 70, 87, 95, 104, 120, 160], look=[8, 26]),
    'prior_swing_s': dict(P, you=[0, 26], do='swing', frames=[6, 20, 32, 36, 40, 46, 54, 62], look=[0, 0]),
    'prior_swing_w': dict(P, you=[-24, 2], do='swing', frames=[6, 20, 32, 36, 40, 46, 54, 62], look=[-6, -6]),
    'prior_vanish': dict(P, you=[0, 40], do='vanish', frames=[4, 30, 60, 75, 95, 115, 130, 150], look=[0, 0]),
    'prior_rise': dict(P, you=[60, 60], do='rise', frames=[2, 8, 16, 26, 36, 46, 56, 70], look=[0, 0]),
    'prior_death': dict(P, you=[0, 14], do='die', frames=[4, 14, 24, 36, 50, 64, 120, 260], look=[0, 0]),
    'bell_cast': dict(B, you=[0, 44], do='cast', frames=[4, 30, 60, 80, 88, 93, 104, 120], look=[0, 0]),
    'bell_ring': dict(B, you=[20, 60], do='cast', frames=[100, 125, 150, 175], look=[0, 0], z=2, cell=[320, 210]),
    'bell_swing_e': dict(B, you=[22, 2], do='swing', frames=[6, 20, 32, 36, 40, 46, 54, 62], look=[8, -6]),
    'bell_vanish': dict(B, you=[0, 44], do='vanish', frames=[4, 30, 60, 75, 95, 115, 130, 150], look=[0, 0]),
    'bell_death': dict(B, you=[6, -12], do='die', frames=[4, 14, 24, 32, 38, 44, 60, 160], look=[0, 0]),
}
SETUP = """q=>{for(const k of['weapon','offhand','chest','head','legs'])delete inv.equip[k];player.lvl=15;player.hp=maxHP(15);player.mireT=player.tollT=player.stunT=0;
  player.tx=null;player.target=null;player.pose=null;player.cds={};player.gcd=0;settings.tutorial=false;player.dead=0;mobs.length=0;parts.length=0;fxo.length=0;rings.length=0;hands.length=0;pillars.length=0;
  if(!window._ft){window._ft=1;floatText=()=>{};rollLoot=typeof rollLoot==='function'?rollLoot:null}
  document.querySelectorAll('body *').forEach(e=>{if(e.tagName!=='CANVAS'&&!e.querySelector('canvas#c')&&e.id!=='view'&&!e.contains(cv))e.style.visibility='hidden'});
  player.x=q.at[0]+q.you[0];player.y=q.at[1]+q.you[1];player.dir=1;player.fx=0;player.fy=0;
  const m=window.__m=spawn({type:q.type,lv:[15,15],x:q.at[0],y:q.at[1],timer:0,mob:null,group:'g_prior'});if(!mobs.includes(m))mobs.push(m);
  m.x=q.at[0];m.y=q.at[1];m.def=Object.assign({},m.def,{spd:0});m.state='chase';m.threat.p=1;m.graspCd=99;m.tollCd=99;m.riseCd=99;m.atk=9;m.hp=m.maxhp=99999}"""
DO = """q=>{const m=window.__m;player.hp=maxHP(15);
  if(q.do==='cast'){m.graspCd=0;m.tollCd=0}else if(q.do==='swing')m.atk=0.5;
  else if(q.do==='vanish')vanishMob(m);else if(q.do==='die'){m.finale=1;m.noLoot=1;m.hp=0;killMob(m)}
  else if(q.do==='rise'){m.riseCd=0}}"""


def web(scenes):
    srv, rows, errors = area.serve(), {}, []
    try:
        with sync_playwright() as p:
            b = p.chromium.launch(executable_path=area.CHROME)
            for id in sorted({s['area'] for s in scenes.values()}):
                pg = b.new_page(viewport={'width': 720, 'height': 1280})
                pg.set_default_timeout(120000)
                pg.on('pageerror', lambda e: errors.append(str(e)))
                pg.add_init_script("try{localStorage.setItem('ashfen-class','\"warrior\"')}catch(e){}" + STEP)
                pg.goto('http://127.0.0.1:%d/index.html?debug&film&area=%s' % (area.PORT, id), wait_until='load')
                pg.wait_for_function('window.__game')
                pg.evaluate('startGame()')
                for i in range(400):
                    pg.evaluate('__step(20)')
                    if pg.evaluate(area.WAIT_JS, id):
                        break
                for name, q in scenes.items():
                    if q['area'] != id:
                        continue
                    Z = q['z']
                    pg.evaluate('n=>{zoomTo(n);zoomEase=null;zoomLive(n)}', Z)
                    pg.evaluate(SETUP, q)
                    pg.evaluate('__step(6)')
                    pg.evaluate(DO, q)
                    at, shots = 0, []
                    for f in q['frames']:
                        pg.evaluate('n=>{for(let i=0;i<n;i++){if(!player.dead)player.hp=maxHP(15);__step(1)}}', f - at)
                        at = f
                        im = Image.open(io.BytesIO(pg.screenshot())).convert('RGB')
                        z = pg.evaluate('()=>S/dpr')
                        c = pg.evaluate('q=>[(q.at[0]-camX)*S/dpr,(q.at[1]-camY)*S/dpr]', q)
                        w, h = q['cell'][0] * Z, q['cell'][1] * Z
                        x, y = round(c[0] + q['look'][0] * z - w / 2), round(c[1] + (q['look'][1] - 8) * z - h / 2)
                        shots.append(im.crop((x, y, x + w, y + h)))
                    rows[name] = shots
                pg.close()
            b.close()
    finally:
        srv.shutdown()
    print('page errors:', errors[:5]) if errors else None
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', default='/tmp/monks')
    ap.add_argument('--only', default='')
    ap.add_argument('--godot', action='store_true', help='keep the web half from last time')
    ap.add_argument('--fight', action='store_true', help='also run both real fights and the finale (Godot only, pictures in --out)')
    a = ap.parse_args()
    scenes = {k: v for k, v in SCENES.items() if not a.only or any(k.startswith(o) for o in a.only.split(','))}
    os.makedirs(a.out, exist_ok=True)
    json.dump({'scenes': scenes}, open(os.path.join(a.out, 'scenes.json'), 'w'))
    if not a.godot:
        for name, row in web(scenes).items():
            w, h = row[0].size
            strip = Image.new('RGB', (w * len(row), h))
            for i, im in enumerate(row):
                strip.paste(im, (i * w, 0))
            strip.save(os.path.join(a.out, 'web_%s.png' % name))
    subprocess.run(['timeout', '400', 'xvfb-run', '-a', '-s', '-screen 0 720x1280x24', 'godot', '--path', os.path.join(area.ROOT, 'godot'), '--fixed-fps', '60', '--rendering-driver', 'opengl3',
                    'res://screen/tests/boss_monks_shots.tscn', '--', '--out', a.out] + (['--fight'] if a.fight else []), check=False, env=dict(os.environ, GALLIUM_OVERRIDE_CPU_CAPS='sse4.1'))   # llvmpipe crashes on this machine without it
    for name, q in scenes.items():
        w = Image.open(os.path.join(a.out, 'web_%s.png' % name))
        n = len(q['frames'])
        per = n if q['z'] == 2 else 4        # four moments a line, so it can be read
        cw, h = w.width // n, w.height
        sheet = Image.new('RGB', (cw * min(per, n), ((n + per - 1) // per) * (h * 2 + 8)), (200, 40, 40))
        for half, f in enumerate(('web_%s.png', 'godot_%s.png')):
            f = os.path.join(a.out, f % name)
            if os.path.exists(f):
                im = Image.open(f)
                for i in range(n):
                    sheet.paste(im.crop((i * cw, 0, i * cw + cw, h)), ((i % per) * cw, (i // per) * (h * 2 + 8) + half * (h + 2)))
        sheet.save(os.path.join(a.out, name + '.png'))
        print(os.path.join(a.out, name + '.png'))


if __name__ == '__main__':
    main()
