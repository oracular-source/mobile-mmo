"""Films a player class hitting a beetle with one ability, three times from each side, at true speed (or slowed), native
game pixels enlarged 4x, 255 colours, no dithering (Art lane, Nov 28: the Rogue double stab and the Cleric swat draft).
Run from anywhere: python3 tools/showcase/film_stabs.py '[["name","class","ability",weapon look (0 = none),"offhand id","url flags",slow]]'
e.g. '[["cleric-swat","cleric","smite",2,"","&swat",1]]' -> /tmp/handoff/stabs/name.gif
Env: STAB_EVERY=<frames between presses> (default 14; the Rogue's double stab lasts 21 frames, so use 30), STAB_N=<frames
per side>, STAB_NUMS=1 keeps the damage numbers (crop grows taller to fit them), STAB_GAP=<px between you and the beetle> (default
17; ranged throws use ~50), STAB_W / STAB_H=<crop size in game pixels> (default 64 x 36),
STAB_CLEARFX=1 clears leftover effects before each press (a snare lasts longer than the clip's gap between throws, so the old wrap would still show), STAB_TIERS=0,1,2 forces each press's hit size in turn (normal, big, biggest) so a clip shows the impact growing."""
import asyncio,base64,io,os,sys,json
from playwright.async_api import async_playwright
from PIL import Image
ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))));OUT='/tmp/handoff/stabs';SCALE=4;FPS=30
JS='''([ab,wl,off,n,gap,slow,every,nums,tiers,clearfx])=>{let k=0;const G=__game,P=G.player;simState.busy=true;const dt=1/30/slow;
  const cw=CLASS_WEAPON[CLS];if(wl)inv.equip.weapon=Object.keys(ITEMS).find(k=>ITEMS[k].wt===cw[0]&&ITEMS[k].look===wl);else delete inv.equip.weapon;
  if(off)inv.equip.offhand=off;else delete inv.equip.offhand;
  const m=G.mobs.find(o=>!o.dead&&o.type==='beetle')||G.mobs.find(o=>!o.dead);G.mobs.forEach(o=>{if(o!==m)o.dead=true});
  m.hp=m.maxhp=99999;m.atk=99;m.root=99;m.state='chase';m.threat={p:999,pet:0};
  const A=curArea();if(A){A.tint=A.tint||'film';AREA_TINT[A.tint]=Object.assign({col:'0,0,0'},AREA_TINT[A.tint],{amb:1})}
  let out=[],boxes=[];
  for(const s of [-1,1]){P.x=m.x-s*gap;P.y=m.y+1;P.dir=s;P.tx=null;P.target=m;m.dir=-s;
    for(let i=0;i<n;i++){P.hp=P.maxhp;P.tx=null;if(i%(every*slow)===4*slow){P.gcd=0;P.cds[ab]=0;P.mp=999;P.dir=s;if(tiers.length)impForce={tier:tiers[k++%tiers.length]};if(clearfx)fxo.length=0;cast(ABI[ab],true);impForce=null}
      time+=dt;update(dt);P.dir=s;if(!nums)floats.length=0;render();out.push(document.querySelector('canvas').toDataURL());boxes.push([(P.x-camX)*S,(P.y-camY)*S,(m.x-camX)*S,S])}}
  return {shots:out,boxes:boxes}}'''
EVERY=int(os.environ.get('STAB_EVERY',14));NUMS=os.environ.get('STAB_NUMS')=='1';N=int(os.environ.get('STAB_N',46));GAP=int(os.environ.get('STAB_GAP',17))
TIERS=[int(x) for x in os.environ.get('STAB_TIERS','').split(',') if x!='']
async def film(pg,name,ab,wl,off,slow=1,n=N,gap=GAP):
  r=await pg.evaluate(JS,[ab,wl,off,n*slow,gap,slow,EVERY,NUMS,TIERS,os.environ.get('STAB_CLEARFX')=='1'])
  W=int(os.environ.get('STAB_W',64));H=int(os.environ.get('STAB_H',46 if NUMS else 36));frames=[]
  for s,(px,py,mx,S) in zip(r['shots'],r['boxes']):
    im=Image.open(io.BytesIO(base64.b64decode(s.split(',')[1]))).convert('RGB')
    cx=(px+mx)/2/S;x0=round(cx-W/2)*S;y0=round(py/S-H+8)*S
    frames.append(im.crop((x0,y0,x0+W*S,y0+H*S)).resize((W,H),Image.NEAREST))
  big=[f.resize((W*SCALE,H*SCALE),Image.NEAREST) for f in frames]
  pal=[b.quantize(colors=255,method=Image.Quantize.MEDIANCUT,dither=Image.Dither.NONE) for b in big]
  pal[0].save(f'{OUT}/{name}.gif',save_all=True,append_images=pal[1:],duration=[(40 if i%3==2 else 30) for i in range(len(pal))],loop=0,disposal=1)
  strip=Image.new('RGB',(W*len(frames),H));[strip.paste(f,(i*W,0)) for i,f in enumerate(frames)]
  strip.resize((strip.width*3,H*3),Image.NEAREST).save(f'{OUT}/{name}_strip.png')
  return len(frames)
JOBS=json.loads(sys.argv[1])
async def main():
  os.makedirs(OUT,exist_ok=True)
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome')
    pg=await b.new_page(viewport={'width':390,'height':844},device_scale_factor=1)
    errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    for name,cls,ab,wl,off,flags,slow in JOBS:
      await pg.goto('file://'+ROOT+'/index.html?debug&film');await pg.evaluate("c=>{localStorage['ashfen-class']=JSON.stringify(c)}",cls)
      await pg.goto('file://'+ROOT+'/index.html?debug&film&level=9&area=crossroads'+flags);await pg.wait_for_timeout(1500)
      try: await pg.click('text=Play',timeout=1500)
      except Exception: pass
      await pg.wait_for_timeout(800)
      print(name,await film(pg,name,ab,wl,off,slow),'frames',errs)
    await b.close()
asyncio.run(main())
