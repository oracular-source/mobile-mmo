// Crossroads (outside Town 1's gate), levels 1-3 (the Marsh's 5-6 beetles and Ironshell 7 to come back for, XP1/PN1): the hub of Zone 1. Roads to the graveyard (west), Wolfwood (north),
// the rat tunnel's sinkhole (east), Town 1 (south), and a steep path north-east up to the Ruined Chapel's east gate. Format: docs/map-format.md. Check: python3 tools/mapcheck.py js/data/maps/*.js
'use strict';
MAPS.crossroads = {
  // v0.177 seamless borders: the light fades toward the graveyard's moonlight near the west edge
  blend: [['north','wood',12],['west','moonlit',12]],
  levels: [1, 3], // shown on the map when you tap a way in (js/minimap.js)
  name: 'Crossroads', zone: [50, 69], tint: 'dusk', start: 'south', rules: '', wade: 1, startAt: [25, 37], // the creek: walk in, but slowly (v0.64)
  enter: 'You stand at the crossroads outside Town 1. Roads run off in every direction.',
  // ED1: Wolfwood one for one past the north edge (my tile x,y = their x+31,y+45) and the graveyard past the west edge (their
  // x+45,y+5; my first 3 columns are its last 3). The north one starts at 0: the corner is graveyard (docs/map-format.md, js/join.js)
  edgeThin: [['north', 33, 70, 0.6, 0, 2.2], ['west', 39, 66, 0.6, 0, 2.2], ['east', -22, 66, 0.6, 0, 2.2]],   // THIN1: the closed wood past the east edge spread out too
  join: [['west','graveyard',45,5],['north','wolfwood',31,45,0],['south','town1',-5,-42,0]],
  // ED1: what crosses each border; everything else past the edge is closed wood (docs/map-format.md)
  edge: [['north',24,26,'road',[[0,0],[4,0],[14,-9]]],['south',25,26,'road'],['west',30,31,'road'],['west',16,18,'water',[[0,0],[5,0],[14,-5]]],['east',5,6,'water',[[0,0],[4,0],[14,3]]]],
  tiles: [
    ',,,f,,vfnnnnnnvn,vnnnnnn:==nvnvnfFfFfnn,,nnvTv,T',
    'v,f,Tf,F,,FfnfTvnFvFnFvv:==n,,fnvnnnnnnFnTfnnn,n',
    'v,,v,,,,,,,,fnfnnnn,nnf,:==,n,nnnfnnnTnf,nnnnn,n',
    'T,f,,,~~~~,,,vF,,F,,,f,,:==,n,nvv,T,,,fb,,,F,,,,',
    'v,,,~~~~~~~,,,,F,v,f,,Fvb==,,,bT,,,,b,,v,n,,,,,T',
    ',T,,~~~~~~~~,vf,bFf,T,v,,==,,,,,,,v,vF,nT,,,,T~~',
    ',,,,,~~~~~~,,,,,,,,,,f,,,==,T,,nv,Fn,,f,,,~~~~~~',
    ',,f,,,,,v,,,,,T,,,n,,bf,,==,,,T,,,,,,,,~~~~~~~,,',
    'f,,T,,,,,Tf,,,Fvv,,F,,,,,==,,,b,,,,~~~~~~~,,,,,,',
    'v,,,,,T,b,,,,,,,,TF,,,,,,==,,,~~~~~~~~~,,,,,T,,,',
    ',,,,,,,,,,,,,,,,,,ww,,,,,HH~~~~~~~~,,,,,b,,,,,T,',
    ',T,,,,,,,,,,,,w,,,,w,~~~~HH~~~,,,,,,T,,,fT,,f,,v',
    ',,,,,,,,,,w,w,wwww~~~~~~~==,,,,,,b,,ff,,,,,,ffb,',
    ',,,,w,w,w,,www~~~~~~~,T,,==,,T,,,v,,,,~~~~w,,O,f',
    'wwww,,www~~~~~~~~~,,,,,,,==,,,,,,f,Tw~~~~~~vv,T,',
    ',T,w~~~~~~~~~~wwww,,,,,,,==,,,,,T,,f,~~~~~wv,v,,',
    '~~~~~~~~~w,,ww,,,,,,bb,,,==,,,,,,f,f,w~~~w,vv,v,',
    '~~~~wwwww,,,,,,,T,vT,,,T,==,,,T,,,T,f,,f,,:,,O,T',
    'wwwb,,,,,,,,,,,,bb,,f,,,,==,,,,f,,,fb,,,,,:,bb,,',
    ',,,,,,,T,ffT,,T,,,,,,,,,,==,,,,,,,,,T,,,,:,,T,,,',
    ',T,,,v,,f,,,,,,,,b,,,,,,,==,,,,v,T,,,,,,:,,,b,vb',
    ',,,b,,,,,,,,Tv,,Tb,,T,,T,==,,,Tf,,,b,,,:,,,,,,,T',
    ',,,,,T,,,,,,,,,,,,,,,,,,,==,,,,,,,,,,,,:,,,,r,,f',
    ',,,,,,,,,,,,,,,f,,,,,,,,,==,T,,,,,,,:,:,,,,,,,,,',
    ',v,,,f,,,,,,,TvT,T,,,,,,,==,,,,,,::::,,,,,,,r,,T',
    ',,,,,,,,,,,,,,,b,,,,,,,,,==,,,:::::::,,,,,,,,,v,',
    'f,,,b,fTt,,,T,,,T,,,,,,T,===::::::,,,,r,,,,,,T,,',
    ',,,,,,,,,,,,,,,,,,,,,,,,,===:::,,,,,,,,,,,,,,ffv',
    ',,,,,,,,,v,T,,,,,,,,========,,,,b,,,,f,,,,,,T,,,',
    ',,,,,,,,,,,,,,=============,,,,,,,,T,v,v,,,fv,,T',
    '=====================,,,,==,,,,,,,,,,,T,,,,,,T,,',
    '===============,,,,,,,,,,==,,f,T,,,,,,,,v,,,,b,,',
    ',,,,,,,,,:,,,,,,,,,,f,T,,==,,,,f,vTf,ff,vf,v,,,,',
    ',,,,,,T,:,,,,,,,,,,,f,,,,==,,,,,f,,,,f,,T,,T,,,T',
    ',,,,,,,,:,,,,,,,,,T,,,,T,==,,,,,,,,,T,,,,bv,,,,,',
    ',T,,,t,:,,,T,,,,,b,v,,,,,==,,T,,,,,,,,,,,,v,v,T,',
    ',,v,,,:,,,,,,,,,,,b,,,,,,==,,,,,,,,,,b,T,,,Tf,,v',
    ',,f,,,:,,,T,,,,,,,,vT,,,,==,,,,,,,,,,,b,,,,,,,,,',
    ',,,b,:,,,,,,,,,,,,,b,,,,,==,,T,,,,,,vTv,,,,,,,T,',
    'T,f,,,,,TffT,,T,,Tb,f,,,,==,,,,,T,v,b,,fT,fT,f,,',
    ',,,,,,,,,,,,,,,,,b,,,,,,,==,,,,,,,,,v,,,v,,v,v,,',
    'v,,,b,,,,bf,,,,,,,,,,WW,,==,,WW,,f,,,,,,,,,,f,ff',
    'TTjjjjjjjjjjjjjjjjjWWW,,,ss,,,WWWjjjjjjjjjjjjjjj',
    'TTTTTv,,,bf,,,,b,,WW,,,,,ss,,,,,WW,,,,Tf,,T,,v,T',
    'T,TTT,,T,,,T,,,vT,W,,,,,,ss,,,,,,WWT,,,,,,,,,,f,',
  ],
  things: `
# v0.190 (owner: no rod standing up on its own): Old Wick fishes the creek from its north bank, water to his right and in
# front; tap him and he talks (one of his lines points to Ironshell's pond, out past the Marsh in the north-west).
npc fisher 34.8 8.85
obj fisher_kit 33 8   # v0.193: his bucket (a fish poking out) and a closed tackle box beside him
# v0.183 seamless border with the graveyard (owner: one or two staggered hints, not a forest of them): two dead trees by the
# west road, one each side, a few steps in from the edge (tiles 8,26 and 5,35). The edge itself matches the graveyard's.
obj campfire 20 25 look=A
obj signpost 27 29
obj sinkhole 39 22
obj lantern 37 24 look=C   # v0.64: moved to the path side (it boxed you in north of the sinkhole)
obj lantern 4 28 look=A   # v0.123 (love pass X1): a lantern on a post marks the road west to the graveyard (was a lone torch; ED1: 2 tiles further in, so its glow isn't cut at the border)
# ways in and out
exit south 25 44 to=town1 at=north land=21,2.5   # ED1 (owner, Dec 15): one for one; you cross two steps inside the gate, on the same tile
exit west 0 30 to=graveyard
exit west_creek 0 18 to=graveyard   # ED1: you can wade across too, the picture carries on there (js/join.js)
# ED1 entrance pass (Dec 14): the last rows share Wolfwood's trees and floor; the road wears to dirt on its west side so it's as
# wide as Wolfwood's where they meet, and you step out on the same line. A wolf's tracks come up from the creek onto the
# road (the same tracks leave it again in Wolfwood, by the bones of a deer).
exit north 26 0 to=wolfwood land=57,45.5
exit sinkhole 38 23 to=rat_tunnel at=mouth rim   # PIT1 (owner, Dec 18): walk into the hole from any side, or tap it; this tile is where you climb back out
# by the town road: the easiest rats
spawn rat 1 21 37
spawn rat 1 29 33
spawn rat 1 20 33
# west road toward the graveyard
spawn rat 1-2 13 37
spawn rat 3-4 6 24   # XP1 (owner, Dec 14): a level check by the graveyard road, it gets more dangerous that way
# The Marsh is beetle country (PN1, owner Dec 14): small beetles (2-4) on its road side, the 5-6 beetles deeper in at the
# far north-west (moved from the north-east creek), and Ironshell's glade behind the trees past them.
# Owner (Dec 14 16:48): too many beetles, a third cut (11 -> 7): 3 small by the road, the 4 big ones deeper in.
spawn beetle 3-4 13 10
spawn beetle 3-4 16 11
spawn beetle 5-6 3 10   # owner (Dec 14 16:12): four big beetles, room to roam
spawn beetle 5-6 8 10
spawn beetle 5-6 4 13
spawn beetle 5-6 8 13
# east of the crossing, toward the sinkhole
spawn rat 2 33 30
spawn rat 2-3 37 28
# along the creek and the north road
spawn beetle 2-3 22 8
# round the sinkhole
spawn rat 2-3 41 26
spawn rat 2-3 43 11
# Owner (Nov 20): more mobs in the little pockets in the trees, a bit of danger for new players without overrunning them.
spawn rat 3 9 22   # XP1 level check
spawn rat 1-2 11 24
spawn rat 1-2 15 34
spawn rat 3-4 5 20   # XP1 level check
spawn rat 1-2 33 35
spawn rat 1-2 31 37
spawn rat 2-3 42 31   # THIN1 (owner, Dec 20 17:20): rats out in the opened woods
spawn rat 1-2 36 31   # THIN1 (owner, Dec 20 17:20): rats out in the opened woods
spawn rat 2-3 14 21   # THIN1 (owner, Dec 20 17:20): rats out in the opened woods
spawn rat 2-3 44 21   # v0.212: moved out of Ironshell's glade
# XP1 (owner, Dec 14): more spots to train (the 5-6 beetles moved to the Marsh with Ironshell, PN1)
# small stories and wear (heart pass, v0.59)
obj town_gate 23 38   # v0.168: a stone gatehouse in a stone wall (matches Town 1's wall), gate open; v0.172: 6 x 4 footprint, the same gatehouse as in Town 1, walk through the arch
obj wagon 11 32
obj fallen_log 19 27 look=A   # OLD1 (owner, Dec 20): the mossy log by the campfire
fog 3 10 17 8
# critters: moths at every light, crows on the signpost and the wagon, frogs on the creek banks, an owl over the
# crossing, fireflies over the marsh, rabbits in the meadows that bolt for the trees
critter moth 20.5 25.4 3
critter moth 37.6 24.0 2
critter moth 23.6 40.2 2
critter moth 28.4 40.2 2
critter moth 4.5 28.3 2
critter crow 27.6 28.0 1 high
critter crow 12.6 31.9 1 high
critter crow 15.5 29.6
critter crow 31.4 27.8
critter frog 30.5 11.6
critter frog 39.5 9.6
critter frog 18.5 14.4
critter frog 9.5 16.6
critter frog 4.5 17.6
critter owl 28.5 21.5   # higher in its birch since the taller trees (TREE1)
critter firefly 8 13 6
critter firefly 15 12.5 5
critter firefly 33 8 4
critter rabbit 9.5 22.5
critter rabbit 33.5 34.5
critter rabbit 14 36.5
critter rabbit 39.1 18.4
# CRIT2 (draft, ?crit2=1): a rabbit pair by the flowers at the east edge, a doe on the deer trail, an owl on the bare oak beside it
critter rabbit 41.6 36.1 crit2
critter rabbit 42.6 36.6 crit2
critter deer 3.4 36.6 crit2
critter owl 5.4 34.3 crit2
# secret: a chest at the end of a deer trail in the south-west woods
chest 5 38
# Ironshell (v0.132, owner, Nov 27): the big mossy beetle, always home (a named, not a rare).
# PN1 (owner, Dec 14 15:45): his old glade by the north-east creek sat right by Gnawbone's sinkhole and that side was crowded,
# so he lives in the Marsh now: a big open pond glade in the far north-west (Dec 14 16:12, owner: bigger, more open, pond
# full of life), behind a tree line with two wide worn gaps (x 4-6 and 11-13), past four 5-6 beetles with room to roam. The north-east pond stays as plain scenery (fish, frogs, fireflies).
named ironshell 7 12 4   # XP1: harder than Gnawbone, a level 7 named to come back for
critter fishjump 39.5 14.6   # the north-east pond: fish still jump
critter frog 43.6 14.7
critter frog 36.6 15.4
critter frog 41.4 17.3
critter firefly 40 14 3
# Ironshell's pond in the Marsh (owner, Dec 14 16:12: bigger and full of life, like the old one)
critter fishjump 6.5 4.6
critter fishjump 9.2 5.4
critter frog 3.5 4.6
critter frog 12.5 5.6
critter frog 5.4 7.2
# FROG1 (owner, Dec 14): the pond's north-east bank frog sits on its own rock, half in the water: it jumps in when you come
# close and crawls back out once you've gone. Still six frogs round the pond (17:24: ten was too lively).
obj frog_rock 10 4
critter frog 10.45 3.94 1 rock
critter firefly 7 4 6
# Owner (Dec 14 17:02): more frogs, homey like his old glade by the creek (17:24: ten was too lively, six round the banks), and marsh gas
# bubbling up and popping in the pond (the only bubbling sound in the crossroads now).
critter frog 4.6 3.4
critter frog 11.5 6.6
critter bubbles 7.5 4.8 3
label 24 24 Crossroads
label 40 19 Sinkhole
label 25 9 Old bridge
label 11 11 Marsh
`
};
