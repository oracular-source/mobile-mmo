// Ambience numbers (Zone 1 sound step 3, Dec 11 soundboard): each area's bed and spot sounds, played by js/ambience.js.
// Not loaded by the game yet: only the Sound showcase loads it until the owner picks a take.
// Levels (measured with tools/amb_measure.py, since Claude can't listen): spot sounds about -52 to -46 LUFS (well under
// a spell's ~-41 and a hit's ~-35, so fights always read over them); beds about -60 to -55 LUFS (felt more than heard).
// Phone speakers: keep energy 300 Hz–3 kHz; nothing important below 250 Hz (phones can't play it).
const AMB_LEVEL=1;    // overall ambience level (later its own slider in Settings → Sound)
const AMB_SOLO=1;     // level of a spot sound played on its own (soundboard buttons)
const AMB_FAR={vol:0.4,lp:1100,rev:0.25}; // a spot heard far away: quieter, duller, more echo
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
// Per area: bed (an AMB_BEDS name), bedVol, spotVol, spots: [{s: AMB_SOUNDS name, every: [min, max] s between plays,
// vol/pitch: [min, max] random range, pan: how far left/right (0–1), far: chance it's heard far away, burst/burstGap:
// several plays in a row, first: extra s before the first play, lively: 1 = only in the lively take}].
const AMBIENCE={
  // Crossroads (dusk, open road hub): wind, songbirds in the few trees, a crow, the signpost creaking.
  crossroads:{bed:'wind_open',spots:[
    {s:'amb_chirp',every:[6,14],pitch:[0.9,1.15],vol:[0.6,1],burst:[1,3],burstGap:[0.25,0.6],far:0.3},
    {s:'amb_crow',every:[18,35],pitch:[0.95,1.05],far:0.7},
    {s:'amb_creak',every:[20,40],pitch:[0.9,1.1],pan:0.3},
    {s:'amb_leaves',every:[10,20],vol:[0.5,1],lively:1}]},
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
  // Town 1 -------------------------------------------------------------------------------------------------
  // the hearth fire pops: a small dry crack with a woody tick (comes in little runs)
  amb_tw_crackle:{vol:1.8,rev:0.04,layers:[
    {wave:'impulse',fix:0.17,hit:0.002,modes:[[1300,8,0.025,0.5],[2100,10,0.018,0.35]]},
    {wave:'noise',bp:1500,q:1.5,dur:0.03,att:0.002,vol:0.25}]},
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
Object.assign(AMBIENCE,{
  // Town 1 (cozy round square at dusk): the hearth crackling, the stable, a door, the smithy and a dog far off.
  town1:{bed:'bed_tw_hearth',spots:[
    {s:'amb_tw_crackle',every:[7,14],vol:[0.5,1],pitch:[0.9,1.15],burst:[1,4],burstGap:[0.06,0.3],pan:0.3},
    {s:'amb_tw_horse',every:[25,50],pitch:[0.92,1.08],far:0.6,pan:0.6},
    {s:'amb_tw_anvil',every:[18,35],pitch:[0.98,1.02],burst:[2,3],burstGap:[0.55,0.75],far:0.9},
    {s:'amb_tw_door',every:[30,60],pitch:[0.9,1.1],far:0.4},
    {s:'amb_tw_dog',every:[22,45],pitch:[0.92,1.08],burst:[1,3],burstGap:[0.28,0.45],far:0.9},
    {s:'amb_tw_well',every:[30,60],pitch:[0.95,1.05],far:0.3,lively:1}]},
  // Wolfwood (old dark forest going sick, dusk hush): wind in the firs, owls, a far howl, creaks, twigs, a woodpecker.
  wolfwood:{bed:'bed_ww_firs',spots:[
    {s:'amb_ww_owl',every:[12,25],pitch:[0.94,1.06],far:0.5},
    {s:'amb_ww_howl',every:[45,80],pitch:[0.95,1.05],far:0.7,first:15},
    {s:'amb_ww_branch',every:[15,30],pitch:[0.85,1.1],pan:0.5},
    {s:'amb_ww_twig',every:[18,40],pitch:[0.9,1.15],far:0.4},
    {s:'amb_ww_peck',every:[25,50],pitch:[0.95,1.05],far:0.85},
    {s:'amb_ww_raven',every:[25,45],pitch:[0.92,1.05],far:0.6,lively:1}]},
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
  // the fallen bell when the wind catches it: a faint cracked clank, its notes beating against each other, short and dull
  amb_ch_bell:{vol:0.3588,rev:0.2,layers:[
    {wave:'noise',bp:900,q:1,att:0.01,dur:0.04,vol:0.05},
    {wave:'impulse',fix:0.33,hit:0.003,ring:0.4,lp:1800,modes:[[523,50,1.1,0.08],[531,50,1.1,0.08],[645,50,0.7,0.06],[1013,60,0.6,0.07],[1022,60,0.5,0.05],[1460,50,0.3,0.03]]}]},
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
Object.assign(AMBIENCE,{
  // Sunken Graveyard (moonlit, wet, undead): cold low wind, drips and lapping water, a raven, the gate, a far chapel toll.
  graveyard:{bed:'bed_gy_wind',bedVol:1,spots:[
    {s:'amb_gy_drip',every:[6,12],pitch:[0.85,1.2],vol:[0.6,1],burst:[1,3],burstGap:[0.4,1.2],far:0.3},
    {s:'amb_gy_lap',every:[9,16],pitch:[0.9,1.1],vol:[0.6,1],pan:0.5},
    {s:'amb_gy_raven',every:[20,40],pitch:[0.92,1.06],burst:[1,2],burstGap:[0.5,0.9],far:0.6},
    {s:'amb_gy_gate',every:[30,55],pitch:[0.9,1.1],pan:0.4,far:0.3},
    {s:'amb_gy_bell',every:[45,80],pitch:[0.98,1.02],pan:0.3,first:10,burst:[1,2],burstGap:[3.5,4.5],far:0.5},
    {s:'amb_gy_soil',every:[20,40],pitch:[0.85,1.15],vol:[0.6,1],lively:1}]},
  // Ruined Chapel (fen cult in a forest monastery): roof wind, embers, garden birds, a fish, the fallen bell, a far chant.
  chapel:{bed:'bed_ch_wind',bedVol:1,spots:[
    {s:'amb_ch_ember',every:[6,12],pitch:[0.85,1.2],vol:[0.5,1],burst:[1,2],burstGap:[0.3,0.8],pan:0.5},
    {s:'amb_ch_finch',every:[9,16],pitch:[0.9,1.12],vol:[0.6,1],far:0.4},
    {s:'amb_ch_plop',every:[18,35],pitch:[0.85,1.15],pan:0.6,far:0.3},
    {s:'amb_ch_bell',every:[25,50],pitch:[0.97,1.03],pan:0.4,far:0.4},
    {s:'amb_ch_chant',every:[50,90],pitch:[0.97,1.03],pan:0.3,first:15,far:0.8},
    {s:'amb_leaves',every:[12,22],vol:[0.5,1],lively:1}]},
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

  // ---- Crypt ----
  // a clear drip in a stone room: a quick rising "plink" with a short ring, echoing off the walls
  amb_cy_drip:{vol:0.16,rev:0.25,echo:[0.19,0.35,0.35],layers:[
    {wave:'sine',f0:950,f1:1650,drop:0.02,dur:0.05,att:0.002,vol:0.5},
    {wave:'impulse',fix:0.31,hit:0.001,ring:0.06,at:0.01,modes:[[1650,30,0.14,0.06]]}]},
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

  // ---- Dungeon 1, floor 1 ----
  // a drip into standing water: a plink then a softer low "bloop", with a long hall echo
  amb_d1_drip:{vol:0.16,rev:0.3,echo:[0.27,0.35,0.3],layers:[
    {wave:'sine',f0:820,f1:1450,drop:0.02,dur:0.05,att:0.002,vol:0.5},
    {wave:'sine',f0:480,f1:760,drop:0.05,dur:0.07,att:0.006,vol:0.15,at:0.025}]},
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
Object.assign(AMBIENCE,{
  // Rat Tunnel (damp earth burrows): muddy drips, soil trickling, claws skittering far off, a rare tiny squeak.
  rat_tunnel:{bed:'bed_ug_damp',spots:[
    {s:'amb_rt_drip',every:[6,14],pitch:[0.9,1.12],vol:[0.6,1],burst:[1,2],burstGap:[0.7,1.6],far:0.3},
    {s:'amb_rt_trickle',every:[16,32],pitch:[0.9,1.1],vol:[0.6,1],far:0.4},
    {s:'amb_rt_scurry',every:[20,45],pitch:[0.9,1.1],far:0.7},
    {s:'amb_rt_clod',every:[30,60],pitch:[0.9,1.1],far:0.3},
    {s:'amb_rt_squeak',every:[25,50],pitch:[0.9,1.15],far:0.8,lively:1}]},
  // Crypt (stone, bones, the Skeleton King's throne room): clear echoing drips, bones settling, a cold draught, stone grinding.
  crypt:{bed:'bed_ug_crypt',spots:[
    {s:'amb_cy_drip',every:[7,15],pitch:[0.92,1.1],vol:[0.6,1],burst:[1,2],burstGap:[0.8,1.8],far:0.3},
    {s:'amb_cy_bones',every:[25,50],pitch:[0.9,1.1],far:0.6},
    {s:'amb_cy_draught',every:[20,40],pitch:[0.9,1.1],vol:[0.6,1],pan:0.9},
    {s:'amb_cy_grind',every:[40,70],pitch:[0.9,1.05],far:0.5},
    {s:'amb_cy_pebble',every:[25,45],pitch:[0.9,1.15],far:0.4,lively:1}]},
  // Dungeon 1 floor 1 (catacomb, refectory hall, flooded chamber): drips into water, lapping, a chain, a far bell, faint chant.
  dungeon1:{bed:'bed_ug_vault',spots:[
    {s:'amb_d1_drip',every:[6,13],pitch:[0.9,1.12],vol:[0.6,1],burst:[1,2],burstGap:[0.9,2],far:0.3},
    {s:'amb_d1_lap',every:[12,22],pitch:[0.9,1.1],vol:[0.6,1],far:0.4},
    {s:'amb_d1_chain',every:[25,45],pitch:[0.95,1.05],far:0.5},
    {s:'amb_d1_bell',every:[45,80],pitch:[0.98,1.02],far:0.5,pan:0.3,first:10},
    {s:'amb_d1_chant',every:[50,90],pitch:[0.98,1.02],pan:0.4,first:15,lively:1}]},
  // Dungeon 1 floor 2 (bell foundry, ritual hall round the ember pit, Malrec's sanctum): cooling metal ticks, a far hammer,
  // embers crackling and hissing, faint whispers, the ritual hum swelling.
  dungeon1_f2:{bed:'bed_ug_forge',spots:[
    {s:'amb_d2_tick',every:[6,14],pitch:[0.85,1.15],vol:[0.5,1],burst:[1,3],burstGap:[0.4,1.5]},
    {s:'amb_d2_ember',every:[9,18],pitch:[0.9,1.1],vol:[0.6,1],pan:0.5},
    {s:'amb_d2_hiss',every:[25,45],pitch:[0.9,1.1],pan:0.5},
    {s:'amb_d2_hammer',every:[30,60],pitch:[0.97,1.03],far:0.8,burst:[2,3],burstGap:[1,1.3],first:8},
    {s:'amb_d2_whisper',every:[30,55],pitch:[0.9,1.1],far:0.6,pan:0.9},
    {s:'amb_d2_swell',every:[40,70],pitch:[1,1],pan:0.2,first:10,lively:1}]},
});

// Button names on the Sound showcase.
const AMB_LABEL={amb_chirp:'songbird',amb_crow:'crow',amb_creak:'signpost creak',amb_leaves:'gust in the leaves',
  amb_tw_crackle:'hearth crackle',amb_tw_anvil:'far anvil',amb_tw_dog:'dog barking',amb_tw_horse:'horse snort',amb_tw_door:'door opening',amb_tw_well:'well chain + bucket',
  amb_ww_owl:'owl',amb_ww_branch:'branch groan',amb_ww_twig:'twig snap',amb_ww_peck:'woodpecker',amb_ww_howl:'far wolf howl',amb_ww_raven:'raven',
  amb_gy_drip:'drip in the pool',amb_gy_lap:'water lapping',amb_gy_raven:'raven',amb_gy_gate:'iron gate',amb_gy_bell:'far chapel bell',amb_gy_soil:'soil shifting',
  amb_ch_ember:'ash-circle embers',amb_ch_finch:'garden bird',amb_ch_plop:'fish in the pond',amb_ch_bell:'fallen bell in the wind',amb_ch_chant:'far cult chant',
  amb_rt_drip:'muddy drip',amb_rt_trickle:'earth trickling',amb_rt_scurry:'claws skittering',amb_rt_clod:'clod falling',amb_rt_squeak:'tiny far squeak',
  amb_cy_drip:'stone drip',amb_cy_bones:'bones settling',amb_cy_draught:'cold draught',amb_cy_grind:'stone grind',amb_cy_pebble:'pebble bouncing',
  amb_d1_drip:'drip into water',amb_d1_lap:'water lapping',amb_d1_chain:'chain stirring',amb_d1_bell:'far muffled bell',amb_d1_chant:'far chant',
  amb_d2_tick:'metal cooling',amb_d2_ember:'ember pit',amb_d2_hiss:'pit hiss',amb_d2_hammer:'far hammer',amb_d2_whisper:'airy whispers',amb_d2_swell:'ritual swell'};
