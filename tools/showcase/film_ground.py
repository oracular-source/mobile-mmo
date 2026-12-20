"""GRD1 (Art 2, Dec 18): film the same crossroads spot with and without ?ground2 (the ground love pass draft), a player
walking through, at true brightness and one image pixel per game pixel. Run from the repo root:
  python3 tools/showcase/film_ground.py <spot> <0|1|2|5> (2 = ground and the ROAD1 road draft, 5 = the Wolfwood needles draft)      spots: r (the north road), a (the crossroads), b (the campfire), c (Old Wick's bank)
Frames land in /tmp/grd/<spot><flag>_NNN.png. Join them with tools/showcase/film_ground_gif.py."""
import asyncio,base64,sys,os
from playwright.async_api import async_playwright
ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
# spot: start tile, walk-to tiles (two legs), camera centre tile, crop in game pixels
SPOTS={'a':((22.5,31.5),[(30,27.5),(23,24.5)],(26,28.2),(200,150)),
       'b':((16.5,27.5),[(23.5,25.8),(19,23)],(20.5,25.8),(200,150)),
       'c':((25.6,11.5),[(29.5,8.6),(34,10.6)],(30,9.6),(200,150)),
       'r':((25.5,24),[(26.2,15),(25.6,21)],(26,19.5),(200,150)),
       'g':((28.5,26.5),[(35.5,23),(39.5,19.5)],(34.5,22.5),(200,150)),
       't':((21,15.5),[(19,8.5),(24,11)],(21,10.8),(200,150),'town1'),
       'k':((20.5,11),[(24,7.5),(21,9)],(23,7.5),(200,150),'town1'),  # the bank's forecourt
       'y':((24.5,24),[(38,20.5),(30,22.5)],(31,21.8),(200,150),'graveyard'),  # GRD2/HS2: the grave rows
       'z':((2,26),[(8,31.5),(4,23)],(5.5,27.5),(200,150),'graveyard'),         # GRD2: the green grass and road by the west gate
       'm':((14,30.5),[(1.5,30.6),(9,28.5)],(7,29.5),(200,150)),               # GRD3: the crossroads' west road into the graveyard
       'n':((43.5,34),[(38.5,32.8),(43,35.5)],(40.5,33.5),(200,150),'graveyard'),  # GRD3: the graveyard's east gate from outside
       'w':((8,36),[(13,33),(6,31.5)],(9.5,33.5),(200,150)),
       'ta':((22.5,23.6),[(29.2,23.4),(27.8,19.2)],(27.5,21.2),(200,150)),   # TREE1: past the wood east of the north road
       'tb':((24.6,13.5),[(25.4,6.5),(25.6,10.5)],(25.5,9.2),(200,150)),     # TREE1: the north road and its firs over the creek
       'tc':((17.2,31.4),[(11.5,31.2),(14.5,33.6)],(14.2,31.6),(168,150)),     # TREE1: the west road under the trees
       'wa':((56.5,46.5),[(53.8,36.5),(55.5,41)],(55,40.5),(200,150),'wolfwood'),  # GRD2 needles: the south road just north of the crossroads
       'wb':((27.3,37.4),[(30.4,35.7),(28.4,36.6)],(28.8,36.4),(200,150),'wolfwood'),  # GRD2 needles: under the firs by the moss
       'wd':((40.5,17.5),[(40.5,9.5),(41,13)],(39.5,11.5),(200,150),'wolfwood'),  # TREE1: the road through the north of the wood
       'we':((30.5,7.5),[(22.5,9.5),(26,7)],(26.5,7.5),(200,150),'wolfwood'),  # TREE1: the open needle floor among the pines, north-west
       'ga':((27.5,19.5),[(36.5,19.5),(33,18.6)],(31.5,16.5),(150,130),'graveyard'),  # TREE1: the dead oaks along the graveyard's east side
       'gb':((11.5,19.6),[(19.5,19.6),(15,18.8)],(16,15.5),(200,150),'graveyard'),  # TREE1: the big dead oak, the crypt and the trees round it
       'wg':((25.5,19.5),[(33.5,19.5),(30,18.6)],(30.5,14.5),(168,150),'wolfwood'),  # TREE1: Wolfwood's dead giant
       'wc':((15.5,38.4),[(17.5,38.4),(16.5,38.6)],(17.5,38.5),(200,150),'wolfwood')}  # GRD2: firs beside leafy trees, south-west (needles under firs only)
async def main(spot,flag):
  (sx,sy),legs,(fx,fy),(cw,ch),*ar=SPOTS[spot];area=ar[0] if ar else 'crossroads';out=os.environ.get('FILM_OUT','/tmp/grd');os.makedirs(out,exist_ok=True)  # spot t is in Town 1
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome')
    pg=await b.new_page(viewport={'width':390,'height':844},device_scale_factor=2);errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    await pg.goto('file://'+ROOT+'/index.html?debug&film');await pg.evaluate("()=>{localStorage['ashfen-class']=JSON.stringify('warrior')}")
    await pg.goto('file://'+ROOT+'/index.html?debug&film&dev&level=9&area='+area+('' if flag else '&ground2=0&cob2=0')+('&road2=0' if flag==1 else '')+('&cob2' if flag==3 else '')+('&gymood' if flag==4 else '')+('&needles2' if flag==5 else '')+('&trees2' if flag==6 else '')+('&trees2d' if flag==7 else '')+('&trees2=0' if flag==8 else ''))  # 6 = live + TREE1 trees draft  # 0 old, 1 new ground + old road, 2 both new (live), 3 + COB1 cobbles, 4 live + GRD3 graveyard mood, 5 live + GRD2 Wolfwood needles
    await pg.wait_for_timeout(1500)
    try: await pg.click('text=Play',timeout=1500)
    except Exception: pass
    await pg.wait_for_timeout(2000)
    n=150;acts=[[4,legs[0]],[80,legs[1]]]
    js='''([sx,sy,fx,fy,cw,ch,acts,n,zn,ride])=>{const G=__game,P=G.player;if(zn){zn=ZONE_OF[zn]||zn;if(G.zone()!==zn)G.enterZone(zn)}simState.busy=true;if(ride){simState.film=true;if(!dev.mount)toggleMount();for(let i=0;i<45;i++){time+=1/30;update(1/30)}}G.mobs.forEach(m=>{m.dead=true});P.x=sx*16;P.y=sy*16;P.tx=null;
      const cv=document.querySelector('canvas'),out=[],dt=1/30,k=document.createElement('canvas');k.width=cw;k.height=ch;const g=k.getContext('2d');g.imageSmoothingEnabled=false;
      for(let i=0;i<n;i++){P.hp=P.maxhp;acts.forEach(([f,[x,y]])=>{if(f===i){P.tx=x*16;P.ty=y*16}});time+=dt;update(dt);floats.length=0;render();
        g.clearRect(0,0,cw,ch);g.drawImage(cv,Math.round((fx*16-cw/2-camX)*S),Math.round((fy*16-ch/2-camY)*S),cw*S,ch*S,0,0,cw,ch);out.push(k.toDataURL())}
      return out}'''
    shots=await pg.evaluate(js,[sx,sy,fx,fy,cw,ch,acts,n,(None if area=='crossroads' else area),bool(os.environ.get('RIDE'))])  # RIDE=1: on the DEV horse (TREE1: trees against a rider)
    for i,s in enumerate(shots): open(f'{out}/{spot}{flag}_{i:03d}.png','wb').write(base64.b64decode(s.split(',')[1]))
    print(spot,flag,len(shots),'errors',errs);await b.close()
asyncio.run(main(sys.argv[1],int(sys.argv[2])))
