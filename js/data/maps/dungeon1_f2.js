// Dungeon 1, floor 2: Brother Malrec's monastery, level 15. DRAFT 3 (owner, Nov 21). North is deeper.
// cistern (Dec 14, owner: the Prior's flood drained down here, his drowned dead with it; two packs round a shallow pool) ->
// bell foundry (the Bellringer and two cultists; owner, Nov 21: Bellringer, wisp, Malrec) -> wisp room (old ritual hall round the ember pit: two packs, each a summoner
// with its big wisp already out; a wisp outlives its summoner) -> Malrec's sanctum (Malrec + two deacons, as built).
// Built in v0.66. Format: docs/map-format.md
'use strict';
MAPS.dungeon1_f2 = {
  levels: [15, 15], // shown on the map when you tap a way in (js/minimap.js)
  name: 'Dungeon 1', zone: [27, -60], tint: 'vault', start: 'up', rules: '', instance: 1, wake: 'You wake at the foot of the stairs, under the flooded chamber.',
  enter: 'Water still drips from the steps behind you and runs on ahead, down into an old cistern. Something lies face down in it.',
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
    'XXXXXXXXX____P______P____XXXXXXXXX',
    'XXXXXXXXX________________XXXXXXXXX',
    'XXXXXXXXXX______________XXXXXXXXXX',
    'XXXXXXXXXXXB__________BXXXXXXXXXXX',
    'XXXXXXXXXXXXXXXX__XXXXXXXXXXXXXXXX',
    'XXXXXXXXXXXXXXXX__XXXXXXXXXXXXXXXX',
    'XXXXXXXXXWWWWWWWssWWWWWWWXXXXXXXXX',
    'XXXXXXXXXWssssssssssssssWXXXXXXXXX',
    'XXXXXXXXXWssssssssssssssWXXXXXXXXX',
    'XXXXXXXXXWsssszzzzzzzsssWXXXXXXXXX',
    'XXXXXXXXXWssszzPzzPzzsssWXXXXXXXXX',
    'XXXXXXXXXWssszzzzzzzzsssWXXXXXXXXX',
    'XXXXXXXXXWssssszzzzzssssWXXXXXXXXX',
    'XXXXXXXXXWssssssssssssssWXXXXXXXXX',
    'XXXXXXXXXWssssssssssssssWXXXXXXXXX',
    'XXXXXXXXXWWWWWWWssWWWWWWWXXXXXXXXX',
    'XXXXXXXXXXXXXXXX__XXXXXXXXXXXXXXXX',
    'XXXXXXXXXXXXXXXX__XXXXXXXXXXXXXXXX',
    'XXXXXXXXXXXXXXX_VV_XXXXXXXXXXXXXXX',
    'XXXXXXXXXXXXXXXXVVXXXXXXXXXXXXXXXX',
    'XXXXXXXXXXXXXXXXVVXXXXXXXXXXXXXXXX',
    'XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX',
  ],
  things: `
# Floor 2: the cistern (2 packs of the drowned dead, 6 mobs), the Bellringer (+2), 2 packs (4 mobs + 2 big wisps), then Malrec and his two deacons.
# 4. BELL FOUNDRY (named, 15): the cult's brute swinging the broken clapper, a half-cast bell in its mould, two
# cultists with him (one pull). Toll (v0.79): 1.5 s wind-up, then stunned close in (longer the closer), slowed further out.
# At half health he wails and vanishes; the gate north opens.
# He stands at the far end, so you get a breather off the stairs. His chest won't open while he stands.
# 3b. CISTERN (owner, Dec 14 route review: the stairs used to drop you ~10 tiles from the Bellringer, straight after the
# Prior; this is the one stretch that had no packs). The old monastery cistern the Prior's flood drained into: his drowned
# dead washed down with it. Stone-lined, 14x8 inside (rows 43-50), a shallow pool in the middle (z: wade it and you're
# slowed) with two pillars of the vault standing in it, dry flagstone all the way round. Six drowned dead round the pool
# (were two packs; one ambush since Dec 14 15:41, below). Three of them wait at the pool's edge (lying=1; owner Dec 14:
# made from what we have: corpses under the water claw up out of it, the skeleton waits as a heap of bones that flies back
# together) and rise when someone comes within ~3.5 tiles, or when they or a packmate are hit or pulled (js/world.js lieUp).
# All six look, sound and are named as drowned monks (js/rise2.js, owner Dec 24); the lines keep corpse / skeleton for their numbers.
# No chest here (floor 2 keeps its one chest by the Bellringer).
# Rows 40+ were pushed south 14 rows for it: the stairs up were rows 40-42 (exit at 16,42), now rows 54-56 (exit at 16,56).
exit up 16 56 to=dungeon1 at=down lit
# a candle left burning either side of the top step (the way back up is marked)
obj candle 15 54 look=A
obj candle 18 54 look=A
# two wall torches on the north wall, either side of the door on to the foundry
obj sconce 12 42
obj sconce 21 42
# The ambush (owner, Dec 14 15:41: "when they walk in, all of the enemies spawn and go towards them... extra trash XP"):
# the room looks empty (two bone heaps, still water). All six are one group and wait (lying=7: anyone within 7 tiles,
# i.e. stepping through either door); the moment one wakes they all rise: corpses claw up out of the water or the floor,
# the skeletons fly back together from their bone heaps, and the lot come at you. Kite them.
spawn skeleton 15 11 45 group=cis lying=7
spawn corpse 15 11 48 group=cis lying=7
spawn corpse 15 13 46 group=cis lying=7
spawn corpse 15 22 46 group=cis lying=7
spawn skeleton 15 20 45 group=cis lying=7
spawn corpse 15 20 47 group=cis lying=7
# what the water brought down with it: a coffin from the catacomb smashed against the wall, bones and a skull pile in the
# corners where the water left them, damp-loving glow caps, cobwebs where the walls meet
obj smashed_coffin 10 50
obj skull_pile 23 50
obj gnawed_bones 12 50
obj gnawed_bones 22 43
obj urn 23 43
obj glow_caps 10 47
obj glow_caps 21 50
obj cobweb 10 43
fog 12 44 10 6
# the way north is lit: a torch either side of the gate (LEFT4, Art 1, Dec 24)
obj sconce 14 30
obj sconce 19 30
obj brazier 13 38
obj brazier 20 38
obj bell_mold 10 34
obj brazier 23 34
# Cover (owner, Dec 18: the hop is gone; dodge the toll by putting something heavy between you and the bell): two old
# stone pillars hold up the foundry roof, one either side of the room, three tiles from the middle, a row in from the
# braziers; the fallen bell and the bell mould hide you too (tollCover, js/world.js).
named bellringer 15 17 33 group=bell
spawn cult_zealot 15 14 34 group=bell
spawn cult_ashcaller 15 20 34 group=bell
chest 22 32
# v0.140 love pass: it's a foundry, so it looks like one: a cracked bell that came out of the mould wrong, firewood for
# the melt, a shovel left in the slag
obj fallen_bell 15 36
# ED1b (Dec 18): firewood, warm fresh-cut wood (the grey woodcutters' log_stack read as stone balls here)
obj firewood 11 32
obj shovel 12 37
# v0.79 (boss pass): the passage north stays shut by an iron gate until the Bellringer is driven off (wails and vanishes at half health)
seal 16 29 17 30 bellringer
# 5. WISP ROOM: the old ritual hall round its ember pit. Two packs, one each side, each a summoner with its big wisp
# (already summoned, hovering with the pack). Killing the summoner does NOT kill its wisp.
# v0.143 (D2): the pole censers by the ember pit are gone (they read as street lamps); the pit lights the room
obj banner 10 16
obj banner 23 16
obj candle 6 17 look=C
obj candle 27 17 look=C
obj candle 6 27 look=C
obj candle 27 27 look=C
spawn cult_summoner 15 8 22 group=west
spawn cult_zealot 15 9 24 group=west
spawn great_wisp 15 7 20 group=west
spawn cult_summoner 15 25 22 group=east
spawn cult_zealot 15 24 24 group=east
spawn great_wisp 15 26 20 group=east
# 6. SANCTUM: Brother Malrec on the dais with his two deacons (Rite of Mending, Ash Bolt, Candle Wake as built);
# the six single candlesticks in a ring flare during Candle Wake and fly to him at half health (owner, Dec 16)
# v0.140 love pass: the dais is an altar now (Malrec stands in front of it), a carpet runs from the door up to him,
# candlesticks flank the altar. The pole censer that stood on the carpet's line is gone.
obj altar 15 3
obj carpet 16 5
# (Dec 19 23:16, owner: the two candlesticks lying by the altar didn't read; removed)
# v0.140 (owner, Nov 27): the way out. After the finale the floor behind the altar splits and stairs rise up to daylight.
# The altar, Malrec and his deacons sit one row further south than before so the stairs have their own two rows.
outstairs 16 1
obj banner 11 1
obj banner 22 1
obj candlestand 12 3
obj candlestand 21 3
obj candlestand 9 6
obj candlestand 24 6
obj candlestand 12 10
obj candlestand 21 10
named malrec 15 16.5 4 group=sanctum   # centred on the altar (owner, Dec 19 23:05): the altar and the candlestands are centred on x 16.5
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
# (owner, Dec 19 23:16: no moths at Brother Iris's candles; removed from his sanctum)
fog 13 19 8 6
fog 9 2 16 8
label 16 47 3b. Cistern (drowned dead)
label 16 31 4. Bell foundry: Bellringer
label 16 29 5. Wisp room (ember pit)
label 16 12 6. Malrec's sanctum
`
};
