// What each ability really does, in plain words and numbers, for the spell detail card (Menu → Spells, Skills) and docs/spells.md.
// No drawing here: spellInfo() returns text rows; js/ui.js turns them into the card. Every number comes from the ability's
// data (js/data/classes.js) through the same helpers the fight code uses (lvAt, abVal, cdAt, manaCost, ROLL, DOT_TICK, BUFFX,
// MOBX, petStats ...), so the card can't drift from the game. Card 8e (owner: "I want to know exactly what these things do").
'use strict';
// How many times something ticks in `dur` seconds when the first tick comes after `first` s and then every `every` s.
// Matches the tick loops in js/update.js: a tick due on the very frame the effect ends still lands.
const siTicks=(dur,first,every)=>dur+1e-6<first?0:Math.floor((dur-first)/every+1e-6)+1;
const siTiles=px=>{const t=Math.round(px/T*10)/10;return t+(t===1?' tile':' tiles')};
const siSec=s=>(Math.round(s*10)/10)+'s';
const siPct=x=>Math.round(x*100)+'%';
const siN=x=>String(Math.round(x));
// lo–hi of one roll (each hit is rounded and at least 1, like hitMob).
const siRoll=(v,r)=>{const lo=Math.max(1,Math.round(v*r[0])),hi=Math.max(1,Math.round(v*r[1]));return lo===hi?String(lo):lo+'–'+hi};
const siDur=d=>d>=9999?'until you die':siSec(d);

// a: the ability (as it is now, or a fork side laid over its base). o.L: level (default yours). o.gear: count your gear
// (default true; docs/spells.md uses false). Returns {name, tag, what, rows:[[label,text]], rules:[text], main, doc:{...}}.
function spellInfo(a,o){
  o=o||{};const L=o.L||player.lvl,gear=o.gear!==false;
  const phys=!!(a.melee||a.bow);
  const P=gear?(phys?meleeMult():spellMult()):1;           // STR or INT from gear
  const PP=gear?petMult():1;                               // INT for pets
  const crit=gear?critChance():critBase();
  const critAvg=1+crit*(CRIT.x-1);                         // what crits add on average
  const hpMax=gear?maxHP(L):Math.round(C.hp[0]+C.hp[1]*L);
  let powered=false;                                       // true once a number here scales with STR / INT
  const v=k=>{powered=true;return abVal(a,k,L)*P};         // a hit or heal at level L, with power
  const g=arr=>lvAt(arr,a.lvl,L);                          // timers and extras: grow from the level you learn it
  const gp=arr=>{powered=true;return g(arr)*P};             // an extra that scales with power too
  const dur=a.dur?g(a.dur):0;
  const rows=[],rules=[];let what='',main='—',area='',stack='',total='';
  const row=(k,t)=>rows.push([k,t]);
  const hitRow=(lbl,val,r,n)=>{row(lbl,siRoll(val,r||ROLL.hit)+(n>1?' × '+n+' hits':''));};
  const undeadTxt=()=>{if(a.undead)rules.push('Undead take '+a.undead+'× damage'+(a.kind==='nuke'&&a.undead===2?' (living mobs take the normal amount).':'.'))};
  const targets=a.tgt?'Your target':'You';
  // ---- per kind ----
  switch(a.kind){
  case 'nuke':case 'stun':{
    const n=a.hits||1,hv=v('dmg');
    what=a.kind==='stun'?'Hits your target and stuns it: it can\'t move, attack or cast.':a.shatter?'A big hit that is made for a frozen (rooted) target.':n===2&&a.swap2?'Two quick stabs, each with its own roll and crit.':n>1?'Several quick hits on your target, each with its own roll and crit.':a.dash?'Leap to your target and kick it.':a.bounce?'Throws a knife at your target that skips on to other mobs fighting you.':'Hits your target.';
    if(n===2&&a.swap2)rules.push('The second dagger goes to a weaker mob right next to you if one has less health left than your target.');
    if(a.bounce)rules.push('Bounces to up to '+a.bounce.n+' other mobs already fighting you within '+siTiles(a.bounce.r)+' of the target, for '+siPct(a.bounce.x)+' ('+siRoll(hv*a.bounce.x,ROLL.hit)+') each. Never pulls mobs that aren\'t fighting you.');
    if(hv>0&&!a.shatter){hitRow(n>1?'Damage per hit':'Damage',hv,ROLL.hit,n);}if(hv>0){main=siRoll(hv,ROLL.hit)+(n>1?' ×'+n:'');}
    if(a.shatter){row('On a frozen target',siRoll(hv,ROLL.hit));row('On anything else',siRoll(hv*0.35,ROLL.hit)+' (35%)');rules.push('A frozen (rooted) target takes the full hit and the freeze breaks.');}
    if(a.kind==='stun'){const sd=a.blind?g(BASE_AB[a.id]?BASE_AB[a.id].dur:a.dur):dur;row('Stun',siSec(sd));main+=', stun '+siSec(sd);stack='Recast sets the stun again (no stacking).';rules.push('A stun stops a mob\'s spell (interrupt).');}
    if(a.sure)rules.push('Never misses, so it always breaks a cast.');
    if(a.chill)rules.push('Chill: each hit slows the mob '+siPct(MOBX.chill)+' more (up to '+MOBX.chillMax+' stacks, '+siPct(MOBX.chill*MOBX.chillMax)+'), fading '+MOBX.chillT+'s after your last one.');
    if(a.vsRoot)rules.push('Hits '+siPct(a.vsRoot-1)+' harder on an enemy held by roots'+(a.vsSnare?', '+siPct(a.vsSnare-1)+' harder on a snared or slowed one (the bigger one counts).':'.')); // Starfire has the root bonus only (BAL2)
    if(a.offGcd)rules.push('Fires the moment you tap it, even mid-swing (no global wait).');if(a.battleX)rules.push('In Battle Stance it hits '+siPct(a.battleX-1)+' harder; in Defensive Stance the stun lasts '+siPct((a.defStun||1)-1)+' longer.');
    if(a.hitSlow)rules.push('Each hit slows the enemy\'s attacks by '+siPct(1-1/a.hitSlow.x)+' for '+a.hitSlow.dur+'s (not on top of a stronger slow).'); // Mind Lash (BAL2, Dec 20)
    if(C.pass&&C.pass.main===a.id)rules.push(C.pass.text); // PASS2
    if(C.combo&&C.combo.cut&&a.id===C.combo.main)rules.push('Each hit that lands takes '+Object.entries(C.combo.cut).map(([k,v])=>v+'s off '+(ABI[k]?ABI[k].name:k)).join(', ')+'\'s cooldown.');if(C.combo&&C.combo.by.includes(a.id))rules.push('Your next skill is quicker: you wait '+C.combo.gcd+'s after it instead of '+GCD+'s. That skill doesn\'t set it up again.');
    if(a.dash)rules.push('You leap next to the target first (stops at walls).');
    if(a.knock)rules.push('Knocks the mob back '+siTiles(a.knock)+' (not bosses).');
    if(a.petHeal)row('Heals your pet',siN(gp(a.petHeal)));
    if(a.shot)rules.push(hasBow()||!gear?'Shoot while walking. With no bow you throw a rock: same damage.':'You have no bow: you throw a rock. Same damage.');
    if(a.hpCost)rules.push('Costs '+siPct(a.hpCost)+' of your max health ('+Math.round(hpMax*a.hpCost)+' now). Needs more health than that to use.');
    if(a.spread)rules.push('The punches go round every mob within '+siTiles(a.spread)+' of you, your target first.');
    if(a.crane){rules.push('Landing stuns every mob within '+siTiles(a.craneR)+' for '+siSec(a.crane)+' (half on bosses).');}
    if(a.tiger)rules.push('If the mob dies within '+a.tiger+'s, Flying Kick is ready again.');
    if(a.burstR)rules.push('Splashes '+siPct(a.burstX)+' ('+siRoll(hv*a.burstX,ROLL.hit)+') onto every mob within '+siTiles(a.burstR)+' of the target and chills them.');
    if(a.bombDot){const tk=siTicks(9,DOT_TICK,DOT_TICK),bd=gp(a.bombDot);rules.push('Then burns '+siN(bd)+' every '+DOT_TICK+'s for 9s ('+tk+' ticks, '+siN(bd*tk)+'), then explodes for '+siN(gp(a.bombBoom))+' on every mob within '+siTiles(a.bombR)+' (early if the mob dies).');}
    if(a.weak)rules.push('The target hits '+siPct(1-a.weak)+' softer for '+a.weakT+'s.');
    if(a.sweep)rules.push('Also hits and stuns every other mob in front of you within '+siTiles(a.sweep)+' (stun '+siPct(a.sweepX)+' as long).');
    if(a.blind)rules.push('With another mob fighting you: a '+siSec(dur)+' sleep instead, broken by any damage (not on bosses). Alone or on a boss: the normal stun.');
    if(a.kidney)rules.push('Your next '+a.kidney+' Backstabs work from any side (for 15s).');
    if(a.undead)undeadTxt();
    if(n>1&&a.beat)rules.push('Each hit lands on its own frame of the move.');
    break;}
  case 'heal':{
    if(a.full){what='Heals you (or the player you picked in a group) to full health.';row('Healing','Full ('+hpMax+')');main='full';rules.push('Can\'t crit.');}
    else{const hv=v('heal');what='Heals you (or the player you picked in a group).';row('Healing',siRoll(hv,ROLL.soft));row('Crit heal',siRoll(hv*CRIT.x,ROLL.soft)+' ('+siPct(crit)+' chance)');main=siRoll(hv,ROLL.soft);}
    if(a.holy)rules.push('Holy: '+siPct(a.holy)+' of the heal ('+siN(v('heal')*a.holy)+') burns every undead fighting within '+siTiles(XR.holy)+' of you.');
    if(a.overShield)rules.push('Healing past full becomes a shield for 8s.');
    break;}
  case 'hot':{
    const per=v('heal'),tk=siTicks(dur,HOT_TICK,HOT_TICK);
    what='Heals you (or the player you picked in a group) a little every '+HOT_TICK+'s.';
    row('Healing per tick',siRoll(per,ROLL.soft));total=siN(per*tk);row('Total','≈'+total+' over '+siSec(dur)+' ('+tk+' ticks)');
    main=siRoll(per,ROLL.soft)+'/tick, '+tk+' ticks ≈'+total;stack='Recast restarts it (one at a time).';
    if(a.holy)rules.push('Holy: each tick burns undead fighting within '+siTiles(XR.holy)+' for '+siN(per*a.holy)+'.');
    if(a.holyAll)rules.push('Radiant: each tick also burns living mobs near you for '+siPct(a.holyAll)+' of that.');
    if(a.ward)rules.push('While it lasts, the next big hit on you (a tenth of your health or more) is blocked.');
    rules.push('Heal ticks can\'t crit.');
    break;}
  case 'dot':{
    const per=v('dmg'),dd=dur,tk=siTicks(dd,DOT_TICK,DOT_TICK);
    what='Poisons your target: it takes damage every '+DOT_TICK+'s.';
    row('Damage per tick',siRoll(per,ROLL.soft));total=siN(per*tk);
    row('Total','≈'+total+' over '+siSec(dd)+' ('+tk+' ticks), ≈'+siN(per*tk*critAvg)+' with crits');
    main=siRoll(per,ROLL.soft)+'/tick ×'+tk+' ≈'+total;
    stack=a.stack?'Stacks up to '+a.stack+' times on one mob; past that a recast replaces the oldest.':'Recast replaces it (restarts the timer; no stacking).';
    if(C.dotStack){const c=a.cnt||1;row('With another DoT on',siRoll(per*(1+C.dotStack),ROLL.soft)+' per tick');
      rules.push('Shaman: each DoT ticks '+siPct(C.dotStack)+' harder for every other DoT on the same mob'+(c>1?' (this one counts as '+c+' for the others)':'')+'.');}
    rules.push('Lasts longer on lower-level mobs, shorter on higher ones. Ticks can crit and don\'t break roots.');
    if(a.leap)rules.push('When the mob dies, the rest jumps to the nearest mob fighting you (within '+siTiles(XR.leap)+').');
    if(a.spores)rules.push('Also lands on up to '+a.spores+' mobs within '+siTiles(XR.spores)+' of the target, at '+siPct(a.sporeX)+'.');
    if(a.weak)rules.push('The mob hits '+siPct(1-a.weak)+' softer while it lasts.');
    if(a.wither)rules.push('Your Siphon heals '+a.wither+'× off a mob with it.');
    if(a.garrote)rules.push('From Hide: stops the mob\'s spell, delays its next one by 3s, and bleeds '+a.garrote+'×.');
    if(a.melee)rules.push('Uses STR (a bleed).');
    break;}
  case 'root':{
    what='Holds your target in place: it can\'t walk, but it can still swing and cast.';row('Hold',siSec(dur));main=siSec(dur)+' hold';
    stack='Recast sets it again.';
    rules.push('Each direct hit on it has a 1 in '+Math.round(1/(a.brk||ROOT_BREAK))+' chance to break it. DoT ticks never do.');
    if(AB.some(b=>b.shatter&&b.lvl<=L))rules.push('Shatter does its full hit on a frozen target (and breaks it).');
    break;}
  case 'snare':case 'slow':{
    if(a.kind==='snare'){what='Slows your target\'s walking to '+siPct(MOBX.snare)+' speed.'+(a.aslow?' It also attacks and casts slower.':'');row('Slow',siSec(dur));main=siSec(dur)+' snare';}
    const ax=a.kind==='slow'?(a.aslowX||1.4):a.aslow?(a.slowX||MOBX.aslow):0;
    if(a.kind==='slow'){what='Your target swings slower (it still runs at full speed).';row('Duration',siSec(dur));main=Math.round((1-1/ax)*100)+'% slower, '+siSec(dur);}
    if(ax)row('Attack slow','attacks '+Math.round((1-1/ax)*100)+'% slower (swing every '+siSec(MOBX.atk*ax)+' instead of '+siSec(MOBX.atk)+')');
    if(a.aslow&&!a.swingOnly)rules.push('Also slows its spellcasting by as much.');if(a.defSlowX)rules.push('In Defensive Stance it slows swings '+Math.round((1-1/a.defSlowX)*100)+'% and bleeds half as much.');
    if(a.dmg){const hv=v('dmg');hitRow('Damage',hv);main=siRoll(hv,ROLL.hit)+' + '+main;}
    if(a.bow)rules.push('A bow shot (with no bow, a thrown rock: same numbers).');
    if(a.dot){const per=v('dot'),tk=siTicks(dur,DOT_TICK,DOT_TICK);row('Damage per tick',siRoll(per,ROLL.soft));total=siN(per*tk);row('Total','≈'+total+' over the snare ('+tk+' ticks)');main+=', '+siRoll(per,ROLL.soft)+'/tick ×'+tk;rules.push('Also ticks like a DoT while the snare holds (its own DoT: stacks with your others).');}
    if(a.thorns){const tv=gp(a.thorns);rules.push('Thorns: '+siN(tv)+' every '+DOT_TICK+'s while it walks (not while it stands and swings).');}
    if(a.splash)rules.push('Also '+(a.kind==='slow'?'slows':'snares')+' every mob within '+siTiles(a.splash)+' of your target'+(a.splashX?' for '+siPct(a.splashX)+' as long':'')+'.');
    if(a.deepSlow)rules.push('Slowed mobs take '+a.deepSlow+'× from Mind Rot.');
    if(a.drain)rules.push('You get '+siPct(a.drain)+' of your mana back every second while it lasts.');
    stack='Recast sets it again (no stacking).';rules.push('Lasts longer on lower-level mobs, shorter on higher ones.');
    break;}
  case 'buff':{
    const B={bark:'You take '+siPct(1-BUFFX.bark)+' less damage from every hit.',
      stance:a.toggle?'Tap to switch between Battle Stance and Defensive Stance. In Defensive you take '+siPct(1-(a.stanceX||BUFFX.stance))+' less damage from every hit and build double threat. In Battle your skills hit harder.':'You take '+siPct(1-(a.stanceX||BUFFX.stance))+' less damage from every hit.'+(a.stanceHit?' Your melee hits '+siPct(1-a.stanceHit)+' softer.':''),
      aura:'Nothing can hurt you. You can\'t attack either (heals and buffs still work).',
      mshield:'Hits take your mana first: each mana point soaks '+(a.soak||1)+' damage. It collapses when your mana runs out.',
      sprint:'You run '+siPct(BUFFX.sprint-1)+' faster.',
      fshield:'Every mob that hits you in melee takes damage back.',
      thornskin:'Whatever hits the one wearing it takes thorn damage back.',
      bones:'Bones soak the next '+(a.soakHits||3)+' hits on you, then fall apart.',
      link:'Your pet takes half of every melee hit on you (needs a pet out).',
      ward:'+'+BUFFX.wardAC+' armor and +'+siPct(BUFFX.wardHP-1)+' max health.',
      rapid:'Shoot fires '+Math.round(1/HASTE.rapid)+'× as fast.',
      deflect:'Every melee hit on you misses.'};
    what=B[a.buff]||'A buff on you.';if(a.toggle){row('Lasts','until you tap it again');main='toggle';rules.push('Battle: Strike +15%, Shield Bash +15%, Cleave +20% on stunned mobs, Hamstring bleeds fully. Defensive: Shield Bash stuns 30% longer, Hamstring slows swings more (half the bleed).');rules.push('Fires the moment you tap it, even mid-swing. '+cdAt(a,player.lvl)+'s between swaps.')}else{row('Lasts',siDur(dur));main=dur>=9999?'until death':siSec(dur);}
    if(a.val){const bv=gp(a.val);row(a.onPet?'Burn on attackers (pet)':a.buff==='fshield'?'Burn back per hit':'Damage back per hit',siRoll(bv,ROLL.soft));main=siRoll(bv,ROLL.soft)+' per hit';}
    if(a.onPet)rules.push('Goes on your pet (on you when no pet is out).');
    if(typeof GROUP_BUFFS!=='undefined'&&GROUP_BUFFS.indexOf(a.buff)>=0)rules.push('In a group: also lands on players near you.');
    if(a.ally)rules.push('In a group: goes on the player you picked (tap them, like for a heal); otherwise on you.');
    if(a.soakHits){const se=gp(a.soakEach);row('Soaks per hit','up to '+siN(se));row('Hits',String(a.soakHits));main=a.soakHits+' hits, up to '+siN(se)+' each';rules.push('Ends after '+a.soakHits+' hits or when the time runs out, whichever comes first. Works on spell bolts too.');}
    if(a.retal)rules.push('Retaliation: every hit you take strikes back for '+siN(g(a.retal)*(gear?meleeMult():1))+'.');
    if(a.shelter)rules.push('You also heal '+siN(gp(a.shelter))+' every '+HOT_TICK+'s while it lasts.');
    if(a.wrath)rules.push('When it ends, holy light hits every mob within '+siTiles(a.wrathR)+' for '+siN(gp(a.wrath))+' (1.5× on undead).');
    stack='Recast refreshes it.';if(dur>=9999)rules.push('Lasts until you die.');
    break;}
  case 'petbuff':{
    const hx=a.petHaste||1.3;what='Your pet attacks '+Math.round((hx-1)*100)+'% faster.';row('Lasts',siSec(dur));main=siSec(dur);
    if(a.petDrain)rules.push('Your pet loses '+siPct(a.petDrain)+' of its health every second while it lasts.');
    if(a.petSplash)rules.push('Your pet\'s hits splash '+siPct(a.petSplash)+' onto mobs within '+siTiles(XR.splashPet)+' of its target.');
    rules.push('Needs a pet out.');break;}
  case 'lifetap':{
    const hv=v('dmg');what='Hits your target and heals you for part of the damage.';hitRow('Damage',hv);
    row('Heals you',siPct(a.tapHeal||LIFETAP_HEAL)+' of the damage dealt ('+siRoll(hv*(a.tapHeal||LIFETAP_HEAL),ROLL.hit)+')');main=siRoll(hv,ROLL.hit);
    if(a.petTap)rules.push('Your skeleton(s) heal for '+siPct(a.petTap)+' of what it heals you.');
    if(a.twin)rules.push('A second mob within '+siTiles(XR.twin)+' of the target takes '+siPct(a.twin)+'.');
    break;}
  case 'backstab':{
    const hv=v('dmg');what='A big stab in the back. Only works from behind, from Hide, or on a stunned or Evaded target.';
    row('From behind',siRoll(hv*2,ROLL.soft)+' (2×, or the target stunned or Evaded)');row('From Hide',siRoll(hv*3,ROLL.soft)+' (3×, never misses)');main='behind '+siRoll(hv*2,ROLL.soft)+' / Hide '+siRoll(hv*3,ROLL.soft);
    rules.push('Attacking from Hide with your main attack opens with Backstab when it\'s ready.');break;}
  case 'stealth':what='You melt into the shadows: mobs won\'t notice you. Attacking or getting hit ends it.';row('Lasts','until you attack or are hit');rules.push('You sneak at '+siPct(BUFFX.hide)+' speed. Can\'t start while something is fighting you.');break;
  case 'evade':what='Every mob fighting you forgets you for a moment: Hide to escape, or get behind to Backstab.';row('Lasts',siSec(dur)+' (half on bosses)');main=siSec(dur);
    rules.push('Only works while something is fighting you. A direct hit snaps a mob out of it.');
    if(a.evStun)rules.push('Ambush: your target is stunned '+a.evStun+'s and your next Backstab crits for '+a.evCrit+'×.');
    if(a.evDaze)rules.push('Feint: every mob within '+siTiles(XR.feint)+' is dazed (stunned) for '+a.evDaze+'s.');break;
  case 'pet':{
    const def=a.pet||SKELETON,ps=petStats(def,L),hit=ps.dmg*PP;
    what=def.pair?'Raises two skeletons that fight for you.':'Summons '+(/^[aeiou]/i.test(def.name)?'an ':'a ')+def.name+' that fights for you and holds mobs on itself.';
    row('Pet health',String(ps.hp)+(def.pair?' each':''));row('Pet hit',siRoll(hit,ROLL.pet)+' every '+siSec(ps.rate)+' (≈'+(Math.round(hit/ps.rate*10)/10)+'/s)');
    row('Pet armor',String(ps.ac));main=ps.hp+' hp, '+siRoll(hit,ROLL.pet)+'/'+siSec(ps.rate);
    if(def.life)row('Lasts',siSec(def.life));
    rules.push('One pet at a time: a new summon replaces it. Pet hits can crit; INT from gear adds '+siPct(STATS.pet)+' pet damage a point.');
    rules.push('Its hits count '+(def.threat||3)+'× for threat, so mobs turn to it.');
    if(ps.burn){const tk=siTicks(PET_BURN.t,PET_BURN.first,DOT_TICK);rules.push('Each hit sets the mob burning: '+siN(ps.burn)+' a tick, '+tk+' ticks over '+PET_BURN.t+'s (refreshed by each hit).');}
    if(def.bash)rules.push('Stone Fist: when its mob starts a spell, it stuns it '+def.bash.dur+'s (every '+def.bash.cd+'s).');
    if(def.boom&&AB.some(b=>b.kind==='detonate'&&b.lvl<=L))rules.push('Detonate does '+def.boom+'× with this pet'+(def.boomStun?' and stuns '+def.boomStun+'s':'')+'.');
    if(def.taunt)rules.push('Every '+def.taunt+'s it taunts back a mob that turned on you.');
    if(def.tap)rules.push('Its hits heal you for '+siPct(def.tap)+' of their damage.');
    if(def.pair)rules.push('The second one picks up any extra mob that hits you.');
    break;}
  case 'petheal':{const hv=v('heal');what='Heals your pet.';row('Healing',siRoll(hv,ROLL.soft));main=siRoll(hv,ROLL.soft);rules.push('Needs a summoned pet out.'+((FORKS[CLS]||[]).some(f=>f.opts.some(o=>o.set.pet&&o.set.pet.pair))?' With two skeletons it mends the more hurt one.':''));break;}
  case 'detonate':{
    const hv=v('dmg');what='Your pet explodes, hitting every mob near it. The pet is gone.';
    const ps=AB.filter(b=>b.kind==='pet'&&b.pet&&b.pet.boom);
    if(ps.length)ps.forEach(b=>row('With '+b.pet.name,siRoll(hv*b.pet.boom,ROLL.hit)+(b.pet.boomStun?' + stun '+b.pet.boomStun+'s':'')));
    else hitRow('Damage',hv);
    main=ps.length?ps.map(b=>b.pet.name.split(' ')[0]+' '+siRoll(hv*b.pet.boom,ROLL.hit)).join(' / '):siRoll(hv,ROLL.hit);
    area='Every mob within '+siTiles(a.radius)+' of the pet';
    if(a.rebirth)rules.push('Rebirth: the elemental re-forms at once, and mobs it hit turn back on it.');
    rules.push('Needs a pet out.');break;}
  case 'fear':what='Your target runs away in terror.';row('Fear',siSec(dur));main=siSec(dur);stack='Recast sets it again.';rules.push('Damage doesn\'t break it. Stops a mob\'s spell. Lasts longer on lower-level mobs.');break;
  case 'feign':{
    // Grave Shroud (Necro, owner Dec 11; shroud: seconds): weaker than a true Feign Death, the mobs only turn to the pet.
    if(a.shroud){what='Lie down in a shroud of grave dust: every mob fighting you turns on your pet. They don\'t forget you.';row('Lie down',siSec(a.shroud));main=siSec(a.shroud)+' on the pet';
      rules.push('Needs a pet out (no pet: no mana or cooldown spent).');
      rules.push('Ends when the time\'s up, you move, you cast or attack, or the pet dies. Then they come back to you with all their old hate.');break;}
    const fd=a.still?FEIGN.still:FEIGN.dur;
    if(a.split){what='Drop to the ground: every mob fighting you walks home except your target. Alone with one mob: it drops that one too.';row('Lie down',siSec(FEIGN.split)+' with a mob kept, else '+siSec(fd));rules.push('Mobs sent home stay calm for '+FEIGN.calm+'s.');}
    else{what='Fall down and play dead: mobs fighting you lose interest.';row('Lie down',siSec(fd));}
    if(a.standStun)rules.push('When you stand up, the mob you kept is stunned '+a.standStun+'s.');
    if(a.still)rules.push('Still Water: you get '+siPct(a.still)+' of your health'+(C.mana?' and mana':'')+' back each second while you lie there.');
    rules.push('Moving gets you up.');break;}
  case 'mez':{
    // Settings → Mez (owner, Dec 6): 'target' (default) sleeps your target; 'near' sends it to the closest extra coming at you (combat.js).
    what=settings.mezPick==='near'?'Puts a mob to sleep: the closest awake mob coming at you that isn\'t your target (with none, your target).':'Puts your target to sleep.';
    row('Sleep',siSec(dur));main=siSec(dur);stack='Recast sets it again.';
    rules.push(a.deep?'Deep Sleep: the first hit only stirs it; the second wakes it.':'Any hit wakes it.');
    if(a.mass)area='The first mob and up to '+(a.mass-1)+' more within '+siTiles(XR.mass)+' of it';
    rules.push('Not on bosses. Stops a mob\'s spell.');
    rules.push(settings.mezPick==='near'?'Settings → Mez: "My target" puts your target to sleep instead.':'Settings → Mez: "Nearest add" sends it to the closest extra mob coming at you instead.');break;}
  case 'charm':what='Turns an ordinary mob into your pet for a while. When it breaks free it comes for YOU.';row('Charm',siSec(dur));main=siSec(dur);
    rules.push('Only ordinary mobs your level or lower (not named or bosses). It hits '+siPct(CHARM_X-1)+' harder for you than it did.');
    if(a.thrall)rules.push('Thrall: when it ends the mob sleeps '+a.thrall+'s, then walks home instead of attacking you.');break;
  case 'taunt':what='Your target turns to attack you.';row('Threat','set above your pet\'s, plus 40');
    if(a.aoe)area='Every mob fighting within '+siTiles(a.aoe)+' of you';
    if(a.weak)rules.push('It hits '+siPct(1-a.weak)+' softer for '+a.weakT+'s.');rules.push('Never misses.');break;
  case 'decoy':what='A see-through copy of you appears. Mobs within '+siTiles(XR.decoy)+' attack it instead.';row('Lasts',siSec(dur));main=siSec(dur);break;
  case 'ground':{
    const per=v('dmg'),every=a.tick||1,tk=siTicks(dur,every,every);
    what=a.bow?'Rains down on the area around your target.':a.tgt?'Fire burns the ground around your target; mobs fighting you that stand in it burn.':a.totem?(a.heal?'A totem at your feet heals you while you stand near it and poisons the nearest mob.':'A totem at your feet poisons mobs that come near.'):'A circle on the ground at your feet.';
    if(a.dmg){row('Damage per tick',siRoll(per,ROLL.soft)+(a.all?'':' (undead only)'));total=siN(per*tk);row('Total per mob','≈'+total+' over '+siSec(dur)+' ('+tk+' ticks, every '+siSec(every)+')');main=siRoll(per,ROLL.soft)+'/tick ×'+tk+' ≈'+total+(a.all?'':' (undead)');}
    if(a.heal){const hv=v('heal');row('Heals you',siN(hv)+' per tick while you stand in it');if(a.team)row('Teammates in it',siN(hv*a.team)+' per tick');main=(a.dmg?main+' + ':'')+'heal '+siN(hv)+'/tick';}
    area=(a.one?'The nearest mob in a ':'Every mob fighting you in a ')+siTiles(a.radius)+' radius circle';
    stack='One circle at a time: a new one replaces the old.';
    if(a.sanct)rules.push('You take '+siPct(1-a.sanct)+' less damage inside it.');
    if(a.pin)rules.push('Every mob it hits is rooted '+a.pin+'s, once.');
    if(a.bow)rules.push('With no bow: a handful of thrown rocks, same numbers.');
    rules.push('Mobs that aren\'t fighting you are never pulled by it.');break;}
  case 'trap':{
    const hv=gp(a.dmg),bl=gp(a.bleed),bt=a.bleedT||12,tk=siTicks(bt,DOT_TICK,DOT_TICK);
    what='Set a trap at your feet. The first mob to step in takes a big hit and bleeds.';
    row('Hit',siRoll(hv,ROLL.soft));row('Bleed',siN(bl)+' every '+DOT_TICK+'s for '+bt+'s ('+tk+' ticks ≈'+siN(bl*tk)+')');main=siRoll(hv,ROLL.soft)+' + bleed ≈'+siN(bl*tk);
    stack='Two traps at most (a third replaces the oldest). Each waits 60s.';
    if(a.blast)area='Every mob within '+siTiles(a.blast)+' of the trap'+(a.knock?', knocked back '+siTiles(a.knock):'');
    break;}
  case 'mark':what='Marks your target: your hits (and your pet\'s) on it do '+siPct((a.mark||1.2)-1)+' more until it dies or walks home.';main='+'+siPct((a.mark||1.2)-1);break;
  case 'canni':{const c=Math.round(hpMax*a.hpCost),gmp=Math.round(hpMax*a.hpCost*(a.ratio||1.2));what='Trade health for mana.';row('Costs',c+' health ('+siPct(a.hpCost)+' of max)');row('Gives',gmp+' mana');main=c+' hp → '+gmp+' mana';break;}
  case 'song':{
    what='A song that plays on its own, pulsing every '+SONG_EVERY+'s. Two songs at once; a third replaces the oldest. Tap again to stop.';
    if(a.song==='heal'){const hv=gp(a.heal);row('Heals per pulse',siN(hv)+' (you and your pet)');main=siN(hv)+'/pulse';}
    if(a.song==='dmg'){const hv=gp(a.dmg);row('Damage per pulse',siRoll(hv,ROLL.soft));area='Every mob fighting within '+siTiles(a.radius||32)+' of you';main=siRoll(hv,ROLL.soft)+'/pulse';rules.push('Doesn\'t wake sleeping mobs. Song hits never crit.');}
    if(a.song==='speed'){main='+'+siPct(BUFFX.travel-1)+' run';row('Run speed','+'+siPct(BUFFX.travel-1)+' (+'+siPct(BUFFX.travelFight-1)+' while something fights you)');}
    if(a.song==='haste'){main=Math.round((1/HASTE.chant-1)*100)+'% faster swings';row('Melee speed',Math.round((1/HASTE.chant-1)*100)+'% faster swings');}
    if(a.song==='discord'){main='mobs swing '+siSec(MOBX.atk*MOBX.discord);row('Mob attack slow','swing every '+siSec(MOBX.atk*MOBX.discord)+' instead of '+siSec(MOBX.atk));area='Every mob within '+siTiles(a.radius||32)+' of you';}
    if(a.team)row('Teammates near you',a.song==='heal'?siN(gp(a.heal)*a.team)+' per pulse':a.song==='speed'?'+'+siPct((BUFFX.travel-1)*a.team)+' (+'+siPct((BUFFX.travelFight-1)*a.team)+' while something fights them)':Math.round((1/(1-(1-HASTE.chant)*a.team)-1)*100)+'% faster swings'); // your group, within heal range (js/net.js teamSong)
    if(a.ruin)rules.push('Dirge of Ruin: +15% for each pulse in a row a mob stays near you (up to +75%).');
    if(a.requiem)rules.push('Requiem: each mob it kills heals you '+siPct(a.requiem)+' of your max health.');
    if(a.blade)rules.push('Bladesong: your swings also hit one mob next to your target for '+siPct(a.blade)+'.');
    if(a.tempo)rules.push('Battle Tempo: swing speed keeps building through a fight, up to twice as fast.');
    rules.push('Mana is paid once, when you start it.');break;}
  case 'crescendo':what='Both songs end in one big pulse of whatever they were.';row('Pulse power',a.power+'× a normal pulse');main=a.power+'×';
    rules.push('Travel gives a 6s sprint; Chant hits your target for 3× your main attack; Discord stuns mobs 2s (not bosses).');
    if(a.keep)rules.push('Encore: your songs keep playing.');rules.push('Needs a song playing.');break;
  case 'blink':what=a.back?'Hop backward, away from what\'s fighting you.':'Teleport a short way the way you\'re moving or facing.';row('Distance','up to '+siTiles(a.range)+' (stops at walls)');
    if(a.recoil)rules.push('Recoil Shot: a free Shoot at what you hopped from, snaring it '+a.recoil+'s.');
    if(a.charges)rules.push('Two hops stored.');break;
  case 'gate':what='Teleport home to Town 1. Every fight ends. In a dungeon this leaves the run.';break;
  case 'cleave':{
    const hv=v('dmg');what=!a.single&&!a.dmg&&a.stun?'Stuns every mob around you (it can wake and pull mobs that weren\'t fighting).':(a.single?'One heavy hit on the target next to you':'Hits every mob around you')+(a.drain?' and heals you a share of your health, more with more mobs.':a.tapPer?(a.single?' and heals you.':' and heals you for each mob hit.'):a.root?' and freezes them in place.':a.stun?' and stuns them.':'.');
    if(a.dmg){hitRow('Damage per mob',hv);main=siRoll(hv,ROLL.hit)+(a.single?'':' each');}
    if(a.mainX){row('On your target',siRoll(hv*a.mainX,ROLL.hit));row('On the others',siRoll(hv*a.sideX,ROLL.hit));}
    if(a.stun){row('Stun',siSec(g(a.stun)));main=(a.dmg?main+', ':'')+'stun '+siSec(g(a.stun));}
    if(a.root){row('Freeze (root)',siSec(g(a.root)));main+=', root '+siSec(g(a.root));}
    if(a.tapPer)row('Heals you',siN(gp(a.tapPer))+' per mob hit');
    if(a.drain){const d=a.drain,n=Math.round((d[2]-d[0])/d[1])+1;row('Heals you',siPct(d[0])+' of your max health with one mob near you, +'+siPct(d[1])+' per extra mob, up to '+siPct(d[2])+' ('+n+'+ mobs)');main=(main?main+', ':'')+'heal '+siPct(d[0])+'–'+siPct(d[2]);rules.push('Resisted mobs still count toward the heal.');}
    if(!a.single)area='Every mob within '+siTiles(a.radius)+' of you'+(a.melee?' (plus its reach)':'');
    if(a.need2)rules.push('Needs two or more mobs next to you.');
    if(a.single||a.needT)rules.push('Needs your target next to you.');
    if(a.crack)rules.push('Cracks your target\'s armor: +20% damage taken for '+a.crack+'s.');
    if(a.threatX)rules.push(a.threatX+'× threat on every mob hit.');if(a.vsStun)rules.push('In Battle Stance, stunned mobs take '+siPct(a.vsStun-1)+' more (Shield Bash, then Cleave).');
    if(a.knock)rules.push('Knocks mobs back '+siTiles(a.knock)+' (not bosses).');
    if(a.healPct)rules.push('Heals you '+siPct(a.healPct)+' of the damage dealt.');
    if(a.undead)undeadTxt();
    rules.push('Each mob rolls its own resist.');break;}
  default:what=a.tag||'';}
  if(a.interrupt)rules.push('Also stops a mob\'s spell if it lands mid-cast (interrupt); a resisted one doesn\'t.'); // any kind (Freeze is a root)
  // ---- common rows ----
  const cd=a.cd?cdAt(a,L)*(gear&&L===player.lvl?1-trickCd(a.id):1):0;
  const mana=a.mana?manaCost(a,L):0;
  const crow=[];
  crow.push(['Mana',mana?mana+' mana':'No cost']);
  crow.push(['Cast',a.cast>0?siSec(a.cast)+' (stand still)':'Instant (works on the move)']);
  crow.push(['Cooldown',a.cd?siSec(cd)+(a.cd[2]>0?' (−'+a.cd[2]+'s a level, to '+a.cd[1]+'s)':''):'None']);
  crow.push(['Range',a.tgt?(a.melee&&a.range<=20?'Melee ('+siTiles(a.range)+')':siTiles(a.range)):a.kind==='blink'?'—':'Self']);
  if(area)crow.push(['Area',area]);
  if(stack)crow.push(['Stacking',stack]);
  rows.unshift.apply(rows,crow);
  // Hits that roll damage can crit (songs and heal ticks can't; heals show their own crit row).
  const canCrit=/^(nuke|stun|dot|lifetap|backstab|detonate|trap)$/.test(a.kind)||(a.kind==='cleave'&&a.dmg)||(a.kind==='snare'&&a.dmg)||(a.kind==='ground'&&a.dmg);
  if(canCrit&&a.kind!=='heal')rows.push(['Crit',siPct(crit)+' chance for '+CRIT.x+'×']);
  if(powered||a.kind==='pet'){const pw=a.kind==='pet'?PP:P;rows.push(['Power',(a.kind==='pet'?'INT (pet damage)':phys?'STR':'INT'+(C.intX&&C.intX!==1?' (counts '+C.intX+'× for you)':''))+(gear&&pw!==1?' · ×'+(Math.round(pw*100)/100)+' from your gear':'')]);}
  // Rules every ability of its sort shares (docs/spells.md lists these once at the top instead of under every spell).
  const common=[];
  if(a.tgt&&a.kind!=='taunt'&&!a.sure){const r0=resistAt(0),r1=resistAt(1)-r0;common.push((phys?'Can miss':'Can be resisted')+': '+siPct(r0)+' on an even-level mob, +'+siPct(r1)+' per level above you (mana is still spent).');if(LVGAP.x&&!(a.melee&&!LVGAP.melee))common.push('On a mob above your level: '+siPct(LVGAP.x)+' less damage per level.');}
  if(a.offGcd){}else if(a.noGcd)rules.push('Doesn\'t cost you a swing (no '+GCD+'s global wait).');
  else common.push('Starts the '+GCD+'s global wait between abilities.');
  if(a.cast>0)common.push('Moving cancels the cast; each hit you take has a '+siPct(CAST_PUSH)+' chance to interrupt it.');
  if(/^(nuke|stun|backstab|lifetap|detonate|trap)$/.test(a.kind)||(a.kind==='cleave'&&a.dmg)||(a.kind==='snare'&&a.dmg))common.push('Damage shown is before the mob\'s armor.');
  return {id:a.id,name:a.name,fork:a.fork||'',tag:a.tag,kind:a.kind,lvl:a.lvl,what:what,rows:rows,rules:rules,common:common,main:main,total:total,
    doc:{kind:a.kind,mana:mana,cast:a.cast||0,cd:a.cd?Math.round(cd*10)/10:0,range:a.tgt?Math.round(a.range/T*10)/10:0,dur:a.dur?(a.toggle?'toggle':dur>=9999?'until death':Math.round(dur*10)/10):'',stack:stack,area:area,rules:rules.slice(),what:what}};
}
// An ability with a fork side laid on top, the way applyForks does it (without touching the real ability).
function forkSide(f,o){const b=Object.assign({},BASE_AB[f.ab],o.set);b.fork=o.name;return b}
// What a fork side changes: rows whose text differs from the base ability at the same level.
function forkDiff(f,o,opt){const A=spellInfo(Object.assign({},BASE_AB[f.ab]),opt),B=spellInfo(forkSide(f,o),opt);
  const am={};A.rows.forEach(r=>am[r[0]]=r[1]);const out=[];
  B.rows.forEach(r=>{if(am[r[0]]!==r[1])out.push([r[0],(am[r[0]]!=null?am[r[0]]+' → ':'new: ')+r[1]])});
  B.rules.forEach(t=>{if(A.rules.indexOf(t)<0)out.push(['New',t])});
  return out}
