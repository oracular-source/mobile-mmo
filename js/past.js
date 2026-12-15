// Monsters past a joined border (ED1, owner Dec 15: "the next area's monsters should show before you cross"). Looks and life
// only: they walk about in their real spots, and when you cross they are the very same monsters (place, level, health).
// How it works: every joined area next door keeps its own crowd, A.herd = {mobs, net, t}, in that area's own coordinates and
// never in the game's `mobs` list. So nothing can reach them from here (targets, Next, Auto, spells, traps, pets, name and
// bars, noticing, pulling a pack): all of that reads `mobs`. A tap on one is a tap on the ground there: you walk over.
// Crossing on foot (js/join.js joinCross) swaps the lists: the herd becomes `mobs` (herdTake), and what you leave becomes
// the old area's herd (herdLeave): fights are dropped and whoever chased you walks home. Kills stay dead and respawn on
// their usual clock, on both sides. Any other way in or out (a gate, waking after death, Gate) resets an area as always.
// Only what could be seen is moved: nothing while you're far from the line, and only monsters near it, on a route or
// walking home. Drawn by lending them this map's coordinates for the length of one render (pastShow ... pastHide).
// Multiplayer: the host sends a guest standing next door the monsters near them ('mp', full list, 5 a second), so a guest
// sees the host's real ones and keeps them when crossing. An area the host isn't in is each guest's own, as before.
'use strict';
const PAST={see:24*T,live:30*T,pad:60,rate:0.2,reach:340,stale:3}; // see: how near the line you must be; live: how near it they must be; rate, reach, stale: the host's updates
let pastLent=[],joinWalk=false,pastSendT=0; // pastLent: monsters wearing this map's coordinates right now; joinWalk: crossing a joined border on foot
const herdNext=A=>(A&&A.joins||[]).filter(j=>j.on); // the joined borders whose neighbour is built
const herdOwns=(A,sp)=>A.spawns.indexOf(sp)>=0||!!(A.rare&&A.rare.sp===sp);
// A fresh crowd: the same as walking in (enterZone).
function herdMake(B){const H=B.herd={mobs:[],net:0,t:time};
  B.spawns.forEach(sp=>{sp.mob=null;if(sp.gone){sp.timer=Infinity;return}sp.timer=0;spawn(sp,H.mobs)});
  if(B.rare){B.rare.sp.mob=null;if(B.rare.sp.up)spawn(B.rare.sp,H.mobs)}return H}
// Nobody fights across the line: forget everything about the fight; whoever was out of place walks home and heals there.
function herdCalm(m){m.threat={p:0,pet:0};m.ab=null;m.apet=null;m.allyHad=0;m.petHit=0;m.dots=[];m.casting=null;m.shr=null;
  ['root','snare','stun','mez','fear','lost','aslow','discord','calm','chill','mark','swT','near','wind','fleeT','howlT','chantT','arrCalm'].forEach(k=>{if(m[k])m[k]=0});
  if(m.state!=='idle')m.state='return'}
// Shift what the drawing remembers about a monster too, so it doesn't turn its head at the moment you cross.
const herdTrack=(m,dx,dy)=>{if(m._nsv){m._nsv.x+=dx;m._nsv.y+=dy}};
// You left A for area id (enterZone, before `mobs` is emptied).
function herdLeave(A,id){pastHide();const next=MAPS[id]?AREAS[id]:null,j=joinWalk&&A&&next&&A!==next&&herdNext(A).find(q=>q.to===id);
  if(j){const net1=mobs.some(m=>m.mirror),H=A.herd={mobs:mobs.filter(m=>!m.dead&&(net1?m.mirror:m.sp&&herdOwns(A,m.sp))),net:net1?1:0,t:time};
    H.mobs.forEach(m=>{herdCalm(m);herdTrack(m,j.dx*T,j.dy*T)});
    if(!net1)A.spawns.forEach(sp=>{if(sp.mob&&H.mobs.indexOf(sp.mob)<0){sp.mob=null;if(!(sp.timer>0))sp.timer=120}}); // one you had charmed: back on the usual clock
    (next.herd&&next.herd.mobs||[]).forEach(m=>herdTrack(m,j.dx*T,j.dy*T))}
  else if(A)A.herd=null;
  for(const k in AREAS){const B=AREAS[k];if(B!==next&&B!==A&&B.herd&&!(next&&joinsTo(next,k)))B.herd=null}
  if(A&&A.herd&&!(next&&joinsTo(next,A.id)))A.herd=null}
// You're in A now: its crowd, if you could see it from next door, carries on as the area's monsters. False = spawn as always.
function herdTake(A){const H=A&&A.herd;if(!H)return false;A.herd=null;
  if(H.net){if(!netShared())return false;A.spawns.forEach(sp=>{sp.mob=null});H.mobs.forEach(m=>{mirrors.set(m.nid,m);mobs.push(m)});return true}
  H.mobs.forEach(m=>{if(!m.dead){mobs.push(m);mobScale(m)}});return true}
// Run something as if you were in B: walls, water, size and walking maps are B's while it runs.
function inArea(B,fn){const o=[map,MW,MH,WW,WH,zoneId,slowArea],P=pathSwap(B._paths||(B._paths=pathNew()));
  map=B.map;MW=B.w;MH=B.h;WW=MW*T;WH=MH*T;zoneId=ZONE_OF[B.id];slowArea=B.slow&&B.slow.indexOf(1)>=0?B:null;
  try{fn()}finally{[map,MW,MH,WW,WH,zoneId,slowArea]=o;B._paths=pathSwap(P)}}
// Every tick (js/update.js).
function pastTick(dt){const A=curArea();pastHide();if(!A||!A.joins||!A.joins.length)return;
  herdNext(A).forEach(j=>{const B=AREAS[j.to];if(B.herd&&B.herd.net&&time-B.herd.t>PAST.stale)B.herd=null; // the host went elsewhere: your own monsters again
    const H=B.herd||herdMake(B),line=j.line+(j.ns?j.dy:j.dx)*T,by=j.ns?'y':'x'; // line: the border in B's coordinates
    const seen=Math.abs(player[by]-j.line)<PAST.see;
    if(H.net){if(seen)H.mobs.forEach(m=>mirrorTick(m,dt));return}
    let go=[];B.spawns.forEach(sp=>{if(!sp.mob&&!(sp.need>partyN)&&(sp.timer-=dt)<=0)spawn(sp,H.mobs)}); // respawns keep their clock; rares only roll while you're there
    H.mobs.forEach(m=>{if(m.state==='return'||(seen&&(Math.abs(m[by]-line)<PAST.live||m.sp.route||m.sp.follow)))go.push(m)});
    if(go.length)inArea(B,()=>go.forEach(m=>{if(m.state==='return')mobGoHome(m,dt);else if(!m.lying)mobStroll(m,dt)}))})}
// Drawing (js/render.js): those in view, in this map's coordinates until pastHide.
function pastShow(){pastHide();const A=curArea();if(A)herdNext(A).forEach(j=>{const H=AREAS[j.to].herd;if(!H)return;const dx=j.dx*T,dy=j.dy*T,p=PAST.pad;
    H.mobs.forEach(m=>{const x=m.x-dx,y=m.y-dy;if(m.dead||x<camX-p||x>camX+VW+p||y<camY-p||y>camY+VH+p)return;m.x=x;m.y=y;pastLent.push([m,dx,dy])})});
  return pastLent.map(q=>q[0])}
function pastHide(){for(let i=0;i<pastLent.length;i++){const q=pastLent[i];q[0].x+=q[1];q[0].y+=q[2]}pastLent.length=0}
/* ---------- Multiplayer ---------- */
// Host: guests next door get the monsters near them (netTick).
function pastSend(dt){pastSendT-=dt;if(pastSendT>0)return;pastSendT=PAST.rate;const A=curArea();if(!A||!A.joins)return;
  A.joins.forEach(j=>{const z=ZONE_OF[j.to];peers.forEach(p=>{if(p.z!==z||!net.links.get(p.id))return;const at={x:p.tx-j.dx*T,y:p.ty-j.dy*T}; // where they are on your map
    netTo(p.id,{t:'mp',a:A.id,l:mobs.filter(m=>!m.dead&&m.nid!=null&&dist(m,at)<PAST.reach).map(authEntry)})})})}
// Guest: the host's monsters next door replace your own there.
function pastIn(d){const A=curArea(),B=AREAS[d.a];if(!A||!B||B===A||!herdNext(A).some(j=>j.to===d.a)||!Array.isArray(d.l))return;pastHide();
  const old=new Map((B.herd&&B.herd.net?B.herd.mobs:[]).map(m=>[m.nid,m])),list=[];
  d.l.forEach(e=>{let m=old.get(e[0]);if(!m){m=mirrorObj(e);if(!m)return}
    m.lv=e[2];m.hp=e[6];m.maxhp=e[7];m.tx=m.wx=e[4];m.ty=m.wy=e[5];if(Math.hypot(m.x-m.tx,m.y-m.ty)>48){m.x=m.tx;m.y=m.ty}m.dir=e[9];m.state=ST_NAME[e[8]]||'idle';list.push(m)});
  B.herd={mobs:list,net:1,t:time}}
