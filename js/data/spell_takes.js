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

// ---- Round 4 (Dec 6, owner on round 3: F1a/F1b felt like a cop-out (too punchy), F1c too echoey like arcane: keep F1
// Crackle and just give it more crackles; Shadow S3 Hollow pulse, a little lower and more ominous).
const SPELL_FIRE3={
  // F1+ more crackles: F1 with about twice the crackles (16), the same length.
  more:{vol:0.9,rev:0.05,max:3,gap:0.05,jit:0.03,layers:[
    {wave:'noise',bp:1400,q:0.7,dur:0.06,att:0.004,vol:0.35},
    {wave:'noise',bp:3000,bp1:2000,fdur:0.30,q:0.9,dur:0.30,att:0.01,vol:0.12},
    {wave:'impulse',fix:0.100,hit:0.0015,at:0.013,modes:[[3564,6,0.017,0.54],[6058,9,0.009,0.27]]},
    {wave:'impulse',fix:0.137,hit:0.0015,at:0.027,modes:[[3263,5,0.012,0.30],[5547,9,0.009,0.15]]},
    {wave:'impulse',fix:0.174,hit:0.0015,at:0.028,modes:[[2083,8,0.014,0.28],[3541,9,0.009,0.14]]},
    {wave:'impulse',fix:0.211,hit:0.0015,at:0.055,modes:[[2781,6,0.018,0.30],[4727,9,0.009,0.15]]},
    {wave:'impulse',fix:0.248,hit:0.0015,at:0.091,modes:[[2599,8,0.018,0.38],[4418,9,0.009,0.19]]},
    {wave:'impulse',fix:0.285,hit:0.0015,at:0.136,modes:[[2413,5,0.018,0.34],[4102,9,0.009,0.17]]},
    {wave:'impulse',fix:0.322,hit:0.0015,at:0.140,modes:[[2230,7,0.010,0.26],[3791,9,0.009,0.13]]},
    {wave:'impulse',fix:0.359,hit:0.0015,at:0.152,modes:[[2726,5,0.020,0.23],[4634,9,0.009,0.12]]},
    {wave:'impulse',fix:0.396,hit:0.0015,at:0.154,modes:[[2373,5,0.013,0.36],[4034,9,0.009,0.18]]},
    {wave:'impulse',fix:0.433,hit:0.0015,at:0.168,modes:[[3454,8,0.022,0.19],[5871,9,0.009,0.10]]},
    {wave:'impulse',fix:0.470,hit:0.0015,at:0.176,modes:[[2394,6,0.019,0.18],[4069,9,0.009,0.09]]},
    {wave:'impulse',fix:0.507,hit:0.0015,at:0.189,modes:[[2139,7,0.010,0.17],[3636,9,0.009,0.09]]},
    {wave:'impulse',fix:0.544,hit:0.0015,at:0.208,modes:[[2420,6,0.013,0.27],[4114,9,0.009,0.14]]},
    {wave:'impulse',fix:0.581,hit:0.0015,at:0.238,modes:[[1802,8,0.012,0.14],[3063,9,0.009,0.07]]},
    {wave:'impulse',fix:0.618,hit:0.0015,at:0.243,modes:[[2718,6,0.022,0.17],[4620,9,0.009,0.09]]},
    {wave:'impulse',fix:0.655,hit:0.0015,at:0.277,modes:[[3139,8,0.011,0.15],[5336,9,0.009,0.07]]},
    {wave:'impulse',fix:0.80,hit:0.004,at:0.155,modes:[[613,4,0.03,0.3],[1042,5,0.02,0.18]]}]},
  // F1 clumps: 16 crackles falling in little clumps (like real burning wood), two small pops.
  clumps:{vol:0.88,rev:0.05,max:3,gap:0.05,jit:0.03,layers:[
    {wave:'noise',bp:1400,q:0.7,dur:0.06,att:0.004,vol:0.35},
    {wave:'noise',bp:3000,bp1:2000,fdur:0.32,q:0.9,dur:0.32,att:0.01,vol:0.12},
    {wave:'impulse',fix:0.300,hit:0.0015,at:0.005,modes:[[2821,6,0.018,0.51],[4795,9,0.009,0.26]]},
    {wave:'impulse',fix:0.337,hit:0.0015,at:0.006,modes:[[2214,6,0.019,0.34],[3763,9,0.009,0.17]]},
    {wave:'impulse',fix:0.374,hit:0.0015,at:0.012,modes:[[1864,6,0.018,0.42],[3168,9,0.009,0.21]]},
    {wave:'impulse',fix:0.411,hit:0.0015,at:0.013,modes:[[2392,5,0.015,0.36],[4066,9,0.009,0.18]]},
    {wave:'impulse',fix:0.448,hit:0.0015,at:0.093,modes:[[1738,7,0.013,0.25],[2954,9,0.009,0.12]]},
    {wave:'impulse',fix:0.485,hit:0.0015,at:0.095,modes:[[3120,8,0.014,0.28],[5304,9,0.009,0.14]]},
    {wave:'impulse',fix:0.522,hit:0.0015,at:0.098,modes:[[1903,5,0.012,0.36],[3235,9,0.009,0.18]]},
    {wave:'impulse',fix:0.559,hit:0.0015,at:0.113,modes:[[2602,5,0.013,0.33],[4423,9,0.009,0.17]]},
    {wave:'impulse',fix:0.596,hit:0.0015,at:0.187,modes:[[3609,5,0.011,0.23],[6135,9,0.009,0.12]]},
    {wave:'impulse',fix:0.633,hit:0.0015,at:0.198,modes:[[2446,5,0.012,0.22],[4158,9,0.009,0.11]]},
    {wave:'impulse',fix:0.670,hit:0.0015,at:0.214,modes:[[2348,6,0.011,0.26],[3991,9,0.009,0.13]]},
    {wave:'impulse',fix:0.707,hit:0.0015,at:0.228,modes:[[1818,7,0.018,0.22],[3090,9,0.009,0.11]]},
    {wave:'impulse',fix:0.744,hit:0.0015,at:0.275,modes:[[3089,6,0.017,0.22],[5251,9,0.009,0.11]]},
    {wave:'impulse',fix:0.781,hit:0.0015,at:0.278,modes:[[3624,7,0.018,0.19],[6160,9,0.009,0.10]]},
    {wave:'impulse',fix:0.818,hit:0.0015,at:0.287,modes:[[3714,5,0.016,0.13],[6313,9,0.009,0.07]]},
    {wave:'impulse',fix:0.855,hit:0.0015,at:0.291,modes:[[3180,5,0.011,0.14],[5406,9,0.009,0.07]]},
    {wave:'impulse',fix:0.80,hit:0.004,at:0.197,modes:[[771,4,0.03,0.3],[1310,5,0.02,0.18]]},
    {wave:'impulse',fix:0.85,hit:0.004,at:0.293,modes:[[771,4,0.03,0.3],[1310,5,0.02,0.18]]}]},
  // F1 long: 20 crackles trailing on a bit longer (0.4 s), dying away.
  long:{vol:0.83,rev:0.05,max:3,gap:0.05,jit:0.03,layers:[
    {wave:'noise',bp:1400,q:0.7,dur:0.06,att:0.004,vol:0.35},
    {wave:'noise',bp:3000,bp1:2000,fdur:0.42,q:0.9,dur:0.42,att:0.01,vol:0.12},
    {wave:'impulse',fix:0.500,hit:0.0015,at:0.034,modes:[[2254,8,0.015,0.46],[3831,9,0.009,0.23]]},
    {wave:'impulse',fix:0.537,hit:0.0015,at:0.148,modes:[[3244,5,0.014,0.29],[5514,9,0.009,0.14]]},
    {wave:'impulse',fix:0.574,hit:0.0015,at:0.161,modes:[[1593,5,0.016,0.26],[2708,9,0.009,0.13]]},
    {wave:'impulse',fix:0.611,hit:0.0015,at:0.175,modes:[[2751,7,0.021,0.45],[4676,9,0.009,0.23]]},
    {wave:'impulse',fix:0.648,hit:0.0015,at:0.241,modes:[[2209,6,0.016,0.27],[3755,9,0.009,0.14]]},
    {wave:'impulse',fix:0.685,hit:0.0015,at:0.245,modes:[[3058,8,0.016,0.30],[5198,9,0.009,0.15]]},
    {wave:'impulse',fix:0.722,hit:0.0015,at:0.256,modes:[[1931,7,0.012,0.29],[3282,9,0.009,0.14]]},
    {wave:'impulse',fix:0.759,hit:0.0015,at:0.262,modes:[[2347,6,0.021,0.35],[3989,9,0.009,0.17]]},
    {wave:'impulse',fix:0.796,hit:0.0015,at:0.269,modes:[[2245,7,0.013,0.30],[3816,9,0.009,0.15]]},
    {wave:'impulse',fix:0.833,hit:0.0015,at:0.288,modes:[[1696,5,0.019,0.24],[2883,9,0.009,0.12]]},
    {wave:'impulse',fix:0.870,hit:0.0015,at:0.296,modes:[[3490,6,0.011,0.22],[5933,9,0.009,0.11]]},
    {wave:'impulse',fix:0.907,hit:0.0015,at:0.306,modes:[[2436,8,0.015,0.30],[4141,9,0.009,0.15]]},
    {wave:'impulse',fix:0.944,hit:0.0015,at:0.332,modes:[[2543,8,0.014,0.25],[4323,9,0.009,0.12]]},
    {wave:'impulse',fix:0.031,hit:0.0015,at:0.333,modes:[[3223,5,0.018,0.18],[5479,9,0.009,0.09]]},
    {wave:'impulse',fix:0.068,hit:0.0015,at:0.363,modes:[[2018,5,0.018,0.18],[3430,9,0.009,0.09]]},
    {wave:'impulse',fix:0.105,hit:0.0015,at:0.366,modes:[[2291,7,0.013,0.15],[3894,9,0.009,0.07]]},
    {wave:'impulse',fix:0.142,hit:0.0015,at:0.370,modes:[[1709,5,0.015,0.12],[2905,9,0.009,0.06]]},
    {wave:'impulse',fix:0.179,hit:0.0015,at:0.378,modes:[[2785,7,0.022,0.16],[4734,9,0.009,0.08]]},
    {wave:'impulse',fix:0.216,hit:0.0015,at:0.384,modes:[[2905,8,0.013,0.11],[4938,9,0.009,0.06]]},
    {wave:'impulse',fix:0.253,hit:0.0015,at:0.417,modes:[[2971,5,0.012,0.14],[5050,9,0.009,0.07]]},
    {wave:'impulse',fix:0.80,hit:0.004,at:0.151,modes:[[653,4,0.03,0.3],[1110,5,0.02,0.18]]},
    {wave:'impulse',fix:0.85,hit:0.004,at:0.308,modes:[[706,4,0.03,0.3],[1200,5,0.02,0.18]]}]}
};
// Shadow S3 lower: the same Hollow pulse played lower (pitch multiplier) and a little slower to swell; p = pitch.
const SPELL_SHADOW_LOW={s3:{p:1},low1:{p:0.85},low2:{p:0.75},low3:{p:0.67},edge:{p:0.75,n:'hollow_edge'}};
// Phones play little below ~250 Hz, and low2/low3 sit right there, so 'edge' is low2 with a faint copy an octave up
// that keeps it audible on a phone speaker without making it brighter on headphones.
const SPELL_SHADOW_EDGE={vol:0.19,rev:0.12,max:3,gap:0.05,jit:0.04,echo:[0.11,0.25,0.2],layers:[
    {wave:'sine',f0:392,f1:330,drop:0.22,dur:0.12,att:0.11,vol:0.35,vib:[5,15]},
    {wave:'sine',f0:466,f1:392,drop:0.22,dur:0.12,att:0.11,vol:0.25,vib:[6,15]},
    {wave:'triangle',f0:392,f1:330,drop:0.22,dur:0.12,att:0.11,vol:0.1},
    {wave:'triangle',f0:784,f1:660,drop:0.22,dur:0.12,att:0.11,vol:0.06,detune:8},
    {wave:'noise',bp:900,bp1:500,fdur:0.24,q:3,dur:0.12,att:0.12,vol:0.2,trem:[11,0.6]}]};

// ---- Round 5 (Dec 6, owner on the in-game spell sounds: spells in one school sound alike within a class (Necro's
// Lifetap/Siphon Plague/Dread, Druid's Tanglefoot/Creeping Rot/Thornlash, Enchanter, Shadow Knight); Wizard's frost has
// less going on than fire; arcane and Shadow helpful too close to their attacks; fire helpful close to frost helpful;
// nature helpful pleasing but a bit item-like). Idea: the school sets the material, the spell's KIND sets the motion: a
// small accent on top of the release (a DoT lingers, a lifetap pulls back to you, fear wobbles, a root creaks...), so
// every class gets variety by itself and new spells pick it up from their kind. Accents ~6 dB under the release.
// KIND_SFX moved into js/data/sounds.js when it went into the game (Dec 7).
// Frost attack takes (owner: frost has less going on than fire). Both keep today's ice cracks.
const SPELL_FROST={ // vol = level of today's frost release + the extra layers, all together
  // R1 cracks + glass ring: the cracks, then a cold glassy ring that beats as it fades
  ring:{vol:0.716,extra:[{wave:'impulse',fix:0.41,hit:0.002,ring:0.35,at:0.06,modes:[[1568,60,0.4,0.05],[1574,60,0.4,0.045],[2489,70,0.28,0.03],[3951,70,0.15,0.015]]}]},
  // R2 cracks + shards: the cracks, a short cold whoosh, then four tiny ice shards tinkling down
  shards:{vol:0.617,extra:[{wave:'noise',bp:3200,bp1:1600,fdur:0.18,q:1.5,dur:0.18,att:0.01,vol:0.18,at:0.02},
    {wave:'sine',f0:3136,dur:0.04,att:0.002,vol:0.05,at:0.09},{wave:'sine',f0:2637,dur:0.04,att:0.002,vol:0.05,at:0.14},
    {wave:'sine',f0:2349,dur:0.04,att:0.002,vol:0.045,at:0.2},{wave:'sine',f0:1976,dur:0.05,att:0.002,vol:0.04,at:0.27}]}
};
// Helpful takes. Arcane (owner: too close to the attack): H1 the glass bell (round 2's A2) rising; H2 a soft chord swelling
// up, no glide or sparkles. Shadow (owner: the same as the attack): H1 a dark breath drawn IN (rising, no tones); H2 a slow
// swell of the hollow tones rising, with a whisper. Frost (fire helpful sounded close to it): icy chimes, three glass notes
// going up, no tone glide. Nature (pleasing but a bit like an item): leafier, the pluck run softer, more rustle.
const SPELL_GOOD={
  arcane_bell:{vol:1.24,rev:0.12,max:3,gap:0.05,jit:0.03,layers:[
    {wave:'noise',bp:1500,bp1:3000,fdur:0.12,q:6,dur:0.04,att:0.08,vol:0.25},
    {wave:'impulse',fix:0.41,hit:0.002,ring:0.4,at:0.1,modes:[[880,40,0.45,0.08],[884,40,0.45,0.07],[2429,50,0.25,0.05],[4752,60,0.12,0.02]]}]},
  arcane_chord:{vol:0.457,rev:0.12,max:3,gap:0.05,jit:0.03,layers:[
    {wave:'triangle',f0:523,att:0.14,dur:0.3,vol:0.14,detune:6},{wave:'triangle',f0:659,att:0.16,dur:0.3,vol:0.12,detune:-6},
    {wave:'triangle',f0:784,att:0.18,dur:0.28,vol:0.1},{wave:'noise',bp:2000,q:3,att:0.15,dur:0.2,vol:0.08}]},
  shadow_breath:{vol:2.14,rev:0.1,max:3,gap:0.05,jit:0.04,layers:[
    {wave:'noise',bp:380,bp1:1000,fdur:0.3,q:3,att:0.26,dur:0.06,vol:0.5,trem:[7,0.4]},
    {wave:'noise',bp:900,bp1:2200,fdur:0.25,q:4,att:0.22,dur:0.05,vol:0.15}]},
  shadow_rise:{vol:0.219,rev:0.12,max:3,gap:0.05,jit:0.04,layers:[
    {wave:'sine',f0:294,f1:392,drop:0.35,att:0.25,dur:0.15,vol:0.35,vib:[5,15]},{wave:'sine',f0:350,f1:466,drop:0.35,att:0.25,dur:0.15,vol:0.25,vib:[6,15]},
    {wave:'triangle',f0:588,f1:784,drop:0.35,att:0.25,dur:0.15,vol:0.06,detune:8},
    {wave:'noise',bp:500,bp1:1400,fdur:0.4,q:3,att:0.25,dur:0.12,vol:0.2,trem:[11,0.6]}]},
  frost_chimes:{vol:1.07,rev:0.12,max:3,gap:0.05,jit:0.03,layers:[
    {wave:'noise',bp:3000,bp1:4500,fdur:0.25,q:2,att:0.1,dur:0.1,vol:0.15},
    {wave:'impulse',fix:0.41,hit:0.002,ring:0.35,at:0.02,modes:[[1319,60,0.3,0.04],[1323,60,0.3,0.035]]},
    {wave:'impulse',fix:0.57,hit:0.002,ring:0.35,at:0.1,modes:[[1568,60,0.3,0.04],[1573,60,0.3,0.035]]},
    {wave:'impulse',fix:0.71,hit:0.002,ring:0.35,at:0.18,modes:[[1976,60,0.35,0.04],[1982,60,0.35,0.035]]}]},
  nature_leafy:{vol:0.417,rev:0.08,max:3,gap:0.05,jit:0.03,layers:[
    {wave:'triangle',f0:380,f1:392,drop:0.02,dur:0.18,att:0.01,vol:0.2},
    {wave:'triangle',f0:480,f1:494,drop:0.02,dur:0.2,att:0.01,vol:0.17,at:0.07},
    {wave:'triangle',f0:570,f1:587,drop:0.02,dur:0.22,att:0.01,vol:0.15,at:0.14},
    {wave:'noise',bp:2600,bp1:3600,fdur:0.4,q:1.2,dur:0.38,att:0.06,vol:0.5,trem:[16,0.7]},
    {wave:'noise',bp:1200,q:1,dur:0.3,att:0.08,vol:0.2,trem:[9,0.5]}]}
};

// ---- Round 6 (Dec 7, owner: fire in general needs help: the attack crackle isn't quite there, and fire helpful is the
// crackle plus an extra ding at the end; Necro's Shadow spells are quiet: Shadow sits 70% below 300 Hz, little above 1 kHz).
const SPELL_FIRE6={
  // FA flame lick: the crackles over a soft flickering flame body (the 'lapping' layer of real fire), no thump
  lick:{vol:0.933,rev:0.06,max:3,gap:0.05,jit:0.03,layers:[
    {wave:'noise',bp:650,bp1:900,fdur:0.2,q:1.4,att:0.03,dur:0.26,vol:0.45,trem:[11,0.6],drive:1.6},
    {wave:'impulse',fix:0.100,hit:0.0015,at:0.013,modes:[[3564,6,0.017,0.54],[6058,9,0.009,0.27]]},
    {wave:'impulse',fix:0.137,hit:0.0015,at:0.027,modes:[[3263,5,0.012,0.30],[5547,9,0.009,0.15]]},
    {wave:'impulse',fix:0.174,hit:0.0015,at:0.028,modes:[[2083,8,0.014,0.28],[3541,9,0.009,0.14]]},
    {wave:'impulse',fix:0.211,hit:0.0015,at:0.055,modes:[[2781,6,0.018,0.30],[4727,9,0.009,0.15]]},
    {wave:'impulse',fix:0.248,hit:0.0015,at:0.091,modes:[[2599,8,0.018,0.38],[4418,9,0.009,0.19]]},
    {wave:'impulse',fix:0.285,hit:0.0015,at:0.136,modes:[[2413,5,0.018,0.34],[4102,9,0.009,0.17]]},
    {wave:'impulse',fix:0.322,hit:0.0015,at:0.140,modes:[[2230,7,0.010,0.26],[3791,9,0.009,0.13]]},
    {wave:'impulse',fix:0.359,hit:0.0015,at:0.152,modes:[[2726,5,0.020,0.23],[4634,9,0.009,0.12]]},
    {wave:'impulse',fix:0.396,hit:0.0015,at:0.154,modes:[[2373,5,0.013,0.36],[4034,9,0.009,0.18]]},
    {wave:'impulse',fix:0.433,hit:0.0015,at:0.168,modes:[[3454,8,0.022,0.19],[5871,9,0.009,0.10]]},
    {wave:'impulse',fix:0.470,hit:0.0015,at:0.176,modes:[[2394,6,0.019,0.18],[4069,9,0.009,0.09]]},
    {wave:'impulse',fix:0.507,hit:0.0015,at:0.189,modes:[[2139,7,0.010,0.17],[3636,9,0.009,0.09]]},
    {wave:'impulse',fix:0.544,hit:0.0015,at:0.208,modes:[[2420,6,0.013,0.27],[4114,9,0.009,0.14]]},
    {wave:'impulse',fix:0.581,hit:0.0015,at:0.238,modes:[[1802,8,0.012,0.14],[3063,9,0.009,0.07]]},
    {wave:'impulse',fix:0.618,hit:0.0015,at:0.243,modes:[[2718,6,0.022,0.17],[4620,9,0.009,0.09]]},
    {wave:'impulse',fix:0.655,hit:0.0015,at:0.277,modes:[[3139,8,0.011,0.15],[5336,9,0.009,0.07]]},
    {wave:'impulse',fix:0.80,hit:0.004,at:0.155,modes:[[613,4,0.03,0.3],[1042,5,0.02,0.18]]}]},
  // FB flare: the crackles riding on a flame that flares up and dies down
  flare:{vol:0.617,rev:0.06,max:3,gap:0.05,jit:0.03,layers:[
    {wave:'noise',bp:550,bp1:1000,fdur:0.14,q:1.2,att:0.09,dur:0.3,vol:0.5,trem:[9,0.5],drive:2},
    {wave:'impulse',fix:0.100,hit:0.0015,at:0.013,modes:[[3564,6,0.017,0.54],[6058,9,0.009,0.27]]},
    {wave:'impulse',fix:0.137,hit:0.0015,at:0.027,modes:[[3263,5,0.012,0.30],[5547,9,0.009,0.15]]},
    {wave:'impulse',fix:0.174,hit:0.0015,at:0.028,modes:[[2083,8,0.014,0.28],[3541,9,0.009,0.14]]},
    {wave:'impulse',fix:0.211,hit:0.0015,at:0.055,modes:[[2781,6,0.018,0.30],[4727,9,0.009,0.15]]},
    {wave:'impulse',fix:0.248,hit:0.0015,at:0.091,modes:[[2599,8,0.018,0.38],[4418,9,0.009,0.19]]},
    {wave:'impulse',fix:0.285,hit:0.0015,at:0.136,modes:[[2413,5,0.018,0.34],[4102,9,0.009,0.17]]},
    {wave:'impulse',fix:0.322,hit:0.0015,at:0.140,modes:[[2230,7,0.010,0.26],[3791,9,0.009,0.13]]},
    {wave:'impulse',fix:0.359,hit:0.0015,at:0.152,modes:[[2726,5,0.020,0.23],[4634,9,0.009,0.12]]},
    {wave:'impulse',fix:0.396,hit:0.0015,at:0.154,modes:[[2373,5,0.013,0.36],[4034,9,0.009,0.18]]},
    {wave:'impulse',fix:0.433,hit:0.0015,at:0.168,modes:[[3454,8,0.022,0.19],[5871,9,0.009,0.10]]},
    {wave:'impulse',fix:0.470,hit:0.0015,at:0.176,modes:[[2394,6,0.019,0.18],[4069,9,0.009,0.09]]},
    {wave:'impulse',fix:0.507,hit:0.0015,at:0.189,modes:[[2139,7,0.010,0.17],[3636,9,0.009,0.09]]},
    {wave:'impulse',fix:0.544,hit:0.0015,at:0.208,modes:[[2420,6,0.013,0.27],[4114,9,0.009,0.14]]},
    {wave:'impulse',fix:0.581,hit:0.0015,at:0.238,modes:[[1802,8,0.012,0.14],[3063,9,0.009,0.07]]},
    {wave:'impulse',fix:0.618,hit:0.0015,at:0.243,modes:[[2718,6,0.022,0.17],[4620,9,0.009,0.09]]},
    {wave:'impulse',fix:0.655,hit:0.0015,at:0.277,modes:[[3139,8,0.011,0.15],[5336,9,0.009,0.07]]},
    {wave:'impulse',fix:0.80,hit:0.004,at:0.155,modes:[[613,4,0.03,0.3],[1042,5,0.02,0.18]]}]},
  // FC embers: the crackles with a bright ember sizzle under them
  sizzle:{vol:0.912,rev:0.06,max:3,gap:0.05,jit:0.03,layers:[
    {wave:'noise',bp:4200,q:1.2,att:0.02,dur:0.34,vol:0.18,trem:[37,0.7]},
    {wave:'noise',bp:650,bp1:900,fdur:0.2,q:1.4,att:0.03,dur:0.26,vol:0.25,trem:[11,0.6],drive:1.6},
    {wave:'impulse',fix:0.100,hit:0.0015,at:0.013,modes:[[3564,6,0.017,0.54],[6058,9,0.009,0.27]]},
    {wave:'impulse',fix:0.137,hit:0.0015,at:0.027,modes:[[3263,5,0.012,0.30],[5547,9,0.009,0.15]]},
    {wave:'impulse',fix:0.174,hit:0.0015,at:0.028,modes:[[2083,8,0.014,0.28],[3541,9,0.009,0.14]]},
    {wave:'impulse',fix:0.211,hit:0.0015,at:0.055,modes:[[2781,6,0.018,0.30],[4727,9,0.009,0.15]]},
    {wave:'impulse',fix:0.248,hit:0.0015,at:0.091,modes:[[2599,8,0.018,0.38],[4418,9,0.009,0.19]]},
    {wave:'impulse',fix:0.285,hit:0.0015,at:0.136,modes:[[2413,5,0.018,0.34],[4102,9,0.009,0.17]]},
    {wave:'impulse',fix:0.322,hit:0.0015,at:0.140,modes:[[2230,7,0.010,0.26],[3791,9,0.009,0.13]]},
    {wave:'impulse',fix:0.359,hit:0.0015,at:0.152,modes:[[2726,5,0.020,0.23],[4634,9,0.009,0.12]]},
    {wave:'impulse',fix:0.396,hit:0.0015,at:0.154,modes:[[2373,5,0.013,0.36],[4034,9,0.009,0.18]]},
    {wave:'impulse',fix:0.433,hit:0.0015,at:0.168,modes:[[3454,8,0.022,0.19],[5871,9,0.009,0.10]]},
    {wave:'impulse',fix:0.470,hit:0.0015,at:0.176,modes:[[2394,6,0.019,0.18],[4069,9,0.009,0.09]]},
    {wave:'impulse',fix:0.507,hit:0.0015,at:0.189,modes:[[2139,7,0.010,0.17],[3636,9,0.009,0.09]]},
    {wave:'impulse',fix:0.544,hit:0.0015,at:0.208,modes:[[2420,6,0.013,0.27],[4114,9,0.009,0.14]]},
    {wave:'impulse',fix:0.581,hit:0.0015,at:0.238,modes:[[1802,8,0.012,0.14],[3063,9,0.009,0.07]]},
    {wave:'impulse',fix:0.618,hit:0.0015,at:0.243,modes:[[2718,6,0.022,0.17],[4620,9,0.009,0.09]]},
    {wave:'impulse',fix:0.655,hit:0.0015,at:0.277,modes:[[3139,8,0.011,0.15],[5336,9,0.009,0.07]]},
    {wave:'impulse',fix:0.80,hit:0.004,at:0.155,modes:[[613,4,0.03,0.3],[1042,5,0.02,0.18]]}]}
};
const SPELL_FIREGOOD6={
  // HA warm flare: a flame catching and flaring up, a few crackles, no tone
  flare:{vol:0.776,rev:0.08,max:3,gap:0.05,jit:0.03,layers:[
    {wave:'noise',bp:450,bp1:1100,fdur:0.3,q:1.2,att:0.18,dur:0.16,vol:0.5,trem:[9,0.5],drive:1.8},
    {wave:'impulse',fix:0.200,hit:0.0015,at:0.105,modes:[[1864,5,0.016,0.34],[3168,9,0.009,0.17]]},
    {wave:'impulse',fix:0.241,hit:0.0015,at:0.119,modes:[[3213,7,0.015,0.26],[5462,9,0.009,0.13]]},
    {wave:'impulse',fix:0.282,hit:0.0015,at:0.207,modes:[[1537,6,0.014,0.31],[2612,9,0.009,0.15]]},
    {wave:'impulse',fix:0.323,hit:0.0015,at:0.239,modes:[[1609,7,0.014,0.30],[2735,9,0.009,0.15]]},
    {wave:'impulse',fix:0.364,hit:0.0015,at:0.258,modes:[[1826,7,0.014,0.20],[3104,9,0.009,0.10]]},
    {wave:'impulse',fix:0.405,hit:0.0015,at:0.348,modes:[[2943,7,0.013,0.19],[5003,9,0.009,0.10]]},
    {wave:'impulse',fix:0.446,hit:0.0015,at:0.357,modes:[[3351,6,0.012,0.19],[5696,9,0.009,0.10]]},
    {wave:'impulse',fix:0.487,hit:0.0015,at:0.365,modes:[[2417,7,0.016,0.17],[4108,9,0.009,0.09]]}]},
  // HB hearth: a low warm chord swelling like a campfire, a soft crackle bed
  hearth:{vol:0.479,rev:0.08,max:3,gap:0.05,jit:0.03,layers:[
    {wave:'triangle',f0:392,att:0.16,dur:0.3,vol:0.16,detune:7},
    {wave:'triangle',f0:587,att:0.18,dur:0.28,vol:0.12,detune:-7},
    {wave:'noise',bp:700,q:1.3,att:0.15,dur:0.3,vol:0.25,trem:[10,0.5]},
    {wave:'impulse',fix:0.400,hit:0.0015,at:0.064,modes:[[2473,6,0.011,0.32],[4204,9,0.009,0.16]]},
    {wave:'impulse',fix:0.441,hit:0.0015,at:0.086,modes:[[3030,6,0.015,0.27],[5151,9,0.009,0.14]]},
    {wave:'impulse',fix:0.482,hit:0.0015,at:0.092,modes:[[1939,5,0.017,0.20],[3296,9,0.009,0.10]]},
    {wave:'impulse',fix:0.523,hit:0.0015,at:0.116,modes:[[2908,7,0.011,0.20],[4943,9,0.009,0.10]]},
    {wave:'impulse',fix:0.564,hit:0.0015,at:0.117,modes:[[2767,6,0.012,0.17],[4703,9,0.009,0.09]]},
    {wave:'impulse',fix:0.605,hit:0.0015,at:0.122,modes:[[3157,6,0.014,0.15],[5366,9,0.009,0.07]]},
    {wave:'impulse',fix:0.646,hit:0.0015,at:0.152,modes:[[1776,5,0.020,0.15],[3019,9,0.009,0.07]]},
    {wave:'impulse',fix:0.687,hit:0.0015,at:0.170,modes:[[2868,7,0.019,0.19],[4875,9,0.009,0.10]]},
    {wave:'impulse',fix:0.728,hit:0.0015,at:0.352,modes:[[2256,5,0.020,0.11],[3835,9,0.009,0.06]]}]},
  // HC rising embers: crackles climbing in pitch and thickening, ending in a soft whoof
  ember:{vol:0.582,rev:0.08,max:3,gap:0.05,jit:0.03,layers:[
    {wave:'impulse',fix:0.600,hit:0.0015,at:0.023,modes:[[1300,5,0.014,0.17],[2210,9,0.009,0.09]]},
    {wave:'impulse',fix:0.641,hit:0.0015,at:0.031,modes:[[1492,6,0.018,0.18],[2536,9,0.009,0.09]]},
    {wave:'impulse',fix:0.682,hit:0.0015,at:0.051,modes:[[1684,7,0.018,0.26],[2862,9,0.009,0.13]]},
    {wave:'impulse',fix:0.723,hit:0.0015,at:0.058,modes:[[1876,7,0.017,0.18],[3189,9,0.009,0.09]]},
    {wave:'impulse',fix:0.764,hit:0.0015,at:0.059,modes:[[2069,6,0.014,0.25],[3517,9,0.009,0.12]]},
    {wave:'impulse',fix:0.805,hit:0.0015,at:0.065,modes:[[2261,7,0.016,0.30],[3843,9,0.009,0.15]]},
    {wave:'impulse',fix:0.846,hit:0.0015,at:0.076,modes:[[2453,6,0.011,0.22],[4170,9,0.009,0.11]]},
    {wave:'impulse',fix:0.887,hit:0.0015,at:0.113,modes:[[2646,6,0.020,0.32],[4498,9,0.009,0.16]]},
    {wave:'impulse',fix:0.928,hit:0.0015,at:0.140,modes:[[2838,6,0.012,0.35],[4824,9,0.009,0.17]]},
    {wave:'impulse',fix:0.019,hit:0.0015,at:0.159,modes:[[3030,5,0.013,0.41],[5151,9,0.009,0.20]]},
    {wave:'impulse',fix:0.060,hit:0.0015,at:0.163,modes:[[3223,5,0.012,0.38],[5479,9,0.009,0.19]]},
    {wave:'impulse',fix:0.101,hit:0.0015,at:0.244,modes:[[3415,6,0.018,0.38],[5805,9,0.009,0.19]]},
    {wave:'impulse',fix:0.142,hit:0.0015,at:0.280,modes:[[3607,6,0.010,0.48],[6131,9,0.009,0.24]]},
    {wave:'impulse',fix:0.183,hit:0.0015,at:0.285,modes:[[3800,5,0.017,0.38],[6460,9,0.009,0.19]]},
    {wave:'noise',bp:700,bp1:1000,fdur:0.15,q:1.2,att:0.1,dur:0.18,vol:0.4,at:0.22,drive:1.6}]}
};
// Shadow takes: Q1 louder (today's, ~3 dB up); Q2 present: louder with its octave copy and whisper lifted into the
// range phones and ears pick up best, so it reads as loud as the other schools without getting harsh.
const SPELL_SHADOW6={louder:{gain:1.41},present:{vol:0.23,rev:0.12,max:3,gap:0.05,jit:0.04,echo:[0.11,0.25,0.2],layers:[
    {wave:'sine',f0:294,f1:248,drop:0.22,dur:0.12,att:0.11,vol:0.35,vib:[5,15]},
    {wave:'sine',f0:350,f1:294,drop:0.22,dur:0.12,att:0.11,vol:0.25,vib:[6,15]},
    {wave:'triangle',f0:294,f1:248,drop:0.22,dur:0.12,att:0.11,vol:0.1},
    {wave:'triangle',f0:588,f1:495,drop:0.22,dur:0.12,att:0.11,vol:0.3,detune:8},
    {wave:'noise',bp:1300,bp1:700,fdur:0.24,q:3,dur:0.12,att:0.12,vol:0.6,trem:[11,0.6]}]}};
