#!/usr/bin/env python3
"""What the spell looks need to know about each class's moves, read out of the web game: godot/assets/fx/spells.json.

  python3 tools/godot_export_spells.py       # after tools/godot_export_hero.py, whenever a cast or a skill's drawing changes

  moves[class][ability]  the numbers on a drawn move (PLAYER_DIRS arm.sk): fx (seconds until its effect comes out), rel (the shot
                         leaves the hand, the light peaks), glow, land, low... `bare` = what differs with empty hands (arm.ske)
  tips[class][clip][weapon sheet, "" = bare hands][view][beat] = [x, y] from his feet: the head of the staff, or the hand
  hits[class][clip]      seconds to each blow of a move whose blow isn't simply after its wind-up (poseHits): Stab, Flurry, kicks
  soft[class]            weapons whose glow is light only, with no bright pixel on the wood (the Druid's crook)
Nothing here is typed in by hand: Godot reads the same numbers the web game draws with.
"""
import json, os, sys
from playwright.sync_api import sync_playwright

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import godot_export_hero as hero

hero.PORT = 8792
READ = r"""([weapons])=>{const D=PLAYER_DIRS[CLS],A=D.arm,out={moves:{},tips:{},soft:[],hits:{}},lk={chest:0,head:0,legs:0};
const DROP={T:1,v:1,arm:1,no:1,dust:1,turn:1,step:1,so:1};
const per=W=>{const o={};for(const e of['at','gl','up','out'])if(W.v.s&&W.v.s[e]!==undefined)o[e]=P8_KEYS.map(v=>W.v[v][e]);return o};
const nums=W=>{const o=per(W);for(const k in W)if(!DROP[k])o[k]=W[k];return o};
for(const id of Object.keys(A.sk||{})){const q=nums(A.sk[id]);q.first=A.sk[id].T[0];const E=A.ske&&A.ske[id];if(E){const b=nums(E);b.first=(E.T||A.sk[id].T)[0];const d={};for(const k in b)if(JSON.stringify(b[k])!==JSON.stringify(q[k]))d[k]=b[k];if(Object.keys(d).length)q.bare=d}out.moves[id]=q}
for(const id of Object.keys(A.cs||{})){const W=A.cs[id];out.moves[id]={dull:W.dull?1:0,faint:W.faint?1:0}}
const Y=PLAYER15[CLS]||{};for(const k in Y.hit||{})if(Y.hit[k].length)out.hits[k]=poseHits(CLS,k,atkT(CLS,k)||Y.t[k]).map(x=>+x.toFixed(3));
const tip=(W,wid)=>P8_KEYS.map(v=>W.v[v].b.map((b,i)=>{const G={cls:CLS,set:'',D:wid?A.V:D,A,wid,oid:'',ol:'',lk},P=p8Swing(G,W,v,i,b.l||0);return[P.head[0]-P.ax,1-P.im.h+(P.im.by||0)+P.head[1]]}));
const put=(clip,W,wid)=>{(out.tips[clip]=out.tips[clip]||{})[wid]=tip(W,wid)};
for(const wid of[''].concat(weapons)){
  if(A.cx)put('cast',!wid&&A.cxe||A.cx,wid);
  for(const id of Object.keys(A.cs||{}))put(id,!wid&&A.cse&&A.cse[id]||A.cs[id],wid);
  for(const id of Object.keys(A.sk||{}))if(!(BASE_AB[id]||{melee:1}).melee)put(id,!wid&&A.ske&&A.ske[id]||A.sk[id],wid)}
const E=inv.equip.weapon;for(const w of weapons){inv.equip.weapon=w;const im=playerImg();if(im&&im.soft)out.soft.push(w)}inv.equip.weapon=E;
return out}"""


def main():
    out, srv = {'moves': {}, 'tips': {}, 'soft': {}, 'hits': {}}, hero.serve()
    try:
        with sync_playwright() as p:
            b = p.chromium.launch(executable_path='/usr/bin/google-chrome') if os.path.exists('/usr/bin/google-chrome') else p.chromium.launch()
            for cls in hero.CLASSES:
                pg = b.new_page()
                pg.add_init_script("try{localStorage.setItem('ashfen-class',JSON.stringify('%s'))}catch(e){}" % cls)
                pg.goto('http://127.0.0.1:%d/index.html?debug' % hero.PORT, wait_until='load')
                pg.wait_for_function('window.__game')
                pg.evaluate('startGame()')
                sheets = json.load(open(os.path.join(hero.ROOT, 'godot', 'assets', cls, 'hero.json')))['items']
                r = pg.evaluate(READ, [sorted({i['sheet'] for i in sheets.values() if i['slot'] == 'weapon'})])
                for k in out:
                    out[k][cls] = r[k]
                pg.close()
                print(cls, len(r['moves']), 'moves,', len(r['tips']), 'clips, soft:', ' '.join(r['soft']) or '-')
            b.close()
    finally:
        srv.shutdown()
    path = os.path.join(hero.ROOT, 'godot', 'assets', 'fx', 'spells.json')
    json.dump(out, open(path, 'w'), separators=(',', ':'))
    print(path, os.path.getsize(path) // 1024, 'KB')


if __name__ == '__main__':
    main()
