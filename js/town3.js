// Town 1's little lives (Art 2, Dec 23): GARDEN2, the fenced garden you can walk into through a gate that swings (?gate3=1), and
// STALL2, the stable horses' ear wiggles, head shakes and the one that stands back in its stall (?stall3=1).
// Every look is a picture (js/data/town3.js, drawn by tools/town3/draw.py); this file only picks which one shows and when.
'use strict';
const T3Q=typeof location!=='undefined'?location.search:'',GATE3=/[?&]gate3=1\b/.test(T3Q),STALL3=/[?&]stall3=1\b/.test(T3Q);
const t3Imgs={};
function t3Img(k){if(t3Imgs[k])return t3Imgs[k];const P=TOWN3[k],c=document.createElement('canvas');c.width=P.w;c.height=P.h;const g=c.getContext('2d');
  drawPic((x,y,w,h,col)=>{g.fillStyle=col;g.fillRect(x,y,w,h)},P,-P.ox,-P.oy);return t3Imgs[k]={c:c,ox:P.ox,oy:P.oy}}

/* ---------- GARDEN2: the garden ---------- */
// All in px from the garden's top-left tile corner. The gate stands over the tile the worn path from the well ends at.
const G3={gx:40,gy:62,
  // what blocks: back fence with the crop beds in front of it, side fences, the beds either side of the aisle, the front fence either side of the gate
  solid:[[1,1,62,23],[1,1,5,64],[60,1,62,64],[5,23,31,47],[50,23,58,47],[1,59,32,64],[49,59,62,64]],
  // the standing pieces and the ground line each is sorted by, so you're drawn behind what's south of you and in front of the rest
  pieces:[['beans',22],['lavender',31],['scarecrow',41],['cabbages',39],['carrots',47],['front',62]]};
if(GATE3)OBJECT_SOLID.herb_garden=['####','##.#','##.#','....']; // tiles you can stand in; the real edges are G3.solid
function garden3(A,R,o){const X=o.x*T,Y=o.y*T;drawPic(R,TOWN3.ground,X,Y);if(!A||A.trees.some(t=>t.g3===o))return; // the soil, back and side fences stay in the ground
  const add=(im,y,b)=>{const e={tree:{c:im.c},prop:1,still:1,g3:o,x:X+im.ox,y:Y+y,px:X+im.ox,py:Y+im.oy,w:im.c.width,h:im.c.height,sx:0,sy:0,a:1};
    e.b=[e.px,e.py,e.px+e.w-1,e.py+e.h-1];A.trees.push(e);return e};
  G3.pieces.forEach(([k,y])=>add(t3Img(k),y));
  // the gate: its frames side by side on one strip (all in the same box); showing another frame only moves sx
  const F=GATE3_F.map(k=>TOWN3['gate_'+k]),x0=Math.min(...F.map(f=>f.ox)),y0=Math.min(...F.map(f=>f.oy)),w=Math.max(...F.map(f=>f.ox+f.w))-x0,h=Math.max(...F.map(f=>f.oy+f.h))-y0;
  const c=document.createElement('canvas');c.width=w*F.length;c.height=h;const g=c.getContext('2d');
  F.forEach((f,i)=>{const im=t3Img('gate_'+GATE3_F[i]);g.drawImage(im.c,i*w+im.ox-x0,im.oy-y0)});
  const e=add({c:c,ox:x0,oy:y0},G3.gy);e.w=w;e.b[2]=e.px+w-1;e.live=1; // live: drawn every frame, never baked into the still picture (js/render.js scCan)
  A.gate3={e:e,x:X+G3.gx,y:Y+G3.gy,i:0,side:0,st:'shut',t:0,k:0}}
// The hitbox (from hb2RefineGen, js/area.js): the garden's own boxes in place of its whole square.
function garden3Hits(A,hit,W){A.objs.forEach(o=>{if(o.kind!=='herb_garden')return;const X=o.x*T,Y=o.y*T,on=(x0,y0,x1,y1,v)=>{for(let y=y0;y<y1;y++)for(let x=x0;x<x1;x++)hit[(Y+y)*W+X+x]=v};
  on(-2,-8,65,66,0);G3.solid.forEach(b=>on(b[0],b[1],b[2],b[3],1))})}
// The gate's frames. in = pushed open into the garden, out = pushed out toward the path; 1 just moving ... 4 fully open, 5 a touch past.
const GATE3_F=['shut','in1','in2','in3','in4','in5','out1','out2','out3','out4','out5'];
const GATE3_OPEN=[[1,40],[2,45],[3,45],[5,80],[4,0]],GATE3_SHUT=[[3,70],[2,65],[1,55],[-1,80],[0,0]]; // [frame, ms]; -1: it swings a touch past shut before it rests
const gate3Last=new WeakMap();
// The gate swings away from whoever walks up to it (you, your pets, other players) and shuts behind them. It never blocks
// anybody, so nothing can get stuck on it. Looks only: each phone works it out from who it sees.
function gate3Tick(A,dt){const G=A.gate3,who=[player,pet,pet2];if(net.state==='on')peersHere().forEach(p=>who.push(p));
  let near=false,push=0;
  who.forEach(o=>{if(!o||o.dead>0)return;const L=gate3Last.get(o)||{x:o.x,y:o.y},dx=o.x-G.x,dy=o.y-G.y,vx=o.x-L.x,vy=o.y-L.y;gate3Last.set(o,{x:o.x,y:o.y});
    if(Math.abs(dx)<=14&&Math.abs(dy)<=16)near=true;
    // walking at it, not just past it along the fence
    if(!push&&Math.abs(dx)<=11&&(Math.abs(dy)<=3||Math.abs(dy)<=19&&vy*dy<0&&Math.abs(vy)>=Math.abs(vx)*0.8))push=dy>0?1:-1});
  const go=(st,k)=>{G.st=st;G.k=k;G.t=0};
  if(push&&G.st==='shut'){G.side=push;go('open',0);gate3Creak(G)}
  else if(push&&G.st==='close'&&GATE3_SHUT[G.k][0]>0)go('open',GATE3_SHUT[G.k][0]-1); // someone follows while it's closing: it swings back from where it is
  else if(G.st==='stand'){if(near||push)G.t=0;else if((G.t+=dt)>0.18){go('close',0)}}
  if(G.st==='open'||G.st==='close'){const K=G.st==='open'?GATE3_OPEN:GATE3_SHUT;G.t+=dt*1000;while(G.k<K.length-1&&G.t>=K[G.k][1]){G.t-=K[G.k][1];G.k++}
    if(G.k===K.length-1){const op=G.st==='open';G.i=K[G.k][0];go(op?'stand':'shut',0)}else G.i=K[G.k][0]}
  const s=G.i<0?-G.side:G.side,n=Math.abs(G.i),i=n?(s>0?n:n+5):0,e=G.e;
  e.sx=i*e.w;e.y=G.y+(s>0?-1:1)*[0,1,4,6,7,7][n]} // sorted by the middle of the leaf's foot
function gate3Creak(G){/* SOUND HOOK (Sound chat): a soft wooden creak, e.g. ambCritter('gate_creak',G.x,G.y) */}

/* ---------- STALL2: the stable's horses ---------- */
// The middle horse (the second chestnut, right of the big door) stands back in its stall; the other two look out over their doors.
const STALL3_BACK=1;
// [frame, ms]. The snort: the head goes up and blows, comes down, then shakes hard side to side (nose one way, crown the other, the ears
// trailing behind and flying out), slows and settles with a last ear flick.
const STALL3_SNORT=(()=>{const L=ms=>[['shL1',35],['shL2',ms],['midL',35]],R=ms=>[['shR1',35],['shR2',ms],['midR',35]];
  return [['lift1',130],['lift2',380],['lift1',90],['rest',60],...L(50),...R(50),...L(50),...R(50),...L(50),...R(55),['shL1',90],['midL',70],['shR1',90],['rest',220],['earL2',90],['earL1',80],['rest',0]]})();
const STALL3_EAR=s=>[['ear'+s+'1',70],['ear'+s+'2',110],['ear'+s+'1',60],['ear'+s+'2',90],['ear'+s+'1',70],['rest',0]];
const STALL3_BACKS=[
  [['swishL',150],['stand',90],['swishR',150],['stand',90],['swishL',160],['stand',0]],   // tail swishes at a fly
  [['hip',0]],                                                                             // shifts its weight, one hip dropped (stays that way till its next move)
  [['turn1',150],['turn2',1100],['turnear',90],['turn2',80],['turnear',90],['turn2',1300],['turn1',150],['stand',0]]]; // looks back at you over its flank
function stall3Tick(A,dt){const rnd=(a,b)=>a+Math.random()*(b-a);
  A.stalls.forEach((s,i)=>{const back=i%STABLE_STALLS.length===STALL3_BACK;
    if(!s.f){s.f=back?'stand':'rest';s.ear=rnd(1,5);s.snort=rnd(2,12);s.move=rnd(2,5)}
    if(s.q){s.qt+=dt*1000;while(s.q&&s.qt>=s.q[s.qi][1]){if(s.qi===s.q.length-1){s.q=null;break}s.qt-=s.q[s.qi][1];s.f=s.q[++s.qi][0];if(s.f==='lift2')ambCrit('horse',s)}return} // the snort's sound as the head is up
    const go=q=>{s.q=q;s.qi=0;s.qt=0;s.f=q[0][0]};
    if(back){if((s.move-=dt)<=0){s.move=rnd(4,9);const r=s.next!=null?s.next:Math.random()<0.4?2:Math.random()<0.6?0:1;s.next=null;go(STALL3_BACKS[r])}return}
    s.ear-=dt;s.snort-=dt;
    if(s.snort<=0){if(Math.hypot(s.x-player.x,s.y-player.y)<150&&!(player.dead>0)){s.snort=rnd(8,15);s.ear=Math.max(s.ear,2.5);go(STALL3_SNORT)}else s.snort=rnd(1,3)}
    else if(s.ear<=0){s.ear=rnd(3,8);go(STALL3_EAR(Math.random()<0.5?'L':'R'))}})}
function drawStalls3(A,e){lx.globalAlpha=e.a;A.stalls.forEach((s,i)=>{if(s.obj!==e.obj)return;const back=i%STABLE_STALLS.length===STALL3_BACK,im=t3Img((back?'back':s.coat)+'_'+(s.f||(back?'stand':'rest')));
  lx.drawImage(im.c,s.sx+im.ox,s.wt+6+im.oy)});lx.globalAlpha=1}
