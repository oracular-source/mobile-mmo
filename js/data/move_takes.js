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
};
