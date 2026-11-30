"""Films every enemy's death from the real game, facing right and then facing left (Art lane, Nov 28).
Run from the repo root: python3 tools/showcase/film_deaths.py [--out DIR] [type ...]   (no types = every mob type)
The mob stands next to you in an open spot of the crossroads (with ?film, so no name over its head), still for a moment,
then dies through the game's own kill path (killMob, no loot), so the real death plays: its family's frames, the bone
pile, or the sink. The game loop is stepped by hand at 30 fps, so the clip plays at true speed. Then the same from the
other side (the mob facing left). Frames are read back at native game pixels and enlarged x4 by nearest pixel, 255
colours, no dithering.
Out: DIR/<type>.gif (looping clip), DIR/<type>_strip.png (every frame of the right-facing death side by side) and
DIR/<type>_sheet.png (the dying frames only, both facings, as a grid x3, for checking)."""
import asyncio,base64,io,os,sys
from playwright.async_api import async_playwright
from PIL import Image
ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SCALE=4;FPS=30
JS='''([type])=>{const G=__game,P=G.player;simState.busy=true;const dt=1/30;
  const m=G.mobs.find(o=>!o.dead);G.mobs.forEach(o=>{if(o!==m)o.dead=true});
  const A=curArea();if(A){A.tint=A.tint||'film';AREA_TINT[A.tint]=Object.assign({col:'0,0,0'},AREA_TINT[A.tint],{amb:0.9})}
  const im=IMG[TYPES[type].img],gap=Math.max(12,Math.round(im.w/2)+8);let out=[],boxes=[];
  const step=n=>{for(let i=0;i<n;i++){P.hp=P.maxhp;P.tx=null;time+=dt;update(dt);floats.length=0;render();
    out.push(document.querySelector('canvas').toDataURL());boxes.push([(m.x-camX)*S,(m.y-camY)*S,(P.x-camX)*S,S])}};
  [-1,1].forEach(s=>{
    if(mobs.indexOf(m)<0)mobs.push(m);
    m.type=type;m.def=Object.assign({},TYPES[type],{boss:0,end:TYPES[type].end});m.dead=false;m.hp=m.maxhp=99999;m.casting=null;m.emerge=null;
    m.noLoot=1;m.sp=m.sp||{};m.sp.noRespawn=1;m.x=m.hx=P.x+s*gap;m.y=m.hy=P.y;m.state='idle';m.threat={p:0,pet:0};m.atk=9;m.swT=0;m.near=0;
    m.dir=-s;P.dir=s;m.root=99;
    step(10);
    const life=()=>fxo.filter(f=>f.k==='flip'||f.k==='bones'||f.k==='fall'||f.k==='hands').reduce((a,f)=>Math.max(a,f.life-f.t),0);
    killMob(m);let n=0;while(n<300&&life()>0){step(1);n++}step(8)});
  return {shots:out,boxes:boxes,w:im.w,h:im.h,gap:gap}}'''
async def film(pg,t,OUT):
  r=await pg.evaluate(JS,[t])
  S=r['boxes'][0][3];W=max(48,r['w']+28)+12;H=max(36,r['h']+16)
  half=len(r['shots'])//2;frames=[]
  for s,(sx,sy,px,_) in zip(r['shots'],r['boxes']):
    im=Image.open(io.BytesIO(base64.b64decode(s.split(',')[1]))).convert('RGB')
    x0=round(sx/S-W/2)*S;y0=round(sy/S-H+8)*S
    frames.append(im.crop((x0,y0,x0+W*S,y0+H*S)).resize((W,H),Image.NEAREST))   # back to one pixel per game pixel
  big=[f.resize((W*SCALE,H*SCALE),Image.NEAREST) for f in frames]
  pal=[b.quantize(colors=255,method=Image.Quantize.MEDIANCUT,dither=Image.Dither.NONE) for b in big]
  pal[0].save(f'{OUT}/{t}.gif',save_all=True,append_images=pal[1:],duration=round(1000/FPS),loop=0,disposal=1)
  fr=frames[:half];strip=Image.new('RGB',(W*len(fr),H));[strip.paste(f,(i*W,0)) for i,f in enumerate(fr)]
  strip.save(f'{OUT}/{t}_strip.png')
  # A contact sheet for checking: only the frames from the moment it dies, cropped around the mob, both facings.
  cw=min(W,r['w']+14);x0=(W-cw)//2;sel=[f for k,f in enumerate(frames) if k%half>=9];cols=10;rows=(len(sel)+cols-1)//cols
  g=Image.new('RGB',(cols*(cw+1),rows*(H+1)),(255,0,255))
  for j,f in enumerate(sel):g.paste(f.crop((x0,0,x0+cw,H)),((j%cols)*(cw+1),(j//cols)*(H+1)))
  g.resize((g.width*3,g.height*3),Image.NEAREST).save(f'{OUT}/{t}_sheet.png');return len(frames)
async def main(args):
  OUT='/tmp/deaths'
  if args[:1]==['--out']:OUT=args[1];args=args[2:]
  os.makedirs(OUT,exist_ok=True)
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome')
    pg=await b.new_page(viewport={'width':390,'height':844},device_scale_factor=1)
    errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    url='file://'+ROOT+'/index.html?debug&film&level=9&area=crossroads'
    await pg.goto(url);await pg.wait_for_timeout(1500)
    types=args or await pg.evaluate("()=>Object.keys(TYPES)")
    for t in types:
      await pg.goto(url);await pg.wait_for_timeout(1200)
      try: await pg.click('text=Play',timeout=1500)
      except Exception: pass
      await pg.wait_for_timeout(800)
      print(t,await film(pg,t,OUT),'frames',errs[-1:] if errs else '')
    await b.close()
asyncio.run(main(sys.argv[1:]))
