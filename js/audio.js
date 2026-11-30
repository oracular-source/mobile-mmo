// Sound engine: plays the recipes in js/data/sounds.js with Web Audio (made in code, no files). Never touches game rules or rng().
// Phones only allow sound after a tap, so the engine wakes on the first tap. Sound is extra information: every sound
// here also has something you can see (numbers, flashes, log lines). Uses Math.random for the small pitch wobble so
// the game's seeded random rolls (and the sim) stay exactly the same.
let actx=null,amaster=null,anoise=null;
const sfxLive={},sfxLast={},sfxClimb={n:0,t:-9};let sfxTotal=0;
function sfxOn(){const s=typeof settings!=='undefined'?settings:null;return !(s&&s.sound===false)&&!(typeof simState!=='undefined'&&simState.busy)}
function sfxVol(){const s=typeof settings!=='undefined'?settings:null;return (s&&typeof s.sfxVol==='number'?s.sfxVol:70)/100}
function audioWake(){
  if(!actx){const AC=window.AudioContext||window.webkitAudioContext;if(!AC)return;actx=new AC();
    amaster=actx.createGain();amaster.connect(actx.destination);
    // one second of white noise, reused by every noise layer
    anoise=actx.createBuffer(1,actx.sampleRate,actx.sampleRate);const d=anoise.getChannelData(0);for(let i=0;i<d.length;i++)d[i]=Math.random()*2-1}
  if(actx.state==='suspended')actx.resume();
}
// Play a sound by name. o (optional): {pitch: multiplier, vol: multiplier, other: true for another player's sound
// (quiet + muffled), climb: true to step up the CLIMB scale}.
function sfx(name,o){
  o=o||{};const R=SOUNDS[name];if(!R||!sfxOn())return;audioWake();if(!actx||actx.state!=='running')return;
  const now=actx.currentTime;
  if(R.cd&&now-(sfxLast[name]||-9)<R.cd)return;              // never spam (the "can't do that" sound)
  if(now-(sfxLast[name]||-9)<(R.gap||0))return;               // a burst of the same sound in one moment plays once
  if((sfxLive[name]||0)>=(R.max||3)||sfxTotal>=SFX_LIMIT)return; // too many at once: drop it, don't queue it
  sfxLast[name]=now;
  let pitch=(o.pitch||1)*(1+(Math.random()*2-1)*(R.jit||0));
  if(o.climb){sfxClimb.n=now-sfxClimb.t<=CLIMB.window?Math.min(sfxClimb.n+1,CLIMB.scale.length-1):0;sfxClimb.t=now;pitch*=CLIMB.scale[sfxClimb.n]}
  const vol=SFX_BASE*sfxVol()*(o.vol||1)*(o.other?OTHERS.vol:1)*(1+(Math.random()*2-1)*0.1);
  // other players' sounds go through one extra muffling filter
  let out=amaster;if(o.other){out=actx.createBiquadFilter();out.type='lowpass';out.frequency.value=OTHERS.lp;out.connect(amaster)}
  let end=0;
  R.layers.forEach(L=>{
    const t0=now+(L.at||0),t1=t0+L.dur,g=actx.createGain();let src;
    if(L.wave==='noise'){src=actx.createBufferSource();src.buffer=anoise}
    else{src=actx.createOscillator();src.type=L.wave;src.frequency.setValueAtTime(L.f0*pitch,t0);src.frequency.exponentialRampToValueAtTime(Math.max(20,(L.f1||L.f0)*pitch),t1)}
    let node=src;
    [['lp','lowpass'],['bp','bandpass'],['hp','highpass']].forEach(([k,type])=>{if(!L[k])return;const f=actx.createBiquadFilter();f.type=type;f.frequency.value=L[k]*(L.wave==='noise'?pitch:1);node.connect(f);node=f});
    // soft fade in (no click), quick curved fade out
    g.gain.setValueAtTime(0.0001,t0);g.gain.exponentialRampToValueAtTime(Math.max(0.0002,L.vol*vol),t0+(L.att||0.003));g.gain.exponentialRampToValueAtTime(0.0001,t1);
    node.connect(g);g.connect(out);src.start(t0);src.stop(t1+0.02);end=Math.max(end,t1);
  });
  sfxLive[name]=(sfxLive[name]||0)+1;sfxTotal++;
  setTimeout(()=>{sfxLive[name]--;sfxTotal--},(end-now)*1000+40);
}
// Your hit: climbs the scale when Settings → Sound → Hits climb is on.
function sfxHit(crit){sfx(crit?'crit':'hit',{climb:typeof settings!=='undefined'&&settings.climb===true})}
// Another player's sound near you: faint and muffled, silent beyond OTHERS.range (owner, Nov 29: "faint when close").
function sfxOther(name,x,y){if(typeof player==='undefined')return;const d=Math.hypot(player.x-x,player.y-y);if(d>OTHERS.range)return;sfx(name,{other:true,vol:1-d/OTHERS.range*0.6})}
// Wake on the first tap anywhere, and a soft tap sound on buttons.
document.addEventListener('pointerdown',e=>{audioWake();if(!window.sfxNoTap&&e.target.closest&&e.target.closest('button,.btn'))sfx('tap')},true);
