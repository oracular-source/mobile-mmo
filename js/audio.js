// Sound engine: plays the recipes in js/data/sounds.js with Web Audio (made in code, no files). Never touches game rules or rng().
// Phones only allow sound after a tap, so the engine wakes on the first tap. Sound is extra information: every sound
// here also has something you can see (numbers, flashes, log lines). Uses Math.random for the small wobble so the
// game's seeded random rolls (and the sim) stay exactly the same.
// v0.257 (owner: v0.256 "sounds like Pong"): noise-led layers, material "modes" (ringing filters), soft distortion,
// a shared short room echo (reverb) and a compressor, after docs/research/sound-design.md (synth section).
let actx=null,amaster=null,anoise=null,arev=null,aboost=null;
const sfxLive={},sfxLast={};let sfxTotal=0;
const sfxCurves={};
function sfxOn(){const s=typeof settings!=='undefined'?settings:null;return !(s&&s.sound===false)&&!(typeof simState!=='undefined'&&simState.busy)}
// Each kind of sound has its own volume slider (v0.287): 'mob' = monsters (their voices and their hits on you), 'other' = other
// players, 'talk' = townsfolk's voices (MASTER1), everything else = your sounds.
function sfxVol(cat){return mixVol(cat==='mob'?'mobVol':cat==='other'?'othVol':cat==='talk'?'talkVol':'sfxVol')} // the mix table (SNDMIX1, js/data/music.js)
// The Master volume slider (MASTER1): turns the live boost itself, so ambience and every kind move together. 70 (where every
// slider starts) = SFX_MASTER exactly; 100 = a bit over it.
function sfxBoost(){const s=typeof settings!=='undefined'?settings:null;return SFX_MASTER*(s&&typeof s.allVol==='number'?s.allVol:70)/70}
function sfxBoostSet(){if(aboost)aboost.gain.setTargetAtTime(sfxBoost(),actx.currentTime,0.03)}
function sfxBuild(ctx){
  // master: everything → compressor (keeps stacked hits from clipping) → speakers
  const comp=ctx.createDynamicsCompressor();comp.threshold.value=-18;comp.ratio.value=4;comp.attack.value=0.003;comp.release.value=0.12;
  // live only (owner, Dec 13: too quiet): compressor → boost (SFX_MASTER) → limiter so peaks never clip → speakers.
  // The offline measuring tools skip it, so their numbers stay comparable with older rounds.
  if(ctx instanceof (window.AudioContext||window.webkitAudioContext)&&typeof SFX_MASTER!=='undefined'){const up=aboost=ctx.createGain();up.gain.value=sfxBoost();
    const lim=ctx.createDynamicsCompressor();lim.threshold.value=-2;lim.knee.value=0;lim.ratio.value=20;lim.attack.value=0.001;lim.release.value=0.08;
    comp.connect(up);up.connect(lim);lim.connect(ctx.destination)}else comp.connect(ctx.destination);
  const m=ctx.createGain();
  // crunch path (v0.300): m → dry → compressor, and m → crusher → wet → compressor; off = all dry. Live contexts only
  // (the offline measuring tool stays clean).
  if(ctx instanceof (window.AudioContext||window.webkitAudioContext)&&ctx.audioWorklet&&typeof CRUNCH!=='undefined'){
    const dry=ctx.createGain(),wet=ctx.createGain();wet.gain.value=0;m.connect(dry);dry.connect(comp);wet.connect(comp);
    acrunch={dry:dry,wet:wet,node:null};
    ctx.audioWorklet.addModule(URL.createObjectURL(new Blob([CRUNCH_SRC],{type:'application/javascript'}))).then(()=>{
      const n=new AudioWorkletNode(ctx,'crunch');m.connect(n);n.connect(wet);acrunch.node=n;sfxCrunch(SFX_CRUNCH)}).catch(()=>{acrunch=null;dry.gain.value=1})}
  else m.connect(comp);
  // one second of white noise, reused by every noise layer (started at a random spot)
  const nb=ctx.createBuffer(1,ctx.sampleRate,ctx.sampleRate),d=nb.getChannelData(0);for(let i=0;i<d.length;i++)d[i]=Math.random()*2-1;
  // the same noise every time (a fixed-seed sequence, not the game's dice): layers with `fix` read from here, so a click
  // strikes identically on every play and every device (v0.280)
  const ck=ctx.createBuffer(1,ctx.sampleRate,ctx.sampleRate),cd=ck.getChannelData(0);let q=12345;for(let i=0;i<cd.length;i++){q=(q*1103515245+12345)&0x7fffffff;cd[i]=q/0x3fffffff-1}nb.ck=ck;
  // room echo: a made-up "impulse" of fading stereo noise, darkened, at a low level (SFX_ROOM)
  const len=Math.round(ctx.sampleRate*SFX_ROOM.len),ib=ctx.createBuffer(2,len,ctx.sampleRate);
  for(let c=0;c<2;c++){const b=ib.getChannelData(c);for(let i=0;i<len;i++){const t=i/len;b[i]=(Math.random()*2-1)*Math.exp(-6.9*t)*Math.min(1,i/(ctx.sampleRate*0.005))}}
  const conv=ctx.createConvolver();conv.buffer=ib;const dark=ctx.createBiquadFilter();dark.type='lowpass';dark.frequency.value=SFX_ROOM.lp;
  const rv=ctx.createGain();rv.connect(conv);conv.connect(dark);dark.connect(m);
  return {m:m,nb:nb,rv:rv};
}
function audioWake(){
  if(!actx){const AC=window.AudioContext||window.webkitAudioContext;if(!AC)return;actx=new AC();const b=sfxBuild(actx);amaster=b.m;anoise=b.nb;arev=b.rv}
  if(actx.state==='suspended')actx.resume();
}
function sfxCurve(drive){const k=drive.toFixed(1);if(sfxCurves[k])return sfxCurves[k];const n=1024,c=new Float32Array(n);
  for(let i=0;i<n;i++){const x=i/(n-1)*2-1;c[i]=Math.tanh(x*drive)/Math.tanh(drive)}return sfxCurves[k]=c}
// Build one layer starting at t0, scaled by pitch and vol, into node `out`. Returns its end time.
// Layer: wave (noise, impulse = a tiny noise strike, or an oscillator type), f0→f1 pitch drop over `drop` s, dur, att,
// vol, hp/bp/lp filters (optional sweep to hp1/bp1/lp1 over fdur, q), drive = soft distortion, modes = ringing
// filters [freq, Q, decay s, gain] that the source strikes (the "material": steel, wood, bone). fix: read a fixed noise
// sequence from this spot (s) instead of random noise, so a tiny impulse strikes the same every time (v0.280: a random 2 ms of
// noise made click sounds swing up to ~15 dB from play to play).
function sfxLayer(ctx,nb,L,t0,pitch,vol,out){
  const dur=L.dur||(L.hit||0.003)+0.002,t1=t0+(L.att||0)+dur,isN=L.wave==='noise'||L.wave==='impulse';
  let s;if(isN){s=ctx.createBufferSource();s.buffer=L.fix!=null&&nb.ck?nb.ck:nb;s.loop=true;s.start(t0,L.fix!=null?L.fix:Math.random()*0.9)}
  else{s=ctx.createOscillator();s.type=L.wave;s.frequency.setValueAtTime(L.f0*pitch,t0);if(L.f1)s.frequency.exponentialRampToValueAtTime(Math.max(20,L.f1*pitch),t0+(L.drop||dur));if(L.detune)s.detune.value=L.detune;s.start(t0)}
  const env=(g,peak,att,dec)=>{g.gain.setValueAtTime(0.0001,t0);g.gain.exponentialRampToValueAtTime(Math.max(0.0002,peak),t0+att);g.gain.exponentialRampToValueAtTime(0.0001,t0+att+dec)};
  let node=s;
  if(L.wave==='impulse'){const e=ctx.createGain();env(e,1,0.0005,L.hit||0.003);node.connect(e);node=e}
  const filt=(type,f,f1,q)=>{const b=ctx.createBiquadFilter();b.type=type;b.frequency.setValueAtTime(f*pitch,t0);
    if(f1)b.frequency.exponentialRampToValueAtTime(f1*pitch,t0+(L.fdur||dur));if(q)b.Q.value=q;node.connect(b);node=b};
  if(L.hp)filt('highpass',L.hp,L.hp1,L.q);if(L.bp)filt('bandpass',L.bp,L.bp1,L.q||1);if(L.lp)filt('lowpass',L.lp,L.lp1,L.q);
  if(L.drive){const w=ctx.createWaveShaper();w.curve=sfxCurve(L.drive);node.connect(w);node=w}
  // trem [rate Hz, depth 0–1]: the level flutters (a growl's roughness, a rattle's shake). vib [rate Hz, cents]: the pitch
  // wobbles (a whimper, a squeal). Both are slow helper oscillators, added for monster voices (v0.268).
  if(L.trem){const t=ctx.createGain(),[r,dp]=L.trem;t.gain.value=1-dp/2;const o=ctx.createOscillator();o.frequency.value=r;const og=ctx.createGain();og.gain.value=dp/2;
    o.connect(og);og.connect(t.gain);o.start(t0);o.stop(t1+0.05);node.connect(t);node=t}
  if(L.vib&&!isN){const o=ctx.createOscillator();o.frequency.value=L.vib[0];const og=ctx.createGain();og.gain.value=L.vib[1];o.connect(og);og.connect(s.detune);o.start(t0);o.stop(t1+0.05)}
  let end=t1;
  if(L.modes){L.modes.forEach(([f,q,dec,gn])=>{const b=ctx.createBiquadFilter();b.type='bandpass';b.frequency.value=f*pitch;b.Q.value=q;
      const g=ctx.createGain();env(g,gn*vol*q*SFX_MODE,0.001,dec);node.connect(b);b.connect(g);g.connect(out);end=Math.max(end,t0+dec);
      // ring: a real held tone at the mode's pitch that fades over its decay (filters alone only ring a few ms).
      // Two modes a few Hz apart beat against each other: the "back and forth" shimmer (owner, v0.260).
      if(L.ring){const o=ctx.createOscillator();o.type='sine';o.frequency.value=f*pitch;const rg=ctx.createGain();env(rg,gn*vol*L.ring,0.002,dec);o.connect(rg);rg.connect(out);o.start(t0);o.stop(t0+dec+0.05)}})}
  else{const g=ctx.createGain();env(g,L.vol*vol,L.att||0.002,dur);node.connect(g);g.connect(out)}
  s.stop(end+0.05);return end;
}
// Build a whole sound (all its layers) at time `now`. Also used by the showcase to check levels offline.
function sfxBuildSound(ctx,nb,rv,master,R,now,pitch,vol,muffle,fade){
  let out=master;if(muffle){out=ctx.createBiquadFilter();out.type='lowpass';out.frequency.value=muffle;out.connect(master)}
  const bus=ctx.createGain();bus.connect(out);
  // fade (s): the whole sound eases in instead of striking at once (Dec 6: a spell's release landing softly after its hum)
  if(fade){bus.gain.setValueAtTime(0,now);bus.gain.linearRampToValueAtTime(1,now+fade)}
  if(R.rev&&rv){const s=ctx.createGain();s.gain.value=R.rev;bus.connect(s);s.connect(rv)}
  if(R.echo){const dl=ctx.createDelay(1);dl.delayTime.value=R.echo[0];const fb=ctx.createGain();fb.gain.value=R.echo[1];const wet=ctx.createGain();wet.gain.value=R.echo[2];
    bus.connect(dl);dl.connect(fb);fb.connect(dl);dl.connect(wet);wet.connect(out)}
  let end=now;R.layers.forEach(L=>{end=Math.max(end,sfxLayer(ctx,nb,L,now+(L.at||0),pitch*(L.p||1),vol,bus))});return end;
}
// Play a sound by name. o (optional): {pitch, vol, other: another player's sound (quiet + muffled), fade: s to ease in}.
function sfx(name,o){
  o=o||{};const R=SOUNDS[name];if(!R||!sfxOn())return;audioWake();if(!actx||actx.state!=='running')return;
  const now=actx.currentTime;
  if(R.cd&&now-(sfxLast[name]||-9)<R.cd)return;              // never spam (the "can't do that" sound)
  if(now-(sfxLast[name]||-9)<(R.gap||0))return;               // a burst of the same sound in one moment plays once
  if((sfxLive[name]||0)>=(R.max||3)||sfxTotal>=SFX_LIMIT)return; // too many at once: drop it, don't queue it
  // Placed sounds (o.x, o.y: a monster, another player): the same distance curve, panning, treble and walls as the
  // scenery (sndSpace, js/ambience.js; owner Dec 13 23:44: one system for everything).
  let master=amaster,muffle=o.other&&o.x==null?OTHERS.lp:0,posK=1;
  if(o.x!=null&&typeof sndSpace==='function'){const P=sndSpace(o.x,o.y,o.range||12*16,o.ref,o.roll);if(P.k<0.01)return;posK=P.k;muffle=P.lp;
    if(actx.createStereoPanner&&P.pan){const pn=actx.createStereoPanner();pn.pan.value=Math.max(-0.85,Math.min(0.85,P.pan));pn.connect(amaster);master=pn}}
  sfxLast[name]=now;
  let pitch=(o.pitch||1)*(1+(Math.random()*2-1)*(R.jit||0));
  const vol=SFX_BASE*sfxVol(o.other?'other':o.cat)*(R.vol||1)*(o.vol||1)*(o.other?OTHERS.vol:1)*posK*(1+(Math.random()*2-1)*0.1);
  const end=sfxBuildSound(actx,anoise,arev,master,R,now,pitch,vol,muffle,o.fade);
  sfxLive[name]=(sfxLive[name]||0)+1;sfxTotal++;
  setTimeout(()=>{sfxLive[name]--;sfxTotal--},(end-now)*1000+60);
}
// Your hit: the sound follows what you hit with (blade, blunt, fist); crits are heavier. Anything unknown sounds like a
// blade. (Hits that climbed a scale were tried and dropped, owner v0.265.)
function sfxHit(crit,w){const k=w==='blunt'||w==='fist'?w:'blade';sfx((crit?'crit_':'hit_')+k)}
// Was this hit a weapon swing that just went off (not a spell)? player.swing is the weapon move (js/anim.js).
function sfxMelee(){const s=typeof player!=='undefined'&&player.swing;return !!(s&&s.wk&&time-s.t0<0.6)}
// What you hit with, from the weapon move's kind (js/anim.js swingKind): fists punch; staffs, scepters, crooks, maces are blunt.
function sfxWeaponKind(){const k=player.swing&&player.swing.wk;return k==='fist'||k==='stone'?'fist':/^(staff|scepter|crook|mace)$/.test(k)?'blunt':'blade'}
// Another player's sound near you: faint and muffled, silent beyond OTHERS.range (owner, Nov 29: "faint when close").
function sfxOther(name,x,y){if(typeof player==='undefined')return;sfx(name,{other:true,x:x,y:y,range:OTHERS.range})}
// A monster's voice (v0.268): what = 'notice' (it spots you and comes at you), 'attack' (v0.280: its hit lands on you) or 'die'. MOB_SFX (js/data/sounds.js) gives
// its family and a pitch (bigger = lower). Families without a sound yet stay silent. Noticing is heard even off-screen
// (owner: you should hear the wolf before you see it), just a little quieter far away.
function sfxMob(m,what){const f=typeof MOB_SFX!=='undefined'&&MOB_SFX[m.type];if(!f||typeof player==='undefined')return;
  const R=SOUNDS[what+'_'+f.fam];if(!R)return;
  // Dec 13 23:44: on the shared distance curve; a wide reach and gentle fall so a notice is still heard well off screen.
  sfx(what+'_'+f.fam,{cat:'mob',pitch:f.p||1,vol:(f.v||1)*(what==='attack'?1:MOB_CRY),x:m.x,y:m.y,range:MOB_SFX_FAR*2,ref:3,roll:0.4})}
// A monster's hit lands on you (v0.280): its own attack sound, with the shared thud underneath, quieter (owner, Nov 30).
// Monsters with no attack sound yet just play the thud.
function sfxHurt(m){const f=m&&typeof MOB_SFX!=='undefined'&&MOB_SFX[m.type];
  if(f&&SOUNDS['attack_'+f.fam]){sfxMob(m,'attack');sfx('hurt',{cat:'mob',vol:HURT_UNDER})}else sfx('hurt',{cat:'mob'})}
// Loot (v0.286; v0.287 coins only on buy/sell; v0.300 one sound per drop + timer; v0.305 rarity only, owner Nov 30). Only
// drops that matter make a sound, like RuneScape keeps rarity mostly visual: plain white and green gear and junk are silent;
// blue-or-better gear plays just its rarity sound (blue or pink, no per-item ping: the old pings are in
// js/data/sound_archive.js); orbs and keys ping; dust when the Wizard's Orb breaks something.
// A short timer (LOOT_CD) stops loot sounds from chaining when kills come fast: within it, only a better drop plays.
const LOOT_RANK={named:6,rare:5,orb:4,key:3,uncommon:2,common:1,junk:0};
let sfxLootAt=-9,sfxLootRank=-1;
function sfxLootKind(id){const it=ITEMS[id];if(!it||it.rar==='junk')return null;
  if(it.slot&&typeof autoBreaks==='function'&&autoBreaks(id))return 'loot_dust';
  if(it.rar==='orb')return 'loot_orb';if(it.rar==='key')return 'loot_key';
  if(it.rar==='named')return 'chime_pink';if(it.rar==='rare')return 'chime_blue';
  return null} // plain gear is silent (owner, Nov 30)
// How long a sound rings (s), from its recipe: the latest layer end (start + fade-in + length, or its ringing decay).
function sfxLen(R){let e=0;(R&&R.layers||[]).forEach(L=>{const st=(L.at||0)+(L.att||0);e=Math.max(e,st+(L.dur||0.005));
  if(L.modes)L.modes.forEach(md=>{e=Math.max(e,(L.at||0)+md[2])})});return e}
// Loot waits for the death to finish (owner, Nov 30: loot sounds after the death sound, never on top of it): the monster's
// own death cry length (lower-pitched bosses ring longer) plus a short beat, never less than LOOT_WAIT.
function sfxAfterDeath(m){
  // the Skeleton King dies in beats (bats home, sword up, crumble, sword landing): loot waits for that to finish
  const K=m&&(m.kh||m.type==='boss1')&&typeof fxo!=='undefined'&&fxo.filter(f=>f.k==='kingend'||f.k==='king8').pop();if(K&&K.k==='king8')return K.crown+0.3+LOOT_BEAT;if(K)return K.tc+KH_SETTLE+LOOT_BEAT;
  if(m&&m.type==='boss1')return sfxLen(SOUNDS.king_crumble)+LOOT_BEAT; // killed before he tore his head off: he just crumbles
  if(m&&m.def&&m.def.vanish)return m.vanished?LOOT_WAIT:sfxLen(SOUNDS[m.def.grasp?'prior_gone':'bell_gone'])+LOOT_BEAT; // driven off: the kill lands after his sound; killed for good: wait for it
  const f=m&&typeof MOB_SFX!=='undefined'&&MOB_SFX[m.type],R=f&&SOUNDS['die_'+f.fam];
  return R?Math.max(LOOT_WAIT,sfxLen(R)/(f.p||1)+LOOT_BEAT):LOOT_WAIT}
// ids = item ids; wait = seconds before the sound (sfxAfterDeath after a kill, 0 when you take something by hand).
function sfxLoot(ids,wait){
  const best=(ids||[]).map(id=>({id:id,k:sfxLootKind(id)})).filter(o=>o.k).sort((a,b)=>(LOOT_RANK[ITEMS[b.id].rar]||0)-(LOOT_RANK[ITEMS[a.id].rar]||0))[0];
  if(!best)return;const rank=LOOT_RANK[ITEMS[best.id].rar]||0,now=performance.now()/1000;
  if(now-sfxLootAt<LOOT_CD&&rank<=sfxLootRank)return; // timer: a drop no better than the last one, too soon after it
  sfxLootAt=now;sfxLootRank=rank;
  setTimeout(()=>sfx(best.k),(wait||0)*1000);
}
// Spell casts (Z1 step 2, owner Nov 30: every school its own cast and release; every move a sound cue). Two parts:
// 1. the wind-up: while a cast bar fills, a school's hum swells and rises in pitch with the bar (WIND_SFX), cut short with
//    a quick fade if the cast is interrupted; instant spells have no wind-up.
// 2. the release: when the spell goes off, its school's release sound (rel_<school>, or rel_<school>_good for heals,
//    buffs and summons), at the spell's own pitch from SPELL_SFX so every spell sounds a little different.
// Weapon moves, bow shots and songs have no cast sound (hits already sound; the Bard's whistle comes later).
let sfxWindNow=null,sfxWindCast=null,sfxWindDone=false;
// Build a wind-up of length T s for a school. Returns {stop()} to fade it out early.
// o (optional, Dec 6): tail = s the hum fades after the bar fills (default 0.06: a quick cut), swell = level reached at the
// end compared with the steady level (default 1), swellT = s the swell takes, p = pitch multiplier, hum = level multiplier,
// flat = steady hum (start pitch and filters held, full level from the start: the owner's pick, no rising "woo").
function sfxWind(school,T,o){const W=typeof WIND_SFX!=='undefined'&&WIND_SFX[school];if(!W||!sfxOn())return null;audioWake();
  if(!actx||actx.state!=='running')return null;o=o||{};const ctx=actx,t0=ctx.currentTime,end=t0+T+(o.tail||0.06),vol=SFX_BASE*sfxVol()*(W.vol||1)*(o.hum||1),P=o.p||1,F=o.flat;
  const bus=ctx.createGain();bus.gain.value=1;bus.connect(amaster);if(W.rev&&arev){const r=ctx.createGain();r.gain.value=W.rev;bus.connect(r);r.connect(arev)}
  const srcs=[];
  W.layers.forEach(L=>{let s;if(L.wave==='noise'){s=ctx.createBufferSource();s.buffer=anoise;s.loop=true;s.start(t0,Math.random()*0.9)}
    else{s=ctx.createOscillator();s.type=L.wave;s.frequency.setValueAtTime(L.f0*P,t0);s.frequency.exponentialRampToValueAtTime((F?L.f0:(L.f1||L.f0))*P,t0+T);if(L.detune)s.detune.value=L.detune;s.start(t0)}
    let node=s;const filt=(type,f,f1,q)=>{const b=ctx.createBiquadFilter();b.type=type;b.frequency.setValueAtTime(f*P,t0);if(f1&&!F)b.frequency.exponentialRampToValueAtTime(f1*P,t0+T);if(q)b.Q.value=q;node.connect(b);node=b};
    if(L.hp)filt('highpass',L.hp,L.hp1,L.q);if(L.bp)filt('bandpass',L.bp,L.bp1,L.q||1);if(L.lp)filt('lowpass',L.lp,L.lp1,L.q);
    if(L.trem){const tg=ctx.createGain(),[r,dp]=L.trem;tg.gain.value=1-dp/2;const o=ctx.createOscillator();o.frequency.value=r;const og=ctx.createGain();og.gain.value=dp/2;o.connect(og);og.connect(tg.gain);o.start(t0);o.stop(end+0.1);node.connect(tg);node=tg}
    if(L.vib&&L.wave!=='noise'){const o=ctx.createOscillator();o.frequency.value=L.vib[0];const og=ctx.createGain();og.gain.value=L.vib[1];o.connect(og);og.connect(s.detune);o.start(t0);o.stop(end+0.1)}
    // swell: from `from` (share of full, default 0.35) up to full as the bar fills; a soft 80 ms fade-in at the start
    const g=ctx.createGain(),v=L.vol*vol;g.gain.setValueAtTime(0.0001,t0);g.gain.exponentialRampToValueAtTime(Math.max(0.0002,v*(F?1:(L.from||0.35))),t0+Math.min(0.08,T/2));
    g.gain.exponentialRampToValueAtTime(Math.max(0.0002,v),t0+T-(o.swell?Math.min(T/2,o.swellT||0.25):0));
    if(o.swell)g.gain.exponentialRampToValueAtTime(Math.max(0.0002,v*o.swell),t0+T);g.gain.exponentialRampToValueAtTime(0.0001,end);node.connect(g);g.connect(bus);s.stop(end+0.05);srcs.push(s)});
  return {stop(){const n=ctx.currentTime;bus.gain.cancelScheduledValues(n);bus.gain.setValueAtTime(bus.gain.value,n);bus.gain.linearRampToValueAtTime(0,n+0.05);srcs.forEach(x=>{try{x.stop(n+0.06)}catch(e){}})}}}
// Called every tick (js/update.js): starts the wind-up when a cast bar begins, fades it if the cast ends any other way.
function sfxCastTick(){const c=typeof player!=='undefined'&&typeof SPELL_SFX_ON!=='undefined'&&SPELL_SFX_ON?player.cast:null;if(c===sfxWindCast)return;
  // the cast went off (sfxCast marked it): let the hum fade on its own under the release; any other ending cuts it short
  if(sfxWindNow&&!sfxWindDone)sfxWindNow.stop();sfxWindNow=null;sfxWindDone=false;sfxWindCast=c;
  const S=c&&typeof SPELL_SFX!=='undefined'&&SPELL_SFX[c.a.id];if(S&&c.a.cast>0)sfxWindNow=sfxWind(S.s,c.a.cast,typeof SPELL_HUM!=='undefined'?SPELL_HUM:null)}
// The release name and pitch for an ability or ability id (null = no cast sound).
function sfxSpell(a){const id=typeof a==='string'?a:a&&a.id,S=id&&typeof SPELL_SFX!=='undefined'&&SPELL_SFX[id];if(!S)return null;
  const n='rel_'+S.s+(S.good?'_good':'');return {n:SOUNDS[n]?n:'rel_'+S.s,p:S.p||1,v:S.v||1}}
// Your spell goes off (js/combat.js applyAbilityCore).
function sfxCast(a){if(typeof SPELL_SFX_ON!=='undefined'&&!SPELL_SFX_ON)return;const R=sfxSpell(a);if(!R)return;sfxWindDone=true;
  const fade=typeof SPELL_HUM!=='undefined'?SPELL_HUM.fade:0;const lv=typeof SPELL_LEVEL!=='undefined'?SPELL_LEVEL:1;sfx(R.n,{pitch:R.p,fade,vol:lv*R.v});
  // the spell's motion on top (KIND_SFX, Dec 7): DoTs linger, lifetaps pull back, fear wobbles, roots creak...
  const S=SPELL_SFX[a.id],kk=a.kind==='root'&&S&&S.s==='frost'?'root_frost':a.kind;if(typeof KIND_SFX!=='undefined'&&KIND_SFX[kk])sfxKind(kk,fade,lv*R.v)}
// motion accents play from KIND_SFX (kept out of SOUNDS so they never collide with a sound of the same name)
function sfxKind(k,fade,vol){const R=KIND_SFX[k];if(!R)return;SOUNDS['kind_'+k]=SOUNDS['kind_'+k]||R;sfx('kind_'+k,{fade,vol})}
// Another player's spell near you (js/net.js): only the release, faint and muffled like their other sounds.
function sfxCastOther(id,x,y){if(typeof SPELL_SFX_ON!=='undefined'&&!SPELL_SFX_ON)return;const R=sfxSpell(id);if(!R||typeof player==='undefined')return; // by id: another class's spells aren't in your ABI
  sfx(R.n,{other:true,pitch:R.p,x:x,y:y,range:OTHERS.range})}
// Crunch (v0.300 A/B, owner: try RuneScape's gritty texture): every sound passes through a "bit crusher" that holds each
// sample a little longer (lower sample rate) and rounds it to fewer steps (lower bit depth), the way 8-bit 22 kHz OSRS
// sounds were. SFX_CRUNCH (js/data/sounds.js) picks the level; the Sound showcase switches it to compare.
let acrunch=null;
const CRUNCH_SRC="registerProcessor('crunch',class extends AudioWorkletProcessor{static get parameterDescriptors(){return[{name:'bits',defaultValue:8},{name:'hold',defaultValue:2}]}constructor(){super();this.h=[0,0];this.v=[0,0]}process(i,o,p){const a=i[0],b=o[0];if(!a||!a.length)return true;const q=Math.pow(2,p.bits[0]-1),hold=Math.max(1,Math.round(p.hold[0]));for(let c=0;c<b.length;c++){const x=a[c]||a[0],y=b[c];let h=this.h[c]||0,v=this.v[c]||0;for(let n=0;n<y.length;n++){if(h<=0){v=Math.round(x[n]*q)/q;h=hold}y[n]=v;h--}this.h[c]=h;this.v[c]=v}return true}})";
function sfxCrunch(name){const C=CRUNCH[name]||CRUNCH.off;if(!acrunch)return;const t=actx.currentTime;
  acrunch.dry.gain.setTargetAtTime(1-C.wet,t,0.01);acrunch.wet.gain.setTargetAtTime(C.wet,t,0.01);
  if(acrunch.node){acrunch.node.parameters.get('bits').value=C.bits;acrunch.node.parameters.get('hold').value=C.hold}}
// Wake on the first tap anywhere. Buttons stay silent (owner, Nov 29).
document.addEventListener('pointerdown',()=>audioWake(),true);
// The watching demon's chant (owner, Dec 14): plays as the eye leaves Malrec's hood (js/malrec_finale.js finEyeStart).
// The deep choir leads in CHANT_LEAD s before the eye shows (e.t reaches 0), then the mutter and the low choir as it
// rises. Placed where the eye comes out, on the monster distance curve (heard across the sanctum, louder close).
// It returns with every later piece of the demon (backlog: the mouth laughs over it).
function sfxDemonChant(e){if(!e||typeof SOUNDS==='undefined'||!SOUNDS.demon_chant)return;
  const wait=Math.max(0,-(e.t||0)-(typeof CHANT_LEAD!=='undefined'?CHANT_LEAD:0.65)),x=e.x0,y=e.y0;
  const go=()=>sfx('demon_chant',{cat:'mob',x:x,y:y,range:MOB_SFX_FAR*2,ref:3,roll:0.4});
  if(wait>0&&typeof soon!=='undefined')soon.push({t:wait,f:go});else go()}
// The Bellringer's Toll landing (js/world.js tollWave, the tick his ring starts): heard across his room, louder close.
function sfxToll(r){sfx('boss_toll',{cat:'mob',x:r.x,y:r.y,range:MOB_SFX_FAR*2,ref:3,roll:0.4})}
// A monster's special move (S17): placed at the monster, heard across its area like its voice.
function sfxMove(name,m,pitch){if(logMute)return;sfx(name,{cat:'mob',pitch:pitch||1,x:m.x,y:m.y,range:MOB_SFX_FAR*2,ref:3,roll:0.4})}
// A burning ring on the ground (js/world.js updateHazards, on every phone): small sparks as it appears, so you can hear it
// and step out, then the burst: Brother Tallow's brand sears, the great wisp cries out (not if it died first).
function sfxHazard(h,burst){const ring=h.label==='Fire Ring';
  if(!burst)sfxMove('brand_lit',h,ring?0.85:1);else sfxMove(ring&&h.m&&!h.m.dead?'ring_burst':'brand_burst',h)}
// The Prior or the Bellringer leaving, at a quarter health and for good in the finale.
function sfxVanish(m){sfxMove(m.def.grasp?'prior_gone':'bell_gone',m)}
// A townsperson's line coming up (js/talk.js): a short mumble in their own voice, longer for longer lines (4 to 7
// syllables, in made-up words of 3). Going to the next line or closing the panel stops the last one.
let sfxTalkT=[];
function sfxTalkStop(){sfxTalkT.forEach(clearTimeout);sfxTalkT=[]}
function talkNotes(V,text){const n=Math.max(4,Math.min(7,Math.round(String(text).length/9))),out=[];let t=0;
  for(let i=0;i<n;i++){if(i&&i%3===0)t+=V.word;const k=i===n-1?TALK_TUNE[6]:TALK_TUNE[i];out.push([t,V.p*(1+(k-1)*V.sing)]);t+=V.pace}return out}
function sfxTalk(w,text){sfxTalkStop();const V=w&&TALK_VOICE[w.folk];if(!V)return;
  talkNotes(V,text).forEach(([t,p])=>sfxTalkT.push(setTimeout(()=>sfx(V.s,{cat:'talk',pitch:p,vol:V.v}),t*1000)))}
// The boar's hooves, every tick (js/anim.js): a beat each HOOF_STEP s while it is really rushing, so a root or a tree stops
// the sound too. A guest's copy has no rush flag, so there its speed tells (a charge is 3.2x its walk), and the thump plays
// when it pulls up beside you.
const HOOF_STEP=0.1,HOOF_PITCH=[1,1.12,0.94,1.06];
function boarHooves(m,dt){if(logMute)return;let run=!!m.rush;
  if(m.mirror){const v=m.hfX===undefined||!dt?0:Math.hypot(m.x-m.hfX,m.y-m.hfY)/dt;m.hfX=m.x;m.hfY=m.y;m.hfV=(m.hfV||0)*0.7+Math.min(v,200)*0.3;run=m.hfV>m.def.spd*2}
  if(run&&!m.dead){m.hfT=(m.hfT||0)-dt;if(m.hfT<=0){m.hfT+=HOOF_STEP;m.hfN=(m.hfN||0)+1;sfxMove('boar_hoof',m,HOOF_PITCH[m.hfN%4])}}
  else{if(m.mirror&&m.hfOn&&!m.dead&&dist(m,player)<44)sfxMove('boar_ram',m);m.hfT=0}m.hfOn=run}
