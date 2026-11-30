// Sound recipes (numbers only): every sound is built in the browser from these by js/audio.js, no audio files.
// v0.257 take B (owner: v0.256 "sounds like Pong, too clicky"): noise leads, tones only support; each hit is
// transient (the contact) + body (the weight, with soft distortion so phone speakers carry it) + room echo.
// Layer fields are described in js/audio.js (sfxLayer). Per sound: vol (level), rev (room echo send), echo [delay s,
// feedback, wet], max copies at once, gap (min s between plays), jit (random pitch ±), cd (longer anti-spam cooldown).
// Phone speakers: keep the energy 200 Hz–3 kHz; "weight" comes from a fast pitch drop + distortion, not deep bass.
const SFX_BASE=0.5;                 // overall level before the player's volume setting
const SFX_MODE=2;                   // ringing filters let little through, so their gain is scaled by Q times this
const SFX_ROOM={len:0.4,lp:3000};   // the shared room echo: length in s, darkened above lp Hz
const SOUNDS={
  // Blade (sword, dagger, axe): a sharp tick, a short swish, a faint steel ring, a flesh thump underneath.
  hit_blade:{vol:2.7,rev:0.15,max:3,gap:0.04,jit:0.05,layers:[
    {wave:'noise',hp:3000,dur:0.008,vol:0.6},
    {wave:'noise',bp:1200,bp1:4000,fdur:0.06,q:2,dur:0.07,vol:0.35},
    {wave:'impulse',modes:[[2350,40,0.18,0.25],[3480,40,0.14,0.18],[5120,40,0.1,0.12]]},
    {wave:'noise',lp:900,dur:0.04,vol:0.45},
    {wave:'sine',f0:200,f1:80,drop:0.04,dur:0.07,vol:0.35,drive:2.5}]},
  // Blunt (mace, staff, club): a saturated low thump, wood/bone knock, a small crack on top.
  hit_blunt:{vol:1.2,rev:0.2,max:3,gap:0.04,jit:0.05,layers:[
    {wave:'sine',f0:180,f1:55,drop:0.04,dur:0.12,vol:0.7,drive:3},
    {wave:'impulse',hit:0.005,modes:[[310,12,0.09,0.3],[720,15,0.06,0.3],[1150,18,0.045,0.3],[1980,20,0.03,0.3]]},
    {wave:'noise',bp:2500,q:1,dur:0.012,vol:0.3}]},
  // Fist (Monk, bare hands): a slap and a padded body, no ring.
  hit_fist:{vol:2.2,rev:0.1,max:3,gap:0.04,jit:0.06,layers:[
    {wave:'noise',bp:1800,q:0.8,dur:0.015,vol:0.5},
    {wave:'sine',f0:140,f1:60,drop:0.03,dur:0.08,vol:0.5,drive:2.5},
    {wave:'noise',lp:400,dur:0.08,vol:0.5,drive:2.5}]},
  // Crits: the same hit heavier and lower, a second "double tap" contact, a short metal accent, more room.
  crit_blade:{vol:1.9,rev:0.35,echo:[0.07,0.25,0.15],max:2,gap:0.05,jit:0.03,layers:[
    {wave:'noise',hp:3000,dur:0.01,vol:0.7},
    {wave:'noise',hp:2500,dur:0.01,vol:0.5,at:0.025},
    {wave:'noise',bp:1000,bp1:3500,fdur:0.07,q:2,dur:0.09,vol:0.4},
    {wave:'impulse',modes:[[2000,40,0.28,0.3],[2960,40,0.22,0.22],[4350,40,0.16,0.15],[600*2.546,30,0.25,0.15]]},
    {wave:'noise',lp:800,dur:0.06,vol:0.6,drive:3},
    {wave:'sine',f0:170,f1:60,drop:0.05,dur:0.12,vol:0.55,drive:5}]},
  crit_blunt:{vol:1,rev:0.35,echo:[0.07,0.25,0.15],max:2,gap:0.05,jit:0.03,layers:[
    {wave:'sine',f0:150,f1:45,drop:0.05,dur:0.18,vol:1,drive:5},
    {wave:'impulse',hit:0.006,modes:[[265,12,0.12,0.4],[610,15,0.08,0.4],[980,18,0.06,0.35],[1680,20,0.04,0.3]]},
    {wave:'noise',bp:2200,q:1,dur:0.015,vol:0.4},{wave:'noise',bp:2000,q:1,dur:0.012,vol:0.3,at:0.025}]},
  crit_fist:{vol:1.9,rev:0.3,echo:[0.07,0.25,0.12],max:2,gap:0.05,jit:0.04,layers:[
    {wave:'noise',bp:1600,q:0.8,dur:0.02,vol:0.6},{wave:'noise',bp:1500,q:0.8,dur:0.015,vol:0.45,at:0.025},
    {wave:'sine',f0:120,f1:50,drop:0.04,dur:0.12,vol:0.7,drive:4},
    {wave:'noise',lp:400,dur:0.1,vol:0.6,drive:4}]},
  // Something hits you: a muffled thud (nothing above ~2 kHz) with a faint breathy "oof", so it reads as "on you".
  hurt:{vol:1.6,rev:0.1,max:2,gap:0.08,jit:0.06,layers:[
    {wave:'noise',lp:1200,lp1:300,fdur:0.08,dur:0.15,vol:0.6},
    {wave:'sine',f0:120,f1:50,drop:0.05,dur:0.12,vol:0.5,drive:2},
    {wave:'noise',bp:500,q:6,dur:0.1,vol:0.15},{wave:'noise',bp:1100,q:6,dur:0.1,vol:0.12}]},
  // "Can't do that": a dull wooden tok-tok, the second lower like a "no". At most every 1.5 s.
  nope:{vol:3.7,rev:0.1,max:1,gap:0.1,cd:1.5,jit:0,layers:[
    {wave:'impulse',lp:2500,modes:[[380,25,0.06,0.35],[950,25,0.04,0.3]]},
    {wave:'impulse',lp:2500,at:0.09,p:0.9,modes:[[380,25,0.06,0.35],[950,25,0.04,0.3]]},
    {wave:'noise',bp:600,q:3,dur:0.04,vol:0.1}]}
};
// Hits that climb (Settings → Sound, off by default): each hit within CLIMB.window s of the last steps one note up
// this scale (a major pentatonic), then a pause starts it over.
const CLIMB={window:2.5,scale:[1,9/8,5/4,3/2,5/3,2,9/4,5/2]};
// Other players' sounds (owner, Nov 29: faint when close is right): quieter, muffled, and only within range.
const OTHERS={vol:0.25,lp:900,range:6*16};
const SFX_LIMIT=14; // at most this many sounds at once; extras are dropped, never queued
