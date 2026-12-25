#!/usr/bin/env python3
"""Brother Iris side by side, web game above, Godot below, the same moments of the same fight, true light, 4 screen px a game px.
  python3 tools/godot_iris_compare.py --out /tmp/iris [--only rise,open]
Scenes run in order in one visit (the entrance happens once a run). The Godot half is screen/tests/boss_iris_shots.tscn."""
import argparse, io, json, os, subprocess, sys
from PIL import Image
from playwright.sync_api import sync_playwright

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import godot_export_area as area
import godot_fx_compare as fx

area.PORT = 8792
Z, W, H = 4, 150, 130
HOME = [272, 74]
# you: where you stand from his spot; do: what is set up; frames: which 1/60 s after that; hp: his health; mid: the picture's middle
SCENES = {
    'pray': dict(you=[10, 75], do='', frames=[2, 40, 80], mid=[0, -10]),
    'rise': dict(you=[10, 50], do='', frames=[10, 50, 75, 95, 105, 118], mid=[0, -10]),
    'candles': dict(you=[10, 50], do='', frames=[2, 6, 14, 30], mid=[0, 0]),
    'breath': dict(you=[25, 62], do='calm', frames=[2, 100, 150, 200, 330], mid=[0, 20]),
    'ring': dict(you=[-25, 80], do='ring', frames=[40, 90, 200, 380, 500], mid=[0, 20]),
    'swing': dict(you=[-20, 30], do='swing', frames=[10, 34, 40, 46, 50, 60], mid=[0, 0]),
    'bolt': dict(you=[-20, 78], do='bolt', frames=[20, 60, 98, 106, 116], mid=[0, 20]),
    'wake': dict(you=[80, 66], do='wake', hp=0.82, frames=[25, 38, 46, 52, 62, 100], mid=[85, 25]),
    'open': dict(you=[25, 62], do='calm', hp=0.49, frames=[10, 40, 58, 72, 115, 135, 165, 230], mid=[0, -10]),
    'burn': dict(you=[25, 62], do='late', hp=0.43, frames=[4, 12, 24, 36, 44, 60, 120], mid=[0, 0]),
    'sweep2': dict(you=[25, 62], do='ring', hp=0.43, frames=[100, 200, 300], mid=[0, 20]),
    'death': dict(you=[25, 62], do='die', frames=[4, 16, 26, 40, 60, 80, 95, 110], mid=[0, 0]),
    'souls': dict(you=[25, 62], do='', frames=[2, 14, 26, 36, 46, 56, 70, 90], mid=[0, 0]),
    'watch': dict(you=[-25, 62], do='', frames=[60, 120, 180], mid=[0, 0]),
    'flee': dict(you=[-25, 62], do='win', frames=[20, 60, 90, 110], mid=[0, 0]),
}
SET = r"""([q,home,n])=>{const D=q.do,m=mobs.find(o=>o.type==='malrec'&&!o.dead);
  player.x=home[0]+q.you[0];player.y=home[1]+q.you[1];player.tx=null;player.target=null;time=1000+n*100;
  if(m&&D){for(let i=mobs.length;i--;)if(mobs[i]!==m)mobs.splice(i,1);const F=m.mf;m.x=home[0];m.y=home[1];m.state='chase';m.maxhp=1e5;m.hp=1e5*(q.hp||1);m.casting=null;m.bolt=99;m.healCd=99;m.atk=9;m.swT=0;m.near=0;
    F.a=[0,0.8];F.r=[30,31];F.fl=0;F.flk=0;F.mv=null;F.sc=99;F.off=[0,0,0,0];F.t=n*100;if(D!=='wake')m.wakes=2;else m.wakes=0;m.wakeQ=[];if(D!=='late'&&D!=='ring')F.p2=F.p2>0&&q.hp<0.5?F.p2:-1;
    if(D==='late')F.p2=6;if(D==='ring')malStart(m,F.p2>=0?'sweep2':'sweep');if(D==='bolt')m.bolt=0;if(D==='swing')m.atk=0.7;if(D==='die'){m.hp=0;killMob(m)}}
  if(D==='win')finale.mobs.slice().forEach(o=>{o.hp=0;killMob(o)})}"""


def web(scenes):
    srv, rows, errors = area.serve(), {}, []
    try:
        with sync_playwright() as p:
            b = p.chromium.launch(executable_path=area.CHROME)
            pg = b.new_page(viewport={'width': 720, 'height': 1280})
            pg.set_default_timeout(120000)
            pg.on('pageerror', lambda e: errors.append(str(e)))
            pg.add_init_script("try{localStorage.setItem('ashfen-class','\"warrior\"')}catch(e){}" + fx.STEP)
            pg.goto('http://127.0.0.1:%d/index.html?debug&film&area=dungeon1_f2' % area.PORT, wait_until='load')
            pg.wait_for_function('window.__game')
            pg.evaluate('startGame()')
            for i in range(400):
                pg.evaluate('__step(20)')
                if pg.evaluate(area.WAIT_JS, 'dungeon1_f2'):
                    break
            pg.evaluate("""n=>{zoomTo(n);zoomEase=null;zoomLive(n);floatText=()=>{};settings.tutorial=false;player.lvl=15;
              document.querySelectorAll('body *').forEach(e=>{if(e.tagName!=='CANVAS'&&!e.querySelector('canvas#c')&&e.id!=='view'&&!e.contains(cv))e.style.visibility='hidden'})}""", Z)
            for n, (name, q) in enumerate(scenes):
                pg.evaluate(SET, [q, HOME, n])
                at, shots = 0, []
                for f in q['frames']:
                    pg.evaluate("n=>{for(let i=0;i<n;i++){player.hp=maxHP(player.lvl);player.dead=false;__step(1)}}", f - at)
                    at = f
                    im = Image.open(io.BytesIO(pg.screenshot())).convert('RGB')
                    c = pg.evaluate('p=>[(p[0]-camX)*S/dpr,(p[1]-camY)*S/dpr]', [HOME[0] + q['mid'][0], HOME[1] + q['mid'][1]])
                    x, y = round(c[0] - W * Z / 2), round(c[1] - H * Z / 2)
                    shots.append(im.crop((x, y, x + W * Z, y + H * Z)))
                rows[name] = shots
            b.close()
    finally:
        srv.shutdown()
    print('page errors:', errors[:5]) if errors else None
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', default='/tmp/iris')
    ap.add_argument('--only', default='')
    ap.add_argument('--godot', action='store_true', help='film Godot only, beside the web pictures of the last run')
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    scenes = [(k, v) for k, v in SCENES.items() if not a.only or k in a.only.split(',')]
    json.dump({'zoom': Z, 'w': W, 'h': H, 'home': HOME, 'scenes': [dict(q, name=k) for k, q in scenes]}, open(os.path.join(a.out, 'scenes.json'), 'w'))
    if not a.godot:
        for name, shots in web(scenes).items():
            strip = Image.new('RGB', (W * Z * len(shots), H * Z))
            for i, im in enumerate(shots):
                strip.paste(im, (i * W * Z, 0))
            strip.save(os.path.join(a.out, 'web_%s.png' % name))
    subprocess.run(['timeout', '300', 'xvfb-run', '-a', '-s', '-screen 0 720x1280x24', 'godot', '--path', os.path.join(area.ROOT, 'godot'), '--fixed-fps', '60',
                    '--rendering-driver', 'opengl3', 'res://screen/tests/boss_iris_shots.tscn', '--', '--out', a.out], check=False)
    for name, _ in scenes:
        up, down = [Image.open(os.path.join(a.out, '%s_%s.png' % (k, name))).convert('RGB') for k in ('web', 'godot')]
        sheet = Image.new('RGB', (up.width, up.height * 2 + 6), (200, 40, 40))
        sheet.paste(up, (0, 0))
        sheet.paste(down, (0, up.height + 6))
        sheet.save(os.path.join(a.out, name + '.png'))


if __name__ == '__main__':
    main()
