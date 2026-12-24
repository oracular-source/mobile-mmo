// HR1, the horse redrawn (live Dec 24): take B in every view, off one measured model (tools/horse2/build.py -> js/data/horses2.js).
// Looks only: same speed, hitbox, sounds, timings (HORSE_T, HORSE_TOSS) and seat; the stable's stall heads keep today's horse.
// New besides the drawing: the horse also turns to the four diagonals, picked the way you and the monsters turn (mobDir8).
'use strict';
const HORSE2=true;
const HORSE_ART=HORSE2?HORSES2:HORSES,HORSE_ARTP=HORSE2?HORSE2_PAL:HORSE_PAL,
  // the bit on the bridle, where the reins end. Today's horse looks for the letter E, which the re-export of its palette turned into a
  // saddle brown, so its reins stop at the saddle; left as it is with the switch off.
  HORSE_IRON=HORSE2?Object.keys(HORSE_ARTP).find(k=>HORSE_ARTP[k]==='#a8a29a'):'E';
// '' side-on, 's' / 'n' toward or away, 'se' / 'ne' the diagonals (the way you face left or right mirrors them).
const HORSE2_VIEW={e:'',w:'',s:'s',n:'n',se:'se',sw:'se',ne:'ne',nw:'ne'};
const horse2View=(cur,vx,vy)=>HORSE2_VIEW[mobDir8(cur||'e',vx,vy)];
const rideShadow=v=>!v?14:v.length===2?12:9; // half the shadow's width under a ridden horse
// Where a rider sits on a diagonal, in the 31-wide picture (rows counted like the side view's 26): seat row, the middle of the
// body, the columns of the leg on our side (first step, shin, boot). The other leg is hidden behind the horse.
const RIDE2={se:{seat:7,mid:12,leg:[[9,10],[8,9],[8,9,10]]},ne:{seat:8,mid:13,leg:[[14,15],[15,16],[15,16,17]]}};
// Your horse's colour and saddle (owner, Dec 24: "build all of them. And a black horse"; "make it so later we can have different
// saddle colors"). Coat: HORSE_COATS (js/world.js), picked at the stable master, saved, sent to other phones. Saddle: [cloth, edge],
// swapped in when the picture is made, so a new saddle is one more line here plus a way to pick it.
const HORSE_SADDLES={violet:['#4a2a6a','#c9a227']};
const SADDLE_KEYS=HORSE_SADDLES.violet.map(c=>Object.keys(HORSE_ARTP).find(k=>HORSE_ARTP[k]===c));
const saddlePal=s=>{const S=HORSE_SADDLES[s];if(!S||s==='violet')return HORSE_ARTP;const P=Object.assign({},HORSE_ARTP);SADDLE_KEYS.forEach((k,i)=>P[k]=S[i]);return P};
const rideCoat=e=>{const c=(!e||e===player?horse:e).coat;return HORSE_COATS.includes(c)?c:'chestnut'},rideSaddle=e=>(!e||e===player?horse:e).saddle||'violet';
const drawRidden=(sf,x,y,dir,e)=>{const c=rideCoat(e);drawHorse(c==='chestnut'?'ridden':'ridden_'+c,sf,x,y,dir,rideSaddle(e))};
function drawRein(x0,y0,x1,y1,sag){lx.fillStyle='#1e120a';const n=Math.max(Math.abs(x1-x0),Math.abs(y1-y0),1);
  for(let k=0;k<=n;k++){const t=k/n;lx.fillRect(Math.round(x0+(x1-x0)*t),Math.round(y0+(y1-y0)*t+Math.sin(t*Math.PI)*sag),1,1)}}
function drawMountedDiag(pim,moving,v,e,cls){
  const d=e.dir<0?-1:1,R=RIDE2[v],i=moving?Math.floor(time*1000/HORSE_T.trot)%6:0,st=moving?'_trot':'_stand',
    x0=Math.round(e.x)-15,yH=Math.round(e.y+1)-26,bob=moving?TROT_BY[(i+5)%6]:0,seat=yH+R.seat+bob,X=c=>d<0?x0+30-c:x0+c;
  drawRidden([v+st,i],e.x,e.y+1,d,e);
  // The rider from the same side: the 8-direction picture where this class has one, else today's front or back picture.
  const own=p8Img(d<0?v.replace('e','w'):v,e===player?null:e),im=own||pim,I=rideInfo(cls),C=rideCols(pim,I),off=im.h-(im.by||0)-18,top=I.crotch+off+1,
    pic=own?im.c:v==='ne'?riderBack(pim,cls):d<0?pim.f:pim.c,rx=X(R.mid)-(im.w>>1);
  // the leg on our side: thigh, shin, boot, a dark outline, the stirrup under the boot
  const P={},n=Math.max(2,I.n);R.leg[0].forEach(c=>P[c+','+(seat+1)]=I.robe?C.hem:C.trou);
  for(let k=2;k<=n;k++)R.leg[1].forEach(c=>P[c+','+(seat+k)]=C.trou);R.leg[2].forEach(c=>P[c+','+(seat+n+1)]=C.boot);
  const px=(c,y,col)=>{lx.fillStyle=col;lx.fillRect(X(c),y,1,1)},
    leg=()=>{for(const k in P){const [c,y]=k.split(',').map(Number);[[1,0],[-1,0],[0,1],[0,-1]].forEach(o=>{if(!P[(c+o[0])+','+(y+o[1])]&&y+o[1]>seat)px(c+o[0],y+o[1],'#0b0a0f')})}
      for(const k in P){const [c,y]=k.split(',').map(Number);px(c,y,P[k])}R.leg[1].forEach(c=>px(c,seat+n+2,'#5a5652'))};
  leg();if(top>0)lx.drawImage(pic,0,0,im.w,top,rx,seat-top+1,im.w,top);
  if(v==='se'){drawRidden(['se_front'+st,i],e.x,e.y+1,d,e); // its neck and head pass in front of you
    const G=HORSE_ART.ridden['se'+st][i];let b=null;G.forEach((r,y)=>{const x=r.lastIndexOf(HORSE_IRON);if(x>=0)b=[x,y+26-G.length]});
    if(b)drawRein(X(R.mid+3),seat-2,X(b[0]-1),yH+b[1],1.5)}
  else drawRein(X(R.mid+4),seat-3,X(R.mid+7),seat-4,0)}
// Coming toward you: a rein up each side of the neck, from the bit rings to your hands.
function drawReinsS(st,i,x0,yH,seat){const G=HORSE_ART.ridden['s'+st][i],y=G.findIndex(r=>r.indexOf(HORSE_IRON)>=0);if(y<0)return;
  const c=G[y].indexOf(HORSE_IRON),yb=yH+y+26-G.length-1;drawRein(x0+c-1,yb,x0+c-1,seat-1,0);drawRein(x0+21-c,yb,x0+21-c,seat-1,0)}
