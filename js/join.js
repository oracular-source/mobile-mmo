// Joined borders (ED1, owner Dec 14: "1 for 1 with the trees"): two outdoor areas that meet on one shared grid, so the picture
// round you is the same before and after you cross. Switched on per border by a `join` line in both maps (docs/map-format.md).
// How it works: along a join there is one line. Each side of it is drawn by the map it belongs to, on both maps: past the
// line you see the neighbour's finished ground, trees, props and light, shifted onto this map's grid. Nothing is painted
// twice, so it costs no extra picture memory. The line is the top (or left) edge of the lower (or right) map; the rows where
// the two maps overlap are drawn by that map. Until the neighbour has been built (a second or two), the old edge woods show.
'use strict';
const JOIN_FAR=26; // tiles of the neighbour's trees kept past the line (half of the longest view, plus a tall crown)
const JOIN_OUT={north:[0,-1],south:[0,1],west:[-1,0],east:[1,0]};
// Called while an area is built. join: [side, to, dx, dy, from?, to?]: my tile x,y is their tile x+dx,y+dy; from..to limits
// it to a stretch of the edge when that edge leads to two places.
function joinSetup(A){
  A.joins=(MAPS[A.id].join||[]).map(([side,to,dx,dy,a,b])=>({side,to,dx,dy,ns:side==='north'||side==='south',near:side==='south'||side==='east',
    line:side==='south'?-dy*T:side==='east'?-dx*T:0,a:a===undefined?-1e6:a*T,b:b===undefined?1e6:(b+1)*T,on:false}));
  // The way through is the whole gap in the trees on the outermost row, not only the road.
  A.exits.forEach(e=>{const j=A.joins.find(q=>q.to===e.to);if(!j)return;const open=k=>j.ns?A.map[e.ty][k]===0:!!A.map[k]&&A.map[k][e.tx]===0;
    let lo=j.ns?e.tx:e.ty,hi=lo;while(open(lo-1))lo--;while(open(hi+1))hi++;e.join=j;e.gap=[lo,hi]})}
// Is this spot (pixels on A's grid) on the neighbour's side of the line?
function joinTheirs(j,x,y){const v=j.ns?y:x,u=j.ns?x:y;return u>=j.a&&u<j.b&&(j.near?v>=j.line:v<j.line)}
const joinSpot=t=>[t.tree&&t.tree.ox!==undefined?t.px+t.tree.ox+8:(t.b[0]+t.b[2])/2,t.y]; // where a tree or prop stands
// What the neighbour's map has on a tile just past this map's edge (a town wall has to know it carries on over there).
function joinName(A,x,y){const j=(A.joins||[]).find(j=>x>=0&&x<A.w?(j.ns&&x*T>=j.a&&x*T<j.b&&(j.near?y>=A.h:y<0)):!j.ns&&y*T>=j.a&&y*T<j.b&&(j.near?x>=A.w:x<0));
  const r=j&&MAPS[j.to].tiles[y+j.dy],t=r&&r[x+j.dx];return t&&AREA_TILES[t]?AREA_TILES[t].name:''}
const joinsTo=(A,id)=>(A.joins||[]).some(j=>j.to===id)?1:0;
// An area was just finished: link it to every joined neighbour that's ready.
function joinLink(A){finishGen(joinLinkGen(A))}
// NEW1 (owner, Dec 18: a 117-567 ms freeze walking into the crossroads): the same work a step at a time (js/area.js buildTick runs
// it in slices). Every area's new tree list is worked out with the new borders switched on only while a step runs, so between
// steps the screen still shows the old edge exactly; all of them switch over together at the end, as one picture.
function* joinLinkGen(A){const add=[];(A.joins||[]).forEach(j=>{const B=AREAS[j.to],ks=(B&&B.joins||[]).filter(q=>q.to===A.id);if(ks.length)add.push(j,...ks)}); // all of its borders to us: Town 1 has two to the crossroads (CREEK2)
  if(!add.length)return;const was=add.map(j=>j.on),on=()=>add.forEach(j=>{j.on=true}),off=()=>add.forEach((j,i)=>{j.on=was[i]});
  on();const list=Object.keys(AREAS).filter(id=>(AREAS[id].joins||[]).some(j=>j.on)).map(id=>AREAS[id]);off(); // all of them: a third area can show in the corner of the second
  const done=[];for(const X of list){const g=joinFillGen(X);for(;;){let r;on();try{r=g.next()}finally{off()}if(r.done){done.push([X,r.value]);break}yield}}
  on();done.forEach(([X,v])=>joinFillApply(X,v))}
// Corners (the graveyard, crossroads and Wolfwood meet in one): past the line you see the neighbour as it looks from inside it,
// so past ITS other joined borders the third area shows. joinPast lists those borders of B, seen from A.
const joinPast=(A,B)=>B.joins.filter(k=>k.on&&k.to!==A.id);
function joinFill(A){joinFillApply(A,finishGen(joinFillGen(A)))}
// Works out A's trees, flames, lights, townsfolk and chests past its borders without touching what's on screen (joinFillApply
// puts them in). Pauses every few hundred trees (NEW1).
function* joinFillGen(A){
  if(!A.trees0){A.trees0=A.trees;A.flames0=A.flames;A.lights0=A.lights}
  const own=[],before=[],after=[];let n=0;
  for(const t of A.trees0){const [x,y]=joinSpot(t);if(!A.joins.some(j=>j.on&&joinTheirs(j,x,y)))own.push(t);if(++n%400===0)yield}
  const R={flames:A.flames0.slice(),lights:A.lights0.slice(),folkPast:[],chestPast:[]};
  for(const j of A.joins){if(!j.on)continue;const B=AREAS[j.to],dx=j.dx*T,dy=j.dy*T,far=JOIN_FAR*T;
    const mine=(x,y)=>joinTheirs(j,x,y)&&Math.abs((j.ns?y:x)-j.line)<far;
    const out=j.near?after:before; // the upper (left) map's trees first on both maps, so ties in the depth sort fall the same way
    const past=joinPast(A,B),take=function*(list,dx,dy,ok){for(const t of list){const [x,y]=joinSpot(t);if(++n%400===0)yield;if(!mine(x-dx,y-dy)||!ok(x,y))continue;
      out.push(Object.assign({},t,{x:t.x-dx,y:t.y-dy,px:t.px-dx,py:t.py-dy,b:[t.b[0]-dx,t.b[1]-dy,t.b[2]-dx,t.b[3]-dy],src:t}))}};
    for(const k of past){const C=AREAS[k.to],kx=k.dx*T,ky=k.dy*T;yield* take(C.trees0||C.trees,dx+kx,dy+ky,(x,y)=>joinTheirs(k,x-kx,y-ky)&&Math.abs((k.ns?y-ky:x-kx)-k.line)<far)}
    yield* take(B.trees0||B.trees,dx,dy,(x,y)=>!past.some(k=>joinTheirs(k,x,y)));
    // Lanterns past the line burn too (looks only: a campfire over there doesn't rest you).
    const near=l=>mine(l.x-dx,l.y-dy);
    R.flames=R.flames.concat((B.flames0||B.flames).filter(near).map(f=>Object.assign({},f,{x:f.x-dx,y:f.y-dy,by:f.by==null?f.by:f.by-dy,camp:0})));
    R.lights=R.lights.concat((B.lights0||B.lights).filter(near).map(l=>Object.assign({},l,{x:l.x-dx,y:l.y-dy})));
    R.folkPast=R.folkPast.concat((B.folk||[]).filter(n=>!n.visit&&mine(n.x-dx,n.y-dy)).map(n=>Object.assign({},n,{x:n.x-dx,y:n.y-dy})));
    R.chestPast=R.chestPast.concat(B.chests.filter(c=>mine(c.x-dx,c.y-dy)).map(c=>({kind:'chest!',x:c.x-dx,y:c.y-dy,ch:Object.create(c,{x:{value:c.x-dx},y:{value:c.y-dy}})}))); // looks only; open or shut is read from the real chest
    yield}
  R.trees=before.concat(own,after);R.hid=[];
  for(const f of R.flames){R.hid.push(flameHid(f,R.trees));if(R.hid.length%4===0)yield} // which flames a tree hides (flameHide), a few at a time
  return R}
function joinFillApply(A,R){A.flames=R.flames;A.lights=R.lights;A.folkPast=R.folkPast;A.chestPast=R.chestPast;A.trees=R.trees;R.flames.forEach((f,i)=>{f.hid=R.hid[i]})}
// The neighbour's ground past the line, over this map's own edge woods (render.js).
function joinGround(A){const x=Math.floor(camX),y=Math.floor(camY);(A.joins||[]).forEach(j=>{if(j.on)joinGroundOf(A,j,x,y,x+VW+2,y+VH+2,camX,camY,1)})}
// One border: x0..y1 = the part of A in view, cX,cY = the camera, all on A's grid; deep = also look round B's corner.
function joinGroundOf(A,j,x0,y0,x1,y1,cX,cY,deep){
  if(j.ns){x0=Math.max(x0,j.a);x1=Math.min(x1,j.b);if(j.near)y0=Math.max(y0,j.line);else y1=Math.min(y1,j.line)}
  else{y0=Math.max(y0,j.a);y1=Math.min(y1,j.b);if(j.near)x0=Math.max(x0,j.line);else x1=Math.min(x1,j.line)}
  if(x1<=x0||y1<=y0)return;
  lx.save();lx.beginPath();lx.rect(x0,y0,x1-x0,y1-y0);lx.clip();lx.translate(-j.dx*T,-j.dy*T);
  const B=AREAS[j.to],dx=j.dx*T,dy=j.dy*T;drawGround(B.world,cX+dx,cY+dy);if(WATER2)w2Draw(B,x0+dx,y0+dy,x1+dx,y1+dy);
  if(deep)joinPast(A,B).forEach(k=>joinGroundOf(B,k,x0+dx,y0+dy,x1+dx,y1+dy,cX+dx,cY+dy,0));lx.restore()}
// Mist lying past the line, or reaching over it.
function joinFog(A){(A.joins||[]).forEach(j=>{if(!j.on)return;const c=j.ns?camY:camX,v=j.ns?VH:VW;if(c>j.line+6*T||c+v<j.line-6*T)return;
  lx.save();lx.translate(-j.dx*T,-j.dy*T);drawAreaFog(AREAS[j.to],j.dx*T,j.dy*T);lx.restore()})}
// The neighbour's baked light reaches over the line (key: lmCut or lmGlow).
function joinLight(A,key,ctx,ox,oy,w,h,dx,dy){(A.joins||[]).forEach(j=>{if(!j.on)return;const im=AREAS[j.to][key];if(im)drawLightMap(ctx,im,ox+j.dx*T,oy+j.dy*T,w,h,dx,dy)})}

// The neighbour's small living things that keep to one spot, so they don't pop up or vanish as you cross (looks only: they hold
// still until you're over there). part 0 = on the ground, 1 = perched, over the trees, 2 = the glowing ones, after the light.
function joinCritters(A,part){(A.joins||[]).forEach(j=>{if(!j.on)return;const B=AREAS[j.to],v=j.ns?camY:camX,w=j.ns?VH:VW;if(j.near?v+w<j.line:v>j.line)return;
  areaCritters(B);lx.save();lx.translate(-j.dx*T,-j.dy*T);
  if(part===2)drawCritterGlows(B);
  else B.crit.forEach(c=>{if(c.st!=='sit')return;if(c.kind==='frog'){if(part===(c.rock?1:0))drawFrog(c)}else if(part===1){if(c.kind==='crow')drawCrow(c);else if(c.kind==='owl')drawOwl(c)}});
  lx.restore()})}

// Horses, the smith's dog, rabbits and deer past the line, sorted with everyone (render.js). Looks only: they hold still (breathing
// and grazing) until you're over there; a rabbit or deer shows only while it's calm in its own spot.
function critPast(A,ents){A.joins.forEach(j=>{if(!j.on)return;const v=j.ns?camY:camX,w=j.ns?VH:VW;if(j.near?v+w<j.line:v>j.line)return;const dx=j.dx*T,dy=j.dy*T;
  areaCritters(AREAS[j.to]).forEach(c=>{if(!CRIT_SORT[c.kind]||c.kind==='crow'||c.kind==='frog'||((c.kind==='rabbit'||c.kind==='deer')&&c.st!=='sit'))return;
    const x=c.x-dx,y=c.y-dy;if(x<camX-40||x>camX+VW+40||y<camY-10||y>camY+VH+50||!joinTheirs(j,x,y))return;ents.push({kind:'crit!',crPast:c,x:x,y:y,dx:dx,dy:dy})})})}

/* ---------- Walking across ---------- */
const joinHit=(e,x,y)=>{const [u,v,m]=e.join.ns?[x,y,e.ty]:[y,x,e.tx];return v===m&&u>=e.gap[0]&&u<=e.gap[1]};
const joinBeyond=(e,x,y)=>{const [ox,oy]=JOIN_OUT[e.join.side],u=e.join.ns?x:y;return (x-e.tx)*ox+(y-e.ty)*oy>=0&&u*T>=e.join.a&&u*T<e.join.b}; // a tap past the edge means "go there"
// Two ways over the same border (road and creek): the gap nearest to the tap.
const joinNearest=(L,x,y)=>L.filter(e=>e.join).map(e=>{const u=e.join.ns?x:y;return [Math.max(e.gap[0]-u,u-e.gap[1],0),e]}).sort((a,b)=>a[0]-b[0])[0][1];
const joinClamp=(e,tx,ty)=>{const c=v=>Math.max(e.gap[0]*T+8,Math.min(e.gap[1]*T+8,v));return e.join.ns?[c(tx),e.ty*T+8]:[e.tx*T+8,c(ty)]}; // the nearest bit of the gap
// Cross over: you, your pets, your walk and any half-faded trees carry on in exactly the same place on the shared grid.
function joinCross(A,e){const j=e.join,dx=j.dx*T,dy=j.dy*T,g=player.tapGoal,tx=player.tx,ty=player.ty,raw=g&&g.raw,pets=[pet,pet2].map(q=>q&&{q,x:q.x+dx,y:q.y+dy});
  let nx=player.x+dx,ny=player.y+dy;const B=buildArea(j.to);A.trees.forEach(t=>{if(t.src)t.src.a=t.a});
  joinWalk=true;try{enterZone(ZONE_OF[j.to],A.id,e.at,[nx/T,ny/T])}finally{joinWalk=false}
  netShareCheck(); // multiplayer: whose monsters these are, settled before the next tick
  if(blocked(player.x,player.y)&&e.land.length===2){player.x=e.land[0]*T;player.y=e.land[1]*T} // the maps disagree here: the safe fixed spot
  B.trees.forEach(t=>{if(t.src)t.a=t.src.a});
  pets.forEach(p=>{if(p&&(p.q===pet||p.q===pet2)&&Math.hypot(p.x-player.x,p.y-player.y)<8*T&&p.x>0&&p.y>0&&p.x<WW&&p.y<WH&&!blocked(p.x,p.y)){p.q.x=p.x;p.q.y=p.y}});
  player.tapGoal=null;if(tx===null)return;
  if(raw){const h=walkGoal(player,raw[0]+dx,raw[1]+dy);h.raw=[raw[0]+dx,raw[1]+dy];player.tx=h.x;player.ty=h.y;player.tapGoal=h;player.stuckT=0}
  else{player.tx=tx+dx;player.ty=ty+dy}}
