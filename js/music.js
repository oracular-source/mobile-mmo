// Area music (MUS1): a piece plays once, then it's quiet for a while, then it plays again (owner, Dec 15: gaps, since constant
// background sound gets annoying). Walk out and it fades; come back soon and it carries on. The pieces are finished files
// (js/data/music.js), so the phone does no extra work. Never touches game rules or rng().
let musKey=null; // the piece for where you are
const musP={};
function musVolume(){const s=typeof settings!=='undefined'?settings:null;if(s&&s.music===false)return 0;return MUSIC_LEVEL*mixVol('musVol')} // his mix at the default slider (SNDMIX1)
// One player per piece, made the first time it's needed. It joins after the sound effects' compressor, so hits don't squash the
// music, and before the Master volume. (Opened straight from disk, browsers mute that route, so there it plays on its own.)
function musGet(key){if(musP[key])return musP[key];const M=MUSIC_PIECES[key],el=new Audio(M.file);el.preload='auto';if(M.loop)el.loop=true; // boss loops go round with no gap
  const P=musP[key]={el:el,M:M,g:null,next:0,left:0,on:false};
  if(location.protocol!=='file:'){P.g=actx.createGain();P.g.gain.value=0;actx.createMediaElementSource(el).connect(P.g);P.g.connect(aboost||actx.destination)}
  el.addEventListener('ended',()=>{P.on=false;P.next=performance.now()/1000+M.gap[0]+Math.random()*(M.gap[1]-M.gap[0])});return P}
function musLevel(P,v,secs){if(P.g){const n=actx.currentTime;P.g.gain.cancelScheduledValues(n);P.g.gain.setTargetAtTime(v,n,Math.max(0.01,secs/4))}else P.el.volume=Math.min(1,v*sfxBoost())}
function musOut(P){if(!P||!P.on)return;P.on=false;P.left=performance.now()/1000;musLevel(P,0,2.5);clearTimeout(P.off);P.off=setTimeout(()=>{if(!P.on)P.el.pause()},2600)}
function musTick(){
  const on=sfxOn()&&musVolume()>0&&actx&&actx.state==='running',a=on?AREA_OF[zoneId]:null,now=performance.now()/1000;
  const boss=on&&typeof mobs!=='undefined'&&mobs.find(m=>!m.dead&&m.state==='chase'&&BOSS_MUSIC[m.type]); // a boss with its own loop is fighting (MUS13)
  let key=boss?BOSS_MUSIC[boss.type]:a&&MUSIC[a]||null;
  if(boss&&boss.type==='malrec'&&boss.mf&&boss.mf.p2>=0)key='iris2'; // his second arms: part 2 (MUS14)
  if(on&&!boss&&typeof finale!=='undefined'&&finale.on)key='iris2'; // the flood finale keeps part 2 going
  if(key!==musKey){const O=musP[musKey];musOut(O);musKey=key;if(key){const P=musGet(key);P.next=P.M.loop?0:Math.max(P.next,now+2);
    if(O&&P.M.from&&O.M===MUSIC_PIECES[P.M.from])P.sync=O.el.currentTime}} // a breath after you arrive; a boss loop starts at once; part 2 picks up on the same beat as part 1

  if(!key)return;const P=musP[key];
  if(P.on){const v=musVolume()*(P.M.vol||1);if(v!==P.v){P.v=v;musLevel(P,v,0.2)}return}
  if(now<P.next)return;
  clearTimeout(P.off);const mid=P.sync!=null||P.left&&now-P.left<MUSIC_BACK&&!P.el.ended&&P.el.currentTime>1;if(P.sync!=null){P.el.currentTime=P.sync;P.sync=null}else if(!mid)P.el.currentTime=0;
  P.on=true;P.v=musVolume()*(P.M.vol||1);musLevel(P,P.v,mid?3:0.3);
  const r=P.el.play();if(r&&r.catch)r.catch(()=>{P.on=false;P.next=performance.now()/1000+4}); // not allowed yet, or no connection: try again shortly
}
// Let go of the Music slider during a quiet gap and the piece starts, so there is something to judge it by.
function musHear(){const P=musP[musKey];if(P&&!P.on)P.next=0}
// Music stops with the screen off or the tab in the back, and carries on when you return.
document.addEventListener('visibilitychange',()=>{const P=musP[musKey];if(!P||!P.on)return;if(document.hidden)P.el.pause();else{const r=P.el.play();if(r&&r.catch)r.catch(()=>{P.on=false})}});
// "Music is being tested" (owner, Dec 15 21:24: a pop-up, on or off, let them choose). Asked once per device, when you press Play:
// before the world starts, so it never covers a fight or the tutorial. The same switch lives in Settings. Skipped when sound is
// muted, and in tests and filming. then = what Play does next. Returns true if it asked.
function musAsk(then){
  if(typeof settings.music==='boolean'||settings.sound===false||/[?&](debug|film)\b/.test(location.search)&&!/[?&]musask\b/.test(location.search))return false;
  const U=$('musUI');U.classList.add('show');
  const pick=on=>{settings.music=on;saveSettings();U.classList.remove('show');then()};
  $('musOn').onclick=()=>pick(true);$('musOff').onclick=()=>pick(false);return true;
}
