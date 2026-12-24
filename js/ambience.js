// Ambience (Zone 1 sound step 3): each area's background, played in the game since Dec 13. Needs js/audio.js and
// js/data/ambience.js. Owner (Dec 13): take C's level, and every nearby sound comes from something you can see: a fire
// crackles where the fire is, drips come from the water, crows caw as they take off, frogs croak when you're near.
// Only a few far-off sounds (the wolf howl, the cult chant, the far bell) stay unplaced, faint in the background.
// Four parts:
// 1. the bed: a very quiet, never-ending layer for the whole area (wind in the open, a damp hum underground), its level
//    and filter drifting at random so it never sounds like a stuck loop.
// 2. zones (`loops`): the same kind of layer tied to things on the map (water, fires); it fades in as you walk up to the
//    nearest one and moves left/right with where it is.
// 3. spots: short sounds that fire now and then from a random source of their kind within hearing range (a drip from a
//    water tile, a crackle from a campfire), louder the closer it is, duller far away. `at` says where they come from:
//    'obj:campfire,brazier' (map objects), 'tile:~' (map tiles), 'mob:cskel' (live monsters; nearest:1 = the closest one),
//    'room' (anywhere close by: drips in a cave) or 'far' (not placed: faint background, at most one per area).
//    Placed sounds only come from sources on screen (owner, Dec 13), unless the spot says offscreen:1.
// 4. critters: js/world.js calls ambCritter(kind, x, y) when a crow takes off, a frog croaks, a rabbit bolts...
// Uses Math.random only (never the game's rng()), so the sim never changes. Everything goes through one bus with its own
// slider (Settings → Sound → Ambience).
let ambNow=null,ambBusN=null,ambClock=0,ambVoices=[];
function ambT(){return typeof T!=='undefined'?T:16} // tile size (the soundboard page has no game loaded)
function ambVolume(){return mixVol('ambVol')} // the mix table (SNDMIX1)
function ambBus(){if(!actx)return null;if(!ambBusN){ambBusN=actx.createGain();ambBusN.connect(amaster)}return ambBusN}
// Drift a parameter to random values between lo and hi, one step every `step` s (±40%), from t0 to t1, smoothly.
function ambDrift(p,lo,hi,step,t0,t1,from){let t=t0,v=from!=null?from:lo+(hi-lo)*Math.random();p.setValueAtTime(v,t0);
  while(t<t1){t+=step*(0.6+Math.random()*0.8);v=lo+(hi-lo)*Math.random();p.linearRampToValueAtTime(v,t)}return v}
// Build a bed (or a zone loop) into `out` from t0. Layer fields: wave ('noise' or an oscillator type), f0 (Hz, tones),
// detune, hp/bp/lp, q, vol, gust [lo, hi, step s] (level drifts between lo and hi times vol), sweep [lo Hz, hi Hz, step s]
// (the band/low-pass filter drifts), trem [rate, depth] (a steady flutter). The drift is scheduled ahead by ambBedDrift.
// pulse {on:[lo,hi] s, off:[lo,hi] s, rise, fall} (owner, Dec 14 15:52, the wizard's orb): a hum that is never constant.
// It swells up slowly, holds a moment, fades, then rests in silence, each length a little different every time.
function ambBedBuild(ctx,nb,bed,out,t0,vol,fadeIn){const bus=ctx.createGain();bus.gain.setValueAtTime(0.0001,t0);bus.gain.exponentialRampToValueAtTime(1,t0+(fadeIn||2));bus.connect(out);
  const parts=[];let sink=bus,pg=null;if(bed.pulse){pg=ctx.createGain();pg.gain.setValueAtTime(0.0001,t0);pg.connect(bus);sink=pg}
  bed.layers.forEach(L=>{let s;if(L.wave==='noise'){s=ctx.createBufferSource();s.buffer=nb;s.loop=true;s.start(t0,Math.random()*0.9)}
    else{s=ctx.createOscillator();s.type=L.wave;s.frequency.value=L.f0;if(L.detune)s.detune.value=L.detune;s.start(t0)}
    let node=s,sw=null;const filt=(type,f,q)=>{const b=ctx.createBiquadFilter();b.type=type;b.frequency.value=f;if(q)b.Q.value=q;node.connect(b);node=b;return b};
    if(L.hp)filt('highpass',L.hp);if(L.bp)sw=filt('bandpass',L.bp,L.q||1);if(L.lp){const b=filt('lowpass',L.lp,L.bp?0:L.q);if(!sw)sw=b}
    if(L.trem){const tg=ctx.createGain(),[r,dp]=L.trem;tg.gain.value=1-dp/2;const o=ctx.createOscillator();o.frequency.value=r;const og=ctx.createGain();og.gain.value=dp/2;o.connect(og);og.connect(tg.gain);o.start(t0);node.connect(tg);node=tg;parts.push({stop:t=>o.stop(t)})}
    const g=ctx.createGain();g.gain.value=L.vol*vol;node.connect(g);g.connect(sink);
    parts.push({src:s,g:g,L:L,sw:sw,vol:L.vol*vol,gv:null,sv:null,stop:t=>s.stop(t)})});
  return {bus:bus,parts:parts,until:t0,pg:pg,P:bed.pulse,pt:pg?t0+ambRR(bed.pulse.off)*0.5:0}}
function ambBedDrift(b,t0,t1){
  if(b.pg){const P=b.P,g=b.pg.gain;while(b.pt<t1){const on=ambRR(P.on),t=b.pt;
    // fade out on a curve (owner, Dec 14 16:08: it cut off too quickly): it drops fast at first, then trails away
    // slowly into the quiet gap, like a ringing bowl, instead of a straight line to nothing.
    g.setValueAtTime(0.0001,t);g.linearRampToValueAtTime(1,t+P.rise);g.setValueAtTime(1,t+Math.max(P.rise,on-P.fall));g.setTargetAtTime(0.0001,t+Math.max(P.rise,on-P.fall),P.fall/3);
    b.pt=t+on+ambRR(P.off)}}b.parts.forEach(P=>{const L=P.L;if(!L)return;
  if(L.gust)P.gv=ambDrift(P.g.gain,L.gust[0]*P.vol,L.gust[1]*P.vol,L.gust[2],t0,t1,P.gv);
  if(L.sweep&&P.sw)P.sv=ambDrift(P.sw.frequency,L.sweep[0],L.sweep[1],L.sweep[2],t0,t1,P.sv)});b.until=t1}
function ambBedStop(b,t){if(!b)return;b.bus.gain.cancelScheduledValues(t);b.bus.gain.setValueAtTime(b.bus.gain.value,t);b.bus.gain.linearRampToValueAtTime(0,t+0.8);
  b.parts.forEach(P=>{try{P.stop(t+0.9)}catch(e){}});setTimeout(()=>{try{b.bus.disconnect()}catch(e){}},1100)}
// One sound from AMB_SOUNDS at a level, a side (-1 left .. 1 right) and optionally far (duller, more echo).
// far: true = an unplaced far-off sound (quiet, dull, echoey); a number 0..1 = how far across its range a placed sound
// is (Dec 13 23:27, owner: no cliffs): the treble fades and the echo grows smoothly with distance, like air absorption
// in game engines, instead of switching to "far" at one line.
function ambPlay(ctx,nb,rv,out,name,t,vol,pan,far,pitch){const R=AMB_SOUNDS[name];if(!R)return 0;
  let o=out;if(ctx.createStereoPanner){const p=ctx.createStereoPanner();p.pan.value=Math.max(-0.85,Math.min(0.85,pan||0));p.connect(out);o=p}
  const f=far===true?1:(typeof far==='number'?Math.max(0,Math.min(1,far)):0),R2=f>0?Object.assign({},R,{rev:(R.rev||0)+AMB_FAR.rev*f}):R;
  const lp=far===true?AMB_FAR.lp:(f>0.1?Math.round(AMB_DIST.lpNear*Math.pow(AMB_DIST.lpFar/AMB_DIST.lpNear,f)):0);
  return sfxBuildSound(ctx,nb,rv,o,R2,t,pitch||1,vol*(R.vol||1)*(far===true?AMB_FAR.vol:1),lp)-t}
// How loud a sound d px away is, heard up to `range` px: full close by, fading smoothly to nothing at the edge.
// Owner (Dec 13 23:27): volume should change smoothly with distance, not "full or nothing". Game engines use an inverse
// curve: full inside a small inner radius (ref), then falling off quickly at first and slowly after (Web Audio's
// "inverse" model, Unreal's/Unity's logarithmic one). Roblox's "inverse tapered" takes the lower of that and a curve
// that reaches silence at the max range; we do the same so a sound still ends cleanly at its range.
function ambFall(d,range,ref,roll){ref=(ref||AMB_DIST.ref)*ambT();roll=roll==null?AMB_DIST.roll:roll;if(d>=range)return 0;
  const inv=ref/(ref+roll*(Math.max(d,ref)-ref)),q=d/range,taper=1-q*q;return Math.min(inv,taper)}
// Where a sound sits left/right: the direction to it (not the raw distance), so something right beside you pans hard and
// something far off in the same direction still leans that way; ~equal-power panning by the StereoPanner.
function ambPan(dx,d){return dx/Math.max(d,AMB_DIST.ref*ambT())*AMB_DIST.pan}
// Where a spot or zone can come from in this area (pixel centres), cached per area. null = not placed.
// skip: tile boxes [[x0,y0,x1,y1],...] whose sources are left out (owner, Dec 14 16:49: the brook babbled from the Marsh
// pond, which is still water, not a creek).
function ambSources(A,at,skip){if(!A||!at||at==='far'||at==='room'||at.indexOf('mob:')===0||at.indexOf('crit:')===0)return null;A.ambSrc=A.ambSrc||{};
  const key=skip?at+'|'+JSON.stringify(skip):at;if(A.ambSrc[key])return A.ambSrc[key];
  const out=[];
  at.split(' ').forEach(part=>{const [kind,list]=part.split(':'),ks=(list||'').split(',');
    if(kind==='obj')(A.objs||[]).forEach(o=>{if(ks.indexOf(o.kind)>=0)out.push({x:(o.x+(o.w||1)/2)*ambT(),y:(o.y+(o.h||1)/2)*ambT(),o:o})});
    if(kind==='tile')for(let y=0;y<A.h;y++){const r=A.rows[y];for(let x=0;x<A.w;x++)if(ks.indexOf(r[x])>=0)out.push({x:x*T+ambT()/2,y:y*T+ambT()/2})}});
  const keep=skip?out.filter(p=>!skip.some(b=>{const tx=p.x/ambT(),ty=p.y/ambT();return tx>=b[0]&&tx<=b[2]+1&&ty>=b[1]&&ty<=b[3]+1})):out;
  return A.ambSrc[key]=keep}
// Owner (Dec 13 23:05): a sound needs something you can see making it, so placed sounds only come from sources on
// screen (a tile of slack at the edges); only a spot marked offscreen:1 (or 'far') may come from out of view.
function ambOnScreen(p){if(typeof camX==='undefined'||typeof VW==='undefined')return true;const m=ambT()*AMB_DIST.edge;
  return p.x>camX-m&&p.x<camX+VW+m&&p.y>camY-m&&p.y<camY+VH+m}
// Live monsters of the listed types ('mob:cskel,boss1'): bones rattle from a real skeleton, bats chitter from a real bat.
function ambMobs(at){if(typeof mobs==='undefined')return [];const ks=at.slice(4).split(',');return mobs.filter(m=>m&&!m.dead&&ks.indexOf(m.type)>=0)}
// Walls (owner, Dec 13 23:44): a wall between you and a sound muffles it and halves it, like occlusion in bigger games.
// Uses the spell line-of-sight check (sightClear, js/path.js). The source point is nudged a little toward you first so
// a sound sitting on its own wall tile (a bone wall, a brazier in a niche) isn't blocked by itself.
function ambBlocked(x,y,lx,ly){if(typeof sightClear!=='function')return false;const d=Math.hypot(lx-x,ly-y),n=ambT()*0.8;if(d<ambT()*1.5)return false;
  return !sightClear({x:x+(lx-x)/d*n,y:y+(ly-y)/d*n},{x:lx,y:ly})}
// One place for "where is this sound from you" (scenery, critters, monsters, other players all use it): volume by the
// distance curve, pan by direction, treble by distance, and walls.
function sndSpace(x,y,range,ref,roll){if(typeof player==='undefined')return {k:1,pan:0,lp:0};const dx=x-player.x,d=Math.hypot(dx,y-player.y);
  let k=ambFall(d,range,ref,roll),f=d/range,lp=f>0.1?Math.round(AMB_DIST.lpNear*Math.pow(AMB_DIST.lpFar/AMB_DIST.lpNear,Math.min(1,f))):0;
  if(k>0.01&&ambBlocked(x,y,player.x,player.y)){k*=AMB_DIST.wallVol;lp=Math.min(lp||AMB_DIST.lpNear,AMB_DIST.wallLp)}
  return {k:k,pan:ambPan(dx,d),lp:lp}}
// Critters of the listed kinds ('crit:moth'): the moths buzzing round a lantern hum from the lantern they circle.
// Dec 14: reads the area's own critters (A.crit); it used to read the old gate camp's list, so the moths never buzzed.
function ambCrits(at){const A=typeof curArea==='function'?curArea():null;if(!A||!A.crit)return [];const ks=at.slice(5).split(',');return A.crit.filter(c=>ks.indexOf(c.kind)>=0&&(c.kind!=='moth'||typeof mothLit!=='function'||mothLit(A,c))).map(c=>({x:c.hx,y:c.hy-6}))}
// How far a sound carries (owner, Dec 14): its reach level by sound name (AMB_TIER → AMB_REACH in js/data/ambience.js),
// else the range/ref/roll written on the spot, critter or loop itself. Tiles.
function ambReach(name,o){const t=typeof AMB_TIER!=='undefined'&&AMB_TIER[name];if(t&&AMB_REACH[t])return AMB_REACH[t];
  return {range:(o&&o.range)||12,ref:o&&o.ref,roll:o&&o.roll}}
function ambRR(a,d){return a?a[0]+(a[1]-a[0])*Math.random():d}
// Play one spot sound (with its burst) from where it comes from. Live game: from a real source within range of you.
// Soundboard (no map): from a random spot at a random distance.
function ambFire(S,A,lx,ly,t,vol){const ctx=actx,bus=ambBus(),RC=ambReach(S.s,S),R=RC.range*ambT();let x,y,far=false,from=null;
  if(S.at==='far'){far=true;x=lx+(Math.random()*2-1)*R;y=ly}
  else{const src=ambSources(A,S.at,S.skip);
    const live=A&&S.at.indexOf('mob:')===0?ambMobs(S.at).filter(m=>!S.rest||(m.state!=='chase'&&!(m.bc&&m.bc.ph))):A&&S.at.indexOf('crit:')===0?ambCrits(S.at):null;
    if(live||src){const near=(live||src).filter(p=>Math.abs(p.x-lx)<R&&Math.abs(p.y-ly)<R&&Math.hypot(p.x-lx,p.y-ly)<R&&(S.offscreen||ambOnScreen(p)));if(!near.length)return;
      const p=S.nearest?near.reduce((b,q)=>Math.hypot(q.x-lx,q.y-ly)<Math.hypot(b.x-lx,b.y-ly)?q:b):near[Math.floor(Math.random()*near.length)];x=p.x;y=p.y;from=p.o}
    else{const a=Math.random()*6.283,r=(S.at==='room'?ambRR([2,6]):ambRR([1,R/T*0.8]))*ambT();x=lx+Math.cos(a)*r;y=ly+Math.sin(a)*r}}
  const d=Math.hypot(x-lx,y-ly),k=far?1:ambFall(d,R,RC.ref,RC.roll);if(k<0.01)return;
  // Voice cap (like Unity's/Wwise's voice limits): with many sounds already ringing, skip the quiet far ones first.
  ambVoices=ambVoices.filter(e=>e>ctx.currentTime);if(ambVoices.length>=AMB_DIST.voices&&k<0.5)return;
  if(!far)far=d/R; // placed: muffle and echo grow smoothly with distance
  let kk=k;if(far!==true&&S.at!=='room'&&ambBlocked(x,y,lx,ly)){kk=k*AMB_DIST.wallVol;far=Math.max(far,0.85)} // behind a wall
  const pan=far===true?(x-lx)/(R*0.6):ambPan(x-lx,d),v=vol*(S.v?ambRR(S.v):ambRR(S.vol,1))*kk,n=S.burst?Math.round(ambRR(S.burst)):1,at=[];let tt=t;
  for(let i=0;i<n;i++){at.push(tt);const L=ambPlay(ctx,anoise,arev,bus,S.s,tt,v,pan,far,ambRR(S.pitch,1));ambVoices.push(tt+(L||0.5));tt+=ambRR(S.burstGap,0.3)}
  if(S.lead&&from&&from.kind==='bell_tower')bellToll(from,at,ctx.currentTime)} // the bell you hear is the bell you see swing (js/area.js)
// Start an area. key = the map name (AMBIENCE key). In the game this runs from ambTick when you change area; the
// soundboard calls it with a take.
function ambStart(key,take){ambStop();const A0=typeof AMBIENCE!=='undefined'&&AMBIENCE[key];if(!A0||!sfxOn())return;audioWake();if(!actx||actx.state!=='running'){ambNow={key:key,wait:1};return}
  const Tk=take?AMB_TAKES[take]:AMB_GAME,ctx=actx,t0=ctx.currentTime+0.05,vol=SFX_BASE*AMB_LEVEL,bus=ambBus(),
    map=take?null:(typeof curArea==='function'?curArea():null);
  const bed=A0.bed&&Tk.bed>0&&AMB_BEDS[A0.bed]?ambBedBuild(ctx,anoise,AMB_BEDS[A0.bed],bus,t0,vol*Tk.bed*(A0.bedVol||1)):null;
  const loops=(A0.loops||[]).filter(Z=>Tk.loops!==0||Z.keep).map(Z=>{const src=ambSources(map,Z.at);if(!AMB_BEDS[Z.bed]||(map&&!(src&&src.length)))return null;
    const pan=ctx.createStereoPanner?ctx.createStereoPanner():null,g=ctx.createGain();g.gain.value=take?0.35:0.0001;if(pan){g.connect(pan);pan.connect(bus)}else g.connect(bus);
    return {Z:Z,src:src,g:g,pan:pan,b:ambBedBuild(ctx,anoise,AMB_BEDS[Z.bed],g,t0,vol*(Z.vol||1),0.5)}}).filter(Boolean);
  ambNow={key:key,A0:A0,map:map,take:take,Tk:Tk,bed:bed,loops:loops,next:{},vol:vol*(A0.spotVol||1),t:0};
  if(take)ambNow.timer=setInterval(()=>ambStep(0,0),250)}
function ambStop(){if(!ambNow)return;if(ambNow.timer)clearInterval(ambNow.timer);if(actx){const n=actx.currentTime;ambBedStop(ambNow.bed,n);(ambNow.loops||[]).forEach(L=>ambBedStop(L.b,n))}ambNow=null}
// One step (every 0.25 s): keep the drift scheduled, set each zone's level from how close you are, fire spots that are due.
function ambStep(lx,ly){const N=ambNow;if(!N||N.wait||!actx)return;const ctx=actx,now=ctx.currentTime,ahead=now+3;
  if(ambBusN)ambBusN.gain.setTargetAtTime(ambVolume(),now,0.1);
  if(N.bed&&N.bed.until<ahead)ambBedDrift(N.bed,Math.max(N.bed.until,now),ahead+2);
  N.loops.forEach(L=>{if(L.b.until<ahead)ambBedDrift(L.b,Math.max(L.b.until,now),ahead+2);if(!L.src)return;
    const RC=ambReach(L.Z.bed,L.Z.range?L.Z:{range:6}),R=RC.range*ambT();let bd=1e9,bx=0;L.src.forEach(p=>{if(Math.abs(p.x-lx)>R||Math.abs(p.y-ly)>R)return;const d=Math.hypot(p.x-lx,p.y-ly);if(d<bd){bd=d;bx=p.x-lx}});
    L.g.gain.setTargetAtTime(Math.max(0.0001,ambFall(bd,R,RC.ref,RC.roll)),now,0.4);if(L.pan)L.pan.pan.setTargetAtTime(Math.max(-0.7,Math.min(0.7,bx/(R*0.8))),now,0.4)});
  const spots=N.A0.spots||[];spots.forEach((S,i)=>{if(S.lively&&!N.Tk.lively)return;const ev=S.every.map(x=>x/N.Tk.rate);
    if(N.next[i]==null)N.next[i]=now+ev[0]*Math.random()+(S.first||0);
    const at=now+(S.lead||0); // lead: booked this early, so what makes the sound can start moving first; it's heard when it was due
    if(at>=N.next[i]){N.next[i]=at+ambRR(ev);ambFire(S,N.map,lx,ly,at+0.02,N.vol)}})}
// Called every game tick from js/update.js: follows the area you're in and where you stand.
function ambTick(dt){if(!sfxOn()||ambVolume()<=0){if(ambNow&&!ambNow.take)ambStop();return}
  const key=typeof AREA_OF!=='undefined'?AREA_OF[zoneId]:null;
  if(!ambNow||ambNow.take||ambNow.key!==key||(ambNow.wait&&actx&&actx.state==='running')){if(ambNow&&ambNow.take)return;if(key&&AMBIENCE[key])ambStart(key);else ambStop()}
  ambFolk();ambSteps(dt);ambClock+=dt;if(ambClock<0.25)return;ambClock=0;if(typeof player!=='undefined')ambStep(player.x,player.y)}
// Footsteps on something that sounds (AMBIENCE[area].steps; the boar cave's straw, Dec 24): anyone moving across one of
// its objects (you, other players, monsters) makes its sound under their feet, one per step (`every` s while moving),
// heard only up close (range tiles). Its own sound, from where they stand, so every rustle is a foot you see.
const ambStepW=new WeakMap();
function ambSteps(dt){const N=ambNow,St=N&&!N.take&&N.A0&&N.A0.steps;if(!St||!N.map||!actx||actx.state!=='running'||typeof player==='undefined')return;
  const B=N.stepBox||(N.stepBox=(ambSources(N.map,St.at)||[]).map(p=>{const o=p.o,t=ambT(),k=(St.pad||0)*t;return [o.x*t-k,o.y*t-k,(o.x+(o.w||1))*t+k,(o.y+(o.h||1))*t+k]}));if(!B.length)return;
  const who=[player].concat(typeof mobs!=='undefined'?mobs.filter(m=>m&&!m.dead):[],typeof peersHere==='function'&&typeof net!=='undefined'&&net.state==='on'?peersHere():[]);
  // a step = really walking: `stride` px from where the last one sounded (a shove or a sway in place never counts)
  who.forEach(w=>{let L=ambStepW.get(w);if(!L){L={x:w.x,y:w.y,t:0};ambStepW.set(w,L)}L.t-=dt;if(Math.hypot(w.x-L.x,w.y-L.y)<(St.stride||5)){return}
    const on=B.some(b=>w.x>=b[0]&&w.x<=b[2]&&w.y>=b[1]&&w.y<=b[3]);if(!on||L.t>0){if(!on){L.x=w.x;L.y=w.y}return}L.x=w.x;L.y=w.y;L.t=St.every;
    const R=St.range*ambT(),d=Math.hypot(w.x-player.x,w.y-player.y),k=ambFall(d,R,St.ref,St.roll);if(k<0.01)return;
    ambPlay(actx,anoise,arev,ambBus(),St.s,actx.currentTime+0.01,SFX_BASE*AMB_LEVEL*k*ambRR(St.vol,1),ambPan(w.x-player.x,d),d/R,ambRR(St.pitch,1))})}
// Townsfolk sounds on the frame they happen (AMB_FOLK): each tick, see which event times their idle loop passed since the
// last tick (the same clock drawFolk uses), and play those from where they stand.
function ambFolk(){if(typeof AMB_FOLK==='undefined'||typeof curArea!=='function'||!actx||actx.state!=='running')return;const A=curArea();if(!A||!A.folk)return;
  A.folk.forEach(e=>{const ev=AMB_FOLK[e.folk],d=TOWNSFOLK[e.folk];if(!ev||!d)return;
    if(!d.total)d.total=d.seq.reduce((a,b)=>a+b[1],0);const t=((time+e.ph*7)*1000)%d.total,last=e.ambT;e.ambT=t;if(last==null)return;
    ev.forEach(E=>{const hit=last<=t?(E.at>last&&E.at<=t):(E.at>last||E.at<=t);if(!hit||(E.p&&Math.random()>E.p))return;
      const RC=ambReach(E.s,E),R=RC.range*ambT(),dd=Math.hypot(e.x-player.x,e.y-player.y),k=ambFall(dd,R,RC.ref,RC.roll);if(k<0.01)return;
      ambPlay(actx,anoise,arev,ambBus(),E.s,actx.currentTime+0.01,SFX_BASE*AMB_LEVEL*k*(E.vol||1),ambPan(e.x-player.x,dd),dd/R,0.97+Math.random()*0.06)})})}
// A critter did something (js/world.js): play its sound from where it is. Crows taking off together each caw a moment
// apart (a murder of crows), capped so a big flock doesn't become noise.
const ambCritLast={};
function ambCritter(kind,x,y){const C=AMB_CRITTER[kind];if(!C||!sfxOn()||!actx||actx.state!=='running'||typeof player==='undefined')return;
  if(ambBus())ambBusN.gain.value=ambVolume();
  const now=actx.currentTime,L=ambCritLast[kind]=(ambCritLast[kind]||[]).filter(t=>now-t<(C.win||1));if(L.length>=(C.max||2))return;L.push(now);
  const RC=ambReach(C.s[0],C),R=RC.range*ambT(),d=Math.hypot(x-player.x,y-player.y),k=ambFall(d,R,RC.ref,RC.roll);if(k<0.01)return;
  const W=ambBlocked(x,y,player.x,player.y),t=now+0.02+ambRR(C.delay,0),pan=ambPan(x-player.x,d),v=SFX_BASE*AMB_LEVEL*k*(W?AMB_DIST.wallVol:1),far=W?Math.max(0.85,d/R):d/R;
  C.s.forEach((n,i)=>{if(C.p&&Math.random()>C.p[i])return;ambPlay(actx,anoise,arev,ambBus(),n,t+(C.at?C.at[i]:0),v*ambRR(C.vol,1),pan,far,ambRR(C.pitch,1))})}
// One spot sound on its own (soundboard buttons).
function ambOne(name,far){if(!sfxOn())return;audioWake();if(!actx)return;ambPlay(actx,anoise,arev,ambBus(),name,actx.currentTime+0.02,SFX_BASE*AMB_LEVEL*AMB_SOLO,0,far)}
// Offline render of T s of an area in a take, for measuring levels without listening (tools/amb_measure.py). Spots come
// from random spots at random distances (no map), zones at a middle level.
function ambRender(ctx,area,take,T){const A=AMBIENCE[area],Tk=AMB_TAKES[take],b=sfxBuild(ctx),vol=SFX_BASE*AMB_LEVEL;
  if(A.bed&&Tk.bed>0){const bed=ambBedBuild(ctx,b.nb,AMB_BEDS[A.bed],b.m,0,vol*Tk.bed*(A.bedVol||1));ambBedDrift(bed,0,T)}
  (A.loops||[]).forEach(Z=>{if(!AMB_BEDS[Z.bed])return;const g=ctx.createGain();g.gain.value=0.35;g.connect(b.m);ambBedDrift(ambBedBuild(ctx,b.nb,AMB_BEDS[Z.bed],g,0,vol*(Z.vol||1),0.5),0,T)});
  ambPlan(A,take,0,T,{}).forEach(p=>ambPlay(ctx,b.nb,b.rv,b.m,p.S.s,p.t,vol*(A.spotVol||1)*ambRR(p.S.vol,1)*(p.S.at==='far'?1:0.55),Math.random()*1.4-0.7,p.S.at==='far'||Math.random()<0.3,ambRR(p.S.pitch,1)))}
// Plan the spots of a stretch (measuring tool): each fires every `every` [min, max] s divided by the take's rate.
function ambPlan(A,take,t0,t1,next){const Tk=AMB_TAKES[take],out=[];(A.spots||[]).forEach((S,i)=>{
  if(S.lively&&!Tk.lively)return;const ev=S.every.map(x=>x/Tk.rate);let t=next[i]!=null?next[i]:t0+ev[0]*Math.random()+(S.first||0);
  while(t<t1){const n=S.burst?Math.round(ambRR(S.burst)):1;let tt=t;for(let k=0;k<n;k++){out.push({t:tt,S:S});tt+=ambRR(S.burstGap,0.3)}t+=ambRR(ev)}
  next[i]=t});return out}

// A monster's idle animation makes its sound on the frame it happens (owner, Dec 14: the Skeleton King's head pops off with
// a bony clack). js/render.js calls this from mobIdleFrame with the time t into the idle loop; AMB_IDLE (by picture) gives
// the moments. Only while the idle is really showing: if it stopped (the monster moved) the clock starts over quietly.
function ambIdle(m,t){if(m.kh)return; // the King has torn his head off: his idle head pop isn't showing, so it makes no sound
  if(typeof AMB_IDLE==='undefined'||!actx||actx.state!=='running'||!sfxOn()||typeof player==='undefined')return;const ev=AMB_IDLE[m.def.img];if(!ev)return;
  const last=m._idT,was=m._idC;m._idT=t;m._idC=time;if(last==null||time-was>0.25)return;
  ev.forEach(E=>{const hit=last<=t?(E.at>last&&E.at<=t):(E.at>last||E.at<=t);if(!hit)return;
    const RC=ambReach(E.s,E),R=RC.range*ambT(),d=Math.hypot(m.x-player.x,m.y-player.y),k=ambFall(d,R,RC.ref,RC.roll);if(k<0.01)return;const W=ambBlocked(m.x,m.y,player.x,player.y);
    ambPlay(actx,anoise,arev,ambBus(),E.s,actx.currentTime+0.01,SFX_BASE*AMB_LEVEL*k*(E.vol||1)*(W?AMB_DIST.wallVol:1),ambPan(m.x-player.x,d),W?Math.max(0.85,d/R):d/R,0.96+Math.random()*0.08)})}
