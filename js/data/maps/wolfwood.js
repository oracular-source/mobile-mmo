// Wolfwood, levels 8-11: the north spoke of Zone 1. Old dark forest going sick: leafy trees by the crossroads give way
// to tall firs; grey blight spreads from the dead giant tree. Style A Dusk hush (docs/area-rules.md, look sheet).
// Format: docs/map-format.md. Check: python3 tools/mapcheck.py js/data/maps/*.js
// In the game since v0.40 (monsters in js/data/mobs.js, behaviour in js/world.js).
'use strict';
MAPS.wolfwood = {
  // v0.177 seamless borders: near an edge the light fades toward the next area's
  blend: [['south','moonlit',12,0,31],['south','dusk',12,31,64],['north','chapel',12]], // south-west leads to the graveyard, south-east to the crossroads
  levels: [8, 11], // shown on the map when you tap a way in (js/minimap.js)
  name: 'Wolfwood', zone: [20, 16], tint: 'wood', start: 'south', rules: '',
  enter: 'The road runs north under the trees. Somewhere ahead, a wolf howls.',
  // ED1: the crossroads one for one past the south-east edge; its first 3 rows are my last 3; my first 3 are
  // the chapel's last 3 past the north edge (docs/map-format.md, js/join.js)
  // the graveyard one for one past row 42 of the south-west stretch (its x+14,y-40): that way out isn't on the map's last row, because
  // the graveyard reaches further north than the crossroads; rows 43-47 there are never seen or walked (closed woods).
  join: [['south','crossroads',-31,-45,31],['south','graveyard',14,-40,-999,30],['north','chapel',-12,37]],
  // ED1: what crosses each border; everything else past the edge is closed wood (docs/map-format.md)
  edge: [['north',39,40,'road',[[0,0],[5,0],[14,-7]]],['south',55,57,'road']],
  edgeThin: [['west', -22, 70, 0.6, 0, 2], ['east', -22, 70, 0.6, 0, 2]],   // THIN1: the closed wood past the edges spread out too
  tiles: [
    'fnFnnfnnnFvntvvnnvnnvnnvnnvnnnnnfnnnnvn::nnnnfnnnnvnntvnvnnfnFvn',
    'FfnnnfFvffnnvnnnvFnvnnvnnnnnFnnvnnfnFvn::nnnnnfnnvnfnnvvnnvnnvnF',
    'nnvfnfvnvnvfnnnvnnnnnFnnOnnvnnvOnFfnnnn::nnnnvnFvnnvnnnnvvnnFvnf',
    'nnnnnnnnnnnvvnnvvvvvvnvOnnnnnnnnOnnnnnn::nnnnnnnnnfnnnnnnnnnnfnf',
    'nnvFnnnfnnnvnnvnfvFvvnvnnnnnnnnnnnnnnnn::ntnnnnfnnnfnnnnnnfnnfnv',
    'vfnnnfnnnnvnvnvvnnfnvfnnnnnnnnnnnnnnFnn::nnnnnnfnftnnnnnnFnvnFnn',
    'nFnnfnnnnnnvnvnvfvvvFnnnnnnnnnnnnnnnnnn::nnnnnnnfnnvvvnvvvfnnnvn',
    'nfnFnfnnnnnvvnvfvnnnnnvnnnnnnnnnnnnnnnn:::nnnnFnffnvvfnnvnnnnnnn',
    'vvnnnnvfnffnnntnvvnvvnvnnnnnnnnnkknnnnnn::nnnnnnnnnvnvvnvvvnFnnF',
    'nnnnnnnnftnnnnnnnnnnnnvFnnnvnktvFnnnnnnn::nnnnnnvnfvvvnvvnnnnnnn',
    'nnFnnnnnnnnnnnnnnFnnfnvnnnnknvkkkntnnnnn:::vnnFnnFvnvvnnnvnnnnnn',
    'nffnvnnnnnnnnnnnnnnnnnnfknkvkkkkkkknnknnn::nnnnnnnnnvvFvvFnFnnnn',
    'nnnfnnnnnnnnnnnnnnnnFvntnkkkkkkkkktkkkknn::nnnnnnnnnnnnnvnnnnnFn',
    'nFnnnnnnnnnnnnnnFfnnnnknkkkkkkkkkkkkkkktk::nnnnnnnnnnnnnnfnnfnnf',
    'nnnnnnnnnnnnnnnnnnnvkknkkkkkkkkkkkkkkkkkn::nnnnnnnnnnnnnfnnnvvnn',
    'nvfFnnnnnnnnnnnnnnnFkknkktkkkkkkkkkkkkktk::nnnnnvnvnnvnnFnnnfnFn',
    'nnnnnnnnnuunnnnnnnnnnkkkkkkkkkkkkkkkkkkkk::nknnvnnvnnnnnnnnFnnnn',
    'Fvnnnnnnn:nnnnnvnnnnkkkkkkkkkkkkkkkkkkkkk::knnnnnvnnvnnnnnnnnnvf',
    'nnnFnnnnnv:n:vnFnnnnnkkkkkkkkkkkkkkkkkkkk::nnnnvnnvvvnFnnnnnnnvF',
    'nfnnnnnnnvvnn:vnnnFnkkktkkkkkkkkkkkkkktkk:::nnfnvnvvvnvnnnFnFnfn',
    'nnnnnnnnnnnnnn:nnnnnknkkkkkkkkkkkkkkkkkknt::fnffnffnnnnnnnnnnnnn',
    'FvnnFnFvnnnnnnn:nnnknnnkktkkkkkkkkkkkkktkk::nnnnnvvnnFnFnnnnnnFn',
    'nvFvnnnnFnnnvnnn::nnkkknkkktkkkkkkkktkkkkk:::nnFnnnnfnnnvvvvvvnf',
    'vnnvnnnnnfvnnnnnn::nknnkkkkkkkkkkkkkkknkknn::nnnnnnnnnfnvvvvvvnn',
    'Ffnnfnnnnnnnnnnnnnn:nnknnkkkkkkkkkktkkkkknn:::nnvnnnnnnFnvvvvvnn',
    'ffnFnnnnnFnnnnnnnnnn:::kktkkkkktkknnktnnnfnn:::nnnnnnnnnnvvvvvnn',
    'nnffnFnnnnnnnnvnnnnnnn:::kvkkvnknnkfnvknnnnn:::nnnnnnnnnnvvvvvnF',
    'FvnnnnnFnnfvnnnnnnnnnnvvv:vffkknkFkvnnnnvnnnn:::nnnnnnnnnnnnnnnv',
    'nnnnvvnfnnnnnnnnnnnnnnnvvv::kFvFvnvnnnnvFnnnn:::nnnnnnnnnnnnvvnv',
    'nnnFnnnnnnnnnnnnnvnnnnvvvnv::vnnnnvnFvnvvnnnnn:::nnnnnnnnnnnnnnF',
    'FnfnnFnnnnnnnnnnnnnnnnvnnnnnn:nnvFnfnnnvvnnnnnn:::nnnnnnnnvvvnnf',
    'fnnnfnfnnnnnnnnnFnnFnnnnFnnnfn:nnnnnnfFnvnnnnnn:::nnnnnnnnnnnvnv',
    'nfvFnvnnnnnnnnnnnnnnnvnnnnvnfnn:nnnnnnnnnnnnnnnn:::nnnnnnnnnnnfF',
    'nvvnnvnFnnnnFnFnnnnnnFnnnnnnnvnn:nFnFnnnnFnnnn:::::nnnnnnfnnnfnv',
    'nFnnvnnnnfnnnvnnTnnnvnnnnnnnnvvvv:vvnnnnnn:::::nn:::nnvnnnnnfFvv',
    'nvvnnTnnnFnnnnnnnnnnnnnFnnFnnvvvvn:v:::::::fnnnnnv:::fnnnnnnnfvn',
    'nnnnnnnnnn,Ffn,vvvvfnFnnnnnn:::::::::nnn,nnnnnnnnnf:::nnnnn,nnnn',
    'FvFn,nnnnnnnnnnnvTnnnnf::::::,v,nv,vnnn,vvnvvvn,nnnn:::,nnnnnvnF',
    'vfnnnnn,Fnn,,,nnvn,::::,nnnn,fnn,n,,nn,n,vvnnfvnnnnnn:::n,n,n,vn',
    ',,n,,F,,nvnvn,v,,::,,n,,nvf,n,,n,,,,n,nnFnn,,vnnn,nnn:::n,n,n,,f',
    'f,f,,fnvnnnnnf,,::,,fvvf,,,f,,,n,nnn,n,,nnn,,,v,,nnn,v::nFn,nnFf',
    ',,n,,,,,,,,,,,,,::,,,v,vTf,,,,,FnTnFn,Fnnv,,,,nf,nn,n,:::nn,,,nn',
    '::::::::::::::::::,,,,,,,,,,,,#fvvnnn,,,,,v,,,Fnn,f,,n::=,nv,,nn',
    'FTFFTTFTFFTFTTFFTFTTFTFFTTFTFT#,,vnvn,nv,Ffnn,v,,F,T,,n::=v,,nnv',
    'TTFTFFTFTTFTFFTTFTFFTTFTFTTFTF#f,F,,F,vTnnnF,,,,,vffnn,:==,,,,nf',
    'FTTFTTFFTFTTFTFFTTFTFTTFFTTFTT#,,,f,,vfnnnnnnvn,vnnnnnn:==nvnvnf',
    'TFTTFTTTFTTFTTFTTTFTTTFTTFTTTF#v,f,Tf,F,,FfnfTvnFvFnFvv:==n,,fnv',
    'TTTTFTTTTTTFTFTFFTTTTTTTFTTFTT#v,,v,,,,,,,,fnfnnnn,nnf,:==,n,nnn',
  ],
  things: `
# v0.183 seamless borders: a torn cult
# banner by the north road a few steps before the chapel (the first hint of the cult).
obj torn_banner 41 6
# a pilgrim's lantern on a post by the chapel road (moved in from the border, v0.578: its glow must not reach the shared line)
obj lantern 38 7 look=C
# landmarks and props
obj giant_tree 29 15
# the crypt tunnel comes up through a rock face in the hillside (v0.118, owner's pick D)
obj hill_face 5 10
# BOAR1 (owner, Dec 20): the boar cave, where Greyfang's den was (the den is cut: "Greyfang just wanders and he lives in the
# woods"). Its mouth is take C (a low hole in the hillside, a rock shoulder on its left, the lintel slab leaning), its worn
# path bending in from the lower right; the two firs that stood in front of it moved west (TREE_MOVE, tools/boar_cave_mouth.py).
obj boar_cave_mouth 26 4
obj boar_cave_path 26 6
obj cot 53 26
obj campfire 53 29 pot look=D
# Hunter's camp laid out symmetrically round the fire (v0.85, owner): cot at the back, tripod and tanning frame either side, a stew pot hung over the fire, the two traps side by side; his woodpile against the treeline to the north (v0.86).
obj drying_rack 57 28
obj trap 55 31
obj trap 56 31
# OLD1 (owner, Dec 20): split, hollow logs, moved out from under the trees that hid them (were 36,27 and 18,33)
obj fallen_log 47 26 look=B
obj fallen_log 15 25 look=B
obj stump 43 37
obj stump 21 20
obj lantern 58 44 look=C
# Heart pass (v0.81, docs/research/map-design.md "Wolfwood heart pass"): three small stories, light that has a reason, life everywhere.
# Story 1, the hunter who didn't come back: his things on Greyfang's trail by the den; at his camp the fire is still kept,
# a stew pot still hangs over the fire (v0.87; the second bedroll and the camp kit were cut: they did not read).
# Story 2, the woodcutters gave up: a fir half sawn through with the saw left in it, their stack gone grey, a cart.
# Story 3, the blight kills: a deer's bones in the grey, toadstools (foxfire cut in v0.88: it did not read).
# ED1b (Dec 18): two tiles up and one left, so the fir south-east of it no longer hides his bow and horn and the dead tree's twigs stay clear; the two crypt bone heaps
# (B tiles) that stood here are gone: on a square of crypt floor they read as a skull-and-crossbones badge, not bones in the wood.
obj hunter_remains 30 5
obj saw_log 45 13
obj log_stack 47 15
obj stump 49 14
obj stump 45 17
obj cart 45 11 look=C   # OLD1 (owner, Dec 20): the woodcutters' cart of firewood, out from under the trees (was 48,17)
obj deer_bones 24 17
obj toadstools 25 23
obj toadstools 36 14
obj game_rack 51 27
obj chop_block 50 23
obj toadstools 10 26
# Life: crows on the dead giant's branches and one at the deer bones, an owl on the giant, moths at every light,
# rabbits at the crossroads end, fireflies on the road and in the glade, deer in the glade. Dec 14 (owner): the wolf eyes in the treeline didn't read, so they're gone (leaves rustle in the trees instead).
critter crow 28.9 11.0 1 high
critter crow 33.9 11.95 1 high
critter crow 25.7 17.9
critter owl 32.5 13.9   # on a limb of the new dead giant (TREE1)
critter moth 53.5 29.4 3
critter moth 58.5 43.6 2
critter rabbit 49.1 39.1
critter rabbit 32.9 37.6
critter rabbit 37.4 37.2
critter firefly 50.5 38.5 4
critter firefly 60 24.5 3
critter firefly 15.5 24.5 2
critter deer 58.5 22.8
critter deer 60.2 26.6
# CRIT2 (Dec 24): a doe with a second deer in the quiet pocket among the west firs, away from every wolf's post
critter deer 18.0 33.4
critter deer 20.0 34.3
# ways in and out
# ED1 entrance pass (Dec 14): by the lantern, what's left of a deer.
obj deer_bones 59 42
exit south 56 47 to=crossroads at=north land=26,2.5
exit graveyard 16 42 to=graveyard at=north land=31,4
exit crypt_tunnel 9 16 to=crypt at=back_tunnel lit
exit boar_cave 27 6 to=boar_cave at=mouth
exit north 40 0 to=chapel at=south
# Greyfang wanders a loop round the middle of the wood with two pack wolves; howls them back, never flees
# BOAR1 (Dec 20): he starts at 38,9 now (the old start, 28,7, is a step from the boar cave's way out: safe arrival); same loop
named greyfang 11 38 9 pack=2 route=38,9;46,14;45,22;40,27;30,29;20,26;15,19;20,11;28,7
# His prints, here and there along that loop, pointing the way he walks (owner, Dec 14: not on the road in from the crossroads)
obj wolf_tracks 30 6 e   # BOAR1: was 28,6, under the boar cave's path now
obj wolf_tracks 42 12 se
obj wolf_tracks 42 23 sw
obj wolf_tracks 21 25 w
obj wolf_tracks 16 22 nw
obj wolf_tracks 24 11 ne
# the way in from the crossroads: easiest wolves
spawn blight_wolf 7 52 40   # PACE3 (Dec 24, his call): packs by the door a level lower
spawn blight_wolf 7 53 41
spawn thornback_boar 7 44 41
# by the graveyard path
spawn blight_wolf 7 13 37   # Dec 15: moved up off the shared rows; you see them from the graveyard before you cross   # PACE3 (Dec 24, his call): packs by the door a level lower
spawn blight_wolf 7 14 38
spawn blight_wolf 7 12 38
# south-middle glade
spawn blight_wolf 8-9 30 38
spawn blight_wolf 8-9 31 39
spawn thornback_boar 9 24 33
# east of the road
spawn blight_wolf 7-8 59 38
spawn blight_wolf 7-8 60 39
# west woods
spawn blight_wolf 9 8 30
spawn blight_wolf 9 9 31
spawn blight_wolf 9 10 30
spawn thornback_boar 8 6 23
# west glade below the hillside
spawn blight_wolf 8-9 14 22   # PACE3 (Dec 24, his call): packs by the door a level lower
spawn blight_wolf 8-9 15 23
# round the blight
spawn thornback_boar 10 37 20
spawn thornback_boar 10 22 15
# north-east glade
spawn blight_wolf 10 49 12
spawn blight_wolf 10 50 13
spawn blight_wolf 10 51 12
spawn thornback_boar 10 56 18
# north-west, by the den
spawn blight_wolf 10-11 12 5
spawn blight_wolf 10-11 13 6
spawn blight_wolf 10-11 11 6
spawn thornback_boar 11 34 8
# by the chapel road: the hardest pack
spawn blight_wolf 11 44 4
spawn blight_wolf 11 45 5
# B2 (Dec 6, owner: fill the level gaps, don't grow the wood): three more packs at the top of the band (10-11), so a
# level 9-10 always has wolves its own level to pull. Open ground, a tile clear of trees and props, off Greyfang's loop.
# north-east woods, past the hardest pack (11)
spawn blight_wolf 11 54 4
spawn blight_wolf 11 55 5
spawn blight_wolf 11 53 5
# the blight south of the giant tree (10-11)
spawn blight_wolf 10-11 28 24
spawn blight_wolf 10-11 29 25
spawn blight_wolf 10-11 27 25
# east of the road, mid-wood (10)
spawn blight_wolf 10 42 29
spawn blight_wolf 10 43 30
spawn blight_wolf 10 42 31
rare old_scar 59 24
# secret: the giant tree's hollow
chest 31 19
fog 20 10 22 14
fog 2 2 20 10
fog 36 2 16 8
fog 4 26 12 8
fog 46 10 12 8
label 31 13 Dead giant tree
label 53 24 Hunter's camp
label 28 3 Greyfang's den
label 9 9 Crypt tunnel
label 59 21 Old Scar's glade
label 60 30 Deer trail
label 40 2 To the chapel
`
};
