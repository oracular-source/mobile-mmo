"""Bot watch: films a class's playbook bot (js/sim.js BOTS) fighting one real pull, at true speed, and logs every decision
with the rule behind it. Run from the repo root: python3 tools/botwatch/film_bots.py warrior necro ...
Out: /tmp/bots/<class>.mp4, <class>.jpg and <class>.json (the decisions with their times). The game's files aren't changed:
the page runs on a clock that only moves when stepped, and the bot's own commands (B.use, B.kite) are wrapped to take notes."""
import sys,json,os,subprocess,threading,http.server,functools
from playwright.sync_api import sync_playwright
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'..','..'));OUT='/tmp/bots';W,H,DSF=390,720,2;PORT=8791
LVL=int(os.environ.get('LVL','11'));SEED=int(os.environ.get('SEED','3'));MOBS=os.environ.get('MOBS','cskel,cskel').split(',')
ZONE=os.environ.get('ZONE','gy');SPOT=os.environ.get('SPOT','28,25') # where (area, tile); gravestones can trip a straight walk
INIT=r"""(()=>{let vt=1000;const cbs=[];window.requestAnimationFrame=cb=>{cbs.push(cb);return cbs.length};performance.now=()=>vt;
window.__step=()=>{vt+=1000/30;const l=cbs.splice(0);l.forEach(cb=>cb(vt))};
try{localStorage.setItem('ashfen-class',JSON.stringify('__CLS__'));sessionStorage.setItem('ashfen-go','1')}catch(e){}})()"""
# Why each press happens, in plain words, read from the same state the bot's rule looks at (js/sim.js, docs/playbooks.md).
JS=r"""()=>{
const D=window.__D={log:[],t:0,st:{mode:'A'},on:false,last:''},pc=x=>Math.round(x*100)+'%',n=()=>B.fighting().length;
const WHY={
 warrior:{throw:()=>'Pull from range, then let them come to you',bash:()=>'Ready, so stun the target',cleave:()=>'Two or more in reach, so hit them all',strike:()=>'Nothing bigger is ready',
  ham:t=>'Target is under 30% health: stop it running',stance:()=>'Health is at '+pc(B.hp())+': take less damage',bandage:()=>player.buffs.laststand>0?'Last Stand is up, so this is the safest heal':'Health is at '+pc(B.hp())+' and nothing is hitting it',wtaunt:()=>'A monster went for someone else'},
 necro:{raise:()=>'No pet out',plague:()=>n()?'This one has no plague yet':'Pull with the plague so the pet picks it up',cdark:()=>B.onMe().length?'This one is loose: slow it down':'Second damage spell on the target',
  dread:()=>pet?'Two in the fight: scare off the healthier one':'Lost the pet: scare it away',tap:()=>B.hp()<0.7?'Health is at '+pc(B.hp())+': steal some back':'Nothing better is ready',mendb:()=>'Pet is below half health',bones:()=>'A monster got through: soak its hits',shroud:()=>'Health is at '+pc(B.hp())+': hand the monsters to the pet'},
 enchanter:{blade:()=>'No pet out',mrot:()=>n()?'Target has no Mind Rot yet':'Pull one with Mind Rot',mlash:()=>'Mana is above half, so add damage',mez:()=>'An extra is awake: put it to sleep',charm:()=>'Turn the extra against its friend',slow:()=>'Target hits slower',phantasm:()=>'Low with two attacking: send in a decoy',flash:()=>'Low with two attacking: stun them'},
 wizard:{fireball:()=>'Far away and nothing close: the biggest hit',frost:()=>'Nothing bigger is ready',freeze:()=>'One got close: freeze it in place',shatter:()=>'Target is frozen, so it takes full damage',nova:()=>'Two are close: hit and freeze both',blink:()=>'One is too close: hop away',mshield:()=>'Health is at '+pc(B.hp())+': let mana take the hits',fwall:()=>'Two are coming: make them walk through fire'},
 druid:{rot:()=>n()?'This one has no Rot yet':'Pull from as far as possible',thorn:()=>'Nothing better is ready',root:()=>n()>=2?'Hold the extra in place, fight the other':'Hold it, to set up Starfire',snare:()=>'It got close: slow it down',starfire:()=>'Target is held and nothing else is close: the big slow cast',mend:()=>'Health is at '+pc(B.hp())+' and there is room to heal',bark:()=>'Armor up before the pull',thornskin:()=>'Thorns up before the pull'}};
D.why=WHY[CLS]||{};
const note=(k,what,why,tgt)=>{D.log.push({t:+D.t.toFixed(2),k:k,what:what,why:why||'',hp:Math.round(B.hp()*100),mp:C.mana?Math.round(B.mp()*100):null})};
const use=B.use;B.use=(id,t)=>{const a=ABI[id],why=D.why[id]?D.why[id](t):'',cd0=player.cds[id]||0,c0=player.cast,g0=player.gcd;const r=use(id,t);
  if((player.cast&&player.cast!==c0)||(player.cds[id]||0)>cd0||player.gcd>g0){if(!WHY[CLS]||!WHY[CLS][id])D.log.push({miss:id});note('cast',a.name,why);D.last='cast';const b=document.querySelector('[data-slot="'+loadout.indexOf(id)+'"]');if(b)flash(b)}return r};
const kite=B.kite;B.kite=m=>{if(D.last!=='kite'&&(D.kt==null||D.t-D.kt>2.5)&&!D.quiet)note('move','Backs away','Something free is too close');D.last='kite';D.kt=D.t;return kite(m)};
settings.autoCast=false;settings.mezPick='near';
D.setup=(L,seed,types)=>{seedRng(seed);enterZone('__ZONE__');mobs.slice().forEach(m=>{m.dead=true});mobs.length=0;spawns.length=0;
  inv.equip=Object.assign({},simKit());inv.ench={};inv.lv={};resetPlayer(L);
  loadout=C.loadout.slice(0,8);buildControls();
  // the open grass by the graves, lit up so the fight reads
  const A=curArea();AREA_TINT[A.tint]=Object.assign({},AREA_TINT[A.tint],{amb:0.86});[player.x,player.y]=[__SPOT__].map(v=>v*16+8);D.spot='__ZONE__'};
D.pull=types=>{const L=player.lvl;player.hp=maxHP(L);player.mp=maxMP(L);player.sit=false;player.cds={};player.gcd=0;
  types.forEach((t,i)=>{const m=arenaMob(t,L,player.x+92+i*16,player.y-6+i*18,types.length>1?'pair':null);m.atPull=1})};
D.think=()=>{const b=BOTS[CLS];if(player.dead>0||player.hp<=0)return;const s0=player.sit;if(!B.counter())b.think(D.st);if(player.sit&&!s0&&(D.sat==null||D.t-D.sat>4)){D.sat=D.t;note('sit','Sits down','Nothing is hitting it: get mana back')}};
}"""
class Q(http.server.SimpleHTTPRequestHandler):
  def log_message(s,*a):pass
def film(p,cls):
  b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--hide-scrollbars']);c=b.new_context(viewport={'width':W,'height':H},device_scale_factor=DSF,has_touch=True,is_mobile=True)
  pg=c.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)));pg.add_init_script(INIT.replace('__CLS__',cls))
  pg.goto('http://localhost:%d/index.html?film'%PORT);pg.wait_for_timeout(1500)
  pg.evaluate('()=>{for(let i=0;i<10;i++)__step()}');pg.evaluate(JS.replace('__ZONE__',ZONE).replace('__SPOT__',SPOT));pg.evaluate('([L,s])=>__D.setup(L,s)',[LVL,SEED])
  pre=pg.evaluate('()=>{const D=__D;D.quiet=1;let i=0;for(;i<900&&!BOTS[CLS].prep(D.st);i++)__step();D.quiet=0;D.prep=D.log;D.log=[];return[i,D.spot,CLS,player.lvl]}')
  pg.evaluate('(t)=>{__D.pull(t);for(let i=0;i<3;i++)__step()}',MOBS)
  dry='--dry' in sys.argv;vid=None
  if not dry:vid=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','image2pipe','-framerate','30','-c:v','mjpeg','-i','-','-c:v','libx264','-crf','23','-preset','medium','-pix_fmt','yuv420p','-movflags','+faststart','%s/%s.mp4'%(OUT,cls)],stdin=subprocess.PIPE)
  end=None;i=0;mid=None
  while i<30*75:
    r=pg.evaluate('(i)=>{__D.t=i/30;if(i>=20)__D.think();__step();return{live:mobs.filter(m=>!m.dead).length+(pet&&pet.charm?1:0),dead:player.dead>0||player.hp<=0,hp:player.hp/maxHP(player.lvl)}}',i)
    if vid:
      f=pg.screenshot(type='jpeg',quality=88);vid.stdin.write(f)
      if i==150:open('%s/%s.jpg'%(OUT,cls),'wb').write(f)
    if end is None and (r['live']==0 or r['dead']):end=i;won=not r['dead'];hp=r['hp']
    if end is not None and i>end+40:break
    i+=1
  if vid:vid.stdin.close();vid.wait()
  log=pg.evaluate('()=>__D.log');prep=pg.evaluate('()=>__D.prep');o=dict(cls=cls,name=pg.evaluate('()=>C.name'),lvl=LVL,won=end is not None and won,secs=round((end or i)/30-20/30,1),hp=round(hp*100) if end is not None else None,prep=prep,log=log,errs=errs,pre=pre)
  json.dump(o,open('%s/%s.json'%(OUT,cls),'w'),indent=1);b.close();return o
if __name__=='__main__':
  os.makedirs(OUT,exist_ok=True);s=http.server.ThreadingHTTPServer(('localhost',PORT),functools.partial(Q,directory=ROOT));threading.Thread(target=s.serve_forever,daemon=True).start()
  with sync_playwright() as p:
    for k in [a for a in sys.argv[1:] if a[0]!='-']:
      o=film(p,k);print(k,o['won'],o['secs'],'s hp',o['hp'],o['pre'],o['errs'][:2]);[print('   prep',e) for e in o['prep'][:3]]
      for e in o['log']:print('  ',e)
