// Sound recipes (numbers only): every sound is built in the browser from these, no audio files (docs/research/sound-design.md).
// A sound is one or more layers played together. Layer: wave ('sine','triangle','square','sawtooth','noise'),
// f0 → f1 pitch sweep in Hz (noise: the filter sweeps instead), dur seconds, att fade-in seconds, vol 0–1,
// lp / bp / hp optional filter in Hz, at optional start delay. Per sound: max copies at once, gap = minimum seconds
// between plays, jit = random pitch wobble (0.04 = ±4%), cd = a longer cooldown for sounds that must never spam.
// Phone speakers: keep the main energy 300 Hz–2 kHz; "weight" comes from a pitch drop, not deep bass.
const SFX_BASE=0.5; // overall level before the player's volume setting
const SOUNDS={
  // Your weapon hit lands: a tiny noise click (the contact) plus a short falling tone (the body).
  hit:{max:3,gap:0.04,jit:0.04,layers:[
    {wave:'noise',dur:0.035,att:0.002,vol:0.35,bp:1800},
    {wave:'triangle',f0:440,f1:170,dur:0.09,att:0.003,vol:0.55}]},
  // A crit: the same hit, heavier: louder click, lower body, an extra low thump.
  crit:{max:2,gap:0.05,jit:0.03,layers:[
    {wave:'noise',dur:0.05,att:0.002,vol:0.5,bp:1500},
    {wave:'triangle',f0:360,f1:120,dur:0.14,att:0.003,vol:0.7},
    {wave:'sine',f0:220,f1:90,dur:0.16,att:0.004,vol:0.55}]},
  // Something hits you: a short dull thud, muffled (low-passed) so it reads as "on you", not "yours".
  hurt:{max:2,gap:0.08,jit:0.05,layers:[
    {wave:'noise',dur:0.07,att:0.003,vol:0.45,lp:700},
    {wave:'sine',f0:260,f1:110,dur:0.11,att:0.004,vol:0.6}]},
  // A button tap: very soft, very short.
  tap:{max:2,gap:0.03,jit:0.03,layers:[
    {wave:'sine',f0:900,f1:1150,dur:0.03,att:0.002,vol:0.18}]},
  // "Can't do that" (out of mana, not ready yet): two soft falling notes, at most every 1.5 s.
  nope:{max:1,gap:0.1,cd:1.5,jit:0,layers:[
    {wave:'triangle',f0:520,f1:510,dur:0.07,att:0.004,vol:0.35,lp:2000},
    {wave:'triangle',f0:390,f1:380,dur:0.09,att:0.004,vol:0.35,lp:2000,at:0.08}]}
};
// Hits that climb (Settings → Sound, owner trying it): each hit within CLIMB.window s of the last steps one note up
// this scale (a major pentatonic, so any run sounds musical), then a pause starts it over.
const CLIMB={window:2.5,scale:[1,9/8,5/4,3/2,5/3,2,9/4,5/2]};
// Other players' sounds (owner, Nov 29: faint when close, for now): quieter, muffled, and only within range.
const OTHERS={vol:0.25,lp:900,range:6*16};
const SFX_LIMIT=14; // at most this many sounds at once; extras are dropped, never queued
