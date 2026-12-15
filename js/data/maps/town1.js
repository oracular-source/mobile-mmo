// Town 1 (TB1 layout, owner picked Dec 14 17:47: today's cozy ring + a short street; draft 2 Nov 27 before that). Open since v0.168: the game starts here by the hearth and the crossroads gate leads in.
// Format: docs/map-format.md
'use strict';
MAPS.town1 = {
  name: 'Town 1', zone: [53, 113], tint: 'dusk', start: 'north', rules: '', startAt: [21, 18], // v0.168: you start (and wake) by the hearth, on the gate side
  wake: 'You wake by the hearth in Town 1.',
  enter: 'Town 1. Everyone you need is round the square.',
  // ED1: what crosses each border; everything else past the edge is closed wood (docs/map-format.md)
  edge: [['north',20,21,'road']],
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
    'TTTTT,,TT,TT,,WWW,,,ss,,,WWW,,TTTTTTTTTTTT',
    'TTT,TT,TTTT,,WW,,,,,ss,,,,,WW,,,TTT,,,T,TT',
    'TTTTT,TTTT,,WW,,,,,,ss,,,,,,WW,,TTTTTTTTTT',
    'T,TTTTTTTT,WW,,,,,,,ss,,,,,,,WW,TTTTTTTTTT',
    'TTTT,T,,T,WW,,,,,,,,ss,,,,,,,,WW,,TTT,TTTT',
    ',T,T,TT,T,W,,,,,,,,,ss,,,,,,,,,W,TTTTTT,TT',
    ',T,T,TTT,WW,,,,:::,,ss,,:,,,,,,WW,TTTTT,T,',
    'TTTTT,,,,W,,,,,,::ssssss:,,jjjjjW,,TTTTTTT',
    'TT,TTTTT,W,,,,,,,ssssssss,,j,,,,W,TTTTTTT,',
    'TT,,TTT,,W,,,,,,,ssssssss,,j,,,,W,,TT,TTTT',
    'TTTT,TT,,W,,,,,,ssssssssss,j,,,,W,,TTT,,,T',
    'TT,TTTT,,W,,,:::ssssssssss,j,,,,W,,TTTTT,T',
    'TTTTT,T,,W,,,::::ssssssss,,jQQjjW,,TTTTTTT',
    'TTTTTT,T,W,,,,,,,ssssssss,,,,,,,W,TT,TTTTT',
    'TTT,TTTT,W,,,,,,,:ssssss,,,,,,,,W,,TTT,T,T',
    'TTT,TTTT,WW,::::::,:ss:,,,,,,,,WW,TTT,TTTT',
    ',,T,,TT,T,W,::beee:::,:,,,,,,,,W,TTTTTTT,T',
    ',TT,,TTTT,WW,,beee,,,,:,,,,,,,WW,T,TT,TTTT',
    ',TT,TT,TTT,WW,beee:,,,::::,,,WW,TT,T,TTT,,',
    'TTTT,T,T,T,,WW,eee:,,,,,,,,,WW,,,TTTTTTTT,',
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
# Town 1 (TB1, owner Dec 14): today's cozy ring, a short flagstone street from the gate to the square, every
# townsfolk with a yard of their own (Diablo-style: only places you use, no houses to fill). Before that, draft 2 (Nov 27): round and cozier. The town wall is a circle of stone (v0.153, owner: stone walls, not a log palisade), everyone stands round a round flagstone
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
obj bench 23 21
# south-west: the smith on a packed-dirt work yard; his barrels at its edge
obj forge 13 23
obj barrels 18 25
# east of the street: the bank (5x3, bigger and grander), a worn trail from his door to the square
obj bank 22 13
# west of the square: the gem cutter's stall on a trodden patch, him under the lamppost (its moths give him away);
# Marrow the Peddler's wagon tucked in the corner between the tower and the gems (sell junk, buy orbs)
obj gem_table 14 20
obj wagon 11 16
obj lantern 13 19
# south: the well (paths from the square and on to the herb garden, a nook to meet at); townhouse cut (owner)
obj well 19 27
# north-west, beside the gate: the wizard's tower, taller, its door facing the square; he stands on the worn dirt
# below his door with his scrying orb beside him (main quest)
obj wizard_tower 15 13
obj orb_stand 18 15 against   # owner Dec 14 18:29: right beside his tower so it reads as his orb
# south-east: the wizard's stable (7x3, three stalls, heads out over the doors), his paddock east against the wall (your first mount comes from here)
obj stable 22 24
obj hay_bale 28 18
obj trough 30 21
# v0.190 (owner: the horses stood on each other and looked stuck): two horses (three was a crowd in a 4 x 4 paddock with
# the hay and the trough), room between them, clear of the trough and bale, and a shut farm
# gate in the paddock's front fence (two leaves, tiles 28-29 on the bottom rail, the trough moved aside so the way through is clear) so there's a way in and out
# v0.223 (mounts build): the new horses are bigger (35 long, owner OK'd), so the paddock grew a row north (rows 18-22
# inside, the space there was open grass) hay top-left, trough bottom-right (out of the gate's way), a horse in each of the other two corners.
critter horse 30.6 19.7
critter horse 28.6 20.9
# townsfolk (v0.158): each stands at their station; tap one for their service
npc smith 14.3 25.3
npc gems 13.5 20.9
npc bank 23.5 16.3
npc marrow 12.6 18.6
npc wizard 17.6 16.4   # v0.172 (owner): beside his orb on its left, feet on the same line (behind it read as standing on it)
npc stable 26.7 20.4   # SB1 (owner, Dec 14): the stable master, outside with the paddock horses by the west rail (grass between the square and the fence, off the paths); tap him for a horse
# life
critter crow 25.2 24.6 1 high
critter crow 15.3 22.4 1 high
critter moth 13.5 19 2
critter moth 22.5 4 2
# the smith's dog sleeps in the warmth beside the forge, a tile clear of it and off the path to the door
critter dog 12.4 24.6
label 22 21 Hearth
label 14 22 Smith
label 24 12 Bank
label 15 19 Gems
label 11 15 Marrow
label 16 11 Wizard
label 25 23 Stable
`
};
