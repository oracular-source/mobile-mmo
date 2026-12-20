// Developer panel (open the game with ?dev). Testing only.
'use strict';
/* ---------- Developer tools ---------- */
const WIZ_LAP=[[17.6,8.6],[16.4,11.6],[17.2,12.6],[25.2,12.8],[25.2,8.4],[22.4,7.4],[18.6,7.4],[17.6,6.4]]; // the gems' stall, below the hearth, the stable master, the bank, home
function devAct(a){
  const L=player.lvl;
  if(a==='lvlup'||a==='lvldn'){player.lvl=Math.max(1,Math.min(TEST_MAX,L+(a==='lvlup'?1:-1)));player.xp=0;player.hp=maxHP(player.lvl);player.mp=maxMP(player.lvl);player.cds={};save();if(soul.list.length){soulForget();netSoul();log('Dev: your souls are let go (they held XP for the old level).','#ff8a80')}applyForks();syncBar();buildControls();log('Dev: level '+player.lvl+'.','#ff8a80')}
  else if(a==='heal'){player.hp=maxHP(L);player.mp=maxMP(L);if(pet)pet.hp=pet.maxhp;log('Dev: full health and mana.','#ff8a80')}
  else if(a==='cds'){player.cds={};player.gcd=0;log('Dev: cooldowns reset.','#ff8a80')}
  else if(a==='skin'){dev.skin=!dev.skin;log('Dev: default skin '+(dev.skin?'on':'off')+'.','#ff8a80')}
  else if(a==='old'){dev.old=!dev.old;log('Dev: old look '+(dev.old?'on':'off')+'.','#ff8a80')}
  else if(a==='wizwalk'){const w=zoneId==='town'&&curArea().folk.find(n=>n.folk==='wizard'); // TU1a: a lap of the square to look at his walk
    if(!w)log('Dev: the wizard walks in town. Go there first.','#ff8a80');
    else if(w.walk)log('Dev: he is already walking.','#ff8a80');
    else{folkWalk(w,WIZ_LAP,0,()=>log('Dev: the wizard is back at his orb.','#ff8a80'));log('Dev: the wizard takes a lap of the square. Follow him.','#ff8a80')}}
  else if(a==='mount'){toggleMount()}
  else if(a==='god'){dev.god=!dev.god;log('Dev: god mode '+(dev.god?'on':'off')+'.','#ff8a80')}
  // Death souls (owner, Nov 29): die on the spot to test the soul. Tops your XP up first so the soul has something to hold
  // (a fresh level from Level +/− has none); levels 1-5 are free deaths, so it says so instead.
  else if(a==='die'){if(player.dead>0){log('Dev: already dead. Tap Respawn.','#ff8a80');return}if(!curArea()){log('Dev: no souls here (testing grounds and the Old Zone).','#ff8a80');return}
    if(L<=SOUL_FREE_LV)log('Dev: levels 1-'+SOUL_FREE_LV+' die for free (no soul). Use Level + to reach '+(SOUL_FREE_LV+1)+'.','#ff8a80');
    else if(L<LEVEL_CAP&&player.xp<Math.round(need(L)*SOUL_XP)){player.xp=Math.round(need(L)/2);save();log('Dev: XP set to half the level so the soul has something to hold.','#ff8a80')}
    playerDie({def:{name:'a DEV test'}})}
  else if(a==='soultip'){soul.told=0;saveSoul();log('Dev: your next death with a soul shows the first-soul line again.','#ff8a80')} // owner's test of the one-time line
  else if(a==='kill'){const t=player.target;if(t&&!t.dead)hitMob(t,t.hp+999,'direct','dev strike');else log('Dev: no target.','#ff8a80')}
  // Loot by rarity (owner, Nov 27): pick the colour you want to test. Every pink for your class, including named and Malrec ones.
  else if(a==='white'){giveItem(pick(COMMONS));saveInv()}
  else if(a==='gear'){giveItem(pick(UNCOMMONS));saveInv()}
  else if(a==='pink'){giveItem(pick(Object.keys(ITEMS).filter(id=>ITEMS[id].rar==='named'&&ITEMS[id].slot&&forMe(id)&&!ITEMS[id].retired)));saveInv()}
  // Your weapon type's whole Zone 1 ladder (white to Malrec), for testing weapon looks as they get built.
  else if(a==='wpns'){Object.keys(ITEMS).filter(id=>ITEMS[id].slot==='weapon'&&forMe(id)).sort((x,y)=>(ITEMS[x].look||0)-(ITEMS[y].look||0)).forEach((id,i)=>giveItem(id,1,i));saveInv()}
  else if(a==='rare'){giveItem(pick(RARES));saveInv()}
  else if(a==='boss'){giveItem(pick(BOSS1));saveInv()}
  else if(a==='malrecdone'){lootMem.first.malrec=1;saveLoot();log('Dev: Iris counts as killed: the stable master will sell you the horse.','#ff8a80')}
  else if(a==='horsegive'){if(dev.mount)toggleMount();horse.own=1;saveHorse();mountBtnSync();log('Dev: you own the real horse: it comes by itself after a few calm seconds and a hit gets you off.','#ff8a80')} // UI5: the real rules, not the DEV mount
  else if(a==='horsereset'){horseOff('quiet');horse.own=0;saveHorse();mountBtnSync();log('Dev: you no longer own a horse.','#ff8a80')}
  else if(a==='copper5k'){inv.copper+=5000;saveInv();log('Dev: +5000 copper.','#ff8a80')}
  else if(a==='copper'){inv.copper+=500;saveInv();log('Dev: +500 copper.','#ff8a80')}
  // Give item by name (PT3.1, owner Dec 13): restore a lost drop. Exact id or name first, then the first partial name match.
  else if(a==='give'){const q=(($('devgive')||{}).value||'').trim().toLowerCase();const ids=Object.keys(ITEMS);
    const id=q&&(ids.find(k=>k.toLowerCase()===q||ITEMS[k].name.toLowerCase()===q)||ids.find(k=>ITEMS[k].name.toLowerCase().indexOf(q)>=0));
    if(id){giveItem(id,1,0,0,true);saveInv();log('Dev: gave '+ITEMS[id].name+'.','#ff8a80')}else log('Dev: no item matches "'+q+'".','#ff8a80')}
  else if(a==='orbs'){giveItem('orb1',5);saveInv();log('Dev: +5 Enchant Orbs.','#ff8a80')}
  else if(a==='gate'){if(zoneId!=='over')enterZone('over');player.x=3.5*T;player.y=15*T+8;if(pet){pet.x=player.x;pet.y=player.y}}
  else if(a==='door'){if(zoneId!=='over')enterZone('over');player.x=DOOR.x;player.y=DOOR.y+26;player.onTile=tileAt(player.x,player.y);if(pet){pet.x=player.x;pet.y=player.y}}
  else if(a==='dun'){enterZone('dun')}
  else if(a==='crypt'){enterZone('crypt');if(pet){pet.x=player.x;pet.y=player.y}}
  else if(a==='gy'){enterZone('gy');if(pet){pet.x=player.x;pet.y=player.y}}
  else if(a==='town'){enterZone('town');if(pet){pet.x=player.x;pet.y=player.y}} // Town 1 (open since v0.168)
  else if(a==='cross'){enterZone('cross');if(pet){pet.x=player.x;pet.y=player.y}}
  else if(a==='tunnel'){enterZone('tunnel');if(pet){pet.x=player.x;pet.y=player.y}}
  else if(a==='boarcave'){enterZone('boarcave');if(pet){pet.x=player.x;pet.y=player.y}} // BOAR1 (Dec 20)
  else if(a==='wolf'){enterZone('wolf');if(pet){pet.x=player.x;pet.y=player.y}}
  else if(a==='chapel'){enterZone('chapel');if(pet){pet.x=player.x;pet.y=player.y}}
  // Dungeon 1 (v0.66, two floors): floor 1's catacomb, the Drowned Prior's pool, or floor 2 for the Bellringer or Brother Malrec.
  else if(a==='d1'||a==='prior'||a==='bell'||a==='malrec'){const f2=a==='bell'||a==='malrec';enterZone(f2?'d2':'d1');if(f2)run.home='dungeon1'; // the way out still leads to the chapel
    const to={prior:[22,14],malrec:[16,11]}[a];if(to){player.x=to[0]*T+8;player.y=to[1]*T+8}if(pet){pet.x=player.x;pet.y=player.y}}
  else if(a==='den'){if(zoneId!=='tunnel')enterZone('tunnel');player.x=26*T+8;player.y=29*T+8;if(pet){pet.x=player.x;pet.y=player.y}}
  else if(a==='bossroom'){if(zoneId!=='dun')enterZone('dun');player.x=8*T+8;player.y=8*T+8;if(pet){pet.x=player.x;pet.y=player.y}}
  else if(a==='rarespawn'){const A=curArea();if(!A||!A.rare){log('Dev: this area has no rare.','#ff8a80')}else{const m=spawnRare(A),p=areaSpot(A,{tx:A.rare.x,ty:A.rare.y+3})||areaSpot(A,{tx:A.rare.x,ty:A.rare.y});if(p){player.x=p.x;player.y=p.y}log('Dev: '+m.def.name+' is up. You are next to its spot.','#ff8a80')}}
  else if(a==='keys'){giveItem('severed_paw',3);giveItem('crown_shard',3,1);saveInv()}
  // Group scaling (GROUP_SCALE): mobs that spawn from now on are scaled as if 2 players shared them. Re-enter an area to respawn it.
  else if(a==='grp2'){partyN={1:2,2:4,4:8}[partyN]||1; // v0.188: cycles 1, 2, 4, 8 so bigger groups' packs can be seen solo
    enterZone(zoneId==='arena'?'cross':zoneId);log('Dev: mobs scaled for '+partyN+' player'+(partyN>1?'s':'')+' (area respawned).','#ff8a80')}
  else if(a==='gnaw'){const m=spawn({type:'gnaw',x:player.x+30,y:player.y,timer:0,mob:null,group:null,noRespawn:true});log('Dev: Old Gnawbone appears.','#ff8a80')}
  // Map markers (Nov 29): drop a test marker on an open tile 20-30 tiles from you (so the minimap's rim arrow shows), or clear them.
  // Quests will fill mapMarks for real later; this is only to see how markers look.
  else if(a==='mark'){const Z=MM_ZONES[zoneId]&&mmZone(zoneId);if(!Z){log('Dev: no map here.','#ff8a80')}else{
    const px=player.x/T,py=player.y/T,open=[];let far=null,fd=-1;
    for(let i=0;i<Z.w*Z.h;i++){if(Z.kind[i]!=='grass'&&Z.kind[i]!=='path')continue;const x=i%Z.w,y=(i/Z.w)|0,d=Math.hypot(x-px,y-py);if(d>=20&&d<=30)open.push([x,y]);if(d>fd){fd=d;far=[x,y]}}
    const at=open.length?open[Math.floor(rng()*open.length)]:far,cols=['#ffe14d','#6be0ff','#ff8ad8'];
    mapMarks.push({area:zoneId,x:at[0],y:at[1],label:'Test marker '+(mapMarks.length+1),col:cols[mapMarks.length%3]});
    log('Dev: marker dropped '+Math.round(Math.hypot(at[0]-px,at[1]-py))+' tiles away.','#ff8a80')}}
  else if(a==='unmark'){mapMarks.length=0;questMark();log('Dev: markers cleared.','#ff8a80')}
  else if(a==='qnext'){if(!wiz.orb){wiz.orb=1;saveWiz()}const q=questCur();if(q){quest.b=q.boss.n;quest.s=q.side?q.side.n:0;saveQuest();questMark();log('Dev: quest step '+(quest.step+1)+' finished: turn it in at the orb.','#ff8a80')}else log('Dev: the quest line is done.','#ff8a80')} // try turn-ins without the kills
  else if(a==='arena'){enterZone('arena')}
  else if(a.indexOf('sp-')===0){if(zoneId!=='arena')enterZone('arena');const f=SIM_FIGHTS.find(f=>f.id===a.slice(3));arenaSpawn(f,player.lvl);log('Dev: '+f.name+' at level '+(f.lv||player.lvl)+'.','#ff8a80')}
  else if(a==='clear'){if(zoneId==='arena'){mobs.length=0;spawns.length=0;log('Dev: arena cleared.','#ff8a80')}}
  else if(a==='watch'){simWatch.on=!simWatch.on;simWatch.st={mode:'A'};if(simWatch.on&&zoneId!=='arena')enterZone('arena');log('Dev: bot '+(simWatch.on?'plays your character (testing grounds only).':'off.'),'#ff8a80')}
  else if(a==='sim'){if(simState.busy||!BOTS[CLS])return;
    runSim({onProgress:(i,n)=>{const o=$('simout');if(o)o.textContent='Running fight set '+i+' of '+n+'…'}}).then(()=>{log('Dev: sim finished.','#ff8a80');renderDev()});renderDev();return}
  else if(a==='pace'){if(simState.busy||!BOTS[CLS])return;
    runPace({onProgress:(i,n)=>{const o=$('simout');if(o)o.textContent='Zone 1 pace: run '+i+' of '+n+'…'}}).then(()=>{log('Dev: Zone 1 pace finished.','#ff8a80');renderDev()});renderDev();return}
  else if(a==='wipe'){if(!devAct.armed){devAct.armed=true;log('Dev: tap Wipe again to erase all saves for every class.','#ff8a80');renderDev();return}
    spotHold=true;store.keys().filter(k=>k!=='ashfen-dev').forEach(k=>store.del(k));location.reload();return} // spotHold: the reload must not save your spot back
  devAct.armed=false;renderDev();
}
// Which DEV sections are open (Character open by default). Not saved; resets on reload.
const devOpen={char:true};
function renderDev(){
  const b=(a,t)=>'<button data-dev="'+a+'"'+((a==='god'&&dev.god)||(a==='mount'&&dev.mount)||(a==='skin'&&dev.skin)||(a==='old'&&dev.old)||(a==='watch'&&simWatch.on)||(a==='grp2'&&partyN>1)?' class="active"':'')+'>'+t+'</button>';
  // Sections fold away (tap a heading) so the panel isn't one long wall of buttons. Which ones are open is kept between re-draws.
  const sec=(id,title,body)=>'<details data-sec="'+id+'"'+(devOpen[id]?' open':'')+'><summary>'+title+'</summary>'+body+'</details>';
  const g=(...btns)=>'<div class="dgrid">'+btns.join('')+'</div>';
  $('devbox').innerHTML=
    sec('char','Character',g(b('lvldn','Level −'),b('lvlup','Level +'),b('heal','Full heal'),b('cds','Reset cooldowns'),b('god','God mode'),b('mount','Mount'),b('kill','Kill target'),b('die','Die here (soul test)'),b('soultip','Soul tip again')))+
    sec('loot','Loot',g(b('white','White'),b('gear','Green'),b('rare','Blue'),b('pink','Pink'),b('boss','Skeleton King item'),b('wpns','All my weapons'),b('copper','+500 copper'),b('orbs','+5 orbs')))+'<div class="dgrid"><input id="devgive" placeholder="Item name or id" style="grid-column:span 2">'+b('give','Give item')+'</div>'+
    sec('tp','Teleport',g(b('town','Town 1'),b('cross','Crossroads'),b('tunnel','Rat tunnel'),b('den','Gnawbone den'),b('gy','Graveyard'),b('crypt','Crypt'),b('wolf','Wolfwood'),b('boarcave','Boar cave'),b('chapel','Chapel'),b('d1','Dungeon 1'),b('prior','Drowned Prior'),b('bell','Bellringer'),b('malrec','Iris')))+
    // Old Zone (owner, Nov 27): the first build (Gate Road, guards, the first crypt), kept only to compare then and now.
    // Frozen: not part of the game, nobody works on it.
    sec('old','Old Zone (first build, frozen)',g(b('gate','Old gate'),b('door','Old crypt door'),b('dun','Old crypt'),b('bossroom','Old boss room')))+
    sec('test','Testing grounds',g(b('arena','Go there'),b('clear','Clear mobs'),b('watch','Bot plays me'),b('sim',simState.busy?'Sim running…':'Run sim ('+C.name+')'),b('pace','Zone 1 pace'))+
      '<p class="hint" style="margin:8px 0 4px">Spawn a test fight:</p>'+g(...SIM_FIGHTS.map(f=>b('sp-'+f.id,f.name.replace(' (armored)','').replace(' (lvl 7)',''))))+
      '<div id="simout" class="simout">'+(!BOTS[CLS]?'No playbook bot for '+C.name+' yet.':simState.lastPace&&simState.lastPace.cls===CLS&&(!simState.last||simState.lastPaceAt>simState.lastAt)?paceSummary(simState.lastPace):simState.last&&simState.last.cls===CLS?'<p><b>'+simSummary(simState.last)+'</b></p>'+simTable(simState.last,true):'Mobs spawn at your level. The sim fights each one '+SIM_SEEDS+' times at every level from 1 to 10, the Skeleton King from level 6 (a few minutes).')+'</div>')+
    sec('look','Look and galleries',g(b('old','Old look'),b('skin','Default skin'))+'<p class="hint" style="margin:8px 0 0">Classes</p><div id="skingal" class="skingal"></div><p class="hint" style="margin:8px 0 0">Monsters</p><div id="mobgal" class="skingal"></div>')+
    sec('world','World',g(b('grp2',partyN>1?'Group of '+partyN+' (tap: '+({1:2,2:4,4:8}[partyN]||1)+')':'Group of 2'),b('gnaw','Spawn Gnawbone'),b('keys','Summon keys'),b('rarespawn','Rare here'),b('mark','Map marker'),b('unmark','Clear markers'),b('qnext','Finish quest step'),b('wizwalk','Wizard walk (town)'),b('malrecdone','Iris killed (horse)'),b('horsegive','Give me my horse'),b('horsereset','Forget my horse'),b('copper5k','+5000 copper'),b('wipe',devAct.armed?'Tap again to wipe':'Wipe all saves')));
  // Every class in rags (gear tier 0) side by side, so colours can be compared on the phone.
  $('skingal').innerHTML=Object.keys(RAGS).map(id=>{const im=mkRags(id);return '<figure><img src="'+im.c.toDataURL()+'" alt=""><figcaption>'+(CLASSES[id]?CLASSES[id].name:id[0].toUpperCase()+id.slice(1).replace('knight',' Knight'))+'</figcaption></figure>'}).join('');
  // Every monster type as it draws in the game (list and status in docs/monsters.md).
  $('mobgal').innerHTML=Object.keys(TYPES).map(k=>{const im=IMG[TYPES[k].img];return '<figure><img src="'+im.c.toDataURL()+'" alt=""><figcaption>'+TYPES[k].name.replace(/^an? /,'')+'</figcaption></figure>'}).join('');
}
// DEV mount (v0.211, owner Nov 28): ride a horse on any class, anywhere (dungeons too), 1.6x speed. A button sits
// beside DEV so it's one tap, no menu. Dev only: the real mount rules (earned, auto-mount, off when hit, no dungeons) come later.
function toggleMount(){if(!dev.mount&&horse.on)horseOff('quiet');dev.mount=!dev.mount;player.sit=false;horsePuff(player.x,player.y); /* the same summon poof as a bought horse (owner, Dec 14: the DEV mount skipped it) */mountBtnSync();log('Dev: '+(dev.mount?'mounted.':'dismounted.'),'#ff8a80')}
if(dev.on){ // the Mount button beside DEV is wired in js/mount.js (your own horse once bought, else this DEV mount)
  $('devbtn').style.display='block';$('devbtn').addEventListener('click',()=>{renderDev();openModal('devUI')});$('devbox').addEventListener('toggle',e=>{const d=e.target;if(d.dataset&&d.dataset.sec)devOpen[d.dataset.sec]=d.open},true);$('devbox').addEventListener('click',e=>{const b=e.target.closest('button[data-dev]');if(b)devAct(b.dataset.dev)});}
