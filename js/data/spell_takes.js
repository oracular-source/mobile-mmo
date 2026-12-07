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
// Levels for the takes, against today's (v0.312) sounds: REL = release level (A, B, C), HUM = hum level for take C (flat,
// no rise in pitch or swell), TINY = take D's release cut short (length share, level).
const SPELL_TAKE={rel:0.7,hum:0.2,tiny:{dur:0.5,vol:0.6}};
