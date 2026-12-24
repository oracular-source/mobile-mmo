// Animation kit (v0.102, animation lane): mob swings, hit flashes, deaths that sink, flying things (the Skeleton King's Bone Throw), Greyfang's roar-howl and wolf bites, the player's attack poses.
'use strict';
// Looks only. Everything here uses fr() (Math.random), never the game's rng(), and never changes a timer, a number or
// a position the rules use, so fights and the sim roll exactly the same with or without it. While the sim runs
// (logMute) nothing is spawned, so it stays fast.
const fr=(a,b)=>a+Math.random()*(b-a);
const fxo=[]; // short animations and flying things: {k:kind, t, life, ...}
const SWING=0.26,BONE_FLIGHT=0.32; // seconds: a lunge out and back, a hit nudge, the bone in the air

// Dust, shards, sparks: little 1-pixel bits that fly out and fade (the same parts list as the old bursts).
function fxBits(x,y,cols,n,sp,up,life){for(let i=0;i<n;i++)parts.push({x:x+fr(-2,2),y:y+fr(-2,2),vx:fr(-1,1)*sp,vy:fr(-1,1)*sp-(up||0),t:0,life:fr(0.35,0.75)*(life||1),col:cols[i%cols.length]})}

// A mob swings: a quick lunge toward whoever it hits, and a slash that sweeps across them. Each mob lunges on its own
// swing, so a stack of three ripples instead of blurring into one shape.
function animSwing(m,v){if(logMute)return;
  const dx=v.x-m.x,dy=v.y-m.y,d=Math.hypot(dx,dy)||1,P=MOB_POSES[m.def.img];m.swx=dx/d;m.swy=dy/d;m.swTop=1; // drawn over whoever it hits while it swings (render.js sortY)
  // Physical attacks (owner, Nov 27): a mob with drawn attack frames shows the swing or the bite with its own body,
  // no slash or floating fangs over you. The frames carry the lunge.
  if(P){const T=mobT(m.def.img);m.swDur=T[1]+T[2]+T[3];m.swT=m.swDur;m.swAt=time;m.swWait=EATKT?T[1]:0; // swWait: your hurt number waits for the strike frame (mobHurtWait)
    const R=MOB_REND_IMG[m.def.img];m.rendAt=null;if(R&&(m.bites=(m.bites||0)+1)%3===0){m.rendAt=time;m.swDur=R.life;m.swT=R.life;m.swWait=0} // Old Scar: every third bite he clamps on and shakes (looks only)
    return}
  m.swDur=SWING;m.swT=SWING;
  if(m.def.bite)return; // a biter without its own frames yet: the lunge only, never floating fangs (physical attacks)
  fxo.push({k:'slash',x:v.x,y:v.y-8,ax:-dx/d,ay:-dy/d,t:0,life:0.16,col:m.def.slash||'#f2eee0'})}
// A pet hits (v0.200, multiplayer lane): the same quick lunge toward its target, so a pet's attack reads (yours, and other
// players' pets on your phone). Drawn as an offset only; the pet itself never moves.
function petLunge(e,t){if(logMute||!e||!t)return;const dx=t.x-e.x,dy=t.y-e.y,d=Math.hypot(dx,dy)||1;e.swx=dx/d;e.swy=dy/d;e.swDur=SWING;e.swT=SWING;e.dir=dx<0?-1:1}
function petOff(e){if(!(e.swT>0))return{dx:0,dy:0};const p=1-e.swT/(e.swDur||SWING),o=p<0.25?p/0.25:1-(p-0.25)/0.75,L=4;return{dx:Math.round(e.swx*L*o),dy:Math.round(e.swy*L*o*0.7)}}
// A mob dies. Its family's death if it has one (def.death in js/data/mobs.js), otherwise it sinks into the ground and
// fades while dust puffs out at its feet. (No white flash: owner, Nov 27, it looked like a hit.)
// Deaths pass (Nov 28): the body keeps its shadow while it lies there, lies still a moment (D.hold) and then fades
// (D.fade), and facing left it lines up with the standing picture (iw) instead of jumping a pixel.
function deathLife(D){return D.t.reduce((a,b)=>a+b,0)+(D.hold||0)+(D.fade||0)}
function animDeath(m){if(logMute)return;const img=IMG[m.def.img];if(!img)return;
  if(m.type==='boss1'&&DIR_IMG.boss1)m.dir=-1; // the King falls facing you, sword in his right hand (M8)
  if(KING2&&m.type==='boss1'){k8DeathStart(m);return} // his second look (js/king8.js)
  if(m.kh){kingEndStart(m);return} // the headless Skeleton King: bats home, sword raised, then he crumbles into his cape (sword and crown left in front) (js/kinghead.js)
  if(m.def.death==='puff'){fxBits(m.x,m.y-KH_LIFT-3,['#9a6aff','#4a3660','#2a2034','#d8b8ff'],9,22,4,0.7);return} // a bone bat bursts into violet dust
  if(m.def.death==='bones'){if(m.type==='boss1')sfxMove('king_crumble',m);boneCollapse(m,img);return}
  if(m.def.bcharge&&bcDeath(m))return; // the Boar boss staggers and fades (js/boarboss.js)
  const sr=m.def.float?3:Math.max(4,Math.round(img.w/2.4)); // the same shadow it had standing
  if(m.def.death==='flip'&&MOB_DEATH_IMG[m.def.img]){const k=m.def.img,vs=[k,k+'_2',k+'_3'].filter(v=>MOB_DEATH_IMG[v]),D=MOB_DEATH_IMG[vs[Math.floor(Math.random()*vs.length)]]; // a monster may have 2 more deaths, picked at random (looks only, so Math.random, not the game's dice)
    if(m.def.end){run.malStage=4;malCands(m).forEach((o,j)=>{const F=m.mf||{},d=F.dr&&F.dr[j],C=!d&&F.p2>=0&&malCandAt(m,F,o,j);if(o.up)fxo.push({k:'candback',o:o,x:d?d.x:C?C.x:m.x,y:d?d.y+10:C?C.y-C.h+10:m.y,t:-j*0.07,life:1.1,z:zoneId})});if(m.mf&&m.mf.o)m.mf.o.forEach(o=>burst(o.x,o.y-o.h,'#ff8a3c',10,true))} // his fires and candles go out with him
    if(m.def.end)fxo.push({k:'dim',x:m.x,y:m.y,t:0,life:2.6}); // Malrec: the room dims as he falls (owner, Nov 28)
    fxo.push({k:'flip',D:D,x:m.x,y:m.y+1-(m.def.float?6:0),dir:m.dir,iw:img.w,sr:m.def.shadow||sr,sy:m.y,fl:!!m.def.float,lie:m.def.float?0:'floor',t:0,life:D.stay?Infinity:deathLife(D),stay:D.stay,type:m.type,z:zoneId});return} // stay: Malrec's empty robes lie there through the finale (owner, Nov 30) until you leave or he is back // a family death drawn as frames (rats, beetles, boar, wisp, cultists); a floating wisp dies where it hovers
  // The Prior and the Bellringer, killed for good in the finale: they leave the way they left at half health (sinking
  // into his water, melting into the dark) rather than the plain sink.
  const V=MOB_DEATH_IMG[m.def.img+'_death']||MOB_DEATH_IMG[m.def.img+'_vanish'];if(V){ // _death: the Prior's own (his empty robe left on the ground, PB8)
    sfxVanish(m);if(!m.def.grasp)soon.push({t:VANISH.toll,f:()=>sfxToll(m)}); // sound: the same leaving, and the bell as his clapper hits the floor
    fxo.push({k:'flip',D:V,x:m.x,y:m.y+1,dir:b8Dir(m),iw:img.w,sr:sr,sy:m.y,fl:true,lie:MOB_DEATH_IMG[m.def.img+'_death']?(m.def.img==='bellringer'?'up':'floor'):0,t:0,life:V.stay?Infinity:deathLife(V),stay:V.stay,type:m.type,z:zoneId});return}
  if(m.def.float)return;
  if(m.def.img==='dead'){fxo.push({k:'hands',img:img,x:m.x,y:m.y+1,dir:m.dir,sr:sr,t:0,life:HANDS_LIFE,d:0});return}
  fxo.push({k:'fall',img:img,x:m.x,y:m.y+1,dir:m.dir,sr:sr,t:0,life:1.1});fxBits(m.x,m.y-1,['#6e6458','#8a7f70','#5a5248'],8,16,4,0.9)}

// Shambling corpse: skeletal hands pull it under (owner idea #8; in the game since v0.238, the ?hands draft flag is gone).
// Purely visual. The ground it goes into opens as a near-black hole (owner, v0.237 notes: darker, so it reads as pulled
// into the ground, not just sinking).
// Beats (share of HANDS_LIFE): three bony hands punch up out of the dirt at its feet one after another (0-0.3), the two
// at the legs hook their fingers over the shins and the body jolts (0.3-0.4), then hands and body go under together, cut
// at the ground line like the sink (0.4-0.88), and the dug-up dirt fades (to 1).
const HANDS_LIFE=1.3;
// Hands as pixel grids (w bone, k outline), bottom row at the ground. Open: reaching up, two finger bones and a thumb.
// Grab: palm against the side of the shin, two finger bones across it (the leg shows between them), tips to the right
// (mirrored for the other side).
const HAND_OPEN=['.k.k..','kwkwk.','kwkwkk','kwwwwk','.kwwk.','.kwk..','.kwk..'];
const HAND_GRAB=['kwwwk','kw...','kwwwk','kwk..','kwk..','kwk..'];
const HAND_SMALL=['.k.k.','kwkwk','kwwwk','.kwk.','.kwk.']; // the third, in front between the legs: smaller, so the two at the legs read first
const HAND_COL={w:'#cfc8b2',k:'#0b0a0f'};
function handPix(G,x,y,flip,cut){const h=G.length,w=G[0].length; // x,y = bottom-left on the ground; pixels at or below cut stay hidden
  for(let r=0;r<h;r++){const py=y-h+r;if(py>=cut)continue;const row=G[r];
    for(let c=0;c<w;c++){const ch=row[flip?w-1-c:c];if(ch==='.')continue;lx.fillStyle=HAND_COL[ch];lx.fillRect(x+c,py,1,1)}}}
// Where each hand comes up, in the corpse picture's columns (16x20, faces right; shins at columns 4-5 and 10-11): the left
// one's palm on the left leg's outer side, the right one's on the right leg's, the third in front between the legs.
const HAND_SPOTS=[{c:2,flip:false,at:0,grab:1},{c:9,flip:true,at:0.07,grab:1},{c:6,flip:false,at:0.14,grab:0,front:2}];
function handsSpots(f){const im=f.img,x0=Math.round(f.x)-(im.w>>1),R=f.dir<0;
  return HAND_SPOTS.map(s=>Object.assign({},s,{flip:s.flip!==R,X:gw=>R?x0+im.w-s.c-gw:x0+s.c}))}
function handsTick(f){const p=f.t/f.life;handsSpots(f).forEach((s,i)=>{const b=1<<i; // a puff of dirt as each hand breaks the ground, and as the body goes under
  if(p>=s.at&&!(f.d&b)){f.d|=b;fxBits(s.X(6)+3,f.y+(s.front||0)-1,['#4a3e32','#5a4a3a','#2e261e'],5,14,14,0.8)}});
  if(p>=0.8&&!(f.d&8)){f.d|=8;fxBits(f.x,f.y-1,['#4a3e32','#5a4a3a','#6e6458'],8,18,8,0.9)}}
// The hole it is pulled into: a near-black pit on the ground in 3/4 view (rows from the ground line: [offset, width]),
// wider in the middle, a very dark brown edge pixel each end and a lip of dug-up dirt along its front. It opens out from
// the middle over ~0.15 s as the hands grab; the body (cut at the ground line) covers its back half, so the black shows
// between the legs and in front of the feet while it goes down.
const HOLE_ROWS=[[-2,8],[-1,12],[0,14],[1,10]],HOLE_COL={core:'#060504',edge:'#1a120c',dirt:'#4a3e32',lip:'#5e4e3c'};
function handsHole(cx,gy,o){
  HOLE_ROWS.forEach(([dy,w])=>{const n=Math.round(w*o);if(n<2)return;const x=cx-(n>>1);
    lx.fillStyle=HOLE_COL.core;lx.fillRect(x,gy+dy,n,1);lx.fillStyle=HOLE_COL.edge;lx.fillRect(x,gy+dy,1,1);lx.fillRect(x+n-1,gy+dy,1,1)});
  const n=Math.round(8*o);if(n>=2){lx.fillStyle=HOLE_COL.lip;lx.fillRect(cx-(n>>1),gy+2,n,1);lx.fillStyle=HOLE_COL.dirt;lx.fillRect(cx-(n>>1)-1,gy+2,1,1);lx.fillRect(cx-(n>>1)+n,gy+2,1,1)}}
function handsDraw(f){const p=f.t/f.life,im=f.img,gy=Math.round(f.y),spots=handsSpots(f);
  const q=p<0.4?0:Math.min(1,(p-0.4)/0.48),sink=Math.round(im.h*q*q*(3-2*q))+(p>=0.3&&p<0.4?1:0); // eased: slow tug, then down it goes; the jolt as they grab
  const shk=p>=0.3&&p<0.6?(Math.floor(f.t*30)%2?1:-1)*(p<0.36||p>0.4?1:0):0,fade=p>0.88?Math.max(0,1-(p-0.88)/0.12):1;
  lx.globalAlpha=fade;shadow(f.x,f.y-1,f.sr);
  spots.forEach(s=>{const hx=s.X(5)+(s.front?0:shk),g=gy+(s.front||0)-1;lx.fillStyle=HOLE_COL.core;lx.fillRect(hx,g,5,1);lx.fillStyle=HOLE_COL.dirt;lx.fillRect(hx-1,g,1,1);lx.fillRect(hx+5,g,1,1)}); // the holes they dug up through
  if(p>=0.3)handsHole(Math.round(f.x),gy,Math.min(1,(p-0.3)/0.12)); // once they grab, the ground under it opens
  lx.globalAlpha=1;
  const grab=p>=0.3,over=s=>s.front||(s.grab&&grab); // reaching, the leg hands sit behind the shins; once they grab, their fingers wrap over the front
  const hand=s=>{const u=Math.min(1,Math.max(0,(p-s.at)/0.16)),g=s.front||0;if(u<=0)return;
    const G=s.front?HAND_SMALL:grab&&s.grab?HAND_GRAB:HAND_OPEN,rise=Math.round(G.length*(1-(1-u)*(1-u)));
    handPix(G,s.X(G[0].length)+(s.front?0:shk),gy+g+G.length-rise+sink,s.flip,gy+g)};
  spots.forEach(s=>{if(!over(s))hand(s)});
  const h=im.h-sink,dx=Math.round(f.x)-(im.w>>1)+shk;if(h>0)lx.drawImage(f.dir<0?im.f:im.c,0,0,im.w,h,dx,gy-h,im.w,h);
  spots.forEach(s=>{if(over(s))hand(s)})}

// ---------- Dungeon 1 boss moves (v0.194, owner OK'd draft 1) ----------
// The Prior wailing and sinking into his water, the Bellringer's last toll and melt into the dark, and both coming back in
// Malrec's finale: frame animations (BOSS_FX in sprites.js) played where the boss stands. Returns how long a coming-back
// takes until the boss is solid (the rule keeps him still and hidden that long, in the sim too).
function animBoss(m,key){const D=MOB_DEATH_IMG[key];if(!D)return 0;const life=D.t.reduce((a,b)=>a+b,0);
  if(!logMute)fxo.push({k:'flip',D:D,x:m.x,y:m.y+1,dir:b8Dir(m),iw:(IMG[m.def.img]||{}).w,t:0,life:life});
  return key.indexOf('return')>0?life-D.t[D.t.length-1]:life}
// Candle Wake: gold motes cross from Malrec's caged flame to the candle, then its flame stretches up and flares white-gold
// (the wisp tears free of it at the end, world.js candleWake). Drawn over the lighting, like a spell.
function wakeFx(m,x,y){if(logMute)return;sfxMove('candle_wake',{x:x,y:y});fxo.push({k:'wake',m:m,x:x,y:y-1,t:0,life:WAKE.form+0.05})}
// A wisp that reaches him: shrinks into his chest.
function wispSink(w,L){if(logMute)return;fxo.push({k:'sink',L:L,x:w.x,y:w.y-10,t:0,life:0.22})}
function wakeDraw(f){if(malrecWakeDraw(f))return;const p=f.t/f.life, // Malrec's own timing (js/malrec.js)
  m=f.m,sx=m.x+(m.dir<0?-9:9),sy=m.y-27;
  if(p<0.5){const u0=p/0.5;for(let j=0;j<3;j++){const u=u0-j*0.12;if(u<0||u>1)continue;
    lx.fillStyle=j%2?'#fff0b0':'#ffd070';lx.fillRect(Math.round(sx+(f.x-sx)*u),Math.round(sy+(f.y-6-sy)*u-Math.sin(u*3.1)*10),1,1)}
    lx.fillStyle='#ffd070';lx.fillRect(Math.round(sx),Math.round(sy)-1,1,1)}
  else{const q=(p-0.5)/0.5,n=Math.max(2,Math.round(2+q*6)),X=Math.round(f.x),Y=Math.round(f.y);
    for(let i=0;i<n;i++){lx.fillStyle=q>0.5&&i<n-1?'#fff6d8':(i<n/2?'#fff0b0':'#ffd070');lx.fillRect(X,Y-i,1,1);
      if(n>3&&i>0&&i<n-1){lx.fillStyle='#ffd070';lx.fillRect(X-1,Y-i,1,1);lx.fillRect(X+1,Y-i,1,1)}}}}
function sinkDraw(f){const p=f.t/f.life,L=f.L,x=Math.round(f.x+(L.x-f.x)*p),y=Math.round(f.y+(L.y-14-f.y)*p),r=Math.max(0,Math.round(2*(1-p)));
  lx.fillStyle='#ffd070';lx.fillRect(x-r,y-r,r*2+1,r*2+1);lx.fillStyle='#fff6d8';lx.fillRect(x,y,1,1)}

// ---------- Skeleton death: falls into a pile of bones, the skull drops on top (v0.105, first unique death) ----------
// The body caves in (squashes toward its feet in about 0.12 s) while its bones spill out and land in a little mound;
// the skull hangs in the air a beat, then drops onto the pile, bounces once and settles. The pile lies there about
// 3 s, then fades. def.deathHead = [x, y, w, h, source width]: where the skull is in the sprite's grid.
function boneCollapse(m,img){const H=m.def.deathHead||[3,0,9,7,16],sc=img.w/H[4],big=sc>1.5;
  const gy=m.y,pc=[],n=big?11:7;
  for(let i=0;i<n;i++){const tx=m.x+fr(-6,6)*(big?1.6:1)*(0.4+0.6*Math.abs(Math.sin(i*1.7))),y0=m.y-fr(img.h*0.2,img.h*0.65),t0=fr(0.03,0.12);
    pc.push({x:m.x+fr(-3,3)*(big?2:1),y:y0,tx:tx,gy:gy-Math.max(0,(big?5:3.5)-Math.abs(tx-m.x)*0.6)-fr(0,1),lie:fr(-0.45,0.45)+(Math.random()<0.5?0:Math.PI),vx:0,vy:fr(-20,0),t0:t0,ang:fr(0,6.3),va:fr(-16,16),len:big?fr(4,8):fr(3,6),down:false})}
  pc.forEach(p=>{p.vx=(p.tx-p.x)/0.24});
  fxo.push({k:'bones',img:img,x:m.x,y:m.y+1,dir:m.dir,H:H,sc:sc,pc:pc,gy:gy,t:0,life:3.4,
    sk:{x:m.x+(H[0]+H[2]/2-H[4]/2)*sc*m.dir,y:m.y+1-img.h+H[1]*sc,vy:0,vx:fr(-6,6),rest:gy-3-(big?3:0),bounced:0,ang:0,landed:0},puffed:0})}
function bonesTick(f,dt){const g=320;
  f.pc.forEach(p=>{if(f.t<p.t0||p.down)return;p.vy+=g*dt;p.x+=p.vx*dt;p.y+=p.vy*dt;p.ang+=p.va*dt;
    if(p.y>=p.gy){p.y=p.gy;p.down=true;p.ang=p.lie}}); // lands and lies still, roughly flat (a bone standing upright reads as a stick)
  if(!f.puffed&&f.t>0.2){f.puffed=1;fxBits(f.x,f.gy-1,['#6e6458','#8a7f70','#5a5248'],8,18,4,0.9)}
  const s=f.sk;if(f.t<0.24){s.y+=Math.sin(f.t*40)*0.08;return} // the skull hangs a beat while the body caves in under it
  if(s.landed)return;s.vy+=g*dt;s.y+=s.vy*dt;s.x+=s.vx*dt;s.ang+=s.vx*dt*0.15;
  if(s.y>=s.rest){s.y=s.rest;if(!s.bounced){s.bounced=1;s.vy*=-0.32;s.vx*=0.5;fxBits(s.x,s.rest+2,['#8a7f70','#cfc6ae'],4,10,3,0.6)}else{s.landed=1;s.vy=0;s.ang=0}}} // settles upright: a skull left at an odd angle smears its pixels (deaths pass, Nov 28)
function bonesDraw(f){const im=f.img,dirIm=f.dir<0?im.f:im.c,H=f.H,sc=f.sc,fade=f.t>f.life-0.5?(f.life-f.t)/0.5:1;
  // The body below the skull caving in.
  if(f.t<0.14){const p=f.t/0.14,top=Math.round((H[1]+H[3])*sc),bh=im.h-top,h=Math.max(1,Math.round(bh*(1-p*0.8)));
    lx.globalAlpha=1-p*0.6;lx.drawImage(dirIm,0,top,im.w,bh,Math.round(f.x)-(im.w>>1),Math.round(f.y)-h,im.w,h);lx.globalAlpha=1}
  // The bones, falling and then lying in their pile.
  f.pc.forEach(p=>{if(f.t>=p.t0)drawBone(p.x,p.y,p.ang,p.len,fade)});
  // The skull, cut from the sprite itself so it's the same face (and the King keeps his crown).
  const s=f.sk,sw=Math.round(H[2]*sc),sh=Math.round(H[3]*sc),sx=f.dir<0?im.w-Math.round((H[0]+H[2])*sc):Math.round(H[0]*sc);
  lx.globalAlpha=fade;lx.save();lx.translate(Math.round(s.x),Math.round(s.y)+(sh>>1));lx.rotate(Math.round(s.ang/0.35)*0.35);
  lx.drawImage(dirIm,sx,Math.round(H[1]*sc),sw,sh,-(sw>>1),-(sh>>1),sw,sh);lx.restore();lx.globalAlpha=1}

// Where to draw a mob this frame: its swing lunge, with a tiny lean back just before. (Hit reactions wait for weapon
// animations, owner Nov 27.)
// Which attack frame to draw (MOB_POSES in sprites.js), or null for the normal sprite: the wind-up in the moment
// before the hit lands (m.atk counts down to it), then smear, hit (held) and recover after it.
// Cast poses (v0.147, owner OK'd draft 1): while a cast bar fills the caster holds its pose and the glow builds a step at a
// time; when the spell goes off (castPlay) the release frames play once. Instant moves (chant, flare, Ember Brand) play
// their whole move through castPlay. Looks only.
function castKind(c){return c.heal?'heal':c.grasp?'grasp':c.toll?'toll':c.bone?null:'bolt'}
function castPlay(m,kind){if(logMute)return;const C=MOB_CAST_IMG[m.def.img];if(C&&C[kind]){m.cpK=kind;m.cpAt=time;if(kind==='bolt'&&m.def.cast){const b=BOLT_SFX[m.def.cast.name];if(b)sfxMove(b,m,BOLT_PITCH[m.type])} // sound: the bolt as it fires
    if(kind==='heal')sfxMove('mob_mend',m,HEAL_PITCH[m.type]); // sound: the heal landing
    if(kind==='wake'&&m.mirror)sfxMove('candle_wake',m); // a guest isn't told which candle, so it comes from him
    if(kind==='squeal'){if(m.type==='gnaw')sfxMove('gnaw_squeal',m);else if(m.type==='bride'){sfxMove('bride_wail',m);sfxMove('dead_rise',m)}} // sound: his shriek; her scream, and the ground breaking open as her dead come up
    if(net.state==='on'&&!m.mirror)netTell(m,kind)}} // multiplayer host: guests near it see the move too
function castFrame(m){const C=MOB_CAST_IMG[m.def.img];if(!C)return null;
  if(m.casting){const k=castKind(m.casting),A=k&&C[k];if(!A||!A.h.length)return null;m.cpK=null;
    return A.h[Math.min(A.h.length-1,Math.floor(m.casting.t/m.casting.dur*A.h.length))]}
  if(m.cpK){const A=C[m.cpK];let e=time-m.cpAt;for(let i=0;i<A.r.length;i++){if(e<A.rt[i])return A.r[i];e-=A.rt[i]}m.cpK=null}
  return null}
// Enemy attack timing pass (owner, Nov 29: "do the same thing for enemies, winding up definitely feels good"): like the
// player's ATK_T, a long wind-up, a fast snap to the strike and only a short beat on the hit (0.06-0.08 s). Each attack
// plays 15-25% longer than before, nearly all of it in the wind-up: big and heavy enemies most (+22%), wolves, cultists and
// big rats a middle amount (+15%), small fast critters barely (+5%). [wind-up, smear, hit, recover] in seconds, from the
// old MOB_POSES t. Looks only: the wind-up just starts earlier in the same 2 s countdown (m.atk) and the hit still lands
// on the same tick, so damage, timing and the sim are untouched. Your hurt number waits for the strike frame (the smear's
// length, mobHurtWait). The Weeping Bride is the one exception (owner, Dec 16): claws out and swipe in one fast motion. ?eatkt=0 shows the old timing.
const EATKT=!/[?&]eatkt=0\b/.test(location.search);
const EATK_T={boss1:[0.81,0.05,0.08,0.16],malrec:[0.63,0.2,0.08,0.22],prior:[0.47,0.11,0.12,0.34],bellringer:[0.52,0.05,0.1,0.38],
  gnaw:[0.54,0.05,0.08,0.12],greyfang:[0.62,0.06,0.16,0.16],oldscar:[0.33,0.05,0.08,0.11],skel:[0.48,0.05,0.08,0.11],boar:[0.37,0.05,0.08,0.12],ironshell:[0.58,0.05,0.08,0.14],bride:[0.16,0.08,0.08,0.12],dead:[0.54,0.05,0.08,0.14], // heavy
  wolf:[0.31,0.05,0.07,0.11],zealot:[0.39,0.05,0.07,0.13],ashcaller:[0.33,0.05,0.07,0.12],chanter:[0.39,0.05,0.07,0.13],deacon:[0.42,0.05,0.1,0.07],mender:[0.35,0.05,0.07,0.12],
  summoner:[0.33,0.05,0.07,0.12],acolyte:[0.39,0.05,0.07,0.13],brat:[0.51,0.05,0.07,0.12],palerat:[0.51,0.05,0.07,0.12], // mid
  rat:[0.24,0.05,0.06,0.1],crat:[0.24,0.05,0.06,0.1],trat:[0.24,0.05,0.06,0.1],beetle:[0.27,0.05,0.06,0.11],wisp:[0.27,0.05,0.06,0.11],gwisp:[0.29,0.05,0.06,0.12]}; // small
// Greyfang love pass (Art, v0.270; owner: the bite looked too fast, the rear-up barely read): legs down, a coil, a gape you
// can see coming (wind2, the last GF_TELL of the wind-up), a low lunge and the jaws held shut on your face a beat. ?gfslow
// plays a slightly slower take of his bite only, for comparison. Looks only, like the rest of EATK_T.
const GF_SLOW=/[?&]gfslow\b/.test(location.search)?[0.78,0.08,0.22,0.2]:null,GF_TELL=0.45; // a mob's own MOB_POSES tell overrides it (Malrec 0.75: quick lift, long overhead hold)
function mobT(img){return EATKT&&(img==='greyfang'&&GF_SLOW||EATK_T[img])||MOB_POSES[img].t}
// How long the number for a melee hit you (or your pet) just took waits: the smear's length when the swing started this
// very tick, so it pops on the strike frame. Guests get it too (their copy plays the same swing on 'mh').
function mobHurtWait(m){return m&&m.swAt===time&&m.swT>0?(m.swWait||0):0}
function poseFrame(m){m.pfL=0;const cf=castFrame(m);if(cf)return cf;const P=MOB_POSE_IMG[m.def.img];if(!P||m.casting)return null;const t=mobT(m.def.img);
  if(m.swT>0&&m.rendAt!=null){m.pfL=1;const R=MOB_REND_IMG[m.def.img];let e=time-m.rendAt;for(let i=0;i<R.f.length;i++){if(e<R.t[i])return R.f[i];e-=R.t[i]}return R.f[R.f.length-1]}
  if(m.swT>0){const e=(m.swDur||0)-m.swT;if(e<t[1]){m.pfL=0.5;return P.smear0&&e<t[1]/2?P.smear0:P.smear} /* smear0: a first strike picture for half the smear (Malrec round 4: the strike cracked down too fast) */if(e<t[1]+t[2]){m.pfL=1;return P.hit}m.pfL=0.35;return P.rec}
  if(m.def.charge&&m.wind>0)return P.wind; // the boar lowering its head before a charge shows its head-down frame
  if(m.near>0&&m.atk>0&&m.atk<t[0]&&m.aimX!==undefined)return P.wind2&&m.atk<t[0]*(MOB_POSES[m.def.img].tell||GF_TELL)?P.wind2:P.wind; // wind2: a second wind-up frame (the tell) for its last part // no gleam on physical attacks (owner, Nov 28): glow is for casters
  return null}
// The lunge (Art, v0.225): enemies stand a few pixels off you (def.reach), so their attack frames slide forward def.lunge
// pixels toward you, the hit frame landing on your body: half way on the smear, all the way on the hit, a little on the
// way back. Call right after poseFrame (it sets m.pfL). Looks only, from tools/mob_reach.py.
function poseLunge(m){const L=(m.def.lunge||0)*(m.pfL||0);return{dx:Math.round((m.swx||0)*L),dy:Math.round((m.swy||0)*L*0.7)}}
function mobAnim(m){let dx=0,dy=0;if(MOB_POSES[m.def.img])return{dx:0,dy:0}; // drawn frames move the body themselves
  const img=IMG[m.def.img],L=m.def.lunge||Math.min(6,Math.max(3,Math.round(((img&&img.w)||14)*0.18)));
  if(m.near>0&&m.atk>0&&m.atk<0.3&&m.aimX!==undefined){const k=(0.3-m.atk)/0.3,ax=m.aimX-m.x,ay=m.aimY-m.y,d=Math.hypot(ax,ay)||1;dx-=ax/d*k;dy-=ay/d*k} // the wind-up: leans back a pixel
  if(m.swT>0){const p=1-m.swT/(m.swDur||SWING),o=p<0.25?p/0.25:1-(p-0.25)/0.75;dx+=m.swx*L*o;dy+=m.swy*L*o*0.7}
  return{dx:Math.round(dx),dy:Math.round(dy)}}

// ---------- The Skeleton King's Bone Throw (v0.102, owner picked it over a wailing skull and a crown bolt) ----------
// Same rules as the old Shadow Bolt: a 2 s cast, stun or fear breaks it, out of range it falls short. During the cast he
// lifts a thigh bone over his head; just before the cast ends he throws it, so it lands the moment the hit does.
function boneLaunch(m){m.casting.thrown=1;if(logMute)return;sfxMove('bone_fly',m);const img=IMG[m.def.img],h=(img&&img.h)||30;
  const P=m.casting.foe||player,slow=m.aslow>0&&m.slowCast?(m.aslowX||1.6):1,far=dist(m,P)>BOLT.range; // foe: thrown at another player (multiplayer)
  let tx=P.x,ty=P.y-8;if(far){const d=dist(m,P)||1;tx=m.x+(P.x-m.x)/d*BOLT.range;ty=m.y+(P.y-m.y)/d*BOLT.range} // out of range: it drops short
  const H=KING2&&m.def.img==='boss1'?k8Hand(m,(m._b8&&m._b8.d)||'s',k8Off(m)?'h':''):null; // his own rib, from the hand that holds it
  fxo.push({k:'bone',rib:!!H,m:m,x0:H?H.x:m.x+mobFaceX(m)*4,y0:H?H.y:m.y-h-4,tx:tx,ty:ty,home:!far,t:0,life:BONE_FLIGHT*slow,spin:m.dir,out:null})}
// The hit lands (world.js tells us how it went): 'hit', 'dodge' or 'miss'.
function boneLand(m,out){const b=fxo.find(f=>f.k==='bone'&&f.m===m&&!f.out);if(b)b.out=out}
// Draw a bone at any angle, chunky enough to read on a phone: a dark outline, a 2-pixel cream shaft, and two knobs at
// each end (the dog-bone shape is what makes it read as a bone at a glance). Placed on whole pixels so it stays crisp.
function drawBone(x,y,ang,len,a){const c=Math.cos(ang),s=Math.sin(ang),px=-s,py=c,hl=len/2;lx.globalAlpha=a==null?1:a;
  const dot=(X,Y,n,col)=>{lx.fillStyle=col;lx.fillRect(Math.round(X)-(n>>1),Math.round(Y)-(n>>1),n,n)};
  const big=len>=8,kn=big?1.6:1;
  if(!big){ // small bone: a cream line with a shadow pixel under it and a knob at each end, so it stays light
    for(let i=-hl;i<=hl;i+=0.5)dot(x+c*i,y+s*i+1,1,'#1c1820');
    for(let i=-hl;i<=hl;i+=0.5)dot(x+c*i,y+s*i,1,'#e4dccb');
    [-1,1].forEach(e=>{dot(x+c*hl*e+px*0.6,y+s*hl*e+py*0.6,1,'#f6f0dc');dot(x+c*hl*e-px*0.6,y+s*hl*e-py*0.6,1,'#bdb39c')});lx.globalAlpha=1;return}
  for(let pass=0;pass<2;pass++){const n=pass?2:4,col=pass?'#e8e0c8':'#1c1820';
    for(let i=-hl;i<=hl;i+=0.5)dot(x+c*i,y+s*i,n,col);
    if(big)[-1,1].forEach(e=>{const ex=x+c*hl*e,ey=y+s*hl*e;dot(ex+px*kn,ey+py*kn,n,pass?'#f6f0dc':col);dot(ex-px*kn,ey-py*kn,n,pass?'#f6f0dc':col)})}
  if(big){lx.fillStyle='#a89e86';for(let i=-hl+2;i<=hl-2;i+=1)lx.fillRect(Math.round(x+c*i+px*0.7),Math.round(y+s*i+py*0.7),1,1)} // shade on the lower edge
  lx.globalAlpha=1}
// A soft grave-light glow (added on top, so it brightens the dark crypt instead of painting over it).
function boneGlow(x,y,r,a){lx.globalCompositeOperation='lighter';lx.globalAlpha=a;lx.fillStyle='#6a4a9a';lx.beginPath();lx.arc(Math.round(x),Math.round(y),r,0,7);lx.fill();
  lx.globalAlpha=a*1.4;lx.beginPath();lx.arc(Math.round(x),Math.round(y),r*0.5,0,7);lx.fill();lx.globalAlpha=1;lx.globalCompositeOperation='source-over'}

// ---------- Greyfang's Howl (v0.110; owner: a drawn lean-back pose, not a turned sprite, and he keeps running) ----------
// Looks only: the howl already calls his pack from 260 away (combat.js), and he never slows down. For about a second he
// shows his howl frame (head thrown back, muzzle up, mouth open; his legs keep their walk) while three short sound lines
// pulse from his jaws like a Pokemon cry.
const HOWL={time:1.0,pulse:0.22,col:'#e8f4ff',mouth:[35,1]}; // mouth = his nose tip in the howl frame's grid
// Old Gnawbone's rats clawing out of a wall hole (v0.155, owner picked A): the dirt round the hole cracks and sprays out
// as the rat scrabbles free. Looks only.
// v0.157 (owner: the rats looked like they came out of the wall itself, not the hole as drafted): the rat starts inside the
// hole's dark mouth, seen only through it, pokes its snout out and scrabbles down onto the floor, sliding to where it
// really is over EMERGE seconds. Looks only: the rat's real spot, timing and chase never change (sims stay the same).
function animEmerge(r,h){if(logMute||h.mx===undefined)return;r.emerge={t:time,h:h}}
// Draws an emerging rat, or sets up the shift for its last phase. Returns 1 if it drew the rat itself, 2 if it shifted the
// canvas (the caller draws the rat as usual, then restores), 0 when the climb is over.
// 1) Head-on (facing you), seen only through the hole's dark mouth, it climbs down until its head reaches the floor line.
// 2) Still head-on, it comes out of the hole onto the floor (anything above the floor line outside the mouth stays hidden).
// 3) It turns sideways (its normal look) and slides from the foot of the hole to where it really is.
function emergeDraw(m){const e=m.emerge,h=e.h,t=time-e.t,c=HOLE_CLIMB;if(m.dead||t>=c.climb+c.down+c.turn){m.emerge=null;return 0}
  const cx=h.mx+h.mw/2,fb=h.f+7; // where its feet end up: just out from the foot of the wall
  if(t<c.climb+c.down){const im=IMG.tratfront,fr=Math.floor(t/0.09)%2?im.steps[0]:im;
    const y=t<c.climb?h.my+3+(h.f-h.my-3)*(t/c.climb):h.f+(fb-h.f)*((t-c.climb)/c.down); // y = the bottom of its sprite
    lx.save();lx.beginPath();lx.rect(h.mx,h.my,h.mw,h.f+1-h.my);lx.rect(h.mx-20,h.f+1,h.mw+40,40);lx.clip();
    lx.drawImage(fr.c,Math.round(cx-im.w/2),Math.round(y-im.h));lx.restore();return 1}
  const k=(t-c.climb-c.down)/c.turn,q=k*k*(3-2*k);lx.save();lx.translate(Math.round((cx-m.x)*(1-q)),Math.round((fb-m.y)*(1-q)));return 2}
function animHowl(m){if(logMute)return;sfxMove('gf_howl',m);m.howlT=HOWL.time;fxo.push({k:'howl',m:m,t:0,life:HOWL.time+0.1})}
// His howl picture right now, or null for his normal one (a short beat before and after so the head snaps up and down).
function howlFrame(m){if(!(m.howlT>0.06&&m.howlT<HOWL.time-0.06))return null;return IMG[m.def.img+'howl']||null}
function howlTick(f,dt){}
// Three short lines fanning out from his raised jaws, each pulse sliding out and fading.
function howlDraw(f){const m=f.m;if(m.dead||!howlFrame(m))return;const im=IMG[m.def.img+'howl'],an=mobAnim(m),e=HOWL.time-m.howlT;
  const ox=m.x+an.dx+m.dir*(HOWL.mouth[0]+0.5-(im.w>>1)),oy=m.y+1+an.dy-im.h+HOWL.mouth[1],q=(e%HOWL.pulse)/HOWL.pulse;lx.fillStyle=HOWL.col;
  [-1.35,-0.85,-0.35].forEach(a0=>{const a=m.dir>0?a0:Math.PI-a0,c=Math.cos(a),s=Math.sin(a),r0=3+q*4;lx.globalAlpha=1-q;
    for(let i=0;i<3;i++)lx.fillRect(Math.round(ox+c*(r0+i)),Math.round(oy+s*(r0+i)),1,1)});
  lx.globalAlpha=1}

// Every frame (from update): move the animations along and drop the finished ones.
function fxTick(dt){
  if(!logMute){whistleIdle(dt);if(net.state==='on')peerNotes(dt)}
  for(let i=0;i<mobs.length;i++){const m=mobs[i];if(m.swT>0)m.swT-=dt;if(m.near>0)m.near-=dt;if(m.howlT>0)m.howlT-=dt;if(m.def.charge)boarHooves(m,dt)}
  [pet,pet2].forEach(q=>{if(q&&q.swT>0)q.swT-=dt});peers.forEach(r=>(r.pets||[]).forEach(q=>{if(q.swT>0)q.swT-=dt}));
  finFxTick(dt); // Malrec's finale: the souls and the watching eye (js/malrec_finale.js)
  if(moveHeld.length)moveFree();
  for(let i=fxo.length-1;i>=0;i--){const f=fxo[i];f.t+=dt;
    if(f.k==='bone'){if(f.home){f.tx=player.x;f.ty=player.y-8}const p=Math.min(1,f.t/f.life),bx=f.x0+(f.tx-f.x0)*p,by=f.y0+(f.ty-f.y0)*p-Math.sin(Math.PI*p)*14;
      if(Math.random()<0.8*fk)parts.push({x:bx+fr(-1,1),y:by+fr(-1,1),vx:fr(-4,4),vy:fr(-6,2),t:0,life:fr(0.25,0.5),col:Math.random()<0.35?'#9a7cc8':'#cfc6ae'}); // bone dust and a thread of grave-light
      if(f.t>=f.life){fxo.splice(i,1);boneEnd(f,bx,by);continue}}
    else if(f.k==='bones')bonesTick(f,dt);
    else if(f.k==='kingend')kingEndTick(f);
    else if(f.k==='king8')k8DeathTick(f);
    else if(f.k==='hands')handsTick(f);
    else if(f.k==='howl')howlTick(f,dt);
    else if(f.k==='sbolt')boltTick(f);
    else if(f.k==='frag'){if(f.y<f.gy)f.ang+=f.va*dt;f.vy+=160*dt;f.x+=f.vx*dt;f.y+=f.vy*dt;if(f.y>f.gy){f.y=f.gy;f.vy*=-0.35;f.vx*=0.5}}
    if(f.stay&&(zoneId!==f.z||mobs.some(o=>o.type===f.type&&!o.dead)))f.t=f.life; // a body that stays goes once you leave the area or it stands again
    if(f.k==='flip'&&f.lie==='up'){const down=f.t>=f.D.t.reduce((a,b)=>a+b,0)-f.D.t[f.D.t.length-1];if(down!==!!f.solid&&f.t<f.life&&zoneId===f.z)bellSolid(f,down)}
    if(f.t>=f.life){if(f.solid&&zoneId===f.z)bellSolid(f,false);fxo.splice(i,1)}}}
// The fallen bell is solid once it's down (MALREC12 follow-up, owner Dec 19 22:31): the cells of the area's collision grid
// under the foot of its last picture (the lowest BELL_FOOT rows: you can still walk behind its top, like any tall prop,
// HB2 "the outline, up a little") are made solid, and given back when it goes (you leave, or the fight resets).
// Players, pets and monsters all stop at it and slide round it (blocked(), js/map.js). Looks-side only: the sim never sees
// deaths drawn, so the baseline doesn't move.
const BELL_FOOT=7;
function bellSolid(f,on){const H=map.hit;if(!H)return;
  if(!on){if(f.solid)f.solid.forEach(([k,v])=>H[k]=v);f.solid=null;return}
  const P=f.D.f[f.D.f.length-1],im=P.im;let d;try{d=(im.c.getContext('2d')).getImageData(0,0,im.w,im.h).data}catch(e){return}
  const dx=Math.round(f.x)-P.ax,dy=Math.round(f.y)-im.h+(P.by||0),C=map.hitCell||HIT_CELL,seen=new Set(),out=[];
  for(let j=Math.max(0,im.h-1-(P.by||0)-BELL_FOOT);j<=im.h-1-(P.by||0);j++)for(let i=0;i<im.w;i++){if(d[(j*im.w+i)*4+3]<128)continue;
    const k=Math.floor((dy+j)/C)*map.hitW+Math.floor((dx+i)/C);if(k<0||k>=H.length||seen.has(k))continue;seen.add(k);out.push([k,H[k]]);H[k]=1}
  f.solid=out}
// Where the bone ends up. Hit: it cracks apart on you. Dodged: it glances off and tumbles away. Short or broken off: it
// clatters to the ground and lies there a moment.
function boneEnd(f,x,y){sfxMove('bone_hit',{x:x,y:y}); // sound: it cracks and splinters where it lands
  const frag=(n,sp,up)=>{for(let k=0;k<n;k++)fxo.push({k:'frag',x:x,y:y,vx:fr(-1,1)*sp,vy:-fr(up*0.5,up),gy:(f.out==='hit'?player.y:y+8)+fr(-2,3),ang:fr(0,6.3),va:fr(-14,14),len:k?3:5,t:0,life:fr(0.9,1.4)})};
  if(f.out==='hit'){fxBits(x,y,['#f6f0dc','#e8e0c8','#bdb49c','#9a7cc8'],14,34,10);frag(3,40,50)}
  else if(f.out==='dodge'){fxo.push({k:'frag',rib:f.rib,x:x,y:y,vx:(x-f.x0>0?1:-1)*50,vy:-60,gy:y+10,ang:0,va:18,len:12,t:0,life:1.2});fxBits(x,y,['#cfc6ae'],5,18,4)}
  else{fxo.push({k:'frag',rib:f.rib,x:x,y:y,vx:f.spin*14,vy:-30,gy:y+6,ang:0,va:12,len:12,t:0,life:1.3});fxBits(x,y+6,['#6e6458','#8a7f70'],6,14,4)}}

// A death drawn as frames ('flip'). Bodies that end lying on the floor (f.lie 'floor': every walking monster's death,
// the Prior's empty robe, Brother Iris's fallen robe) are drawn with the floor once they're down, under everyone, so
// you stand on the robe instead of it covering you (owner, Dec 19: "the robes clip through everything"; MALREC12).
// The Bellringer's ends as his great bell standing upright on the squashed robe (f.lie 'up'): that last picture joins
// the depth sort like a prop, so you pass behind the bell from the north and in front of it from the south.
// While still falling they're drawn over everyone, as before. mode: false from fxDraw, 'floor' from render's floor
// pass, 'up' from the depth sort (drawEnt).
function flipDraw(f,mode){let acc=0,i=0;const D=f.D,T=D.t;for(;i<T.length-1;i++){acc+=T[i];if(f.t<acc)break} // the frame for this moment
  const last=i===T.length-1,e=f.t-acc; // on the last frame: lies there (its time + hold), then fades; old deaths without fade fade over the last frame
  if((f.lie&&last?f.lie:false)!==mode)return;
  const a=!last||D.stay?1:D.fade?Math.max(0,Math.min(1,1-(e-T[i]-(D.hold||0))/D.fade)):Math.max(0,1-e/T[i]);
  if(f.sr){lx.globalAlpha=f.fl?a*Math.max(0,1-f.t/f.life):a;shadow(f.x,f.sy,f.sr)} // its shadow stays under it (a wisp's goes as it does)
  if(mode==='up'&&f.ua!=null&&f.ua<0.99){flipWindow(f,D.f[i],a);return}
  lx.globalAlpha=a*(D.f[i].a===undefined?1:D.f[i].a);drawPose(D.f[i],f.x,f.y,f.dir,f.iw);lx.globalAlpha=1}
// The fallen bell with a see-through window where you stand behind it (owner, Dec 19 23:16: fading the whole thing "makes
// you feel like it's not there": only the part you'd be walking past and under, a little below that). The bell is drawn
// into a small picture, an oval round your body (and your target's) is cut down to 40% there, edges stepped in whole
// pixels, then it's laid on. f.ua (0.4..1) eases the cut in and out. Only source-over and destination-out (FPS2's rule).
const BELL_WIN={rx:9,top:22,bot:4};
let bellWinC=null;
function flipWindow(f,P,a){const im=P.im,W=im.w,H=im.h;if(!bellWinC||bellWinC.width<W||bellWinC.height<H){bellWinC=document.createElement('canvas');bellWinC.width=Math.max(W,64);bellWinC.height=Math.max(H,64)}
  const g=bellWinC.getContext('2d');g.clearRect(0,0,bellWinC.width,bellWinC.height);g.drawImage(im.c,0,0);
  const x0=Math.round(f.x)-P.ax,y0=Math.round(f.y)-H+(P.by||0),B=BELL_WIN;g.globalCompositeOperation='destination-out';g.globalAlpha=1-f.ua;g.fillStyle='#000';
  [player,player.target].forEach(o=>{if(!o||o.dead)return;const cx=Math.round(o.x)-x0,top=Math.round(o.y)-B.top-y0,bot=Math.round(o.y)+B.bot-y0,cy=(top+bot)/2,ry=(bot-top)/2;
    for(let y=top;y<=bot;y++){const k=1-Math.pow((y-cy)/ry,2);if(k<=0)continue;const hw=Math.round(B.rx*Math.sqrt(k));g.fillRect(cx-hw,y,hw*2+1,1)}});
  g.globalCompositeOperation='source-over';g.globalAlpha=1;lx.globalAlpha=a*(P.a===undefined?1:P.a);lx.drawImage(bellWinC,0,0,W,H,x0,y0,W,H);lx.globalAlpha=1}
// Every frame (from render, in the world's camera, before the lighting): slashes and sinking bodies, which should sit in
// the room's light like the mobs do.
function fxDraw(){
  fxo.forEach(f=>{
    if(f.k==='ice'){iceDraw(f,false);return}
    if(f.k==='stomp'){stompDraw(f,false);return}
    if(f.k==='self'){selfDraw(f,false,false);return}
    if(f.k==='linger'){drawSprite(f.im,Math.round(f.x),Math.round(f.y)+1,f.dir,0,false);return}
    if(f.k==='crack'){const p=f.t/f.life;lx.fillStyle='#0e0b09';lx.globalAlpha=Math.max(0,1-p*p);
      f.seg.forEach(([cx,cy,len])=>{const n=Math.round(len*Math.min(1,p*4));for(let j=2;j<n;j++)lx.fillRect(Math.round(f.x+cx*j),Math.round(f.y+cy*j),1,1)});lx.globalAlpha=1}
    else if(f.k==='slash'){const p=f.t/f.life,base=Math.atan2(f.ay,f.ax);lx.fillStyle=f.col;
      for(let j=0;j<6;j++){const q=j/5;if(q>p*1.6)break;const an=base-1+q*2;lx.globalAlpha=Math.max(0,1-p)*(0.5+0.5*q);lx.fillRect(Math.round(f.x+Math.cos(an)*5),Math.round(f.y+Math.sin(an)*5),1,1)}lx.globalAlpha=1}
    else if(f.k==='fall'){const p=f.t/f.life,im=f.img,sink=Math.round(im.h*Math.min(1,p/0.85)),h=im.h-sink,dx=Math.round(f.x)-(im.w>>1),dy=Math.round(f.y)-h; // sinks into the ground: cut at the feet, never squashed (owner, Nov 27: squashed looks scuffed); all the way under, head included, before the shadow fades (owner, Nov 28: it stopped before the head)
      lx.globalAlpha=p>0.85?Math.max(0,1-(p-0.85)/0.15):1;shadow(f.x,f.y-1,f.sr);if(h>0)lx.drawImage(f.dir<0?im.f:im.c,0,0,im.w,h,dx,dy,im.w,h);lx.globalAlpha=1}
    else if(f.k==='candback')malCandBack(f) // Malrec's candles falling back to their places as he dies (js/malrec_fight.js)
    else if(f.k==='hands')handsDraw(f)
    else if(f.k==='dim'){const p=f.t/f.life;lx.globalAlpha=0.4*(p<0.25?p/0.25:p>0.75?(1-p)/0.25:1);lx.fillStyle='#000';lx.fillRect(Math.round(f.x)-400,Math.round(f.y)-300,800,600);lx.globalAlpha=1}
    else if(f.k==='bones')bonesDraw(f)
    else if(f.k==='kingend')kingEndDraw(f);else if(f.k==='king8')k8DeathDraw(f)
    else if(f.k==='flip')flipDraw(f,false)
    else if(f.k==='parc'||f.k==='pthrust')playerFxDraw(f)
});finFxDraw()} // the finale bosses' dark shapes (js/malrec_finale.js)
// Every frame, after the lighting (so the dark doesn't swallow it): the bone in the King's hand, in the air and in pieces.
function fxDrawLit(){
  malDrawLit(); // Malrec's fires and floating candles (js/malrec_fight.js)
  finFxDrawLit(); // Malrec's finale souls and the watching eye, over the dark (js/malrec_finale.js)
  drainDraw(); // v0.198: the Prior's flood swirling down (render.js)
  // The bone raised over his head while the cast bar fills, rising and trembling as it comes to the throw, grave-light
  // gathering into it.
  for(let i=0;i<mobs.length;i++){const m=mobs[i];if(m.dead||!m.casting||!m.casting.bone||m.casting.thrown)continue;if(KING2&&m.def.img==='boss1'){k8CastGlow(m);continue}
    const img=IMG[m.def.img],h=(img&&img.h)||30,p=Math.min(1,m.casting.t/m.casting.dur),sh=p>0.7?Math.round(fr(-1,1)*(p-0.7)*4):0;
    const bx=Math.round(m.x+mobFaceX(m)*(4+p*3))+sh,by=Math.round(m.y-h-2-p*6);
    boneGlow(bx,by,5+p*5,0.12+p*0.18);
    if(Math.random()<(0.3+p*0.5)*fk){const a=fr(0,6.3),r=fr(8,14);parts.push({x:bx+Math.cos(a)*r,y:by+Math.sin(a)*r,vx:-Math.cos(a)*r*2.5,vy:-Math.sin(a)*r*2.5,t:0,life:0.35,col:'#b48cff'})}
    drawBone(bx,by,(-0.6-p*0.7)*m.dir,12)}
  fxo.forEach(f=>{if(f.k==='wake')wakeDraw(f);else if(f.k==='sink')sinkDraw(f);else if(f.k==='howl')howlDraw(f);else if(f.k==='rock')rockDraw(f);else if(f.k==='knife')knifeDraw(f);else if(f.k==='rvol')rockVolleyDraw(f);else if(f.k==='avol')arrowVolleyDraw(f);else if(f.k==='wnote')noteDraw(f);else if(f.k==='arrow')arrowDraw(f);else if(f.k==='imp')impDraw(f);else if(f.k==='sbolt')boltDraw(f);else if(f.k==='mote')moteDraw(f);else if(f.k==='blood')bloodDrawn(f);else if(f.k==='self')selfDraw(f,false,true);else if(f.k==='ember')emberDraw(f);else if(f.k==='link')linkDraw(f)});
  fxo.forEach(f=>{
    if(f.k==='bone'){const pos=q=>{const p=Math.min(1,q/f.life);return[f.x0+(f.tx-f.x0)*p,f.y0+(f.ty-f.y0)*p-Math.sin(Math.PI*p)*14]};
      const p=Math.min(1,f.t/f.life),[bx,by]=pos(f.t);
      lx.globalAlpha=0.35;lx.fillStyle='#000';lx.fillRect(Math.round(f.x0+(f.tx-f.x0)*p)-3,Math.round(f.y0+(f.ty-f.y0)*p)+9,7,2);lx.globalAlpha=1; // its shadow on the ground
      boneGlow(bx,by,8,0.22);
      for(let k=2;k>=1;k--){const q=f.t-k*0.022,[gx,gy]=pos(q);(f.rib?k8Rib:drawBone)(gx,gy,q*22*f.spin,f.rib?0.15*(3-k):12,f.rib?0:0.15*(3-k))} // a fading blur behind it as it spins
      if(f.rib)k8Rib(bx,by,f.t*22*f.spin);else drawBone(bx,by,f.t*22*f.spin,12)}
    else if(f.k==='frag'){const fade=f.t>f.life-0.3?(f.life-f.t)/0.3:1;if(f.rib)k8Rib(f.x,f.y,f.ang,fade);else drawBone(f.x,f.y,f.ang,f.len,fade)}})}

// ---------- Player attack poses (character lane, Nov 27; owner OK'd the draft 2 bodies and poses for all 14 classes) ----------
// Looks only, same timing: when an attack or spell goes off (applyAbility), the body shows its pose for a moment, a
// wind-up frame then the strike frame. Owner (Nov 27): the main attack stays plain (it happens constantly), abilities get
// a little flair to start (a thin swipe arc for area swings, a short thrust streak and a few sparks for single hits), and
// it can grow bigger and more dramatic later on. Spell looks stay as they are (the Spells lane owns those).
const PPOSE={main:[0.07,0.16],skill:[0.09,0.2],cast:[0.08,0.18]}; // seconds: wind-up, strike
// Bare hands (owner, v0.242 answers; live v0.243): one shared punch set for every class with no weapon shown (the Monk
// always; weapons change the moves once you hold one). PLAYER15 from tools/player_frames.py + tools/punch_set.py: the
// main attack cycles p1 straight, p2 low body shot, p3 off-hand cross, one per swing (the Monk's scroll stays in his
// crossing fist; with a shield, dagger or other off-hand item showing, the cross is skipped: straight and body shot only).
// The Rogue's bare Stab with nothing in his off hand is a one-two: the cross, then an uppercut (pdblb). The punch poses are
// only in the bare picture sets, so their being there is the test. Looks only (no rng): o = you or another player
// (js/net.js peerMove), who keeps the count; shot = a ranged shot (the Ranger's thrown rock keeps its own throw).
PPOSE.p1=PPOSE.p2=PPOSE.p3=PPOSE.main;
// Attack timing pass (draft behind ?atkt, owner Nov 29): a long wind-up, a fast snap to the strike frame, and only a beat
// on the hit (0.07-0.08 s, "not a big hold"), in place of today's short wind-up and long strike. About 25% longer for the
// heavy hitters, 15% for the mid ones, Rogue and Monk barely longer. Looks only: the damage still lands at the press (sim
// unchanged); the impact and your damage number wait for the strike frame. Every attack stays well inside the 1.5 s swing
// gap. Poses whose hits carry their own timing (the Rogue's double stab, the Monk's moves) keep it. Flag off = today.
const ATKT=!/[?&]atkt=0\b/.test(location.search); // live since v0.257 (owner OK'd the draft, Nov 29); ?atkt=0 shows the old timing
const ATK_T={warrior:{main:[0.2,0.08],skill:[0.28,0.08]},paladin:{main:[0.2,0.08],skill:[0.28,0.08]},shadowknight:{main:[0.2,0.08],skill:[0.28,0.08]},
  shaman:{main:[0.2,0.07],skill:[0.27,0.07]},bard:{main:[0.2,0.07],skill:[0.27,0.07]},cleric:{main:[0.19,0.06,0.07],skill:[0.27,0.07]},
  rogue:{main:[0.16,0.08],skill:[0.22,0.08]},monk:{main:[0.16,0.08],skill:[0.22,0.08]}};
function atkT(cls,k){const c=ATKT&&ATK_T[cls];if(!c)return null;return c[/^p[123]$/.test(k)?'main':k]||null} // bare-hand punches use the main timing
function punchPose(o,k,main,cls,oh,P,shot){if(!P||shot)return k;
  if(k==='dbl'&&P.pdblb&&!offLook(cls,oh))return 'pdblb';
  if(k==='main'&&main&&P.p1){const n=P.p3&&(cls==='monk'||!offLook(cls,oh))?3:2,c=(o.combo||0)%n;o.combo=c+1;return 'p'+(c+1)}
  return k}
// The Monk's moves (owner, v0.243 draft: "everything on the Monk looks fantastic"; live v0.245). Each ability plays its own
// move (PLAYER15.monk poses from tools/monk_moves.py) in place of the next punch, and the punch cycle carries on after it
// (the combo count only moves on the main attack). Forks pick their own move: Tiger Leap's flying knee, Crane Kick's two
// kicks with both arms up, Hundred Fists' after-images, Whirling Flurry's spin. Feign Death's fall is 'fd'; lying there
// and getting up are drawn by render.js (monkLie). Looks only; js/net.js sends the key so the others see the same move.
const MONK_MOVE={mmend:'mend',fkick:'fk',mfeign:'fd',sweep:'ls',flurry:'fl',deflect:'df',dragon:'ds'};
function monkMove(a,P){let k=a&&MONK_MOVE[a.id];if(!k||!P)return null;
  if(k==='fk')k=a.crane?'ck':a.tiger?'tl':'fk';
  else if(k==='fl')k=a.spread?'wf':a.hits>5?'hf':'fl';
  return P[k]?k:null}
// Lying after Feign Death ({im, ax} or null): the fall plays first, then he lies flat; Feign Death breathes (the chest rises a
// pixel every half second), Still Water lies perfectly still (owner, v0.243 notes). o: you or another player (o.fdStill).
function monkLie(o,P){if(!P||!P.fdl)return null;return P.fdl[o.fdStill?0:Math.floor(time*2)%2]}
// Which way he lies, by the way he faced when he fell (8 directions): [side, pixels down the screen], always away from the enemy. The
// same numbers as SIDE and DRIFT in tools/player_dirs_sk_monk_fd.py, so the fall ends exactly where he lies. Null = the old side picture.
const P8_LIE={e:[1,0],ne:[1,2],se:[1,-2],s:[1,-3],w:[-1,0],nw:[-1,2],sw:[-1,-2],n:[-1,3]};
function monkLieAt(o,cls){const K=P8_ON&&typeof PLAYER_DIRS!=='undefined'&&PLAYER_DIRS[cls];return K&&K.arm.mv&&K.arm.mv.fd&&P8_LIE[o.p8v]||null}
// Getting up from Feign Death: up through the crouch, or Perfect Split's spring into the palm thrust.
function monkRise(o,P,split){const k=split&&P&&P.ps?'ps':'fdup';if(!P||!P[k])return;
  // Perfect Split's palm goes toward the mob that stayed on him, whichever way he fell.
  let at=null;if(k==='ps'){let m=o===player?player.fdKeep:null;if(!m||m.dead)mobs.forEach(q=>{if(!q.dead&&dist(q,o)<40&&(!m||m.dead||dist(q,o)<dist(m,o)))m=q});if(m&&!m.dead)at=[m.x,m.y]}
  o.pose={k:k,t0:time,T:poseT(o.cls||CLS,k),at:at}}
// The leaps travel with the dash (Flying Kick, Tiger Leap, Crane Kick): the game moves you at the press, so the crouch is
// drawn back where you jumped from and the chamber part way (PLAYER15.monk.tr). Returns the pixel offset for this frame.
// A hop drawn in 8 directions (arm.sk[id].hop = seconds in the air: the Ranger's Disengage) glides the whole way instead.
function leapOff(o){const p=o.pose,h=p&&p.from&&p.ab&&p8Own(o.cls||CLS,p.ab)&&PLAYER_DIRS[o.cls||CLS].arm.sk[p.ab].hop;
  if(h){const f=Math.max(0,1-(time-p.t0)/h);return f?{dx:Math.round((p.from.x-o.x)*f),dy:Math.round((p.from.y-o.y)*f),up:Math.round(Math.sin(Math.PI*f)*6)}:null} // up: off the ground, his shadow stays down
  // A kick drawn in 8 directions stops at the enemy: he is drawn a few pixels back while the leg is out (arm.mv[k].so: how much of it
  // per beat, f, and the pixels per view, d), so the foot meets the body instead of going through it. Looks only.
  const d=PLAYER15[o.cls||CLS],tr=p&&p.from&&d&&d.tr&&d.tr[p.k],K=p&&P8_ON&&typeof PLAYER_DIRS!=='undefined'&&PLAYER_DIRS[o.cls||CLS],M=K&&K.arm.mv&&K.arm.mv[p.k],so=M&&M.so;if(!tr&&!so)return null;
  const T=p.T||poseT(o.cls||CLS,p.k)||[];let e=time-p.t0,i=0;while(i<T.length&&e>=T[i]){e-=T[i];i++}
  const f=tr&&tr[i]||0,b=so&&so.f[i]||0,q=b&&so.d[o.p8v]||[0,0];if(!f&&!b)return null;
  return{dx:Math.round((f?(p.from.x-o.x)*f:0)+q[0]*b),dy:Math.round((f?(p.from.y-o.y)*f:0)+q[1]*b)}}
const RSHOT=[0.13,0.16]; // a Ranger's bow shot: a longer draw so it can be seen, then the release (looks only; the hit is the same)
// Which drawing a skill plays in 8 directions: its id, or a level 10+ upgrade's own (Whirlwind spins, plain Cleave doesn't).
function skillMove(a){if(a.id==='cleave'&&a.threatX||a.id==='dstrike'&&a.radius>30)return 'whirl'; // Whirlwind, Divine Storm
  if(a.id==='cleave'&&a.crack&&p8Own('warrior','sunder'))return 'sunder';if(a.id==='bash'&&a.sweep&&p8Own('warrior','sweep'))return 'sweep'; // Sunder: one heavy chop; Shield Sweep: the shield swung across his front
  if(a.kind==='song'&&a.id!=='discord')return 'strum'; // the Bard starts every song with one shared strum; Discord has its own, harsher
  return (a.id==='dstrike'||a.id==='dcleave')&&a.single?'heavy':a.id} // Crusader Strike, Rending Blow: one big hit
// An instant spell with its own drawn move (Lay on Hands, Harm Touch, the Paladin's Taunt) plays that instead of the shared cast
// hold. Returns its timing or null. p8Casts: the class has casts drawn in 8 directions (the knights have no older cast pose).
function spellMove(cls,id){return p8Own(cls,id)?PLAYER_DIRS[cls].arm.sk[id].T:null}
// A Bard with a lute keeps it in his hands for a whole song move, even mid-fight (js/render.js p8Gear draws his playing set until
// strumT; without a lute it changes nothing). An attack ends it at once. o: you or another player.
function songHold(o,cls,id,T){const L=PLAYER_DIRS[cls].L,K=L&&L.arm&&L.arm.sk;if(K&&K[id])o.strumT=time+T.reduce((a,b)=>a+b,0)}
// How big an area spell looks, from its damage (owner, Dec 16: "if you do certain damage ... the size will grow as well"): 0 = its
// plain hit at the level you learn it, 1 = its plain hit at today's top level (LEVEL_CAP; owner, Dec 16: show every step of a look within
// the levels you can reach now, add more steps later). mult: your INT and gear, so better gear shows too. Looks only,
// never the area it hits. Any area spell can use it.
function hitSize(a,mult){const lo=abVal(a,'dmg',a.lvl||1),hi=abVal(a,'dmg',LEVEL_CAP);return hi>lo?Math.max(0,Math.min(1,(abVal(a,'dmg')*(mult||1)-lo)/(hi-lo))):0}
// Looks drawn as three separate steps instead of growing smoothly: 0 just learned, 1 on the way, 2 the top.
const lookStep=p=>p<0.4?0:p<0.85?1:2;
// Frost Nova's ice: as the staff lands, snow puffs outward and shards of ice come out of the ground round him, the inner ring first,
// stand a moment, then sink. It grows with how hard it hits (hitSize; owner, Dec 16: the first draft was "almost too much", only right for someone
// very high level): at low level mostly snow and a few knee-high slivers, at the top a full ring of spikes. Always as wide as the spell
// reaches. back: the half behind him, drawn under everyone (js/render.js, with the ground circles); the near half goes over them. Looks only.
function iceRing(x,y,r,wait,p){fxo.push({k:'ice',x:x,y:y,r:r,p:Math.max(0,Math.min(1,p||0)),t:-(wait||0),life:0.9})}
function iceDraw(f,back){if(f.t<0)return;const C=['#12202f','#4f86c6','#9fd4f5','#eefaff'],p=f.p,stay=0.28+0.2*p;
  for(const[q,n,h0,at]of[[0.5,Math.round(4+3*p),1+2.4*p,0],[0.92,Math.round(9+4*p),1.6+3.8*p,0.07]])for(let i=0;i<n;i++){
    const a=(i+(q>0.6?0.5:0.2))/n*Math.PI*2,j=(i*7+(q>0.6?3:0))%5,rr=f.r*q*(0.94+j*0.03),x=Math.round(f.x+Math.cos(a)*rr),y=Math.round(f.y+Math.sin(a)*rr*0.62);if(back!==(y<f.y))continue;
    const t=f.t-at-j*0.008;if(t<0)continue;const up=Math.min(1,t/0.07),down=Math.max(0,Math.min(1,(t-stay)/0.26)),h=Math.round((h0+(j%3)*(0.7+0.5*p))*up*(1-down));
    if(h<1)continue;const tilt=Math.cos(a)>0.35?1:Math.cos(a)<-0.35?-1:0; // they lean outward, away from him
    for(let k=0;k<=h;k++){const w=h<4||k>h*0.66?0:1,o=Math.round(tilt*k/4),X=x+o,Y=y-k;
      lx.fillStyle=C[0];lx.fillRect(X-w-1,Y,w*2+3,1);if(k===h)lx.fillRect(X,Y-1,1,1);
      lx.fillStyle=C[k===h||w?2:1];lx.fillRect(X-w,Y,w*2+1,1);if(k===h||w){lx.fillStyle=C[3];lx.fillRect(X-w,Y,1,1)}if(w){lx.fillStyle=C[1];lx.fillRect(X+w,Y,1,1)}}}
  const N=Math.round(22+14*p),g=Math.min(1,f.t/0.5),out=1-(1-g)*(1-g); // the snow: quick out of the staff, slow and falling at the end
  if(f.t<0.75)for(let i=0;i<N;i++){if(f.t>0.45+(i%7)*0.045)continue;const a=i*2.4,rr=f.r*(0.25+(i*5%8)/8*0.75)*out,y=f.y+Math.sin(a)*rr*0.62;if(back!==(y<f.y))continue;
    lx.fillStyle=C[i%3?3:2];lx.fillRect(Math.round(f.x+Math.cos(a)*rr),Math.round(y-Math.sin(Math.PI*Math.min(1,f.t/0.7))*(3+i%4)),1,1)}}
// Consecrate's holy ground (Paladin, Dec 16): the ring opens outward from where his mace touched instead of popping in, with the sun
// cross lying in it. Three steps (lookStep of hitSize; owner, Dec 16: level 7 was too much: "maybe 1 line", no sparkles, keep the
// paladin's symbol, save the star for the end): 0 = one ring and a small cross; 1 = one fainter ring behind it, a bigger cross;
// 2 = two behind it, the cross with rays, motes of light off the edge, and the star on the mace (spellLight). A flat light on the
// floor, under everyone. g: the ground circle; p: 0 to 1; o: the player, if not you; age: seconds since it started (a teammate's).
const HOLY={open:0.4,life:0.75};
function holyOpen(g,p,o,age){const q=(o||player).pose,c=o?o.cls:CLS,K=PLAYER_DIRS[c].arm,M=K.sk.consec,on=q&&q.ab==='consec'&&time-q.t0<1; // on: the move is playing
  const armed=(p8Gear(o||null)||{}).wid,V=(!armed&&K.ske||K.sk).consec.v[q&&q.v||(o||player).p8v||'s'];
  g.holy={p:p,n:lookStep(p),t0:time-(age||0)+(on&&!o?M.fx:0),at:on&&V?V.at:[0,0]};
  if(!(age>0.3)&&lookStep(p)>1)fxo.push({k:'mote',x:g.x,y:g.y,r:g.r,p:p,t:-0.25-(o&&age<0?-age:0),life:HOLY.life})}
function holyDraw(g){const h=g.holy,e=time-h.t0;if(e<0)return;const k=Math.min(1,e/HOLY.open),s=1-(1-k)*(1-k),x=g.x+h.at[0]*(1-s),y=g.y+h.at[1]*(1-s);
  const ring=(r,n,skip,c,a)=>{lx.globalAlpha=a;lx.fillStyle=c;for(let i=0;i<n;i++){if(skip&&(i+Math.floor(time*4))%4===0)continue;const an=i/n*Math.PI*2;lx.fillRect(Math.round(x+Math.cos(an)*r),Math.round(y+Math.sin(an)*r*0.6),1,1)}};
  const n=h.n;if(k<1){ring(g.r*s,64,0,n?'#fff3c4':g.col,n?1:0.85);if(n&&s>0.3)ring(g.r*(s-0.2),48,0,g.col,0.6);if(n>1&&s>0.55)ring(g.r*(s-0.45),32,0,g.col,0.3)} // light running outward, the fainter rings behind it
  else ring(g.r,48,1,g.col,n?1:0.8);
  if(e>HOLY.open*0.6){const a=Math.min(1,(e-HOLY.open*0.6)/0.5)*[0.4,0.45,0.55][n],L=[8,10,13][n],X=Math.round(g.x),Y=Math.round(g.y);lx.globalAlpha=a;lx.fillStyle='#ffd27a';
    const V=Math.round(L*0.6),w=n?1:0;for(let i=-L;i<=L;i++){const f=Math.abs(i)>L-2?1:0;lx.fillRect(X+i,Y-f,1,1+w+2*f)} // the cross, its arms flared at the ends
    for(let j=-V;j<=V+w;j++){if(j>=0&&j<=w)continue;const f=j===-V||j===V+w?1:0;lx.fillRect(X-f,Y+j,1+w+2*f,1)}
    if(n>1)for(const[q,z]of[[1,1],[1,-1],[-1,1],[-1,-1]])for(let i=5;i<=8;i++)lx.fillRect(X+q*i+(q>0?w:0),Y+Math.round(z*i*0.6)+(z>0?w:0),1,1)} // short rays between them
  lx.globalAlpha=1}
function moteDraw(f){if(f.t<0)return;const n=Math.round(5+7*f.p);for(let i=0;i<n;i++){const t=f.t-(i*5%4)*0.07;if(t<0||t>0.5)continue;
    const a=(i+0.35)/n*Math.PI*2,x=Math.round(f.x+Math.cos(a)*f.r),y=Math.round(f.y+Math.sin(a)*f.r*0.6-t*(12+8*f.p)),h=t<0.3?2:1;
    lx.fillStyle=t<0.22?'#fff3c4':'#ffd27a';lx.fillRect(x,y-h,1,h)}}
// Blood Draw (Shadow Knight, Dec 16): from every enemy it hit a thin ragged stream of blood flies into him and arrives as his fist closes
// on his chest (arm.sk.bdraw.land), which glows for a moment. Nobody hit, nothing drawn. One thin stream each when learned, two, the
// first one thicker, at the top (hitSize). src: him, or a teammate; hits: [[x,y],...] where the enemies stood. Looks only.
function bloodDraw(src,hits,p){if(!hits.length||!p8Own(src===player?CLS:src.cls,'bdraw'))return;
  fxo.push({k:'blood',src:src,h:hits.slice(0,8),p:Math.max(0,Math.min(1,p||0)),t:0,life:PLAYER_DIRS[src===player?CLS:src.cls].arm.sk.bdraw.land+0.3})}
function bloodDrawn(f){const s=f.src,M=PLAYER_DIRS[s===player?CLS:s.cls].arm.sk.bdraw,land=M.land,p=f.p,tx=s.x,ty=s.y-9,n=p>0.4?2:1,N=Math.round(7+3*p),C=['#c0202c','#96141f','#640b16'];
  const go=f.t/land; // the front of the stream: slow out of the body, fast at the end
  f.h.forEach((q,i)=>{const x0=q[0],y0=q[1]-7,dx=tx-x0,dy=ty-y0,d=Math.hypot(dx,dy)||1,ux=-dy/d,uy=dx/d;
    for(let j=0;j<n;j++){const bend=((i+j)%2?-1:1)*(3+1.5*p-j)+(d<16?1:0);
      for(let k=N;k>=0;k--){const u0=Math.pow(Math.max(0,go-j*0.06),1.6)-k*0.075;if(u0<=0||u0>=1||(k*7+j*3+i)%5===3)continue; // gaps: ragged
        const w=Math.sin(Math.PI*u0)*bend+((k+i)%3-1)*0.6,x=Math.round(x0+dx*u0+ux*w),y=Math.round(y0+dy*u0+uy*w),z=k<1+3*p*(j?0.4:1)?2:1;
        lx.fillStyle=C[k<2?0:k<N*0.6?1:2];lx.fillRect(x,y,z,z)}}});
  const e=f.t-land;if(e>=0){const gl=M.v[s.pose&&s.pose.v||s.p8v||'s'].gl;lx.globalAlpha=Math.max(0,1-e/0.3);gl.forEach(g=>{lx.fillStyle=g[2];lx.fillRect(Math.round(s.x)+g[0],Math.round(s.y)+g[1],1,1)});lx.globalAlpha=1}}
// His heal number waits for the blood to arrive: the last floating number goes to moveFree's list.
function bloodHeal(){if(logMute||!p8Own(CLS,'bdraw')||!player.pose||player.pose.t0!==time||!floats.length)return;moveHeld.push({at:time+PLAYER_DIRS[CLS].arm.sk.bdraw.land,z:zoneId,L:[[floats,floats.splice(-1)]]})}
// ---------- Flame Wall in 8 directions (Art 1, Dec 16; was a round patch) ----------
// As the Wizard's staff sweeps up, tongues of fire come out of the ground one after another along a line across the enemy's path,
// lick for as long as the spell burns, and sink at the end. The line is the spell's width; what hurts is still the whole circle, so a
// scorched outline of the true circle stays on the ground (round, not squashed: that is how the hits are measured). How tall the fire
// is follows the damage (hitSize): knee high when learned, about waist to chest at the top. Each tongue is sorted with the characters, so
// far ones are behind people and near ones in front; the near ones are kept low so the monsters in it can be seen. Looks only: kept on
// the ground circle as g.fire, nothing in the rules reads it. Teammates get its direction and size with the circle (js/net.js).
// Flame shape: a pear, widest a quarter of the way up, pale low down, red only at the rim, the tip bending the other way to the belly.
const FIREW={gap:3.6,run:0.3,up:0.16,down:1.3};
function fireWall(g,dx,dy,p,t0){const a=Math.atan2(dy,dx||(dy?0:player.dir)),ux=-Math.sin(a),uy=Math.cos(a),L=g.r-3,n=Math.floor(L*2/FIREW.gap)+1,T=[];
  for(let i=0;i<n;i++){const q=i/(n-1)*2-1,s=i*37%11,row=i%2?1:-1,ex=Math.cos(a)*row*1.5,ey=Math.sin(a)*row*1.5; // two loose rows, so it has some depth
    const x=Math.round(g.x+ux*q*L+ex),y=Math.round(g.y+uy*q*L+ey),near=y>g.y&&Math.abs(x-g.x)<9; // near: in front of whoever stands in the middle
    T.push({fireT:1,x:x,y:y+0.5,s:s,at:i/(n-1)*FIREW.run,k:(0.72+(s%5)*0.09)*(near?0.6+0.2*(1-p):1)*(Math.abs(q)>0.9?0.8:1),g:g,h:0})}
  g.fire={a:a,p:p,t0:t0,T:T}}
const fireAge=g=>time-g.fire.t0-(g.show?g.show-g.fire.t0:0.2);
// Every tongue's height right now; the ones that are up join the depth sort (js/render.js).
function fireEnts(g,ents){const F=g.fire,age=fireAge(g),end=Math.min(1,g.t/FIREW.down),hi=5.6+4.6*F.p;
  for(const q of F.T){const t=age-q.at;if(t<0)continue;const up=Math.min(1,t/FIREW.up),over=t<0.34?1+0.3*Math.sin(Math.PI*t/0.34):1; // a little taller as it bursts out
    q.g=g;q.f=Math.floor(time*9+q.s);const fl=[0,1,0,-1,1,0,-1][(q.f*3+q.s)%7]*(0.5+0.5*F.p);q.h=Math.round(hi*q.k*up*over*Math.min(1,end*(0.8+q.s/22))+(end>0.3&&up===1?fl:0));if(q.h>0)ents.push(q)}}
function fireTongue(q){const h=q.h,x=q.x,y=Math.floor(q.y),big=h>6?2:1;
  for(let k=0;k<h;k++){const u=(k+0.5)/h,w=u<0.14&&big>1?1:u<0.5?big:u<0.72?big>1?1:(q.s+q.f)%2:0,sx=k?Math.round(Math.sin(q.f*1.3+q.s-u*3.4)*u*(big>1?1.7:1.1)):0,X=x+sx,Y=y-k;
    lx.fillStyle=u<0.72?'#e0611f':'#b8401a';lx.fillRect(X-w,Y,w*2+1,1);
    if(big>1&&w===2){lx.fillStyle='#b8401a';lx.fillRect(X+(q.s%2?2:-2),Y,1,1)}
    if(u<0.62){const i=Math.max(0,w-1);lx.fillStyle='#ffb347';lx.fillRect(X-i,Y,i*2+1,1)}
    if(u<0.36){lx.fillStyle='#ffe9a8';lx.fillRect(X,Y,1,1)}}
  if(h>3&&(q.f+q.s)%4===0){lx.fillStyle='#ff8a3c';lx.fillRect(x+(q.s%3)-1,y-h-1-(q.f>>2)%2,1,1)}} // a pixel breaking off the tip
// On the ground: the true circle as a ring of char with embers glowing in it, and the scorched strip the wall stands on.
function fireGround(g){const F=g.fire,age=fireAge(g);if(age<0)return;const out=Math.min(1,g.t/0.8),n=Math.round(g.r*2.4),grown=Math.min(1,age/0.35);
  for(let i=0;i<n*grown;i++){const k=i*7%5;if(k===1)continue;const a=F.a+Math.PI/2+i/n*Math.PI*2,hot=k===3||k===0;
    lx.globalAlpha=out*(hot?0.6+0.3*Math.sin(time*4+i*2.1):0.65);lx.fillStyle=hot?'#e0611f':'#1d130e';lx.fillRect(Math.round(g.x+Math.cos(a)*g.r),Math.round(g.y+Math.sin(a)*g.r),k===2?2:1,1)}
  for(const q of F.T){if(age<q.at)continue;lx.globalAlpha=0.5*out;lx.fillStyle='#1d130e';lx.fillRect(q.x-3,Math.floor(q.y),6,1);lx.fillRect(q.x-2,Math.floor(q.y)+1,3,1);
    lx.globalAlpha=0.8*out;lx.fillStyle=(Math.floor(time*5)+q.s)%3?'#8e2a16':'#e0611f';lx.fillRect(q.x-1+(q.s%3),Math.floor(q.y)+1,1,1)}
  lx.globalAlpha=1}
// It lights the ground round it, two soft pools along the line (js/render.js lights).
function fireLights(G){const L=[];for(const g of G){if(!g.fire)continue;const age=fireAge(g);if(age<0)continue;const F=g.fire,k=Math.min(1,age/0.3)*Math.min(1,g.t/FIREW.down);if(k<0.1)continue;
    for(const s of[-1,1])L.push({x:g.x-Math.sin(F.a)*s*g.r*0.5,y:g.y+Math.cos(F.a)*s*g.r*0.5-4,r:(24+10*F.p)*(0.5+0.5*k),w:(18+12*F.p)*k})}return L}
// ---------- Phantasm in 8 directions (Art 1, Dec 16) ----------
// The Enchanter's double slides out of him, pale violet and see-through, in whatever pose he is in, to where the decoy stands
// (that spot, and when monsters go for it, are the rules' and unchanged), then a violet shimmer runs up it and it's the decoy as
// always. Returns true while it draws the double instead of the decoy. e: the decoy; o: another player, or nothing for you.
const GHOST={go:0.3,shim:0.3};
// His picture in violet: dark stays dark (so the outline still reads), light goes pale violet. Made once per picture.
function ghostTint(im){return im.gh||(im.gh=tintPic(im,[[42,26,74],[150,112,214],[246,238,255]]))}
// Any picture in three colours, dark to light (A): the double's violet, a blink's pale blue.
function tintPic(im,A){const c=document.createElement('canvas'),w=c.width=im.c.width,h=c.height=im.c.height,g=c.getContext('2d');
  g.drawImage(im.c,0,0);const D=g.getImageData(0,0,w,h),d=D.data;for(let i=0;i<d.length;i+=4){if(!d[i+3])continue;const l=Math.min(1,(d[i]*0.35+d[i+1]*0.4+d[i+2]*0.25)/170)*2,k=l<1?0:1,u=l-k;for(let j=0;j<3;j++)d[i+j]=A[k][j]+(A[k+1][j]-A[k][j])*u}
  g.putImageData(D,0,0);const f=document.createElement('canvas');f.width=w;f.height=h;const q=f.getContext('2d');q.translate(w,0);q.scale(-1,1);q.drawImage(c,0,0);return Object.assign({},im,{c:c,f:im.f===im.c?c:f})}
function ghostDraw(e,o,img){const cls=o?o.cls:CLS;if(!(e.t0>-99)||!p8Own(cls,'phantasm'))return false;const t=time-e.t0-PLAYER_DIRS[cls].arm.sk.phantasm.fx,w=o||player;
  if(t<0)return true;if(t>=GHOST.go+GHOST.shim)return false;
  if(t<GHOST.go){const q=t/GHOST.go,s=1-(1-q)*(1-q),pp=p8Pose(o,false),i8=pp?null:p8Img(w.p8v||(w.dir<0?'sw':'se'),o),one=(s,al)=>{const x=w.x+(e.x-w.x)*s,y=w.y+(e.y-w.y)*s;lx.globalAlpha=al;
      if(pp)drawPose({im:ghostTint(pp.im),ax:pp.ax},x,y+1,w.dir);else if(i8)drawSprite(ghostTint(i8),x,y+1,1,0,false);else drawSprite(img,x,y+1,e.dir*WALK_FLIP,0,false)};
    if(q>0.2)one(s*0.5,0.25);one(s,0.75);lx.globalAlpha=1;return true} // a fainter one trailing behind it
  const q=(t-GHOST.go)/GHOST.shim,x=Math.round(e.x),y=Math.round(e.y),dir=e.dir*WALK_FLIP;lx.globalAlpha=0.45;drawSprite(img,e.x,e.y+1,dir,0,false);
  lx.globalAlpha=0.7*(1-q);drawSprite(ghostTint(img),e.x,e.y+1,dir,0,false); // the violet drains out of it
  for(let i=0;i<16;i++){const u=q*1.5-(i%4)*0.12;if(u<0||u>1)continue;lx.globalAlpha=1-u*0.7;lx.fillStyle=i%3?'#d8bcff':'#ffffff';lx.fillRect(x+[-7,7,-4,4,-1,-6,6,2,-2,5,-5,1,3,-3,8,-8][i],y-Math.round(u*19)-(i*5%6),1,i%2?2:1)}
  lx.globalAlpha=1;return true}
// ---------- Self and pet spells in 8 directions (card P8b batch 3, Art 1, Dec 16): Barkskin, Divine Aura, Spirit Offering, Burnout, Link ----------
// Their light is small when learned and grows in two steps up to the level cap (owner, Dec 16: "as you level up, obviously"). Looks
// only. growStep: 0, 1 or 2, from the level the spell is learned to LEVEL_CAP. o: you or a teammate.
function growStep(o,id){const me=o===player,a=me?ABI[id]:clsAb(o.cls,id),L=(me?o.lvl:o.lv)||1,lo=a&&a.lvl||1;return Math.max(0,Math.min(2,Math.floor((L-lo)*3/Math.max(1,LEVEL_CAP-lo+1))))}
// How far Divine Aura's ring has opened: 0 = not yet (palms still together), then out to its full size as his arms spread (arm.sk.aura.fx), 1 after that.
function auraOpen(o){const q=o.pose,c=o===player?CLS:o.cls;if(!q||q.ab!=='aura'||!p8Own(c,'aura'))return 1;const u=Math.min(1,(time-q.t0-PLAYER_DIRS[c].arm.sk.aura.fx+0.08)/0.22);return u<=0?0:0.3+0.7*(1-(1-u)*(1-u))}
// Burnout and Elemental Link reach his pet as the move peaks (fx seconds in). P: the pet (yours or a teammate's).
function selfFx(o,id,P){const c=o===player?CLS:o.cls,k={burnout:'ember',elink:'link'}[id];if(!k||!P||!p8Self(c,id))return;const w=PLAYER_DIRS[c].arm.sk[id].fx;
  fxo.push({k:k,o:o,P:P,q:growStep(o,id),at:time+w,x:P.x,y:P.y,t:0,life:w+(k==='link'?1:0.9)})}
// Burnout: an ember with a short tail races round the pet, feet to head, twice. From the second step two of them, then a little
// flame licking at its feet as well. The half of each turn behind the pet is dim, so it reads as going round.
function emberDraw(f){const e=time-f.at;if(e<0||e>0.85)return;const P=f.P,im=IMG[P.img||'pet']||IMG.pet,h=im.h,r=Math.max(6,im.w*0.5+2),C=['#fff0b8','#ffb347','#ff7a2a','#b8401a'];
  if(!P.dead){f.x=P.x;f.y=P.y}
  for(let j=0;j<(f.q?2:1);j++)for(let k=f.q>1?11:8;k>=0;k--){const u=e-k*0.011;if(u<0||u>0.75)continue;const a=u/0.75*Math.PI*4+j*Math.PI,s=Math.sin(a);
    lx.globalAlpha=(s<-0.2?0.35:1)*(1-k/16);lx.fillStyle=C[Math.min(3,k>>1)];lx.fillRect(Math.round(f.x+Math.cos(a)*r),Math.round(f.y-1-u/0.75*h*0.9+s*2.5),1,k<3+f.q?2:1)}
  if(f.q>1)for(let i=0;i<5;i++){const n=Math.round((2+(i*2%3))*Math.sin(Math.PI*Math.min(1,e/0.8))*(0.7+0.3*Math.sin(time*30+i*2)));for(let k=0;k<n;k++){lx.globalAlpha=1;lx.fillStyle=C[k?k>1?3:2:1];lx.fillRect(Math.round(f.x-r+2+i*(2*r-4)/4),Math.round(f.y)-k+(i%2),1,1)}}
  lx.globalAlpha=1}
// Elemental Link: one chain of light runs from his hands to the pet, pulls tight, and fades. Plain dots when learned; real links from the
// second step; at the third a thin ring closes round the feet of both as it pulls tight.
function linkDraw(f){const e=time-f.at;if(e<0||e>0.95)return;const o=f.o,P=f.P;if(!P.dead){f.x=P.x;f.y=P.y}
  const x0=o.x,y0=o.y-5,x1=f.x,y1=f.y-5,d=Math.hypot(x1-x0,y1-y0)||1,ux=(x1-x0)/d,uy=(y1-y0)/d,go=Math.min(1,e/0.22),sag=(1-Math.min(1,e/0.34))*4,al=e>0.6?1-(e-0.6)/0.35:1,snap=e>0.3&&e<0.42;
  lx.globalAlpha=al;const s0=6+Math.max(0,-uy)*8,s1=d-3-Math.max(0,uy)*7; // clear of his head when the pet is above him, and of the pet's when it's below
  for(let s=Math.round(s0);s<s0+(s1-s0)*go;s++){const u=s/d,X=Math.round(x0+ux*s),Y=Math.round(y0+uy*s+Math.sin(Math.PI*u)*sag),m=s%4;
    if(!f.q){if(m>1)continue;lx.fillStyle=snap?'#fff3c4':m?'#c98f3a':'#ffd27a';lx.fillRect(X,Y,1,1);continue}
    const px=Math.abs(uy)>Math.abs(ux)?1:0;lx.fillStyle=snap?'#fff3c4':m===3?'#a8702c':'#ffd27a'; // a link: two sides and a gap, then the thin one seen edge-on
    if(m===1){lx.fillRect(X-px,Y-(1-px),1,1);lx.fillRect(X+px,Y+(1-px),1,1)}else lx.fillRect(X,Y,1,1)}
  if(f.q>1&&e>0.22){lx.fillStyle=snap?'#fff3c4':'#ffd27a';for(const[x,y]of[[x0,o.y],[x1,f.y]])for(let i=0;i<14;i++){const a=i/14*Math.PI*2;if(Math.sin(a)<-0.3)continue; /* the far side is behind them */lx.fillRect(Math.round(x+Math.cos(a)*7),Math.round(y+Math.sin(a)*3),1,1)}}
  lx.globalAlpha=1}
// A spell's own move lights the weapon's tip through its wind-up like any cast, when its drawing asks for it (sk[id].glow).
// rel: the light peaks this many seconds in, when the wind-up is more than one beat (Detonate's closing fist); else after the first beat.
function spellLight(o,cd){const p=o.pose,K=PLAYER_DIRS[o.cls||CLS].arm.sk[p.ab];if(K.glow){cd.r=K.rel||p.rel;p.cd=cd;
  if(p.ab==='consec'){const A=CLASSES.paladin.abilities.find(a=>a.id==='consec'),v=l=>abVal(A,'dmg',l),n=lookStep((v(o.lvl||A.lvl)-v(A.lvl))/(v(LEVEL_CAP)-v(A.lvl)));if(n<2){cd.dim=1;cd.tier=n*0.5}}}} // dim: a soft small light, no star on the mace until the top step
// A spell's effect waits for its drawn move (sk[id].fx = seconds until the staff lands, the hand opens, the strum): the sparks, rings
// and numbers it makes at the press come out then. Looks only: damage, healing and every roll happen at the press as before.
// moveWait: where the effect lists stood just before the spell. moveHold: takes what it added. moveFree: lets it out.
const moveHeld=[];
function moveWait(a,q){const K=!logMute&&p8Own(CLS,skillMove(a))&&PLAYER_DIRS[CLS].arm.sk[skillMove(a)];return K&&K.fx?{d:K.fx,L:[parts,floats,fxo].map(l=>[l,l.length]),g:grounds[0],q:a.kind==='detonate'&&q}:null}
function moveHold(w){if(!w||!player.pose||player.pose.t0!==time)return;
  moveHeld.push({at:time+w.d,z:zoneId,L:w.L.map(([l,n])=>[l,l.splice(Math.min(n,l.length))])});
  const g=grounds[0];if(g&&g!==w.g)g.show=time+w.d; // the totem and its ring appear as it hits the ground
  if(w.q&&IMG[w.q.img])fxo.push({k:'linger',im:IMG[w.q.img],x:w.q.x,y:w.q.y,dir:w.q.dir||1,t:0,life:w.d})} // the pet stands there until his hand opens
function moveFree(){for(let i=moveHeld.length-1;i>=0;i--){const h=moveHeld[i];if(time<h.at&&zoneId===h.z)continue;moveHeld.splice(i,1);if(zoneId===h.z)h.L.forEach(([l,q])=>q.forEach(x=>l.push(x)))}}
// id: a class with no shared cast hold can still have one spell drawn its own way (arm.cs: the Ranger's Salve).
function p8Casts(cls,id){const D=P8_ON&&typeof PLAYER_DIRS!=='undefined'&&PLAYER_DIRS[cls];return !!(D&&(D.arm.cx||D.arm.cs&&D.arm.cs[id]))}
// Bandage (arm.cs with dull: work done by hand, no magic): no light anywhere, and when the bar is full he just stands up (end: seconds
// and beats). The same for a teammate. Null for every other cast.
function dullCast(cls,id){const D=p8Casts(cls,id)&&PLAYER_DIRS[cls].arm.cs,W=D&&D[id];return W&&W.dull?W:null}
function dullPose(cls,id){const W=dullCast(cls,id);return W&&{k:'cx',t0:time,T:W.end.T,fi:W.end.b,rel:0,cd:{id:id,aimed:false,su:0,dull:1,r:0}}}
// Defensive Stance: dust kicked up where his boots and the shield's edge hit the ground (sk.stance.dust[view], from his feet), as they
// land. Small brown puffs, low and quick; the far ones are drawn under everyone. No random rolls. o: you or a teammate.
function stompDust(o,cls){const K=PLAYER_DIRS[cls].arm.sk.stance;fxo.push({k:'stomp',o:o,x:o.x,y:o.y,cls:cls,S:K.dust,t:-K.T[0],life:0.45})}
function stompDraw(f,back){if(f.t<0)return;const o=f.o,C=['#a08c6c','#76664e','#564a3a'],p=f.t/f.life,out=1-(1-p)*(1-p);
  if(!f.v){f.v=o.pose&&o.pose.ab==='stance'&&o.pose.v||o.p8v||'s';f.ol=!!(p8Gear(o===player?null:o)||{}).ol}
  f.S[f.v].forEach((s,j)=>{if(s[2]&&!f.ol)return;const y0=Math.round(f.y)+s[1];if(back!==(y0<f.y))return;
    for(let i=0;i<5;i++){if(p>0.6+(i*3%5)*0.09)continue;const d=[-1,-0.45,0.1,0.6,1.1][i],x=Math.round(f.x+s[0]+d*(2+4.5*out)),y=Math.round(y0-[0,2,3.2,1.2,0.2][i]*(0.4+0.9*out)),w=p<0.5&&i>0&&i<4?2:1; // a low heap that spreads
      lx.fillStyle=C[Math.min(2,(p>0.5?1:0)+(i+j)%2)];lx.fillRect(x,y,w,w)}})}
// ---------- Four instant self spells in 8 directions (Art 1, Dec 16): Blink, Mana Shield, Grave Shroud, Bone Shield ----------
// One small effect each, instead of the stock sparks. They start small at the level the spell is learned and grow in two steps up to the
// level cap (selfStep 0, 1, 2). Looks only, no rolls; nothing happens unless the move is drawn (arm.sk[id]). o: you or a teammate.
function selfStep(o,id){const a=clsAb(o.cls||CLS,id),l=a&&a.lvl||1,q=((o===player?player.lvl:+o.lv||l)-l)/Math.max(1,LEVEL_CAP-l);return q>=1?2:q>=0.4?1:0}
const SELF_LIFE={blink:0.3,mshield:0.01,shroud:0.5,bones:0.01}; // Mana Shield and Bone Shield stay on him instead (bubbleDraw, boneRing)
// n: how many stock sparks were just thrown (still rolled, so the sim is unchanged; taken back here). from: where a blink left from.
// wait: a teammate's effect waits for the move here; yours is held back by moveWait.
function selfSpell(o,id,n,from,wait){if(!p8Own(o.cls||CLS,id))return;if(n)parts.length-=n;if(logMute)return;const W=PLAYER_DIRS[o.cls||CLS].arm.sk[id],f={k:'self',id:id,o:o,x:o.x,y:o.y,st:selfStep(o,id),t:wait?-(W.fx||0):0,life:SELF_LIFE[id]};
  if(id==='blink'){if(!from||Math.hypot(o.x-from.x,o.y-from.y)<6&&!wait)return; // a wall right in front: he went nowhere
    const G=p8Gear(o===player?null:o);if(!G)return;f.x=from.x;f.y=from.y;f.to=wait?null:{x:o.x,y:o.y};f.im=tintPic(p8Swing(G,!G.wid&&PLAYER_DIRS[G.cls].arm.ske.blink||W,o.p8v||(o.dir<0?'sw':'se'),0,3).im,[[30,52,92],[110,168,226],[240,250,255]])}
  fxo.push(f)}
// back: the half that lies behind him, drawn under everyone (js/render.js, with the ground circles). lit: after the lighting.
function selfDraw(f,back,lit){if(f.t<0)return;const t=f.t,st=f.st,o=f.o,x=Math.round(o.x),y=Math.round(o.y),px=(X,Y,c,w,h)=>{lx.fillStyle=c;lx.fillRect(X,Y,w||1,h||1)};
  // Blink: where he stood, his tucked shape in pale blue narrows from both sides to a thin line and is gone. Grows: a few pixels of light
  // along the way he went, then a second, fainter shape half way.
  if(f.id==='blink'){if(!lit)return;const one=(X,Y,q,al)=>{if(q<0||q>=1)return;const im=f.im,w=Math.max(0,Math.round(9*(1-q*q))),c=im.w>>1;lx.globalAlpha=al;lx.drawImage(im.c,c-w,0,w*2+1,im.h,Math.round(X)-w,Math.round(Y)+1-im.h+im.by,w*2+1,im.h);lx.globalAlpha=1};
    one(f.x,f.y,t/0.2,0.5+0.1*st);const to=f.to;if(!to)return;const dx=to.x-f.x,dy=to.y-f.y;if(st>1)one(f.x+dx*0.5,f.y+dy*0.5,(t-0.04)/0.16,0.35);
    if(st)for(let i=0;i<3+st;i++){const u=(i+1)/(4+st),q=t-u*0.14;if(q<0||q>0.14)continue;px(Math.round(f.x+dx*u),Math.round(f.y+dy*u)-8+(i%2?2:-2),q<0.07?'#f0faff':'#7dbbff')}return}
  if(lit)return;
  // Grave Shroud: a low ring of grave dust pushed out from under him as he drops. Grows wider, then two thin wisps rise out of it.
  if(f.id==='shroud'){const p=t/f.life,out=1-(1-p)*(1-p),n=6+st*2,C=['#8fa384','#6c7a66','#4b5449'];
    for(let i=0;i<n;i++){const a=(i+0.5)/n*Math.PI*2,s=Math.sin(a);if(back!==(s<0)||p>0.65+(i*3%5)*0.08)continue;const r=6+(4+2*st)*out,X=Math.round(f.x+Math.cos(a)*r),Y=Math.round(f.y+s*r*0.4-(i%3)*out);
      px(X,Y,C[Math.min(2,(p>0.45?1:0)+i%2)],p<0.5?2:1,p<0.5&&i%2?2:1)}
    if(st>1&&!back)for(const s of[-1,1])for(let k=0;k<3;k++){const q=p*1.5-0.2-k*0.08;if(q<0||q>1)continue;lx.globalAlpha=0.8*(1-q);px(Math.round(f.x+s*8+Math.sin(q*5+k)*1.5),Math.round(f.y-2-q*13),'#a8bc9c',1,2);lx.globalAlpha=1}
    return}
  // Bone Shield: the hit that used one up breaks it: five chips where it was. a: the broken bone's place in the ring (boneRing).
  if(f.id==='chip'&&!back){const p=t/f.life;for(let i=0;i<5;i++){const a=i*1.3+f.a;px(Math.round(f.x+Math.cos(a)*9*p),Math.round(f.y+Math.sin(a)*5*p-6*p+14*p*p),i%2?'#f6f0dc':'#a89f88',p<0.4&&i<2?2:1)}}}
// ---------- Looks that stay for as long as the spell does (owner, Dec 16: "keep the mana shield around him", the bones "give a visual on
// what's going on", "keep a fire going around the pet") ----------
// Drawn by buffLook and the pet's own drawing (js/render.js), the same for a teammate. selfSince: seconds since the spell's move let its
// effect out, less than 0 while he's still winding up, a big number long after. ringPts: the pixels of a true circle, each once.
function selfSince(o,id){const q=o.pose;return q&&q.ab===id?time-q.t0-PLAYER_DIRS[o===player?CLS:o.cls].arm.sk[id].fx:99}
const RINGS={};
function ringPts(R){if(RINGS[R])return RINGS[R];const L=new Map();for(let a=0;a<=R;a++){const b=Math.round(Math.sqrt(R*R-a*a));if(b<a)break;for(const[p,q]of[[a,b],[b,a]])for(const sx of[-1,1])for(const sy of[-1,1])L.set(p*sx+','+q*sy,[p*sx,q*sy])}return RINGS[R]=[...L.values()]}
// Mana Shield: a round bubble, closed from the ground up as his orb goes round. A thin line when learned; then a second line inside it and
// the first hint of a fill; at the top a thick rim, a light fill and a shine, and he still reads through it. It flares when it takes a hit.
function bubbleDraw(o){const t=selfSince(o,'mshield');if(t<0)return;const st=selfStep(o,'mshield'),R=12,x=Math.round(o.x),y=Math.round(o.y)-8,up=Math.min(1,t/0.25),hit=time-(o.msHit||-9)<0.18,new_=t<0.35?1:0,C='#7dbbff';
  const ring=(r,al)=>{lx.globalAlpha=al;for(const[a,b]of ringPts(r)){if((r-b)/(2*r)>up)continue;const g=Math.cos(Math.atan2(b,a)-time*1.4)>0.94;lx.fillStyle=hit||g?'#e8f8ff':C;lx.fillRect(x+a,y+b,1,1)}};
  if(st&&up===1){lx.fillStyle=C;lx.globalAlpha=(st>1?0.17:0.08)+(hit?0.12:0);for(let b=1-R;b<R;b++){const w=Math.round(Math.sqrt(R*R-b*b))-1;if(w>0)lx.fillRect(x-w,y+b,w*2+1,1)}}
  ring(R,new_||hit?1:st?0.85:0.7);if(st)ring(R-1,st>1?0.65:0.3);if(st>1)ring(R-2,0.28);
  if(st>1&&up===1){lx.globalAlpha=0.7;lx.fillStyle='#e8f8ff';for(const[a,b]of[[-7,-6],[-6,-7],[-5,-8],[-8,-4]])lx.fillRect(x+a,y+b,1,1)}
  lx.globalAlpha=1}
// Bone Shield: one bone for each hit it still takes, going round him. n: how many are left; a used one leaves its gap. back: the far half.
const boneAng=i=>i*2.094+0.5+time*2.2;
function boneRing(o,left,back){const t=selfSince(o,'bones');if(t<0)return;const up=Math.min(1,t/0.16),n=3+selfStep(o,'bones'),x=Math.round(o.x),y=Math.round(o.y),px=(X,Y,c,w,h)=>{lx.fillStyle=c;lx.fillRect(X,Y,w||1,h||1)};
  for(let i=0;i<left;i++){const a=boneAng(i),s=Math.sin(a);if(back!==(s<0))continue;const m=i%2?-1:1,X=x+Math.round(Math.cos(a)*11),Y=y-Math.round(1+6*up)+Math.round(s*4),P=[];
    for(let k=0;k<n;k++)P.push([k,-k]);P.push([-1,0],[0,1],[n-1,-n],[n,1-n]); // a slanted shaft with two knuckles at each end
    for(const[u,v]of P)px(X+m*(u-(n>>1))-1,Y+v,'#0b0a0f',3,1),px(X+m*(u-(n>>1)),Y+v-1,'#0b0a0f',1,3);
    for(const[u,v]of P)px(X+m*(u-(n>>1)),Y+v,s<0?'#a89f88':u>=n-1?'#f6f0dc':'#d8d0b8')}}
function boneBreak(o,i){if(logMute||!p8Own(CLS,'bones'))return;const a=boneAng(i);fxo.push({k:'self',id:'chip',o:o,a:a,x:o.x+Math.cos(a)*11,y:o.y-7+Math.sin(a)*4,t:0,life:0.35})}
// Burnout: small flames walk round the pet's feet for as long as it's fired up. Four low ones when learned, then more and taller.
function petFire(o,P,w,back){if(selfSince(o,'burnout')<0)return;const st=growStep(o,'burnout'),n=[4,6,8][st],r=Math.max(6,w*0.5+1),C=['#fff0b8','#ffb347','#ff7a2a','#b8401a'];
  for(let i=0;i<n;i++){const a=i/n*Math.PI*2+time*1.6,s=Math.sin(a);if(back!==(s<0))continue;const f=Math.floor(time*9+i*5),h=2+st+[0,1,0,2,1][(f*3+i)%5],X=Math.round(P.x+Math.cos(a)*r),Y=Math.round(P.y+s*3);
    for(let k=0;k<h;k++){const c=h<2?1:Math.min(3,Math.round(k*3/(h-1)));lx.fillStyle=C[c];lx.fillRect(X+(k>1&&(f+i)%2?1:0)-(k===0&&st?1:0),Y-k,k===0?(st?3:2):k===1&&st>1?2:1,1)}}}
// Throw Stone: seconds from the button to the stone leaving his hand (his wind-up), and in the air (owner, Dec 15: a real stone, not a line).
const STONE_WAIT=0.28,STONE_FLY=0.18;
function animPlayer(a,t){if(logMute||!a)return;
  {const q=player.pose,A=typeof PLAYER_DIRS!=='undefined'&&PLAYER_DIRS[CLS]&&PLAYER_DIRS[CLS].arm;if(q&&q.cd&&a===ABI[loadout[0]]&&A&&A.cs&&A.cs[q.cd.id]&&time-q.t0<0.25)return} // the arms-up finish of Raise Bones shows before his own attack carries on
  const main=a===ABI[loadout[0]],phys=(a.melee||a.shot)&&(a.tgt||a.kind==='cleave'); // weapon moves that hit enemies (not Bandage)
  if(phys){player.fightT=time;player.strumT=0} // the Bard slings his lute on his back while he fights (render.js offKey); set first so this swing uses those frames
  const im=playerImg(),P=im&&im.poses;if(!P)return;
  // Which pose: knights chop for the main attack and thrust for abilities; robe classes lift the staff for a melee main
  // attack (the Cleric's main pose is his sideways mace swat, owner Nov 29) and cast for spells; everyone else has one pose
  // for any weapon attack.
  let k=null;
  if(phys)k=!main&&P.skill?'skill':P.main?'main':null;
  else if(P.cast||p8Casts(CLS,a.id))k='cast';
  const own=!phys&&!(a.cast>0)&&spellMove(CLS,skillMove(a));
  if(own){player.pose={k:'skill',t0:time,T:own,ab:skillMove(a),rel:own[0],face:0};if(PLAYER_DIRS[CLS].arm.sk[player.pose.ab].hop)player.pose.from={x:player.x,y:player.y};songHold(player,CLS,skillMove(a),own);spellLight(player,castHoldPose(a,true,castAimed(a),glowLv(a)).cd);player.flash=null;if(a.tgt&&t&&t!==player)player.pose.at=[t.x,t.y];selfFx(player,a.id,pet);
    if(a.kind==='detonate'&&pet&&(pet.x!==player.x||pet.y!==player.y))player.p8v=player.pose.v=p8Dir(pet.x-player.x,pet.y-player.y); // Detonate points at the pet (looks only)
    return}
  if(phys&&a.id==='stab'&&P.dbl)k='dbl'; // the Rogue's Stab: the far hand stabs forward with the main dagger, then the near hand stabs diagonally down with the off-hand item (owner, Nov 29)
  if(phys)k=punchPose(player,k,main,CLS,inv.equip.offhand,P,!!a.shot); // bare hands: the shared punch cycle and the Rogue's uppercut
  const mm=monkMove(a,P);if(mm)k=mm; // the Monk's own move for each ability (above)
  if(!k)return;
  // face: which side the target was on when this move started. The picture keeps facing it even if you're already running
  // the other way (owner, Dec 14: "I'll swing while I'm looking away"); the 8-direction swing picks its own view (p8Pose).
  const face=a.tgt&&t&&!t.dead&&Math.abs(t.x-player.x)>(k==='cast'?CAST_SLACK:0)?(t.x>player.x?1:-1):0;
  const dull=k==='cast'&&dullPose(CLS,a.id);if(dull){player.pose=dull;player.flash=null;return} // Bandage
  if(k==='cast'&&!a.melee&&castPose(a,P)){if(player.pose){player.pose.face=face;if(a.tgt&&t&&t!==player)player.pose.at=[t.x,t.y]}return} // cast hold: raise, hold, release by spell type (looks only)
  player.pose={k:k,t0:time,T:k==='main'&&CLS==='ranger'&&weaponShown()?RSHOT:poseT(CLS,k)};
  player.pose.face=face;if(phys)player.pose.ab=skillMove(a); // ab: which skill, for classes whose skills each have their own 8-direction move (js/render.js p8Pose)
  if(phys){const nt=atkT(CLS,k);if(nt)player.pose.T=nt} // ?atkt draft: the new attack timing (above)
  if(mm){if(a.dash&&t)player.pose.from={x:player.x,y:player.y}; // a leap: where he jumps from (the dash moves him right after this)
    if(mm==='fd')player.fdRise=!!a.standStun} // Perfect Split springs up into the palm
  // Weapon aura in the class colour on every weapon hit, never bare-handed (owner, Nov 28); no aura on the Bard's rapier
  // draw (at his hip it read as a red orb). How big it gleams is set a moment later by the hit itself (swingHit).
  if(WEAPON_GLOW&&phys&&!(a.beam&&!a.shot)&&weaponShown()&&CLS!=='bard'){const T=player.pose.T||PPOSE[k];player.aura={t0:time,tier:0,w:T[0]}} // w: the wind-up; the glow only shows from the strike on (owner, v0.210)
  if(phys){const T=player.pose.T||PPOSE[k],at=poseHits(CLS,k,T);player.swing={t0:time,wk:swingKind(a),del:at[0]+(a.shot&&hasBow()?ARROW_T:a.id==='throw'?STONE_FLY:a.id==='ensnare'&&!hasBow()&&t&&bareThrow('ensnare',t.x,t.y)?bareThrow('ensnare',t.x,t.y).w+STONE_FLY-at[0]:a.id==='knife'&&p8Own(CLS,'knife')?KNIFE_FLY:0),at:at,hits:[]};
    if(k==='pdblb')player.swing.wk2='fist';else if(k==='dbl')player.swing.wk2=offLook(CLS,inv.equip.offhand)?'dagger':'fist'} // the down stab is the near hand: its off-hand dagger nicks, an empty fist puffs (Art v0.238)
  if(k==='cast'&&!(a.cast>0)&&!a.melee)player.flash={a:a,t0:time}; // instant spell: a short glow at the staff tip, sized by its mana
  if(main||!a.melee||bareHanded())return; // plain main attack; spells keep their own looks; bare-handed punches stay plain (owner, Nov 28)
  if(p8Own(CLS,skillMove(a)))return; // it has its own drawing: no stock arc or thrust on top
  // Ability flair, small for now.
  if(a.kind==='cleave'){fxo.push({k:'parc',x:player.x,y:player.y-7,dir:player.dir,r:Math.min(13,(a.radius||16)*0.6),t:0,life:0.2});return}
  if(t&&!t.dead){const dx=t.x-player.x,dy=t.y-player.y,d=Math.hypot(dx,dy)||1;
    fxo.push({k:'pthrust',x:player.x+dx/d*6,y:player.y-8+dy/d*2,ux:dx/d,uy:dy/d,t:0,life:0.16})}} // no hit sparks on the target (owner, Nov 28)
// The frame to draw right now ({im, ax}) or null for the normal standing/walking body. Spells with a cast time hold the
// cast pose for the whole cast.
function playerPose(img){const P=img&&img.poses;if(!P)return null;
  if(player.cast&&P.cx&&!player.cast.a.melee)return P.cx[castHoldFrame(player.cast.time,player.cast.a.cast,castAimed(player.cast.a),castSu(player.cast.a))]; // the cast hold (below)
  if(player.cast&&P.cast)return P.cast[1];
  const p=player.pose;if(!p||!P[p.k])return null;const T=p.T||PPOSE[p.k];let e=time-p.t0,i=0;
  if(e<0){player.pose=null;return null}
  while(i<T.length&&e>=T[i]){e-=T[i];i++} // most poses are two frames (wind-up, strike); the double stab and the Cleric's swat have more
  if(p.fi){const f=cxFrame(player,P);if(!f)player.pose=null;return f} // the cast hold: frame list, -1 = the living hold
  if(i>=T.length||!P[p.k][i]){player.pose=null;return null}
  return P[p.k][i]}
// Pose timing: two-frame poses use PPOSE; poses with more frames carry their own seconds per frame and which frames land
// a hit (PLAYER15[cls].t / .hit, written by tools/player_frames.py). poseHits gives the seconds from the press to each
// landing: the Rogue's double stab (0.70 s, owner Nov 28: slower; hands swapped Nov 29: far hand forward, then the near
// hand down) lands at [0.06, 0.48], so Stab's second hit comes 0.42 s after the first (beat).
function poseT(cls,k){const d=PLAYER15[cls];return d&&d.t&&d.t[k]||null}
function poseHits(cls,k,T){const d=PLAYER15[cls],h=d&&d.hit&&d.hit[k];if(!h)return[T[0]];return h.map(i=>T.slice(0,i).reduce((a,b)=>a+b,0))}
// ---------- Cast hold (Art; draft v0.242, live v0.243 with the owner's answers, Nov 29) ----------
// Looks only: cast times, the sim and every roll are unchanged. Robe casters (frames from tools/cast_hold.py, pose 'cx':
// 0 raise, 1 high A, 2 high B, 3 aim A, 4 aim B, 5 snap) hold by spell type (owner, Nov 29):
// - aimed spells (anything cast at an enemy: bolts, DoTs, roots, mez, charm), instant: raise, a short hold, then a quick tip
//   of the staff at the target (aim A), and back down. Instant spells last about 0.4-0.5 s (the hold sized by mana).
// - aimed spells with a cast bar: raise, then the staff stays tipped at the target and wobbles side to side by exactly
//   1 px (aim A / aim B) while the glow builds, then snaps down toward the target as the bolt leaves (snap).
// - heals, buffs and summons: the staff raised high with a 1-px up-and-down shake (high A / high B) and the glow pulse,
//   released with a flare at the top (high B).
// Every wobble is 1 px so it never reads as jitter. Classes with no cast pose (knights, Bard) keep their look.
// v0.245 (owner, Nov 29): the two kinds read differently. Defensive (raised high): a slow, steady up-and-down shake (one
// step every 0.4 s, never speeding up) with the glow pulsing in time. Offensive (aimed): fast side-to-side shakes (one step
// every 0.06 s) in a burst at the start, the staff held steady and straight on the target through the middle (its length
// grows with the cast time), another fast burst near the end, then the snap. Area spells with no target (Frost Nova, Color
// Flash) are offensive too: the same aimed hold, pointed the way you face.
const CASTD={raise:0.07,hold:[0.12,0.18,0.24],rel:0.11,follow:0.09,def:0.4,fast:0.06,wave:0.35,burst:0.36,burstQ:0.3}; // seconds (burstQ: a burst is at most this share of a short cast)
const CX_HOLD={high:[1,2],aim:[3,4],wave:[7,6],up:2,sumUp:8,sumRaise:9}; // wave: frames 7/6 (the Magician's scepter upright, v0.257)
// Offensive = cast at an enemy, a bolt, or anything that hurts or holds monsters with no target (area spells, a pet
// blowing up, a venom totem); everything else (heals, buffs, summons, a decoy, blink, gate) goes high.
const CAST_OFF_KINDS={nuke:1,dot:1,root:1,snare:1,slow:1,stun:1,cleave:1,lifetap:1,detonate:1,fear:1,mez:1,charm:1,taunt:1,ground:1,trap:1,mark:1};
const CAST_SLACK=3; // pixels left or right of you before a cast turns you toward a moving enemy (js/update.js)
function castAimed(a){return !!(a&&(a.tgt||isSpellBolt(a)||CAST_OFF_KINDS[a.kind]||(a.dmg&&!a.heal)))}
// v0.248 (owner, Nov 29): a summon is cast on yourself but is not a buff, so it must not look like one. Summons (a pet:
// Raise Bones, Raise Minion, the Magician's elementals, Animate Blade; and the Enchanter's Phantasm decoy) go raised high
// like a heal but shake quickly straight up and down (one step every 0.06 s, like the offensive shake) with a steady glow
// (no slow pulse), then the same flare on release.
// v0.253 (owner, Nov 29): four holds that each read on their own (every wobble 1 px):
//   offensive (aimed): unchanged.   heals: unchanged (raised, slow up-and-down shake, glow pulse, flare).
//   buffs: the staff goes straight up (high B) quickly and just holds there, steady glow, no shake, then the flare.
//   summons: raised, a slow side-to-side wave (high A / wave B, one step every 0.35 s), the staff hand going out a pixel in
//   front of the body and back (never behind it); steady glow. Replaces v0.249's quick up-and-down summon shake.
// castSu: 0 = aimed or a heal, 1 = a summon, 2 = a buff (anything else cast on yourself: buffs, songs, blink, gate...).
// Sent to other players as su (an older version reads any su as a summon: fine).
const CAST_SUM_KINDS={pet:1,decoy:1},CAST_HEAL_KINDS={heal:1,hot:1,petheal:1};
function castSu(a){if(!a||castAimed(a))return 0;if(CAST_SUM_KINDS[a.kind])return 1;return CAST_HEAL_KINDS[a.kind]||a.heal?0:2}
function castSummon(a){return castSu(a)===1}
// Merge the cast frames into a class's PLAYER15 entry as pose 'cx' (render.js mkRags). wid: a weapon in hand (else the
// open-palm set); emptyOff: no off-hand item showing, so the off hand is an open palm on top (casting and standing).
function castHoldPf(id,pf,wid,emptyOff){const F=typeof CAST_HOLD_FRAMES!=='undefined'&&CAST_HOLD_FRAMES[id];
  if(!F||!pf||!pf.p||!pf.p.cast)return pf;const fr=wid?(emptyOff?F.po:F.p):(emptyOff?F.eo:F.e),o=Object.assign({},pf,{p:Object.assign({},pf.p,{cx:fr}),x:Object.assign({},pf.x,{cx:F.x}),pg:Object.assign({},pf.pg,{cx:wid?F.pg:F.epg}),lean:Object.assign({},pf.lean||{},{cx:F.x.map(()=>2)})});
  if(emptyOff){const S=wid?F.so:F.eso;o.s=S[0];o.a=S[1];o.b=S[2]}return o}
// Which frame while charging (e: seconds in, L: the whole cast time): the raise for its first moment, then by kind.
// Defensive: high A / high B swapping slowly (a summon: swapping fast). Offensive: a fast aim A / aim B burst, aim A held steady, a fast burst to
// finish (each burst 0.36 s, or 30% of a short cast: short casts are shake-hold-shake squeezed together).
function castHoldFrame(e,L,aimed,su){if(e<CASTD.raise)return su===1?CX_HOLD.sumRaise:0;const t=e-CASTD.raise;
  if(!aimed){if(su===2)return CX_HOLD.up; // a buff: straight up and held
    if(su)return CX_HOLD.wave[Math.floor(t/CASTD.wave)%2]; // a summon: the slow side-to-side wave in front of the body
    return CX_HOLD.high[Math.floor(t/CASTD.def)%2]} // a heal: the slow up-and-down shake
  const D=Math.max(0,(L||0)-CASTD.raise),b=Math.min(CASTD.burst,D*CASTD.burstQ);
  return t<b||t>D-b?CX_HOLD.aim[Math.floor(t/CASTD.fast)%2]:CX_HOLD.aim[0]}
// The defensive glow pulse, in time with the slow shake: brightest while the staff is up (high B). 0.65-1.
function castPulse(e){const t=Math.max(0,e-CASTD.raise),D=CASTD.def;return 0.65+0.35*(0.5-0.5*Math.cos(Math.PI*(t-D/2)/D))}
// The pose when a spell goes off (yours, or another player's from what they sent: js/net.js). A cast-time spell has held
// through its bar, so it goes straight to the release.
function castHoldPose(a,inst,aimed,tier,col,bolt,sum){bolt=bolt!=null?!!bolt:isSpellBolt(a);sum=sum!=null?+sum||0:castSu(a);const rf=aimed?(inst?3:5):sum===1?CX_HOLD.sumUp:2,h=tierAt(CASTD.hold,tier),cd={a:a,id:a?a.id:'',col:col||a&&a.col,tier:tier||0,bolt:bolt,aimed:aimed,su:sum,r:0};
  const r0=sum===1?CX_HOLD.sumRaise:0; // a summon raises and lowers with its own upright frames (the Magician's scepter)
  if(!inst)return{k:'cx',t0:time,T:[CASTD.rel,CASTD.follow],fi:[rf,r0],rel:0,cd:cd};
  cd.r=CASTD.raise+h;return{k:'cx',t0:time,T:[CASTD.raise,h,CASTD.rel,CASTD.follow],fi:[r0,-1,rf,r0],rel:CASTD.raise+h,cd:cd}}
function castPose(a,P){if(!P.cx&&!p8Casts(CLS,a&&a.id))return false;player.pose=castHoldPose(a,!(a.cast>0),castAimed(a),glowLv(a));player.flash=null;return true}
// A pose frame from a frame list (fi, -1 = the living hold) or null when it is over. o: you or another player.
function cxFrame(o,P){const i=cxIdx(o);return i<0?null:P[o.pose.k][i]}
// The same as a frame number (CX_HOLD), or -1 when it is over: the 8-direction casts draw it their own way (js/render.js p8Cast).
function cxIdx(o){const p=o.pose,T=p.T;let e=time-p.t0,i=0;if(e<0)return -1;
  while(i<T.length&&e>=T[i]){e-=T[i];i++}
  if(i>=T.length)return -1;const f=p.fi[i],am=p.cd&&p.cd.aimed;return f<0?(am?CX_HOLD.aim[0]:castHoldFrame(CASTD.raise+e,0,false,p.cd&&p.cd.su)):f} // an instant offensive spell's hold: the quick tip, no shake
// The staff-tip glow during the pose: builds through the raise and hold, holds at full on the release (a bolt takes it
// with it after a moment; a heal's flare stays through the release) and fades on the way down. null = no glow.
function castHoldGlow(o){const p=(o||player).pose;if(!p||!p.cd||p.cd.dull)return null;const r=p.cd.r;let e=time-p.t0;
  if(e<r)return 0.3+0.7*e/r;e-=r;if(p.cd.bolt)return e<0.05?1:null;
  if(e<CASTD.rel)return 1;e-=CASTD.rel;return e<CASTD.follow?1-e/CASTD.follow:null}
// Channel glow (character lane, owner Nov 27): while a spell with a cast time charges, light gathers at the staff tip in the
// spell's colour and grows as the bar fills (a soft glow and a bright core that becomes a small cross past half), and render.js grows a light pool around it. Instant spells keep the quick lift. Small to start; can grow later.
const CGLOW={};
function castGlowStamp(r,col){const k=r+col;if(CGLOW[k])return CGLOW[k];
  const n=parseInt(col.slice(1),16),R=n>>16,G=n>>8&255,B=n&255,z=r*2+1,c=document.createElement('canvas');c.width=c.height=z;
  const g=c.getContext('2d'),id=g.createImageData(z,z),d=id.data;
  for(let y=0;y<z;y++)for(let x=0;x<z;x++){const v=Math.max(0,1-Math.hypot(x-r,y-r)/(r+0.5)),o=(y*z+x)*4;d[o]=R;d[o+1]=G;d[o+2]=B;d[o+3]=v*v*255}
  putPx(g,id);return CGLOW[k]=c}
// Owner (Nov 27, v0.133): no drifting motes and no flutter; just a steady glow that grows brighter as the bar fills.
// Owner (Nov 27, v0.135): how big and bright it can get comes from the spell's mana cost, in three steps (GLOW_TIER), for
// cast-time and instant spells alike; c.p is how far along it is (the cast bar, or the instant flash fading out).
const GLOW_TIER={r:[5,7,9],a:[0.5,0.65,0.8],light:[14,20,26]}; // small (under 10 mana), medium (10-19), big (20+)
const FLASH_T=PPOSE.cast[0]+PPOSE.cast[1]; // an instant spell glows as long as its cast pose lasts
function glowTier(a){const m=a.mana||0;return m>=20?2:m>=10?1:0}
// Spells grow with your level (card 0d, owner Nov 28): costs rise as you level (MANA_GROW), and the cast looks grow with
// the spell's cost right now, not its level-1 cost. glowLv is the size as a smooth number: the level-1 step above (so a
// level-1 spell looks as before), plus GLOW_GROW.k steps for each doubling of the cost since level 1, at most GLOW_GROW.max.
// With half growth that's about +0.6 of a step at level 8 and +1 at level 15 (Zone 1 starts small; grandeur saved for later).
// L: the caster's level (yours by default; another player's phone works out their own and sends it, js/net.js d.gt).
const GLOW_GROW={k:0.4,max:2.5}; // owner, Nov 30: k 0.8 grew too bright too fast; 0.4 puts the old level-15 look at level 50 (top for now, room left for later)
function glowLv(a,L){if(!a)return 0;const T=glowTier(a);if(!a.mana)return T;const r=manaCost(a,L)/a.mana;
  return r>1?Math.min(GLOW_GROW.max,T+GLOW_GROW.k*Math.log2(r)):T}
// A size table read at a smooth step g (0, 1, 2 are the table's own entries; between them it blends, past the end it carries on).
function tierAt(t,g){g=Math.max(0,g||0);const n=t.length-1,i=Math.min(n-1,Math.floor(g));return t[i]+(t[i+1]-t[i])*(g-i)}
function castGlowDraw(o){const c=(o||player).castTip;if(!c)return;const p=c.p,T=c.tier||0,fk=c.faint?Math.sin(Math.PI*Math.min(1,p)):0,r=c.faint?2+Math.round(2*fk):Math.max(2,Math.round(2+(tierAt(GLOW_TIER.r,T)-2)*p)); // faint: a small soft light that swells once and fades (the Ranger's Salve)
  lx.globalCompositeOperation='lighter';lx.globalAlpha=(0.25+(tierAt(GLOW_TIER.a,T)-0.25)*p)*(c.pu||1)*(c.faint?0.55*fk:1); /* pu: a defensive cast's pulse */lx.drawImage(castGlowStamp(r,c.col),c.x-r,c.y-r);lx.globalCompositeOperation='source-over';
  if(c.soft||c.faint){lx.globalAlpha=1;return} // the crook (owner, v0.245): light only on the hook's tip, no hard pixel on the wood
  lx.globalAlpha=Math.min(1,0.4+p);lx.fillStyle='#fffbe8';lx.fillRect(c.x,c.y,1,1);
  if(T>=2&&p>0.5){lx.globalAlpha=Math.min(1,(p-0.5)*2);lx.fillRect(c.x-1,c.y,3,1);lx.fillRect(c.x,c.y-1,1,3)}lx.globalAlpha=1}
// Weapon aura (character lane, owner Nov 28; first step of "Hits that grow with damage"): every basic attack, melee too,
// lights a very small soft glow round the weapon's head in the class colour. It rises through the wind-up, peaks on the
// strike and fades. Tiny on purpose: it happens constantly; it can grow later (big hits, the gleam idea on the board).
const AURA={r:3,a:0.55,t:PPOSE.main[0]+PPOSE.main[1]+0.12}; // radius px, peak strength, seconds (a normal hit)
// Big-hit gleam (character lane, owner Nov 27-28): the glow on the weapon sized by the hit. Owner (v0.210): it shows only
// as the weapon lands (nothing while it's raised in the wind-up), on abilities too: a normal hit keeps the tiny aura; a big
// hit (GLEAM tier 1) glows wider and brighter with a white core; the biggest (tier 2) adds a small cross of light. A crit
// is one size bigger (no separate glint).
// Owner (Nov 28, v0.213): no glowing on physical attacks at all; glow is only for casters (the staff and channel glow).
// Hit size shows through the impacts alone. Kept behind this switch in case it comes back.
const WEAPON_GLOW=false;
const GLEAM={r:[3,5,7],a:[0.55,0.8,1],t:[1,1.25,1.5]};
const auraT=au=>AURA.t*GLEAM.t[(au&&au.tier)||0];
function auraDraw(o){const c=(o||player).atkTip;if(!c)return;const T=c.tier||0,p=Math.min(1,c.p),r=GLEAM.r[T];
  const s=c.w!=null?1-p:Math.sin(Math.PI*p); // yours: shown from the strike on, brightest as it lands, then fading; others' still rise and fall
  lx.globalCompositeOperation='lighter';lx.globalAlpha=GLEAM.a[T]*s;lx.drawImage(castGlowStamp(r,c.col),c.x-r,c.y-r);lx.globalCompositeOperation='source-over';
  if(T>=1){lx.globalAlpha=Math.min(1,s*1.3);lx.fillStyle='#fffbe8';lx.fillRect(c.x,c.y,1,1);
    if(T===2&&s>0.4){lx.globalAlpha=Math.min(1,(s-0.4)*2.5);lx.fillRect(c.x-1,c.y,3,1);lx.fillRect(c.x,c.y-1,1,3)}}
  lx.globalAlpha=1}

// ---------- Impacts: one per weapon, growing with the hit (character lane, owner Nov 28) ----------
// No stock sparkle on any hit. Each weapon lands its own way, sized by how big the hit is next to your normal hit:
// fists kick up a dust puff, a sword leaves a short cut line, a dagger two quick nicks, a rapier a pinpoint glint, a mace
// a thud ring, a spear a streak out the far side, an arrow sticks in and quivers. Three sizes (IMP tier 0 normal, 1 big,
// 2 biggest). No flinch and no white flash on the target (owner: too intrusive). Looks only: nothing here touches rng().
let impForce=null; // filming and review only: {tier, crit} forces the next hits' size
function swingKind(a){if(a.shot)return hasBow()?'bow':null; // no bow: the thrown rock has its own hit marker (rockChips)
  if(a.bow&&!hasBow())return a.kind==='snare'?'stone':null; // no bow: the thrown rocks land with their own looks (rockVolley, ensnareToss)
  if(a.beam)return a.icon==='rock'?'stone':'dagger'; // Throw Stone's stone cracks on its own (rockChips), Throwing Knife nicks
  if(!weaponShown())return 'fist';const cw=CLASS_WEAPON[CLS];return cw?cw[0]:'fist'}
// Your normal hit on this mob: the main attack's average damage with your stats and its armor.
function normHit(m){const a0=ABI[loadout[0]];if(!a0||!a0.dmg)return 0;return at(a0.dmg)*(a0.melee||a0.bow?meleeMult():spellMult())*(1-m.def.armor)}
function hitTier(m,dmg){const n=normHit(m),r=n>0?dmg/n:1;return r>=2.4?2:r>=1.45?1:0}
// Called by hitMob for each of your direct hits. Only weapon swings that just started (this same moment) count.
function swingHit(m,dmg,crit){if(!logMute)rockTier(m,dmg,crit);const s=player.swing;if(!s||!s.wk||logMute)return;
  if(s.wk==='stone')return time===s.t0?s.del:undefined; // no weapon mark, but the number waits for the stone
  // A hit that comes a moment later still belongs to a pose with more landings (the double stab's second dagger), if the
  // pose has a landing left for it; everything else must land the same moment the move went off.
  const late=time-s.t0;if(late&&!(s.at&&s.hits.length<s.at.length&&late<=s.at[s.at.length-1]+0.05))return;
  let tier=hitTier(m,dmg);if(impForce){tier=impForce.tier;crit=!!impForce.crit}
  if(crit)tier=Math.min(2,tier+1); // a crit is simply a bigger hit, one size up (owner, v0.210: no separate crit glint)
  const au=player.aura;if(au&&au.t0===time)au.tier=Math.max(au.tier,tier);
  const n=s.hits.filter(x=>x===m).length;s.hits.push(m); // Flurry and the like: the second punch lands a beat later
  const dx=m.x-player.x,dy=m.y-player.y,d=Math.hypot(dx,dy)||1,img=IMG[m.def.img],h=Math.min(22,(img&&img.h)||14);
  const w=Math.min(10,((img&&img.w)||12)>>1),near={fist:1,mace:1,rapier:1,dagger:0.5}[n&&s.wk2?s.wk2:s.wk]||0; // fists, mace heads and the rapier's tip land on the near side; cuts and stabs mid-body
  const wk=n&&s.wk2?s.wk2:s.wk; // the double stab's second landing is the other hand
  fxo.push({k:'imp',wk:wk,m:m,ox:-dx/d*Math.max(0,w-3)*near,oy:-Math.round(h*0.5),ux:dx/d,uy:dy/d,dir:dx<0?-1:1,tier:tier,t:-Math.max(0,(n&&s.at&&s.at[n]!=null?s.at[n]:s.del+n*0.07)+(s.hop||0)-late),life:IMP_LIFE[wk][tier],sd:Math.random()*6});
  if(ATKT)return Math.max(0,(n&&s.at&&s.at[n]!=null?s.at[n]:s.del+n*0.07)+(s.hop||0)-late)} // ?atkt: how long your number waits for the strike frame (combat.js hitMob)
// The spear's puncture rims: a plus (reads as a dot), a 5x5 circle, a 7x7 circle.
const SPEAR_RING=[[[0,-1],[1,0],[0,1],[-1,0]],[[-1,-2],[0,-2],[1,-2],[2,-1],[2,0],[2,1],[1,2],[0,2],[-1,2],[-2,1],[-2,0],[-2,-1]],
  [[-1,-3],[0,-3],[1,-3],[2,-2],[3,-1],[3,0],[3,1],[2,2],[1,3],[0,3],[-1,3],[-2,2],[-3,1],[-3,0],[-3,-1],[-2,-2]]];
const IMP_LIFE={fist:[0.28,0.38,0.48],sword:[0.22,0.26,0.32],dagger:[0.2,0.24,0.3],rapier:[0.18,0.24,0.3],mace:[0.24,0.32,0.44],spear:[0.24,0.3,0.36],bow:[0.45,0.55,0.7]};
const ipx=(x,y)=>lx.fillRect(Math.round(x),Math.round(y),1,1);
function impDraw(f){if(f.t<0)return;
  // Rapier and mace land where the weapon's tip actually is on the strike frame (owner, v0.210), kept inside the body.
  if(!f.fix){f.fix=1;const pt=player.poseTip;if(pt&&(f.wk==='rapier'||f.wk==='mace')){const img=IMG[f.m.def.img],w=((img&&img.w)||12)>>1,h=(img&&img.h)||14;
    f.ox=Math.max(-w+1,Math.min(w-1,pt.x-f.m.x));f.oy=Math.max(-h+2,Math.min(-1,pt.y-f.m.y))}}const p=Math.min(1,f.t/f.life),T=f.tier,x=f.m.x+f.ox,y=f.m.y+f.oy,fade=Math.max(0,1-p);
  // Owner (Nov 28, v0.206): everything starts small at the normal size and works its way up.
  if(f.wk==='fist'){ // a dust puff: specks burst out and drift up; bigger hits throw more, farther, and a ring at the feet
    const n=[4,8,12][T],R=[2.5,5,8][T];
    if(p<0.35){lx.globalAlpha=(0.35-p)/0.35*0.9;lx.fillStyle='#d8ccb0';const z=T?T+1:1;lx.fillRect(Math.round(x)-(z>>1),Math.round(y)-(z>>1),z,z)} // the puff itself, for a moment
    for(let i=0;i<n;i++){const an=f.sd+i/n*6.283,r=1+R*Math.sqrt(p)*(i%2?0.7:1);lx.globalAlpha=fade;lx.fillStyle=i%3?'#c8bc9e':'#8a8070';ipx(x+Math.cos(an)*r,y+Math.sin(an)*r*0.7-p*2)}
    if(T===2){lx.fillStyle='#8a8070';for(let i=0;i<8;i++){const an=i/8*6.283,r=3+p*7;lx.globalAlpha=fade*0.6;ipx(f.m.x+Math.cos(an)*r,f.m.y+Math.sin(an)*r*0.35)}}}
  else if(f.wk==='sword'){ // a crescent slash mark on the body (owner, v0.208: a straight line read as part of the sword): it sweeps top to
    // bottom, bowing away from you, white over a dark edge so it reads on any colour; longer and thicker for bigger hits
    const R=[3,4,6][T],q=Math.min(1,p*4),n=[7,9,13][T],lit=fade*fade,bx=x+f.dir*(R-2);
    for(let j=0;j<n;j++){const u=j/(n-1);if(u>q)break;const an=-1.1+u*2.2,cx=bx-f.dir*R+f.dir*Math.cos(an)*R,cy=y+Math.sin(an)*R*1.1;
      lx.globalAlpha=lit*0.7;lx.fillStyle='#2a1a1a';ipx(cx+f.dir,cy);
      lx.globalAlpha=lit*(0.5+0.5*Math.sin(Math.PI*u));lx.fillStyle='#ffffff';ipx(cx,cy);if(T===2&&u>0.2&&u<0.8)ipx(cx-f.dir,cy)}}
  else if(f.wk==='dagger'){ // two quick sweeps that cross in an X: one down, then the other a beat later
    const L=[3,4,6][T],sw=(k,d)=>{const q=Math.min(1,Math.max(0,(p-k)*5)),n=Math.round(L*q);for(let i=0;i<n;i++){const j=i-(L-1)/2;lx.globalAlpha=fade*(0.5+0.5*i/L);ipx(x+j*d*f.dir,y+j)}};
    lx.fillStyle='#eef2fa';sw(0,1);sw(0.15,-1)}
  else if(f.wk==='rapier'){ // a pinpoint: one bright point that flares into a little star where the tip goes in
    const A=[1,1,2][T],g=p<0.3?p/0.3:fade/0.7;lx.fillStyle='#fff4f8';lx.globalAlpha=Math.min(1,g);ipx(x,y);
    for(let i=1;i<=A;i++){lx.globalAlpha=Math.min(1,g)*(T?1-i/(A+1.5):0.5);ipx(x-i,y);ipx(x+i,y);ipx(x,y-i);ipx(x,y+i)}
    if(T===2){lx.globalAlpha=Math.min(1,g)*0.45;ipx(x-1,y-1);ipx(x+1,y-1);ipx(x-1,y+1);ipx(x+1,y+1)}}
  else if(f.wk==='mace'){ // a small thud ring on the body where the mace head lands; the biggest knocks out a second ring and some dust
    const ring=(r,a)=>{lx.globalAlpha=a;const k=Math.max(6,Math.round(r*3.2));for(let i=0;i<k;i++){const an=i/k*6.283;ipx(x+Math.cos(an)*r,y+Math.sin(an)*r*0.55)}};
    lx.fillStyle='#e8e2cf';ring(1+[1.5,2.5,4.5][T]*Math.sqrt(p),fade);
    if(T===2&&p>0.2){const q=(p-0.2)/0.8;ring(1+7*Math.sqrt(q),(1-q)*0.5);lx.fillStyle='#8a8070';for(let i=0;i<5;i++){const an=i/5*6.283+f.sd;lx.globalAlpha=(1-q)*0.7;ipx(x+Math.cos(an)*(2+q*5),y+3-q*3+Math.sin(an))}}}
  else if(f.wk==='spear'){ // a puncture: a little round hole pops open where the point goes in (dark middle, pale rim), bigger for bigger
    // hits. Hand-placed pixel rings so even the smallest reads round, not square (owner, v0.208).
    const ring=SPEAR_RING[T];lx.globalAlpha=fade;lx.fillStyle='#e8eee8';for(const [ox,oy] of ring)ipx(x+ox,y+oy);
    if(p<0.65){lx.globalAlpha=(0.65-p)/0.65;lx.fillStyle='#1a1214';ipx(x,y);if(T===2){ipx(x+1,y);ipx(x-1,y);ipx(x,y+1);ipx(x,y-1)}}}
  else if(f.wk==='bow'){ // the arrow sticks in, tail out toward you, and quivers; bigger hits sink it deeper and shake it longer
    const wob=Math.round(Math.sin(f.t*55)*(1-p)*[1,1,1.5][T]),ux=-f.ux,uy=-f.uy*0.6,dep=T;lx.globalAlpha=p>0.75?(1-p)/0.25:1;
    lx.fillStyle='#9a7448';for(let i=1+dep;i<4+dep;i++)ipx(x+ux*(i-dep)+(i>2?wob:0)*-uy,y+uy*(i-dep)+(i>2?wob:0)*ux);
    lx.fillStyle='#e8e2cf';ipx(x+ux*4+wob*-uy,y+uy*4+wob*ux);
    if(T>=1&&p<0.35){lx.fillStyle='#d8d0bc';lx.globalAlpha=(0.35-p)/0.35;for(let i=0;i<T*2+1;i++){const an=f.sd+i*2.1;ipx(x+Math.cos(an)*(1+p*8),y+Math.sin(an)*(1+p*5))}}}
  lx.globalAlpha=1}
// Ability flair drawing (in the world, before the lighting, like the mob slashes).
function playerFxDraw(f){const p=f.t/f.life;
  if(f.k==='parc'){lx.fillStyle='#f2eee0';const base=f.dir>0?0:Math.PI; // a thin arc sweeping round in front, top to bottom
    for(let j=0;j<10;j++){const q=j/9;if(q>p*1.8)break;const an=base+(f.dir>0?1:-1)*(-1.2+q*2.4);lx.globalAlpha=Math.max(0,1-p)*(0.35+0.5*q);
      lx.fillRect(Math.round(f.x+Math.cos(an)*f.r),Math.round(f.y+Math.sin(an)*f.r*0.6),1,1)}lx.globalAlpha=1}
  else if(f.k==='pthrust'){lx.fillStyle='#fff4dc';const n=Math.round(3+p*4); // a short streak along the thrust
    for(let i=0;i<n;i++){lx.globalAlpha=Math.max(0,1-p)*(0.3+0.7*i/n);lx.fillRect(Math.round(f.x+f.ux*(i+p*4)),Math.round(f.y+f.uy*(i+p*4)),1,1)}lx.globalAlpha=1}}

// ---------- Bare-handed extras (character lane, owner Nov 28) ----------
// A Ranger with no bow throws a rock for Shoot: a small stone arcs from his hand to the target and cracks on it.
// v0.245 (owner): the landing has its own hit marker that grows with the hit like every other weapon: stone chips burst off
// the body and fall, with a puff of dust; swingHit sizes it (normal, big, biggest) the moment the hit lands.
let rockPend=null; // the rock in the air whose size the next hit on its target decides (looks only)
const ROCK_LIFE=[0.3,0.38,0.48];
function rockToss(t,o){const keep=rockPend,p=o||player,img=IMG[t.def&&t.def.img],h=Math.min(22,(img&&img.h)||14),w=Math.min(10,((img&&img.w)||12)>>1);
  const z=o?peerMuzzle(o,t):p8Muzzle(t)||[player.x+player.dir*7,player.y-12];
  rockPend={k:'rock',m:t,x0:z[0],y0:z[1],ox:(t.x<p.x?1:-1)*Math.max(0,w-3),oy:-Math.round(h*0.5),t:0,fl:0.16,tier:0,sd:Math.random()*6,dir:t.x<p.x?-1:1}; // ox: it cracks on the near side of the body
  rockPend.life=rockPend.fl+ROCK_LIFE[o?0:2];fxo.push(rockPend);if(o)rockPend=keep} // a teammate's (o): always the smallest marker, your own next hit doesn't size it
// The Warrior's Throw Stone: the same stone, leaving his hand when his arm comes over. o: you, or another player (js/net.js).
function stoneToss(t,o,b){const keep=rockPend;rockToss(t);const f=rockPend;f.t=-(b?b.w:STONE_WAIT);f.fl=STONE_FLY;f.life=STONE_FLY+ROCK_LIFE[2];
  const p=o||player,dx=t.x-p.x,dy=t.y-p.y,n=Math.hypot(dx,dy)||1;f.x0=b?b.x:p.x+dx/n*7;f.y0=b?b.y:p.y-11+dy/n*7;f.ox=(t.x<p.x?1:-1)*Math.abs(f.ox);f.dir=t.x<p.x?-1:1;
  if(o){f.life=STONE_FLY+ROCK_LIFE[0];rockPend=keep}}
// A Ranger with no bow throws his bow skills (arm.ske[id]): how long his wind-up takes (w) and where his hand is when it opens
// (x, y), read off the drawing, so what flies leaves that hand. null = no such drawing yet. o: you, or another player.
function bareThrow(id,x,y,o){const p=o||player,c=o?o.cls:CLS,K=p8Own(c,id)&&PLAYER_DIRS[c].arm.ske,M=K&&K[id],W=M&&M.rel&&M.v[p8Dir(x-p.x,y-p.y)];
  return W?{w:M.rel,x:p.x+W.out[0],y:p.y+W.out[1]}:null}
// Ensnaring Shot with no bow (owner, Dec 16: the bola never read): one stone, thrown hard from the knee. The snare shows as it
// does with a bow, the specks at the enemy's feet. Looks only: the hit and the snare happen at the press, the number waits.
function ensnareToss(t,o){const b=bareThrow('ensnare',t.x,t.y,o);if(b)stoneToss(t,o,b);else rockToss(t,o)}
// The Rogue's Throwing Knife (Dec 15): a small knife spinning through the air, leaving his hand when his drawn throw snaps out, in
// place of the old plain line; then it skips on to each mob it bounces to, one after the other, and their numbers wait for it too
// (swing.hop, swingHit). Only while his drawn throw is in (p8Own), else the line stays. o: you, or another player (js/net.js).
const KNIFE_FLY=0.18,KNIFE_HOP=0.11;
function knifeWait(o){const p=o||player,A=PLAYER_DIRS[o?o.cls:CLS].arm,armed=o?o.w:weaponShown();return(K=>K.rel||K.T[0])(!armed&&A.ske&&A.ske.knife||A.sk.knife)}
function knifeAt(t){const img=IMG[t.def&&t.def.img];return Math.round(Math.min(22,(img&&img.h)||14)*0.5)}
function knifeToss(t,o){const p=o||player,dx=t.x-p.x,dy=t.y-p.y,n=Math.hypot(dx,dy)||1;
  fxo.push({k:'knife',m:t,x0:p.x+dx/n*9,y0:p.y-9+dy/n*7,oy:-knifeAt(t),t:-knifeWait(o),life:KNIFE_FLY,dir:dx<0?-1:1})}
function knifeHop(a,b,i){fxo.push({k:'knife',m:b,x0:a.x,y0:a.y-knifeAt(a),oy:-knifeAt(b),t:-(knifeWait()+KNIFE_FLY+i*KNIFE_HOP),life:KNIFE_HOP,dir:b.x<a.x?-1:1})}
function knifeDraw(f){if(f.t<0)return;const p=Math.min(1,f.t/f.life),x=f.x0+(f.m.x-f.x0)*p,y=f.y0+(f.m.y+f.oy-f.y0)*p-Math.sin(Math.PI*p)*2,
    a=Math.floor(f.t/0.03)*Math.PI/4*f.dir,c=Math.round(Math.cos(a)),s=Math.round(Math.sin(a)); // an eighth of a turn at a time, so it stays crisp
  lx.fillStyle='#0b0a0f';for(let i=-2;i<=3;i++){ipx(x+c*i-1,y+s*i);ipx(x+c*i+1,y+s*i);ipx(x+c*i,y+s*i-1);ipx(x+c*i,y+s*i+1)}
  for(let i=-2;i<=3;i++){lx.fillStyle=i<0?'#8a5c38':i===0?'#8d8692':i===3?'#ffffff':'#d8d4e2';ipx(x+c*i,y+s*i)}}
// Hide: with his drawn crouch he fades out while he sinks into his cape, instead of going see-through all at once. Looks only.
function hideFade(o){const q=o.pose,cls=o.cls||CLS;if(!q||q.ab!=='hide'||!p8Own(cls,'hide'))return 0.4;
  return Math.max(0.4,1-0.6*Math.max(0,time-q.t0-0.14)/0.3)}
function rockTier(m,dmg,crit){if(!rockPend||rockPend.m!==m)return;let T=hitTier(m,dmg);if(impForce){T=impForce.tier;crit=!!impForce.crit}
  if(crit)T=Math.min(2,T+1);rockPend.tier=T;rockPend.life=rockPend.fl+ROCK_LIFE[T];rockPend=null}
// The rock's hit marker at (x,y), q = 0..1 through it, T = size. Grey chips (dark, mid, light stone) fly out away from
// the thrower and drop; a tan dust puff for a moment; the biggest also kicks a dust ring at the feet (fy).
function rockChips(x,y,T,q,sd,dir,fy,fx){const n=[5,8,12][T],R=[3,5,8][T],fade=Math.max(0,1-q),cols=['#d6d2dc','#a8a6b0','#d6d2dc','#8a8892'];
  // light stone greys: the hit lands on dark bodies at night, so the chips must be the bright side of the rock
  if(q<0.3){lx.globalAlpha=(0.3-q)/0.3*0.9;lx.fillStyle='#e0d4b4';const z=T+2;lx.fillRect(Math.round(x)-(z>>1),Math.round(y)-(z>>1),z,z)}
  for(let i=0;i<n;i++){const an=sd+i/n*6.283,sp=R*(i%2?0.65:1),cx=Math.cos(an)*sp+dir*R*0.35,cy=Math.sin(an)*sp*0.6;
    lx.globalAlpha=fade;lx.fillStyle=cols[i%4];ipx(x+cx*Math.sqrt(q),y+cy*Math.sqrt(q)+q*q*(3+T*2))}
  if(T===2&&fy!=null){lx.fillStyle='#8a8070';for(let i=0;i<8;i++){const an=i/8*6.283,r=3+q*7;lx.globalAlpha=fade*0.6;ipx(fx+Math.cos(an)*r,fy+Math.sin(an)*r*0.35)}}
  lx.globalAlpha=1}
function rockDraw(f){if(f.t<0)return;const m=f.m,tx=m.x+f.ox,ty=m.y+f.oy,p=Math.min(1,f.t/f.fl);
  if(p<1){const x=Math.round(f.x0+(tx-f.x0)*p),y=Math.round(f.y0+(ty-f.y0)*p-Math.sin(Math.PI*p)*5);
    // v0.199 (owner: a fist-coloured blob popped up): the stone is grey with a dark outline, not tan, so it never reads as a second fist
    lx.fillStyle='#14121a';lx.fillRect(x-1,y-1,4,4);lx.fillStyle='#7a7882';lx.fillRect(x,y,2,2);lx.fillStyle='#a8a6b0';lx.fillRect(x,y,1,1);return}
  if(f===rockPend)rockPend=null; // landed without a hit (missed or resisted): smallest marker
  rockChips(tx,ty,f.tier,(f.t-f.fl)/(f.life-f.fl),f.sd,f.dir,m.y,m.x)}
// Where a thrown handful leaves (before its throw was drawn): out from his chest toward the spot in 8 directions, a little above it; else the old side spot.
function handOut(x,y,o){const p=o||player,z=!p8Own('ranger','ensnare')?null:o?peerMuzzle(o,{x:x,y:y}):p8Muzzle({x:x,y:y}); // once his throws are drawn in 8 directions
  return z?[z[0],z[1]-3]:[p.x+p.dir*7,p.y-12]}
// Volley with a bow (P8b, Dec 15; the owner wanted it to clearly go up, then rain down): three arrows climb off the bow in
// quick succession (VUP.at = the releases in his drawing), then a handful falls across the circle and lands on each damage
// tick (once a second), sticking for a moment. Looks only: Math.random, never rng(). g: your circle (the rain stops with it).
const VUP={at:[0.13,0.28,0.43],fly:0.34,h:78,n:6,fall:0.2,stick:0.4};
function arrowVolley(gx,gy,r,dur,g,o){const p=o||player,dx=gx-p.x,dy=gy-p.y,d=Math.hypot(dx,dy)||1,st=[];
  for(let k=1;k<=Math.floor(dur);k++)for(let i=0;i<VUP.n;i++){const an=(i+Math.random()*0.8)/VUP.n*6.283,q=r*(i%2?fr(0.55,0.85):fr(0.1,0.45));
    st.push({x:gx+Math.cos(an)*q,y:gy+Math.sin(an)*q*0.6,w:k+(i%3)*0.05})}
  const c=o?o.cls:CLS,W=p8Own(c,'volley')&&PLAYER_DIRS[c].arm.sk.volley.v[p8Dir(dx,dy)].up||[dx/d*4,-20]; // up: where his bow hand is, from his feet
  fxo.push({k:'avol',x0:p.x+W[0],y0:p.y+W[1],ux:dx/d*0.35,st:st,g:g||null,t:0,life:Math.floor(dur)+0.1+VUP.stick})}
function arrowVolleyDraw(f){const px=(x,y,c)=>{lx.fillStyle=c;lx.fillRect(Math.round(x),Math.round(y),1,1)};
  VUP.at.forEach(w=>{const p=(f.t-w)/VUP.fly;if(p<0||p>1)return;const y=f.y0-VUP.h*p,x=f.x0+f.ux*VUP.h*p;lx.globalAlpha=p>0.7?(1-p)/0.3:1; // climbing out of sight
    px(x,y,'#d8dde4');for(let i=1;i<5;i++)px(x-f.ux*i,y+i,'#9a7448');px(x-f.ux*5,y+5,'#e8e2cf')});
  lx.globalAlpha=1;if(f.g&&!grounds.includes(f.g)&&f.t<f.life-0.6)return;
  f.st.forEach(s=>{const e=f.t-s.w+VUP.fall;if(e<0||e>VUP.fall+VUP.stick)return;const up=Math.max(0,1-e/VUP.fall)*46;
    if(up>0){lx.globalAlpha=0.35;px(s.x,s.y,'#000')}lx.globalAlpha=e>VUP.fall+VUP.stick*0.6?0.5:1;
    if(up>0)px(s.x,s.y-up,'#d8dde4');for(let i=1;i<4;i++)px(s.x,s.y-up-i,'#9a7448');px(s.x,s.y-up-4,'#e8e2cf')});lx.globalAlpha=1}
// Volley with no bow (owner, Nov 29; v0.245: four, not five): small stones (3x3, half the Shoot rock) leave his hand a beat
// apart, arc high over the area and land spread across it, each cracking into the smallest rock hit marker, with a dot of
// shadow below it in the air. Looks only: the landing spots use Math.random, never rng(), and the damage is the area's as always.
const RVOL={n:4,gap:0.04,fl:0.24,arc:9,dust:ROCK_LIFE[0]};
function rockVolley(gx,gy,r,o){const b=bareThrow('volley',gx,gy,o),z=b?[b.x,b.y]:handOut(gx,gy,o),x0=z[0],y0=z[1],st=[]; // b: they leave when his arm comes through
  for(let i=0;i<RVOL.n;i++){const an=(i/RVOL.n)*Math.PI*2+Math.random()*0.9,d=r*(i?fr(0.3,0.7):0.1);
    st.push({tx:gx+Math.cos(an)*d,ty:gy+Math.sin(an)*d*0.6,w:i*RVOL.gap,arc:RVOL.arc+fr(-2,2),sd:Math.random()*6})}
  fxo.push({k:'rvol',x0:x0,y0:y0,fy:(o||player).y,st:st,t:b?-b.w:0,life:RVOL.n*RVOL.gap+RVOL.fl+RVOL.dust})}
function rockVolleyDraw(f){f.st.forEach(s=>{const e=f.t-s.w;if(e<0)return;
  if(e<RVOL.fl){const p=e/RVOL.fl,gx=f.x0+(s.tx-f.x0)*p,gyl=(f.fy+(s.ty-f.fy)*p),x=Math.round(f.x0+(s.tx-f.x0)*p),y=Math.round(f.y0+(s.ty-f.y0)*p-Math.sin(Math.PI*p)*s.arc);
    lx.globalAlpha=0.35;lx.fillStyle='#000';lx.fillRect(Math.round(gx),Math.round(gyl),2,1);lx.globalAlpha=1; // shadow on the ground
    lx.fillStyle='#14121a';lx.fillRect(x-1,y-1,3,3);lx.fillStyle='#a8a6b0';lx.fillRect(x,y,1,1);return}
  const q=(e-RVOL.fl)/RVOL.dust;if(q<1)rockChips(Math.round(s.tx),Math.round(s.ty)-1,0,q,s.sd,0,null,0)})}
// The Bard whistles his songs (owner, Nov 28; no instrument needed). Tiny notes (2x3: a stem and a head, the smallest that
// still reads as a note) come from his mouth in the song's colour, drift up and fade. Starting a song whistles two notes;
// while songs play, a single quieter note slips out every few seconds (an idle tune, not a show). Later the notes can grow
// with the song's mana cost, like the staff glow (board card).
function songNote(a,quiet,delay,o){const p=o||player;fxo.push({k:'wnote',x:p.x+p.dir*4,y:p.y-12,dir:p.dir,col:a.col,t:-(delay||0),life:quiet?1.2:1.0,s:Math.random()*6,q:!!quiet})}
function songNotes(a,n){for(let i=0;i<n;i++)songNote(a,false,i*0.22);
  // With a lute (owner, Nov 28): a new song brings the lute back to his hands for a short strum, even mid-fight.
  if(spellMove(CLS,skillMove(a)))return; // his 8-direction strum or whistle is already playing (animPlayer)
  if(CLS==='bard'&&inv.equip.offhand&&ITEMS[inv.equip.offhand]){player.strumT=time+0.5;player.pose={k:'strum',t0:time,T:[0.3,0.2]}}}
function whistleIdle(dt){const s=player.songs;if(!s||!s.length||player.dead||player.fd>0){player.whT=1.5;return}
  player.whT=(player.whT||2)-dt;if(player.whT<=0){player.whT=fr(2.5,5);songNote(ABI[s[Math.floor(Math.random()*s.length)]],true)}}
// Teammates' songs (MP1, owner Dec 15): the same quiet notes now and then while theirs play.
function peerNotes(dt){peersHere().forEach(p=>{const s=p.songs;if(!s||!s.length||p.fd){p.whT=1.5;return}
  p.whT=(p.whT||2)-dt;if(p.whT<=0){p.whT=fr(2.5,5);const a=clsAb(p.cls,s[Math.floor(Math.random()*s.length)]);if(a)songNote(a,true,0,p)}})}
function noteDraw(f){if(f.t<0)return;const p=f.t/f.life,x=Math.round(f.x+f.dir*p*3+Math.sin(f.s+p*5)),y=Math.round(f.y-p*(f.q?5:7));
  lx.globalAlpha=Math.max(0,p<0.15?p/0.15:1-(p-0.15)/0.85)*(f.q?0.65:1);lx.fillStyle=f.col;
  lx.fillRect(x+1,y,1,3);lx.fillRect(x,y+2,1,1); // stem and head: a quarter note
  lx.globalAlpha=1}

// A Ranger's arrow (owner, Nov 28): leaves the bow at the release (after the draw) and flies straight and fast to the
// target: a 4-pixel shaft with a steel head (tinted for a special shot, e.g. Ensnaring Shot's teal), then it's gone.
const ARROW_T=0.12; // seconds the arrow is in the air
const peerMuzzle=(p,t)=>{const dx=t.x-p.x,dy=t.y-p.y,n=Math.hypot(dx,dy)||1;return[p.x+dx/n*8,p.y-9+dy/n*7]}; // where a teammate's shot leaves (same spot as p8Muzzle)
// low: a move drawn down on one knee (arm.sk[id].low, the Ranger's Ensnaring Shot) holds the bow that many pixels lower.
function arrowFly(t,tint,o){const m=o?peerMuzzle(o,t):p8Muzzle(t)||[player.x+player.dir*8,player.y-11],p=(o||player).pose,c=o?o.cls:CLS;
  if(p&&p.t0===time&&p.ab&&p8Own(c,p.ab)&&(o||p8Muzzle(t)))m[1]+=PLAYER_DIRS[c].arm.sk[p.ab].low||0;
  fxo.push({k:'arrow',x0:m[0],y0:m[1],tx:t.x,ty:t.y-6,t:-RSHOT[0],life:ARROW_T,col:tint||'#d8dde4'})}
function arrowDraw(f){if(f.t<0)return;const p=Math.min(1,f.t/f.life),dx=f.tx-f.x0,dy=f.ty-f.y0,d=Math.hypot(dx,dy)||1,ux=dx/d,uy=dy/d,
  x=f.x0+dx*p,y=f.y0+dy*p;lx.fillStyle='#9a7448';for(let i=1;i<4;i++)lx.fillRect(Math.round(x-ux*i),Math.round(y-uy*i),1,1);
  lx.fillStyle=f.col;lx.fillRect(Math.round(x),Math.round(y),1,1);lx.fillStyle='#e8e2cf';lx.fillRect(Math.round(x-ux*4),Math.round(y-uy*4),1,1)}

// ---------- Spell bolts (Art, owner Nov 29: "spell bolts come out of the staff, Magician first, then all casters") ----------
// One system for every spell that throws a bolt (a non-weapon ability with a beam colour: Thornlash, Lifetap, Holy Light,
// Mind Lash, Smite Undead, Siphon, Harm Touch, Frost Bolt, Shatter, Fireball, Elemental Lash). The bolt leaves on the cast
// pose's strike frame from the weapon's top as it is drawn that frame (render.js boltTip: the staff or scepter head, facing
// and the pose's tilt included; the hand with no weapon; the weapon hand for knights, who have no cast pose), flies to the
// target's middle, following it as it moves, and always lands; the spell's sparks at the target wait inside the bolt and
// burst where it lands. Size grows with the spell's mana like the staff glow (glowLv: its cost at your level). Looks only: the damage, its
// timing and every rng() roll are unchanged (the sparks are made at the cast as before, only shown later).
const SBOLT={spd:300,min:0.07,max:0.32,imp:0.22,core:[1,1,2],glow:[3,4,6],trail:[3,4,6],light:[10,14,20]}; // px/s, seconds, px
let boltNew=null; // the bolt made by the spell going off right now (boltHold takes the target's sparks into it)
// Where a mob's middle is (where a bolt lands): half its picture up from the feet, hovering ones a little higher.
function boltAim(m){if(!m.def)return{x:m.x,y:m.y-6};const img=IMG[m.def.img],h=(img&&img.h)||14;return{x:m.x,y:m.y+1-Math.round(h/2)-(m.def.float?5:0)}}
function isSpellBolt(a){return !!(a&&a.beam&&!a.melee&&!a.shot&&!a.bow)}
// src: who casts (you, or another player's figure), m: the target (a mob, or a fixed {x,y}). Returns the bolt or null.
function spellBolt(src,m,col,tier){if(logMute||!m)return null;const P=src.pose,del=P&&P.t0===time?(P.k==='cast'?(P.T||PPOSE.cast)[0]:P.rel||0):0; // rel: the cast hold's release, or a spell's own move
  const f={k:'sbolt',src:src,m:m,col:col,tier:tier||0,t:-del,life:9,hold:[],holdF:[],mx:m.x,my:m.y,sx:src.x,sy:src.y,k0:parts.length,f0:floats.length,z:zoneId};fxo.push(f);return f}
// Called right after the spell's own effects: the sparks it just made around the target go into the bolt until it lands.
function boltHold(){const f=boltNew;boltNew=null;if(!f||f.go)return;const m=f.m,img=m.def&&IMG[m.def.img],h=(img&&img.h)||14;
  for(let i=parts.length-1;i>=f.k0;i--){const p=parts[i];if(Math.abs(p.x-m.x)<16&&p.y>m.y-h-8&&p.y<m.y+8){f.hold.push(p);parts.splice(i,1)}}
  boltTakeFloats(f,f.f0)}
// Damage numbers wait for the bolt too (owner, Nov 29: "now we'll know a brighter spell will mean a crit"). The numbers the
// spell just made over the target (its damage, crit styling, RESIST-type words) come out of the float list and are put back
// when the bolt lands; a Lifetap's heal number over the caster waits the same way. Only the text waits: the damage itself,
// the log line and every roll happened at the cast as before. k0: where in the float list this spell's numbers start.
function boltTakeFloats(f,k0){const m=f.m,s=f.src;
  for(let i=floats.length-1;i>=k0;i--){const q=floats[i],onM=Math.abs(q.x0-m.x)<16&&q.y0>m.y-40&&q.y0<m.y+8,
    onS=f.tap&&s&&/^\+\d/.test(q.txt)&&Math.abs(q.x0-s.x)<16&&q.y0>s.y-40&&q.y0<s.y+8;
    if(onM||onS){q.on=onM?'m':'s';f.holdF.unshift(q);floats.splice(i,1)}}}
// Another player's hit reaching the host (js/net.js authIn) after their bolt took off: its number waits in that bolt.
function boltCatchAlly(p,m,k0){if(k0>=floats.length)return;for(let i=fxo.length-1;i>=0;i--){const f=fxo[i];
  if(f.k==='sbolt'&&f.src===p&&f.m===m&&!f.landed){boltTakeFloats(f,k0);return}}}
// Put the waiting numbers up where they land: moved along with the target (or the caster) since the cast, spaced out
// against what is on screen now. Dropped if you changed zone mid-flight.
function boltFloats(f){const L=f.holdF;f.holdF=[];if(zoneId!==f.z)return;
  L.forEach(q=>{const sm=q.on==='m',e=sm?f.m:f.src,dx=e.x-(sm?f.mx:f.sx),dy=e.y-(sm?f.my:f.sy);
    floatText(q.x0+dx,q.y0+dy,q.txt,q.col,q.big,q.big?null:q.kind)})}
function boltPos(f,t){const a=boltAim(f.m),p=Math.max(0,Math.min(1,t/f.fl));return{x:f.x0+(a.x-f.x0)*p,y:f.y0+(a.y-f.y0)*p}}
function boltTick(f){
  if(!f.go&&f.t>=0){const s=f.src.boltTip||{x:f.src.x+(f.src.dir||1)*6,y:f.src.y-10},a=boltAim(f.m);f.go=1;f.x0=s.x;f.y0=s.y;
    f.fl=Math.max(SBOLT.min,Math.min(SBOLT.max,Math.hypot(a.x-s.x,a.y-s.y)/SBOLT.spd));f.life=f.fl+SBOLT.imp;f.t=0}
  if(f.go&&!f.landed&&f.t>=f.fl){f.landed=1;const a=boltAim(f.m);f.ix=a.x;f.iy=a.y;
    if(zoneId===f.z){const dx=f.m.x-f.mx,dy=f.m.y-f.my;f.hold.forEach(p=>{p.x+=dx;p.y+=dy;parts.push(p)})}f.hold=[];boltFloats(f)}}
// A crit (owner, Nov 29: "a brighter spell will mean a crit"; hitMob marks the bolt) flies one size up (the top size gets a
// thicker core), with a wider, full-strength glow, a white tail tip, and lands with a full 8-point star and a longer flash.
// f.tier is the smooth size (glowLv): the pixel sizes step on its whole part, the glow around the bolt grows smoothly.
function boltDraw(f){if(!f.go)return;const C=f.crit?1:0,T=Math.min(2,Math.floor(f.tier)+C),big=C&&f.tier>=2?1:0,gr=Math.round(C?SBOLT.glow[T]:tierAt(SBOLT.glow,f.tier)),px=(x,y,s)=>lx.fillRect(Math.round(x)-(s>>1),Math.round(y)-(s>>1),s,s);
  if(!f.landed){const q=boltPos(f,f.t),r=gr+C*2;
    lx.globalCompositeOperation='lighter';lx.globalAlpha=C?1:0.75;lx.drawImage(castGlowStamp(r,f.col),Math.round(q.x)-r,Math.round(q.y)-r);lx.globalCompositeOperation='source-over';
    lx.fillStyle=f.col;const n=SBOLT.trail[T]+C*2;for(let i=n;i>=1;i--){const b=boltPos(f,f.t-i*0.012);lx.globalAlpha=0.85*(1-i/(n+1));px(b.x,b.y,i<=1+C&&T===2?2:1)} // a fading tail
    if(C){lx.fillStyle='#fffbe8';lx.globalAlpha=0.8;const b=boltPos(f,f.t-0.012);px(b.x,b.y,1);lx.fillStyle=f.col}
    lx.globalAlpha=1;px(q.x,q.y,SBOLT.core[T]+2+big);lx.fillStyle='#fffbe8';px(q.x,q.y,SBOLT.core[T]+big);return} // spell-coloured body, white-hot core
  // Lands: a quick flash on the target and a small star of the spell's colour opening out and fading.
  const e=(f.t-f.fl)/SBOLT.imp;if(e>=1)return;const a=zoneId===f.z?boltAim(f.m):{x:f.ix,y:f.iy},r=gr+1+C*2;
  lx.globalCompositeOperation='lighter';lx.globalAlpha=(C?1:0.8)*(1-e);lx.drawImage(castGlowStamp(r,f.col),Math.round(a.x)-r,Math.round(a.y)-r);lx.globalCompositeOperation='source-over';
  const R=1+e*(2+T*1.5+C);lx.fillStyle=f.col;lx.globalAlpha=1-e;
  for(let i=0;i<8;i++){const an=i/8*6.283;if(T===0&&i%2)continue;px(a.x+Math.cos(an)*R,a.y+Math.sin(an)*R*0.8,1)}
  if(e<0.4+C*0.2){lx.fillStyle='#fffbe8';lx.globalAlpha=1-e/(0.4+C*0.2);px(a.x,a.y,(T?2:1)+C)}lx.globalAlpha=1}
// Bolts in the air light the ground under them as they fly (render.js lights).
function boltLights(){const L=[];for(let i=0;i<fxo.length;i++){const f=fxo[i];if(f.k!=='sbolt'||!f.go||f.t>f.fl+0.08)continue;
  const q=f.landed?{x:f.ix,y:f.iy}:boltPos(f,f.t);L.push({x:q.x,y:q.y,r:tierAt(SBOLT.light,f.tier)+(f.crit?6:0),w:0,steady:1})}return L.concat(finLights())} // + the finale's souls (js/malrec_finale.js)

/* ---------- Player death fall (Art card A, owner Nov 29: "everyone dies the same"; numbers in js/data/sprites.js PDEATH) ----------
   One fall for all 14 classes, built from each player picture's own standing frame (gear colours, weapon and off hand
   included), so nothing is drawn per class and every pixel is the real one, never shrunk or squashed:
   0 hit: standing, knocked back 1 px;  1 buckle: the knees give (the crouch: the feet tuck, the body drops 4 px);
   2 topple: still crouched, the body tipping backward (each row slid back 1 px per 2 rows up, the slanted-staff trick, so
   no pixel is lost); 3 land: lying flat, 1 px up, a puff of dust; 4 lying still until you respawn.
   Lying = the standing picture turned a square quarter turn (exact), head away from where you faced: you fall on your back,
   away from what killed you. Separate from Feign Death (the Monk's hand-drawn roll and lie, js/anim.js monkLie, and the
   crouch the other feigners use): those are a choice and you get up; this one stays down.
   Others see the same fall: js/net.js already sends 'dead'; peerUpsert notes when they went down (o.deadT). */
function deathImgs(img){if(img._death)return img._death;const W=img.w,H=img.h,by=img.by||0,src=img.c;
  const mkc=(w,h,fn)=>{const c=document.createElement('canvas');c.width=w;c.height=h;fn(c.getContext('2d'));
    const f=document.createElement('canvas');f.width=w;f.height=h;const fg=f.getContext('2d');fg.translate(w,0);fg.scale(-1,1);fg.drawImage(c,0,0);return{c:c,f:f,w:w,h:h}};
  // Topple: the crouch (all but the bottom 4 rows, 4 px lower), each row slid back (to the left: the picture faces right).
  const ch=H-4-by,lean=PDEATH.lean,sh=j=>Math.floor((ch-1-j)/lean),L=sh(0);
  const top=mkc(W+L,H-by,g=>{for(let j=0;j<ch;j++)g.drawImage(src,0,j,W,1,L-sh(j),j+4,W,1)});top.ax=(W>>1)+L;
  // Lying: turned a quarter turn counter-clockwise (head to the left, feet to the right), the weapon below the feet trimmed off.
  const ly=mkc(H-by,W,g=>{g.translate(0,W);g.rotate(-Math.PI/2);g.drawImage(src,0,0,W,H-by,0,0,W,H-by)});
  ly.ax=Math.round((H-by)*PDEATH.mid);
  return img._death={top:top,ly:ly}}
// Which frame of the fall o (you or another player) is on: 0..3, then 4 (lying) for good.
function deathFrame(o){if(o.deadT==null)o.deadT=time;let e=time-o.deadT,i=0;const T=PDEATH.t;while(i<T.length&&e>=T[i]){e-=T[i];i++}return i}
// Draws a fallen player at their spot, with their shadow. img: their picture (playerImg / peerImg).
function deathDraw(o,img){if(!img||!img.c)return;const i=deathFrame(o),dir=o.dir<0?-1:1,x=Math.round(o.x),y=Math.round(o.y);
  if(i<2){shadow(x,y,5);drawSprite(img,x-dir,y+1,dir,0,i===1);return}
  const D=deathImgs(img);
  if(i===2){const P=D.top;shadow(x-dir*2,y,6);lx.drawImage(dir<0?P.f:P.c,dir<0?x-(P.w-1-P.ax)+1:x-P.ax-1,y+1-P.h);return}
  if(i===3&&o._dust!==o.deadT){o._dust=o.deadT;fxBits(x-dir*4,y-1,PDEATH.dust,6,12,3,0.6)} // the body hits the ground
  const P=D.ly,up=i===3?1:0;shadow(x,y,PDEATH.shadow);
  lx.drawImage(dir<0?P.f:P.c,dir<0?x-(P.w-1-P.ax):x-P.ax,y+PDEATH.dy-P.h-up)}

/* ---------- Death souls (owner picked take B "echo of you", Nov 29; looks in js/data/sprites.js SOUL_*) ----------
   Your soul: full colour, a 1-px bob on a 1.6 s cycle, the wisp tail flickering every 0.2 s, hovering 3 px up over a small
   pale-blue pool of light (3 stepped rings added to the ground, plus a small cool light in the darkness, render.js).
   Another player's soul: drawn at 50% strength (draft 40%; owner Nov 29: a teeny bit brighter, still clearly dim), bob and flicker 1.5x slower, no ground light. One colour for everyone.
   Drawn after the darkness (render.js), so it glows in the darkest crypt. The rules are in js/combat.js (soulDrop). */
let SOUL_IMGS=null,SOUL_POOL=null;
function soulImgs(){if(SOUL_IMGS)return SOUL_IMGS;
  SOUL_IMGS=SOUL_FR.map(rows=>{const c=document.createElement('canvas');c.width=rows[0].length;c.height=rows.length;const g=c.getContext('2d');
    rows.forEach((r,y)=>{for(let x=0;x<r.length;x++){const k=r[x];if(k==='.')continue;g.fillStyle=SOUL_PAL[k];g.fillRect(x,y,1,1)}});return c});
  // The ground pool, made once at full and at the dimmer strength it has while the soul is at the top of its bob.
  SOUL_POOL=[1,0.85].map(k=>{const c=document.createElement('canvas');c.width=15;c.height=6;const g=c.getContext('2d'),L=SOUL_FX.light;
    for(let dy=-3;dy<3;dy++)for(let dx=-7;dx<=7;dx++){const d=(dx/6.5)*(dx/6.5)+((dy+0.5)/2.6)*((dy+0.5)/2.6),ring=d<0.15?3:d<0.45?2:d<1?1:0;if(!ring)continue;
      const a=ring*k;g.fillStyle='rgb('+Math.round(L[0]*a)+','+Math.round(L[1]*a)+','+Math.round(L[2]*a)+')';g.fillRect(dx+7,dy+3,1,1)}
    return c});
  return SOUL_IMGS}
// The soul's frame and bob at a moment (slow: 1 for yours, SOUL_FX.slow for someone else's).
function soulPose(t,slow){const F=SOUL_FX;return{fr:Math.floor(t/(F.flick*slow))%4,bob:F.bob[Math.floor(t/(F.step*slow))%16]}}
// One soul standing on the ground at (x, y): mine = full with its ground light, else the faint view.
// rise: 0..1 as a new soul comes up out of the ground (3 steps: see-through and 2 px low, to full), 1 once it's up.
// Card A (Nov 29): a new soul now rises out of the fallen body: hidden while the body falls (PDEATH.soul.wait), then it
// comes up from inside the body (from px low), fast then slowing into its hover, fading in over 3 steps.
function soulOne(x,y,mine,t,rise){const im=soulImgs(),F=SOUL_FX,P=soulPose(t,mine?1:F.slow),c=im[P.fr],R=PDEATH.soul,e=rise==null||rise===1?Infinity:rise*F.rise;
  if(e<R.wait)return;const p=Math.min(1,(e-R.wait)/R.up),st=Math.min(3,1+Math.floor(p*3)),low=Math.round(R.from*(1-p)*(1-p));
  x=Math.round(x);y=Math.round(y)+low;
  if(mine){lx.globalCompositeOperation='lighter';lx.globalAlpha=st/3;lx.drawImage(SOUL_POOL[P.bob>-2?0:1],x-7,y-low-3);lx.globalAlpha=1;lx.globalCompositeOperation='source-over'}
  lx.globalAlpha=(mine?1:F.faint)*st/3;lx.drawImage(c,x-(c.width>>1),y-F.hover-c.height+P.bob);lx.globalAlpha=1}
// The pickup: it leans away, rushes into the chest of whoever took it (two faint copies behind it), a tiny 2-frame flash,
// then 5 motes rise off them for about a second. a: 1 for yours, faint for someone else's.
function soulPickFx(x,y,who,a){soul.fx.push({x:Math.round(x),y:Math.round(y),who:who,t0:time,a:a,z:zoneId})}
function soulPickDraw(f){const F=SOUL_FX,e=time-f.t0,c=soulImgs()[0],w=c.width,h=c.height,A=f.a,W=f.who;
  const cx=Math.round(W.x),cy=Math.round(W.y)-10,x0=f.x-(w>>1),y0=f.y-F.hover-h; // the chest, and where the soul hung
  const blit=(x,y,al)=>{lx.globalAlpha=al*A;lx.drawImage(c,Math.round(x),Math.round(y))};
  const dot=(x,y,col,al)=>{lx.globalAlpha=al*A;lx.fillStyle=col;lx.fillRect(Math.round(x),Math.round(y),1,1)};
  const at=k=>[x0+(cx-(w>>1)-x0)*k,y0+(cy-(h>>1)-y0)*k];
  const rushT=F.rush.length*F.rushStep,P=SOUL_PAL;
  if(e<F.lean){blit(x0+1,y0+1,1)} // leans away (anticipation)
  else if(e<F.lean+rushT){const i=Math.min(F.rush.length-1,Math.floor((e-F.lean)/F.rushStep)),k=F.rush[i];
    F.rush.slice(0,i).slice(-2).forEach((kk,j)=>{const p=at(kk);blit(p[0],p[1],0.25+0.15*j)});
    const p=at(k);blit(p[0],p[1],k<1?1:0.6)}
  else if(e<F.lean+rushT+F.flash){[[0,0],[1,0],[-1,0],[0,1],[0,-1]].forEach(d=>dot(cx+d[0],cy+d[1],P.w,1));[[2,0],[-2,0],[0,2],[0,-2]].forEach(d=>dot(cx+d[0],cy+d[1],P.l,0.8))}
  else if(e<F.lean+rushT+2*F.flash){dot(cx,cy,P.l,0.9);[[3,0],[-3,0],[0,3],[0,-3],[2,2],[-2,2],[2,-2],[-2,-2]].forEach(d=>dot(cx+d[0],cy+d[1],P.b,0.7))}
  else{const t=Math.floor((e-F.lean-rushT-2*F.flash)/F.mote);if(t>=F.motes)return false;
    F.moteAt.forEach(d=>{if(t<Math.floor(Math.abs(d[1])/2))return;const al=Math.max(0,1-t/F.motes);dot(cx+d[0]+Math.floor(t/6)*(d[0]>0?1:-1),cy-2-d[1]-t,al>0.5?P.l:P.b,al)})}
  lx.globalAlpha=1;return true}
// Every frame, after the darkness: your souls, other players' recent souls (faint), and pickups playing.
function soulDraw(){
  soul.list.forEach(s=>{if(s.z===zoneId)soulOne(s.x,s.y,true,time,s.bornT!=null?(time-s.bornT)/SOUL_FX.rise:1)}); // every soul you have out (owner: keep them all)
  if(net.state==='on')peers.forEach(p=>(p.souls||[]).forEach(q=>{if(q.z===zoneId&&time-q.at<SOUL_SEEN)soulOne(q.x,q.y,false,time-q.at,q.born?(time-q.at)/SOUL_FX.rise:1)}));
  soul.fx=soul.fx.filter(f=>f.z===zoneId&&soulPickDraw(f))}
// The soul by another player's name (owner, Nov 29 late): while they have a soul (XP) on the ground, a little soul hangs just
// right of their name, so others know they could help them back. The soul's own picture at one screen pixel per pixel
// (k = the HUD's text size, td), a little see-through, with the same tail flicker and 1-px bob as the faint soul.
// x: its left edge; y: the name's middle. Drawn on the HUD layer (render.js, names and bars).
function peerSoulMark(x,y,k){const P=soulPose(time,SOUL_FX.slow),c=soulImgs()[P.fr],q=Math.max(1,Math.round(k));
  cx.save();cx.imageSmoothingEnabled=false;cx.globalAlpha=SOUL_FX.mark;
  cx.drawImage(c,Math.round(x),Math.round(y-c.height*q/2+P.bob*q),c.width*q,c.height*q);cx.restore()}
// Your soul lights the ground a little in the darkness (render.js lights); someone else's faint one gives no light.
function soulLights(){return soul.list.filter(s=>s.z===zoneId).map(s=>({x:s.x,y:s.y-2,r:10,w:0,c:16}))}

/* ---------- Level up and quest moments (PLAY2, owner Dec 17) ---------- */
// Level up: confetti bursting above your head, the same at every level; teammates see it over yours (js/net.js, when your level
// goes up in their copy of you). Each piece flies up and out, then flutters down swaying and turning (1 px, then 2 px wide, as if
// it tumbles), and winks out near the end. Worked out from the time it started, so nothing needs updating each frame.
// Looks only: Math.random, never rng(), so the sims don't move.
const CONFETTI={n:34,cols:['#ffd27a','#ff6a6a','#7ab8ff','#7dffa6','#fff6dc','#ff9ad5','#c9a0ff'],up:[34,58],side:30,g:130,fall:10,life:[1.5,2.1],head:20};
let cheers=[]; // {who, t0, x, y, bits}: who follows a player (null = you, else a teammate's id)
function confetti(who){const C=CONFETTI,last=cheers.find(c=>c.who===who&&time-c.t0<0.6);if(last)return; // two dings at once: one burst
  const bits=[];for(let i=0;i<C.n;i++){const a=Math.random();bits.push({vx:(Math.random()*2-1)*C.side,vy:-(C.up[0]+Math.random()*(C.up[1]-C.up[0])),
    col:C.cols[i%C.cols.length],life:C.life[0]+Math.random()*(C.life[1]-C.life[0]),ph:a*6.3,spin:4+Math.random()*6})}
  cheers.push({who,t0:time,bits})}
// The Seeing Stone over your head when the wizard has news (a quest part done) or you turn one in: it looks up at the one in the
// top left, then down at you, back and forth, as if nudging you to look up there, while that one looks back at you whenever
// this one looks up (orbLook follows stoneGaze). Then it blinks and goes. Only you see it. PLAY3.4 (owner, Dec 18: "it didn't
// pop up for long enough"): 2.2 s -> 3.8 s. gaze: [until, where] in seconds from when it appeared. Looks only: no rolls.
const QUEST_EYE={t:3.8,gaze:[[0.3,'ahead'],[0.9,'up'],[1.4,'down'],[2.0,'up'],[2.5,'down'],[3.0,'up'],[3.2,'ahead']],blink:3.2,rise:4};
let questEye=null;
function questEyeShow(){questEye={t0:time};if(typeof stoneFlash==='function')stoneFlash()}
function questEyeGaze(t){const g=QUEST_EYE.gaze.find(s=>t<s[0]);return g?g[1]:'ahead'}
const stoneGaze=()=>!!questEye&&questEyeGaze(time-questEye.t0)==='up'; // the top-left stone looks your way while this one looks up at it
const eyePics={};
function eyePic(k){if(eyePics[k])return eyePics[k]; // k: 'up' looking up-left, 'down' at you below, 'ahead', or a lid 2 shut / 3 half
  const S=SEEING_STONE,G=S.rest.map(r=>[...r]),rows=S.rest.map((r,y)=>/e/.test(r)?y:-1).filter(y=>y>=0);
  rows.forEach((y,i)=>{const R=S.rest[y],a=R.indexOf('e'),b=R.lastIndexOf('e'),lid=G[y][a-1];
    if(k==='2'||k==='3'&&i===0){for(let x=a;x<=b;x++)G[y][x]=k==='2'&&i===1?'k':lid;return}
    if(k==='up'){const src=S.rest[y];for(let x=a;x<=b;x++)G[y][x]='e';
      const want=rows[i+1]!=null?S.rest[rows[i+1]]:null; // up: each row shows the row below it, one to the left
      if(want)for(let x=a;x<=b;x++){const c=want[x+1];if(c==='p'||c==='W')G[y][x]=c}}
    if(k==='down'){for(let x=a;x<=b;x++)G[y][x]='e';
      const want=i>0?S.rest[rows[i-1]]:null; // down: each row shows the row above it
      if(want)for(let x=a;x<=b;x++){const c=want[x];if(c==='p'||c==='W')G[y][x]=c}}});
  const c=document.createElement('canvas');c.width=15;c.height=15;const g=c.getContext('2d');
  G.forEach((r,y)=>r.forEach((ch,x)=>{if(ch!=='.'){g.fillStyle=S.pal[ch];g.fillRect(x,y,1,1)}}));return eyePics[k]=c}
// The quest eye carries a little light of its own, so it reads in the dark too (render.js lights).
function cheerLights(){return questEye?[{x:player.x,y:player.y-30,r:22,w:0,c:30}]:[]}
function cheerDraw(){
  if(cheers.length){const C=CONFETTI;cheers=cheers.filter(c=>time-c.t0<C.life[1]);
    cheers.forEach(c=>{const o=c.who?peers.get(c.who):player;if(!o)return;const ox=o.x,oy=o.y-C.head,t=time-c.t0;
      c.bits.forEach(b=>{if(t>b.life||(t>b.life-0.35&&Math.sin(t*40+b.ph)>0))return; // winks out at the end
        const tu=Math.min(t,(C.fall-b.vy)/C.g),y=b.vy*tu+0.5*C.g*tu*tu+C.fall*(t-tu); // up, then a slow flutter down
        const x=b.vx*(1-Math.exp(-2.5*t))/2.5+Math.sin(t*3+b.ph)*3*Math.min(1,t); // the burst slows, then it sways
        lx.fillStyle=b.col;lx.fillRect(Math.round(ox+x),Math.round(oy+y),Math.sin(t*b.spin+b.ph)>0?2:1,1)})})}
  if(questEye){const E=QUEST_EYE,t=time-questEye.t0;if(t>=E.t){questEye=null;return}
    const k=t<E.blink?questEyeGaze(t):t<E.blink+0.07?'3':t<E.blink+0.19?'2':t<E.blink+0.28?'3':'ahead';
    const rise=Math.min(1,t/0.2)*E.rise,bob=Math.round(Math.sin(t*4)),x=Math.round(player.x-7),y=Math.round(player.y-36-rise+bob);
    if(t>E.t-0.25&&Math.sin(t*50)>0)return; // flickers out at the end
    lx.drawImage(eyePic(k),x,y)}}
