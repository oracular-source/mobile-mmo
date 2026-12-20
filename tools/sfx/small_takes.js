// Takes for two small sounds, not loaded by the game yet (CHIRP1, LVL1 item 1; owner picks one of each on the Sound showcase).
// Same layer format as SOUNDS (js/data/sounds.js). Rendered for review by tools/small_takes_render.py.
// Wiring a pick: copy its recipe into AMB_SOUNDS (chirp, as 'crit_chirp') or SOUNDS (level up, as 'level_up').
const SMALL_TAKES={
  // CHIRP1 A, "tsee-tsee": two quick soft whistles, each a small rise then a dip; rounded off on top so it never pierces
  chirp_a:{vol:0.065,rev:0.08,layers:[
    {wave:'sine',f0:2900,f1:3450,drop:0.045,dur:0.07,att:0.008,vol:0.5,lp:4500,vib:[24,30]},
    {wave:'sine',f0:3450,f1:3000,drop:0.03,dur:0.03,att:0.002,vol:0.25,lp:4500,at:0.05},
    {wave:'sine',f0:2800,f1:3350,drop:0.045,dur:0.07,att:0.008,vol:0.45,lp:4500,vib:[24,30],at:0.14},
    {wave:'sine',f0:3350,f1:2850,drop:0.03,dur:0.03,att:0.002,vol:0.22,lp:4500,at:0.19}]},
  // CHIRP1 B, a little warble: a quick trill (the pitch flutters fast), then one falling note to end it
  chirp_b:{vol:0.058,rev:0.08,layers:[
    {wave:'sine',f0:2600,f1:3100,drop:0.2,dur:0.2,att:0.015,vol:0.42,lp:4500,vib:[26,140]},
    {wave:'sine',f0:3300,f1:2500,drop:0.09,dur:0.09,att:0.006,vol:0.4,lp:4500,at:0.24}]},
  // LVL1 A: three soft music-box notes climbing (G, B, D), then a low soft bell under them; the Toy Box family's sound
  level_a:{vol:0.22,rev:0.14,layers:[
    {wave:'impulse',fix:0.41,hit:0.002,ring:0.55,modes:[[784,80,0.55,0.5],[786,80,0.5,0.35],[1568,80,0.22,0.12],[2352,80,0.1,0.04]]},
    {wave:'impulse',fix:0.41,hit:0.002,ring:0.55,at:0.12,p:1.26,modes:[[784,80,0.55,0.5],[786,80,0.5,0.35],[1568,80,0.22,0.12],[2352,80,0.1,0.04]]},
    {wave:'impulse',fix:0.41,hit:0.002,ring:0.6,at:0.24,p:1.4983,modes:[[784,80,0.9,0.5],[786,80,0.85,0.35],[1568,80,0.3,0.12],[2352,80,0.12,0.04]]},
    {wave:'impulse',fix:0.41,hit:0.003,ring:0.45,at:0.24,modes:[[392,60,1.2,0.35],[394,60,1.1,0.25],[784,60,0.6,0.1],[1082,60,0.4,0.06]]}]},
  // LVL1 B: a warm chord swelling in (G major, low and soft), a celesta touch on top as it peaks, a breath of air
  level_b:{vol:0.28,rev:0.16,layers:[
    {wave:'sine',f0:392,dur:0.9,att:0.28,vol:0.3},
    {wave:'sine',f0:494,dur:0.85,att:0.3,vol:0.24},
    {wave:'sine',f0:587,dur:0.8,att:0.32,vol:0.22},
    {wave:'triangle',f0:784,dur:0.7,att:0.34,vol:0.1,lp:2500},
    {wave:'noise',bp:3500,q:0.9,att:0.25,dur:0.35,vol:0.03},
    {wave:'impulse',fix:0.41,hit:0.002,ring:0.5,at:0.3,modes:[[1568,90,0.6,0.25],[1572,90,0.55,0.18],[3136,90,0.15,0.04]]}]}
};
