#!/usr/bin/env python3
"""Rooms side by side, web game above, Godot below, true light, 3 screen pixels a game pixel (godot/screen/fx/bosses/rooms_look.gd).
  flock /tmp/heavy.lock python3 tools/godot_rooms_compare.py --out /tmp/rooms_cmp [--only slam,clear] [--half web|godot]
The Godot half is godot/screen/tests/rooms_shots.tscn, which reads the same scene list (scenes.json in --out)."""
import argparse, io, json, os, subprocess, sys
from PIL import Image
from playwright.sync_api import sync_playwright

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import godot_export_area as area
from godot_fx_compare import SETUP, STEP

area.PORT = 8784
Z = 3
# from: where he stands first; at: where he stands as it starts; do: what happens (WEB below, rooms_shots.gd); frames: 1/60 s after that;
# size: the cut in game px, look: its middle from his feet; keep: carry on from the scene before.
SCENES = {
    'd1_door': dict(area='dungeon1', at=[368, 640], frames=[2, 20], size=[230, 230], look=[0, -20]),
    'd1_grave': dict(area='dungeon1', at=[336, 380], frames=[2, 20], size=[230, 230], look=[0, 0]),
    'slam': dict(area='dungeon1', **{'from': [368, 330]}, at=[368, 212], do='slam', frames=[5, 40, 90, 140, 200, 330], size=[230, 230], look=[0, -10]),
    'slam_n': dict(area='dungeon1', keep=1, at=[368, 100], frames=[2, 60], size=[230, 200], look=[0, 0]),
    'drain': dict(area='dungeon1', keep=1, at=[368, 140], do='drain', frames=[10, 60, 120, 180, 230, 330], size=[230, 230], look=[0, 0]),
    'drain_s': dict(area='dungeon1', keep=1, at=[368, 230], frames=[2, 80], size=[230, 200], look=[0, 0]),
    'pop': dict(area='dungeon1', keep=1, at=[368, 200], do='pop', frames=[8, 14, 20, 26], size=[60, 60], look=[20, -4]),
    'gate': dict(area='dungeon1_f2', at=[272, 520], do='gate', frames=[1, 30, 60, 90], size=[90, 80], look=[0, -30]),
    'pit': dict(area='dungeon1_f2', at=[272, 410], frames=[2, 20, 40], size=[200, 200], look=[0, -30]),
    'sanctum': dict(area='dungeon1_f2', at=[272, 130], do='sanctum', frames=[20, 60, 110, 200], size=[230, 230], look=[0, -10]),
    'sink': dict(area='dungeon1_f2', keep=1, at=[272, 130], do='sink', frames=[60, 130, 230, 300], size=[230, 230], look=[0, -10]),
    'clear': dict(area='dungeon1_f2', keep=1, at=[272, 90], do='clear', frames=[20, 60, 100, 150, 210, 260], size=[90, 110], look=[0, -30]),
    'last': dict(area='dungeon1_f2', keep=1, at=[272, 126], do='last', frames=[2, 20, 100], size=[60, 60], look=[0, -10]),
    'chest': dict(area='crossroads', **{'from': [88, 640]}, at=[88, 622], do='open', frames=[1, 10, 80], size=[60, 60], look=[0, -10]),
    'box': dict(area='graveyard', **{'from': [104, 200]}, at=[104, 174], do='open', frames=[1, 10], size=[60, 60], look=[0, -10]),
    'bar': dict(area='chapel', **{'from': [660, 296]}, at=[694, 296], do='bar', frames=[1, 10], size=[80, 80], look=[20, -8]),
}
WEB = r"""(what)=>{const A=curArea(),L=(A.locks||[])[0];
if(what==='drain'){namedSeal({sp:L.named.sp,def:{grasp:1}});L.named.sp.gone=true}
if(what==='pop')A.chests.push({open:false,at:0,x:player.x+24,y:player.y+4,popAt:time+0.2});
if(what==='gate')namedSeal({sp:A.seals[0].named.sp,def:{}});
if(what==='sanctum'){const R=A.finale,cx=(R.x0+R.x1+1)/2,cy=(R.y0+R.y1+1)/2,list=[];for(let y=R.y0;y<=R.y1;y++)for(let x=R.x0;x<=R.x1;x++)if(A.map[y][x]===0&&!A.slow[y*A.w+x]&&AREA_TILES[A.rows[y][x]].walk)list.push({x,y,d:Math.hypot(x+0.5-cx,y+0.5-cy)});
  const dm=Math.max(...list.map(q=>q.d));list.forEach(q=>q.at=3*(1-q.d/dm));list.sort((a,b)=>a.at-b.at);finale.on=false;finale.done=true;finale.A=A;finale.at={x:cx*T,y:cy*T,lv:15};const F=finale.L={rise:list,risen:[],t0:time,painted:time};F.fx=floodFx(A,list,()=>'z','rise',()=>time-F.t0)}
if(what==='sink')finaleDrainSlow(A);
if(what==='clear'){run.t0=time-754;dungeonCleared(272,100)}}"""


def web(scenes, out):
    srv, rows, errors = area.serve(), {}, []
    try:
        with sync_playwright() as p:
            b = p.chromium.launch(executable_path=area.CHROME)
            pg, on = None, ''
            for name, q in scenes.items():
                if q['area'] != on:
                    if pg:
                        pg.close()
                    on = q['area']
                    pg = b.new_page(viewport={'width': 720, 'height': 1280})
                    pg.set_default_timeout(120000)
                    pg.on('pageerror', lambda e: errors.append(str(e)))
                    pg.add_init_script("try{localStorage.setItem('ashfen-class','\"warrior\"')}catch(e){}" + STEP)
                    pg.goto('http://127.0.0.1:%d/index.html?debug&film&area=%s' % (area.PORT, on), wait_until='load')
                    pg.wait_for_function('window.__game')
                    pg.evaluate('startGame()')
                    for i in range(400):
                        pg.evaluate('__step(20)')
                        if pg.evaluate(area.WAIT_JS, on):
                            break
                    pg.evaluate('n=>{zoomTo(n);zoomEase=null;zoomLive(n)}', Z)
                if not q.get('keep'):
                    pg.evaluate(SETUP, {**q, 'at': q.get('from', q['at'])})
                    pg.evaluate('__step(30)')
                pg.evaluate('p=>{player.x=p[0];player.y=p[1];player.tx=null;player.hp=maxHP(player.lvl);mobs.length=0}', q['at'])
                if 'do' in q:
                    pg.evaluate(WEB, q['do'])
                at, shots = 0, []
                for f in q['frames']:
                    pg.evaluate('n=>__step(n)', f - at)
                    at = f
                    im = Image.open(io.BytesIO(pg.screenshot())).convert('RGB')
                    c = pg.evaluate('()=>[(player.x-camX)*S/dpr,(player.y-camY)*S/dpr]')
                    w, h = (v * Z for v in q['size'])
                    x, y = round(c[0] + q['look'][0] * Z - w / 2), round(c[1] + (q['look'][1] - 8) * Z - h / 2)
                    shots.append(im.crop((x, y, x + w, y + h)))
                strip = Image.new('RGB', (sum(s.width for s in shots), shots[0].height))
                for i, s in enumerate(shots):
                    strip.paste(s, (i * s.width, 0))
                strip.save(os.path.join(out, 'web_%s.png' % name))
            b.close()
    finally:
        srv.shutdown()
    print('page errors:', errors[:5]) if errors else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', default='/tmp/rooms_cmp')
    ap.add_argument('--only', default='')
    ap.add_argument('--half', default='')
    a = ap.parse_args()
    scenes = {k: v for k, v in SCENES.items() if not a.only or k in a.only.split(',')}
    os.makedirs(a.out, exist_ok=True)
    json.dump({'zoom': Z, 'scenes': scenes}, open(os.path.join(a.out, 'scenes.json'), 'w'))
    if a.half != 'godot':
        web(scenes, a.out)
    if a.half != 'web':
        subprocess.run(['timeout', '300', 'xvfb-run', '-a', '-s', '-screen 0 720x1280x24', 'godot', '--path', os.path.join(area.ROOT, 'godot'), '--fixed-fps', '60', '--rendering-driver', 'opengl3', '--audio-driver', 'Dummy',
                        'res://screen/tests/rooms_shots.tscn', '--', '--out', a.out], check=False,
                       env=dict(os.environ, GALLIUM_OVERRIDE_CPU_CAPS='sse4.1'))   # this machine's software GL crashes on its newest CPU instructions
    for name in scenes:
        two = [os.path.join(a.out, '%s_%s.png' % (h, name)) for h in ('web', 'godot')]
        ims = [Image.open(f) for f in two if os.path.exists(f)]
        if len(ims) < 2:
            continue
        sheet = Image.new('RGB', (ims[0].width, ims[0].height * 2 + 6), (200, 40, 40))
        sheet.paste(ims[0], (0, 0))
        sheet.paste(ims[1], (0, ims[0].height + 6))
        sheet.save(os.path.join(a.out, name + '.png'))


if __name__ == '__main__':
    main()
