// Drawing: sprites to pictures, camera and zoom, lighting, the world, and the HUD bars.
'use strict';
// ?film (test clips and review shots, owner Nov 28): no name over the target's head, it covers the animation being shown.
const FILMING=/[?&]film\b/.test(location.search);
const PLAYER_LIGHT=0; // 0 = no light around your character (owner, Nov 21: play by natural light); 1 = the old glow
// Every picture also keeps its own pixels in memory (px: red, green, blue, alpha per pixel), worked out from the sprite text
// and palette as it's drawn, never read back off the canvas. Firefox with canvas privacy protection hands back blank or
// scrambled pixels from getImageData (v0.248), so the looks that measure a picture (the trouser colour when mounted, the
// hit marks' width) read px instead and come out the same on every browser.
const _rgba={},_pxG=document.createElement('canvas').getContext('2d');
function rgbaOf(col){let v=_rgba[col];if(v!==undefined)return v;v=null;
  // The browser turns any colour into '#rrggbb' or 'rgba(r, g, b, a)' when it's set (a string, no pixel read); an
  // invalid colour is ignored by the canvas, so it stays null here and the last good colour is kept, as on the canvas.
  _pxG.fillStyle='#000001';_pxG.fillStyle=col;const n=_pxG.fillStyle;
  if(n!=='#000001'||col==='#000001'){let m=/^#([0-9a-f]{6})$/i.exec(n);
    if(m){const h=parseInt(m[1],16);v=[h>>16,h>>8&255,h&255,255]}
    else if((m=/^rgba?\(([^)]*)\)$/.exec(n))){const q=m[1].split(',').map(Number);v=[q[0],q[1],q[2],Math.round((q.length>3?q[3]:1)*255)]}}
  return _rgba[col]=v}
// Lay one colour (or a picture's pixel) over a px buffer the way the canvas does: opaque replaces, see-through blends.
function pxPut(d,w,x,y,c,o){const o0=o||0;if(!c||!c[o0+3]||x<0||y<0||x>=w||(x+y*w)*4>=d.length)return;const i=(y*w+x)*4,a=c[o0+3]/255;
  if(c[o0+3]===255||!d[i+3]){d[i]=c[o0];d[i+1]=c[o0+1];d[i+2]=c[o0+2];d[i+3]=c[o0+3];return}
  const b=d[i+3]/255,A=a+b*(1-a);for(let k=0;k<3;k++)d[i+k]=Math.round((c[o0+k]*a+d[i+k]*b*(1-a))/A);d[i+3]=Math.round(A*255)}
// drawImage of one picture's px onto another's (whole picture, or the rows sy..sy+sh of it), same placement.
function pxBlit(d,w,s,sw,dx,dy,sy,sh){const H=s.length/4/sw;sy=sy||0;sh=sh==null?H-sy:sh;
  for(let y=sy;y<sy+sh;y++)for(let x=0;x<sw;x++){const o=(y*sw+x)*4;if(s[o+3])pxPut(d,w,x+dx,y-sy+dy,s,o)}}
function mk(rows,pal,scale){
  scale=scale||1;const h=rows.length,w=rows[0].length;
  const c=document.createElement('canvas');c.width=w*scale;c.height=h*scale;const g=c.getContext('2d'),W=c.width,px=new Uint8ClampedArray(W*c.height*4);let cur=null;
  for(let j=0;j<h;j++)for(let i=0;i<w;i++){const ch=rows[j][i];if(ch!=='.'&&pal[ch]){g.fillStyle=pal[ch];g.fillRect(i*scale,j*scale,scale,scale);
    cur=rgbaOf(pal[ch])||cur;for(let b=0;b<scale;b++)for(let a=0;a<scale;a++)pxPut(px,W,i*scale+a,j*scale+b,cur)}}
  const f=document.createElement('canvas');f.width=c.width;f.height=c.height;const fg=f.getContext('2d');fg.translate(c.width,0);fg.scale(-1,1);fg.drawImage(c,0,0);
  return{c:c,f:f,w:c.width,h:c.height,px:px};
}
// A picture with step frames (walk cycle: stand, step, stand, step). One step frame is used for both steps,
// unless a second one is given (Old Gnawbone: his tail and bone swing up on one step, down on the other).
function mkWalk(rows,step,pal,scale,step2){const im=mk(rows,pal,scale),st=mk(step,pal,scale);im.steps=[st,step2?mk(step2,pal,scale):st];return im}
const IMG={druid:mk(SPR.druid,PAL),dead:mk(SPR.dead,PAL),rat:mkWalk(SPR.rat,SPR.ratstep,Object.assign({},PAL,RAT_PAL.rat)),beetle:mk(SPR.beetle,PAL),
  guard:mk(SPR.guard,PAL),warrior:mk(SPR.warrior,PAL),rogue:mk(SPR.rogue,PAL),
  necro:mk(SPR.necro,Object.assign({},PAL,{p:'#2e2338',P:'#1d1626',x:'#b8b4c4'})),
  pet:mk(SPR.dead,Object.assign({},PAL,{z:'#cfc8b2',Z:'#9a9282',r:'#2a4a28',e:'#7dffa6'})),minion:mk(SPR.dead,Object.assign({},PAL,{z:'#9a9282',Z:'#6b6470',r:'#3a1418',e:'#ff3b30'})),blade:mk(SPR.blade,PAL),
  earth:mk(SPR.elem,Object.assign({},PAL,{A:'#8a6a48',a:'#5e4630',e:'#ffd27a'})),fire:mk(SPR.elem,Object.assign({},PAL,{A:'#ff9a4a',a:'#c4471f',e:'#fff3c4'})),peddler:mk(SPR.peddler,PAL),crow:mk(SPR.crow,PAL),crowfly:mk(SPR.crowfly,PAL),frog:mk(SPR.frog,PAL),
  gnaw:mkWalk(SPR.gnaw,SPR.gnawstep,Object.assign({},PAL,RAT_PAL.gnaw),1,SPR.gnawstep2),
  trat:mkWalk(SPR.rat,SPR.ratstep,Object.assign({},PAL,RAT_PAL.trat)),
  tratfront:mkWalk(SPR.ratfront,SPR.ratfrontstep,Object.assign({},PAL,RAT_PAL.trat)), // climbing out of a hole (js/anim.js)
  brat:mkWalk(SPR.brat,SPR.bratstep,Object.assign({},PAL,RAT_PAL.brat)),
  crat:mkWalk(SPR.rat,SPR.ratstep,Object.assign({},PAL,RAT_PAL.crat)),
  ironshell:mk(SPR.ironshell,Object.assign({},PAL,RARE_PAL.ironshell),2),palerat:mkWalk(SPR.brat,SPR.bratstep,Object.assign({},PAL,RARE_PAL.palerat)),
  bride:mk(SPR.bride,Object.assign({},PAL,RARE_PAL.bride)),
  skel:mk(SPR.dead,Object.assign({},PAL,{z:'#cfc8b2',Z:'#9a9282',r:'#3a3442'})),
  boss1:mk(SPR.dead,Object.assign({},PAL,{z:'#b9b3a0',Z:'#7a7468',r:'#3d2a63',e:'#b48cff'}),3)}; // bosses draw at 3x so they loom (placeholder until the art pass)
// Wolfwood (v0.40): blight wolf, Greyfang, Old Scar and the thornback boar, each with a step frame.
['wolf','greyfang','oldscar','boar'].forEach(k=>{IMG[k]=mkWalk(WOLF_SPR[k],WOLF_SPR[k+'step'],Object.assign({},PAL,WOLF_PAL[k]))});
IMG.greyfanghowl=mkWalk(WOLF_SPR.greyfanghowl,WOLF_SPR.greyfanghowlstep,Object.assign({},PAL,WOLF_PAL.greyfang)); // his howl pose, legs still running (v0.110)

// Undead and Brother Malrec redrawn (v0.65, character pass): each with its own body and a step frame (UNDEAD_SPR in sprites.js).
// Image keys stay the same (dead, skel, pet, minion, boss1, malrec), so mobs, pets and the DEV gallery pick them up as before.
[['dead','corpse'],['skel','skel'],['pet','pet'],['minion','minion'],['boss1','king']].forEach(([k,s])=>{IMG[k]=mkWalk(UNDEAD_SPR[s],UNDEAD_SPR[s+'step'],UNDEAD_PAL[s])});
// Face-down dead (Dec 14, Dungeon 1's cistern): the lying pictures, keyed by the standing picture they belong to (lieDraw).
// Brother Malrec's pictures are built in js/malrec.js (IMG.malrec too).
// The Drowned Prior and the Bellringer get their own models too (character pass, Nov 21), replacing the shared robed shape.
['prior','bellringer'].forEach(k=>{IMG[k]=mkWalk(MONASTERY_SPR[k],MONASTERY_SPR[k+'step'],MONASTERY_PAL[k])});
// Redesign pass (Nov 21): every monster not yet redone gets its hand-drawn look; walkers get their step frame.
Object.keys(REDO_PAL).forEach(k=>{const s=REDO_SPR[k+'step'];IMG[k]=s?mkWalk(REDO_SPR[k],s,REDO_PAL[k]):mk(REDO_SPR[k],REDO_PAL[k])});
// The chapel cult's new looks (owner OK'd Dec 16; js/data/cult.js, from tools/cult_export.py): handed to the same paths as everyone
// else: standing and steps here, idle loops, attacks, casts and deaths to the tables read just below.
Object.keys(CULT).forEach(k=>{const D=CULT[k];IMG[k]=mkWalk(D.stand,D.steps[0],D.pal,1,D.steps[1]);if(D.idle)MOB_IDLE[k]=D.idle;MOB_POSES[k]=D.attack;if(D.casts)MOB_CASTS[k]=D.casts;MOB_POSES._deaths[k]=D.death});
// Front and back walk views (owner OK'd the drafts Nov 30; tools/ns_*.py, written into js/data/mob_ns.js by tools/ns_export.py):
// wolves, the boar, rats and beetles walking steeply down or up the screen show their front ('s') or back ('n'), the same
// rule as the horse (nsView in world.js). Keyed by the mob's image (def.img); never mirrored. ?mobns=0 = the old side-only look.
// Idle loops (Art 2 card 3, owner Dec 11): while a monster stands still, side-on and not attacking or casting, it plays
// its idle loop (js/data/mob_idle.js) instead of one frozen picture. Each monster starts the loop at its own point (from its
// spawn spot) so a pack never breathes in step. Taller frames (the King lifting his head) sit on the same feet row.
// Safety (Dec 13): idle loops are drawn from a monster's picture as it was. If its standing picture is later redrawn (e.g.
// Art 1's 8-direction pass), the loop's first frame no longer matches and the loop is skipped, so old art never flashes.
function idleMatches(k,fi,base){const b=base||IMG[k],f0=fi&&(fi.c||fi);if(!b||!f0)return false;const bc=b.c||b;try{const W=bc.width,H=bc.height,w=f0.width,h=f0.height,
  ox=(w>>1)-(W>>1),oy=h-H;if(ox<0||oy<0)return false;const A=bc.getContext('2d').getImageData(0,0,W,H).data,B=f0.getContext('2d').getImageData(0,0,w,h).data;
  let bad=0,n=0;for(let y=0;y<H;y++)for(let x=0;x<W;x++){const i=(y*W+x)*4,j=((y+oy)*w+x+ox)*4;if(A[i+3]>127||B[j+3]>127){n++;
  if(A[i+3]>127!==B[j+3]>127||Math.abs(A[i]-B[j])+Math.abs(A[i+1]-B[j+1])+Math.abs(A[i+2]-B[j+2])>24)bad++}}return bad<=n*0.04}catch(e){return true}}
// 8-direction animals (ID1, Art 1 Dec 14): their loops are drawn on the new side stand ('d8') and built after DIR_IMG below.
const MOB_IDLE_IMG={};if(typeof MOB_IDLE!=='undefined')Object.keys(MOB_IDLE).forEach(k=>{const D=MOB_IDLE[k];if(D.d8)return;let t=0;const f=D.f.map(r=>mk(r,D.pal));
  if(!idleMatches(k,f[0])){console.warn('idle loop skipped (picture changed):',k);return}
  MOB_IDLE_IMG[k]={f,end:D.ms.map(ms=>(t+=ms/1000)),len:D.ms.reduce((a,b)=>a+b,0)/1000}});
function mobIdleIdx(m,I){const ph=((m.hx||0)*0.37+(m.hy||0)*0.61)%I.len,t=(time+ph)%I.len;
  if(typeof ambIdle==='function')ambIdle(m,t); // its sound on the frame it happens (the King's head pop, Dec 14; also mid-walk)
  for(let i=0;i<I.end.length;i++)if(t<I.end[i])return i;return 0}
function mobIdleFrame(m){const I=MOB_IDLE_IMG[m.def.img];if(!I||I.d8)return null;return I.f[mobIdleIdx(m,I)]}
// Idles while walking (ID1, owner Dec 14: "idles should keep playing while they walk, where it makes sense"). Each part
// of a loop that moves (a head lifted off, an ear, a tail tip) is kept over the walk only if no walk frame ever touches
// that part (or only a small edge of it, where the walking legs win); anything the steps move (feet, a bobbing back) stops
// while it walks. So the Skeleton King walks on with his head held off until his loop puts it back, legs stepping as usual.
// Only out of a fight (state 'idle'): a chase or a walk home shows the plain walk.
// F: the loop's frames, S: the stand they were drawn on, Ws: the walk frames (same size as S). Returns (i,j) -> picture
// (loop frame i over walk frame j), or null if no part can carry over.
function pxPic(px,w,h){const c=document.createElement('canvas');c.width=w;c.height=h;c.getContext('2d').putImageData(new ImageData(new Uint8ClampedArray(px),w,h),0,0);
  const f=document.createElement('canvas');f.width=w;f.height=h;const g=f.getContext('2d');g.translate(w,0);g.scale(-1,1);g.drawImage(c,0,0);return{c:c,f:f,w:w,h:h,px:px}}
function idleCarry(F,S,Ws){const w=F[0].w,h=F[0].h,ox=(w>>1)-(S.w>>1),oy=h-S.h,N=w*h;if(ox<0||oy<0||!S.px)return null;
  const pxAt=(o,x,y)=>{const X=x-ox,Y=y-oy;return X<0||Y<0||X>=o.w||Y>=o.h?-1:(Y*o.w+X)*4}; // o placed in the loop's box, feet on its bottom row
  const same=(a,i,b,j)=>{const A=i<0?0:a[i+3],B=j<0?0:b[j+3];if((A>127)!==(B>127))return false;if(A<=127)return true;
    return Math.abs(a[i]-b[j])+Math.abs(a[i+1]-b[j+1])+Math.abs(a[i+2]-b[j+2])<=24};
  const M=new Uint8Array(N);F.forEach(fr=>{for(let y=0;y<h;y++)for(let x=0;x<w;x++)if(!same(fr.px,(y*w+x)*4,S.px,pxAt(S,x,y)))M[y*w+x]=1});
  const G=new Uint8Array(N);for(let y=0;y<h;y++)for(let x=0;x<w;x++)if(M[y*w+x])for(let b=-1;b<=1;b++)for(let a=-1;a<=1;a++){const X=x+a,Y=y+b;if(X>=0&&Y>=0&&X<w&&Y<h)G[Y*w+X]=1}
  const A=new Uint8Array(N),seen=new Uint8Array(N);let any=false;
  for(let p0=0;p0<N;p0++){if(!G[p0]||seen[p0])continue;const comp=[p0];seen[p0]=1; // one moving part (8-connected, with its 1 px ring)
    for(let q=0;q<comp.length;q++){const x=comp[q]%w,y=(comp[q]/w)|0;for(let b=-1;b<=1;b++)for(let a=-1;a<=1;a++){const X=x+a,Y=y+b,r=Y*w+X;if(X>=0&&Y>=0&&X<w&&Y<h&&G[r]&&!seen[r]){seen[r]=1;comp.push(r)}}}
    // carries if the steps touch at most a small edge of it (the King's cape hem by his legs); there the walk wins
    const ok=Ws.every(W=>W.px&&comp.filter(r=>!same(W.px,pxAt(W,r%w,(r/w)|0),S.px,pxAt(S,r%w,(r/w)|0))).length<=comp.length*0.15);
    if(ok)comp.forEach(r=>{if(M[r]){A[r]=1;any=true}})}
  if(!any)return null;const C={};
  return(i,j)=>{const key=i*64+j;if(C[key])return C[key];const W=Ws[j],px=new Uint8ClampedArray(N*4);
    for(let y=0;y<h;y++)for(let x=0;x<w;x++){const o=(y*w+x)*4,s=pxAt(W,x,y);if(A[y*w+x]&&(!W.px||same(W.px,s,S.px,pxAt(S,x,y)))){for(let c=0;c<4;c++)px[o+c]=F[i].px[o+c]}else if(s>=0)for(let c=0;c<4;c++)px[o+c]=W.px[s+c]}
    return C[key]=pxPic(px,w,h)}}
// The King and anything else on a plain stand + step walk (mkWalk): its loop frame over this moment's walk frame, or null.
function idleWalkFrame(m,img){const I=MOB_IDLE_IMG[m.def.img];if(!I||I.d8||!img.steps||m.state!=='idle')return null;
  if(I.cw===undefined)I.cw=idleCarry(I.f,img,[img,img.steps[0],img.steps[1]]);if(!I.cw)return null;
  const f=Math.floor(m.walk*6)%4;return I.cw(mobIdleIdx(m,I),f===1?1:f===3?2:0)}
const MOB_NS_ON=!/[?&]mobns=0\b/.test(location.search),NS_IMG={};
if(MOB_NS_ON&&typeof MOB_NS!=='undefined')Object.keys(MOB_NS).forEach(k=>{const D=MOB_NS[k],pal=Object.assign({},PAL,D.pal);
  NS_IMG[k]={s:{stand:mk(D.s.stand,pal),walk:D.s.walk.map(r=>mk(r,pal))},n:{stand:mk(D.n.stand,pal),walk:D.n.walk.map(r=>mk(r,pal))}}});
// Which view a mob shows ('' side-on, 's' front, 'n' back), from how it really moved (pixels a second, smoothed over about
// a fifth of a second so a target wiggling side to side doesn't flip it), so a guest's copy that the host's updates slide
// along turns too. side: attack poses, wind-ups, casts, howls, stuns, sleep are drawn side-on so fights face the target.
// Being in reach only counts while it's standing there biting: still running after you, it keeps its running view and its
// legs keep moving (owner, Dec 6: wolves flicked side-on and slid with frozen legs when they caught up to a moving player).
// Mostly up/down = front/back, mostly left/right = side: in at 50 degrees, out below 40 (mobNsDir), so a little sideways
// drift never flips it. Standing still keeps the last view, except a mob standing in a fight turns side-on.
// m._mv: is it really moving right now (drives the walk legs for every mob, not just these).
const MOB_NS_IN=50,MOB_NS_OUT=40,MOB_MOVE_SPD=6;
function mobNsDir(cur,vx,vy){const a=Math.atan2(Math.abs(vy),Math.abs(vx))*180/Math.PI;if(cur?a<MOB_NS_OUT:a<=MOB_NS_IN)return'';return vy>0?'s':'n'}
function mobMoveTrack(m){const V=m._nsv||(m._nsv={x:m.x,y:m.y,t:time,vx:0,vy:0,ns:''}),dt=time-V.t,dx=m.x-V.x,dy=m.y-V.y;
  V.x=m.x;V.y=m.y;V.t=time;
  if(Math.hypot(dx,dy)>12){V.vx=V.vy=0;V.ns='';V.d8='';return m._mv=false} // a jump (respawn, knockback snap), not a step
  if(dt>0&&dt<0.5){const k=1-Math.exp(-dt/0.2);V.vx+=(dx/dt-V.vx)*k;V.vy+=(dy/dt-V.vy)*k}
  return m._mv=Math.hypot(V.vx,V.vy)>MOB_MOVE_SPD}
function mobNsView(m,side){const V=m._nsv,mv=m._mv;
  if(side||(m.near>0&&!mv))return V.ns='';
  if(mv)V.ns=mobNsDir(V.ns,V.vx,V.vy);else if(m.state==='chase'&&!(m.near>0))V.ns='';
  return V.ns}
// Eight directions (wolf pilot round 4, owner OK'd Dec 13; W5 the same day: boar, small and big rats, Gnawbone, beetles,
// Ironshell; js/data/mob_dirs.js from tools/wolf_export.py): they walk in 8 directions and bite toward where you are. Same smoothed velocity as
// above: within 22.5 degrees of flat = side, past 67.5 = front or back, the diagonals between; it only changes band once
// it's 6 degrees past the line, so it never flickers. Facing left is the right view mirrored, except Old Scar, who has his
// own left views (his blind eye is always his right eye). ?mobns=0 turns it off with the front/back views (today's look).
const DIR_IMG={};
if(MOB_NS_ON&&typeof MOB_DIRS!=='undefined')Object.keys(MOB_DIRS).forEach(k=>{const D=MOB_DIRS[k],pal=Object.assign({},PAL,D.pal),v={},b={};
  Object.keys(D.v).forEach(d=>{const q=D.v[d];if(!q.walk&&q.wp){q.walk=q.wp.map(P=>dirPatch(q.stand,P));delete q.wp} // CULT8: a 12-frame walk stored as patches over the stand
    v[d]={stand:mk(q.stand,pal),walk:q.walk.map(r=>mk(r,pal))};if(q.stand2)v[d].stand2=mk(q.stand2,pal);
    if(q.idle)v[d].idle=q.idle.map(P=>mk(dirPatch(q.stand,P),pal));if(q.pop)v[d].pop=(l,j)=>{const c=v[d]._pop||(v[d]._pop={}),n=l*4+j;return c[n]||(c[n]=mk(dirPatch(q.walk[j],q.pop[l][j]),pal))}});
  const one=F=>({im:mk(F.rows,pal),rows:F.rows,ox:F.ox,by:F.by}); // the chanter's 'lift' is a list (his censer rising, CULT8)
  Object.keys(D.b).forEach(d=>{b[d]={};Object.keys(D.b[d]).forEach(s=>{const F=D.b[d][s];b[d][s]=Array.isArray(F)?F.map(one):one(F)})});
  const r={};if(D.r)Object.keys(D.r).forEach(d=>{r[d]=D.r[d].map(F=>({im:mk(F.rows,pal),ox:F.ox,by:F.by}))}); // Old Scar's rend per direction (W5)
  DIR_IMG[k]={v:v,b:b,pal:pal,r:D.r?r:null,rt:D.rt,por:D.por,sh:D.sh,keep:D.keep,lifts:D.lifts,at:D.at,lt:D.lt};
  if(D.wms){let t=0;DIR_IMG[k].wk={end:D.wms.map(ms=>(t+=ms/1000)),len:D.wms.reduce((a,b)=>a+b,0)/1000}} // 12-frame walks (the chanter, the summoner, Tallow) at their own timings
  if(D.ims){let t=0;DIR_IMG[k].idl={end:D.ims.map(ms=>(t+=ms/1000)),len:D.ims.reduce((a,b)=>a+b,0)/1000}}
  if(D.skull){const s=DIR_IMG[k].skull={};Object.keys(D.skull).forEach(f=>{s[f]=mk(D.skull[f],pal)})}});
// The ashcaller (ASH9, owner OK'd Dec 18): his whirl of ash and embers is drawn here, not stored (it was most of his pictures), on its own
// clock standing or walking; his Ash Bolt cast in all 8 views (c); rows kept to see where his robe is (ash goes only where nothing is drawn).
// CULT8: every chapel caster's casts per view too, c[dir][kind] (kind: castKind / castPlay's name), and where his spell leaves him (ho).
Object.keys(DIR_IMG).forEach(k=>{const D=MOB_DIRS[k],I=DIR_IMG[k];if(D.ho)I.ho=D.ho;
  if(D.c){I.c={};const f=F=>({im:mk(F.rows,I.pal),ox:F.ox,by:F.by});Object.keys(D.c).forEach(d=>{I.c[d]={};Object.keys(D.c[d]).forEach(n=>{I.c[d][n]={h:D.c[d][n].h.map(f),r:D.c[d][n].r.map(f)}})})}
  if(!D.wh||!Object.keys(D.wh).length)return;I.wh=D.wh;I.far=D.far;
  Object.keys(D.v).forEach(d=>{const q=D.v[d],v=I.v[d],R=v.rows=new Map([[v.stand,q.stand]]);q.walk.forEach((r,j)=>R.set(v.walk[j],r));q.idle.forEach((P,j)=>R.set(v.idle[j],dirPatch(q.stand,P)))})});
// A picture with a patch laid on it (tools/wolf_export.py): [rows up from the ground, left column, letters], '.' wipes.
function dirPatch(rows,P){const h=P.reduce((a,q)=>Math.max(a,q[0]+1),rows.length),w=rows[0].length,o=[];for(let i=rows.length;i<h;i++)o.push('.'.repeat(w));
  rows.forEach(r=>o.push(r));P.forEach(([u,x,s])=>{const y=h-1-u;o[y]=o[y].slice(0,x)+s+o[y].slice(x+s.length)});return o}
// Idle loops drawn on the 8-direction side stand (ID1): built here, once DIR_IMG exists. 'w': a monster's own left frames.
if(typeof MOB_IDLE!=='undefined')Object.keys(MOB_IDLE).forEach(k=>{const D=MOB_IDLE[k];if(!D.d8||!DIR_IMG[k])return;const pal=Object.assign({},PAL,D.pal);
  const f=D.f.map(r=>mk(r,pal)),V=DIR_IMG[k].v;if(!idleMatches(k,f[0],V.e.stand)){console.warn('idle loop skipped (picture changed):',k);return}
  let t=0;const I={f,d8:1,end:D.ms.map(ms=>(t+=ms/1000)),len:D.ms.reduce((a,b)=>a+b,0)/1000};
  if(D.w&&V.w){I.w=D.w.map(r=>mk(r,pal));if(!idleMatches(k,I.w[0],V.w.stand)){console.warn('idle loop (left) skipped:',k);I.w=null}}
  I.ce=idleCarry(I.f,V.e.stand,V.e.walk);I.cw=I.w?idleCarry(I.w,V.w.stand,V.w.walk):null;MOB_IDLE_IMG[k]=I});
// The idle picture for an 8-direction animal standing (or strolling, out of a fight) side-on, or null. d: its view, p: dirPick.
function dirIdle(m,d,p,mmv){const DV=DIR_IMG[m.def.img];if(DV.idl){ // two-legged (M8): its own loop in every direction; the King's head pop carries on as he strolls
    if(mmv&&(m.state!=='idle'||!p.v.pop))return null;const i=mobIdleIdx(m,DV.idl);if(!mmv)return p.v.idle[i];
    return DV.lifts[i]<0?null:p.v.pop(DV.lifts[i],Math.floor(m.walk*6)%4)}
  const I=MOB_IDLE_IMG[m.def.img];if(!I||!I.d8||(d!=='e'&&d!=='w'))return null;
  const own=d==='w'&&!p.flip,fr=own?I.w:I.f;if(!fr)return null;const i=mobIdleIdx(m,I);if(!mmv)return fr[i];
  const c=own?I.cw:I.ce;return c&&m.state==='idle'?c(i,Math.floor(m.walk*6)%4):null}
// The ashcaller's whirl (tools/dir_ashcaller.py whirl(), dot for dot; Python rounds halves to even): rising out of his palm (hx, hy),
// bent back by blow as he moves. -> [near his palm, the rest] as Maps "x,y" -> letter.
function pyRound(x){const f=Math.floor(x);return x-f===0.5?(f%2?f+1:f):Math.round(x)}
function ashWhirl(hx,hy,i,bx,by){const a=new Map([[hx+','+(hy-2),'G'],[(hx-1)+','+(hy-2),'g'],[(hx+1)+','+(hy-2),'g'],[hx+','+(hy-3),'g']]),b=new Map();
  for(let n=0;n<22;n++){const up=(n/22+i/12)%1,y=hy-3-pyRound(up*(15-4*Math.abs(bx)+3*by)),t=up*9+n*2.1;
    const x=hx+pyRound(Math.sin(t)*(1+up*(4.2-1.4*Math.abs(bx))))-pyRound(bx*13*Math.pow(up,1.4)),c=up<0.2?'G':up<0.5?'g':up<0.8?'Z':'z',q=up<0.3||!bx?a:b;
    if(!q.has(x+','+y)||c==='g'||c==='G')q.set(x+','+y,c);if(n%3===0&&up>0.25)q.set((x+1)+','+y,up>0.5?'Z':'g')}
  return[a,b]}
const ASH_GO={s:[0,1],se:[1,1],e:[1,0],ne:[1,-1],n:[0,-1],nw:[-1,-1],w:[-1,0],sw:[-1,1]};
// Which whirl pixels go behind his body and which in front, for the picture dwf about to be drawn: [behind, front] as [x, y, colour] lists.
function ashWhirlAt(m,D,dwf,mmv){const v=dwf.flip?dwf.d.replace('w','e'):dwf.d,V=D.v[v],rows=V.rows&&V.rows.get(dwf.im);if(!rows||!D.wh[v])return null;
  const ph=((m.hx||0)*0.37+(m.hy||0)*0.61)%D.idl.len,t=(time+ph)%D.idl.len;let i=0;while(i<D.idl.end.length-1&&t>=D.idl.end[i])i++; // the idle clock (mobIdleIdx), no sound
  const dn=!mmv&&dwf.im===V.idle[i]&&i>=3&&i<=8?1:0,g=mmv?ASH_GO[v]:[0,0],n=Math.hypot(g[0],g[1])||1,W=ashWhirl(D.wh[v][0],D.wh[v][1]+dn,i,g[0]/n,g[1]/n);
  const half=rows[0].length>>1,bottom=rows.length-1,body=(x,y)=>{const r=rows[bottom+y];return r&&r[half+x]&&r[half+x]!=='.'},P=c=>{const [x,y]=c[0].split(',').map(Number);return[dwf.flip?-x:x,y,c[1]]};
  if(D.far.indexOf(v)>=0){const all=new Map([...W[1],...W[0]]);return[[...all].map(P),[]]}
  return[[...W[1]].map(P),[...W[0]].filter(([k,c])=>{if(c==='g'||c==='G')return true;const [x,y]=k.split(',').map(Number);return !W[1].has(k)&&!body(x,y)}).map(P)]}
function ashPaint(L,m,pal){const X=Math.round(m.x),Y=Math.round(m.y+1)-1;L.forEach(([x,y,c])=>{lx.fillStyle=pal[c];lx.fillRect(X+x,Y+y,1,1)})}
// His cast toward whoever it's for, in the view he's turned (castFrame's clock, js/anim.js), or null.
function dirCast(m,D,pf){if(!D.c||!pf)return null;const C=MOB_CAST_IMG[m.def.img];if(!C)return null;let f=null,k=null;
  if(m.casting){k=castKind(m.casting);const A=k&&C[k];if(!A)return null;const j=A.h.indexOf(pf);if(j>=0)f=['h',j,A.h.length]}
  else if(m.cpK&&C[m.cpK]){k=m.cpK;const j=C[k].r.indexOf(pf);if(j>=0)f=['r',j,C[k].r.length]}
  if(!f)return null;const d=mobDirView(m),q=D.c[d]&&D.c[d][k],L=q&&q[f[0]];if(!L||!L.length)return null; // a cast with no view of its own keeps its side picture
  const p=dirPick(D,d);return{f:L[Math.min(L.length-1,Math.floor(f[1]*L.length/f[2]))],sw:p.v.stand.w,flip:p.flip,view:d}}
// The rite at the Ring of Ash (js/world.js RITE): a chanter's counted beat (censer down a while, then raised on its chain
// through his chant pictures, held, and lowered back), or Tallow kindling a spark between his raised hands (his bolt's first
// two pictures, there and back, in RITE.kindle). Null between beats, so his own idle plays. Facing: mobDirView.
const RITE_BEAT=[[1.1,-1],[0.22,0],[0.22,1],[0.22,2],[0.6,3],[0.22,2],[0.22,1],[0.22,0]]; // [seconds, chant picture or -1 = his idle]
function riteCast(m,D){if(!D.c||!riteOn(m))return null;const d=mobDirView(m),q=D.c[d];if(!q)return null;const p=ritePhase(m);let L=null,i=-1;
  if(m.def.img==='chanter'){L=q.chant&&q.chant.r;let e=p*(RITE_BEAT.reduce((a,b)=>a+b[0],0)/RITE.cyc);for(const b of RITE_BEAT){if(e<b[0]){i=b[1];break}e-=b[0]}}
  else if(m.def.img==='acolyte'&&p>=RITE.kindle[0]&&p<RITE.kindle[1]){L=q.bolt&&q.bolt.h;const k=(p-RITE.kindle[0])/(RITE.kindle[1]-RITE.kindle[0]);i=k<0.25||k>=0.8?0:1}
  if(!L||i<0||!L[i])return null;return{f:L[i],sw:D.v[d]?D.v[d].stand.w:D.v[d.replace('w','e')].stand.w,flip:false,view:d}}
// The walking picture: four steps on the walk clock (6 a second), or a 12-frame walk at its own timings (wk, CULT8).
function dirWalk(D,V,m){const W=D.wk;if(!W)return V.walk[Math.floor(m.walk*6)%4];const t=m.walk%W.len;let i=0;while(i<W.end.length-1&&t>=W.end[i])i++;return V.walk[i]}
const DIR8_EDGE=[22.5,67.5],DIR8_HYS=6;
function mobDir8(cur,vx,vy){const a=Math.atan2(Math.abs(vy),Math.abs(vx))*180/Math.PI;let band=a<DIR8_EDGE[0]?0:a<DIR8_EDGE[1]?1:2;
  const cb=!cur?-1:cur==='e'||cur==='w'?0:cur.length===2?1:2;
  if(cb>=0&&Math.abs(band-cb)===1&&Math.abs(a-DIR8_EDGE[Math.min(band,cb)])<DIR8_HYS)band=cb; // just over the line: stay
  const ew=vx<0?'w':'e',ns=vy>0?'s':'n';return band===0?ew:band===1?ns+ew:ns}
// Facing a target that stands at (dx, dy) from it: mostly above = back, mostly below = front (past ~50 degrees), else side.
function mobFaceDir(dx,dy,dir){return Math.abs(dy)>Math.abs(dx)*1.2?(dy>0?'s':'n'):((dx||dir||1)<0?'w':'e')}
// Which view to walk or stand in. Running keeps its running view (legs moving); standing in a fight faces the target
// (front, back or side, the same pick as its bites); a chaser that has stopped turns side-on; otherwise it keeps its view.
function mobDirView(m){const V=m._nsv;
  if(m.casting&&DIR_IMG[m.def.img].keep){const P=m.casting.foe||player;V.d8=mobDir8(V.d8,P.x-m.x,P.y-m.y)} // the King turns to whoever his bone is for
  else if(m._mv)V.d8=mobDir8(V.d8,V.vx,V.vy);
  else if(m.near>0&&m.aimX!==undefined)V.d8=mobFaceDir(m.aimX-m.x,m.aimY-m.y,m.dir);
  else if(riteOn(m)){const R=riteRing(m);V.d8=mobDir8(V.d8,R.x-m.x,R.y-m.y)} // chanting at the Ring of Ash: faces the circle (js/world.js)
  else if(m.state==='chase'&&DIR_IMG[m.def.img].keep)V.d8=mobDir8(V.d8,player.x-m.x,player.y-m.y); // the King, out of reach, keeps facing you
  else if(m.state==='chase'||!V.d8)V.d8=m.dir<0?'w':'e';
  return V.d8}
// How far ahead of him, left or right, the way he's turned (the King's thrown bone): 1 = right, 0 = toward or away from you.
function mobFaceX(m){const D=DIR_IMG[m.def.img],d=D&&D.keep&&m._nsv&&m._nsv.d8;return d?({e:1,w:-1,n:0,s:0}[d]!==undefined?{e:1,w:-1,n:0,s:0}[d]:d[1]==='e'?0.5:-0.5):m.dir}
// A view's picture: the view itself, or the right-facing one mirrored. Returns {im, flip}.
function dirPick(D,d){if(D.v[d])return{v:D.v[d],flip:false};return{v:D.v[d.replace('w','e')],flip:true}}
// Draw a frame of a view with its left edge where the stand's would be (+ ox), feet on the ground row; mirrored by the stand.
function drawDirFrame(im,sw,ox,by,x,y,flip){const L=Math.round(x)-(sw>>1),dx=flip?L+sw-im.w-ox:L+ox;lx.drawImage(flip?im.f:im.c,dx,Math.round(y)-im.h+(by||0))}
// The bite frame for this moment (the same clock as poseFrame: pf is what poseFrame picked), or null for anything else
// (Old Scar's rend, casts and howls keep their side pictures).
function dirBite(m,D,pf){const P=MOB_POSE_IMG[m.def.img];if(!pf||!P)return null;
  let s=pf===P.wind2&&D.b.e.wind2?'wind2':pf===P.wind||pf===P.wind2?'wind':pf===P.smear||pf===P.smear0?'smear':pf===P.hit?'hit':pf===P.rec?'rec':null;if(!s)return null;
  if(s==='wind'&&D.b.e.rise&&m.atk>mobT(m.def.img)[0]/2)s='rise'; // the Bride: her claws on the way up for the first half, so nothing is held still
  const sw=m.swT>0&&m.swx!==undefined,dx=sw?m.swx:(m.aimX!==undefined?m.aimX-m.x:m.dir),dy=sw?m.swy:(m.aimY!==undefined?m.aimY-m.y:0);
  let f=mobFaceDir(dx,dy,m.dir);const pv=m._bf; // W5b (owner Dec 14: Gnawbone "had no eye" for a moment mid-bite): near the ~50 degree line
  // the bite flipped between side and back (no eye) as you moved; now it only crosses side <-> front/back when clearly past it
  if(pv&&pv!==f){const vt=f==='s'||f==='n',wv=pv==='s'||pv==='n',ax=Math.abs(dx),ay=Math.abs(dy);if(vt!==wv&&(vt?ay<ax*1.5:ay>ax*0.95))f=pv}
  m._bf=f;
  if(f==='w'&&D.b.w)return{f:dirLift(m,D.b.w,s),sw:D.v.w.stand.w,flip:false,view:f,beat:s}; // Gnawbone's own left bites (his marks stay on his side); every cultist's own left swings
  const d=f==='w'?'e':f,flip=f==='w';
  return{f:dirLift(m,D.b[d],s),sw:D.v[d].stand.w,flip:flip,view:f,beat:s}}
// The chanter (CULT8): his censer rises on its chain over the first part of the wind-up (lift, lt seconds each), then the held wind
// picture for the last EATK_T beat; the whole attack takes as long as before.
function dirLift(m,B,s){if(s!=='wind'||!B.lift)return B[s];const D=DIR_IMG[m.def.img];let e=mobT(m.def.img)[0]-m.atk;
  for(let i=0;i<B.lift.length;i++){if(e<D.lt[i])return B.lift[i];e-=D.lt[i]}return B.wind}
// Old Scar's rend toward his target (W5): the same clock as the side rend in js/anim.js, his own left drawings facing left.
function dirRend(m,D){if(!D.r||m.rendAt==null||!(m.swT>0))return null;let e=time-m.rendAt,i=0;for(;i<D.rt.length-1;i++){if(e<D.rt[i])break;e-=D.rt[i]}
  const sw=m.swx!==undefined,f=mobFaceDir(sw?m.swx:m.dir,sw?m.swy:0,m.dir);
  return{f:D.r[f][i],sw:D.v[f]?D.v[f].stand.w:D.v.e.stand.w,flip:false,view:f}}
IMG.wisp=mk(WISP_SPR[0],WISP_PAL);IMG.wisp2=mk(WISP_SPR[1],WISP_PAL);IMG.gwisp=mk(GWISP_SPR[0],GWISP_PAL);IMG.gwisp2=mk(GWISP_SPR[1],GWISP_PAL);
// Candle wisp (v0.63, Malrec's Candle Wake): the ash wisp's flame in pale candle gold, so it reads as a different thing to chase.
IMG.cwisp=mk(WISP_SPR[0],Object.assign({},WISP_PAL,{k:'#4a3a10',y:'#ffd070',Y:'#fff0b0',s:'#a89a70'}));IMG.cwisp2=mk(WISP_SPR[1],Object.assign({},WISP_PAL,{k:'#4a3a10',y:'#ffd070',Y:'#fff0b0',s:'#a89a70'}));
// Default skin: lay each weapon over the shared body, then colour it from the class's SKINS entry.
function mkSkin(id){
  const sk=SKINS[id];if(!sk)return null;
  const rows=BASE_BODY.map(r=>r.split(''));
  (sk.weapons||[]).forEach(w=>(WEAPONS[w]||[]).forEach((r,j)=>{for(let i=0;i<r.length;i++)if(r[i]!=='.')rows[j][i]=r[i]}));
  return mk(rows.map(r=>r.join('')),Object.assign({},PAL,{h:sk.hair,b:sk.body,B:sk.shade,t:sk.trim,u:sk.boots,v:sk.glow||'#ffffff',q:sk.shield||'#6a82b0'}));
}
// Rags (gear tier 0): head + body + starter weapon on a 20x24 grid, coloured from RAGS. Also makes two
// walk frames where one foot lifts a pixel (feet are columns 4-7 and 10-13), so legs move instead of the whole body bobbing.
// ---------- Gear looks by zone (character lane, owner Nov 27; js/data/looks.js from tools/gear_looks.py) ----------
// What you wear shows: a worn chest or head item swaps that part's colours for its zone's look. The swapped letters become
// stand-in letters (1-5 head, 6-9 @ # $ % chest) so head colours apply only above the shoulders and chest colours only below.
// lk = {chest: zone look, head: zone look}; 0 or missing = rags.
// Legs (owner, Nov 28, legs draft 2): a blue or better legs item colours the trousers (w) and the boots (O in the bottom
// four rows; gloves and boots are stats only, so the boots come with the legs). Stand-ins: ! trouser, ? its lit pixel
// (every third pixel), & boot. Robes keep their thin strip of trouser.
const LOOK_HEAD='12345',LOOK_CHEST='6789@#$%';
function dress(rows,cls,lk){const L=GEAR_LOOKS[cls];if(!L||!lk)return rows;
  const hl=Object.keys((L.head||{})[lk.head]||{}),cl=Object.keys((L.chest||{})[lk.chest]||{}),lg=lk.legs&&LEG_LOOKS[cls]&&LEG_LOOKS[cls][lk.legs];
  if(!hl.length&&!cl.length&&!lg)return rows;
  let hy=rows.findIndex(r=>r.indexOf('H')>=0||r.indexOf('n')>=0);if(hy<0)hy=0;   // first row with clothes = the shoulders
  const H=rows.length;
  return rows.map((r,y)=>{let o='';for(let x=0;x<r.length;x++){const c=r[x];
    if(lg&&c==='w'){o+=(x+y)%3?'!':'?';continue}if(lg&&c==='O'&&y>=H-4){o+='&';continue}
    const i=y<hy?hl.indexOf(c):cl.indexOf(c);o+=i<0?c:(y<hy?LOOK_HEAD:LOOK_CHEST)[i]}return o})}
function dressPal(cls,lk){const L=GEAR_LOOKS[cls],p={};if(!L||!lk)return p;
  Object.values((L.head||{})[lk.head]||{}).forEach((v,i)=>p[LOOK_HEAD[i]]=v);
  Object.values((L.chest||{})[lk.chest]||{}).forEach((v,i)=>p[LOOK_CHEST[i]]=v);
  const lg=lk.legs&&LEG_LOOKS[cls]&&LEG_LOOKS[cls][lk.legs];if(lg){p['!']=lg[0];p['?']=lg[1];p['&']=lg[2]}return p}
// The looks you wear (head, chest, legs) from an equipment list (yours or another player's).
function gearLk(eq){return{chest:slotLook(eq,'chest'),head:slotLook(eq,'head'),legs:slotLook(eq,'legs')}}
// The look a slot shows (owner, Nov 27): white and green show nothing (rags); blue shows its zone's look (zl, Zone 1 when it
// has none); pink shows the colours of the boss it came from (GEAR_MAKER), so you can tell where gear was won.
function slotLook(eq,sl){const id=eq&&eq[sl],it=id&&ITEMS[id];if(!it)return 0;
  if(it.rar==='named')return GEAR_MAKER[id]||it.zl||1;return it.rar==='rare'?(it.zl||1):0}
// True when a weapon is drawn in your hand (an equipped weapon with a look, on a class that holds one; never the Monk).
// Shields and armor buffs you can see on a body (Defensive Stance, Barkskin, Divine Aura, Mana Shield): the same specks on you
// and on a teammate (MP1, owner Dec 15). The mask goes out with your state (js/net.js): 1 stance, 2 bark, 4 aura, 8 mana shield, 16-48 how many bones are left (Bone Shield), 64 his pet is on fire (Burnout).
// Divine Aura's ring opens out of the Cleric's hands as he spreads his arms (arm.sk.aura, js/anim.js auraOpen), then stays as always.
const buffMask=()=>{const b=player.buffs;return (b.stance>0?1:0)|(b.bark>0?2:0)|(b.aura>0?4:0)|(b.mshield>0?8:0)|(b.bones>0&&player.soakB==='bones'?Math.min(3,player.soakN)<<4:0)|(b.burnout>0?64:0)};
// The half of a look that lies behind him, drawn just before he is.
function buffBack(e,m){if(m&48&&p8Own(e===player?CLS:e.cls,'bones'))boneRing(e,m>>4&3,true)}
// Divine Aura: the ring (wider and doubled as he grows) and, from the second step, the halo over his hood, both for as long as it lasts.
const AURA_R=[[8,10,16],[10,12,48],[14,17,70]];
function buffLook(e,m){if(!m)return;const own=id=>p8Own(e===player?CLS:e.cls,id),x=Math.round(e.x),y=Math.round(e.y),t4=Math.floor(time*4);
  if(m&1&&t4%2===0){lx.fillStyle='#c9a227';lx.fillRect(x-7,y-12,1,1);lx.fillRect(x+7,y-12,1,1)}
  if(m&2&&t4%4===0){lx.fillStyle='#a07850';lx.fillRect(x-6,y-10,1,1);lx.fillRect(x+6,y-6,1,1)}
  if(m&4&&auraOpen(e)){const k=auraOpen(e),st=own('aura')?growStep(e,'aura'):0,[rx,ry,n]=AURA_R[st];
    const ring=(q,c,o)=>{lx.fillStyle=c;for(let a=0;a<n;a++){if(st?(a+o+Math.floor(time*8))%5===0:(a+Math.floor(time*8))%2)continue;const an=a/n*Math.PI*2;if(q<1&&Math.sin(an)<-0.5)continue; /* room for the halo */lx.fillRect(Math.round(e.x+Math.cos(an)*rx*k*q),Math.round(e.y-7+Math.sin(an)*ry*k*q),1,1)}};
    ring(1,'#ffd27a',0);if(st>1)ring(0.84,'#c98f3a',2);if(st&&k>0.9)haloDraw(e,st)}
  if(m&48&&own('bones'))boneRing(e,m>>4&3,false);
  if(m&8&&own('mshield'))bubbleDraw(e);else if(m&8&&t4%2===0){lx.fillStyle='#7dbbff';lx.fillRect(x-7,y-8,1,2);lx.fillRect(x+7,y-8,1,2)}}
function haloDraw(e,st){const d=e.p8v==='e'?1:e.p8v==='w'?-1:0,x=Math.round(e.x)+d,y=Math.round(e.y)-19+(Math.sin(time*2.5)>0.6?-1:0),w=st>1?3:2; // a thin ring lying over his hood, floating a little
  lx.fillStyle='#ffd27a';lx.fillRect(x-w,y,w*2+1,1);if(st>1){lx.fillRect(x-w-2,y-1,2,1);lx.fillRect(x+w+1,y-1,2,1);lx.fillStyle='#fff3c4';lx.fillRect(x-w,y-2,w*2+1,1)}}
function weaponShown(){const w=inv.equip.weapon,it=w&&ITEMS[w];return !!(it&&WEAPON_LOOKS[it.wt]&&it.look&&CLASS_WEAPON[CLS])}
// Off hand (character lane, owner Nov 28: what's in the off hand is a real item that shows and comes off). Which frame set
// to draw: knights n (no shield) / plank (the base frames) / band (a blue or better shield: iron band); Rogue and Ranger n
// when nothing is in the off hand (no knife, no quiver); the Bard with a lute: L (in his hands, calm, with the strum) or B
// (slung on his back while fighting). '' = the base frames. Charms, idols and wards don't show yet.
// v0.211 (owner OK'd the slot-looks drafts, Nov 28): knights, the Rogue and the Ranger always use their bare frames (n) and
// the off-hand item is drawn on by the off-hand layer below; the Bard keeps his drawn lute (recoloured by its look).
function offKey(cls,oid,fight){const it=oid&&ITEMS[oid],P=PLAYER15[cls];if(!P)return '';
  if(cls==='bard')return it?(fight?'B':'L'):'';
  return P.n?'n':''}
// Which look the off-hand item shows (owner, Nov 28): white/green = '0' (look 1), blue = its zone's look ('1' in Zone 1;
// '2' and '3' are saved for Zone 2 and Zone 3+), pink = 'p' + its boss (the blue shape in the boss's colours). '' = none.
function offLook(cls,oid){const it=oid&&ITEMS[oid];if(!it||!(OFFHAND_LOOKS[cls]||cls==='bard'))return '';
  if(it.rar==='named')return 'p'+(GEAR_MAKER[oid]||'mal');return it.rar==='rare'?String(Math.min(3,it.zl||1)):'0'}
// ---------- Off-hand layer (v0.211, character lane; js/data/offhands.js from tools/offhand_looks.py) ----------
// Each class has one off-hand type (shield, buckler, quiver, totem, orb, skull, sprig, pendulum, spellbook, scroll, a
// second dagger), drawn at the off hand (the lowest skin pixel left of the body's middle) on every frame: shields in
// front, held items in front with the fist drawn back over the grip, the quiver behind, over the left shoulder. Swinging
// items (the Enchanter's pendulum) change frame with the walk. The Magician's book stays where it is when he stands
// (owner: his cast lifts the staff, not the book).
const OFF_SKIN='Ssx';
function gridHand(rows,ax){let b=null;for(let y=8;y<rows.length;y++){const r=rows[y];for(let x=0;x<ax-1&&x<r.length;x++)
  if(OFF_SKIN.indexOf(r[x])>=0&&(!b||y>b[1]||(y===b[1]&&x<b[0])))b=[x,y]}return b}
function gridEye(rows){for(let y=0;y<rows.length;y++){const xs=[];for(let x=0;x<rows[y].length;x++)if(rows[y][x]==='e')xs.push(x);
  if(xs.length){const m=xs.reduce((a,b)=>a+b,0)/xs.length,f=Math.floor(m);return[m-f===0.5?(f%2?f+1:f):Math.round(m),y]}}return null} // halves round to even, like the approved draft
// A picture made from rows, remembering where the off hand and the eyes are (grid = picture coordinates here).
function mkH(rows,pal,ax,hand){const im=mk(rows,pal);im.hand=hand||gridHand(rows,ax==null?rows[0].length>>1:ax);im.eye=gridEye(rows);return im}
function hexSum(h){return parseInt(h.slice(1,3),16)+parseInt(h.slice(3,5),16)+parseInt(h.slice(5,7),16)}
function pinkPal(pal,ramp){const ks=Object.keys(pal).sort((a,b)=>hexSum(pal[a])-hexSum(pal[b])),n=ks.length,o={};
  ks.forEach((k,i)=>o[k]=ramp[Math.min(4,Math.round(i*4/Math.max(1,n-1)))]);return o}
const OFF_CACHE={};
// The off-hand look for a class and look code: {mode, frames: [[x, y, colour]...] relative to the grip}.
function offData(cls,ol){const k=cls+'|'+ol;if(OFF_CACHE[k]!==undefined)return OFF_CACHE[k];const D=OFFHAND_LOOKS[cls];
  if(!D||!ol)return OFF_CACHE[k]=null;const pink=ol[0]==='p',L=D.looks[pink?1:+ol]||D.looks[1];if(!L)return OFF_CACHE[k]=null;
  const pal=pink?pinkPal(L.p,OFFHAND_PINK[ol.slice(1)]||OFFHAND_PINK.mal):L.p,grids=Array.isArray(L.g[0])?L.g:[L.g];
  const frames=grids.map(g=>{const hy=g.findIndex(r=>r.indexOf('H')>=0),hx=g[hy].indexOf('H'),pts=[];
    g.forEach((r,y)=>{for(let x=0;x<r.length;x++)if(r[x]!=='.'&&r[x]!=='H'&&pal[r[x]])pts.push([x-hx,y-hy,pal[r[x]]])});return pts});
  return OFF_CACHE[k]={mode:D.mode,frames:frames}}
// A picture with the off-hand item drawn on (fi = swing frame). The canvas grows to fit, evenly left and right (the middle
// stays the middle) and at the top; growth at the bottom is kept in by, so the feet stay on the ground.
function withOff(im,O,fi){if(!O)return im;const back=O.mode==='back',a=back?(im.eye&&[im.eye[0]-2,im.eye[1]+4]):im.hand;if(!a)return im;
  // A frame may turn the item a square turn about the grip (im.turn, degrees clockwise; the Rogue's left dagger points
  // forward on its stab): every pixel kept, only turned, so the picture stays the same.
  // im.tilt (degrees, the Rogue's diagonal down stab): after the turn, each pixel slides forward by the clean-slope offset of
  // its rows from the grip (tiltSlope / tiltOff, the same 1:1, 1:2 steps the weapon layer uses), so the blade stays straight;
  // positive = the blade end leans toward his front.
  const tn=im.turn||0,TL=im.tilt?{sg:Math.sign(im.tilt),n:tiltSlope(Math.abs(im.tilt)).n}:null,pts=O.frames[(fi||0)%O.frames.length].map(q=>tn===270?[q[1],-q[0],q[2]]:tn===90?[-q[1],q[0],q[2]]:tn===180?[-q[0],-q[1],q[2]]:q).map(q=>TL?[q[0]+tiltOff(TL,q[1]),q[1],q[2]]:q),oy=O.mode==='front'?-1:0,set=new Set(pts.map(q=>(q[0]+a[0])+','+(q[1]+a[1]+oy)));
  const ol=[];pts.forEach(q=>[[1,0],[-1,0],[0,1],[0,-1]].forEach(d=>{const x=q[0]+a[0]+d[0],y=q[1]+a[1]+oy+d[1],key=x+','+y;
    if(!set.has(key)&&!(O.mode==='held'&&x===a[0]&&y===a[1])){set.add(key+'o');ol.push([x,y])}}));
  let x0=0,x1=im.w-1,y0=0,y1=im.h-1;pts.forEach(q=>{x0=Math.min(x0,q[0]+a[0]);x1=Math.max(x1,q[0]+a[0]);y0=Math.min(y0,q[1]+a[1]+oy);y1=Math.max(y1,q[1]+a[1]+oy)});
  ol.forEach(q=>{x0=Math.min(x0,q[0]);x1=Math.max(x1,q[0]);y0=Math.min(y0,q[1]);y1=Math.max(y1,q[1])});
  const L=Math.max(0,-x0,x1-(im.w-1)),T=Math.max(0,-y0),B=Math.max(0,y1-(im.h-1)),c=document.createElement('canvas');
  c.width=im.w+2*L;c.height=im.h+T+B;const g=c.getContext('2d'),D=im.px&&new Uint8ClampedArray(c.width*c.height*4),
    px=(x,y,col)=>{g.fillStyle=col;g.fillRect(x+L,y+T,1,1);if(D)pxPut(D,c.width,x+L,y+T,rgbaOf(col))},body=()=>{g.drawImage(im.c,L,T);if(D)pxBlit(D,c.width,im.px,im.w,L,T)};
  if(back){ol.forEach(q=>px(q[0],q[1],'#0b0a0f'));pts.forEach(q=>px(q[0]+a[0],q[1]+a[1]+oy,q[2]));body()}
  else{body();ol.forEach(q=>px(q[0],q[1],'#0b0a0f'));pts.forEach(q=>px(q[0]+a[0],q[1]+a[1]+oy,q[2]));
    // the fist closes over the grip: the body's own hand pixel goes back on top, copied straight from the body picture
    // (drawImage of that one pixel, nothing read back, so it's the same in Firefox with canvas privacy on)
    if(O.mode==='held'){g.drawImage(im.c,a[0],a[1],1,1,a[0]+L,a[1]+T,1,1);if(D)pxBlit(D,c.width,im.px.subarray((a[1]*im.w+a[0])*4,(a[1]*im.w+a[0])*4+4),1,a[0]+L,a[1]+T)}}
  const f=document.createElement('canvas');f.width=c.width;f.height=c.height;const fg=f.getContext('2d');fg.translate(c.width,0);fg.scale(-1,1);fg.drawImage(c,0,0);
  return{c:c,f:f,w:c.width,h:c.height,px:D||undefined,by:(im.by||0)+B,pad:(im.pad||0)+L,hand:[a[0]+L,a[1]+T],eye:im.eye&&[im.eye[0]+L,im.eye[1]+T],dt:T}}
// Every frame of a player picture with the off hand on: standing, steps, and each pose (with its walking-leg versions).
function offAll(im,O){if(!O)return im;const o=withOff(im,O,0);o.ax=im.ax;o.fo=im.fo;o.soft=im.soft;o.steps=im.steps.map((st,i)=>withOff(st,O,i?3:1));o.poses={};
  Object.keys(im.poses||{}).forEach(k=>{o.poses[k]=im.poses[k].map((p,i)=>{const a=withOff(p.im,O,0),dx=(a.pad||0)-(p.im.pad||0);
    const sh=q=>q?[q[0]+dx,q[1]+(a.dt||0)]:null;
    return{im:a,ax:p.ax+dx,tip:sh(p.tip),head:sh(p.head),legs:p.legs.map((l,j)=>withOff(l,O,[0,1,3][j]))}})});
  return o}
function mkRags(id,wid,lk,off,ol){
  // Nobody said what's in the off hand: it's empty, as on a brand-new character (SH1). The base drawings still have the old
  // painted-on shield, dagger or quiver, which the class-pick screen used to show.
  if(off===undefined){off=offKey(id,'',false);if(ol===undefined)ol=''}
  // v0.68: the hand-drawn 15x18 look when there is one (all 14 classes); the 20x24 shrink below stays as a fallback.
  // Nov 27 (character lane): the approved draft 2 body with attack poses, built by tools/player_frames.py.
  // Owner (Nov 28): with no weapon, the empty-hand frames (e: arm hanging at the side, fists on strikes) replace the cut ones.
  // castHoldPf: robe casters get their cast hold frames as pose cx (js/anim.js), and with no off-hand item showing (ol '')
  // the open-palm off hand, standing and casting.
  const pfA=PLAYER15[id],ek=pfA&&[(off||'')+(wid?'':'e'),off||null,!wid?'e':null].find(k=>k&&pfA[k]),eh=ek?pfA[ek]:null,pf0=castHoldPf(id,eh?Object.assign({},pfA,eh,{p:Object.assign({},pfA.p,eh.p),pg:Object.assign({},pfA.pg,eh.pg)}):pfA,wid,!ol);if(pf0){const D=r=>dress(r,id,lk),pf=lk?Object.assign({},pf0,{s:D(pf0.s),a:D(pf0.a),b:D(pf0.b),p:Object.fromEntries(Object.entries(pf0.p).map(([k,v])=>[k,v.map(D)]))}):pf0;const pal=Object.assign({},RAG15_COMMON,pf.c,dressPal(id,lk));
    if(id==='bard'&&ol&&(off==='L'||off==='B'))Object.assign(pal,ol[0]==='p'?OFFHAND_LUTE_PINK:OFFHAND_LUTE[+ol]||OFFHAND_LUTE[1]); // calm lute ladder (owner, Nov 28)
    const mid=pf.s[0].length>>1,h0=gridHand(pf.s,mid),fix=id==='magician'?h0:null, // the Magician's book stays put while he casts
      oh=pf.oh,ohf=q=>{if(oh){q.hand=[oh[0],oh[1]];q.turn=oh[2]||0}return q}, // oh: where the off-hand item hangs when standing (the Rogue's near hand)
      im=ohf(mkH(pf.s,pal,mid));im.ax=mid;im.steps=[ohf(mkH(pf.a,pal,mid,fix)),ohf(mkH(pf.b,pal,mid,fix))];
    im.fo=feetX(pf.s)-(pf.s[0].length>>1); // feet column relative to the middle, for the shadow
    // Owner (Nov 27): legs froze mid-run whenever an attack or cast went off, because a pose frame carries standing (or
    // lunging) legs. Each pose frame also gets three leg versions taken from the walk cycle (standing, left foot, right
    // foot): the bottom 5 rows, columns 0-10 of the standing body (legs only; a staff foot at 11+ stays the pose's own).
    const wk=[pf.s,pf.a,pf.b];
    // ph: a pose frame that names its off hand (the Rogue's left stab reaches past the middle) and how the off-hand item turns.
    im.poses={};Object.keys(pf.p).forEach(k=>{im.poses[k]=pf.p[k].map((r,i)=>{const ax=pf.x[k][i],ph=pf.ph&&pf.ph[k]&&pf.ph[k][i],
      hf=ph?[ph[0],ph[1]]:fix&&[fix[0]+ax-mid,fix[1]+r.length-pf.s.length],tn=ph&&ph[2]||0,tl=ph&&ph[3]||0,H=q=>{q.turn=tn;q.tilt=tl;return q};
      // by: rows a frame reaches below the feet (the Monk lying flat, his leg sweep); nl: the move keeps its own legs while
      // walking (a kick or a fall can't take the walk cycle's legs). Both from tools/monk_moves.py (v0.245).
      const fim=H(mkH(r,pal,ax,hf));if(pf.by&&pf.by[k]&&pf.by[k][i])fim.by=pf.by[k][i];
      return{im:fim,ax:ax,tip:pf.pg&&pf.pg[k]&&pf.pg[k][i]?[pf.pg[k][i][0],pf.pg[k][i][1]]:null, // tip: the hand, where the channel glow sits (no weapon)
      legs:pf.nl&&pf.nl[k]?[fim,fim,fim]:wk.map(w=>H(mkH(withLegs(r,ax-mid,w),pal,ax,hf)))}})});
    const O=id==='bard'?null:offData(id,ol);return offAll(wid?armed(im,pf,id,wid):im,O)}
  const q=RAG15[id];if(q){const pal=Object.assign({},RAG15_COMMON,q.c),im=mk(q.r,pal);im.steps=[mk(q.a,pal),mk(q.b,pal)];return im}
  const c=RAGS[id];if(!c)return null;
  const W=20,g=RAG_HEADS[id].concat(RAG_BODIES[c.body]).map(r=>{const a=r.split('');while(a.length<W)a.push('.');return a});
  c.w.forEach(w=>RAG_WEAPONS[w].forEach(([y0,rows])=>rows.forEach((r,j)=>{const y=y0+j;if(!g[y])return;for(let i=0;i<r.length&&i<W;i++)if(r[i]!=='.')g[y][i]=r[i]})));
  const pal=Object.assign({},RAG_COMMON,c.c),H=g.length;
  const step=(a,b)=>{const n=g.map(r=>r.slice());for(let x=a;x<=b;x++){n[H-3][x]=g[H-2][x];n[H-2][x]=g[H-1][x];n[H-1][x]='.'}return n.map(r=>r.join(''))};
  // v0.27.2: 20x24 read too big next to doors, so shrink to 15x18 (just over the old 12x16) by dropping every 4th row/column.
  const shrink=rows=>{const sh=18,sw=15,h=rows.length,w=rows[0].length,o=[];for(let j=0;j<sh;j++){let r='';const src=rows[Math.floor(j*h/sh)];for(let i=0;i<sw;i++)r+=src[Math.floor(i*w/sw)];o.push(r)}return o};
  const im=mk(shrink(g.map(r=>r.join(''))),pal);im.steps=[mk(shrink(step(4,7)),pal),mk(shrink(step(10,13)),pal)];return im;
}
// The player's picture: the rags look by default. DEV "Old look" shows the class's previous sprite
// (or the v0.15 default skin), and "Default skin" forces the shared 12x16 body, for comparing.
// P8 pilot (Art 1, owner Dec 14 17:04: "ship it, I want to see it in game"): the Warrior in 8 directions, standing and
// walking, on foot, empty-handed or with his sword and shield (armed set, p8Arm below). Other players see it too.
// Attacks, casts, sitting and riding stay today's pictures.
// He faces the way he walks (8-way, from his smoothed movement each frame); standing still keeps that facing, turned to
// the other side if an attack faced him left/right the other way. ?p8=0 shows today's picture.
const P8_ON=!/[?&]p8=0\b/.test(location.search),P8_SIDE={e:1,se:1,ne:1,w:-1,sw:-1,nw:-1},P8_SWAP={e:'w',w:'e',se:'sw',sw:'se',ne:'nw',nw:'ne'},
  P8_KEYS=['e','se','s','sw','w','nw','n','ne'];
function p8Face(e,moving){
  if(e._p8x==null){e._p8x=e.x;e._p8y=e.y;e._p8vx=0;e._p8vy=0;e.p8v=e.p8v||(e.dir<0?'sw':'se')}
  const dx=e.x-e._p8x,dy=e.y-e._p8y;e._p8x=e.x;e._p8y=e.y;
  if(Math.abs(dx)>8||Math.abs(dy)>8){e._p8vx=e._p8vy=0;return e.p8v} // a teleport or zone change, not a step
  e._p8vx=e._p8vx*0.7+dx*0.3;e._p8vy=e._p8vy*0.7+dy*0.3; // smoothed so tap-to-walk's tile steps don't flicker the facing
  if(moving&&Math.hypot(e._p8vx,e._p8vy)>0.15){const i=((Math.round(Math.atan2(e._p8vy,e._p8vx)/(Math.PI/4))%8)+8)%8;e.p8v=P8_KEYS[i]}
  else if(!moving&&P8_SIDE[e.p8v]&&e.dir&&P8_SIDE[e.p8v]!==e.dir)e.p8v=P8_SWAP[e.p8v];
  return e.p8v}
// Who wears what: you (no e), or another player (e, from js/net.js).
function p8Gear(e,fight){if(!P8_ON||(!e&&(dev.skin||dev.old))||typeof PLAYER_DIRS==='undefined')return null;
  const cls=e?e.cls:CLS,D=PLAYER_DIRS[cls];if(!D)return null;
  const eq=e?{chest:e.ch,head:e.hd,legs:e.lg}:inv.equip,w=e?e.w:eq.weapon,it=w&&ITEMS[w],wid=it&&WEAPON_LOOKS[it.wt]&&it.look&&CLASS_WEAPON[cls]?w:'',
    oid=e?e.oh:eq.offhand,ol=offLook(cls,oid),A=D.arm,o=e||player;
  // A Bard with a lute plays it while calm (his D.L views, rapier at his hip) and slings it on his back to fight
  // (offKey). fight: his fighting set whatever he is doing.
  if(!fight&&D.L&&offKey(cls,oid,time-(o.fightT==null?-99:o.fightT)<4&&!(o.strumT>time))==='L')return{cls:cls,set:'L',D:D.L,A:D.L.arm||null,wid:'',oid:'',ol:'',lute:ol,hip:wid,lk:gearLk(eq)};
  return{cls:cls,set:'',D:D,A:A,wid:wid,oid:oid,ol:ol,lk:gearLk(eq)}}
// The colours of the lute in his hands, by its look (js/data/offhands.js).
function p8Lute(G){const l=G.lute;return!l?{}:l[0]==='p'?OFFHAND_LUTE_PINK:OFFHAND_LUTE[+l]||OFFHAND_LUTE[1]}
// The bare rapier at his left hip while he plays (D.L.arm.hip[view] = [x, y, 1 in front, angle]; owner, Dec 14: "leave the
// rapier at his hip", no scabbard). The grip pixel is drawn too: no fist closes over it.
function p8Hip(H,cls,wid){const t=ITEMS[wid],T=WEAPON_LOOKS[t.wt],L=T[t.look]||T[Math.min(4,t.look)],pts=p8Turn(t.wt,L,H[3]);pts.push([0,0,'o']);
  return{pts:pts,p:weaponPal(cls,wid),x:H[0],y:H[1],f:H[2]}}
// The off-hand looks of a class: js/data/offhands.js, or its own (arm.off, the Bard's lute on his back).
function p8Off(cls,A){return OFFHAND_LOOKS[cls]||(A&&A.off)||null}
function p8Img(view,e){
  const G=p8Gear(e);if(!G||!G.D[view])return null;const{cls,D,A,wid,oid,ol,lk}=G;
  if((wid||oid)&&(!A||(ol&&!p8Off(cls,A))))return null; // a class without its armed views yet: today's picture
  const k='p8|'+cls+G.set+(G.lute||'')+'|'+view+'|'+lk.chest+lk.head+lk.legs+'|'+wid+'|'+ol+'|'+(G.hip||'');
  if(!IMG[k]){const V=(wid?A.V:D)[view],pal=Object.assign({},RAG15_COMMON,PLAYER15[cls].c,p8Lute(G),dressPal(cls,lk)),mid=V.s[0].length>>1,
    // a shield with no sword keeps the empty-handed body (the armed one holds its fist out for the grip)
    d=(r,fi)=>{const q=dress(r,cls,lk);return wid||ol||G.hip?p8Arm(q,pal,view,A,cls,wid,ol,G.hip,fi):mkH(q,pal,mid)},im=d(V.s);
    im.steps=[d(V.a,1),d(V.b,3)];im.fo=feetX(V.s)-mid;IMG[k]=im}
  return IMG[k]}
// The armed views (Art 1, owner approved round 7, Dec 14): the sword upright in his right hand and the shield on his left
// arm, each in front of or behind the body as that view needs (PLAYER_DIRS[cls].arm, from tools/player_dirs_armed.py).
// Drawn on one grid like the approved draft: what's behind goes first, outlines only fill empty pixels, his fist closes
// over the sword's grip, the shield covers the hand. The canvas grows evenly left and right, and at the top; feet stay put.
// A weapon turned to an angle as points round the grip ([x, y, letter]; the grip pixel itself is left out: the fist closes
// over it). Blades lean pixel by pixel; a head on a shaft (mace, scepter, spear) keeps its own picture and moves with the line.
const P8_BLADE={sword:1,rapier:1,dagger:1,bow:1};
function p8Turn(wt,L,deg){const R=tiltRows(L[0],L[1],deg,!!P8_BLADE[wt]),gl=R.rows[R.gr],gx=/[oOIi]/.test(gl)?gl.search(/[oOIi]/):gl.search(/[^.]\.*$/),o=[]; // Malrec's bow has its own trim letter at the grip
  R.rows.forEach((r,y)=>{for(let x=0;x<r.length;x++){if(r[x]==='.')continue;let u=x-gx,v=y-R.gr;for(let n=((R.k%4)+4)%4;n>0;n--)[u,v]=[-v,u];
    if(u||v)o.push([u,v,r[x]])}});return o}
// Where the glow sits on a weapon whose head is off to one side (the crook's hook, WEAPON_TIP), from the fist, turned with it.
function p8Tip(wid,deg){const t=ITEMS[wid],W=typeof WEAPON_TIP!=='undefined'&&WEAPON_TIP[t.wt],o=W&&(W[t.look]||W[Math.min(4,t.look)]);if(!o)return null;
  const T=WEAPON_LOOKS[t.wt],L=T[t.look]||T[Math.min(4,t.look)],gx=L[0][L[1]].search(/[oOIi]/);
  return p8Turn(t.wt,[L[0].map((r,y)=>y===o[1]?r.slice(0,gx+o[0])+'\u0005'+r.slice(gx+o[0]+1):r),L[1]],deg).find(q=>q[2]==='\u0005')||null}
// The colour a shield shows where its drawing marks the hand (H): its wood, or whatever is painted right beside the mark.
// Something held in the off hand (a second dagger, a scroll, an orb), turned to an angle round the fist: its drawing in
// js/data/offhands.js marks the grip with H. deg 0 = as drawn there.
// fi: which swing picture, for things that hang (the Enchanter's pendulum swings as you walk).
// A held item with a front (a skull's eyes, a totem's face, a book) is drawn from the side or the back in the other views:
// arm.ov = view -> picture name, arm.og = name -> its rows for each look (owner, Dec 15). Same colours as the front.
function p8From(L,A,view,n){const g=A.ov&&A.og[A.ov[view]];return g?Object.assign({},L,{g:g[n]||g[1]}):L}
function p8Held(L,deg,fi){const g=(Array.isArray(L.g[0])?L.g[(fi||0)%L.g.length]:L.g),y=g.findIndex(r=>r.indexOf('H')>=0);
  return p8Turn('sword',[g.map(r=>r.replace(/[oOIi]/g,c=>({o:'\u0001',O:'\u0002',I:'\u0003',i:'\u0004'})[c]).replace('H','o')),y],deg||0).map(t=>[t[0],t[1],({'\u0001':'o','\u0002':'O','\u0003':'I','\u0004':'i'})[t[2]]||t[2]])}
function p8Hand(L){const r=L.g.find(r=>r.indexOf('H')>=0);return L.p.q||L.p[r[r.indexOf('H')-1]]||L.p.p||L.p.t}
function p8Arm(rows,pal,view,A,cls,wid,ol,hip,fi){
  const P=new Map(),key=(x,y)=>(x+64)*256+y+64,INK='#0b0a0f',items=[];
  rows.forEach((r,y)=>{for(let x=0;x<r.length;x++)if(r[x]!=='.'&&pal[r[x]])P.set(key(x,y),pal[r[x]])});
  if(wid){const t=ITEMS[wid],T=WEAPON_LOOKS[t.wt],L=T[t.look]||T[Math.min(4,t.look)],g=A.w[view];items.push({pts:p8Turn(t.wt,L,g[3]||0),p:weaponPal(cls,wid),x:g[0],y:g[1],f:g[2],fist:1})}
  if(ol&&A.o[view][0]==='held'){const O=p8Off(cls,A),pink=ol[0]==='p',L=p8From(O.looks[pink?1:+ol]||O.looks[1],A,view,pink?1:+ol),s=A.o[view];
    items.push({pts:p8Held(L,s[5],fi),p:pink?pinkPal(L.p,OFFHAND_PINK[ol.slice(1)]||OFFHAND_PINK.mal):L.p,x:s[1],y:s[2]+s[4],f:s[3],fist:1})}
  else if(ol){const O=p8Off(cls,A),pink=ol[0]==='p',n=pink?1:+ol,L=O.looks[n]||O.looks[1],s=A.o[view],g=s[0]==='face'?L.g:A.sh[s[0]][n],hy=g.findIndex(r=>r.indexOf('H')>=0);
    const hx=g[hy].indexOf('H'),p=pink?(A.off?Object.assign({},L.p,OFFHAND_LUTE_PINK):pinkPal(L.p,OFFHAND_PINK[ol.slice(1)]||OFFHAND_PINK.mal)):L.p,q=[];
    g.forEach((r,y)=>{for(let x=0;x<r.length;x++)if(r[x]!=='.')q.push([x-hx,y-hy,r[x]])});
    items.push({pts:q,p:Object.assign({},p,{H:p8Hand({g:L.g,p:p})}),x:s[1],y:s[2]+s[4],f:s[3]})}
  if(hip&&A.hip)items.push(p8Hip(A.hip[view],cls,hip));
  items.sort((a,b)=>a.f-b.f).forEach(q=>{const pts=new Map(),grip=q.fist?key(q.x,q.y):-1;
    q.pts.forEach(t=>pts.set(key(q.x+t[0],q.y+t[1]),q.p[t[2]]||INK));
    const had=new Set(P.keys());
    pts.forEach((c,k)=>[k+256,k-256,k+1,k-1].forEach(o=>{if(!had.has(o)&&!pts.has(o)&&o!==grip)P.set(o,INK)}));
    pts.forEach((c,k)=>{if(q.f||!had.has(k))P.set(k,c)})});
  const W=rows[0].length,H=rows.length;let x0=0,x1=W-1,y0=0,y1=H-1;P.forEach((c,k)=>{const x=(k>>8)-64,y=(k&255)-64;x0=Math.min(x0,x);x1=Math.max(x1,x);y0=Math.min(y0,y);y1=Math.max(y1,y)});
  const pad=Math.max(-x0,x1-W+1),o=[],cp={},ch={};let n=0;
  for(let y=y0;y<=y1;y++){let r='';for(let x=-pad;x<W+pad;x++){const c=P.get(key(x,y));if(!c){r+='.';continue}if(!ch[c]){ch[c]=String.fromCharCode(0x100+n++);cp[ch[c]]=c}r+=ch[c]}o.push(r)}
  const im=mk(o,cp);im.by=y1-H+1;im.pad=pad;return im}
// ---------- The main swing in 8 directions (Art 1, owner OK'd Dec 14 21:40: take B, the steel trail) ----------
// Three beats (PLAYER_DIRS[cls].arm.sw, from tools/player_dirs_swing.py): up over his right shoulder, a cut across the
// enemy (the hit lands as it starts, same moment as before), and a follow-through to the other side. It turns toward what
// he's hitting. The trail is the path the tip just took: plain steel, thin, no outline, no glow (physical hits never glow).
// Looks only: damage, timing of hits and the sim don't change. Other weapon moves still use the old poses.
// Where a shot leaves from when the class turns in 8 directions: out from his chest toward the target. Null = the old side spot.
function p8Muzzle(t){if(!p8Gear(null)||riding())return null;const dx=t.x-player.x,dy=t.y-player.y,n=Math.hypot(dx,dy)||1;return[player.x+dx/n*8,player.y-9+dy/n*7]}
function p8Dir(dx,dy){return P8_KEYS[((Math.round(Math.atan2(dy,dx)/(Math.PI/4))%8)+8)%8]}
// One quick motion when a Bard puts his rapier away or pulls it out (arm.mv.sheath: one beat, his hand over at that
// hip; owner, Dec 14: "one frame very quickly"). Looks only: an attack's own timing runs on underneath, so the
// hit lands when it always did. o._p8set: the set he was drawn in last; a gap (riding, another area) doesn't count as a change.
const P8_SHEATH=0.1;
function p8Sheath(o,e,moving){const D=PLAYER_DIRS[e?e.cls:CLS];if(!D||!D.L)return null;const G=p8Gear(e);if(!G)return null;
  if(o._p8set!=null&&o._p8set!==G.set&&time-o._p8st<0.5)o._p8sh=time;o._p8set=G.set;o._p8st=time;
  if(!(time-o._p8sh<P8_SHEATH)||time<o._p8sh)return null;
  const F=p8Gear(e,1),W=F.wid&&F.A.mv.sheath;if(!W)return null;if(o.pose)p8Aim(o,e);
  const v=o.p8v||(o.dir<0?'sw':'se'),f=Math.floor((o.walk||0)*6)%4,leg=moving?(f===1?1:f===3?2:0):0,lk=F.lk,
    k='p8h|'+F.cls+'|'+v+leg+'|'+lk.chest+lk.head+lk.legs+'|'+F.wid+'|'+F.ol,P=IMG[k]||(IMG[k]=p8Swing(F,W,v,0,leg));
  return{p8:1,im:P.im,ax:P.ax,blade:P.blade,beat:0,tip:o.dir<0?P.headL:P.head,head:o.dir<0?P.headL:P.head}}
// Which way a move goes: toward its target, picked once, at the wind-up.
function p8Aim(o,e,free){const q=o.pose;if(q.v)return;const hop=q.from&&!free&&(q.from.x!==o.x||q.from.y!==o.y)&&p8Own(e?e.cls:CLS,q.ab)&&[q.from.x,q.from.y], // a hop back: he keeps facing the spot he jumped from
    at=free?null:hop?hop:e?q.at:player.target&&!player.target.dead&&[player.target.x,player.target.y];
  q.v=at&&(at[0]!==o.x||at[1]!==o.y)?p8Dir(at[0]-o.x,at[1]-o.y):o.p8v||(o.dir<0?'sw':'se');o.p8v=q.v}
// The swing's picture for this moment ({im, ax, head, blade, beat...}, like a pose frame), or null when he isn't swinging.
// e: another player, or nothing for you.
// A cast in 8 directions (CF1 step 2; arm.cx, one beat per cast-hold frame, tools/player_dirs_wizard.py): a spell at an enemy
// points the staff where that enemy is and keeps turning with it for the whole cast; the glow sits on the staff's tip and the
// bolt leaves from there. Heals, buffs and summons keep the way he faces. With no weapon his open hand does the same (arm.cxe). Which
// frame plays when is js/anim.js (castHoldFrame, cxIdx), the same as every other caster. Looks only.
const P8_TURN=0.12; // how far past the line between two directions (radians) the enemy goes before he turns, so he never flickers
function p8Cast(e,moving){const o=e||player,c=o.cast,q=o.pose,G=(c||(q&&q.fi))&&p8Gear(e),id=c?(c.a?c.a.id:c.id):q&&q.cd&&q.cd.id||'',own=G&&G.A&&(!G.wid&&G.A.cse&&G.A.cse[id]||G.A.cs&&G.A.cs[id]),W=own||G&&G.A&&(!G.wid&&G.A.cxe||G.A.cx); // cs / cse: a spell with a cast bar drawn its own way, by ability id (same ten beats, or its own list when it has at: when each beat starts, as a share of the bar)
  if(!W||(G.ol&&!p8Off(G.cls,G.A)))return null;
  let i,aimed,at=null;
  if(c){const a=c.a;if(!e&&a.melee&&!own)return null;aimed=e?!!c.ai:castAimed(a);const L=e?+c.L||(+c.p>0.05?(+c.e||0)/c.p:2):a.cast;
    const el=e?time-(o.castT0==null?time:o.castT0):c.time;
    if(own&&own.at){i=0;while(i<own.at.length-1&&el/L>=own.at[i+1])i++}else i=castHoldFrame(el,L,aimed,e?+c.su||0:castSu(a));
    if(aimed)at=e?(c.tx!=null?[+c.tx,+c.ty]:null):a.tgt&&c.t&&!c.t.dead?[c.t.x,c.t.y]:null}
  else{i=cxIdx(o);if(i<0)return null;aimed=q.cd&&q.cd.aimed;if(aimed)at=q.at||null}
  let v=o.p8v||(o.dir<0?'sw':'se');
  if(at&&Math.hypot(at[0]-o.x,at[1]-o.y)>1){const an=Math.atan2(at[1]-o.y,at[0]-o.x),d=an-P8_KEYS.indexOf(v)*Math.PI/4;
    if(Math.abs(Math.atan2(Math.sin(d),Math.cos(d)))>Math.PI/8+P8_TURN||o._p8cx!==(c?1:2)&&!(o._p8cx===1&&!c))v=p8Dir(at[0]-o.x,at[1]-o.y)}
  o._p8cx=c?1:2;o.p8v=v;
  const f=Math.floor((o.walk||0)*6)%4,leg=moving?(f===1?1:f===3?2:0):own&&(own.at||own.kn)?W.v[v].b[i].l||0:0,lk=G.lk,
    k='p8c|'+G.cls+(own?id:'')+'|'+v+i+leg+'|'+lk.chest+lk.head+lk.legs+'|'+G.wid+'|'+G.ol,P=IMG[k]||(IMG[k]=p8Swing(G,W,v,i,leg));
  return{p8:1,faint:W.faint,dull:W.dull,im:P.im,ax:P.ax,blade:P.blade,beat:i,tip:o.dir<0?P.headL:P.head,head:o.dir<0?P.headL:P.head}}
function p8Own(cls,id){const D=P8_ON&&typeof PLAYER_DIRS!=='undefined'&&PLAYER_DIRS[cls];return !!(D&&D.arm.sk&&D.arm.sk[id])}
// A spell on himself or his pet drawn its own way (sk[id].self): it lands on no enemy, and its own light replaces the stock sparks.
function p8Self(cls,id){return p8Own(cls,id)&&!!PLAYER_DIRS[cls].arm.sk[id].self}
function p8Pose(e,moving){const o=e||player,q=o.pose;if(typeof PLAYER_DIRS==='undefined'||!P8_ON||o.sit)return null;
  const cp=p8Cast(e,moving);if(cp)return cp;if(!o.cast)o._p8cx=0;
  const sh=!o.cast&&p8Sheath(o,e,moving);if(sh)return sh;if(!q||o.cast)return null;
  const G=p8Gear(e),A=G&&G.A;let W=A&&(!G.wid&&A.ske&&A.ske[q.ab]||A.sk&&A.sk[q.ab]||(q.k==='main'&&G.wid?A.sw:A.mv&&A.mv[q.k]));if(!W)return null;if(W.no&&!G.ol)W=W.no; /* no: the same move with no shield on his arm */ // sk: a skill's own move, by ability id (tools/player_dirs_skills.py)
 let t=time-q.t0,i=0;if(t<0)return null;
  while(i<W.T.length&&t>=W.T[i])t-=W.T[i++];if(i>=W.T.length){if(!W.lie||!(o.fd>0))return null;i--} // lie: he stays in the last beat for as long as he's down (Grave Shroud)
 
  p8Aim(o,e,W.free);const v=W.turn?P8_KEYS[(P8_KEYS.indexOf(q.v)+W.turn[i])&7]:q.v; // turn: he spins, so many eighths round on each beat; free: from the way he already faces, not toward the target (Whirlwind)
  const f=Math.floor((o.walk||0)*6)%4,leg=moving?(f===1?1:f===3?2:0):W.v[v].b[i].l,lk=G.lk,
    lv=W.self?growStep(o,q.ab):0, // a self spell's light grows with his level (below, x)
    k='p8s|'+(lv||'')+G.cls+G.set+(G.lute||'')+'|'+q.k+(A.sk&&A.sk[q.ab]?q.ab:'')+'|'+v+i+leg+'|'+lk.chest+lk.head+lk.legs+'|'+G.wid+'|'+G.ol+'|'+(G.hip||''),P=IMG[k]||(IMG[k]=p8Swing(G,W,v,i,leg,lv));
  return{p8:1,st:W.step?W.step[i]:0,im:P.im,ax:P.ax+(W.step?W.step[i]:0),blade:P.blade,beat:i,tip:o.dir<0?P.headL:P.head,head:o.dir<0?P.headL:P.head}} // step: pixels he stands back from the way he faces on each beat (Phantasm)
// One layer onto the picture: an outline on empty pixels only, then the item (over the body, or only where it's empty).
function p8Lay(P,pts,front){const had=new Set(P.keys());
  pts.forEach((c,k)=>[k+256,k-256,k+1,k-1].forEach(o=>{if(!had.has(o)&&!pts.has(o))P.set(o,'#0b0a0f')}));
  pts.forEach((c,k)=>{if(front||!had.has(k))P.set(k,c)})}
// One beat of a move (W = {T, arm, v}: arm.sw is the weapon's main attack, arm.mv[pose key] any other move, bare punches
// included). W.v[view] = {top: rows 0-12 without his right arm, top2: without either arm, b: beats}. A beat:
//   a  right arm, pixels from shoulder to fist     d  weapon angle (none = no weapon drawn)   f  1 in front of him, 2 in
//   front of his off hand too, 0 behind            h  1 = that arm passes behind him           t  angle the trail runs back to
//   a2 left arm the same way (uses top2)           d2 angle of what that hand holds, f2 / h2 its layers, t2 its trail
//   p  the rest of an open right hand [[x, y, letter], ...], drawn with that arm (a bare-handed cast)
//      ('+' = more of the sleeve); p2 the same for the left arm
//   lu a lute held up for this beat [[x, y, letter], ...], in its own colours, lf 1 in front of him (the Bard's Crescendo)
//   k  [x, y, 1 in front]: what his off hand holds hangs at his
//   belt this beat, because that hand is busy (both on the staff, or clawing at the ground), instead of going in the hand of a2
//   s  [x, y] lean of the upper body               l  legs (0 stand, 1 / 2 steps, 3 = down on one knee or tucked up: lg,
//   while he stands still; on the move his legs keep walking under the lowered body)
//   tp rows 0-12 drawn just for this beat          lg rows 13-17 drawn just for this beat
//   tw 1 = a wide trail (a big swing)              tc [near, far] the trail's colours (Flame Wall's fire; steel without it)
//   r, bt  how much of a long weapon shows past the fist / behind it (it slides through his hand)
//   o  where his shield is for this beat [form, x, y, 1 in front, drop] (a bash), instead of arm.o
//   w  [x, y, angle, 1 in front, 1 in its sheath]: the weapon resting somewhere else this beat (held with the shield while he throws)
//   aw 1 = the weapon is being put away: it hits nobody this beat, so it's never drawn over an enemy in front
//   ns 1 = leave out a bow's straight string (it's drawn bent in x)
//   x  loose pixels on top [[x, y, '#colour'], ...] (a bowstring, an arrow), no outline; xb 1 = only where it's empty
//      a 4th value = only from that step of the spell's growth on (1 or 2, js/anim.js growStep; none given = all of them)
//   fr [x, y, rows]: the whole figure drawn for this beat, any size, its top-left at x, y (the Monk's kicks; o = his scroll)
//   A skill may also have no: {T, v}, the whole move drawn for someone with no shield (Defensive Stance).
//   k  [[x, y], ...] pixels that land on the enemy (a kicking leg), also drawn over an enemy standing in front of him
function p8Swing(G,W,view,beat,leg,lv){
  const{cls,D,A,wid,ol,lk}=G,SW=W.v[view],b=SW.b[beat],key=(x,y)=>(x+64)*256+y+64,[sx,sy]=b.s||[0,0],P=new Map(),
    pal=Object.assign({},RAG15_COMMON,PLAYER15[cls].c,p8Lute(G),dressPal(cls,lk)),V=(wid?A.V:D)[view],
    fr=b.fr,kn=b.l===3,
    rows=dress(fr?fr[2]:(b.tp||(b.a2&&SW.top2)||SW.top).concat(b.lg&&(!kn||leg===3)?b.lg:V['sab'[leg]||'s'].slice(13)),cls,lk).map(r=>fr&&pal['&']?r.replace(/O/g,'&'):r),INK='#0b0a0f'; // a boot in the air takes the leg piece's colour too
  (kn&&leg!==3?[13,14,15,16,17,0,1,2,3,4,5,6,7,8,9,10,11,12]:rows.map((r,y)=>y)).forEach(y=>{const r=rows[y],up=y<13;for(let x=0;x<r.length;x++)if(pal[r[x]])P.set(fr?key(x+fr[0],y+fr[1]):key(x+(up?sx:0),y+(up?sy:0)),pal[r[x]])});
  if(sy<0)for(let x=0;x<rows[12].length;x++){const c=pal[rows[12][x]];if(c&&!P.has(key(x,12)))P.set(key(x,12),c)} // leaning away: close the gap at his belt
  // an arm: bare skin, or a sleeve (W.arm = its letter) in whatever colours his chest piece has; the last pixel is the fist
  const slv=W.arm?dress(['H'+W.arm],cls,lk)[0][1]:'s',limb=q=>new Map(q.map((t,i)=>[key(t[0],t[1]),pal[i===q.length-1?(W.fist||'S'):slv]])),
    more=(m,p)=>{(p||[]).forEach(t=>m.set(key(t[0],t[1]),t[2]==='+'?pal[slv]:pal[t[2]]));return m},
    arm=b.a?more(limb(b.a),b.p):null,arm2=b.a2?more(limb(b.a2),b.p2):null,fist=b.a&&b.a[b.a.length-1],sword=new Map(),trail=new Map();let len=0,slide=[0,0];
  if(wid&&fist&&b.d!=null){const it=ITEMS[wid],T=WEAPON_LOOKS[it.wt],L=T[it.look]||T[Math.min(4,it.look)],wp=weaponPal(cls,wid);len=L[1];
    // r / bt: a long weapon sliding through his hand (the Shaman's jab): only r pixels of it reach past the fist and at most bt
    // stick out behind, whatever its length, so the point stops inside the enemy instead of coming out the far side (Dec 15).
    const ra=b.d*Math.PI/180,m=Math.max(Math.abs(Math.sin(ra)),Math.abs(Math.cos(ra))),ux=Math.sin(ra)/m,uy=-Math.cos(ra)/m,ch=b.r!=null?len-b.r:0,qx=Math.round(ux*ch),qy=Math.round(uy*ch);
    p8Turn(it.wt,L,b.d).forEach(t=>{if(b.ns&&t[2]==='s')return;const u=t[0]-qx,v=t[1]-qy;if(b.bt!=null&&-(u*ux+v*uy)/(ux*ux+uy*uy)>b.bt+0.3)return;if(u||v)sword.set(key(fist[0]+u,fist[1]+v),wp[t[2]]||INK)});
    if(ch){len=b.r;slide=[qx,qy]}
    if(b.t!=null)for(let i=0;i<=40;i++){const u=i/40,a=(b.d+(b.t-b.d)*(0.16+0.84*u))*Math.PI/180,x=fist[0]+Math.round(Math.sin(a)*len),y=fist[1]-Math.round(Math.cos(a)*len);
      let near=false;for(let p=-1;p<=1;p++)for(let q=-1;q<=1;q++)if(sword.has(key(x+p,y+q)))near=true; // a gap behind the blade, or it reads as a hook
      if(!near){trail.set(key(x,y),b.tc?b.tc[u<0.5?0:1]:u<0.5?'#a8a4b4':'#6e6a7a');
        if(b.tw&&u<0.75){const X=fist[0]+Math.round(Math.sin(a)*(len+1.4)),Y=fist[1]-Math.round(Math.cos(a)*(len+1.4));if(!sword.has(key(X,Y)))trail.set(key(X,Y),u<0.4?'#d8d4e0':'#8a8696')}}}}
  if(wid&&b.w){const it=ITEMS[wid],T=WEAPON_LOOKS[it.wt],L=T[it.look]||T[Math.min(4,it.look)],wp=weaponPal(cls,wid),R=new Map();
    // b.w[4]: put away, so the blade is in a dark leather sheath and only the hilt still shines
    const wa=b.w[2]*Math.PI/180,al=t=>t[0]*Math.sin(wa)-t[1]*Math.cos(wa);
    p8Turn(it.wt,L,b.w[2]).forEach(t=>R.set(key(b.w[0]+t[0],b.w[1]+t[1]),b.w[4]&&al(t)>1.6?(t[0]+t[1]&1?'#5a3d26':'#432c1c'):wp[t[2]]||INK));p8Lay(P,R,!!b.w[3])}
  let sh=null,shF=0,two=null;if(ol){const O=p8Off(cls,A),pink=ol[0]==='p',n=pink?1:+ol,K=O.looks[n]||O.looks[1],s=b.o||(b.k?['held',b.k[0],b.k[1],b.k[2],0,0]:A.o[view]),
    sp=pink?(A.off?Object.assign({},K.p,OFFHAND_LUTE_PINK):pinkPal(K.p,OFFHAND_PINK[ol.slice(1)]||OFFHAND_PINK.mal)):K.p;sh=new Map();shF=s[3];
    if(s[0]==='held'){const f2=b.a2&&!b.k&&b.a2[b.a2.length-1],m=f2||[s[1]+sx,s[2]+s[4]+sy]; // held: it goes where that hand goes
      p8Held(p8From(K,A,view,n),f2?b.d2||0:s[5],[0,1,3][leg]).forEach(t=>sh.set(key(m[0]+t[0],m[1]+t[1]),sp[t[2]]||INK));if(f2){two=sh;sh=null}}
    else{const g=s[0]==='face'?K.g:A.sh[s[0]][n],hy=g.findIndex(r=>r.indexOf('H')>=0),hx=g[hy].indexOf('H');
      g.forEach((r,y)=>{for(let x=0;x<r.length;x++)if(r[x]!=='.')sh.set(key(s[1]+x-hx+sx,s[2]+s[4]+y-hy+sy),r[x]==='H'?p8Hand({g:K.g,p:sp}):sp[r[x]]||INK)})}}
  if(sh&&!shF)p8Lay(P,sh,false);
  const worn=w=>{const M=new Map();w.pts.forEach(t=>M.set(key(w.x+t[0],w.y+t[1]),w.p[t[2]]||INK));p8Lay(P,M,!!w.f)};
  if(G.hip&&A.hip){const H=A.hip[view];worn(p8Hip([H[0]+sx,H[1]+sy,H[2],H[3]],cls,G.hip))} // at his hip while he plays
  if(b.lu){const M=new Map();b.lu.forEach(t=>M.set(key(t[0],t[1]),pal[t[2]]||INK));p8Lay(P,M,!!b.lf)}
  if(sh&&shF&&b.f===2){p8Lay(P,sh,true);sh=null} // the sword passes in front of his shield
  if(arm2){if(b.f2){if(two)p8Lay(P,two,true);p8Lay(P,arm2,true)}else{p8Lay(P,arm2,!b.h2);if(two)p8Lay(P,two,false)}}
  if(arm){if(b.f){p8Lay(P,sword,true);p8Lay(P,arm,true)}else{p8Lay(P,arm,!b.h);p8Lay(P,sword,false)}}
  if(sh&&shF)p8Lay(P,sh,true);
  trail.forEach((c,k)=>{if(b.f||!P.has(k))P.set(k,c)});
  // t2: the same thin trail for the dagger in his left hand (the Rogue's Rend); none when that hand is empty
  if(two&&b.t2!=null){const m=b.a2[b.a2.length-1];let n=0;two.forEach((c,k)=>{n=Math.max(n,Math.hypot((k>>8)-64-m[0],(k&255)-64-m[1]))});
    for(let i=0;i<=40;i++){const u=i/40,a=(b.d2+(b.t2-b.d2)*(0.16+0.84*u))*Math.PI/180,x=m[0]-Math.round(Math.sin(a)*n),y=m[1]+Math.round(Math.cos(a)*n);let near=false;
      for(let p=-1;p<=1;p++)for(let q=-1;q<=1;q++)if(two.has(key(x+p,y+q)))near=true;
      const k=key(x,y),c=u<0.5?'#a8a4b4':'#6e6a7a';if(near||trail.has(k))continue;if(b.f2||!P.has(k))P.set(k,c);trail.set(k,c)}}
  if(b.x)b.x.forEach(t=>{if(t[3]>(lv==null?2:lv))return;const k=key(t[0],t[1]);if(!b.xb||!P.has(k))P.set(k,t[2])});
  // What lands on the enemy, alone (with its outline and trail): drawn again over an enemy standing in front of him, so the
  // hit shows. The weapon and what the other hand strikes with; bare-handed, the arms.
  // A weapon held behind him shows only its striking end there, or its back end would cross his face (Dec 15).
  if(!b.f&&fist&&b.d!=null){const r=b.d*Math.PI/180;[...sword.keys()].forEach(k=>{if(((k>>8)-64-fist[0])*Math.sin(r)-((k&255)-64-fist[1])*Math.cos(r)<0)sword.delete(k)})}
  const B=new Map();if(b.aw)sword.clear();if(b.o&&b.o[3]&&sh&&!fr){sword.clear();p8Lay(B,sh,true)} // a bash: the shield is what lands
  if(sword.size)p8Lay(B,sword,true);if(two&&b.f2)p8Lay(B,two,true);if(!sword.size&&!two&&!b.o){if(arm&&b.f)p8Lay(B,arm,true);if(arm2&&b.f2)p8Lay(B,arm2,true)}
  trail.forEach((c,k)=>{if(!B.has(k))B.set(k,c)});
  if(b.k)b.k.forEach(t=>{const q=key(t[0],t[1]);[q,q+256,q-256,q+1,q-1].forEach(o=>{if(P.has(o))B.set(o,P.get(o))})}); // as drawn, its outline included
  const pad=14,pic=M=>{const o=[],cp={},ch={};let n=0;for(let y=-14;y<=26;y++){let r='';for(let x=-pad;x<15+pad;x++){const c=M.get(key(x,y));
      if(!c){r+='.';continue}if(!ch[c]){ch[c]=String.fromCharCode(0x100+n++);cp[ch[c]]=c}r+=ch[c]}o.push(r)}
    const im=mk(o,cp);im.f=im.c;im.by=9;return im}; // rows 18-26 hang below his feet; never mirrored: every direction has its own drawing
  const a=(b.d||0)*Math.PI/180,F=fist||[7,9],tp=len?p8Tip(wid,b.d||0):null,hx=F[0]+pad+(tp?tp[0]-slide[0]:Math.round(Math.sin(a)*len)),hy=F[1]+14+(tp?tp[1]-slide[1]:-Math.round(Math.cos(a)*len)),im=pic(P);
  return{im:im,ax:im.w>>1,blade:pic(B),head:[hx,hy],headL:[im.w-1-hx,hy]}}
// The blades that cross an enemy right now: {p8bl, x, y} joins the depth sort just in front of that enemy.
const p8Over=[];
function p8Blades(ents){let n=0;const one=(o,e)=>{const q=o.pose;if(!q||q.from&&q.ab&&p8Own(e?e.cls:CLS,q.ab)||q.ab==='consec'||q.ab==='bdraw'||p8Self(e?e.cls:CLS,q.ab))return; /* a hop away, or a spell off the ground or his own chest, lands on nobody */const s=p8Pose(e,false);if(!s||!s.beat||s.dull)return;
    let m=e?null:player.target;if(e&&q.at)mobs.forEach(k=>{if(!k.dead&&!m&&Math.abs(k.x-q.at[0])<14&&Math.abs(k.y-q.at[1])<14)m=k});
    if(!m||m.y<=o.y||m.y-o.y>40||Math.abs(m.x-o.x)>40)return;
    const b=p8Over[n]||(p8Over[n]={});n++;b.p8bl=s;b.src=o;b.x=o.x;b.y=m.y+0.1;ents.push(b)};
  if(!(player.dead>0)&&!riding()&&!(player.fd>0))one(player,null);peersHere().forEach(p=>{if(!p.mt&&!p.fd)one(p,p)})}
function playerImg(){
  if(dev.skin||(dev.old&&!C.sprite)){const k='skin_'+CLS;if(!IMG[k])IMG[k]=mkSkin(CLS)||IMG.druid;return IMG[k]}
  if(dev.old)return IMG[C.sprite];
  // Keyed by the equipped weapon too: equipping or removing one builds (once) the pictures with that weapon in hand.
  const w=inv.equip.weapon,it=w&&ITEMS[w],wid=it&&WEAPON_LOOKS[it.wt]&&it.look&&CLASS_WEAPON[CLS]?w:'',
    lk=gearLk(inv.equip),ol=offLook(CLS,inv.equip.offhand),
    off=offKey(CLS,inv.equip.offhand,time-(player.fightT==null?-99:player.fightT)<4&&!(player.strumT>time)),k='rags_'+CLS+'|'+wid+'|'+lk.chest+lk.head+lk.legs+'|'+off+ol;
  if(!IMG[k])IMG[k]=mkRags(CLS,wid,lk,off,ol)||IMG.druid;return IMG[k];
}
// ---------- Weapon layer (character lane, Nov 27; owner OK'd the draft 4 looks) ----------
// The body frames have their old weapon cut out (tools/player_frames.py) and know where the hand closes and which way the
// weapon pointed (PLAYER15 g / pg: [x, y, degrees clockwise from straight up]). The equipped weapon's look (js/data/weapons.js:
// the item's type and look tier (wt, look in items.js), named makers' colours) is turned to that angle and drawn behind the body, so the fist closes
// over the grip. No weapon equipped = empty hand. The Monk fights with his fists: his hand wraps never show.
function weaponPal(cls,wid){const cw=CLASS_WEAPON[cls],acc=cw[1],handle=cw[2],look=ITEMS[wid].look,maker=WEAPON_MAKER[wid],P=WEAPON_PAL;
  const p=Object.assign({k:'#0b0a0f'},P.base,P.look[look]);
  if(handle&&!maker){if(handle==='#24222a'){p.y='#4a4650';p.Y='#2e2c36'}p.o=handle;p.O=handle} // Shadow Knight: black hilt, dark iron guard
  if(look>=2)p.g=acc;if(maker)Object.assign(p,P.named[maker]);return p}
// One weapon turned to an angle: nearest-pixel rotation of its upright drawing about the grip, then its own outline.
// Returns {c, gx, gy}: the picture and where the grip sits in it.
// lean (owner, Nov 28: the Magician's scepter changed its picture on the cast, the Shadow Knight's hack bent the sword):
// turn only by whole quarter turns (exact, every pixel kept), then lean the rest by sliding each row across the weapon
// sideways by tan(rest) x its distance from the grip, so every row of the drawing stays the same and the blade stays straight.
function leanOf(deg){const k=Math.round(deg/90),r=(deg-k*90)*Math.PI/180,q=((k%4)+4)%4;
  return{k:k,t:Math.tan(r),u:[[0,-1],[1,0],[0,1],[-1,0]][q],p:[[1,0],[0,1],[-1,0],[0,-1]][q]}}
// Where the weapon's top sits from the grip, len rows up the drawing, at this angle (leaned or turned).
function weaponTop(deg,len,lean,rows){if(lean&&lean.tilt&&deg%90){const T=tiltSlope(deg),L=leanOf(deg),s=tiltOff(T,len);return[L.u[0]*len+L.p[0]*s,L.u[1]*len+L.p[1]*s]}
  if(lean&&deg%90){const L=leanOf(deg),R=rows?leanRows(rows,len,L.t,lean==='head'):null,
    s=R?R[0].search(/[^.]/)-R[len].search(/[^.]/)-(rows[0].search(/[^.]/)-rows[len].search(/[^.]/)):Math.round(L.t*len);return[L.u[0]*len+L.p[0]*s,L.u[1]*len+L.p[1]*s]}
  const a=deg*Math.PI/180;return[Math.round(Math.sin(a)*len),-Math.round(Math.cos(a)*len)]}
// The upright drawing with each row slid sideways by tan x its rows from the grip (the grip row stays put). head: a weapon
// with a head (scepter, mace, staff) keeps its head as one block (every row from the top down to where the plain shaft
// starts: one pixel of wood or trim), moved with its middle row but never more than a pixel past the shaft row under it, so
// the head's picture never skews.
function leanRows(rows,gr,t,head){const W=Math.max.apply(null,rows.map(r=>r.length)),sh=rows.map((r,j)=>Math.round(t*(gr-j)));
  if(head){let he=gr-1;while(he>=0&&/^\.*[oOiIyY]\.*$/.test(rows[he]))he--;
    if(he>=0&&he+1<rows.length){const b=sh[he+1],m=Math.round(t*(gr-he/2)),v=b+Math.max(-1,Math.min(1,m-b));for(let j=0;j<=he;j++)sh[j]=v}}
  const lo=Math.min(0,...sh),hi=Math.max(0,...sh);
  return rows.map((r,j)=>'.'.repeat(sh[j]-lo)+r.padEnd(W,'.')+'.'.repeat(hi-sh[j]))}
// tilt (owner, Nov 28: "the angle of the staff doesn't read like it's the angle, it has to be tilted"; the Paladin's mace
// head didn't tilt down with the haft; the Shaman's spear tip broke). A slanted weapon is drawn the way a pixel artist draws
// a slanted staff: a straight line with an even step pattern, one pixel across every n pixels along (1:1 at 45 degrees,
// 1:2 near 27, 1:3, 1:4), never an uneven staircase. Shaft, blade, guard and pommel rows each move sideways by the line's
// offset at their distance from the hand; a head (scepter, mace, spear) is its own picture moved to the top of the line,
// centred on it, and at a 45-degree slant it is swapped for its drawn 45-degree head (WEAPON_HEAD45), if it has one.
// Then the whole weapon turns by whole quarter turns (exact). Returns the slanted upright rows, the grip row, the turn.
function tiltSlope(deg){const k=Math.round(deg/90),r=deg-k*90;if(Math.abs(r)<1e-6)return{k:k,sg:0,n:1};
  const a=Math.abs(r)*Math.PI/180;let n=1;[2,3,4].forEach(m=>{if(Math.abs(Math.atan(1/m)-a)<Math.abs(Math.atan(1/n)-a))n=m});return{k:k,sg:r>0?1:-1,n:n}}
function tiltOff(T,d){return T.sg?T.sg*Math.floor((d+(T.n>>1))/T.n):0}   // the line's sideways offset d pixels up from the hand
function tiltRows(rows,gr,deg,blade,h45){const T=tiltSlope(deg),W=Math.max.apply(null,rows.map(r=>r.length));rows=rows.map(r=>r.padEnd(W,'.'));
  const line=rows[gr],hc=[];for(let i=0;i<line.length;i++)if('oOIi'.indexOf(line[i])>=0)hc.push(i);const ac=hc.length?hc[hc.length>>1]:W>>1;
  const px=[],put=(x,y,c)=>px.push([x,y,c]),one=r=>{const q=[];for(let x=0;x<r.length;x++)if(r[x]!=='.')q.push(x);return q.length===1&&q[0]===ac};
  let he=-1;if(!blade){he=gr-1;while(he>=0&&one(rows[he]))he--}   // the head: every row above the plain one-pixel shaft
  rows.forEach((r,y)=>{if(y<=he)return;const d=gr-y,o=tiltOff(T,d);for(let x=0;x<r.length;x++)if(r[x]!=='.')put(x-ac+o,-d,r[x])});
  if(he>=0){const dt=gr-he-1,b=tiltOff(T,dt),V=T.n===1&&T.sg&&h45;
    if(V){const vr=T.sg<0?V.map(r=>r.split('').reverse().join('')):V,ay=vr.findIndex(r=>r.indexOf('+')>=0),ax=vr[ay].indexOf('+');
      vr.forEach((r,y)=>{for(let x=0;x<r.length;x++)if(r[x]!=='.'&&r[x]!=='+')put(b+x-ax,-dt+y-ay,r[x])})}
    else{const v=b+Math.max(-1,Math.min(1,tiltOff(T,gr-(he>>1))-b));   // centred on the line, never more than a pixel off the shaft under it
      for(let y=0;y<=he;y++)for(let x=0;x<W;x++)if(rows[y][x]!=='.')put(x-ac+v,-(gr-y),rows[y][x])}}
  let x0=1e9,y0=1e9,x1=-1e9,y1=-1e9;px.forEach(q=>{x0=Math.min(x0,q[0]);x1=Math.max(x1,q[0]);y0=Math.min(y0,q[1]);y1=Math.max(y1,q[1])});
  const g=[];for(let y=y0;y<=y1;y++)g.push(new Array(x1-x0+1).fill('.'));px.forEach(q=>{g[q[1]-y0][q[0]-x0]=q[2]});
  return{rows:g.map(r=>r.join('')),gr:-y0,k:T.k}}
function weaponAt(rows,gr,deg,pal,lean){
  if(lean&&lean.tilt&&deg%90){const R=tiltRows(rows,gr,deg,lean.blade,lean.h45);rows=R.rows;gr=R.gr;deg=((R.k%4)+4)%4*90;lean=0}
  const ln=lean&&deg%90?leanOf(deg):null;if(ln){deg=((ln.k%4)+4)%4*90;rows=leanRows(rows,gr,ln.t,lean==='head')}
  const line=rows[gr],hc=[];for(let i=0;i<line.length;i++)if('oOIi'.indexOf(line[i])>=0)hc.push(i);
  const gc=hc.length?hc[hc.length>>1]:line.length>>1,a=deg*Math.PI/180,sq=deg%90===0,
    cs=sq?Math.round(Math.cos(a)):Math.cos(a),sn=sq?Math.round(Math.sin(a)):Math.sin(a);
  let x0=1e9,x1=-1e9,y0=1e9,y1=-1e9;const W=Math.max.apply(null,rows.map(r=>r.length)),H=rows.length;
  [[-0.5,-0.5],[W-0.5,-0.5],[-0.5,H-0.5],[W-0.5,H-0.5]].forEach(q=>{const u=q[0]-gc,v=q[1]-gr,X=u*cs-v*sn,Y=u*sn+v*cs;
    x0=Math.min(x0,X);x1=Math.max(x1,X);y0=Math.min(y0,Y);y1=Math.max(y1,Y)});
  x0=Math.floor(x0);y0=Math.floor(y0);x1=Math.ceil(x1);y1=Math.ceil(y1);
  const out=[];for(let Y=y0;Y<=y1;Y++){let r='';for(let X=x0;X<=x1;X++){const sx=Math.round(X*cs+Y*sn+gc),sy=Math.round(-X*sn+Y*cs+gr);
    r+=sy>=0&&sy<H&&sx>=0&&sx<rows[sy].length?rows[sy][sx]:'.'}out.push(r)}
  const at=(x,y)=>(out[y]||'')[x],g=[];
  for(let y=-1;y<=out.length;y++){let r='';for(let x=-1;x<=out[0].length;x++){const c=at(x,y);
    if(c&&c!=='.'){r+=c;continue}const n=[at(x+1,y),at(x-1,y),at(x,y+1),at(x,y-1)].some(q=>q&&q!=='.');r+=n?'k':'.'}g.push(r)}
  const p=mk(g,pal);return{c:p.c,px:p.px,gx:1-x0,gy:1-y0}}
// A body picture with the weapon behind it. The canvas grows to fit the weapon, evenly left and right (so the middle stays
// the middle) and at the top; growth at the bottom is kept in by, so the feet stay on the ground.
// front (the Magician, owner Nov 28: the scepter's head hid behind his hat): the part of the weapon above the hand is drawn
// again over the body, so it sits in front of the hat; the fist still closes over the grip.
// front 2 (the Rogue, v0.236 notes: his main dagger hangs from the far hand at his back side, where the body's own outline
// would hide it): the whole weapon is drawn again over the body without its outline (wpN), then the fist pixel goes back
// on top, so the blade lies over the tunic's edge like the old belt knife did.
function withWeapon(im,m,wp,bw,lean,front,wpN){if(!m)return im;const drawn=bw&&m.length>4,w=(drawn?bw.wpS:wp)(m[2],lean),ox=m[0]-w.gx,oy=m[1]-w.gy,
    L=Math.max(0,-ox,ox+w.c.width-im.w),T=Math.max(0,-oy),B=Math.max(0,oy+w.c.height-im.h),
    c=document.createElement('canvas');c.width=im.w+2*L;c.height=im.h+T+B;const g=c.getContext('2d'),CW=c.width,D=im.px&&w.px&&new Uint8ClampedArray(CW*c.height*4);
  g.drawImage(w.c,ox+L,oy+T);g.drawImage(im.c,L,T);if(D){pxBlit(D,CW,w.px,w.c.width,ox+L,oy+T);pxBlit(D,CW,im.px,im.w,L,T)}
  if(drawn)bowString(g,m,L,T,bw,D&&((x,y,col)=>pxPut(D,CW,x,y,rgbaOf(col))));
  if(front===2&&wpN){const n=wpN(m[2],lean);g.drawImage(n.c,ox+L,oy+T);if(D)pxBlit(D,CW,n.px,n.c.width,ox+L,oy+T);
    // the fist pixel back on top: copied from the body picture with drawImage (no read-back, same in every browser)
    g.drawImage(im.c,m[0],m[1],1,1,m[0]+L,m[1]+T,1,1);if(D){const o=(m[1]*im.w+m[0])*4;pxBlit(D,CW,im.px.subarray(o,o+4),1,m[0]+L,m[1]+T)}}
  else if(front&&w.gy>0){g.drawImage(w.c,0,0,w.c.width,w.gy,ox+L,oy+T,w.c.width,w.gy);if(D)pxBlit(D,CW,w.px,w.c.width,ox+L,oy+T,0,w.gy)}
  const f=document.createElement('canvas');f.width=c.width;f.height=c.height;const fg=f.getContext('2d');fg.translate(c.width,0);fg.scale(-1,1);fg.drawImage(c,0,0);
  const sh=q=>q&&[q[0]+L,q[1]+T];return{c:c,f:f,w:c.width,h:c.height,px:D||undefined,by:B,pad:L,hand:sh(im.hand),eye:sh(im.eye),turn:im.turn,tilt:im.tilt}}
// A drawn bow (owner, Nov 28: "bows don't read"): on the Ranger's draw frame the bow is drawn without its straight
// string ('s' pixels), and the string is drawn as a V from where it meets each tip to his hand at the cheek (m[3], m[4]),
// with an arrow lying along it from the hand to just past the bow. Upright bows only (the draw holds it upright).
function bowString(g,m,L,T,bw,P){const R=bw.rows,gr=bw.gr,line=R[gr],hc=[];for(let i=0;i<line.length;i++)if('oOIi'.indexOf(line[i])>=0)hc.push(i);
  const gc=hc.length?hc[hc.length>>1]:line.length>>1,ss=[];R.forEach((r,y)=>{for(let x=0;x<r.length;x++)if(r[x]==='s')ss.push([x,y])});if(!ss.length)return;
  const at=q=>[m[0]+L+q[0]-gc,m[1]+T+q[1]-gr],top=at(ss[0]),bot=at(ss[ss.length-1]),hx=m[3]+L,hy=m[4]+T,
    front=m[0]+L+Math.max.apply(null,R.map(r=>r.length))-gc,px=(x,y,c)=>{g.fillStyle=c;g.fillRect(x,y,1,1);if(P)P(x,y,c)};
  const ln=(a,b,c)=>{const n=Math.max(Math.abs(b[0]-a[0]),Math.abs(b[1]-a[1]))||1;for(let i=0;i<=n;i++)px(Math.round(a[0]+(b[0]-a[0])*i/n),Math.round(a[1]+(b[1]-a[1])*i/n),c)};
  const sc=bw.pal.s||'#e8e2cf';ln([top[0],top[1]-1],[hx,hy],sc);ln([hx,hy],[bot[0],bot[1]+1],sc);
  for(let x=hx;x<=front+1;x++)px(x,hy,'#9a7448');px(front+1,hy,'#d8dde4');px(front+2,hy,'#d8dde4');px(hx-1,hy,'#e8e2cf')} // shaft, steel head, fletching
// The glow spot moved from the top of the shaft to the weapon's head when the head sits off to one side (the crook's
// hook: WEAPON_TIP [across, down]), turned with the weapon (its quarter turns and slant, or its real angle).
// Tilted (tiltRows): the head block sits upright, slid by its own shift (tiltHeadV), not by the shaft line's top
// offset, so the spot slides with the head (v0.245: the crook's glow stayed on the hook's end at 27 and 45 degrees).
function tipOff(t,deg,lean,o,rows,gr){if(!o)return t;let u,p,dv=0;if(lean&&deg%90){const L=leanOf(deg);u=L.u;p=L.p;
    if(lean.tilt&&rows)dv=tiltHeadV(rows,gr,deg,lean)-tiltOff(tiltSlope(deg),gr)}
  else{const a=deg*Math.PI/180;u=[Math.sin(a),-Math.cos(a)];p=[Math.cos(a),Math.sin(a)]}
  return[t[0]+Math.round(p[0]*(o[0]+dv)-u[0]*o[1]),t[1]+Math.round(p[1]*(o[0]+dv)-u[1]*o[1])]}
// The head's sideways shift in tiltRows (same steps; a turned 45-degree head or a blade keeps the shaft's top offset).
function tiltHeadV(rows,gr,deg,lean){const T=tiltSlope(deg),W=Math.max.apply(null,rows.map(r=>r.length));rows=rows.map(r=>r.padEnd(W,'.'));
  if(lean.blade||(T.n===1&&T.sg&&lean.h45))return tiltOff(T,gr);
  const line=rows[gr],hc=[];for(let i=0;i<line.length;i++)if('oOIi'.indexOf(line[i])>=0)hc.push(i);const ac=hc.length?hc[hc.length>>1]:W>>1;
  const one=r=>{const q=[];for(let x=0;x<r.length;x++)if(r[x]!=='.')q.push(x);return q.length===1&&q[0]===ac};
  let he=gr-1;while(he>=0&&one(rows[he]))he--;if(he<0)return tiltOff(T,gr);
  const b=tiltOff(T,gr-he-1);return b+Math.max(-1,Math.min(1,tiltOff(T,gr-(he>>1))-b))}
function armed(im,pf,cls,wid){const type=ITEMS[wid].wt,look=ITEMS[wid].look,T=WEAPON_LOOKS[type],L=T[look]||T[Math.min(4,look)];
  if(!L)return im;const pal=weaponPal(cls,wid),cache={},ck=(deg,ln)=>deg+(ln?ln.tilt?'t':'l':''),wp=(deg,ln)=>cache[ck(deg,ln)]||(cache[ck(deg,ln)]=weaponAt(L[0],L[1],deg,pal,ln));
  const bw=type==='bow'?{rows:L[0],gr:L[1],pal:pal,wpS:deg=>cache['s'+deg]||(cache['s'+deg]=weaponAt(L[0].map(r=>r.replace(/s/g,'.')),L[1],deg,pal))}:null;
  // PLAYER15 wf: weapon head in front of the body; lean[pose][i] (tools/player_frames.py): 1 = leaned (rows slid sideways,
  // the Shadow Knight's hack and the Bard's rapier as approved), 2 = tilted (a straight slanted line, tiltRows).
  const fr=pf.wf===2?2:!!pf.wf,lean=pf.lean||{},bl=/sword|dagger|rapier/.test(type),H=WEAPON_HEAD45[type],
    tk={tilt:1,blade:bl,h45:H&&(H[look]||H[Math.min(4,look)])},lv=v=>v===2?tk:v?(bl?1:'head'):0,
    palN=Object.assign({},pal,{k:null}),TO=typeof WEAPON_TIP!=='undefined'&&WEAPON_TIP[type]&&(WEAPON_TIP[type][look]||WEAPON_TIP[type][Math.min(4,look)]),wpN=(deg,ln)=>cache['n'+ck(deg,ln)]||(cache['n'+ck(deg,ln)]=weaponAt(L[0],L[1],deg,palN,ln));
  const gs=pf.g&&pf.g.s,ls=lv(lean.s),o=withWeapon(im,gs,wp,null,ls,fr,wpN);o.fo=im.fo;o.soft=!!TO; // soft: the glow is light only, no bright core pixel (the crook, owner v0.245)
  o.steps=im.steps.map(st=>withWeapon(st,gs,wp,null,ls,fr,wpN));o.poses={};
  Object.keys(im.poses).forEach(k=>{o.poses[k]=im.poses[k].map((p,i)=>{const m=pf.pg&&pf.pg[k]&&pf.pg[k][i],ln=lv(lean[k]&&lean[k][i]),a=withWeapon(p.im,m,wp,bw,ln,fr,wpN);
    // tip: the top of the weapon (grip spot moved up by the grip row; poses hold it upright), where the channel glow sits
    // head: where the weapon's head really is at its angle (the gleam and tip impacts use it, owner v0.210)
    // a leaning staff on a cast (the Magician, 20 degrees): the channel glow follows its top
    const dy=m?a.h-p.im.h-(a.by||0):0,cd=k==='cast'||k==='cx'?(m&&m[2]||0):0,tp=m&&tipOff(weaponTop(cd,L[1],ln,L[0]),cd,ln,TO,L[0],L[1]),hd=m&&tipOff(weaponTop(m[2]||0,L[1],ln,L[0]),m[2]||0,ln,TO,L[0],L[1]);
    return{im:a,ax:p.ax+(a.pad||0),tip:m?[m[0]+(a.pad||0)+tp[0],m[1]+dy+tp[1]]:null,head:m?[m[0]+(a.pad||0)+hd[0],m[1]+dy+hd[1]]:null,legs:p.legs.map(l=>withWeapon(l,m,wp,bw,ln,fr,wpN))}})});
  return o}
// Walk cycle for pictures that have step frames: stand, left foot up, stand, right foot up (body rises on steps).
// Copy the walk frame's legs (bottom 5 rows, standing columns 0-10) into a pose frame; sh = pose column minus standing column.
function withLegs(pose,sh,walk){const P=pose.map(r=>r.split('')),dy=P.length-walk.length;
  for(let y=walk.length-5;y<walk.length;y++)for(let x=0;x<=10;x++){const X=x+sh;if(P[y+dy]&&X>=0&&X<P[y+dy].length)P[y+dy][X]=walk[y][x]}
  return P.map(r=>r.join(''))}
// Where the feet are (the middle column of the boots, 'O', in the bottom rows, left of any staff), so the shadow sits under
// the feet rather than under the picture's middle; most classes stand a pixel left of the middle (owner, Nov 27).
function feetX(rows){const h=rows.length;let n=0,t=0;for(let y=h-3;y<h;y++)for(let x=0;x<=10&&x<rows[y].length;x++)if(rows[y][x]==='O'){n++;t+=x}
  return n?Math.round(t/n):rows[0].length>>1}
function walkFrame(img,walk,moving){
  if(!moving)return{im:img,bob:0};
  const f=Math.floor(walk*6)%4; // a bit slower than before so the steps read clearly
  if(!img.steps)return{im:img,bob:f%2};
  return{im:f===1?img.steps[0]:f===3?img.steps[1]:img,bob:0,leg:f===1?1:f===3?2:0}; // feet move, body stays put (the bob made it look jittery)
}

// The weapon hand on the standing body (no cast pose: the knights' spells leave from it), from the class's grip spot
// (PLAYER15 g.s, or the empty-hand frames' when unarmed), mirrored when facing left. Falls back to in front of the chest.
function handTip(e,cls,armedNow){const d=PLAYER15[cls],g=d&&((armedNow&&d.g&&d.g.s)||(d.e&&d.e.g&&d.e.g.s)||(d.g&&d.g.s));
  if(!g||!d.s)return{x:Math.round(e.x)+e.dir*6,y:Math.round(e.y)-10};const mid=d.s[0].length>>1;
  return{x:Math.round(e.x)+e.dir*WALK_FLIP*(g[0]-mid),y:Math.round(e.y)+1-d.s.length+g[1]}}

/* ---------- Render ---------- */
let S=3,VW=160,VH=200,camX=0,camY=0,dpr=1;
const RES_CAP={full:3,mid:2,low:1.5};
// Screen space the top and bottom UI leave free over the player, in CSS pixels from the top of the view (ui() measures it,
// render() eases toward it). SAFE_HEAD / SAFE_FEET: game pixels from your feet to just above your head / just below your feet.
const camSafe={top:0,bot:0,wantTop:0,wantBot:0,t:0},SAFE_HEAD=30,SAFE_FEET=3;
const SAFE_TOP_IDS=['pcol','tcol','topbtns','mm','devbtn']; // not the sword's panel or the talk panel (CAM1, owner): opening one must never move the camera
function measureSafe(){
  const vr=$('view').getBoundingClientRect(),g=S/dpr,px=vr.left+(player.x-camX)*g,half=12*g; // your sprite's left and right, with a little room
  const over=r=>r.width>0&&r.height>0&&r.right>px-half&&r.left<px+half;
  let top=0;SAFE_TOP_IDS.forEach(id=>{const el=$(id);if(!el||el.style.visibility==='hidden'||(id==='topbtns'&&btnsLow()))return; // UI5: low buttons are part of the bottom, not the top
  const r=el.getBoundingClientRect();if(over(r))top=Math.max(top,r.bottom-vr.top)});
  let bot=vr.height;[...ctrl.children,logEl].forEach(el=>{const r=el.getBoundingClientRect();if(over(r)&&r.top-vr.top>vr.height/2)bot=Math.min(bot,r.top-vr.top)});
  camSafe.wantTop=top+4;camSafe.wantBot=bot-4; // nothing over you: just keep your head and feet on screen
  if(!camSafe.ready){camSafe.top=camSafe.wantTop;camSafe.bot=camSafe.wantBot;camSafe.ready=1} // first measure: start where it should be
}
// Zoom: settings.zoom is how many game pixels wide the view should be (bigger = see more).
// The game scales up by whole steps (S) so pixels stay crisp, so the real width snaps to the nearest step.
// Resolution cap is 3x (was 2x) so phones get finer zoom steps.
const ZOOM_MIN=150, ZOOM_MAX=210; // farthest zoom is one notch past a 210-pixel-wide view (tuned by play-test in v0.11.7)
// Landscape (v0.75, UI breakdown 22, owner picked A1 with centred frames): zoom is measured across the screen's SHORT side,
// so a phone on its side shows the same amount of world as upright, just turned. settings.zoom means that short side.
const zoomSide=()=>Math.min(cv.width,cv.height);
// Smooth zoom (UI2 13): one step closer and one further than before. "Normal" is the old farthest step, where everyone starts
// (settings.zoom 900 and up means Normal). The long side never shows more than VIEW_LONG, the edge woods' depth (js/area.js).
const VIEW_LONG=684;
const zoomNormal=()=>Math.max(2,Math.ceil(zoomSide()/ZOOM_MAX)-1);
function zoomSteps(){const n=zoomNormal(),lo=Math.min(n,Math.max(2,n-1,Math.ceil(Math.max(cv.width,cv.height)/VIEW_LONG))),hi=Math.max(n,Math.floor(zoomSide()/ZOOM_MIN))+1;return [lo,hi]}
const zoomWant=()=>{const [lo,hi]=zoomSteps();return settings.zoom>=900?zoomNormal():Math.min(hi,Math.max(lo,Math.round(zoomSide()/settings.zoom)))};
// While the zoom moves it passes between whole steps. The game still draws at the whole step below, and the finished picture is
// stretched the rest of the way (zoomK, CSS on the canvas), so the pixels never tear and nothing is redrawn at odd sizes. It
// always comes to rest on a whole step, where zoomK is 1 and every pixel is crisp.
let zoomK=1,zoomEase=null;
function zoomLive(z){const [lo,hi]=zoomSteps();z=Math.max(lo,Math.min(hi,z)); // both ends are a hard stop, no stretch past them (owner, Dec 15)
  const n=Math.min(hi,Math.floor(z+1e-6)),k=z/n;
  if(n!==S||!VW){S=n;VW=Math.ceil(cv.width/S);VH=Math.ceil(cv.height/S)}
  zoomK=Math.abs(k-1)<1e-4?1:k;cv.style.transform=zoomK===1?'':'scale('+zoomK+')';return z}
function applyZoom(){zoomEase=null;S=0;zoomLive(zoomWant())} // at once (start, turning the phone, tools)
// Glide to whole step n and remember it.
function zoomTo(n){const [lo,hi]=zoomSteps();n=Math.min(hi,Math.max(lo,n));
  zoomEase={from:S*zoomK,to:n,t0:performance.now()};settings.zoom=n===zoomNormal()?999:zoomSide()/n;saveSettings();zoomRow()}
function zoomTick(){const E=zoomEase;if(!E)return;const p=Math.min(1,(performance.now()-E.t0)/220),e=1-Math.pow(1-p,3);
  if(p>=1)zoomEase=null;zoomLive(p>=1?E.to:E.from*Math.pow(E.to/E.from,e))}
// Pinch: the world follows your fingers, then settles on the next step the way you were going (a tiny nudge goes back).
const zoomPinch=d=>({d0:d,z0:S*zoomK,s0:zoomEase?zoomEase.to:S});
function zoomPinchMove(P,d){if(!(d>0))return;zoomEase=null;const z=P.z0*d/P.d0,got=zoomLive(z);if(Math.abs(got-z)>1e-6)P.d0=P.z0*d/got} // at the end stop: turning round answers right away
function zoomPinchEnd(P){const z=S*zoomK;zoomTo(Math.abs(z-P.s0)<0.2?P.s0:z>P.s0?Math.ceil(z-0.2):Math.floor(z+0.2))}
// LAND = phone held sideways. Turning the phone just re-lays the HUD (class "land" on <body>, controls rebuilt); nothing reloads.
let LAND=false;
// Big desktop screens (PC check, Nov 29): the HUD, buttons and windows are sized for a phone, so on a large monitor
// with a mouse they'd sit tiny in the corners. UIZ scales just those (CSS zoom, class "pcz"), never the game picture.
// Phones and tablets (touch, or under ~1400x800) keep UIZ=1, so their layout is exactly as before.
let UIZ=1;
const PC_TRY=!/[?&]pc=0/.test(location.search); // UI3: the PC layout (js/pc.js), live for a mouse on a wide window (owner, Dec 16). ?pc=0 shows the old one
function uiScale(){
  const fine=window.matchMedia&&matchMedia('(pointer: fine)').matches&&!matchMedia('(pointer: coarse)').matches;
  document.body.classList.toggle('mouse',!!fine); // shows the 1-8 key on each spell button
  let z=fine?Math.max(1,Math.round(Math.min(innerWidth/1400,innerHeight/800)*4)/4):1; // quarter steps
  const pc=PC_TRY&&!!fine&&innerWidth>innerHeight;document.body.classList.toggle('pcui',pc);
  if(pc){z=Math.round(z*(settings.uiSize||100)/5)/20;document.body.classList.toggle('pcslim',innerWidth/z<1120);document.body.classList.toggle('pcmid',innerWidth/z<1420)} // the player's own UI size on top; a narrow window lifts the chat and the bags over the bar
  if(z===UIZ)return false;UIZ=z;document.body.classList.toggle('pcz',z!==1);document.documentElement.style.setProperty('--uiz',z);
  // The start screen's class picture: keep a whole number of screen pixels per art pixel.
  const cc=$('clscv');if(cc){cc.style.width=z>1?Math.round(3*z)*20/z+'px':'';cc.style.height=z>1?Math.round(3*z)*24/z+'px':''}
  return true;
}
function resize(){
  const zc=uiScale();
  // FPS3 (owner, Dec 18: 30 fps on a Galaxy S23+): Settings → Display → Detail draws the game on fewer pixels and lets the phone
  // stretch it. Full = the screen's own pixels (up to 3 a point), Balanced = 2, Light = 1.5. Pixels stay whole and crisp; the zoom
  // steps are coarser, so the view lands a little wider.
  const r=$('view').getBoundingClientRect();dpr=Math.min(RES_CAP[settings.res]||3,window.devicePixelRatio||1);
  cv.width=Math.round(r.width*dpr);cv.height=Math.round(r.height*dpr);
  stoneSize(UIZ*(window.devicePixelRatio||1)); // the Seeing Stone's pixels stay whole screen pixels at any size (js/frames.js)
  const land=r.width>r.height;
  if(land!==LAND){LAND=land;document.body.classList.toggle('land',land);
    ['toggles','topbtns','mm','logpanel','devbtn'].forEach(id=>{const el=$(id);if(el){el.style.top='';delete el.dataset.dy}});
    if(typeof ctrl!=='undefined'&&ctrl.children.length)buildControls();}
  else if(zc&&typeof ctrl!=='undefined'&&ctrl.children.length)buildControls(); // icons are re-cut for the new UI scale
  applyZoom();
}
// Step the zoom by one notch (+1 = closer, -1 = farther) and remember it.
function zoomStep(d){
  const [lo,hi]=zoomSteps(),at=zoomEase?zoomEase.to:S,n=Math.min(hi,Math.max(lo,at+d));if(n!==at)zoomTo(n);
}
window.addEventListener('resize',resize);
const bay=[0,8,2,10,12,4,14,6,3,11,1,9,15,7,13,5];
const dark=document.createElement('canvas'),dg=dark.getContext('2d'),stampCache={};
// A light pool with a smooth fade (v0.27.2: the old dither pattern looked grainy). 'cut' removes darkness, 'warm' adds firelight color.
function lightStamp(r,amb,kind){
  const key=r+'|'+amb+'|'+kind;if(stampCache[key])return stampCache[key];
  const size=r*2+2,c=document.createElement('canvas');c.width=c.height=size;const g=c.getContext('2d'),id=g.createImageData(size,size),d=id.data;
  for(let y=0;y<size;y++)for(let x=0;x<size;x++){
    const v=Math.max(0,1-Math.hypot(x-r-1,(y-r-1)*1.15)/r);if(v<=0)continue;
    let a=kind==='cut'?Math.min(1,v*v*0.9/(1-amb)):v*v;
    const o=(y*size+x)*4;if(kind==='warm'){d[o]=255;d[o+1]=150;d[o+2]=60}else if(kind==='cool'){d[o]=170;d[o+1]=200;d[o+2]=215}d[o+3]=a*255;
  }
  putPx(g,id);stampCache[key]=c;return c;
}
// Whole pixels and the same width on both sides of x (owner, Nov 27: shadows shook, because a fractional position
// smeared the edge pixels a little differently every frame while the body snapped to whole pixels).
// Target marker (owner, Dec 6; v0.344 softer after he saw it: "too big and too bold, I liked how before it was a little
// faded, a mixture of both"). A solid 1-pixel ellipse outline (no gaps, no blinking, unlike the old dotted ring), flattened
// for the 3/4 view, about the old ring's size (rx 8 on a normal mob, growing a little for big ones), drawn at RING_A
// opacity with no dark under-line. Dark rooms dim it only half as much as the floor (ringCut, the lighting step), so it
// stays faint but findable; the back arc behind the body is never cut (it would light a stripe on the legs).
const TARGET_FOE='#ffcc33',TARGET_ALLY='#6fd3ff',RING_A=0.6,ringCut=[],ringBox=[]; // ringBox: each ring's box in world pixels, so whoever stands in front of it is left out of the cut (RING1)
// def.ring (RING1, owner Dec 20: "bring it out further than where their feet are"): a big one's ring at its real body, nose to tail.
function targetRing(o,w,col){const x=Math.round(o.x),y=Math.round(o.y)+1,rx=(o.def&&o.def.ring)||Math.max(7,Math.min(Math.round(w*0.3)+3,14)),ry=Math.max(2,Math.round(rx*0.34)),pts=[];
  for(let dx=-rx;dx<=rx;dx++){const dy=Math.round(ry*Math.sqrt(Math.max(0,1-(dx/rx)**2)));pts.push(dx,dy,dx,-dy)}
  for(let dy=-ry;dy<=ry;dy++){const dx=Math.round(rx*Math.sqrt(Math.max(0,1-(dy/ry)**2)));pts.push(dx,dy,-dx,dy)}
  const seen=new Set(),hw=Math.round(w/2)-1;lx.globalAlpha=RING_A;lx.fillStyle=col;
  for(let i=0;i<pts.length;i+=2){const X=x+pts[i],Y=y+pts[i+1],k=X+','+Y;if(seen.has(k))continue;seen.add(k);lx.fillRect(X,Y,1,1);if(pts[i+1]>=0||Math.abs(pts[i])>hw)ringCut.push(X,Y)}
  ringBox.push(x-rx-1,y-ry-1,x+rx+2,y+ry+2);
  lx.globalAlpha=1}
function shadow(x,y,r){x=Math.round(x);y=Math.round(y);lx.fillStyle='rgba(0,0,0,0.5)';lx.fillRect(x-r,y-1,r*2+1,2);lx.fillRect(x-r+1,y+1,r*2-1,1)}
// Mob attack frames (MOB_POSES, from tools/mob_attack_draft.py) turned into pictures once: each with its ax and by.
const MOB_POSE_IMG={},MOB_DEATH_IMG={};Object.keys(MOB_POSES._deaths).forEach(k=>{const D=MOB_POSES._deaths[k];MOB_DEATH_IMG[k]={t:D.t,hold:D.hold||0,fade:D.fade||0,stay:D.stay||0,f:D.f.map(p=>({im:mk(p.rows,D.pal),ax:p.ax,by:p.by}))}}); // rat deaths (v0.118); hold/fade: how long the body lies there, then fades (deaths pass, Nov 28)
// Cast poses (v0.147): MOB_CASTS[img][kind] = {h: frames held while the bar fills, r: frames played once when it goes off}.
const MOB_CAST_IMG={};Object.keys(MOB_CASTS).forEach(k=>{MOB_CAST_IMG[k]={};Object.keys(MOB_CASTS[k]).forEach(n=>{const C=MOB_CASTS[k][n],f=p=>({im:mk(p.rows,C.pal),ax:p.ax,by:p.by});MOB_CAST_IMG[k][n]={h:C.h.map(f),r:C.r.map(f),rt:C.rt}})});
// Dungeon 1 boss moves (v0.194, tools/boss_moves_draft.py): the Prior and the Bellringer leaving and coming back play as
// frame animations where they stood; Malrec's Candle Wake poses join his cast poses.
Object.keys(BOSS_FX.deaths).forEach(k=>{const D=BOSS_FX.deaths[k];MOB_DEATH_IMG[k]={t:D.t,hold:0,fade:0,f:D.f.map(p=>({im:mk(p.rows,D.pal),ax:p.ax,by:p.by}))}});
Object.keys(BOSS_FX.casts).forEach(k=>{MOB_CAST_IMG[k]=MOB_CAST_IMG[k]||{};Object.keys(BOSS_FX.casts[k]).forEach(n=>{const C=BOSS_FX.casts[k][n],f=p=>({im:mk(p.rows,C.pal),ax:p.ax,by:p.by});MOB_CAST_IMG[k][n]={h:C.h.map(f),r:C.r.map(f),rt:C.rt}})});
Object.keys(MOB_POSES).forEach(k=>{if(k==='_deaths')return;const P=MOB_POSES[k],o={t:P.t};['wind','wind2','smear0','smear','hit','rec'].forEach(s=>{if(P[s])o[s]={im:mk(P[s].rows,P.pal),ax:P[s].ax,by:P[s].by}});MOB_POSE_IMG[k]=o});
// The shambling corpse had no drawn attack before his 8 directions (M8): his side grab stands in wherever a plain pose is asked for.
if(DIR_IMG.dead){const B=DIR_IMG.dead.b.e,o={t:MOB_DIRS.dead.t},h=DIR_IMG.dead.v.e.stand.w>>1;Object.keys(B).forEach(s=>{o[s]={im:B[s].im,ax:h-B[s].ox,by:B[s].by}});MOB_POSE_IMG.dead=o;MOB_POSES.dead={t:o.t}}
// Riding (mounts build, owner OK'd the horse drafts Nov 28; replaces v0.211's first saddle). You sit on the saddled
// chestnut from js/data/horses.js the way tools/horse_draft.py rider_frame seats you: everything above your legs in
// the saddle, one leg astride down the horse's near side (one thigh step forward, then straight down) as long as your
// own character's legs (shorter characters ride with shorter legs and higher stirrups; the approved lengths per class are
// RIDE_LEG), a robe draped over the thigh for robed classes and the Necromancer, the boot in a thin dark stirrup,
// reins from your hand to the bit. Moving, the horse trots and you ride the bounce a frame late. Facing left mirrors it all.
const TROT_BY=[0,-1,0,0,-1,0],RIDE_INFO={};
// How this class sits: leg rows, where the body ends (crotch), robed or not. Measured once from its 15 x 18 picture.
function rideInfo(cls){if(RIDE_INFO[cls])return RIDE_INFO[cls];const q=RAG15[cls];let I={n:3,crotch:14,robe:false};
  if(q){const pal=Object.assign({},RAG15_COMMON,q.c),fill=ch=>{const v=pal[ch];if(!v||ch==='.')return false;const n=parseInt(v.slice(1),16);return((n>>16)&255)+((n>>8)&255)+(n&255)>45};
    const runs=q.r.map(row=>{let r=0,cur=false;for(let x=0;x<row.length;x++){const f=fill(row[x]);if(f&&!cur)r++;cur=f}return r});
    let feet=0;runs.forEach((r,y)=>{if(r)feet=y});let m=0;while(feet-m>=0&&runs[feet-m]>=2)m++;
    const L=RIDE_LEG[cls]||[m,m],n=L[0];I={n:n,crotch:feet-Math.max(n,L[1]),feet:feet,robe:n<=2||cls==='necro'}} // RIDE_LEG: the seat the owner approved (js/data/horses.js)
  return RIDE_INFO[cls]=I}
// Trouser, boot and hem colours from your picture as it is now (gear legs show on the leg you ride with).
// Read from the picture's own pixels (px, kept in memory as it was drawn), not the canvas, so Firefox's canvas privacy can't
// scramble them; a picture without px (none today) is read off the canvas only where that works, else the plain brown.
function rideCols(pim,I){if(pim._ride)return pim._ride;const off=pim.h-(pim.by||0)-18,
    d=pim.px||(readsPixels()?pim.c.getContext('2d').getImageData(0,0,pim.w,pim.h).data:null);
  if(!d)return pim._ride={trou:'#3c322c',boot:'#3c322c',hem:'#3c322c'};
  const pick=rows=>{const n={};let best=null,bn=0;rows.forEach(r=>{const j=r+off;if(j<0||j>=pim.h)return;for(let x=0;x<pim.w;x++){const o=(j*pim.w+x)*4;
      if(d[o+3]<200||d[o]+d[o+1]+d[o+2]<=45)continue;const k=d[o]+','+d[o+1]+','+d[o+2];if(k==='217,167,124'||k==='240,201,154')continue;n[k]=(n[k]||0)+1;if(n[k]>bn){bn=n[k];best=k}}});
    return best?'rgb('+best+')':'#3c322c'};
  const rows=[];for(let r=I.crotch+1;r<I.feet;r++)rows.push(r);
  return pim._ride={trou:pick(rows.length?rows:[I.crotch+1]),boot:pick([I.feet]),hem:pick([I.crotch,I.crotch-1])}}
function rideBit(G){let b=null;for(let y=0;y<14;y++)for(let x=G[y].length-1;x>0;x--)if(G[y][x]===HORSE_IRON)b=[x,y];return b} // the bit (iron) on the bridle
// e (M1): who is riding, you or another player (multiplayer: they show mounted too); cls their class.
function drawMounted(pim,moving,e,cls){e=e||player;cls=cls||CLS;const ns=rideState(e).ns;
  if(ns&&ns.length===2){drawMountedDiag(pim,moving,ns,e,cls);return} // js/horse2.js
  if(ns){drawMountedNS(pim,moving,ns,e,cls);return} // north/south view (rideView picks it)
  const d=e.dir,i=moving?Math.floor(time*1000/HORSE_T.trot)%6:0,st=moving?'trot':'stand',G=HORSE_ART.ridden[st][i];
  const x0=Math.round(e.x)-17,yH=Math.round(e.y+1)-26,bob=moving?TROT_BY[(i+5)%6]:0;
  drawRidden([st,i],e.x,e.y+1,d,e);
  const I=rideInfo(cls),C=rideCols(pim,I),seat=yH+9+bob,off=pim.h-(pim.by||0)-18,top=I.crotch+off;
  const X=c=>d<0?x0+34-c:x0+c,px=(c,y,col)=>{lx.fillStyle=col;lx.fillRect(X(c),y,1,1)};
  // everything above the legs sits in the saddle (your middle column over the seat)
  if(top>0)lx.drawImage(d<0?pim.f:pim.c,0,0,pim.w,top,X(15)-(pim.w>>1),seat-top+1,pim.w,top);
  // the near leg: thigh one step forward, shin straight down, boot, outline, stirrup under the boot
  const P={},n=I.n;for(let k=1;k<=n;k++){const col=k===1&&I.robe?C.hem:C.trou,a=k===1?15:16;P[a+','+(seat+k)]=col;P[(a+1)+','+(seat+k)]=col}
  const bx=n===1?15:16;for(let c=bx;c<bx+3;c++)P[c+','+(seat+n+1)]=C.boot;
  Object.keys(P).forEach(k=>{const [c,y]=k.split(',').map(Number);[[1,0],[-1,0],[0,1],[0,-1]].forEach(o=>{const q=(c+o[0])+','+(y+o[1]);if(!P[q]&&y+o[1]>seat)px(c+o[0],y+o[1],'#0b0a0f')})});
  Object.keys(P).forEach(k=>{const [c,y]=k.split(',').map(Number);px(c,y,P[k])});
  px(bx,seat+n+2,'#5a5652');px(bx+1,seat+n+2,'#5a5652'); // thin dark stirrup (a bright one read as a hoof)
  // reins: hand to the bit in a soft curve
  const bit=rideBit(G);if(bit){const hx=19,hy=seat-3-Math.max(0,I.crotch-12),by=yH+bit[1];
    for(let k=1;k<12;k++){const t=k/12;px(Math.round(hx+(bit[0]-hx)*t),Math.round(hy+(by-hy)*t+Math.sin(t*Math.PI)*1.5),'#1e120a')}px(hx,hy,'#d9a77c')}
}
// North and south riding views (owner OK'd the drafts Nov 30; tools/horse_south.py and tools/horse_north.py rider_frame).
// Riding steeply up or down the screen shows the horse from behind or the front (21 x 26 frames, never mirrored).
// Which way you're going is worked out from how your position changed, smoothed over a few frames so one odd step
// doesn't flip it; tiny moves (pushed a pixel) are ignored. Fights and casts stay side-on.
const RIDE_VIEW={x:null,y:null,vx:0,vy:0,ns:''};
const rideState=e=>!e||e===player?RIDE_VIEW:(e.rv||(e.rv={x:null,y:null,vx:0,vy:0,ns:''})); // another player's view is kept on them (M1)
function rideView(moving,e){e=e||player;const R=rideState(e),dx=R.x===null?0:e.x-R.x,dy=R.y===null?0:e.y-R.y;R.x=e.x;R.y=e.y;
  if(Math.hypot(dx,dy)>12){R.vx=R.vy=0;return R.ns} // a teleport or zone change, not a step
  R.vx=R.vx*0.6+dx*0.4;R.vy=R.vy*0.6+dy*0.4;
  if(e===player?inCombat()||player.cast||player.pose:e.cast||e.pose)return R.ns=''; // attacks and casts are drawn side-on
  if(moving&&Math.hypot(R.vx,R.vy)>0.15)R.ns=nsView(R.ns,R.vx,R.vy);
  return R.ns}
// The rider's back for the north view, made from your own picture (gear included), the way tools/horse_north.py
// rider_back does: mirrored (the weapon swaps hands, owner wanted that), the face filled with the back of the head (the
// hair, hood or hat colour round it), the nape a shade darker, and front-only bits (beard, mask, emblem) covered.
const BACK_FACE={wizard:[[214,208,190]],rogue:[[163,42,52]],necro:[[176,138,224],[34,30,27]],enchanter:[[236,230,218],[192,156,255],[154,122,192]],shadowknight:[[255,59,48]],shaman:[[176,64,46],[228,220,203]]}; // beard, mask, hood shadow; Enchanter's pale mask, SK's red eyes, Shaman's warpaint
const BACK_FRONT={wizard:[[214,208,190]],rogue:[[163,42,52]],necro:[[228,220,203]],paladin:[[201,162,39]]}; // beard, mask, clasp, emblem
const BACK_HAIR={wizard:[180,174,158],paladin:[154,158,172],warrior:[110,74,42],shadowknight:[78,80,96],shaman:[138,112,86]}; // grey hair under the hat; the back of the steel helm; the Warrior's brown hair (the vote picked his red bandana)
function riderBack(pim,cls){cls=cls||CLS;if(pim._back)return pim._back;const w=pim.w,h=pim.h,off=pim.h-(pim.by||0)-18,S=pim.px,cx=(w-15)>>1;
  const P=new Uint8ClampedArray(w*h*4);if(S)for(let y=0;y<h;y++)for(let x=0;x<w;x++)for(let k=0;k<4;k++)P[(y*w+x)*4+k]=S[(y*w+w-1-x)*4+k];
  const at=(x,y)=>x>=0&&y>=0&&x<w&&y<h?(y*w+x)*4:-1,op=(x,y)=>{const o=at(x,y);return o>=0&&P[o+3]>0},
    rgb=(x,y)=>{const o=at(x,y);return P[o]+','+P[o+1]+','+P[o+2]},set=(x,y,c)=>{const o=at(x,y);P[o]=c[0];P[o+1]=c[1];P[o+2]=c[2];P[o+3]=255},
    key=c=>c.join(','),SKIN={'217,167,124':1,'240,201,154':1},KK='11,10,15',
    extra={};(BACK_FACE[cls]||[]).forEach(c=>extra[key(c)]=1);
  const face={},fk=(x,y)=>x+','+y;let x0=1e9,x1=-1,y0=1e9,y1=-1,any=false;
  // the face ends a few rows under the eyes, so arms and hands lower down never count as face (the Warrior's shoulders went red)
  let eyeY=-1;for(let y=0;y<h&&eyeY<0;y++)for(let x=0;x<w;x++)if(op(x,y)&&rgb(x,y)==='26,24,32'){eyeY=y;break}
  const lastY=eyeY>=0?eyeY+2:off+8;
  for(let y=0;y<h&&y-off<=10&&y<=lastY;y++)for(let x=0;x<w;x++){if(!op(x,y))continue;const c=rgb(x,y);
    if(SKIN[c]||c==='26,24,32'||extra[c]) /* the light skin pixel counts too now (the Monk's forehead showed through); hands are below lastY */{face[fk(x,y)]=[x,y];any=true;x0=Math.min(x0,x);x1=Math.max(x1,x);y0=Math.min(y0,y);y1=Math.max(y1,y)}}
  if(any){
    for(let y=y0;y<=y1;y++)for(let x=x0;x<=x1;x++) // the dark inside of a hood, the outline round eyes and chin, inside the face box
      if(op(x,y)&&rgb(x,y)===KK&&op(x+1,y)&&op(x-1,y)&&op(x,y+1)&&op(x,y-1))face[fk(x,y)]=[x,y];
    let hair=BACK_HAIR[cls];
    if(!hair){const v={};let best=null,bn=0;Object.keys(face).forEach(k=>{const [x,y]=face[k];[[1,0,2],[-1,0,2],[0,-1,1]].forEach(([dx,dy,wt])=>{const q=fk(x+dx,y+dy);
        if(!face[q]&&op(x+dx,y+dy)&&rgb(x+dx,y+dy)!==KK){const c=rgb(x+dx,y+dy);v[c]=(v[c]||0)+wt;if(v[c]>bn){bn=v[c];best=c}}})});
      hair=best?best.split(',').map(Number):[60,50,44]}
    const dk=hair.map(c=>Math.floor(c*0.72));
    Object.keys(face).forEach(k=>set(face[k][0],face[k][1],hair));
    for(let x=x0;x<=x1;x++){let n=0,mx=-1;Object.keys(face).forEach(k=>{if(face[k][0]===x){n++;mx=Math.max(mx,face[k][1])}});if(mx===y1&&n>1)set(x,y1,dk)} // the nape in shadow
    // front-only details below the face, covered by the colour beside them (a belt stays a belt); rare chest bits too
    const drop={};(BACK_FRONT[cls]||[]).forEach(c=>drop[key(c)]=1);const torso=[],cnt={};
    for(let x=3+cx;x<=11+cx;x++)for(let y=y1+1;y-off<=14&&y<h;y++)if(op(x,y)){torso.push([x,y]);const c=rgb(x,y);cnt[c]=(cnt[c]||0)+1}
    const bad={};torso.forEach(([x,y])=>{const c=rgb(x,y);if(drop[c]||(cnt[c]<=3&&!SKIN[c]&&c!==KK))bad[fk(x,y)]=[x,y]});
    const ok=(x,y)=>op(x,y)&&rgb(x,y)!==KK&&!drop[rgb(x,y)];
    for(let it=0;it<4;it++)Object.keys(bad).map(k=>bad[k]).sort((a,b)=>a[0]-b[0]||a[1]-b[1]).forEach(([x,y])=>{
      if(ok(x-1,y)&&ok(x+1,y)&&!bad[fk(x-1,y)]&&!bad[fk(x+1,y)]&&rgb(x-1,y)===rgb(x+1,y)){set(x,y,rgb(x-1,y).split(',').map(Number));delete bad[fk(x,y)];return}
      const v={};let best=null,bn=0;[[-1,0],[1,0],[0,-1],[0,1],[-1,-1],[1,1],[-1,1],[1,-1]].forEach(([dx,dy])=>{const qx=x+dx,qy=y+dy;
        if(!op(qx,qy)||bad[fk(qx,qy)])return;const c=rgb(qx,qy);if(c===KK||SKIN[c])return;v[c]=(v[c]||0)+1;if(v[c]>bn){bn=v[c];best=c}});
      if(best){set(x,y,best.split(',').map(Number));delete bad[fk(x,y)]}})}
  const c=document.createElement('canvas');c.width=w;c.height=h;const g=c.getContext('2d'),id=g.createImageData(w,h);id.data.set(P);putPx(g,id);
  return pim._back=c}
// Rider's legs in the front and back views (owner, Nov 30 night: the long hanging legs looked wonky and went down way too
// far; from behind they were cut off; take 2 stuck out sideways like stubs). Seen from the front or back a rider's legs
// come out of the hips over the horse's back and hang down its sides: thigh, knee, a short shin (n-1 rows, so shorter
// characters get shorter legs), the boot. Outlined below the seat so a dark line parts leg from horse. No stirrup.
// The same in both views; the right leg mirrors the left.
function rideLegs(x0,seat,I,C){const px=(c,y,col)=>{lx.fillStyle=col;lx.fillRect(x0+c,y,1,1)},P={},n=Math.max(2,I.n),sum=c=>{const v=rgbaOf(c)||[0,0,0];return v[0]+v[1]+v[2]};
  let boot=C.boot;if(sum(boot)>=sum(C.trou)-30){const v=rgbaOf(boot)||[60,50,44];boot='rgb('+v.slice(0,3).map(q=>Math.floor(q*0.7)).join(',')+')'} // the boot always reads darker than the trousers
  [c=>c,c=>20-c].forEach(m=>{const put=(c,y,col)=>P[m(c)+','+y]=col;
    put(5,seat+1,I.robe?C.hem:C.trou);put(6,seat+1,I.robe?C.hem:C.trou); // thigh, out of the hips over the horse's back
    put(4,seat+2,C.trou);put(5,seat+2,C.trou); // knee, at the horse's side
    for(let y=seat+3;y<=seat+n+1;y++)put(4,y,C.trou); // shin straight down, n-1 rows (shorter characters, shorter legs)
    put(3,seat+n+2,boot);put(4,seat+n+2,boot)}); // the boot
  Object.keys(P).forEach(k=>{const [c,y]=k.split(',').map(Number);[[1,0],[-1,0],[0,1],[0,-1]].forEach(o=>{const q=(c+o[0])+','+(y+o[1]);if(!P[q]&&y+o[1]>seat)px(c+o[0],y+o[1],'#0b0a0f')})});
  Object.keys(P).forEach(k=>{const [c,y]=k.split(',').map(Number);px(c,y,P[k])})}
function drawMountedNS(pim,moving,ns,e,cls){e=e||player;cls=cls||CLS;
  const i=moving?Math.floor(time*1000/HORSE_T.trot)%6:0,st=ns+(moving?'_trot':'_stand');
  const x0=Math.round(e.x)-10,yH=Math.round(e.y+1)-26,bob=moving?TROT_BY[(i+5)%6]:0;
  drawRidden([st,i],e.x,e.y+1,1,e);
  const I=rideInfo(cls),C=rideCols(pim,I),off=pim.h-(pim.by||0)-18,top=I.crotch+off+1,rx=x0+10-(pim.w>>1); // rows down to the crotch sit in the saddle
  if(ns==='s'){const seat=yH+HORSE_NS.sSeat+bob; // facing you: body in the saddle, legs both sides, then the neck and head in front
    if(top>0)lx.drawImage(pim.c,0,0,pim.w,top,rx,seat-top+1,pim.w,top);
    rideLegs(x0,seat,I,C);
    drawRidden(['s_front_'+(moving?'trot':'stand'),i],e.x,e.y+1,1,e);if(HORSE2)drawReinsS(moving?'_trot':'_stand',i,x0,yH,seat)}
  else{const seat=yH+HORSE_NS.nSeat+bob; // going away: legs down the sides, then your back over the horse's neck
    rideLegs(x0,seat,I,C);
    if(top>0)lx.drawImage(riderBack(pim,cls),0,0,pim.w,top,rx,seat-top+1,pim.w,top)}}
// Animation round (v0.211, owner OK'd all): the named moves play as cast frames (Bride's Wail, Pale Rat's call, Ironshell
// tucking in); Old Scar's rend replaces every third bite. (Enemy big-hit gleam taken out, v0.217: physical attacks stay physical.)
Object.keys(ROUND_FX.casts).forEach(k=>{MOB_CAST_IMG[k]=MOB_CAST_IMG[k]||{};Object.keys(ROUND_FX.casts[k]).forEach(n=>{const C=ROUND_FX.casts[k][n],f=p=>({im:mk(p.rows,C.pal),ax:p.ax,by:p.by});MOB_CAST_IMG[k][n]={h:C.h.map(f),r:C.r.map(f),rt:C.rt}})});
const MOB_REND_IMG={};Object.keys(ROUND_FX.rend).forEach(k=>{const R=ROUND_FX.rend[k];MOB_REND_IMG[k]={t:R.t,life:R.t.reduce((a,b)=>a+b,0),f:R.f.map(p=>({im:mk(p.rows,R.pal),ax:p.ax,by:p.by}))}});
// Old Scar is blind in his right eye (Art 1, v0.305, owner: "a red eye when he turns the other way"). His side pictures
// face right, so we see the milky eye; facing left the game shows the mirrored copy (.f), which would put the blind eye on
// his left too. So each mirrored copy is redrawn from the same grid with the milky colour swapped for a red eye. Matched by
// colour, not letter, because his walk, attack, rend and death grids each use their own letters. Looks only.
const EYE_SWAP={oldscar:{from:'#c8c4bc',to:'#ff3b30'}};
function eyeSwapF(im,rows,pal,sw){const p={};for(const k in pal)p[k]=pal[k].toLowerCase()===sw.from?sw.to:pal[k];im.f=mk(rows,p).f}
Object.keys(EYE_SWAP).forEach(k=>{const sw=EYE_SWAP[k],S=REDO_SPR,P=MOB_POSES[k],D=MOB_POSES._deaths[k],R=ROUND_FX.rend[k];
  if(IMG[k]&&S[k]){eyeSwapF(IMG[k],S[k],REDO_PAL[k],sw);if(S[k+'step']&&IMG[k].steps)eyeSwapF(IMG[k].steps[0],S[k+'step'],REDO_PAL[k],sw)} // both steps share one picture
  if(P&&MOB_POSE_IMG[k])['wind','wind2','smear0','smear','hit','rec'].forEach(s=>{if(P[s])eyeSwapF(MOB_POSE_IMG[k][s].im,P[s].rows,P.pal,sw)});
  if(D&&MOB_DEATH_IMG[k])D.f.forEach((p,i)=>eyeSwapF(MOB_DEATH_IMG[k].f[i].im,p.rows,D.pal,sw));
  if(R&&MOB_REND_IMG[k])R.f.forEach((p,i)=>eyeSwapF(MOB_REND_IMG[k].f[i].im,p.rows,R.pal,sw));
  const DB=DIR_IMG[k]&&DIR_IMG[k].b.e;if(DB)Object.keys(DB).forEach(s=>eyeSwapF(DB[s].im,DB[s].rows,DIR_IMG[k].pal,sw))}); // his 8-direction side bite facing left

// Player classes' standing and walking pictures read as facing left (owner, Nov 30: lit from the top-left, so the shadowed
// side of hoods, robes and hair sat at the front, and hair and hat tips trailed the wrong way). Option A (owner's pick): draw
// them mirrored when standing and walking; attack and cast poses stay as drawn, since they reach toward the target.
// Set to 1 to undo. The full fix (mirror the shading on the art itself, poses included) is a card for Art 1.
const WALK_FLIP=-1;
// Dead that wait for you (Dec 14, Dungeon 1's cistern; js/world.js lieUp). Owner (Dec 14): no new lying-down art, "do it
// with what we already have". A skeleton is its real death played backwards (owner 15:53: "animate it one way, then do it
// backwards", like the Skeleton King): the first time it's drawn, anim.js boneCollapse runs its fall to a pile once, off
// screen, and every step is kept (lieCollapse); it waits as the last step (the heap, skull on top) and rises by playing
// the steps in reverse, so the bones go back up exactly the way they came down and the body grows back from its feet.
// A corpse waits under the water (a bubble now and then) and claws up out of the water line like the Prior's drowned
// dead; on dry stone the floor cracks open into a dark hole and it climbs out of that, the hole closing behind it.
// Same timing on a guest's copy (LIE.up). Returns false for anything else (it just stands).
const LIE_FALL=0.7,LIE_STEP=1/60;
function lieCollapse(m,img){if(m._fall)return m._fall;const n0=fxo.length,np=parts.length;boneCollapse(m,img);const f=fxo.splice(n0,1)[0];
  const snap=()=>({pc:f.pc.map(q=>[q.x,q.y,q.ang]),sk:[f.sk.x,f.sk.y,f.sk.ang]}),st=[];f.puffed=1;
  for(let t=0;t<=LIE_FALL+1e-6;t+=LIE_STEP){f.t=t;st.push(snap());bonesTick(f,LIE_STEP)}
  parts.length=np; // the dust and chips of the practice fall never show
  f.life=99;return m._fall={f:f,st:st}}
function lieDraw(m){const img=IMG[m.def.img];if(!img)return false;const skel=m.def.img==='skel'||m.def.death==='bones',x=Math.round(m.x),y=Math.round(m.y);
  const SA=slowArea,tx=Math.floor(m.x/T),ty=Math.floor(m.y/T),wet=!!(SA&&tx>=0&&ty>=0&&tx<SA.w&&ty<SA.h&&SA.slow[ty*SA.w+tx]);
  const p=m.lying?0:Math.min(1,1-Math.max(0,m.getUp||0)/LIE.up); // 0 waiting .. 1 up
  if(skel){const F=lieCollapse(m,img),f=F.f,tr=(1-p)*LIE_FALL,k=Math.min(F.st.length-1,Math.round(tr/LIE_STEP)),S=F.st[k];
    f.t=tr;f.x=m.x;f.y=m.y+1;f.pc.forEach((q,i)=>{q.x=S.pc[i][0];q.y=S.pc[i][1];q.ang=S.pc[i][2]});f.sk.x=S.sk[0];f.sk.y=S.sk[1];f.sk.ang=S.sk[2];
    if(tr<0.14){m._nsh=img.h} else m._nsh=6;
    if(tr<=0.001){drawSprite(img,x,y+1,m.dir,0,false);return true}
    bonesDraw(f);return true}
  // a corpse: under the water, or under the floor, until it claws its way up out of it
  if(p<=0){m._nsh=4;if(wet){const k=(time*0.7+x*0.37)%3;if(k<0.6){lx.globalAlpha=0.5*(1-k/0.6);lx.fillStyle=AP.floodHi;lx.fillRect(x-2+Math.round(Math.sin(x)*2),y-1-Math.round(k*3),1,1);lx.globalAlpha=1}}return true}
  const gr=!wet&&graveAt(m)?Math.round(p<0.55?15:15*(1-p)/0.45):0,inG=!wet&&graveAt(m); // out of an open grave: he starts inside it and hauls himself over the near edge (GD1)
  if(!wet&&!inG){ // the hole: cracks open (first 20%), stays while it climbs, closes over the last 15%
    const o=p<0.2?p/0.2:p>0.85?(1-p)/0.15:1,hw=Math.max(1,Math.round(8*o)),hh=Math.max(1,Math.round(3*o));
    lx.fillStyle='#3a342c';lx.fillRect(x-hw-1,y-hh,hw*2+2,hh*2+1); // broken rim of the flagstones
    lx.fillStyle='#060508';lx.fillRect(x-hw,y-hh+1,hw*2,hh*2-1);lx.fillRect(x-hw+1,y-hh,hw*2-2,hh*2+1);
    lx.fillStyle='#5a5248';for(let i=0;i<4;i++)lx.fillRect(x-hw-2+((i*7+x)%(hw*2+4)),y+hh+(i%2),1,1)} // chips thrown out round it
  const rise=Math.round(img.h*(1-p)*0.9);m._nsh=img.h-rise;const sh=p<0.25?(Math.floor(time*30)%2?1:-1):0;
  lx.save();lx.beginPath();lx.rect(x-img.w,y-gr+2-img.h-2,img.w*2,img.h+2);lx.clip();drawSprite(img,x+sh,y-gr+1+rise,m.dir,0,false);lx.restore();
  if(wet&&p<1){lx.globalAlpha=0.6;lx.fillStyle=AP.floodHi;lx.fillRect(x-(img.w>>1)-1+(Math.floor(time*12)%2),y,img.w+2,1);lx.globalAlpha=1} // water breaking round it
  return true}
function drawSprite(img,x,y,dir,bob,sit){
  const im=dir<0?img.f:img.c,w=img.w,h=img.h;
  // Round the position first, then offset by whole pixels: with an odd width (15) Math.round(x-w/2) flipped a pixel out of step with the camera, so sprites shook while walking sideways (v0.27.4).
  const dx=Math.round(x)-(w>>1),dy=Math.round(y)-h+(img.by||0)+(bob||0);
  if(sit){lx.drawImage(im,0,0,w,h-4,dx,dy+4,w,h-4)}else lx.drawImage(im,dx,dy);
}
// A pose frame can be wider than the standing body (a sword thrust out front): ax is the column that lines up with the
// body's middle, so the body stays put and only the weapon reaches out. Facing left, the frame is mirrored, and so is ax.
// v0.198: the flood draining: a whirlpool where it goes down. v0.202 (owner: "too flashy, make it smaller, read better"):
// small and quiet now: two thin arms of slightly lighter water curling into a dark dimple, in the water's own muted
// colours (no white foam), half see-through, shrinking from about 10 px across to nothing as the water goes.
function drainDraw(){const A=curArea(),D=A&&A.drain;if(!D)return;const left=D.list.length/Math.max(1,D.n),R=3+7*Math.max(left,0.25),sp=time*3;
  lx.globalAlpha=Math.min(1,D.t*2)*0.6*Math.min(1,0.4+left*2);
  for(let a=0;a<2;a++)for(let j=0;j<7;j++){const r=R*(1-j/7),an=sp+a*3.1416+j*0.6;lx.fillStyle=j===0?'#6f9c90':j%2?'#4a7068':'#36564f';
    lx.fillRect(Math.round(D.x+Math.cos(an)*r),Math.round(D.y+Math.sin(an)*r*0.55),1,1)}
  lx.fillStyle='#142220';lx.fillRect(Math.round(D.x)-1,Math.round(D.y),3,1);lx.globalAlpha=1}
// Smooth water (card "Smooth rising water"): the water's end picture (world.js floodFx) faded in over the floor in 4 px
// squares, each one as the water reaches it, so the edge flows outward instead of jumping a ring of tiles at a time.
// A thin broken foam line in the water's own muted colours rides the edge where it's still coming in. Draining is the
// same backwards: wet stone shows through as the water goes, with a darker wet line where the water's edge pulls back.
const FLW={b:4,fade:0.35}; // square size (px); seconds each square takes to fade in
// Once per overlay: each square's own time, blended from its tile's time and its neighbours' (so the edge moves smoothly
// across a tile, not tile by tile), a little ragged, and which way the edge is heading there (where the foam goes).
function floodPrep(fx,A){const w=A.w,h=A.h,G=new Float32Array(w*h).fill(NaN),n=T/FLW.b;
  if(fx.wet0)for(let i=0;i<G.length;i++)if(fx.wet0[i])G[i]=-FLW.fade; // water already there (the middle pool): the edge grows out of it
  fx.tiles.forEach(q=>{G[q.y*w+q.x]=q.at});
  fx.tiles.forEach(q=>{const own=q.at,g=(x,y)=>{if(x<0||y<0||x>=w||y>=h)return own;const v=G[y*w+x];return v!==v?own:v};
    const f=(u,v)=>{const x0=Math.floor(u),y0=Math.floor(v),a=u-x0,b=v-y0;return (g(x0,y0)*(1-a)+g(x0+1,y0)*a)*(1-b)+(g(x0,y0+1)*(1-a)+g(x0+1,y0+1)*a)*b};
    const step=Math.max(0.05,...[[1,0],[-1,0],[0,1],[0,-1]].map(([dx,dy])=>Math.abs(g(q.x+dx,q.y+dy)-own)));
    q.sub=new Float32Array(n*n);q.dir=new Uint8Array(n*n);q.lo=1e9;q.hi=-1e9;
    for(let j=0;j<n;j++)for(let i=0;i<n;i++){const u=q.x+(i+0.5)/n-0.5,v=q.y+(j+0.5)/n-0.5,k=j*n+i;
      const s=f(u,v)+(ah(q.x*n+i,q.y*n+j,7)-0.5)*0.5*step;q.sub[k]=s;q.lo=Math.min(q.lo,s);q.hi=Math.max(q.hi,s);
      const e=0.25,d=[f(u+e,v),f(u,v+e),f(u-e,v),f(u,v-e)];q.dir[k]=d.indexOf(Math.max(...d))}}); // 0 right, 1 down, 2 left, 3 up: toward later water
  fx.prep=1}
function floodDraw(A){if(!A.flx||!A.flx.length)return;const b=FLW.b,n=T/b;
  A.flx.forEach(fx=>{const F=fx.F;if(!F)return;if(!fx.prep)floodPrep(fx,A);
    const t=fx.clock(),ramp=fx.frozen?1:Math.min(1,(t-fx.readyT)/FLW.fade+0.001),rise=fx.kind==='rise',tk=Math.floor(time*2.5); 
    const foam=rise?['#86b4a6','#5a8478']:['#33505c','#0f181e'];
    for(let ti=0;ti<fx.tiles.length;ti++){const q=fx.tiles[ti],X=q.x*T,Y=q.y*T;
      if(X+T<camX||X>camX+VW||Y+T<camY||Y>camY+VH)continue;
      if(fx.frozen){if(q.wet)lx.drawImage(F,X,Y,T,T,X,Y,T,T);continue} // rising stopped: only what really rose
      if(t<q.lo-FLW.fade)continue;
      if(t>=q.hi&&ramp>=1){lx.drawImage(F,X,Y,T,T,X,Y,T,T);continue}
      for(let k=0;k<n*n;k++){const p=Math.min(1,(t-q.sub[k]+FLW.fade)/FLW.fade)*ramp;if(p<=0)continue;
        const sx=X+(k%n)*b,sy=Y+Math.floor(k/n)*b;lx.globalAlpha=p;lx.drawImage(F,sx,sy,b,b,sx,sy,b,b);
        if(p<0.45){const d=q.dir[k];lx.globalAlpha=Math.sin(Math.PI*p/0.45)*0.85; // the edge line (only the squares just starting, so it stays thin), broken and shimmering
          for(let m=0;m<b;m++){if((sx+sy+m+tk)%5===0)continue;lx.fillStyle=foam[(sx+m+tk)%3?0:1];
            if(d===0)lx.fillRect(sx+b-1,sy+m,1,1);else if(d===2)lx.fillRect(sx,sy+m,1,1);else if(d===1)lx.fillRect(sx+m,sy+b-1,1,1);else lx.fillRect(sx+m,sy,1,1)}}}
      lx.globalAlpha=1}})}
// iw: the mob's standing width. Facing left, an even-width standing picture mirrors one pixel over (drawSprite), so its
// frames follow it, or the body twitched a pixel on every left-facing swing (Art, Nov 28).
function drawPose(p,x,y,dir,iw){const im=p.im,dx=Math.round(x)-(dir<0?im.w-1-p.ax-(iw?iw-1-2*(iw>>1):0):p.ax),dy=Math.round(y)-im.h+(p.by||0)+(im.by||0);lx.drawImage(dir<0?im.f:im.c,dx,dy)} // im.by: a player frame grown at the bottom to fit a weapon
function line(x0,y0,x1,y1,col){x0=Math.round(x0);y0=Math.round(y0);x1=Math.round(x1);y1=Math.round(y1);
  const dx=Math.abs(x1-x0),dy=-Math.abs(y1-y0),sx=x0<x1?1:-1,sy=y0<y1?1:-1;let err=dx+dy;lx.fillStyle=col;
  for(let i=0;i<400;i++){lx.fillRect(x0,y0,1,1);if(x0===x1&&y0===y1)break;const e2=2*err;if(e2>=dy){err+=dy;x0+=sx}if(e2<=dx){err+=dx;y0+=sy}}}
// Trees on screen (v0.92, optimization lane): areas hold thousands of trees (Wolfwood ~3,000 counting the woods past the
// edges) and checking every one each frame made most of the frame's garbage. The trees are sorted once into 128-pixel
// squares; each frame only the squares in view are checked. The grid rebuilds itself if the area's tree list changes
// (repaintArea). Visible trees keep the area's list order, so the depth sort draws exactly as before.
// An enemy in the middle of its swing sorts a few pixels further south (Art, v0.225), so its bite or weapon is drawn
// over you instead of vanishing under your sprite when you stand level with it. Only while swT runs (0.2-0.6 s).
const sortY=e=>e.swT>0&&e.swTop?e.y+6:e.y,TG=128,tgOut=[],entsBuf=[],byY=(a,b)=>sortY(a)-sortY(b);
let tgStamp=0;
function treesInView(A){
  const L=A.trees;
  if(A.tg_arr!==L||A.tg_n!==L.length){const g=new Map();
    L.forEach((tr,i)=>{tr.ti=i;for(let cy=Math.floor(tr.b[1]/TG);cy<=Math.floor(tr.b[3]/TG);cy++)for(let cx=Math.floor(tr.b[0]/TG);cx<=Math.floor(tr.b[2]/TG);cx++){
      const k=cx*65536+cy;let c=g.get(k);if(!c)g.set(k,c=[]);c.push(tr)}});
    A.tg=g;A.tg_arr=L;A.tg_n=L.length}
  tgOut.length=0;tgStamp++;
  const x0=Math.floor(camX/TG),x1=Math.floor((camX+VW)/TG),y0=Math.floor(camY/TG),y1=Math.floor((camY+VH)/TG);
  for(let cy=y0;cy<=y1;cy++)for(let cx=x0;cx<=x1;cx++){const c=A.tg.get(cx*65536+cy);if(!c)continue;
    for(let i=0;i<c.length;i++){const tr=c[i];if(tr.ts===tgStamp)continue;tr.ts=tgStamp;
      if(tr.b[2]>=camX&&tr.b[0]<=camX+VW&&tr.b[3]>=camY&&tr.b[1]<=camY+VH)tgOut.push(tr)}}
  return tgOut.sort((a,b)=>a.ti-b.ti)}
// Seamless borders (v0.177, owner): near an edge that leads to another outdoor area, the light's colour fades toward that
// area's, so both sides of the seam meet in the same in-between colour (half and half at the edge, and past it). A map lists
// these as blend: [['west','moonlit',12], ...] (side, the neighbour's tint, how many tiles deep the fade runs, and optionally
// the stretch of that edge it covers, from and to in tiles, when one edge leads to two places).
const tintRGBA=(t,k)=>{const a=AREA_TINT[t]||{amb:0.38,col:'0,0,0'};return [...a.col.split(',').map(Number),1-a.amb]};
// A fade as a ready-made strip one pixel thick, stretched over its band (FPS2, Dec 16): a new gradient every frame took the darkness off
// the graphics card, 80 fps by Ironshell, where two borders' fades meet (owner). v: runs down, not across; p0 to p1: where it goes
// from colour a to colour b, on the darkness picture's own pixels.
const fadeStrips=new Map();
function fadeBand(v,p0,p1,a,b,bx0,by0,bx1,by1){const n=Math.abs(p1-p0),lo=Math.min(p0,p1),key=v+'|'+n+'|'+(p1>p0)+a+b;let c=fadeStrips.get(key);
  if(!c){c=document.createElement('canvas');c.width=v?1:n;c.height=v?n:1;const g=c.getContext('2d'),s=p1>p0?0:n,e=n-s,gr=v?g.createLinearGradient(0,s,0,e):g.createLinearGradient(s,0,e,0);
    gr.addColorStop(0,a);gr.addColorStop(1,b);g.fillStyle=gr;g.fillRect(0,0,c.width,c.height);fadeStrips.set(key,c)}
  const b0=v?by0:bx0,b1=v?by1:bx1,part=(u0,u1,col)=>{u0=Math.max(u0,b0);u1=Math.min(u1,b1);if(u1<=u0)return;
    if(col){dg.fillStyle=col;v?dg.fillRect(bx0,u0,bx1-bx0,u1-u0):dg.fillRect(u0,by0,u1-u0,by1-by0)}
    else v?dg.drawImage(c,0,u0-lo,1,u1-u0,bx0,u0,bx1-bx0,u1-u0):dg.drawImage(c,u0-lo,0,u1-u0,1,u0,by0,u1-u0,by1-by0)};
  dg.imageSmoothingEnabled=false;part(-1e6,lo,p1>p0?a:b);part(lo,lo+n);part(lo+n,1e6,p1>p0?b:a)}
function blendEdges(A,AT,ox,oy,DW,DH){if(!AT)return;const own=tintRGBA(A.tint);
  A.blend.forEach(([side,to,depth,r0,r1],bi)=>{ /* r0..r1 (optional): only this stretch of the edge, in tiles (an edge with two neighbours) */ const nb=tintRGBA(to),mid=own.map((v,i)=>(v+nb[i])/2),css=c=>'rgba('+Math.round(c[0])+','+Math.round(c[1])+','+Math.round(c[2])+','+c[3].toFixed(3)+')';
    const W=A.w*T,H=A.h*T,D=depth*T;let x0,y0,x1,y1,gx0,gy0,gx1,gy1; // band in world pixels, gradient from the edge (mid) inward (own)
    if(side==='west'){x0=-9999;x1=D;y0=-9999;y1=H+9999;gx0=0;gy0=0;gx1=D;gy1=0}
    else if(side==='east'){x0=W-D;x1=W+9999;y0=-9999;y1=H+9999;gx0=W;gy0=0;gx1=W-D;gy1=0}
    else if(side==='north'){y0=-9999;y1=D;x0=-9999;x1=W+9999;gx0=0;gy0=0;gx1=0;gy1=D}
    else{y0=H-D;y1=H+9999;x0=-9999;x1=W+9999;gx0=0;gy0=H;gx1=0;gy1=H-D}
    // A joined border (ED1): one long fade centred on the shared line, from our light to theirs, so both maps show the same light.
    const J=(A.joins||[]).find(q=>q.on&&q.side===side&&MAPS[q.to].tint===to);if(J){const s=J.near?-1:1;if(J.ns){gy0=J.line-s*D;gy1=J.line+s*D;if(J.near)y0=gy1}else{gx0=J.line-s*D;gx1=J.line+s*D;if(J.near)x0=gx1}}
    if(r0!==undefined){if(side==='west'||side==='east'){y0=Math.max(y0,r0*T);y1=Math.min(y1,r1*T)}else{x0=Math.max(x0,r0*T);x1=Math.min(x1,r1*T)}
      if(r0===0){if(side==='west'||side==='east')y0=-9999;else x0=-9999}if(side==='west'||side==='east'?r1*T>=A.h*T:r1*T>=A.w*T){if(side==='west'||side==='east')y1=A.h*T+9999;else x1=A.w*T+9999}}
    const bx0=Math.max(0,x0-ox),by0=Math.max(0,y0-oy),bx1=Math.min(DW,x1-ox),by1=Math.min(DH,y1-oy);if(bx1<=bx0||by1<=by0)return;
    // Where a fade meets one already drawn round the corner, it's laid over it by how strong it is (nothing cut off in a line).
    const ns=side==='north'||side==='south';
    if(A.blend.some((q,i)=>i<bi&&(q[0]==='north'||q[0]==='south')!==ns)){const w=J?1:0.5,lay=(op,c,a)=>{dg.globalCompositeOperation=op;fadeBand(ns,ns?gy0-oy:gx0-ox,ns?gy1-oy:gx1-ox,'rgba('+c+','+a+')','rgba('+c+',0)',bx0,by0,bx1,by1)};
      lay('destination-out','0,0,0',w);lay('lighter',nb.slice(0,3).join(','),nb[3]*w);dg.globalCompositeOperation='source-over';return}
    dg.clearRect(bx0,by0,bx1-bx0,by1-by0);fadeBand(ns,ns?gy0-oy:gx0-ox,ns?gy1-oy:gx1-ox,css(J?nb:mid),css(own),bx0,by0,bx1,by1)})}
// An area's ground and its carried-on edges, seen from camera cX,cY on that area's own grid.
function drawGround(world,cX,cY){
  lx.drawImage(world,0,0);
  // Past the map edges the ground carries on as a mirror of the edge instead of black (owner, v0.55 top and bottom; v0.76
  // left, right and the corners): roads run on, grass and moss keep going. Areas keep ground-only edge strips (no buildings
  // to double up); the older built-in maps mirror the whole edge. Corners mirror the top or bottom strip both ways.
  {const H=world.height,W=world.width,eT=world.edgeTop||world,eB=world.edgeBot||world,eL=world.edgeLeft||world,eR=world.edgeRight||world;
    const ht=Math.min(Math.ceil(-cY)+1,eT.height),hb=Math.min(Math.ceil(cY+VH-H)+1,eB.height),
      wl=Math.min(Math.ceil(-cX)+1,eL.width),wr=Math.min(Math.ceil(cX+VW-W)+1,eR.width);
    // m(img, sx,sy,w,h, flipX,flipY, dx,dy): copy a piece of a strip, mirrored about the map edge at dx / dy.
    const m=(im,sx,sy,w,h,fx,fy,ex,ey)=>{if(w<=1||h<=1)return;lx.save();lx.translate(ex,ey);lx.scale(fx?-1:1,fy?-1:1);lx.drawImage(im,sx,sy,w,h,0,0,w,h);lx.restore()};
    m(eT,0,0,eT.width,ht,0,1,0,0);                              // above the top edge
    m(eB,0,eB.height-hb,eB.width,hb,0,1,0,2*H-(H-hb));          // below the bottom edge
    m(eL,0,0,wl,eL.height,1,0,0,0);                             // left of the left edge
    m(eR,eR.width-wr,0,wr,eR.height,1,0,2*W-(W-wr),0);          // right of the right edge
    const cw=Math.min(wl,eT.width),cr=Math.min(wr,eT.width);
    m(eT,0,0,cw,ht,1,1,0,0);                                    // top-left corner
    m(eT,eT.width-cr,0,cr,ht,1,1,2*W-(W-cr),0);                 // top-right corner
    m(eB,0,eB.height-hb,cw,hb,1,1,0,2*H-(H-hb));                // bottom-left corner
    m(eB,eB.width-cr,eB.height-hb,cr,hb,1,1,2*W-(W-cr),2*H-(H-hb));} // bottom-right corner
}
// Flames in the depth sort (FL1, owner OK'd Dec 14). Fires, candles, torches, braziers, censers, glow caps and foxfire are
// drawn after the lighting so they glow, which put every one of them over anyone standing in front of it (the hero's face
// in the campfire). Each now has a sort line (by: its object's foot, set in area.js). Whoever the depth sort draws after that line
// (south of it, in front) and whose picture overlaps the flame is drawn a second time into that flame's own small cover picture.
// After the lighting a covered flame is drawn by itself, its cover rubbed out of it, and laid on the screen; the others as always.
// The target ring works the same way, at one pixel per game pixel: a dot of it somebody stands on isn't lit (RING1, owner Dec 15: "I
// don't want my characters to be transparent").
// FPS2 (Dec 16): nothing here copies the screen or any other big picture. Copying one into a small picture makes the graphics card
// stop and hand it back, 22-27 ms a frame on his PC in every fight. The small pictures are kept off the card on purpose
// (willReadFrequently) and everything drawn into them is small and off the card too. tools/fight_fps.py counts it ('back').
const offCard=(w,h)=>{const c=document.createElement('canvas');c.width=w;c.height=h;c._offCard=1;return [c,c.getContext('2d',{willReadFrequently:true})]};
// FPS7 (owner's v0.730 report, Dec 19: fights 31-46 fps with a target, 66-79 the second the target dropped, same wolves and
// effects): the ring's cover now stays on the graphics card like the sprites drawn into it, and is laid over the ring's dots
// there (ringCover), so no sprite is copied off the card and nothing is read back.
const onCard=(w,h)=>{const c=document.createElement('canvas');c.width=w;c.height=h;return [c,c.getContext('2d')]};
const FLM=[],flmPool=[],flmHits=[],flmSkip=new Set();let flmOwn=onCard(1,1);
// A small picture of at least w x h, wiped, drawing in world pixels enlarged k times from the world spot (x0, y0).
function flmCanvas(P,w,h,k,x0,y0){let [c,g]=P||onCard(w,h);if(c.width<w||c.height<h){c.width=Math.max(c.width,w);c.height=Math.max(c.height,h)}
  g.setTransform(1,0,0,1,0,0);g.globalAlpha=1;g.globalCompositeOperation='source-over';g.imageSmoothingEnabled=false;g.clearRect(0,0,c.width,c.height);g.setTransform(k,0,0,k,-x0*k,-y0*k);return P||[c,g]}
// The flames on screen this frame, each a box in world pixels with its sort line and the way to draw it alone.
function flmMarkers(A){FLM.length=0;flmSkip.clear();
  const put=(by,x0,y0,x1,y1,ring,f,draw)=>{const m=flmPool[FLM.length]||(flmPool[FLM.length]={});m.by=by;m.x0=x0;m.y0=y0;m.x1=x1;m.y1=y1;m.hit=0;m.ring=ring;m.f=f;m.draw=draw;FLM.push(m)};
  // The target ring joins as a marker under everybody: all who overlap it are its cover (ringCover below).
  for(let i=0;i<ringBox.length;i+=4)put(-1e9,ringBox[i],ringBox[i+1],ringBox[i+2],ringBox[i+3],1);
  if(!A||!A.flames)return;
  const add=(f,x0,y0,x1,y1,draw)=>{if(f.by==null||x1<camX||x0>camX+VW||y1<camY||y0>camY+VH)return;put(f.by,x0,y0,x1,y1,0,f,draw)};
  A.flames.forEach(f=>{if(!f.hid)f.cp?add(f,f.x-5,f.y-9,f.x+5,f.y+4,glowFlame):add(f,f.x-3,f.y-7,f.x+7,f.y+3,glowFlame)}); // every flame shape (big, tiny, lamp, snuffed smoke) fits this box
  (A.caps||[]).forEach(c=>add(c,c.x-2,c.y-10,c.x+18,c.y+16,glowCap));
  (A.fox||[]).forEach(f=>add(f,f.x-1,f.y-8,f.x+17,f.y+14,glowFox))}
// teeLx stands in for lx and draws the same thing on every picture in teeTo, so nobody is drawn twice (their drawing moves clocks along).
const teeTo=[],teeLx={};
for(const k of Object.getOwnPropertyNames(CanvasRenderingContext2D.prototype)){const d=Object.getOwnPropertyDescriptor(CanvasRenderingContext2D.prototype,k);
  if(d.get)Object.defineProperty(teeLx,k,{get(){return teeTo[0][k]},set(v){for(let i=0;i<teeTo.length;i++)teeTo[i][k]=v}});
  else if(typeof d.value==='function'&&k!=='constructor')teeLx[k]=function(...a){const o=teeTo[0][k](...a);for(let i=1;i<teeTo.length;i++)teeTo[i][k](...a);return o}}
// FPS6 (owner, Dec 18: fights drop to 42 fps on his phone, the "light" part 13-14 ms): Chrome keeps even small pictures (a wolf's
// frame, your pet) on the graphics card, so painting them into a cover picture, which is kept off the card, made the card stop and
// hand each one back when the cover was read (ringCover) or laid on (flmUncover): ~30 hand-backs a frame in a fight with a target
// ring. The covers now get an off-card copy of each picture, made once and dropped as soon as the picture is drawn on again.
teeLx.drawImage=function(q,...a){const o=teeTo[0].drawImage(q,...a);if(teeTo.length>1){let c=null;for(let i=1;i<teeTo.length;i++){const t=teeTo[i];t.drawImage(t.canvas._offCard?(c||(c=offCopy(q))):q,...a)}}return o};
const OFF_KEEP=new Set(['getImageData','measureText','isPointInPath','isPointInStroke','getTransform','getLineDash','getContextAttributes','createImageData','createLinearGradient','createRadialGradient','createConicGradient','createPattern','isContextLost','save']);
function offCopy(q){if(!(q instanceof HTMLCanvasElement)||q._offCard)return q;if(q._cpu)return q._cpu;
  const [c,g]=offCard(q.width,q.height);g.drawImage(q,0,0);q._cpu=c;
  if(!q._cpuWatch){q._cpuWatch=1;const x=q.getContext('2d'),P=CanvasRenderingContext2D.prototype; // anything that paints on the picture (or resizes it) drops the copy
    for(const k of Object.getOwnPropertyNames(P)){const d=Object.getOwnPropertyDescriptor(P,k);if(d.get||typeof d.value!=='function'||k==='constructor'||OFF_KEEP.has(k))continue;
      x[k]=function(...b){q._cpu=null;return d.value.apply(this,b)}}
    for(const k of['width','height']){const d=Object.getOwnPropertyDescriptor(HTMLCanvasElement.prototype,k);Object.defineProperty(q,k,{get(){return d.get.call(this)},set(v){q._cpu=null;d.set.call(this,v)},configurable:true})}}
  return c}
// Draw one sorted entry, and into the cover of every flame or ring it stands in front of.
// Does this body really reach the flame? (Dec 24: the wide box above, kept for the target ring, counted anyone within 3 tiles, so
// every wall torch went dull, drawn under the darkness, as soon as you walked up to it.) Bosses get a bigger body, Brother Iris (end) the biggest.
function flmNear(e,m,lo){if(e.fireT)return true;if(e.def&&e.dead)return false;const end=e.def&&e.def.end,big=e.def&&(e.def.boss||e.def.named),im=e.def&&IMG[e.def.img],w=end?30:big?24:im?(im.w>>1)+3:13,u=end?64:big?56:im?im.h+4:23;
  return m.x1>e.x-w+Math.min(0,lo.dx)&&m.x0<e.x+w+Math.max(0,lo.dx)&&m.y1>e.y-u+Math.min(0,lo.dy)&&m.y0<e.y+3+Math.max(0,lo.dy)}
function flmDraw(e,draw){if(!FLM.length){draw();return}
  const tr=!!e.tree,y=e.prop?e.y-5:tr?e.y:sortY(e),/* a sorted prop (HB3) never hides the flame it carries */lo=e===player&&leapOff(e)||{dx:0,dy:0},/* a Monk's leap is drawn back toward its start */
    bx0=tr?e.b[0]:Math.floor(e.x)-48+Math.min(0,lo.dx),by0=tr?e.b[1]:Math.floor(e.y)-96+Math.min(0,lo.dy),bx1=tr?e.b[2]+1:Math.floor(e.x)+48+Math.max(0,lo.dx),by1=tr?e.b[3]+1:Math.floor(e.y)+16+Math.max(0,lo.dy);
  flmHits.length=0;for(let i=0;i<FLM.length;i++){const m=FLM[i];if(y>m.by&&m.x1>bx0&&m.x0<bx1&&m.y1>by0&&m.y0<by1&&(tr||m.ring||flmNear(e,m,lo)))flmHits.push(m)}
  // FPS9: a flame somebody stands in front of is drawn right here, in its place in the sort, just before the first one in front of
  // it (so everyone in front covers it and everyone behind stays behind). Only the target ring still gets a cover.
  let rings=0;for(let i=0;i<flmHits.length;i++){const m=flmHits[i];if(m.ring){flmHits[rings++]=m;continue}if(!m.hit){m.hit=1;m.draw(m.f)}}flmHits.length=rings;
  if(!flmHits.length){draw();return}
  for(const m of flmHits)if(!m.hit){m.hit=1;const k=m.ring?1:S;m.mk=flmCanvas(m.mk||onCard(1,1),(m.x1-m.x0)*k,(m.y1-m.y0)*k,k,m.x0,m.y0)}
  if(tr){draw();const c=e.tree.c;for(const m of flmHits){const g=m.mk[1];g.globalAlpha=e.still||e.a==null?1:e.a;if(e.prop)g.drawImage(c,e.sx,e.sy,e.w,e.h,e.px,e.py,e.w,e.h);else g.drawImage(c,e.px,e.py);g.globalAlpha=1}return}
  const main=lx;teeTo.length=0;teeTo.push(main);for(const m of flmHits)teeTo.push(m.mk[1]);
  lx=teeLx;try{draw()}finally{lx=main;for(let i=1;i<teeTo.length;i++)teeTo[i].globalAlpha=1}}
// FPS9 (owner's v0.775 report, Dec 19: flames still 11-17 ms a frame in Iris's room and the chapel, calm or not): the covers
// themselves were the cost. Drawing everyone in front of a candle into its cover made the phone's graphics chip switch between the
// screen-sized picture and the little cover for every sprite, and the chip pays for each switch; the bill came due when the covers
// were laid on. A covered flame is now drawn in the sort instead (flmDraw), before the darkness, where its own candle light keeps it
// bright; no covers for flames at all. The FPS8 note below is history.
// FPS8 (owner's v0.774 report, Dec 19: Brother Iris's room 29-33 fps in his fight, "flames" 11-15 ms a frame of ~20): the flame
// covers were still kept off the graphics card, so every candle someone stood in front of made the phone copy pictures off the card
// and back, every frame (Iris is big and stands among his candles). Like the ring's cover (FPS7), they now stay on the card: the
// sprites and trees go in as they are, nothing is copied or read back. flmCanvas makes on-card pictures; coverPic and offCopy are
// no longer used by the flames.
// After the lighting: the covered flames. Before drawGlows (which leaves them out, flmSkip), then laid on after it.
function flmCover(){for(const m of FLM)if(m.hit&&!m.ring)flmSkip.add(m.f)}
function flmUncover(){} // FPS9: flames are drawn in the sort now (flmDraw), so there is nothing left to lay on
// Takes the ring's dots somebody stands on out of the list that gets lit. A shadow (half see-through) doesn't count as somebody.
// PASS2 (owner OK'd Dec 16): the build-up as three small marks floating by your character, lighting up one at a time,
// each class its own shape: Cleric a star of Grace, Shadow Knight a blood drop, Paladin a shield, Bard a note.
const PASS_MARK={grace:[0,-1,-1,0,0,0,1,0,0,1],siphon:[0,-1,-1,0,0,0,-1,1,0,1],guard:[-1,-1,0,-1,-1,0,0,0,0,1,-1,1],note:[0,-2,0,-1,0,0,-1,0,-1,1]};
// SKBUG1 (owner, Dec 24: "some weird things that appear next to my character ... We need to get rid of them immediately"): the marks are
// gone for every class; the passive still builds up and pays out (combat.js). Drawing code kept below, unused, in case he wants a new look.
function passMarks(){return;const P=C.pass;if(!P||!P.col||!(player.pb>0)||player.dead)return;const pts=PASS_MARK[P.kind];if(!pts)return;
  const bx=Math.round(player.x)+(player.dir<0?-10:10),by=Math.round(player.y)-21;lx.fillStyle=P.col;
  for(let i=0;i<P.max;i++){const y=by+i*5+Math.round(Math.sin(time*3+i*1.3)*0.8);lx.globalAlpha=i<player.pb?1:0.22;
    for(let k=0;k<pts.length;k+=2)lx.fillRect(bx+pts[k],y+pts[k+1],1,1)}
  lx.globalAlpha=1}
function ringCover(){for(const m of FLM)if(m.ring&&m.hit)return true;return false}
// The ring's dots, half-lit, minus whoever stands on them: all on the card (dots into ringDots, the covers cut out of it).
const ringDots=document.createElement('canvas'),rdg=ringDots.getContext('2d');
function ringLight(ox,oy,DW,DH){
  if(!ringCover()){dg.fillStyle='rgba(0,0,0,0.5)';for(let i=0;i<ringCut.length;i+=2)dg.fillRect(ringCut[i]-ox,ringCut[i+1]-oy,1,1);return}
  if(ringDots.width!==DW||ringDots.height!==DH){ringDots.width=DW;ringDots.height=DH}
  rdg.globalCompositeOperation='source-over';rdg.globalAlpha=1;rdg.clearRect(0,0,DW,DH);rdg.fillStyle='#000';
  for(let i=0;i<ringCut.length;i+=2)rdg.fillRect(ringCut[i]-ox,ringCut[i+1]-oy,1,1);
  rdg.globalCompositeOperation='destination-out';
  for(const m of FLM)if(m.ring&&m.hit)rdg.drawImage(m.mk[0],0,0,m.x1-m.x0,m.y1-m.y0,m.x0-ox,m.y0-oy,m.x1-m.x0,m.y1-m.y0);
  rdg.globalCompositeOperation='source-over';dg.globalAlpha=0.5;dg.drawImage(ringDots,0,0);dg.globalAlpha=1}
// D1PASS (Art 1, live Dec 24): chests are pixel pictures (js/data/d1p_chest.js); ?chest=B is the brass strongbox, else the oak one.
// Each picture is drawn once onto its own canvas. The gold shows for a moment after the lid opens (you just took it), then one coin is left.
const CHEST_TAKE=typeof location!=='undefined'&&/[?&]chest=B/i.test(location.search)?'B':'A',CHEST_PICS={},CHEST_GOLD=1.2;
function chestPic(ch){const n=ch.small?(ch.open?'lockbox_open':'lockbox_shut'):'chest_'+CHEST_TAKE+(ch.open?(time-ch.at<CHEST_GOLD?'_full':'_open'):(ch.tx+ch.ty)%2?'_shut':'_shut2');
  if(CHEST_PICS[n])return CHEST_PICS[n];const t=D1SET[n];if(!t)return null;
  const c=document.createElement('canvas'),g=c.getContext('2d'),sh=t.sh||[],w=t.rows[0].length,x0=Math.min(t.ox,...sh.map(s=>s[0])),y0=Math.min(t.oy,...sh.map(s=>s[1]));
  c.width=Math.max(t.ox+w,...sh.map(s=>s[0]+s[2]))-x0;c.height=Math.max(t.oy+t.rows.length,...sh.map(s=>s[1]+s[3]))-y0;
  g.fillStyle='rgba(8,5,16,0.35)';sh.forEach(s=>g.fillRect(s[0]-x0,s[1]-y0,s[2],s[3]));
  t.rows.forEach((r,y)=>{for(let x=0;x<r.length;x++)if(r[x]!=='.'){g.fillStyle=t.pal[r[x]];g.fillRect(t.ox+x-x0,t.oy+y-y0,1,1)}});
  return CHEST_PICS[n]={c:c,x:x0,y:y0}}
// v0.194: a chest that pops up where a boss vanished drops in from a little above, lands with a bump of dust. Sorted with
// characters since HB3 (you used to stand on the lid when you were behind it).
function drawChest(ch){if(ch.popAt&&time<ch.popAt)return;const pp=ch.popAt?Math.min(1,(time-ch.popAt)/0.22):1,x=Math.round(ch.x),y=Math.round(ch.y-(1-pp*pp)*14),f=(X,Y,w,h,c)=>{lx.fillStyle=c;lx.fillRect(X,Y,w,h)};
    if(ch.popAt&&pp>=1&&!ch.landed){ch.landed=1;fxBits(ch.x,ch.y,['#6e6458','#8a7f70','#5a5248'],10,18,4,0.9)}
    const cp=D1PROPS_ON&&chestPic(ch);if(cp){lx.drawImage(cp.c,x+cp.x,y+cp.y);return}
    if(ch.small){ // GD1: a lockbox half sunk in dug earth: a mound, the iron-bound lid just proud of it
      f(x-8,y-2,16,4,'#1c1510');f(x-7,y-3,14,4,'#3e2e20');f(x-5,y-4,10,1,'#4e3a28');
      if(ch.open){f(x-5,y-10,10,10,AP.out);f(x-4,y-9,8,2,AP.woodHi);f(x-4,y-6,8,1,'#120d0a');f(x-4,y-4,8,3,AP.wood);f(x-4,y-4,8,1,AP.woodHi)}else{f(x-5,y-7,10,6,AP.out);f(x-4,y-6,8,2,AP.woodHi);f(x-4,y-4,8,3,AP.wood)}
      [-3,2].forEach(i=>{if(ch.open){f(x+i,y-9,1,2,AP.bell);f(x+i,y-4,1,3,AP.bell)}else f(x+i,y-6,1,4,AP.bell)});if(!ch.open)f(x-1,y-4,2,2,AP.bellHi);
      f(x-7,y-1,4,2,'#4e3a28');f(x+3,y-1,4,2,'#4e3a28');f(x-2,y,5,1,'#5c4630');return}
    if(ch.open){f(x-7,y-12,14,14,AP.out);f(x-6,y-11,12,3,AP.woodHi);f(x-6,y-8,12,1,AP.woodDk);f(x-6,y-7,12,8,AP.wood);f(x-5,y-7,10,3,'#120d0a');f(x-6,y-3,12,1,AP.bell)} // lid up, empty inside
    else{f(x-7,y-8,14,10,AP.out);f(x-6,y-7,12,8,AP.wood);f(x-6,y-7,12,2,AP.woodHi);f(x-6,y-4,12,1,AP.bell);f(x-1,y-5,2,3,AP.bellHi)}}
let time=0;
// The world is painted small, then enlarged once (OPT1, Dec 15). One canvas pixel per game pixel, on small spare canvases the size
// of the view plus a pixel to spare each side:
//   wcv  ground, floor effects and everything that stands still, then the effects over it, the darkness and the firelight: the
//        whole finished picture, except where somebody moves
//   gcv  a copy of wcv before the trees went on; ocv  sparks, beams, smoke and other effects; glo  the firelight
// wcv goes on the screen in one go, laid to the exact screen pixel. Movers have to glide one SCREEN pixel at a time (v0.45; v0.607
// painted them small too and the world "jittered"), so the squares of the view anyone moving touches (DC game pixels each) are
// left out of that and painted at full size: ground, then whoever and whatever tree is there in order, effects, darkness, light.
// Why: a tree near anyone moving used to go full size, and every tree touching that tree too (up to 125 in the crossroads, two
// thirds of a frame without a graphics card), and the darkness and firelight were laid over the whole screen.
const DC=16,small=()=>{const c=document.createElement('canvas');return [c,c.getContext('2d')]};
const [wcv,wx]=small(),[gcv,gx]=small(),[ocv,wo]=small(),[glo,gl]=small();let worldOf=null;
// mcv: everyone who moves, and every tree near them, full size on clear ground (FPS2, Dec 16). Laid on the screen in the same runs of
// squares. Before, the screen was clipped to those squares: one rectangle when you're alone, but with a pack round you an odd shape,
// which a browser has to draw as a screen-sized mask and send to the graphics card every frame.
const [mcv,mg]=small();
// Without a graphics card it's the other way round: an odd-shaped clip and a copy off the screen are cheap, filling pixels is dear. So
// there the movers go straight onto the clipped screen, as in v0.616. noCard: asked once, by the name the browser gives its 3D
// drawing; ?card=1 or ?card=0 picks by hand, for tests.
let cardName=null;
function cardInfo(){if(cardName!==null)return cardName;cardName='';try{const g=document.createElement('canvas').getContext('webgl');
  if(g){const x=g.getExtension('WEBGL_debug_renderer_info');cardName=String(g.getParameter(x?x.UNMASKED_RENDERER_WEBGL:g.RENDERER)||'');const l=g.getExtension('WEBGL_lose_context');if(l)l.loseContext()}}catch(e){}return cardName}
const noCard=/[?&]card=[01]/.test(location.search)?/[?&]card=0/.test(location.search):softCanvas||!cardInfo()||/swiftshader|llvmpipe|softpipe|software|basic render/i.test(cardName);
function runsPath(g,L){const bx=Math.round((Math.floor(camX)-camX)*S),by=Math.round((Math.floor(camY)-camY)*S);g.beginPath();for(const r of L)g.rect(bx+r[0]*S,by+r[1]*S,r[2]*S,r[3]*S)}
function layMovers(L){const bx=Math.round((Math.floor(camX)-camX)*S),by=Math.round((Math.floor(camY)-camY)*S);cx.save();cx.setTransform(1,0,0,1,0,0);
  for(const r of L){const x0=Math.max(0,bx+r[0]*S),y0=Math.max(0,by+r[1]*S),w=Math.min(cv.width,bx+(r[0]+r[2])*S)-x0,h=Math.min(cv.height,by+(r[1]+r[3])*S)-y0;if(w>0&&h>0)cx.drawImage(mcv,x0,y0,w,h,x0,y0,w,h)}cx.restore()}
function worldIn(g){const ox=Math.floor(camX),oy=Math.floor(camY);worldOf={S:S,x:camX,y:camY,w:VW,h:VH};
  S=1;camX=ox;camY=oy;VW+=2;VH+=2; // a pixel to spare on each side, for the camera's fraction
  if(g===wx)[wcv,gcv,ocv,glo].forEach(c=>{if(c.width!==VW||c.height!==VH){c.width=VW;c.height=VH}}); // once a frame
  lx=g;g.setTransform(1,0,0,1,0,0);g.imageSmoothingEnabled=false;g.globalAlpha=1;g.globalCompositeOperation='source-over'}
function worldOut(){const o=worldOf;if(!o)return;worldOf=null;S=o.S;camX=o.x;camY=o.y;VW=o.w;VH=o.h;lx=cx;cx.setTransform(S,0,0,S,0,0);cx.imageSmoothingEnabled=false}
// Does it stand still on whole pixels (a tree, a prop, a chest, a critter)?
const isStill=e=>!!(e.tree||e.prop||e.kind==='chest!'||e.crPast||e.crSort),eb=[0,0,0,0];
// A tree or prop fades to see-through while you (or your target) stand behind it; eased a little each frame.
function stillFade(e){if(e.prop?e.still:e.obj&&e.obj.up)return;const goal=(!(player.dead>0)&&behindTree(player,e))||behindTree(player.target,e)?0.4:1;e.a+=(goal-e.a)*(1-Math.pow(0.8,fk));if(Math.abs(goal-e.a)<0.02)e.a=goal}
const behindTree=(o,tr)=>o&&!o.dead&&o.y<tr.y&&o.x+6>tr.b[0]&&o.x-6<tr.b[2]&&o.y>tr.b[1]+4&&o.y-14<tr.b[3];
// FPS4 (owner, Dec 18: fps falls as he zooms out on his phone): every tree and prop in view was drawn into the small world picture
// every frame (291 trees and ~400 draws at the farthest zoom). Now the ones that stand still are drawn once into their own picture,
// a margin bigger than the view, laid on in one draw. It's redrawn only when the view leaves the margin, the area or its tree list
// changes, or one starts or stops being "live". Live (drawn every frame, in depth order, as before): anything that moves or animates
// (critters, chests, a swinging bell, the stable's horses, the orb's eye, a lifted candlestick), a tree fading because you're
// behind it, and the few buildings with half see-through pixels. A cached one drawn after a live one in depth order is drawn again
// where they meet (scAgain), so the depth order stays exactly as before.
// ?still=0 turns it off to compare.
let STILL_CACHE=!/[?&]still=0/.test(location.search);const SC_M=64,[scv,sg]=small(),SC={A:null,L:null,n:-1,x0:0,y0:0,w:0,h:0,gen:0},scBuf=[],scBox=[];let scSt=0;
// Does this picture have half see-through pixels (asked once per picture)? Those can't be drawn twice, so they stay live. Trees and
// shrubs (pictures with .sh) are drawn cell by cell, always solid, so they're not read back (a read stalls a phone's graphics card).
function scHalf(t){const c=t.c;if(c._half!=null)return c._half;c._half=false;if(t.sh==null&&readsPixels()){const d=c.getContext('2d').getImageData(0,0,c.width,c.height).data;for(let i=3;i<d.length;i+=4)if(d[i]&&d[i]<255){c._half=true;break}}return c._half}
const scCan=e=>!!e.tree&&!e.eye&&!e.live&&!(e.obj&&(e.obj.swing||e.obj.up||e.obj.kind==='stable'))&&(e.prop&&e.still||e.a===1)&&!scHalf(e.tree);
function scBoxOf(e){ // where it can paint, generously (the overlap test must never miss)
  if(e.tree){const m=e.obj&&(e.obj.swing||e.obj.kind==='stable')?10:0,w=e.prop?e.w:e.tree.c.width,h=e.prop?e.h:e.tree.c.height;
    eb[0]=Math.min(e.px,e.b[0])-m;eb[1]=Math.min(e.py,e.b[1])-m;eb[2]=Math.max(e.px+w,e.b[2]+1)+m;eb[3]=Math.max(e.py+h,e.b[3]+1)+m;return}
  const x=Math.round(e.x),y=Math.round(e.y);eb[0]=x-48;eb[1]=y-72;eb[2]=x+48;eb[3]=y+16} // a chest dropping in, a horse, a deer
// The still pictures of area A over the world box x0,y0 (w x h), in the same order the depth sort draws them.
function scBuild(A,x0,y0,w,h){
  if(scv.width!==w||scv.height!==h){scv.width=w;scv.height=h}else{sg.setTransform(1,0,0,1,0,0);sg.clearRect(0,0,w,h)}
  sg.setTransform(1,0,0,1,-x0,-y0);sg.imageSmoothingEnabled=false;sg.globalAlpha=1;sg.globalCompositeOperation='source-over';
  const gen=++SC.gen,L=scBuf;L.length=0;scSt++;
  for(let cy=Math.floor(y0/TG);cy<=Math.floor((y0+h)/TG);cy++)for(let cx=Math.floor(x0/TG);cx<=Math.floor((x0+w)/TG);cx++){const c=A.tg.get(cx*65536+cy);if(!c)continue;
    for(let i=0;i<c.length;i++){const tr=c[i];if(tr.scs===scSt)continue;tr.scs=scSt;
      if(tr.b[2]>=x0&&tr.b[0]<=x0+w&&tr.b[3]>=y0&&tr.b[1]<=y0+h&&scCan(tr))L.push(tr)}}
  L.sort((a,b)=>a.y-b.y||a.ti-b.ti);
  for(let i=0;i<L.length;i++){const e=L[i];e.scG=gen;if(e.prop)sg.drawImage(e.tree.c,e.sx,e.sy,e.w,e.h,e.px,e.py,e.w,e.h);else sg.drawImage(e.tree.c,e.px,e.py)}
  SC.A=A;SC.L=A.trees;SC.n=A.trees.length;SC.x0=x0;SC.y0=y0;SC.w=w;SC.h=h;L.length=0}
// Called inside worldIn (camX, camY whole; VW, VH the small picture): the still things of this frame's sorted list.
function drawStills(ents,A,drawOne){
  let ok=SC.A===A&&SC.L===A.trees&&SC.n===A.trees.length&&camX>=SC.x0&&camY>=SC.y0&&camX+VW<=SC.x0+SC.w&&camY+VH<=SC.y0+SC.h;
  for(let i=0;i<ents.length;i++){const e=ents[i];if(!e.tree)continue;stillFade(e);e.scC=scCan(e);if(ok&&(e.scG===SC.gen)!==e.scC)ok=false} // one in the picture went live, or the other way
  if(!ok)scBuild(A,camX-SC_M,camY-SC_M,VW+2*SC_M,VH+2*SC_M);
  lx.drawImage(scv,camX-SC.x0,camY-SC.y0,VW,VH,camX,camY,VW,VH);
  scBox.length=0;
  for(let i=0;i<ents.length;i++){const e=ents[i];if(!isStill(e))continue;
    if(e.tree&&e.scC){if(scBox.length)scAgain(e);continue}
    drawOne(e,true);scBoxOf(e);scBox.push(eb[0],eb[1],eb[2],eb[3])}} // live (trees were faded above)
// A cached one drawn after a live one in depth order: drawn again, but only where it meets a live one's box, so it covers that one
// as it should and touches nothing else (its pixels are solid or empty, so a second coat looks exactly like the first).
function scAgain(e){const w=e.prop?e.w:e.tree.c.width,h=e.prop?e.h:e.tree.c.height,sx=e.prop?e.sx:0,sy=e.prop?e.sy:0;
  for(let k=0;k<scBox.length;k+=4){const x0=Math.max(e.px,scBox[k]),y0=Math.max(e.py,scBox[k+1]),x1=Math.min(e.px+w,scBox[k+2]),y1=Math.min(e.py+h,scBox[k+3]);
    if(x1>x0&&y1>y0)lx.drawImage(e.tree.c,sx+x0-e.px,sy+y0-e.py,x1-x0,y1-y0,x0,y0,x1-x0,y1-y0)}}
function entBox(e){if(e.tree){const m=e.obj&&(e.obj.swing||e.obj.kind==='stable')?10:0;eb[0]=e.b[0]-m;eb[1]=e.b[1]-m;eb[2]=e.b[2]+1+m;eb[3]=e.b[3]+1+m;return}
  if(e.fireT){eb[0]=e.x-5;eb[1]=Math.floor(e.y)-24;eb[2]=e.x+6;eb[3]=Math.ceil(e.y)+3;return}
  let w=64,u=112;if(e===player||e.net||e.folk||e.p8bl){w=48;u=64}else if(e.def&&!e.def.boss&&!e.def.named&&IMG[e.def.img]){const im=IMG[e.def.img];w=(im.w>>1)+24;u=im.h+28}
  eb[0]=Math.floor(e.x)-w;eb[1]=Math.floor(e.y)-u;eb[2]=Math.floor(e.x)+w;eb[3]=Math.floor(e.y)+20;
  const lo=e===player&&leapOff(e);if(lo){eb[0]+=Math.min(0,lo.dx);eb[1]+=Math.min(0,lo.dy);eb[2]+=Math.max(0,lo.dx);eb[3]+=Math.max(0,lo.dy)}} // a Monk's leap starts back where he jumped from: that ground too, or he's cut off (flmDraw as well)
// The squares painted at full size this frame (dirty[]), and both halves of the view as runs of squares: [x, y, w, h] in game
// pixels from the view's corner.
let dirty=new Uint8Array(1),dCols=0,dRows=0;const runsOn=[],runsOff=[];
function dirtyStart(){dCols=Math.ceil((VW+2)/DC);dRows=Math.ceil((VH+2)/DC);if(dirty.length!==dCols*dRows)dirty=new Uint8Array(dCols*dRows);else dirty.fill(0)}
// mark: these squares are in (returns nothing); otherwise: is any of them in?
function dirtyBox(x0,y0,x1,y1,mark){const ox=Math.floor(camX),oy=Math.floor(camY),a=Math.max(0,Math.floor((x0-ox)/DC)),b=Math.min(dCols-1,Math.floor((x1-ox)/DC)),d=Math.min(dRows-1,Math.floor((y1-oy)/DC));
  for(let y=Math.max(0,Math.floor((y0-oy)/DC));y<=d;y++)for(let x=a;x<=b;x++)if(mark)dirty[y*dCols+x]=1;else if(dirty[y*dCols+x])return true;return false}
function dirtyRuns(){runsOn.length=runsOff.length=0;const W=VW+2,H=VH+2;
  for(let y=0;y<dRows;y++)for(let x=0;x<dCols;){const v=dirty[y*dCols+x];let e=x+1;while(e<dCols&&dirty[y*dCols+e]===v)e++;
    const r=[x*DC,y*DC,Math.min(W,e*DC)-x*DC,Math.min(H,y*DC+DC)-y*DC],L=v?runsOn:runsOff,up=L.find(q=>q[0]===r[0]&&q[2]===r[2]&&q[1]+q[3]===r[1]); // the same run right above: one taller piece
    if(up)up[3]+=r[3];else L.push(r);x=e}}
// Lay those runs of a small canvas on the screen, enlarged.
function layRuns(c,L){const bx=Math.round((Math.floor(camX)-camX)*S),by=Math.round((Math.floor(camY)-camY)*S);cx.save();cx.setTransform(1,0,0,1,0,0);cx.imageSmoothingEnabled=false;
  for(const r of L)cx.drawImage(c,r[0],r[1],r[2],r[3],bx+r[0]*S,by+r[1]*S,r[2]*S,r[3]*S);cx.restore()}
// fk: how much of a 60th of a second this frame is (1 at 60 fps or slower, 0.42 at 144). Anything that happens "per frame" while
// drawing (a puff of smoke, a tree fading) is scaled by it, so a fast screen doesn't get more smoke or quicker fades.
let fk=1;
// Walking exactly diagonally (owner, Dec 16: "jittering, northeast to northwest", up and down smooth): x and y were rounded to
// screen pixels each on their own, so they stepped on different frames and the world wobbled a pixel side to side. On a true
// diagonal x+y (or x-y) never changes, so y is worked out from x: both step on the same frame. Never more than a screen pixel off.
const DG={x:0,y:0,k:0};
function diagSnap(x,y,xr,sn){const dx=x-DG.x,dy=y-DG.y,a=Math.abs(dx),b=Math.abs(dy);DG.x=x;DG.y=y;
  if(a>1e-4||b>1e-4)DG.k=a<60&&Math.abs(a-b)<=0.01*Math.max(a,b)?(dx*dy>0?1:-1):0; // standing still keeps the last answer: no nudge as you stop
  return DG.k>0?xr+sn(y-x):DG.k<0?sn(x+y)-xr:sn(y)}
function render(){try{renderFrame()}finally{worldOut();lx=cx}} // finally: an error halfway never leaves the zoom and camera at the small size
function renderFrame(){
  perfPart(0);
  zoomTick();
  // Smooth camera (v0.45, optimization lane): the camera and every moving sprite snap to a SCREEN pixel (1/S of a game pixel),
  // not a whole game pixel. Art stays crisp (each game pixel is still an S x S block) but the world glides instead of
  // stepping one game pixel at a time, which made diagonal walking jitter (x and y stepped on different frames).
  const S0=S,sn=v=>Math.round(v*S0)/S0,pxr=sn(player.x),pyr=diagSnap(player.x,player.y,pxr,sn);
  const snx=e=>e===player?pxr:sn(e.x),sny=e=>e===player?pyr:sn(e.y); // you sit on the camera's own rounding, never a pixel off it
  // Character always centred (v0.76, UI chat, owner Nov 24, upright and sideways): the camera keeps you in the middle of the
  // screen everywhere, map edges included, instead of stopping at the edges and letting you drift off centre. The ground
  // and woods carry on past every edge (drawn below), so there's never a black box. CAM_LIFT: your middle, not your feet,
  // sits at the screen's middle (sprites are 18 tall).
  const CAM_LIFT=9;
  camX=sn(pxr-cv.width/S/2);camY=sn(pyr-CAM_LIFT-cv.height/S/2); // the real middle, not VW/2 (rounded up): no nudge when the zoom passes a step
  // Safety net from v0.55 (never under the bars): the middle is clear of the top frames and the spell grid on any normal
  // phone, but ui() still measures what sits over you and nudges the view if a very short screen ever puts you under one.
  if(camSafe.ready){const now=performance.now(),k=Math.min(1,(now-(camSafe.t||now))/90);camSafe.t=now;
    camSafe.top+=(camSafe.wantTop-camSafe.top)*k;camSafe.bot+=(camSafe.wantBot-camSafe.bot)*k;
    const g=S/dpr,mid=cv.height/dpr/2,un=v=>mid+(v-mid)/zoomK; // CSS pixels per game pixel; un: before the zoom's stretch
    camY=Math.max(camY,pyr+SAFE_FEET-un(camSafe.bot)/g); // feet stay above the spell grid and chat box
    camY=Math.min(camY,pyr-SAFE_HEAD-un(camSafe.top)/g); // head stays below the top bars (wins if a tiny screen can't fit both)
    camY=sn(camY);}
  if(shakeT>0){const k=shakeA*Math.min(1,shakeT/0.25);camX+=Math.round((Math.random()*2-1)*k);camY+=Math.round((Math.random()*2-1)*k)} // the Toll (v0.79)
  worldIn(wx);lx.fillStyle='#050507';lx.fillRect(0,0,VW,VH);
  lx.save();lx.translate(-camX,-camY);
  drawGround(world,camX,camY);
  if(WATER2)w2Draw(curArea(),camX,camY,camX+VW,camY+VH); // WATER1: the current and the lapping edges (js/water2.js)
  if(curArea())joinGround(curArea()); // ED1: past a joined border, the neighbour's own ground (js/join.js)
  if(curArea()&&curArea().lap)d1LapDraw(curArea()); // the Prior's pool laps at its edge (D1PASS)
  if(curArea())floodDraw(curArea()); // water rising or draining, drawn in smoothly between floor paints
  if(curArea()){drawAreaCritters(curArea(),0);joinCritters(curArea(),0)} // frogs, ripples, crows on the ground (v0.49)
  if(WIND2&&curArea())windDraw(curArea(),0); // gusts, leaning grass, leaves on the ground (js/wind.js)
  if(curArea()){drawAreaFog(curArea());joinFog(curArea())}
  if(zoneId==='over'){drawCamp();drawCritters();}
  if(zoneId==='dun'&&run.portal){const p=run.portal;lx.fillStyle='#7dffa6';for(let a=0;a<24;a++){if((a+Math.floor(time*8))%3===0)continue;const an=a/24*Math.PI*2;lx.fillRect(Math.round(p.x+Math.cos(an)*7),Math.round(p.y+Math.sin(an)*4),1,1)}lx.fillRect(Math.round(p.x)-1,Math.round(p.y)-1,2,2)}
  // Barred gates (v0.62, the chapel's east gate): two plank leaves in the wall with an iron-bound bar across, or swung open.
  {const BA=curArea();if(BA&&BA.bars)BA.bars.forEach(b=>{const x=b.tx*T,y=b.ty*T,f=(X,Y,w,h,c)=>{lx.fillStyle=c;lx.fillRect(X,Y,w,h)};
    f(x-1,y-6,3,22,'#0b0a0f');f(x+14,y-6,3,22,'#0b0a0f');f(x,y-5,1,20,'#84848e');f(x+15,y-5,1,20,'#5a5a64');
    if(!b.open){f(x+1,y-3,14,18,'#0b0a0f');f(x+2,y-2,12,16,'#4a3222');[4,7,10].forEach(i=>f(x+2+i,y-2,1,16,'#2a1a12'));f(x+1,y+4,14,3,'#0b0a0f');f(x+1,y+5,14,1,'#7a5a42');f(x+3,y+4,2,3,'#2b2738');f(x+11,y+4,2,3,'#2b2738')}
    else{f(x+1,y-3,3,18,'#0b0a0f');f(x+2,y-2,1,16,'#4a3222');f(x+12,y-3,3,18,'#0b0a0f');f(x+13,y-2,1,16,'#4a3222');f(x-4,y+13,8,2,'#0b0a0f');f(x-3,y+13,6,1,'#7a5a42')}})}
  // Ember Brand (v0.62): a ring of embers on the ground under where you stood, filling in as it comes to a head; step out.
  bcFloor(); // the Boar boss's locked lane, faint on the floor (js/boarboss.js)
  hazards.forEach(h=>{const p=h.t/h.dur;for(let a=0;a<56;a++){if((a+Math.floor(time*10))%6===0)continue;const an=a/56*6.283;lx.fillStyle=a%2?'#ff8a3c':'#ffe9a8';lx.fillRect(Math.round(h.x+Math.cos(an)*h.r),Math.round(h.y+Math.sin(an)*h.r*0.6)-1,2,2)}
    lx.globalAlpha=0.18+0.32*p;lx.fillStyle=p>0.8&&Math.floor(time*12)%2?'#ffb060':'#c4471f';lx.beginPath();lx.ellipse(Math.round(h.x),Math.round(h.y),h.r*p,h.r*0.6*p,0,0,7);lx.fill();lx.globalAlpha=1});
    const CHA=curArea();if(CHA&&!HB3_AREAS.has(CHA.id))CHA.chests.forEach(drawChest); // HB3 areas sort them with characters instead (below)
  if(CHA&&D1PROPS_ON)d1Embers(CHA);
  // Dungeon 1 (v0.63): the slab over the stairs until you touch the altar; Grasp of the Deep's hands; the Toll's ring of sound.
  if(CHA)CHA.seals.forEach(sl=>{const x=sl.x0*T,y=sl.y0*T,w=(sl.x1-sl.x0+1)*T,f=(X,Y,ww,h,c)=>{lx.fillStyle=c;lx.fillRect(X,Y,ww,h)};
    // v0.79: a seal held by a named that isn't the Prior (the Bellringer's foundry) is an iron gate: rusty bars, two crossbars
    // with rivets, spiked feet in the floor; it rises slowly into the arch when he's driven off.
    if(sl.named&&sl.by!=='drowned_prior'){const p=sl.open?1-Math.min(1,(time-(sl.openT||0))/1.4):1;if(p<=0)return;
      if(D1PROPS_ON&&d1On(CHA)){const im=d1GateImg('foundry'),t2=sl.y1*T-9,hh=Math.round(im.height*p); // D1PASS: dry sooty iron, slides up into its stone slot like the Prior's
        lx.drawImage(im,0,im.height-hh,im.width,hh,x,t2,im.width,hh);f(x-3,t2-3,w+6,4,'#2a2f39');f(x-3,t2-3,w+6,1,'#626775');f(x-3,t2+1,w+6,1,'#14161d');return}
      const H=22,top=sl.y1*T-6,h=Math.round(H*p);f(x-1,top-2,w+2,3,'#0b0a0f');f(x,top-1,w,1,'#4a4652');
      for(let bx=x+1;bx<x+w-1;bx+=4){f(bx,top,3,h,'#0b0a0f');f(bx+1,top,1,h,'#6a5a4e');if(h>=H-1)f(bx+1,top+h,1,2,'#0b0a0f')}
      [5,14].forEach(cy=>{if(cy<h){f(x,top+cy,w,3,'#0b0a0f');f(x,top+cy+1,w,1,'#7a6458');for(let bx=x+2;bx<x+w-1;bx+=4)f(bx,top+cy+1,1,1,'#a08870')}});return}
    if(sl.open)return;
    // v0.66: a seal a named holds (the Drowned Prior's stairs) is dark flood water over the steps, a slow ripple on it, until he dies.
    if(sl.named&&d1On(CHA)){const hh=(sl.y1-sl.y0+1)*T;lx.globalAlpha=0.8;f(x,y,w,hh,'#1a2e37');lx.globalAlpha=1;for(let i=0;i<7;i++){const rx=x+3+((i*23+Math.floor(time*5))%(w-12)),ry=y+4+((i*11)%(hh-7));f(rx,ry,4+i%3,1,'#42646b')}for(let i=0;i<w;i+=5)if((i*7)%3)f(x+i,y+hh-1,3,1,'#557a7e');return} // D1PASS: deep water, the steps just showing under it
    if(sl.named){const hh=(sl.y1-sl.y0+1)*T;f(x,y,w,hh,AP.flood[1]);f(x,y,w,1,AP.floodDk);for(let i=0;i<6;i++){const rx=x+((i*23+Math.floor(time*6))%(w-4)),ry=y+3+((i*11)%(hh-6));f(rx,ry,4,1,AP.floodHi)}
      f(x+4,y+hh-6,3,1,'#4a4652');f(x+w-9,y+hh-9,3,1,'#4a4652');return} // the top edge of a step just showing under the water
    f(x-1,y-2,w+2,18,AP.out);f(x,y-1,w,16,AP.cst);f(x,y-1,w,2,AP.cstHi);f(x+w-3,y-1,3,16,AP.cstDk);f(x+9,y+3,1,5,AP.cstMor);f(x+10,y+7,1,4,AP.cstMor);f(x+20,y+4,4,1,AP.cstMor);f(x+4,y+12,w-8,1,AP.cstDk)});
  // Locked rooms (v0.71): an iron portcullis over the doorway while you're shut in, dropping fast with a little bounce when it
  // slams, rising slowly when it lifts. Bars you can see through (the hall's light behind), crossbars, spiked feet in the floor.
  if(CHA&&CHA.locks)CHA.locks.forEach(L=>{let p=L.shut?Math.min(1,(time-L.closeT)/0.16):L.openT?1-Math.min(1,(time-L.openT)/1.2):0;if(p<=0)return;
    if(L.shut&&time-L.closeT<0.3&&time-L.closeT>0.16)p=1-0.08*Math.sin((time-L.closeT-0.16)/0.14*Math.PI); // the bounce
    const x=L.x0*T,w=(L.x1-L.x0+1)*T,H=19,top=L.y0*T-4,h=Math.round(H*p),f=(X,Y,ww,hh,c)=>{lx.fillStyle=c;lx.fillRect(X,Y,ww,hh)};
    if(d1On(CHA)){const im=d1GateImg('prior'),t2=L.y0*T-9,hh=Math.round(im.height*p); // the picture slides down out of its slot, feet first
      lx.drawImage(im,0,im.height-hh,im.width,hh,x,t2,im.width,hh);f(x-3,t2-3,w+6,4,'#2a2f39');f(x-3,t2-3,w+6,1,'#626775');f(x-3,t2+1,w+6,1,'#14161d');return}
    f(x-1,top-2,w+2,3,'#0b0a0f');f(x,top-1,w,1,'#4a4652'); // the slot in the arch it drops from
    for(let bx=x+1;bx<x+w-1;bx+=4){f(bx,top,3,h,'#0b0a0f');f(bx+1,top,1,h,'#5c5c66');if(h>=H-1){f(bx+1,top+h,1,2,'#0b0a0f')}} // bars, then spikes into the floor
    [5,12].forEach(cy=>{if(cy<h){f(x,top+cy,w,3,'#0b0a0f');f(x,top+cy+1,w,1,'#6e6a72');for(let bx=x+2;bx<x+w-1;bx+=4)f(bx,top+cy+1,1,1,'#8a8690')}}); // crossbars with rivets
  });
  // Grasp of the Deep (v0.66): rings of ripples spreading on the spot under you while the Prior casts; step off them.
  mobs.forEach(m=>{const c=m.casting;if(!c||!c.spots||m.dead)return;const p=c.t/c.dur;c.spots.forEach(s=>{const sx=Math.round(s.x),sy=Math.round(s.y);
    for(let k=0;k<3;k++){const q=((time*1.4+k/3)%1),r=GRASP.r*(0.25+0.75*q);lx.globalAlpha=(1-q)*(0.5+0.5*p);lx.fillStyle=k%2?'#9fd8c0':'#d8f0e8';
      for(let a=0;a<40;a++){if(a%5===0)continue;const an=a/40*6.283;lx.fillRect(Math.round(sx+Math.cos(an)*r),Math.round(sy+Math.sin(an)*r*0.6),2,1)}}
    lx.globalAlpha=0.15+0.35*p;lx.fillStyle=p>0.75&&Math.floor(time*12)%2?'#d8f0e8':'#33505c';lx.beginPath();lx.ellipse(sx,sy,GRASP.r,GRASP.r*0.6,0,0,7);lx.fill();lx.globalAlpha=1})});
  hands.forEach(h=>{const p=Math.min(1,h.t/0.35),fade=h.on?1:Math.max(0,1-(h.t-0.9)/0.5),x=Math.round(h.x),y=Math.round(h.y),up=Math.round(6*p),f=(X,Y,w,hh,c)=>{lx.fillStyle=c;lx.fillRect(X,Y,w,hh)};
    lx.globalAlpha=fade;f(x-3,y-up,2,up+1,'#b8c8c0');f(x+1,y-up,2,up+1,'#9fb4ac');f(x-4,y-up-2,1,2,'#cfdcd4');f(x-2,y-up-3,1,3,'#cfdcd4');f(x,y-up-3,1,3,'#cfdcd4');f(x+2,y-up-2,1,2,'#cfdcd4');f(x-4,y,9,1,'#33505c');lx.globalAlpha=1});
  // The Toll's shockwave (v0.175): one bright ring rolling along the floor, a fainter echo just behind it, fading as it
  // spreads. Its front line is exactly where it hits (tollWave in js/world.js).
  rings.forEach(r=>{if(r.t<0)return;const cut=tollShade(r).cut,rad=Math.min(TOLL.slowR,r.t*TOLL.spd),p=rad/TOLL.slowR,end=r.t*TOLL.spd>TOLL.slowR?Math.max(0,1-(r.t-TOLL.slowR/TOLL.spd)/0.25):1;
    const ring=(R,a,c,w)=>{if(R<2)return;lx.globalAlpha=a*end;lx.fillStyle=c;const n=Math.max(32,Math.round(R*4));for(let k=0;k<n;k++){const an=k/n*6.283,X=Math.round(r.x+Math.cos(an)*R),Y=Math.round(r.y+Math.sin(an)*R*0.6);if(R<=cut[Math.floor(k/n*TOLL_RAYS)]&&!blocked(X,Y))lx.fillRect(X,Y,w,1)}}; // solid line, floor only (never over walls), and not past cover (tollShade, js/world.js): a gap opens behind a pillar
    ring(rad-7,0.25*(1-p*0.5),'#a89878',2);ring(rad-3,0.5*(1-p*0.5),'#e8dcc0',2);ring(rad,0.95-0.4*p,'#fff2cc',2);lx.globalAlpha=1});
  const instNow=zoneId==='dun'||(CHA&&CHA.instance);
  if(instNow&&run.portal&&CHA){const p=run.portal,x=Math.round(p.x),y=Math.round(p.y);for(let a=0;a<32;a++){if((a+Math.floor(time*6))%4===0)continue;const an=a/32*6.283;lx.fillStyle=a%2?'#ffd27a':'#fff0c8';lx.fillRect(Math.round(x+Math.cos(an)*9),Math.round(y+Math.sin(an)*4),1,1)}} // the way out
  if(instNow&&run.stairs&&CHA)drawOutStairs(run.stairs); // v0.140: the way out rising from the floor
  if(instNow&&run.chest){const c=run.chest,x=Math.round(c.x),y=Math.round(c.y);lx.fillStyle='#0b0a0f';lx.fillRect(x-6,y-8,12,9);lx.fillStyle=c.open?'#3b2a1d':'#6e4a2a';lx.fillRect(x-5,y-7,10,7);lx.fillStyle='#c9a227';lx.fillRect(x-5,y-5,10,1);lx.fillRect(x-1,y-6,2,3);}
  if(player.tx!==null){lx.fillStyle='#c9a227';const x=Math.round(player.tx),y=Math.round(player.ty);lx.fillRect(x-2,y,1,1);lx.fillRect(x+2,y,1,1);lx.fillRect(x,y-1,1,1);lx.fillRect(x,y+1,1,1)}
  if(rangeShow>0){lx.fillStyle='#ff8a80';for(let a=0;a<64;a+=2){const an=a/64*Math.PI*2;lx.fillRect(Math.round(player.x+Math.cos(an)*rangeR),Math.round(player.y+Math.sin(an)*rangeR*0.8),1,1)}}
  const t=player.target;ringCut.length=ringBox.length=0;
  // Target marker (owner, Dec 6 playtest: the old dotted ring read too weakly): a solid yellow ellipse on the floor under
  // your target, sized to its body; a charmed pet you picked, or the player you picked for your heals, gets the same ring
  // in sky blue (an ally, never mistaken for the enemy gold). Drawn before everyone, so the sprite stands on it.
  {const tq=t&&!t.dead&&[pet,pet2].find(q=>q&&q.charm===t); // your charmed pet is the target: the ring goes under the pet
    if(t&&!t.dead){const im=tq?(IMG[tq.img]||IMG.pet):IMG[t.def.img];targetRing(tq||t,im?im.w:16,tq?TARGET_ALLY:TARGET_FOE)}
    const al=net.state==='on'&&player.allyId&&peers.get(player.allyId);if(al&&peerHere(al)&&!al.dead)targetRing(al,15,TARGET_ALLY)}
  // Holy ground: a dotted gold ring on the floor that blinks out in its last 3 seconds.
  // Other players' circles, totems and traps in your area too (owner, Dec 10: a friend couldn't see the Shaman's totem).
  const gAll=grounds.filter(g=>!(g.show>time)),tAll=traps.slice();if(net.state==='on')peers.forEach(p=>{if(p.z!==zoneId)return;(p.grounds||[]).forEach(g=>gAll.push(g));(p.traps||[]).forEach(q=>tAll.push(q))});
  gAll.forEach(g=>{if(g.fire){fireGround(g);return}if(g.t<3&&Math.floor(time*6)%2)return;if(g.holy){holyDraw(g);return}lx.fillStyle=g.col;for(let a=0;a<48;a++){if((a+Math.floor(time*4))%4===0)continue;const an=a/48*Math.PI*2;lx.fillRect(Math.round(g.x+Math.cos(an)*g.r),Math.round(g.y+Math.sin(an)*g.r*0.6),1,1)}});
  // Venom Totem: a little carved post in the middle of its ring. Spike Traps: grey spikes on the ground.
  fxo.forEach(f=>{if(f.k==='ice')iceDraw(f,true);else if(f.k==='stomp')stompDraw(f,true);else if(f.k==='self')selfDraw(f,true,false);else if(f.k==='king8')k8DeathDraw(f,true);else if(f.k==='flip'&&f.lie==='floor')flipDraw(f,'floor')}); // Frost Nova's far spikes and the dust behind a stamping Warrior, under everyone (js/anim.js)
  gAll.forEach(g=>{if(!g.totem)return;const x=Math.round(g.x),y=Math.round(g.y);lx.fillStyle='#0b0a0f';lx.fillRect(x-2,y-9,4,10);lx.fillStyle='#6e4a2a';lx.fillRect(x-1,y-8,2,8);lx.fillStyle=Math.floor(time*3)%2?'#7a9a3a':'#9be37a';lx.fillRect(x-1,y-9,2,2)});
  tAll.forEach(tr=>{const x=Math.round(tr.x),y=Math.round(tr.y);lx.fillStyle='#8d8692';for(let i=-3;i<=3;i+=2)lx.fillRect(x+i,y-1-((i+3)%4?0:1),1,2);lx.fillStyle='#4a3b33';lx.fillRect(x-4,y+1,9,1)});
  // Trees in view join the depth sort (v0.30): whoever stands north of a trunk is drawn first, so the crown covers them.
  // Everyone and every tree in view, in one reused list (no new arrays each frame), then sorted north to south.
  // Same order as before (mobs, NPCs, pets, decoy, you, trees) going in, and the sort keeps ties in that order.
  const A0=curArea(),ents=entsBuf;ents.length=0;
  for(let i=0;i<mobs.length;i++)ents.push(mobs[i]);
  const past=pastShow();for(let i=0;i<past.length;i++)ents.push(past[i]); // ED1: monsters past a joined border (js/past.js), until pastHide below
  if(zoneId==='over')for(let i=0;i<npcs.length;i++)ents.push(npcs[i]);
  if(A0&&A0.folk)for(let i=0;i<A0.folk.length;i++)ents.push(A0.folk[i]); // Town 1's townsfolk
  if(A0&&A0.folkPast)for(const n of A0.folkPast)if(n.folk!=='wizard'||!(tutOn()||zoneId==='cross'&&A0.folk&&A0.folk.some(q=>q.folk==='wizard')))ents.push(n); // ED1: someone standing past a joined border (looks only)
  if(A0&&A0.chestPast)for(const c of A0.chestPast)ents.push(c);
  if(A0&&A0.joins)critPast(A0,ents);
  if(pet)ents.push(pet);if(pet2)ents.push(pet2);if(decoy)ents.push(decoy);ents.push(player);if(net.state==='on')peers.forEach(p=>{if(p.dec&&p.z===zoneId)ents.push(p.dec)}); /* before its owner, so it comes out from behind them */peersHere().forEach(p=>{ents.push(p);(p.pets||[]).forEach(q=>ents.push(q))});if(net.state==='on')peers.forEach(p=>{if(p.dead&&p.z===zoneId)ents.push(p)}); // fallen players lie where they fell (card A) // other players and their pets (multiplayer, js/net.js)
  if(A0){const tv=treesInView(A0);for(let i=0;i<tv.length;i++)ents.push(tv[i]);
    if(HB3_AREAS.has(A0.id))A0.chests.forEach(ch=>ents.push(ch._e||(ch._e={kind:'chest!',ch:ch,get x(){return ch.x},get y(){return ch.y}})));
    if(A0.crit&&HB3_AREAS.has(A0.id))A0.crit.forEach(c=>{if(c.st!=='gone'&&(CRIT_SORT[c.kind]||c.rock)){c.crSort=1;ents.push(c)}})}
  p8Blades(ents); // a sword landing on an enemy in front of its owner
  for(let i=0;i<gAll.length;i++)if(gAll[i].fire)fireEnts(gAll[i],ents); // Flame Wall: each tongue stands in the depth order (js/anim.js)
  for(let i=0;i<fxo.length;i++){const f=fxo[i];if(f.k==='flip'&&f.lie==='up'&&f.z===zoneId)ents.push(f._up||(f._up={flipUp:f,get x(){return f.x},get y(){return f.y}}))} // MALREC12: the Bellringer's bell stands in the depth order
  ents.sort(byY);
  flmMarkers(A0); // FL1: the flames on screen join the sort (flmDraw below)
  // A tree you (or your target) are behind fades so you never lose sight of the fight.
  const drawEnt=e=>{
    if(e.flipUp){const f=e.flipUp,P=f.D.f[f.D.f.length-1],im=P.im,x0=Math.round(f.x)-P.ax,y0=Math.round(f.y)-im.h+(P.by||0),bx={y:f.y,b:[x0,y0,x0+im.w,y0+im.h]};
      // The fallen bell fades to see-through while you (or your target) are behind it, like a tree (owner, Dec 19 23:05: "so you don't get lost").
      const goal=(!(player.dead>0)&&behindTree(player,bx))||behindTree(player.target,bx)?0.4:1;f.ua=f.ua==null?1:f.ua+(goal-f.ua)*(1-Math.pow(0.8,fk));
      flipDraw(f,'up');return}
    if(e.p8bl){const o=e.src;if(o.net&&(net.quiet||o.quiet))lx.globalAlpha=0.5;drawPose({im:e.p8bl.blade,ax:e.p8bl.ax},o.x,o.y+1,1);lx.globalAlpha=1;return}
    if(e===player){
      player.castTip=null;if(player.dead>0){deathDraw(player,playerImg());return}player.deadT=null; // dead: the shared fall, then lying where you fell (js/anim.js deathDraw)
      const moving=player.tx!==null||joy.active||(settings.move==='hold'&&joy.id!==null)||keyMove();
      // The Monk's Feign Death (v0.245, js/anim.js monkLie): the fall, then flat on his back until he gets up (the crouch, or
      // Perfect Split's palm). Classes without the lying frames keep the old crouch.
      const pim=playerImg(),P0=pim&&pim.poses;
      if(player.fd>0)player.fdWas=1;else if(player.fdWas){player.fdWas=0;if(!(player.dead>0))monkRise(player,P0,player.fdRise)}
      const pp=player.sit?null:player.fd>0?(P0&&P0.fdl?p8Pose(null,false)||playerPose(pim)||monkLie(player,P0):player.shroud&&p8Own(CLS,'shroud')&&p8Pose(null,false)||null):!riding()&&p8Pose(null,moving)||playerPose(pim),wf=walkFrame(pim,player.walk,moving&&!player.sit);
      const dir0=player.dir;if(pp&&!pp.p8&&!player.cast&&player.pose&&player.pose.face)player.dir=player.pose.face; // an attack faces what it hits while you run the other way (put back below)
      const lie=pp&&!pp.p8&&player.fd>0&&P0&&P0.fdl&&monkLieAt(player,CLS);if(lie)player.dir=lie[0]; // lying in Feign Death: the side he fell to (put back below)
      const lo=lie?{dx:0,dy:lie[1]}:pp&&leapOff(player)||{dx:0,dy:0}; // a Monk's leap: drawn back toward where he jumped from for its first frames
      // Shadow under the feet: the feet column measured from the standing picture, mirrored when facing left.
      const sd=pp?player.dir:player.dir*WALK_FLIP; // standing/walking pictures are drawn mirrored (WALK_FLIP), poses aren't
      const i8=!pp&&!player.sit&&!(player.fd>0)&&!riding()&&p8Img(p8Face(player,moving)); // P8: the Warrior faces the way he walks
      const fo=pp&&pp.p8?-(pp.st||0):i8?(sd<0?-i8.fo:i8.fo):pim&&pim.fo||0;if(riding()&&!player.sit)shadow(player.x,player.y,rideShadow(rideView(moving))); /* narrower from the front or back */else shadow(Math.round(player.x)+lo.dx+(sd<0?-fo:fo),player.y+lo.dy,5);
      buffBack(player,buffMask());
      if(hidden())lx.globalAlpha=hideFade(player); // hidden Rogue draws see-through
      if(riding()&&!player.sit&&!(player.fd>0)){drawMounted(pim,moving);lx.globalAlpha=1}
      else if(pp)drawPose(moving&&pp.legs?{im:pp.legs[wf.leg||0],ax:pp.ax}:pp,player.x+lo.dx,player.y+1+lo.dy-(lo.up||0),player.dir); // attack or cast pose (js/anim.js); legs keep walking
      else{if(i8){const w8=walkFrame(i8,player.walk,moving);drawSprite(w8.im,player.x,player.y+1,1,w8.bob,false)}
        else drawSprite(wf.im,player.x,player.y+1,player.dir*WALK_FLIP,wf.bob,player.sit||player.fd>0)}
      lx.globalAlpha=1;
      // Channel glow (character lane, owner Nov 27): a spell with a cast time charges at the staff tip (or the hand, or in
      // front of the body for classes with no cast pose); js/anim.js castGlowDraw draws it and the light pool grows with it.
      const fl0=player.flash,flE=fl0?time-fl0.t0:9;if(flE>=FLASH_T||player.cast)player.flash=null;
      const cdg=player.cast?null:castHoldGlow(player); // the cast hold: the glow follows the raise, hold and release (js/anim.js)
      const ga=player.cast&&!player.cast.a.melee?player.cast.a:cdg!=null?player.pose.cd.a:player.flash?player.flash.a:null;
      if(ga&&!player.sit){let tx,ty;const dim=cdg!=null&&player.pose.cd.dim; // dim: a small soft light (js/anim.js spellLight)
        if(pp&&pp.tip){const im=moving&&pp.legs?pp.legs[wf.leg||0]:pp.im,dx=Math.round(player.x)-(player.dir<0?im.w-1-pp.ax:pp.ax),dy=Math.round(player.y+1)-im.h+(pp.by||0)+(im.by||0);
          tx=player.dir<0?dx+im.w-1-pp.tip[0]:dx+pp.tip[0];ty=dy+pp.tip[1]}
        else{tx=Math.round(player.x)+player.dir*6;ty=Math.round(player.y)-10}
        player.castTip={x:tx,y:ty,p:player.cast?Math.min(1,player.cast.time/ga.cast):cdg!=null?cdg:1-flE/FLASH_T,col:ga.col,tier:dim?player.pose.cd.tier:glowLv(ga),pu:player.cast&&!castAimed(ga)&&!castSu(ga)?castPulse(player.cast.time):1,faint:pp&&pp.faint,soft:!!(pim&&pim.soft||dim)}}
      // Weapon aura on a basic attack (js/anim.js auraDraw): at the weapon's tip in the pose, or the fist / in front of the body.
      // Where the weapon's tip is in this pose frame: impacts that land at the tip (rapier, mace) read it (js/anim.js impDraw).
      player.poseTip=null;const ph=pp&&(pp.head||pp.tip);if(ph&&!player.sit){const im=moving&&pp.legs?pp.legs[wf.leg||0]:pp.im,dx=Math.round(player.x)-(player.dir<0?im.w-1-pp.ax:pp.ax),dy=Math.round(player.y+1)-im.h+(pp.by||0)+(im.by||0);
        player.poseTip={x:player.dir<0?dx+im.w-1-ph[0]:dx+ph[0],y:dy+ph[1]}}
      // Spell bolts (Art, owner Nov 29; js/anim.js spellBolt) leave from here this frame: in a cast pose, the weapon's top as
      // drawn (the staff or scepter head, facing and the pose's tilt included; the hand with no weapon); otherwise the hand.
      if(pp&&pp.tip){const im=moving&&pp.legs?pp.legs[wf.leg||0]:pp.im,dx=Math.round(player.x)-(player.dir<0?im.w-1-pp.ax:pp.ax),dy=Math.round(player.y+1)-im.h+(pp.by||0)+(im.by||0);
        player.boltTip={x:player.dir<0?dx+im.w-1-pp.tip[0]:dx+pp.tip[0],y:dy+pp.tip[1]}}
      else player.boltTip=handTip(player,CLS,weaponShown());
      player.atkTip=null;const au=player.aura,auE=au?time-au.t0:9;if(auE>=auraT(au))player.aura=null;
      if(au&&pp&&auE>=(au.w||0)&&auE<auraT(au)&&!player.sit&&!player.cast){let tx,ty;
        if(player.poseTip){tx=player.poseTip.x;ty=player.poseTip.y}else if(pp&&pp.tip){const im=moving&&pp.legs?pp.legs[wf.leg||0]:pp.im,dx=Math.round(player.x)-(player.dir<0?im.w-1-pp.ax:pp.ax),dy=Math.round(player.y+1)-im.h+(pp.by||0)+(im.by||0);
          tx=player.dir<0?dx+im.w-1-pp.tip[0]:dx+pp.tip[0];ty=dy+pp.tip[1]}
        else{tx=Math.round(player.x)+player.dir*7;ty=Math.round(player.y)-8}
        const cw=CLASS_WEAPON[CLS];player.atkTip={x:tx,y:ty,p:(auE-(au.w||0))/(auraT(au)-(au.w||0)),col:cw&&cw[1]||'#ffd27a',tier:au.tier,w:au.w||0}}
      buffLook(player,buffMask());
      if(player.cast&&player.cast.a.melee&&!(pp&&pp.dull)){lx.fillStyle=player.cast.a.col;const k=Math.floor(time*10)%4;lx.fillRect(Math.round(player.x)+5,Math.round(player.y)-15-k,1,1);lx.fillRect(Math.round(player.x)-5,Math.round(player.y)-13+k,1,1)}
      player.dir=dir0;
      return;
    }
    // Your partner: their class's look and weapon, walking or sitting, a glow while they cast (multiplayer step 1, js/net.js).
    if(e.net&&e.dead){deathDraw(e,peerImg(e));return} // another player down: the same fall, lying until they respawn
    if(e.net){const im=peerImg(e),wf=walkFrame(im,e.walk,e.moving&&!e.sit),fo=im&&im.fo||0;
      // On their horse (M1): the same riding pictures as yours, their class and gear; their own front/back view.
      if(e.mt&&!e.sit&&!e.fd){shadow(e.x,e.y,rideShadow(rideView(e.moving,e)));if(net.quiet||e.quiet)lx.globalAlpha=0.5;drawMounted(im,e.moving,e,e.cls);lx.globalAlpha=1;e.castTip=e.atkTip=null;e.boltTip={x:Math.round(e.x)+e.dir*6,y:Math.round(e.y)-16};return}
      const i8=!e.sit&&!e.fd&&p8Img(p8Face(e,e.moving),e); // P8: a teammate's Warrior turns the same way yours does
      shadow(Math.round(e.x)+(i8?i8.fo:e.dir<0?-fo:fo)-e.dir*(e.p8st||0),e.y,5);if(e.hid&&!e.fd)lx.globalAlpha=hideFade(e);else if(net.quiet||e.quiet)lx.globalAlpha=0.5; /* a hidden Rogue is see-through to teammates too */
      const P0=im&&im.poses;if(e.fd)e.fdWas=1;else if(e.fdWas){e.fdWas=0;if(!e.dead)monkRise(e,P0,e.fdRise)} // a Monk's Feign Death: lying, then up (js/anim.js)
      const pp=e.sit?null:e.fd&&P0&&P0.fdl?p8Pose(e,false)||peerPose(e,im)||monkLie(e,P0):p8Pose(e,e.moving)||peerPose(e,im),mv=e.moving&&!e.sit;e.p8st=pp&&pp.st||0; // their attack or cast pose (v0.172), legs keep walking
      const dir0=e.dir,at=pp&&!pp.p8&&!e.cast&&e.pose&&e.pose.at;if(at&&at[0]!==e.x)e.dir=at[0]>e.x?1:-1; // same for a teammate: their attack faces what it hits
      const lie=pp&&!pp.p8&&e.fd&&P0&&P0.fdl&&monkLieAt(e,e.cls);if(lie)e.dir=lie[0]; // a teammate's Feign Death lies the same way
      buffBack(e,e.bu);
      if(pp)drawPose(mv&&pp.legs?{im:pp.legs[wf.leg||0],ax:pp.ax}:pp,e.x,e.y+1+(lie?lie[1]:0),e.dir);else if(i8){const w8=walkFrame(i8,e.walk,mv);drawSprite(w8.im,e.x,e.y+1,1,0,false)}else drawSprite(wf.im,e.x,e.y+1,e.dir*WALK_FLIP,wf.bob,e.sit);lx.globalAlpha=1;
      // The staff tip (or hand) of the pose, for their channel glow and weapon aura, worked out the same way as yours.
      const tipAt=(dx0,dy0)=>{if(pp&&pp.tip){const pim=mv&&pp.legs?pp.legs[wf.leg||0]:pp.im,dx=Math.round(e.x)-(e.dir<0?pim.w-1-pp.ax:pp.ax),dy=Math.round(e.y+1)-pim.h+(pp.by||0)+(pim.by||0);
        return{x:e.dir<0?dx+pim.w-1-pp.tip[0]:dx+pp.tip[0],y:dy+pp.tip[1]}}return{x:Math.round(e.x)+e.dir*dx0,y:Math.round(e.y)-dy0}};
      const flE=e.flash?time-e.flash.t0:9;if(flE>=FLASH_T||e.cast)e.flash=null;
      e.boltTip=tipAt(6,10); // their spell bolts leave from here (js/anim.js spellBolt)
      const cdg=e.cast?null:castHoldGlow(e),cd=cdg!=null?e.pose.cd:null; // their cast hold's glow (js/anim.js)
      e.castTip=null;if((e.cast||e.flash||cd)&&!e.sit&&!(pp&&pp.dull)){const q=tipAt(6,10);e.castTip={x:q.x,y:q.y,p:e.cast?Math.max(0,Math.min(1,e.cast.p||0)):cd?cdg:1-flE/FLASH_T,col:(cd||e.cast||e.flash).col||'#cfc8b2',tier:cd?cd.tier:1,pu:e.cast&&!e.cast.ai&&!e.cast.su&&e.castT0!=null?castPulse(time-e.castT0):1,faint:pp&&pp.faint,soft:!!(im&&im.soft||cd&&cd.dim)}}
      const auE=e.aura?time-e.aura.t0:9;if(auE>=AURA.t||e.cast)e.aura=null;
      e.atkTip=null;if(e.aura&&!e.sit){const q=tipAt(7,8);e.atkTip={x:q.x,y:q.y,p:auE/AURA.t,col:e.aura.col}}
      buffLook(e,e.bu);e.dir=dir0;return}
    if(e.pdec){const im=peerImg(e.p);if(im&&!ghostDraw(e,e.p,im)){lx.globalAlpha=0.45;drawSprite(im,e.x,e.y+1,e.dir*WALK_FLIP,0,false);lx.globalAlpha=1}return} // another player's Phantasm copy
    if(e===decoy){if(ghostDraw(e,null,playerImg()))return;lx.globalAlpha=0.45;drawSprite(playerImg(),e.x,e.y+1,e.dir*WALK_FLIP,0,false);lx.globalAlpha=1;return}
    if(e===pet||e===pet2||e.rpet){const im=IMG[e.img||'pet']||IMG.pet,lo=petOff(e),ex=e.x+lo.dx,ey=e.y+lo.dy; // rpet: another player's pet; lo: its attack lunge
      if(e.img==='blade'){shadow(e.x,e.y,2);drawSprite(im,ex,ey-4+Math.round(Math.sin(time*3)),e.dir,0,false);return} // the sword floats
      shadow(e.x,e.y,Math.max(4,Math.round(im.w/2.4)));
      const bo=e.rpet?peers.get(e.pid):player,fire=bo&&(e.rpet?bo.bu&64:player.buffs.burnout>0)&&p8Own(e.rpet?bo.cls:CLS,'burnout');if(fire)petFire(bo,{x:ex,y:ey},im.w,true); // Burnout: fire round its feet, the far side behind it
      if(im.steps){const mv=e._lw!==e.walk;e._lw=e.walk;drawSprite(walkFrame(im,e.walk,mv).im,ex,ey+1,e.dir,0,false)} // new pets step their legs, standing still when idle
      else drawSprite(im,ex,ey+1,e.dir,Math.floor(e.walk*6)%2,false);
      if(fire)petFire(bo,{x:ex,y:ey},im.w,false);
      if(e.charm&&Math.floor(time*3)%2===0){lx.fillStyle='#ff9de2';const hy=Math.round(e.y-im.h-3);lx.fillRect(Math.round(e.x)-1,hy,1,1);lx.fillRect(Math.round(e.x)+1,hy,1,1);lx.fillRect(Math.round(e.x),hy+1,1,1)} // little heart over a charmed mob
      return}
    if(e.folk){shadow(e.x,e.y,5);drawFolk(e);return}
    if(e.kind){shadow(e.x,e.y,5);const mv=e.target||Math.hypot(e.x-e.hx,e.y-e.hy)>2;drawSprite(IMG[e.kind],e.x,e.y+1,e.dir,mv?(Math.floor(e.walk*6)%2):0,false);return}
    const m=e;if(m.dead||m.rising>0)return; // rising: still coming up out of the water or the dark (its animation draws it)
    if(m.ent&&malrecEntDraw(m))return; // Brother Malrec kneeling in prayer or rising (js/malrec_entrance.js)
    if((RISE2||DROWN2)&&rise2Draw(m))return; // real frames for the rise (js/rise2.js, ?rise2=1)
    if((m.lying||m.getUp>0)&&(m.def.flit?cbHang(m):lieDraw(m)))return; // face down in the cistern, or getting up out of the water (js/world.js lieUp)
    const img=IMG[m.def.img];
    // Ash wisps (v0.62) hover: a small shadow, a slow bob, the flame flickering between two frames, a thread of smoke.
    if(m.def.swoop){k8BatDraw(m);return} // the Skeleton King's bats fly, flapping, over their shadows (js/king8.js)
    if(m.def.float){const bob=Math.round(Math.sin(time*3+m.hx)*1.5),fpf=poseFrame(m);shadow(m.x,m.y,3);if(fpf){const lg=poseLunge(m);drawPose(fpf,m.x+lg.dx,m.y-5+bob+lg.dy,m.dir,img.w)}else drawSprite(Math.floor(time*8+m.hx)%2?(IMG[m.def.img+'2']||IMG.wisp2):img,m.x,m.y-5+bob,m.dir,0,false);
      if(Math.random()<0.2*fk)parts.push({x:m.x+(Math.random()-0.5)*2,y:m.y-6+bob,vx:(Math.random()-0.5)*4,vy:-9,t:0,life:0.9,col:'#6a6670'});return}
    const mmv=mobMoveTrack(m)&&!(m.root>0); // legs move when it really moves (was: by state, so a mob still in reach slid with frozen legs)
    // v0.102 (js/anim.js): the swing lunge moves the sprite only, never the mob itself.
    const an=mobAnim(m),fim=img.steps?(mmv?(!an.dx&&!an.dy&&idleWalkFrame(m,img))||walkFrame(img,m.walk,mmv).im:(!an.dx&&!an.dy&&!(m.stun>0)&&mobIdleFrame(m))||img):(!mmv&&!an.dx&&!an.dy&&!(m.stun>0)&&mobIdleFrame(m))||img,fb=img.steps?0:(mmv?(Math.floor(m.walk*6)%2):0);
    const BB=bcFrame(m,mmv),B8=BB||b8Frame(m,mmv); // BB: the Boar boss (js/boarboss.js) // the Drowned Prior in 8 directions, every pose a picture (js/boss8.js, PB8); the paths below are skipped for him
    const hp=B8?null:howlFrame(m); // Greyfang's howl pose while he howls, running legs and all (js/anim.js)
    const pf=hp||B8?null:malrecFrame(m,mmv)||poseFrame(m); // malrecFrame: Brother Malrec, every pose (js/malrec_fight.js); an attack frame: the skeleton's swing, the wolf's bite (js/anim.js)
    // 8 directions (DIR_IMG): a bite (or Old Scar's rend) toward the target, or the walk / stand view; stuns, sleep, casts
    // and howls keep the side pictures below.
    const DV=B8?null:DIR_IMG[m.def.img],dsd=DV&&(hp||!DV.keep&&(m.casting||m.stun>0||m.mez>0)),db=DV&&!dsd?dirRend(m,DV)||dirBite(m,DV,pf)||dirCast(m,DV,pf)||(!pf&&!mmv&&riteCast(m,DV)):null; // dirBite: null for a cast or rend frame
    let dwf=null;if(DV&&!dsd&&!db&&!pf){const d=mobDirView(m),p=dirPick(DV,d),di=!an.dx&&!an.dy&&!(m.stun>0)&&!(DV.keep&&(m.casting||m.mez>0))?dirIdle(m,d,p,mmv):null; // di: its idle loop side-on (ID1)
      dwf={im:di||(mmv?dirWalk(DV,p.v,m):p.v.stand),sw:p.v.stand.w,flip:p.flip,d:d}}
    const NV=DV||B8?null:NS_IMG[m.def.img],nv=NV?mobNsView(m,!!(hp||pf||m.casting||m.stun>0||m.mez>0||an.dx||an.dy||(m.wuEnd&&m.wuEnd>time))):'';
    const nim=nv?(mmv?NV[nv].walk[Math.floor(m.walk*6)%4]:NV[nv].stand):null;m._nsh=nim?nim.h:dwf?dwf.im.h:db?db.f.im.h:0; // _nsh: the name over its head sits on the taller front/back picture
    if(!B8)shadow(m.x,m.y,nim?Math.max(3,Math.round(nim.w/2.6)):(dwf||db)&&DV.sh?DV.sh:dwf||db?Math.max(3,Math.round((dwf?dwf.sw:db.sw)/2.6)):m.def.shadow||Math.max(4,Math.round(img.w/2.4))); // shadow field: sized to the body when a staff widens the picture (Malrec); narrower from the front or back, like the horse
    if(m.def.rare){ // RS1 (owner, Dec 14): a rare stands in its own soft light (see the lights list below), with no glowing ellipse over its shadow
      if(Math.random()<0.12*fk)parts.push({x:m.x+(Math.random()-0.5)*img.w,y:m.y-Math.random()*img.h,vx:0,vy:-8,t:0,life:0.7,col:'#e6dcff'})} // the faint glow that says "rare" (visual only, no game rolls)
    if(m.mf)malFloor(m); // Brother Malrec: the shadows of his fires (js/malrec_fight.js)
    if(m.def.flit)cbDraw(m);else if(BB)bcPaint(m,BB);else if(B8)b8Paint(m,B8);else if(dwf){const aw=DV.wh&&ashWhirlAt(m,DV,dwf,mmv);if(aw)ashPaint(aw[0],m,DV.pal);drawDirFrame(dwf.im,dwf.sw,0,0,m.x,m.y+1,dwf.flip);if(aw)ashPaint(aw[1],m,DV.pal);}else if(db){const lg=poseLunge(m);drawDirFrame(db.f.im,db.sw,db.f.ox,db.f.by,m.x+lg.dx,m.y+1+lg.dy,db.flip);}else if(nim)drawSprite(nim,m.x,m.y+1,1,0,false);else if(hp)drawSprite(walkFrame(hp,m.walk,mmv).im,m.x+an.dx,m.y+1+an.dy,m.dir,0,false);else if(pf){const lg=poseLunge(m);drawPose(pf,m.x+lg.dx,m.y+1+lg.dy,m.dir,img.w)}else drawSprite(fim,m.x+an.dx,m.y+1+an.dy,m.dir,fb,false);
    if(m.root>0){lx.fillStyle='#5e3e24';for(let i=-5;i<=5;i+=2)lx.fillRect(Math.round(m.x)+i,Math.round(m.y)-((i+Math.floor(time*3))%3===0?2:1),1,2);lx.fillStyle='#3f6b3a';lx.fillRect(Math.round(m.x)-4,Math.round(m.y)-3,1,1);lx.fillRect(Math.round(m.x)+4,Math.round(m.y)-2,1,1)}
    if(m.snare>0&&Math.floor(time*3)%2===0){
      lx.fillStyle='#5f9ea0';lx.fillRect(Math.round(m.x)-3,Math.round(m.y),1,1);lx.fillRect(Math.round(m.x)+3,Math.round(m.y),1,1);lx.fillRect(Math.round(m.x),Math.round(m.y)+1,1,1)}
    if(m.mark>0&&Math.floor(time*2)%2===0){lx.fillStyle='#ffb37a';const my=Math.round(m.y-img.h-4);lx.fillRect(Math.round(m.x),my,1,2);lx.fillRect(Math.round(m.x)-1,my+1,3,1)} // Hunter's Mark
    if(m.chill>0&&Math.floor(time*3+m.x)%2===0){lx.fillStyle='#bfe6ff';for(let i=0;i<m.chill;i++)lx.fillRect(Math.round(m.x)-4+i*3,Math.round(m.y)-1,1,1)}
    if(m.chantT>0&&Math.floor(time*5+m.x)%3===0){lx.fillStyle='#e0c3ff';const cy=Math.round(m.y-img.h-2);lx.fillRect(Math.round(m.x)-4,cy+Math.floor(time*4)%3,1,1);lx.fillRect(Math.round(m.x)+4,cy+(Math.floor(time*4)+1)%3,1,1)} // a chanter's song on it (v0.62)
    if(m.type==='acolyte'&&Math.random()<0.22*fk){const hi=Math.random()<0.6;parts.push({x:m.x+(Math.random()-0.5)*(hi?13:22),y:m.y-(hi?25+Math.random()*6:2),vx:(Math.random()-0.5)*5,vy:hi?-11:-15,t:0,life:hi?0.6:0.9,col:Math.random()<0.3?'#ffe0a0':'#ff8a3c'})} // Brother Tallow: sparks off his crown of candles, embers off his hem
    if(m.dots.length&&rng()<0.25*fk)parts.push({x:m.x+rr(-4,4),y:m.y-rr(4,12),vx:0,vy:-10,t:0,life:0.5,col:'#6aa84f'});
    if(net.state==='on'&&Math.random()<0.25*fk&&theirDots(m).length)parts.push({x:m.x+fr(-4,4),y:m.y-fr(4,12),vx:0,vy:-10,t:0,life:0.5,col:'#6aa84f'}); // a teammate's poison: the same specks
  };
  // Each sprite and its little overlays (roots, marks, buff sparkles) are drawn at whole game pixels, then the lot is
  // nudged by the leftover fraction so it moves as smoothly as the camera and the overlays stay stuck to it.
  const drawOne=(e,again)=>{ // again: it was painted small already this frame (a fade moves once)
    if(e.p8bl){const o=e.src,ox=snx(o)-Math.round(o.x),oy=sny(o)-Math.round(o.y);lx.translate(ox,oy);drawEnt(e);lx.translate(-ox,-oy);return} // a blade over an enemy moves with its owner
    if(e.fireT){fireTongue(e);return}
    if(e.prop){if(!e.still){if(!again)stillFade(e);lx.globalAlpha=e.a} // HB3: a prop on the area's sheet
      lx.drawImage(e.tree.c,e.sx,e.sy,e.w,e.h,e.px,e.py,e.w,e.h);if(e.eye)drawOrbEye(e);lx.globalAlpha=1;return}
    if(e.kind==='chest!'){drawChest(e.ch);return}
    if(e.crPast){lx.save();lx.translate(-e.dx,-e.dy);drawCrit(e.crPast);lx.restore();return}
    if(e.crSort){drawCrit(e);return}
    if(e.tree){if(e.obj&&e.obj.up)return; /* a candlestick Malrec has lifted off the floor */if(!again)stillFade(e);
      lx.globalAlpha=e.a;lx.drawImage(e.obj&&e.obj.swing?bellPic(e):e.tree.c,e.px,e.py);lx.globalAlpha=1;if(e.obj&&e.obj.kind==='stable')drawStallHeads(curArea(),e);return} // HS1: stall horses mid-toss, live
    // Nudge there and back instead of save()/restore() per sprite (restore was ~8% of the frame); the alpha is reset after.
    const ox=snx(e)-Math.round(e.x),oy=sny(e)-Math.round(e.y);lx.translate(ox,oy);
    const em=e.emerge?emergeDraw(e):0;if(em===2){drawEnt(e);lx.restore()}else if(em!==1)drawEnt(e); // a rat climbing out of its hole (js/anim.js)
    // Wading (v0.64): in slow water (Dungeon 1's flood, the crossroads creek) the water covers your feet and shins, with a
    // ripple ring that moves, so you can see why you're slow. Floating things (wisps, the sword) skim over.
    if(slowArea&&!e.dead&&!e.lying&&!(e.def&&(e.def.float||e.def.swoop||e.def.flit||typeof BOSS8!=='undefined'&&BOSS8[e.def.img]))&&e.img!=='blade'&&e!==decoy&&!(e===player&&player.dead>0)){const SA=slowArea,tx=Math.floor(e.x/T),ty=Math.floor(e.y/T);
      const dep=tx>=0&&ty>=0&&tx<SA.w&&ty<SA.h&&SA.slow[ty*SA.w+tx]?wadeDepth(e.x,e.y):0;
      // v0.123 (owner): the wading look starts only once you're really in the water and gets deeper as you go in; a splash
      // when you step in, and a ring of ripples spreading from your legs while you're in it.
      if(dep>0&&!e._wd){e._spl=time;if(typeof ambCritter==='function')ambCritter('splash',e.x,e.y)}e._wd=dep; // and you hear it (owner, Dec 14)
      // ED1b (Dec 18, audit: "a flat box"): the water is only as wide as the legs (13 px, inside the hero's outline, was
      // 16 and stuck out past the body and over a pillar's foot), its bottom corners are rounded off, and it's a little
      // see-through so the shins show dimly under it: water round your knees, not a dark box pasted over your feet.
      if(dep>0){const x=Math.round(e.x),y=Math.round(e.y),fl=SA.rows[ty][tx]==='z',w=e===player?13:Math.min(26,Math.max(11,Math.round(((IMG[e.img]||{}).w||14)*0.8))),ph=Math.floor(time*5+x)%4,hh=2+Math.round(3*dep),x0=x-Math.floor(w/2);
        // ED1c (Dec 18, owner: "the ring should start to disappear as it reaches the dry ground"): every column of the water and
        // every ripple pixel asks whether the ground under it is drawn as water (the creek's curved banks, A.wetV), so stepping
        // out the ring and water shrink away at the shoreline instead of being carried onto the bank. Flood water fills its tiles.
        const wa=(px,py)=>{const a=Math.floor(px/T),b=Math.floor(py/T);if(a<0||b<0||a>=SA.w||b>=SA.h)return 0;const sl=SA.slow[b*SA.w+a];
          if(sl&&SA.rows[b][a]!=='~')return 1;if(!SA.wetV)return sl?1:0;return Math.max(0,Math.min(1,SA.wetV(px,py)/0.08))};
        for(let i=0;i<w;i++){const a=wa(x0+i+0.5,y+1);if(a<=0)continue;
          lx.fillStyle=fl?AP.flood[1]:AP.water;lx.globalAlpha=0.82*a;lx.fillRect(x0+i,y+2-hh,1,hh-1);if(i>0&&i<w-1)lx.fillRect(x0+i,y+1,1,1);
          if(i>=(ph%2)&&i<(ph%2)+w-1){lx.fillStyle=fl?AP.floodHi:AP.waterHi;lx.globalAlpha=a;lx.fillRect(x0+i,y+2-hh,1,1)}} // the waterline across the shins, lapping
        lx.fillStyle=AP.glint;for(const gx0 of [x0-2-ph,x0+w+ph]){const a=wa(gx0+1,y-1);if(a>0){lx.globalAlpha=0.5*a;lx.fillRect(gx0,y-1,2,1)}}
        const rt=(time*0.9+x*0.013)%1,rr=w/2+1+rt*7; // the spreading ripple ring, flattened (3/4 view)
        for(let a=0;a<20;a++){const an=a/20*6.283,px=Math.round(x+Math.cos(an)*rr),py=Math.round(y+Math.sin(an)*rr*0.35),k=wa(px+0.5,py+0.5);if(k<=0)continue;lx.globalAlpha=0.45*(1-rt)*k;lx.fillRect(px,py,1,1)}
        const st=time-(e._spl||-9);if(st<0.4){lx.globalAlpha=1-st/0.4; // the splash: drops thrown up and out, falling back
          for(let k=0;k<6;k++){const dx=(k-2.5)*3.2*(1+st*3),dy=-8*st*(1+k%2)+22*st*st;lx.fillRect(Math.round(x+dx),Math.round(y-2+dy),1,1+(k%2))}}
        lx.globalAlpha=1}}
    lx.translate(-ox,-oy);lx.globalAlpha=1};
  gx.globalCompositeOperation='copy';gx.drawImage(wcv,0,0);gx.globalCompositeOperation='source-over';
  if(STILL_CACHE&&A0)drawStills(ents,A0,drawOne);else for(let i=0;i<ents.length;i++)if(isStill(ents[i]))drawOne(ents[i]); // FPS4: the still ones from one cached picture
  lx.restore();worldOut();
  perfPart(1);
  // Where anyone moves, at full size: the ground, then everyone and every tree there in order.
  dirtyStart();for(let i=0;i<ents.length;i++)if(!isStill(ents[i])){entBox(ents[i]);dirtyBox(eb[0],eb[1],eb[2],eb[3],1)}
  for(let i=0;i<FLM.length;i++){const m=FLM[i];dirtyBox(m.x0,m.y0,m.x1,m.y1,1)} // flames and the target ring too, so whoever stands in front of one goes through flmDraw
  dirtyRuns();cx.save();if(noCard){cx.setTransform(1,0,0,1,0,0);runsPath(cx,runsOn);cx.clip();cx.setTransform(S,0,0,S,0,0)}layRuns(gcv,runsOn);
  if(!noCard){if(mcv.width!==cv.width||mcv.height!==cv.height){mcv.width=cv.width;mcv.height=cv.height}
    lx=mg;mg.setTransform(1,0,0,1,0,0);mg.globalAlpha=1;mg.globalCompositeOperation='source-over';mg.imageSmoothingEnabled=false;mg.clearRect(0,0,mcv.width,mcv.height);mg.setTransform(S,0,0,S,0,0)}
  lx.translate(-camX,-camY);
  for(let i=0;i<ents.length;i++){const e=ents[i],st=isStill(e);if(st){entBox(e);if(!dirtyBox(eb[0],eb[1],eb[2],eb[3]))continue}flmDraw(e,()=>drawOne(e,st))}
  lx=cx;if(!noCard)layMovers(runsOn);
  perfPart(2);perfSub(-1);
  // Effects over everyone sit on whole game pixels: painted small once, for both halves.
  worldIn(wo);wo.clearRect(0,0,VW,VH);lx.save();lx.translate(-camX,-camY);
  if(A0){drawAreaCritters(A0,1);joinCritters(A0,1);if(WIND2)windDraw(A0,1)} // perched crows, owl, bats, chimney smoke (v0.49)
  beams.forEach(b=>line(b.x1,b.y1,b.x2,b.y2,b.col));
  // Loot pillars (v0.97): a soft column of light rising from a good drop, bright core, wider faint edge, fading out.
  pillars.forEach(p=>{const f=Math.min(1,p.t*4)*Math.max(0,1-p.t/p.life),x=Math.round(p.x),y=Math.round(p.y),h=44+Math.round(6*Math.sin(p.t*3));
    lx.globalAlpha=0.35*f;lx.fillStyle=p.col;lx.fillRect(x-3,y-h,7,h);lx.globalAlpha=0.9*f;lx.fillRect(x-1,y-h-4,3,h+4);lx.globalAlpha=1});
  parts.forEach(p=>{lx.fillStyle=p.col;lx.fillRect(Math.round(p.x),Math.round(p.y),1,1)});
  cheerDraw(); // level-up confetti and the quest eye (js/anim.js)
  horsePuffDraw(); // a horse appearing or leaving in a big white poof, over everyone (js/mount.js)
  fxDraw(); // slashes, sinking bodies, the Skeleton King's bone (js/anim.js)
  lx.restore();worldOut();layRuns(ocv,runsOn);perfSub(0);
  // v0.71: def.glow = a named that carries its own cold light (the Drowned Prior's lantern; without it he melted into his
  // dark water and read as a plain hooded shape).
  // Nov 29 (owner): the lantern's light is a natural warm flame, not a ghostly one: a warm pool that flickers like a fire,
  // centred on the lantern at his side rather than on his chest.
  // Lighting: a dark overlay with dithered light pools cut out of it. The pools are pre-drawn "stamps",
  // so each frame is just a few image draws instead of reading and rewriting every pixel (the old way stuttered on phones).
  const AT=curArea()&&AREA_TINT[curArea().tint],amb=AT?AT.amb:zoneId==='dun'?0.22:0.38,fl=1+0.04*Math.sin(time*9)+0.02*Math.sin(time*23);
  // v0.95: an area's own fixed lights are baked into its light map (area.js bakeLight); only lights that move (floaters,
  // hazards, rares, the Prior's lantern) are still stamped live here.
  const AR=curArea(),baked=!!(AR&&AR.lmCut);
  const lit=past.length?mobs.concat(past):mobs;
  const zl=AR?(baked?[]:AR.lights).concat(lit.filter(m=>m.def.float&&!m.dead).map(m=>({x:m.x,y:m.y-10,r:26,w:26})),hazards.map(h=>({x:h.x,y:h.y,r:36+20*h.t/h.dur,w:40}))).concat(lit.filter(m=>m.def.rare&&!m.dead).map(m=>({x:m.x,y:m.y-6,r:30,w:0,c:34}))).concat(lit.filter(m=>m.def.glow&&!m.dead).map(m=>({x:m.x+(m.dir<0?-8:8),y:m.y-8,r:m.def.glow,w:46}))).concat(stairsLight(),soulLights(),malrecEntLights(),cheerLights()):zoneId==='over'?[{x:CAMPFIRE.x,y:CAMPFIRE.y-3,r:70,w:36},{x:DOOR.x,y:DOOR.y-4,r:34,w:0}].concat(TORCHES.map(t=>({x:t.x,y:t.y-2,r:52,w:30}))):(zoneId==='arena'?ARENA:DUN).braziers.map(b=>({x:b.x,y:b.y-4,r:62,w:32}));
  // The darkness canvas lines up with the world's pixel grid (one game pixel bigger than the view on each side), so light
  // pools stay put on the ground while the camera glides.
  const ox=Math.floor(camX),oy=Math.floor(camY),DW=VW+2,DH=VH+2;
  // v0.72 (owner, Nov 21): the player no longer carries a light; you see by the world's own lights and ambient.
  // PLAYER_LIGHT = 1 brings the old glow back (radius 95) if dark spots turn out unreadable on the phone.
  const ct=player.castTip,lights=(PLAYER_LIGHT?[{x:player.x,y:player.y-8,r:95,w:18}]:[]).concat(ct?[{x:ct.x,y:ct.y,r:ct.faint?6:6+(tierAt(GLOW_TIER.light,ct.tier)-6)*ct.p,w:0,steady:1}]:[],boltLights(),fireLights(gAll),zl) // channel glow lights the ground around the caster
    .map(l=>({x:Math.round(l.x),y:Math.round(l.y),r:Math.round(l.r*(l.c||l.steady?1:fl)),w:l.w,c:l.c})).filter(l=>l.x>camX-l.r&&l.x<camX+VW+l.r&&l.y>camY-l.r&&l.y<camY+VH+l.r);
  if(dark.width!==DW||dark.height!==DH){dark.width=DW;dark.height=DH}
  dg.globalCompositeOperation='source-over';dg.clearRect(0,0,DW,DH);dg.fillStyle='rgba('+(AT?AT.col:'0,0,0')+','+(1-amb)+')';dg.fillRect(0,0,DW,DH);
  if(AR&&AR.blend)blendEdges(AR,AT,ox,oy,DW,DH);
  dg.globalCompositeOperation='destination-out';
  if(baked){priorMaps(AR,'lmCut',(im,k)=>{dg.globalAlpha=k;drawLightMap(dg,im,ox,oy,DW,DH,0,0)});dg.globalAlpha=1;joinLight(AR,'lmCut',dg,ox,oy,DW,DH,0,0)}
  lights.forEach(l=>dg.drawImage(lightStamp(l.r,amb,'cut'),l.x-ox-l.r-1,l.y-oy-l.r-1));
  ringLight(ox,oy,DW,DH); // the target ring: half the darkness, faint but findable
  dg.globalCompositeOperation='source-over';perfSub(1);
  // The firelight, gathered small: the baked glow, each flame's flicker, the lights that move.
  worldIn(gl);gl.clearRect(0,0,VW,VH);gl.save();gl.translate(-camX,-camY);gl.globalCompositeOperation='lighter';
  if(baked){priorMaps(AR,'lmGlow',(im,k)=>{gl.globalAlpha=k;drawLightMap(gl,im,ox,oy,DW,DH,ox,oy)});gl.globalAlpha=1;joinLight(AR,'lmGlow',gl,ox,oy,DW,DH,ox,oy);
    // Fire flickers: a small warm glow near each flame breathes with the flicker (kept small so it never reaches past a wall).
    AR.lights.forEach(l=>{if(!(l.w>0)||(l.ent&&!malEntLit(l))||(l.cand&&l.cand.up)||l.x<camX-l.r||l.x>camX+VW+l.r||l.y<camY-l.r||l.y>camY+VH+l.r)return;const a=(fl-0.95)*3*priorLit(l);if(a<=0)return;
      const r=Math.max(6,Math.round(l.r*0.45));gl.globalAlpha=a*l.w/255;gl.drawImage(lightStamp(r,amb,'warm'),Math.round(l.x)-r-1,Math.round(l.y)-r-1)})}
  lights.forEach(l=>{if(l.w>0){gl.globalAlpha=l.w/255;gl.drawImage(lightStamp(l.r,amb,'warm'),l.x-l.r-1,l.y-l.r-1)}if(l.c>0){gl.globalAlpha=l.c/255;gl.drawImage(lightStamp(l.r,amb,'cool'),l.x-l.r-1,l.y-l.r-1)}}); // c = cold daylight
  gl.restore();worldOut();perfSub(2);
  // Darkness and firelight over the movers' squares, then over the small picture, which fills the rest of the screen.
  layRuns(dark,runsOn);cx.globalCompositeOperation='lighter';layRuns(glo,runsOn);cx.restore();
  wx.setTransform(1,0,0,1,0,0);wx.globalAlpha=1;wx.globalCompositeOperation='source-over';wx.drawImage(ocv,0,0);wx.drawImage(dark,0,0);wx.globalCompositeOperation='lighter';wx.drawImage(glo,0,0);wx.globalCompositeOperation='source-over';
  layRuns(wcv,runsOff);cx.setTransform(S,0,0,S,0,0);perfSub(3);
  flmCover();drawGlows();flmUncover();perfSub(4); // FL1: the glows, then the flames somebody stands in front of
  lx.save();lx.translate(-camX,-camY);fxDrawLit();k8Lit();cbLit();soulDraw();passMarks();perfSub(5);castGlowDraw();auraDraw();perfSub(6);peersHere().forEach(p=>{castGlowDraw(p);auraDraw(p)});if(run.stairs&&curArea()&&curArea().instance)drawStairsShaft(run.stairs);lx.restore(); // the Bone Throw, over the dark (js/anim.js)
  perfSub(7);pastHide();perfPart(3);
  cx.setTransform(1,0,0,1,0,0); // back to screen pixels for the crisp text layer
  // Crisp text layer
  cx.textAlign='center';cx.textBaseline='middle'; const td=dpr*UIZ/zoomK; // td: text and bar size; UIZ grows them with the desktop HUD (PC check), 1 on phones
  if(t&&!t.dead&&!FILMING&&settings.mobNames!==false){ // Settings → Display can hide it too (owner, Nov 28)
    const tp=[pet,pet2].find(q=>q&&q.charm===t)||t,sx=(tp.x-camX)*S,sy=(tp.y-(t._nsh||IMG[t.def.img].h)-6-camY)*S;cx.font='600 '+Math.round(10*td)+'px ui-monospace,Menlo,monospace';cx.lineWidth=3*td;cx.strokeStyle='#000';cx.strokeText(cap(t.def.name),sx,sy);cx.fillStyle=con(t.lv);cx.fillText(cap(t.def.name),sx,sy)}
  // Your partner's name over their head, with a thin health bar and their cast bar (multiplayer step 1).
  peersHere().forEach(r=>{const pk=player.allyId===r.id,sx=(r.x-camX)*S,sy=(r.y-(r.mt&&!r.sit?36:24)-camY)*S,w=26*td,h=3*td;
    cx.font='600 '+Math.round(10*td)+'px ui-monospace,Menlo,monospace';cx.lineWidth=3*td;cx.strokeStyle='#000';const nm=(pk?'+ ':'')+r.name;cx.strokeText(nm,sx,sy);cx.fillStyle=pk?'#ffd27a':'#9fd8ff';cx.fillText(nm,sx,sy); // gold with a + while picked for your heals
    if(r.souls&&r.souls.length)peerSoulMark(sx+cx.measureText(nm).width/2+3*td,sy,td); // they have XP waiting in a soul (js/anim.js)
    cx.fillStyle='#000';cx.fillRect(sx-w/2-td,sy+6*td-td,w+2*td,h+2*td);cx.fillStyle='#3a1418';cx.fillRect(sx-w/2,sy+6*td,w,h);cx.fillStyle='#d8433e';cx.fillRect(sx-w/2,sy+6*td,w*Math.max(0,Math.min(1,r.hp/r.mhp)),h);
    if(r.cast){cx.fillStyle='#000';cx.fillRect(sx-w/2-td,sy+10*td-td,w+2*td,h+2*td);cx.fillStyle=r.cast.col||'#cfc8b2';cx.fillRect(sx-w/2,sy+10*td,w*r.cast.p,h)}});
  // Sleeping (mesmerized) mobs: "Zz" and seconds left, so you know when to re-mez.
  mobs.forEach(m=>{if(m.dead||!(m.mez>0))return;const sx=(m.x-camX)*S,sy=(m.y-IMG[m.def.img].h-(m===t?14:4)-camY)*S;cx.font='700 '+Math.round(10*td)+'px ui-monospace,Menlo,monospace';cx.lineWidth=3*td;cx.strokeStyle='#000';const s='Zz '+Math.ceil(m.mez);cx.strokeText(s,sx,sy);cx.fillStyle=m.mez<4?'#ffb37a':'#e0c3ff';cx.fillText(s,sx,sy)});
  mobs.forEach(m=>{const c=m.dead?null:castFar(m);if(c)castOver(m,c,m===t,td)});
  // Floating text (v0.33, option A): solid for the first two thirds, then fades; numbers ease upward, words hold still.
  floats.forEach(f=>{if(f.t<0)return;const F=FLOAT[f.kind]||FLOAT.num,p=Math.min(1,f.t/f.life),a=p<0.65?1:1-(p-0.65)/0.35,rise=F.rise*(1-(1-p)*(1-p)),
    sx=(f.x-camX)*S,sy=(f.y-camY-rise)*S;cx.globalAlpha=Math.max(0,a);
    cx.font=(f.crit?'900 ':'700 ')+Math.round(F.px*td)+'px ui-monospace,Menlo,monospace';cx.strokeStyle='#000';
    // A crit is heavier, not louder (owner, v0.237 notes: no "!"): a thicker black outline (round joins, no spikes) and the
    // glyphs fattened by a thin stroke in their own colour, so the same big gold number reads bold and stays crisp.
    if(f.crit){cx.lineJoin='round';cx.lineWidth=4.5*td;cx.strokeText(f.txt,sx,sy);cx.fillStyle=f.col;cx.fillText(f.txt,sx,sy);
      cx.lineWidth=1.1*td;cx.strokeStyle=f.col;cx.strokeText(f.txt,sx,sy);cx.lineJoin='miter'}
    else{cx.lineWidth=(F.px<10?2.5:3)*td;cx.strokeText(f.txt,sx,sy);cx.fillStyle=f.col;cx.fillText(f.txt,sx,sy)}
    cx.globalAlpha=1});
  if(settings.move==='joy'&&settings.showJoy&&joy.active){
    const r=cv.getBoundingClientRect(),bx=(joy.sx-r.left)*dpr,by=(joy.sy-r.top)*dpr,R=40*dpr,d=Math.hypot(joy.dx,joy.dy)||1,k=Math.min(1,40/d);
    cx.globalAlpha=0.35;cx.fillStyle='#14121a';cx.beginPath();cx.arc(bx,by,R,0,Math.PI*2);cx.fill();cx.strokeStyle='#c9a227';cx.lineWidth=2*dpr;cx.stroke();
    cx.globalAlpha=0.7;cx.fillStyle='#c9a227';cx.beginPath();cx.arc(bx+joy.dx*k*dpr,by+joy.dy*k*dpr,16*dpr,0,Math.PI*2);cx.fill();cx.globalAlpha=1;
  }
  bubbles.forEach(b=>{
    const o=b.o,sx=(o.x-camX)*S,sy=(o.y-(o.net?30:22)-camY)*S,fs=Math.round(10*td),pad=5*td,maxW=170*td;
    cx.font=fs+'px ui-monospace,Menlo,monospace';
    const words=b.text.split(' '),ls=[];let cur='';words.forEach(w=>{const t2=cur?cur+' '+w:w;if(cx.measureText(t2).width>maxW&&cur){ls.push(cur);cur=w}else cur=t2});if(cur)ls.push(cur);
    const w=Math.max(...ls.map(l=>cx.measureText(l).width))+pad*2,h=ls.length*fs*1.25+pad*2;
    const bx=Math.max(4,Math.min(cv.width-w-4,sx-w/2)),by=Math.max(4,sy-h);
    const life=bubbleLife(b);cx.globalAlpha=b.t>life-0.5?Math.max(0,(life-b.t)*2):1; // fades over its last half second
    cx.fillStyle='rgba(20,18,26,0.92)';cx.strokeStyle='#c9a227';cx.lineWidth=1*td;cx.beginPath();cx.rect(bx,by,w,h);cx.fill();cx.stroke();
    cx.fillStyle='#e8e2cf';ls.forEach((l,i)=>cx.fillText(l,bx+w/2,by+pad+fs*0.6+i*fs*1.25));cx.globalAlpha=1;
  });
  if(player.dead>0){cx.fillStyle='rgba(60,0,0,0.35)';cx.fillRect(0,0,cv.width,cv.height);}
}

/* ---------- Townsfolk (v0.158, Town 1) ---------- */
// Each townsperson's frames (js/data/townsfolk.js) are drawn once into small canvases, then the idle loop picks one by
// time (each person offset by ph so they don't all move together). Frames are 19 x 26 with the feet on the bottom rows.
const FOLK_IMG={};
function folkFrames(id){if(FOLK_IMG[id])return FOLK_IMG[id];const d=TOWNSFOLK[id];
  FOLK_IMG[id]=d.frames.map(rows=>{const c=document.createElement('canvas');c.width=rows[0].length;c.height=rows.length;const g=c.getContext('2d');
    rows.forEach((r,y)=>{for(let x=0;x<r.length;x++){const ch=r[x];if(ch==='.')continue;g.fillStyle=d.pal[ch]||'#f0f';g.fillRect(x,y,1,1)}});return c});
  FOLK_IMG[id].total=d.seq.reduce((t,s)=>t+s[1],0);return FOLK_IMG[id]}
function drawFolk(e){const d=TOWNSFOLK[e.folk],im=folkFrames(e.folk),w=e.walk&&!e.walk.hold?e.walk:null,seq=w?d.walk.views[w.view]:d.seq; // walking (folkWalk, js/world.js): that view's loop
  let t=w?w.ms%seq.reduce((a,s)=>a+s[1],0):((time+e.ph*7)*1000)%im.total,f=seq[0][0];
  for(const s of seq){if(t<s[1]){f=s[0];break}t-=s[1]}
  const c=im[f];lx.drawImage(c,Math.round(e.x)-9-(w?d.walk.ox:d.ox||0),Math.round(e.y)+1-c.height)}  // ox (v0.252): spare columns on the left of a wider frame (Marrow's sack)

/* ---------- HUD ---------- */
// Buff bar names and colours come from the abilities that give them (plus a few that aren't on every class).
const BUFFS={sprint:{short:'Sprint',name:'Sprint',col:'#7dbbd0',icon:'speed'},laststand:{short:'Last Stand',name:'Last Stand',col:'#ffd27a',icon:'heart'}};AB.forEach(a=>{if(a.buff)BUFFS[a.buff]={short:a.short,name:a.name,col:a.col,icon:a.icon}});
// Buffs another player's class puts on you (Barkskin, Spirit Ward, Thornskin) get their own name and icon too, not their id.
Object.values(CLASSES).forEach(c=>c.abilities.forEach(a=>{if(a.buff&&!BUFFS[a.buff])BUFFS[a.buff]={short:a.short,name:a.name,col:a.col,icon:a.icon}}));
// The icon rows under both frames are drawn by fxRow (js/frames.js).
function ui(){
  const L=player.lvl;
  measureSafe();
  mmReveal();drawMinimap();
  $('plv').textContent='Lv '+L;myFrame();questLine();
  // Your frame (UI1): percents only, beside the bars; no raw numbers.
  const mh=Math.round(maxHP(L)),mm=Math.round(maxMP(L)),pcH=Math.max(0,Math.ceil(100*player.hp/mh));
  $('php').style.width=(100*player.hp/mh)+'%';$('phpp').textContent=pcH+'%';$('phpp').classList.toggle('low',pcH<35);
  if(mm){$('pmp').style.width=(100*player.mp/mm)+'%';$('pmpp').textContent=Math.max(0,Math.floor(100*player.mp/mm))+'%';}
  // Pet bar: health, except a charmed mob shows how long the charm has left (pink), so you can see it about to break.
  // v0.34: the pet gets a thin row of its own at the bottom of your frame: its name (Earth elemental, Skeleton...), what it's
  // hitting (or "held" after Back off), and a thin bar. Timed pets show seconds left; under 5s the bar turns red.
  $('petrow').style.display=pet?'block':'none';
  if(pet){const pb=$('petbar');let nm=cap(petName()),col='#cfc8b2',w=100*pet.hp/pet.maxhp;
    if(pet.charm){nm='Charmed '+nm+' '+Math.ceil(pet.charmT)+'s';w=100*pet.charmT/pet.charmMax;col=pet.charmT<5?'#ff4d4d':'#ff9de2'}
    else if(pet.life){nm+=' '+Math.ceil(pet.life)+'s';if(pet.life<5)col='#ff4d4d'}
    pb.style.width=Math.max(0,w)+'%';pb.style.background=col;
    const tg=pet.hold?'held':pet.target&&!pet.target.dead?'› '+cap(pet.target.def.name.replace(/^an? /,'')):'';
    if($('petnm').textContent!==nm)$('petnm').textContent=nm;if($('pettg').textContent!==tg)$('pettg').textContent=tg;}
  // Your partner's row (multiplayer): health, and whether your heals go to them. Tapping it picks them (js/ui.js).
  // Other players' rows (multiplayer): health, and whether your heals go to them. Tapping one picks them (js/ui.js).
  {const row=$('partyrow'),ids=net.state==='on'?[...peers.keys()]:[],key=ids.join(',');
    if(row.dataset.k!==key){row.dataset.k=key;row.innerHTML=ids.map(id=>'<div class="prow" data-id="'+id+'"><div class="row"><span class="pnm"></span><span class="pst"></span></div><div class="bar pbar"><i style="background:#d8433e"></i></div><button class="pjump" data-id="'+id+'" style="display:none"></button></div>').join('');row.style.display=ids.length?'block':'none'}
    row.querySelectorAll('.prow').forEach(el=>{const r=peers.get(el.dataset.id);if(!r)return;const here=peerHere(r),pk=player.allyId===r.id,nm=r.name+(r.lv?' · Lv '+r.lv:''),fl=player.follow===r.id,st=(r.dead?'down':!here?'away':pk?'+ healing':'')+(fl?(r.dead||!here||pk?' ›':'› following'):'');
      const a=el.querySelector('.pnm'),b=el.querySelector('.pst');if(a.textContent!==nm)a.textContent=nm;if(b.textContent!==st)b.textContent=st;
      el.querySelector('i').style.width=(r.dead?0:Math.max(0,Math.min(100,100*r.hp/(r.mhp||1))))+'%';el.classList.toggle('picked',pk);
      const jb=el.querySelector('.pjump'),jo=!!jumpFor(r.id),jt=jo?'Go to '+r.name:'';if(jb){const ds=jo?'block':'none';if(jb.style.display!==ds)jb.style.display=ds;if(jb.textContent!==jt)jb.textContent=jt;if(jo)jb.classList.toggle('off',!!jumpWhy(r.id))}})} // teammate jump (testing, js/net.js)
  ['bpetatk','bpetback'].forEach(id=>{const b=$(id);if(b)b.style.display=pet&&!player.dead?'flex':'none'});
  petPickDraw(); // pet bar: portraits to pick one pet when two or more are out (js/ui.js)
  const bb0=$('bpetback');if(bb0)bb0.classList.toggle('held',!!petsOrdered().some(q=>q.hold));
  $('pxp').style.width=(L>=LEVEL_CAP?100:Math.min(100,100*player.xp/need(L)))+'%'; // capped: a save from before v0.34.1 can hold more XP than the new table needs (it dings on the next kill)
  const t=player.target,tf=$('tcol');
  if(t&&!t.dead){tf.style.visibility='visible';$('tname').style.color=con(t.lv);
    const pc=Math.max(0,Math.ceil(100*t.hp/t.maxhp));
    $('thp').style.width=(100*t.hp/t.maxhp)+'%';$('thpp').textContent=pc+'%';
    // Effects on the target as icons with timers (v0.58, UI breakdown 18 B); traits that never run out sit under the health bar.
    const fx=[],add=(k,icon,col,name,v,stack)=>fx.push({k,icon,col,name,t:v||0,stack,deb:1,oth:fxTheirs(t,k)});
    if(t.mez>0)add('mez','mez','#e0c3ff','Asleep',t.mez);if(t.stun>0)add('stun','star','#ffe08a','Stunned',t.stun);if(t.fear>0)add('fear','ghost','#d9a0ff','Afraid',t.fear);
    if(t.root>0)add('root','roots','#8fd17a','Rooted',t.root);if(t.snare>0)add('snare','boot','#a8d8a0','Snared',t.snare);
    t.dots.forEach(d=>{const ab=ABI[d.id];add('dot'+d.id,ab&&ab.icon||(d.id==='bleed'?'dagger':d.id==='burn'?'flame':'drip'),ab&&ab.col||(d.id==='bleed'?'#ff8a80':d.id==='burn'?'#ff9a4a':'#9be37a'),d.name||(ab&&ab.name)||'Rot',d.t)});
    if(t.chill>0)add('chill','frost','#bfe6ff','Chilled x'+t.chill,0,'x'+t.chill);if(t.aslow>0)add('aslow','hourglass','#c8b8a0','Slowed',t.aslow);if(t.discord>0)add('discord','notes','#ffd27a','Discord',t.discord<100?t.discord:0);
    if(t.weak&&t.weak.t>0)add('weak','hand','#c8b07a','Weakened',t.weak.t);if(t.crack>0)add('crack','shatter','#ffb37a','Sundered',t.crack); // fork debuffs (v0.44)
    if(t.mark>0)add('mark','target','#ffb37a','Marked',0);
    theirDots(t).forEach(d=>fx.push({k:'tdot'+d.k,icon:d.icon,col:d.col,name:d.name,t:d.end-time,deb:1,oth:1})); // teammates' poisons, dimmed (MP1)
    if(t._o){if(t._o.discord>0&&!(t.discord>0))fx.push({k:'odisc',icon:'notes',col:'#ffd27a',name:'Discord',t:t._o.discord,deb:1,oth:1});if(t._o.crack>0&&!(t.crack>0))fx.push({k:'ocrack',icon:'shatter',col:'#ffb37a',name:'Sundered',t:t._o.crack,deb:1,oth:1})}
    fxRow($('tfx'),fx);
    foeFrame(t)}
  else tf.style.visibility='hidden';
  {const p=$('pickUI'),c=run.chest,on=c&&c.offer&&!c.taken&&c.open&&!player.dead&&dist(player,c)<40?'block':'none';if(p.style.display!==on)p.style.display=on}
  {const d=$('deathUI'),on=player.dead>0&&!simState.busy?'block':'none';if(d.style.display!==on)d.style.display=on} // the sim's arena deaths never show it
  // The minimap sits under the target's frame, with room for one row of debuffs (a second row moves it all down), then the
  // sword and Menu, then whatever the sword opens. The Log window spans the screen, so it also clears your own column.
  {const vt=$('view').getBoundingClientRect().top,bot=id=>($(id).getBoundingClientRect().bottom-vt)/UIZ,base=$('hud').offsetTop+72, // /UIZ: the rect is on-screen size, offsetTop is before the desktop UI zoom
      dy=Math.max(0,Math.round(bot('tcol')-base)),ly=Math.max(dy,Math.round(bot('pcol')-base-(LAND?0:2))),
      bt=settings.minimap&&MM_ZONES[zoneId]?204:82,pt=bt+6+btnH()+mountRow(); // the buttons' top and the panels' top: higher when there's no minimap
    (LAND?[['logpanel',76,ly]]:btnsLow()?[['mm',82,dy],['logpanel',0,Math.max(bt+dy,120+ly)],['devbtn',bt,dy]] /* UI5: the buttons moved under the spells; DEV takes their old spot */:[['mm',82,dy],['topbtns',bt,dy],['toggles',pt,dy],['logpanel',0,Math.max(pt+dy,120+ly)],['devbtn',pt,dy]]).forEach(([id,top,d])=>{const el=$(id);if(el&&el.dataset.dy!==String(top+d)){el.dataset.dy=top+d;el.style.top='calc('+(top+d)+'px + env(safe-area-inset-top))'}})}

  // The open Log stops just above Back / Next, so you can still fight while you read. On a short phone that leaves too little
  // room under the buttons, so there it starts higher and covers the minimap instead of your spells.
  if(logPanelOpen&&!LAND){const v=$('view').getBoundingClientRect().top,nt=$('nexttgt')||$('tgtback'),p=$('logpanel'),floor=((nt?nt.getBoundingClientRect().top:innerHeight*0.6)-v)/UIZ-8;
    let top=(p.getBoundingClientRect().top-v)/UIZ;if(floor-top<180||p._up){top=($('hud').getBoundingClientRect().bottom-v)/UIZ+4;p._up=true;p.style.top=top+'px'}
    p.style.height=Math.max(150,Math.min(300,floor-top))+'px'}else{const p=$('logpanel');if(p._up){p._up=false;delete p.dataset.dy}if(p.style.height)p.style.height=''}

  const cb=$('castbar');
  if(player.cast){cb.style.display='block';$('castname').textContent=player.cast.a.name;$('castfill').style.width=(100*player.cast.time/player.cast.a.cast)+'%'}else cb.style.display='none';
  const cdPct=100*player.gcd/GCD;
  ctrlEls.forEach(el=>{
    const s=el.dataset.slot==='c'?0:+el.dataset.slot,a=ABI[loadout[s]];
    if(!a)return;
    el.classList.toggle('lock',L<a.lvl);el.classList.toggle('nomana',L>=a.lvl&&player.mp<manaCost(a));
    const own=player.cds[a.id]||0,full=cdFor(a)||1,pct=L<a.lvl?0:Math.max(cdPct,100*own/full);
    const cd=el.querySelector('.cd');if(cd)cd.style.height=pct+'%';
    const ct=el.querySelector('.cdt');if(ct)ct.textContent=own>0.05?Math.ceil(own):'';
    el.classList.toggle('queued',!!(player.queued&&player.queued.a===a));
  });
  // Queued spell: a gold "Next" chip under the cast bar (your thumb covers the button itself).
  const qc=$('qchip');if(qc){const q=player.queued&&player.queued.a;const h=q?(q.icon?iconHTML(q,14):'<i style="background:'+q.col+'"></i>')+'Next: '+q.name:'';if(qc.dataset.h!==h){qc.dataset.h=h;qc.innerHTML=h;qc.style.display=q?'flex':'none'}}
  // Buff bar: one icon per buff and song on you, with timers (v0.58, UI breakdown 18 B).
  const bb=$('buffbar');if(bb){const fx=myDebuffs();
    for(const k in player.buffs){const v=player.buffs[k];if(!(v>0)||k==='hide')continue;const d=BUFFS[k]||{name:k,col:'#cfc8b2'};fx.push({k,icon:d.icon||'aura',col:d.col,name:d.name||d.short,t:v<3600?v:0})}
    if(C.holdLine){const n=Math.min(C.holdMax||4,fightingMe().length);if(n)fx.push({k:'hold',icon:'shield',col:'#8a9bb5',name:'Hold the Line -'+Math.round(C.holdLine*n*100)+'%',stack:'-'+Math.round(C.holdLine*n*100)+'%'})} // Warrior: how much Hold the Line is saving you
    (player.songs||[]).forEach(id=>{const a=ABI[id];if(a)fx.push({k:'song'+id,icon:a.icon||'note',col:a.col,name:a.name})});
    teamSongs().forEach(a=>{if(!songKind(a.song))fx.push({k:'tsong'+a.id,icon:a.icon||'note',col:a.col,name:a.name+' (from your group)'})});
    fxRow(bb,fx);}
  // Songs that are playing light up their buttons.
  ctrlEls.forEach(el=>{const s=el.dataset.slot==='c'?0:+el.dataset.slot,a=ABI[loadout[s]];el.classList.toggle('playing',!!(a&&a.kind==='song'&&songOn(a.id)));el.classList.toggle('combo',!!(a&&C.combo&&player.quick>time&&a.id!==C.combo.main&&!(player.cds[a.id]>0)))});
  const sb=$('bsit');if(sb){sb.classList.toggle('sitting',player.sit);sb.textContent=player.sit?'Stand':'Sit'}
}

/* ---------- The way out of Dungeon 1 (v0.140, owner Nov 27): stairs that rise out of the floor ---------- */
// What makes it read as stairs going up (3/4 view, refs: pixel dungeon stairs): stacked bands that get narrower and paler
// toward the top, each with a bright lip on top and a dark riser under it, cut into the north wall, with daylight at the
// top. How it plays: cracks run across the floor (0-0.9 s), then the steps grind up one at a time from the bottom, each
// with a thump of dust, the wall above splits into an arch, and last the daylight pours down the steps.
const STEP_N=6;
function stairsP(S){return (time-S.t0)/STAIRS.form} // 0 to 1 while it forms
function drawOutStairs(S){const x0=S.tx*T,yb=(S.ty+1)*T+6,t=time-S.t0,f=(X,Y,w,h,c)=>{lx.fillStyle=c;lx.fillRect(X,Y,w,h)};
  // cracks first: a jagged split across the two tiles, then branches
  if(t<1.4){const a=Math.min(1,t/0.9);lx.globalAlpha=t<0.9?1:Math.max(0,1-(t-0.9)/0.5);
    for(let i=0;i<Math.round(28*a);i++)f(x0+2+i,yb-8+Math.round(Math.sin(i*1.7)*2),1,1,'#0b0a0f');
    if(a>0.5){f(x0+9,yb-12,1,4,'#0b0a0f');f(x0+20,yb-6,1,5,'#0b0a0f');f(x0+25,yb-13,1,5,'#0b0a0f')}lx.globalAlpha=1}
  // the arch in the wall above: a dark doorway that splits open as the steps reach it
  const ao=Math.max(0,Math.min(1,(t-0.8)/1.8)),aw=Math.round(26*ao);
  if(aw>1){const ax=x0+16-Math.round(aw/2),top=yb-38;f(ax-2,top-1,aw+4,22,'#4a4652');f(ax-1,top,aw+2,21,'#0b0a0f');f(ax,top+1,aw,20,'#1a1c26');
    if(aw>6){f(ax-1,top,2,2,'#4a4652');f(ax+aw-1,top,2,2,'#4a4652');f(ax+1,top+1,1,1,'#4a4652');f(ax+aw-2,top+1,1,1,'#4a4652')} // rounded top
    const day=Math.max(0,Math.min(1,(t-STAIRS.form+0.6)/0.8));if(day>0){lx.globalAlpha=day;f(ax+2,top+2,aw-4,5,'#e8e4cc');f(ax+1,top+7,aw-2,3,'#b8b4a0');lx.globalAlpha=1}}
  // the steps, bottom (nearest, widest, darkest) to top (narrow, pale): each rises 3 px into place with a dust puff
  for(let i=0;i<STEP_N;i++){const at=0.9+i*(STAIRS.form-1.4)/STEP_N,k=(t-at)/0.35;if(k<=0)continue;
    if(!S['p'+i]){S['p'+i]=1;for(let j=0;j<10;j++)parts.push({x:x0+4+rr(0,24),y:yb-i*5-2,vx:rr(-14,14),vy:rr(-16,-4),t:0,life:rr(0.4,0.8),col:j%2?'#7a7368':'#5c5866'});if(i===STEP_N-1)shake(2,0.3)}
    const up=Math.round(3*(1-Math.min(1,k))),w=30-i*2,sx=x0+16-w/2,sy=yb-6-i*5+up,sh=[44,52,60,70,82,96][i];
    lx.globalAlpha=Math.min(1,k*1.5);f(sx-1,sy-1,w+2,7,'#0b0a0f');f(sx,sy,w,5,'rgb('+sh+','+(sh-2)+','+(sh+8)+')');f(sx,sy,w,1,'rgb('+(sh+40)+','+(sh+38)+','+(sh+44)+')');f(sx,sy+4,w,1,'rgb('+(sh-20)+','+(sh-22)+','+(sh-12)+')');
    f(sx+3+((i*7)%(w-8)),sy+2,2,1,'rgb('+(sh-14)+','+(sh-16)+','+(sh-6)+')'); // a chip in each step
    lx.globalAlpha=1}}
// Daylight down the stairs once they're up: a cool pool of light on the steps and the floor below them.
function stairsLight(){const S=run.stairs;if(!S||!curArea()||!curArea().instance)return[];const d=Math.max(0,Math.min(1,(time-S.t0-STAIRS.form+0.6)/0.8));return d>0?[{x:S.x,y:S.y-4,r:Math.round(30+34*d),w:0,c:Math.round(70*d)}]:[]}
// Drawn over the dark: a soft slanted shaft from the arch down the steps, with motes drifting in it.
function drawStairsShaft(S){const d=Math.max(0,Math.min(1,(time-S.t0-STAIRS.form+0.6)/0.8));if(d<=0)return;const x0=S.tx*T+16,yb=(S.ty+1)*T+6;
  for(let r=0;r<30;r++){const w=10+Math.round(r*0.6);lx.globalAlpha=d*0.16*(1-r/34);lx.fillStyle='#f0ecd8';lx.fillRect(x0-Math.round(w/2),yb-34+r,w,1)}
  lx.fillStyle='#fff8e0';for(let i=0;i<6;i++){const q=(time*0.18+i/6)%1;lx.globalAlpha=d*0.7*Math.sin(q*3.14);lx.fillRect(Math.round(x0-6+((i*5)%12)+Math.sin(time+i)*2),Math.round(yb-30+q*28),1,1)}
  lx.globalAlpha=1}
