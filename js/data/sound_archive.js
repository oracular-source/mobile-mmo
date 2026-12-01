// Sound archive (v0.305, owner Nov 30: "archive, don't delete"): sounds taken out of play, kept as recipes for other uses.
// Numbers only. The game does not load this file; the Sound showcase does (its Archive section plays them).
// Each entry: was = what it was and why it left, for = what it might suit later, r = the recipe (same format as SOUNDS).
const SOUND_ARCHIVE={
  loot_metal:{was:"Blue+ weapon drop ping, v0.300 (steel shing, set down, ring). Out of play v0.305: gear drops play only their rarity bell.",for:"equipping a weapon, the blacksmith, a sword pulled from a wall",
   r:{vol:0.95,rev:0.05,max:2,gap:0.08,jit:0.04,layers:[
    {wave:'noise',fix:0.21,bp:3500,bp1:8000,fdur:0.12,q:3,dur:0.12,att:0.02,vol:0.4},
    {wave:'impulse',fix:0.21,hit:0.004,at:0.1,modes:[[560,12,0.06,1.2],[900,14,0.04,0.55]]},
    {wave:'impulse',fix:0.21,hit:0.002,ring:0.45,at:0.1,modes:[[1300,60,0.24,0.13],[1305,60,0.24,0.1],[3590,70,0.18,0.1],[7020,70,0.1,0.05]]}]}},
  loot_cloth:{was:"Blue+ armour drop ping, v0.300 (leather flump, cloth rustle, faint mail, buckle tink). Out of play v0.305.",for:"equipping armour, changing outfits, dyeing gear",
   r:{vol:3.5,rev:0.03,max:2,gap:0.08,jit:0.06,layers:[
    {wave:'noise',fix:0.71,lp:700,lp1:200,fdur:0.09,dur:0.1,att:0.006,vol:0.8,drive:1.5},
    {wave:'noise',fix:0.71,bp:1800,bp1:2800,fdur:0.1,q:0.9,dur:0.1,att:0.012,at:0.015,vol:0.18,trem:[38,0.8]},
    {wave:'noise',fix:0.37,bp:5500,q:2.5,dur:0.13,att:0.01,at:0.04,vol:0.12,trem:[65,1]},
    {wave:'impulse',fix:0.41,hit:0.002,ring:0.3,at:0.06,modes:[[2750,40,0.09,0.04],[5080,40,0.05,0.02]]}]}},
  loot_wood:{was:"Blue+ off hand drop ping, v0.300 (wooden shield set down, rim tick). Out of play v0.305.",for:"equipping an off hand, a crate opening, wooden doors and chests",
   r:{vol:4.6,rev:0.05,max:2,gap:0.08,jit:0.05,layers:[
    {wave:'impulse',fix:0.31,hit:0.006,modes:[[215,8,0.12,0.65],[316,9,0.1,0.85],[450,10,0.08,0.6],[550,10,0.06,0.45],[830,12,0.03,0.12]]},
    {wave:'noise',fix:0.61,lp:300,lp1:140,fdur:0.06,dur:0.07,att:0.004,vol:0.45},
    {wave:'impulse',fix:0.41,hit:0.002,ring:0.2,at:0.012,modes:[[3400,50,0.07,0.08],[5200,50,0.05,0.06]]}]}},
  loot_jewel:{was:"Blue+ ring/necklace drop ping, v0.300 (one bright ding). Out of play v0.305.",for:"putting on a ring, the gem trader, a UI \"done\" tick",
   r:{vol:1.1,rev:0.06,max:2,gap:0.08,jit:0.03,layers:[
    {wave:'impulse',fix:0.41,hit:0.002,ring:0.4,modes:[[2093,80,0.35,0.1],[4186,80,0.3,0.15],[6272,80,0.18,0.08]]}]}},
  coin:{was:"Per-kill coin, v0.286 (three small coin tinks). Out of play v0.293: coins only on buying and selling.",for:"picking up a few coins, a tip jar, a small quest reward",
   r:{vol:0.6,rev:0.03,max:2,gap:0.06,jit:0.06,layers:[
    {wave:'impulse',fix:0.11,hit:0.002,ring:0.3,modes:[[850,10,0.015,0.90],[2780,60,0.060,0.30],[3720,60,0.050,0.26],[4930,60,0.040,0.36]]},
    {wave:'impulse',fix:0.11,hit:0.002,ring:0.3,at:0.045,p:1.07,modes:[[850,10,0.015,0.65],[2780,60,0.051,0.22],[3720,60,0.043,0.19],[4930,60,0.034,0.26]]},
    {wave:'impulse',fix:0.11,hit:0.002,ring:0.3,at:0.085,p:0.95,modes:[[850,10,0.015,0.45],[2780,60,0.042,0.15],[3720,60,0.035,0.13],[4930,60,0.028,0.17]]}]}},
  chime_pink_v286:{was:"Pink drop, v0.286 tune (five rising sine notes ending in a shimmer). Out of play v0.293 (owner: chimes cheesy/generic).",for:"a quest done fanfare, a level up, a music box in town",
   r:{vol:0.33,rev:0.1,max:1,gap:0.5,jit:0.01,layers:[
    {wave:'sine',f0:523,dur:0.35,att:0.004,vol:0.3},{wave:'sine',f0:4186,dur:0.2,att:0.004,vol:0.25},
    {wave:'sine',f0:659,dur:0.35,att:0.004,vol:0.3,at:0.09},{wave:'sine',f0:5274,dur:0.2,att:0.004,vol:0.25,at:0.09},
    {wave:'sine',f0:784,dur:0.35,att:0.004,vol:0.3,at:0.18},{wave:'sine',f0:6272,dur:0.2,att:0.004,vol:0.25,at:0.18},
    {wave:'sine',f0:1047,dur:0.4,att:0.004,vol:0.25,at:0.27},{wave:'sine',f0:4186,dur:0.25,att:0.004,vol:0.25,at:0.27},
    {wave:'sine',f0:1319,dur:0.45,att:0.004,vol:0.25,at:0.36},{wave:'sine',f0:5274,dur:0.25,att:0.004,vol:0.25,at:0.36},
    {wave:'sine',f0:1568,dur:0.8,att:0.004,vol:0.12,at:0.45},{wave:'sine',f0:1574,dur:0.8,att:0.004,vol:0.12,at:0.45},
    {wave:'sine',f0:784,dur:0.8,att:0.004,vol:0.25,at:0.45},{wave:'sine',f0:6272,dur:0.6,att:0.004,vol:0.14,at:0.45},{wave:'sine',f0:6280,dur:0.6,att:0.004,vol:0.14,at:0.45}]}},
  chime_blue_v286:{was:"Blue drop, v0.286 tune (quick rising C-E-G of soft sine notes). In play again in v0.305, out in v0.309: the owner picked the silver bell struck twice.",for:"a quest step done, a skill point ready, opening the Journal, a small fanfare",
   r:{vol:0.23,rev:0.08,max:1,gap:0.2,jit:0.01,layers:[
    {wave:'sine',f0:523,dur:0.3,att:0.004,vol:0.3},{wave:'sine',f0:1047,dur:0.25,att:0.004,vol:0.22},{wave:'sine',f0:4186,dur:0.2,att:0.004,vol:0.36},
    {wave:'sine',f0:659,dur:0.3,att:0.004,vol:0.3,at:0.08},{wave:'sine',f0:1319,dur:0.25,att:0.004,vol:0.22,at:0.08},{wave:'sine',f0:5274,dur:0.2,att:0.004,vol:0.36,at:0.08},
    {wave:'sine',f0:784,dur:0.35,att:0.004,vol:0.3,at:0.16},{wave:'sine',f0:1568,dur:0.3,att:0.004,vol:0.22,at:0.16},{wave:'sine',f0:6272,dur:0.2,att:0.004,vol:0.18,at:0.16}]}}
};
