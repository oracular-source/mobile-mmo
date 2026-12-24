// Where mobs live and how they spawn.
'use strict';
/* ---------- Spawns ---------- */
function findSpot(x0,x1,y0,y1){
  for(let i=0;i<200;i++){const x=Math.floor(x0+rnd()*(x1-x0)),y=Math.floor(y0+rnd()*(y1-y0));
    if(map[y]&&map[y][x]===0)return{x:x*T+8,y:y*T+10};}
  return{x:x0*T,y:y0*T};
}
let spawns=[];
function addSpawns(type,n,x0,x1,y0,y1,lv,extra){for(let i=0;i<n;i++){const p=findSpot(x0,x1,y0,y1);spawns.push(Object.assign({type:type,x:p.x,y:p.y,timer:0,mob:null,group:null,lv:lv},extra||{}))}}
// Near the gate: level 1-2 only, with guards close by.
addSpawns('rat',5,5,14,9,21,[1,1]);
addSpawns('beetle',3,5,14,19,26,[2,2]);
// Middle of the road: level 2-3.
addSpawns('rat',3,16,24,9,22,[2,2]);
addSpawns('beetle',4,15,26,19,28,[2,3]);
addSpawns('beetle',2,28,37,19,27,[3,3]);
// Sunken Graveyard: level 3-5. Deadly for a fresh Druid. (Old Gnawbone moved to the rat tunnel, v0.28.)
addSpawns('rat',2,27,37,3,11,[3,4],{gy:true});
for(let g=0;g<3;g++){const p=findSpot(27,37,3,11);for(let k=0;k<2;k++){
  let q={x:p.x+k*14,y:p.y+k*6};if(blocked(q.x,q.y))q=p;
  spawns.push({type:'dead',x:q.x,y:q.y,timer:0,mob:null,group:'g'+g,lv:[3,5]});}}
const overSpawns=spawns;
const mobs=[];
// Players sharing the world's mobs (multiplayer step 2 sets this; DEV -> World -> "Group of 2" tries it solo).
// Mobs spawned while it's above 1 get a scaled copy of their type (GROUP_SCALE in js/data/mobs.js).
let partyN=1,mobSeq=0; // mobSeq: every monster's id, so the two phones can talk about the same one
function groupDef(T0,n){if(n<=1)return T0;const G=GROUP_SCALE,k=n-1,kd=Math.min(k,(G.dmgMax||99)-1);
  return Object.assign({},T0,{hp:T0.hp*(1+G.hp*k),hpl:T0.hpl*(1+G.hp*k),dmg:T0.dmg*(1+G.dmg*kd),dmgl:T0.dmgl*(1+G.dmg*kd),
    armor:Math.min(G.armorCap,(T0.armor||0)+G.armor*k),base:T0})}
// More monsters for bigger groups (v0.188; v0.335 owner Dec 6: packs only, from 3 players): every pack (2+ monsters
// together) gets extra copies that only come out while enough players share the area: the first at
// GROUP_SCALE.extraFrom players, then one per extraEvery more (3 players: +1, 6: +2). Lone monsters never get extras
// (two players found a doubled lone mob too much). They join their pack (extras walk with the leader). Made the first
// time a group shares an area, so solo play never has them; when the group shrinks, idle extras fade out.
const GX_MAX=4; // most extras a pack can ever get
function groupExtras(list){if(list._gx||!list.length)return;list._gx=1;const A=curArea(),named=new Set(((A&&A.named)||[]).map(n=>n.sp));
  const seen=new Set(),roots=[];
  list.forEach(sp=>{if(sp.extra||sp.aloof||sp.follow||named.has(sp)||!TYPES[sp.type]||TYPES[sp.type].named)return;
    if(!sp.group||list.filter(o=>o.group===sp.group).length<2)return; // lone monsters: no extras
    if(seen.has(sp.group))return;seen.add(sp.group);roots.push(sp)});
  const offs0=[[14,4],[-14,4],[4,14],[-4,-14],[18,-8],[-18,-8],[10,16],[-10,16]];
  roots.forEach((r,ri)=>{let o=0;const offs=TYPES[r.type].flit?CB_EXTRA:offs0;for(let i=0;i<GX_MAX;i++){let x=r.x,y=r.y;
      for(;o<offs.length;o++){const q=[r.x+offs[o][0],r.y+offs[o][1]];if(!blocked(q[0],q[1])){x=q[0];y=q[1];o++;break}}
      const e={type:r.type,x:x,y:y,timer:0,mob:null,lv:r.lv,extra:1,need:GROUP_SCALE.extraFrom+i*GROUP_SCALE.extraEvery,group:r.group||('gx'+ri),noRespawn:r.noRespawn};
      if(TYPES[r.type].flit)e.lying=r.lying; // more bats hang beside the others
      if(r.route){e.follow=r;e.fo={x:x-r.x,y:y-r.y}} // a wanderer's extras walk with it
      else if(r.group&&list.some(o=>o.follow&&o.group===r.group)){const lead=list.find(o=>o.group===r.group&&!o.follow);if(lead){e.follow=lead;e.fo={x:x-lead.x,y:y-lead.y}}}
      list.push(e)}})}
// How many adds a boss calls (owner, Nov 29 23:56): the solo count plus BOSS_ADDS.perPlayer for each extra player here.
function bossAdds(solo){return solo+BOSS_ADDS.perPlayer*Math.max(0,partyN-1)}
function spawn(sp,into){ // into: another list than the area you're in (js/past.js)
  if(sp.need>partyN){sp.timer=1;return null} // an extra for a bigger group than is here
  let type=sp.type;
  const T0=groupDef(TYPES[type],partyN),range=type==='gnaw'?T0.lv:(sp.lv||T0.lv),lv=Math.floor(rr(range[0],range[1]+1));
  const m={sp:sp,type:type,def:T0,lv:lv,maxhp:T0.hp+T0.hpl*lv,x:sp.x,y:sp.y,hx:sp.x,hy:sp.y,state:'idle',wt:rr(1,4),wx:sp.x,wy:sp.y,root:0,snare:0,dots:[],atk:1,dir:1,dead:false,walk:0,pdmg:0,odmg:0};
  m.hp=m.maxhp;m.nid=++mobSeq;m.gn=partyN;m.threat={p:0,pet:0};if(sp.aloof)m.aloof=1;if(sp.lying)m.lying=sp.lying;sp.mob=m;(into||mobs).push(m);return m;
}
spawns.forEach(sp=>spawn(sp));
