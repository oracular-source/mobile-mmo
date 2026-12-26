"""KIT1 (Godot 2, Dec 26): films a class walking with draft gear colours side by side, at the crossroads in true light.
  python3 tools/showcase/film_gear.py '<jobs json>' 22.4,29.4 crossroads   -> /tmp/kit/<name>.gif
  a job: [name, class, [[worn gear, lute option], ...]]; LEG, OFF and LUTE below are the draft colours (legs: main, light, dark)."""
import base64,io,sys,os,json
from PIL import Image
from playwright.sync_api import sync_playwright
R='/home/claude/mobile-mmo'; W,H,S=40,42,7
LEG={'A':["#3a2f3c","#a8707e","#221b26"],'B':["#a4697a","#d0a0aa","#4c3140"]}
OFF={'A':["#2a211c","#8a6630","#c89c48","#ffe9a8","#ecd08a"],'B':["#1c1819","#352d2b","#50443c","#ffd070","#c89c48"]}
LUTE={'A':{'o':'#d2ae66','Q':'#86642e'},'B':{'o':'#3c332f','Q':'#c89c48'}}
SET="""([leg,off])=>{for(const k of ['A','B']){for(const c in LEG_LOOKS)LEG_LOOKS[c]['kit'+k]=leg[k];OFFHAND_PINK['kit'+k]=off[k];
 for(const s of ['legs','offhand'])ITEMS['kit_'+s+k]={name:'x',slot:s,rar:'named',value:1};GEAR_MAKER['kit_legs'+k]='kit'+k;GEAR_MAKER['kit_offhand'+k]='kit'+k}}"""
FILM="""([eq,lute,W,H,X,Y])=>{const G=__game,P=G.player;simState.busy=true;inv.equip=eq;if(lute)Object.assign(OFFHAND_LUTE_PINK,lute);mobs.length=0;if(typeof IMG_CACHE!=='undefined')0;
 P.x=X;P.y=Y;P.tx=null;P.pose=null;P.dead=0;P.fightT=null;P.lvl=12;const cv=document.getElementById('cv')||document.querySelector('canvas');const c=document.createElement('canvas');c.width=W;c.height=H;const g=c.getContext('2d');g.imageSmoothingEnabled=false;
 const out=[],D=[[1,0],[0,1],[-1,0],[0,-1]],n=8;let x0=X,y0=Y;joy.active=true;
 for(let l=0;l<2;l++)for(const d of D)for(let i=0;i<n;i++){mobs.length=0;joy.dx=d[0];joy.dy=d[1];P.hp=maxHP(P.lvl);time+=1/30;update(1/30);floats.length=0;render();
  if(l){if(out.length===0){x0=P.x;y0=P.y}g.drawImage(cv,Math.round((Math.round(x0+7)-(W>>1)-camX)*S),Math.round((Math.round(y0-3)-(H>>1)-camY)*S),W*S,H*S,0,0,W,H);out.push(c.toDataURL())}}
 joy.active=false;return out}"""
JOB=json.loads(sys.argv[1]); X,Y=[float(v) for v in sys.argv[2].split(',')]; area=sys.argv[3]
sys.path.insert(0,R+'/tools/showcase'); from gif import save_gif
os.makedirs('/tmp/kit',exist_ok=True)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome'); 
    for name,cls,eqs in JOB:
        cols=[]
        for eq,opt in eqs:
            pg=b.new_page(viewport={'width':412,'height':860}); er=[]; pg.on('pageerror',lambda e:er.append(str(e)))
            u='file://'+R+'/index.html?debug&film&level=12&area='+area
            pg.goto(u); pg.evaluate("c=>{localStorage['ashfen-class']=JSON.stringify(c)}",cls); pg.goto(u); pg.wait_for_function('window.__game'); pg.wait_for_timeout(1500)
            try: pg.click('text=Play',timeout=1500)
            except Exception: pass
            pg.wait_for_timeout(1200); print(pg.evaluate('()=>[curArea()&&curArea().id||curArea().name,player.x/16,player.y/16]')) if not cols else None
            pg.evaluate(SET,[LEG,OFF]); fr=pg.evaluate(FILM,[eq,LUTE.get(opt),W,H,X*16,Y*16]); pg.close()
            if er: print(name,er[:2])
            cols.append([Image.open(io.BytesIO(base64.b64decode(f.split(',')[1]))).convert('RGB') for f in fr])
        F=[]
        for i in range(len(cols[0])):
            im=Image.new('RGB',(len(cols)*(W+2)-2,H),(18,16,20))
            for k,c in enumerate(cols): im.paste(c[i],(k*(W+2),0))
            F.append(im.resize((im.width*S,H*S),0))
        save_gif(F,'/tmp/kit/%s.gif'%name,33); F[6].save('/tmp/kit/%s.png'%name); print(name,F[0].size,len(F),os.path.getsize('/tmp/kit/%s.gif'%name))
    b.close()
