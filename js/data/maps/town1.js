// Town 1 (map chat, draft 2 Nov 27): round and cozier, with the wizard's stable. Open since v0.168: the game starts here by the hearth and the crossroads gate leads in.
// Format: docs/map-format.md
'use strict';
MAPS.town1 = {
  name: 'Town 1', zone: [53, 113], tint: 'dusk', start: 'north', rules: '', startAt: [21, 18], // v0.168: you start (and wake) by the hearth, on the gate side
  wake: 'You wake by the hearth in Town 1.',
  enter: 'Town 1. Everyone you need is round the square.',
  tiles: [
    'TTTTTTTTTTTTT,TTT,TT==,TTTT,TTTTTTTTTTTTTT',
    ',TTTT,TT,TTTTTTTTT,T==TT,,TTTTT,,TTTTTTTTT',
    'TTT,TTT,,,TTT,,TTTTT==TTTT,TTTTT,T,,TTTTTT',
    'TTTTTTTTT,TTTTTT,,TT==TT,TT,TTTTT,,TTTTTTT',
    'TT,,,,,TTTTTTTTT,T,,==,TTTT,,TT,TT,,TTT,T,',
    ',TT,TTTT,,T,,TTTTT,T==T,,TTTTTTTT,TTT,T,TT',
    'TTTTT,TTTTTTT,TTTT,,==,,TTTTTTT,T,,TT,,TTT',
    'TTTT,,TTTT,,T,TT,,,,==,,TTTTTTTTT,,,TTTTTT',
    'T,,TT,TTTTTTT,T,,,,,==,,,,TTTTTTTTTTTTTTTT',
    'TTTT,T,TT,TTT,,,WW,,==,,WW,,TTTTTTTTT,,TTT',
    'TTTTT,,TT,TT,,WWW,,,==,,,WWW,,TTTTTTTTTTTT',
    'TTT,TT,TTTT,,WW,,,,,==,,,,,WW,,,TTT,,,T,TT',
    'TTTTT,TTTT,,WW,,,,,,==,,,,,,WW,,TTTTTTTTTT',
    'T,TTTTTTTT,WW,,,,,,,==,,,,,,,WW,TTTTTTTTTT',
    'TTTT,T,,T,WW,,,,,,,,==,,,,,,,,WW,,TTT,TTTT',
    ',T,T,TT,T,W,,,,,,,,,==,,,,,,,,,W,TTTTTT,TT',
    ',T,T,TTT,WW,,,,:::,,ss,,:::,,,,WW,TTTTT,T,',
    'TTTTT,,,,W,,,,,,,,ssssss,,,jjjjjW,,TTTTTTT',
    'TT,TTTTT,W,,,,,,,ssssssss,,j,,,,W,TTTTTTT,',
    'TT,,TTT,,W,,,,,,,ssssssss,,j,,,,W,,TT,TTTT',
    'TTTT,TT,,W,,,,,:ssssssssss,j,,,,W,,TTT,,,T',
    'TT,TTTT,,W,,,,:,ssssssssss,j,,,,W,,TTTTT,T',
    'TTTTT,T,,W,,,,,,,ssssssss,,j,,,,W,,TTTTTTT',
    'TTTTTT,T,W,,,,,,,ssssssss,,jQQjjW,TT,TTTTT',
    'TTT,TTTT,W,,,,,,,:ssssss,,,,,,,,W,,TTT,T,T',
    'TTT,TTTT,WW,,,,,,:,:ss:,,,,,,,,WW,TTT,TTTT',
    ',,T,,TT,T,W,,,,,,::,,,:,,,,,,,,W,TTTTTTT,T',
    ',TT,,TTTT,WW,,,,,:,,,,:,,,,,,,WW,T,TT,TTTT',
    ',TT,TT,TTT,WW,,,,,,,,,::::,,,WW,TT,T,TTT,,',
    'TTTT,T,T,T,,WW,,,,,,,,,,,,,,WW,,,TTTTTTTT,',
    ',,TTTTTTTTT,,WW,,,,,,,,,,,,WW,,T,TTTTTTTT,',
    'TTT,TT,T,TT,,,WWW,,,,,,,,WWW,,TT,T,T,TTT,T',
    'TTTTTTTTTTTTTT,,WWWWWWWWWW,,TTTTTTTTTTT,TT',
    'TT,,TTTTT,T,T,TT,,,,,,,,,,T,TT,,TT,,TT,T,T',
    ',T,TT,,TTTTTTTT,TTT,,,,TTTTTTTTTTTTTTTTTTT',
    'TTTTTTTTTTTTTT,T,,T,T,T,,T,,TTTT,T,TT,TTTT',
    'TTT,T,T,TTTT,TT,T,TT,T,TTTTTTT,TT,TTTTTTTT',
    'T,TTTTTTTTTTTTTTT,TTTT,,TTTTTTTT,TT,TTTTTT',
    'TT,TTTTT,TTTT,,TT,TTTTTTTTTTT,TTTT,TTT,T,T',
    'TTT,TT,TT,TTT,T,T,TTTTTTT,TTT,TTTTTTTTTTT,',
    ',,T,,,TTTT,,T,TTTTTTTTTTTTTT,T,TTTTTTTTT,T',
    ',TTTT,TTT,TTT,T,TTTTTTT,T,TTTT,T,TTT,TT,TT',
  ],
  things: `
# Town 1 DRAFT 2 (owner, Nov 27): round and cozier. The town wall is a circle of stone (v0.153, owner: stone walls, not a log palisade), everyone stands round a round flagstone
# square a few steps from the hearth, worn paths to each door. The wizard keeps a stable and a paddock of horses beside
# his tower (why does a wizard sell horses? nobody knows). Wrapped in forest so the mirrored edge is woods.
# v0.172 (owner: the gate a couple of steps out, 1:1 with the crossroads, no long walk): the same gatehouse sits in the town wall;
# walk into its arch and you step out just north of the crossroads gate
obj town_gate 18 6
exit north 20 7 to=crossroads land=26,37.2 lit
exit north2 21 7 to=crossroads land=26,37.2
# the hearth: start, rest, swap forks (what campfires do today)
obj campfire 20 20 half
obj bench 18 23
obj bench 23 23
# north-west: the smith; his barrels by the road
obj forge 14 14
obj barrels 18 14
# north-east: the bank
obj bank 25 14
# west: the gem cutter's table (enchanting) and Marrow the Peddler's wagon (sell junk, buy orbs)
obj gem_table 11 17
obj wagon 11 20
obj lantern 14 19
# south-west: a townhouse and the well
obj townhouse 13 23
obj well 15 27
# south, facing the gate across the square: the wizard's tower, his scrying orb on the square's edge (main quest)
obj wizard_tower 19 28 half
obj orb_stand 20 24 half
# south-east: the wizard's stable, and his paddock against the town wall (your first mount comes from here)
obj stable 23 25
obj hay_bale 28 18
obj trough 30 22
# v0.190 (owner: the horses stood on each other and looked stuck): two horses (three was a crowd in a 4 x 4 paddock with
# the hay and the trough), room between them, clear of the trough and bale, and a shut farm
# gate in the paddock's front fence (two leaves, tiles 28-29 on the bottom rail, the trough moved aside so the way through is clear) so there's a way in and out
# v0.223 (mounts build): the new horses are bigger (35 long, owner OK'd), so the paddock grew a row north (rows 18-22
# inside, the space there was open grass) hay top-left, trough bottom-right (out of the gate's way), a horse in each of the other two corners.
critter horse 30.6 19.7
critter horse 29.0 21.6
# townsfolk (v0.158): each stands at their station; tap one for their service
npc smith 15.5 16.8
npc gems 12.6 18.7
npc bank 25.3 16.8
npc marrow 15.3 21.6
npc wizard 19.9 24.9   # v0.172 (owner): beside his orb on its left, feet on the same line (behind it read as standing on it)
# life
critter crow 25.2 24.6 1 high
critter crow 15.3 22.4 1 high
critter moth 14.5 19 2
critter moth 22.5 4 2
# the smith's dog sleeps in the warmth beside the forge, a tile clear of it and off the path to the door
critter dog 12.6 15.9
label 22 21 Hearth
label 15 13 Smith
label 26 13 Bank
label 11 16 Gems
label 11 19 Marrow
label 20 33 Wizard
label 24 24 Stable
`
};
