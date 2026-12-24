// Your character: which class you picked, bags and gear, stats, saves, settings and loadout.
'use strict';
const CLS=(function(){const c=store.get('ashfen-class','druid');return CLASSES[c]?c:'druid'})();
const C=CLASSES[CLS];
const KEY=k=>CLS==='druid'?'ashfen-'+k:'ashfen-'+k+'-'+CLS; // Druid keeps the original save names
const AB=C.abilities;
const ABI={};AB.forEach(a=>ABI[a.id]=a);
// Each spell's own cooldown shrinks as you level past the level you learned it, down to a floor.
// lvAt / cdAt take the level as an argument so the spell detail card and docs/spells.md (js/spellinfo.js) work out any
// level with the very same formulas the fight code uses (card 8e).
const lvAt=(arr,from,L)=>arr[0]+arr[1]*Math.max(0,L-from); // value that grows each level past "from"
const at=(arr,a)=>lvAt(arr,a?a.lvl:0,player.lvl); // value that grows each level
const cdAt=(a,L)=>a.cd?Math.max(a.cd[1],a.cd[0]-a.cd[2]*Math.max(0,L-a.lvl)):0;
const cdFor=a=>a.cd?cdAt(a,player.lvl)*(1-trickCd(a.id)):0;
const SLOTS=[['head','Head'],['neck','Neck'],['chest','Chest'],['legs','Legs'],['feet','Feet'],['hands','Hands'],['weapon','Weapon'],['offhand','Off-hand'],['ring','Ring']];
// Personal loot: only gear your class can use drops for you. Weapons go by weapon type (WPN_OF: a Paladin finds maces), armour by gear group.
const forMe=id=>{const it=ITEMS[id];if(it.slot==='weapon')return it.wt===WPN_OF[CLS];if(it.lean)return it.lean==='caster'?!!C.caster:!C.caster; // necklaces lean caster (INT/WIS) or melee (STR/STA)
  const c=it.cls;return !c||c===CLS||(c==='caster'&&C.caster)||!!(C.gear&&C.gear.indexOf(c)>=0)};
// Random pools leave out the items that belong to one mob (a named's ring, a rare mob's own item): those only come from that mob.
const pool=rar=>Object.keys(ITEMS).filter(id=>ITEMS[id].rar===rar&&ITEMS[id].slot&&forMe(id)&&id!=='gnawring'&&!ITEMS[id].src&&!ITEMS[id].retired&&!ITEMS[id].starter);
// No duplicates of a mob's own items (owner, Nov 27): a pink or a rare mob's own blue you already have (worn or in your bags) won't drop again.
const owned=id=>Object.keys(inv.equip).some(sl=>inv.equip[sl]===id)||inv.bags.some(b=>b&&b.id===id);
const COMMONS=pool('common'),UNCOMMONS=pool('uncommon'),RARES=pool('rare'),BOSS1=pool('named').filter(id=>id.indexOf('b1')===0),MALREC=(function(){ // Malrec's two pinks for you: your weapon type's, and one chest piece (your own group's if you have one: a Shaman gets the Censer Mantle, not the caster robe)
  const all=pool('named').filter(id=>id.indexOf('mal')===0),w=all.filter(id=>ITEMS[id].slot==='weapon'),ar=all.filter(id=>ITEMS[id].slot!=='weapon');
  const own=ar.filter(id=>ITEMS[id].cls===CLS||(C.gear&&C.gear.indexOf(ITEMS[id].cls)>=0));return w.concat((own.length?own:ar).slice(0,1))})();
const JUNK={rat:'whisker',beetle:'shell',dead:'bone',gnaw:'whisker',crat:'whisker',trat:'whisker',brat:'whisker',cskel:'bone',boss1:'bone',ironshell:'shell',palerat:'whisker',bride:'bone',wolf:'pelt',greyfang:'pelt',oldscar:'pelt',boar:'tusk',boarboss:'tusk',zealot:'cultrag',ashcaller:'cultrag',chanter:'cultrag',acolyte:'cultrag',wisp:'ember',mender:'dcultjunk',deacon:'dcultjunk',malrec:'dcultjunk',prior:'bone',bellringer:'cultrag',gwisp:'ember',summoner:'cultrag'};
const BAG_SIZE=16, STAT_KEYS=[['ac','AC'],['sta','STA'],['str','STR'],['dex','DEX'],['wis','WIS'],['int','INT']];
const inv=(function(){
  const d={bags:new Array(BAG_SIZE).fill(null),equip:{},copper:0};
  try{const v=store.get(KEY('inv'),null);
    if(v&&v.v===1){v.bags.forEach((b,i)=>{if(i<BAG_SIZE&&b&&ITEMS[b.id])d.bags[i]=b});Object.keys(v.equip||{}).forEach(k=>{if(ITEMS[v.equip[k]])d.equip[k]=v.equip[k]});d.copper=v.copper|0}}catch(e){}
  return d;
})();
// Gear wear and repairs (v0.97) are gone (owner, Nov 29): a death costs a little XP instead, held in your soul (js/combat.js).
// Save v11 cleared the old wear out of every save.
// Enchants (v0.100): inv.ench[slot] = the worn item's step (0 to 5); a bag item carries its own as b.e, so it travels with the item.
inv.ench=(function(){try{const v=store.get(KEY('inv'),null);return v&&v.ench?v.ench:{}}catch(e){return {}}})();
// Item levels (v0.214): inv.lv[slot] = the worn item's level; a bag or bank item carries its own as b.l. None = full stats.
inv.lv=(function(){try{const v=store.get(KEY('inv'),null);return v&&v.lv?v.lv:{}}catch(e){return {}}})();
// Orb dust (save v8, the Wizard's Orb): a counter like copper instead of a bag square. Old dust stacks were moved in by the upgrade.
inv.dust=(function(){try{const v=store.get(KEY('inv'),null);return v&&v.dust>0?v.dust|0:0}catch(e){return 0}})();
// The Wizard's Orb (save v8): the Town 1 wizard hands it over on your first talk, with one Enchant Orb. A carried key item, not a
// bag item. orb: you have it; gift: the free Enchant Orb reached your bags (bags full: he tries again next talk); seen: you've opened it once (it glows until then); gemTip: the gem cutter's first-enchant hint is
// done; auto: auto-disenchant level for gear as it's picked up (0 off, 1 white, 2 up to green, 3 up to blue);
// keep: item kinds you've starred, which auto-disenchant, selling and breaking down all leave alone.
const wiz=(function(){const d={orb:0,gift:0,seen:0,gemTip:0,auto:0,keep:{},ten:0};try{const v=store.get(KEY('wiz'),null);if(v){d.orb=v.orb|0;d.gift=v.gift|0;d.seen=v.seen|0;d.gemTip=v.gemTip|0;d.ten=v.ten|0;d.auto=Math.max(0,Math.min(3,v.auto|0));d.keep=v.keep||{}}}catch(e){}return d})();
const saveWiz=()=>store.set(KEY('wiz'),wiz);
// Your horse (save v13, Code M1): own = this character bought the first horse from the wizard. Its own key per character,
// 'ashfen-horse[-class]'. on (riding right now) is not saved: you start each session on foot and the horse comes when called.
const horse=(function(){const d={own:0,on:false,coat:'chestnut',saddle:'violet'};try{const v=store.get(KEY('horse'),null);if(v){d.own=v.own?1:0;if(v.coat)d.coat=v.coat;if(v.saddle)d.saddle=v.saddle}}catch(e){}return d})(); // coat, saddle: names (js/horse2.js); a save without them is the chestnut in violet
const saveHorse=()=>store.set(KEY('horse'),{own:horse.own,coat:horse.coat,saddle:horse.saddle});
// Riding: your own horse, or the DEV mount (DEV only, rides anywhere). The sim never rides.
const riding=()=>(horse.on||dev.mount)&&!(typeof simState!=='undefined'&&simState.busy&&!simState.film); // film: the showcase filmer (tools/showcase/film.py) steps the game by hand
const ilvMul=l=>{if(!l)return 1;l=Math.max(1,Math.min(ILV.cap,l));return ILV.lo+(1-ILV.lo)*(l-1)/(ILV.cap-1)};
// The bank (v0.158, Town 1): one shared vault for every character on this phone (alts can pass things along), opened at
// the banker. 24 slots for now (more bank space is the one thing the game may sell later). Saved apart from the bags.
const BANK_SIZE=24;
const bank=(function(){const d={slots:new Array(BANK_SIZE).fill(null)};try{const v=store.get('ashfen-bank',null);if(v&&v.slots)v.slots.forEach((b,i)=>{if(i<BANK_SIZE&&b&&ITEMS[b.id])d.slots[i]=b})}catch(e){}return d})();
const saveBank=()=>store.set('ashfen-bank',{v:1,slots:bank.slots});
// Waiting loot (PT3.1, owner Dec 13: a full bag destroyed a Malrec pink): loot that finds no bag square waits here and
// moves into the bags by itself as soon as a square frees up. Nothing you loot is ever lost.
inv.over=(function(){try{const v=store.get(KEY('inv'),null);return v&&Array.isArray(v.over)?v.over.filter(o=>o&&ITEMS[o.id]):[]}catch(e){return []}})();
const saveInv=()=>{if(inv.over.length&&typeof drainOver==='function')drainOver();store.set(KEY('inv'),{v:1,bags:inv.bags,equip:inv.equip,copper:inv.copper,ench:inv.ench,lv:inv.lv,dust:inv.dust,over:inv.over})};
// Starting kit (owner, Nov 29): everyone starts bare-handed, the Ranger too. Without a bow his bow skills are thrown
// versions with the same numbers (Shoot a rock, Volley a handful of rocks, Ensnaring Shot a hard throw from the knee; looks in js/anim.js);
// his first bow switches him to arrows. Rangers who already have the old Frayed Shortbow keep it. STARTER stays (empty)
// for the sim, which resets to it.
const STARTER={};
const hasBow=()=>{const w=inv.equip.weapon;return !!(w&&ITEMS[w]&&ITEMS[w].wt==='bow')};
const enchMul=e=>1+(e||0)*LOOT.enchStep;           // each step adds a small share of the item's own stats
const stat=k=>Object.keys(inv.equip).reduce((t,sl)=>t+(ITEMS[inv.equip[sl]][k]||0)*enchMul(inv.ench[sl])*ilvMul(inv.lv[sl]),0);
const r1=x=>Math.round(x*10)/10;                     // stats can be fractional with enchants: show one decimal at most
const enchName=(it,e)=>(e?'+'+e+' ':'')+it.name;
const enchCls=e=>e>=5?' ench5':e>=3?' ench3':'';     // the glow: faint at +3, strong at +5 (css)
// Loot memory (v0.97): which named you've killed at least once (first kill pays blue or better) and how many kills of each
// have gone by without its pink (bad-luck protection). Saved per character.
// got (save v7): every named or rare item that has ever landed in this character's bags, for the Journal's collection log.
const lootMem=(function(){const d={first:{},dry:{},blueAt:{},got:{}};try{const v=store.get(KEY('loot'),null);if(v){d.first=v.first||{};d.dry=v.dry||{};d.blueAt=v.blueAt||{};d.got=v.got||{}}}catch(e){}return d})();
const saveLoot=()=>store.set(KEY('loot'),lootMem);
// Your souls (save v12; owner Nov 29 late: keep every soul, dying again never replaces one): soul.list = [{z: area, x, y, xp}]
// oldest first, each holding its own XP, each taken back by touching it (rules in js/combat.js). told: the first-soul line
// ("You lost your soul...") has been shown, once per character. Its own key per character, 'ashfen-soul[-class]'.
// bornT (not saved) is when a soul rose, for its rise.
const soul=(function(){const d={list:[],told:0,fx:[]};try{const v=store.get(KEY('soul'),null);
  if(v&&Array.isArray(v.list)){d.told=v.told?1:0;d.list=v.list.filter(q=>q&&typeof q.z==='string'&&isFinite(q.x)&&isFinite(q.y)&&q.xp>0).map(q=>({z:q.z,x:+q.x,y:+q.y,xp:q.xp|0}))}}catch(e){}return d})();
const saveSoul=()=>{if(soul.list.length||soul.told)store.set(KEY('soul'),{list:soul.list.map(q=>({z:q.z,x:q.x,y:q.y,xp:q.xp})),told:soul.told});else store.del(KEY('soul'))};
// A level jump (?level=N, dev Level +/-) sets XP to 0, so souls from the old progress must go too: they hold XP sized
// for the level they fell at. Bug (owner, Dec 6): a level-8 soul (773 XP) outlived a reload with ?level=7 and paid back
// level-8 XP at level 7, where a soul holds ~485.
const soulForget=()=>{if(!soul.list.length)return;soul.list=[];saveSoul()};
const spellMult=()=>(1+stat('int')*STATS.int*(C.intX||1))*(C.spellX||1); // spellX: a class whose spells hit harder (mana pass: Druid, Wizard) // INT: spell damage and healing per point (stats pass: WIS's share moved to mana regen). intX: a class whose INT counts extra (Shaman)
const petMult=()=>1+stat('int')*STATS.pet;              // INT: +3% pet damage per point, same as spells (v0.209; was 2%)
// Pink tricks (v0.121): the trick an item does in your hands (weapons by class, named items for everyone), and the ones you're wearing.
const trickOf=id=>{const t=TRICKS[id];return t?(t[CLS]||t.all||null):null};
const myTricks=()=>{const out=[];for(const sl in inv.equip){const id=inv.equip[sl],tr=id&&trickOf(id);if(tr)out.push(Object.assign({item:ITEMS[id].name},tr))}return out};
const wornTrick=key=>myTricks().find(tr=>tr[key]); // e.g. wornTrick('wade') -> the Drowned Prior's Cowl's trick, if worn
// The trick line on an item card, in pink (for your class; blank if it does nothing in your hands).
const trickLine=it=>{const id=Object.keys(ITEMS).find(k=>ITEMS[k]===it),tr=id&&trickOf(id);return tr?'<br><span style="color:#ff9de2">'+tr.desc+'</span>':''};
const trickCd=id=>{const tr=myTricks().find(x=>x.cd&&x.on===id);return tr?tr.cd:0};
const itemStats=(it,e,l)=>STAT_KEYS.filter(s=>it[s[0]]).map(s=>(s[0]==='ac'?'AC ':s[1]+' +')+r1(it[s[0]]*enchMul(e)*ilvMul(l))).join(' · ');
const lvTag=l=>l?' · Lv '+Math.min(ILV.cap,l):''; // item level on an item card (shown capped: 15 reads as 14's stats)
// STA: +3 HP per point. WIS: +3 mana per point.
// Spirit Ward (Shaman buff): +10% max health.
// What an ability costs at level L (see MANA_GROW in classes.js): its level-1 cost, grown with the class's base mana bar.
const manaCost=(a,L)=>{if(!a.mana||!C.mana)return a.mana||0;L=L||player.lvl;const g=(C.mana[0]+C.mana[1]*L)/(C.mana[0]+C.mana[1]);
  return Math.round(a.mana*(1+MANA_GROW*(g-1)))};
const maxHP=L=>Math.round((C.hp[0]+C.hp[1]*L+stat('sta')*STATS.sta)*(player.buffs&&player.buffs.ward>0?BUFFX.wardHP:1)), maxMP=L=>C.mana?Math.round(C.mana[0]+C.mana[1]*L+stat('wis')*STATS.wisMana):0; // rounded: enchants make stats fractional
const meleeMult=()=>1+stat('str')*STATS.str; // STR: melee and bow damage and bandage healing per point
// Crit chance (stats pass): your class's base plus DEX from gear.
const critBase=()=>CRIT.cls[CLS]!=null?CRIT.cls[CLS]:CRIT.base; // with no gear
const critChance=()=>critBase()+stat('dex')*STATS.dex;
// Mana back per second in a fight (stats pass, Nov 28): 1.1 at level 1 as before, then it grows as fast as your base mana
// bar, so long high-level fights stay playable now that costs grow with level (MANA_GROW). Was 1 + level/10.
// Mana pass (owner, Dec 20: "I don't want ... you can just go forever"; his pick D): starts at 0.7 a second and grows a little
// slower than your mana bar (power 0.85), so nonstop casting lasts ~20-27 s at level 1 and about a minute from level 5 on,
// instead of forever. Was 1.1 x the bar's growth.
const MANA_REGEN={base:0.7,grow:0.85};
const fightRegen=L=>C.mana?MANA_REGEN.base*Math.pow((C.mana[0]+C.mana[1]*L)/(C.mana[0]+C.mana[1]),MANA_REGEN.grow):0;
// WIS: more mana regen in a fight.
const wisRegen=()=>1+stat('wis')*STATS.wisRegen;
const GCD=1.5, PSPEED=34;
// What the self buffs do (shared by the fight code and the spell detail card, js/spellinfo.js). bark/stance: share of a hit
// you still take; sprint: run speed x; ward: +AC and max health x;
// hide: sneak speed x.
const BUFFX={bark:0.75,stance:0.75,sprint:1.5,wardAC:8,wardHP:1.1,hide:0.7,travel:1.6,travelFight:1.35}; // travel: Song of Travel, out of / in a fight
// Rogue: Hide lets you sneak at 70% speed; Sprint is +50%.
// Chill (Wizard's Frost Bolt) only slows mobs; nothing slows you yet.
// Shaman's Spirit of the Wolf +30%; the Bard's Song of Travel +60% (they don't add up: the faster one counts).
const MOUNT_X=1.4; // riding speed (MOUNT3, owner Dec 20: 1.4x walking, was 1.6x: the first horse was too big a jump): the DEV mount and the first horse (M1). Later mounts each a little faster.
const pSpeed=()=>PSPEED*(riding()?MOUNT_X:1)*(player.mireT>0?MIRE_SLOW:1)*(player.tollT>0?player.tollX:1)*(player.buffs.hide>0?BUFFX.hide:1)*(player.buffs.sprint>0?BUFFX.sprint:1)*(songKind('speed')?(inCombat()?BUFFX.travelFight:BUFFX.travel):1+((inCombat()?BUFFX.travelFight:BUFFX.travel)-1)*teamSong('speed')); // teamSong: a Bard in your group, half as much (js/net.js) // (Spirit of the Wolf, the other speed buff here, was cut in B2, Dec 6.) Song of Travel: 1.6x out of fights, 1.35x while anything fights you (owner, v0.76: still kites, not risk-free; below about 1.33x the Bard can't get out of a boss bolt's range in time and can't solo the King at all)

/* ---------- Saved progress, settings and loadout ---------- */
// Storage itself (store.get / store.set, save version, upgrades) lives in js/save.js.
const settings=Object.assign({scheme:'grid',left:false,gridSize:'S',padSize:'M',flick:'normal',nextTgt:'pick',autoCast:true,autoRoot:true,mezPick:'target',move:'joy',showJoy:false,zoom:999,minimap:true,pins:'S',mobNames:true,fps:true,fxRows:1,pickUp:'all',autoMount:true,sound:true,allVol:70,sfxVol:70,mobVol:70,othVol:70,ambVol:80,talkVol:70,musVol:80,teamJump:true},store.get('ashfen-settings',{}));
// SNDMIX1 (Dec 20): the sliders now start on the owner's mix; everyone's volume sliders move to the new defaults once.
if(!settings.mix2){settings.mix2=true;for(const k in SOUND_MIX)settings[k]=SOUND_MIX[k].def;store.set('ashfen-settings',settings)}
// v0.28: everyone moves to the EverQuest-style grid once (owner pick); Settings can switch back.
if(!settings.grid28){settings.grid28=true;settings.scheme='grid';store.set('ashfen-settings',settings)}
// v0.29.1: Classic buttons are gone; anyone still on them moves to the grid.
if(settings.scheme!=='grid'&&settings.scheme!=='pad'){settings.scheme='grid';store.set('ashfen-settings',settings)}
// v0.35.1: movement split into three separate modes (owner). The old 'Tap + drag' mixed tap-to-walk
// with the joystick; it becomes Joystick only, so stray taps no longer walk.
if(settings.move==='drag'){settings.move='joy';store.set('ashfen-settings',settings)}
// Spell keys (PC, owner Nov 29): which keyboard key casts each of the 8 slots. code is the physical key (e.code, so
// Shift+1 is still the "1" key), shift means Shift must be held. Defaults are 1-8, so older settings need no upgrade.
const DEF_SPELLKEYS=()=>Array.from({length:8},(_,i)=>({code:'Digit'+(i+1),shift:false}));
if(!Array.isArray(settings.spellKeys)||settings.spellKeys.length!==8||settings.spellKeys.some(b=>b&&typeof b.code!=='string'))settings.spellKeys=DEF_SPELLKEYS();
// Pet keys (PC, owner Nov 29, pet bar): pets 1-5 and All. Defaults Shift+1 … Shift+5 and Shift+6 for All, so they never
// clash with the default spell keys. Same shape as spellKeys; one list of 6 (index 5 = All).
const PETKEYS_N=6,DEF_PETKEYS=()=>Array.from({length:PETKEYS_N},(_,i)=>({code:'Digit'+(i+1),shift:true}));
if(!Array.isArray(settings.petKeys)||settings.petKeys.length!==PETKEYS_N||settings.petKeys.some(b=>b&&typeof b.code!=='string'))settings.petKeys=DEF_PETKEYS();
// 8 ability slots: on the grid all 8 sit together; on the spell pad 0-5 are the pad and 6-7 the small side bar.
// A slot can be empty (null) when a class has fewer than 8 abilities. Slot 0 (main attack) is never empty.
const NSLOTS=8;
// Spells you haven't learned yet never show (owner, Nov 29): they go on the bar by themselves as you level up.
// syncBar() takes unlearned spells off the bar (the learned ones stay exactly where the player put them), then puts
// every learned spell that isn't on the bar into the next empty slot, lowest level first. Once all 8 slots are full,
// new spells wait in the spellbook (Menu → Spells). The player can't empty a slot by hand, so a spell only lands in
// an empty slot when it's new (or after a DEV level-down took a spell off). Runs on load and on every level change.
function syncBar(){
  const known=a=>a&&player.lvl>=a.lvl;
  const out=loadout.slice(0,NSLOTS).map(id=>known(ABI[id])?id:null);
  while(out.length<NSLOTS)out.push(null);
  AB.filter(known).sort((a,b)=>a.lvl-b.lvl||AB.indexOf(a)-AB.indexOf(b)).forEach(a=>{if(out.indexOf(a.id)<0){const e=out.indexOf(null);if(e>=0)out[e]=a.id}});
  if(!out[0]){const k=out.findIndex(Boolean);if(k>0){out[0]=out[k];out[k]=null}} // slot 0 (main attack, what Auto casts) is never empty
  const changed=out.some((id,i)=>id!==loadout[i])||loadout.length!==NSLOTS;
  loadout=out;if(changed)saveLoadout();
  return changed;
}
let loadout=store.get(KEY('loadout'),null);
// New characters start with just their main attack; syncBar() then fills slots 2, 3, 4... in the order spells are learned, so
// the bar never has a gap (EL1, owner Dec 14: one class started on buttons 1 and 3).
if(!Array.isArray(loadout)||!ABI[loadout[0]])loadout=[C.loadout[0]];
// Developer tools: open the game once with ?dev in the address to turn them on (?dev=0 turns them off).
const dev={on:(function(){const m=/[?&]dev(=(\d))?/.exec(location.search);if(m)store.set('ashfen-dev',m[2]!=='0');return !!store.get('ashfen-dev',false)})(),god:false,skin:false,old:false,mount:false}; // mount: DEV horse (v0.211), not saved // skin / old: DEV previews of the default skin and the pre-rags sprites (not saved)
const kills=store.get('ashfen-kills',{});
const saveSettings=()=>store.set('ashfen-settings',settings), saveLoadout=()=>store.set(KEY('loadout'),loadout);

const player={buffs:{},bval:{},songs:[],songNext:0,cds:{},x:3.5*T,y:15*T+8,tx:null,ty:null,dir:1,lvl:1,xp:0,hp:52,mp:50,sit:false,cast:null,gcd:0,bark:0,target:null,dead:0,walk:0};
const PROGKEY=CLS==='druid'?'ashfen-druid':'ashfen-prog-'+CLS;
const prog=store.get(PROGKEY,null);if(prog&&prog.v===2&&prog.lvl){player.lvl=Math.min(TEST_MAX,prog.lvl|0);player.xp=prog.xp|0;}
// Test shortcut: open the game with ?level=7 in the address to jump to that level (1-15; XP still stops at the cap). Prototype only.
(function(){const m=/[?&]level=(\d+)/.exec(location.search);if(m){player.lvl=Math.max(1,Math.min(TEST_MAX,+m[1]));player.xp=0;store.set(PROGKEY,{v:2,lvl:player.lvl,xp:0});soulForget();}})();
player.hp=maxHP(player.lvl);player.mp=maxMP(player.lvl);
const save=()=>store.set(PROGKEY,{v:2,lvl:player.lvl,xp:player.xp});
syncBar(); // now that the level is known

/* ---------- Skill tree forks (v0.38) ---------- */
// Your pick for each fork level ({10:'a'}), saved per character. Picking happens on the Skills tab: free when the fork
// is new, and swapping later only works by a campfire (owner, Nov 19; until Town 1 exists).
const MYFORKS=FORKS[CLS]||[];
const BASE_AB={};AB.forEach(a=>BASE_AB[a.id]=Object.assign({},a)); // each ability as it is before any fork
let forkPick=store.get(KEY('forks'),{});
const saveForks=()=>store.set(KEY('forks'),forkPick);
// Puts every ability back to its base numbers, then lays the picked side of each fork you've reached on top.
// Changes the ability objects in place, so ABI, AB and the loadout keep pointing at them.
function applyForks(){
  AB.forEach(a=>{const base=BASE_AB[a.id];Object.keys(a).forEach(k=>delete a[k]);Object.assign(a,base)}); // read the id before clearing
  MYFORKS.forEach(f=>{if(player.lvl<f.lvl)return;const o=f.opts.find(o=>o.id===forkPick[f.lvl]);if(o){Object.assign(ABI[f.ab],o.set);ABI[f.ab].fork=o.name}});
}
// The first fork you've reached but not picked yet (shown as "pick your new toy").
const forkDue=()=>MYFORKS.find(f=>player.lvl>=f.lvl&&!forkPick[f.lvl])||null;
applyForks();
