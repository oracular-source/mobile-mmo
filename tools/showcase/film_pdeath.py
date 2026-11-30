"""Films the player death fall (Art card A, Nov 29) from the real game, at true speed.
Run from the repo root: python3 tools/showcase/film_pdeath.py [warrior wizard monk ranger ...] [peer]
  <class>  you, as that class at level 9 at the crossroads: you stand, fall, lie there; your soul rises out of the body.
  peer     what another player sees: a stand-in second player (a warrior, id g1) beside you falls the same way, their
           faint soul rises out of their body. Their 'dead' state goes through the game's own net handler (peerUpsert),
           so the picture is what the second phone draws.
The loop is paused (simState.busy) and stepped by hand at 30 fps. ?film hides names. Frames are read at native game
pixels and enlarged x5 by nearest pixel, 255 colours, no dithering. Out: docs/media/clips/v0.270-death-fall-<name>.gif"""
import asyncio,base64,io,os,sys
from playwright.async_api import async_playwright
from PIL import Image
ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SCALE=5;FPS=30;W=64;H=40;VER='v0.270'
PRE='''const G=__game,P=G.player;simState.busy=true;const dt=1/30,out=[],cams=[];
  G.mobs.forEach(o=>o.dead=true);G.mobs.length=0;P.tx=null;P.dir=1;floats.length=0;soul.list.length=0;
  const shot=()=>{time+=dt;update(dt);floats.length=0;render();out.push(document.querySelector('canvas').toDataURL());cams.push([camX,camY,S])};
  const sx=Math.round(P.x),sy=Math.round(P.y);
  const _A=curArea();_A.tint=_A.tint||'film';AREA_TINT[_A.tint]=Object.assign({col:'0,0,0'},AREA_TINT[_A.tint],{amb:0.86}); // good light for review (as film.py does)
'''
MINE=PRE+'''for(let i=0;i<20;i++)shot();
  player.xp=Math.round(need(player.lvl)/2);playerDie({def:{name:'a rat'}});
  for(let i=0;i<75;i++)shot();
  return {shots:out,cams:cams,cx:sx,cy:sy}'''
PEER=PRE+'''net.state='on';P.x=sx-22;P.y=sy;P.dir=1;
  const base={t:'s',f:'g1',z:zoneId,x:sx+10,y:sy,d:-1,m:0,sit:0,dead:0,hid:0,fd:0,hp:100,mhp:100,lv:9,cls:'warrior',w:'',name:'Ash',ch:'',hd:'',oh:'',lg:'',pt:[],c:0};
  peerUpsert(Object.assign({},base,{t:'hi'}));peerUpsert(base);const p=peers.get('g1');p.heardT=nowS();
  for(let i=0;i<20;i++){p.heardT=nowS();shot()}
  peerUpsert(Object.assign({},base,{dead:1,hp:0}));soulIn(p,{t:'soul',l:[[zoneId,sx+10,sy]],b:[zoneId,sx+10,sy]});
  for(let i=0;i<75;i++){p.heardT=nowS();shot()}
  return {shots:out,cams:cams,cx:sx-6,cy:sy}'''
async def film(pg,code,name,w):
  r=await pg.evaluate('()=>{'+code+'}')
  frames=[]
  if os.environ.get('DBG'):Image.open(io.BytesIO(base64.b64decode(r['shots'][40].split(',')[1]))).save('/tmp/raw40.png');print(r['cx'],r['cy'],r['cams'][40])
  for s,(camX,camY,S) in zip(r['shots'],r['cams']):
    im=Image.open(io.BytesIO(base64.b64decode(s.split(',')[1]))).convert('RGB')
    x0=round((r['cx']-w/2-camX)*S);y0=round((r['cy']-H+10-camY)*S)
    frames.append(im.crop((x0,y0,x0+round(w*S),y0+round(H*S))).resize((w,H),Image.NEAREST))
  big=[f.resize((w*SCALE,H*SCALE),Image.NEAREST) for f in frames]
  strip=Image.new('RGB',(w*SCALE,H*SCALE*len(big)));[strip.paste(b,(0,i*H*SCALE)) for i,b in enumerate(big)]
  pal=strip.quantize(colors=255,method=Image.Quantize.MEDIANCUT,dither=Image.Dither.NONE)
  q=[b.quantize(palette=pal,dither=Image.Dither.NONE) for b in big]
  out=os.path.join(ROOT,'docs/media/clips','%s-death-fall-%s.gif'%(VER,name))
  q[0].save(out,save_all=True,append_images=q[1:],duration=round(1000/FPS),loop=0,disposal=1,optimize=False)
  return out,len(frames)
async def main(names):
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome')
    for n in names:
      cls='druid' if n=='peer' else n
      pg=await b.new_page(viewport={'width':390,'height':844},device_scale_factor=1)
      errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
      await pg.goto('file://'+ROOT+'/index.html?debug&film');await pg.evaluate("c=>{localStorage.clear();localStorage['ashfen-class']=JSON.stringify(c)}",cls)
      await pg.goto('file://'+ROOT+'/index.html?debug&film&level=9&area=crossroads');await pg.wait_for_timeout(1500)
      try: await pg.click('text=Play',timeout=1500)
      except Exception: pass
      await pg.wait_for_timeout(1200)
      print(n,*(await film(pg,PEER if n=='peer' else MINE,n,84 if n=='peer' else W)),'errors',errs);await pg.close()
    await b.close()
asyncio.run(main(sys.argv[1:] or ['warrior','wizard','monk','ranger','peer']))
