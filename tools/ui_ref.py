#!/usr/bin/env python3
"""Pictures of the web game's interface at the size the Godot page is drawn at (720 px wide = 384 css px, his phone), to lay beside
Godot's while the interface is carried over 1 for 1 (GODOTUI). Also ui_ref.json: where every piece stands, in Godot page px.

  python3 tools/ui_ref.py --out /tmp/uiref [--cls magician] [--only menu,spells]"""
import argparse, json, os, sys, time
from playwright.sync_api import sync_playwright
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import godot_export_area as area

K = 1.875                                        # Godot page px per css px
area.PORT = int(os.environ.get('PORT', 8791))
BOXES = """k=>{const o={};document.querySelectorAll('#view [id],#controls .gb,#controls .gtb,.modal.show button,.modal.show h1,.modal.show h2').forEach((e,i)=>{const r=e.getBoundingClientRect(),c=getComputedStyle(e);
 if(!r.width||c.visibility==='hidden')return;o[e.id||e.className+'#'+(e.dataset.slot??i)+(e.textContent||'').slice(0,18)]={box:[r.left,r.top,r.width,r.height].map(v=>Math.round(v*k*10)/10),font:Math.round(parseFloat(c.fontSize)*k*10)/10,color:c.color}});return o}"""
SETUP = """([cls,lv])=>{player.lvl=lv;player.hp=maxHP(lv)*0.72;player.mp=maxMP(lv)*0.55;inv.copper=1234;wiz.orb=1;wiz.seen=1;quest.seen=1;
 for(const id of ['ring1','orb1'])try{giveItem(id,1)}catch(e){}
 if(typeof syncBar==='function')syncBar();if(typeof buildControls==='function')buildControls();if(typeof questMark==='function')questMark();if(typeof tut!=='undefined'){tut.s='done'}}"""
STEPS = [
    ('play', None),
    ('target', "()=>{const m=mobs.filter(q=>!q.dead).sort((a,b)=>dist(a,player)-dist(b,player))[0];player.target=m;m.hp=m.maxhp*0.6}"),
    ('sword', "()=>toggleSword(true)"),
    ('log', "()=>{toggleSword(false);toggleLogPanel(true)}"),
    ('menu', "()=>{toggleLogPanel(false);openModal('menuUI');setMenuTab('home')}"),
    ('spells', "()=>setMenuTab('spells')"),
    ('spellcard', "()=>openSpellCard(loadout[0])"),
    ('skills', "()=>{document.querySelectorAll('#spellUI.show').forEach(m=>m.classList.remove('show'));openModal('menuUI');setMenuTab('skills')}"),
    ('maps', "()=>setMenuTab('maps')"),
    ('group', "()=>setMenuTab('group')"),
    ('settings', "()=>setMenuTab('settings')"),
    ('settings_more', "()=>{const b=document.getElementById('moreset');if(b)b.click()}"),
    ('settings_end', "()=>{const m=document.querySelector('#menuUI .mbody');m.scrollTop=m.scrollHeight}"),
    ('help', "()=>setMenuTab('help')"),
    ('bags', "()=>{charTab='char';charSel=null;openModal('charUI')}"),
    ('bag_card', "()=>{charSel={bag:0};renderChar()}"),
    ('journal', "()=>{charTab='journal';charSel=null;renderChar()}"),
    ('arrange', "()=>{document.querySelectorAll('.modal.show').forEach(m=>m.classList.remove('show'));setArranging(true)}"),
]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', default='/tmp/uiref')
    ap.add_argument('--cls', default='magician')
    ap.add_argument('--lvl', type=int, default=12)
    ap.add_argument('--only', default='')
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    srv, where = area.serve(), {}
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=area.CHROME)
        cx = b.new_context(viewport={'width': 384, 'height': 727}, device_scale_factor=K, has_touch=True, is_mobile=True)
        pg = cx.new_page()
        pg.set_default_timeout(120000)
        pg.on('pageerror', lambda e: print('page error', e))
        url = 'http://127.0.0.1:%d/index.html?debug&film&area=crossroads' % area.PORT
        pg.goto(url, wait_until='load')
        pg.evaluate("c=>{localStorage.setItem('ashfen-class',JSON.stringify(c));}", a.cls)
        pg.goto(url + '&class=' + a.cls, wait_until='load')
        pg.wait_for_function('window.__game')
        pg.screenshot(path=os.path.join(a.out, 'intro.png'))
        where['intro'] = pg.evaluate(BOXES, K)
        pg.evaluate('startGame()')
        time.sleep(3)
        print('class', pg.evaluate('CLS'))
        pg.evaluate(SETUP, [a.cls, a.lvl])
        time.sleep(1)
        for name, js in STEPS:
            try:
                if js:
                    pg.evaluate(js)
                time.sleep(0.6)
                if not a.only or name in a.only.split(','):
                    pg.screenshot(path=os.path.join(a.out, f'{a.cls}_{name}.png'))
                    where[name] = pg.evaluate(BOXES, K)
            except Exception as e:
                print(name, 'failed:', str(e)[:300])
        b.close()
    srv.shutdown()
    json.dump(where, open(os.path.join(a.out, f'{a.cls}.json'), 'w'), indent=0)


if __name__ == '__main__':
    main()
