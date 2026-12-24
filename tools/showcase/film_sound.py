"""Films a scene from the real game WITH its real sounds, for the Sound lane showcase (owner, Dec 14: "makes it so much
easier for me rather than running around"). Run from the repo root: python3 tools/showcase/film_sound.py <scene> [<scene>...]
or `all`. Writes docs/media/clips/v<ver>-snd-<scene>.mp4 (H.264 + AAC, plays with sound on a phone).
How: the game loop is paused and stepped by hand at 30 fps (like film.py), every ambience sound the game plays is logged
with the frame it happened on (ambPlay is swapped for a logger), and afterwards the same sounds are rendered offline at
those moments with the same levels, pans and distance muffling, plus the game's own master boost and the Ambience slider
at its default (70). So what you hear is what the game plays, in sync with what you see."""
import asyncio,base64,sys,os,re,subprocess,struct,wave,io
from playwright.async_api import async_playwright
from PIL import Image
ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
VER=re.search(r'Prototype v(0\.\d+)',open(ROOT+'/index.html').read()).group(1)
OUT=ROOT+'/docs/media/clips'
# zone, frames, box (game px w,h), setup JS (G=__game, P=player, A=curArea(), W: focus {x,y}, step(i) per frame)
SC={
'dendrip':('tunnel',180,(84,56),'''G.mobs.forEach(o=>o.dead=true);const sp=A.waterSpots;const w=sp.reduce((b,q)=>q.x>b.x?q:b,sp[0]);let lx=w.x+12;while(blocked(lx,w.y+4)||A.slow[Math.floor((w.y+4)/T)*A.w+Math.floor(lx/T)])lx+=4;P.x=lx+10;P.y=w.y+6;W.focus={x:w.x+4,y:w.y-4};
  W.step=i=>{if(i===10||i===70||i===125){A.ripT=0}};'''),
'dirt':('tunnel',120,(70,48),'''let best=null;for(let ty=2;ty<A.h-2;ty++)for(let tx=2;tx<A.w-2;tx++){const x=tx*T+8,y=ty*T+4;if(!blocked(x,y)&&A.rows[ty-1][tx]==='E'&&!blocked(x,y+T)&&!blocked(x+T,y)&&!blocked(x-T,y)&&!blocked(x+30,y+22)){const d=Math.hypot(x-P.x,y-P.y);if(!best||d<best.d)best={x,y,d}}}
  G.mobs.forEach(o=>o.dead=true);P.x=best.x+22;P.y=best.y+22;W.focus={x:best.x+6,y:best.y-4};A.ripT=99;
  W.step=i=>{if(i===12||i===70){A.dirt.push({x:best.x+(i>20?6:-4),y:best.y,t:-0.45,big:i>20})}A.dirtT=99;A.ripT=99};'''),
'flood':('d1',180,(96,60),'''G.mobs.forEach(o=>o.dead=true);const sp=A.waterSpots;const w=sp[Math.floor(sp.length/2)];P.x=w.x;P.y=w.y+34;W.focus={x:w.x,y:w.y+6};W.step=i=>{if(i%45===8)A.ripT=0};'''),
'sparks':('town',150,(72,52),'''const o=A.objs.find(o=>o.kind==='campfire');const fx=o.x*T+o.w*T/2;P.x=fx+28;P.y=o.y*T+26;W.focus={x:fx,y:o.y*T+2};
  W.step=i=>{if(i===15||i===95||i===150)A.flames.forEach(f=>{if(f.camp)f.spT=0})};'''),
'deer':('wolf',75,(150,90),'''G.mobs.forEach(o=>o.dead=true);const c=A.crit.find(c=>c.kind==='deer');c.st='sit';c.x=c.hx;c.y=c.hy;P.x=c.x-62;P.y=c.y+2;W.focus={x:c.x+20,y:c.y-24};
  W.step=i=>{if(i===15){P.x=c.x-48}};'''),
'horses':('town',80,(90,56),'''const c=A.crit.filter(c=>c.kind==='horse')[0];P.x=c.x;P.y=c.y+70;W.focus={x:c.x,y:c.y-8};
  W.step=i=>{if(i===5){c.pose='stand';c.ns='';c.vx=-9;c.vy=0;c.dir=-1;c.walk=2.6;c.hop=99}};'''),
'king':('crypt',120,(80,56),'''const m=G.mobs.find(m=>m.def.boss&&!m.dead);G.mobs.forEach(o=>{if(o!==m)o.dead=true});m.state='idle';P.x=m.x+46;P.y=m.y+20;W.focus={x:m.x+14,y:m.y-12};W.king=m;
  const I=MOB_IDLE_IMG[m.def.img],ph=((m.hx||0)*0.37+(m.hy||0)*0.61)%I.len;time+=((1.2-(time+ph)%I.len)+I.len*2)%I.len; // start just before the head comes off'''),
'splash':('cross',90,(100,64),'''let best=null;for(let ty=2;ty<A.h-2&&!best;ty++)for(let tx=2;tx<A.w-2;tx++){if(A.rows[ty][tx]==='~'&&A.rows[ty][tx-1]==='~'&&A.rows[ty][tx-4]!=='~'&&!blocked(tx*T-56,ty*T+8)){best={x:tx*T,y:ty*T+8};break}}
  P.x=best.x-50;P.y=best.y;W.focus={x:best.x-14,y:best.y-6};W.step=i=>{if(i>=10&&i<60){P.x+=0.9;P.dir=1;P.moving=1}};'''),
# The demon chant takes (Dec 14): the watching eye rises out of the robes in Malrec's room (no fight, just the eye); the
# chant starts as it begins to rise. Played as a monster sound would be (Monsters slider at its default).
'eye':('d2',165,(96,72),'''const m=G.mobs.find(o=>o.def.end);G.mobs.forEach(o=>o.dead=true);Object.assign(AMB_SOUNDS,CHANT_TAKES);P.x=m.x+40;P.y=m.y+30;W.focus={x:m.x+8,y:m.y-20};
  W.step=i=>{if(i===8){finEyeStart(m.x,m.y);const e=MFIN.eye,w=Math.round(Math.max(0,-e.t-CHANT_LEAD)*30);W.chantAt=8+w}if(i===W.chantAt)ambPlay(actx,anoise,arev,ambBus(),'chant_a',actx.currentTime,SFX_BASE*0.8/0.7,0.1,0,1)};
  sfxDemonChant=()=>{}; // the game's own call is replaced by the logged one above (same moment) so takes can swap it'''),
# Marsh pond (owner, Dec 14 17:02): marsh gas bubbles popping, a ring of frogs, fish jumping; the beetles are cleared.
'marsh':('cross',270,(150,100),'''G.mobs.forEach(o=>o.dead=true);P.x=9.5*T;P.y=7.8*T;W.focus={x:7.5*T,y:5.2*T};A.crit.filter(c=>c.kind==='bubbles').forEach((c,i)=>c.next=0.3+i*0.9);'''), # first bubbles soon, then the real rate
# Walking up to the Marsh pond (owner, Dec 14 17:35): a couple of quick bubbles as you arrive, then the normal pace.
'marshwalk':('cross',330,(150,110),'''G.mobs.forEach(o=>o.dead=true);P.x=11.5*T;P.y=18.5*T;W.focus={x:8*T,y:6*T};A.crit.filter(c=>c.kind==='bubbles').forEach(c=>{c.inR=false});
  W.step=i=>{if(i<75){P.y-=2;P.moving=1;P.dir=1}else P.moving=0;W.focus.y=Math.min(6*T+20,P.y-30)};'''),
# S16 running water (owner, Dec 14 17:02): walking up to the creek and standing on the bank. Take D is the creek's sound in
# the game since Dec 14 18:51 (low rings only).
'creek':('cross',300,(110,72),'''G.mobs.forEach(o=>o.dead=true);let best=null;for(let ty=8;ty<A.h-2&&!best;ty++)for(let tx=14;tx<24;tx++){if(A.rows[ty][tx]==='~'&&A.rows[ty+1][tx]!=='~'&&A.rows[ty+1][tx]!=='T'&&!blocked(tx*T+8,ty*T+T+40)&&!blocked(tx*T+8,ty*T+T+12)){best={x:tx*T+8,y:ty*T};break}}
  P.x=best.x;P.y=best.y+T+80;W.focus={x:best.x,y:best.y+20};W.step=i=>{if(i>=15&&i<105){P.y-=0.7;P.dir=0;P.moving=1}else P.moving=0};'''),
# Fish jumping (owner, Dec 14 19:24): a small noise as it leaps out, the plop as it lands, on the frames you see. Marsh pond.
'fish':('cross',210,(96,64),'''G.mobs.forEach(o=>o.dead=true);A.crit.filter(c=>c.kind!=='fishjump'&&c.kind!=='frog').forEach(c=>{if(c.kind==='bubbles')c.next=99});const F=A.crit.filter(c=>c.kind==='fishjump'&&c.hx<12*T);F.forEach(c=>{c.next=99;c.jt=-1;c.spl=[]});
  P.x=8*T;P.y=7.8*T;W.focus={x:7.8*T,y:5.6*T};W.step=i=>{const k=[20,80,140].indexOf(i);if(k>=0)F[k%F.length].next=0};'''),
# The Bellringer's Toll (in the game, Dec 14): the cracked bell as the ring starts. The game's own call, logged.
'toll':('d2',135,(150,90),'''const m=G.mobs.find(o=>o.type==='bellringer');G.mobs.forEach(o=>{if(o!==m)o.dead=true});AMB_SOUNDS.boss_toll=SOUNDS.boss_toll;P.x=m.x+64;P.y=m.y+10;m.state='chase';m.threat={p:999,pet:0};m.root=99;m.atk=99;m.tollCd=0.3;W.focus={x:m.x+34,y:m.y-8};
  sfxToll=()=>ambPlay(actx,anoise,arev,ambBus(),'boss_toll',actx.currentTime,SFX_BASE*0.8/0.7,-0.15,0,1);'''),
# The graveyard's bell tower (CR1, Dec 15): the bell swings as it tolls, one ring per swing. The toll itself is the game's own; only its wait is cut short.
'belltoll':('gy',450,(72,112),'''G.mobs.forEach(o=>o.dead=true);const o=A.objs.find(o=>o.kind==='bell_tower');P.x=(o.x+1)*T+2;P.y=(o.y+4)*T+2;P.dir=1;P.tx=null;W.focus={x:(o.x+1.5)*T,y:o.y*T+16};
  W.step=i=>{if(i)return;const k=ambNow.A0.spots.findIndex(s=>s.s==='amb_gy_bell');ambNow.next[k]=actx.currentTime+2.5};'''),
# Monster moves (owner's picks, Dec 14 21:54): the game's own calls (sfxMove), logged at the Monsters slider's default.
'howl':('wolf',105,(130,84),'''const m=G.mobs.find(o=>o.type==='greyfang');G.mobs.forEach(o=>{if(o!==m)o.dead=true});LOGMOVES();const c0=clearSpot(A);m.x=c0.x+20;m.y=c0.y;m.hx=m.x;m.hy=m.y;m.state='idle';P.x=m.x+62;P.y=m.y+8;m.dir=1;m.root=99;m.atk=99;W.focus={x:m.x+28,y:m.y-12};W.step=i=>{m.atk=99;m.root=99;m.x=c0.x+20;m.y=c0.y;m.dir=1;if(i<25){m.state='idle';m.threat={p:0,pet:0}}P.x=m.x+62;P.y=m.y+8;if(i===25){m.howled=false;m.state='idle';W.go=1}if(i===25)engage(m)};'''),
'boar':('wolf',110,(124,84),'''const m=G.mobs.find(o=>o.type==='boar');G.mobs.forEach(o=>{if(o!==m)o.dead=true});LOGMOVES();const c0=clearSpot(A),bx=[c0.x,c0.y];m.x=bx[0];m.y=bx[1];m.hx=m.x;m.hy=m.y;P.x=m.x+108;P.y=m.y;m.state='chase';m.threat={p:999,pet:0};m.atk=99;m.chargeCd=0.4;W.focus={x:m.x+66,y:m.y-10};let was=false;W.step=i=>{if(was&&!m.rush){m.chargeCd=99;m.root=99}was=m.rush};'''),
'gnaw':('tunnel',150,(140,110),'''const A2=curArea();let m=G.mobs.find(o=>o.type==='gnaw');if(!m){const sp={type:'gnaw',x:37*T,y:30*T,timer:0,mob:null,group:null,lv:[6,6],noRespawn:true};m=spawn(sp)}G.mobs.forEach(o=>{if(o!==m)o.dead=true});LOGMOVES();
  const hs=A2.holes.map(h=>[h,Math.hypot(h.x-m.x,h.y-m.y)]).sort((a,b)=>a[1]-b[1]);m.dead=false;P.x=m.x+46;P.y=m.y+14;m.state='chase';m.threat={p:999,pet:0};m.root=99;m.atk=99;W.focus={x:(m.x*2+hs[0][0].x+hs[1][0].x)/4+8,y:(m.y*2+hs[0][0].y+hs[1][0].y)/4-6};
  W.step=i=>{m.root=99;m.atk=99;if(i===25)m.hp=m.maxhp*0.6;if(i>90)G.mobs.forEach(r=>{if(r!==m){r.root=99;r.atk=99}})};'''),
# The frog's croak (owner, Dec 14 22:04): the sound's two beats on the mouth's two openings, up close on the rock frog.
'croak':('cross',120,(40,30),'''G.mobs.forEach(o=>o.dead=true);const g=A.crit.find(c=>c.rock);A.crit.forEach(c=>{if(c.kind==='bubbles'||c.kind==='fishjump')c.next=99;if(c.kind==='frog'&&c!==g)c.croak=99});g.st='sit';g.croak=9;g.puff=0;g.dir=1;P.x=g.hx+30;P.y=g.hy+22;W.focus={x:g.hx,y:g.hy-9};W.step=i=>{A.crit.forEach(c=>{if(c.kind==='frog')c.croak=99});if([12,52,90].includes(i))g.croak=0};'''),
# The Skeleton King and the Weeping Bride (owner's picks, Dec 14 22:37): the game's own calls (sfxMove), logged.
'kbone':('crypt',110,(130,90),'''const m=G.mobs.find(o=>o.type==='boss1');G.mobs.forEach(o=>{if(o!==m)o.dead=true});LOGMOVES();Object.assign(AMB_SOUNDS,MOVE_TAKES);P.x=m.x+58;P.y=m.y+14;m.state='chase';m.threat={p:999,pet:0};m.dir=1;m.root=99;m.atk=99;m.bolt=0.2;W.focus={x:m.x+30,y:m.y-12};
  W.step=i=>{m.root=99;m.atk=99;if(i>80)m.bolt=99};'''),
'krip':('crypt',120,(130,100),'''const m=G.mobs.find(o=>o.type==='boss1');G.mobs.forEach(o=>{if(o!==m)o.dead=true});LOGMOVES();Object.assign(AMB_SOUNDS,MOVE_TAKES);P.x=m.x+52;P.y=m.y+18;m.state='chase';m.threat={p:999,pet:0};m.dir=1;m.root=99;m.atk=99;m.bolt=99;W.focus={x:m.x+18,y:m.y-18};
  W.step=i=>{m.root=99;m.atk=99;m.bolt=99;if(i===10)m.hp=m.maxhp*0.45;G.mobs.forEach(o=>{if(o!==m)o.atk=9})};'''),
# his death: crumble and sword, from kingEndTick
'kdeath':('crypt',165,(110,90),'''const m=G.mobs.find(o=>o.type==='boss1');G.mobs.forEach(o=>{if(o!==m)o.dead=true});LOGMOVES();Object.assign(AMB_SOUNDS,MOVE_TAKES);P.x=m.x+46;P.y=m.y+22;m.state='chase';m.threat={p:999,pet:0};m.dir=1;m.root=99;m.atk=99;m.bolt=99;m.hp=m.maxhp*0.45;W.focus={x:m.x+10,y:m.y-14};for(let j=0;j<75;j++){m.root=99;m.bolt=99;time+=1/30;update(1/30)}
  W.step=i=>{G.mobs.forEach(o=>{o.atk=9});if(!m.dead){m.root=99;m.atk=99;m.bolt=99}if(i===15)killMob(m)};'''),
'wail':('gy',100,(130,90),'''let m=G.mobs.find(o=>o.type==='bride');if(!m){const sp={type:'bride',x:33*T,y:22*T,timer:0,mob:null,group:null,lv:[8,8],noRespawn:true};m=spawn(sp)}G.mobs.forEach(o=>{if(o!==m)o.dead=true});LOGMOVES();Object.assign(AMB_SOUNDS,MOVE_TAKES);
  P.x=m.x+46;P.y=m.y+14;m.state='chase';m.threat={p:999,pet:0};m.dir=1;m.root=99;m.atk=99;W.focus={x:m.x+16,y:m.y-10};
  W.step=i=>{m.root=99;m.atk=99;if(i===18)m.hp=m.maxhp*0.45;G.mobs.forEach(o=>{if(o!==m){o.root=99;o.atk=99}})};'''),
# The King's own voice (owner, Dec 14 22:52): notice and hit, through the game's own sfxMob / sfxHurt. A hit's sound waits
# for the strike with setTimeout (real time), so that wait is counted in filmed frames here.
'kvoice':('crypt',150,(110,90),'''const m=G.mobs.find(o=>o.type==='boss1');G.mobs.forEach(o=>{if(o!==m)o.dead=true});['notice_king','attack_king','hurt'].forEach(n=>AMB_SOUNDS[n]=SOUNDS[n]);
  P.x=m.x+17;P.y=m.y+5;m.dir=1;m.state='idle';W.focus={x:m.x+10,y:m.y-14};const sx=sfx,so=window.setTimeout,Q=[];sfx=(n,o)=>{if(AMB_SOUNDS[n]&&/king|hurt/.test(n))ambPlay(actx,anoise,arev,ambBus(),n,actx.currentTime,SFX_BASE*0.8/0.7*((o&&o.vol)||1),-0.1,0,(o&&o.pitch)||1)};
  window.setTimeout=(f,ms)=>{Q.push([f,FR+Math.round((ms||0)*0.03)]);return 0};W.undo=()=>{sfx=sx;window.setTimeout=so};
  W.step=i=>{for(let k=Q.length-1;k>=0;k--)if(Q[k][1]<=i)Q.splice(k,1)[0][0]();m.bolt=99;m.hp=m.maxhp;P.x=m.x+17;P.y=m.y+5;P.target=null;if(i<15){m.state='idle';m.threat={p:0,pet:0}}if(i===15){m.state='idle';engage(m);m.atk=1.6}m.root=i>15?99:0};'''),
# The Prior, Malrec and the cult's bolts (owner's picks, Dec 14 23:14): the game's own calls (sfxMove), logged.
'grasp':('d1',120,(130,90),'''const m=G.mobs.find(o=>o.type==='prior');G.mobs.forEach(o=>{if(o!==m)o.dead=true});LOGMOVES();Object.assign(AMB_SOUNDS,MOVE_TAKES);P.x=m.x+56;P.y=m.y+10;P.fx=0;P.fy=0;m.dir=1;m.state='chase';m.threat={p:999,pet:0};m.root=99;m.atk=99;m.graspCd=0.2;m.riseCd=99;W.focus={x:m.x+36,y:m.y-8};
  W.step=i=>{m.root=99;m.atk=99;m.riseCd=99;if(i>20)m.graspCd=99};'''),
'wake':('d2',150,(170,120),'''run.malStage=4;const m=G.mobs.find(o=>o.def.end);G.mobs.forEach(o=>{if(o!==m)o.dead=true});m.ent=null;m.entSeen=1;LOGMOVES();Object.assign(AMB_SOUNDS,MOVE_TAKES);P.x=m.x+40;P.y=m.y+34;m.dir=1;m.state='chase';m.threat={p:999,pet:0};m.root=99;m.atk=99;m.bolt=99;W.focus={x:m.x,y:m.y+4};
  const wf=wakeFx;wakeFx=(q,x,y)=>{W.focus={x:(q.x+x)/2,y:(q.y+y)/2-8};wf(q,x,y)};W.undo=()=>{wakeFx=wf};W.step=i=>{m.root=99;m.atk=99;m.bolt=99;P.target=null;if(i===0)m.hp=m.maxhp;if(i===12)m.hp=m.maxhp*0.8};'''),
'ash':('chapel',100,(130,84),'''const m=G.mobs.find(o=>o.type==='ashcaller');G.mobs.forEach(o=>{if(o!==m)o.dead=true});LOGMOVES();Object.assign(AMB_SOUNDS,MOVE_TAKES);const c0=clearSpot(A);m.x=c0.x;m.y=c0.y;P.x=m.x+58;P.y=m.y+8;m.dir=1;m.state='chase';m.threat={p:999,pet:0};m.root=99;m.atk=99;m.bolt=0.3;W.focus={x:m.x+30,y:m.y-12};
  W.step=i=>{m.root=99;m.atk=99;if(i===50)m.bolt=0.1;m.x=c0.x;m.y=c0.y};'''),
'shade':('chapel',110,(130,84),'''const m=spawn({type:'acolyte',x:P.x,y:P.y,timer:0,mob:null,group:null,lv:[14,14],noRespawn:true});G.mobs.forEach(o=>{if(o!==m)o.dead=true});LOGMOVES();Object.assign(AMB_SOUNDS,MOVE_TAKES);const c0=clearSpot(A);m.x=c0.x;m.y=c0.y;P.x=m.x+58;P.y=m.y+8;m.dir=1;m.state='chase';m.threat={p:999,pet:0};m.root=99;m.atk=99;m.bolt=0.2;m.brandCd=99;W.focus={x:m.x+30,y:m.y-12};
  W.step=i=>{m.root=99;m.atk=99;m.brandCd=99;m.x=c0.x;m.y=c0.y};'''),
# The menders' Mend, the Acolyte's Ember Brand, the great wisp's Fire Ring, the Prior and the Bellringer vanishing (owner's
# picks, Dec 14 23:44): the game's own calls (sfxMove), logged.
'mend':('d1',110,(130,84),'''LOGMOVES();const m=G.mobs.find(o=>o.type==='mender'),c=G.mobs.find(o=>o!==m&&!o.dead&&o.sp.group===m.sp.group&&!o.def.float)||G.mobs.find(o=>o.type==='zealot');G.mobs.forEach(o=>{if(o!==m&&o!==c)o.dead=true});c.sp.group=m.sp.group;const c0=clearSpot(A),hold=()=>{m.x=c0.x+20;m.y=c0.y;c.x=c0.x+58;c.y=c0.y+6;m.dir=1;c.dir=1;[m,c].forEach(o=>{o.state='chase';o.threat={p:999,pet:0};o.root=99;o.atk=99;o.bolt=99})};hold();P.x=c0.x+86;P.y=c0.y+10;W.focus={x:c0.x+50,y:c0.y-10};m.healCd=0.2;c.hp=c.maxhp*0.5;
  W.step=i=>{hold();if(i>70)m.healCd=99};'''),
'brand':('chapel',120,(130,84),'''LOGMOVES();const m=spawn({type:'acolyte',x:P.x,y:P.y,timer:0,mob:null,group:null,lv:[14,14],noRespawn:true});G.mobs.forEach(o=>{if(o!==m)o.dead=true});const c0=clearSpot(A);m.x=c0.x;m.y=c0.y;P.x=m.x+58;P.y=m.y+8;m.dir=1;m.state='chase';m.threat={p:999,pet:0};m.root=99;m.atk=99;m.bolt=99;m.brandCd=0.4;W.focus={x:m.x+44,y:m.y-6};
  W.step=i=>{m.root=99;m.atk=99;m.bolt=99;m.x=c0.x;m.y=c0.y;if(i>20)m.brandCd=99;if(i>30&&i<52){P.x+=1.6;P.dir=1;P.moving=1}else P.moving=0;};'''),
'ring':('d1',110,(130,90),'''LOGMOVES();const m=G.mobs.find(o=>o.type==='gwisp');G.mobs.forEach(o=>{if(o!==m)o.dead=true});const c0=clearSpot(A);m.x=c0.x+30;m.y=c0.y;P.x=m.x+46;P.y=m.y+10;m.dir=1;m.state='chase';m.threat={p:999,pet:0};m.root=99;m.atk=99;m.burnCd=0.4;W.focus={x:m.x+14,y:m.y-8};
  W.step=i=>{m.root=99;m.atk=99;m.x=c0.x+30;m.y=c0.y;if(i>20)m.burnCd=99;};'''),
'pgone':('d1',110,(120,90),'''LOGMOVES();const m=G.mobs.find(o=>o.type==='prior');G.mobs.forEach(o=>{if(o!==m)o.dead=true});P.x=m.x+50;P.y=m.y+14;P.fx=0;P.fy=0;m.dir=1;m.state='chase';m.threat={p:999,pet:0};m.root=99;m.atk=99;m.graspCd=99;m.riseCd=99;W.focus={x:m.x+12,y:m.y-12};
  W.step=i=>{m.root=99;m.atk=99;m.riseCd=99;m.graspCd=99;if(i===15){vanishMob(m)}};'''),
'bgone':('d2',130,(130,96),'''LOGMOVES();const m=G.mobs.find(o=>o.type==='bellringer');G.mobs.forEach(o=>{if(o!==m)o.dead=true});AMB_SOUNDS.boss_toll=SOUNDS.boss_toll;const st=sfxToll;sfxToll=r=>sfxMove('boss_toll',r);W.undo=()=>{sfxToll=st};P.x=m.x+64;P.y=m.y+12;m.dir=1;m.state='chase';m.threat={p:999,pet:0};m.root=99;m.atk=99;m.tollCd=99;W.focus={x:m.x+16,y:m.y-14};
  W.step=i=>{m.root=99;m.atk=99;m.tollCd=99;if(i===15){vanishMob(m)}};'''),
# The boar cave (Sound lane, Dec 24): walking in from the mouth past a resting boar onto its straw, a pillar dropping earth.
'bcamb':('boarcave',390,(150,100),'''G.mobs.forEach(o=>{if(o.type!=='boar')o.dead=true});const B=G.mobs.filter(o=>o.type==='boar'&&!o.dead);P.x=9.5*T;P.y=13.6*T;P.dir=0;W.focus={x:P.x,y:P.y-30};
  const path=[[9.5,9.2],[6.6,8.7],[4.5,8.6]];let k=0;
  W.step=i=>{B.forEach(o=>{o.state='idle';o.threat=null;o.atk=99});if(k<path.length&&i>=12){const [tx,ty]=path[k],dx=tx*T-P.x,dy=ty*T-P.y,d=Math.hypot(dx,dy);if(d<1.2){k++}else{P.x+=dx/d*1.15;P.y+=dy/d*1.15;P.dir=dx<-0.5?-1:dx>0.5?1:P.dir;P.moving=1}}else P.moving=0;
    W.focus={x:W.focus.x+(P.x-W.focus.x)*0.08,y:W.focus.y+(P.y-20-W.focus.y)*0.08};
    const S=ambNow&&ambNow.A0&&ambNow.A0.spots;if(S){const at=n=>S.findIndex(q=>q.s===n&&q.at==='mob:boar');if(i===8)ambNow.next[S.findIndex(q=>q.s==='amb_bc_bird')]=actx.currentTime+0.6;if(i===2)ambNow.next[at('amb_bc_snuffle')]=actx.currentTime+99;if(i===250||i===360)ambNow.next[at('amb_bc_snuffle')]=actx.currentTime+0.1}
    A.dirtT=99;if(i===95||i===200){const o=A.objs.find(o=>o.kind==='earth_pillar'&&o.x===6);A.dirt.push({x:o.x*T+(i>100?10:20),y:(o.y+o.h)*T-11,t:-0.45,big:i>100})}};'''), # earth off the nearest pillar as you pass it (the game drops it every 14-30 s from a pillar in view)
# The Boar boss (Sound lane, Dec 24): wind-up (scrapes, the snort as it locks), the run (hooves), you step aside, he skids.
'bcmiss':('boarcave',260,(170,96),'''let m=G.mobs.find(o=>o.type==='boarboss'&&!o.dead);if(!m)m=spawn({type:'boarboss',x:3.6*T,y:8.1*T,timer:0,mob:null,group:null,lv:[13,13],noRespawn:true});G.mobs.forEach(o=>{if(o!==m)o.dead=true});LOGMOVES();
  m.x=3.6*T;m.y=8.1*T;P.x=8.4*T;P.y=8.1*T;P.dir=-1;m.state='chase';m.threat={p:999,pet:0};m.atk=99;m.bc={ph:'',t:0,cd:0.6};W.focus={x:8*T,y:7.6*T};let dodge=0;
  W.step=i=>{m.atk=99;const S=m.bc;if(S.ph==='wind'&&S.lock&&dodge<14){P.y+=1.3;P.moving=1;dodge++}else P.moving=0;if(S.ph===''&&i>30)S.cd=99;P.target=null};'''),
# ...and charging into the middle pillar: the crash, then dazed.
'bccrash':('boarcave',250,(170,96),'''let m=G.mobs.find(o=>o.type==='boarboss'&&!o.dead);if(!m)m=spawn({type:'boarboss',x:3*T,y:6.75*T,timer:0,mob:null,group:null,lv:[13,13],noRespawn:true});G.mobs.forEach(o=>{if(o!==m)o.dead=true});LOGMOVES();
  m.x=3*T;m.y=6.75*T;P.x=7.7*T;P.y=6.75*T;P.dir=-1;m.state='chase';m.threat={p:999,pet:0};m.atk=99;m.bc={ph:'',t:0,cd:0.6};W.focus={x:6.8*T,y:6.4*T};let dodge=0;
  W.step=i=>{m.atk=99;const S=m.bc;if(S.ph==='wind'&&S.lock&&dodge<14){P.y+=1.4;P.moving=1;dodge++}else P.moving=0;if(S.ph===''&&i>30)S.cd=99;P.target=null};'''),
'orb':('town',75,(64,52),'''const e=A.folk.find(e=>e.folk==='wizard');AMB_FOLK.wizard[0].p=1;P.x=e.x+26;P.y=e.y+6;W.focus={x:e.x,y:e.y-14};'''),
}
# Owner (Dec 14 14:52): with every sound in the area mixed in he couldn't tell which one to judge. So each clip is also
# rendered with ONLY its own sound(s) ("solo"), and the takes swap one sound for another on the same pictures.
KEEP={'croak':['crit_frog'],'belltoll':['amb_gy_bell'],'dendrip':['amb_rt_drip'],'dirt':['amb_rt_trickle','amb_rt_clod'],'flood':['amb_d1_drip'],'sparks':['spark_pop'],'deer':['crit_hoof','crit_brush','amb_ww_twig'],
  'horses':['crit_clop','amb_tw_horse'],'king':['king_pop','king_seat'],'splash':['splash_in'],'orb':['orb_twinkle'],'eye':['chant_a'],'marsh':['crit_bubble'],'marshwalk':['crit_bubble'],'creek':['brook_d'],'fish':['fish_out','amb_ch_plop'],'toll':['boss_toll'],'howl':['gf_howl'],'boar':['boar_hoof','boar_ram'],'gnaw':['gnaw_squeal'],'kbone':['bone_fly','bone_hit'],'krip':['king_rip','king_bats'],'kdeath':['king_crumble','king_sword','king_crown'],'wail':['bride_wail','dead_rise'],'kvoice':['notice_king','attack_king','hurt'],'grasp':['prior_grasp'],'wake':['candle_wake'],'ash':['ash_bolt'],'shade':['shadow_bolt'],'mend':['mob_mend'],'brand':['brand_lit','brand_burst'],'ring':['brand_lit','ring_burst'],'pgone':['prior_gone'],'bgone':['bell_gone','boss_toll'],'bcmiss':['bb_scrape','bb_snort','boar_hoof','bb_skid'],'bccrash':['bb_scrape','bb_snort','boar_hoof','bb_crash','bb_huff']}  # takes swap chant_a for the round's takes
# a list instead of a swap = keep only these sounds
TAKES={'flood':{'a':{'amb_d1_drip':'d1drip_a'},'b':{'amb_d1_drip':'d1drip_b'},'c':{'amb_d1_drip':'d1drip_c'}},
  'splash':{'a':{'splash_in':'splash_a'},'b':{'splash_in':'splash_b'},'c':{'splash_in':'splash_c'}},
  'eye':{'lead':{'chant_a':'chant_ac1l'}}}
# the most open ground near the middle of the area: fewest blocked spots and tall things around a strip x-60..x+170
CLEAR='''const LOGMOVES=()=>{['gf_howl','boar_hoof','boar_ram','gnaw_squeal','king_crumble','king_sword','king_crown','bone_fly','bone_hit','king_rip','king_bats','bride_wail','dead_rise','prior_grasp','candle_wake','ash_bolt','shadow_bolt','mob_mend','brand_lit','brand_burst','ring_burst','prior_gone','bell_gone','bb_scrape','bb_snort','bb_skid','bb_crash','bb_huff'].forEach(n=>AMB_SOUNDS[n]=SOUNDS[n]);sfxMove=(n,m,p)=>{const D=sndSpace(m.x,m.y,MOB_SFX_FAR*2,3,0.4);ambPlay(actx,anoise,arev,ambBus(),n,actx.currentTime,SFX_BASE*0.8/0.7*D.k,D.pan||0,0,p||1)}};
const clearSpot=(A)=>{let b=null;for(let ty=6;ty<A.h-8;ty++)for(let tx=6;tx<A.w-12;tx++){const x=tx*T,y=ty*T;if(blocked(x,y))continue;let n=0;for(let k=-56;k<=150;k+=8)for(let q=-36;q<=72;q+=8)if(blocked(x+k,y+q))n+=q>-14&&q<14&&k>-10&&k<116?20:1;
  for(const o of A.objs||[])if(o.x*T<x+150&&(o.x+(o.w||1))*T>x-56&&o.y*T<y+60&&(o.y+(o.h||1))*T>y-50)n+=3;if(!b||n<b.n)b={n,x,y}}return b};'''
async def film(pg,scene):
  await pg.set_viewport_size({'width':640 if scene in('howl','boar','gnaw','kbone','krip','kdeath','wail','kvoice','grasp','wake','ash','shade','mend','brand','ring','pgone','bgone','bcmiss','bccrash') else 390,'height':844})
  zone,n,box,setup=SC[scene]
  await pg.evaluate("z=>{__game.enterZone(z)}",zone);await pg.wait_for_timeout(1200)
  js='''async()=>{const G=__game,P=G.player,A=curArea(),W={};areaCritters(A);simState.busy=true;sfxOn=()=>true;audioWake();
    for(const k in AMB_CRITTER)AMB_CRITTER[k].max=99; // the live caps count real seconds; filming steps faster than that
    '''+CLEAR+setup+'''
    const LOG=[];let FR=0;const real=ambPlay;const T0=actx.currentTime+1;Object.defineProperty(actx,'currentTime',{configurable:true,get:()=>T0+FR/30}); // scenery sounds keep game time, not real time
    ambPlay=function(ctx,nb,rv,out,name,t,vol,pan,far,pitch){if(ctx===actx){LOG.push({f:FR,d:Math.max(0,t-ctx.currentTime),name,vol,pan,far,pitch});return 0.5}return real.apply(this,arguments)};
    const cv=document.querySelector('canvas'),[bw,bh]=['''+str(box[0])+''','''+str(box[1])+'''],tmp=document.createElement('canvas'),out=[],dt=1/30;
    for(let j=0;j<8;j++){FR=-1;time+=dt;update(dt)}LOG.length=0;
    for(let i=0;i<'''+str(n)+''';i++){FR=i;P.hp=P.maxhp;if(W.step)W.step(i);if(W.king){W.king.state='idle';W.king.threat=null}time+=dt;update(dt);render();
      const sx=Math.round((W.focus.x-bw/2-camX)*S),sy=Math.round((W.focus.y-bh/2-camY)*S);tmp.width=bw*S;tmp.height=bh*S;
      const g=tmp.getContext('2d');g.imageSmoothingEnabled=false;g.drawImage(cv,sx,sy,bw*S,bh*S,0,0,bw*S,bh*S);out.push(tmp.toDataURL())}
    if(W.undo)W.undo();ambPlay=real;delete actx.currentTime;
    const variants=VARS,outs={};
    for(const [tag,keep,swap] of variants){
      const dur='''+str(n)+'''/30+1.2,oc=new OfflineAudioContext(2,Math.ceil(44100*dur),44100),b=sfxBuild(oc);
      LOG.forEach(e=>{if(keep&&keep.indexOf(e.name)<0)return;const nm=swap&&swap[e.name]||e.name;real(oc,b.nb,b.rv,b.m,nm,e.f/30+e.d,e.vol,e.pan,e.far,e.pitch)});
      const buf=await oc.startRendering(),k=(typeof SFX_MASTER!=='undefined'?SFX_MASTER:1)*0.7;
      const L=buf.getChannelData(0),R=buf.getChannelData(1),pcm=new Int16Array(L.length*2);
      for(let i=0;i<L.length;i++){const l=Math.tanh(L[i]*k),r=Math.tanh(R[i]*k);pcm[2*i]=l*32767;pcm[2*i+1]=r*32767}
      let s='';const u=new Uint8Array(pcm.buffer);for(let i=0;i<u.length;i+=32768)s+=String.fromCharCode.apply(null,u.subarray(i,i+32768));outs[tag]=btoa(s)}
    return {pcms:outs,dbg:JSON.stringify({k:ambNow&&ambNow.key,w:ambNow&&ambNow.wait,st:actx.state,nx:ambNow&&ambNow.next,ct:actx.currentTime}),frames:out,S:S,log:LOG.map(e=>e.f+':'+e.name)}}'''
  import json
  vars_=[['full',None,None],['solo',KEEP.get(scene),None]]+[[t,sw,None] if isinstance(sw,list) else [t,KEEP.get(scene),sw] for t,sw in TAKES.get(scene,{}).items()]
  js=js.replace('VARS',json.dumps(vars_))
  r=await pg.evaluate(js)
  d='/tmp/fs_'+scene;os.makedirs(d,exist_ok=True)
  m=max(1,round(4/r['S']))
  for i,f in enumerate(r['frames']):
    im=Image.open(io.BytesIO(base64.b64decode(f.split(',')[1]))).convert('RGB');im=im.resize((im.width*m,im.height*m),Image.NEAREST);im.save(f'{d}/{i:04d}.png')
  for tag,pcm in r['pcms'].items():
    with wave.open(d+'/a.wav','wb') as w:
      w.setnchannels(2);w.setsampwidth(2);w.setframerate(44100);w.writeframes(base64.b64decode(pcm))
    dst=f'{OUT}/v{VER}-snd-{scene}'+('' if tag=='full' else '-'+tag)+'.mp4'
    subprocess.run(['ffmpeg','-y','-loglevel','error','-framerate','30','-i',d+'/%04d.png','-i',d+'/a.wav','-c:v','libx264','-preset','veryfast','-crf','16',
      '-pix_fmt','yuv420p','-vf','pad=ceil(iw/2)*2:ceil(ih/2)*2','-c:a','aac','-b:a','128k','-shortest','-movflags','+faststart',dst],check=True)
  print(scene,len(r['frames']),'frames; sounds:',' '.join(r['log'])[:400])
async def main(scenes):
  async with async_playwright() as p:
    b=await p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
    pg=await b.new_page(viewport={'width':390,'height':844})
    errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    await pg.goto('file://'+ROOT+'/index.html?debug&film&level=20')
    await pg.wait_for_timeout(1500)
    await pg.add_script_tag(path=ROOT+'/js/data/move_takes.js') # takes not in the game yet
    try: await pg.click('text=Play',timeout=2000)
    except Exception: pass
    await pg.wait_for_timeout(1500)
    for s in scenes:
      try: await film(pg,s)
      except Exception as e: print('FAIL',s,str(e)[:300])
    print('errors',errs[:5]);await b.close()
asyncio.run(main(list(SC) if sys.argv[1:]==['all'] else sys.argv[1:]))
