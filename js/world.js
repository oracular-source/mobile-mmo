// The living world: gate camp NPCs and critters, zone changes, portals and the Skeleton King's behaviour.
'use strict';
/* ---------- The gate camp: guards, peddler, campfire, signpost, critters ---------- */
const CAMPFIRE={x:118,y:190}, TORCHES=[{x:24,y:212},{x:24,y:284}];
const SIGN={x:264,y:206,name:'Signpost',text:'West: Town 1. East: the Sunken Graveyard and Dungeon 1. Turn back if the names glow red.'};
const npcs=[
  {kind:'guard',name:'Guard Hollis',x:46,y:214,hx:46,hy:214,dir:1,walk:0,target:null,atk:0},
  {kind:'guard',name:'Guard Bren',x:46,y:282,hx:46,hy:282,dir:1,walk:0,target:null,atk:0},
  {kind:'peddler',name:'Marrow the Peddler',x:94,y:188,hx:94,hy:188,dir:1,walk:0}
];
const LINES={
  guard:['Keep to the road, friend.','Pulled more than you can handle? Run back to the gate. We will deal with it.','The graveyard is no place for the green.','Watch the names. Red means run.','Quiet night. Too quiet.'],
  peddler:['Sit by my fire. Your mana comes back faster in the warmth.','They say Old Gnawbone ate a whole cart once. Wheels and all.','Rat whiskers, beetle shells, old bones... bring them to me, I buy it all.','Mind the dead after dark. They never tire.']
};
const bubbles=[];
// cd: seconds this speaker stays quiet afterward. Taps pass force=true so you always get an answer.
function say(o,text,force){
  const now=performance.now()/1000;
  if(!force&&o.quietUntil&&now<o.quietUntil)return;
  o.quietUntil=now+(force?3:20);
  for(let i=bubbles.length-1;i>=0;i--)if(bubbles[i].o===o)bubbles.splice(i,1);
  if(o===player||Math.hypot(o.x-player.x,o.y-player.y)<=BUBBLE_NEAR)bubbles.push({o:o,text:text,t:0}); // far off: chat log only
  log(o.name+' says, "'+text+'"','#d8c8ff');
}
let chatT=12;
// Townsfolk (v0.158, Town 1): who's standing near you. nearFolk('gems') is how the enchant, bank and sell buttons
// know you're at the right person. Tapping someone far off walks you up to them first (folkWalkUp opens them on arrival).
const FOLK_REACH=40;
const nearFolk=kind=>{const A=curArea();return !!(A&&A.folk&&A.folk.some(n=>n.folk===kind&&Math.hypot(player.x-n.x,player.y-n.y)<FOLK_REACH))};
function folkWalkUp(){const f=player.folkGoal;if(!f)return;
  if(curArea()!==f.area||player.tx===null&&Math.hypot(player.x-f.n.x,player.y-f.n.y)>=FOLK_REACH){if(player.tx===null)player.folkGoal=null;return}
  if(Math.hypot(player.x-f.n.x,player.y-f.n.y)<FOLK_REACH-6){player.folkGoal=null;player.tx=null;player.tapGoal=null;folkOpen(f.n)}}
// A townsperson walks somewhere (TU1a, Dec 14; only the wizard has a walk so far). Nothing calls this in normal play yet:
// the tutorial's steps (TU1) will. folkWalk(n, points, speed, then): n = someone in curArea().folk, or their id ('wizard');
// points = [[x,y],...] in tiles like the map's npc lines (he walks straight from one to the next, so route him round things
// yourself); speed in px/s (left out: their own pace, the same as yours on foot); then() runs on arrival, when they're back to
// their idle. n.walk.hold = true makes them stop and stand for a moment (the tutorial: he waits for you). folkStop(n) halts them where they are. Looks only and only on this screen: no dice, nothing sent to other players.
function folkWalk(n,points,speed,then){
  if(typeof n==='string'){const A=curArea();n=A&&A.folk&&A.folk.find(f=>f.folk===n)}
  const w=n&&TOWNSFOLK[n.folk].walk;if(!w||!points.length)return null;
  n.walk={pts:points.map(p=>[p[0]*T,p[1]*T]),spd:speed||w.pace,then:then,view:'s',ms:0};return n}
function folkStop(n){n.walk=null}
function folkTick(dt){const A=curArea();if(!A||!A.folk)return;
  for(const n of A.folk){const w=n.walk;if(!w||w.hold)continue;let left=w.spd*dt;
    while(left>0&&w.pts.length){const p=w.pts[0],dx=p[0]-n.x,dy=p[1]-n.y,d=Math.hypot(dx,dy);
      if(d>0.01)w.view=Math.abs(dx)>=Math.abs(dy)?(dx>0?'e':'w'):(dy>0?'s':'n'); // diagonals use the nearest of the four views
      if(d<=left){n.x=p[0];n.y=p[1];left-=d;w.pts.shift()}else{n.x+=dx/d*left;n.y+=dy/d*left;left=0}}
    w.ms+=dt*1000*w.spd/TOWNSFOLK[n.folk].walk.pace; // steps keep up with the ground at any speed
    if(!w.pts.length){n.walk=null;if(w.then)w.then(n)}}}
function updateNPCs(dt){
  npcs.forEach(n=>{
    if(n.kind!=='guard')return;
    n.atk=Math.max(0,n.atk-dt);
    if(n.target&&(n.target.dead||Math.hypot(n.target.x-n.hx,n.target.y-n.hy)>180))n.target=null;
    // Guards attack any mob chasing you that comes near them: run to the gate when you over-pull.
    if(!n.target){const m=mobs.find(m=>!m.dead&&m.state==='chase'&&dist(m,n)<75&&Math.hypot(m.x-n.hx,m.y-n.hy)<170);if(m){n.target=m;say(n,pick(['For the gate!','Back, vermin!','I have this one!']))}}
    if(n.target){const t=n.target;if(dist(n,t)>12)pathTo(n,t.x,t.y,44,dt);else{n.dir=t.x>n.x?1:-1;if(n.atk<=0){n.atk=1.2;burst(t.x,t.y-6,'#cfd6e0',4);hitMob(t,22+rr(0,8),'melee',n.name,'npc')}}}
    else if(Math.hypot(n.x-n.hx,n.y-n.hy)>2)pathTo(n,n.hx,n.hy,30,dt);
  });
  chatT-=dt;
  if(chatT<=0){chatT=rr(22,38);const near=npcs.filter(n=>dist(n,player)<120);if(near.length){const n=pick(near);say(n,pick(LINES[n.kind]))}}
}
// Speech bubbles (v0.190, owner: they never went away outside the old Gate Road, in multiplayer too). Every bubble counts down
// every tick wherever you are: it stays long enough to read (about 2.5 s plus a little per letter, 3 to 8 s) and fades over its
// last half second. A townsperson's or other speaker's bubble only shows while you're close (BUBBLE_NEAR), and goes when you walk off.
const BUBBLE_NEAR=110;
const bubbleLife=b=>Math.max(3,Math.min(8,2.5+b.text.length*0.06));
function tickBubbles(dt){for(let i=bubbles.length-1;i>=0;i--){const b=bubbles[i];b.t+=dt;
  if(b.t>bubbleLife(b)||(b.o!==player&&Math.hypot(b.o.x-player.x,b.o.y-player.y)>BUBBLE_NEAR*1.4))bubbles.splice(i,1)}}
// Any campfire: the old Gate Road one, or a campfire in a map-file area (the crossroads). v0.38: areas count too.
// The chapel road's wayside shrine (v0.62) is a rest spot too.
const nearFire=()=>{const A=curArea();if(A)return A.flames.some(f=>f.camp&&Math.hypot(player.x-f.x,player.y-f.y)<48)||(A.rests||[]).some(r=>Math.hypot(player.x-r.x,player.y-r.y)<44);return zoneId==='over'&&Math.hypot(player.x-CAMPFIRE.x,player.y-CAMPFIRE.y)<48};

// Critters: crows on the road that scatter, frogs at the pond, fireflies.
const critters=[],flies=[];
function roadSpot(){const tx=4+Math.floor(rnd()*32);return{x:tx*T+rnd()*16,y:roadY(tx)*T+4+rnd()*24}}
for(let i=0;i<5;i++){const p=roadSpot();critters.push({kind:'crow',x:p.x,y:p.y,hx:p.x,hy:p.y,fly:0,vx:0,vy:0,hide:0,dir:1,pk:rr(0,3)})}
for(let i=0;i<4;i++){const an=rnd()*Math.PI*2;let x=12*T+8+Math.cos(an)*5.2*T,y=6*T+8+Math.sin(an)*3.6*T;if(blocked(x,y)){x+=Math.cos(an)*12;y+=Math.sin(an)*10}
  critters.push({kind:'frog',x:x,y:y,hx:x,hy:y,hop:rr(1,4),hide:0,dir:1})}
for(let i=0;i<16;i++){const nearPond=i<9;flies.push({x:nearPond?12*T+rnd()*7*T-3*T:4*T+rnd()*30*T,y:nearPond?6*T+rnd()*5*T-2*T:3*T+rnd()*24*T,ph:rnd()*6.28,sp:0.4+rnd()*0.6})}
function updateCritters(dt){
  critters.forEach(c=>{
    if(c.hide>0){c.hide-=dt;if(c.hide<=0){if(c.kind==='crow'){const p=roadSpot();c.x=c.hx=p.x;c.y=c.hy=p.y;c.fly=0}else{c.x=c.hx;c.y=c.hy}}return}
    const d=Math.hypot(c.x-player.x,c.y-player.y);
    if(c.kind==='crow'){
      if(!c.fly&&d<30){c.fly=1;c.t=0;c.vx=(c.x>player.x?1:-1)*rr(22,36);c.vy=-rr(26,40);c.dir=c.vx>0?1:-1}
      if(c.fly){c.t+=dt;c.x+=c.vx*dt;c.y+=c.vy*dt;if(c.t>2.5)c.hide=rr(25,45)}
      else{c.pk-=dt;if(c.pk<=0){c.pk=rr(1,3);c.dir*=-1}}
    }else{
      if(d<24){c.hide=rr(8,14);burst(c.x,c.y,'#6fa0b8',6);return}
      c.hop-=dt;if(c.hop<=0){c.hop=rr(2,5);const nx=c.hx+rr(-8,8),ny=c.hy+rr(-5,5);if(!blocked(nx,ny)){c.dir=nx>c.x?1:-1;c.x=nx;c.y=ny}}
    }
  });
}
function drawCamp(){
  // Campfire logs and stones (the flame is drawn after lighting so it glows).
  const fx=CAMPFIRE.x,fy=CAMPFIRE.y;
  lx.fillStyle='#55585f';[[-6,1],[-4,3],[0,4],[4,3],[6,1],[4,-1],[-4,-1]].forEach(p=>lx.fillRect(fx+p[0],fy+p[1],2,1));
  lx.fillStyle='#3b2a1d';lx.fillRect(fx-4,fy,8,2);lx.fillRect(fx-2,fy-1,4,1);
  // Peddler's stall: a small cart.
  lx.fillStyle='#0b0a0f';lx.fillRect(70,182,16,9);lx.fillStyle='#6e4a2a';lx.fillRect(71,183,14,6);lx.fillStyle='#5a3d6b';lx.fillRect(70,178,16,4);
  lx.fillStyle='#0b0a0f';lx.fillRect(72,190,3,3);lx.fillRect(81,190,3,3);
  // Signpost.
  const sx=SIGN.x,sy=SIGN.y;lx.fillStyle='#3b2a1d';lx.fillRect(sx,sy-10,2,10);
  lx.fillStyle='#0b0a0f';lx.fillRect(sx-6,sy-15,14,7);lx.fillStyle='#6e4a2a';lx.fillRect(sx-5,sy-14,12,5);
  lx.fillStyle='#cfc8b2';lx.fillRect(sx-3,sy-13,7,1);lx.fillRect(sx-3,sy-11,5,1);lx.fillRect(sx+5,sy-12,1,1);
  // Torch brackets on the wall.
  TORCHES.forEach(t=>{lx.fillStyle='#3b2a1d';lx.fillRect(t.x-1,t.y,3,6);lx.fillStyle='#55585f';lx.fillRect(t.x-2,t.y,5,1)});
}
function drawCritters(){
  critters.forEach(c=>{if(c.hide>0)return;
    if(c.kind==='crow'){const img=c.fly?IMG.crowfly:IMG.crow;const flap=c.fly&&Math.floor(time*10)%2;drawSprite(img,c.x,c.y+(flap?1:0),c.dir,0,false)}
    else drawSprite(IMG.frog,c.x,c.y,c.dir,0,false);
  });
}
// Drawn after lighting, so they glow in the dark.
const flame=(x,y,big)=>{const k=Math.floor(time*8)%3;lx.fillStyle='#e0611f';lx.fillRect(x-1,y-4-(k===1?1:0),3,4);if(big){lx.fillRect(x-2,y-2,5,2)}lx.fillStyle='#ffb347';lx.fillRect(x,y-3,1,2);if(k!==2){lx.fillStyle='#ffe9a8';lx.fillRect(x,y-2,1,1)}};
// Each glowing thing on its own, so one somebody stands in front of can be drawn by itself (flmUncover, js/render.js).
// OLD1 lanterns: the look's glow pictures in its glass, 5 frames at 6 a second, mirrored for 'w'.
function lamp2Flame(f){if(typeof LANTERN2==='undefined')return false;const L=lamp2Take(f.look);const F=L.flame,P=LANTERN2.pal,im=F[((Math.floor(time*6+f.x*0.29)%F.length)+F.length)%F.length],h=im.length,w=im[0].length,x0=f.x-(w>>1),y0=f.y-h;
  for(let y=0;y<h;y++){const r=im[y];for(let x=0;x<w;x++){const c=r[f.lw?w-1-x:x];if(c!=='.'){lx.fillStyle=P[c];lx.fillRect(x0+x,y0+y,1,1)}}}return true}
// OLD1 campfires: the look's flame pictures, 6 frames at 9 a second, bottom-middle on the fire (js/area.js cf2Take).
function cf2Flame(f){if(typeof CAMPFIRE2==='undefined')return false;const CF=cf2Take(f.look);const F=CF.flame,P=CAMPFIRE2.pal,im=F[((Math.floor(time*9+f.x*0.37)%F.length)+F.length)%F.length],h=im.length,w=im[0].length;
  const x0=Math.round(f.x-8+CF.fx-(w>>1)),y0=Math.round(f.y-11+CF.fy-h+1);for(let y=0;y<h;y++){const r=im[y];for(let x=0;x<w;x++){const c=r[x];if(c!=='.'){lx.fillStyle=P[c];lx.fillRect(x0+x,y0+y,1,1)}}}return true}
// OLD1 candles: the drop-shaped flame, 6 pictures at 7 a second, its foot on the wick; each candle on its own beat.
// The hand lantern on the ground (LAMP3): its glass shines through the dark and dips with the flame, four flame pictures.
function handLamp(f){const H=HANDLAMP,X=f.x-6,Y=f.y-10,n=Math.floor(time*7+f.x),k=ah(n,f.y,177),a=lx.globalAlpha;
  lx.globalAlpha=a*(0.62+0.3*k);H.glass.forEach(([x,y,c])=>{lx.fillStyle=H.pal[c];lx.fillRect(X+x,Y+y,1,1)});lx.globalAlpha=a;
  H.flame[Math.floor(k*4)%4].forEach((r,y)=>{for(let x=0;x<3;x++)if(r[x]!=='.'){lx.fillStyle=H.fpal[r[x]];lx.fillRect(X+5+x,Y+6+y,1,1)}})}
// The eye on the altar's cloth, painted again after the darkness so it glows by itself, slowly brighter and dimmer; a faint red round it.
let altEyePic=null;
function altarEye(f){const t=D1SET[D1USE.altar[0]],X=f.eye.x*T+t.ox,Y=f.eye.y*T+t.oy,p=0.5+0.5*Math.sin(time*1.3);
  if(!altEyePic){altEyePic=document.createElement('canvas');altEyePic.width=18;altEyePic.height=7;const g=altEyePic.getContext('2d'); // columns 26 to 43, rows 11 to 17 of the altar's picture
    for(let y=0;y<7;y++)for(let x=0;x<18;x++){const c=t.rows[y+11][x+26];if('rRkpq1'.includes(c)&&!(c==='1'&&(x<2||x>15))){g.fillStyle=t.pal[c];g.fillRect(x,y,1,1)}}}
  const a=lx.globalAlpha;lx.fillStyle='#c22a22';[[24,10,22,9],[27,8,16,13]].forEach(q=>{lx.globalAlpha=a*(0.05+0.05*p);lx.fillRect(X+q[0],Y+q[1],q[2],q[3])});
  lx.globalAlpha=a*(0.72+0.28*p);lx.drawImage(altEyePic,X+26,Y+11);lx.globalAlpha=a}
function candle2Flame(f){const F=LOGCANDLE2.flame,P=LOGCANDLE2.pal,n=F.length,im=F[((Math.floor(time*7+f.x*0.37+f.c2*2.3)%n)+n)%n];
  im.forEach((r,y)=>{for(let x=0;x<3;x++)if(r[x]!=='.'){lx.fillStyle=P[r[x]];lx.fillRect(f.x-1+x,f.y-4+y,1,1)}});return true}
// STALL1, the gem cutter's stall: its lamp flickers in the glass (5 pictures); and every 3 s or so there's a chance that one
// stone, picked at random, sparkles for half a second (dot, star, big star, star, dot).
function gemPic(im,x0,y0){const P=GEMSTALL2.pal;im.forEach((r,y)=>{for(let x=0;x<r.length;x++)if(r[x]!=='.'){lx.fillStyle=P[r[x]];lx.fillRect(x0+x,y0+y,1,1)}})}
const GEM_GLINT={every:3,chance:0.6,step:0.1,seq:[0,1,2,1,0]};
function gemLamp(f){const F=GEMSTALL2.lamp.f,n=Math.floor(time*6);gemPic(F[Math.floor(ah(n,f.x,171)*F.length)],f.x-1,f.y-4)}
function gemGlint(f){const G=GEM_GLINT,n=Math.floor(time/G.every);if(ah(n,1,172)>G.chance||Math.floor(ah(n,2,173)*f.gn)!==f.gs-1)return;
  const k=Math.floor((time-n*G.every-ah(n,3,174)*(G.every-0.6))/G.step);if(k>=0&&k<G.seq.length)gemPic(GEMSTALL2.star[G.seq[k]],f.x-2,f.y-2)}
// Crypt props: the brazier's and wall torch's flame pictures, 8 a second, each on its own beat.
function cpFlame(f,k){const p=CRYPTPROPS.props[f.cp],P=CRYPTPROPS.pal,F=p.flame,n=F.length,im=F[((Math.floor(time*8+f.x*0.37)%n)+n)%n];
  const cut=k<1?Math.round((1-k)*im.length):0; // a guttering fire loses its top
  im.forEach((r,y)=>{if(y<cut)return;for(let x=0;x<r.length;x++)if(r[x]!=='.'){lx.fillStyle=P[r[x]];lx.fillRect(f.x-8+p.fox+x,f.y-3+p.foy+y,1,1)}})}
// The cult's book pyre (D1PASS draft): the main flame and a small lick beside it, 9 pictures a second, each on its own beat (js/data/d1p_bones.js).
function pyreFlame(f){[PYREFLAME.main,PYREFLAME.lick].forEach((p,i)=>{const n=p.f.length,im=p.f[((Math.floor(time*9+f.x*0.37+i*2.6)%n)+n)%n],x0=f.x-8+p.at[0]-(im[0].length>>1),y0=f.y-7+p.at[1]-im.length;
  im.forEach((r,y)=>{for(let x=0;x<r.length;x++)if(r[x]!=='.'){lx.fillStyle=PYREFLAME.pal[r[x]];lx.fillRect(x0+x,y0+y,1,1)}})})}
function glowFlame(f){if(f.pyre){pyreFlame(f);return}const pk=f.pr===undefined?1:priorLit(f);if(pk<=0){if(!f.hid)priorSmoke(f);return}if(f.cp&&!f.hid){cpFlame(f,pk);return}if(f.hid||(f.ent&&!malEntLit(f)))return;if(f.eye){altarEye(f);return}if(f.hl){handLamp(f);return}if(f.gl){gemLamp(f);return}if(f.gs){gemGlint(f);return}if(f.camp&&cf2Flame(f))return;if(f.l2&&lamp2Flame(f))return;if(f.out&&!f.out.dead){if(Math.floor(time*3+f.x)%2){lx.fillStyle='#8a8690';lx.fillRect(f.x,f.y-3,1,1);lx.fillRect(f.x+(Math.floor(time*1.5)%2),f.y-5,1,1)}return}if(f.c2){candle2Flame(f);return}if(f.tiny){const k=Math.floor(time*6+f.x)%3;lx.fillStyle='#ffb347';lx.fillRect(f.x,f.y-2-(k===1?1:0),1,2);lx.fillStyle='#ffe9a8';lx.fillRect(f.x,f.y-1,1,1)}else if(f.lamp){lx.fillStyle=Math.floor(time*5)%4?'#ffd27a':'#ffb347';lx.fillRect(f.x+4,f.y-4,2,3)}else flame(f.x,f.y,f.big)}
function glowCap(c){c.spots.forEach(([x,y],i)=>{const p=0.5+0.5*Math.sin(time*0.8+c.ph+i*1.3);lx.globalAlpha=0.45+0.55*p;lx.fillStyle='#b8fff0';lx.fillRect(c.x+x,c.y+y-2,1,1);if(p>0.7){lx.globalAlpha=0.5*p;lx.fillRect(c.x+x-1,c.y+y-2,3,1)}});
      const ph=(time*0.15+c.ph)%1;lx.globalAlpha=0.6*Math.sin(ph*Math.PI);lx.fillStyle='#9af0e0';lx.fillRect(c.x+8+Math.round(Math.sin(time*0.9+c.ph)*3),Math.round(c.y+8-ph*16),1,1);lx.globalAlpha=1}
function glowFox(f){const p=0.55+0.45*Math.sin(time*0.9+f.ph);
      [[5,8],[9,7],[6,11],[10,10],[8,12],[3,12],[12,12]].forEach(([x,y],i)=>{lx.globalAlpha=Math.max(0,p-(i%3)*0.15);lx.fillStyle='#b8ffc8';lx.fillRect(f.x+x,f.y+y,1,1)});
      const ph=(time*0.2+f.ph)%1;lx.globalAlpha=0.6*Math.sin(ph*Math.PI);lx.fillStyle='#9af0b0';lx.fillRect(f.x+8+Math.round(Math.sin(time+f.ph)*2),Math.round(f.y+8-ph*14),1,1);lx.globalAlpha=1}
// Campfire sparks (Dec 14): pale gold when they leave the fire, cooling to orange as they rise and fade. skip: spots to leave out.
function glowSparks(A,skip){(A.sparks||[]).forEach(p=>{if(skip&&skip(p.x,p.y))return;const k=p.t/p.life;lx.globalAlpha=1-k*k;lx.fillStyle=k<0.4?'#ffe9a8':'#ff8a3c';lx.fillRect(Math.round(p.x),Math.round(p.y),1,1);lx.globalAlpha=1})}
function drawGlows(){
  lx.save();lx.translate(-camX,-camY);
  const CA=curArea();if(CA){const A=CA;A.flames.forEach(f=>{if(!flmSkip.has(f))glowFlame(f)});
    glowSparks(A); // FPS9: sparks always after the light (flames somebody stands in front of are drawn in the sort, js/render.js flmDraw)
    // Cold motes drifting up out of the crypt mouth.
    A.objs.forEach(o=>{if(o.kind!=='crypt_mouth')return;const cx=o.x*T+o.w*T/2,cy=(o.y+o.h)*T-8;for(let i=0;i<4;i++){const ph=(time*0.6+i/4)%1;lx.fillStyle=i%2?'#6f8fe0':'#b9cbbf';lx.fillRect(Math.round(cx-8+i*5+Math.sin(time+i)*2),Math.round(cy-ph*22),1,1)}});
    // Dust turning in the daylight shafts (rat tunnel) and rising out of the sinkhole (crossroads).
    (A.motes||[]).forEach((m,j)=>{for(let i=0;i<5;i++){const ph=(time*0.25+i/5+j*0.13)%1;lx.fillStyle=i%2?'#c8c0a8':'#8f8a76';lx.fillRect(Math.round(m.x-6+i*3+Math.sin(time*0.7+i+j)*3),Math.round(m.y-ph*26),1,1)}});
    if(A.tunDay)tun2Day(A); // TUN1 draft: the rat tunnel's one daylight
    // Daylight shafts (FL1, Dec 14; the audit found Dungeon 1's two shafts were only a lit patch with no source): a pale, cold
    // beam slanting down from the crack above (from the upper left, the game's light direction), narrow at the top, widest
    // and brightest where it lands, breathing slowly, with dust drifting down through it. 'screen' lightens what's under it.
    (A.shafts||[]).forEach(s=>{const H=70;if(s.x<camX-40||s.x-H*0.4>camX+VW+10||s.y<camY-10||s.y-H>camY+VH)return;
      lx.globalCompositeOperation='screen';const br=0.8+0.2*Math.sin(time*0.5+s.ph),bx=i=>s.x-Math.round((H-i)*0.4);
      for(let i=0;i<H;i++){const t=i/H,w=3+Math.round(t*7),x=bx(i)-(w>>1),y=s.y-H+i;
        lx.globalAlpha=br*0.20*Math.pow(t,1.3);lx.fillStyle='#cfdcea';lx.fillRect(x,y,w,1);
        lx.globalAlpha=br*0.08*t;lx.fillRect(x-1,y,1,1);lx.fillRect(x+w,y,1,1)} // a softer fringe each side
      lx.globalAlpha=0.08*br;lx.fillStyle='#cfdcea';lx.beginPath();lx.ellipse(s.x,s.y,9,4,0,0,6.283);lx.fill(); // where it lands
      for(let i=0;i<7;i++){const ph=(time*0.06+i/7+s.ph)%1,k=Math.floor(ph*H),w=3+Math.round(ph*7);
        lx.globalAlpha=0.85*Math.sin(ph*Math.PI)*(0.55+0.45*Math.sin(time*2.3+i*1.7));lx.fillStyle='#f4f8ff';
        lx.fillRect(Math.round(bx(k)-(w>>1)+((i*3)%w)+Math.sin(time*0.8+i)*1.2),s.y-H+k,1,1)}
      lx.globalCompositeOperation='source-over';lx.globalAlpha=1});
    // LIGHT2 (js/area.js): the vault's beams are one ready picture each, and a few specks of dust; the light that spills in by
    // a way in is in the light map already, so only its dust is drawn here.
    (A.shafts2||[]).forEach(s=>{const B=L2B,x0=s.x-B.ax,y0=s.y-B.H;if(x0+B.w<camX||x0>camX+VW||y0+B.h<camY||y0>camY+VH)return;
      lx.globalCompositeOperation='screen';lx.globalAlpha=0.93+0.07*Math.sin(time*0.7+s.ph);lx.drawImage(light2Beam(s.v),x0,y0);lx.fillStyle='#e6eef6';
      for(let i=0;i<8;i++){const ph=(time*0.035+i/8+s.ph)%1,h=(1-ph)*B.H*0.8;lx.globalAlpha=0.7*Math.sin(ph*Math.PI)*(0.6+0.4*Math.sin(time*1.6+i*1.7));
        lx.fillRect(Math.round(s.x-h*B.sl+((i*5)%11)-6+Math.sin(time*0.5+i*2)*2),Math.round(s.y-h),1,1)}
      lx.globalCompositeOperation='source-over';lx.globalAlpha=1});
    (A.spills||[]).forEach(F=>{const r=F.len;if(F.x+r<camX||F.x-r>camX+VW||F.y+r<camY||F.y-r>camY+VH)return;lx.fillStyle='#dfe6ea';
      for(let i=0;i<F.dust;i++){const ph=(time*0.03+ah(i,1,711))%1,q=ph*r*0.8,s=(ah(i,2,712)*2-1)*(F.hw+F.sp*q)*0.9+Math.sin(time*0.5+i*2.1)*3,dx=F.ux*q-F.uy*s,dy=F.uy*q+F.ux*s-6;
        const row=A.map[Math.floor((F.y+dy)/T)];if(!row||row[Math.floor((F.x+dx)/T)]!==0)continue; // never over a wall
        lx.globalAlpha=0.75*Math.sin(ph*Math.PI)*(1-q/r)*(0.6+0.4*Math.sin(time*1.4+i*1.9));lx.fillRect(Math.round(F.x+dx),Math.round(F.y+dy),1,1)}
      lx.globalAlpha=1});
    // Wolfwood sunbeams (v0.82, owner: the v0.81 smear didn't read). What makes canopy light read: (1) sun flecks, a
    // dapple of bright leaf-shaped spots on the ground that shimmer as the leaves above move; (2) a few crisp, parallel
    // shafts slanting down from the upper left (the game's light direction), brightest where they land and fading out
    // toward the canopy, each breathing on its own; (3) dust motes twinkling inside them. Drawn with 'screen' so the
    // light brightens what's under it instead of painting over it.
    (A.beams||[]).forEach(b=>{if(b.x<camX-110||b.x>camX+VW+30||b.y<camY-20||b.y>camY+VH+110)return;
      lx.globalCompositeOperation='screen';
      const S=[[0,3,0.0],[6,5,1.7],[14,2,3.1]];
      S.forEach(([off,w,ph])=>{const br=0.55+0.45*Math.sin(time*0.6+b.ph+ph);
        for(let i=0;i<88;i++){const t=i/88,x=Math.round(b.x-14+off-(88-i)*0.6),y=b.y-88+i;lx.globalAlpha=br*0.30*Math.pow(t,1.6);lx.fillStyle=i>80?'#ffe6a0':'#ffc860';lx.fillRect(x,y,w,1)}});
      // sun flecks on the ground: a dapple of small bright spots, each fading in and out on its own
      for(let i=0;i<14;i++){const a=ah(i,b.ph*100|0,91)*6.283,r=ah(i,3,92),fx=Math.round(b.x+Math.cos(a)*r*17),fy=Math.round(b.y+Math.sin(a)*r*8),on=0.5+0.5*Math.sin(time*(0.7+ah(i,4,93))+i*1.9+b.ph);
        if(on<0.25)continue;lx.globalAlpha=0.55*on;lx.fillStyle='#ffd27a';const w=1+Math.floor(ah(i,5,94)*3);lx.fillRect(fx,fy,w,1+(w>2?1:0));lx.globalAlpha=0.25*on;lx.fillRect(fx-1,fy,w+2,1)}
      lx.globalAlpha=0.10;lx.fillStyle='#ffc860';lx.beginPath();lx.ellipse(b.x,b.y,18,8,0,0,6.283);lx.fill();
      for(let i=0;i<6;i++){const ph=(time*0.08+i/6+b.ph)%1,y=b.y-88*(1-ph);lx.globalAlpha=0.9*Math.sin(ph*Math.PI)*(0.5+0.5*Math.sin(time*3+i*2));lx.fillStyle='#fff2c8';lx.fillRect(Math.round(b.x-14+i*3-(88*(1-ph))*0.6+Math.sin(time*0.7+i)*1.5),Math.round(y),1,1)}
      lx.globalCompositeOperation='source-over';lx.globalAlpha=1});
    // Glow caps (rat tunnel love pass, Nov 27): each cap's top glows a cold blue-green, breathing slowly, a spore drifting up now and then.
    (A.caps||[]).forEach(c=>{if(!flmSkip.has(c))glowCap(c)});
    // Foxfire: the fungus on rotting wood glows a cold green, pulsing slowly, a mote drifting up off it now and then.
    (A.fox||[]).forEach(f=>{if(!flmSkip.has(f))glowFox(f)});
    // Steam off the hunter's stew pot (v0.87): a few pale wisps rising and drifting.
    A.objs.forEach(o=>{if(o.kind!=='campfire'||o.opt!=='pot')return;const px=o.x*T+8,py=o.y*T-9;
      for(let i=0;i<4;i++){const ph=(time*0.45+i/4)%1;lx.globalAlpha=0.5*Math.sin(ph*Math.PI);lx.fillStyle='#d8d8d0';lx.fillRect(Math.round(px-2+i*1.5+Math.sin(time*1.3+i*2)*2),Math.round(py-ph*14),1+(i%2),1)}lx.globalAlpha=1});
    drawCritterGlows(A);joinCritters(A,2);
    A.objs.forEach(o=>{if(o.kind!=='sinkhole')return;const cx=o.x*T+o.w*T/2,cy=o.y*T+o.h*T/2;for(let i=0;i<6;i++){const ph=(time*0.35+i/6)%1;lx.fillStyle=i%2?'#8a7a62':'#6a5c4a';lx.fillRect(Math.round(cx-14+i*5+Math.sin(time*0.8+i)*3),Math.round(cy+2-ph*30),1,1)}});
    lx.restore();return}
  if(zoneId!=='over'){(zoneId==='arena'?ARENA:DUN).braziers.forEach(b=>flame(b.x,b.y-1,true));lx.restore();return}
  flame(CAMPFIRE.x,CAMPFIRE.y,true);
  TORCHES.forEach(t=>flame(t.x,t.y,false));
  if(rng()<0.3)parts.push({x:CAMPFIRE.x+rr(-2,2),y:CAMPFIRE.y-5,vx:rr(-3,3),vy:-rr(10,18),t:0,life:0.8,col:'#ffb347'});
  if(Math.floor(time*2)%2){lx.fillStyle='#b48cff';lx.fillRect(DOOR.x-1,DOOR.y-6,1,1);lx.fillRect(DOOR.x+1,DOOR.y-9,1,1)}
  flies.forEach(f=>{const x=f.x+Math.sin(time*f.sp+f.ph)*10,y=f.y+Math.cos(time*f.sp*1.3+f.ph)*6;if(Math.sin(time*2.2+f.ph*3)>0.2){lx.fillStyle='#d8ff8a';lx.fillRect(Math.round(x),Math.round(y),1,1)}});
  lx.restore();
}

/* ---------- Zones: the overworld and the Dungeon 1 instance ---------- */
let promptAction=null;
// Stats for the current dungeon run, shown on the ending screen.
const run={t0:0,kills:0,xp:0,loot:[],chest:null,portal:null,stairs:null,cryptT0:null};
const STAIRS={form:3.6}; // v0.140: how long the way-out stairs take to rise (render.js draws each step coming up) // cryptT0: when you came down the crypt stairs (for "Crypt cleared in m:ss")
function finishRun(){
  const secs=Math.round(time-run.t0),mm=Math.floor(secs/60),ss=String(secs%60).padStart(2,'0');
  const loot=run.loot;
  const A=curArea();
  // Dungeon 1 (v0.63): the way out of Malrec's sanctum takes you back to the chapel door.
  // v0.66: from floor 2 too: back out the way you came into floor 1 (run.home), not up the stairs to floor 1.
  if(A&&A.instance)prompt(A.name+' complete','Time '+mm+':'+ss+' · '+run.kills+' kills · '+run.xp+' XP. Gear found: '+(loot.length?loot.join(', '):'none this run')+'.','Back to the chapel grounds',()=>{const H=AREAS[run.home]||A,ex=H.exits.find(e=>e.name===MAPS[H.id].start)||H.exits[0];enterZone(ZONE_OF[ex.to],H.id,ex.at)});
  else prompt('Dungeon 1 complete','Time '+mm+':'+ss+' · '+run.kills+' kills · '+run.xp+' XP. Gear found: '+(loot.length?loot.join(', '):'none this run')+'.','Return to the graveyard',()=>enterZone('gy'));
}
// Never pause (v0.56): the prompt is a strip under the cast bar and the world keeps running. It remembers where you
// stood; walk away (about two tiles) or change area and it cancels, so it never hangs around stale.
let promptAt=null;
function prompt(title,text,yes,action){$('ptitle').textContent=title;$('ptext').textContent=text;$('pyes').textContent=yes;promptAction=action;promptAt={x:player.x,y:player.y,z:zoneId};$('promptUI').classList.add('show')}
function closePrompt(){$('promptUI').classList.remove('show');promptAction=null;promptAt=null}
function promptWatch(){if(promptAt&&(promptAt.z!==zoneId||Math.hypot(player.x-promptAt.x,player.y-promptAt.y)>2*T))closePrompt()}
$('pyes').addEventListener('click',()=>{const a=promptAction;closePrompt();if(a)a()});
$('pno').addEventListener('click',closePrompt);
// A free spot beside an exit (not on it, so you don't trigger it again on arrival).
// dir (v0.41): the way you were walking. You come out on that side of the exit so you keep walking away from it, not back in.
// v0.94 (owner Nov 27: "you're landing further away from the door"): through a doorway or stairs you come out on the
// tile right beside it, never on a tile that would take you straight back. Map-edge exits still put you 2 tiles in.
function areaSpot(A,ex,dir){
  let offs=[[0,2],[0,-2],[2,0],[-2,0],[0,3],[0,-3],[3,0],[-3,0],[2,2],[-2,2],[2,-2],[-2,-2]];
  if(!exitEdge(A,ex)&&!ex.rim)offs=[[0,1],[0,-1],[1,0],[-1,0]].concat(offs); // PIT1: climbing out of a hole lands you 2+ tiles clear of its edge
  if(dir&&(dir.x||dir.y)){const d=Math.hypot(dir.x,dir.y);offs=offs.map((o,i)=>[o,i]).sort((a,b)=>{const s=o=>(o[0]*dir.x+o[1]*dir.y)/(d*Math.hypot(o[0],o[1]));return (s(b[0])-s(a[0]))||(a[1]-b[1])}).map(o=>o[0])}
  // Open ground only (v0.64, owner: coming up out of the rat tunnel dropped you in a pocket behind the lamppost that was
  // hard to get out of): a spot needs most of the ground around it open, so you never arrive boxed in by a tree, a post
  // or a wall. If nothing round the exit is that open, the first free spot still does.
  const ok=(x,y)=>x>=0&&y>=0&&x<A.w&&y<A.h&&A.map[y][x]===0&&!A.exits.some(e=>exitTrigger(A,e,x,y)),roomy=(x,y)=>{let n=0;for(let j=-2;j<=2;j++)for(let i=-2;i<=2;i++)if(ok(x+i,y+j))n++;return n>=15};
  for(const [dx,dy] of offs){const x=ex.tx+dx,y=ex.ty+dy;if(ok(x,y)&&roomy(x,y))return{x:x*T+8,y:y*T+8}}
  for(const [dx,dy] of offs){const x=ex.tx+dx,y=ex.ty+dy;if(ok(x,y))return{x:x*T+8,y:y*T+8}}
  return A.start||null}
// from: the map key of the area you came from, so you arrive at the matching exit (up the crypt stairs -> crypt mouth).
function enterZone(id,from,at,land){ // land (v0.172): [x,y] in tiles where you step out, from the exit you left by (a gate's far side)
  if(MM.dirty&&!simState.busy)mmSave(); // keep what you explored in the area you're leaving
  // A fresh dungeon run (v0.66): walking into an instance from outside it rebuilds every floor (flood back, seals shut,
  // chests full, every mob up). Going between its floors (down the Prior's stairs, back up) keeps the same run.
  const tgt=AREA_OF[id],fresh=!!(tgt&&MAPS[tgt].instance&&!(from&&MAPS[from]&&MAPS[from].instance));
  // v0.92: only floors you've already walked are thrown away; one built ahead of time (prebuildNext) is still untouched.
  if(fresh)Object.keys(MAPS).forEach(k=>{if(MAPS[k].instance&&AREAS[k]&&AREAS[k].used)delete AREAS[k]});
  if(run.chest&&!run.chest.open&&run.chest.items&&from&&MAPS[from]&&MAPS[from].instance&&!(tgt&&MAPS[tgt].instance)){ // walked out past the last chest: what was in it comes with you
    run.chest.open=true;log('You take what was left in the chest with you.','#c9a227','loot');run.chest.items.forEach((id,i)=>giveItem(id,1,i,run.chest.lv||15));saveInv()}
  herdLeave(AREAS[AREA_OF[zoneId]]||null,AREA_OF[id]); // ED1: what you leave over a joined border carries on (js/past.js)
  pathPark(AREAS[AREA_OF[zoneId]]); // NEW1: the area you leave keeps its walking maps (js/path.js)
  zoneId=id;const A=curArea();if(A)A.used=1;
  if(id==='dun'){map=DUN.map;MW=DUN.w;MH=DUN.h;world=DUN.world;spawns=dunSpawns();}
  else if(id==='arena'){map=ARENA.map;MW=ARENA.w;MH=ARENA.h;world=ARENA.world;spawns=[];}
  else if(A){map=A.map;MW=A.w;MH=A.h;world=A.world;spawns=A.spawns;}
  else{map=overMap;MW=40;MH=30;world=overWorld;spawns=overSpawns;}
  WW=MW*T;WH=MH*T;if(A)pathTake(A); // NEW1: ones built ahead (or kept from last time) are used as they are
  mobs.length=0;const same=herdTake(A);if(!same)spawns.forEach(sp=>{sp.mob=null;if(sp.gone){sp.timer=Infinity;return}sp.timer=0;spawn(sp)}); // gone = killed earlier this dungeon run
  if(!same&&A&&A.rare){A.rare.sp.mob=null;if(A.rare.sp.up)spawn(A.rare.sp)} // a rare still out there waits for you (no reroll by walking in and out)
  player.target=null;player.tx=null;player.cast=null;player.queued=null;bubbles.length=0;parts.length=0;floats.length=0;
  if(id==='dun'){run.t0=time;run.kills=0;run.xp=0;run.loot=[];run.chest=null;run.portal=null;run.stairs=null;player.x=DUN.start.x;player.y=DUN.start.y;log('Old Zone: the first crypt (frozen, kept to compare).','#c8a0ff');floatText(player.x,player.y-30,'Old crypt','#c8a0ff',true)}
  else if(id==='arena'){player.x=ARENA.start.x;player.y=ARENA.start.y;log('Testing grounds. Spawn mobs from the DEV panel.','#ff8a80')}
  else if(A){const ex=(at&&A.exits.find(e=>e.name===at))||(from&&A.exits.find(e=>e.to===from)),p=land&&land.length===2?{x:land[0]*T,y:land[1]*T}:ex?areaSpot(A,ex,player.lastMove):A.start;player.x=p.x;player.y=p.y;player.rimTap=null;player.rimE=null;player.atExit=ex||null;player.exitGuard=ex||null;player.exitGuardT=time;player.atSummon=null;
    const col=(AREA_TINT[A.tint]||{}).text||'#9fd8c0';
    log(id==='crypt'&&from==='wolfwood'?'You duck into the old tunnel. It slopes down into cold blue light.':id==='crypt'?'You descend the stairs into the crypt. Cold air and old bone, and somewhere below, candles still burning.':from==='crypt'&&id==='wolf'?'You climb out of the tunnel into a hillside of mossy boulders. Firs all around.':from==='crypt'?'You climb back up into the Sunken Graveyard.':from==='rat_tunnel'?'You climb out of the dark into the open air.':from==='boar_cave'?'You climb out of the boar cave into the dusk under the firs.':A.enter||('You stand in the '+A.name+'.'),col);
    floatText(player.x,player.y-30,A.name,col,true)}
  else{player.x=DOOR.x;player.y=DOOR.y+22;log('You climb back out into the graveyard.','#9aa')}
  run.cryptT0=id==='crypt'?time:null;
  slowArea=A&&A.slow&&A.slow.indexOf(1)>=0?A:null; // flood water slows wading (fx.js moveToward)
  // An instance (v0.63, Dungeon 1): a fresh run every time you walk in. The stairs are sealed again, its chests are full,
  // and the run clock and tally start (shown on the way out).
  // v0.66: only a fresh run resets (the floors were just rebuilt above); run.home = the floor you came in by.
  if(fresh)finaleReset();else if(finale.on)finaleAbort(); // v0.79: a new run starts clean; leaving the floor mid-finale puts it back to wait
  if(A&&A.instance&&fresh){run.t0=time;run.kills=0;run.xp=0;run.loot=[];run.chest=null;run.portal=null;run.stairs=null;run.atPortal=false;run.wakes=0;run.home=A.id;run.malStage=0} // malStage: Malrec's entrance, once per run (js/malrec_entrance.js)
  player.held=0;player.stunT=0;player.mireT=0;player.tollT=0;
  if(pet&&pet.charm){if(pet.charm.mirror)releaseCharm(true);pet=null} // a charmed mob belongs to the zone you left (a shared one goes back to the host)
  if(pet){pet.x=player.x-10;pet.y=player.y+4;pet.target=null;}
  if(pet2){pet2.x=player.x+10;pet2.y=player.y+4;pet2.target=null;}
  decoy=null;grounds.length=0;traps.length=0;hazards.length=0;
  player.onTile=tileAt(player.x,player.y);
  arriveSafe(); // v0.77: nothing jumps you on arrival
  prebuildNext(); // v0.92: build the areas next door in spare moments so the next doorway doesn't freeze
  if(!simState.busy)soulSettle(fresh); // a soul left in a dungeon whose run is over moves to its door (js/combat.js)
  // PF1 built the monsters' walk map here in one go; NEW1 (owner, Dec 18): built in slices by walkTick (js/area.js), ahead of time when it can.
}
/* ---------- Summoning a named (v0.31) ---------- */
// At a named's spot (the crypt throne, Gnawbone's bone pile) you can call it back if it isn't up, so a trip is never wasted.
// It takes one of the area's key items (dropped by the mobs there), used up; no cooldown (owner, Nov 17).
const SUMMON_TEXT={
  throne:{hint:'The throne sits empty. A crown shard from the crypt\'s skeletons could call its king back.',act:'You set the crown shard on the throne. The bones in the dark begin to stir...'},
  straw_bed:{hint:'A wallow of trampled straw and churned mud. A curled tusk from a thornback boar might call back whatever sleeps here.',act:'You toss the curled tusk into the straw. Deep in the cave, something huge snorts and stamps...'},
  gnaw_pile:{hint:'A heap of gnawed bones. A severed paw from the tunnel rats might draw out whatever made it.',act:'You toss the severed paw onto the bones. Something huge scrabbles in the walls...'}};
function keyCount(id){return inv.bags.reduce((n,b)=>n+(b&&b.id===id?b.n:0),0)}
function useKey(id){const i=inv.bags.findIndex(b=>b&&b.id===id);if(i<0)return false;if(--inv.bags[i].n<=0)inv.bags[i]=null;saveInv();return true}
// Standing in the ring of floor around the object (one tile out from its footprint).
function summonAt(A,tx,ty){return A.named.find(n=>n.obj&&n.key&&tx>=n.obj.x-1&&tx<=n.obj.x+n.obj.w&&ty>=n.obj.y-1&&ty<=n.obj.y+n.obj.h)}
// Is this named up already? A guest looks among the host's monsters (its own spawns are asleep while the area is shared).
const summonUp=n=>netGuestMirror()?mobs.some(m=>!m.dead&&m.type===n.sp.type):!!(n.sp.mob&&!n.sp.mob.dead);
function offerSummon(n){
  const def=TYPES[n.sp.type],key=ITEMS[n.key],txt=SUMMON_TEXT[n.summon]||{},have=keyCount(n.key);
  if(summonUp(n)){log(def.name+' is already here.','#9aa');return}
  if(!have){log(txt.hint||('You need a '+key.name.toLowerCase()+' to summon '+def.name+'.'),'#c8b89a');return}
  prompt('Summon '+def.name+'?','Uses one '+key.name+' (you have '+have+'). It comes out fighting.','Summon',()=>doSummon(n));
}
function doSummon(n){
  if(summonUp(n)||!useKey(n.key))return;
  log((SUMMON_TEXT[n.summon]||{}).act||'You use the '+ITEMS[n.key].name+'.','#e8c060');
  // EL1 (owner, Dec 14): a guest's summon used to make the boss on their phone only. The host runs this area's monsters, so
  // the guest asks the host to call it; it then reaches everyone here like any other monster ('sm' in js/net.js).
  if(netGuestMirror()){netTo('h',{t:'sm',k:n.sp.type});return}
  summonNamed(n);
}
// The named comes out (solo, or on the host for whoever paid the key), and everyone in the area sees the burst and the line.
function summonNamed(n,ally){const m=spawn(n.sp);n.sp.timer=0;engage(m,false,ally); // he comes out fighting, at whoever called him (owner, Dec 25)
  summonShow(n.sp.type,m.x,m.y);netZone({t:'sa',k:n.sp.type,x:Math.round(m.x),y:Math.round(m.y)})}
function summonShow(type,x,y){const def=TYPES[type];if(!def)return;
  burst(x,y-8,'#e8c060',18,true);floatText(x,y-34,def.name,'#ff9de2',true);log(def.name+' appears!','#ff8a80')}
// Walking up to the object offers the summon once per approach; tapping it while you stand there offers it again.
function checkSummon(A){const n=summonAt(A,Math.floor(player.x/T),Math.floor(player.y/T))||null;
  if(n!==player.atSummon){player.atSummon=n;if(n)offerSummon(n)}}
function tapSummon(wx,wy){const A=curArea();if(!A)return false;
  const n=A.named.find(n=>n.obj&&n.key&&wx>=n.obj.x*T&&wx<(n.obj.x+n.obj.w)*T&&wy>=n.obj.y*T-8&&wy<(n.obj.y+n.obj.h)*T);
  if(!n)return false;if(player.atSummon===n){offerSummon(n);return true}return false} // not there yet: the tap just walks you over
// Step onto the crypt door or the exit circle to get a prompt (once per step onto it).
function checkPortals(){
  const inst=zoneId==='dun'||(curArea()&&curArea().instance);
  if(inst&&run.chest&&!run.chest.open&&dist(player,run.chest)<12){run.chest.open=true;run.chest.at=time;burst(run.chest.x,run.chest.y-4,'#ffd27a',16,true);
    const c=20+Math.floor(rr(0,15));inv.copper+=c;log('You open the chest: '+c+' copper.','#c9a227','loot');const ids=run.chest.items||[pick(UNCOMMONS)];ids.forEach((id,i)=>giveItem(id,1,i,run.chest.lv||15));
    sfxLoot(run.chest.offer?[]:ids); // sound: the best item (a pick-one chest chimes when you take your pick)
    if(run.chest.offer){renderChestPick();log('Some things lie in the chest. Take one.','#ffd27a')}else lootPillar(run.chest.x,run.chest.y,run.chest.items||[]);saveInv();}
  if(inst&&run.portal){const near=dist(player,run.portal)<10;if(near&&!run.atPortal)finishRun();run.atPortal=near;}
  // v0.140: the risen stairs work like a doorway: step onto either of their two tiles once they're up.
  if(inst&&run.stairs){const S=run.stairs,tx=Math.floor(player.x/T),ty=Math.floor(player.y/T),on=time-S.t0>=STAIRS.form&&(tx===S.tx||tx===S.tx+1)&&ty<=S.ty+1&&ty>=S.ty-1; // its two tiles and the row in front
    if(on&&!run.atPortal)finishRun();run.atPortal=on}
  const A=curArea();
  if(A){priorLightTick(A);checkSummon(A);checkChests(A);checkBars(A);if(!netGuestMirror()){checkSeals(A);checkLocks(A)} // a guest's floor follows the host's (js/net.js)
    const tx=Math.floor(player.x/T),ty=Math.floor(player.y/T),ex=A.exits.find(e=>exitTrigger(A,e,tx,ty))||A.exits.find(e=>e.rim&&rimStep(A,e)); // v0.94: doorways fire under your feet, not a tile early
    // The exit you just came out of wakes up 1 second after you arrive (owner, Nov 20; was "after walking 3 tiles away"):
    // you can run straight back in (to help a friend), but you can't flicker in and out. If you're already back on it when the
    // second is up, it takes you through then (you always arrive 2+ tiles off it, so arriving never counts as standing on it).
    const G=player.exitGuard;if(G&&time-player.exitGuardT>=1){player.exitGuard=null;if(ex===G)player.atExit=null}
    if(ex!==player.atExit){player.atExit=ex;if(ex&&ex!==player.exitGuard){
      // Built areas link straight through. You can leave with mobs on you (owner, Nov 19): reaching the edge is fair, and they reset behind you.
      if(ZONE_OF[ex.to]){if(inCombat())log('You slip away. What was chasing you loses your trail.','#9aa');if(ex.join)joinCross(A,ex);else enterZone(ZONE_OF[ex.to],A.id,ex.at,ex.land)}
      else if(ex.to==='chapel')log('The road north leads on to an old chapel. It is not built yet.','#9aa');
      else if(ex.to==='dungeon1_old')log('The chapel door is barred from within. Chanting carries through the wood. (Brother Iris\'s halls come in the next release.)','#f0c890');
      else log('This way is not built yet.','#9aa');}}
    return}
  const t=tileAt(player.x,player.y);
  if(t!==player.onTile){player.onTile=t;
    if(t===10)prompt('Old crypt','Old Zone: the first crypt, kept to compare. The Skeleton King waits at the end. Anything you pull will chase you until one of you dies.','Enter',()=>enterZone('dun'));
    if(t===8&&zoneId==='arena'){prompt('Leave the testing grounds?','Back to the crossroads.','Leave',()=>enterZone('cross'));}
    else if(t===8){if(inCombat())log('You can not leave while something is chasing you.','#ff8a80');else prompt('Leave Dungeon 1?','Leaving from the entrance resets the dungeon. Anything still alive will be back next time.','Leave',()=>enterZone('gy'));}
  }
}
// The Skeleton King: Bone Throw (v0.102, was a shadow bolt; same rules: a 2s cast you can see coming) and calls two skeletons at half health.
// Counters: stun or fear it mid-cast (Evade and Feign Death also break it off), or be out of range,
// Deflecting or inside Divine Aura when it lands. While casting it stands still. Returns true while casting.
// An attack slow on it slows the casting too (cast bar fills slower, longer wait between bolts).
const BOLT={first:3,every:5,cast:2,range:110}; // first cast after 3s, then 5s between casts: one bolt about every 7s
// A stun, fear, sleep, Evade or Feign Death (or the fight ending) breaks off a boss's cast.
// Phantasm mid-cast (owner, Dec 6): a spell already on its way at you lands on the Enchanter's decoy instead when the
// caster is close enough to be fooled by it (the same check as victimSolo), and fizzles into it like a melee hit.
function castOnDecoy(m,name){if(!decoy||dist(m,decoy)>=110)return false;floatText(decoy.x,decoy.y-20,'miss','#c8a0ff');
  log(cap(m.def.name)+"'s "+name.toLowerCase()+' fizzles into your Phantasm.','#c8a0ff');return true}
function interruptCast(m){if(!m.casting)return;const c=m.casting;m.casting=null;m.bolt=m.def.cast?m.def.cast.every:BOLT.every;if(c.heal)m.healCd=m.def.heal.every*0.6;if(c.grasp)m.graspCd=GRASP.every*0.6;if(c.toll)m.tollCd=TOLL.every*0.6;if(m.finale&&(c.toll||c.grasp))finaleNext(c.toll?'toll':'grasp');floatText(m.x,m.y-34,'Interrupted!','#9fb8e0');log(cap(m.def.name)+"'s spell is interrupted!",'#9fb8e0')}
function bossThink(m,dt){
  // The Enchanter's Slow Mind slows its spellcasting too: longer casts, longer gaps. The Shaman's Drowsy only slows attacks (v0.24).
  if(m.aslow>0&&m.slowCast)dt/=(m.aslowX||1.6);
  // v0.278: his head and bats (kingHeadStart below). He starts it at half health once any Bone Throw is out of his hand,
  // and stands still tearing his head off until the tell and the rip are done (kingHeadTick runs the clock).
  if(m.kh&&!m.kh.out)return true;
  if(!m.added&&!m.casting&&m.hp<m.maxhp/2){m.added=true;kingHeadStart(m);return true}
  if(m.casting){m.casting.t+=dt;
    if(m.casting.bone&&!m.casting.thrown&&m.casting.t>=m.casting.dur-BONE_FLIGHT)boneLaunch(m); // thrown a moment early so it lands with the hit (looks only)
    if(m.casting.t<m.casting.dur)return true;
    const foe=m.casting.foe;m.casting=null;m.bolt=BOLT.every;
    if(foe){if(!peerHere(foe)||dist(m,foe)>BOLT.range){boneLand(m,'miss');if(peerHere(foe))floatText(foe.x,foe.y-20,'MISS','#c8a0ff');return false} // at another player (multiplayer): their phone takes the hit
      boneLand(m,'hit');burst(foe.x,foe.y-8,'#e8e0c8',8);netSpellAlly(m,foe,8+2*m.lv,'Bone Throw','#c8a0ff',true);return false}
    if(castOnDecoy(m,'Bone Throw')){boneLand(m,'miss');return false}
    if(dist(m,player)>BOLT.range){boneLand(m,'miss');floatText(player.x,player.y-20,'MISS','#c8a0ff');log('The bone falls short. You were out of range.','#9fb8e0');return false}
    burst(player.x,player.y-8,'#e8e0c8',8); // bone shards (the same roll count as the old purple burst, so the sim is unchanged)
    if(player.buffs.deflect>0){boneLand(m,'dodge');floatText(player.x,player.y-20,'DODGE','#cfd6e0');log('You knock the bone aside.','#9fb8e0');return false}
    boneLand(m,'hit');
    let dmg=tankMods((8+2*m.lv)*rr(0.85,1.15));dmg=Math.max(1,Math.round(dmg));if(dev.god)dmg=0;dmg=Math.round(shieldDmg(dmg));player.hp-=dmg;if(dmg>0)floatText(player.x,player.y-20,String(dmg),'#c8a0ff');log('The Skeleton King hurls a bone at YOU for '+dmg+'.','#c8a0ff');if(player.hp<=0&&!lastStand())playerDie(m);
    return false}
  m.bolt=(m.bolt===undefined?BOLT.first:m.bolt)-dt;
  const bf=net.state==='on'?castFoe(m):player; // multiplayer: he throws at whoever he's fighting
  if(m.bolt<=0&&dist(m,bf)<BOLT.range&&sightClear(m,bf)){m.casting={name:'Bone Throw',t:0,dur:BOLT.cast,bone:1};if(bf!==player)m.casting.foe=bf;
    log('The Skeleton King raises a bone to throw! Stun or fear him, or get out of range.','#c8a0ff');return true}
  return false;
}

// The Skeleton King's head and bats (owner, Nov 29, v0.278; replaces his half-health skeleton call). At half health he
// grips his skull (the tell, about 1.3 s, standing still), rips it off, and bats pour out of his open neck: KING_BATS.solo,
// the same count in a group (bossAdds, js/spawns.js; perPlayer 0 since v0.335). The bats are real mobs (kbat in js/data/mobs.js): fragile, low damage,
// swooping round whoever he's fighting. He fights on headless, holding his head up high (looks: js/king8.js). When he
// dies, the living bats are gone at once (they fly back into him, looks only) and he dies as normal: XP, loot, quest.
// m.kh: e = seconds into the move (the rules' own clock, so it runs the same in the sim), n = bats out so far, want = how
// many, out = the tell is over, bats = the bat mobs.
function kingHeadStart(m){m.kh={e:0,n:0,want:bossAdds(KING_BATS.solo),out:false,bats:[]};m.casting=null;m.near=0;
  floatText(m.x,m.y-34,'The Skeleton King grips his skull!','#c8a0ff');log('The Skeleton King grips his own skull...','#c8a0ff')} // multiplayer: his clock goes out with him (js/net.js authSendMobs), so every phone plays it
// Every tick, stunned or not (update.js): the clock runs and the bats come out on time. A guest's copy only runs the clock.
function kingHeadTick(m,dt){const K=m.kh,T=khT();K.e+=dt;
  if(!K.sr&&K.e>=T.rip){K.sr=1;sfxMove('king_rip',m)}if(!K.sb&&K.e>=T.born){K.sb=1;sfxMove('king_bats',m)} // sound: the skull tears off, the bats burst out (a guest hears them too)
  if(m.mirror)return;
  if(!K.out&&K.e>=T.out){K.out=true;log('The Skeleton King tears off his head, and bats pour out of his neck!','#ffb37a')}
  while(K.n<K.want&&K.e>=T.born+K.n*KH_STAGGER)kingBatOut(m,K.n++)}
function kingBatOut(m,i){const n=m.kh.want,N={x:Math.round(m.x)+(m.dir<0?0:-1)};
  const sp={type:'kbat',x:N.x,y:m.y+2,timer:0,mob:null,group:null,lv:[m.lv,m.lv],noRespawn:true};if(blocked(sp.x,sp.y)){sp.x=m.x;sp.y=m.y}
  const b=spawn(sp);b.lord=m;b.state='chase';b.atPull=1;
  b.threat={p:m.threat.p,pet:m.threat.pet};if(m.threat.a){b.threat.a=Object.assign({},m.threat.a);b.allyHad=m.allyHad}addAggro(b,m); // they go for whoever he's fighting (addAggro: or the nearest living player, multiplayer)
  b.def=TYPES.kbat;b.maxhp=b.hp=Math.round(TYPES.kbat.hp+TYPES.kbat.hpl*b.lv); // one hit in any group: no group health (more players get more bats instead)
  b.burst=KH_BURST;b.fan=n>1?(i-(n-1)/2)/((n-1)/2):0;b.orb=i*2.4;b.ow=(i%2?1:-1)*(2.4+0.3*(i%3));b.orr=11+(i*5)%7;b.atk=1+0.25*i; // each its own swoop
  m.kh.bats.push(b)}
// A bat's fight (update.js, in place of walking up and swinging): it bursts out of his neck fanning sideways, then circles
// its target at its own speed and distance, nipping whenever its bite is ready and it's close enough.
function batSwoop(m,v,d,dt,spd){
  if(m.burst>0){m.burst-=dt;if(spd>0)moveToward(m,m.x+m.fan*40,m.y+8,spd,dt);return}
  m.orb+=m.ow*dt;const R=m.orr*(0.75+0.25*Math.cos(m.orb*1.3)),gx=v.x+Math.cos(m.orb)*R*1.3,gy=v.y+Math.sin(m.orb)*R*0.6;
  if(spd>0){const ox=m.x;moveToward(m,gx,gy,spd,dt);m.walk+=dt;if(Math.abs(m.x-ox)>0.01)m.dir=m.x>ox?1:-1}
  m.atk-=dt;if(m.atk<=0&&d<=reachOf(m)+10)batBite(m,v,KING_BATS.atkX)}
// The bite itself (his bats, and the crypt's own: js/cryptbats.js); x: how many times slower than a normal swing the next one comes.
function batBite(m,v,x){m.atk=MOBX.atk*x*(m.aslow>0?(m.aslowX||MOBX.aslow):1)*(m.discord>0?MOBX.discord:1);
    m.aimX=v.x;m.aimY=v.y;animSwing(m,v);if(net.state==='on')netSwing(m,v);
    if(v===decoy||(v&&v.pdec)){floatText(v.x,v.y-20,'miss','#c8a0ff')}else if(v&&(v.net||v.rpet)){}else if(v===pet||v===pet2)hurtPet(m,v);else hurtPlayer(m)}
// Gone without a kill: no XP, no loot, no log line, off the guest's list too.
function batGone(o){o.dead=true;o.hp=0;if(o.sp){o.sp.timer=Infinity;o.sp.mob=null}if(player.target===o)player.target=null;
  if(o.mirror&&typeof mirrors!=='undefined')mirrors.delete(o.nid);setTimeout(()=>{const i=mobs.indexOf(o);if(i>=0)mobs.splice(i,1)},0)} // later, not mid-loop
// He dies (killMob, before his death plays): note where each living bat is (they fly home into his neck, js/king8.js)
// and take them out of the fight. A guest's copy does the same with its copies of the host's bats.
function kingDeathBats(m){const live=(m.mirror?mobs.filter(o=>o.mirror&&o.def.swoop):m.kh.bats).filter(o=>!o.dead);
  m.kh.back=live.map(o=>({x:o.x,y:o.y}));live.forEach(batGone)}
// The fight resets (you died or got away; he walks home and heals): bats gone, head back on, the move can happen again.
function kingHeadReset(m){if(!m.kh)return;m.kh.bats.forEach(o=>{if(!o.dead)batGone(o)});m.kh=null;m.added=false}

// A named with adds (Old Gnawbone): at each share of health it squeals and rats burrow out of the nearest holes in the walls.
// Seen coming: the squeal and a puff of dirt at each hole before the rats join the fight. Holes come from the map (h tiles).
// v0.170 (owner: they ran out too quickly): a rat from a wall hole really takes this long to climb out, and only then
// chases you. Seconds: head-on down through the hole, out onto the floor, turn sideways (js/anim.js draws it).
const HOLE_CLIMB={climb:0.9,down:0.5,turn:0.35};
function namedAdds(m){
  const list=m.def.adds;m.addsDone=m.addsDone||0;
  while(m.addsDone<list.length&&m.hp<=m.maxhp*list[m.addsDone].at){
    const a=list[m.addsDone++],A=curArea(),holes=(A?A.holes:[]).filter(h=>Math.hypot(h.x-m.x,h.y-m.y)<160).sort((p,q)=>Math.hypot(p.x-m.x,p.y-m.y)-Math.hypot(q.x-m.x,q.y-m.y));
    castPlay(m,'squeal');floatText(m.x,m.y-26,a.shout||'SQUEAL!','#ffb37a',true);log(cap(m.def.name)+' '+(a.say||'squeals, and rats pour out of the walls!'),'#ffb37a');
    if(a.from==='ground')holes.length=0; // rising from the earth beside it, not out of wall holes
    for(let i=0,n=bossAdds(a.n);i<n;i++){const h=holes[i%Math.max(1,holes.length)],sp={type:a.type,x:h?h.x:m.x+(i?16:-16),y:h?h.y:m.y+6,timer:0,mob:null,group:null,lv:[a.lv,a.lv],noRespawn:true};
      if(blocked(sp.x,sp.y)){sp.x=m.x;sp.y=m.y}const r=spawn(sp);r.state='chase';addAggro(r,m);if(a.spd)r.spd=a.spd;/* adds.spd: this add runs at its own speed */if(a.hpX){r.hpX=a.hpX;r.maxhp=r.hp=Math.round(r.maxhp*a.hpX)}/* adds.hpX: a frailer add (B1: fast but quick to swat) */ // Out of a hole the rat just climbs out, no dirt (owner, v0.164); summoned beside him it still kicks up a puff.
      if(h){r.climb=HOLE_CLIMB.climb+HOLE_CLIMB.down+HOLE_CLIMB.turn;animEmerge(r,h)}else burst(r.x,r.y-4,a.col||'#5a4836',10,true)}
  }
}

/* ---------- Wolfwood (v0.40): a wandering named, wolves that flee, a boar that charges ---------- */
// Greyfang walks his route point to point at a stroll. If something blocks him for a few seconds he skips to the next point.
function walkRoute(m,dt){const R=m.sp.route;if(m.ri===undefined){m.ri=0;m.stuck=0}
  const p=R[m.ri],ox=m.x,oy=m.y;
  if(pathTo(m,p.x,p.y,m.def.spd*0.4,dt)||Math.hypot(m.x-p.x,m.y-p.y)<4){m.ri=(m.ri+1)%R.length;m.stuck=0}
  else if(Math.hypot(m.x-ox,m.y-oy)<0.05){m.stuck+=dt;if(m.stuck>3){m.ri=(m.ri+1)%R.length;m.stuck=0}}
  m.hx=m.x;m.hy=m.y} // home is wherever he left the path, so a reset doesn't walk him through the trees
// Below its flee share of health a wolf runs off in a random direction for a few seconds (once per fight). Anything idle it runs past joins in.
// A snare slows the run; a root stops it.
const FLEE_TIME=4;
function wolfFlee(m,dt,spd){
  if(!m.fled&&wornTrick('noFlee'))return false; // Greyfang's Ruff: hurt wolves can't run from you (pink trick)
  if(!m.fled&&m.hp<=m.maxhp*m.def.flee){m.fled=true;m.fleeT=FLEE_TIME;floatText(m.x,m.y-20,'flees!','#ffb37a');log(cap(m.def.name)+' turns tail and runs!','#ffb37a')}
  if(!(m.fleeT>0))return false;
  m.fleeT-=dt;
  // Runs for a random open spot nearby (owner, Nov 19), then another if there's time left. Not toward other packs yet (backlog).
  if(!m.fleeTo||Math.hypot(m.x-m.fleeTo.x,m.y-m.fleeTo.y)<4)m.fleeTo=randomRunSpot(m,player)||{x:m.x+(m.x-player.x),y:m.y+(m.y-player.y)};
  if(spd>0)pathTo(m,m.fleeTo.x,m.fleeTo.y,spd*1.05,dt);
  mobs.forEach(o=>{if(o!==m&&!o.dead&&o.state==='idle'&&Math.hypot(o.x-m.x,o.y-m.y)<40){engage(o);log(cap(o.def.name)+' is drawn in by the fleeing wolf!','#ffb37a')}});
  return true}
// The boar: when you're a little way off it stops and lowers its head (you see it coming), then rushes you at three times its speed
// and hits the moment it arrives. A root or stun during the wind-up wastes it. Every 8 seconds at most.
const CHARGE={min:34,max:120,wind:0.7,cd:8,spd:3.2};
function boarCharge(m,v,d,dt,spd){
  m.chargeCd=Math.max(0,(m.chargeCd===undefined?1.5:m.chargeCd)-dt);
  if(m.rush){m.rushT=(m.rushT||0)+dt;if(spd<=0||m.rushT>1.5){m.rush=false;m.rushT=0;return false} // rooted, or a tree in the way: give up the rush
    moveToward(m,v.x,v.y,m.def.spd*CHARGE.spd,dt);if(dist(m,v)<=reachOf(m)){m.rush=false;m.rushT=0;m.atk=0;sfxMove('boar_ram',m);floatText(m.x,m.y-18,'CHARGE!','#ffb37a');burst(v.x,v.y-4,'#c8b89a',8)}return true}
  if(m.wind>0){m.wind-=dt;m.dir=v.x>m.x?1:-1;if(m.wind<=0)m.rush=true;return true}
  if(m.chargeCd<=0&&d>=CHARGE.min&&d<=CHARGE.max&&spd>0){m.wind=CHARGE.wind;m.chargeCd=CHARGE.cd;if(net.state==='on')netTell(m,'charge');return true}
  return false}

/* ---------- Ruined Chapel (v0.62): cult camps that call for help, the chanter's song, casters, wisps, Ember Brand ---------- */
// The chapel's east gate: barred from the inside. Walk up to it inside the wall and you lift the bar (it stays open for good,
// for every character); from the ledge outside it won't budge.
function checkBars(A){(A.bars||[]).forEach(b=>{const tx=Math.floor(player.x/T),ty=Math.floor(player.y/T),near=Math.abs(tx-b.tx)<=1&&Math.abs(ty-b.ty)<=1;
  if(near&&!b.near&&!b.open){const inside=b.from==='W'?tx<b.tx:b.from==='E'?tx>b.tx:b.from==='N'?ty<b.ty:ty>b.ty;
    if(inside){b.open=true;A.map[b.ty][b.tx]=0;A.pathDirty=1; /* NEW1: rebuilt walking maps next visit, as before */ const g=store.get('ashfen-gates',{});g[b.id]=1;store.set('ashfen-gates',g);burst(b.tx*T+8,b.ty*T+4,'#c8b89a',10,true);
      log('You lift the heavy bar and the east gate creaks open. A steep path leads down toward the crossroads.','#f0c890');floatText(b.tx*T+8,b.ty*T-10,'Gate open','#f0c890',true)}
    else log('The gate is barred from the other side.','#9aa')}
  b.near=near})}
// Camps (cultists): the first of a camp to be pulled shouts, and the nearest other camp within CAMP_CALL comes running.
// One shout per camp, and the camp that answers doesn't shout again, so one pull brings at most two camps.
const CAMP_CALL=128;
function campCall(m){
  if(!m.sp.group)return;const mine=mobs.filter(o=>!o.dead&&o.sp.group===m.sp.group);if(mine.some(o=>o.shouted))return;mine.forEach(o=>o.shouted=true);
  let best=null,bd=CAMP_CALL;mobs.forEach(o=>{if(o.dead||!o.def.camp||o.sp.group===m.sp.group||o.state!=='idle'||!o.sp.group)return;const d=Math.hypot(o.x-m.x,o.y-m.y);if(d<bd&&!wallBetween(m,o)){bd=d;best=o}});
  if(!best)return;
  floatText(m.x,m.y-26,'TO ME!','#ffb37a',true);log(cap(m.def.name)+' shouts for help!','#ffb37a');
  mobs.forEach(o=>{if(!o.dead&&o.sp.group===best.sp.group){o.shouted=true;engage(o);log(cap(o.def.name)+' answers the call!','#ffb37a')}})}
// A shout doesn't carry through a wall (the chapel's stone wall, a fence): true if one stands on the line between two mobs.
function wallBetween(a,b){const A=curArea();if(!A)return false;const n=Math.ceil(Math.hypot(b.x-a.x,b.y-a.y)/4);
  for(let i=1;i<n;i++){const x=Math.floor((a.x+(b.x-a.x)*i/n)/T),y=Math.floor((a.y+(b.y-a.y)*i/n)/T),c=A.rows[y]&&A.rows[y][x],t=c&&AREA_TILES[c];if(t&&(t.tags.indexOf('wall')>=0||t.tags.indexOf('border')>=0))return true}
  return false}
// The chanter: every CHANT.every seconds while it fights it sings, and its camp (itself too) hits CHANT.x harder for CHANT.dur s.
const CHANT={every:7,dur:6,x:1.25,first:2};
function chantThink(m,dt){m.chantCd=(m.chantCd===undefined?CHANT.first:m.chantCd)-dt;if(m.chantCd>0)return;m.chantCd=CHANT.every;
  const mates=mobs.filter(o=>!o.dead&&(o===m||(m.sp.group&&o.sp.group===m.sp.group))&&dist(o,m)<90);
  mates.forEach(o=>{o.chantT=CHANT.dur});castPlay(m,'chant');floatText(m.x,m.y-24,'chants','#e0c3ff');burst(m.x,m.y-10,'#c8a0ff',6);
  log(cap(m.def.name)+' chants, and '+(mates.length>1?'its camp fights harder':'it fights harder')+'!','#e0c3ff')}
// Casters (ashcallers, summoners, Brother Tallow): a spell with a cast bar over its head. Stands still while casting. A stun, fear,
// sleep, Evade or Feign Death breaks it off (interruptCast); out of range when it lands = it misses.
function mobCast(m,dt){const c=m.def.cast;
  if(m.aslow>0&&m.slowCast)dt/=(m.aslowX||1.6);
  if(m.casting){m.casting.t+=dt;if(m.casting.t<m.casting.dur)return true;const foe=m.casting.foe;m.casting=null;m.bolt=c.every;castPlay(m,'bolt');
    if(foe){if(!peerHere(foe)||dist(m,foe)>c.range||!sightClear(m,foe)){if(peerHere(foe))floatText(foe.x,foe.y-20,'MISS',c.col);return false} // at another player (multiplayer)
      const hit=()=>{burst(foe.x,foe.y-8,c.col,8);netSpellAlly(m,foe,c.boss?(8+2*m.lv):(m.def.dmg+m.def.dmgl*m.lv)*c.x,c.name,c.col)};
      if(c.fling){malFling(m,foe,hit);return false} // Malrec throws his as a fireball that lands when it reaches them (MALREC10)
      {const o=mobBoltFrom(m);beams.push({x1:o.x,y1:o.y,x2:foe.x,y2:foe.y-8,t:0,col:c.col})}hit();return false}
    if(castOnDecoy(m,c.name))return false;
    if(dist(m,player)>c.range){floatText(player.x,player.y-20,'MISS',c.col);log('The '+c.name.toLowerCase()+' falls short. You were out of range.','#9fb8e0');return false}
    if(!sightClear(m,player)){floatText(player.x,player.y-20,'MISS',c.col);log('The '+c.name.toLowerCase()+' breaks on the wall.','#9fb8e0');return false} // v0.126
    const land=()=>{if(player.dead)return;burst(player.x,player.y-8,c.col,8);
      if(player.buffs.deflect>0){floatText(player.x,player.y-20,'DODGE','#cfd6e0');log('You dodge the '+c.name.toLowerCase()+'.','#9fb8e0');return}
      mobSpellHit(m,c.boss?(8+2*m.lv):(m.def.dmg+m.def.dmgl*m.lv)*c.x,c.name,c.col)};
    if(c.fling){malFling(m,player,land);return false} // Malrec's flies from his cuff as a fireball and lands on arrival (MALREC10)
    {const o=mobBoltFrom(m);beams.push({x1:o.x,y1:o.y,x2:player.x,y2:player.y-8,t:0,col:c.col})}land();return false}
  m.bolt=(m.bolt===undefined?c.first:m.bolt)-dt;
  const cf=net.state==='on'?castFoe(m):player; // multiplayer: it casts at whoever it's fighting
  if(m.bolt<=0&&dist(m,cf)<c.range&&(!c.far||dist(m,cf)>(m.def.reach||0)+c.far)&&(victim(m)===player||cf!==player)&&sightClear(m,cf)){ // far: only casts at someone out of his reach (Malrec swings up close)
    m.casting={name:c.name,t:0,dur:c.dur};if(cf!==player)m.casting.foe=cf;
    if(c.boss)log(cap(m.def.name)+' begins casting '+c.name+'! Stun or fear it, or get out of range.',c.col);return true}
  return false}
// A spell or burn on you from a mob: same softening as the King's bolt (Warrior passives, shields), plus the level gap.
function mobSpellHit(m,base,label,col){
  let dmg=base*rr(0.85,1.15);const ld=m.lv-player.lvl;dmg*=ld>0?1+0.15*ld:Math.max(0.7,1+0.05*ld);if(m.chantT>0)dmg*=CHANT.x;
  dmg=Math.max(1,Math.round(tankMods(dmg)));if(dev.god)dmg=0;dmg=Math.round(shieldDmg(dmg));player.hp-=dmg;
  if(dmg>0)floatText(player.x,player.y-20,String(dmg),col);log(cap(m.def.name)+"'s "+label.toLowerCase()+' hits YOU for '+dmg+'.','#ff8a80',dmg>=maxHP(player.lvl)*0.2?'main':'fight');
  unhide('You are no longer hidden.');if(player.hp<=0&&!lastStand())playerDie(m)}
// Ash wisps: every so often one gutters out in a puff and flares up again a few steps from you, somewhere else.
function wispBlink(m,dt){m.blinkCd=(m.blinkCd===undefined?rr(3,5):m.blinkCd)-dt;if(m.blinkCd>0||m.root>0)return false;m.blinkCd=rr(5,7);
  const v=victim(m),a0=rng()*6.283;for(let k=0;k<8;k++){const an=a0+k*0.785,x=v.x+Math.cos(an)*26,y=v.y+Math.sin(an)*20;
    if(!blocked(x,y)&&!blocked(x,y-6)){burst(m.x,m.y-8,'#8a8590',8);m.x=x;m.y=y;burst(x,y-8,'#ffd27a',8);floatText(x,y-22,'blinks','#ffd27a');return true}}
  return false}
// Brother Tallow grows an ash wisp between his hands (the summoner's idle, for real): he stands still while it swells, then it drops
// beside him and joins the fight. Frail, no loot; two alive and three a fight in any group, like the Prior's dead. They go out when he walks home.
const BIRTH={first:7,every:14,grow:0.9,max:2,total:3,hpX:0.45,lv:12};
function birthThink(m,dt){
  if(m.birthT>0){m.birthT-=dt;if(m.birthT>0)return true;wispBorn(m);return false}
  if(m.casting)return false;
  m.birthCd=(m.birthCd===undefined?BIRTH.first:m.birthCd)-dt;if(m.birthCd>0)return false;m.birthCd=BIRTH.every;
  m.born=(m.born||[]).filter(o=>!o.dead);if(m.born.length>=BIRTH.max||(m.bornN||0)>=BIRTH.total)return false;
  m.bornN=(m.bornN||0)+1;m.birthT=BIRTH.grow;castPlay(m,'birth');log(cap(m.def.name)+' cups a spark between his hands, and it grows...','#ffd27a');return true}
function wispBorn(m){let x=m.x,y=m.y;for(let k=0;k<8;k++){const an=rng()*6.283,qx=m.x+Math.cos(an)*rr(16,24),qy=m.y+Math.sin(an)*rr(10,16);if(!blocked(qx,qy)){x=qx;y=qy;break}}
  const w=spawn({type:'wisp',x:x,y:y,timer:0,mob:null,group:m.sp.group,lv:[BIRTH.lv,BIRTH.lv],noRespawn:true});w.noLoot=1;w.hpX=BIRTH.hpX;w.maxhp=w.hp=Math.round(w.maxhp*BIRTH.hpX);w.state='chase';w.threat.p=1;addAggro(w,m);m.born.push(w);
  burst(x,y-8,'#ffd27a',12);floatText(x,y-22,'a wisp is born','#ffd27a');log('An ash wisp tears free of his hands!','#ffd27a')}
function birthReset(m){(m.born||[]).forEach(o=>{if(!o.dead)batGone(o)});m.born=null;m.bornN=0;m.birthT=0;m.birthCd=undefined}
// Ember Brand (Brother Tallow): a ring of embers flares under you; 1.5 s to step out of it, then a big burn inside.
const BRAND={first:5,every:9,dur:1.5,r:20,x:1.5},hazards=[];
function brandThink(m,dt){if(m.casting)return;const bt=net.state==='on'?castFoe(m):player; // multiplayer: under whoever it's fighting
  m.brandCd=(m.brandCd===undefined?BRAND.first:m.brandCd)-dt;if(m.brandCd>0||dist(m,bt)>120)return;m.brandCd=BRAND.every;
  {const h={x:bt.x,y:bt.y,r:BRAND.r,t:0,dur:BRAND.dur,m:m};hazards.push(h);if(net.state==='on')netHazard(h)}castPlay(m,'brand');floatText(m.x,m.y-26,'Ember Brand!','#ff8a3c');log(cap(m.def.name)+' brands the ground under you with embers! Move!','#ff8a3c')}
function updateHazards(dt){for(let i=hazards.length-1;i>=0;i--){const h=hazards[i];if(!h.lit){h.lit=1;sfxHazard(h)}h.t+=dt;if(h.t<h.dur)continue;hazards.splice(i,1);sfxHazard(h,1);
  for(let k=0;k<14;k++)parts.push({x:h.x+rr(-h.r,h.r),y:h.y+rr(-h.r*0.6,h.r*0.6),vx:rr(-6,6),vy:-rr(14,30),t:0,life:0.7,col:k%2?'#ff8a3c':'#ffd27a'});
  if(player.dead||!h.m||h.m.dead)continue; // multiplayer: every phone checks its own player's feet against every ring
  if(Math.hypot((player.x-h.x)/h.r,(player.y-h.y)/(h.r*0.6))<=1)mobSpellHit(h.m,(8+2*h.m.lv)*(h.mult||BRAND.x),h.label||'Ember Brand','#ff8a3c');else log('The embers flare where you stood.','#9aa')}}

/* ---------- Dungeon 1 (v0.63): the altar switch, menders, Grasp of the Deep, Toll, Candle Wake ---------- */
// The altar: walk up to it and the stone slab behind it grinds aside, opening the stairs down. Shut again on every visit.
function checkSeals(A){A.seals.forEach(sl=>{if(sl.open||!sl.obj||sl.named)return;const o=sl.obj;
  const near=[player].concat(peersHere()).some(p=>{const tx=Math.floor(p.x/T),ty=Math.floor(p.y/T);return tx>=o.x-1&&tx<=o.x+o.w&&ty>=o.y-1&&ty<=o.y+o.h+1}); // anyone in the group can open it (multiplayer)
  if(near&&!sl.near){sl.open=true;for(let y=sl.y0;y<=sl.y1;y++)for(let x=sl.x0;x<=sl.x1;x++)A.map[y][x]=0;pathReset(); // mobs can path through it now
    const cx=(sl.x0+sl.x1+1)*T/2,cy=sl.y0*T+8;burst(cx,cy,'#8a8690',16,true);floatText(cx,cy-14,'The slab grinds aside','#f0c890',true);
    log('You lay a hand on the altar. Behind it, a stone slab grinds aside, and steps lead down into the sound of water.','#f0c890')}
  sl.near=near})}
// Healers (the fen mender, Brother Malrec): when one of its group drops below heal.below of its health, it starts a cast
// (a bar over its head; a boss one shows mid-screen) that heals the most hurt one by heal.x of their health. Stun, fear,
// sleep or Evade breaks it off. It never heals itself. Returns true while casting (it stands still).
function healThink(m,dt){const h=m.def.heal;
  if(m.aslow>0&&m.slowCast)dt/=(m.aslowX||1.6);
  if(m.casting&&m.casting.heal){m.casting.t+=dt;if(m.casting.t<m.casting.dur)return true;const t=m.casting.who;m.casting=null;m.healCd=h.every;castPlay(m,'heal');
    if(!t||t.dead)return false;const n=Math.round(t.maxhp*h.x);t.hp=Math.min(t.maxhp,t.hp+n);floatText(t.x,t.y-24,'+'+n,h.col);burst(t.x,t.y-8,h.col,8);
    log(cap(m.def.name)+(t===m?' heals itself':' heals '+t.def.name)+' for '+n+'.',h.col);return false}
  if(m.casting)return false;
  m.healCd=(m.healCd===undefined?h.first:m.healCd)-dt;if(m.healCd>0)return false;
  const hurt=mobs.filter(o=>o!==m&&!o.dead&&!o.def.drift&&m.sp.group&&o.sp.group===m.sp.group&&dist(o,m)<130&&o.hp<o.maxhp*h.below).sort((a,b)=>a.hp/a.maxhp-b.hp/b.maxhp)[0];
  if(!hurt)return false;
  m.casting={name:h.name,t:0,dur:h.dur,heal:1,who:hurt,boss:h.boss};floatText(m.x,m.y-26,h.name+'!',h.col);
  log(cap(m.def.name)+' begins casting '+h.name+' on '+hurt.def.name+'! Stun or fear it to stop the heal.',h.col);return true}
// Player crowd control from mobs: held = can't move (you can still cast); stunT = can't move or act.
// Grasp of the Deep (the Drowned Prior; reworked v0.66, owner Nov 21: "slow you down hard", not a hold): ripples spread on
// spots round you (a boss bar mid-screen, 1.5 s), then pale hands rise there: still on one = slowed hard for a few seconds
// and a light hit. Stun or fear stops it.
// Boss pass (v0.79, owner Nov 24: "too easy to walk around"): three spots, not one: under you, one where you're heading
// (so walking straight on doesn't save you) and one beside you. And every so often one of his drowned dead climbs out of
// the water to join him (two at most).
const GRASP={first:5,every:9,dur:1.5,r:15,slow:3.5,x:0.6,ahead:1.0,side:26},MIRE_SLOW=0.35;
const RISEN={first:12,every:18,max:2,total:2,lv:14}; // total: per fight (v0.79: endless risers stalled a kiting Bard forever)
// Toll (the Bellringer). Boss pass (v0.79, owner Nov 24: "quiet and bland"): graded by distance. Close in you're stunned,
// longer the closer (stunMax right next to him down to stunMin at stunR); further out you're slowed, fading with distance
// to slowR (about the size of his foundry). A sound wave rolls out, the screen shakes and dust falls from the ceiling.
// v0.175 (owner, Nov 28: "one wave that hits the floor so it reads better"): the toll is ONE shockwave ring rolling out
// along the floor from the bell (spd px/s, out to slowR). Nothing happens until its line crosses you; then it slows you
// and hurts you, both harder the closer you are to the bell (full right by him, down to minX of the damage at the edge).
// Point-blank (inside stunR) still stuns, so hugging him is still the mistake. Distances are measured on the floor's
// squashed circle (the ring is drawn 0.6 as tall as wide), so it hits exactly when the line you see reaches your feet.
// v0.182 (owner: too fast, even a Wizard couldn't blink over it): spd 170 -> 90, so it takes ~1.7 s to cross his room,
// and it only lands if its line sweeps over where you stand: blink or hop across it (to the inside) and it misses you.
// Dec 18: the hop is gone; a pillar, the fallen bell or the bell mould between you and him takes it (tollCover).
const TOLL={first:4,every:10,dur:1.5,stunR:36,stunMax:3,stunMin:1,slowR:150,slow:3,slowMax:0.5,x:1.2,spd:90,minX:0.25};
const floorDist=(a,b)=>Math.hypot(b.x-a.x,(b.y-a.y)/0.6);
const inWater=e=>{const A=slowArea;if(!A)return false;const x=Math.floor(e.x/T),y=Math.floor(e.y/T);return x>=0&&y>=0&&x<A.w&&y<A.h&&!!A.slow[y*A.w+x]};
const finX=m=>m.finale?FINALE.dmg:1; // the finale's returning bosses hit softer
const onSpot=(s)=>Math.hypot((player.x-s.x)/GRASP.r,(player.y-s.y)/(GRASP.r*0.6))<=1;
function graspThink(m,dt){
  if(m.def.grasp&&m.state==='chase')riseDead(m,dt);
  if(m.casting&&m.casting.grasp){const c=m.casting;c.t+=dt;if(c.t<c.dur)return true;m.casting=null;m.graspCd=GRASP.every;castPlay(m,'grasp');if(m.finale)finaleNext('grasp');
    graspLand(m,c.spots);if(net.state==='on')netZone({t:'gl',i:m.nid,s:c.spots.map(q=>[Math.round(q.x),Math.round(q.y)])}); // multiplayer: everyone's phone checks its own player's feet
    return false}
  if(m.casting)return false;
  if(m.finale){if(!finaleTurn('grasp')||foeDist(m)>200)return false}
  else{m.graspCd=(m.graspCd===undefined?GRASP.first:m.graspCd)-dt;if(m.graspCd>0||foeDist(m)>=160)return false}
  // Where they're heading: the way they face, about a second of walking on. A spot inside a wall slides back toward them.
  // P: whoever he's fighting (multiplayer: another player's facing is just the way they look while they walk).
  const P=net.state==='on'?castFoe(m):player,ah=PSPEED*GRASP.ahead,fx=P===player?(player.fx||0):(P.moving?P.dir:0),fy=P===player?(player.fy||0):0,side=rng()<0.5?-1:1,spots=[{x:P.x,y:P.y}];
  const fit=(x,y)=>{for(let k=0;k<4&&blocked(x,y);k++){x=(x+P.x)/2;y=(y+P.y)/2}return{x:x,y:y}};
  if(fx||fy)spots.push(fit(P.x+fx*ah,P.y+fy*ah));
  spots.push(fit(P.x+(fy?-fy:1)*side*GRASP.side,P.y+(fx||0)*side*GRASP.side*0.6));
  m.casting={name:'Grasp of the Deep',t:0,dur:GRASP.dur,grasp:1,boss:1,spots:spots};if(net.state==='on')netZone({t:'gs',i:m.nid,s:spots.map(q=>[Math.round(q.x),Math.round(q.y)])}); // the ripples show on every phone
  log('The water ripples all round you! Find still water.','#9fd8c0');return true}
// The hands rise on the spots: anyone still standing on one is slowed and hit. Each phone checks its own player (multiplayer).
function graspLand(m,spots){let caught=false;if(spots.length)sfxMove('prior_grasp',spots[0]); // sound: the drowned, as the hands come up (guests too)

  spots.forEach(s=>{for(let k=0;k<5;k++){const an=k*1.257+rr(-0.3,0.3);hands.push({x:s.x+Math.cos(an)*GRASP.r*0.7,y:s.y+Math.sin(an)*GRASP.r*0.42,t:0,life:1.4})}
    if(!caught&&onSpot(s))caught=true});
  if(caught){player.mireT=GRASP.slow;hands.push({x:player.x,y:player.y,t:0,life:GRASP.slow,on:1});
    floatText(player.x,player.y-28,'SLOWED','#9fd8c0',true);log('Pale hands rise out of the water and drag at your legs!','#9fd8c0');mobSpellHit(m,(8+2*m.lv)*GRASP.x*finX(m),'Grasp of the Deep','#9fd8c0')}
  else log('Pale hands rise all round you and close on nothing.','#9fb8e0')}
// His drowned dead (v0.79): now and then, while he fights in his water, one claws up out of it beside him (two up at most).
// Two per fight at most (they reset if he walks home). They give no loot and never come back once killed.
function riseDead(m,dt){if(!inWater(m))return;m.riseCd=(m.riseCd===undefined?RISEN.first:m.riseCd)-dt;if(m.riseCd>0)return;m.riseCd=RISEN.every;
  m.risen=(m.risen||[]).filter(o=>!o.dead);if(m.risen.length>=RISEN.max||(m.riseN||0)>=RISEN.total)return; // the same 2 per fight in any group (owner, Dec 6: consistent)
  m.riseN=(m.riseN||0)+1; // count each riser so RISEN.total caps the fight (this sat inside the comment above, so the cap never worked)
  let x=m.x,y=m.y;for(let k=0;k<8;k++){const an=rng()*6.283,qx=m.x+Math.cos(an)*rr(18,34),qy=m.y+Math.sin(an)*rr(12,22);if(!blocked(qx,qy)){x=qx;y=qy;break}}
  const d=spawn({type:'dead',x:x,y:y,timer:0,mob:null,group:m.sp.group,lv:[RISEN.lv,RISEN.lv],noRespawn:true});d.noLoot=1;d.state='chase';d.threat.p=1;addAggro(d,m);m.risen.push(d);
  burst(x,y-4,'#9fd8c0',12,true);floatText(x,y-20,'rises','#9fd8c0');log('The water churns, and one of the drowned dead claws its way up!','#9fd8c0')}
// Face-down dead (Dec 14, Dungeon 1's cistern, owner: "some of the dead lie face down in the water and stand up as you
// come close"). A spawn line with lying=1 (js/area.js) makes a mob that lies flat (render.js lieDraw) and doesn't wander or
// notice anything farther than LIE.r (noticeRange in combat.js returns it: about 3.5 tiles, any player or pet, line of
// sight as usual). Coming that close, or hitting or pulling it or a packmate, puts it in the fight; update.js then calls
// lieUp: the same churn of water, 'rises' and log line as the Prior's drowned dead clawing up (riseDead above), and it
// spends LIE.up seconds getting to its feet (can be hit, doesn't move or swing) before it fights like any other.
// Multiplayer: the host decides; guests get 'lying' in the monster update (js/net.js) and play the same rise on their copy.
const LIE={r:56,up:0.9}; // owner Dec 14 15:25: waiting dead rise out of what we already have (render.js lieDraw)
// GD1 (Dec 14): a corpse waiting right below an open grave (fresh_dig) climbs out of that grave instead of a hole in the floor.
const graveAt=m=>{if(m._gr===undefined){const A=curArea(),tx=Math.floor(m.hx/T),ty=Math.floor(m.hy/T)-1;m._gr=!!A&&A.objs.some(o=>o.kind==='fresh_dig'&&o.y===ty&&tx>=o.x&&tx<o.x+o.w)}return m._gr};
// Not there to be picked yet: a corpse still under the water, the floor or in its grave. Next, Tab, taps
// and auto-target skip them, so Auto never swings at empty ground and gives the scare away. Bone heaps show, so they count.
const unseen=m=>!!(m.lying&&!m.def.flit&&m.def.img!=='skel'&&m.def.death!=='bones');
function lieUp(m){if(!m.lying)return;m.lying=0;m.getUp=LIE.up;lieRiseFx(m)}
// The rite at the Ring of Ash (CHAPEL1 question 46, owner Dec 20): Brother Tallow, the fen chanters and the zealot whose home is beside an
// ash_circle stand still facing it (the zealot just stands with them) and chant (render.js riteCast: the chanters raise their censers on a counted beat, a third
// of a beat apart; Tallow kindles a spark between his raised hands and the circle throws embers with it, riteEmbers below).
// While they chant they only notice someone who comes within RITE.notice (like the cistern's dead), so you can walk up, watch
// and pull. Pulled or hit, the chant breaks off (one log line) and they fight as usual; back home and calm, they chant again.
// No new rules or numbers. Guests see it too: it only needs the mob's kind, where it stands and that it's idle.
const RITE={r:3.6*T,notice:LIE.r,kinds:{chanter:1,acolyte:1,zealot:1},cyc:3.3,kindle:[2.0,2.9],trickle:0.35};
// The circle this mob chants round ({x,y} in pixels, its embers' heap), or null. Worked out once per mob from where it lives.
function riteRing(m){if(m._rite!==undefined)return m._rite;m._rite=null;if(!RITE.kinds[m.def.img])return null;const A=curArea();if(!A)return null;
  const hx=m.hx!=null?m.hx:m.x,hy=m.hy!=null?m.hy:m.y;
  A.objs.forEach(o=>{if(o.kind!=='ash_circle')return;const x=o.x*T+(o.w||3)*T/2,y=o.y*T+(o.h||3)*T/2+2;if(Math.hypot(x-hx,y-hy)<RITE.r)m._rite={x:x,y:y}});return m._rite}
// Chanting right now: idle at home by its circle (not walking back, not in a fight).
function riteOn(m){return !m.dead&&m.state==='idle'&&!!riteRing(m)&&!(m.stun>0||m.mez>0)}
// The idle tick while chanting: walk back to its spot if it drifted, else stand. Remembers it was chanting, for the break.
function riteTick(m,dt){m._riteWas=1;if(m.hx!=null&&Math.hypot(m.x-m.hx,m.y-m.hy)>2)moveToward(m,m.hx,m.hy,m.def.spd*0.35,dt)}
// Called every tick: the first moment out of the rite into a fight, the chant breaks off.
function riteBreak(m){if(m._riteWas&&m.state==='chase'){m._riteWas=0;if(!m.mirror&&m.def.img==='acolyte')log('The chant round the Ring of Ash breaks off. Brother Tallow turns on you!','#ff8a3c')}}
// Where a chanter is in his beat (0..RITE.cyc), each a third of a beat apart (by where he stands); Tallow sets the beat.
function ritePhase(m){const o=m.def.img==='acolyte'?0:(m.hx||m.x)<(riteRing(m)||{x:0}).x?RITE.cyc/3:RITE.cyc*2/3;return (time+o)%RITE.cyc}
// The circle's embers while anyone chants round it: a slow trickle, and a flare when Tallow kindles his spark.
function riteEmbers(A,dt){A.objs.forEach(o=>{if(o.kind!=='ash_circle')return;const x=o.x*T+(o.w||3)*T/2,y=o.y*T+(o.h||3)*T/2+2;if(!(x>camX-16&&x<camX+VW+16&&y>camY-16&&y<camY+VH+16))return; // on screen only
  const who=mobs.filter(m=>riteOn(m)&&riteRing(m)&&riteRing(m).x===x&&riteRing(m).y===y);if(!who.length)return;
  const ember=n=>{for(let i=0;i<n;i++)A.sparks.push({x:x+vr(-5,5),y:y+vr(-2,2),vx:vr(-5,5),vy:-vr(16,30),t:0,life:vr(0.7,1.2)})};
  o.riT=(o.riT==null?vr(0,RITE.trickle):o.riT)-dt;if(o.riT<=0){o.riT=vr(RITE.trickle*0.6,RITE.trickle*1.6);ember(1)}
  const L=who.find(m=>m.def.img==='acolyte');if(L){const p=ritePhase(L),k=p>=RITE.kindle[0]&&p<RITE.kindle[1];if(k&&!o.riK){ember(5);ambCrit('spark',{x:x,y:y})}o.riK=k}})}
function lieRiseFx(m){if(m.def.flit){cbWake(m);return} // a sleeping bat drops off the wall (js/cryptbats.js)
  m.getUp0=time;m.getUp=LIE.up;const skel=m.def.img==='skel'||m.def.death==='bones';
  const tx=Math.floor(m.x/T),ty=Math.floor(m.y/T),A=curArea(),wet=!!(A&&A.slow&&A.slow[ty*A.w+tx]);burst(m.x,m.y-4,skel?'#cfc6ae':wet?'#9fd8c0':'#6e6458',12,true);floatText(m.x,m.y-20,'rises','#9fd8c0');
  log(skel?'The bones rattle and fly together: '+m.def.name+' pulls itself back up!':(wet?'The water churns, and '+m.def.name+' claws its way up out of it!':m.def.name.replace(/^a /,'A ')+(graveAt(m)?' climbs out of the open grave!':' claws its way up out of the floor!')),'#9fd8c0')}
// A seal that opens when a named dies (v0.66, Dungeon 1: the Drowned Prior's death drains the flood and uncovers the stairs down).
// v0.79: the Bellringer holds the way on from his foundry the same way (an iron gate over the passage north).
function namedSeal(m){const A=curArea();if(!A)return;A.seals.forEach(sl=>{if(sl.open||!sl.named||sl.named.sp!==m.sp)return;
  sl.open=true;sl.openT=time;for(let y=sl.y0;y<=sl.y1;y++)for(let x=sl.x0;x<=sl.x1;x++)A.map[y][x]=0;pathReset();
  const drained=m.def.grasp?drainFlood(A):false,cx=(sl.x0+sl.x1+1)*T/2,cy=sl.y0*T+12;burst(cx,cy,drained?'#9fd8c0':'#8a8690',18,true);floatText(cx,cy-16,'The way on','#f0c890',true);
  if(drained){log('The water starts to drain, swirling down into the middle of the floor. At the north wall, steps rise out of the silt.','#f0c890');banner('The flood drains','Steps lead down at the north wall','#9fd8c0')}
  else{log('With a groan of iron, the gate at the north end of the foundry swings open.','#f0c890');banner('The gate opens','The way north is clear','#f0c890')}})}
// The flood goes: the old pool becomes wet stone (tile Z), the rest its own floor again, nothing wades any more, and the floor is painted again.
// v0.198 (owner, Nov 28: "make sure the water doesn't just disappear, it flows down in the middle"): it drains over
// DRAIN.dur seconds toward a whirlpool in the middle of the room: the edges dry first and the dry stone closes in on the
// middle pool, which goes last with a gurgle (repainted in steps, like the water rising). You wade until your tile dries.
const DRAIN={dur:4,step:0.25};
function drainFlood(A){if(!A.slow||A.slow.indexOf(1)<0)return false;
  const L=(A.locks||[]).find(l=>l.room),list=[];let cx=0,cy=0,n=0;
  // PRIOR4 (owner: "having the whole room turn to mossy grime after a 2-minute fight doesn't make sense"): only the old pool is
  // left grimy (Z); everywhere the water only rose for the fight goes back to its own floor (q.c; guests: js/net.js does the same).
  for(let y=0;y<A.h;y++)for(let x=0;x<A.w;x++)if(A.slow[y*A.w+x]){const c0=A.rows0[y][x];list.push({x:x,y:y,c:c0==='z'?'Z':c0});cx+=x;cy+=y;n++}
  if(L){cx=(L.room.x0+L.room.x1+1)/2;cy=(L.room.y0+L.room.y1+1)/2}else{cx=cx/n+0.5;cy=cy/n+0.5} // the drain: the room's middle (its pool)
  list.forEach(q=>q.d=Math.hypot(q.x+0.5-cx,q.y+0.5-cy));const dmax=Math.max(0.01,...list.map(q=>q.d));
  list.forEach(q=>q.at=DRAIN.dur*(1-q.d/dmax)*0.9);list.sort((a,b)=>a.at-b.at); // farthest first; the last tenth is the pool going down
  floodFreeze(A);const D=A.drain={list:list,t:0,painted:0,x:cx*T,y:cy*T,n:list.length};D.fx=floodFx(A,list,q=>q.c||'Z','drain',()=>D.t);return true}
function drainTick(A,dt){const D=A.drain;D.t+=dt;floodTick(A);if(D.t-D.painted<DRAIN.step&&D.list.length)return;D.painted=D.t;let k=0;
  while(D.list.length&&D.list[0].at<=D.t){const q=D.list.shift(),i=q.y*A.w+q.x;A.slow[i]=0;A.rows[q.y]=A.rows[q.y].slice(0,q.x)+(q.c||'Z')+A.rows[q.y].slice(q.x+1);k++} // q.c: the floor it rose over (the finale's flood)
  if(k&&curArea()===A)slowArea=A.slow.indexOf(1)>=0?A:null; // wading stops tile by tile, on the same steps as before (render.js draws the floor drying in between)
  if(!D.list.length&&D.t>=DRAIN.dur){A.drain=null;if(D.fx)floodSwap(A,D.fx);if(!D.fin)A.drained=true;if(slowArea===A&&A.slow.indexOf(1)<0)slowArea=null;
    log(D.fin?'The black water swirls away into the middle of the sanctum and is gone.':'The last of the water swirls down through the cracks in the middle of the floor with a long gurgle.','#9fd8c0')}}
// Locked rooms (v0.71, owner Nov 21: "the door closes behind you, then water fills the whole room, so they have to walk slow
// no matter what"). Step into the Drowned Prior's chamber while he's up: a portcullis slams down over the door behind you,
// then the flood spreads out from the middle pool over every dry floor tile in about 3 s. No dry ground left, so the whole
// fight is slow wading (him and his dead too), and his Grasp ripples still ask you to step off them. His death drains it all
// and lifts the portcullis. If you die in there, the water sinks back and the door opens, so the next try starts the same.
const RISE={dur:3,step:0.4}; // seconds for the water to reach the walls; how often the floor gets repainted while it rises
const inRoom=(r,x,y)=>x>=r.x0&&x<=r.x1&&y>=r.y0&&y<=r.y1;
function repaintArea(A){A.flx=[];A.trees=[];A.world=paintArea(A);if(curArea()===A){world=A.world;slowArea=A.slow.indexOf(1)>=0?A:null}}
// Smooth water (owner's card "Smooth rising water", Nov 21): repainting the whole floor every 0.4 s made the water jump in
// steps, with a hitch on each (a full paint is ~57 ms on a laptop, much more on a phone). Now, as soon as water starts to
// rise or drain, the floor as it will look at the end is painted once in the background, a few ms a tick (floodFx), and
// render.js fades it in over the old floor a few pixels at a time as the water reaches each spot, with a foam line on the
// edge (floodDraw). When the water stops, that picture simply becomes the floor (floodSwap): no repaint at all.
// Only the picture changed: each tile still turns to wading water (A.slow) on exactly the same step as before.
const FLOODFX={slice:4}; // ms of background painting per tick (like BUILD_SLICE)
// tiles: [{x,y,at}] (at: seconds on clock()); ch(q): the tile's letter once the water's done; kind: 'rise' or 'drain'.
function floodFx(A,tiles,ch,kind,clock){const rows=A.rows.map(r=>r.split(''));tiles.forEach(q=>{rows[q.y][q.x]=ch(q)});
  const B=Object.create(A);B.rows=rows.map(r=>r.join(''));B.trees=[]; // a stand-in for the area with the end state's floor: the paint reads (and writes trees, wetV) on it, A stays as it is
  const fx={kind:kind,tiles:tiles.slice(),clock:clock,B:B,gen:paintAreaGen(B),F:null,wet0:kind==='rise'?A.slow.slice():null};
  (A.flx=A.flx||[]).push(fx);return fx}
function floodPaint(fx,all){if(fx.F)return fx.F;const end=performance.now()+FLOODFX.slice;let r;
  do{r=fx.gen.next()}while(!r.done&&(all||performance.now()<end));
  if(r.done){fx.F=r.value;fx.readyT=fx.clock()}return fx.F}
function floodTick(A){const fx=(A.flx||[]).find(o=>!o.F);if(fx)floodPaint(fx)} // one picture at a time, a slice per tick
// Water still rising when the drain starts (he died fast): what has risen stays drawn, nothing more comes in.
function floodFreeze(A){(A.flx||[]).forEach(o=>{if(o.kind==='rise')o.frozen=true})}
// The water's done: its end picture becomes the floor (finished at once if it isn't yet), and the overlays go.
function floodSwap(A,fx){A.world=floodPaint(fx,true);A.trees=fx.B.trees;A.wetV=fx.B.wetV;if(fx.B.lap3)A.lap3=fx.B.lap3;if(curArea()===A)world=A.world;
  A.flx=(A.flx||[]).filter(o=>o!==fx&&!o.frozen)}
function setDoor(A,L,v){for(let y=L.y0;y<=L.y1;y++)for(let x=L.x0;x<=L.x1;x++)A.map[y][x]=v;pathReset()} // 5 = shut, 0 = open
function checkLocks(A){if(!A.locks)return;A.locks.forEach(L=>{if(L.done)return;
  if(L.named&&L.named.sp.gone){if(L.shut)setDoor(A,L,0);L.shut=false;L.rise=null;L.done=true;L.openT=time; // he's dead: the drain already ran (namedSeal)
    log('With a rattle of chains, the portcullis behind you rises.','#f0c890');return}
  if(L.shut){if(L.rise)riseStep(A,L);return}
  // When it slams (owner, Nov 28): once the whole group on this floor is a couple of steps in (so nobody gets shut out by
  // accident and the slam lands behind them, not on them), or as soon as he's pulled while anyone is inside: start the
  // fight before everyone's in and the ones outside are locked out (that's on the puller). Solo: you're the whole group.
  const inside=p=>{const tx=Math.floor(p.x/T),ty=Math.floor(p.y/T);return inRoom(L.room,tx,ty)&&!(Math.abs(ty-L.y0)<2&&Math.abs(tx-(L.x0+L.x1)/2)<2.5)};
  const group=(player.dead?[]:[player]).concat(peersHere()),boss=L.named&&L.named.sp&&L.named.sp.mob;
  const who=group.find(inside);if(!who)return;
  if(!group.every(inside)&&!(boss&&!boss.dead&&boss.state==='chase'))return;
  L.shut=true;L.closeT=time;setDoor(A,L,5);
  // Every dry, open floor tile in the room floods, nearest the middle first (the pool spreads to the walls). Tiles under
  // things that stand on the floor (braziers) stay dry: their stone footings stick up out of the water.
  const r=L.room,cx=(r.x0+r.x1)/2,cy=(r.y0+r.y1)/2,list=[];
  for(let y=r.y0;y<=r.y1;y++)for(let x=r.x0;x<=r.x1;x++)if(A.map[y][x]===0&&!A.slow[y*A.w+x]&&AREA_TILES[A.rows[y][x]].walk)list.push({x:x,y:y,d:Math.hypot((x-cx)/(r.x1-r.x0+1),(y-cy)/(r.y1-r.y0+1))});
  const dmax=Math.max(0.01,...list.map(q=>q.d));list.forEach(q=>{q.at=RISE.dur*q.d/dmax});list.sort((a,b)=>a.at-b.at);
  L.rise=list;L.risen=[];L.t0=time;L.painted=time;L.fx=floodFx(A,list,()=>'z','rise',()=>time-L.t0);
  // A pet left in the doorway or the hall comes in with you rather than ending up shut out.
  [pet,pet2].forEach(p=>{if(p&&!inRoom(r,Math.floor(p.x/T),Math.floor(p.y/T))&&inRoom(r,Math.floor(player.x/T),Math.floor(player.y/T))){p.x=player.x+(p===pet?-10:10);p.y=player.y+4;p.target=null}});
  const dx=(L.x0+L.x1+1)*T/2,dy=L.y0*T+8;burst(dx,dy,'#8a8690',14,true);floatText(dx,dy-14,'SLAM','#f0c890',true);
  log('A portcullis slams down behind you! Water wells up through the cracks in the floor.','#9fd8c0');banner('The door slams shut','The water is rising','#9fd8c0')})}
function riseStep(A,L){const t=time-L.t0;floodTick(A);if(time-L.painted<RISE.step&&L.rise.length&&L.rise[L.rise.length-1].at>t)return;
  let n=0;while(L.rise.length&&L.rise[0].at<=t){const q=L.rise.shift();q.c=A.rows[q.y][q.x];A.rows[q.y]=A.rows[q.y].slice(0,q.x)+'z'+A.rows[q.y].slice(q.x+1);A.slow[q.y*A.w+q.x]=1;q.wet=1;L.risen.push(q);n++}
  L.painted=time;if(n&&curArea()===A)slowArea=A; // wading starts on the same steps as before; render.js draws the water coming in between
  if(!L.rise.length){L.rise=null;if(L.fx){floodSwap(A,L.fx);L.fx=null}log(L.doneMsg||'The water stops rising: knee-deep from wall to wall.','#9fd8c0')}}
// You died in a locked room: the water sinks back to the middle pool and the portcullis lifts, ready for the next try.
function resetLocks(){const A=curArea();if(!A||!A.locks)return;A.locks.forEach(L=>{if(!L.shut||L.done)return;
  if(peersHere().some(p=>inRoom(L.room,Math.floor(p.x/T),Math.floor(p.y/T))))return; // multiplayer: someone's still fighting in there
  L.shut=false;L.rise=null;L.fx=null;setDoor(A,L,0);(L.risen||[]).forEach(q=>{A.rows[q.y]=A.rows[q.y].slice(0,q.x)+q.c+A.rows[q.y].slice(q.x+1);A.slow[q.y*A.w+q.x]=0});L.risen=[];repaintArea(A)})}
// The great ash wisp: every so often it flares and a ring of fire spreads round where it hangs; 1.6 s to get out of it
// (or drag the fight away from it). Uses the same ground hazards as Ember Brand.
const GBURN={first:4,every:8,dur:1.6,r:34,x:1.1};
function burnThink(m,dt){if(m.casting)return;m.burnCd=(m.burnCd===undefined?GBURN.first:m.burnCd)-dt;if(m.burnCd>0||dist(m,player)>GBURN.r+30)return;m.burnCd=GBURN.every;
  {const h={x:m.x,y:m.y,r:GBURN.r,t:0,dur:GBURN.dur,m:m,mult:GBURN.x,label:'Fire Ring'};hazards.push(h);if(net.state==='on')netHazard(h)}castPlay(m,'flare');floatText(m.x,m.y-28,'flares!','#ff8a3c');burst(m.x,m.y-10,'#ffd27a',10);
  log(cap(m.def.name)+' flares up! Get out of the ring of fire.','#ff8a3c')}
// Toll: he heaves the bell's clapper up for 1.5 s (a bar over his head), then slams it down. Counter: step back to mid range
// (slowed, not stunned), or stun him first. In the finale the ring also knocks Grasp's hands back down.
function tollThink(m,dt){
  if(m.casting&&m.casting.toll){m.casting.t+=dt;if(m.casting.t<m.casting.dur)return true;m.casting=null;m.tollCd=TOLL.every;castPlay(m,'toll');if(m.finale)finaleNext('toll');
    tollRing(m);if(net.state==='on')netZone({t:'tl',i:m.nid});return false} // multiplayer: the toll rings out on every phone in the room
  if(m.casting)return false;
  if(m.finale){if(!finaleTurn('toll')||foeDist(m)>TOLL.slowR)return false}
  else{m.tollCd=(m.tollCd===undefined?TOLL.first:m.tollCd)-dt;if(m.tollCd>0||foeDist(m)>=TOLL.slowR*0.8)return false}
  m.casting={name:'Toll',t:0,dur:TOLL.dur,toll:1,boss:1};
  log(cap(m.def.name)+' heaves the clapper overhead! Get back!','#ffd27a');return true}
function tollRing(m){
  rings.push({x:m.x,y:m.y,t:0,life:TOLL.slowR/TOLL.spd+0.25,toll:m,hit:false}); // the one shockwave (tollWave checks it each tick)
  shake(3,0.45);burst(m.x,m.y-10,'#ffd27a',14,true);
  for(let k=0;k<26;k++)parts.push({x:player.x+rr(-110,110),y:player.y+rr(-130,30),vx:rr(-3,3),vy:rr(30,60),t:0,life:rr(0.7,1.3),col:k%3?'#6e6a72':'#8a8690'}); // dust off the ceiling
  // The bell's ring knocks the hands back down (finale: the safe spot is mid range, slowed but not stunned).
  for(let i=hands.length-1;i>=0;i--)hands.splice(i,1);player.mireT=0}
// Each tick: has the ring's line reached you yet? Each phone checks its own player (multiplayer), once per wave.
// Cover (owner, Dec 18: the hop is gone; "give the place some cover"; 19:48: "the cover breaks the visual ... it goes
// through a person, but not a wall"): something heavy between the bell and you takes the toll: a stone pillar or wall, the
// fallen bell, the bell mould. People don't. tollShade works out once per ring, for TOLL_RAYS directions round the bell,
// how far the floor line runs before something heavy stops it (r.cut); the ring is drawn only inside that (a gap opens
// behind a pillar) and you're safe where your feet are past it. r.hits: where it smashes into cover, for the dust.
const TOLL_COVER={fallen_bell:'fallen bell',bell_mold:'bell mould'},TOLL_RAYS=256;
function tollShade(r){if(r.cut)return r;const A=typeof curArea==='function'?curArea():null,cut=new Float32Array(TOLL_RAYS).fill(1e9),what=new Array(TOLL_RAYS).fill('');r.cut=cut;r.what=what;r.hits=[];if(!A)return r;
  const box=A.objs.filter(o=>TOLL_COVER[o.kind]).map(o=>{const X=o.x*T+(o.ox||0),Y=o.y*T;return[X+3,Y+4,X+o.w*T-3,Y+o.h*T,TOLL_COVER[o.kind]]}),grp={};
  for(let a=0;a<TOLL_RAYS;a++){const an=a/TOLL_RAYS*6.283,c=Math.cos(an),sn=Math.sin(an)*0.6;
    for(let R=14;R<=TOLL.slowR+6;R+=2){const x=r.x+c*R,y=r.y+sn*R,tx=Math.floor(x/T),ty=Math.floor(y/T);let w='',key='';
      if(tx<0||ty<0||tx>=A.w||ty>=A.h)break;const t=AREA_TILES[A.rows[ty][tx]];
      if(t&&t.tags.indexOf('wall')>=0){w=t.name==='pillar'?'pillar':'wall';key=w==='pillar'?tx+','+ty:''}
      else for(const b of box)if(x>=b[0]&&x<b[2]&&y>=b[1]&&y<b[3]){w=b[4];key=b[0]+','+b[1];break}
      if(w){cut[a]=R;what[a]=w;if(key){const g=grp[key]||(grp[key]={n:0,x:0,y:0,R:1e9});g.n++;g.x+=x;g.y+=y;g.R=Math.min(g.R,R)}break}}}
  for(const k in grp){const g=grp[k];r.hits.push({x:g.x/g.n,y:g.y/g.n,R:g.R})}
  return r}
const tollRay=(r,p)=>((Math.round(Math.atan2((p.y-r.y)/0.6,p.x-r.x)/6.283*TOLL_RAYS)%TOLL_RAYS)+TOLL_RAYS)%TOLL_RAYS;
function tollCover(r,p){tollShade(r);const a=tollRay(r,p),d=floorDist(r,p);return d>r.cut[a]?r.what[a]:''}
// The smash (looks only, Math.random so the sim's rolls don't move): stone dust and chips thrown back off the face it hit.
function tollSmash(r,rad){tollShade(r);r.hits.forEach(h=>{if(h.done||rad<h.R)return;h.done=1;const ux=(h.x-r.x),uy=(h.y-r.y),L=Math.hypot(ux,uy)||1;
  for(let i=0;i<30;i++){const sp=20+Math.random()*45;parts.push({x:h.x+(Math.random()-0.5)*10,y:h.y-1-Math.random()*6,vx:-ux/L*sp*0.5+(Math.random()-0.5)*40,vy:-uy/L*sp*0.4-10-Math.random()*20,t:0,life:0.35+Math.random()*0.5,col:i%3?'#b8ad98':'#fff2cc'})}})}
function tollWave(r){if(!r.rung&&r.t>=0){r.rung=1;sfxToll(r)}
  if(r.t>=0)tollSmash(r,Math.min(TOLL.slowR,r.t*TOLL.spd)); // sound: the bell, as the clapper hits (his last toll too, on every phone)
  const m=r.toll;if(!m||r.hit||player.dead)return;const d=floorDist(r,player),rad=Math.min(TOLL.slowR,r.t*TOLL.spd),was=r.rad||0;r.rad=rad;
  if(d<was-3){r.hit=true;log('You slip past the toll\'s shockwave.','#9fb8e0');return} // you got inside the ring without it crossing you (a blink, a hop)
  if(rad<d&&rad<TOLL.slowR)return;r.hit=true;
  const cov=d<=TOLL.slowR&&tollCover(r,player);if(cov){log('You duck behind the '+cov+' and the toll breaks on it.','#7dffa6','main');return} // Dec 18: cover, not a hop
  if(d>TOLL.slowR){log('The toll rolls past. You were far enough away.','#9fb8e0');return}
  const base=(m.def.dmg+m.def.dmgl*m.lv)*TOLL.x*finX(m);
  if(d<=TOLL.stunR&&!r.last){const s=(TOLL.stunMax-(TOLL.stunMax-TOLL.stunMin)*(d/TOLL.stunR))*((wornTrick('stun')||{}).stun||1); /* Bellringer's Band */player.stunT=s;player.cast=null;
    floatText(player.x,player.y-28,'STUNNED','#ffd27a',true);log('The toll rings through your skull! You are stunned ('+s.toFixed(1)+' s).','#ffd27a');mobSpellHit(m,base,'Toll','#ffd27a');return}
  const f=Math.min(1,1-(d-TOLL.stunR)/(TOLL.slowR-TOLL.stunR));player.tollX=1-TOLL.slowMax*f;player.tollT=TOLL.slow;
  floatText(player.x,player.y-28,'SLOWED','#e8dcc0',true);log('The toll\'s shockwave rolls over you and your legs go heavy.','#e8dcc0');
  mobSpellHit(m,base*(TOLL.minX+(1-TOLL.minX)*f),'Toll','#e8dcc0')}
// Candle Wake (Brother Malrec): each time he loses a sixth of his health, a candle in the room flares and a candle wisp drifts
// slowly toward him; one that reaches him heals him. Kill, snare or root the wisps (they never fight back).
// v0.194 (owner OK'd the draft): he lifts his caged flame and it turns gold (the call), gold motes cross to the candle, its
// flame stretches and flares, and WAKE.form seconds later the wisp tears free of it. That candle stays dark (a thread of
// smoke) until its wisp is killed or reaches him, so you can count the wisps still out by the dark candles (owner).
const WAKE={heal:0.08,reach:12,form:0.94}; // form 0.94 (v0.303): the wisp tears free as his new 0.94 s Candle Wake pose ends (was 0.5)
function candleWake(m,dt){m.wakes=m.wakes||0;
  while(m.wakes<2&&m.hp<=m.maxhp*(1-(m.wakes+1)/6)){m.wakes++;
    const A=curArea(),cs=A?A.objs.filter(o=>(o.kind==='candlestand'||o.kind==='candle')&&Math.hypot(o.x*T+8-m.hx,o.y*T+8-m.hy)<10*T):[];
    const lit=cs.filter(o=>!o.wisp||o.wisp.dead),pool=lit.length?lit:cs; // a dark candle already has its wisp out
    const c=pool.length?pool[(m.wakes*3)%pool.length]:null,an=rng()*6.283,x=c?c.x*T+8:m.x+Math.cos(an)*70,y=c?c.y*T+12:m.y+Math.sin(an)*50;
    (m.wakeQ=m.wakeQ||[]).push({c:c,x:x,y:y,t:WAKE.form});castPlay(m,'wake');wakeFx(m,x,y);
    log('Brother Iris lifts his empty sleeves, and a candle flares! A wisp of flame drifts toward him. Stop it before it reaches him.','#ffd27a')}
  if(m.wakeQ&&m.wakeQ.length)for(let i=m.wakeQ.length-1;i>=0;i--){const q=m.wakeQ[i];q.t-=dt;if(q.t>0)continue;m.wakeQ.splice(i,1);
    const sp={type:'cwisp',x:q.x,y:q.y,timer:0,mob:null,group:null,lv:[m.lv,m.lv],noRespawn:true},w=spawn(sp);w.lord=m;w.state='drift';
    if(q.c){q.c.wisp=w;const A=curArea();if(A)A.flames.forEach(f=>{if(f.cand===q.c||Math.abs(f.x-(q.c.x*T+8))<7&&Math.abs(f.y-(q.c.y*T+10))<6)f.out=w})}}}
// A candle wisp drifts to its master and melts into him, healing him.
function wispDrift(m,dt,spd){const L=m.lord;if(!L||L.dead){killQuiet(m);return}
  if(spd>0)pathTo(m,L.x,L.y-4,spd,dt);
  if(dist(m,L)<WAKE.reach){const n=Math.round(L.maxhp*WAKE.heal);L.hp=Math.min(L.maxhp,L.hp+n);floatText(L.x,L.y-30,'+'+n,'#ffd27a');castPlay(L,'wakeheal');wispSink(m,L); // sinks into his chest, his gold trim burns
    log('A candle wisp melts into '+L.def.name+', and he heals for '+n+'.','#ffd27a');killQuiet(m)}}
// Gone without a kill (no XP, no loot, no log line).
function killQuiet(m){m.dead=true;m.hp=0;m.sp.timer=Infinity;m.sp.mob=null;if(player.target===m)player.target=null}
/* ---------- Dungeon 1 boss pass (v0.79, owner Nov 24): wail and vanish, then the finale ---------- */
// The Drowned Prior and the Bellringer can't be skipped (each holds the way on), and neither dies in his own room: at a
// quarter of his health (v0.194; was half) he wails and vanishes (the Prior sinks into his water, the Bellringer into the dark; a proper animation comes
// later). That ends his fight: XP, his drop, the lock and seal open, his chest is free. When Brother Malrec dies, both come
// back to avenge him, toned down (FINALE.hp of their solo health, FINALE.dmg of the damage), and they take turns on one
// clock (Toll, a gap, Grasp, a gap...), never both winding up at once. The flood rises in from the doorway, and a ring of
// dry stone round the middle of the sanctum shrinks over FINALE.rise seconds, then holds (v0.311: ring=0 on the map, so it
// fills wall to wall). Water drags you toward the Prior
// and slows everyone wading it to WADE speed (fx.js). Won: the water stays for good (v0.310).
// Malrec's chest and the way out come after the finale. Die in it: the water sinks back, the two go, and walking back
// into the sanctum starts it again.
// v0.194 (owner, Nov 28): at a quarter of his health, not half, so it feels close to a kill; a chest pops up where he
// vanished (his room's guarded chest moves there, or a new one), and the Bellringer's last toll is a real one: the
// shockwave rolls out and hurts (and slows) like his Toll, just no stun. The animations (BOSS_FX) play where he stood.
const VANISH={at:0.25,chest:1.5,toll:0.42}; // chest: seconds until it drops in (after the animation); toll: the slam in his animation
// The Prior's and the Bellringer's wail and vanish (PB8) run longer: the kill (his water draining, the doors, the chest) waits until he's gone.
function vanishT(m){const D=typeof BOSS8!=='undefined'&&BOSS8[m.def.img]?MOB_DEATH_IMG[m.def.img+'_vanish']:null;return D?Math.max(VANISH.chest,D.t.reduce((a,b)=>a+b,0)-0.3):VANISH.chest}
const FINALE={hp:0.75,dmg:0.75,gap:4,first:2.5,pass:3,rise:3,ring:3,drag:10,wade:0.5}; // wade: speed in the finale water (owner, Nov 30: a 50% slow; the Prior's own room keeps WADE) // rise 60 -> 3 s (owner, Nov 30: the water pours in and fills the whole room from the start)
const finale={on:false,done:false,armed:false,turn:'toll',cd:0,mobs:[],L:null,at:null,A:null}; // A = the floor it's on
function finaleReset(){finFxClear();finale.body=null;finale.pay=null;finale.on=false;finale.done=false;finale.armed=false;finale.mobs=[];finale.L=null;finale.at=null;finale.A=null}
function vanishMob(m){const prior=!!m.def.grasp;m.casting=null;m.vanished=1;
  animBoss(m,prior?'prior_vanish':'bellringer_vanish');sfxVanish(m);shake(2,0.3); // a boss leaving is story: a little shake
  if(!prior)rings.push({x:m.x,y:m.y,t:-VANISH.toll,life:TOLL.slowR/TOLL.spd+0.25,toll:m,hit:false,last:1}); // his last toll, when the clapper hits the floor
  vanishChest(m);
  log(prior?cap(m.def.name)+' lets out a drowned wail and sinks into the black water. He is not gone.':cap(m.def.name)+' howls, swings the clapper wide, and melts into the dark. You haven\'t seen the last of him.','#d8e0ff');
  // v0.194: he's out of the fight at once, but the kill itself (XP, his drop, the flood draining, the doors) lands with the
  // chest once his animation has played, so the water is still there to sink into and nothing spoils the chest. The sim
  // (logMute) takes it at once. Multiplayer: the host tells the guests now, so their animation starts with his.
  if(net.role==='host')netKill(m,'vanish');m.vanSent=1;
  if(logMute)killMob(m,'vanish');else soon.push({t:vanishT(m),f:()=>killMob(m,'vanish')});
  const i=mobs.indexOf(m);if(i>=0)mobs.splice(i,1);if(player.target===m)player.target=null}
// Things that happen a moment later (rules, not looks), counted down in game time (update.js soonTick).
const soon=[];
function soonTick(dt){for(let i=soon.length-1;i>=0;i--){const q=soon[i];q.t-=dt;if(q.t<=0){soon.splice(i,1);q.f()}}}
// The chest that pops up where he vanished, so it feels like a kill: his room's guarded chest if it has one (moved, so
// there's still only one), otherwise a new one for this run. It drops in once his animation has played (VANISH.chest).
function vanishChest(m){const A=curArea();if(!A||!A.instance)return;let x=m.x,y=m.y+8;if(blocked(x,y)){x=m.x;y=m.y}if(blocked(x,y)){x=m.hx;y=m.hy}
  let ch=A.chests.find(c=>!c.open&&Math.hypot(m.hx-c.x,m.hy-c.y)<6*T);
  if(!ch){ch={open:false,at:0};A.chests.push(ch)}
  ch.x=x;ch.y=y;ch.tx=Math.floor(x/T);ch.ty=Math.floor(y/T);ch.popAt=time+vanishT(m);ch.landed=0;ch.near=false}
// One clock for the finale's two casts: true when it's this kind's turn (or the other one is down) and the gap is over.
function finaleTurn(kind){if(finale.cd>0)return false;const other=finale.mobs.find(o=>o.def[kind==='toll'?'grasp':'toll']);
  return finale.turn===kind||!other||other.dead}
function finaleNext(kind){finale.turn=kind==='toll'?'grasp':'toll';finale.cd=FINALE.gap}
function startFinale(x,y,lv){const A=curArea();finale.A=A;finale.on=true;finale.armed=false;finale.at={x:x,y:y,lv:lv};finale.turn='toll';finale.cd=FINALE.first;finale.mobs=[];
  // v0.303 (Art 2, owner Nov 30): two demon souls leave Malrec's robes (where he fell; a retry: the same robes) and wrap into the two (js/malrec_finale.js).
  const mb=mobs.find(o=>o.def.end&&o.dead);if(mb)finale.body={x:mb.x,y:mb.y};const body=finale.body||{x:x,y:y};
  ['bellringer','prior'].forEach((t,i)=>{let bx=x+(i?44:-44),by=y+14;if(blocked(bx,by)){bx=x;by=y+14}
    const b=spawn({type:t,x:bx,y:by,timer:0,mob:null,group:'finale',lv:[lv,lv],noRespawn:true});
    b.finale=1;b.noLoot=1;b.maxhp=Math.round(b.maxhp*FINALE.hp);b.hp=b.maxhp;b.state='chase';b.threat.p=1;addAggro(b,null);b.graspCd=99;b.tollCd=99;finale.mobs.push(b);
    b.rising=finSoul(b,i?'prior':'bell',body.x,body.y)}); // v0.303: each one's soul flies to him and wraps into him (was BOSS_FX prior_return / bellringer_return, v0.194)
  finEyeStart(body.x,body.y); // the watching eye rises from the robes (js/malrec_finale.js)
  shake(3,0.5);log('Brother Iris falls, and the bell tolls by itself. Out of the dark and the water they come back for him: the Bellringer and the Drowned Prior!','#d8e0ff');
  banner('They return','The Bellringer and the Drowned Prior','#9fd8c0');
  // The flood (an instance only): every open floor tile in the sanctum floods except a ring round the middle. Farthest
  // from the middle first, the doorway sooner, so water pours in at the door and the dry ground closes in, then holds.
  const R=A&&A.finale;if(!R)return;const cx=(R.x0+R.x1+1)/2,cy=(R.y0+R.y1+1)/2,dx=(R.x0+R.x1+1)/2,dy=R.y1+1,list=[];
  for(let ty=R.y0;ty<=R.y1;ty++)for(let tx=R.x0;tx<=R.x1;tx++){const d=Math.hypot(tx+0.5-cx,ty+0.5-cy);
    if(d<=R.ring||A.map[ty][tx]!==0||A.slow[ty*A.w+tx]||!AREA_TILES[A.rows[ty][tx]].walk)continue;list.push({x:tx,y:ty,d:d,dd:Math.hypot(tx+0.5-dx,ty+0.5-dy)})}
  const dmax=Math.max(R.ring+0.01,...list.map(q=>q.d)),ddmax=Math.max(0.01,...list.map(q=>q.dd));
  list.forEach(q=>{q.at=Math.max(0,FINALE.rise*(1-(q.d-R.ring)/(dmax-R.ring))-FINALE.rise*0.3*(1-q.dd/ddmax))});list.sort((a,b)=>a.at-b.at);
  const FL=finale.L={rise:list,risen:[],t0:time,painted:time,doneMsg:R.ring>0?'The water stops rising. Only the ring of stone round the middle is still dry.':'The water stops rising: knee-deep from wall to wall.'};
  FL.fx=floodFx(A,list,()=>'z','rise',()=>time-FL.t0);
  log('Black water pours in under the door!','#9fd8c0')}
function finaleTick(dt){const A=curArea();if(finale.done&&finale.L&&finale.L.rise&&A===finale.A){riseStep(A,finale.L);return} // won mid-rise: the last of it still comes in
  if(!finale.on&&!finale.armed)return;
  // Died in it: walking back into the sanctum starts it again.
  if(finale.armed){const R=A&&A.finale;if(!R)return; // anyone in the group walking back into the sanctum starts it again (multiplayer)
    if([player].concat(peersHere()).some(p=>{if(p===player&&player.dead)return false;const tx=Math.floor(p.x/T),ty=Math.floor(p.y/T);return tx>=R.x0&&tx<=R.x1&&ty>=R.y0&&ty<=R.y1-2}))startFinale(finale.at.x,finale.at.y,finale.at.lv);return}
  if(finale.L&&finale.L.rise&&A)riseStep(A,finale.L);
  finale.cd-=dt;if(finale.cd<-FINALE.pass){finale.turn=finale.turn==='toll'?'grasp':'toll';finale.cd=0} // the one whose turn it is can't reach you: pass
  const pr=finale.mobs.find(o=>o.def.grasp&&!o.dead);
  if(pr&&!player.dead&&!(player.stunT>0)&&inWater(player)&&dist(pr,player)>20)moveToward(player,pr.x,pr.y,FINALE.drag,dt); // the water drags you toward him
  // v0.317 (owner, Nov 30: kill order matters): the Prior brought the water, so killing him while the Bellringer still
  // stands drains it away (the old win drain, finaleDrainSlow). Kill the Bellringer first and you wade to the end.
  if(!pr&&finale.L&&finale.mobs.some(o=>o.def.toll&&!o.dead)&&A===finale.A){finaleDrainSlow(A);log('With the Prior gone, the black water swirls away down the drains.','#9fd8c0')}
  if(finale.mobs.length&&finale.mobs.every(o=>o.dead))finishFinale()}
// v0.310 (owner, Nov 30): won, the water STAYS (the Prior brought it, and the stairs out climb above it). If it was still
// rising, the rest comes in over the next few seconds. Dying in it still sinks it back (finaleAbort), so a retry starts dry.
function finishFinale(){finale.on=false;finale.done=true;finEyeFlee();const A=curArea(),L=finale.L;
  if(L&&L.rise&&L.rise.length){const now=time-L.t0,n=L.rise.length;L.rise.forEach((q,i)=>{q.at=Math.min(q.at,now+RISE.dur*(i+1)/n)})}
  log('The two of them break apart into water and ash, and the monastery falls quiet at last.'+(L?' The black water stays.':''),'#ffd27a');
  // His two items wait in the last chest (owner, Dec 25: "you should give him a chest"): it has to be there before he pays out.
  if(A&&A.instance&&finale.at)run.chest={x:finale.at.x,y:finale.at.y+14,open:false};
  if(finale.pay){const P=finale.pay;finale.pay=null;P.m.paidLater=1;mobPay(P.m,P.how)} // Malrec's death counts now (owner, Nov 30): XP, loot, quest
  if(A&&A.instance&&finale.at)dungeonCleared(finale.at.x,finale.at.y)}
// No longer used for a win (v0.310: the water stays); kept for reuse. The finale won (v0.198): its flood drained away toward the ring of stone in the middle like the Prior's room, back to the
// floor it rose over. (Dying in it still sinks it back at once, finaleDrain, so the next try starts clean.)
function finaleDrainSlow(A){const L=finale.L;if(!L||!A||!L.risen||!L.risen.length||!finale.at){finaleDrain(A);return}
  const cx=finale.at.x,cy=finale.at.y,list=L.risen.map(q=>({x:q.x,y:q.y,c:q.c,d:Math.hypot((q.x+0.5)*T-cx,(q.y+0.5)*T-cy)}));
  const dmax=Math.max(0.01,...list.map(q=>q.d));list.forEach(q=>q.at=DRAIN.dur*(1-q.d/dmax)*0.9);list.sort((a,b)=>a.at-b.at);
  L.rise=null;L.risen=[];finale.L=null;floodFreeze(A);const D=A.drain={list:list,t:0,painted:0,x:cx,y:cy,n:list.length,fin:1};D.fx=floodFx(A,list,q=>q.c,'drain',()=>D.t)}
// The flood sinks back (the finale won, or you died in it).
function finaleDrain(A){const L=finale.L;if(!L||!A)return;L.rise=null;(L.risen||[]).forEach(q=>{A.rows[q.y]=A.rows[q.y].slice(0,q.x)+q.c+A.rows[q.y].slice(q.x+1);A.slow[q.y*A.w+q.x]=0});L.risen=[];finale.L=null;repaintArea(A)}
// You died, or left the floor, mid-finale: the two go, the water goes, and it waits for you in the sanctum.
function finaleAbort(){if(!finale.on)return;finFxClear();finale.mobs.forEach(o=>{if(!o.dead)killQuiet(o);const i=mobs.indexOf(o);if(i>=0)mobs.splice(i,1)});
  finale.mobs=[];finaleDrain(finale.A);finale.on=false;finale.armed=true}
// The end of the dungeon: Malrec's chest where he fell and the way out behind it (moved here from killMob in v0.79).
function dungeonCleared(x,y){const A=curArea();if(net.role==='host'&&net.shared)netZone({t:'dc',x:Math.round(x),y:Math.round(y)}); // multiplayer: everyone gets their own chest and the stairs
  floatText(player.x,player.y-40,A.name+' cleared!','#ffd27a',true);log('A chest appears where Brother Iris fell.','#ffd27a');
  run.chest={x:x,y:y+14,open:false,items:run.chest&&!run.chest.open?run.chest.items:undefined};
  // v0.140 (owner, Nov 27): no more glowing ring. If the map marks a spot (outstairs), the floor there splits and a stair
  // climbs out of it up to the daylight, a few seconds of grinding stone; walk onto it to leave. Otherwise the old ring.
  const S=A.outStairs;if(S){run.portal=null;run.stairs={tx:S.tx,ty:S.ty,x:(S.tx+1)*T,y:(S.ty+1)*T,t0:time};shake(2,STAIRS.form*0.8);
    log('The floor behind the altar cracks and grinds apart. Stone steps climb up out of it toward daylight.','#ffd27a')}
  else run.portal={x:x,y:y-12};
  banner(A.name+' cleared','in '+Math.floor((time-run.t0)/60)+':'+String(Math.round(time-run.t0)%60).padStart(2,'0'))}
const hands=[],rings=[]; // Grasp of the Deep's hands and the Toll's ring of sound (drawn in render.js)

/* ---------- Named rares (v0.32) ---------- */
// About 1 in 100 spawns in an area brings out that area's rare, at its own spot off the main path (owner, Nov 17).
// Rolled when a mob respawns, not when you walk in, so leaving and coming back can't fish for it. Only one out at a time.
const RARE_CHANCE=0.01;
const RARE_TEXT={acolyte:'Candlelight flickers in the herb garden, and something small and burning laughs.',ironshell:'Something big and heavy shifts in the marsh reeds.',palerat:'A thin, high squeak echoes from somewhere off the warren.',bride:'A woman\'s sobbing drifts across the graves.',oldscar:'A low, ragged growl carries from the east, off the deer trail.'};
function rollRare(A){if(!A||!A.rare||A.rare.sp.up||rng()>=RARE_CHANCE)return;spawnRare(A)}
function spawnRare(A){const sp=A.rare.sp;if(sp.mob&&!sp.mob.dead)return sp.mob;sp.up=true;const m=spawn(sp);
  log(RARE_TEXT[sp.type]||'Something rare stirs nearby.',(AREA_TINT[A.tint]||{}).text||'#c8a0ff');return m}
// The Pale Rat: at low health it runs for the nearest mob that isn't fighting yet and brings it, and anything idle around it, back with it.
// Seen coming: it shouts and turns tail. A snare or root stops the run (it's fast, so slow it first). Returns true while running.
function rareCall(m,dt,spd){
  if(m.called||m.hp>m.maxhp*m.def.callAt)return false;
  if(!m.friend){m.friend=mobs.filter(o=>o!==m&&!o.dead&&o.state==='idle'&&Math.hypot(o.x-m.x,o.y-m.y)<220).sort((p,q)=>Math.hypot(p.x-m.x,p.y-m.y)-Math.hypot(q.x-m.x,q.y-m.y))[0]||null;
    if(!m.friend){m.called=true;return false}
    castPlay(m,'call'); // rears up and squeals before it runs (v0.211, looks only)
    floatText(m.x,m.y-20,'flees!','#ffb37a');log(cap(m.def.name)+' turns tail and runs, squeaking for help!','#ffb37a')}
  const f=m.friend;
  if(f.dead||f.state!=='idle'||Math.hypot(f.x-m.x,f.y-m.y)<20){m.called=true;
    mobs.filter(o=>o!==m&&!o.dead&&o.state==='idle'&&Math.hypot(o.x-m.x,o.y-m.y)<48).forEach(o=>{engage(o);addAggro(o,m);log(cap(o.def.name)+' answers the call!','#ffb37a')});
    return false}
  if(spd>0)pathTo(m,f.x,f.y,spd,dt);return true}

/* ---------- Hidden chests (v0.32) ---------- */
// Walk up to one to open it: some copper and one piece of gear your class can use (odds by area in CHEST_ODDS).
// It fills again after CHEST_REFILL seconds of play (kept for this session only; a reload fills every chest).
// In an instance (v0.63) a chest opens once per run, and one by a named won't open while that named still stands guard.
function checkChests(A){A.chests.forEach(ch=>{
  if(ch.open&&!A.instance&&time-ch.at>=CHEST_REFILL)ch.open=false;
  const near=Math.hypot(player.x-ch.x,player.y-ch.y)<14;
  const guard=near&&!ch.near&&!ch.open?A.named.map(n=>n.sp.mob).find(m=>m&&!m.dead&&Math.hypot(m.hx-ch.x,m.hy-ch.y)<6*T):null;
  if(guard){log('The chest won\'t open while '+guard.def.name+' stands guard over it.','#c8b89a');ch.near=near;return}
  // a lockbox is the reward for the dead lying round it (GD1): shut while any of them is still about, the hidden one too
  if(near&&!ch.near&&ch.small&&!ch.open&&mobs.some(m=>!m.dead&&m.def.undead&&!charmOf(m)&&Math.hypot(m.hx-ch.x,m.hy-ch.y)<8*T)){log('The lid won\'t budge. Something here isn\'t resting yet.','#c8b89a');ch.near=near;return}
  if(near&&!ch.near){if(ch.open&&A.instance)log('You already emptied this chest on this run.','#9aa');else if(ch.open){const mins=Math.max(1,Math.ceil((CHEST_REFILL-(time-ch.at))/60));log('The chest is empty. It looks like someone refills it now and then (about '+mins+' min).','#9aa')}else openChest(A,ch)}
  ch.near=near})}
function openChest(A,ch){
  if(ch.small){ch.open=true;ch.at=time;burst(ch.x,ch.y-4,'#ffd27a',10,true);const c=Math.floor(rr(CHEST_SMALL.cu,CHEST_SMALL.cu*2)),ids=[];inv.copper+=c;
    log('You pry open a buried lockbox: '+c+' copper.','#c9a227','loot');if(rng()<CHEST_SMALL.orb){ids.push('orb1');giveItem('orb1',1,0)}sfxLoot(ids);saveInv();return} // GD1
  const o=CHEST_ODDS[A.id]||CHEST_ODDS.crossroads,r=rng();
  let pool=r<o.rare?RARES:r<o.rare+o.unc?UNCOMMONS:COMMONS;if(!pool.length)pool=UNCOMMONS.length?UNCOMMONS:COMMONS;
  ch.open=true;ch.at=time;burst(ch.x,ch.y-4,'#ffd27a',16,true);
  const c=Math.floor(rr(o.cu,o.cu*2));inv.copper+=c;log('You open a hidden chest: '+c+' copper.','#c9a227','loot');
  const ids=[];if(pool.length){ids.push(pick(pool));giveItem(ids[0],1,0,o.lv)}if(rng()<LOOT.orbChest){ids.push('orb1');giveItem('orb1',1,1)}
  sfxLoot(ids);saveInv()} // sound: the best item's ping (js/audio.js)

/* ---------- Area critters (Heart pass, v0.49): the small living things a map file places ---------- */
// A map's things can hold "critter <kind> x y [n]" (tile units, decimals fine, docs/map-format.md):
// crow (perches, flies off the screen when you come close, flies back in later: js/crows.js), frog (sits by the water, plops in when you
// come close), moth (n of them circling a light), owl (sits on a branch, blinks, turns its head to watch you), bat
// (flutters round a belfry), firefly (drifts and blinks over a marsh, v0.59), rabbit and deer (graze, bolt into real
// cover when you come close, wander back out of it later: js/critters.js), dog (Town 1: lies by the forge, lifts its head and barks when you come close),
// fishjump (Dec 13: a fish leaps out of a pond now and then), bubbles (Dec 14: marsh gas rising and popping in a pond). Ripples on open water and smoke from a shack's chimney come with any area that has them.
// Looks only: these use Math.random, never rng(), so they can't shift any game roll or sim result.
const vr=(a,b)=>a+Math.random()*(b-a);
function areaCritters(A){
  if(A.crit)return A.crit;
  A.crit=[];A.rip=[];A.smoke=[];A.ripT=0;A.smokeT=0;A.dirt=[];A.dirtT=vr(3,8);A.sparks=[];
  (A.critDefs||[]).forEach(d=>{for(let i=0;i<d.n;i++){const c={kind:d.kind,tied:d.tied,rock:d.rock,hx:d.x,hy:d.y,x:d.x,y:d.y,ph:Math.random()*6.28,dir:Math.random()<0.5?1:-1,t:0,st:'sit',pk:vr(1,4),hop:vr(1,5),blink:vr(2,6),look:0};
    if(d.kind==='moth'){c.r=vr(5,9)+i*2;c.sp=vr(0.8,1.6)}if(d.kind==='bat'){c.r=vr(13,19)+i*4;c.sp=vr(0.9,1.4)}if(d.kind==='firefly'){c.r=vr(10,26);c.sp=vr(0.15,0.35);c.hx+=vr(-12,12);c.hy+=vr(-8,8)} // bats swing out past the tower's sides so they show against the sky and walls
    // a crow standing where you could walk is on the ground; anywhere else it's perched up on something
    if(d.kind==='crow'){c.ground=!d.high;if(SONG_ON&&SONG_AREAS.has(A.id))c.look=1+A.crit.filter(q=>q.kind==='crow').length%SONG_LOOKS.length} // BIRD1: songbirds in place of crows (js/crows.js)
    if(d.kind==='bubbles')c.bub=[];if(d.kind==='fishjump'){c.next=vr(4,12);c.jt=-1;c.spl=[]} // ready to draw at once: an area next door shows its critters before its first tick (js/join.js)
    if(d.kind==='horse'){c.coat=(COAT_START+A.crit.filter(q=>q.kind==='horse').length)%4;c.pose='graze';c.hop=vr(1,4)}
    if(d.kind==='frog')c.croak=vr(0.5,3);if(c.rock){c.hy=c.y=d.y+FROG_UP;c.up=FROG_UP} // the map gives the seat on top; its feet line is the rock's foot, so it sorts in front of the rock
    A.crit.push(c)}});
  // Open water for ripples: water tiles with water all round them, so rings never cross the shore.
  // Dec 14 (owner): Dungeon 1's flood ('z') gets the same drops from the roof as the Rat Tunnel's pools, so its drips have a source.
  const wch=A.tint==='vault'?'z':'~';
  A.waterSpots=[];for(let y=1;y<A.h-1;y++)for(let x=1;x<A.w-1;x++){const w=(a,b)=>A.rows[b][a]===wch;if(w(x,y)&&w(x-1,y)&&w(x+1,y)&&w(x,y-1)&&w(x,y+1))A.waterSpots.push({x:x*T+8,y:y*T+8})}
  // Owner (Dec 14 17:22): in a bubbling pond the only rings are bubble pops (each with its sound), so no silent random ripples there.
  (A.critDefs||[]).filter(d=>d.kind==='bubbles').forEach(d=>{A.waterSpots=A.waterSpots.filter(w=>Math.abs(w.x-d.x)>64||Math.abs(w.y-d.y)>36)});
  A.waterSpots=w2Spots(A,A.waterSpots); // WATER1
  A.chimneys=A.objs.filter(o=>o.kind==='shack').map(o=>({x:o.x*T+o.w*T-4,y:o.y*T-11}))
    .concat(A.objs.filter(o=>o.kind==='townhouse').map(o=>({x:o.x*T+o.w*T-10,y:o.y*T-23})),A.objs.filter(o=>o.kind==='forge').map(o=>({x:o.x*T+15,y:o.y*T-23}))) // Town 1 (draft 2): the houses and the smith's chimney smoke
    .concat(A.objs.filter(o=>o.kind==='censer').map(o=>({x:o.x*T+13,y:o.y*T-9})),A.objs.filter(o=>o.kind==='book_pyre').map(o=>({x:o.x*T+8,y:o.y*T+4}))); // chapel censers and the smouldering books (v0.62)
  return A.crit;
}
// The closest point a few pixels inside open water, within about three tiles (for a fleeing frog), or null.
function nearWater(A,x,y){let best=null,bd=1e9;const tx=Math.floor(x/T),ty=Math.floor(y/T);
  for(let j=-3;j<=3;j++)for(let i=-3;i<=3;i++){const a=tx+i,b=ty+j;if(b<0||b>=A.h||a<0||a>=A.w||A.rows[b][a]!=='~')continue;
    let px=Math.max(a*T+4,Math.min(a*T+12,x)),py=Math.max(b*T+4,Math.min(b*T+12,y));if(A.wetV&&A.wetV(px,py)<0.05){px=a*T+8;py=b*T+8} // banks curve (v0.52): land in the drawn water, never on a bit of bank
    const d=Math.hypot(px-x,py-y);if(d<bd){bd=d;best={x:px,y:py}}}
  return best}
// A critter's sound from where it is (js/ambience.js; Dec 13, owner: sounds come from what you see).
function ambCrit(kind,c){if(typeof ambCritter==='function')ambCritter(kind,c.x,c.y)}
// The snort and head toss (HS1, owner Dec 14), for paddock and stall horses alike. o.snort counts down to the next one
// (8-15 s, a different start for every horse so they never toss together); when it runs out and the horse is free
// (ready), o.toss counts up through the 4 toss frames. The snort sound plays as frame 2 comes on (head flung up, the
// first puff of breath). Not ready (walking, grazing): try again in a second or two.
function horseToss(o,dt,ready){
  if(o.toss!=null){const a=HORSE_TOSS[0]/1000;if(o.toss<a&&o.toss+dt>=a)ambCrit('horse',o);o.toss+=dt;if(o.toss*1000>=HORSE_TOSS.reduce((s,v)=>s+v,0))o.toss=null;return}
  o.snort=(o.snort==null?vr(1,12):o.snort)-dt;if(o.snort>0)return;
  if(!ready){o.snort=vr(1,3);return}o.snort=vr(8,15);o.toss=0}
function tossFrame(o){let ms=o.toss*1000;for(let i=0;i<HORSE_TOSS.length;i++){ms-=HORSE_TOSS[i];if(ms<0)return i}return HORSE_TOSS.length-1}
// The frog on its rock (FROG1, owner Dec 14): sit > leap > wet (afloat, eyes out) > swim > crawl > sit. It never appears or
// vanishes in view. d = how far you are from it, home = from its seat. up = how high it sits above the ground line.
// frogCrawl works for a frog on a plain bank too (up 0): give it hx, hy and call it from the water.
const FROG_UP=9;
// The wettest spot on a ring round its seat (r px out), leaning away from the player when it's fleeing; null if none is water.
function frogWater(A,c,r,flee){let best=null,bs=0.06;for(let i=0;i<16;i++){const a=i/16*6.283,x=c.hx+Math.cos(a)*r,y=c.hy+Math.sin(a)*r*0.6,v=A.wetV?A.wetV(x,y):-1;if(v<0.06)continue;
  const s=v+(flee?Math.hypot(x-player.x,y-player.y)/r*0.12:0);if(s>bs){bs=s;best={x:x,y:y}}}return best||nearWater(A,c.hx,c.hy)}
function frogLeap(A,c){const w=frogWater(A,c,24,true);if(!w)return;c.st='leap';c.t=0;c.puff=0;c.fx=c.x;c.fy=c.y;c.fu=c.up||0;c.tx=w.x;c.ty=w.y;c.dir=w.x>c.x?1:-1}
function frogCrawl(c){c.st='crawl';c.t=0;c.fx=c.x;c.fy=c.y;c.n=Math.max(5,Math.ceil(Math.hypot(c.hx-c.x,c.hy-c.y)/5));c.dir=c.hx>c.x?1:-1}
function frogTick(A,c,dt,d,home){
  if(c.puff>0)c.puff-=dt;if(c.drip>0)c.drip-=dt;
  if(c.st==='sit'){if(d<90&&d>=28){c.croak-=dt;if(c.croak<=0){c.croak=vr(2.5,6);c.puff=0.5;ambCrit('frog',c)}}
    if(!c.rock){c.hop-=dt;if(c.jump>0)c.jump-=dt;if(c.hop<=0){c.hop=vr(2,6);const nx=c.hx+vr(-6,6),ny=c.hy+vr(-4,4);if(!blocked(nx,ny)&&!(A.wetV&&A.wetV(nx,ny)>0.03)){c.dir=nx>c.x?1:-1;c.x=nx;c.y=ny;c.jump=0.2}}} // a bank frog shuffles about
    if(d<28)frogLeap(A,c)}
  else if(c.st==='leap'){const k=Math.min(1,c.t/0.42);c.x=c.fx+(c.tx-c.fx)*k;c.y=c.fy+(c.ty-c.fy)*k;c.up=c.fu*(1-k)+Math.sin(k*Math.PI)*7;
    if(k>=1){c.st='wet';c.t=0;c.up=0;A.rip.push({x:c.tx,y:c.ty,t:0,big:1});ambCrit('frog_plop',c)}}
  else if(c.st==='wet'){if(c.t>5&&home>72){const w=frogWater(A,c,12,false);if(w){c.st='swim';c.t=0;c.tx=w.x;c.ty=w.y;c.dir=c.tx>c.x?1:-1}}} // you've backed off: home
  else if(c.st==='swim'){if(home<48){c.st='wet';c.t=2;return} // you're back: stay in the water
    const dx=c.tx-c.x,dy=c.ty-c.y,q=Math.hypot(dx,dy),v=9*dt;if(q<=v){c.x=c.tx;c.y=c.ty;frogCrawl(c)}else{c.x+=dx/q*v;c.y+=dy/q*v}}
  else if(c.st==='crawl'){if(d<28){frogLeap(A,c);return}
    const k=Math.min(1,Math.floor(c.t/0.28)/c.n);c.x=c.fx+(c.hx-c.fx)*k;c.y=c.fy+(c.hy-c.fy)*k;c.up=(c.rock?FROG_UP:0)*k; // in heaves (more of them the farther its seat is from the water), not a glide
    if(k>=1){c.st='sit';c.t=0;c.drip=4;c.croak=vr(2,4)}}}
function updateAreaCritters(A,dt){
  if(A.gate3)gate3Tick(A,dt); // GARDEN2 (js/town3.js)
  if(A.stalls&&STALL3)stall3Tick(A,dt);else if(A.stalls)A.stalls.forEach(s=>horseToss(s,dt,Math.hypot(s.x-player.x,s.y-player.y)<150&&player.dead<=0)); // the stable's horses (HS1)
  const wet=A.tint==='earth'||A.tint==='vault'; // underground: rings on the water come from drops off the roof
  const cr=areaCritters(A),inView=(x,y)=>x>camX-16&&x<camX+VW+16&&y>camY-16&&y<camY+VH+16;
  cr.forEach(c=>{const d=Math.hypot(c.x-player.x,c.y-player.y),home=Math.hypot(c.hx-player.x,c.hy-player.y);c.t+=dt;
    if(c.kind==='crow')crowTick(A,c,dt,player.dead<=0?d:1e9,player.dead<=0?home:1e9); // off the screen and back to its perch (js/crows.js)
    else if(c.kind==='frog')frogTick(A,c,dt,player.dead<=0?d:1e9,player.dead<=0?home:1e9); // every frog swims off and climbs back out (owner, Dec 14 21:33)
    else if(c.kind==='rabbit'||c.kind==='deer')furTick(A,c,dt,player.dead<=0?d:1e9,player.dead<=0?home:1e9); // into real cover and back out of it (js/critters.js)
    else if(c.kind==='horse'){
      // (Town 1 draft 2) the wizard's horses in their paddock: graze, lift the head, swish the tail, now and then amble a
      // few steps (a horse tied at the rail stays put). They're tame: come close and they lift their heads and turn to look at you, they never bolt.
      if(c.coat===undefined){c.coat=(COAT_START+A.crit.filter(q=>q.kind==='horse').indexOf(c))%4;c.pose='graze';c.hop=vr(1,4)}
      c.hop-=dt;if(c.walk>0){c.walk-=dt;const nx=c.x+c.vx*dt,ny=c.y+c.vy*dt;if(blocked(nx+c.dir*16,ny)||blocked(nx-c.dir*16,ny)&&!blocked(c.x-c.dir*16,c.y)||blocked(nx,ny)||Math.hypot(nx-c.hx,ny-c.hy)>20||A.crit.some(q=>q!==c&&q.kind==='horse'&&Math.abs(q.x-nx)<36&&Math.abs(q.y-ny)<22&&Math.hypot(q.x-nx,(q.y-ny)*2)<Math.hypot(q.x-c.x,(q.y-c.y)*2))/* stepping apart is always fine: they start this close, and the rule used to cancel every step they took (owner, Dec 24) */) /* v0.223: the bigger horses (35 long) keep their own room */c.walk=0; /* v0.190: never walk into another horse */else{c.x=nx;c.y=ny;c.gait=(c.gait||0)+Math.hypot(c.vx,c.vy*1.4)*dt}}
      // snorts now and then (Dec 13) and tosses its head as it does (HS1, Dec 14): only standing side-on, never mid-walk or grazing
      horseToss(c,dt,d<150&&player.dead<=0&&!(c.walk>0)&&c.pose!=='graze'&&!c.ns);
      const near=d<52&&player.dead<=0;
      c.look=near;if(near){c.pose='stand';c.dir=player.x>c.x?1:-1;c.walk=0}
      else if(c.hop<=0&&c.toss==null){c.hop=vr(2,6);const r=Math.random();
        if(r<0.45)c.pose='graze';else if(r<0.75)c.pose='stand';else if(c.tied)c.pose='stand';else{for(let k=0;k<6;k++){const a=Math.random()*6.28;c.vx=Math.cos(a)*13;c.vy=Math.sin(a)*8;if(!blocked(c.x+c.vx+Math.sign(c.vx)*16,c.y+c.vy)&&!blocked(c.x+c.vx,c.y+c.vy)&&Math.hypot(c.x+c.vx-c.hx,c.y+c.vy-c.hy)<20)break} /* a way with room to walk */c.dir=c.vx>0?1:-1;c.walk=vr(1.2,2.4);c.pose='stand'}}
      c.swish=Math.sin(time*1.7+c.ph*3)>0.92;
      // a hoof set down on every other frame of the 8-frame walk (owner, Dec 14: sounds on the frames you see)
      if(c.walk>0){const wf=Math.floor((c.gait||0)/HORSE_STEP);if(wf!==c.wf&&wf%2===0)ambCrit('horse_clop',c);c.wf=wf}else c.wf=null;
      // North/south views (owner OK'd, Nov 30): walking steeply up or down the screen shows the horse from behind or the
      // front; it keeps that view standing still, and grazing, swishing or looking at you turn it side-on again.
      if(c.walk>0)c.ns=nsView(c.ns,c.vx,c.vy);else if(c.pose==='graze'||c.swish||c.look)c.ns=''}
    else if(c.kind==='eyes'){
      // (v0.82, owner: v0.81's two dots didn't read) a wolf watching from the treeline: a low dark head-and-shoulders
      // shape you can just make out against the trunks, two eyes with real eyeshine. It blinks and tilts its head;
      // walk toward it and it turns away (the eyes flick sideways and go out) and the shape slinks back into the trees.
      c.blink-=dt;if(c.blink<-0.18)c.blink=vr(1.8,5);c.tilt=Math.sin(time*0.4+c.ph)>0.7?1:0;
      if(c.st==='sit'&&d<84&&player.dead<=0){c.st='slink';c.t=0;c.away=player.x<c.x?1:-1}
      else if(c.st==='slink'){c.x+=c.away*22*dt;c.y-=10*dt;if(c.t>0.9){c.st='gone';c.t=0}}
      else if(c.st==='gone'&&c.t>14&&home>140){c.st='sit';c.x=c.hx;c.y=c.hy;c.t=0}}
    else if(c.kind==='cavefish'){if(c.a===undefined){c.a=Math.random()*6.28;c.rx=vr(16,30);c.ry=vr(5,9);c.sp=vr(0.25,0.4)*(Math.random()<0.5?1:-1);c.dart=0}
      if(c.dart>0)c.dart-=dt;else if(d<30&&player.dead<=0&&Math.random()<dt*3){c.dart=0.6;if(time-(c.swT||-99)>5){c.swT=time;ambCrit('fish_swirl',c)}} // the swirl at most every 5 s a fish, or standing by the pool it never stops
      c.a+=c.sp*dt*(c.dart>0?5:1);const nx=c.hx+Math.cos(c.a)*c.rx,ny=c.hy+Math.sin(c.a)*c.ry;
      if(!A.wetV||A.wetV(nx,ny)>0.12){c.x=nx;c.y=ny}else c.sp=-c.sp} // turn back before the bank
    else if(c.kind==='bat'){if(d<130&&player.dead<=0){c.sq=(c.sq==null?vr(1,6):c.sq)-dt;if(c.sq<=0){c.sq=vr(3,9);ambCrit('bat',{x:c.hx,y:c.hy})}}} // bats chitter round their belfry (Dec 13)
    else if(c.kind==='owl'){if(d<230&&player.dead<=0){c.hoo=(c.hoo==null?vr(3,12):c.hoo)-dt;if(c.hoo<=0){c.hoo=vr(12,26);ambCrit('owl',c)}} // hoots from its branch (Dec 13)
      c.blink-=dt;if(c.blink<-0.15)c.blink=vr(2,6);const dx=player.x-c.x;c.look=Math.abs(dx)<20?0:dx<0?-1:1}
    else if(c.kind==='dog'){
      // (Town 1, by the smith's forge; redrawn Dec 13, owner: "looks like a muddy pool") a golden farm dog lying in the warmth.
      // Asleep: head on its paws, breathing. Come within 4 tiles and its head comes up over about 0.3 s (two in-between
      // frames, never a snap) with a huff, and it watches you, still lying down, wagging now and then; within about 2 tiles it
      // barks 1-3 times, then rests a few seconds before it may bark again. A few seconds past 5-6 tiles and the head goes
      // back down (the rise played in reverse). It never gets up or leaves its spot.
      if(c.bark===undefined){c.bark=0;c.barks=0;c.rest=0;c.away=0;c.wag=0;c.st='sleep';c.rise=0}
      const alive=player.dead<=0;if(c.bark>0)c.bark-=dt;if(c.wag>0)c.wag-=dt;
      if(c.st==='sleep'){if(alive&&d<64){c.st='rise';c.rise=0;c.rest=vr(0.6,1.2);c.away=0;c.dir=player.x>c.x?1:-1;if(typeof ambCritter==='function')ambCritter('dog_huff',c.x,c.y)}}
      else if(c.st==='rise'){c.rise+=dt;if(c.rise>=0.3)c.st='up'}
      else if(c.st==='settle'){c.rise-=dt;if(alive&&d<64){c.st='rise'}else if(c.rise<=0){c.st='sleep';c.rise=0}}
      else{if(alive)c.dir=player.x>c.x?1:-1;
        c.away=d>90||!alive?c.away+dt:0;if(c.away>3){c.st='settle';c.rise=0.3;c.barks=0;c.bark=0;c.wag=0}
        if(c.barks>0){c.gap-=dt;if(c.gap<=0){c.barks--;c.bark=0.16;c.gap=0.38;if(typeof ambCritter==='function')ambCritter('dog_bark',c.x,c.y);if(!c.barks)c.rest=vr(3,6)}}
        else{if(c.rest>0)c.rest-=dt;if(alive&&d<36&&c.rest<=0){c.barks=1+Math.floor(Math.random()*3);c.gap=0}
          if(c.wag<=0&&Math.random()<dt*0.5)c.wag=vr(0.6,1.4)}}}
    else if(c.kind==='bubbles'){
      // (Marsh pond, owner Dec 14 17:02: "the marsh bubbling itself... when a bubble pops, it does a little pop") now and then a
      // bubble of marsh gas swells on the water for a moment and pops: a tiny ring and the pop sound, timed to the pop you see.
      // Sometimes a second one follows close by. Only while you're within about 10 tiles.
      const BB=typeof BUBBLES!=='undefined'?BUBBLES:{every:[7,14],pair:0.2,near:72,greet:{n:2,gap:[0.5,1.4]}};
      if(c.next===undefined){c.next=vr(1,6);c.bub=[]}
      // walking up to the pond: the first greet.n sources each send one quick bubble (a couple, one after the other), the
      // rest wait the normal time, so it tapers straight into the regular pace.
      const inR=d<160&&player.dead<=0;if(inR&&!c.inR){const i=A.crit.filter(q=>q.kind==='bubbles').indexOf(c);
        c.greet=i<BB.greet.n;c.next=c.greet?vr(BB.greet.gap[0],BB.greet.gap[1])*(i+1):vr(BB.every[0],BB.every[1])}
      c.inR=inR;
      c.bub.forEach(b=>{const was=b.t;b.t+=dt;if(was<b.life&&b.t>=b.life){A.rip.push({x:b.x,y:b.y,t:0.4});ambCrit('bubble_pop',b)}});
      c.bub=c.bub.filter(b=>b.t<b.life);
      // Owner (Dec 14 17:22): fewer, and every pop you see is one you hear: bubbles only rise within ~4.5 tiles of you
      // (the pop's sound carries 5), so a silent pop far across the pond never happens.
      if(inR){c.next-=dt;if(c.next<=0&&c.greet&&time-(A.bubT||-9)<0.9)c.next=0.3; // greeting bubbles come one after another
        if(c.next<=0){c.next=vr(BB.every[0],BB.every[1]);
        const wet=(x,y)=>{const tx=Math.floor(x/T),ty=Math.floor(y/T);return ty>=0&&ty<A.h&&tx>=0&&tx<A.w&&A.rows[ty][tx]==='~'&&(!A.wetV||A.wetV(x,y)>0.2)};
        for(let i=0;i<24;i++){const x=c.hx+vr(-44,44),y=c.hy+vr(-20,20);if(!wet(x,y)||Math.hypot(x-player.x,y-player.y)>BB.near)continue;
          c.bub.push({x,y,t:0,life:vr(0.5,0.9)});c.greet=false;A.bubT=time;
          if(Math.random()<BB.pair){const x2=x+vr(-6,6),y2=y+vr(-3,3);if(wet(x2,y2))c.bub.push({x:x2,y:y2,t:-vr(0.25,0.6),life:vr(0.4,0.7)})}break}
        if(c.greet)c.next=0.5}}} // a greeting bubble waits until you're close enough to see and hear it
    else if(c.kind==='fishjump'){
      // (Ruined Chapel pond, Dec 13, owner: "fish jumping out of the pond") every 18-35 s a small silver fish leaps out in a
      // short arc, tilting along it, with a splash ring where it leaves and where it lands (a wet flick as it leaps, the plop as it lands).
      // Only while you're within about 12 tiles, so a far pond costs nothing.
      if(c.next===undefined){c.next=vr(4,12);c.jt=-1;c.spl=[]}
      c.spl.forEach(r=>r.t+=dt);c.spl=c.spl.filter(r=>r.t<0.6);
      if(c.jt>=0){c.jt+=dt;if(c.jt>=0.5){c.jt=-1;c.x=c.ex;c.y=c.ey;c.spl.push({x:c.ex,y:c.ey,t:0});if(typeof ambCritter==='function')ambCritter('fish',c.x,c.y)}}
      else if(d<200&&player.dead<=0){c.next-=dt;if(c.next<=0){c.next=vr(18,35);
        const wet=(x,y)=>{const tx=Math.floor(x/T),ty=Math.floor(y/T);return ty>=0&&ty<A.h&&tx>=0&&tx<A.w&&A.rows[ty][tx]==='~'&&(!A.wetV||A.wetV(x,y)>0.15)};
        for(let i=0;i<8;i++){const sx=c.hx+vr(-10,10),sy=c.hy+vr(-5,5),dr=Math.random()<0.5?1:-1,ex=sx+dr*vr(4,6);
          if(wet(sx,sy)&&wet(ex,sy)){c.sx=sx;c.sy=sy;c.ex=ex;c.ey=sy;c.hgt=vr(5,7);c.dir=dr;c.jt=0;c.spl.push({x:sx,y:sy,t:0});if(typeof ambCritter==='function')ambCritter('fish_out',sx,sy);break}}}}}
  });
  if(A.waterSpots.length){A.ripT-=dt;if(A.ripT<=0){A.ripT=vr(0.5,1.4);const v=A.waterSpots.filter(w=>inView(w.x,w.y));if(v.length){const w=v[Math.floor(Math.random()*v.length)];A.rip.push({x:w.x+vr(-6,6),y:w.y+vr(-5,5),t:wet?-0.4:0,drip:wet})}if(wet)A.ripT+=vr(0.8,2)}} // in a cave the rings come from drips off the roof: a drop falls first, and less often
  A.rip.forEach(r=>{const was=r.t;r.t+=dt;if(r.drip&&was<0&&r.t>=0)ambCrit(A.tint==='earth'?'drip_earth':'drip_vault',r)});A.rip=A.rip.filter(r=>r.t<1.6); // the drip sounds as the drop you saw lands (owner, Dec 14)
  // Dirt off the tunnel walls (owner, Dec 14: trickles and clods come from something you see): now and then a few crumbs, or
  // a clod, drop off a wall face in view and land in a little puff, with its sound as it lands.
  if(A.tint==='earth'){A.dirtT-=dt;if(A.dirtT<=0){A.dirtT=vr(9,22);const c0=Math.floor(camX/T),r0=Math.floor(camY/T),opts=[];
      for(let ty=r0+1;ty<=r0+Math.ceil(VH/T);ty++)for(let tx=c0;tx<=c0+Math.ceil(VW/T);tx++){const x=tx*T+8,y=ty*T+4,up=A.rows[ty-1]&&A.rows[ty-1][tx];if(!blocked(x,y)&&(up==='E'||up==='h'))opts.push({x:x+vr(-5,5),y:y})}
      if(opts.length){const o=opts[Math.floor(Math.random()*opts.length)];A.dirt.push({x:o.x,y:o.y,t:-0.45,big:Math.random()<0.3})}}
    A.dirt.forEach(q=>{const was=q.t;q.t+=dt;if(was<0&&q.t>=0)ambCrit(q.big?'dirt_clod':'dirt_trickle',q)});A.dirt=A.dirt.filter(q=>q.t<0.5)}
  // The boar cave (Dec 24): now and then a little loose earth trickles down the face of an earth pillar in view (rarely a
  // clod), landing at its foot with the tunnel's trickle or clod sound as it lands (drawn and heard by the dirt code above).
  if(A.tint==='burrow'){A.dirtT-=dt;if(A.dirtT<=0){A.dirtT=vr(14,30);const P=(A.objs||[]).filter(o=>o.kind==='earth_pillar'&&inView((o.x+o.w/2)*T,(o.y+o.h)*T));
      if(P.length){const o=P[Math.floor(Math.random()*P.length)];A.dirt.push({x:o.x*T+4+vr(0,o.w*T-8),y:(o.y+o.h)*T-11,t:-0.45,big:Math.random()<0.2})}}
    A.dirt.forEach(q=>{const was=q.t;q.t+=dt;if(was<0&&q.t>=0)ambCrit(q.big?'dirt_clod':'dirt_trickle',q)});A.dirt=A.dirt.filter(q=>q.t<0.5)}
  // Campfire sparks (owner, Dec 14): every few seconds the fire throws a few sparks up, and the big pop is heard with them.
  A.flames.forEach(f=>{if(!f.camp||f.hid||!inView(f.x,f.y))return;f.spT=(f.spT==null?vr(1,3):f.spT)-dt;if(f.spT>0)return;f.spT=vr(2,5);
    const n=1+Math.floor(Math.random()*3);for(let i=0;i<n;i++)A.sparks.push({x:f.x+vr(-2,2),y:f.y-4,vx:vr(-10,10),vy:-vr(26,44),t:0,life:vr(0.5,0.95)});ambCrit('spark',f)});
  riteEmbers(A,dt); // the rite at the Ring of Ash (above): embers off the circle while they chant
  A.sparks.forEach(p=>{p.t+=dt;p.x+=p.vx*dt;p.y+=p.vy*dt;p.vy+=22*dt;p.vx*=0.98});A.sparks=A.sparks.filter(p=>p.t<p.life);
  if(A.chimneys.length){A.smokeT-=dt;if(A.smokeT<=0){A.smokeT=0.4;A.chimneys.forEach(ch=>{if(inView(ch.x,ch.y))A.smoke.push({x:ch.x+vr(-1,1),y:ch.y,t:0})})}}
  A.smoke.forEach(p=>{p.t+=dt;p.y-=7*dt;p.x+=(3+Math.sin(p.t*2))*dt});A.smoke=A.smoke.filter(p=>p.t<3.2);
}
// layer 0: on the ground, under everyone (frogs, crows on the ground, ripples). layer 1: up high, over everyone
// (perched and flying crows, the owl, bats, chimney smoke). Both before the lighting, so the night darkens them.
// Critters with a body on the ground are sorted with characters (HB3, js/render.js), so you pass behind the dog and the horses
// instead of over them. Frogs, fish and ripples stay on the water under everyone; birds in the air are drawn over.
const CRIT_SORT={crow:1,rabbit:1,dog:1,horse:1,deer:1};
// A rock frog in each state: wet (dark eyes-and-brow bump with a ring), swimming (a wake behind it), climbing (paws reaching in turn,
// its lower half still under at first), sitting (its pale throat swells as it croaks; wet glints for a while after a swim).
function drawFrog(c){const f=(x,y,w,h,col)=>{lx.fillStyle=col;lx.fillRect(Math.round(x),Math.round(y),w,h)},x=Math.round(c.x),y=Math.round(c.y-(c.up||0));
  if(c.st==='wet'||c.st==='swim'){if(c.st==='wet'&&c.t<0.9)return; // under for a moment after the plop (its ring shows where)
    const rise=c.st==='swim'||c.t>1.15?3:1,bob=c.st==='wet'&&Math.floor(c.t*1.2)%4===3?1:0;
    lx.globalAlpha=0.6;if(c.st==='swim'){const b=-c.dir;for(let i=1;i<4;i++){f(x+b*(3+i*2),y-1-i%2,2,1,AP.waterHi);f(x+b*(3+i*2),y+i,2,1,'#7fa4a8')}}
    else{f(x-5,y,2,1,'#7fa4a8');f(x+4,y,2,1,'#7fa4a8');f(x-3,y+1,7,1,AP.waterHi)}lx.globalAlpha=1;
    critGrid(critCut(FROG,rise),c.x,y+bob,c.dir);return}
  if(c.st==='crawl'){const n=Math.floor(c.t/0.28),G=n%2?FROG_CLIMB2:FROG_CLIMB,show=n===0?3:n===1?4:5;
    critGrid(critCut(G,show),c.x,y,c.dir);f(x-1,y-show+2,2,1,'#b9cbbf');if(n<2){lx.globalAlpha=0.6;f(x-5,y,10,1,'#7fa4a8');lx.globalAlpha=1}else f(x-2*c.dir,y+n%2,1,1,'#7fa4a8');return}
  critGrid(c.st==='leap'||c.jump>0?FROG_JUMP:FROG,c.x,y-(c.jump>0?2:0),c.dir);
  // The croak: two beats, "rib-bit", the mouth opening on his face just under the eyes (owner, Dec 14 21:59; it was drawn down at his
  // feet). Dark red inside with a brighter red lower lip, so it reads as an open mouth at phone size.
  // The beats match the croak's two sounds (crit_frog in js/data/ambience.js): change both together.
  if(c.puff>0){const t=0.5-c.puff,wide=(t>0.05&&t<0.19)||(t>0.29&&t<0.43),shut=t>0.22&&t<0.26;
    if(wide){f(x-1,y-3,3,1,'#7a1a20');f(x-1,y-2,3,1,'#d04a42')}else if(!shut)f(x-1,y-2,3,1,'#a8302e')}
  if(c.drip>0){f(x-1,y-3,1,1,'#b9cbbf');f(x+1,y-2,1,1,'#b9cbbf')}}
function drawCrit(c){
  if(c.kind==='frog'){drawFrog(c);return}
  if(c.kind==='crow'){if(c.ground&&crowDown(c))drawCrow(c)}
  else if(c.kind==='rabbit'||c.kind==='deer')drawFur(c);
  else if(c.kind==='dog')critGrid(dogFrame(c),c.x,c.y,c.dir);
  else if(c.kind==='horse')drawHorse(HORSE_COATS[c.coat||0],horseState(c),c.x,c.y,c.dir);}
function drawAreaCritters(A,layer){
  if(!A.crit)return;const f=(x,y,w,h,col)=>{lx.fillStyle=col;lx.fillRect(Math.round(x),Math.round(y),w,h)};
  if(layer===0){
    A.rip.forEach(r=>{if(r.t<0){const h=-r.t*70;lx.globalAlpha=0.8;f(r.x,r.y-h-2,1,2,'#9ab8c0');lx.globalAlpha=1;return} // the falling drop
      const k=r.t/1.6,rad=1+k*(r.big?8:5);lx.globalAlpha=1-k;for(let a=0;a<14;a++){const an=a/14*6.283;f(r.x+Math.cos(an)*rad,r.y+Math.sin(an)*rad*0.45,1,1,k<0.4?AP.glint:AP.waterHi)}lx.globalAlpha=1});
    A.crit.forEach(c=>{if(c.st==='gone'||c.rock)return;if(c.kind==='crow')crowShadow(c);if(CRIT_SORT[c.kind]&&!HB3_AREAS.has(A.id)){drawCrit(c);return}
      if(c.kind==='frog')drawFrog(c);
      if(c.kind==='cavefish'){const dx=Math.cos(c.a),dy=Math.sin(c.a)*0.5,dir=dx>=0?1:-1,wig=Math.floor(time*(c.dart>0?16:5)+c.ph)%2;lx.globalAlpha=0.42;
        f(c.x-dir*2,c.y,4,1,'#c8d8d4');f(c.x+dir*2,c.y,1,1,'#e8f0ec');f(c.x-dir*3,c.y+(wig?-1:1)*0.6,1,1,'#a8bcb8');lx.globalAlpha=1} // pale cave fish under the water
      if(c.kind==='bubbles')c.bub.forEach(b=>{if(b.t<0)return;const k=b.t/b.life; // a dark speck, then a pale dome swelling on the water
        if(k<0.35){lx.globalAlpha=0.6;f(b.x,b.y,1,1,AP.waterHi);lx.globalAlpha=1;return}
        lx.globalAlpha=0.85;f(b.x-1,b.y,3,1,AP.waterHi);f(b.x-1,b.y-1,1,1,'#7fa4a8');f(b.x+1,b.y-1,1,1,'#7fa4a8');f(b.x,b.y-1,1,1,AP.glint);
        if(k>0.7){f(b.x,b.y-2,1,1,'#7fa4a8');f(b.x-1,b.y-1,1,1,AP.glint)}lx.globalAlpha=1})});
    return}
  A.crit.forEach(c=>{
    if(c.kind==='crow'){if(c.st!=='gone'&&!(c.ground&&crowDown(c)))drawCrow(c)} // perched, or in the air: over trees and roofs
    else if(c.kind==='eyes'&&c.st!=='gone'){const x=Math.round(c.x),y=Math.round(c.y),a=c.st==='slink'?Math.max(0,1-c.t/0.9):1;lx.globalAlpha=0.85*a;lx.fillStyle='#050607';
      lx.fillRect(x-5,y-3,11,6);lx.fillRect(x-4,y-5,2,2);lx.fillRect(x+3,y-5,2,2);lx.fillRect(x-7,y+2,15,4);lx.fillRect(x-3,y+3,7,2);lx.globalAlpha=1} // ears, head, shoulders
    else if(c.kind==='owl')drawOwl(c);
    else if(c.kind==='fishjump')drawFishJump(c,f);
    else if(c.kind==='bat'){const x=c.hx+Math.cos(time*c.sp+c.ph)*c.r*1.4,y=c.hy+Math.sin(time*c.sp*2+c.ph)*c.r*0.5,up=Math.floor(time*12+c.ph)%2;
      f(x-1,y,3,1,'#120e16');if(up){f(x-3,y-1,2,1,'#120e16');f(x+2,y-1,2,1,'#120e16')}else{f(x-3,y+1,2,1,'#120e16');f(x+2,y+1,2,1,'#120e16')}}});
  A.smoke.forEach(p=>{lx.globalAlpha=0.55*(1-p.t/3.2);f(p.x,p.y,p.t>1.2?3:2,2,'#8a8590');lx.globalAlpha=1});
  // Dirt off the tunnel wall (Dec 14): crumbs (or one clod) falling from the wall face, then a small puff where they land.
  (A.dirt||[]).forEach(q=>{if(q.t<0){const h=-q.t*60;if(q.big){f(q.x-1,q.y+11-h,3,2,'#b09878');f(q.x,q.y+13-h,1,1,'#8a7458')}else for(let i=0;i<5;i++){const yy=q.y+12-h-i*4;if(yy<q.y+12)f(q.x+(i%2),yy,1,i%3?1:2,i%2?'#c0a884':'#a08a68')}}
    else{const k=q.t/0.5,w=q.big?5:3;lx.globalAlpha=0.7*(1-k);for(let i=-w;i<=w;i+=2)f(q.x+i*(1+k),q.y+12-Math.abs(i)*0.3-k*3,1,1,'#9a8a74');lx.globalAlpha=1}});
}
// Critter pictures as little grids (bottom-middle on x,y; drawn facing right, mirrored for dir<0). A lighter back and
// pale eyes so a frog shows up against the marsh, and a lighter wing edge so a crow reads against dark ground.
const FROG=['.k...k.','kEk.kEk','kgGGGgk','kgGGGgk','kk.k.kk'],FROG_JUMP=['.k...k.','kEk.kEk','kgGGGgk','k.k.k.k'],
  FROG_CLIMB=['.k...k.k','kEk.kEkg','kgGGGgkk','kgGGGgk.','kk..k...'],FROG_CLIMB2=['.k...k..','kEk.kEk.','kgGGGgk.','kgGGGgkg','.kk..k.k'];
const CROW=['..kkk..','.kbbbky','kbhhbk.','kbbbbk.','.k.k...'],CROW_PECK=['.......','..kkk..','kbbbbk.','kbhhbky','.k.k...'];
// Rabbit (v0.59), 8 x 6 facing right: long ears, a brown body with a lighter back, the white tail at the rear.
const RABBIT=['.....kk.','....kRk.','.kkkkRRk','kwRRRRkk','krrrrrrk','.kk..kk.'],RABBIT_NIB=['........','....kk..','.kkkkRk.','kwRRRRkk','krrrrrrk','.kk..kk.'];
// Deer (v0.81), 14 x 10 facing right: a doe, red-brown with a lighter back and a white tail; head up (listening), head down (grazing). Their running, hopping and walking frames are in js/critters.js.
const DEER=['...........kk.','..........kLLk','..........kLkk','..k.......kLk.','.kwkkkkkkkLLk.','.kLLLLLLLLLk..','.kDDDDDDDDDk..','..kDDDDDDDk...','..kk.k..k.kk..','..k..k..k..k..'];
const DEER_GRAZE=['..............','..............','..............','..k...........','.kwkkkkkkkkk..','.kLLLLLLLLLLk.','.kDDDDDDDDDLLk','..kDDDDDDDkLLk','..kk.k..k.kkk.','..k..k..k..k..'];
// Dog (Town 1, by the forge; redrawn Dec 13), 25 x 12 facing right, lying down the whole time (sphinx pose): a golden farm
// dog (light gold back, gold body, dark gold ear and haunch line) with a white muzzle, chest, front paws and tail tip, so it
// stands out on the dark dusk ground. Shapes that make it read: a raised head with a pointed ear ON TOP and a white muzzle
// sticking forward with a black nose; front legs stretched out in front of the chest; a long low back with the folded hind leg
// at the rear; and the tail lying on the ground off the rump. Asleep the head rests on the paws (closed eye, ear folded
// back, the back rises a pixel as it breathes); RISE1/RISE2 lift the head; WAG flicks the tail up; BARK2 then BARK throw the
// head back with the mouth open. Drafted with an auto 1 px outline (tools: fill-only grids, outline added round the shape).
const DOG_SLEEP=['........kkkk.............','.......kOOOOkkkkk.kk.....','......kOOOOOOOOOOkuukk...','.....kOoooooooooOkOOOOkk.','.kkkkoouuuoooooooOkOuOwwk','kwwOokuwwuooooooowwwwwwkk','.kkkk.kkkkkkkkkkkkkkkkkk.'];
const DOG_SLEEP2=['........kkkkkkkk.........','.......kOOOOOOOOk.kk.....','......kOOOOOOOOOOkuukk...','.....kOoooooooooOkOOOOkk.','.kkkkoouuuoooooooOkOuOwwk','kwwOokuwwuooooooowwwwwwkk','.kkkk.kkkkkkkkkkkkkkkkkk.'];
const DOG_RISE1=['..................k......','........kkkk.....kuk.....','.......kOOOOkkkkkuOuk....','......kOOOOOOOOOoOOOOkk..','.....kOoooooooooooOuOwwk.','.kkkkoouuuooooooooOOwwwkk','kwwOokuwwuooooooouwwwwwwk','.kkkk.kkkkkkkkkkkkkkkkkk.'];
const DOG_RISE2=['................k........','...............kuk.......','........kkkk..kuOuk......','.......kOOOOkkoOOOOkkk...','......kOOOOOOOOoOOkOwwk..','.....kOoooooooooOOOwwwkk.','.kkkkoouuuooooooooOwwkkk.','kwwOokuwwuooooooouwwwwwwk','.kkkk.kkkkkkkkkkkkkkkkkk.'];
const DOG_UP=['.................k.......','................kuk......','...............kuOuk.....','..............koOOOOkk...','..............koOOkOwwk..','........kkkk..kooOOwwwkk.','.......kOOOOkkkooOwwwkk..','......kOOOOOOOOooOwwk....','.....kOoooooooooooOwwk...','.kkkkoouuuooooooooOwwkkk.','kwwOokuwwuooooooouwwwwwwk','.kkkk.kkkkkkkkkkkkkkkkkk.'];
const DOG_WAG=['.................k.......','................kuk......','...............kuOuk.....','..............koOOOOkk...','..............koOOkOwwk..','........kkkk..kooOOwwwkk.','..k....kOOOOkkkooOwwwkk..','.kwk..kOOOOOOOOooOwwk....','..kOkkOoooooooooooOwwk...','...kooouuuooooooooOwwkkk.','....kkuwwuooooooouwwwwwwk','......kkkkkkkkkkkkkkkkkk.'];
const DOG_BARK=['................k........','...............kuk.......','..............kuOuk......','.............koOOOOkkk...','.............koOOkOwwkk..','........kkkk.kooOOnnnk...','.......kOOOOkkoooOwwwk...','......kOOOOOOOOooOwwk....','.....kOoooooooooooOwwk...','.kkkkoouuuooooooooOwwkkk.','kwwOokuwwuooooooouwwwwwwk','.kkkk.kkkkkkkkkkkkkkkkkk.'];
const DOG_BARK2=['...............k.........','..............kuk........','.............kuOukkkk....','............koOOOOwwkk...','............koOkOOnnk....','........kkkk.koOOwnwwk...','.......kOOOOkkoooOwwwk...','......kOOOOOOOOooOwwk....','.....kOoooooooooooOwwk...','.kkkkoouuuooooooooOwwkkk.','kwwOokuwwuooooooouwwwwwwk','.kkkk.kkkkkkkkkkkkkkkkkk.'];
const CRIT_PAL={v:'#6e7090',S:'#f4f8f8',s:'#c4d0d6',t:'#9aaab2',d:'#6a7a84',x:'#101418',O:'#e6b86a',o:'#c48a3c',u:'#7e5024',D:'#6e4e34',L:'#9a7452',k:'#0b0a0f',e:'#d8e070',E:'#e8503a',g:'#4d7034',G:'#7aa04a',b:'#2a2733',h:'#4a4560',y:'#8d8692',r:'#6a5848',R:'#9a8670',w:'#e8e2d4',c:'#6e4a2a',C:'#a8804e',m:'#d0b088',n:'#8a2a2a'};
// The wizard's horses (mounts build, Nov 28): the approved 35 x 26 frames from js/data/horses.js, made into pictures once.
const HORSE_COATS=['chestnut','bay','grey','black'],HORSE_IMG={};
const COAT_START=Math.floor(Math.random()*4); // which colours stand in the paddock changes from one session to the next (looks only)
function horseImg(set,st,i,sad){const id=sad?set+'|'+sad:set,S=HORSE_IMG[id]||(HORSE_IMG[id]={});if(!S[st])S[st]=HORSE_ART[set][st].map(g=>mk(g,sad?saddlePal(sad):HORSE_ARTP));const F=S[st];return F[i%F.length]}
// Hooves on x,y (middle of the frame: column 17 of the 35-wide side frames, 10 of the 21-wide north/south ones); facing
// left draws the mirrored side picture. North/south frames ('s_...', 'n_...') are never mirrored.
function drawHorse(set,sf,x,y,dir,sad){const im=horseImg(set,sf[0],sf[1],sad),ns=sf[0][1]==='_';lx.drawImage(dir<0&&!ns?im.f:im.c,Math.round(x)-(im.w>>1),Math.round(y)-im.h)}
// Which view a moving horse shows: '' side-on, 's' coming toward you (down the screen), 'n' going away (up). Steeper than
// 60 degrees from level switches to north/south; it only goes back to side-on below 50, so diagonals stay side-on and
// the picture never flickers between the two.
function nsView(cur,vx,vy){if(HORSE2)return horse2View(cur,vx,vy); // js/horse2.js: the diagonals too
  const a=Math.atan2(Math.abs(vy),Math.abs(vx))*180/Math.PI;
  if(cur?a<50:a<=60)return'';return vy>0?'s':'n'}
// Which frame a paddock horse shows: amble (8-frame walk), graze (the tail flicks now and then), swish, look up at you
// (ear flick), or stand. ph spreads them so two horses never move in step.
// The walk goes by the ground covered, not the clock (owner, Dec 24: "when they're running, they're not going anywhere"): one of its 8
// pictures every 2 px, so a full step carries him 16 px, as long as the legs reach.
const HORSE_STEP=2;
function horseState(c){const ms=time*1000+c.ph*997;
  if(c.walk>0)return[c.ns?c.ns+'_walk':'walk',Math.floor((c.gait||0)/HORSE_STEP)];
  if(c.ns)return[c.ns+'_stand',0]; // stopped while walking north or south: stands in that view
  if(c.toss!=null)return['toss',tossFrame(c)]; // the snort and head toss (HS1)
  if(c.pose==='graze')return['graze',Math.floor(ms/HORSE_T.graze)];
  if(c.swish)return['swish',Math.floor(ms/HORSE_T.swish)];
  if(c.look)return['alert',Math.floor(ms/1400)%4===3?1:0];
  return['stand',0]}
// Each grid becomes a small picture once per side it faces (FPS2, Dec 16): pixel by pixel, Wolfwood's deer and rabbits were over
// 1,000 drawing calls a frame.
const critPics=new WeakMap(),critCuts=new WeakMap();
function critCut(G,n){n=Math.max(0,Math.floor(n));let C=critCuts.get(G);if(!C)critCuts.set(G,C=[]);return C[n]||(C[n]=G.slice(0,n))} // only the top n rows (a frog half under water), kept so its picture is too
function critGrid(G,x,y,dir){const w=G[0].length,x0=Math.round(x)-(w>>1),y0=Math.round(y)-G.length,k=dir<0?1:0;let P=critPics.get(G);if(!P)critPics.set(G,P=[]);
  if(!P[k]){const c=P[k]=document.createElement('canvas');c.width=w;c.height=G.length;const g=c.getContext('2d');
    G.forEach((row,j)=>{for(let i=0;i<w;i++){const ch=row[k?w-1-i:i];if(ch==='.')continue;g.fillStyle=CRIT_PAL[ch];g.fillRect(i,j,1,1)}})}
  lx.drawImage(P[k],x0,y0)}
// Which picture the dog shows: asleep (breathing), the head coming up or going down (rise runs 0 to 0.3 s), barking, wagging, or watching.
function dogFrame(c){
  if(c.st==='sleep')return Math.floor((time+c.ph)/1.2)%2?DOG_SLEEP2:DOG_SLEEP;
  if(c.st==='rise'||c.st==='settle')return c.rise<0.1?DOG_RISE1:c.rise<0.2?DOG_RISE2:DOG_UP;
  if(c.bark>0)return c.bark>0.08?DOG_BARK2:DOG_BARK;
  return c.wag>0&&Math.floor(time*8)%2?DOG_WAG:DOG_UP}
// The pond fish mid-leap: a 5 px silver body (forked tail, dark eye at the head) tilted along its arc, a dark line under it
// so it reads against the water; and the splash rings (light water colour, growing and fading over 0.6 s) with a few drops.
// Drawn up high (layer 1, after the target ring is reset) and every pixel it lights is added to ringCut, the lighting step's
// "half the darkness" list: the chapel pond lies in the dark, and fully darkened a 4 px fish was a grey smudge (moonlight
// catching a wet fish is what makes it read).
function drawFishJump(c,f0){const cut=typeof ringCut!=='undefined'?ringCut:null;
  const f=(x,y,w,h,col)=>{f0(x,y,w,h,col);if(cut)cut.push(Math.round(x),Math.round(y))};
  c.spl.forEach(r=>{const k=r.t/0.6,rad=1+k*6;lx.globalAlpha=1-k;
    for(let a=0;a<12;a++){const an=a/12*6.283;f(r.x+Math.cos(an)*rad,r.y+Math.sin(an)*rad*0.45,1,1,k<0.35?'#e8f4f4':AP.waterHi)}
    if(k<0.5){const h=Math.sin(k*2*Math.PI)*4;f(r.x-2,r.y-1-h,1,1,'#e8f4f4');f(r.x+2,r.y-1-h*0.8,1,1,'#e8f4f4');f(r.x,r.y-2-h*1.2,1,1,'#ffffff')}
    lx.globalAlpha=1});
  if(c.jt<0)return;
  // three hand-drawn tilts (nose up rising, level at the top, nose down falling); a whole-pixel picture reads better than a
  // rotated line of dots at this size
  const k=c.jt/0.5,x=c.sx+(c.ex-c.sx)*k,y=c.sy-Math.sin(k*Math.PI)*c.hgt;
  const G=k<0.36?FISH_UP:k<0.64?FISH_LEVEL:FISH_DOWN,w=G[0].length,x0=Math.round(x)-(w>>1),y0=Math.round(y)-(G.length>>1);
  G.forEach((row,j)=>{for(let i=0;i<w;i++){const ch=row[c.dir<0?w-1-i:i];if(ch!=='.')f(x0+i,y0+j,1,1,CRIT_PAL[ch])}})}
// Pond fish (Dec 13), facing right: bright silver back (S), lighter flank (s), grey belly (d), forked tail (t), dark eye (x).
const FISH_UP=['...Sx','..Ss.','t.d..','.t...'],FISH_LEVEL=['t.SS.','.tsSx','t.dd.'],FISH_DOWN=['.t...','t.S..','..sS.','...dx'];
function drawOwl(c){
  // A little barn-brown owl, 7 x 9: ear tufts, a pale face with two big eyes, a light chest, talons on the branch.
  // Its head (the top five rows) turns a pixel toward you when you walk past.
  const G=['k.....k','kbkkkbk','kFFbFFk','kFEbEFk','kbFyFbk','kbbbbbk','kbLLLbk','.kLLLk.','..ktk..'],P={k:'#0b0a0f',b:'#5a4636',F:'#b8a888',E:c.blink<0?'#b8a888':'#0b0a0f',y:'#c9a227',L:'#8a7258',t:'#c9a227'};
  const x0=Math.round(c.x)-3,y0=Math.round(c.y)-9;
  G.forEach((row,j)=>{const off=j<5?c.look:0;for(let i=0;i<7;i++){const ch=row[i];if(ch==='.')continue;lx.fillStyle=P[ch];lx.fillRect(x0+i+off,y0+j,1,1)}});
}
// After the lighting: moths circling their light (they catch it, so they show), and a glint in the owl's eyes.
// A moth only circles a flame that's burning (owner, Dec 19 22:31: "they're not on, so no bugs would be flying around it
// yet"): Brother Iris's candles start dark and light in his entrance (l.ent, malEntLit), and fly off to him at half
// health (l.cand.up). Always-lit lights (braziers, lanterns, the crypt's torches) keep their moths. c.lt: the light the
// moth circles, the nearest within 24 px, found once.
function mothLit(A,c){if(c.lt===undefined){c.lt=null;let bd=24;(A.lights||[]).forEach(l=>{const d=Math.hypot(l.x-c.hx,l.y-(c.hy-6));if(d<bd){bd=d;c.lt=l}})}
  const l=c.lt;if(!l)return true;if(l.pr!==undefined&&priorLit(l)<=0)return false;if(l.cand&&l.cand.up)return false;return !l.ent||typeof malEntLit!=='function'||malEntLit(l)}
function drawCritterGlows(A){
  if(!A.crit)return;
  A.crit.forEach(c=>{
    if(c.kind==='moth'&&mothLit(A,c)){const x=Math.round(c.hx+Math.cos(time*c.sp*2+c.ph)*c.r),y=Math.round(c.hy-6+Math.sin(time*c.sp*3.1+c.ph)*c.r*0.6);
      lx.fillStyle='#efe3c4';lx.fillRect(x,y,1,1);if(Math.floor(time*14+c.ph*3)%2){lx.fillStyle='#b8ad90';lx.fillRect(x-1,y,1,1);lx.fillRect(x+1,y,1,1)}}
    if(c.kind==='firefly'){const x=Math.round(c.hx+Math.cos(time*c.sp+c.ph)*c.r+Math.sin(time*c.sp*2.7+c.ph)*6),y=Math.round(c.hy+Math.sin(time*c.sp*1.3+c.ph)*c.r*0.5);
      const on=0.5+0.5*Math.sin(time*(1.3+c.sp*3)+c.ph*5);if(on>0.35){lx.globalAlpha=(on-0.35)*0.5;lx.fillStyle='#c8e070';lx.fillRect(x-1,y,3,1);lx.fillRect(x,y-1,1,3);lx.globalAlpha=Math.min(1,(on-0.35)*2.2);lx.fillStyle='#f0ff9a';lx.fillRect(x,y,1,1);lx.globalAlpha=1}}
    if(c.kind==='eyes'&&(c.st==='sit'||(c.st==='slink'&&c.t<0.25))&&c.blink>=0){const x=Math.round(c.x)+(c.st==='slink'?c.away*2:0),y=Math.round(c.y)-1+c.tilt,ey=c.tilt;
      // eyeshine: a soft halo, an almond of pale gold with a bright core toward the nose; red is kept for monsters
      lx.globalCompositeOperation='screen';lx.globalAlpha=0.35;lx.fillStyle='#d8c860';lx.fillRect(x-5,y-1,4,3);lx.fillRect(x+2,y-1+ey,4,3);
      lx.globalAlpha=1;lx.fillStyle='#e8d870';lx.fillRect(x-4,y,3,1);lx.fillRect(x+2,y+ey,3,1);lx.fillStyle='#fffbd0';lx.fillRect(x-2,y,1,1);lx.fillRect(x+2,y+ey,1,1);lx.globalCompositeOperation='source-over'}
    if(c.kind==='owl'&&c.blink>=0){lx.fillStyle='#ffcf5a';const x0=Math.round(c.x)-3+c.look,y0=Math.round(c.y)-9;lx.fillRect(x0+2,y0+3,1,1);lx.fillRect(x0+4,y0+3,1,1)}});
}
