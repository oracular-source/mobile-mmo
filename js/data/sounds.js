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
  // ---- Monsters, round 2 (v0.280, owner Nov 30: notice, attack and death are three different sounds per family; the
  // warning ding was dropped because each notice sound is its own warning). attack_* plays when that monster's hit
  // lands on you, with the shared "hurt" thud kept underneath, quieter, so "it hit me" reads the same everywhere.
  // Rat bite: a tiny chirp and a click of teeth.
  attack_rat:{vol:3.389,rev:0.03,max:2,gap:0.08,jit:0.08,layers:[
    {wave:'triangle',f0:2200,f1:1700,drop:0.04,dur:0.05,att:0.002,vol:0.35},
    {wave:'impulse',fix:0.31,hit:0.002,at:0.01,modes:[[2600,18,0.02,0.4],[3400,20,0.015,0.25]]},
    {wave:'impulse',fix:0.31,hit:0.002,at:0.04,p:0.9,modes:[[2600,18,0.02,0.3],[3400,20,0.015,0.2]]}]},
  // Wolf snap: the jaws clack shut with a short snarl.
  attack_wolf:{vol:2.239,rev:0.04,max:2,gap:0.08,jit:0.06,layers:[
    {wave:'sawtooth',f0:130,f1:105,drop:0.12,dur:0.14,att:0.01,vol:0.45,bp:560,q:1.4,drive:3,trem:[30,0.8]},
    {wave:'impulse',fix:0.31,hit:0.003,at:0.07,modes:[[950,12,0.04,0.6],[1700,14,0.03,0.4]]},
    {wave:'noise',bp:450,q:2,dur:0.12,vol:0.25,trem:[30,0.9]}]},
  // Skeleton sword: a dry bony swish and a clack.
  attack_skel:{vol:2.213,rev:0.04,max:2,gap:0.08,jit:0.05,layers:[
    {wave:'noise',bp:1900,bp1:900,fdur:0.09,q:1.5,dur:0.1,att:0.01,vol:0.4},
    {wave:'impulse',fix:0.31,hit:0.002,at:0.08,modes:[[1500,16,0.035,0.5],[2500,18,0.025,0.35]]},
    {wave:'impulse',fix:0.31,hit:0.002,at:0.105,p:1.15,modes:[[1500,16,0.03,0.3],[2500,18,0.02,0.2]]}]},
  // Beetles: a dry chitter (fast clicks), a pincer snap, and a shell crunch.
  notice_beetle:{vol:4.786,rev:0.04,max:2,gap:0.3,jit:0.05,layers:[
    {wave:'noise',bp:2300,q:3,dur:0.28,att:0.02,vol:0.5,trem:[42,1]},
    {wave:'noise',bp:1400,q:3,dur:0.22,att:0.02,vol:0.25,at:0.05,trem:[37,1]}]},
  attack_beetle:{vol:2.85,rev:0.03,max:2,gap:0.08,jit:0.06,layers:[
    {wave:'impulse',fix:0.31,hit:0.002,modes:[[1500,12,0.035,0.5],[1050,10,0.035,0.4]]},
    {wave:'impulse',fix:0.31,hit:0.002,at:0.05,p:0.85,modes:[[1500,12,0.045,0.55],[1050,10,0.04,0.45]]}]},
  die_beetle:{vol:6.237,rev:0.05,max:2,gap:0.1,jit:0.05,layers:[
    {wave:'noise',bp:1800,q:1.5,dur:0.08,vol:0.5,trem:[60,1]},
    {wave:'noise',bp:900,q:1.2,dur:0.12,vol:0.35,at:0.04,trem:[45,1]},
    {wave:'noise',bp:2200,q:3,dur:0.25,att:0.01,vol:0.18,at:0.12,trem:[25,1]},
    {wave:'noise',bp:500,q:1.2,dur:0.05,vol:0.3,at:0.32}]},
  // Boar: two wet snorts and a grunt; a short grunt behind the tusks; a rough squeal that ends in a grunt.
  notice_boar:{vol:1.135,rev:0.05,max:2,gap:0.4,jit:0.05,layers:[
    {wave:'noise',lp:900,lp1:400,fdur:0.08,dur:0.08,att:0.01,vol:0.5},
    {wave:'noise',lp:900,lp1:400,fdur:0.08,dur:0.08,att:0.01,vol:0.5,at:0.12},
    {wave:'sawtooth',f0:150,f1:120,drop:0.2,dur:0.22,att:0.02,vol:0.5,at:0.24,bp:650,q:1.3,drive:3,trem:[18,0.7]}]},
  attack_boar:{vol:2.138,rev:0.04,max:2,gap:0.08,jit:0.05,layers:[
    {wave:'sawtooth',f0:170,f1:120,drop:0.1,dur:0.12,att:0.01,vol:0.5,bp:700,q:1.3,drive:3,trem:[20,0.6]},
    {wave:'noise',bp:600,q:1,dur:0.05,vol:0.35,at:0.06}]},
  die_boar:{vol:0.977,rev:0.05,max:2,gap:0.1,jit:0.05,layers:[
    {wave:'sawtooth',f0:1250,f1:520,drop:0.35,dur:0.36,att:0.01,vol:0.3,bp:1000,q:1.5,drive:2.5,vib:[14,60]},
    {wave:'sawtooth',f0:140,f1:95,drop:0.2,dur:0.22,att:0.02,vol:0.45,at:0.36,bp:600,q:1.3,drive:3,trem:[16,0.7]}]},
  // Shambling corpse: a low throaty groan; a wet slap; a long groan sinking away and a slump.
  notice_dead:{vol:0.944,rev:0.06,max:2,gap:0.5,jit:0.05,layers:[
    {wave:'sawtooth',f0:105,f1:125,drop:0.5,dur:0.55,att:0.12,vol:0.5,bp:480,q:2,drive:2,vib:[5,40],trem:[7,0.4]},
    {wave:'noise',bp:700,q:3,dur:0.5,att:0.12,vol:0.18,trem:[7,0.5]}]},
  attack_dead:{vol:3.758,rev:0.04,max:2,gap:0.08,jit:0.06,layers:[
    {wave:'noise',bp:800,q:1,dur:0.06,att:0.003,vol:0.5},{wave:'noise',lp:400,dur:0.08,vol:0.4,drive:2},
    {wave:'sawtooth',f0:115,f1:95,drop:0.12,dur:0.13,att:0.02,vol:0.3,bp:500,q:2}]},
  die_dead:{vol:0.794,rev:0.06,max:2,gap:0.1,jit:0.05,layers:[
    {wave:'sawtooth',f0:120,f1:70,drop:0.7,dur:0.75,att:0.05,vol:0.5,bp:450,q:2,drive:2,vib:[4,50],trem:[6,0.5]},
    {wave:'noise',bp:500,q:1.2,dur:0.08,vol:0.35,at:0.7}]},
  // The Weeping Bride: a ghostly wail rising; a sharp shriek; the wail falling away.
  notice_bride:{vol:0.269,rev:0.12,max:1,gap:0.6,jit:0.03,layers:[
    {wave:'sine',f0:620,f1:930,drop:0.6,dur:0.7,att:0.15,vol:0.45,vib:[5,45]},
    {wave:'sine',f0:1240,f1:1860,drop:0.6,dur:0.6,att:0.15,vol:0.08,vib:[5,45]},
    {wave:'noise',bp:1600,q:2,dur:0.6,att:0.15,vol:0.12}]},
  attack_bride:{vol:1.288,rev:0.1,max:1,gap:0.08,jit:0.04,layers:[
    {wave:'triangle',f0:1300,f1:950,drop:0.15,dur:0.16,att:0.005,vol:0.4,vib:[9,60]},
    {wave:'noise',bp:2400,q:2,dur:0.12,att:0.005,vol:0.2}]},
  die_bride:{vol:0.324,rev:0.15,max:1,gap:0.1,jit:0.03,layers:[
    {wave:'sine',f0:930,f1:300,drop:1,dur:1.05,att:0.03,vol:0.45,vib:[5,60]},
    {wave:'sine',f0:1860,f1:600,drop:1,dur:0.9,att:0.03,vol:0.07,vib:[5,60]},
    {wave:'noise',bp:1400,bp1:500,fdur:1,q:2,dur:1,att:0.03,vol:0.1}]},
  // Cultists (people): a shouted "hah!", an effort grunt with a swish, a falling "ahh". Two vowel bands (~700 and
  // ~1150 Hz) on a buzzy tone make it read as a voice; bosses play it lower (MOB_SFX).
  notice_cult:{vol:2.265,rev:0.06,max:2,gap:0.4,jit:0.05,layers:[
    {wave:'sawtooth',f0:150,f1:195,drop:0.08,dur:0.22,att:0.015,vol:0.55,bp:720,q:3,drive:1.5},
    {wave:'sawtooth',f0:150,f1:195,drop:0.08,dur:0.22,att:0.015,vol:0.35,bp:1150,q:4},
    {wave:'noise',bp:1800,q:2,dur:0.05,att:0.005,vol:0.15}]},
  attack_cult:{vol:3.055,rev:0.04,max:2,gap:0.08,jit:0.06,layers:[
    {wave:'sawtooth',f0:140,f1:115,drop:0.1,dur:0.11,att:0.01,vol:0.5,bp:650,q:3,drive:1.5},
    {wave:'sawtooth',f0:140,f1:115,drop:0.1,dur:0.11,att:0.01,vol:0.3,bp:1050,q:4},
    {wave:'noise',bp:1500,bp1:700,fdur:0.1,q:1.5,dur:0.1,att:0.01,vol:0.25,at:0.04}]},
  die_cult:{vol:1.216,rev:0.06,max:2,gap:0.1,jit:0.05,layers:[
    {wave:'sawtooth',f0:175,f1:95,drop:0.5,dur:0.55,att:0.02,vol:0.5,bp:700,bp1:500,fdur:0.5,q:3,drive:1.5},
    {wave:'sawtooth',f0:175,f1:95,drop:0.5,dur:0.5,att:0.02,vol:0.3,bp:1100,bp1:800,fdur:0.5,q:4},
    {wave:'noise',bp:500,q:1.2,dur:0.06,vol:0.3,at:0.52}]},
  // Wisps: an airy flare rising; a crackle of embers; a puff going out.
  notice_wisp:{vol:0.676,rev:0.08,max:2,gap:0.4,jit:0.05,layers:[
    {wave:'noise',bp:900,bp1:2800,fdur:0.3,q:2,dur:0.08,att:0.25,vol:0.45},
    {wave:'sine',f0:880,f1:1400,drop:0.3,dur:0.1,att:0.25,vol:0.2}]},
  attack_wisp:{vol:6.384,rev:0.05,max:2,gap:0.08,jit:0.08,layers:[
    {wave:'noise',bp:2400,q:1.2,dur:0.08,att:0.003,vol:0.4,trem:[55,1]},
    {wave:'impulse',fix:0.31,hit:0.002,at:0.02,modes:[[2200,10,0.015,0.4]]},{wave:'impulse',fix:0.31,hit:0.002,at:0.06,p:0.8,modes:[[2200,10,0.015,0.3]]}]},
  die_wisp:{vol:1.462,rev:0.08,max:2,gap:0.1,jit:0.05,layers:[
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
  // Armour piece into your bags (round 2, owner Nov 30: blue+ only, so a touch richer): a padded leather flump, a quick
  // rustle of cloth, then a faint shake of mail rings (high, shaken noise, like many tiny rings) and one small buckle tink.
  loot_cloth:{vol:3.5,rev:0.03,max:2,gap:0.08,jit:0.06,layers:[
    {wave:'noise',fix:0.71,lp:700,lp1:200,fdur:0.09,dur:0.1,att:0.006,vol:0.8,drive:1.5},
    {wave:'noise',fix:0.71,bp:1800,bp1:2800,fdur:0.1,q:0.9,dur:0.1,att:0.012,at:0.015,vol:0.18,trem:[38,0.8]},
    {wave:'noise',fix:0.37,bp:5500,q:2.5,dur:0.13,att:0.01,at:0.04,vol:0.12,trem:[65,1]},
    {wave:'impulse',fix:0.41,hit:0.002,ring:0.3,at:0.06,modes:[[2750,40,0.09,0.04],[5080,40,0.05,0.02]]}]},
  // Weapon (round 2): a steel "shing" (a bright scrape sweeping up, like a blade leaving a sheath), a short weighty
  // touch as it's set down, and a steel ring on metal-bar partials (1, 2.76, 5.4) with a beating pair for shimmer.
  loot_metal:{vol:0.95,rev:0.05,max:2,gap:0.08,jit:0.04,layers:[
    {wave:'noise',fix:0.21,bp:3500,bp1:8000,fdur:0.12,q:3,dur:0.12,att:0.02,vol:0.4},
    {wave:'impulse',fix:0.21,hit:0.004,at:0.1,modes:[[560,12,0.06,1.2],[900,14,0.04,0.55]]},
    {wave:'impulse',fix:0.21,hit:0.002,ring:0.45,at:0.1,modes:[[1300,60,0.24,0.13],[1305,60,0.24,0.1],[3590,70,0.18,0.1],[7020,70,0.1,0.05]]}]},
  // Off hand (round 2, owner: v0.286 "not that great"): a wooden shield set down. A soft padded mallet (long impulse, no
  // sharp click) wakes wood-plate modes (1, 1.47, 2.09, 2.56: hollow and boxy, the high ones die first), a low body thump
  // of filtered noise (not a drum tone), and a soft tick of the metal rim.
  loot_wood:{vol:4.6,rev:0.05,max:2,gap:0.08,jit:0.05,layers:[
    {wave:'impulse',fix:0.31,hit:0.006,modes:[[215,8,0.12,0.65],[316,9,0.1,0.85],[450,10,0.08,0.6],[550,10,0.06,0.45],[830,12,0.03,0.12]]},
    {wave:'noise',fix:0.61,lp:300,lp1:140,fdur:0.06,dur:0.07,att:0.004,vol:0.45},
    {wave:'impulse',fix:0.41,hit:0.002,ring:0.2,at:0.012,modes:[[3400,50,0.07,0.08],[5200,50,0.05,0.06]]}]},
  // Ring or necklace: one small bright ding.
  loot_jewel:{vol:1.1,rev:0.06,max:2,gap:0.08,jit:0.03,layers:[
    {wave:'impulse',fix:0.41,hit:0.002,ring:0.4,modes:[[2093,80,0.35,0.1],[4186,80,0.3,0.15],[6272,80,0.18,0.08]]}]},
  // Summon key (round 2, owner: v0.286 "too much like the skeleton, a little loud"): no dry clicks. One heavy iron key
  // with a clear warm ring (metal-bar partials 1, 2.76, 5.4 on a low note, a beating pair for shimmer, high Q so there's
  // no knock), then a softer second touch as it settles. Lower and warmer than coins and the jewel ding.
  loot_key:{vol:2.1,rev:0.06,max:2,gap:0.08,jit:0.04,layers:[
    {wave:'impulse',fix:0.41,hit:0.002,ring:0.4,modes:[[780,70,0.3,0.1],[783,70,0.3,0.08],[2150,70,0.16,0.05],[4220,70,0.16,0.15]]},
    {wave:'impulse',fix:0.41,hit:0.002,ring:0.4,at:0.075,p:0.97,modes:[[780,70,0.22,0.04],[783,70,0.22,0.03],[2150,70,0.12,0.02],[4220,70,0.1,0.05]]}]},
  // Enchant orb (v0.287, owner: v0.286 "sounds like a sad clown horn"; wanted heavenly, then a tink): a soft rising pad
  // (root, fifth and octave, each a pair a few cents apart that shimmer against each other, no wobble) whose filter
  // opens as it swells, a breath of air, then a glass tink on wine-glass partials.
  loot_orb:{vol:0.7,rev:0.15,max:1,gap:0.3,jit:0.02,layers:[
    {wave:'noise',bp:2000,bp1:7000,fdur:0.4,q:1.5,att:0.4,dur:0.05,vol:0.1},
    {wave:'sawtooth',f0:880,detune:8,lp:1200,lp1:6000,fdur:0.45,att:0.42,dur:0.12,vol:0.04},
    {wave:'sawtooth',f0:880,detune:-8,lp:1200,lp1:6000,fdur:0.45,att:0.42,dur:0.12,vol:0.04},
    {wave:'sawtooth',f0:1319,detune:8,lp:1200,lp1:6000,fdur:0.45,att:0.42,dur:0.12,vol:0.03},
    {wave:'sawtooth',f0:1319,detune:-8,lp:1200,lp1:6000,fdur:0.45,att:0.42,dur:0.12,vol:0.03},
    {wave:'sawtooth',f0:1760,detune:8,bp:1150,q:4,fdur:0.45,att:0.42,dur:0.12,vol:0.04},
    {wave:'sawtooth',f0:1760,detune:-8,bp:2900,q:4,fdur:0.45,att:0.42,dur:0.12,vol:0.04},
    {wave:'impulse',fix:0.41,hit:0.0015,ring:0.6,at:0.44,modes:[[2637,120,0.6,0.1],[2641,120,0.6,0.08],[6065,120,0.35,0.05],[10550,120,0.15,0.02]]}]},
  // Item crumbling into enchant dust: a soft sparkly crumble.
  loot_dust:{vol:2.5,rev:0.06,max:1,gap:0.1,jit:0.05,layers:[
    {wave:'noise',bp:1200,q:1,dur:0.2,att:0.01,vol:0.15,trem:[40,1]},
    {wave:'noise',bp:4500,q:1,dur:0.25,att:0.01,vol:0.25,trem:[33,1]},
    {wave:'impulse',fix:0.41,hit:0.002,ring:0.2,at:0.05,modes:[[3136,60,0.06,0.1]]},
    {wave:'impulse',fix:0.41,hit:0.002,ring:0.2,at:0.12,modes:[[4186,60,0.06,0.08]]},
    {wave:'impulse',fix:0.41,hit:0.002,ring:0.2,at:0.19,modes:[[3520,60,0.06,0.06]]}]},
  // Blue drop (v0.287, owner: v0.286 chimes "cheesy, generic"): no tune any more. A small silver bell struck twice, the
  // second a fifth up, with a breath of air. Real bell partials (1, 2, 2.76, 5.4) and a beating pair for shimmer. Short and
  // light like RuneScape's drop sounds, made of a real material like Diablo 2's gem ding.
  chime_blue:{vol:1,rev:0.1,max:1,gap:0.3,jit:0.01,layers:[
    {wave:'noise',bp:6000,bp1:9000,fdur:0.2,q:0.8,att:0.004,dur:0.25,vol:0.06},
    {wave:'impulse',fix:0.41,hit:0.002,ring:0.5,modes:[[1760,90,0.9,0.12],[1764,90,0.9,0.1],[3520,90,0.6,0.06],[4858,90,0.4,0.05],[9504,90,0.18,0.03]]},
    {wave:'impulse',fix:0.41,hit:0.002,ring:0.5,at:0.11,p:1.5,modes:[[1760,90,0.9,0.072],[1764,90,0.9,0.06],[3520,90,0.6,0.036],[4858,90,0.4,0.03],[9504,90,0.18,0.018]]}]},
  // Pink drop, the rarest sound (v0.287; v0.300 owner: the thump sounded like an electronic drum, removed): a short breath rushing in, then a church bell (hum, prime, a
  // brighter tierce, nominal as a beating pair, quiet upper partials) left to ring out with a faint shimmer. The bell is
  // the blue's grown-up cousin: same material, lower, bigger, longer. Long is fine: you hear it a few times in a playthrough.
  chime_pink:{vol:0.75,rev:0.18,max:1,gap:0.5,jit:0.01,layers:[
    {wave:'noise',bp:800,bp1:5000,fdur:0.3,q:0.7,att:0.28,dur:0.04,vol:0.2},
    {wave:'impulse',fix:0.41,hit:0.003,ring:0.5,at:0.3,modes:[[294,40,1.6,0.04],[587,80,1.2,0.1],[734,80,1,0.12],[880,80,0.6,0.04],[1174,90,1.4,0.12],[1177,90,1.4,0.1],[1761,90,0.5,0.05],[2389,90,0.3,0.04],[3130,90,0.15,0.03]]},
    {wave:'sine',f0:2349,att:0.15,dur:0.9,vol:0.03,at:0.35},{wave:'sine',f0:2356,att:0.15,dur:0.9,vol:0.03,at:0.35}]}
};
// Other players' sounds (owner, Nov 29: faint when close is right): quieter, muffled, and only within range.
const OTHERS={vol:0.25,lp:900,range:6*16};
// Which monsters use which voice (v0.268 round 1: rats, wolves, skeletons; v0.280 round 2: every Zone 1 family). p = pitch (bigger = lower), v = level.
// Monsters not listed are silent until their family gets a sound. Rule (owner, Nov 30): a family shares one voice and
// each kind in it gets its own tone (pitch), so you hear "a cultist" and also which one; steps of ~7%+ so the
// per-play wobble (jit) doesn't blur two kinds together.
const MOB_SFX={rat:{fam:'rat'},trat:{fam:'rat',p:0.95},crat:{fam:'rat',p:0.93},brat:{fam:'rat',p:0.8},palerat:{fam:'rat',p:1.12},
  gnaw:{fam:'rat',p:0.6,v:1.3},wolf:{fam:'wolf'},oldscar:{fam:'wolf',p:0.9,v:1.1},greyfang:{fam:'wolf',p:0.82,v:1.25},cskel:{fam:'skel'},
  // round 2 (v0.280)
  beetle:{fam:'beetle'},ironshell:{fam:'beetle',p:0.75,v:1.25},boar:{fam:'boar'},dead:{fam:'dead'},bride:{fam:'bride',v:1.1},
  zealot:{fam:'cult'},ashcaller:{fam:'cult',p:1.07},chanter:{fam:'cult',p:1.15},summoner:{fam:'cult',p:0.93},mender:{fam:'cult',p:1.23},
  deacon:{fam:'cult',p:0.86},acolyte:{fam:'cult',p:0.8,v:1.15},prior:{fam:'cult',p:0.68,v:1.25},bellringer:{fam:'cult',p:0.62,v:1.25},
  malrec:{fam:'cult',p:0.74,v:1.3},wisp:{fam:'wisp'},gwisp:{fam:'wisp',p:0.8,v:1.2},cwisp:{fam:'wisp',p:1.2,v:0.8}};
// Under a monster's own attack sound the shared "hurt" thud plays at this level (owner, Nov 30: keep both)
const HURT_UNDER=0.55;
const MOB_SFX_FAR=12*16; // noticing is heard at any distance, down to half volume this far away (12 tiles)
const SFX_LIMIT=14; // at most this many sounds at once; extras are dropped, never queued
// Loot (v0.286): which ping each gear slot plays (js/audio.js sfxLoot). Armour slots share the cloth flump.
const LOOT_SFX={weapon:'loot_metal',offhand:'loot_wood',ring:'loot_jewel',neck:'loot_jewel',head:'loot_cloth',chest:'loot_cloth',legs:'loot_cloth',hands:'loot_cloth',feet:'loot_cloth'};
const LOOT_WAIT=0.35; // s after a kill before the loot sound, so the death cry finishes first
const LOOT_CD=1.5;     // s: after a loot sound, another only plays if it's a better drop (fast kills don't chain sounds)
const LOOT_UNDER=0.6;  // a blue/pink item's type ping plays this quiet under its bell, at the same moment
// Crunch A/B (v0.300): bits = steps per sample (fewer = grittier), hold = samples held (2 ≈ 22 kHz like old OSRS,
// 4 ≈ 11 kHz), wet = how much crunched sound replaces the clean one. SFX_CRUNCH picks the level in the game.
const CRUNCH={off:{bits:16,hold:1,wet:0},light:{bits:8,hold:2,wet:0.5},full:{bits:8,hold:2,wet:1},heavy:{bits:6,hold:4,wet:1}};
const SFX_CRUNCH='off';
