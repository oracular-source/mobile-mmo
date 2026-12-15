"""Films the live main swing in 8 directions (Art 1, P8): the game as players get it, nothing swapped in.
who = me (your own Strike) or mate (another player's, through the same message teammates get).
Run: python3 tools/showcase/swing_game.py <mob> <me|mate> <version tag>   -> front and back clips, true speed and slowed"""
import base64, io, os, sys
from PIL import Image
from playwright.sync_api import sync_playwright
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); MOB, WHO, TAG = sys.argv[1:4]
W, H, S, N = 84, 72, 5, 44
JS = """([mob,who,W,H,N])=>{const G=__game,P=G.player;simState.busy=true;const out={};
 const D={nw:[-1,-1],n:[0,-1],ne:[1,-1],w:[-1,0],e:[1,0],sw:[-1,1],s:[0,1],se:[1,1]};
 inv.equip={weapon:'gwblade',offhand:'kite'};const cv=document.getElementById('cv')||document.querySelector('canvas');
 for(const v in D){const[dx,dy]=D[v],n=Math.hypot(dx,dy);mobs.length=0;parts.length=0;floats.length=0;peers.clear();net.state='off';
  let o=P;P.x=372;P.y=330;P.tx=null;P.pose=null;P.cds={};P.gcd=0;P.dead=0;P.p8v='se';P._p8x=null;P.target=null;
  const m=G.arenaMob(mob,7,0,0),r=reachOf(m)-0.5;
  if(who==='mate'){P.x=330;P.y=352;o={id:'g1',net:1,cls:'warrior',x:372,y:330,dir:1,w:'gwblade',oh:'kite',ch:'',hd:'',lg:'',walk:0,moving:false,z:zoneId,hp:90,mhp:90,name:''}}
  m.x=o.x+dx/n*r;m.y=o.y+dy/n*r;m.hx=m.x;m.hy=m.y;m.maxhp=m.hp=9999;m.state='idle';m.dir=dx>0?-1:1;if(who==='me'){m.state='chase';m.threat={p:999,pet:0};P.target=m}
  const c=document.createElement('canvas');c.width=W;c.height=H;const g=c.getContext('2d');g.imageSmoothingEnabled=false;out[v]=[];const seen=[];
  const tick=()=>{m.atk=99;P.hp=maxHP(P.lvl);time+=1/30;if(who==='me')update(1/30);m.x=o.x+dx/n*r;m.y=o.y+dy/n*r;if(who==='mate'){net.state='on';peers.set('g1',o)}render();if(who==='mate'){peers.clear();net.state='off'}};
  for(let i=0;i<10;i++){m.state=who==='me'?'chase':'idle';P.gcd=9;tick()}floats.length=0;
  for(let i=0;i<N;i++){if(i===10){if(who==='me'){P.gcd=0;P.cds={};cast(ABI.strike,true)}else{net.state='on';peers.set('g1',o);peerMove(o,{mn:1,ph:1,ml:1,n:'Strike',tx:m.x,ty:m.y,au:1})}}
   tick();if(i>10&&i<24)seen.push((o.pose&&o.pose.v)||'-');
   g.drawImage(cv,Math.round((Math.round(o.x)-(W>>1)-camX)*S),Math.round((Math.round(o.y)-8-(H>>1)-camY)*S),W*S,H*S,0,0,W,H);out[v].push(c.toDataURL())}
  out[v+'_d']=[seen.join(' '),o.p8v,m.maxhp-m.hp]}
 return out}"""
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome'); pg = b.new_page(viewport={'width': 390, 'height': 844}); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    u = 'file://' + R + '/index.html?debug&film'; pg.goto(u); pg.evaluate("localStorage['ashfen-class']=JSON.stringify('warrior')")
    pg.goto(u + '&level=9&area=crossroads'); pg.wait_for_timeout(1200)
    try: pg.click('text=Play', timeout=1500)
    except Exception: pass
    pg.wait_for_timeout(800); pg.evaluate("()=>__game.enterZone('town')"); pg.wait_for_timeout(5000)
    r = pg.evaluate(JS, [MOB, WHO, W, H, N]); b.close()
print({k: v for k, v in r.items() if k.endswith('_d')}, errs)
im = {v: [Image.open(io.BytesIO(base64.b64decode(f.split(',')[1]))).convert('RGB') for f in r[v]] for v in r if not v.endswith('_d')}
for half, grid in (('front', ['w', 'sw', 's', 'se']), ('back', ['nw', 'n', 'ne', 'e'])):
    fr = []
    for i in range(N):
        c = Image.new('RGB', (W * 2 + 1, H * 2 + 1), (11, 10, 15))
        for j, v in enumerate(grid): c.paste(im[v][i], ((j % 2) * (W + 1), (j // 2) * (H + 1)))
        fr.append(c.resize((c.width * S, c.height * S), Image.NEAREST))
    for nm, ms in (('', 33), ('-slow', 110)):
        if WHO == 'mate' and nm: continue
        fr[0].save(os.path.join(R, 'docs/media/clips', '%s-%s-%s-%s%s.gif' % (TAG, WHO, MOB, half, nm)), save_all=True, append_images=fr[1:], duration=ms, loop=0)
sh = Image.new('RGB', (W * 8, H * 4))
for i, v in enumerate(['nw', 'n', 'ne', 'e', 'se', 's', 'sw', 'w']):
    for j, f in enumerate((13, 17, 20, 30)): sh.paste(im[v][f], (i * W, j * H))
sh.resize((sh.width * 2, sh.height * 2), Image.NEAREST).save('/tmp/swing_sheet.png')
