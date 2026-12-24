// The Boar boss (BOAR1; placeholder name, the owner names him later): his pictures in 8 directions and his charge.
// Numbers: option B of docs/specs/BOAR1-fight-math.md (owner, Dec 20 14:32), with all four small rules:
//  (a) he aims every charge at a player, never a pet; (b) a stun, sleep, fear or root during the trot back, the wind-up or
//  the run spends that charge and he tries again BC.retry s later; (c) the cave's boars don't come back while he fights
//  (bcHold, js/update.js); (d) his key, the Curled Tusk, drops 1 in 15 from every thornback boar (KEY_ANY, js/data/items.js).
// How a charge goes: he trots back (if you're close) facing you, paws the ground (follows you, then LOCKED: a dust puff and
// a faint streak on the floor along his lane), runs straight to where you stood + 3 tiles. Hits you = a big hit and he stops
// on you; runs out = skid and stands OPEN (no swings, no moving); his front meets a wall, pillar or boulder after
// BC.minRun px of running = STUNNED. Pictures: js/data/boarboss8.js (tools/boarboss_export.py); every pose is a picture.
// Multiplayer: the host decides every phase and tells the room ('bc', like Malrec's 'mz'); each phone runs the charge itself
// and checks only its own player against it, like the Bellringer's toll. Solo is the same code without the messages.
'use strict';
const BC={first:4,every:9,retry:3, // seconds: first charge, then one every 9 s; a held (stunned/rooted) charge tries again 3 s later
  back:64,backSpd:42,backMax:1.6, // trots back to 4 tiles off you (about 1.5 s) when you're closer than that
  wind:1.2,follow:0.5,            // the wind-up: 0.5 s turning with you, then 0.7 s locked
  spd:120,over:48,minRun:24,      // run: 120 px/s, to where you stood + 3 tiles; a crash only counts after 1.5 tiles
  skid:0.6,open:2,stun:3,         // skid (as drawn: 90+90+120 ms then held 300), then open 2 s; stunned 3 s
  half:14.5,                      // half his 29 px front: the lane he clears
  hitX:65/35.9,roll:[0.9,1.1],    // the charge hit: 65 at level 13 (his swing there is 35.9), a tight roll, scales with groups like his swing
  runMs:60};                      // run frames at 60 ms (drawn at 90): with the dust trail his feet keep up with 120 px/s
// His front on the floor, from his feet point: the snout is ~26 px ahead side-on, ~12 px ahead seen from the front or back
// (the floor is drawn squashed); his body is 29 px wide seen head-on, ~9 px deep on the floor side-on.
const bcFront=(ax,ay)=>Math.hypot(ax*26,ay*12),bcHalf=(ax,ay)=>Math.hypot(ay*BC.half,ax*BC.half*0.6);
const bcS=m=>m.bc||(m.bc={ph:'',t:0,cd:BC.first});

/* ---------- Pictures ---------- */
// Each direction decoded once on first use: stand on its box, the pose's patches laid on top ('.' wipes a pixel).
const BBIMG={};
function bbDir(d){if(BBIMG[d])return BBIMG[d];if(typeof BOARBOSS8==='undefined')return null;const q=BOARBOSS8.v[d];if(!q)return null;
  const pal=Object.assign({},PAL,BOARBOSS8.pal),[bx,by,bw,bh]=q.box,n=q.stand.length;
  const grid=P=>{const g=[];for(let j=0;j<bh;j++)g.push(new Array(bw).fill('.'));
    const put=(y,x,s)=>{const j=y-by;if(j<0||j>=bh)return;for(let i=0;i<s.length;i++){const c=x+i-bx;if(c>=0&&c<bw)g[j][c]=s[i]}};
    q.stand.forEach((r,i)=>put(i-(n-1),0,r));
    (P||[]).forEach(([y,x,s])=>put(y,x,s));return g.map(r=>r.join(''))};
  // His feet point: the middle of the stand's pixels, on its ground row.
  let l=1e9,r=-1;q.stand.forEach(row=>{const a=row.search(/[^.]/);if(a<0)return;l=Math.min(l,a);for(let i=row.length-1;i>=0;i--)if(row[i]!=='.'){r=Math.max(r,i);break}});
  const cx=Math.round((l+r)/2),I={box:[bx-cx,by],stand:mk(grid(null),pal)};
  ['walk','wind','run','skid','open','stunhit','stun','idle'].forEach(k=>{if(q[k])I[k]=q[k].map(P=>mk(grid(P),pal))});
  return BBIMG[d]=I}
const bbMs=k=>BOARBOSS8.ms[k];
// The way he faces. During a charge it's his lane (or you, while he still follows you); otherwise the boss8 rule.
function bcView(m,mmv){const S=m.bc,V=m._b8||(m._b8={d:'s'});
  if(S&&(S.ph==='wind'||S.ph==='back')&&!S.lock){const P=bcFoe(m)||player;V.d=mobDir8(V.d,P.x-m.x,P.y-m.y);return V.d} // trotting back he keeps his eyes on you
  if(S&&S.lock&&S.ph&&S.ph!=='back'){V.d=mobDir8(null,S.ax,S.ay);return V.d}
  return b8View(m,mmv)}
// The picture to draw him with now: {im, box, dx, dy}, drawn by bcPaint.
function bcFrame(m,mmv){if(!m.def.bcharge)return null;const d=bcView(m,mmv),v=bbDir(d);if(!v)return null;
  const S=m.bc||{ph:'',t:0},t=S.t,cyc=(L,ms)=>L[Math.floor(t*1000/ms)%L.length],F=im=>({im:im,box:v.box});
  if(S.ph==='stun')return F(t<bbMs('stunHit')/1000?v.stunhit[0]:v.stun[Math.floor((t-bbMs('stunHit')/1000)*1000/bbMs('stun'))%v.stun.length]);
  if(m.stun>0)return F(v.stun[Math.floor(time*1000/bbMs('stun'))%v.stun.length]); // stunned by a player: the same dazed sway
  if(m.mez>0||m.root>0&&!mmv)return F(v.stand);
  if(S.ph==='open')return F(cyc(v.open,bbMs('open')));
  if(S.ph==='skid'){const k=bbMs('skid');let e=t*1000,i=0;while(i<k.length-1&&e>=k[i]){e-=k[i];i++}return F(v.skid[i])}
  if(S.ph==='run')return F(cyc(v.run,BC.runMs));
  if(S.ph==='wind')return F(cyc(v.wind,bbMs('wind')));
  if(S.ph==='back')return F(v.walk[3-Math.floor(t*1000/bbMs('walk'))%4]); // backing up: the trot played backwards
  if(BOAR2){const g=bgFrame(m,d,v);if(g)return g} // his own tusk gore (js/boar2.js, ?boar2=1)
  if(!BOAR2&&(m.swT>0||(m.near>0&&m.atk>0&&m.atk<0.3))){const a=mobAnim(m),o=F(v.wind[1]);o.dx=a.dx;o.dy=a.dy;return o} // his swing: head down, a lunge at you (looks only)
  if(mmv)return F(v.walk[Math.floor(time*1000/bbMs('walk'))%4]);
  if(v.idle){const I=bbMs('idle'),len=I.reduce((a,b)=>a+b,0),ph=((m.hx||0)*0.37+(m.hy||0)*0.61)*1000;let e=(time*1000+ph)%len,i=0;while(i<I.length-1&&e>=I[i]){e-=I[i];i++}return F(v.idle[i])}
  return F(v.stand)}
function bcPaint(m,F){const x=Math.round(m.x),y=Math.round(m.y+1)-1;shadow(m.x+(F.dx||0),m.y+(F.dy||0),15);
  lx.drawImage(F.im.c,x+F.box[0]+(F.dx||0),y+F.box[1]+(F.dy||0));m._nsh=F.nsh||-F.box[1]-2}
// The faint streak along his locked lane, on the floor under everyone (js/render.js, with the ground rings).
function bcFloor(){mobs.forEach(m=>{const S=m.bc;if(m.dead||!S||S.ph!=='wind'||!S.lock)return;const L=S.L,k=Math.min(1,(S.t-BC.follow)/0.15);
  for(let s=10;s<L;s+=3){const a=0.22*k*(1-s/L*0.7);lx.globalAlpha=a;lx.fillStyle='#c8b89a';lx.fillRect(Math.round(m.x+S.ax*s),Math.round(m.y+S.ay*s),2,1)}
  lx.globalAlpha=1})}
// He dies dazed: the stun stagger in the way he faced, then he fades where he fell (not a reviewed death yet: looks only).
function bcDeath(m){if(BOAR2)return bgDeath(m); // his own death (js/boar2.js)
  const v=bbDir((m._b8&&m._b8.d)||'e');if(!v)return false;const f=[v.stunhit[0]].concat(v.stun),ax=-v.box[0],
    D={t:[0.16,0.3,0.3,0.3,0.3],hold:1.2,fade:1,f:f.map(im=>({im:im,ax:ax,by:v.box[1]+im.h-1}))};
  fxo.push({k:'flip',D:D,x:m.x,y:m.y+1,dir:1,iw:v.stand.w,sr:15,sy:m.y,fl:true,lie:'floor',t:0,life:deathLife(D),type:m.type,z:zoneId});return true}
if(typeof BOARBOSS8!=='undefined'){const v=bbDir('e');if(v){const R=BOARBOSS8.v.e.stand,top=R.findIndex(r=>/[^.]/.test(r));IMG.boarboss=mk(R.slice(top),Object.assign({},PAL,BOARBOSS8.pal))}} // side-on: portraits, the target ring and name height

/* ---------- The charge ---------- */
// Who he charges: the player he's fighting, never a pet or a decoy (rule a). A pet's owner, else you.
function bcFoe(m){const v=victim(m);if(v===player)return player;if(v&&v.net)return v;if(v&&v.rpet&&typeof peers!=='undefined'){const o=peers.get(v.pid);if(o&&!o.dead)return o}return player.dead?null:player}
function bcTell(m,S){if(net.state==='on'&&net.role==='host'&&!m.mirror)netZone({t:'bc',i:m.nid,k:S.ph,x:Math.round(m.x),y:Math.round(m.y),ax:+S.ax.toFixed(3),ay:+S.ay.toFixed(3),L:Math.round(S.L||0),lk:S.lock?1:0})}
function bcGo(m,ph){const S=bcS(m);S.ph=ph;S.t=0;if(ph==='run'){S.ran=0;S.hit=0}if(ph===''||ph==='back'||ph==='wind')S.lock=0;
  if(ph==='stun'){m.stun=BC.stun;S.cd=Math.max(S.cd,BC.stun+2)}bcTell(m,S)} // a crash leaves at least 2 s of hitting him after he wakes
// His front edge at (x, y): any of five points along it in something solid.
function bcSolid(x,y,ax,ay){const F=bcFront(ax,ay),fx=x+ax*F,fy=y+ay*F;
  for(const k of [-1,-0.5,0,0.5,1]){const o=k*BC.half;if(blocked(fx-ay*o,fy+ax*o*0.6))return true}return false} // across the front: x as drawn, y squashed like the floor
// Is someone standing in his path right now: inside his body from just behind his middle to just past his snout.
function bcIn(m,S,p){const rx=p.x-m.x,ry=p.y-m.y,al=rx*S.ax+ry*S.ay,sd=Math.abs(rx*S.ay-ry*S.ax);return al>=-10&&al<=bcFront(S.ax,S.ay)+5&&sd<=bcHalf(S.ax,S.ay)+4}
function bcHitMe(m,S){if(S.hit||player.dead)return false;S.hit=1;
  if(!logMute){sfxMove('boar_ram',m);shake(3,0.3);burst(player.x,player.y-4,'#c8b89a',12)}floatText(m.x,m.y-40,'CHARGE!','#ffb37a',true);
  hurtPlayerNow(m,{x:BC.hitX,roll:BC.roll,noDodge:1,what:'charge'});return true}
// One tick of the run: small steps so a thin pillar can't be skipped over.
function bcRun(m,S,dt,host){let left=BC.spd*dt;
  while(left>0){const s=Math.min(2,left);left-=s;const nx=m.x+S.ax*s,ny=m.y+S.ay*s;
    if(host&&bcSolid(nx,ny,S.ax,S.ay)){if(S.ran>=BC.minRun)bcCrash(m,S);else bcGo(m,'skid');return}
    m.x=nx;m.y=ny;S.ran+=s;if(m.mirror){m.tx=m.x;m.ty=m.y}
    if(!S.hit&&bcIn(m,S,player)&&bcHitMe(m,S)){if(host){m.atk=MOBX.atk;bcGo(m,'')}else S.ph='done';return} // he stops on you
    if(host&&net.state==='on'&&peersHere().some(p=>bcIn(m,S,p))){m.atk=MOBX.atk;bcGo(m,'');return} // ...or on whoever else he ran into (their phone takes the hit)
    if(S.ran>=S.L){if(host)bcGo(m,'skid');else S.ph='done';return}}}
function bcCrash(m,S){bcGo(m,'stun');if(logMute)return;const F=bcFront(S.ax,S.ay);shake(4,0.35); // the crash sound: bcSounds
  burst(m.x+S.ax*F,m.y+S.ay*F-6,'#8a7f70',16,true);floatText(m.x,m.y-40,'STUNNED','#ffd27a',true);log(cap(m.def.name)+' smashes headlong into the rock and staggers, stunned!','#ffd27a')}
// Every tick on every phone, before anything can stop him (js/update.js): his clock, the dust, his hooves; on a guest's copy the
// run itself (from the host's 'bc'), and on the host the held rule (b).
function bcClock(m,dt){const S=m.bc;if(!S)return;S.t+=dt;
  if(S.ph==='stun'&&S.t>=BC.stun&&!m.mirror){S.ph='';S.t=0;bcTell(m,S)}
  const held=m.stun>0||m.mez>0||m.fear>0||m.root>0;
  if(!m.mirror&&held&&(S.ph==='back'||S.ph==='wind'||S.ph==='run')){bcGo(m,'');S.cd=BC.retry;if(!logMute)floatText(m.x,m.y-40,'charge broken','#c8b89a')} // rule b
  if(m.mirror&&S.ph==='run')bcRun(m,S,dt,false);
  m.rush=S.ph==='run';bcSounds(m,S);
  if(!logMute&&S.ph==='run'&&Math.random()<0.8)parts.push({x:m.x-S.ax*14+(Math.random()-0.5)*16,y:m.y-1-S.ay*6+(Math.random()-0.5)*4,vx:-S.ax*10+(Math.random()-0.5)*8,vy:-6-Math.random()*6,t:0,life:0.5+Math.random()*0.3,col:Math.random()<0.5?'#8a7f70':'#6e6458'}); // the dust trail
  if(!logMute&&S.ph==='skid'&&S.t<0.3&&Math.random()<0.6)parts.push({x:m.x+S.ax*10+(Math.random()-0.5)*14,y:m.y-1,vx:S.ax*14,vy:-8,t:0,life:0.5,col:'#8a7f70'})}
// His sounds (Sound lane, Dec 24), on every phone from what this phone shows: the phase and the picture's frame, so each
// sound lands on the frame you see. Wind-up: a scrape each time the wind-up shows his hoof dragged back (frame 1, twice in
// 1.2 s); the snort as the lane locks; run: a heavy hoofbeat on run frames 0 and 2 (each stride's two footfalls), the
// boar's hoof pitched down; skid: dirt sliding as he pulls up; crash: the thud and falling stones on the frame he hits;
// stunned: a dazed huff on the sway's first two swings. A hit on you is the ram (bcHitMe), as before.
const BB_HOOF=0.8; // his hooves: the thornback's hoof, this much lower (bigger, heavier)
function bcSounds(m,S){const ph=S.ph,was=S._sp,lk=S.lock&&ph==='wind';S._sp=ph;
  const fr=(ms,n)=>Math.floor(S.t*1000/ms)%n,last=S._sf;let f=-1;
  if(ph==='wind')f=fr(bbMs('wind'),2);else if(ph==='run')f=fr(BC.runMs,4);else if(ph==='stun'){const h=bbMs('stunHit')/1000;f=S.t<h?-2:Math.floor((S.t-h)*1000/bbMs('stun'))%4}
  S._sf=f;const on=k=>f===k&&(last!==k||ph!==was);
  if(lk&&!S._lk)sfxMove('bb_snort',m);S._lk=lk?1:0;
  if(logMute||m.dead)return;
  if(ph==='wind'&&on(1))sfxMove('bb_scrape',m,0.94+Math.random()*0.12);
  if(ph==='run'&&(on(0)||on(2)))sfxMove('boar_hoof',m,BB_HOOF*(f?1.06:0.96));
  if(ph==='skid'&&was!=='skid')sfxMove('bb_skid',m);
  if(ph==='stun'&&was!=='stun')sfxMove('bb_crash',m);
  if(ph==='stun'&&on(1)&&S.t<2.4)sfxMove('bb_huff',m,0.96+Math.random()*0.08)}
// His think in a fight (the host, or solo). true = he's busy with his charge: nothing else happens this tick.
function bcThink(m,dt,spd){const S=bcS(m),P=bcFoe(m);S.cd-=dt; // the 9 s clock runs from one charge's start to the next (owner: "a charge every 9 s")
  if(S.ph===''){if(S.cd>0||spd<=0||!P)return false;S.cd=BC.every;S.ax=0;S.ay=0;bcGo(m,dist(m,P)<BC.back-4?'back':'wind');return true}
  if(S.ph==='back'){if(!P){bcGo(m,'');return false}const dx=m.x-P.x,dy=m.y-P.y,d=Math.hypot(dx,dy)||1,ox=m.x,oy=m.y;
    moveToward(m,P.x+dx/d*(BC.back+4),P.y+dy/d*(BC.back+4),BC.backSpd,dt);S.stuck=Math.hypot(m.x-ox,m.y-oy)<BC.backSpd*dt*0.3?(S.stuck||0)+dt:0;
    if(d>=BC.back||S.t>=BC.backMax||S.stuck>0.25)bcGo(m,'wind');return true}
  if(S.ph==='wind'){if(!S.lock){if(P){const dx=P.x-m.x,dy=P.y-m.y,d=Math.hypot(dx,dy)||1;S.ax=dx/d;S.ay=dy/d;S.L=d+BC.over}m.dir=S.ax<0?-1:1;
      if(S.t>=BC.follow){S.lock=1;bcTell(m,S);if(!logMute)burst(m.x-S.ax*8,m.y-2,'#8a7f70',10,true)
        log(cap(m.def.name)+' paws the ground and lowers his tusks. Get out of his path!','#ffb37a')}}
    if(S.t>=BC.wind)bcGo(m,'run');return true}
  if(S.ph==='run'){bcRun(m,S,dt,true);return S.ph!==''}
  if(S.ph==='skid'){if(S.t<0.3){const s=BC.spd*0.25*(1-S.t/0.3)*dt,nx=m.x+S.ax*s,ny=m.y+S.ay*s;if(!bcSolid(nx,ny,S.ax,S.ay)){m.x=nx;m.y=ny}}
    if(S.t>=BC.skid){bcGo(m,'open');if(!logMute)log(cap(m.def.name)+' skids to a stop, winded. Hit him now!','#7dffa6')}return true}
  if(S.ph==='open'){if(S.t>=BC.open)bcGo(m,'');return true}
  if(S.ph==='stun')return true;
  S.ph='';return false}
// A guest: the host says what he's doing; this phone plays it (and runs the run for its own player).
function bcMsg(m,d){const S=bcS(m),k=String(d.k||'');S.t=k==='wind'&&d.lk?BC.follow:0; // the lock comes mid wind-up
  S.ax=+d.ax||0;S.ay=+d.ay||0;S.L=+d.L||0;S.lock=d.lk?1:0;
  if(k==='run'){S.ran=0;S.hit=0;m.x=m.tx=+d.x||m.x;m.y=m.ty=+d.y||m.y}
  if(k==='stun'){m.stun=BC.stun;if(!logMute){burst(m.x+S.ax*12,m.y-6,'#8a7f70',16,true);floatText(m.x,m.y-40,'STUNNED','#ffd27a',true)}}
  S.ph=k==='done'?'':k}
// Rule c: the cave's boars wait while he fights (their clock keeps running, so they come back right after).
const bcHold=sp=>sp.type==='boar'&&mobs.some(m=>!m.dead&&m.def.bcharge&&m.state==='chase');
// The sim's player (js/sim.js B.counter): once his lane is locked, or he's running, step sideways out of it, to the side with room.
function bcDodge(){const m=mobs.find(x=>!x.dead&&x.bc&&((x.bc.ph==='wind'&&x.bc.lock)||x.bc.ph==='run'));if(!m)return false;const S=m.bc;
  const rx=player.x-m.x,ry=player.y-m.y,sd=rx*S.ay-ry*S.ax,need=bcHalf(S.ax,S.ay)+10;if(Math.abs(sd)>need)return false;
  const al=rx*S.ax+ry*S.ay;if(al<-10&&S.ph==='run')return false; // he's already past you
  const sg=sd>=0?1:-1,go=g=>{const x=player.x+S.ay*g*(need-Math.abs(sd)+6),y=player.y-S.ax*g*(need-Math.abs(sd)+6);return blocked(x,y)?null:{x:x,y:y}};
  const p=go(sg)||go(-sg);if(!p)return false;player.sit=false;player.cast=null;player.tx=p.x;player.ty=p.y;return true}
