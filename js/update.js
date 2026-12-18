// One step of game time: movement, mob AI, DoTs, regen, cooldowns.
'use strict';
/* ---------- The hop (UI4 / JUMP1 part 1, owner Dec 16) ----------
   Space, or the Hop button. About half a second up and down, your walking carries on. The only thing it dodges is the Bellringer's ring
   (tollWave, js/world.js). hop0: when it started, for you and for teammates (js/net.js); js/render.js lifts the body and shrinks the shadow. */
const HOP={t:0.55,wait:1.5,up:9,ride:10,hang:0.35,carry:95}; // HOP2: a hop ending over a low thing carries you on over it at carry px/s, at most hang s (owner, Dec 18: hovering in place looked stuck; the horse's hop 12 -> 10, it cleared the log by too much)
const hopP=o=>{const e=time-(o.hop0==null?-9:o.hop0);return e>=0&&e<HOP.t?e/HOP.t:-1}; // 0 to 1 through the hop, -1 on the ground
const hopLift=o=>{const p=hopP(o);return p<0?0:4*p*(1-p)*((o===player?riding():o.mt)?HOP.ride:HOP.up)};
// HOP2: high enough to clear a low thing between 12% and 88% of the hop. Landing never leaves you inside it: a hop that runs out
// over one carries you on over it, quickly, the way you're facing (up to HOP.hang); still over it, you land just past it, or back
// where you took off from.
const hopAir=()=>{const p=hopP(player);return p>=0.12&&p<=0.88?(riding()?2:1):0};
const lowUnder=(x,y)=>{const L=map.low;if(!L||!map.hit)return false;const C=map.hitCell||HIT_CELL;
  for(const ox of[-3,0,3]){const k=Math.floor(y/C)*map.hitW+Math.floor((x+ox)/C);if(map.hit[k]===1&&L[k])return true}return false};
function hopLand(steering,dt){const P=player,p=hopP(P);
  if(p>=0&&p<0.88){if(p<0.12&&!lowUnder(P.x,P.y))P.hopSafe={x:P.x,y:P.y};P.hang=0;return}
  if(!lowUnder(P.x,P.y))return;
  if(p>=0&&(P.hang||0)<HOP.hang&&(P.fx||P.fy)){P.hang=(P.hang||0)+dt;P.hop0+=dt; // carried on over it, still off the ground
    hopClear=riding()?2:1;moveToward(P,P.x+P.fx*20,P.y+P.fy*20,HOP.carry,dt);hopClear=0;return}
  // Down inside it: the nearest clear spot ahead, else where you took off.
  const fx=P.fx||0,fy=P.fy||0;for(let s=1;s<=24;s++){const x=P.x+fx*s,y=P.y+fy*s;if(bodyFits(x,y)&&!bodyWet(x,y)){P.x=x;P.y=y;return}}
  if(P.hopSafe){P.x=P.hopSafe.x;P.y=P.hopSafe.y}}
function hop(){const p=player;if(p.dead>0||p.stunT>0||p.held>0||p.mireT>0||p.fd>0||time-(p.hop0==null?-9:p.hop0)<HOP.wait)return;
  p.sit=false;p.hop0=time;if(p.cast){p.cast=null;log('Your spell is interrupted. Stand still to cast.','#ffb37a')}
  sfx('boar_hoof',{vol:0.35});if(net.state==='on')netSend({t:'hop'})}
/* ---------- Update ---------- */
function update(dt){
  // Dead: you stay down until you tap Respawn on the death panel (v0.37; was 3 seconds).
  if(!(player.dead>0)){
    // Movement: joystick drag or keyboard steers; otherwise walk to a tapped point.
    let mx=0,my=0;
    if(settings.move==='hold'&&joy.id!==null&&(joy.active||performance.now()-joy.t0>HOLD_MS)){
      // Hold to move: walk toward wherever your finger is pressing.
      const r=cv.getBoundingClientRect(),px=cv.width/r.width/S,wx=camX+(joy.cx-r.left)*px,wy=camY+(joy.cy-r.top)*px,dx=wx-player.x,dy=wy-(player.y-6);
      if(Math.hypot(dx,dy)>5){mx=dx;my=dy}
    }else if(joy.active){const d=Math.hypot(joy.dx,joy.dy);if(d>0){mx=joy.dx/d;my=joy.dy/d}}
    if(keys.w||keys.arrowup)my-=1;if(keys.s||keys.arrowdown)my+=1;if(keys.a||keys.arrowleft)mx-=1;if(keys.d||keys.arrowright)mx+=1;
    // Held by Grasp of the Deep or stunned by the Toll (v0.63): no walking until it wears off.
    if(player.mireT>0)player.mireT=Math.max(0,player.mireT-dt); // the Drowned Prior's grip (v0.66): slowed, not held
    if(player.tollT>0)player.tollT=Math.max(0,player.tollT-dt);
    if(player.hideT>0)player.hideT=Math.max(0,player.hideT-dt); // Old Scar's Hide Grips (pink trick) // the Toll's slow further out (v0.79)
    if(player.held>0||player.stunT>0){player.held=Math.max(0,(player.held||0)-dt);player.stunT=Math.max(0,(player.stunT||0)-dt);mx=0;my=0;player.tx=null}
    const steering=mx!==0||my!==0;if(steering)player.lastMove={x:mx,y:my}; // which way you were heading when you took an exit
    if(player.fd>0){player.fd-=dt;if(steering||player.tx!==null){player.fd=0;log('You get back up.','#9aa')}
      // Still Water (Monk fork): health and mana come back fast while you lie there.
      if(player.fd>0&&player.fdStill){player.hp=Math.min(maxHP(player.lvl),player.hp+maxHP(player.lvl)*player.fdStill*dt);player.mp=Math.min(maxMP(player.lvl),player.mp+maxMP(player.lvl)*player.fdStill*dt)}
      // Perfect Split (Monk fork): standing up stuns the mob you kept.
      if(!(player.fd>0)&&player.fdStand){const k=player.fdKeep;if(k&&!k.dead){player.dir=k.x<player.x?-1:1;k.stun=player.fdStand*durMult(k);k.mez=0;floatText(k.x,k.y-26,'STUNNED','#9fb8e0')}player.fdStand=0}}
    if(player.shroud)shroudTick(); // Grave Shroud (js/combat.js): ends when he's up or the pet is gone
    hopClear=hopAir(); // HOP2: mid-hop you pass over low things (bushes, the campfire; logs on a horse)
    if(steering&&!(player.fd>0)){const d=Math.hypot(mx,my);player.fx=mx/d;player.fy=my/d;player.tx=null;player.sit=false;moveToward(player,player.x+mx/d*20,player.y+my/d*20,pSpeed(),dt);}
    else if(player.tx!==null){const fd=Math.hypot(player.tx-player.x,player.ty-player.y);if(fd>1){player.fx=(player.tx-player.x)/fd;player.fy=(player.ty-player.y)/fd}const tg=player.tapGoal,mine=tg&&tg.x===player.tx&&tg.y===player.ty,ox=player.x,oy=player.y;
      let done=mine?pathTo(player,player.tx,player.ty,pSpeed(),dt,tg.W):moveToward(player,player.tx,player.ty,pSpeed(),dt);
      // Safety net: a tapped walk never steps onto a way-out tile you didn't tap (sliding along a wall could), so it can't carry
      // you out of the area by accident. Step back; if that keeps happening, the stuck check below ends the walk.
      if(mine&&tg.W){const G=tg.W.G;
        if(outAt(G,player.x,player.y)&&!outAt(G,ox,oy)){player.x=ox;player.y=oy;done=false}}
      if(done){player.tx=null;player.tapGoal=null}
      else if(mine){const mvx=player.x-ox,mvy=player.y-oy,md=Math.hypot(mvx,mvy);
        if(md>0.01){player.fx=mvx/md;player.fy=mvy/md} // face the way you actually walk round things, not straight at the goal
        // A tapped walk that stops getting anywhere (a mob or pet standing in a gap) ends after half a second instead of walking on the spot.
        player.stuckT=md<pSpeed()*dt*0.2?(player.stuckT||0)+dt:0;if(player.stuckT>0.5){player.tx=null;player.tapGoal=null}}}
    hopClear=0;hopLand(steering||player.tx!==null,dt);
    if(player.cast&&(steering||player.tx!==null)){player.cast=null;log('Your spell is interrupted. Stand still to cast.','#ffb37a')}
    if(player.cast){player.cast.time+=dt;const a=player.cast.a,t=player.cast.t;
      // Keep aiming at an enemy that moves while you cast (CF1, owner Dec 14). A few pixels of slack so you never flicker
      // when it stands straight above or below you. Teammates see it too: your facing is in every position update.
      if(a.tgt&&castAimed(a)&&t&&t.def&&!t.dead&&Math.abs(t.x-player.x)>CAST_SLACK)player.dir=t.x>player.x?1:-1;
      if(player.cast.time>=a.cast){player.cast=null;
        if(a.tgt&&(!t||t.dead)){log('Your target is gone.','#9aa')}
        else if(a.tgt&&dist(player,t)>a.range*1.2){log('Your target moved out of range.','#ff8a80')}
        else if(a.mana&&player.mp<manaCost(a)){log('Not enough mana.','#ff8a80')}
        else{player.mp-=manaCost(a);player.cds[a.id]=cdFor(a);applyAbility(a,t)}}}
    sfxCastTick(); // sound (js/audio.js): the wind-up follows the cast bar, faded if the cast is cut short
    player.gcd=Math.max(0,player.gcd-dt);
    tickLateHits(dt); // Rogue Stab's second dagger (js/combat.js)
    for(const k in player.cds)player.cds[k]=Math.max(0,player.cds[k]-dt);
    // Auto-cast: whenever your target is in range, the main spell repeats when it's ready, even if the mob hasn't noticed you
    // (v0.33.3, owner: run past and hit things). Not from Hide (a Rogue's Backstab opener) or Feign Death and not on a sleeping mob.
    // Normal mana cost. Pauses below 15% mana so there's always enough left to heal.
    // A spell you tapped during the cooldown goes first; auto-cast waits its turn.
    if(player.queued&&(time>player.queued.until||player.dead))player.queued=null;
    if(player.queued&&!player.cast&&player.gcd<=0){const q=player.queued.a;player.queued=null;cast(q);}
    autoNext(); // Settings "When my target dies" (below)
    const tg=player.target;
    if(!player.queued&&settings.autoCast&&tg&&tg!==player.held&&!tg.dead&&!charmOf(tg)&&!hidden()&&!(player.fd>0)&&!(tg.lost>0)&&!(tg.mez>0)&&!(tg.root>0&&!settings.autoRoot)&&!player.cast&&player.gcd<=0&&!player.sit&&dist(player,tg)<=(ABI[loadout[0]].range||80)&&(!C.mana||player.mp>maxMP(player.lvl)*0.15))castSlot(0,true);
    const fight=inCombat(),L=player.lvl,fire=player.sit&&nearFire()?2:1,f=(1+L*0.1)*fire;
    if(!fight)player.lsUsed=false; // Last Stand comes back once the fight is over
    if(fire>1&&!player.warmed){player.warmed=true;log("The fire's warmth speeds your rest.",'#ffb347')}if(!player.sit)player.warmed=false;
    // Out of combat (owner, Nov 18: no potions in this game): health and mana come back fast,
    // about 5% a second standing (full in ~20s) and 12% sitting (full in ~8s); the campfire doubles it.
    // In a fight the old slow rates stay, so fight balance and the sim's fight numbers don't move.
    if(fight)player.mp=Math.min(maxMP(L),player.mp+(player.sit?4:1)*fightRegen(L)*fire*wisRegen()*dt); // grows with your mana bar, WIS speeds it (stats pass). (Clarity's x1.5 was cut in B2, Dec 6.)
    else player.mp=Math.min(maxMP(L),player.mp+maxMP(L)*(player.sit?0.12:0.05)*fire*dt);
    // Heals over time (Cleric's Renew) tick every 2s; each tick also burns nearby undead.
    if(player.hots&&player.hots.length)for(let i=player.hots.length-1;i>=0;i--){const o=player.hots[i];o.t-=dt;o.next-=dt;
      if(o.next<=0){o.next+=HOT_TICK;const h=Math.round(o.heal*rr(ROLL.soft[0],ROLL.soft[1]));player.hp=Math.min(maxHP(L),player.hp+h);floatText(player.x,player.y-22,'+'+h,'#7dffa6');if(o.holy)holyPulse(o.heal*o.holy,o.name,o.holyAll);}
      if(o.t<=0)player.hots.splice(i,1);}
    if(!fight)player.hp=Math.min(maxHP(L),player.hp+maxHP(L)*(player.sit?0.12:0.05)*fire*dt);
    for(const k in player.buffs)player.buffs[k]=Math.max(0,player.buffs[k]-dt);
    if(player.ward>0)player.ward-=dt; // Warding Renew's block lasts as long as the Renew
    // Level 12 and 14 fork timers (v0.44).
    if(player.vshieldT>0){player.vshieldT-=dt;if(player.vshieldT<=0)player.vshield=0} // Verdant Touch's shield fades
    if(player.kidneyT>0){player.kidneyT-=dt;if(player.kidneyT<=0)player.kidney=0}
    if(player.spareT>0)player.spareT-=dt; // Double Hop's stored hop comes back
    if(player.wrathT>0){player.wrathT-=dt;if(player.wrathT<=0&&player.wrath){const w=player.wrath; // Divine Wrath: the aura ends in a blast
      burst(player.x,player.y-6,'#ffd27a',22,true);floatText(player.x,player.y-30,'DIVINE WRATH','#ffd27a',true);
      mobs.filter(m=>!m.dead&&dist(m,player)<=w.r).forEach(m=>hitMob(m,w.dmg*(isUndead(m)?1.5:1)*rr(ROLL.soft[0],ROLL.soft[1])*(1-m.def.armor),'direct','Divine Wrath'))}}
    if(player.drainM){const dm=player.drainM.m;if(dm.dead||!(dm.aslow>0)||mobs.indexOf(dm)<0)player.drainM=null;else player.mp=Math.min(maxMP(L),player.mp+maxMP(L)*player.drainM.x*dt)} // Mind Drain
    if(!fight)player.tempo=0; // Battle Tempo starts over each fight
    // Bard songs pulse every 3s while they play: walking, fighting or sitting.
    if(player.songs&&player.songs.length){player.songNext-=dt;if(player.songNext<=0){player.songNext+=SONG_EVERY;player.songs.forEach(id=>songPulse(ABI[id],1))}}
  }
  rangeShow=Math.max(0,rangeShow-dt);
  // Holy ground (Paladin's Consecrate): once a second, heals you if you stand in it and burns undead inside.
  // Venom Totem and Volley ("all") hurt any mob that's fighting you inside them; idle mobs aren't pulled.
  for(let i=grounds.length-1;i>=0;i--){const g=grounds[i];g.t-=dt;g.next-=dt;
    if(g.next<=0){g.next+=g.every||1;
      if(g.heal&&!player.dead&&Math.hypot(player.x-g.x,player.y-g.y)<=g.r){const h=Math.max(1,Math.round(g.heal));player.hp=Math.min(maxHP(player.lvl),player.hp+h);floatText(player.x,player.y-22,'+'+h,'#ffd27a')}
      if(g.heal&&g.team)netTeamHeal(g.name,g.heal*g.team,p=>Math.hypot(p.x-g.x,p.y-g.y)<=g.r); // teammates in it, half as much (owner, Dec 15)
      // Mending Totem (Shaman fork) poisons only the nearest mob; Pinning Volley (Ranger fork) roots each mob once.
      const inG=mobs.filter(m=>!m.dead&&m.state==='chase'&&Math.hypot(m.x-g.x,m.y-g.y)<=g.r).sort((a,b)=>Math.hypot(a.x-g.x,a.y-g.y)-Math.hypot(b.x-g.x,b.y-g.y));
      (g.one?inG.slice(0,1):inG).forEach(m=>{
        if(g.pin&&g.pinned.indexOf(m)<0){g.pinned.push(m);m.rootBrk=0;m.root=Math.max(m.root||0,g.pin*durMult(m));floatText(m.x,m.y-26,'PINNED','#e8e2cf')}
        if(g.all)hitMob(m,g.dmg*rr(ROLL.soft[0],ROLL.soft[1])*(1-m.def.armor),'dot',g.name);else if(isUndead(m))hitMob(m,g.dmg*rr(ROLL.soft[0],ROLL.soft[1]),'holy',g.name)});}
    if(g.t<=0){grounds.splice(i,1);log((g.name==='Consecrate'?'The holy ground':'Your '+g.name)+' fades.','#9aa')}}
  // Spike Traps: the first mob to step in sets it off.
  for(let i=traps.length-1;i>=0;i--){const tr=traps[i];tr.t-=dt;
    const m=mobs.find(m=>!m.dead&&Math.hypot(m.x-tr.x,m.y-tr.y)<=reachOf(m)+1); // mobs stop reach px from you to swing, so a trap at your feet still catches them
    if(m){traps.splice(i,1);burst(tr.x,tr.y-2,'#cfc8b2',10,true);floatText(m.x,m.y-28,'SNAP!','#ffd27a');
      // Blast Trap (Ranger fork): hits every mob near the trap and knocks them back from it.
      const hit=tr.blast?mobs.filter(o=>!o.dead&&Math.hypot(o.x-tr.x,o.y-tr.y)<=tr.blast):[m];
      hit.forEach(o=>{hitMob(o,tr.dmg*rr(ROLL.soft[0],ROLL.soft[1])*(1-o.def.armor),'direct',tr.name);if(!o.dead&&tr.knock&&!o.def.boss)knockBack(o,tr.knock,tr.x,tr.y)});
      if(!m.dead){m.dots=m.dots.filter(d=>d.id!=='bleed');m.dots.push({id:'bleed',name:'Bleed',t:tr.bleedT||12,next:3,dmg:tr.bleed})}}
    else if(tr.t<=0){traps.splice(i,1);log('Your '+tr.name+' rusts away.','#9aa')}}
  if(decoy){decoy.t-=dt;if(decoy.t<=0){burst(decoy.x,decoy.y-6,'#c8a0ff',8);decoy=null;log('Your Phantasm fades.','#9aa')}}
  tickBubbles(dt); // v0.190: bubbles fade everywhere, not only on the old Gate Road
  if(zoneId==='over'){updateNPCs(dt);updateCritters(dt);}
  folkTick(dt); // a townsperson on the move (TU1a, js/world.js)
  tutTick(dt); // the wizard's tutorial (TU1, js/tutorial.js)
  folkWalkUp(); // walked up to a townsperson you tapped: they talk and open their service
  {const CAc=curArea();if(CAc)updateAreaCritters(CAc,dt);} // area critters (v0.49)
  if(typeof ambTick==='function')ambTick(dt); // area ambience (Dec 13): follows your area and where you stand
  if(typeof musTick==='function')musTick(); // area music (MUS1, js/music.js)
  if(!player.dead){checkPortals();soulTick()} // soulTick: walk into your soul to take it back (js/combat.js)
  updatePet(dt);
  if(partyN>1&&!netGuestMirror())groupExtras(spawns);
  // The group got smaller: extras for more players than are here fade out unless they're in a fight.
  spawns.forEach(sp=>{if(sp.extra&&sp.mob&&sp.need>partyN&&!sp.mob.dead&&sp.mob.state!=='chase'){const m=sp.mob,i=mobs.indexOf(m);m.dead=true;sp.mob=null;sp.timer=1;if(i>=0)mobs.splice(i,1);if(player.target===m)player.target=null}});
  if(!netGuestMirror())spawns.forEach(sp=>{if(!sp.mob&&!(sp.need>partyN)){sp.timer-=dt;if(sp.timer<=0){spawn(sp);rollRare(curArea())}}}); // every respawn has a small chance to bring out the area's rare
  mobs.forEach(m=>{
    if(m.dead)return;
    if(m.kh)kingHeadTick(m,dt); // the Skeleton King tearing his head off: the clock runs and the bats come out even while he's stunned (js/world.js)
    if(m.def.swoop&&m.lord&&!m.mirror&&(m.state!=='chase'||m.lord.dead)){batGone(m);return} // a bat whose fight is over flies back into him (swoop: only his bats; without it Malrec's drifting candle wisps were removed as they appeared, Nov 30 to Dec 14)
    if(m.def.end)malClock(m,dt); // his fires, arms and candles (js/malrec_fight.js): they run whatever else is happening to him
    if((m.ent||m.entHold||m.def.end)&&malrecEntTick(m,dt))return; // Brother Malrec praying or rising, his deacons waiting with him (js/malrec_entrance.js)
    if(m.mirror){mirrorTick(m,dt);return} // multiplayer guest: a copy of the host's monster (js/net.js)
    if(tickDots(m,dt))return;
    if(m.lying&&m.state!=='idle')lieUp(m); // a face-down dead pulled, hit or called by its pack: it gets up first (js/world.js)
    if(m.getUp>0){m.getUp-=dt;return} // still getting to its feet: it can be hit, but doesn't move or attack yet
    if(m.climb>0){m.climb-=dt;return} // still climbing out of its wall hole (HOLE_CLIMB in js/world.js): it can be hit, but doesn't move or attack yet
    if(m.root>0){m.root-=dt;if(m.root<=0)log('The root on '+m.def.name+' wears off.','#ffb37a')}
    if(m.snare>0){m.snare-=dt;if(m.snare<=0)log('The snare on '+m.def.name+' wears off.','#9aa')}
    if(m.aslow>0)m.aslow-=dt;
    if(m.discord>0)m.discord-=dt;
    if(m.calm>0)m.calm-=dt;
    if(m.weak&&m.weak.t>0)m.weak.t-=dt; // Judgment / Rebuke
    if(m.crack>0)m.crack-=dt; // Sunder
    if(m.tiger>0)m.tiger-=dt; // Tiger Leap's window
    if(m.chill>0){m.chillT-=dt;if(m.chillT<=0)m.chill=0}
    if(m.chantT>0)m.chantT-=dt; // a chanter's song (v0.62)
    if(m.casting&&(m.mez>0||m.stun>0||m.fear>0||m.lost>0||m.state!=='chase'||(player.dead&&!m.casting.foe)))interruptCast(m); // foe: casting at your partner (multiplayer) keeps going while you're down
    if(m.mez>0){m.mez-=dt;if(m.mez<=0)log(cap(m.def.name)+' wakes up.','#ffb37a');return;} // asleep: stands still until hit or the mez ends
    if(m.stun>0){m.stun-=dt;return;} // stunned: no moving, no attacking
    if(m.rising>0){m.rising-=dt;return} // v0.194: a finale boss still coming back up (out of the water, out of the dark)
    const spd=(m.spd||m.def.spd)*(m.snare>0?MOBX.snare:1)*(m.root>0?0:1)*(1-MOBX.chill*(m.chill||0)); // each chill stack: -12% speed
    if(m.state==='drift'){wispDrift(m,dt,spd);return} // a candle wisp drifting to Brother Malrec (v0.63)
    if(m.state==='idle'){
      if(m.lying){} // face down in the water: doesn't stir until someone comes within LIE.r (noticeRange) or it's pulled
      else mobStroll(m,dt);
      // Notice range scales gently with level (noticeRange, js/combat.js; B2 Dec 6): each player at their own level, pets 0.8x of yours.
      // Noticing needs line of sight (v0.339, owner Dec 1: mobs noticed you through walls and round corners); same wall
      // test as spells (sightClear, js/path.js). A pack still helps a packmate it can't see (engage pulls the group).
      if(!m.aloof&&!player.dead&&!(player.fd>0)&&!hidden()&&!(m.calm>0)&&dist(m,player)<noticeRange(m,player.lvl)&&m.lv>player.lvl-3&&!arriveHold(m)&&sightClear(m,player)){engage(m);log(cap(m.def.name)+' notices you!','#ffb37a')}
      else if(!m.aloof&&pet&&dist(m,pet)<noticeRange(m,player.lvl)*0.8&&m.lv>player.lvl-3&&!arriveHold(m)&&sightClear(m,pet)){engage(m,true);log(cap(m.def.name)+' notices your skeleton!','#ffb37a')}
      else if(net.shared&&net.role==='host'&&!m.aloof&&!(m.calm>0)){const q=peersHere().find(p=>!p.hid&&dist(m,p)<noticeRange(m,p.lv)&&m.lv>(p.lv||1)-3&&sightClear(m,p));if(q)engage(m,false,q.id)} // multiplayer: it notices another player
    }else if(m.state==='chase'){
      const pOut=player.dead&&!allyOn(m); // multiplayer: with you down, a monster on your partner keeps at them
      if(pOut){m.state='return';return}
      if(m.fear>0){m.fear-=dt;if(spd>0)fearThink(m,player,spd*0.7,dt);return} // feared: zig-zags away from you and steers clear of other camps (js/path.js)
      // Evaded: stands confused, doesn't turn or attack. If you Hide meanwhile, it gives up and walks home.
      if(m.lost>0){m.lost-=dt;if(hidden()){m.lost=0;m.state='return';m.threat.p=0;log(cap(m.def.name)+' loses track of you.','#9aa');return}
        // Brawl (Rogue Evade with 2+ on him, v0.319): confused, it swings at the nearest other monster in reach instead.
        if(m.brawl&&!m.def.boss&&!m.def.named){const o=mobs.filter(q=>q!==m&&!q.dead&&!q.def.boss&&!q.def.named&&q.state==='chase'&&dist(q,m)<=reachOf(m)+pad(q)+6).sort((p,q)=>dist(p,m)-dist(q,m))[0];
          if(o){m.dir=o.x>m.x?1:-1;m.atk-=dt;if(m.atk<=0){m.atk=MOBX.atk;animSwing(m,o);
            hitMob(o,(m.def.dmg+m.def.dmgl*m.lv)*rr(0.7,1.25)*weakX(m),'brawl',m.def.name,'npc');if(!o.dead)floatText(o.x,o.y-26,'confused!','#bdbdbd',0,'small')}}}
        return}
      const v=victim(m);
      if(m.allyHad&&v===player&&m.threat.p<=0&&m.threat.pet<=0&&!topAlly(m)){m.state='return';m.allyHad=0;return} // the other player shook it off (Feign, Evade, death): it goes home
      if(v===player&&player.fd>0&&!player.shroud&&m!==player.fdKeep){m.state='idle';m.wx=m.x;m.wy=m.y;m.threat.p=0;return} // fooled by Feign Death; stays where it is, no heal
      const d=dist(m,v);
      if(m.def.adds)namedAdds(m);
      if(m.def.callAt&&rareCall(m,dt,spd))return; // the Pale Rat running for help
      if(m.def.boss&&bossThink(m,dt))return;if(m.dead||pOut)return; // casting: stands still
      // Dungeon 1 (v0.63): healers, the Prior's Grasp of the Deep, the Bellringer's Toll, Malrec's Candle Wake.
      if(m.def.wake&&!(m.mf&&m.mf.p2>=0))candleWake(m,dt); // the wisps belong to his first half; after that the candles are his
      if(m.def.end&&malThink(m,dt))return;if(m.dead||pOut)return; // Malrec's ring of fire
      if(m.def.heal&&healThink(m,dt))return;if(m.dead||pOut)return;
      if(m.def.grasp&&graspThink(m,dt))return;if(m.dead||pOut)return;
      if(m.def.toll&&tollThink(m,dt))return;if(m.dead||pOut)return;
      if(m.def.birth&&birthThink(m,dt))return; // Brother Tallow growing a wisp: stands still
      if(m.def.cast&&mobCast(m,dt))return;if(m.dead||pOut)return; // chapel casters (v0.62): stand still while the bar fills
      if(m.def.chant)chantThink(m,dt);if(m.def.brand)brandThink(m,dt);if(m.def.burn)burnThink(m,dt);if(m.def.blink)wispBlink(m,dt);
      if(m.def.flee&&wolfFlee(m,dt,spd))return; // a wolf running off at low health
      if(m.def.charge&&boarCharge(m,v,d,dt,spd))return; // the boar lowering its head or rushing in
      if(m.def.swoop){batSwoop(m,v,d,dt,spd);return} // the Skeleton King's bats circle you instead (js/world.js)
      if(d>reachOf(m)){if(spd>0)pathTo(m,v.x,v.y,spd,dt)} // around trees and walls, not into them (js/path.js). reach: every enemy stops a few pixels off you, its attack frames lunge in (Art, v0.225)
      else{m.dir=v.x>m.x?1:-1;m.aimX=v.x;m.aimY=v.y;m.near=0.2;const a0=m.atk;m.atk-=dt;if(net.state==='on')netWindup(m,a0,v);if(m.atk<=0){m.atk=MOBX.atk*(m.aslow>0?(m.aslowX||MOBX.aslow):1)*(m.discord>0?MOBX.discord:1); // Slow Mind 60% slower, Drowsy 40%, Bard's Discord 25%
        animSwing(m,v); // looks only (js/anim.js): the lunge and slash
        if(net.state==='on')netSwing(m,v); // multiplayer: everyone sees it (and the player it's at takes the hit on their phone)
        if(v===decoy||(v&&v.pdec)){floatText(v.x,v.y-20,'miss','#c8a0ff')}else if(v&&(v.net||v.rpet)){}else if(v===pet||v===pet2)hurtPet(m,v);else hurtPlayer(m)}}
    }else if(m.state==='return'){
      mobGoHome(m,dt)
    }
  });
  pastTick(dt); // ED1: the monsters you can see past a joined border (js/past.js)
  updateHazards(dt);finaleTick(dt);if(shakeT>0)shakeT=Math.max(0,shakeT-dt);
  for(let i=hands.length-1;i>=0;i--){hands[i].t+=dt;if(hands[i].t>hands[i].life)hands.splice(i,1)}
  soonTick(dt); // v0.194: a vanished boss's kill lands a moment later
  {const DA=curArea();if(DA&&DA.drain)drainTick(DA,dt)} // v0.198: the Prior's flood drains away toward the middle
  for(let i=rings.length-1;i>=0;i--){rings[i].t+=dt;if(rings[i].toll)tollWave(rings[i]);if(rings[i].t>rings[i].life)rings.splice(i,1)}
  for(let i=floats.length-1;i>=0;i--){floats[i].t+=dt;if(floats[i].t>(floats[i].life||1.1))floats.splice(i,1)}
  for(let i=pillars.length-1;i>=0;i--){pillars[i].t+=dt;if(pillars[i].t>pillars[i].life)pillars.splice(i,1)}
  for(let i=parts.length-1;i>=0;i--){const p=parts[i];p.t+=dt;p.x+=p.vx*dt;p.y+=p.vy*dt;if(p.t>p.life)parts.splice(i,1)}
  rideTick(dt); // your horse: auto-mount when calm, off when hit (js/mount.js; does nothing in the sim)
  fxTick(dt); // swing, hit and death animations, the Bone Throw (js/anim.js)
  for(let i=beams.length-1;i>=0;i--){beams[i].t+=dt;if(beams[i].t>0.15)beams.splice(i,1)}
}
// An idle mob's walk: its route, beside its leader, or wandering round home. Also used past a joined border (js/past.js).
function mobStroll(m,dt){
  if(m.sp.route)walkRoute(m,dt); // Greyfang walks his loop
  else if(m.sp.follow&&m.sp.follow.mob&&!m.sp.follow.mob.dead){const L=m.sp.follow.mob;m.wx=L.x+m.sp.fo.x;m.wy=L.y+m.sp.fo.y;pathTo(m,m.wx,m.wy,m.def.spd*0.5,dt);m.hx=m.x;m.hy=m.y} // pack wolves keep at his side
  else if(m.arrCalm&&arriveHold(m)){} // calm after your arrival: stands its ground, doesn't wander into you
  else{m.wt-=dt;if(m.wt<=0){m.wt=rr(2,6);m.wx=m.hx+rr(-20,20);m.wy=m.hy+rr(-14,14);if(blocked(m.wx,m.wy)){m.wx=m.hx;m.wy=m.hy}}
    moveToward(m,m.wx,m.wy,m.def.spd*0.35,dt);}
}
// Walking home after a fight: full health and a clean slate on arrival.
function mobGoHome(m,dt){
  if(pathTo(m,m.hx,m.hy,m.def.spd*1.6,dt)||Math.hypot(m.x-m.hx,m.y-m.hy)<3){m.state='idle';if((m.gn||1)!==partyN)mobScale(m); /* multiplayer: back home, it takes the group size */m.allyHad=0;m.hp=m.maxhp;m.root=0;m.snare=0;m.aslow=0;m.chill=0;m.mark=0;m.weak=null;m.crack=0;m.ruin=0;m.fled=false;m.fleeT=0;m.fleeTo=null;m.rush=false;m.wind=0;m.howled=false;m.shouted=false;m.chantT=0;m.casting=null;m.bolt=undefined;m.brandCd=undefined;m.healCd=undefined;m.graspCd=undefined;m.tollCd=undefined;m.riseCd=undefined;m.riseN=0;m.wakes=0;kingHeadReset(m);if(m.def.birth)birthReset(m)}}
// A mob's DoTs tick (yours and your pet's). Returns true if the mob died. Shared with the multiplayer guest's mirrors (js/net.js).
function tickDots(m,dt){
    for(let i=m.dots.length-1;i>=0;i--){const d=m.dots[i];d.t-=dt;d.next-=dt;
      // Shaman's small stacking bonus: each DoT ticks 10% harder for every other DoT on the same mob.
      // Thornsnare ticks only while the mob is walking (not while it stands and swings, or is held).
      if(d.next<=0&&d.walk&&(m.root>0||m.stun>0||m.mez>0||m.state!=='chase'||dist(m,victim(m))<=reachOf(m)+1)){d.next+=DOT_TICK}
      else if(d.next<=0){d.next+=DOT_TICK;const sx=C.dotStack&&!d.pet?1+C.dotStack*(m.dots.filter(o=>!o.pet).reduce((n,o)=>n+(o.cnt||1),0)-(d.cnt||1)):1; // Stinging Swarm counts as two
        const ds=d.id==='mrot'&&m.aslow>0&&m.deepSlow?m.deepSlow:1; // Deep Slow (Enchanter fork): Mind Rot hits harder on a slowed mob
        hitMob(m,d.dmg*sx*ds*rr(ROLL.soft[0],ROLL.soft[1]),'dot',d.name||'Creeping Rot',d.pet?'pet':undefined);if(m.dead)return true;}
      if(d.t<=0){m.dots.splice(i,1);if(d.boom){bombGo(m,d);if(m.dead)return true}log((d.name||'Creeping Rot')+' on '+m.def.name+' wears off.','#9aa')}}
  return false}
// Settings → Combat "When my target dies" (owner, Dec 6; replaced the old "1st hit" toggle, which read as something else).
// 'pick': select the nearest monster already fighting you, your pet or your group (a chasing one, so never a new pull), and
// hold it: Auto doesn't swing at it (player.held) until you tap it or cast at it, so nothing in a group dungeon gets hit by
// surprise. 'hit': select it and cast your main attack, and Auto carries on. 'off': nothing is selected, as before.
// Sims never use it (simState.busy), so the sim baseline stays the same.
function autoNext(){
  const was=player.prevTgt;player.prevTgt=player.target;
  if(player.held&&(player.held.dead||player.held!==player.target))player.held=null;
  if(!was||!was.dead||(player.target&&!player.target.dead)||settings.nextTgt==='off'||player.dead||simState.busy)return;
  const m=mobs.filter(x=>!x.dead&&!x.ent&&x.state==='chase'&&!(x.mez>0)&&!charmOf(x)&&dist(x,player)<160).sort((a,b)=>dist(a,player)-dist(b,player))[0];
  if(!m)return;
  player.target=m;player.prevTgt=m;
  if(settings.nextTgt==='hit'){player.held=null;if(!(m.root>0&&!settings.autoRoot))castSlot(0,true)}
  else player.held=m;
}
