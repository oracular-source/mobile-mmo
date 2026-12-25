#!/usr/bin/env python3
"""The Skeleton King side by side: web game above, Godot below, the same moments of the same fight, true light, 4x.
  python3 tools/godot_king_compare.py --out /tmp/king [--only throw,head] [--half web|godot]
The Godot half is godot/screen/tests/boss_king_shots.tscn, which reads the same scene list (scenes.json in --out)."""
import argparse, io, json, os, subprocess, sys
from PIL import Image
from playwright.sync_api import sync_playwright

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import godot_export_area as area
from godot_fx_compare import STEP, SETUP

area.PORT = 8782
CELL, Z, KING = 80, 4, [352, 150]
# foe: where you stand from him; hp: his share; off: his head is already off; bolt, atk: seconds to his throw and swing;
# kill, kill_bat, reset: the 1/60 s he, or his first bat, dies, or the fight is off; look: the middle of the picture from his feet; frames: which 1/60 s.
SCENES = {
    'throw_se': dict(foe=[44, 26], bolt=0, frames=[6, 20, 40, 70, 100, 106, 112, 118, 126, 140], look=[14, -8]),
    'throw_w_far': dict(foe=[-60, 0], bolt=0, step=[104, [-125, 0]], frames=[108, 112, 116, 121, 126, 135, 150], look=[-95, -8]),
    'throw_off_ne': dict(foe=[40, -36], bolt=0, off=1, ribs=1, frames=[6, 24, 60, 100, 106, 112, 118, 130], look=[14, -26]),
    'swing_e': dict(foe=[18, 3], atk=0.9, ribs=1, frames=[2, 10, 30, 54, 58, 64, 78, 86]),
    'head': dict(foe=[24, 24], hp=0.4, frames=[4, 40, 60, 82, 90, 98, 106, 116, 130, 150]),
    'off_swing_w': dict(foe=[-18, 3], atk=0.9, off=1, ribs=2, frames=[2, 10, 30, 54, 58, 64, 78, 86]),
    'off_walk_n': dict(foe=[0, -48], off=1, ribs=3, frames=[4, 12, 24, 36, 48], look=[0, -30]),
    'off_walk_sw': dict(foe=[-60, 44], off=1, ribs=3, frames=[4, 12, 24, 36, 48], look=[-10, -16]),
    'bats': dict(foe=[24, 24], hp=0.4, kill_bat=184, frames=[140, 150, 158, 164, 170, 176, 182, 187, 196], look=[18, 14]),
    'reset': dict(foe=[24, 24], hp=0.4, ribs=2, reset=120, frames=[60, 118, 124, 140]),
    'death': dict(foe=[24, 24], hp=0.4, kill=140, frames=[139, 146, 156, 170, 190, 205, 220, 235, 265, 300, 340, 660], look=[-4, -10]),
    'death_on': dict(foe=[24, 24], kill=4, frames=[6, 18, 30, 42, 54, 70, 90, 110, 130, 200], look=[-4, -10]),
}
MOB = """a=>{const [q,at]=a;mobs.length=0;fxo.length=0;parts.length=0;dev.god=true;
  const m=spawn({type:'boss1',lv:[9,9],x:at[0],y:at[1],timer:0,mob:null,group:null});if(!mobs.includes(m))mobs.push(m);window.__m=m;
  m.x=m.hx=at[0];m.y=m.hy=at[1];m.hp=m.maxhp*(q.hp||0.9);m.state='chase';m.threat={p:100,pet:0};m.bolt=q.bolt==null?99:q.bolt;m.atk=q.atk==null?99:q.atk;m.ribs=q.ribs||0;
  if(q.off){m.kh={e:10,n:3,want:3,out:true,bats:[]};m.added=true}}"""


def web(scenes, out):
    srv, errors = area.serve(), []
    try:
        with sync_playwright() as p:
            b = p.chromium.launch(executable_path=area.CHROME)
            pg = b.new_page(viewport={'width': 720, 'height': 1280})
            pg.set_default_timeout(120000)
            pg.on('pageerror', lambda e: errors.append(str(e)))
            pg.add_init_script("try{localStorage.setItem('ashfen-class','\"warrior\"')}catch(e){}" + STEP)
            pg.goto('http://127.0.0.1:%d/index.html?debug&film&area=crypt' % area.PORT, wait_until='load')
            pg.wait_for_function('window.__game')
            pg.evaluate('startGame()')
            for i in range(400):
                pg.evaluate('__step(20)')
                if pg.evaluate(area.WAIT_JS, 'crypt'):
                    break
            pg.evaluate('n=>{zoomTo(n);zoomEase=null;zoomLive(n)}', Z)
            for name, q in scenes.items():
                pg.evaluate(SETUP, {'at': [KING[0] + q['foe'][0], KING[1] + q['foe'][1]], 'lvl': 12, 'gear': {}})
                pg.evaluate('()=>{mobs.length=0;__step(30)}')
                pg.evaluate(MOB, [q, KING])
                at, shots = 0, []
                for f in sorted(set(q['frames'] + [q[k] for k in ('kill', 'kill_bat', 'reset') if k in q] + q.get('step', [])[:1])):
                    pg.evaluate('n=>__step(n)', f - at)
                    at = f
                    if f in q['frames']:
                        im = Image.open(io.BytesIO(pg.screenshot())).convert('RGB')
                        c = pg.evaluate('k=>[(k[0]-camX)*S/dpr,(k[1]-camY)*S/dpr]', KING)
                        lx, ly = q.get('look', [0, -16])
                        x, y = round(c[0] + (lx - CELL / 2) * Z), round(c[1] + (ly - CELL / 2) * Z)
                        shots.append(im.crop((x, y, x + CELL * Z, y + CELL * Z)))
                    if f == q.get('kill'):
                        pg.evaluate('killMob(__m)')
                    if f == q.get('kill_bat'):
                        pg.evaluate('killMob(__m.kh.bats[0])')
                    if f == q.get('reset'):
                        pg.evaluate("()=>{kingHeadReset(__m);__m.state='idle';__m.hp=__m.maxhp;__m.threat={p:0,pet:0};player.x-=9;TYPES.boss1.aggro=0}")
                    if f == q.get('step', [None])[0]:
                        pg.evaluate('a=>{player.x=a[0];player.y=a[1]}', [KING[0] + q['step'][1][0], KING[1] + q['step'][1][1]])
                strip = Image.new('RGB', (CELL * Z * len(shots), CELL * Z))
                for i, im in enumerate(shots):
                    strip.paste(im, (i * CELL * Z, 0))
                strip.save(os.path.join(out, 'web_%s.png' % name))
            b.close()
    finally:
        srv.shutdown()
    print('page errors:', errors[:5]) if errors else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', default='/tmp/king')
    ap.add_argument('--only', default='')
    ap.add_argument('--half', default='')
    a = ap.parse_args()
    scenes = {k: v for k, v in SCENES.items() if not a.only or any(k.startswith(o) for o in a.only.split(','))}
    os.makedirs(a.out, exist_ok=True)
    json.dump({'cell': CELL, 'zoom': Z, 'scenes': {n: dict(q, area='crypt', king=KING) for n, q in scenes.items()}}, open(os.path.join(a.out, 'scenes.json'), 'w'))
    if a.half != 'godot':
        web(scenes, a.out)
    if a.half != 'web':
        subprocess.run(['timeout', '300', 'xvfb-run', '-a', '-s', '-screen 0 720x1280x24', 'godot', '--path', os.path.join(area.ROOT, 'godot'), '--fixed-fps', '60',
                        '--rendering-driver', 'opengl3', '--audio-driver', 'Dummy', 'res://screen/tests/boss_king_shots.tscn', '--', '--out', a.out], check=False,
                       env=dict(os.environ, GALLIUM_OVERRIDE_CPU_CAPS='sse4.1'))   # this machine's software GL crashes on its newest CPU instructions
    for name in scenes:
        ims = [Image.open(q) if os.path.exists(q) else None for q in (os.path.join(a.out, '%s_%s.png' % (h, name)) for h in ('web', 'godot'))]
        if None in ims:
            print('missing half:', name)
            continue
        sheet = Image.new('RGB', (ims[0].width, CELL * Z * 2 + 6), (200, 40, 40))
        sheet.paste(ims[0], (0, 0))
        sheet.paste(ims[1], (0, CELL * Z + 6))
        sheet.save(os.path.join(a.out, name + '.png'))


if __name__ == '__main__':
    main()
