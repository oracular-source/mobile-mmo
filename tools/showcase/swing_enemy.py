"""Films the DRAFT main swing (tools/player_dirs_swing.py) in the real game against an enemy standing in each of the 8
directions, at the distance that enemy really stops at (Art 1, P8; owner, Dec 14 21:12: "examples of the swings on an enemy
in relevant positions"). Real Strike, real timing, real hit mark and damage numbers; only the swing pictures are swapped in.
Run: python3 tools/player_dirs_swing.py --json && python3 tools/showcase/swing_enemy.py <mob> <version tag> [x y] [over]"""
import base64, io, json, os, sys
from PIL import Image
from playwright.sync_api import sync_playwright
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); MOB, TAG = sys.argv[1], sys.argv[2]
X, Y = (sys.argv[3], sys.argv[4]) if len(sys.argv) > 5 else ('372', '330')
W, H, S, N = 84, 72, 5, 44
JS = """([F,mob,X,Y,W,H,N,OVER])=>{const G=__game,P=G.player;simState.busy=true;const out={};
 const D={nw:[-1,-1],n:[0,-1],ne:[1,-1],w:[-1,0],e:[1,0],sw:[-1,1],s:[0,1],se:[1,1]},I={};
 for(const v in F){I[v]={seq:F[v].seq};for(const k in F[v]){if(k==='seq')continue;const im=mk(F[v][k].rows,F[v][k].pal);im.f=im.c;I[v][k]={im:im,ax:19,by:6,bl:mk(F[v][k].blade,F[v][k].pal)}}}
 let last=null;const blade={folk:1,x:0,y:0},oF=drawFolk,oS=shadow;drawFolk=e=>e===blade?lx.drawImage(last.bl.c,Math.round(P.x)-19,Math.round(P.y+1)-36+6):oF(e);
 shadow=(x,y,r)=>{if(!(x===blade.x&&y===blade.y))oS(x,y,r)};
 // OVER: on the strike, an enemy standing in front of him doesn't hide the sword: the sword alone is drawn again over it
 const rend=()=>{const A=curArea(),k=beat();last=k&&I[cur][k];const on=OVER&&k&&k!=='wind'&&blade.y>P.y;if(on)A.folk.push(blade);render();if(on)A.folk.pop()};
 inv.equip={weapon:'gwblade',offhand:'kite'};let cur='s',t0=-9;const old=playerPose;
 const beat=()=>{if(player.pose)t0=player.pose.t0;let e=time-t0+1e-6;for(const[k,d]of I[cur].seq){if(e<d)return k;e-=d}return null};
 playerPose=img=>{const p=old(img),k=beat();return k?I[cur][k]:player.pose&&p||null};
 const cv=document.getElementById('cv')||document.querySelector('canvas');
 for(const key in I){const v=key.replace(/[AB]$/,'');cur=key;t0=-9;const[dx,dy]=D[v],n=Math.hypot(dx,dy);mobs.length=0;parts.length=0;floats.length=0;
  P.x=+X;P.y=+Y;P.tx=null;P.pose=null;P.cds={};P.gcd=0;P.dead=0;P.lvl=9;const m=G.arenaMob(mob,7,0,0),r=reachOf(m)-0.5;
  m.x=P.x+dx/n*r;m.y=P.y+dy/n*r;m.hx=m.x;m.hy=m.y;m.maxhp=m.hp=9999;m.state='chase';m.threat={p:999,pet:0};m.dir=dx>0?-1:1;P.target=m;P.dir=dx||1;P.p8v=v;P._p8x=P.x;P._p8y=P.y;P._p8vx=P._p8vy=0;
  for(let i=0;i<12;i++){m.atk=99;time+=1/30;update(1/30);P.auto=0;render()}
  blade.x=P.x+0.01;blade.y=m.y+0.5;
  floats.length=0;P.p8v=v;out[key]=[];const o=document.createElement('canvas');o.width=W;o.height=H;const g=o.getContext('2d');g.imageSmoothingEnabled=false;
  for(let i=0;i<N;i++){m.atk=99;P.hp=P.maxhp||P.hp;if(i===10){P.gcd=0;P.cds={};cast(ABI.strike,true);P.dir=dx||1}
   time+=1/30;update(1/30);P.p8v=v;rend();
   g.drawImage(cv,Math.round((Math.round(P.x)-(W>>1)-camX)*S),Math.round((Math.round(P.y)-8-(H>>1)-camY)*S),W*S,H*S,0,0,W,H);out[key].push(o.toDataURL())}
  out[key+'_d']=[Math.round(m.x-P.x),Math.round(m.y-P.y),m.maxhp-m.hp]}
 playerPose=old;drawFolk=oF;shadow=oS;return out}"""
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome'); pg = b.new_page(viewport={'width': 390, 'height': 844}); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    u = 'file://' + R + '/index.html?debug&film'; pg.goto(u); pg.evaluate("localStorage['ashfen-class']=JSON.stringify('warrior')")
    pg.goto(u + '&level=9&area=crossroads'); pg.wait_for_timeout(1200)
    try: pg.click('text=Play', timeout=1500)
    except Exception: pass
    pg.wait_for_timeout(800); pg.evaluate("()=>__game.enterZone('town')"); pg.wait_for_timeout(5000)
    r = pg.evaluate(JS, [json.load(open('/tmp/swing.json')), MOB, X, Y, W, H, N, 'over' in sys.argv]); b.close()
print({k: v for k, v in r.items() if k.endswith('_d')}, errs)
im = {v: [Image.open(io.BytesIO(base64.b64decode(f.split(',')[1]))).convert('RGB') for f in r[v]] for v in r if not v.endswith('_d')}
OUT = os.path.join(R, 'docs/media/clips')
GR = (('ns', ['nA', 'nB', 'sA', 'sB']),) if 'nA' in im else (('front', ['w', 'sw', 's', 'se']), ('back', ['nw', 'n', 'ne', 'e']))
for half, grid in GR:
    fr = []
    for i in range(N):
        c = Image.new('RGB', (W * 2 + 1, H * 2 + 1), (11, 10, 15))
        for j, v in enumerate(grid): c.paste(im[v][i], ((j % 2) * (W + 1), (j // 2) * (H + 1)))
        fr.append(c.resize((c.width * S, c.height * S), Image.NEAREST))
    for nm, ms in (('', 33), ('-slow', 110)):
        fr[0].save(os.path.join(OUT, '%s-swing-%s-%s%s.gif' % (TAG, MOB, half, nm)), save_all=True, append_images=fr[1:], duration=ms, loop=0)
sh = Image.new('RGB', (W * len(im), H * 5))
for i, v in enumerate(im):
    for j, f in enumerate((13, 16, 17, 19, 21)): sh.paste(im[v][f], (i * W, j * H))
sh.resize((sh.width * 3, sh.height * 3), Image.NEAREST).save('/tmp/swing_sheet.png')
