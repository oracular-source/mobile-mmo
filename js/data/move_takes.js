// Boss and monster move sounds, takes waiting for the owner's pick (Sound chat, Z1 step 4, from Dec 14). Not loaded by the
// game (NOT_LOADED in tools/check.py): tools/showcase/film_sound.py films them over the real move. Same format as SOUNDS.
// The Bellringer's Toll: he heaves the clapper up in four steps (one every 0.375 s), slams it on the floor at 1.5 s, and
// one ring rolls out for ~1.7 s. So: a clank on each step, each a notch higher (toll_step, pitch from TOLL_STEPS), then the
// slam. One clank per step, not one long sound, so a stun that breaks the wind-up also stops the sound.
// Kept lower and rougher than the graveyard bell and the pink drop's bell; no noise sweeps (they read as whooshing).
// Levels: slams evened to ~-27 LUFS (a cultist noticing you is ~-31), the steps ~-37, so the slam is the loud moment.
// Picked Dec 14 19:53: B, now SOUNDS.boss_toll. The wind-up clanks were turned down (owner: no sound indicator there).
const TOLL_STEPS=[1,1.12,1.26,1.42];
const MOVE_TAKES={
  // the wind-up step: a heavy iron clank with a short strained creak of the haft
  toll_step:{vol:1.35,rev:0.12,layers:[
    {wave:'impulse',fix:0.23,hit:0.004,modes:[[310,14,0.12,0.5],[545,18,0.1,0.4],[910,20,0.07,0.25],[1480,22,0.04,0.12]]},
    {wave:'noise',bp:380,q:1.4,dur:0.05,vol:0.22},
    {wave:'sawtooth',f0:150,f1:190,drop:0.2,dur:0.2,att:0.04,vol:0.1,bp:620,q:4,trem:[24,0.8],at:0.03}]},
  // A · the great bell: a deep, clean church bell (minor third, beating pairs), long ring
  toll_a:{vol:0.39,rev:0.3,layers:[
    {wave:'noise',lp:500,dur:0.09,vol:0.5},{wave:'sine',f0:150,f1:80,drop:0.12,dur:0.2,vol:0.25},
    {wave:'impulse',fix:0.41,hit:0.004,ring:0.5,modes:[[110,30,2.8,0.07],[220,50,3,0.13],[221.6,50,3,0.1],[262,60,2.8,0.14],[330,60,2,0.13],[440,70,3,0.24],[442.5,70,3,0.18],[660,70,1.6,0.12],[887,80,1.1,0.08],[1180,80,0.6,0.04]]}]},
  // B · the cracked bell: the same size of bell but broken: sour partials, a fast beat, a metal buzz that dies quickly
  toll_b:{vol:0.48,rev:0.22,layers:[
    {wave:'noise',lp:600,dur:0.09,vol:0.55},{wave:'sine',f0:155,f1:85,drop:0.12,dur:0.18,vol:0.25},
    {wave:'impulse',fix:0.41,hit:0.004,ring:0.5,modes:[[104,30,1.8,0.06],[208,40,2,0.13],[217,40,1.9,0.12],[311,40,1.9,0.18],[392,50,1.8,0.2],[401,50,1.8,0.18],[557,50,1.2,0.14],[790,50,0.7,0.09],[1130,50,0.35,0.05]]},
    {wave:'sawtooth',f0:104,dur:0.7,att:0.004,vol:0.16,bp:760,q:2.2,drive:2.5,trem:[31,0.9]}]},
  // C · the floor slam: mostly weight, iron on stone and grit falling, with a low hollow hum that swells as the ring rolls out
  toll_c:{vol:0.32,rev:0.26,layers:[
    {wave:'noise',bp:480,q:0.7,dur:0.14,vol:0.8,drive:2},{wave:'sine',f0:170,f1:80,drop:0.12,dur:0.26,vol:0.35},
    {wave:'impulse',fix:0.23,hit:0.005,modes:[[330,10,0.18,0.8],[520,12,0.14,0.6],[860,14,0.09,0.35]]},
    {wave:'impulse',fix:0.6,hit:0.002,at:0.12,modes:[[820,8,0.03,0.14]]},{wave:'impulse',fix:0.7,hit:0.002,at:0.2,modes:[[1100,8,0.03,0.1]]},{wave:'impulse',fix:0.3,hit:0.002,at:0.31,modes:[[690,8,0.03,0.08]]},
    {wave:'sine',f0:220,dur:2.2,att:0.25,vol:0.16},{wave:'sine',f0:223,dur:2.2,att:0.28,vol:0.14},{wave:'sine',f0:330,dur:2,att:0.3,vol:0.16},{wave:'sine',f0:334,dur:2,att:0.3,vol:0.14},{wave:'sine',f0:523,dur:1.5,att:0.35,vol:0.05}]},
  // Picked 21:54: howl B, charge A, squeal A, now in SOUNDS; claws, squeaks and landing dropped (not needed).
  // ---- Round 2 (Dec 14 21:28): Greyfang's howl, the boar's charge, Gnawbone's squeal and his rats climbing out. Two takes each.
  // Greyfang's howl, on his head-thrown-back pose (~0.9 s). A · a clear, lonely howl: rises, holds, falls away
  howl_a:{vol:0.215,rev:0.3,layers:[
    {wave:'triangle',f0:300,f1:520,drop:0.28,dur:0.35,att:0.2,vol:0.45},{wave:'triangle',f0:520,f1:545,drop:0.5,dur:0.55,att:0.16,vol:0.5,at:0.24,vib:[5,18]},
    {wave:'triangle',f0:545,f1:330,drop:0.75,dur:0.6,att:0.2,vol:0.42,at:0.72,vib:[5,25]},
    {wave:'sine',f0:1040,f1:1090,drop:0.5,dur:0.6,att:0.16,vol:0.1,at:0.24,vib:[5,18]},{wave:'noise',bp:900,q:3,dur:0.6,att:0.3,vol:0.07}]},
  // B · an old scarred wolf: a growl that breaks open into a lower, rougher howl
  howl_b:{vol:0.264,rev:0.24,layers:[
    {wave:'sawtooth',f0:110,f1:190,drop:0.22,dur:0.2,att:0.08,vol:0.5,bp:560,q:1.4,drive:3,trem:[27,0.8]},
    {wave:'sawtooth',f0:215,f1:395,drop:0.22,dur:0.35,att:0.16,vol:0.35,at:0.1,bp:800,q:1.6,drive:1.5,trem:[31,0.35]},
    {wave:'triangle',f0:395,f1:410,drop:0.5,dur:0.6,att:0.14,vol:0.5,at:0.3,vib:[5,22]},{wave:'sawtooth',f0:395,f1:410,drop:0.5,dur:0.5,att:0.14,vol:0.2,at:0.3,bp:900,q:2,vib:[5,22],trem:[29,0.3]},
    {wave:'triangle',f0:410,f1:235,drop:0.7,dur:0.55,att:0.18,vol:0.42,at:0.75,vib:[4,30]}]},
  // The boar's charge: one hoofbeat per stride while he's really running (so a root stops the sound), then the hit.
  // A · light quick hooves on dirt + a solid thump · B · heavier pounding hooves with grit + a thump and a grunt
  hoof_a:{vol:0.294,rev:0.04,layers:[{wave:'sine',f0:330,f1:150,drop:0.05,dur:0.08,att:0.003,vol:0.5},{wave:'noise',bp:600,q:1,dur:0.035,att:0.002,vol:0.35}]},
  hoof_b:{vol:0.208,rev:0.05,layers:[{wave:'sine',f0:340,f1:140,drop:0.07,dur:0.11,att:0.003,vol:0.6},{wave:'noise',bp:520,q:1,dur:0.05,att:0.002,vol:0.5},{wave:'noise',lp:800,dur:0.06,att:0.002,vol:0.5,drive:2},{wave:'noise',bp:1700,q:1.2,dur:0.05,att:0.01,vol:0.1,at:0.04}]},
  ram_a:{vol:0.489,rev:0.06,layers:[{wave:'noise',bp:560,q:0.8,dur:0.09,vol:0.8,drive:2},{wave:'sine',f0:330,f1:130,drop:0.1,dur:0.14,vol:0.5},{wave:'impulse',fix:0.31,hit:0.004,modes:[[420,8,0.08,0.5],[900,10,0.05,0.3]]}]},
  ram_b:{vol:0.366,rev:0.08,layers:[{wave:'noise',bp:480,q:0.7,dur:0.13,vol:0.9,drive:2.5},{wave:'sine',f0:290,f1:110,drop:0.12,dur:0.2,vol:0.55},{wave:'impulse',fix:0.31,hit:0.004,modes:[[380,8,0.1,0.5],[760,10,0.06,0.3]]},
    {wave:'sawtooth',f0:190,f1:125,drop:0.16,dur:0.2,att:0.015,vol:0.45,at:0.05,bp:700,q:1.3,drive:3,trem:[20,0.6]}]},
  // Gnawbone's squeal. A · one long rising-falling shriek from a huge rat · B · a ragged screech of three bursts over a growl
  squeal_a:{vol:0.166,rev:0.14,layers:[
    {wave:'triangle',f0:900,f1:1650,drop:0.16,dur:0.25,att:0.03,vol:0.5,vib:[24,70]},{wave:'triangle',f0:1650,f1:820,drop:0.5,dur:0.5,att:0.04,vol:0.5,at:0.14,vib:[19,90]},
    {wave:'sawtooth',f0:1650,f1:820,drop:0.5,dur:0.45,att:0.04,vol:0.14,at:0.14,bp:1400,q:2,vib:[19,90]},{wave:'noise',bp:1800,q:2,dur:0.4,att:0.06,vol:0.12,at:0.1,trem:[30,0.7]}]},
  squeal_b:{vol:0.283,rev:0.12,layers:[
    {wave:'sawtooth',f0:105,f1:150,drop:0.4,dur:0.5,att:0.06,vol:0.5,bp:520,q:1.4,drive:3,trem:[26,0.8]},
    {wave:'sawtooth',f0:700,f1:1250,drop:0.07,dur:0.13,att:0.01,vol:0.4,bp:1200,q:1.5,drive:1.5,vib:[30,90]},{wave:'sawtooth',f0:780,f1:1380,drop:0.07,dur:0.14,att:0.01,vol:0.42,at:0.17,bp:1300,q:1.5,drive:1.5,vib:[30,90]},
    {wave:'sawtooth',f0:1400,f1:620,drop:0.36,dur:0.36,att:0.015,vol:0.45,at:0.35,bp:1200,q:1.4,drive:1.5,vib:[22,110]}]},
  // His rats climbing out of the wall: A · claws scrabbling on stone (one scratch at a time, on the climb) · B · the same with little squeaks
  claw:{vol:0.891,rev:0.1,layers:[{wave:'noise',bp:2300,bp1:1600,fdur:0.05,q:2.5,dur:0.045,att:0.004,vol:0.4,trem:[70,0.8]},{wave:'impulse',fix:0.31,hit:0.002,modes:[[1900,14,0.02,0.3]]}]},
  claw_eek:{vol:0.822,rev:0.1,layers:[{wave:'noise',bp:2300,bp1:1600,fdur:0.05,q:2.5,dur:0.045,att:0.004,vol:0.4,trem:[70,0.8]},{wave:'impulse',fix:0.31,hit:0.002,modes:[[1900,14,0.02,0.3]]},
    {wave:'triangle',f0:1900,f1:2500,drop:0.03,dur:0.05,att:0.004,vol:0.09,at:0.02,vib:[38,60]}]},
  rat_land:{vol:0.473,rev:0.06,layers:[{wave:'noise',lp:900,dur:0.05,vol:0.4},{wave:'sine',f0:320,f1:170,drop:0.05,dur:0.06,vol:0.3},{wave:'impulse',fix:0.31,hit:0.002,at:0.05,modes:[[1900,14,0.02,0.25]]},{wave:'impulse',fix:0.31,hit:0.002,at:0.1,p:1.1,modes:[[1900,14,0.02,0.2]]}]},
  // Picked 22:37: Bone Throw B, head rip A, bats B, wail B + dead_rise, now in SOUNDS (bone_fly, bone_hit, king_rip, king_bats, bride_wail, dead_rise).
  // ---- Round 3 (Dec 14 22:17): the Skeleton King's Bone Throw, head rip and bats, the Weeping Bride's wail. Two takes each.
  // Bone Throw. A · silent in the air, one hard bony knock on you
  bone_hit_a:{vol:1.039,rev:0.06,layers:[{wave:'noise',bp:520,q:0.9,dur:0.05,vol:0.6,drive:2},{wave:'sine',f0:300,f1:150,drop:0.06,dur:0.08,vol:0.35},
    {wave:'impulse',fix:0.31,hit:0.004,modes:[[640,9,0.09,0.6],[1080,12,0.06,0.4],[1900,14,0.03,0.15]]}]},
  // B · you hear it tumble end over end (three quick flutters), then it cracks and the splinters skitter
  bone_fly_b:{vol:2.030,rev:0.04,layers:[{wave:'noise',bp:480,q:2.2,dur:0.045,att:0.02,vol:0.4},{wave:'noise',bp:560,q:2.2,dur:0.045,att:0.02,vol:0.5,at:0.1},{wave:'noise',bp:640,q:2.2,dur:0.045,att:0.02,vol:0.6,at:0.2}]},
  bone_hit_b:{vol:1.461,rev:0.08,layers:[{wave:'noise',bp:1200,q:0.8,dur:0.03,vol:0.6,drive:2},{wave:'impulse',fix:0.31,hit:0.003,modes:[[900,9,0.07,0.6],[1700,12,0.05,0.45]]},
    {wave:'impulse',fix:0.31,hit:0.002,at:0.07,p:1.1,modes:[[1500,14,0.03,0.3],[2300,16,0.02,0.2]]},{wave:'impulse',fix:0.31,hit:0.002,at:0.13,p:0.9,modes:[[1500,14,0.03,0.22],[2300,16,0.02,0.14]]},
    {wave:'impulse',fix:0.31,hit:0.002,at:0.21,p:1.2,modes:[[1500,14,0.03,0.14],[2300,16,0.02,0.09]]}]},
  // Head rip, as the skull comes off (0.46 s of rip). A · gruesome: the neck cracks, something tears, a last snap as it comes free
  rip_a:{vol:1.184,rev:0.1,layers:[{wave:'impulse',fix:0.31,hit:0.005,modes:[[430,8,0.1,0.6],[900,10,0.07,0.5],[1600,12,0.04,0.25]]},{wave:'noise',lp:500,dur:0.06,vol:0.5,drive:2.5},
    {wave:'impulse',fix:0.31,hit:0.003,at:0.06,p:1.2,modes:[[900,10,0.05,0.4],[1600,12,0.03,0.2]]},
    {wave:'noise',bp:520,bp1:1300,fdur:0.28,q:1.6,dur:0.24,att:0.06,vol:0.6,at:0.08,drive:2,trem:[44,1]},{wave:'sawtooth',f0:70,f1:120,drop:0.28,dur:0.22,att:0.06,vol:0.25,at:0.08,bp:600,q:1.5,drive:3,trem:[37,0.9]},
    {wave:'impulse',fix:0.31,hit:0.005,at:0.36,modes:[[520,8,0.1,0.6],[1100,10,0.06,0.45]]},{wave:'noise',bp:800,q:0.8,dur:0.04,vol:0.4,at:0.36}]},
  // B · funny: a short dry twist, then a fat cork pop and a hollow wobble, the big brother of his idle pop
  rip_b:{vol:0.572,rev:0.08,layers:[{wave:'impulse',fix:0.31,hit:0.002,modes:[[720,10,0.04,0.2],[1250,12,0.03,0.12]]},{wave:'impulse',fix:0.31,hit:0.002,at:0.05,p:1.1,modes:[[720,10,0.04,0.22],[1250,12,0.03,0.14]]},
    {wave:'impulse',fix:0.31,hit:0.003,at:0.12,modes:[[600,8,0.06,0.5],[1100,10,0.04,0.3]]},{wave:'sine',f0:240,f1:880,drop:0.06,dur:0.08,att:0.003,vol:0.7,at:0.12},{wave:'noise',bp:900,q:1,dur:0.02,vol:0.35,at:0.12},
    {wave:'sine',f0:420,f1:350,drop:0.25,dur:0.28,att:0.01,vol:0.22,at:0.2,vib:[13,110]}]},
  // Bats out of the neck. A · a burst of leathery wings, thinning as they spread · B · the same wings with thin shrieks on top
  bats_a:{vol:1.187,rev:0.1,layers:[{wave:'noise',bp:700,q:1.3,dur:0.8,att:0.04,vol:0.5,trem:[17,1]},{wave:'noise',bp:900,q:1.3,dur:0.7,att:0.05,vol:0.4,at:0.05,trem:[21,1]},{wave:'noise',bp:560,q:1.4,dur:0.6,att:0.05,vol:0.4,at:0.1,trem:[14,1]}]},
  bats_b:{vol:0.790,rev:0.12,layers:[{wave:'noise',bp:700,q:1.3,dur:0.75,att:0.04,vol:0.45,trem:[17,1]},{wave:'noise',bp:900,q:1.3,dur:0.65,att:0.05,vol:0.35,at:0.05,trem:[21,1]},
    {wave:'triangle',f0:2100,f1:2700,drop:0.05,dur:0.08,att:0.008,vol:0.14,at:0.06,vib:[34,80]},{wave:'triangle',f0:2500,f1:1900,drop:0.09,dur:0.1,att:0.008,vol:0.14,at:0.2,vib:[30,90]},{wave:'triangle',f0:1800,f1:2400,drop:0.06,dur:0.09,att:0.008,vol:0.11,at:0.36,vib:[34,80]},{wave:'triangle',f0:2300,f1:1700,drop:0.1,dur:0.11,att:0.008,vol:0.08,at:0.55,vib:[30,90]}]},
  // The Weeping Bride's Wail (half health). A · mournful: one long voice climbs, holds and sinks away, a breath under it
  wail_a:{vol:0.213,rev:0.3,layers:[{wave:'sine',f0:420,f1:760,drop:0.35,dur:0.45,att:0.18,vol:0.4,vib:[5,30]},{wave:'sine',f0:760,f1:800,drop:0.4,dur:0.6,att:0.2,vol:0.45,at:0.28,vib:[5.5,45]},{wave:'triangle',f0:800,f1:390,drop:0.95,dur:0.9,att:0.2,vol:0.34,at:0.75,vib:[5,60]},
    {wave:'sine',f0:1520,f1:1600,drop:0.4,dur:0.6,att:0.2,vol:0.07,at:0.28,vib:[5.5,45]},{wave:'noise',bp:1000,q:3,dur:1.2,att:0.3,vol:0.08}]},
  // B · a scream: it breaks upward fast, two sour voices rubbing together, rough at the edge, and cracks as it falls
  wail_b:{vol:0.292,rev:0.24,layers:[{wave:'triangle',f0:520,f1:1180,drop:0.16,dur:0.22,att:0.05,vol:0.4,vib:[7,40]},{wave:'triangle',f0:1180,f1:1120,drop:0.5,dur:0.55,att:0.08,vol:0.36,at:0.14,vib:[7,55]},{wave:'triangle',f0:1245,f1:1170,drop:0.5,dur:0.55,att:0.08,vol:0.26,at:0.16,vib:[6,60]},
    {wave:'sawtooth',f0:1180,f1:1120,drop:0.5,dur:0.5,att:0.08,vol:0.16,at:0.14,bp:1300,q:1.6,trem:[33,0.7]},{wave:'triangle',f0:1120,f1:470,drop:0.55,dur:0.55,att:0.06,vol:0.32,at:0.68,vib:[9,120]}]},
  // Optional, under the wail: the ground breaking open as the two dead come up
  dead_rise:{vol:0.321,rev:0.06,layers:[{wave:'noise',lp:700,lp1:350,fdur:0.5,dur:0.55,att:0.05,vol:0.6,drive:2,trem:[13,0.9]},{wave:'noise',bp:900,q:1.2,dur:0.4,att:0.04,vol:0.2,at:0.08,trem:[23,1]},{wave:'sine',f0:150,f1:85,drop:0.2,dur:0.3,att:0.02,vol:0.4}]},
  // Retired 22:37: the King's crown landing (the skull crunches under it, so it never hits the floor)
  // the crown: smaller, lighter and higher than the sword, with a quick little rattle as it settles
  king_crown:{vol:0.799,rev:0.14,max:1,gap:0.3,jit:0.02,layers:[
    {wave:'impulse',fix:0.41,hit:0.002,ring:0.35,modes:[[1480,30,0.16,0.28],[2230,36,0.2,0.22],[3150,36,0.1,0.08]]},
    {wave:'impulse',fix:0.41,hit:0.002,ring:0.3,at:0.11,modes:[[1540,30,0.1,0.16],[2310,36,0.12,0.13]]},
    {wave:'impulse',fix:0.41,hit:0.002,ring:0.3,at:0.18,modes:[[1500,30,0.08,0.1],[2260,36,0.09,0.08]]},
    {wave:'impulse',fix:0.41,hit:0.002,ring:0.3,at:0.23,modes:[[1520,30,0.06,0.06],[2280,36,0.07,0.05]]}]},
  // Picked Dec 14 23:14: grasp B, wake B, ash A, shade B, now in SOUNDS (prior_grasp, candle_wake, ash_bolt, shadow_bolt).
  // ---- Round 4 (Dec 14 22:52): the Drowned Prior's hands, Malrec's Candle Wake, the cult's Ash Bolt and the Acolyte's Shadow Bolt.
  // Grasp of the Deep, as the hands come up. A · the water bursts open in three places, then sucks back down
  grasp_a:{vol:0.533,rev:0.14,layers:[{wave:'noise',bp:700,bp1:1300,fdur:0.1,q:0.9,dur:0.2,att:0.01,vol:0.6},{wave:'sine',f0:190,f1:420,drop:0.1,dur:0.12,att:0.01,vol:0.35},
    {wave:'noise',bp:900,bp1:1600,fdur:0.1,q:1,dur:0.16,att:0.01,vol:0.45,at:0.09},{wave:'sine',f0:240,f1:520,drop:0.09,dur:0.1,att:0.01,vol:0.25,at:0.1},{wave:'noise',bp:780,bp1:1400,fdur:0.1,q:1,dur:0.18,att:0.01,vol:0.4,at:0.2},
    {wave:'sine',f0:420,f1:130,drop:0.4,dur:0.35,att:0.06,vol:0.28,at:0.34,vib:[9,120]},{wave:'noise',bp:800,bp1:260,fdur:0.45,q:2,dur:0.4,att:0.08,vol:0.3,at:0.34}]},
  // B · the drowned: the same burst, smaller, under a groan of several drowned voices that drags down
  grasp_b:{vol:0.896,rev:0.24,layers:[{wave:'noise',bp:760,bp1:1400,fdur:0.1,q:1,dur:0.18,att:0.01,vol:0.5},{wave:'sine',f0:200,f1:440,drop:0.1,dur:0.1,att:0.01,vol:0.25},
    {wave:'sawtooth',f0:128,f1:96,drop:0.9,dur:0.8,att:0.16,vol:0.35,bp:480,q:3,at:0.05,vib:[4,60]},{wave:'sawtooth',f0:152,f1:108,drop:0.9,dur:0.8,att:0.2,vol:0.28,bp:560,q:3.5,at:0.1,vib:[5,70]},{wave:'sawtooth',f0:191,f1:137,drop:0.9,dur:0.7,att:0.22,vol:0.2,bp:780,q:4,at:0.14,vib:[4.4,80]},
    {wave:'noise',bp:520,q:3,dur:0.7,att:0.2,vol:0.16,at:0.1,trem:[11,0.9]}]},
  // Candle Wake, on his pose: sparks cross 0.26-0.62 s, the flame stretches 0.56 s, the wisp tears free 0.94 s.
  // A · tiny ember chimes cross the room, then the candle flares with a warm puff and a snap as the wisp tears off
  wake_a:{vol:0.490,rev:0.2,layers:[{wave:'triangle',f0:1180,dur:0.14,att:0.004,vol:0.16,at:0.27},{wave:'triangle',f0:1400,dur:0.14,att:0.004,vol:0.16,at:0.38},{wave:'triangle',f0:1570,dur:0.16,att:0.004,vol:0.16,at:0.49},
    {wave:'noise',bp:520,bp1:1100,fdur:0.35,q:1.3,dur:0.22,att:0.26,vol:0.4,at:0.57,trem:[26,0.5]},{wave:'sine',f0:196,f1:294,drop:0.35,dur:0.25,att:0.25,vol:0.22,at:0.57},
    {wave:'impulse',fix:0.31,hit:0.002,at:0.93,modes:[[1300,10,0.04,0.4],[2300,12,0.03,0.3]]},{wave:'noise',bp:1400,q:1,dur:0.08,att:0.004,vol:0.3,at:0.93},{wave:'impulse',fix:0.5,hit:0.002,at:1.01,modes:[[2100,10,0.02,0.2]]}]},
  // B · a low whispered prayer calls it, the wick spits and catches, and the wisp lets out a thin little cry
  wake_b:{vol:0.652,rev:0.26,layers:[{wave:'sawtooth',f0:98,f1:92,drop:0.6,dur:0.4,att:0.1,vol:0.32,bp:520,bp1:760,fdur:0.4,q:4,at:0.1,trem:[7,0.8]},{wave:'noise',bp:1700,bp1:1100,fdur:0.4,q:3,dur:0.35,att:0.08,vol:0.18,at:0.12,trem:[8,1]},
    {wave:'impulse',fix:0.31,hit:0.002,at:0.58,modes:[[1700,9,0.02,0.35]]},{wave:'impulse',fix:0.47,hit:0.002,at:0.66,p:0.8,modes:[[1700,9,0.02,0.35]]},{wave:'impulse',fix:0.6,hit:0.002,at:0.71,p:1.2,modes:[[1700,9,0.02,0.3]]},{wave:'impulse',fix:0.22,hit:0.003,at:0.8,p:0.7,modes:[[1700,9,0.03,0.4]]},
    {wave:'sine',f0:720,f1:1250,drop:0.16,dur:0.28,att:0.05,vol:0.2,at:0.92,vib:[8,50]},{wave:'noise',bp:1300,q:2,dur:0.2,att:0.03,vol:0.14,at:0.92}]},
  // Ash Bolt, as it fires. A · a hot spit: a sharp crack and sparks · B · a heavy ember: a dull thump with grit raining off it
  ash_a:{vol:1.084,rev:0.06,layers:[{wave:'noise',bp:1900,bp1:900,fdur:0.1,q:1,dur:0.1,att:0.003,vol:0.6},{wave:'impulse',fix:0.31,hit:0.003,modes:[[1100,8,0.05,0.5],[2000,10,0.03,0.35]]},
    {wave:'impulse',fix:0.45,hit:0.002,at:0.07,modes:[[2100,9,0.02,0.3]]},{wave:'impulse',fix:0.6,hit:0.002,at:0.12,p:0.8,modes:[[2100,9,0.02,0.25]]},{wave:'impulse',fix:0.2,hit:0.002,at:0.19,p:1.2,modes:[[2100,9,0.02,0.16]]}]},
  ash_b:{vol:0.504,rev:0.08,layers:[{wave:'noise',bp:430,q:0.8,dur:0.12,att:0.004,vol:0.7,drive:2},{wave:'sine',f0:260,f1:120,drop:0.09,dur:0.14,att:0.004,vol:0.45},{wave:'noise',bp:1200,bp1:700,fdur:0.3,q:1.4,dur:0.3,att:0.02,vol:0.28,at:0.05,trem:[38,1]}]},
  // Shadow Bolt. A · a hollow pulse that drops away under you · B · a whisper torn open: breathy, sour, quick
  shade_a:{vol:0.264,rev:0.2,layers:[{wave:'sine',f0:330,f1:120,drop:0.28,dur:0.34,att:0.008,vol:0.55},{wave:'triangle',f0:349,f1:127,drop:0.28,dur:0.3,att:0.008,vol:0.3},{wave:'noise',bp:420,q:1.4,dur:0.14,att:0.005,vol:0.35}]},
  shade_b:{vol:1.866,rev:0.22,layers:[{wave:'noise',bp:1500,bp1:600,fdur:0.22,q:2.6,dur:0.22,att:0.012,vol:0.5,trem:[29,0.8]},{wave:'sawtooth',f0:208,f1:139,drop:0.25,dur:0.26,att:0.01,vol:0.3,bp:700,q:2.5,trem:[31,0.6]},{wave:'sawtooth',f0:220,f1:147,drop:0.25,dur:0.26,att:0.01,vol:0.26,bp:980,q:3}]},
  // Picked 23:44: Mend A, Ember Brand B + the sparks, Fire Ring B, the Prior A, the Bellringer A, the gravedigger A, now in SOUNDS.
  // ---- Round 5 (Dec 14 23:30): the menders' Mend, the Acolyte's Ember Brand, the great ash wisp's Fire Ring, the bosses vanishing.
  // Mend, as the heal lands. A · a dark hymn: two low voices step up together and settle on the wound, a breath under them
  mend_a:{vol:0.629,rev:0.26,layers:[{wave:'sawtooth',f0:196,f1:220,drop:0.12,dur:0.5,att:0.06,vol:0.34,bp:560,bp1:840,fdur:0.3,q:3.5,vib:[5,18]},{wave:'sawtooth',f0:294,f1:330,drop:0.12,dur:0.5,att:0.08,vol:0.26,bp:760,bp1:1050,fdur:0.3,q:3.5,at:0.03,vib:[4.6,20]},
    {wave:'triangle',f0:440,f1:440,dur:0.55,att:0.12,vol:0.16,at:0.14,vib:[5,14]},{wave:'noise',bp:1500,q:2.5,dur:0.4,att:0.12,vol:0.1,at:0.05}]},
  // B · the fen knits it shut: four wet stitches pulling tighter and closer together, then one hollow reed note
  mend_b:{vol:0.472,rev:0.14,layers:[{wave:'noise',bp:520,bp1:1000,fdur:0.06,q:1.6,dur:0.07,att:0.012,vol:0.55},{wave:'noise',bp:600,bp1:1150,fdur:0.05,q:1.6,dur:0.06,att:0.01,vol:0.52,at:0.13},{wave:'noise',bp:700,bp1:1300,fdur:0.05,q:1.6,dur:0.05,att:0.008,vol:0.48,at:0.23},{wave:'noise',bp:820,bp1:1500,fdur:0.04,q:1.6,dur:0.05,att:0.006,vol:0.44,at:0.31},
    {wave:'impulse',fix:0.31,hit:0.003,at:0.33,modes:[[620,9,0.05,0.35]]},{wave:'triangle',f0:392,f1:388,drop:0.3,dur:0.42,att:0.05,vol:0.3,at:0.34,vib:[5,16]},{wave:'triangle',f0:1176,f1:1164,drop:0.3,dur:0.25,att:0.05,vol:0.06,at:0.34},{wave:'noise',bp:1200,q:3,dur:0.25,att:0.05,vol:0.08,at:0.34}]},
  // Ember Brand. Optional: the ring catching, sparks running round it as it is drawn (you can still step out)
  brand_lit:{vol:0.714,rev:0.05,layers:[0,0.045,0.085,0.13,0.17,0.22,0.26].map((t,i)=>({wave:'impulse',fix:[0.31,0.47,0.6,0.22,0.41,0.55,0.35][i],hit:0.002,at:t,p:[1,0.85,1.1,0.95,1.2,0.9,1.25][i],modes:[[1500,9,0.025,0.34],[2500,10,0.015,0.16]]}))},
  // the burst. A · the ground erupts: a deep thump, a short roar of fire, embers pattering down
  brand_a:{vol:0.660,rev:0.08,layers:[{wave:'sine',f0:360,f1:170,drop:0.12,dur:0.18,att:0.004,vol:0.22},{wave:'noise',bp:560,q:0.8,dur:0.15,att:0.004,vol:0.8,drive:2.5},{wave:'noise',bp:900,bp1:480,fdur:0.4,q:1,dur:0.4,att:0.02,vol:0.45,at:0.04,drive:1.5,trem:[31,0.9]},
    {wave:'impulse',fix:0.45,hit:0.002,at:0.24,modes:[[1700,9,0.025,0.3]]},{wave:'impulse',fix:0.6,hit:0.002,at:0.33,p:0.8,modes:[[1700,9,0.025,0.26]]},{wave:'impulse',fix:0.2,hit:0.002,at:0.39,p:1.2,modes:[[1700,9,0.025,0.2]]},{wave:'impulse',fix:0.5,hit:0.002,at:0.52,p:0.95,modes:[[1700,9,0.025,0.15]]}]},
  // B · a branding iron: it stamps down, then the ground sears and spits as it burns out
  brand_b:{vol:0.900,rev:0.08,layers:[{wave:'impulse',fix:0.31,hit:0.004,modes:[[430,12,0.1,0.55],[780,14,0.07,0.35]]},{wave:'sine',f0:400,f1:210,drop:0.06,dur:0.09,att:0.003,vol:0.14},{wave:'noise',bp:2300,bp1:1500,fdur:0.5,q:1.3,dur:0.5,att:0.008,vol:0.6,at:0.02,trem:[43,0.75]},
    {wave:'impulse',fix:0.47,hit:0.002,at:0.14,modes:[[2100,9,0.02,0.3]]},{wave:'impulse',fix:0.6,hit:0.002,at:0.22,p:0.85,modes:[[2100,9,0.02,0.3]]},{wave:'impulse',fix:0.22,hit:0.002,at:0.27,p:1.15,modes:[[2100,9,0.02,0.22]]},{wave:'impulse',fix:0.5,hit:0.002,at:0.4,p:0.9,modes:[[2100,9,0.02,0.16]]}]},
  // The great ash wisp's Fire Ring bursting. A · lamp oil catching: one soft, wide, deep whump that flutters out
  ring_a:{vol:0.601,rev:0.14,layers:[{wave:'sine',f0:340,f1:150,drop:0.2,dur:0.28,att:0.015,vol:0.2},{wave:'noise',bp:480,bp1:760,fdur:0.1,q:0.9,dur:0.24,att:0.02,vol:0.85,drive:2},{wave:'noise',bp:780,q:1.1,dur:0.45,att:0.03,vol:0.5,at:0.1,trem:[19,1]}]},
  // B · the wisp cries out as it lets go: its own thin voice, then a spray of sparks
  ring_b:{vol:0.489,rev:0.12,layers:[{wave:'sine',f0:640,f1:1380,drop:0.11,dur:0.16,att:0.02,vol:0.32,vib:[14,60]},{wave:'triangle',f0:1380,f1:560,drop:0.34,dur:0.3,att:0.01,vol:0.24,at:0.12,vib:[17,90]},{wave:'noise',bp:520,q:0.9,dur:0.12,att:0.005,vol:0.7,at:0.1,drive:2},{wave:'sine',f0:330,f1:170,drop:0.1,dur:0.14,att:0.005,vol:0.16,at:0.1},
    {wave:'impulse',fix:0.31,hit:0.002,at:0.18,modes:[[1900,9,0.02,0.34]]},{wave:'impulse',fix:0.47,hit:0.002,at:0.23,p:0.8,modes:[[1900,9,0.02,0.32]]},{wave:'impulse',fix:0.6,hit:0.002,at:0.27,p:1.2,modes:[[1900,9,0.02,0.3]]},{wave:'impulse',fix:0.22,hit:0.002,at:0.34,p:0.9,modes:[[1900,9,0.02,0.24]]},{wave:'impulse',fix:0.5,hit:0.002,at:0.43,p:1.1,modes:[[1900,9,0.02,0.16]]}]},
  // The Drowned Prior leaving: his mouth opens at 0.1 s, he sinks from 0.65 s, the water shuts over him at 0.95 s.
  // A · one long drowned wail that goes under with him: it sags, the water muffles it, then closes with a low gulp
  pgone_a:{vol:1.021,rev:0.28,layers:[{wave:'sawtooth',f0:260,f1:330,drop:0.2,dur:0.6,att:0.1,vol:0.36,at:0.08,bp:900,bp1:760,fdur:0.5,q:2.6,vib:[5,45]},{wave:'sawtooth',f0:268,f1:341,drop:0.2,dur:0.55,att:0.12,vol:0.22,at:0.1,bp:1500,bp1:1100,fdur:0.5,q:4,vib:[5.6,50]},
    {wave:'sawtooth',f0:330,f1:165,drop:0.85,dur:0.5,att:0.3,vol:0.4,at:0.26,bp:860,bp1:360,fdur:0.75,q:2.2,vib:[5,60]},{wave:'sine',f0:460,f1:210,drop:0.16,dur:0.18,att:0.02,vol:0.26,at:0.97},{wave:'noise',bp:520,bp1:260,fdur:0.25,q:1.1,dur:0.26,att:0.03,vol:0.42,at:0.94}]},
  // B · the drowned take him: the voices from his hands groan together, the water drags down hard and slaps shut
  pgone_b:{vol:1.330,rev:0.24,layers:[{wave:'sawtooth',f0:128,f1:100,drop:0.9,dur:0.75,att:0.14,vol:0.36,at:0.08,bp:480,q:3,vib:[4,60]},{wave:'sawtooth',f0:171,f1:120,drop:0.9,dur:0.75,att:0.18,vol:0.28,at:0.12,bp:620,q:3.5,vib:[5,70]},{wave:'sawtooth',f0:215,f1:140,drop:0.9,dur:0.65,att:0.2,vol:0.2,at:0.16,bp:860,q:4,vib:[4.4,80]},
    {wave:'noise',bp:900,bp1:280,fdur:0.35,q:1.8,dur:0.2,att:0.2,vol:0.4,at:0.62,trem:[13,0.6]},{wave:'noise',bp:700,q:0.9,dur:0.18,att:0.015,vol:0.45,at:0.94},{wave:'sine',f0:440,f1:190,drop:0.14,dur:0.15,att:0.006,vol:0.2,at:0.95}]},
  // The Bellringer leaving: he howls at 0.08 s, slams the bell at 0.42 s (its own sound, boss_toll), melts away 0.9-1.3 s.
  // A · a hoarse howl cut off by the bell, then he comes apart like cold ash, dry flakes thinning to nothing
  bgone_a:{vol:1.241,rev:0.2,layers:[{wave:'sawtooth',f0:120,f1:205,drop:0.14,dur:0.2,att:0.05,vol:0.5,at:0.06,bp:640,bp1:900,fdur:0.2,q:1.7,drive:2.5,trem:[27,0.6]},{wave:'sawtooth',f0:124,f1:211,drop:0.14,dur:0.2,att:0.06,vol:0.26,at:0.06,bp:1350,q:3},
    {wave:'noise',bp:1500,bp1:900,fdur:0.5,q:1.5,dur:0.42,att:0.1,vol:0.34,at:0.86,trem:[37,1]},{wave:'noise',bp:700,q:1.4,dur:0.35,att:0.08,vol:0.24,at:0.88,trem:[23,1]}]},
  // B · the same howl, then the dark takes him: his voice falls away from you, hollow and far off
  bgone_b:{vol:1.021,rev:0.42,layers:[{wave:'sawtooth',f0:120,f1:205,drop:0.14,dur:0.2,att:0.05,vol:0.5,at:0.06,bp:640,bp1:900,fdur:0.2,q:1.7,drive:2.5,trem:[27,0.6]},{wave:'sawtooth',f0:124,f1:211,drop:0.14,dur:0.2,att:0.06,vol:0.26,at:0.06,bp:1350,q:3},
    {wave:'sawtooth',f0:230,f1:125,drop:0.7,dur:0.6,att:0.08,vol:0.4,at:0.84,bp:950,bp1:460,fdur:0.6,q:2.4,vib:[4.5,50]},{wave:'triangle',f0:460,f1:250,drop:0.7,dur:0.5,att:0.1,vol:0.1,at:0.86,vib:[4.5,50]}]},
  // Townsfolk voices (VB1), first test on the gravedigger: played as his line comes up in the talk panel.
  // One mumbled syllable: an old, gravelly voice through a vowel. TALK_MUMBLE strings them into a few made-up words.
  dig_syl:{vol:0.900,rev:0.05,layers:[{wave:'sawtooth',f0:128,f1:114,drop:0.07,dur:0.075,att:0.014,vol:0.5,bp:560,bp1:760,fdur:0.07,q:2.6,drive:1.5,trem:[38,0.35]},{wave:'sawtooth',f0:129,f1:115,drop:0.07,dur:0.065,att:0.014,vol:0.3,bp:1180,bp1:980,fdur:0.07,q:4}]},
  // B · one gruff "hrrm" and nothing else
  dig_hrm:{vol:0.975,rev:0.06,layers:[{wave:'sawtooth',f0:104,f1:122,drop:0.12,dur:0.15,att:0.03,vol:0.5,bp:480,bp1:700,fdur:0.15,q:2.2,drive:2,trem:[27,0.7]},{wave:'sawtooth',f0:122,f1:92,drop:0.26,dur:0.25,att:0.03,vol:0.42,at:0.17,bp:620,bp1:400,fdur:0.25,q:2.4,drive:1.5,trem:[24,0.5]},{wave:'sawtooth',f0:122,f1:92,drop:0.26,dur:0.2,att:0.03,vol:0.14,at:0.17,bp:1150,q:4}]}
};
// [seconds from the start, pitch]: two short "words" and a last one that sinks
const TALK_MUMBLE=[[0,1],[0.12,1.14],[0.23,0.94],[0.42,1.08],[0.54,1.2],[0.66,0.98],[0.79,0.84]];
// The graveyard tower's bell, drafts (owner, Dec 15 15:01: the sound must line up with the swing; leaning to more rings, shorter).
// Same note as the live toll (amb_gy_bell); what changes is how long each ring lasts and how many there are. gap = one swing.
const BELL_TAKES=(()=>{const ring=(k,lp,hit)=>({vol:0.1638,rev:0.12+0.07*k*3,layers:[{wave:'noise',lp:1100,att:0.004,dur:0.05,vol:hit},
  {wave:'impulse',fix:0.41,hit:0.003,ring:0.5,lp:lp,modes:[[196,40,3*k,0.05],[392,70,2.6*k,0.12],[394,70,2.6*k,0.08],[467,70,2*k,0.1],[588,70,1.6*k,0.05],[784,80,2.2*k,0.09],[1040,80,0.9*k,0.03]]}]});
  return{quick:{n:7,gap:0.8,lead:1.3,snd:ring(0.35,1900,0.1)},middle:{n:5,gap:1.2,lead:1.7,snd:ring(0.6,1600,0.08)},slow:{n:3,gap:2.1,lead:2.5,snd:ring(1,1400,0.06)}}})();
