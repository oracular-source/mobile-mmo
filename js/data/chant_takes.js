// Demon chant takes (Sound chat, Dec 14): the watching demon's own sound, played when the eye leaves Malrec's hood.
// Loaded by the game since the owner's pick (Dec 14 16:23): SOUNDS.demon_chant below. Same recipe format as SOUNDS.
// A voice = a sawtooth through one or two band-pass "formants" (the resonances that make a vowel: "ah" ~700 + 1150 Hz,
// "oh" ~450 + 800 Hz), slightly detuned copies for a choir, a slow vibrato so it breathes. Eerie = a tritone (D against
// G#) and pitches that slide down. Long attacks so it swells out of nothing, like the eye rising (~2 s).
// Levels: each take evened to about -30 LUFS (a cultist noticing you is about -31): louder than the room, a moment.
const CHANT_TAKES={
  // A · Choir of the deep: a low wordless choir on "ah" (D, A, D), swelling up with the eye and fading slowly; a faint
  // glassy tritone high above, beating, so it never sounds settled.
  chant_a:{vol:0.71,rev:0.3,echo:[0.31,0.25,0.18],layers:[
    {wave:'sawtooth',f0:73.4,dur:3.2,att:1.4,vol:0.42,bp:700,q:4,vib:[4.6,10]},
    {wave:'sawtooth',f0:73.4,detune:14,dur:3.2,att:1.5,vol:0.28,bp:1150,q:5,vib:[5.1,12]},
    {wave:'sawtooth',f0:110,detune:-9,dur:3.0,att:1.3,vol:0.3,bp:720,q:4,vib:[5.3,10]},
    {wave:'sawtooth',f0:146.8,detune:7,dur:2.8,att:1.2,vol:0.24,bp:760,q:4,vib:[4.9,9]},
    {wave:'noise',bp:900,q:2,dur:2.6,att:1.2,vol:0.06},
    {wave:'sine',f0:1174.7,dur:2.6,att:1.6,vol:0.035},
    {wave:'sine',f0:1661.2,detune:9,dur:2.4,att:1.8,vol:0.025}]},
  // B · Three-word chant: three short sung syllables stepping down ("oh, oh, oh"), then one long low note held against
  // its tritone, the demon "answering". The most like a ritual: you'd hum it back.
  chant_b:{vol:0.76,rev:0.28,echo:[0.27,0.22,0.15],layers:[
    {wave:'sawtooth',f0:146.8,dur:0.6,att:0.12,vol:0.4,bp:450,q:4,vib:[5,8]},
    {wave:'sawtooth',f0:146.8,detune:10,dur:0.6,att:0.12,vol:0.25,bp:800,q:5},
    {wave:'sawtooth',f0:130.8,dur:0.6,att:0.12,vol:0.4,bp:450,q:4,vib:[5,8],at:0.75},
    {wave:'sawtooth',f0:130.8,detune:10,dur:0.6,att:0.12,vol:0.25,bp:800,q:5,at:0.75},
    {wave:'sawtooth',f0:110,dur:0.6,att:0.12,vol:0.4,bp:450,q:4,vib:[5,8],at:1.5},
    {wave:'sawtooth',f0:110,detune:10,dur:0.6,att:0.12,vol:0.25,bp:800,q:5,at:1.5},
    {wave:'sawtooth',f0:73.4,dur:2.6,att:0.5,vol:0.45,bp:650,q:4,vib:[4.4,14],at:2.25,drive:1.4},
    {wave:'sawtooth',f0:103.8,detune:-6,dur:2.4,att:0.6,vol:0.3,bp:700,q:4,vib:[4.8,12],at:2.3},
    {wave:'noise',bp:700,q:2,dur:2.2,att:0.6,vol:0.05,at:2.25}]},
  // C · Whispered rite: many voices muttering under their breath (breathy noise on vowel bands, pulsing like syllables),
  // over a low growling drone that rises in. Less singing, more "something is praying in the dark".
  chant_c:{vol:0.62,rev:0.32,echo:[0.23,0.3,0.2],layers:[
    {wave:'noise',bp:700,q:6,dur:3.0,att:1.0,vol:0.22,trem:[3.6,0.9]},
    {wave:'noise',bp:1150,q:7,dur:3.0,att:1.1,vol:0.16,trem:[4.3,0.9]},
    {wave:'noise',bp:450,q:6,dur:2.8,att:1.2,vol:0.18,trem:[2.9,0.85]},
    {wave:'noise',bp:2400,q:5,dur:2.4,att:1.0,vol:0.06,trem:[5.2,0.9]},
    {wave:'sawtooth',f0:55,f1:49,drop:3,dur:3.2,att:1.6,vol:0.4,bp:420,q:3,drive:2,trem:[7,0.3]},
    {wave:'sawtooth',f0:77.8,dur:2.8,att:1.8,vol:0.2,bp:600,q:4,vib:[4,15]}]},
  // D · Wail into the deep: one high voice cries out and slides down two octaves while the low choir swells underneath
  // to catch it; ends on the low tritone. The most dramatic: a "what the hell is that?" moment.
  chant_d:{vol:0.52,rev:0.3,echo:[0.33,0.28,0.2],layers:[
    {wave:'sawtooth',f0:587.3,f1:146.8,drop:2.4,dur:2.6,att:0.35,vol:0.26,bp:1100,bp1:650,fdur:2.4,q:4,vib:[5.5,30]},
    {wave:'triangle',f0:587.3,f1:146.8,drop:2.4,dur:2.4,att:0.35,vol:0.12,lp:2000,vib:[5.5,30]},
    {wave:'sawtooth',f0:73.4,dur:3.0,att:1.6,vol:0.4,bp:700,q:4,vib:[4.6,10],at:0.6},
    {wave:'sawtooth',f0:73.4,detune:12,dur:3.0,att:1.7,vol:0.25,bp:1150,q:5,vib:[5.1,12],at:0.6},
    {wave:'sawtooth',f0:103.8,detune:-8,dur:2.8,att:1.8,vol:0.28,bp:720,q:4,vib:[5.3,10],at:0.8},
    {wave:'noise',bp:900,q:2,dur:2.4,att:1.4,vol:0.05,at:0.6}]},
};
const CHANT_LABEL={chant_a:['A · Choir of the deep','a low wordless choir swelling with the eye'],chant_b:['B · Three-word chant','three sung notes stepping down, then the demon answers'],
  chant_c:['C · Whispered rite','many voices muttering over a growling drone'],chant_d:['D · Wail into the deep','a high cry sliding down into the low choir']};

// Round 2 (owner, Dec 14 16:08): "A and C, kind of the chanting into this ominous thing", not too long overall, a little
// quieter (evened to ~-32 LUFS, was -30), and timed to the eye: the muttering starts as the eye begins to rise and the
// choir lands as it comes fully out (~2 s rise).
Object.assign(CHANT_TAKES,{
  // AC1 · Mutter into the choir: the muttering voices swell in, then hand over to the low choir (the growl rides under
  // both, the glassy clash on top as the choir lands just as the eye is fully out). ~2.4 s.
  chant_ac1:{vol:0.66,rev:0.3,echo:[0.29,0.25,0.16],layers:[
    {wave:'noise',bp:700,q:6,dur:0.9,att:0.35,vol:0.22,trem:[3.6,0.9]},
    {wave:'noise',bp:1150,q:7,dur:0.9,att:0.35,vol:0.16,trem:[4.3,0.9]},
    {wave:'noise',bp:450,q:6,dur:0.85,att:0.4,vol:0.18,trem:[2.9,0.85]},
    {wave:'sawtooth',f0:55,f1:49,drop:2.2,dur:1.9,att:0.6,vol:0.32,bp:420,q:3,drive:2,trem:[7,0.3]},
    {wave:'sawtooth',f0:73.4,dur:1.6,att:0.5,vol:0.42,bp:700,q:4,vib:[4.6,10],at:0.55},
    {wave:'sawtooth',f0:73.4,detune:14,dur:1.6,att:0.55,vol:0.28,bp:1150,q:5,vib:[5.1,12],at:0.55},
    {wave:'sawtooth',f0:110,detune:-9,dur:1.5,att:0.5,vol:0.3,bp:720,q:4,vib:[5.3,10],at:0.6},
    {wave:'sawtooth',f0:146.8,detune:7,dur:1.4,att:0.45,vol:0.22,bp:760,q:4,vib:[4.9,9],at:0.65},
    {wave:'sine',f0:1174.7,dur:1.3,att:0.6,vol:0.03,at:0.7},
    {wave:'sine',f0:1661.2,detune:9,dur:1.2,att:0.7,vol:0.022,at:0.7}]},
  // AC2 · Choir over the mutter: both at once, the muttering underneath the whole time and the choir rising over it,
  // a bit shorter and darker (no high clash). ~2.6 s.
  chant_ac2:{vol:0.60,rev:0.3,echo:[0.27,0.22,0.15],layers:[
    {wave:'noise',bp:700,q:6,dur:2.0,att:0.4,vol:0.17,trem:[3.6,0.9]},
    {wave:'noise',bp:1150,q:7,dur:1.9,att:0.45,vol:0.12,trem:[4.3,0.9]},
    {wave:'noise',bp:450,q:6,dur:1.9,att:0.5,vol:0.14,trem:[2.9,0.85]},
    {wave:'sawtooth',f0:55,f1:49,drop:2.4,dur:2.1,att:1.0,vol:0.3,bp:420,q:3,drive:2,trem:[7,0.3]},
    {wave:'sawtooth',f0:73.4,dur:1.7,att:0.85,vol:0.4,bp:700,q:4,vib:[4.6,10],at:0.2},
    {wave:'sawtooth',f0:73.4,detune:14,dur:1.7,att:0.9,vol:0.26,bp:1150,q:5,vib:[5.1,12],at:0.2},
    {wave:'sawtooth',f0:103.8,detune:-8,dur:1.6,att:0.85,vol:0.28,bp:720,q:4,vib:[5.3,10],at:0.25}]},
});
Object.assign(CHANT_LABEL,{chant_ac1:['A+C 1 · Mutter into the choir','the muttering swells, then the low choir takes over'],chant_ac2:['A+C 2 · Choir over the mutter','both together, the choir rising over the muttering']});

// Round 3 (owner, Dec 14 16:23): picked A+C mix 1, "a teeny bit longer, draw it out a tad", and a deep, scary choir that
// leads it in for half a second or so before the eye floats up (deep prayers), then the mutter and the choir as before.
// The lead-in: low men's voices on "oh" (A1 and E2, a fifth, with a darker minor third creeping in), slow and close.
// Mix 1 shifted 0.65 s later, every part ~20% longer. This is the game's sound (SOUNDS.demon_chant in js/data/sounds.js).
const CHANT_LEAD=0.65;
CHANT_TAKES.chant_ac1l=(()=>{const A=CHANT_TAKES.chant_ac1;const L=A.layers.map(l=>Object.assign({},l,{at:(l.at||0)*1.2+CHANT_LEAD,dur:l.dur*1.2,att:l.att*1.1}));
  return {vol:A.vol,rev:0.32,echo:[0.31,0.26,0.17],layers:[
    {wave:'sawtooth',f0:55,dur:1.0,att:0.35,vol:0.45,bp:450,q:4,vib:[4.2,8]},
    {wave:'sawtooth',f0:55,detune:12,dur:1.0,att:0.38,vol:0.3,bp:800,q:5,vib:[4.7,10]},
    {wave:'sawtooth',f0:82.4,detune:-7,dur:0.95,att:0.4,vol:0.32,bp:480,q:4,vib:[5,9]},
    {wave:'sawtooth',f0:65.4,detune:5,dur:0.8,att:0.5,vol:0.2,bp:460,q:4,vib:[4.4,9],at:0.15},
    {wave:'noise',bp:500,q:3,dur:0.9,att:0.4,vol:0.04}].concat(L)}})();
CHANT_LABEL.chant_ac1l=['Mix 1 with the deep choir lead-in','a deep choir leads in, then the mutter and the choir as the eye rises'];
// The game's demon chant (owner's pick, Dec 14 16:23), played by sfxDemonChant (js/audio.js) when the eye leaves Malrec.
if(typeof SOUNDS!=='undefined')SOUNDS.demon_chant=Object.assign({max:1,gap:3},CHANT_TAKES.chant_ac1l);
