// Town 1 (TB1 layout, owner picked Dec 14 17:47: today's cozy ring + a short street; draft 2 Nov 27 before that). Open since v0.168: the game starts here by the hearth and the crossroads gate leads in.
// Format: docs/map-format.md
'use strict';
MAPS.town1 = {
  name: 'Town 1', zone: [53, 113], tint: 'dusk', start: 'north', rules: '', startAt: [21, 8], // v0.168: you start (and wake) by the hearth, on the gate side
  wake: 'You wake by the hearth in Town 1.',
  enter: 'Town 1. Everyone you need is round the square.',
  // ED1: what crosses each border; everything else past the edge is closed wood (docs/map-format.md)
  edge: [['north',20,21,'road']],
  // THIN1 (owner Dec 20: "southeast, southwest of the castle. Thin those out a bit"): the woods past the edges spread out too
  edgeThin: [['west', -22, 53, 0.6, 0, 2.2], ['east', -22, 53, 0.6, 0, 2.2], ['south', -22, 63, 0.6, 0, 2.2]],
  // ED1: one for one with the crossroads: my tile x,y = their x+5,y+42 (js/join.js)
  join: [['north','crossroads',5,42]],
  tiles: [
    'jjjjjjjjjjjjjjWWW,,,ss,,,WWWjjjjjjjjjjjjjj',
    'v,,,bf,,,,b,,WW,,,,,ss,,,,,WW,,,,Tf,,T,,v,',
    ',,T,,,T,,,vT,W,,,,,,ss,,,,,,WWT,,,,,,,,,,f',
    'b,b,,,,,T,,WW,,,,,,,ss,,,,,,bWW,,,,T,,,vT,',
    'vb,,,,,,,,WWb,,,,,,,ss,,,,,,,,WW,,,,,,,,,,',
    'T,,T,,,,,,W,,,,,,,,,ss,,,,,,,,,W,,f,,Tv,,,',
    ',,,,,vT,,WW,,,,:::,,sssssss,,,,WW,,,,f,,f,',
    ',,,v,,,,,W,,,,,,::sssssssssjjjjjWT,,,,,,,f',
    'v,,,,,f,,W,,,,,,,ssssssss,,j,,,,W,,b,,T,b,',
    ',,,,,,,,,W,,,,,,,ssssssss,,j,,,,W,,,v,f,,T',
    'T,,T,bT,,W,,,,,,ssssssssss,j,,,,W,,,Tb,,,,',
    ',,,,,v,,,Wb,,:::ssssssssss,j,,,,WT,b,,,,,,',
    ',,,,,,,,,Wb,,::::ssssssss,,jQQjjW,,v,f,,,,',
    ',,,,,,,,TW,,,,,,,ssssssss,,,,,,bW,f,,bT,,,',
    ',,f,ff,,,W,,,,,,,:ssssss,,,,,,,,W,,,vb,,,T',
    'Tfb,T,,,,WW,::::::,:ss:,,,,,,,,WW,Tb,,v,,f',
    ',,,,,,b,,,W,::,,,,:::,:,,,,,,,,W,,,fbb,,,,',
    ',bT,,,T,,,WW,,,,,,,,,,:,,,,,,,WW,,,,fT,f,,',
    ',,,,,,,b,,,WW,,,,,:,,,::::,,,WW,vv,f,b,T,,',
    'Tfb,,,,,,T,,WW,,,,::,,,,,,,,WW,,,vTvb,,b,,',
    ',,bT,,,,,,,,,WW,:::,,,,,,,,WW,,,,,,f,,,,,,',
    'bv,,v,,,,,,,,,WWW,,,,,,,,WWW,,,T,,,,,,f,,,',
    'fv,,,ff,v,,T,,,,WWWWWWWWWW,,vbf,,,,v,v,,,T',
    'vT,,,b,T,,,,v,Tf,,,,,,,T,,,,Tb,,v,,,,,,,,,',
    ',,,,T,,,,vv,,,,,,T,,,,,,,,,,,,bv,,,T,,T,ff',
    ',,,,,,,,,,,v,f,b,,v,T,,,,,,,,,f,Tv,,f,,,,,',
    'bv,,,,,,,f,b,,b,f,,,,,,,vTbb,,,,,,b,,,,,,T',
    'v,,b,,,,,f,,f,Tvf,,,,,,,,,b,,,,,,,,,,,,vb,',
    'T,,,T,v,,,,,v,,,,,f,b,,,,vv,,,vT,,,,,b,T,,',
    ',,b,,,,T,,Tvb,b,f,TffT,,,,f,T,,f,,,T,,,,b,',
    ',,,,,,,vb,,,,,,fv,,,,,,,T,f,,,,,,b,,,b,,,T',
    ',vT,,,,,v,,,,,T,,b,b,,f,,,vv,,T,,,,,,,,,,,',
  ],
  things: `
# Town 1 (TB1, owner Dec 14): today's cozy ring, a short flagstone street from the gate to the square, every
# townsfolk with a yard of their own (Diablo-style: only places you use, no houses to fill). Before that, draft 2 (Nov 27): round and cozier. The town wall is a circle of stone (v0.153, owner: stone walls, not a log palisade), everyone stands round a round flagstone
# square a few steps from the hearth, worn paths to each door. The wizard keeps a stable and a paddock of horses beside
# his tower (why does a wizard sell horses? nobody knows). Wrapped in forest so the mirrored edge is woods.
# ED1 (owner, Dec 15: "exactly like Wolfwood"): the crossroads one for one past the north edge. There is one gatehouse now and it
# stands in the crossroads' map; this map starts right behind it. My first 3 rows are the crossroads' last 3, and I draw them.
# Dec 15: the map was cut 10 rows at the top (the old woods and second gatehouse), so older notes' rows are 10 too high.
exit north 20 0 to=crossroads land=26,41
# the hearth: start, rest, swap forks (what campfires do today)
obj campfire 20 10 half look=C
obj bench 18 13
obj bench 23 11
# south-west: the smith on a packed-dirt work yard; his barrels at its edge
obj forge 13 13
obj barrels 18 15
# east of the street: the bank (5x3, bigger and grander), a stone walk from his door to the square (ED1c, owner Dec 18: "actual stone leading up to the bank"; was a worn trail)
# COB1 (owner, Dec 19 01:10): the stone runs the bank's full width up to his steps (row 6, x 22-26), joined to the square
obj bank 22 3
# ED1b (Dec 18, audit: the bank was the only bare yard): his stores stacked by the east corner and a lamp post by his trail (a tile clear of the walls, mapcheck rule)
obj barrels 27 5 against   # owner, Dec 20 18:17: up against the bank (the stone lantern stood in front of them at 28,5)
obj lantern 28 6 look=B   # OLD1 (owner, Dec 20): the stone lantern beside the bank, by the end of his stone walk (was hung out west over it, 25,7)
# west of the square: the gem cutter's stall on a trodden patch, him under the lamppost (its moths give him away);
# Marrow the Peddler's wagon tucked in the corner between the tower and the gems (sell junk, buy orbs)
obj gem_table 14 10
obj wagon 11 6
obj lantern 13 9 w look=A   # STALL1 (owner, Dec 20: over the gem cutter, not the stall): hangs to the west, above his head
# south: the well (paths from the square and on to the herb garden, a nook to meet at); townhouse cut (owner)
obj well 19 17
# the garden (GARDEN1, owner, Dec 20: the fenced plot with the scarecrow), a worn path from the well to its gate
obj herb_garden 14 16 look=B
# north-west, beside the gate: the wizard's tower, taller, its door facing the square; he stands on the worn dirt
# below his door with his scrying orb beside him (main quest)
obj wizard_tower 15 3
obj orb_stand 18 5 against   # owner Dec 14 18:29: right beside his tower so it reads as his orb
# south-east: the wizard's stable (7x3, three stalls, heads out over the doors), his paddock east against the wall (your first mount comes from here)
obj stable 22 14
obj hay_bale 28 8
obj trough 30 11
# v0.190 (owner: the horses stood on each other and looked stuck): two horses (three was a crowd in a 4 x 4 paddock with
# the hay and the trough), room between them, clear of the trough and bale, and a shut farm
# gate in the paddock's front fence (two leaves, tiles 28-29 on the bottom rail, the trough moved aside so the way through is clear) so there's a way in and out
# v0.223 (mounts build): the new horses are bigger (35 long, owner OK'd), so the paddock grew a row north (rows 18-22
# inside, the space there was open grass) hay top-left, trough bottom-right (out of the gate's way), a horse in each of the other two corners.
critter horse 31.2 9.4
critter horse 29.2 11.3
# townsfolk (v0.158): each stands at their station; tap one for their service
npc smith 14.3 15.3
npc gems 13 10.9
npc bank 23.5 6.3
npc marrow 12.2 8.6
npc wizard 17.6 6.4   # v0.172 (owner): beside his orb on its left, feet on the same line (behind it read as standing on it)
npc stable 26.7 10.4   # SB1 (owner, Dec 14): the stable master, outside with the paddock horses by the west rail (grass between the square and the fence, off the paths); tap him for a horse
# life
critter crow 25.2 14.6 1 high
critter crow 15.3 12.4 1 high
critter moth 13.1 9 2
# the smith's dog sleeps in the warmth beside the forge, a tile clear of it and off the path to the door
critter dog 12.4 14.6
label 22 11 Hearth
label 14 12 Smith
label 24 2 Bank
label 15 9 Gems
label 11 5 Marrow
label 16 1 Wizard
label 25 13 Stable
`
};
