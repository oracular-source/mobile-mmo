// Brother Malrec's new body in the game (Art 2, v0.303; owner-approved v0.288 pass): idle loop, walk bob, bolt origin, Candle Wake motes, the floating lantern and his one eye (v0.317).
'use strict';
// Looks only: nothing here calls rng() or changes anything the rules use. Pictures come from js/data/malrec.js
// (MALREC_BODY, MALREC_AT); his swing, casts and heap death are ordinary MOB_POSES / MOB_CASTS / BOSS_FX entries in
// js/data/sprites.js and play through the shared paths in js/anim.js. Everything is lined up on his body's middle
// column (MALREC_BODY.ax), not the 31-wide canvas middle, so mirroring for left keeps his body in place.
const MALREC_IMG=(()=>{const B=MALREC_BODY,f=L=>(r,i)=>({im:mk(r,B.pal),ax:B.ax,by:0,lp:L[i][0],ln:L[i][1],eb:L[i][2],calm:1,pal:B.pal});return{idle:B.idle.map(f(B.lan.idle)),walk:B.walk.map(f(B.lan.walk))}})();
// A frame from a loop of frames with their own seconds (t), at clock e.
function malrecLoop(F,T,e){const n=T.reduce((a,b)=>a+b,0);let x=((e%n)+n)%n;for(let i=0;i<F.length;i++){if(x<T[i])return F[i];x-=T[i]}return F[0]}
// His standing picture this frame (render.js, after poseFrame found no swing or cast frame): the walk bob while he
// moves (its clock is his walk counter, so it keeps pace with his steps), otherwise the breathing idle loop.
function malrecFrame(m,moving){if(m.def.img!=='malrec')return null;const B=MALREC_BODY;m.pfL=0;m.malMv=moving;
  return moving?malrecLoop(MALREC_IMG.walk,B.walk_t,m.walk||0):malrecLoop(MALREC_IMG.idle,B.idle_t,time+(m.nid||0)*0.37)}
// Where his Ash Bolt leaves from (world.js mobCast): the front of the lantern on the snap frame. Others: their chest.
function mobBoltFrom(m){if(m.def.img!=='malrec')return{x:m.x,y:m.y-12};const L=m.lan,d=m.dir<0?-1:1;
  if(L&&time-L.tt<0.3)return{x:L.x+d*3,y:L.y}; // the front of the floating lantern (v0.317)
  const b=MALREC_AT.boltFrom;return{x:m.x+d*b[0],y:m.y+1+b[1]}}
// Candle Wake, timed to his 0.94 s pose (owner's v0.288 notes, WAKE.form 0.94): gold motes leave his lantern at its
// peak (wakeFlame[2]) 0.26-0.62 s in and arc to the candle; its flame stretches 0.56-0.94 s and splits as the wisp tears free.
const MALREC_WAKE={m0:0.26,m1:0.62,s0:0.56,s1:0.94};
function malrecWakeDraw(f){const m=f.m;if(!m||m.def.img!=='malrec')return false;const W=MALREC_WAKE,t=f.t,a=MALREC_AT.wakeFlame[2],L=m.lan,
  sx=L?L.x:m.x+(m.dir<0?-1:1)*a[0],sy=L?L.y:m.y+1+a[1],X=Math.round(f.x),Y=Math.round(f.y);
  if(t>=W.m0-0.08&&t<W.m1){lx.fillStyle='#fff0b0';lx.fillRect(Math.round(sx),Math.round(sy)-1,1,1)} // the lantern flares as they leave
  if(t>=W.m0&&t<W.m1+0.1){const u0=(t-W.m0)/(W.m1-W.m0);for(let j=0;j<3;j++){const u=u0-j*0.12;if(u<0||u>1)continue;
    lx.fillStyle=j%2?'#fff0b0':'#ffd070';lx.fillRect(Math.round(sx+(f.x-sx)*u),Math.round(sy+(f.y-6-sy)*u-Math.sin(u*3.1)*10),1,1)}}
  if(t>=W.s0){const q=Math.min(1,(t-W.s0)/(W.s1-W.s0)),n=Math.max(2,Math.round(2+q*6)),gap=q>0.88?1:0; // the top pinches off at the end: the wisp tearing free
    for(let i=0;i<n+gap;i++){if(gap&&i===n-2)continue;lx.fillStyle=q>0.5&&i<n-1?'#fff6d8':(i<n/2?'#fff0b0':'#ffd070');lx.fillRect(X,Y-i,1,1);
      if(n>3&&i>0&&i<n-2){lx.fillStyle='#ffd070';lx.fillRect(X-1,Y-i,1,1);lx.fillRect(X+1,Y-i,1,1)}}}
  return true}

// ---------- The floating lantern (Art 2, v0.317; owner Nov 30: no chain, it stays where it hung) ----------
// No chain: tools/malrec_lantern.py took the lantern out of every frame and left on each one where it was (lp, from his
// feet and middle column) and how it looked (ln: flare colours and cast glow pixels included). Here it hangs where it
// always hung in that frame, a pixel lower, easing after each new spot so it weaves a little behind the staff's moves,
// with a slow 1 px bob (owner: "swing like the chain would be there"). Looks only: nothing the rules read (mobBoltFrom
// only places a beam).
const LAN={k:14,kCast:18,down:1,bob:1.7,sway:2,swayT:2.4,kWalk:5};
// Each frame's lantern picture, made once (pal: the colours of the set the frame came from).
function lanPic(o,pal){if(!o.ln)return null;if(!o.lnIm)o.lnIm=mk(o.ln.r,pal);return o.lnIm}
(function lanWire(){ // hang lp/ln/eb on the game's frame pictures (render.js made them before this file loads)
  const P=MOB_POSES.malrec,PI=MOB_POSE_IMG.malrec;['wind','wind2','smear0','smear','hit','rec'].forEach(k=>{if(PI[k]){PI[k].lp=P[k].lp;PI[k].ln=P[k].ln;PI[k].eb=P[k].eb;PI[k].st=P[k].st;PI[k].look=P[k].look;PI[k].pal=P.pal}});
  const C=Object.assign({},MOB_CASTS.malrec,BOSS_FX.casts.malrec),CI=MOB_CAST_IMG.malrec;
  Object.keys(C).forEach(n=>{if(!CI[n])return;['h','r'].forEach(hr=>C[n][hr].forEach((p,i)=>{const q=CI[n][hr][i];q.lp=p.lp;q.ln=p.ln;q.eb=p.eb;q.st=p.st;q.pal=C[n].pal}))});
  const D=MOB_POSES._deaths.malrec,DI=MOB_DEATH_IMG.malrec;D.f.forEach((p,i)=>{DI.f[i].lp=p.lp;DI.f[i].ln=p.ln;DI.f[i].st=p.st;DI.f[i].pal=D.pal})})();
// Ease the lantern toward a world point (k: how quickly it catches up), snapping if it is far off (a teleport, a respawn).
function lanStep(m,tx,ty,k){let L=m.lan;const dt=L?Math.min(0.1,Math.max(0,time-L.tt)):0;
  if(!L||Math.abs(L.x-tx)+Math.abs(L.y-ty)>60){L=m.lan={x:tx,y:ty,tt:time,back:false};return L}
  const a=1-Math.exp(-dt*k);L.x+=(tx-L.x)*a;L.y+=(ty-L.y)*a;L.tt=time;return L}
// Draw the lantern picture centred on (x, y), mirrored for left.
function lanDraw(im,ln,x,y,d){if(!im)return;const X=Math.round(x),Y=Math.round(y),left=d<0?X-(ln.x+im.w-1):X+ln.x;lx.drawImage(d<0?im.f:im.c,left,Y+ln.y)}
// render.js, either side of his body: front=0 before it (moves the lantern), front=1 after (his eye's blink, the lantern).
function malrecLan(m,pf,front){if(m.def.img!=='malrec'||!pf)return;const d=m.dir<0?-1:1;
  if(front){malrecEye(m,pf);malrecStaff(m,pf)}if(!pf.lp)return;
  // v0.322 (owner, Nov 30 20:43: choppy/rattly while he walks): walking, it no longer follows each bob frame's spot; it
  // hangs where it hangs standing and sways in a slow, eased side-to-side (LAN.sway px over LAN.swayT s), easing gently.
  if(!front&&pf.calm&&m.malMv){const s=MALREC_BODY.lan.idle[0][0];lanStep(m,m.x+d*s[0]+Math.sin(time*2*Math.PI/LAN.swayT)*LAN.sway,m.y+1+s[1]+LAN.down,LAN.kWalk);return}
  if(!front){const lg=poseLunge(m);lanStep(m,m.x+lg.dx+d*pf.lp[0],m.y+1+lg.dy+pf.lp[1]+LAN.down,m.casting||m.cpK||m.swT>0?LAN.kCast:LAN.k);return}
  const L=m.lan;if(!L)return;lanDraw(lanPic(pf,pf.pal),pf.ln,L.x,L.y+Math.round(Math.sin(time*2*Math.PI/LAN.bob+(m.nid||0))*0.9),d)}

// ---------- His one white eye (Art 2, v0.317; owner picked draft 3, Nov 30) ----------
// tools/malrec_eye.py opened his hood and put the open eye in every frame where his face shows (eb = its 7x5 box in the
// frame). Standing or walking (calm frames) it blinks every 3-6 s and now and then glances back or forward; in a swing
// or a cast it stays wide open, staring. MALREC_AT.eye: the pixels that change for each state, drawn over the open eye.
const MEYE={img:null};
function meyeImgs(){if(!MEYE.img){const E=MALREC_AT.eye,pal=Object.assign({},MALREC_BODY.pal,MALREC_AT.eyePal);MEYE.img={};
  Object.keys(E).forEach(k=>{MEYE.img[k]=mk(E[k],pal)})}return MEYE.img}
// Which state the eye is in now (looks only: Math.random, never rng()).
function malrecEyeState(m){let E=m.eyeS;if(!E)E=m.eyeS={at:time+fr(1,3),k:null,t0:0,end:0};
  if(time>=E.at){E.t0=time;if(Math.random()<0.7){E.k='blink';E.end=time+0.22}else{E.k=Math.random()<0.5?'l':'r';E.end=time+fr(0.5,1)}E.at=E.end+fr(3,6)}
  if(!E.k||time>=E.end)return null;if(E.k!=='blink')return E.k;const u=(time-E.t0)/(E.end-E.t0);return u<0.3||u>0.7?'half':'shut'}
function malrecEye(m,pf){if(!pf.eb)return;const s=pf.look||(pf.calm?malrecEyeState(m):null);if(!s){if(m.casting){const im=pf.im,lg=poseLunge(m);malrecCastTell(m,pf,Math.round(m.x+lg.dx)-(m.dir<0?im.w-1-pf.ax:pf.ax),Math.round(m.y+1+lg.dy)-im.h+(pf.by||0))}return} /* look: in his swing the eye follows the floating staff up, then down (owner Dec 6) */const ov=meyeImgs()[s],im=pf.im,lg=poseLunge(m),
  dx=Math.round(m.x+lg.dx)-(m.dir<0?im.w-1-pf.ax:pf.ax),dy=Math.round(m.y+1+lg.dy)-im.h+(pf.by||0);
  lx.drawImage(m.dir<0?ov.f:ov.c,m.dir<0?dx+im.w-1-(pf.eb[0]+6):dx+pf.eb[0],dy+pf.eb[1])}
// His death (anim.js flip): while the frames still hold the lantern upright it drifts down after them, guttering; on the
// frame it lies on the floor (drawn in the heap) a few embers puff out.
function malrecLanFlip(f,fr0){const d=f.dir<0?-1:1;
  if(fr0.st)staffDraw(stfPic(fr0.st,fr0.pal),fr0.st,f.x,f.y,d); // the staff falls with him: the force holding it lets go
  if(fr0.lp){const L=f.lan;const dt=Math.min(0.1,Math.max(0,time-(L.tt||time))),a=1-Math.exp(-dt*10);
    L.x+=(f.x+d*fr0.lp[0]-L.x)*a;L.y+=(f.y+fr0.lp[1]-L.y)*a;L.tt=time;lanDraw(lanPic(fr0,fr0.pal),fr0.ln,L.x,L.y,d);return}
  if(!f.lanPuff){f.lanPuff=1;const A=MALREC_AT.lanLand;if(!logMute)for(let i=0;i<6;i++)parts.push({x:f.x+d*A[0]+fr(-2,2),y:f.y+A[1]-1,vx:fr(-10,10),vy:fr(-18,-4),t:0,life:fr(0.3,0.6),col:['#ff8a3c','#7a7680','#ffd070'][i%3]})}}

// ---------- The floating staff (Art 2, v0.336; owner Dec 6, card 0e, round 2) ----------
// He is a hollow robe: nothing holds the staff. tools/malrec_staff.py took it out of every frame (st: the staff with a
// fresh outline, so the crook is never cut off at the frame's edge). His arms stay down (round 1's raised sleeve didn't
// read); standing and walking the staff hangs in the air beside him with a slow bob; in a swing or a cast his body
// doesn't move at all and the staff alone goes where the move puts it (his eye follows it up and down), so the hit
// still lands on the right frame. Looks only.
const STF={bob:2.2,amp:1,k:12};
function stfPic(st,pal){if(!st.im)st.im=mk(st.r,pal);return st.im}
function staffDraw(im,st,x,y,d){const X=Math.round(x),Y=Math.round(y);lx.drawImage(d<0?im.f:im.c,d<0?X-(st.x+im.w-1):X+st.x,Y+st.y)}
function malrecStaff(m,pf){const d=m.dir<0?-1:1;let st=pf.st,tx,ty;
  if(pf.calm){st=MALREC_AT.staff;tx=m.x;ty=m.y+1+Math.sin(time*2*Math.PI/STF.bob+(m.nid||0)*1.3)*STF.amp}
  else{if(!st)return;const lg=poseLunge(m);tx=m.x+lg.dx;ty=m.y+1+lg.dy}
  let S=m.stf;const dt=S?Math.min(0.1,Math.max(0,time-S.tt)):0;
  // calm: it drifts back to its resting spot after a move; in a move it snaps to the frame (the swing must read)
  if(!S||!pf.calm||Math.abs(S.x-tx)+Math.abs(S.y-ty)>40)S=m.stf={x:tx,y:ty,tt:time};
  else{const a=1-Math.exp(-dt*STF.k);S.x+=(tx-S.x)*a;S.y+=(ty-S.y)*a;S.tt=time}
  staffDraw(stfPic(st,pf.pal||MALREC_BODY.pal),st,S.x,S.y,d)}

// ---------- His casting tell (Art 2, round 4; owner Dec 6: the arm wiggle "kind of reads", he wants another sign) ----------
// Three small takes to pick from (the robe never opens): a = the eye narrows and its pupil burns, b = the gold rim of his
// hood glows with a light running round it, c = embers rise from both sleeve ends. ?mcast=a|b|c|off to compare; the
// default is a until the owner picks. Drawn only while a cast bar fills (m.casting). Looks only (Math.random, never rng()).
const MCAST_OPT=(location.search.match(/[?&]mcast=(a|b|c|off)\b/)||[])[1]||'a';
const MCAST={pupil:[[10,7],[10,8]],lid:[[8,6],[9,6],[10,6],[11,6],[12,6]],sleeves:[[1,17],[21,17]],
  rim:(()=>{const R=MALREC_BODY.stand,o=[];for(let y=0;y<=10;y++)for(let x=0;x<R[y].length;x++)if('yY'.includes(R[y][x]))o.push([x,y]);return o})()};
function malrecCastTell(m,pf,dx,dy){if(!m.casting||MCAST_OPT==='off'||pf.calm)return;const im=pf.im,d=m.dir<0,
  px=(x,y,c)=>{lx.fillStyle=c;lx.fillRect(d?dx+im.w-1-x:dx+x,dy+y,1,1)},p=Math.floor(time/0.12)%2;
  if(MCAST_OPT==='a'){MCAST.lid.forEach(([x,y])=>px(x,y,'#0e0a0c'));MCAST.pupil.forEach(([x,y],i)=>px(x,y,(i+p)%2?'#ffd070':'#ff8a3c'))}
  else if(MCAST_OPT==='b'){const L=MCAST.rim,n=L.length,h=Math.floor(time/0.06)%n;L.forEach(([x,y],i)=>px(x,y,Math.abs(i-h)<=1||Math.abs(i-h)>=n-1?'#ffffff':(p?'#ffe890':'#f8dc78')))}
  else if(Math.random()<0.35){const s=MCAST.sleeves[Math.floor(Math.random()*2)],X=d?dx+im.w-1-s[0]:dx+s[0];
    parts.push({x:X+fr(-1,1),y:dy+s[1],vx:fr(-3,3),vy:fr(-16,-8),t:0,life:fr(0.35,0.7),col:Math.random()<0.5?'#ffd070':'#ff8a3c'})}}
