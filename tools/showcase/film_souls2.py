"""Films the soul rules pass (Art lane, owner's calls Nov 29 late) from the real game.
Run from the repo root: python3 tools/showcase/film_souls2.py [two] [tip] [mark]   (none = all)
  two   you die twice before going back (souls start at level 5; every soul is kept), then walk back and take both
  tip   your first death with a soul: the death panel shows the one-time line "You lost your soul..."
  mark  another player (a stand-in, id g1) has a soul on the ground: a little soul hangs by their name; they take it back
        and the little soul goes away. Fed through the game's own soul message handler (net.js soulIn).
The game loop is paused (simState.busy) and stepped by hand at 30 fps, so clips play at true speed. ?film hides enemy names.
two: game pixels enlarged x5. mark and tip have text in them (a name, the death panel), so they're filmed at the screen's
own size (S screen pixels per game pixel, a whole number) and enlarged x2 by nearest pixel. 255 colours, no dithering.
Out: docs/media/clips/v0.270-soul-<two|tip|mark>.gif"""
import asyncio,base64,io,os,sys
from playwright.async_api import async_playwright
from PIL import Image
ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FPS=30
PRE='''const G=__game,P=G.player;simState.busy=true;const dt=1/30,out=[],cams=[];
  G.mobs.forEach(o=>o.dead=true);G.mobs.length=0;P.tx=null;P.dir=1;floats.length=0;soul.list.length=0;
  const shot=()=>{time+=dt;update(dt);floats.length=0;render();out.push(document.querySelector('canvas').toDataURL());cams.push([camX,camY,S])};
  const sx=Math.round(P.x),sy=Math.round(P.y);
  const walkTo=(x,y)=>{P.tx=x;P.ty=y;let n=0;while(n<300&&Math.hypot(P.x-x,P.y-y)>3){shot();n++}P.tx=null};
  const die=()=>{player.xp=Math.max(player.xp,Math.round(need(player.lvl)/2));playerDie({def:{name:'a rat'}})};
  const up=(x,y,d)=>{P.dead=0;P.hp=maxHP(P.lvl);P.x=x;P.y=y;P.dir=d};'''
SCENES={
# Die at A, back on your feet a little east, walk to B and die there too: two souls. Then walk back west through both.
'two':('native',112,50,5,PRE+'''for(let i=0;i<12;i++)shot();
  die();for(let i=0;i<45;i++)shot();
  up(sx+20,sy+2,1);for(let i=0;i<6;i++)shot();walkTo(sx+44,sy+2);for(let i=0;i<4;i++)shot();
  die();for(let i=0;i<45;i++)shot();
  up(sx+72,sy+2,-1);for(let i=0;i<8;i++)shot();
  P.tx=sx-14;P.ty=sy;let n=0;while(n<300&&(soul.list.length||soul.fx.length||Math.hypot(P.x-P.tx,P.y-P.ty)>3)){shot();n++}P.tx=null;
  for(let i=0;i<14;i++)shot();
  return {shots:out,cams:cams,cx:sx+30,cy:sy}'''),
# The first soul: the death panel shows the line once.
'tip':('page',0,0,2,PRE+'''soul.told=0;player.xp=Math.round(need(player.lvl)/2);
  return {cx:sx,cy:sy}'''),
# Another player, Ash, stands by you with a soul down the road: a little soul by the name. Ash walks over and takes it.
'mark':('hud',120,62,2,PRE+'''net.state='on';const p={id:'g1',net:1,name:'Ash',cls:'warrior',x:sx+8,y:sy,tx:sx+8,ty:sy,dir:1,walk:0,z:zoneId,hp:100,mhp:100,lv:9,heardT:nowS(),pets:[]};
  peers.set('g1',p);P.x=sx-30;P.y=sy+2;P.dir=1;const ox=sx+46,oy=sy+1;
  const pshot=()=>{p.heardT=nowS();p.quiet=false;if(p.moving){const dx=p.tx-p.x,dy=p.ty-p.y,d=Math.hypot(dx,dy),v=45*dt;if(d<=v){p.x=p.tx;p.y=p.ty;p.moving=false}else{p.x+=dx/d*v;p.y+=dy/d*v;p.walk+=dt}}shot()};
  soulIn(p,{t:'soul',l:[[zoneId,ox,oy]]});
  for(let i=0;i<75;i++)pshot();
  p.tx=ox;p.ty=oy;p.moving=true;let n=0;while(n<200&&Math.hypot(p.x-ox,p.y-oy)>SOUL_TOUCH){pshot();n++}
  soulIn(p,{t:'soul',l:[],pk:[zoneId,ox,oy]});
  n=0;while(n<200&&soul.fx.length){pshot();n++}for(let i=0;i<30;i++)pshot();
  return {shots:out,cams:cams,cx:sx+4,cy:sy}'''),
}
def save(big,name):
  strip=Image.new('RGB',(big[0].width,big[0].height*len(big)));[strip.paste(b,(0,i*big[0].height)) for i,b in enumerate(big)]
  pal=strip.quantize(colors=255,method=Image.Quantize.MEDIANCUT,dither=Image.Dither.NONE)
  q=[b.quantize(palette=pal,dither=Image.Dither.NONE) for b in big]
  out=os.path.join(ROOT,'docs/media/clips','v0.270-soul-%s.gif'%name)
  q[0].save(out,save_all=True,append_images=q[1:],duration=round(1000/FPS),loop=0,disposal=1,optimize=False)
  return out
async def film(pg,scene):
  mode,W,H,K,js=SCENES[scene]
  r=await pg.evaluate('()=>{'+js+'}')
  frames=[]
  if mode=='page':
    # Step the game by hand and screenshot the page (the death panel is page text, not canvas). The panel shows when
    # you're down; the busy flag that pauses the loop would hide it, so it's shown here the way the game shows it.
    x0,y0,w,h=75,250,240,240
    for i in range(20):
      b=await pg.screenshot(clip={'x':x0,'y':y0,'width':w,'height':h});frames.append(Image.open(io.BytesIO(b)).convert('RGB'))
      await pg.evaluate("()=>{time+=1/30;update(1/30);floats.length=0;render()}")
    await pg.evaluate("()=>playerDie({def:{name:'a rat'}})")
    for i in range(90):
      await pg.evaluate("()=>{time+=1/30;update(1/30);floats.length=0;render();let st=document.getElementById('filmdeath');if(!st){st=document.createElement('style');st.id='filmdeath';document.head.appendChild(st)}st.textContent=player.dead>0?'#deathUI{display:block!important}':''}")
      b=await pg.screenshot(clip={'x':x0,'y':y0,'width':w,'height':h})
      frames.append(Image.open(io.BytesIO(b)).convert('RGB'))
  else:
    for s,(camX,camY,S) in zip(r['shots'],r['cams']):
      im=Image.open(io.BytesIO(base64.b64decode(s.split(',')[1]))).convert('RGB')
      x0=round((r['cx']-W/2-camX)*S);y0=round((r['cy']-H+14-camY)*S)
      c=im.crop((x0,y0,x0+round(W*S),y0+round(H*S)))
      frames.append(c.resize((W,H),Image.NEAREST) if mode=='native' else c)
  big=[f.resize((f.width*K,f.height*K),Image.NEAREST) for f in frames]
  return save(big,scene),len(frames),big[0].size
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
