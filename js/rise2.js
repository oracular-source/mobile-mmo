// The dead getting up, real frames (Art 2, Dec 23; owner's cards of Dec 14). Pictures: js/data/rise2.js (tools/rise2/draw.py).
// Looks only: who wakes, when, and the 0.9 s it takes (LIE.up, js/world.js lieUp) stay as they are. Off unless switched on:
//   (live)       the corpse climbs out of the open grave; the skeletons put themselves back together out of a clear heap
//   ?bonefall2=1 DRAFT: a crypt skeleton's death made of the same pieces
//   (live)       the cistern's corpses (Dungeon 1, floor 2) are drowned monks: 8 directions, rise, grab, death (js/data/drowned8.js)
const RISE2=true,BONEFALL2=/[?&]bonefall2=1/.test(location.search),DROWN2='A';
const RISE2_IMG={};
// One set of frames, made into pictures the first time it's needed: {f:[{im,ax,gy}], ms:[...]}.
function rise2Set(k,v,part){const id=k+v+(part||'');if(RISE2_IMG[id])return RISE2_IMG[id];const D=RISE2_DATA[k],S=part?D[v][part]:D[v],one=q=>({im:mk(q.rows,D.pal),ax:q.ax,gy:q.gy});
  return RISE2_IMG[id]=S.rows?one(S):{f:S.f.map(one),ms:S.ms}}
function rise2Pic(p,m){lx.drawImage(p.im.c,Math.round(m.x)-p.ax,Math.round(m.y)-p.gy);m._nsh=Math.max(4,p.gy)}
function rise2At(S,ms,loop){if(loop)ms%=S.ms.reduce((a,b)=>a+b,0);let i=0;while(i<S.ms.length-1&&ms>=S.ms[i]){ms-=S.ms[i];i++}return i}
// Draws a waiting or rising monster; false = not one of ours, today's lieDraw does it (js/render.js).
function rise2Draw(m){
  const k=m.def.img,up=m.getUp>0,ms=(1-Math.max(0,m.getUp||0)/LIE.up)*LIE.up*1000,v=m.dir<0?'sw':'se';
  if(k==='drown'||DROWN2==='A'&&drownIs(m)){drownDress(m);if(m.lying||!up)return false; // under the water: today's bubble; on his feet: his 8 directions (js/render.js)
    if(!drownWet(m)){const q=drownX().pud,e=Math.min(2,Math.floor(ms/170));drawPose(q[e],m.x,m.y+1,1); // out of dry stone he comes up through a puddle, which stays a moment
      if(!m._pud&&ms>500){m._pud=1;fxo.push({k:'flip',D:{t:[0.1],hold:1.2,fade:0.9,f:[q[2]]},x:m.x,y:m.y+1,dir:1,sy:m.y,lie:'floor',t:0,life:2.2,z:zoneId})}}
    const S=rise2Set('monk','up');rise2Pic(S.f[rise2At(S,ms)],m);return true}
  if(!RISE2||!(m.lying||up))return false;
  if(k==='skel'){if(m.lying){rise2Pic(rise2Set(k,v,'heap'),m);return true}
    const S=rise2Set(k,v);if(ms>250)shadow(m.x,m.y,Math.min(5,Math.round(ms/100)));rise2Pic(S.f[rise2At(S,ms)],m);return true}
  if(k==='dead'&&up&&graveAt(m)){const S=rise2Set('corpse',v),i=rise2At(S,ms),n=S.f.length;if(i>=n-4)shadow(m.x,m.y-[4,1,0,0][i-n+4],5);rise2Pic(S.f[i],m);return true}
  return false}
// The skeleton's death from the same pieces, as an ordinary drawn death ('flip', js/anim.js); true = taken.
function rise2Fall(m){if(m.def.img==='drown')return drownDie(m);if(!BONEFALL2||m.def.img!=='skel')return false;const S=rise2Set('skel',m.dir<0?'sw':'se','fall');
  const D={t:S.ms.map(q=>q/1000),hold:2.4,fade:0.5,f:S.f.map(p=>({im:p.im,ax:p.ax,by:p.im.h-p.gy-1}))};
  fxo.push({k:'flip',D:D,x:m.x,y:m.y+1,dir:1,sr:5,sy:m.y,lie:'floor',t:0,life:deathLife(D),type:m.type,z:zoneId});
  soon.push({t:0.5,f:()=>fxBits(m.x,m.y-1,['#6e6458','#8a7f70','#5a5248'],6,16,3,0.8)});return true}
/* ---------- The drowned monk ----------
   Looks only. These dead keep their type, numbers, loot and timings; the first time one is drawn its def is swapped for a copy with
   his picture and name (and the corpse's voice: mobVoice, js/audio.js), so every drawing path (walk, grab, stun, portrait, charmed pet) finds him.
   Never touched by the balance sim, which draws nothing. */
// Who wears it (owner, Dec 24: "in the cistern and in the Prior fight ... instead of the skeletons and zombies"): every corpse and
// skeleton on floor 2 (the cistern's six and the ones the Prior raises there) and, on floor 1, the pair that guards him and the ones he raises. A guest's copy
// carries no group, so there they are told apart by where they stand: his chamber is the north end, the catacomb's dead are south of it.
function drownIs(m){if((m.type!=='dead'&&m.type!=='cskel')||m.pet||!DIR_IMG.drown)return false;
  return zoneId==='d2'||zoneId==='d1'&&(m.mirror?m.y<25*T:!!(m.sp&&m.sp.group==='g_prior'))}
const DROWN_DEF=new Map();let drownPics=null;
function drownDress(m){if(m.def.img==='drown')return;drownX();const d=m.def;if(!DROWN_DEF.has(d))DROWN_DEF.set(d,Object.assign({},d,{img:'drown',name:'a drowned monk',death:undefined,deathHead:undefined}));m.def=DROWN_DEF.get(d)}
// His pictures, made the first time one is needed. IMG.drown (stunned, asleep, portrait, a charmed pet) keeps the corpse's 16 x 20 box,
// so taps, aim points and shadows measure the same as today; the picture itself is 17 x 22 (by: 2 rows over the box).
function drownX(){if(drownPics)return drownPics;const D=MOB_DIRS.drown,one=f=>({im:mk(f.rows,D.pal),ax:f.ax,by:f.by}),V=DIR_IMG.drown.v,B=DIR_IMG.drown.b.e,h=V.e.stand.w>>1;
  const thin=im=>{const c=document.createElement('canvas');c.width=17;c.height=im.h;c.getContext('2d').drawImage(im.c,8-h,0);return c};
  const pic=(e,w)=>{const c=thin(e),f=thin(w);return{c:c,f:f,w:16,h:20,by:20-c.height,px:IMG.dead.px}};
  IMG.drown=pic(V.se.stand,V.sw.stand);IMG.drown.steps=[1,5].map(i=>pic(V.se.walk[i],V.sw.walk[i]));
  EATK_T.drown=EATK_T.dead;MOB_POSES.drown={t:MOB_POSES.dead.t};PORTRAITS.drown=[3,0,12];const P={t:D.t};
  Object.keys(B).forEach(s=>{P[s]={im:B[s].im,ax:h-B[s].ox,by:B[s].by}});MOB_POSE_IMG.drown=P;
  const set=K=>{const o={};Object.keys(K.f).forEach(d=>{o[d]=K.f[d].map(one)});return{t:K.ms.map(q=>q/1000),f:o}};
  return drownPics={sink:set(DROWNED8.sink),fall:set(DROWNED8.fall),pud:DROWNED8.pud.map(one)}}
function drownWet(m){const A=curArea(),tx=Math.floor(m.x/T),ty=Math.floor(m.y/T);return !!(A&&A.slow&&A.slow[ty*A.w+tx])}
// In the pool he goes back under where he stood, the way he was facing; on stone he folds, falls on his face and the water runs out of him.
function drownDie(m){const X=drownX(),wet=drownWet(m),v=m._nsv&&m._nsv.d8||(m.dir<0?'w':'e'),S=wet?X.sink:X.fall,f=S.f[wet?v:v.indexOf('w')>=0||v.indexOf('e')<0&&m.dir<0?'w':'e'];
  const D=wet?{t:S.t,f:f}:{t:S.t,hold:2,fade:0.6,f:f};
  fxo.push({k:'flip',D:D,x:m.x,y:m.y+1,dir:1,sr:0,sy:m.y,lie:wet?0:'floor',t:0,life:deathLife(D),type:m.type,z:zoneId});
  if(wet)soon.push({t:0.35,f:()=>fxBits(m.x,m.y-4,['#9fd8c0','#4f8078'],7,18,8,0.6)});return true}
