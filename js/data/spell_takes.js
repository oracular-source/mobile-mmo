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

// ---- Round 3 (Dec 6, owner on round 2: liked blend 4 "all three" and arcane A1 Shimmer; F1 Crackle is the right idea but
// not punchy enough next to A1, "left wanting more"; Shadow still a bit abrasive: give it its own pass).
// Fire: F1 with more punch. All evened to the other releases (~-41 LUFS) so punch comes from shape, not volume.
const SPELL_FIRE2={
  // F1a crackle + punch: F1 with a quick low flame "fwump" and a soft thump at the start.
  punch:{vol:1.06,rev:0.05,max:3,gap:0.05,jit:0.03,layers:[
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
    {wave:'impulse',fix:0.83,hit:0.004,at:0.14,modes:[[620,4,0.03,0.35],[1050,5,0.02,0.2]]},
    {wave:'noise',bp:900,bp1:450,q:0.8,fdur:0.1,dur:0.09,att:0.004,vol:0.55,drive:2.5},
    {wave:'sine',f0:440,f1:220,drop:0.06,dur:0.07,att:0.002,vol:0.3,drive:2}]},
  // F1b crackle burst: the crackles packed into the first moment and hit harder, a brighter puff, a soft thump.
  burst:{vol:1.15,rev:0.05,max:3,gap:0.05,jit:0.03,layers:[
    {wave:'noise',bp:1600,q:0.7,dur:0.05,att:0.003,vol:0.5},
    {wave:'noise',bp:3000,bp1:2000,fdur:0.3,q:0.9,dur:0.3,att:0.01,vol:0.12},
    {wave:'impulse',fix:0.10,hit:0.0015,at:0.005,modes:[[2467,7,0.014,0.70],[4193,9,0.009,0.35]]},
    {wave:'impulse',fix:0.17,hit:0.0015,at:0.009,modes:[[1739,7,0.014,0.64],[2956,9,0.009,0.32]]},
    {wave:'impulse',fix:0.24,hit:0.0015,at:0.010,modes:[[1781,7,0.014,0.59],[3027,9,0.009,0.29]]},
    {wave:'impulse',fix:0.31,hit:0.0015,at:0.022,modes:[[2449,7,0.014,0.53],[4163,9,0.009,0.27]]},
    {wave:'impulse',fix:0.38,hit:0.0015,at:0.047,modes:[[3253,7,0.014,0.48],[5530,9,0.009,0.24]]},
    {wave:'impulse',fix:0.45,hit:0.0015,at:0.053,modes:[[1847,7,0.014,0.42],[3139,9,0.009,0.21]]},
    {wave:'impulse',fix:0.52,hit:0.0015,at:0.073,modes:[[2046,7,0.014,0.36],[3478,9,0.009,0.18]]},
    {wave:'impulse',fix:0.59,hit:0.0015,at:0.077,modes:[[2854,7,0.014,0.31],[4851,9,0.009,0.15]]},
    {wave:'impulse',fix:0.66,hit:0.0015,at:0.094,modes:[[3495,7,0.014,0.25],[5941,9,0.009,0.13]]},
    {wave:'impulse',fix:0.83,hit:0.004,at:0.14,modes:[[620,4,0.03,0.35],[1050,5,0.02,0.2]]},
    {wave:'sine',f0:440,f1:220,drop:0.06,dur:0.07,att:0.002,vol:0.3,drive:2}]},
  // F1c ignite: a quick breath in (the flame catching), then the fwump and F1's crackles, with a short echo like A1's.
  ignite:{vol:0.35,rev:0.05,max:3,gap:0.05,jit:0.03,echo:[0.09,0.25,0.2],layers:[
    {wave:'noise',bp:600,bp1:1800,fdur:0.08,q:0.8,dur:0.02,att:0.07,vol:0.35},
    {wave:'noise',bp:900,bp1:450,q:0.8,fdur:0.1,dur:0.09,att:0.004,vol:0.55,drive:2.5,at:0.08},
    {wave:'sine',f0:440,f1:220,drop:0.06,dur:0.07,att:0.002,vol:0.3,drive:2,at:0.08},
    {wave:'noise',bp:1400,q:0.7,dur:0.06,att:0.004,vol:0.35,at:0.08},
    {wave:'noise',bp:3000,bp1:2000,fdur:0.3,q:0.9,dur:0.3,att:0.01,vol:0.12,at:0.08},
    {wave:'impulse',fix:0.10,hit:0.0015,at:0.092,modes:[[2467,7,0.014,0.50],[4193,9,0.009,0.25]]},
    {wave:'impulse',fix:0.17,hit:0.0015,at:0.099,modes:[[1739,7,0.014,0.46],[2956,9,0.009,0.23]]},
    {wave:'impulse',fix:0.24,hit:0.0015,at:0.103,modes:[[1781,7,0.014,0.42],[3027,9,0.009,0.21]]},
    {wave:'impulse',fix:0.31,hit:0.0015,at:0.128,modes:[[2449,7,0.014,0.38],[4163,9,0.009,0.19]]},
    {wave:'impulse',fix:0.38,hit:0.0015,at:0.184,modes:[[3253,7,0.014,0.34],[5530,9,0.009,0.17]]},
    {wave:'impulse',fix:0.45,hit:0.0015,at:0.197,modes:[[1847,7,0.014,0.30],[3139,9,0.009,0.15]]},
    {wave:'impulse',fix:0.52,hit:0.0015,at:0.242,modes:[[2046,7,0.014,0.26],[3478,9,0.009,0.13]]},
    {wave:'impulse',fix:0.59,hit:0.0015,at:0.251,modes:[[2854,7,0.014,0.22],[4851,9,0.009,0.11]]},
    {wave:'impulse',fix:0.66,hit:0.0015,at:0.288,modes:[[3495,7,0.014,0.18],[5941,9,0.009,0.09]]},
    {wave:'impulse',fix:0.83,hit:0.004,at:0.220,modes:[[620,4,0.03,0.35],[1050,5,0.02,0.2]]}]}
};
// Shadow: today's is two buzzy sawtooth tones with distortion (the abrasive part). These stay dark and falling (arcane
// rises, fire crackles) but swap the buzz for softer, breathier sounds.
const SPELL_SHADOW={
  // S1 smooth vwoom: today's falling minor-third shape on soft triangle tones, no distortion, shorter, darker.
  smooth:{vol:0.39,rev:0.08,max:3,gap:0.05,jit:0.04,layers:[
    {wave:'triangle',f0:440,f1:220,drop:0.24,dur:0.28,att:0.01,vol:0.4,lp:1400,lp1:500,fdur:0.25},
    {wave:'triangle',f0:523,f1:262,drop:0.24,dur:0.26,att:0.01,vol:0.25,lp:1400,lp1:500,fdur:0.25,detune:10},
    {wave:'noise',bp:1200,bp1:450,fdur:0.25,q:2,dur:0.26,att:0.02,vol:0.25}]},
  // S2 dark breath: a ghostly breath falling (whispery noise) over a soft low hum sinking; no buzz at all.
  breath:{vol:0.46,rev:0.1,max:3,gap:0.05,jit:0.04,layers:[
    {wave:'noise',bp:1000,bp1:380,fdur:0.3,q:3,dur:0.3,att:0.03,vol:0.5,trem:[7,0.4]},
    {wave:'noise',bp:2200,bp1:900,fdur:0.25,q:4,dur:0.2,att:0.02,vol:0.15},
    {wave:'sine',f0:440,f1:262,drop:0.28,dur:0.3,att:0.02,vol:0.3}]},
  // S3 hollow pulse: two low tones a minor third apart swelling in, then cut dark, a faint whisper fluttering underneath.
  hollow:{vol:0.19,rev:0.12,max:3,gap:0.05,jit:0.04,echo:[0.11,0.25,0.2],layers:[
    {wave:'sine',f0:392,f1:330,drop:0.22,dur:0.12,att:0.11,vol:0.35,vib:[5,15]},
    {wave:'sine',f0:466,f1:392,drop:0.22,dur:0.12,att:0.11,vol:0.25,vib:[6,15]},
    {wave:'triangle',f0:392,f1:330,drop:0.22,dur:0.12,att:0.11,vol:0.1},
    {wave:'noise',bp:900,bp1:500,fdur:0.24,q:3,dur:0.12,att:0.12,vol:0.2,trem:[11,0.6]}]}
};
