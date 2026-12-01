// Dungeon 1, floor 2: Brother Malrec's monastery, level 15. DRAFT 3 (owner, Nov 21). North is deeper.
// bell foundry (the Bellringer and two cultists; owner, Nov 21: Bellringer, wisp, Malrec) -> wisp room (old ritual hall round the ember pit: two packs, each a summoner
// with its big wisp already out; a wisp outlives its summoner) -> Malrec's sanctum (Malrec + two deacons, as built).
// Built in v0.66. Format: docs/map-format.md
'use strict';
MAPS.dungeon1_f2 = {
  name: 'Dungeon 1', zone: [27, -60], tint: 'vault', start: 'up', rules: '', instance: 1, wake: 'You wake at the foot of the stairs, under the flooded chamber.',
  enter: 'Water still drips from the steps behind you. Ahead, a cracked bell hangs in the heat of a casting pit.',
  tiles: [
    'XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX',
    'XXXXXXXXXXWWWssssssssWWWXXXXXXXXXX',
    'XXXXXXXXXWWssssssssssssWWXXXXXXXXX',
    'XXXXXXXXWWssssssssssssssWWXXXXXXXX',
    'XXXXXXXXWssssssssssssssssWXXXXXXXX',
    'XXXXXXXWWssssssssssssssssWWXXXXXXX',
    'XXXXXXXWssssssssssssssssssWXXXXXXX',
    'XXXXXXXWWssssssssssssssssWWXXXXXXX',
    'XXXXXXXXWssssssssssssssssWXXXXXXXX',
    'XXXXXXXXWWssssssssssssssWWXXXXXXXX',
    'XXXXXXXXXWWssssssssssssWWXXXXXXXXX',
    'XXXXXXXXXXWWWssssssssWWWXXXXXXXXXX',
    'XXXXXXXXXXXXXXXWssWXXXXXXXXXXXXXXX',
    'XXXXXXXXXXXXXXXX__XXXXXXXXXXXXXXXX',
    'XXXXXXXXXXXXXXXX__XXXXXXXXXXXXXXXX',
    'XXXXXXXXXXXXXXXX__XXXXXXXXXXXXXXXX',
    'XXXXWWWWWWWWWWWWssWWWWWWWWWWWWXXXX',
    'XXXXWssssssssssssssssssssssssWXXXX',
    'XXXXWsssPsssPssssssssPsssPsssWXXXX',
    'XXXXWssssssssssssssssssssssssWXXXX',
    'XXXXWsssssssssssKKsssssssssssWXXXX',
    'XXXXWssssssssssKKKKssssssssssWXXXX',
    'XXXXWssssssssssKKKKssssssssssWXXXX',
    'XXXXWsssssssssssKKsssssssssssWXXXX',
    'XXXXWssssssssssssssssssssssssWXXXX',
    'XXXXWssssssssssssssssssssssssWXXXX',
    'XXXXWsssPsssPssssssssPsssPsssWXXXX',
    'XXXXWssssssssssssssssssssssssWXXXX',
    'XXXXWWWWWWWWWWWWssWWWWWWWWWWWWXXXX',
    'XXXXXXXXXXXXXXXX__XXXXXXXXXXXXXXXX',
    'XXXXXXXXXXXXXXXX__XXXXXXXXXXXXXXXX',
    'XXXXXXXXXXX____________XXXXXXXXXXX',
    'XXXXXXXXXX______________XXXXXXXXXX',
    'XXXXXXXXX________________XXXXXXXXX',
    'XXXXXXXXX________________XXXXXXXXX',
    'XXXXXXXXX________________XXXXXXXXX',
    'XXXXXXXXX________________XXXXXXXXX',
    'XXXXXXXXX________________XXXXXXXXX',
    'XXXXXXXXXX______________XXXXXXXXXX',
    'XXXXXXXXXXXB__________BXXXXXXXXXXX',
    'XXXXXXXXXXXXXXXXVVXXXXXXXXXXXXXXXX',
    'XXXXXXXXXXXXXXXXVVXXXXXXXXXXXXXXXX',
    'XXXXXXXXXXXXXXXXVVXXXXXXXXXXXXXXXX',
    'XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX',
  ],
  things: `
# Floor 2: the Bellringer (+2), 2 packs (4 mobs + 2 big wisps), then Malrec and his two deacons.
# 4. BELL FOUNDRY (named, 15): the cult's brute swinging the broken clapper, a half-cast bell in its mould, two
# cultists with him (one pull). Toll (v0.79): 1.5 s wind-up, then stunned close in (longer the closer), slowed further out.
# At half health he wails and vanishes; the gate north opens.
# He stands at the far end, so you get a breather off the stairs. His chest won't open while he stands.
exit up 16 42 to=dungeon1 at=down lit
obj brazier 13 38
obj brazier 20 38
obj bell_mold 10 34
obj brazier 23 34
named bellringer 15 17 33 group=bell
spawn cult_zealot 15 14 34 group=bell
spawn cult_ashcaller 15 20 34 group=bell
chest 22 32
# v0.140 love pass: it's a foundry, so it looks like one: a cracked bell that came out of the mould wrong, firewood for
# the melt, a shovel left in the slag
obj fallen_bell 15 36
obj log_stack 11 32
obj shovel 12 37
# v0.79 (boss pass): the passage north stays shut by an iron gate until the Bellringer is driven off (wails and vanishes at half health)
seal 16 29 17 30 bellringer
# 5. WISP ROOM: the old ritual hall round its ember pit. Two packs, one each side, each a summoner with its big wisp
# (already summoned, hovering with the pack). Killing the summoner does NOT kill its wisp.
# v0.143 (D2): the pole censers by the ember pit are gone (they read as street lamps); the pit lights the room
obj banner 10 16
obj banner 23 16
obj candle 6 17
obj candle 27 17
obj candle 6 27
obj candle 27 27
spawn cult_summoner 15 8 22 group=west
spawn cult_zealot 15 9 24 group=west
spawn great_wisp 15 7 20 group=west
spawn cult_summoner 15 25 22 group=east
spawn cult_zealot 15 24 24 group=east
spawn great_wisp 15 26 20 group=east
# 6. SANCTUM: Brother Malrec on the dais with his two deacons (Rite of Mending, Ash Bolt, Candle Wake as built);
# the six candles in a ring are the ones that flare during Candle Wake
# v0.140 love pass: the dais is an altar now (Malrec stands in front of it), a carpet runs from the door up to him,
# candlesticks flank the altar. The pole censer that stood on the carpet's line is gone.
obj altar 15 3
obj carpet 16 5
obj candlestick 14 3
obj candlestick 19 3
# v0.140 (owner, Nov 27): the way out. After the finale the floor behind the altar splits and stairs rise up to daylight.
# The altar, Malrec and his deacons sit one row further south than before so the stairs have their own two rows.
outstairs 16 1
obj banner 11 1
obj banner 22 1
obj candle 10 6
obj candle 23 6
obj candle 12 3
obj candle 21 3
obj candle 12 9
obj candle 21 9
named malrec 15 16 4 group=sanctum
spawn cult_deacon 15 13 5 group=sanctum
spawn cult_deacon 15 20 5 group=sanctum
# v0.79 (boss pass): when Malrec dies the Bellringer and the Drowned Prior come back (the finale); the sanctum floods
# from the door, all but a ring of dry stone 3 tiles round the middle
# v0.311 (owner, Nov 30): the finale floods the whole room, wall to wall like the Prior's (ring=0: no dry ring).
finale 8 1 25 12 ring=0
# something alive
critter bat 16.5 36 2
critter moth 6.3 17 1
critter moth 27.3 27 1
critter moth 12.3 3 2
critter moth 21.3 9 2
fog 13 19 8 6
fog 9 2 16 8
label 16 31 4. Bell foundry: Bellringer
label 16 29 5. Wisp room (ember pit)
label 16 12 6. Malrec's sanctum
`
};
