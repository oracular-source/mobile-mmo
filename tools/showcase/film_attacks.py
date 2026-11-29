"""Films every enemy's regular (plain) attack from the real game, facing right and facing left (Art lane, Nov 28).
Run from the repo root: python3 tools/showcase/film_attacks.py [type ...]   (no types = every mob type)
Each mob walks up to you from 40 px away (its real approach and stopping distance) in an open spot of the crossroads with its specials switched off (no casts, heals, tolls,
charges), swings three times at you from the left, then three times from the right. The game loop is stepped by hand at
30 fps, so the clip plays at true speed. Frames are read back at native game pixels and enlarged by whole numbers.
Out (ATK_OUT, default /tmp/atk): <type>.gif (looping clip) and /tmp/atk/<type>_strip.png (every frame side by side, for checking)."""
import asyncio,base64,io,os,sys
from playwright.async_api import async_playwright
from PIL import Image
ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT=os.environ.get('ATK_OUT','/tmp/atk');SCALE=4;FPS=30
# Specials off so only the plain attack plays (flags read in js/update.js).
OFF="wake:0,heal:0,grasp:0,toll:0,cast:0,chant:0,brand:0,burn:0,blink:0,flee:0,charge:0,adds:0,callAt:0,boss:0"
JS='''([type,swings])=>{const G=__game,P=G.player;simState.busy=true;const dt=1/30;
  const m=G.mobs.find(o=>!o.dead);G.mobs.forEach(o=>{if(o!==m)o.dead=true});
  m.type=type;m.def=Object.assign({},TYPES[type],{%s});m.hp=m.maxhp=99999;m.casting=null;m.emerge=null;
  const im=IMG[m.def.img],gap=Math.max(9,Math.min(11,Math.round(im.w/2)));
  const T=MOB_POSES[m.def.img].t,ready=T[0]+0.12;let side=-1,done=0,out=[],boxes=[];
  const place=s=>{m.x=m.hx=P.x+s*40;m.y=m.hy=P.y;m.state='chase';m.threat={p:999,pet:0};m.atk=ready;m.swT=0;m.root=0;m.near=0;P.dir=s};
  const A=curArea();if(A){A.tint=A.tint||'film';AREA_TINT[A.tint]=Object.assign({col:'0,0,0'},AREA_TINT[A.tint],{amb:0.9})}
  place(-1);
  for(let i=0;i<600&&done<swings*2;i++){P.hp=P.maxhp;P.tx=null;
    const was=m.swT>0;time+=dt;update(dt);
    if(was&&!(m.swT>0)){done++;if(done===swings){side=1;place(1)}else m.atk=Math.min(m.atk,ready)}
    floats.length=0;render();
    const sx=(m.x-camX)*S,sy=(m.y-camY)*S,px=(P.x-camX)*S;out.push(document.querySelector('canvas').toDataURL());boxes.push([sx,sy,px,S])}
  return {shots:out,boxes:boxes,w:im.w,h:im.h}}'''%OFF
async def film(pg,t):
  r=await pg.evaluate(JS,[t,3])
  S=r['boxes'][0][3];W=2*(40+r['w']//2+4);H=max(40,r['h']+16)
  frames=[]
  for s,(sx,sy,px,_) in zip(r['shots'],r['boxes']):
    im=Image.open(io.BytesIO(base64.b64decode(s.split(',')[1]))).convert('RGB')
    cx=px/S;x0=round(cx-W/2)*S;y0=round(sy/S-H+6)*S
    c=im.crop((x0,y0,x0+W*S,y0+H*S)).resize((W,H),Image.NEAREST)   # back to one pixel per game pixel
    frames.append(c)
  big=[f.resize((W*SCALE,H*SCALE),Image.NEAREST) for f in frames]
  pal=[b.quantize(colors=255,method=Image.Quantize.MEDIANCUT,dither=Image.Dither.NONE) for b in big]
  pal[0].save(f'{OUT}/{t}.gif',save_all=True,append_images=pal[1:],duration=round(1000/FPS),loop=0,disposal=1)
  strip=Image.new('RGB',(W*len(frames),H));[strip.paste(f,(i*W,0)) for i,f in enumerate(frames)]
  strip.save(f'{OUT}/{t}_strip.png');return len(frames)
async def main(types):
  os.makedirs(OUT,exist_ok=True)
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome')
    pg=await b.new_page(viewport={'width':390,'height':844},device_scale_factor=1)
    errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    await pg.goto('file://'+ROOT+'/index.html?debug&film&level=9&area=crossroads');await pg.wait_for_timeout(1500)
    try: await pg.click('text=Play',timeout=1500)
    except Exception: pass
    await pg.wait_for_timeout(1500)
    if not types: types=await pg.evaluate("()=>Object.keys(TYPES).filter(k=>MOB_POSES[TYPES[k].img])")
    for t in types:
      await pg.reload();await pg.wait_for_timeout(1200)
      try: await pg.click('text=Play',timeout=1500)
      except Exception: pass
      await pg.wait_for_timeout(800)
      print(t,await film(pg,t),'frames',errs[-1:] if errs else '')
    await b.close()
asyncio.run(main(sys.argv[1:]))
