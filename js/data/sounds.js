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
};
// Other players' sounds (owner, Nov 29: faint when close is right): quieter, muffled, and only within range.
const OTHERS={vol:0.25,lp:900,range:6*16};
const SFX_LIMIT=14; // at most this many sounds at once; extras are dropped, never queued
