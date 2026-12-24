// CRIT2 (draft behind ?crit2=1, owner Dec 14: the deer "jumped straight into the middle of a tree and a bush"; more life, "nothing crazy").
// Looks only: Math.random, never rng(). What it adds to js/critters.js:
// 1. A way round trees. An animal is drawn behind a tree while its feet are above the tree's foot line, in front of it below. Crossing that
//    line where its body touches the picture is what looked like walking through the trunk, so those cells are shut (fur2Cell 2): it has to
//    go round the side. Ground where leaves would cover part of it costs more (3), so it runs in the open and slips behind at the end.
// 2. Pairs: two of a kind living within 4 tiles. One bolts and the other follows a beat later to its own spot; they take turns looking up.
// 3. Calm habits, a little different for each animal: tugging at the grass, slow grazing steps, head up, ear and tail flicks, a look round;
//    a rabbit sits up, washes its face, flicks an ear.
'use strict';
let fur2K='deer'; // whose size the ground is measured for (set as each animal's turn comes)
const FUR2_W={deer:6,rabbit:4},FUR2_H={deer:9,rabbit:5};
// Is there a solid pixel of tree or prop t inside this box?
function fur2Hits(t,x0,y0,x1,y1){const M=furMask(t.tree.c),w=t.prop?t.w:M.w,h=t.prop?t.h:M.a.length/M.w,sx=t.prop?t.sx:0,sy=t.prop?t.sy:0;
  const a=Math.max(0,x0-t.px),b=Math.min(w-1,x1-t.px),c=Math.max(0,y0-t.py),d=Math.min(h-1,y1-t.py);
  for(let v=c;v<=d;v++)for(let u=a;u<=b;u++)if(M.a[(v+sy)*M.w+u+sx])return true;return false}
// The trees and props near a spot, from 64 px squares made once per area (again if its tree list changes).
function fur2Trees(A){if(A.fur2&&A.fur2.L===A.trees&&A.fur2.n===A.trees.length)return A.fur2;
  const F=A.fur2={L:A.trees,n:A.trees.length,g:new Map(),deer:new Uint8Array(A.w*A.h*16),rabbit:new Uint8Array(A.w*A.h*16)};
  A.trees.forEach(t=>{if(!t.tree||!t.tree.c)return;for(let j=t.b[1]>>6;j<=t.b[3]>>6;j++)for(let i=t.b[0]>>6;i<=t.b[2]>>6;i++){const k=j*4096+i;let l=F.g.get(k);if(!l)F.g.set(k,l=[]);l.push(t)}});
  return F}
// 1 open ground, 2 shut (it would pass through a trunk or a skirt of branches here), 3 partly behind leaves. Worked out once a cell.
function fur2Cell(A,i,j){const w=A.w*T/FUR_C,h=A.h*T/FUR_C;if(i<0||j<0||i>=w||j>=h)return 2;const F=fur2Trees(A),N=F[fur2K],k=j*w+i;if(N[k])return N[k];
  const x=i*FUR_C+2,y=j*FUR_C+2,W=FUR2_W[fur2K],H=FUR2_H[fur2K];let r=1;
  for(let b=(y-H)>>6;b<=(y+2)>>6&&r!==2;b++)for(let a=(x-W)>>6;a<=(x+W)>>6&&r!==2;a++){const L=F.g.get(b*4096+a);if(!L)continue;
    for(const t of L){if(t.b[0]>x+W||t.b[2]<x-W||t.b[1]>y||t.b[3]<y-H-2)continue;
      if(Math.abs(t.y-y)<=2.5){if(fur2Hits(t,x-W,y-H,x+W,y)){r=2;break}}
      else if(r===1&&t.y>y&&fur2Hits(t,x-W+1,y-H+1,x+W-1,y))r=3}}
  return N[k]=r}
const fur2Cost=(A,i,j)=>fur2Cell(A,i,j)===3?6:0;
if(CRIT2){
  const open0=furOpen,sight0=furSight,ready0=furReady,tick0=furTick;
  furOpen=(A,i,j)=>open0(A,i,j)&&fur2Cell(A,i,j)!==2;
  // A straight leg between two open spots stays in the open.
  furSight=(A,ax,ay,bx,by,avoid)=>{if(!sight0(A,ax,ay,bx,by,avoid))return false;const at=(x,y)=>fur2Cell(A,Math.floor(x/FUR_C),Math.floor(y/FUR_C));
    if(at(ax,ay)===3||at(bx,by)===3)return Math.hypot(bx-ax,by-ay)<24;const n=Math.ceil(Math.hypot(bx-ax,by-ay)/3);
    for(let i=1;i<n;i++)if(at(ax+(bx-ax)*i/n,ay+(by-ay)*i/n)===3)return false;return true};
  furReady=(A,c,all)=>{fur2K=c.kind;ready0(A,c,all)};
  furTick=(A,c,dt,d,home)=>{fur2K=c.kind;if(!c.pals)fur2Meet(A,c);
    if(c.scare>0){c.scare-=dt;if(c.scare<=0&&(c.st==='sit'||c.st==='back')&&furBolt(A,c,false))return}
    if(c.kind==='deer'&&(c.st!=='sit'&&!c.gz||c.alert))c.hd=Math.min(1,c.hd+dt/0.16);
    if(c.ear>0)c.ear-=dt;else if((c.nextEar-=dt)<0){c.ear=0.34;c.nextEar=vr(1.5,6)*c.pace}
    if(c.st!=='sit'&&!c.local)c.act=null;tick0(A,c,dt,d,home)}}
// Its own ways, and who it lives with.
function fur2Meet(A,c){c.pals=A.crit.filter(o=>o!==c&&o.kind===c.kind&&Math.hypot(o.hx-c.hx,o.hy-c.hy)<72);
  c.pace=vr(0.75,1.4);c.wary=vr(0.6,1.5);c.roam=vr(0.7,1.7);c.hd=0;c.ear=0;c.nextEar=vr(1,5);c.scare=0;c.act=null}
const fur2End=c=>c.pth&&c.pth.length?c.pth[c.pth.length-1]:c;
// Its friend's hiding place is taken: two don't stand in each other.
const fur2Taken=(c,s)=>!!c.pals&&c.pals.some(o=>{if(o.st!=='run'&&o.st!=='hide')return false;const e=fur2End(o);return Math.abs(e.x-s.x)<18&&Math.abs(e.y-s.y)<9});
function fur2Herd(c){(c.pals||[]).forEach(o=>{if((o.st==='sit'||o.st==='back')&&!(o.scare>0)&&Math.hypot(o.x-c.x,o.y-c.y)<110)o.scare=vr(0.12,0.4)})}
// Nowhere to hide and the edge of the screen is far: the spot farthest from you that it can reach, if that's a real way off.
function fur2Far(R,c){let k=-1,bv=Math.hypot(c.x-player.x,c.y-player.y)+70;for(const q of R.out){const v=Math.hypot(R.x(q)-player.x,R.y(q)-player.y);if(v>bv){bv=v;k=q}}return k}
// At home, nobody near: one small thing after another.
function fur2Calm(A,c,dt){const a=c.act;
  if(c.kind==='deer'){const goal=a&&a.k==='up'?1:0;c.hd=goal?Math.min(1,c.hd+dt/0.2):Math.max(0,c.hd-dt/0.3)}
  if(a){a.t+=dt;if(a.t<a.T)return}
  const watch=c.pals.some(o=>o.act&&o.act.k==='up'),r=Math.random()*(1+c.roam+c.wary),step=r<c.roam,up=!watch&&!(a&&a.k==='up')&&r>1+c.roam; // one of a pair keeps watch at a time
  if(step&&(!a||a.k!=='step')){const x=c.hx+vr(-10,10),y=c.hy+vr(-5,5),D=Math.hypot(x-c.x,y-c.y);
    if(D>4&&furSight(A,c.x,c.y,x,y,0)){c.act={k:'step',t:0,T:0};c.pth=[{x,y}];c.st='back';c.local=1;c.gz=1;c.gait=null;c.rest=0;return}}
  if(c.kind==='deer')c.act=up?{k:'up',t:0,T:vr(1.8,4)*c.pace,look:Math.random()<0.5?vr(0.7,1.2):0,tail:Math.random()<0.5?vr(0.4,1.4):0}:{k:'eat',t:0,T:vr(2.2,5)*c.pace};
  else c.act=up?{k:'up',t:0,T:vr(1.6,3.4)*c.pace,wash:Math.random()<0.4}:Math.random()<0.6?{k:'eat',t:0,T:vr(1,2.6)*c.pace}:{k:'rest',t:0,T:vr(1,3)*c.pace}}
/* ---------- Pictures: the same animals and coats, one small part moved (bottom-middle on x,y, facing right) ---------- */
const DEER_TOP=DEER.slice(3),DEER_LOW=DEER_GRAZE.slice(0,3),
D2_EAR=['..........kkk.','.........kLLLk','..........kLkk'].concat(DEER_TOP), // the ear goes back
D2_LOOK=['........k....k','........kkLLkk','.........kLLk.','..k.......kLk.'].concat(DEER.slice(4)), // facing out of the screen, both ears out
D2_TAIL=DEER.slice(0,2).concat(['..k.......kLkk','.kwk......kLk.','..wkkkkkkkLLk.'],DEER.slice(5)), // the white tail flips up
D2_MID=['..............','..............','...........kk.','..k.......kLLk','.kwkkkkkkkLLkk','.kLLLLLLLLLkk.'].concat(DEER.slice(6)), // on the way up or down
D2_TUG=DEER_LOW.concat(['..k...........','.kwkkkkkkkkkk.','.kLLLLLLLLLLLk','.kDDDDDDDDDLLk','..kDDDDDDDkkk.','..kk.k..k.kk..','..k..k..k..k..']), // the head comes up a pixel, pulling
D2_GEAR=DEER_LOW.concat(['..k.......kk..','.kwkkkkkkkLkk.'],DEER_GRAZE.slice(5)), // an ear up while she eats
D2_GWALK=DEER_WALK.map(W=>DEER_GRAZE.map((r,j)=>j<8?r:[...r].map((ch,i)=>i>=10&&ch!=='.'&&j===8?ch:W[j][i]).join(''))); // steps with her nose in the grass
const R2_EAR=['....kk..'].concat(RABBIT.slice(1)),R2_UPEAR=['.......','....kkk'].concat(RAB_UP.slice(2)),
R2_WASH=RAB_UP.slice(0,3).concat(['..kRRRk'],RAB_UP.slice(4)),R2_WASH2=RAB_UP.slice(0,4).concat(['.kRRRRk'],RAB_UP.slice(5));
const fur2Ear=c=>c.ear>0&&(c.ear>0.24||c.ear<0.1); // twice, quick
function fur2Frame(c){const a=c.act;if(c.st==='run'||c.st==='hide'||!c.pals)return null;
  if(c.kind==='rabbit'){if(c.st!=='sit')return null;
    if(!a||a.k==='step'||a.k==='rest')return fur2Ear(c)?R2_EAR:RABBIT;
    if(a.k==='eat')return Math.floor(a.t*7)%2?RABBIT_NIB:RABBIT;
    if(a.t<0.12||a.t>a.T-0.12)return R2_EAR;
    if(a.wash&&a.t>0.6&&a.t<a.T-0.5)return Math.floor(a.t*6)%2?R2_WASH:R2_WASH2;
    return fur2Ear(c)?R2_UPEAR:RAB_UP}
  if(c.st==='back'){if(c.gait&&c.local&&c.gz)return D2_GWALK[Math.floor(c.gait.w/3)%4];if(c.gait)return null}
  if(c.hd<0.25){if(!a||a.k!=='eat')return DEER_GRAZE;const u=a.t%1.7;return fur2Ear(c)?D2_GEAR:u<0.9&&Math.floor(u/0.18)%2?D2_TUG:DEER_GRAZE}
  if(c.hd<0.8)return D2_MID;
  if(fur2Ear(c))return D2_EAR;
  if(c.st==='sit'&&!c.alert&&a){if(a.look&&a.t>a.look&&a.t<a.look+1)return D2_LOOK;if(a.tail&&a.t>a.tail&&a.t<a.tail+0.6&&Math.floor((a.t-a.tail)*7)%2===0)return D2_TAIL}
  return DEER}
