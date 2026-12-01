// Brother Malrec's new body in the game (Art 2, v0.303; owner-approved v0.288 pass): idle loop, walk bob, bolt origin, Candle Wake motes.
'use strict';
// Looks only: nothing here calls rng() or changes anything the rules use. Pictures come from js/data/malrec.js
// (MALREC_BODY, MALREC_AT); his swing, casts and heap death are ordinary MOB_POSES / MOB_CASTS / BOSS_FX entries in
// js/data/sprites.js and play through the shared paths in js/anim.js. Everything is lined up on his body's middle
// column (MALREC_BODY.ax), not the 31-wide canvas middle, so mirroring for left keeps his body in place.
const MALREC_IMG=(()=>{const B=MALREC_BODY,f=r=>({im:mk(r,B.pal),ax:B.ax,by:0});return{idle:B.idle.map(f),walk:B.walk.map(f)}})();
// A frame from a loop of frames with their own seconds (t), at clock e.
function malrecLoop(F,T,e){const n=T.reduce((a,b)=>a+b,0);let x=((e%n)+n)%n;for(let i=0;i<F.length;i++){if(x<T[i])return F[i];x-=T[i]}return F[0]}
// His standing picture this frame (render.js, after poseFrame found no swing or cast frame): the walk bob while he
// moves (its clock is his walk counter, so it keeps pace with his steps), otherwise the breathing idle loop.
function malrecFrame(m,moving){if(m.def.img!=='malrec')return null;const B=MALREC_BODY;m.pfL=0;
  return moving?malrecLoop(MALREC_IMG.walk,B.walk_t,m.walk||0):malrecLoop(MALREC_IMG.idle,B.idle_t,time+(m.nid||0)*0.37)}
// Where his Ash Bolt leaves from (world.js mobCast): the front of the lantern on the snap frame. Others: their chest.
function mobBoltFrom(m){if(m.def.img!=='malrec')return{x:m.x,y:m.y-12};const b=MALREC_AT.boltFrom;return{x:m.x+(m.dir<0?-1:1)*b[0],y:m.y+1+b[1]}}
// Candle Wake, timed to his 0.94 s pose (owner's v0.288 notes, WAKE.form 0.94): gold motes leave his lantern at its
// peak (wakeFlame[2]) 0.26-0.62 s in and arc to the candle; its flame stretches 0.56-0.94 s and splits as the wisp tears free.
const MALREC_WAKE={m0:0.26,m1:0.62,s0:0.56,s1:0.94};
function malrecWakeDraw(f){const m=f.m;if(!m||m.def.img!=='malrec')return false;const W=MALREC_WAKE,t=f.t,a=MALREC_AT.wakeFlame[2],
  sx=m.x+(m.dir<0?-1:1)*a[0],sy=m.y+1+a[1],X=Math.round(f.x),Y=Math.round(f.y);
  if(t>=W.m0-0.08&&t<W.m1){lx.fillStyle='#fff0b0';lx.fillRect(Math.round(sx),Math.round(sy)-1,1,1)} // the lantern flares as they leave
  if(t>=W.m0&&t<W.m1+0.1){const u0=(t-W.m0)/(W.m1-W.m0);for(let j=0;j<3;j++){const u=u0-j*0.12;if(u<0||u>1)continue;
    lx.fillStyle=j%2?'#fff0b0':'#ffd070';lx.fillRect(Math.round(sx+(f.x-sx)*u),Math.round(sy+(f.y-6-sy)*u-Math.sin(u*3.1)*10),1,1)}}
  if(t>=W.s0){const q=Math.min(1,(t-W.s0)/(W.s1-W.s0)),n=Math.max(2,Math.round(2+q*6)),gap=q>0.88?1:0; // the top pinches off at the end: the wisp tearing free
    for(let i=0;i<n+gap;i++){if(gap&&i===n-2)continue;lx.fillStyle=q>0.5&&i<n-1?'#fff6d8':(i<n/2?'#fff0b0':'#ffd070');lx.fillRect(X,Y-i,1,1);
      if(n>3&&i>0&&i<n-2){lx.fillStyle='#ffd070';lx.fillRect(X-1,Y-i,1,1);lx.fillRect(X+1,Y-i,1,1)}}}
  return true}
