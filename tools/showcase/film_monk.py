"""Films the Monk using each ability on a beetle in the real game (Art lane, v0.245: his moves go live), facing right and then
left, at true speed (the game stepped by hand at 30 fps), native game pixels enlarged 4x, 255 colours, no dithering, ?film.
Each side: the ability, then a Palm Strike after it (the punch cycle carries on). Forks are picked per clip.
Run from anywhere: python3 tools/showcase/film_monk.py [name ...]   (no names = every clip)  -> docs/media/clips/v0.245-monk-<name>.gif
Env MONK_OUT=<folder> to write elsewhere."""
import asyncio,base64,io,os,sys,json
from playwright.async_api import async_playwright
from PIL import Image
ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT=os.environ.get('MONK_OUT',os.path.join(ROOT,'docs/media/clips'));SCALE=4
# name: (ability, forks {level: side}, gap px from the beetle, frames per side, frame to stand up (Feign) or 0, damage numbers, second beetle behind)
CLIPS={
 'crane-kick':('fkick',{14:'b'},52,48,0,1,0),
 'flying-kick':('fkick',{},52,42,0,0,0),
 'tiger-leap':('fkick',{14:'a'},52,42,0,0,0),
 'feign-death':('mfeign',{},17,84,60,0,0),
 'still-water':('mfeign',{10:'b'},17,84,60,0,0),
 'perfect-split':('mfeign',{10:'a'},17,84,60,0,0),
 'flurry':('flurry',{},17,48,0,1,0),
 'hundred-fists':('flurry',{12:'a'},17,48,0,1,0),
 'whirling-flurry':('flurry',{12:'b'},17,50,0,1,1),
 'dragon-strike':('dragon',{},17,48,0,0,0),
 'leg-sweep':('sweep',{},17,42,0,0,0),
 'mend':('mmend',{},17,42,0,0,0),
 'deflect':('deflect',{},17,42,0,0,0),
}
JS='''([ab,forks,gap,n,up,nums,two])=>{const G=__game,P=G.player;simState.busy=true;const dt=1/30;
  forkPick=Object.assign({},forks);applyForks();inv.equip.offhand='charm'; // any off-hand item shows as his scroll (look 0)
  const ms=G.mobs.filter(o=>!o.dead),m=ms.find(o=>o.type==='beetle')||ms[0],m2=two?ms.find(o=>o!==m):null;
  G.mobs.forEach(o=>{if(o!==m&&o!==m2)o.dead=true});
  [m,m2].forEach(q=>{if(!q)return;q.type=m.type;q.def=m.def;q.hp=q.maxhp=99999;q.atk=99;q.root=99;q.state='chase';q.threat={p:999,pet:0};q.emerge=null});
  const A=curArea();if(A){A.tint=A.tint||'film';AREA_TINT[A.tint]=Object.assign({col:'0,0,0'},AREA_TINT[A.tint],{amb:1})}
  const hx=m.x,hy=m.y;let out=[],boxes=[];
  for(const s of [-1,1]){m.x=hx;m.y=hy;m.stun=0;P.x=m.x-s*gap;P.y=m.y+1;P.dir=s;P.tx=null;P.target=m;m.dir=-s;P.fd=0;P.pose=null;
    if(m2){m2.x=m.x-s*(gap*2);m2.y=m.y;m2.dir=s}
    for(let i=0;i<n;i++){P.hp=Math.round(P.maxhp*0.6);P.tx=null;if(ab!=='mfeign')P.fd=0;
      if(i===4){P.gcd=0;P.cds[ab]=0;P.dir=s;cast(ABI[ab],true)}
      if(i===n-14&&ab!=='mfeign'){P.gcd=0;P.dir=s;m.x=hx;m.y=hy;cast(ABI.palm,true)} // the punch cycle carries on
      if(up&&i===up)P.fd=0.001; // gets up (as moving would)
      if(m.x!==hx&&i>n-20&&ab==='dragon'){m.x=hx;m.y=hy}
      time+=dt;update(dt);P.dir=s;if(!nums)floats.length=0;render();out.push(document.querySelector('canvas').toDataURL());boxes.push([(P.x-camX)*S,(P.y-camY)*S,(hx-camX)*S,S])}}
  return {shots:out,boxes:boxes}}'''
async def film(pg,name,ab,forks,gap,n,up,nums,two):
  r=await pg.evaluate(JS,[ab,{str(k):v for k,v in forks.items()},gap,n,up,nums,two])
  W=120 if gap>30 else 104 if two else 64;H=46 if nums else 36;frames=[]
  for i,(s,(px,py,mx,S)) in enumerate(zip(r['shots'],r['boxes'])):
    im=Image.open(io.BytesIO(base64.b64decode(s.split(',')[1]))).convert('RGB')
    side=-1 if i<len(r['shots'])//2 else 1   # first half: he stands right of the beetle, then left
    cx=mx/S-side*gap/2 if gap>30 else px/S if two else (px+mx)/2/S   # leaps: between the start and the beetle; two beetles: him in the middle
    x0=round(cx-W/2)*S;y0=round(py/S-H+8)*S
    frames.append(im.crop((x0,y0,x0+W*S,y0+H*S)).resize((W,H),Image.NEAREST))
  big=[f.resize((W*SCALE,H*SCALE),Image.NEAREST) for f in frames]
  pal=[b.quantize(colors=255,method=Image.Quantize.MEDIANCUT,dither=Image.Dither.NONE) for b in big]
  out=f'{OUT}/v0.245-monk-{name}.gif'
  pal[0].save(out,save_all=True,append_images=pal[1:],duration=[(40 if i%3==2 else 30) for i in range(len(pal))],loop=0,disposal=1)  # 30 fps: 30,30,40 ms
  os.makedirs('/tmp/monkfilm',exist_ok=True)
  strip=Image.new('RGB',(W*len(frames),H));[strip.paste(f,(i*W,0)) for i,f in enumerate(frames)]
  strip.save(f'/tmp/monkfilm/{name}_strip.png')
  return len(frames)
async def main():
  names=sys.argv[1:] or list(CLIPS)
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome')
    pg=await b.new_page(viewport={'width':720,'height':844},device_scale_factor=1)
    errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    for name in names:
      await pg.goto('file://'+ROOT+'/index.html?debug&film');await pg.evaluate("c=>{localStorage['ashfen-class']=JSON.stringify(c)}",'monk')
      await pg.goto('file://'+ROOT+'/index.html?debug&film&level=14&area=crossroads');await pg.wait_for_timeout(1500)
      try: await pg.click('text=Play',timeout=1500)
      except Exception: pass
      await pg.wait_for_timeout(800)
      print(name,await film(pg,name,*CLIPS[name]),'frames',errs)
    await b.close()
asyncio.run(main())
