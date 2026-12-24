// Ruined Chapel grounds, levels 10-14: the far end of Zone 1, north of Wolfwood. A forest monastery the fen cult has
// taken: low stone wall, chapel with a whole steeple and one lit window, roofless cloister with its bell fallen, herb
// garden and fish pond, the monks' plot (graves dug up), an ash circle. The chapel door is Dungeon 1 (Brother Malrec).
// Style A Vesper embers (area-rules.md). Draft 2 (Nov 20): built to the Area pass checklist; the chapel sits further
// south so its lit steeple shows from the road in. Format: docs/map-format.md. Check: python3 tools/mapcheck.py js/data/maps/*.js
// In the game since v0.62.
'use strict';
MAPS.chapel = {
  // v0.177 seamless borders: near an edge the light fades toward the next area's
  blend: [['south','wood',12]],
  // CHAPEL1 (owner Dec 20, 41 B): the closed wood past the west edge thins along the west path, dead oaks among the firs
  // and past the south edge (left and right of the road in), where Wolfwood beyond is mostly open ground anyway (42)
  edgeThin: [['west', -22, 61, 0.6, 0.25, 3], ['south', -22, 25, 0.6, 0.25, 3], ['south', 30, 69, 0.6, 0.25, 3],
    // THIN1 (owner Dec 20): the north and east sides too, one tree at a time, no solid wall of firs over the chapel wall
    ['north', -22, 69, 0.6, 0.2, 3], ['east', -22, 61, 0.6, 0.2, 3]],
  levels: [10, 14], // shown on the map when you tap a way in (js/minimap.js)
  name: 'Ruined Chapel', zone: [32, -24], tint: 'chapel', start: 'south', rules: '', wade: 1,
  enter: 'The firs open onto a low stone wall. Candles burn on it, and smoke hangs over the grass.',
  // ED1: Wolfwood one for one past the south edge: my tile x,y = their x+12,y-37; my last 3 rows are its first 3 (js/join.js)
  join: [['south','wolfwood',12,-37]],
  // ED1: what crosses each border; everything else past the edge is closed wood (docs/map-format.md)
  edge: [['south',27,28,'road',[[0,0],[6,0],[14,1.5]]]],
  tiles: [
    'nfvvFnnnnvnnnvnnnannvFvnWfnFvfvFnfFnnvftnnnnnntf',
    'Fnnvnn::::::::::::nnannfWnnnnvnnvnfvnnnnnvnfnnnn',
    'vfnvnn:nfannnnnf:annvfnrWnnnnnnnnnnnvfnnnnfnvnnn',
    'nvfnnn:nnnWWWWWWqrWWWWWWWWWWWWWWWWWWWWWWWWWWWbnn',
    'nnnvn::nnaWaqaqaaqaqaqqaaqaaaaaaqPsssssssssaWbfn',
    'nnnnvv:avaWqeeeeeeeeaaaaaaaaaqaaqssssssssssaWnnn',
    'nfnfnv:vntWaaaaqaaaaaaaqaqqqaqaaaPs,,,,,,sPaWnnn',
    'nnnfvv:nvnWqeeeeeeeeaaaaaaaqaaaaass,,,,,,ssqWnnn',
    'nnnnn::navWqaqaaqaaaqaaaaqqaaaqqaPs,,,,,,sPqWnnF',
    'nnnnna:vnaWaeeeeeeeeaaaaaqqaaaaaass,,,,,,ssaWbvn',
    'Fnnnna:vfnWaaqaaaa~~~aaaaaaaqqqaaPssssssssPaWnfn',
    'nnnvvn:vanWaeeeea~~~~aqaaaaaaaaaaPsPsPsPsPPaWnnn',
    'vfnFf::nfnWaaqaaaaaaaaaaaaaaaaaaaaaaaaqqaqaqWnnF',
    'nnvvnn:nnnWaaaqaaqaaqaaaaaqaaaqaaqaaqaaaqaaaWbnn',
    'fnnnnv:nnnWqaqaaqaaaaqaaaqqaaqaaaqaqaaaaaaqaWFfn',
    'Fnnnnv:annWaqqqqaaaaaqaqaqaaqaaqaaaaaaaaaaaaWnvO',
    'nnvnf::nnvWaaqqqaaqqaaaaaaaqaaaaaaaaaqaaaqaqWOOF',
    'nvnFnf:nnvWaqaqqaaaaaaaaaaaqaaqaaaaaqaaaaaaaWOOn',
    'nnnnnn:nntWaaaqqaqaaaaaaqaaaaaqaaqaaqaaaaaaaG::O',
    'fnvbfa:nrnWaaqqaaaaqqaaaaaaaaqaqaaqaaaaaqaqaW::f',
    'nnnnn::vvnWqaaqaaaaaaaqqaaaqaaaqaaqaaaaaaaaaW::n',
    'nnnnvnqqqqqaaqqaaaaaaqaaaaaaaaaqaaaaaqaqaaaaW::O',
    'nnnvvnqqqqqaaaaaaqqqaaaaasssssqaaaaaaaaaaqaaW::v',
    'nnnnnn:nnnWqa+o++o+aaaaqqsssssaaaaaaqqaaaaaaW::n',
    'ntnnn::nvrWaaqaaaaaqaaaqqsssssqaaaaaaaaaaaqaW:OO',
    'nnnnna:avfWaaaaaaqaaaqaaaqaaaaaaaaaqaaaaqaqaW::O',
    'nnnnnn:nanWqq++o+++aaqaaqaqaqqqaaaqaqaaaaqaaWOOF',
    'nnnnvn:annWaTaaqaaaqqqaaaaaaaaaaaaqaaaaqaaaaWnnO',
    'nnnnn::vnnWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWbnn',
    'vnnnnn:naaannvvvnnvfvnnfvnnfvnnfFnnnvnnnnnnbbbbn',
    'nffvvn:anFanvnnnnnnnfvnvftvbfvnnfvnnfnnvnnvnnnnf',
    'nnnfnv:fnnvannnvvnvnvnnnnnnvvnnnnnfaavvFaannvnvn',
    'nnnnn::ffnvnvnnvffvnnvnvnnnnnnvnnvnnnfnnnnnnnnnn',
    'nnnnnn:fnn:fnnn:nvnn:vnfn:nnnnnnnnn::vnnnnbnnfvn',
    'fnnnnn:::::::::::::::::::::::nnnnnnnnnfvnnnnnnnv',
    'nvnnvnnfffnnnnnnnnvffnnnfnn::nnnnnnnnnffnnnnnnnt',
    'vnnvnvnnnnvnnvfnnvfnnfnfnnn::nnnnnnnnfnvnnvnnvvn',
    'tvvnnvnnvnnvnnvnnnnnfnnnnvn::nnnnfnnnnvnntvnvnnf',
    'vnnnvFnvnnvnnnnnFnnvnnfnFvn::nnnnnfnnvnfnnvvnnvn',
    'nnnvnnnnnFnnOnnvnnvOnFfnnnn::nnnnvnFvnnvnnnnvvnn',
  ],
  things: `
# landmarks and props
obj chapel 24 13
obj fallen_bell 36 6
obj ash_circle 35 20
# M1 (owner, Dec 2: the shrine stood in the middle of the way in, right where the road from Wolfwood ends): moved off the
# road into a little glade east of the bend, facing south, so the road ahead is clear and you see the chapel wall first.
obj shrine 32 34
obj well 15 16
obj book_pyre 22 23
# small stories: the monks' banner torn down under the cult's, a pilgrim's pack dropped by the shrine,
# the monks' graves dug up (o tiles in the plot) with the spade left behind, the monks' books burned before the door
obj torn_banner 22 4
obj pack 34 35
obj shovel 16 25
# light: candles at the wall gap, the door and the ash circle (the shrine carries its own candle); censers hung from the
# cloister's arches where the monks swung them, smoking
obj candle 11 20 look=A
obj candle 11 23 look=A
obj candle 25 22 look=A
obj candle 29 22 look=A
obj candle 34 19 look=C
obj candle 38 19 look=C
obj candle 34 23 look=C
obj candle 38 23 look=C
obj hung_censer 35 12
obj hung_censer 39 12
obj banner 14 3
obj banner 22 3
obj banner 32 3
obj banner 10 13
obj banner 44 10
obj fallen_log 22 31 look=A
# CHAPELPROPS1 (his yes, Dec 24): the cult's sleeping corner, half-painted eye, prayer mats and drying robes
obj sleep_rolls 28 4 half
obj torn_canvas 28 4 half
obj canvas_pole 28 5 0
obj canvas_pole 31 5 1
obj painted_eye 25 3
obj paint_bucket 26 4
obj prayer_ring 18 17
obj robe_line 38 13
obj line_pole 38 14 0
obj line_pole 42 14 1
# CHAPEL1 (owner Dec 20): the cult's camp below the wall: just the fire, their hand cart and a couple of bedrolls ("they're not loggers")
obj campfire 16 31 look=E
obj cart 19 29 look=A
obj bedroll 17 33
obj bedroll 14 30 open
obj stump 12 36
obj campfire 2 6 look=E
obj bedroll 2 4
# the pilgrim's lantern that stood by the road in is a few steps south now, in js/data/maps/wolfwood.js
# ways in and out
exit south 28 39 to=wolfwood at=north
exit dungeon 27 22 to=dungeon1 at=out lit
# the east path down to the crossroads fell away (v0.126): the barred gate now opens onto a ledge with a view
# the east gate is barred: it opens from the inside (west) and stays open
bar 44 18 chapel_east_gate W
# CHAP1 (owner, Dec 18, picked Desk's version: "way too overrun ... pulling one is just so risky"): 8 camps, was 11
# threes. The first four and the herb garden are pairs; every camp sits 10+ tiles from the next (camps call help within
# 8, CAMP_CALL), so a pull is one camp. The lost kills are paid back by AREA_XP chapel (js/data/mobs.js).
# on the road in: lone wisps and the first camp, a pair (10)
spawn ash_wisp 10 35 36
# CHAPEL1: the cult's camp in the clearing below the wall, three at the fire (10)
spawn cult_zealot 10 15 32
spawn cult_ashcaller 10 18 30
spawn cult_chanter 10 18 32
# CHAPEL1 draft: a pair at the wayside shrine (10-11), a pair partway up the west path (11)
spawn cult_zealot 10-11 31 32
spawn cult_chanter 10-11 33 31
spawn cult_zealot 11 3 24
spawn cult_ashcaller 11 4 23
# CHAPEL1 round 2: a low pair in the opened south-west, lone wanderers south-east (owner: steadily more to fight on the way)
spawn cult_zealot 10 8 36
spawn cult_chanter 10 10 37
spawn cult_zealot 10-11 39 35
spawn ash_wisp 11 43 30
# up the west side, outside the wall, a pair (11)
spawn cult_zealot 11 3 15
spawn cult_chanter 11 2 14
spawn ash_wisp 11 8 9
# THIN1 (owner Dec 20: "a couple more spawns, or like another camp in the trees ... in the forest to the west"): a small fire
# among the firs in the north-west, three round it (11-12), a step up from the pair below them; and a lone wisp lower down (11)
spawn cult_zealot 11-12 1 6
spawn cult_ashcaller 12 3 7
spawn cult_chanter 12 3 5
spawn ash_wisp 11 2 30
spawn ash_wisp 12-13 12 1
# inside the gap: the monks' plot, a pair (12)
spawn cult_zealot 11 13 24
spawn cult_ashcaller 11 15 24
spawn ash_wisp 12 21 21
# herb garden, the quiet corner, a pair (12-13)
spawn cult_zealot 12 13 6
spawn cult_chanter 12 15 6
# courtyard by the well, up by the pond's end (13)
spawn cult_zealot 13 20 14
spawn cult_ashcaller 13 19 15
spawn cult_chanter 13 21 15
spawn ash_wisp 13 31 26
spawn ash_wisp 14 42 23
# the ash circle: the cult's ritual (13-14)
# CHAPEL1 (owner Dec 20, 43): the rite at the Ring of Ash, Brother Tallow leading it with chanters round the circle
rare ashen_acolyte 36 19   # no level on a rare line: he is always 14 (TYPES)
spawn cult_chanter 13 33 21
spawn cult_chanter 13 38 21
spawn cult_zealot 13-14 36 23
# cloister round the fallen bell, its east side (13-14)
spawn cult_zealot 13-14 39 9
spawn cult_ashcaller 13-14 40 8
spawn cult_chanter 13-14 41 9
# behind the chapel, the north yard (14)
spawn cult_zealot 14 27 6
spawn cult_ashcaller 14 28 7
spawn cult_chanter 14 26 7
spawn ash_wisp 14 22 6
# CHAPEL1: Brother Tallow moved to the Ring of Ash (owner: a boss here felt out of place); a low pack in his old spot
spawn cult_zealot 11-12 13 11
spawn cult_ashcaller 11-12 15 10
# secret: under the fallen bell's lip
chest 38 7
# something alive in every screen
critter owl 39.7 31.95   # M1 (owner, Dec 2: it floated off any tree by the way in): on the lone fir's lowest branch
critter moth 33.4 33.4 3
critter moth 11.5 21.5 2
critter moth 27 22.4 2
critter moth 36.5 21 2
critter crow 14.5 2.9 1 high
critter crow 30.5 2.9 1 high
critter crow 36.6 6.1 1 high
critter crow 44.1 21 1 high
critter crow 10.1 26 1 high
critter fishjump 18.9 11.2   # Dec 13 (owner: fish jumping out of the pond): a silver fish leaps out of the herb-garden pond now and then
critter bat 27.5 12.2 2
critter frog 17.6 9.7
critter frog 20.8 12.1
critter rabbit 38 33
# smoke lies low in bands (Vesper embers)
fog 0 31 30 4
fog 12 18 20 3
fog 31 14 12 3
label 27 11 Chapel (Dungeon 1 door)
label 37 3 Cloister, fallen bell
label 16 4 Herb garden, fish pond
label 16 22 Monks' plot (dug up)
label 36 18 Ash circle
label 15 15 Well
label 28 31 Wayside shrine
label 44 16 East gate (barred)
label 8 20 Wall gap
`
};
