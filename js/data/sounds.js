// Sound recipes (numbers only): every sound is built in the browser from these by js/audio.js, no audio files.
// v0.257 take B (owner: v0.256 "sounds like Pong, too clicky"): noise leads, tones only support; each hit is
// transient (the contact) + body (the weight, with soft distortion so phone speakers carry it) + room echo.
// Layer fields are described in js/audio.js (sfxLayer). Per sound: vol (level), rev (room echo send), echo [delay s,
// feedback, wet], max copies at once, gap (min s between plays), jit (random pitch ±), cd (longer anti-spam cooldown).
// Phone speakers: keep the energy 200 Hz–3 kHz; "weight" comes from a fast pitch drop + distortion, not deep bass.
const SFX_BASE=0.5;                 // overall level before the player's volume setting
const SFX_MODE=2;                   // ringing filters let little through, so their gain is scaled by Q times this
const SFX_ROOM={len:0.25,lp:2500};  // the shared room echo: length in s, darkened above lp Hz (v0.260: shorter, owner found 0.4 too chamber-like)
const SOUNDS={
  // v0.260 (owner on v0.259: blade/blunt/fist too alike; crit ring good but too ringy; everything too echoey, "like a
  // chamber"): each weapon gets its own colour, room echo cut way down, crit rings shimmer (two close notes beating
  // against each other, "back and forth") instead of echoing.
  // Blade (sword, dagger, axe), v0.262 (owner: "too much like a stick breaking"): no crackly tick; a smooth slicing
  // swish that falls in pitch, a soft cut-into-flesh thud, and a faint high metal shimmer.
  hit_blade:{vol:4.1,rev:0.05,max:3,gap:0.04,jit:0.05,layers:[
    {wave:'noise',bp:2600,bp1:1300,fdur:0.11,q:1.2,dur:0.12,att:0.008,vol:0.55},
    {wave:'noise',lp:500,dur:0.05,att:0.004,vol:0.45},
    {wave:'sine',f0:3300,dur:0.09,att:0.004,vol:0.04},{wave:'sine',f0:3311,dur:0.09,att:0.004,vol:0.04}]},
  // Blunt (mace, staff, club), v0.262 (owner: "too deep compared to the blade"): higher, lighter thump, same wooden knock.
  hit_blunt:{vol:4.1,rev:0.05,max:3,gap:0.04,jit:0.05,layers:[
    {wave:'sine',f0:340,f1:170,drop:0.04,dur:0.08,vol:0.14,drive:2},
    {wave:'impulse',hit:0.005,modes:[[420,10,0.09,0.6],[760,12,0.07,0.5],[1180,14,0.05,0.35]]},
    {wave:'noise',bp:700,q:1,dur:0.04,vol:0.45}]},
  // Fist (Monk, bare hands): a skin slap, short and dry, a soft padded body; no knock, no ring.
  hit_fist:{vol:7,rev:0.03,max:3,gap:0.04,jit:0.06,layers:[
    {wave:'noise',bp:2600,q:0.7,dur:0.01,vol:0.55},
    {wave:'noise',bp:900,q:1.2,dur:0.03,vol:0.4},
    {wave:'noise',lp:300,dur:0.06,vol:0.5,drive:2}]},
  // Crits, v0.262 (owner: the blade ring sounded like the blade bouncing off; blunt ring liked but too much; fist crit
  // sounded blunt). Blade: a bigger, longer slice that lands twice, deeper cut, no ring. Blunt: heavy, with a short,
  // quiet shimmering ring behind it. Fist: a bigger double slap, bright, no deep thump.
  crit_blade:{vol:3.2,rev:0.06,max:2,gap:0.05,jit:0.03,layers:[
    {wave:'noise',bp:2400,bp1:1000,fdur:0.15,q:1.2,dur:0.16,att:0.006,vol:0.6},
    {wave:'noise',bp:2000,bp1:900,fdur:0.1,q:1.5,dur:0.1,att:0.004,vol:0.45,at:0.03},
    {wave:'noise',lp:450,dur:0.08,att:0.004,vol:0.6,drive:2.5},
    {wave:'sine',f0:200,f1:90,drop:0.05,dur:0.09,vol:0.3,drive:2}]},
  crit_blunt:{vol:5.6,rev:0.06,max:2,gap:0.05,jit:0.03,layers:[
    {wave:'sine',f0:300,f1:150,drop:0.05,dur:0.11,vol:0.16,drive:3},
    {wave:'impulse',hit:0.005,at:0.035,modes:[[380,10,0.08,0.45],[720,12,0.06,0.35]]},
    {wave:'impulse',hit:0.006,modes:[[360,10,0.12,0.65],[680,12,0.09,0.55],[1080,14,0.06,0.4]]},
    {wave:'impulse',ring:0.1,modes:[[1250,35,0.12,0.1],[1256,35,0.12,0.1]]},
    {wave:'noise',bp:650,q:1,dur:0.05,vol:0.5},{wave:'noise',bp:650,q:1,dur:0.035,vol:0.4,at:0.03}]},
  // Fist crit, v0.265 (owner: didn't like it; liked how the blade crit is "similar to the blade"): the normal fist slap,
  // bigger and a touch lower, landing twice.
  crit_fist:{vol:10,rev:0.04,max:2,gap:0.05,jit:0.04,layers:[
    {wave:'noise',bp:2300,q:0.7,dur:0.012,vol:0.6},
    {wave:'noise',bp:800,q:1.2,dur:0.04,vol:0.45},
    {wave:'noise',lp:280,dur:0.08,vol:0.55,drive:2},
    {wave:'noise',bp:2100,q:0.7,dur:0.01,vol:0.45,at:0.03},
    {wave:'noise',bp:750,q:1.2,dur:0.035,vol:0.35,at:0.03}]},
  // Something hits you: a muffled thud (nothing above ~2 kHz) with a faint breathy "oof", so it reads as "on you".
  hurt:{vol:2.45,rev:0.05,max:2,gap:0.08,jit:0.06,layers:[
    {wave:'noise',lp:1200,lp1:300,fdur:0.08,dur:0.15,vol:0.6},
    {wave:'sine',f0:190,f1:110,drop:0.05,dur:0.11,vol:0.28,drive:2},
    {wave:'noise',bp:500,q:6,dur:0.1,vol:0.3},{wave:'noise',bp:1100,q:6,dur:0.1,vol:0.22}]},
  // "Can't do that": a dull wooden tok-tok, the second lower like a "no". At most every 1.5 s.
  nope:{vol:3.7,rev:0.05,max:1,gap:0.1,cd:1.5,jit:0,layers:[
    {wave:'impulse',lp:2500,modes:[[380,25,0.06,0.35],[950,25,0.04,0.3]]},
    {wave:'impulse',lp:2500,at:0.09,p:0.9,modes:[[380,25,0.06,0.35],[950,25,0.04,0.3]]},
    {wave:'noise',bp:600,q:3,dur:0.04,vol:0.1}]}
  ,
  // ---- Monsters, round 1 (v0.268): rats, wolves, skeletons; noticing you and dying. One family, one voice; bigger
  // members play it lower (MOB_SFX pitch). Kept in the 300 Hz–3 kHz phone band; checked apart from the hits offline.
  // Rat noticing you: two quick nasal squeaks, the second higher (an alarmed "eek-eek").
  notice_rat:{vol:0.85,rev:0.04,max:2,gap:0.3,jit:0.06,layers:[
    {wave:'triangle',f0:1700,f1:2500,drop:0.035,dur:0.05,att:0.004,vol:0.5,vib:[38,60]},
    {wave:'triangle',f0:2500,f1:1600,drop:0.05,dur:0.06,att:0.002,vol:0.45,at:0.045},
    {wave:'sawtooth',f0:1700,f1:2400,drop:0.04,dur:0.09,att:0.004,vol:0.05,bp:2000,q:3},
    {wave:'triangle',f0:1900,f1:2800,drop:0.035,dur:0.05,att:0.004,vol:0.45,at:0.15,vib:[38,60]},
    {wave:'triangle',f0:2800,f1:1800,drop:0.06,dur:0.07,att:0.002,vol:0.4,at:0.195}]},
  // Rat dying: one long squeal falling away, wobbling, then a soft flop.
  die_rat:{vol:1.2,rev:0.05,max:2,gap:0.1,jit:0.06,layers:[
    {wave:'triangle',f0:2600,f1:900,drop:0.22,dur:0.24,att:0.006,vol:0.5,vib:[22,90]},
    {wave:'sawtooth',f0:2600,f1:900,drop:0.22,dur:0.22,att:0.006,vol:0.05,bp:1600,q:2},
    {wave:'noise',bp:500,q:1.2,dur:0.05,vol:0.35,at:0.2}]},
  // Wolf noticing you: a rough snarl rising into a growl (the roughness is a fast flutter on a buzzy tone).
  notice_wolf:{vol:1.3,rev:0.06,max:2,gap:0.4,jit:0.05,layers:[
    {wave:'sawtooth',f0:95,f1:135,drop:0.4,dur:0.5,att:0.06,vol:0.5,bp:520,q:1.4,drive:3,trem:[27,0.8]},
    {wave:'noise',bp:420,q:2.5,dur:0.48,att:0.05,vol:0.45,trem:[27,0.9]},
    {wave:'noise',bp:1300,q:2,dur:0.35,att:0.08,vol:0.12,at:0.08,trem:[31,0.9]}]},
  // Wolf dying: a sharp yelp that breaks into a falling whimper.
  die_wolf:{vol:0.45,rev:0.06,max:2,gap:0.1,jit:0.05,layers:[
    {wave:'triangle',f0:560,f1:980,drop:0.04,dur:0.06,att:0.004,vol:0.5},
    {wave:'triangle',f0:980,f1:400,drop:0.34,dur:0.36,att:0.004,vol:0.45,at:0.05,vib:[9,70]},
    {wave:'sawtooth',f0:980,f1:400,drop:0.34,dur:0.3,att:0.01,vol:0.07,at:0.05,bp:800,q:2},
    {wave:'noise',bp:700,q:2,dur:0.3,att:0.02,vol:0.12,at:0.05},
    {wave:'noise',bp:450,q:1.2,dur:0.06,vol:0.35,at:0.36}]},
  // Skeleton noticing you: a quick dry bone rattle and a jaw clack.
  notice_skel:{vol:2.6,rev:0.05,max:2,gap:0.3,jit:0.04,layers:[
    {wave:'impulse',hit:0.002,modes:[[1500,16,0.03,0.4],[2400,18,0.025,0.3]]},
    {wave:'impulse',hit:0.002,at:0.035,p:1.12,modes:[[1500,16,0.03,0.35],[2400,18,0.025,0.25]]},
    {wave:'impulse',hit:0.002,at:0.06,p:0.92,modes:[[1500,16,0.03,0.4],[2400,18,0.025,0.3]]},
    {wave:'impulse',hit:0.002,at:0.1,p:1.2,modes:[[1500,16,0.03,0.3],[2400,18,0.025,0.25]]},
    {wave:'impulse',hit:0.002,at:0.125,p:1.02,modes:[[1500,16,0.03,0.35],[2400,18,0.025,0.25]]},
    {wave:'impulse',hit:0.002,at:0.165,p:0.95,modes:[[1500,16,0.03,0.3],[2400,18,0.025,0.2]]},
    {wave:'noise',bp:2000,q:1.5,dur:0.2,att:0.01,vol:0.08,trem:[30,1]},
    {wave:'impulse',hit:0.003,at:0.26,modes:[[850,14,0.05,0.6],[1700,16,0.035,0.4]]},
    {wave:'impulse',hit:0.003,at:0.31,p:1.1,modes:[[850,14,0.05,0.5],[1700,16,0.035,0.35]]}]},
  // Skeleton dying: the bones clatter down, spreading out and slowing, ending lower as they land.
  die_skel:{vol:2.3,rev:0.06,max:2,gap:0.1,jit:0.04,layers:[
    {wave:'impulse',hit:0.002,modes:[[1300,15,0.04,0.45],[2200,17,0.03,0.3]]},
    {wave:'impulse',hit:0.002,at:0.05,p:1.15,modes:[[1300,15,0.04,0.4],[2200,17,0.03,0.3]]},
    {wave:'impulse',hit:0.002,at:0.09,p:0.9,modes:[[1300,15,0.04,0.45],[2200,17,0.03,0.3]]},
    {wave:'impulse',hit:0.002,at:0.15,p:1.05,modes:[[1300,15,0.04,0.4],[2200,17,0.03,0.25]]},
    {wave:'impulse',hit:0.003,at:0.22,p:0.8,modes:[[1300,14,0.05,0.45],[2200,16,0.04,0.3]]},
    {wave:'impulse',hit:0.003,at:0.31,p:0.85,modes:[[1300,14,0.05,0.35],[2200,16,0.04,0.25]]},
    {wave:'impulse',hit:0.004,at:0.42,p:0.65,modes:[[1300,12,0.07,0.5],[2200,14,0.05,0.3]]},
    {wave:'impulse',hit:0.005,at:0.47,modes:[[600,10,0.07,0.55],[1100,12,0.05,0.35]]},
    {wave:'noise',bp:600,q:1.2,dur:0.06,vol:0.3,at:0.47}]}
  ,
  // ---- "Aware" ding drafts (owner, Nov 29: a spidey-sense ding when a monster notices you, the same everywhere in the
  // game, a little unnatural, faint but not too faint). Not played by the game yet: four takes for the showcase.
  // A: glass ping, two soft notes a fifth apart, rising.
  aware_a:{vol:0.25,rev:0.12,max:1,gap:0.8,jit:0,layers:[
    {wave:'sine',f0:1319,dur:0.3,att:0.004,vol:0.35},{wave:'sine',f0:2637,dur:0.12,att:0.003,vol:0.05},
    {wave:'sine',f0:1976,dur:0.45,att:0.004,vol:0.35,at:0.07},{wave:'sine',f0:3951,dur:0.15,att:0.003,vol:0.04,at:0.07}]},
  // B: one bell note made of two tones a few Hz apart, so it shimmers and wavers (the "unnatural" part).
  aware_b:{vol:0.29,rev:0.12,max:1,gap:0.8,jit:0,layers:[
    {wave:'sine',f0:1568,dur:0.7,att:0.003,vol:0.3},{wave:'sine',f0:1575,dur:0.7,att:0.003,vol:0.3},
    {wave:'sine',f0:3940,dur:0.25,att:0.002,vol:0.05}]},
  // C: a backwards swell: a soft tone and a breath fade IN and then cut off, like a sound played in reverse.
  aware_c:{vol:0.23,rev:0.15,max:1,gap:0.8,jit:0,layers:[
    {wave:'sine',f0:1175,dur:0.04,att:0.32,vol:0.4,vib:[6,15]},{wave:'sine',f0:1760,dur:0.04,att:0.32,vol:0.2},
    {wave:'noise',bp:2500,q:4,dur:0.03,att:0.3,vol:0.25}]},
  // D: two quick notes falling, an "uh-oh", with a faint glassy tail.
  aware_d:{vol:0.31,rev:0.12,max:1,gap:0.8,jit:0,layers:[
    {wave:'triangle',f0:1760,dur:0.1,att:0.003,vol:0.4},
    {wave:'triangle',f0:1319,dur:0.35,att:0.003,vol:0.4,at:0.1},{wave:'sine',f0:2637,dur:0.25,att:0.003,vol:0.06,at:0.1}]}
};
// Other players' sounds (owner, Nov 29: faint when close is right): quieter, muffled, and only within range.
const OTHERS={vol:0.25,lp:900,range:6*16};
// Which monsters use which voice (v0.268, round 1: rats, wolves, skeletons). p = pitch (bigger = lower), v = level.
// Monsters not listed are silent until their family gets a sound.
const MOB_SFX={rat:{fam:'rat'},trat:{fam:'rat',p:0.95},crat:{fam:'rat',p:0.93},brat:{fam:'rat',p:0.8},palerat:{fam:'rat',p:1.12},
  gnaw:{fam:'rat',p:0.6,v:1.3},wolf:{fam:'wolf'},oldscar:{fam:'wolf',p:0.9,v:1.1},greyfang:{fam:'wolf',p:0.82,v:1.25},cskel:{fam:'skel'}};
const MOB_SFX_FAR=12*16; // noticing is heard at any distance, down to half volume this far away (12 tiles)
const SFX_LIMIT=14; // at most this many sounds at once; extras are dropped, never queued
