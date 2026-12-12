// Ambience engine (Zone 1 sound step 3, Dec 11 soundboard): each area's quiet background. Not loaded by the game yet:
// only the Sound showcase loads it until the owner picks a take. Needs js/audio.js (sfxBuild, sfxBuildSound) and
// js/data/ambience.js (AMB_BEDS, AMB_SOUNDS, AMBIENCE, AMB_TAKES).
// Two parts, after docs/research/sound-design.md (OSRS area sounds, Minecraft's silence):
// 1. the bed: a very quiet, never-ending layer (wind in the open, a damp hum underground). Looped noise or tones through
//    filters, with the level and filter drifting slowly at random ("gusts") so it never sounds like a stuck loop.
// 2. spots: short one-off sounds (a bird, a drip, a far bell) that fire now and then at random times, at random spots
//    left and right, sometimes far away (quieter, duller, more echo). Their recipes use the same layer format as SOUNDS.
// Uses Math.random only (never the game's rng()), so the sim never changes.
let ambNow=null;
// Drift a parameter to random values between lo and hi, one step every `step` s (±40%), from t0 to t1, smoothly.
function ambDrift(p,lo,hi,step,t0,t1,from){let t=t0,v=from!=null?from:lo+(hi-lo)*Math.random();p.setValueAtTime(v,t0);
  while(t<t1){t+=step*(0.6+Math.random()*0.8);v=lo+(hi-lo)*Math.random();p.linearRampToValueAtTime(v,t)}return v}
// Build a bed into `out` from t0 to t1 (for live play the drift is scheduled ahead in chunks by ambTick; offline it's
// all scheduled at once). Bed layer fields: wave ('noise' or an oscillator type), f0 (Hz, tones), detune, hp/bp/lp, q,
// vol, gust [lo, hi, step s] (level drifts between lo and hi times vol), sweep [lo Hz, hi Hz, step s] (the band/low-pass
// filter drifts: wind rising and falling), trem [rate, depth] (a steady flutter, e.g. leaves).
function ambBedBuild(ctx,nb,bed,out,t0,vol){const bus=ctx.createGain();bus.gain.setValueAtTime(0.0001,t0);bus.gain.exponentialRampToValueAtTime(1,t0+2);bus.connect(out);
  const parts=[];
  bed.layers.forEach(L=>{let s;if(L.wave==='noise'){s=ctx.createBufferSource();s.buffer=nb;s.loop=true;s.start(t0,Math.random()*0.9)}
    else{s=ctx.createOscillator();s.type=L.wave;s.frequency.value=L.f0;if(L.detune)s.detune.value=L.detune;s.start(t0)}
    let node=s,sw=null;const filt=(type,f,q)=>{const b=ctx.createBiquadFilter();b.type=type;b.frequency.value=f;if(q)b.Q.value=q;node.connect(b);node=b;return b};
    if(L.hp)filt('highpass',L.hp);if(L.bp)sw=filt('bandpass',L.bp,L.q||1);if(L.lp){const b=filt('lowpass',L.lp,L.bp?0:L.q);if(!sw)sw=b}
    if(L.trem){const tg=ctx.createGain(),[r,dp]=L.trem;tg.gain.value=1-dp/2;const o=ctx.createOscillator();o.frequency.value=r;const og=ctx.createGain();og.gain.value=dp/2;o.connect(og);og.connect(tg.gain);o.start(t0);node.connect(tg);node=tg;parts.push({stop:t=>o.stop(t)})}
    const g=ctx.createGain();g.gain.value=L.vol*vol;node.connect(g);g.connect(bus);
    parts.push({src:s,g:g,L:L,sw:sw,vol:L.vol*vol,gv:null,sv:null,stop:t=>s.stop(t)})});
  return {bus:bus,parts:parts}}
// Schedule each layer's gusts and sweeps from t0 to t1.
function ambBedDrift(b,t0,t1){b.parts.forEach(P=>{const L=P.L;if(!L)return;
  if(L.gust)P.gv=ambDrift(P.g.gain,L.gust[0]*P.vol,L.gust[1]*P.vol,L.gust[2],t0,t1,P.gv);
  if(L.sweep&&P.sw)P.sv=ambDrift(P.sw.frequency,L.sweep[0],L.sweep[1],L.sweep[2],t0,t1,P.sv)})}
// One spot sound: its recipe from AMB_SOUNDS, a random pitch and level inside the spot's range, a random side, and
// sometimes far away. Returns the length it rings (s).
function ambSpot(ctx,nb,rv,master,S,t,vol,far){const R=AMB_SOUNDS[S.s];if(!R)return 0;const rr=(a,d)=>a?a[0]+(a[1]-a[0])*Math.random():d;
  const pan=ctx.createStereoPanner?ctx.createStereoPanner():null,v=vol*(R.vol||1)*rr(S.vol,1)*(far?AMB_FAR.vol:1);
  let out=master;if(pan){pan.pan.value=(Math.random()*2-1)*(S.pan!=null?S.pan:0.7);pan.connect(master);out=pan}
  const R2=far?Object.assign({},R,{rev:(R.rev||0)+AMB_FAR.rev}):R;
  const end=sfxBuildSound(ctx,nb,rv,out,R2,t,rr(S.pitch,1),v,far?AMB_FAR.lp:0);return end-t}
// Plan the spots for one stretch: each spot fires every `every` [min, max] s (divided by the take's rate), optionally in a
// little burst (`burst` [min, max] plays, `burstGap` [min, max] s apart: a bird's two chirps, drips in a row).
function ambPlan(A,take,t0,t1,next){const T=AMB_TAKES[take],out=[];(A.spots||[]).forEach((S,i)=>{
  if(S.lively&&!T.lively)return;const ev=S.every.map(x=>x/T.rate);
  let t=next[i]!=null?next[i]:t0+ev[0]*Math.random()+ (S.first||0);
  while(t<t1){const far=Math.random()<(S.far||0),n=S.burst?Math.round(S.burst[0]+(S.burst[1]-S.burst[0])*Math.random()):1;
    let tt=t;for(let k=0;k<n;k++){out.push({t:tt,S:S,far:far});tt+=S.burstGap?S.burstGap[0]+(S.burstGap[1]-S.burstGap[0])*Math.random():0.3}
    t+=ev[0]+(ev[1]-ev[0])*Math.random()}
  next[i]=t});return out}
// Live: start an area's ambience with a take ('a' sparse, 'b' bed + spots, 'c' lively). Replaces whatever was playing.
function ambStart(area,take){ambStop();const A=typeof AMBIENCE!=='undefined'&&AMBIENCE[area];if(!A||!sfxOn())return;audioWake();if(!actx)return;
  const T=AMB_TAKES[take||'b'],ctx=actx,t0=ctx.currentTime+0.05,vol=SFX_BASE*(typeof sfxVol==='function'?sfxVol('amb'):1)*AMB_LEVEL;
  const bus=ctx.createGain();bus.connect(amaster);
  const bed=A.bed&&T.bed>0&&AMB_BEDS[A.bed]?ambBedBuild(ctx,anoise,AMB_BEDS[A.bed],bus,t0,vol*T.bed*(A.bedVol||1)):null;
  ambNow={area:area,take:take,bus:bus,bed:bed,next:{},until:t0,timer:null,vol:vol};
  const tick=()=>{if(!ambNow)return;const now=ctx.currentTime,t1=now+3;if(t1<=ambNow.until)return;
    if(ambNow.bed)ambBedDrift(ambNow.bed,ambNow.until,t1);
    ambPlan(A,take||'b',ambNow.until,t1,ambNow.next).forEach(p=>ambSpot(ctx,anoise,arev,bus,p.S,Math.max(p.t,now+0.01),vol*(A.spotVol||1),p.far));
    ambNow.until=t1};
  tick();ambNow.timer=setInterval(tick,1000)}
function ambStop(){if(!ambNow)return;clearInterval(ambNow.timer);const n=actx.currentTime,b=ambNow.bus;b.gain.setValueAtTime(b.gain.value,n);b.gain.linearRampToValueAtTime(0,n+0.6);
  const bed=ambNow.bed;if(bed)bed.parts.forEach(P=>{try{P.stop(n+0.7)}catch(e){}});setTimeout(()=>{try{b.disconnect()}catch(e){}},900);ambNow=null}
// One spot sound on its own (soundboard buttons).
function ambOne(name,far){if(!sfxOn())return;audioWake();if(!actx)return;ambSpot(actx,anoise,arev,amaster,{s:name},actx.currentTime+0.02,SFX_BASE*AMB_LEVEL*AMB_SOLO,far)}
// Offline render of T s of an area in a take, for measuring levels without listening (tools/amb_measure.py).
function ambRender(ctx,area,take,T){const A=AMBIENCE[area],Tk=AMB_TAKES[take],b=sfxBuild(ctx),vol=SFX_BASE*AMB_LEVEL;
  if(A.bed&&Tk.bed>0){const bed=ambBedBuild(ctx,b.nb,AMB_BEDS[A.bed],b.m,0,vol*Tk.bed*(A.bedVol||1));ambBedDrift(bed,0,T)}
  ambPlan(A,take,0,T,{}).forEach(p=>ambSpot(ctx,b.nb,b.rv,b.m,p.S,p.t,vol*(A.spotVol||1),p.far))}
