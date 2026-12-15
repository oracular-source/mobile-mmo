// Ambience numbers (Zone 1 sound step 3, Dec 11 soundboard): each area's bed and spot sounds, played by js/ambience.js.
// In the game since Dec 13 (owner picked take C and asked for sounds tied to what you see).
// Levels (measured with tools/amb_measure.py, since Claude can't listen): spot sounds about -52 to -46 LUFS (well under
// a spell's ~-41 and a hit's ~-35, so fights always read over them); beds about -60 to -55 LUFS (felt more than heard).
// Phone speakers: keep energy 300 Hz–3 kHz; nothing important below 250 Hz (phones can't play it).
const AMB_LEVEL=1;    // overall ambience level (later its own slider in Settings → Sound)
const AMB_SOLO=1;     // level of a spot sound played on its own (soundboard buttons)
const AMB_FAR={vol:0.4,lp:1100,rev:0.25};
// Distance (owner, Dec 13 23:27: dynamic, not "full volume or nothing"): ref = tiles of full volume round a source;
// roll = how fast it falls after that (inverse curve, tapered to silence at the spot's range); lpNear/lpFar = the
// treble (Hz) heard right beside it / at the edge of its range (smooth in between); pan = how hard a sound beside you
// leans left/right; edge = tiles past the screen edge a source can still be heard from (so a fire fades out, not cuts).
const AMB_DIST={ref:1.5,roll:0.6,lpNear:14000,lpFar:1600,pan:0.8,edge:2,voices:14,wallVol:0.5,wallLp:900}; // wallVol/wallLp: behind a wall, half as loud and muffled // voices: most scenery sounds ringing at once // a spot heard far away: quieter, duller, more echo
// Takes for the soundboard. bed = bed level (0 = no bed), rate = how often spots fire (x), lively = also play `lively` spots.
const AMB_TAKES={
  a:{name:'A · Sparse',note:'no background; a sound from the scenery every so often (RuneScape-like)',bed:0,rate:0.7,lively:0},
  b:{name:'B · Bed + spots',note:'a faint wind or hum underneath, scenery sounds now and then',bed:1,rate:1,lively:0},
  c:{name:'C · Lively',note:'the bed a bit louder, scenery sounds twice as often, plus a few extra ones',bed:1.4,rate:2,lively:1}};
// Beds: layers loop forever (see ambBedBuild in js/ambience.js for the fields).
const AMB_BEDS={
  // open ground: a soft wind that rises and falls, plus a faint airy hiss on top
  wind_open:{layers:[
    {wave:'noise',bp:600,q:0.8,vol:0.02,gust:[0.25,1,2.5],sweep:[380,900,3]},
    {wave:'noise',hp:2500,lp:5000,vol:0.0025,gust:[0.2,1,2]}]},
};
// Spot sounds: same layer format as SOUNDS (js/data/sounds.js), played by ambSpot.
const AMB_SOUNDS={
  // a small songbird: two quick falling chirps
  amb_chirp:{vol:0.1,rev:0.08,layers:[
    {wave:'sine',f0:2700,f1:2100,drop:0.06,dur:0.06,att:0.005,vol:0.5,vib:[30,60]},
    {wave:'sine',f0:2550,f1:1900,drop:0.07,dur:0.07,att:0.005,vol:0.45,at:0.11}]},
  // a crow, far off: a rough nasal "caw"
  amb_crow:{vol:0.4,rev:0.15,layers:[
    {wave:'sawtooth',f0:620,f1:520,drop:0.22,dur:0.22,att:0.02,vol:0.3,bp:1100,q:2,trem:[38,0.6],drive:2},
    {wave:'noise',bp:1300,q:2,dur:0.2,att:0.02,vol:0.25}]},
  // the signpost creaks in the wind: a slow wooden groan
  amb_creak:{vol:0.78,rev:0.06,layers:[
    {wave:'sawtooth',f0:340,f1:300,drop:0.5,dur:0.5,att:0.12,vol:0.25,bp:700,q:6,trem:[22,0.8]}]},
  // a gust through leaves: a short rush of bright noise
  amb_leaves:{vol:0.056,rev:0.05,layers:[
    {wave:'noise',hp:1500,bp:3000,bp1:2200,fdur:1.2,q:0.7,dur:1.2,att:0.4,vol:0.4,trem:[14,0.5]}]},
};

// Town 1 and Wolfwood (helper draft, Dec 11)
// Outdoor ambience drafts: Town 1 (cozy square at dusk) and Wolfwood (old forest going sick, dusk hush).
// Loaded after js/data/ambience.js; same formats (beds: js/ambience.js ambBedBuild, spots: js/audio.js sfxLayer).
Object.assign(AMB_BEDS,{
  // Town 1: the hearth's warm low breath, flickering at random, plus a faint airy hush of the square
  bed_tw_hearth:{layers:[
    {wave:'noise',hp:260,lp:750,vol:0.02,gust:[0.45,1,0.3]},
    {wave:'noise',bp:1400,q:1.2,vol:0.004,gust:[0.1,1,0.2]},
    {wave:'noise',bp:500,q:0.8,vol:0.008,gust:[0.4,1,3],sweep:[400,650,4]}]},
  // Wolfwood: wind high in tall firs, darker and slower than the open road, with a thin needle hiss on top
  bed_ww_firs:{layers:[
    {wave:'noise',bp:420,q:1,vol:0.032,gust:[0.15,1,4.5],sweep:[300,620,6]},
    {wave:'noise',hp:1600,lp:3200,vol:0.0027,gust:[0.1,1,4]}]},
});
Object.assign(AMB_SOUNDS,{
  // a horse in the stable snorts: a breathy blow through flapping lips, sinking at the end
  amb_tw_horse:{vol:0.5,rev:0.1,layers:[
    {wave:'noise',bp:900,bp1:450,fdur:0.5,q:1.8,dur:0.5,att:0.03,vol:0.5,trem:[24,0.85]},
    {wave:'noise',bp:1500,bp1:950,fdur:0.4,q:1,dur:0.35,att:0.02,vol:0.12}]},
  // a smith's hammer on an anvil, far off: a short ringing clink (comes two or three at a time)
  amb_tw_anvil:{vol:0.1692,rev:0.2,layers:[
    {wave:'impulse',fix:0.42,hit:0.003,ring:0.15,modes:[[1180,40,0.35,0.5],[2210,50,0.22,0.3],[2890,60,0.12,0.15]]},
    {wave:'noise',bp:700,q:1.5,dur:0.04,att:0.002,vol:0.2}]},
  // a wooden door opening slowly: a rising creak on the hinge, then a soft knock as it settles
  amb_tw_door:{vol:0.6,rev:0.08,layers:[
    {wave:'sawtooth',f0:250,f1:330,drop:0.6,dur:0.55,att:0.1,vol:0.22,bp:950,q:7,trem:[34,0.75],vib:[5,30]},
    {wave:'impulse',fix:0.61,hit:0.004,at:0.68,modes:[[480,6,0.08,0.6],[850,8,0.05,0.3]]}]},
  // a dog barking far off: a short rough "wuf"
  amb_tw_dog:{vol:0.182,rev:0.15,layers:[
    {wave:'triangle',f0:520,f1:360,drop:0.11,dur:0.12,att:0.008,vol:0.45,vib:[25,40]},
    {wave:'noise',bp:850,q:2,dur:0.11,att:0.006,vol:0.35}]},
  // the well: a chain rattling over the winch, then the bucket knocking the stone
  amb_tw_well:{vol:0.32,rev:0.1,layers:[
    {wave:'impulse',fix:0.11,hit:0.002,at:0.00,modes:[[1900,14,0.04,0.3],[2700,16,0.03,0.2]]},
    {wave:'impulse',fix:0.23,hit:0.002,at:0.07,modes:[[2050,14,0.04,0.25],[2600,16,0.03,0.2]]},
    {wave:'impulse',fix:0.37,hit:0.002,at:0.12,modes:[[1800,14,0.04,0.3],[2800,16,0.03,0.2]]},
    {wave:'impulse',fix:0.48,hit:0.002,at:0.21,modes:[[1950,14,0.04,0.25],[2650,16,0.03,0.2]]},
    {wave:'impulse',fix:0.53,hit:0.002,at:0.27,modes:[[2100,14,0.04,0.2],[2750,16,0.03,0.15]]},
    {wave:'impulse',fix:0.71,hit:0.004,at:0.5,modes:[[520,7,0.1,0.6],[880,8,0.06,0.3]]}]},
  // Wolfwood -----------------------------------------------------------------------------------------------
  // an owl: "hoo ... hoo-hoo-hoooo", soft and breathy
  amb_ww_owl:{vol:0.058,rev:0.2,layers:[
    {wave:'sine',f0:470,f1:440,drop:0.25,dur:0.25,att:0.04,vol:0.5,vib:[6,15]},
    {wave:'sine',f0:450,f1:430,drop:0.12,dur:0.12,att:0.03,vol:0.35,at:0.55},
    {wave:'sine',f0:450,f1:430,drop:0.12,dur:0.12,att:0.03,vol:0.35,at:0.75},
    {wave:'sine',f0:460,f1:410,drop:0.55,dur:0.5,att:0.06,vol:0.45,at:0.95,vib:[5,20]},
    {wave:'noise',bp:460,q:6,dur:0.25,att:0.04,vol:0.25},
    {wave:'noise',bp:450,q:6,dur:0.5,att:0.06,vol:0.2,at:0.95}]},
  // a wolf howling far away: one long soft rise, a held note and a slow fall, with lots of echo
  amb_ww_howl:{vol:0.078,rev:0.4,echo:[0.33,0.3,0.25],layers:[
    {wave:'triangle',f0:420,f1:610,drop:0.5,dur:0.45,att:0.4,vol:0.4,vib:[5,15]},
    {wave:'triangle',f0:610,f1:650,drop:0.6,dur:0.65,att:0.3,vol:0.4,at:0.45,vib:[5,22]},
    {wave:'triangle',f0:650,f1:470,drop:0.9,dur:0.8,att:0.25,vol:0.38,at:1.0,vib:[5,25]},
    {wave:'noise',bp:1300,q:4,dur:1.2,att:0.6,vol:0.08}]},
  // a big branch creaking in the wind: a slow, low stick-slip groan
  amb_ww_branch:{vol:0.45,rev:0.1,layers:[
    {wave:'sawtooth',f0:185,f1:170,drop:1,dur:0.9,att:0.3,vol:0.25,bp:370,q:9,trem:[11,0.9],vib:[3,20]}]},
  // a twig snapping underfoot somewhere: a dry crack and a small splinter
  amb_ww_twig:{vol:0.621,rev:0.08,layers:[
    {wave:'impulse',fix:0.29,hit:0.002,modes:[[1650,9,0.03,0.5],[950,7,0.04,0.35]]},
    {wave:'impulse',fix:0.66,hit:0.002,at:0.035,modes:[[2200,10,0.02,0.3],[1250,8,0.03,0.25]]},
    {wave:'noise',hp:700,bp:1800,q:1.2,dur:0.04,att:0.002,vol:0.15}]},
  // a woodpecker drumming far off: a fast roll of hollow knocks that slows and fades
  amb_ww_peck:{vol:0.42,rev:0.15,layers:Array.from({length:12},(_, i)=>(
    {wave:'impulse',fix:0.05+i*0.07,hit:0.002,at:i*0.055+i*i*0.0012,modes:[[760,12,0.03,0.6*(1-i*0.055)],[1350,14,0.02,0.3*(1-i*0.055)]]}))},
  // a raven, deep and gravelly: a low hollow "kraak"
  amb_ww_raven:{vol:0.52,rev:0.18,layers:[
    {wave:'sawtooth',f0:330,f1:280,drop:0.3,dur:0.3,att:0.025,vol:0.3,bp:800,q:3,trem:[55,0.7],drive:2},
    {wave:'noise',bp:900,q:2.5,dur:0.28,att:0.02,vol:0.2,trem:[55,0.8]}]},
});

// Sunken Graveyard and Ruined Chapel (helper draft, Dec 11)
// Ambience for the Sunken Graveyard (surface) and the Ruined Chapel grounds. Loaded after js/data/ambience.js.
Object.assign(AMB_BEDS,{
  // graveyard: a cold low wind that rises and falls slowly, with a faint hollow moan riding on it
  bed_gy_wind:{layers:[
    {wave:'noise',bp:420,q:0.9,vol:0.022,gust:[0.3,1,4],sweep:[300,600,5]},
    {wave:'noise',bp:520,q:7,vol:0.012,gust:[0.05,1,6],sweep:[440,600,6]},
    {wave:'noise',hp:1800,lp:3200,vol:0.0015,gust:[0.2,1,3]}]},
  // chapel: wind across the broken roof: airier than the road, plus a slow hollow "whoo" through the empty cloister
  bed_ch_wind:{layers:[
    {wave:'noise',bp:750,q:0.8,vol:0.016,gust:[0.25,1,3],sweep:[500,1100,3.5]},
    {wave:'noise',bp:360,q:6,vol:0.014,gust:[0.05,1,5],sweep:[320,420,5]},
    {wave:'noise',hp:2200,lp:4000,vol:0.0018,gust:[0.2,1,2.5]}]},
});
Object.assign(AMB_SOUNDS,{
  // ---- Sunken Graveyard
  // a drip into the sunken pool: a quick rising "plip" with a short wet ring
  amb_gy_drip:{vol:0.189,rev:0.2,layers:[
    {wave:'sine',f0:850,f1:1700,drop:0.035,dur:0.06,att:0.003,vol:0.5},
    {wave:'impulse',fix:0.3,hit:0.002,at:0.004,modes:[[1450,40,0.12,0.05],[2100,40,0.06,0.02]]}]},
  // water lapping at the sunken stones: two soft low washes, the second smaller
  amb_gy_lap:{vol:0.33,rev:0.08,layers:[
    {wave:'noise',bp:450,bp1:850,fdur:0.4,q:1.3,att:0.18,dur:0.45,vol:0.5,trem:[7,0.4]},
    {wave:'noise',bp:550,bp1:380,fdur:0.4,q:1.3,att:0.15,dur:0.4,vol:0.3,at:0.55,trem:[6,0.4]}]},
  // a raven: a low hoarse "gronk", deeper and rounder than the road's crow
  amb_gy_raven:{vol:0.8,rev:0.18,layers:[
    {wave:'sawtooth',f0:340,f1:290,drop:0.18,dur:0.2,att:0.025,vol:0.3,bp:800,q:3,trem:[26,0.55],drive:1.6,vib:[6,20]},
    {wave:'noise',bp:900,q:2.5,dur:0.18,att:0.025,vol:0.18}]},
  // the iron gate swinging: a thin rising metal squeal (stick-slip), then a soft iron knock as it settles
  amb_gy_gate:{vol:1.4,rev:0.12,layers:[
    {wave:'triangle',f0:560,f1:690,drop:0.8,dur:0.8,att:0.2,vol:0.25,bp:1150,q:7,trem:[17,0.8],vib:[4,25]},
    {wave:'impulse',fix:0.2,hit:0.004,at:0.95,modes:[[410,25,0.35,0.05],[830,35,0.3,0.06],[1370,40,0.2,0.04],[2050,40,0.12,0.02]]}]},
  // the chapel bell, far off over the marsh: a single low, dull toll (bell partials, no bright top), long fade
  amb_gy_bell:{vol:0.1638,rev:0.35,layers:[
    {wave:'noise',lp:700,att:0.01,dur:0.05,vol:0.06},
    {wave:'impulse',fix:0.41,hit:0.003,ring:0.5,lp:1400,modes:[[196,40,3,0.05],[392,70,2.6,0.12],[394,70,2.6,0.08],[467,70,2,0.1],[588,70,1.6,0.05],[784,80,2.2,0.09],[1040,80,0.9,0.03]]}]},
  // soil shifting on a grave: a dry crumbly trickle, small clods ticking
  amb_gy_soil:{vol:0.33,rev:0.05,layers:[
    {wave:'noise',bp:700,bp1:450,fdur:0.7,q:1,att:0.08,dur:0.7,vol:0.4,trem:[23,0.8]},
    {wave:'impulse',fix:0.6,hit:0.002,at:0.2,modes:[[900,8,0.03,0.1]]},
    {wave:'impulse',fix:0.7,hit:0.002,at:0.42,modes:[[1100,8,0.03,0.08]]}]},
  // ---- Ruined Chapel
  // embers in the ash circle: a few soft crackles over a faint low flame breath
  amb_ch_ember:{vol:1.3,rev:0.04,layers:[
    {wave:'noise',bp:600,q:1.2,att:0.05,dur:0.35,vol:0.15,trem:[9,0.6]},
    {wave:'impulse',fix:0.100,hit:0.0015,at:0.02,modes:[[2300,6,0.015,0.4],[3400,8,0.008,0.15]]},
    {wave:'impulse',fix:0.137,hit:0.0015,at:0.11,modes:[[1900,5,0.012,0.3]]},
    {wave:'impulse',fix:0.170,hit:0.0015,at:0.24,modes:[[2600,6,0.01,0.25]]}]},
  // a fish rising in the pond: a small hollow "bloop" and a little splash
  amb_ch_plop:{vol:0.172,rev:0.1,layers:[
    {wave:'sine',f0:320,f1:900,drop:0.05,dur:0.08,att:0.004,vol:0.5},
    {wave:'noise',bp:1400,bp1:900,fdur:0.15,q:1.2,att:0.005,dur:0.15,vol:0.2,at:0.02}]},
  // a garden bird: a soft rising-falling warble of four notes
  amb_ch_finch:{vol:0.064,rev:0.08,layers:[
    {wave:'sine',f0:1900,f1:2300,drop:0.05,dur:0.06,att:0.006,vol:0.45,vib:[25,40]},
    {wave:'sine',f0:2200,f1:2000,drop:0.05,dur:0.06,att:0.006,vol:0.4,at:0.09,vib:[25,40]},
    {wave:'sine',f0:2000,f1:2400,drop:0.05,dur:0.06,att:0.006,vol:0.4,at:0.18,vib:[25,40]},
    {wave:'sine',f0:2300,f1:1700,drop:0.1,dur:0.1,att:0.006,vol:0.45,at:0.27,vib:[25,40]}]},
  // the cult, far away: a low wordless "ooo" in two voices a fifth apart, swelling in and out
  amb_ch_chant:{vol:0.06,rev:0.3,layers:[
    {wave:'triangle',f0:330,att:0.8,dur:1.4,vol:0.2,lp:700,vib:[5,10]},
    {wave:'triangle',f0:494,att:0.9,dur:1.3,vol:0.13,lp:1000,vib:[4.5,12],detune:6},
    {wave:'noise',bp:600,q:4,att:0.8,dur:1.3,vol:0.08}]},
});

// Underground: Rat Tunnel, crypt, Dungeon 1 floors 1 and 2 (helper draft, Dec 11)
// Underground ambience (draft, Sound chat helper): Rat Tunnel, Crypt, Dungeon 1 floor 1 and floor 2.
// Quieter and sparser than outside, with silence between sounds; stone rooms get echo (echo [delay s, feedback, wet]).
// Clicks and knocks use fix (the same fixed noise strike every play) so their level never jumps; pitch and timing vary.
Object.assign(AMB_BEDS,{
  // Rat Tunnel: damp, close earth air; a soft dull rush that breathes slowly, with a faint wetter hiss on top
  bed_ug_damp:{layers:[
    {wave:'noise',bp:380,q:1.4,vol:0.037,gust:[0.4,1,5],sweep:[300,520,6]},
    {wave:'noise',bp:1100,q:0.8,vol:0.006,gust:[0.2,1,4]}]},
  // Crypt: almost nothing; still cold air in stone, a thin hollow band that drifts very slowly
  bed_ug_crypt:{layers:[
    {wave:'noise',bp:520,q:2.5,vol:0.046,gust:[0.3,1,7],sweep:[420,680,8]},
    {wave:'noise',hp:1600,lp:2600,vol:0.0025,gust:[0.2,1,6]}]},
  // Dungeon 1 floor 1: a damp vault hum (a soft tone around 310 Hz under hollow air) and far water moving
  bed_ug_vault:{layers:[
    {wave:'sine',f0:311,vol:0.0033,gust:[0.4,1,6]},
    {wave:'noise',bp:450,q:2,vol:0.021,gust:[0.4,1,6],sweep:[380,560,7]},
    {wave:'noise',bp:800,q:1.2,vol:0.005,gust:[0.1,1,2.5],sweep:[650,1000,3]}]},
  // Dungeon 1 floor 2: heat and ritual; a low two-note hum (a fifth, 330 + 495 Hz) that swells and sinks, and warm
  // moving air from the pit
  bed_ug_forge:{layers:[
    {wave:'sine',f0:330,vol:0.004,gust:[0.15,1,5]},
    {wave:'sine',f0:495,detune:4,vol:0.0024,gust:[0.1,1,6]},
    {wave:'noise',bp:600,q:1.2,vol:0.016,gust:[0.4,1,4],sweep:[480,800,5]}]},
});
Object.assign(AMB_SOUNDS,{
  // ---- Rat Tunnel ----
  // a muddy drip: a dull, low "plop" into wet earth, little ring, almost no echo (the earth soaks it up)
  amb_rt_drip:{vol:0.15,rev:0.06,layers:[
    {wave:'sine',f0:520,f1:950,drop:0.03,dur:0.07,att:0.003,vol:0.5,lp:1400},
    {wave:'noise',bp:650,q:2,dur:0.04,att:0.004,vol:0.25,at:0.015}]},
  // earth trickling: a short fall of loose soil, a grainy patter that fades
  amb_rt_trickle:{vol:0.36,rev:0.05,layers:[
    {wave:'noise',bp:1100,bp1:700,fdur:1,q:1.2,lp:2600,dur:0.9,att:0.12,vol:0.3,trem:[19,0.9]},
    {wave:'impulse',fix:0.31,hit:0.002,at:0.05,modes:[[900,6,0.02,0.4]]},
    {wave:'impulse',fix:0.31,hit:0.002,at:0.17,p:1.2,modes:[[900,6,0.02,0.3]]},
    {wave:'impulse',fix:0.31,hit:0.002,at:0.42,p:0.85,modes:[[900,6,0.02,0.25]]}]},
  // tiny claws skittering past behind the wall: a quick irregular patter of soft ticks, no voice
  amb_rt_scurry:{vol:0.7,rev:0.08,layers:[
    {wave:'impulse',fix:0.31,hit:0.001,lp:2600,modes:[[1700,6,0.012,0.35]]},
    {wave:'impulse',fix:0.31,hit:0.001,at:0.045,p:1.1,lp:2600,modes:[[1700,6,0.012,0.3]]},
    {wave:'impulse',fix:0.31,hit:0.001,at:0.08,p:0.95,lp:2600,modes:[[1700,6,0.012,0.35]]},
    {wave:'impulse',fix:0.31,hit:0.001,at:0.13,p:1.05,lp:2600,modes:[[1700,6,0.012,0.3]]},
    {wave:'impulse',fix:0.31,hit:0.001,at:0.16,p:0.9,lp:2600,modes:[[1700,6,0.012,0.3]]},
    {wave:'impulse',fix:0.31,hit:0.001,at:0.22,p:1.15,lp:2600,modes:[[1700,6,0.012,0.25]]},
    {wave:'impulse',fix:0.31,hit:0.001,at:0.25,p:1,lp:2600,modes:[[1700,6,0.012,0.25]]},
    {wave:'impulse',fix:0.31,hit:0.001,at:0.31,p:0.92,lp:2600,modes:[[1700,6,0.012,0.2]]},
    {wave:'noise',bp:1500,q:1.5,dur:0.3,att:0.05,vol:0.08}]},
  // a far-off squeak deep in the burrows: one tiny soft "eep", pure and short (the rat's notice is two harsh squeaks)
  amb_rt_squeak:{vol:0.09,rev:0.3,layers:[
    {wave:'sine',f0:1900,f1:2300,drop:0.04,dur:0.05,att:0.008,vol:0.4,vib:[30,40],lp:2400}]},
  // a clod of earth drops: a soft dull thump, then a few crumbs
  amb_rt_clod:{vol:1.1,rev:0.06,layers:[
    {wave:'noise',bp:420,q:1.2,dur:0.1,att:0.004,vol:0.4},
    {wave:'impulse',fix:0.31,hit:0.002,at:0.09,modes:[[750,5,0.025,0.25]]},
    {wave:'impulse',fix:0.31,hit:0.002,at:0.16,p:1.3,modes:[[750,5,0.02,0.18]]}]},

  // bones settling somewhere off: a few hollow, dull knocks, slow and uneven (the skeleton's rattle is fast, bright clicks)
  amb_cy_bones:{vol:0.56,rev:0.15,layers:[
    {wave:'impulse',fix:0.31,hit:0.003,lp:1800,modes:[[720,8,0.05,0.4],[1200,10,0.04,0.25]]},
    {wave:'impulse',fix:0.31,hit:0.003,at:0.21,p:1.12,lp:1800,modes:[[620,8,0.05,0.35],[1050,10,0.04,0.2]]},
    {wave:'impulse',fix:0.31,hit:0.003,at:0.33,p:0.9,lp:1800,modes:[[620,8,0.05,0.3],[1050,10,0.04,0.2]]},
    {wave:'impulse',fix:0.31,hit:0.003,at:0.62,p:1.05,lp:1800,modes:[[620,8,0.04,0.2],[1050,10,0.03,0.12]]}]},
  // a cold draught moaning through a passage: a narrow band of air rising and falling, slow in and out
  amb_cy_draught:{vol:0.4,rev:0.2,layers:[
    {wave:'noise',bp:440,bp1:620,fdur:2.2,q:7,dur:1.6,att:0.9,vol:0.5},
    {wave:'noise',bp:880,bp1:1150,fdur:2.2,q:5,dur:1.4,att:1,vol:0.12}]},
  // a stone lid or block shifting: a short rough grind
  amb_cy_grind:{vol:0.8,rev:0.15,echo:[0.23,0.25,0.25],layers:[
    {wave:'noise',bp:330,q:3,dur:0.7,att:0.15,vol:0.4,trem:[16,0.8]},
    {wave:'noise',bp:700,q:2,dur:0.6,att:0.15,vol:0.15,trem:[23,0.7]}]},
  // a pebble falls and bounces on stone, the bounces quickening (lively take only)
  amb_cy_pebble:{vol:1,rev:0.2,echo:[0.19,0.3,0.3],layers:[
    {wave:'impulse',fix:0.31,hit:0.001,modes:[[1350,14,0.03,0.4],[2150,16,0.02,0.2]]},
    {wave:'impulse',fix:0.31,hit:0.001,at:0.16,p:1.04,modes:[[1350,14,0.03,0.3],[2150,16,0.02,0.15]]},
    {wave:'impulse',fix:0.31,hit:0.001,at:0.27,p:1.08,modes:[[1350,14,0.025,0.22],[2150,16,0.02,0.1]]},
    {wave:'impulse',fix:0.31,hit:0.001,at:0.34,p:1.1,modes:[[1350,14,0.02,0.15]]},
    {wave:'impulse',fix:0.31,hit:0.001,at:0.385,p:1.12,modes:[[1350,14,0.02,0.1]]}]},

  // water lapping against stone: two soft wet swells
  amb_d1_lap:{vol:0.4,rev:0.2,layers:[
    {wave:'noise',bp:550,bp1:900,fdur:0.4,q:1.5,dur:0.35,att:0.15,vol:0.4},
    {wave:'noise',bp:480,bp1:750,fdur:0.4,q:1.5,dur:0.3,att:0.15,vol:0.3,at:0.55}]},
  // a hanging chain stirs: a few small iron clinks
  amb_d1_chain:{vol:0.7,rev:0.2,echo:[0.25,0.25,0.25],layers:[
    {wave:'impulse',fix:0.31,hit:0.001,modes:[[1750,25,0.07,0.3],[2650,28,0.05,0.18]]},
    {wave:'impulse',fix:0.31,hit:0.001,at:0.11,p:1.06,modes:[[1750,25,0.06,0.25],[2650,28,0.04,0.15]]},
    {wave:'impulse',fix:0.31,hit:0.001,at:0.19,p:0.95,modes:[[1750,25,0.06,0.25],[2650,28,0.04,0.12]]},
    {wave:'noise',bp:2000,q:2,dur:0.25,att:0.02,vol:0.04}]},
  // a bell far above, heard through stone: one soft muffled toll that rings out
  amb_d1_bell:{vol:0.21,rev:0.35,layers:[
    {wave:'impulse',fix:0.31,hit:0.004,ring:0.25,lp:1400,modes:[[523,40,2.6,0.12],[527,40,2.6,0.1],[622,40,1.6,0.06],[784,40,1.3,0.05],[1046,40,1,0.04]]}]},
  // a distant wordless chant: two low voices humming a fifth, an "ooh" vowel, fading in and out (rare)
  amb_d1_chant:{vol:0.08,rev:0.5,layers:[
    {wave:'sawtooth',f0:294,dur:1.8,att:1,vol:0.3,bp:600,q:5,lp:900,vib:[5,12]},
    {wave:'sawtooth',f0:441,detune:-5,dur:1.6,att:1.1,vol:0.2,bp:700,q:5,lp:900,vib:[4.5,12],at:0.3},
    {wave:'noise',bp:700,q:3,dur:1.6,att:1,vol:0.06}]},

  // ---- Dungeon 1, floor 2 ----
  // hot metal ticking as it cools: a tiny bright tick
  amb_d2_tick:{vol:1.3,rev:0.1,layers:[
    {wave:'impulse',fix:0.31,hit:0.001,ring:0.04,modes:[[2300,20,0.06,0.3],[1450,18,0.08,0.25]]}]},
  // a hammer on an anvil far off: a ringing clang with a dull thump under it, echoing
  amb_d2_hammer:{vol:0.78,rev:0.25,echo:[0.31,0.3,0.3],layers:[
    {wave:'noise',bp:400,q:1.5,dur:0.06,att:0.002,vol:0.3},
    {wave:'impulse',fix:0.31,hit:0.002,ring:0.08,modes:[[880,15,0.25,0.15],[1940,25,0.35,0.12],[2710,30,0.25,0.08]]}]},
  // the ember pit crackles: a few small uneven pops over a soft warm hiss
  amb_d2_ember:{vol:0.56,rev:0.08,layers:[
    {wave:'noise',bp:1300,q:0.9,lp:2500,dur:0.7,att:0.25,vol:0.08},
    {wave:'impulse',fix:0.31,hit:0.001,at:0.1,modes:[[950,8,0.015,0.35]]},
    {wave:'impulse',fix:0.31,hit:0.001,at:0.23,p:1.4,modes:[[950,8,0.012,0.25]]},
    {wave:'impulse',fix:0.31,hit:0.001,at:0.28,p:0.8,modes:[[950,8,0.015,0.3]]},
    {wave:'impulse',fix:0.31,hit:0.001,at:0.52,p:1.2,modes:[[950,8,0.012,0.2]]}]},
  // a long hiss from the pit (water hitting hot stone): a soft breath that sinks lower as it dies
  amb_d2_hiss:{vol:0.12,rev:0.12,layers:[
    {wave:'noise',bp:1600,bp1:900,fdur:1.4,q:1,lp:2500,dur:1.1,att:0.25,vol:0.4}]},
  // airy whispers far off: breathy vowels shifting, no words, two voices overlapping (the wisps flare up, these drift)
  amb_d2_whisper:{vol:0.6,rev:0.4,layers:[
    {wave:'noise',bp:750,bp1:1150,fdur:1.2,q:6,dur:0.9,att:0.4,vol:0.4,trem:[6,0.6]},
    {wave:'noise',bp:1050,bp1:700,fdur:1,q:6,dur:0.8,att:0.35,vol:0.3,trem:[7.5,0.6],at:0.6}]},
  // the ritual hum swells: three voices on a chord rising up out of the bed and sinking back (lively take only)
  amb_d2_swell:{vol:0.02,rev:0.4,layers:[
    {wave:'sine',f0:330,dur:2,att:1.5,vol:0.4,vib:[4,10]},
    {wave:'sine',f0:495,dur:1.9,att:1.6,vol:0.3,vib:[4.4,10]},
    {wave:'triangle',f0:660,dur:1.8,att:1.7,vol:0.15,vib:[3.7,10],lp:900}]},
});

// Critter and zone sounds (helper, Dec 13): crow take-off, frog, rabbit, deer, bat, the dog; creek, pool, fire, brazier loops.
// Sound zones and critter reactions (helper draft, Dec 13): loops that fade in near water and fire, and one-shots
// played where a critter reacts (crows taking off, a frog, a rabbit bolting, a deer, a bat, the town dog).
// Loaded after js/data/ambience.js; same formats (beds: js/ambience.js ambBedBuild, spots: js/audio.js sfxLayer).
// Bed levels are for standing right next to the source (the engine fades them with distance): about -50 to -47 LUFS.
Object.assign(AMB_BEDS,{
  // a small creek over stones: a steady water rush that flutters fast (babble), two narrow "bubbling" bands that hop
  // around quickly (the gurgle that tells water from wind), and a slow swell underneath
  bed_creek:{layers:[
    {wave:'noise',bp:1300,q:0.6,vol:0.03,gust:[0.45,1,0.12]},
    {wave:'noise',bp:1000,q:5,vol:0.03,gust:[0.1,1,0.09],sweep:[600,2000,0.07]},
    {wave:'noise',bp:1600,q:6,vol:0.021,gust:[0.1,1,0.11],sweep:[900,2600,0.06]},
    {wave:'noise',hp:300,lp:900,vol:0.018,gust:[0.4,1,3]}]},
  // still water lapping at an edge: soft dull swells every second or so, a slow low gurgle, no rush
  bed_pool:{layers:[
    {wave:'noise',hp:250,lp:750,vol:0.085,gust:[0.1,1,1.1],sweep:[500,900,1.4]},
    {wave:'noise',bp:600,q:4,vol:0.055,gust:[0,1,0.5],sweep:[380,950,0.35]}]},
});
Object.assign(AMB_SOUNDS,{
  // a crow taking off right nearby: a rough nasal "caah" (buzzy throat through two nasal formants, slightly falling);
  // soft attack so several overlapping crows blend into a flock
  crit_caw:{vol:0.34,rev:0.08,layers:[
    {wave:'sawtooth',f0:720,f1:560,drop:0.25,dur:0.24,att:0.025,vol:0.3,bp:1150,q:2.5,trem:[42,0.55],drive:2,vib:[6,25]},
    {wave:'sawtooth',f0:722,f1:562,drop:0.25,dur:0.2,att:0.03,vol:0.12,bp:2300,q:3},
    {wave:'noise',bp:1400,q:1.8,dur:0.2,att:0.03,vol:0.2}]},
  // a crow's wings beating as it lifts off: four soft feathery whooshes, each a little weaker
  crit_wings:{vol:0.36,rev:0.04,layers:[
    {wave:'noise',bp:750,bp1:460,fdur:0.08,q:0.9,dur:0.08,att:0.025,vol:0.5},
    {wave:'noise',bp:780,bp1:480,fdur:0.08,q:0.9,dur:0.08,att:0.025,vol:0.42,at:0.1},
    {wave:'noise',bp:820,bp1:500,fdur:0.08,q:0.9,dur:0.08,att:0.025,vol:0.32,at:0.2},
    {wave:'noise',bp:860,bp1:520,fdur:0.08,q:0.9,dur:0.08,att:0.025,vol:0.22,at:0.3}]},
  // a frog: a low creaky "rib-bit", a pulsing buzz through a throaty vowel band, the second pulse a bit higher
  crit_frog:{vol:0.5,rev:0.06,layers:[
    {wave:'sawtooth',f0:170,f1:155,drop:0.1,dur:0.1,att:0.015,vol:0.5,bp:550,q:4,trem:[65,0.9],drive:1.5},
    {wave:'sawtooth',f0:190,f1:165,drop:0.13,dur:0.13,att:0.015,vol:0.5,bp:750,q:4,trem:[70,0.9],drive:1.5,at:0.15}]},
  // a rabbit bolting through grass: a quick dry rustle, grainy, fading fast
  crit_rustle:{vol:0.28,rev:0.03,layers:[
    {wave:'noise',bp:1800,bp1:1300,fdur:0.25,q:0.8,lp:3000,dur:0.25,att:0.02,vol:0.5,trem:[32,0.7]},
    {wave:'noise',bp:1200,q:1,dur:0.15,att:0.01,vol:0.3,at:0.1,trem:[26,0.6]}]},
  // a deer bounding away: three soft hoof thumps on earth (a quick falling knock gives weight) with leaves rustling
  crit_deer:{vol:0.107,rev:0.05,layers:[
    {wave:'sine',f0:540,f1:286,drop:0.05,dur:0.08,att:0.004,vol:0.5},
    {wave:'noise',hp:300,lp:1200,dur:0.05,att:0.003,vol:0.3},
    {wave:'sine',f0:522,f1:275,drop:0.05,dur:0.08,att:0.004,vol:0.42,at:0.2},
    {wave:'noise',hp:300,lp:1200,dur:0.05,att:0.003,vol:0.25,at:0.2},
    {wave:'sine',f0:504,f1:264,drop:0.05,dur:0.08,att:0.004,vol:0.32,at:0.4},
    {wave:'noise',hp:300,lp:1200,dur:0.05,att:0.003,vol:0.2,at:0.4},
    {wave:'noise',bp:1700,q:0.7,dur:0.5,att:0.12,vol:0.12,trem:[20,0.6]}]},
  // the village dog barking close: one rough "ruff!" (a buzzy throat through a vowel band, a fast drop in pitch,
  // breathy noise on top, a quick attack)
  dog_bark:{vol:0.39,rev:0.06,layers:[
    {wave:'sawtooth',f0:330,f1:230,drop:0.14,dur:0.17,att:0.01,vol:0.4,bp:800,q:2,drive:2.5,trem:[50,0.5],vib:[8,30]},
    {wave:'sawtooth',f0:331,f1:231,drop:0.14,dur:0.13,att:0.01,vol:0.15,bp:1500,q:3},
    {wave:'noise',bp:1000,q:1.5,dur:0.12,att:0.008,vol:0.3}]},
  // the dog waking up: a short nasal huff through the nose, with a soft low "mrrf" under it
  dog_huff:{vol:0.44,rev:0.04,layers:[
    {wave:'noise',bp:950,bp1:560,fdur:0.25,q:2,dur:0.25,att:0.03,vol:0.5,trem:[28,0.6]},
    {wave:'triangle',f0:210,f1:170,drop:0.2,dur:0.2,att:0.04,vol:0.25,bp:600,q:3,trem:[30,0.6],at:0.05}]},
});
// Test areas for tools/amb_measure.py only (not real areas): every new spot, and each loop.

// Round 2 (owner's notes, Dec 13 night; helper): fire crackle and fire/brazier loops rebuilt (Farnell's fire: hiss +
// clustered tiny crackles + sap pops + lapping), bats squeakier, the chapel's fallen bell a dull cracked nod to the toll.
// Sound chat helper draft (Dec 13), round 5: owner's notes on the fire, the bats and the chapel's fallen bell.
// Loaded after js/data/ambience.js; same names, so these replace the old recipes.
Object.assign(AMB_BEDS,{
  // a campfire (after Farnell's fire: hiss + crackle + lapping): a warm low flame body that breathes, a low lapping
  // flutter, a soft airy hiss that swells and fades, and a fine crackle grain (a bright band whose level jumps at random
  // every few ms) so standing at a fire always sounds like fire, even between the bigger crackle runs
  bed_fire:{layers:[
    {wave:'noise',hp:180,lp:800,vol:0.05,gust:[0.45,1,0.5],sweep:[550,1000,0.8]},
    {wave:'noise',bp:380,q:1.2,vol:0.035,gust:[0.15,1,0.09]},
    {wave:'noise',hp:1100,lp:3800,vol:0.010,gust:[0.2,1,0.7]},
    {wave:'noise',bp:2300,q:1.3,vol:0.026,gust:[0,1,0.008],sweep:[1600,3200,0.05]}]},
  // a brazier indoors: the same fire, smaller (less low body, a bit higher) and about 4 dB quieter
  bed_brazier:{layers:[
    {wave:'noise',hp:300,lp:1100,vol:0.025,gust:[0.45,1,0.4],sweep:[800,1400,0.6]},
    {wave:'noise',bp:520,q:1.2,vol:0.015,gust:[0.15,1,0.08]},
    {wave:'noise',hp:1300,lp:4000,vol:0.0065,gust:[0.2,1,0.6]},
    {wave:'noise',bp:2600,q:1.3,vol:0.015,gust:[0,1,0.007],sweep:[1800,3500,0.05]}]},
});
Object.assign(AMB_SOUNDS,{
  // a stretch of campfire crackling (~1.7 s): two dozen tiny 1-7 ms ticks of bright noise in uneven little clusters,
  // most faint and a few sharp, two louder sap pops with a small woody knock, over a soft hiss that swells and fades
  // Dec 13 23:27 (owner): the hissy body layer under the pops read as a maraca shake; cut, only the crackle pops stay.
  amb_tw_crackle:{vol:0.6,rev:0.04,layers:[
    {wave:'impulse',hit:0.001,att:0.0005,bp:1999,q:0.9,vol:0.16,at:0.009},
    {wave:'impulse',hit:0.0021,att:0.0005,bp:2263,q:0.9,vol:0.12,at:0.018},
    {wave:'impulse',hit:0.0021,att:0.0005,bp:3343,q:0.9,vol:0.12,at:0.039},
    {wave:'impulse',hit:0.0013,att:0.0005,bp:2030,q:0.9,vol:0.12,at:0.064},
    {wave:'impulse',hit:0.003,att:0.0005,bp:2132,q:0.9,vol:0.87,at:0.078},
    {wave:'impulse',hit:0.0011,att:0.0005,bp:2335,q:0.9,vol:0.14,at:0.324},
    {wave:'impulse',hit:0.005,att:0.0005,bp:1482,q:0.9,vol:0.15,at:0.389},
    {wave:'impulse',hit:0.0034,att:0.0005,bp:2142,q:0.9,vol:0.29,at:0.398},
    {wave:'impulse',hit:0.0031,att:0.0005,bp:2449,q:0.9,vol:0.15,at:0.630},
    {wave:'impulse',hit:0.0048,att:0.0005,bp:2924,q:0.9,vol:0.14,at:0.630},
    {wave:'impulse',hit:0.003,att:0.0005,bp:1366,q:0.9,vol:0.13,at:0.653},
    {wave:'impulse',hit:0.0042,att:0.0005,bp:1684,q:0.9,vol:0.71,at:0.688},
    {wave:'impulse',hit:0.0011,att:0.0005,bp:1362,q:0.9,vol:0.95,at:0.708},
    {wave:'impulse',hit:0.0011,att:0.0005,bp:2975,q:0.9,vol:0.5,at:0.729},
    {wave:'impulse',hit:0.003,att:0.0005,bp:2628,q:0.9,vol:0.51,at:1.022},
    {wave:'impulse',hit:0.0039,att:0.0005,bp:1319,q:0.9,vol:0.15,at:1.053},
    {wave:'impulse',hit:0.001,att:0.0005,bp:3538,q:0.9,vol:0.38,at:1.314},
    {wave:'impulse',hit:0.0069,att:0.0005,bp:3479,q:0.9,vol:0.36,at:1.316},
    {wave:'impulse',hit:0.0019,att:0.0005,bp:2516,q:0.9,vol:0.14,at:1.331},
    {wave:'impulse',hit:0.0023,att:0.0005,bp:2410,q:0.9,vol:0.12,at:1.368},
    {wave:'impulse',hit:0.001,att:0.0005,bp:1443,q:0.9,vol:0.12,at:1.382},
    {wave:'impulse',hit:0.001,att:0.0005,bp:1304,q:0.9,vol:0.7,at:1.613},
    {wave:'impulse',hit:0.0057,att:0.0005,bp:2183,q:0.9,vol:0.27,at:1.625},
    {wave:'impulse',hit:0.0015,att:0.0005,bp:1333,q:0.9,vol:0.69,at:1.639},
    {wave:'impulse',hit:0.002,at:0.47,modes:[[950,5,0.035,0.5],[2100,7,0.022,0.35],[2900,8,0.012,0.15]]},
    {wave:'noise',bp:2200,q:0.9,att:0.0005,dur:0.012,vol:0.9,at:0.47},
    {wave:'impulse',fix:0.29,hit:0.002,at:1.18,modes:[[1150,5,0.03,0.4],[2500,7,0.018,0.3]]},
    {wave:'noise',bp:2500,q:0.9,att:0.0005,dur:0.01,vol:0.7,at:1.18}]},
  // the chapel's fallen bell, a faint nod to the graveyard's toll: the same kind of bell notes but lower, struck by a dull
  // clunk (it lies on the ground), muffled, and cracked: its notes come in close pairs that beat and buzz against each
  // other, and it dies away in about a second instead of ringing on
  amb_ch_bell:{vol:0.21,rev:0.25,layers:[
    {wave:'noise',lp:450,att:0.003,dur:0.06,vol:0.12},
    {wave:'impulse',hit:0.004,modes:[[240,4,0.07,0.5],[520,5,0.05,0.3]]},
    {wave:'impulse',fix:0.41,hit:0.003,ring:0.5,lp:900,modes:[[165,40,1.3,0.05],[327,60,1.0,0.1],[334,60,0.9,0.08],[392,60,0.8,0.08],[398,60,0.6,0.05],[496,60,0.6,0.04],[655,70,0.45,0.05],[668,70,0.35,0.03]]}]},
});
Object.assign(AMB_SOUNDS,{
  // a bat: a quick run of high squeaky chitters (each 15-35 ms, buzzy, its pitch flicking sharply down or up),
  // uneven gaps like "tsk-tsk-iii", with two tiny dry clicks
  crit_bat:{vol:0.2,rev:0.08,layers:[
    {wave:'sawtooth',f0:4200,f1:2900,drop:0.02,dur:0.022,att:0.002,vol:0.5,bp:3300,q:3},
    {wave:'sawtooth',f0:4000,f1:2800,drop:0.018,dur:0.02,att:0.002,vol:0.4,bp:3200,q:3,at:0.045},
    {wave:'impulse',hit:0.0015,att:0.0005,bp:4200,q:2,vol:0.5,at:0.075},
    {wave:'square',f0:2600,f1:3900,drop:0.03,dur:0.035,att:0.003,vol:0.35,bp:3400,q:3,vib:[60,60],at:0.11},
    {wave:'sawtooth',f0:4400,f1:3000,drop:0.015,dur:0.017,att:0.002,vol:0.45,bp:3500,q:3,at:0.2},
    {wave:'impulse',hit:0.0015,att:0.0005,bp:3800,q:2,vol:0.4,at:0.235},
    {wave:'sawtooth',f0:3900,f1:2700,drop:0.02,dur:0.022,att:0.002,vol:0.35,bp:3100,q:3,at:0.26}]},
});
// Test areas for tools/amb_measure.py only.

// Round 3 (owner's walk, Dec 13 night; helper): the banker's coin flip and catch; dungeon/crypt drips redone as low plops
// (the old rising plinks read as birds).
// Sound chat helper draft (Dec 13), round 6: the banker's coin (flick and catch) and the dungeon drips redone as water.
// Loaded after js/data/ambience.js; amb_d1_drip / amb_cy_drip keep their names, so these replace the old recipes.
Object.assign(AMB_SOUNDS,{
  // the banker flicks a coin up with his thumb: a faint nail flick, then a small coin's thin metal ring (three
  // inharmonic partials, ~2.7 / 4.1 / 5 kHz, like a small plate, not a bell), each fluttering at its own fast rate so
  // the ring shimmers like a coin turning over in the air; gone in about a quarter second
  coin_flip:{vol:0.098,rev:0.08,layers:[
    {wave:'noise',hp:2200,lp:6000,dur:0.008,att:0.001,vol:0.35},
    {wave:'sine',f0:2740,dur:0.26,att:0.002,vol:0.3,trem:[26,0.65],at:0.004},
    {wave:'sine',f0:4110,dur:0.2,att:0.002,vol:0.14,trem:[33,0.7],at:0.004},
    {wave:'sine',f0:4970,dur:0.13,att:0.002,vol:0.07,trem:[21,0.7],at:0.004}]},
  // he catches it in his palm: a soft dull slap of skin (low, muffled noise and a small thump) and the coin's clink
  // damped dead against the hand (the same coin pitch, but stopped after a few ms and darkened)
  coin_catch:{vol:0.6,rev:0.05,layers:[
    {wave:'noise',hp:280,bp:850,q:1.1,lp:1600,dur:0.05,att:0.002,vol:0.45},
    {wave:'sine',f0:240,f1:160,drop:0.04,dur:0.05,att:0.002,vol:0.1},
    {wave:'impulse',fix:0.31,hit:0.002,at:0.006,lp:3200,modes:[[2740,10,0.03,0.08],[4110,12,0.02,0.04]]}]},
  // Dungeon 1 (flooded): a drop falling into standing water. Owner: the old rising "plink" read as birds. Now: a tiny
  // tick of the drop meeting water, a round "blop" whose pitch FALLS (~620 → 430 Hz) with a damped water resonance
  // under it, a second smaller bubble a moment later (also falling), and a long stone-room echo. No upward sweep.
  amb_d1_drip:{vol:0.182,rev:0.35,echo:[0.23,0.3,0.28],layers:[
    {wave:'noise',bp:1400,q:1.5,dur:0.012,att:0.001,vol:0.15},
    {wave:'sine',f0:620,f1:430,drop:0.05,dur:0.06,att:0.003,vol:0.45,at:0.004},
    {wave:'impulse',fix:0.31,hit:0.002,at:0.004,lp:1500,modes:[[520,14,0.07,0.25]]},
    {wave:'sine',f0:780,f1:600,drop:0.03,dur:0.035,att:0.002,vol:0.14,at:0.06}]},
  // the crypt: a drop landing on wet stone, a short flat "tup" (a damped ~800 Hz knock with a little wet splash
  // noise) and a smaller dull blip that falls, then the crypt's tighter echo. No rising pitch, no ringing tone.
  amb_cy_drip:{vol:0.326,rev:0.3,echo:[0.17,0.3,0.3],layers:[
    {wave:'noise',bp:1700,q:1.2,dur:0.015,att:0.001,vol:0.2},
    {wave:'impulse',fix:0.31,hit:0.002,lp:1800,modes:[[820,12,0.045,0.3],[1240,14,0.03,0.12]]},
    {wave:'sine',f0:700,f1:540,drop:0.03,dur:0.04,att:0.002,vol:0.3,at:0.003}]}
});

// Dec 13 23:27 (owner's walk): small, light sounds with a source you can see.
Object.assign(AMB_SOUNDS,{
  // a light babbling brook: a handful of tiny water bubbles (quick rising blips), no hiss (the old laps read as whooshing)
  amb_brook:{vol:0.08,rev:0.12,layers:[
    {wave:'sine',f0:520,f1:980,drop:0.03,dur:0.045,att:0.002,vol:0.5},
    {wave:'sine',f0:700,f1:1250,drop:0.025,dur:0.04,att:0.002,vol:0.35,at:0.07},
    {wave:'sine',f0:430,f1:820,drop:0.035,dur:0.05,att:0.002,vol:0.45,at:0.16},
    {wave:'sine',f0:820,f1:1400,drop:0.02,dur:0.035,att:0.002,vol:0.25,at:0.21},
    {wave:'sine',f0:600,f1:1050,drop:0.03,dur:0.045,att:0.002,vol:0.3,at:0.3}]},
  // a frog landing in the water: one round "bloop" (a low blip gliding up) and a tiny drop
  crit_plop:{vol:0.3,rev:0.1,layers:[
    {wave:'sine',f0:260,f1:780,drop:0.05,dur:0.09,att:0.003,vol:0.6},
    {wave:'sine',f0:900,f1:1500,drop:0.02,dur:0.03,att:0.002,vol:0.2,at:0.09}]},
  // a cricket: three quick high pulses, soft (owner: background, never annoying, under the frogs)
  crit_cricket:{vol:0.05,rev:0.08,layers:[
    {wave:'sine',f0:4300,dur:0.035,att:0.004,vol:0.5},
    {wave:'sine',f0:4300,dur:0.035,att:0.004,vol:0.45,at:0.05},
    {wave:'sine',f0:4300,dur:0.035,att:0.004,vol:0.4,at:0.1}]},
  // moths round a lantern: a faint wing buzz that swells and fades
  crit_buzz:{vol:0.12,rev:0.04,layers:[
    {wave:'sawtooth',f0:185,f1:200,drop:0.6,dur:0.7,att:0.25,vol:0.4,bp:700,q:2,trem:[38,0.5]}]}
});

// Per area (owner, Dec 13: take C's level; nearby sounds come from things you can see). bed: the area's quiet layer
// (AMB_BEDS name), bedVol, spotVol. loops: zones that fade in near their source [{bed, at, range (tiles), vol}].
// spots: [{s: AMB_SOUNDS name, at: where from ('obj:a,b' map objects, 'tile:~F' map tiles, 'room' anywhere close,
// 'far' unplaced faint background), range: heard up to this many tiles from the source, every: [min, max] s (halved in
// the game: take C), vol/pitch: [min, max] random range, burst/burstGap: several plays in a row, first: wait before the
// first play, lively: 1 = only in take C (always on in the game)}]. The door, the well chain, the random crow, the
// graveyard gate and the horse/dog spot sounds were cut;
// Dec 13 round 2 cut: the signpost creak (sounded like an animal), the branch groan, soil shifting, ash-circle embers (owner: only what you can see; critters now make their own).
// Dec 14 (owner): every moth buzzes, faintly; cult whispers come from a real cultist near you, not from the air.
const MOTHS={s:'crit_buzz',at:'crit:moth',range:4,every:[2,5],pitch:[0.9,1.15],vol:[0.25,0.5]};
const WHISPER={s:'amb_d2_whisper',at:'mob:zealot,ashcaller,chanter,acolyte,mender,deacon,summoner',nearest:1,range:8,every:[25,50],pitch:[0.9,1.1],vol:[0.6,1]};
const AMBIENCE={
  // Dec 13 23:05 (owner): every sound comes from something on screen, louder the closer you are; fires and water sound
  // steadily as you walk up (the hums are gone, so their small sounds play often); at most ONE sound per area from off
  // screen ('far', or offscreen:1). Spots from mobs (at:'mob:type,...') come from the nearest live one.
  // Town 1: the campfire crackles all the time, louder as you walk up; birds in the trees.
  town1:{bed:'wind_open',bedVol:0.7,loops:[{bed:'bed_fire',at:'obj:campfire',range:6}],spots:[
    {s:'amb_tw_crackle',at:'obj:campfire',range:8,every:[0.35,1],vol:[0.35,0.9],pitch:[0.9,1.15]},
    {s:'amb_chirp',at:'tile:T',range:10,every:[8,16],pitch:[0.9,1.15],vol:[0.6,1],burst:[1,3],burstGap:[0.25,0.6]},
    MOTHS]},
  // Crossroads: the creek babbles as you walk up to it; the campfire crackles; birds and a woodpecker in the trees.
  crossroads:{bed:'wind_open',loops:[{bed:'bed_creek',at:'tile:~',range:7},{bed:'bed_fire',at:'obj:campfire',range:5}],spots:[
    {s:'amb_chirp',at:'tile:T',range:10,every:[6,14],pitch:[0.9,1.15],vol:[0.6,1],burst:[1,3],burstGap:[0.25,0.6]},
    {s:'amb_tw_crackle',at:'obj:campfire',range:8,every:[0.35,1],vol:[0.35,0.9],pitch:[0.9,1.15]},
    // Owner (Dec 14 17:02): the brook read as bubbling, so it's off; running water gets its own sound pass later (S15 in the
    // board's Sound list). Bubbles belong to the Marsh pond now, as marsh gas you can see pop (critter 'bubbles').
    MOTHS]}, // woodpecker cut (owner, Dec 14)
  // Wolfwood: owls, twigs, a woodpecker and a raven in the trees you can see; the campfire crackles; the wolf howl is
  // the one sound from off screen.
  wolfwood:{bed:'bed_ww_firs',loops:[{bed:'bed_fire',at:'obj:campfire',range:5}],spots:[
    // Dec 14 (owner): the owl only hoots where the owl is (its critter), no woodpecker or raven; birds tweet from the trees
    // (you don't need to see them); twigs snap and leaves rustle in the trees (the wolf eyes that didn't read are gone).
    {s:'amb_ww_howl',at:'far',every:[45,80],pitch:[0.95,1.05],first:15},
    {s:'amb_chirp',at:'tile:F,T',range:10,every:[10,20],pitch:[0.85,1.05],vol:[0.4,0.8],burst:[1,3],burstGap:[0.25,0.6]},
    {s:'amb_ww_twig',at:'tile:F,T',range:9,every:[18,40],pitch:[0.9,1.15]},
    {s:'tree_rustle',at:'tile:F,T',range:9,every:[8,18],pitch:[0.85,1.15],vol:[0.5,1]},
    {s:'amb_tw_crackle',at:'obj:campfire',range:8,every:[0.35,1],vol:[0.35,0.9],pitch:[0.9,1.15]},
    MOTHS]},
  // Sunken Graveyard: the pool drips and laps steadily as you get close; a raven in the dead oak; the bell tower's toll is
  // the one sound allowed from off screen (offscreen:1).
  graveyard:{bed:'bed_gy_wind',loops:[{bed:'bed_pool',at:'tile:~',range:6}],spots:[
    {s:'crit_cricket',at:'tile:~',range:7,every:[1.5,4],pitch:[0.95,1.08],vol:[0.5,1],burst:[2,4],burstGap:[0.3,0.45]},
    {s:'amb_gy_lap',at:'tile:~',range:7,every:[2,5],pitch:[0.9,1.1],vol:[0.6,1]},
    {s:'amb_gy_raven',at:'obj:dead_oak tile:t',range:14,every:[20,40],pitch:[0.92,1.06],burst:[1,2],burstGap:[0.5,0.9]},
    {s:'amb_gy_bell',at:'obj:bell_tower',range:45,offscreen:1,ref:4,roll:0.9,every:[45,80],pitch:[0.98,1.02],first:10,burst:[1,2],burstGap:[3.5,4.5]},
    MOTHS]},
  // Ruined Chapel: the book pyre crackles; the pond laps; birds in the trees; the fallen bell. Fish make their own splash.
  chapel:{bed:'bed_ch_wind',loops:[{bed:'bed_brazier',at:'obj:book_pyre',range:4},{bed:'bed_pool',at:'tile:~',range:4,vol:0.8}],spots:[
    {s:'amb_ch_finch',at:'tile:T,F',range:10,every:[9,16],pitch:[0.9,1.12],vol:[0.6,1]},
    {s:'amb_ch_bell',at:'obj:fallen_bell',range:12,every:[35,70],pitch:[0.97,1.03]}, // a faint ghostly hum (owner, Dec 14)
    {s:'amb_tw_crackle',at:'obj:book_pyre',range:6,every:[0.5,1.3],vol:[0.25,0.6],pitch:[1,1.25]},
    {s:'amb_gy_lap',at:'tile:~',range:5,every:[3,7],pitch:[1,1.2],vol:[0.4,0.8]},
    MOTHS]},
  // Rat Tunnel: drips, trickling earth, claws and clods close by; one tiny squeak from somewhere in the burrows.
  rat_tunnel:{bed:'bed_ug_damp',loops:[{bed:'bed_pool',at:'tile:~',range:5,vol:0.6}],spots:[
    // Dec 14 (owner): drips play as each drop you see lands, trickles and clods as dirt you see falls (js/world.js,
    // AMB_CRITTER drip_earth / dirt_*); claws skitter from a real rat near you.
    {s:'amb_rt_scurry',at:'mob:trat,brat,palerat,gnaw',nearest:1,range:9,every:[12,28],pitch:[0.9,1.1]},
    {s:'amb_rt_squeak',at:'far',every:[25,50],pitch:[0.9,1.15]}]},
  // Crypt (owner liked it): drips; bones rattle from the skeleton nearest you (mob:); bone bats chitter as they flit;
  // stone grinding on the sarcophagi; the braziers crackle.
  crypt:{bed:'bed_ug_crypt',loops:[{bed:'bed_brazier',at:'obj:brazier',range:4}],spots:[
    // drips cut (owner, Dec 14: there's no water in the crypt)
    {s:'amb_cy_bones',at:'mob:cskel,boss1',nearest:1,range:9,every:[6,14],pitch:[0.9,1.1]},
    {s:'crit_bat',at:'mob:kbat',nearest:1,range:8,every:[1.5,3.5],pitch:[0.9,1.15],vol:[0.5,1]},
    {s:'amb_tw_crackle',at:'obj:brazier',range:5,every:[0.6,1.5],vol:[0.25,0.5],pitch:[1.05,1.3]},
    {s:'amb_cy_pebble',at:'room',range:8,every:[25,45],pitch:[0.9,1.15]},
    MOTHS]},
  // Dungeon 1 floor 1: drips; the flooded chamber laps as you get close; braziers crackle; the muffled bell is the one
  // sound from off screen (the far chant was cut: only one).
  dungeon1:{bed:'bed_ug_vault',loops:[{bed:'bed_brazier',at:'obj:brazier',range:4},{bed:'bed_pool',at:'tile:z',range:6}],spots:[
    // drips play as each drop you see lands in the flood (owner, Dec 14; js/world.js, AMB_CRITTER drip_vault)
    {s:'amb_d1_lap',at:'tile:z',range:7,every:[3,7],pitch:[0.9,1.1],vol:[0.6,1]},
    {s:'amb_tw_crackle',at:'obj:brazier',range:5,every:[0.6,1.5],vol:[0.25,0.5],pitch:[1.05,1.3]},
    {s:'amb_d1_bell',at:'far',every:[45,80],pitch:[0.98,1.02],first:10},
    WHISPER,MOTHS]},
  // Dungeon 1 floor 2: metal cooling at the bell mold; the ember pit and braziers crackle and hiss steadily; whispers
  // close by; the ritual swell is the one sound from off screen.
  dungeon1_f2:{bed:'bed_ug_forge',loops:[{bed:'bed_fire',at:'tile:K',range:5,vol:0.8},{bed:'bed_brazier',at:'obj:brazier',range:4}],spots:[
    {s:'amb_d2_tick',at:'obj:bell_mold',range:6,every:[12,24],pitch:[0.85,1.15],vol:[0.5,1],burst:[1,3],burstGap:[0.4,1.5]},
    {s:'amb_d2_ember',at:'tile:K obj:brazier',range:7,every:[1,3],pitch:[0.9,1.1],vol:[0.5,1]},
    {s:'amb_d2_hiss',at:'tile:K',range:8,every:[25,45],pitch:[0.9,1.1]},
    WHISPER,MOTHS,
    {s:'amb_d2_swell',at:'far',every:[40,70],pitch:[1,1],first:10}]},
};
// Dec 13 23:27: crossroads water = brook bubbles; graveyard pond drips out, crickets in; crypt stone grind cut; the
// graveyard bell falls off more with distance (ref 4, roll 0.9): quiet far off, full beside the tower.
// Critters (called from js/world.js as they react). s: sounds played together, at: their offsets (s), p: chance each
// plays, delay: random wait (crows taking off together caw a moment apart), range: tiles, max per win s (a flock is
// capped so it never turns to noise), vol/pitch ranges.
// Marsh gas bubbles (owner, Dec 14 17:35: "make a variable for how often they come up"): one place to tune them.
// every: s between bubbles per source (3 sources in the Marsh pond); pair: chance a second one follows close by;
// near: bubbles only rise this close to you (px; the pop is heard to ~80), so every pop you see is one you hear;
// greet: as you walk up, the first `n` bubbles come quickly (one every `gap` s), then they taper to `every`.
const BUBBLES={every:[7,14],pair:0.2,near:72,greet:{n:2,gap:[0.5,1.4]}};
const AMB_CRITTER={
  bubble_pop:{s:['crit_bubble'],range:7,max:3,win:1,pitch:[0.8,1.25],vol:[0.6,1]}, // marsh gas bubble pops (owner, Dec 14 17:02)
  crow:{s:['crit_caw','crit_wings'],at:[0,0.05],p:[1,0.8],delay:[0,0.35],range:14,max:4,win:0.8,pitch:[0.92,1.08]},
  frog_plop:{s:['crit_plop'],range:9,pitch:[0.85,1.15],vol:[0.6,1]}, // the frog lands in the water (owner, Dec 13 23:27)
  frog:{s:['crit_frog'],range:9,max:2,win:1,pitch:[0.9,1.12],vol:[0.6,1]},
  rabbit:{s:['crit_rustle','amb_ww_twig'],at:[0,0.08],p:[1,0.5],range:10,pitch:[0.9,1.1]},
  // deer: no leaf rustle when she bolts (owner, Dec 14: it read as fire crackle); only her hooves (deer_hoof)
  deer_hoof:{s:['crit_hoof'],range:12,max:8,win:1,vol:[0.6,1],pitch:[0.9,1.1]},
  horse_clop:{s:['crit_clop'],range:10,max:8,win:1,vol:[0.5,0.9],pitch:[0.9,1.1]}, // a hoof down on the walk's frames
  drip_earth:{s:['amb_rt_drip'],range:9,max:3,vol:[0.6,1],pitch:[0.9,1.12]},   // a drop you saw fall lands (Rat Tunnel)
  drip_vault:{s:['amb_d1_drip'],range:10,max:3,vol:[0.6,1],pitch:[0.9,1.12]},  // ... into Dungeon 1's flood
  dirt_trickle:{s:['amb_rt_trickle'],range:9,vol:[0.6,1],pitch:[0.9,1.1]},     // dirt you saw falling off the wall lands
  dirt_clod:{s:['amb_rt_clod'],range:9,pitch:[0.9,1.1]},
  spark:{s:['spark_pop'],range:8,max:4,win:1,vol:[0.6,1],pitch:[0.9,1.15]},     // a campfire throws up sparks
  fish_swirl:{s:['fish_swirl'],range:7,max:2,pitch:[0.9,1.1]},                  // a cave fish darts
  splash:{s:['splash_in'],range:12,max:4,win:0.6,vol:[0.7,1],pitch:[0.9,1.1]},  // anyone stepping into water
  owl:{s:['amb_ww_owl'],range:16,pitch:[0.95,1.05]},
  horse:{s:['amb_tw_horse'],range:12,pitch:[0.88,1.12]},
  rabbit_hop:{s:['crit_rustle'],range:8,max:6,win:1,vol:[0.3,0.5],pitch:[1.05,1.3]}, // each hop as it darts off (owner, Dec 13)
  bat:{s:['crit_bat'],range:9,max:2,pitch:[0.9,1.15],vol:[0.5,1]},
  dog_bark:{s:['dog_bark'],range:16,max:3,win:1,pitch:[0.96,1.04]},
  dog_huff:{s:['dog_huff'],range:8,pitch:[0.95,1.05]},
  fish:{s:['amb_ch_plop'],range:10,pitch:[0.85,1.15]}, // a fish jumping in the chapel pond lands back in the water
};
// The game plays take C (owner, Dec 13): bed ×1.4, spots twice as often, the lively extras on.
// Dec 13 night (owner, playing): the always-on beds (wind/hum "whooshing and whirring") were annoying and repetitive, so
// they're off; scenery sounds play at the plain rate (not doubled): RuneScape-like flavour, not a wall of ambience.
// Dec 13 22:47 (owner): the water/fire zones still read as the same whoosh fading in out of nowhere, so zones are off
// too (loops:0) and the wind-like spots (leaf gusts, crypt draught) are cut: only small flavour sounds from things you see.
const AMB_GAME={bed:0,rate:1,lively:1,loops:0};
// Townsfolk sounds timed to their idle animation (owner: the anvil should ring when the smith's hammer lands; the banker's
// coin flip). at = ms into the townsperson's idle loop (TOWNSFOLK seq), heard up to range tiles away.
const AMB_FOLK={
  smith:[{at:1150,s:'amb_tw_anvil',range:14,vol:0.8},{at:1910,s:'amb_tw_anvil',range:14,vol:0.8}],
  bank:[{at:1080,s:'coin_flip',range:8},{at:1800,s:'coin_catch',range:8}],
  // the wizard's orb sends a spark up (owner, Dec 14: really faint); p = chance it plays on a loop, so it isn't a metronome
  wizard:[{at:0,s:'orb_twinkle',range:6,p:0.35}],
};

// Button names on the Sound showcase.
const AMB_LABEL={amb_chirp:'songbird',amb_crow:'crow',amb_creak:'signpost creak',amb_leaves:'gust in the leaves',
  amb_tw_crackle:'hearth crackle',amb_tw_anvil:'far anvil',amb_tw_dog:'dog barking',amb_tw_horse:'horse snort',
  amb_ww_owl:'owl',amb_ww_branch:'branch groan',amb_ww_twig:'twig snap',amb_ww_peck:'woodpecker',amb_ww_howl:'far wolf howl',amb_ww_raven:'raven',
  amb_gy_drip:'drip in the pool',amb_gy_lap:'water lapping',amb_gy_raven:'raven',amb_gy_gate:'iron gate',amb_gy_bell:'far chapel bell',amb_gy_soil:'soil shifting',
  amb_ch_ember:'ash-circle embers',amb_ch_finch:'garden bird',amb_ch_plop:'fish in the pond',amb_ch_bell:'fallen bell in the wind',amb_ch_chant:'far cult chant',
  amb_rt_drip:'muddy drip',amb_rt_trickle:'earth trickling',amb_rt_scurry:'claws skittering',amb_rt_clod:'clod falling',amb_rt_squeak:'tiny far squeak',
  amb_cy_drip:'stone drip',coin_flip:'coin flip',coin_catch:'coin catch',amb_cy_bones:'bones settling',amb_cy_draught:'cold draught',amb_cy_grind:'stone grind',amb_cy_pebble:'pebble bouncing',
  amb_d1_drip:'drip into water',amb_d1_lap:'water lapping',amb_d1_chain:'chain stirring',amb_d1_bell:'far muffled bell',amb_d1_chant:'far chant',
  amb_d2_tick:'metal cooling',amb_d2_ember:'ember pit',amb_d2_hiss:'pit hiss',amb_d2_hammer:'far hammer',amb_d2_whisper:'airy whispers',amb_d2_swell:'ritual swell'};

// Sound love pass 1 (owner, Dec 14): sounds play when the thing you see happens, from where it happens, never on a
// timer of their own (a drop landing, a deer's hoof coming down, a spark leaping off the fire). Levels kept with the
// rest of the ambience (about -52 to -46 LUFS beside the source); the wizard's orb and the moths well under that.
Object.assign(AMB_SOUNDS,{
  // one hoof landing as a deer bounds: a short falling knock on earth with a little dirt (one bound of the old three)
  // Dec 14 14:52 (owner: too crackly): a dull thud on soft ground, no bright noise on top
  crit_hoof:{vol:0.12,rev:0.04,layers:[
    {wave:'sine',f0:300,f1:140,drop:0.06,dur:0.09,att:0.004,vol:0.55},
    {wave:'noise',lp:450,dur:0.04,att:0.003,vol:0.25}]},
  // the deer bolting: just the leaves she brushes through (her hooves are crit_hoof, one per bound)
  crit_deer_go:{vol:0.107,rev:0.05,layers:[
    {wave:'noise',bp:1700,q:0.7,dur:0.5,att:0.12,vol:0.12,trem:[20,0.6]}]},
  // a horse's hoof set down on packed dirt at a walk: a soft low knock and a dull scuff, lighter than the deer's bound
  crit_clop:{vol:0.11,rev:0.05,layers:[
    {wave:'sine',f0:430,f1:240,drop:0.04,dur:0.06,att:0.003,vol:0.45},
    {wave:'impulse',fix:0.31,hit:0.002,lp:1400,modes:[[620,7,0.03,0.35],[980,8,0.02,0.15]]},
    {wave:'noise',hp:250,lp:1000,dur:0.04,att:0.004,vol:0.2,at:0.01}]},
  // a big sap pop off the campfire as sparks leap up: one sharp crack with a small woody knock, two tiny ticks after
  spark_pop:{vol:0.55,rev:0.05,layers:[
    {wave:'impulse',hit:0.003,att:0.0005,bp:2132,q:0.9,vol:0.9},
    {wave:'impulse',fix:0.31,hit:0.002,lp:1600,modes:[[460,6,0.03,0.4],[820,7,0.02,0.2]]},
    {wave:'impulse',hit:0.0012,att:0.0005,bp:3100,q:0.9,vol:0.2,at:0.06},
    {wave:'impulse',hit:0.0012,att:0.0005,bp:2600,q:0.9,vol:0.14,at:0.13}]},
  // stepping into water: a short wet slap of noise falling in pitch, a little spray on top, two droplets falling back
  splash_in:{vol:0.32,rev:0.08,layers:[
    {wave:'noise',bp:1300,bp1:650,fdur:0.18,q:0.8,att:0.005,dur:0.18,vol:0.55},
    {wave:'noise',hp:2600,dur:0.06,att:0.003,vol:0.18},
    {wave:'sine',f0:1300,f1:1700,drop:0.02,dur:0.02,att:0.002,vol:0.12,at:0.13},
    {wave:'sine',f0:1100,f1:1500,drop:0.02,dur:0.02,att:0.002,vol:0.08,at:0.22}]},
  // a frog landing in the water (owner, Dec 14: a little splash, not a bloop): a tiny wet slap and one droplet
  crit_plop:{vol:0.2,rev:0.08,layers:[
    {wave:'noise',bp:1600,bp1:900,fdur:0.1,q:0.9,att:0.003,dur:0.1,vol:0.5},
    {wave:'sine',f0:1400,f1:1800,drop:0.02,dur:0.02,att:0.002,vol:0.14,at:0.07}]},
  // marsh gas (owner, Dec 14 17:02: "when a bubble pops, it does a little pop"): ONE soft round pop, a short low blip
  // gliding up (a bubble's ring) with a tiny wet tick on top, no cluster, so it never runs into a babble.
  crit_bubble:{vol:0.14,rev:0.06,layers:[
    {wave:'sine',f0:340,f1:620,drop:0.03,dur:0.05,att:0.002,vol:0.6},
    {wave:'noise',bp:2400,q:1.2,att:0.001,dur:0.012,vol:0.18}]},
  // a cave fish darting: a small quick swirl of water, low and soft
  fish_swirl:{vol:0.1,rev:0.06,layers:[
    {wave:'noise',bp:620,bp1:400,fdur:0.25,q:1.5,att:0.05,dur:0.25,vol:0.4,trem:[14,0.5]}]},
  // leaves stirring in a tree: a soft airy rustle that rises and falls (Wolfwood, owner Dec 14)
  tree_rustle:{vol:0.05,rev:0.04,layers:[
    {wave:'noise',bp:1800,bp1:1300,fdur:0.7,q:0.7,att:0.2,dur:0.6,vol:0.5,trem:[17,0.6]}]},
  // the wizard's orb sends up a spark: a really faint glassy twinkle, two high notes shimmering (owner: really quiet)
  orb_twinkle:{vol:0.022,rev:0.15,layers:[
    {wave:'sine',f0:2640,dur:0.22,att:0.01,vol:0.5,vib:[9,15]},
    {wave:'sine',f0:3960,dur:0.16,att:0.01,vol:0.3,at:0.05,vib:[11,15]}]},
  // the Skeleton King lifts his head off: a dry bony knock as the skull leaves the neck, a hollow little "tok" after
  king_pop:{vol:0.42,rev:0.08,layers:[
    {wave:'impulse',fix:0.31,hit:0.002,lp:2400,modes:[[880,10,0.04,0.45],[1480,12,0.03,0.25]]},
    {wave:'sine',f0:340,f1:520,drop:0.04,dur:0.05,att:0.004,vol:0.25,at:0.02}]},
  // ... and sets it back: two quick bony clacks, skull on neck bone
  king_seat:{vol:0.45,rev:0.08,layers:[
    {wave:'impulse',fix:0.31,hit:0.002,lp:2200,modes:[[720,10,0.05,0.5],[1250,12,0.04,0.3]]},
    {wave:'impulse',fix:0.31,hit:0.002,lp:2200,at:0.045,p:1.08,modes:[[720,10,0.04,0.3],[1250,12,0.03,0.18]]}]},
  // the chapel's fallen bell (owner, Dec 14: faint and ghostly, a nod to the Bellringer): nothing strikes it; the bell's
  // own low notes swell up out of nowhere, beating slowly against each other, and fade off into a long echo
  amb_ch_bell:{vol:0.07,rev:0.45,echo:[0.37,0.35,0.3],layers:[
    {wave:'sine',f0:165,dur:1.6,att:0.45,vol:0.35,vib:[0.7,4]},
    {wave:'sine',f0:327,dur:1.5,att:0.4,vol:0.4},
    {wave:'sine',f0:331,dur:1.5,att:0.4,vol:0.35},
    {wave:'sine',f0:392,dur:1.2,att:0.5,vol:0.22,trem:[3,0.5]},
    {wave:'sine',f0:655,dur:0.9,att:0.5,vol:0.08}]},
});
Object.assign(AMB_LABEL,{crit_hoof:'deer hoof',crit_clop:'horse hoof',spark_pop:'campfire spark',splash_in:'stepping into water',
  crit_plop:'frog splash',crit_bubble:'marsh bubble pop',fish_swirl:'cave fish',tree_rustle:'leaves rustling',orb_twinkle:"wizard's orb",king_pop:'King lifts his head',king_seat:'King sets it back'});
// Monster idle moments (by picture, s into the idle loop; js/data/mob_idle.js ms): the King's skull leaves his neck at
// 2.53 s (after the 2.4 s rest and the 0.13 s grip) and is back on at 3.39 s.
const AMB_IDLE={boss1:[{at:2.53,s:'king_pop',range:12},{at:3.39,s:'king_seat',range:12}]};

// Takes (owner, Dec 14 14:52; soundboard, not in the game until he picks). Water research: water's sound is mostly tiny air
// bubbles ringing as they form (Minnaert), each a short tone whose pitch RISES as it nears the surface; a splash is a soft
// impact plus a cluster of those, smaller bubbles higher. Our first splash was mostly filtered noise, which reads as a burst.
// Splash takes: A a step in (soft wet slap + 6 bubbles), B a plunge (a low "bloop" as the hole closes + 4 bubbles), C light
// (4 small bubbles, barely a slap). Dungeon 1 drip takes, no long echo (owner: it's a room): A the Rat Tunnel's drip (he
// likes it) with a short room tail, B a bigger drop (lower bubble + a tiny second one), C a clear plink.
Object.assign(AMB_SOUNDS,{
  splash_a:{vol:0.3,rev:0.08,layers:[{wave:'noise',lp:900,dur:0.07,att:0.004,vol:0.45},{wave:'sine',f0:520,f1:832,drop:0.040,dur:0.050,att:0.002,vol:0.45,at:0.010},{wave:'sine',f0:900,f1:1350,drop:0.030,dur:0.040,att:0.002,vol:0.35,at:0.050},{wave:'sine',f0:700,f1:1050,drop:0.035,dur:0.045,att:0.002,vol:0.30,at:0.090},{wave:'sine',f0:1300,f1:1950,drop:0.025,dur:0.035,att:0.002,vol:0.22,at:0.120},{wave:'sine',f0:1000,f1:1500,drop:0.030,dur:0.040,att:0.002,vol:0.18,at:0.170},{wave:'sine',f0:1600,f1:2400,drop:0.020,dur:0.030,att:0.002,vol:0.12,at:0.220}]},
  splash_b:{vol:0.3,rev:0.08,layers:[{wave:'sine',f0:190,f1:420,drop:0.1,dur:0.12,att:0.006,vol:0.55},{wave:'noise',lp:1500,dur:0.09,att:0.004,vol:0.35},{wave:'sine',f0:800,f1:1200,drop:0.030,dur:0.040,att:0.002,vol:0.30,at:0.080},{wave:'sine',f0:1200,f1:1800,drop:0.025,dur:0.035,att:0.002,vol:0.22,at:0.130},{wave:'sine',f0:650,f1:975,drop:0.040,dur:0.050,att:0.002,vol:0.20,at:0.180},{wave:'sine',f0:1500,f1:2250,drop:0.020,dur:0.030,att:0.002,vol:0.12,at:0.240}]},
  splash_c:{vol:0.3,rev:0.06,layers:[{wave:'noise',lp:700,dur:0.05,att:0.004,vol:0.3},{wave:'sine',f0:950,f1:1425,drop:0.025,dur:0.035,att:0.002,vol:0.30,at:0.020},{wave:'sine',f0:1300,f1:1950,drop:0.020,dur:0.030,att:0.002,vol:0.20,at:0.070},{wave:'sine',f0:800,f1:1200,drop:0.030,dur:0.040,att:0.002,vol:0.18,at:0.120},{wave:'sine',f0:1600,f1:2400,drop:0.020,dur:0.030,att:0.002,vol:0.10,at:0.160}]},
  d1drip_a:{vol:0.17,rev:0.14,layers:[{wave:'sine',f0:520,f1:950,drop:0.03,dur:0.07,att:0.003,vol:0.5,lp:1400},{wave:'noise',bp:650,q:2,dur:0.04,att:0.004,vol:0.25,at:0.015}]},
  d1drip_b:{vol:0.17,rev:0.14,layers:[{wave:'sine',f0:420,f1:820,drop:0.04,dur:0.08,att:0.003,vol:0.5,lp:1300},{wave:'noise',bp:700,q:2,dur:0.03,att:0.003,vol:0.2,at:0.01},{wave:'sine',f0:900,f1:1400,drop:0.02,dur:0.03,att:0.002,vol:0.15,at:0.09}]},
  d1drip_c:{vol:0.15,rev:0.12,layers:[{wave:'noise',bp:2200,q:2,dur:0.008,att:0.001,vol:0.12},{wave:'sine',f0:700,f1:1300,drop:0.025,dur:0.05,att:0.002,vol:0.45,at:0.004,lp:2000}]},
});

// ---- Reach levels (owner, Dec 14 15:12: "I want these sounds to be dynamic, not one flat rate from far away"; the fire
// carried too far, the orb should only be heard right beside it). Every placed sound belongs to one of five levels by
// its size in the world. A level = how far it carries (range, tiles), how close you must be for full volume (ref, tiles)
// and how fast it drops after that (roll: bigger = steeper). Volume at a distance = ambFall in js/ambience.js (inverse
// curve, tapered to silence at the range). Rough share of full volume at 1 / 2 / 4 / 8 tiles:
//   whisper   33% / 14% /  0  /  0    orb hum, moths, the banker's coin, crickets, the cave fish
//   close     71% / 33% / 16% /  0    drips, dirt, frogs, rabbits, the brook, splashes, campfires
//   near     100% / 50% / 25% / 12%   birds, hooves, crows, twigs, rattles, bats, whispers
//   far      100% / 83% / 50% / 28%   the anvil, the dog's bark, snorts, owls, the fallen bell, the bouncing pebble
//   distant  100% / 100% / 99% / 53%, carries across the area (the graveyard bell; the far wolf howl and far bells stay unplaced)
const AMB_REACH={
  whisper:{range:3,ref:0.5,roll:2},
  close:{range:5,ref:0.75,roll:1.2},
  near:{range:9,ref:1,roll:1},
  far:{range:16,ref:1.5,roll:0.6},
  distant:{range:45,ref:4,roll:0.9}};
const AMB_TIER={
  bed_orbhum:'whisper',orb_twinkle:'whisper',crit_buzz:'whisper',coin_flip:'whisper',coin_catch:'whisper',crit_cricket:'whisper',fish_swirl:'whisper',
  amb_rt_drip:'close',amb_d1_drip:'close',amb_gy_lap:'close',amb_d1_lap:'close',amb_rt_trickle:'close',amb_rt_clod:'close',crit_frog:'close',crit_plop:'close',crit_bubble:'close',
  crit_rustle:'close',amb_brook:'close',brook_d:'whisper',brook_e:'whisper',splash_in:'close',amb_ch_plop:'close',
  amb_d2_ember:'near',amb_d2_tick:'near',amb_chirp:'near',amb_ch_finch:'near',crit_hoof:'near',crit_clop:'near',
  crit_caw:'near',amb_ww_twig:'near',tree_rustle:'near',amb_rt_scurry:'near',amb_cy_bones:'near',crit_bat:'near',amb_d2_whisper:'near',king_pop:'near',
  king_seat:'near',dog_huff:'near',amb_d2_hiss:'near',
  amb_tw_anvil:'far',dog_bark:'far',amb_tw_horse:'far',amb_ww_owl:'far',amb_ch_bell:'far',amb_cy_pebble:'far',
  amb_gy_bell:'distant'};

// Owner's picks (Dec 14 15:12). Splash = take B, "not as bubbly, more splashy": the low bloop as the water closes, a wet
// slap, a spray of droplets (bright noise) and a short patter as they fall back, only two small bubbles left.
Object.assign(AMB_SOUNDS,{
  splash_in:{vol:0.3,rev:0.08,layers:[
    {wave:'sine',f0:190,f1:420,drop:0.1,dur:0.12,att:0.006,vol:0.42},
    {wave:'noise',lp:1500,dur:0.09,att:0.004,vol:0.45},
    {wave:'noise',hp:2400,lp:7000,dur:0.13,att:0.006,vol:0.26,at:0.01},
    {wave:'noise',bp:1800,q:1.2,dur:0.16,att:0.02,vol:0.14,at:0.12,trem:[38,0.8]},
    {wave:'sine',f0:1100,f1:1600,drop:0.02,dur:0.03,att:0.002,vol:0.1,at:0.15},
    {wave:'sine',f0:1400,f1:2000,drop:0.02,dur:0.025,att:0.002,vol:0.07,at:0.23}]},
  // Dungeon 1 drip = take C (owner: a smaller room, a little higher); every drop's size varies (drip_vault pitch/vol)
  amb_d1_drip:AMB_SOUNDS.d1drip_c,
  // the deer reaching the trees: brush rustling, lower and bigger than a rabbit's
  crit_brush:{vol:0.3,rev:0.04,layers:[
    {wave:'noise',bp:1300,bp1:900,fdur:0.35,q:0.8,dur:0.35,att:0.02,vol:0.5,trem:[22,0.6]}]},
  // the wizard's orb, a very light hum you only hear standing beside it (a loop, whisper reach): two soft tones a fifth
  // apart breathing slowly, a faint shimmer on top
});
Object.assign(AMB_BEDS,{
  bed_orbhum:{layers:[
    {wave:'sine',f0:330,vol:0.02,gust:[0.6,1,2.5]},
    {wave:'sine',f0:495,detune:6,vol:0.012,gust:[0.4,1,1.8]},
    {wave:'sine',f0:990,vol:0.004,gust:[0,1,0.7]}]}});
AMB_CRITTER.drip_vault={s:['amb_d1_drip'],range:10,max:3,vol:[0.45,1],pitch:[0.8,1.25]}; // big and small drops
AMB_CRITTER.deer_cover={s:['crit_brush','amb_ww_twig'],at:[0,0.07],p:[1,0.75],range:12,pitch:[0.85,1]}; // into the trees: rustle + a branch snap
AMBIENCE.town1.loops=(AMBIENCE.town1.loops||[]).concat([{bed:'bed_orbhum',at:'obj:orb_stand',keep:1}]); // keep: plays even with zone loops off
Object.assign(AMB_LABEL,{crit_brush:'deer into the brush',bed_orbhum:'wizard orb hum'});

// Owner's notes (Dec 14 15:38).
// Splash: take B still hit "like a drum". A mix of the round-2 take B and the splashy one, made wet instead of snappy:
// no sharp attack anywhere (every layer eases in over 12-25 ms), the slap is low and soft, the spray is a gentle wash
// rather than a crack, and the bubbles come back (fewer than take A) so it sounds like water closing over.
Object.assign(AMB_SOUNDS,{
  // Dec 14 17:24 (owner): a touch quieter (0.3 → 0.24, about 2 dB down); the sound itself is approved.
  // Dec 14 17:52 (owner, wading the creek: "a tad softer, a little abrasive"): 0.24 → 0.2 and the bright parts eased off
  // most (the spray band lower and quieter, the patter and the highest bubble halved); the low body is untouched.
  splash_in:{vol:0.2,rev:0.1,layers:[
    {wave:'sine',f0:180,f1:400,drop:0.12,dur:0.14,att:0.015,vol:0.45},
    {wave:'noise',lp:900,lp1:500,fdur:0.2,dur:0.2,att:0.02,vol:0.4},
    {wave:'noise',bp:1300,bp1:950,fdur:0.25,q:0.9,dur:0.25,att:0.03,vol:0.1,at:0.02},
    {wave:'noise',bp:1200,q:1.5,dur:0.2,att:0.035,vol:0.045,at:0.16,trem:[30,0.7]},
    {wave:'sine',f0:800,f1:1200,drop:0.03,dur:0.04,att:0.005,vol:0.14,at:0.09},
    {wave:'sine',f0:1150,f1:1600,drop:0.025,dur:0.03,att:0.004,vol:0.06,at:0.16},
    {wave:'sine',f0:650,f1:950,drop:0.035,dur:0.045,att:0.004,vol:0.1,at:0.24}]},
  // moths: a faint, steady wing buzz ("zzz"): a buzzy tone around 200 Hz with the wingbeat flutter, long and soft at
  // both ends so overlapping ones blend into a constant hum near a lantern
  crit_buzz:{vol:0.09,rev:0.03,layers:[
    {wave:'sawtooth',f0:200,f1:212,drop:1.2,dur:1.3,att:0.45,vol:0.4,bp:600,q:1.5,trem:[42,0.45]},
    {wave:'square',f0:400,detune:12,dur:1.3,att:0.5,vol:0.08,bp:1300,q:2,trem:[42,0.5]}]},
});
// the orb hum at half (owner: "way too loud when you're close")
AMB_BEDS.bed_orbhum.layers.forEach(L=>L.vol*=0.5);
// campfires carry less far (owner: still a little too far): crackle and sparks on the close level
AMB_TIER.amb_tw_crackle='close';AMB_TIER.spark_pop='close';
// moths buzz steadily, like the fire but faint: long buzzes back to back so they overlap into one hum
MOTHS.every=[0.8,1.4];MOTHS.vol=[0.6,1];

// Owner's notes (Dec 14 15:52). Orb hum: "almost kind of annoying" constantly on, and still too loud right beside it. Now
// it comes and goes: a slow swell (~1.2 s up), a short hold, a fade, about 3 s in all, then ~3 s of silence, every
// length varied a little (pulse, see ambBedBuild). Another half as loud. Moths: still heard too much, half as loud.
// Both stay on the whisper level.
AMB_BEDS.bed_orbhum.pulse={on:[2.6,3.4],off:[2.5,4],rise:1.2,fall:1.1};
AMB_BEDS.bed_orbhum.layers.forEach(L=>L.vol*=0.5);
MOTHS.vol=[0.3,0.5];
// Owner (Dec 14 16:08): the orb hum sounds better coming and going, but its end cut off too quickly: a longer, curved
// tail (fall 1.1 -> 2.4 s, trailing on into the gap), the swell a touch longer to fit it.
AMB_BEDS.bed_orbhum.pulse={on:[3.6,4.4],off:[2.5,4],rise:1.2,fall:2.4};
// Owner (Dec 14 16:23): moths still a little loud (another ~4 dB down); the banker's coin is the flip only, no catch
// (the little snare at the end).
MOTHS.vol=[0.19,0.32];
AMB_FOLK.bank=AMB_FOLK.bank.filter(e=>e.s!=='coin_catch');

// S16 running water (owner, Dec 14 17:02 and 18:25). Round 1 (washes of noise + ticks) read as whooshing, "like trees":
// noise is wind, not water. Research (Minnaert 1933 "musical air-bubbles and the sounds of running water"; van den Doel's
// liquid sounds; Farnell's "Designing Sound" running water): rolling water is a crowd of tiny bubbles, each a short sine
// "ring" gliding up a little, so many and so close they blur into a gurgle. A few separate ones read as bubbling (the
// old brook); dozens a second, short and soft, read as water rolling. So: no noise, only a dense swarm of tiny rings.
// Whisper reach (owner: "should definitely be like a whisper"). Showcase takes until picked; the pick becomes amb_brook.
Object.assign(AMB_SOUNDS,{
  // D: light rolling water: ~45 tiny rings a second, 380-1100 Hz, very short
  brook_d:{vol:0.028,rev:0.1,layers:[
    {wave:'sine',f0:615,f1:779,drop:0.027,dur:0.027,att:0.004,vol:0.43,at:0.616},
    {wave:'sine',f0:709,f1:927,drop:0.02,dur:0.02,att:0.004,vol:0.53,at:0.203},
    {wave:'sine',f0:420,f1:568,drop:0.013,dur:0.013,att:0.004,vol:0.49,at:0.334},
    {wave:'sine',f0:397,f1:521,drop:0.027,dur:0.027,att:0.004,vol:0.47,at:1.08},
    {wave:'sine',f0:449,f1:523,drop:0.02,dur:0.02,att:0.004,vol:0.32,at:0.017},
    {wave:'sine',f0:491,f1:619,drop:0.019,dur:0.019,att:0.004,vol:0.54,at:0.033},
    {wave:'sine',f0:660,f1:868,drop:0.02,dur:0.02,att:0.004,vol:0.41,at:0.704},
    {wave:'sine',f0:511,f1:695,drop:0.028,dur:0.028,att:0.004,vol:0.5,at:1.097},
    {wave:'sine',f0:531,f1:620,drop:0.017,dur:0.017,att:0.004,vol:0.52,at:0.253},
    {wave:'sine',f0:582,f1:809,drop:0.018,dur:0.018,att:0.004,vol:0.55,at:0.931},
    {wave:'sine',f0:380,f1:482,drop:0.027,dur:0.027,att:0.004,vol:0.59,at:0.231},
    {wave:'sine',f0:580,f1:780,drop:0.022,dur:0.022,att:0.004,vol:0.34,at:0.08},
    {wave:'sine',f0:417,f1:559,drop:0.027,dur:0.027,att:0.004,vol:0.29,at:0.366},
    {wave:'sine',f0:494,f1:667,drop:0.013,dur:0.013,att:0.004,vol:0.31,at:0.111},
    {wave:'sine',f0:689,f1:918,drop:0.015,dur:0.015,att:0.004,vol:0.3,at:0.492},
    {wave:'sine',f0:753,f1:906,drop:0.019,dur:0.019,att:0.004,vol:0.34,at:0.128},
    {wave:'sine',f0:1067,f1:1463,drop:0.017,dur:0.017,att:0.004,vol:0.32,at:0.884},
    {wave:'sine',f0:578,f1:679,drop:0.022,dur:0.022,att:0.004,vol:0.6,at:0.94},
    {wave:'sine',f0:477,f1:588,drop:0.024,dur:0.024,att:0.004,vol:0.35,at:0.284},
    {wave:'sine',f0:411,f1:498,drop:0.021,dur:0.021,att:0.004,vol:0.46,at:0.099},
    {wave:'sine',f0:564,f1:717,drop:0.027,dur:0.027,att:0.004,vol:0.45,at:0.499},
    {wave:'sine',f0:955,f1:1315,drop:0.014,dur:0.014,att:0.004,vol:0.54,at:0.201},
    {wave:'sine',f0:495,f1:686,drop:0.024,dur:0.024,att:0.004,vol:0.32,at:0.209},
    {wave:'sine',f0:1043,f1:1309,drop:0.022,dur:0.022,att:0.004,vol:0.29,at:0.97},
    {wave:'sine',f0:396,f1:525,drop:0.016,dur:0.016,att:0.004,vol:0.34,at:1.059},
    {wave:'sine',f0:912,f1:1089,drop:0.017,dur:0.017,att:0.004,vol:0.5,at:0.656},
    {wave:'sine',f0:409,f1:558,drop:0.021,dur:0.021,att:0.004,vol:0.47,at:0.251},
    {wave:'sine',f0:512,f1:591,drop:0.015,dur:0.015,att:0.004,vol:0.34,at:1.009},
    {wave:'sine',f0:610,f1:758,drop:0.015,dur:0.015,att:0.004,vol:0.45,at:0.067},
    {wave:'sine',f0:437,f1:610,drop:0.026,dur:0.026,att:0.004,vol:0.48,at:0.398},
    {wave:'sine',f0:792,f1:918,drop:0.014,dur:0.014,att:0.004,vol:0.26,at:0.643},
    {wave:'sine',f0:1000,f1:1155,drop:0.027,dur:0.027,att:0.004,vol:0.47,at:0.771},
    {wave:'sine',f0:634,f1:887,drop:0.017,dur:0.017,att:0.004,vol:0.28,at:0.804},
    {wave:'sine',f0:679,f1:906,drop:0.026,dur:0.026,att:0.004,vol:0.5,at:0.811},
    {wave:'sine',f0:883,f1:1167,drop:0.018,dur:0.018,att:0.004,vol:0.57,at:1.007},
    {wave:'sine',f0:959,f1:1310,drop:0.025,dur:0.025,att:0.004,vol:0.45,at:0.459},
    {wave:'sine',f0:738,f1:961,drop:0.021,dur:0.021,att:0.004,vol:0.28,at:0.421},
    {wave:'sine',f0:750,f1:999,drop:0.026,dur:0.026,att:0.004,vol:0.39,at:1.093},
    {wave:'sine',f0:830,f1:1128,drop:0.019,dur:0.019,att:0.004,vol:0.28,at:0.639},
    {wave:'sine',f0:844,f1:1072,drop:0.022,dur:0.022,att:0.004,vol:0.33,at:0.033},
    {wave:'sine',f0:798,f1:1101,drop:0.022,dur:0.022,att:0.004,vol:0.34,at:0.547},
    {wave:'sine',f0:385,f1:462,drop:0.023,dur:0.023,att:0.004,vol:0.31,at:0.331},
    {wave:'sine',f0:995,f1:1366,drop:0.019,dur:0.019,att:0.004,vol:0.36,at:0.726},
    {wave:'sine',f0:771,f1:1042,drop:0.019,dur:0.019,att:0.004,vol:0.57,at:0.218},
    {wave:'sine',f0:969,f1:1191,drop:0.021,dur:0.021,att:0.004,vol:0.3,at:0.423},
    {wave:'sine',f0:644,f1:855,drop:0.026,dur:0.026,att:0.004,vol:0.58,at:0.921},
    {wave:'sine',f0:510,f1:622,drop:0.019,dur:0.019,att:0.004,vol:0.32,at:0.186},
    {wave:'sine',f0:590,f1:725,drop:0.02,dur:0.02,att:0.004,vol:0.54,at:0.688}]},
  // E: deeper rolling water: denser, lower (230-720 Hz), a touch longer, a faint low roll under it (no hiss)
  brook_e:{vol:0.024,rev:0.12,layers:[
    {wave:'noise',lp:320,att:0.3,dur:1.1,vol:0.12},
    {wave:'sine',f0:661,f1:774,drop:0.038,dur:0.038,att:0.004,vol:0.46,at:1.043},
    {wave:'sine',f0:373,f1:447,drop:0.021,dur:0.021,att:0.004,vol:0.41,at:0.583},
    {wave:'sine',f0:296,f1:347,drop:0.019,dur:0.019,att:0.004,vol:0.5,at:0.501},
    {wave:'sine',f0:372,f1:461,drop:0.034,dur:0.034,att:0.004,vol:0.27,at:0.564},
    {wave:'sine',f0:562,f1:734,drop:0.032,dur:0.032,att:0.004,vol:0.59,at:0.648},
    {wave:'sine',f0:348,f1:450,drop:0.026,dur:0.026,att:0.004,vol:0.48,at:0.836},
    {wave:'sine',f0:329,f1:437,drop:0.028,dur:0.028,att:0.004,vol:0.46,at:0.094},
    {wave:'sine',f0:383,f1:458,drop:0.022,dur:0.022,att:0.004,vol:0.36,at:0.707},
    {wave:'sine',f0:584,f1:686,drop:0.021,dur:0.021,att:0.004,vol:0.26,at:0.215},
    {wave:'sine',f0:315,f1:388,drop:0.036,dur:0.036,att:0.004,vol:0.38,at:0.63},
    {wave:'sine',f0:320,f1:412,drop:0.035,dur:0.035,att:0.004,vol:0.34,at:0.335},
    {wave:'sine',f0:260,f1:353,drop:0.034,dur:0.034,att:0.004,vol:0.33,at:0.862},
    {wave:'sine',f0:429,f1:595,drop:0.031,dur:0.031,att:0.004,vol:0.31,at:1.011},
    {wave:'sine',f0:700,f1:809,drop:0.027,dur:0.027,att:0.004,vol:0.53,at:0.062},
    {wave:'sine',f0:504,f1:699,drop:0.036,dur:0.036,att:0.004,vol:0.44,at:1.071},
    {wave:'sine',f0:710,f1:989,drop:0.026,dur:0.026,att:0.004,vol:0.38,at:0.824},
    {wave:'sine',f0:287,f1:344,drop:0.028,dur:0.028,att:0.004,vol:0.58,at:0.083},
    {wave:'sine',f0:680,f1:872,drop:0.02,dur:0.02,att:0.004,vol:0.31,at:0.238},
    {wave:'sine',f0:428,f1:537,drop:0.024,dur:0.024,att:0.004,vol:0.57,at:0.894},
    {wave:'sine',f0:382,f1:517,drop:0.038,dur:0.038,att:0.004,vol:0.56,at:0.377},
    {wave:'sine',f0:504,f1:684,drop:0.033,dur:0.033,att:0.004,vol:0.47,at:0.454},
    {wave:'sine',f0:302,f1:406,drop:0.027,dur:0.027,att:0.004,vol:0.44,at:0.325},
    {wave:'sine',f0:431,f1:564,drop:0.02,dur:0.02,att:0.004,vol:0.37,at:0.909},
    {wave:'sine',f0:435,f1:604,drop:0.023,dur:0.023,att:0.004,vol:0.28,at:0.919},
    {wave:'sine',f0:437,f1:564,drop:0.023,dur:0.023,att:0.004,vol:0.41,at:0.596},
    {wave:'sine',f0:384,f1:478,drop:0.018,dur:0.018,att:0.004,vol:0.52,at:0.79},
    {wave:'sine',f0:270,f1:356,drop:0.022,dur:0.022,att:0.004,vol:0.31,at:0.954},
    {wave:'sine',f0:384,f1:509,drop:0.02,dur:0.02,att:0.004,vol:0.42,at:0.465},
    {wave:'sine',f0:505,f1:647,drop:0.03,dur:0.03,att:0.004,vol:0.35,at:0.593},
    {wave:'sine',f0:641,f1:876,drop:0.037,dur:0.037,att:0.004,vol:0.42,at:0.095},
    {wave:'sine',f0:558,f1:682,drop:0.031,dur:0.031,att:0.004,vol:0.36,at:0.741},
    {wave:'sine',f0:343,f1:424,drop:0.039,dur:0.039,att:0.004,vol:0.39,at:0.332},
    {wave:'sine',f0:371,f1:478,drop:0.029,dur:0.029,att:0.004,vol:0.34,at:0.898},
    {wave:'sine',f0:316,f1:384,drop:0.023,dur:0.023,att:0.004,vol:0.55,at:0.098},
    {wave:'sine',f0:408,f1:482,drop:0.028,dur:0.028,att:0.004,vol:0.45,at:0.121},
    {wave:'sine',f0:381,f1:519,drop:0.024,dur:0.024,att:0.004,vol:0.34,at:0.944},
    {wave:'sine',f0:706,f1:954,drop:0.019,dur:0.019,att:0.004,vol:0.35,at:0.698},
    {wave:'sine',f0:348,f1:408,drop:0.036,dur:0.036,att:0.004,vol:0.51,at:0.161},
    {wave:'sine',f0:361,f1:422,drop:0.024,dur:0.024,att:0.004,vol:0.57,at:0.747},
    {wave:'sine',f0:486,f1:670,drop:0.039,dur:0.039,att:0.004,vol:0.31,at:0.187},
    {wave:'sine',f0:235,f1:313,drop:0.021,dur:0.021,att:0.004,vol:0.41,at:0.672},
    {wave:'sine',f0:517,f1:701,drop:0.035,dur:0.035,att:0.004,vol:0.46,at:0.627},
    {wave:'sine',f0:452,f1:530,drop:0.021,dur:0.021,att:0.004,vol:0.55,at:0.36},
    {wave:'sine',f0:291,f1:380,drop:0.025,dur:0.025,att:0.004,vol:0.44,at:0.469},
    {wave:'sine',f0:613,f1:805,drop:0.026,dur:0.026,att:0.004,vol:0.51,at:0.48},
    {wave:'sine',f0:661,f1:922,drop:0.038,dur:0.038,att:0.004,vol:0.59,at:0.343},
    {wave:'sine',f0:267,f1:363,drop:0.035,dur:0.035,att:0.004,vol:0.26,at:0.418},
    {wave:'sine',f0:361,f1:463,drop:0.035,dur:0.035,att:0.004,vol:0.32,at:0.797},
    {wave:'sine',f0:366,f1:460,drop:0.025,dur:0.025,att:0.004,vol:0.54,at:0.064},
    {wave:'sine',f0:451,f1:554,drop:0.023,dur:0.023,att:0.004,vol:0.48,at:0.456},
    {wave:'sine',f0:382,f1:494,drop:0.036,dur:0.036,att:0.004,vol:0.59,at:0.19},
    {wave:'sine',f0:424,f1:552,drop:0.027,dur:0.027,att:0.004,vol:0.57,at:0.685},
    {wave:'sine',f0:705,f1:822,drop:0.027,dur:0.027,att:0.004,vol:0.54,at:0.727},
    {wave:'sine',f0:360,f1:417,drop:0.019,dur:0.019,att:0.004,vol:0.39,at:0.421},
    {wave:'sine',f0:700,f1:922,drop:0.034,dur:0.034,att:0.004,vol:0.35,at:0.815},
    {wave:'sine',f0:279,f1:362,drop:0.019,dur:0.019,att:0.004,vol:0.43,at:0.663},
    {wave:'sine',f0:427,f1:542,drop:0.019,dur:0.019,att:0.004,vol:0.3,at:0.133},
    {wave:'sine',f0:478,f1:639,drop:0.032,dur:0.032,att:0.004,vol:0.46,at:0.34},
    {wave:'sine',f0:422,f1:588,drop:0.026,dur:0.026,att:0.004,vol:0.34,at:0.217},
    {wave:'sine',f0:318,f1:429,drop:0.03,dur:0.03,att:0.004,vol:0.35,at:0.543}]}
});
Object.assign(AMB_LABEL,{brook_d:'rolling water (take D)',brook_e:'deeper rolling water (take E)'});
