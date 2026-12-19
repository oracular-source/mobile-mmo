// Pathing: mobs, pets and guards (v0.43) and your tap-to-walk (v0.78) find their way around trees, walls, fences and water.
'use strict';
// How it works (research in docs/research/pathing.md): a "distance map", the Dijkstra map from the roguelike Brogue and the
// flow fields of Fieldrunners 2 and Supreme Commander 2. One breadth-first pass from the goal tile writes how many steps
// every walkable tile is from it; a mob then just walks "downhill". One map serves every mob heading for the same tile,
// so the cost doesn't grow with the number of mobs, and maps are cached until the goal moves to another tile.
// When nothing blocks the straight line, things walk straight (smoothest, and the same feel as before);
// the map only takes over when something is in the way.
const PATH_FAR=0xffff,PATH_CACHE=24,PATH_LOOK=4; // PATH_LOOK: how many tiles ahead a mob looks to cut corners smoothly
const PATH_DIRS=[[1,0],[-1,0],[0,1],[0,-1],[1,1],[1,-1],[-1,1],[-1,-1]];
let pathMapRef=null,pathFree=null,pathFields=new Map(),walkGrids=new Map(); // 'x,y' -> Uint16Array, least recently used first

// Rebuilt once per area: which tiles can be walked on (same rule as blocked()).
function pathReset(){pathStamp++;pathMapRef=map;pathFields=new Map();walkGrids=new Map(); /* new, not cleared: an area you left may still hold the old ones (NEW1) */ pathFree=new Uint8Array(MW*MH);
  for(let y=0;y<MH;y++)pathFreeRow(pathFree,y)}
function pathFreeRow(F,y){for(let x=0;x<MW;x++)F[y*MW+x]=blocked(x*T+8,y*T+8)||map[y][x]===2?0:1} // a water tile stays off the path map even if its middle is drawn as bank (HB1)
let pathStamp=0; // NEW1: counts resets, so a walk map built in slices is thrown away if the area changed under it (a door, a seal)
// NEW1 (owner, Dec 18: a 117-567 ms freeze walking into the crossroads): each outdoor area keeps its own walking maps while you're
// away (A._paths, the same set js/past.js lends its monsters past a border), so crossing back doesn't rebuild them on the spot.
// Dungeon floors (instances) and an area whose walls changed while you were in it (A.pathDirty, the chapel's bar) start fresh as before.
function pathPark(A){if(A&&!A.instance&&!A.pathDirty&&pathMapRef===A.map&&pathFree)A._paths={ref:pathMapRef,free:pathFree,fields:pathFields,grids:walkGrids}}
function pathTake(A){if(!A)return;const P=A._paths;if(A.pathDirty){A.pathDirty=0;A._paths=null;return}
  if(P&&!A.instance&&P.ref===A.map&&P.free&&P.free.length===A.w*A.h)pathSwap(P)}
const okIn=(G,x,y)=>x>=0&&y>=0&&x<MW&&y<MH&&G[y*MW+x]===1;
const stepIn=(G,x,y,dx,dy)=>okIn(G,x+dx,y+dy)&&(!(dx&&dy)||(okIn(G,x+dx,y)&&okIn(G,x,y+dy)))&&!(G.no&&G.no[y*MW+x]&stepBit(dx,dy)); // G.no: steps you don't fit through (FORGE1, your walks only)
const pathOk=(x,y)=>okIn(pathFree,x,y);
// Where in a tile a walker aims: its middle, or for the monsters' grid (G.sp) the open spot found in it (PF1).
const spotX=(G,x,y)=>x*T+(G&&G.sp?G.sp[(y*MW+x)*2]:8),spotY=(G,x,y)=>y*T+(G&&G.sp?G.sp[(y*MW+x)*2+1]:8);
// A diagonal step needs both side tiles open, so nothing cuts through the corner of a wall or a tree trunk.
const pathStep=(x,y,dx,dy)=>stepIn(pathFree,x,y,dx,dy);

// A second area's walking maps (js/past.js: monsters past a border): swap a set in, get the old set back.
const pathNew=()=>({ref:null,free:null,fields:new Map(),grids:new Map()});
function pathSwap(P){const o={ref:pathMapRef,free:pathFree,fields:pathFields,grids:walkGrids};pathMapRef=P.ref;pathFree=P.free;pathFields=P.fields;walkGrids=P.grids;return o}
// Every entry point calls this first, so the walk grid always matches the area you're in.
function pathSync(){if(pathMapRef!==map||!pathFree||pathFree.length!==MW*MH)pathReset()}
function pathField(gx,gy){pathSync();return fieldIn(pathFree,pathFields,gx,gy)}
// One distance map to tile (gx,gy) over walk grid G, kept in cache C (least recently used dropped first).
function fieldIn(G,C,gx,gy){
  const k=gx+','+gy;let f=C.get(k);
  if(f){C.delete(k);C.set(k,f);return f}
  f=new Uint16Array(MW*MH).fill(PATH_FAR);
  if(okIn(G,gx,gy)){const q=new Int32Array(MW*MH);let h=0,t=0;f[gy*MW+gx]=0;q[t++]=gy*MW+gx;
    while(h<t){const i=q[h++],x=i%MW,y=(i/MW)|0,nd=f[i]+1;
      for(let n=0;n<8;n++){const dx=PATH_DIRS[n][0],dy=PATH_DIRS[n][1];if(!stepIn(G,x,y,dx,dy))continue;
        const j=(y+dy)*MW+x+dx;if(f[j]===PATH_FAR){f[j]=nd;q[t++]=j}}}}
  C.set(k,f);if(C.size>PATH_CACHE)C.delete(C.keys().next().value);
  return f}

// Is the straight walk from a to b open? Checks every few pixels along the line, a body's width to each side.
function clearLine(ax,ay,bx,by,G){const dx=bx-ax,dy=by-ay,d=Math.hypot(dx,dy);if(d<1)return true;
  const ux=dx/d,uy=dy/d,px=-uy*3,py=ux*3;
  for(let s=0;s<=d;s+=4){const x=ax+ux*s,y=ay+uy*s;if(blocked(x,y)||blocked(x+px,y+py)||blocked(x-px,y-py))return false
  } // G: a walk grid with extra no-go tiles (your way-out tiles), checked across the body's width every 2 pixels so a line
  // can't clip the corner of one (an exit fires on the tile your feet are on).
  if(G)for(let s=0;s<=d;s+=2){const x=ax+ux*s,y=ay+uy*s;
    for(let k=-1;k<=1;k++)if(!okIn(G,Math.floor((x+px*k)/T),Math.floor((y+py*k)/T)))return false}
  return true}

// Your own walks (FORGE1, Dec 15). Hitboxes are a few pixels since HB2, so a tile can be open in the middle and still have a post
// on its edge: the route went through gaps you don't fit, and you stopped there (the forge and the dog; 3-13% of taps in every
// area). So your grid also knows which steps from tile to tile a body really fits through, using the same width as moveToward.
// Monsters and pets keep the plain grid for now (PF1, parked with the bots), so the sims don't change.
const stepBit=(dx,dy)=>1<<((dy+1)*3+dx+1-(dy>0||(dy===0&&dx>0)?1:0)); // 8 ways, one bit each (the middle is skipped)
const bodyFits=(x,y)=>!(blocked(x,y)||blocked(x-3,y)||blocked(x+3,y));
const bodyWet=(x,y)=>wetAt(x-4,y)||wetAt(x+4,y)||wetAt(x,y-4);
function bodyLine(ax,ay,bx,by){const dx=bx-ax,dy=by-ay,d=Math.hypot(dx,dy),n=Math.max(1,Math.ceil(d)); // every pixel: some hitboxes are one pixel thin
  let fit=bodyFits(ax,ay),dry=!bodyWet(ax,ay); // already overlapping something: free to walk off it, as in moveToward
  for(let i=1;i<=n;i++){const x=ax+dx*i/n,y=ay+dy*i/n;
    if(blocked(x,y))return false;
    if(!bodyFits(x,y)){if(fit)return false}else fit=true;
    if(bodyWet(x,y)){if(dry)return false}else dry=true}
  return true}
let walkNoRef=null,walkNo=null;
function walkNoGet(){if(walkNoRef===pathFree)return walkNo;walkNoRef=pathFree;walkNo=new Uint16Array(MW*MH);
  for(let y=0;y<MH;y++)for(let x=0;x<MW;x++)if(pathFree[y*MW+x])for(const[dx,dy]of [[1,0],[0,1],[1,1],[-1,1]]){
    if(okIn(pathFree,x+dx,y+dy)&&!bodyLine(x*T+8,y*T+8,(x+dx)*T+8,(y+dy)*T+8)){walkNo[y*MW+x]|=stepBit(dx,dy);walkNo[(y+dy)*MW+x+dx]|=stepBit(-dx,-dy)}}
  return walkNo}
// The tile to head for first: of the tiles round you that you can walk straight to, the one nearest the goal. Works when
// you're standing in the open corner of a blocked tile too.
function walkFirst(e,G,f){const ex=Math.floor(e.x/T),ey=Math.floor(e.y/T);let best=null,bv=1e9;
  for(let y=ey-1;y<=ey+1;y++)for(let x=ex-1;x<=ex+1;x++){if(!okIn(G,x,y))continue;const n=f?f[y*MW+x]:0;if(n===PATH_FAR)continue;
    const cx=spotX(G,x,y),cy=spotY(G,x,y),v=n*T+Math.hypot(cx-e.x,cy-e.y)*0.5;if(v<bv&&yourLine(e.x,e.y,cx,cy,G)){bv=v;best=[x,y]}}
  return best}
// A straight walk for you: your body fits all the way and it never crosses a way out you didn't tap (G.out).
const outAt=(G,x,y)=>!!G.out&&G.out[Math.floor(y/T)*MW+Math.floor(x/T)]===1;
function yourLine(ax,ay,bx,by,G){if(!bodyLine(ax,ay,bx,by))return false;
  const dx=bx-ax,dy=by-ay,d=Math.hypot(dx,dy)||1,px=-dy/d*3,py=dx/d*3;
  for(let s=0;s<=d;s+=2){const x=ax+dx*s/d,y=ay+dy*s/d;for(let k=-1;k<=1;k++)if(outAt(G,x+px*k,y+py*k))return false}
  return true}
// One corner at a time: pick a tile in plain sight on the way, walk all the way to it, then pick the next. (Picking again every
// frame made you shiver on the spot between two equally good corners.)
function walkPath(e,tx,ty,spd,dt,W){const G=W.G;let w=e.wp;
  if(w&&(w.W!==W||w.tx!==tx||w.ty!==ty||w.map!==map||Math.hypot(w.x-e.x,w.y-e.y)>w.d+2))w=null; // a new walk, or something moved you
  if(!w){
    if(yourLine(e.x,e.y,tx,ty,G)){e.wp=null;return moveToward(e,tx,ty,spd,dt)}
    pathSync();let gx=Math.floor(tx/T),gy=Math.floor(ty/T);
    if(G.sp&&!okIn(G,gx,gy)){let b=null,bd=1e9;for(const[dx,dy]of PATH_DIRS){if(!okIn(G,gx+dx,gy+dy))continue; // PF1: the goal stands where no body fits (in a prop's tile): the open tile beside it
      const d=Math.hypot(spotX(G,gx+dx,gy+dy)-tx,spotY(G,gx+dx,gy+dy)-ty);if(d<bd){bd=d;b=[gx+dx,gy+dy]}}if(b)[gx,gy]=b}
    const f=fieldIn(G,W.C,gx,gy),p=walkFirst(e,G,f);
    if(!p)return moveToward(e,tx,ty,spd,dt);
    let[x,y]=p,aim={x:spotX(G,x,y),y:spotY(G,x,y)};
    if(f[y*MW+x]===0&&(Math.hypot(aim.x-e.x,aim.y-e.y)<1||G.sp&&yourLine(e.x,e.y,tx,ty,G)))return moveToward(e,tx,ty,spd,dt); // the last few pixels
    for(let s=0;s<PATH_LOOK;s++){const cur=f[y*MW+x];if(cur===0)break;
      let bx=-1,by=-1,bv=cur,bd=1e9;
      for(const[dx,dy]of PATH_DIRS){if(!stepIn(G,x,y,dx,dy))continue;
        const v=f[(y+dy)*MW+x+dx],dd=Math.hypot(spotX(G,x+dx,y+dy)-tx,spotY(G,x+dx,y+dy)-ty);
        if(v<bv||(v===bv&&v<cur&&dd<bd)){bv=v;bd=dd;bx=x+dx;by=y+dy}}
      if(bx<0)break;x=bx;y=by;const cx=spotX(G,x,y),cy=spotY(G,x,y);
      if(yourLine(e.x,e.y,cx,cy,G))aim={x:cx,y:cy};else break}
    w=e.wp={W,tx,ty,map,x:aim.x,y:aim.y,d:1e9}}
  w.d=Math.hypot(w.x-e.x,w.y-e.y);
  if(moveToward(e,w.x,w.y,spd,dt)||w.d<0.6||Math.hypot(w.x-e.x,w.y-e.y)>w.d-0.01)e.wp=null; // there, or not getting closer: look again
  return false}

// PF1 (Desk Dec 14, owner: "tons" of stuck monsters since the small hitboxes): monsters and pets walk like you do now. Their grid
// counts a tile as open when a body fits anywhere useful in it (its middle first, else a side or corner), and that spot is
// where they aim (G.sp), so the open half of a prop's tile is somewhere to stand. Steps a body can't fit through are cut
// (G.no), and the straight bits are checked with a body's width, as for you. Exits don't matter to them, so no G.out.
const PF1_OLD=/[?&]pf1=0/.test(typeof location!=='undefined'?location.search:''); // ?pf1=0: the old way, to compare
const MOB_SPOTS=[[8,8],[3,8],[13,8],[8,4],[8,13],[4,4],[12,4],[4,13],[12,13]];
// FPS5 (owner's phone, Dec 18: 22-28 ms of game work a frame walking in Wolfwood): kept per walk map, not just the last one.
// Monsters past a border (js/past.js) swap the other area's maps in and out every frame, so a single-slot cache was rebuilt
// (every tile, a body's width, every step) many times a frame next to any joined border.
const mobWalks=new WeakMap();let mobWalk=null;
function mobWalkGet(){pathSync();const had=mobWalks.get(pathFree);if(had)return mobWalk=had;
  const G=new Uint8Array(MW*MH);finishGen(mobWalkRows(G));
  mobWalk={G,C:new Map()};mobWalks.set(pathFree,mobWalk);return mobWalk}
// The monsters' walk map, filled in one row at a time (NEW1: the same steps, so it can be built in slices ahead, js/area.js walkTick).
function* mobWalkRows(G){const sp=new Uint8Array(MW*MH*2);G.sp=sp;
  for(let y=0;y<MH;y++){for(let x=0;x<MW;x++){if(map[y][x]===2)continue;
    for(const[ox,oy]of MOB_SPOTS){const px=x*T+ox,py=y*T+oy;if(bodyFits(px,py)&&!bodyWet(px,py)){G[y*MW+x]=1;sp[(y*MW+x)*2]=ox;sp[(y*MW+x)*2+1]=oy;break}}}yield}
  G.no=new Uint16Array(MW*MH);
  for(let y=0;y<MH;y++){for(let x=0;x<MW;x++)if(G[y*MW+x])for(const[dx,dy]of [[1,0],[0,1],[1,1],[-1,1]]){
    if(okIn(G,x+dx,y+dy)&&!bodyLine(spotX(G,x,y),spotY(G,x,y),spotX(G,x+dx,y+dy),spotY(G,x+dx,y+dy))){G.no[y*MW+x]|=stepBit(dx,dy);G.no[(y+dy)*MW+x+dx]|=stepBit(-dx,-dy)}}yield}}
// NEW1: the walking map and the monsters' walk map of the area whose map, walls and size are in place right now, built a row
// per step. Each step must run with that same area in place (walkTick). Kept only if nothing reset the area meanwhile.
function* pathPrepGen(){const m=map,st=pathStamp,F=new Uint8Array(MW*MH);
  for(let y=0;y<MH;y++){pathFreeRow(F,y);yield}
  const G=new Uint8Array(MW*MH);yield* mobWalkRows(G);
  if(pathStamp!==st||map!==m)return false;
  if(!(pathMapRef===map&&pathFree&&pathFree.length===MW*MH)){pathMapRef=map;pathFields=new Map();walkGrids=new Map();pathFree=F}
  if(!mobWalks.has(pathFree))mobWalks.set(pathFree,{G,C:new Map()});return true}
const pathReady=()=>pathMapRef===map&&!!pathFree&&pathFree.length===MW*MH&&mobWalks.has(pathFree);
// Drop-in for moveToward that finds its way around things. Returns true on arrival, like moveToward.
function pathTo(e,tx,ty,spd,dt,W){
  if(W)return walkPath(e,tx,ty,spd,dt,W);
  if(!PF1_OLD)return walkPath(e,tx,ty,spd,dt,mobWalkGet()); // PF1: monsters and pets on their own grid (below, the old way)
  const G=null;
  if(clearLine(e.x,e.y,tx,ty,G))return moveToward(e,tx,ty,spd,dt);
  const gx=Math.floor(tx/T),gy=Math.floor(ty/T),f=pathField(gx,gy); // also syncs the walk grid
  const g=pathFree,ok=(x,y)=>okIn(g,x,y),st=(x,y,dx,dy)=>stepIn(g,x,y,dx,dy);
  let x=Math.floor(e.x/T),y=Math.floor(e.y/T);
  if(!ok(x,y)||f[y*MW+x]===PATH_FAR)return moveToward(e,tx,ty,spd,dt); // goal cut off (across water): old straight walk
  // Walk downhill a few tiles and aim for the farthest one in plain sight, so the route is smooth, not tile-by-tile zigzag.
  let aim=null;
  for(let s=0;s<PATH_LOOK;s++){const cur=f[y*MW+x];if(cur===0)break;
    let bx=-1,by=-1,bv=cur,bd=1e9;
    for(let n=0;n<8;n++){const dx=PATH_DIRS[n][0],dy=PATH_DIRS[n][1];if(!st(x,y,dx,dy))continue;
      const v=f[(y+dy)*MW+x+dx],dd=Math.hypot((x+dx)*T+8-tx,(y+dy)*T+8-ty); // ties: the step that heads most toward the goal
      if(v<bv||(v===bv&&v<cur&&dd<bd)){bv=v;bd=dd;bx=x+dx;by=y+dy}}
    if(bx<0)break;x=bx;y=by;const cx=x*T+8,cy=y*T+8;
    if(!aim||clearLine(e.x,e.y,cx,cy,G))aim={x:cx,y:cy};else break}
  if(!aim)return moveToward(e,tx,ty,spd,dt);
  moveToward(e,aim.x,aim.y,spd,dt);return false}

// A random open spot a few tiles away that e can walk to (for wolves running off). Never one that's closer to you than it is now,
// so a fleeing wolf doesn't run back through you. Returns null if nothing fits (then it just runs away from you).
function randomRunSpot(e,from){pathSync();
  const ex=Math.floor(e.x/T),ey=Math.floor(e.y/T);if(!pathOk(ex,ey))return null;
  const f=pathField(ex,ey),now=Math.hypot(e.x-from.x,e.y-from.y);
  for(let i=0;i<20;i++){const a=rng()*Math.PI*2,r=(4+rng()*4)*T,x=Math.floor((e.x+Math.cos(a)*r)/T),y=Math.floor((e.y+Math.sin(a)*r)/T);
    if(!pathOk(x,y))continue;const steps=f[y*MW+x];if(steps===PATH_FAR||steps>12)continue;
    const sx=x*T+8,sy=y*T+8;if(Math.hypot(sx-from.x,sy-from.y)<now)continue;
    return{x:sx,y:sy}}
  return null}

// Tap to walk (optimization lane). Your walks get their own walk grid: the mobs' grid minus every way-out tile (an exit and
// the tiles beside it that take you through, as in checkPortals), so a route round a tree never carries you out of the area
// by accident. Tap the exit itself (or beside it, e.g. the door in the building) and that one exit stays open, so you walk out as you meant to.
// Which tiles take you through an exit (v0.94, owner Nov 27: "you're going in much further away than the door is").
// A doorway or stairs only fires when your feet are on it: the exit tile, or another tile of the same stairs / steps /
// slope beside it (the crypt's stairs are two wide). It used to fire from the plain ground in front too, a tile early.
// An exit on the map's edge (walking off the side) keeps the old rule: the edge tile or one beside it.
const EXIT_WIDE=new Set(['stairs','steps','dirt_slope']);
function exitEdge(A,e){return e.tx<=0||e.ty<=0||e.tx>=A.w-1||e.ty>=A.h-1}
// PIT1 (owner, Dec 18: "you should be able to go down wherever the hole is"): an exit marked `rim` is a hole you step down
// into from any side. Its tile only marks where you climb back out; standing on it does nothing. You go down by walking INTO
// the hole (pushing toward its middle for a moment, RIM.hold) or by tapping the hole itself, so brushing past the edge
// never drops you. The hole is the object beside the exit tile; its edge is its hitbox (OBJECT_HIT).
const RIM={reach:6,tapReach:16,hold:0.15,into:0.6}; // px from the hole's edge, px for a tapped walk, s of pushing, how straight at it
function rimPit(A,e){if(e.pit===undefined)e.pit=A.objs.find(o=>OBJECT_HIT[o.kind]&&e.tx>=o.x-1&&e.tx<=o.x+o.w&&e.ty>=o.y-1&&e.ty<=o.y+o.h)||null;return e.pit}
function rimDist(o,x,y){let bd=1e9;for(const r of OBJECT_HIT[o.kind]){const x0=o.x*T+r[0],y0=o.y*T+r[1],x1=o.x*T+r[2],y1=o.y*T+r[3];
  bd=Math.min(bd,Math.hypot(x-Math.max(x0,Math.min(x1,x)),y-Math.max(y0,Math.min(y1,y))))}return bd}
const rimOn=(A,e,x,y)=>{const o=rimPit(A,e);return !!o&&x>=o.x&&x<o.x+o.w&&y>=o.y&&y<o.y+o.h}; // a tile of the hole's box
// Are you stepping down into this hole right now? (checkPortals, js/world.js)
function rimStep(A,e){const o=rimPit(A,e);if(!o)return false;const d=rimDist(o,player.x,player.y);
  if(player.rimTap===e&&d<=RIM.tapReach&&(player.tx===null||d<=RIM.reach))return true; // you tapped the hole and walked up to it
  const m=player.mv,cx=o.x*T+o.w*T/2,cy=o.y*T+o.h*T/2,vx=cx-player.x,vy=cy-player.y;
  const push=m&&d<=RIM.reach&&(m.x*vx+m.y*vy)/((Math.hypot(m.x,m.y)*Math.hypot(vx,vy))||1)>=RIM.into;
  if(!push){if(player.rimE===e)player.rimE=null;return false}
  if(player.rimE!==e){player.rimE=e;player.rimT0=time}
  return time-player.rimT0>=RIM.hold}
function exitTrigger(A,e,x,y){
  if(e.rim)return false;  // PIT1: a hole goes by rimStep, never by standing on a tile
  if(e.join)return joinHit(e,x,y); // ED1: a joined border, the whole gap in the trees (js/join.js)
  if(x===e.tx&&y===e.ty)return true;
  if(Math.abs(e.tx-x)+Math.abs(e.ty-y)!==1)return false;
  if(exitEdge(A,e))return true;
  const c=A.rows[y]&&A.rows[y][x];return c===A.rows[e.ty][e.tx]&&!!AREA_TILES[c]&&EXIT_WIDE.has(AREA_TILES[c].name)}
// A tap counts as tapping an exit if it's on it or right beside it, as before, or (v0.94) anywhere on the building or rock
// within 2 tiles of a doorway: tapping the top of the crypt's dark doorway used to walk you round behind the crypt.
const exitNear=(A,e,x,y)=>e.rim?rimOn(A,e,x,y):(e.join&&joinBeyond(e,x,y))||(Math.abs(e.tx-x)<=1&&Math.abs(e.ty-y)<=1&&(e.tx===x||e.ty===y))||
  (!exitEdge(A,e)&&!okIn(pathFree,x,y)&&Math.max(Math.abs(e.tx-x),Math.abs(e.ty-y))<=2);
function walkGrid(gx,gy){pathSync();
  const A=curArea(),ex=A&&A.exits||[],near=ex.filter(e=>exitNear(A,e,gx,gy)),k=near.length?ex.indexOf(near.length>1&&near[0].join?joinNearest(near,gx,gy):near[0]):-1,open=ex[k];
  let W=walkGrids.get(k);if(W)return W;
  const G=pathFree.slice(),out=G.out=new Uint8Array(MW*MH),shut=(x,y)=>{const i=y*MW+x;if(G[i]){G[i]=0;out[i]=1}};
  for(const e of ex){if(e===open)continue;
    for(let y=e.ty-1;y<=e.ty+1;y++)for(let x=e.tx-1;x<=e.tx+1;x++)if(x>=0&&y>=0&&x<MW&&y<MH&&exitTrigger(A,e,x,y))shut(x,y);
    if(e.join)for(let k=e.gap[0];k<=e.gap[1];k++)e.join.ns?shut(k,e.ty):shut(e.tx,k)}
  G.no=walkNoGet();W={G,C:new Map(),ex:open||null};walkGrids.set(k,W);return W}
// Where should a tap actually take you? The tapped spot if you can walk there; if it's a tree, wall or water, or cut off
// (across a pond), the reachable tile nearest to it, so a tap never leaves you pushing into a trunk or a shoreline.
// Returns {x,y,W}: the goal and the walk grid to use for it.
function walkGoal(e,tx,ty){
  let gx=Math.floor(tx/T),gy=Math.floor(ty/T);const W=walkGrid(gx,gy),G=W.G;
  // Tapped a building or rock next to a doorway (v0.94): walk to the doorway itself, not the nearest bit of ground.
  if(W.ex&&W.ex.join&&!okIn(pathFree,gx,gy)){[tx,ty]=joinClamp(W.ex,tx,ty);gx=Math.floor(tx/T);gy=Math.floor(ty/T)}
  else if(W.ex&&W.ex.rim){} // PIT1: tapped a hole: walk to the nearest bit of its edge (below), not round to one tile
  else if(W.ex&&!okIn(pathFree,gx,gy)){tx=W.ex.tx*T+8;ty=W.ex.ty*T+8;gx=W.ex.tx;gy=W.ex.ty}
  let ex=Math.floor(e.x/T),ey=Math.floor(e.y/T);
  // Standing in the open corner of a blocked tile, or cut off from your own tile's middle: start from the open tile beside you.
  if(!okIn(pathFree,ex,ey)||(okIn(G,ex,ey)&&!bodyLine(e.x,e.y,ex*T+8,ey*T+8))){const p=walkFirst(e,G,null);
    if(p)[ex,ey]=p;else if(!okIn(pathFree,ex,ey))return{x:tx,y:ty,W:null}} // boxed in: the old straight walk
  // Standing on a way-out tile (just arrived, or stepped back on one): that one's open too, so you can walk off it.
  let Gs=G;if(!okIn(G,ex,ey)){Gs=G.slice();Gs.no=G.no;Gs.out=G.out.slice();Gs.out[ey*MW+ex]=0;Gs[ey*MW+ex]=1}
  const f=Gs===G?fieldIn(G,W.C,ex,ey):fieldIn(Gs,new Map(),ex,ey);
  const Wg=Gs===G?W:{G:Gs,C:new Map()};
  const rim=W.ex&&W.ex.rim?W.ex:null; // PIT1: a tap on a hole steps you down when you get there (rimStep)
  if(okIn(Gs,gx,gy)&&f[gy*MW+gx]!==PATH_FAR)return{x:tx,y:ty,W:Wg,rim};
  let best=-1,bd=1e9,bs=PATH_FAR;
  for(let i=0;i<f.length;i++){const s=f[i];if(s===PATH_FAR)continue;
    const d=Math.hypot((i%MW)*T+8-tx,((i/MW)|0)*T+8-ty);if(d<bd-0.01||(d<bd+0.01&&s<bs)){bd=d;bs=s;best=i}}
  return best<0?{x:tx,y:ty,W:Wg,rim}:{x:(best%MW)*T+8,y:((best/MW)|0)*T+8,W:Wg,rim}}

// Running in fear (optimization lane, Nov 27; Brogue's "safety map", docs/research/pathing.md). A feared mob used to run in a
// straight line directly away from you, so it slammed into the nearest wall, tree or corner and ground there. Now it walks
// downhill on a safety map: start from the distance map to you (steps from every tile), flip it so far is low (times
// FLEE_K), then let the values settle so no tile is more than one step worse than its best neighbour. A dead end or a corner
// then stops looking like a way out, because the open ground round it is lower, so a mob runs along the open routes away
// from you, round things and even past you to the far side of a room, instead of into the wall. Cached per tile you stand on.
const FLEE_K=1.2;        // how much "far from you" outweighs "a long way round": Brogue's value
const fleeMaps=new Map();let fleeRef=null;
function fleeField(gx,gy){pathSync();if(fleeRef!==pathFree){fleeMaps.clear();fleeRef=pathFree}
  const k=gx+','+gy;let s=fleeMaps.get(k);if(s){fleeMaps.delete(k);fleeMaps.set(k,s);return s}
  const d=pathField(gx,gy),N=MW*MH;s=new Float32Array(N);
  for(let i=0;i<N;i++)s[i]=d[i]===PATH_FAR?Infinity:-FLEE_K*d[i];
  // Settle: sweep forwards and backwards until nothing changes (a few passes on our small grids).
  for(let pass=0;pass<64;pass++){let ch=false;
    for(let b=0;b<2;b++)for(let n=0;n<N;n++){const i=b?N-1-n:n;if(s[i]===Infinity)continue;const x=i%MW,y=(i/MW)|0;
      for(let q=0;q<8;q++){const dx=PATH_DIRS[q][0],dy=PATH_DIRS[q][1];if(!pathStep(x,y,dx,dy))continue;const v=s[i+dy*MW+dx]+1;if(v<s[i]){s[i]=v;ch=true}}}
    if(!ch)break}
  fleeMaps.set(k,s);if(fleeMaps.size>8)fleeMaps.delete(fleeMaps.keys().next().value);
  return s}
// Move e one tick away from `from` (you) in fear. Like pathTo: walk downhill a few tiles, aim for the farthest in plain sight.
// Cornered (no tile leads anywhere safer) it cowers in the middle of its tile instead of pushing into the wall.
function fleeFrom(e,from,spd,dt){
  const away=()=>{const dx=e.x-from.x,dy=e.y-from.y,dd=Math.hypot(dx,dy)||1;moveToward(e,e.x+dx/dd*20,e.y+dy/dd*20,spd,dt)};
  pathSync();
  let x=Math.floor(e.x/T),y=Math.floor(e.y/T);const gx=Math.floor(from.x/T),gy=Math.floor(from.y/T);
  if(!pathOk(x,y)||!pathOk(gx,gy))return away(); // standing somewhere odd (or you are): the old straight run
  const s=fleeField(gx,gy);if(s[y*MW+x]===Infinity)return away();
  let aim=null;
  for(let st=0;st<PATH_LOOK;st++){const cur=s[y*MW+x];let bx=-1,by=-1,bv=cur,bd=-1;
    for(let q=0;q<8;q++){const dx=PATH_DIRS[q][0],dy=PATH_DIRS[q][1];if(!pathStep(x,y,dx,dy))continue;
      const v=s[(y+dy)*MW+x+dx],dd=Math.hypot((x+dx)*T+8-from.x,(y+dy)*T+8-from.y); // ties: the step farther from you
      if(v<bv-1e-6||(Math.abs(v-bv)<=1e-6&&v<cur&&dd>bd)){bv=v;bd=dd;bx=x+dx;by=y+dy}}
    if(bx<0)break;x=bx;y=by;const cx=x*T+8,cy=y*T+8;
    if(!aim||clearLine(e.x,e.y,cx,cy))aim={x:cx,y:cy};else break}
  if(!aim){moveToward(e,x*T+8,y*T+8,spd,dt);return}
  moveToward(e,aim.x,aim.y,spd,dt)}

// Fear wanders, and is afraid of everything (owner, Nov 27, after v0.101). A feared mob doesn't run one straight line any more:
// like WoW's fear it picks a new spot every 1-1.5 s, 3-5 tiles off, usually away from you but sometimes sideways, so it
// zig-zags. Unlike WoW it's afraid of everything, so it never runs into another camp: any spot (or the run to it) that comes
// within a camp's notice range plus a tile is thrown out. A feared mob never drags you, or your pet chasing it, into a
// second pack; kinder for phone play and for new players. Boxed in by camps, it cowers where it is. All rolls use rng(),
// so the sim stays repeatable.
const FEAR_PICK=[1,1.5],FEAR_R=[3,5],FEAR_TRIES=20,FEAR_STEPS=8, // re-pick time (s), spot distance (tiles), samples, max route steps
  FEAR_LEAN=0.6,  // how strongly it prefers "away": higher = straighter runs, lower = wilder zig-zags
  FEAR_NEAR=2.5;  // never picks a spot closer than this many tiles to you
// How close does the segment a->b pass to point p?
function segDist(ax,ay,bx,by,px,py){const dx=bx-ax,dy=by-ay,L=dx*dx+dy*dy;let t=L?((px-ax)*dx+(py-ay)*dy)/L:0;t=Math.max(0,Math.min(1,t));
  return Math.hypot(ax+dx*t-px,ay+dy*t-py)}
function fearPick(e,from){pathSync();
  const ex=Math.floor(e.x/T),ey=Math.floor(e.y/T),gx=Math.floor(from.x/T),gy=Math.floor(from.y/T);
  if(!pathOk(ex,ey)||!pathOk(gx,gy))return{cower:false};
  // Other camps nearby: anything alive and idle (not already in this fight), with how close is too close.
  // Its own pack doesn't count (it pulls with it). A camp it's already inside the edge of: just never get closer to it.
  const camps=[];for(const o of mobs)if(o!==e&&!o.dead&&o.state==='idle'&&!(e.sp.group&&o.sp.group===e.sp.group)&&Math.hypot(o.x-e.x,o.y-e.y)<(FEAR_R[1]+6)*T)camps.push(o);
  const tooClose=(o,sx,sy)=>{const R=o.def.aggro+T,now=Math.hypot(e.x-o.x,e.y-o.y);
    return now<R?Math.hypot(sx-o.x,sy-o.y)<now:segDist(e.x,e.y,sx,sy,o.x,o.y)<R};
  const f=pathField(ex,ey),s=fleeField(gx,gy),here=s[ey*MW+ex];
  const opts=[];let campHit=false;
  for(let i=0;i<FEAR_TRIES;i++){const a=rng()*Math.PI*2,r=(FEAR_R[0]+rng()*(FEAR_R[1]-FEAR_R[0]))*T;
    const x=Math.floor((e.x+Math.cos(a)*r)/T),y=Math.floor((e.y+Math.sin(a)*r)/T);
    if(!pathOk(x,y))continue;const st=f[y*MW+x];if(st===PATH_FAR||st>FEAR_STEPS)continue;
    const sx=x*T+8,sy=y*T+8;if(Math.hypot(sx-from.x,sy-from.y)<FEAR_NEAR*T)continue;
    if(camps.some(o=>tooClose(o,sx,sy))){campHit=true;continue}
    const gain=(here===Infinity||s[y*MW+x]===Infinity)?0:here-s[y*MW+x]; // tiles safer than where it stands (dead ends count as worse)
    opts.push({x:sx,y:sy,w:Math.exp(Math.max(-8,Math.min(8,gain*FEAR_LEAN)))})}
  if(!opts.length)return{cower:campHit};
  let sum=0;for(const o of opts)sum+=o.w;let p=rng()*sum;
  for(const o of opts){p-=o.w;if(p<=0)return{to:o}}
  return{to:opts[opts.length-1]}}
// One tick of a feared mob running from `from` (you).
function fearThink(e,from,spd,dt){
  e.fearT=(e.fearT||0)-dt;
  if(e.fearT<=0||(!e.fearTo&&!e.fearCower)){e.fearT=FEAR_PICK[0]+rng()*(FEAR_PICK[1]-FEAR_PICK[0]);
    const r=fearPick(e,from);e.fearTo=r.to||null;e.fearCower=!!r.cower}
  if(e.fearTo){const px=e.x,py=e.y;if(pathTo(e,e.fearTo.x,e.fearTo.y,spd,dt))e.fearT=0; // arrived early: pick the next spot now
    // Guard: the route bent round a wall, or a camp mob wandered, and this step took it closer to a camp's edge: flinch back, pick again.
    for(const o of mobs){if(o===e||o.dead||o.state!=='idle'||(e.sp.group&&o.sp.group===e.sp.group))continue;
      const R=o.def.aggro+T*0.5,d=Math.hypot(e.x-o.x,e.y-o.y);
      if(d<R&&d<Math.hypot(px-o.x,py-o.y)){e.x=px;e.y=py;e.fearTo=null;e.fearCower=true;e.fearT=0.4;break}} // a short flinch, then a new heading
    return}
  if(e.fearCower){moveToward(e,Math.floor(e.x/T)*T+8,Math.floor(e.y/T)*T+8,spd,dt);return} // boxed in by camps: cowers
  fleeFrom(e,from,spd,dt)} // nothing fit and no camp in the way: the v0.101 safety-map run

// Line of sight (v0.126, owner: mobs could cast at you through walls). A straight line between two people that crosses no
// wall tile (stone walls, palisades, rock and cave walls, pillars, boulders) can carry a spell; fences, trees, graves and
// water don't block it. Checked from about chest height so standing hard against a wall still sees along it.
function sightClear(a,b){const A=typeof curArea==='function'?curArea():null;if(!A)return true;
  const x0=a.x,y0=a.y-6,x1=b.x,y1=b.y-6,n=Math.ceil(Math.hypot(x1-x0,y1-y0)/4);
  for(let i=1;i<n;i++){const x=x0+(x1-x0)*i/n,y=y0+(y1-y0)*i/n,tx=Math.floor(x/T),ty=Math.floor(y/T);
    if(tx<0||ty<0||tx>=A.w||ty>=A.h)continue;const t=AREA_TILES[A.rows[ty][tx]];if(t&&t.tags.indexOf('wall')>=0)return false}
  return true}
