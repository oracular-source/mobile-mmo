// Crossroads (outside Town 1's gate), levels 1-3 (creek beetles 5-6 and Ironshell 7 to come back for, XP1): the hub of Zone 1. Roads to the graveyard (west), Wolfwood (north),
// the rat tunnel's sinkhole (east), Town 1 (south), and a steep path north-east up to the Ruined Chapel's east gate. Format: docs/map-format.md. Check: python3 tools/mapcheck.py js/data/maps/*.js
'use strict';
MAPS.crossroads = {
  // v0.177 seamless borders: the light fades toward the graveyard's moonlight near the west edge
  blend: [['west','moonlit',12],['north','wood',12]],
  name: 'Crossroads', zone: [50, 69], tint: 'dusk', start: 'south', rules: '', wade: 1, startAt: [25, 37], // the creek: walk in, but slowly (v0.64)
  enter: 'You stand at the crossroads outside Town 1. Roads run off in every direction.',
  tiles: [
    'TT,TTTTTTTTTFFFFb,FFFFF,,==,,,,FFFFFF,FFTFFTTTTT',
    ',TTT,T,TTTTTFT,FFFFTFFF,,==,,,,F,FFFFFFFF,FFTTTT',
    'TTTTTT,TTTTT,TTFF,F,TTF,,==,,,,TFFTFFFTT,FTFTTTT',
    'TTTT,TTTTTT,T,TTTTT,TTF,T==,,,,TTTFFTFTFFF,TT,,,',
    'TTTTTTTTTTT,FFTTFT,TTTT,,==,,,bFTTTTF,FFF,,T,T,,',
    ',TTTTTTTTTTTTTFTTTTTTTT,,==,,,,FT,,T,T,,,,,,,,~~',
    'TTTT,TTTTTTTTT,,TTT,TTT,,==,,,,,,,T,,,T,,,~~~~~~',
    'TTTTTTTTTT,TTTTTTT,TTTT,,==,,,,,,,,,,,,~~~~~~~,,',
    'TTTTTTTTTTTbTTTTTTTTTT,,,==,,,b,,,,~~~~~~~,,,,,,',
    'TTTTTT,,b,,,,,T,,TT,,,,,,==,,,~~~~~~~~~,,,,,,,,,',
    'T,TT,,,,,,,,,,,,,,ww,,,,,HH~~~~~~~~,,,,,b,T,,,TT',
    ',TT,,,,,,,,,,,w,,,,w,~~~~HH~~~,,,,,,,TT,fTF,fTTT',
    'TTT,,,,,,,w,w,wwww~~~~~~~==,,,,,,b,,ff,,,,,,ffTT',
    'TT,,w,w,w,,www~~~~~~~,T,,==,,T,T,TTT,,~~~~w,,OTT',
    'wwww,,www~~~~~~~~~,,,,,,,==,,,,TTTTTw~~~~~~vv,TT',
    'T,,w~~~~~~~~~~wwww,,,,,,,==,,,TTT,TT,~~~~~wv,vTT',
    '~~~~~~~~~w,,ww,,,,,,Tb,T,==,,,TTTTTT,w~~~w,vv,TT',
    '~~~~wwwww,,,,,,,,TTTTT,T,==,,,TTTTTTf,,f,,:,,OTT',
    'wwb,,,,,,TT,,TTTTTTTTT,,,==,,,TT,TTTb,,,,,:,bbTT',
    ',,,,,TTTTTTT,TTTTT,TTT,,,==,,,T,TTT,T,,,,:,,TTTT',
    'TTTTTTTTT,,,TTTTTTTTTT,,,==,,,TTTT,T,,,,:,,,bTTT',
    'T,TTT,T,,,,,TTTTTTTTTT,,,==,,,TT,,,bT,,:,,,,,,TT',
    'TTTTTT,,,,,,,TT,TTTTT,,,,==,,,,,,,,,,,,:,,,,r,TT',
    'TTTTT,,,,,,,,,TTTT,,,,,,,==,T,,,,,,,:,:,,,,,,,,T',
    'TTTTTT,,,,,,,TTTTT,,,,,,,==,,,,,,::::,,,,,,,r,TT',
    'TTTT,TT,,,,TTTTTTT,,,,,,,==,,,:::::::,,,,,,,,,TT',
    'TTTTTTTTt,,TT,,,,,,,,,,,,===::::::,,,,r,,,,,,TTT',
    ',,,,,T,,,,,,,,,,,,,,,,,,,===:::,,,,,,,,,T,,,TTTT',
    ',,,,,,,,,T,,,,,,,,,,========,,,,b,,,,T,TTT,TTTTT',
    ',,,,,,,,,,,,,,=============,,,,,,,,TTTTTTTTTTTTT',
    '=====================,,,,==,,,,T,TTT,,TTTTTT,TTT',
    '===============,,,,,,,,,,==,,TTTTTTTTTT,TTTTTTTT',
    ',,,,,,,,,:,,,,,,,,,,T,,,,==,,T,T,TTT,TTTTTTTTTTT',
    ',,T,,,,,:,,,,,,,,,TTT,,,,==,,TTTT,,TTT,TTTTTTTTT',
    ',,,,T,,,:,,,,,,,,,TT,,,,,==,,,T,,,,,TT,TTTTTTTTT',
    'TTTTTt,:,,,,,,,,,b,T,,,,,==,,T,,,,,,,TTTTTTTTTTT',
    ',TTT,,:,,,T,,,,,,,b,,,,,,==,,,,,,,,,,TTTTTTTTTTT',
    'TTTT,,:,,,TT,,,,,,,TT,,,,==,,,,,,,,,,TTTTTTTTTTT',
    'TTTT,:,,,TTTT,,,,,TT,,,,,==,,TT,,,,,TTT,TTTTTTTT',
    'TTT,,,,,,TT,TTT,,TT,T,,,,==,,,TTT,TTTTTTTTTTTT,T',
    'T,TTT,,TTTTTTTTTTTTT,,,,,==,,,,,TTT,TT,TTTTTTT,T',
    'TTTTTTTTTTTTTTTTWWWWWWW,,==,,WWWWWWTTTTTTTTTTTTT',
    'TTTT,TTTTTTTTTTTT,,,,,,,,==,,,,,,,,TTTTTTTTTTTT,',
    'TTTTTTTTTTTTTTTTT,,,,,,,,==,,,,,,,,TTTTT,TTTT,T,',
  ],
  things: `
# v0.190 (owner: no rod standing up on its own): Old Wick fishes the creek from its north bank, water to his right and in
# front; tap him and he talks (one of his lines points to Ironshell's pond in the north-east corner).
npc fisher 34.8 8.85
obj fisher_kit 33 8   # v0.193: his bucket (a fish poking out) and a closed tackle box beside him
# v0.183 seamless border with the graveyard (owner: one or two staggered hints, not a forest of them): two dead trees by the
# west road, one each side, a few steps in from the edge (tiles 8,26 and 5,35). The edge itself matches the graveyard's.
obj campfire 20 25
obj signpost 27 29
obj sinkhole 39 22
obj lantern 37 24   # v0.64: moved to the path side (it boxed you in north of the sinkhole)
obj lantern 2 28   # v0.123 (love pass X1): a lantern on a post marks the road west to the graveyard (was a lone torch)
# ways in and out
exit south 25 40 to=town1 land=21,10.6 lit   # v0.172: inside the gatehouse's passage (both road tiles); you step out just inside Town 1's gate
exit south2 26 40 to=town1 land=21,10.6
exit west 0 30 to=graveyard
exit north 26 0 to=wolfwood
exit sinkhole 38 23 to=rat_tunnel at=mouth
# by the town road: the easiest rats
spawn rat 1 21 37
spawn rat 1 28 33
spawn rat 1 19 31
# west road toward the graveyard
spawn rat 1-2 13 31
spawn rat 3-4 6 29   # XP1 (owner, Dec 14): a level check by the graveyard road, it gets more dangerous that way
# marsh meadow by the creek: beetles
spawn beetle 3-4 9 13
spawn beetle 2-3 13 12
spawn beetle 3-4 6 14
# east of the crossing, toward the sinkhole
spawn rat 2 31 27
spawn rat 2-3 34 24
# along the creek and the north road
spawn beetle 5-6 33 7
spawn beetle 5-6 37 7
spawn beetle 2-3 22 8
# round the sinkhole
spawn rat 2-3 41 26
spawn rat 2-3 43 19
# Owner (Nov 20): more mobs in the little pockets in the trees, a bit of danger for new players without overrunning them.
spawn rat 3 9 22   # XP1 level check
spawn rat 1-2 11 24
spawn rat 1-2 15 34
spawn rat 3-4 3 33   # XP1 level check
spawn rat 1-2 33 35
spawn rat 1-2 31 37
spawn rat 2-3 44 21   # v0.212: moved out of Ironshell's glade
spawn beetle 5-6 45 8   # v0.212: beetles stay on the creek side, out of Ironshell's glade
spawn beetle 3-4 6 10
spawn beetle 5-6 36 6
# XP1 (owner, Dec 14): more spots to train; marsh beetles 3-4, creek beetles by Ironshell 5-6 (come back after the tunnel)
spawn beetle 2-3 19 14
spawn beetle 3-4 3 12
spawn beetle 5-6 41 9
spawn beetle 5-6 31 7
# small stories and wear (heart pass, v0.59)
obj town_gate 23 38   # v0.168: a stone gatehouse in a stone wall (matches Town 1's wall), gate open; v0.172: 6 x 4 footprint, the same gatehouse as in Town 1, walk through the arch
obj wagon 11 32
obj fallen_log 19 27
fog 3 10 17 8
# critters: moths at every light, crows on the signpost and the wagon, frogs on the creek banks, an owl over the
# crossing, fireflies over the marsh, rabbits in the meadows that bolt for the trees
critter moth 20.5 25.4 3
critter moth 37.6 24.0 2
critter moth 23.6 40.2 2
critter moth 28.4 40.2 2
critter moth 2.5 28.3 2
critter crow 27.6 28.0 1 high
critter crow 12.6 31.9 1 high
critter crow 15.5 29.6
critter crow 31.4 27.8
critter frog 30.5 11.6
critter frog 39.5 9.6
critter frog 18.5 14.4
critter frog 9.5 16.6
critter frog 4.5 17.6
critter owl 28.5 22.6
critter firefly 8 13 6
critter firefly 15 12.5 5
critter firefly 33 8 4
critter rabbit 9.5 22.5
critter rabbit 33.5 34.5
critter rabbit 14 36.5
critter rabbit 37.5 18.4
# secret: a chest at the end of a deer trail in the south-west woods
chest 5 38
# Ironshell (v0.132, owner, Nov 27): the big mossy beetle lives on his own in the far north-east corner, where the old path
# up to the chapel used to go; the path now ends in a little glade with a pond. Always home (a named, not a rare).
# v0.212 (owner, Nov 28: the pond read as a puddle by the creek): a real glade behind a line of trees,
# Dec 13 (owner: the tree line walled the glade off from the creek bank): two worn gaps through it, at x 39-40 and 43-44, a bigger pond set
# back from the creek, his mossy bed on the east bank (Dec 13, owner: the shed shell came out, too much for what it adds), the sinkhole path fading in at the south edge.
named ironshell 7 44 15   # XP1 (owner, Dec 14): harder than Gnawbone, a level 7 named to come back for
critter fishjump 39.5 14.6   # Dec 13 (owner): fish jump in Ironshell's pond too
critter frog 43.6 14.7   # Dec 13: moved off the fish bones by his shell
critter frog 36.6 15.4
critter frog 41.4 17.3
critter firefly 40 14 3
label 24 24 Crossroads
label 40 19 Sinkhole
label 25 9 Old bridge
label 11 11 Marsh
`
};
