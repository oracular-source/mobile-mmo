// DATA ONLY. Classes and their abilities. Tune class numbers here.
'use strict';
/* ---------- Game data (tune numbers here) ---------- */
// Mana that matters at every level (owner, Nov 28): each ability's "mana" is its level-1 cost. Costs grow with your level
// at MANA_GROW times the pace your mana bar grows (0 = flat like before, 1 = a spell takes the same share of the bar at
// every level). Owner picked half: mana matters up high, but never feels as tight as level 1. Gear's WIS isn't counted
// in the growth, so INT/WIS gear makes the bar roomier.
const MANA_GROW=0.5;
// Mana by role (owner, Dec 6, card B2): seconds of nonstop casting of the main spell until empty, standing in a fight, no
// gear: nukers (Wizard Frost Bolt, Magician Elemental Lash) ~45 s, controllers/healers ~60 s (Druid Thornlash, Enchanter
// Mind Lash, Cleric Minor Heal + Renew, Shaman Minor Healing + Sicken: their spells all have cooldowns, so the pair they
// use most), Necromancer Lifetap ~75 s, at levels 5, 10 and 15. Set mostly by the main spell's cost (fractional costs are
// fine: the bar shows them rounded). Pure casters share one bar ([48,12]); the Necro's is flatter ([59,10]). Flattening
// the others was tried and dropped: in-fight regen grows with the bar's growth, so a flatter bar lost the Druid and Wizard
// their Malrec fights. Time still creeps up a little with level (costs grow at half the bar's pace). Hybrids untouched.
const STATS={str:0.02,int:0.03,pet:0.03,wisMana:5,wisRegen:0.03,dex:0.005,sta:3};
const CRIT={x:1.5,base:0.05,cls:{rogue:0.07,wizard:0.07,warrior:0.04,paladin:0.04,shadowknight:0.04}};
// Classes. Every ability has a "kind" that says what it does; numbers are [base, per level].
// cast: seconds standing still (0 = instant, usable while moving). cd: [start, floor, seconds shaved per level].
// dur: [seconds, extra seconds per level after learning it]. Spells grow a little stronger every level.
// feign + shroud:N (Necro's Grave Shroud, Dec 11): lie down N seconds while mobs on you turn to your pet; they keep your hate.
const CLASSES={
  druid:{spellX:1.12,name:'Druid',role:'Caster',solo:'Steady',blurb:'Nature caster. Kites with snares, roots and rot.',sprite:'druid',hp:[40,12],mana:[48,12],ac:0,regen:1,desc:'Nature caster. Kites with snares, roots and rot.',
    loadout:['thorn','mend','snare','rot','thornskin','root','starfire','bark'],abilities:[
    {id:'thorn',icon:'thorn',name:'Thornlash',short:'Thorn',lvl:1,mana:4.5,cast:0,cd:null,range:80,col:'#7dbb4a',tgt:1,tag:'Nuke',kind:'nuke',dmg:[8,3],beam:'#9be37a',vsSnare:1.2,vsRoot:1.5},
    {id:'mend',icon:'heal',name:'Mending Touch',short:'Mend',lvl:3,mana:9,cd:[8,4,0.5],cast:1.2,col:'#7dffa6',tgt:0,tag:'Heal',kind:'heal',heal:[15,6]},
    {id:'snare',icon:'boot',name:'Tanglefoot',short:'Tangle',lvl:1,mana:6,cd:[18,10,1],cast:0,range:80,col:'#5f9ea0',tgt:1,tag:'Snare',kind:'snare',dur:[24,1]},
    {id:'rot',icon:'drip',name:'Creeping Rot',short:'Rot',lvl:5,mana:8,cd:[12,6,0.75],cast:0,range:80,col:'#6aa84f',tgt:1,tag:'DoT',kind:'dot',dmg:[3,1.6],dur:[18,0.5]},
    {id:'root',brk:0.1,icon:'roots',name:'Rootgrip',short:'Root',lvl:7,mana:7,cd:[24,12,1.5],cast:0.6,range:80,col:'#9b7b3a',tgt:1,tag:'Root',kind:'root',dur:[12,0.5]},
    {id:'bark',icon:'shield',name:'Barkskin',short:'Bark',lvl:9,mana:10,cd:[30,15,1.5],cast:0,col:'#a07850',tgt:0,tag:'Armor',kind:'buff',buff:'bark',dur:[120,0]},
    // B2 kit (owner, Dec 6). Thornskin: a damage shield like Flame Shield, but ally:1 puts it on the player you picked in a
    // group (like a heal). Starfire: the root-then-land-it nuke: ~2.2x a Thornlash for 2x the mana, ~1.3x its damage per
    // second of casting, but 2.5 s standing still (a hit can push the cast off), so you root the mob first.
    // BAL2 (owner, Dec 19 22:29, option 1): Starfire gets Thornlash's +50% on a rooted mob. Before, a rooted Thornlash (38/s at
    // level 10) beat Starfire (34/s); now Starfire on a rooted mob is ~50/s, a third more, so the root-then-stand payoff is real.
    {id:'thornskin',icon:'thornwrap',name:'Thornskin',short:'Thrnskn',lvl:11,mana:10,cast:0,cd:[6,6,0],col:'#8fbf5a',tgt:0,tag:'Damage shield (you or an ally)',kind:'buff',buff:'thornskin',dur:[120,0],val:[1.6,0.65],ally:1},
    {id:'starfire',icon:'starfire',name:'Starfire',short:'Starfr',lvl:8,mana:10,cast:2.5,cd:[8,5,0.25],range:80,col:'#bfd8ff',tgt:1,tag:'Slow big nuke',kind:'nuke',dmg:[18,6.6],beam:'#dfe8ff',vsRoot:1.5}]},
  warrior:{tierX:0.88,pass:{main:'strike',kind:'open',x:1.15,text:'In Battle Stance, Strike hits 15% harder.'},defThreat:2,name:'Warrior',role:'Tank',solo:'Hard',blurb:'Hardest class to kill. No mana, skills on cooldowns; best with a group.',sprite:'warrior',hp:[60,16],mana:null,ac:12,regen:1.5,holdLine:0.2,holdMax:3,lastStand:{dr:0.75,dur:5},desc:'Armored tank. No mana; skills on cooldowns. Hold the Line: takes 20% less damage for each mob on you (up to 3). Last Stand: once a fight, a killing blow leaves you at 1 HP and you can\'t die for 5s (damage cut by 75%). Hardest class to kill.',
    loadout:['strike','bandage','bash','ham','wtaunt','stance','cleave','throw'],abilities:[
    {id:'strike',icon:'sword',name:'Strike',short:'Strike',lvl:1,mana:0,cast:0,cd:null,range:18,col:'#cfd6e0',tgt:1,tag:'Melee',kind:'nuke',dmg:[7,3],melee:1},
    {id:'bandage',icon:'heal',name:'Bandage',short:'Bandage',lvl:5,mana:0,cast:2,cd:[20,12,1],col:'#e8e2cf',tgt:0,tag:'Heal',kind:'heal',heal:[12,5],melee:1},
    {id:'throw',icon:'rock',name:'Throw Stone',short:'Throw',lvl:9,mana:0,cast:0,cd:[6,4,0.25],range:80,col:'#8d8692',tgt:1,tag:'Pull',kind:'nuke',dmg:[3,1],melee:1,beam:'#cfc8b2'},
    {id:'bash',icon:'star',name:'Shield Bash',short:'Bash',lvl:1,mana:0,cast:0,cd:[12,8,0.5],range:18,col:'#6a82b0',tgt:1,tag:'Stun',kind:'stun',dmg:[4,1],dur:[2,0.1],melee:1,offGcd:1,battleX:1.15,defStun:1.3}, // WAR2 (owner, Dec 20): fires the moment you tap it, even mid-swing; Battle hits 15% harder, Defensive stuns 30% longer
    {id:'ham',icon:'boot',name:'Hamstring',short:'Hamstr',lvl:7,mana:0,cast:0,cd:[18,10,1],range:18,col:'#a3252f',tgt:1,tag:'Snare',kind:'snare',dur:[16,1],melee:1,aslow:1,swingOnly:1,slowX:1.25,defSlowX:1.4,dot:[0.9,0.35],defDot:0.5}, // WAR2: also slows their swings (20%, 29% in Defensive) and bleeds them (half the bleed in Defensive)
    {id:'stance',icon:'shield',name:'Defensive Stance',short:'Stance',lvl:8,mana:0,cast:0,cd:[3,3,0],col:'#c9a227',tgt:0,tag:'Stance',kind:'buff',buff:'stance',dur:[99999,0],toggle:1,offGcd:1}, // WAR2 (owner, Dec 20): a toggle, Battle (off) vs Defensive (on), like the Bard's songs; 3s between swaps
    {id:'cleave',icon:'arc',name:'Cleave',short:'Cleave',lvl:3,mana:0,cast:0,cd:[10,6,0.5],col:'#ffb37a',tgt:0,tag:'Area',kind:'cleave',dmg:[6,2.5],radius:24,melee:1,vsStun:1.3}, // WAR2: the Bash -> Cleave combo: stunned mobs take 30% more in Battle Stance (BAL3 step 2: was 20%, the pair paid +14%, his rule is 15-25%)
    // B2 kit (owner, Dec 6): pull a mob off an ally. The Paladin's taunt kind (threat set above everyone else's, plus 40).
    {id:'wtaunt',icon:'shout',name:'Taunt',short:'Taunt',lvl:11,mana:0,cast:0,cd:[8,6,0.2],range:40,col:'#ffb37a',tgt:1,tag:'Taunt',kind:'taunt',melee:1}]},
  rogue:{tierX:1.06,name:'Rogue',role:'Melee',solo:'Hard',blurb:'Huge Backstab from Hide, Evade to drop aggro. No heal: best with a tank.',sprite:'rogue',hp:[50,15],mana:null,ac:8,regen:1.2,dodge:0.25,desc:'Sneaky melee damage. Open from Hide with a huge Backstab, hit hard from behind, Evade to drop aggro. Dodges a quarter of melee hits, but has no heal: best with a tank.',
    loadout:['stab','backstab','hide','gouge','evade','rend','knife','sprint'],abilities:[
    {id:'stab',icon:'dagger',name:'Stab',short:'Stab',lvl:1,mana:0,cast:0,cd:null,range:18,col:'#d8dde6',tgt:1,tag:'Melee',kind:'nuke',dmg:[3.5,1.4],hits:2,beat:[0.06,0.48],melee:1,swap2:1}, // two real hits at half damage each, same total (owner OK'd the v0.237 double stab, Nov 29); each rolls its own damage and crit; beat = seconds from the press to each dagger's landing, the jab and down-stab frames of poseHits('rogue','dbl') (owner, v0.241: numbers land exactly on the frames)
    {id:'backstab',icon:'backstab',name:'Backstab',short:'Backst',lvl:2,mana:0,cast:0,cd:[10,6,0.4],range:18,col:'#e05a5a',tgt:1,tag:'Backstab',kind:'backstab',dmg:[10,6],melee:1}, // only from behind, from Hide, or on a stunned or Evaded target (owner, Dec 17; PN1's half hit from the front is gone)
    {id:'hide',icon:'hood',name:'Hide',short:'Hide',lvl:1,mana:0,cast:0,cd:[6,3,0.3],col:'#6b6f80',tgt:0,tag:'Stealth',kind:'stealth',melee:1},
    {id:'knife',icon:'knife',name:'Throwing Knife',short:'Knife',lvl:5,mana:0,cast:0,cd:[6,4,0.25],range:80,col:'#9aa3b0',tgt:1,tag:'Pull',kind:'nuke',dmg:[3,1.2],melee:1,beam:'#d8dde6',bounce:{n:2,r:48,x:0.6}},
    {id:'gouge',icon:'star',name:'Gouge',short:'Gouge',lvl:8,mana:0,cast:0,cd:[10,6,0.5],range:18,col:'#c9a227',tgt:1,tag:'Stun',kind:'stun',dmg:[3,1],dur:[3.5,0.1],melee:1},
    {id:'rend',icon:'drip',name:'Rend',short:'Rend',lvl:9,mana:0,cast:0,cd:[12,6,0.6],range:18,col:'#a3252f',tgt:1,tag:'Bleed',kind:'dot',dmg:[4,2],dur:[15,0.5],melee:1},
    {id:'evade',icon:'blur',name:'Evade',short:'Evade',lvl:7,mana:0,cast:0,cd:[30,18,1.2],col:'#8d8692',tgt:0,tag:'Drop aggro',kind:'evade',dur:[3,0.15],melee:1,brawl:1},
    {id:'sprint',icon:'speed',name:'Sprint',short:'Sprint',lvl:11,mana:0,cast:0,cd:[40,25,1.5],col:'#7dbbd0',tgt:0,tag:'Speed',kind:'buff',buff:'sprint',dur:[8,0.3],melee:1}]},
  necro:{name:'Necromancer',role:'Pet',solo:'Easy',blurb:'Undead pet tanks while you lifetap, plague and fear.',sprite:'necro',hp:[36,11],mana:[59,10],ac:0,regen:1,caster:1,desc:'Dark caster with an undead pet that tanks for you. Lifetaps, plague, fear, and a shroud that hands your foes to the pet.',
    loadout:['tap','plague','dread','raise','cdark','shroud','bones','mendb'],abilities:[
    {id:'tap',icon:'tap',name:'Lifetap',short:'Tap',lvl:1,mana:4.25,cast:0,cd:null,range:60,col:'#b48cff',tgt:1,tag:'Lifetap',kind:'lifetap',dmg:[6,2.4],beam:'#b48cff',tapHeal:0.6}, // tapHeal (PT3.4, owner Dec 13): the Necro heals less per tap, so big over-level pulls stop being free
    {id:'raise',icon:'skull',name:'Raise Bones',short:'Raise',lvl:3,mana:15,cast:3,cd:[30,15,1.5],col:'#cfc8b2',tgt:0,tag:'Pet',kind:'pet'},
    {id:'plague',icon:'drip',name:'Siphon Plague',short:'Plague',lvl:1,mana:9,cast:0,cd:[10,5,0.5],range:80,col:'#7a9a3a',tgt:1,tag:'DoT',kind:'dot',dmg:[4,2],dur:[18,0.5]},
    {id:'dread',icon:'ghost',name:'Dread',short:'Dread',lvl:8,mana:8,cast:0,cd:[20,12,0.8],range:80,col:'#6a4fa3',tgt:1,tag:'Fear',kind:'fear',dur:[6,0.3]},
    // Grave Shroud (owner, Dec 11): the Necro's weaker, pet-flavoured Feign Death. shroud: seconds he lies there while every
    // mob on him turns to his pet; they don't forget him and come back with their old hate when it ends (js/combat.js shroudStart).
    {id:'shroud',icon:'shroud',name:'Grave Shroud',short:'Shroud',lvl:9,mana:5,cast:0,cd:[60,35,2.5],col:'#8fa384',tgt:0,tag:'Pet tank',kind:'feign',shroud:8},
    {id:'mendb',icon:'bonemend',name:'Mend Bones',short:'MendB',lvl:7,mana:10,cast:1,cd:[10,6,0.4],col:'#e8e2cf',tgt:0,tag:'Pet heal',kind:'petheal',heal:[20,8]},
    // B2 kit (owner, Dec 6). Clinging Darkness: a snare that also ticks (dot: damage per tick, grows from level 0 like
    // Plague's; lasts as long as the snare). Weaker than Plague as a DoT, but it keeps a loose mob off you.
    // Bone Shield: soakHits hits each have up to soakEach taken off before they reach you (then the bones are gone).
    {id:'cdark',icon:'cling',name:'Clinging Darkness',short:'Cling',lvl:5,mana:9,cast:0,cd:[12,8,0.4],range:80,col:'#6a5aa8',tgt:1,tag:'Snare + DoT',kind:'snare',dur:[18,0.5],dot:[2.5,1.2]},
    {id:'bones',icon:'ribcage',name:'Bone Shield',short:'BoneSh',lvl:11,mana:10,cast:0,cd:[20,12,0.6],col:'#e8e2cf',tgt:0,tag:'Soaks the next 3 hits',kind:'buff',buff:'bones',dur:[30,0],soakHits:3,soakEach:[10,3]}]},
  // ---- Batch 1 (v0.17). New ability fields: undead (x damage vs undead), undeadOnly, holy (share of a heal that burns
  // nearby undead), hpCost (share of your max health), chill, shatter, aslow (slows attacks too), full (full heal),
  // pet:{...} (which pet a summon makes), and area kinds that can stun, root or heal per mob hit.
  // drain:[first,extra,cap] on cleave (Shadow Knight's Blood Draw, Dec 11): heals that share of your max health for one mob
  // in the circle, plus `extra` per further mob, never more than `cap`.
  cleric:{pass:{main:'smite',kind:'grace',max:3,spd:0.2,mana:0.05,col:'#ffe9a8',text:'Each Smite that lands builds Grace (up to 3). Your next direct heal spends it: 20% quicker and 5% cheaper per Grace. Heals over time don\'t spend it.'},name:'Cleric',role:'Healer',solo:'Steady',blurb:'Healer with a hammer. Slow kills, almost never dies; heals burn undead.',hp:[44,13],mana:[44,11],ac:6,regen:1,gear:['cleric'],desc:'Healer with a hammer. Slow kills, almost never dies. Every heal also burns nearby undead. Solo: slow but safe.',
    loadout:['smite','mheal','renew','hlight','daze','turn','gheal','aura'],abilities:[
    {id:'smite',icon:'hammer',name:'Smite',short:'Smite',lvl:1,mana:0,cast:0,cd:null,range:18,col:'#e8e2cf',tgt:1,tag:'Melee',kind:'nuke',dmg:[6.5,3],melee:1},
    {id:'mheal',icon:'heal',name:'Minor Heal',short:'Heal',lvl:1,mana:7.5,cast:1.5,cd:[5,2,0.4],col:'#ffe9a8',tgt:0,tag:'Heal',kind:'heal',heal:[16,7],holy:0.6},
    {id:'renew',icon:'renew',name:'Renew',short:'Renew',lvl:5,mana:9,cast:0,cd:[14,8,0.5],col:'#fff3c4',tgt:0,tag:'Heal over time',kind:'hot',heal:[4,1.8],dur:[12,0],holy:0.6},
    {id:'hlight',icon:'holy',name:'Holy Light',short:'Light',lvl:3,mana:6,cast:0,cd:[6,4,0.25],range:80,col:'#ffe9a8',tgt:1,tag:'Nuke',kind:'nuke',dmg:[6,2.4],undead:2,beam:'#ffe9a8'},
    {id:'daze',icon:'star',name:'Daze',short:'Daze',lvl:7,mana:0,cast:0,cd:[14,9,0.5],range:18,col:'#c9a227',tgt:1,tag:'Stun',kind:'stun',dmg:[3,1],dur:[1.8,0.1],melee:1},
    {id:'turn',icon:'ghost',name:'Turn Undead',short:'Turn',lvl:9,mana:8,cast:0,cd:[20,12,0.8],range:80,col:'#fff3c4',tgt:1,tag:'Fear',kind:'fear',dur:[6,0.3]} /* works on any mob since v0.239 (owner, Nov 29; was undead only) */,
    {id:'gheal',icon:'bigheal',name:'Greater Heal',short:'GHeal',lvl:8,mana:22,cast:2.5,cd:[12,8,0.5],col:'#fff3c4',tgt:0,tag:'Big heal',kind:'heal',heal:[40,12],holy:0.6},
    {id:'aura',icon:'aura',name:'Divine Aura',short:'Aura',lvl:11,mana:10,cast:0,cd:[120,90,3],col:'#ffd27a',tgt:0,tag:'Immune',kind:'buff',buff:'aura',dur:[4,0]}]},
  enchanter:{tierX:0.94,pass:{main:'mlash',kind:'steal',max:0.7,k:1.2,t:4,text:'Your summon steals speed from what you slow: it attacks up to 70% faster against a slowed enemy, and keeps it for 4s after.'},name:'Enchanter',role:'CC',solo:'Steady',blurb:'Puts extra mobs to sleep and slows the one you fight. Keep control.',hp:[34,9],mana:[48,12],ac:0,regen:1,caster:1,desc:'Crowd control. Puts extra mobs to sleep, slows the one you fight, and lets a floating sword or a charmed mob do the hitting. Solo: fine if you keep control.',
    loadout:['mlash','mrot','mez','blade','slow','charm','flash','phantasm'],abilities:[
    {id:'mlash',icon:'mind',name:'Mind Lash',short:'Lash',lvl:1,mana:4.5,cast:0,cd:null,range:80,col:'#e0c3ff',tgt:1,tag:'Nuke',kind:'nuke',dmg:[5.5,2.3],beam:'#e0c3ff',hitSlow:{x:1.1,dur:6}} /* BAL2 (owner, Dec 20: "Mind Lash should slow"): a light attack slow (swings ~10% slower), so the summon has speed to steal from level 1; never weakens a stronger slow */,
    {id:'mrot',icon:'drip',name:'Mind Rot',short:'Rot',lvl:7,mana:6,cast:0,cd:[8,5,0.4],range:80,col:'#c8a0ff',tgt:1,tag:'DoT',kind:'dot',dmg:[4.5,2.1],dur:[12,0.5]/* was [5,2.5]; with the sword [3.5,1.75]->[3,1.5]: after the B2 pull fix the Zone 1 climb ran 3.2 h, fastest of all (median ~4.2) */},
    {id:'mez',icon:'mez',name:'Mesmerize',short:'Mez',lvl:1,mana:8,cast:0,cd:[6,4,0.2],range:80,col:'#e0c3ff',tgt:1,tag:'Sleep',kind:'mez',dur:[18,0.3]},
    {id:'blade',icon:'sword',name:'Animate Blade',short:'Blade',lvl:2,mana:14,cast:2,cd:[20,10,1],col:'#cfd6e0',tgt:0,tag:'Pet',kind:'pet',pet:{name:'floating sword',img:'blade',hp:[16,6],dmg:[3,1.5],ac:2,life:120,atk:1.5}},
    {id:'slow',icon:'boot',name:'Slow Mind',short:'Slow',lvl:5,mana:7,cast:0,cd:[14,8,0.5],range:80,col:'#9fb8e0',tgt:1,tag:'Slow',kind:'snare',dur:[20,1],aslow:1},
    {id:'charm',icon:'heart',name:'Charm',short:'Charm',lvl:8,mana:15,cast:1,cd:[40,25,1.5],range:60,col:'#ff9de2',tgt:1,tag:'Charm',kind:'charm',dur:[24,1.5]},
    {id:'flash',icon:'flash',name:'Color Flash',short:'Flash',lvl:9,mana:12,cast:0,cd:[30,20,1],col:'#ffffff',tgt:0,tag:'Area stun',kind:'cleave',radius:30,stun:[3,0.1]},
    {id:'phantasm',icon:'mask',name:'Phantasm',short:'Phantm',lvl:11,mana:12,cast:0,cd:[45,30,1.5],col:'#c8a0ff',tgt:0,tag:'Decoy',kind:'decoy',dur:[5,0.2]}]},
  paladin:{pass:{main:'pstrike',kind:'guard',max:2,x:0.7,col:'#f2e6b0',text:'Two Strikes that land ready a guard: the next hit you take is 30% weaker.'},name:'Paladin',role:'Tank',solo:'Steady',blurb:'Holy tank. Heals, stuns and holy ground. Strong in the crypt.',hp:[54,15],mana:[24,6],ac:10,regen:1.3,gear:['warrior','knight'],desc:'Holy tank. Heals, stuns, and lays holy ground that heals you and burns the undead. Very strong in the crypt. Solo: steady.',
    loadout:['pstrike','pmend','hbash','loh','smiteu','taunt','consec','dstrike'],abilities:[
    {id:'pstrike',icon:'sword',name:'Strike',short:'Strike',lvl:1,mana:0,cast:0,cd:null,range:18,col:'#cfd6e0',tgt:1,tag:'Melee',kind:'nuke',dmg:[7.5,3.1],melee:1},
    {id:'loh',icon:'hand',name:'Lay on Hands',short:'LoH',lvl:5,mana:0,cast:0,cd:[180,120,4],col:'#ffd27a',tgt:0,tag:'Full heal',kind:'heal',heal:[0,0],full:1},
    {id:'hbash',icon:'shield',name:'Holy Bash',short:'Bash',lvl:3,mana:0,cast:0,cd:[12,8,0.5],range:18,col:'#6a82b0',tgt:1,tag:'Stun',kind:'stun',dmg:[4,1],dur:[2,0.1],melee:1},
    {id:'pmend',icon:'heal',name:'Mend',short:'Mend',lvl:1,mana:8,cast:2,cd:[7,4,0.4],col:'#ffe9a8',tgt:0,tag:'Heal',kind:'heal',heal:[14,6]},
    {id:'smiteu',icon:'holy',name:'Smite Undead',short:'SmiteU',lvl:8,mana:10,cast:0,cd:[12,8,0.5],range:80,col:'#ffe9a8',tgt:1,tag:'Holy nuke',kind:'nuke',dmg:[8,3],undead:2,/* any mob since v0.239 (owner, Nov 29): half on the living, the same as before on undead */beam:'#ffe9a8'},
    {id:'taunt',icon:'taunt',name:'Taunt',short:'Taunt',lvl:11,mana:0,cast:0,cd:[8,6,0.2],range:40,col:'#ffb37a',tgt:1,tag:'Taunt',kind:'taunt'},
    {id:'consec',icon:'consec',name:'Consecrate',short:'Consec',lvl:7,mana:14,cast:0,cd:[30,20,1],col:'#ffd27a',tgt:0,tag:'Holy ground',kind:'ground',radius:26,dur:[15,0],heal:[3,1.2],dmg:[3,1.2],team:0.5},
    {id:'dstrike',icon:'nova',name:'Divine Strike',short:'Divine',lvl:9,mana:6,cast:0,cd:[10,6,0.5],col:'#ffe9a8',tgt:0,tag:'Area',kind:'cleave',dmg:[7,2.8],undead:1.6,radius:24,melee:1}]},
  shadowknight:{tierX:1.32,pass:{main:'sstrike',kind:'siphon',max:3,x:1.5,col:'#c0303c',text:'Three Strikes that land ready your blood: the next Siphon heals 50% more.'},name:'Shadow Knight',role:'Tank',solo:'Steady',blurb:'Dark tank. Lifetaps, a small skeleton, fear. Likes two mobs at once.',hp:[52,14],mana:[26,7],ac:10,regen:1.2,gear:['warrior','knight'],desc:'Dark tank. Lifetaps, a small skeleton, fear, a Blood Draw that heals more the more mobs are on him, and a Harm Touch paid for in blood. Likes two mobs at once: Dark Cleave heals per mob. Solo: good.',
    loadout:['sstrike','siphon','disease','terror','minion','dcleave','bdraw','harm'],abilities:[
    {id:'sstrike',icon:'sword',name:'Strike',short:'Strike',lvl:1,mana:0,cast:0,cd:null,range:18,col:'#a3252f',tgt:1,tag:'Melee',kind:'nuke',dmg:[7,2.8],melee:1},
    {id:'siphon',icon:'tap',name:'Siphon',short:'Siphon',lvl:1,mana:6,cast:0,cd:[6,4,0.25],range:60,col:'#b48cff',tgt:1,tag:'Lifetap',kind:'lifetap',dmg:[5,2],beam:'#a3252f'},
    {id:'disease',icon:'cloud',name:'Disease Cloud',short:'Cloud',lvl:3,mana:6,cast:0,cd:[10,6,0.4],range:80,col:'#7a9a3a',tgt:1,tag:'DoT',kind:'dot',dmg:[3,1.4],dur:[18,0.5]},
    {id:'terror',icon:'ghost',name:'Terror',short:'Terror',lvl:7,mana:7,cast:0,cd:[20,12,0.8],range:80,col:'#6a4fa3',tgt:1,tag:'Fear',kind:'fear',dur:[4,0.2]},
    {id:'minion',icon:'skull',name:'Raise Minion',short:'Minion',lvl:5,mana:14,cast:3,cd:[30,15,1.5],col:'#cfc8b2',tgt:0,tag:'Pet',kind:'pet',pet:{name:'minion',img:'minion',hp:[18,8],dmg:[2,1],ac:3}},
    {id:'dcleave',icon:'swing',name:'Dark Cleave',short:'DCleave',lvl:8,mana:6,cast:0,cd:[10,6,0.5],col:'#a3252f',tgt:0,tag:'Area lifetap',kind:'cleave',dmg:[6,2.4],tapPer:[4,1.5],radius:24,melee:1},
    // Blood Draw (owner, Dec 11; replaces Feign Death): his "oh no" button. An area drain: hurts every mob around him and heals
    // him a share of his max health, more with more mobs (drain:[first mob, each extra mob, cap], here 30% / +15% / 60% at 3+).
    // 22 mana is ~46% of his bar at level 9 (~42% at 15) and a 90s cooldown, so it's one save per hard pull, not a sustain tool.
    {id:'bdraw',icon:'blooddraw',name:'Blood Draw',short:'BDraw',lvl:9,mana:22,cast:0,cd:[90,60,2],col:'#7a0f1c',tgt:0,tag:'Area drain heal',kind:'cleave',dmg:[5,2],drain:[0.3,0.15,0.6],radius:28},
    {id:'harm',icon:'hand',name:'Harm Touch',short:'Harm',lvl:11,mana:0,cast:0,cd:[90,60,2],range:30,col:'#a3252f',tgt:1,tag:'Big hit',kind:'nuke',dmg:[40,14],hpCost:0.2,beam:'#a3252f'}]},
  // Wizard (v0.225, balance): Frost Bolt 6 -> 5 mana and Mana Shield soaks 2 damage per mana point (soak:2; was 1). Why: a
  // naked level-15 Wizard never beat Malrec. Its long boss fights run on in-fight regen (~4 mana/s), and Frost Bolt at 15 mana
  // gave ~16 damage/s against ~3,800 health to chew through (Malrec, deacons, Rite heals, candle wisps, the finale); the shield
  // traded mana for health one for one, so a 182-health Wizard couldn't outlast his Ash Bolts. Now a Frost Bolt is 12 mana at
  // 15 (~20% more damage per bar) and the shield is a real answer to bolts. Geared climb 3.7 h (was 7.7 h, stuck on Malrec).
  // Wizard even-out (final balance pass, Nov 29): fastest class to Malrec (3.8 h vs ~4.6 h median) because it killed fastest
  // (fight time 1.8 h vs ~2.6 h), not because it rested less. Boss fights are mana-bound, trash is press-bound, so: Frost Bolt
  // hits ~15% softer but costs 4 (same damage per mana, so long boss fights keep their sustain; quick pulls die slower);
  // Fireball, mostly the opener on a pull, about half (Pyroblast to match). Its deaths to Malrec are his bolts (the Wizard
  // has no interrupt), so Mana Shield lasts longer, comes back sooner and soaks 2.5 a mana point: safer vs bosses, not faster.
  wizard:{tierX:1.09,spellX:1.12,name:'Wizard',role:'Caster',solo:'Steady',blurb:'Glass cannon. Freeze and Shatter, Blink away. Strong on one mob, weak on two.',hp:[32,10],mana:[60,15],ac:0,regen:1,caster:1,desc:'Glass cannon. Frost Bolt chills, Freeze holds, Shatter hits huge. Blink to get around, Flame Wall to burn what chases you. Solo: strong on one mob, weak on two.',
    loadout:['frost','freeze','blink','shatter','nova','fireball','mshield','fwall'],abilities:[
    {id:'frost',icon:'frost',name:'Frost Bolt',short:'Frost',lvl:1,mana:5.25,cast:0,cd:null,range:80,col:'#9fd8ff',tgt:1,tag:'Nuke + chill',kind:'nuke',dmg:[6.8,2.7],chill:1,beam:'#9fd8ff'},
    {id:'blink',icon:'blink',name:'Blink',short:'Blink',lvl:5,mana:5,cast:0,cd:[12,6,0.6],col:'#c8e8ff',tgt:0,tag:'Teleport',kind:'blink',range:50},
    {id:'freeze',icon:'ice',name:'Freeze',short:'Freeze',lvl:1,mana:7,cast:0,cd:[14,8,0.6],range:80,col:'#bfe6ff',tgt:1,tag:'Root',kind:'root',dur:[8,0.4],interrupt:1},
    // Shatter 10 -> 7 mana (B2 Dungeon pass, Dec 7): Frost Bolt went 4 -> 5.25 (45 s bar, owner's target) and Shatter now unlocks
    // at 5 (2 levels less growth), so a naked level-15 Wizard ran dry and lost Malrec 3/3 and the Bellringer 2/3; cheaper Shatter
    // (cooldown-bound, so it can't be spammed) brings back his boss fights without touching Frost Bolt.
    {id:'shatter',icon:'shatter',name:'Shatter',short:'Shattr',lvl:3,mana:7,cast:0,cd:[10,6,0.4],range:80,col:'#e6f6ff',tgt:1,tag:'Combo nuke',kind:'nuke',dmg:[26,9],shatter:1,beam:'#e6f6ff'},
    {id:'fireball',icon:'flame',name:'Fireball',short:'Fire',lvl:8,mana:16,cast:2,cd:[8,5,0.3],range:80,col:'#ff9a4a',tgt:1,tag:'Big nuke',kind:'nuke',dmg:[19,6.7],/* FB1 (owner, Dec 10): quicker cast, more damage; the long stand-still hit is the L14 Pyroblast branch */beam:'#ff9a4a'},
    {id:'nova',icon:'nova',name:'Frost Nova',short:'Nova',lvl:7,mana:14,cast:0,cd:[20,12,0.8],col:'#bfe6ff',tgt:0,tag:'Area freeze',kind:'cleave',dmg:[6,2.4],root:[3,0.2],radius:34},
    {id:'mshield',icon:'aura',name:'Mana Shield',short:'Shield',lvl:9,mana:10,cast:0,cd:[24,15,0.6],col:'#7dbbff',tgt:0,tag:'Absorb',kind:'buff',buff:'mshield',dur:[12,0.6],soak:2.5},
    // Flame Wall (owner, Dec 7: replaces Gate, which went to the backlog): fire laid on the ground that burns whatever walks
    // through it while you kite (Freeze, Blink). Different job from Frost Nova (an instant burst round you that stops mobs).
    {id:'fwall',icon:'flamewall',name:'Flame Wall',short:'FWall',lvl:11,mana:18,cast:0,cd:[24,16,0.8],range:80,col:'#ff7a2a',tgt:1,tag:'Fire on the ground',kind:'ground',all:1,radius:26,dur:[8,0],tick:1,dmg:[5,2],msg:'A wall of flame roars up from the ground.'}]},
  // ---- Batch 2 (v0.18). New kinds: song (Bard: toggles on/off, pulses every 3s, two at once), crescendo, slow (attack slow only),
  // mark, trap, detonate, petbuff, canni (health for mana). New fields: dash, hits, knock, petHeal, shot, back (Disengage),
  // split (Monk's Feign Death), all/totem/tick (ground circles that hit any mob), val (a buff's strength, e.g. Flame Shield),
  // pet:{threat, burn, boom, boomStun, say}. Class field dotStack: each DoT ticks this much harder per other DoT on the mob (Shaman).
  // Class field intX (Shaman, balance Nov 28): each INT point counts this many times for spell power. Gear sped the Shaman's
  // climb least of all classes (~5-8%; others 25%+): it's already safe with no gear (others gain mostly by dying less), and a
  // DoT fight has a fixed part (the pull walking in, ticks every 3 s) that damage can't shorten. INT 0 = no change, so the
  // no-gear Shaman is exactly as before; 2 brings its gear gain to ~13-20% and its geared climb to the ~4.5 h median.
  // Final balance pass (Nov 29): 2 -> 1.5 (owner: a smaller INT bonus, tighter balance). Geared climb 4.26 -> 4.42 h (the
  // ~4.5 h median), gear gain 19% -> 16%; no gear unchanged (INT 0). Spell power at ~16 INT (level 14): x1.98 -> x1.73.
  magician:{tierX:1.09,name:'Magician',role:'Pet',solo:'Easy',blurb:'Summons an elemental for each fight, then blows it up and calls the next.',hp:[34,10],mana:[48,12],ac:0,regen:1,caster:1,desc:'Summoner. Pick an elemental for the fight (Earth tanks, Fire burns), then blow it up with Detonate and call the next. Solo: strong, like the Necro.',
    loadout:['lash','earth','fire','mende','burnout','detonate','fshield','elink'],abilities:[
    {id:'lash',icon:'flame',name:'Elemental Lash',short:'Lash',lvl:1,mana:5.25,cast:0,cd:null,range:40,col:'#ff9a4a',tgt:1,tag:'Short-range hit, heals pet',kind:'nuke',dmg:[5,2],petHeal:[2,1],beam:'#ffb37a'},
    {id:'earth',icon:'golem',name:'Summon Earth',short:'Earth',lvl:1,mana:15,cast:3,cd:[8,5,0.3],col:'#8a6a48',tgt:0,tag:'Pet: tank, stone fist',kind:'pet',pet:{name:'earth elemental',img:'earth',hp:[34,15],dmg:[2.5,1.3],ac:10,atk:2,threat:5,boom:0.5,boomStun:2.5,bash:{cd:10,dur:0.5},say:'An earth elemental heaves itself up out of the ground.'}},
    {id:'fire',icon:'golem',name:'Summon Fire',short:'Fire',lvl:3,mana:15,cast:3,cd:[8,5,0.3],col:'#ff9a4a',tgt:0,tag:'Pet: damage',kind:'pet',pet:{name:'fire elemental',img:'fire',hp:[18,8],dmg:[4,2],ac:2,atk:1.6,threat:2,burn:[1.5,0.7],boom:1.3,say:'A fire elemental flares into being beside you.'}},
    {id:'mende',icon:'heal',name:'Mend Elemental',short:'MendE',lvl:5,mana:9,cast:1,cd:[8,5,0.3],col:'#7dffa6',tgt:0,tag:'Pet heal',kind:'petheal',heal:[16,7]},
    {id:'burnout',icon:'up',name:'Burnout',short:'Burn',lvl:7,mana:8,cast:0,cd:[30,20,1],col:'#ffb37a',tgt:0,tag:'Pet attacks faster',kind:'petbuff',buff:'burnout',dur:[20,0]},
    {id:'detonate',icon:'boom',name:'Detonate',short:'Boom',lvl:9,mana:10,cast:0,cd:[20,12,0.8],col:'#ff5a2a',tgt:0,tag:'Pet explodes',kind:'detonate',dmg:[20,8],radius:30},
    {id:'fshield',icon:'aura',name:'Flame Shield',short:'FShield',lvl:8,mana:12,cast:1,cd:[10,10,0],col:'#ff9a4a',tgt:0,tag:'Damage shield',kind:'buff',buff:'fshield',dur:[99999,0],val:[2,0.8]},
    {id:'elink',icon:'link',name:'Elemental Link',short:'Link',lvl:11,mana:10,cast:0,cd:[45,30,1.5],col:'#ffd27a',tgt:0,tag:'Pet takes half of melee hits',kind:'buff',buff:'link',dur:[10,0]}]},
  ranger:{tierX:1.55,pass:{main:'shoot',kind:'far',x:0.3,text:'Shoot hits harder the farther you stand: nothing extra up close, up to 30% at full range.'},name:'Ranger',role:'Hybrid',solo:'Steady',blurb:'Archer who shoots on the move and drags mobs through traps.',hp:[44,13],mana:[20,5],ac:6,regen:1.1,gear:['ranger'],desc:'Archer who never stops moving. Shoots while walking, lays traps, and drags mobs through them. Solo: good if you keep moving.',
    loadout:['shoot','mark','ensnare','trap','disengage','salve','volley','rapid'],abilities:[
    {id:'shoot',icon:'arrow',name:'Shoot',short:'Shoot',lvl:1,mana:0,cast:0,cd:null,range:80,col:'#e8e2cf',tgt:1,tag:'Ranged, on the move',kind:'nuke',dmg:[7,2.8],melee:1,shot:1,beam:'#e8e2cf'},
    {id:'mark',icon:'target',name:"Hunter's Mark",short:'Mark',lvl:3,mana:4,cast:0,cd:[6,4,0.2],range:80,col:'#ffb37a',tgt:1,tag:'+20% damage on it',kind:'mark',mark:1.2},
    {id:'ensnare',icon:'boot',name:'Ensnaring Shot',short:'Snare',lvl:1,mana:5,cast:0,cd:[14,8,0.5],range:80,col:'#5f9ea0',tgt:1,tag:'Snare',kind:'snare',dmg:[3,1.2],dur:[14,0.8],melee:1,beam:'#9fd0d0',bow:1},
    {id:'trap',icon:'trap',name:'Spike Trap',short:'Trap',lvl:8,mana:6,cast:0,cd:[8,5,0.3],col:'#8d8692',tgt:0,tag:'Ground trap',kind:'trap',dmg:[16,6],bleed:[3,1.4],melee:1},
    {id:'disengage',icon:'blink',name:'Disengage',short:'Diseng',lvl:7,mana:0,cast:0,cd:[12,8,0.4],col:'#7dbbd0',tgt:0,tag:'Hop back',kind:'blink',back:1,range:36,melee:1},
    {id:'salve',icon:'heal',name:'Salve',short:'Salve',lvl:5,mana:8,cast:1.5,cd:[8,5,0.3],col:'#7dffa6',tgt:0,tag:'Heal',kind:'heal',heal:[16,6]},
    {id:'volley',icon:'volley',name:'Volley',short:'Volley',lvl:9,mana:10,cast:0,cd:[20,12,0.8],range:80,col:'#e8e2cf',tgt:1,tag:'Area over time',kind:'ground',all:1,radius:22,dur:[4,0],tick:1,dmg:[4,1.6],melee:1,msg:'Arrows rain down on the area.',bow:1},
    {id:'rapid',icon:'up',name:'Rapid Fire',short:'Rapid',lvl:11,mana:0,cast:0,cd:[40,25,1.5],col:'#ffd27a',tgt:0,tag:'Shoot 2x faster',kind:'buff',buff:'rapid',dur:[6,0],melee:1}]},
  monk:{name:'Monk',combo:{by:['palm','fkick'],main:'palm',gcd:1.05,t:6,cut:{flurry:1}},role:'Melee',solo:'Steady',blurb:'Fast fists, no armor. Pull a group, Feign Death, fight the one that stays.',hp:[50,14],mana:null,ac:4,regen:1.4,gear:['monk'],desc:'Fast fists, no armor. Pull a group, then Feign Death: everything walks home except your target. Solo: good, one mob at a time.',
    loadout:['palm','mmend','fkick','mfeign','sweep','flurry','deflect','dragon'],abilities:[
    // MONK2 (owner, Dec 19 23:07): unlocks alternate hit / defence: L1 Palm+Kick, L3 Flurry, L5 Mend, L7 Dragon Strike,
    // L8 Feign Death, L9 Leg Sweep, L11 Deflect (was Feign 7, Sweep 8, Deflect 9, Dragon 11). combo.cut: each Palm Strike that lands
    // takes 1 s off Flurry's cooldown (BAL2 passives, his pick).
    {id:'palm',icon:'fist',name:'Palm Strike',short:'Palm',lvl:1,mana:0,cast:0,cd:null,range:18,col:'#ffd27a',tgt:1,tag:'Melee',kind:'nuke',dmg:[9.31,2.9],melee:1},
    {id:'mmend',icon:'heal',name:'Mend',short:'Mend',lvl:5,mana:0,cast:0,cd:[40,25,1.5],col:'#7dffa6',tgt:0,tag:'Instant heal',kind:'heal',heal:[18,7],melee:1},
    {id:'fkick',icon:'kick',name:'Flying Kick',short:'Kick',lvl:1,mana:0,cast:0,cd:[12,8,0.4],range:60,col:'#ffb37a',tgt:1,tag:'Leap + kick',kind:'nuke',dmg:[6.21,2.48],dash:1,melee:1},
    {id:'mfeign',icon:'tomb',name:'Feign Death',short:'Feign',lvl:8,mana:0,cast:0,cd:[20,12,0.6],col:'#9a9a9a',tgt:0,tag:'Split the pull',kind:'feign',split:1,melee:1},
    {id:'sweep',icon:'star',name:'Leg Sweep',short:'Sweep',lvl:9,mana:0,cast:0,cd:[10,6,0.5],range:18,col:'#c9a227',tgt:1,tag:'Stun',kind:'stun',dmg:[3.11,1.03],dur:[2,0.1],melee:1},
    {id:'flurry',icon:'flurry',name:'Flurry',short:'Flurry',lvl:3,mana:0,cast:0,cd:[14,9,0.5],range:18,col:'#ffe9a8',tgt:1,tag:'Five punches',kind:'nuke',dmg:[3.11,1.24],hits:5,beat:[0.05,0.15,0.25,0.35,0.45],melee:1}, // beat: each punch lands on its own frame of the move (tools/monk_moves.py beats('fl'); owner: shown hits are real hits, like Stab)
    {id:'deflect',icon:'shield',name:'Deflect',short:'Deflct',lvl:11,mana:0,cast:0,cd:[40,28,1.2],col:'#cfd6e0',tgt:0,tag:'Dodge melee hits',kind:'buff',buff:'deflect',dur:[3,0.1],melee:1},
    {id:'dragon',icon:'flame',name:'Dragon Strike',short:'Dragon',lvl:7,mana:0,cast:0,cd:[16,10,0.6],range:18,col:'#ff9a4a',tgt:1,tag:'Big hit + knockback',kind:'nuke',dmg:[18.63,6.21],knock:22,melee:1}]},
  shaman:{tierX:0.85,pass:{main:'jab',kind:'pulse',x:0.25,max:3,text:'Each Spear Jab that lands makes every poison on the target tick once more right away, at a quarter strength (up to 3 poisons).'},name:'Shaman',role:'Hybrid',solo:'Easy',blurb:'Slows the mob so it barely hurts, stacks poisons, drops a totem.',hp:[40,12],mana:[44,11],ac:4,regen:1,caster:1,gear:['shaman'],dotStack:0.1,intX:1.5,desc:'Never casts a bolt. Slows the mob so it barely hurts, stacks poisons (each one a bit stronger with the other on), drops a totem and walks away. Solo: strong and safe.',
    loadout:['jab','sicken','sheal','drowsy','swarm','totem','ward','canni'],abilities:[
    {id:'jab',icon:'spear',name:'Spear Jab',short:'Jab',lvl:1,mana:0,cast:0,cd:null,range:18,col:'#cfd6e0',tgt:1,tag:'Melee',kind:'nuke',dmg:[6,2.4],melee:1},
    {id:'sicken',icon:'drip',name:'Sicken',short:'Sicken',lvl:1,mana:7,cast:0,cd:[8,5,0.4],range:80,col:'#7a9a3a',tgt:1,tag:'DoT',kind:'dot',dmg:[4,2],dur:[18,0.5]},
    {id:'sheal',icon:'heal',name:'Minor Healing',short:'Heal',lvl:5,mana:7.5,cast:1.5,cd:[6,3,0.4],col:'#7dffa6',tgt:0,tag:'Heal',kind:'heal',heal:[14,6]},
    {id:'drowsy',icon:'hourglass',name:'Drowsy',short:'Drowsy',lvl:7,mana:6,cast:0,cd:[12,8,0.4],range:80,col:'#9fb8e0',tgt:1,tag:'Attack slow',kind:'slow',dur:[24,1],aslowX:1.43},
    {id:'swarm',icon:'swarm',name:'Swarm',short:'Swarm',lvl:3,mana:8,cast:0,cd:[10,6,0.4],range:80,col:'#c9a227',tgt:1,tag:'Second DoT',kind:'dot',dmg:[4,2],dur:[15,0.5]},
    {id:'totem',icon:'totem',name:'Venom Totem',short:'Totem',lvl:8,mana:10,cast:0,cd:[24,16,0.8],col:'#7a9a3a',tgt:0,tag:'Poison totem',kind:'ground',all:1,totem:1,radius:26,dur:[20,0],tick:2,dmg:[4,1.6],msg:'You plant a Venom Totem. Mobs that come near it are poisoned.'},
    {id:'ward',icon:'shield',name:'Spirit Ward',short:'Ward',lvl:9,mana:14,cast:1.5,cd:[10,10,0],col:'#c9a227',tgt:0,tag:'Armor + health',kind:'buff',buff:'ward',dur:[99999,0]},
    {id:'canni',icon:'mana',name:'Spirit Offering',short:'Offer',lvl:11,mana:0,cast:0,cd:[8,5,0.3],col:'#a3252f',tgt:0,tag:'Health for mana',kind:'canni',hpCost:0.15,ratio:1.2}]},
  bard:{tierX:0.85,pass:{main:'slash',kind:'note',max:2,x:1.5,col:'#9fd0ff',text:'Every second Slash that lands makes the next pulse of your songs 50% stronger.'},name:'Bard',role:'Hybrid',solo:'Steady',blurb:'Light melee. Two songs pulse on their own: heal, hurt, speed, slow.',hp:[50,14],mana:[26,6],ac:5,regen:1.2,gear:['bard'],desc:'Light melee who is always playing. Two songs pulse around you on their own: heal, hurt, run fast, swing faster, or slow the mobs. Solo: steady.',
    loadout:['slash','smend','dirge','travel','lullaby','chant','discord','crescendo'],abilities:[
    {id:'slash',icon:'sword',name:'Slash',short:'Slash',lvl:1,mana:0,cast:0,cd:null,range:18,col:'#cfd6e0',tgt:1,tag:'Melee',kind:'nuke',dmg:[9,3.6],melee:1},
    {id:'smend',icon:'note',name:'Song of Mending',short:'Mending',lvl:3,mana:5,cast:0,cd:[2,2,0],col:'#7dffa6',tgt:0,tag:'Song: heal',kind:'song',song:'heal',heal:[3,1.2],team:0.5},
    {id:'dirge',icon:'note',name:'Dirge',short:'Dirge',lvl:1,mana:5,cast:0,cd:[2,2,0],col:'#c8506a',tgt:0,tag:'Song: hurt mobs near you',kind:'song',song:'dmg',dmg:[5.6,2.7],radius:32} /* BAL2 (owner, Dec 20, his yes to ~10%): the Bard was the fastest soloer by ~15% (was [6.25,3]). An 18% trim only moved him 3%: his speed is Chant + Slash, not Dirge */,
    {id:'travel',icon:'note',name:'Song of Travel',short:'Travel',lvl:7,mana:3,cast:0,cd:[2,2,0],col:'#7dbbd0',tgt:0,tag:'Song: run faster (less in a fight)',kind:'song',song:'speed',team:0.5},
    {id:'lullaby',icon:'moon',name:'Lullaby',short:'Lullaby',lvl:9,mana:8,cast:0,cd:[10,7,0.3],range:70,col:'#e0c3ff',tgt:1,tag:'Sleep: 2 mobs',kind:'mez',dur:[9,0.2],mass:2},
    {id:'chant',icon:'note',name:'Chant of Blades',short:'Chant',lvl:5,mana:5,cast:0,cd:[2,2,0],col:'#cfd6e0',tgt:0,tag:'Song: swing faster',kind:'song',song:'haste',team:0.5},
    {id:'discord',icon:'note',name:'Discord',short:'Discord',lvl:11,mana:5,cast:0,cd:[2,2,0],col:'#8a6ad0',tgt:0,tag:'Song: mobs attack slower',kind:'song',song:'discord',radius:32},
    {id:'crescendo',icon:'notes',name:'Crescendo',short:'Cresc',lvl:8,mana:12,cast:0,cd:[60,40,2],col:'#ffd27a',tgt:0,tag:'Big final pulse',kind:'crescendo',power:4}]}
};
CLASSES.druid.caster=1;

// Skill tree forks (owner, Nov 18-19; plan in docs/research/progression-and-retention.md). At level 10 and every even level
// after, one ability gets a fork: pick one of two versions. "set" is copied over the ability's own numbers when that side is
// picked; the extra fields (thorns, splash, sweep, ...) are read in combat.js. Both sides are a bit stronger than the base
// ability and about equal to each other: they differ by situation (one mob vs many, long fights vs packs).
// Level 12 and 14 forks (v0.44) are in too; they can be tried with ?level=12 / ?level=14 or the DEV panel until the cap passes 10.
const FORKS={
  necro:[{lvl:10,ab:'raise',opts:[
    {id:'a',name:'Bone Pair',desc:'One cast raises two skeletons, each a bit over half as strong. The second one picks up any extra mob that hits you.',set:{pet:{name:'skeleton',img:'pet',hp:[15.6,7.2],dmg:[2.1,1.1],ac:4,pair:1}}},
    {id:'b',name:'Bone Knight',desc:'One tougher skeleton (half again the health, more armor, about the same damage). Every 8s it taunts back any mob that turned on you.',set:{pet:{name:'bone knight',img:'pet',hp:[39,18],dmg:[3.1,1.6],ac:10,taunt:8,say:'A bone knight in rusted plate claws its way out of the ground.'}}}]},
  {lvl:12,ab:'plague',opts:[
    {id:'a',name:'Leaping Plague',desc:'When the plagued mob dies, the rest of the plague jumps to the nearest mob that\'s fighting you.',set:{dmg:[4.4,2.2],leap:1}},
    {id:'b',name:'Twin Plague',desc:'Stacks twice on one mob (each copy a bit weaker): cast it again while it\'s still on.',set:{dmg:[3.5,1.75],stack:2}}]},
  {lvl:14,ab:'tap',opts:[
    {id:'a',name:'Bone Tap',desc:'Lifetap also heals your skeleton for half of what it heals you.',set:{petTap:0.5}},
    {id:'b',name:'Twin Tap',desc:'Lifetap also hits a second mob near your target for half.',set:{twin:0.5}}]}],
  druid:[{lvl:10,ab:'snare',opts:[
    {id:'a',name:'Thornsnare',desc:'The snared mob takes thorn damage every few seconds while it walks. Keep it moving.',set:{thorns:[3,1.2]}},
    {id:'b',name:'Tangle Field',desc:'Also snares every mob near your target, for a little less time.',set:{splash:48,splashX:0.8}}]},
  {lvl:12,ab:'rot',opts:[
    {id:'a',name:'Sap Strength',desc:'The rotting mob hits about 15% softer while the rot lasts.',set:{dmg:[3.15,1.7],weak:0.85}},
    {id:'b',name:'Blight Spores',desc:'The rot also lands on up to 2 mobs near your target, at 60% strength.',set:{spores:2,sporeX:0.6}}]},
  {lvl:14,ab:'mend',opts:[
    {id:'a',name:'Wild Regrowth',desc:'Instant: heals over 8s instead, so you can cast it while kiting.',set:{kind:'hot',cast:0,heal:[4.5,1.8],dur:[8,0]}},
    {id:'b',name:'Verdant Touch',desc:'Slower cast, bigger heal. Healing past full becomes a shield for 8s.',set:{cast:2,heal:[20,8],overShield:1}}]}],
  warrior:[{lvl:10,ab:'bash',opts:[
    {id:'a',name:'Shield Slam',desc:'A longer stun that never misses, so it always breaks a cast.',set:{dur:[3.2,0.16],sure:1}},
    {id:'b',name:'Shield Sweep',desc:'Also stuns every mob in front of you, for a shorter time.',set:{sweep:26,sweepX:0.8,dur:[2.6,0.13]}}]},
  {lvl:12,ab:'cleave',opts:[
    {id:'a',name:'Whirlwind',desc:'A wider spin that hits every mob around you, with double threat on each.',set:{radius:34,dmg:[8,3.3],threatX:2}},
    {id:'b',name:'Sunder',desc:'A heavy hit on your target that cracks its armor (+20% damage taken, 10s). Mobs beside it take a light hit.',set:{needT:1,mainX:1.5,sideX:0.4,crack:10}}]},
  {lvl:14,ab:'stance',opts:[
    {id:'a',name:'Iron Stance',desc:'Defensive Stance blocks more: 35% less damage instead of 25%.',set:{stanceX:0.65}},
    {id:'b',name:'Retaliation',desc:'In Defensive Stance, every hit you take strikes back at the attacker.',set:{retal:[4,1.6]}}]}],
  rogue:[{lvl:10,ab:'evade',opts:[
    {id:'a',name:'Ambush',desc:'Evade also stuns your target for 3s, and your next Backstab crits for double.',set:{evStun:3,evCrit:2}}, 
    {id:'b',name:'Feint',desc:'Evade also dazes every mob around you for 2s, so you can handle two.',set:{evDaze:2}}]},
  {lvl:12,ab:'gouge',opts:[
    {id:'a',name:'Blind',desc:'With another mob on you, a long sleep that any damage breaks: park it out of the fight. Alone or on a boss, the usual stun.',set:{dur:[12,0.3],cd:[8,5,0.4],blind:1}},
    {id:'b',name:'Kidney Shot',desc:'A shorter stun on a shorter cooldown, and your next 2 Backstabs hit full from any side.',set:{dur:[2.5,0.08],cd:[7,4,0.4],kidney:2}}]},
  {lvl:14,ab:'rend',opts:[
    {id:'a',name:'Garrote',desc:'From Hide: stops a caster\'s spell, delays its next one, and bleeds double.',set:{dmg:[4.4,2.2],garrote:2}},
    {id:'b',name:'Lacerate',desc:'Stacks up to 3 times on one mob (each a bit weaker), for long fights.',set:{dmg:[3,1.5],stack:3}}]}],
  cleric:[{lvl:10,ab:'renew',opts:[
    {id:'a',name:'Warding Renew',desc:'Renew heals about a third more, and while it lasts the next big hit on you is blocked.',set:{ward:1,heal:[5.4,2.4]}},
    {id:'b',name:'Radiant Renew',desc:'Each tick burns harder, and burns every mob near you, not just undead (undead take more).',set:{holy:0.8,holyAll:0.7}}]},
  {lvl:12,ab:'hlight',opts:[
    {id:'a',name:'Judgment',desc:'A bigger hit, and the target deals 15% less damage for 6s.',set:{dmg:[7.5,3],weak:0.85,weakT:6}},
    {id:'b',name:'Holy Nova',desc:'Light bursts around you: hits every mob near you and heals you a little per mob hit.',set:{kind:'cleave',tgt:0,radius:36,dmg:[5,2],tapPer:[2.5,1]}}]},
  {lvl:14,ab:'aura',opts:[
    {id:'a',name:'Divine Shelter',desc:'You also heal over time while you\'re immune, and the aura comes back much sooner.',set:{cd:[50,35,1],shelter:[10,4]}},
    {id:'b',name:'Divine Wrath',desc:'When the aura ends, holy light blasts every mob near you, and the aura comes back much sooner.',set:{cd:[50,35,1],wrath:[14,5.5],wrathR:40}}]}],
  enchanter:[{lvl:10,ab:'mez',opts:[
    {id:'a',name:'Deep Sleep',desc:'One mob sleeps much longer, and the first hit doesn\'t wake it.',set:{dur:[36,0.6],deep:1}},
    {id:'b',name:'Mass Mez',desc:'Your target and up to 2 mobs near it fall asleep, for a shorter time.',set:{mass:3,dur:[12,0.2]}}]},
  {lvl:12,ab:'charm',opts:[
    {id:'a',name:'Lasting Charm',desc:'The charm lasts much longer.',set:{dur:[40,2.5]}},
    {id:'b',name:'Thrall',desc:'Normal length, but when it ends the mob falls asleep for 6s and then walks home instead of turning on you.',set:{thrall:6}}]},
  {lvl:14,ab:'slow',opts:[
    {id:'a',name:'Deep Slow',desc:'A stronger slow (mobs attack half as often), and slowed mobs take 25% more from Mind Rot.',set:{slowX:2,deepSlow:1.25}},
    {id:'b',name:'Mind Drain',desc:'The normal slow, and you get mana back while it lasts.',set:{drain:0.02}}]}],
  paladin:[{lvl:10,ab:'consec',opts:[
    {id:'a',name:'Sanctuary',desc:'A smaller circle that burns any mob in it, with a stronger heal, and you take 20% less damage inside it.',set:{radius:18,heal:[4.8,1.9],sanct:0.8,all:1}},
    {id:'b',name:'Wide Consecrate',desc:'A bigger circle that burns any mob, not just undead. Heals a little less.',set:{radius:38,all:1,heal:[2.4,1],dmg:[3,1.1]}}]},
  {lvl:12,ab:'taunt',opts:[
    {id:'a',name:'Challenge',desc:'Taunts every mob fighting near you.',set:{aoe:40}},
    {id:'b',name:'Rebuke',desc:'One mob, and it deals 25% less damage for 8s. Doesn\'t cost you a swing.',set:{weak:0.75,weakT:8,noGcd:1}}]},
  {lvl:14,ab:'dstrike',opts:[
    {id:'a',name:'Crusader Strike',desc:'One heavy hit on your target that heals you for 30% of the damage.',set:{single:1,dmg:[13.5,5.4],healPct:0.3}},
    {id:'b',name:'Divine Storm',desc:'A wider circle all around you, and it hits a bit harder.',set:{radius:36,dmg:[8.4,3.4]}}]}],
  shadowknight:[{lvl:10,ab:'dcleave',opts:[
    {id:'a',name:'Reaping Cleave',desc:'Heals much more per mob hit, but needs two or more mobs next to you.',set:{tapPer:[6.4,2.4],need2:1}},
    {id:'b',name:'Rending Blow',desc:'One big hit on your target with a solid heal.',set:{single:1,dmg:[11,4.3],tapPer:[6,2.2],tag:'Lifetap strike'}}]},
  {lvl:12,ab:'disease',opts:[
    {id:'a',name:'Plague Cloud',desc:'Also spreads to up to 3 mobs near your target, at 70% strength.',set:{spores:3,sporeX:0.7}},
    {id:'b',name:'Withering Cloud',desc:'One mob: it hits 15% softer, and your Siphon heals half again as much off it.',set:{dmg:[3.3,1.5],weak:0.85,wither:1.5}}]},
  {lvl:14,ab:'minion',opts:[
    {id:'a',name:'Ghoul',desc:'A tougher minion that taunts back any mob that turns on you every 8s.',set:{pet:{name:'ghoul',img:'minion',hp:[30,13],dmg:[2.7,1.3],ac:8,taunt:8,say:'A ghoul drags itself up out of the dirt.'}}},
    {id:'b',name:'Wraith',desc:'A fragile wraith whose hits heal you.',set:{pet:{name:'wraith',img:'minion',hp:[11,5],dmg:[3,1.5],ac:1,tap:0.6,say:'A wraith rises, cold and hungry, at your side.'}}}]}],
  wizard:[{lvl:10,ab:'shatter',opts:[
    {id:'a',name:'Deep Shatter',desc:'A bigger single hit.',set:{dmg:[44,15.5]}},
    {id:'b',name:'Shatter Burst',desc:'A bit bigger hit that splashes half onto every mob near the target and chills them.',set:{dmg:[32,11.5],burstR:30,burstX:0.5}}]},
  {lvl:12,ab:'nova',opts:[
    {id:'a',name:'Deep Freeze',desc:'Freezes twice as long: sets up a kite.',set:{root:[6,0.4],dmg:[6,2.4]}},
    {id:'b',name:'Nova Blast',desc:'More damage and knocks mobs back, with a short freeze.',set:{dmg:[9,3.6],knock:20,root:[1.5,0.1]}}]},
  {lvl:14,ab:'fireball',opts:[
    {id:'a',name:'Pyroblast',desc:'Stand still a bit longer for a hit over twice as hard.',set:{cast:2.3,mana:28,dmg:[44,15.5]}},
    {id:'b',name:'Living Bomb',desc:'A fast cast that burns over 9s, then explodes onto every mob near the target.',set:{cast:1,dmg:[13,4.8],bombDot:[4.2,1.5],bombBoom:[14,5.2],bombR:36,tag:'Burn, then explode'}/* FB1: x1.6 with the new Fireball so it stays an upgrade */}]}],
  magician:[{lvl:10,ab:'detonate',opts:[
    {id:'a',name:'Volatile',desc:'A much bigger blast over a wider area.',set:{dmg:[34,13.5],radius:42}},
    {id:'b',name:'Rebirth',desc:'A slightly smaller blast, but the elemental re-forms out of it at once and the mobs it hit turn back on it.',set:{dmg:[18,7.2],rebirth:1}}]},
  {lvl:12,ab:'burnout',opts:[
    {id:'a',name:'Overdrive',desc:'Your pet attacks much faster for a shorter time, and loses a little health each second.',set:{dur:[10,0],petHaste:1.8,petDrain:0.02}},
    {id:'b',name:'Wildfire',desc:'The normal speed-up, and your pet\'s hits splash 40% onto mobs near its target.',set:{petSplash:0.4}}]},
  {lvl:14,ab:'fshield',opts:[
    {id:'a',name:'Inferno Shield',desc:'A stronger shield on you.',set:{val:[3,1.2]}},
    {id:'b',name:'Shared Flames',desc:'The shield goes on your pet: mobs hitting it burn (on you when no pet is out).',set:{val:[2.6,1.05],onPet:1}}]}],
  ranger:[{lvl:10,ab:'trap',opts:[
    {id:'a',name:'Barbed Trap',desc:'A bigger hit and a long, deep bleed on the mob that steps in.',set:{dmg:[20,7.5],bleed:[5.4,2.5],bleedT:18}},
    {id:'b',name:'Blast Trap',desc:'Hits every mob near the trap and knocks them back.',set:{blast:30,knock:24}}]},
  {lvl:12,ab:'volley',opts:[
    {id:'a',name:'Rain of Arrows',desc:'Wider and longer, lighter hits.',set:{radius:32,dur:[6,0],dmg:[3.2,1.3]}},
    {id:'b',name:'Pinning Volley',desc:'Same size; every mob it hits is rooted for 3s once.',set:{dmg:[4.2,1.7],pin:3}}]},
  {lvl:14,ab:'disengage',opts:[
    {id:'a',name:'Recoil Shot',desc:'Hop back and fire a free shot that snares.',set:{recoil:5}},
    {id:'b',name:'Double Hop',desc:'Two hops stored, for long kites.',set:{charges:2}}]}],
  // v0.245: beats = seconds from the press to each punch or kick frame of the Monk's moves (tools/monk_moves.py beats()), so every
  // hit shown is a real hit with its own roll (owner's rule, like Stab). Crane Kick's move is two kicks: two hits at half damage, same total.
  monk:[{lvl:10,ab:'mfeign',opts:[
    {id:'a',name:'Perfect Split',desc:'When you stand up, the mob you kept is stunned for 2s.',set:{standStun:2}},
    {id:'b',name:'Still Water',desc:'You get health back fast while you lie there: a rest in the middle of a fight.',set:{still:0.08}}]},
  {lvl:12,ab:'flurry',opts:[
    {id:'a',name:'Hundred Fists',desc:'More punches on one mob.',set:{hits:7,dmg:[2.48,1.03],beat:[0.05,0.1,0.15,0.2,0.25,0.3,0.35],tag:'Seven punches'}},
    {id:'b',name:'Whirling Flurry',desc:'Six punches spread across every mob around you.',set:{hits:6,spread:24,beat:[0.04,0.15,0.26,0.37,0.48,0.59],tag:'Six punches around you'}}]},
  {lvl:14,ab:'fkick',opts:[
    {id:'a',name:'Tiger Leap',desc:'If the mob you leap at dies within 3s, Flying Kick is ready again.',set:{dmg:[6.83,2.69],tiger:3}},
    {id:'b',name:'Crane Kick',desc:'Landing stuns every mob near you for 1.5s.',set:{crane:1.5,craneR:24,hits:2,beat:[0.13,0.33],dmg:[3.11,1.24]}}]}],
  shaman:[{lvl:10,ab:'drowsy',opts:[
    {id:'a',name:'Torpor',desc:'A stronger attack slow on one mob.',set:{aslowX:1.75}},
    {id:'b',name:'Drowsy Cloud',desc:'A weaker slow on every mob near your target.',set:{splash:40,aslowX:1.3}}]},
  {lvl:12,ab:'swarm',opts:[
    {id:'a',name:'Locust Swarm',desc:'When its mob dies, the swarm jumps to the nearest mob that\'s fighting you.',set:{leap:1}},
    {id:'b',name:'Stinging Swarm',desc:'A bit stronger, and it counts as two DoTs for your stacking bonus.',set:{dmg:[4.4,2.2],cnt:2}}]},
  {lvl:14,ab:'totem',opts:[
    {id:'a',name:'Toxic Totem',desc:'A stronger poison on every mob near it.',set:{dmg:[5.2,2.1]}},
    {id:'b',name:'Mending Totem',desc:'Heals you while you stand near it, teammates half as much, and poisons one mob.',set:{heal:[3,1.2],team:0.5,one:1,tag:'Healing totem'}}]}],
  bard:[{lvl:10,ab:'crescendo',opts:[
    {id:'a',name:'Finale',desc:'A bigger final pulse. Your songs end.',set:{power:5.5}},
    {id:'b',name:'Encore',desc:'A smaller pulse, and your songs keep playing.',set:{power:2.6,keep:1}}]},
  {lvl:12,ab:'chant',opts:[
    {id:'a',name:'Bladesong',desc:'Your swings also hit one mob next to your target, for half.',set:{blade:0.5}},
    {id:'b',name:'Battle Tempo',desc:'Swing speed keeps building through a long fight, up to twice as fast.',set:{tempo:1}}]},
  {lvl:14,ab:'dirge',opts:[
    {id:'a',name:'Dirge of Ruin',desc:'Damage builds the longer a mob stays near you (up to +75%).',set:{dmg:[5.6,2.75],ruin:1}},
    {id:'b',name:'Requiem',desc:'Doesn\'t build up, but each mob it kills heals you.',set:{dmg:[4.5,2.2],requiem:0.15}}]}]
};
