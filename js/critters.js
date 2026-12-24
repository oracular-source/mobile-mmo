// Rabbits and deer (CR1, owner Dec 14): they bolt for real cover, stay there, and wander back out of it later. Looks only.
'use strict';
// Nothing pops in or out of view. A spooked one picks cover it can really run to: a spot where every pixel of it is covered by
// a crown, bush or building that is drawn in front of it (checked on the pictures themselves). It stays crouched there, still
// drawn, so it can't vanish: walk round the tree and it bolts again. With no cover in reach it runs until it's off your screen.
// Later it comes out of the same cover, calmly: the rabbit a few hops at a time with a pause to sniff, the deer a few steps at
// a time with her head up in between. Only when neither it nor its home spot can be seen is it simply put back home.
// States: sit (home) > run > hide (in cover) or gone (off the screen, only a timer) > back > sit. Math.random only, never rng().
// near: bolts when you're this close; look: watches you; calm: you must be this far from its home before it comes back
// (hold: closer than this and it waits where it is). run > top: px a second, always faster than you, even on a horse.
const FUR_T={
  rabbit:{near:40,look:0,calm:84,hold:56,wait:[10,14],run:78,top:130,beat:0.224,high:4,snd:'rabbit',step:'rabbit_hop',cov:null},
  deer:{near:56,look:96,calm:116,hold:80,wait:[14,19],run:92,top:140,beat:0.349,high:6,snd:null,step:'deer_hoof',cov:'deer_cover'}};
const CRIT2=/[?&]crit2=1/.test(location.search); // CRIT2 (draft, Dec 23): round the trunk, never through it; pairs; calmer, more varied (js/critters2.js)
const FUR_C=4,FUR_R=56; // grid: 4 px cells, searched up to 56 cells (14 tiles) each way
const furUnseen=(x,y,m)=>!crowSeen(x,y-5,m+8);
// Which 4 px cells it can stand on: not solid, not water (deep or wadeable). Worked out as needed and kept per area.
function furOpen(A,i,j){const w=A.w*T/FUR_C,h=A.h*T/FUR_C;if(i<1||j<1||i>=w-1||j>=h-1)return false;
  const N=A.furNav||(A.furNav=new Uint8Array(w*h)),k=j*w+i;if(N[k])return N[k]===1;
  const x=i*FUR_C+2,y=j*FUR_C+2,sl=A.slow&&A.slow[Math.floor(y/T)*A.w+Math.floor(x/T)];
  const ok=!blocked(x,y)&&!blocked(x-2,y)&&!blocked(x+2,y)&&!wetAt(x,y)&&!sl;N[k]=ok?1:2;return ok}
// Every cell it can run to from (x,y), nearest first, with the way there (costs 5 straight, 7 diagonal per cell = 4 px).
// avoid: how close to you the way may pass.
function furReach(A,x,y,avoid){return finishGen(furReachGen(A,x,y,avoid))}
// NEW1: the same search, pausing every 1500 cells (a critter's look round on arrival, furScout).
function* furReachGen(A,x,y,avoid){let np=0;const n=FUR_R*2+1,ci=Math.floor(x/FUR_C),cj=Math.floor(y/FUR_C),D=new Uint16Array(n*n).fill(65535),V=new Int32Array(n*n).fill(-1),out=[],B=[];
  let si=0,sj=0,bd=1e9;for(let b=-3;b<=3;b++)for(let a=-3;a<=3;a++)if(furOpen(A,ci+a,cj+b)&&a*a+b*b<bd){bd=a*a+b*b;si=a;sj=b}
  if(bd===1e9)return null;const s=(sj+FUR_R)*n+si+FUR_R;D[s]=0;B[0]=[s];
  for(let d=0;d<B.length;d++){const L=B[d];if(!L)continue;for(let q=0;q<L.length;q++){const k=L[q];if(D[k]!==d)continue;
    const a=k%n,b=(k/n)|0;out.push(k);if(++np%1500===0)yield;
    for(let m=0;m<8;m++){const dx=PATH_DIRS[m][0],dy=PATH_DIRS[m][1],a2=a+dx,b2=b+dy;if(a2<0||b2<0||a2>=n||b2>=n)continue;
      const i=ci+a-FUR_R,j=cj+b-FUR_R,k2=b2*n+a2,nd=d+(dx&&dy?7:5)+(CRIT2?fur2Cost(A,i+dx,j+dy):0);if(nd>=D[k2]||!furOpen(A,i+dx,j+dy))continue;
      if(dx&&dy&&!(furOpen(A,i+dx,j)&&furOpen(A,i,j+dy)))continue;
      if(avoid&&Math.hypot((i+dx)*FUR_C+2-player.x,(j+dy)*FUR_C+2-player.y)<avoid)continue;
      D[k2]=nd;V[k2]=k;(B[nd]=B[nd]||[]).push(k2)}}B[d]=null}
  return{n,ci,cj,D,V,out,x:k=>(ci+k%n-FUR_R)*FUR_C+2,y:k=>(cj+((k/n)|0)-FUR_R)*FUR_C+2,at:(X,Y)=>{const a=Math.floor(X/FUR_C)-ci+FUR_R,b=Math.floor(Y/FUR_C)-cj+FUR_R;return a<0||b<0||a>=n||b>=n?-1:b*n+a}}}
const furPx=c=>c*FUR_C/5; // a path cost in pixels
// Can it go straight from a to b?
function furSight(A,ax,ay,bx,by,avoid){const d=Math.hypot(bx-ax,by-ay),n=Math.ceil(d/2);for(let i=0;i<=n;i++){const x=ax+(bx-ax)*i/n,y=ay+(by-ay)*i/n;
  if(!furOpen(A,Math.floor(x/FUR_C),Math.floor(y/FUR_C))||(avoid&&i>2&&Math.hypot(x-player.x,y-player.y)<avoid))return false}return true}
// The way from the search's start to cell k as a few straight legs. back: the other way round (from k to the start).
function furPath(A,R,k,back,avoid){const p=[];for(let q=k;q>=0;q=R.V[q])p.push({x:R.x(q),y:R.y(q)});if(!back)p.reverse();
  const o=[];let i=0;while(i<p.length-1){let j=Math.min(p.length-1,i+40);while(j>i+1&&!furSight(A,p[i].x,p[i].y,p[j].x,p[j].y,avoid))j--;o.push(p[j]);i=j}
  return o.length?o:[p[0]]}
/* ---------- What really hides it ---------- */
const furMasks=new WeakMap(); // each tree or prop picture -> which of its pixels are solid
function furMask(cv){let m=furMasks.get(cv);if(!m){const d=cv.getContext('2d').getImageData(0,0,cv.width,cv.height).data;m={w:cv.width,a:new Uint8Array(cv.width*cv.height)};
  for(let i=0;i<m.a.length;i++)m.a[i]=d[i*4+3]>=250?1:0;furMasks.set(cv,m)}return m}
const FUR_SHAPE={}; // the pixels it fills standing still, facing either way: [x,y,...] from its feet
function furShape(kind){if(FUR_SHAPE[kind])return FUR_SHAPE[kind];const G=kind==='deer'?DEER:RABBIT,w=G[0].length,s=new Set();
  G.forEach((r,j)=>{for(let i=0;i<w;i++)if(r[i]!=='.'){s.add((i-(w>>1))+','+(j-G.length));s.add((w-1-i-(w>>1))+','+(j-G.length))}});
  return FUR_SHAPE[kind]=[...s].map(q=>q.split(',').map(Number))}
// Is all of it covered at (x,y) by pictures sorted in front of it? live: as drawn right now (a crown that has gone see-through
// because you're behind it hides nothing).
function furHidden(kind,x,y,near,live){const S=furShape(kind),X=Math.round(x),Y=Math.round(y),w=kind==='deer'?7:4,h=kind==='deer'?10:6;
  const L=near.filter(t=>t.y>y+0.5&&t.b[0]<=X+w&&t.b[2]>=X-w&&t.b[1]<=Y&&t.b[3]>=Y-h&&!(live&&t.a<0.99));if(!L.length)return false;
  return S.every(([a,b])=>L.some(t=>{const M=furMask(t.tree.c),u=X+a-t.px,v=Y+b-t.py;
    return t.prop?u>=0&&v>=0&&u<t.w&&v<t.h&&M.a[(v+t.sy)*M.w+u+t.sx]===1:u>=0&&v>=0&&u<M.w&&v*M.w+u<M.a.length&&M.a[v*M.w+u]===1}))}
// Every hiding spot it can reach from home. Done a little at a time while it grazes, so nothing stutters when it bolts.
function* furScout(A,c){const r=FUR_R*FUR_C+24;
  c.near=A.trees.filter(t=>t.tree&&t.tree.c&&t.b[0]<c.hx+r&&t.b[2]>c.hx-r&&t.b[1]<c.hy+r&&t.b[3]>c.hy-r);c.spots=[];yield;
  // NEW1 (owner, Dec 18): look at the ground round it a row at a time first (furOpen keeps each answer), so the search below
  // doesn't test ~13,000 cells in one frame.
  {const ci=Math.floor(c.hx/FUR_C),cj=Math.floor(c.hy/FUR_C);for(let j=cj-FUR_R-1;j<=cj+FUR_R+1;j++){for(let i=ci-FUR_R-1;i<=ci+FUR_R+1;i++)furOpen(A,i,j);if(j%(CRIT2?2:8)===0)yield}}
  const R=yield* furReachGen(A,c.hx,c.hy,0);if(!R)return;yield;
  let t0=performance.now();for(let i=0;i<R.out.length;i++){const x=R.x(R.out[i]),y=R.y(R.out[i]);if(furHidden(c.kind,x,y,c.near,false))c.spots.push({x,y});if(performance.now()-t0>1){yield;t0=performance.now()}}} // NEW1: about 1 ms a step, however slow the phone
let furStepT=-1; // NEW1 (owner, Dec 18): the tick a critter last scouted its cover
function furReady(A,c,all){if(c.scouted)return;const g=c.scout||(c.scout=furScout(A,c));do{if(g.next().done){c.scouted=1;c.scout=null}}while(all&&!c.scouted)}
/* ---------- What it does ---------- */
// Off it goes: the nearest good cover away from you, else off the screen. False if you've got it cornered.
function furBolt(A,c,again){const K=FUR_T[c.kind];furReady(A,c,true);const d=Math.hypot(c.x-player.x,c.y-player.y);
  for(const av of [Math.min(d*0.8,K.near*0.8),Math.min(d*0.5,16)]){const R=furReach(A,c.x,c.y,av);if(!R)continue;
    const S=[];c.spots.forEach(s=>{const k=R.at(s.x,s.y);if(k<0||R.D[k]===65535)return;const p=furPx(R.D[k]),dp=Math.hypot(s.x-player.x,s.y-player.y);
      if(p<26||p>230||dp<K.near+16||CRIT2&&fur2Taken(c,s))return;S.push({k,v:p+Math.max(0,K.near+60-dp)*1.5})});
    S.sort((a,b)=>a.v-b.v);let k=-1,hid=false;
    for(const s of S)if(furHidden(c.kind,R.x(s.k),R.y(s.k),c.near,true)){k=s.k;hid=true;break}
    if(k<0)for(const q of R.out)if(furUnseen(R.x(q),R.y(q),30)){k=q;break}
    if(k<0&&CRIT2)k=fur2Far(R,c); // a wide screen: keep going away from you until it's off it
    if(k<0)continue;
    c.pth=furPath(A,R,k,false,av);c.hid=hid;c.local=0;c.gait=null;c.rest=0;c.nib=0;
    if(c.st!=='run'){c.st='run';c.t=0;c.bt=0;if(CRIT2)fur2Herd(c);if(K.snd&&!again)ambCrit(K.snd,c)}return true}
  return false}
// Move it q px along its way; true at the end.
function furAlong(c,q){while(c.pth&&c.pth.length){const p=c.pth[0],dx=p.x-c.x,dy=p.y-c.y,d=Math.hypot(dx,dy);if(Math.abs(dx)>2&&Math.abs(dx)>Math.abs(dy)*0.25)c.dir=dx>0?1:-1;
    if(d>q){c.x+=dx/d*q;c.y+=dy/d*q;return false}c.x=p.x;c.y=p.y;q-=d;c.pth.shift()}return true}
function furHome(c){c.st='sit';c.t=0;c.x=c.hx;c.y=c.hy;c.jump=0;c.gait=null;c.hop=vr(2,5);c.up=0;c.nib=0}
// Time to come back: from its cover, or (it left the screen) from the nearest place to where it went that you can't see.
function furReturn(A,c){const K=FUR_T[c.kind],R=furReach(A,c.hx,c.hy,K.near+14);let k=-1;if(R){
    if(c.st==='hide'){k=R.at(c.x,c.y);if(k>=0&&R.D[k]===65535)k=-1}
    else{let bv=1e9;for(const q of R.out){const x=R.x(q),y=R.y(q),v=furPx(R.D[q])+0.5*Math.hypot(x-c.x,y-c.y);if(v<bv&&furUnseen(x,y,14)){bv=v;k=q}}
      c.spots.forEach(s=>{const q=R.at(s.x,s.y);if(q<0||R.D[q]===65535)return;const v=furPx(R.D[q])+0.5*Math.hypot(s.x-c.x,s.y-c.y)-40;if(v<bv&&furHidden(c.kind,s.x,s.y,c.near,true)){bv=v;k=q}})}}
  if(k<0){c.wait=c.t+3;return} // you're in the way: try again in a bit
  if(c.st==='gone'){c.x=R.x(k);c.y=R.y(k)}
  c.pth=furPath(A,R,k,true,K.near+14);c.pth.push({x:c.hx,y:c.hy});c.st='back';c.t=0;c.gait=null;c.rest=vr(0.2,0.6);c.saw=0}
// The calm way home, or a step or two round it: hops for the rabbit, a walk for the deer, with rests in between.
function furWander(c,dt){c.jump=0;
  if(c.rest>0){c.rest-=dt;return false}
  if(c.kind==='rabbit'){if(!c.gait)c.gait={n:2+Math.floor(Math.random()*3),t:0};const g=c.gait;g.t+=dt;
    if(g.t<0.3){const u=Math.max(0,(g.t-0.05)/0.25);c.jump=Math.sin(u*Math.PI)*2.4;return furAlong(c,g.t>0.05?9/0.25*dt:0)?(c.gait=null,c.jump=0,true):false}
    if(g.t>0.4){g.t=0;if(--g.n<=0){c.gait=null;c.rest=vr(0.9,2.2);c.nib=c.rest-0.3;c.sniff=Math.random()<0.5}}return false}
  if(!c.gait)c.gait={q:vr(16,30),w:0};const g=c.gait,s=15*dt;g.q-=s;g.w+=s;
  if(furAlong(c,s)){c.gait=null;return true}
  if(g.q<=0){c.gait=null;c.rest=vr(1.2,2.6)}return false}
function furTick(A,c,dt,d,home){const K=FUR_T[c.kind];
  if(c.st==='gone'||c.st==='hide'){
    if(c.st==='hide'&&d<K.near+40){c.look0=(c.look0||0)-dt; // you've come looking: it's still in there, and goes when you're close or its cover gives it away
      if(d<K.near||(c.look0<=0&&!furUnseen(c.x,c.y,0)&&(c.look0=0.2,!furHidden(c.kind,c.x,c.y,c.near,true)))){furBolt(A,c,false);return}}
    if(c.t<c.wait)return;
    if(furUnseen(c.hx,c.hy,24)&&(c.st==='gone'||furUnseen(c.x,c.y,24))){furHome(c);return} // nobody can see it or its spot
    if(home>K.calm&&d>K.near+20)furReturn(A,c);return}
  if(c.st==='run'){
    const v=Math.min(K.top,K.run+Math.max(0,c.t-0.8)*26),b0=Math.floor(c.bt);c.bt+=dt/K.beat;if(Math.floor(c.bt)>b0)ambCrit(K.step,c); // heard as each bound lands
    const u=(c.bt%1-0.17)/0.83;c.jump=u>0?Math.sin(u*Math.PI)*K.high:0;
    if(c.cd>0)c.cd-=dt;const p=c.pth[0];
    if(p&&d<K.near*0.9&&!(c.cd>0)&&(p.x-c.x)*(player.x-c.x)+(p.y-c.y)*(player.y-c.y)>0){c.cd=0.5;furBolt(A,c,true)} // you've cut it off
    const end=furAlong(c,v*dt);
    if(!c.hid&&furUnseen(c.x,c.y,14)){c.st='gone';c.t=0;c.jump=0;c.wait=vr(K.wait[0],K.wait[1]);return}
    if(end){if(c.hid&&(furUnseen(c.x,c.y,0)||furHidden(c.kind,c.x,c.y,c.near,true))){c.st='hide';c.t=0;c.jump=0;c.look0=0.2;c.wait=vr(K.wait[0],K.wait[1]);if(K.cov)ambCrit(K.cov,c);return}
      if(!furBolt(A,c,true)){c.st='back';c.gait=null;c.rest=0.5;c.jump=0;c.pth=[{x:c.x,y:c.y}]}} // nowhere left: it stands and watches you, and tries again
    return}
  // sit and back: on its feet, taking it easy
  if(c.st==='sit'&&!c.scouted&&d<340&&furStepT!==time){furStepT=time;furReady(A,c,false)} // NEW1: one critter's look-round a tick, not every one in sight on the tick you arrive
  if(d<K.near){if(!(c.cd>0)){if(furBolt(A,c,false))return;c.cd=0.4}}if(c.cd>0)c.cd-=dt;
  if(c.nib>0)c.nib-=dt;if(c.up>0)c.up-=dt;
  c.alert=K.look>0&&d<K.look;
  if(c.st==='sit'){if(c.alert){c.dir=player.x>c.x?1:-1;return}
    if(CRIT2){fur2Calm(A,c,dt);return}
    c.hop-=dt;if(c.hop<=0){c.hop=c.kind==='rabbit'?vr(1.5,5):vr(2,6);const step=Math.random()<(c.kind==='rabbit'?0.4:0.3);
      if(step){const x=c.hx+vr(-10,10),y=c.hy+vr(-5,5);if(Math.hypot(x-c.x,y-c.y)>4&&furSight(A,c.x,c.y,x,y,0)){c.pth=[{x,y}];c.st='back';c.local=1;c.gait=null;c.rest=0}}
      else if(c.kind==='rabbit'){c.nib=0.6;c.sniff=Math.random()<0.25}else c.up=Math.random()<0.4?vr(1,2.5):0}
    return}
  if(!c.local&&furUnseen(c.x,c.y,24)&&furUnseen(c.hx,c.hy,24)){furHome(c);return}
  if(!c.local&&home<K.hold||c.alert&&c.saw<2.5){if(c.alert){c.saw+=dt;c.dir=player.x>c.x?1:-1}c.gait=null;c.jump=0;c.rest=Math.max(c.rest||0,0.5);c.nib=0;return} // waits for you to go; the deer stares first
  if(!c.alert)c.saw=0;
  if(furWander(c,CRIT2&&c.local&&c.gz?dt*0.55:dt)){const far=Math.hypot(c.x-c.hx,c.y-c.hy)>14;c.local=0;if(far){c.st='hide';c.t=0;c.look0=0;c.wait=1;return} // it was cornered out here: head home when you've left
    c.st='sit';c.t=0;c.hop=vr(1.5,4);c.up=c.kind==='deer'?vr(0.6,1.4):0}}
/* ---------- Pictures (bottom-middle on x,y, facing right; same coats as RABBIT and DEER in js/world.js) ---------- */
// The rabbit's bound: hind legs kick (body tipped up), the long stretch with ears laid back, then bunched up as it lands. Up on
// its haunches to sniff. The deer's bound: gathered (all feet under an arched back), the kick, the stretch, front feet down;
// white tail up like a flag the whole way. Her walk is four steps with the head carried forward.
const RAB_KICK=['.......kk.','.....kkRk.','....kRRRRk','.kkkRRRRkk','kwRRRRrrk.','krrrrrkk..','kkkk......'],
RAB_STRETCH=['...kkkk....','...kRRRkkk.','.kkkkkRRRRk','kwRRRRRRRkk','krrrrrrrkk.','kk.kkkk..kk'],
RAB_LAND=['....kkk..','.kkk.kRkk','kwRRkkRRk','krRRRRRkk','.krrrrrk.','..kk.k.k.'],
RAB_UP=['....kk.','....kRk','...kRRk','..kRRkk','.kRRRk.','kwrrrk.','.kkkkk.'],
DEER_GATHER=['...........kk..','..........kkLLk','...kk....kLLLkk','..kwkkkkkkLLk..','..kkLLLLLLLLk..','..kLLLLLLLLDk..','..kDDDDDDDDk...','...kDDkkkDDk...','....kDk.kDk....','.....kk.kk.....','.....k...k.....'],
DEER_KICK=['............kk.','...........kLLk','..........kLLkk','.kk......kLLk..','.kwkkkkkkLLLk..','..kLLLLLLLLDkk.','.kDLLLLDDDDkkDk','.kDDDDDDkkk..k.','kDkkkkkk.......','kk.............','k..............'],
DEER_FLY=['.............kk.','............kLLk','.kk........kLLkk','.kwk......kLLk..','..kkkkkkkkLLLk..','..kLLLLLLLLLDkk.','.kDDDDDDDDDDkDDk','kDkkDDDDDDkk..kk','kk..kkkkkk......'],
DEER_LAND=['............kk.','.kk........kLLk','.kwkk.....kLLkk','..kLLkkkkkLLk..','..kLLLLLLLLLk..','...kDDDDDLLDk..','...kkDDDDDDDk..','..kDkkkkkDkDk..','..kk....kk.k...','........k..k...'];
const DEER_WALK=[['..kkk...k.kk..','.k..k..k....k.'],['..kkk...kkk...','...kk...k.k...'],['..kk.k..kkk...','..k...k.k..k..'],['..kkk...k.kk..','..k.k....kk...']]
  .map(l=>['..............','...........kk.','..........kLLk','..k......kLLkk','.kwkkkkkkLLLk.','.kLLLLLLLLLk..','.kDDDDDDDDDk..','..kDDDDDDDk...'].concat(l));
function furFrame(c){const b=c.bt%1;if(CRIT2){const G=fur2Frame(c);if(G)return G}
  if(c.kind==='rabbit'){if(c.st==='run')return b<0.17||b>0.86?RAB_LAND:b<0.36?RAB_KICK:RAB_STRETCH;
    if(c.gait&&c.st==='back'){const t=c.gait.t;return t>0.05&&t<0.13?RAB_KICK:t>=0.13&&t<0.24?RAB_STRETCH:t>=0.24&&t<0.32?RAB_LAND:RABBIT}
    return c.nib>0&&c.st!=='hide'?(c.sniff?RAB_UP:Math.floor(time*8)%2?RABBIT_NIB:RABBIT):RABBIT}
  if(c.st==='run')return b<0.17?DEER_GATHER:b<0.36?DEER_KICK:b<0.8?DEER_FLY:DEER_LAND;
  if(c.gait&&c.st==='back')return DEER_WALK[Math.floor(c.gait.w/3)%4];
  return c.st!=='sit'||c.alert||c.up>0?DEER:DEER_GRAZE}
function drawFur(c){const up=c.jump||0;
  if(up>0.6){const w=c.kind==='deer'?9:6;lx.globalAlpha=0.34;lx.fillStyle='#050607';lx.fillRect(Math.round(c.x)-(w>>1),Math.round(c.y)-1,w,1);if(up<4)lx.fillRect(Math.round(c.x)-(w>>1)+1,Math.round(c.y),w-2,1);lx.globalAlpha=1} // its shadow stays on the ground
  critGrid(furFrame(c),c.x,c.y-up,c.dir)}
