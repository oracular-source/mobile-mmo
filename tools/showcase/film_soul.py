"""Films the death soul from the real game (Art lane, owner picked take B "echo of you", Nov 29).
Run from the repo root: python3 tools/showcase/film_soul.py [mine] [faint]   (none = both)
  mine   you die at the crossroads, your soul rises where you fell, you walk back in and touch it: it rushes into you
  faint  what another player sees: their soul faint (drawn at 50%, was 40% in the draft, slower, no ground light), then their pickup, faintly.
         Filmed in one game by feeding the soul messages to the game's own handler (net.js soulIn) for a stand-in second
         player; the picture is exactly what the second phone draws.
The game loop is paused (simState.busy) and stepped by hand at 30 fps, so the clip plays at true speed. ?film hides names
over heads. Frames are read back at native game pixels and enlarged x5 by nearest pixel, 255 colours, no dithering.
Out: docs/media/clips/vSOUL-soul-<mine|faint>.gif"""
import asyncio,base64,io,os,sys
from playwright.async_api import async_playwright
from PIL import Image
ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SCALE=5;FPS=30;W=112;H=50
PRE='''const G=__game,P=G.player;simState.busy=true;const dt=1/30,out=[],cams=[];
  G.mobs.forEach(o=>o.dead=true);G.mobs.length=0;P.tx=null;P.dir=1;floats.length=0;
  const shot=()=>{time+=dt;update(dt);floats.length=0;render();out.push(document.querySelector('canvas').toDataURL());cams.push([camX,camY,S])};
  const sx=Math.round(P.x),sy=Math.round(P.y);'''
SCENES={
# You: stand a moment, fall (a stand-in killer, so nothing else is on screen), your soul rises and hangs there; then you
# are back on your feet a few steps east and walk into it. The death screen tint is the game's own.
'mine':PRE+'''for(let i=0;i<14;i++)shot();
  player.xp=Math.round(need(player.lvl)/2);playerDie({def:{name:'a rat'}});
  for(let i=0;i<75;i++)shot();
  P.dead=0;P.hp=maxHP(P.lvl);P.x=sx+62;P.y=sy+3;P.dir=-1;P.tx=sx;P.ty=sy;
  let n=0;while(n<200&&(soul.list.length||soul.fx.length)){shot();n++}for(let i=0;i<14;i++)shot();
  return {shots:out,cams:cams,cx:sx+26,cy:sy}''',
# Another player (a stand-in warrior, id g1) beside you: they fall, their soul rises faintly; they come back and take it.
'faint':PRE+'''net.state='on';const p={id:'g1',net:1,name:'Ash',cls:'warrior',x:sx+30,y:sy,tx:sx+30,ty:sy,dir:-1,walk:0,z:zoneId,hp:100,mhp:100,lv:9,heardT:nowS(),pets:[]};
  peers.set('g1',p);P.x=sx-26;P.y=sy+2;P.dir=1;const ox=p.x,oy=p.y;
  const pshot=()=>{p.heardT=nowS();p.quiet=false;if(p.moving){const dx=p.tx-p.x,dy=p.ty-p.y,d=Math.hypot(dx,dy),v=45*dt;if(d<=v){p.x=p.tx;p.y=p.ty;p.moving=false}else{p.x+=dx/d*v;p.y+=dy/d*v;p.walk+=dt}}shot()};
  for(let i=0;i<14;i++)pshot();
  p.dead=true;soulIn(p,{t:'soul',z:zoneId,x:ox,y:oy,b:1});
  for(let i=0;i<90;i++)pshot();
  p.dead=false;p.x=ox+50;p.y=oy+3;p.dir=-1;p.tx=ox;p.ty=oy;p.moving=true;
  let n=0;while(n<200&&Math.hypot(p.x-ox,p.y-oy)>SOUL_TOUCH){pshot();n++}
  soulIn(p,{t:'soul',z:''+'',pk:1});
  n=0;while(n<200&&soul.fx.length){pshot();n++}for(let i=0;i<14;i++)pshot();
  return {shots:out,cams:cams,cx:sx+18,cy:sy}''',
}
async def film(pg,scene):
  r=await pg.evaluate('()=>{'+SCENES[scene]+'}')
  frames=[]
  for s,(camX,camY,S) in zip(r['shots'],r['cams']):
    im=Image.open(io.BytesIO(base64.b64decode(s.split(',')[1]))).convert('RGB')
    x0=round((r['cx']-W/2-camX)*S);y0=round((r['cy']-H+12-camY)*S)
    frames.append(im.crop((x0,y0,x0+round(W*S),y0+round(H*S))).resize((W,H),Image.NEAREST))   # one pixel per game pixel
  big=[f.resize((W*SCALE,H*SCALE),Image.NEAREST) for f in frames]
  # One shared 255-colour palette for the whole clip (no dithering), so colours never flicker between frames.
  strip=Image.new('RGB',(W*SCALE,H*SCALE*len(big)));[strip.paste(b,(0,i*H*SCALE)) for i,b in enumerate(big)]
  pal=strip.quantize(colors=255,method=Image.Quantize.MEDIANCUT,dither=Image.Dither.NONE)
  q=[b.quantize(palette=pal,dither=Image.Dither.NONE) for b in big]
  out=os.path.join(ROOT,'docs/media/clips','vSOUL-soul-%s.gif'%scene)
  q[0].save(out,save_all=True,append_images=q[1:],duration=round(1000/FPS),loop=0,disposal=1,optimize=False)
  return out,len(frames)
async def main(scenes):
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome')
    for sc in scenes:
      pg=await b.new_page(viewport={'width':390,'height':844},device_scale_factor=1)
      errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
      await pg.goto('file://'+ROOT+'/index.html?debug&film');await pg.evaluate("()=>{localStorage.clear();localStorage['ashfen-class']=JSON.stringify('druid')}")
      await pg.goto('file://'+ROOT+'/index.html?debug&film&level=9&area=crossroads');await pg.wait_for_timeout(1500)
      try: await pg.click('text=Play',timeout=1500)
      except Exception: pass
      await pg.wait_for_timeout(1200)
      print(sc,*(await film(pg,sc)),'frames','errors',errs);await pg.close()
    await b.close()
asyncio.run(main([a for a in sys.argv[1:] if a in SCENES] or list(SCENES)))
