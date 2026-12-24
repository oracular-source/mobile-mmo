// Sunken Graveyard (surface), levels 4-8. West spoke of Zone 1. Format: docs/map-format.md
// Check and draw it: python3 tools/mapcheck.py js/data/maps/*.js
'use strict';
MAPS.graveyard = {
  // v0.177 seamless borders: the light warms toward the crossroads' dusk near the east edge
  blend: [['north','wood',12],['east','dusk',12]],
  levels: [4, 8], // shown on the map when you tap a way in (js/minimap.js)
  name: 'Sunken Graveyard', zone: [2, 64], tint: 'moonlit', start: 'east', rules: 'dead-inside', wade: 1, // GY1 (owner, Dec 14): step into the water, slowed, like the crossroads creek
  // ED1: the crossroads one for one past the east edge: my tile x,y = their x-45,y-5; my last 3 columns are its first 3 (js/join.js)
  // ... and Wolfwood one for one past the north edge (its x-14,y+40), up to the corner where the crossroads' column starts
  join: [['east','crossroads',-45,-5],['north','wolfwood',-14,40,-999,44]],
  // ED1: what crosses each border; everything else past the edge is closed wood (docs/map-format.md)
  edge: [['north',30,31,'road',[[0,0],[3,0],[14,8]]],['east',35,36,'road'],['east',21,23,'water',[[0,0],[4,0],[14,-2.5]]]],
  edgeThin: [['west', -22, 66, 0.6, 0, 2.2], ['south', -22, 70, 0.6, 0, 2.2]],   // THIN1: the closed wood past the edges spread out too
  tiles: [
    ',,,,,,,,,,,,,Tf,f,,fnvnnnnnf,,::,,fvvf,,,f,,,n,n',
    ',,,T,,,,,,,,,,,,n,,,,,,,,,,,,,::,,,v,vTf,,,,,FnT',
    ',,,,::::::::::::::::::::::::::::,,,,,,,,,,,,#fvv',
    'T,,::,,,,,,,,,,,,,,,,,,,,,,,,,::,,,T,,,,f,F,#,,v',
    ',,::,,,,,,,,,,,,,,,,,,,,,,,,,,::,,,,,,,,,,,f#f,F',
    ',::,,,,f,#####################GG##########,v#,,,',
    ',:,,,,v,,#.......t.........t..::.x.......#,,#v,f',
    ',:,,,,,,,#....tt.............:::.tm......#,v#v,,',
    ',:,,,Tv,,#.........x.....r.::::mmmmmmmmt.#,,vT,f',
    ',:,,,,,,,#t..............r::::mwwwwwwwmmm#,f,v,,',
    ',:,+,+,,,#...............::::ww~~~~~~~wwm#,,,,T,',
    ',:,,,,,,,#.............:::::ww~~~~~~~~~ww#,,,,,,',
    ',:,,,,,,,#..x..........::.mmww~~~~~~~~~ww#,,,,,f',
    ',:,,,,,,,#.............::.mmww~~~~~~~~~~~#,,Tf,,',
    ',:,,,,,,,#.............::..mmww~~~~~~~ww~g~,vv,,',
    ',:,,,,,,,#.............::...mmmwwwwwwwmmm#~,,,,,',
    ',:,,,,,T,#.............::.....mmmmmmmmm..#~,,,T,',
    ',:,,,,,,,#.............::.......t.mt..t..#~Tf,,,',
    ',:,T,,,,,#.............::...............x#~w,,,,',
    ',:,,,,,,,#...::........::..+.+.+.+.+.+...#~wwwww',
    ',:,,,fTf,#...::::......::................#~~w,T,',
    ',:,,,f,,,#....:::::....::..+.+.o.+.+.+...#~~~~~~',
    ',:,,v,,,,#.....::::::..::................#w~~~~~',
    ',:,,,,,,,#t......::::::::..+.+.+.+.+.+..t#,,wwww',
    ',:,T,,,,,#..x.t.....::::::...............#,,,,,,',
    ',:,,,,,,,#............:::::..+.+.+.+.+.t.#,,,,T,',
    ',:,,,,,,,#.++.....+.+...::::.............#,T,,,,',
    ',:,,,,,,,#.....::.....t..::::.....xt.x...#,,,,,,',
    ',:,,,,,,,#....:::.+.+.....:::::..........#,,f,,,',
    ',:,,,,,,,#..::::...........::::::.....t..#,,,,v,',
    ',:,,,::::/:::::..++.+........::::::......#,,,,,,',
    ',::::::::/::::.........t...t...::::::::..#,,,f,,',
    ',,,,,,,,,#.....+.++.+........x...::::::::G:,,,,,',
    ',,f,,,f,,#...........................::::G::,,,,',
    ',f,f,,,f,#.++.++.++.+.+.+.+.+.+.+.+......#,=:,,,',
    ',,Tvv,T,,#...............................#,=====',
    ',,fv,,,,,#x.....t.....+.+.+.+.+.+.+.+.+..#:=====',
    ',,,v,v,,,#.t..t..........................#:,,,,,',
    ',,,,,,,f,##################/##############:,,,,,',
    ',,v,,,,f,,,,,,,,,,,,,,,,,,r:,,,,,,,,,,,,,,:v,,,,',
    'T,fT,,,,,,,,,,,f,,,,,v,v,,,::::::,,,,,,::::,v,T,',
    ',,,,v,vT,,f,T,,,v,,,,,,Tv,,,,,,,::::::::,,,,,,,v',
    'vf,,v,,,,,,,,f,T,,,,,,,,,,,,,,v,,,,,,,,,,,,,,,,f',
    'v,v,T,,v,f,,v,,v,f,,T,,,v,,,,,,,,v,,,,,,,,,,,,,,',
  ],
  things: `
# v0.187 (owner: the road should ease into the graveyard): the road's last tiles before the east gate wear down to dirt path,
# staggered, so road and path blend instead of meeting in a line at the gate.
# ED1 one for one with Wolfwood (Dec 15): rows 0-2 of columns 14-44 are Wolfwood's rows 40-42 (its columns 0-30); this map draws
# them. THIN1 (Dec 20): you can cross anywhere along it; the iron fence at x 44 closes the corner where the crossroads joins too.
# ED1 one for one: columns 45-47 are the crossroads' first three, rows 5-43 = its rows 0-38, and the crossroads draws them
# (so props for them go in its file). The road (rows 35-36) and the creek (out of the fence grate at 41,14, down the fence
# and east along rows 21-22 into the crossroads marsh) carry straight across. x=42 is the open strip along the fence; the
# gate path wears into the road and a path runs round the fence corner to the south gate.
# landmarks and buildings
obj crypt_mouth 11 15
obj bell_tower 22 7
obj mausoleum 16 10
obj mausoleum 27 15
obj dead_oak 18 16
obj statue 25 28
obj shack 2 26
obj lantern 7 28 look=A   # OLD1 (owner, Dec 20): the wooden post by the gravedigger
obj lantern 37 30 look=B   # OLD1 (owner, Dec 20: stone lanterns on stone footings in the graveyard): where the path from the east gate bends
obj lantern 21 24 look=B   # and beside the middle path
obj cart 6 24 look=B   # OLD1 (owner, Dec 20): earth and his spade
obj torch 42 30
obj torch 42 35
obj candle 12 18 look=C   # OLD1 (owner, Dec 20): candles on skulls either side of the crypt steps (the dead tree at 10,21 moved to 10,23: its branches hid this one)
obj candle 14 18 look=C
obj fallen_log 30 27 look=C   # OLD1 (owner, Dec 20): a dead tree blown over, roots and all
# small stories (Heart pass, v0.49): someone still brings flowers
obj flowers 34 35
# the half-dug grave (love pass v0.111, G4): the gravedigger's work in the empty middle, left in a hurry. His spade moved
# here from the open grave in the south rows (one spade in the graveyard, not two).
obj ground_lantern 17 19
obj fresh_dig 18 19
obj pine_box 19 20
obj barrow 21 20
# ways in and out
exit east 47 35 to=crossroads
exit east_creek 47 24 to=crossroads   # ED1: wade across by the creek
exit north 30 0 to=wolfwood at=graveyard land=17,38   # ED1 (owner, Dec 15): one for one, same tile, same trees
exit crypt 13 18 to=crypt lit
# front graves, just inside the gate: easy
spawn rat 3 37 29
spawn corpse 5 25 35   # PACE3 (Dec 24): entrance 4-5 -> 5-6
spawn corpse 5 31 35
spawn corpse 5 36 35
# middle graves by the flooded corner
spawn corpse 6 29 20   # PACE3 (Dec 24): entrance 4-5 -> 5-6
spawn corpse 6 35 22
spawn corpse 6 29 24
spawn corpse 6 36 24
rare weeping_bride 33 22
# back graves under the fog: pairs, pull one at a time (ladder draft 2: 7-8, the top of the graveyard band)
spawn corpse 7-8 12 27
spawn corpse 7-8 16 27
spawn corpse 7-8 13 31
spawn corpse 7-8 17 33
# round the crypt and the tower
spawn corpse 5 19 13
spawn corpse 5 21 19
spawn corpse 5 38 27
spawn corpse 5-6 33 30
spawn corpse 6 26 27
spawn corpse 6 22 30
spawn corpse 6-7 20 25
spawn corpse 6-7 17 22
spawn corpse 5-6 25 13
spawn corpse 6 16 25
# critters (Heart pass, v0.49): crows on the fence, the tower, the angel and the open graves, frogs round the flooded
# corner, moths at every light, an owl on the dead oak, bats round the belfry
critter crow 13.5 5.1 1 high
critter crow 37.3 5.1 1 high
critter crow 22.5 4.9 1 high
critter crow 25.5 27.2 1 high
critter crow 16.3 32.6
critter crow 19.6 27.4
critter frog 33.4 9.6
critter frog 39.8 11.5
critter frog 29.4 13.8
critter frog 38.6 14.4
critter moth 7.5 27.6 3
critter moth 42.5 29.6 2
critter moth 42.5 34.6 2
critter moth 13.5 18.6 2
critter moth 17.5 19.1 1
critter owl 17.5 14.9
critter bat 23.5 6.4 2
# The gravedigger's corner (GD1, owner Dec 14): a reason to walk out west. He stands by his shed and talks; up the path is a
# small plot outside the fence (two rows, trees cleared so it shows): one slow corpse shuffles the path, and as you come level
# with the open grave a second climbs out of it, so it's two fights, not one. No wolves here (owner).
npc digger 6.5 29.8
obj fresh_dig 2 12 old half
obj candle 5 11 look=A
spawn corpse 5-6 1 10 route=1,8;1,16
spawn corpse 5-6 3 13 lying=2.5
critter crow 5.5 10.2 1 high
critter crow 3.5 10.2 1 high
critter rabbit 7.4 22.9
critter rabbit 2.4 20.9
# secrets
chest 27 41
# a buried lockbox tucked against the firs by the graves: the reward for putting both corpses down (owner, Dec 14 21:33; was behind the shed)
chest 6 10 small
# fog banks (x y w h)
fog 9 24 13 13
fog 9 12 12 9
fog 26 17 13 9
label 23 5 Bell tower
label 13 13 Crypt
label 34 8 Flooded corner
label 4 24 Gravedigger
`
};
