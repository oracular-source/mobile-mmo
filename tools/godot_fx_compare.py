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
# Spells (SPELLFX1). cast: press the real button, so a cast bar runs. lvl: looks grow with it.
def spell(cls, ab, frames, mob=(44, 4), staff='oakstaff', **more):
    return dict(MOVE, cls=cls, ab=ab, gear={'weapon': staff} if staff else {}, frames=frames, mob=['beetle', *mob] if mob else None, look=[22, 0] if mob else [0, 0]) | more


SPELLS = {
    'bolt_frost': spell('wizard', 'frost', [4, 10, 14, 17, 20, 24, 30]),
    'bolt_frost_n': spell('wizard', 'frost', [4, 10, 14, 17, 20, 24, 30], mob=(0, -44)),
    'bolt_fireball': spell('wizard', 'fireball', [20, 60, 110, 122, 126, 130, 138], cast=1),
    'bolt_tap': spell('necro', 'tap', [4, 10, 14, 17, 20, 24, 30], staff=None),
    'glow_heal': spell('cleric', 'gheal', [6, 40, 90, 140, 152, 156, 160], mob=None, staff=None, cast=1),
    'glow_root': spell('druid', 'root', [6, 16, 30, 38, 42, 48, 60], staff='mosscrook', cast=1),
    'glow_ward': spell('shaman', 'ward', [6, 30, 60, 88, 94, 98, 110], mob=None, staff=None, cast=1),
    'spark_plague': spell('necro', 'plague', [4, 10, 16, 20, 26, 40], staff=None),
}
SCENES.update(SPELLS)
# What spells leave on the ground: just learned (its level) and 16. pet: that one stands by you first. away: you
# step off it at once, so it can be seen.
GROUND = {
    'ground_consec': spell('paladin', 'consec', [10, 20, 24, 30, 45, 80], mob=None, staff=None, lvl=7),
    'ground_consec16': spell('paladin', 'consec', [16, 22, 28, 38, 50, 80], mob=None, staff='imace', lvl=16),
    'ground_nova': spell('wizard', 'nova', [12, 18, 22, 28, 40, 54], mob=(20, 10), look=[0, 0], lvl=7),
    'ground_nova16': spell('wizard', 'nova', [12, 18, 22, 28, 40, 54], mob=(20, 10), look=[0, 0], lvl=16),
    'ground_fwall': spell('wizard', 'fwall', [10, 16, 22, 34, 60, 90], mob=(36, 4), look=[30, 4], lvl=11),
    'ground_fwall16': spell('wizard', 'fwall', [16, 22, 34, 60, 440, 470], mob=(4, 34), look=[4, 30], lvl=16),
    'ground_totem': spell('shaman', 'totem', [10, 18, 24, 40, 70, 100], mob=None, staff=None, lvl=8, away=[16, -6], look=[-16, 6]),
    'ground_volley': spell('ranger', 'volley', [2, 10, 20, 40, 60, 80], staff=None, lvl=9),
    'ground_trap': spell('ranger', 'trap', [2, 10, 20, 40, 60, 80], mob=None, staff=None, lvl=8, away=[16, -6], look=[-16, 6]),
    'ground_snap': spell('ranger', 'trap', [2, 6, 12, 20, 30, 45], mob=(8, 0), staff=None, lvl=8),
    'ground_boom': spell('magician', 'detonate', [2, 10, 14, 18, 24, 36], mob=None, staff='tinscep', pet=['fire', -12, 4], lvl=9),
}
SCENES.update(GROUND)
# Thrown, shot and sung. more: others already fighting him, [type, dx, dy]; with: what a level 10+ choice adds to the move.
THROWN = {
    'thrown_arrow': spell('ranger', 'shoot', [6, 9, 12, 14, 17, 24, 34], mob=(36, 4), staff='hbow'),
    'thrown_arrow_n': spell('ranger', 'shoot', [6, 9, 12, 14, 17, 24, 34], mob=(12, -22), staff='hbow'),
    'thrown_rock': spell('ranger', 'shoot', [2, 5, 8, 11, 14, 20, 26], mob=(36, 4), staff=None),
    'thrown_ensnare': spell('ranger', 'ensnare', [6, 9, 12, 14, 17, 22, 28], mob=(36, 4), staff='hbow'),
    'thrown_ensnare_bare': spell('ranger', 'ensnare', [10, 14, 18, 22, 25, 30, 36], mob=(36, 4), staff=None),
    'thrown_volley': spell('ranger', 'volley', [10, 18, 28, 40, 54, 60, 66, 80, 114, 122], mob=(36, 4), staff='hbow'),
    'thrown_volley_bare': spell('ranger', 'volley', [10, 14, 18, 22, 26, 30, 36], mob=(36, 4), staff=None),
    'thrown_knife': spell('rogue', 'knife', [10, 20, 24, 28, 31, 34, 37, 42, 48], mob=(34, 4), staff='dagger', more=[['beetle', 40, -14], ['beetle', 22, 18]]),
    'thrown_knife_bare': spell('rogue', 'knife', [6, 11, 14, 18, 22, 25, 30], mob=(34, 4), staff=None),
    'thrown_stab': spell('rogue', 'stab', [3, 6, 10, 16, 28, 31, 35, 40], mob=(16, 0), staff='dagger'),
    'thrown_flurry': spell('monk', 'flurry', [3, 6, 10, 15, 21, 27, 32, 40], mob=(16, 0), staff=None),
    'thrown_kick': spell('monk', 'fkick', [3, 6, 9, 12, 16, 22, 28], mob=(40, 0), staff=None),
    'thrown_twin': spell('necro', 'tap', [1, 4, 7, 10, 14, 20], mob=(20, 6), staff=None, more=[['beetle', 38, -14]], **{'with': {'twin': 0.5}}),
    'thrown_recoil': spell('ranger', 'disengage', [1, 4, 7, 10, 14, 20], mob=(20, 6), staff='hbow', **{'with': {'recoil': 5}}),
    'song_start': spell('bard', 'dirge', [2, 8, 14, 20, 30, 45, 60, 72], mob=None, staff='rapier'),
}
SCENES.update(THROWN)
# What stays round you or your pet, each as learned and at level 16 (_16). pet: [the ability that calls it, dx, dy], out before he
# casts; soak: a hit lands on his shield right after this frame (one of `frames`).
SELF = {
    'bubble': spell('wizard', 'mshield', [8, 18, 24, 60, 64, 80], mob=None, lvl=9, soak=60),
    'bones': spell('necro', 'bones', [8, 17, 24, 60, 64, 72, 80], mob=None, staff=None, lvl=11, soak=60),
    'aura': spell('cleric', 'aura', [8, 17, 21, 26, 40, 80], mob=None, staff=None, lvl=11),
    'bark': spell('druid', 'bark', [8, 20, 40, 55, 70, 85], mob=None, staff='mosscrook', lvl=9),
    'burn': spell('magician', 'burnout', [16, 24, 34, 48, 60, 90, 120], mob=None, staff='tinscep', lvl=7, pet=['earth', 22, 4], look=[14, 0]),
    'link': spell('magician', 'elink', [10, 18, 24, 32, 36, 60], mob=None, staff='tinscep', lvl=11, pet=['fire', 24, 6], look=[14, 0]),
    'blink': spell('wizard', 'blink', [1, 4, 7, 10, 13, 16], mob=None, lvl=5, look=[-36, 0]),
    'shroud': spell('necro', 'shroud', [14, 20, 26, 32, 38, 44], mob=None, staff=None, lvl=9, pet=['raise', 20, 4]),
    'blood': spell('shadowknight', 'bdraw', [6, 14, 20, 24, 28, 34], mob=(20, 8), staff=None, lvl=9, look=[8, 0]),
}
SCENES.update({'self_' + k: q for k, q in SELF.items()})
SCENES.update({'self_%s_16' % k: dict(q, lvl=16) for k, q in SELF.items()})
STEP = """window.__cbs=[];window.requestAnimationFrame=cb=>{window.__cbs.push(cb);return 1};window.__ts=1000;
window.__step=n=>{for(let i=0;i<n;i++){window.__ts+=1000/60;const L=window.__cbs;window.__cbs=[];L.forEach(f=>f(window.__ts))}}"""
SETUP = """q=>{for(const s of['weapon','offhand','chest','head','legs']){delete inv.equip[s];if((q.gear||{})[s])inv.equip[s]=q.gear[s]}player.lvl=q.lvl||12;player.hp=maxHP(player.lvl);player.x=q.at[0];player.y=q.at[1];player.tx=null;
  player.target=null;player.pose=null;decoy=null;pet=null;player.buffs={};player.cds={};player.gcd=0;player.dir=1;player.p8v='se';settings.tutorial=false;
  mobs.length=0;parts.length=0;fxo.length=0;grounds.length=0;traps.length=0;moveHeld.length=0;floatText=()=>{};
  document.querySelectorAll('body *').forEach(e=>{if(e.tagName!=='CANVAS'&&!e.querySelector('canvas#c')&&e.id!=='view'&&!e.contains(cv))e.style.visibility='hidden'})}"""
MOB = """q=>{mobs.length=0;if(!q.mob)return;const n=mobs.length;let m=spawn({type:q.mob[0],lv:[9,9],x:player.x+q.mob[1],y:player.y+q.mob[2],timer:0,mob:null,group:null});if(!mobs.includes(m))mobs.push(m);
  m.x=player.x+q.mob[1];m.y=player.y+q.mob[2];m.stun=99;m.hp=m.maxhp=99999;player.target=m;m.dir=-1;player.gcd=99; // no swing of his own before the press
  for(const o of q.more||[]){const e=spawn({type:o[0],lv:[9,9],x:player.x+o[1],y:player.y+o[2],timer:0,mob:null,group:null});if(!mobs.includes(e))mobs.push(e);
    e.x=player.x+o[1];e.y=player.y+o[2];e.stun=99;e.hp=e.maxhp=99999;e.dir=-1;e.state='chase';e.threat.p=5}}"""


PET = """q=>{const a=ABI[q.pet[0]]||BASE_AB[q.pet[0]];raisePet(a.pet);pet.x=player.x+q.pet[1];pet.y=player.y+q.pet[2];parts.length=0}"""
SOAK = """()=>{if(player.buffs.mshield>0)player.msHit=time;else{player.soakN--;boneBreak(player,player.soakN)}}"""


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
                    if q.get('pet'):
                        pg.evaluate(PET, q)
                    pg.evaluate('__step(3)')
                    if 'ab' in q:
                        ok = pg.evaluate("([a,w])=>{const s=Object.assign({},BASE_AB[a],w);const n=player.target;applyAbility(s,n);player.gcd=99}" if not q.get('cast') else
                                    "([a])=>{player.mp=9999;player.gcd=0;player.cds={};const s=ABI[a];player.cast={a:s,time:0,t:player.target}}", [q['ab'], q.get('with', {})])
                    if 'away' in q:
                        pg.evaluate('d=>{player.x+=d[0];player.y+=d[1]}', q['away'])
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
                        if q.get('soak') == f:
                            pg.evaluate(SOAK)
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
