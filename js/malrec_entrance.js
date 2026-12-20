// Brother Iris's entrance (take A "hauled up", owner Dec 19): the sanctum waits dark, the empty robe slumped in a heap at the altar; when a player comes close (or hits him) the threads haul him up, the eye opens, his fires catch and the candles relight in a ripple toward you.
'use strict';
// How it works (frames and numbers in js/data/malrec_entrance.js):
// - Dungeon 1 floor 2 ('d2') only, once per run (run.malStage, reset on a fresh run in enterZone). The sanctum's candles
//   and the altar are left out of the area's baked light (area.js) and drawn live here once lit, so they can start dark.
// - While he prays (m.ent.st 'pray') he can be picked and hit like anyone (owner, Dec 17: "able to be
//   attacked the whole time"; the first hit wakes him), doesn't wander or notice anyone, and his deacons
//   (m.entHold) stand with him. Nothing pauses: the rest of the game runs on.
// - Any player within MALREC_ENTRANCE.near (3.5 tiles; his aggro is 70) starts it: you, or another player on the host's
//   phone (the host decides, per player id). Hitting a deacon starts it too. The entrance plays ~3 s (he can be hit, but doesn't move
//   or attack yet), then he and his deacons turn on whoever woke him.
// - Die and come back in the same run: run.malStage is 4, so he's already standing and the candles are lit.
// - Guests: the host sends a 'malent' tell (net.js), so they see him rise on their copy. A guest who arrives after he
//   rose and went home (the host died) sees him praying in the dark until the fight starts again (known gap).
// - Looks only: the pictures and their frame times (js/data/malrec_ent.js) are all that changed with take A (Dec 19).
// - The sim fights him in the arena, not in the sanctum, so it never sees the entrance (sim numbers unchanged).
// Take A's frame times from its pictures: each frame's seconds and candle ripple stage; the orbs drop out at the first fire frame.
(()=>{const R=MALREC_ENTA.rise;let acc=0,f0=null;MALREC_ENTRANCE.rise=R.ms.map((ms,i)=>{if(R.fire[i]&&f0==null)f0=acc;acc+=ms/1000;return{t:ms/1000,stage:R.stage[i]}});
  if(f0!=null)MALREC_ENTRANCE.pose.fire=[f0,f0+0.3]})();
const MENT_T=MALREC_ENTRANCE.rise.reduce((a,f)=>a+f.t,0);
// The frame for a time into a list (looped for the prayer, held on the last for the rise).
function mentFrame(L,t,loop){const tot=L.reduce((a,f)=>a+f.t,0);if(loop)t=t%tot;let acc=0;for(const f of L){acc+=f.t;if(t<acc)return f}return L[L.length-1]}
// Frame index for a time into a list of frame ms (looped or held on the last).
function mentIdx(ms,t,loop){const tot=ms.reduce((a,b)=>a+b,0)/1000;if(loop)t=t%tot;let acc=0;for(let i=0;i<ms.length;i++){acc+=ms[i]/1000;if(t<acc)return i}return ms.length-1}
// Area build (area.js, before the light bake): tag the sanctum's altar and candle lights and flames with their ripple stage.
function malrecEntTag(A){if(A.id!=='dungeon1_f2')return;const C=MALREC_ENTRANCE.candles;
  A.objs.forEach(o=>{if(o.kind!=='candlestand'&&o.kind!=='altar')return;const c=C.find(q=>q[0]===o.x&&q[1]===o.y);if(!c)return;
    const x0=o.x*T-8,x1=(o.x+(o.w||1))*T+8,y0=(o.y-1)*T,y1=(o.y+(o.h||1))*T+8;
    A.lights.concat(A.flames).forEach(l=>{if(l.ent==null&&l.x>=x0&&l.x<=x1&&l.y>=y0&&l.y<=y1)l.ent=c[2]})})}
// Is this tagged light or flame burning yet?
function malEntLit(l){return (run.malStage|0)>=l.ent}
// Live lights for render.js: the lit sanctum candles (kept out of the bake) and his fires and floating candles (malLights).
// No light on his body, praying, rising or fighting (owner, Dec 19: "just make the fireballs around him glow and the candles").
function malrecEntLights(){const A=curArea();if(!A||A.id!=='dungeon1_f2')return [];
  return A.lights.filter(l=>l.ent&&malEntLit(l)&&!(l.cand&&l.cand.up)).concat(malLights())}

// The mob tick hook (update.js). True = skip the rest of its tick (he or a deacon is holding still for the entrance).
function malrecEntTick(m,dt){
  if(m.entHold){const L=m.entHold;if(L.dead||!L.ent||mobs.indexOf(L)<0){m.entHold=null;return false}
    if(m.mirror)return false;
    if(L.ent.st==='pray'&&(m.hp<m.maxhp||m.state==='chase'))malEntStart(L,null); // someone hit a deacon: the room wakes
    return true}
  if(!m.def.end)return false;
  if(!m.entSeen){m.entSeen=1;if(zoneId==='d2'&&!((run.malStage|0)>0)&&(!m.mirror||m.state==='idle')){m.ent={st:'pray',t:0};
    if(!m.mirror&&m.sp&&m.sp.group)mobs.forEach(o=>{if(o!==m&&!o.dead&&o.sp&&o.sp.group===m.sp.group)o.entHold=m})}}
  const e=m.ent;if(!e)return false;
  if(m.mirror){ // a guest's copy: the host decides; the host's tell starts the rise (malrecEntGuest)
    if(e.st==='pray'){e.t+=dt;if(m.state==='chase'||m.hp<m.maxhp){m.ent=null;run.malStage=4}}else malEntRise(m,e,dt);
    return false}
  if(e.st==='pray'){e.t+=dt;const E=MALREC_ENTRANCE;let go=m.state==='chase'||m.hp<m.maxhp,by=null;
    if(!go&&!player.dead&&dist(m,player)<E.near)go=true;
    if(!go&&net.shared&&net.role==='host'){const q=peersHere().find(p=>!p.hid&&dist(m,p)<E.near);if(q){go=true;by=q.id}}
    if(go)malEntStart(m,by);return true}
  malEntRise(m,e,dt);return true}
function malEntStart(m,by){const e=m.ent;if(!e||e.st!=='pray')return;e.st='rise';e.t=0;e.by=by;
  const w=by?peers.get(by):player;if(w)m.dir=w.x>=m.x?1:-1;
  run.malStage=run.malStage|0;
  if(!m.mirror){netTell(m,'malent');log('The threads above Brother Iris draw taut, and haul the empty robe up off the floor.','#ffd27a')}}
// The rise: frames by time; each new ripple stage lights its candles (a little flare at each), then the fight starts.
function malEntRise(m,e,dt){e.t+=dt;const f=mentFrame(MALREC_ENTRANCE.rise,e.t,false);
  if(f.stage>(run.malStage|0)){const A=curArea();run.malStage=f.stage;
    if(A)A.flames.forEach(l=>{if(l.ent===f.stage)burst(l.x,l.y-2,'#ffd27a',4,true)})}
  if(e.t<MENT_T)return;
  m.ent=null;run.malStage=4;
  if(m.mirror)return;
  mobs.forEach(o=>{if(o.entHold===m)o.entHold=null});
  if(e.by){if(peers.get(e.by))engage(m,false,e.by)}
  else if(m.state==='chase'||!(hidden()||player.fd>0))engage(m); // a hidden player who only walked close stays unseen
  if(!m.mirror)log('Brother Iris hangs before you, his eye burning.','#ffb37a')}
// Host's tell on a guest (net.js 'cp' 'malent'): play the rise on the copy.
function malrecEntGuest(m){if(!m.ent)m.ent={st:'pray',t:0};malEntStart(m,null)}
// Draw hook (render.js): true while the prayer or the rise is drawn instead of his normal body. Take A "hauled up" (owner,
// Dec 19), pictures from js/data/malrec_ent.js: praying, the empty robe sits slumped in a heap at the altar, threads slack and
// dark; rising, the threads draw taut one by one and haul him up (shoulders, then the hood, then the sleeves), he overshoots
// and settles, the eye opens, fire glows in both cuffs and the orbs drop out (the game's orbs, js/malrec_fight.js), then the
// candles ripple toward you. Once open, his eye looks at you (same rule as the fight's).
const MENTP={pics:new Map()};
function mentIm(k,i,look){const K=k+'|'+i+'|'+look;let im=MENTP.pics.get(K);if(im)return im;const S=MALREC_ENTA[k];
  let r=i?m8Apply(S.rows,S.p[i-1]):S.rows;if(k==='rise'&&look!==1){const E=S.eyes[String(look)];if(E&&E[i]&&E[i].length)r=m8Apply(r,E[i])}
  im=m8Im(r);MENTP.pics.set(K,im);return im}
function malrecEntDraw(m){const e=m.ent;if(!e)return false;const B=MALREC_ENTA.box,pray=e.st==='pray',k=pray?'pray':'rise',S=MALREC_ENTA[k],
    i=mentIdx(S.ms,pray?e.t+(m.nid||0)*0.37:e.t,pray),look=pray?1:Math.max(-2,Math.min(2,Math.round((player.x-m.x)/13)));
  shadow(m.x,m.y,S.sh[i]);drawPose(malSet(m,{im:mentIm(k,i,look),ax:-B[0],by:B[1]+B[3]-1}),m.x,m.y+1,1);return true}
