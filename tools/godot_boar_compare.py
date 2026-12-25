#!/usr/bin/env python3
"""The Boar Boss's charge side by side, web game above, Godot below, the same moments, true light (tools/godot_fx_compare.py's
way of filming; the Godot half is godot/screen/tests/boss_boar_shots.tscn).
  python3 tools/godot_boar_compare.py --out /tmp/boar"""
import io, json, os, subprocess, sys
from PIL import Image
from playwright.sync_api import sync_playwright
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import godot_fx_compare as fx
area = fx.area
W, H, Z = 96, 76, 3
# boss, you: where they stand; away: where you jump once his lane is locked; frames: 1/60 s from the start of the move
SCENES = {
    'run_e': dict(boss=[70, 100], you=[140, 100], away=[150, 62], frames=[12, 40, 66, 78, 100, 122, 140, 175, 250]),
    'crash_n': dict(boss=[150, 115], you=[150, 80], away=[110, 90], frames=[12, 40, 66, 78, 90, 98, 104, 130, 160]),
    'hit_sw': dict(boss=[170, 70], you=[120, 110], frames=[12, 40, 66, 78, 86, 94, 100, 106, 120]),
    'back_s': dict(boss=[150, 92], you=[150, 70], go='back', frames=[4, 14, 24, 34, 44, 54, 64, 90, 120]),
    'gore_se': dict(boss=[120, 80], you=[146, 100], go='', frames=[4, 14, 24, 32, 36, 42, 48, 56, 64]),
    'die_w': dict(boss=[150, 90], you=[110, 90], go='die', frames=[4, 14, 24, 40, 60, 80, 110, 160, 220]),
}
START = """q=>{player.x=q.you[0];player.y=q.you[1];player.tx=null;player.hp=1e6;dev.god=true;player.target=null;const m=window.__bb=mobs.find(o=>o.type==='boarboss')||window.__bb;if(!mobs.includes(m))mobs.push(m);mobs.length=0;mobs.push(m);fxo.length=0;parts.length=0;
 m.dead=false;m.hp=m.maxhp;m.stun=0;m.x=q.boss[0];m.y=q.boss[1];m.state='chase';m.threat={p:1,pet:0};m.bc=null;m.atk=99;m._b8=null;m.dir=q.you[0]<m.x?-1:1;bcS(m).cd=99;
 if(q.go==='die'){m.hp=0;b8View&&bcView(m,false);killMob(m)}else if(q.go===''){m.atk=0.55}else bcGo(m,q.go||'wind')}"""


def web(out):
    srv, rows, errs = area.serve(), {}, []
    try:
        with sync_playwright() as p:
            b = p.chromium.launch(executable_path=area.CHROME)
            pg = b.new_page(viewport={'width': 720, 'height': 1280})
            pg.on('pageerror', lambda e: errs.append(str(e)))
            pg.add_init_script("try{localStorage.setItem('ashfen-class','\"warrior\"')}catch(e){}" + fx.STEP)
            pg.goto('http://127.0.0.1:%d/index.html?debug&film&area=boar_cave' % area.PORT, wait_until='load')
            pg.wait_for_function('window.__game')
            pg.evaluate('startGame()')
            for i in range(400):
                pg.evaluate('__step(20)')
                if pg.evaluate(area.WAIT_JS, 'boar_cave'):
                    break
            pg.evaluate("n=>{zoomTo(n);zoomEase=null;zoomLive(n);window.__bb=mobs.find(o=>o.type==='boarboss')}", Z)
            pg.evaluate(fx.SETUP, dict(at=[150, 100], lvl=13))
            for name, q in SCENES.items():
                pg.evaluate("()=>{if(!mobs.includes(__bb))mobs.push(__bb)}")
                pg.evaluate(START, q)
                at, shots = 0, []
                for f in q['frames']:
                    for i in range(f - at):
                        pg.evaluate('__step(1)')
                        if 'away' in q and pg.evaluate("()=>__bb.bc&&__bb.bc.lock"):
                            pg.evaluate('a=>{player.x=a[0];player.y=a[1]}', q['away'])
                    at = f
                    im = Image.open(io.BytesIO(pg.screenshot())).convert('RGB')
                    c = pg.evaluate('()=>[(__bb.x-camX)*S/dpr,(__bb.y-camY)*S/dpr]')
                    x, y = round(c[0] - W * Z / 2), round(c[1] - 12 * Z - H * Z / 2)
                    shots.append(im.crop((x, y, x + W * Z, y + H * Z)))
                rows[name] = shots
            b.close()
    finally:
        srv.shutdown()
    print('page errors:', errs[:5]) if errs else None
    return rows


if __name__ == '__main__':
    out = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else '/tmp/boar'
    os.makedirs(out, exist_ok=True)
    json.dump({'w': W, 'h': H, 'zoom': Z, 'scenes': SCENES}, open(out + '/scenes.json', 'w'))
    rows = web(out) if '--godot' not in sys.argv else {n: None for n in SCENES}
    subprocess.run(['timeout', '300', 'xvfb-run', '-a', '-s', '-screen 0 720x1280x24', 'godot', '--audio-driver', 'Dummy', '--path', os.path.join(area.ROOT, 'godot'), '--fixed-fps', '60',
                    '--rendering-driver', 'opengl3', 'res://screen/tests/boss_boar_shots.tscn', '--', '--out', out], check=False,
                   env=dict(os.environ, GALLIUM_OVERRIDE_CPU_CAPS='sse4.1'))   # this machine's software GL crashes on its newest CPU instructions
    for n, r in rows.items():
        k = len(SCENES[n]['frames'])
        if r:
            s = Image.new('RGB', (W * Z * k, H * Z))
            for i, im in enumerate(r):
                s.paste(im, (i * W * Z, 0))
            s.save('%s/web_%s.png' % (out, n))
        a, g = (Image.open('%s/%s_%s.png' % (out, h, n)) for h in ('web', 'godot'))
        s = Image.new('RGB', (a.width, a.height * 2 + 6), (200, 40, 40))
        s.paste(a, (0, 0)); s.paste(g, (0, a.height + 6))
        s.save('%s/%s.png' % (out, n)); print('%s/%s.png' % (out, n))
