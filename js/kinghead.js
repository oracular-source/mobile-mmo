// The Skeleton King's head-off, bats-out move: how it looks (v0.278, Art card K; pictures from js/data/king_fx.js).
'use strict';
// Looks only: the rules (when it starts, the bats as real mobs, his death) are in js/world.js (kingHeadTick, batSwoop,
// kingDeathBats). This file never calls rng() and never moves anything the rules use.
// Beats (KING_FX.king.t): the tell (he lets go of his sword, grips his skull, light leaks between his ribs, he shudders),
// the rip (skull lifted, up overhead, down into his left hand), bats pour out of the open neck. Then he fights on headless,
// holding his head up high in his left hand (owner, v0.270 review). When he dies, any bats still alive fly back into his
// neck, he raises his sword, then crumbles into his cape: sword and crown left in front (kingEnd*, started from animDeath in js/anim.js).
// ?kinghead=0: his old half-health skeleton call instead, to compare.
const KINGHEAD_OLD=/[?&]kinghead=0\b/.test(location.search);
let KH_IMG=null;
function khImgs(){if(KH_IMG)return KH_IMG;const K=KING_FX.king,B=KING_FX.bat;KH_IMG={k:{},bat:{},eyes:{}};
  Object.keys(K.f).forEach(n=>{const f=K.f[n];KH_IMG.k[n]={im:mk(f.rows,K.pal),ax:f.ax,by:f.by}});
  Object.keys(B.eyes).forEach(e=>{const p=Object.assign({},B.pal,{e:B.eyes[e]});KH_IMG.bat[e]={};Object.keys(B.f).forEach(n=>{KH_IMG.bat[e][n]=mk(B.f[n],p)})});
  Object.keys(B.f).forEach(n=>{const L=[];B.f[n].forEach((r,y)=>{for(let x=0;x<r.length;x++)if(r[x]==='e')L.push([x,y])});KH_IMG.eyes[n]=L}); // where its eyes are, to glow them over the dark
  return KH_IMG}
// The bat mob's picture for everything that asks IMG for a size (tap-targeting, the name, the cast bar): the bat at the
// top of a box as tall as it flies, so a tap on the bat itself picks it.
const KH_LIFT=11,KH_BURST=0.35,KH_STAGGER=0.06; // bats fly this many pixels above the floor (their shadow stays on it); seconds each takes to burst out of his neck; gap between bats
IMG.kbat=(()=>{const B=KING_FX.bat,r=B.f.mid.slice();for(let i=0;i<KH_LIFT;i++)r.push('.'.repeat(r[0].length));return mk(r,Object.assign({},B.pal,{e:B.eyes.swarm}))})();
// Seconds into the move: rip = the tell ends (skull comes off), born = the first bat leaves his neck.
function khT(){const K=KING_FX.king.t,rip=K.tell[0]+K.tell[1];return{rip:rip,born:rip+K.rip[0]+0.03,out:rip+K.rip[0]+K.rip[1]+K.rip[2]}}
// Seconds the move has been playing: the rules' own clock on your phone (js/world.js kingHeadTick), the same clock run
// from the host's word on a guest's copy.
function khE(m){return m.kh?m.kh.e:0}
// Where his open neck is (row 8, column 11 of the 24 x 29 picture): bats leave and come back through it.
function khNeck(m){return{x:Math.round(m.x)+(m.dir<0?0:-1),y:Math.round(m.y)+1-29+8}}
// The same spot for drawing: in his 8 directions the neck is over his middle whichever way he's turned (M8).
function khNeckD(m){const N=khNeck(m);if(DIR_IMG.boss1h)N.x=Math.round(m.x);return N}
// The King's picture this frame while the move plays, or null (his normal picture). Called from render.js.
function kingHeadFrame(m){if(!m.kh)return null;
  const F=khImgs().k,K=KING_FX.king.t,e=khE(m);m.pfL=0;
  if(e<K.tell[0])return F.tell1;
  if(e<K.tell[0]+K.tell[1]){const g=e-K.tell[0];return g<0.3?F.tell2:Math.floor(g*14)%2?F.tell3:F.tell4} // grips, then shudders faster than a walk
  let t=K.tell[0]+K.tell[1];for(let i=0;i<3;i++){t+=K.rip[i];if(e<t)return F['rip'+(i+1)]}
  return khHeadless(m,F)}
// Headless: his own swings and walk, the head held up high in his left hand.
function khHeadless(m,F){const P=MOB_POSE_IMG.boss1,pf=poseFrame(m);
  if(pf===P.wind)return F.hwind;if(pf===P.smear)return F.hsmear;if(pf===P.hit)return F.hhit;if(pf===P.rec)return F.hrec;m.pfL=0;
  const mv=m.state!=='idle'&&!(m.near>0)&&!(m.root>0)&&!(m.casting);if(mv&&Math.floor(m.walk*4)%2)return F.carrystep;
  return Math.floor(time*6)%3?F.carry:F.carry2}
// A bat mob (render.js): flapping, flying KH_LIFT above its shadow; for its first moment it bursts up out of his neck.
function kbatDraw(m){if(K8B){k8BatDraw(m);return}const I=khImgs(),B=KING_FX.bat;if(m._t0==null)m._t0=time;
  const n=B.cycle[Math.floor((time+(m.nid||0)*0.13)/B.t)%B.cycle.length],im=I.bat.swarm[n],an=mobAnim(m),
    up=Math.max(0,1-(time-m._t0)/KH_BURST)*14,bob=Math.round(Math.sin(time*5+(m.nid||0))*1),
    x=Math.round(m.x+an.dx)-(im.w>>1),y=Math.round(m.y+an.dy)-KH_LIFT-im.h-Math.round(up)+bob;
  m._bx=x;m._by=y;m._bn=n;
  if(up<4){lx.globalAlpha=0.4;lx.fillStyle='#000';lx.fillRect(Math.round(m.x)-2,Math.round(m.y),5,1);lx.globalAlpha=1} // its shadow on the floor
  lx.drawImage(im.c,x,y)}
// Over the dark (lit 1): the bats' eyes, the violet light leaking from his ribs during the tell and from his open neck.
// lit 0: nothing for now (kept so render.js can call both).
function kingHeadDraw(lit){if(!lit)return;if(KING2){k8Lit();return}const I=khImgs(),B=KING_FX.bat;
  for(let j=0;j<mobs.length;j++){const m=mobs[j];if(m.dead)continue;
    if(m.def.swoop&&m._bn){lx.fillStyle=B.eyes.swarm;I.eyes[m._bn].forEach(([ex,ey])=>lx.fillRect(m._bx+ex,m._by+ey,1,1));continue}
    if(!m.kh)continue;const e=khE(m),T=khT(),N=khNeckD(m);
    if(e<T.rip){const p=e/T.rip;lx.globalAlpha=(0.08+0.22*p)*(0.7+0.3*Math.sin(e*18));lx.fillStyle='#9a6aff';lx.fillRect(Math.round(m.x)-(DIR_IMG.boss1h?5:6),Math.round(m.y)-15,11,9);lx.globalAlpha=1} // the ribs light up, brighter as the rip nears
    else{lx.globalAlpha=0.25+0.15*Math.sin(e*9);lx.fillStyle='#b48cff';lx.fillRect(N.x-1,N.y-1,3,3);lx.globalAlpha=1; // the open neck glows
      if(Math.random()<0.25*fk)parts.push({x:N.x+fr(-1,1),y:N.y-1,vx:fr(-3,3),vy:-12,t:0,life:0.45,col:Math.random()<0.5?'#9a6aff':'#5a3f8a'})}}
  fxo.forEach(f=>{if(f.k!=='kingend'||f.t>=f.on0)return;const N=khNeckD(f); // the neck still glows while the bats come home
    lx.globalAlpha=0.3;lx.fillStyle='#b48cff';lx.fillRect(N.x-1,N.y-1,3,3);lx.globalAlpha=1;
    kingEndBats(f,(b,x,y,n)=>{lx.fillStyle=B.eyes.swarm;I.eyes[n].forEach(([ex,ey])=>lx.fillRect(x+ex,y+ey,1,1))})})}

/* ---------- His death (owner, Nov 30, take 2): bats home, sword raised, then he crumbles ---------- */
// back: where each living bat was when he died (js/world.js kingDeathBats). They fly back into his neck one after another,
// speeding up (KH_BACK each, KH_STAGGER apart), with a puff as each goes in (owner: "it looks cool", kept). He raises his
// sword straight up over his head the moment he dies and holds it while they come home (hraise; no sweep, owner), and crumbles: his cape slumps and pools on
// the floor (crumble1-2) into a heap of cape with his bones on it (pile). The sword falls straight down from his hand and
// lies on the floor in front; the head falls straight down a beat later and the skull breaks up where it lands, cracking,
// then slumping into bone dust a step at a time (skull0-9), until only his crown sits on a little heap of dust.
// No bats left: he raises the sword at once. Looks only; the rules killed him already.
const KH_BACK=0.45,KH_RAISE=0.45,KH_G=320,KH_HEAD_HANG=0.12,KH_LIE=4,KH_FRONT=3, // sword held up this long; the head's beat in the air; how long the remains lie; sword and skull rest this far in front of the pile
  KH_SLUMP=[['crumble1',0.07],['crumble2',0.09]],KH_SKULL=[0.1,0.14,0.09,0.09,0.09,0.09,0.09,0.09,0.09,0.09]; // seconds per cape step and per skull step (skull0 whole, skull1 cracked, then 8 crumbling steps)
const KH_SETTLE=0.9; // seconds from the crumble until his bones and sword have gone quiet (the loot sound waits for it, js/audio.js)
function kingEndStart(m){const back=(m.kh&&m.kh.back)||[],tb=back.length?KH_BACK+(back.length-1)*KH_STAGGER+0.1:0.05,tc=tb+KH_RAISE; // tc: the moment he crumbles
  fxo.push({k:'kingend',x:m.x,y:m.y,dir:m.dir||1,def:m.def,back:back.map((b,i)=>({x:b.x,y:b.y,i:i,in:0})),t:0,on0:tb,tc:tc,life:tc+KH_LIE})}
function kingEndBats(f,fn){const N=khNeckD(f),B=KING_FX.bat;
  f.back.forEach(b=>{const s=f.t-b.i*KH_STAGGER;if(s<0){draw(b.x,b.y-KH_LIFT);return}const u=Math.min(1,s/KH_BACK);if(u>=1)return;const k=u*u;
    draw(b.x+(N.x-b.x)*k+Math.sin(u*Math.PI)*(b.i%2?6:-6),(b.y-KH_LIFT)+(N.y-(b.y-KH_LIFT))*k-Math.sin(u*Math.PI)*8)});
  function draw(x,y){const n=B.cycle[Math.floor(time/B.t)%B.cycle.length],im=khImgs().bat.swarm[n];fn(null,Math.round(x)-(im.w>>1),Math.round(y)-im.h,n)}}
// A falling piece (sword or head) dropping straight down from where he held it: landed once it has fallen its height.
function khFall(D,u){const h=Math.max(1,-D.bot);return{down:0.5*KH_G*u*u>=h,oy:Math.min(h,0.5*KH_G*u*u)}}
function kingEndTick(f){const N=khNeckD(f),D=KING_FX.king.death;
  f.back.forEach(b=>{if(!b.in&&f.t-b.i*KH_STAGGER>=KH_BACK){b.in=1;fxBits(N.x,N.y,['#9a6aff','#2a2034','#b48cff'],4,10,2,0.5)}}); // a puff as each one goes back in
  if(f.t<f.tc)return;const u=f.t-f.tc;
  if(!f.fell){f.fell=1;sfxMove('king_crumble',f);fxBits(f.x,f.y-8,['#e4dccb','#bdb39c','#857b69'],8,24,10,0.7);fxBits(f.x,f.y,['#6e6458','#8a7f70','#3d2a63'],8,18,4,0.9)} // bone chips and dust as he caves in
  if(!f.swDown&&khFall(D.sw,u).down){f.swDown=1;sfxMove('king_sword',f);fxBits(f.x+D.sw.cx*f.dir,f.y+KH_FRONT,['#c4c6cc','#f4f4f0','#9a9ca4'],5,16,6,0.5)} // a clink of steel as it hits the floor
  const hu=u-KH_HEAD_HANG;if(hu<0||!khFall(D.sk,hu).down)return;
  if(f.sk0==null)f.sk0=f.t;
  // the skull touches the floor: from here it breaks up a step at a time, a puff of bone dust each step
  const x=f.x+D.sk.cx*f.dir,st=khSkullStep(f.t-f.sk0);if(st>(f.skSt==null?-1:f.skSt)){f.skSt=st;
    if(st>=1)fxBits(x,f.y+KH_FRONT-2,st===1?['#e4dccb','#bdb39c']:['#e4dccb','#bdb39c','#857b69','#cfc6ae','#6e6458'],st===1?3:5,st===1?8:12,st===1?2:4,0.6)}}
function khSkullStep(e){let i=0;for(;i<KH_SKULL.length-1;i++){if(e<KH_SKULL[i])break;e-=KH_SKULL[i]}return i}
function kingEndDraw(f){const F=khImgs().k,D=KING_FX.king.death,w=IMG.boss1.w;
  if(f.t<f.tc){const im=F.hraise; // sword straight up from the moment he dies, held while the bats fly home (owner, Nov 30: never put down)
    shadow(f.x,f.y,Math.max(4,Math.round(w/2.4)));drawPose(im,f.x,f.y+1,f.dir,w);
    kingEndBats(f,(b,x,y,n)=>{const im=khImgs().bat.swarm[n];lx.drawImage(im.c,x,y)});return}
  const u=f.t-f.tc;lx.globalAlpha=f.t>f.life-0.5?Math.max(0,(f.life-f.t)/0.5):1;
  let e=u,body=F.pile;for(const [n,d] of KH_SLUMP){if(e<d){body=F[n];break}e-=d}drawPose(body,f.x,f.y+1,f.dir,w); // the cape slumping, then the pile
  const at=(p,cx,dy)=>{const im=p.im,X=Math.round(f.x+cx*f.dir);lx.drawImage(f.dir<0?im.f:im.c,f.dir<0?X-(im.w-1-p.ax):X-p.ax,Math.round(f.y)+1+dy-im.h)}; // a piece resting on the floor, centred on its own spot
  const sw=khFall(D.sw,u);if(!sw.down)drawPose(F.swup,f.x,f.y+1+sw.oy,f.dir,w);else at(F.swlie,D.sw.cx,KH_FRONT);
  const hu=Math.max(0,u-KH_HEAD_HANG),sk=khFall(D.sk,hu);if(!sk.down)drawPose(F.sklift,f.x,f.y+1+sk.oy,f.dir,w);
  else at(F['skull'+khSkullStep(f.t-(f.sk0==null?f.t:f.sk0))],D.sk.cx,KH_FRONT);
  lx.globalAlpha=1}
