"""Before/after clips of the enemy attack timing pass (Art lane, Nov 29): left = old timing (?eatkt=0), right = new.
Run from the repo root: python3 tools/showcase/film_eatk.py <type> [type ...]
Same set-up as film_attacks.py (open crossroads, specials off, the real approach and swing, 30 fps stepped by hand so
it plays at true speed), but only from the left, with your hurt numbers left on so you can see them pop on the strike
frame. Both sides use the same seed and the same countdown, so the hits land on the same frame in both halves.
Out (EATK_OUT, default docs/media/clips): vEATK-eatk-<name>.gif, enlarged by whole numbers, full colour, no dithering."""
import asyncio,base64,io,os,sys
from playwright.async_api import async_playwright
from PIL import Image
ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT=os.environ.get('EATK_OUT',os.path.join(ROOT,'docs/media/clips'));FPS=30
OFF="wake:0,heal:0,grasp:0,toll:0,cast:0,chant:0,brand:0,burn:0,blink:0,flee:0,charge:0,adds:0,callAt:0,boss:0"
JS='''([type,swings])=>{const G=__game,P=G.player;simState.busy=true;seedRng(7);const dt=1/30;
  const m=G.mobs.find(o=>!o.dead);G.mobs.forEach(o=>{if(o!==m)o.dead=true});
  m.type=type;m.def=Object.assign({},TYPES[type],{%s});m.hp=m.maxhp=99999;m.casting=null;m.emerge=null;m.lv=P.lvl;
  const im=IMG[m.def.img],img=m.def.img;
  const ready=Math.max(MOB_POSES[img].t[0],(EATK_T[img]||[0])[0])+0.15;let done=0,out=[],boxes=[],tail=0;
  m.x=m.hx=P.x-40;m.y=m.hy=P.y;m.state='chase';m.threat={p:999,pet:0};m.atk=ready;m.swT=0;m.root=0;m.near=0;P.dir=-1;
  const A=curArea();if(A){A.tint=A.tint||'film';AREA_TINT[A.tint]=Object.assign({col:'0,0,0'},AREA_TINT[A.tint],{amb:0.9})}
  floats.length=0;
  for(let i=0;i<900&&tail<12;i++){P.hp=P.maxhp;P.tx=null;
    const a0=m.atk;time+=dt;update(dt);
    if(m.atk>a0+0.5){done++;m.atk=ready+0.4} // a hit just landed: the next one comes on a fixed beat, the same in both halves
    if(done>=swings&&!(m.swT>0)){tail++;m.atk=9}
    render();
    const sx=(m.x-camX)*S,sy=(m.y-camY)*S,px=(P.x-camX)*S;out.push(document.querySelector('canvas').toDataURL());boxes.push([sx,sy,px,S])}
  return {shots:out,boxes:boxes,w:im.w,h:im.h}}'''%OFF
async def shoot(b,t,q):
  pg=await b.new_page(viewport={'width':390,'height':844},device_scale_factor=1)
  errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
  await pg.goto('file://'+ROOT+'/index.html?debug&film&level=9&area=crossroads'+q);await pg.wait_for_timeout(1500)
  try: await pg.click('text=Play',timeout=1500)
  except Exception: pass
  await pg.wait_for_timeout(1500)
  r=await pg.evaluate(JS,[t,3]);await pg.close()
  if errs: print('  errors:',errs[-1])
  S=r['boxes'][0][3];W=40+r['w']//2+r['w']//2+14;H=max(44,r['h']+24)
  frames=[]
  for s,(sx,sy,px,_) in zip(r['shots'],r['boxes']):
    im=Image.open(io.BytesIO(base64.b64decode(s.split(',')[1]))).convert('RGB')
    cx=px/S-20;x0=round(cx-W/2)*S;y0=round(sy/S-H+6)*S
    frames.append(im.crop((x0,y0,x0+W*S,y0+H*S)).resize((W,H),Image.NEAREST))
  return frames
async def main(types):
  os.makedirs(OUT,exist_ok=True)
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome')
    for t in types:
      old=await shoot(b,t,'&eatkt=0');new=await shoot(b,t,'')
      n=min(len(old),len(new));W,H=old[0].size;scale=max(2,min(5,600//(2*W+2)))
      out=[]
      for a,c in zip(old[:n],new[:n]):
        f=Image.new('RGB',(2*W+2,H),(11,10,15));f.paste(a,(0,0));f.paste(c,(W+2,0))
        out.append(f.resize(((2*W+2)*scale,H*scale),Image.NEAREST).quantize(colors=255,method=Image.Quantize.MEDIANCUT,dither=Image.Dither.NONE))
      fn=f'{OUT}/vEATK-eatk-{t}.gif'
      out[0].save(fn,save_all=True,append_images=out[1:],duration=round(1000/FPS),loop=0,disposal=1)
      print(t,n,'frames',f'x{scale}',fn)
    await b.close()
asyncio.run(main(sys.argv[1:]))
