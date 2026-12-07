// Brother Malrec's entrance (take A, owner Nov 30): the sanctum waits dark, he kneels praying, and when a player comes close he rises, his lantern flares and the candles relight in a ripple toward you.
'use strict';
// How it works (frames and numbers in js/data/malrec_entrance.js):
// - Dungeon 1 floor 2 ('d2') only, once per run (run.malStage, reset on a fresh run in enterZone). The sanctum's candles
//   and the altar are left out of the area's baked light (area.js) and drawn live here once lit, so they can start dark.
// - While he prays (m.ent.st 'pray') he is untargetable, takes no damage, doesn't wander or notice anyone, and his deacons
//   (m.entHold) stand with him. Nothing pauses: the rest of the game runs on.
// - Any player within MALREC_ENTRANCE.near (3.5 tiles; his aggro is 70) starts it: you, or another player on the host's
//   phone (the host decides, per player id). Hitting a deacon starts it too. The entrance plays ~2 s (still untargetable,
//   no moving or attacking), then he and his deacons turn on whoever woke him.
// - Die and come back in the same run: run.malStage is 4, so he's already standing and the candles are lit.
// - Guests: the host sends a 'malent' tell (net.js), so they see him rise on their copy. A guest who arrives after he
//   rose and went home (the host died) sees him praying in the dark until the fight starts again (known gap).
// - The sim fights him in the arena, not in the sanctum, so it never sees the entrance (sim numbers unchanged).
const MENT={img:null};
function mentImgs(){if(MENT.img)return MENT.img;const E=MALREC_ENTRANCE,f=fr=>Object.assign(mk(fr.rows,E.pal),{t:fr.t,stage:fr.stage,lamp:fr.lamp,lp:fr.lp,ln:fr.ln,st:fr.st});
  return MENT.img={pray:E.pray.map(f),rise:E.rise.map(f),riseT:E.rise.reduce((a,fr)=>a+fr.t,0),prayT:E.pray.reduce((a,fr)=>a+fr.t,0)}}
// The frame for a time into a list (looped for the prayer, held on the last for the rise).
function mentFrame(L,t,loop){const tot=L.reduce((a,f)=>a+f.t,0);if(loop)t=t%tot;let acc=0;for(const f of L){acc+=f.t;if(t<acc)return f}return L[L.length-1]}
// His lantern's light during the rise, eased from each frame's lamp toward the next (owner, Nov 30 20:58: the light
// starts getting brighter right as the eye opens, as if you've woken him, and keeps climbing to the flare).
function mentLamp(L,t){let acc=0;for(let i=0;i<L.length;i++){const f=L[i];if(t<acc+f.t){const n=L[i+1];if(!n)return f.lamp;const u=(t-acc)/f.t;return Math.round(f.lamp+(n.lamp-f.lamp)*u*u*(3-2*u))}acc+=f.t}return L[L.length-1].lamp}
// Area build (area.js, before the light bake): tag the sanctum's altar and candle lights and flames with their ripple stage.
function malrecEntTag(A){if(A.id!=='dungeon1_f2')return;const C=MALREC_ENTRANCE.candles;
  A.objs.forEach(o=>{if(o.kind!=='candle'&&o.kind!=='altar')return;const c=C.find(q=>q[0]===o.x&&q[1]===o.y);if(!c)return;
    const x0=o.x*T-8,x1=(o.x+(o.w||1))*T+8,y0=(o.y-1)*T,y1=(o.y+(o.h||1))*T+8;
    A.lights.concat(A.flames).forEach(l=>{if(l.ent==null&&l.x>=x0&&l.x<=x1&&l.y>=y0&&l.y<=y1)l.ent=c[2]})})}
// Is this tagged light or flame burning yet?
function malEntLit(l){return (run.malStage|0)>=l.ent}
// Live lights for render.js: the lit sanctum candles (kept out of the bake) and his lantern (low while he prays, flaring
// as he rises, then his steady glow).
function malrecEntLights(){const A=curArea();if(!A||A.id!=='dungeon1_f2')return [];const E=MALREC_ENTRANCE,out=A.lights.filter(l=>l.ent&&malEntLit(l));
  mobs.forEach(m=>{if(m.dead||!m.def.end)return;let r=0;
    if(m.ent){const I=mentImgs();r=m.ent.st==='pray'?mentFrame(I.pray,m.ent.t,true).lamp:mentLamp(I.rise,m.ent.t)}
    else if((run.malStage|0)>=4)r=E.glow;
    if(r)out.push({x:m.lan?m.lan.x:m.x+(m.dir<0?-E.lx:E.lx),y:m.lan?m.lan.y:m.y+E.ly,r:r,w:Math.round(r*E.warm)})}); // the light sits on the floating lantern (js/malrec.js)
  return out}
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
  if(player.target===m)player.target=null;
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
  if(!m.mirror){netTell(m,'malent');log('Brother Malrec lifts his head from his prayers. His lantern flares.','#ffd27a')}}
// The rise: frames by time; each new ripple stage lights its candles (a little flare at each), then the fight starts.
function malEntRise(m,e,dt){const I=mentImgs();e.t+=dt;const f=mentFrame(I.rise,e.t,false);
  if(f.stage>(run.malStage|0)){const A=curArea();run.malStage=f.stage;
    if(A)A.flames.forEach(l=>{if(l.ent===f.stage)burst(l.x,l.y-2,'#ffd27a',4,true)})}
  if(e.t<I.riseT)return;
  m.ent=null;run.malStage=4;
  if(m.mirror)return;
  mobs.forEach(o=>{if(o.entHold===m)o.entHold=null});
  if(e.by){if(peers.get(e.by))engage(m,false,e.by)}
  else if(m.state==='chase'||!(hidden()||player.fd>0))engage(m); // a hidden player who only walked close stays unseen
  if(!m.mirror)log('Brother Malrec rises, his eye burning.','#ffb37a')}
// Host's tell on a guest (net.js 'cp' 'malent'): play the rise on the copy.
function malrecEntGuest(m){if(!m.ent)m.ent={st:'pray',t:0};malEntStart(m,null)}
// Draw hook (render.js): true while the prayer or the rise is drawn instead of his normal body.
function malrecEntDraw(m){const e=m.ent;if(!e)return false;const I=mentImgs(),E=MALREC_ENTRANCE,im=e.st==='pray'?mentFrame(I.pray,e.t,true):mentFrame(I.rise,e.t,false);
  shadow(m.x,m.y,9);const R=m.dir>=0,X=Math.round(m.x),left=R?X-E.ax:X-(im.w-1-E.ax),top=Math.round(m.y)+1-im.h;
  lx.drawImage(R?im.c:im.f,left,top);
  if(im.st)mentStaff(m,e,im,R?1:-1);
  if(im.lp){const d=R?1:-1,pr=e.st==='pray',K=MENT_LAN,ln=im.ln;
    // Owner, Dec 6: while he prays the lantern rests on the floor beside him, dark (its bottom pixel on his floor line, just
    // past his staff), and as he rises it floats straight up into its spot (eased over K.t0..K.t1 s of the rise, as his
    // body comes up); it only starts its gentle bob once it's up. The light follows m.lan, so it rides up with it.
    const upX=m.x+d*im.lp[0],upY=m.y+1+im.lp[1]+LAN.down,dnX=m.x+d*(im.lp[0]+K.dx),dnY=m.y-ln.y-ln.r.length+1;
    const u=pr?0:mentEase((e.t-K.t0)/(K.t1-K.t0)),bob=pr?0:Math.min(1,Math.max(0,(e.t-K.t1)/K.bobIn));
    const L=m.lan||(m.lan={});L.x=dnX+(upX-dnX)*u;L.y=dnY+(upY-dnY)*u;L.tt=time;L.back=false;L.sw=false;
    const pic=pr?mentDarkLan():im; // praying: the unlit glass (one prayer frame has an ember flicker in it)
    lanDraw(lanPic(pic,E.pal),pic.ln,L.x,L.y+Math.round(Math.sin(time*2*Math.PI/LAN.bob+(m.nid||0))*0.9*bob),d)} // same bob phase as js/malrec.js, so the hand-off doesn't jump
  return true}
// The lantern on the floor and its float up: dx = px further out than its hanging spot (clears his staff by a pixel);
// t0..t1 = when in the rise it lifts (his body comes up at ~0.83 s and stands by ~1.13 s); bobIn = s for its bob to fade in.
const MENT_LAN={dx:1,t0:0.7,t1:1.6,bobIn:0.4,lieY:2,hover:2,s0:0.15,up:0.25};
const mentEase=u=>u<0?0:u>1?1:u*u*(3-2*u);
// His staff (owner Dec 6): while he prays it lies on the floor in front of him (stLie, crook toward him). Round 3
// (owner: "start coming up as the light turns on, and slowly come up like the lantern"): from K.s0 (the light coming
// on) to K.t1 it swings up over its foot one picture per 10 degrees (stTurn, from tools/malrec_staff.py), eased, then
// floats up off the floor into its spot and starts its slow bob.
function mentStaff(m,e,im,d){const E=MALREC_ENTRANCE,K=MENT_LAN,t=e.st==='pray'?-1:e.t;
  const u=mentEase((t-K.s0)/(K.t1-K.s0)),n=E.stTurn.length;
  if(u<=0){staffDraw(stfPic(E.stLie,E.pal),E.stLie,m.x,m.y+1+K.lieY,d);return}
  const i=Math.floor(u*(n+1)); // 0..n-1 the turning pictures, n = upright
  if(i<n){const p=E.stTurn[i];staffDraw(stfPic(p,E.pal),p,m.x,m.y+1+K.lieY*(1-(i+1)/(n+1)),d);return}
  const v=mentEase((t-K.t1+K.up)/K.up),bob=Math.min(1,Math.max(0,(t-K.t1)/K.bobIn)),
    by=m.y+1+(1-v)*K.hover+Math.sin(time*2*Math.PI/STF.bob+(m.nid||0)*1.3)*STF.amp*bob;
  m.stf={x:m.x,y:by,tt:time};staffDraw(stfPic(im.st,E.pal),im.st,m.x,by,d)}
// The darkest prayer frame's lantern picture (fewest lit glass pixels), so it rests on the floor unlit.
function mentDarkLan(){const I=mentImgs();if(I.dark)return I.dark;const lit=f=>f.ln?f.ln.r.join('').replace(/[^fFW]/g,'').length:99;
  return I.dark=I.pray.reduce((a,f)=>lit(f)<lit(a)?f:a)}
