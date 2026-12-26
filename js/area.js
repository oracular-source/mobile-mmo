// Areas built from text maps (js/data/maps): reads the map, paints its pixel-art ground once, and lists its lights, spawns and exits.
'use strict';
/* ---------- Reading the tables and a map file ---------- */
const AREA_TILES={},AREA_OBJS={};
TILESET.trim().split('\n').slice(1).forEach(l=>{const p=l.trim().split(/\s+/);AREA_TILES[p[0]]={name:p[1],walk:p[2]==='1',tags:p.slice(4)}});
OBJECTS.trim().split('\n').slice(1).forEach(l=>{const p=l.trim().split(/\s+/);AREA_OBJS[p[0]]={w:+p[1],h:+p[2],blocks:p[3]==='1',light:+p[7]}});
// Map file mob names -> mob types in js/data/mobs.js. The Skeleton King's mob id is still boss1 (kept so saves and the sim stay the same).
const AREA_MOBS={corpse:'dead',rat:'rat',beetle:'beetle',crypt_rat:'crat',skeleton:'cskel',skeleton_king:'boss1',tunnel_rat:'trat',big_rat:'brat',old_gnawbone:'gnaw',ironshell:'ironshell',pale_rat:'palerat',weeping_bride:'bride',blight_wolf:'wolf',thornback_boar:'boar',boarboss:'boarboss',greyfang:'greyfang',old_scar:'oldscar',cult_zealot:'zealot',cult_ashcaller:'ashcaller',cult_chanter:'chanter',ash_wisp:'wisp',ashen_acolyte:'acolyte',cult_mender:'mender',cult_deacon:'deacon',drowned_prior:'prior',bellringer:'bellringer',malrec:'malrec',great_wisp:'gwisp',cult_summoner:'summoner'};
const AREAS={}; // built once, the first time you enter
// Zone ids that are built from map files (the old 'gy' id is kept so explored maps carry over).
const AREA_OF={gy:'graveyard',crypt:'crypt',cross:'crossroads',tunnel:'rat_tunnel',wolf:'wolfwood',chapel:'chapel',d1:'dungeon1',d2:'dungeon1_f2',town:'town1',boarcave:'boar_cave'},ZONE_OF={graveyard:'gy',crypt:'crypt',crossroads:'cross',rat_tunnel:'tunnel',wolfwood:'wolf',chapel:'chapel',dungeon1:'d1',dungeon1_f2:'d2',town1:'town',boar_cave:'boarcave'}; // town1 joined in v0.168: the crossroads gate opens
// Each map's light: how bright the dark is (amb) and the colour of the night over it. Indoors, spill (how strong) and reach
// (times a light's radius) give every light a long faint tail that fills its room (v0.95, bakeLight); outdoors has none. Shared by render.js and the minimap.
const AREA_TINT={moonlit:{amb:0.44,col:'3,12,14',text:'#9fd8c0'},crypt:{amb:0.22,col:'2,4,14',text:'#9fb4ee',spill:0.35,reach:2.6},dusk:{amb:0.5,col:'14,8,4',text:'#ffd8a0'},earth:{amb:0.34,col:'6,8,8',text:'#c8b89a',spill:0.35,reach:2.6},wood:{amb:0.42,col:'6,12,8',text:'#c8dca0'},
  // Ruined Chapel (v0.62, Vesper embers): cold blue-grey dusk; the warmth comes from its candles, censers and embers.
  chapel:{amb:0.4,col:'8,10,20',text:'#f0c890'},
  // Dungeon 1 (v0.63): the crypt's cold blue-black, a touch brighter so the flood water, pews and cultists read on a phone.
  vault:{amb:0.3,col:'4,6,16',text:'#f0c890',spill:0.35,reach:2.6},
  // The boar cave (BOAR1, owner Dec 20: "dark ... light seeps in from the entrance only, so the back is darker"): the rat
  // tunnel's earth darkness much deeper; its only light is the daylight object at the way in (cave_daylight).
  burrow:{amb:0.13,col:'6,8,8',text:'#c8b89a',spill:0.35,reach:2.6}};
// LIGHT2 (owner: "lights coming down from areas should make sense ... light coming from direction of entrance"), live
// (his "fantastic", Dec 24; ?light2=0 = old): daylight indoors comes in by the way in and runs out along the floor, instead of beams from mid-air. One line a
// spill: x,y = the middle of the opening (tiles), to = the way it runs, hw = half the opening (px), sp = how fast it widens,
// len = how far it reaches (px), k = how strong, c = how much cold daylight colour, soft = how blurred its sides are (px).
const LIGHT2=!(typeof location!=='undefined'&&/[?&]light2=0\b/.test(location.search));
const LIGHT2_SPILLS={
  rat_tunnel:[{x:8,y:3,to:[0.12,1],hw:15,sp:0.32,len:150,k:1,c:62,soft:5,dust:12},   // down the sinkhole
    {x:7.5,y:13,to:[0.1,1],hw:20,sp:0.2,len:150,k:0.3,c:14,soft:14,back:40},          // what's left of it down the burrow
    {x:9.5,y:18.5,to:[0.8,0.62],hw:20,sp:0.3,len:210,k:0.16,c:10,soft:16,back:40},    // out across the pool cavern
    {x:25.5,y:28.3,to:[1,0.06],hw:15,sp:0.2,len:200,k:0.4,c:60,soft:8,back:30,dust:10}],     // into Gnawbone's den by the way you walk in
  crypt:[{x:22,y:43,to:[0,-1],hw:15,sp:0.24,len:125,k:0.95,c:46,soft:5,dust:10},      // the stairs up to the graveyard
    {x:41,y:4,to:[0,-1],hw:15,sp:0.5,len:62,k:0.95,c:46,soft:5,dust:6},               // the back stairs up to Wolfwood
    {x:41,y:3.2,to:[-1,0.12],hw:14,sp:0.12,len:140,k:0.6,c:24,soft:12}],              // and round the corner along the tunnel
  dungeon1:[{x:23,y:43,to:[0,-1],hw:15,sp:0.24,len:120,k:0.62,c:34,soft:5,dust:10}]};  // the stairs up to the chapel
// How bright a spill is at a spot, 0 to 1: full on the steps, fading along the floor, soft at its sides.
function spillAt(F,dx,dy){const t=dx*F.ux+dy*F.uy,s=Math.abs(dy*F.ux-dx*F.uy),q=Math.max(0,t);if(q>=F.len||F.back&&t<-F.back)return 0;
  const b=t<0&&F.back?1+t/F.back:1; // back: the light has no visible opening there, so it also fades the way it came
 
  const so=F.soft+q*0.1,e=Math.max(0,Math.min(1,(F.hw+F.sp*q+so-s)/(2*so)));return F.k*b*e*e*(3-2*e)*Math.pow(1-q/F.len,1.25)}
function light2Init(A){if(A.id==='rat_tunnel')A.fogs.forEach(z=>{z.k=0.4}); // pale mist on dark earth read as pools of light with no source
  (LIGHT2_SPILLS[A.id]||[]).forEach(f=>{const l=Math.hypot(f.to[0],f.to[1]),F=Object.assign({},f,{ux:f.to[0]/l,uy:f.to[1]/l,x:f.x*T,y:f.y*T});
  A.lights.push({x:F.x,y:F.y,r:F.len,w:0,c:F.c,fan:F});if(F.dust)(A.spills=A.spills||[]).push(F)})}
// The beam through a cracked vault, painted once: a wide ray and a thin one beside it, both on the room's one slant, each in
// four flat steps that fade out upward (no roof is drawn, so nothing may look cut off), and the bright patch on the stones.
const L2B={H:112,sl:0.42,ax:70,w:104,h:124}; // height, slant (px across a px up), where it lands in the picture
let l2Beam=[];
function light2Beam(v){if(l2Beam[v])return l2Beam[v];const c=document.createElement('canvas');c.width=L2B.w;c.height=L2B.h;const g=c.getContext('2d'),B=L2B,by=B.H;
  const step=(x,y,w,a)=>{if(w<1)return;g.fillStyle='rgba(196,214,232,'+a+')';g.fillRect(Math.round(x),y,w,1)};
  // [offset at the floor, offset at the top, width at the floor, at the top, strength, where the steps change]
  const rays=v?[[-7,-1,11,2,1,[0.2,0.45,0.72]],[7,2,4,1,0.7,[0.38,0.6,0.84]]]:[[-3,1,12,2,1,[0.24,0.5,0.76]],[-10,-2,4,1,0.7,[0.34,0.58,0.8]]];
  for(let y=0;y<by;y++){const t=y/by,cx=B.ax-(by-y)*B.sl;
    rays.forEach(([o1,o0,w1,w0,k,cut])=>{const w=Math.round(w0+(w1-w0)*t),x=Math.round(cx+o0+(o1-o0)*t),n=t<cut[0]?0:t<cut[1]?1:t<cut[2]?2:3,a=[0.035,0.075,0.12,0.17][n]*k;
      step(x,y,w,t<0.1?0.016:a);if(w>4)step(x+2,y,w-4,a*0.55)})}
  // where it lands: a ragged patch, three steps, longer the way the light leans
  for(let y=-6;y<=7;y++)for(let x=-19;x<=19;x++){const n=(ah(x>>1,y>>1,701+v)-0.5)*0.34+(ah(x,y,703+v)-0.5)*0.12,d=Math.sqrt((x-y*0.6)*(x-y*0.6)/300+y*y/40)+n;
    const a=d<0.42?0.3:d<0.7?0.19:d<0.95?0.09:0;if(a){g.fillStyle='rgba(206,222,236,'+a+')';g.fillRect(B.ax+x,by+y,1,1)}}
  return l2Beam[v]=c}
function curArea(){const k=AREA_OF[zoneId];return k?buildArea(k):null}
// Small integer hash so every tile gets the same "random" details each time (no effect on the game's seeded rolls).
function ah(x,y,s){let n=(x*374761393+y*668265263+(s||0)*1442695041)|0;n=(n^(n>>>13))*1274126177|0;return((n^(n>>>16))>>>0)/4294967296}

// Build ahead (v0.92, optimization lane): the first visit to an area used to paint its whole map on the spot, so the screen
// froze at the doorway. Since v0.92 the areas your exits lead to are built ahead of time, one at a time. Building uses no
// random rolls, so an area built early is exactly the one you'd have got. A dungeon floor you've already walked is rebuilt
// fresh in the background too (only while you're outside the dungeon), so every run still starts clean.
//
// Build in slices (Nov 27): a build used to be one chunk (0.1 to 0.3 s on a laptop, several times that on a phone), so even
// built ahead it was a hitch, and it had to wait for a quiet moment. Now every build step is a generator (function*) that
// pauses after each row of tiles, row of pixels or light, and buildTick (called once a frame by the main loop) runs it for
// BUILD_SLICE ms and stops. So the work spreads over a second or two of frames, never more than a few ms in any one, and it
// can carry on in the middle of a fight. Walking into an area before it's done finishes the rest at once (buildArea).
// The pauses don't change the picture: the same steps run in the same order (checked pixel for pixel when this was built).
const BUILD_SLICE=4;     // ms of building per frame: small next to a phone's ~16 ms frame
const prebuildQ=[];      // areas waiting to be built ahead
let buildJob=null;       // the build in progress: {id, it (the paused build)}
function finishGen(it){let r;do{r=it.next()}while(!r.done);return r.value}
// Build an area now, in one go (or finish the one already part-built). Everything outside the builder calls this.
function buildArea(id){
  if(AREAS[id])return AREAS[id];
  if(linkJob){finishGen(linkJob);linkJob=null} // NEW1: a join still being worked out in slices is finished first
  let A;if(buildJob&&buildJob.id===id){A=finishGen(buildJob.it);buildJob=null}else A=finishGen(buildAreaGen(id));
  AREAS[id]=A;joinLink(A);return A}
function paintArea(A){return finishGen(paintAreaGen(A))} // a repaint in one go (drainFlood: the flood goes, the floor is painted again)
function prebuildNext(){
  const A=curArea();if(!A)return;prebuildQ.length=0;
  A.exits.forEach(e=>{const k=e.to;if(!MAPS[k]||k===A.id||prebuildQ.indexOf(k)>=0)return;
    if(!AREAS[k]||(AREAS[k].used&&MAPS[k].instance&&!A.instance))prebuildQ.push(k)});
  prebuildQ.sort((a,b)=>joinsTo(A,b)-joinsTo(A,a)); // ED1: a neighbour you can see past the edge comes first
}
// NEW1 (owner, Dec 18: 117-567 ms freezes walking into the crossroads): two more jobs share the same slices. linkJob joins a
// freshly built area to its neighbours (js/join.js joinLinkGen) a step at a time; walkJob builds an area's walking maps ahead
// (js/path.js pathPrepGen): the one you're in first, then every built area next door, so neither waits for the first step over.
let linkJob=null,walkJob=null,mapJob=null; // mapJob: the minimap of an area next door (js/minimap.js mmWarmGen)
function mapNext(A){if(!A||simState.busy)return null;for(const e of A.exits){const z=ZONE_OF[e.to];if(AREAS[e.to]&&AREAS[e.to]!==A&&z&&MM_ZONES[z]&&!MM.z[z])return mmWarmGen(z)}return null}
function buildTick(){
  if(simState.busy)return; // the sim runs its own fixed steps; leave the browser to it
  const end=performance.now()+Math.max(1.5,BUILD_SLICE*fk); // a fast screen has more, shorter frames: a smaller bite of each (OPT1)
  while(performance.now()<end){
    if(linkJob){let r;try{r=linkJob.next()}catch(e){crashReport(e,'join ahead');r={done:true}}if(r.done)linkJob=null;continue}
    const cur=curArea();
    if(cur&&(!walkJob||walkJob.B!==cur)&&!pathReady())walkJob={B:cur,it:pathPrepGen()}; // the area you're in goes first
    if(!buildJob&&!prebuildQ.length&&!walkJob)walkJob=walkNext(cur);
    if(!buildJob&&!prebuildQ.length&&!walkJob&&!mapJob)mapJob=mapNext(cur);
    if(mapJob&&!walkJob&&!buildJob&&!prebuildQ.length){let r;try{r=mapJob.next()}catch(e){crashReport(e,'map ahead');r={done:true}}if(r.done)mapJob=null;continue}
    if(walkJob&&(walkJob.B===cur||!buildJob&&!prebuildQ.length)){if(!walkStep())return;continue}
    if(!buildJob){const k=prebuildQ.shift();if(!k)return;
      if(AREAS[k]&&AREAS[k].used&&MAPS[k].instance&&!(cur&&cur.instance))Object.keys(MAPS).forEach(j=>{if(MAPS[j].instance&&AREAS[j]&&AREAS[j].used)delete AREAS[j]});
      if(AREAS[k])continue;
      buildJob={id:k,it:buildAreaGen(k)}}
    let r;try{r=buildJob.it.next()}catch(e){crashReport(e,'build ahead '+buildJob.id);buildJob=null;continue} // a broken build is dropped; entering builds it again
    if(r.done){const B=AREAS[buildJob.id]=r.value;buildJob=null;linkJob=joinLinkGen(B);
      // A dungeon's lower floors come along once its first floor is ready, so the stairs down don't freeze either.
      if(B.instance)B.exits.forEach(e=>{const j=e.to;if(MAPS[j]&&MAPS[j].instance&&!AREAS[j]&&prebuildQ.indexOf(j)<0)prebuildQ.push(j)})}
  }
}
// The next area whose walking maps aren't ready: built neighbours you can walk into (joined ones first). Null when all are.
function walkNext(A){if(!A)return null;const ids=A.exits.map(e=>e.to).filter((k,i,l)=>l.indexOf(k)===i&&AREAS[k]&&AREAS[k]!==A&&!AREAS[k].instance&&!AREAS[k].pathDirty); // a changed wall: built on arrival, as before
  ids.sort((a,b)=>joinsTo(A,b)-joinsTo(A,a));
  for(const k of ids){const B=AREAS[k],P=B._paths;if(!(P&&P.ref===B.map&&P.free&&mobWalks.has(P.free)))return{B,it:pathPrepGen()}}return null}
// One step of walkJob, run with its area in place (js/past.js inArea). False when there's nothing left to do this frame.
function walkStep(){const J=walkJob,cur=curArea();
  if(J.B!==cur&&!(cur&&cur.exits.some(e=>AREAS[e.to]===J.B))){walkJob=null;return true} // walked off somewhere else: drop it
  let r;try{if(J.B===cur)r=J.it.next();else inArea(J.B,()=>{r=J.it.next()})}catch(e){crashReport(e,'walk ahead');walkJob=null;return false}
  if(r.done)walkJob=null;return true} // done, or thrown away because the area changed under it (it starts again)
function* buildAreaGen(id){
  const M=MAPS[id],rows=cobRows(id,M.tiles),w=rows[0].length,h=rows.length;
  const A={id:id,name:M.name,w:w,h:h,rows:rows.slice(),rows0:rows.slice(),map:[],objs:[],spawns:[],exits:[],fogs:[],lights:[],flames:[],chests:[],holes:[],named:[],start:null,tint:M.tint,enter:M.enter||'',wake:M.wake||'',instance:!!M.instance,seals:[],blend:M.blend||null};
  M.things.split('\n').forEach(line=>{const p=line.split('#')[0].trim().split(/\s+/);if(!p[0])return;
    const k=p[0],px=x=>x*T+8,py=y=>y*T+10;
    if(k==='obj'){const o=Object.assign({kind:p[1],x:+p[2],y:+p[3],opt:p[4]||''},AREA_OBJS[p[1]]); // opt: an optional word after x y (e.g. campfire ... pot)
      // 'half' (love pass, v0.103): drawn half a tile to the right, to sit on a room's middle line when its width doesn't
      // match (the Skeleton King's throne, the ossuary shrine). It still blocks its own tiles.
      if(o.opt==='half'||p[5]==='half'){o.ox=8;if(o.opt==='half')o.opt=''}
      {const lk=p.slice(4).find(w=>w.indexOf('look=')===0);if(lk){o.look=lk.slice(5).toUpperCase();if(o.opt===lk)o.opt=p[5]&&p[5]!=='half'&&p[5]!==lk?p[5]:''}} // OLD1 (Dec 20): which campfire look (A, C, D, E)
      if(o.opt==='against')o.opt=''; // 'against': placed right beside a building on purpose (only the map checker reads it)
      A.objs.push(o)}
    const opt=n=>(p.find(s=>s.indexOf(n+'=')===0)||'').slice(n.length+1); // name=value extras on a line
    if((k==='spawn'||k==='named')&&AREA_MOBS[p[1]]&&!TYPES[AREA_MOBS[p[1]]])return; // a monster not in the game yet (BOAR1: the Boar boss's line waits for his fight)
    if(k==='spawn'||k==='named'){const lv=p[2].split('-').map(Number),sp={type:AREA_MOBS[p[1]]||'dead',x:px(+p[3]),y:py(+p[4]),timer:0,mob:null,group:null,lv:[lv[0],lv[lv.length-1]]};A.spawns.push(sp);
      if(p.indexOf('aloof')>4)sp.aloof=1; // v0.126: seen but out of reach (never fights, never joins a camp)
      const ly=opt('lying');if(ly)sp.lying=+ly>1?+ly:1; // Dec 14 (Dungeon 1's cistern): waits (bone heap / under the water) until someone comes close (js/world.js lieUp); lying=N = wakes when anyone comes within N tiles
      const rt0=opt('route');if(rt0)sp.route=rt0.split(';').map(q=>{const c=q.split(',');return{x:px(+c[0]),y:py(+c[1])}}); // walks this loop (Greyfang v0.39; any spawn since GD1)
      // A named remembers its spawn, the object you touch to summon it and the key that takes (v0.31).
      if(k==='named'){A.named.push({x:+p[3],y:+p[4],name:p[1],sp:sp,summon:opt('summon'),key:opt('key')});
        // A wandering named (v0.39, Greyfang): walks its route loop; pack=N wolves walk with it and fight as one group.
        const pk=+opt('pack')||0;if(pk){sp.group='pack_'+p[1];for(let i=0;i<pk;i++){const f={type:'wolf',x:sp.x+(i?14:-14),y:sp.y+8,timer:0,mob:null,group:sp.group,lv:[sp.lv[0]-1,sp.lv[0]-1],follow:sp,fo:{x:i?14:-14,y:8}};A.spawns.push(f)}}}
        // A named group (v0.63, Dungeon 1): group=<name> on the line puts the spawn in that group, whatever its kind
        // (Malrec and his deacons, the Bellringer and his two cultists).
        if(opt('group'))sp.group='g_'+opt('group');
        // Packs (wolves): spawns of a pack type standing within 3 tiles of one another fight together.
        else if(TYPES[sp.type]&&TYPES[sp.type].pack){const mate=A.spawns.find(o=>o!==sp&&o.type===sp.type&&!o.follow&&Math.hypot(o.x-sp.x,o.y-sp.y)<=3*T);
          sp.group=mate?(mate.group=mate.group||'pk'+A.spawns.indexOf(mate)):null}
        // Camps (v0.62, chapel cultists): any camp mobs standing within 3 tiles of one another are one camp.
        else if(TYPES[sp.type]&&TYPES[sp.type].camp&&!sp.aloof){const mate=A.spawns.find(o=>o!==sp&&TYPES[o.type]&&TYPES[o.type].camp&&Math.hypot(o.x-sp.x,o.y-sp.y)<=3*T);
          sp.group=mate?(mate.group=mate.group||'cp'+A.spawns.indexOf(mate)):null}}
    else if(k==='exit')A.exits.push({name:p[1],tx:+p[2],ty:+p[3],to:(p.find(s=>s.indexOf('to=')===0)||'to=?').slice(3),at:(p.find(s=>s.indexOf('at=')===0)||'at=').slice(3),land:(p.find(s=>s.indexOf('land=')===0)||'').slice(5).split(',').filter(Boolean).map(Number),rim:p.indexOf('rim')>3}); // land=x,y (tiles, v0.172): exactly where you step out on the other side when you leave by this exit (a gate's far side) // at = the exit you arrive by on the other side
    else if(k==='npc'&&TOWNSFOLK[p[1]])(A.folk=A.folk||[]).push({folk:p[1],name:TOWNSFOLK[p[1]].name,x:+p[2]*T,y:+p[3]*T,ph:(A.folk||[]).length*0.37}); // townsfolk (v0.158, Town 1): stand at their station, tap for their service
    else if(k==='critter')(A.critDefs=A.critDefs||[]).push({kind:p[1],x:+p[2]*T,y:+p[3]*T,n:+p[4]||1,high:p.indexOf('high')>0,tied:p.indexOf('tied')>0,rock:p.indexOf('rock')>0}); // small living things (v0.49, world.js)
    // A barred gate (v0.62, the chapel's east gate): closed until you lift the bar from the inside (the side named, W = west).
    // Once opened it stays open for every character (saved under ashfen-gates).
    else if(k==='bar')(A.bars=A.bars||[]).push({tx:+p[1],ty:+p[2],id:p[3],from:p[4]||'W'});
    // A seal (v0.63, Dungeon 1's stairs): tiles x0..x1, y0..y1 shut by a stone slab until you walk up to the object named.
    // v0.66: or, if the last word names a named on this map (drowned_prior), until that named dies (world.js openSeal).
    // In an instance it shuts again on every fresh run.
    else if(k==='seal')A.seals.push({x0:+p[1],y0:+p[2],x1:+p[3],y1:+p[4],by:p[5],open:false});
    // A locked room (v0.71, owner Nov 21: the Drowned Prior's chamber): step inside room=x0,y0,x1,y1 while the named is up and
    // a portcullis drops over the door tiles behind you, then the flood rises over the room's whole floor (world.js checkLocks).
    else if(k==='lockin'){const r=opt('room').split(',').map(Number);(A.locks=A.locks||[]).push({x0:+p[1],y0:+p[2],x1:+p[3],y1:+p[4],by:p[5],room:{x0:r[0],y0:r[1],x1:r[2],y1:r[3]},shut:false,done:false})}
    // The finale's room (v0.79, Dungeon 1's sanctum): tiles x0..x1, y0..y1 that flood when the finale starts, all but a dry
    // ring=N tiles round the middle (world.js startFinale). Walking back in after dying there starts the finale again.
    // The way out (v0.140, owner Nov 27): stairs that rise out of the floor after the dungeon's last fight, x y = the left of
    // two tiles (world.js dungeonCleared forms them, render.js draws them rising). Walk onto them to leave.
    else if(k==='outstairs')A.outStairs={tx:+p[1],ty:+p[2]};
    else if(k==='finale')A.finale={x0:+p[1],y0:+p[2],x1:+p[3],y1:+p[4],ring:opt('ring')!==''?+opt('ring'):3} // ring=0: no dry ring (v0.311)
    else if(k==='fog')A.fogs.push({x:+p[1]*T,y:+p[2]*T,w:+p[3]*T,h:+p[4]*T});
    else if(k==='chest')A.chests.push({x:px(+p[1]),y:py(+p[2]),tx:+p[1],ty:+p[2],open:false,at:0,small:p.indexOf('small')>0}); // small: a half-buried lockbox (GD1), coin and maybe an orb, no gear
    // The area's named rare (v0.32): its own spot, empty until a spawn somewhere in the area rolls it (world.js rollRare). up = still out there.
    // v0.217 (owner, Nov 28: hunting rares isn't fun and stops the fighting): rares are named now. Always standing at their
    // spot from the start, back 5 minutes after a kill (respawnTime), like Ironshell; a blue cooldown keeps blues down.
    else if(k==='rare'){const ty=AREA_MOBS[p[1]];if(TYPES[ty])A.spawns.push({type:ty,x:px(+p[2]),y:py(+p[3]),timer:0,mob:null,group:null,lv:TYPES[ty].lv})}
  });
  A.named.forEach(n=>{n.obj=n.summon?A.objs.find(o=>o.kind===n.summon):null});
  // An instance (v0.63, Dungeon 1): nothing comes back while you're inside; walking in again starts a fresh run.
  if(A.instance)A.spawns.forEach(sp=>{sp.noRespawn=true});
  // Walk map for the game's blocked(): 0 open, 2 water, 3 scenery, 5 buildings.
  for(let y=0;y<h;y++){A.map[y]=[];for(let x=0;x<w;x++){const t=AREA_TILES[rows[y][x]];A.map[y][x]=t.walk?0:(t.tags.indexOf('water')>=0?2:3)}}
  A.objs.forEach(o=>{if(!o.blocks)return;const m=OBJECT_SOLID[o.kind]; // partly solid objects (the giant tree) only block their marked tiles
    for(let y=o.y;y<o.y+o.h;y++)for(let x=o.x;x<o.x+o.w;x++)if(!m||m[y-o.y][x-o.x]==='#')A.map[y][x]=5;});
  // Slow ground (v0.63): flood water slows everyone who wades it, you and the mobs (moveToward, fx.js). Floaters skim over.
  A.slow=new Uint8Array(w*h);for(let y=0;y<h;y++)for(let x=0;x<w;x++)if(AREA_TILES[rows[y][x]].tags.indexOf('flood')>=0)A.slow[y*w+x]=1;
  // Wading water (v0.64, owner: the crossroads creek): wade: 1 on a map lets you walk into its water, slowed like the flood
  // in Dungeon 1, a little taste of what's to come. Mobs wade too. Drawn the same; you sink to your knees (render.js).
  if(M.wade)for(let y=0;y<h;y++)for(let x=0;x<w;x++)if(rows[y][x]==='~'){A.map[y][x]=0;A.slow[y*w+x]=1}
  yield* buildHitsGen(A); // HB1: the fine collision grid (must come before seals/bars change tiles at run time)
  joinSetup(A); // ED1: borders that meet the neighbour one for one (js/join.js)
  A.seals.forEach(sl=>{sl.obj=A.objs.find(o=>o.kind===sl.by)||null;sl.named=A.named.find(n=>n.name===sl.by)||null});sealArea(A);
  (A.locks||[]).forEach(L=>{L.named=A.named.find(n=>n.name===L.by)||null});
  (A.bars||[]).forEach(b=>{b.open=!!store.get('ashfen-gates',{})[b.id];if(!b.open)A.map[b.ty][b.tx]=5});
  // Cobwebs (v0.89) hang in whichever corner of their tile has the most wall round it.
  A.objs.forEach(o=>{if(o.kind!=='cobweb')return;const wall=(x,y)=>x<0||y<0||x>=w||y>=h||!AREA_TILES[rows[y][x]].walk;let best=-1;
    [[0,0],[1,0],[0,1],[1,1]].forEach(([r,b])=>{const dx=r?1:-1,dy=b?1:-1,n=wall(o.x+dx,o.y)+wall(o.x,o.y+dy)+wall(o.x+dx,o.y+dy);if(n>best){best=n;o.cornerR=r;o.cornerB=b}})});
  // Bone walls (love pass, v0.103): a run of them is drawn as one stack, so each knows whether its neighbours are bone walls too.
  A.objs.forEach(o=>{if(o.kind!=='bone_wall')return;o.nl=A.objs.some(q=>q.kind==='bone_wall'&&q.y===o.y&&q.x===o.x-1);o.nr=A.objs.some(q=>q.kind==='bone_wall'&&q.y===o.y&&q.x===o.x+1)});
  // Holes in the tunnel walls: where Old Gnawbone's rats burrow out (the open floor just below each hole).
  for(let y=0;y<h-1;y++)for(let x=0;x<w;x++)if(rows[y][x]==='h'&&A.map[y+1][x]===0)A.holes.push({x:x*T+8,y:(y+1)*T+10,tx:x,ty:y});
  // D1PASS: the way down is lit (his pick C: a candle in each stone monk's hands; A, B: a wall torch either side).
  if(d1On(A))A.seals.forEach(sl=>{if(sl.by!=='drowned_prior')return;[[sl.x0-1,0],[sl.x1+1,1]].forEach(([tx,right])=>{const X=tx*T,Y=sl.y1*T;
    if(D1STAIR==='C'){const cx=X+(right?8:7);A.lights.push({x:cx,y:Y+20,r:50,w:34});A.flames.push({x:cx,y:Y+2,big:0,tiny:1,by:Y+15})}
    else{A.lights.push({x:X+8,y:Y+19,r:50,w:32});A.flames.push({x:X+8,y:Y+3,big:0,cp:'sconce'})}})});
  // Lights: torches and lanterns are warm, the crypt mouth is cold.
  A.objs.forEach(o=>{const cx=o.x*T+(o.ox||0)+o.w*T/2,nf=A.flames.length;o.cp=cpKind(A,o);
    // Wall torch (v0.96): hangs on the face of a north wall; its light starts on the floor just in front (never inside the wall).
    if(o.kind==='sconce'){A.lights.push({x:cx,y:(o.y+1)*T+3,r:50,w:32});A.flames.push({x:cx,y:o.y*T+3,big:0,cp:o.cp})}
    if(o.kind==='torch'){A.lights.push({x:cx,y:o.y*T-6,r:58,w:34});A.flames.push({x:cx,y:o.y*T-4,big:0})}
    if(o.kind==='town_gate'){const m=o.x*T+o.w*T/2,B=(o.y+o.h)*T;[m-22,m+23].forEach(x=>{A.lights.push({x:x,y:B-26,r:48,w:30});A.flames.push({x:x-6,y:B-22,big:0,lamp:1})});A.lights.push({x:m,y:B-6,r:34,w:22})} // v0.168: plus the town's glow through the open arch
    if(o.kind==='ground_lantern'){A.lights.push({x:o.x*T+8,y:o.y*T+9,r:30,w:24});A.flames.push({x:o.x*T+7,y:o.y*T+10,big:0,tiny:1,by:o.y*T+13,hl:1})} // the gravedigger's lantern, left burning (v0.111)
    if(o.kind==='lantern'){const L=lamp2Take(o.look),w=o.opt==='w',fw=L.flame[0][0].length,gx=w?16-L.fx-(fw%2?0:1):L.fx;A.lights.push({x:o.x*T+gx,y:o.y*T+L.fy-3,r:44,w:26});A.flames.push({x:o.x*T+gx,y:o.y*T+L.fy,big:0,lamp:1,l2:1,lw:w,look:o.look})} // OLD1 lanterns: light and flame at the look's glass
    // Wolfwood heart pass (v0.81): low gold dusk light through gaps in the canopy (more near the crossroads, fewer deeper in),
    // and foxfire's cold glow round the blight. Both drawn live too (world.js drawGlows).
    if(o.kind==='sunbeam'){A.lights.push({x:cx,y:o.y*T+8,r:46,w:20});(A.beams=A.beams||[]).push({x:cx,y:o.y*T+12,ph:ah(o.x,o.y,63)*6.3})}
    // v0.118: a faint cold breath of crypt air out of the tunnel mouth in the hillside, so the way down shows in the dark.
    if(o.kind==='foxfire'){A.lights.push({x:cx,y:o.y*T+10,r:22,w:0,c:26});(A.fox=A.fox||[]).push({x:o.x*T,y:o.y*T,ph:ah(o.x,o.y,64)*6.3,by:o.y*T+14})}
    // Town 1 (v0.143, owner Nov 27: a small hub round one square): the forge's open hearth, lit windows, the gem cutter's lamp, the wizard's orb.
    if(o.kind==='forge'){A.lights.push({x:o.x*T+14,y:o.y*T+24,r:48,w:40});A.flames.push({x:o.x*T+14,y:o.y*T+26,big:0})} // SM1: flame down on the coals inside the firebox
    if(o.kind==='townhouse'||o.kind==='bank')A.lights.push({x:o.x*T+(o.kind==='bank'?24:20),y:(o.y+o.h)*T-8,r:28,w:22});
    if(o.kind==='wizard_tower')A.lights.push({x:o.x*T+(o.ox||0)+24,y:(o.y+o.h)*T-28,r:30,w:0,c:30});
    if(o.kind==='gem_table'&&typeof GEMSTALL2!=='undefined'){const X=o.x*T+2,Y=o.y*T,G2=GEMSTALL2,by=Y+16; // STALL1: the stall's own lamp, and the stones that sparkle now and then
      A.lights.push({x:X+G2.lamp.x,y:Y+G2.lamp.y-2,r:38,w:28});A.flames.push({x:X+G2.lamp.x,y:Y+G2.lamp.y,big:0,lamp:1,gl:1,by});
      G2.glints.forEach(([x,y],i)=>A.flames.push({x:X+x,y:Y+y,big:0,gs:1+i,gn:G2.glints.length,by}))}
    if(o.kind==='orb_stand')A.lights.push({x:cx,y:o.y*T-6,r:36,w:0,c:46});
    if(o.kind==='stable'){stableStallsInit(A,o);A.lights.push({x:o.x*T+24,y:(o.y+o.h)*T-6,r:34,w:26});A.flames.push({x:o.x*T+25,y:(o.y+o.h)*T-24,big:0,lamp:1})} // a lantern hung by the stable door
    if(o.kind==='shack')A.lights.push({x:o.x*T+15,y:o.y*T+30,r:30,w:24}); // the gravedigger is home: his window throws a little warm light (v0.82)
    if(o.kind==='flowers'){A.lights.push({x:o.x*T+12,y:o.y*T+2,r:20,w:18});A.flames.push({x:o.x*T+12,y:o.y*T+2,big:0,tiny:1,by:o.y*T+6})} // a mourner's candle (v0.49)
    if(o.kind==='candlestand'){A.lights.push({x:cx,y:o.y*T,r:26,w:20,cand:o});A.flames.push({x:cx-1,y:o.y*T-6,big:0,tiny:1,by:o.y*T+17,cand:o})} // Malrec's (js/malrec_fight.js): cand = whose flame, hidden while he has it
    if(o.kind==='candle'){A.lights.push({x:cx,y:o.y*T+8,r:26,w:20});candle2Take(o.look).wicks.forEach(([x,y],i)=>A.flames.push({x:o.x*T+x,y:o.y*T+y,big:0,tiny:1,c2:1+i,by:o.y*T+14}))}
    if(o.kind==='brazier'){A.lights.push({x:cx,y:o.y*T-2,r:56,w:30});A.flames.push({x:cx,y:o.y*T+3,big:1,cp:o.cp})}
    if(o.kind==='crypt_mouth'){A.lights.push({x:cx,y:(o.y+o.h)*T-10,r:46,w:0})}
    if(o.kind==='campfire'){A.lights.push({x:cx,y:o.y*T+6,r:72,w:38});A.flames.push({x:cx,y:o.y*T+11,big:1,camp:1,look:o.look})}
    // Ruined Chapel (v0.62): the steeple's gold window, censer embers, the shrine's candle, the ash circle's coals, the smouldering books.
    if(o.kind==='chapel'){const wx=o.x*T+o.w*T/2;A.lights.push({x:wx,y:(o.y+o.h)*T-80,r:46,w:40},{x:wx,y:(o.y+o.h)*T-6,r:30,w:22})}
    if(o.kind==='censer'||o.kind==='hung_censer'){A.lights.push({x:o.x*T+13,y:o.y*T-4,r:26,w:22});A.flames.push({x:o.x*T+13,y:o.y*T-7,big:0,tiny:1,by:o.y*T})}
    if(o.kind==='shrine'){A.lights.push({x:o.x*T+15,y:o.y*T-6,r:44,w:30});A.flames.push({x:o.x*T+15,y:o.y*T-10,big:0,tiny:1});(A.rests=A.rests||[]).push({x:o.x*T+16,y:o.y*T+8})}
    if(o.kind==='ash_circle'){A.lights.push({x:cx,y:o.y*T+26,r:30,w:30})}
    if(o.kind==='book_pyre'){A.lights.push({x:cx,y:o.y*T+8,r:28,w:26});A.flames.push({x:cx,y:o.y*T+8,big:0,pyre:D1PROPS_ON})} // pyre: its own flame pictures (pyreFlame, js/world.js)
    // Dungeon 1 (v0.63): coloured light through the stained glass, the altar's own candles.
    if(o.kind==='bell_mold'){A.lights.push({x:o.x*T+16,y:o.y*T+26,r:26,w:30})}
    if(o.kind==='window'){A.lights.push({x:cx,y:o.y*T+22,r:40,w:16,c:22})}
    // The altar (LEFT4, owner Dec 24: "just make the eyes and candles glow"): each candle has a small light of its own, and the cult's eye on the cloth glows (altarEye, js/world.js).
    if(o.kind==='altar'){[6,58].forEach((x,i)=>{A.lights.push({x:o.x*T+x,y:o.y*T+1,r:26,w:20});A.flames.push({x:o.x*T+x,y:o.y*T-3,big:0,tiny:1,c2:1+i})});if(D1PROPS_ON)A.flames.push({x:o.x*T+32,y:o.y*T+8,big:0,tiny:1,eye:o})}
    if(o.kind==='mourner_shrine'){const sx=o.x*T+(o.ox||0);A.lights.push({x:sx+8,y:o.y*T+2,r:30,w:22});A.flames.push({x:sx+4,y:o.y*T,big:0,tiny:1},{x:sx+8,y:o.y*T+1,big:0,tiny:1},{x:sx+11,y:o.y*T,big:0,tiny:1})} // someone still lights these (crypt, v0.89)
    // The King's feast (love pass v0.103): candles from the table's outer end inward, burning lower as they go, the inner one out.
    if(o.kind==='feast_table'){const C=feastCandles(o);C.forEach(c=>{if(c.lit)A.flames.push({x:c.x,y:c.top-2,big:0,tiny:1})});
      const lit=C.filter(c=>c.lit);if(lit.length)A.lights.push({x:lit.reduce((a,c)=>a+c.x,0)/lit.length,y:o.y*T+2,r:34,w:22})}
    // A robber's candle stuck on a coffin lid (love pass v0.103: candles off the floor).
    if(o.kind==='coffin'&&o.opt==='candle'){A.lights.push({x:o.x*T+5,y:o.y*T+16,r:28,w:20});A.flames.push({x:o.x*T+5,y:o.y*T+11,big:0,tiny:1})} // flame on the standing stub's wick (PT4)
    // Rat tunnel love pass (Nov 27): pale glow caps on damp ground give the pool cavern and Gnawbone's den a faint cold light with a reason.
    if(o.kind==='glow_caps'){A.lights.push({x:cx,y:o.y*T+10,r:26,w:0,c:24,teal:LIGHT2});(A.caps=A.caps||[]).push({x:o.x*T,y:o.y*T,spots:glowCapSpots(o),ph:ah(o.x,o.y,65)*6.3,by:o.y*T+14})}
    // BOAR1 (Dec 20): daylight seeping in at the boar cave's way in, its only light (no flame, nothing drawn)
    if(o.kind==='cave_daylight')A.lights.push({x:cx,y:o.y*T+8,r:o.opt==='far'?78:44,w:o.opt==='far'?6:10,c:o.opt==='far'?6:10});
    if(LIGHT2&&o.kind==='light_shaft'){if(d1On(A)){A.lights.push({x:cx,y:o.y*T+10,r:50,w:0,c:30});(A.shafts2=A.shafts2||[]).push({x:cx,y:o.y*T+10,v:o.x&1,ph:ah(o.x,o.y,66)*6.3})}} // elsewhere the way in lights it (LIGHT2_SPILLS)
    else if(o.kind==='light_shaft'){A.lights.push({x:cx,y:o.y*T+8,r:54,w:0,c:30});A.motes=(A.motes||[]).concat([{x:cx,y:o.y*T+12}]);(A.shafts=A.shafts||[]).push({x:cx,y:o.y*T+12,ph:ah(o.x,o.y,66)*6.3})} // cold daylight from a crack above (its beam: world.js drawGlows)
    // FL1 (Dec 14): each flame's sort line (by) for the depth sort with characters (render.js flmMarkers): by default the
    // foot of its object, so anyone standing south of that hides the flame and anyone north of it is behind it. Floor
    // candles and hanging censers set their own above (the candle's base, the tile the censer hangs over).
    for(let i=nf;i<A.flames.length;i++){const f=A.flames[i];f.k=o.kind;if(f.by==null)f.by=(o.y+o.h)*T-1}
  });
  if(tun2On(A))tun2Lights(A); // TUN1 draft, ?tun2=1 only (js/tunnel2.js)
  if(LIGHT2&&!tun2On(A))light2Init(A);
  // Ember pits glow from below (every other tile is enough light).
  for(let y=0;y<h;y++)for(let x=0;x<w;x++)if(rows[y][x]==='K'&&(x+y)%2===0)A.lights.push({x:x*T+8,y:y*T+8,r:30,w:34});
  const st=A.exits.find(e=>e.name===M.start)||A.exits[0];
  const edge=st.tx>=w-1||st.tx<=0||st.ty>=h-1||st.ty<=0;
  A.start=edge?{x:st.tx*T+8+(st.tx>=w-1?-48:st.tx<=0?48:0),y:st.ty*T+8+(st.ty>=h-1?-48:st.ty<=0?48:0)}:areaSpot(A,st); // a few steps inside, clear of the exit
  if(!A.start)A.start={x:st.tx*T+8,y:st.ty*T+8};
  if(M.startAt)A.start={x:M.startAt[0]*T+8,y:M.startAt[1]*T+8}; // v0.64: where you start and wake when the way in is a closed gate
  yield; // after reading the map file
  A.trees=[];A.world=yield* paintAreaGen(A);yield* w2Gen(A);yield* edgeWoodsGen(A);yield* hb2RefineGen(A);
  // A flame behind a tree crown (v0.64, owner: a lantern flickering through a tree at the crossroads): flames draw after the
  // lighting, over everything, so one under a crown in front showed through the leaves. Those stay unlit-looking now.
  for(const f of A.flames){f.hid=flameHid(f,A.trees);yield} // flameHide, a flame a step (NEW1)
  yield;flameLines(A);yield;
  malrecEntTag(A); // the sanctum's candles start dark: kept out of the bake, lit live (js/malrec_entrance.js)
  if(typeof priorLightTag==='function')priorLightTag(A); // the Prior's fires (js/priorlights.js)
  yield* bakeLightGen(A);
  return A;
}

function flameHide(A){A.flames.forEach(f=>{f.hid=flameHid(f,A.trees)})}
const flameHid=(f,trees)=>trees.some(t=>t.tree&&!(Math.abs(t.y-f.by)<=1)&& /* not its own gate, stable, shrine or altar (owner, Dec 15) */ !t.prop&&!t.tree.chapel&&!t.tree.shrub&&f.x>=t.b[0]+6&&f.x<=t.b[2]-6&&f.y>=t.b[1]+6&&f.y<=t.y-4&&t.y>f.y+6&&flameUnderPic(f,t));
// OLD1 (owner, Dec 20: the crooked lanterns read unlit): the box above is rough, so a big new tree or bush standing just in front
// hid a flame its leaves never touch. Only hide one when the tree's picture really covers the flame's spot.
function flameUnderPic(f,t){const c=t.tree.c;if(!c||!c.width||typeof furMask!=='function')return true;const M=furMask(c),h=M.a.length/M.w;
  return [[0,-1],[0,-3],[1,-2],[-1,-2]].some(([dx,dy])=>{const u=Math.round(f.x+dx-t.px),v=Math.round(f.y+dy-t.py);return u>=0&&v>=0&&u<M.w&&v<h&&M.a[v*M.w+u]})}
// Which side of a flame are you on? (FL1; owner's screenshot, Dec 15: the campfire burning on his Monk's stomach.) A flame must
// agree with the thing it burns on. If that thing is in the depth sort, the flame takes its exact line: you cover both or neither.
// If it's painted on the ground (campfires, braziers, some candles), you always cover it, so the flame's line is its own foot, less
// 2 pixels: you're only behind it when your feet are above it. The old line was the bottom of the object's tile, which is lower
// than where your feet stop in front of it. Hanging censers keep the line of the tile they hang over.
function flameLines(A){
  const fit=(f,x0,y0,x1,y1,foot)=>{if(f.by==null||f.k==='hung_censer'||f.k==='censer')return;let own=null,d=9;
    for(const t of A.trees){const q=Math.abs(t.y-f.by);if(q<d&&(t.prop||t.obj||q<=1)&&t.b[0]<=x0+3&&t.b[2]>=x1-3&&t.b[1]<=y1&&t.b[3]>=y0){own=t;d=q}}
    f.by=own?own.y+(D1PROPS_ON&&f.k==='altar'?0.01:-0.01):foot-2}; // -0.01: level with it counts as in front, as it does for the object
  A.flames.forEach(f=>fit(f,f.x-2,f.y-6,f.x+6,f.y+1,f.y+1));
  (A.caps||[]).forEach(f=>fit(f,f.x,f.y-4,f.x+14,f.y+12,f.y+12));(A.fox||[]).forEach(f=>fit(f,f.x,f.y,f.x+14,f.y+12,f.y+12))}
// Light that follows the room (v0.95, owner picked B Nov 25, look of A Nov 27). Every fixed light in the area is worked out
// once, when the area is built, into two pictures: how much darkness it lifts (lmCut) and the firelight colour it adds
// (lmGlow). Light travels across open floor tile by tile, so it fills its room, creeps a little way down a hall and fades,
// but never shines through rock (tiles tagged 'wall'). Indoors (AREA_TINT spill) each light also gets a long, faint
// tail past its bright core, like real light. Outdoors spill is 0, so the open-air look stays exactly as it was.
// Drawing it each frame is two picture draws, the same cost as before; the live flicker is a small glow near each flame.
const LM=2; // one light-map cell = 2 x 2 game pixels, drawn smoothed (light is soft anyway)
function* bakeLightGen(A,only,out){ // pauses after each light; only: bake just the lights it says yes to, into out
  const w=A.w,h=A.h,AT=AREA_TINT[A.tint]||{amb:0.38},amb=AT.amb,S=AT.spill||0,RE=AT.reach||1,K=1.15; // K: the 3/4 view squashes light up and down, as the old pools did
  const wall=new Uint8Array(w*h);for(let y=0;y<h;y++)for(let x=0;x<w;x++)wall[y*w+x]=AREA_TILES[A.rows[y][x]].tags.indexOf('wall')>=0?1:0;
  const isW=(x,y)=>x<0||y<0||x>=w||y>=h||wall[y*w+x]===1;
  const CW=Math.ceil(w*T/LM),CH=Math.ceil(h*T/LM),keep=new Float32Array(CW*CH).fill(1),warm=new Float32Array(CW*CH),cool=new Float32Array(CW*CH),teal=A.lights.some(l=>l.teal)?new Float32Array(CW*CH):null;
  const RIM=10; // a wall tile only catches light on the face within 10 px of the open floor it borders
  for(const L of A.lights){if(L.ent||only&&!only(L))continue; // Malrec's sanctum candles: drawn live once lit
    const F=L.fan,R=F?F.len*K+24:L.r*Math.max(1,S>0?RE:1),tr=Math.ceil(R/T)+2,ltx=Math.floor(L.x/T),lty=Math.floor(L.y/T);
    const x0=Math.max(0,ltx-tr),y0=Math.max(0,lty-tr),x1=Math.min(w-1,ltx+tr),y1=Math.min(h-1,lty+tr),bw=x1-x0+1,bh=y1-y0+1;
    const geo=new Float32Array(bw*bh).fill(1e9),dir=(tx,ty)=>Math.hypot(tx*T+8-L.x,(ty*T+8-L.y)*K);
    // Where the light starts: its own tile, or (a lamp hung on a wall) the open tile just in front of it, else any open neighbour.
    const seeds=[];if(!isW(ltx,lty))seeds.push([ltx,lty]);else if(!isW(ltx,lty+1))seeds.push([ltx,lty+1]);
    else for(let dy=-1;dy<=1;dy++)for(let dx=-1;dx<=1;dx++)if(!isW(ltx+dx,lty+dy))seeds.push([ltx+dx,lty+dy]);
    const q=[];seeds.forEach(([sx,sy])=>{if(sx<x0||sx>x1||sy<y0||sy>y1)return;geo[(sy-y0)*bw+sx-x0]=dir(sx,sy);q.push(sx,sy)});
    // Spread across open tiles (a few passes of a simple queue; boxes are small). Diagonal steps can't squeeze between two walls.
    const st=[[1,0,T],[-1,0,T],[0,1,T*K],[0,-1,T*K],[1,1,Math.hypot(T,T*K)],[-1,1,Math.hypot(T,T*K)],[1,-1,Math.hypot(T,T*K)],[-1,-1,Math.hypot(T,T*K)]];
    for(let i=0;i<q.length;i+=2){const x=q[i],y=q[i+1],g=geo[(y-y0)*bw+x-x0];if(g>R+T*2)continue;
      for(const [dx,dy,c] of st){const nx=x+dx,ny=y+dy;if(nx<x0||nx>x1||ny<y0||ny>y1||isW(nx,ny))continue;if(dx&&dy&&isW(x+dx,y)&&isW(x,y+dy))continue;
        const j=(ny-y0)*bw+nx-x0;if(g+c<geo[j]-0.01){geo[j]=g+c;q.push(nx,ny)}}}
    // In plain sight (the tile's walked distance is about its straight-line distance), use the straight line for a round pool.
    const seen=(tx,ty)=>{const g=geo[(ty-y0)*bw+tx-x0];return g<1e9&&g<=dir(tx,ty)*1.09+6};
    const c0x=Math.max(0,Math.floor((L.x-R)/LM)),c1x=Math.min(CW-1,Math.ceil((L.x+R)/LM)),c0y=Math.max(0,Math.floor((L.y-R/K)/LM)),c1y=Math.min(CH-1,Math.ceil((L.y+R/K)/LM));
    for(let cy=c0y;cy<=c1y;cy++)for(let cxl=c0x;cxl<=c1x;cxl++){
      const px=cxl*LM+LM/2,py=cy*LM+LM/2,tx=Math.floor(px/T),ty=Math.floor(py/T);if(tx<x0||tx>x1||ty<y0||ty>y1)continue;
      const direct=Math.hypot(px-L.x,(py-L.y)*K);let d=1e9,rim=1; // rim: a spill dies away over a wall's edge instead of glowing on the rock
      const own=!isW(tx,ty);
      if(own&&seen(tx,ty))d=direct;
      else for(let dy=-1;dy<=1;dy++)for(let dx=-1;dx<=1;dx++){const nx=tx+dx,ny=ty+dy;if(nx<x0||nx>x1||ny<y0||ny>y1||isW(nx,ny))continue;
        if(own){if(dx&&dy&&isW(tx+dx,ty)&&isW(tx,ty+dy))continue}
        else{if(dx&&dy)continue; // a wall face lights from the floor straight in front of it, and only near that edge
          const edge=dx>0?(tx+1)*T-px:dx<0?px-tx*T:dy>0?(ty+1)*T-py:py-ty*T;if(edge>RIM)continue;rim=Math.max(0,Math.min(rim,1-edge/5))}
        const g=geo[(ny-y0)*bw+nx-x0];if(g>=1e9)continue;
        const v=seen(nx,ny)?direct:g+Math.hypot(px-(nx*T+8),(py-(ny*T+8))*K);if(v<d)d=v}
      if(d>=R)continue;
      const v=Math.max(0,1-d/L.r),core=F?spillAt(F,px-L.x,py-L.y)*rim:v*v,tail=F?S*0.5*F.k*Math.pow(1-d/R,2):S>0?S*Math.pow(1-d/R,1.6):0;
      const o=cy*CW+cxl;keep[o]*=1-Math.min(1,(core*0.9+tail)/(1-amb));
      if(L.w>0)warm[o]+=(core+tail*0.8)*L.w/255;if(L.c>0)(L.teal?teal:cool)[o]+=(core+tail*0.8)*L.c/255;
    }
    yield}
  // Soften by a few pixels so the light's edge follows curved cave walls instead of showing the square tiles it was worked out on.
  const cut=new Float32Array(CW*CH);for(let o=0;o<CW*CH;o++)cut[o]=1-keep[o];
  for(const a of teal?[cut,warm,cool,teal]:[cut,warm,cool]){blurCells(a,CW,CH,3);yield}
  for(let o=0;o<CW*CH;o++)keep[o]=1-cut[o];
  const mk=()=>{const c=document.createElement('canvas');c.width=CW;c.height=CH;return c};
  const cutC=mk(),gloC=mk(),ci=cutC.getContext('2d').createImageData(CW,CH),gi=gloC.getContext('2d').createImageData(CW,CH);
  for(let cy=0;cy<CH;cy++){for(let o=cy*CW;o<(cy+1)*CW;o++){const p=o*4;ci.data[p+3]=Math.round((1-keep[o])*255);
    const aw=warm[o],ac=cool[o],at=teal?teal[o]:0,s=aw+ac+at,a=Math.min(1,s);if(a<=0)continue;
    gi.data[p]=(255*aw+170*ac+60*at)/s;gi.data[p+1]=(150*aw+200*ac+215*at)/s;gi.data[p+2]=(60*aw+215*ac+190*at)/s; // teal: the glow caps' own colour (LIGHT2)
    gi.data[p+3]=Math.round(a*255)}
    if(cy%32===31)yield}
  putPx(cutC.getContext("2d"),ci);putPx(gloC.getContext("2d"),gi);
  out=out||A;out.lmCut=cutC;out.lmGlow=gloC;
}
// Box blur in place, r cells each way, across then down.
function blurCells(a,W,H,r){const tmp=new Float32Array(Math.max(W,H)),n=2*r+1;
  for(let y=0;y<H;y++){let s=0;for(let x=-r;x<=r;x++)s+=a[y*W+Math.min(W-1,Math.max(0,x))];
    for(let x=0;x<W;x++){tmp[x]=s/n;s+=a[y*W+Math.min(W-1,x+r+1)]-a[y*W+Math.max(0,x-r)]}for(let x=0;x<W;x++)a[y*W+x]=tmp[x]}
  for(let x=0;x<W;x++){let s=0;for(let y=-r;y<=r;y++)s+=a[Math.min(H-1,Math.max(0,y))*W+x];
    for(let y=0;y<H;y++){tmp[y]=s/n;s+=a[Math.min(H-1,y+r+1)*W+x]-a[Math.max(0,y-r)*W+x]}for(let y=0;y<H;y++)a[y*W+x]=tmp[y]}}
// Draw the part of a light map under a world rectangle (wx, wy, ww x wh game pixels) at dx, dy on ctx, clipped to the map.
function drawLightMap(ctx,img,wx,wy,ww,wh,dx,dy){
  const sx=Math.max(0,wx),sy=Math.max(0,wy),ex=Math.min(img.width*LM,wx+ww),ey=Math.min(img.height*LM,wy+wh);if(ex<=sx||ey<=sy)return;
  const sm=ctx.imageSmoothingEnabled;ctx.imageSmoothingEnabled=true;
  ctx.drawImage(img,sx/LM,sy/LM,(ex-sx)/LM,(ey-sy)/LM,dx+sx-wx,dy+sy-wy,ex-sx,ey-sy);ctx.imageSmoothingEnabled=sm;
}
// The woods carry on past the map edges (v0.64 top and bottom; v0.76 all four sides and the corners, for "Character always
// centred": the camera now shows past every edge). The edge's own trees carry on (so roads and clearings that run off the
// map stay open), and further out the gaps close up into deeper forest, with the odd dead snag. Outdoors only; you can
// never walk there. Shadows go into the mirrored ground strips.
// ED1 (owner, Dec 14: "you feel like you should be able to walk there but you can't"): an area with an `edge` list in its map
// has a closed wood all round. The tree line has no gaps and the ground behind it is forest floor, never a flipped copy of the
// area's paths. Only what really crosses the border stays open: each road and stream in the list, following the line it takes
// in the next area (GEO1, one piece of land), so both sides of a border show the same place.
const CLOSED_EDGES={has:id=>!!(MAPS[id]&&MAPS[id].edge)};
// An `edge` entry: [side, first tile, last tile, 'road'|'water', line, clear]. line = [[tiles out, tiles sideways], ...];
// clear = tiles kept open either side (a field outside a gate). Returned per side (top, bottom, left, right) in pixels.
function edgeRoads(A){const out=[[],[],[],[]];
  (MAPS[A.id].edge||[]).forEach(([side,a,b,kind,line,clear])=>out[['north','south','west','east'].indexOf(side)].push(
    {a:a*T,b:(b+1)*T,kind,line:(line||[[0,0],[14,0]]).map(([d,o])=>[d*T,o*T]),pad:clear?clear*T:kind==='water'?20:13}));
  return out}
function roadBend(r,d){const L=r.line;for(let i=1;i<L.length;i++)if(d<=L[i][0]){let t=Math.max(0,(d-L[i-1][0])/(L[i][0]-L[i-1][0]));t=t*t*(3-2*t);return L[i-1][1]+(L[i][1]-L[i-1][1])*t}
  return L[L.length-1][1]}
const EDGE_WILD=new Set(['needles','moss','fern','blight','grass','dead_grass']); // grounds that may carry on past a closed edge
function* closeEdgeGen(A,c,eg){
  if(!CLOSED_EDGES.has(A.id)||!readsPixels())return;
  // A patch of plain forest floor to lay wherever the flipped ground would show a path, water, gravel or trampled ash.
  const firs=A.tint==='wood'||A.tint==='chapel',base=firs?'needles':'grass';
  const FW=256,FH=128,f=document.createElement('canvas');f.width=FW;f.height=FH;const fg=f.getContext('2d');
  yield* paintGroundGen({w:FW/T,h:FH/T},fg,(x,y)=>firs&&ah(x>>1,y>>1,170)<0.25?'moss':base);
  const FR=(x,y,w,h,col)=>{fg.fillStyle=col;fg.fillRect(x,y,w,h)};
  for(let i=0;i<FW*FH/256*4;i++)groundDetail(FR,base,Math.floor(ah(i,1,171)*FW),Math.floor(ah(i,2,171)*FH),0);
  const fl=new Uint32Array(fg.getImageData(0,0,FW,FH).data.buffer),roads=edgeRoads(A),W=A.w*T,H=A.h*T;
  const sides=[[c.edgeTop,W,(i,d)=>[i,d],0,0],[c.edgeBot,W,(i,d)=>[i,c.edgeBot.height-1-d],0,H-c.edgeBot.height],
    [c.edgeLeft,H,(i,d)=>[d,i],0,0],[c.edgeRight,H,(i,d)=>[c.edgeRight.width-1-d,i],W-c.edgeRight.width,0]];
  // Water and its muddy bank. The wet field is slow to sample, so only tiles beside water ask it.
  const gr=areaGroundOf(A),nearW=new Uint8Array(A.w*A.h);for(let y=0;y<A.h;y++)for(let x=0;x<A.w;x++)if(gr(x,y)==='water')for(let j=-1;j<=1;j++)for(let i=-1;i<=1;i++){const a=x+i,b=y+j;if(a>=0&&b>=0&&a<A.w&&b<A.h)nearW[b*A.w+a]=1}
  const wet=(x,y)=>nearW[(y>>4)*A.w+(x>>4)]===1&&A.wetV(x,y)>-0.15,wildT=eg.types.map(n=>EDGE_WILD.has(n));
  for(let s=0;s<4;s++){const [cv,L,at,ox,oy]=sides[s],w=cv.width,D=s<2?cv.height:w,g=cv.getContext('2d'),im=g.getImageData(0,0,w,cv.height),px=new Uint32Array(im.data.buffer),src=px.slice();
    const wild=(x,y)=>wildT[eg.at[(y+oy)*W+x+ox]];
    const wobs=new Float32Array(L);for(let i=0;i<L;i++)wobs[i]=4+ah(i>>2,s,172)*7; // the last few pixels keep their own ground so the border has no seam
    yield;
    for(let d=0;d<D;d++){
      const dr=d%64<32?d%32:31-d%32, // a road or stream repeats its last two tiles, back and forth
        dim=1-0.45*Math.min(1,d/130), // and the wood gets darker the deeper you look
        RD=roads[s],bend=RD.map(r=>roadBend(r,d));
      if(d%8===7)yield; // never a long stop on a phone
      for(let i=0;i<L;i++){const [x,y]=at(i,d),o=y*w+x;let v=src[o];
        if(d>wobs[i]){if(!wild(x,y)||A.g3rim&&A.g3rim[(y+oy)*W+x+ox]||wet(x+ox,y+oy))v=fl[((y%FH+FH)%FH)*FW+x%FW];
          for(let q=0;q<RD.length;q++){const r=RD[q],j=Math.round(i-bend[q]);if(j<r.a-12||j>=r.b+12||j<0||j>=L)continue;
            const [rx,ry]=at(j,dr);if(r.kind==='water'?wet(rx+ox,ry+oy):!wild(rx,ry))v=src[ry*w+rx]}}
        if(dim<1)v=((v&0xff000000)|(((v>>>16&255)*dim)<<16)|(((v>>>8&255)*dim)<<8)|((v&255)*dim))>>>0;
        px[o]=v}}
    g.putImageData(im,0,0);yield}
  A.g3rim=null}
const EDGE_DEPTH=22; // tiles of woods past each edge: half of the longest view (VIEW_LONG in js/render.js), zoomed all the way out
function* edgeWoodsGen(A){ // pauses after each row of edge trees
  if(A.instance||A.tint==='earth'||A.tint==='crypt'||A.tint==='vault')return;
  const W=A.w,H=A.h,wd=A.world,treeN={tree:1,fir:1,dead_tree:1};
  const nm=(x,y)=>{x=Math.max(0,Math.min(W-1,x));y=Math.max(0,Math.min(H-1,y));return AREA_TILES[A.rows[y][x]].name};
  const open=n=>{const t=Object.values(AREA_TILES).find(t=>t.name===n);return t&&t.walk&&t.tags.indexOf('path')<0&&n!=='bridge'};
  const fallback=A.tint==='wood'||A.tint==='chapel'?'fir':'tree';
  const sh=(cv,x,y,r)=>{if(!cv)return;const g=cv.getContext('2d');g.fillStyle='rgba(0,0,0,0.35)';g.beginPath();g.ellipse(x,y,r,Math.max(2,Math.round(r/3)),0,0,7);g.fill()};
  // Each side: how long it runs, which map tile sits k rows in from it at position i, where tile k-out lands, and its shadow strip.
  // Left and right run past both ends (i from -EDGE_DEPTH) so the corners fill too.
  const SIDES=[
    {n:W,lo:0,hi:W,src:(i,k)=>nm(i,k-1),at:(i,k)=>[i,-k],cv:wd.edgeTop,shp:(x,y)=>[x,-y]},
    {n:W,lo:0,hi:W,src:(i,k)=>nm(i,H-k),at:(i,k)=>[i,H-1+k],cv:wd.edgeBot,shp:(x,y)=>[x,wd.edgeBot.height-(y-H*T)]},
    {n:H,lo:-EDGE_DEPTH,hi:H+EDGE_DEPTH,src:(i,k)=>nm(k-1,i),at:(i,k)=>[-k,i],cv:wd.edgeLeft,shp:(x,y)=>[-x,y]},
    {n:H,lo:-EDGE_DEPTH,hi:H+EDGE_DEPTH,src:(i,k)=>nm(W-k,i),at:(i,k)=>[W-1+k,i],cv:wd.edgeRight,shp:(x,y)=>[wd.edgeRight.width-(x-W*T),y]}];
  const THIN=(MAPS[A.id]&&MAPS[A.id].edgeThin)||[],thinOf=(si,i)=>THIN.find(t=>['north','south','west','east'].indexOf(t[0])===si&&i>=t[1]&&i<=t[2]);
  // THIN1 (owner, Dec 20: "they're so crammed"): an edgeThin stretch with a 6th number spreads its trees at least that many tiles
  // apart, counting the map's own trees too, so the woods past the edge read as single trees like the woods inside.
  const stood=[];if(THIN.some(t=>t[5]))for(let y=0;y<H;y++)for(let x=0;x<W;x++)if(treeN[nm(x,y)])stood.push([x,y,0]);
  const roomFor=(x,y,r)=>{if(stood.some(p=>Math.hypot(p[0]-x,(p[1]-y)*0.7)<Math.max(r,p[2])))return false;stood.push([x,y,r]);return true};
  for(let si=0;si<SIDES.length;si++){const S=SIDES[si];
    // The kind of wood an edge has: whatever tree is most common in its first few rows.
    const kindNear=i=>{const c={};for(let j=1;j<=4;j++)for(let d=-4;d<=4;d++){const n=S.src(i+d,j);if(treeN[n])c[n]=(c[n]||0)+1}
      return Object.keys(c).sort((a,b)=>c[b]-c[a])[0]||fallback};
    // A closed wood keeps the edge's own mix (firs among the oaks by Wolfwood), so the trees match across the border.
    const mixes={},kindMix=(i,k)=>{const l=mixes[i]||(mixes[i]=[]);if(!l.length)for(let j=1;j<=4;j++)for(let d=-4;d<=4;d++){const n=S.src(i+d,j);if(treeN[n]&&n!=='dead_tree')l.push(n)}return l[Math.floor(ah(i,k,176+si)*l.length)]||fallback};
    const roads=CLOSED_EDGES.has(A.id)?edgeRoads(A)[si]:null; // ED1: a closed wood, open only where a real way out runs through
    for(let k=1;k<=EDGE_DEPTH;k++){for(let i=S.lo;i<S.hi;i++){
      if(roads){
        if(roads.some(r=>Math.abs((i+0.5)*T-(r.a+r.b)/2-roadBend(r,(k-0.5)*T))<(r.b-r.a)/2+r.pad))continue;
        if(k>1&&ah(i,k,160+si*7)>(k===2?0.95:0.82))continue; // the first row has no gaps
        const th=thinOf(si,i);if(th&&ah(i,k,171+si*7)>th[3])continue; // CHAPEL1: edgeThin opens this stretch (first row too)
        const thDead=!!th&&ah(i,k,169+si*7)<th[4];if(th&&th[5]&&!roomFor(...S.at(i,k),th[5]*(thDead?1.6:1)*(0.85+0.35*ah(i,k,177+si*7))))continue; // THIN1: each tree on its own
        const [tx,ty]=S.at(i,k),out=k===1?Math.floor(ah(i>>2,k,165+si*7)*8+ah(i,k,166+si*7)*4):0,al=Math.floor(ah(i,k,168+si*7)*7)-3, // uneven, so the tree line isn't ruled
          dx=k===1?0:Math.floor(ah(i,k,174+si*7)*11)-5,
          bx=tx*T+(si===2?-out+dx:si===3?out+dx:al+(k>1?al:0)),by=ty*T+(si===0?-out+dx:si===1?out+dx:al+(k>1?al:0)),im=pickTree(A,thDead?'dead_tree':kindMix(i,k),tx,ty);
        if(ty>=0&&ty<H||si<2){const [sx,sy]=S.shp(bx+8+im.shx,by+14);sh(S.cv,sx,sy,im.sh)}
        A.trees.push(treeAt(im,bx,by,by+13));yield;continue}
      const src=S.src(i,k);let n=null;
      // CHAPEL1 (owner, Dec 20): a map's edgeThin [[side, from, to, keep, dead]] thins its closed wood along one stretch (keep =
      // share of the trees left) and turns a share of what's left into dead oaks, so a path beside the edge isn't a solid wall.
      const th=thinOf(si,i),keep=th?th[3]:1;
      if(treeN[src])n=ah(i,k,160+si*7)<0.9*keep?src:null; // the edge's own trees carry on (one in ten left out, so it isn't a mirror)
      else if(k>=2&&open(src)&&[-1,0,1].every(d=>open(S.src(i+d,k))&&open(S.src(i+d,1)))&&ah(i,k,162+si*7)<Math.min(0.85,0.12+0.1*k)*keep)n=kindNear(i); // gaps close up further out, a few clearings stay
      if(!n)continue;if(n==='tree'&&ah(i,k,164+si*7)<0.05)n='dead_tree'; // now and then a dead snag
      if(th&&n!=='dead_tree'&&ah(i,k,169+si*7)<th[4])n='dead_tree';
      const [tx,ty]=S.at(i,k),bx=tx*T,by=ty*T,im=pickTree(A,n,tx,ty);
      if(ty>=0&&ty<H||si<2){const [sx,sy]=S.shp(bx+8+im.shx,by+14);sh(S.cv,sx,sy,im.sh)} // corner shadows fall outside the strips
      A.trees.push(treeAt(im,bx,by,by+13));HB_CUR=null;yield}}}
}
// Shut every seal again (a fresh instance visit) and block its tiles.
function sealArea(A){A.seals.forEach(sl=>{sl.open=false;for(let y=sl.y0;y<=sl.y1;y++)for(let x=sl.x0;x<=sl.x1;x++)A.map[y][x]=5})}

/* ---------- Painting: ground first, then scenery from the top row down so taller things overlap correctly ---------- */
// Colours from the moonlit graveyard mock-up (art/palette.md family).
const AP={out:'#0b0a0f',dg:['#29281f','#2b2a20','#2f2d22','#33301f'],dgTuft:'#3a3727',dgDot:'#454030',
  gg:['#222a1e','#242c20','#28301f','#262c20'],ggTuft:'#33402c',ggTuft2:'#2c3a27',
  path:'#5a4c3d',pathHi:'#6e5a48',pebble:'#8a7460',road:'#6e5a48',roadHi:'#8a7460',rut:'#4a3e32',
  mud:'#28241b',mudDk:'#1c1a14',marsh:'#25312a',reed:'#4d6640',reedHi:'#6f8a5a',
  water:'#132430',waterHi:'#22404e',glint:'#b9cbbf',
  leaf:'#223020',leafHi:'#3a4d33',leafTop:'#56704a',leafDk:'#1a2618',trunk:'#3b3128',trunkHi:'#4a3e32',twig:'#5a4c3d',
  stone:'#6b6470',stoneHi:'#8d8692',stoneDk:'#4d4752',stoneDk2:'#3a3343',moss:'#4d6640',
  iron:'#2b2738',ironHi:'#4a4256',ironTip:'#6b6480',brick:'#4a4256',brickHi:'#57506a',mortar:'#2b2738',
  wood:'#5a4030',woodHi:'#7a5a42',woodDk:'#3b2a1e',roof:'#3b2616',roofHi:'#5a3a22',dirt:'#3b3128',dirtHi:'#4a3e32',bell:'#8a6f1a',bellHi:'#c9a227',
  flr:'#2a2733',cave:['#3a3127','#362e25','#3e3429','#332b22'],caveHi:'#4c4032',caveDk:'#1f1a15',earth:'#0e0b09',earthHi:'#2a221a',earthFace:'#57442f',earthFace2:'#3e3024',root:'#5a4632',rootHi:'#7a6248',fungus:'#c9c2a8',fungusDk:'#8f8a76',plank:'#6a5038',plankHi:'#8a6a4a',plankDk:'#3e2c1e',flr2:'#26232e',flrHi:'#312d3b',flrLine:'#1b1922',rock:'#14121a',rockHi:'#24212c',bone:'#b9b0a0',boneDk:'#857c6e',
  // Wolfwood (v0.40, Dusk hush): needles, moss, blight, firs, boulders and the pale dead giant.
  needles:['#2c2a1e','#2f2c20','#33301f','#2a281c'],needleHi:'#4a3c26',needleDk:'#221f16',cone:'#5a4630',
  mossG:['#263420','#29381f','#2c3b22','#24311e'],mossHi:'#3a4d2c',mossDk:'#1e2a1a',
  blight:['#3a3936','#3e3d39','#42403b','#383733'],ash:'#6a675f',crack:'#2a2926',
  fern:'#3d5a32',fernHi:'#56704a',fernDk:'#2a3f24',
  firDk:'#101c17',fir:'#182b22',firHi:'#24402f',firTop:'#35563f',
  bould:'#5a5a55',bouldHi:'#7c7b73',bouldDk:'#36362f',
  bark:'#7d786e',barkHi:'#aaa498',barkDk:'#4f4b44',
  // Ruined Chapel (v0.62, Vesper embers, from tools/chapel_takes.py take A): trampled ash, gravel, broken flagstones, herb rows,
  // running-bond grey stone with ivy, slate roofs, warm candle gold.
  ashG:['#2c2d2e','#302f2e','#343330','#2a2b2b'],ashHi:'#55534f',ashDk:'#212122',ember:'#ff8a3c',
  grav:['#4a4740','#4f4b44','#45423c','#535048'],gravHi:'#6a645a',gravDk:'#36332e',
  flag:['#4a4a52','#52525a','#46464e','#4e4e57'],flagLine:'#2a2a31',flagHi:'#64646e',
  herbG:['#283421','#2b3823','#2e3b25','#263020'],herb:'#3e5a32',herbHi:'#5e7a40',herbFl:'#9a86b0',
  cst:'#5a5a64',cstHi:'#84848e',cstDk:'#3a3a42',cstMor:'#2c2c33',ivy:'#34502e',ivyHi:'#4a6a3a',
  slate:'#3e3236',slateHi:'#54464a',slateDk:'#2a2226',gold:'#ffd070',goldHi:'#fff0c8',
  cloth:'#3a2a30',clothDk:'#281c22',sigil:'#aa2822',
  // Dungeon 1 (v0.63): knee-deep flood water over the crypt floor, dark pew wood, red cult cloth, stained glass, ember pits.
  flood:['#18252d','#1b2a33','#172229','#1e2e38'],floodHi:'#33505c',floodDk:'#0f181e',
  // v0.66: where the Drowned Prior's flood drained away: dark wet stone, silt, puddles left in the hollows, drowned weed.
  drained:['#262a30','#2a2f36','#23272c','#2e333a'],silt:'#3a3a34',weed:'#2e4436',weedHi:'#46604a',
  pew:'#4a3424',pewHi:'#6a4c34',pewDk:'#2e2016',red:'#7a1c1c',redHi:'#a8302a',redDk:'#4a1012',
  glassR:'#b0302a',glassB:'#3a5aa8',glassG:'#e0b040',glassV:'#5a8a4a',lead:'#14121a',
  pit:'#1a0f0c',coal:'#5a2414',emb:'#ff8a3c',embHi:'#ffd27a',clay:'#7a4a32',clayHi:'#9a6a48',clayDk:'#4a2c1e'};

function groundCol(n,r){
  if(n==='dead_grass')return AP.dg[Math.floor(r*4)];if(n==='grass')return AP.gg[Math.floor(r*4)];
  if(n==='dirt_path'||n==='gate'||n==='broken_fence')return r<0.5?AP.path:(r<0.8?'#54473a':AP.pathHi);
  if(n==='road')return r<0.6?AP.road:'#665443';if(n==='mud')return r<0.7?AP.mud:'#2c2820';if(n==='marsh')return r<0.6?AP.marsh:'#2a3a30';
  if(n==='water')return r<0.7?AP.water:'#16293a';if(n==='cave_dirt'||n==='dirt_slope')return AP.cave[Math.floor(r*4)];if(n==='bridge')return AP.road;if(n==='moss')return AP.mossG[Math.floor(r*4)];if(Array.isArray(AP[n]))return AP[n][Math.floor(r*4)];if(n==='fern')return AP.needles[Math.floor(r*4)];if(n==='ash')return AP.ashG[Math.floor(r*4)];if(n==='gravel')return AP.grav[Math.floor(r*4)];if(n==='flagstone')return AP.flag[Math.floor(r*4)];if(n==='herbs')return AP.herbG[Math.floor(r*4)];if(n==='floor'||n==='stairs')return r<0.5?AP.flr:(r<0.8?AP.flr2:AP.flrHi);if(n==='steps')return AP.flag[Math.floor(r*4)];return AP.dg[0]}
/* ---------- Water with natural edges (v0.52, owner Nov 20: square water read like a path) ----------
   Walking still uses the square tiles; only the look changes. Each tile is 1 (water) or 0 (land) at its centre; blending
   those across the tile and adding two layers of slow wobble gives one smooth shape whose banks curve across tile lines.
   v below 0 is land, above 0 is water; the bigger v, the deeper. Rules in docs/area-rules.md (Natural shapes). */
// The same smooth noise from a pre-filled grid of lattice values: far faster when a whole area is painted pixel by pixel.
function noiseGrid(W,H,p,s){const nx=Math.ceil(W/p)+2,ny=Math.ceil(H/p)+2,L=new Float32Array(nx*ny);for(let j=0;j<ny;j++)for(let i=0;i<nx;i++)L[j*nx+i]=ah(i,j,s);
  return (x,y)=>{const u=x/p,v=y/p,i=u|0,j=v|0,fx=u-i,fy=v-j,sx=fx*fx*(3-2*fx),sy=fy*fy*(3-2*fy),k=j*nx+i,a=L[k],b=L[k+1],c=L[k+nx],d=L[k+nx+1];
    return a+(b-a)*sx+(c-a)*sy+(a-b-c+d)*sx*sy}}
function waterField(A,groundOf){
  const wet=[];for(let y=0;y<A.h;y++){wet[y]=[];for(let x=0;x<A.w;x++)wet[y][x]=groundOf(x,y)==='water'?1:0}
  const m=(x,y)=>wet[Math.max(0,Math.min(A.h-1,y))][Math.max(0,Math.min(A.w-1,x))];
  const N1=noiseGrid(A.w*T+16,A.h*T+16,40,201),N2=noiseGrid(A.w*T+16,A.h*T+16,13,202);
  const dry=new Set(['road','dirt_path','gate','floor','stairs']); // never let water creep onto a road or a built floor
  const bl=(px,py)=>{const u=(px+0.5)/T-0.5,v=(py+0.5)/T-0.5,i=Math.floor(u),j=Math.floor(v),fx=u-i,fy=v-j;
    return m(i,j)*(1-fx)*(1-fy)+m(i+1,j)*fx*(1-fy)+m(i,j+1)*(1-fx)*fy+m(i+1,j+1)*fx*fy};
  return (px,py)=>{const tx=Math.floor(px/T),ty=Math.floor(py/T);
    if(!wet[ty]||wet[ty][tx]===undefined)return -1;
    if(!wet[ty][tx]&&dry.has(groundOf(tx,ty)))return -1;
    // Averaging a small square of blended samples turns a staircase of tiles into a slope.
    let f=0;for(let sy=-6;sy<=6;sy+=6)for(let sx=-6;sx<=6;sx+=6)f+=bl(px+sx,py+sy);f/=9;
    return f-0.5+(N1(px,py)-0.5)*0.5+(N2(px,py)-0.5)*0.22}}
function* paintWaterGen(A,g,groundOf){ // pauses after each water-edge tile
  const V=waterField(A,groundOf);A.wetV=V;
  const near=[];for(let y=0;y<A.h;y++)for(let x=0;x<A.w;x++){let n=0;for(let j=-1;j<=1;j++)for(let i=-1;i<=1;i++){const a=x+i,b=y+j;if(a>=0&&b>=0&&a<A.w&&b<A.h&&groundOf(a,b)==='water')n=1}if(n)near.push([x,y])}
  if(!near.length)return;
  // Written into a blank layer laid over the ground (putOver), not read back from it: Firefox can block pixel reads (v0.247).
  const W=A.w*T,H=A.h*T,img=g.createImageData(W,H),d=img.data;
  // Colours written as whole pixels (one 32-bit number each, in the byte order of this device) rather than four bytes apiece.
  const d32=new Uint32Array(d.buffer),le=new Uint8Array(new Uint32Array([1]).buffer)[0]===1,C={};
  const col=h=>{let c=C[h];if(c===undefined){const r=parseInt(h.slice(1,3),16),gg=parseInt(h.slice(3,5),16),b=parseInt(h.slice(5,7),16);
    c=C[h]=le?((255<<24)|(b<<16)|(gg<<8)|r)>>>0:((r<<24)|(gg<<16)|(b<<8)|255)>>>0}return c};
  const put=(x,y,h)=>{d32[y*W+x]=col(h)};
  const cave=A.tint==='earth',NB=noiseGrid(W+16,H+16,24,204),N9=noiseGrid(W+16,H+16,9,205),N11=noiseGrid(W+16,H+16,11,206);
  // The land a water tile's dry bits belong to: the neighbour on that side, else any land next to it.
  const bankOf=(tx,ty,ox,oy)=>{const sx=ox<8?-1:1,sy=oy<8?-1:1;for(const [dx,dy] of [[sx,0],[0,sy],[sx,sy],[-sx,0],[0,-sy],[-sx,-sy],[sx,-sy],[-sx,sy]]){const n=groundOf(tx+dx,ty+dy);if(n!=='water')return n}return cave?'cave_dirt':'mud'};
  for(const [tx,ty] of near){const isW=groundOf(tx,ty)==='water';
    for(let oy=0;oy<T;oy++)for(let ox=0;ox<T;ox++){const px=tx*T+ox,py=ty*T+oy,v=V(px,py);
      const bankW=0.07+0.13*NB(px,py); // the wet strip changes width along the bank
      if(v<0){if(tun1On(A))continue; // TUN1 painted its own wet bank
        if(v>-bankW)put(px,py,cave?(ah(px,py,5)<0.5?'#2a231b':'#241e17'):(ah(px,py,5)<0.6?AP.mud:(ah(px,py,6)<0.5?'#2c2820':AP.mudDk))); // wet mud
        else if(isW&&!tun2On(A))put(px,py,groundPatch(bankOf(tx,ty,ox,oy),px,py,A.patch)); // land biting into a water tile
        continue}
      let c;
      if(v<0.03)c='#0d1a22';                                               // dark wet rim right at the edge
      else if(V(px,py-3)<0||V(px,py-2)<0)c='#0f1e28';                      // the north bank's shadow on the water (3/4 view)
      else if(v<0.11)c=ah(px,py,7)<0.55?'#1d3842':'#1a333e';               // shallows, a touch lighter and greener
      else if(v<0.2)c=ah(px,py,8)<0.5?'#16293a':AP.water;                  // stepping down
      else c=v>0.42&&N9(px,py)<0.5?'#0f202b':(N11(px,py)<0.45?'#16293a':AP.water); // deep, in soft patches
      put(px,py,c)}yield}
  yield* putOverGen(g,img);
  // Bank details on top: pebbles in the wet strip, reeds in clumps, lily pads in still water, light catching the deep.
  const R=(x,y,w,h,c)=>{g.fillStyle=c;g.fillRect(x,y,w,h)};const dead=A.tint==='moonlit';
  near.forEach(([tx,ty])=>{for(let i=0;i<8;i++){const x=tx*T+Math.floor(ah(tx,ty,300+i)*16),y=ty*T+Math.floor(ah(tx,ty,320+i)*16),v=V(x,y),r=ah(tx,ty,340+i);
    if(v<0&&v>-0.12&&r<0.12){R(x,y+1,3,1,AP.out);R(x,y,3,1,AP.stoneDk);R(x,y,1,1,AP.stone)}                                  // a pebble at the waterline
    else if(cave&&v>-0.1&&v<0.05&&r<0.5){if(r<0.24){R(x-1,y+2,6,1,AP.out);R(x-1,y,6,2,'#4c4032');R(x,y,3,1,'#6a5a46');R(x-1,y+3,6,1,'#0d1a22')} // rat tunnel love pass: a flat stone half in the water, wet dark below it
      else{R(x,y+1,2,1,AP.out);R(x,y,2,1,'#5a4a38')}}                                                                       // a wet pebble
    else if(!cave&&v>-0.16&&v<0.06&&r>0.12&&r<0.34){const n=2+Math.floor(ah(x,y,9)*3);                                    // a clump of reeds
      for(let k=0;k<n;k++){const rx=x+k*2-n,h=3+Math.floor(ah(x+k,y,10)*3);R(rx,y-h+1,1,h,dead?'#5e5638':AP.reed);R(rx,y-h+1,1,1,dead?'#8a7d52':AP.reedHi)}
      if(dead&&r<0.18)R(x,y-6,1,2,'#3b2a1e')}
    else if(!cave&&!dead&&v>0.14&&v<0.32&&r>0.9){R(x,y,4,2,'#2a4228');R(x+1,y,2,1,'#3d5a32');R(x+2,y+1,1,1,'#0f1e28')}   // a lily pad with its notch
    else if(!(WATER2&&!d1On(A))&&v>0.2&&r>0.5&&r<0.75){R(x,y,3,1,AP.waterHi);if(r<0.53)R(x+1,y,1,1,AP.glint)}}});
}
/* ---------- Ground with natural edges (v0.54, owner Nov 20: give the ground the same treatment as the water) ----------
   Same idea as the water: each tile's ground counts fully at its centre and fades toward its neighbours; a little wobble
   plus a nudge per ground decides which one shows at each pixel. Natural ground (grass, dead grass, mud, marsh, needles,
   moss, blight, worn paths) meets in loose curves; built ground (roads, floors, stairs, flagstones) keeps a near-straight,
   tidy edge, because people made it. Walking still uses the tiles. Rules in docs/area-rules.md (Natural shapes). */
const BUILT_GROUND=new Set(['floor','stairs','flagstone','dirt_slope','bridge']); // v0.187 (owner): roads are worn dirt, so they get natural edges too
// One ground's colour at a pixel: the 8 x 8 colour patches are wobbled a little so they never line up in a checker grid
// (built floors keep their tidy patches).
// P: the area's patch noise from paintGround (A.patch), passed in rather than shared, so two areas can be mid-build at once.
function groundPatch(n,px,py,P){if(BUILT_GROUND.has(n)||!P)return groundCol(n,ah(px>>3,py>>3,1));
  const qx=px+Math.round((P[0](px,py)-0.5)*7),qy=py+Math.round((P[1](px,py)-0.5)*7);return groundCol(n,ah(qx>>3,qy>>3,1))}
// A ground's small detail (tuft, pebble, reed...) for the bits of ground that spill over a tile line.
function groundDetail(R,n,x,y,r){
  if(n==='grass')R(x,y,1,2,r<0.5?AP.ggTuft:AP.ggTuft2);else if(n==='dead_grass')R(x,y,1,2,AP.dgTuft);
  else if(n==='dirt_path'||n==='gate'||n==='broken_fence')R(x,y,1,1,AP.pebble);else if(n==='road')R(x,y,1,1,AP.roadHi);
  else if(n==='mud')R(x,y,3,1,AP.mudDk);else if(n==='marsh'){R(x,y-2,1,3,AP.reed);R(x,y-2,1,1,AP.reedHi)}
  else if(n==='needles')R(x,y,2,1,AP.needleHi);else if(n==='moss')R(x,y,3,2,AP.mossHi);else if(n==='blight')R(x,y,1,1,AP.ash);
  else if(n==='cave_dirt')R(x,y,1,1,AP.caveHi);else if(n==='ash')R(x,y,1,1,AP.ashHi);else if(n==='gravel')R(x,y,2,1,AP.gravHi)}
function* paintGroundGen(A,g,groundOf){ // pauses after each row of tiles (see Build in slices)
  const W=A.w*T,H=A.h*T,types=[],tid={},id=n=>tid[n]!==undefined?tid[n]:(tid[n]=types.push(n)-1);
  const tt=[];for(let y=0;y<A.h;y++){tt[y]=[];for(let x=0;x<A.w;x++)tt[y][x]=id(groundOf(x,y))}
  const WATER=id('water'),tm=(x,y)=>tt[y<0?0:y>=A.h?A.h-1:y][x<0?0:x>=A.w?A.w-1:x];
  // Each ground's colours, looked up by patch roll in 20 steps (exact for groundCol's thresholds), packed for a fast write.
  const pack=h=>(255<<24)|(parseInt(h.slice(5,7),16)<<16)|(parseInt(h.slice(3,5),16)<<8)|parseInt(h.slice(1,3),16);
  const pal=types.map(n=>{const a=new Uint32Array(20);for(let b=0;b<20;b++)a[b]=pack(groundCol(n,(b+0.5)/20));return a});
  const built=types.map(n=>BUILT_GROUND.has(n));
  // Paths and roads are thin: a small head start keeps a one-tile path joined where its tiles only touch at the corners.
  const thin=types.map(n=>n==='dirt_path'||n==='gate'||n==='broken_fence'||n==='road'||n==='bridge'?0.16:0);
  const at=new Uint8Array(W*H),img=g.createImageData(W,H),d32=new Uint32Array(img.data.buffer);
  const NX=noiseGrid(W,H,18,401),NY=noiseGrid(W,H,18,402),NT=types.map((n,c)=>noiseGrid(W+16,H+16,12,500+c));
  const PX=noiseGrid(W+16,H+16,10,403),PY=noiseGrid(W+16,H+16,10,404);A.patch=[PX,PY];
  const wsum=new Float32Array(types.length),seen=new Int32Array(4);
  const CW=(W>>3)+4,CH=(H>>3)+4,cell=new Uint8Array(CW*CH);for(let j=0;j<CH;j++)for(let i=0;i<CW;i++)cell[j*CW+i]=Math.floor(ah(i-1,j-1,1)*20); // patch rolls, one per 8 x 8 cell
  const OFF=new Int8Array(((W>>1)+1)*((H>>1)+1)*2),OW=(W>>1)+1;for(let j=0;j*2<H;j++){for(let i=0;i*2<W;i++){const k=(j*OW+i)*2;OFF[k]=Math.round((PX(i*2,j*2)-0.5)*7);OFF[k+1]=Math.round((PY(i*2,j*2)-0.5)*7)}if(j%32===31)yield} // patch wobble every 2 px
  for(let ty=0;ty<A.h;ty++){for(let tx=0;tx<A.w;tx++){const t0=tt[ty][tx];
    // Only tiles with a different ground next to them need the blend (water is left to the water pass).
    let edge=false;if(t0!==WATER)for(let j=-1;j<=1&&!edge;j++)for(let i=-1;i<=1;i++){const n=tm(tx+i,ty+j);if(n!==t0&&n!==WATER){edge=true;break}}
    const anyB=built[t0]||built[tm(tx-1,ty)]||built[tm(tx+1,ty)]||built[tm(tx,ty-1)]||built[tm(tx,ty+1)],aw=anyB?2:4;
    for(let oy=0;oy<T;oy++)for(let ox=0;ox<T;ox++){const px=tx*T+ox,py=ty*T+oy;let t=t0;
      if(edge){
        const qx=px+(NX(px,py)-0.5)*2*aw,qy=py+(NY(px,py)-0.5)*2*aw,u=(qx+0.5)/T-0.5,v=(qy+0.5)/T-0.5,i=Math.floor(u),j=Math.floor(v),fx=u-i,fy=v-j;
        let ns=0;
        for(let k=0;k<4;k++){let c=tm(i+(k&1),j+(k>>1));if(c===WATER)c=t0;const w=(k&1?fx:1-fx)*(k>>1?fy:1-fy);
          let f=-1;for(let q=0;q<ns;q++)if(seen[q]===c)f=q;if(f<0){seen[ns++]=c;wsum[c]=0}wsum[c]+=w}
        if(ns>1){let best=-9;for(let q=0;q<ns;q++){const c=seen[q],amp=built[c]||built[t0]?0.2:thin[c]||thin[t0]?0.3:0.5,sc=wsum[c]+thin[c]+(NT[c](px,py)-0.5)*amp;if(sc>best){best=sc;t=c}}}
        else t=seen[0]}
      at[py*W+px]=t;
      // The colour patch: 8 x 8 blocks, wobbled for natural ground so they don't form a checker grid.
      let cx=px,cy=py;if(!built[t]){const k=((py>>1)*OW+(px>>1))*2;cx+=OFF[k];cy+=OFF[k+1]}
      d32[py*W+px]=pal[t][cell[((cy>>3)+1)*CW+(cx>>3)+1]]}}yield}
  ground2Px(A,types,at,d32,W,H); // GRD1 draft, ?ground2 only
  needles2Px(A,types,at,d32,W,H); // GRD2 Wolfwood needles draft, ?needles2 only
  g2Road(A,types,at,d32,W,H); // ROAD1 draft, ?ground2&road2 only
  g2Cob(A,types,at,d32,W,H); // COB1 draft, ?cob2 only (Town 1)
  crypt3Px(A,types,at,d32,W,H); // CRYPT3: the crypt's broken slabs
  d1Px(A,types,at,d32,W,H); // D1PASS: Dungeon 1's stone and water
  if(boar4On(A))boar4Px(A,types,at,d32,W,H); // js/boarcave4.js
  if(tun2On(A))tun2Px(A,types,at,d32,W,H); // TUN1 draft, ?tun2=1 only: the rat tunnel's packed earth
  chap3Px(A,types,at,d32,W,H); // CHAP3 draft, ?chap3=1 only (js/chap3.js)
  yield* tun1PxGen(A,types,at,d32,W,H); // TUN1
  gyMood(A,d32,W,H); // GRD3 (live): the graveyard's darker ground with a lead-in from the crossroads
  putPx(g,img);
  if(!readsPixels())A.groundPx=img.data; // the minimap's colours when this browser can't read the canvas back (Firefox privacy)
  return {types:types,at:at}}
const EDGE_STRIP=352; // game pixels of edge ground kept for the mirror past each map edge (more than the camera ever shows: about half a screen)
let PAINT_A=null; // the area being painted, for props that change on flooded tiles (the carpet is gone under the finale's flood, Dec 6)
// Which ground a tile shows (its own if walkable or water, else what lies under the scenery). Shared by the painter and
// buildHits (HB1), so collision reads the same water edge the painter draws.
function areaGroundOf(A){
  const tile=(x,y)=>(x<0||y<0||x>=A.w||y>=A.h)?null:A.rows[y][x];
  const name=(x,y)=>{const t=tile(x,y);return t?AREA_TILES[t].name:''};
  // Which open ground sits under a piece of scenery: living grass outside, dead grass inside, water under the grate.
  const under=(x,y)=>{const n=name(x,y);if(n==='fence_grate')return 'water';if(n==='tree'||n==='bush')return 'grass';
    if(n==='iron_fence'||n==='gate'||n==='broken_fence'){return name(x,y)==='gate'?'dirt_path':'dead_grass'}
    if(A.tint==='earth')return 'cave_dirt'; // anything solid in the tunnel sits on damp earth
    if(A.instance){const nb=[[0,1],[0,-1],[1,0],[-1,0]].map(([dx,dy])=>AREA_TILES[tile(x+dx,y+dy)||'X']).find(t=>t.walk&&t.name!=='steps');return nb?nb.name:'floor'} // Dungeon 1: whatever floor is next to it
    if(n==='pillar'&&A.tint==='crypt')return 'flagstone'; // the King's pillars stand on his stone, not on dead grass (it read as dirt)
    if(n==='rock'||n==='bones'||n==='coffin')return 'floor';
    if(A.tint==='dusk')return n==='fir'?'needles':'grass'; // ED1: firs drop needles here too (the crossroads' Wolfwood edge)
    if(A.tint==='wood')return n==='dead_tree'?'blight':'needles'; // firs and boulders on needles, dead trees in the blight
    if(A.tint==='chapel')return n==='fir'||n==='boulder'||n==='tree'?'needles':n==='stone_wall'||n==='pillar'?'gravel':'ash'; // inside the wall it's trampled ash
    return 'dead_grass'};
  const groundOf=(x,y)=>{x=Math.max(0,Math.min(A.w-1,x));y=Math.max(0,Math.min(A.h-1,y));const t=AREA_TILES[tile(x,y)];return t.name==='bridge'?'water':t.name==='dirt_slope'&&A.id==='wolfwood'?'road':t.walk||t.name==='water'?t.name:under(x,y)};
  return groundOf}
// HB2 (owner, Dec 14): while an HB2 area paints, every solid rect a scenery tile or prop draws is noted against it (HB_CUR),
// so its hitbox can be read off its own drawing afterwards (hb2Refine). See-through colours (shadows) are skipped.
let HB_CUR=null;
function* paintAreaGen(A){ // pauses between rows (see Build in slices)
  const W=A.w*T,H=A.h*T,c=document.createElement('canvas');c.width=W;c.height=H;const g0=c.getContext('2d');let g=g0;
  const sorter=propSorter(A,g0,G=>{g=G}); // HB3: props you can walk behind get their own picture instead of the ground
  const R=(x,y,w,h,col)=>{g.fillStyle=col;g.fillRect(x,y,w,h);if(HB_CUR&&!LOOSE&&col[0]!=='r')HB_CUR.push(x,y,w,h)};
  const hbOn=HB2_AREAS.has(A.id);if(hbOn)A.hbRec={};
  const tile=(x,y)=>(x<0||y<0||x>=A.w||y>=A.h)?null:A.rows[y][x];
  const name=(x,y)=>{const t=tile(x,y);return t?AREA_TILES[t].name:''};
  const tags=(x,y)=>{const t=tile(x,y);return t?AREA_TILES[t].tags:[]};
  const groundOf=areaGroundOf(A); // which ground each tile shows (shared with buildHits so collision matches the water)

  // 1) Ground (v0.54): every pixel picks its ground from a smooth blend of the tiles around it, so grounds meet in natural
  // curves instead of tile squares; colour patches are wobbled so they don't line up in a checker grid. Then tufts and pebbles.
  const eg=yield* paintGroundGen(A,g,groundOf);const egAt=(x,y)=>eg.types[eg.at[Math.max(0,Math.min(A.h*T-1,y))*A.w*T+Math.max(0,Math.min(A.w*T-1,x))]];
  for(let ty=0;ty<A.h;ty++){for(let tx=0;tx<A.w;tx++){
    const gname=groundOf(tx,ty),bx=tx*T,by=ty*T;
    const R0=R;{const R=(x,y,w,h,col)=>{if(w>2||h>4||egAt(x,y)===gname)R0(x,y,w,h,col)}; // a tuft only where its own ground shows
    for(let i=0;i<6;i++){const r1=ah(tx,ty,10+i),r2=ah(tx,ty,30+i),x=bx+Math.floor(r1*15),y=by+Math.floor(r2*15);
      if(chap3Skip(A,gname)){}else if(gname==='dead_grass'){if(ground2Skip(A,x,y)){}else if(i<3){R(x,y,1,2,AP.dgTuft);if(i===0)R(x+1,y+1,1,1,AP.dgTuft)}else if(i===3&&r1<0.4)R(x,y,1,1,AP.dgDot)
        // Heart pass (v0.49): fallen leaves, a dry twig now and then, a pale pebble
        else if(i===4&&r1<0.2){R(x,y,2,1,'#4a3424');R(x+1,y-1,1,1,'#5a3e28')}else if(i===5&&r1<0.06){R(x,y,3,1,AP.trunkHi);R(x+2,y-1,1,1,AP.trunkHi)}else if(i===5&&r1<0.1)R(x,y,1,1,AP.stone)}
      else if(gname==='grass'){if(i<4&&!ground2Skip(A,x,y)){R(x,y,1,2,i%2?AP.ggTuft:AP.ggTuft2);if(i===1)R(x+1,y,1,1,AP.ggTuft)}}
      else if((gname==='dirt_path'&&!g2RoadOn(A))||gname==='gate'){if(i<3)R(x,y,1,1,AP.pebble);else if(i===3)R(x,y,2,1,'#4a3e32')}
      else if(gname==='road'&&!g2RoadOn(A)){ // (ROAD1's draft draws its own road: g2Road)
        // Packed dirt road (v0.187, owner: the old full-width rut lines read as planks laid across the road): grit and a few
        // stones, and two broken wheel ruts that run ALONG the road (dashes with gaps and a wobble, never straight across a tile).
        // A two-wide road gets one rut in each tile, so the pair sits a cart's width apart.
        if(i<3)R(x,y,1,1,AP.roadHi);else if(i===3&&r1<0.5){R(x,y,2,1,AP.rut);R(x,y-1,2,1,AP.roadHi)}
        if(i===0){const isR=(x,y)=>groundOf(x,y)==='road'||groundOf(x,y)==='bridge',L=isR(tx-1,ty),Rt=isR(tx+1,ty),U=isR(tx,ty-1),D=isR(tx,ty+1);
          const along=(L||Rt)&&!(U||D)?'h':(U||D)&&!(L||Rt)?'v':(L&&Rt)?'h':'v';
          const off=along==='h'?(U&&!D?[10]:D&&!U?[5]:[5,11]):(L&&!Rt?[10]:Rt&&!L?[5]:[5,11]);
          off.forEach((o,k)=>{for(let p=0;p<16;){const len=3+Math.floor(ah(tx*3+k,ty*5+p,90)*6),gap=1+Math.floor(ah(tx+k,ty+p,91)*4),w=Math.round((ah(tx+p,ty*7+k,92)-0.5)*1.6);
            const n=Math.min(len,16-p);if(along==='h')R(bx+p,by+o+w,n,1,AP.rut);else R(bx+o+w,by+p,1,n,AP.rut);p+=n+gap}})}}
      else if(gname==='mud'){if(i<2)R(x,y,3,1,AP.mudDk);if(i===2&&r1<0.3)R(x,y,1,1,'#3a4a50')}
      else if(gname==='marsh'){const dead=A.tint==='moonlit'; // reeds inside the graveyard are dead and tan, with a few seed heads (v0.49)
        if(i<3){R(x,y-2,1,3,dead?'#5e5638':AP.reed);R(x,y-2,1,1,dead?'#8a7d52':AP.reedHi);if(dead&&i===0&&r1<0.5)R(x,y-4,1,2,'#3b2a1e');if(WINDY)windTuft(A,dead?i===0&&r1<0.5?'r2':'r1':'r0',x,y,(a,b)=>egAt(a,b)==='marsh')}else if(i===3&&!WATER4)R(x,y,3,1,AP.water)}
      else if(gname==='water'){if(WATER2&&!d1On(A)){}else{if(i<2)R(x,y,3,1,AP.waterHi);if(i===2&&r1<0.15)R(x,y,1,1,AP.glint)}}
      else if(gname==='floor'&&(crypt3On(A)||d1On(A))||(gname==='flood'||gname==='drained')&&d1On(A)){}
      else if(gname==='steps'&&d1On(A)){if(i===0)(ty<10?d1Steps:d1StepsUp)(R,A,tx,ty,bx,by)}
      else if(gname==='floor'){if(i===0){R(bx,by+15,16,1,AP.flrLine);R(bx+((ty%2)?7:15),by,1,16,AP.flrLine)}else if(i===1&&r1<0.3)R(x,y,3,1,AP.flrLine);else if(i===2&&r1<0.2)R(x,y,1,1,AP.boneDk)}
      else if((gname==='cave_dirt'||gname==='dirt_slope')&&(tun2On(A)||boar4On(A))){}
      else if(gname==='cave_dirt'&&tun1On(A)){}
      else if(gname==='cave_dirt'){
        if(i<2)R(x,y,1,1,AP.caveHi);else if(i===2)R(x,y,2,1,AP.caveDk);
        // drips darken the dirt (mushrooms at the foot of the walls: paintEarthWalls)
        else if(i===4&&r1<0.2)R(x,y,2,2,'#251f19')}
      // BOAR1 (Dec 20): the boar cave's way out is a trodden earth ramp up to daylight, not the rat tunnel's root ladder (that
      // read as a grate there): broken, wobbly step edges (dark scuff, lit lip above), a little paler toward the outside.
      else if(gname==='dirt_slope'&&i===0&&A.tint==='burrow'){R(bx,by,16,16,'#3e3429');R(bx,by+8,16,8,'#463a2c');
        for(let k=0;k<3;k++){const y0=by+3+k*5;for(let p=0;p<16;){const n=Math.min(16-p,3+Math.floor(ah(tx*5+k,ty*3+p,93)*6)),w=ah(tx+p,ty+k,94)<0.3?1:0;
          if(ah(tx*7+p,ty+k,95)<0.78){R(bx+p,y0+w,n,1,AP.caveDk);R(bx+p,y0+w-1,n,1,AP.caveHi)}p+=n+1}}
        R(bx+2+Math.floor(ah(tx,ty,96)*9),by+12,1,2,AP.mudDk);R(bx+4+Math.floor(ah(tx,ty,96)*9),by+12,1,2,AP.mudDk)} // a split hoof print going in
      else if(gname==='dirt_slope'&&tun1On(A)){if(i===0)tun1Ramp(A,R,tx,ty,bx,by)}
      else if(gname==='dirt_slope'&&i===0){for(let k=0;k<4;k++){R(bx,by+k*4,16,3,k%2?'#3a3026':'#463a2c');R(bx,by+k*4,16,1,AP.root)}R(bx+3,by,1,16,AP.root);R(bx+11,by+2,1,14,AP.rootHi)}
      // Wolfwood floor (v0.40): rusty needles, soft moss, grey blight with ash and cracks, ferns.
      else if(gname==='needles'&&n2On(A)){}else if(gname==='moss'&&n2On(A)){if(i===3&&r1<0.3)R(x,y,1,1,'#7a8a4a')} // GRD2 draft: its own clusters (needles2Detail)
      else if(gname==='needles'){if(i<4){R(x,y,2,1,i%2?AP.needleHi:AP.needleDk)}else if(i===4&&r1<0.25)R(x,y,1,1,AP.cone)}
      else if(gname==='moss'){if(i<2)R(x,y,3,2,AP.mossHi);else if(i===2)R(x,y,2,1,AP.mossDk);else if(i===3&&r1<0.3)R(x,y,1,1,'#7a8a4a')}
      else if(gname==='blight'){if(i<2)R(x,y,1,1,AP.ash);else if(i===2&&r1<0.5){R(x,y,3,1,AP.crack);R(x+2,y+1,2,1,AP.crack)}else if(i===3&&r1<0.2)R(x,y,2,1,AP.boneDk)}
      else if(gname==='fern'){if(i<3){const fx=x,fy=y;R(fx,fy,1,4,AP.fernDk);R(fx-2,fy+1,2,1,AP.fern);R(fx+1,fy+1,2,1,AP.fern);R(fx-1,fy+2,1,1,AP.fern);R(fx+1,fy+2,1,1,AP.fern);R(fx,fy-1,1,1,AP.fernHi);if(WINDY)windTuft(A,'f',x,y,(a,b)=>egAt(a,b)==='fern')}}
      // Ruined Chapel ground (v0.62, Vesper embers): trampled ash with grey specks and charred bits (now and then a dying ember),
      // gravel paths with pebbles, broken flagstone slabs before the door (seams, cracks, the odd missing corner), herb rows.
      else if(gname==='ash'){if(i<2)R(x,y,1,1,AP.ashHi);else if(i===2)R(x,y,2,1,AP.ashDk);else if(i===3&&r1<0.25){R(x,y,3,1,'#1a1a1b');R(x+1,y-1,1,1,'#1a1a1b')}else if(i===4&&r1<0.07)R(x,y,1,1,'#a8502a')}
      else if(gname==='gravel'){if(i<3){R(x,y,2,1,AP.gravHi);R(x,y+1,2,1,AP.gravDk)}else if(i===3)R(x,y,1,1,AP.gravDk)}
      else if(gname==='flagstone'&&(crypt3On(A)||d1On(A))){}
      else if(gname==='flagstone'&&i===0&&!cobOn(A)){const sx=(ty%2)?8:0;R(bx,by,16,1,AP.flagLine);R(bx+sx,by,1,16,AP.flagLine);R(bx+1,by+1,6,1,AP.flagHi);
        if(r1<0.35){R(bx+4,by+5,1,1,AP.flagLine);R(bx+5,by+6,2,1,AP.flagLine);R(bx+7,by+7,1,2,AP.flagLine)} // a crack
        if(r2<0.18){R(bx+11,by+10,5,6,AP.ashG[1]);R(bx+11,by+10,5,1,AP.flagLine);R(bx+11,by+10,1,6,AP.flagLine);R(bx+13,by+13,1,1,AP.ashHi)}} // a corner gone, ash showing
      else if(gname==='herbs'&&i===0){for(let k=0;k<3;k++){const hx=bx+2+k*5,hy=by+7+((k+tx)%2);R(hx-1,hy+2,5,2,AP.out);R(hx,hy,3,3,AP.herb);R(hx-1,hy+1,1,2,AP.herb);R(hx+3,hy+1,1,2,AP.herb);R(hx,hy,1,1,AP.herbHi);R(hx+1,hy-1,1,1,AP.herbHi);
        if(ah(tx+k,ty,140)<0.4)R(hx+1+(k%2),hy,1,1,AP.herbFl)}R(bx,by+13,16,1,AP.dirt)}
      // Dungeon 1 (v0.63): flood water (ripples, a floating leaf of rot, the odd bone just under the surface) and stone steps.
      else if(gname==='flood'){if(i<2)R(x,y,4,1,AP.floodHi);else if(i===2)R(x+1,y+1,3,1,AP.floodDk);else if(i===3&&r1<0.12){R(x,y,3,1,AP.boneDk);R(x,y-1,1,1,AP.boneDk);R(x+2,y+1,1,1,AP.boneDk)}else if(i===4&&r1<0.25)R(x,y,1,1,AP.glint)}
      else if(gname==='drained'){if(i===0&&r1<0.45){R(x-2,y,6,2,AP.flood[1]);R(x-1,y,3,1,AP.floodHi)}else if(i===1&&r1<0.6)R(x,y,3,1,AP.silt);else if(i===2&&r1<0.06){R(x,y,1,3,AP.weed);R(x+1,y+1,1,2,AP.weed);R(x,y,1,1,AP.weedHi)}else if(i===3&&r1<0.15){R(x,y,3,1,AP.boneDk);R(x+2,y+1,1,1,AP.boneDk)}else if(i===4&&r1<0.3)R(x,y,1,1,AP.glint)}
      else if(gname==='steps'&&i===0){for(let k=0;k<4;k++){R(bx,by+k*4,16,4,k%2?'#3e3a46':'#4a4652');R(bx,by+k*4,16,1,'#6a6672');R(bx,by+k*4+3,16,1,'#26232e')}}
      else if(gname==='stairs'&&i===0){for(let k=0;k<4;k++){R(bx,by+k*4,16,3,k%2?'#1c1a24':'#24212c');R(bx,by+k*4,16,1,'#3a3545')}}
    }
    }
    // Where a neighbour's ground spills into this tile, give it that ground's own little details too.
    if(!tun1On(A))for(let i=0;i<4;i++){const x=bx+Math.floor(ah(tx,ty,60+i)*16),y=by+Math.floor(ah(tx,ty,70+i)*16),e=egAt(x,y);if(e!==gname&&!chap3Skip(A,e))groundDetail(R,e,x,y,ah(tx,ty,80+i))}
    // Tree variety (v0.50): seedlings, small ferns and fallen twigs on open ground beside trees, so a wood has something growing between the trunks.
    // Ground only: you walk over them, and the trees still draw over them.
    {const nb=m=>[[0,1],[0,-1],[1,0],[-1,0]].some(([dx,dy])=>name(tx+dx,ty+dy)===m);const here=name(tx,ty);
     if(here==='grass'&&nb('tree')&&ah(tx,ty,120)<0.3){const x=bx+2+Math.floor(ah(tx,ty,121)*11),y=by+4+Math.floor(ah(tx,ty,122)*9);
       if(ah(tx,ty,123)<0.5){R(x,y-3,1,4,AP.out);R(x,y-2,1,3,AP.trunkHi);R(x-2,y-4,2,2,AP.leafHi);R(x+1,y-5,2,2,AP.leafTop);R(x-1,y-6,2,1,AP.leafHi)} // a seedling
       else{R(x-2,y,5,1,AP.fernDk);R(x-3,y-1,2,1,AP.fern);R(x+2,y-1,2,1,AP.fern);R(x-1,y-2,1,2,AP.fernHi);R(x+1,y-2,1,2,AP.fern);R(x,y-3,1,3,AP.fernHi)}} // a little fern
     else if(here==='dead_grass'&&nb('dead_tree')&&ah(tx,ty,124)<0.18){const x=bx+3+Math.floor(ah(tx,ty,125)*8),y=by+5+Math.floor(ah(tx,ty,126)*8),fl=ah(tx,ty,127)<0.5?1:-1;
       for(let i=0;i<6;i++){R(x+i,y+Math.floor(i*fl/3),1,1,AP.out);R(x+i,y-1+Math.floor(i*fl/3),1,1,i<2?AP.trunkHi:AP.trunk)}R(x+3,y-2+(fl>0?1:-1),1,1,AP.twig)} // a fallen branch
     // Wolfwood forest floor (v0.90): beside the trees, now and then a cluster of little brown toadstools, a mossy stone,
     // a fallen fir branch or a tuft of grass in the moss. Flat ground detail: you walk over it.
     else if(A.tint==='wood'&&(here==='needles'||here==='moss'||here==='fern')){const near=nb('fir')||nb('tree'),r=ah(tx,ty,150),x=bx+3+Math.floor(ah(tx,ty,151)*9),y=by+5+Math.floor(ah(tx,ty,152)*8);
       if(near&&r<0.08){for(let k=0;k<2+(r<0.04?1:0);k++){const mx=x+k*3-(k>1?5:0),my=y+(k===1?-1:k>1?2:0);R(mx,my,1,2,'#c9c2a8');R(mx-1,my-1,3,1,AP.out);R(mx-1,my-2,3,1,'#7a4a2c');R(mx-1,my-2,1,1,'#a8703e')}} // toadstools
       else if(near&&r<0.105){R(x,y-3,4,1,AP.out);R(x-1,y-2,6,3,AP.out);R(x,y,4,1,AP.out);R(x,y-2,4,2,AP.bould);R(x,y-2,2,1,AP.bouldHi);R(x+3,y-1,1,1,AP.bouldDk);R(x+1,y-2,2,1,AP.moss)} // small mossy stone, rounded
       else if(near&&r<0.19){for(let i=0;i<7;i++){R(x+i,y,1,1,AP.out);R(x+i,y-1,1,1,i<2?AP.trunkHi:AP.trunk);if(i%2&&i>1){R(x+i,y-2,1,1,AP.firHi);R(x+i,y+1,1,1,AP.fir)}}} // fallen fir branch, needles still on
       else if(here==='moss'&&r<0.3){R(x,y,1,3,AP.ggTuft);R(x+1,y+1,1,2,AP.ggTuft2);R(x-1,y+1,1,2,AP.ggTuft2);if(WINDY)windTuft(A,'m',x,y,(a,b)=>egAt(a,b)==='moss')}}} // grass tuft
    // Heart pass (v0.49): leaves drift under the dead trees.
    if(gname==='dead_grass'&&[[0,1],[0,-1],[1,0],[-1,0],[0,0]].some(([dx,dy])=>name(tx+dx,ty+dy)==='dead_tree'))for(let i=0;i<4;i++){const x=bx+Math.floor(ah(tx,ty,100+i)*15),y=by+Math.floor(ah(tx,ty,110+i)*15);R(x,y,2,1,i%2?'#4a3424':'#5e4026')}
  }yield}
  ground2Detail(A,R); // GRD1 draft, ?ground2 only
  chap3Detail(A,R); // CHAP3 draft, ?chap3=1 only
  needles2Detail(A,R); // GRD2 Wolfwood needles draft, ?needles2 only

  // 1b) Water with natural edges (v0.52): drawn over the square tiles as one smooth shape, then the bank details.
  yield* paintWaterGen(A,g,groundOf);
  for(let ty=0;ty<A.h;ty++)for(let tx=0;tx<A.w;tx++){const gname=groundOf(tx,ty),bx=tx*T,by=ty*T;
    // The Sunken Graveyard lives up to its name: old headstones lean up out of the flooded water, each with its waterline.
    // Only in water with no living grass nearby, so none turn up in the creek outside the fence.
    if(gname==='water'&&A.tint==='moonlit'&&ah(tx,ty,95)<0.12&&A.wetV(bx+3,by+12)>0.08&&A.wetV(bx+13,by+12)>0.08&&A.wetV(bx+8,by+4)>0.08&&!(()=>{for(let dy=-3;dy<=3;dy++)for(let dx=-3;dx<=3;dx++)if(name(tx+dx,ty+dy)==='grass'||name(tx+dx,ty+dy)==='tree')return 1})()){
      const lean=ah(tx,ty,96)<0.5?-1:1,X=bx+4,Y=by+3,cross=ah(tx,ty,97)<0.3;
      if(hbOn){HB_CUR=A.hbRec['s'+tx+','+ty]=[];sorter.tile('sunk',tx,ty)} // GY1: you can wade here now, so they stand up out of the water and block at their foot
      const S=(x,y,w,h,col)=>{for(let j=0;j<h;j++)R(X+x+(y+j<3?lean:0),Y+y+j,w,1,col)};
      const SE=OLD3?'#25212f':AP.out;if(cross){S(3,0,4,9,SE);S(1,2,8,3,SE);S(4,1,2,7,AP.stoneDk);S(2,3,6,1,AP.stoneDk);S(4,1,1,7,AP.stone)}
      else{S(1,1,8,8,SE);S(2,0,6,1,SE);S(2,1,6,7,AP.stoneDk);S(2,1,2,7,AP.stone);if(ah(tx,ty,98)<0.6)S(3,1,3,1,AP.moss)}
      R(bx+2,Y+8,12,1,AP.waterHi);if(hbOn){HB_CUR=null;sorter.done()}R(bx+4,Y+9,8,1,'#0d1a22');R(bx+3,Y+10,4,1,'#1b3442')}
  }

  // 1c) Rat tunnel earth walls with natural edges (v0.74), before the edge copies so the earth carries on past the map edge.
  yield* paintEarthWallsGen(A,g,name);
  // Ground-only copies of the top and bottom edges, taken before any scenery: render mirrors these past the map edge so the
  // strip under the top bars (or the spell grid) shows ground carrying on, never black and never a doubled building (v0.55).
  // Underground (crypt, Dungeon 1), the map is cut out of solid rock, so past the edge is solid rock too: the mirror used to
  // copy the rooms by the edge (love pass C7: the landing's floor carried on below the crypt stairs). The strips are tiled
  // from the corner tile, which is always plain wall there.
  const cave=A.tint==='earth',rock=cave||A.tint==='crypt'||A.tint==='vault'; // ED1: the rat tunnel too (it showed an upside-down den)
  const fillRock=(e,w,h)=>{const t=document.createElement('canvas'),tw=cave?T*4:T,th=cave?T*16:T,ty=cave?T*10:0;t.width=tw;t.height=th;const tg=t.getContext('2d');
    // ED1b: the crypt's walls are painted later (scenery pass), so its corner tile was still bare flagstone here and a faint
    // floor carried on past the edge; paint one plain rock tile (no face, no top) instead, the same as solid rock inside
    if(cave)tg.drawImage(c,0,ty,tw,th,0,0,tw,th);else drawRock((x,y,ww,hh,col)=>{tg.fillStyle=col;tg.fillRect(x,y,ww,hh)},0,0,false,false,0.5); // the cave's own plain earth, from its west side
    const eg=e.getContext('2d');eg.fillStyle=eg.createPattern(t,'repeat');eg.fillRect(0,0,w,h)};
  {const E=Math.min(H,EDGE_STRIP),cut=y=>{const e=document.createElement('canvas');e.width=W;e.height=E;if(rock)fillRock(e,W,E);else e.getContext('2d').drawImage(c,0,y,W,E,0,0,W,E);return e};
    c.edgeTop=cut(0);c.edgeBot=cut(H-E);
    // Left and right too (v0.76, character always centred: the camera now shows past those edges as well).
    const F=Math.min(W,EDGE_STRIP),cutX=x=>{const e=document.createElement('canvas');e.width=F;e.height=H;if(rock)fillRock(e,F,H);else e.getContext('2d').drawImage(c,x,0,F,H,0,0,F,H);return e};
    c.edgeLeft=cutX(0);c.edgeRight=cutX(W-F);}
  yield* closeEdgeGen(A,c,eg); // ED1: no flipped paths past a closed wood

  // 2) Scenery and objects, row by row. Objects are drawn when we reach their bottom row so trees in front cover them.
  const objsByRow={};A.objs.forEach(o=>{const r=o.y+o.h-1;(objsByRow[r]=objsByRow[r]||[]).push(o)});
  for(let ty=0;ty<A.h;ty++){
    for(let tx=0;tx<A.w;tx++){
      const n=name(tx,ty),bx=tx*T,by=ty*T;HB_CUR=hbOn?(A.hbRec['t'+tx+','+ty]=[]):null;
      if(n==='tree'||n==='dead_tree'||n==='fir'){
        // Wolfwood bushes (v0.90): on a tree tile at the edge of the woods (open ground beside it), one in seven is a
        // bush clump in a gap of the treeline and about one in three has a small bush at its foot. Still solid either way.
        let shrub=0;
        if(A.tint==='wood'&&n!=='dead_tree'&&!A.joins.some(j=>joinTheirs(j,bx+8,by+8))&&[[0,1],[0,-1],[1,0],[-1,0]].some(([dx,dy])=>{const t=tile(tx+dx,ty+dy);return t&&AREA_TILES[t].walk})){
          const sr=ah(tx,ty,140);shrub=sr<0.14?2:sr<0.44?1:0}
        if(shrub){const sk=pickByWeight(SHRUB_MIX,ah(tx,ty,141)),sz=shrub===2?1+(ah(tx,ty,142)<0.5?1:0):(ah(tx,ty,142)<0.6?0:1),
            si=shrubImg(sk,sz,Math.floor(ah(tx,ty,143)*4),Math.floor(ah(tx,ty,144)*3)),sx=bx+Math.round((ah(tx,ty,145)-0.5)*4),e=treeAt(si,sx,by,by+15);
          // never on top of a prop (natural placement: nothing overlaps something it shouldn't); then the tree stays
          if(A.objs.some(o=>e.b[0]<o.x*T+o.w*T+2&&e.b[2]>o.x*T-2&&e.b[1]<o.y*T+o.h*T+2&&e.b[3]>o.y*T-2))shrub=0;
          else{g.fillStyle='rgba(0,0,0,0.3)';g.beginPath();g.ellipse(sx+8,by+15,5+sz*2,2,0,0,7);g.fill();e.hbTile=[tx,ty,shrub];A.trees.push(e)}}
        if(shrub===2)continue; // a gap in the treeline filled by the bush
        const im=pickTree(A,n,tx,ty); // v0.50: kinds, sizes and shades per area (tree variety)
        g.fillStyle='rgba(0,0,0,0.35)';g.beginPath();g.ellipse(bx+8+im.shx,by+14,im.sh,Math.max(2,Math.round(im.sh/3)),0,0,7);g.fill();
        A.trees.push(treeAt(im,bx,by,by+13));HB_CUR=null;yield} // a pause per tree: the first of each kind and size draws its picture (pickTree)
      else{const own=hbOn&&sorter.tile(n,tx,ty);
      if(n==='boulder')drawBoulder(R,bx,by,name(tx,ty-1)!=='boulder',ah(tx,ty,16));
      else if(n==='bush'||n==='dead_bush')drawBush(R,bx,by,n==='dead_bush',ah(tx,ty,5),A.id);
      else if(n==='grave')drawGrave(R,bx,by,ah(tx,ty,6),tx,ty);
      else if(n==='dug_grave'&&OLD3&&A.id==='chapel')d1PropPic(R,bx,by,D1SET['o3_ch_dug_'+'abc'[((tx>>1)+(ty>>1))%3]],(x,y,w,h)=>{g.fillStyle='rgba(0,0,0,0.35)';g.fillRect(x,y,w,h)});
      else if(n==='dug_grave')drawDug(R,bx,by,ah(tx,ty,7));
      else if(n==='rubble')drawRubble(R,bx,by,ah(tx,ty,8),A.id);
      // ED1b: a bone niche in a side wall draws as plain rock (drawNiche), so the rock above it counts it as rock too; else it
      // grew a brick face every other tile down the ossuary's walls, reading as stubs sticking out (audit, Dec 14)
      // ED1c: stairs cut into a wall count as that wall for the rock below them, so no lip strip shows under the last step
      else if(n==='rock'){const rk=(x,y)=>{const m=name(x,y);return m==='rock'||m==='stairs'&&y===ty-1||m==='bone_niche'&&(d1Built(A)||name(x,y+1)==='rock'||name(x,y+1)==='bone_niche')};
        drawRock(R,bx,by,!rk(tx,ty+1)&&ty+1<A.h,!rk(tx,ty-1)&&ty>0,ah(tx,ty,9));if(crypt3On(A)&&!rk(tx,ty+1)&&ty+1<A.h)crypt3Wall(R,bx,by);if(d1On(A)&&!rk(tx,ty+1)&&ty+1<A.h){d1Wall(R,bx,by);if(ty<10){const l=name(tx+1,ty)==='steps',q=name(tx-1,ty)==='steps';if((l||q)&&!rk(tx,ty+1)){if(D1STAIR==='C')d1Monk(R,bx,by,q);else cpPic(R,bx,by,'sconce')}}}}
      else if(n==='bones'&&OLD3&&tun2On(A))d1PropPic(R,bx,by,D1SET[tx<40?'o3_heap_d':'o3_heap_a'],(x,y,w,h)=>{g.fillStyle='rgba(0,0,0,0.35)';g.fillRect(x,y,w,h)}); // the tunnel's own gnawed heaps, not the crypt's black-boxed skull
      else if(n==='bones'&&CRYPT4&&crypt3On(A))d1PropPic(R,bx,by,D1SET[{11:'bones_a',17:'bones_b',32:'skulls_a',41:'bones_a'}[tx]||'bones_a'],(x,y,w,h)=>{g.fillStyle='rgba(0,0,0,0.35)';g.fillRect(x,y,w,h)}); // Dec 26: no more skulls on a black square
      else if(n==='bones'){if(D1PROPS_ON&&IN_D1(A)&&D1USE.bones)d1PropPic(R,bx,by,D1SET[D1USE.bones[(tx+ty)%2]],(x,y,w,h)=>{g.fillStyle='rgba(0,0,0,0.35)';g.fillRect(x,y,w,h)});else drawBones(R,bx,by,ah(tx,ty,11))}
      else if(n==='stairs'){const W_=m=>m==='rock'||m==='bone_niche';drawCutStairs(R,bx,by,W_(name(tx-1,ty)),W_(name(tx+1,ty)),name(tx,ty-1)==='stairs')}
      else if(n==='stone_wall'){const isW=(x,y)=>{const m=name(x,y)||joinName(A,x,y);return m==='stone_wall'||m==='gate'||A.objs.some(o=>o.kind==='town_gate'&&x>=o.x&&x<o.x+o.w&&y>=o.y+o.h-1&&y<o.y+o.h)}; /* v0.172: runs on under the gatehouse's towers */ (OLD3&&A.id==='chapel'?o3Wall:IN_D1(A)&&D1LOOK&&GATE2_TAKE?d1StoneWall:GATE2_TAKE&&GATE2_AREAS[A.id]?gate2Wall:drawStoneWall)(R,g,bx,by,isW(tx,ty-1),isW(tx,ty+1),isW(tx+1,ty),isW(tx-1,ty),tx,ty,A)}
      else if(n==='pillar'&&throneOn(A)){const r=ah(tx,ty,17);ctPic(R,bx,by,r<0.25&&ty>12?'pillar_c':'pillar_a')} // one style, fluted (owner, Dec 23: "the pillars aren't consistent ... keep it ... vertical"); none broken in the throne room itself (rows 2-12)
      else if(n==='pillar'&&IN_D1(A)&&THRONESET)ctPic(R,bx,by,ah(tx,ty,17)<0.25?'pillar_c':'pillar_a'); // the crypt's fluted pillars; broken ones where they always were
      else if(n==='pillar'&&OLD3){const r=ah(tx,ty,17),P=(x,y)=>name(x,y)==='pillar',side=P(tx,ty-2)||P(tx,ty+2),end=!(P(tx-2,ty)&&P(tx+2,ty));
        // up the sides whole ones and low stumps take turns (owner, Dec 26: "kind of stacked on each other"); corners stay whole
        o3Pic(R,bx,by,'ch_col_'+(side&&ty%4===2?(tx%2?'st_a':'st_b'):!side&&!end&&r<0.25?(r<0.12?'br_a':'br_b'):r>0.8?'ivy':'abc'[Math.floor(ah(tx,ty,18)*3)]))}
      else if(n==='pillar')drawColumn(R,g,bx,by,ah(tx,ty,17));
      else if(n==='palisade'){const isP=(x,y)=>name(x,y)==='palisade';drawPalisade(R,bx,by,isP(tx-1,ty),isP(tx+1,ty),tx,ty)}
      else if(n==='rail_fence'){const isJ=(x,y)=>{const m=name(x,y);return m==='rail_fence'||m==='rail_gate'||m==='palisade'||m==='stone_wall'},isR=(x,y)=>name(x,y)==='rail_fence';drawRailFence(R,g,bx,by,isJ(tx-1,ty),isJ(tx+1,ty),isR(tx,ty-1),isR(tx,ty+1),tx,ty)}
      else if(n==='rail_gate'){const isG=(x,y)=>name(x,y)==='rail_gate';drawRailGate(R,g,bx,by,isG(tx-1,ty),isG(tx+1,ty),tx,ty)}
      else if(n==='earth_wall'||n==='rat_hole'){} // drawn earlier as one shape (paintEarthWalls, v0.74)
      else if(n==='dirt_pile'&&tun2On(A))tun2Mound(R,bx,by,tx,ty);
      else if(n==='dirt_pile')drawDirtPile(R,bx,by,ah(tx,ty,14));
      else if(n==='bridge')drawBridge(R,bx,by,name(tx,ty-1)!=='bridge',name(tx,ty+1)!=='bridge',name(tx-1,ty)!=='bridge',name(tx+1,ty)!=='bridge');
      else if(n==='coffin'){if(name(tx,ty-1)!=='coffin'){const q=ah(tx,ty,12);if(D1PROPS_ON&&IN_D1(A))cpPic(R,bx,by,q<0.3?'tc_cracked':q<0.65?'tc_stoneA':'tc_stoneB');else drawCoffin(R,bx,by,q)}}
      else if(n==='pew')drawPew(R,g,bx,by,name(tx-1,ty)==='pew',name(tx+1,ty)==='pew',ah(tx,ty,18));
      else if(n==='bone_niche'&&d1Built(A))d1Grave(R,bx,by,name,tx,ty); // D1PASS
      else if(n==='bone_niche'){const wl=m=>m==='rock'||m==='bone_niche';drawNiche(R,bx,by,!wl(name(tx,ty+1)),ah(tx,ty,19),!wl(name(tx+1,ty))?'e':!wl(name(tx-1,ty))?'w':'',tx,ty,A.tint==='crypt')}
      else if(n==='ember_pit'&&d1Built(A))d1Pit(A,R,g,name,tx,ty); // D1PASS
      else if(n==='ember_pit'){const K=(x,y)=>name(x,y)==='ember_pit';drawEmberPit(R,bx,by,K(tx,ty-1),K(tx,ty+1),K(tx-1,ty),K(tx+1,ty),tx,ty)}
      else if(n==='iron_fence'||n==='fence_grate'){const isF=(x,y)=>{const m=name(x,y);return m==='iron_fence'||m==='fence_grate'||m==='gate'||m==='broken_fence'};
        drawFence(R,bx,by,isF(tx-1,ty),isF(tx+1,ty),isF(tx,ty-1),isF(tx,ty+1),n==='fence_grate',tx,ty);
        // A fence panel that came down in the creek lies half-sunk in the water just outside the grate (owner, Nov 20).
        if(n==='fence_grate'&&name(tx+1,ty)==='water')drawSunkPanel(R,bx+16,by)}
      else if(n==='gate'){const pillarUp=name(tx,ty-1)==='iron_fence',pillarDn=name(tx,ty+1)==='iron_fence',pL=name(tx-1,ty)==='iron_fence',pR=name(tx+1,ty)==='iron_fence';
        if(pillarUp)drawPillar(R,bx+4,by-10);if(pL)drawPillar(R,bx-3,by-6);if(pR)drawPillar(R,bx+11,by-6);
        if(pillarDn){drawPillar(R,bx+4,by+4);if(!OLD3)R(bx+3,by+14,1,1,AP.out)}
        // An open gate leaf swung back against the fence.
        if(pillarUp&&OLD3)o3Pic(R,bx,by,'gleaf');else if(pillarUp){R(bx+7,by-2,1,10,AP.ironHi);R(bx+9,by-2,1,10,AP.ironHi);R(bx+7,by-2,3,1,AP.ironTip)}}
      else if(n==='broken_fence'){const isF=(x,y)=>{const m=name(x,y);return m==='iron_fence'||m==='fence_grate'||m==='broken_fence'};
        const isI=(x,y)=>{const m=name(x,y);return m==='iron_fence'||m==='fence_grate'},isB=(x,y)=>name(x,y)==='broken_fence';
        // Panel goes on one tile of the gap: a gap one tile long always has it; in a longer gap the seed of its first tile picks.
        const hz=isI(tx-1,ty)||isI(tx+1,ty)||isB(tx-1,ty)||isB(tx+1,ty),first=hz?!isB(tx-1,ty):!isB(tx,ty-1),solo=hz?!isB(tx-1,ty)&&!isB(tx+1,ty):!isB(tx,ty-1)&&!isB(tx,ty+1);
        const g0=first?ah(tx,ty,80):(hz?ah(tx-1,ty,80):ah(tx,ty-1,80)),panel=solo||(first?g0<0.5:g0>=0.5);
        drawBrokenFence(R,bx,by,isI(tx-1,ty),isI(tx+1,ty),isI(tx,ty-1),isI(tx,ty+1),hz,panel)}
      if(own)sorter.done()}
    }
    (objsByRow[ty]||[]).forEach(o=>{
      if(o.kind==='dead_oak'){const X=o.x*T,Y=o.y*T,base=Y+o.h*T-1;g.fillStyle='rgba(0,0,0,0.35)';g.beginPath();g.ellipse(X+T+2,base,20,6,0,0,7);g.fill();
        A.trees.push(Object.assign(treeAt((t2On(A)&&tree2Img('deadoakbig',0,0,0))||treeImg('oak',0),X+T/2,Y+(o.h-1)*T,base-2),{obj:o}));return} // TREE1: the new big dead oak
      if(o.kind==='giant_tree'){const X=o.x*T,Y=o.y*T,base=Y+o.h*T-1;g.fillStyle='rgba(0,0,0,0.4)';g.beginPath();g.ellipse(X+o.w*T/2,base-2,40,9,0,0,7);g.fill();
        A.trees.push(Object.assign(treeAt((t2On(A)&&tree2Img('deadgiant',0,0,0))||treeImg('giant',0),X,Y+(o.h-1)*T,base-2),{obj:o}));return} // TREE1: the new dead giant
      if(o.kind==='town_gate'){const im=gateImg(o),X=o.x*T,Y=o.y*T; // v0.172: sorted with characters, so you walk through the arch (and the gate fades while you're behind it), never over it
        A.trees.push({tree:im,x:X-im.ox,y:Y+o.h*T-1,px:X-im.ox,py:Y-im.oy,b:[X-im.ox,Y-im.oy,X-im.ox+im.c.width-1,Y+o.h*T],a:1});return}
      if(o.kind==='chapel'){const im=chapelImg(o),X=o.x*T,Y=o.y*T;im.box=[0,0,im.c.width-1,im.c.height-1];
        // ED1b (RF2 leftover): the fade box hugs the walls as drawn (solid pixels only), not the picture's padding and
        // see-through shadow, which made the chapel fade while you walked a tile clear of its side walls.
        const cw=im.c.width,ch=im.c.height,d=im.c.getContext('2d').getImageData(0,0,cw,ch).data;let wl=cw,wr=0;
        for(let y=0;y<ch;y++)for(let x=0;x<cw;x++)if(d[(y*cw+x)*4+3]>200){if(x<wl)wl=x;if(x>wr)wr=x}
        A.trees.push({tree:im,x:X-im.ox,y:Y+o.h*T-1,px:X-im.ox,py:Y-im.oy,b:[X-im.ox+wl,Y-im.oy+20,X-im.ox+wr,Y+o.h*T],a:1});return} // sorted with characters, like a tree
      if(SORTED_OBJS.has(o.kind)){const im=objImg(A,o);if(im){A.trees.push({tree:im,x:im.px,y:o.y*T+o.h*T-1,px:im.px,py:im.py,b:[im.px,im.py,im.px+im.c.width-1,o.y*T+o.h*T],a:1,obj:o});return}}
      HB_CUR=hbOn?(A.hbRec['o'+A.objs.indexOf(o)]=[]):null;const own=hbOn&&sorter.obj(o);PAINT_A=A;drawObj(g,R,o);PAINT_A=null;if(own)sorter.done();HB_CUR=null});
  HB_CUR=null;yield}
  sorter.pack();
  // Chests are drawn each frame in render.js (drawChests), since they open and fill again.
  return c;
}

/* ---------- Trees (v0.30, variety v0.50): drawn on their own pictures and sorted with characters so you walk behind them ---------- */
// Each tree picture has an anchor: (ox,oy) is where its trunk tile's top-left corner sits inside the picture.
// A tree's sort line (sy) is the foot of its trunk: anyone standing north of it is behind the tree.
// v0.50 (owner: "it's literally the same trees surrounding us"): a wood is now several kinds of tree growing in stands,
// in three sizes, each crown a touch warmer or cooler than its neighbours. Everything is picked from the tile's position,
// so the map files don't change and a tree always looks the same.
const TREE_IMGS={};
const WINDY=typeof WIND2!=='undefined'&&WIND2; // WIND2 draft (js/wind.js): write down the tufts and bushes while painting; tools that run this file alone don't have it
const TREE_BOX={live:[92,104,38,80],dead:[92,104,38,80],oak:[96,112,40,80],giant:[150,176,43,156]}; // picture width, height, ox, oy
// Which living trees grow in each area's light, and how common each is.
const TREE_MIX={dusk:[['oak',0.5],['birch',0.25],['poplar',0.25]],moonlit:[['oak',0.55],['poplar',0.3],['birch',0.15]],wood:[['oak',0.6],['birch',0.4]]};
const TREE_MIX_DEF=[['oak',0.5],['birch',0.25],['poplar',0.25]];
// Leaf colours per kind: [dark, base, lit, top].
const LEAVES={oak:['#1a2618','#223020','#3a4d33','#56704a'],birch:['#1e2a1a','#2b3a22','#4a5e36','#6e8450'],poplar:['#152119','#1d2d21','#31473a','#4b654f']};
// Small shade shifts from tree to tree (never a rainbow): none, warmer, cooler, a yellowing crown.
const SHADE=[[0,0,0],[6,3,-2],[-3,1,2],[11,7,-4]];
function mixHex(a,b,t){const A=parseInt(a.slice(1),16),B=parseInt(b.slice(1),16);return '#'+[16,8,0].map(k=>Math.round(((A>>k)&255)*(1-t)+((B>>k)&255)*t).toString(16).padStart(2,'0')).join('')} // a blend of two colours, t=0..1
function shiftCol(hex,d){const n=parseInt(hex.slice(1),16),c=[n>>16,(n>>8)&255,n&255].map((v,i)=>Math.max(0,Math.min(255,v+d[i]+(d[i]&&v>60?Math.round(d[i]*(v-60)/120):0))));
  return '#'+c.map(v=>v.toString(16).padStart(2,'0')).join('')}
function pickByWeight(list,r){for(const [k,w] of list){if(r<w)return k;r-=w}return list[list.length-1][0]}
// OLD1 lanterns (Art 1, Dec 20, owner: "too cute and basic", then his set): three lantern posts as pictures (js/data/lantern2.js,
// tools/lantern2/draw.py); each lantern picks one with look=A|B|C on its map line (A if none); ?lamp=X shows that one everywhere.
// LINES1 (Art 1, Dec 23): the town pieces redrawn without black, as pictures; the smith in slate (A), &forge=B previews the shakes.
const LINES2=!(typeof location!=='undefined'&&/[?&]lines2=0/.test(location.search)), // live (owner, Dec 23 20:36: "everything looks great, let's put it in, slate is my pick"); ?lines2=0 shows the old code drawings
  FORGE2=(typeof location!=='undefined'&&(location.search.match(/[?&]forge=([AB])/)||[])[1])||'A';
if(LINES2&&typeof LANTERN3!=='undefined')Object.assign(LANTERN2,LANTERN3);if(LINES2&&typeof STABLE3!=='undefined')Object.assign(STABLE2,STABLE3); // same takes, black swapped for each material's own dark
function lines2Pic(R,set,key,X,Y){if(!LINES2||typeof set==='undefined'||!set[key])return false;const t=set[key].rows?set[key]:set[key][key==='forge'?FORGE2:'A'],P=set.pal;
  t.rows.forEach((r,y)=>{for(let x=0;x<r.length;x++)if(r[x]!=='.')R(X+t.ox+x,Y+t.oy+y,1,1,P[r[x]])});return true}
// GATE1 (Art 1): the crossroads gate and the town wall as pictures (tools/gate2/draw.py); other areas keep the old wall for now.
// GATE1 live (owner, Dec 23: take C, the old gate with the timber lookout); ?gate=A|B still previews the others.
const GATE2_TAKE=typeof GATE2==='undefined'?null:((typeof location!=='undefined'&&(location.search.match(/[?&]gate=([ABC])/)||[])[1])||'C'),GATE2_AREAS={crossroads:1,town1:1};
function gate2Pic(R,t,X,Y){const P=GATE2.pal;t.rows.forEach((r,y)=>{for(let x=0;x<r.length;x++)if(r[x]!=='.')R(X+t.ox+x,Y+t.oy+y,1,1,P[r[x]])})}
function o3Wall(R,g,bx,by,n,s,e,w,tx,ty){g.fillStyle='rgba(8,7,14,0.35)';if(!s||e||w)g.fillRect(w?bx:bx+3,by+15,(e?16:13)-(w?0:3),3);
  const t=O3WALL.walls[((n?1:0)|(s?2:0)|(e?4:0)|(w?8:0)).toString(16)+Math.floor(ah(tx,ty,181)*4)];t.rows.forEach((r,y)=>{for(let x=0;x<r.length;x++)if(r[x]!=='.')R(bx+t.ox+x,by+t.oy+y,1,1,O3WALL.pal[r[x]])})}
function gate2Wall(R,g,bx,by,n,s,e,w,tx,ty){g.fillStyle='rgba(8,7,14,0.35)';if(!s||e||w)g.fillRect(w?bx:bx+3,by+16,(e?16:13)-(w?0:3),3);
  gate2Pic(R,GATE2.walls[((n?1:0)|(s?2:0)|(e?4:0)|(w?8:0)).toString(16)+Math.floor(ah(tx,ty,181)*4)],bx,by)}
const STABLE2_TAKE=(typeof location!=='undefined'&&(location.search.match(/[?&]stable=([ABC])/)||[])[1])||'B'; // BLD1: take B (owner, Dec 20 17:18); ?stable=A|C still previews the others
const LAMP2_TAKE=typeof location!=='undefined'&&(location.search.match(/[?&]lamp=([ABC])/)||[])[1];
function lamp2Take(look){const T2=LANTERN2.takes;return T2[LAMP2_TAKE||look]||T2.A}
// OLD1 campfires (Art 1, Dec 20, owner: "keep them all"): four fire pits as pictures (js/data/campfire2.js, tools/campfire2/draw.py);
// each campfire picks one with look=A|C|D|E on its map line (A if none); ?fire=X shows that one everywhere (for comparing).
const CF2_TAKE=typeof location!=='undefined'&&(location.search.match(/[?&]fire=([ACDE])/)||[])[1];
function cf2Take(look){const T2=CAMPFIRE2.takes;return T2[CF2_TAKE||look]||T2.A}
// OLD1 add-on (Art 1, Dec 20, owner: "use where applicable"): fallen logs and floor candles as pictures (js/data/logcandle2.js,
// tools/logcandle2/draw.py); each picks look=A|B|C on its map line (A if none); ?log=X or ?candle=X shows one everywhere.
const lcTake=k=>typeof location!=='undefined'&&(location.search.match(new RegExp('[?&]'+k+'=([ABC])'))||[])[1];
const LOG2_TAKE=lcTake('log'),CANDLE2_TAKE=lcTake('candle');
// OLD1, the last old props (Art 1, Dec 20, owner: "everything else looks really good, we can ship"): boulders, round bushes, little stones, hand carts as pictures (js/data/oldprops.js,
// tools/oldprops/draw.py). Which one where: stoneLook, BUSH_MIX, look= on a cart's map line; ?boulder= ?bush= ?stones= ?cart= preview one everywhere.
const OP_TAKE={};['boulder','bush','stones','cart'].forEach(k=>{OP_TAKE[k]=typeof location!=='undefined'&&(location.search.match(new RegExp('[?&]'+k+'=([ABCMW])'))||[])[1]||(k==='cart'?'':'M')}); // M = the mix that's live, W = Wolfwood's bushes only
// Which bush where: W = one of Wolfwood's, the base; the rest fit the place (A leafy, B berries, C scrub, D blossom, E gorse, F dead bramble, G dying).
const RUINS=new Set(['graveyard','chapel']); // the bit of old wall only lies where there's a ruin; elsewhere field stones and slabs
const stoneLook=(area,r)=>RUINS.has(area)?(r<0.6?'B':'A'):(r<0.6?'A':'C');
const inTown=(area,tx,ty)=>area==='town1'&&tx>9&&tx<32&&ty>2&&ty<22; // inside the town wall: only small bushes, tucked against it (owner, Dec 20)
const BUSH_MIX={crossroads:[['W',0.4],['E',0.18],['D',0.16],['C',0.14],['A',0.12]],town1:[['W',0.45],['D',0.25],['B',0.18],['A',0.12]],
  chapel:[['W',0.45],['G',0.35],['C',0.2]],wolfwood:[['W',0.7],['C',0.3]]};
function opPic(R,k,X,Y,look){const r=ah(X/T,Y/T,151),t=look||(OP_TAKE[k]==='M'?(r<0.4?'A':r<0.75?'B':'C'):OP_TAKE[k]);if(!t||typeof OLDPROPS==='undefined')return false;const P=OLDPROPS.pal,O=OLDPROPS[k][t];O.rows.forEach((r,y)=>{for(let x=0;x<r.length;x++)if(r[x]!=='.')R(X+O.ox+x,Y+O.oy+y,1,1,P[r[x]])});return true}
// Crypt props love pass (Art 2, live Dec 20): new wood and stone coffins, braziers and wall torches as pictures (js/data/cryptprops.js,
// tools/cryptprops/draw.py). Only in the crypt so far; the other coffin versions stay as they were for now.
// D1PASS (owner, Dec 23: "look at the pillars and light sources ... just reuse the ones from the crypt"): fire bowls and wall torches in Dungeon 1 too.
const IN_D1=A=>!!A&&(A.id==='dungeon1'||A.id==='dungeon1_f2');
const cpKind=(A,o)=>IN_D1(A)&&(o.kind==='brazier'||o.kind==='sconce')?o.kind:IN_D1(A)&&D1PROPS_ON&&/coffin|sarcoph/.test(o.kind)?(o.kind==='open_coffin'?'open_1':tombKind(o)):!A||A.id!=='crypt'?'':TOMBS_ON&&tombKind(o)||(o.kind==='brazier'||o.kind==='sconce'?o.kind:o.kind==='coffin'&&(o.opt==='wood'||!o.opt||o.opt==='stone')?'coffin_'+(o.opt||'stone'):'');
// The rest of the crypt's dead (Art 2, live Dec 23): every coffin version, tombs, slabs and the robber from the same tool.
// Wood and stone coffins come in two looks, picked from the spot so neighbours differ.
const TOMBS_ON=true; // live (owner, Dec 23: "everything looks way better")
function tombKind(o){const k=o.kind,ab=((o.x>>1)+o.y)&1?'B':'A',v=o.opt||'';let n='';
  if(k==='coffin')n='tc_'+(v||'stone')+(!v||v==='stone'||v==='wood'||v==='wood_ajar'?ab:'');
  else if(k==='open_coffin')n='open_'+(o.x*7+o.y*3)%4;else if(k==='smashed_coffin')n='smashed';else if(k==='robber_remains')n='robber';
  else if(k==='sarcophagus')n='sarc_'+(v||'plain');else if(k==='slab')n=(o.x+o.y)>>2&1?'slab_body':'slab_bare';
  return CRYPTPROPS.props[n]?n:''}
function cpPic(R,X,Y,k){const P=CRYPTPROPS.pal,t=CRYPTPROPS.props[k],put=t=>t.rows.forEach((r,y)=>{for(let x=0;x<r.length;x++)if(r[x]!=='.')R(X+t.ox+x,Y+t.oy+y,1,1,P[r[x]])});
  if(t.loose&&t.under)loose(()=>put(t.loose));put(t);if(t.loose&&!t.under)loose(()=>put(t.loose))} // loose: pieces on the floor, they never block
// The Skeleton King's set (Art 2, live Dec 23): draws a new throne, banners, pillars and weapon racks in the crypt
// (js/data/cryptthrone.js, tools/cryptthrone/draw.py) and hides the lone rack in the throne room.
// RUG2 (Art 2 DRAFT, Dec 23): the throne room's worn runner as a pixel picture (js/data/cryptrug.js, tools/cryptrug/draw.py), only with ?rug2=a|b|c.
const RUG2_TAKE=typeof location!=='undefined'&&(location.search.match(/[?&]rug2=([abc])/)||[])[1]||'c'; // live: take c (owner, Dec 23 21:09: "C"); ?rug2=a|b to compare
const THRONESET=typeof CRYPTTHRONE!=='undefined',throneOn=A=>THRONESET&&!!A&&A.id==='crypt';
function ctPic(R,X,Y,k){const P=CRYPTTHRONE.pal,t=CRYPTTHRONE.props[k];t.rows.forEach((r,y)=>{for(let x=0;x<r.length;x++)if(r[x]!=='.')R(X+t.ox+x,Y+t.oy+y,1,1,P[r[x]])})}
// D1PASS props (Art 1 DRAFT, Dec 23): Dungeon 1's old props as pictures (js/data/d1p_*.js, tools/d1props/), live (owner, Dec 24 01:16: "yes to everything ... I love the new altar"); ?d1props=0 = the old ones.
const D1PROPS_ON=!(typeof location!=='undefined'&&/[?&]d1props=0/.test(location.search));
function o3Prop(A,o){if(!OLD3||!A)return null;const k=o.kind,q=k+(o.opt?':'+o.opt:o.cornerR?':r':''),a=A.id+'/',L=O3USE[a+q]||O3USE[a+k]||O3USE[q]||O3USE[k];return L?D1SET[L[(o.x*7+o.y*3)%L.length]]||null:null}
function d1Prop(A,o){const o3=o3Prop(A,o);if(o3)return o3;if(!D1PROPS_ON||!(IN_D1(A)||D1ALL.has(o.kind)))return null;const L=D1USE[o.kind+':'+(o.opt||(o.cornerR?'r':''))]||D1USE[o.kind];return L?D1SET[L[(o.x*7+o.y*3)%L.length]]||null:null}
// Has the finale's flood reached this carpet? Then it isn't drawn at all (owner, Dec 6; same tiles as the old carpet's check in drawCryptProp).
function carpetSunk(A,o){if(A)for(let y=o.y;y<o.y+o.h;y++)for(let x=o.x;x<o.x+o.w;x++){const c=A.rows[y]&&A.rows[y][x];if(c&&AREA_TILES[c].tags.indexOf('flood')>=0)return true}return false}
function d1PropPic(R,X,Y,t,shadow){(t.sh||[]).forEach(s=>shadow(X+s[0],Y+s[1],s[2],s[3]));if(t.floor)loose(()=>t.floor.forEach(f=>{for(let i=0;i<f[2].length;i++)if(f[2][i]!=='.')R(X+f[0]+i,Y+f[1],1,1,t.pal[f[2][i]])})); // floor: bits lying about, [x, y, letters]; never solid
  const put=()=>t.rows.forEach((r,y)=>{for(let x=0;x<r.length;x++)if(r[x]!=='.')R(X+t.ox+x,Y+t.oy+y,1,1,t.pal[r[x]])});
  if(!t.hit){put();return}loose(put);if(HB_CUR)t.hit.forEach(h=>HB_CUR.push(X+h[0],Y+h[1],h[2],h[3]))} // hit: the solid shape is given, not read off the picture (cover in the Bellringer's fight)
// Built into the place (js/data/d1p_walls.js): a grave slab let into the catacomb's own new wall (only a wall facing the room shows
// one; the rock above it counts it as rock, so the wall's top runs straight), and the ember pit, one picture over its twelve tiles.
const d1Built=A=>D1PROPS_ON&&IN_D1(A)&&!!D1SET.emberpit;
function d1Grave(R,bx,by,name,tx,ty){const wl=m=>m==='rock'||m==='bone_niche',face=!wl(name(tx,ty+1));drawRock(R,bx,by,false,false,0.5);
  if(face){d1Wall(R,bx,by);d1PropPic(R,bx,by,D1SET[D1USE.bone_niche[(tx>>1)&3]])}} // >>1: the catacomb's four each get their own
// Each tile draws its own slice, so what blocks you is still worked out tile by tile; the stones across the inner corners go with the tile beside them.
function d1Pit(A,R,g,name,tx,ty){const K=(x,y)=>name(x,y)==='ember_pit',t=D1SET.emberpit;let P=A._pit;
  if(!P){let x=tx;while(K(x-1,ty+1))x--;P=A._pit={x:x*T,y:ty*T,tx:tx,ty:ty}}
  if(tx===P.tx&&ty===P.ty){g.fillStyle='rgba(8,6,10,0.3)';t.sh.forEach(s=>g.fillRect(P.x+s[0],P.y+s[1],s[2],s[3]))} // soot on the floor
  const x0=tx*T-P.x,y0=ty*T-P.y,a=K(tx-1,ty)?x0:x0-T,b=K(tx+1,ty)?x0+T:x0+T*2;
  for(let y=y0;y<y0+T;y++)for(let x=Math.max(0,a);x<Math.min(b,t.rows[y].length);x++){const c=t.rows[y][x];if(c!=='.')R(P.x+x,P.y+y,1,1,t.pal[c])}}
let D1FIRE=null; // its six pictures of glowing cracks, each patch on its own beat (drawn on the ground, under everyone)
function d1PitGlow(A){const P=A._pit;if(!P||P.x>camX+VW||P.y>camY+VH||P.x+64<camX||P.y+64<camY)return;const t=D1SET.emberpit;
  if(!D1FIRE)D1FIRE=t.fire.map(f=>{const c=document.createElement('canvas');c.width=c.height=64;const q=c.getContext('2d');f.forEach(e=>{q.fillStyle=t.ramp[e[2]];q.fillRect(e[0],e[1],1,1)});return c});
  lx.drawImage(D1FIRE[Math.floor(time*3)%D1FIRE.length],P.x,P.y)}
function d1Embers(A){d1PitGlow(A);A.objs.forEach(o=>{const t=d1Prop(A,o);if(t&&t.ember)t.ember[[0,1,2,1,3,2][Math.floor(time*3.5)%6]].forEach(e=>{lx.fillStyle=e[2];lx.fillRect(o.x*T+e[0],o.y*T+e[1],1,1)})})} // the casting pit's coals breathe
function log2Take(look){const L=LOGCANDLE2.logs;return L[LOG2_TAKE||look]||L.A}
function candle2Take(look){const L=LOGCANDLE2.candles;return L[CANDLE2_TAKE||look]||L.A}
function lcPic(R,X,Y,t){const P=LOGCANDLE2.pal;t.rows.forEach((r,y)=>{for(let x=0;x<r.length;x++)if(r[x]!=='.')R(X+t.ox+x,Y+t.oy+y,1,1,P[r[x]])})}
// TREE1 (Art 2 DRAFT, Dec 19): the new trees, drawn as pixel pictures in tools/trees2/ (js/data/trees2.js): taller, in a range
// of sizes, crowns of lit clumps. Live in the crossroads (his OK, Dec 19); other areas join TREES2_AREAS one at a time.
const TREES2_ON=typeof TREES2!=='undefined'&&!(typeof location!=='undefined'&&/[?&]trees2=0/.test(location.search)); // live (owner, Dec 19 22:26: "these look fantastic"); ?trees2=0 shows the old trees
const TREES2_AREAS={crossroads:1,wolfwood:1,graveyard:1,chapel:1,town1:1}; // Wolfwood and the graveyard live (owner, Dec 19 23:12: "ship it")
// Drafts (Dec 19 22:33, owner: Wolfwood next, leaning into pines; the graveyard's old dead oaks): only with ?trees2d.
const TREES2_DRAFT=typeof location!=='undefined'&&/[?&]trees2d\b(?!=0)/.test(location.search),TREES2_DRAFTS={wolfwood:1,graveyard:1};
const t2On=A=>TREES2_ON; // every area (owner, Dec 19 23:37: "make sure all the trees get changed"); TREES2_AREAS kept as the record
// Wolfwood with the new trees: a pine wood first (owner: "lean more towards the pine trees ... that woodsy feel"):
// Scots pines and firs in stands, spruces darker between, more old giants, the leafy trees only at the far south edge.
const WOOD2_MIX=[['pine',0.42],['fir',0.34],['spruce',0.24]];
let T2_NOW=false; // set by pickTree for the area being built, read by treeImg
// LINES1 trees (Art 1; owner Dec 23: "draft A is kind of the move"): the black line round every tree becomes its own darkest colour.
// A: the line turns to the tree's own dark green or brown. B: no line at all (the outer row of pixels goes, the rest as A).
const TREELINE=(()=>{const m=typeof location!=='undefined'&&location.search.match(/[?&]treeline=([AB0])/);return m?(m[1]==='0'?null:m[1]):'A'})(); // live A on every tree (owner, Dec 23); ?treeline=0 shows the old black line
function treeLinePic(D,pal){
  const G=D.rows.map(r=>{let o='';r.replace(/(\d*)(.)/g,(m,n,ch)=>{o+=ch.repeat(n?+n:1);return ''});return o.padEnd(D.w,'.')}),at=(x,y)=>(G[y]||'')[x]||'.';
  const mix=(a,b)=>'#'+[1,3,5].map(i=>Math.round((parseInt(a.substr(i,2),16)+parseInt(b.substr(i,2),16))/2).toString(16).padStart(2,'0')).join('');
  const leaf=mix(pal.b,pal.c),bark=pal.i,c=document.createElement('canvas');c.width=D.w;c.height=D.h;const g=c.getContext('2d'),N=[[1,0],[-1,0],[0,1],[0,-1],[1,1],[-1,-1],[1,-1],[-1,1]];
  for(let y=0;y<D.h;y++)for(let x=0;x<D.w;x++){const ch=at(x,y);if(ch==='.')continue;let col=pal[ch];
    if(ch==='o'){let L=0,K=0,out=0;N.forEach(([a,b],i)=>{const q=at(x+a,y+b);if('abcdefg'.indexOf(q)>=0)L++;else if('hijklpqrs'.indexOf(q)>=0)K++;if(i<4&&q==='.')out=1});
      if(out&&TREELINE==='B')continue;col=K>L?bark:leaf}
    g.fillStyle=col;g.fillRect(x,y,1,1)}
  return c}
function tree2Img(kind,size,shade,v){
  const key=kind+'|'+size+'|'+v,D=TREES2.pics[key];if(!D)return null;
  const ck='t2|'+key+'|'+shade;if(TREE_IMGS[ck])return TREE_IMGS[ck];
  const pal={},P=TREES2.pal[kind];for(const k in P)pal[k]='abcdefg'.indexOf(k)>=0?shiftCol(P[k],SHADE[shade]):P[k]; // the shade shifts touch only the leaves
  if(TREELINE)return TREE_IMGS[ck]={c:treeLinePic(D,pal),ox:D.ox,oy:D.oy,box:[0,0,D.w-1,D.h-1],sh:D.sh,shx:0,t2:key,t2s:shade}; // t2: which picture (js/wind.js)
  const c=document.createElement('canvas');c.width=D.w;c.height=D.h;const g=c.getContext('2d');
  D.rows.forEach((r,y)=>{let x=0;r.replace(/(\d*)(.)/g,(m,n,ch)=>{const k=n?+n:1;if(ch!=='.'){g.fillStyle=pal[ch];g.fillRect(x,y,k,1)}x+=k;return ''})});
  return TREE_IMGS[ck]={c:c,ox:D.ox,oy:D.oy,box:[0,0,D.w-1,D.h-1],sh:D.sh,shx:0}}
function pickTree(A,n,tx,ty){
  T2_NOW=t2On(A);
  // Stands: neighbouring trees mostly share a kind (cells about 5 tiles across, edges wobbled), with one tree in four mixed in.
  const cx=Math.floor((tx+ah(ty,0,71)*3)/5),cy=Math.floor((ty+ah(tx,0,72)*3)/5),stand=ah(tx,ty,73)<0.75?ah(cx,cy,70):ah(tx,ty,74);
  const sz=ah(tx,ty,31),size=sz<0.14?0:sz>0.88?2:1,hr=ah(tx,ty,32),shade=hr<0.58?0:hr<0.77?1:hr<0.9?2:3,v=Math.floor(ah(tx,ty,33)*4);
  const toWood=A.id==='crossroads'&&ty<10; // ED1: the crossroads' north edge grows Wolfwood's own trees, so the wood is the same on both sides
  const t2cap=sz=>{if(!T2_NOW||A.tint!=='wood')return sz;for(let k=1;k<=2;k++){const r=A.rows[ty-k];if(r&&AREA_TILES[r[tx]]&&AREA_TILES[r[tx]].walk&&/path|road|bridge/.test(AREA_TILES[r[tx]].name))return Math.min(sz,k===1?0:1)}return sz};
  if(n==='tree'&&A.tint==='wood'&&T2_NOW){ // TREE1 Wolfwood: most leafy spots grow pines and firs too, thinning to leafy only at the far south edge
    const south=Math.max(0,(ty-34)/12);if(ah(tx,ty,78)>0.3+Math.min(1,south)*0.55){const ws=ah(tx,ty,77);return treeImg('fir',pickByWeight(WOOD2_MIX,stand),t2cap(ws<0.15?0:ws>0.68?2:1),shade,v)}}
  if(n==='tree')return treeImg('live',pickByWeight(TREE_MIX[toWood&&ty<4?'wood':A.tint]||TREE_MIX_DEF,stand),size,shade,v);
  if(n==='fir'){
    // Wolfwood forest pass (v0.90, owner: "the trees are all the same"; the Sunken Graveyard's mix is the model):
    // firs, narrow spruces and tall pines grow in stands, now and then a dead fir, and toward the lighter south end
    // more and more leafy oaks and birches mix in. Other areas keep the plain fir until the owner says otherwise.
    if(A.tint==='wood'&&T2_NOW){
      const south=(ty-34)/12;if(south>0&&ah(tx,ty,75)<Math.min(1,south)*0.3)return treeImg('live',pickByWeight(TREE_MIX.wood,stand),size,shade,v);
      if(ah(tx,ty,76)<0.05)return treeImg('fir','deadfir',size,0,v);
      const ws=ah(tx,ty,77),wsize=ws<0.15?0:ws>0.68?2:1; // more old giants: a tall wood
      return treeImg('fir',pickByWeight(WOOD2_MIX,stand),t2cap(wsize),shade,v)}
    if(A.tint==='wood'){
      const south=(ty-28)/18;if(south>0&&ah(tx,ty,75)<Math.min(1,south)*0.45)return treeImg('live',pickByWeight(TREE_MIX.wood,stand),size,shade,v);
      if(ah(tx,ty,76)<0.04)return treeImg('fir','deadfir',size,0,v);
      const ws=ah(tx,ty,77),wsize=ws<0.2?0:ws>0.86?2:1; // a few more young trees and old giants than elsewhere
      return treeImg('fir',pickByWeight(CONIFER_MIX,stand),wsize,shade,v)}
    return treeImg('fir',toWood?pickByWeight(CONIFER_MIX,stand):'fir',size,shade,v)}
  // Dead: mostly crooked, some leaning or forked, a few snapped-off snags and stumps.
  const d=ah(tx,ty,34);
  if(T2_NOW&&typeof TREES2!=='undefined'&&TREES2.pics['deadoak|1|0']){const k=d<0.78?(A.tint==='wood'?'deadfir':'deadoak'):d<0.92?'deadsnag':'deadstump',im=tree2Img(k,size,0,k==='deadoak'?Math.floor(ah(tx,ty,35)*8):v);if(im)return im} // TREE1: the old dead oaks
  return treeImg('dead',d<0.38?'crooked':d<0.6?'lean':d<0.78?'forked':d<0.92?'snag':'stump',size,0,v);
}
// Grow a picture's drawn box [x0,y0,x1,y1] by a filled rect, clipped to the w x h canvas (whole pixels it touches).
function boxGrow(b,x,y,w,h,W,H){if(w<=0||h<=0)return;const a=Math.max(0,Math.floor(x)),c=Math.min(W-1,Math.ceil(x+w)-1),d=Math.max(0,Math.floor(y)),e=Math.min(H-1,Math.ceil(y+h)-1);
  if(a>c||d>e)return;if(a<b[0])b[0]=a;if(d<b[1])b[1]=d;if(c>b[2])b[2]=c;if(e>b[3])b[3]=e}
function treeImg(kind,sp,size,shade,v){
  sp=sp||'';size=size===undefined?1:size;shade=shade||0;v=v||0;
  if(T2_NOW&&(kind==='live'||kind==='fir')){const im=tree2Img(sp||'fir',size,shade,v);if(im)return im} // TREE1 draft
  const key=[kind,sp,size,shade,v].join('|');if(TREE_IMGS[key])return TREE_IMGS[key];
  const [w,h,ox,oy]=TREE_BOX[kind==='fir'?'live':kind],c=document.createElement('canvas');c.width=w;c.height=h;const g=c.getContext('2d');
  const bb=[w,h,-1,-1],R=(x,y,ww,hh,col)=>{g.fillStyle=col;g.fillRect(x,y,ww,hh);boxGrow(bb,x,y,ww,hh,w,h)},r=(v+0.5)/4;
  let sh=10,shx=1;
  if(kind==='live'){const L=LEAVES[sp].map(col=>shiftCol(col,SHADE[shade]));sh=drawLiving(R,ox,oy,sp,size,L,v)}
  else if(kind==='fir'){const sc=[0.55,0.95,1.22][size]+r*0.08,C=CONIFER_COL[sp]||CONIFER_COL.fir,
    P={firDk:shiftCol(C[0],SHADE[shade]),fir:shiftCol(C[1],SHADE[shade]),firHi:shiftCol(C[2],SHADE[shade]),firTop:shiftCol(C[3],SHADE[shade])};
    if(sp==='spruce')drawSpruce(R,ox,oy,r,v,sc,P);else if(sp==='pine')drawPine(R,ox,oy,r,v,sc,P);else if(sp==='deadfir')drawDeadFir(R,ox,oy,r,v,sc);else drawFir(R,ox,oy,r,v,sc,P);
    sh=Math.round((sp==='spruce'||sp==='deadfir'?4:5)+4*sc);shx=0}
  else if(kind==='dead')sh=drawDeadTree(R,ox,oy,r,sp,size,v);
  else if(kind==='giant')drawGiant(R,ox,oy);else drawDeadOak(R,ox,oy);
  // Find the drawn part (for the "are you behind it?" check).
  let [x0,y0,x1,y1]=bb; // the box of what was drawn, kept while drawing (Firefox can block reading it back)
  if(readsPixels()){const d=g.getImageData(0,0,w,h).data;x0=w;x1=0;y0=h;y1=0;
    for(let y=0;y<h;y++)for(let x=0;x<w;x++)if(d[(y*w+x)*4+3]){if(x<x0)x0=x;if(x>x1)x1=x;if(y<y0)y0=y;if(y>y1)y1=y}}
  return TREE_IMGS[key]={c:c,ox:ox,oy:oy,box:[x0,y0,x1,y1],sh:sh,shx:shx};
}
// Roofs you pass behind (Zone 1 finish line, owner Dec 13: "you can walk onto many roofs, which doesn't feel natural").
// Buildings and tall props used to be painted into the ground, so their roofs and tops lay over open tiles behind them
// and you walked across them. Now they get their own picture, sorted with characters like the chapel and the town gate:
// stand north of the front wall and you're behind the building, and it fades so you can still see yourself.
// Floor things (carpets, the ash circle) stay painted into the ground.
const SORTED_OBJS=new Set(['bank','townhouse','forge','wizard_tower','stable','well','bell_tower','mausoleum','crypt_mouth','shack',
  'boar_cave_mouth','hill_face','shrine','statue','throne','altar','candlestand']);
// Draw one object on its own picture (same drawObj as the ground, same seeded detail), cropped to what it draws.
function objImg(A,o){const X=o.x*T+(o.ox||0),Y=o.y*T,P=96,W=o.w*T+P*2,H=o.h*T+P*2,c=document.createElement('canvas');c.width=W;c.height=H;
  const g=c.getContext('2d');g.translate(P-X,P-Y);const R=(x,y,w,h,col)=>{g.fillStyle=col;g.fillRect(x,y,w,h)};
  PAINT_A=A;drawObj(g,R,o);PAINT_A=null;g.setTransform(1,0,0,1,0,0);
  const d=g.getImageData(0,0,W,H).data;let x0=W,y0=H,x1=-1,y1=-1;
  for(let y=0;y<H;y++)for(let x=0;x<W;x++)if(d[(y*W+x)*4+3]){if(x<x0)x0=x;if(x>x1)x1=x;if(y<y0)y0=y;if(y>y1)y1=y}
  if(x1<0)return null;const k=document.createElement('canvas');k.width=x1-x0+1;k.height=y1-y0+1;k.getContext('2d').drawImage(c,-x0,-y0);
  return{c:k,px:X-P+x0,py:Y-P+y0,box:[0,0,k.width-1,k.height-1]}}
function treeAt(im,bx,by,sy){const x=bx-im.ox,y=by-im.oy;return{tree:im,x:x,y:sy,px:x,py:y,b:[x+im.box[0],y+im.box[1],x+im.box[2],y+im.box[3]],a:1}}
// A leafy crown from overlapping round clumps. Each pixel takes the front-most clump over it and is lit from the upper left,
// both across the whole crown and on each clump, so the crown reads as bunches of leaves rather than one ball.
function crown(cells,blobs,L,v,gx,gy,gr){
  const put=(x,y,c)=>cells.set(x+','+y,c);
  let x0=1e9,x1=-1e9,y0=1e9,y1=-1e9;blobs.forEach(b=>{x0=Math.min(x0,b[0]-b[2]-1);x1=Math.max(x1,b[0]+b[2]+1);y0=Math.min(y0,b[1]-b[3]-1);y1=Math.max(y1,b[1]+b[3]+1)});
  for(let y=Math.floor(y0);y<=y1;y++)for(let x=Math.floor(x0);x<=x1;x++){
    let hit=-1;for(let i=blobs.length-1;i>=0;i--){const b=blobs[i],dx=(x-b[0])/b[2],dy=(y-b[1])/b[3],wob=Math.sin(Math.atan2(dy,dx)*5+i*2.1+v)*0.09;if(dx*dx+dy*dy<=(1+wob)*(1+wob)){hit=i;break}}
    if(hit<0)continue;const b=blobs[hit];
    const own=(-(x-b[0])/b[2]-(y-b[1])/b[3])*0.55,all=(-(x-gx)-(y-gy))/gr*0.6,lit=own+all+(ah(x+v*97,y+hit*13,2)-0.5)*0.55;
    put(x,y,lit>0.95?L[3]:lit>0.3?L[2]:lit<-0.6?L[0]:L[1])}
}
function drawLiving(R,bx,by,sp,size,L,v){
  // One living tree. Returns how wide its ground shadow should be.
  const cells=new Map(),put=(x,y,c)=>cells.set(x+','+y,c),cx=bx+8,base=by+14,j=(i)=>ah(v,i,60+size); // j = this tree's own small differences
  const trunk=(x,yTop,w,col,hi,lean)=>{for(let y=yTop;y<=base;y++){const sx=Math.round(x+(lean||0)*(base-y));for(let k=0;k<w;k++)put(sx+k,y,k===0?hi:col)}};
  if(sp==='oak'){
    // Round oak: a broad, lumpy crown wider than it is tall, on a thick trunk with roots. Old oaks are big and gnarled; young ones a slim stem.
    const rad=[7,14,19][size]+Math.floor(j(1)*3),tw=[2,4,6][size],cy=base-rad-[6,11,13][size];
    trunk(cx-(tw>>1),cy,tw,AP.trunk,AP.trunkHi);
    if(size>0){put(cx-(tw>>1)-1,base,AP.trunk);put(cx+(tw>>1)+(tw&1),base,AP.trunk);if(size===2){put(cx-(tw>>1)-2,base,AP.trunk);put(cx+(tw>>1)+1,base,AP.trunk);put(cx-(tw>>1)-1,base-1,AP.trunk)}}
    const n=size===0?2:size===1?5:7,blobs=[];
    for(let i=0;i<n;i++){const a=i/n*6.28+j(2)*6,dd=rad*(0.38+j(10+i)*0.2);blobs.push([cx+Math.cos(a)*dd*1.15,cy+Math.sin(a)*dd*0.75,rad*(0.52+j(20+i)*0.14),rad*(0.48+j(30+i)*0.12)])}
    blobs.sort((p,q)=>p[1]-q[1]);blobs.unshift([cx,cy,rad*0.8,rad*0.7]);crown(cells,blobs,L,v,cx-2,cy-2,rad);
    outlined(R,cells);return [5,11,15][size]}
  if(sp==='birch'){
    // Birch: slim white trunks with black marks (often two stems leaning apart), and a light, open crown of small clumps you can see through.
    const tall=[20,32,40][size]+Math.floor(j(1)*5),stems=size>0&&j(3)<0.55?2:1,tw=size===2?3:2;
    const tops=[];
    for(let s=0;s<stems;s++){const lean=stems===2?(s?0.12:-0.1):(j(4)-0.5)*0.12,x=cx-1+(stems===2?(s?1:-1):0),yTop=base-tall+(s?4:0);
      for(let y=yTop;y<=base;y++){const sx=Math.round(x+lean*(base-y));for(let k=0;k<tw;k++){const mark=ah(sx,y,61+s)<0.16&&k<tw;put(sx+k,y,mark?'#2a2620':k===0?'#e4dfd2':'#bdb7a8')}}
      tops.push([Math.round(x+lean*tall),yTop])}
    const blobs=[];tops.forEach(([tx,ty],s)=>{const m=size===0?3:size===1?6:7;for(let i=0;i<m;i++)blobs.push([tx+1+(j(40+i+s*9)-0.5)*[7,13,17][size],ty+3+(j(50+i+s*9)-0.25)*[8,14,17][size],[3.5,5.5,6.5][size]+j(70+i)*1.5,[3,4.8,5.8][size]+j(80+i)*1.2])});
    blobs.sort((p,q)=>p[1]-q[1]);
    // thin dark twigs reaching into the gaps first, so the leaves sit on them
    tops.forEach(([tx,ty])=>{for(let i=0;i<3;i++){const ex=tx+Math.round((j(90+i)-0.5)*16),ey=ty+Math.round(j(95+i)*6)-3;const st=Math.max(Math.abs(ex-tx),Math.abs(ey-ty-6))||1;for(let k=0;k<=st;k++)put(Math.round(tx+(ex-tx)*k/st),Math.round(ty+6+(ey-ty-6)*k/st),'#3b3128')}});
    crown(cells,blobs,L,v,cx-2,base-tall,[8,12,15][size]);outlined(R,cells);return [4,8,11][size]}
  // Poplar: a tall, narrow column of leaves on a short trunk; the one that breaks up a row of round crowns.
  const H=[22,38,50][size]+Math.floor(j(1)*6),hw=[4,6.5,8][size],top=base-H-[4,6,7][size];
  trunk(cx-1,base-[7,9,10][size],size===2?3:2,AP.trunk,AP.trunkHi);
  const blobs=[],m=size===0?3:size===1?5:6;
  for(let i=0;i<m;i++){const f=i/(m-1);blobs.push([cx+(j(20+i)-0.5)*3,top+H*(0.15+f*0.62),hw*(0.62+0.38*Math.sin(f*2.6+0.4)),H*0.2])}
  crown(cells,blobs,L,v,cx-2,top+H*0.35,hw*2);outlined(R,cells);return [4,7,9][size];
}
// Line of pixels between two points, w wide (used by the bare trees).
function treeLine(R,x0,y0,x1,y1,w,col){const n=Math.max(Math.abs(x1-x0),Math.abs(y1-y0))||1;for(let i=0;i<=n;i++)R(Math.round(x0+(x1-x0)*i/n)-Math.floor(w/2),Math.round(y0+(y1-y0)*i/n),w,1,col)}
function drawDeadTree(R,bx,by,r,sp,size,v){
  // Dead trees. Returns the ground shadow width.
  //  crooked: the bare crooked tree from v0.30. lean: the same, tipped over to one side. forked: splits low into two big limbs.
  //  snag: snapped off part way up, a jagged pale break at the top. stump: cut or rotted down to the roots.
  sp=sp||'crooked';size=size===undefined?1:size;
  const base=by+14,cx=bx+7+Math.floor(r*3);
  if(sp==='snag'||sp==='stump'){
    const cells=new Map(),put=(x,y,c)=>cells.set(x+','+y,c),hgt=sp==='stump'?5+size:16+size*7+Math.floor(r*5),hw=sp==='stump'?4+(size>1?1:0):2+(size>0?1:0);
    for(let y=0;y<=hgt;y++){const flare=y<3?3-y:0;for(let x=-hw-flare;x<=hw+flare;x++)put(cx+x,base-y,x<=-hw+0?AP.trunkHi:ah(x,y+v*7,63)<0.1?'#2e2620':AP.trunk)}
    // the top: a pale break (jagged on a snag, flat with a ring on a stump)
    const ty=base-hgt;
    if(sp==='stump'){for(let x=-hw;x<=hw;x++){const e=Math.abs(x)===hw;put(cx+x,ty-2,e?AP.trunk:'#9a8a6c');put(cx+x,ty-1,e?AP.trunk:Math.abs(x)===hw-2?'#6e604a':'#a8987a');put(cx+x,ty,e?AP.trunkHi:'#8a7a60')}put(cx,ty-1,'#6e604a')} // flat pale top with a ring
    else{for(let x=-hw;x<=hw;x++){const up=Math.round(ah(x,v,64)*4+(x===-hw+1?3:0));for(let k=0;k<=up;k++)put(cx+x,ty-k,k>=up-1&&Math.abs(x)<hw?'#a8987a':AP.trunk)}
      // one broken stub of a branch, and on a big snag a shelf fungus
      const sd=v%2?1:-1;for(let k=1;k<=3+size;k++)put(cx+sd*(hw+k),ty+5+Math.floor(r*4)-Math.floor(k/2),AP.trunk);
      if(size>0){const fy=base-Math.round(hgt*0.45);for(let k=0;k<3;k++)put(cx-sd*(hw+1+k),fy,k?'#8f8a76':'#c9c2a8')}}
    outlined(R,cells);return sp==='stump'?5:6}
  // the bare-branch shapes, scaled by size, tipped by lean
  const k=[1.15,1.6,1.9][size],lean=sp==='lean'?(v%2?1:-1)*(0.28+r*0.12):(r-0.5)*0.08;
  const P=(dx,dy)=>[Math.round(cx+(dx-lean*dy)*k),Math.round(base+dy*k)];
  const tdx=Math.round((r-0.5)*4),top=-28-Math.floor(r*6);
  const seg=sp==='forked'?
    [[0,0,0,-9,4],[0,-9,-7,top+4,3],[0,-9,7,top+2,3],[-7,top+4,-12,top-2,2],[-5,top+10,-11,top+9,1],[7,top+2,11,top-4,2],[6,top+8,12,top+10,1],[-7,top+4,-4,top-3,1],[7,top+2,4,top-5,1],[-1,0,-4,1,2],[1,0,4,1,2]]:
    [[0,0,tdx,top+10,4],[tdx,top+10,tdx-7-Math.floor(r*3),top+2,3],[tdx,top+12,tdx+7+Math.floor(r*2),top+3,3],[tdx,top+10,tdx+1,top-2,3],
     [tdx-4,top+6,tdx-9,top+7,1],[tdx+4,top+7,tdx+10,top+9,1],[tdx+1,top+2,tdx-3,top-4,1],[0,-10,5,-15,2],[-1,0,-4,1,2],[1,0,4,1,2]];
  const wd=w=>Math.max(1,Math.round(w*(size===0?0.7:size===2?1.2:1)));
  const Ln=(s,extra,col)=>{const a=P(s[0],s[1]),b=P(s[2],s[3]);treeLine(R,a[0],a[1],b[0],b[1],wd(s[4])+extra,col)};
  seg.forEach(s=>Ln(s,2,AP.out));seg.forEach(s=>Ln(s,0,AP.trunk));
  const a=P(-1,-1),b=sp==='forked'?P(-1,-9):P(tdx-1,top+11);treeLine(R,a[0],a[1],b[0],b[1],1,AP.trunkHi);
  seg.filter(s=>s[4]===1).forEach(s=>{const e=P(s[2],s[3]);R(e[0],e[1],1,1,AP.twig)});
  return [6,8,10][size];
}
function drawDeadOak(R,bx,by){
  // A huge dead oak (1.5x the old one): the graveyard's second landmark, big enough to see over the graves. (bx,by) = its 2x2 footprint's bottom-left tile.
  const k=1.5,cx=bx+8,base=by+15;
  const br=[[0,0,0,-28,6],[0,-22,-20,-40,3],[0,-26,22,-44,3],[0,-28,-4,-50,3],[-12,-31,-24,-30,2],
    [12,-35,26,-32,2],[-2,-40,8,-54,2],[-16,-36,-18,-48,1],[18,-40,16,-52,1],[-3,-6,-12,0,3],[3,-6,12,0,3]];
  const L=(b,w,col)=>treeLine(R,Math.round(cx+b[0]*k),Math.round(base+b[1]*k),Math.round(cx+b[2]*k),Math.round(base+b[3]*k),w,col);
  br.forEach(b=>L(b,Math.round(b[4]*k)+2,AP.out));br.forEach(b=>L(b,Math.round(b[4]*k),AP.trunk));L([-2,-1,-2,-26],3,AP.trunkHi);
  R(cx+1,base-24,3,4,'#120f16'); // a knot hole
}
// Wolfwood (v0.40). Pixel helper: fill a shape into a grid first, then give it a black edge, so tiers and branches stay clean.
function outlined(R,cells){const key=(x,y)=>x+','+y;
  cells.forEach((c,k)=>{const [x,y]=k.split(',').map(Number);[[1,0],[-1,0],[0,1],[0,-1]].forEach(([dx,dy])=>{if(!cells.has(key(x+dx,y+dy)))R(x+dx,y+dy,1,1,AP.out)})});
  cells.forEach((c,k)=>{const [x,y]=k.split(',').map(Number);R(x,y,1,1,c)})}
function drawFir(R,bx,by,r,v,sc,P){
  // Tall dark fir: four drooping tiers of boughs on a short trunk, lit from the upper left. sc = size (young 0.55 .. old 1.25), P = its shade.
  sc=sc||1;P=P||AP;
  const cx=bx+8,base=by+14,top=base-Math.round((60+Math.floor(r*8))*sc),bot=base-Math.max(3,Math.round(5*sc)),H=bot-top,cells=new Map(),tiers=sc<0.7?3:4;
  for(let y=top;y<=bot;y++){const f=(y-top)/H,tp=(f*tiers)%1;
    const hw=Math.max(1,Math.round((1.5+f*11.5*Math.min(1.15,0.45+sc*0.6))*(0.55+0.45*tp)+(ah(v,y,20)-0.5)*1.4));
    for(let x=-hw;x<=hw;x++){const lit=(-x/hw)*0.9+(tp<0.3?0.25:0)-(tp>0.82?0.9:0)+(ah(x+v*31,y,21)-0.5)*0.5;
      cells.set((cx+x)+','+y,lit>0.75?P.firTop:lit>0.1?P.firHi:lit<-0.6?P.firDk:P.fir)}}
  const tw=sc>1.1?2:1;for(let y=bot+1;y<=base;y++)for(let x=-tw;x<=tw;x++)cells.set((cx+x)+','+y,x<0?AP.trunkHi:AP.trunk);
  outlined(R,cells);
}
// ---- Wolfwood forest pass (v0.90): more kinds of conifer, so the wood isn't one cone repeated (references first:
// "pixel forest", "video game forest", real conifer woods; recipes in area-rules.md, Wolfwood). Each kind has its own
// silhouette, which is what reads at phone zoom: the fir's drooping tiers, the spruce's narrow spiky spire, the pine's
// bare trunk under a ragged flat-topped crown, the dead fir's grey pole of snapped twigs.
const CONIFER_MIX=[['fir',0.45],['spruce',0.32],['pine',0.23]];
const CONIFER_COL={fir:[AP.firDk,AP.fir,AP.firHi,AP.firTop],spruce:['#0c1819','#132625','#1d3833','#2c4c44'],pine:['#141f14','#1d2c1b','#2f4528','#4a6238']};
function drawSpruce(R,bx,by,r,v,sc,P){
  // Spruce: taller and much narrower than the fir, six short tiers with jagged tips that point down, darker and bluer.
  const cx=bx+8,base=by+14,top=base-Math.round((62+Math.floor(r*8))*sc),bot=base-Math.max(2,Math.round(4*sc)),H=bot-top,cells=new Map(),tiers=sc<0.7?4:6;
  for(let y=top;y<=bot;y++){const f=(y-top)/H,tp=(f*tiers)%1;
    const hw=Math.max(1,Math.round((1+f*7.5*Math.min(1.15,0.45+sc*0.6))*(0.45+0.55*tp)));
    for(let x=-hw;x<=hw;x++){if(Math.abs(x)===hw&&tp<0.7&&ah(x+v*13,y,24)<0.5)continue; // ragged edges
      const lit=(-x/hw)*0.9+(tp<0.25?0.2:0)-(tp>0.8?1:0)+(ah(x+v*29,y,25)-0.5)*0.6;
      cells.set((cx+x)+','+y,lit>0.8?P.firTop:lit>0.15?P.firHi:lit<-0.55?P.firDk:P.fir)}
    // the drooping tip at each side at the bottom of a tier
    if(tp>0.86&&hw>2){cells.set((cx-hw-1)+','+(y+1),P.fir);cells.set((cx+hw+1)+','+(y+1),P.firDk)}}
  cells.set(cx+','+(top-1),P.firHi); // a thin leader at the very top
  for(let y=bot+1;y<=base;y++)for(let x=-1;x<=0;x++)cells.set((cx+x)+','+y,x<0?AP.trunkHi:AP.trunk);
  outlined(R,cells)}
function drawPine(R,bx,by,r,v,sc,P){
  // Pine: a tall bare trunk, warm orange-brown up high, a few stubs of old branches, and a ragged crown of flat clumps
  // only at the top (one low side clump on a branch), so its outline breaks the row of cones.
  const cells=new Map(),cx=bx+8,base=by+14,H=Math.round((60+Math.floor(r*8))*sc),top=base-H,j=i=>ah(v,i,90+Math.round(sc*10));
  const tw=sc>1.1?3:2,cb=top+Math.round(H*0.55); // where the crown starts
  for(let y=cb-4;y<=base;y++){const up=y<base-H*0.45;for(let k=0;k<tw;k++)cells.set((cx-1+k)+','+y,k===0?(up?'#8a5a3a':AP.trunkHi):(up?'#5e3c28':AP.trunk))}
  for(let i=0;i<3;i++){const y=base-Math.round(H*(0.25+i*0.1)),s=i%2?1:-1;cells.set((cx+(s>0?tw-1:-1)+s)+','+y,AP.trunk)} // old branch stubs
  // Flat pads of needles held out on branches, in steps up the trunk, with dark gaps between them (the Scots pine look).
  const blobs=[],m=sc<0.7?3:5,wd=14*Math.min(1.2,0.5+sc*0.6);
  for(let i=0;i<m;i++){const f=i/(m-1),py=Math.round(cb-2-f*(cb-top-4)),side=i===m-1?0:(i+Math.floor(j(1)*2))%2?1:-1,
      px=Math.round(cx+side*wd*(0.35+j(10+i)*0.3)*(1-f*0.5)),rx=wd*(0.55+j(20+i)*0.2)*(1-f*0.35),ry=Math.max(2.5,wd*(0.2+j(30+i)*0.06));
    for(let k=0;k<=Math.abs(px-cx);k++)cells.set((cx+Math.sign(px-cx)*k)+','+(py+3-Math.floor(k/2)),'#5e3c28'); // the branch out to the pad
    blobs.push([px,py,rx,ry])}
  for(let y=top+3;y<cb-4;y++){cells.set((cx-1)+','+y,'#8a5a3a');cells.set(cx+','+y,'#5e3c28')} // trunk on up through the crown
  blobs.sort((p,q)=>p[1]-q[1]);crown(cells,blobs,[P.firDk,P.fir,P.firHi,P.firTop],v,cx-3,top+4,wd);
  outlined(R,cells)}
function drawDeadFir(R,bx,by,r,v,sc){
  // A dead fir still standing: a grey pole with short snapped twigs hanging down both sides, shorter toward the top,
  // and a few rusty clumps of needles that haven't fallen yet. Rare (1 in 25), so it reads as a dead one among the living.
  const cells=new Map(),cx=bx+8,base=by+14,H=Math.round((50+Math.floor(r*10))*sc),top=base-H;
  for(let y=top;y<=base;y++){cells.set((cx-1)+','+y,'#7a7266');cells.set(cx+','+y,'#4f4a42')}
  for(let y=top+3;y<base-6;y+=3){const f=(y-top)/H,len=Math.round(1+f*7*Math.min(1.2,sc)),s=((y>>1)+v)%2?1:-1;
    for(let k=1;k<=len;k++)cells.set((cx+(s>0?k:-1-k))+','+(y+Math.floor(k/2)),'#5a5248');
    if(ah(y,v,26)<0.25)for(let k=0;k<2;k++)cells.set((cx+(s>0?len-k:-1-len+k))+','+(y+Math.floor(len/2)-1),'#6a4a2a')}
  outlined(R,cells)}
// Bushes (v0.90): the undergrowth a forest needs (top-down pixel forest packs all lean on many bush variants).
// Drawn on their own small pictures and sorted with characters like trees. They only go on tree tiles at the edge of the
// woods (in front of a trunk, or in a gap of the treeline), so they're as solid as the trees and nobody stands in one.
const SHRUB_IMGS={};
const SHRUB_MIX=[['leafy',0.36],['berry',0.16],['bilberry',0.18],['juniper',0.3]];
function shrubImg(kind,size,v,shade){
  const key=[kind,size,v,shade].join('|');if(SHRUB_IMGS[key])return SHRUB_IMGS[key];
  const W=40,Hh=28,ox=12,oy=10,c=document.createElement('canvas');c.width=W;c.height=Hh;const g=c.getContext('2d');
  const bb=[W,Hh,-1,-1],rec=[],R=(x,y,w,h,col)=>{g.fillStyle=col;g.fillRect(x,y,w,h);rec.push([x,y,w,h,col]);boxGrow(bb,x,y,w,h,W,Hh)},cells=new Map(),j=i=>ah(v,i,130+size*7); // rec: the same pixels, for bush tiles (drawBush)
  const cx=ox+8+Math.round((j(0)-0.5)*4),base=oy+15;
  if(kind==='juniper'){
    // Juniper: a low dark spiky mound of needles, a few pale blue berries on the big ones.
    const hw=[5,7,9][size],h=[5,7,9][size],P=CONIFER_COL.spruce.map(col=>shiftCol(col,SHADE[shade]));
    for(let y=-h;y<=0;y++)for(let x=-hw;x<=hw;x++){const d=x*x/(hw*hw)+(y+1)*(y+1)/(h*h);if(d>1)continue;
      if(d>0.7&&ah(x+v*7,y,27)<0.45)continue; // spiky edge
      const lit=(-x/hw-(y+h*0.5)/h)*0.7+(ah(x+v*11,y,28)-0.5)*0.7;cells.set((cx+x)+','+(base+y),lit>0.75?P[3]:lit>0.15?P[2]:lit<-0.5?P[0]:P[1])}
    if(size>0)cells.forEach((col,k)=>{const [x,y]=k.split(',').map(Number);if(ah(x,y,29+v)<0.04&&cells.has((x-1)+','+y)&&cells.has((x+1)+','+y))cells.set(k,'#7a8aa8')})}
  else{
    // Leafy bush: three or four round clumps side by side and one on top, lit from the upper left. Berry bushes carry
    // red berries; bilberry is lower and wider with dark blue berries.
    const low=kind==='bilberry',hw=[6,8,10][size]+(low?2:0),h=[5,7,9][size]-(low?2:0),n=size===0?2:3;
    const L=(kind==='bilberry'?['#18241a','#203020','#33472c','#4c6440']:LEAVES.oak).map(col=>shiftCol(col,SHADE[shade]));
    const blobs=[];for(let i=0;i<n;i++)blobs.push([cx+(i-(n-1)/2)*hw*0.75,base-h*0.45+(j(1+i)-0.5)*2,hw*0.5+j(5+i)*1.5,h*0.55]);
    blobs.push([cx+(j(9)-0.5)*3,base-h*0.8,hw*0.55,h*0.5]);blobs.sort((p,q)=>p[1]-q[1]);
    crown(cells,blobs,L,v,cx-2,base-h,hw);
    if(kind==='berry'||kind==='bilberry'){const B=kind==='berry'?['#8e2f2a','#c8583c']:['#2c3460','#5a6aa8'];
      cells.forEach((col,k)=>{const [x,y]=k.split(',').map(Number);if(ah(x,y,31+v)<0.09&&cells.has(x+','+(y+1))&&cells.has((x+1)+','+y)&&cells.has(x+','+(y-1))){cells.set(k,B[0]);if(ah(x,y,32)<0.6)cells.set((x+1)+','+y,B[1])}})}}
  outlined(R,cells);
  let [x0,y0,x1,y1]=bb; // the box of what was drawn, kept while drawing (Firefox can block reading it back)
  if(readsPixels()){const d=g.getImageData(0,0,W,Hh).data;x0=W;x1=0;y0=Hh;y1=0;
    for(let y=0;y<Hh;y++)for(let x=0;x<W;x++)if(d[(y*W+x)*4+3]){if(x<x0)x0=x;if(x>x1)x1=x;if(y<y0)y0=y;if(y>y1)y1=y}}
  return SHRUB_IMGS[key]={c:c,ox:ox,oy:oy,box:[x0,y0,x1,y1],sh:0,shx:0,shrub:1,rec:rec}}
function drawGiant(R,bx,by){
  // The dead giant tree: a huge pale bare trunk on a 4x4 footprint, branches spread far above the firs, a dark hollow at its foot.
  // (bx,by) = the footprint's bottom-left tile; base = the ground line.
  const cx=bx+32,base=by+15,cells=new Map();
  const put=(x,y,c)=>cells.set(Math.round(x)+','+Math.round(y),c);
  // trunk: wide flared roots narrowing upward, bark lit on the left
  for(let y=0;y<=96;y++){const hw=Math.round(9+22*Math.pow(Math.max(0,1-y/18),2)+(y<60?3:3*(1-(y-60)/40)));
    for(let x=-hw;x<=hw;x++){const f=x/hw;put(cx+x,base-y,f<-0.55?AP.barkHi:f>0.5?AP.barkDk:(ah(x,y,22)<0.12?AP.barkDk:AP.bark))}}
  // big branches: [from x,y up the trunk] -> [to x,y], width
  const br=[[0,90,-34,128,7],[0,92,30,132,7],[0,96,-4,150,6],[-22,114,-48,116,3],[20,118,46,112,3],[-30,124,-36,144,2],[26,128,34,150,2],[-2,130,10,160,2],[-4,140,-14,158,2],[-12,70,-40,84,4],[10,64,38,78,4],[-34,82,-44,96,2],[36,77,48,88,2]];
  br.forEach(([x0,y0,x1,y1,w])=>{const n=Math.max(Math.abs(x1-x0),Math.abs(y1-y0));for(let i=0;i<=n;i++){const x=x0+(x1-x0)*i/n,y=y0+(y1-y0)*i/n,ww=Math.max(1,Math.round(w*(1-i/n*0.6)));
    for(let k=-Math.floor(ww/2);k<=Math.floor((ww-1)/2);k++)for(let j=0;j<2;j++)put(cx+x+(Math.abs(x1-x0)>Math.abs(y1-y0)?0:k),base-y-(Math.abs(x1-x0)>Math.abs(y1-y0)?k:0)-j,k<0?AP.barkHi:AP.bark)}});
  outlined(R,cells);
  // the hollow at its foot (the hidden chest waits just in front of it), a few blight cracks running up the bark
  const hx=cx+6;for(let y=0;y<22;y++){const hw=Math.round(7*Math.sqrt(Math.max(0,1-Math.pow((y-4)/18,2))));R(hx-hw-1,base-2-y,2*hw+2,1,AP.out);if(hw>0)R(hx-hw,base-2-y,2*hw,1,y<3?'#0c0b0a':'#050404')}
  [[-8,30,6],[12,46,9],[-2,70,7]].forEach(([x,y,l])=>{for(let k=0;k<l;k++)R(cx+x+(k%3===2?1:0),base-y-k,1,1,AP.barkDk)});
}
function drawBoulder(R,bx,by,top,r){
  opPic(R,'boulder',bx,by); // the hillsides and the odd one in a field
}
// The frog's rock (FROG1, owner Dec 14): half in a pond, between a mossy stone and a boulder in size. Three things make it
// read: a pale dry flat top (the frog's seat), dark wet stone along the waterline, and a broken ring where it meets the water.
// Where it's wet comes from the drawn water under each pixel (A.wetV), so it fits any bank it's put on.
const FROG_ROCK=[
  '......kkkkkk.......',
  '....kkhhhhhhkkk....',
  '..kkhhhhhhhhhhhkk..',
  '.kMMhhhhhhhhhhhhbk.',
  '.kMmMhhhhhhhhhHbbdk',
  'kMmMmhhhhhhhHHbbbdk',
  'kmMmmHHHHHHHbbdbddk',
  'kmmMbbbHbbbbbdbbddk',
  'kbmmbbbbbbbbddbmddk',
  'kbmHHbbbbbbbdbbdddk',
  '.kbbbbbbdbbbbbbddk.',
  '.kdbbbbddbbbbdddkk.',
  '..kkddbbbbdddkkk...',
  '....kkkkkkkkk......'];
function drawFrogRock(R,X,Y){
  const x0=X-2,y0=Y-8,wet=(x,y)=>!!(PAINT_A&&PAINT_A.wetV&&PAINT_A.wetV(x,y)>0.03),at=(i,j)=>!!FROG_ROCK[j]&&(FROG_ROCK[j][i]||'.')!=='.';
  const C={k:AP.out,h:'#97968a',H:AP.bouldHi,b:AP.bould,d:AP.bouldDk,m:AP.moss,M:'#6a8a4e'},W={h:'#97968a',H:'#4a4d4a',b:'#33393a',d:'#23292b',m:'#33432a',M:'#3e5434',k:'#0a1218'};
  // its dark reflection, then the ring: see-through, so both stay in the ground and never count as rock (hitbox)
  for(let i=1;i<18;i++){let b=FROG_ROCK.length-1;while(b>0&&!at(i,b))b--;const x=x0+i,y=y0+b;
    if(wet(x,y+1)){R(x,y+1,1,2,'rgba(6,12,18,0.55)');if(i%5!==2)R(x,y+3,1,1,'rgba(120,160,168,0.5)')}else R(x,y+1,1,1,'rgba(0,0,0,0.35)')}
  [[-1,9],[-1,10],[0,11],[-2,7],[18,10],[19,9],[19,8]].forEach(([i,j])=>{if(!at(i,j)&&wet(x0+i,y0+j))R(x0+i,y0+j,1,1,'rgba(120,160,168,0.5)')});
  // wet stone: the bottom rows of every column that stands in water (a wobbly line, not a ruler's edge)
  FROG_ROCK.forEach((row,j)=>{for(let i=0;i<row.length;i++){const c=row[i];if(c==='.')continue;let b=FROG_ROCK.length-1;while(!at(i,b))b--;
    const soak=wet(x0+i,y0+b+1)&&j>b-5-(ah(X+(i>>1),Y,24)<0.4?1:0);R(x0+i,y0+j,1,1,(soak?W:C)[c])}});
}
function drawBush(R,bx,by,dead,r,area){
  if(dead){opPic(R,'bush',bx,by,(bx/T+by/T)%2?'G':'F');return} // dead and dying: the graveyard
  if(!dead&&(OP_TAKE.bush==='W'||OP_TAKE.bush==='M')){ // owner, Dec 20 18:35: Wolfwood's bushes are the base everywhere, the new ones add flavour (about one in three)
    const tx=bx/T,ty=by/T,mix=OP_TAKE.bush==='M'&&!inTown(area,tx,ty)&&BUSH_MIX[area],nb=mix&&pickByWeight(mix,ah(tx,ty,150));if(nb&&nb!=='W'){opPic(R,'bush',bx,by,nb);return}
    const small=inTown(area,tx,ty),si=shrubImg(small?(r<0.5?'leafy':'juniper'):pickByWeight(SHRUB_MIX,ah(tx,ty,141)),small?0:ah(tx,ty,142)<0.45?1:ah(tx,ty,142)<0.75?0:2,Math.floor(ah(tx,ty,143)*4),Math.floor(ah(tx,ty,144)*3));
    si.rec.forEach(([x,y,w,h,c])=>R(bx-si.ox+x,by-si.oy+y,w,h,c));return}
  opPic(R,'bush',bx,by); // a ?bush=A.. preview
}
// HS2 (owner, Dec 18 21:26: "headstones look fantastic"): the ED1c headstone set, four kinds drawn from grids (round slab on
// a plinth, stone cross, tall leaning slab, low marker); recipe in docs/area-rules.md "Headstone pilot". Was tools/drafts/ed1c_headstones.js.
const HS_GRIDS=[
 [ // 0 round-topped slab on a plinth, a carved cross and two worn lines
  '................',
  '.....kkkkkk.....',
  '....khhhhssk....',
  '...khsMmsssdk...',
  '...khsmDsssdk...',
  '...khsDDDssdk...',
  '...khssDsssdk...',
  '...khsssssDdk...',
  '...khsDDDDsdk...',
  '...khssssssdk...',
  '...khsDDDssdk...',
  '...khlsssssdk...',
  '..kkkkkkkkkkkk..',
  '..kMmddddddDDk..',
  '..keEeeeeeeeek..',
  '...kkkkkkkkkk...'],
 [ // 1 a stone cross on a stepped base, moss on the arms
  '.......kkk......',
  '......khsdk.....',
  '......khsdk.....',
  '...kkkkhsdkkkk..',
  '...kMmhhssssdk..',
  '...khsssssDsdk..',
  '...kkkkhsdkkkk..',
  '......khsdk.....',
  '......khsdk.....',
  '......khDdk.....',
  '.....kkhsdkk....',
  '....khhhhhssk...',
  '...kkdddddddkk..',
  '...kdddddddDDk..',
  '...kmeeeeeEeek..',
  '....kkkkkkkkk...'],
 [ // 2 a tall square slab, leaning, cracked down the face, a corner knocked off (the lean is added when drawn)
  '...kkkkkkk......',
  '...khhhhhkk.....',
  '...khssDsdk.....',
  '...khssDsdk.....',
  '...khsDhsdk.....',
  '...khsDssdk.....',
  '...khssDsdk.....',
  '...khlsDhdk.....',
  '...khsssDdk.....',
  '...khsssDdk.....',
  '...khssssdk.....',
  '...kmssssdk.....',
  '..kkkkkkkkkkk...',
  '..keEeeeeeeek...',
  '..kgeeeeeeegk...',
  '...kkkkkkkkk....'],
 [ // 3 a small low marker, its lit top face showing (3/4 view), a worn plate, dead flowers
  '................',
  '................',
  '................',
  '................',
  '................',
  '................',
  '....kkkkkkkk....',
  '...khhhhhhhsk...',
  '...kMmhhhhssk...',
  '...kssssssssk...',
  '...ksDDDDDsdk...',
  '...kslssssddk...',
  '..kkkkkkkkkkkk..',
  '..keeeEeeeeeek..',
  '..kgeeeeeeeegk..',
  '...kkkkkkkkkk...']];
const HS_COL={k:'#0b0a0f',h:'#9a93a0',s:'#6b6470',d:'#4d4752',D:'#3a3343',m:'#4d6640',M:'#6a8a50',l:'#a8a48a',g:'#3e5434',e:'#3b3128',E:'#4e4132'};
function drawGrave(R,bx,by,r,tx,ty){if(OLD3){o3Grave(R,bx,by,r,tx,ty);return}
  const a=ah(tx,ty,70),b=ah(tx,ty,71),c=ah(tx,ty,72),k=r<0.3?0:r<0.55?1:r<0.8?2:3,G=HS_GRIDS[k];
  const lean=k===2?(a<0.5?-1:1):(a<0.15?-1:a>0.88?1:0); // the tall slab always leans; now and then another does too
  const jit=c<0.2?-1:c>0.8?1:0; // a pixel off the line now and then: set by hand, not by a ruler
  R(bx+2+jit,by+15,12,1,'rgba(0,0,0,0.35)');
  G.forEach((row,y)=>{const sh=(y<12?lean*(y<3?2:y<7?1:0):0)+jit;
    for(let x=0;x<16;x++){let ch=row[x];if(ch==='.')continue;
      if(k===2&&lean>0&&y<3&&x>=8)continue; // knocked-off corner on the side it leans to
      if((ch==='m'||ch==='M')&&b<0.25)ch=ch==='m'?'s':'h'; // not every stone has moss
      if(ch==='l'&&c<0.4)ch='s';
      R(bx+x+sh,by+y,1,1,HS_COL[ch])}});
  if(b>0.6&&k!==3){R(bx+9+(k===1?-1:0),by+4+(k===1?3:0),1,3,'#433d4a')} // a rain streak down the face
  if(c>0.85){R(bx+4,by+13,1,1,'#7a5a62');R(bx+6,by+13,1,1,'#8a6a4a');R(bx+5,by+12,1,1,'#4a5a3a')} // dead flowers left at the foot
}
// ED1b (audit: they read as flat black boxes): drawn like the gravedigger's half-dug grave, one tile wide.
// ED1c (owner, Dec 18: "make them look like an open grave, but a little better"): what makes it read at phone zoom, from
// "pixel open grave" / "video game open grave" refs and photos of real dug graves: (1) its own headstone still standing at
// the head, so it sits in the row like every other grave and says "grave", not "hole"; (2) a near-black pit with the lit far
// wall showing (3/4 view: a pale cut rim on top, raw earth with a stony band, then black), framed by a dark outline so it
// holds in the night; (3) a tall rounded heap of the dug-out earth beside it, lit top left, spilling onto the grass.
function drawDug(R,bx,by,r){if(OLD3){o3Pic(R,bx,by,'dug_grave');return}
  const FD='#5e4a34',FH='#7c6442',FL='#9a805a',FK='#2e241a',FE='#3e3124',PIT='#070606';
  const lean=r<0.5?1:0; // some headstones have tipped back, away from the hole
  [[0,15],[13,0],[15,5],[0,4]].forEach(([x,y],i)=>R(bx+x,by+y,i%2?1:2,1,i%2?FD:FE)); // dirt kicked about on the grass
  // the headstone at its head (HS2: the same look as the new headstone set): round-topped, 1 px lit top and left edge, darker
  // right side, a carved cross, moss on the shoulder; its foot hidden behind the pit's far rim. Tips back on some.
  const H=HS_COL,L=lean;
  R(bx+5+L,by,4,1,H.k);R(bx+4+L,by+1,6,2,H.k);R(bx+3,by+3,8,4,H.k);
  R(bx+5+L,by+1,3,1,H.h);R(bx+8+L,by+1,1,1,H.s);R(bx+5+L,by+2,4,1,H.s);R(bx+4,by+3,6,3,H.s);
  R(bx+4,by+3,1,3,H.h);R(bx+5+L,by+2,1,1,H.h);R(bx+9,by+3,1,3,H.d);R(bx+8+L,by+2,1,1,H.d);
  R(bx+6,by+3,1,3,H.D);R(bx+5,by+4,3,1,H.D); // the carved cross
  if(r>0.3){R(bx+5+L,by+1,2,1,H.M);R(bx+7+L,by+1,1,1,H.m)}
  // the pit: black depth framed by a ragged dark edge (no box corners), the far wall lit in raw earth (3/4 view)
  R(bx+1,by+6,10,10,AP.out);R(bx,by+7,1,7,AP.out);R(bx+11,by+7,1,7,AP.out);
  R(bx+1,by+7,10,1,FL);R(bx+4,by+7,1,1,FH);R(bx+8,by+7,2,1,FH); // the cut edge, catching the light
  R(bx+1,by+8,10,2,FD);R(bx+2,by+9,4,1,FE);R(bx+7,by+8,1,1,'#6a6470');R(bx+9,by+9,2,1,FE); // raw earth, a stone, a darker band
  R(bx+1,by+10,10,4,PIT);R(bx+2,by+13,2,1,'#151110'); // the black depth, a hint of floor
  [1,2,4,5,6,8,9].forEach(x=>R(bx+x,by+14,1,1,x%3?FD:FE));R(bx+5,by+14,1,1,FH); // the crumbling near lip
  // the heap on its east side, over the pit's edge: a rounded mound, lit from the top left, spilling onto the grass
  R(bx+9,by+15,9,1,'rgba(0,0,0,0.4)');
  const HW=y=>{const t=(15-y)/7.5;return Math.round(4.2*Math.sqrt(Math.max(0,1-t*t)))};
  for(let y=7;y<=15;y++){const hw=HW(y);R(bx+13-hw-1,by+y,hw*2+3,1,AP.out)}
  for(let y=8;y<=14;y++){const hw=HW(y)-1;if(hw<0)continue;
    R(bx+13-hw,by+y,hw*2+1,1,y<10?FH:y<13?FD:'#4a3a2a');R(bx+13-hw,by+y,Math.max(1,hw),1,y<11?FL:FH);R(bx+13+hw,by+y,1,1,y<11?FD:FK)}
  R(bx+12,by+11,1,1,FK);R(bx+15,by+12,1,1,FK);R(bx+14,by+9,1,1,FL);R(bx+11,by+13,1,1,'#6a6470'); // clods, a stone
}
// Crypt walls: dark rock, with a lit stone face where the wall meets the floor below it (3/4 view).
function drawRock(R,bx,by,face,top,r){
  R(bx,by,16,16,AP.rock);
  if(top){R(bx,by+2,16,1,AP.rockHi);R(bx,by+3,16,1,AP.out)}
  if(face){R(bx,by+6,16,10,AP.stoneDk2);for(let y=0;y<10;y+=4){R(bx,by+6+y,16,1,AP.mortar);const o=(y/4)%2?4:12;R(bx+o,by+6+y,1,4,AP.mortar)}
    R(bx,by+6,16,1,AP.stoneDk);R(bx,by+15,16,1,AP.out);if(r<0.25)R(bx+3+Math.floor(r*30),by+11,2,2,AP.moss)}
}
// Stairs cut into a wall (ED1c, owner Dec 18: "line up the pixels where things start and end"). The first step's nosing sits on
// the same row as the wall's lit lip beside it (by+2), each tread ends on the tile's edge, a wall beside them gets a 1 px dark
// cheek inside the stair tile, and the bottom fades into the same rock colour as the wall below, so nothing sticks out.
function drawCutStairs(R,bx,by,wl,wr,cont){
  R(bx,by,16,16,AP.rock);const y0=cont?by:by+2;
  if(!cont)R(bx,by,16,2,AP.flr); // the floor runs on to the top step
  for(let y=y0,k=0;y<by+14;y+=4,k++){R(bx,y,16,1,'#3a3545');R(bx,y+1,16,2,k%2?'#1c1a24':'#24212c');R(bx,y+3,16,1,AP.rock)}
  if(wl)R(bx,y0,1,by+16-y0,AP.out);if(wr)R(bx+15,y0,1,by+16-y0,AP.out)}
// Glow cap spots in a tile: [x, y (top of stem), stem height], 4-6 caps leaning together.
function glowCapSpots(o){const n=3+Math.floor(ah(o.x,o.y,66)*2),S=[[7,10,3,1]];for(let i=0;i<n;i++){const l=i%2?-1:1;S.push([7+l*(3+Math.floor(ah(o.x+i,o.y,67)*3)),11+Math.floor(ah(o.x,o.y+i,68)*3),1+(i%2),0])}return S.sort((a,b)=>a[1]-b[1])} // [x, top of stem, stem height, big]
// A heap of old bones against the wall.
// Bone heaps (v0.89 redraw; owner: the old ones read as white blobs): real bone shapes, a thin shaft with a knob of
// two bumps at each end, two or three lying across each other, and a skull with dark eye holes on top.
function drawBones(R,bx,by,r){
  R(bx+1,by+10,14,5,'rgba(0,0,0,0.3)');R(bx+3,by+11,10,3,AP.boneDk);
  cryptBone(R,bx+1,by+12,13);cryptBone(R,bx+r*4+3|0,by+5,9,true);if(r>0.4)cryptBone(R,bx+2,by+8,10);
  cryptSkull(R,bx+(r<0.5?8:3),by+4+(r*3|0),true)}
// Closed coffin (v0.91 redraw; owner: the old ones read as little headstones; v0.92 person-sized, owner: v0.91's were too small). What makes it a coffin: the tapered outline,
// narrow at the head, widest at the shoulders, narrowing to the feet, and a cross carved down the lid; a thin front face
// gives it depth. Versions: plain, lid ajar (slid down off the head end, a black gap showing), cracked lid, a candle stub on top.
function coffinHW(t,L,a,b,c){a=a||3;b=b||5.5;c=c||2.9;const s=L*0.28;return t<s?a+t/s*(b-a):b-(t-s)/(L-s)*(b-c)} // half width t px from the head (head a, shoulders b, feet c)
// Love pass (v0.103, owner: the coffin hall's coffins all looked alike): a coffin placed as an object names its version
// (obj coffin x y wood): stone, cracked, ajar, candle (a lit stub), wood, wood_ajar, wood_broken (lid caved in, bones showing),
// small (a child's coffin with dried flowers). The C tiles in Dungeon 1 still pick stone versions from the spot.
function drawCoffin(R,bx,by,r,ver){ // two tiles tall (map: a C with another C under it), drawn from the top tile; person-sized
  const small=ver==='small',wood=ver&&ver.indexOf('wood')===0,cx=bx+8,top=by+3+(small?8:0),L=small?15:24,k=small?0.72:1;
  const HW=t=>Math.round(coffinHW(t,L,2.6,6,2.8)*k);
  let ajar=r<0.22?3:0,v=r<0.22?0:r<0.45?1:r>0.82?2:3;
  if(ver){ajar=ver==='ajar'||ver==='wood_ajar'?3:0;v={stone:3,cracked:1,ajar:0,candle:2}[ver];if(v===undefined)v=3}
  const C=wood?{f:AP.wood,hi:AP.woodHi,dk:AP.woodDk,face:'#2e2016',edge:AP.woodHi}:{f:AP.stone,hi:AP.stoneHi,dk:AP.stoneDk,face:AP.stoneDk2,edge:AP.stoneHi};
  R(cx-7,top+L+1,15,3,'rgba(0,0,0,0.4)');
  if(ajar){for(let t=0;t<4;t++){const h=HW(t);R(cx-h-1,top+t-1,h*2+3,2,AP.out);R(cx-h,top+t,h*2+1,1,'#0b090d')} // the open head end
    if(ver==='wood_ajar'){R(cx-2,top+1,5,2,'#8e8a82');R(cx-1,top+1,3,1,'#a8a49a')}} // the shroud showing in the gap
  for(let t=0;t<L;t++){const h=HW(t),y=top+t+ajar;R(cx-h-1,y-1,h*2+3,3,AP.out)}
  for(let t=0;t<L;t++){const h=HW(t),y=top+t+ajar;R(cx-h,y,h*2+1,1,C.f);R(cx-h,y,1,1,C.hi);R(cx+h,y,1,1,C.dk)}
  {const h=HW(L-1),y=top+L+ajar;R(cx-h,y,h*2+1,2,C.face);R(cx-h-1,y+2,h*2+3,1,AP.out)} // front face at the foot
  R(cx-2,top+ajar,5,1,C.edge); // lit head edge
  if(wood){ // planks: two dark seams down the lid, nail heads at the head and foot boards
    for(let t=2;t<L-1;t++){const y=top+t+ajar;if(ah(bx+t,by,97)>0.12){R(cx-2,y,1,1,'#3a281c');R(cx+2,y,1,1,'#3a281c')}}
    [3,L-3].forEach(t=>{const y=top+t+ajar,h=HW(t);R(cx-h+1,y,1,1,AP.ironHi);R(cx+h-1,y,1,1,AP.ironHi)});
    if(ver==='wood_broken'){ // the middle of the lid caved in: a black hole with splintered ends, ribs and a skull below
      for(let t=8;t<16;t++){const y=top+t,h=HW(t)-2-(t===8||t===15?2:0);R(cx-h,y,h*2+1,1,'#0b090d')}
      R(cx-2,top+9,5,4,AP.out);R(cx-1,top+9,3,3,AP.bone);R(cx-1,top+10,1,1,AP.out);R(cx+1,top+10,1,1,AP.out); // skull
      [13,14].forEach(y=>R(cx-3,top+y,7,1,AP.boneDk));R(cx,top+13,1,2,AP.bone); // ribs
      [[-3,7],[1,7],[3,16],[-2,16]].forEach(([dx,dy])=>{R(cx+dx,top+dy,1,1,AP.woodHi);R(cx+dx,top+dy+(dy<10?1:-1),1,1,AP.wood)})} // splinters
    return}
  if(small){R(cx,top+2,1,10,AP.stoneDk2);R(cx-2,top+5,5,1,AP.stoneDk2); // a small cross, dried flowers laid on it
    R(cx-3,top+9,2,2,'#6a4a52');R(cx+1,top+8,2,2,'#7a5a4a');R(cx-1,top+10,2,1,'#5a4a3a');R(cx-3,top+9,1,1,'#8a6a5a');return}
  R(cx,top+3+ajar,1,17,AP.stoneDk2);R(cx-3,top+7+ajar,7,1,AP.stoneDk2); // the carved cross
  if(v===1){R(cx+2,top+10+ajar,1,2,AP.out);R(cx+3,top+12+ajar,1,2,AP.out);R(cx+2,top+14+ajar,1,2,AP.out);R(cx+3,top+16+ajar,1,1,AP.out)} // a crack across the lid
  if(v===2){const py=top+17+ajar; // the robber's candle STANDING on the lid (PT4, Dec 13: the old flat stub read as a slot inside the coffin):
    // a wax puddle spread on the lid, an upright stub rising out of it with a lit side and a wick, and its shadow cast on the lid
    R(cx-7,py-1,8,3,AP.out);R(cx-6,py,6,1,'#d8d0b8');R(cx-5,py+1,4,1,'#b8b098'); // wax puddle, outlined against the stone
    R(cx-1,py-5,3,5,C.dk);R(cx+2,py-3,1,3,C.dk); // shadow falling right across the lid
    R(cx-5,py-8,4,9,AP.out);R(cx-4,py-7,2,7,'#e8e0c8');R(cx-4,py-7,1,7,'#fff6dc'); // the stub, standing up off the lid
    R(cx-3,py-10,1,2,AP.out);R(cx-4,py-5,1,2,'#d8d0b8')} // the wick (its flame is live: A.flames); a wax run down its side
  if(r>0.6&&r<0.7)R(cx+2,top+19+ajar,2,1,AP.moss)}
// Rat tunnel walls with natural edges (v0.74, Zone 1 pass step 3): the earth walls used to follow the tile steps, so every
// cave edge was a staircase. Now they're one shape, like water (v0.52): a smoothed wall field plus two layers of wobble picks,
// pixel by pixel, wall or floor. Then, in the 3/4 view: a soil face 10 px tall wherever floor lies just below the wall (with
// stones, roots hanging out of it, rat holes), a lit lip on the far (north) rims, a thin rim on the sides, a damp shadow at
// the foot and pale mushrooms growing there. Walking stays on tiles: the drawn edge only moves a few pixels off the tile line,
// and the middle of an open tile is never drawn over.
const EARTH_FACE=10;
// The rat tunnel's drawn wall shape, pixel by pixel (1 = wall): used by the painter below and by buildHits (HB1), so you
// stop where the wall is drawn, not at the tile line. at(px,py) works for any pixel in the map; edge() says if a tile is
// next to a wall edge (only those can differ from their tile).
function earthWallField(A,name){
  // Speed (optimization lane): which tiles are earth, looked up once in a table (a 2-tile border counts as earth, as before)
  // instead of comparing tile names for every pixel. And a tile whose 3x3 neighbours are all the same (deep in the rock or
  // out on open floor) needs no edge maths: the noise below moves the blend by at most 0.26, never across the 0.5 line,
  // so its pixels come out exactly as before. Only tiles beside a wall edge do the full work. Same picture, ~5x faster.
  const SW=A.w+4,sol=new Uint8Array(SW*(A.h+4)).fill(1);
  for(let y=0;y<A.h;y++)for(let x=0;x<A.w;x++){const m=name(x,y);sol[(y+2)*SW+x+2]=m==='earth_wall'||m==='rat_hole'?1:0}
  const solidT=(x,y)=>x<-2||y<-2||x>=A.w+2||y>=A.h+2?1:sol[(y+2)*SW+x+2];
  const same=new Uint8Array(A.w*A.h);for(let y=0;y<A.h;y++)for(let x=0;x<A.w;x++){const c=solidT(x,y);let u=1;
    for(let dy=-1;dy<=1&&u;dy++)for(let dx=-1;dx<=1;dx++)if(solidT(x+dx,y+dy)!==c){u=0;break}same[y*A.w+x]=u}
  const W=A.w*T,H=A.h*T,N1=noiseGrid(W+32,H+32,13,231),N2=noiseGrid(W+32,H+32,5,232);
  // Wall-ness between tile centres (1 = wall), sampled in a small square so a staircase becomes a slope.
  const bl0=(px,py)=>{const u=px/T-0.5,v=py/T-0.5,i=Math.floor(u),j=Math.floor(v),fx=u-i,fy=v-j;
    return solidT(i,j)*(1-fx)*(1-fy)+solidT(i+1,j)*fx*(1-fy)+solidT(i,j+1)*(1-fx)*fy+solidT(i+1,j+1)*fx*fy};
  // Each pixel's blend averages 9 samples that its neighbours share, so each sample is worked out once and kept
  // (NaN = not yet; full-precision numbers so the sums match exactly). A 5-pixel border covers the samples past the edge.
  const BW=W+10,BC=new Float64Array(BW*(H+10)).fill(NaN);
  const bl=(px,py)=>{const i=(py+5)*BW+px+5;let v=BC[i];if(v!==v)v=BC[i]=bl0(px,py);return v};
  const at=(px,py)=>{const tx=(px/T)|0,ty=(py/T)|0,ox=px-tx*T,oy=py-ty*T,st=solidT(tx,ty);
    // the middle of an open tile always stays floor (you stand there), the middle of a wall tile always stays wall
    if(same[ty*A.w+tx]||(ox>=4&&ox<12&&oy>=4&&oy<12))return st;
    let f=0;for(let sy=-5;sy<=5;sy+=5)for(let sx=-5;sx<=5;sx+=5)f+=bl(px+sx,py+sy);f/=9;
    f+=(N1(px+16,py+16)-0.5)*0.36+(N2(px+16,py+16)-0.5)*0.16;
    return f>0.5?1:0};
  return {at,N1,edge:(tx,ty)=>!same[ty*A.w+tx],solid:solidT}}
function* paintEarthWallsGen(A,g,name){ // pauses after each row of pixels
  let any=0;for(let y=0;y<A.h&&!any;y++)for(let x=0;x<A.w;x++)if(name(x,y)==='earth_wall'){any=1;break}
  if(!any)return;
  const E=earthWallField(A,name),W=A.w*T,H=A.h*T,N1=E.N1;
  const M=new Uint8Array(W*H);
  if(A.tunM)M.set(A.tunM);else for(let py=0;py<H;py++){for(let px=0;px<W;px++)M[py*W+px]=E.at(px,py);yield} // (TUN1 has just worked it out)
  const wall=(x,y)=>x<0||y<0||x>=W||y>=H?1:M[y*W+x];
  const img=g.createImageData(W,H),d=img.data; // a blank layer laid over the ground (putOver): no pixel reads (v0.247)
  // Colours written as whole pixels (one 32-bit number each, in the byte order of this device) rather than four bytes apiece.
  const d32=new Uint32Array(d.buffer),le=new Uint8Array(new Uint32Array([1]).buffer)[0]===1,C={};
  const col=h=>{let c=C[h];if(c===undefined){const r=parseInt(h.slice(1,3),16),gg=parseInt(h.slice(3,5),16),b=parseInt(h.slice(5,7),16);
    c=C[h]=le?((255<<24)|(b<<16)|(gg<<8)|r)>>>0:((r<<24)|(gg<<16)|(b<<8)|255)>>>0}return c};
  const put=(x,y,h)=>{d32[y*W+x]=col(h)};
  // How far down to the floor from each wall pixel (0 = no floor within the face height), worked out once per column
  // from the bottom up, instead of searching down from every wall pixel.
  const down=new Uint8Array(W*H);for(let px=0;px<W;px++){let n=255;for(let py=H-1;py>=0;py--){const i=py*W+px;if(!M[i]){n=0;continue}n=n>=EARTH_FACE?255:n+1;down[i]=n<=EARTH_FACE?n:0}}
  for(let py=0;py<H;py++){for(let px=0;px<W;px++){
    if(!wall(px,py)){if(tun1On(A))continue;if(wall(px,py-1)&&py>0&&ah(px,py,41)<0.8)put(px,py,'#241e17');else if(wall(px,py-2)&&py>1&&ah(px,py,42)<0.4)put(px,py,'#2a231b');continue} // damp shadow at the foot
    const k=down[py*W+px];
    if(k){ // the soil face
      if(k===1)put(px,py,AP.out);
      else if(k===EARTH_FACE)put(px,py,'#46382a');
      else{const r=ah(px,py,43),band=5+Math.round((N1(px*3+16,py+16)-0.5)*4); // a wavy darker layer of soil across the face
        put(px,py,k===band?'#33281e':r<0.05?AP.earthFace:r<0.09?'#241c15':(k>7&&r<0.5)?'#4a3b2b':AP.earthFace2)}
      continue}
    if(py>0&&!wall(px,py-1))put(px,py,AP.earthHi);          // the lit far rim
    else if(py>1&&!wall(px,py-2))put(px,py,AP.out);
    else if(!wall(px-1,py)||!wall(px+1,py))put(px,py,'#1f1913'); // a thin rim on the sides
    else put(px,py,ah(px,py,44)<0.02?'#211b15':AP.earth)}yield}
  yield* putOverGen(g,img);const t2=tun2On(A)||boar4On(A);if(t2)yield* tun2Walls(A,g,M,W,H); // TUN1 draft: broken earth-and-rock walls over the old ones
  const R=(x,y,w,h,c)=>{g.fillStyle=c;g.fillRect(x,y,w,h)};if(tun1On(A)){tun1Foot(A,R,wall,W,H,name);A.tunG=A.tunM=null}
  // Where a face column ends: the last wall pixel above the floor, searched down from y0. -1 if there's no full face there.
  const footAt=(x,y0,y1)=>{for(let y=y0;y<y1&&y<H-1;y++)if(wall(x,y)&&!wall(x,y+1)){for(let s=1;s<EARTH_FACE;s++)if(!wall(x,y-s))return -1;return y}return -1};
  for(let ty=0;ty<A.h;ty++)for(let tx=0;tx<A.w;tx++){const n=name(tx,ty);if(n!=='earth_wall'&&n!=='rat_hole')continue;
    const bx=tx*T,by=ty*T;
    if(n==='rat_hole'){const f=footAt(bx+8,by+4,by+22);if(f<0)continue;const hy=f-15; // the hole sits on the foot of the face
      // Remember where the dark mouth was drawn, so Old Gnawbone's rats can climb out of it (v0.157, js/anim.js emergeClip).
      A.holes.forEach(o=>{if(o.tx===tx&&o.ty===ty){o.mx=bx+4;o.my=hy+8;o.mw=8;o.f=f}});
      // ED1b (audit: the holes read as square vents): a round burrow. An arched mouth (narrow top, widening to the floor),
      // dark all through but a shade lighter at the bottom where the tunnel floor runs in, a lit earth lip round the arch
      // (light from the top left), and a fan of dug-out dirt spilling onto the floor. Refs: "pixel rat hole", "video game burrow".
      const cx=bx+8,HW=[2,3,4,4,5,5,5,5]; // half-width of the mouth per row, top (hy+8) to the floor (f)
      HW.forEach((w,r)=>{const y=hy+8+r;R(cx-w-1,y,w*2+2,1,AP.out);R(cx-w,y,w*2,1,r<5?'#050404':'#120e0b')});R(cx-2,hy+7,4,1,AP.out);
      HW.forEach((w,r)=>{if(r<4){R(cx-w-2,hy+8+r,1,1,r<2?AP.earthFace:'#4a3b2b');R(cx+w+1,hy+8+r,1,1,AP.earthFace2)}});R(cx-2,hy+6,4,1,AP.earthFace); // the lip
      R(cx-1,hy+13,2,1,AP.boneDk);R(cx+1,hy+13,1,1,AP.bone); // a gnawed bone just inside
      R(bx+2,f+1,12,1,AP.caveHi);R(bx+3,f+2,10,1,AP.cave[2]);R(bx+5,f+3,6,1,AP.caveHi);R(bx+3,f+1,2,1,'#5a4a38');R(bx+10,f+2,1,1,AP.pebble||AP.caveDk);continue} // loose dirt kicked out onto the floor
    if(t2)continue;
    // a stone stuck in the soil
    if(ah(tx,ty,13)<0.5){const x=bx+2+Math.floor(ah(tx,ty,14)*11),f=footAt(x,by,by+22);if(f>=0&&footAt(x+2,f-1,f+3)===f){R(x,f-6,3,2,AP.out);R(x,f-6,2,1,AP.stoneDk);R(x+1,f-5,1,1,AP.stoneDk2)}}
    // roots: one or two hanging out of the face, a few with a pale tip, the odd one reaching the floor
    const nr=1+Math.floor(ah(tx,ty,15)*2);for(let i=0;i<nr;i++){const x=bx+1+Math.floor(ah(tx,ty,16+i)*14),f=footAt(x,by,by+22);if(f<0)continue;
      const len=3+Math.floor(ah(tx,ty,18+i)*8),top=f-EARTH_FACE+2;for(let s=0;s<len;s++)R(x+(s>len/2&&i%2?1:0),top+s,1,1,s<len-1?AP.root:AP.rootHi)}
    // pale mushrooms in the damp at the foot
    if(ah(tx,ty,20)<0.4){const x=bx+1+Math.floor(ah(tx,ty,21)*11),f=footAt(x,by,by+22);if(f>=0&&!wall(x+3,f+2)){R(x,f+2,2,1,AP.fungus);R(x,f+3,1,1,AP.fungusDk);R(x+3,f+3,1,1,AP.fungus)}}}
  if(t2)if(!boar4On(A))tun2Dress(A,R,wall);
}
// A heap of dug-out dirt, kicked out of a burrow.
function drawDirtPile(R,bx,by,r){
  R(bx+1,by+12,14,3,'rgba(0,0,0,0.35)');
  for(let y=-5;y<=4;y++)for(let x=-7;x<=7;x++){const d=x*x/49+(y+1)*(y+1)/25;if(d>1)continue;R(bx+8+x,by+10+y,1,1,d>0.8?AP.out:(x+y<-2?'#5a4836':(d>0.5?'#3e3226':'#4a3c2c')))}
  R(bx+5+Math.floor(r*4),by+8,2,1,AP.pebble);if(r>0.5)R(bx+10,by+11,1,1,AP.boneDk);
}
// The old plank bridge on the north road: boards across the creek, a rail on each side.
function drawBridge(R,bx,by,topEnd,botEnd,lEdge=true,rEdge=true){
  R(bx,by,16,16,AP.plankDk);
  // Old planks, the odd one a shade off (v0.190, owner: no missing planks, the gaps looked broken and weird).
  // ED1b (Dec 18): a bridge two tiles wide is one deck, so each board's shade is rolled once for the whole width (from the
  // left tile) and the dark outline and end posts go only on its outer sides; drawn per tile they met in a black seam.
  const hx=lEdge?bx:bx-16;
  for(let y=0;y<16;y+=3){const r=ah(hx,by+y,61);
    R(bx,by+y,16,2,r>0.8?'#5e4632':AP.plank);R(bx,by+y,16,1,AP.plankHi);R(bx+5+((y/3)%2)*6,by+y,1,2,AP.plankDk)}
  // ED1c (owner, Dec 18: "little handrails so that you don't fall off"): a low rail on posts down each long side. In 3/4 view
  // a rail running up the screen sits 4 px above the deck edge it stands on, so each tile draws its stretch of rail from
  // by-4 to by+11 (the tiles join into one run), a post cap where each tile's stretch starts, and at the south end the last
  // post's front face down to the deck's bottom row. Nothing goes past the deck's sides or its bottom end (no overhang).
  const rail=(x,o)=>{ // x = the rail's outer column, o = which way is inward (+1 left rail, -1 right rail)
    R(x,by-4,1,16,AP.out);R(x+o,by-4,1,16,o>0?AP.woodHi:AP.wood);R(x+2*o,by-4,1,16,o>0?AP.wood:AP.woodHi);R(x+3*o,by-4,1,16,AP.out);
    R(x+4*o,by-4,1,16,AP.plankDk); // the rail's shadow on the boards
    const cx=o>0?x:x-3;R(cx,by-5,4,4,AP.out);R(cx+1,by-4,2,1,AP.plankHi);R(cx+1,by-3,2,1,AP.woodHi); // post cap, standing a pixel proud
    if(topEnd&&o>0)R(cx+1,by-4,1,1,AP.moss);
    if(botEnd){R(cx,by+11,4,5,AP.out);R(cx+1,by+11,2,4,AP.wood);R(cx+1,by+11,1,4,AP.woodHi);R(cx+1,by+11,2,1,AP.plankHi);
      if(o<0)R(cx+1,by+14,2,1,AP.moss)}}; // the south posts' front faces, feet on the deck's last row
  if(lEdge)rail(bx,1);if(rEdge)rail(bx+15,-1);
}
function drawRubble(R,bx,by,r,area){
  opPic(R,'stones',bx,by,OP_TAKE.stones==='M'?stoneLook(area,r):'');
}
function drawFence(R,bx,by,l,rt,up,dn,grate,tx,ty){if(OLD3){o3Fence(R,bx,by,l,rt,up,dn,grate,tx,ty);return}
  // Iron fence: spear-topped bars joined by two rails; runs up and down the screen show as a post column.
  // Fences join (owner, Nov 20): bars only stand where the rails are, so a run never sticks out past a turn or an end,
  // and every corner or end gets one thick post with a cap that both runs meet. Old fences sag: here and there a bar is
  // bent, snapped off or missing, a spear tip leans, the top rail dips (fence rules in area-rules.md).
  if(grate){
    // Where the creek runs out under the fence: the fence keeps standing in the water (same line as the fence around it),
    // its bars go down into the stream, and the water ripples where it flows past them (v0.30; the old flat grate looked knocked over).
    if(up||dn){R(bx+6,by,4,16,AP.out);R(bx+7,by,1,16,AP.ironHi);R(bx+8,by,1,16,AP.iron);
      [1,9].forEach(y=>{R(bx+5,by+y,6,5,AP.out);R(bx+6,by+y+1,1,3,AP.ironHi);R(bx+6,by+y,1,1,AP.ironTip)});
      [2,7,12].forEach(y=>{R(bx+1,y+by,4,1,AP.waterHi);if(!WATER2){R(bx+4,y+by+1,2,1,AP.glint);R(bx+10,y+by+1,2,1,AP.glint)}R(bx+11,y+by+2,4,1,AP.waterHi)})}
    else{R(bx,by+5,16,1,AP.out);R(bx,by+6,16,1,AP.ironHi);[2,7,12].forEach(x=>{R(bx+x,by+2,2,11,AP.out);R(bx+x,by+3,1,9,AP.ironHi);R(bx+x,by+1,2,1,AP.ironTip);R(bx+x-1,by+12,4,1,AP.waterHi)})}
    return}
  const h=ah(tx,ty,90),h2=ah(tx,ty,91),horiz=l||rt||!(up||dn),vert=up||dn,mid=l&&rt&&!vert;
  // A corner or an end (anything but a straight run) gets the thick post.
  const post=!(l&&rt&&!vert)&&!(up&&dn&&!l&&!rt);
  if(horiz){
    const x0=l?0:7,x1=rt?16:9,w=x1-x0,sag=mid&&h2<0.08;
    // Rails: the top one dips a pixel in the middle on a sagging panel.
    if(sag){R(bx,by+5,5,1,AP.out);R(bx,by+6,5,1,AP.ironHi);R(bx+5,by+6,6,1,AP.out);R(bx+5,by+7,6,1,AP.ironHi);R(bx+11,by+5,5,1,AP.out);R(bx+11,by+6,5,1,AP.ironHi)}
    else{R(bx+x0,by+5,w,1,AP.out);R(bx+x0,by+6,w,1,AP.ironHi)}
    R(bx+x0,by+10,w,1,AP.out);R(bx+x0,by+11,w,1,AP.ironHi);
    // Which bar (if any) is damaged on this panel: 0 bent, 1 snapped off short, 2 gone.
    const bad=mid&&h<0.26?Math.floor(ah(tx,ty,92)*3):-1,badX=[2,7,12][Math.floor(ah(tx,ty,93)*3)];
    [2,7,12].forEach(x=>{
      if(x<x0-1||x>x1-1)return; // no bar out past the end of the rails
      if(post&&x===7)return; // the thick post stands here
      if(x===badX&&bad===2)return;
      if(x===badX&&bad===1){R(bx+x,by+8,2,6,AP.out);R(bx+x,by+9,1,4,AP.ironHi);R(bx+x+1,by+8,1,1,AP.ironHi);return} // snapped, jagged top
      if(x===badX&&bad===0){const d=ah(tx,ty,94)<0.5?-1:1; // bent: straight below the top rail, kinked over above it
        R(bx+x,by+6,2,8,AP.out);R(bx+x,by+7,1,6,AP.ironHi);R(bx+x+d,by+3,2,4,AP.out);R(bx+x+d+(d>0?0:0),by+4,1,2,AP.ironHi);R(bx+x+2*d,by+2,2,1,AP.out);R(bx+x+2*d,by+1,2,1,AP.ironTip);return}
      const lean=mid&&ah(tx,ty,95+x)<0.1?(h<0.5?-1:1):0; // a spear tip knocked a pixel off true
      R(bx+x,by+2,2,12,AP.out);R(bx+x,by+3,1,10,AP.ironHi);R(bx+x+lean,by+1,2,1,AP.ironTip)});
    R(bx+x0,by+14,w,1,'rgba(0,0,0,0.3)');
    if(mid&&ah(tx,ty,96)<0.35){const rx=bx+1+Math.floor(ah(tx,ty,97)*12);R(rx,by+6,2,1,'#6a4636');R(rx+1,by+7,1,2,'#4a3028')} // rust running down from a rail (v0.49)
    if(mid&&ah(tx,ty,98)<0.12){R(bx+3,by+12,4,2,'#3e4a30');R(bx+4,by+11,1,1,'#3e4a30')}}
  if(vert){
    const top=up?0:5,bot=dn?16:13;
    R(bx+6,by+top,4,bot-top,AP.out);R(bx+7,by+top,1,bot-top,AP.ironHi);R(bx+8,by+top,1,bot-top,AP.iron);
    const tipLean=up&&dn&&h<0.12?(h2<0.5?-1:1):0;
    [1,9].forEach((y,i)=>{if(post&&i===0&&!up)return;const lx=i===0?tipLean:0;R(bx+5+lx,by+y,6,5,AP.out);R(bx+6+lx,by+y+1,1,3,AP.ironHi);R(bx+6+lx,by+y,1,1,AP.ironTip)});
    if(up&&dn&&ah(tx,ty,96)<0.3)R(bx+8,by+4+Math.floor(h2*8),1,3,'#6a4636')} // rust streak on the bar
  if(post){
    // Thick corner/end post with a stone foot and a capped top: both runs meet here, so the turn reads as one joint.
    R(bx+5,by+0,6,15,AP.out);R(bx+6,by+2,3,12,AP.ironHi);R(bx+9,by+2,1,12,AP.iron);R(bx+5,by+1,6,2,AP.out);R(bx+6,by+0,4,1,AP.ironTip);R(bx+7,by-1,2,1,AP.ironTip);
    R(bx+4,by+13,8,3,AP.out);R(bx+5,by+13,6,2,AP.stoneDk);R(bx+5,by+13,6,1,AP.stone);
    if(ah(tx,ty,99)<0.5)R(bx+5,by+14,2,1,AP.moss)}
}
function drawBrokenFence(R,bx,by,l,rt,up,dn,inHoriz,panel){if(OLD3){o3Gap(R,bx,by,l,rt,up,dn,inHoriz,panel);return}
  // A gap where the fence came down (owner, Nov 20: fallen fences make the world feel lived in). Whatever was standing
  // next to it ends in a snapped stub, and the panel lies flat on the ground outside the line where it fell, one bar bent
  // up off it. In a gap two tiles long only one tile holds the panel; the other gets a loose bar, so it never repeats.
  const dk='rgba(0,0,0,0.35)';
  const bar=(x,y,w,h,c)=>R(x,y,w,h,c);
  if(inHoriz){ // gap in a run across the screen: stubs left and right; the panel fell outward, down the screen
    if(l){bar(bx,by+5,2,1,AP.out);bar(bx,by+10,3,1,AP.out);bar(bx,by+11,3,1,AP.ironHi);bar(bx+2,by+7,2,7,AP.out);bar(bx+2,by+8,1,5,AP.ironHi)}
    if(rt){bar(bx+14,by+5,2,1,AP.out);bar(bx+13,by+10,3,1,AP.out);bar(bx+13,by+11,3,1,AP.ironHi);bar(bx+12,by+9,2,5,AP.out);bar(bx+13,by+10,1,3,AP.ironHi)}
    if(panel){ // seen from above it's a short ladder lying on the grass: two rails across, bars running down to their spear tips
      bar(bx+1,by+21,15,1,dk);
      [14,19].forEach(y=>{bar(bx,by+y,16,2,AP.out);bar(bx+1,by+y,14,1,AP.ironHi);bar(bx+2,by+y,4,1,AP.ironTip)});
      [2,6,10,14].forEach(x=>{if(x===10)return;bar(bx+x,by+12,1,10,AP.out);bar(bx+x,by+22,1,1,AP.ironTip)});
      bar(bx+10,by+15,1,4,AP.out);bar(bx+11,by+12,1,3,AP.out);bar(bx+12,by+10,1,2,AP.ironHi);bar(bx+12,by+9,1,1,AP.ironTip)} // the bent bar
    else{bar(bx+3,by+15,9,1,AP.out);bar(bx+4,by+14,8,1,AP.ironHi);bar(bx+11,by+14,1,1,AP.ironTip);bar(bx+3,by+16,9,1,dk)}
    return}
  // Gap in a run up and down the screen: stubs above and below; the panel fell outward (to the left) and lies there,
  // its rails still running up and down, its bars pointing out at their spear tips.
  if(up){bar(bx+6,by,4,5,AP.out);bar(bx+7,by,1,4,AP.ironHi);bar(bx+8,by+4,1,1,AP.ironHi)}
  if(dn){bar(bx+6,by+11,4,5,AP.out);bar(bx+7,by+12,1,4,AP.ironHi);bar(bx+7,by+11,1,1,AP.ironHi)}
  if(panel){
    bar(bx-7,by+15,13,1,dk);
    [3,-2].forEach(x=>{bar(bx+x,by-1,1,16,AP.out);bar(bx+x+1,by,1,14,x===3?AP.iron:AP.ironHi)}); // the two rails
    [1,6,11].forEach((y,i)=>{if(i===1){bar(bx-4,by+y,8,1,AP.out);bar(bx-6,by+y-1,2,1,AP.out);bar(bx-7,by+y-2,1,1,AP.ironTip);return} // bent
      bar(bx-7,by+y,12,1,AP.out);bar(bx-6,by+y,10,1,AP.ironHi);bar(bx-8,by+y,1,1,AP.ironTip)})}
  else{bar(bx-4,by+8,10,1,AP.out);bar(bx-3,by+7,9,1,AP.ironHi);bar(bx-5,by+8,1,1,AP.ironTip);bar(bx-4,by+9,10,1,dk)}
}
function drawSunkPanel(R,x,y){if(OLD3){o3Pic(R,x,y,'fsunk');return}
  // A fence panel that fell into the creek: it lies askew, one rail and the tops of its bars above the water, the rest
  // gone under; the current laps across it.
  const S=(a,b,w,h,c)=>R(x+a,y+b,w,h,c);
  for(let i=-1;i<15;i++){const yy=3+Math.floor(i/3);S(i,yy,1,2,AP.out);S(i,yy,1,1,AP.ironHi)} // top rail, slanting down to the right
  [0,4,8,12].forEach((bx,i)=>{const top=4+Math.floor(bx/3),len=i===2?3:7;S(bx,top,2,len,AP.out);S(bx,top,1,len-1,AP.ironHi);if(i!==2)S(bx,top+len,2,1,AP.ironTip)});
  for(let i=0;i<10;i++)S(i,10+Math.floor(i/3),1,1,AP.out); // the second rail just breaking the surface
  S(-2,8,3,1,AP.waterHi);S(5,10,3,1,AP.waterHi);S(9,13,5,1,AP.waterHi);S(2,14,3,1,AP.waterHi);S(14,9,2,1,AP.glint);S(-1,2,2,1,AP.glint)}
/* ---------- Ruined Chapel (v0.62): low stone walls and cloister columns ----------
   A low wall seen from the 3/4 view: its top (light capstones) and, where nothing walls it in to the south, its front face in
   running-bond courses. East-west runs fill the tile; north-south runs are narrower so the turns meet at a square corner (a
   post). Ivy hangs off the top here and there, moss on the caps, a dark line and shadow at the foot. Recipe in area-rules.md. */
// Palisade (v0.64, the Town 1 wall at the crossroads): sharpened logs side by side, each a little different in height and
// lean, lashed with a rail, earth banked at the foot. Joins with its neighbours so a run reads as one wall.
function drawPalisade(R,bx,by,l,rt,tx,ty){
  for(let i=0;i<4;i++){const x=bx+i*4,h=22+Math.floor(ah(tx*4+i,ty,150)*6),top=by+14-h;
    R(x,top+2,4,h,AP.out);R(x+1,top+3,2,h-3,AP.wood);R(x+1,top+3,1,h-3,AP.woodHi);R(x+1,top+1,2,2,AP.out);R(x+1,top+2,2,1,AP.woodDk); // log with a point
    if(ah(tx*4+i,ty,151)<0.3)R(x+1,top+8+Math.floor(ah(tx,ty,152)*6),2,1,AP.woodDk)} // a knot
  R(bx-(l?0:1),by+1,16+(l?0:1)+(rt?0:1),3,AP.out);R(bx,by+2,16,1,AP.rut); // the rail
  R(bx,by+12,16,3,AP.dirt);R(bx,by+12,16,1,AP.dirtHi);if(ah(tx,ty,153)<0.5)R(bx+3+Math.floor(ah(tx,ty,154)*8),by+11,3,1,AP.moss)}
// Paddock fence (Town 1 draft 2, the wizard's horses): split-rail fence, two weathered rails on a post per tile. A run across
// the screen shows both rails side on; a run up and down the screen shows the rails from above as a narrow strip with
// its posts. Rails butt into the palisade where the paddock meets the town wall.
function drawRailFence(R,g,bx,by,l,rt,up,dn,tx,ty){
  const post=(x,y,h)=>{R(x-1,y-1,4,h+2,AP.out);R(x,y,2,h,AP.wood);R(x,y,1,h,AP.woodHi);R(x,y,2,1,AP.plankHi)};
  const hz=l||rt||!(up||dn),lean=ah(tx,ty,160)<0.25?1:0;
  if(up||dn){const y0=up?by-3:by+1,y1=dn?by+16:by+12;g.fillStyle='rgba(0,0,0,0.3)';g.fillRect(bx+10,y0+2,2,y1-y0);
    R(bx+5,y0,6,y1-y0,AP.out);R(bx+6,y0,1,y1-y0,AP.plankHi);R(bx+7,y0,2,y1-y0,AP.plank);R(bx+9,y0,1,y1-y0,AP.plankDk)}
  if(hz){const x0=l?bx:bx+5,x1=rt?bx+16:bx+11;g.fillStyle='rgba(0,0,0,0.3)';g.fillRect(x0,by+13,x1-x0,2);
    [3,8].forEach((y,i)=>{const yy=by+y+(i===0?0:lean);R(x0,yy-1,x1-x0,4,AP.out);R(x0,yy,x1-x0,2,AP.plank);R(x0,yy,x1-x0,1,AP.plankHi);
      if(ah(tx,ty,161+i)<0.4)R(x0+3+Math.floor(ah(tx,ty,163+i)*8),yy+1,2,1,AP.plankDk)})} // a knot or split in the rail
  post(bx+7,by,13);
  if(ah(tx,ty,165)<0.35)R(bx+3,by+13,3,1,AP.moss)}
// Paddock gate (v0.190, owner: the horses looked stuck with no way in or out): a farm gate in the paddock's front fence,
// shut. What makes it read (refs: pixel farm gate, video game fence gate): a stout hinge post at its outer end, a frame of
// two rails with upright stiles, a diagonal brace (the Z of a farm gate), and an iron latch where the two leaves meet.
// A two-tile gate is two leaves meeting in the middle; a one-tile gate is one leaf.
function drawRailGate(R,g,bx,by,l,rt,tx,ty){
  g.fillStyle='rgba(0,0,0,0.3)';g.fillRect(bx,by+13,16,2);
  const hingeLeft=!l; // the hinge is on the side away from the other leaf
  [2,9].forEach(y=>{R(bx,by+y-1,16,4,AP.out);R(bx,by+y,16,2,AP.plankHi);R(bx,by+y+1,16,1,AP.plank)}); // top and bottom rails
  [1,14].forEach(x=>{R(bx+x-1,by+1,3,12,AP.out);R(bx+x,by+2,1,10,AP.plankHi)}); // stiles at both ends of the leaf
  for(let k=0;k<9;k++){const x=hingeLeft?bx+2+k:bx+13-k,y=by+10-k*0.8|0;R(x,y,2,2,AP.out);R(x,y,1,1,AP.plank)} // the brace, low at the hinge
  const hx=hingeLeft?bx:bx+14;R(hx-1,by-2,4,16,AP.out);R(hx,by-1,2,14,AP.wood);R(hx,by-1,1,14,AP.woodHi);R(hx,by-1,2,1,AP.plankHi); // hinge post
  R(hingeLeft?bx+2:bx+11,by+3,3,1,AP.iron);R(hingeLeft?bx+2:bx+11,by+10,3,1,AP.iron); // hinge straps
  if(!rt&&l||rt&&!l){} // two-leaf gate: the latch sits where they meet
  if(l){R(bx,by+5,2,3,AP.out);R(bx,by+6,1,1,AP.ironHi)} // latch on the meeting edge
}
function drawStoneWall(R,g,bx,by,n,s,e,w,tx,ty,A){
  const hz=e||w||!(n||s),L=w?bx:bx+3,Rx=e?bx+16:bx+13,brick=(x0,y0,ww,hh)=>{R(x0,y0,ww,hh,AP.cst);for(let yy=0;yy<hh;yy+=4){R(x0,y0+yy+3,ww,1,AP.cstMor);const off=((ty*4+yy)/4)%2?4:0;for(let xx=x0+((x0+off)%8?8-((x0+off)%8):0);xx<x0+ww;xx+=8)R(xx,y0+yy,1,3,AP.cstMor)}};
  const top=(x0,y0,ww,hh)=>{R(x0-1,y0-1,ww+2,hh+1,AP.out);R(x0,y0,ww,hh,AP.cstHi);R(x0,y0,ww,1,'#9a9aa4');for(let xx=x0+5+Math.floor(ah(tx,ty,61)*3);xx<x0+ww-1;xx+=6+Math.floor(ah(xx,ty,62)*3))R(xx,y0+1,1,hh-1,AP.cstMor);
    if(ah(tx,ty,63)<0.35)R(x0+2+Math.floor(ah(tx,ty,64)*(ww-6)),y0+1,3,2,AP.moss)};
  if(hz){g.fillStyle='rgba(0,0,0,0.3)';g.fillRect(L,by+15,Rx-L,3);brick(L,by+6,Rx-L,9);R(L,by+14,Rx-L,1,AP.cstDk);R(L,by+15,Rx-L,1,AP.out)}
  if(n||s){const y0=n?by-1:by-1,y1=s?by+16:by+6;if(!s){g.fillStyle='rgba(0,0,0,0.3)';g.fillRect(bx+3,by+15,10,3);brick(bx+3,by+6,10,9);R(bx+3,by+14,10,1,AP.cstDk);R(bx+3,by+15,10,1,AP.out)}
    R(bx+2,y0,12,y1-y0,AP.out);R(bx+3,y0,10,y1-y0,AP.cst);R(bx+3,y0,2,y1-y0,AP.cstHi);R(bx+12,y0,1,y1-y0,AP.cstDk);for(let yy=y0+4+Math.floor(ah(tx,ty,65)*3);yy<y1-1;yy+=6)R(bx+3,yy,10,1,AP.cstMor);
    if(ah(tx,ty,66)<0.3)R(bx+5,by+4,3,3,AP.moss)}
  if(hz)top(L,by-1,Rx-L,7);
  // Ivy hanging off the top over the face, in clumps.
  if(hz&&ah(tx,ty,67)<0.4&&!chap3Bare(A,tx,ty)){const ix=L+2+Math.floor(ah(tx,ty,68)*(Rx-L-6));for(let k=0;k<4;k++){const h=3+Math.floor(ah(tx+k,ty,69)*6);R(ix+k,by+4,1,h,k%2?AP.ivy:AP.ivyHi);R(ix+k,by+4+h,1,1,AP.out)}R(ix-1,by+3,6,2,AP.ivy)}
}
// A cloister column: base, shaft lit from the left, capital. About one in four has broken off partway, its top jagged.
function drawColumn(R,g,bx,by,r){
  g.fillStyle='rgba(0,0,0,0.35)';g.beginPath();g.ellipse(bx+9,by+14,6,2,0,0,7);g.fill();
  const broke=r<0.25,top=broke?by-2-Math.floor(r*16):by-16;
  R(bx+3,by+10,10,5,AP.out);R(bx+4,by+11,8,3,AP.cst);R(bx+4,by+11,8,1,AP.cstHi);
  R(bx+4,top,8,by+11-top,AP.out);R(bx+5,top,6,by+11-top,AP.cst);R(bx+5,top,2,by+11-top,AP.cstHi);R(bx+10,top,1,by+11-top,AP.cstDk);
  if(broke){R(bx+5,top,2,1,AP.out);R(bx+8,top+1,3,1,AP.out);R(bx+7,top-1,1,1,AP.cstHi);R(bx+12,by+13,2,1,AP.cstDk);R(bx+13,by+12,1,1,AP.cst)} // chips at its foot
  else{R(bx+2,top-3,12,4,AP.out);R(bx+3,top-2,10,2,AP.cstHi);R(bx+3,top,10,1,AP.cstDk)}
  if(r>0.6){R(bx+5,by+2,1,6,AP.ivy);R(bx+6,by+4,1,4,AP.ivyHi);R(bx+5,by+1,2,1,AP.ivyHi)}
}
/* ---------- Dungeon 1 (v0.63): pews, bone niches, ember pits; altar, stained glass, refectory table, cage, bell mould ----------
   Shapes that make each one read (references first, recipes in area-rules.md): a pew is a long low bench with a tall back
   and carved end posts, in rows; a bone niche is an arched hole in the wall with a skull on the shelf; an ember pit is a
   stone-rimmed hole of glowing coals. */
function drawPew(R,g,bx,by,l,rt,r){
  g.fillStyle='rgba(0,0,0,0.3)';g.fillRect(bx,by+13,16,2);
  const x0=bx+(l?0:2),x1=bx+(rt?16:14),w=x1-x0;
  R(x0,by+1,w,6,AP.out);R(x0,by+2,w,4,AP.pew);R(x0,by+2,w,1,AP.pewHi);R(x0,by+5,w,1,AP.pewDk); // the tall back rail
  R(x0,by+7,w,6,AP.out);R(x0,by+8,w,3,AP.pewHi);R(x0,by+11,w,1,AP.pewDk); // the seat
  if(!l){R(bx+1,by-1,3,15,AP.out);R(bx+2,by,1,13,AP.pewHi);R(bx+1,by-2,3,2,AP.out);R(bx+2,by-2,1,1,AP.pew)} // carved end post
  if(!rt){R(bx+12,by-1,3,15,AP.out);R(bx+13,by,1,13,AP.pew);R(bx+12,by-2,3,2,AP.out);R(bx+13,by-2,1,1,AP.pewDk)}
  if(r<0.25)R(x0+4+Math.floor(r*20),by+8,3,2,'#3a3238'); // a hymnal left on the seat
  if(r>0.85)R(x0+2,by+3,4,1,'#2a1e16'); // a crack in the back
}
// Burial vault wall (v0.91; owner: the bones in the niches didn't read, make it a tomb). What makes it read: rows of pale sealed
// slabs set in the wall like a mausoleum, each with a small bronze name plaque and corner bolts; the odd slab cracked, one
// broken open with a skull looking out, one with its plaque gone. A wall facing the room shows two rows of slabs over the whole
// tile (taller than plain wall, like a carved vault panel); side walls stay plain (a 3/4 view shows only their tops).
function vaultSlot(R,x,y,w,h,q,q2,bare){
  R(x,y,w,h,AP.out);
  if(q<0.13){R(x+1,y+1,w-2,h-2,'#08070b');R(x+1,y+h-2,w-2,1,'#1a1720'); // broken open: dark inside, rubble on the sill
    if(w>8&&!bare){R(x+3,y+h-4,4,3,AP.bone);R(x+3,y+h-4,4,1,'#d8d0c0');R(x+4,y+h-3,1,1,AP.out);R(x+6,y+h-3,1,1,AP.out)} // a skull looking out
    R(x+w-4,y+1,3,2,'#6a6470');R(x+w-3,y+3,2,1,'#6a6470');return} // a jagged piece of slab still in the frame
  R(x+1,y+1,w-2,h-2,'#77717d');R(x+1,y+1,w-2,1,'#958f9b');R(x+1,y+h-2,w-2,1,'#5e5864');
  R(x+1,y+1,1,1,AP.mortar);R(x+w-2,y+1,1,1,AP.mortar);R(x+1,y+h-2,1,1,AP.mortar);R(x+w-2,y+h-2,1,1,AP.mortar); // corner bolts
  const px=x+(w>>1)-2,py=y+(h>>1)-1;
  if(q<0.25){R(px,py+1,1,1,AP.mortar);R(px+3,py+1,1,1,AP.mortar)} // plaque gone, its bolt holes left
  else if(w>8){R(px,py,4,2,AP.bell);R(px,py,4,1,AP.bellHi)}else R(px+1,py,2,2,AP.bell)
  if(q>0.86){R(x+3,y+1,1,1,AP.out);R(x+4,y+2,1,1,AP.out);R(x+5,y+3,1,1,AP.out);R(x+6,y+3,1,1,AP.out)} // cracked
  if(q2<0.15)R(x+w-4,y+h-2,2,1,AP.moss)}
function drawNiche(R,bx,by,face,r,side,tx,ty,bare){ // bare (the crypt, ED1c owner Dec 18: no skulls in the walls): broken slots stay empty holes
  if(face){
    R(bx,by,16,16,AP.stoneDk2);R(bx,by,16,1,AP.stone);R(bx,by+1,16,1,AP.out); // carved lintel along the top
    vaultSlot(R,bx+1,by+2,15,7,ah(tx,ty,301),ah(tx,ty,302),bare);vaultSlot(R,bx+1,by+8,15,7,ah(tx,ty,303),ah(tx,ty,304),bare);
    R(bx,by+15,16,1,AP.out);return}
  drawRock(R,bx,by,false,false,r)} // a side wall shows only its top in 3/4, so a niche there stays plain wall
function drawEmberPit(R,bx,by,n,s,w,e,tx,ty){
  R(bx,by,16,16,AP.pit);
  for(let i=0;i<14;i++){const x=bx+Math.floor(ah(tx,ty,200+i)*15),y=by+Math.floor(ah(tx,ty,220+i)*15),q=ah(tx,ty,240+i);R(x,y,2,1,q<0.35?AP.coal:q<0.7?AP.emb:q<0.85?'#c4471f':AP.embHi)}
  const rim=(x,y,ww,hh)=>{R(x,y,ww,hh,AP.stoneDk2);R(x,y,ww,1,AP.stone)};
  if(!n)rim(bx,by,16,3);if(!w)rim(bx,by,3,16);if(!e){R(bx+13,by,3,16,AP.stoneDk2);R(bx+13,by,1,16,AP.stoneDk)}if(!s){R(bx,by+13,16,3,AP.stoneDk);R(bx,by+15,16,1,AP.out)}
}
// Objects (drawObj): the altar, a stained-glass window, a refectory table, the cage with its monk, the bell mould.
function drawDungeonProp(g,R,o,X,Y,W,H,shadow){const k=o.kind;
  if(k==='altar'){
    // A stone altar under the cult's red cloth: thick slab top, the cloth hanging down the front with a black sigil, candles on top.
    shadow(X+2,Y+H-2,W,4);R(X-1,Y-7,W+2,H+7,AP.out);R(X,Y-6,W,5,AP.cstHi);R(X,Y-6,W,1,'#a8a8b2');R(X,Y-1,W,H+1,AP.cst);R(X,Y-1,3,H+1,AP.cstDk);R(X+W-3,Y-1,3,H+1,AP.cstDk);
    R(X+6,Y-6,W-12,2,AP.red);R(X+6,Y-4,W-12,H+2,AP.red);R(X+6,Y-4,W-12,1,AP.redHi);for(let i=X+8;i<X+W-8;i+=4)R(i,Y+H-3,2,1,AP.redDk); // the cloth and its frayed hem
    const cx=X+W/2;R(cx-3,Y+2,6,1,AP.out);R(cx-1,Y,2,6,AP.out);R(cx-4,Y+4,2,1,AP.out);R(cx+2,Y+4,2,1,AP.out); // the sigil
    [6,W-7].forEach(dx=>{R(X+dx-1,Y-10,3,5,AP.out);R(X+dx,Y-9,1,4,'#e8e0c8')}); // two fat candles (their flames are live)
    R(X+W/2-5,Y-8,10,2,AP.out);R(X+W/2-4,Y-8,8,1,AP.bellHi); // a gold bowl
    return true}
  if(k==='window'){
    // Stained glass in the wall: a tall pointed arch, leaded panes of red, blue, gold and green, a stone frame.
    const x=X+3,y=Y-10;R(x-1,y,12,22,AP.out);R(x,y+3,10,18,AP.cstDk);R(x+1,y+1,8,2,AP.cstDk);R(x+3,y,4,1,AP.cstDk);
    const P=[AP.glassR,AP.glassB,AP.glassG,AP.glassV];for(let j=0;j<6;j++)for(let i=0;i<2;i++){const c=P[(i+j*3+o.x)%4];R(x+2+i*3,y+3+j*3,3,3,c);R(x+2+i*3,y+3+j*3,1,1,shiftCol(c,[40,40,30]))}
    R(x+3,y+1,3,2,AP.glassG);R(x+5,y+3,1,18,AP.lead);R(x+2,y+9,6,1,AP.lead);R(x+2,y+15,6,1,AP.lead);R(x+1,y+20,8,1,AP.cstHi);
    return true}
  if(k==='table'){
    // A long refectory table: plank top, trestle legs, an open book, wooden bowls and a guttered candle stub.
    shadow(X+2,Y+12,W-2,3);R(X,Y+2,W,6,AP.out);R(X+1,Y+3,W-2,4,AP.plank);R(X+1,Y+3,W-2,1,AP.plankHi);for(let i=X+12;i<X+W-4;i+=12)R(i,Y+3,1,4,AP.plankDk);
    R(X+3,Y+7,3,7,AP.out);R(X+4,Y+7,1,6,AP.plankDk);R(X+W-6,Y+7,3,7,AP.out);R(X+W-5,Y+7,1,6,AP.plankDk);
    R(X+8,Y,8,4,AP.out);R(X+9,Y+1,3,2,'#d8d0b8');R(X+12,Y+1,3,2,'#c8c0a8');R(X+12,Y+1,1,2,AP.out); // an open book
    R(X+22,Y+1,6,3,AP.out);R(X+23,Y+1,4,1,AP.woodHi);R(X+32,Y+1,6,3,AP.out);R(X+33,Y+1,4,1,AP.woodHi); // bowls
    R(X+W-8,Y-1,2,4,'#d8d0b8');return true}
  if(k==='cage'){
    // An iron cage with a starved monk inside, hunched in his brown habit; bars in front, a hoop on top, a chain up into the dark.
    shadow(X+2,Y+H-3,W-2,4);const x0=X+4,x1=X+W-4,y0=Y-4,y1=Y+H-2;
    R(x0-1,y1-1,x1-x0+2,3,AP.out);R(x0,y1,x1-x0,1,AP.ironHi); // floor bar
    R(x0+7,y1-12,10,12,AP.out);R(x0+8,y1-11,8,11,'#5a4030');R(x0+8,y1-11,3,11,'#6e5038');R(x0+10,y1-15,5,5,AP.out);R(x0+11,y1-14,3,3,'#c8a888');R(x0+11,y1-14,3,1,'#5a4030'); // the monk
    for(let x=x0;x<=x1;x+=4){R(x,y0,1,y1-y0,AP.ironHi);R(x+1,y0,1,y1-y0,AP.out)}R(x0,y0,x1-x0+1,2,AP.ironHi);R(x0,y0+2,x1-x0+1,1,AP.out);
    R(X+W/2-1,y0-14,2,14,AP.iron);R(X+W/2-3,y0-3,6,2,AP.ironHi);return true}
  if(k==='bell_mold'){
    // The cult's new bell: a half-cast bell shape in a clay mould, sunk in a casting pit still hot along its seam.
    const cx=X+W/2,cy=Y+H-6;g.fillStyle='#120c0a';g.beginPath();g.ellipse(cx,cy,15,6,0,0,7);g.fill();
    for(let j=0;j<16;j++){const hw=4+Math.floor(j*j/30);R(cx-hw-1,cy-18+j,hw*2+2,1,AP.out);R(cx-hw,cy-18+j,hw*2,1,j<3?AP.clayHi:AP.clay);R(cx-hw,cy-18+j,2,1,AP.clayHi);R(cx+hw-2,cy-18+j,2,1,AP.clayDk)}
    R(cx-12,cy-3,24,2,AP.out);R(cx-11,cy-3,22,1,AP.emb);R(cx-6,cy-3,4,1,AP.embHi);R(cx-2,cy-21,4,3,AP.out);R(cx-1,cy-20,2,2,AP.clayDk); // hot seam, the pour hole
    R(X+W-4,Y+H-4,5,3,AP.out);R(X+W-3,Y+H-4,3,1,AP.ironHi);return true} // tongs left by the pit
  return false}
// Crypt props (v0.89, crypt rework). Recipes in docs/area-rules.md ("Crypt"). Shapes that make each read at game size:
// a bone = a thin shaft with a knob of two bumps at each end; a skull = a round pale dome, two dark eye holes, a jaw;
// a coffin = a long stone box whose open inside is black; a crowbar = a dark iron bar with a hook at the top.
function cryptBone(R,x,y,l,vert){ // a long bone, knobbed at both ends, with a dark line under it so it lifts off the floor
  if(vert){R(x-1,y+1,3,l-2,AP.out);R(x,y+2,1,l-4,AP.bone);R(x-1,y,1,2,AP.bone);R(x+1,y,1,2,AP.bone);R(x-1,y+l-2,1,2,AP.bone);R(x+1,y+l-2,1,2,AP.bone);R(x,y+1,1,1,'#d8d0c0');return}
  R(x+1,y+1,l-2,1,AP.out);R(x+1,y+2,l-2,1,'rgba(0,0,0,0.35)');R(x+2,y,l-4,1,AP.bone);R(x,y-1,2,1,AP.bone);R(x,y+1,2,1,AP.boneDk);R(x+l-2,y-1,2,1,AP.bone);R(x+l-2,y+1,2,1,AP.boneDk);R(x+1,y,1,1,'#d8d0c0');R(x+l-2,y,1,1,'#d8d0c0')}
function cryptSkull(R,x,y,small){ // 6 x 6 (5 x 5 small): dome, eye holes, jaw
  if(small){R(x-1,y-1,7,6,AP.out);R(x,y,5,3,AP.bone);R(x+1,y,3,1,'#d8d0c0');R(x+1,y+1,1,1,AP.out);R(x+3,y+1,1,1,AP.out);R(x+1,y+3,3,1,AP.boneDk);return}
  R(x-1,y-1,8,8,AP.out);R(x,y,6,4,AP.bone);R(x+1,y,4,1,'#d8d0c0');R(x+1,y+2,2,2,AP.out);R(x+4,y+2,1,2,AP.out);R(x+3,y+3,1,1,AP.boneDk);R(x+1,y+4,4,2,AP.bone);R(x+1,y+5,4,1,AP.boneDk);R(x+2,y+5,1,1,AP.out)}
// Open stone coffins (v0.91 redraw; owner: the lids didn't read and the two open coffins looked alike). The box is the tapered
// coffin shape lying head-left, its open top showing a pale rim, the lit inner face of the far side and a black inside; the lid
// is the same shape, lighter, with its carved cross and a dark edge showing how thick it is. Four versions (crypt rule: every
// repeated prop comes in versions): lid slid off the foot end onto the floor, lid fallen in front and cracked in two, lid shoved
// half off toward the back, lid stood on end against the head.
function coffinCols(L,f,k){k=k||1;for(let t=0;t<L;t++)f(t,Math.round(coffinHW(t,L,2.4,6,2.6)*k))}
function cryptBox(R,X,Y,shadow,inside){ // the open box: 28 px long, head at X+2, middle row Y+7; inside: 0 empty, 1 bones, 2 shroud
  const x0=X+2,cy=Y+7,L=28;shadow(X+2,Y+13,30,3);
  coffinCols(L,(t,h)=>R(x0+t-1,cy-h-1,3,h*2+7,AP.out));
  coffinCols(L,(t,h)=>{const x=x0+t,rim=t<2||t>L-3;R(x,cy-h,1,h*2+1,rim?AP.stoneHi:AP.stone);
    if(!rim&&h>2){R(x,cy-h+1,1,2,AP.stoneDk);R(x,cy-h+3,1,h*2-3,'#0b090d')} // inner face of the far side, then the dark inside
    R(x,cy+h+1,1,3,AP.stoneDk2);R(x,cy+h+1,1,1,AP.stoneDk)}); // the front face
  if(inside===1){cryptSkull(R,x0+4,cy-1,true);cryptBone(R,x0+11,cy+1,9);cryptBone(R,x0+14,cy-1,6)}
  if(inside===2){R(x0+6,cy,14,2,'#8e8a82');R(x0+6,cy,14,1,'#a8a49a');R(x0+19,cy+2,2,2,'#8e8a82');R(x0+10,cy+1,1,1,'#6e6a64')}}
// Anything drawn between LOOSE=true and LOOSE=false is lying on the floor beside its prop (a fallen coffin lid, splinters): it
// shows but never blocks (owner, HB2b: "coffin lids lying on the ground are walk-over").
let LOOSE=false;const loose=f=>{LOOSE=true;try{f()}finally{LOOSE=false}};
function coffinLid(R,x0,cy,L,shear,skip,k){ // the lid lying flat, the same tapered shape; shear tilts it so it sits askew
  const dy=t=>Math.round(t*shear);
  coffinCols(L,(t,h)=>{if(skip&&skip(t))return;R(x0+t-1,cy+dy(t)-h-1,3,h*2+5,AP.out)},k);
  coffinCols(L,(t,h)=>{if(skip&&skip(t))return;const x=x0+t,y=cy+dy(t);R(x,y-h,1,h*2+1,AP.cstHi);R(x,y-h,1,1,'#a8a8b2');R(x,y+h+1,1,2,AP.stoneDk2)},k); // top and thick edge
  for(let t=4;t<L-4;t++)if(!(skip&&skip(t)))R(x0+t,cy+dy(t),1,1,AP.stoneDk); // the cross, lying along the lid
  const c=Math.round(L*0.3);if(!(skip&&skip(c)))R(x0+c,cy+dy(c)-2,1,5,AP.stoneDk)}
// Feast table candles (love pass v0.103): x, wax top, height and lit, from the outer end inward (opt L = outer end on the left).
function feastCandles(o){const X=o.x*T+(o.ox||0),W=o.w*T,L=o.opt!=='R';
  return [[4,7,1],[12,5,1],[20,2,0]].map(([dx,h,lit])=>{const x=L?X+dx:X+W-1-dx;return{x:x,h:h,top:o.y*T+2-h,lit:lit}})}
function drawCryptProp(g,R,o,X,Y,W,H,shadow){const k=o.kind,r=ah(o.x,o.y,90);

  if(k==='coffin'){drawCoffin(R,X,Y,r,o.opt||'stone');return true} // a placed coffin and its version (love pass v0.103)
  if(k==='sarcophagus'){
    // A noble's stone tomb (love pass v0.103; refs: "pixel sarcophagus", medieval tomb effigies): a box carved with three arched
    // panels on a plinth, a thick lid with its edge showing. Versions: knight (his effigy on the lid, hands joined, sword along
    // him, a little dog at his feet), cracked (the lid shoved askew, the dark inside showing, a crack across it), plain (a carved
    // cross and moss).
    const v=o.opt||'plain',lx=v==='cracked'?3:0,E='#a29eaa',Eh='#c0bcc6',Ed='#76727e';
    shadow(X+1,Y+29,32,3);
    R(X,Y+25,32,6,AP.out);R(X+1,Y+26,30,4,AP.stoneDk);R(X+1,Y+26,30,1,AP.stone); // plinth
    R(X+2,Y+13,28,13,AP.out);R(X+3,Y+14,26,11,AP.stoneDk2);R(X+3,Y+14,26,1,AP.stoneDk); // box front
    [5,13,21].forEach(dx=>{R(X+dx,Y+18,6,6,AP.out);R(X+dx+1,Y+17,4,1,AP.out);R(X+dx+1,Y+18,4,6,'#1c1924');R(X+dx+1,Y+18,1,6,AP.stoneDk)}); // arched panels
    if(v==='cracked'){R(X+1,Y+3,6,10,AP.out);R(X+2,Y+4,5,8,'#08070b')} // the open end the lid was shoved off
    R(X+lx,Y+2,32-lx+(lx?2:0),13,AP.out);R(X+lx+1,Y+3,30-lx+(lx?2:0),9,AP.stone);R(X+lx+1,Y+3,30-lx+(lx?2:0),1,AP.stoneHi);R(X+lx+1,Y+12,30-lx+(lx?2:0),2,AP.stoneDk); // lid, its thick edge
    if(v==='plain'){R(X+6,Y+7,20,1,AP.stoneDk2);R(X+10,Y+5,1,5,AP.stoneDk2);R(X+24,Y+11,3,1,AP.moss);R(X+4,Y+20,2,1,AP.moss);return true}
    const ex=X+lx; // the effigy, head at the left on a pillow
    R(ex+3,Y+5,6,6,AP.out);R(ex+4,Y+6,4,4,Ed);R(ex+4,Y+6,4,1,E); // pillow
    R(ex+6,Y+4,7,7,AP.out);R(ex+7,Y+5,5,5,E);R(ex+7,Y+5,5,1,Eh);R(ex+11,Y+6,1,3,Ed); // head
    R(ex+12,Y+4,14,8,AP.out);R(ex+13,Y+5,12,6,E);R(ex+13,Y+5,12,1,Eh);R(ex+13,Y+10,12,1,Ed);R(ex+19,Y+5,1,6,Ed); // body, a belt
    R(ex+15,Y+2,3,4,AP.out);R(ex+16,Y+3,1,2,Eh); // hands joined, pointing up
    R(ex+25,Y+5,4,6,AP.out);R(ex+26,Y+6,2,4,Ed); // feet
    R(ex+28,Y+6,4,5,AP.out);R(ex+29,Y+7,2,3,E);R(ex+29,Y+6,1,1,AP.out); // the little dog curled at his feet
    if(v==='knight'){R(ex+13,Y+8,13,1,'#5e5e6a');R(ex+14,Y+7,1,3,'#5e5e6a');R(ex+13,Y+8,1,1,AP.bell)} // the sword along him, gold pommel
    if(v==='cracked'){[[14,4],[15,5],[16,6],[16,7],[17,8],[18,9],[18,10],[19,11]].forEach(([dx,dy])=>R(ex+dx,Y+dy,1,1,AP.out));R(X+2,Y+12,3,2,AP.stone)} // a crack through him, a chip on the floor
    return true}
  if(k==='bone_wall'){
    // Low crypt wall (ED1c, owner Dec 18: the skull rows "went over the top, keep it simple"; was a bone wall, v0.103). The same
    // dressed stone as the crypt's wall faces: a cap seen from above, courses of blocks down the front, now and then a plain empty
    // niche (owner: "the holes in the walls look pretty good"). Line-up rule: everything stays inside the tile; a run's outline is
    // drawn only at its ends, on the tile's own edge pixel, and the joints follow the world x so a run reads as one wall.
    // 'slump' (kept in the map): a cracked block and a chipped cap, never a lower strip.
    const l=o.nl,rt=o.nr,sl=o.opt==='slump',top=Y-5,xa=X+(l?0:1),xb=X+15-(rt?0:1),iw=xb-xa+1;
    shadow(X,Y+15,16,2);R(X,top,16,Y+14-top+1,AP.out);
    R(xa,Y-4,iw,3,AP.stoneDk);R(xa,Y-4,iw,1,AP.stone); // the cap, lit along its top
    for(let x=xa;x<=xb;x++)if((x+4)%8===0)R(x,Y-3,1,2,AP.mortar);
    R(xa,Y-1,iw,1,AP.out); // the cap's front edge
    R(xa,Y,iw,14,AP.stoneDk2);R(xa,Y,iw,1,AP.stoneDk); // the face (to Y+13)
    for(let c=0;c<3;c++){const cy=Y+1+c*4;R(xa,cy+3,iw,1,AP.mortar);for(let x=xa;x<=xb;x++)if((x+(c%2?0:4))%8===0)R(x,cy,1,3,AP.mortar)}
    const q=ah(o.x,o.y,331);
    if(!sl&&l&&rt&&q<0.4){const nx=X+5;R(nx,Y+2,6,9,AP.out);R(nx+1,Y+3,4,7,'#08070b');R(nx+1,Y+3,1,1,AP.out);R(nx+4,Y+3,1,1,AP.out);R(nx,Y+10,6,1,AP.stoneDk)} // a plain empty niche, arched top, a lit sill
    if(sl){R(X+6,Y-4,4,2,AP.stoneDk2);R(X+6,Y-2,4,1,AP.out); // a chip off the cap
      [[8,0],[8,1],[7,2],[7,3],[8,4],[9,5],[9,6],[8,7],[8,8]].forEach(([dx,dy])=>R(X+dx,Y+dy,1,1,AP.out))} // a crack down the face
    if(q>0.8)R(X+2+Math.floor(q*40)%10,Y+4,2,1,AP.moss);
    R(X,Y+14,16,1,AP.out); // the foot, on the tile's own row
    return true}
  if(k==='carpet'){
    // The King's runner (love pass v0.103, owner: the throne room's floor was bare): a long red carpet from the door to the
    // dais steps, gold border, rotted through in places (the floor shows in the holes), dusty, frayed edges, a fringe at the door end.
    const x0=X+3,w=W-6,y0=Y+1,h=H-5,PA=PAINT_A;
    // Under the finale's flood (owner, Dec 6; was a sunk carpet seen through the water, v0.314): once the sanctum floods the
    // carpet is simply gone, not drawn at all. Only a room that floods is touched; the King's throne room is unchanged.
    if(PA){const flooded=(tx,ty)=>{const c=PA.rows[ty]&&PA.rows[ty][tx];return !!c&&AREA_TILES[c].tags.indexOf('flood')>=0};
      for(let ty=Math.floor(y0/T);ty<=Math.floor((y0+h+2)/T);ty++)for(let tx=Math.floor(x0/T);tx<=Math.floor((x0+w-1)/T);tx++)if(flooded(tx,ty))return true}
    if(RUG2_TAKE&&typeof CRYPTRUG!=='undefined'&&PA&&PA.id==='crypt'&&CRYPTRUG.takes[RUG2_TAKE]){ // RUG2: the King's runner as a picture (tools/cryptrug/draw.py)
      const P=CRYPTRUG.pal,t=CRYPTRUG.takes[RUG2_TAKE];t.rows.forEach((r,y)=>{for(let x=0;x<r.length;x++)if(r[x]!=='.')R(X+t.ox+x,Y+t.oy+y,1,1,P[r[x]])});return true}
    for(let j=0;j<h;j++)for(let i=0;i<w;i++){const n=ah(o.x*40+i,o.y*90+j,92),edge=i===0||i===w-1;
      const hole=(ah((o.x*40+i)>>2,(o.y*90+j)>>2,93)<0.07)&&n<0.8;if(hole)continue; // rotted through
      if(edge&&n<0.25)continue; // frayed edge
      const b=i===2||i===w-3,col=edge?'#2e0e12':b?(n<0.15?'#4a3a1c':'#7a6230'):n<0.18?'#5a3a3a':n>0.9?'#5e1e24':'#4a161c';
      R(x0+i,y0+j,1,1,col)}
    for(let i=0;i<w;i+=2)R(x0+i,y0+h,1,2+((i>>1)&1),'#5a3a2a'); // fringe at the door end
    return true}
  if(k==='smashed_coffin'){
    // Grave robbers: the lid smashed, its head-end piece still on, pieces on the floor, the crowbar left wedged under it.
    cryptBox(R,X,Y,shadow,1);coffinLid(R,X+1,Y+6,11,0.05,t=>t>8+(t&1),0.9);
    loose(()=>[[22,14],[27,15],[17,15]].forEach(([dx,dy],i)=>{R(X+dx-1,Y+dy-1,5-i,3,AP.out);R(X+dx,Y+dy-1,3-i,1,'#a8a8b2');R(X+dx,Y+dy,3-i,1,AP.cstHi)})); // lid pieces
    treeLine(R,X+12,Y+8,X+20,Y-4,3,AP.out);treeLine(R,X+12,Y+8,X+20,Y-4,1,AP.ironTip);R(X+19,Y-6,4,2,AP.out);R(X+20,Y-5,2,1,AP.ironTip);R(X+22,Y-4,1,2,AP.ironTip); // crowbar
    return true}
  if(k==='open_coffin'){
    // The dead got up: four ways the lid ended up (see cryptBox above). Picked from the spot so neighbours differ.
    const v=(o.x*7+o.y*3)%4;
    if(v===3){ // lid stood on end against the head: a tall tapered slab, cross upright, its foot on the floor
      const lx=X-3;LOOSE=true;for(let t=0;t<20;t++){const h=Math.round(coffinHW(t,20)*0.75),y=Y-12+t,sx=lx+Math.round((19-t)*0.15);R(sx-h-1,y-1,h*2+3,3,AP.out)}
      for(let t=0;t<20;t++){const h=Math.round(coffinHW(t,20)*0.75),y=Y-12+t,sx=lx+Math.round((19-t)*0.15);R(sx-h,y,h*2+1,1,AP.cstHi);R(sx-h,y,1,1,'#a8a8b2');R(sx+h,y,1,1,AP.stoneDk2)}
      R(lx+2,Y-9,1,13,AP.stoneDk);R(lx,Y-6,5,1,AP.stoneDk);LOOSE=false; // the cross
      cryptBox(R,X+4,Y,shadow,2);return true}
    if(v===2){ // shoved half off toward the back: the lid sits high on the far rim, the front half open, a bony hand over the edge
      cryptBox(R,X,Y,shadow,0);coffinLid(R,X+5,Y-3,27,0.05,null,0.7);
      R(X+12,Y+10,5,3,AP.out);R(X+13,Y+11,3,1,AP.bone);R(X+12,Y+12,1,2,AP.bone);R(X+14,Y+12,1,2,AP.bone);R(X+16,Y+12,1,2,AP.bone);return true}
    if(v===1){ // fell off in front onto the floor, lying flat and askew with a crack right across it
      cryptBox(R,X,Y,shadow,1);shadow(X+4,Y+21,30,3);LOOSE=true;coffinLid(R,X+3,Y+18,27,-0.06,null,0.7);
      R(X+18,Y+14,1,2,AP.out);R(X+17,Y+16,1,2,AP.out);R(X+18,Y+18,1,2,AP.out);R(X+17,Y+20,1,1,AP.out);R(X+21,Y+19,2,1,AP.cstHi);LOOSE=false;return true} // the crack, a chip off it
    // v0: slid off the foot end, tilted, its far end down on the floor
    cryptBox(R,X,Y,shadow,2);loose(()=>coffinLid(R,X+14,Y+6,24,0.2,null,0.85));
    [[4,9],[7,10]].forEach(([dx,dy])=>{R(X+14+dx,Y+dy,1,1,AP.stoneDk2);R(X+15+dx,Y+dy+1,1,1,AP.stoneDk2)}); // scratches on it
    return true}
  if(k==='loot_sack'){
    // A sack dropped in a hurry, tipped on its side, gold candlesticks and a plate spilling out of its mouth.
    shadow(X+1,Y+12,14,3);R(X,Y+4,10,10,AP.out);R(X+1,Y+5,8,8,'#7a5e3e');R(X+1,Y+5,3,8,'#94744c');R(X+3,Y+9,4,1,'#5a4430');R(X+8,Y+6,3,6,AP.out);R(X+8,Y+7,2,4,'#3a2a1c'); // sack, its dark mouth
    R(X+10,Y+9,6,3,AP.out);R(X+11,Y+10,4,1,AP.bellHi);R(X+15,Y+8,1,5,AP.out);R(X+15,Y+9,1,3,AP.bell); // a candlestick lying: stem, cup and foot
    R(X+9,Y+12,5,3,AP.out);R(X+10,Y+13,3,1,AP.bellHi); // a plate
    return true}
  if(k==='candlestick'){ // one dropped on the way: the robbers' trail
    shadow(X+4,Y+11,9,2);R(X+3,Y+8,10,3,AP.out);R(X+5,Y+9,6,1,AP.bellHi);R(X+3,Y+7,2,5,AP.out);R(X+3,Y+8,1,3,AP.bell);R(X+12,Y+7,2,5,AP.out);R(X+12,Y+8,1,3,AP.bellHi);return true}
  if(k==='robber_remains'){
    // A robber who didn't get out: bones in a brown hooded cloak face down on the floor, a hand reaching ahead, his torch burnt out.
    shadow(X+3,Y+12,26,3);R(X+6,Y+5,20,8,AP.out);R(X+7,Y+6,18,6,'#4a3a2a');R(X+7,Y+6,18,1,'#5e4a36');for(let i=X+10;i<X+24;i+=4)R(i,Y+7,1,5,'#33281c'); // the cloak
    R(X+3,Y+5,6,7,AP.out);R(X+4,Y+6,4,5,'#3e3022');cryptSkull(R,X+3,Y+7,true); // hood, the skull in it
    R(X,Y+11,5,2,AP.out);R(X+1,Y+11,3,1,AP.bone);R(X,Y+10,1,1,AP.bone);R(X+2,Y+10,1,1,AP.bone); // finger bones reaching
    R(X+22,Y+12,8,3,AP.out);R(X+23,Y+13,5,1,AP.wood);R(X+28,Y+11,3,4,AP.out);R(X+29,Y+12,1,2,'#1a1410'); // torch, charred head
    return true}
  if(k==='skull_pile'){
    // Skulls stacked three, two, one like the Paris ossuary walls, a long bone across the foot.
    shadow(X,Y+14,16,2);cryptSkull(R,X+5,Y+1,true);cryptSkull(R,X+2,Y+5,true);cryptSkull(R,X+8,Y+5,true);
    cryptSkull(R,X-1,Y+9,true);cryptSkull(R,X+5,Y+9,true);cryptSkull(R,X+11,Y+9,true);cryptBone(R,X+1,Y+14,14);return true}
  if(k==='mourner_shrine'){
    // A small stone shelf where someone still lights candles: wax run down the front, dried flowers. The flames are live.
    shadow(X+2,Y+13,13,2);R(X+2,Y+3,12,11,AP.out);R(X+3,Y+4,10,9,AP.stoneDk);R(X+3,Y+4,10,1,AP.stoneHi);R(X+3,Y+5,10,1,AP.stone);
    [[4,0,4],[8,1,3],[11,0,4]].forEach(([dx,dy,h])=>{R(X+dx-1,Y+dy,3,h+1,AP.out);R(X+dx,Y+dy+1,1,h,'#e8e0c8')}); // candle stubs
    R(X+5,Y+5,1,4,'#d8d0b8');R(X+9,Y+5,1,6,'#d8d0b8');R(X+12,Y+5,1,3,'#d8d0b8'); // wax runs
    R(X+5,Y+11,6,2,'#6a4a52');R(X+6,Y+10,1,1,'#8a6a5a');R(X+9,Y+10,1,1,'#7a5a4a');return true} // dried flowers
  if(k==='slab'){
    // Embalming slab: a thick stone table on two legs. One still has its body under a grey shroud (head, chest, feet).
    shadow(X+2,Y+13,30,3);R(X+3,Y+8,5,7,AP.out);R(X+4,Y+9,3,5,AP.stoneDk2);R(X+W-8,Y+8,5,7,AP.out);R(X+W-7,Y+9,3,5,AP.stoneDk2);
    R(X,Y+2,W,8,AP.out);R(X+1,Y+3,W-2,6,AP.stone);R(X+1,Y+3,W-2,1,AP.stoneHi);R(X+1,Y+7,W-2,2,AP.stoneDk);
    if((o.x+o.y)>>2&1){R(X+3,Y-1,26,6,AP.out);R(X+4,Y,24,4,'#a8a296');R(X+4,Y,24,1,'#c4beb2');R(X+3,Y-3,7,5,AP.out);R(X+4,Y-2,5,4,'#b4aea2');R(X+5,Y-2,3,1,'#cfc9bd'); // shroud and head
      R(X+12,Y-2,9,3,AP.out);R(X+13,Y-1,7,2,'#b0aa9e');R(X+25,Y-2,4,3,AP.out);R(X+26,Y-1,2,2,'#b0aa9e');R(X+11,Y+2,1,2,'#86807a');R(X+21,Y+2,1,2,'#86807a')} // chest, feet, folds
    else{R(X+8,Y+4,10,2,'#3a2226');R(X+20,Y+3,6,3,AP.out);R(X+21,Y+3,4,1,AP.ironHi);R(X+4,Y+4,3,1,AP.ironTip);R(X+6,Y+3,1,1,AP.ironTip)} // an old stain, a basin, a hook
    return true}
  if(k==='urn'){
    // A burial urn: lid knob, narrow neck, round belly, a foot. Some cracked; one tipped over with ash spilled.
    // ED1c (Dec 18, owner: "I kind of liked the spilled urn ... have it spilled, with some ashes on the ground"): opt 'spill'
    // lays it on its side, belly to the left, the open mouth (a dark hole in the lip) to the right, and its ashes run out in
    // a flat grey fan on the floor, wider as it spreads, paler on top, dark specks in it and a few loose flecks past its edge
    // (refs "pixel urn", "pixel spilled urn": a toppled pot reads by its round belly plus the dark mouth; a spill reads as a
    // flat, pale, ragged fan lower than the pot). 28 x 12 px, a little past the tile to the east.
    if(o.opt==='spill'){
      [[7,20,22],[8,18,25],[9,17,26],[10,16,27],[11,17,26],[12,19,24]].forEach(([y,a,b])=>R(X+a,Y+y,b-a+1,1,'#77746b')); // the fan, widening
      R(X+19,Y+8,5,1,'#99958a');R(X+18,Y+9,4,1,'#99958a');R(X+20,Y+7,2,1,'#99958a'); // its paler top
      [[22,9],[25,10],[20,11],[24,12],[18,10]].forEach(([a,y])=>R(X+a,Y+y,1,1,AP.ashHi)); // darker specks
      R(X+28,Y+9,1,1,'#77746b');R(X+27,Y+12,1,1,'#77746b');R(X+21,Y+13,1,1,AP.ashHi);R(X+26,Y+7,1,1,AP.ashHi); // loose flecks
      shadow(X+1,Y+11,15,2);
      R(X,Y+5,3,5,AP.out);R(X+1,Y+6,1,3,AP.clayDk); // the foot
      R(X+3,Y+3,10,9,AP.out);R(X+2,Y+4,12,7,AP.out);R(X+3,Y+5,10,5,AP.clay);R(X+4,Y+4,8,7,AP.clay); // the belly
      R(X+4,Y+4,8,2,AP.clayHi);R(X+3,Y+5,1,2,AP.clayHi);R(X+4,Y+10,8,1,AP.clayDk);R(X+3,Y+9,1,1,AP.clayDk); // lit on top, dark below
      R(X+9,Y+4,1,7,AP.clayDk);R(X+9,Y+4,1,1,AP.clay); // the painted band round it
      R(X+6,Y+6,1,2,AP.out);R(X+7,Y+8,1,1,AP.out); // a crack
      R(X+14,Y+5,2,5,AP.out);R(X+14,Y+6,2,3,AP.clay);R(X+14,Y+6,2,1,AP.clayHi); // the neck
      R(X+16,Y+4,3,7,AP.out);R(X+16,Y+5,1,5,AP.clayHi);R(X+17,Y+5,1,5,'#1a1210');R(X+17,Y+8,1,2,'#77746b'); // the lip, its dark mouth, ash in it
      return true}
    if(r<0.3){shadow(X+1,Y+12,14,2);R(X+2,Y+6,10,7,AP.out);R(X+3,Y+7,8,5,AP.clay);R(X+3,Y+7,8,1,AP.clayHi);R(X+11,Y+7,3,5,AP.out);R(X+11,Y+8,2,3,'#1a1210');R(X+14,Y+10,2,2,AP.ashHi);return true}
    shadow(X+3,Y+13,10,2);R(X+6,Y,4,2,AP.out);R(X+7,Y,2,1,AP.clayHi);R(X+5,Y+2,6,2,AP.out);R(X+6,Y+2,4,1,AP.clayHi);
    R(X+3,Y+4,10,9,AP.out);R(X+4,Y+5,8,7,AP.clay);R(X+4,Y+5,3,7,AP.clayHi);R(X+10,Y+5,2,7,AP.clayDk);R(X+5,Y+13,6,2,AP.out);R(X+4,Y+8,8,1,AP.clayDk);
    if(r>0.7){R(X+8,Y+6,1,2,AP.out);R(X+9,Y+8,1,2,AP.out)}return true}
  if(k==='feast_table'){
    // The King's feast, left to rot (love pass v0.103, owner: the two tables mirror down the middle but aren't identical; the
    // candles start at the outer ends and work inward). Dark dusty boards on trestles; three candles from the outer end in,
    // each burnt lower than the last, the inner one guttered out in a puddle of wax. Left table: a tipped goblet and its spill,
    // a plate with a bone. Right table: a platter with a boar's skull, a jug knocked over.
    const L=o.opt!=='R',m=dx=>L?X+dx:X+W-1-dx;
    shadow(X+2,Y+12,W-2,3);R(X,Y+2,W,6,AP.out);R(X+1,Y+3,W-2,4,AP.woodDk);R(X+1,Y+3,W-2,1,AP.wood);for(let i=X+12;i<X+W-4;i+=12)R(i,Y+3,1,4,'#2a1e14');
    R(X+3,Y+7,3,7,AP.out);R(X+4,Y+7,1,6,AP.woodDk);R(X+W-6,Y+7,3,7,AP.out);R(X+W-5,Y+7,1,6,AP.woodDk);
    feastCandles(o).forEach(c=>{R(c.x-1,c.top-1,3,c.h+2,AP.out);R(c.x,c.top,1,c.h,'#d8d0b8');R(c.x-2,Y+2,5,2,AP.out);R(c.x-1,Y+2,3,1,AP.bellHi); // holder
      if(!c.lit){R(c.x-2,Y+3,5,1,'#cfc7b0');R(c.x,c.top-2,1,1,'#3a3640')}}); // the guttered one: wax run over the holder, a black wick
    if(L){R(m(26),Y+1,7,3,AP.out);R(m(27),Y+2,4,1,AP.bellHi);R(m(31),Y+1,2,3,AP.bell);R(m(33),Y+3,6,1,'#3a1418'); // goblet on its side, its spill
      R(m(37),Y,8,4,AP.out);R(m(38),Y+1,6,2,'#8a8478');R(m(39),Y+1,3,1,AP.bone)} // a plate, a bone on it
    else{const px=Math.min(m(4),m(15));R(px,Y,12,4,AP.out);R(px+1,Y+1,10,2,'#8a8478');R(px+3,Y-2,6,4,AP.out);R(px+4,Y-1,4,2,AP.bone);R(px+4,Y-1,4,1,'#d8d0c0');R(px+5,Y,1,1,AP.out);R(px+8,Y,1,1,AP.bone); // platter, a boar's skull, a tusk
      const jx=Math.min(m(18),m(24));R(jx,Y,7,4,AP.out);R(jx+1,Y+1,5,2,AP.clay);R(jx+1,Y+1,5,1,AP.clayHi);R(jx-4,Y+3,4,1,'#3a1418')} // a jug on its side, its spill
    return true}
  if(k==='weapon_rack'&&throneOn(PAINT_A)){ctPic(R,X,Y,'rack');return true}
  if(k==='weapon_rack'){
    // A guard's rack: two posts and a crossbar, three rusty spears standing in it, a dented round shield at the foot.
    shadow(X+1,Y+13,15,2);R(X+1,Y+2,3,12,AP.out);R(X+2,Y+3,1,10,AP.wood);R(X+12,Y+2,3,12,AP.out);R(X+13,Y+3,1,10,AP.wood);R(X+1,Y+5,14,2,AP.out);R(X+2,Y+5,12,1,AP.woodHi);
    [5,8,11].forEach((dx,i)=>{R(X+dx-1,Y-6+i,3,19-i,AP.out);R(X+dx,Y-3+i,1,15-i,AP.woodDk);R(X+dx-1,Y-7+i,3,4,AP.out);R(X+dx,Y-6+i,1,3,i===1?'#7a4a2a':AP.ironTip)}); // spears, one tip rusted through
    R(X+6,Y+8,8,7,AP.out);R(X+7,Y+9,6,5,'#4a3424');R(X+9,Y+10,2,2,AP.ironHi);return true}
  if(k==='crown_shards'){
    // Broken pieces of the King's crown on the steps: three gold points, a lost red stone. The key you summon him with.
    [[3,9],[8,6],[11,11]].forEach(([dx,dy])=>{R(X+dx-1,Y+dy-1,5,4,AP.out);R(X+dx,Y+dy+1,3,1,AP.bell);R(X+dx+1,Y+dy,1,1,AP.bellHi);R(X+dx+1,Y+dy-1,1,1,AP.goldHi)});R(X+6,Y+12,2,2,AP.out);R(X+6,Y+12,1,1,AP.redHi);return true}
  if(k==='king_banner'&&throneOn(PAINT_A)){ctPic(R,X,Y,'banner');return true}
  if(k==='king_banner'){
    // The King's banner on the wall: a pole, purple cloth with a gold crown, rotted to rags at the bottom.
    const x=X+4,y=Y+1;R(x-2,y-1,12,2,AP.out);R(x-1,y-1,10,1,AP.woodHi);
    for(let j=0;j<15;j++)for(let i=0;i<8;i++){const rag=j>9&&ah(o.x*8+i,j,91)<(j-9)*0.18;if(rag)continue;
      R(x+i,y+1+j,1,1,i===0||i===7?AP.out:i<4?'#4a3270':'#3a2658')}
    R(x+2,y+4,4,3,AP.bell);R(x+2,y+3,1,1,AP.bellHi);R(x+4,y+3,1,1,AP.bellHi);R(x+5,y+3,1,1,AP.bellHi);R(x+2,y+6,4,1,AP.bellHi);return true}
  if(k==='cobweb'){
    // A web in the corner where the walls meet (corner worked out in buildArea): threads out from the corner, three sagging
    // rings across them, faint so it reads as web, not a crack. One in three has its spider.
    const cx=o.cornerR?X+15:X,cy=o.cornerB?Y+15:Y,sx=o.cornerR?-1:1,sy=o.cornerB?-1:1,c='rgba(205,205,215,0.55)';
    for(let a=0;a<4;a++){const ang=a*Math.PI/6+0.05,L=14;for(let t=0;t<L;t++)R(cx+sx*Math.round(Math.cos(ang)*t),cy+sy*Math.round(Math.sin(ang)*t),1,1,c)}
    [5,9,13].forEach(rad=>{for(let t=0;t<=12;t++){const ang=t/12*Math.PI/2,rr=rad-Math.sin(ang*2)*1.2;R(cx+sx*Math.round(Math.cos(ang)*rr),cy+sy*Math.round(Math.sin(ang)*rr),1,1,c)}});
    if(r<0.34){const px=cx+sx*7,py=cy+sy*6;R(px-1,py-1,3,3,AP.out);R(px,py,1,1,'#5a3a2a');R(px-2,py-2,1,1,AP.out);R(px+2,py-2,1,1,AP.out);R(px-2,py+2,1,1,AP.out);R(px+2,py+2,1,1,AP.out)}
    return true}
  return false}
function drawPillar(R,x,y){if(OLD3){o3Pic(R,x,y,'gpost');return}R(x,y,8,14,AP.out);R(x+1,y+2,6,11,AP.brick);R(x+1,y+2,2,11,AP.brickHi);R(x,y,8,3,AP.stoneDk2);R(x+1,y,6,1,AP.stone);R(x+1,y+6,6,1,AP.mortar);R(x+1,y+10,6,1,AP.mortar)}

/* ---------- Ruined Chapel props (v0.62, Vesper embers; shapes from tools/chapel_takes.py take A, references first) ----------
   What makes each one read: the bell's flared mouth and crown loop; the shrine's little roof over a lit niche on a post; the
   censer's bowl on a chain with smoke; the banner's swallowtail and red ring; the well's round stone ring and crossbar. */
/* ---------- Town 1 (v0.143, owner Nov 27: a small Diablo-style hub, everyone round one square) ---------- */
// References first (pixel blacksmith, pixel wizard tower, timber-framed houses). What makes each read at game zoom:
// forge = open shed on posts over a glowing stone hearth, chimney, anvil out front; bank = squat dressed stone, two
// pillars, a heavy iron-bound door, a gold coin sign; townhouse = white plaster between dark timbers under a shingle roof,
// chimney, lit window; wizard tower = round stone tower, tall pointed blue roof with a gold star, glowing slit windows;
// gem table = a trestle under a striped awning with sparkling stones and a lamp; orb stand = a stone pedestal with a
// cold blue orb. All 3/4 view: walls face south, roofs seen from above, a shadow at the foot.
function townRoof(R,x0,x1,y0,y1,c,hi,dk){R(x0-1,y0-1,x1-x0+2,y1-y0+3,AP.out);for(let row=0,y=y0;y<y1;row++,y+=3){for(let x=x0+(row%2?2:0),i=0;x<x1;i++){const w=4+Math.floor(ah(i,row+y0,91)*3);R(x,y,Math.min(w-1,x1-x),3,i%3?c:dk);R(x,y,Math.min(w-1,x1-x),1,hi);x+=w}}R(x0-2,y0-2,x1-x0+4,3,AP.out);R(x0-1,y0-1,x1-x0+2,1,hi);R(x0,y1,x1-x0,2,'rgba(0,0,0,0.45)')}
function drawTownProp(g,R,o,X,Y,W,H,shadow){const k=o.kind,B=Y+H;
  if(k==='fisher_kit'){
    // Old Wick's kit (v0.193, owner): a wooden bucket with a fish poking out (refs: pixel bucket, video game fishing
    // bucket: staves, two iron hoops, a wire handle; a forked tail and a bit of the fish's body over the rim) and a closed
    // tackle box (a small green metal box, lid line, a brass latch, a fold-down handle on top). Drawn at the tile's right.
    shadow(X+2,B-3,14,3);
    const tx=X+3,ty=B-7;R(tx-1,ty-2,7,8,AP.out);R(tx,ty-1,5,6,'#3a5a3a');R(tx,ty-1,5,1,'#5a7a4a');R(tx,ty+1,5,1,'#24361f'); // tackle box, lid line
    R(tx+2,ty+1,1,2,'#c9a227');R(tx+1,ty-3,3,1,AP.out); // latch, handle folded on top
    const bx=X+10,by=B-9;R(bx-1,by-1,8,9,AP.out);R(bx,by,6,7,AP.wood);R(bx,by,1,7,AP.woodHi);R(bx+4,by,2,7,AP.woodDk); // bucket, by his knee
    R(bx,by+1,6,1,AP.iron);R(bx,by+5,6,1,AP.iron);R(bx,by,6,1,'#2a2018'); // hoops, dark water at the rim
    // the fish: head down in the water, body leaning out over the rim, a big forked tail up in the air
    R(bx+1,by-3,3,4,AP.out);R(bx+2,by-3,1,3,'#9ab0b8');R(bx+3,by-2,1,1,'#c8dce4');
    R(bx,by-6,2,3,AP.out);R(bx+3,by-6,2,3,AP.out);R(bx+1,by-5,1,2,'#b8ccd4');R(bx+3,by-5,1,2,'#b8ccd4');R(bx+2,by-4,1,1,AP.out);
    return true}
  if(k==='townhouse'){
    shadow(X-1,B-2,W+4,4);const wt=B-26;
    R(X,wt,W,26,AP.out);R(X+1,wt+1,W-2,24,'#c9bfa4');R(X+1,wt+1,W-2,2,'#ddd3b8');R(X+1,B-6,W-2,5,AP.stoneDk);R(X+1,B-6,W-2,1,AP.stone); // plaster over a stone footing
    [1,W/2-1,W-4].forEach(x=>R(X+x,wt+1,3,20,'#3a2a1c'));R(X+1,wt+9,W-2,2,'#3a2a1c');treeLine(R,X+4,wt+19,X+W/2-2,wt+11,2,'#3a2a1c');treeLine(R,X+W-5,wt+19,X+W/2+2,wt+11,2,'#3a2a1c'); // timbers and braces
    const wx=X+8+ah(o.x,o.y,92)*6|0;R(wx,wt+3,9,7,AP.out);R(wx+1,wt+4,7,5,'#ffb860');R(wx+4,wt+4,1,5,AP.out);R(wx+1,wt+4,7,1,'#ffe0a0'); // lit window
    const dx=X+W-20;R(dx,B-20,10,16,AP.out);R(dx+1,B-19,8,15,'#5a3a22');R(dx+4,B-19,1,15,'#3a2414');R(dx+6,B-12,1,1,AP.bellHi); // door
    townRoof(R,X-4,X+W+4,Y-12,wt,'#6a3a28','#8a5038','#4e2a1c');R(X+W-14,Y-22,7,12,AP.out);R(X+W-13,Y-21,5,10,AP.stoneDk);R(X+W-13,Y-21,5,1,AP.stone); // roof, chimney
    R(X+2,wt-3,6,2,AP.moss);return true}
  if(k==='forge'){
    if(LINES2){shadow(X-1,B-2,W+4,4);if(lines2Pic(R,typeof TOWNBLD2!=='undefined'?TOWNBLD2:undefined,'forge',X,Y))return true}
    shadow(X-1,B-2,W+4,4);
    [X+1,X+W-4].forEach(px=>{R(px,Y,4,H,AP.out);R(px+1,Y,2,H-1,'#4a3424');R(px+1,Y,1,H-1,'#6a4c36')}); // posts
    const hx=X+5,hy=B-18;R(hx-1,hy-1,20,19,AP.out);for(let y=0;y<17;y+=3)for(let x=(y/3)%2?0:2;x<18;x+=5)R(hx+x,hy+y,4,2,ah(x,y,93)<0.5?AP.stone:AP.stoneDk);
    // SM1 (Dec 13, owner: the fire read as burning on bare stone): an arched firebox you look INTO. Dark recess with a soot-black
    // back wall, a lit arch of voussoir stones over it, a bed of coals on its floor (the live flame sits on the coals, A.flames),
    // glow licking the inside of the arch, and a stone sill in front catching the light.
    R(hx+3,hy+4,12,10,AP.out);R(hx+4,hy+5,10,9,'#120806');R(hx+5,hy+4,8,1,AP.out); // recess (arched top: corners stay stone)
    R(hx+3,hy+3,3,1,AP.stoneHi);R(hx+6,hy+2,6,1,AP.stoneHi);R(hx+12,hy+3,3,1,AP.stoneHi);R(hx+5,hy+3,1,1,AP.stoneDk);R(hx+12,hy+3,1,1,AP.stoneDk); // arch stones, lit
    R(hx+5,hy+6,8,2,'#2a0e06');R(hx+4,hy+8,10,2,'#5a1e0a'); // soot at the back, warm glow lower down the inside
    R(hx+4,hy+10,10,3,'#7a2a0c');[[5,10],[8,11],[11,10],[6,12],[10,12],[13,11]].forEach(([x,y])=>R(hx+x,hy+y,2,1,'#e0602a'));R(hx+7,hy+11,2,1,'#ffb840');R(hx+10,hy+11,1,1,'#ffb840'); // bed of coals
    R(hx+3,hy+13,12,2,AP.out);R(hx+3,hy+13,12,1,AP.stoneHi);R(hx+5,hy+13,8,1,'#b07a50'); // stone sill, lit by the fire
    R(hx+6,Y-22,8,26,AP.out);R(hx+7,Y-21,6,25,AP.stoneDk);for(let y=Y-20;y<Y+3;y+=4)R(hx+7,y,6,1,AP.stone); // chimney
    townRoof(R,X-3,X+W+3,Y-8,Y+6,'#4a4a52','#6a6a74','#36363e');
    // (v0.163) the anvil moved off the forge: the smith works his own anvil in front of him (owner: natural, not two anvils)
    R(X+W-6,B-12,7,11,AP.out);R(X+W-5,B-11,5,9,'#3e2c1e');R(X+W-5,B-11,5,2,'#2a4a5a');return true} // quench barrel
  if(k==='bank'){
    if(LINES2){shadow(X-1,B-2,W+4,4);if(lines2Pic(R,typeof TOWNBLD2!=='undefined'?TOWNBLD2:undefined,'bank',X,Y))return true}
    // Bank take A "Temple front" (TB1): a classical bank on a stepped plinth. Four pale columns hold a carved cornice and a
    // triangular pediment with a big gold coin in it; bronze double doors with gold studs in the middle bay, barred windows in
    // the outer bays, a dark slate roof running back from the pediment with a thin gold ridge and gold finials.
    shadow(X-1,B-2,W+4,4);const cx=X+W/2,sc='#c4c0cc',sh='#e2deea',sd='#8e8a9c',sk='#6a6678';
    const st=B-9,top=B-40; // stylobate (top step) and the underside of the entablature
    // dark slate roof seen from above, running back from the pediment; ridge straight up from its apex
    const rx0=X+2,rx1=X+W-2,rt=Y-27,pb=B-48,ph=19;
    R(rx0-1,rt-1,rx1-rx0+2,pb-rt+1,AP.out);
    for(let y=rt,row=0;y<pb;y+=3,row++)for(let x=rx0+(row%2?3:0),i=0;x<rx1;x+=6,i++){const L=x+3<cx;R(x,y,Math.min(5,rx1-x),2,L?(ah(i,row,97)<0.5?'#3e4a5e':'#465470'):(ah(i,row,97)<0.5?'#2e3848':'#344058'));R(x,y+2,Math.min(5,rx1-x),1,'#222a36')}
    R(rx0,rt,rx1-rx0,1,'#5a6a82');R(cx-2,rt-1,4,pb-rt-ph+1,AP.out);R(cx-1,rt-1,2,pb-rt-ph+1,'#c9a227');R(cx-1,rt-1,1,pb-rt-ph+1,'#e8c850'); // gold ridge
    // pediment: raking cornice (pale, outlined) round a slightly darker tympanum
    for(let y=0;y<=ph;y++){const hw=Math.round((W/2-1)*y/ph);R(cx-hw-2,pb-ph+y-1,hw*2+4,1,AP.out)}
    for(let y=1;y<=ph;y++){const hw=Math.round((W/2-1)*y/ph)-1;R(cx-hw,pb-ph+y-1,hw*2,1,sh);if(y>2&&hw>4)R(cx-hw+3,pb-ph+y-1,hw*2-6,1,y%3?'#a8a4b4':'#a09cac')}
    [[-1,0],[1,0]].forEach(([s])=>{R(s<0?X+1:X+W-5,pb-5,4,5,AP.out);R(s<0?X+2:X+W-4,pb-4,2,3,'#e8c850')}); // corner finials
    R(cx-2,pb-ph-5,4,5,AP.out);R(cx-1,pb-ph-4,2,3,'#e8c850'); // apex finial
    // the big gold coin medallion
    const my=pb-8;[[7,AP.out],[6,'#8a6a10'],[5,'#c9a227']].forEach(([r,c])=>{for(let y=-r;y<=r;y++){const hw=Math.round(Math.sqrt(r*r-y*y+0.5));R(cx-hw,my+y,hw*2,1,c)}});
    for(let y=-3;y<=3;y++){const hw=Math.round(Math.sqrt(9.5-y*y));R(cx-hw,my+y,hw*2,1,'#e8c850')}
    R(cx-3,my-4,2,2,'#fff2b0');R(cx-1,my-3,2,6,'#8a6a10');R(cx-2,my-2,4,1,'#8a6a10');R(cx-2,my+1,4,1,'#8a6a10'); // shine, stamped mark
    // carved cornice and frieze
    R(X,pb,W,8,AP.out);R(X+1,pb+1,W-2,2,sh);R(X+1,pb+3,W-2,1,sd);for(let x=X+2;x<X+W-2;x+=3)R(x,pb+3,1,1,sk); // cornice with dentils
    R(X+2,pb+4,W-4,3,sc);R(X+2,pb+4,W-4,1,sh);R(X+3,pb+5,W-6,1,'#c9a227'); // frieze with a gilded band
    R(X+3,top-1,W-6,2,AP.out);R(X+4,top-1,W-8,1,sd); // architrave edge
    // recessed back wall in shadow between the columns
    R(X+6,top+1,W-12,st-top-1,AP.out);for(let y=top+1,r=0;y<st;y+=4,r++)for(let x=X+7+(r%2?0:3);x<X+W-7;x+=6)R(x,y,Math.min(5,X+W-7-x),3,ah(x,y,98)<0.5?'#5e5a6c':'#56526a');
    R(X+7,top+1,W-14,3,'rgba(0,0,0,0.45)'); // shadow under the entablature
    // barred windows in the outer bays (warm lamplight inside)
    [X+17,X+W-26].forEach(wx=>{R(wx,top+7,9,14,AP.out);R(wx+1,top+8,7,12,'#b86a28');R(wx+1,top+8,7,7,'#e09a48');R(wx+1,top+8,7,3,'#ffd080');
      [2,4,6].forEach(bx=>R(wx+bx,top+8,1,12,AP.out));R(wx+1,top+14,7,1,AP.out);R(wx-1,top+21,11,2,AP.out);R(wx,top+21,9,1,sd)});
    // bronze double doors with gold studs, under a gold-keyed lintel
    const dw=14,dh=21,dx=cx-dw/2,dy=st-dh;R(dx-1,dy-3,dw+2,dh+3,AP.out);R(dx,dy-2,dw,2,sd);R(cx-1,dy-3,2,3,'#c9a227');
    R(dx+1,dy,dw-2,dh,'#4a3014');[dx+1,cx].forEach(px=>{R(px,dy,6,dh,'#9a6a2a');R(px,dy,2,dh,'#c4904a');R(px+5,dy,1,dh,'#6a4418')});R(cx-1,dy,1,dh,AP.out);
    [dy+3,dy+10,dy+17].forEach(y=>{R(dx+1,y,dw-2,1,'#5a3a14');[dx+2,dx+4,cx+2,cx+4].forEach(x=>R(x,y-1,1,1,'#e8c850'))});R(cx-3,dy+8,1,2,'#e8c850');R(cx+2,dy+8,1,2,'#e8c850'); // bands, studs, ring pulls
    // four pale fluted columns
    [X+12,X+30,X+W-30,X+W-12].forEach(c=>{const x=c-3;R(x-2,top,11,st-top,AP.out);
      R(x,top+3,7,st-top-5,sc);R(x,top+3,2,st-top-5,sh);R(x+5,top+3,2,st-top-5,sd);R(x+3,top+3,1,st-top-5,'#a8a4b4'); // shaft, lit left
      R(x-1,top+1,9,2,sh);R(x-1,top+2,9,1,sd); // capital
      R(x-1,st-2,9,2,sc);R(x-1,st-2,9,1,sh)}); // base
    // the stepped plinth: three wide steps
    [[X+5,st,W-10],[X+2,st+3,W-4],[X,st+6,W]].forEach(([x,y,w])=>{R(x,y,w,3,AP.out);R(x+1,y,w-2,2,'#9a96a8');R(x+1,y,w-2,1,'#bcb8c8');R(x+1,y+2,w-2,1,'#5e5a6c')});
    R(X,B-1,W,1,AP.out);return true}
  if(k==='wizard_tower'){
    if(LINES2&&typeof TOWNPROPS2!=='undefined'){shadow(X,B-2,W+2,4);lines2Pic(R,TOWNPROPS2,'wizard_tower',X,Y);return true} // LINES1 review
    shadow(X,B-2,W+2,4);const tx=X+6,tw=W-12,wt=B-74;
    R(tx,wt,tw,74,AP.out);for(let y=wt+1,r=0;y<B-1;y+=4,r++)for(let x=tx+1+(r%2?0:3);x<tx+tw-1;x+=6)R(x,y,Math.min(5,tx+tw-1-x),3,ah(x,y,95)<0.5?'#6e6a7a':'#5e5a6a');
    R(tx+1,wt+1,4,72,'rgba(255,255,255,0.08)');R(tx+tw-6,wt+1,5,72,'rgba(0,0,0,0.3)'); // round: lit left, shaded right
    R(tx-3,wt+34,tw+6,3,AP.out);R(tx-2,wt+34,tw+4,1,'#9a96a6');[[tw/2-2,wt+8],[tw/2-2,wt+22],[tw/2-2,wt+44]].forEach(([wx,wy])=>{R(tx+wx-1,wy,6,9,AP.out);R(tx+wx,wy+1,4,7,'#7ad0ff');R(tx+wx,wy+1,4,2,'#c8f0ff')}); // glowing windows
    const dx=tx+tw/2-6;R(dx,B-18,12,16,AP.out);for(let y=0;y<15;y++){const a=y<3?[4,2,1][y]:0;R(dx+1+a,B-17+y,10-2*a,1,'#3a2a5a')}R(dx+8,B-10,1,1,AP.bellHi);
    for(let y=0;y<34;y++){const hw=Math.round((tw/2+4)*y/33);R(tx+tw/2-hw-1,wt-34+y,hw*2+2,1,AP.out);if(y>0)R(tx+tw/2-hw,wt-34+y,hw*2,1,y%4===0?'#2a2a6a':'#3a3a8a');if(y>2)R(tx+tw/2-hw,wt-34+y,Math.max(1,hw-3),1,'#5050b0')} // tall pointed roof
    R(tx+tw/2-2,wt-41,4,5,AP.out);R(tx+tw/2-1,wt-40,2,3,'#e8c850');R(tx+tw/2-3,wt-39,6,1,'#e8c850'); // gold star
    R(tx+tw/2+5,wt-14,3,3,'#e8c850');R(tx+tw/2-7,wt-8,2,2,'#e8c850');return true} // stars painted on the roof
  if(k==='orb_stand'){
    shadow(X+2,B-3,12,3);R(X+4,B-12,8,11,AP.out);R(X+5,B-11,6,10,AP.stone);R(X+5,B-11,2,10,AP.stoneHi);R(X+3,B-13,10,3,AP.out);R(X+4,B-13,8,2,AP.stoneHi);
    const S=SEEING_STONE;S.big.forEach((r,y)=>{for(let x=0;x<r.length;x++)if(r[x]!=='.')R(X+2+x,B-24+y,1,1,S.pal[r[x]])});
    const [px,py,pw,ph]=S.pupil;R(X+2+px,B-24+py,pw,ph,S.pal.p);return true} // looking ahead; orbLook moves the pupil
  if(k==='gem_table'){
    // STALL1 (Art 1, Dec 20; owner: A with C's crystals): a pixel picture (tools/gemstall2/draw.py), 2 px right of its tiles.
    if(typeof GEMSTALL2==='undefined')return true;const G2=GEMSTALL2,GP=G2.pal;shadow(X+1,B-2,W+4,4);
    G2.rows.forEach((r,y)=>{for(let x=0;x<r.length;x++)if(r[x]!=='.')R(X+2+G2.ox+x,Y+G2.oy+y,1,1,GP[r[x]])});return true}
  if(k==='stable'){
    // BLD1 stable love pass (Art 1, Dec 20; owner 17:18: "I like B. Let's do B"): take B as a pixel picture (tools/stable2/draw.py),
    // wood shingles over a stone ground floor. Same layout as today's, so the stall heads, their tosses and the door lantern still fit.
    const S2=STABLE2.takes[STABLE2_TAKE],P2=STABLE2.pal;shadow(X-1,B-2,W+4,4);
    S2.rows.forEach((r,y)=>{for(let x=0;x<r.length;x++)if(r[x]!=='.')R(X+S2.ox+x,Y+S2.oy+y,1,1,P2[r[x]])});
    const wt=B-30;/* the stall horses are drawn live over the picture (drawStallHeads), so their nod leaves no ghost */;return true}
  if(k==='hay_bale'){
    // A square bale: golden straw, lighter top, two twine bands, stray stalks.
    shadow(X+1,B-3,15,3);R(X+1,B-13,14,11,AP.out);R(X+2,B-12,12,9,'#b0943c');R(X+2,B-12,12,3,'#d8bc60');R(X+2,B-9,12,1,'#8a7030');
    [5,10].forEach(x=>R(X+x,B-12,1,9,'#6a5020'));for(let i=0;i<6;i++)R(X+2+Math.floor(ah(o.x,i,100)*12),B-12+Math.floor(ah(o.y,i,100)*8),1,1,'#e8d080');
    R(X,B-3,2,1,'#c8a850');R(X+14,B-4,2,1,'#c8a850');return true}
  if(k==='trough'){
    // A plank water trough on two legs, the water showing on top.
    shadow(X+1,B-2,W-1,3);R(X+2,B-11,W-4,8,AP.out);R(X+3,B-10,W-6,6,AP.plank);R(X+3,B-10,W-6,1,AP.plankHi);R(X+3,B-7,W-6,1,AP.plankDk);
    R(X+4,B-12,W-8,3,AP.out);R(X+5,B-11,W-10,1,AP.waterHi);R(X+9,B-11,3,1,AP.glint);[X+5,X+W-8].forEach(lx=>R(lx,B-4,3,4,AP.out));return true}
  if(k==='barrels'){
    if(LINES2&&typeof TOWNPROPS2!=='undefined'){shadow(X,B-2,16,3);lines2Pic(R,TOWNPROPS2,'barrels',X,Y);return true} // LINES1 review
    // Two barrels and a crate by the smith's: staves, iron hoops, a lid.
    const bar=(x,y)=>{R(x,y,9,12,AP.out);R(x+1,y+1,7,10,'#6a4a2a');R(x+1,y+1,2,10,'#8a6440');R(x+1,y+3,7,1,AP.iron);R(x+1,y+8,7,1,AP.iron);R(x+1,y,7,2,'#4a3220')};
    shadow(X,B-2,16,3);R(X+8,B-9,8,8,AP.out);R(X+9,B-8,6,6,AP.plank);R(X+9,B-8,6,1,AP.plankHi);R(X+9,B-5,6,1,AP.plankDk); // crate behind
    bar(X,B-13);bar(X+6,B-12);return true}
  if(k==='hitching_post'){
    // A hitching rail by the stable (owner, Nov 27: no paddock fence in the middle of town): two stout posts, one worn
    // rail across, the horses' lead ropes looped over it and hanging down to where they stand.
    shadow(X+2,B-3,W-4,3);[X+3,X+W-7].forEach(px=>{R(px,B-16,5,15,AP.out);R(px+1,B-15,3,13,AP.wood);R(px+1,B-15,1,13,AP.woodHi);R(px+1,B-15,3,1,AP.plankHi)});
    R(X+3,B-14,W-6,4,AP.out);R(X+4,B-13,W-8,2,AP.plank);R(X+4,B-13,W-8,1,AP.plankHi);
    [X+14,X+W-17].forEach(rx=>{R(rx,B-14,3,3,'#a89060');R(rx+1,B-11,1,7,'#a89060')});return true}
  if(k==='bench'){
    if(LINES2&&typeof TOWNPROPS2!=='undefined'){shadow(X+2,B-3,W-3,3);lines2Pic(R,TOWNPROPS2,'bench',X,Y);return true} // LINES1 review
    // A plank bench by the hearth, backless, two thick legs.
    shadow(X+2,B-3,W-3,3);R(X+2,B-10,W-4,4,AP.out);R(X+3,B-9,W-6,2,AP.plank);R(X+3,B-9,W-6,1,AP.plankHi);
    [X+5,X+W-8].forEach(lx=>{R(lx,B-7,4,6,AP.out);R(lx+1,B-7,2,5,AP.plankDk)});return true}
  return false}
function drawChapelProp(g,R,o,X,Y,W,H,shadow){
  const k=o.kind,ell=(cx,cy,rx,ry,col)=>{g.fillStyle=col;g.beginPath();g.ellipse(cx,cy,rx,ry,0,0,7);g.fill()};
  if(k==='fallen_bell'){
    // The chapel's bell, down in the cloister: lying on its side, mouth facing east, cracked; the earth dug out under its lip
    // (the hidden chest sits there), its crown loop still on.
    const cx=X+5,cy=Y+18;ell(X+16,Y+28,15,4,'rgba(0,0,0,0.4)');
    for(let i=0;i<21;i++){const fl=i<3?[3,5,6][i]:6+Math.floor((i-3)*(i-3)/40);for(let j=-fl-1;j<=fl+1;j++){const edge=Math.abs(j)>=fl||i===0;
      R(cx+i,cy+j,1,1,edge?AP.out:j<-fl/3?'#a08a50':j<fl/3?'#7a6634':'#56461f')}}
    for(let j=-12;j<=12;j++)R(cx+20,cy+j,2,1,AP.out); // the lip, seen edge-on
    R(cx+21,cy-11,1,22,'#56461f');R(cx+21,cy-11,1,8,'#7a6634');
    [[6,-3],[7,-2],[8,-2],[9,-1],[10,0],[11,0],[12,1],[13,2]].forEach(([i,j])=>R(cx+i,cy+j,1,1,AP.out)); // the crack
    R(cx+3,cy-6,2,1,'#c9b070');R(cx+8,cy-8,3,1,'#c9b070');R(cx+12,cy+4,1,1,'#4f7a5a');R(cx+5,cy+3,2,1,'#4f7a5a'); // shine, patina
    R(cx-4,cy-2,4,4,AP.out);R(cx-3,cy-1,2,2,'#56461f'); // crown loop
    R(cx+18,cy+12,9,3,AP.dirt);R(cx+19,cy+12,6,1,AP.dirtHi);R(cx+24,cy+11,3,1,AP.dirt); // dug earth at the lip
    R(X+22,Y+2,4,2,AP.moss);return true}
  if(k==='ash_circle'){
    // The cult's ritual ring: a ring of pale ash and salt on the ground, scorched inside, a heap of embers in the middle.
    // Ground only: you walk over it. The embers glow (light 1).
    const cx=X+W/2,cy=Y+H/2+2;
    for(let a=0;a<120;a++){const an=a/120*6.283,rr=1+((a*7)%5===0?1:0);const x=Math.round(cx+Math.cos(an)*21),y=Math.round(cy+Math.sin(an)*14);R(x,y,rr,1,a%3?'#b2ac9f':'#8a857c');if(a%9===0)R(x,y+1,1,1,'#6a675f')}
    for(let i=0;i<46;i++){const an=ah(o.x,i,150)*6.283,d=ah(i,o.y,151)*15;R(Math.round(cx+Math.cos(an)*d*1.3),Math.round(cy+Math.sin(an)*d*0.85),2,1,'#1c1b1c')}
    ell(cx,cy,7,4,'#1a1312');ell(cx,cy,5,3,'#5a2414');[[-3,0,'#ff8a3c'],[1,-1,'#ffb060'],[2,1,'#c4471f'],[-1,1,'#ff6a2a'],[0,0,'#ffd27a']].forEach(([x,y,c])=>R(cx+x,cy+y,2,1,c));
    return true}
  if(k==='shrine'){
    // Pilgrims' wayside shrine (rest spot): a stone post holding a little stone box with a lit candle in its niche, under a
    // small pitched slate roof. Offerings at its foot.
    const x=X+12,y=Y+15;shadow(X+6,Y+13,22,3);
    R(x-1,y-16,8,17,AP.out);R(x,y-15,6,15,AP.cst);R(x,y-15,2,15,AP.cstHi);R(x+5,y-15,1,15,AP.cstDk); // post
    R(x-6,y-28,18,13,AP.out);R(x-5,y-27,16,11,AP.cst);R(x-5,y-27,3,11,AP.cstHi);R(x-1,y-25,8,7,'#18141a');R(x,y-24,6,1,AP.out); // box and niche
    R(x+2,y-22,2,4,'#e8e0c8');R(x+2,y-24,2,2,AP.gold);R(x+2,y-25,1,1,AP.goldHi); // the candle
    for(let j=0;j<6;j++){R(x-8+j,y-29-j,20-2*j,1,AP.out);if(j<5)R(x-7+j,y-29-j,(18-2*j)>>1,1,AP.slateHi),R(x-7+j+((18-2*j)>>1),y-29-j,(18-2*j)-((18-2*j)>>1),1,AP.slate)}
    R(x-8,y-29,20,1,AP.out);R(x+1,y-35,4,1,AP.out); // eaves and ridge
    R(x-4,y-1,3,2,'#c8b890');R(x+7,y,2,1,'#8a2a20');R(x+9,y-1,1,2,'#e8e0c8'); // offerings: a folded cloth, a ribbon, a stub of candle
    return true}
  if(k==='censer'){
    // A standing censer: an iron hook on a pole with a brass bowl on its chain; embers inside, smoke rising (drawn live).
    shadow(X+4,Y+13,9,2);R(X+7,Y-14,3,28,AP.out);R(X+8,Y-13,1,26,AP.woodHi);R(X+7,Y-14,8,2,AP.out);R(X+8,Y-13,6,1,AP.ironHi);
    R(X+13,Y-12,1,5,'#8d8692');R(X+10,Y-7,7,6,AP.out);R(X+11,Y-6,5,4,'#8a6f1a');R(X+11,Y-6,2,1,'#c9a227');R(X+12,Y-7,3,1,'#ff8a3c');R(X+13,Y-8,1,1,'#ffd27a');
    R(X+5,Y+12,7,2,AP.out);return true}
  if(k==='hung_censer'){
    // v0.113 (love pass H3): a censer hung where someone would hang one: an iron arm nailed into the pillar or wall just
    // above it, a short brace under the arm, the brass bowl swinging on its chain (same bowl as the standing censer, so
    // the light and embers line up). No pole, nothing standing in the open yard.
    R(X+4,Y-18,12,3,AP.out);R(X+5,Y-17,10,1,AP.ironHi); // the arm, out from the pillar's face
    R(X+4,Y-15,3,6,AP.out);R(X+5,Y-14,1,4,AP.ironHi);for(let j=0;j<4;j++)R(X+6+j,Y-14+j>Y-11?Y-11:Y-14+j,1,1,AP.out); // brace
    R(X+13,Y-15,1,8,'#8d8692');R(X+12,Y-16,3,2,AP.out); // hook and chain
    R(X+10,Y-7,7,6,AP.out);R(X+11,Y-6,5,4,'#8a6f1a');R(X+11,Y-6,2,1,'#c9a227');R(X+12,Y-7,3,1,'#ff8a3c');R(X+13,Y-8,1,1,'#ffd27a');
    shadow(X+9,Y+12,9,2);return true}
  if(k==='banner'){
    // A cult banner nailed over the wall: a pole across the top, dark cloth with a swallowtail cut and a red ring.
    const x=X+4,y=Y+1;R(x-2,y-1,12,2,AP.out);R(x-1,y-1,10,1,AP.woodHi);
    for(let j=0;j<15;j++)for(let i=0;i<8;i++){if(j>11&&(i===3||i===4)&&j-11>Math.abs(i-3.5)-0.5)continue;
      const d=(i-3.5)*(i-3.5)+(j-5.5)*(j-5.5),edge=i===0||i===7||j===14||(j>11&&(i===2||i===5));
      R(x+i,y+1+j,1,1,edge?AP.out:d<6&&d>1.6?AP.sigil:i<4?AP.cloth:AP.clothDk)}
    return true}
  if(k==='torn_banner'){
    // The monks' white banner, torn down and left crumpled at the foot of the wall. ED1b (Dec 18, audit: it read as "a
    // white sign with a gold triangle"): what makes a banner read at this size is its pole and its cloth, so the snapped
    // pole lies slanted across the top (splintered at the break), the cloth hangs off it in folds (light and shadow
    // stripes), ends in the same swallowtail cut as the cult's wall banners, with a rip up one side; a small gold sun
    // (a dot with four rays) stitched in the middle.
    shadow(X+1,Y+13,14,3);
    const CL=['#d8d0c0','#c8c0b0','#a39c8e'],G='#c9a227';
    // the cloth: columns 2..12, from under the pole (row 6/7) down to row 13; folds every few columns; swallowtail notch
    for(let i=0;i<11;i++){const x=X+2+i,top=Y+4+(i>6?1:0),bot=Y+14-(i===4||i===6?1:i===5?2:0)-(i>8?1:0),fold=[0,1,2,1,0,0,1,2,1,0,1][i];
      R(x,top,1,bot-top+1,AP.out);if(bot-top>1)R(x,top+1,1,bot-top-1,i===0||i===10?CL[2]:CL[fold])}
    R(X+1,Y+5,1,8,AP.out);R(X+13,Y+7,1,5,AP.out);R(X+12,Y+10,1,2,AP.out);R(X+11,Y+12,1,1,AP.out); // edges, the rip at the side
    R(X+6,Y+9,3,1,G);R(X+7,Y+8,1,3,G);R(X+5,Y+9,1,1,'#8a6e1c');R(X+9,Y+9,1,1,'#8a6e1c');R(X+7,Y+7,1,1,'#8a6e1c');R(X+7,Y+11,1,1,'#8a6e1c'); // the sun
    // the pole: a dark-outlined wooden rod slanting down to the right across the cloth's top, snapped at the right end
    for(let i=0;i<15;i++){const x=X+i,y=Y+2+(i>>2);R(x,y,1,3,AP.out);R(x,y+1,1,1,i<2?AP.woodHi:AP.wood)}
    R(X,Y+3,1,1,AP.woodHi);R(X+15,Y+4,1,1,AP.woodHi);R(X+15,Y+6,1,1,AP.woodHi); // a knob on the end; splinters at the break
    return true}
  if(k==='bedroll'){
    // A cultist's bedroll. ED1b (Dec 18, audit: they read as "small brown crates"): a bedroll reads by being laid out
    // flat and long, not stacked, with a pillow at one end and the blanket's top turned back. So: a long, low blanket
    // (15 px) in dull red wool with one pale stripe near the foot, its top folded back in a lighter band by the pillow,
    // a soft pale sack-pillow at the head (rounded corners), and a rumple where someone lay.
    // ED1c (Dec 18, owner: "they're kind of small, make sure bedrolls are as big as the people"): a person is 15 x 18, so the
    // roll is now a body long: 20 x 10 with its outline (18 x 8 inside, was 15 x 5), running 4 px past the tile to the east,
    // and a dark front edge along the bottom so the roll has a little thickness on the floor.
    const C={o:AP.out,w:'#6a4234',L:'#84523f',d:'#4a2c24',s:'#9a8a6a',T:'#9c6a54',k:'#4a2c24',p:'#9a8a6e',P:'#b4a688',q:'#7a6c54'};
    shadow(X+1,Y+12,20,2);
    [' ooooooooooooooooooo','oPPPPoTTkLLLLLLLsLdo','oPpppoTTkwwwwwwwswdo','oPpppoTTkwwLLLwwswdo','oPpppoTTkwwwwwwwswdo',
     'oPpppoTTkwwwwwwwswdo','oqpppoTTkwwwdddwswdo','oqqqqoTTkwwwwwwwswdo',' ooooodddddddddddddo','  ooooooooooooooooo '].forEach((row,j)=>{
      for(let i=0;i<row.length;i++){const c=C[row[i]];if(c)R(X+i,Y+3+j,1,1,c)}});
    return true}
  if(k==='well'){
    // The courtyard well (love pass, Dec 13, owner: "doesn't look great"): drawn pixel by pixel. A ring of separate cut
    // stones seen from above at an angle (lit top-left, mortar between them), the near face in two staggered courses with
    // moss at the foot; inside, the far wall in shadow and dark water with a glint. Over it a little shake roof like the
    // townhouse's on two posts, a log roller with the rope wound on it and an iron crank; the bucket was just drawn up and
    // sits on the rim, wet, the rope running to it. A damp patch of ground round the foot.
    const cx=X+16,cy=Y+19,RX=13,RY=7,IX=7.5,IY=3,FACE=6,ST=[AP.cst,'#64646e',AP.cst,'#52525c'];
    ell(cx+1,cy+FACE+3,16,4,'rgba(0,0,0,0.35)');ell(cx-1,cy+FACE+2,15,3,'rgba(18,24,16,0.35)'); // shadow and damp ground
    if(LINES2&&typeof TOWNPROPS2!=='undefined'){lines2Pic(R,TOWNPROPS2,'well',X,Y);return true} // LINES1 review
    const rim=(dx,dy)=>(dx*dx)/(RX*RX)+(dy*dy)/(RY*RY)<=1,hole=(dx,dy)=>(dx*dx)/(IX*IX)+((dy+1)*(dy+1))/(IY*IY)<=1;
    // the near face: two courses of staggered blocks under the rim's front edge, darker to the right, outlined
    for(let dx=-RX;dx<=RX;dx++){const yb=Math.round(RY*Math.sqrt(Math.max(0,1-(dx*dx)/(RX*RX))));
      for(let j=0;j<=FACE;j++){const yy=cy+yb+j,course=j<3?0:1,bx=Math.floor((dx+RX+(course?3:0))/6),edge=(dx+RX+(course?3:0))%6===0;
        let col=j===FACE||Math.abs(dx)===RX?AP.out:j===3||edge?AP.cstMor:j===0||j===4?AP.cstHi:ST[(bx+course)%4];
        if(col!==AP.out&&col!==AP.cstMor&&dx>5)col=j===0||j===4?AP.cst:AP.cstDk;R(cx+dx,yy,1,1,col)}}
    [[-12,4],[-10,5],[-8,6],[-11,6],[9,6],[-4,6]].forEach(([dx,j])=>R(cx+dx,cy+Math.round(RY*Math.sqrt(1-(dx*dx)/(RX*RX)))+j-1,2,1,AP.moss)); // moss at the foot
    // the rim: cut stones round the ring (12 of them), mortar lines between, outline, lit edge top-left
    for(let dy=-7;dy<=7;dy++)for(let dx=-RX-1;dx<=RX+1;dx++){if(!rim(dx,dy)||hole(dx,dy))continue;
      const out=!rim(dx-1,dy)||!rim(dx+1,dy)||!rim(dx,dy-1)||!rim(dx,dy+1),inner=hole(dx-1,dy)||hole(dx+1,dy)||hole(dx,dy-1)||hole(dx,dy+1);
      const an=Math.atan2(dy/RY,dx/RX),seg=Math.floor((an+Math.PI)/(Math.PI*2)*12+0.5)%12,f=((an+Math.PI)/(Math.PI*2)*12+0.5)%1;
      let col=out||inner?AP.out:f<0.14?AP.cstMor:ST[seg%4];
      if(!out&&!inner&&f>=0.12&&(dy<-2||dx<-8))col=f<0.4?AP.cstHi:col;if(!out&&!inner&&f>=0.12&&dx>6&&dy>-1)col=AP.cstDk;R(cx+dx,cy+dy,1,1,col)}
    // inside: the far wall in shadow (two rows of dark stone), then deep water, a glint, the rope's ripple
    for(let dy=-6;dy<=3;dy++)for(let dx=-9;dx<=9;dx++){if(!hole(dx,dy))continue;
      const top=!hole(dx,dy-1)||!hole(dx,dy-2);R(cx+dx,cy+dy,1,1,top?((dx+20)%4===0?AP.cstMor:'#3a3a44'):!hole(dx,dy+1)?'#0c1a22':'#15303e')}
    R(cx-5,cy,3,1,'#3e6a7c');R(cx-4,cy,1,1,'#7aaabc');R(cx+1,cy+1,2,1,'#244656');
    // two posts up from the rim, the roller between them with the rope wound round its middle, the crank on the right
    [cx-13,cx+11].forEach((px,i)=>{R(px,cy-21,4,24,AP.out);R(px+1,cy-21,2,23,AP.wood);R(px+1,cy-21,1,23,i?AP.wood:AP.woodHi);R(px+2,cy-21,1,23,AP.woodDk);R(px,cy+1,4,2,AP.moss)});
    R(cx-10,cy-16,21,5,AP.out);R(cx-9,cy-15,19,3,AP.wood);R(cx-9,cy-15,19,1,AP.woodHi);R(cx-9,cy-13,19,1,AP.woodDk);
    for(let x=cx-4;x<cx+4;x+=2){R(x,cy-15,1,3,'#a89060');R(x+1,cy-15,1,3,'#7a6844')} // rope turns on the roller
    R(cx+15,cy-15,3,3,AP.out);R(cx+17,cy-15,3,8,AP.out);R(cx+15,cy-14,3,1,AP.iron);R(cx+18,cy-14,1,6,AP.ironHi);R(cx+17,cy-9,3,2,AP.woodDk); // crank
    // the rope off the roller down to the bucket on the rim (front right), the bucket wet and full
    treeLine(R,cx+3,cy-12,cx+7,cy-2,1,'#a89060');
    const bx=cx+5,by=cy-2;R(bx-1,by,8,8,AP.out);R(bx,by+1,6,6,AP.plank);R(bx,by+1,2,6,AP.plankHi);R(bx+5,by+1,1,6,AP.plankDk);
    R(bx,by+2,6,1,AP.iron);R(bx,by+5,6,1,AP.iron);R(bx+1,by+1,4,1,'#2c4a58');R(bx+2,by+1,1,1,'#5a8aa0');R(bx+1,by-2,1,2,AP.iron);R(bx+4,by-2,1,2,AP.iron);R(bx+1,by-3,4,1,AP.iron);
    R(bx+7,by+7,2,1,'#2c4a58'); // a drip on the stone
    // the little roof: shakes in rows like the townhouse's, ridge cap on top, dark fascia and a shadow under the eave
    const rx0=cx-17,rx1=cx+18,rt=cy-29,re=cy-22;R(rx0-1,rt-1,rx1-rx0+2,re-rt+3,AP.out);
    for(let row=0,y=rt+1;y<re;row++,y+=3){for(let x=rx0+(row%2?2:0),i=0;x<rx1;i++){const w=4+Math.floor(ah(i,row,91)*3),c=['#4a2e1a','#3b2616','#5a3a22','#45291a'][Math.floor(ah(i,row,92)*4)];
        R(x,y,Math.min(w-1,rx1-x),3,c);R(x,y,Math.min(w-1,rx1-x),1,'#6e4a2c');if(x+w-1<rx1)R(x+w-1,y,1,3,'#24160c');x+=w}R(rx0,y+2,rx1-rx0,1,'#1e120a')}
    R(rx0-2,rt-3,rx1-rx0+4,4,AP.out);R(rx0-1,rt-2,rx1-rx0+2,2,'#2e1c10');R(rx0-1,rt-2,rx1-rx0+2,1,'#4a2e1a');
    R(rx0,re,rx1-rx0,2,'#24160c');R(rx0+2,re+2,rx1-rx0-4,2,'rgba(0,0,0,0.35)');
    R(rx0+2,re-3,6,2,AP.moss);R(rx0+3,re-3,3,1,'#5f7a4a');R(rx1-9,rt+1,4,1,AP.moss);return true}
  if(k==='book_pyre'){
    // The monks' books, burned before the chapel door: a low heap of charred books, a few pale pages, a small flame (it
    // smoulders; the flame and smoke are drawn live).
    shadow(X+1,Y+12,15,3);R(X+1,Y+7,14,7,AP.out);R(X+2,Y+8,12,5,'#2a2420');[[2,8,5,'#3e2c22'],[7,9,6,'#4a3424'],[4,11,7,'#33261e']].forEach(([x,y,w,c])=>{R(X+x,Y+y,w,2,c);R(X+x,Y+y,w,1,'#1a1412')});
    R(X+4,Y+5,7,3,AP.out);R(X+5,Y+6,5,1,'#3e2c22');R(X+3,Y+12,3,1,'#c8b890');R(X+11,Y+10,3,1,'#d8ccaa');R(X+12,Y+13,2,1,'#c8b890');R(X+6,Y+9,2,1,'#ff6a2a');R(X+10,Y+12,1,1,'#c4471f');return true}
  if(k==='pack'){
    // A pilgrim's pack dropped by the shrine, a walking staff leaning on it.
    shadow(X+2,Y+12,11,2);R(X+3,Y+5,9,9,AP.out);R(X+4,Y+6,7,7,'#7a5a3a');R(X+4,Y+6,2,7,'#8f6c48');R(X+5,Y+4,5,2,AP.out);R(X+6,Y+5,3,1,'#5a4030');
    R(X+4,Y+9,7,1,'#5a4030');for(let j=0;j<16;j++)R(X+13-Math.floor(j/5),Y-3+j,2,1,j%5===0?AP.out:'#8a6a48');return true}
  return false}
// The chapel (v0.62): the landmark of the grounds and the door to Dungeon 1. A long nave running north under a slate roof
// with holes in it, its front gable facing south, and the steeple rising from the front: whole, with one gold-lit window (the
// breadcrumb you see from the road in) and the empty belfry where the fallen bell hung. An arched door sized for people.
// Drawn on its own picture and sorted like a tree, so anyone north of its front wall is behind it and it fades for you.
// The town gatehouse on its own picture (v0.172): drawObj's town_gate drawing, shifted into a canvas with room above for the towers.
function gateImg(o){
  const PAD=GATE2_TAKE?8:4,UP=GATE2_TAKE?24:16,W=o.w*T,H=o.h*T,c=document.createElement('canvas');c.width=W+PAD*2;c.height=H+UP;const g=c.getContext('2d');
  g.translate(PAD-o.x*T,UP-o.y*T);drawObj(g,(x,y,w,h,col)=>{g.fillStyle=col;g.fillRect(x,y,w,h)},o);
  return{c:c,ox:PAD,oy:UP,box:[0,0,c.width-1,c.height-1]}}
// The Ruined Chapel, whose front door is Dungeon 1: a picture from tools/chapel2/draw.py (CHDOOR1), with its shadow on the ground.
function chapelImg(o){
  const PAD=8,UP=72,c=document.createElement('canvas');c.width=o.w*T+PAD*2;c.height=o.h*T+UP+6;const g=c.getContext('2d');
  g.fillStyle='rgba(0,0,0,0.35)';g.fillRect(PAD+6,UP+o.h*T-2,o.w*T-6,5);
  drawPic((x,y,w,h,col)=>{g.fillStyle=col;g.fillRect(x,y,w,h)},CHAPEL2.chapel,PAD,UP);
  return {c:c,ox:PAD,oy:UP,box:null}}
// The stable's three stalls (left edge from the stable's left, or from its right when negative), with the horse that
// looks out over each half door, facing in toward the big door.
const STABLE_STALLS=[{o:5,coat:'chestnut',dir:1},{o:56,coat:'chestnut',dir:-1},{o:-23,coat:'grey',dir:-1}];
// A stall horse's head and neck over its half door (mounts build, v0.223): the top ten rows of the right-hand 15 columns
// of a paddock frame (the same approved head), cut off by the door. G is any frame, read from its bottom row up, so the
// taller toss frames line up; what rises above the opening is hidden behind the wall.
function stallHead(R,sx,wt,coat,dir,G){const r0=G.length-26;
  for(let j=0;j<10;j++)for(let i=0;i<15;i++){const ch=G[j+r0][20+i];if(ch==='.')continue;R(dir<0?sx+17-i:sx+1+i,wt+6+j,1,1,HORSE_PAL[ch])}}
// BLD1 (owner, Dec 20 17:18: "the horses facing our direction, facing south, and their heads coming out the stable"): each stall
// horse looks straight out at you: the ears-to-muzzle rows (1-10, cols 4-16) of its approved front-facing stand frame, centred
// in the 18 x 10 opening, muzzle resting on the door's top rail. Its snort (HS1) is a nod: the head dips dy px and comes back,
// what sinks below the opening hidden behind the door.
// The snort (owner, Dec 20 17:47: "lift their head up and maybe shake back and forth left or right when they whinny"): per toss
// frame [dx, dy]: the head lifts, shakes left then right, settles. What rises above the opening stays behind the lintel.
const STALL_SNORT=[[0,-1],[-1,-2],[1,-2],[0,-1]];
// The head over the door (owner, Dec 20 17:40-17:44: his photo of a horse looking out of a stall, "big horse is a good example";
// "use the size of its head", the approved south-facing mount's): a front-view head like the photo, drawn at the mount head's
// size, a little longer and slimmer (11 x 15, ears to chin): ears up, a white star, a long thin nose that comes out 5 px over the
// door's top board; the neck behind it in the stall's shade sloping down and back to one side (mirrored by dir). Colours from
// each coat's approved front stand frame (L lit, M coat, D shade, F forelock, W muzzle), so each horse stays itself.
const STALL_FACE=['.k.......k.','kLk.....kLk','kLMk...kMLk','.kMLFFFLMk.','.kLLLBLLLk.','.kkLLLLLkk.','.kDMLLLMDk.',
  '..kMLLLMk..','..kDMLMDk..','..kMLLLMk..','...kMBMk...','...kMMMk...','...kWWWk...','...kWkWk...','....kkk....']; // 11 x 15 (owner 17:46: a teeny bit longer, not that thick, nose longer and thinner at the end)
function stallHeadS(R,sx,wt,coat,mv,dir){const dx=mv?mv[0]:0,dy=mv?mv[1]:0;const G=HORSES[coat].s_stand[0],P=HORSE_PAL,left=dir!==-1,hx=left?sx+5:sx+2,
  C={k:P.k,L:P[G[2][8]],M:P[G[10][5]],D:P[G[11][5]],B:P.f,F:P[G[9][6]],W:P[G[13][5]]};
  for(let x=sx;x<sx+18;x++){const d=left?hx+2-x:x-(hx+8);if(d<0)continue;for(let y=wt+10+(d>>1);y<=wt+15;y++)R(x,y,1,1,y===wt+10+(d>>1)?C.D:C.W)} // the neck, back in the shade
  STALL_FACE.forEach((r,j)=>{for(let i=0;i<11;i++){const ch=r[i];if(ch!=='.'&&j+dy>=0)R(hx+i+dx,wt+6+j+dy,1,1,C[ch])}})}
// HS1 (owner, Dec 14): the stall horses snort and toss their heads too. The stable is one cached picture, so a horse
// that is mid-toss is drawn live over it: the dark of its opening is painted back, then the toss frame on top.
// Called from the depth sort in render.js right after the stable picture, at the picture's fade.
function stableStallsInit(A,o){const X=o.x*T+(o.ox||0),W=o.w*T,wt=(o.y+o.h)*T-30;
  STABLE_STALLS.forEach(s=>{const sx=s.o<0?X+W+s.o:X+s.o;(A.stalls=A.stalls||[]).push({obj:o,sx:sx,wt:wt,coat:s.coat,dir:s.dir,x:sx+9,y:wt+12})})}
function drawStallHeads(A,e){if(!A.stalls)return;if(STALL3)return drawStalls3(A,e);const R=(x,y,w,h,c)=>{lx.fillStyle=c;lx.fillRect(x,y,w,h)};lx.globalAlpha=e.a;
  A.stalls.forEach(s=>{if(s.obj!==e.obj)return;stallHeadS(R,s.sx,s.wt,s.coat,s.toss==null?null:STALL_SNORT[tossFrame(s)],s.dir)});
  lx.globalAlpha=1}
// The bell tower's bell swings when it tolls (CR1, Dec 15). The tower is one picture (objImg); while the bell moves, the same
// picture with the bell redrawn tilted takes its place (bellPic, from the depth sort in render.js), so the order, the fade when
// you're behind it and everything round the bell stay as they are. Still bell = the tower's own picture, untouched.
// Hand-drawn tilts, 14 x 10 px, the inside of the arch under the beam (the crown always hangs from the beam's middle). Keys are
// how far it has swung: - left, + right, 3 = the end of a full swing, where it strikes. The raised side shows the dark inside
// of the lip (u); the clapper (k) hangs straight down; at the end of a full swing it rests on the raised lip it has just hit.
const BELL_INK={h:AP.bellHi,b:AP.bell,d:'#5a4810',l:'#6e5814',g:'#4f7a5a',c:'#2a2008',u:'#42340f',k:'#5a4810'};
const BELL_TILT={
  '-3':['.....hhhd.....','...hhhbbd.....','..hhhbbbd.....','.hhhbbbbd.....','hhhbbbbgd.....','lhbggbbbcd....','ullbbbbbcd....','.uullbbbgd....','.bb.uullbd....','..b...........'],
  '-2':['.....hhhd.....','....hhbbd.....','...hhbbbd.....','..hhbbbbd.....','.hhbbbbgd.....','.hhggbbbcd....','lhbbbbbbcd....','uulllbbbgd....','...uulllld....','......kk......'],
  '-1':['.....hhhd.....','....hhbbbd....','...hhbbbbd....','...hhbbbgd....','..hhbbbcbd....','..hhggbbcd....','.lhbbbbbcgd...','.uullllllll...','.........ll...','......kk......'],
  '1':['.....hhhd.....','....hhbbbd....','....hhbbbbd...','....hhbbbgd...','....hhbbbcbd..','....hhggbbcd..','...hhbbbbbcgl.','...bbbllllluu.','...ll.........','......kk......'],
  '2':['.....hhhd.....','.....hhbbd....','.....hhbbbd...','.....hhbbbgd..','.....hhbbbcbd.','....hhggbbbcd.','....hhbbbbbcgl','....hhbbbllluu','....bblluu....','......kk......'],
  '3':['.....hhhd.....','.....hhbbbd...','.....hhbbbbd..','.....hhbbbbgd.','.....hhbbbbcbd','....hhggbbbbcl','....hhbbbbbllu','....hhbbblluu.','....bblluu.bb.','...........b..']};
// js/ambience.js calls this as it books the strokes: ts = when each one sounds, now = when the bell starts to move (audio clock).
// It makes the list of turning points [time, how far]. A real bell sounds once a swing, just as it reaches the end on its way up,
// so each stroke lands the moment the widest tilt first shows: BELL_HIT of the way through that swing, not at its very end.
// One swing per stroke, as long as the gap between them, so the bell and the sound can't drift apart. Afterwards it dies down.
const BELL_HIT=0.81;
function bellToll(o,ts,now){const H=ts.length>1?ts[1]-ts[0]:1.65,late=H*(1-BELL_HIT);
  const K=[[now,0],[Math.max(now+0.3,ts[0]-H*BELL_HIT),-2]];let side=-1,t=0;
  ts.forEach(s=>{side=-side;t=s+late;K.push([t,side*3])});
  [2,1.4,0.9].forEach(a=>{side=-side;t+=H;K.push([t,side*a])});K.push([t+H,0]);o.swing=K}
// Which tilt shows now: slow at each end, fast through the middle.
function bellTilt(o){const K=o.swing;if(!K||!actx)return 0;const t=actx.currentTime;if(t>=K[K.length-1][0]){o.swing=null;return 0}
  let i=0;while(i<K.length-2&&t>=K[i+1][0])i++;const [t0,a]=K[i],[t1,b]=K[i+1],k=Math.max(0,(t-t0)/(t1-t0));
  return Math.round(a+(b-a)*(1-Math.cos(Math.PI*k))/2)}
function bellPic(e){const n=bellTilt(e.obj);if(!n)return e.tree.c;const P=e.tree.bells=e.tree.bells||{};if(P[n])return P[n];
  const c=document.createElement('canvas'),g=c.getContext('2d'),x0=e.obj.x*T+(e.obj.ox||0)+17-e.tree.px,y0=e.obj.y*T-34+23-e.tree.py,G=BELL_TILT[n]; // the arch's inside, in the picture
  c.width=e.tree.c.width;c.height=e.tree.c.height;g.drawImage(e.tree.c,0,0);const R=(x,y,col)=>{g.fillStyle=col;g.fillRect(x0+x,y0+y,1,1)},ink=(x,y)=>G[y]&&G[y][x]&&G[y][x]!=='.';
  for(let y=0;y<10;y++)for(let x=0;x<14;x++)R(x,y,ink(x,y)?BELL_INK[G[y][x]]:ink(x-1,y)||ink(x+1,y)||ink(x,y-1)||ink(x,y+1)?AP.out:'#120f16');
  return P[n]=c}
// The wizard's orb on its stand looks around (ORB1, owner Dec 15): it rests looking ahead, and every once in a while glances to one
// side, then the other, then back. The stand is a still picture with the eye looking ahead; only while it glances is the eye
// drawn over it (from the depth sort in render.js, so whoever stands in front still covers it). Looks only: Math.random, never rng().
let orbPlan=null; // the next look: from when, the wait before it, which side first, how long each glance is held
function orbLook(){if(typeof stoneGaze==='function'&&stoneGaze())return 1; // a quest just turned in: it looks your way (js/anim.js)
  const L=SEEING_STONE.look,r=([a,b])=>a+Math.random()*(b-a),s=L.step;let P=orbPlan;
  if(!P||time<P.t0||time>=P.t0+P.gap+P.a+P.b+s*5)P=orbPlan={t0:time,gap:r(L.gap),side:Math.random()<0.5?-1:1,a:r(L.hold),b:r(L.hold)};
  let t=time-P.t0-P.gap;if(t<0)return 0;
  for(const [at,d] of [[1,s],[2,P.a],[1,s],[0,s],[-1,s],[-2,P.b],[-1,s]]){if(t<d)return at*P.side;t-=d}return 0}
// Its lids (UI4, owner Dec 16): a blink now and then, sometimes a squint. 0 open, 1 squint, 2 shut, 3 half shut.
// PLAY2 (owner, Dec 17): blinks less often (every 5-11 s), and a blink closes in steps, half, shut, half, so it reads as a blink.
const ORB_BLINK=[[0.07,3],[0.19,2],[0.28,3]]; // seconds from the start of the blink, and the lid until then
let orbLidPlan=null;
function orbLid(){let P=orbLidPlan;if(!P||time<P.t0||time>=P.at+P.d){const sq=Math.random()<0.2;P=orbLidPlan={t0:time,at:time+5+Math.random()*6,d:sq?0.9:ORB_BLINK[2][0],k:sq?1:0}}
  if(time<P.at)return 0;if(P.k)return P.k;const t=time-P.at;for(const[e,k]of ORB_BLINK)if(t<e)return k;return 0}
function drawOrbEye(e){const n=orbLook(),lid=orbLid();if(!n&&!lid)return;const S=SEEING_STONE,[px,py,pw,ph]=S.pupil,x=e.px,y=e.py;
  if(lid){for(let r=0;r<ph;r++){const R=S.big[py+r],a=R.indexOf('e'),b=R.lastIndexOf('e'),open=lid===1&&r===1||lid===3&&r>0;lx.fillStyle=open?S.pal.e:r===1?S.pal.k:S.pal['4'];lx.fillRect(x+a,y+py+r,b-a+1,1);if(open){lx.fillStyle=S.pal.p;lx.fillRect(x+px+n,y+py+r,pw,1)}}return}
  lx.fillStyle=S.pal.e;lx.fillRect(x+px,y+py,pw,ph);lx.fillStyle=S.pal.p;lx.fillRect(x+px+n,y+py,pw,ph)}
// A picture as data (js/data/boarcave_*.js, written by tools/picdata.py): rows of palette keys, '.' = nothing. Runs of one
// colour go in one fillRect. X, Y = the object's footprint top-left; the picture sits at ox, oy from there.
const PIC_KEY='0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ!#$%&()*+,-/:;<=>?@[]^_`{|}~'+Array.from({length:0xC0},(_,i)=>i+0xC0).filter(c=>c<0x180&&c!==0xD7&&c!==0xF7).map(c=>String.fromCharCode(c)).join('');
function drawPic(R,P,X,Y){if(!P)return;for(let y=0;y<P.rows.length;y++){const r=P.rows[y];for(let x=0;x<r.length;){const c=r[x];let n=1;while(x+n<r.length&&r[x+n]===c)n++;
  if(c!=='.')R(X+P.ox+x,Y+P.oy+y,n,1,P.pal[PIC_KEY.indexOf(c)]);x+=n}}}
function drawObj(g,R,o){
  const X=o.x*T+(o.ox||0),Y=o.y*T,W=o.w*T,H=o.h*T,k=o.kind;
  const shadow=(x,y,w,h)=>{g.fillStyle='rgba(0,0,0,0.35)';g.fillRect(x,y,w,h)};
  const bricks=(x,y,w,h,base,hi)=>{R(x,y,w,h,base);for(let yy=0;yy<h;yy+=4){R(x,y+yy,w,1,AP.mortar);const off=(yy/4)%2?4:0;for(let xx=off;xx<w;xx+=8)R(x+xx,y+yy,1,4,AP.mortar);if(hi)for(let xx=off+1;xx<w;xx+=8)R(x+xx,y+yy+1,3,1,hi)}};
  if(tun2On(PAINT_A)&&!(OLD3&&/^(gnaw_pile|gnawed_bones|stalagmite)$/.test(o.kind)&&o3Prop(PAINT_A,o))&&tun2Obj(R,o,X,Y))return; // TUN1/PROP1 draft
  if(k==='frog_rock'){drawFrogRock(R,X,Y);return}
  if(chap3Obj(R,o,X,Y))return; // CHAP3 draft
  if(o.cp){cpPic(R,X,Y,o.cp);return}
  const dp=!(k==='carpet'&&carpetSunk(PAINT_A,o))&&d1Prop(PAINT_A,o);if(dp){d1PropPic(R,X,Y,dp,shadow);return}
  if(drawTownProp(g,R,o,X,Y,W,H,shadow))return;
  if(drawChapelProp(g,R,o,X,Y,W,H,shadow))return;
  if(drawDungeonProp(g,R,o,X,Y,W,H,shadow))return;
  if(drawCryptProp(g,R,o,X,Y,W,H,shadow))return;
  if(k==='bell_tower'){
    // Broken stone bell tower: it rises well above its footprint; the right side of the top has crumbled away (rubble lies at its foot).
    const top=Y-34;shadow(X+3,Y+H-4,W,5);
    // Drawn on its own small canvas first so the crumbled corner can be cut away without cutting the ground behind it.
    const tc=document.createElement('canvas');tc.width=W+2;tc.height=H+36;const t2=tc.getContext('2d');
    const TR=(x,y,w,h,col)=>{t2.fillStyle=col;t2.fillRect(x-X+1,y-top+1,w,h)};
    TR(X-1,top-1,W+2,H+35,AP.out);
    TR(X,top,W,H+34,AP.brick);for(let yy=0;yy<H+34;yy+=4){TR(X,top+yy,W,1,AP.mortar);const off=(yy/4)%2?4:0;for(let xx=off;xx<W;xx+=8){TR(X+xx,top+yy,1,4,AP.mortar);TR(X+xx+1,top+yy+1,3,1,AP.brickHi)}}
    TR(X,top,3,H+34,AP.brickHi);TR(X+W-4,top,4,H+34,AP.stoneDk2);
    [[W-12,0,13,6],[W-8,6,9,5],[W-4,11,5,4]].forEach(([dx,dy,w,h])=>t2.clearRect(dx+1,dy,w+1,h+1));
    TR(X+W-13,top+6,1,1,AP.out);TR(X+W-12,top+6,4,1,AP.out);TR(X+W-9,top+11,5,1,AP.out);TR(X+W-5,top+15,5,1,AP.out);TR(X+W-13,top,1,6,AP.out);TR(X+W-9,top+6,1,5,AP.out);TR(X+W-5,top+11,1,4,AP.out);
    g.drawImage(tc,X-1,top-1);
    // cornice band and belfry arch with the bell
    R(X-1,top+12,W-8,3,AP.stoneDk2);R(X,top+12,W-10,1,AP.stone);
    R(X+16,top+17,16,17,AP.out);R(X+17,top+19,14,14,'#120f16');R(X+18,top+18,12,1,AP.out);
    // The bell (redrawn v0.49.1, owner: the old tilted lump didn't read): an old bronze bell hanging from a wooden beam,
    // round-shouldered crown, a waist, a flared lip and the clapper showing under it. Light on the left, green patina
    // spots and one crack up from the lip, so it reads as a bell first and an old one second.
    R(X+17,top+20,14,3,AP.out);R(X+17,top+21,14,1,AP.wood);R(X+23,top+22,2,2,AP.out);
    const bx0=X+24;[[2,0],[3,1],[3,2],[3,3],[4,4],[4,5],[5,6],[5,7]].forEach(([hw,j],_,a)=>{const y=top+23+j;R(bx0-hw-1,y,hw*2+2,1,AP.out)});
    R(bx0-6,top+31,12,1,AP.out);
    [[2,0],[3,1],[3,2],[3,3],[4,4],[4,5],[5,6]].forEach(([hw,j])=>{const y=top+23+j;R(bx0-hw,y,hw*2,1,AP.bell);R(bx0-hw,y,2,1,AP.bellHi);R(bx0+hw-1,y,1,1,'#5a4810')});
    R(bx0-5,top+30,10,1,'#6e5814');R(bx0-5,top+30,2,1,AP.bell); // the lip band
    R(bx0-1,top+23,2,1,AP.bellHi);R(bx0+2,top+26,1,1,'#4f7a5a');R(bx0-2,top+28,2,1,'#4f7a5a');R(bx0+3,top+29,1,1,'#4f7a5a'); // shine and patina
    R(bx0+1,top+27,1,1,'#2a2008');R(bx0+2,top+28,1,2,'#2a2008'); // the crack
    R(bx0-1,top+32,2,1,'#5a4810'); // the clapper's tip under the lip
    // slit window and wooden door at ground level
    R(X+8,Y-4,2,6,'#120f16');R(X+38,Y+2,2,6,'#120f16');
    // (Heart pass, v0.49: the door is person-height now, 26 px for the 24 px characters, with an arched stone head)
    R(X+17,Y+H-26,14,26,AP.out);R(X+18,Y+H-24,12,24,AP.wood);R(X+18,Y+H-24,12,2,AP.woodDk);[20,23,26].forEach(x=>R(X+x,Y+H-22,1,22,AP.woodDk));R(X+18,Y+H-15,12,1,AP.woodDk);R(X+27,Y+H-12,1,2,AP.bellHi);
    R(X+16,Y+H-28,16,3,AP.stoneDk2);R(X+17,Y+H-28,14,1,AP.stone);R(X+19,Y+H-30,10,2,AP.stoneDk2);R(X+20,Y+H-30,8,1,AP.stone);
    // ivy on the shady side
    // Heart pass (v0.49): a long crack running down from the broken corner, moss along the cornice and the foot.
    treeLine(R,X+W-14,top+15,X+W-18,top+24,1,AP.stoneDk2);treeLine(R,X+W-18,top+24,X+W-15,top+33,1,AP.stoneDk2);R(X+W-16,top+28,2,1,AP.stoneDk2);
    R(X+2,top+11,6,1,AP.moss);R(X+3,top+10,3,1,'#5f7a4a');R(X+2,Y+H-2,7,2,AP.moss);R(X+3,Y+H-3,3,1,'#5f7a4a');R(X+W-11,Y+H-2,6,2,AP.moss);
    for(let i=0;i<10;i++){const yy=Y+H-6-Math.floor(ah(o.x,i,11)*30),xx=X+W-6+Math.floor(ah(o.y,i,12)*5);R(xx,yy,2,1,AP.moss);R(xx,yy+1,1,1,'#33402c')}
    return}
  if(k==='crypt_mouth'){
    // Stone crypt front: a pediment roof on two pillars, steps down into cold blue light.
    const top=Y-14;shadow(X+3,Y+H-3,W,4);
    R(X-1,top+9,W+2,H+6,AP.out);bricks(X,top+10,W,H+4,AP.stoneDk2,AP.brick);
    for(let row=0;row<12;row++){const half=Math.round(row*(W/2+3)/11);R(X+W/2-half-1,top-2+row,2*half+2,1,AP.out);if(row>0)R(X+W/2-half,top-2+row,2*half,1,row%3===0?AP.stoneHi:AP.stone)}
    R(X-3,top+9,W+6,3,AP.out);R(X-2,top+10,W+4,1,AP.stoneHi);
    [[6],[W-14]].forEach(([px])=>{R(X+px-1,top+12,10,H+2,AP.out);R(X+px,top+12,8,H+1,AP.stone);R(X+px,top+12,3,H+1,AP.stoneHi);R(X+px+6,top+12,2,H+1,AP.stoneDk)});
    const dx=X+W/2-12,dy=Y+10;R(dx-1,dy-2,26,H-8,AP.out);R(dx,dy,24,H-10,'#07060a');
    for(let i=0;i<4;i++){R(dx+2+i,dy+H-14-i*4+3,20-i*2,2,i%2?'#2a3a6a':'#1d2a50')}
    R(dx+2,dy+1,20,4,'#3a55a0');R(dx+4,dy+2,16,1,'#6f8fe0');
    R(X+W/2-6,top+2,12,4,AP.out);R(X+W/2-5,top+3,10,2,AP.stoneDk);R(X+W/2-1,top+3,2,2,AP.bellHi); // carved crest with a gold glint

    // Heart pass (v0.49): moss on the pediment and cornice, dead ivy hanging off the left pillar, a crack in the right one,
    // and moss creeping up from the foot of both.
    R(X+4,top+8,8,1,AP.moss);R(X+6,top+7,3,1,'#5f7a4a');R(X+W-14,top+5,6,1,AP.moss);R(X-1,top+10,6,1,AP.moss);R(X+W-6,top+10,5,1,AP.moss);
    for(let i=0;i<9;i++){const yy=top+12+Math.floor(ah(o.x,i,93)*(H+1)),xx=X+5+Math.floor(ah(o.y,i,94)*4);R(xx,yy,1,2,i%3?'#5a5a3a':AP.moss)}
    R(X+W-10,top+16,1,3,AP.stoneDk2);R(X+W-9,top+19,1,3,AP.stoneDk2);R(X+W-10,top+22,1,2,AP.stoneDk2);
    R(X+5,Y+H-2,5,2,AP.moss);R(X+W-13,Y+H-2,4,2,AP.moss);R(X+W-12,Y+H-3,2,1,'#5f7a4a');
    return}
  if(k==='mausoleum'){
    // Family tomb (Heart pass, v0.49): an iron-barred door you could walk through (the old one was waist-high), a carved
    // lintel, rain streaks under the eaves, a crack, moss along the roof and the foot, and a stone urn of dead stalks.
    const top=Y-14,cx=X+W/2,v=ah(o.x,o.y,90);shadow(X+3,Y+H-3,W,4);
    R(X-1,top+5,W+2,H+10,AP.out);bricks(X,top+6,W,H+8,AP.stoneDk,AP.stone);R(X,top+6,2,H+8,AP.stone);
    for(let i=0;i<W/2+3;i++)R(X+W/2-i-1,Math.floor(top+i/2.6-2),2*i+2,1,i>=W/2+2?AP.out:i%3===0?AP.stoneHi:AP.stone);
    R(X-2,top+5,W+4,2,AP.out);R(X-1,top+5,W+2,1,AP.stoneHi);
    [[5,9],[13,6],[34,11],[42,7]].forEach(([sx,l])=>R(X+sx,top+7,1,l,AP.stoneDk2)); // rain streaks
    R(X+3,top+4,7,1,AP.moss);R(X+5,top+3,3,1,'#5f7a4a');R(X+W-12,top+4,6,1,AP.moss);R(X+18,top+1,4,1,AP.moss); // moss on the eaves
    R(cx-9,Y+H-28,18,3,AP.out);R(cx-8,Y+H-27,16,2,AP.stoneHi);[-6,-2,2].forEach(x=>R(cx+x,Y+H-26,3,1,AP.stoneDk)); // lintel with worn letters
    R(cx-7,Y+H-25,14,25,AP.out);R(cx-6,Y+H-24,12,24,'#0a080e');R(cx-5,Y+H-5,10,2,'#1c1826');R(cx-4,Y+H-9,8,2,'#16131e'); // dark inside, steps going down
    [-5,-2,1,4].forEach(x=>{R(cx+x,Y+H-24,1,24,AP.ironHi);R(cx+x,Y+H-25,1,1,AP.ironTip)});R(cx-6,Y+H-18,12,1,AP.ironHi);R(cx-6,Y+H-17,12,1,AP.iron);
    if(v<0.5){R(X+W-9,top+16,1,3,AP.stoneDk2);R(X+W-8,top+19,1,3,AP.stoneDk2);R(X+W-9,top+22,1,2,AP.stoneDk2)} // a crack
    else{for(let i=0;i<7;i++){const yy=top+9+Math.floor(ah(o.x,i,91)*20),xx=X+2+Math.floor(ah(o.y,i,92)*4);R(xx,yy,2,1,AP.moss);R(xx,yy+1,1,1,'#33402c')}} // ivy
    R(X+2,Y+H-2,5,2,AP.moss);R(X+3,Y+H-3,2,1,'#5f7a4a');R(X+W-6,Y+H-2,4,2,AP.moss);
    const ux=v<0.5?cx+10:cx-15; // the urn sits to one side of the door
    R(ux,Y+H-8,5,7,AP.out);R(ux+1,Y+H-7,3,5,AP.stone);R(ux+1,Y+H-7,1,5,AP.stoneHi);R(ux-1,Y+H-8,7,1,AP.out);
    R(ux+1,Y+H-12,1,4,'#6a5a3a');R(ux+3,Y+H-11,1,3,'#6a5a3a');R(ux+2,Y+H-13,1,2,'#7a6a48');return}
  if(k==='shack'){
    // Gravedigger's shack, rebuilt (v0.82, owner: the little shacks could look a lot better). Drawn like a real timber
    // hut in 3/4 view: a stone footing, a board wall between two corner posts, and a big roof of wooden shakes seen
    // from above, overhanging the wall with a shadow under the eaves (the old roof was a thin strip, so it read as a box).
    // Still the person-sized door, the lit window with a shutter hanging off, his woodpile and spade, a rain barrel at
    // the corner and a bucksaw hung on the wall. Smoke from the stone chimney is drawn live (world.js).
    const base=Y+H,wallTop=Y+12,eave=Y+15,ridge=Y-20;shadow(X-2,base-2,W+6,5);
    // stone footing
    R(X-1,base-6,W+2,6,AP.out);for(let x=0,i=0;x<W;i++){const w=5+Math.floor(ah(o.x+i,1,81)*4);R(X+x,base-5,w-1,4,i%2?AP.stoneDk:AP.stone);R(X+x,base-5,w-1,1,AP.stoneHi);x+=w}
    // the board wall, darker and damp toward the foot, nail heads, a beam across
    R(X-1,wallTop,W+2,base-6-wallTop,AP.out);
    for(let x=0,i=0;x<W;x+=5,i++){const c=['#5a4030','#523a2b','#614634','#4e3828'][Math.floor(ah(o.x,i,82)*4)];R(X+x,wallTop,4,base-6-wallTop,c);R(X+x,wallTop,1,base-6-wallTop,'#6e523c');R(X+x+4,wallTop,1,base-6-wallTop,'#2e2018');R(X+x+2,base-13,1,1,'#2e2018');R(X+x+2,eave+5,1,1,'#2e2018')}
    R(X,base-12,W,6,'rgba(20,14,10,0.35)');R(X,base-21,W,3,AP.out);R(X,base-20,W,1,AP.woodHi);
    [X-2,X+W-3].forEach(px=>{R(px,wallTop,5,base-6-wallTop,AP.out);R(px+1,wallTop,3,base-6-wallTop,'#3e2c1e');R(px+1,wallTop,1,base-6-wallTop,'#5a4030')}); // corner posts
    R(X+28,eave+6,1,14,'#6e523c');R(X+29,eave+6,1,14,'#1e140e'); // one sprung board
    // the roof: rows of overlapping shakes, each lit on its top edge with a dark line under each row
    const rx0=X-5,rx1=X+W+5;R(rx0-1,ridge-1,rx1-rx0+2,eave-ridge+3,AP.out);
    for(let row=0,y=ridge+1;y<eave;row++,y+=4){for(let x=rx0+(row%2?3:0),i=0;x<rx1;i++){const w=5+Math.floor(ah(i,row,83)*3),c=['#4a2e1a','#3b2616','#5a3a22','#45291a'][Math.floor(ah(i,row,84)*4)];
        R(x,y,Math.min(w-1,rx1-x),4,c);R(x,y,Math.min(w-1,rx1-x),1,'#6e4a2c');R(x+w-1,y,1,4,'#24160c');x+=w}
      R(rx0,y+3,rx1-rx0,1,'#1e120a')}
    R(rx0-2,ridge-3,rx1-rx0+4,4,AP.out);R(rx0-1,ridge-2,rx1-rx0+2,2,'#2e1c10');R(rx0-1,ridge-2,rx1-rx0+2,1,'#4a2e1a'); // ridge cap
    R(rx0,eave,rx1-rx0,2,'#24160c');R(X,eave+2,W,3,'rgba(0,0,0,0.4)'); // fascia and the shadow under the eaves
    R(X+8,ridge+18,7,6,AP.out);R(X+9,ridge+19,5,4,'#120b06');R(X+10,ridge+20,1,3,'#4a2e1a');R(X+16,ridge+24,6,3,'#5a3a22'); // a missing shake (rafter showing) and one slipped
    [[X-3,eave-5,10,3],[X+2,eave-2,5,2],[X+22,ridge+2,8,2],[X+48,eave-6,9,3]].forEach(([x,y,w,h])=>{R(x,y,w,h,AP.moss);R(x+1,y,w-3,1,'#5f7a4a')});
    // stone chimney up through the roof near the ridge (smoke comes from its top)
    const cx0=X+W-10;R(cx0-1,Y-14,10,20,AP.out);for(let y=Y-13;y<Y+5;y+=3)for(let x=cx0+((y-Y)%2?0:2);x<cx0+8;x+=4)R(x,y,3,2,ah(x,y,85)<0.5?AP.stone:AP.stoneDk);
    R(cx0,Y-13,8,1,AP.stoneHi);R(cx0-2,Y-15,12,3,AP.out);R(cx0-1,Y-14,10,1,AP.stoneDk);R(cx0+2,Y-15,4,1,'#0a0806');
    // door: frame, plank door with a Z brace and iron ring, a stone step
    const dx=X+36,dy=base-30;R(dx-2,dy-3,18,3,AP.out);R(dx-1,dy-2,16,1,AP.woodHi);R(dx-2,dy,2,24,'#2e2018');R(dx+14,dy,2,24,'#2e2018');
    R(dx,dy,14,24,AP.out);R(dx+1,dy+1,12,23,'#5a4030');R(dx+4,dy+1,1,23,'#3b2a1e');R(dx+8,dy+1,1,23,'#3b2a1e');R(dx+1,dy+3,12,2,AP.woodHi);R(dx+1,dy+18,12,2,AP.woodHi);
    treeLine(R,dx+2,dy+17,dx+11,dy+6,1,AP.woodHi);R(dx+10,dy+12,2,2,AP.bellHi);
    R(dx-2,base-6,18,4,AP.out);R(dx-1,base-6,16,3,AP.stone);R(dx-1,base-6,16,1,AP.stoneHi);
    // window: frame, lit panes with a cross, a sill, the left shutter open, the right one hanging from one hinge
    const wx=X+9,wy=eave+5;R(wx-1,wy-1,14,12,AP.out);R(wx,wy,12,10,'#ffb860');R(wx,wy+5,12,5,'#e08a3a');R(wx+6,wy,1,10,AP.out);R(wx,wy+4,12,1,AP.out);R(wx+1,wy,2,1,'#ffe0a0');
    R(wx-2,wy+10,16,2,AP.out);R(wx-1,wy+10,14,1,AP.woodHi);
    R(wx-6,wy-1,5,12,AP.out);R(wx-5,wy,3,10,AP.woodDk);R(wx+13,wy+2,5,11,AP.out);R(wx+14,wy+3,3,9,AP.woodDk);R(wx+14,wy+3,1,9,AP.wood);
    // a bucksaw hung on the wall between the window and the door
    R(X+25,eave+7,9,1,AP.out);R(X+25,eave+7,1,8,AP.out);R(X+33,eave+7,1,8,AP.out);R(X+25,eave+14,9,1,'#9a98a4');R(X+29,eave+6,1,2,'#2e2018');
    // rain barrel at the left corner, woodpile under the window, the spade by the door
    const bx=X-4;R(bx,base-14,10,15,AP.out);R(bx+1,base-13,8,13,'#4e3828');R(bx+1,base-13,2,13,'#6a4c36');R(bx,base-11,10,1,AP.iron);R(bx,base-4,10,1,AP.iron);R(bx+1,base-14,8,2,'#1a2830');R(bx+2,base-14,3,1,'#3a5260');
    R(X+9,base+2,22,1,'rgba(0,0,0,0.45)');
    for(let j=0;j<3;j++)for(let i=0;i<4-j;i++){const lx2=X+10+i*5+j*2,ly=base-3-j*4;R(lx2,ly,5,4,AP.out);R(lx2+1,ly+1,3,2,'#a88a64');R(lx2+2,ly+1,1,1,'#7a5a42')}
    R(X+51,base+2,9,1,'rgba(0,0,0,0.45)');
    treeLine(R,X+58,base-25,X+55,base-6,3,AP.out);treeLine(R,X+58,base-24,X+55,base-6,1,AP.woodHi);R(X+56,base-26,5,2,AP.out);R(X+57,base-26,3,1,AP.wood);
    R(X+52,base-7,6,9,AP.out);R(X+53,base-6,4,7,AP.stone);R(X+53,base-6,1,6,AP.stoneHi);return}
  if(k==='flowers'){
    // Small story (Heart pass, v0.49): fresh flowers and a stub of candle at the foot of one grave. Someone still visits.
    R(X+2,Y+1,1,5,'#3e5a32');R(X+4,Y,1,6,'#3e5a32');R(X+6,Y+2,1,4,'#3e5a32');R(X+3,Y+5,4,1,'#6a3a4a'); // stems tied with a ribbon
    [[1,0,'#e8e0f0'],[2,-1,'#e8e0f0'],[4,-2,'#c05a6a'],[5,-1,'#c05a6a'],[6,1,'#e8e0f0'],[7,0,'#d8c060']].forEach(([x,y,col])=>{R(X+x,Y+y,2,2,AP.out);R(X+x,Y+y,1,1,col)});
    R(X+10,Y+1,4,6,AP.out);R(X+11,Y+2,2,4,'#e8dcc0');R(X+11,Y+5,2,1,'#b8ad90');R(X+9,Y+6,6,1,'#b8ad90');return}
  if(k==='shovel'){
    // The gravedigger's spade left standing in the dirt he dug out of the open grave beside it.
    // (v0.49.1, owner: it floated) the blade is driven into the pile, so the dirt is drawn over its lower half,
    // and the pile casts a shadow on the grass.
    R(X+1,Y+15,14,1,'rgba(0,0,0,0.45)');
    R(X+7,Y-10,3,18,AP.out);R(X+8,Y-9,1,17,AP.woodHi);R(X+5,Y-12,7,3,AP.out);R(X+6,Y-11,5,1,AP.wood);
    R(X+5,Y+5,7,6,AP.out);R(X+6,Y+6,5,4,AP.stone);R(X+6,Y+6,5,1,AP.stoneHi);
    R(X+4,Y+7,8,1,AP.out);R(X+2,Y+8,12,1,AP.out);R(X+1,Y+9,14,5,AP.out);R(X+2,Y+14,12,1,AP.out); // a rounded heap, not a box
    R(X+5,Y+8,6,1,AP.dirtHi);R(X+3,Y+9,10,1,AP.dirtHi);R(X+2,Y+10,12,4,AP.dirt);R(X+4,Y+10,4,1,AP.dirtHi);
    R(X+3,Y+12,2,1,'#2a221c');R(X+10,Y+11,2,1,'#2a221c');R(X+7,Y+13,1,1,AP.dirtHi);return}
  // ---- The half-dug grave (love pass v0.111, owner's mark G4): the middle of the graveyard was empty, so the
  // gravedigger's work-in-progress sits there. A fresh hole half dug, the spade left in the heap, a barrow of dirt, a plain
  // pine box waiting on its lowering ropes with an unnamed cross laid on the lid, and his lantern still burning on the
  // grass. He left in a hurry: the corpses walk here. Fresh dirt is warmer and lighter than the old grave mounds so it reads
  // as just dug. Refs: "pixel grave digging", "pixel wheelbarrow", "video game coffin" (hexagon lid = coffin).
  if(k==='fresh_dig'){
    const FD='#5a4632',FH='#76603f',FK='#2e241a';
    // trampled ground and dirt kicked about round the hole
    [[0,1],[1,12],[4,15],[14,15],[21,14],[30,1],[31,13],[26,15],[9,0],[17,-1]].forEach(([x,y])=>{R(X+x,Y+y,2,1,FD);R(X+x,Y+y,1,1,FH)});
    // the hole: ragged rim, the far wall in raw earth (3/4 view: you see the side away from you), a shallow floor (half dug)
    R(X+2,Y+2,28,12,AP.out);R(X+1,Y+4,1,8,AP.out);R(X+30,Y+3,1,9,AP.out);
    R(X+3,Y+3,26,4,FK);R(X+3,Y+3,26,1,FD);R(X+5,Y+5,6,1,'#3a2e22');R(X+16,Y+4,7,1,'#3a2e22');R(X+12,Y+6,2,1,'#6a6470'); // strata and a stone in the wall
    R(X+3,Y+7,26,6,'#1a1510');R(X+6,Y+9,7,2,'#241c14');R(X+18,Y+10,6,2,'#241c14');R(X+24,Y+8,3,1,FK); // the floor, dug unevenly
    R(X+2,Y+13,28,1,FD);R(X+5,Y+13,4,1,FH);R(X+19,Y+13,5,1,FH); // the near lip, crumbling
    R(X+8,Y+2,3,1,FH);R(X+22,Y+2,4,1,FD);
    // the heap at the east end: a rounded mound (not a box), higher than the old graves, clods and a pale root in it
    const hx=X+32,hc=hx+8;R(hx,Y+14,17,2,'rgba(0,0,0,0.4)');
    for(let y=1;y<=14;y++){const t=(14-y)/14,hw=Math.round(8.5*Math.sqrt(Math.max(0,1-t*t)));R(hc-hw-1,Y+y,hw*2+2,1,AP.out)}
    for(let y=2;y<=13;y++){const t=(14-y)/14,hw=Math.round(8.5*Math.sqrt(Math.max(0,1-t*t)))-1;if(hw<1)continue;
      R(hc-hw,Y+y,hw*2,1,y<4?FH:y<10?FD:'#4a3a2a');R(hc-hw,Y+y,Math.max(1,Math.round(hw*0.6)),1,y<7?FH:FD)} // lit from the top left
    R(hc-5,Y+6,2,1,FK);R(hc+3,Y+9,2,1,FK);R(hc-2,Y+11,2,1,FK);R(hc+5,Y+5,2,1,'#6a6470');R(hc-4,Y+8,2,1,FH);
    R(hc-1,Y+7,4,1,'#9a8a66');R(hc+2,Y+6,1,1,'#9a8a66'); // a root he cut through
    R(hx-3,Y+10,4,3,AP.out);R(hx-2,Y+10,3,2,FD);R(hx-2,Y+10,2,1,FH); // dirt spilling back toward the hole
    if(o.opt==='old')return; // GD1: an old open grave, nobody digging: no spade
    // the spade driven into the heap at a lean, blade buried, a T grip on top
    treeLine(R,hx+11,Y-12,hx+9,Y+3,3,AP.out);treeLine(R,hx+11,Y-12,hx+9,Y+3,1,AP.woodHi);R(hx+8,Y-14,6,3,AP.out);R(hx+9,Y-13,4,1,AP.wood);
    R(hx+6,Y+2,6,3,AP.out);R(hx+7,Y+3,4,1,AP.stoneHi);R(hx+6,Y+4,6,2,FD);R(hx+7,Y+4,3,1,FH);return}
  if(k==='barrow'){
    // His wheelbarrow, seen from the side: wheel at the front toward the hole, a sloped iron tub heaped with dirt, long
    // handles back to a leg on the grass.
    R(X+1,Y+14,15,2,'rgba(0,0,0,0.4)');
    treeLine(R,X+11,Y+7,X+16,Y+10,2,AP.out);treeLine(R,X+11,Y+7,X+15,Y+9,1,AP.woodHi);R(X+11,Y+9,2,6,AP.out);R(X+11,Y+10,1,4,AP.woodDk); // handle, leg
    for(let y=0;y<8;y++){const l=X+3+Math.max(0,4-y),r=X+13-Math.floor(y/3);R(l-1,Y+3+y,r-l+2,1,AP.out);if(y<7)R(l,Y+3+y,r-l,1,y<1?AP.ironTip:y<4?'#4e4e58':'#3a3a44')} // tub, front sloping to the wheel
    R(X+3,Y+1,10,3,AP.out);R(X+4,Y,8,2,AP.out);R(X+5,Y,6,2,'#76603f');R(X+4,Y+2,8,1,'#5a4632');R(X+9,Y+1,1,1,'#2e241a'); // dirt over the rim
    R(X+1,Y+8,5,7,AP.out);R(X,Y+9,7,5,AP.out);R(X+2,Y+9,3,5,AP.woodDk);R(X+1,Y+10,5,3,AP.woodDk);R(X+2,Y+9,3,1,AP.woodHi);R(X+3,Y+11,1,1,AP.ironHi); // the wheel and its hub
    return}
  if(k==='pine_box'){
    // A plain pine coffin waiting beside the hole: the six-sided lid that says "coffin" at a glance, two lowering ropes
    // under it with their ends on the grass, and a bare wooden cross laid on the lid: no name carved yet.
    const P='#8a6a48',PH='#a8845a',PK='#5a4030';R(X+2,Y+13,30,3,'rgba(0,0,0,0.4)');
    const prof=x=>x<7?Math.round((7-x)*0.5):Math.round((x-7)*0.15); // inset from top and bottom: widest at the shoulders
    for(let x=0;x<30;x++){const i=prof(x);R(X+1+x,Y+i-1,1,14-2*i+3,AP.out)}
    for(let x=1;x<29;x++){const i=prof(x);R(X+1+x,Y+i,1,12-2*i,P);R(X+1+x,Y+i,1,1,PH);R(X+1+x,Y+12-i,1,2,PK)}
    R(X+3,Y+6,26,1,PK);R(X+5,Y+3,1,1,AP.out);R(X+27,Y+4,1,1,AP.out);R(X+5,Y+9,1,1,AP.out);R(X+27,Y+8,1,1,AP.out); // plank seam and nails
    [[8,'#6e5c40'],[22,'#6e5c40']].forEach(([x,c])=>{R(X+x,Y,1,14,c);R(X+x-1,Y-1,2,1,c);R(X+x+1,Y+14,2,1,c)}); // ropes, ends on the grass
    R(X+13,Y+5,11,3,AP.out);R(X+14,Y+6,9,1,PH);R(X+16,Y+3,3,7,AP.out);R(X+17,Y+4,1,5,PH); // the bare cross on the lid
    return}
  if(k==='ground_lantern'){ // LAMP3 (owner, Dec 24): the hand lantern, a picture (js/data/handlantern.js); the cave's one was dropped and gnawed at
    const L=HANDLAMP.looks[o.opt==='rats'?'rats':'grave'],P=HANDLAMP.pal,x0=X+L.ox,y0=Y+L.oy,put=(x,y,r)=>{for(let i=0;i<r.length;i++)if(r[i]!=='.')R(x+i,y,1,1,P[r[i]])};
    shadow(X+2,Y+13,13,3);loose(()=>L.floor.forEach(f=>put(x0+f[0],y0+f[1],f[2])));L.rows.forEach((r,y)=>put(x0,y0+y,r));return}
  if(k==='statue'){
    // Weathered angel on a plinth (Heart pass, v0.49): its right wing has broken off at the tip (the piece lies on the
    // plinth), dark rain streaks run down it, lichen on the robe, moss on the plinth and the wing tops.
    shadow(X+2,Y+13,14,3);R(X+1,Y+8,14,7,AP.out);R(X+2,Y+9,12,5,AP.stoneDk);R(X+2,Y+9,12,1,AP.stone);
    R(X+5,Y-10,6,19,AP.out);R(X+6,Y-9,4,17,AP.stone);R(X+6,Y-9,1,17,AP.stoneHi);R(X+6,Y-13,4,4,AP.out);R(X+7,Y-12,2,2,AP.stoneHi);
    R(X,Y-8,6,8,AP.out);R(X+1,Y-7,4,6,AP.stoneHi);R(X+10,Y-5,5,5,AP.out);R(X+11,Y-4,3,3,AP.stone);
    R(X+8,Y-8,1,6,AP.stoneDk);R(X+9,Y-2,1,4,AP.stoneDk);R(X+7,Y+1,2,1,'#a8a48a');R(X+8,Y+4,1,1,'#a8a48a');
    R(X+1,Y-8,3,1,AP.moss);R(X+2,Y+9,4,1,AP.moss);R(X+3,Y+12,2,1,AP.moss);R(X+11,Y+8,3,2,AP.out);R(X+12,Y+8,1,1,AP.stoneHi);return}
  if(k==='throne'&&throneOn(PAINT_A)){ctPic(R,X,Y,'throne');return}
  if(k==='throne'){
    // The Skeleton King's throne: a high-backed stone seat on a dais, a skull on the crest.
    shadow(X+2,Y+H-3,W-2,4);R(X,Y+H-8,W,8,AP.out);R(X+1,Y+H-7,W-2,6,AP.stoneDk);R(X+1,Y+H-7,W-2,1,AP.stone);
    const cx=X+W/2;R(cx-9,Y-12,18,30,AP.out);R(cx-8,Y-11,16,28,AP.stoneDk2);R(cx-8,Y-11,2,28,AP.stoneDk);R(cx-6,Y-9,12,14,'#1c1924');
    R(cx-12,Y+8,6,10,AP.out);R(cx-11,Y+9,4,8,AP.stoneDk);R(cx+6,Y+8,6,10,AP.out);R(cx+7,Y+9,4,8,AP.stoneDk);
    R(cx-8,Y+11,16,6,AP.out);R(cx-7,Y+12,14,4,'#3d2a63');R(cx-7,Y+12,14,1,'#5a3f8a');
    R(cx-3,Y-16,6,6,AP.out);R(cx-2,Y-15,4,4,AP.bone);R(cx-2,Y-13,1,1,AP.out);R(cx+1,Y-13,1,1,AP.out);return}
  if(k==='campfire'){
    // A campfire: stones round an ash bed and logs (the flame is drawn live in world.js).
    // OLD1 (Dec 20): the campfire is one of four pictures (cf2Take); the flame is drawn live after the light (world.js cf2Flame).
    {const CF=cf2Take(o.look),B=CF.base,P=CAMPFIRE2.pal;shadow(X+1,Y+13,14,3);B.rows.forEach((r,y)=>{for(let x=0;x<r.length;x++)if(r[x]!=='.')R(X+B.ox+x,Y+B.oy+y,1,1,P[r[x]])})}
    if(o.opt==='pot'){ // a stew pot hung over the fire on three long sticks (v0.87, Wolfwood hunter's camp; Dec 20, owner: the legs stood in the fire: longer, planted outside the stones); steam drawn live in world.js
      const ax=X+8,ay=Y-13;[[X+9,Y+1],[X-5,Y+15],[X+21,Y+15]].forEach(([fx,fy])=>{treeLine(R,fx,fy,ax,ay,2,AP.out);treeLine(R,fx,fy,ax,ay,1,AP.woodHi)}); // the back leg first, behind the pot
      R(ax-1,ay-1,3,2,'#c8b48a');R(ax,ay+1,1,4,'#8a8a90'); // lashing and the hook chain
      const py=Y-8;R(X+3,py,11,9,AP.out);R(X+4,py+1,9,7,'#2a2a30');R(X+4,py+1,2,6,'#4a4a54');R(X+3,py,11,2,AP.out);R(X+4,py,9,1,'#5a5a64'); // the black pot, lit on the left, a rim
      R(X+5,py+1,7,1,'#8a5a2a');R(X+6,py+1,2,1,'#b07a3a');R(X+10,py+1,1,1,'#6a8a3a')} // stew showing at the rim
    return}
  if(k==='signpost'){shadow(X+4,Y+14,11,2);drawPic(R,SINK2.signpost,X,Y);return} // the crossroads sign and Gnawbone's mudslide hole: pictures from tools/sink2/draw.py (SINK2)
  if(k==='sinkhole'){drawPic(R,SINK2.sinkhole,X,Y);return}
  if(k==='burrow'){
    // The back hole: a narrow burrow mouth under a tree root, where the rat tunnel climbs out into the woods.
    const cx=X+W/2,cy=Y+H/2+4;shadow(X+2,Y+H-4,W-4,3);
    R(cx-12,cy-7,24,13,AP.out);R(cx-11,cy-6,22,11,'#3a2e22');R(cx-8,cy-4,16,8,AP.out);R(cx-7,cy-3,14,7,'#050404');
    R(cx-14,cy-9,28,3,AP.out);R(cx-13,cy-8,26,1,AP.trunk);R(cx-13,cy-9,8,1,AP.trunkHi); // the root arching over it
    R(cx+6,cy+5,7,3,AP.caveHi);R(cx-12,cy+5,5,2,AP.earthFace);return}
  if(k==='gnawed_bones'){
    // Rat tunnel love pass (Nov 27, owner: the den's bones were spaced evenly). Rats drag what they eat back to the nest, so
    // bones heap round Gnawbone's pile and thin out away from it: heap (a dark stain, 7-9 small gnawed bones crossing, a
    // little rib cage, now and then a skull), few (3-4 bones), one (a single bone on the drag trail). Small bones, not crypt femurs.
    const n=o.opt==='heap'?8:o.opt==='few'?4:1+(ah(o.x,o.y,40)<0.4?1:0);
    if(o.opt==='heap')for(let y=-4;y<=4;y++)for(let x=-7;x<=7;x++){if(x*x/49+y*y/16>1||ah(X+x,Y+y,41)<0.3)continue;R(X+8+x,Y+9+y,1,1,'#241d16')}
    for(let i=0;i<n;i++){const bx=X+2+Math.floor(ah(o.x*7+i,o.y,42)*11),by=Y+4+Math.floor(ah(o.x,o.y*7+i,43)*10),l=3+Math.floor(ah(o.x+i,o.y+i,44)*3),d=Math.floor(ah(i,o.x+o.y,45)*3);
      for(let j=0;j<l;j++){const px=bx+(d===2?0:j),py=by+(d===0?0:d===1?Math.floor(j/2):j);R(px,py+1,1,1,AP.out);R(px,py,1,1,j===0||j===l-1?'#d8d0c0':ah(px,py,46)<0.3?AP.boneDk:AP.bone)}}
    if(o.opt==='heap'){const rx=X+4+Math.floor(ah(o.x,o.y,47)*6),ry=Y+7;R(rx-1,ry+3,7,1,AP.out);R(rx,ry+2,5,1,AP.boneDk); // rib cage: a spine with ribs curving off it
      for(let j=0;j<3;j++){R(rx+j*2,ry,1,2,AP.bone);R(rx+j*2,ry-1,1,1,AP.out)}
      if(ah(o.x,o.y,48)<0.5)cryptSkull(R,X+9,Y+3,true)}
    return}
  if(k==='glow_caps'){
    // Glow caps (refs: pixel glowing mushrooms): rounded domes on short pale stems, one big cap with smaller ones leaning in,
    // the dome's top glowing cold blue-green (the glow is drawn live, pulsing slowly).
    const S=glowCapSpots(o);shadow(X+2,Y+13,12,2);
    S.forEach(([x,y,h,big])=>{R(X+x,Y+y,big?2:1,h,'#b4bcb0');
      if(big){R(X+x-2,Y+y-3,6,4,AP.out);R(X+x-1,Y+y-3,4,2,'#4a9a90');R(X+x-1,Y+y-1,4,1,'#2a5a56');R(X+x,Y+y-3,2,1,'#8ae0d0')}
      else{R(X+x-1,Y+y-2,3,3,AP.out);R(X+x-1,Y+y-2,3,1,'#4a9a90');R(X+x,Y+y-2,1,1,'#8ae0d0');R(X+x-1,Y+y-1,3,1,'#2a5a56')}});return}
  if(k==='rat_tracks'){
    // Paw prints pressed into the wet mud, little pairs walking down to the water (opt = the way they go: n s e w):
    // each print a dark dent with a pale lip of pushed-up mud, a thin tail drag between them.
    const dir=o.opt||'w',dx=dir==='e'?1:dir==='w'?-1:0,dy=dir==='s'?1:dir==='n'?-1:0;
    for(let i=0;i<6;i++){const t=i*3-8,side=i%2?2:-1,px=X+8+dx*t+(dy?side:0),py=Y+8+dy*t+(dx?side:0);
      R(px,py,2,1,'#0e0b08');R(px,py+1,2,1,'#5a4a38');if(i%2===0)R(X+8+dx*(t+1),Y+9+dy*(t+1),1,1,'#1a1510')}
    return}
  if(k==='stalagmite'){
    // Dripstone by the pool (refs: pixel cave stalagmite): what makes it read is a lumpy, bulging column that narrows to a
    // rounded tip, not a clean triangle; stacked bumps where it grew in rings, a wet pale streak down its lit (left) side,
    // a flowstone skirt spreading at the foot and a wet ring round it. opt small = a short stub.
    const sm=o.opt==='small',h=sm?9:16,cx=X+8+(sm?0:0),foot=Y+14;
    shadow(cx-7,foot-1,14,3);R(cx-7,foot,14,1,'#241e17');
    const prof=y=>{const t=y/h;let w=(sm?3.2:4.2)*Math.pow(t,0.7)+0.6;w+=Math.sin(y*1.3+o.x)*0.6;return Math.max(1,Math.round(w))}; // half width y px from the tip
    for(let y=0;y<h;y++){const hw=prof(y),yy=foot-h+y;R(cx-hw-1,yy,2*hw+2,1,AP.out);R(cx-hw,yy,2*hw,1,AP.earthFace2);R(cx-hw,yy,Math.max(1,hw),1,AP.earthFace);
      if(y%4===2)R(cx-hw,yy,2*hw,1,'#4a3a29');if(y>1&&y<h-2)R(cx-hw+1,yy,1,1,y%3?'#7a6a54':'#8f7e64')}
    R(cx-1,foot-h,2,1,'#9a8a70');R(cx-6,foot-2,12,2,AP.out);R(cx-5,foot-2,10,1,AP.earthFace2);R(cx-5,foot-2,4,1,AP.earthFace); // flowstone skirt
    R(cx+3,foot-3,1,1,'#2e241a');return}
  if(k==='light_shaft'&&tun1On(PAINT_A))return; // TUN1: no pale specks, the floor there is its own (B: moss)
  if(k==='light_shaft'&&d1On(PAINT_A)){d1Rubble(R,X,Y);return true}
  if(k==='light_shaft'){if(LIGHT2)return;
    // A crack of daylight from above: paler dirt and a few pale specks (the beam and dust are lit live).
    for(let y=-6;y<=6;y++)for(let x=-9;x<=9;x++){if(x*x/81+y*y/36>1)continue;if(ah(X+x,Y+y,7)<0.35)R(X+8+x,Y+8+y,1,1,'#4a3e30')}
    R(X+6,Y+7,2,1,'#6a5a46');R(X+10,Y+10,1,1,'#6a5a46');return}
  if(k==='gnaw_pile'){
    // Old Gnawbone's pile: a big heap of gnawed bones, a torn sack and a helmet. Touching it will summon him (later, with a severed paw).
    shadow(X+1,Y+H-5,W-2,5);
    for(let y=-11;y<=10;y++)for(let x=-15;x<=15;x++){const d=x*x/225+(y-2)*(y-2)/100;if(d>1)continue;R(X+16+x,Y+16+y,1,1,d>0.85?AP.out:AP.boneDk)}
    for(let i=0;i<22;i++){const x=X+4+Math.floor(ah(o.x,i,31)*24),y=Y+9+Math.floor(ah(o.y,i,32)*14);R(x,y,3+(i%3),1,AP.bone);R(x,y+1,1,1,AP.out)}
    R(X+18,Y+6,7,6,AP.out);R(X+19,Y+7,5,4,AP.bone);R(X+20,Y+9,1,1,AP.out);R(X+22,Y+9,1,1,AP.out); // skull on top
    R(X+5,Y+14,8,6,AP.out);R(X+6,Y+15,6,4,'#6b5a3a');R(X+6,Y+15,6,1,'#8a7650'); // torn sack
    R(X+24,Y+18,6,4,AP.out);R(X+25,Y+19,4,2,AP.stoneDk);R(X+25,Y+19,4,1,AP.stoneHi);return} // a dented helmet
  if(k==='tunnel_mouth'){
    // Where the crypt tunnel comes up: a dark hole in the hillside, shored with old timbers, roots over the lintel.
    const top=Y-10;shadow(X+2,Y+H-3,W-2,4);
    for(let y=0;y<H+10;y++){const hw=Math.round(W/2*Math.sqrt(Math.max(0,1-Math.pow((H+10-y)/(H+12),2)))+2);R(X+W/2-hw-1,top+y,2*hw+2,1,AP.out);if(hw>1)R(X+W/2-hw,top+y,2*hw,1,y<3?AP.bouldHi:AP.bould)}
    R(X+10,Y+2,W-20,H-2,AP.out);R(X+11,Y+3,W-22,H-3,'#050404');R(X+12,Y+3,W-24,2,'#1c1712');
    R(X+8,Y,4,H,AP.out);R(X+9,Y+1,2,H-1,AP.woodDk);R(X+W-12,Y,4,H,AP.out);R(X+W-11,Y+1,2,H-1,AP.woodDk);R(X+7,Y-2,W-14,4,AP.out);R(X+8,Y-1,W-16,2,AP.wood);R(X+8,Y-1,W-16,1,AP.woodHi);
    [[14,6],[22,9],[31,5]].forEach(([x,l])=>{for(let k=0;k<l;k++)R(X+x+(k>3?1:0),Y+2+k,1,1,k<l-1?AP.root:AP.rootHi)});
    R(X+4,top+6,4,2,AP.mossHi);R(X+W-10,top+4,5,2,AP.mossHi);return}
  // CRYPTDOOR1 (owner, Dec 20: the old hill read as cobblestone): the crypt's way out, a picture (tools/cryptdoor/draw.py --export).
  if(k==='hill_face'){drawPic(R,CRYPTDOOR.D,X,Y);return}
  // BOAR1 (Dec 20): pictures, not drawing code (owner, Dec 19: pictures carry to Godot). The boar cave mouth (take C,
  // tools/boar_cave_mouth.py --export) in two layers: the rock (sorted like a building) and its worn path (flat, walked
  // over). The cave room's pillars, boulders and straw from tools/boar_cave_mock.py --export (opt = which picture).
  if(k==='boar_cave_mouth'){drawPic(R,BOARCAVE_MOUTH.rock,X,Y);return}
  if(k==='boar_cave_path'){drawPic(R,BOARCAVE_MOUTH.path,X,Y);return}
  if(k==='earth_pillar'||k==='cave_boulder'){drawPic(R,BOARCAVE_PROPS[(k==='earth_pillar'?'pillar':'boulder')+(o.opt||'0')],X,Y);return}
  if(k==='straw_bed'){drawPic(R,BOARCAVE_PROPS.bed,X,Y);return}
  if(k==='straw_nest'){drawPic(R,BOARCAVE_PROPS['nest'+(o.opt||'0')],X,Y);return}
  if(k==='cave_daylight')return;
  if(k==='cot'){
    // The hunter's sleeping cot (v0.84; owner: "just do a sleeping cot instead of the hunter shelter"): a camp cot by the
    // fire, two side rails on crossed legs with a hide stretched between them, a grey wool blanket thrown over it and
    // turned back, a rolled fur for a pillow at the head, his boots under it.
    // footprint is one tile so it can sit centred on the fire's line; the cot itself is drawn 28 px wide over it
    const X=o.x*T-6,W=28;const top=Y+2,bw=W-2,bh=8;shadow(X+2,Y+H-3,W-3,3);
    [[X+3],[X+W-6]].forEach(([lx2])=>{treeLine(R,lx2,top+bh,lx2+3,Y+H-2,1,AP.out);treeLine(R,lx2+3,top+bh,lx2,Y+H-2,1,AP.out);treeLine(R,lx2+1,top+bh,lx2+3,Y+H-3,1,AP.woodHi)}); // crossed legs
    R(X,top-1,bw+2,bh+3,AP.out); // outline
    R(X+1,top,bw,bh,'#8a6a48');R(X+1,top,bw,1,'#a8845a'); // stretched hide
    R(X+1,top+bh,bw,1,AP.wood);R(X+1,top+bh+1,bw,1,AP.woodDk); // front rail
    R(X+10,top+1,bw-10,bh-1,'#5e6268');R(X+10,top+1,bw-10,1,'#7c8088');for(let x=X+12;x<X+bw;x+=4)R(x,top+3,1,bh-4,'#4a4e54'); // grey blanket
    R(X+9,top,3,bh,'#9aa0a6');R(X+9,top,3,1,'#b8bec4'); // the turned-back edge
    R(X+2,top+1,7,5,AP.out);R(X+3,top+2,5,3,'#b08a60');R(X+3,top+2,5,1,'#cca478');R(X+4,top+3,3,1,'#8a6a48'); // rolled fur pillow
    R(X+18,Y+H-3,4,2,AP.out);R(X+19,Y+H-3,2,1,'#4a3424');R(X+23,Y+H-3,4,2,AP.out);R(X+24,Y+H-3,2,1,'#4a3424');return} // boots
  if(k==='lean_to'){
    // The hunter's shelter, third take (v0.83; owner: the v0.82 lean-to seen from above still read as a box). Redrawn
    // as a bough A-frame, the shape anyone reads as "a shelter" at a glance: a steep triangle of layered fir boughs,
    // two poles crossed at the top and sticking out past the ridge, a dark triangular doorway facing the fire with his
    // fur bed showing, antlers hung at the peak, his quiver propped by the door. The back gable sits a little higher
    // (3/4 view), so you see the lit left slope and the shaded right slope running back.
    const base=Y+H-1,cx=X+24,fA=Y-6,bA=Y-15,bB=base-8;shadow(X,base-2,W,4);
    const inTri=(px,py,ax,ay,bx,by,qx,qy)=>{const d=(x1,y1,x2,y2,x3,y3)=>(x1-x3)*(y2-y3)-(x2-x3)*(y1-y3);const d1=d(px,py,ax,ay,bx,by),d2=d(px,py,bx,by,qx,qy),d3=d(px,py,qx,qy,ax,ay);return !((d1<0||d2<0||d3<0)&&(d1>0||d2>0||d3>0))};
    const G0='#16241a',G1='#25402a',G2='#36593a',G3='#4f7848',D1='#5a4a2a',D2='#7a6438';
    const front=(x,y)=>inTri(x,y,X+1,base,cx,fA,X+W-1,base),back=(x,y)=>inTri(x,y,X+4,bB,cx,bA,X+W-4,bB);
    const slope=(x,y)=>back(x,y)||inTri(x,y,X+1,base,cx,fA,cx,bA)||inTri(x,y,X+1,base,X+4,bB,cx,bA)||inTri(x,y,X+W-1,base,cx,fA,cx,bA)||inTri(x,y,X+W-1,base,X+W-4,bB,cx,bA);
    // roof slopes running back: boughs in drooping rows, lit on the left, shaded on the right
    for(let y=bA-1;y<=base;y++)for(let x=X-1;x<=X+W;x++){if(!slope(x,y)||front(x,y))continue;
      const edge=!slope(x-1,y)||!slope(x+1,y)||!slope(x,y-1);if(edge){R(x,y,1,1,AP.out);continue}
      const left=x<cx,row=(y+Math.floor(x/5))%4,dead=ah(Math.floor(x/5),Math.floor(y/4),71)<0.1;
      R(x,y,1,1,dead?(row?D1:D2):left?(row===0?G3:row===3?G1:G2):(row===0?G2:G0))}
    // the front gable: a border of boughs round a dark triangular doorway
    for(let y=fA;y<=base;y++)for(let x=X;x<=X+W;x++){if(!front(x,y))continue;
      const edge=!front(x-1,y)||!front(x+1,y)||!front(x,y-1);if(edge){R(x,y,1,1,AP.out);continue}
      const door=inTri(x,y,cx-11,base,cx,fA+9,cx+11,base);
      if(door){R(x,y,1,1,y<fA+16?'#020101':'#080605');continue}
      const row=(y+Math.floor((x-cx)/4))%3;R(x,y,1,1,x<cx?(row===0?G3:G2):(row===0?G2:G1))}
    for(let y=fA+9;y<base;y+=3){const hw=Math.round((y-fA-9)*11/(base-fA-9));R(cx-hw-1,y,2,1,G3);R(cx+hw,y,1,1,G1)} // bough tips round the doorway
    R(cx-8,base-4,16,3,AP.out);R(cx-7,base-4,14,2,'#9a7650');R(cx-7,base-4,14,1,'#c09a6a');R(cx+3,base-3,2,1,'#6a5038'); // his fur bed inside
    R(cx-11,base,23,1,'rgba(0,0,0,0.6)');
    // the ridge pole running back, and the two poles crossed at each peak
    treeLine(R,cx,fA,cx,bA,2,AP.out);treeLine(R,cx,fA+1,cx,bA+1,1,AP.woodHi);
    [[fA,0],[bA,1]].forEach(([ay,b])=>{treeLine(R,cx-1,ay+2,cx+5,ay-5,2,AP.out);treeLine(R,cx+1,ay+2,cx-5,ay-5,2,AP.out);
      treeLine(R,cx-1,ay+2,cx+5,ay-5,1,b?AP.woodDk:AP.woodHi);treeLine(R,cx+1,ay+2,cx-5,ay-5,1,b?AP.woodDk:AP.wood);R(cx-1,ay,3,1,'#c8b48a')}); // rope at the cross
    // antlers hung under the front peak
    const ay=fA+5;R(cx-1,ay,3,2,'#d8ccb0');treeLine(R,cx-1,ay,cx-6,ay-4,1,'#d8ccb0');treeLine(R,cx-4,ay-2,cx-6,ay,1,'#d8ccb0');treeLine(R,cx+1,ay,cx+6,ay-4,1,'#d8ccb0');treeLine(R,cx+4,ay-2,cx+6,ay,1,'#c8bca0');
    // his quiver propped against the right side of the door, red and white fletchings
    R(X+W-13,base-11,4,11,AP.out);R(X+W-12,base-10,2,9,'#6a4a30');R(X+W-12,base-13,1,3,'#e8e0d0');R(X+W-11,base-14,1,3,'#b84a3a');R(X+W-10,base-13,1,2,'#e8e0d0');
    return}
  if(k==='game_rack'){
    // A meat tripod by the camp (v0.82): three poles lashed at the top, a cross-stick hung with two rabbits by their hind
    // feet and a grouse, so you know the hunter was a hunter. Blood dark on the ground under them.
    const tx=X+8,ty=Y-15;shadow(X+2,Y+14,13,2);R(X+4,Y+12,9,2,'#2a1810');
    [[X+1,Y+15],[X+15,Y+15],[X+9,Y+12]].forEach(([fx,fy])=>{treeLine(R,fx,fy,tx,ty,2,AP.out);treeLine(R,fx,fy,tx,ty,1,AP.woodHi)});
    R(tx-1,ty-1,3,3,'#c8b48a');R(X+1,ty+4,14,2,AP.out);R(X+2,ty+4,12,1,AP.wood);
    const rab=(x)=>{R(x,ty+6,1,3,'#c8b48a');R(x-2,ty+9,5,9,AP.out);R(x-1,ty+9,3,8,'#8a7660');R(x-1,ty+9,1,8,'#a8927a');R(x-1,ty+16,3,2,'#6a5848');R(x-2,ty+18,1,2,AP.out);R(x+1,ty+18,1,2,AP.out);R(x,ty+11,1,1,'#e8e2d4')};
    rab(X+4);rab(X+12);
    R(X+8,ty+6,1,2,'#c8b48a');R(X+6,ty+8,5,7,AP.out);R(X+7,ty+9,3,5,'#4a3a2a');R(X+7,ty+9,3,1,'#6a5a44');R(X+8,ty+14,1,2,'#c9a227');return} // the grouse
  if(k==='chop_block'){
    // The hunter's woodpile and chopping block: split logs stacked bark-side out, the block (a big round of fir) with
    // the axe left bitten into it, pale chips round its foot.
    shadow(X+1,Y+13,W-2,3);
    for(let j=0;j<3;j++)for(let i=0;i<4-j;i++){const lx2=X+1+i*5+j*2,ly=Y+9-j*4;R(lx2,ly,6,5,AP.out);R(lx2+1,ly+1,4,3,'#a88a64');R(lx2+1,ly+1,4,1,'#c8a878');R(lx2+3,ly+2,1,1,'#7a5a42')}
    const bx=X+22;R(bx,Y+5,9,10,AP.out);R(bx+1,Y+8,7,6,AP.trunk);R(bx+1,Y+8,1,6,AP.trunkHi);R(bx,Y+4,9,5,AP.out);R(bx+1,Y+5,7,3,'#b8986c');R(bx+3,Y+6,3,1,'#8a6a4a');
    R(bx+3,Y+1,5,4,AP.out);R(bx+4,Y+2,3,2,'#9a98a4');R(bx+4,Y+2,3,1,'#c8c6d0'); // the axe head, bitten in
    treeLine(R,bx+6,Y+3,bx+12,Y-6,2,AP.out);treeLine(R,bx+6,Y+3,bx+12,Y-6,1,'#a07a50');
    for(let i=0;i<9;i++)R(bx-3+Math.floor(ah(o.x,i,77)*15),Y+13+Math.floor(ah(o.y,i,78)*3),1+(i%2),1,i%3?'#c8a878':'#e0c898');return}
  if(k==='drying_rack'){
    // A tanning frame (v0.41, owner: the old pole rack didn't read): a square wooden frame standing on its feet,
    // a wolf hide stretched inside it, laced to the frame at the edges.
    const fx=X+3,fy=Y-14,fw=26,fh=26;shadow(X+2,Y+12,W-4,3);
    R(fx-1,fy-1,4,fh+3,AP.out);R(fx+fw-3,fy-1,4,fh+3,AP.out);R(fx-1,fy-1,fw+1,4,AP.out);R(fx-1,fy+fh-5,fw+1,4,AP.out);
    R(fx,fy,2,fh+1,AP.wood);R(fx+fw-2,fy,2,fh+1,AP.woodDk);R(fx,fy,fw-1,2,AP.woodHi);R(fx,fy+fh-4,fw-1,2,AP.wood);
    R(fx-3,fy+fh,6,2,AP.out);R(fx+fw-4,fy+fh,6,2,AP.out); // feet
    // the hide: wide in the middle, legs reaching to the corners
    const hx=fx+fw/2-1,hy=fy+fh/2-2;
    const rows=[[-4,4],[-6,6],[-8,8],[-7,7],[-7,7],[-7,7],[-6,6],[-7,7],[-8,8],[-6,6],[-4,4]];
    rows.forEach(([a,b],r)=>{const y=hy-5+r;R(hx+a-1,y,b-a+2,1,AP.out)});
    rows.forEach(([a,b],r)=>{const y=hy-5+r;R(hx+a,y,b-a,1,'#a8825c');R(hx+a,y,2,1,'#c49e74');if(r>3&&r<8)R(hx-1,y,2,1,'#8a6a4a')});
    [[-9,-7],[8,-7],[-9,6],[8,6]].forEach(([dx,dy])=>{R(hx+dx,hy+dy,2,2,'#a8825c');R(hx+dx+(dx<0?-2:2),hy+dy+(dy<0?-2:2),2,1,'#d8c8a0')}); // legs and lacing
    [[-11,0],[10,0],[0,-9],[0,8]].forEach(([dx,dy])=>R(hx+dx,hy+dy,1,1,'#d8c8a0'));
    return}
  // ---- Wolfwood heart pass (v0.81): small stories you can read without words, references first (area-rules "Living detail"). ----
  if(k==='hunter_remains'){
    // The hunter who didn't come back: his green cloak torn and dropped on the wolf trail, his bow snapped in two, his horn
    // in the needles, an old dark stain under it all and wolf prints walking away. (Reads as: something happened here.)
    R(X+3,Y+9,14,5,'#24180f');R(X+5,Y+8,9,1,'#24180f'); // the old stain soaked into the ground
    const cl=[[4,6,10],[3,7,12],[2,8,13],[3,9,12],[2,10,11],[4,11,8],[6,12,4]];
    cl.forEach(([x,y,w])=>R(X+x-1,Y+y,w+2,1,AP.out));cl.forEach(([x,y,w],i)=>{R(X+x,Y+y,w,1,i<2?'#4a5e34':'#36472a');if(i>1&&i<5)R(X+x+3,Y+y,1,1,'#2a3820')});
    R(X+13,Y+12,2,1,AP.out);R(X+15,Y+11,1,1,AP.out);R(X+5,Y+7,1,1,'#e0b838'); // ragged corner, brass clasp
    R(X+1,Y+5,6,4,AP.out);R(X+2,Y+6,4,2,'#5a7040');R(X+3,Y+6,2,1,'#6e8650'); // the hood, crumpled at one end
    R(X+8,Y+9,4,1,'#5a1e16');R(X+10,Y+10,2,1,'#4a1810'); // torn, and darker where it tore
    // the bow: two halves at angles, the string slack between them
    treeLine(R,X+17,Y+5,X+23,Y+8,2,AP.out);treeLine(R,X+17,Y+5,X+23,Y+8,1,'#b08a58');
    treeLine(R,X+24,Y+11,X+30,Y+9,2,AP.out);treeLine(R,X+24,Y+11,X+30,Y+9,1,'#9a7448');R(X+23,Y+8,1,1,'#d8c8a0');R(X+24,Y+10,1,1,'#b8ac90');
    // the horn: a pale curve with a brass band
    R(X+18,Y+11,8,4,AP.out);R(X+19,Y+12,6,2,'#e8dcc0');R(X+19,Y+13,2,1,'#b8ac90');R(X+19,Y+12,2,2,AP.out);R(X+23,Y+13,1,1,'#c9a227');
    // wolf prints going off to the right: a pad and three toes, 2 sets
    [[27,13],[30,3]].forEach(([x,y])=>{R(X+x,Y+y+1,2,1,'#1a1610');R(X+x-1,Y+y,1,1,'#1a1610');R(X+x+1,Y+y-1,1,1,'#1a1610');R(X+x+2,Y+y,1,1,'#1a1610')});return}
  if(k==='saw_log'){
    // The woodcutters gave up: a felled fir half sawn through, the two-man saw still standing in the cut,
    // a heap of pale sawdust under it and a wedge on the ground.
    shadow(X+2,Y+12,W-2,3);R(X,Y+3,W,11,AP.out);R(X+1,Y+4,W-2,9,AP.trunk);R(X+1,Y+4,W-2,2,AP.trunkHi);for(let x=4;x<W-8;x+=6)R(X+x,Y+7+(x%4?1:0),3,1,AP.woodDk);
    R(X+W-7,Y+3,7,11,AP.out);R(X+W-6,Y+4,5,9,'#a88a64');R(X+W-5,Y+6,3,5,'#8a6a4a');R(X+W-4,Y+8,1,1,'#6a5038'); // the cut end, rings
    const sx=X+24;R(sx-1,Y+2,3,12,'#0b0907'); // the kerf
    // the blade stands in the cut: its lower edge (the teeth) is hidden down in the kerf, so it reads as stuck, not floating
    R(sx-10,Y-2,22,7,AP.out);R(sx-9,Y-1,20,5,'#8d8692');R(sx-9,Y-1,20,1,'#c8c2cc');R(sx-9,Y+3,20,1,'#6a6570');R(sx-1,Y+4,3,1,'#0b0907');
    [sx-12,sx+11].forEach(x=>{R(x-1,Y-8,4,11,AP.out);R(x,Y-7,2,9,'#8a6a4a');R(x,Y-7,1,9,'#a88a64')}); // a handle at each end
    for(let i=0;i<10;i++)R(X+18+Math.floor(ah(o.x,i,61)*12),Y+13+Math.floor(ah(o.y,i,62)*3),1,1,i%2?'#c8b088':'#a89070'); // sawdust
    R(X+6,Y+13,4,2,AP.out);R(X+7,Y+13,2,1,AP.woodHi);return}
  if(k==='log_stack'||k==='firewood'){
    // A woodcutters' stack left to go grey: cut ends in rows of three, two and one, bark between, moss on the top.
    // firewood (ED1b, Dec 18, audit: in the foundry the grey stack read as "stone cannonballs"): the same stack, freshly
    // cut for the melt, so the ends are warm pale wood with a brown bark rim and a darker heart, and no moss indoors.
    shadow(X+1,Y+13,W-2,3);const F=k==='firewood',C=F?['#6a4630','#b08a5a','#c9a472','#7a5a3a','#d8b888']:[AP.out,'#9a9080','#b0a896','#7a7062','#c4bca8'];
    // round cut ends (an octagon at this size), pale wood with a darker ring and the heart in the middle
    const end=(x,y)=>{R(x+1,y-1,6,9,AP.out);R(x-1,y+1,10,5,AP.out);R(x,y,8,7,AP.out);if(F){R(x+1,y,6,7,C[0]);R(x,y+1,8,5,C[0])}
      R(x+1,y+(F?1:0),6,F?5:7,C[1]);R(x+(F?1:0),y+1,F?6:8,5,C[1]);R(x+2,y+1,4,5,C[2]);R(x+1,y+2,6,3,C[2]);R(x+3,y+2,2,3,C[3]);R(x+2,y+(F?1:0),4,1,C[4])};
    [[1,6],[11,6],[21,6],[6,-1],[16,-1],[11,-8]].forEach(([x,y])=>end(X+x,Y+y));
    if(!F){R(X+10,Y-9,6,2,AP.mossHi);R(X+4,Y-2,4,1,AP.mossHi);R(X+24,Y+4,5,1,AP.mossHi)}return}
  if(k==='deer_bones'){
    // The blight kills: what's left of a deer in the grey. Skull with antlers, a curl of ribs, the spine and a leg bone.
    const B=AP.bone,D=AP.boneDk;
    for(let i=0;i<5;i++){const x=X+8+i*3;R(x,Y+6,1,7,AP.out);R(x+1,Y+7,1,5,i%2?D:B)} // ribs
    R(X+6,Y+5,18,2,AP.out);R(X+7,Y+5,16,1,B); // spine
    R(X+23,Y+4,7,5,AP.out);R(X+24,Y+5,5,3,B);R(X+25,Y+6,1,1,AP.out);R(X+28,Y+7,2,1,D); // skull
    treeLine(R,X+25,Y+4,X+22,Y-1,1,B);treeLine(R,X+23,Y+1,X+20,Y+1,1,B);treeLine(R,X+27,Y+4,X+29,Y-1,1,B);treeLine(R,X+28,Y+1,X+31,Y,1,D); // antlers
    R(X+2,Y+12,9,1,AP.out);R(X+3,Y+11,7,1,B);R(X+2,Y+11,1,1,B);R(X+10,Y+11,1,1,B);return}
  if(k==='camp_kit'){
    // By the hunter's fire: a blackened pot on two stones and two tin cups. One is still full: nobody came back to drink it.
    R(X+1,Y+9,4,3,AP.out);R(X+2,Y+9,2,2,AP.bouldHi);R(X+8,Y+9,4,3,AP.out);R(X+9,Y+9,2,2,AP.bould);
    R(X+2,Y+3,9,7,AP.out);R(X+3,Y+4,7,5,'#24222a');R(X+3,Y+4,7,1,'#3e3a46');R(X+5,Y+2,3,1,AP.out); // pot and its handle
    [[11,10,0],[13,12,1]].forEach(([x,y,full])=>{R(X+x-1,Y+y-1,4,4,AP.out);R(X+x,Y+y,2,2,'#8d8692');R(X+x,Y+y,2,1,full?'#3a2a1e':'#b8b2bc')});return}
  if(k==='toadstools'){
    // A ring of pale toadstools where something rots under the needles.
    [[3,10],[6,7],[10,6],[13,9],[11,12],[5,13]].forEach(([x,y],i)=>{R(X+x,Y+y,1,2,'#d8d0b8');R(X+x-2,Y+y-2,5,2,AP.out);R(X+x-1,Y+y-2,3,1,i%3?AP.fungus:'#d8b890');R(X+x-1,Y+y-1,3,1,AP.fungusDk)});return}
  if(k==='wolf_tracks'){
    // Greyfang's prints (owner, Dec 14: here and there along the loop he walks). One line of prints, each a pad and four toes
    // pressed dark into the ground with a pale lip on the near side. A trotting wolf sets its hind foot in the front one's
    // print, so they run nearly in a line, left and right a little off it. The word after x y is the way he was going:
    // n ne e se s sw w nw.
    const d=o.opt||'n',hx=d.includes('e')?1:d.includes('w')?-1:0,hy=d.includes('n')?-1:d.includes('s')?1:0,q=hx&&hy?0.75:1;
    const pad=[[1,3],[2,3],[3,3],[1,4],[2,4],[3,4],[0,2],[4,2],[1,0],[1,1],[3,0],[3,1]]; // the print going north, 5 x 5
    const turn=hy<0?(x,y)=>[x,y]:hy>0?(x,y)=>[x,4-y]:hx>0?(x,y)=>[4-y,x]:(x,y)=>[y,x];
    for(let i=0;i<5;i++){const t=(i-2)*9.5*q,s=i%2?2:-2,x=X+Math.round(W/2-2+hx*t-hy*s),y=Y+Math.round(H/2-2+hy*t+hx*s)+Math.floor(ah(o.x,i,181)*2);
      const px=pad.map(p=>turn(p[0],p[1])),on=new Set(px.map(p=>p[0]+','+p[1]));
      px.forEach(p=>{if(p[1]>=3&&!on.has(p[0]+','+(p[1]+1)))R(x+p[0],y+p[1]+1,1,1,'#7d6a54')});px.forEach(p=>R(x+p[0],y+p[1],1,1,'#1d160f'))}
    return}
  if(k==='foxfire'){
    // Foxfire: a rotting stub of wood furred with pale fungus that glows a cold green in the dusk (the glow is drawn live).
    shadow(X+3,Y+13,10,2);R(X+4,Y+6,8,8,AP.out);R(X+5,Y+7,6,6,'#3a2a20');R(X+5,Y+7,6,1,'#5a4030');R(X+7,Y+9,2,1,'#2a1e16');
    [[5,8],[9,7],[6,11],[10,10],[8,12],[3,12],[12,12]].forEach(([x,y])=>R(X+x,Y+y,1,1,'#9ad8a8'));return}
  if(k==='sunbeam')return; // just light: the gold shaft and its dust are drawn live after the lighting
  if(k==='trap'){
    // A sprung iron jaw trap, its teeth shut on nothing.
    R(X+3,Y+9,10,5,AP.out);R(X+4,Y+10,8,3,AP.iron);R(X+4,Y+10,8,1,AP.ironHi);[5,7,9,11].forEach(x=>R(X+x,Y+8,1,2,AP.ironTip));R(X+12,Y+11,4,1,AP.ironHi);return}
  if(k==='fallen_log'){shadow(X+2,Y+13,W-1,3);lcPic(R,X,Y,log2Take(o.look));return}
  if(k==='stump'){
    // An old cut stump with its rings showing.
    shadow(X+2,Y+12,13,3);R(X+3,Y+4,11,10,AP.out);R(X+4,Y+5,9,8,AP.trunk);R(X+4,Y+5,9,3,'#a88a64');R(X+6,Y+6,5,1,'#7a5a42');R(X+2,Y+12,3,2,AP.out);R(X+12,Y+12,3,2,AP.out);return}
  if(k==='brazier'){R(X+3,Y+4,10,5,AP.out);R(X+4,Y+5,8,3,AP.iron);R(X+4,Y+5,8,1,AP.ironHi);R(X+7,Y+8,2,6,AP.out);R(X+4,Y+13,8,2,AP.out);shadow(X+3,Y+14,10,2);return}
  // Wall torch (v0.96, lighting pass; refs: pixel wall torch, video game wall sconce): an iron plate pinned to the wall face, a
  // bracket arm, a short wooden torch leaning a touch out with an iron cup on top. Flame drawn live (flames list).
  if(k==='sconce'){R(X+5,Y+9,6,6,AP.out);R(X+6,Y+10,4,4,AP.iron);R(X+6,Y+10,4,1,AP.ironHi);R(X+7,Y+11,2,2,AP.ironTip);
    R(X+6,Y+3,4,8,AP.out);R(X+7,Y+4,2,7,AP.woodDk);R(X+7,Y+4,1,7,AP.wood);R(X+5,Y+2,6,3,AP.out);R(X+6,Y+3,4,1,AP.ironHi);R(X+5,Y+8,6,1,AP.out);return}
  if(k==='torch'){R(X+6,Y-6,4,22,AP.out);R(X+7,Y-5,2,20,AP.woodDk);R(X+7,Y-5,1,20,AP.wood);R(X+5,Y-6,6,3,AP.out);R(X+6,Y-5,4,1,AP.ironHi);shadow(X+5,Y+14,7,2);return}
  if(k==='lantern'){const L=lamp2Take(o.look),B=L.base,P=LANTERN2.pal,w=o.opt==='w',bw=B.rows[0].length; // OLD1: the look's picture, mirrored for 'w'
    B.rows.forEach((r,y)=>{for(let x=0;x<r.length;x++)if(r[x]!=='.')R(w?X+16-B.ox-bw+(bw-1-x):X+B.ox+x,Y+B.oy+y,1,1,P[r[x]])});return}
  if(k==='candlestand'){const x=X+7,y=Y+14; // a tall brass candlestick with one fat candle: foot, knotted stem, drip tray
    shadow(X+8,y+1,4,2);R(x-4,y-1,9,3,AP.out);R(x-1,y-13,3,13,AP.out);R(x-3,y-14,7,3,AP.out);R(x-1,y-20,3,7,AP.out);
    R(x-3,y,7,1,AP.bell);R(x-2,y-1,4,1,AP.bellHi);R(x,y-12,1,12,AP.bell);R(x-1,y-7,3,2,AP.bellHi);R(x-2,y-13,5,1,AP.bellHi);R(x,y-19,1,6,'#e8e0c8');R(x+1,y-17,1,3,'#b8ad94');return true}
  if(k==='candle'){lcPic(R,X,Y,candle2Take(o.look));return}
  if(k==='wagon'){
    if(LINES2&&typeof TOWNPROPS2!=='undefined'){shadow(X+4,Y+H-6,W-6,4);lines2Pic(R,TOWNPROPS2,'wagon',X,Y);return} // LINES1 review
    // Small story (crossroads heart pass, v0.59): a trader's covered wagon that lost a wheel and was pushed off the road.
    // What makes it read as a wagon: a spoked wheel, a planked box and the canvas hoops. Here the front wheel has come
    // off and lies flat in the grass, so the front corner sits on the ground (the box tilts), the canvas is torn,
    // a crate has slid out and split, a sack lies in the grass, and the shaft rests on the ground.
    const ring=(cx,cy,r,col,hub)=>{for(let a=0;a<40;a++){const an=a/40*6.283;R(Math.round(cx+Math.cos(an)*r),Math.round(cy+Math.sin(an)*r),1,1,col)}
      for(let a=0;a<6;a++){const an=a/6*6.283+0.3;treeLine(R,cx,cy,Math.round(cx+Math.cos(an)*(r-1)),Math.round(cy+Math.sin(an)*(r-1)),1,AP.woodDk)}R(cx-1,cy-1,3,3,AP.out);R(cx,cy,1,1,hub)};
    shadow(X+4,Y+H-6,W-6,4);
    // the shaft resting on the ground off the front (left), with its cross-bar
    treeLine(R,X+1,Y+H-6,X+12,Y+H-11,2,AP.out);treeLine(R,X+1,Y+H-7,X+12,Y+H-12,1,AP.woodHi);R(X,Y+H-9,2,5,AP.out);R(X,Y+H-8,1,3,AP.wood);
    // the box, tipped down at the front: each plank column sits lower toward the left
    for(let i=0;i<30;i++){const x=X+10+i,drop=Math.round((30-i)*0.18),top=Y+8+drop,bot=Y+H-8+Math.round(drop*0.4);
      R(x,top,1,bot-top,AP.out);if(i>0&&i<29){R(x,top+1,1,bot-top-2,i%6===0?AP.woodDk:AP.wood);R(x,top+1,1,1,AP.woodHi);R(x,top+5,1,1,AP.woodDk)}}
    // canvas cover on three hoops: pale cloth, sagging between hoops, a dark tear on the front
    for(let i=0;i<28;i++){const x=X+11+i,drop=Math.round((28-i)*0.18),sag=Math.round(2*Math.sin((i%9)/9*Math.PI)),top=Y-6+drop+sag;
      R(x,top,1,15-sag,AP.out);if(i>0&&i<27){R(x,top+1,1,13-sag,i%9===0?'#8a8270':'#b8ae94');R(x,top+1,1,2,'#d2c8ae')}}
    [11,20,29,38].forEach(x0=>{const drop=Math.round((39-x0)*0.18);R(X+x0,Y-6+drop,1,15,'#5a4636')});
    R(X+14,Y+1,5,4,'#1a1410');R(X+15,Y+5,2,2,'#1a1410');R(X+13,Y+2,1,2,'#d2c8ae'); // the tear
    // the back wheel, still on: rim, spokes, hub
    ring(X+33,Y+H-9,6,AP.out,AP.ironHi);ring(X+33,Y+H-9,5,AP.wood,AP.ironHi);
    // the broken front wheel lying flat in front: seen from above it's a squashed ring, two spokes snapped
    for(let a=0;a<36;a++){const an=a/36*6.283;R(Math.round(X+8+Math.cos(an)*7),Math.round(Y+H-3+Math.sin(an)*2.5),1,1,a%9===4?AP.out:AP.wood)}
    R(X+7,Y+H-4,3,2,AP.out);R(X+8,Y+H-4,1,1,AP.ironHi);treeLine(R,X+3,Y+H-3,X+13,Y+H-3,1,AP.woodDk);
    // a crate slid out the back and split open, and a tied sack in the grass
    R(X+38,Y+H-12,9,9,AP.out);R(X+39,Y+H-11,7,7,AP.woodHi);R(X+39,Y+H-8,7,1,AP.woodDk);R(X+42,Y+H-11,1,7,AP.woodDk);R(X+44,Y+H-12,3,3,AP.out);R(X+45,Y+H-11,1,1,'#c9a227');
    R(X+20,Y+H-4,8,5,AP.out);R(X+21,Y+H-3,6,3,'#9a8a6a');R(X+21,Y+H-3,6,1,'#b8a888');R(X+23,Y+H-5,2,2,AP.out);return}
  if(k==='fishing_rod'){
    // Small story (v0.59): someone left a rod propped on the bridge rail with the line still in the water, and a bucket.
    R(X+12,Y+2,1,12,AP.woodDk); // rod butt against the rail post
    treeLine(R,X+12,Y+3,X+30,Y-6,1,AP.woodHi);R(X+30,Y-6,1,1,AP.out);
    R(X+30,Y-5,1,15,'rgba(220,220,210,0.45)');R(X+29,Y+10,3,1,'#c0302a'); // the line and a red float
    R(X+3,Y+8,7,7,AP.out);R(X+4,Y+9,5,5,AP.wood);R(X+4,Y+9,5,1,AP.woodHi);R(X+4,Y+11,5,1,AP.ironHi);R(X+5,Y+9,3,1,AP.water);return}
  if(k==='town_gate'){shadow(X+2,Y+H-3,W-4,5);gate2Pic(R,GATE2.takes[GATE2_TAKE||'C'],X,Y);return} // GATE1, take C
  if(k==='cart'){shadow(X+1,Y+13,W-2,3);opPic(R,'cart',X,Y,OP_TAKE.cart||o.look||'A');return}
  if(k==='herb_garden'&&GATE3){garden3(PAINT_A,R,o);return} // GARDEN2: the garden you can walk into (js/town3.js)
  if(k==='herb_garden'){opPic(R,'garden',X,Y,o.look||'B');return} // B the fenced plot (town); A raised beds, kept for another area (owner, Dec 20)
}

/* ---------- Ground fog: soft patches drifting over the fog zones (drawn under mobs so it never hides them) ---------- */
let fogBlob=null;
// sx, sy: how far the caller has moved the drawing (a neighbour's fog past a joined border, js/join.js), so the off-screen check fits.
function drawAreaFog(A,sx,sy){sx=sx||0;sy=sy||0;
  if(!A.fogs.length)return;
  if(!fogBlob){fogBlob=document.createElement('canvas');fogBlob.width=64;fogBlob.height=32;const f=fogBlob.getContext('2d'),gr=f.createRadialGradient(32,32,2,32,32,30);
    // ED1b: the gradient is squashed to the blob's half height, so it fades out top and bottom too; unsquashed it was cut off
    // at the canvas's top and bottom rows and every patch of mist had hard straight edges (audit: a square of mist on the rock)
    gr.addColorStop(0,'rgba(190,210,205,0.55)');gr.addColorStop(1,'rgba(190,210,205,0)');f.fillStyle=gr;f.save();f.scale(1,0.5);f.fillRect(0,0,64,64);f.restore()}
  lx.globalAlpha=0.22;
  A.fogs.forEach((z,i)=>{lx.globalAlpha=0.22*(z.k||1);const n=Math.round(z.w*z.h/2600)+2;for(let k=0;k<n;k++){
    const bx=z.x+ah(i,k,70)*z.w,by=z.y+ah(i,k,71)*z.h,sp=4+ah(i,k,72)*5,dx=Math.sin(time/sp+k)*18;
    const X=Math.round(bx+dx-48),Y=Math.round(by-24);if(X-sx>camX+VW||X-sx+96<camX||Y-sy>camY+VH||Y-sy+48<camY)continue; // off screen
    lx.drawImage(fogBlob,X,Y,96,48)}});
  lx.globalAlpha=1;
}

// HB1 (owner, Dec 14): collision that matches the drawing. A.map keeps its tile codes (water, scenery, building) for pathing,
// sight and the minimap; A.map.hit is a grid of 4 px cells where 1 = solid, built from TILE_HIT / OBJECT_HIT. A.map.orig
// holds each tile's code as built, so anything that changes a tile later (seals, gates, the Prior's portcullis) is solid on
// its whole square again (blocked() in js/map.js).
// NEW1: a generator, paused between stages and rows, so building ahead never stops a frame for long (owner, Dec 18).
function* buildHitsGen(A){
  const w=A.w,h=A.h,C=T/HIT_CELL,HW=w*C,hit=new Uint8Array(HW*h*C),orig=new Uint8Array(w*h);
  const fill=(x0,y0,x1,y1)=>{for(let y=Math.max(0,Math.floor(y0/HIT_CELL));y<Math.min(h*C,Math.ceil(y1/HIT_CELL));y++)
    for(let x=Math.max(0,Math.floor(x0/HIT_CELL));x<Math.min(HW,Math.ceil(x1/HIT_CELL));x++)hit[y*HW+x]=1};
  const code=(x,y)=>x<0||y<0||x>=w||y>=h?3:A.map[y][x];
  const ch=(x,y)=>x<0||y<0||x>=w||y>=h?'':A.rows[y][x];
  // objects first: their footprint tiles (code 5) take the object's boxes, not the tile under them
  const objTile=new Uint8Array(w*h);
  A.objs.forEach(o=>{if(!o.blocks)return;const m=OBJECT_SOLID[o.kind],X=o.x*T+(o.ox||0),Y=o.y*T,B=OBJECT_HIT[o.kind];
    for(let y=o.y;y<o.y+o.h;y++)for(let x=o.x;x<o.x+o.w;x++)if(!m||m[y-o.y][x-o.x]==='#')objTile[y*w+x]=1;
    if(B)B.forEach(b=>fill(X+b[0],Y+b[1],X+b[2],Y+b[3]));
    else for(let y=0;y<o.h;y++)for(let x=0;x<o.w;x++)if(!m||m[y][x]==='#')fill(X+x*T,Y+y*T,X+x*T+T,Y+y*T+T)});yield;
  // Open ground you can actually walk to from the area's ways in (and its start). A tree only shows its trunk where it
  // borders such ground; grass pockets sealed inside a thick wood stay sealed (solid), so trunk gaps never lead into a stand.
  const reach=new Uint8Array(w*h),q=[];
  const seed=(x,y)=>{if(x>=0&&y>=0&&x<w&&y<h&&A.map[y][x]===0&&!reach[y*w+x]){reach[y*w+x]=1;q.push(y*w+x)}};
  A.exits.forEach(e=>{seed(e.tx,e.ty);[[1,0],[-1,0],[0,1],[0,-1]].forEach(([dx,dy])=>seed(e.tx+dx,e.ty+dy))});
  const SA=MAPS[A.id]&&MAPS[A.id].startAt;if(SA)seed(Math.floor(SA[0]),Math.floor(SA[1]));
  A.spawns.forEach(sp=>seed(Math.floor(sp.x/T),Math.floor(sp.y/T)));
  for(let i=0;i<q.length;i++){const x=q[i]%w,y=(q[i]/w)|0;[[1,0],[-1,0],[0,1],[0,-1]].forEach(([dx,dy])=>seed(x+dx,y+dy))}yield;
  for(let y=0;y<h;y++){for(let x=0;x<w;x++){const c=A.map[y][x];
    if(c===3&&!objTile[y*w+x]){const k=ch(x,y),r=TILE_HIT[k],X=x*T,Y=y*T;
      if(r==='none'){A.map[y][x]=0;continue} // walk-over decor: open ground for pathing too
      if(r&&r.trunk){const inner=[[1,0],[-1,0],[0,1],[0,-1]].every(([dx,dy])=>!reach[(y+dy)*w+x+dx]||x+dx<0||y+dy<0||x+dx>=w||y+dy>=h);
        if(inner)fill(X,Y,X+T,Y+T);else fill(X+r.trunk[0],Y+r.trunk[1],X+r.trunk[2],Y+r.trunk[3])}
      else if(r==='rail'){ // the rails as drawn (drawRailFence): a band across, or a strip up and down, only as far as they reach
        const f=(dx,dy)=>'jQ'.indexOf(ch(x+dx,y+dy))>=0,to=(dx,dy)=>f(dx,dy)||code(x+dx,y+dy)===3,hz=f(1,0)||f(-1,0),vt=f(0,1)||f(0,-1);
        if(hz||!vt)fill(X+(to(-1,0)?0:5),Y+4,X+(to(1,0)?T:11),Y+14);if(vt)fill(X+6,Y+(f(0,-1)?0:1),X+10,Y+(f(0,1)?T:12))}
      else if(r&&r.base)fill(X+r.base[0],Y+r.base[1],X+r.base[2],Y+r.base[3]);
      else if(Array.isArray(r))fill(X+r[0],Y+r[1],X+r[2],Y+r[3]);
      else fill(X,Y,X+T,Y+T)}
    else if(c===3||c===2)fill(x*T,y*T,x*T+T,y*T+T)}yield}
  // Colonnades (the chapel cloister): columns one above the other, touching or one tile apart, are drawn as one unbroken
  // stone line (each shaft reaches up over the tile above), so the line is solid from column to column, gap tile included.
  if(!HB2_AREAS.has(A.id))for(let y=0;y<h;y++)for(let x=0;x<w;x++){const r=TILE_HIT[ch(x,y)];if(!r||!r.col||A.map[y][x]!==3)continue; const k=ch(x,y),X=x*T; // HB2 (owner 18:13): columns stand apart, walk between them
    const gap=ch(x,y+2)===k&&A.map[y+1][x]===0&&A.map[y+2][x]===3;if(ch(x,y+1)!==k&&!gap)continue;
    if(gap)A.map[y+1][x]=3;fill(X+r.col[0],y*T,X+r.col[1],(y+(gap?2:1))*T+r.base[3])}
  // Curved edges (HB1, owner: "cave walls and the rat-tunnel pool follow the drawn curve"). The rat tunnel's earth walls and
  // any water that blocks are painted as smooth shapes, not tile squares, so each 4 px cell along an edge asks the same
  // shape the painter uses (earthWallField, waterField) and is solid when most of its 16 pixels are drawn as wall or water.
  // That cuts the corners off wall tiles and adds the bulges that spill onto floor tiles. Tile middles never change (the
  // painter keeps them), so pathing, which samples tile centres, sees the same map as before.
  const wet=new Uint8Array(HW*h*C),nm=(x,y)=>x<0||y<0||x>=w||y>=h?'':AREA_TILES[A.rows[y][x]].name;
  for(let y=0;y<h;y++)for(let x=0;x<w;x++)if(A.map[y][x]===2)for(let j=0;j<C;j++)for(let i=0;i<C;i++)wet[(y*C+j)*HW+x*C+i]=1;
  const most=(f,cx,cy)=>{let n=0;for(let j=0;j<HIT_CELL;j++)for(let i=0;i<HIT_CELL;i++)if(f(cx*HIT_CELL+i,cy*HIT_CELL+j))n++;return n*2>=HIT_CELL*HIT_CELL};
  const isEarth=(x,y)=>{const n=nm(x,y);return n==='earth_wall'||n==='rat_hole'};
  let earth=0;for(let y=0;y<h&&!earth;y++)for(let x=0;x<w;x++)if(nm(x,y)==='earth_wall'){earth=1;break}
  if(earth){const E=earthWallField(A,nm);
    yield;for(let y=0;y<h;y++){for(let x=0;x<w;x++){if(objTile[y*w+x]||!E.edge(x,y))continue;const c=A.map[y][x],wallT=c===3&&isEarth(x,y);
      if(!wallT&&c!==0)continue; // other scenery keeps its own box
      for(let j=0;j<C;j++)for(let i=0;i<C;i++){const cx=x*C+i,cy=y*C+j,k=cy*HW+cx,solid=most(E.at,cx,cy);
        if(wallT)hit[k]=solid?1:0;else if(solid)hit[k]=1}}yield}
    // an object's own box stays solid even where it overlaps a wall tile we just opened up
    A.objs.forEach(o=>{if(!o.blocks)return;const B=OBJECT_HIT[o.kind],X=o.x*T+(o.ox||0),Y=o.y*T,m=OBJECT_SOLID[o.kind];
      if(B)B.forEach(b=>fill(X+b[0],Y+b[1],X+b[2],Y+b[3]));else for(let yy=0;yy<o.h;yy++)for(let xx=0;xx<o.w;xx++)if(!m||m[yy][xx]==='#')fill(X+xx*T,Y+yy*T,X+xx*T+T,Y+yy*T+T)})}
  // Water you can't wade (code 2): the same edge the painter draws (wading maps set their water to open ground, so they
  // have none and stay as they are). Land next to it, but never a bridge or wading water, takes the bulges.
  let anyW=0;for(let y=0;y<h&&!anyW;y++)for(let x=0;x<w;x++)if(A.map[y][x]===2&&!objTile[y*w+x]){anyW=1;break}
  if(anyW){const V=waterField(A,areaGroundOf(A)),f=(px,py)=>V(px,py)>=0,nearW=(x,y)=>{for(let j=-1;j<=1;j++)for(let i=-1;i<=1;i++)if(code(x+i,y+j)===2)return 1;return 0};
    yield;for(let y=0;y<h;y++){for(let x=0;x<w;x++){if(objTile[y*w+x])continue;const c=A.map[y][x];
      if(!(c===2||(c===0&&!A.slow[y*w+x]&&nm(x,y)!=='bridge'&&nearW(x,y))))continue;
      for(let j=0;j<C;j++)for(let i=0;i<C;i++){const cx=x*C+i,cy=y*C+j,k=cy*HW+cx,water=most(f,cx,cy);
        if(c===2){hit[k]=water?1:0;wet[k]=water?1:0}else if(water){hit[k]=1;wet[k]=1}}}yield}}
  for(let y=0;y<h;y++)for(let x=0;x<w;x++)orig[y*w+x]=A.map[y][x];
  A.map.hit=hit;A.map.hitW=HW;A.map.orig=orig;A.map.wet=wet}

// HB2 (owner, Dec 14 17:37-18:21: "do it more like that", from his Pixel notes examples): hitboxes read from the drawing.
// In an HB2 area the grid becomes 1 px, and every prop, rock, bush, crate, rubble pile or big tree blocks along the bottom
// of its own drawn shape, "the outline of the item, but up a little bit": low things (up to 16 px tall: rocks, crates,
// the cot, bush clumps) block their whole shape, taller ones only a band at their foot (8 px, or about a fifth of their
// height, at most 34 px: a column's foot, the tripod's feet, the dead tree's flared roots). New art gets this for free.
// Kept as before (HB1): tree trunks, rails, walls, water, cave walls, and buildings in HB_KEEP (their wall rule).
// Piloted in Wolfwood (v0.503), then every area (owner 18:56: "most of it's really good"; roll it out). Bushes block only
// their lower half, so you can walk behind their tops like a woodpile (owner 18:56).
const HB2_AREAS={has:id=>!HB2_OFF.has(id)},HB2_OFF=new Set(); // an area id in HB2_OFF keeps HB1's 4 px boxes
const HB_KEEP=new Set(['bank','townhouse','forge','wizard_tower','stable','bell_tower','mausoleum','crypt_mouth','shack','chapel','town_gate','hill_face','boar_cave_mouth',
  'sinkhole','bone_wall','sconce','banner']); // + its HB1 curve (sinkhole, owner loved it) and things hung on or built into walls
// Wall lines keep their whole HB1 shape: read from the drawing, a wall would only block a band at each tile's foot and you
// could walk through the line (the reach check found it at the graveyard fence, the chapel wall and Town 1's ring).
const HB_WALLS=new Set(['stone_wall','iron_fence','fence','fence_grate','broken_fence','palisade','rail_fence','rail_gate','gate','rock','bone_niche','earth_wall','rat_hole']);
// Low piles that are still worth walking behind block their lower half, like a bush (owner, HB2b: the smith's barrels).
// HB4 (owner, Dec 20): fallen logs too; the hide-tanning rack also blocks its lower half (and HB_TABLE fills its frame), so you can't step inside it.
const HB_HALF=new Set(['barrels','frog_rock','fallen_log','drying_rack']);
const hbBand=(h,half)=>half?Math.ceil(h/2):h<=16?h:Math.min(34,Math.max(8,Math.round(h*0.22)));
// The first row that blocks, for a thing drawn from row y0 to row y1 (the hitbox and the draw order both use this).
const hbTop=(y0,y1,flat,half)=>flat?y0:y1-hbBand(y1-y0+1,half)+1;
// Things that lie flat on the ground are drawn taller than 16 px in this view but have no "up" to walk behind: they block
// their whole shape (helpers' review: coffins, open graves, fallen bells). Tables, benches and counters block their whole
// footprint, legs and the space between them, so you can't stand under one.
const HB_FLAT=new Set(['coffin','open_coffin','smashed_coffin','sarcophagus','pine_box','dug_grave','fresh_dig','barrow','fallen_bell','bell_mold','slab','bedroll','cot','carpet','throne','herb_garden','saw_log','log_stack','firewood','robber_remains','hunter_remains','deer_bones','skull_pile','gnaw_pile']),
  HB_TABLE=new Set(['table','feast_table','gem_table','bench','pew','chop_block','orb_stand','altar','stall','market_stall','drying_rack']);
// HB3 (owner, Dec 14): "anywhere you can walk behind something, it draws in front of you, and you never look like you're
// standing on top of something". Anything whose picture rises above the ground it blocks (hbTop, the same line the hitbox
// uses) gets its own picture, sorted with characters like a tree: stand north of its foot and it covers you. The rest stays
// painted in the ground. It works by itself for new art. Shadows always stay in the ground.
// HB_STAND: upright things you can walk through or past that never block (a spade, a torn banner); sorted at their foot.
const HB3_OFF=new Set(),HB3_AREAS={has:id=>!HB3_OFF.has(id)}; // every area since the owner OK'd Town 1 (Dec 14 20:32); an id in HB3_OFF opts out
// Posts only ever cut in front of you, never fade (owner, Dec 14 20:32: "something as small as a lamp post").
const HB_POST=new Set(['lantern','torch','signpost','censer','stalagmite','orb_stand']);
const HB_STAND=new Set(['shovel','torn_banner','fishing_rod','fisher_kit','ground_lantern','camp_kit','candle','pack','loot_sack','flowers','toadstools','glow_caps']);
const HB_OVER=new Set(['cobweb','hung_censer']); // hang above your head: always drawn over you
const HB_FADE=[11,20]; // a picture at least this wide with this much to hide behind fades like a tree, so you never lose yourself
function propSorter(A,g0,use){
  const P=48,cv=document.createElement('canvas'),q=cv.getContext('2d',{willReadFrequently:true}),list=[];let cur=null;
  const begin=(x,y,w,h,k)=>{const pad=k.big?96:P;cv.width=w+pad*2;cv.height=h+pad*2; // setting the size clears it
    q.setTransform(1,0,0,1,pad-x,pad-y);k.x=x-pad;k.y=y-pad;cur=k;use(q);return true};
  const openAt=(x,y)=>x>=0&&y>=0&&x<A.w&&y<A.h&&A.map[y][x]===0;
  return{
    tile(n,tx,ty){if(n!=='sunk'&&!HB3_AREAS.has(A.id))return false; // the sunken stones are part of GY1, not the pilot
      if(n==='gate'||n==='sunk')return begin(tx*T,ty*T,T,T,{stand:1}); // gate posts; headstones in the flooded graveyard
      const th=TILE_HIT[A.rows[ty][tx]];if(AREA_TILES[A.rows[ty][tx]].walk||th==='none')return false;
      const wall=HB_WALLS.has(n)||th==='rail';if(wall&&!openAt(tx,ty-1))return false; // only a wall's north side can be walked behind
      return begin(tx*T,ty*T,T,T,{wall:wall?ty*T+(th==='rail'?4:0):null,flat:HB_FLAT.has(n),half:n==='bush',edge:wall,bush:n==='bush'?1:n==='dead_bush'?2:0})},
    obj(o){if(!HB3_AREAS.has(A.id))return false;if(o.kind==='sinkhole')return false; /* SINK2: a hole is flat, it stays in the ground under your feet */const st=HB_STAND.has(o.kind)?1:HB_OVER.has(o.kind)?2:0;if(!o.blocks&&!st)return false;
      if(st===1){const r=A.rows[o.y+o.h],t=r&&AREA_TILES[r[o.x]];if(t&&HB_WALLS.has(t.name))return false} // right behind a wall: the wall's top covers its foot, so it stays in the groundif(o.kind==='sconce'||o.kind==='banner'||o.kind==='bone_wall'||o.kind==='sinkhole')return false;
      return begin(o.x*T+(o.ox||0),o.y*T,o.w*T,o.h*T,{big:1,still:o.kind==='open_coffin'||HB_POST.has(o.kind),stand:st,flat:HB_FLAT.has(o.kind)&&!(o.kind==='open_coffin'&&(o.x*7+o.y*3)%4===3),half:HB_HALF.has(o.kind),wall:HB_KEEP.has(o.kind)?o.y*T:null,eye:o.kind==='orb_stand'})},
    done(){const k=cur,w=cv.width,h=cv.height;cur=null;use(g0);let y0=1e9,y1=-1,x0=1e9,x1=-1;
      const im=q.getImageData(0,0,w,h),d=im.data;
      for(let y=0,i=3;y<h;y++)for(let x=0;x<w;x++,i+=4)if(d[i]>=200){if(y<y0)y0=y;if(y>y1)y1=y;if(x<x0)x0=x;if(x>x1)x1=x}
      const flat=()=>g0.drawImage(cv,k.x,k.y);
      if(y1<0){flat();return}
      const Y0=k.y+y0,Y1=k.y+y1,top=k.stand?Y1:k.wall!==null?k.wall:hbTop(Y0,Y1,k.flat,k.half),rise=top-Y0;
      if(rise<3){flat();return} // nothing to walk behind: it stays in the ground
      const pw=x1-x0+1,ph=y1-y0+1,pic=document.createElement('canvas');pic.width=pw;pic.height=ph;const pg=pic.getContext('2d'),pd=pg.createImageData(pw,ph),e=pd.data;
      for(let y=0;y<ph;y++)for(let x=0;x<pw;x++){const s=((y+y0)*w+x+x0)*4,t=(y*pw+x)*4;if(d[s+3]<200)continue;e[t]=d[s];e[t+1]=d[s+1];e[t+2]=d[s+2];e[t+3]=255;d[s+3]=0}
      pg.putImageData(pd,0,0);q.setTransform(1,0,0,1,0,0);q.putImageData(im,0,0);flat(); // what's left (its shadow) goes in the ground
      const px=k.x+x0,foot=k.stand===2?Y1+T*2:k.edge?k.wall+8:Math.max(top+1,Y1-3);
      const r={tree:pic,prop:1,x:px,y:foot,px:px,py:Y0,w:pw,h:ph,sx:0,sy:0,b:[px,Y0,px+pw-1,Y1],a:1,still:k.still||k.stand===2||pw<HB_FADE[0]||rise<HB_FADE[1]};if(k.bush&&WINDY)r.bush={d:e.slice(),w:pw,h:ph,dead:k.bush===2}; /* js/wind.js */if(k.eye)r.eye=1; // the wizard's orb: its eye moves (drawOrbEye)
      list.push(r);A.trees.push(r)},
    // One sheet for all of them, so an area with hundreds of gravestones and fence posts doesn't keep hundreds of canvases.
    pack(){if(!list.length)return;const W=512;let x=0,y=0,rh=0;const at=[];
      list.forEach(r=>{if(x+r.w>W){x=0;y+=rh+1;rh=0}at.push([x,y]);x+=r.w+1;rh=Math.max(rh,r.h)});
      const s=document.createElement('canvas');s.width=W;s.height=y+rh;const g=s.getContext('2d');
      list.forEach((r,i)=>{g.drawImage(r.tree,at[i][0],at[i][1]);r.sx=at[i][0];r.sy=at[i][1]});const t={c:s};list.forEach(r=>{r.tree=t})}}}
// NEW1: a generator too, paused every row, prop and few trees (owner, Dec 18: freezes walking into the crossroads).
function* hb2RefineGen(A){
  if(!HB2_AREAS.has(A.id)||!A.hbRec)return;
  const M=A.map,C0=HIT_CELL,W=A.w*T,H=A.h*T,oh=M.hit,ow=M.wet,oW=M.hitW,hit=new Uint8Array(W*H),wet=new Uint8Array(W*H);
  for(let y=0;y<H;y++){for(let x=0;x<W;x++){const k=Math.floor(y/C0)*oW+Math.floor(x/C0);hit[y*W+x]=oh[k];wet[y*W+x]=ow[k]}if(y%16===15)yield}
  const clear=(x0,y0,x1,y1)=>{for(let y=Math.max(0,y0);y<Math.min(H,y1);y++)for(let x=Math.max(0,x0);x<Math.min(W,x1);x++)hit[y*W+x]=0};
  const feet=[]; // each thing's drawn pixels, as a flat list x,y,x,y...
  const fromRects=r=>{const p=[];for(let i=0;i<r.length;i+=4)for(let y=r[i+1];y<r[i+1]+r[i+3];y++)for(let x=r[i];x<r[i]+r[i+2];x++)p.push(x,y);return p};
  const fromImg=(c,ox,oy)=>{const d=c.getContext('2d').getImageData(0,0,c.width,c.height).data,p=[];
    for(let y=0;y<c.height;y++)for(let x=0;x<c.width;x++)if(d[(y*c.width+x)*4+3]>=200)p.push(ox+x,oy+y);return p};
  const open=(x,y)=>x>=0&&y>=0&&x<A.w&&y<A.h&&M[y][x]===0;
  const tileName=(x,y)=>AREA_TILES[A.rows[y][x]].name,solidObj=new Uint8Array(A.w*A.h);
  A.objs.forEach(o=>{if(!o.blocks)return;const m=OBJECT_SOLID[o.kind];for(let y=o.y;y<o.y+o.h;y++)for(let x=o.x;x<o.x+o.w;x++)if(!m||m[y-o.y][x-o.x]==='#')solidObj[y*A.w+x]=1});
  // scenery tiles that border open ground (inner tiles of a thick stand stay solid, as in HB1)
  yield;for(let ty=0;ty<A.h;ty++){if(ty)yield;for(let tx=0;tx<A.w;tx++){const r=A.hbRec['t'+tx+','+ty],k=A.rows[ty][tx],th=TILE_HIT[k];
    const n=tileName(tx,ty),bush=n==='bush'||n==='dead_bush'; // a bush tile reads its own drawing (lower half), not a trunk box
    if(!r||!r.length||M[ty][tx]!==3||solidObj[ty*A.w+tx]||(th&&!bush&&(th.trunk||th==='rail')))continue;if(n==='tree'||n==='dead_tree'||n==='fir'||HB_WALLS.has(n))continue;
    if(![[1,0],[-1,0],[0,1],[0,-1]].some(([dx,dy])=>open(tx+dx,ty+dy)))continue;
    clear(tx*T,ty*T,tx*T+T,ty*T+T);const fp=fromRects(r);fp.half=n==='bush'||n==='dead_bush';fp.flat=HB_FLAT.has(n);fp.table=HB_TABLE.has(n);feet.push(fp)}}
  for(const k in A.hbRec)if(k[0]==='s'&&A.hbRec[k].length){const fp=fromRects(A.hbRec[k]);fp.half=1;feet.push(fp)} // headstones standing in water you can wade
  // props: drawn on the ground (their recorded rects) or on their own picture (sorted props, big trees)
  for(let i=0;i<A.objs.length;i++){const o=A.objs[i];if(!o.blocks||HB_KEEP.has(o.kind))continue;yield;
    const t=A.trees.find(e=>e.obj===o),r=A.hbRec['o'+i];let p=null;
    if(t){const c=t.tree.c||t.tree;if(c&&c.width)p=fromImg(c,t.px,t.py)}else if(r&&r.length)p=fromRects(r);
    if(!p||!p.length)continue;p.flat=HB_FLAT.has(o.kind);p.table=HB_TABLE.has(o.kind);p.half=HB_HALF.has(o.kind);
    const X=o.x*T+(o.ox||0),Y=o.y*T,B=OBJECT_HIT[o.kind],m=OBJECT_SOLID[o.kind];
    if(Array.isArray(B))B.forEach(b=>clear(X+b[0],Y+b[1],X+b[2],Y+b[3]));
    for(let y=0;y<o.h;y++)for(let x=0;x<o.w;x++)if(!m||m[y][x]==='#')clear(X+x*T,Y+y*T,X+x*T+T,Y+y*T+T);
    feet.push(p)}
  // Wolfwood bushes: a clump filling a gap in the treeline blocks its own shape (not a trunk); a small bush at a tree's foot
  // blocks too, on top of the trunk
  let nb=0;for(const e of A.trees){if(!e.hbTile)continue;const[tx,ty,kind]=e.hbTile,c=e.tree.c||e.tree;if(!c||!c.width)continue;if(++nb%8===0)yield;
    if(kind===2&&[[1,0],[-1,0],[0,1],[0,-1]].some(([dx,dy])=>open(tx+dx,ty+dy)))clear(tx*T,ty*T,tx*T+T,ty*T+T);
    const fp=fromImg(c,e.px,e.py);fp.half=1;feet.push(fp)}
  yield;for(let fi=0;fi<feet.length;fi++){const p=feet[fi];if(fi%16===15)yield;let y0=1e9,y1=-1;for(let i=1;i<p.length;i+=2){if(p[i]<y0)y0=p[i];if(p[i]>y1)y1=p[i]}
    const top=hbTop(y0,y1,p.flat,p.half);
    if(p.table){const lo={},hi={};for(let i=0;i<p.length;i+=2){const x=p[i],y=p[i+1];if(lo[y]===undefined||x<lo[y])lo[y]=x;if(hi[y]===undefined||x>hi[y])hi[y]=x}
      // a table's footprint: from its top edge down to its feet, as wide as the top at each row (fills between the legs)
      let L=1e9,R=-1;for(const y in lo){if(lo[y]<L)L=lo[y];if(hi[y]>R)R=hi[y]}const tb=Math.max(y0,y1-hbBand(y1-y0+1,p.half)+1);
      for(let y=tb;y<=y1;y++){const a=lo[y]!==undefined?lo[y]:L,b=hi[y]!==undefined?hi[y]:R;for(let x=a;x<=b;x++)if(x>=0&&y>=0&&x<W&&y<H)hit[y*W+x]=1}continue}
    for(let i=0;i<p.length;i+=2){const x=p[i],y=p[i+1];if(y>=top&&x>=0&&y>=0&&x<W&&y<H)hit[y*W+x]=1}}
  yield;
  // the smith's dog (owner 18:20): lies in one spot, so it gets a fixed hitbox, the lower half of its sleeping shape:
  // walk behind it, never over it
  (A.critDefs||[]).forEach(d=>{if(d.kind!=='dog')return;let G=null;try{G=dogFrame({kind:'dog',st:'sleep',t:0,dir:1,rise:0,bark:0})}catch(e){}
    if(!G||!G.length)G=Array.from({length:12},()=>'#'.repeat(25));const w=G[0].length,x0=Math.round(d.x)-(w>>1),y0=Math.round(d.y)-G.length;
    for(let j=G.length>>1;j<G.length;j++)for(let i=0;i<w;i++){const x=x0+i,y=y0+j;if(G[j][i]!=='.'&&x>=0&&y>=0&&x<W&&y<H)hit[y*W+x]=1}});
  if(GATE3)garden3Hits(A,hit,W); // GARDEN2 (js/town3.js)
  M.hit=hit;M.wet=wet;M.hitW=W;M.hitCell=1}
/* ---------- GRD1 ground love pass (Art 2 DRAFT, Dec 18; only with ?ground2, only the crossroads for now) ----------
   Owner: "not enough patches of this and that". Techniques taken from pixel tile guides (technique only, our palette):
   1) patches at several sizes, each a soft ragged blob (wider than tall in the 3/4 view), with plain negative space
      between them so it never turns to noise; 2) clusters, not an even sprinkle: flowers, clover, pebbles and tufts come
      in little groups; 3) the ground tells you where things are: damp and lusher toward water and under trees, dry and
      worn to bare dirt where feet go (along the roads, round the campfire, a trodden shortcut or two).
   Stable: every roll is the painter's own hash (ah/noiseGrid), never rng() or rnd(), so spawns and the sim don't move. */
const GROUND2=!(typeof location!=='undefined'&&/[?&]ground2=0\b/.test(location.search)); // live in G2_AREAS since GRD2 (owner passed it Dec 18 21:27); ?ground2=0 = the old ground
const G2_AREAS=new Set(['crossroads','town1','graveyard']); // town1 with COB1 (owner, Dec 19 01:10); graveyard GRD2 step 2 (Dec 19, with HS2)
// Grass looks, each four tones that stand in for the four normal grass tones (AP.gg), so the old 8 x 8 patch pattern shows through.
const G2P={damp:['#1d2a21','#1e2b22','#202d23','#1f2b21'],lush:['#293822','#2a3a23','#2c3c24','#2a3922'],dry:['#313220','#333421','#353622','#323320'],
  worn:['#3a3527','#3b3628','#3d3829','#3a3627'],bare:['#463b2d','#473c2e','#493e2f','#463b2d'],moss:['#273d1f','#283e20','#2a4021','#283e1f']};
// GRD2 step 2, the graveyard: dead grass gets the same patches in its own dead tones (stand-ins for AP.dg): sodden and dark by
// the water, a last sickly green in clumps, dull moss, pale straw where it's dry; worn and bare dirt are the same as the live
// grass so the paths match. No clover or flowers on dead ground (area-rules: dead areas are dead all the way).
const G2D={damp:['#1f211b','#20221c','#22241d','#21221b'],lush:['#272b1f','#282c20','#2b2f21','#2a2d20'],dry:['#37341f','#393620','#3b3822','#383520'],
  worn:G2P.worn,bare:G2P.bare,moss:['#252f1e','#26301f','#283220','#27301e']};
// Desire lines, in tiles: a trodden shortcut from the campfire to the road, and Old Wick's way from the road round the bush to his bank.
const G2_TRAILS={crossroads:[[[20.6,25.8],[22.5,25.6],[24.2,25.9]],[[27.2,8.0],[29.4,7.4],[31.6,7.6],[33.6,8.5]]]};
function g2Dist(src,W,H,cap){ // pixel distance (chamfer 3-4, /3) from every pixel to the nearest source pixel, capped
  const D=new Float32Array(W*H);for(let i=0;i<W*H;i++)D[i]=src[i]?0:cap*3;
  for(let y=0;y<H;y++)for(let x=0;x<W;x++){const i=y*W+x;let d=D[i];if(!d)continue;
    if(x>0)d=Math.min(d,D[i-1]+3);if(y>0){d=Math.min(d,D[i-W]+3);if(x>0)d=Math.min(d,D[i-W-1]+4);if(x<W-1)d=Math.min(d,D[i-W+1]+4)}D[i]=d}
  for(let y=H-1;y>=0;y--)for(let x=W-1;x>=0;x--){const i=y*W+x;let d=D[i];if(!d)continue;
    if(x<W-1)d=Math.min(d,D[i+1]+3);if(y<H-1){d=Math.min(d,D[i+W]+3);if(x<W-1)d=Math.min(d,D[i+W+1]+4);if(x>0)d=Math.min(d,D[i+W-1]+4)}D[i]=d}
  for(let i=0;i<W*H;i++)D[i]=Math.min(cap,D[i]/3);return D}
// The big pass: every grass pixel gets a look (damp, lush, moss, normal, dry, worn, bare) from a few soft noise fields at
// different sizes, nudged by how far it is from water, trees and paths. Called from paintGroundGen before the picture goes down.
function ground2Px(A,types,at,d32,W,H){
  if(!GROUND2||!(G2_AREAS.has(A.id)||cobOn(A)))return; // COB1 round 2: the town gets the new grass in the cobble draft (owner: see it next to the stone)
  const gi=types.indexOf('grass'),di=types.indexOf('dead_grass');if(gi<0&&di<0)return;
  const pack=h=>(255<<24)|(parseInt(h.slice(5,7),16)<<16)|(parseInt(h.slice(3,5),16)<<8)|parseInt(h.slice(1,3),16);
  const tone=new Map();AP.gg.forEach((c,k)=>tone.set(pack(c),k));AP.dg.forEach((c,k)=>tone.set(pack(c),k));
  const PK={},PD={};for(const k in G2P){PK[k]=G2P[k].map(pack);PD[k]=G2D[k].map(pack)}
  const isP=new Uint8Array(W*H),isW=new Uint8Array(W*H),isT=new Uint8Array(W*H);
  const pathT=new Set(['dirt_path','road','gate','bridge'].map(n=>types.indexOf(n)).filter(i=>i>=0)),wetT=new Set(['water','marsh','mud'].map(n=>types.indexOf(n)).filter(i=>i>=0));
  for(let i=0;i<W*H;i++){if(pathT.has(at[i]))isP[i]=1;if(wetT.has(at[i]))isW[i]=1}
  for(let ty=0;ty<A.h;ty++)for(let tx=0;tx<A.w;tx++){const n=AREA_TILES[A.rows[ty][tx]].name;if(n==='tree'||n==='fir'||n==='bush'||n==='dead_tree')for(let oy=4;oy<12;oy++)for(let ox=4;ox<12;ox++)isT[(ty*T+oy)*W+tx*T+ox]=1}
  const wob=noiseGrid(4096,64,9,707);(G2_TRAILS[A.id]||[]).forEach(L=>{for(let s=1;s<L.length;s++){const [x0,y0]=L[s-1],[x1,y1]=L[s],n=Math.ceil(Math.hypot(x1-x0,y1-y0)*T);
    const len=Math.hypot(x1-x0,y1-y0),nx=-(y1-y0)/len,ny=(x1-x0)/len; // a trodden line wanders a little and is 2-3 px wide
    for(let k=0;k<=n;k++){const w=wob(k+s*97,3)-0.5,px=Math.round((x0+(x1-x0)*k/n)*T+nx*w*5),py=Math.round((y0+(y1-y0)*k/n)*T+ny*w*5);
      if(ah(k>>2,s,708)<0.12)continue; // the odd gap where the grass has grown back
      for(let dy=-1;dy<=1;dy++)for(let dx=-1;dx<=1;dx++){if(dx&&dy)continue;const X=px+dx,Y=py+dy;if(X>=0&&Y>=0&&X<W&&Y<H)isP[Y*W+X]=2}}}});
  const dP=g2Dist(isP,W,H,24),dW=g2Dist(isW,W,H,56),dT=g2Dist(isT,W,H,40);
  // Noise at three sizes (big moist/dry swathes, mid patches, small clumps), stretched sideways so blobs sit wider than tall,
  // plus a 3 px jitter for ragged pixel edges.
  const big=noiseGrid(W+64,H+64,72,701),big2=noiseGrid(W+64,H+64,40,702),mid=noiseGrid(W+64,H+64,26,703),sml=noiseGrid(W+64,H+64,14,704),jit=noiseGrid(W+64,H+64,3,705),lush=noiseGrid(W+64,H+64,22,706);
  const reg=new Uint8Array(W*H),dead=new Uint8Array(W*H);A.g2reg=reg;A.g2W=W;A.g2dead=dead; // 0 not grass, 1 damp, 2 lush, 3 moss, 4 normal, 5 dry, 6 worn, 7 bare (the detail pass reads it)
  for(let y=0;y<H;y++){const yy=y*1.6;for(let x=0;x<W;x++){const i=y*W+x;if(at[i]!==gi&&at[i]!==di)continue;if(at[i]===di)dead[i]=1;
    const j=(jit(x,y)-0.5)*0.16,trail=isP[i]===2;
    // How damp: the big swathes, wetter near water and under trees, drier by the roads.
    let m=big(x,yy)*0.6+big2(x,yy)*0.4-0.5;m+=Math.max(0,1-dW[i]/56)*0.42+Math.max(0,1-dT[i]/40)*0.2-Math.max(0,1-dP[i]/24)*0.18;
    // Wear: certain right by a path, then ragged and patchy a few pixels out (feet stray off the edge more in some spots).
    const wr=(dP[i]<=1.5?1:0)+Math.max(0,1-dP[i]/(trail?5:7))*(0.55+mid(x+31,y)*0.7)+j*1.5;
    let r;
    if(wr>0.95||(trail&&dP[i]<2.2))r=(wr>1.25&&sml(x,yy)>0.45)||(trail&&dP[i]<1)?7:6;
    else if(mid(x,yy)+j>0.76&&m<0.12)r=7;                    // a bare dirt scuff in dry ground
    else if(m+j>0.3)r=sml(x+50,yy)+j>0.62?3:1;               // damp, with moss in clumps
    else if(m+j>0.16)r=1;
    else if(m+j<-0.22)r=5;                                   // dry, sun-yellowed
    else r=lush(x,yy)+j>0.6?2:4;                            // normal, with lusher clumps
    reg[i]=r;if(r===4)continue;
    const k=tone.has(d32[i])?tone.get(d32[i]):(x>>3^y>>3)&3,P=(dead[i]?PD:PK)[['','damp','lush','moss','','dry','worn','bare'][r]];d32[i]=P[k]}}}
// The small things, in clusters: clover and wildflowers in the lush and normal grass, moss stars in the damp, pebbles on
// bare dirt and the worn edges, tall tufts standing along the edge of the wear (where feet don't go). Drawn with R after
// the usual tufts; tufts are only drawn on the ground they belong to.
function ground2Detail(A,R){
  const reg=A.g2reg;if(!reg)return;const W=A.g2W,H=reg.length/W,rg=(x,y)=>x<0||y<0||x>=W||y>=H?0:reg[y*W+x];
  const DG=A.g2dead,dd=(x,y)=>DG&&x>=0&&y>=0&&x<W&&y<H&&DG[y*W+x]; // dead grass (graveyard): no clover or flowers, straw tufts
  const CS=40; // one cluster roll per 40 x 40 px cell, several kinds
  for(let cy=0;cy*CS<H;cy++)for(let cx=0;cx*CS<W;cx++)for(let s=0;s<3;s++){
    const r0=ah(cx,cy,720+s),ox=cx*CS+Math.floor(ah(cx,cy,730+s)*CS),oy=cy*CS+Math.floor(ah(cx,cy,740+s)*CS),here=rg(ox,oy);if(!here)continue;
    const put=(n,rad,f)=>{for(let k=0;k<n;k++){const a=ah(cx*7+k,cy*5+s,750)*6.283,d=Math.sqrt(ah(cx+k,cy*3+s,751))*rad,x=Math.round(ox+Math.cos(a)*d*1.5),y=Math.round(oy+Math.sin(a)*d*0.8);f(x,y,k)}};
    if((here===2||here===4)&&r0<0.34&&!dd(ox,oy)){ // clover: little three-leaf clumps, one or two with a white head
      put(6+Math.floor(ah(cx,cy,760)*8),7,(x,y,k)=>{const g=rg(x,y);if(g!==2&&g!==4&&g!==1||dd(x,y))return;R(x,y,1,1,'#3e5632');R(x-1,y+1,1,1,'#344a2c');R(x+1,y+1,1,1,'#344a2c');R(x,y+1,1,1,'#2a3a24');if(k<2&&ah(x,y,761)<0.5)R(x,y-1,1,1,'#b8b4a0')})}
    else if((here===2||here===4||here===5)&&r0<0.5&&!dd(ox,oy)){ // wildflowers: a loose drift of one colour, the odd one of another
      const col=['#9a86b0','#c8b45a','#b8b4a0','#a8605a'][Math.floor(ah(cx,cy,762)*4)];
      put(5+Math.floor(ah(cx,cy,763)*7),9,(x,y,k)=>{const g=rg(x,y);if(!g||g>=6||dd(x,y))return;R(x,y+1,1,1,'#2e3e26');R(x,y,1,1,k===3?'#b8b4a0':col);if(k%3===0)R(x+1,y+1,1,1,'#34452c')})}
    else if((here===1||here===3)&&r0<0.55){ // damp: star moss cushions and a darker wet spot
      put(4+Math.floor(ah(cx,cy,764)*5),6,(x,y,k)=>{if(rg(x,y)!==1&&rg(x,y)!==3)return;if(k===0){R(x-2,y,5,2,'#1a231a');return}R(x,y,2,1,'#3a5230');R(x,y+1,2,1,'#2a3c24');if(k%2)R(x+1,y-1,1,1,'#4a6238')})}
    else if((here===6||here===7)&&r0<0.7){ // pebbles kicked to the side: a few stones, light on top, dark under
      put(3+Math.floor(ah(cx,cy,765)*5),5,(x,y,k)=>{const g=rg(x,y);if(g<6)return;const big=k===0&&ah(x,y,766)<0.5;
        if(big){R(x-1,y+1,3,1,'#1e1a14');R(x-1,y,3,1,'#57504a');R(x,y-1,2,1,'#6e675e')}else{R(x,y+1,1,1,'#1e1a14');R(x,y,1,1,k%2?'#6e675e':'#5a5248')}})}
    else if(here===5&&r0<0.8){ // dry: a scatter of straw-coloured stalks
      put(5,8,(x,y,k)=>{if(rg(x,y)!==5)return;R(x,y,1,2,'#4a4630');if(k%2)R(x,y-1,1,1,'#5e5838')})}}
  // Tall tufts stand just past the edge of the wear, in runs, where feet don't reach: 3 px blades, lit tips.
  for(let y=2;y<H-2;y+=3)for(let x=2;x<W-2;x+=3){const r=rg(x,y);if(r<1||r>5)continue;
    let edge=0;for(let k=1;k<=3&&!edge;k++)if(rg(x+k,y)>=6||rg(x-k,y)>=6||rg(x,y+k)>=6||rg(x,y-k)>=6)edge=1;
    if(!edge||ah(x>>2,y>>2,770)>0.42)continue;const h=ah(x,y,771)<0.5,D=dd(x,y);
    R(x,y-1,1,2+(h?1:0),D?'#3a3727':'#33402c');R(x+1,y,1,2,D?'#34311f':'#2c3a27');R(x-1,y,1,2,D?'#34311f':'#2c3a27');R(x,y-1-(h?1:0),1,1,D?'#4c4632':'#46583a');if(WINDY)windTuft(A,'g'+(D?1:0)+(h?1:0),x,y,(a,b)=>{const q=rg(a,b);return q&&q<6&&(q===r||q===4||r===4)})}
  A.g2reg=null;A.g2dead=null} // done with it: free the memory
// Turn the usual even sprinkle of grass tufts down where the new pass has its own (worn, bare and moss ground).
function ground2Skip(A,x,y){const g=A.g2reg;if(!g)return false;const r=g[y*A.g2W+x];return r===6||r===7||r===3}
/* ---------- GRD2 Wolfwood needles floor (Art 2 DRAFT, Dec 19; only with ?needles2, only Wolfwood) ----------
   Owner, Dec 18-19: "more dynamic ... not enough patches of this and that", like the crossroads grass pass, but Wolfwood's
   floor is almost all needles, moss and blight, so it gets its own needles recipe (not the grass one). Technique taken from
   pixel texture/tile guides (technique only; our palette and Dusk hush stay): 1) block out the big light/dark areas first
   (soft swathes at a few sizes, wider than tall in the 3/4 view), then add a few simple clusters on top, repeated with a
   varied spread, never lone orphan pixels; 2) negative space: detail lives in select spots and the plain floor between them
   lets the texture be implied, so it never turns to noise; 3) balance: a cluster here wants a smaller one somewhere near,
   not an even sprinkle. The ground tells you where things are: thick dark needle litter right under the firs, mossy
   cushions in damp hollows and by water and moss, bare packed earth and scuffs along the road and paths, a ragged grey edge
   where the blight bleeds into the needles, the odd pine-cone cluster and a few twigs. No flowers, nothing brighter.
   Stable: the painter's own hash and noise only (ah/noiseGrid), never rng() or rnd(). Baked once into the ground picture. */
const NEEDLES2=GROUND2&&!(typeof location!=='undefined'&&/[?&]needles2=0\b/.test(location.search)); // live in Wolfwood since GRD2 (owner, Dec 19 16:28: "go live now"); ?needles2=0 = the old floor
const n2On=A=>NEEDLES2&&(A.id==='wolfwood'||chap3On(A)); // CHAP3 draft: the wood's floor carries on into the chapel's (js/chap3.js)
// TREE1 (owner, Dec 19 16:27): with the new trees the dark carpet under the pines (it read as shadow) becomes rusty needle clumps you can see.
const n2Rust=A=>typeof t2On==='function'&&(A.id==='wolfwood'||chap3On(A))&&t2On(A);
// Four tones per look, standing in for the four needle (AP.needles) or moss (AP.mossG) tones, so the soft 8 x 8 patches show through.
const N2P={litter:['#211e17','#231f17','#252118','#201d16'],rust:['#3a3020','#3d3221','#403422','#382f1f'],damp:['#262a1e','#282c1f','#2a2e20','#26291d'],
  cush:['#2a3b21','#2c3e22','#2f4024','#29391f'],rustbed:['#33291c','#362b1d','#392e1f','#30271b'],worn:['#342f24','#363025','#383226','#342e23'],bare:['#3e3529','#40362a','#42382b','#3e3428'],
  bleed:['#32302a','#34322b','#36342c','#31302a'],
  mossUp:['#2f4025','#314326','#344628','#2e3e24'],mossHol:['#202b1b','#212c1c','#232e1d','#1f2a1a'],mossLit:['#262a1d','#28291c','#2a2b1d','#25281b']};
function needles2Px(A,types,at,d32,W,H){
  if(!n2On(A))return;A.n2rustPre=n2Rust(A);const ni=types.indexOf('needles'),fi=types.indexOf('fern'),mi=types.indexOf('moss'),bi=types.indexOf('blight');if(ni<0&&mi<0)return;
  const pack=h=>(255<<24)|(parseInt(h.slice(5,7),16)<<16)|(parseInt(h.slice(3,5),16)<<8)|parseInt(h.slice(1,3),16);
  const tone=new Map();AP.needles.forEach((c,k)=>tone.set(pack(c),k));AP.mossG.forEach((c,k)=>tone.set(pack(c),k));
  const PK={};for(const k in N2P)PK[k]=N2P[k].map(pack);
  const N=W*H,isP=new Uint8Array(N),isW=new Uint8Array(N),isT=new Uint8Array(N),isM=new Uint8Array(N),isB=new Uint8Array(N);
  const pathT=new Set(['dirt_path','road','gate','bridge'].map(n=>types.indexOf(n)).filter(i=>i>=0)),wetT=new Set(['water','marsh','mud'].map(n=>types.indexOf(n)).filter(i=>i>=0));
  for(let i=0;i<N;i++){const t=at[i];if(pathT.has(t))isP[i]=1;if(wetT.has(t))isW[i]=1;if(t===mi)isM[i]=1;if(t===bi)isB[i]=1}
  // where the fir trunks stand: the litter is thickest right round them (the canopy drips its needles there). Firs only
  // (owner, Dec 19 16:11): leafy trees, bushes and dead trees drop no needles.
  for(let ty=0;ty<A.h;ty++)for(let tx=0;tx<A.w;tx++){const n=AREA_TILES[A.rows[ty][tx]].name;if(n==='fir'||A.n2rustPre&&n==='tree')for(let oy=6;oy<14;oy++)for(let ox=5;ox<11;ox++)isT[(ty*T+oy)*W+tx*T+ox]=1}
  const dP=g2Dist(isP,W,H,20),dW=g2Dist(isW,W,H,40),dT=g2Dist(isT,W,H,24),dM=g2Dist(isM,W,H,16),dB=g2Dist(isB,W,H,10);
  const GH=Math.ceil(H*1.6)+64,big=noiseGrid(W+64,GH,70,901),big2=noiseGrid(W+64,GH,38,902),mid=noiseGrid(W+64,GH,22,903),sml=noiseGrid(W+64,GH,11,904),jit=noiseGrid(W+64,GH,3,905),drift=noiseGrid(W+64,GH,30,906);
  const reg=new Uint8Array(N);A.n2reg=reg;A.n2W=W;A.n2rust=n2Rust(A); // 1 litter, 2 rust drift, 3 moss cushion, 4 plain, 5 worn, 6 bare, 7 blight bleed, 8 damp; 9-11 moss tiles (cushion, hollow, plain); 12 needles over moss
  for(let y=0;y<H;y++){const yy=y*1.6;for(let x=0;x<W;x++){const i=y*W+x,t=at[i];const nd=t===ni||t===fi,ms=t===mi;if(!nd&&!ms)continue;
    const j=(jit(x,y)-0.5)*0.16,k=tone.has(d32[i])?tone.get(d32[i]):(x>>3^y>>3)&3;
    const m=big(x,yy)*0.6+big2(x,yy)*0.4-0.5+Math.max(0,1-dW[i]/40)*0.45+(nd?Math.max(0,1-dM[i]/16)*0.22:0);
    const wr=(dP[i]<=1.5?1:0)+Math.max(0,1-dP[i]/7)*(0.5+mid(x+31,yy)*0.7)+j*1.5;
    const lit=Math.max(0,1-dT[i]/14)*(0.75+mid(x+77,yy)*0.6)+j;
    let r;
    if(ms){ // moss tiles: raised cushions with dark hollows between, worn by the path, needles dropped on it under the firs
      if(wr>0.95)r=wr>1.25&&sml(x,yy)>0.5?6:5;
      else if(lit>0.75&&sml(x+13,yy)>0.45)r=12;
      else{const c=sml(x+40,yy)*0.7+mid(x,yy)*0.3+j;r=c>0.6?9:c<0.33?10:11}}
    else{
      const bl=Math.max(0,1-dB[i]/10)*(0.55+mid(x+90,yy)*0.8)+j;
      if(wr>0.95)r=wr>1.25&&sml(x,yy)>0.45?6:5;                    // packed earth along the road and paths, bare scuffs
      else if(bl>0.72)r=7;                                       // the blight bleeding in, ragged
      else if(m+j>0.3)r=sml(x+50,yy)+j>0.58?3:8;                 // damp hollow, with moss cushions in it
      else if(lit>0.62)r=1;                                      // thick dark litter under the firs
      else if(drift(x,yy)+j>0.7&&m<0.15)r=2;                     // a drift of fresh rusty needles
      else if(mid(x+5,yy)+j>0.8&&m<0.05&&dP[i]<14)r=6;           // the odd trodden scuff near a way
      else r=4}
    reg[i]=r;if(r===4||r===11)continue;
    d32[i]=PK[[ '',A.n2rust?'rustbed':'litter','rust','cush','','worn','bare','bleed','damp','mossUp','mossHol','',A.n2rust?'rustbed':'litter'][r]][k]}}}
// The small things, in clusters with plain floor between: short needle strokes (lit above, dark below), pine-cone groups
// under the firs, a few twigs, moss stars on the cushions, pebbles on the packed earth, ash flecks where the blight bleeds.
function needles2Detail(A,R){
  const reg=A.n2reg;if(!reg)return;const W=A.n2W,H=reg.length/W,rg=(x,y)=>x<0||y<0||x>=W||y>=H?0:reg[y*W+x];
  const CS=36;
  for(let cy=0;cy*CS<H;cy++)for(let cx=0;cx*CS<W;cx++)for(let s=0;s<3;s++){
    const r0=ah(cx,cy,920+s),ox=cx*CS+Math.floor(ah(cx,cy,930+s)*CS),oy=cy*CS+Math.floor(ah(cx,cy,940+s)*CS),here=rg(ox,oy);if(!here)continue;
    const put=(n,rad,f)=>{for(let k=0;k<n;k++){const a=ah(cx*7+k,cy*5+s,950)*6.283,d=Math.sqrt(ah(cx+k,cy*3+s,951))*rad,x=Math.round(ox+Math.cos(a)*d*1.6),y=Math.round(oy+Math.sin(a)*d*0.75);f(x,y,k)}};
    const ndl=g=>g===1||g===2||g===4||g===8||g===12;
    if(here===1&&r0<(A.n2rust?0.3:0.22)&&s===0){ // pine cones, two to four lying together under a fir
      put(2+Math.floor(ah(cx,cy,960)*3),5,(x,y,k)=>{if(rg(x,y)!==1&&rg(x,y)!==4)return;R(x-1,y+2,4,1,'#1a1712');R(x,y,2,2,AP.cone);R(x,y+1,1,1,'#45351f');R(x+1,y-1,1,1,'#6c5538');if(k===0)R(x+2,y+1,1,1,'#45351f')})}
    else if(ndl(here)&&r0<(A.n2rust&&here===1?0.95:0.55)){ // a clump of fallen needles: short strokes, lit on top and a dark pixel under, lying every which way
      const lit=here===1?(A.n2rust?'#5e4529':'#3a3022'):'#463a28';
      put(5+Math.floor(ah(cx,cy,962)*7),8,(x,y,k)=>{if(!ndl(rg(x,y)))return;const d=ah(x,y,963);
        if(d<0.4){R(x,y,2,1,lit);R(x,y+1,2,1,'#1d1a14')}else if(d<0.7){R(x,y,1,1,lit);R(x+1,y+1,1,1,lit);R(x+1,y+2,1,1,'#1d1a14')}else{R(x+1,y,1,1,lit);R(x,y+1,1,1,lit);R(x,y+2,1,1,'#1d1a14')}})}
    else if((here===3||here===9||here===8||here===11)&&r0<0.85){ // moss cushions: soft lit tops on a shadow line
      put(4+Math.floor(ah(cx,cy,964)*5),7,(x,y,k)=>{const g=rg(x,y);if(g!==3&&g!==9&&g!==8&&g!==11)return;R(x-1,y+1,4,1,'#1b2517');R(x,y,2,1,'#3a4d2c');if(k%2)R(x+2,y,1,1,'#33452a');if(k%3===0)R(x,y-1,1,1,'#45583a')})}
    else if((here===5||here===6)&&r0<0.55){ // pebbles and a scuff on the packed earth
      put(2+Math.floor(ah(cx,cy,965)*4),5,(x,y,k)=>{const g=rg(x,y);if(g!==5&&g!==6)return;if(k===0&&ah(x,y,966)<0.5){R(x-1,y,3,1,'#4a4136');R(x-2,y+1,4,1,'#2a241c')}else{R(x,y,1,1,'#565046');R(x,y+1,1,1,'#211c16')}})}
    else if(here===7&&r0<0.5){ // ash flecks and a grey dead needle or two where the blight creeps in
      put(3+Math.floor(ah(cx,cy,967)*4),6,(x,y,k)=>{if(rg(x,y)!==7)return;R(x,y,k%2?2:1,1,k%2?'#4c4a44':'#5a5850')})}}
  // Twigs: few, each a 4-6 px stick with a fork, lit along its top, on the plain needles near the trees.
  for(let cy=0;cy*60<H;cy++)for(let cx=0;cx*60<W;cx++){if(ah(cx,cy,970)>0.45)continue;const x=cx*60+Math.floor(ah(cx,cy,971)*60),y=cy*60+Math.floor(ah(cx,cy,972)*60),g=rg(x,y);
    if(g!==1&&g!==4&&g!==2)continue;const n=4+Math.floor(ah(cx,cy,973)*3),fl=ah(cx,cy,974)<0.5?1:-1;let ok=1;for(let i=0;i<n;i++)if(!rg(x+i,y+Math.floor(i*fl/3)))ok=0;if(!ok)continue;
    for(let i=0;i<n;i++){const yy=y+Math.floor(i*fl/3);R(x+i,yy+1,1,1,'#1a1712');R(x+i,yy,1,1,i<2?'#5a4632':'#4a3a2a')}R(x+2,y-1+(fl>0?0:-1),1,1,'#4a3a2a')}
  A.n2reg=null} // done with it: free the memory
// The old even sprinkle of needle and moss specks is skipped where this pass is on (it has its own clusters).
/* ---------- ROAD1 road love pass, take 2 (Art 2 DRAFT, Dec 18; only with ?ground2&road2, only the crossroads for now) ----------
   Owner, Dec 19 00:20 (take 4): take 3 looked too light and thin; darker dirt with lighter patches matches better.
   Owner, Dec 18 22:23 (take 3): less checkery; his reference is warm dirt with a fine grain of tiny pits and pebbles all over.
   Owner, take 1 (groove down the middle, broken cobbles): "I don't like the idea ... just make them look like a normal dirt
   road with some wear and tear ... we're thinking too hard about it"; rocks and cobbles didn't read: gone. And the road and
   the dirt path up to Gnawbone don't need to be that different: the path is the same dirt, so it tapers off the road.
   Technique (pixel tile guides; our palette): 1) the dirt isn't one flat brown: soft dusty and damp swathes and darker grit
   in clumps, with plain dirt between; 2) the edge is ragged: grass creeps in at some spots, never a hard square line; 3) a
   few scuffs and the odd dark wet hollow for wear and tear. Nothing drawn on top that has to "read" as an object.
   Stable: the painter's own hash and noise only (never rng()/rnd()). */
const ROAD2=GROUND2&&!(typeof location!=='undefined'&&/[?&]road2=0\b/.test(location.search)); // live since ROAD1 take 4 (owner, Dec 19 00:32: "this path looks much better"); ?road2=0 = the old road
const g2RoadOn=A=>ROAD2&&(G2_AREAS.has(A.id)||cobOn(A)||n2On(A)); // GRD2: Wolfwood's road gets the same dirt in the needles draft
/* ---------- COB1 Town 1 cobblestone love pass (Art 2 DRAFT, Dec 19; only with ?cob2, only Town 1's square for now) ----------
   Owner, Dec 19 00:33: "the same things for the cobblestone too" (after the ground and road passes). Today the square is
   big flat 16 px slabs on a grid with cracks: it reads as a tiled floor. Technique (pixel cobble tile guides; our palette):
   1) small, roughly rounded stones (4-7 px wide, 3 rows tall in our 3/4 view) in loose rows, never a grid; each row's joints
   land in new places; 2) every stone lit from the top-left: a lighter top row, its base colour, and the dark joint under it;
   3) stones vary a little (greys, a few warm, a few bluish) and wear lighter and smoother where people walk the most;
   4) at the square's edge the stones thin out: a few missing, dirt and moss in the joints, so it sits in the grass instead
   of ending on a hard line. Dark overall, like the owner's darker road. Stable: the painter's own hash and noise only. */
const COB2=!(typeof location!=='undefined'&&/[?&]cob2=0\b/.test(location.search)); // live in Town 1 since COB1 round 4 (owner, Dec 19 01:10: "this looks fantastic"); ?cob2=0 = the old slabs
const COB_AREAS=new Set(['town1']);
const cobOn=A=>COB2&&COB_AREAS.has(A.id);
// COB1 round 2 (owner: "more cobblestone up to the bank, make the entrance to the bank a little more prominent"): a stone
// forecourt the bank's width in front of his door, joined to the square. Draft only (?cob2); the map file is untouched.
const COB_TILES={}; // [x, y, tile, run] per area, for drafts; the bank forecourt moved into js/data/maps/town1.js (live)
function cobRows(id,rows){if(!COB2||!COB_TILES[id])return rows;const out=rows.slice();
  COB_TILES[id].forEach(([x,y,t,n])=>{let r=out[y];for(let k=0;k<n;k++)r=r.slice(0,x+k)+t+r.slice(x+k+1);out[y]=r});return out}
function g2Cob(A,types,at,d32,W,H){
  if(!cobOn(A))return;const fi=types.indexOf('flagstone');if(fi<0)return;
  const pack=h=>(255<<24)|(parseInt(h.slice(5,7),16)<<16)|(parseInt(h.slice(3,5),16)<<8)|parseInt(h.slice(1,3),16);
  // stone tones: [top, body] per family; joints and dirt separately
  const TONE=[['#5c585f','#514d55'],['#5a565c','#4f4b52'],['#5e5a60','#534f57'],['#5c5753','#514c49'],['#585a60','#4d4f55']].map(t=>t.map(pack));
  const WORN=[pack('#69656a'),pack('#5c585e')],DARKT=[pack('#4e4a50'),pack('#433f46')],LIGHTT=[pack('#68646a'),pack('#5d5960')],JOINT=pack('#3a373d'),JOINT2=pack('#403d43'),DIRT=[pack('#5f4d3d'),pack('#5c4b3b'),pack('#614f3e'),pack('#43352a')],MOSS=[pack('#2f3a26'),pack('#36432b')];
  const N=W*H,notF=new Uint8Array(N);for(let i=0;i<N;i++)if(at[i]!==fi)notF[i]=1;
  const dE=g2Dist(notF,W,H,20);
  const big=noiseGrid(W+64,H+64,40,861),mid=noiseGrid(W+64,H+64,12,862);
  // Round 2 (owner, Dec 19 00:49: "too hectic ... way too much going on ... make the stones bigger"; needn't be cobbles):
  // big worn paving stones, calm. Rows of 8 px (7 of stone, 1 joint), each stone 10-15 px wide; joints only a little darker
  // than the stone; one soft highlight row on top; tones close together; wear in big soft patches; no specks.
  const RH=8;
  const rowCuts=[];for(let r=0;r*RH<H+RH;r++){const cuts=[];let x=-Math.floor(ah(r,7,863)*12);while(x<W+16){cuts.push(x);x+=10+Math.floor(ah(r,x,864)*6)}rowCuts.push(cuts)}
  for(let y=0;y<H;y++){const r=Math.floor(y/RH),ry=y-r*RH,cuts=rowCuts[r];let ci=0;
    for(let x=0;x<W;x++){const i=y*W+x;if(notF[i])continue;
      while(ci+1<cuts.length&&cuts[ci+1]<=x)ci++;const x0=cuts[ci],x1=(cuts[ci+1]||W+16)-1,id=r*1000+ci,sx=x-x0,w=x1-x0;
      const edge=dE[i],thin=edge<4?(4-edge)/4:0;
      const h1=ah(id,3,865),h2=ah(id,5,866);
      if(h1<thin*thin*0.25){d32[i]=(thin>0.5&&mid(x,y)>0.5?MOSS:DIRT)[0];continue} // only at the very edge: a stone gone
      const corner=(sx===0||sx===w-1)&&(ry===0||ry===RH-2);
      if(ry===RH-1||sx===w||corner){d32[i]=(thin>0.4&&mid(x+9,y)>0.6)||(mid(x+31,y*1.3)>0.74&&big(x+5,y)<0.45)?MOSS[(x+y)&1]:JOINT2;continue} // moss in the joints: at the edge, and in a few damp patches
      // Round 3 flair (owner, Dec 19 00:57: "more dynamic ... some broken ... nothing too crazy"): one stone in ~6 has a story.
      const h3=ah(id,9,867),cx=Math.round(w*(0.3+ah(id,11,868)*0.4));
      if(h3<0.05&&ry>=1&&ry<=RH-3&&(sx===cx+((ry*2)>>2)-1||sx===cx+((ry*2)>>2))&&sx<w-1){d32[i]=JOINT2;continue} // cracked across
      if(h3>=0.05&&h3<0.08&&sx===Math.floor(w/2)){d32[i]=JOINT2;continue}                                         // split in two
      if(h3>=0.08&&h3<0.12&&sx>=w-3&&ry>=RH-4){d32[i]=sx===w-3||ry===RH-4?JOINT2:DIRT[0];continue}               // a chipped corner
      // Broken patch (owner, Dec 19 01:10: whole missing stones "don't read very well"; "patches here and there", not full
      // stones, in the same dirt as the paths): a blob in part of the stone, its rim a joint line, the odd pit in the dirt.
      if(h3>=0.12&&h3<0.16&&thin<0.3){const bx=x0+Math.round(w*(0.25+ah(id,13,869)*0.5)),by=r*RH+3,dd=Math.hypot((x-bx)/1.5,y-by)+(ah(x,y,870)-0.5)*1.2,rr=2+ah(id,17,871)*1.5;
        if(dd<rr){d32[i]=dd>rr-1?JOINT2:(ah(x,y,872)<0.12?DIRT[3]:DIRT[(x>>1^y)&1?0:1]);continue}}
      const t=h3>=0.16&&h3<0.185?DARKT:h3>=0.185&&h3<0.21?LIGHTT:TONE[Math.floor(h2*TONE.length)],wear=big(x,y*1.4)>0.6&&thin<0.2;
      const c=wear&&t!==DARKT?WORN:t;d32[i]=ry===0?c[0]:c[1];
      if(ry===RH-2&&sx>=1)d32[i]=JOINT2===0?0:(wear?WORN[1]:t[1])}}}
/* ---------- CRYPT3 the crypt's floor (Art 2, Dec 20; live, ?crypt3=0 = the old grid) ----------
   Owner: "the ground doesn't look as good as the cobblestone does, and just the fine details"; his pick of three: "I like the
   broken. I think broken looks the best" (grave slabs in the floor didn't read). Same calm recipe as the town's stone (g2Cob)
   in the crypt's blue-grey: big worn slabs in rows of uneven height, no grid; a lit top edge, a dark joint; tones close
   together; about one slab in six cracked or chipped, one in ten sunk a little; paler where the dead (and robbers) walk, door
   to door; dust drifted against the walls, a shadow under the north wall, soft damp patches; and in a few small
   spots, spread out, the floor has given way to bare earth. The King's rooms (flagstone) in a finer, better kept cut (owner: "use those floors in the Skeleton King's room"). */
const CRYPT3=!(typeof location!=='undefined'&&/[?&]crypt3=0\b/.test(location.search));
const crypt3On=A=>CRYPT3&&A.id==='crypt';
const CRYPT4=typeof location!=='undefined'&&/[?&]crypt4=1\b/.test(location.search); // Godot only: about half the holes are loose dirt instead (owner, Dec 26)
const CRYPT3_WALK=[[22,20,22,31],[10,27,33,27],[22,31,22,43],[6,38,37,38]].map(l=>l.map(v=>v*T)); // the aisles, tiles
function crypt3Px(A,types,at,d32,W,H){
  if(!crypt3On(A))return;const fi=types.indexOf('floor');if(fi<0)return;const ki=types.indexOf('flagstone');
  const pack=h=>(255<<24)|(parseInt(h.slice(5,7),16)<<16)|(parseInt(h.slice(3,5),16)<<8)|parseInt(h.slice(1,3),16);
  const TONE=[['#3e3a48','#34313d'],['#3b3846','#322f3b'],['#413c49','#36323e'],['#3d3b4a','#33323f'],['#403a43','#353038']].map(t=>t.map(pack));
  const WORN=['#4b4753','#403c48'].map(pack),DARKT=['#33303c','#2a2832'].map(pack),JOINT=pack('#1f1d27'),JOINT2=pack('#25232d'),CRK=pack('#1d1b24');
  const DUST=['#4a444b','#443e46','#3f3a42'].map(pack),GRIT=pack('#5e5759'),EARTH=['#2c2625','#2f2927','#2a2423','#332c2a'].map(pack),MOSS=pack('#2c3529');
  const open=(tx,ty)=>{const t=AREA_TILES[(A.rows[ty]||'')[tx]];return !!t&&(t.walk||t.name==='bones'||t.name==='coffin')};
  const wall=new Uint8Array(W*H);for(let y=0;y<H;y++)for(let x=0;x<W;x++)if(!open(x>>4,y>>4))wall[y*W+x]=1;
  const dE=g2Dist(wall,W,H,24),big=noiseGrid(W+64,H+64,44,901),mid=noiseGrid(W+64,H+64,13,902),sml=noiseGrid(W+64,H+64,5,903);
  const walk=(x,y)=>{let b=99;for(const [x0,y0,x1,y1] of CRYPT3_WALK){const u=Math.max(0,Math.min(1,((x-x0)*(x1-x0)+(y-y0)*(y1-y0))/((x1-x0)**2+(y1-y0)**2)));b=Math.min(b,Math.hypot(x-x0-u*(x1-x0),y-y0-u*(y1-y0)))}return b};
  const shade=(c,k)=>{const f=v=>Math.max(0,Math.min(255,Math.round(v*k)));return (c&0xff000000)|(f((c>>16)&255)<<16)|(f((c>>8)&255)<<8)|f(c&255)};
  const rowsY=[];for(let y=0,r=0;y<H;r++){const h=10+Math.floor(ah(r,3,904)*5);const cuts=[];let x=-Math.floor(ah(r,7,905)*20);while(x<W+40){cuts.push(x);x+=15+Math.floor(ah(r,x,906)*15)}rowsY.push([y,h,cuts]);y+=h}
  // Where the floor has given way: small spots, spread out, one or two a room (owner, Dec 20 20:08: "less for sure. Like a third
  // of what we have now ... spread it out. You can make it at the entrance too"): tile x, tile y, size.
  // Owner, Dec 26 10:49: "Some crypt ground holes should just be dirt as a mixture": these spots (numbers in PITS) are loose earth
  // lying ON the floor: no dark rim, a crumbling edge, the joints fill first, stones show through where it's thin.
  const DIRT=[1,3,4,6,8,10,12,14,16,18],SOIL=['#4b3f35','#43382f','#3b312a','#54473a'].map(pack);
  const dirt=(x,y,e,c,joint)=>{if(!CRYPT4)return c;let v=0;for(const n of DIRT){const [a,b,r]=SPOTS[n],pr=r*1.75,dx=x-a*T,dy=(y-b*T)*1.45;if(Math.abs(dx)<pr*2&&Math.abs(dy)<pr*2)v=Math.max(v,1.25-0.75*Math.hypot(dx,dy)/pr)}
    if(v<=0)return c;v+=(mid(x+90,y+30)-0.5)*0.8+(sml(x+11,y+5)-0.5)*0.3;const thin=v-0.5;if(thin<(joint?-0.2:0))return c;
    if(!joint&&thin<0.16&&ah(x>>1,y,922)>0.25+thin*4.5)return thin>0.05?shade(c,0.93):c; // the edge: crumbs, then bare stone
    const q=mid(x+3,y*1.6+60)*0.65+sml(x+40,y)*0.35,p=ah(x,y,923);
    if(p<0.012)return pack('#6a5c4d');if(ah(x,y-1,923)<0.012)return pack('#2c2520'); // a pebble and its shadow
    return SOIL[q>0.62?3:q>0.46?0:q>0.34?1:2]};
  const SPOTS=[[26.2,37.6,13],[17.6,40.4,11],[12.6,38.6,8],[34.4,38.9,9],[13.6,28.8,15],[24.6,29.4,12],[31.2,24.9,13],[28.6,31.0,9],[20.0,23.0,8],
    [4.0,26.2,11],[8.2,30.2,12],[5.2,34.0,8],[36.9,30.0,13],[40.4,25.6,10],[38.4,34.0,8],[35.2,3.6,9],
    [29.4,10.9,11],[14.2,6.6,7],[24.9,18.9,8]],PITS=SPOTS.map(([a,b,r])=>[a*T,b*T,r*1.45]).filter((p,i)=>!CRYPT4||!DIRT.includes(i)); // the last three are the King's rooms
  const pit=(x,y,e)=>{let v=0;for(const [px,py,pr] of PITS){const dx=x-px,dy=(y-py)*1.45;if(dx>pr*2||dx<-pr*2||dy>pr*2||dy<-pr*2)continue;v=Math.max(v,1.25-0.75*Math.hypot(dx,dy)/pr)}
    return v<=0?0:v+(mid(x+50,y)-0.5)*0.7+(sml(x,y)-0.5)*0.35-(e<4?0.25:0)};
  let ri=0;
  for(let y=0;y<H;y++){while(rowsY[ri+1]&&rowsY[ri+1][0]<=y)ri++;const [y0,RH,cuts]=rowsY[ri],ry=y-y0;let ci=0;
    for(let x=0;x<W;x++){const i=y*W+x;while(cuts[ci+1]<=x)ci++;if(at[i]===ki){let c=crypt3King(x,y,dE[i],mid,big,sml,pack,shade,wall,W);const v=pit(x,y,dE[i]); // a dirt spot or two here too (owner 20:10: "a dirt patch in there somewhere ... don't make it perfect")
        if(v>0.5)c=pit(x,y-2,dE[i])<=0.5?CRK:EARTH[Math.floor(ah(x>>1,y>>1,914)*4)];else{if(v>0.45)c=shade(c,1.08);c=dirt(x,y,dE[i],c,false)}d32[i]=c;continue}if(at[i]!==fi)continue;
      const x0=cuts[ci],w=cuts[ci+1]-x0-1,sx=x-x0,id=ri*1000+ci,e=dE[i],h1=ah(id,3,907),h2=ah(id,5,908),h3=ah(id,9,909);let c;
      const wd=walk(x0+w/2,y0+RH/2),worn=wd<20+h2*12,drop=h1>0.9; // drop = a slab sunk a little
      const corner=(sx===0||sx===w-1)&&(ry===0||ry===RH-2),t=h3>0.9?DARKT:TONE[Math.floor(h2*5)],body=worn&&mid(x,y)>0.3?WORN:t;
      if(ry===RH-1||sx===w)c=mid(x+31,y)>0.66?JOINT2:JOINT;
      else if(corner)c=JOINT2;
      else{c=ry===0?body[0]:sx===0&&ry<RH-3?shade(body[1],1.07):ry===RH-2||sx===w-1?shade(body[1],0.88):body[1];
        // the stone's own wear: soft shallow hollows, never specks
        if(ry>1&&ry<RH-3&&sml(x,y*1.5)>0.72)c=shade(c,0.93);
        // one slab in five has a story
        const cx=w*(0.3+ah(id,11,910)*0.4);
        if(h3<0.07){const z=Math.round(cx+(ry-RH/2)*0.7+(ah(id,ry>>1,911)-0.5)*3);if(sx===z)c=CRK;else if(sx===z+1)c=shade(body[0],1.05)}
        else if(h3<0.11){const z=Math.round(RH/2+(ah(id,sx>>2,912)-0.5)*3);if(ry===z)c=CRK;else if(ry===z+1)c=shade(body[0],1.03)}
        else if(h3<0.17&&w-sx+RH-ry<6+ah(id,x,913)*2)c=w-sx+RH-ry>5?CRK:DUST[2];
        if(drop){c=shade(c,0.72);if(ry<2)c=CRK;else if(ry===2)c=shade(c,0.85)}}
      // Hollows where the floor has given way: ragged pits of bare earth, a few slab pieces left lying in them
      {const th=0.5,v=pit(x,y,e),up3=v>th?pit(x,y-2,e):0;
        const left=ah(id,21,920)<0.3&&ry>1&&ry<RH-2&&sx>1&&sx<w*0.62;
        if(v>th){if(left)c=ry===2?shade(t[0],0.98):shade(t[1],0.86);
          else{c=EARTH[Math.floor(ah(x>>1,y>>1,914)*4)];if(up3<=th)c=CRK;else if(ah(x,y,921)<0.035)c=pack('#423a38')}} // the pit's north rim is in shadow
        else{if(v>th-0.05)c=shade(c,1.1);c=dirt(x,y,e,c,ry===RH-1||sx===w)}}
      // Dust and grit drifted along the walls, thicker in the corners; damp patches; the wall's own shadow on the north side.
      const dr=7*mid(x+7,y+3)+4*sml(x,y)-1.5;
      if(e<dr){c=DUST[e<dr-3?0:e<dr-1.5?1:2];if(ah(x,y,918)<0.02)c=GRIT}
      else if(big(x+20,y+9)+0.25*mid(x,y+40)>0.76){const wv=big(x+20,y+9)+0.25*mid(x,y+40);c=shade(c,wv>0.84?0.84:0.92);if(ry===RH-1&&ah(x>>2,y,919)<0.35)c=MOSS}
      let up=0;while(up<7&&y-up-1>=0&&!wall[(y-up-1)*W+x])up++;if(up<7)c=shade(c,up<3?0.62:up<5?0.78:0.9);
      d32[i]=c}}}
// The King's rooms: long squared slabs, evenly laid, cleaner and a shade colder, with a dark border course along the walls.
function crypt3King(x,y,e,mid,big,sml,pack,shade,wall,W){
  const BR=6;let c;
  if(e<BR){c=e<BR-1.5?pack('#33323e'):pack('#1f1e28');if(e<BR-1.5&&((x+y)>>4)%2===0&&((x%16)===0||(y%16)===0))c=pack('#26252f')}
  else{const RH=16,r=Math.floor(y/RH),ry=y-r*RH,off=(r%2)*15,cw=30,ci=Math.floor((x+off)/cw),sx=x+off-ci*cw,id=r*100+ci,h=ah(id,3,930),k=ah(id,5,931);
    const t=[['#4a4855','#403e4b'],['#474552','#3d3b48'],['#4c4a58','#42404e'],['#464553','#3c3b49']][Math.floor(h*4)].map(pack);
    if(ry===RH-1||sx===cw-1)c=pack('#25242e');
    else{c=ry===0?t[0]:sx===0?shade(t[1],1.06):ry===RH-2||sx===cw-2?shade(t[1],0.9):t[1];
      if(sml(x,y*1.5)>0.75)c=shade(c,0.95);if(k>0.93)c=shade(c,ry<2?0.7:0.86); // worn hollows; one slab in fourteen sunk a little
      if(k<0.11){const z=Math.round(9+(ry-8)*0.8+(ah(id,ry>>1,932)-0.5)*3);if(sx===z)c=pack('#211f2a');else if(sx===z+1)c=shade(t[0],1.05)}
      else if(k<0.19&&cw-sx+RH-ry<7+ah(id,x>>1,933)*3)c=cw-sx+RH-ry>6?pack('#211f2a'):pack('#3f3a42')}}
  if(e<8*mid(x+7,y+3)-3.4)c=pack('#3f3a42');
  let up=0;while(up<7&&y-up-1>=0&&!wall[(y-up-1)*W+x])up++;return up<7?shade(c,up<3?0.62:up<5?0.78:0.9):c}
// The wall over that floor: the same ten rows, but dressed blocks of uneven length instead of ruled bricks, each its own tone,
// a worn lip with nicks, damp at the foot.
function crypt3Wall(R,bx,by){
  const TOP=['#5a5262','#534c5b','#60586a'],B=['#443d4b','#3e3845','#494150','#3a3540'],J='#25212c';
  for(let x=bx;x<bx+16;x++){R(x,by+6,1,1,TOP[Math.floor(ah(x>>2,by,921)*3)]);
    for(let k=0;k<2;k++){const y=by+7+k*4;let a=0,n=0,b=0;const o=Math.floor(ah(k,by,922)*9);while(true){b=a+7+Math.floor(ah(n,by+k,923)*8);if(b>x+o)break;a=b;n++}
      const j=x+o===a,c=B[Math.floor(ah(n,by+k,924)*4)];R(x,y,1,3,j?J:c);if(!j)R(x,y,1,1,ah(n,by+k,925)<0.6?'#524a5a':c);R(x,y+3,1,1,J);
      if(!j&&ah(n,by+k,926)<0.14&&(x+o-a)===3)R(x,y+1,1,2,J)}
    if(ah(x>>2,by,927)<0.2)R(x,by+12,1,2,'#2f3a30');R(x,by+15,1,1,AP.out)}}
/* ---------- D1PASS Dungeon 1's look (Art 1, Dec 23; live on floor 1 since his OK: "it looks a lot better"; ?d1=0 = the old look) ----------
   Owner: "everything needs a pass here. It's built on the old system since we just updated the crypt". Our pick, his yes: the
   crypt's worn stone, darker, wetter and cut in neater blocks, since monks built it. Even courses of long squared slabs, cold
   blue-grey; one in eight cracked, chipped or sunk (a sunk one holds a thin puddle). The old pool is a hole where the floor
   went down: the slabs end in a broken rim, its far side shows a stone face, and the water steps darker toward the middle in
   four flat tones with the drowned slabs showing through near the edge. When the whole room floods, the risen water is shallow
   (slabs show everywhere) and the pool still reads as the deep part. Drained: a damp sunken basin, a silt line round it, a
   few puddles (PRIOR4: a little grimy, never mossy). The painter's own hash only (no rng). */
/* ---------- TUN1 the rat tunnel's floor (Art 1, live Dec 24) ----------
   Owner: "the lit floor is plain sand: dirt, roots, puddles, rough rock edges". A dug burrow: earth trodden smooth and paler
   along the ways feet and rats really take (TUN1_WALK, door to door, plus a thin run to every rat hole), crumbly clods and
   pebbles toward the walls, the walls' foot broken by slumped earth and stones, roots in from the walls (thick under the
   crossroads' trees, few deep down), cold damp earth round the pool, claw marks and crumbs by the den. A = quieter, B = richer.
   Two halves: tun1PxGen paints every floor pixel (in paintGroundGen), tun1Foot lays what leans on the walls (in
   paintEarthWallsGen, under the holes and mushrooms). Only looks: walking, wading and hitboxes read the tiles as before.
   Stable: the painter's own hash and noise only (ah/noiseGrid), never rng() or rnd(). */
const TUN1=(m=>m?(m[1]==='0'?'':m[1]):'B')(typeof location!=='undefined'&&/[?&]tun1=([AB0])\b/.exec(location.search)); // only seen with ?tun1=A|B: the game shows Art 2's take C (js/tunnel2.js)
const tun1On=A=>!!TUN1&&A.id==='rat_tunnel'&&!tun2On(A); // Art 2's take C draws its own
// where people and rats walk, in tiles (middle of a tile = .5): sinkhole, the west crawl, the warren, side burrow, round the pool, the squeeze, the den
const TUN1_WALK=[[[8,2],[8.2,5],[9,7.5],[13,8.2],[17,9.6],[21,9.4],[24.5,7.8],[29,6.4],[32,4.6]],[[8.6,7],[7.6,9.5],[7,12],[7,15],[8.2,17.6],[9.6,19.6],[12.5,20.4],[17,20.2],[19.6,18]],
  [[21,9.4],[21.4,12],[20,14.5],[19.8,18],[18.6,20.6],[20.4,24],[21.6,26.8],[25,28.4],[29,29.8],[33,30.6]],[[24,9.6],[26.6,11.6],[28.4,13.6],[28.5,17],[29.4,20],[30.2,22.5],[31.6,25.4],[32,28],[33.4,29]],[[9.4,20],[9.2,22.5],[10,25.4],[13,26.6],[18,26.4],[21.4,26.6]]];
const TUN1P={worn:['#4d4031','#483b2d','#54473a'],base:['#3a3027','#342b23','#3f352a'],loose:['#2e2620','#29221d','#332a22'],damp:['#2c2721','#28241f','#312b24'],wet:['#211e1b','#1d1b19','#25211d']};
function* tun1PxGen(A,types,at,d32,W,H){
  if(!tun1On(A))return;const B=TUN1==='B',pack=h=>(255<<24)|(parseInt(h.slice(5,7),16)<<16)|(parseInt(h.slice(3,5),16)<<8)|parseInt(h.slice(1,3),16);
  const PK={};for(const k in TUN1P)PK[k]=TUN1P[k].map(pack);const memo={},hx=h=>memo[h]||(memo[h]=pack(h));
  const shade=(c,k)=>(255<<24)|(Math.round(((c>>16)&255)*k)<<16)|(Math.round(((c>>8)&255)*k)<<8)|Math.round((c&255)*k);
  const name=(x,y)=>{const r=A.rows[y],t=r&&r[x];return t?AREA_TILES[t].name:''},groundOf=areaGroundOf(A);
  // the drawn wall and water shapes (the same two fields the wall and water painters use)
  const E=earthWallField(A,name),N=W*H,M=new Uint8Array(N),P=new Uint8Array(N),V=waterField(A,groundOf);
  for(let y=0;y<H;y++){for(let x=0;x<W;x++)M[y*W+x]=E.at(x,y);if(y%16===15)yield}
  for(let ty=0;ty<A.h;ty++)for(let tx=0;tx<A.w;tx++){let n=0;for(let j=-1;j<=1;j++)for(let i=-1;i<=1;i++)if(groundOf(tx+i,ty+j)==='water')n=1;
    if(n)for(let y=ty*T;y<ty*T+T;y++)for(let x=tx*T;x<tx*T+T;x++)if(V(x,y)>=0)P[y*W+x]=1}
  yield;
  const GH=Math.ceil(H*1.5)+64,big=noiseGrid(W+64,GH,46,1001),mid=noiseGrid(W+64,GH,17,1002),sml=noiseGrid(W+64,GH,7,1003),jit=noiseGrid(W+64,GH,3,1004);
  // the trodden ways, wandering a little; and a thin run from every rat hole to the nearest of them
  const K=new Uint8Array(N),RN=new Uint8Array(N),mark=(a,x,y)=>{x|=0;y|=0;if(x>=0&&y>=0&&x<W&&y<H)a[y*W+x]=1},pts=[];
  const line=(a,x0,y0,x1,y1,w,keep)=>{const n=Math.ceil(Math.hypot(x1-x0,y1-y0));for(let i=0;i<=n;i++){const x=x0+(x1-x0)*i/n,y=y0+(y1-y0)*i/n,q=x+(mid(x+20,y+20)-0.5)*w,r=y+(mid(x+44,y+9)-0.5)*w;mark(a,q,r);if(keep&&i%6===0)pts.push([q,r])}};
  TUN1_WALK.forEach(L=>{for(let i=1;i<L.length;i++)line(K,L[i-1][0]*T,L[i-1][1]*T,L[i][0]*T,L[i][1]*T,22,1)});
  if(B)for(let i=0;i<24;i++){const a=i*0.2618,b=a+0.2618;line(K,(35+Math.cos(a)*3.7)*T,(30.4+Math.sin(a)*2.7)*T,(35+Math.cos(b)*3.7)*T,(30.4+Math.sin(b)*2.7)*T,14)} // B: the rats' ring round Gnawbone's pile
  const runs=[];for(let ty=0;ty<A.h;ty++)for(let tx=0;tx<A.w;tx++)if(name(tx,ty)==='rat_hole'){const x=tx*T+8,y=ty*T+18;let b=null,bd=150;pts.forEach(p=>{const d=Math.hypot(p[0]-x,p[1]-y);if(d<bd&&p[1]>y){bd=d;b=p}});if(b){line(RN,x,y,b[0],b[1],18);runs.push([x,y,b[0],b[1]])}}
  const dW=g2Dist(M,W,H,34),dP=g2Dist(P,W,H,44);yield;const dK=g2Dist(K,W,H,26),dR=g2Dist(RN,W,H,8);yield;
  // 1) what kind of earth each pixel is: 1 worn, 2 plain, 3 loose, 4 damp, 5 wet
  const G=new Uint8Array(N);A.tunG=G;A.tunM=M;
  // (each pixel looks its noise up a little off its own place, so no patch edge runs straight)
  const wx=(x,y)=>x+6+(mid(y*1.3+5,x)-0.5)*11,wy=(x,y)=>(y+5+(mid(y+30,x+60)-0.5)*9)*1.5;
  for(let y=0;y<H;y++){for(let x0=0;x0<W;x0++){const i=y*W+x0;if(M[i])continue;const x=wx(x0,y),v=wy(x0,y),s=(sml(x,v)-0.5)*0.55+(jit(x,v)-0.5)*0.22;
    const wet=1-dP[i]/(3+mid(x+9,v)*5)+s*0.6,damp=1-dP[i]/(10+big(x,v)*30)+s*0.8,loose=1-dW[i]/(4+mid(x+31,v+7)*15)+s,worn=1-dK[i]/(7+mid(x+3,v+40)*12)+s*0.9,run=1-dR[i]/(2+sml(x+8,v)*2.5);
    G[i]=wet>0.12?5:(worn>0.1&&dW[i]>3||run>0.2)?(damp>0.45?2:1):damp>0.16||big(x+30,v+50)+mid(x+70,v)*0.5+s*0.9>1.36?4:loose>0.08?3:2}
    if(y%32===31)yield}
  // 2) colour: flat tones in soft patches, and a trodden way sits a hair lower than the earth beside it
  const KEY=['','worn','base','loose','damp','wet'],g=(x,y)=>x<0||y<0||x>=W||y>=H||M[y*W+x]?0:G[y*W+x];
  for(let y=0;y<H;y++){for(let x0=0;x0<W;x0++){const i=y*W+x0,k=G[i];if(!k)continue;const x=wx(x0,y),v=wy(x0,y),L=PK[KEY[k]],n=mid(x+12,v+3)*0.6+sml(x+5,v+9)*0.4+(jit(x,v)-0.5)*0.06;
    let c=n>0.6?L[2]:n<0.41?L[1]:L[0];const u=g(x0,y-1);
    if(k===1&&u&&u!==1&&sml(x+20,v)>0.42)c=PK.loose[0];              // the far bank of the way: a broken dark step
    else if(k!==1&&u===1&&sml(x+3,v+21)>0.5)c=hx('#5a4b3a');         // the near bank: its lip catches the light
    d32[i]=c}if(y%32===31)yield}
  const free=(x,y)=>x>1&&y>1&&x<W-1&&y<H-1&&!M[y*W+x]&&!P[y*W+x],px=(x,y,c)=>{if(free(x,y))d32[y*W+x]=typeof c==='string'?hx(c):c};
  // the props' own tiles, so nothing is drawn half under one
  const busy=new Set();A.objs.forEach(o=>{for(let j=-1;j<=(o.h||1);j++)for(let i=-1;i<=(o.w||1);i++)if(o.kind!=='light_shaft'&&o.kind!=='gnawed_bones')busy.add((o.x+i)+','+(o.y+j))});for(let y=0;y<A.h;y++)for(let x=0;x<A.w;x++){const n=name(x,y);if(n==='dirt_pile'||n==='bones')for(let j=-1;j<=1;j++)for(let i=-1;i<=1;i++)busy.add((x+i)+','+(y+j))}
  const clear=(x,y,w,h)=>{for(let j=-h;j<=h;j+=4)for(let i=-w;i<=w;i+=4){const a=x+i,b=y+j;if(!free(a,b)||busy.has((a>>4)+','+(b>>4))||dW[b*W+a]<3)return false}return true};
  // 3) clods and pebbles: single lumps, thick by the walls, hardly any where it's trodden. Lit from the top left, dark underneath
  for(let cy=0;cy*7<H;cy++){for(let cx=0;cx*8<W;cx++){const x=cx*8+Math.floor(ah(cx,cy,1010)*7),y=cy*7+Math.floor(ah(cx,cy,1011)*6),k=g(x,y);if(!k)continue;
    const cl=mid(x+60,y*1.5+20),r=ah(cx,cy,1012),p=(k===3?0.62:k===2?0.13:k===4?0.16:k===5?0.05:0.05)*(0.35+cl*1.3);if(r>p)continue;
    const L=PK[KEY[k===1?2:k]],stone=ah(cx,cy,1013)<0.2,w=2+Math.floor(ah(cx,cy,1014)*(k===3?4:2)),h=w>3?3:2,top=stone?hx('#686056'):shade(L[2],1.3),body=stone?hx('#494440'):shade(L[2],1.08),dk=shade(L[1],0.62);
    for(let j=0;j<h;j++)for(let i=0;i<w;i++){if(w>2&&(j===0&&i===w-1||j===h-1&&i===0&&w>3))continue;px(x+i,y+j,j===0&&i<w-1?top:i===w-1||j===h-1?shade(body,0.85):body)}
    for(let i=w>3?1:0;i<w;i++)px(x+i,y+h,dk);px(x+w,y+h-1,dk)}if(cy%8===7)yield}
  // 4) dried cracks in the trodden earth: short, forked, never crossing a whole way
  for(let cy=0;cy*40<H;cy++)for(let cx=0;cx*40<W;cx++){if(ah(cx,cy,1020)>0.5)continue;let x=cx*40+ah(cx,cy,1021)*40,y=cy*40+ah(cx,cy,1022)*40,a=ah(cx,cy,1023)*6.28;const n=9+Math.floor(ah(cx,cy,1024)*8);
    for(let i=0;i<n;i++){if(g(x|0,y|0)!==1)break;px(x|0,y|0,'#33291f');if(g(x|0,(y|0)+1)===1&&i%3)px(x|0,(y|0)+1,'#584a3a');a+=(ah(cx*9+i,cy,1025)-0.5)*1.3;x+=Math.cos(a);y+=Math.sin(a)*0.7}}
  // 5) puddles: a drip hollow under the sinkhole, the rest in the damp round the pool. Dark rim, still water, one glint
  const pud=(x0,y0,rx,ry,s)=>{if(!clear(x0,y0,rx,ry))return;const f=(x,y)=>{const u=(x-x0)/rx,w=(y-y0)/ry,b=Math.atan2(w,u);return u*u+w*w-1-Math.sin(b*2+s)*0.3-Math.sin(b*3+s*2.3)*0.24-(sml(x+40,y*2)-0.5)*0.5};
    for(let y=y0-ry-5;y<=y0+ry+5;y++)for(let x=x0-rx-6;x<=x0+rx+6;x++){const d=f(x,y);if(d>0.75)continue;
      px(x,y,d>0.34?PK.damp[(x+y>>2)&1]:d>0?(f(x,y+1)<=0||f(x,y+2)<=0?'#17130f':'#1e1a16'):f(x,y-1)>0||f(x,y-2)>0?'#10181d':d>-0.45?'#2a3a3d':'#213034')}
    for(let x=x0-rx;x<=x0+rx;x++)for(let y=y0;y<=y0+ry+2;y++)if(f(x,y)>0&&f(x,y-1)<=0&&x<x0+rx*0.5)px(x,y,'#4c4235'); // the near lip, wet and lit
    const q=x0-(rx>>1);for(let i=0;i<Math.max(2,rx>>1);i++)px(q+i,y0-(ry>>2),'#445a5c');px(q+1,y0-(ry>>2),'#7f9694')};
  (B?[[131,132,9,5,1],[300,366,11,5,2],[338,318,8,4,4],[176,436,9,4,0.5],[262,430,7,3,3],[116,297,7,4,5],[352,434,10,5,1.7],[430,470,8,4,2.6],[520,528,10,4,0.2],[126,262,6,3,3.3]]:[[131,132,8,4,1],[300,366,10,5,2],[176,436,8,4,0.5],[430,470,7,3,2.6]]).forEach(p=>pud(...p));
  // 6) rats: paw prints on the runs, scrapes and claw marks, crumbs; thickest at the den
  const den=(x,y)=>Math.max(0,1-Math.hypot(x-34*T,(y-29*T)*1.2)/170);
  if(B)runs.forEach(([x0,y0,x1,y1],q)=>{const L=Math.hypot(x1-x0,y1-y0),ux=(x1-x0)/L,uy=(y1-y0)/L;for(let i=1;i*5<L-4;i++){if(ah(q,i,1030)<0.2)continue;const s=i%2?2:-2,x=Math.round(x0+ux*i*5-uy*s),y=Math.round(y0+uy*i*5+ux*s);if(!g(x,y)||g(x,y)===5)continue;px(x,y,'#241d17');px(x+1,y,'#241d17');px(x,y-1,'#2e261e');px(x,y+1,'#64543f')}});
  for(let cy=0;cy*30<H;cy++)for(let cx=0;cx*30<W;cx++){const x=cx*30+Math.floor(ah(cx,cy,1040)*28),y=cy*30+Math.floor(ah(cx,cy,1041)*28),d=den(x,y),r=ah(cx,cy,1042);if(!clear(x,y,6,4)||g(x,y)===5)continue;
    if(r<(B?0.09:0.04)+d*(B?0.3:0.14)){const f=ah(cx,cy,1043)<0.5?1:-1,n=6+Math.floor(ah(cx,cy,1044)*4);for(let c=0;c<3;c++)for(let i=c===1?-1:0;i<n;i++){const a=x+c*3+Math.round(i*0.55)*f,b=y+i-(n>>1);px(a,b,'#15100d');if(i>0)px(a+1,b,B?'#66553f':'#554737')}} // three claws, raked
    else if(r>0.93-(B?0.06:0)-d*0.12){for(let j=-3;j<=3;j++)for(let i=-6;i<=6;i++){const e=i*i/36+j*j/9;if(e>1)continue;px(x+i,y+j,j<-1||e>0.75&&j<1?'#1e1914':j>1?'#4a3d2f':'#2a231c')}for(let i=0;i<7;i++){const a=x+7+Math.floor(ah(cx,i,1045)*7),b=y-2+Math.floor(ah(cy,i,1046)*6);px(a,b,'#54463a');px(a,b+1,'#241d17')}} // a shallow scrape, its earth thrown to one side
    else if(r>0.5&&r<0.5+(B?0.1:0.04)+d*0.22){for(let i=0;i<4+d*4;i++){const a=x+Math.floor(ah(cx*3+i,cy,1047)*11)-5,b=y+Math.floor(ah(cx,cy*3+i,1048)*7)-3;if(d>0.35&&i%3===0){px(a,b,'#9a8f7a');px(a+1,b,'#776c5a');px(a,b+1,'#1d1713')}else{px(a,b,'#17120f');px(a+1,b,'#17120f');px(a,b-1,'#3a2f25')}}}} // crumbs, and gnawed splinters by the den
  // 7) moss where the daylight lands under the sinkhole: the one green thing down here
  if(B)A.objs.forEach(o=>{if(o.kind!=='light_shaft')return;const X=o.x*T+8,Y=o.y*T+9;for(let j=-7;j<=7;j++)for(let i=-12;i<=12;i++){const q=(a,b)=>a*a/144+b*b/49+(sml((X+a)*1.7+9,(Y+b)*2.6)-0.5)*2.6<0.55;if(!q(i,j)||g(X+i,Y+j)<1)continue;const h=ah((X+i)>>1,Y+j,1049);px(X+i,Y+j,!q(i,j-1)?(h<0.5?'#4f5733':'#424a2d'):!q(i,j+1)?'#23271b':h<0.25?'#3e462b':'#343c26')}});
  // 8) the wall above throws its shadow on the floor, in two broken steps
  for(let x=0;x<W;x++){let u=99;for(let y=0;y<H;y++){const i=y*W+x;if(M[i]){u=0;continue}u++;if(u<9&&!P[i]){const e=2+sml(x,y*1.5)*3;d32[i]=u<=e?shade(d32[i],0.58):u<=e+3?shade(d32[i],0.8):d32[i]}}}
}
// What leans on the walls: earth slumped over the foot of the face, fallen stones, roots down the face and out over the floor.
function tun1Foot(A,R,wall,W,H,name){
  const B=TUN1==='B',G=A.tunG,fl=(x,y)=>x>0&&y>0&&x<W&&y<H&&!wall(x,y)?G[y*W+x]:0,wet=(x,y)=>A.wetV(x,y)>-0.03;
  const near=(x,y)=>Math.max(0,1-Math.hypot(x-8*T,y-5*T)/(17*T)),holes=A.holes.map(o=>[o.tx*T+8,o.ty*T+12]),byHole=(x,y,d)=>holes.some(h=>Math.abs(h[0]-x)<d&&Math.abs(h[1]-y)<d+4);
  const foot=(x,y0,y1)=>{for(let y=y0;y<y1&&y<H-2;y++)if(wall(x,y)&&!wall(x,y+1))return y;return -1};
  const stone=(x,y,w,h,s)=>{const c=s<0.5?['#6c645a','#4c4741','#332f2c']:['#5e5648','#443d34','#2d2823'];R(x+1,y+h,w-1,1,'#15110e');
    for(let j=0;j<h;j++)for(let i=0;i<w;i++){const u=(i+0.5-w/2)/(w/2),v=(j+0.5-h/2)/(h/2);if(u*u*u*u+v*v*v*v*0.9+Math.abs(u*v)*0.5>(h>3?1.02:1.2))continue; // squarish but worn round
      const q=j+(ah(x+i>>1,y,1078)<0.35?1:0);R(x+i,y+j,1,1,q<h*0.42&&i<w-1?c[0]:q<h*0.8&&i<w-1?c[1]:c[2])}};
  // roots: a wandering line that thins and forks; a dark line under it, light along the top of the thick part
  const root=(x,y,a,len,w0,s)=>{let out=0;const C=new Map(),go=(x,y,a,len,w0,s,d)=>{const a0=a;for(let i=0;i<len;i++){const w=Math.max(1,Math.round(w0*(1-i/len*0.85)));if(wall(x|0,y|0)){if(i>11)return}else out++;if(wet(x|0,y|0))return;
        for(let k=0;k<w;k++){const q=Math.abs(Math.cos(a))>0.6?[x|0,(y|0)+k]:[(x|0)+k,y|0];C.set(q[0]+','+q[1],w)}
        a+=(ah(s,i>>2,1061)-0.5)*0.42+(a0-a)*0.06;if(i%11===10)a+=(ah(s,i,1062)-0.5)*1.1;x+=Math.cos(a);y+=Math.sin(a)*0.8;
        if(d<2&&i>5&&ah(s,i,1063)<0.06)go(x,y,a+(ah(s,i,1064)<0.5?-0.7:0.7),(len-i)*0.7,w*0.8,s*7+i,d+1)}};
    go(x,y,a,len,w0,s,0);if(out<14)return;const P=[...C].map(([k,w])=>{const q=k.split(',');return [+q[0],+q[1],w]}),has=(x,y)=>C.has(x+','+y);
    P.forEach(([x,y])=>{if(!has(x,y+1))R(x,y+1,1,1,'#17120f')});P.forEach(([x,y,w])=>R(x,y,1,1,w>1&&!has(x,y-1)?'#80694d':w>1&&!has(x,y+1)?'#453524':w>1?'#5f4b35':'#594631'))};
  // the sinkhole room and the ways out of it: the crossroads' trees stand right above, so the big roots are placed by hand
  (B?[[148,44,1.0,46,4],[62,92,0.25,58,4],[226,112,2.75,58,4],[78,56,1.0,30,3],[84,172,0.5,34,3],[154,164,3.5,46,3],[277,135,1.3,36,3],[64,118,0.5,34,2]]:[[148,44,1.0,34,3],[62,92,0.25,40,3],[226,112,2.75,38,3]]).forEach(([x,y,a,l,w],i)=>root(x,y,a,l,w,5000+i*31));
  for(let ty=0;ty<A.h;ty++)for(let tx=0;tx<A.w;tx++){const n=name(tx,ty);if(n!=='earth_wall'&&n!=='rat_hole')continue;const open=(a,b)=>{const m=name(a,b);return m&&m!=='earth_wall'&&m!=='rat_hole'},bx=tx*T,by=ty*T;
    if(open(tx,ty+1)&&n!=='rat_hole'){ // a face
      if(ah(tx,ty,1050)<0.42){const x0=bx+3+Math.floor(ah(tx,ty,1051)*10),f=foot(x0,by,by+22),rx=6+Math.floor(ah(tx,ty,1052)*6),up=3+Math.floor(ah(tx,ty,1053)*4);
        if(f>=0&&!byHole(x0,f,rx+7)){for(let i=-rx;i<=rx;i++){const e=1-i*i/(rx*rx),h=Math.round(up*e+(ah(tx*5+i,ty,1054)-0.5)*1.4),l=Math.round(4*Math.sqrt(e)+(ah((tx*T+i)>>1,ty,1055)-0.5)*1.6);
            for(let y=-h;y<=l;y++){if(y>0&&!fl(x0+i,f+y))continue;const t=(y+h)/(h+l+1)+i/rx*0.22;R(x0+i,f+y,1,1,t<0.16?'#5c4a37':t<0.5?'#483a2b':t<0.8?'#3a2f24':'#2b231b')}if(e>0.1)R(x0+i,f+l+1,1,1,'#17130f')}
          for(let k=0;k<5;k++){const a=x0-rx+Math.floor(ah(tx,ty*3+k,1056)*rx*2),b=f-1+Math.floor(ah(tx*3+k,ty,1057)*6);R(a,b,2,1,'#665340');R(a,b+1,2,1,'#241d16')}
          if(ah(tx,ty,1058)<0.6)stone(x0-4+Math.floor(ah(tx,ty,1059)*6),f+1,5+Math.floor(ah(tx,ty,1060)*4),4,ah(tx,ty,1066))}}
      else if(ah(tx,ty,1067)<0.4){const x=bx+1+Math.floor(ah(tx,ty,1068)*8),f=foot(x+2,by,by+22);if(f>=0&&!byHole(x,f,13)){stone(x,f-1,6+Math.floor(ah(tx,ty,1069)*3),4,ah(tx,ty,1070));if(ah(tx,ty,1071)<0.6)stone(x+8,f+2,4,3,0.7)}}
      const c=near(bx,by);if((bx>290||by>190)&&ah(tx,ty,1072)<(B?0.1+c*0.3:0.03+c*0.12)){const x=bx+3+Math.floor(ah(tx,ty,1073)*10),f=foot(x,by,by+22);if(f>=0&&!byHole(x,f,12))root(x,f-8,1.57+(ah(tx,ty,1074)-0.5)*0.9,20+c*(B?32:22)*(0.5+ah(tx,ty,1075)),(c>0.4?3:2)*(B?1:0.8),tx*97+ty)}}
    else{ // the sides and the near edge: stones and lumps lean out of the rock, breaking its clean line; a root now and then
      [[1,0],[-1,0],[0,-1]].forEach(([dx,dy],q)=>{if(ty<3||!open(tx+dx,ty+dy)||ah(tx*3+q,ty,1080)>(ah(tx>>2,ty>>2,1079)<0.4?0.75:0.16))return;let x=bx+8,y=by+3+Math.floor(ah(tx,ty*3+q,1081)*10);if(dy){x=bx+3+Math.floor(ah(tx,ty*3+q,1081)*10);y=by+8}
        for(let k=0;k<20&&wall(x,y);k++){x+=dx;y+=dy}if(!fl(x,y))return;const c=near(bx,by);
        if(!dy&&(bx>290||by>190)&&ah(tx,ty*3+q,1082)<(B?0.1+c*0.2:c*0.08)){root(x-dx*3,y,dx>0?0.3:2.8,26+c*20,c>0.4?3:2,tx*89+ty+q);return}
        const w=4+Math.floor(ah(tx*3+q,ty,1083)**1.6*9),h=w>8?6:w>6?4:3;stone(dx>0?x-3:dx<0?x-w+3:x-(w>>1),dy?y-2:y-1,w,h,ah(tx,ty,1084));
        if(ah(tx*3+q,ty,1085)<0.55){const z=dx>0?x+w-3:dx<0?x-w-1:x+w;if(fl(z,y+2))stone(z,y+1,3,2,0.8)}})}}
}
// The way up to the daylight: earth trodden into broken steps (the old root ladder read as a grate), a root or two across them.
function tun1Ramp(A,R,tx,ty,bx,by){
  const lip=(X,k)=>17+k*8+Math.round(Math.sin(X*0.13+k*2.1)*1.6+Math.sin(X*0.31+k)*0.7)+((X-112)*[3,-2,2,-3][k&3]/32|0); // where step k's root lies at X
  for(let y=0;y<T;y++)for(let x=0;x<T;x++){const X=bx+x,Y=by+y,e=Math.min(X-7*T,9*T-1-X)+ah(X>>2,Y>>2,1090)*3;let d=9;for(let k=0;k<4;k++){const q=Y-lip(X,k);if(q>=0&&q<d)d=q}
    const th=ah(Math.floor((Y-14)/8),3,1093)<0.5?2:3,gone=e<3;
    R(X,Y,1,1,gone?'#2b231b':d===0?'#7a644a':d<th-1?'#5f4b35':d===th-1?'#3f3122':d===th?'#1f1813':d===th+1?'#352b21':Y<30?'#54473a':'#4b3f30')}
}
const D1LOOK=!(typeof location!=='undefined'&&/[?&]d1=0\b/.test(location.search));
const d1On=A=>D1LOOK&&IN_D1(A); // both floors (owner, Dec 23 22:26: "all of Dungeon 1 and like all the other dungeons moving forward ... our new starting point"): a new dungeon's id goes in IN_D1
// The stream (owner, Dec 23 22:08: "connect the leaking water stream on the stairs to the pool in the middle ... to make it make sense"):
// a shallow worn channel from the pool, through a gap in its rim, to the head of the stairs; it's always there. Once the flood has
// drained it's what still runs, out of the last deep puddle. d1Stream(y) = its middle and half width at that height.
// Its banks are the owner's own marks (pixel notes, Dec 24: "make it like that shape and flowing slow"): a wide mouth at the pool,
// drawing together to the stairs. [y, left bank, right bank] in the room's pixels, top step first.
const D1ST={x:368,top:48,rim:88,end:114};
const D1BANK=[[10,364,376],[16,366,376],[22,368,376],[27,362,376],[31,355,376],[40,355,379],[48,356,381],[54,356,383],[60,357,388],[66,358,393],[72,359,398],[78,356,402],[84,351,406],[90,347,409],[100,342,413],[116,338,416]];
function d1Stream(y){let i=0;while(i<D1BANK.length-2&&D1BANK[i+1][0]<=y)i++;const a=D1BANK[i],b=D1BANK[i+1],t=Math.max(0,Math.min(1,(y-a[0])/(b[0]-a[0]))),l=a[1]+(b[1]-a[1])*t,r=a[2]+(b[2]-a[2])*t;return [(l+r)/2,(r-l)/2]}
const D1STREAM=false; // off (owner, Dec 24 03:15: "do a puddle in the middle ... the water going down, it's just not working"); the flowing water (d1Flow) is kept for the river
const d1InStream=(x,y)=>{if(!D1STREAM||y<D1ST.top-8||y>D1ST.end)return false;const [c,h]=d1Stream(Math.max(D1ST.top,y));return Math.abs(x+0.5-c)<h};
function d1Px(A,types,at,d32,W,H){
  if(!d1On(A))return;const fi=types.indexOf('floor'),zi=types.indexOf('flood'),di=types.indexOf('drained'),vi=types.indexOf('steps'),gi=types.indexOf('flagstone'),prior=A.id==='dungeon1';
  const pack=h=>(255<<24)|(parseInt(h.slice(5,7),16)<<16)|(parseInt(h.slice(3,5),16)<<8)|parseInt(h.slice(1,3),16);
  const ch=(c,k)=>[c&255,(c>>8)&255,(c>>16)&255][k],mk=(r,g,b)=>(255<<24)|(b<<16)|(g<<8)|r;
  const shade=(c,k)=>mk(...[0,1,2].map(q=>Math.max(0,Math.min(255,Math.round(ch(c,q)*k)))));
  const mix=(a,b,k)=>mk(...[0,1,2].map(q=>Math.round(ch(a,q)*(1-k)+ch(b,q)*k)));
  const TONE=[['#434855','#373b47'],['#3f4451','#343843'],['#464a56','#393d49'],['#3e4550','#333943']].map(t=>t.map(pack));
  const JOINT=pack('#1b1d26'),CRK=pack('#191b23'),FACE=['#2b2f39','#242832','#2f343e'].map(pack);
  const SEA=['#2c4850','#21383f','#192c35','#13222b'].map(pack),RIP=pack('#42646b'),EDGE=pack('#557a7e'),SILT=pack('#45443f'),SILT2=pack('#37383a'),WARM=pack('#6b645f');
  const r0=A.rows0||A.rows,cell=(R,x,y)=>(R[y]||'')[x]||'X';
  // PUDDLE1: once the flood has drained, one puddle is left in the middle of the old pool, its edge breathing like the pool's did
  const PUD={x:368,y:150,rx:62,ry:26};const poolT=(x,y)=>{const c=cell(r0,x,y);return c==='z'||c==='P'&&(cell(r0,x-1,y)==='z'||cell(r0,x+1,y)==='z')?1:0};
  const drained=A.rows.some(r=>r.indexOf('Z')>=0),risen=A.rows.some((r,y)=>{for(let x=0;x<A.w;x++)if(r[x]==='z'&&r0[y][x]!=='z')return true;return false});
  const open=(tx,ty)=>{const t=AREA_TILES[cell(A.rows,tx,ty)];return !!t&&(t.walk||t.name==='bones'||t.name==='coffin'||t.name==='pillar'||t.name==='ember_pit'&&d1Built(A))};
  const N=W*H,wall=new Uint8Array(N),pool=new Uint8Array(N),dry=new Uint8Array(N),pud=prior&&drained?new Uint8Array(N):null;
  const big=noiseGrid(W+64,H+64,44,941),mid=noiseGrid(W+64,H+64,13,942),sml=noiseGrid(W+64,H+64,5,943);
  for(let y=0;y<H;y++)for(let x=0;x<W;x++){const i=y*W+x;if(!open(x>>4,y>>4))wall[i]=1;
    const u=x/T-0.47,v=y/T-0.47,a=Math.floor(u),b=Math.floor(v),fx=u-a,fy=v-b;
    const f=(poolT(a,b)*(1-fx)+poolT(a+1,b)*fx)*(1-fy)+(poolT(a,b+1)*(1-fx)+poolT(a+1,b+1)*fx)*fy;
    if(f>0.02&&f+(mid(x,y)-0.5)*0.3+(sml(x,y)-0.5)*0.2>0.5&&!wall[i]||prior&&y<D1ST.rim&&d1InStream(x,y))pool[i]=1;else dry[i]=1;
    if(pud&&!wall[i]&&Math.hypot((x-PUD.x)/PUD.rx,(y-PUD.y)/PUD.ry)+(mid(x,y)-0.5)*0.7+(sml(x,y)-0.5)*0.18<0.9)pud[i]=1}
  const dP=pud?g2Dist(pud.map(v=>1-v),W,H,20):null;
  const dS=g2Dist(dry,W,H,34),dO=g2Dist(pool,W,H,14),dE=g2Dist(wall,W,H,20);
  // Even courses, 14 px; slabs 22-33 px long, joints never lining up with the course above
  const RH=14,cuts=[];for(let r=0;r*RH<H+RH;r++){const c=[];let x=-Math.floor(ah(r,7,944)*24);while(x<W+40){c.push(x);x+=22+Math.floor(ah(r,x,945)*12)}cuts.push(c)}
  const slab=(x,y)=>{const r=Math.floor(y/RH),ry=y-r*RH,C=cuts[r];let k=0;while(C[k+1]<=x)k++;const sx=x-C[k],w=C[k+1]-C[k]-1,id=r*1000+k,h=ah(id,3,946),t=TONE[Math.floor(ah(id,5,947)*4)];
    if(ry===RH-1||sx===w)return [JOINT,1,0];
    if((sx===0||sx===w-1)&&(ry===0||ry===RH-2))return [shade(JOINT,1.35),1,0];
    let c=ry===0?t[0]:sx===0?shade(t[1],1.07):ry===RH-2||sx===w-1?shade(t[1],0.88):t[1];
    if(ry>1&&ry<RH-3&&sml(x,y*1.5)>0.74)c=shade(c,0.94);
    const cx=w*(0.3+ah(id,11,948)*0.4);let wet=0;
    if(h<0.06){const z=Math.round(cx+(ry-RH/2)*0.7+(ah(id,ry>>1,949)-0.5)*3);if(sx===z)c=CRK;else if(sx===z+1)c=shade(t[0],1.05)}
    else if(h<0.1&&w-sx+RH-ry<7+ah(id,x>>1,950)*3)c=w-sx+RH-ry>6?CRK:FACE[1];
    else if(h>0.945){c=shade(c,0.74);if(ry<2)c=CRK;else wet=1} // sunk: holds a thin puddle
    return [c,0,wet]};
  // the way people walk: door to the pool's edge, and round to the steps
  for(let y=0;y<H;y++)for(let x=0;x<W;x++){const i=y*W+x,a=at[i];if((a!==fi&&a!==zi&&a!==di&&a!==gi||a<0)&&!(a>=0&&a===vi&&cell(A.rows,x>>4,y>>4)!=='V'))continue; // (the steps' colour spilling onto the floor counts as floor)
    const inP=pool[i],lived=a===gi;let [c,joint,wet]=slab(x,y);if(lived){c=joint?c:mix(c,WARM,0.16)} // rooms the monks lived in: the same stone, drier and a touch warmer from feet and fires
    let up=0;while(up<8&&y-up-1>=0&&!wall[(y-up-1)*W+x])up++;
    if(!inP){
      if(risen&&a===zi){ // shallow flood over the slabs: they show through, wavering a little
        const q=slab(x+Math.round((sml(x>>1,y)-0.5)*2.5),y);c=mix(q[0],SEA[1],0.62);if(dE[i]<4+mid(x,y)*4)c=shade(c,0.86);
        if(!prior){const b=ah(Math.floor((x+y*5)/11),y,951),z=(x+y*5)%11;if(b<0.075&&z<3+b*50)c=mix(RIP,c,0.25)} // (the Prior's room has moving ripples: d1Lap)
        d32[i]=up<8?shade(c,up<3?0.62:up<5?0.78:0.9):c;continue}
      if(wet&&!lived&&mid(x,y+9)>0.32){c=mix(SEA[1],c,0.25);if(!w4Thin(A,x,y)&&ah(x>>2,y,952)<0.12)c=RIP}
      else if(big(x+20,y+9)+0.25*mid(x,y+40)>(lived?0.8:0.72))c=joint?c:shade(c,0.87);             // damp patches
      if(dE[i]<3.5*mid(x+7,y+3)+1.5*sml(x,y))c=mix(c,SILT2,0.6);                        // grime gathered along the walls
      const o=dO[i];if(o<4+mid(x+3,y)*5)c=mix(shade(c,0.8),SEA[1],0.16);                // wet where the water laps
      if(y>0&&pool[i-W])c=shade(TONE[2][0],1.12);                                         // the near rim, lit on its broken lip
      d32[i]=up<8?shade(c,up<3?0.62:up<5?0.78:0.9):c;continue}
    const run=prior&&drained&&d1InStream(x,y);
    if(run&&y<D1ST.rim){c=mix(shade(c,0.8),SEA[2],0.2);d32[i]=up<8?shade(c,up<3?0.7:0.9):c;continue} // the worn channel: wet stone (the water on it moves: d1Flow)
    // the pool: how far down from the far rim (its stone face shows), then the water by depth
    let k=0;const fh=drained?5:3;while(k<fh&&y-k-1>=0&&pool[(y-k-1)*W+x])k++;
    if(k<fh&&!run){c=k===0?CRK:FACE[Math.floor(ah(x>>3,y>>2,953)*3)];if(risen)c=mix(shade(c,0.8),SEA[2],0.65);else if(!drained&&k===fh-1&&ah(x>>2,y,954)<0.7)c=shade(EDGE,0.75);d32[i]=c;continue}
    if(pud&&pud[i]){const e=dP[i],q=slab(x+Math.round((sml(x>>1,y)-0.5)*2),y);c=mix(e<3?SEA[0]:e<9?SEA[1]:SEA[2],q[0],e<2?0.34:e<8?0.2:0.08);if(joint)c=shade(c,0.85);d32[i]=c;continue}
    const dep=dS[i]+(mid(x+13,y*1.3)-0.5)*11;
    if(drained){c=joint?SILT2:mix(shade(c,0.66),SEA[3],0.3);if(joint&&mid(x+30,y)>0.62)c=mix(SILT,SILT2,0.5);
      if(dS[i]<4+mid(x,y)*5)c=mix(c,SILT2,0.3);                                             // a soft band of silt the water left round the edge
      const p=mid(x+40,y*1.6);if(!pud&&dep>9&&p>0.68){c=p<0.7?mix(c,SEA[2],0.5):mix(SEA[1],c,0.2);if(p>0.72&&ah(Math.floor((x+y*3)/9),y,956)<0.12)c=RIP}
      d32[i]=c;continue}
    const L=dep<5?0:dep<12?1:dep<21?2:3;c=SEA[L];
    if(L<2){const q=slab(x+Math.round((sml(x>>1,y)-0.5)*3),y);c=q[1]?shade(c,0.78):mix(c,q[0],L?0.14:0.3)}
    d32[i]=c}
  if(!risen&&!drained&&!A.lap)A.lap=d1Lap(A,W,H,pool,wall,{mid,big,sml},pack);
  if(pud&&!A.lap3)A.lap3=d1Lap(A,W,H,pud,wall,{mid,big,sml},pack,true);}
/* The water moves (owner, Dec 23 22:01: the edge "going out and then in ... give a little bit of life to it"; wants the river to move too
   one day, so this is the recipe): a slow loop of pictures (they carry to Godot), 16 of them, 0.3 s each. The shoreline creeps up to
   2 px over the stone and slips back, each stretch in its own time (its phase drifts along the shore, so it never pumps as one ring),
   with a thin broken pale line on its moving edge. Ripples open, stretch and close where they are; they never slide.
   dry = the pool alone (shore + its ripples); wet = the whole room flooded (ripples everywhere, no shore). */
const LAP={n:16,step:0.3,reach:1.3};
function d1Lap(A,W,H,pool,wall,N,pack,small){ // small: just this water, not the whole locked room (PUDDLE1)
  const L=small?null:(A.locks||[]).find(l=>l.room);let X0,Y0,w,h;
  if(L){X0=L.room.x0*T;Y0=L.room.y0*T;w=(L.room.x1-L.room.x0+1)*T;h=(L.room.y1-L.room.y0+1)*T}
  else{let a=W,b=H,c=-1,d=-1;for(let y=0;y<H;y++)for(let x=0;x<W;x++)if(pool[y*W+x]){if(x<a)a=x;if(x>c)c=x;if(y<b)b=y;if(y>d)d=y}if(c<0)return {dry:[]};X0=a-4;Y0=b-4;w=c-a+9;h=d-b+9} // a pool in a plain room (the cistern)
  const wat=new Uint8Array(W*H),land=new Uint8Array(W*H);for(let y=0;y<H;y++)for(let x=0;x<W;x++){const i=y*W+x;if(pool[i]&&y>2&&pool[i-W]&&pool[i-2*W]&&pool[i-3*W])wat[i]=1;else land[i]=1} // not the stone face under the far rim
  const dI=g2Dist(land,W,H,8),dU=g2Dist(wat,W,H,8),rub=new Set();
  A.objs.forEach(o=>{if(o.kind==='light_shaft')D1RUBR.forEach((r,y)=>{for(let x=0;x<r.length;x++)if(r[x]!=='.')rub.add((o.y*T+7+y)*W+o.x*T+x)})});
  const FILM=pack('#2a454d'),LINE=pack('#6a9092'),LINE2=pack('#4a6f74'),RIP=pack('#45686f'),RIP2=pack('#2f4c55'),out={x:X0,y:Y0,dry:[],wet:[]};
  for(let f=0;f<LAP.n;f++){const mk=()=>{const c=document.createElement('canvas');c.width=w;c.height=h;return c},cd=mk(),cw=mk(),gd=cd.getContext('2d'),gw=cw.getContext('2d'),id=gd.createImageData(w,h),iw=gw.createImageData(w,h),pd=new Uint32Array(id.data.buffer),pw=new Uint32Array(iw.data.buffer);
    for(let y=0;y<h;y++)for(let x=0;x<w;x++){const gx=x+X0,gy=y+Y0,i=gy*W+gx,j=y*w+x;if(wall[i]||rub.has(i))continue;
      const row=(gx+gy*7)%13,k=Math.floor((gx+gy*7)/13),b=ah(k,gy,958);let c=0;                       // a ripple: one spot, opening and closing
      if(b<0.2&&N.mid(gx+60,gy*1.4)>0.44){const q=((f/LAP.n+ah(k,gy,959))%1)*2,a=q<1?Math.sin(q*Math.PI):0,len=(3+b*32)*a,m=5+b*10;if(len>=1.5&&Math.abs(row-m)<len/2)c=a>0.75?RIP:RIP2}
      if(c){pw[j]=c;if(wat[i])pd[j]=c}
      const s=wat[i]?-dI[i]+0.5:dU[i]-0.5;if(s<-2.6||s>2.6)continue;                                   // how far from the resting shoreline, + is land
      const ph=N.big(gx,gy)*9+N.mid(gx+11,gy)*2.2,e=0.35+LAP.reach*Math.sin(f/LAP.n*6.2832+ph)+(N.sml(gx,gy)-0.5)*0.9;
      if(Math.abs(s-e)<0.62){if(ah(gx>>1,gy>>1,957)<0.72)pd[j]=ah(gx>>2,gy>>1,960)<0.4?LINE:LINE2;else if(s>0)pd[j]=FILM}
      else if(s<e&&s>0)pd[j]=FILM}                                                                       // the thin film over the stone
    gd.putImageData(id,0,0);gw.putImageData(iw,0,0);out.dry.push(cd);out.wet.push(cw)}
  if(L&&D1STREAM)out.flow=d1Flow(N);return out}
/* The stream (his note, Dec 23 22:16: "more natural, more seamless, not as like hard cut on the lines"): see-through water laid over the
   stone, thinning out to nothing at an uneven edge instead of an outline. Its light is long soft streaks that follow the bend and
   slide downstream without a break, from the last puddle, over the floor, over every step (a lip only catches a little more light,
   a drop is a little darker). 32 pictures, 1 px of travel each, a second faster streak on top; both come round exactly, so no jump. */
const FLOW={n:32,step:0.15,x:328,y:8,w:98,h:114};
function d1Flow(N){const P=32,cell=(a,b,k)=>ah(((a%64)+64)%64,((b%k)+k)%k,985+k),sm=v=>v*v*(3-2*v);
  const wave=(u,v,cu,cv)=>{const k=P/cv,a=u/cu,b=v/cv,i=Math.floor(a),j=Math.floor(b),fa=sm(a-i),fb=sm(b-j);return (cell(i,j,k)*(1-fa)+cell(i+1,j,k)*fa)*(1-fb)+(cell(i,j+1,k)*(1-fa)+cell(i+1,j+1,k)*fa)*fb}; // soft noise that repeats every P px along the flow
  const F=[],foot=D1ST.top,V=[];{let v=0;for(let y=FLOW.y;y<FLOW.y+FLOW.h;y++){V[y]=v;v+=Math.sqrt(Math.max(8,d1Stream(y)[1])/10)}} // where it's wide it runs slower: the streaks bunch up in the mouth and stretch as it narrows
  for(let f=0;f<FLOW.n;f++){const c=document.createElement('canvas');c.width=FLOW.w;c.height=FLOW.h;const g=c.getContext('2d'),im=g.createImageData(FLOW.w,FLOW.h),D=im.data;
    for(let y=0;y<FLOW.h;y++){const gy=y+FLOW.y,on=gy<foot,d=foot-1-gy;let n=0,k=0,t=null;if(on){while(D1TREAD[n+1]&&D1TREAD[n+1][0]<=d)n++;t=D1TREAD[n];k=d-t[0]}
      const [sc,sh]=d1Stream(gy),q=on?1-n*0.1:1,sp=Math.sqrt(sh*10)/sh;
      for(let x=0;x<FLOW.w;x++){const gx=x+FLOW.x,u=gx+0.5-sc,rag=(N.sml(gx,gy)-0.5)*0.5+(N.mid(gx,gy)-0.5)*0.5;
        let e=(sh+1.5-Math.abs(u))/7+rag*0.9;const mouth=(D1ST.end-10-gy)/12+rag*2.2;if(mouth<e)e=mouth;if(gy<15)e=0; // (the frame over the stairs stays dry)  // it gathers out of the wet floor: no hard start
        const us=u*sp;
        if(e<=0)continue;let a=e<0.16?0.28:e<0.34?0.44:0.58; // one flat sheet with a thin soft edge (many soft bands read as smoke)
        let l=wave(us+40,V[gy]+f,1.5,16)*0.65+wave(us+90,V[gy]+f*2,1.1,8)*0.35;l=Math.max(0,l-0.34)*1.5*(gy>66?Math.max(0,1-(gy-66)/22):1); // streaks only where it runs; the mouth lies almost still
        if(gy>68&&(gy+Math.floor(gx/23))%5===2&&wave(gx/4.5+gy*7,f+gy*5,2,16)>0.66)l=0.7; // there: short level ripples that open and closel*=Math.min(1,e*2.2); // streaks fade toward the edge
        if(on){if(k===0){l+=0.2;a+=0.08}else if(k===t[1]-1){l*=0.55;a+=0.12}}
        const gl=e>0.35&&gy<80&&wave(us+20,V[gy]+f*2,1,8)>0.86; // a glint riding the fast streaks
        const o=(y*FLOW.w+x)*4,m=gl?1.3:l<0.34?0:l<0.52?0.24:l<0.66?0.5:0.8; // a few flat tones, so it stays pixels and not smoke
        D[o]=(34+92*m)*q;D[o+1]=(66+104*m)*q;D[o+2]=(78+94*m)*q;D[o+3]=Math.min(255,(a+0.22*m)*255)}}
    g.putImageData(im,0,0);F.push(c)}
  return F}
function d1FlowDraw(A){const P=A.lap;if(!P||!P.flow||!A.drained)return;if(!P.t0)P.t0=time;
  if(FLOW.x>camX+VW||FLOW.y>camY+VH||FLOW.x+FLOW.w<camX||FLOW.y+FLOW.h<camY)return;
  lx.globalAlpha=Math.min(1,(time-P.t0)/1.5);lx.drawImage(P.flow[Math.floor(time/FLOW.step)%FLOW.n],FLOW.x,FLOW.y);lx.globalAlpha=1}
// render.js, on the ground, under everyone: whichever loop fits the room right now.
function d1LapDraw(A){d1FlowDraw(A);const Q=A.drained&&A.lap3;if(Q&&Q.dry.length){const im=Q.dry[Math.floor(time/LAP.step)%LAP.n];if(!Q.t0)Q.t0=time;lx.globalAlpha=Math.min(1,(time-Q.t0)/1.5);lx.drawImage(im,Q.x,Q.y);lx.globalAlpha=1;return}
  const P=A.lap;if(!P||!P.dry.length||A.drained||A.drain)return;const L=(A.locks||[])[0],full=!!L&&L.shut&&!L.rise,im=P[full?'wet':'dry'][Math.floor(time/LAP.step)%LAP.n];
  if(P.x>camX+VW||P.y>camY+VH||P.x+im.width<camX||P.y+im.height<camY)return;lx.drawImage(im,P.x,P.y)}
// The wall over it: two courses of dressed blocks, cold grey, a worn lip, and the tide line the flood has left along its foot.
function d1Wall(R,bx,by){
  const TOP=['#5c616e','#555a67','#626775'],B=['#434854','#3d424d','#484d59','#393e49'],J='#20232c';
  for(let x=bx;x<bx+16;x++){R(x,by+6,1,1,TOP[Math.floor(ah(x>>2,by,961)*3)]);
    for(let k=0;k<2;k++){const y=by+7+k*4;let a=0,n=0,b=0;const o=Math.floor(k*7+ah(k,by,962)*4);while(true){b=a+10+Math.floor(ah(n,by+k,963)*6);if(b>x+o)break;a=b;n++}
      const j=x+o===a,c=B[Math.floor(ah(n,by+k,964)*4)];R(x,y,1,3,j?J:c);if(!j)R(x,y,1,1,ah(n,by+k,965)<0.7?'#525763':c);R(x,y+3,1,1,J)}
    if(ah(x>>1,by,966)<0.75)R(x,by+12,1,1,'#5b5f58');R(x,by+13,1,2,ah(x>>2,by,967)<0.3?'#27332f':'#2a2f38'); // tide line, wet below it
    if(ah(x,by,968)<0.07)R(x,by+8,1,4,'#2f3540');R(x,by+15,1,1,'#14161d')}}
// The monks' dressed stone walls (the hall, the cistern, the wisp hall, the sanctum; owner, Dec 23 22:18: "the walls are an old pass, maybe we
// could redo those"): the town's new wall pictures (GATE1, approved) in this place's colder, darker stone, then what the water did to them:
// a pale tide line with damp stone under it, long wet stains from the top, moss in the joints and weed hanging from the lip here and there.
const D1WPAL={'0':'#15171e','1':'#232730','2':'#313641','3':'#404652','4':'#505663','5':'#626976','6':'#767d8a','7':'#8b929d',n:'#1a2824',o:'#263a31',p:'#35503f',q:'#47674f'};let D1WP=null;
function d1StoneWall(R,g,bx,by,n,s,e,w,tx,ty){D1WP=D1WP||Object.assign({},GATE2.pal,D1WPAL);g.fillStyle='rgba(6,8,14,0.4)';if(!s||e||w)g.fillRect(w?bx:bx+3,by+16,(e?16:13)-(w?0:3),3);
  const t=GATE2.walls[((n?1:0)|(s?2:0)|(e?4:0)|(w?8:0)).toString(16)+Math.floor(ah(tx,ty,181)*4)],px=[];
  t.rows.forEach((r,y)=>{for(let x=0;x<r.length;x++)if(r[x]!=='.'){const X=bx+t.ox+x,Y=by+t.oy+y;R(X,Y,1,1,D1WP[r[x]]);if(X>=bx&&X<bx+16)px[(Y-by+8)*16+X-bx]=1}});
  if(s&&!(e||w))return; // a wall running away from you shows only its top
  const has=(x,y)=>px[(y+8)*16+x];
  for(let x=0;x<16;x++){if(!has(x,13)||s&&x>2&&x<13)continue;const h=ah(bx+x>>1,ty,971);
    if(h<0.72)R(bx+x,by+12,1,1,'#646a62');R(bx+x,by+13,1,2,ah(bx+x>>2,ty,972)<0.35?'#222d2b':'#262b35');                                      // tide line, damp foot
    if(ah(bx+x,ty,973)<0.06)for(let y=7;y<12;y++)if(has(x,y))R(bx+x,by+y,1,1,y<10?'#2b313c':'#323844');}                                       // a wet stain
  if(ah(tx,ty,974)<0.34){const x0=2+Math.floor(ah(tx,ty,975)*9);for(let k=0;k<4;k++){const h=2+Math.floor(ah(tx+k,ty,976)*6);for(let y=0;y<h;y++)if(has(x0+k,5+y))R(bx+x0+k,by+5+y,1,1,y===0?D1WPAL.q:y<h-1?D1WPAL.p:D1WPAL.o)}}  // weed from the lip
  if(ah(tx,ty,977)<0.3){const x0=Math.floor(ah(tx,ty,978)*12);for(let k=0;k<4;k++)if(has(x0+k,11))R(bx+x0+k,by+(k%3?11:10),1,1,k%2?D1WPAL.p:D1WPAL.o)}} // moss in a joint
// The steps down at the north end. What makes them read as stairs: they narrow as they go down (stepped side walls close in), each
// tread is shorter than the one before, a bright lip over a black drop, no joints (even strips with joints read as brick).
const D1TREAD=[[0,6],[6,5],[11,5],[16,4],[20,4],[24,3],[27,3],[30,2]]; // from the floor down: how far up the picture each starts, how tall it is
function d1Steps(R,A,tx,ty,bx,by){
  let b=ty;while((A.rows[b+1]||'')[tx]==='V')b++;const hex=(r,g,bl,k)=>'rgb('+Math.round(r*k)+','+Math.round(g*k)+','+Math.round(bl*k)+')';
  let x0=tx,x1=tx;while((A.rows[ty]||'')[x0-1]==='V')x0--;while((A.rows[ty]||'')[x1+1]==='V')x1++;const lx0=x0*16,rx0=(x1+1)*16-1,mx=(lx0+rx0+1)/2;
  for(let y=by;y<by+16;y++){const d=(b+1)*16-1-y;let n=0;while(D1TREAD[n+1]&&D1TREAD[n+1][0]<=d)n++;const t=D1TREAD[n],k=d-t[0],top=k===t[1]-1,q=1-n*0.105,in_=2+Math.round(n*1.7);
    const water=D1STREAM&&D1STAIR!=='A',wl=mx-12-ah(n,1,973)*3+n*1.1,wr=mx+13+ah(n,2,973)*3-n*0.9;
    for(let x=bx;x<bx+16;x++){const e=Math.min(x-lx0,rx0-x);let c;
      if(e<in_)c=e===in_-1?hex(20,22,30,1):hex(52,57,68,Math.max(0.45,q-0.12)*(x-lx0<rx0-x?1:0.8)); // the side walls, closing in
      else{const w=Math.abs(x+0.5-mx),worn=w<11+ah(n,3,971)*5-n;
        c=k===0?hex(104,110,122,q*(worn?0.88:1)):top?hex(13,14,20,1):worn?hex(80,86,98,q):hex(66,71,83,q);          // lip nearest you, tread, the dark drop to the next
        if(k===0&&ah(x>>1,n,977)<0.08)c=hex(60,65,76,q);                                                            // a nick in the lip
        if(water&&w<8-n*0.4&&!top)c=k===0?hex(78,90,98,q):hex(50,60,70,q)}                                           // damp where the stream runs over them (the water moves: d1Flow)
      R(x,y,1,1,c)}}}
// The way you came in: the same treads going up and out toward the light, so each is a little paler than the one before.
function d1StepsUp(R,A,tx,ty,bx,by){let a=ty;while((A.rows[a-1]||'')[tx]==='V')a--;const L=(A.rows[ty]||'')[tx-1]!=='V',E=(A.rows[ty]||'')[tx+1]!=='V',c=(r,g,b,q)=>'rgb('+Math.round(r*q)+','+Math.round(g*q)+','+Math.round(b*q)+')';
  for(let k=0;k<4;k++){const n=(ty-a)*4+k,q=0.8+Math.min(0.3,n*0.035),y=by+k*4;for(let x=bx;x<bx+16;x++){R(x,y,1,1,ah(x>>1,n,977)<0.08?c(60,65,76,q):c(104,110,122,q));R(x,y+1,1,2,ah(x>>2,n,979)<0.4?c(72,78,90,q):c(64,69,81,q));R(x,y+3,1,1,'#14161d')}}
  if(L)R(bx,by,2,16,'#20232c');if(E)R(bx+14,by,2,16,'#20232c')}
// The stairs, his pick C (the others stay behind ?stairs=A|B until Godot) (owner, Dec 23 21:39: basic is fine, "it's very identifiable", but they could "build the world a little more"):
// ?stairs=A plain worn treads, B the last of the flood still runs down them (it ends in floor 2's cistern), C B + two stone monks
// in the wall either side, the cult's eye daubed where their faces were.
const D1STAIR=typeof location!=='undefined'&&(location.search.match(/[?&]stairs=([ABC])/)||[])[1]||'C';
const D1MONK=['....eddb.....','...eddccb....','..eddcccba...','..edcaaaba...','..edarraba...','..edrpraba...','..edcrraba...','.eeddaaccba..','.eddddccccba.','eddcdccccbba.','edccddccbbba.','edccceecbbba.',
  'edccekdebbba.','edcbdkcdbbba.','eddcbddbcbba.','.ddcbccbcba..','.ddcbccbcba..','.edcbccbcba..','.edcbccbcbba.','.edcbccbcbba.','edccbccbccbba','edccbccbccbba','deeeddddccccb','dccccccbbbbba'],
  D1MONKP={a:'#171921',b:'#2f343f',c:'#454b57',d:'#5f6572',e:'#7c828e',r:'#7e2420',p:'#d8c8a0',k:'#cfc4a4'};
function d1Monk(R,bx,by,right){D1MONK.forEach((r,y)=>{for(let x=0;x<r.length;x++)if(r[x]!=='.')R(bx+(right?14-x:1+x),by-8+y,1,1,D1MONKP[r[x]])})} // each is lit from its outer side, where the fire bowls stand
// What the daylight falls on: a few stones that came down when the vault cracked, so the light has a reason (LIGHT2).
const D1RUB={a:'#1a1c25',b:'#363b47',c:'#4b515e',d:'#666c79',e:'#7f8591'},D1RUBR=['......dee.......','.....dcccb..de..','..de.bccbba.cbb.','.dccbabbaa..aa..','.bccba.de..dd...','..aaa.dccb.ccb..','......abba..a...'];
function d1Rubble(R,X,Y){loose(()=>D1RUBR.forEach((r,y)=>{for(let x=0;x<r.length;x++)if(r[x]!=='.')R(X+x,Y+7+y,1,1,D1RUB[r[x]])}))}
// Gates as pictures (js/data/d1gates.js): one small canvas each, made the first time it's drawn.
const D1GIM={};function d1GateImg(k){if(D1GIM[k])return D1GIM[k];const G=k==='foundry'?D1FOUNDRY_GATE:D1GATES.gates[k],c=document.createElement('canvas');c.width=G.w;c.height=G.h;const g=c.getContext('2d');
  G.rows.forEach((r,y)=>{for(let x=0;x<r.length;x++)if(r[x]!=='.'){g.fillStyle=(G.pal||D1GATES.pal)[r[x]];g.fillRect(x,y,1,1)}});return D1GIM[k]=c}
/* ---------- GRD3 graveyard mood (Art 2, Dec 19; live, ?gymood=0 turns it off) ----------
   Owner, Dec 19 01:25 (via Desk): the graveyard's ground carries its mood, darker soil and darker grass, and the ground eases
   into it as you walk toward it: a few tiles where the colours drift, not a hard line. Don't overdo it (a strong shift reads
   black and white next to the crossroads). How: one ground-only pass after painting, so props, trees and lights are untouched.
   Soil (warm browns) goes a bit darker than grass; both lose a little colour. The amount is set by where you are on one shared
   line along the road (crossroads tile x; the graveyard is x-45): none from crossroads x 10 eastward, full from the graveyard
   fence (crossroads x -4) westward, eased between, with a soft wobble so the change line is never straight. Both maps share
   their 3 overlapping columns, so both sides compute the same colour at the seam. Painter's own hash only (no rng). */
const GYMOOD=!(typeof location!=='undefined'&&/[?&]gymood=0\b/.test(location.search)); // live since the owner's yes (Dec 19 02:33: "it all looks good"); ?gymood=0 = the old ground
function gyMood(A,d32,W,H){
  if(!GYMOOD||(A.id!=='graveyard'&&A.id!=='crossroads'&&!(A.id==='wolfwood'&&MAPS.wolfwood.edgeThin)))return;
  // THIN1 (Dec 20): with the trees spread out, the line where Wolfwood's ground met the graveyard's showed, so Wolfwood eases in too,
  // southward from its row 30 to the shared rows (40 on).
  const wolf=A.id==='wolfwood',off=A.id==='graveyard'?-45*T:wolf?-31*T:0,x0=10*T,x1=-4*T,SOIL=0.17,GRASS=0.11,GREY=0.14; // how much darker soil and grass get, how much colour goes
  const wob=noiseGrid(W+64,H+64,48,881);
  for(let y=0;y<H;y++)for(let x=0;x<W;x++){
    const wx=x+off+(wob(x,y)-0.5)*3*T;let f=(x0-wx)/(x0-x1);if(f<=0)continue;if(f>1)f=1;f=f*f*(3-2*f); // smooth ease in and out
    if(wolf){let v=(y+(wob(x+31,y+17)-0.5)*2*T-30*T)/(9*T);if(v<=0)continue;if(v<1)f*=v*v*(3-2*v)}
    const i=y*W+x,c=d32[i],r=c&255,g=(c>>8)&255,b=(c>>16)&255;
    const soil=r>g+3,k=1-(soil?SOIL:GRASS)*f,l=(r*0.3+g*0.59+b*0.11),s=GREY*f;
    const R=Math.round((r+(l-r)*s)*k),G=Math.round((g+(l-g)*s)*k),B=Math.round((b+(l-b)*s)*k);
    d32[i]=(c&0xff000000)|(B<<16)|(G<<8)|R}}
/* ---------- ROAD3, the road in the rat tunnel's dirt (Art 2, Dec 26; owner: "Yes, both", every Zone 1 area with a road or grass) ----------
   Live in Godot only: the tools/godot_export_*.py that draw areas open the game with ?road3=1&grass3=1; the web game keeps the old ground.
   Owner, Dec 24: "redo the dirt ... based off of the tunnel ... to Gnawbone"; Dec 20: "I do like that more muddy almost". The same steps
   as tun2Px (js/tunnel2.js): close earths in soft blobs, trodden paler where feet go, scrapes, clods and pebbles in little groups, damp.
   One colour range slides from the road's brown to the tunnel's own as you near the sinkhole, so the two meet without a line.
   Kept from his road notes (Dec 18-19): no groove down the middle, no cobbles or rocks, soft ragged edges, warm dirt with a fine grain. */
const ROAD3=typeof location!=='undefined'&&/[?&]road3=1\b/.test(location.search);
/* GRASS3 (Art 2, Dec 26; ?grass3=1 with ?road3=1). Owner, Dec 26: "a small pass on grass ... I don't want to go
   too far ... with the new passes onto buildings and everything, things are starting to look pretty different, so I want the ground ... to
   reflect that". What the new pieces have and the grass lacked is light: a lit top, a dark underside. So: the same patches in the same
   places at the same darkness, their colours pulled a little closer (they read as camouflage), short blades standing in loose drifts, blades
   crossing the hard edges between patches, and the bare spots in the road's own dirt. Each patch's far edge is lit and its near one shaded, so it
   reads as a low clump. (Two strengths were tried; in the game's light nobody could tell them apart.) */
const GRASS3=typeof location!=='undefined'&&/[?&]grass3=1\b/.test(location.search);
// Every area's ground on one shared grid (where its corner lies from the crossroads', in tiles; the same steps as `join` in the map files),
// so folds and patches carry straight on over a border. +96 keeps every number positive.
const G3AT={crossroads:[0,0],graveyard:[-45,-5],wolfwood:[-31,-45],chapel:[-19,-82],town1:[5,42]};
function g3Noise(X0,Y0,W,H,p,s){ // like noiseGrid, but it starts at X0,Y0; also covers y squeezed to 0.3 or stretched to 1.5 (outside that it gives nothing at all)
  const a=Math.floor(X0/p),b=Math.floor(Y0*0.3/p),nx=Math.ceil((W+96)/p)+3,ny=Math.ceil(((Y0+H)*1.5+96)/p)+3-b,L=new Float32Array(nx*ny);
  for(let j=0;j<ny;j++)for(let i=0;i<nx;i++)L[j*nx+i]=ah(i+a,j+b,s);
  return (x,y)=>{const u=x/p-a,v=y/p-b,i=u|0,j=v|0,fx=u-i,fy=v-j,sx=fx*fx*(3-2*fx),sy=fy*fy*(3-2*fy),k=j*nx+i,q=L[k],r=L[k+1],c=L[k+nx],d=L[k+nx+1];
    return q+(r-q)*sx+(c-q)*sy+(q-r-c+d)*sx*sy}}
// Wolfwood and the chapel's wood have needles, not grass, and passed as they are: only their worn earth (5 worn, 6 bare) becomes the road's.
function g3Needles(A,d32,W,H,X0,Y0,dirt){
  const reg=A.n2reg;if(!reg)return;const n2=g3Noise(X0,Y0,W,H,6,1102),soil=g=>g===5||g===6;
  for(let y=0;y<H;y++)for(let x=0;x<W;x++){const i=y*W+x,g=reg[i];if(!soil(g))continue;const c=dirt(x,y);d32[i]=g===6||n2(x+X0,y+Y0)>0.55?c:tun2Shade(c,0.86);
    const up=y>0?reg[i-W]:0;if(up&&!soil(up)&&ah(x+X0,y+Y0,1111)<0.75)d32[i]=tun2Shade(d32[i],0.7)}} // the litter stands a little over it
function g3Grass(A,d32,W,H,X0,Y0,dirt){
  const reg=A.g2reg;if(!reg)return;const LIVE=[38,49,37],DEAD=[45,45,33],dd=A.g2dead,PULL=[0,0.34,0.3,0.24,0,0.2,0,0]; // dead grass (graveyard) is pulled to its own middle, never greener
  const lerp=(c,k,mid)=>{const f=(v,m)=>Math.round(v+(m-v)*k);return((255<<24)|(f((c>>16)&255,mid[2])<<16)|(f((c>>8)&255,mid[1])<<8)|f(c&255,mid[0]))>>>0};
  const n1=g3Noise(X0,Y0,W,H,19,1101),n2=g3Noise(X0,Y0,W,H,6,1102),isG=i=>reg[i]>0&&reg[i]<6;
  for(let i=0;i<W*H;i++){const g=reg[i];if(!g)continue;if(g>=6)d32[i]=g===7||n2(i%W+X0,(i/W|0)+Y0)>0.55?dirt(i%W,i/W|0):tun2Shade(dirt(i%W,i/W|0),0.86);else if(PULL[g])d32[i]=lerp(d32[i],PULL[g],dd&&dd[i]?DEAD:LIVE)}
  for(let y=2;y<H-2;y++)for(let x=1;x<W-1;x++){const i=y*W+x,g=reg[i];if(!g)continue;const up=reg[i-W],dn=reg[i+W];
    if(up&&up!==g){ // a patch's edge: blades of the one behind reach over it, or its bare rim breaks up
      const h=ah(x+X0,y+Y0,1110);if(h<0.42&&up<6){d32[i]=d32[i-W];if(h<0.2)d32[i+W]=d32[i-W]}
      else if(h<0.42)d32[i]=tun2Shade(d32[i],0.8);
      if((g===2||g===3)&&h>0.3)d32[i]=tun2Shade(d32[i],1.2)}
    if(up>0&&up<6&&g>=6&&ah(x+X0,y+Y0,1111)<0.75)d32[i]=tun2Shade(d32[i],0.7);     // grass stands over bare earth: a thin shade under it
    if(dn&&dn!==g&&(g===2||g===3)&&ah(x+X0,y+Y0,1112)<0.7)d32[i]=tun2Shade(d32[i],0.78)}
  const GX=X0/4,GY=Y0/4;
  for(let gy=0;gy<H/4;gy++)for(let gx=0;gx<W/4;gx++){const x=gx*4+Math.floor(ah(gx+GX,gy+GY,1121)*4),y=gy*4+Math.floor(ah(gx+GX,gy+GY,1122)*4),i=y*W+x;if(x>=W-1||y>=H-3||!isG(i)||!isG(i+W*2))continue;
    const g=reg[i],d=n1(x+X0,(y+Y0)*1.5)+(g===2?0.12:g===3?0.05:g===1?-0.06:0);if(ah(gx+GX,gy+GY,1120)>(d-0.36)*1.7)continue; // drifts of blades, calm ground between them
    const t=ah(gx+GX,gy+GY,1123)<0.4;d32[i]=tun2Shade(d32[i],t?1.48:1.34);d32[i+W]=tun2Shade(d32[i+W],1.18);if(t)d32[i+W-1]=tun2Shade(d32[i+W-1],1.15);d32[i+W*2]=tun2Shade(d32[i+W*2],0.76);if(t&&ah(gx+GX,gy+GY,1124)<0.5&&isG(i+W*2+1))d32[i+W*2+1]=tun2Shade(d32[i+W*2+1],0.8)}
}
function g3Road(A,types,at,d32,W,H){
  const X0=(G3AT[A.id][0]+96)*T,Y0=(G3AT[A.id][1]+96)*T; // everything random below reads the shared grid
  // Take 2: his reference is the mudslide at the hole's mouth ("that kind of detail", owner, Dec 26 00:44), so this is its own recipe
  // (tools/sink2/draw.py) laid flat: the same seven clays, 2 px crumbs of tone, slumped folds with a lit crest and a dark foot, clods on top.
  // Folds come in patches with trodden earth between them: all over, they would read as cobbles, which he turned down.
  const ri=types.indexOf('road'),pi=types.indexOf('dirt_path'),ga=types.indexOf('gate'),N=W*H,notR=new Uint8Array(N);for(let i=0;i<N;i++)if(at[i]!==ri&&at[i]!==pi&&at[i]!==ga)notR[i]=1; // a gate's threshold is the same dirt
  const dE=g2Dist(notR,W,H,20),hx=(39+96)*T,hy=(23+96)*T,E=['#1f181e','#2e2424','#413228','#574331','#6e563e','#8a6e50'].map(tun2Pack);
  const big=g3Noise(X0,Y0,W,H,40,1001),mid=g3Noise(X0,Y0,W,H,15,1002),sml=g3Noise(X0,Y0,W,H,5,1003),bend=g3Noise(X0,Y0,W,H,22,1004),pat=g3Noise(X0,Y0,W,H,28,1005),jit=g3Noise(X0,Y0,W,H,2.5,1006);
  const near=(x,y)=>{const d=Math.hypot(x-hx,(y-hy)*1.2)/T/9;return d>=1?0:1-d*d*(3-2*d)}; // 1 at the hole's mouth, 0 from 9 tiles out
  const mud=(px,py,e)=>{const x=px+X0,y=py+Y0,n=near(x,y),yy=y*1.4;let v=3.35+(big(x,yy)-0.5)*1.5+(mid(x,yy)-0.5)*1.5-n*0.35;   // trodden clay, soft light and dark
    const w=pat(x,yy)+n*0.22+(e<6?0.12:0)+(sml(x,y)-0.5)*0.2;                                               // where it has slumped: by the hole, at the sides, in patches
    if(w>0.5){const q=(y+(bend(x,y*0.32)-0.5)*46+(mid(x+17,y*0.5)-0.5)*12+(sml(x,y)-0.5)*5)/7,f=q-Math.floor(q),br=ah(Math.floor(q),(x+Math.floor(q)*5)/9|0,1008); // each fold bends, and gives out every so often (straight ones read as planks; y is squeezed so a fold never closes into a ring)
      if(br>0.3)v+=(f<0.24?0.95:f>0.8?-1.1:0)*Math.min(1,(w-0.5)*6)}
    return v+(ah(x>>1,y>>1,1007)-0.5)*(w>0.5?1.05:0.6)};
  const col=v=>E[Math.max(1,Math.min(5,Math.round(v)))],wood=n2On(A),creep=wood?[N2P.worn.map(tun2Pack),N2P.rustbed.map(tun2Pack)]:[G2P.worn.map(tun2Pack),G2P.dry.map(tun2Pack)];
  for(let y=0;y<H;y++)for(let x=0;x<W;x++){const i=y*W+x;if(notR[i])continue;const path=at[i]===pi,e=dE[i],gx=x+X0,yy=(y+Y0)*1.4,ed=(path?0.7:1.2)+mid(gx+40,yy)*(path?1.8:3.2)+(jit(gx,y+Y0)-0.5)*1.4;
    if(e<ed&&e<(path?2.6:4.5)){d32[i]=creep[big(gx,yy)>0.5?0:1][(sml(gx,yy)*3.99)|0];continue}               // grass creeping in, as today
    let v=mud(x,y,e);if(e<ed+(path?0.8:1.6))v-=y>0&&dE[i-W]<e?1.1:0.5;                                      // the bank it is worn down from: shade under the far edge
    d32[i]=col(v)}
  if(GRASS3){const dirt=(x,y)=>tun2Shade(col(mud(x,y,3)-0.25),0.92);g3Grass(A,d32,W,H,X0,Y0,dirt);g3Needles(A,d32,W,H,X0,Y0,dirt);
    // The worn rim beside a road, so the dark woods past the map's edge can leave it out with the road (closeEdgeGen); left in, it drew thin brown lines there.
    const inR=notR.map(v=>1-v),dR=g2Dist(inR,W,H,10),g=A.g2reg,n=A.n2reg;A.g3rim=new Uint8Array(N);for(let i=0;i<N;i++)if(notR[i]&&dR[i]<9&&(g&&g[i]>=6||n&&(n[i]===5||n[i]===6)))A.g3rim[i]=1}
  const ok=(x,y)=>x>=0&&y>=0&&x<W&&y<H&&!notR[y*W+x]&&dE[y*W+x]>2.5,put=(x,y,c)=>{if(ok(x,y))d32[y*W+x]=c};
  const CX=Math.floor(X0/13),CY=Math.floor(Y0/13);
  for(let gy=CY;gy<(Y0+H)/13;gy++)for(let gx=CX;gx<(X0+W)/13;gx++){const x=gx*13+Math.floor(ah(gx,gy,1021)*13)-X0,y=gy*13+Math.floor(ah(gx,gy,1022)*13)-Y0;if(!ok(x,y))continue; // clods lying on it, most at the sides and by the hole
    if(ah(gx,gy,1020)>(dE[y*W+x]<7?0.42:0.14)+near(x+X0,y+Y0)*0.2)continue;const w=2+Math.floor(ah(gx,gy,1023)*3),h=w>2?2:1;
    for(let j=0;j<=h;j++)for(let k=0;k<w;k++){if(j===h){if(k>0||w<3)put(x+k,y+j,E[1]);continue}put(x+k,y+j,j===0&&k<w-1?E[5]:E[3])}}
}
function g2Road(A,types,at,d32,W,H){
  if(!g2RoadOn(A))return;if(ROAD3&&G3AT[A.id])return g3Road(A,types,at,d32,W,H);const ri=types.indexOf('road'),pi=types.indexOf('dirt_path');if(ri<0&&pi<0)return;
  const pack=h=>(255<<24)|(parseInt(h.slice(5,7),16)<<16)|(parseInt(h.slice(3,5),16)<<8)|parseInt(h.slice(1,3),16);
  const C={base:['#5f4d3d','#5c4b3b','#614f3e','#5d4c3c'].map(pack),dust:['#75604d','#77624f','#735f4c','#76614e'].map(pack),
    damp:['#6a5644','#685543','#6b5745','#695644'].map(pack),grit:pack('#5d4b3b'),wet:pack('#4e3f32'),scuff:pack('#7e6955'),pit:pack('#43352a'),lit:pack('#74604d'),peb:pack('#8c7c6a'),peb2:pack('#6f6152'),
    creep:G2P.worn.map(pack),creep2:G2P.dry.map(pack)};
  const N=W*H,notR=new Uint8Array(N);for(let i=0;i<N;i++)if(at[i]!==ri&&at[i]!==pi)notR[i]=1;
  const dE=g2Dist(notR,W,H,20); // how far inside the road (or path) each pixel is
  const big=noiseGrid(W+64,H+64,44,801),mid=noiseGrid(W+64,H+64,16,802),sml=noiseGrid(W+64,H+64,6,803),jit=noiseGrid(W+64,H+64,3,804),hol=noiseGrid(W+64,H+64,9,805);const tone=noiseGrid(W+64,H+64,7,806);const wolf=n2On(A),pb=wolf?noiseGrid(W+64,H*2+64,30,807):null,ps=wolf?noiseGrid(W+64,H*2+64,15,808):null;
  for(let y=0;y<H;y++){const yy=y*1.6;for(let x=0;x<W;x++){const i=y*W+x;if(notR[i])continue;
    const tn=tone(x,yy)+(jit(x+5,y)-0.5)*0.25,k=tn<0.3?3:tn<0.5?1:tn<0.7?0:2,j=jit(x,y)-0.5,path=at[i]===pi; // shade from soft blobs, not a grid (a grid read as a checkerboard, owner Dec 18 22:22)
    // Ragged edge: grass creeps a few pixels in where the noise says (less on the narrow path, so it never breaks up).
    const creep=(path?0.8:1.2)+mid(x+40,yy)*(path?2.0:3.2)+j*1.2;
    if(dE[i]<creep&&dE[i]<(path?3:4.5)){d32[i]=(big(x+9,yy)>0.5?C.creep:C.creep2)[k];continue}
    let c=C.base[k];const b=big(x,yy)+j*0.2;
    if(b>0.6)c=C.dust[k];else if(b>0.5)c=C.damp[k]; // take 4: dark base, lighter patches (damp = the soft rim of a light patch)
    // GRD2 (owner, Dec 19 16:04: the old Wolfwood road's dark patches, "a tiny bit more dynamic, not a ton"): Wolfwood only,
    // a few soft damp-earth blobs at two sizes, wider than tall, plain dirt between; wet core, ragged grit rim. Crossroads untouched.
    if(wolf&&b<0.6&&dE[i]>2.5){const p=Math.max(pb(x,yy*1.15),ps(x+23,yy)*0.92)+j*0.12;if(p>0.67){d32[i]=p>0.71?C.wet:C.grit;continue}}
    if(hol(x,yy)>0.83&&b<0.45&&dE[i]>3)c=C.wet;                                  // the odd dark, damp hollow
    else if(sml(x,yy)>0.76&&mid(x,yy)>0.42)c=C.grit;                             // darker grit in clumps
    else if(sml(x+70,yy)>0.8&&mid(x+20,yy)<0.35&&jit(x+11,y)>0.5)c=C.scuff;            // light scuffs where it's dry and kicked up
    d32[i]=c;
    // Fine grain (owner's reference, Dec 18 22:23: warm dirt with tiny pits and pebbles spread all over, no big patches):
    // a pit is one dark pixel with a lit pixel just above it; now and then a tiny 2 px pebble. Spread, not in a grid.
    const r=ah(x,y,840);
    if(r<0.03&&dE[i]>1.5){d32[i]=C.pit;if(y>0&&!notR[i-W])d32[i-W]=C.lit}
    else if(r<0.036&&dE[i]>2&&x+1<W&&!notR[i+1]){d32[i]=C.peb;d32[i+1]=C.peb2;if(y+1<H&&!notR[i+W])d32[i+W]=C.pit}}}}
// OLD3 (draft, ?old3=1): the crossroads bridge, the paddock's fence and gate and the frog's rock as pictures (js/data/o3_cross.js).
if(OLD3){drawBridge=o3Bridge;drawRailFence=o3Rail;drawRailGate=o3Gate;drawFrogRock=o3Frog}
