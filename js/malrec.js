// Brother Malrec's pictures (MALREC7, take A "the puppet", every look passed by the owner Dec 18-19): his body, sleeves, threads, coal orbs, cast shot and death, all from js/data/malrec8.js.
'use strict';
/* The empty robe is worked like a marionette: he floats a few pixels over his shadow, hung by threads of ember light. Every
   pose is a picture taken straight from the reviewed draft (tools/malrec_take_a.py, round A8) by tools/malrec_export.py, so
   nothing of him is drawn by code at run time (ENG1: pictures carry over to Godot as they are). Only what really moves live is
   code: where the orbs and the shot fly (js/malrec_fight.js), the candles, his floor shadow and the firelight. Which picture
   plays when: js/malrec_fight.js (the fight), js/malrec_entrance.js (prayer and rising). He always faces you, never mirrored
   (lit from his left): every picture is symmetric round his middle with an odd width, and its flipped canvas is itself.
   Looks only: nothing here reads or changes a game rule. */
const malEase=u=>u<0?0:u>1?1:u*u*(3-2*u);
const M8={pal:null,rows:{},pics:new Map(),keep:new Map()}; // keep: the pictures malWarm drew ahead (never cleared)
function m8Pal(){return M8.pal||(M8.pal=Object.assign({},PAL,MALREC8.pal))}
function m8Apply(base,P){const o=base.slice();P.forEach(([y,x,s])=>{o[y]=o[y].slice(0,x)+s+o[y].slice(x+s.length)});return o}
// Rows of frame i of a sequence: its frame 0 is the base plus patches, later frames are frame 0 plus patches.
function m8Rows(k,i){const K=k+'|'+i;if(M8.rows[K])return M8.rows[K];const S=MALREC8.seq[k],z=k+'|0',f0=M8.rows[z]||(M8.rows[z]=m8Apply(MALREC8.base,S[0]));
  return M8.rows[K]=i?m8Apply(f0,S[i]):f0}
// The eye over the hood opening: look -2..2 (where the iris looks; it never squints, owner Dec 18), or null (an empty hood).
function m8Eye(rows,look){const E=MALREC8.eye,B=MALREC8.box,L=E[look==null?'n':String(look)],c0=E.box[0]-B[0],r0=E.box[1]-B[1],o=rows.slice();
  L.forEach((r,j)=>{let s=o[r0+j];for(let i=0;i<r.length;i++)if(r[i]!=='.')s=s.slice(0,c0+i)+r[i]+s.slice(c0+i+1);o[r0+j]=s});return o}
function m8Im(rows){const im=mk(rows,m8Pal());im.f=im.c;return im} // never mirrored
// A pose for drawPose (js/render.js): frame i of sequence k, the eye looking 'look'. by: his bob and the reveal's shake ride on it.
function malPose(k,i,look){const S=MALREC8.seq[k];i=Math.max(0,Math.min(S.length-1,i|0));const K=k+'|'+i+'|'+look;let im=M8.keep.get(K)||M8.pics.get(K);
  if(!im){if(M8.pics.size>400)M8.pics.clear();im=m8Im(m8Eye(m8Rows(k,i),look));M8.pics.set(K,im)}
  const B=MALREC8.box,o=(MALREC8.off[k]||[])[i]||[0,0];return{im:im,ax:-B[0]-o[0],by:B[1]+B[3]-1+o[1]}}
/* FPS10 (owner's phone, Dec 19: a big lag spike as he breaks open at half health). Every picture of that moment (straining,
   ripping, the new sleeves coming out, his four-armed hover, for each way his eye can look) and the floating candles' new light
   pools used to be drawn the first time they showed, a few in the same breath. Now they are drawn ahead, one a frame, while
   he is alive in his room and still whole (malClock calls this), and kept where the picture cache's clear-out can't drop them.
   Looks only: the same pictures, just made earlier. */
const MAL_WARM={n:0,list:null};
function malWarm(F){if(F.p2>=0||logMute||MAL_WARM.list&&MAL_WARM.n>=MAL_WARM.list.length)return;const A=curArea();if(!A||A.id!=='dungeon1_f2')return;
  if(!MAL_WARM.list){const L=MAL_WARM.list=[];[0,-1,1,-2,2].forEach(look=>['strain','rip','emerge','idle4'].forEach(k=>MALREC8.seq[k].forEach((s,i)=>L.push([k,i,look]))));
    [19,20,21,36,37,38,39,40].forEach(r=>{L.push(['cut',r],['warm',r],['warm',Math.max(6,Math.round(r*0.45))])})} // the candles' lights (r 20 and 38 hot, with the flicker), as js/render.js stamps them
  const q=MAL_WARM.list[MAL_WARM.n++];
  if(q.length===2){const AT=AREA_TINT[A.tint];lightStamp(q[1],AT?AT.amb:0.38,q[0]);return} // same amb as the lighting step
  const K=q.join('|');if(M8.keep.has(K))return;const im=M8.pics.get(K)||m8Im(m8Eye(m8Rows(q[0],q[1]),q[2]));M8.keep.set(K,im)}
// Remember where this pose lands in the world (malCovers), and hand it back.
function malSet(m,p){m.malP={im:p.im,x0:Math.round(m.x)-p.ax,y0:Math.round(m.y+1)-p.im.h+p.by};return p}
// Is this spot in the world covered by his body this frame? (Orbs and candles passing behind him are hidden there.)
function malCovers(m,x,y){const p=m.malP;if(!p)return false;const im=p.im,i=Math.round(x)-p.x0,j=Math.round(y)-p.y0;
  return i>=0&&j>=0&&i<im.w&&j<im.h&&im.px[(j*im.w+i)*4+3]>0}
/* ---------- the orbs and the shot (pictures; their flight is js/malrec_fight.js) ---------- */
// The coal orb (owner's pick, round 6): radius 7 turns through 84 frames (one full turn of its molten cracks); 3-6 while it grows out of a cuff.
function malOrbIm(rad,T){const R=MALREC8.orb[rad]||MALREC8.orb[7],j=((T%R.length)+R.length)%R.length,K='o'+rad+'|'+j;let im=M8.pics.get(K);
  if(!im){im=m8Im(R[j].rows);im.box=R[j].box;M8.pics.set(K,im)}return im}
// The cast fireball flying at angle a: a round head, its short tail trailing behind (16 ways, 6 flickers).
function malShotIm(a,T){const d=((Math.round(a/(Math.PI/8))%16)+16)%16,j=((T%6)+6)%6,K='s'+d+'|'+j;let im=M8.pics.get(K);
  if(!im){const q=MALREC8.shot[d][j];im=m8Im(q.rows);im.box=q.box;M8.pics.set(K,im)}return im}
// Draw one of those at (x, y) (its middle); back: only where his body doesn't cover it (it is passing behind him).
function malPaintIm(m,im,x,y,back){const X=Math.round(x)+im.box[0],Y=Math.round(y)+im.box[1];if(!back){lx.drawImage(im.c,X,Y);return}
  for(let j=0;j<im.h;j++)for(let i=0;i<im.w;i++){const o=(j*im.w+i)*4;if(!im.px[o+3]||malCovers(m,X+i,Y+j))continue;
    lx.fillStyle='rgb('+im.px[o]+','+im.px[o+1]+','+im.px[o+2]+')';lx.fillRect(X+i,Y+j,1,1)}}
/* ---------- wiring into the shared paths ---------- */
// His standing picture without threads, down to the floor: the DEV gallery, his portrait (js/data/portraits.js), name height and target ring.
IMG.malrec=m8Im(MALREC8.still.rows);
MOB_POSE_IMG.malrec={t:MOB_POSES.malrec.t};MOB_CAST_IMG.malrec={};['bolt','heal','wake','wakeheal','sweep','zap'].forEach(k=>MOB_CAST_IMG.malrec[k]={h:[],r:[],rt:[]}); // the names only (sounds and multiplayer tells): malrecFrame draws the poses
/* His death. NOT DRAFTED YET (a gap for the owner to review): the owner's Dec 16 death on the new body. His threads are cut,
   he drops to the floor, the four sleeves fall limp, the empty robe caves in from the top and the hood rides straight down onto the
   pile, opening to the front (owner, Dec 19: the souls come up out of it, MALREC_AT.hoodOut); the eye leaves the hood on frame eyeI (js/malrec_finale.js takes it from there at MALREC_AT.eyeOut, MALREC_AT.eyeOutT
   seconds in). Same frame times as before, so the finale's timing is unchanged. */
const MALREC_AT=(()=>{const D=MALREC8.death;return{eyeOut:[D.eyeOut[0],D.eyeOut[1]-1],hoodOut:D.hoodOut?[D.hoodOut[0],D.hoodOut[1]]:[0,-10],eyeOutT:D.ms.slice(0,D.eyeI).reduce((a,b)=>a+b,0)/1000}})();
MOB_DEATH_IMG.malrec=(()=>{const D=MALREC8.death,B=D.box,f=[D.rows].concat(D.p.map(P=>m8Apply(D.rows,P))).map(r=>({im:m8Im(r),ax:-B[0],by:B[1]+B[3]-1}));
  return{t:D.ms.map(ms=>ms/1000),hold:1,fade:0,stay:1,f:f}})();
