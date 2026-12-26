// Minimap (top right) and the full map screen. Both fill in as you explore; only places you've found get a pin (no quest arrows).
'use strict';
/* ---------- What you've explored ----------
   One bit per tile per area, saved per character as hex text (a 48 x 44 area is about 530 characters).
   New key, no change to any old save shape, so no save version bump: a missing key just means "nothing explored yet". */
// Every area built from a map file gets a map automatically (v0.41.2: Wolfwood was left off a hand-kept list and had none).
// The arena (testing grounds) never shows a map.
const MM_ZONES={over:1,dun:1};for(const id in AREA_OF)MM_ZONES[id]=1;
const MM_UNDER={dun:1,crypt:1,tunnel:1,d1:1};
const MM_SEE={};for(const id in MM_ZONES)MM_SEE[id]=MM_UNDER[id]?5:7; // how many tiles around you get revealed (less underground)
const MM_TILE=2;
const MM_MS=4,MM_FOG='#0b0b0e'; // explored mask: pixels a tile; colour of unexplored ground                     // minimap: CSS pixels per tile (shows about 43 tiles across; was 3)
const mmSaved=store.get(KEY('explored'),{});
const MM={z:{},dirty:false,saveT:0};

// Places worth a pin, per area, in tile coordinates. k = kind: exit (a way out of the area, also pointed at
// from the minimap edge), dun (a dungeon door), camp (somewhere safe), boss.
function mmPins(id){
  if(id==='over')return[
    {x:0,y:15,name:'Town 1 gate',k:'exit'},
    {x:Math.floor(CAMPFIRE.x/T),y:Math.floor(CAMPFIRE.y/T),name:'Camp and guards',k:'camp'},
    {x:Math.floor(SIGN.x/T),y:Math.floor(SIGN.y/T),name:'Signpost',k:'camp'},
    {x:Math.floor(DOOR.x/T),y:Math.floor(DOOR.y/T),name:'Dungeon 1',k:'dun'}];
  if(id==='dun')return[{x:3,y:30,name:'Way out',k:'exit'},{x:6,y:4,name:'Skeleton King',k:'boss'}];
  // Areas from map files: every exit gets a pin (named by the exit, or by where it leads), plus the campfire and each named's spot.
  if(AREA_OF[id]){const A=buildArea(AREA_OF[id]);
    const EX={stairs_up:'Stairs up',back_tunnel:'Back tunnel (Wolfwood)',crypt_tunnel:'Crypt tunnel',sinkhole:'Sinkhole (rat tunnel)',burrow:'Back hole (rat tunnel)',mouth:'Climb out (crossroads)',back_hole:'Back hole (crossroads)',down:'Stairs down (floor 2)',up:'Stairs up (floor 1)',out:'Stairs up (chapel)'}; // Dungeon 1's ways (v0.66)
    const TO={crossroads:'Crossroads',graveyard:'Sunken Graveyard',crypt:'Crypt',rat_tunnel:'Rat tunnel',boar_cave:'Boar cave',wolfwood:'Wolfwood',wolfwood_edge:'Wolfwood',chapel:'Ruined Chapel',dungeon1:'Chapel door (Dungeon 1)',town1:'Town 1'};
    const NAMED={ironshell:"Ironshell's glade",skeleton_king:'Skeleton King',old_gnawbone:'Old Gnawbone',greyfang:'Greyfang',boarboss:'Boar Boss',drowned_prior:'Drowned Prior',bellringer:'Bellringer',malrec:'Brother Iris'};
    // A two-tile-wide way out is two exits side by side: one arrow is enough. So is one for a border you can cross in two places (ED1).
    const ways=A.exits.filter((e,i)=>!A.exits.some((o,j)=>j<i&&o.to===e.to&&(Math.abs(o.tx-e.tx)+Math.abs(o.ty-e.ty)<2||(e.join&&o.join===e.join))));
    return ways.map(e=>({x:e.tx,y:e.ty,name:e.name==='east_path'?(e.to==='chapel'?'East path (Ruined Chapel)':'East path (crossroads)'):EX[e.name]||TO[e.to]||e.to,k:(e.to==='crypt'||e.to==='rat_tunnel'||e.to==='boar_cave'||e.to==='dungeon1')?'dun':'exit',to:e.to,secret:e.name==='back_tunnel'||e.name==='crypt_tunnel'}))
      .concat(A.objs.filter(o=>o.kind==='shrine').map(o=>({x:o.x,y:o.y,name:'Wayside shrine (rest)',k:'camp'})))
      .concat(A.objs.filter(o=>o.kind==='campfire').map(o=>({x:o.x,y:o.y,name:'Campfire',k:'camp'})))
      .concat(A.named.map(n=>({x:n.x,y:n.y-2,name:NAMED[n.name]||n.name,k:'boss'})))
      .concat(A.chests.map(c=>({x:c.tx,y:c.ty,name:'Hidden chest',k:'camp'})))}
  return[];
}
// Ways out show from the start, even where you haven't been (MAP1, owner Dec 14), so you always know how to leave. Doors down
// (crypt, rat tunnel, dungeon) and the crypt's back tunnel are still yours to find.
const mmShown=p=>p.found||(p.k==='exit'&&!p.secret);
const MM_PIN_COL={exit:'#7dffa6',dun:'#c8a0ff',camp:'#ffd27a',boss:'#ff6b6b'};

// Build an area's map picture once: one pixel per tile, one flat colour per kind of ground (v0.48, UI 14 option A).
// Each area's grass, road and floor colours come from its own painted ground (averaged over the whole area), so
// Wolfwood's dusk and the crossroads still look different, but every road is one clean colour that stands out.
// The painted area's pixels to take colours from. Firefox with fingerprinting protection blanks canvas reads, which turned the
// whole minimap black (owner, Nov 29): then use the bare ground kept from painting (no scenery), or none (default colours).
// NEW1 (owner, Dec 18: freezes walking into a new area): read back in strips of 64 rows, a step each, so a phone's graphics
// chip never hands back the whole painted area (3 MB) in one frame. The same pixels end up in one array.
function* mmPixelsGen(src,w,h){
  if(readsPixels())try{const g=src.world.getContext('2d'),W=w*T,H=h*T,d=new Uint8ClampedArray(W*H*4);
    for(let y=0;y<H;y+=64){d.set(g.getImageData(0,y,W,Math.min(64,H-y)).data,y*W*4);yield}
    // The painted area is solid; see-through pixels mean the read was blanked after all (some Firefox settings only allow
    // reads after the first tap). Then stop trusting reads.
    if(d[3]&&d[d.length-1]&&d[((h*T>>1)*w*T+(w*T>>1))*4+3])return d;_readsPx=false}catch(e){_readsPx=false}
  return src.groundPx||null}
function mmZone(id){return MM.z[id]||finishGen(mmZoneGen(id))}
// NEW1: the same, a step at a time, so the map of an area next door can be made ahead (js/area.js buildTick).
function* mmZoneGen(id){
  if(MM.z[id])return MM.z[id];
  let src;
  if(id==='over')src={w:40,h:30,world:overWorld,map:overMap,name:'Old Zone'};
  else if(id==='dun')src={w:DUN.w,h:DUN.h,world:DUN.world,map:DUN.map,name:'Dungeon 1'};
  else if(AREA_OF[id]){const A=buildArea(AREA_OF[id]);src={w:A.w,h:A.h,world:A.world,map:A.map,name:A.name,rows:A.rows,groundPx:A.groundPx}}
  else return null;
  const w=src.w,h=src.h,pix=yield* mmPixelsGen(src,w,h),under=!!MM_UNDER[id];
  // Map-file areas say which tiles are road (the 'path' tag in tiles.js); the old Gate Road falls back to colour.
  const isPath=(tx,ty,r,g)=>src.rows?((AREA_TILES[src.rows[ty][tx]]||{tags:[]}).tags.indexOf('path')>=0):(r>g*1.04&&r>40);
  // 1) Sort every tile into a kind, using the painted colour to tell road from grass.
  const kind=[],sum={grass:[0,0,0,0],path:[0,0,0,0]};
  for(let ty=0;ty<h;ty++){if(ty%8===7)yield;for(let tx=0;tx<w;tx++){
    let r=0,g=0,b=0,n=0;
    if(pix)for(let y=ty*T;y<ty*T+T;y+=2)for(let x=tx*T;x<tx*T+T;x+=2){const o=(y*w*T+x)*4;r+=pix[o];g+=pix[o+1];b+=pix[o+2];n++}
    if(n){r/=n;g/=n;b/=n}
    const t=src.map[ty][tx];let k; // CREEK2 (Godot's map only): water you can wade shows too, so the creek and the ponds are on it
    if(t===3)k='tree';else if(t===2||CREEK2&&src.rows&&(AREA_TILES[src.rows[ty][tx]]||{}).name==='water')k='water';else if(t===7)k='rock';else if(t===5)k='wall';else if(t===10||t===8)k='door';
    else k=(!under&&isPath(tx,ty,r,g))?'path':'grass';   // underground floors are all 'grass' (one floor colour)
    kind.push(k);if(sum[k]&&n){sum[k][0]+=r;sum[k][1]+=g;sum[k][2]+=b;sum[k][3]++}
  }}
  if(MM.z[id])return MM.z[id]; // made in one go meanwhile (you walked in): keep that one
  // 2) One colour per kind. Brightened, because the world is drawn dark and lit later.
  const avg=(k,f,d)=>{const q=sum[k];if(!q[3])return d;return q.slice(0,3).map(v=>Math.min(255,v/q[3]*f|0))};
  const grass=avg('grass',under?2.0:1.7,[58,82,52]);
  const C={grass:grass,path:avg('path',1.9,[176,146,104]),tree:grass.map(v=>v*0.5|0),water:[52,86,140],
    rock:[12,12,14],wall:[120,118,128],door:[150,110,200]};
  const col=kind.map(k=>'rgb('+C[k].join(',')+')'),hex=k=>'rgb('+C[k].join(',')+')';
  // v0.61 (UI 20): the map is drawn, not tiled. Explored tiles go into a small mask (MM_MS pixels a tile); the
  // drawn ground is cut by it when something new is revealed, so the minimap only blits one picture a frame.
  const m=document.createElement('canvas');m.width=w*MM_MS;m.height=h*MM_MS;
  const Z={id:id,name:src.name,w:w,h:h,col:col,kind:kind,
    pal:{grass:hex('grass'),tree:hex('tree'),water:hex('water'),path:hex('path'),wall:hex('wall'),rock:hex('rock'),door:hex('door')},
    m:m,mg:m.getContext('2d'),ground:{},comp:null,compDirty:true,seen:new Uint8Array(w*h),count:0,pins:mmPins(id)};
  // Load the saved bits.
  // A dungeon's maps get rebuilt (v0.66: Dungeon 1 went from one big floor to two), so its explored bits are kept per map
  // size: an old mask never lands on a new map. Outdoor areas keep their plain key.
  // v0.89: a redrawn map (the crypt rework) gets a sized key too, so the old map's bits don't land scrambled on the new one.
  Z.key=AREA_OF[id]&&(MAPS[AREA_OF[id]].instance||MAPS[AREA_OF[id]].redrawn)?id+'@'+w+'x'+h:id;
  const hx=mmSaved[Z.key]||'';
  for(let i=0;i<hx.length;i++){const v=parseInt(hx[i],16)||0;for(let j=0;j<4;j++)if(v&(8>>j)){const k=i*4+j;if(k<w*h)mmMark(Z,k)}}
  Z.pins.forEach(p=>p.found=!!Z.seen[p.y*w+p.x]);
  MM.z[id]=Z;return Z;
}
// NEW1: the minimap of an area next door, made ahead with its ground at the minimap's size (the first frame there skips both).
function* mmWarmGen(id){const Z=yield* mmZoneGen(id);yield;if(Z&&settings.minimap)mmGround(Z,Math.round(MM_TILE*Math.min(2,window.devicePixelRatio||1)*UIZ))}
function mmMark(Z,k){if(Z.seen[k])return false;Z.seen[k]=1;Z.count++;
  const g=Z.mg,r=MM_MS*0.95;g.fillStyle='#fff';g.beginPath();g.arc((k%Z.w+.5)*MM_MS,(((k/Z.w)|0)+.5)*MM_MS,r,0,7);g.fill();
  Z.compDirty=true;return true}
// The ground drawn at s pixels a tile (cached per size): flat colours, trees and water as rounded masses
// (one circle per tile, so neighbours merge and edges are round), roads as clean lines between road tiles.
function mmGround(Z,s){
  if(Z.ground[s])return Z.ground[s];
  const w=Z.w,h=Z.h,K=Z.kind,P=Z.pal,c=document.createElement('canvas');c.width=w*s;c.height=h*s;const g=c.getContext('2d');
  const at=(x,y)=>x<0||y<0||x>=w||y>=h?'':K[y*w+x];
  g.fillStyle=P.grass;g.fillRect(0,0,c.width,c.height);
  const round=(kind,col,r)=>{g.fillStyle=col;for(let y=0;y<h;y++)for(let x=0;x<w;x++)if(at(x,y)===kind){g.beginPath();g.arc((x+.5)*s,(y+.5)*s,s*r,0,7);g.fill()}};
  round('tree',P.tree,0.72);round('water',P.water,0.72);
  g.strokeStyle=g.fillStyle=P.path;g.lineCap='round';g.lineWidth=Math.max(1.5,s*0.5);
  for(let y=0;y<h;y++)for(let x=0;x<w;x++){if(at(x,y)!=='path')continue;
    g.beginPath();g.arc((x+.5)*s,(y+.5)*s,g.lineWidth/2,0,7);g.fill();
    [[1,0],[0,1],[1,1],[-1,1]].forEach(([dx,dy])=>{if(at(x+dx,y+dy)!=='path')return;
      if(dx&&dy&&(at(x+dx,y)==='path'||at(x,y+dy)==='path'))return; // a corner already joins them
      g.beginPath();g.moveTo((x+.5)*s,(y+.5)*s);g.lineTo((x+dx+.5)*s,(y+dy+.5)*s);g.stroke()});
    // wide roads: fill between four road centres so there's no hole in the middle
    if(at(x+1,y)==='path'&&at(x,y+1)==='path'&&at(x+1,y+1)==='path')g.fillRect((x+.5)*s,(y+.5)*s,s,s)}
  for(let i=0;i<w*h;i++){const k=K[i];if(k==='wall'||k==='door'||k==='rock'){g.fillStyle=P[k==='door'?'wall':k];g.fillRect((i%w)*s,((i/w)|0)*s,s,s)}}
  return Z.ground[s]=c;
}
// What you've seen of the ground, at s pixels a tile, with a soft fog edge (the mask is scaled up smoothly).
function mmPicture(Z,s,into){
  const c=into||document.createElement('canvas');c.width=Z.w*s;c.height=Z.h*s;const g=c.getContext('2d');
  g.clearRect(0,0,c.width,c.height);g.drawImage(mmGround(Z,s),0,0);
  g.globalCompositeOperation='destination-in';g.imageSmoothingEnabled=true;
  g.filter='blur('+Math.max(1,s*0.35)+'px)';g.drawImage(Z.m,0,0,c.width,c.height);g.filter='none';
  g.globalCompositeOperation='destination-over';g.fillStyle=MM_FOG;g.fillRect(0,0,c.width,c.height);
  g.globalCompositeOperation='source-over';return c;
}
function mmSave(){
  const out={};for(const id in mmSaved)out[id]=mmSaved[id];
  for(const id in MM.z){const Z=MM.z[id];let s='';for(let i=0;i<Z.w*Z.h;i+=4){let v=0;for(let j=0;j<4;j++)if(Z.seen[i+j])v|=8>>j;s+=v.toString(16)}out[Z.key||id]=s.replace(/0+$/,'')}
  store.set(KEY('explored'),out);MM.dirty=false;
}

/* ---------- Revealing (called with the HUD, 10 times a second) ---------- */
function mmReveal(){
  if(!MM_ZONES[zoneId]||simState.busy)return;
  const Z=mmZone(zoneId),R=MM_SEE[zoneId],px=Math.floor(player.x/T),py=Math.floor(player.y/T);
  for(let y=py-R;y<=py+R;y++)for(let x=px-R;x<=px+R;x++){
    if(x<0||y<0||x>=Z.w||y>=Z.h||(x-px)*(x-px)+(y-py)*(y-py)>R*R+R)continue;
    if(mmMark(Z,y*Z.w+x))MM.dirty=true;
  }
  Z.pins.forEach(p=>{if(!p.found&&Z.seen[p.y*Z.w+p.x]){p.found=true;log('Added to your map: '+p.name+'.','#9fd8c0')}});
  MM.saveT+=0.1;if(MM.dirty&&MM.saveT>3){MM.saveT=0;mmSave()} // save at most every few seconds
}

/* ---------- Drawing the minimap ---------- */
// Map pins (v0.61, UI 20): small pictures of what the place is (5 x 5, black outline), not code shapes to learn.
// '#' = colour, 'o' = dark inside (the door's opening, the skull's eyes).
const MM_ICON={
  exit:  ['#....','###..','#####','###..','#....'],   // pointer, turned to point out of the area
  town:  ['..#..','.###.','#####','##o##','##o##'],   // house with a door
  door:  ['.###.','#ooo#','#ooo#','#ooo#','#ooo#'],   // arch: a way down (cave, crypt, sinkhole)
  fire:  ['..#..','.##..','.###.','#####','.###.'],   // flame: campfire
  skull: ['.###.','#####','#o#o#','.###.','.#.#.'],   // named
  chest: ['#####','#ooo#','#####','##o##','#####'],  // hidden chest
  mark:  ['..#..','.###.','##o##','.###.','..#..'],  // marker (a quest goal later): a diamond
  soul:  ['.###.','#o#o#','#####','#####','#.#.#']};  // another player's soul (teammate jump, js/net.js jumpSoulPins): a little ghost
const MM_ICOL={exit:'#7dffa6',town:'#e8e2d0',door:'#c8a0ff',fire:'#ffb347',skull:'#ff6b6b',chest:'#ffd27a',mark:'#ffe14d',soul:'#b0d8ff'};
// Pin size (v0.61.1, owner): Small (default), Medium or Large, picked on the map's corner or in Settings → Display.
const MM_PINS={S:1,M:1.5,L:2},mmPinMul=()=>MM_PINS[settings.pins]||1;
const MM_WHAT={exit:'Way out',town:'Way out',door:'Way down',fire:'Rest spot',skull:'Named',chest:'Hidden chest',mark:'Marker',soul:'Soul of a player with you'};
function mmIconOf(p){if(p.soul)return'soul';if(p.mark)return'mark';if(p.name==='Hidden chest')return'chest';if(/^Town/.test(p.name))return'town';
  return{exit:'exit',dun:'door',camp:'fire',boss:'skull'}[p.k]||'fire'}
function mmIcon(g,cx,cy,name,u,rot,col){ // col: optional colour (markers bring their own)
  const G=MM_ICON[name],N=G.length,on=[],hole=[];
  const at=(x,y)=>{let X=x,Y=y;for(let r=0;r<(rot||0);r++){const t=X;X=N-1-Y;Y=t}return[X,Y]}; // turn a quarter at a time
  const x0=Math.round(cx-N/2*u),y0=Math.round(cy-N/2*u);
  for(let y=0;y<N;y++)for(let x=0;x<N;x++){const ch=G[y][x];if(ch==='#')on.push(at(x,y));else if(ch==='o')hole.push(at(x,y))}
  g.fillStyle='#000';on.concat(hole).forEach(([X,Y])=>g.fillRect(x0+(X-1)*u,y0+(Y-1)*u,3*u,3*u)); // outline first
  g.fillStyle=col||MM_ICOL[name];on.forEach(([X,Y])=>g.fillRect(x0+X*u,y0+Y*u,u,u));
  g.fillStyle='#141418';hole.forEach(([X,Y])=>g.fillRect(x0+X*u,y0+Y*u,u,u));
}
/* ---------- Markers (hook for quests, Nov 29) ----------
   A plain list of spots to point at: {area, x, y, label, col}. area = the zone id (cross, tunnel, gy, crypt, wolf,
   chapel, d1, d2, town), x / y in tiles, col optional. Shown on the minimap (with an arrow on the rim when it's off
   the edge) and on the full map. Empty for now: quests will fill it later. Not saved: quests will rebuild it. */
const mapMarks=[];
// Markers in one area, shaped like pins so the same drawing and tap code handles them.
const mmMarksIn=id=>mapMarks.filter(m=>m.area===id).map(m=>({x:m.x,y:m.y,name:m.label||'Marker',col:m.col,mark:true,found:true})).concat(jumpSoulPins(id),mySoulPins(id)); // + other players' souls (js/net.js), then your own on top
// Your own souls (owner's UI picks, Dec 13): where you fell, so you can walk back for the XP. Off the minimap's edge, an arrow points there.
const mySoulPins=id=>soul.list.filter(s=>s.z===id).map(s=>({x:Math.floor(s.x/T),y:Math.floor(s.y/T),name:'Your soul',soul:true,mine:true,mark:true,found:true,col:'#f2fbff'}))
// Which way an exit points: toward the nearest edge of the area (exits sit on or near an edge).
function mmExitRot(Z,p){const d=[Z.w-1-p.x,Z.h-1-p.y,p.x,p.y];return d.indexOf(Math.min(...d))}
const mmEl=$('mm'),mmg=mmEl.getContext('2d');
function drawMinimap(){
  mapLive();
  const show=settings.minimap&&MM_ZONES[zoneId];
  mmEl.style.display=show?'block':'none';if(!show)return;
  const Z=mmZone(zoneId),dpr=Math.min(2,window.devicePixelRatio||1)*UIZ,W=mmEl.clientWidth||112,H=mmEl.clientHeight||112;
  if(mmEl.width!==Math.round(W*dpr)){mmEl.width=Math.round(W*dpr);mmEl.height=Math.round(H*dpr)}
  const strip=Math.round(16*dpr);                       // the area's name sits in a dark strip along the bottom
  const s=Math.round(MM_TILE*dpr),cxp=mmEl.width/2,cyp=(mmEl.height-strip)/2,ptx=player.x/T,pty=player.y/T,u=Math.max(1,Math.round(dpr));
  // Rebuild the picture only when something new was revealed (a few times a second while exploring, never when not).
  if(Z.compDirty||!Z.comp||Z.comp.width!==Z.w*s){Z.comp=mmPicture(Z,s,Z.comp);Z.compDirty=false}
  mmg.imageSmoothingEnabled=false;mmg.fillStyle=MM_FOG;mmg.fillRect(0,0,mmEl.width,mmEl.height);
  mmg.drawImage(Z.comp,Math.round(cxp-ptx*s),Math.round(cyp-pty*s));
  // Pins for places you've found. Ways out off the edge get a small arrow on the rim, so you know which way to head.
  const pad=5*dpr,bot=mmEl.height-strip,pu=Math.max(1,Math.round(dpr*mmPinMul()));
  Z.pins.concat(mmMarksIn(zoneId)).forEach(p=>{if(!mmShown(p))return;
    const x=cxp+(p.x+0.5-ptx)*s,y=cyp+(p.y+0.5-pty)*s,ic=mmIconOf(p);
    if(x>pad&&y>pad&&x<mmEl.width-pad&&y<bot-pad){mmIcon(mmg,x,y,ic,pu,ic==='exit'?mmExitRot(Z,p):0,p.col);return}
    if(p.k!=='exit'&&p.k!=='dun'&&!p.mark)return; // only ways out and markers point from the rim
    mmRim(mmg,cxp,cyp,cxp-pad,cyp-pad,x,y,3*dpr,p.col||MM_ICOL[ic]);
  });
  mmPeers(mmg,p=>[cxp+(p.x/T-ptx)*s,cyp+(p.y/T-pty)*s],pu,(x,y)=>x>pad&&y>pad&&x<mmEl.width-pad&&y<bot-pad);
  mmYou(mmg,cxp,cyp,pu);
  // Name strip.
  mmg.fillStyle='rgba(17,17,21,.95)';mmg.fillRect(0,bot,mmEl.width,strip);mmg.fillStyle='#45454c';mmg.fillRect(0,bot,mmEl.width,dpr);
  mmg.fillStyle='#cfcabd';mmg.font=(10.5*dpr)+'px system-ui,-apple-system,Roboto,sans-serif';mmg.textAlign='center';mmg.textBaseline='middle';
  mmg.fillText(Z.name.length>16?Z.name.slice(0,15)+'…':Z.name,mmEl.width/2,bot+strip/2+dpr*0.5);
}
// You (v0.61.3, owner: "smaller, like a mouse pointer, less chunky"): a slim white pointer with a thin black edge,
// like a map app's navigation arrow, turned to the exact way you're heading. Drawn as a clean shape, not blocky
// pixels: at this size 8-way pixel arrows came out lumpy on the diagonals. u = the pins' pixel size (follows S / M / L).
// Teammates (PT3.13, owner Dec 13): a sky-blue dot per other player in your area (the ally ring's colour), minimap and
// full map; off the edge they're left out (only ways out point from the rim). Nothing in solo play.
function mmPeers(g,at,u,inView){if(typeof peersHere!=='function')return;
  peersHere().forEach(p=>{const [x,y]=at(p);if(!inView(x,y))return;const r=Math.max(2,1.8*u);
    g.beginPath();g.arc(Math.round(x),Math.round(y),r,0,Math.PI*2);g.fillStyle='#000';g.fill();
    g.beginPath();g.arc(Math.round(x),Math.round(y),r-Math.max(1,u*0.5),0,Math.PI*2);g.fillStyle='#7fd0ff';g.fill()})}
function mmYou(g,x,y,u){
  const fa=Math.atan2(player.fy||0,player.fx||(player.fy?0:1)),L=3.6*u,W=2.6*u;
  g.save();g.translate(Math.round(x),Math.round(y));g.rotate(fa);
  g.beginPath();g.moveTo(L,0);g.lineTo(-L*0.75,-W);g.lineTo(-L*0.3,0);g.lineTo(-L*0.75,W);g.closePath();
  g.lineJoin='miter';g.lineWidth=Math.max(1.5,u*0.9);g.strokeStyle='#000';g.stroke();
  g.fillStyle='#fff';g.fill();g.restore();
}
function mmArrow(x,y,a,r,col,g){g=g||mmg;
  g.save();g.translate(x,y);g.rotate(a);g.fillStyle='#000';g.beginPath();g.moveTo(r+1,0);g.lineTo(-r-1,-r-1);g.lineTo(-r-1,r+1);g.fill();
  g.fillStyle=col;g.beginPath();g.moveTo(r,0);g.lineTo(-r,-r);g.lineTo(-r,r);g.fill();g.restore();
}
// An arrow on the rim of a box (centre cx,cy; half sizes hw,hh) pointing at x,y, which is off the edge.
function mmRim(g,cx,cy,hw,hh,x,y,r,col){
  const a=Math.atan2(y-cy,x-cx),d=Math.min(hw/Math.abs(Math.cos(a)||1e-6),hh/Math.abs(Math.sin(a)||1e-6));
  mmArrow(cx+Math.cos(a)*d,cy+Math.sin(a)*d,a,r,col,g);
}

/* ---------- Full map screen (tap the minimap) ---------- */
// v0.61 (UI 20 option B): pins only, no numbers or list; tap a pin and a strip under the map says what it is,
// how far and which way. "% explored" sits in the title bar, zoom on the map's corner.
// Nov 29 (better map): the map is a window you move around. Drag with one finger (or the mouse) to pan, pinch or
// +/- to zoom (around your fingers), tabs along the top show any other area or floor you've explored, and Here
// snaps back to you. It opens centred on you.
let mapSel=null;
// mapV: what the map screen is looking at. id = which area (layer), cx/cy = the tile at the middle of the window,
// centre = put you in the middle on the next draw (set when it opens, or by Here).
const mapV={id:null,cx:0,cy:0,centre:true,lastZone:null};
// Zoom, as times the "whole area fits" size: anything between the first and last step (MAP1). The buttons ease to the next step.
const MAPZ_STEPS=[0.75,1,1.5,2,3,4,6,9];let MAPZ=1;const MAPZ_MAX=MAPZ_STEPS[MAPZ_STEPS.length-1],mapzFit=z=>Math.max(MAPZ_STEPS[0],Math.min(MAPZ_MAX,z));
// Tab names for each area, in the order they sit along the row (roughly the order you meet them).
const MAP_TABS={cross:'Crossroads',town:'Town 1',tunnel:'Rat Tunnel',gy:'Graveyard',crypt:'Crypt',wolf:'Wolfwood',chapel:'Chapel',d1:'Dungeon F1',d2:'Dungeon F2',over:'Old Zone',dun:'Old crypt'};
// Has this area got anything explored? Checks the saved bits first, so areas you haven't opened aren't built for nothing.
function mapExplored(id){
  if(MM.z[id])return MM.z[id].count>0;
  for(const k in mmSaved)if((k===id||k.indexOf(id+'@')===0)&&mmSaved[k])return true;
  return false;
}
function mapLayers(){const out=Object.keys(MAP_TABS).filter(id=>MM_ZONES[id]&&(id===zoneId||(mapExplored(id)&&mmZone(id)&&mmZone(id).count>0)));
  for(const id in MM_ZONES)if(out.indexOf(id)<0&&(id===zoneId||(MM.z[id]&&MM.z[id].count>0)))out.push(id); // a new area with no tab name yet
  return out}
// Sizes for the current view: canvas size, device pixels a tile (S), and the size the picture is built at (P).
// Big zooms blow up a capped picture, so a phone never makes a huge canvas.
function mapGeom(){
  const Z=mmZone(mapV.id),cv2=$('mapcv'),box=cv2.parentNode,dpr=Math.min(2,window.devicePixelRatio||1);
  const cw=Math.max(100,box.clientWidth||300),ch=Math.max(100,box.clientHeight||300);
  const fitS=Math.max(1,Math.floor(Math.min(cw/Z.w,ch/Z.h)*dpr)),cap=Math.max(1,Math.floor(2048/Math.max(Z.w,Z.h)));
  const S=Math.max(1,Math.round(fitS*MAPZ)),P=Math.min(S,cap);
  return{Z,cv2,box,dpr,cw,ch,W:Math.round(cw*dpr),H:Math.round(ch*dpr),S,P}
}
// Keep the window over the area: a whole area that fits stays fully on screen; a zoomed one can't drift far off its edge.
function mapClamp(G){const M=2; // tiles you can drag past the edge (so pins on the edge clear the buttons)
  const cl=(v,size,view)=>{const h=view/2/G.S;let lo=h-M,hi=size-h+M;if(lo>hi){lo=size-h;hi=h}return Math.max(Math.min(lo,hi),Math.min(Math.max(lo,hi),v))};
  mapV.cx=cl(mapV.cx,G.Z.w,G.W);mapV.cy=cl(mapV.cy,G.Z.h,G.H)}
// Middle of what you've explored in an area (where a layer opens when it isn't yours).
function mapMiddle(Z){let x0=Z.w,y0=Z.h,x1=0,y1=0;for(let i=0;i<Z.w*Z.h;i++)if(Z.seen[i]){const x=i%Z.w,y=(i/Z.w)|0;if(x<x0)x0=x;if(x>x1)x1=x;if(y<y0)y0=y;if(y>y1)y1=y}
  return x1<x0?{x:Z.w/2,y:Z.h/2}:{x:(x0+x1+1)/2,y:(y0+y1+1)/2}}
function renderMapScreen(){
  // Walked into a new area with the map open on the old one: follow you.
  if(mapV.lastZone&&mapV.lastZone!==zoneId&&mapV.id===mapV.lastZone){mapV.id=zoneId;mapV.centre=true}
  mapV.lastZone=zoneId;
  if(!mapV.id||!MM_ZONES[mapV.id])mapV.id=zoneId;
  const Z=mmZone(mapV.id);if(!Z)return;const here=mapV.id===zoneId;
  const pins=Z.pins.filter(mmShown).concat(mmMarksIn(mapV.id));
  if(mapSel&&!pins.some(p=>p.name===mapSel.name&&p.x===mapSel.x&&p.y===mapSel.y))mapSel=null;
  mapHTML($('mapname'),Z.name+' <span class="mpct">'+Math.round(100*Z.count/(Z.w*Z.h))+'% explored</span>');
  mapTabs();
  const G=mapGeom(),{cv2,dpr,W,H,S,P}=G;
  if(cv2.width!==W||cv2.height!==H){cv2.width=W;cv2.height=H}
  if(mapV.centre){if(here){mapV.cx=player.x/T;mapV.cy=player.y/T}else{const m=mapMiddle(Z);mapV.cx=m.x;mapV.cy=m.y}mapV.centre=false}
  mapClamp(G);mapV.S=S;
  // The explored picture, rebuilt only when the size changes or something new was revealed.
  // While you pinch, drag or the zoom eases, the last picture is stretched instead: redrawing it every frame is what stuttered.
  if(!Z.big||(!mapBusy()&&(Z.big.P!==P||Z.big.n!==Z.count))){Z.big={P:P,n:Z.count,c:mmPicture(Z,P,Z.big&&Z.big.c)};
    const keep=Math.round(MM_TILE*dpr);for(const k in Z.ground)if(+k!==P&&+k!==keep)delete Z.ground[k]} // don't hoard big ground pictures
  const g=cv2.getContext('2d'),ox=Math.round(W/2-mapV.cx*S),oy=Math.round(H/2-mapV.cy*S);
  g.imageSmoothingEnabled=false;g.fillStyle=MM_FOG;g.fillRect(0,0,W,H);
  g.imageSmoothingEnabled=Z.big.P!==S;g.drawImage(Z.big.c,ox,oy,Z.w*S,Z.h*S);g.imageSmoothingEnabled=false;
  const u=Math.max(1,Math.round(dpr*Math.min(2,1+MAPZ*0.5)*mmPinMul()));mmPinBtn();
  const cl=(v,a,b)=>Math.max(a,Math.min(b,v)),m=5*u,pad=6*dpr,inView=(x,y)=>x>-m&&y>-m&&x<W+m&&y<H+m;
  pins.forEach(p=>{const ic=mmIconOf(p);
    const px=ox+cl((p.x+.5)*S,m,Z.w*S-m),py=oy+cl((p.y+.5)*S,m,Z.h*S-m); // exits sit on the edge: keep the whole pin inside the area
    p.sx=px/dpr;p.sy=py/dpr;
    if(!inView(px,py)){p.sx=null;if(p.mark)mmRim(g,W/2,H/2,W/2-pad,H/2-pad,px,py,4*dpr,p.col||MM_ICOL.mark);return} // markers point from the rim
    if(mapSel&&p.name===mapSel.name&&p.x===mapSel.x&&p.y===mapSel.y){g.strokeStyle='#ffd27a';g.lineWidth=1.5*dpr;g.beginPath();g.arc(px,py,5*u,0,7);g.stroke()}
    mmIcon(g,px,py,ic,u,ic==='exit'?mmExitRot(Z,p):0,p.col)});
  mapV.pins=pins;
  // You, only on your own area (the same marker as the minimap, at the pins' size, on top); off screen, a white rim arrow.
  if(here){mmPeers(g,p=>[ox+p.x/T*S,oy+p.y/T*S],u,inView);const x=ox+player.x/T*S,y=oy+player.y/T*S;if(inView(x,y))mmYou(g,x,y,u);else mmRim(g,W/2,H/2,W/2-pad,H/2-pad,x,y,4*dpr,'#fff')}
  $('mapzl').textContent=MAPZ.toFixed(1)+'x';
  const leg=$('maplegend');
  if(!mapSel){mapHTML(leg,'<div class="mtip">'+(here?'':'You are not in this area. Tap Here to go back. ')+(pins.length?'Tap a pin to see what it is. '+pins.filter(p=>p.found).length+' found.':'No places found yet. Walk around to fill in the map.')+'</div>');return}
  const p=mapSel,ic=mmIconOf(p);let sub=p.mine?'Walk here to take your XP back':MM_WHAT[ic];
  if(here){const dx=p.x+.5-player.x/T,dy=p.y+.5-player.y/T,dist=Math.round(Math.hypot(dx,dy));
    const dir=['east','south-east','south','south-west','west','north-west','north','north-east'][(Math.round(Math.atan2(dy,dx)/(Math.PI/4))+8)%8];
    sub+=' · '+(dist<2?'right here':dist+' tiles '+dir)}else sub+=' · '+(ic==='exit'?MM_WAY[mmExitRot(Z,p)]+' side of ':'in ')+Z.name;
  const to=mapLeadsTo(p); // a way out: where it goes, and how hard it is there for you
  const now=mapHTML(leg,'<div class="msel"><canvas id="mselic" width="'+(9*dpr)+'" height="'+(9*dpr)+'" style="width:18px;height:18px;image-rendering:pixelated"></canvas>'+
    '<div><div class="mselname">'+(to?to.name:p.name)+(to?' <span class="msellv" style="color:'+to.col+'">'+to.lv+'</span>':'')+'</div><div class="mselsub">'+sub+'</div></div></div>');
  if(now)mmIcon($('mselic').getContext('2d'),4.5*dpr,4.5*dpr,ic,dpr,ic==='exit'?mmExitRot(Z,p):0,p.col);
}
const MM_WAY=['east','south','west','north'];
const mapHTML=(el,h)=>{if(el._h===h)return false;el._h=h;el.innerHTML=h;return true}; // only when it changed: this runs every frame of a drag
// Where a way out or a door leads: the area's name and its levels, coloured like a monster's name against your level.
function mapLeadsTo(p){const M=p.to&&MAPS[p.to];if(!M)return null;const L=M.levels;
  if(!L)return{name:M.name,lv:'Safe',col:'#9fd8c0'};
  return{name:M.name,lv:'Lv '+L[0]+(L[1]>L[0]?'–'+L[1]:''),col:con(Math.max(L[0],Math.min(L[1],player.lvl)))}}
// The row of layer tabs: Here first (snaps to you), then every area you've explored. Rebuilt only when it changes,
// so a tab never vanishes under your finger.
function mapTabs(){const ids=mapLayers(),el=$('maplayers'),key=ids.join(',')+'|'+mapV.id+'|'+zoneId;
  if(el.dataset.k===key)return;el.dataset.k=key;
  el.innerHTML='<button data-here="1" class="mhere">Here</button>'+ids.map(id=>'<button data-layer="'+id+'"'+(id===mapV.id?' class="on"':'')+'>'+(MAP_TABS[id]||mmZone(id).name)+(id===zoneId?' •':'')+'</button>').join('');
  const on=el.querySelector('.on');if(on&&on.scrollIntoView)on.scrollIntoView({block:'nearest',inline:'nearest'});
}
$('maplayers').addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;
  if(b.dataset.here){mapV.id=zoneId;mapV.centre=true}else if(b.dataset.layer&&b.dataset.layer!==mapV.id){mapV.id=b.dataset.layer;mapV.centre=true}
  mapSel=null;renderMapScreen()});
// The pin size button on the map's corner shows a house pin at the size you have, plus S / M / L; a tap goes to the next size.
function mmPinBtn(){const c=$('mappinsic'),dpr=Math.min(2,window.devicePixelRatio||1),n=Math.round(14*dpr);if(c.width!==n){c.width=c.height=n;c.style.width=c.style.height='14px'}
  if(c.dataset.p===(settings.pins||'S'))return;c.dataset.p=settings.pins||'S';
  const g=c.getContext('2d');g.clearRect(0,0,n,n);mmIcon(g,n/2,n/2,'town',Math.max(1,Math.round(dpr*({S:.5,M:1,L:1.5}[settings.pins]||.5))),0);$('mappinsl').textContent=settings.pins||'S'}
$('mappins').addEventListener('click',()=>{settings.pins={S:'M',M:'L',L:'S'}[settings.pins]||'M';saveSettings();renderMapScreen()});
// Zoom to the next step, easing there. (fx,fy) = the point to zoom around, in CSS pixels on the map; left out = the middle.
let mapEase=null;const mapBusy=()=>!!mapEase||mapPtr.pts.size>0||mapPtr.glide;
function mapZoom(d,fx,fy){const at=mapEase?mapEase.to:MAPZ,n=d>0?MAPZ_STEPS.find(z=>z>at*1.02):[...MAPZ_STEPS].reverse().find(z=>z<at/1.02);if(n)mapEaseTo(n,fx,fy)}
function mapEaseTo(n,fx,fy){mapPtr.glide=0;const run=!!mapEase;mapEase={from:MAPZ,to:mapzFit(n),t0:performance.now(),fx,fy};if(run)return;
  const step=()=>{const E=mapEase;if(!E)return;const k=Math.min(1,(performance.now()-E.t0)/180),e=1-(1-k)*(1-k);
    if(k>=1)mapEase=null;mapZoomTo(E.from*Math.pow(E.to/E.from,e),E.fx,E.fy);if(k<1)requestAnimationFrame(step)};requestAnimationFrame(step)}
function mapZoomTo(n,fx,fy){const G0=mapGeom();if(fx==null){fx=G0.cw/2;fy=G0.ch/2}
  const tx=mapV.cx+(fx*G0.dpr-G0.W/2)/G0.S,ty=mapV.cy+(fy*G0.dpr-G0.H/2)/G0.S; // the tile under the point...
  MAPZ=n;const G=mapGeom();mapV.cx=tx-(fx*G.dpr-G.W/2)/G.S;mapV.cy=ty-(fy*G.dpr-G.H/2)/G.S; // ...stays under it
  renderMapScreen()}
// The buttons zoom toward the pin you picked, or you, when that's on screen (the middle is often just unexplored dark).
function mapZoomBtn(d){const G=mapGeom(),q=mapSel?[mapSel.x+.5,mapSel.y+.5]:mapV.id===zoneId?[player.x/T,player.y/T]:null;
  if(q){const x=((q[0]-mapV.cx)*G.S+G.W/2)/G.dpr,y=((q[1]-mapV.cy)*G.S+G.H/2)/G.dpr;if(x>=0&&y>=0&&x<=G.cw&&y<=G.ch){mapZoom(d,x,y);return}}
  mapZoom(d)}
$('mapzin').addEventListener('click',()=>mapZoomBtn(1));$('mapzout').addEventListener('click',()=>mapZoomBtn(-1));
// Touch and mouse on the map: one finger drags, two fingers pinch (zoom around the middle of your fingers, and the
// map follows them as they move), a short tap picks a pin. Pointer events cover fingers and the mouse alike.
const mapPtr={pts:new Map(),drag:null,pinch:null,raf:0,glide:0};
(()=>{const cv2=$('mapcv'),P=mapPtr;
  const rel=e=>{const r=cv2.getBoundingClientRect();return{x:e.clientX-r.left,y:e.clientY-r.top}};
  const draw=()=>{if(!P.raf)P.raf=requestAnimationFrame(()=>{P.raf=0;renderMapScreen()})}; // at most one redraw a frame
  const two=()=>{const a=[...P.pts.values()];return{d:Math.hypot(a[0].x-a[1].x,a[0].y-a[1].y)||1,x:(a[0].x+a[1].x)/2,y:(a[0].y+a[1].y)/2}};
  const startDrag=q=>{P.drag={x:q.x,y:q.y,cx:mapV.cx,cy:mapV.cy,moved:false}};
  cv2.addEventListener('pointerdown',e=>{e.preventDefault();try{cv2.setPointerCapture(e.pointerId)}catch(_){}
    mapEase=null;P.glide=0;P.vx=P.vy=0;P.pts.set(e.pointerId,rel(e));
    if(P.pts.size===1){startDrag(rel(e));P.tap=true}
    else if(P.pts.size===2){const t=two(),G=mapGeom();P.tap=false;P.drag=null;
      P.pinch={d0:t.d,z0:MAPZ,tx:mapV.cx+(t.x*G.dpr-G.W/2)/G.S,ty:mapV.cy+(t.y*G.dpr-G.H/2)/G.S}}}); // the tile between your fingers
  cv2.addEventListener('pointermove',e=>{if(!P.pts.has(e.pointerId))return;const q=rel(e);P.pts.set(e.pointerId,q);
    if(P.pinch&&P.pts.size>=2){const t=two(),Pn=P.pinch;
      MAPZ=mapzFit(Pn.z0*t.d/Pn.d0);const G=mapGeom();mapV.cx=Pn.tx-(t.x*G.dpr-G.W/2)/G.S;mapV.cy=Pn.ty-(t.y*G.dpr-G.H/2)/G.S;draw();return}
    const D=P.drag;if(!D)return;const dx=q.x-D.x,dy=q.y-D.y;
    if(!D.moved){if(Math.hypot(dx,dy)>8){D.moved=true;P.tap=false;D.x=D.px=q.x;D.y=D.py=q.y;D.pt=e.timeStamp}return} // start from here, so the map doesn't jump those 8 pixels
    const dt=Math.max(1,e.timeStamp-D.pt);P.vx=P.vx*0.6+(q.x-D.px)/dt*0.4;P.vy=P.vy*0.6+(q.y-D.py)/dt*0.4;D.px=q.x;D.py=q.y;D.pt=e.timeStamp;
    const G=mapGeom();mapV.cx=D.cx-dx*G.dpr/G.S;mapV.cy=D.cy-dy*G.dpr/G.S;
    mapClamp(G);D.cx=mapV.cx+dx*G.dpr/G.S;D.cy=mapV.cy+dy*G.dpr/G.S; // dragging past the edge doesn't wind up
    draw()});
  const up=e=>{if(!P.pts.has(e.pointerId))return;const q=rel(e);P.pts.delete(e.pointerId);
    if(P.tap&&e.type==='pointerup'&&!P.pts.size)mapTap(q.x,q.y);
    if(P.pts.size<2)P.pinch=null;
    if(P.pts.size===1){startDrag([...P.pts.values()][0]);const D=P.drag;D.moved=true;D.px=D.x;D.py=D.y;D.pt=e.timeStamp} // one finger left after a pinch keeps dragging, never taps
    if(!P.pts.size){const D=P.drag;P.drag=null;P.tap=false;
      if(D&&D.moved&&e.type==='pointerup'&&e.timeStamp-D.pt<60&&Math.hypot(P.vx,P.vy)>0.15)glide();else draw()}}; // draw: the sharp picture, now nothing moves
  // A flick carries on a little and slows down (about a third of a second).
  const glide=()=>{const id=P.glide=performance.now();let last=id;
    const step=()=>{if(P.glide!==id)return;const n=performance.now(),dt=Math.min(40,n-last);last=n;const G=mapGeom();
      mapV.cx-=P.vx*dt*G.dpr/G.S;mapV.cy-=P.vy*dt*G.dpr/G.S;const f=Math.exp(-dt/90);P.vx*=f;P.vy*=f;
      if(Math.hypot(P.vx,P.vy)<0.03)P.glide=0;renderMapScreen();if(P.glide)requestAnimationFrame(step)};requestAnimationFrame(step)};
  cv2.addEventListener('pointerup',up);cv2.addEventListener('pointercancel',up);
  // Mouse wheel on desktop: zoom a step around the cursor.
  cv2.addEventListener('wheel',e=>{e.preventDefault();const q=rel(e);mapZoom(e.deltaY<0?1:-1,q.x,q.y)},{passive:false});
})();
// Tap a pin: select the nearest pin within reach, or clear the selection.
function mapTap(mx,my){let best=null,bd=22;(mapV.pins||[]).forEach(p=>{if(p.sx==null)return;const q=Math.hypot(p.sx-mx,p.sy-my);if(q<bd){bd=q;best=p}});
  mapSel=best&&mapSel&&best.name===mapSel.name&&best.x===mapSel.x&&best.y===mapSel.y?null:best;renderMapScreen()}
// Keep the open map live (you move, the world never pauses): redraw a few times a second, but not mid-drag.
let mapLiveT=0;
function mapLive(){if(!$('mapUI').classList.contains('show')||mapPtr.pts.size)return;if(++mapLiveT%3)return;renderMapScreen()}
function openMapScreen(){mapSel=null;mapEase=null;mapPtr.glide=0;mapV.id=zoneId;mapV.centre=true;openModal('mapUI');renderMapScreen()} // opens on your area, centred on you (also the M key)
// MAP1 (owner, Dec 14): it used to open on the press, so letting go landed on the map's X (it sits right over the minimap)
// and closed it again. Now it opens when you let go, and the X ignores the first 0.4 s in case that same tap still reaches it.
let mmPress=null,mapOpenT=-1e9;
mmEl.addEventListener('pointerdown',e=>{e.preventDefault();e.stopPropagation();if(!arranging)mmPress=e.pointerId});
mmEl.addEventListener('pointerup',e=>{e.preventDefault();e.stopPropagation();if(mmPress!==e.pointerId)return;mmPress=null;
  const r=mmEl.getBoundingClientRect();if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)return; // slid off: changed your mind
  mapOpenT=performance.now();openMapScreen()});
mmEl.addEventListener('pointercancel',()=>{mmPress=null});
mmEl.addEventListener('contextmenu',e=>e.preventDefault()); // a long press must not open the browser's menu instead
$('mapUI').addEventListener('click',e=>{if(performance.now()-mapOpenT<400){e.preventDefault();e.stopPropagation()}},true);
document.addEventListener('visibilitychange',()=>{if(document.hidden&&MM.dirty)mmSave()}); // save the map when the app goes to the background
