// The Skeleton King's head-off, bats-out move: how it looks (v0.278, Art card K; pictures from js/data/king_fx.js).
'use strict';
// Looks only: the rules (when it starts, the bats as real mobs, his death) are in js/world.js (kingHeadTick, batSwoop,
// kingDeathBats). This file never calls rng() and never moves anything the rules use.
// Beats (KING_FX.king.t): the tell (he lets go of his sword, grips his skull, light leaks between his ribs, he shudders),
// the rip (skull lifted, up overhead, down into his left hand), bats pour out of the open neck. Then he fights on headless,
// holding his head up high in his left hand (owner, v0.270 review). When he dies, any bats still alive fly back into his
// neck, he flails once, then crumbles: sword and crown left beside his bones (kingEnd*, started from animDeath in js/anim.js).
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
function kbatDraw(m){const I=khImgs(),B=KING_FX.bat;if(m._t0==null)m._t0=time;
  const n=B.cycle[Math.floor((time+(m.nid||0)*0.13)/B.t)%B.cycle.length],im=I.bat.swarm[n],an=mobAnim(m),
    up=Math.max(0,1-(time-m._t0)/KH_BURST)*14,bob=Math.round(Math.sin(time*5+(m.nid||0))*1),
    x=Math.round(m.x+an.dx)-(im.w>>1),y=Math.round(m.y+an.dy)-KH_LIFT-im.h-Math.round(up)+bob;
  m._bx=x;m._by=y;m._bn=n;
  if(up<4){lx.globalAlpha=0.4;lx.fillStyle='#000';lx.fillRect(Math.round(m.x)-2,Math.round(m.y),5,1);lx.globalAlpha=1} // its shadow on the floor
  lx.drawImage(im.c,x,y)}
// Over the dark (lit 1): the bats' eyes, the violet light leaking from his ribs during the tell and from his open neck.
// lit 0: nothing for now (kept so render.js can call both).
function kingHeadDraw(lit){if(!lit)return;const I=khImgs(),B=KING_FX.bat;
  for(let j=0;j<mobs.length;j++){const m=mobs[j];if(m.dead)continue;
    if(m.def.swoop&&m._bn){lx.fillStyle=B.eyes.swarm;I.eyes[m._bn].forEach(([ex,ey])=>lx.fillRect(m._bx+ex,m._by+ey,1,1));continue}
    if(!m.kh)continue;const e=khE(m),T=khT(),N=khNeck(m);
    if(e<T.rip){const p=e/T.rip;lx.globalAlpha=(0.08+0.22*p)*(0.7+0.3*Math.sin(e*18));lx.fillStyle='#9a6aff';lx.fillRect(Math.round(m.x)-6,Math.round(m.y)-15,11,9);lx.globalAlpha=1} // the ribs light up, brighter as the rip nears
    else{lx.globalAlpha=0.25+0.15*Math.sin(e*9);lx.fillStyle='#b48cff';lx.fillRect(N.x-1,N.y-1,3,3);lx.globalAlpha=1; // the open neck glows
      if(Math.random()<0.25)parts.push({x:N.x+fr(-1,1),y:N.y-1,vx:fr(-3,3),vy:-12,t:0,life:0.45,col:Math.random()<0.5?'#9a6aff':'#5a3f8a'})}}
  fxo.forEach(f=>{if(f.k!=='kingend'||f.t>=f.on0)return;const N=khNeck(f); // the neck still glows while the bats come home
    lx.globalAlpha=0.3;lx.fillStyle='#b48cff';lx.fillRect(N.x-1,N.y-1,3,3);lx.globalAlpha=1;
    kingEndBats(f,(b,x,y,n)=>{lx.fillStyle=B.eyes.swarm;I.eyes[n].forEach(([ex,ey])=>lx.fillRect(x+ex,y+ey,1,1))})})}

/* ---------- His death (owner, Nov 30): bats home, one last flail, then he crumbles ---------- */
// back: where each living bat was when he died (js/world.js kingDeathBats). They fly back into his neck one after another,
// speeding up (KH_BACK each, KH_STAGGER apart), with a puff as each goes in (owner: "it looks cool", kept). Then one last
// flail with his own headless swing (raise, down, back up: KH_FLAIL), and as the sword goes back up he crumbles: the body
// caves into the pile of bones (boneCollapse, no skull of its own), the sword drops from his raised hand and lands flat
// beside the pile with a clink, the head drops from his other hand and lands on the other side, where the skull crumbles
// to dust and leaves only his crown. No bats left: the flail starts at once. Looks only; the rules killed him already.
const KH_BACK=0.45,KH_FLAIL=[['hwind',0.14],['hsmear',0.06],['hhit',0.18],['hrec',0.08],['hwind',0.12]],KH_G=320,
  KH_SWORD_AT=12,KH_HEAD_AT=-13,KH_CROWN_DY=3,KH_HEAD_HANG=0.12,KH_LIE=3.4; // where sword and crown come to rest (px beside him, sword on his sword side), the head's beat in the air, how long the remains lie
function kingEndStart(m){const back=(m.kh&&m.kh.back)||[],tb=back.length?KH_BACK+(back.length-1)*KH_STAGGER+0.1:0.05,
    tc=tb+KH_FLAIL.reduce((a,b)=>a+b[1],0); // tc: the moment he crumbles
  fxo.push({k:'kingend',x:m.x,y:m.y,dir:m.dir||1,def:m.def,back:back.map((b,i)=>({x:b.x,y:b.y,i:i,in:0})),t:0,on0:tb,tc:tc,life:tc+KH_LIE})}
function kingEndBats(f,fn){const N=khNeck(f),B=KING_FX.bat;
  f.back.forEach(b=>{const s=f.t-b.i*KH_STAGGER;if(s<0){draw(b.x,b.y-KH_LIFT);return}const u=Math.min(1,s/KH_BACK);if(u>=1)return;const k=u*u;
    draw(b.x+(N.x-b.x)*k+Math.sin(u*Math.PI)*(b.i%2?6:-6),(b.y-KH_LIFT)+(N.y-(b.y-KH_LIFT))*k-Math.sin(u*Math.PI)*8)});
  function draw(x,y){const n=B.cycle[Math.floor(time/B.t)%B.cycle.length],im=khImgs().bat.swarm[n];fn(null,Math.round(x)-(im.w>>1),Math.round(y)-im.h,n)}}
// A falling piece (sword or head), from where it was in his raised swing to where it lands: p = how far through the fall
// (0-1, or more once landed), ox/oy = offset from that start. Times from the crumble (u).
function khFall(D,land,u){const h=Math.max(1,-D.bot),T=Math.sqrt(2*h/KH_G),p=u/T;return{p:p,ox:(land-D.cx)*Math.min(1,p),oy:Math.min(h,0.5*KH_G*u*u)}}
function kingEndTick(f){const N=khNeck(f),D=KING_FX.king.death;
  f.back.forEach(b=>{if(!b.in&&f.t-b.i*KH_STAGGER>=KH_BACK){b.in=1;fxBits(N.x,N.y,['#9a6aff','#2a2034','#b48cff'],4,10,2,0.5)}}); // a puff as each one goes back in
  if(f.t<f.tc)return;const u=f.t-f.tc;
  if(!f.fell){f.fell=1;const b={def:f.def,x:f.x,y:f.y,dir:f.dir};boneCollapse(b,khImgs().k.bare.im);fxo[fxo.length-1].noSk=1} // the body caves in, as every skeleton does (his head and sword fall on their own)
  if(!f.swDown&&khFall(D.sw,KH_SWORD_AT,u).p>=1){f.swDown=1;fxBits(f.x+KH_SWORD_AT*f.dir,f.y-1,['#c4c6cc','#f4f4f0','#9a9ca4'],5,16,6,0.5)} // a clink of steel as it hits the floor
  if(!f.skDown&&u>KH_HEAD_HANG&&khFall(D.sk,KH_HEAD_AT,u-KH_HEAD_HANG).p>=1){f.skDown=1; // the skull hits the floor and crumbles to dust, leaving the crown
    const x=f.x+KH_HEAD_AT*f.dir;fxBits(x,f.y,['#e4dccb','#bdb39c','#857b69','#cfc6ae'],12,20,8,0.8);fxBits(x,f.y-1,['#6e6458','#8a7f70'],5,12,3,0.7)}}
function kingEndDraw(f){const F=khImgs().k,D=KING_FX.king.death,w=IMG.boss1.w;
  if(f.t<f.tc){let im;
    if(f.t<f.on0)im=Math.floor(time*6)%3?F.carry:F.carry2; // still holding his head up while the bats come home
    else{let e=f.t-f.on0;im=F.hwind;for(const [n,d] of KH_FLAIL){if(e<d){im=F[n];break}e-=d}} // the flail: his own swing, once
    shadow(f.x,f.y,Math.max(4,Math.round(w/2.4)));drawPose(im,f.x,f.y+1,f.dir,w);
    kingEndBats(f,(b,x,y,n)=>{const im=khImgs().bat.swarm[n];lx.drawImage(im.c,x,y)});return}
  const u=f.t-f.tc,fade=f.t>f.life-0.5?Math.max(0,(f.life-f.t)/0.5):1;lx.globalAlpha=fade;
  const lie=(im,at,dy)=>lx.drawImage(f.dir<0?im.f:im.c,Math.round(f.x+at*f.dir)-(im.w>>1),Math.round(f.y)+1+(dy||0)-im.h); // resting on the floor beside him
  const sw=khFall(D.sw,KH_SWORD_AT,u);if(sw.p<1)drawPose(F.swup,f.x+sw.ox*f.dir,f.y+1+sw.oy,f.dir,w);else lie(F.swlie.im,KH_SWORD_AT);
  const hu=Math.max(0,u-KH_HEAD_HANG),sk=khFall(D.sk,KH_HEAD_AT,hu);if(sk.p<1)drawPose(F.sklift,f.x+sk.ox*f.dir,f.y+1+sk.oy,f.dir,w);else lie(F.crown.im,KH_HEAD_AT,KH_CROWN_DY); // the crown a step in front of the bones so it reads on its own
  lx.globalAlpha=1}
