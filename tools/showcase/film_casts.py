"""Films a caster's spell before and after a cast-look change, side by side (Art, owner Nov 29; v0.243: the cast hold live).
Run from the repo root: python3 tools/showcase/film_casts.py <class>[-bare] <spell id> [<spell id> ...]   e.g.  wizard frost fireball, wizard-bare frost
Each spell is cast once at a wolf standing 44 px to the right in an open spot of the crossroads (bright light, the wolf held
still, you can't be hurt), with a short pause before and after. The page loads once from CAST_BEFORE (a copy of the game
before the change, e.g. git archive main into /tmp; left) and once from this repo (right), both with ?film; the game loop is stepped by hand at 30 fps so it plays at true speed. Frames are cropped at native game
pixels, put side by side (today left, draft right, a 2 px divider) and enlarged x4 by whole pixels with no smoothing.
A spell id with @seconds (e.g. plague@2.5) films it as if it had that cast time (a look demo only).
Spell id 'stand' films a few seconds standing still (the off hand). Out (CAST_OUT, default /tmp/castfilm): <class>.gif and
<class>_strip.png (every frame, for checking)."""
import asyncio,base64,io,os,sys
from playwright.async_api import async_playwright
from PIL import Image
ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT=os.environ.get('CAST_OUT','/tmp/castfilm');BEFORE=os.environ.get('CAST_BEFORE','/tmp/castbefore');SCALE=4;FPS=30;W,H=80,50;GAP=int(os.environ.get('CAST_GAP',44))  # CAST_GAP: closer for area spells (Frost Nova reaches 34 px)
# The class's common starter-look weapon in hand (the draft only changes casters holding a weapon).
WPN={'wizard':'oakstaff','necro':'oakstaff','druid':'gcrook','magician':'tinscep','enchanter':'tinscep','shaman':'fspear','cleric':'imace'}
JS='''([ids,gap,wpn])=>{delete inv.equip.offhand;if(wpn)inv.equip.weapon=wpn;else delete inv.equip.weapon;const G=__game,P=G.player;simState.busy=true;settings.autoCast=false;const dt=1/30;
  const A=curArea();if(A){A.tint=A.tint||'film';AREA_TINT[A.tint]=Object.assign({col:'0,0,0'},AREA_TINT[A.tint],{amb:0.95})}
  const m=G.mobs.find(o=>!o.dead);G.mobs.forEach(o=>{if(o!==m)o.dead=true});
  m.type='wolf';m.def=Object.assign({},TYPES.wolf);m.hp=m.maxhp=99999;m.casting=null;m.emerge=null;
  const mx=P.x+gap,my=P.y;P.dir=1;P.target=m;floats.length=0;
  const out=[],boxes=[];
  const step=()=>{P.hp=P.maxhp;P.mp=P.maxmp||999;P.tx=null;m.x=m.hx=mx;m.y=m.hy=my;m.state='idle';m.threat={p:0,pet:0};m.atk=9;m.dir=-1;m.root=0;
    time+=dt;update(dt);P.dir=1;render();
    out.push(document.querySelector('canvas').toDataURL());boxes.push([(P.x-camX),(P.y-camY)])};
  for(let i=0;i<10;i++)step();
  ids.forEach(id=>{if(id==='stand'){for(let i=0;i<60;i++)step();return}const [aid,ct]=id.split('@'),a=ct?Object.assign({},ABI[aid],{cast:+ct}):ABI[aid];P.cds={};P.gcd=0;P.cast=null;P.queued=null;P.pose=null;cast(a,true);
    const n=Math.round(((a.cast||0)+1.0)/dt);for(let i=0;i<n;i++)step();
    for(let i=0;i<6;i++)step()});
  return {shots:out,boxes:boxes,S:S}}'''
async def run(cls,ids,root):
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome')
    pg=await b.new_page(viewport={'width':390,'height':844},device_scale_factor=1)
    errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    url='file://'+root+'/index.html?debug&film&level=9&area=crossroads'
    await pg.goto(url);await pg.evaluate("c=>{localStorage.setItem('ashfen-class',JSON.stringify(c))}",cls);await pg.goto(url);await pg.wait_for_timeout(1200)
    try: await pg.click('text=Play',timeout=1500)
    except Exception: pass
    await pg.wait_for_timeout(1000)
    r=await pg.evaluate(JS,[ids,36 if cls=='magician' else GAP,None if BARE else WPN[cls]])
    await b.close()
    if errs:print('page errors',root,errs[:3])
    frames=[]
    for s,(px,py) in zip(r['shots'],r['boxes']):
      im=Image.open(io.BytesIO(base64.b64decode(s.split(',')[1]))).convert('RGB')
      S=r['S'];x0=round(px-18)*S;y0=round(py-H+8)*S
      frames.append(im.crop((x0,y0,x0+W*S,y0+H*S)).resize((W,H),Image.NEAREST))
    return frames
async def main(cls,ids):
  os.makedirs(OUT,exist_ok=True)
  A=await run(cls,ids,BEFORE);B=await run(cls,ids,ROOT);n=min(len(A),len(B))
  joined=[]
  for a,b in zip(A[:n],B[:n]):
    c=Image.new('RGB',(2*W+2,H),(20,18,26));c.paste(a,(0,0));c.paste(b,(W+2,0));joined.append(c)
  big=[f.resize((f.width*SCALE,f.height*SCALE),Image.NEAREST) for f in joined]
  pal=[f.quantize(colors=255,method=Image.Quantize.MEDIANCUT,dither=Image.Dither.NONE) for f in big]
  pal[0].save(f'{OUT}/{NAME}.gif',save_all=True,append_images=pal[1:],duration=round(1000/FPS),loop=0,disposal=1)
  strip=Image.new('RGB',(W*n,H*2+2));[ (strip.paste(a,(i*W,0)),strip.paste(b,(i*W,H+2))) for i,(a,b) in enumerate(zip(A[:n],B[:n]))]
  strip.save(f'{OUT}/{NAME}_strip.png');print(cls,ids,n,'frames')
BARE=sys.argv[1].endswith('-bare')   # e.g. wizard-bare: no weapon in hand (the open-hand cast); the clip is named <class>-bare
NAME=sys.argv[1];CLS=NAME.replace('-bare','')
asyncio.run(main(CLS,sys.argv[2:]))
