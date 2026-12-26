#!/usr/bin/env python3
"""Effects side by side, web game above, Godot below: each row a move or a bit of the world, frame by frame at the same moments,
true light, 5 screen pixels a game pixel. Slow machine: run it under a lock if others use the machine.
  python3 tools/godot_fx_compare.py --out /tmp/fx [--only throw,life]
The Godot half is godot/screen/tests/fx_shots.tscn, which reads the same scene list (scenes.json in --out)."""
import argparse, io, json, os, subprocess, sys
from PIL import Image
from playwright.sync_api import sync_playwright

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import godot_export_area as area

area.PORT = 8781
ROOT = area.ROOT
CELL, Z = 48, 5
# at: where he stands (map px); mob: [type, dx, dy]; frames: which 1/60 s after the press
MOVE = {'area': 'crossroads', 'at': [420, 560], 'lvl': 12, 'gear': {'weapon': 'rsword', 'offhand': 'ishield'}}
SCENES = {
    'strike_s': dict(MOVE, ab='strike', mob=['beetle', 0, 18], frames=[4, 13, 15, 18, 21, 24]),
    'strike_e': dict(MOVE, ab='strike', mob=['beetle', 18, 0], frames=[4, 13, 15, 18, 21, 24]),
    'punch_sw': dict(MOVE, ab='strike', mob=['beetle', -13, 13], gear={}, frames=[4, 13, 15, 18, 22, 26]),
    'bash_s': dict(MOVE, ab='bash', mob=['beetle', 0, 18], frames=[4, 18, 20, 23, 26, 29]),
    'ham_se': dict(MOVE, ab='ham', mob=['beetle', 13, 13], frames=[4, 10, 18, 20, 24, 40]),
    'cleave_s': dict(MOVE, ab='cleave', mob=['beetle', 0, 18], frames=[4, 18, 20, 23, 26, 29]),
    'throw_e': dict(MOVE, ab='throw', mob=['beetle', 44, -4], frames=[10, 18, 22, 26, 30, 36], look=[22, 0]),
    'taunt_s': dict(MOVE, ab='wtaunt', mob=['beetle', 0, 18], frames=[2, 8, 16, 24, 32, 40]),
    'stance': dict(MOVE, ab='stance', frames=[4, 11, 15, 20, 26, 40]),
    'stance_bare': dict(MOVE, ab='stance', gear={}, frames=[4, 11, 15, 20, 26, 40]),
    'level_up': dict(MOVE, do='level', frames=[2, 10, 20, 40, 70, 100], look=[0, -20]),
    'wade': dict(MOVE, at=[118, 80], frames=[2, 8, 14, 20, 26, 32], walk=1),
    'rare': {'area': 'rat_tunnel', 'at': [136, 230], 'lvl': 12, 'gear': {}, 'mob': ['palerat', 24, 4], 'frames': [2, 8, 14, 20, 26, 32], 'look': [12, 0]},
    'fire': {'area': 'crossroads', 'at': [328, 430], 'frames': [2, 30, 60, 90, 120, 150], 'look': [0, -20]},
    'hole': {'area': 'crossroads', 'at': [616, 420], 'frames': [2, 12, 22, 32, 42, 52], 'look': [40, -44]},
    'pond': {'area': 'crossroads', 'at': [150, 120], 'frames': [2, 60, 120, 180, 240, 300], 'look': [0, -20]},
    'hide': dict(MOVE, cls='rogue', gear={}, ab='hide', frames=[2, 10, 16, 22, 28, 60]),
    'hide_armed': dict(MOVE, cls='rogue', gear={'weapon': 'dagger'}, ab='hide', frames=[2, 10, 16, 22, 28, 60]),
    'phantasm': dict(MOVE, cls='enchanter', gear={}, ab='phantasm', frames=[6, 15, 20, 26, 34, 44, 60], look=[6, 0]),
    'charm': dict(MOVE, cls='enchanter', gear={}, ab='charm', mob=['beetle', 26, 4], frames=[2, 20, 30, 40, 50, 60], look=[12, 0]),
    'bitten': dict(MOVE, mob=['beetle', 6, -4], bite=1, frames=[1, 3, 6, 9, 12, 15]),
    'lantern': {'area': 'rat_tunnel', 'at': [440, 478], 'frames': [2, 12, 22, 32, 42, 52]},
    'sink_day': {'area': 'rat_tunnel', 'at': [136, 80], 'frames': [2, 30, 60, 90, 120, 150]},
    'gems': {'area': 'town1', 'at': [244, 184], 'frames': [2, 30, 60, 90, 120, 150]},
    'drips': {'area': 'rat_tunnel', 'at': [216, 350], 'frames': [2, 60, 120, 180, 240, 300], 'look': [0, 20]},
}
STEP = """window.__cbs=[];window.requestAnimationFrame=cb=>{window.__cbs.push(cb);return 1};window.__ts=1000;
window.__step=n=>{for(let i=0;i<n;i++){window.__ts+=1000/60;const L=window.__cbs;window.__cbs=[];L.forEach(f=>f(window.__ts))}}"""
SETUP = """q=>{for(const s of['weapon','offhand','chest','head','legs']){delete inv.equip[s];if((q.gear||{})[s])inv.equip[s]=q.gear[s]}player.lvl=q.lvl||12;player.hp=maxHP(player.lvl);player.x=q.at[0];player.y=q.at[1];player.tx=null;
  player.target=null;player.pose=null;decoy=null;pet=null;player.buffs={};player.cds={};player.gcd=0;player.dir=1;player.p8v='se';settings.tutorial=false;
  mobs.length=0;parts.length=0;fxo.length=0;floatText=()=>{};
  document.querySelectorAll('body *').forEach(e=>{if(e.tagName!=='CANVAS'&&!e.querySelector('canvas#c')&&e.id!=='view'&&!e.contains(cv))e.style.visibility='hidden'})}"""
MOB = """q=>{mobs.length=0;if(!q.mob)return;const n=mobs.length;let m=spawn({type:q.mob[0],lv:[9,9],x:player.x+q.mob[1],y:player.y+q.mob[2],timer:0,mob:null,group:null});if(!mobs.includes(m))mobs.push(m);
  m.x=player.x+q.mob[1];m.y=player.y+q.mob[2];m.stun=99;m.hp=m.maxhp=99999;player.target=m;m.dir=-1}"""


def web(scenes, out):
    srv, rows, errors = area.serve(), {}, []
    try:
        with sync_playwright() as p:
            b = p.chromium.launch(executable_path=area.CHROME)
            for id, cls in sorted({(s['area'], s.get('cls', 'warrior')) for s in scenes.values()}):
                pg = b.new_page(viewport={'width': 720, 'height': 1280})
                pg.set_default_timeout(120000)
                pg.on('pageerror', lambda e: errors.append(str(e)))
                pg.add_init_script("try{localStorage.setItem('ashfen-class','\"%s\"')}catch(e){}" % cls + STEP)
                pg.goto('http://127.0.0.1:%d/index.html?debug&film&area=%s' % (area.PORT, id), wait_until='load')
                pg.wait_for_function('window.__game')
                pg.evaluate('startGame()')
                for i in range(400):
                    pg.evaluate('__step(20)')
                    if pg.evaluate(area.WAIT_JS, id):
                        break
                pg.evaluate('n=>{zoomTo(n);zoomEase=null;zoomLive(n)}', Z)
                for name, q in scenes.items():
                    if (q['area'], q.get('cls', 'warrior')) != (id, cls):
                        continue
                    pg.evaluate(SETUP, q)
                    pg.evaluate('__step(30)')
                    pg.evaluate(MOB, q)
                    pg.evaluate('__step(3)')
                    if 'ab' in q:
                        ok = pg.evaluate("a=>{const s=BASE_AB[a];player.gcd=0;const n=player.target;applyAbility(s,n)}", q['ab'])
                    if q.get('bite'):
                        pg.evaluate("()=>{const m=mobs[0];m.stun=0;m.atk=9;m.threat.p=99;m.state='chase';player.hp=1e6;animSwing(m,player)}")
                    if q.get('do') == 'level':
                        pg.evaluate('confetti(null)')
                    if q.get('walk'):
                        pg.evaluate('()=>{player._wd=0}')
                    at, shots = 0, []
                    for f in q['frames']:
                        pg.evaluate('n=>__step(n)', f - at)
                        at = f
                        im = Image.open(io.BytesIO(pg.screenshot())).convert('RGB')
                        c = pg.evaluate('()=>[(player.x-camX)*S/dpr,(player.y-camY)*S/dpr]')
                        lx, ly = q.get('look', [0, 0])
                        x, y = round(c[0] + lx * Z - CELL * Z / 2), round(c[1] + (ly - 8) * Z - CELL * Z / 2)
                        shots.append(im.crop((x, y, x + CELL * Z, y + CELL * Z)))
                    rows[name] = shots
                pg.close()
            b.close()
    finally:
        srv.shutdown()
    print('page errors:', errors[:5]) if errors else None
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', default='/tmp/fx')
    ap.add_argument('--only', default='')
    a = ap.parse_args()
    scenes = {k: v for k, v in SCENES.items() if not a.only or any(k.startswith(o) for o in a.only.split(','))}
    os.makedirs(a.out, exist_ok=True)
    json.dump({'cell': CELL, 'zoom': Z, 'scenes': scenes}, open(os.path.join(a.out, 'scenes.json'), 'w'))
    rows = web(scenes, a.out)
    subprocess.run(['timeout', '300', 'xvfb-run', '-a', '-s', '-screen 0 720x1280x24', 'godot', '--path', os.path.join(ROOT, 'godot'), '--fixed-fps', '60', '--rendering-driver', 'opengl3',
                    'res://screen/tests/fx_shots.tscn', '--', '--out', a.out], check=False)
    W = CELL * Z
    for name, web_row in rows.items():
        sheet = Image.new('RGB', (W * len(web_row), W * 2 + 6), (200, 40, 40))
        for i, im in enumerate(web_row):
            sheet.paste(im, (i * W, 0))
        g = os.path.join(a.out, 'godot_%s.png' % name)
        if os.path.exists(g):
            sheet.paste(Image.open(g), (0, W + 6))
        sheet.save(os.path.join(a.out, name + '.png'))
        print(os.path.join(a.out, name + '.png'))


if __name__ == '__main__':
    main()
