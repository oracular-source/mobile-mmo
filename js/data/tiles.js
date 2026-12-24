// Tile and object tables for text maps (js/data/maps/*.js). Numbers and names only. Format: docs/map-format.md
'use strict';
const MAPS={}; // each js/data/maps/*.js file adds one map here
// One character per tile. walk: 1 = you can stand on it. tags group tiles for the rules the checker runs.
const TILESET = `
char name        walk color   tags
,    grass        1   #2f3d26 living ground
.    dead_grass   1   #3b3a2c dead ground
:    dirt_path    1   #77623f path ground
=    road         1   #8f7650 path ground
m    mud          1   #2c2820 low ground
w    marsh        1   #27403b low slow ground
~    water        0   #1d3a4b water
T    tree         0   #1f3a22 living tree
t    dead_tree    0   #4a4036 dead tree
b    bush         0   #25381f living
x    dead_bush    0   #3e3428 dead
+    grave        0   #8d8692 grave
o    dug_grave    0   #2a2018 grave
#    iron_fence   0   #2b2a35 border
G    gate         1   #6b5a3a border path ground
/    broken_fence 1   #3b3a2c border ground
g    fence_grate  0   #1d3a4b border water
r    rubble       0   #6b6470 rubble
X    rock         0   #15131a wall
_    floor        1   #34303d floor ground
B    bones        0   #b9b0a0 rubble
C    coffin       0   #4a3c30 grave
^    stairs       1   #0b0a0f exit ground floor
H    bridge       1   #6a5038 path ground
d    cave_dirt    1   #3a3128 ground floor cave
u    dirt_slope   1   #4a3e30 exit ground floor cave
E    earth_wall   0   #1c1712 wall cave
h    rat_hole     0   #1c1712 wall cave hole
p    dirt_pile    0   #4a3a2c rubble cave
F    fir          0   #1a2e26 living tree
n    needles      1   #3a3a2a ground
v    moss         1   #34452c living ground
k    blight       1   #4e4c48 dead ground
f    fern         1   #2e4a2a living ground
O    boulder      0   #4a4a48 wall
a    ash          1   #4a4644 ground
q    gravel       1   #5e5a52 path ground
s    flagstone    1   #5c5862 path ground floor
W    stone_wall   0   #57535c border wall
P    pillar       0   #6e6a74 wall
e    herbs        1   #3e5432 living ground
Y    pew          0   #5a4230 furniture
z    flood        1   #24323c low slow floor ground flood
N    bone_niche   0   #2a2630 wall
V    steps        1   #4a4652 path floor ground
K    ember_pit    0   #5a2414 pit
L    palisade     0   #5a4030 border wall
Z    drained      1   #2a2f36 floor ground
j    rail_fence   0   #7a5a3a border
Q    rail_gate    0   #8a6a4a border
`;
// Objects with a footprint (w x h tiles, top-left at x y). blocks: 1 = solid. on: tag every footprint tile must have.
// clear: tiles of open ground kept around it. door: side that must touch open ground (S = bottom middle, - = none).
// light: radius in tiles, for breadcrumb checks and the render.
const OBJECTS = `
kind         w h blocks on     clear door light
bell_tower   3 3 1      ground 1     S    0
crypt_mouth  5 3 1      ground 1     S    3
shack        4 3 1      ground 1     S    0
mausoleum    3 2 1      ground 1     S    0
dead_oak     2 2 1      ground 1     -    0
statue       1 1 1      ground 1     -    0
torch        1 1 1      ground 0     -    4
sconce       1 1 0      wall   0     -    3
lantern      1 1 1      ground 0     -    3
candle       1 1 0      ground 0     -    2
candlestand  1 1 0      floor  0     -    2
cart         2 1 1      ground 0     -    0
throne       3 2 1      floor  1     S    0
brazier      1 1 1      floor  0     -    4
campfire     1 1 1      ground 1     -    4
signpost     1 1 1      ground 0     -    0
sinkhole     4 3 1      ground 1     -    0
burrow       2 2 1      ground 1     -    0
light_shaft  1 1 0      floor  0     -    4
gnaw_pile    2 2 1      floor  1     -    0
giant_tree   4 4 1      ground 1     S    0
tunnel_mouth 3 2 1      ground 1     S    2
hill_face    9 6 1      ground 0     -    2
lean_to      3 2 1      ground 1     S    0
firepit      1 1 1      ground 1     -    0
drying_rack  2 1 1      ground 0     -    0
trap         1 1 0      ground 0     -    0
boar_cave_mouth 4 2 1   ground 1     S    0
boar_cave_path 4 1 0    ground 0     -    0
earth_pillar 2 1 1      floor  0     -    0
cave_boulder 2 1 1      floor  0     -    0
straw_bed    3 1 0      floor  0     -    0
straw_nest   2 1 0      floor  0     -    0
cave_daylight 1 1 0     floor  0     -    3
fallen_log   3 1 1      ground 0     -    0
herb_garden  4 4 1      ground 0     -    0
stump        1 1 1      ground 0     -    0
sunbeam      1 1 0      ground 0     -    3
foxfire      1 1 0      ground 0     -    1
hunter_remains 2 1 0    ground 0     -    0
saw_log      3 1 1      ground 0     -    0
log_stack    2 1 1      ground 0     -    0
firewood     2 1 1      ground 0     -    0
deer_bones   2 1 0      ground 0     -    0
camp_kit     1 1 0      ground 0     -    0
toadstools   1 1 0      ground 0     -    0
wolf_tracks  3 3 0      ground 0     -    0
game_rack    1 1 1      ground 0     -    0
chop_block   2 1 1      ground 0     -    0
chapel       7 9 1      ground 1     S    3
fallen_bell  2 2 1      ground 1     -    0
ash_circle   3 3 0      ground 0     -    1
shrine       2 1 1      ground 1     S    3
censer       1 1 1      ground 0     -    2
hung_censer  1 1 0      ground 0     -    2
banner       1 1 0      wall   0     -    0
bedroll      1 1 0      ground 0     -    0
sleep_rolls  3 2 0      ground 0     -    0
torn_canvas  3 2 0      ground 0     -    0
canvas_pole  1 1 1      ground 0     -    0
painted_eye  2 1 0      wall   0     -    0
paint_bucket 1 1 1      ground 0     -    0
prayer_ring  5 4 0      ground 0     -    0
robe_line    5 2 0      ground 0     -    0
line_pole    1 1 1      ground 0     -    0
cot          1 1 1      ground 0     -    0
flowers      1 1 0      ground 0     -    1
shovel       1 1 0      ground 0     -    0
fresh_dig    3 1 1      ground 0     -    0
barrow       1 1 1      ground 0     -    0
pine_box     2 1 1      ground 0     -    0
ground_lantern 1 1 0    ground 0     -    2
wagon        3 2 1      ground 0     -    0
fishing_rod  1 1 0      ground 0     -    0
town_gate    6 4 1      ground 0     -    3
well         2 2 1      ground 1     -    0
book_pyre    1 1 1      ground 0     -    2
torn_banner  1 1 0      ground 0     -    0
pack         1 1 0      ground 0     -    0
altar        4 1 1      floor  1     -    2
window       1 1 0      wall   0     -    3
table        3 1 1      floor  0     -    0
cage         2 2 1      floor  0     -    0
bell_mold    2 2 1      floor  1     -    0
smashed_coffin 2 1 1      floor  0     -    0
open_coffin  2 1 1      floor  0     -    0
loot_sack    1 1 0      floor  0     -    0
robber_remains 2 1 0    floor  0     -    0
skull_pile   1 1 1      floor  0     -    0
mourner_shrine 1 1 1    floor  0     -    2
slab         2 1 1      floor  0     -    0
urn          1 1 1      floor  0     -    0
feast_table  3 1 1      floor  0     -    1
weapon_rack  1 1 1      floor  0     -    0
crown_shards 1 1 0      floor  0     -    0
cobweb       1 1 0      floor  0     -    0
candlestick  1 1 0      floor  0     -    0
king_banner  1 1 0      wall   0     -    0
coffin       1 2 1      floor  0     -    0
sarcophagus  2 2 1      floor  0     -    0
bone_wall    1 1 1      floor  0     -    0
carpet       2 6 0      floor  0     -    0
gnawed_bones 1 1 0      floor  0     -    0
glow_caps    1 1 0      floor  0     -    1
rat_tracks   1 1 0      floor  0     -    0
stalagmite   1 1 1      floor  0     -    0
forge        4 2 1      ground 1     -    3
bank         5 3 1      ground 1     -    1
townhouse    4 3 1      ground 1     -    1
wizard_tower 3 3 1      ground 1     -    0
orb_stand    1 1 1      ground 0     -    2
gem_table    2 1 1      ground 0     -    2
stable       7 3 1      ground 1     S    2
hay_bale     1 1 1      ground 0     -    0
trough       2 1 1      ground 0     -    0
fisher_kit   1 1 0      ground 0     -    0
barrels      1 1 1      ground 0     -    0
bench        2 1 1      ground 0     -    0
hitching_post 3 1 1     ground 0     -    0
frog_rock    1 1 1      water  0     -    0
`;
// Objects that are only partly solid (v0.86, owner: "invisible walls behind the tree"). One row per footprint row, top to
// bottom, '#' = solid. Objects not listed are solid on their whole footprint when blocks = 1. The giant tree's trunk and
// root flare stand on its bottom rows; the rest of its footprint is open ground behind the trunk that you can walk on
// (the tree fades while you're behind it).
const OBJECT_SOLID = {
  // the town gatehouse (v0.172): towers and the wall either side of the arch are solid, the passage (middle two tiles) is open
  town_gate: ['##..##', '##..##', '##..##', '##..##'],
  giant_tree: ['....', '....', '.##.', '####'],
  // the crypt tunnel's hillside in Wolfwood (v0.118, owner's pick D): a rounded rock face, the mouth in its south face
  hill_face: ['.........', '.........', '...###...', '.#######.', '.########', '.#######.'],
};


// Hitboxes that match what you see (HB1, owner Dec 14: "hitboxes feel clunky"). Collision is a grid of 4 px cells (HIT_CELL),
// not whole 16 px tiles. Boxes are [x0, y0, x1, y1) in pixels: inside a tile for TILE_HIT, from an object's drawn top-left
// (its tile corner plus any half-tile shift) for OBJECT_HIT. A tile or object not listed stays solid on its whole square.
const HIT_CELL = 4;
const TILE_HIT = {
  // Trees, firs, dead trees and bush clumps block only the trunk at the foot; you walk behind the crown (it fades). A tree
  // with blocked ground on all four sides (inside a stand) stays a whole-tile hidden wall, so the edge of a thick wood is
  // one trunk deep and you can't wander into it (owner's rule).
  T: {trunk: [5, 9, 11, 16]}, F: {trunk: [5, 9, 11, 16]}, t: {trunk: [5, 9, 11, 16]}, b: {trunk: [3, 7, 13, 16]},
  x: 'none',              // dead bush: a tuft of twigs, walk over it
  B: 'none',              // small bone piles lie flat on the floor: walk over them
  '+': [4, 8, 12, 16],    // gravestone: a small spot at the foot of the stone
  P: {base: [3, 6, 13, 16], col: [4, 12]}, // pillar: its base; in a north-south colonnade the whole line (col: the shaft's width)
  j: 'rail', Q: 'rail',   // fence and gate: just the rails (a thin band along the run)
};
const OBJECT_HIT = {
  // Buildings: solid on their whole ground footprint, as wide as the walls are drawn; only the roof drawn above the
  // footprint is walk-behind (it fades). Buildings not listed (townhouse, bank, stable...) fill their footprint.
  wizard_tower: [[6, 0, 42, 48]],                     // the round tower only (it stands 6 px in from each side of its footprint)
  shack: [[0, 0, 64, 48], [-4, 36, 0, 48]],           // the hut, plus the rain barrel at its left corner
  // The smith's forge is an open shed on posts (AWN1, owner Dec 16): the hearth and left post, the right post and quench barrel.
  // Between them you walk in under the awning, front to back.
  forge: [[0, 8, 24, 32], [56, 20, 64, 32]],
  // The boar cave mouth (BOAR1, take C): the hillside and hole fill the footprint; the rock shoulder spills 16 px past its
  // left side (and its fallen chunks a little lower), so that rock is solid too. The way in is the open tile below the hole.
  boar_cave_mouth: [[0, 0, 64, 32], [-16, 0, 0, 36], [0, 32, 12, 36]],
  well: [[4, 12, 28, 32]],                            // the stone ring and its posts; you pass behind the roof and roller
  // Posts, lanterns, braziers, stands: a small spot at the foot.
  torch: [[5, 10, 11, 16]], lantern: [[5, 10, 11, 16]], signpost: [[5, 10, 11, 16]], censer: [[5, 10, 11, 16]],
  brazier: [[3, 8, 13, 16]], stump: [[3, 8, 13, 16]], urn: [[4, 8, 12, 16]], statue: [[2, 8, 14, 16]],
  orb_stand: [[4, 8, 12, 16]], stalagmite: [[4, 8, 12, 16]], game_rack: [[4, 8, 12, 16]], weapon_rack: [[0, 8, 16, 16]],
  shrine: [[11, 8, 19, 16]],                          // the wayside shrine's post (the box and roof on top are walk-behind)
  dead_oak: [[12, 20, 20, 32]],                       // the trunk only (2x2 footprint)
  cot: [[-6, 2, 22, 14]],                             // the whole bed: it's drawn 28 px wide over its one tile
  // Tables, racks and benches: their legs; the top drawn above is walk-behind.
  table: [[3, 8, 45, 16]], feast_table: [[3, 8, 45, 16]], slab: [[3, 8, 29, 16]], gem_table: [[1, 7, 35, 16]], // the gem cutter's counter (STALL1), 2 px right of its tiles
 
  bench: [[4, 8, 28, 16]], drying_rack: [[0, 8, 32, 16]],
  cage: [[4, 20, 28, 32]], bell_mold: [[4, 16, 28, 32]], // the cage's floor bars; the mould's base and pit
  throne: [[0, 24, 48, 32], [12, 8, 36, 24]],         // the dais, and the seat between its arms
  sarcophagus: [[0, 12, 32, 32]],                     // box and plinth; the lid on top is walk-behind
  fallen_bell: [[4, 8, 28, 30]],                      // what the bell covers, lying on its side
  book_pyre: [[2, 8, 14, 16]], campfire: [[2, 5, 14, 15]], mourner_shrine: [[2, 4, 14, 16]],
  // Low things on the ground: what they cover.
  hay_bale: [[0, 4, 16, 14]], trough: [[2, 4, 30, 16]], barrels: [[0, 4, 16, 16]],
  cart: [[0, 4, 28, 16]], wagon: [[8, 12, 44, 32]], fallen_log: [[0, 4, 48, 16]], saw_log: [[0, 4, 48, 16]],
  log_stack: [[0, 4, 32, 16]], firewood: [[0, 4, 32, 16]], chop_block: [[0, 4, 32, 16]], gnaw_pile: [[0, 8, 32, 28]],
  // the sinkhole (4x3 tiles) is drawn as a round pit: its cells row by row, the corners left open
  sinkhole: [[12, 0, 52, 4], [8, 4, 56, 8], [4, 8, 60, 16], [0, 16, 64, 36], [4, 36, 60, 40], [8, 40, 56, 44], [20, 44, 44, 48]],
};
