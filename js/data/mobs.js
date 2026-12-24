// DATA ONLY. Mob types and the XP knobs.
'use strict';
// undead:1 = Cleric and Paladin holy spells hit it harder (and some only work on undead).
// death:'bones' = falls into a pile of bones, skull on top (js/anim.js); deathHead = [x, y, w, h, grid width] of the skull in its sprite.
// HP is tuned so an even-level mob takes about 5-6 Thornlash hits (or DoTs plus a few hits).
// reach = how far off you it stops to swing (centre to centre, px), lunge = how far its attack frames slide in; both from
// its real pictures by tools/mob_reach.py (a 3-px gap at rest, the hit lands on you; v0.225). Rerun it after redrawing a monster.
// The chapel cult (Dec 16) is set by hand: what they hold may brush you, only the body keeps its distance.
// Notice range by level (B2, owner Dec 6: "not super harsh, it's a phone game, space is tight"). A mob notices you from
// its aggro range x (1 + step x (its level - your level)), never more than cap or less than floor of it, then x the zone's
// multiplier (zone ids from AREA_OF; unlisted = 1). Mobs 3+ levels below you still ignore you (js/update.js).
const AGGRO={step:0.10,cap:1.25,floor:0.8,
  zone:{cross:1.0,tunnel:1.0,gy:1.0,crypt:1.0,wolf:1.0,chapel:1.0,d1:1.0,d2:1.0,town:1.0}}; // Zone 2 is bigger: e.g. 1.2 there
const TYPES={
  rat:{name:'a grave rat',img:'rat',reach:16,lunge:3,death:'flip',lv:[1,2],hp:46,hpl:18,dmg:2.2,dmgl:1.3,spd:30,aggro:40,armor:0},
  beetle:{name:'a mire beetle',img:'beetle',reach:19,lunge:3,death:'flip',lv:[2,3],hp:41,hpl:17,dmg:3.3,dmgl:1.45,spd:24,aggro:30,armor:0.5},
  dead:{name:'a shambling corpse',img:'dead',reach:16,lunge:6,lv:[3,5],hp:51,hpl:21,dmg:4.4,dmgl:1.75,spd:25,aggro:48,undead:1,armor:0},
  // Old Gnawbone (rat tunnel, Nov 18): level 6 (the tunnel comes before the crypt), above every rat around him. adds: at each share of health he squeals and
  // that many rats burrow out of the nearest holes in the walls (beside him if there are none, e.g. the testing grounds).
  gnaw:{name:'Old Gnawbone',img:'gnaw',reach:32,lunge:8,ring:26,death:'flip',lv:[6,6],hp:125,hpl:31,dmg:4.6,dmgl:1.8,spd:31,aggro:56,armor:0.1,named:1,zone:'Rat tunnel',
    // spd (owner, Nov 29): his rats run at 42, faster than you (34) and him (31), so you can't just kite him: kill them
    // (or snare, root or chill them). Song of Travel in a fight (34x1.35=46) still outruns them. Plain tunnel rats stay at 31.
    // hpX (B1, Nov 30): they come out frail, 0.4x health (48 at level 4 instead of 120): two or three spells each, so level 5-6
    // kiting casters can swat them (Wizard 0 -> 6/10 at level 5) but still have to; they outrun you and bite as hard as before.
    adds:[{at:0.66,type:'trat',n:2,lv:4,spd:42,hpX:0.4},{at:0.33,type:'trat',n:2,lv:4,spd:42,hpX:0.4}]},
  trat:{name:'a tunnel rat',img:'trat',reach:16,lunge:3,death:'flip',lv:[2,4],hp:48,hpl:18,dmg:2.4,dmgl:1.35,spd:31,aggro:44,armor:0},
  brat:{name:'a big tunnel rat',img:'brat',reach:23,lunge:3,death:'flip',lv:[4,5],hp:56,hpl:21,dmg:3,dmgl:1.55,spd:30,aggro:46,armor:0.05},
  crat:{name:'a crypt rat',img:'crat',reach:16,lunge:3,death:'flip',lv:[4,5],hp:50,hpl:20,dmg:2.8,dmgl:1.45,spd:31,aggro:44,armor:0},
  cskel:{name:'a crypt skeleton',img:'skel',reach:16,death:'bones',deathHead:[3,0,9,7,16],lv:[4,6],hp:56,hpl:23,dmg:5.2,dmgl:2,spd:29,aggro:52,undead:1,armor:0.15},
  // Named rares (v0.32, map chat): about 1 in 100 spawns in an area brings out that area's rare at its own spot on the map.
  // rare:1 = 3x XP, a sure uncommon for your class (and a rare chance), a faint glow. shell = direct hits mostly glance off (DoTs work best).
  // callAt = at that share of health it runs to the nearest idle mob and brings it (and its neighbours) back. Adds from:'ground' = they rise beside it.
  ironshell:{name:'Ironshell',img:'ironshell',reach:25,lunge:3,death:'flip',lv:[7,7],hp:120,hpl:36,dmg:4.56,dmgl:1.92,spd:22,aggro:34,armor:0.6,named:1,shell:1,zone:'Crossroads'},
  // Named +50% health (PT3.5, owner Dec 13) and +20% damage (owner, Dec 13 later: "make them harder"): longer, more dangerous fights for their better drops.
  palerat:{name:'the Pale Rat',img:'palerat',reach:23,lunge:3,death:'flip',lv:[5,5],hp:135,hpl:42,dmg:4.08,dmgl:1.92,spd:37,aggro:52,armor:0.05,rare:1,callAt:0.3,zone:'Rat tunnel'},
  bride:{name:'the Weeping Bride',img:'bride',reach:16,death:'flip',lv:[8,8],hp:165,hpl:51,dmg:6.24,dmgl:2.4,spd:25,aggro:50,undead:1,armor:0,rare:1,zone:'Sunken Graveyard',
    adds:[{at:0.5,type:'dead',n:2,lv:6,from:'ground',shout:'WAIL!',say:'lets out a long wail, and the dead claw their way out of the ground!',col:'#3a3727'}]},
  // Wolfwood (v0.40, levels 8-11). pack = spawns of this type close together on the map fight as one pack.
  // flee = at that share of health it turns tail for a few seconds (snare or root it to stop that); anything idle it runs past joins in.
  // charge = when you're a little way off it lowers its head (seen coming), then rushes you and hits at once.
  wolf:{name:'a blight wolf',img:'wolf',reach:22,lunge:2,death:'flip',lv:[8,11],hp:47,hpl:19,dmg:3.3,dmgl:1.5,spd:34,bite:1,aggro:52,armor:0,pack:1,flee:0.2},
  boar:{name:'a thornback boar',img:'boar',reach:22,lunge:2,death:'flip',lv:[8,11],hp:56,hpl:23,dmg:3.5,dmgl:1.65,spd:27,aggro:44,armor:0.15,charge:1},
  // Greyfang (named, 11): walks a loop round the middle of the wood with two pack wolves (route on the map). howl = when it's pulled,
  // its whole pack comes from much farther off. Never flees. No summon key: it comes back on its own timer.
  // The Boar boss (BOAR1, owner Dec 20 14:32, option B of docs/specs/BOAR1-fight-math.md): the boar cave's summoned named at
  // 13. 950 health at 13 (hp 222 + hpl 56), a 36 swing, walks 30; his charge every 9 s (bcharge: js/boarboss.js). Placeholder name.
  boarboss:{name:'Boar Boss',img:'boarboss',reach:37,lunge:6,ring:30,lv:[13,13],hp:222,hpl:56,dmg:6,dmgl:2.3,spd:30,bite:1,aggro:60,armor:0.15,named:1,bcharge:1,zone:'Wolfwood'},
  greyfang:{name:'Greyfang',img:'greyfang',reach:29,ring:22,death:'flip',lv:[11,11],hp:207,hpl:51,dmg:5.88,dmgl:2.34,spd:34,bite:1,aggro:60,armor:0.1,named:1,howl:1,zone:'Wolfwood'},
  // Old Scar (rare, 11): an old one-eyed wolf, alone, hits hard.
  oldscar:{name:'Old Scar',img:'oldscar',reach:22,lunge:2,death:'flip',lv:[11,11],hp:168,hpl:48,dmg:6.72,dmgl:2.52,spd:36,bite:1,aggro:56,armor:0.05,rare:1,zone:'Wolfwood'},
  // Ruined Chapel grounds (v0.62, levels 10-14). camp = fen cultists standing within 3 tiles of one another fight as one camp, and
  // the first one pulled shouts for the nearest other camp if it's close (CAMP_CALL in world.js). cast = a spell with a cast bar over
  // its head (stun, fear or step out of range to stop it): name, first/every seconds, cast time, range, x = damage vs one melee hit.
  // chant = every few seconds the chanter's song makes its camp hit harder (kill it first). drain = each hit also burns that much mana.
  // blink = every few seconds it vanishes in a puff and reappears beside you. float = drawn hovering, with its own light.
  zealot:{name:'a fen zealot',img:'zealot',reach:18,lunge:3,death:'flip',shadow:7,lv:[10,14],hp:55,hpl:22,dmg:3.6,dmgl:1.65,spd:28,aggro:50,armor:0.1,camp:1},
  ashcaller:{name:'a fen ashcaller',img:'ashcaller',reach:17,death:'flip',shadow:8,lv:[10,14],hp:42,hpl:17,dmg:2.6,dmgl:1.2,spd:27,aggro:56,armor:0,camp:1,
    cast:{name:'Ash Bolt',first:1.5,every:4.5,dur:1,range:90,x:1.6,col:'#ff9a4a'}},
  chanter:{name:'a fen chanter',img:'chanter',reach:21,death:'flip',shadow:7,lv:[10,14],hp:46,hpl:18,dmg:2.8,dmgl:1.3,spd:27,aggro:50,armor:0,camp:1,chant:1},
  wisp:{name:'an ash wisp',img:'wisp',reach:13,lunge:2,death:'flip',lv:[10,14],hp:36,hpl:15,dmg:2.8,dmgl:1.3,spd:30,aggro:46,armor:0,drain:1,blink:1,float:1},
  // Brother Tallow, the named summoner (rare, 14, herb garden; took the Ashen Acolyte's place Dec 16, id 'acolyte' kept for saves and
  // quests): a telegraphed Ember Bolt (orange, owner Dec 16; was a purple Shadow Bolt), Ember Brand: a ring of embers flares under you (1.5 s to step out, then a
  // big burn), and birth: he grows ash wisps between his hands (BIRTH, js/world.js; 48 -> 43 health a level pays for them). No flee-to-heal (owner, Nov 20: unfair to classes without a snare).
  acolyte:{name:'Brother Tallow',img:'acolyte',reach:22,death:'flip',shadow:10,lv:[14,14],hp:180,hpl:43,dmg:5.52,dmgl:2.28,spd:28,aggro:56,armor:0.05,rare:1,brand:1,birth:1,zone:'Ruined Chapel',
    cast:{name:'Ember Bolt',first:3,every:6,dur:2,range:110,boss:1,col:'#ff8a3c'}},
  // Dungeon 1, Brother Malrec's chapel (v0.63, levels 14-15, instanced). heal = a cast with a bar over its head that heals the
  // most hurt of its group (not itself) by x of their health; stun, fear or sleep it to stop it. grasp = Grasp of the Deep:
  // a 2 s boss cast, then anyone standing in flood water is held and hurt (get onto dry stone). toll = a 1.5 s wind-up, then
  // anyone within reach is stunned (step back). wake = Candle Wake: every sixth of its health a candle flares and a candle
  // wisp drifts toward it; one that reaches it heals it (kill or snare them). end = the dungeon's last boss: 6x XP, a chest
  // and the way out with the run summary. vanish = at half health it wails and vanishes instead of dying (v0.79); it comes
  // back with the other one when Malrec dies (the finale, world.js). drift = a candle wisp: doesn't fight, just drifts to its master. noxp = no XP or loot.
  mender:{name:'a fen mender',img:'mender',reach:23,death:'flip',shadow:7,lv:[14,15],hp:44,hpl:18,dmg:2.6,dmgl:1.2,spd:27,aggro:50,armor:0,camp:1,
    heal:{name:'Mend',first:2.5,every:6,dur:1.5,x:0.3,below:0.75,col:'#9be37a'}},
  deacon:{name:'a cult deacon',img:'deacon',reach:17,numUp:10,death:'flip',shadow:8,lv:[15,15],hp:55,hpl:22,dmg:3.2,dmgl:1.45,spd:27,aggro:56,armor:0.15},
  prior:{name:'the Drowned Prior',img:'prior',reach:26,ring:19,lv:[15,15],hp:230,hpl:58,dmg:5,dmgl:2,spd:23,aggro:60,undead:1,armor:0.1,named:1,grasp:1,vanish:1,glow:38,zone:'Dungeon 1'},
  bellringer:{name:'the Bellringer',img:'bellringer',reach:25,lunge:7,ring:18,lv:[15,15],hp:210,hpl:54,dmg:5.6,dmgl:2.2,spd:25,aggro:58,armor:0.15,named:1,toll:1,vanish:1,zone:'Dungeon 1'},
  malrec:{name:'Brother Iris',img:'malrec',reach:38,ring:31,death:'flip',shadow:17,lv:[15,15],hp:240,hpl:60,dmg:4.2,dmgl:1.6,spd:26,aggro:70,armor:0.1,named:1,end:1,wake:1,zone:'Dungeon 1',
    heal:{name:'Rite of Mending',first:5,every:10,dur:2,x:0.25,below:0.5,col:'#ffd27a',boss:1},
    cast:{name:'Ash Bolt',first:4,every:6,dur:1.6,range:140,far:14,fling:1,boss:1,col:'#ff9a4a'}}, // MALREC10: a thrown fireball at anyone out of his reach (far), more often and from further (was first 6, every 9, cast 2, range 110, cast up close too)
  // Dungeon 1 rebuild (v0.66). gwisp = a great ash wisp: hovers with its pack (camp) and joins the pull; burn = every so often
  // it flares and a ring of fire spreads round where it hangs (1.6 s to get out of the ring). It doesn't die with whoever
  // summoned it (owner, Nov 21). summoner = the cultist who lit it: a caster like the ashcaller.
  gwisp:{name:'a great ash wisp',img:'gwisp',reach:15,lunge:2,death:'flip',lv:[14,15],hp:70,hpl:26,dmg:3.2,dmgl:1.4,spd:24,aggro:52,armor:0,float:1,camp:1,burn:1},
  summoner:{name:'a cult summoner',img:'summoner',reach:19,death:'flip',shadow:8,lv:[14,15],hp:46,hpl:18,dmg:2.6,dmgl:1.2,spd:27,aggro:56,armor:0,camp:1,
    cast:{name:'Cinder Lash',first:2,every:5,dur:1.2,range:90,x:1.5,col:'#ffb060'}},
  cwisp:{name:'a candle wisp',img:'cwisp',reach:13,lunge:6,death:'flip',lv:[15,15],hp:30,hpl:6,dmg:0,dmgl:0,spd:11,aggro:0,armor:0,float:1,drift:1,noxp:1},
  // The Skeleton King's bats (owner, Nov 29, v0.278): at half health he rips off his head and they pour out of his neck.
  // One hit kills one (owner, Nov 29 23:56: hp 1, any hit or area hit), low damage, they swoop round whoever he's fighting (swoop:1, js/world.js
  // batSwoop). Part of the boss: no XP, no loot (noxp). death:'puff' = bursts into violet dust.
  kbat:{name:'a crypt bat',img:'kbat',reach:12,death:'puff',lv:[7,7],hp:1,hpl:0,dmg:0.6,dmgl:0.25,spd:40,aggro:90,undead:1,armor:0,swoop:1,noxp:1},
  boss1:{name:'the Skeleton King',img:'boss1',reach:19,death:'bones',deathHead:[5,0,13,10,24],lv:[9,9],hp:247,hpl:44,dmg:6.5,dmgl:2.4,spd:27,aggro:70,undead:1,armor:0.1,named:1,boss:1,zone:'Dungeon 1'}
};
// XP has three knobs (v0.34.1, owner Nov 19); tune these, never single mobs' XP or the XP-needed numbers:
// 1) KILLS_PER_LEVEL: how many even-level, standard-toughness kills each level takes (index = level). The XP needed for
//    each level is worked out from it in combat.js. To slow or speed the whole climb, change this row.
//    PACE2 (owner, Dec 17): about 2 hours to level 15 on the bots' clock, and even growth: every level takes 3 kills more
//    than the last, with no stretch that feels different. (XP1's 8,41,56,63...84 was about 4 hours.)
// PACE3 (owner's pacing grill, Dec 20, run Dec 24): levels 1-3 stay quick (first 15 minutes); 4-9 about a third longer so you don't
// outlevel the graveyard and crypt (he reached the graveyard at ~8, built for 6-7); 10-14 barely change so the chapel isn't a wall.
// Was 8,11,14,17,20,23,26,29,32,35,38,41,44,47 (385 to 15); now 432 to 15. Quests pay less too (QUEST_XP).
const KILLS_PER_LEVEL=[0,8,11,14,22,26,30,33,36,38,40,42,43,44,45,50];
// XP_KILL: what an even-level standard kill pays: base at level 1, growing by this much a level. Only sets how big the numbers
// read (the pace is KILLS_PER_LEVEL): small early, big only much later (owner, Dec 17): 10 at 1, 20 at 10, 29 at 15, 434 at 50.
const XP_KILL={base:10,grow:1.08};
// Level cap: experience stops here (owner, Nov 19: 16, ahead of the level 16 and 18 forks; was 10).
// TEST_MAX is how high ?level= and the DEV panel can go, so forks past the cap can be tried before the world has mobs for them.
const LEVEL_CAP=16;
const TEST_MAX=20;
// Death souls (owner, Nov 29): dying costs a chunk of the level's XP, held in your soul where you fell; walk back and touch it
// to get it back. Replaces gear wear and repairs (v0.97-v0.255).
const SOUL_XP=0.05;     // the chunk: this share of the current level's XP need (never below the start of the level)
const SOUL_FREE_LV=4;   // deaths through this level are free: no XP lost, no soul (owner, Dec 17: souls start at level 5; was 6)
const SOUL_MAX=20;      // most souls kept at once (a safety cap; owner: keep every soul). A 21st folds the oldest one's XP into itself, so no XP is ever lost
const SOUL_TOUCH=10;    // px: this close to your soul and it's yours again
const SOUL_SEEN=900;    // seconds another player's soul stays visible to you (15 min), unless they pick it up first
// 2) Toughness: a regular mob pays more or less than a standard mob of its level by how tanky it is (health, with armor)
//    and how hard it hits, so stat changes carry their XP with them. STD_MOB is the standard; TOUGH_RANGE caps the swing.
//    Named, rares and bosses skip it: they keep their flat 3x / 6x.
const STD_MOB={hp:50,hpl:20,dmg:3.2,dmgl:1.5};
const TOUGH_RANGE=[0.5,2];
// 4) AREA_XP (B2, owner Dec 6): a multiplier on every kill's XP in that area (map name -> x; areas not listed pay 1x).
//    For an area whose pace drags as a whole (the Chapel's camps take longer to pull apart than Wolfwood's singles); groups,
//    named and rares all get it too. Never use it to tune a single mob.
// PACE2: chapel 1.4 -> 1.15 for the even curve. CHAP1 (owner Dec 18 picked Desk's version): 11 camps of three -> 8 smaller
// ones (33 -> 20 cultists), so 1.15 -> 1.7 keeps a full clear's XP the same (~1084 -> ~1075). Dungeon 1's cultists unchanged.
const AREA_XP={chapel:1.7};
// 3) Spawn count lives in the map files: enough mobs that one clear takes you through most of an area's levels.
// Check all three with DEV -> Testing grounds -> Zone 1 pace.
// Group scaling (owner, Nov 27, a rough first pass; the real balance pass comes later). When more than one player
// shares a mob (multiplayer step 2), it gets tougher, but less than "double": two players deal about twice the damage
// and split the mob's hits between them, so a group still kills faster and safer than one player alone (groups are
// rewarded, never required). For n players, each player past the first adds:
//   hp:    +75% of the mob's health        (2 players: 1.75x health)
//   armor: +0.05 armor, never above armorCap (2 players: an armor-0 rat takes 5% less from every hit)
//   dmg:   +15% to its hits                 (2 players: 1.15x damage)
// With the armor, two players face about 1.84x the effective health with about 2x the damage: kills ~8% faster,
// and each player takes roughly 58% of the hits they would alone. Solo (n = 1) is unchanged.
// Group scaling (v0.188, owner Nov 28: "more monsters > stronger monsters", loose, up to 8 for fun, tune for ~5 later).
// Group scaling, v0.335 (owner, Dec 6, after two-player runs: "more enemies didn't work, 2 players already felt
// overwhelming; make them stronger instead, maybe 1 extra per pack"). Replaces the Nov 28 "more monsters over stronger"
// call. Per extra player: +80% health, +10% damage (damage stops growing past 5 players: the healer covers the rest), no
// armor step. Two players deal about twice the damage, so a 1.8x-health mob dies a little faster than solo (0.9x).
// Extra monsters only join packs (2+ together), never a lone monster, and only from extraFrom players (3: +1, 6: +2;
// js/spawns.js groupExtras). Named and bosses get the health but no extra copies.
// Boss adds (bats, rats, risen dead) stay the solo count whatever the group size (perPlayer 0, owner Dec 6: "same number
// of corpses, consistent"); like every mob they get the group health. bossAdds in js/spawns.js still reads perPlayer
// in case a later fight wants it back. Malrec's candle wisps are a heal to stop, not fighters, so they stay one per candle.
const BOSS_ADDS={perPlayer:0};
// The Skeleton King's bats (owner, Nov 29): how many pour out of his neck at half health when you're alone (the same
// count in a group). atkX: their swoop-bite comes this many times slower than a normal mob's swing (MOBX.atk), so a
// cloud of them nips rather than mauls. A knob for the balance pass later.
const KING_BATS={solo:3,atkX:1.4};
// Dec 13 (owner, Desk): +90% health and +30% damage per extra player (was +80% / +10%): groups should be faster because
// they pull more and use area spells, not because each monster melts. One monster in a duo dies in ~0.95x the solo time.
const GROUP_SCALE={hp:0.9,armor:0,armorCap:0.75,dmg:0.3,dmgMax:5,extraFrom:3,extraEvery:3};
// Group XP (v0.191, retuned v0.335 for the new scaling). Each player's share of a kill's solo XP, by players in the
// fight's area (index = players). Aim: a player in a group levels a bit faster than alone (~1.2x with 2, ~1.3x with 4+).
// Kills come (players / (1 + 0.8 per extra player)) times as fast as solo, so share = aim / that speed-up: 2 players
// 1.2 / 1.11 = 1.08. Each mob is tougher, so a share a little over its solo XP is fair. Tune here.
// Dec 13 retune for hp 0.9: speed-ups 2: 1.053, 3: 1.071, 4: 1.081, 5+: ~1.09, so shares 1.2/1.053, 1.25/1.071, 1.3/1.08...
const GROUP_XP=[1,1,1.14,1.17,1.2,1.2,1.19,1.19,1.19];
