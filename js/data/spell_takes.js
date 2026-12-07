// Spell-sound soundboard takes (numbers only). Not loaded by the game yet: only the Sound showcase plays these, so the
// owner can pick an in-between spell sound (Nov 30: the v0.312 rising wind-up "woo" was too much). The picked take moves
// into js/data/sounds.js when it goes back in the game.
// Take B's "breath": one short, quiet puff of the school's colour as the cast starts (no held or rising tone), then the release.
// Levels evened by tools/sound_measure.py: each breath peaks about -38 dB, roughly 10 dB under a hit.
const SPELL_BREATH={
  fire:{vol:1,rev:0.05,max:2,gap:0.1,jit:0.04,layers:[{wave:'noise',bp:1000,bp1:1600,fdur:0.3,q:0.8,att:0.12,dur:0.18,vol:0.35,trem:[31,0.8]}]},
  frost:{vol:1,rev:0.08,max:2,gap:0.1,jit:0.04,layers:[{wave:'noise',bp:3000,bp1:4200,fdur:0.3,q:3,att:0.12,dur:0.18,vol:0.24}]},
  arcane:{vol:1,rev:0.08,max:2,gap:0.1,jit:0.04,layers:[{wave:'noise',bp:1400,bp1:2200,fdur:0.28,q:5,att:0.12,dur:0.16,vol:0.35},
    {wave:'triangle',f0:523,att:0.1,dur:0.15,vol:0.04,detune:10}]},
  holy:{vol:1,rev:0.1,max:2,gap:0.1,jit:0.03,layers:[{wave:'noise',bp:2200,bp1:3500,fdur:0.34,q:1,att:0.14,dur:0.2,vol:0.14},
    {wave:'sine',f0:784,att:0.12,dur:0.18,vol:0.017}]},
  shadow:{vol:1,rev:0.08,max:2,gap:0.1,jit:0.04,layers:[{wave:'noise',bp:900,bp1:500,fdur:0.34,q:2,att:0.14,dur:0.2,vol:0.74,trem:[5,0.5]}]},
  nature:{vol:1,rev:0.06,max:2,gap:0.1,jit:0.04,layers:[{wave:'noise',bp:2600,bp1:3200,fdur:0.3,q:1.5,att:0.12,dur:0.18,vol:0.36,trem:[14,0.6]}]}
};
// Round 1 levels (A-D): release level, take C's flat hum level, take D's shortened release. Owner picked C (Dec 6).
const SPELL_TAKE={rel:0.7,hum:0.2,tiny:{dur:0.5,vol:0.6}};

// ---- Round 2 (Dec 6, owner on take C: the step from hum to release is too sudden; releases too loud and uneven, Shadow
// loudest (evened in js/data/sounds.js); fire should crackle; fire and arcane sound alike). Research: docs/research/sound-design.md.
// Ways from hum to release, all on take C (flat hum). hum = hum level vs the old hum; tail = s the hum keeps fading after the
// spell goes off (0.06 = a quick cut); swell = hum level reached at the end of the bar; swellT = s it takes; fade = s the
// release eases in.
const SPELL_BLEND={
  cut:{hum:0.2,tail:0.06},                                // round 1's C, for comparison
  ring:{hum:0.2,tail:0.3},                                // 1: the hum keeps going and fades out under the release
  swell:{hum:0.2,tail:0.25,swell:1.8,swellT:0.15},        // 2: the hum leans in (about 5 dB) just before the spell goes off
  soft:{hum:0.2,tail:0.2,fade:0.012},                     // 3: the release eases in over 12 ms instead of striking
  all:{hum:0.25,tail:0.3,swell:1.6,swellT:0.15,fade:0.012} // 4: all three, hum a little louder so the step is smaller
};
// Fire takes: crackle (sparse, clustered noise snaps, Farnell's fire model) instead of today's falling whoosh, which is
// what made fire sound like arcane. Levels evened with the other releases (~-41 LUFS).
const SPELL_FIRE={
  // F1 crackle: a short puff, a little hiss, then a burst of crackles and one low pop.
  crackle:{vol:1.32,rev:0.05,max:3,gap:0.05,jit:0.03,layers:[
    {wave:'noise',bp:1400,q:0.7,dur:0.06,att:0.004,vol:0.35},
    {wave:'noise',bp:3000,bp1:2000,fdur:0.3,q:0.9,dur:0.3,att:0.01,vol:0.12},
    {wave:'impulse',fix:0.10,hit:0.0015,at:0.012,modes:[[2467,7,0.014,0.50],[4193,9,0.009,0.25]]},
    {wave:'impulse',fix:0.17,hit:0.0015,at:0.019,modes:[[1739,7,0.014,0.46],[2956,9,0.009,0.23]]},
    {wave:'impulse',fix:0.24,hit:0.0015,at:0.023,modes:[[1781,7,0.014,0.42],[3027,9,0.009,0.21]]},
    {wave:'impulse',fix:0.31,hit:0.0015,at:0.048,modes:[[2449,7,0.014,0.38],[4163,9,0.009,0.19]]},
    {wave:'impulse',fix:0.38,hit:0.0015,at:0.104,modes:[[3253,7,0.014,0.34],[5530,9,0.009,0.17]]},
    {wave:'impulse',fix:0.45,hit:0.0015,at:0.117,modes:[[1847,7,0.014,0.30],[3139,9,0.009,0.15]]},
    {wave:'impulse',fix:0.52,hit:0.0015,at:0.162,modes:[[2046,7,0.014,0.26],[3478,9,0.009,0.13]]},
    {wave:'impulse',fix:0.59,hit:0.0015,at:0.171,modes:[[2854,7,0.014,0.22],[4851,9,0.009,0.11]]},
    {wave:'impulse',fix:0.66,hit:0.0015,at:0.208,modes:[[3495,7,0.014,0.18],[5941,9,0.009,0.09]]},
    {wave:'impulse',fix:0.83,hit:0.004,at:0.14,modes:[[620,4,0.03,0.35],[1050,5,0.02,0.2]]}]},
  // F2 crackle + roar: a low distorted flame body (the roar) with fewer crackles riding on top.
  roar:{vol:1,rev:0.05,max:3,gap:0.05,jit:0.03,layers:[
    {wave:'noise',lp:600,lp1:300,fdur:0.18,dur:0.18,att:0.006,vol:0.5,drive:2.5},
    {wave:'noise',bp:1200,q:0.8,dur:0.1,att:0.004,vol:0.25,trem:[23,0.8]},
    {wave:'impulse',fix:0.20,hit:0.0015,at:0.043,modes:[[1612,7,0.014,0.45],[2740,9,0.009,0.23]]},
    {wave:'impulse',fix:0.27,hit:0.0015,at:0.069,modes:[[1955,7,0.014,0.40],[3323,9,0.009,0.20]]},
    {wave:'impulse',fix:0.34,hit:0.0015,at:0.108,modes:[[2869,7,0.014,0.35],[4877,9,0.009,0.17]]},
    {wave:'impulse',fix:0.41,hit:0.0015,at:0.137,modes:[[1725,7,0.014,0.30],[2932,9,0.009,0.15]]},
    {wave:'impulse',fix:0.48,hit:0.0015,at:0.186,modes:[[2446,7,0.014,0.25],[4158,9,0.009,0.12]]},
    {wave:'impulse',fix:0.55,hit:0.0015,at:0.262,modes:[[2550,7,0.014,0.20],[4335,9,0.009,0.10]]},
    {wave:'impulse',fix:0.62,hit:0.0015,at:0.294,modes:[[2070,7,0.014,0.15],[3519,9,0.009,0.07]]},
    {wave:'impulse',fix:0.91,hit:0.004,at:0.09,modes:[[780,4,0.03,0.35],[1300,5,0.02,0.2]]}]},
  // F3 old + crackle: today's fire cut short (quick whoosh and thump), crackles after it.
  oldcrackle:{vol:1,rev:0.05,max:3,gap:0.05,jit:0.03,layers:[
    {wave:'noise',bp:2000,bp1:900,fdur:0.12,q:0.8,dur:0.12,att:0.006,vol:0.45},
    {wave:'sine',f0:420,f1:210,drop:0.07,dur:0.1,att:0.003,vol:0.22,drive:2.5},
    {wave:'impulse',fix:0.30,hit:0.0015,at:0.074,modes:[[2096,7,0.014,0.40],[3563,9,0.009,0.20]]},
    {wave:'impulse',fix:0.37,hit:0.0015,at:0.075,modes:[[2612,7,0.014,0.35],[4440,9,0.009,0.17]]},
    {wave:'impulse',fix:0.44,hit:0.0015,at:0.109,modes:[[2361,7,0.014,0.30],[4013,9,0.009,0.15]]},
    {wave:'impulse',fix:0.51,hit:0.0015,at:0.163,modes:[[2069,7,0.014,0.25],[3517,9,0.009,0.12]]},
    {wave:'impulse',fix:0.58,hit:0.0015,at:0.191,modes:[[3009,7,0.014,0.20],[5115,9,0.009,0.10]]},
    {wave:'impulse',fix:0.65,hit:0.0015,at:0.223,modes:[[2828,7,0.014,0.15],[4807,9,0.009,0.07]]},
    {wave:'impulse',fix:0.83,hit:0.004,at:0.14,modes:[[620,4,0.03,0.35],[1050,5,0.02,0.2]]}]}
};
// Arcane takes: tonal and shimmering, pitch going UP (fire stays noisy, arcane stays musical); no thump, little noise.
const SPELL_ARCANE={
  // A1 shimmer: two close tones beating against each other, gliding up a fourth, with tiny high sparkles.
  shimmer:{vol:0.36,rev:0.1,max:3,gap:0.05,jit:0.03,echo:[0.09,0.3,0.25],layers:[
    {wave:'sine',f0:784,f1:1047,drop:0.18,dur:0.26,att:0.01,vol:0.3},
    {wave:'sine',f0:788,f1:1052,drop:0.18,dur:0.26,att:0.01,vol:0.28},
    {wave:'triangle',f0:1568,f1:2093,drop:0.18,dur:0.2,att:0.01,vol:0.06,detune:8},
    {wave:'sine',f0:2637,dur:0.03,att:0.002,vol:0.06,at:0.05},{wave:'sine',f0:3136,dur:0.03,att:0.002,vol:0.05,at:0.11},
    {wave:'sine',f0:2349,dur:0.03,att:0.002,vol:0.05,at:0.17},{wave:'sine',f0:3520,dur:0.03,att:0.002,vol:0.04,at:0.23}]},
  // A2 glass bell: a struck glassy bell (uneven, bell-like overtones that ring and beat) with a soft rising whistle into it.
  bell:{vol:1.17,rev:0.12,max:3,gap:0.05,jit:0.03,layers:[
    {wave:'noise',bp:1500,bp1:3000,fdur:0.12,q:6,dur:0.04,att:0.08,vol:0.25},
    {wave:'impulse',fix:0.41,hit:0.002,ring:0.4,at:0.1,modes:[[880,40,0.45,0.08],[884,40,0.45,0.07],[2429,50,0.25,0.05],[4752,60,0.12,0.02]]}]},
  // A3 warble: a buzzy pair rising a fifth with a fast wobble, filter opening, a short echo tail so it rings out.
  warble:{vol:1,rev:0.08,max:3,gap:0.05,jit:0.03,echo:[0.08,0.3,0.3],layers:[
    {wave:'sawtooth',f0:392,f1:587,drop:0.2,dur:0.22,att:0.01,vol:0.16,lp:900,lp1:2400,fdur:0.2,detune:12,vib:[9,35]},
    {wave:'sawtooth',f0:392,f1:587,drop:0.2,dur:0.22,att:0.01,vol:0.16,lp:900,lp1:2400,fdur:0.2,detune:-12,vib:[8,35]},
    {wave:'sine',f0:1175,f1:1760,drop:0.2,dur:0.2,att:0.02,vol:0.06}]}
};
