// Malrec's finale looks (Art 2, v0.303): two demon souls leave his robes and wrap into the Bellringer and the Prior; a floating eye watches the fight, then flees.
'use strict';
/* Owner, Nov 30 (backlog "Malrec finale"): when Brother Malrec falls, two demon souls float out of his fallen body to
   either side of the room, to where the Bellringer and the Drowned Prior come back, and each turns into its boss (this
   replaced the plain BOSS_FX coming-back animations). His death's little shadow wisp becomes a weird floating eye that
   rises from the robes and hangs over the fight, watching (it will talk to players later: finEyeSay / MFIN_FX.n.lines),
   and flees once both bosses are down. Pictures and timings: MFIN_FX (js/data/malrec_finale_fx.js, written by
   tools/malrec_finale_draft.py).
   Looks only, like js/anim.js: Math.random (never the game's rng()), nothing here moves a mob or changes a number the
   rules use. The one rule it hands back is how long a boss stays hidden (finSoul's return value = m.rising, the same in
   the sim). Hooks: world.js startFinale / finishFinale / finaleAbort / finaleReset, anim.js fxTick / fxDraw / fxDrawLit /
   boltLights (light), net.js (a guest sees the eye too). */
const MFIN={souls:[],eye:null,img:null};
// CRASH9 (Dec 20): if js/data/malrec_finale_fx.js didn't download, this file used to stop here and every frame then threw
// on MFN (a crash loop). Now MFN is null and the hooks at the bottom of the file turn into no-ops.
const MFN=typeof MFIN_FX!=='undefined'?MFIN_FX.n:null;
// The pictures, built once on first use (mk is in render.js).
function finImgs(){if(MFIN.img)return MFIN.img;const S=MFIN_FX.soul,E=MFIN_FX.eye,I={soul:{},shape:{}};
  Object.keys(S.tint).forEach(k=>{const pal=Object.assign({},S.base,S.tint[k]);I.soul[k]=S.f.map(r=>mk(r,pal))});
  I.ball=E.ball;I.tend=E.tendrils.map(r=>mk(r,E.pal));I.ballIm=mk(E.ball,E.pal);
  return MFIN.img=I}
// A boss's dark shape (its standing picture as solid pixels, each with its distance from where the soul stops), made
// once per boss picture: the soul "wraps" into it from the middle outward.
function finShape(m){const I=finImgs(),k=m.def.img;if(I.shape[k])return I.shape[k];const im=IMG[k];if(!im||!im.px)return null;
  const w=im.w,h=im.h,on=(x,y)=>x>=0&&y>=0&&x<w&&y<h&&im.px[(y*w+x)*4+3]>0,P=[];
  for(let y=0;y<h;y++)for(let x=0;x<w;x++){if(!on(x,y))continue;const o=(y*w+x)*4,r=im.px[o],g=im.px[o+1],b=im.px[o+2];
    P.push({x:x,y:y,rim:!on(x-1,y)||!on(x+1,y)||!on(x,y-1)||!on(x,y+1),hot:Math.max(r,g,b)>200&&Math.max(r,g,b)-Math.min(r,g,b)>40,// bright saturated = its eyes (and lantern): they light up in the dark shape
      d:Math.hypot(x-w/2,y-h*0.55),hash:(x*7+y*13)%97/97,col:'rgb('+r+','+g+','+b+')'})}
  return I.shape[k]={w:w,h:h,P:P,dmax:Math.max(1,...P.map(p=>p.d))}}

/* ---------- the souls ---------- */
// A boss coming back: its soul leaves Malrec's body (bx,by; his robes) and flies to the boss. Returns how long the boss
// stays hidden (until the shape is whole), for world.js (m.rising), the same with or without looks (the sim).
function finSoul(m,kind,bx,by){const N=MFN.soul,lag=N.lag[kind]||0;
  // Owner, Dec 19 22:17: they come up out of his fallen hood's opening (it lands upright on the pile, MALREC_AT.hoodOut),
  // the hole the eye left by; was 10 px up from the robes' foot.
  const H=typeof MALREC_AT!=='undefined'?MALREC_AT.hoodOut:[0,-10];
  if(!logMute)MFIN.souls.push({m:m,kind:kind,x0:bx+H[0],y0:by+H[1],t:-lag,z:zoneId,sx:bx,sy:by});
  return N.solid+lag}
const finEase=u=>u<0?0:u>1?1:u*u*(3-2*u);
// Where a soul is at time t (fly: an arc up and over, out to the boss's middle).
function finSoulPos(s){const N=MFN.soul,m=s.m,im=IMG[m.def.img]||{h:24},tx=m.x,ty=m.y-im.h*0.45;
  if(s.t<N.fly){const u=finEase((s.t-N.out)/(N.fly-N.out));return{x:s.x0+(m.x<s.x0?-3:3)*u,y:s.y0-N.rise*u,a:u}}
  const u=finEase((s.t-N.fly)/(N.wrap-N.fly)),x1=s.x0+(m.x<s.x0?-3:3),y1=s.y0-N.rise;
  return{x:x1+(tx-x1)*u,y:y1+(ty-y1)*u-Math.sin(Math.PI*u)*N.arc,a:1}}
function finSoulTick(s,dt){s.t+=dt;const N=MFN.soul;if(s.t<N.out||s.t>N.wrap)return;
  if(Math.random()<N.trail*fk){const p=finSoulPos(s),tint=MFIN_FX.soul.tint[s.kind];
    parts.push({x:p.x+fr(-2,2),y:p.y+3+fr(0,3),vx:fr(-4,4),vy:fr(-8,-2),t:0,life:fr(0.3,0.6),col:Math.random()<0.35?tint.e:(Math.random()<0.5?'#3a0e0c':'#5a1418')})}} // a smoke trail with the boss's colour in it
// Over the dark (lit pass): the soul itself, and the shape's ember rim while it wraps.
function finSoulDrawLit(s){const N=MFN.soul,I=finImgs();if(s.t<N.out)return;
  const fr8=Math.floor((s.t+s.x0)*MFIN_FX.soul.fps)%4,im=I.soul[s.kind][fr8];
  if(s.t<N.wrap){const p=finSoulPos(s);lx.globalAlpha=Math.min(1,(s.t-N.out)/0.15);
    lx.drawImage(im.c,Math.round(p.x)-(im.w>>1),Math.round(p.y)-(im.h>>1));lx.globalAlpha=1;return}
  // The wrap: the soul sinks into the boss's shape as the shape fills out from the middle with an ember edge.
  const m=s.m,S=finShape(m);if(!S)return;const u=Math.min(1,(s.t-N.wrap)/(N.solid-N.wrap)),gone=s.t>=N.solid?Math.max(0,1-(s.t-N.solid)/(N.end-N.solid)):1;
  const r=S.dmax*finEase(u)+1,X=Math.round(m.x)-(S.w>>1),Y=Math.round(m.y)+1-S.h,fl=m.dir<0,tint=MFIN_FX.soul.tint[s.kind],SH=MFN.shape;
  lx.globalAlpha=gone;
  S.P.forEach(p=>{if(p.d>r)return;const px=fl?S.w-1-p.x:p.x,front=p.d>r-2&&u<1;
    if(front){lx.fillStyle=SH.hot}else if(p.hot){lx.fillStyle=tint.e}else if(p.rim){lx.fillStyle=p.hash<SH.tintShare?tint.t:SH.rim}else return;
    lx.fillRect(X+px,Y+p.y,1,1)});
  if(u<1){const p=finSoulPos(s);lx.globalAlpha=gone*(1-u);lx.drawImage(im.c,Math.round(p.x)-(im.w>>1),Math.round(p.y)-(im.h>>1))}
  lx.globalAlpha=1}
// In the room's light (before the dark): the shape's dark fill while it wraps, then fading off the boss as it turns solid.
function finSoulDraw(s){const N=MFN.soul;if(s.t<N.wrap)return;const m=s.m,S=finShape(m);if(!S)return;
  const u=Math.min(1,(s.t-N.wrap)/(N.solid-N.wrap)),r=S.dmax*finEase(u)+1,X=Math.round(m.x)-(S.w>>1),Y=Math.round(m.y)+1-S.h,fl=m.dir<0;
  if(s.t<N.solid&&u>0.3){lx.globalAlpha=Math.min(1,(u-0.3)/0.4);shadow(m.x,m.y,Math.max(4,Math.round(S.w/2.4)))}
  lx.globalAlpha=s.t<N.solid?1:Math.max(0,1-(s.t-N.solid)/(N.end-N.solid));lx.fillStyle=MFN.shape.fill;
  S.P.forEach(p=>{if(p.d<=r)lx.fillRect(X+(fl?S.w-1-p.x:p.x),Y+p.y,1,1)});lx.globalAlpha=1}

/* ---------- the watching eye ---------- */
// Rises out of Malrec's robes (x,y) once the souls are away, then hangs over the fight.
// v0.317 (owner Nov 30): it is HIS eye. If his death is playing here, it waits for the frame his hood goes empty
// (MALREC_AT.eyeOutT), pulls out of the hood at the eye's spot (eyeOut) as the small 7x5 eye and grows into the full eye
// as it rises (MFN_GROW s). A retry or a guest who didn't see him fall: it rises from the robes as before.
// His death order (owner, Dec 16; replaces the kneeling one of Nov 30): the robes fall in one go; part way down the eye slips
// out of the hood and stays up where it was, growing, as the cloth drops away under it; once the pile lies still the two souls
// rise out of it. The bosses still turn solid at 3.0 s (MFN.soul.solid unchanged, so the fight and the sim are the same).
const MDEATH_OPT={soul:{out:1.45,fly:1.72,wrap:2.35},grow:0.3,rise:1.6,pop:1}; // his death's own frame times: MOB_DEATH_IMG.malrec in js/malrec.js
// Out of the hood it stares straight ahead (owner, Dec 19 22:17: it looked round too much before the souls came out; was a
// look round the room, Dec 17), and only once the souls come out of the hood does it look left, then right (MFIN_SUM).
let MFN_GROW=0.8,MFN_RISE=MFN?MFN.eye.rise:1.6;
(function mdeathWire(){if(!MFN)return;const O=MDEATH_OPT;Object.assign(MFN.soul,O.soul);MFN_GROW=O.grow;MFN_RISE=O.rise})();
function finEyeStart(x,y){if(logMute)return;const E=MFN.eye;
  const f=typeof fxo!=='undefined'&&fxo.find(q=>q.k==='flip'&&q.type==='malrec'&&q.t<0.5&&q.z===zoneId),A=MALREC_AT;
  const x0=f?f.x+(f.dir<0?-1:1)*A.eyeOut[0]:x,y0=f?f.y+A.eyeOut[1]:y-6;
  MFIN.eye={x0:x0,y0:y0,x:x0,y:y0,hx:x,hy:y-6-E.hover,t:f?f.t-A.eyeOutT:-E.start,grow:f?1:0,dir:f?f.dir:1,z:zoneId,blinkAt:fr(E.blink[0],E.blink[1]),blinkT:0,look:{x:0,y:0},gl:null,flee:null,seen:{}};
  finEyeCue('rise');if(typeof sfxDemonChant==='function')sfxDemonChant(MFIN.eye)} // the demon's chant (Sound chat)
// The full eye (white, a centred iris and its hanging veins) as one picture, for drawing it scaled while it grows out of
// the hood. The ball is the top H rows; the veins hang below (so it's taller than the ball).
function finEyeFull(){const I=finImgs();if(I.full)return I.full;const Ed=MFIN_FX.eye,B=Ed.ball,W=B[0].length,H=B.length,R=Ed.iris,c=document.createElement('canvas'),tv=I.tend[0].c;
  c.width=W;c.height=H-1+tv.height;const g=c.getContext('2d');g.drawImage(I.ballIm.c,0,0);g.drawImage(tv,0,H-1);
  for(let j=0;j<R.length;j++)for(let i=0;i<R[0].length;i++){const ch=R[j][i],xx=(W>>1)-(R[0].length>>1)+i,yy=(H>>1)-(R.length>>1)+j;
    if(ch==='.'||'wWsv'.indexOf(B[yy][xx])<0)continue;g.fillStyle=Ed.irisPal[ch];g.fillRect(xx,yy,1,1)}
  return I.full=c}
function finEyeFlee(){const e=MFIN.eye;if(!e||e.flee)return;e.flee={t:0,dx:(Math.random()<0.5?-1:1)};finEyeCue('flee')}
function finEyeAbort(){const e=MFIN.eye;if(e&&!e.flee)e.flee={t:0,abort:1}}
// Who it watches: the nearest player standing (you or anyone in your group here).
function finEyeTarget(e){let best=null,bd=1e9;[player].concat(typeof peersHere==='function'?peersHere():[]).forEach(p=>{if(!p||p.dead)return;const d=Math.hypot(p.x-e.x,p.y-e.y);if(d<bd){bd=d;best=p}});return best}
// The summoning glance (owner, Dec 6: "as the souls fly out it should glance left and right at the Bellringer and the
// Prior, as if it is summoning them"; second note, Dec 6: "have it come out looking straight at you, then turn towards
// the Bellringer, then towards the Drowned Prior, then look back at you" -- three soul looks was too many). Once the eye
// is full size: a beat on the nearest player (MFIN_SUM.first s), one look at the Bellringer, one at the Prior (each an
// equal share of the time left until the last soul lands, at least MFIN_SUM.min s), then a beat back on the player
// (MFIN_SUM.back s), then the everyday tracking takes over. A soul look follows the soul as it flies (before it is out:
// the spot it is flying to, the boss). Looks only.
// look: how far the iris moves (px; the everyday E.look is [2,1], this is bigger so it reads at real zoom); lean: the
// whole eye tips this many px toward what it looks at; side: px a flying soul must be off to the side before the eye
// follows it instead of the boss.
// hold: s after the summon it keeps its eyes on you before any random glance may start (owner, Dec 6 21:10: it looked
// back left at the Bellringer at the end; it should end looking straight at you and hold).
const MFIN_SUM={look:[3,1],lean:1,first:0.4,back:0.4,min:0.3,side:16,hold:3};
function finEyeSummon(e,dt){const N=MFN.soul;
  if(!e.sum){if(e.sumDone||e.flee||e.t<(e.grow?0:0.35))return null;
    const S=MFIN.souls.filter(s=>s.z===zoneId&&s.t<N.wrap&&!s.m.dead);if(!S.length){if(!e.grow)e.sumDone=1;return null}
    // Owner, Dec 19 22:17: it stares ahead until the souls come out of the hood, then looks left, then right (as you see it on
    // screen: its own right, then its left), then back at you. Was: you, each soul's boss, you (Dec 6).
    if(!S.some(s=>s.t>=N.out))return null;e.sumDone=1;
    const left=Math.max(...S.map(s=>N.wrap-s.t)),h=Math.max(MFIN_SUM.min,left/2);
    e.sum={q:[{d:-1,hold:h},{d:1,hold:h},{p:1,hold:MFIN_SUM.back}],i:0,t:0}}
  const m=e.sum;m.t+=dt;if(m.t>=m.q[m.i].hold){m.t-=m.q[m.i].hold;m.i++}
  // Done: hand over to the everyday tracking (the nearest player) and hold there. Clear any glance left from before the
  // summon too: one picked while it was still growing out of the hood sat frozen through the summon and then played
  // (usually at the Bellringer), which was the stray look left the owner saw.
  if(m.i>=m.q.length||e.flee){e.sum=null;e.gl=null;e.calm=MFIN_SUM.hold;return null}
  const it=m.q[m.i];if(it.d)return{x:e.x+it.d*40,y:e.y};if(it.p){const tg=finEyeTarget(e);return tg?{x:tg.x,y:tg.y-8}:{x:e.x,y:e.y+20}}
  // It looks at the boss the soul is becoming, or at the soul itself once it's out to the side: while a soul is still
  // rising from the robes it is right under the eye, and looking there would centre the iris and lose the left/right read.
  const s=it.s,b=s.m,im=IMG[b.def.img]||{h:24},bp={x:b.x,y:b.y-im.h*0.45};
  if(!b.dead&&MFIN.souls.indexOf(s)>=0&&s.t>=N.out&&s.t<N.wrap){const p=finSoulPos(s);if(Math.abs(p.x-e.x)>=MFIN_SUM.side)return p}
  return bp}
function finEyeTick(dt){const e=MFIN.eye;if(!e)return;if(e.z!==zoneId){MFIN.eye=null;return}const E=MFN.eye;e.t+=dt;
  if(e.t<0)return;
  if(e.grow&&!e.popped&&MDEATH_OPT&&MDEATH_OPT.pop){e.popped=1;for(let i=0;i<6;i++)parts.push({x:e.x0+fr(-3,3),y:e.y0+fr(-2,2),vx:fr(-14,14),vy:fr(-26,-6),t:0,life:fr(0.3,0.7),col:i%3?'#2c1420':'#c8301c'})} // a little dark smoke as it slips out
  // Rising out of the robes, then drifting slowly to hang over the middle of the fight (between the robes and whoever it watches).
  const tg=finEyeTarget(e);
  if(e.t<MFN_RISE){const u=finEase(e.t/MFN_RISE);e.x=e.x0+(e.hx-e.x0)*u;e.y=e.y0+(e.hy-e.y0)*u}
  else if(!e.flee){if(tg){const gx=(e.x0+tg.x)/2,gy=(e.y0+tg.y)/2-E.hover;e.hx+=(gx-e.hx)*Math.min(1,E.drift*dt);e.hy+=(gy-e.hy)*Math.min(1,E.drift*dt)}
    e.x=e.hx;e.y=e.hy+Math.sin(e.t*E.bobHz*6.283)*E.bob}
  // A boss falls: it glances at the body a moment (and later may say something).
  if(typeof finale!=='undefined')finale.mobs.forEach(o=>{if(o.dead&&!e.seen[o.type]){e.seen[o.type]=1;e.gl={x:o.x,y:o.y-10,t:1};finEyeCue('boss')}});
  const sum=finEyeSummon(e,dt);e.lean=0;
  // Now and then it glances at something else (one of the bosses) for a moment: you never quite know what it's looking at.
  // (Not until the summon is over and its hold on you has run out: see MFIN_SUM.hold.)
  if(e.calm>0)e.calm-=dt;
  if(sum){}else if(e.gl){e.gl.t-=dt;if(e.gl.t<=0)e.gl=null}
  else if(e.sumDone&&!(e.calm>0)&&Math.random()<E.glance*dt){const o=typeof finale!=='undefined'?finale.mobs.filter(o=>!o.dead):[];if(o.length){const q=o[Math.floor(Math.random()*o.length)];e.gl={x:q.x,y:q.y-10,t:0.6}}}
  const at=sum||e.gl||(tg?{x:tg.x,y:tg.y-8}:null),lk=sum?MFIN_SUM.look:E.look;let lx0=0,ly0=0;
  if(at){const dx=at.x-e.x,dy=at.y-e.y,d=Math.hypot(dx,dy)||1;lx0=Math.round(dx/d*lk[0]*Math.min(1,d/20));ly0=Math.round(dy/d*lk[1]*Math.min(1,d/12));
    if(sum){lx0=Math.round(Math.max(-1,Math.min(1,dx/20))*lk[0]); // summoning: the full sideways look, not shortened by how far below the boss is
      if(Math.abs(dx)>8)e.lean=dx<0?-MFIN_SUM.lean:MFIN_SUM.lean}}
  if(e.grow&&!sum&&!e.sumDone){lx0=0;ly0=0;e.lean=0} // out of his hood: a straight stare until the souls come out
  e.look.x=lx0;e.look.y=ly0;
  // Blinks: a quick lid down and up every few seconds, sometimes twice.
  if(e.blinkT>0)e.blinkT-=dt;else{e.blinkAt-=dt;if(e.blinkAt<=0){e.blinkT=E.blinkDur;e.blinkAt=Math.random()<E.double?E.blinkDur+0.12:fr(E.blink[0],E.blink[1])}}
  if(Math.random()<E.smoke*fk)parts.push({x:e.x+fr(-4,4),y:e.y+6,vx:fr(-3,3),vy:fr(2,6),t:0,life:fr(0.4,0.8),col:Math.random()<0.5?'#2c1420':'#3a1418'}); // a dark seep dripping off it
  // The drip (owner, Dec 6: blood "dripping out of the veins"): every few seconds a drop forms at the tip of one of the
  // veins hanging under it (picked at random), stretches, lets go and falls, fading. e.drip.t counts up through form,
  // stretch and fall; while forming it hangs on the swaying tip; once it lets go it keeps the spot it fell from.
  const DR=E.drip;if(DR&&!e.flee&&!(e.grow&&e.t<MFN_GROW)){if(!e.drip){if(e.dripAt===undefined)e.dripAt=fr(DR.every[0],DR.every[1]);e.dripAt-=dt;if(e.dripAt<=0){e.drip={t:0,s:Math.floor(Math.random()*MFIN_FX.eye.tips[0].length)};e.dripAt=fr(DR.every[0],DR.every[1])}}}
  if(e.drip){const d=e.drip;d.t+=dt;if(d.t>=DR.form+DR.stretch&&d.fx===undefined){const p=finEyeTip(e,d.s);d.fx=p.x;d.fy=p.y+1}
    if(d.t>=DR.form+DR.stretch+DR.fall)e.drip=null}
  // Flee: it stares (pupil shrinks), shudders, then zips up and away into the dark, fading.
  if(e.flee){const F=E.flee,f=e.flee;f.t+=dt;
    if(f.abort){if(f.t>E.abort)MFIN.eye=null;return}
    if(f.t>F.stare+F.shake){const u=(f.t-F.stare-F.shake)/F.zip,q=u*u;e.x=e.hx+f.dx*F.dist*q;e.y=e.hy-F.dist*0.6*q;
      if(Math.random()<0.9*fk)parts.push({x:e.x+fr(-1,1),y:e.y+fr(-1,1),vx:-f.dx*fr(4,12),vy:fr(2,8),t:0,life:fr(0.2,0.4),col:Math.random()<0.4?'#c8301c':'#2c1420'});
      if(u>=1)MFIN.eye=null}}}
// The world pixel just under vein k's tip right now (it sways with the frames and leans with the eye).
function finEyeTip(e,k){const Ed=MFIN_FX.eye,W=Ed.ball[0].length,H=Ed.ball.length,f=Math.floor(e.t*Ed.tfps)%Ed.tips.length,tp=Ed.tips[f][k];
  return {x:Math.round(e.x)-(W>>1)+(e.lean|0)+tp[0],y:Math.round(e.y)-(H>>1)+H-1+tp[1]+1}}
function finEyeDrawLit(){const e=MFIN.eye;if(!e||e.t<0)return;const E=MFN.eye,I=finImgs(),Ed=MFIN_FX.eye,B=Ed.ball,W=B[0].length,H=B.length;
  if(e.grow&&e.t<MFN_GROW){finEyeGrow(e);return}
  let a=e.grow?1:Math.min(1,e.t/0.35),shake=0,pupil=1;
  if(e.flee){const F=E.flee,f=e.flee;if(f.abort)a*=Math.max(0,1-f.t/E.abort);else{pupil=0;if(f.t>F.stare&&f.t<F.stare+F.shake)shake=Math.floor(f.t*40)%2?1:-1;if(f.t>F.stare+F.shake)a*=Math.max(0,1-(f.t-F.stare-F.shake)/F.zip)}}
  const X=Math.round(e.x)-(W>>1)+shake+(e.lean|0),Y=Math.round(e.y)-(H>>1);lx.globalAlpha=a;
  lx.drawImage(I.ballIm.c,X,Y);
  const tf=I.tend[Math.floor(e.t*Ed.tfps)%I.tend.length];lx.drawImage(tf.c,X,Y+H-1); // the veins hang from under it, swaying
  if(e.drip){const D=E.drip,d=e.drip,tp=finEyeTip(e,d.s),tx=tp.x+shake; // the drip: a bead swelling under a vein's tip, a pixel longer, then falling and fading
    if(d.t<D.form){lx.globalAlpha=a*Math.min(1,0.3+d.t/D.form);lx.fillStyle=D.hi;lx.fillRect(tx,tp.y,1,1);lx.globalAlpha=a}
    else if(d.t<D.form+D.stretch){lx.fillStyle=D.hi;lx.fillRect(tx,tp.y,1,1);lx.fillStyle=D.col;lx.fillRect(tx,tp.y+1,1,1)}
    else if(d.fx!==undefined){const u=(d.t-D.form-D.stretch)/D.fall;lx.globalAlpha=a*Math.max(0,1-u);lx.fillStyle=D.col;lx.fillRect(d.fx,d.fy+Math.round(D.dist*u*u),1,1);lx.globalAlpha=a}}
  // The iris and the slit pupil, looking at whoever it watches, clipped to the white. Fleeing: the pupil shrinks to a dot.
  const cx=(W>>1)+e.look.x,cy=(H>>1)+e.look.y,R=Ed.iris,rh=R.length,rw=R[0].length,white='wWsv';
  for(let j=0;j<rh;j++)for(let i=0;i<rw;i++){let ch=R[j][i];if(ch==='.')continue;const xx=cx-(rw>>1)+i,yy=cy-(rh>>1)+j;
    if(yy<0||yy>=H||xx<0||xx>=W||white.indexOf(B[yy][xx])<0)continue;if(ch==='p'&&!pupil&&j!==(rh>>1))ch='i';
    lx.fillStyle=Ed.irisPal[ch];lx.fillRect(X+xx,Y+yy,1,1)}
  // The blink: the lid comes down over the white from the top and goes back up (and over the dark vein roots in the white, 'a').
  if(e.blinkT>0){const q=1-Math.abs(1-2*e.blinkT/E.blinkDur),rows=Math.round(q*(H-2));
    for(let yy=1;yy<=rows&&yy<H;yy++)for(let xx=0;xx<W;xx++){if((white+'a').indexOf(B[yy][xx])<0)continue;lx.fillStyle=yy===rows?Ed.lid.edge:Ed.lid.lid;lx.fillRect(X+xx,Y+yy,1,1)}}
  lx.globalAlpha=1}
// Coming out of his hood: already its full size (the one in the hood is the same eye), its veins drawn out after it.
function finEyeGrow(e){const u=e.t/MFN_GROW,c=finEyeFull(),B=MFIN_FX.eye.ball,H=B.length,n=H-1+Math.round((c.height-H+1)*finEase(u));
  lx.drawImage(c,0,0,c.width,n,Math.round(e.x)-(c.width>>1),Math.round(e.y)-(H>>1),c.width,n)}
// The hook for its lines (later: it talks to players). cue: 'rise', 'boss' (one of the two falls), 'flee'. No lines yet.
function finEyeCue(cue){const L=MFN.lines&&MFN.lines[cue];if(!L||!L.length)return;finEyeSay(L[Math.floor(Math.random()*L.length)])}
function finEyeSay(txt){const e=MFIN.eye;if(!e||!txt)return;floatText(e.x,e.y-14,txt,'#e4b0a0');log(txt,'#e4b0a0')}

/* ---------- hooks ---------- */
function finFxTick(dt){for(let i=MFIN.souls.length-1;i>=0;i--){const s=MFIN.souls[i];finSoulTick(s,dt);if(s.t>=MFN.soul.end||s.z!==zoneId||s.m.dead&&s.t>MFN.soul.solid)MFIN.souls.splice(i,1)}finEyeTick(dt)}
function finFxDraw(){MFIN.souls.forEach(finSoulDraw)}
function finFxDrawLit(){MFIN.souls.forEach(finSoulDrawLit);finEyeDrawLit()}
function finLights(){const L=[],N=MFN.soul;MFIN.souls.forEach(s=>{if(s.t<N.out||s.t>N.solid)return;const p=s.t<N.wrap?finSoulPos(s):{x:s.m.x,y:s.m.y-10};L.push({x:p.x,y:p.y,r:N.light,w:30})});return L}
function finFxClear(){MFIN.souls.length=0;finEyeAbort()}
// Multiplayer: a guest doesn't run the finale (the host's bosses come as copies), but sees the eye over the sanctum.
function finGuest(on,A){if(on){const R=A&&A.finale;if(!R||MFIN.eye)return;finEyeStart((R.x0+R.x1+1)/2*T,(R.y0+R.y1+1)/2*T+20)}else finEyeFlee()}
// CRASH9: no finale pictures (the data file failed to load): the finale still plays, just without its souls and eye.
if(!MFN){finSoul=()=>3;finEyeStart=finEyeFlee=finEyeAbort=finFxTick=finFxDraw=finFxDrawLit=finFxClear=finGuest=()=>{};finLights=()=>[]}
