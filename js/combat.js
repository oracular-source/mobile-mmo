// Game rules for fighting: threat, hits, deaths, the pet, loot and casting.
// No drawing or touch input here.
'use strict';
// Buff length for the chat line. Long-lasting buffs (Spirit of the Wolf, Spirit Ward) last until you die, so no number is shown.
const durTxt=d=>d>=9999?'':' ('+Math.round(d)+'s)';
/* ---------- Spell numbers, shared (card 8e) ----------
   The casting code below and the spell detail card / docs/spells.md (js/spellinfo.js) read these, so the card can't drift
   from what really happens. ROLL: random spread of a hit (hit) and of heals, ticks, Backstab and traps (soft).
   DOT_TICK / HOT_TICK: seconds between ticks. ROOT_BREAK: chance a direct hit breaks a root (DoT ticks never do).
   MOBX: snare = speed a snared mob keeps; chill = speed lost per Frost Bolt stack (up to chillMax, fades chillT s after
   the last); aslow = default attack slow (swing time x); discord = Bard's Discord swing time x; atk = a mob's base swing
   time in seconds. TAP_R etc: reach in pixels of the area extras (16 px = 1 tile). */
const ROLL={hit:[0.85,1.15],soft:[0.9,1.1],pet:[0.8,1.2]};
// Higher monsters (BAL2 step 7, owner Dec 20: option D): for each level a monster is above you, your spells, DoTs and your
// pet's hits do 10% less (never below 20%). Melee swings stay whole (melee:0), since melee already pays for the gap in
// damage taken. Why: casters and pets cleared +2s with no risk (the dummy table). The sim can change these to compare options.
const LVGAP={x:0.1,pet:1,miss:0,melee:0};
let gapMelee=0; // set while a melee ability lands (applyAbility, late hits), so LVGAP can leave it whole
const DOT_TICK=3,HOT_TICK=2,ROOT_BREAK=0.25;
const MOBX={snare:0.5,chill:0.12,chillMax:4,chillT:8,aslow:1.6,discord:1.25,atk:2};
// SONG_EVERY: seconds between a song's pulses. PET_BURN: a fire elemental's burn (seconds, first tick). CHARM_X: a charmed
// mob hits this much harder for you. FEIGN: seconds you lie there (dur; Still Water: still; Monk split: split) and how long
// mobs sent home stay calm. CAST_PUSH: chance each hit on you interrupts a spell you're casting.
const HASTE={chant:0.8,rapid:0.5}; // swing wait x: Chant of Blades (melee), Rapid Fire (Shoot)
const SONG_EVERY=3,PET_BURN={t:6,first:2},CHARM_X=1.3,FEIGN={dur:4,still:6,split:1.5,calm:10},CAST_PUSH=0.15;
const XR={holy:40,spores:40,twin:40,mass:40,leap:90,decoy:110,feint:30,splashPet:20,blade:20};
// Hits and heals grow from level 0 (dmg[0] + dmg[1] x your level); ground circles, traps, songs and heals over time grow
// from the level you learn them, like every timer and extra. abVal is the one place that rule lives.
const FROM_LEARN={hot:1,ground:1,trap:1,song:1};
const abVal=(a,key,L)=>a[key]?lvAt(a[key],(key==='dmg'||key==='heal'||key==='dot')&&!FROM_LEARN[a.kind]?0:a.lvl,L==null?player.lvl:L):0; // dot: a snare's ticks (Clinging Darkness) grow like a DoT's
/* ---------- Combat ---------- */
let pet=null; // your one pet: Necro skeleton, Shadow Knight minion, Enchanter sword, or a charmed mob
let decoy=null; // Enchanter's Phantasm: a see-through copy of you that nearby mobs attack for a few seconds
const grounds=[]; // circles on the floor: Paladin's Consecrate, Shaman's Venom Totem, Ranger's Volley
const traps=[]; // Ranger's Spike Traps: wait at a spot and go off on the first mob that steps in
let pet2=null; // v0.38: the Necro's second skeleton (Bone Pair fork). It runs through the same pet code by swapping in (withPet2).
// A mob that's after "the pet" goes for the skeleton that last hit it (m.petT).
// Multiplayer (v0.142): on the host, a monster whose top threat is your partner goes for them; on the guest, a copy of the
// host's monster goes for whoever the host says (tg 2 = you). Solo never gets past the first check.
// Multiplayer: once another player is involved (a mirror on a guest, or threat from another player on the host), js/net.js
// netVictim picks by threat across every player. Solo never gets past the first check.
const victim=m=>{if(net.state==='on'&&!(decoy&&dist(m,decoy)<110)){const d=peerDecoyNear(m);if(d)return d}return (m.mirror||m.threat.a)&&net.state==='on'?netVictim(m):victimSolo(m)};
const victimSolo=m=>(decoy&&dist(m,decoy)<110)?decoy:((pet||pet2)&&m.threat.pet>m.threat.p)?(pet2&&m.petT===pet2?pet2:(pet||pet2)):player;
// Runs fn with the second skeleton standing in as "pet", then puts both back (pet2 becomes null if it died meanwhile).
function withPet2(fn){if(!pet2)return;const keep=pet;pet=pet2;try{fn()}finally{pet2=pet;pet=keep}}
let petOther=null; // while withPet2 runs: the main pet, so the second skeleton can pick a different mob
const petName=()=>pet?(pet.name||'skeleton'):'skeleton';
// Songs the Bard is playing right now (ability ids, oldest first, two at most).
const songOn=id=>!!(player.songs&&player.songs.indexOf(id)>=0);
const songKind=k=>(player.songs||[]).some(id=>ABI[id]&&ABI[id].song===k);
const isUndead=m=>!!(m&&m.def.undead);
// Respawn wait (owner, Nov 18): 2 minutes for regular mobs (was 24s), 5 for named and bosses (was 30s / 24s),
// so a solo player can clear a path to the boss. Revisit when more players share a zone.
const respawnTime=m=>(m.def.boss||m.def.named||m.def.rare||m.type==='gnaw')?300:120; // rares are named now (v0.217): back 5 min after a kill
// Divine Aura blocks all damage; Mana Shield takes damage out of your mana first (each mana point soaks the ability's
// soak, 2 for the Wizard since v0.225, so the shield is worth its mana). Returns what's left to hit your health.
function shieldDmg(dmg){
  if(player.buffs.aura>0){floatText(player.x,player.y-20,'IMMUNE','#ffd27a');return 0}
  // Bone Shield (any buff with soakHits): each of the next few hits has up to soakEach taken off, then the bones are gone.
  if(player.soakN>0&&dmg>0&&player.buffs[player.soakB]>0){const soak=Math.min(player.soakEach,dmg);dmg-=soak;player.soakN--;if(player.soakB==='bones')boneBreak(player,player.soakN);floatText(player.x+6,player.y-24,'-'+Math.round(soak)+' '+player.soakTxt,'#e8e2cf');
    if(player.soakN<=0){player.buffs[player.soakB]=0;log('Your '+player.soakName+' shatters.','#ffb37a')}}
  if(player.vshield>0&&dmg>0){const soak=Math.min(player.vshield,dmg);player.vshield-=soak;dmg-=soak;floatText(player.x+6,player.y-24,'-'+Math.round(soak)+' shield','#a0d890')} // Verdant Touch's shield
  if(player.buffs.mshield>0&&player.mp>0){const per=(ABI.mshield&&ABI.mshield.soak)||1,soak=Math.min(player.mp*per,dmg);player.mp-=soak/per;dmg-=soak;player.msHit=time;floatText(player.x+6,player.y-24,'-'+Math.round(soak)+' mana','#7dbbff');if(player.mp<1){player.buffs.mshield=0;log('Your Mana Shield collapses.','#ffb37a')}}
  return dmg;
}
// Rogue helpers. "Behind" = on the side the mob's back faces (mobs face left or right).
const hidden=()=>player.buffs.hide>0;
const behind=m=>(player.x-m.x)*(m.dir||1)<-2;
// A stunned or Evaded mob isn't watching you, so Backstab works from any side (stepping behind in 2s is fiddly on a phone).
const openTo=m=>m.stun>0||m.lost>0;
const backstabOpen=m=>hidden()||behind(m)||openTo(m)||player.kidney>0; // may the Rogue Backstab it right now?
const unhide=msg=>{if(player.buffs.hide>0){player.buffs.hide=0;if(msg)log(msg,'#9aa')}};
// Mobs actively fighting you (Evade's confusion doesn't count).
const fightingMe=()=>mobs.filter(m=>!m.dead&&m.state==='chase'&&victim(m)===player&&!(m.lost>0));
// Safe arrival (v0.77, owner Nov 21: "every arrival should be safe"). Arriving anywhere (a way between areas, a dungeon's
// way out, waking after death), nothing jumps you. For the first few seconds no mob notices you at all, and any mob already
// within reach when you land stays calm and stands still (no wandering into you) until you attack anything (any fight
// starting, yours or your pet's, ends it for all), walk well toward it, or step out of its range (then the normal rules).
// So you can get your bearings, buff, and pick your own fight; big pulls you choose stay allowed.
const ARRIVE={grace:3,pad:32,close:0.6}; // grace seconds; pad: counts as "within reach" this far past its notice range (covers idle wandering, ~1.5 tiles); close: wakes if you get this much nearer than you landed
function arriveSafe(){if(zoneId==='arena'||simState.busy){arriveEnd();return}player.arriveT=time+ARRIVE.grace;player.arriving=1;
  mobs.forEach(m=>{if(m.dead)return;const d=dist(m,player);if(d<noticeRange(m,player.lvl)+ARRIVE.pad){m.arrCalm=1;m.arrD=d;m.wx=m.x;m.wy=m.y}})}
function arriveEnd(){if(!player.arriving)return;player.arriving=0;player.arriveT=0;mobs.forEach(m=>{m.arrCalm=0})}
// How far m notices a player of level lvl (AGGRO in js/data/mobs.js): higher mobs see a bit further, lower ones a bit less.
function noticeRange(m,lvl){if(tutOn()&&(zoneId==='cross'||zoneId==='town'))return 0; // nothing picks a fight while the wizard shows you round (TU1); hit something and it fights back
  if(riteOn(m))return RITE.notice; // chanting at the Ring of Ash: lost in it until you walk right up (js/world.js)
  if(m.lying)return m.lying>1?m.lying*T:LIE.r; // face down in the cistern: only stirs when someone comes right up (js/world.js)
  const k=Math.min(AGGRO.cap,Math.max(AGGRO.floor,1+AGGRO.step*(m.lv-(lvl||1))));
  const z=AGGRO.zone[zoneId];return m.def.aggro*k*(z==null?1:z)}
// True while m should leave you (and your pet beside you) alone because you just arrived.
function arriveHold(m){if(!player.arriving)return false;if(time<player.arriveT)return true;if(!m.arrCalm)return false;
  const d=dist(m,player),R=noticeRange(m,player.lvl);if(d>R+ARRIVE.pad||d<Math.min(m.arrD,R)*ARRIVE.close){m.arrCalm=0;return false}return true}
function engage(m,byPet,ally){ // ally: the id of another player who pulled it (multiplayer host)
  if(m.mirror){if(byPet)m.threat.pet+=1;else m.threat.p+=1;if(!player.target)player.target=m;return} // a copy of the host's monster: the host decides
  if(m.dead||(player.dead&&!ally)||m.def.drift)return; // a candle wisp never turns to fight (v0.63)
  if(m.aloof)return; // v0.126: seen but out of reach : never joins a fight (kept for teasers; unused since v0.132)
  arriveEnd(); // a fight started: arrival calm is over
  if(ally)allyEngage(m,ally);else if(byPet)m.threat.pet+=1;else m.threat.p+=1;
  if(m.state!=='chase'){m.state='chase';if(!player.target&&!ally)player.target=m;if(!ally&&!(m.def.howl&&!m.howled))sfxMob(m,'notice')} // sound: it spots you (js/audio.js)
  // Greyfang howls (v0.40): his pack comes from much farther off than a normal group's 70.
  const reach=m.def.howl?260:70;if(m.def.howl&&!m.howled){m.howled=true;animHowl(m);if(net.state==='on')netTell(m,'howl');log(cap(m.def.name)+' throws back his head and howls!','#ffb37a')}
  if(m.sp.group)mobs.forEach(o=>{if(o!==m&&!o.dead&&o.sp.group===m.sp.group&&o.state!=='chase'&&!(o.calm>0)&&dist(o,m)<reach){o.state='chase';log(cap(o.def.name)+' joins the fight!','#ffb37a')}});
  if(m.def.camp)campCall(m); // a chapel camp shouts for the nearest other camp (v0.62)
}
// src 'npc' = a guard. XP only goes to the player if they did at least half the damage.
// HITNUM2 (owner, Dec 19 17:37): your numbers say two things at a glance, one signal each: SIZE = crit (big), COLOUR =
// your main attack's extra kicked in (orange). Small white, big white, small orange, big orange. No words like ROOTED,
// SNARED or CRIT: small signals over big words (like the mez Zz). hitBonus is set by the caller just before a hit and
// read once by hitMob (your own hits only).
let hitBonus=-1;const BONUS_COL='#ff9a3c';
let critShow=0; // set just before a hit that is a crit by rule (Ambush), so it reads as one; no 'CRIT!' word (owner, v0.241)
function hitMob(m,dmg,kind,label,src){
  if(m.dead)return;
  const ally=src==='ally'||src==='allypet'; // another player's hit (multiplayer host): worked out on their phone already
  if(src!=='npc'&&!ally&&m.mark)dmg*=m.mark; // Ranger's Hunter's Mark: your (and your pet's) hits do more
  if(src!=='npc'&&!ally&&m.crack>0)dmg*=1.2; // Sunder (Warrior fork): cracked armor
  if(src!=='npc'&&!ally&&C.tierX)dmg*=C.tierX; // BAL3 tiers (owner, Dec 20): one damage dial per class (you, your pet, your DoTs); heals and songs' support untouched
  if(LVGAP.x&&src!=='npc'&&!ally&&(src==='pet'?LVGAP.pet:!(gapMelee&&!LVGAP.melee&&(kind==='direct'||kind==='shatter')))){const ld=m.lv-player.lvl;if(ld>0){
    if(LVGAP.miss&&rng()<LVGAP.miss*ld){floatText(m.x,m.y-18,'MISS','#cfd6e0',0,'small');return}dmg*=Math.max(0.2,1-LVGAP.x*ld)}}
  // Crit (stats pass): your own hits, on your own phone. Since v0.209 (tighter balance) DoT ticks and your pet's hits can
  // crit too, so DEX gear helps pet and DoT classes as much as nukers. Songs and damage shields still never crit.
  let crit=false;if((!src||src==='pet')&&kind!=='song'&&kind!=='shield'&&rng()<critChance()){crit=true;dmg*=CRIT.x}
  if(critShow&&!src){crit=true;critShow=0} // Ambush's sure crit (damage already doubled by the caller): shown as a crit, a big number
  const bon=!src&&hitBonus===time;if(!src)hitBonus=-1; // set this same moment by the caller, so a leftover never colours a later hit
  dmg=Math.max(1,Math.round(dmg));
  if(crit&&boltNew&&boltNew.m===m)boltNew.crit=1; // looks only: a crit's spell bolt flies bigger and brighter (js/anim.js boltDraw)
  let numWait=0;if(!src&&(kind==='direct'||kind==='shatter'))numWait=swingHit(m,dmg,crit)||0; // looks only: the weapon's gleam and impact, sized by this hit (js/anim.js)
  if(!src&&kind==='direct'&&sfxMelee())sfxHit(crit,sfxWeaponKind()); // sound (js/audio.js): your weapon hit lands (spells get their own sounds later)
  else if(src==='ally'&&kind==='direct')sfxOther('hit_blade',m.x,m.y); // another player's hit near you: faint (v0.268: was 'hit', a sound removed in v0.259, so it played nothing)
  if(m.mirror){mirrorHit(m,dmg,kind,label,src);return} // guest: a copy of the host's monster; the host applies the hit
  if(!src)floatWait=numWait; // ?atkt draft: your weapon hit's number shows on the strike frame (looks only; the damage is already done)
  m.hp-=dmg;
  if(ally){m.adm=(m.adm||0)+dmg;floatText(m.x,m.y-18,String(dmg),'#9fd8ff',0,'small');engage(m,false,m._af||'?')} // _af: which player (js/net.js authIn)
  else if(src==='npc'){m.odmg+=dmg;floatText(m.x,m.y-18,String(dmg),'#cfd6e0',0,'small');log(label+' hits '+m.def.name+' for '+dmg+'.','#b8c4d4','fight');}
  else if(src==='pet'){m.petT=pet;m.pdmg+=dmg;m.threat.pet+=dmg*((pet&&pet.threat)||3)+(m.petHit?0:20);m.petHit=1;floatText(m.x,m.y-18,String(dmg),'#d8d2c0',crit,crit?'hit':'small');log('Your '+petName()+(crit?' CRITS ':' hits ')+m.def.name+' for '+dmg+(crit?'!':'.'),crit?'#ffd27a':'#bdb6a0','fight');engage(m,true);}
  else if(crit){m.pdmg+=dmg;m.threat.p+=dmg*defThreat();floatText(m.x,m.y-20,String(dmg),bon?BONUS_COL:kind==='dot'?'#9be37a':kind==='song'?'#ffd27a':'#ffffff',true);log('Your '+label+' CRITS '+m.def.name+' for '+dmg+'!','#ffd27a','fight');engage(m);}
  else{m.pdmg+=dmg;m.threat.p+=dmg*defThreat();floatText(m.x,m.y-18,String(dmg),bon?BONUS_COL:kind==='dot'?'#9be37a':kind==='song'?'#ffd27a':kind==='shield'?'#d8b880':'#ffffff',0,(kind==='dot'||kind==='song'||kind==='shield')?'small':'hit');log('Your '+label+' hits '+m.def.name+' for '+dmg+'.','#e8e2cf','fight');engage(m);}
  floatWait=0;
  // Anything that hits a sleeping (mesmerized) mob wakes it, angry.
  if(m.mez>0&&m.mezDeep){m.mezDeep=0;floatText(m.x,m.y-26,'stirs','#e0c3ff')} // Deep Sleep: the first hit only stirs it
  else if(m.mez>0){m.mez=0;floatText(m.x,m.y-26,'awake!','#ffb37a');log(cap(m.def.name)+' wakes up!','#ffb37a')}
  if(m.def.shell&&kind==='direct'&&!m.cpK)castPlay(m,'tuck'); // Ironshell pulls in as the hit glances off (v0.211, looks only)
  if(m.def.shell&&kind==='direct'&&!m.shellHint){m.shellHint=1;log('Your hit glances off '+m.def.name+"'s shell. Damage over time gets through.",'#c8b89a')}
  if(kind==='direct')m.lost=0; // a direct hit snaps an Evaded mob out of it (DoT ticks don't)
  if(kind==='direct'&&m.root>0&&rng()<(m.rootBrk||ROOT_BREAK)){m.root=0;log('Your Rootgrip on '+m.def.name+' breaks!','#ffb37a')}
  if(m.def.vanish&&!m.finale&&m.hp<=m.maxhp*VANISH.at)vanishMob(m); // v0.79: he wails and vanishes (v0.188: at a quarter of his health)
  else if(m.hp<=0)killMob(m);
}
// XP for a kill (v0.34.1): the mob's level sets the base (xpEven), its toughness scales it, mobs above you pay more and
// below you less, and named / rares pay 3x, bosses 6x. Shared with the Zone 1 pace sim (sim.js runPace).
function xpEven(lv){return Math.round(XP_KILL.base*Math.pow(XP_KILL.grow,lv-1))}
// How tough a regular mob is next to a standard one of its level: (health with armor x damage), square-rooted so a mob
// that's twice as tanky and hits twice as hard pays double. Capped by TOUGH_RANGE.
function toughness(def,lv){
  def=def.base||def; // a group-scaled mob pays like its normal self (how group XP splits is decided in multiplayer step 2)
  if(def.named||def.rare||def.boss||def.end)return 1;
  const ehp=(def.hp+def.hpl*lv)/(1-(def.armor||0))/(STD_MOB.hp+STD_MOB.hpl*lv),hit=(def.dmg+def.dmgl*lv)/(STD_MOB.dmg+STD_MOB.dmgl*lv)/(def.atkX||1); // atkX: a slow biter (the crypt bats)
  return Math.max(TOUGH_RANGE[0],Math.min(TOUGH_RANGE[1],Math.sqrt(ehp*hit)));
}
function xpFor(lv,def,L){const mult=Math.max(0.1,Math.min(1.6,1+0.2*(lv-L)));
  if(def.noxp)return 0;
  return xpEven(lv)*toughness(def,lv)*mult*(def.boss||def.end?6:(def.named||def.rare)?3:1)} // not rounded: the numbers are small, so only the final pay is (xpPay)
// What a kill really pays in an area: x = a group's share. Rounded once, and never less than 1 for something that pays at all.
function xpPay(lv,def,L,z,x){const v=xpFor(lv,def,L)*areaXP(z)*(x||1);return v>0?Math.max(1,Math.round(v)):0}
// The area's XP knob (AREA_XP in mobs.js): z is a zone id ('chapel') or a map name; the game's own zone when left out.
function areaXP(z){if(z===undefined)z=zoneId;return AREA_XP[AREA_OF[z]||z]||1}
// XP needed for each level, worked out from KILLS_PER_LEVEL (mobs.js): that many even-level standard kills.
const NEED=KILLS_PER_LEVEL.map((k,L)=>Math.round(k*xpEven(L)));
const need=L=>NEED[L]||NEED[NEED.length-1];
// Levels gained from XP in hand (kills, quest turn-ins): banners, new spells, skill choices.
function levelUps(){
  while(player.lvl<LEVEL_CAP&&player.xp>=need(player.lvl)){
    player.xp-=need(player.lvl);player.lvl++;player.hp=maxHP(player.lvl);player.mp=maxMP(player.lvl);
    floatText(player.x,player.y-26,'LEVEL '+player.lvl+'!','#ffd27a',true);if(!logMute){confetti(null);if(typeof sfx==='function')sfx('level_up')} // confetti over your head (PLAY2), in place of the old gold burst
    log('You have reached level '+player.lvl+'!','#ffd27a');
    const learned=AB.filter(a=>a.lvl===player.lvl);
    applyForks();syncBar(); // new spells go straight onto the next empty slot of the bar (owner, Nov 29)
    learned.forEach(a=>{const w=(typeof spellInfo==='function'?(spellInfo(BASE_AB[a.id]||a)||{}).what:'')||'';
      log('You have learned '+a.name+'! '+w+' '+(loadout.indexOf(a.id)>=0?'It is on your spell bar.':'Your bar is full: it waits in Menu → Spells.'),'#7dffa6')});
    buildControls();learned.forEach(a=>newSpell(a.id)); // the new button glows until pressed (B2)
    // A new skill choice (level 10, 12, 14): never pause (v0.56), so no window; the banner says it and Menu pulses.
    const fd=forkDue()&&forkDue().lvl===player.lvl;
    const sub=(learned.length?'New: '+learned.map(a=>a.name).join(', '):'')+(fd?(learned.length?' · ':'')+'Skill choice: open Menu':'');
    banner('Level '+player.lvl,sub);
    if(fd)log('A new skill choice is waiting: open the Menu.','#ffd27a');
    if(fd&&player.lvl===10)tutTen(); // the Seeing Stone chimes and pulses (TU1 scene 9)
  }
}
function killMob(m,how){ // how 'vanish' = driven off at half health (v0.79: the Prior, the Bellringer)
  if(m.sp.rare)m.sp.up=false; // the rare is gone until a spawn rolls it again
  m.dead=true;m.hp=0;m.sp.timer=m.sp.noRespawn?Infinity:respawnTime(m);m.sp.mob=null;
  {const tr=how!=='vanish'&&RAT_TYPES.indexOf(m.type)>=0&&wornTrick('rats');if(tr){const h=Math.max(1,Math.round(maxHP(player.lvl)*tr.rats));player.hp=Math.min(maxHP(player.lvl),player.hp+h);floatText(player.x+6,player.y-30,'+'+h,'#ff9de2');trickNote(tr,'mends you for '+h+'.')}} // Gnawed Ring
  if(curArea()&&curArea().instance){m.sp.gone=1;if(!m.mirror)namedSeal(m)} // v0.66: stays dead for the rest of the run (back up a floor too); a named can open the way on
  if(m.kh)kingDeathBats(m); // the Skeleton King's living bats leave the fight with him (they fly back into his neck, js/king8.js)
  if(how!=='vanish'){animDeath(m);if(!logMute&&!m.def.vanish)sfxMob(m,'die')} // sound: its death cry (js/audio.js) // each family has its own death now; the old white spark burst is gone (owner, Nov 27)
  if(how!=='vanish')log('You have slain '+m.def.name+'!','#ffd27a');
  forkOnDeath(m);netKill(m,how); // multiplayer: the guest gets the kill too
  // Brother Malrec (owner, Nov 30): the Bellringer and the Prior are his minions, so his death only counts once they're
  // down too: his experience, coin, loot, journal and quest credit wait for the finale's end (finishFinale -> finalePay).
  const instE=zoneId==='dun'||(curArea()&&curArea().instance);
  if(m.def.end&&instE&&!m.mirror&&!finale.done&&!simState.climb){finale.pay={m:m,how:how};startFinale(m.hx,m.hy,m.lv);
    if(player.target===m)player.target=null;save();setTimeout(()=>{const i=mobs.indexOf(m);if(i>=0)mobs.splice(i,1)},800);return}
  mobPay(m,how)}
// The kill's rewards (split from killMob, owner Nov 30, so Malrec's can wait for his finale).
function mobPay(m,how){
  let xp=xpPay(m.lv,m.def,player.lvl,undefined,(m.gn||1)>1&&GROUP_XP[Math.min(GROUP_XP.length-1,m.gn)]); // the area's XP knob (B2), and a group shares each kill (v0.191)
  const credit=m.pdmg+(m.adm||0)>=m.odmg; // your partner's damage counts as yours (adm)
  if(player.lvl>=LEVEL_CAP)xp=0;
  if(!credit){xp=0;log('The guards did most of the work. No experience or loot.','#9aa');}
  if(xp>0){player.xp+=xp;log('You gain experience!','#c9a227');}
  const inst=zoneId==='dun'||(curArea()&&curArea().instance);
  if(inst&&!m.def.noxp){run.kills++;run.xp+=credit?xp:0;}
  // The end of an instanced dungeon (v0.63, Brother Malrec): his chest appears where he fell, and the way out behind it.
  // The end of an instanced dungeon (v0.63, Brother Malrec). v0.79: his death starts the finale (both bosses come back,
  // world.js startFinale); the chest and the way out come after it (dungeonCleared). The sim's arena runs the finale too.
  if(m.def.end&&inst&&!m.mirror&&!m.paidLater){if(finale.done)dungeonCleared(m.hx,m.hy);else startFinale(m.hx,m.hy,m.lv)}
  else if(m.def.end&&zoneId==='arena'&&simState.busy&&!finale.done&&!finale.on)startFinale(m.x,m.y,m.lv);
  if(m.def.boss&&zoneId==='dun'){floatText(player.x,player.y-40,'Dungeon 1 cleared!','#ffd27a',true);log(m.def.name+' has been defeated! A chest and a way out appear.','#ffd27a');
    run.chest={x:m.hx,y:m.hy+6,open:false};run.portal={x:m.hx,y:m.hy-22};}
  if(credit){const k=kills[m.def.name]||{count:0,named:!!(m.def.named||m.def.rare),first:new Date().toISOString().slice(0,10)};k.count++;kills[m.def.name]=k;store.set('ashfen-kills',kills);
    if((m.def.named||m.def.rare)&&k.count===1){log('Journal updated: first kill of '+m.def.name+'!','#ff9de2');banner('Journal: first kill',cap(m.def.name),'#ff9de2')}
    if(how!=='vanish')questKill(m)} // the wizard's quest line (js/quest.js)
  // The crypt boss (v0.37): one banner with how long the visit took. Once per visit; the clock starts at the stairs.
  if(m.def.boss&&zoneId==='crypt'&&run.cryptT0!=null){const s=Math.round(time-run.cryptT0),mm=Math.floor(s/60)+':'+String(s%60).padStart(2,'0');banner('Crypt cleared','in '+mm);log('Crypt cleared in '+mm+'.','#ffd27a');run.cryptT0=null}
  if(m.def.noxp){if(player.target===m)player.target=null;return}
  if(credit&&simState.climb){simState.climb.push({type:m.type,lv:m.lv,def:m.def,noLoot:!!m.noLoot})} // the climb sim pays it out after the fight (noxp mobs returned above)
  else if(credit&&!m.noLoot){const coin=killCoin(m.lv);if(coin>0){inv.copper+=coin;log('You receive '+coin+' copper.','#c9a227','loot')}rollLoot(m);saveInv();}
  if(player.target===m)player.target=null;
  levelUps();
  save();
  setTimeout(()=>{const i=mobs.indexOf(m);if(i>=0)mobs.splice(i,1)},800);
}
// Looks only: the number (and hurt sound) for a melee hit waits for the enemy's strike frame (js/anim.js EATK_T, mobHurtWait).
function hurtPlayer(m){floatWait=mobHurtWait(m);floatUp=m&&m.def.numUp||0;try{hurtPlayerNow(m)}finally{floatWait=0;floatUp=0}}
function hurtPlayerNow(m,o){ // o: a special hit (the Boar boss's charge): x times his swing, its own roll, noDodge (your thumb was the dodge), what = its name in the chat
  // Monk's Deflect: every melee hit misses for a few seconds.
  if(player.buffs.deflect>0){floatText(player.x,player.y-20,'DODGE','#cfd6e0');return}
  // Class passive dodge (Rogue): a chance for any melee hit to miss outright.
  if(C.dodge&&!(o&&o.noDodge)&&rng()<C.dodge){floatText(player.x,player.y-20,'DODGE','#cfd6e0');log('You dodge '+m.def.name+"'s attack.",'#9aa','fight');return}
  let dmg=(m.def.dmg+m.def.dmgl*m.lv)*(o?rr(o.roll[0],o.roll[1])*o.x:rr(0.7,1.25));
  // Higher-level mobs hit much harder; lower-level ones a little softer.
  const ld=m.lv-player.lvl;dmg*=ld>0?1+0.15*ld:Math.max(0.7,1+0.05*ld);
  if(player.buffs.bark>0)dmg*=BUFFX.bark;
  if(player.buffs.stance>0)dmg*=player.stanceX||BUFFX.stance; // Iron Stance (Warrior fork) blocks more
  if(m.chantT>0)dmg*=CHANT.x; // a chanter's song (v0.62)
  if(m.finale)dmg*=FINALE.dmg; // the finale's returning bosses hit softer (v0.79)
  if(C.pass&&C.pass.kind==='guard'&&player.pb>=C.pass.max){dmg*=C.pass.x;player.pb=0;floatText(player.x,player.y-26,'GUARD','#f2e6b0',0,'small')} // PASS2: three Strikes ready it
  dmg*=weakX(m); // Sap Strength, Judgment, Rebuke, Withering Cloud (forks): the mob hits softer
  dmg=tankMods(dmg);
  if(grounds.some(g=>g.sanct&&Math.hypot(player.x-g.x,player.y-g.y)<=g.r))dmg*=grounds.find(g=>g.sanct).sanct; // Sanctuary (Paladin fork)
  dmg*=100/(100+(stat('ac')+C.ac+(player.buffs.ward>0?BUFFX.wardAC:0))*4); // AC from gear (and Warrior plate, and Spirit Ward) softens every hit
  if(player.sit){dmg*=1.25;player.sit=false;log('You stand up.','#9aa')}
  dmg=scarHide(dmg); // Old Scar's Hide Grips (pink trick)
  dmg=Math.max(1,Math.round(dmg));if(dev.god)dmg=0;
  // Warding Renew (Cleric fork): the next big hit (a tenth of your health or more) is blocked.
  if(player.ward>0&&dmg>=maxHP(player.lvl)*0.1){player.ward=0;floatText(player.x,player.y-20,'WARDED','#fff3c4');log('Your ward blocks '+m.def.name+"'s hit.",'#fff3c4','fight');return}
  // Magician's Elemental Link: the pet takes half of the hit.
  if(player.buffs.link>0&&pet&&!pet.charm&&dmg>1){const h=Math.floor(dmg/2);dmg-=h;damagePet(h)}
  dmg=Math.round(shieldDmg(dmg));player.hp-=dmg;
  if(dmg>0){floatText(player.x,player.y-20,String(dmg),'#ff5a5a');if(floatWait>0){const w=floatWait;setTimeout(()=>sfxHurt(m),w*1000)}else sfxHurt(m)} // sound: the monster's own attack + the thud (js/audio.js)
  // Magician's Flame Shield: whatever hits you gets burned back.
  if(player.buffs.fshield>0&&player.bval&&player.bval.fshield&&!m.dead&&!(player.fsPet&&pet))hitMob(m,player.bval.fshield*rr(ROLL.soft[0],ROLL.soft[1])*(1-m.def.armor),'shield','Flame Shield');
  // Druid's Thornskin (on you from yourself or from a Druid in your group): whatever hits you takes thorn damage back.
  if(player.buffs.thornskin>0&&player.bval&&player.bval.thornskin&&!m.dead)hitMob(m,player.bval.thornskin*rr(ROLL.soft[0],ROLL.soft[1])*(1-m.def.armor),'shield','Thornskin');
  // Retaliation (Warrior fork): every hit taken during the stance strikes back.
  if(player.buffs.stance>0&&player.retal&&!m.dead)hitMob(m,player.retal*rr(ROLL.soft[0],ROLL.soft[1])*(1-m.def.armor),'direct','Retaliation');
  // An ash wisp's touch (v0.62) burns mana as well as health.
  if(m.def.drain&&player.mp>0&&dmg>0){const lost=Math.min(player.mp,Math.round(dmg*m.def.drain));player.mp-=lost;floatText(player.x+8,player.y-12,'-'+lost+' mana','#7dbbff',0,'small')}
  log(cap(m.def.name)+(o&&o.what?"'s "+o.what+' slams into YOU for '+dmg+'!':' hits YOU for '+dmg+'.'),'#ff8a80',o||dmg>=maxHP(player.lvl)*0.2?'main':'fight'); // big hits (a fifth of your health) stay in the chat box
  unhide('You are no longer hidden.');
  if(player.cast&&rng()<CAST_PUSH){player.cast=null;log('Your spell is interrupted.','#ffb37a')}
  if(player.hp<=0&&!lastStand())playerDie(m);
}
// Warrior's Last Stand: once a fight, a killing blow leaves you at 1 HP, and for a few seconds nothing can drop you below 1
// (damage is also cut, so a Bandage in that window sticks). Resets when the fight ends (see update.js).
function lastStand(){
  if(player.buffs.laststand>0){player.hp=1;return true}
  if(!C.lastStand||player.lsUsed)return false;
  player.hp=1;player.lsUsed=true;player.buffs.laststand=C.lastStand.dur;
  floatText(player.x,player.y-28,'LAST STAND!','#ffd27a',true);burst(player.x,player.y-8,'#ffd27a',18,true);
  log('You refuse to fall! Last Stand ('+C.lastStand.dur+'s).','#ffd27a');
  return true;
}
// Warrior passives, used by melee hits and the Skeleton King's bolt alike.
function tankMods(dmg){
  // Hold the Line: the more mobs on you, the less each one hurts (the Shadow Knight heals per mob; the Warrior shrugs per mob).
  if(C.holdLine)dmg*=1-C.holdLine*Math.min(C.holdMax||4,Math.max(1,fightingMe().length));
  if(player.buffs.laststand>0)dmg*=1-C.lastStand.dr;
  return dmg;
}
function playerDie(m){
  player.hp=0;player.dead=1;player.cast=null;player.tx=null;player.target=null;player.sit=false;player.tollT=0;
  if(!netGuestMirror()&&!(net.role==='host'&&net.shared&&peersHere().length))finaleAbort(); // v0.79: die in the finale and it waits for you in the sanctum (multiplayer: unless someone's still fighting)
  log('You have been slain by '+m.def.name+'!','#ff4d4d');
  if(!netGuestMirror())resetLocks(); // v0.71: a locked, flooded room (the Drowned Prior's) drains back and opens for the next try
  // Owner, Nov 29: a death costs a little XP, held in your soul where you fell (soulDrop, below). Gear wear and repairs
  // (v0.97 until then) are gone.
  // The death panel (v0.37) shows these; you stay down until you tap Respawn.
  $('dkiller').textContent='Slain by '+m.def.name;$('dxp').textContent=soulDrop();
  // Death ends every fight: clear threat and lingering DoTs (a DoT tick after you respawn used to re-aggro the mob), then send mobs home.
  mobs.forEach(o=>{if(o.dead)return;const al=allyOn(o);o.threat.p=0;o.threat.pet=0;o.petHit=0;o.dots=[];if(al)return;o.root=0;o.snare=0;o.fear=0;o.stun=0;o.lost=0;if(o.state==='chase')o.state='return'}); // multiplayer: a monster your partner is fighting keeps fighting them
  shroudEnd('dead');  player.buffs={};player.bval={};player.lsUsed=false;player.hots=[];player.songs=[];decoy=null;grounds.length=0;traps.length=0; // buffs (Barkskin, Thornskin, Bone Shield...) and songs last until you die
  if(pet&&pet.charm)releaseCharm(true);
  else if(pet){log('Your '+petName()+' is gone.','#9aa');pet=null;}
  pet2=null;player.ward=0;player.ambush=0;player.freeSummon=0;player.vshield=0;player.wrathT=0;player.kidney=0;player.tempo=0;player.drainM=null;
}
function hurtPet(m,v){floatWait=mobHurtWait(m);floatUp=m&&m.def.numUp||0;try{hurtPetNow(m,v)}finally{floatWait=0;floatUp=0}}
function hurtPetNow(m,v){
  if(v&&v===pet2&&v!==pet){withPet2(()=>hurtPetNow(m));return}
  const dmg=(m.def.dmg+m.def.dmgl*m.lv)*rr(0.7,1.25)*100/(100+pet.ac*4)*weakX(m);
  damagePet(Math.max(1,Math.round(dmg)));
  // Shared Flames (Magician fork): the Flame Shield sits on the pet, so whatever hits it burns.
  if(player.fsPet&&player.buffs.fshield>0&&player.bval&&player.bval.fshield&&!m.dead)hitMob(m,player.bval.fshield*rr(ROLL.soft[0],ROLL.soft[1])*(1-m.def.armor),'shield','Shared Flames');
}
function damagePet(dmg){
  if(!pet)return;
  pet.hp-=dmg;floatText(pet.x,pet.y-18,String(dmg),'#ffb37a',0,'small');
  if(pet.hp<=0){burst(pet.x,pet.y-6,'#cfc8b2',12);
    if(pet.charm&&pet.charm.mirror){netCharmSlain(pet.charm);log('Your charmed '+pet.charm.def.name.replace(/^an? /,'')+' is slain.','#ffb37a')}
    else if(pet.charm){const cm=pet.charm;cm.dead=true;cm.sp.mob=null;cm.sp.timer=cm.sp.noRespawn?Infinity:respawnTime(cm);log('Your charmed '+cm.def.name.replace(/^an? /,'')+' is slain.','#ffb37a')}
    else log('Your '+petName()+' is destroyed.','#ffb37a');
    const gone=pet;pet=null;mobs.forEach(o=>{if(o.threat&&(!pet2||o.petT===gone||!o.petT))o.threat.pet=0});}
}
// A summon's numbers come from its ability's pet:{} data (no data = the Necro's skeleton). One pet at a time.
// The Necro's skeleton (Raise Bones has no pet:{} data), and a summon's numbers at level L (the spell card shows these).
const SKELETON={name:'skeleton',img:'pet',hp:[26,12],dmg:[3,1.6],ac:4}; // PT3.4 (owner, Dec 13): was hp [30,14], ac 6; tanked packs 3-4 levels up for free
const petStats=(def,L)=>({hp:Math.round(def.hp[0]+def.hp[1]*L),dmg:def.dmg[0]+def.dmg[1]*L,ac:def.ac+L,rate:def.atk||1.8,burn:def.burn?def.burn[0]+def.burn[1]*L:0});
function raisePet(def){
  const L=player.lvl;def=def||SKELETON;const ps=petStats(def,L);
  if(pet&&pet.charm)releaseCharm();
  else if(pet&&pet.name!==def.name)log('Your '+petName()+' returns to where it came from.','#9aa'); // Magician: one elemental at a time
  const hp=ps.hp;
  const mk=side=>{const p={kind:'pet',name:def.name,img:def.img,x:player.x-12*player.dir*side,y:player.y+4,dir:player.dir,walk:0,hp:hp,maxhp:hp,dmg:ps.dmg,ac:ps.ac,atk:0,rate:ps.rate,life:def.life||0,target:null,threat:def.threat||3,burn:ps.burn,boom:def.boom||1,boomStun:def.boomStun||0,bash:def.bash||null,bashT:0,taunt:def.taunt||0,tauntT:0,tap:def.tap||0};
    if(blocked(p.x,p.y)){p.x=player.x;p.y=player.y}burst(p.x,p.y-6,'#7dffa6',16,true);return p};
  pet=mk(1);pet2=def.pair?mk(-1):null; // Bone Pair: two skeletons from one cast
  if(def.pair){log('Two skeletons claw their way out of the ground to serve you.','#b48cff');return}
  log(def.say||(def.img==='blade'?'A sword lifts into the air and floats beside you.':'A '+def.name+' claws its way out of the ground to serve you.'),'#b48cff');
}
// Charm: the mob leaves the enemy list and becomes your pet until the charm runs out. Then it breaks free and always comes for you.
function charmMob(m,dur,thrall){
  // Pet bar card (owner, Nov 29): the Enchanter keeps his floating sword out while a charm is up. A summoned pet already out
  // (the sword) moves to the second pet slot and fights next to the charmed mob, instead of vanishing. A new sword cast
  // still ends a charm (raisePet), which is how you let a charmed mob go early.
  const keep=pet&&!pet.charm?pet:pet2&&!pet2.charm?pet2:null;
  if(pet&&pet.charm)releaseCharm();pet2=keep;m.lying=0; // a face-down corpse charmed where it lies just gets up as your pet (no rise later)
  const i=mobs.indexOf(m);if(i>=0)mobs.splice(i,1);
  if(m.mirror)netCharmTake(m); // multiplayer (v0.200): the host hands the shared monster over to you while the charm lasts
  mobs.forEach(o=>{if(o.threat)o.threat.pet=0});
  if(player.target===m)player.target=null;
  const d=m.def.dmg+m.def.dmgl*m.lv;
  pet={kind:'pet',charm:m,name:m.def.name.replace(/^an? /,''),img:m.def.img,x:m.x,y:m.y,dir:m.dir,walk:0,hp:m.hp,maxhp:m.maxhp,dmg:d*CHARM_X,ac:6+m.lv,atk:0,rate:2,charmT:dur,charmMax:dur,target:null,thrall:thrall||0};
  burst(m.x,m.y-6,'#ff9de2',14,true);log(cap(m.def.name)+' is charmed and fights for you ('+Math.round(dur)+'s). When it breaks free, it comes for YOU.','#ff9de2');
}
function releaseCharm(quiet){
  if(!pet||!pet.charm)return;
  const m=pet.charm;m.thrallT=pet.thrall||0;
  if(m.mirror){netCharmGive(m,quiet||player.dead);return} // a shared monster goes back to the host, who lets it loose (js/net.js)
  // It comes back where your pet stood, with your pet's health, and nothing from before still on it.
  Object.assign(m,{x:pet.x,y:pet.y,hp:Math.max(1,Math.round(pet.hp)),dots:[],mez:0,stun:0,fear:0,root:0,snare:0,lost:0,aslow:0,chill:0});
  pet=null;mobs.push(m);
  if(quiet||player.dead){m.state='return';m.threat={p:0,pet:0};return}
  // Thrall (Enchanter fork): instead of turning on you, it falls asleep, then wanders home.
  if(pet===null&&m.thrallT){m.state='idle';m.threat={p:0,pet:0};m.mez=m.thrallT;m.mezDeep=0;m.calm=m.thrallT+6;m.wx=m.x;m.wy=m.y;m.thrallT=0;
    floatText(m.x,m.y-26,'Zz','#e0c3ff');log(cap(m.def.name)+' slips out of your charm and falls asleep.','#e0c3ff');return}
  m.state='chase';m.threat={p:999,pet:0};m.atk=1;
  burst(m.x,m.y-6,'#ff4d4d',12);floatText(m.x,m.y-26,'FREE!','#ff4d4d');log(cap(m.def.name)+' breaks free of your charm and turns on YOU!','#ff4d4d');
}
// Breaking a charm on purpose (owner, Dec 6): the Break charm button on the charmed pet's portrait (js/ui.js), or an attack
// on your own charmed pet (cast below). One way for both: the charm ends early exactly as if it ran out (releaseCharm):
// it turns hostile at its current health and comes for you (a Thrall falls asleep instead). q: which pet (default: the charmed one).
const charmOf=m=>!!m&&((pet&&pet.charm===m)||(pet2&&pet2.charm===m)); // m: the mob a pet of yours holds charmed right now
function breakCharm(q){q=q||[pet,pet2].find(p=>p&&p.charm);if(!q||!q.charm||player.dead)return null;const m=q.charm;
  log('You let your charm on '+m.def.name+' go.','#ff9de2');
  if(q===pet)releaseCharm();else{const keep=pet;pet=q;pet2=null;releaseCharm();pet2=keep} // the charmed one sits in pet2: swap it in to release
  if(petSel===q)petSel=null;return m.mirror?null:m}
// The skeleton follows you, attacks whatever you're fighting, and holds aggro: its hits count triple for threat, plus a bonus on its first hit.
function updatePet(dt){
  if(!pet&&pet2){pet=pet2;pet2=null} // Bone Pair: if the first skeleton falls, the second becomes your pet
  updatePetOne(dt);if(pet2){petOther=pet;withPet2(()=>updatePetOne(dt,true));petOther=null}
}
function updatePetOne(dt,second){
  if(!pet)return;
  pet.atk=Math.max(0,pet.atk-dt);
  // Overdrive (Magician fork): the pet burns its own health while Burnout lasts.
  if(player.buffs.burnout>0&&player.petDrain&&!second)pet.hp=Math.max(1,pet.hp-pet.maxhp*player.petDrain*dt);
  // Bone Knight (Necro fork): every 8s it taunts back one mob that turned on you.
  if(pet.taunt){pet.tauntT-=dt;if(pet.tauntT<=0){const m=mobs.filter(m=>!m.dead&&m.state==='chase'&&!(m.mez>0)&&m.threat.p>=m.threat.pet&&dist(m,pet)<60).sort((a,b)=>dist(a,player)-dist(b,player))[0];
    if(m){pet.tauntT=pet.taunt;m.threat.pet=m.threat.p+30;m.petT=pet;if(!pet.target||pet.target.dead)pet.target=m;floatText(m.x,m.y-26,'TAUNT','#ffb37a');log('Your '+petName()+' taunts '+m.def.name+'.','#cfc8b2','fight')}}}
  // Pet bash (Earth elemental's Stone Fist): saved for a cast. When the mob it's fighting starts casting, the pet slams it
  // (a short stun breaks the spell), then waits out its cooldown. Works like a player's stun, on its own timer.
  if(pet.bash){pet.bashT=Math.max(0,pet.bashT-dt);const bt=pet.target;
    if(bt&&!bt.dead&&bt.casting&&pet.bashT<=0&&dist(pet,bt)<=14){pet.bashT=pet.bash.cd;bt.stun=Math.max(bt.stun||0,pet.bash.dur);burst(bt.x,bt.y-8,'#8a6a48',8,true);log('Your '+petName()+' slams '+bt.def.name+' with a stone fist!','#cfc8b2')}}
  if(pet.charm){pet.charmT-=dt;if(pet.charmT<=0){releaseCharm();return}const cm=pet.charm;cm.x=pet.x;cm.y=pet.y;cm.hp=pet.hp;cm.dir=pet.dir} // the mob under the charm follows the pet, so you can target it (breakCharm)
  if(pet.life){pet.life-=dt;if(pet.life<=0){burst(pet.x,pet.y-6,'#cfd6e0',8);log('Your '+petName()+' falls to the ground.','#9aa');pet=null;mobs.forEach(o=>{if(o.threat)o.threat.pet=0});return}}
  if(pet.target&&(pet.target.dead||(pet.target.mez>0&&pet.ordered!==pet.target)||mobs.indexOf(pet.target)<0))pet.target=null; // never wake a sleeping mob on its own; your Attack order may (ordered)
  // Held (Back off): picks nothing on its own until you press Attack.
  // Bone Pair's second skeleton goes for a mob that's hitting you and that the first one isn't fighting.
  if(second&&!pet.hold){const o=petOther&&petOther.target;const want=mobs.filter(m=>!m.dead&&m.state==='chase'&&!(m.mez>0)&&m!==o&&m.threat.p>=m.threat.pet&&dist(m,player)<90).sort((a,b)=>dist(a,player)-dist(b,player))[0];
    if(want&&(!pet.target||pet.target===o)&&!(pet.sent&&pet.sent===pet.target))pet.target=want;}
  if(!pet.target&&!pet.hold){const pt=player.target;
    if(pt&&!pt.dead&&pt.state==='chase'&&!(pt.mez>0))pet.target=pt;
    else{const m=mobs.filter(m=>!m.dead&&m.state==='chase'&&!(m.mez>0)&&dist(m,player)<90).sort((a,b)=>dist(a,pet)-dist(b,pet))[0];if(m)pet.target=m;}}
  const t=pet.target;
  if(t){if(dist(pet,t)>12)pathTo(pet,t.x,t.y,38,dt);else{pet.dir=t.x>pet.x?1:-1;if(pet.atk<=0){if(C.pass&&C.pass.kind==='steal'&&t.aslow>0){player.stealX=Math.min(C.pass.max,((t.aslowX||MOBX.aslow)-1)*(C.pass.k||0.5)) /* k: share of the slow it steals (BAL2 passive pass, Dec 20: 1.2, so Slow Mind's 1.6 gives ~70%, Drowsy's 1.43 ~52%) */;player.stealT=C.pass.t} // PASS2: the slower it is, the faster your summon
    pet.atk=(pet.rate||1.8)/(player.buffs.burnout>0?(player.petHaste||1.3):1)/(player.stealT>0?1+(player.stealX||0):1);burst(t.x,t.y-6,pet.img==='fire'?'#ff9a4a':'#cfc8b2',3);petLunge(pet,t);netPetHit(second?1:0,t,pet.img==='fire'?'#ff9a4a':'#cfc8b2'); // looks only: a lunge here, and the others see it (v0.200)
const pd=pet.dmg*rr(ROLL.pet[0],ROLL.pet[1])*(pet.firstHit||1)*petMult();pet.firstHit=0; /* first hit after a summon (pink trick) */hitMob(t,pd*(1-t.def.armor),'melee',petName(),'pet');
      // Wildfire (Magician fork): during Burnout the pet's hits splash onto mobs near its target.
      if(pet&&player.buffs.burnout>0&&player.petSplash)mobs.filter(o=>o!==t&&!o.dead&&dist(o,t)<=20).forEach(o=>hitMob(o,pd*player.petSplash*(1-o.def.armor),'melee',petName(),'pet'));
      // Wraith (Shadow Knight fork): its hits heal you.
      if(pet&&pet.tap){const h=Math.max(1,Math.round(pd*(1-t.def.armor)*pet.tap));player.hp=Math.min(maxHP(player.lvl),player.hp+h);floatText(player.x,player.y-22,'+'+h,'#b48cff')}
      // Fire elemental: every hit sets the mob burning (a short DoT that refreshes).
      if(pet&&pet.burn&&!t.dead){t.dots=t.dots.filter(d=>d.id!=='burn');t.dots.push({id:'burn',name:'Burn',t:PET_BURN.t,next:PET_BURN.first,dmg:pet.burn,pet:1})}}}}
  // Follow with a dead zone: start walking past 30px, stop once close to its spot. One threshold made it stop and start every frame (the jitter).
  else{const d=dist(pet,player);if(d>30)pet.follow=true;
    if(pet.follow){const fx=player.x-12*player.dir,fy=player.y+4;if(pathTo(pet,fx,fy,d>60?52:40,dt)||Math.hypot(pet.x-fx,pet.y-fy)<6)pet.follow=false;}
    pet.hp=Math.min(pet.maxhp,pet.hp+pet.maxhp*0.02*dt);}
  if(dist(pet,player)>240){pet.x=player.x;pet.y=player.y;pet.target=null;}
}
function respawnPlayer(){const A=curArea();if(A){player.x=A.start.x;player.y=A.start.y}else if(zoneId==='dun'){player.x=DUN.start.x;player.y=DUN.start.y}else if(zoneId==='arena'){player.x=ARENA.start.x;player.y=ARENA.start.y}else{player.x=3.5*T;player.y=15*T+8}player.hp=Math.round(maxHP(player.lvl)*0.5);player.mp=Math.round(maxMP(player.lvl)*0.5);player.dead=0;player.held=0;player.stunT=0;arriveSafe();netRespawned();log(A&&A.wake?A.wake:zoneId==='dun'||zoneId==='crypt'?'You wake at the foot of the crypt stairs.':zoneId==='gy'?'You wake by the graveyard gate.':zoneId==='cross'?'You wake on the road by Town 1.':zoneId==='tunnel'?'You wake under the sinkhole.':'You wake at '+placeName(zoneId)+'.','#9aa')}

/* ---------- Death souls (owner, Nov 29) ----------
   Dying costs SOUL_XP (5%) of the current level's XP need, but never more than the XP you have into the level: you never
   drop a level. That XP floats where you fell as your soul; walk back and touch it to take all of it back.
   Free deaths (nothing lost, no soul) through level SOUL_FREE_LV (souls start at level 5), at the level cap, and with no XP
   into the level yet.
   EVERY SOUL IS KEPT (owner, Nov 29 late): dying again before you pick one up leaves another soul; each holds its own XP and
   is taken back by touching it (soul.list, js/state.js). Safety cap SOUL_MAX: past it the oldest soul's XP folds into the
   new one, so no XP is ever lost. The first death that leaves a soul shows a short line once per character (soul.told).
   Dungeons (instances, js/world.js enterZone): a soul stays inside where you fell while the run lasts (you wake on the
   same floor and the run carries on, so you can walk back to it). Once you leave, the run is over (walking back in starts a
   fresh one with every floor rebuilt), so souls left inside move to the dungeon's door outside (soulSettle).
   Never in the testing grounds, the old frozen crypt or the sim: the sim measures fights, and its deaths stay as they were.
   Drawing: js/anim.js soulDraw. Multiplayer: js/net.js netSoul (others see them faintly, and a small soul by your name). */
function soulLoss(){const L=player.lvl;if(L<=SOUL_FREE_LV||L>=LEVEL_CAP)return 0;return Math.max(0,Math.min(player.xp|0,Math.round(need(L)*SOUL_XP)))}
const SOUL_TIP='You lost your soul. Go back to where you fell to reclaim it.';
// On death: leave a soul and say what it cost (the death panel's line). The first soul also shows SOUL_TIP, once.
function soulDrop(){
  const tip=$('dtip');if(tip)tip.textContent='';
  if(!curArea())return ''; // the sim fights in the testing grounds (no area), so its deaths never leave a soul
  if(player.lvl<=SOUL_FREE_LV)return 'Free deaths until level '+(SOUL_FREE_LV+1)+': nothing lost.';
  const lost=soulLoss();if(!lost)return 'Nothing lost: no experience into this level yet.';
  const s={z:zoneId,x:Math.round(player.x),y:Math.round(player.y),xp:lost,bornT:time};
  if(soul.list.length>=SOUL_MAX){const o=soul.list.shift();s.xp+=o.xp} // safety cap: the oldest soul joins the new one
  player.xp-=lost;soul.list.push(s);
  const first=!soul.told;soul.told=1;saveSoul();save();
  if(first){if(tip)tip.textContent=SOUL_TIP;log(SOUL_TIP,'#b0d8ff','main')}
  log('Your soul stays where you fell, holding '+s.xp+' experience'+(s.xp>lost?' ('+lost+' from this death, '+(s.xp-lost)+' from your oldest soul)':'')+'. Walk back and touch it to get it back.','#b0d8ff','main');
  const n=soul.list.length;if(n>1)log('You have '+n+' souls waiting. Each one keeps its own experience.','#b0d8ff');
  netSoul(null,null,s);
  return 'Your soul stays where you fell (−'+lost+' XP). Touch it to get it back.'+(n>1?' Souls waiting: '+n+'.':'');
}
// Every tick: walk into one of your souls (alive, same area) and it's yours again: its XP comes back and it rushes into you.
function soulTick(){if(!soul.list.length||player.dead>0)return; // never true in the sim (testing grounds)
  for(let i=soul.list.length-1;i>=0;i--){const s=soul.list[i];
    if(s.z!==zoneId||Math.hypot(player.x-s.x,player.y-s.y)>SOUL_TOUCH)continue;
    soul.list.splice(i,1);saveSoul();player.xp+=s.xp;save();
    soulPickFx(s.x,s.y,player,1);
    floatText(player.x,player.y-30,'+'+s.xp+' xp','#b0d8ff',true);
    log('You take back your soul. '+s.xp+' experience returns.'+(soul.list.length?' Souls still waiting: '+soul.list.length+'.':''),'#b0d8ff','main');
    netSoul(null,s);levelUps();return} // one per tick: two souls on one spot come back a moment apart, each with its own rush
}
// Souls left inside a dungeon move to the dungeon's door outside once that run is over (you're outside it, or a fresh run
// just started). fresh: enterZone rebuilt the dungeon. A soul in an area that no longer exists is let go.
function soulSettle(fresh){if(!soul.list.length)return;let moved=0,gone=0;const A=curArea();
  soul.list=soul.list.filter(s=>{const k=AREA_OF[s.z];if(!k||!MAPS[k]){gone=1;return false}
    if(!MAPS[k].instance||(A&&A.instance&&!fresh))return true; // not in a dungeon, or still in the same run
    const d=instanceDoor(k),B=d&&AREA_OF[d.z]&&buildArea(AREA_OF[d.z]),ex=B&&B.exits.find(e=>e.to===d.from),p=ex&&areaSpot(B,ex);if(!p)return true;
    s.z=d.z;s.x=Math.round(p.x);s.y=Math.round(p.y);moved++;return true});
  if(!moved&&!gone)return;saveSoul();netSoul();
  if(moved)log((moved>1?'Your souls drift':'Your soul drifts')+' out of the dungeon and '+(moved>1?'wait':'waits')+' by its door.','#b0d8ff')}

// Pet orders (v0.34, owner): Attack sends the pet at your target, even one that isn't fighting you yet (so it can pull),
// and lets it pick its own fights again. Back off pulls it out and keeps it out until you press Attack.
// Pet bar (owner, Nov 29): with two or more pets out, tapping a pet's portrait picks that one (petSel) and the orders go to it
// alone; All (petSel null) orders every pet. One pet: orders go to it, as before. Pets live on your own phone, so in a group
// each player orders only their own pets (nothing travels over the net for an order).
let petSel=null;
function myPets(){return [pet,pet2].filter(Boolean)} // every pet you have out, first pet first (room for more later: the UI takes up to 5)
function petsOrdered(){const all=myPets();if(petSel&&all.indexOf(petSel)<0)petSel=null;return petSel?[petSel]:all}
function petPick(p){petSel=p&&myPets().indexOf(p)>=0&&myPets().length>1?p:null}
const petNm=q=>{const n=q.name||'skeleton';return !q.charm&&q===pet2&&pet&&pet.name===q.name?'second '+n:n};
function petAttack(){
  if(!myPets().length||player.dead)return;const qs=petsOrdered(),t=player.target,who=qs.length>1?'pets':petNm(qs[0]);qs.forEach(q=>{q.hold=false});
  if(t&&!t.dead&&t.kind!=='pet'&&mobs.indexOf(t)>=0){
    // A sleeping mob: your order is obeyed (owner, Dec 6: your call to break your own mez); the hit wakes it as normal.
    // ordered marks it so the pet doesn't drop it for being asleep (updatePetOne). Pets never pick a sleeping mob on their own.
    qs.forEach(q=>{q.ordered=t});
    // One pet: as before. All: every pet goes for it. A picked pet: just that one; sent pins it there, so a second
    // skeleton doesn't wander off to an extra (updatePetOne).
    if(qs.length>1||petSel)qs.forEach(q=>{q.target=t;q.follow=false;q.sent=t});else{pet.target=t;pet.follow=false}
    log('Your '+who+' go'+(qs.length>1?'':'es')+' for '+t.def.name+(t.mez>0?', waking it':'')+'.','#cfc8b2');
  }else log('Your '+who+(qs.length>1?' are':' is')+' ready to fight.','#cfc8b2');
}
function petBackOff(){
  if(!myPets().length||player.dead)return;const qs=petsOrdered();qs.forEach(q=>{q.hold=true;q.target=null;q.follow=true;q.sent=null;q.ordered=null});
  log('Your '+(qs.length>1?'pets back':petNm(qs[0])+' backs')+' off.','#cfc8b2');
}
const RAT_TYPES=['rat','crat','trat','brat','palerat','gnaw']; // Gnawed Ring's rats
const LIFETAP_HEAL=0.85; // Lifetap returns this share of its damage as healing (v0.11.1: was 100%)

/* ---------- Loot ---------- */
const killCoin=lv=>Math.floor((rr(0,3)+lv)*LOOT.coin); // copper a kill pays
// v0.97 (Items lane, owner Nov 27): gear should feel sparse. Normal mobs drop gear rarely; rares one item; named and bosses one item,
// with their own pink only now and then (bad-luck protection), first kill of each named blue or better only if LOOT.firstBlue (off since PT3.7). Numbers in LOOT.
const blueOrGreen=()=>RARES.length?pick(RARES):pick(UNCOMMONS); // some classes have no blue yet: a green stands in
// A named's offer: n items for its pinks list. Rolls the pink chance once per item; the first item of a first kill is blue or better when LOOT.firstBlue is on.
// Any pink offered resets the dry count, otherwise it grows. n = 3 for Malrec's chest (pick one), 1 for everyone else.
// Blue cooldown (v0.217, owner Nov 28: keep blues down now that rares come back every 5 minutes): once a named or rare has
// dropped a blue, it can't drop another for LOOT.blueCD minutes; its blue roll gives a green instead. Same rng() calls as
// before. Real minutes in play (saved, so leaving and coming back counts); the climb sim counts its own game time.
const lootNow=()=>simState.busy?time/60:Date.now()/60000;
function blueReady(type){const t=lootMem.blueAt[type];return !(t>0)||lootNow()-t>=LOOT.blueCD||lootNow()<t}
function blueTaken(type){lootMem.blueAt[type]=lootNow();saveLoot()}
function namedOffer(type,pinks,n){
  const first=!lootMem.first[type],p=LOOT.namedPink+LOOT.pinkStep*(lootMem.dry[type]||0),out=[];let pink=false;
  for(let i=0;i<n;i++){let id=null;
    for(let tries=0;tries<6&&(!id||out.indexOf(id)>=0);tries++){
      const left=pinks.filter(x=>!owned(x)&&out.indexOf(x)<0); // pinks you already have never drop again: you get a normal roll instead
      if(left.length&&rng()<p){id=pick(left)}
      else id=(LOOT.firstBlue&&first&&i===0)||rng()<LOOT.namedBlue&&blueReady(type)?blueOrGreen():pick(UNCOMMONS.length?UNCOMMONS:COMMONS)}
    if(ITEMS[id].rar==='named')pink=true;if(ITEMS[id].rar==='rare')blueTaken(type);out.push(id)}
  lootMem.first[type]=1;lootMem.dry[type]=pink?0:(lootMem.dry[type]||0)+1;saveLoot();return out}
// Brother Malrec's chest (v0.131, owner Nov 27): no choosing. It holds one of his two pinks for your class (weapon or chest piece,
// at random, never one you already have) plus a blue. Run him again for the other pink. With both owned: two blues (or greens).
function malrecChest(){const left=MALREC.filter(id=>!owned(id)),out=[];if(left.length)out.push(pick(left));
  for(let tries=0;out.length<2&&tries<12;tries++){const id=blueOrGreen();if(out.indexOf(id)<0)out.push(id)}
  lootMem.first.malrec=1;saveLoot();return out}
const NAMED_PINKS={gnaw:()=>['gnawring'],ironshell:()=>['ironbracers'],greyfang:()=>['fangring'],prior:()=>['priorcowl'],bellringer:()=>['bellband'],boarboss:()=>['wallowboots']};
// A rare mob's own item (src in items.js): it's the blue a rare drops, unless you already have it (then any blue for your class).
const OWN_ITEM={};Object.keys(ITEMS).forEach(id=>{if(ITEMS[id].src)OWN_ITEM[ITEMS[id].src]=id});
// Journal collection log: the items a named, boss or rare can drop for your class (its pink, its own blue, a boss chest's pinks).
const dropsOf=type=>{const out=[];if(NAMED_PINKS[type])out.push.apply(out,NAMED_PINKS[type]());if(OWN_ITEM[type]&&out.indexOf(OWN_ITEM[type])<0)out.push(OWN_ITEM[type]);
  if(type==='boss1')out.push.apply(out,BOSS1);if(type==='malrec')out.push.apply(out,MALREC);return out.filter(id=>ITEMS[id])};
// Found = it landed in your bags once (saved), or you have it now (worn or in your bags), so saves from before the log still count it.
// The bank is shared by every character on the phone, so it doesn't count: the log is per character.
const gotItem=id=>!!lootMem.got[id]||owned(id);
// Journal areas in the order you meet them. The Skeleton King's data says Dungeon 1 (his old home); he lives in the crypt now.
const JOURNAL_AREAS=['Crossroads','Rat tunnel','Sunken Graveyard','Crypt','Wolfwood','Ruined Chapel','Dungeon 1','Elsewhere'];
const journalArea=type=>type==='boss1'?'Crypt':JOURNAL_AREAS.indexOf(TYPES[type].zone)>=0?TYPES[type].zone:'Elsewhere';
// lootIds (v0.137): the roll itself, for any zone, without handing anything out. rollLoot gives the result to you; the Zone 1
// climb sim (sim.js) calls it with the real area so its drops follow exactly these rules. direct = boss chest items come
// straight back instead of waiting in the chest. Same rng() calls in the same order as before, so the sim numbers don't move.
function lootIds(m,zone,direct){
  const got=[];
  // Beetles (and Ironshell) always drop their shell: tough to kill, so a sure payout. The roll still happens so every
  // later rng() call stays in the same order (sim numbers don't move).
  {const jr=rng();if(jr<LOOT.junk||JUNK[m.type]==='shell')got.push(JUNK[m.type]);}
  if(m.type==='dead'&&rng()<0.3)got.push('rag');
  const cave=zone==='crypt'||zone==='tunnel'||zone==='boarcave'?LOOT.caveX:1,boss=m.def.named||m.type==='boss1'||NAMED_PINKS[m.type]||m.type==='malrec';
  if(!boss&&!m.def.rare){const r=rng(),pc=LOOT.mobCommon+LOOT.mobCommonLv*m.lv,pu=LOOT.mobUnc*cave;
    if(r<pc)got.push(pick(COMMONS));else if(r<pc+pu)got.push(pick(UNCOMMONS));
    if(m.lv>=LOOT.mobRareLv&&rng()<LOOT.mobRare*cave&&RARES.length)got.push(pick(RARES))}
  // Summon keys: only from that area's mobs, in that area (the zone check comes first, so the arena sim rolls nothing extra).
  const key=(KEY_DROPS[zone]&&KEY_DROPS[zone][m.type])||(zone!=='arena'&&KEY_ANY[m.type]);if(key&&rng()<KEY_CHANCE[key])got.push(key);
  if(m.def.rare){const own=OWN_ITEM[m.type];const b=rng()<LOOT.rareMobBlue&&blueReady(m.type);if(b)blueTaken(m.type);got.push(b?(own&&!owned(own)?own:blueOrGreen()):pick(UNCOMMONS))} // a rare always pays one item: green, sometimes its own blue
  if(NAMED_PINKS[m.type])got.push(namedOffer(m.type,NAMED_PINKS[m.type](),1)[0]);
  // The Skeleton King's item waits in his chest; so does Brother Malrec's: one of his two pinks plus a blue (v0.131).
  const toChest=items=>{if(run.chest&&!direct){run.chest.items=items;return}got.push.apply(got,items)};
  if(m.type==='boss1')toChest(namedOffer('boss1',BOSS1,1));
  if(m.type==='malrec')toChest(malrecChest());
  // Enchant orbs (v0.100): rare from normal mobs, likelier from rares, named and bosses, always from Brother Malrec.
  // Never rolled in the arena, so the sim's random rolls (and its numbers) stay exactly as they were.
  if(zone!=='arena'){const orb=m.type==='malrec'||(boss?rng()<LOOT.orbNamed:m.def.rare?rng()<LOOT.orbRare:m.lv>=LOOT.orbMobLv&&rng()<LOOT.orbMob);if(orb)got.push('orb1')}
  return got;
}
function rollLoot(m){
  const got=lootIds(m,zoneId,false);
  got.forEach((id,i)=>giveItem(id,1,i,m.lv)); // gear carries the dropper's level (item levels, v0.214)
  lootPillar(m.x,m.y,got); // a column of light for a blue, a pink or an orb
  if(!logMute)sfxLoot(got,sfxAfterDeath(m)); // sound (js/audio.js): once the death cry has finished: blue/pink gear its rarity sound, orbs and keys their ping
}
// Looks only: a column of light in the drop's colour where it fell (blue or pink), so a good drop reads as a moment.
const PILLAR_RANK={named:3,rare:2,orb:1}; // the best drop sets the colour; an orb gets a shorter column of its own teal
function lootPillar(x,y,ids){const best=ids.map(id=>ITEMS[id]).filter(it=>it&&PILLAR_RANK[it.rar]).sort((p,q)=>PILLAR_RANK[q.rar]-PILLAR_RANK[p.rar])[0];
  if(best&&!logMute){pillars.push({x:x,y:y,col:RAR[best.rar],t:0,life:best.rar==='named'?4:best.rar==='rare'?3:2.2});burst(x,y-6,RAR[best.rar],14,true)}}
// Wizard's Orb auto-disenchant (owner, Nov 29): gear at or under the chosen rarity breaks into dust as it's picked up.
// Never pinks, never a kind you've starred, never during a sim. Worn and enchanted items never come through here.
const autoBreaks=id=>{const it=ITEMS[id],need=LOOT.autoRar[it.rar];return !!(it.slot&&need&&wiz.orb&&wiz.auto>=need&&!wiz.keep[id]&&!simState.busy)};
// Settings, Pick up (owner, Dec 13): leave junk, or junk and white gear, on the ground. Never anything better, never a kind
// you've starred, never during a sim. The orb's auto-disenchant comes first, so whites it would turn to dust still do.
const leftBehind=id=>{const r=ITEMS[id].rar,v=settings.pickUp;return !simState.busy&&!wiz.keep[id]&&(r==='junk'&&(v==='nojunk'||v==='nowhite')||r==='common'&&!!ITEMS[id].slot&&v==='nowhite')};
// keep: a pick the player made on purpose (Brother Malrec's chest) is never auto-broken.
// strict: buying (and the wizard's gift) refuses when bags are full; everything else (loot, picks, chests) waits in inv.over.
let newLoot=false;
function giveItem(id,n,k,lv,keep,strict){
  const it=ITEMS[id];n=n||1;
  if(id==='dust'){inv.dust+=n;return true} // dust is a counter now (save v8), never a bag square
  if(!keep&&autoBreaks(id)){
    if((it.rar==='named'||it.rar==='rare')&&!lootMem.got[id]){lootMem.got[id]=1;saveLoot();log('Journal: '+it.name+' added to your collection.','#ff9de2')}
    const d=dustFor({id:id})*n;inv.dust+=d;
    log('Your orb breaks the '+it.name+' into '+d+' dust.',RAR.orb,'loot');floatText(player.x,player.y-30-(k||0)*8,'+'+d+' dust',RAR.orb);return true}
  if(!keep&&!strict&&leftBehind(id)){log('You leave the '+it.name+'.','#8d8a83','loot');return true}
  let i=it.stack?inv.bags.findIndex(b=>b&&b.id===id):-1;
  if(i>=0)inv.bags[i].n+=n;
  else{i=inv.bags.indexOf(null);if(i<0){sfx('nope');
    if(strict){log('Your bags are full.','#ff8a80');return false}
    const o={id:id,n:n};if(it.slot&&lv)o.l=lv;inv.over.push(o);
    const w=inv.over.length;log('Your bags are full. The '+it.name+' waits for a free square ('+w+' waiting).','#ff8a80');
    banner('Bags full',w+' item'+(w>1?'s':'')+' waiting',RAR[it.rar]||'#ff8a80');floatText(player.x,player.y-30-(k||0)*8,it.name,RAR[it.rar]);return true}inv.bags[i]={id:id,n:n};if(it.slot&&lv)inv.bags[i].l=lv}
  if(!simState.busy)newLoot=true; // the bag mark on your portrait, until you look
  if((zoneId==='dun'||(curArea()&&curArea().instance))&&it.rar!=='junk'&&it.rar!=='key')run.loot.push(it.name);
  // Collection log: remember the first time each named or rare item reaches your bags (never during a sim, which borrows your character).
  if((it.rar==='named'||it.rar==='rare')&&!lootMem.got[id]&&!simState.busy){lootMem.got[id]=1;saveLoot();log('Journal: '+it.name+' added to your collection.','#ff9de2')}
  // Junk and commons stay in the Log; anything better shows in the chat box and gets a banner (v0.37). Bags full shows in both too.
  const good=it.rar!=='junk'&&it.rar!=='common';
  log('You loot: '+it.name+(it.rar==='junk'?'':' ('+it.rar+')'),RAR[it.rar],good?'main':'loot');
  if(good)banner(cap(it.rar)+' drop',it.name,RAR[it.rar]);
  floatText(player.x,player.y-30-(k||0)*8,it.name,RAR[it.rar]);
  return true;
}

// Move waiting loot into free bag squares (called on every inventory save). Same path as a fresh pickup, minus auto-disenchant
// (it already passed that check when it dropped).
function drainOver(){while(inv.over.length){const o=inv.over[0],it=ITEMS[o.id];
  const st=it.stack&&inv.bags.findIndex(b=>b&&b.id===o.id)>=0;if(!st&&inv.bags.indexOf(null)<0)break;
  inv.over.shift();giveItem(o.id,o.n,0,o.l,true)}}

/* ---------- Grave Shroud (the Necromancer's feign, owner Dec 11) ---------- */
// Weaker than a true Feign Death on purpose: he lies down for a fixed time and every mob fighting him turns on his pet,
// but nothing forgets him. Each of those mobs keeps his hate in m.shr; while he lies there, any hate he picks up (a DoT
// ticking) goes into m.shr too, and the pet holds his hate plus its own, so the total a mob has stays the same (the host
// in multiplayer sees no drop). When it ends (time's up, he moves, casts, or the pet dies) they get their old hate back and
// whatever the pet earned meanwhile is dropped: they come straight back to him.
function shroudStart(a){player.cast=null;player.tx=null;player.sit=false;player.fd=a.shroud;player.shroud=1;player.fdKeep=null;player.fdStand=0;player.fdStill=0;
  const on=fightingMe();
  on.forEach(m=>{m.shr={p:m.threat.p,pet:m.threat.pet};m.threat.pet+=m.threat.p+1;m.threat.p=0;if(!m.petT)m.petT=pet||pet2;floatText(m.x,m.y-26,'→ '+petName(),'#8fa384',0,'small')});
  burst(player.x,player.y-4,a.col,12,true);selfSpell(player,'shroud',12); // drawn his own way: grave dust, no sparks (js/anim.js)
  log('You sink into a '+a.name+'.'+(on.length?' Your foes turn on your '+petName()+' for '+a.shroud+'s.':''),'#8fa384');}
// Every tick while it's on (js/update.js): ends it when he gets up or the pet is gone, else keeps his new hate parked.
function shroudTick(){if(!player.shroud)return;
  if(player.dead>0||!(player.fd>0)||!(pet||pet2)){shroudEnd(player.dead>0?'dead':!(pet||pet2)?'pet':'up');return}
  mobs.forEach(m=>{const s=m.shr;if(!s||m.dead||!m.threat||!(m.threat.p>0))return;s.p+=m.threat.p;m.threat.pet+=m.threat.p;m.threat.p=0})}
function shroudEnd(why){if(!player.shroud)return;player.shroud=0;if(player.pose&&player.pose.ab==='shroud')player.pose=null; /* up at once */if(player.fd>0)player.fd=0;let n=0;
  mobs.forEach(m=>{const s=m.shr;if(!s)return;m.shr=null;if(m.dead||!m.threat||why==='dead')return;
    m.threat.p+=s.p;m.threat.pet=(pet||pet2)?s.pet:0;if(m.state==='chase')n++});
  if(why==='dead')return;
  log((why==='pet'?'Your '+petName()+' is gone. ':'')+'The shroud lifts.'+(n?' Your foes turn back to you.':''),'#8fa384');}

/* ---------- Casting ---------- */
// Returns true if the spell started. "quiet" skips spam messages during hold-to-repeat.
function cast(a,quiet){
  if(!a||player.dead)return false;
  if(horse.on)horseOff('cast'); // no mounted combat (M1): any spell or attack gets you off your horse first
  if(player.stunT>0){if(!quiet)log('You are stunned!','#ffd27a');return false} // the Bellringer's Toll (v0.63)
  if(player.lvl<a.lvl){if(!quiet)log(a.name+' unlocks at level '+a.lvl+'.','#9aa');return false}
  // Bard: tapping a song that's playing stops it right away (no cost, no wait).
  if(a.kind==='song'&&songOn(a.id)){player.songs=player.songs.filter(id=>id!==a.id);log('You stop playing '+a.name+'.','#9aa');return true}
  const own=player.cds[a.id]||0;
  // Tapping the spell that's already queued cancels it (a different spell just swaps in).
  if(!quiet&&player.queued&&player.queued.a===a&&(own>0||player.cast||player.gcd>0)){player.queued=null;log(a.name+' unqueued.','#9aa','fight');return false}
  const free=a.kind==='pet'&&player.freeSummon; // Magician's Rebirth: the next summon is instant and free
  if(own>0&&!free){if(!quiet){if(own<1)player.queued={a:a,until:time+2};else{sfx('nope');log(a.name+' is ready in '+Math.ceil(own)+'s.','#9aa','fight');floatText(player.x,player.y-24,a.short+' '+Math.ceil(own)+'s','#9aa')}}return false}
  // WAR2: a stance toggle (Warrior) flips back to Battle Stance on a second tap.
  if(a.toggle&&player.buffs[a.buff]>0){player.buffs[a.buff]=0;player.cds[a.id]=cdFor(a);log('You drop into Battle Stance.','#c8b07a');return true}
  // offGcd (WAR2, Shield Bash, the stance): fires the moment you tap it, even inside the global wait, and doesn't add to it.
  if(player.cast||(player.gcd>0&&!a.offGcd)){if(!quiet){player.queued={a:a,until:time+2};}return false}
  if(a.mana&&player.mp<manaCost(a)&&!free){if(!quiet){sfx('nope');log('Not enough mana for '+a.name+'.','#ff8a80')}return false}
  let t=null;
  // Lying in Grave Shroud: any spell or attack gets you up (and ends it); lying in a real Feign Death you have to move.
  if(player.fd>0&&a.kind!=='feign'){if(player.shroud)shroudEnd('cast');else{if(!quiet)log('You are playing dead. Move to get up.','#9aa');return false}}
  // Rogue: attacking from Hide with your main attack opens with Backstab when it's ready.
  if(hidden()&&a===ABI[loadout[0]]&&ABI.backstab&&a.melee&&!(player.cds.backstab>0)&&player.lvl>=ABI.backstab.lvl)a=ABI.backstab;
  if(a.kind==='stealth'&&hidden()){if(!quiet)log('You are already hidden.','#9aa');return false}
  if(a.kind==='stealth'&&fightingMe().length){if(!quiet)log("You can't hide while something is fighting you. Try Evade first.",'#9aa');return false}
  if(a.kind==='evade'&&!fightingMe().length){if(!quiet)log('Nothing is fighting you.','#9aa');return false}
  if(a.kind==='petheal'&&(!pet||pet.charm||pet.img==='blade')){if(!quiet)log('You have no pet to mend.','#9aa');return false}
  if(a.shroud&&!(pet||pet2)){if(!quiet)log('You need a pet out for '+a.name+'.','#9aa');return false} // nothing to hand them to: no cost, no cooldown
  if((a.kind==='detonate'||a.kind==='petbuff')&&(!pet||pet.charm)){if(!quiet)log('You need a pet out for '+a.name+'.','#9aa');return false}
  if(a.kind==='crescendo'&&!(player.songs&&player.songs.length)){if(!quiet)log('Play a song first.','#9aa');return false}
  // Divine Aura: nothing can hurt you, but you can't attack either (heals and buffs still work).
  if(player.buffs.aura>0&&!/^(heal|hot|buff)$/.test(a.kind)){if(!quiet)log("You can't attack inside Divine Aura.",'#9aa');return false}
  if(a.hpCost&&player.hp<=maxHP(player.lvl)*a.hpCost+1){if(!quiet)log('Not enough health for '+a.name+'.','#ff8a80');return false}
  if(a.kind==='cleave'&&!mobs.some(m=>!m.dead&&dist(m,player)<=a.radius+pad(m))){if(!quiet)log('No enemies close enough to '+a.name+'.','#9aa');return false}
  // Reaping Cleave (Shadow Knight fork) needs two or more mobs next to you; Rending Blow needs your target next to you.
  if(a.need2&&mobs.filter(m=>!m.dead&&dist(m,player)<=a.radius+pad(m)).length<2){if(!quiet)log(a.fork+' needs two or more enemies next to you.','#9aa');return false}
  if((a.single||a.needT)&&!(player.target&&!player.target.dead&&dist(player.target,player)<=a.radius)){if(!quiet)log(a.fork+' needs your target next to you.','#9aa');return false}
  if((a.kind==='heal'||a.kind==='hot'||a.ally)&&allyPicked()&&!allyReach(quiet))return false; // healing your partner (or an ally:1 buff like Thornskin): in range and in sight
  if(a.tgt){
    t=player.target;
    // Settings "Mez: Nearest add" (Dec 6; default "My target"): Mesmerize goes on the closest awake mob coming at you that you
    // are NOT fighting, so you can keep hitting your target. With no extra mob around, it uses your target. Your target never changes.
    let picked=false;
    if(a.kind==='mez'&&settings.mezPick==='near'){const ex=mobs.filter(m=>!m.dead&&m.state==='chase'&&!(m.mez>0)&&m!==player.target&&!m.def.boss&&dist(m,player)<=a.range).sort((x,y)=>dist(x,player)-dist(y,player))[0];if(ex){t=ex;picked=true}}
    // Smart targeting: no target means the nearest enemy, preferring one already in range.
    if(!picked&&(!t||t.dead)){t=nearestMob(a.range)||nearestMob(150);if(t)player.target=t;}
    if(!t){if(!quiet)log('No enemy nearby.','#9aa');return false}
    if(dist(player,t)>a.range+(a.melee?pad(t):0)){if(!quiet){log('Out of range. Move closer.','#ff8a80');floatText(player.x,player.y-24,'Out of range','#ff8a80')}rangeShow=0.8;rangeR=a.range;return false}
    if(!sightClear(player,t)){if(!quiet){log("You can't see your target from here.",'#ff8a80');floatText(player.x,player.y-24,'Not in sight','#ff8a80')}return false} // v0.126: no casting through walls
    if(a.dash&&!dashPlan(t)){if(!quiet){log("There's no way through to "+t.def.name+'.','#ff8a80');floatText(player.x,player.y-24,'No way through','#ff8a80')}return false}
    // Backstab only works from behind, from Hide, or on a target that isn't watching (owner, Dec 17; replaces PN1's half hit from the front).
    if(a.kind==='backstab'&&!backstabOpen(t)){if(!quiet){log('Get behind '+t.def.name+' to Backstab, or open from Hide.','#ff8a80');floatText(player.x,player.y-24,'Get behind it','#ff8a80')}return false}
    if(a.undeadOnly&&!isUndead(t)){if(!quiet){log(a.name+' only works on the undead.','#ff8a80');floatText(player.x,player.y-24,'Undead only','#ff8a80')}return false}
    if((a.kind==='mez'||a.kind==='charm')&&t.def.boss){if(!quiet)log(cap(t.def.name)+' can not be '+(a.kind==='mez'?'mesmerized':'charmed')+'.','#ff8a80');return false}
    if(a.kind==='charm'&&(t.def.named||t.lv>player.lvl)){if(!quiet)log('Charm only works on ordinary mobs your level or lower.','#ff8a80');return false}
    // Your own charmed pet as the target: attacking it breaks the charm (breakCharm), and the spell goes on at the freed mob.
    if(charmOf(t)){if(a.kind==='charm'){if(!quiet)log(cap(t.def.name)+' is already charmed.','#9aa');return false}
      if(quiet)return false; // auto-cast never breaks a charm on its own
      t=breakCharm([pet,pet2].find(p=>p&&p.charm===t));if(!t||t.dead){player.target=null;return false}player.target=t}
    if(t.x!==player.x)player.dir=t.x>player.x?1:-1;
  }
  if(player.sit)player.sit=false;
  // Ranger's Rapid Fire doubles the speed of Shoot; the Bard's Chant of Blades makes melee 25% faster.
  if(!a.offGcd)player.gcd=a.noGcd?0:GCD*(a.shot&&player.buffs.rapid>0?HASTE.rapid:1)*(a.melee?songKind('haste')?tempoX():1-(1-HASTE.chant)*teamSong('haste'):1); // teamSong: a Bard in your group plays it (js/net.js) // noGcd (v0.175, Rebuke): doesn't cost you a swing
  // Main attack sets up your next skill (PASS1a, owner Dec 16; C.combo in js/data/classes.js): after Palm Strike or Flying Kick the
  // Monk's next skill has the short wait. On or off, never stored up; the skill that used it can't set it up again.
  if(C.combo&&!a.noGcd&&!a.offGcd){if(player.quick>time&&a.id!==C.combo.main){player.gcd*=C.combo.gcd/GCD;player.quick=0}else if(C.combo.by.includes(a.id))player.quick=time+C.combo.t}
  // Using anything but Hide brings you out of hiding (Backstab still gets its stealth bonus).
  const fromHide=hidden();if(a.kind!=='stealth')unhide();
  if(free){player.freeSummon=0;applyAbility(a,t,fromHide);log('Rebirth: your summon comes instantly, at no cost.','#ff9a4a');return true}
  const grace=graceTake(a); // PASS2 Cleric
  if(a.cast<=0){player.mp-=manaCost(a)*(grace?grace.mx:1);player.cds[a.id]=cdFor(a);
    if(a.charges&&!(player.spareT>0)){player.spareT=cdFor(a);player.cds[a.id]=0.6} // Double Hop (Ranger fork): a second hop waits in store
    applyAbility(a,t,fromHide);return true}
  player.tx=null; // cast-time spells stop a tap-to-move walk
  player.cast={a:a,t:t,time:0,spd:grace?grace.spd:1,mx:grace?grace.mx:1};
  return true;
}
const castSlot=(i,quiet)=>{const a=ABI[loadout[i]];if(a&&!quiet)player.held=null;return a?cast(a,quiet):false}; // a spell you tap lets Auto go on a held target (autoNext, js/update.js) // empty slots do nothing
// Every targeted spell can be resisted. Even-level mobs resist 5% of the time, +10% per level above you,
// down to 2% for much lower mobs. A resist still costs the mana. There are no fizzles.
const resistAt=d=>Math.max(0.02,Math.min(0.9,0.05+(d>0?d*0.10:d*0.015))); // d = mob level minus yours (the spell card reads it too)
function resistChance(m){return resistAt(m.lv-player.lvl)}
// Roots, snares and DoTs last longer on lower-level mobs and shorter on higher ones.
const durX=d=>Math.max(0.25,Math.min(1.5,1-0.15*d)); // d = mob level minus yours
const durMult=m=>durX(m.lv-player.lvl);
function applyAbility(a,t,fromHide){
  const before={hp:player.hp,x:player.x,y:player.y,pet:pet&&!pet.charm?{x:pet.x,y:pet.y}:null};
  const wait=moveWait(a,pet);gapMelee=a.melee?1:0;let r;try{r=applyAbilityCore(a,t,fromHide)}finally{gapMelee=0}moveHold(wait);boltHold(); // a spell bolt keeps its sparks until it lands (looks only, js/anim.js)
  if(r==='miss')return;
  pinkTricks(a,t,before);
}
// One hit of a multi-hit move: does it land? A miss shows on that hit alone (PN1). Single-hit moves roll once in applyAbilityCore.
function hitLands(m,a){if(a.sure||!((a.hits||1)>1)||rng()>=resistChance(m))return true;
  floatText(m.x,m.y-18,a.melee?'MISS':'RESIST',a.melee?'#cfd6e0':'#c8a0ff');
  log(a.melee?'You miss '+m.def.name+' with '+a.name+'.':cap(m.def.name)+' resists your '+a.name+'!',a.melee?'#9aa':'#c8a0ff',a.melee?'fight':'main');engage(m);return false}
// Follow-up hits waiting to land (Rogue Stab's second dagger). Skipped if the mob died or left (zone change).
let lateHits=[];
function tickLateHits(dt){if(!lateHits.length)return;
  for(const h of lateHits)h.wait-=dt;
  const due=lateHits.filter(h=>h.wait<=0);lateHits=lateHits.filter(h=>h.wait>0);
  for(const h of due){let t=h.t;
    if(h.list){const L=h.list.filter(o=>!o.dead&&mobs.includes(o));t=L[h.h%Math.max(1,L.length)]} // Whirling Flurry: the punches go round the mobs that are still there
    if(h.swap&&h.t&&!h.t.dead){const o=mobs.filter(m=>m!==h.t&&!m.dead&&m.state==='chase'&&m.hp<h.t.hp&&dist(m,player)<=18+pad(m)).sort((p,q)=>dist(p,player)-dist(q,player))[0];if(o)t=o}
    if(!t||t.dead||!mobs.includes(t)||!hitLands(t,h.a))continue;
    hitBonus=h.bon?time:-1;gapMelee=h.a.melee?1:0;hitMob(t,abVal(h.a,'dmg')*rr(ROLL.hit[0],ROLL.hit[1])*(1-t.def.armor)*h.mult,'direct',h.a.name);gapMelee=0}}
// Main-attack passives (PASS2, owner Dec 18: "not too much, but that extra spice and flair"; C.pass in js/data/classes.js).
// Every one has a hard cap; BAL2 tunes the numbers. player.pb = the build-up (the three marks by your character, js/render.js).
const PASS_FADE=10; // build-ups fade if you stop using your main attack for this long
function passHit(a){const P=C.pass;if(!P||a.id!==P.main||!P.max||P.kind==='stack'||P.kind==='pulse'||P.kind==='steal')return;player.pbT=time;
  if(P.kind==='note'){player.pb=(player.pb||0)+1;if(player.pb>=P.max){player.pb=0;player.noteUp=1;if(!logMute){songNotes(a,1);sfxKind('note')}}return}
  const was=player.pb||0;player.pb=Math.min(P.max,was+1);if(player.pb>=P.max&&was<P.max&&!logMute&&P.kind!=='grace')burst(player.x,player.y-14,P.col,6,true)}
// BAL2 (owner, Dec 19 23:07, his pick A): the Shaman's Jab makes each of your poisons on the target tick once more, at P.x of a
// tick, up to P.max poisons. The poisons' own clocks don't move (so it never speeds them up), it's an extra hit on top.
function passPulse(a,t){const P=C.pass;if(!P||P.kind!=='pulse'||a.id!==P.main||!t||t.dead)return;
  const ds=t.dots.filter(d=>!d.pet&&d.dmg>0).slice(0,P.max);if(!ds.length)return;
  const all=t.dots.filter(o=>!o.pet).reduce((n,o)=>n+(o.cnt||1),0);
  ds.forEach(d=>{if(t.dead)return;const sx=C.dotStack?1+C.dotStack*(all-(d.cnt||1)):1;hitBonus=time;hitMob(t,d.dmg*sx*P.x*rr(ROLL.soft[0],ROLL.soft[1]),'dot',d.name||'Poison')})}
// WAR2: a Warrior in Defensive Stance builds double threat with every hit.
const defThreat=()=>C.defThreat&&player.buffs.stance>0?C.defThreat:1;
function passMult(a,t){const P=C.pass;if(!P||a.id!==P.main||!t)return 1;
  if(P.kind==='open')return player.buffs.stance>0?1:P.x;
  if(P.kind==='far'){const f=Math.max(0,Math.min(1,(dist(player,t)-18)/Math.max(1,a.range-18)));return 1+P.x*f}
  if(P.kind==='stack'){const ids=new Set();t.dots.forEach(d=>{if(!d.pet)ids.add(d.id)});return 1+P.x*Math.min(P.max,ids.size+(t.aslow>0?1:0))}
  return 1}
// A light attack slow from a hit (Mind Lash, BAL2 Dec 20). Skipped while a stronger slow (Slow Mind, Drowsy) is on,
// so it never waters one down.
function hitSlowOn(t,h){if(t.aslow>0&&(t.aslowX||MOBX.aslow)>h.x)return;
  t.aslow=Math.max(t.aslow||0,h.dur*durMult(t));t.aslowX=h.x;t.slowCast=0} // swings only, never casts
// Cleric's Grace, spent by a direct heal as it starts: quicker (cast clock runs faster) and cheaper.
function graceTake(a){const P=C.pass;if(!P||P.kind!=='grace'||a.kind!=='heal'||!(player.pb>0))return null;const n=player.pb;player.pb=0;return {spd:1/Math.max(0.2,1-P.spd*n),mx:1-P.mana*n}}
function applyAbilityCore(a,t,fromHide){
  animPlayer(a,t); // looks only (js/anim.js): the body's attack or cast pose
  sfxCast(a); // sound (js/audio.js): the spell's school release, at its own pitch (weapon moves and songs: none)
  netCast(a,t); // multiplayer: the others see the move: pose, beam, swing arc (js/net.js; does nothing when not connected)
  const L=player.lvl;let mult=(a.melee||a.bow?meleeMult():spellMult())*(a.melee&&player.buffs.stance>0&&player.stanceHit?player.stanceHit:1);
  if(a.hpCost){const c=Math.round(maxHP(L)*a.hpCost);player.hp=Math.max(1,player.hp-c);floatText(player.x,player.y-20,'-'+c,'#a3252f');log(a.name+' costs you '+c+' health.','#c87a80')}
  // A Backstab from Hide never misses: they didn't see you coming.
  // An Evaded mob counts as an ambush too: Evade, then Backstab.
  if(a.kind==='backstab'&&t&&t.lost>0)fromHide=true;
  // PN1 (owner, Dec 14): a move with several hits (Stab, Flurry, Hundred Fists, Crane Kick) rolls each hit on its own
  // (hitLands, above) instead of one roll for all of them: same average damage, no all-or-nothing swings.
  if(a.tgt&&a.kind!=='taunt'&&!a.sure&&!(a.kind==='backstab'&&fromHide)&&!((a.hits||1)>1)&&rng()<resistChance(t)){
    floatText(t.x,t.y-18,a.melee?'MISS':'RESIST',a.melee?'#cfd6e0':'#c8a0ff');
    log(a.melee?'You miss '+t.def.name+' with '+a.name+'.':cap(t.def.name)+' resists your '+a.name+'!',a.melee?'#9aa':'#c8a0ff',a.melee?'fight':'main');engage(t);return 'miss';}
  passHit(a); // PASS2: a main attack that lands builds up
  passPulse(a,t); // BAL2: Shaman's Jab ticks every poison once more
  if(C.combo&&C.combo.cut&&a.id===C.combo.main)for(const k in C.combo.cut)if(player.cds[k]>0)player.cds[k]=Math.max(0,player.cds[k]-C.combo.cut[k]); // BAL2: Palm Strike shaves Flurry's cooldown
  // Ability field interrupt:1 (Wizard's Freeze, owner Nov 29): landing it breaks off the target's cast, like a stun does.
  // A resisted one doesn't. On a guest's copy of a host monster the host breaks the cast (js/net.js authIn, 'brk').
  if(a.interrupt&&t){if(t.mirror)netSend({t:'fx',l:[[t.nid,'brk',1]]});else interruptCast(t)}
  if(a.kind==='nuke'||a.kind==='stun'){
    // Druid (PASS1a, owner Dec 16): Thornlash bites harder on an enemy you hold. The bigger one counts, they don't add up.
    let bon=0;if(a.vsRoot&&t.root>0){mult*=a.vsRoot;bon=1;if(!logMute)burst(t.x,t.y-6,'#c8f08a',10,true)}else if(a.vsSnare&&(t.snare>0||t.aslow>0||t.chill>0)){mult*=a.vsSnare;bon=1} // HITNUM2: the bonus shows as an orange number, no ROOTED/SNARED word (the root keeps its small burst); tangled/snared, attack-slowed or chilled all count (PLAY3.1: 15%)
    if(a.battleX&&!(player.buffs.stance>0)){mult*=a.battleX;bon=1} // WAR2: Shield Bash hits harder in Battle Stance
    {const pm=passMult(a,t);mult*=pm;if(pm>1.001)bon=1} // PASS2: Warrior out of stance, Ranger at range, Shaman per poison
    hitBonus=bon?time:-1; // HITNUM2: the hits below (and the late ones) show orange
    if(a.dash)dashTo(t); // Monk's Flying Kick: leap in first
    // Crane Kick (Monk fork): the landing stuns every mob around you. Tiger Leap: the kick comes back if this mob dies soon.
    if(a.crane)mobs.filter(m=>!m.dead&&dist(m,player)<=a.craneR+pad(m)).forEach(m=>{m.stun=Math.max(m.stun||0,a.crane*(m.def.boss?0.5:1)*durMult(m));m.mez=0;floatText(m.x,m.y-26,'STUN','#9fb8e0')});
    if(a.tiger)t.tiger=a.tiger;
    if(a.hitSlow&&!t.dead)hitSlowOn(t,a.hitSlow); // Mind Lash's light attack slow (BAL2, Dec 20)
    // Owner (Nov 28): a Ranger with no bow throws a rock for Shoot (looks only, same hit); bare-handed hits show no sparkles.
    const rock=a.shot&&!hasBow(),bare=rock||a.melee||a.shot; // owner (Nov 28): no generic hit sparkles on any weapon hit (punch, sword, rapier, arrow, rock); each attack gets its own impact look later
    const arrow=a.shot&&!rock; // with a bow: a real arrow flies from the bow at the release (owner, Nov 28), not a line
    // Spells fly as a bolt from the staff head to the target (looks only, js/anim.js spellBolt); weapon throws keep the line.
    const spin=a.id==='knife'&&p8Own(CLS,'knife'); // the Rogue's knife: a real one in the air, not a line (js/anim.js knifeToss)
    if(a.beam&&a.id==='throw'){if(!logMute)stoneToss(t)}else if(spin){if(!logMute)knifeToss(t)}
    else if(a.beam&&!rock&&!arrow&&!(isSpellBolt(a)&&(boltNew=spellBolt(player,t,a.beam,glowLv(a)))))beams.push({x1:player.x,y1:player.y-8,x2:t.x,y2:t.y-6,t:0,col:a.beam});
    if(rock&&!logMute)rockToss(t);if(arrow&&!logMute)arrowFly(t);
    hitBurst(t.x,t.y-6,a.beam||a.col,6,bare);
    let x=a.undead&&isUndead(t)?a.undead:1;
    // Shatter: huge on a frozen (rooted) mob and breaks the freeze; weak on anything else.
    if(a.shatter){if(t.root>0){t.root=0;floatText(t.x,t.y-28,'SHATTER!','#e6f6ff',true);burst(t.x,t.y-6,'#e6f6ff',16,true)}else x*=0.35}
    // Flurry: several quick hits in a row.
    if(a.spread){ // Whirling Flurry (Monk fork): the punches go round every mob next to you, your target first
      const list=[t].concat(mobs.filter(m=>m!==t&&!m.dead&&dist(m,player)<=a.spread));
      // v0.245 (owner: every punch shown must really land): with a beat, each punch lands on its own frame, picking its mob then
      if(a.beat)a.beat.forEach((w,h)=>lateHits.push({t,wait:w,a,mult,list,h,bon}));
      else for(let h=0;h<a.hits;h++){const m=list.filter(o=>!o.dead)[h%Math.max(1,list.filter(o=>!o.dead).length)];if(!m)break;if(hitLands(m,a)){hitBonus=bon?time:-1;hitMob(m,abVal(a,'dmg')*rr(ROLL.hit[0],ROLL.hit[1])*(1-m.def.armor)*mult,'direct',a.name)}}}
    // Rogue Stab (owner, Nov 28): with a beat, each hit lands that many seconds after the press (lateHits, ticked in update),
    // each with its own damage roll, crit and number, so the two daggers read as two blows. The beats are the pose's hit
    // frames, so number, damage and impact all land exactly on the jab and on the down stab (owner, v0.241).
    // v0.319 (owner, Nov 30): Stab's second dagger goes to another enemy right next to you with less health left than your
    // target (swap), so weak fast adds that rush the Rogue get stabbed; in an even fight both daggers stay on your target.
    else if(a.beat){a.beat.forEach((w,i)=>lateHits.push({t,wait:w,a,mult:mult*x,swap:a.swap2&&i===a.beat.length-1,bon}))}
    else for(let h=0;h<(a.hits||1)&&!t.dead;h++)if(hitLands(t,a)){hitBonus=bon?time:-1;hitMob(t,abVal(a,'dmg')*rr(ROLL.hit[0],ROLL.hit[1])*(1-t.def.armor)*mult*x,a.shatter?'shatter':'direct',a.name)}
    // Throwing Knife bounce (owner, Nov 30: the Rogue's answer to adds like Gnawbone's rats): the knife skips on to the
    // nearest a.bounce.n other mobs already fighting you (never pulls a pack: it's the Rogue's pull) within a.bounce.r of the target, each hit for a.bounce.x of the damage.
    if(a.bounce){let from=t;mobs.filter(m=>m!==t&&!m.dead&&!m.vanished&&m.threat&&m.threat.p>0&&dist(m,t)<=a.bounce.r).sort((p,q)=>dist(p,t)-dist(q,t)).slice(0,a.bounce.n).forEach((m,i)=>{
      if(spin){if(!logMute)knifeHop(from,m,i);if(player.swing)player.swing.hop=(i+1)*KNIFE_HOP}
      else if(a.beam)beams.push({x1:from.x,y1:from.y-6,x2:m.x,y2:m.y-6,t:0,col:a.beam});from=m;
      hitBonus=bon?time:-1;hitMob(m,abVal(a,'dmg')*a.bounce.x*rr(ROLL.hit[0],ROLL.hit[1])*(1-m.def.armor)*mult,'direct',a.name)})}
    if(a.melee)bladesong(t); // Bladesong (Bard fork): melee also nicks a mob beside the target
    if(a.weak&&!t.dead)weaken(t,a.weak,a.weakT); // Judgment (Cleric fork)
    // Living Bomb (Wizard fork): burns, then explodes onto everything near it (forkOnDeath sets it off early if the mob dies).
    if(a.bombDot&&!t.dead){t.dots=t.dots.filter(d=>d.id!=='bomb');t.dots.push({id:'bomb',name:'Living Bomb',t:9,next:3,dmg:at(a.bombDot,a)*mult,boom:at(a.bombBoom,a)*mult,r:a.bombR})}
    if(a.knock&&!t.dead&&!t.def.boss)knockBack(t,a.knock); // Dragon Strike
    if(a.petHeal&&pet&&!pet.charm){const h=Math.round(at(a.petHeal,a)*mult);pet.hp=Math.min(pet.maxhp,pet.hp+h);floatText(pet.x,pet.y-20,'+'+h,'#7dffa6')} // Elemental Lash
    // Chill: each Frost Bolt slows a bit more (up to 4 stacks), wearing off 8s after the last one.
    if(a.chill&&!t.dead){t.chill=Math.min(MOBX.chillMax,(t.chill||0)+1);t.chillT=MOBX.chillT}
    // Blind (Rogue fork): a long sleep that any damage breaks, but only when another mob is fighting too (park it out of the fight).
    // v0.163: alone, or on a boss, it is the normal Gouge stun, so the Gouge-then-Backstab combo and the boss interrupt still work.
    const blindOk=a.blind&&!t.def.boss&&mobs.some(m=>m!==t&&!m.dead&&m.state==='chase'&&!(m.mez>0));
    if(a.kind==='stun'&&!t.dead&&blindOk){
      t.mez=at(a.dur,a)*durMult(t);t.stun=0;t.mezDeep=0;if(pet&&pet.target===t)pet.target=null;floatText(t.x,t.y-26,'BLIND','#c9a227');log(cap(t.def.name)+' is blinded ('+Math.round(t.mez)+'s). Any damage breaks it.','#c9a227')}
    else if(a.kind==='stun'&&!t.dead){t.stun=(a.blind?at(BASE_AB[a.id].dur,a):at(a.dur,a))*durMult(t)*(a.defStun&&player.buffs.stance>0?a.defStun:1);log(cap(t.def.name)+' is stunned ('+t.stun.toFixed(1)+'s).','#9fb8e0')}
    if(a.kidney){player.kidney=a.kidney;player.kidneyT=15} // Kidney Shot: the next 2 Backstabs work from any side
    // Shield Sweep (Warrior fork): every other mob in front of you takes the hit and a shorter stun.
    if(a.sweep){mobs.filter(m=>m!==t&&!m.dead&&dist(m,player)<=a.sweep+pad(m)&&(m.x-player.x)*player.dir>=-4).forEach(m=>{hitMob(m,abVal(a,'dmg')*rr(ROLL.hit[0],ROLL.hit[1])*(1-m.def.armor)*mult,'direct',a.name);if(!m.dead){m.stun=at(a.dur,a)*a.sweepX*durMult(m);m.mez=0}})}
    // Shatter Burst (Wizard fork): splashes onto every mob near the target and chills them.
    if(a.burstR){mobs.filter(m=>m!==t&&!m.dead&&dist(m,t)<=a.burstR).forEach(m=>{hitMob(m,abVal(a,'dmg')*a.burstX*rr(ROLL.hit[0],ROLL.hit[1])*(1-m.def.armor)*mult,'direct',a.name);if(!m.dead){m.chill=Math.min(MOBX.chillMax,(m.chill||0)+1);m.chillT=MOBX.chillT}})}
  }else if(a.kind==='heal'){const hc=!a.full&&rng()<critChance(); // heals can crit too (owner, Nov 28)
    const h=a.full?Math.ceil(maxHP(L)-player.hp):Math.round(abVal(a,'heal')*rr(ROLL.soft[0],ROLL.soft[1])*mult*(hc?CRIT.x:1));
    if(netHealAlly(a,a.full?0:h)){if(a.holy)holyPulse(abVal(a,'heal')*mult*a.holy,a.name);return} // your partner is picked: it lands on them
    if(a.overShield){const over=player.hp+h-maxHP(L);if(over>0){player.vshield=Math.round(over);player.vshieldT=8;floatText(player.x+6,player.y-30,'shield '+Math.round(over),'#a0d890')}} // Verdant Touch (Druid fork)
    player.hp=Math.min(maxHP(L),player.hp+h);floatText(player.x,player.y-22,'+'+h,'#7dffa6',hc);netShowHeal(net.myId,h);burst(player.x,player.y-6,a.col,12,true);if(p8Casts(CLS,a.id)&&(PLAYER_DIRS[CLS].arm.cs||{})[a.id]&&PLAYER_DIRS[CLS].arm.cs[a.id].faint)parts.length-=9; /* Salve: he patches himself up, a few specks, no holy shower (owner, Dec 16); still rolled */if(dullCast(CLS,a.id))parts.length-=12; /* Bandage: cloth, no sparks at all */log(a.name+(hc?' crits and':'')+' heals you for '+h+'.','#7dffa6','fight');
    if(a.holy)holyPulse(Math.max(abVal(a,'heal')*mult,h)*a.holy,a.name);}
  else if(a.kind==='hot'&&netHotAlly(a,at(a.dur,a),abVal(a,'heal')*mult)){}
  else if(a.kind==='hot'){player.hots=(player.hots||[]).filter(o=>o.id!==a.id);player.hots.push({id:a.id,name:a.name,t:at(a.dur,a),next:HOT_TICK,heal:abVal(a,'heal')*mult,holy:a.holy||0,holyAll:a.holyAll||0});if(a.ward)player.ward=at(a.dur,a);/* Warding Renew: blocks the next big hit while it lasts */burst(player.x,player.y-6,a.col,10,true);log(a.name+' is on you ('+Math.round(at(a.dur,a))+'s).','#7dffa6');}
  else if(a.kind==='root'){t.root=at(a.dur,a)*durMult(t);t.rootBrk=a.brk||0;/* Rootgrip holds better than the others (PASS1a) */burst(t.x,t.y,a.col,8);log(cap(t.def.name)+' is held by roots ('+Math.round(t.root)+'s).','#c8b07a');engage(t);}
  else if(a.kind==='snare'){if(a.dmg){if(a.beam&&!a.bow&&!(isSpellBolt(a)&&(boltNew=spellBolt(player,t,a.beam,glowLv(a)))))beams.push({x1:player.x,y1:player.y-8,x2:t.x,y2:t.y-6,t:0,col:a.beam});if(a.bow&&!logMute){if(hasBow())arrowFly(t,a.beam);else ensnareToss(t)}hitMob(t,abVal(a,'dmg')*rr(ROLL.hit[0],ROLL.hit[1])*(1-t.def.armor)*mult,'direct',a.name);if(t.dead)return}
    t.snare=at(a.dur,a)*durMult(t);if(a.aslow){t.aslow=t.snare;t.aslowX=(a.defSlowX&&player.buffs.stance>0?a.defSlowX:a.slowX)||MOBX.aslow;t.slowCast=a.swingOnly?0:1;t.deepSlow=a.deepSlow||0;if(a.drain)player.drainM={m:t,x:a.drain}} /* Deep Slow, Mind Drain (Enchanter forks) */{const n0=parts.length;burst(t.x,t.y,a.col,8);if(a.bow&&!hasBow())parts.length=n0} /* a thrown stone: same rolls, no teal specks on the body (owner, v0.245) */log(cap(t.def.name)+' is slowed by your '+a.name+' ('+Math.round(t.snare)+'s).','#9fd0d0');engage(t);
    // Clinging Darkness: the snare also ticks like a DoT for as long as it holds (its own id, so it stacks with Plague).
    if(a.dot){t.dots=t.dots.filter(d=>d.id!==a.id);t.dots.push({id:a.id,name:a.name,t:t.snare,next:DOT_TICK,dmg:abVal(a,'dot')*mult*(a.defDot&&player.buffs.stance>0?a.defDot:1)})}
    // Thornsnare (Druid fork): thorns tick while the mob walks (update.js skips the tick while it stands and swings).
    if(a.thorns){t.dots=t.dots.filter(d=>d.id!=='thorns');t.dots.push({id:'thorns',name:'Thornsnare',t:t.snare,next:DOT_TICK,dmg:at(a.thorns,a)*mult,walk:1})}
    // Tangle Field: every other mob near the target is snared too, for a shorter time.
    if(a.splash){let n=0;mobs.filter(m=>m!==t&&!m.dead&&dist(m,t)<=a.splash).forEach(m=>{m.snare=at(a.dur,a)*a.splashX*durMult(m);burst(m.x,m.y,a.col,5);engage(m);n++});if(n)log(n+' more '+(n===1?'enemy is':'enemies are')+' tangled.','#9fd0d0')}}
  else if(a.kind==='dot'){
    // Twin Plague / Lacerate (forks) stack: a new cast replaces the oldest copy only once the stack is full.
    const same=t.dots.filter(d=>d.id===a.id);if(!a.stack||same.length>=a.stack){const old=same[0];t.dots=t.dots.filter(d=>d!==old)}
    const dur=at(a.dur,a)*durMult(t),gar=a.garrote&&fromHide;
    const mk=(m,x)=>({id:a.id,name:a.name,t:at(a.dur,a)*durMult(m),next:DOT_TICK,dmg:abVal(a,'dmg')*mult*x,leap:a.leap||0,cnt:a.cnt||1,weak:a.weak||0,wither:a.wither||0});
    t.dots.push(mk(t,gar?a.garrote:1));
    // Garrote (Rogue fork): from Hide it also stops a spell and pushes the next one back.
    if(gar){if(t.mirror)netSend({t:'fx',l:[[t.nid,'brk',3]]});else{interruptCast(t);t.bolt=Math.max(t.bolt||0,3)}floatText(t.x,t.y-26,'GARROTE','#a3252f')} // a host monster: the host breaks it ('brk', 3 s push)
    // Blight Spores / Plague Cloud (forks): the DoT also lands on mobs near the target, weaker.
    if(a.spores)mobs.filter(m=>m!==t&&!m.dead&&dist(m,t)<=40).slice(0,a.spores).forEach(m=>{m.dots=m.dots.filter(d=>d.id!==a.id);m.dots.push(mk(m,a.sporeX));engage(m)});burst(t.x,t.y-6,a.col,8,true);log(cap(t.def.name)+' is afflicted by '+a.name+' ('+Math.round(dur)+'s).','#9be37a');engage(t);}
  // Attack slow (Shaman's Drowsy): the mob swings slower but still runs at full speed.
  else if(a.kind==='slow'){t.aslow=at(a.dur,a)*durMult(t);t.aslowX=a.aslowX||1.4;t.slowCast=0;burst(t.x,t.y-6,a.col,8);log(cap(t.def.name)+' grows drowsy: it attacks '+Math.round((1-1/t.aslowX)*100)+'% slower for '+Math.round(t.aslow)+'s.','#9fd0d0');engage(t);
    if(a.splash)mobs.filter(m=>m!==t&&!m.dead&&dist(m,t)<=a.splash).forEach(m=>{m.aslow=at(a.dur,a)*durMult(m);m.aslowX=a.aslowX;burst(m.x,m.y-6,a.col,5);engage(m)});} // Drowsy Cloud
  // Ranger's Hunter's Mark: your hits on it do more until it dies.
  else if(a.kind==='mark'){t.mark=a.mark||1.2;burst(t.x,t.y-10,a.col,8);floatText(t.x,t.y-26,'MARKED','#ffb37a');log(cap(t.def.name)+' is marked. Your hits on it do '+Math.round((t.mark-1)*100)+'% more.','#ffb37a');engage(t);}
  else if(a.kind==='buff'&&a.ally&&netBuffPicked(a,at(a.dur,a),a.val?at(a.val,a)*mult:0)){} // Thornskin with a player picked: it lands on them (js/net.js)
  else if(a.kind==='buff'){player.buffs[a.buff]=at(a.dur,a);
    if(a.soakHits){player.soakB=a.buff;player.soakN=a.soakHits;player.soakEach=at(a.soakEach,a)*mult;player.soakName=a.name;player.soakTxt=a.name.split(' ')[0].toLowerCase()} // Bone Shield
    // Fork extras: Iron Stance / Retaliation (Warrior), Divine Shelter / Wrath (Cleric), Shared Flames (Magician).
    if(a.buff==='stance'){player.stanceX=a.stanceX||0;player.stanceHit=a.stanceHit||0;player.retal=a.retal?at(a.retal,a)*meleeMult():0}
    if(a.shelter){player.hots=(player.hots||[]).filter(o=>o.id!=='shelter');player.hots.push({id:'shelter',name:'Divine Shelter',t:at(a.dur,a),next:1,heal:at(a.shelter,a)*mult,holy:0,holyAll:0})}
    if(a.wrath){player.wrathT=at(a.dur,a);player.wrath={dmg:at(a.wrath,a)*mult,r:a.wrathR}}
    if(a.buff==='fshield')player.fsPet=a.onPet?1:0;if(a.val){player.bval=player.bval||{};player.bval[a.buff]=at(a.val,a)*mult}burst(player.x,player.y-6,a.col,12,true);if(a.id==='mshield'||a.id==='bones')selfSpell(player,a.id,12);if(a.buff==='stance'&&p8Own(CLS,'stance')){parts.length-=12;if(!logMute)stompDust(player,CLS)} /* a stamp and dust, no sparks; still rolled */if(!logMute&&p8Self(CLS,a.id))parts.length-=12; /* Barkskin, Divine Aura, Elemental Link: their own light (js/anim.js selfFx); still rolled */log(a.toggle?'You take '+a.name+'.':a.name+' is on you'+durTxt(player.buffs[a.buff])+'.','#c8b07a');if(net.state==='on')netBuffAlly(a,player.buffs[a.buff]);} // multiplayer: group buffs land on players close by too
  else if(a.kind==='lifetap'){
    if(boltNew=spellBolt(player,t,a.beam,glowLv(a)))boltNew.tap=1;else beams.push({x1:player.x,y1:player.y-8,x2:t.x,y2:t.y-6,t:0,col:a.beam});burst(t.x,t.y-6,a.beam,6);
    const dmg=Math.max(1,Math.round(abVal(a,'dmg')*rr(ROLL.hit[0],ROLL.hit[1])*(1-t.def.armor)*mult));hitMob(t,dmg,'direct',a.name);
    const blood=C.pass&&C.pass.kind==='siphon'&&a.id==='siphon'&&player.pb>=C.pass.max?(player.pb=0,C.pass.x):1; // PASS2: three Strikes ready it
    const h=Math.max(1,Math.round(dmg*(a.tapHeal||LIFETAP_HEAL)*blood*(t.dots.reduce((x,d)=>d.wither?Math.max(x,d.wither):x,1))));player.hp=Math.min(maxHP(L),player.hp+h);floatText(player.x,player.y-22,'+'+h,'#b48cff'); // Withering Cloud (SK fork): Siphon heals more off it
    // Bone Tap (Necro fork): your skeleton(s) heal too. Twin Tap: a second mob near the target takes half.
    if(a.petTap)[pet,pet2].forEach(p=>{if(p&&!p.charm){const ph=Math.round(h*a.petTap);p.hp=Math.min(p.maxhp,p.hp+ph);floatText(p.x,p.y-20,'+'+ph,'#b48cff')}});
    if(a.twin){const o=mobs.filter(m=>m!==t&&!m.dead&&dist(m,t)<=40).sort((x,y)=>dist(x,t)-dist(y,t))[0];if(o){beams.push({x1:t.x,y1:t.y-6,x2:o.x,y2:o.y-6,t:0,col:a.beam});hitMob(o,dmg*a.twin,'direct',a.name)}}}
  else if(a.kind==='backstab'){
    // x3 damage from Hide, x2 from behind (or the target stunned/Evaded, or a Kidney Shot charge). From the front it
    // can't start (backstabOpen). A target that turns round as the knife lands still takes the plain hit.
    let open=fromHide||behind(t)||openTo(t);
    if(player.kidney>0&&!open){player.kidney--;open=true} // Kidney Shot charge used
    let x=fromHide?3:open?2:1,amb=0;if(player.ambush){x*=player.ambush;player.ambush=0;amb=1}hitBurst(t.x,t.y-6,a.col,fromHide?14:9,true); // Ambush (Rogue fork): next Backstab crits
    if(fromHide){floatText(t.x,t.y-28,'AMBUSH!','#ffd27a')}
    critShow=amb;hitMob(t,abVal(a,'dmg')*x*rr(ROLL.soft[0],ROLL.soft[1])*(1-t.def.armor)*mult,'direct',a.name+(fromHide?' (from hiding)':''));critShow=0;}
  else if(a.kind==='stealth'){player.buffs.hide=9999;burst(player.x,player.y-6,a.col,10,true);log('You melt into the shadows. Mobs won\'t notice you; attacking or getting hit ends it.','#bdbdbd');}
  else if(a.kind==='evade'){let n=0;const d=at(a.dur,a);
    const fm=fightingMe();fm.forEach(m=>{m.threat.p=0;m.lost=m.def.boss?d*0.5:d;m.brawl=a.brawl&&fm.length>=2?1:0;n++});
    // v0.319 (owner, Nov 30): Evade with two or more on you makes them lash out at each other while confused (update.js).
    // Ambush: your target is stunned 2s and the next Backstab crits. Feint: every mob around you is dazed 2s
    // (a daze is a stun, so it holds even when you hit one of them, unlike Evade's confusion).
    if(a.evStun){const tg=player.target;if(tg&&!tg.dead&&dist(tg,player)<40){tg.stun=a.evStun*(tg.def.boss?0.5:1)*durMult(tg);tg.mez=0}player.ambush=a.evCrit}
    if(a.evDaze)mobs.filter(m=>!m.dead&&m.state==='chase'&&dist(m,player)<=30).forEach(m=>{m.stun=Math.max(m.stun||0,a.evDaze*(m.def.boss?0.5:1)*durMult(m));m.mez=0});
    burst(player.x,player.y-6,a.col,10,true);
    log('You slip away. '+n+(n===1?' foe loses':' foes lose')+' track of you for a moment: Hide now to escape, or get behind to Backstab.','#bdbdbd');}
  else if(a.kind==='pet'){raisePet(a.pet);}
  else if(a.kind==='mez'){t.mez=at(a.dur,a)*durMult(t);t.stun=0;t.mezDeep=a.deep?1:0;if(pet&&pet.target===t)pet.target=null;
    // Mass Mez (Enchanter fork): up to 2 more awake mobs near the first one fall asleep too (never your target or a boss).
    if(a.mass){mobs.filter(m=>m!==t&&m!==player.target&&!m.dead&&!m.def.boss&&!(m.mez>0)&&dist(m,t)<=40).slice(0,a.mass-1).forEach(m=>{m.mez=at(a.dur,a)*durMult(m);m.stun=0;m.mezDeep=0;if(pet&&pet.target===m)pet.target=null;floatText(m.x,m.y-26,'Zz','#e0c3ff');engage(m)})}burst(t.x,t.y-10,a.col,10,true);floatText(t.x,t.y-26,'Zz','#e0c3ff');log(cap(t.def.name)+' falls asleep ('+Math.round(t.mez)+'s). '+(a.deep?'The first hit only stirs it; the second wakes it.':'Anything that hits it wakes it.'),'#e0c3ff');}
  else if(a.kind==='charm'){charmMob(t,at(a.dur,a),a.thrall);}
  else if(a.kind==='taunt'){
    // Challenge (Paladin fork): every mob fighting near you. Rebuke: the one mob also hits softer.
    const tt=a.aoe?[t].concat(mobs.filter(m=>m!==t&&!m.dead&&m.state==='chase'&&dist(m,player)<=a.aoe)):[t];
    tt.forEach(m=>{m.threat.p=Math.max(m.threat.p,m.threat.pet+40);engage(m);burst(m.x,m.y-8,a.col,8);floatText(m.x,m.y-26,'TAUNT','#ffb37a');if(a.weak)weaken(m,a.weak,a.weakT);netTaunt(m)});
    log(tt.length>1?tt.length+' enemies turn their attention to YOU.':cap(t.def.name)+' turns its attention to YOU.','#ffb37a');}
  else if(a.kind==='decoy'){decoy={x:player.x+12*player.dir,y:player.y,dir:player.dir,t:at(a.dur,a),t0:time};burst(decoy.x,decoy.y-6,a.col,14,true);if(!logMute&&p8Own(CLS,a.id))parts.length-=14; /* drawn his own way: he slides out of you (js/anim.js ghostDraw); still rolled, so the sim is unchanged */log('A see-through copy of you appears. Nearby enemies attack it instead ('+Math.round(decoy.t)+'s).','#c8a0ff');}
  // Ground circles: at your feet (Consecrate, Venom Totem) or on your target (Volley). "all" = hurts any mob, not just undead.
  else if(a.kind==='ground'){const gx=a.tgt&&t?t.x:player.x,gy=a.tgt&&t?t.y:player.y;grounds.length=0;
    grounds.push({x:gx,y:gy,r:a.radius,t:at(a.dur,a),next:a.tick||1,every:a.tick||1,heal:a.heal?abVal(a,'heal')*mult:0,dmg:abVal(a,'dmg')*mult,all:!!a.all,totem:!!a.totem,sanct:a.sanct||0,pin:a.pin||0,team:a.team||0,pinned:[],one:a.one||0,name:a.name,col:a.col});
    if(a.bow&&!hasBow()&&!logMute&&a.tgt&&t)rockVolley(gx,gy,a.radius); // no bow: a handful of thrown rocks (owner, Nov 29; looks only)
    else if(a.bow&&!logMute&&a.tgt&&t&&p8Own(CLS,a.id))arrowVolley(gx,gy,a.radius,at(a.dur,a),grounds[0]); // with a bow: up, then down on every tick (looks only)
    burst(gx,gy,a.col,16,true);if(a.id==='consec'&&!logMute&&p8Own(CLS,'consec')){parts.length-=16;holyOpen(grounds[0],hitSize(a,mult))} /* the light runs out from his mace (js/anim.js) instead of sparks; still rolled, so the sim is unchanged */if(a.id==='fwall'&&!logMute&&p8Own(CLS,a.id)){parts.length-=16;fireWall(grounds[0],gx-player.x,gy-player.y,hitSize(a,mult),time)} /* real flames instead of sparks (looks only) */log(a.bow&&!hasBow()?'Rocks rain down on the area.':a.msg||'You consecrate the ground. Stand in it to heal; undead that step in burn.',a.col);if(a.tgt&&t)engage(t);}
  // Ranger's Spike Trap: set at your feet; the first mob to step in takes a big hit and bleeds. Two at most.
  else if(a.kind==='trap'){if(traps.length>=2)traps.shift();traps.push({x:player.x,y:player.y,t:60,dmg:abVal(a,'dmg')*mult,bleed:at(a.bleed,a)*mult,bleedT:a.bleedT||12,blast:a.blast||0,knock:a.knock||0,name:a.name});burst(player.x,player.y,a.col,8);log('You set a '+a.name+' at your feet. Lead a mob over it.','#cfc8b2');}
  // Magician's Detonate: the pet blows up. Fire hits hardest; Earth hits less but stuns.
  else if(a.kind==='detonate'){const px=pet.x,py=pet.y,boom=pet.boom,st=pet.boomStun,nm=petName();
    const was=pet.name;pet=null;mobs.forEach(o=>{if(o.threat)o.threat.pet=0});burst(px,py-6,'#ff9a4a',22,true);log('Your '+nm+' explodes!','#ff9a4a');if(a.rebirth){ // v0.175 Rebirth (Magician fork): the same elemental re-forms out of its own blast at once, and the mobs it hit turn back on it
      const src=AB.find(b=>b.kind==='pet'&&b.pet&&b.pet.name===was);if(src){raisePet(src.pet);if(pet){pet.x=px;pet.y=py;mobs.forEach(o=>{if(!o.dead&&o.threat&&dist(o,pet)<=(a.radius||30)+10)o.threat.pet=o.threat.p+30});log('Rebirth: your '+petName()+' re-forms from the flames.','#ff9a4a')}}}
    mobs.filter(m=>!m.dead&&Math.hypot(m.x-px,m.y-py)<=a.radius).forEach(m=>{hitMob(m,abVal(a,'dmg')*boom*rr(ROLL.hit[0],ROLL.hit[1])*(1-m.def.armor)*mult,'direct',a.name);if(!m.dead&&st){m.stun=st*durMult(m);m.mez=0}});}
  // Magician's Burnout: a short pet buff (the pet attacks faster).
  else if(a.kind==='petbuff'){player.buffs[a.buff]=at(a.dur,a);player.petHaste=a.petHaste||0;player.petDrain=a.petDrain||0;player.petSplash=a.petSplash||0; /* Overdrive / Wildfire (forks) */burst(pet.x,pet.y-6,a.col,12,true);if(!logMute&&p8Self(CLS,a.id))parts.length-=12; /* embers race round it instead (js/anim.js selfFx); still rolled */log('Your '+petName()+' surges with '+a.name+durTxt(player.buffs[a.buff])+'.',a.col);}
  // Shaman's Spirit Offering: health for mana (the health was already paid above, through hpCost).
  else if(a.kind==='canni'){const g=Math.round(maxHP(L)*a.hpCost*(a.ratio||1.2));player.mp=Math.min(maxMP(L),player.mp+g);floatText(player.x+6,player.y-24,'+'+g+' mana','#7dbbff');burst(player.x,player.y-6,a.col,10,true);if(!logMute&&p8Self(CLS,a.id))parts.length-=10;} // drawn in the move itself; still rolled
  // Bard songs: start playing. Two at once; a third replaces the oldest. They pulse every 3s on their own.
  else if(a.kind==='song'){player.songs=player.songs||[];if(player.songs.length>=2){const old=player.songs.shift();log('You stop playing '+ABI[old].name+'.','#9aa')}
    player.songs.push(a.id);if(!(player.songNext>0))player.songNext=SONG_EVERY;if(!logMute)songNotes(a,2);songPulse(a,1);log('You start playing '+a.name+'.',a.col);}
  // Crescendo: both songs end in one big pulse of whatever they were.
  else if(a.kind==='crescendo'){const ss=player.songs.slice();if(!a.keep)player.songs=[]; /* Encore (Bard fork): the songs keep playing */burst(player.x,player.y-6,a.col,20,true);floatText(player.x,player.y-30,'CRESCENDO!','#ffd27a',true);
    ss.forEach(id=>songPulse(ABI[id],a.power||4,true));}
  else if(a.kind==='blink'){
    // Disengage hops backward, away from the nearest thing fighting you (or your target).
    if(a.back){const m=fightingMe().sort((x,y)=>dist(x,player)-dist(y,player))[0]||player.target;if(m&&!m.dead){const dx=player.x-m.x,dy=player.y-m.y,d=Math.hypot(dx,dy)||1;player.fx=dx/d;player.fy=dy/d}}
    const from=a.recoil?(fightingMe().sort((x,y)=>dist(x,player)-dist(y,player))[0]||player.target):null;
    const ox=player.x,oy=player.y;blink(a.range,a.back);burst(player.x,player.y-6,a.col,10,true);if(a.id==='blink')selfSpell(player,'blink',10,{x:ox,y:oy});if(a.back&&p8Own(CLS,a.id))parts.length-=10; /* a hop, not magic: no sparks where he lands (owner, Dec 16); still rolled, so the sim is unchanged */
    // Recoil Shot (Ranger fork): a free shot at what you hopped away from, and it's snared.
    if(from&&!from.dead&&ABI.shoot){beams.push({x1:player.x,y1:player.y-8,x2:from.x,y2:from.y-6,t:0,col:'#9fd0d0'});hitMob(from,abVal(ABI.shoot,'dmg')*rr(ROLL.hit[0],ROLL.hit[1])*(1-from.def.armor)*mult,'direct','Recoil Shot');if(!from.dead){from.snare=Math.max(from.snare||0,a.recoil*durMult(from));log(cap(from.def.name)+' is snared.','#9fd0d0')}}}
  else if(a.kind==='gate'){gateHome();}
  else if(a.kind==='petheal'){const tp=pet2&&(!pet||pet2.hp/pet2.maxhp<pet.hp/pet.maxhp)?pet2:pet; // Bone Pair: mends the more hurt skeleton
    if(tp){const h=Math.round(abVal(a,'heal')*rr(ROLL.soft[0],ROLL.soft[1])*mult); // the pet can die while the heal is still casting: then it fizzles
    tp.hp=Math.min(tp.maxhp,tp.hp+h);floatText(tp.x,tp.y-20,'+'+h,'#7dffa6');burst(tp.x,tp.y-6,a.col,10,true);log(a.name+' heals your '+petName()+' for '+h+'.','#7dffa6','fight')}}
  else if(a.kind==='fear'){t.fear=at(a.dur,a)*durMult(t);t.fearT=0;t.fearTo=null;t.fearCower=false;burst(t.x,t.y-6,a.col,10,true);log(cap(t.def.name)+' flees in terror ('+Math.round(t.fear)+'s).','#c8a0ff');engage(t);}
  // Feign Death. The Monk's version ("split") sends every mob home except your target, which keeps coming:
  // a pack becomes a single. With only one mob on you, it drops that one too (an escape).
  else if(a.kind==='feign'&&a.shroud)shroudStart(a);
  else if(a.kind==='feign'){player.cast=null;player.tx=null;let n=0;
    const fight=mobs.filter(m=>!m.dead&&m.state==='chase'),tg=player.target;
    const keep=a.split&&tg&&!tg.dead&&fight.length>1&&fight.indexOf(tg)>=0?tg:null;
    player.fd=keep?FEIGN.split:(a.still?FEIGN.still:FEIGN.dur);player.fdKeep=keep;player.fdStand=a.standStun||0;player.fdStill=a.still||0; // forks: Perfect Split stuns on standing, Still Water rests
    fight.forEach(m=>{if(m===keep)return;m.threat.p=0;if(a.split){m.state='return';m.threat.pet=0;m.calm=FEIGN.calm}n++}); // calm: won't notice you or rejoin for 10s
    log(keep?'You drop to the ground. Everything but '+keep.def.name+' loses interest and walks home.':'You fall to the ground, feigning death.'+(n?' Your foes lose interest in you.':''),'#bdbdbd');}
  // Area: hits every mob around you. Depending on the ability it also stuns (Color Flash), freezes (Frost Nova),
  // hits undead harder (Divine Strike), heals you per mob hit (Dark Cleave) or heals a share of your max health (Blood Draw).
  else if(a.kind==='cleave'){const hits=a.single?[player.target]:mobs.filter(m=>!m.dead&&dist(m,player)<=a.radius+pad(m)); /* Rending Blow: target only */burst(player.x,player.y-6,a.col,14);if(a.melee&&!a.mana&&p8Own(CLS,a.id))parts.length-=14;if(a.id==='nova'&&!logMute&&p8Own(CLS,'nova'))iceRing(player.x,player.y,a.radius,0,hitSize(a,mult));const blood=a.id==='bdraw'&&!logMute&&p8Own(CLS,'bdraw')?[]:null;if(blood)parts.length-=14; /* a plain weapon swing throws no sparks off you (owner, Dec 15); still rolled, so the sim is unchanged */let healed=0,dealt=0;
    hits.forEach(m=>{if(rng()<resistChance(m)){floatText(m.x,m.y-18,a.melee?'MISS':'RESIST','#cfd6e0');engage(m);return}
      if(blood)blood.push([Math.round(m.x),Math.round(m.y)]); // Blood Draw: a stream flies from here (looks only)
      // Sunder (Warrior fork): heavy on your target, light on the rest.
      const sx=a.mainX?(m===player.target?a.mainX:a.sideX):1;
      if(a.dmg){const v=Math.max(1,Math.round(abVal(a,'dmg')*rr(ROLL.hit[0],ROLL.hit[1])*(1-m.def.armor)*mult*sx*(a.undead&&isUndead(m)?a.undead:1)*(a.vsStun&&m.stun>0&&!(player.buffs.stance>0)?a.vsStun:1)));dealt+=v;hitMob(m,v,'direct',a.name);
        if(a.threatX)m.threat.p+=v*(a.threatX-1);}else engage(m); // Whirlwind (Warrior fork): extra threat on every mob hit
      if(m.dead)return;
      if(a.crack&&m===player.target){m.crack=a.crack;floatText(m.x,m.y-26,'SUNDERED','#ffb37a')}
      if(a.knock&&!m.def.boss)knockBack(m,a.knock); // Nova Blast (Wizard fork)
      if(a.stun){m.stun=at(a.stun,a)*durMult(m);m.mez=0}
      if(a.root){m.root=at(a.root,a)*durMult(m);m.rootBrk=0}
      if(a.tapPer)healed+=at(a.tapPer,a)*mult;});
    if(a.stun&&hits.length)log('A flash of color stuns '+hits.length+(hits.length===1?' enemy.':' enemies.'),'#e8e2cf');
    if(a.root&&hits.length)log(hits.length+(hits.length===1?' enemy is':' enemies are')+' frozen in place.','#bfe6ff');
    if(a.healPct)healed+=dealt*a.healPct; // Crusader Strike (Paladin fork)
    if(a.drain&&hits.length)healed+=maxHP(L)*Math.min(a.drain[2],a.drain[0]+a.drain[1]*(hits.length-1)); // Blood Draw: a share of max health, more per mob near you (resisted mobs still count)
    if(healed>0){const h=Math.round(healed);player.hp=Math.min(maxHP(L),player.hp+h);floatText(player.x,player.y-22,'+'+h,'#b48cff');if(blood&&blood.length)bloodHeal()}
    if(blood&&blood.length){const z=hitSize(a,mult);bloodDraw(player,blood,z);netBlood(blood,z)}}
}

// Pink tricks (v0.121, Items lane): small extras from worn pinks (TRICKS in items.js), after an ability lands. Nothing here runs
// unless you're wearing the item, so the sim (which fights without gear) is untouched.
const trickNote=(tr,msg)=>{if(!logMute)log('Your '+tr.item+' '+msg,'#ff9de2','fight')};
const trickSpark=(x,y)=>burst(x,y-8,'#ff9de2',6,true);
const trickDot=(m,spec,name)=>{if(!m||m.dead)return;m.dots=m.dots.filter(d=>d.id!=='trick');m.dots.push({id:'trick',name:name,t:spec[2],next:1,dmg:(spec[0]+spec[1]*player.lvl)*spellMult()})};
function pinkTricks(a,t,before){
  const L=player.lvl,all=myTricks();if(!all.length)return;
  // Greyfang's Tooth: your first hit on each mob bites a little extra.
  const tooth=all.find(x=>x.firstHit);if(tooth&&t&&!t.dead&&a.tgt&&!t.bitten&&t.kind!=='pet'){t.bitten=1;hitMob(t,tooth.firstHit,'direct',tooth.item);trickSpark(t.x,t.y)}
  all.filter(tr=>tr.on&&(tr.on===a.id||(Array.isArray(tr.on)&&tr.on.indexOf(a.id)>=0))).forEach(tr=>{
    if(tr.dur){ // a little longer: whatever timer this ability set
      if(a.kind==='root'&&t&&t.root>0)t.root+=tr.dur;
      else if(a.kind==='stun'&&t&&t.stun>0&&(!tr.undead||isUndead(t)))t.stun+=tr.dur;
      else if(a.kind==='mez'&&t&&t.mez>0)t.mez+=tr.dur;
      else if(a.kind==='snare'&&t&&t.snare>0){t.snare+=tr.dur;if(t.aslow>0)t.aslow+=tr.dur}
      else if(a.kind==='slow'&&t&&t.aslow>0)t.aslow+=tr.dur;
      else if(a.kind==='decoy'&&decoy)decoy.t+=tr.dur;
      else if(a.kind==='ground'&&grounds.length)grounds[grounds.length-1].t+=tr.dur;
      else return;
      if(t)trickSpark(t.x,t.y);}
    if(tr.heal){const h=Math.max(1,Math.round(maxHP(L)*tr.heal));player.hp=Math.min(maxHP(L),player.hp+h);floatText(player.x+6,player.y-30,'+'+h,'#ff9de2');trickSpark(player.x,player.y);trickNote(tr,'mends you for '+h+'.')}
    if(tr.mana){const g=Math.max(1,Math.round(maxMP(L)*tr.mana));player.mp=Math.min(maxMP(L),player.mp+g);floatText(player.x+6,player.y-30,'+'+g+' mana','#ff9de2');trickSpark(player.x,player.y)}
    if(tr.taunt&&t&&!t.dead){t.threat.p=Math.max(t.threat.p,t.threat.pet+40);engage(t);netTaunt(t);floatText(t.x,t.y-26,'TAUNT','#ff9de2')}
    if(tr.share&&pet&&!pet.charm){const h=Math.round(Math.max(0,player.hp-before.hp)*tr.share);if(h>0){pet.hp=Math.min(pet.maxhp,pet.hp+h);floatText(pet.x,pet.y-20,'+'+h,'#ff9de2')}}
    if(tr.holy){const near=mobs.filter(m=>!m.dead&&isUndead(m)&&m.state==='chase'&&dist(m,player)<=40);near.forEach(m=>{hitMob(m,tr.holy,'holy',tr.item);trickSpark(m.x,m.y)})}
    if(tr.petFirst&&pet)pet.firstHit=tr.petFirst;
    if(tr.dot&&t)trickDot(t,tr.dot,tr.item);
    if(tr.healPer){const n=mobs.filter(m=>dist(m,player)<=(a.radius||20)&&(m.dead?m.hp<=0:true)&&m.state==='chase').length;if(n){const h=Math.max(1,Math.round(maxHP(L)*tr.healPer*n));player.hp=Math.min(maxHP(L),player.hp+h);floatText(player.x+6,player.y-30,'+'+h,'#ff9de2');trickSpark(player.x,player.y)}}
    if(tr.frost){mobs.filter(m=>!m.dead&&Math.hypot(m.x-before.x,m.y-before.y)<=20).forEach(m=>{m.snare=Math.max(m.snare||0,tr.frost*durMult(m));floatText(m.x,m.y-24,'chilled','#bfe6ff')});burst(before.x,before.y-6,'#bfe6ff',10,true)}
    if(tr.embers&&before.pet){mobs.filter(m=>!m.dead&&Math.hypot(m.x-before.pet.x,m.y-before.pet.y)<=(a.radius||30)).forEach(m=>trickDot(m,tr.embers,tr.item))}
    if(tr.trap2&&traps.length){const o=traps[traps.length-1];traps.push(Object.assign({},o,{dmg:o.dmg*tr.trap2,bleed:o.bleed*tr.trap2}))}
    if(tr.knock&&t&&!t.dead&&!t.def.boss)knockBack(t,tr.knock);
    if(tr.refund&&a.hpCost){const h=Math.round(maxHP(L)*a.hpCost*tr.refund);player.hp=Math.min(maxHP(L),player.hp+h);floatText(player.x+6,player.y-30,'+'+h,'#ff9de2')}
  });
}
// Old Scar's Hide Grips: once a minute, a hit that drops you under a quarter health hardens your hide for 5 seconds (10% less damage).
function scarHide(dmg){const tr=wornTrick('hide');if(!tr)return dmg;
  if(player.hideT>0)return dmg*(1-tr.hide);
  if((player.hideCd||0)<=time&&player.hp-dmg<maxHP(player.lvl)*0.25&&player.hp-dmg>0){player.hideT=5;player.hideCd=time+60;trickSpark(player.x,player.y);trickNote(tr,'hardens: you take less damage for a moment.');return dmg*(1-tr.hide)}
  return dmg}

// Cleric's twist: holy power from a heal burns every undead fighting near you.
// Radiant Renew (fork): "all" is the share that also burns mobs that aren't undead.
function holyPulse(amount,name,all){
  const near=mobs.filter(m=>!m.dead&&(all||isUndead(m))&&m.state==='chase'&&dist(m,player)<=40);
  if(!near.length)return;
  burst(player.x,player.y-6,'#fff3c4',10,true);
  near.forEach(m=>hitMob(m,amount*(isUndead(m)?1:all)*rr(ROLL.soft[0],ROLL.soft[1])*(1-m.def.armor),'holy',name+' (holy)'));
}
// Bard songs: what one pulse does. power > 1 is Crescendo's big final pulse.
// No generic hit sparkles on melee hits (owner, Nov 28: "get rid of it everywhere", every attack should feel unique).
// The burst still rolls its dice (rr uses the seeded rng), so the sim doesn't move; its particles are just dropped.
function bareHanded(){return CLS!=='monk'&&!weaponShown()}
function hitBurst(x,y,col,n,bare){const k=parts.length;burst(x,y,col,n);if(bare)parts.length=k}
// A song reaches at least 6 px past where a big monster stops (RING1, Dec 20: Gnawbone stops at 32, Dirge reached 32 and missed him).
function songPulse(a,power,finale){
  const L=player.lvl,mult=spellMult(),r0=a.radius||32,r=m=>Math.max(r0,reachOf(m)+6);
  if(a.song==='heal'){const h=Math.round(abVal(a,'heal')*mult*power);player.hp=Math.min(maxHP(L),player.hp+h);floatText(player.x,player.y-22,'+'+h,'#7dffa6');
    if(pet&&!pet.charm)pet.hp=Math.min(pet.maxhp,pet.hp+h);if(a.team)netTeamHeal(a.name,h*a.team,p=>dist(player,p)<=SHARE.healRange);}
  else if(a.song==='dmg'){const near=mobs.filter(m=>!m.dead&&m.state==='chase'&&!(m.mez>0)&&dist(m,player)<=r(m));
    // Dirge of Ruin (Bard fork): +15% for each pulse in a row a mob stays near you (up to +75%). Requiem: kills heal you.
    if(a.ruin)mobs.forEach(m=>{if(near.indexOf(m)<0)m.ruin=0});
    near.forEach(m=>{hitBonus=power>1&&!finale?time:-1;if(a.ruin)m.ruin=Math.min(6,(m.ruin||0)+(finale?0:1));hitMob(m,abVal(a,'dmg')*mult*power*(a.ruin?1+0.15*Math.max(0,(m.ruin||1)-1):1)*rr(ROLL.soft[0],ROLL.soft[1])*(1-m.def.armor),'song',a.name);
      if(m.dead&&a.requiem){const h=Math.round(maxHP(L)*a.requiem);player.hp=Math.min(maxHP(L),player.hp+h);floatText(player.x,player.y-22,'+'+h,'#7dffa6');log('Requiem: '+m.def.name+"'s end heals you.",'#7dffa6','fight')}})}
  else if(a.song==='discord'){mobs.filter(m=>!m.dead&&dist(m,player)<=r(m)).forEach(m=>{m.discord=3.5;if(finale&&!m.def.boss){m.stun=2*durMult(m);m.mez=0}})}
  else if(a.song==='speed'&&finale){player.buffs.sprint=6}
  else if(a.song==='haste'&&finale){const t=player.target;if(t&&!t.dead&&dist(t,player)<=20+pad(t))hitMob(t,at(ABI[loadout[0]].dmg||[6,2.4])*meleeMult()*3*(1-t.def.armor),'direct',a.name)}
  if(power>1||a.song==='dmg'||a.song==='heal')burst(player.x,player.y-6,a.col,power>1?14:5,true);
}
// Monk's Flying Kick: leap toward the target, stopping next to it (or at a wall).
function dashTo(t){
  const p=dashPlan(t)||dashLine(player.x,player.y,t);
  player.x=p.x;player.y=p.y;player.tx=null;burst(player.x,player.y-6,'#ffd27a',6);
}
// Where Flying Kick lands (PLAY2, owner Dec 17: it "got stuck" on small things). Straight in when nothing's in the way, exactly as
// before; otherwise round it along the monsters' walking map, at most DASH_ROUND tiles of travel. null = no way to him (cast()
// then refuses it, so the kick isn't spent).
const DASH_ROUND=6;
function dashLine(ax,ay,t){const dx=t.x-ax,dy=t.y-ay,d=Math.hypot(dx,dy)||1;let n=0,clear=true;
  for(let s=2;s<=d-10;s+=2){if(blocked(ax+dx/d*s,ay+dy/d*s)){clear=false;break}n=s}
  return{x:ax+dx/d*n,y:ay+dy/d*n,clear}}
function dashPlan(t){
  const st=dashLine(player.x,player.y,t);if(st.clear)return st;
  pathSync();const f=pathField(Math.floor(t.x/T),Math.floor(t.y/T));
  let x=Math.floor(player.x/T),y=Math.floor(player.y/T);
  if(!pathOk(x,y)){let b=null; // standing in the open corner of a blocked tile: start from an open tile beside you
    for(const[dx,dy]of PATH_DIRS)if(pathOk(x+dx,y+dy)&&clearLine(player.x,player.y,(x+dx)*T+8,(y+dy)*T+8)&&(!b||f[(y+dy)*MW+x+dx]<f[b[1]*MW+b[0]]))b=[x+dx,y+dy];
    if(!b)return null;[x,y]=b}
  let px=player.x,py=player.y,len=0;
  for(let i=0;i<=DASH_ROUND+1;i++){
    if(f[y*MW+x]===PATH_FAR)return null;
    const cx=x*T+8,cy=y*T+8;len+=Math.hypot(cx-px,cy-py);px=cx;py=cy;if(len>DASH_ROUND*T)return null;
    const l=dashLine(cx,cy,t);if(l.clear)return l;
    let bx=-1,by=-1,bv=f[y*MW+x];
    for(const[dx,dy]of PATH_DIRS){if(!pathStep(x,y,dx,dy))continue;const v=f[(y+dy)*MW+x+dx];if(v<bv){bv=v;bx=x+dx;by=y+dy}}
    if(bx<0)return null;x=bx;y=by}
  return null}
// Dragon Strike: shove the mob straight back from you, stopping at a wall.
function knockBack(m,px,ox,oy){ // ox,oy: push away from this point instead of you (Blast Trap)
  if(ox==null){ox=player.x;oy=player.y}
  const dx=m.x-ox,dy=m.y-oy,d=Math.hypot(dx,dy)||1;let n=0;
  for(let s=2;s<=px;s+=2){if(blocked(m.x+dx/d*s,m.y+dy/d*s))break;n=s}
  m.x+=dx/d*n;m.y+=dy/d*n;burst(m.x,m.y-6,'#ffd27a',6);
  if(m.mirror)netKnock(m); // a shared monster: tell the host where it landed, or the next update drags it back (v0.200)
}
// Blink: a short teleport the way you last moved (or faced). Stops early at a wall.
function blink(range,back){
  const fx=player.fx||player.dir,fy=player.fy||0,d=Math.hypot(fx,fy)||1;let n=0;
  for(let s=2;s<=range;s+=2){const x=player.x+fx/d*s,y=player.y+fy/d*s;if(blocked(x,y))break;n=s}
  player.x+=fx/d*n;player.y+=fy/d*n;player.tx=null;
  log(back?'You hop back.':'You blink.','#c8e8ff');
}
// Gate: home to Town 1's hearth (v0.168; the crossroads before the town opened). Every fight ends (mobs forget you). In Dungeon 1 this leaves the run.
function gateHome(){
  log('You gate home to Town 1.','#c8a0ff');
  mobs.forEach(o=>{if(!o.dead&&o.state==='chase'){o.threat.p=0;o.state='return'}});
  if(zoneId!=='town')enterZone('town');
  player.x=AREAS.town1.start.x;player.y=AREAS.town1.start.y;player.target=null;
  if(pet){pet.x=player.x-10;pet.y=player.y+4;pet.target=null}
  if(pet2){pet2.x=player.x+10;pet2.y=player.y+4;pet2.target=null}
  burst(player.x,player.y-6,'#c8a0ff',16,true);
}

/* ---------- Level 12 and 14 fork helpers (v0.44) ---------- */
// Softer hits: a timed weaken (Judgment, Rebuke) or a DoT that weakens while it lasts (Sap Strength, Withering Cloud).
function weaken(m,x,t){if(!m.weak||m.weak.x>=x||!(m.weak.t>0))m.weak={x:x,t:t};else m.weak.t=Math.max(m.weak.t,t);floatText(m.x,m.y-34,'weakened','#c8b07a')}
function weakX(m){let x=m.weak&&m.weak.t>0?m.weak.x:1;m.dots.forEach(d=>{if(d.weak)x=Math.min(x,d.weak)});return x}
// When a mob dies: Leaping Plague / Locust Swarm jump on with the time left, Living Bomb goes off early, Tiger Leap resets.
function forkOnDeath(m){
  m.dots.forEach(d=>{
    if(d.leap&&d.t>1){const n=mobs.filter(o=>o!==m&&!o.dead&&o.state==='chase'&&!o.dots.some(x=>x.id===d.id)).sort((a,b)=>dist(a,m)-dist(b,m))[0];
      if(n&&dist(n,m)<=90){n.dots.push(Object.assign({},d));beams.push({x1:m.x,y1:m.y-6,x2:n.x,y2:n.y-6,t:0,col:'#9be37a'});log('Your '+d.name+' leaps to '+n.def.name+'.','#9be37a','fight')}}
    if(d.boom)bombGo(m,d,true);});
  if(m.tiger>0&&player.cds.fkick>0){player.cds.fkick=0;floatText(player.x,player.y-30,'Kick ready!','#ffb37a')}
}
function bombGo(m,d,dead){burst(m.x,m.y-6,'#ff9a4a',18,true);floatText(m.x,m.y-30,'BOOM','#ff9a4a');
  mobs.filter(o=>!o.dead&&(o!==m||!dead)&&dist(o,m)<=d.r).forEach(o=>hitMob(o,d.boom*rr(ROLL.soft[0],ROLL.soft[1])*(1-o.def.armor),'direct','Living Bomb'))}
// Battle Tempo (Bard fork): each melee swing while the chant plays speeds the next a little, from 25% up to twice as fast.
function tempoX(){const hs=(player.songs||[]).map(id=>ABI[id]).find(s=>s&&s.song==='haste'&&s.tempo);if(!hs)return HASTE.chant;
  const x=HASTE.chant-0.3*(player.tempo||0);player.tempo=Math.min(1,(player.tempo||0)+0.05);return x}
// Bladesong (Bard fork): while Chant of Blades plays, each melee ability also hits one mob beside the target.
function bladesong(t){const hs=(player.songs||[]).map(id=>ABI[id]).find(s=>s&&s.song==='haste'&&s.blade);if(!hs||!t)return;
  const o=mobs.filter(m=>m!==t&&!m.dead&&m.state==='chase'&&dist(m,t)<=20)[0];if(o)hitMob(o,at(ABI[loadout[0]].dmg||[6,2.4])*meleeMult()*hs.blade*(1-o.def.armor),'direct','Bladesong')}
