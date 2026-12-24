// Sound recipes (numbers only): every sound is built in the browser from these by js/audio.js, no audio files.
// v0.257 take B (owner: v0.256 "sounds like Pong, too clicky"): noise leads, tones only support; each hit is
// transient (the contact) + body (the weight, with soft distortion so phone speakers carry it) + room echo.
// Layer fields are described in js/audio.js (sfxLayer). Per sound: vol (level), rev (room echo send), echo [delay s,
// feedback, wet], max copies at once, gap (min s between plays), jit (random pitch ±), cd (longer anti-spam cooldown).
// Phone speakers: keep the energy 200 Hz–3 kHz; "weight" comes from a fast pitch drop + distortion, not deep bass.
const SFX_BASE=1;                   // overall level before the player's volume setting (Dec 13: 0.5 → 1 after the level pass evened every sound down to the spells' level)
const SFX_MASTER=2.4;               // live boost after the compressor, then a limiter. 2 → 2.4 on Dec 15 (MASTER1; owner 00:35: raise everything 15-20%, don't blast players' ears, he sets the rest on the Master volume slider). Past about 3.5 the limiter flattens hits while spells and cries keep rising, which undoes the approved balance: tools/master_measure.py
const SFX_MODE=2;                   // ringing filters let little through, so their gain is scaled by Q times this
const SFX_ROOM={len:0.25,lp:2500};  // the shared room echo: length in s, darkened above lp Hz (v0.260: shorter, owner found 0.4 too chamber-like)
const SOUNDS={
  // LVL1 (owner, Dec 20 00:34: "I like the music box climb"): three soft music-box notes climbing over a low bell, with the confetti
  level_up:{vol:0.22,rev:0.14,layers:[{wave:"impulse",fix:0.41,hit:0.002,ring:0.55,modes:[[784,80,0.55,0.5],[786,80,0.5,0.35],[1568,80,0.22,0.12],[2352,80,0.1,0.04]]},{wave:"impulse",fix:0.41,hit:0.002,ring:0.55,at:0.12,p:1.26,modes:[[784,80,0.55,0.5],[786,80,0.5,0.35],[1568,80,0.22,0.12],[2352,80,0.1,0.04]]},{wave:"impulse",fix:0.41,hit:0.002,ring:0.6,at:0.24,p:1.4983,modes:[[784,80,0.9,0.5],[786,80,0.85,0.35],[1568,80,0.3,0.12],[2352,80,0.12,0.04]]},{wave:"impulse",fix:0.41,hit:0.003,ring:0.45,at:0.24,modes:[[392,60,1.2,0.35],[394,60,1.1,0.25],[784,60,0.6,0.1],[1082,60,0.4,0.06]]}]},
  // v0.260 (owner on v0.259: blade/blunt/fist too alike; crit ring good but too ringy; everything too echoey, "like a
  // chamber"): each weapon gets its own colour, room echo cut way down, crit rings shimmer (two close notes beating
  // against each other, "back and forth") instead of echoing.
  // Blade (sword, dagger, axe), v0.262 (owner: "too much like a stick breaking"): no crackly tick; a smooth slicing
  // swish that falls in pitch, a soft cut-into-flesh thud, and a faint high metal shimmer.
  hit_blade:{vol:1.17,rev:0.05,max:3,gap:0.04,jit:0.05,layers:[
    {wave:'noise',bp:2600,bp1:1300,fdur:0.11,q:1.2,dur:0.12,att:0.008,vol:0.55},
    {wave:'noise',lp:500,dur:0.05,att:0.004,vol:0.45},
    {wave:'sine',f0:3300,dur:0.09,att:0.004,vol:0.04},{wave:'sine',f0:3311,dur:0.09,att:0.004,vol:0.04}]},
  // Blunt (mace, staff, club), v0.262 (owner: "too deep compared to the blade"): higher, lighter thump, same wooden knock.
  hit_blunt:{vol:1.63,rev:0.05,max:3,gap:0.04,jit:0.05,layers:[
    {wave:'sine',f0:340,f1:170,drop:0.04,dur:0.08,vol:0.14,drive:2},
    {wave:'impulse',hit:0.005,modes:[[420,10,0.09,0.6],[760,12,0.07,0.5],[1180,14,0.05,0.35]]},
    {wave:'noise',bp:700,q:1,dur:0.04,vol:0.45}]},
  // Fist (Monk, bare hands): a skin slap, short and dry, a soft padded body; no knock, no ring.
  hit_fist:{vol:2.48,rev:0.03,max:3,gap:0.04,jit:0.06,layers:[
    {wave:'noise',bp:2600,q:0.7,dur:0.01,vol:0.55},
    {wave:'noise',bp:900,q:1.2,dur:0.03,vol:0.4},
    {wave:'noise',lp:300,dur:0.06,vol:0.5,drive:2}]},
  // Crits, v0.262 (owner: the blade ring sounded like the blade bouncing off; blunt ring liked but too much; fist crit
  // sounded blunt). Blade: a bigger, longer slice that lands twice, deeper cut, no ring. Blunt: heavy, with a short,
  // quiet shimmering ring behind it. Fist: a bigger double slap, bright, no deep thump.
  crit_blade:{vol:0.871,rev:0.06,max:2,gap:0.05,jit:0.03,layers:[
    {wave:'noise',bp:2400,bp1:1000,fdur:0.15,q:1.2,dur:0.16,att:0.006,vol:0.6},
    {wave:'noise',bp:2000,bp1:900,fdur:0.1,q:1.5,dur:0.1,att:0.004,vol:0.45,at:0.03},
    {wave:'noise',lp:450,dur:0.08,att:0.004,vol:0.6,drive:2.5},
    {wave:'sine',f0:200,f1:90,drop:0.05,dur:0.09,vol:0.3,drive:2}]},
  crit_blunt:{vol:1.54,rev:0.06,max:2,gap:0.05,jit:0.03,layers:[
    {wave:'sine',f0:300,f1:150,drop:0.05,dur:0.11,vol:0.16,drive:3},
    {wave:'impulse',hit:0.005,at:0.035,modes:[[380,10,0.08,0.45],[720,12,0.06,0.35]]},
    {wave:'impulse',hit:0.006,modes:[[360,10,0.12,0.65],[680,12,0.09,0.55],[1080,14,0.06,0.4]]},
    {wave:'impulse',ring:0.1,modes:[[1250,35,0.12,0.1],[1256,35,0.12,0.1]]},
    {wave:'noise',bp:650,q:1,dur:0.05,vol:0.5},{wave:'noise',bp:650,q:1,dur:0.035,vol:0.4,at:0.03}]},
  // Fist crit, v0.265 (owner: didn't like it; liked how the blade crit is "similar to the blade"): the normal fist slap,
  // bigger and a touch lower, landing twice.
  crit_fist:{vol:2.51,rev:0.04,max:2,gap:0.05,jit:0.04,layers:[
    {wave:'noise',bp:2300,q:0.7,dur:0.012,vol:0.6},
    {wave:'noise',bp:800,q:1.2,dur:0.04,vol:0.45},
    {wave:'noise',lp:280,dur:0.08,vol:0.55,drive:2},
    {wave:'noise',bp:2100,q:0.7,dur:0.01,vol:0.45,at:0.03},
    {wave:'noise',bp:750,q:1.2,dur:0.035,vol:0.35,at:0.03}]},
  // Something hits you: a muffled thud (nothing above ~2 kHz) with a faint breathy "oof", so it reads as "on you".
  hurt:{vol:0.594,rev:0.05,max:2,gap:0.08,jit:0.06,layers:[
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
  notice_rat:{vol:0.376,rev:0.04,max:2,gap:0.3,jit:0.06,layers:[
    {wave:'triangle',f0:1700,f1:2500,drop:0.035,dur:0.05,att:0.004,vol:0.5,vib:[38,60]},
    {wave:'triangle',f0:2500,f1:1600,drop:0.05,dur:0.06,att:0.002,vol:0.45,at:0.045},
    {wave:'sawtooth',f0:1700,f1:2400,drop:0.04,dur:0.09,att:0.004,vol:0.05,bp:2000,q:3},
    {wave:'triangle',f0:1900,f1:2800,drop:0.035,dur:0.05,att:0.004,vol:0.45,at:0.15,vib:[38,60]},
    {wave:'triangle',f0:2800,f1:1800,drop:0.06,dur:0.07,att:0.002,vol:0.4,at:0.195}]},
  // Rat dying: one long squeal falling away, wobbling, then a soft flop.
  die_rat:{vol:0.257,rev:0.05,max:2,gap:0.1,jit:0.06,layers:[
    {wave:'triangle',f0:2600,f1:900,drop:0.22,dur:0.24,att:0.006,vol:0.5,vib:[22,90]},
    {wave:'sawtooth',f0:2600,f1:900,drop:0.22,dur:0.22,att:0.006,vol:0.05,bp:1600,q:2},
    {wave:'noise',bp:500,q:1.2,dur:0.05,vol:0.35,at:0.2}]},
  // Wolf noticing you: a rough snarl rising into a growl (the roughness is a fast flutter on a buzzy tone).
  // 1.033 -> 0.82 (owner, Dec 14 21:54: a little lower than the other cries; its attack and death are unchanged)
  // 0.82 -> 0.58 (owner, Dec 14 22:16, asked twice: snarl still loud)
  notice_wolf:{vol:0.58,rev:0.06,max:2,gap:0.4,jit:0.05,layers:[
    {wave:'sawtooth',f0:95,f1:135,drop:0.4,dur:0.5,att:0.06,vol:0.5,bp:520,q:1.4,drive:3,trem:[27,0.8]},
    {wave:'noise',bp:420,q:2.5,dur:0.48,att:0.05,vol:0.45,trem:[27,0.9]},
    {wave:'noise',bp:1300,q:2,dur:0.35,att:0.08,vol:0.12,at:0.08,trem:[31,0.9]}]},
  // Wolf dying: a sharp yelp that breaks into a falling whimper.
  die_wolf:{vol:0.308,rev:0.06,max:2,gap:0.1,jit:0.05,layers:[
    {wave:'triangle',f0:560,f1:980,drop:0.04,dur:0.06,att:0.004,vol:0.5},
    {wave:'triangle',f0:980,f1:400,drop:0.34,dur:0.36,att:0.004,vol:0.45,at:0.05,vib:[9,70]},
    {wave:'sawtooth',f0:980,f1:400,drop:0.34,dur:0.3,att:0.01,vol:0.07,at:0.05,bp:800,q:2},
    {wave:'noise',bp:700,q:2,dur:0.3,att:0.02,vol:0.12,at:0.05},
    {wave:'noise',bp:450,q:1.2,dur:0.06,vol:0.35,at:0.36}]},
  // Skeleton noticing you: a quick dry bone rattle and a jaw clack.
  // (Dec 14: its clicks read the fixed noise now, like the other clicks; they swung ~6 dB from play to play)
  notice_skel:{vol:1.3,rev:0.05,max:2,gap:0.3,jit:0.04,layers:[
    {wave:'impulse',fix:0.31,hit:0.002,modes:[[1500,16,0.03,0.4],[2400,18,0.025,0.3]]},
    {wave:'impulse',fix:0.31,hit:0.002,at:0.035,p:1.12,modes:[[1500,16,0.03,0.35],[2400,18,0.025,0.25]]},
    {wave:'impulse',fix:0.31,hit:0.002,at:0.06,p:0.92,modes:[[1500,16,0.03,0.4],[2400,18,0.025,0.3]]},
    {wave:'impulse',fix:0.31,hit:0.002,at:0.1,p:1.2,modes:[[1500,16,0.03,0.3],[2400,18,0.025,0.25]]},
    {wave:'impulse',fix:0.31,hit:0.002,at:0.125,p:1.02,modes:[[1500,16,0.03,0.35],[2400,18,0.025,0.25]]},
    {wave:'impulse',fix:0.31,hit:0.002,at:0.165,p:0.95,modes:[[1500,16,0.03,0.3],[2400,18,0.025,0.2]]},
    {wave:'noise',bp:2000,q:1.5,dur:0.2,att:0.01,vol:0.08,trem:[30,1]},
    {wave:'impulse',fix:0.31,hit:0.003,at:0.26,modes:[[850,14,0.05,0.6],[1700,16,0.035,0.4]]},
    {wave:'impulse',fix:0.31,hit:0.003,at:0.31,p:1.1,modes:[[850,14,0.05,0.5],[1700,16,0.035,0.35]]}]},
  // Skeleton dying: the bones clatter down, spreading out and slowing, ending lower as they land.
  die_skel:{vol:1.1,rev:0.06,max:2,gap:0.1,jit:0.04,layers:[
    {wave:'impulse',fix:0.31,hit:0.002,modes:[[1300,15,0.04,0.45],[2200,17,0.03,0.3]]},
    {wave:'impulse',fix:0.31,hit:0.002,at:0.05,p:1.15,modes:[[1300,15,0.04,0.4],[2200,17,0.03,0.3]]},
    {wave:'impulse',fix:0.31,hit:0.002,at:0.09,p:0.9,modes:[[1300,15,0.04,0.45],[2200,17,0.03,0.3]]},
    {wave:'impulse',fix:0.31,hit:0.002,at:0.15,p:1.05,modes:[[1300,15,0.04,0.4],[2200,17,0.03,0.25]]},
    {wave:'impulse',fix:0.31,hit:0.003,at:0.22,p:0.8,modes:[[1300,14,0.05,0.45],[2200,16,0.04,0.3]]},
    {wave:'impulse',fix:0.31,hit:0.003,at:0.31,p:0.85,modes:[[1300,14,0.05,0.35],[2200,16,0.04,0.25]]},
    {wave:'impulse',fix:0.31,hit:0.004,at:0.42,p:0.65,modes:[[1300,12,0.07,0.5],[2200,14,0.05,0.3]]},
    {wave:'impulse',fix:0.31,hit:0.005,at:0.47,modes:[[600,10,0.07,0.55],[1100,12,0.05,0.35]]},
    {wave:'noise',bp:600,q:1.2,dur:0.06,vol:0.3,at:0.47}]}
  ,
  // ---- Monsters, round 2 (v0.280, owner Nov 30: notice, attack and death are three different sounds per family; the
  // warning ding was dropped because each notice sound is its own warning). attack_* plays when that monster's hit
  // lands on you, with the shared "hurt" thud kept underneath, quieter, so "it hit me" reads the same everywhere.
  // Rat bite: a tiny chirp and a click of teeth.
  attack_rat:{vol:0.484,rev:0.03,max:2,gap:0.08,jit:0.08,layers:[
    {wave:'triangle',f0:2200,f1:1700,drop:0.04,dur:0.05,att:0.002,vol:0.35},
    {wave:'impulse',fix:0.31,hit:0.002,at:0.01,modes:[[2600,18,0.02,0.4],[3400,20,0.015,0.25]]},
    {wave:'impulse',fix:0.31,hit:0.002,at:0.04,p:0.9,modes:[[2600,18,0.02,0.3],[3400,20,0.015,0.2]]}]},
  // Wolf snap: the jaws clack shut with a short snarl.
  attack_wolf:{vol:0.638,rev:0.04,max:2,gap:0.08,jit:0.06,layers:[
    {wave:'sawtooth',f0:130,f1:105,drop:0.12,dur:0.14,att:0.01,vol:0.45,bp:560,q:1.4,drive:3,trem:[30,0.8]},
    {wave:'impulse',fix:0.31,hit:0.003,at:0.07,modes:[[950,12,0.04,0.6],[1700,14,0.03,0.4]]},
    {wave:'noise',bp:450,q:2,dur:0.12,vol:0.25,trem:[30,0.9]}]},
  // Skeleton sword: a dry bony swish and a clack.
  attack_skel:{vol:0.923,rev:0.04,max:2,gap:0.08,jit:0.05,layers:[
    {wave:'noise',bp:1900,bp1:900,fdur:0.09,q:1.5,dur:0.1,att:0.01,vol:0.4},
    {wave:'impulse',fix:0.31,hit:0.002,at:0.08,modes:[[1500,16,0.035,0.5],[2500,18,0.025,0.35]]},
    {wave:'impulse',fix:0.31,hit:0.002,at:0.105,p:1.15,modes:[[1500,16,0.03,0.3],[2500,18,0.02,0.2]]}]},
  // Beetles: a dry chitter (fast clicks), a pincer snap, and a shell crunch.
  notice_beetle:{vol:2.291,rev:0.04,max:2,gap:0.3,jit:0.05,layers:[
    {wave:'noise',bp:2300,q:3,dur:0.28,att:0.02,vol:0.5,trem:[42,1]},
    {wave:'noise',bp:1400,q:3,dur:0.22,att:0.02,vol:0.25,at:0.05,trem:[37,1]}]},
  attack_beetle:{vol:1.108,rev:0.03,max:2,gap:0.08,jit:0.06,layers:[
    {wave:'impulse',fix:0.31,hit:0.002,modes:[[1500,12,0.035,0.5],[1050,10,0.035,0.4]]},
    {wave:'impulse',fix:0.31,hit:0.002,at:0.05,p:0.85,modes:[[1500,12,0.045,0.55],[1050,10,0.04,0.45]]}]},
  die_beetle:{vol:1.679,rev:0.05,max:2,gap:0.1,jit:0.05,layers:[
    {wave:'noise',bp:1800,q:1.5,dur:0.08,vol:0.5,trem:[60,1]},
    {wave:'noise',bp:900,q:1.2,dur:0.12,vol:0.35,at:0.04,trem:[45,1]},
    {wave:'noise',bp:2200,q:3,dur:0.25,att:0.01,vol:0.18,at:0.12,trem:[25,1]},
    {wave:'noise',bp:500,q:1.2,dur:0.05,vol:0.3,at:0.32}]},
  // Boar: two wet snorts and a grunt; a short grunt behind the tusks; a rough squeal that ends in a grunt.
  notice_boar:{vol:1.135,rev:0.05,max:2,gap:0.4,jit:0.05,layers:[
    {wave:'noise',lp:900,lp1:400,fdur:0.08,dur:0.08,att:0.01,vol:0.5},
    {wave:'noise',lp:900,lp1:400,fdur:0.08,dur:0.08,att:0.01,vol:0.5,at:0.12},
    {wave:'sawtooth',f0:150,f1:120,drop:0.2,dur:0.22,att:0.02,vol:0.5,at:0.24,bp:650,q:1.3,drive:3,trem:[18,0.7]}]},
  attack_boar:{vol:0.653,rev:0.04,max:2,gap:0.08,jit:0.05,layers:[
    {wave:'sawtooth',f0:170,f1:120,drop:0.1,dur:0.12,att:0.01,vol:0.5,bp:700,q:1.3,drive:3,trem:[20,0.6]},
    {wave:'noise',bp:600,q:1,dur:0.05,vol:0.35,at:0.06}]},
  die_boar:{vol:0.367,rev:0.05,max:2,gap:0.1,jit:0.05,layers:[
    {wave:'sawtooth',f0:1250,f1:520,drop:0.35,dur:0.36,att:0.01,vol:0.3,bp:1000,q:1.5,drive:2.5,vib:[14,60]},
    {wave:'sawtooth',f0:140,f1:95,drop:0.2,dur:0.22,att:0.02,vol:0.45,at:0.36,bp:600,q:1.3,drive:3,trem:[16,0.7]}]},
  // Levels (owner, Dec 14 21:28: "the zombies are pretty loud"): -2.5 dB, and one groan at a time; a pack waking stacked them.
  // Shambling corpse: a low throaty groan; a wet slap; a long groan sinking away and a slump.
  notice_dead:{vol:0.66,rev:0.06,max:1,gap:0.9,jit:0.05,layers:[
    {wave:'sawtooth',f0:105,f1:125,drop:0.5,dur:0.55,att:0.12,vol:0.5,bp:480,q:2,drive:2,vib:[5,40],trem:[7,0.4]},
    {wave:'noise',bp:700,q:3,dur:0.5,att:0.12,vol:0.18,trem:[7,0.5]}]},
  attack_dead:{vol:0.977,rev:0.04,max:2,gap:0.08,jit:0.06,layers:[
    {wave:'noise',bp:800,q:1,dur:0.06,att:0.003,vol:0.5},{wave:'noise',lp:400,dur:0.08,vol:0.4,drive:2},
    {wave:'sawtooth',f0:115,f1:95,drop:0.12,dur:0.13,att:0.02,vol:0.3,bp:500,q:2}]},
  die_dead:{vol:0.44,rev:0.06,max:1,gap:0.3,jit:0.05,layers:[
    {wave:'sawtooth',f0:120,f1:70,drop:0.7,dur:0.75,att:0.05,vol:0.5,bp:450,q:2,drive:2,vib:[4,50],trem:[6,0.5]},
    {wave:'noise',bp:500,q:1.2,dur:0.08,vol:0.35,at:0.7}]},
  // The Weeping Bride: a ghostly wail rising; a sharp shriek; the wail falling away.
  notice_bride:{vol:0.221,rev:0.12,max:1,gap:0.6,jit:0.03,layers:[
    {wave:'sine',f0:620,f1:930,drop:0.6,dur:0.7,att:0.15,vol:0.45,vib:[5,45]},
    {wave:'sine',f0:1240,f1:1860,drop:0.6,dur:0.6,att:0.15,vol:0.08,vib:[5,45]},
    {wave:'noise',bp:1600,q:2,dur:0.6,att:0.15,vol:0.12}]},
  attack_bride:{vol:0.298,rev:0.1,max:1,gap:0.08,jit:0.04,layers:[
    {wave:'triangle',f0:1300,f1:950,drop:0.15,dur:0.16,att:0.005,vol:0.4,vib:[9,60]},
    {wave:'noise',bp:2400,q:2,dur:0.12,att:0.005,vol:0.2}]},
  die_bride:{vol:0.148,rev:0.15,max:1,gap:0.1,jit:0.03,layers:[
    {wave:'sine',f0:930,f1:300,drop:1,dur:1.05,att:0.03,vol:0.45,vib:[5,60]},
    {wave:'sine',f0:1860,f1:600,drop:1,dur:0.9,att:0.03,vol:0.07,vib:[5,60]},
    {wave:'noise',bp:1400,bp1:500,fdur:1,q:2,dur:1,att:0.03,vol:0.1}]},
  // Cultists (people): a shouted "hah!", an effort grunt with a swish, a falling "ahh". Two vowel bands (~700 and
  // ~1150 Hz) on a buzzy tone make it read as a voice; bosses play it lower (MOB_SFX).
  notice_cult:{vol:1.216,rev:0.06,max:2,gap:0.4,jit:0.05,layers:[
    {wave:'sawtooth',f0:150,f1:195,drop:0.08,dur:0.22,att:0.015,vol:0.55,bp:720,q:3,drive:1.5},
    {wave:'sawtooth',f0:150,f1:195,drop:0.08,dur:0.22,att:0.015,vol:0.35,bp:1150,q:4},
    {wave:'noise',bp:1800,q:2,dur:0.05,att:0.005,vol:0.15}]},
  attack_cult:{vol:0.944,rev:0.04,max:2,gap:0.08,jit:0.06,layers:[
    {wave:'sawtooth',f0:140,f1:115,drop:0.1,dur:0.11,att:0.01,vol:0.5,bp:650,q:3,drive:1.5},
    {wave:'sawtooth',f0:140,f1:115,drop:0.1,dur:0.11,att:0.01,vol:0.3,bp:1050,q:4},
    {wave:'noise',bp:1500,bp1:700,fdur:0.1,q:1.5,dur:0.1,att:0.01,vol:0.25,at:0.04}]},
  die_cult:{vol:0.653,rev:0.06,max:2,gap:0.1,jit:0.05,layers:[
    {wave:'sawtooth',f0:175,f1:95,drop:0.5,dur:0.55,att:0.02,vol:0.5,bp:700,bp1:500,fdur:0.5,q:3,drive:1.5},
    {wave:'sawtooth',f0:175,f1:95,drop:0.5,dur:0.5,att:0.02,vol:0.3,bp:1100,bp1:800,fdur:0.5,q:4},
    {wave:'noise',bp:500,q:1.2,dur:0.06,vol:0.3,at:0.52}]},
  // Wisps: an airy flare rising; a crackle of embers; a puff going out.
  notice_wisp:{vol:0.602,rev:0.08,max:2,gap:0.4,jit:0.05,layers:[
    {wave:'noise',bp:900,bp1:2800,fdur:0.3,q:2,dur:0.08,att:0.25,vol:0.45},
    {wave:'sine',f0:880,f1:1400,drop:0.3,dur:0.1,att:0.25,vol:0.2}]},
  attack_wisp:{vol:1.06,rev:0.05,max:2,gap:0.08,jit:0.08,layers:[
    {wave:'noise',bp:2400,q:1.2,dur:0.08,att:0.003,vol:0.4,trem:[55,1]},
    {wave:'impulse',fix:0.31,hit:0.002,at:0.02,modes:[[2200,10,0.015,0.4]]},{wave:'impulse',fix:0.31,hit:0.002,at:0.06,p:0.8,modes:[[2200,10,0.015,0.3]]}]},
  die_wisp:{vol:0.589,rev:0.08,max:2,gap:0.1,jit:0.05,layers:[
    {wave:'noise',bp:2200,bp1:450,fdur:0.4,q:2,dur:0.42,att:0.01,vol:0.4},
    {wave:'sine',f0:1400,f1:500,drop:0.4,dur:0.4,att:0.01,vol:0.15}]}
  ,
  // ---- Loot (v0.286)
  // Coins (v0.287, owner: only when buying and selling; lighter, ring-like, a "cha-ching", not bones): a short slide of coins
  // ("cha"), four thin coin ticks on coin-plate partials (no low knock: a knock is what made them sound like bone), and a
  // small ringing bell at the end ("ching"). After research: Diablo 2's gem ding, coin metal has almost nothing below 2 kHz.
  coins:{vol:1,rev:0.06,max:1,gap:0.15,jit:0.04,layers:[
    {wave:'noise',bp:7000,q:1.2,dur:0.07,att:0.003,trem:[45,0.9],vol:0.12},
    {wave:'impulse',fix:0.11,hit:0.0015,ring:0.3,modes:[[2400,70,0.18,0.08],[4150,70,0.22,0.12],[5590,70,0.16,0.08],[9380,70,0.1,0.05]]},
    {wave:'impulse',fix:0.11,hit:0.0015,ring:0.3,at:0.035,p:0.94,modes:[[2400,70,0.18,0.07],[4150,70,0.22,0.1],[5590,70,0.16,0.07],[9380,70,0.1,0.04]]},
    {wave:'impulse',fix:0.11,hit:0.0015,ring:0.3,at:0.075,p:1.12,modes:[[2400,70,0.18,0.06],[4150,70,0.22,0.08],[5590,70,0.16,0.06],[9380,70,0.1,0.035]]},
    {wave:'impulse',fix:0.11,hit:0.0015,ring:0.3,at:0.12,p:0.98,modes:[[2400,70,0.18,0.05],[4150,70,0.22,0.07],[5590,70,0.16,0.05],[9380,70,0.1,0.03]]},
    {wave:'impulse',fix:0.41,hit:0.002,ring:0.5,at:0.16,modes:[[3150,90,0.7,0.12],[3156,90,0.7,0.1],[8690,90,0.35,0.05]]}]},
  // Summon key (round 2, owner: v0.286 "too much like the skeleton, a little loud"): no dry clicks. One heavy iron key
  // with a clear warm ring (metal-bar partials 1, 2.76, 5.4 on a low note, a beating pair for shimmer, high Q so there's
  // no knock), then a softer second touch as it settles. Lower and warmer than coins and the jewel ding.
  loot_key:{vol:1.27,rev:0.06,max:2,gap:0.08,jit:0.04,layers:[
    {wave:'impulse',fix:0.41,hit:0.002,ring:0.4,modes:[[780,70,0.3,0.1],[783,70,0.3,0.08],[2150,70,0.16,0.05],[4220,70,0.16,0.15]]},
    {wave:'impulse',fix:0.41,hit:0.002,ring:0.4,at:0.075,p:0.97,modes:[[780,70,0.22,0.04],[783,70,0.22,0.03],[2150,70,0.12,0.02],[4220,70,0.1,0.05]]}]},
  // Enchant orb (v0.287, owner: v0.286 "sounds like a sad clown horn"; wanted heavenly, then a tink): a soft rising pad
  // (root, fifth and octave, each a pair a few cents apart that shimmer against each other, no wobble) whose filter
  // opens as it swells, a breath of air, then a glass tink on wine-glass partials.
  loot_orb:{vol:0.52,rev:0.15,max:1,gap:0.3,jit:0.02,layers:[
    {wave:'noise',bp:2000,bp1:7000,fdur:0.4,q:1.5,att:0.4,dur:0.05,vol:0.1},
    {wave:'sawtooth',f0:880,detune:8,lp:1200,lp1:6000,fdur:0.45,att:0.42,dur:0.12,vol:0.04},
    {wave:'sawtooth',f0:880,detune:-8,lp:1200,lp1:6000,fdur:0.45,att:0.42,dur:0.12,vol:0.04},
    {wave:'sawtooth',f0:1319,detune:8,lp:1200,lp1:6000,fdur:0.45,att:0.42,dur:0.12,vol:0.03},
    {wave:'sawtooth',f0:1319,detune:-8,lp:1200,lp1:6000,fdur:0.45,att:0.42,dur:0.12,vol:0.03},
    {wave:'sawtooth',f0:1760,detune:8,bp:1150,q:4,fdur:0.45,att:0.42,dur:0.12,vol:0.04},
    {wave:'sawtooth',f0:1760,detune:-8,bp:2900,q:4,fdur:0.45,att:0.42,dur:0.12,vol:0.04},
    {wave:'impulse',fix:0.41,hit:0.0015,ring:0.6,at:0.44,modes:[[2637,120,0.6,0.1],[2641,120,0.6,0.08],[6065,120,0.35,0.05],[10550,120,0.15,0.02]]}]},
  // Item crumbling into enchant dust: a soft sparkly crumble.
  loot_dust:{vol:1.7,rev:0.06,max:1,gap:0.1,jit:0.05,layers:[
    {wave:'noise',bp:1200,q:1,dur:0.2,att:0.01,vol:0.15,trem:[40,1]},
    {wave:'noise',bp:4500,q:1,dur:0.25,att:0.01,vol:0.25,trem:[33,1]},
    {wave:'impulse',fix:0.41,hit:0.002,ring:0.2,at:0.05,modes:[[3136,60,0.06,0.1]]},
    {wave:'impulse',fix:0.41,hit:0.002,ring:0.2,at:0.12,modes:[[4186,60,0.06,0.08]]},
    {wave:'impulse',fix:0.41,hit:0.002,ring:0.2,at:0.19,modes:[[3520,60,0.06,0.06]]}]},
  // Blue drop (v0.293 silver bell; back in v0.309, owner Nov 30: "the silver bell struck twice", a small cousin of the pink
  // church bell): a small silver bell struck twice, the second a fifth up, with a breath of air. Real bell partials (1, 2,
  // 2.76, 5.4) and a beating pair for shimmer. The v0.286 rising tune is in the sound archive.
  chime_blue:{vol:0.59,rev:0.1,max:1,gap:0.3,jit:0.01,layers:[
    {wave:'noise',bp:6000,bp1:9000,fdur:0.2,q:0.8,att:0.004,dur:0.25,vol:0.06},
    {wave:'impulse',fix:0.41,hit:0.002,ring:0.5,modes:[[1760,90,0.9,0.12],[1764,90,0.9,0.1],[3520,90,0.6,0.06],[4858,90,0.4,0.05],[9504,90,0.18,0.03]]},
    {wave:'impulse',fix:0.41,hit:0.002,ring:0.5,at:0.11,p:1.5,modes:[[1760,90,0.9,0.072],[1764,90,0.9,0.06],[3520,90,0.6,0.036],[4858,90,0.4,0.03],[9504,90,0.18,0.018]]}]},
  // ---- Boss and monster moves (Z1 step 4). The Bellringer's Toll (owner's pick B, Dec 14 19:53): a cracked bell as the
  // clapper hits the floor: sour partials, a fast beat, a metal buzz that dies quickly. No sound on the wind-up (owner).
  boss_toll:{vol:0.48,max:2,gap:0.3,jit:0.02,rev:0.22,layers:[
    {wave:'noise',lp:600,dur:0.09,vol:0.55},{wave:'sine',f0:155,f1:85,drop:0.12,dur:0.18,vol:0.25},
    {wave:'impulse',fix:0.41,hit:0.004,ring:0.5,modes:[[104,30,1.8,0.06],[208,40,2,0.13],[217,40,1.9,0.12],[311,40,1.9,0.18],[392,50,1.8,0.2],[401,50,1.8,0.18],[557,50,1.2,0.14],[790,50,0.7,0.09],[1130,50,0.35,0.05]]},
    {wave:'sawtooth',f0:104,dur:0.7,att:0.004,vol:0.16,bp:760,q:2.2,drive:2.5,trem:[31,0.9]}]},
  // Owner's picks, Dec 14 21:54. Greyfang's howl (take B): a growl that breaks open into a low, rough howl, in place of his snarl
  gf_howl:{vol:0.264,max:1,gap:0.5,jit:0.02,rev:0.24,layers:[
    {wave:'sawtooth',f0:110,f1:190,drop:0.22,dur:0.2,att:0.08,vol:0.5,bp:560,q:1.4,drive:3,trem:[27,0.8]},
    {wave:'sawtooth',f0:215,f1:395,drop:0.22,dur:0.35,att:0.16,vol:0.35,at:0.1,bp:800,q:1.6,drive:1.5,trem:[31,0.35]},
    {wave:'triangle',f0:395,f1:410,drop:0.5,dur:0.6,att:0.14,vol:0.5,at:0.3,vib:[5,22]},{wave:'sawtooth',f0:395,f1:410,drop:0.5,dur:0.5,att:0.14,vol:0.2,at:0.3,bp:900,q:2,vib:[5,22],trem:[29,0.3]},
    {wave:'triangle',f0:410,f1:235,drop:0.7,dur:0.55,att:0.18,vol:0.42,at:0.75,vib:[4,30]}]},
  // The boar's charge (take A): one light hoofbeat per stride while it really runs, then the thump as it hits
  boar_hoof:{vol:0.294,max:4,gap:0.04,jit:0.08,rev:0.04,layers:[{wave:'sine',f0:330,f1:150,drop:0.05,dur:0.08,att:0.003,vol:0.5},{wave:'noise',bp:600,q:1,dur:0.035,att:0.002,vol:0.35}]},
  boar_ram:{vol:0.489,max:2,gap:0.2,jit:0.04,rev:0.06,layers:[{wave:'noise',bp:560,q:0.8,dur:0.09,vol:0.8,drive:2},{wave:'sine',f0:330,f1:130,drop:0.1,dur:0.14,vol:0.5},{wave:'impulse',fix:0.31,hit:0.004,modes:[[420,8,0.08,0.5],[900,10,0.05,0.3]]}]},
  // The Boar boss's charge (Sound lane, Dec 24), each on the frame you see it (bcSounds, js/boarboss.js). Levels sit under his
  // cries and the ram: scrape quietest, then huff, skid, snort, crash (about as big as the ram, the loudest moment of his fight).
  // wind-up scrape: a hoof dragged back through dirt, a short gritty rasp with a dull knock as it digs in
  bb_scrape:{vol:0.9,max:2,gap:0.1,jit:0.05,rev:0.04,layers:[
    {wave:'impulse',fix:0.31,hit:0.003,modes:[[420,5,0.05,0.4],[760,6,0.03,0.2]]},
    {wave:'noise',bp:1100,bp1:520,fdur:0.24,q:1.1,dur:0.24,att:0.03,vol:0.5,trem:[38,0.7]},
    {wave:'noise',bp:2200,q:1.5,dur:0.12,att:0.02,vol:0.12,at:0.04,trem:[52,0.8]}]},
  // the lock: a deep snort out through the snout, then a short low bellow (rougher and lower than his notice)
  bb_snort:{vol:0.72,max:1,gap:0.5,jit:0.03,rev:0.08,layers:[
    {wave:'noise',bp:900,bp1:480,fdur:0.14,q:1.3,dur:0.14,att:0.012,vol:0.55},
    {wave:'noise',bp:800,bp1:450,fdur:0.12,q:1.3,dur:0.12,att:0.01,vol:0.45,at:0.16},
    {wave:'sawtooth',f0:96,f1:78,drop:0.42,dur:0.42,att:0.05,vol:0.55,at:0.28,bp:560,q:1.3,drive:3.5,trem:[15,0.75]},
    {wave:'sawtooth',f0:192,f1:160,drop:0.38,dur:0.36,att:0.06,vol:0.18,at:0.3,bp:900,q:2,drive:2}]},
  // skid: dirt sliding under four hooves, a falling scrape that thins out, a few clods kicked up at the end
  bb_skid:{vol:1.0,max:1,gap:0.3,jit:0.04,rev:0.05,layers:[
    {wave:'noise',bp:850,bp1:420,fdur:0.42,q:0.9,dur:0.42,att:0.02,vol:0.55,trem:[26,0.55]},
    {wave:'noise',bp:1800,bp1:1100,fdur:0.3,q:1.2,dur:0.3,att:0.02,vol:0.14,trem:[41,0.7]},
    {wave:'impulse',fix:0.31,hit:0.002,at:0.33,modes:[[700,5,0.03,0.25]]},
    {wave:'impulse',fix:0.31,hit:0.002,at:0.41,p:1.2,modes:[[700,5,0.025,0.2]]}]},
  // the crash: a heavy, dull body-into-rock thud (no ring: earth and stone), then loose stones knocking down around him
  bb_crash:{vol:0.58,max:1,gap:0.4,jit:0.03,rev:0.1,layers:[
    {wave:'noise',bp:540,q:0.9,dur:0.12,att:0.003,vol:0.6,drive:2.5},
    {wave:'sine',f0:380,f1:140,drop:0.14,dur:0.18,att:0.003,vol:0.3},
    {wave:'impulse',fix:0.31,hit:0.005,modes:[[380,6,0.14,0.55],[640,7,0.09,0.35],[1050,9,0.05,0.2]]},
    {wave:'noise',bp:700,bp1:400,fdur:0.4,q:1,dur:0.4,att:0.03,vol:0.18,at:0.06,trem:[22,0.6]},
    {wave:'impulse',fix:0.31,hit:0.002,at:0.17,modes:[[1250,12,0.04,0.35],[1900,14,0.03,0.15]]},
    {wave:'impulse',fix:0.31,hit:0.002,at:0.29,p:1.1,modes:[[1250,12,0.035,0.28]]},
    {wave:'impulse',fix:0.31,hit:0.002,at:0.38,p:0.9,modes:[[1250,12,0.035,0.24],[1900,14,0.02,0.1]]},
    {wave:'impulse',fix:0.31,hit:0.002,at:0.52,p:1.05,modes:[[1250,12,0.03,0.16]]}]},
  // stunned: a dazed huff, breath pushed out through the nose and a weak sinking groan
  bb_huff:{vol:0.8,max:1,gap:0.5,jit:0.04,rev:0.06,layers:[
    {wave:'noise',bp:850,bp1:520,fdur:0.26,q:1.4,dur:0.26,att:0.04,vol:0.5},
    {wave:'sawtooth',f0:120,f1:92,drop:0.3,dur:0.3,att:0.06,vol:0.32,at:0.08,bp:520,q:1.4,drive:2,trem:[12,0.6]}]},
  // Old Gnawbone's squeal (take A): one long shriek. His rats climbing out stay silent (owner: not needed)
  gnaw_squeal:{vol:0.166,max:1,gap:0.5,jit:0.03,rev:0.14,layers:[
    {wave:'triangle',f0:900,f1:1650,drop:0.16,dur:0.25,att:0.03,vol:0.5,vib:[24,70]},{wave:'triangle',f0:1650,f1:820,drop:0.5,dur:0.5,att:0.04,vol:0.5,at:0.14,vib:[19,90]},
    {wave:'sawtooth',f0:1650,f1:820,drop:0.5,dur:0.45,att:0.04,vol:0.14,at:0.14,bp:1400,q:2,vib:[19,90]},{wave:'noise',bp:1800,q:2,dur:0.4,att:0.06,vol:0.12,at:0.1,trem:[30,0.7]}]},
  // The Skeleton King's death (owner, Dec 14 22:17): a crumbling sound as he caves in and a clank as the sword lands.
  // Each is played by k8DeathTick (js/king8.js) on the frame you see it.
  king_crumble:{vol:1.629,rev:0.08,max:1,gap:0.5,jit:0.03,layers:[
    {wave:'noise',bp:620,bp1:380,fdur:0.9,q:1,dur:0.95,att:0.03,vol:0.3,trem:[19,0.9]},
    {wave:'noise',bp:1500,bp1:900,fdur:1,q:1.6,dur:1.05,att:0.06,vol:0.16,trem:[31,1]},
    {wave:'impulse',fix:0.31,hit:0.004,modes:[[620,10,0.07,0.5],[1150,12,0.05,0.3]]},
    {wave:'impulse',fix:0.31,hit:0.003,at:0.07,p:1.1,modes:[[820,12,0.05,0.4],[1400,14,0.04,0.25]]},
    {wave:'impulse',fix:0.31,hit:0.003,at:0.17,p:0.9,modes:[[820,12,0.05,0.4],[1400,14,0.04,0.25]]},
    {wave:'impulse',fix:0.31,hit:0.003,at:0.3,modes:[[760,12,0.05,0.32],[1300,14,0.04,0.2]]},
    {wave:'impulse',fix:0.31,hit:0.002,at:0.46,p:1.15,modes:[[760,12,0.04,0.24],[1300,14,0.03,0.15]]},
    {wave:'impulse',fix:0.31,hit:0.002,at:0.68,p:0.95,modes:[[760,12,0.04,0.16],[1300,14,0.03,0.1]]}]},
  // heavy old iron on stone: a hard knock, a short sour ring, one small bounce
  king_sword:{vol:0.993,rev:0.14,max:1,gap:0.3,jit:0.02,layers:[
    {wave:'noise',bp:700,q:0.8,dur:0.04,vol:0.5,drive:2},
    {wave:'impulse',fix:0.41,hit:0.003,ring:0.35,modes:[[540,24,0.22,0.3],[1130,34,0.34,0.3],[1710,36,0.26,0.2],[2480,36,0.16,0.1]]},
    {wave:'impulse',fix:0.41,hit:0.002,ring:0.3,at:0.15,modes:[[560,24,0.1,0.12],[1170,34,0.16,0.14],[1760,36,0.12,0.09]]}]},
  // the crown, the last thing to fall: smaller, lighter and higher than the sword, with a little rattle as it settles (back Dec 23: in
  // his new death it does hit the floor, after the skull is dust)
  king_crown:{vol:0.799,rev:0.14,max:1,gap:0.3,jit:0.02,layers:[
    {wave:'impulse',fix:0.41,hit:0.002,ring:0.35,modes:[[1480,30,0.16,0.28],[2230,36,0.2,0.22],[3150,36,0.1,0.08]]},
    {wave:'impulse',fix:0.41,hit:0.002,ring:0.3,at:0.11,modes:[[1540,30,0.1,0.16],[2310,36,0.12,0.13]]},
    {wave:'impulse',fix:0.41,hit:0.002,ring:0.3,at:0.18,modes:[[1500,30,0.08,0.1],[2260,36,0.09,0.08]]},
    {wave:'impulse',fix:0.41,hit:0.002,ring:0.3,at:0.23,modes:[[1520,30,0.06,0.06],[2280,36,0.07,0.05]]}]},
  // The Skeleton King's and the Weeping Bride's moves (owner's picks, Dec 14 22:37): the bone tumbles and splinters (B), the
  // gruesome head rip (A), bats with shrieks (B), her scream (B) with the ground breaking open under it.
  bone_fly:{max:2,gap:0.2,jit:0.03,vol:2.030,rev:0.04,layers:[{wave:'noise',bp:480,q:2.2,dur:0.045,att:0.02,vol:0.4},{wave:'noise',bp:560,q:2.2,dur:0.045,att:0.02,vol:0.5,at:0.1},{wave:'noise',bp:640,q:2.2,dur:0.045,att:0.02,vol:0.6,at:0.2}]},
  bone_hit:{max:2,gap:0.2,jit:0.03,vol:1.461,rev:0.08,layers:[{wave:'noise',bp:1200,q:0.8,dur:0.03,vol:0.6,drive:2},{wave:'impulse',fix:0.31,hit:0.003,modes:[[900,9,0.07,0.6],[1700,12,0.05,0.45]]},
    {wave:'impulse',fix:0.31,hit:0.002,at:0.07,p:1.1,modes:[[1500,14,0.03,0.3],[2300,16,0.02,0.2]]},{wave:'impulse',fix:0.31,hit:0.002,at:0.13,p:0.9,modes:[[1500,14,0.03,0.22],[2300,16,0.02,0.14]]},
    {wave:'impulse',fix:0.31,hit:0.002,at:0.21,p:1.2,modes:[[1500,14,0.03,0.14],[2300,16,0.02,0.09]]}]},
  king_rip:{max:2,gap:0.2,jit:0.03,vol:1.184,rev:0.1,layers:[{wave:'impulse',fix:0.31,hit:0.005,modes:[[430,8,0.1,0.6],[900,10,0.07,0.5],[1600,12,0.04,0.25]]},{wave:'noise',lp:500,dur:0.06,vol:0.5,drive:2.5},
    {wave:'impulse',fix:0.31,hit:0.003,at:0.06,p:1.2,modes:[[900,10,0.05,0.4],[1600,12,0.03,0.2]]},
    {wave:'noise',bp:520,bp1:1300,fdur:0.28,q:1.6,dur:0.24,att:0.06,vol:0.6,at:0.08,drive:2,trem:[44,1]},{wave:'sawtooth',f0:70,f1:120,drop:0.28,dur:0.22,att:0.06,vol:0.25,at:0.08,bp:600,q:1.5,drive:3,trem:[37,0.9]},
    {wave:'impulse',fix:0.31,hit:0.005,at:0.36,modes:[[520,8,0.1,0.6],[1100,10,0.06,0.45]]},{wave:'noise',bp:800,q:0.8,dur:0.04,vol:0.4,at:0.36}]},
  king_bats:{max:2,gap:0.2,jit:0.03,vol:0.790,rev:0.12,layers:[{wave:'noise',bp:700,q:1.3,dur:0.75,att:0.04,vol:0.45,trem:[17,1]},{wave:'noise',bp:900,q:1.3,dur:0.65,att:0.05,vol:0.35,at:0.05,trem:[21,1]},
    {wave:'triangle',f0:2100,f1:2700,drop:0.05,dur:0.08,att:0.008,vol:0.14,at:0.06,vib:[34,80]},{wave:'triangle',f0:2500,f1:1900,drop:0.09,dur:0.1,att:0.008,vol:0.14,at:0.2,vib:[30,90]},{wave:'triangle',f0:1800,f1:2400,drop:0.06,dur:0.09,att:0.008,vol:0.11,at:0.36,vib:[34,80]},{wave:'triangle',f0:2300,f1:1700,drop:0.1,dur:0.11,att:0.008,vol:0.08,at:0.55,vib:[30,90]}]},
  bride_wail:{max:2,gap:0.2,jit:0.03,vol:0.292,rev:0.24,layers:[{wave:'triangle',f0:520,f1:1180,drop:0.16,dur:0.22,att:0.05,vol:0.4,vib:[7,40]},{wave:'triangle',f0:1180,f1:1120,drop:0.5,dur:0.55,att:0.08,vol:0.36,at:0.14,vib:[7,55]},{wave:'triangle',f0:1245,f1:1170,drop:0.5,dur:0.55,att:0.08,vol:0.26,at:0.16,vib:[6,60]},
    {wave:'sawtooth',f0:1180,f1:1120,drop:0.5,dur:0.5,att:0.08,vol:0.16,at:0.14,bp:1300,q:1.6,trem:[33,0.7]},{wave:'triangle',f0:1120,f1:470,drop:0.55,dur:0.55,att:0.06,vol:0.32,at:0.68,vib:[9,120]}]},
  dead_rise:{max:2,gap:0.2,jit:0.03,vol:0.321,rev:0.06,layers:[{wave:'noise',lp:700,lp1:350,fdur:0.5,dur:0.55,att:0.05,vol:0.6,drive:2,trem:[13,0.9]},{wave:'noise',bp:900,q:1.2,dur:0.4,att:0.04,vol:0.2,at:0.08,trem:[23,1]},{wave:'sine',f0:150,f1:85,drop:0.2,dur:0.3,att:0.02,vol:0.4}]},
  // The Skeleton King's own voice (owner, Dec 14 22:52: the skeleton sounds, lower and heavier, with boss flair). Spotting
  // you: his sword drags off the stone, big bones rattle up and a hollow growl rolls out of the empty ribs. His hit: a
  // heavy iron chop with a bony knock (the shared thud plays under it like every monster's).
  notice_king:{vol:0.878,rev:0.16,max:1,gap:1,jit:0.02,layers:[
    {wave:'noise',bp:1500,bp1:2300,fdur:0.3,q:5,dur:0.2,att:0.12,vol:0.22,trem:[47,0.9]},{wave:'impulse',fix:0.41,hit:0.002,ring:0.3,at:0.3,modes:[[1130,34,0.25,0.12],[1710,36,0.2,0.08]]},
    {wave:'impulse',fix:0.31,hit:0.003,at:0.16,modes:[[700,12,0.06,0.45],[1250,14,0.04,0.28]]},{wave:'impulse',fix:0.31,hit:0.003,at:0.24,p:1.12,modes:[[700,12,0.06,0.4],[1250,14,0.04,0.25]]},
    {wave:'impulse',fix:0.31,hit:0.003,at:0.31,p:0.9,modes:[[700,12,0.06,0.45],[1250,14,0.04,0.28]]},{wave:'impulse',fix:0.31,hit:0.003,at:0.41,p:1.05,modes:[[700,12,0.06,0.35],[1250,14,0.04,0.2]]},
    {wave:'sawtooth',f0:92,f1:68,drop:0.75,dur:0.65,att:0.16,vol:0.5,at:0.24,bp:430,bp1:300,fdur:0.8,q:2.4,drive:2.5,trem:[23,0.7]},{wave:'sawtooth',f0:93.5,f1:69,drop:0.75,dur:0.6,att:0.18,vol:0.25,at:0.26,bp:820,q:4,trem:[23,0.6]}]},
  attack_king:{vol:1.010,rev:0.07,max:2,gap:0.08,jit:0.04,layers:[
    {wave:'noise',bp:900,bp1:420,fdur:0.1,q:1.2,dur:0.1,att:0.012,vol:0.45},{wave:'impulse',fix:0.41,hit:0.003,ring:0.3,at:0.07,modes:[[620,24,0.12,0.3],[1180,30,0.16,0.2]]},
    {wave:'impulse',fix:0.31,hit:0.004,at:0.08,modes:[[560,10,0.08,0.55],[1000,12,0.05,0.35]]},{wave:'noise',bp:420,q:0.8,dur:0.06,vol:0.5,at:0.07,drive:2}]},
  // Owner's picks, Dec 14 23:14: the Prior's hands (B, drowned voices), Candle Wake (B, a whispered prayer, the wick spits, the
  // wisp's thin cry; laid out on his 0.94 s pose), Ash Bolt (A, a hot spit), Shadow Bolt (B, a whisper torn open; Brother Tallow's Ember Bolt since Dec 16).
  prior_grasp:{max:1,gap:0.08,jit:0.03,vol:0.896,rev:0.24,layers:[{wave:'noise',bp:760,bp1:1400,fdur:0.1,q:1,dur:0.18,att:0.01,vol:0.5},{wave:'sine',f0:200,f1:440,drop:0.1,dur:0.1,att:0.01,vol:0.25},
    {wave:'sawtooth',f0:128,f1:96,drop:0.9,dur:0.8,att:0.16,vol:0.35,bp:480,q:3,at:0.05,vib:[4,60]},{wave:'sawtooth',f0:152,f1:108,drop:0.9,dur:0.8,att:0.2,vol:0.28,bp:560,q:3.5,at:0.1,vib:[5,70]},{wave:'sawtooth',f0:191,f1:137,drop:0.9,dur:0.7,att:0.22,vol:0.2,bp:780,q:4,at:0.14,vib:[4.4,80]},
    {wave:'noise',bp:520,q:3,dur:0.7,att:0.2,vol:0.16,at:0.1,trem:[11,0.9]}]},
  candle_wake:{max:2,gap:0.08,jit:0.03,vol:0.652,rev:0.26,layers:[{wave:'sawtooth',f0:98,f1:92,drop:0.6,dur:0.4,att:0.1,vol:0.32,bp:520,bp1:760,fdur:0.4,q:4,at:0.1,trem:[7,0.8]},{wave:'noise',bp:1700,bp1:1100,fdur:0.4,q:3,dur:0.35,att:0.08,vol:0.18,at:0.12,trem:[8,1]},
    {wave:'impulse',fix:0.31,hit:0.002,at:0.58,modes:[[1700,9,0.02,0.35]]},{wave:'impulse',fix:0.47,hit:0.002,at:0.66,p:0.8,modes:[[1700,9,0.02,0.35]]},{wave:'impulse',fix:0.6,hit:0.002,at:0.71,p:1.2,modes:[[1700,9,0.02,0.3]]},{wave:'impulse',fix:0.22,hit:0.003,at:0.8,p:0.7,modes:[[1700,9,0.03,0.4]]},
    {wave:'sine',f0:720,f1:1250,drop:0.16,dur:0.28,att:0.05,vol:0.2,at:0.92,vib:[8,50]},{wave:'noise',bp:1300,q:2,dur:0.2,att:0.03,vol:0.14,at:0.92}]},
  ash_bolt:{max:3,gap:0.08,jit:0.03,vol:1.084,rev:0.06,layers:[{wave:'noise',bp:1900,bp1:900,fdur:0.1,q:1,dur:0.1,att:0.003,vol:0.6},{wave:'impulse',fix:0.31,hit:0.003,modes:[[1100,8,0.05,0.5],[2000,10,0.03,0.35]]},
    {wave:'impulse',fix:0.45,hit:0.002,at:0.07,modes:[[2100,9,0.02,0.3]]},{wave:'impulse',fix:0.6,hit:0.002,at:0.12,p:0.8,modes:[[2100,9,0.02,0.25]]},{wave:'impulse',fix:0.2,hit:0.002,at:0.19,p:1.2,modes:[[2100,9,0.02,0.16]]}]},
  shadow_bolt:{max:2,gap:0.08,jit:0.03,vol:1.866,rev:0.22,layers:[{wave:'noise',bp:1500,bp1:600,fdur:0.22,q:2.6,dur:0.22,att:0.012,vol:0.5,trem:[29,0.8]},{wave:'sawtooth',f0:208,f1:139,drop:0.25,dur:0.26,att:0.01,vol:0.3,bp:700,q:2.5,trem:[31,0.6]},{wave:'sawtooth',f0:220,f1:147,drop:0.25,dur:0.26,att:0.01,vol:0.26,bp:980,q:3}]},
  // Owner's picks, Dec 14 23:44: the menders' heal (A, a dark hymn), Ember Brand (B, a branding iron, plus the sparks as the ring
  // appears so you can hear it coming), the great wisp's Fire Ring (B, its cry then sparks, with the same warning sparks), the
  // Prior (A, one wail that goes under with him) and the Bellringer (A, a howl, then dry ash) vanishing.
  mob_mend:{max:2,gap:0.08,jit:0.03,vol:0.629,rev:0.26,layers:[{wave:'sawtooth',f0:196,f1:220,drop:0.12,dur:0.5,att:0.06,vol:0.34,bp:560,bp1:840,fdur:0.3,q:3.5,vib:[5,18]},{wave:'sawtooth',f0:294,f1:330,drop:0.12,dur:0.5,att:0.08,vol:0.26,bp:760,bp1:1050,fdur:0.3,q:3.5,at:0.03,vib:[4.6,20]},
    {wave:'triangle',f0:440,f1:440,dur:0.55,att:0.12,vol:0.16,at:0.14,vib:[5,14]},{wave:'noise',bp:1500,q:2.5,dur:0.4,att:0.12,vol:0.1,at:0.05}]},
  brand_lit:{max:2,gap:0.08,jit:0.03,vol:0.714,rev:0.05,layers:[0,0.045,0.085,0.13,0.17,0.22,0.26].map((t,i)=>({wave:'impulse',fix:[0.31,0.47,0.6,0.22,0.41,0.55,0.35][i],hit:0.002,at:t,p:[1,0.85,1.1,0.95,1.2,0.9,1.25][i],modes:[[1500,9,0.025,0.34],[2500,10,0.015,0.16]]}))},
  brand_burst:{max:2,gap:0.08,jit:0.03,vol:0.900,rev:0.08,layers:[{wave:'impulse',fix:0.31,hit:0.004,modes:[[430,12,0.1,0.55],[780,14,0.07,0.35]]},{wave:'sine',f0:400,f1:210,drop:0.06,dur:0.09,att:0.003,vol:0.14},{wave:'noise',bp:2300,bp1:1500,fdur:0.5,q:1.3,dur:0.5,att:0.008,vol:0.6,at:0.02,trem:[43,0.75]},
    {wave:'impulse',fix:0.47,hit:0.002,at:0.14,modes:[[2100,9,0.02,0.3]]},{wave:'impulse',fix:0.6,hit:0.002,at:0.22,p:0.85,modes:[[2100,9,0.02,0.3]]},{wave:'impulse',fix:0.22,hit:0.002,at:0.27,p:1.15,modes:[[2100,9,0.02,0.22]]},{wave:'impulse',fix:0.5,hit:0.002,at:0.4,p:0.9,modes:[[2100,9,0.02,0.16]]}]},
  ring_burst:{max:2,gap:0.08,jit:0.03,vol:0.489,rev:0.12,layers:[{wave:'sine',f0:640,f1:1380,drop:0.11,dur:0.16,att:0.02,vol:0.32,vib:[14,60]},{wave:'triangle',f0:1380,f1:560,drop:0.34,dur:0.3,att:0.01,vol:0.24,at:0.12,vib:[17,90]},{wave:'noise',bp:520,q:0.9,dur:0.12,att:0.005,vol:0.7,at:0.1,drive:2},{wave:'sine',f0:330,f1:170,drop:0.1,dur:0.14,att:0.005,vol:0.16,at:0.1},
    {wave:'impulse',fix:0.31,hit:0.002,at:0.18,modes:[[1900,9,0.02,0.34]]},{wave:'impulse',fix:0.47,hit:0.002,at:0.23,p:0.8,modes:[[1900,9,0.02,0.32]]},{wave:'impulse',fix:0.6,hit:0.002,at:0.27,p:1.2,modes:[[1900,9,0.02,0.3]]},{wave:'impulse',fix:0.22,hit:0.002,at:0.34,p:0.9,modes:[[1900,9,0.02,0.24]]},{wave:'impulse',fix:0.5,hit:0.002,at:0.43,p:1.1,modes:[[1900,9,0.02,0.16]]}]},
  prior_gone:{max:1,gap:0.3,jit:0.02,vol:1.021,rev:0.28,layers:[{wave:'sawtooth',f0:260,f1:330,drop:0.2,dur:0.6,att:0.1,vol:0.36,at:0.08,bp:900,bp1:760,fdur:0.5,q:2.6,vib:[5,45]},{wave:'sawtooth',f0:268,f1:341,drop:0.2,dur:0.55,att:0.12,vol:0.22,at:0.1,bp:1500,bp1:1100,fdur:0.5,q:4,vib:[5.6,50]},
    {wave:'sawtooth',f0:330,f1:165,drop:0.85,dur:0.5,att:0.3,vol:0.4,at:0.26,bp:860,bp1:360,fdur:0.75,q:2.2,vib:[5,60]},{wave:'sine',f0:460,f1:210,drop:0.16,dur:0.18,att:0.02,vol:0.26,at:0.97},{wave:'noise',bp:520,bp1:260,fdur:0.25,q:1.1,dur:0.26,att:0.03,vol:0.42,at:0.94}]},
  bell_gone:{max:1,gap:0.3,jit:0.02,vol:1.241,rev:0.2,layers:[{wave:'sawtooth',f0:120,f1:205,drop:0.14,dur:0.2,att:0.05,vol:0.5,at:0.06,bp:640,bp1:900,fdur:0.2,q:1.7,drive:2.5,trem:[27,0.6]},{wave:'sawtooth',f0:124,f1:211,drop:0.14,dur:0.2,att:0.06,vol:0.26,at:0.06,bp:1350,q:3},
    {wave:'noise',bp:1500,bp1:900,fdur:0.5,q:1.5,dur:0.42,att:0.1,vol:0.34,at:0.86,trem:[37,1]},{wave:'noise',bp:700,q:1.4,dur:0.35,att:0.08,vol:0.24,at:0.88,trem:[23,1]}]},
  // Townsfolk voices (VB1; owner's pick for the gravedigger, Dec 14 23:44: a short mumble in made-up words). One mumbled
  // syllable each; TALK_VOICE gives every speaker one of these at their own pitch and pace, sfxTalk strings them together.
  talk_gravel:{max:4,jit:0.03,vol:0.900,rev:0.05,layers:[{wave:'sawtooth',f0:128,f1:114,drop:0.07,dur:0.075,att:0.014,vol:0.5,bp:560,bp1:760,fdur:0.07,q:2.6,drive:1.5,trem:[38,0.35]},{wave:'sawtooth',f0:129,f1:115,drop:0.07,dur:0.065,att:0.014,vol:0.3,bp:1180,bp1:980,fdur:0.07,q:4}]},
  talk_clear:{max:4,jit:0.03,vol:0.43,rev:0.05,layers:[{wave:'sawtooth',f0:150,f1:140,drop:0.07,dur:0.075,att:0.012,vol:0.42,bp:600,bp1:820,fdur:0.07,q:2.4},{wave:'triangle',f0:300,f1:280,drop:0.07,dur:0.07,att:0.012,vol:0.2},{wave:'sawtooth',f0:151,f1:141,drop:0.07,dur:0.06,att:0.012,vol:0.22,bp:1500,bp1:1250,fdur:0.07,q:4}]},
  talk_breath:{max:4,jit:0.03,vol:0.97,rev:0.08,layers:[{wave:'sawtooth',f0:140,f1:130,drop:0.08,dur:0.085,att:0.02,vol:0.32,bp:540,bp1:700,fdur:0.08,q:2.6,vib:[11,9]},{wave:'noise',bp:1300,bp1:1000,fdur:0.08,q:2,dur:0.075,att:0.02,vol:0.2},{wave:'sawtooth',f0:141,f1:131,drop:0.08,dur:0.06,att:0.02,vol:0.16,bp:1200,q:4}]},
  // Pink drop, the rarest sound (v0.287; v0.300 owner: the thump sounded like an electronic drum, removed): a short breath rushing in, then a church bell (hum, prime, a
  // brighter tierce, nominal as a beating pair, quiet upper partials) left to ring out with a faint shimmer. The bell is
  // the blue's grown-up cousin: same material, lower, bigger, longer. Long is fine: you hear it a few times in a playthrough.
  chime_pink:{vol:0.62,rev:0.18,max:1,gap:0.5,jit:0.01,layers:[
    {wave:'noise',bp:800,bp1:5000,fdur:0.3,q:0.7,att:0.28,dur:0.04,vol:0.2},
    {wave:'impulse',fix:0.41,hit:0.003,ring:0.5,at:0.3,modes:[[294,40,1.6,0.04],[587,80,1.2,0.1],[734,80,1,0.12],[880,80,0.6,0.04],[1174,90,1.4,0.12],[1177,90,1.4,0.1],[1761,90,0.5,0.05],[2389,90,0.3,0.04],[3130,90,0.15,0.03]]},
    {wave:'sine',f0:2349,att:0.15,dur:0.9,vol:0.03,at:0.35},{wave:'sine',f0:2356,att:0.15,dur:0.9,vol:0.03,at:0.35}]},
  // Levels (Dec 6, owner: releases too loud and uneven, Shadow loudest): every release evened to about -41 LUFS (how loud it
  // feels, tools/sound_measure.py), ~6 dB under a hit; Shadow 1.5 dB lower again (long and low, it still read loudest).
  // ---- Spell casts (Z1 step 2): each school's release; rel_<school>_good for heals, buffs and summons. Played at each
  // spell's own pitch (SPELL_SFX below). Fire, frost, arcane, holy, shadow, nature.
  // Fire attack (owner's pick, Dec 11, round 6 'FA flame lick'): the crackles (F1+ more) over a soft flickering flame body, the 'lapping' layer of real fire; no thump, burst or echo.
  rel_fire:{vol:0.776,rev:0.06,max:3,gap:0.05,jit:0.03,layers:[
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
  // Fire helpful (owner's pick, Dec 11, round 6 'HA warm flare'): a flame catching and flaring up with a few crackles; no tone (the old one's warm tone read as an extra ding).
  rel_fire_good:{vol:0.776,rev:0.08,max:3,gap:0.05,jit:0.03,layers:[
    {wave:'noise',bp:450,bp1:1100,fdur:0.3,q:1.2,att:0.18,dur:0.16,vol:0.5,trem:[9,0.5],drive:1.8},
    {wave:'impulse',fix:0.200,hit:0.0015,at:0.105,modes:[[1864,5,0.016,0.34],[3168,9,0.009,0.17]]},
    {wave:'impulse',fix:0.241,hit:0.0015,at:0.119,modes:[[3213,7,0.015,0.26],[5462,9,0.009,0.13]]},
    {wave:'impulse',fix:0.282,hit:0.0015,at:0.207,modes:[[1537,6,0.014,0.31],[2612,9,0.009,0.15]]},
    {wave:'impulse',fix:0.323,hit:0.0015,at:0.239,modes:[[1609,7,0.014,0.30],[2735,9,0.009,0.15]]},
    {wave:'impulse',fix:0.364,hit:0.0015,at:0.258,modes:[[1826,7,0.014,0.20],[3104,9,0.009,0.10]]},
    {wave:'impulse',fix:0.405,hit:0.0015,at:0.348,modes:[[2943,7,0.013,0.19],[5003,9,0.009,0.10]]},
    {wave:'impulse',fix:0.446,hit:0.0015,at:0.357,modes:[[3351,6,0.012,0.19],[5696,9,0.009,0.10]]},
    {wave:'impulse',fix:0.487,hit:0.0015,at:0.365,modes:[[2417,7,0.016,0.17],[4108,9,0.009,0.09]]}]},
  // Frost attack (owner's pick, Dec 7, round 5 'R2 shards'): the ice cracks and cold hiss, then a short cold whoosh and four ice shards tinkling down.
  rel_frost:{vol:0.882,rev:0.07,max:3,gap:0.05,jit:0.03,layers:[
    {wave:'impulse',fix:0.23,hit:0.003,modes:[[1110,9,0.045,0.5],[1870,11,0.035,0.32],[3080,12,0.025,0.15]]},
    {wave:'impulse',fix:0.57,hit:0.002,at:0.022,p:1.19,modes:[[1110,9,0.03,0.3],[1870,11,0.025,0.2],[3080,12,0.02,0.1]]},
    {wave:'impulse',fix:0.71,hit:0.002,at:0.05,p:0.89,modes:[[1110,9,0.03,0.22],[1870,11,0.025,0.15]]},
    {wave:'noise',bp:750,q:1.4,dur:0.05,att:0.002,vol:0.75},
    {wave:'noise',bp:2600,bp1:1300,fdur:0.25,q:1.2,dur:0.26,att:0.01,vol:0.17,at:0.02},
    {wave:'noise',bp:3200,bp1:1600,fdur:0.18,q:1.5,dur:0.18,att:0.01,vol:0.18,at:0.02},
    {wave:'sine',f0:3136,dur:0.04,att:0.002,vol:0.05,at:0.09},{wave:'sine',f0:2637,dur:0.04,att:0.002,vol:0.05,at:0.14},
    {wave:'sine',f0:2349,dur:0.04,att:0.002,vol:0.045,at:0.2},{wave:'sine',f0:1976,dur:0.05,att:0.002,vol:0.04,at:0.27}]},
  // Frost helpful (owner's pick, Dec 7, 'icy chimes'): a cold breath and three glassy notes going up (no tone glide, so it doesn't sound like fire helpful).
  rel_frost_good:{vol:1.07,rev:0.12,max:3,gap:0.05,jit:0.03,layers:[
    {wave:'noise',bp:3000,bp1:4500,fdur:0.25,q:2,att:0.1,dur:0.1,vol:0.15},
    {wave:'impulse',fix:0.41,hit:0.002,ring:0.35,at:0.02,modes:[[1319,60,0.3,0.04],[1323,60,0.3,0.035]]},
    {wave:'impulse',fix:0.57,hit:0.002,ring:0.35,at:0.1,modes:[[1568,60,0.3,0.04],[1573,60,0.3,0.035]]},
    {wave:'impulse',fix:0.71,hit:0.002,ring:0.35,at:0.18,modes:[[1976,60,0.35,0.04],[1982,60,0.35,0.035]]}]},
  // Arcane attack (owner's pick, Dec 6 round 2: 'A1 Shimmer'): two close tones beating as they glide up a fourth, tiny high sparkles, a short echo.
  rel_arcane:{vol:0.238,rev:0.1,max:3,gap:0.05,jit:0.03,echo:[0.09,0.3,0.25],layers:[
    {wave:'sine',f0:784,f1:1047,drop:0.18,dur:0.26,att:0.01,vol:0.3},
    {wave:'sine',f0:788,f1:1052,drop:0.18,dur:0.26,att:0.01,vol:0.28},
    {wave:'triangle',f0:1568,f1:2093,drop:0.18,dur:0.2,att:0.01,vol:0.06,detune:8},
    {wave:'sine',f0:2637,dur:0.03,att:0.002,vol:0.06,at:0.05},{wave:'sine',f0:3136,dur:0.03,att:0.002,vol:0.05,at:0.11},
    {wave:'sine',f0:2349,dur:0.03,att:0.002,vol:0.05,at:0.17},{wave:'sine',f0:3520,dur:0.03,att:0.002,vol:0.04,at:0.23}]},
  // Arcane helpful (owner's pick, Dec 7, 'H2 chord'): a soft chord swelling up (the attack glides and sparkles; this one just blooms).
  rel_arcane_good:{vol:0.457,rev:0.12,max:3,gap:0.05,jit:0.03,layers:[
    {wave:'triangle',f0:523,att:0.14,dur:0.3,vol:0.14,detune:6},{wave:'triangle',f0:659,att:0.16,dur:0.3,vol:0.12,detune:-6},
    {wave:'triangle',f0:784,att:0.18,dur:0.28,vol:0.1},{wave:'noise',bp:2000,q:3,att:0.15,dur:0.2,vol:0.08}]},
  // Holy attack (smite): a bright C major chord stab (G-C-E, soft triangles) that dips a touch in pitch, a quick airy
  // burst and a faint high shimmer (two close sines beating). Short tail, no bell strike.
  rel_holy:{vol:0.381,rev:0.08,max:3,gap:0.05,jit:0.03,layers:[
    {wave:'triangle',f0:840,f1:784,drop:0.04,dur:0.26,att:0.004,vol:0.24,detune:6},
    {wave:'triangle',f0:1120,f1:1047,drop:0.04,dur:0.24,att:0.004,vol:0.22,detune:-6},
    {wave:'triangle',f0:1410,f1:1319,drop:0.04,dur:0.22,att:0.004,vol:0.18},
    {wave:'sine',f0:560,f1:523,drop:0.04,dur:0.2,att:0.004,vol:0.14},
    {wave:'noise',bp:3000,bp1:1500,fdur:0.1,q:1.2,dur:0.1,att:0.003,vol:0.25},
    {wave:'sine',f0:2093,dur:0.2,att:0.02,vol:0.04,at:0.02},{wave:'sine',f0:2100,dur:0.2,att:0.02,vol:0.04,at:0.02}]},
  // Holy heal/buff: a warm "ahh": soft sines of a C major chord sliding up into tune, with a rising breath of air.
  rel_holy_good:{vol:0.205,rev:0.1,max:3,gap:0.05,jit:0.02,layers:[
    {wave:'sine',f0:622,f1:659,drop:0.18,dur:0.38,att:0.06,vol:0.24,detune:5},
    {wave:'sine',f0:740,f1:784,drop:0.18,dur:0.38,att:0.07,vol:0.22,detune:-5},
    {wave:'triangle',f0:988,f1:1047,drop:0.18,dur:0.36,att:0.08,vol:0.2},
    {wave:'sine',f0:1245,f1:1319,drop:0.18,dur:0.3,att:0.1,vol:0.1,vib:[6,8]},
    {wave:'noise',bp:1800,bp1:4000,fdur:0.3,q:1.2,dur:0.3,att:0.08,vol:0.14}]},
  // Shadow attack: a dark "vwoom": two buzzy tones a minor third apart falling fast, darkening and slightly distorted,
  // Shadow attack (owner's pick, Dec 11, round 6 'Q2 present'): the hollow pulse (S3 hum, L2 edge release) about 3 dB louder, with its octave copy and whisper lifted into the middle range so it carries on a phone (owner: Necro's spells read quiet; it was 70% below 300 Hz).
  rel_shadow:{vol:0.258,rev:0.12,max:3,gap:0.05,jit:0.04,echo:[0.11,0.25,0.2],layers:[
    {wave:'sine',f0:294,f1:248,drop:0.22,dur:0.12,att:0.11,vol:0.35,vib:[5,15]},
    {wave:'sine',f0:350,f1:294,drop:0.22,dur:0.12,att:0.11,vol:0.25,vib:[6,15]},
    {wave:'triangle',f0:294,f1:248,drop:0.22,dur:0.12,att:0.11,vol:0.1},
    {wave:'triangle',f0:588,f1:495,drop:0.22,dur:0.12,att:0.11,vol:0.3,detune:8},
    {wave:'noise',bp:1300,bp1:700,fdur:0.24,q:3,dur:0.12,att:0.12,vol:0.6,trem:[11,0.6]}]},
  // Shadow helpful (owner's pick, Dec 7, 'H2 rise'): the hollow tones swelling slowly up with a whisper under them.
  rel_shadow_good:{vol:0.219,rev:0.12,max:3,gap:0.05,jit:0.04,layers:[
    {wave:'sine',f0:294,f1:392,drop:0.35,att:0.25,dur:0.15,vol:0.35,vib:[5,15]},{wave:'sine',f0:350,f1:466,drop:0.35,att:0.25,dur:0.15,vol:0.25,vib:[6,15]},
    {wave:'triangle',f0:588,f1:784,drop:0.35,att:0.25,dur:0.15,vol:0.06,detune:8},
    {wave:'noise',bp:500,bp1:1400,fdur:0.4,q:3,att:0.25,dur:0.12,vol:0.2,trem:[11,0.6]}]},
  // Nature attack: a leafy swish (fluttering noise sweeping down) cracking into a wooden snap and a falling pluck.
  rel_nature:{vol:0.654,rev:0.06,max:3,gap:0.05,jit:0.04,layers:[
    {wave:'noise',bp:4200,bp1:1500,fdur:0.14,q:1.2,dur:0.14,att:0.015,vol:0.4,trem:[38,0.7]},
    {wave:'impulse',fix:0.31,hit:0.003,at:0.07,modes:[[620,12,0.09,0.55],[1450,14,0.06,0.4]]},
    {wave:'triangle',f0:1047,f1:523,drop:0.06,dur:0.14,att:0.003,vol:0.3,at:0.07},
    {wave:'noise',bp:800,q:1.2,dur:0.04,vol:0.3,at:0.07}]},
  // Nature helpful (owner's pick, Dec 7, 'leafier'): soft plucks going up under a fluttering leafy rustle.
  rel_nature_good:{vol:0.417,rev:0.08,max:3,gap:0.05,jit:0.03,layers:[
    {wave:'triangle',f0:380,f1:392,drop:0.02,dur:0.18,att:0.01,vol:0.2},
    {wave:'triangle',f0:480,f1:494,drop:0.02,dur:0.2,att:0.01,vol:0.17,at:0.07},
    {wave:'triangle',f0:570,f1:587,drop:0.02,dur:0.22,att:0.01,vol:0.15,at:0.14},
    {wave:'noise',bp:2600,bp1:3600,fdur:0.4,q:1.2,dur:0.38,att:0.06,vol:0.5,trem:[16,0.7]},
    {wave:'noise',bp:1200,q:1,dur:0.3,att:0.08,vol:0.2,trem:[9,0.5]}]}
};
// Other players' sounds (owner, Nov 29: faint when close is right): quieter, muffled, and only within range.
const OTHERS={vol:0.25,lp:900,range:10*16}; // Dec 13 23:44: placed on the shared distance curve (lp only for unplaced ones); reach 6 → 10 tiles so it fades instead of stopping
// Which monsters use which voice (v0.268 round 1: rats, wolves, skeletons; v0.280 round 2: every Zone 1 family). p = pitch (bigger = lower), v = level.
// Monsters not listed are silent until their family gets a sound. Rule (owner, Nov 30): a family shares one voice and
// each kind in it gets its own tone (pitch), so you hear "a cultist" and also which one; steps of ~7%+ so the
// per-play wobble (jit) doesn't blur two kinds together.
const MOB_SFX={rat:{fam:'rat'},trat:{fam:'rat',p:0.95},crat:{fam:'rat',p:0.93},brat:{fam:'rat',p:0.8},palerat:{fam:'rat',p:1.12},
  gnaw:{fam:'rat',p:0.6,v:1.3},wolf:{fam:'wolf'},oldscar:{fam:'wolf',p:0.9,v:1.1},greyfang:{fam:'wolf',p:0.82,v:1.25},cskel:{fam:'skel'},
  // round 2 (v0.280)
  beetle:{fam:'beetle'},ironshell:{fam:'beetle',p:0.75,v:1.25},boar:{fam:'boar'},boarboss:{fam:'boar',p:0.75,v:1.3},dead:{fam:'dead'},bride:{fam:'bride',v:1.1},
  zealot:{fam:'cult'},ashcaller:{fam:'cult',p:1.07},chanter:{fam:'cult',p:1.15},summoner:{fam:'cult',p:0.93},mender:{fam:'cult',p:1.23},
  deacon:{fam:'cult',p:0.86},acolyte:{fam:'cult',p:0.8,v:1.15},prior:{fam:'cult',p:0.68,v:1.25},bellringer:{fam:'cult',p:0.62,v:1.25},
  malrec:{fam:'cult',p:0.74,v:1.3},boss1:{fam:'king'},wisp:{fam:'wisp'},gwisp:{fam:'wisp',p:0.8,v:1.2},cwisp:{fam:'wisp',p:1.2,v:0.8}};
// Under a monster's own attack sound the shared "hurt" thud plays at this level (owner, Nov 30: keep both)
const HURT_UNDER=0.55;
// Sound check (owner, Dec 14 21:28): every monster's notice and death cry at one level (notice ~-36.5 LUFS, death ~-38.5), about
// level with your spells and ~6 dB under your weapon hits; spells had come down twice and left the cries on top.
const MOB_CRY=0.8;
const MOB_SFX_FAR=12*16; // noticing is heard at any distance, down to half volume this far away (12 tiles)
const SFX_LIMIT=14; // at most this many sounds at once; extras are dropped, never queued
// Loot (v0.286; v0.305 rarity only): blue-or-better gear plays only its rarity sound (js/audio.js sfxLoot).
const LOOT_WAIT=0.35; // s: shortest wait after a kill before the loot sound
const LOOT_BEAT=0.08; // s of quiet between the end of the death cry and the loot sound (owner, Nov 30: loot after the death, never on top)
const LOOT_CD=1.5;     // s: after a loot sound, another only plays if it's a better drop (fast kills don't chain sounds)
// Crunch A/B (v0.300): bits = steps per sample (fewer = grittier), hold = samples held (2 ≈ 22 kHz like old OSRS,
// 4 ≈ 11 kHz), wet = how much crunched sound replaces the clean one. SFX_CRUNCH picks the level in the game.
const CRUNCH={off:{bits:16,hold:1,wet:0},soft:{bits:8,hold:2,wet:0.25},light:{bits:8,hold:2,wet:0.5},full:{bits:8,hold:2,wet:1},heavy:{bits:6,hold:4,wet:1}};
const SFX_CRUNCH='off'; // owner, Dec 6: off everywhere. Soft (Nov 30) was nice on headphones but sounded crunchy and harsh on a phone speaker
// Spell sounds back ON (Dec 6, after four soundboard rounds; owner, Nov 30 had pulled them: the rising wind-up "woo" was too
// much). Owner's picks: take C, a faint steady hum while casting (no rise), blended into the release by all three of: the hum
// rings on under the release, leans in just before it, and the release eases in (round 2 "way 4").
const SPELL_SFX_ON=true;
// hum = level vs the WIND_SFX recipe; flat = hold the start pitch and level (no rise, no swell from quiet); tail = s the hum
// fades after the spell goes off; swell = level the hum leans up to in the last swellT s; fade = s the release eases in.
// Spell motion (owner's pick, Dec 7, round 5): the school sets the material, what the spell DOES adds a small motion on top,
// played with the release about 6 dB under it, so spells of one school differ inside a class. Key = ability kind
// ('root_frost' for frost roots). Heals, buffs, pets and nukes have none. js/audio.js sfxCast.
const KIND_SFX={
  // Bard's third note (PASS2): a bright plucked note and its fifth, the next song pulse is stronger
  note:{vol:0.35,rev:0.12,max:2,gap:0.05,jit:0.02,layers:[{wave:'sine',f0:784,f1:784,drop:0.3,dur:0.26,att:0.005,vol:0.16},
    {wave:'sine',f0:1175,f1:1175,drop:0.3,dur:0.22,att:0.005,vol:0.09,at:0.09}]},
  // DoT: a slow fizzling hiss that lingers after the hit (it keeps eating at them)
  dot:{vol:0.955,rev:0.06,max:3,gap:0.05,jit:0.04,layers:[{wave:'noise',bp:1800,bp1:1100,fdur:0.45,q:2,dur:0.42,att:0.06,vol:0.25,trem:[14,0.7],at:0.05}]},
  // Lifetap: a backwards pull, swelling up toward you and cut off (the life coming back)
  lifetap:{vol:0.417,rev:0.05,max:3,gap:0.05,jit:0.04,layers:[{wave:'noise',bp:600,bp1:1800,fdur:0.18,q:2,att:0.17,dur:0.02,vol:0.4,at:0.06},
    {wave:'sine',f0:330,f1:494,drop:0.18,att:0.16,dur:0.03,vol:0.12,at:0.06}]},
  // Fear: two uneasy tones a tritone apart, wobbling and sinking
  fear:{vol:0.305,rev:0.1,max:3,gap:0.05,jit:0.03,layers:[{wave:'sine',f0:523,f1:392,drop:0.35,dur:0.34,att:0.03,vol:0.12,vib:[7,40],at:0.04},
    {wave:'sine',f0:740,f1:554,drop:0.35,dur:0.32,att:0.03,vol:0.1,vib:[6,40],at:0.04}]},
  // Root: a wooden creak as the roots grab, with a small knock
  root:{vol:1.68,rev:0.05,max:3,gap:0.05,jit:0.04,layers:[{wave:'sawtooth',f0:420,f1:360,drop:0.25,dur:0.25,att:0.02,vol:0.12,bp:900,q:5,trem:[32,0.9],at:0.06},
    {wave:'impulse',fix:0.31,hit:0.003,at:0.06,modes:[[520,10,0.06,0.4],[1240,12,0.04,0.2]]}]},
  // Root, frost (Freeze): ice locking: a glassy ring instead of the creak
  root_frost:{vol:0.861,rev:0.08,max:3,gap:0.05,jit:0.03,layers:[{wave:'impulse',fix:0.41,hit:0.002,ring:0.4,at:0.05,modes:[[1760,60,0.35,0.05],[1766,60,0.35,0.04],[2640,60,0.25,0.03]]},
    {wave:'noise',bp:3000,q:2,dur:0.05,att:0.003,vol:0.15,at:0.05}]},
  // Snare (and the Enchanter's slow): a quick tightening zip ending in a tick
  snare:{vol:0.785,rev:0.05,max:3,gap:0.05,jit:0.04,layers:[{wave:'noise',bp:1200,bp1:3400,fdur:0.1,q:3,dur:0.1,att:0.01,vol:0.4,at:0.05},
    {wave:'impulse',fix:0.57,hit:0.002,at:0.15,modes:[[2600,12,0.03,0.3]]}]},
  // Slow (Shaman's attack slow): a stretched tone sinking an octave
  slow:{vol:0.367,rev:0.08,max:3,gap:0.05,jit:0.03,layers:[{wave:'sine',f0:880,f1:440,drop:0.4,dur:0.4,att:0.02,vol:0.12,vib:[4,10],at:0.04}]},
  // Mez / sleep: a drowsy two-note sigh drifting down with a slow wobble
  mez:{vol:0.316,rev:0.12,max:3,gap:0.05,jit:0.03,layers:[{wave:'triangle',f0:784,f1:523,drop:0.45,dur:0.45,att:0.05,vol:0.12,vib:[3,25],at:0.04},
    {wave:'triangle',f0:659,f1:440,drop:0.4,dur:0.4,att:0.05,vol:0.09,vib:[3,25],at:0.18}]},
  // Charm: two soft bell notes going up (a sweet "come here")
  charm:{vol:1.35,rev:0.1,max:3,gap:0.05,jit:0.02,layers:[{wave:'impulse',fix:0.41,hit:0.002,ring:0.4,at:0.05,modes:[[659,40,0.35,0.06]]},
    {wave:'impulse',fix:0.41,hit:0.002,ring:0.4,at:0.17,modes:[[988,40,0.35,0.05]]}]},
  // Area spells: a wide low whoosh spreading out
  cleave:{vol:0.582,rev:0.2,max:3,gap:0.05,jit:0.03,layers:[{wave:'noise',lp:1400,lp1:450,fdur:0.3,dur:0.3,att:0.03,vol:0.35,at:0.04}]}
};
// SPELL_LEVEL (owner, Dec 14 19:25: "the spell noises were a bit loud... even out just a bit"): one knob for your own
// spells' releases and motions. The Dec 13 level pass had left them only ~2 dB under a weapon hit; now ~7 dB under
// (attack spells ~-37.5 LUFS, helpful ~-39, hits ~-30.6); 0.68 -> 0.55 at 19:53 ("just a tad bit softer"). A spell that still stuck out has its own trim, v, in SPELL_SFX.
const SPELL_LEVEL=0.48; // 0.55 -> 0.48 at 21:28 ("a teeny bit lower")
const SPELL_HUM={hum:0.12,flat:true,tail:0.3,swell:1.6,swellT:0.15,fade:0.012};
// Spell wind-ups (Z1 step 2, js/audio.js sfxWind): a school's hum while the cast bar fills. With SPELL_HUM.flat (Dec 6) only
// f0 (the start pitch) is used and the hum stays steady; f1 and the swell from `from` were v0.312's rising hum.
const WIND_SFX={
  // Fire wind-up: a building flame; flickering filtered noise that opens up, a fast ember crackle, and a warm low tone rising E to B.
  fire:{vol:0.35,rev:0.05,layers:[
    {wave:'noise',vol:0.25,bp:600,bp1:1400,q:0.8,trem:[11,0.6]},
    {wave:'noise',vol:0.12,bp:2100,q:2,trem:[37,1],from:0.2},
    {wave:'triangle',f0:330,f1:494,vol:0.1,vib:[5,10]}]},
  // Frost wind-up: a thin cold wind whistle that climbs and slowly breathes, airy hiss under it, and a faint glassy shimmer pair rising E to A.
  frost:{vol:0.8,rev:0.1,layers:[
    {wave:'noise',vol:0.2,bp:2400,bp1:4200,q:4,trem:[3,0.4]},
    {wave:'noise',vol:0.08,bp:1200,bp1:2000,q:1},
    {wave:'sine',f0:1319,f1:1760,vol:0.03,vib:[6,15],from:0.2},
    {wave:'sine',f0:1319,f1:1760,vol:0.03,detune:14,from:0.2}]},
  // Arcane wind-up: a humming pair of slightly out-of-tune tones rising E to C with a slow warble, over a soft buzzing drone that brightens.
  // level (Dec 14): evened to the other schools' hums, it was ~8 dB louder than them
  arcane:{vol:0.21,rev:0.1,layers:[
    {wave:'triangle',f0:330,f1:523,vol:0.12,detune:12,vib:[5,18]},
    {wave:'triangle',f0:330,f1:523,vol:0.12,detune:-12,vib:[4,18]},
    {wave:'sawtooth',f0:165,f1:262,vol:0.05,lp:700,lp1:1800,trem:[6,0.3]}]},
  // Holy wind-up: a soft choir "aah" (detuned triangles, a voice-like buzz through a vowel band, airy noise) rising G to C.
  holy:{vol:0.1,rev:0.12,layers:[
    {wave:'triangle',f0:392,f1:523,vol:0.2,detune:6,from:0.3},
    {wave:'triangle',f0:392,f1:523,vol:0.2,detune:-6,from:0.3},
    {wave:'sine',f0:494,f1:659,vol:0.15,vib:[5,8],from:0.3},
    {wave:'sawtooth',f0:262,f1:392,vol:0.08,bp:850,bp1:1100,q:2.5,vib:[5,10],from:0.25},
    {wave:'noise',bp:2200,bp1:4000,q:0.8,vol:0.05,from:0.3}]},
  // Shadow wind-up: a low breathy minor hum rising slowly, a whisper falling over a breath rising, slow tremolo.
  shadow:{vol:0.3,rev:0.1,layers:[
    {wave:'sawtooth',f0:220,f1:330,vol:0.18,lp:450,lp1:1100,q:1.5,trem:[3,0.5],from:0.4},
    {wave:'sawtooth',f0:262,f1:392,vol:0.12,lp:450,lp1:1100,detune:10,trem:[3,0.5],from:0.4},
    {wave:'noise',bp:1300,bp1:500,q:2,vol:0.2,trem:[4,0.6],from:0.5},
    {wave:'noise',bp:400,bp1:1000,q:1.5,vol:0.2,trem:[2.5,0.5],from:0.25}]},
  // Nature wind-up: a gentle fluttering leaf rustle under a soft reedy tone and a flute-like triangle rising C to G.
  nature:{vol:0.3,rev:0.08,layers:[
    {wave:'noise',bp:2400,bp1:3400,q:1.5,vol:0.1,trem:[13,0.6],from:0.4},
    {wave:'noise',bp:900,bp1:1200,q:1,vol:0.08,trem:[8,0.4],from:0.4},
    {wave:'sawtooth',f0:262,f1:392,vol:0.07,bp:800,bp1:1100,q:3,vib:[5,12],from:0.3},
    {wave:'triangle',f0:523,f1:784,vol:0.12,vib:[5,10],from:0.3}]}
};
// Spell sounds (Z1 step 2): which school each spell sounds like (s), whether it's a helpful spell (good:1 = heals, buffs,
// summons: a warmer release) and its own pitch (p, a step of C major pentatonic, so every spell sounds a little different and
// several casters sound like a chord). Weapon moves, bow shots, songs and physical tricks have no entry (no cast sound).
const SPELL_SFX={
  // Druid
  thorn:{s:'nature',p:1.25},mend:{s:'nature',good:1,p:1},snare:{s:'nature',p:1.5,v:0.85},rot:{s:'nature',p:0.84},
  root:{s:'nature',p:0.75},bark:{s:'nature',good:1,p:1.125},thornskin:{s:'nature',good:1,p:1.5},starfire:{s:'nature',p:1.68,v:0.83},
  // Necromancer
  tap:{s:'shadow',p:1.25},raise:{s:'shadow',good:1,p:0.75},plague:{s:'shadow',p:0.84},dread:{s:'shadow',p:1.125},
  mendb:{s:'shadow',good:1,p:1},cdark:{s:'shadow',p:1.5},bones:{s:'shadow',good:1,p:1.68},
  // Cleric
  mheal:{s:'holy',good:1,p:1},renew:{s:'holy',good:1,p:1.25},hlight:{s:'holy',p:1.5},turn:{s:'holy',p:1.125},
  gheal:{s:'holy',good:1,p:0.75},aura:{s:'holy',good:1,p:1.68},
  // Enchanter
  mlash:{s:'arcane',p:1.5},mrot:{s:'arcane',p:1},mez:{s:'arcane',p:1.125},blade:{s:'arcane',good:1,p:0.75},
  slow:{s:'arcane',p:0.84},charm:{s:'arcane',p:1.68,v:0.92},flash:{s:'arcane',p:0.84},
  phantasm:{s:'arcane',p:1.25},
  // Paladin
  loh:{s:'holy',good:1,p:0.75},pmend:{s:'holy',good:1,p:1},smiteu:{s:'holy',p:1.25},taunt:{s:'holy',p:1.125},
  consec:{s:'holy',p:0.84},
  // Shadow Knight
  siphon:{s:'shadow',p:1.25},disease:{s:'shadow',p:1},terror:{s:'shadow',p:1.5},minion:{s:'shadow',good:1,p:0.84},
  harm:{s:'shadow',p:0.75},
  // Wizard
  frost:{s:'frost',p:1.25,v:0.94},freeze:{s:'frost',p:1},shatter:{s:'frost',p:1.68,v:0.83},nova:{s:'frost',p:0.84},
  fireball:{s:'fire',p:0.75},
  blink:{s:'arcane',p:1.5},mshield:{s:'arcane',good:1,p:1.125},gate:{s:'arcane',good:1,p:0.84},
  // Magician
  lash:{s:'fire',p:1.25,v:0.88},fire:{s:'fire',good:1,p:0.84},burnout:{s:'fire',good:1,p:1.5},detonate:{s:'fire',p:0.75},
  fshield:{s:'fire',good:1,p:1.125},
  earth:{s:'nature',good:1,p:0.75},
  mende:{s:'arcane',good:1,p:1},elink:{s:'arcane',good:1,p:1.25},
  // Ranger
  mark:{s:'nature',p:1.5,v:0.88},salve:{s:'nature',good:1,p:1},
  // Shaman
  sicken:{s:'nature',p:0.84},sheal:{s:'nature',good:1,p:1},drowsy:{s:'nature',p:1.125,v:0.95},
  swarm:{s:'nature',p:1.25,v:0.95},totem:{s:'nature',p:0.75},ward:{s:'nature',good:1,p:0.84},canni:{s:'nature',good:1,p:1.68},
  // Bard (non-song magic)
  lullaby:{s:'arcane',p:1.25},
};
// Monster bolts as they fire, by the spell's name (castPlay 'bolt'). p: Malrec's is deeper, the summoner's Cinder Lash higher.
// Who sounds how when they talk (js/audio.js sfxTalk). s = the syllable, p = pitch (lower = deeper), v = level, pace = seconds
// between syllables, sing = how far the tune swings (1 = the gravedigger's), word = extra gap between made-up words.
const TALK_VOICE={digger:{s:'talk_gravel',p:1,v:1,pace:0.115,sing:1,word:0.07},   // old and gravelly (the approved one)
  smith:{s:'talk_gravel',p:0.8,v:1,pace:0.14,sing:0.6,word:0.09},                 // big, slow, few ups and downs
  gems:{s:'talk_clear',p:1.5,v:1,pace:0.1,sing:0.8,word:0.08},                   // light and precise
  bank:{s:'talk_clear',p:1.2,v:1,pace:0.095,sing:0.35,word:0.06},                 // dry and clipped, nearly one note
  marrow:{s:'talk_clear',p:0.98,v:1,pace:0.085,sing:1.7,word:0.04},               // a peddler's quick sing-song
  wizard:{s:'talk_breath',p:0.95,v:1,pace:0.14,sing:1.5,word:0.12},               // old, breathy, theatrical
  fisher:{s:'talk_breath',p:0.8,v:0.8,pace:0.15,sing:0.5,word:0.12},              // hushed: you'll scare the fish
  stable:{s:'talk_gravel',p:1.3,v:0.9,pace:0.105,sing:1.2,word:0.07}};            // warm and hearty
const TALK_TUNE=[1,1.14,0.94,1.08,1.2,0.98,0.84]; // the mumble's tune; the last syllable always sinks to the last note
// Heal casts by monster: Malrec's Rite is the menders' hymn, deeper.
const HEAL_PITCH={malrec:0.8};
const BOLT_SFX={'Ash Bolt':'ash_bolt','Cinder Lash':'ash_bolt','Shadow Bolt':'shadow_bolt','Ember Bolt':'shadow_bolt'},BOLT_PITCH={malrec:0.8,summoner:1.14};
