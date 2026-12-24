// The crypt's own bats (CBATS, Dec 23; owner yes Dec 14: "small, fast, hit hard/decently, flutter in, purple eyes"). A PREVIEW: only with
// ?cryptbats=1. Without it the monster doesn't exist (no TYPES.cbat, no spawns) and nothing here runs.
// They hang asleep under a wall top (the map's lying=N: they wake when someone comes within N tiles, or their pack is pulled), drop
// awake, weave in, bite and flit off a step before the next bite. Pictures: js/data/cryptbats.js (tools/cryptbats/draw.py).
'use strict';
const CBATS_ON=/[?&]cryptbats=1/.test(location.search);
// flit:1 = everything in this file (the King's bats are swoop:1 and stay as they are). atkX: bites this many times slower than a
// normal swing. Numbers (level 6): 51 health (a crypt rat 170), a 15 bite (rat 11.5) every 4 s (rat 2 s).
// XP and loot are a normal monster's; toughness() counts the slow bites, so one pays half a standard kill.
if(CBATS_ON){
  TYPES.cbat={name:'a crypt bat',img:'cbat',reach:14,lunge:0,death:'flip',shadow:3,lv:[6,7],hp:15,hpl:6,dmg:3.6,dmgl:1.9,spd:44,aggro:48,armor:0,flit:1,atkX:2};
  AREA_MOBS.crypt_bat='cbat';JUNK.cbat='batwing';PORTRAITS.cbat=PORTRAITS.kbat;MOB_SFX.cbat={fam:'rat',p:1.45,v:0.7}} // voice: a small high squeak until Sound makes theirs
// The three roosts, in map-file words: move these lines into js/data/maps/crypt.js when it goes live. Each hangs on a wall that faces you.
const CB_THINGS=`
spawn crypt_bat 6 29.7 38 lying=3 group=bats_corridor
spawn crypt_bat 6 30.5 38 lying=3 group=bats_corridor
spawn crypt_bat 6-7 25.1 22 lying=3 group=bats_hall
spawn crypt_bat 6-7 26.2 22 lying=3 group=bats_hall
spawn crypt_bat 6-7 26.8 22 lying=3 group=bats_hall
spawn crypt_bat 6 8.1 22 lying=3 group=bats_ossuary
spawn crypt_bat 6 8.8 22 lying=3 group=bats_ossuary
`;
function cbThings(){return CBATS_ON?CB_THINGS:''}
const CB_EXTRA=[[-14,0],[24,0],[-24,0],[34,0],[-34,0],[44,0]]; // where a bigger group's extra bats hang: along the same wall (js/spawns.js)
const CB={hang:21,fly:15,low:8,wake:0.62,stag:0.14,flap:0.055,off:0.6,ring:[18,14]}; // px: his feet up the wall, his head over the floor flying, and low (stunned, rooted, asleep); seconds: dropping awake, the gap between bats, a wing step, flitting off; the ring he hangs in between bites (inside melee reach)
const cbSide=m=>(m.nid||0)%2?1:-1;

/* ---------- Rules ---------- */
function cbWake(m){m.getUp=m.wake0=CB.wake+((m.nid||0)%3)*CB.stag;m.atk=0.15+((m.nid||0)%3)*0.5;m.cb=null; // one after another
  if(!m.mirror)log(cap(m.def.name)+' drops off the wall!','#ffb37a')}
// In place of walking up and swinging (js/update.js). No dice: which way it veers goes by its number and its bites so far.
function batFlit(m,v,d,dt,spd){const F=m.cb||(m.cb={ph:'in',t:0,s:cbSide(m),a:0,stuck:0});m.atk-=dt;m.walk+=dt;
  if(spd<=0){if(m.atk<=0&&d<=reachOf(m)+4)batBite(m,v,m.def.atkX);return} // rooted: it still bites whoever stands in reach
  const x0=m.x,y0=m.y;
  if(F.ph==='in'){
    if(F.stuck>0||d>26&&!sightClear(m,v)){F.stuck-=dt;pathTo(m,v.x,v.y,spd,dt)} // round a coffin or a corner like anyone else
    else{const ux=(v.x-m.x)/(d||1),uy=(v.y-m.y)/(d||1),w=d>14?Math.sin(m.walk*4.2+(m.nid||0)*2.1)*Math.min(26,d*0.55)*F.s:0; // the curving way in
      moveToward(m,v.x-uy*w,v.y+ux*w,spd*(d<24?1.25:1),dt);if(Math.hypot(m.x-x0,m.y-y0)<spd*dt*0.3&&d>12)F.stuck=0.5}
    if(d<=10){if(m.atk<=0){batBite(m,v,m.def.atkX);F.ph='off';F.t=CB.off;F.s=-F.s;F.a=Math.atan2((m.y-v.y)/CB.ring[1],(m.x-v.x)/CB.ring[0])+F.s*1.1}
      else if(m.atk>0.4)F.ph='hang',F.a=Math.atan2(m.y-v.y,m.x-v.x)}}
  else{F.t-=dt;if(F.ph==='off'&&F.t<=0)F.ph='hang';if(F.ph==='hang')F.a+=F.s*1.5*dt; // hangs in the air round you, slowly circling
    const r=F.ph==='off'?1.15:1+0.15*Math.sin(m.walk*2.3+(m.nid||0));
    moveToward(m,v.x+Math.cos(F.a)*CB.ring[0]*r,v.y+Math.sin(F.a)*CB.ring[1]*r,spd*(F.ph==='off'?1.2:0.8),dt);
    if(m.atk<=0.3||d>34)F.ph='in'}
  if(Math.abs(v.x-m.x)>1)m.dir=v.x>m.x?1:-1}
// Calm: fly back to its roost and hang up again (a bat with no roost, in the testing grounds, just flutters about).
function cbIdle(m,dt){m.cb=null;if(!m.sp.lying||m.mirror){mobStroll(m,dt);return}m.walk+=dt;
  if(pathTo(m,m.hx,m.hy,m.def.spd*0.7,dt)||Math.hypot(m.x-m.hx,m.y-m.hy)<3){m.x=m.hx;m.y=m.hy;m.lying=m.sp.lying}}

/* ---------- Looks ---------- */
const CBI={};
if(CBATS_ON){const D=CRYPTBATS;Object.keys(D.f).forEach(n=>{const F=D.f[n];CBI[n]={im:mk(F.r,D.pal),ax:F.ax,ay:F.ay,e:F.e}});
  IMG.cbat=IMG.kbat; // the box a tap picks it by, its portrait
  MOB_DEATH_IMG.cbat={t:D.death.t,hold:D.death.hold,fade:D.death.fade,f:D.death.f.map(p=>({im:mk(p.rows,D.pal),ax:p.ax,by:p.by}))}}
// n at x, y (its skull; its feet when hanging), l: facing left. Its eyes are kept for cbLit, over the dark.
function cbPut(m,n,x,y,l){const F=CBI[n],w=F.im.w;lx.drawImage(l?F.im.f:F.im.c,x-(l?w-1-F.ax:F.ax),y-F.ay);m._ce=F.e.length?F.e.map(e=>[x+(l?-e[0]:e[0]),y+e[1]]):null;m._cz=time}
function cbLit(){if(!CBATS_ON)return;lx.fillStyle='#d8b8ff';for(const m of mobs)if(m.def.flit&&!m.dead&&m._ce&&m._cz===time)m._ce.forEach(e=>lx.fillRect(e[0],e[1],1,1))}
// Asleep under the wall top, or dropping awake: eyes open, wings part, he lets go, falls head first and catches himself.
function cbHang(m){const x=Math.round(m.x),y=Math.round(m.y);m._nsh=CB.hang+2;
  const br=()=>(time*0.42+(m.nid||0)*0.37)%1<0.45?'sleep2':'sleep';
  if(m.lying){cbPut(m,br(),x,y-CB.hang);return true}
  const e=(m.wake0||CB.wake)-m.getUp-((m.wake0||CB.wake)-CB.wake),W=CB.wake;
  if(e<0)cbPut(m,br(),x,y-CB.hang);else if(e<0.2)cbPut(m,'wake1',x,y-CB.hang);else if(e<0.3)cbPut(m,'wake2',x,y-CB.hang+1);
  else{const p=Math.min(1,(e-0.3)/(W-0.3)),h=p<0.5?12-7*(p/0.5):5+(CB.fly-5)*((p-0.5)/0.5);shadow(m.x,m.y,3);cbPut(m,p<0.45?'s_dive':p<0.75?'s_down':'s_flat',x,Math.round(y-h))}
  return true}
// Flying. Faces the way it goes; close to its target, it faces that (so it never bites tail first).
function cbDraw(m){const dt=Math.min(0.1,Math.max(0,time-(m._ct||time)));m._ct=time;
  if(m._cx!=null&&dt>0){const k=Math.min(1,dt*9);m._vx=(m._vx||0)*(1-k)+(m.x-m._cx)/dt*k;m._vy=(m._vy||0)*(1-k)+(m.y-m._cy)/dt*k}m._cx=m.x;m._cy=m.y;
  if(m.hp<(m._chp==null?m.hp:m._chp)-m.maxhp*0.04)m._cht=time;m._chp=m.hp;
  const bite=m.swT>0,out=m.stun>0||m.mez>0,low=out||m.root>0,F=m.cb;let ax=m._vx||0,ay=m._vy||0;
  if(bite){ax=m.swx;ay=m.swy}else if(m.state==='chase'&&F&&F.ph!=='in'&&!m.mirror){const v=victim(m);if(v){ax=v.x-m.x;ay=v.y-m.y}}
  if(Math.hypot(ax,ay)>(bite?0:4)&&(bite||!(time-(m._cvt||-9)<0.18))){const w=Math.abs(ax)>Math.abs(ay)*1.1?'e':ay<0?'n':'s';if(w!==m._cv||(ax<0)!==m._cl){m._cv=w;m._cl=ax<0;m._cvt=time}}
  const w=m._cv||'s',l=w==='e'&&!!m._cl,ht=time-(m._cht==null?-9:m._cht),st=Math.floor((time+(m.nid||0)*0.13)/(out?CB.flap*2.2:CB.flap));
  m._lift=(m._lift==null?CB.fly:m._lift)+((low?CB.low:CB.fly)-(m._lift==null?CB.fly:m._lift))*Math.min(1,dt*8);
  let n=w+'_'+K8_CYCLE[st%6],x=Math.round(m.x),y=Math.round(m.y-m._lift)+Math.round(Math.sin(time*5+(m.nid||0)));
  if(bite){const p=1-m.swT/(m.swDur||SWING),o=Math.sin(Math.min(1,p)*Math.PI);n=w==='n'?'n_up':w+'_dive';x+=Math.round(m.swx*3*o);y+=Math.round(6*o)} // down onto you and up again
  else if(ht<0.2){n='hurt';const k=ht<0.07?3:ht<0.14?2:1,q=Math.hypot(m.x-player.x,m.y-player.y)||1;x+=Math.round((m.x-player.x)/q*k);y+=ht<0.14?1:0} // knocked a couple of pixels off its line
  cbPut(m,n,x,y,l);m._nsh=Math.round(m._lift)+7}
