// The boar cave (BOAR1, owner Dec 20), off Wolfwood where Greyfang's den was: one dark dirt room, levels 12-13. Three
// thornback boars (a pair west, a single east) and the Boar boss asleep on straw at the back. Light only seeps in from the
// way in (south), so the back is dark. Three solid earth pillars and four boulders to bait his charge into.
// Laid out from the approved mock (tools/boar_cave_mock.py round 2, same tiles: rows 0-13); its props are pictures from that
// mock (js/data/boarcave_props.js). Format: docs/map-format.md. Check and draw it: python3 tools/mapcheck.py js/data/maps/*.js
'use strict';
MAPS.boar_cave = {
  levels: [12, 13], // shown on the map when you tap a way in (js/minimap.js)
  name: 'Boar Cave', zone: [0, 0], tint: 'burrow', start: 'mouth', rules: '',
  enter: 'You duck under the slab into the dark. It stinks of wet earth and boar, and something big is breathing at the back.',
  tiles: [
    'EEEEEEEEEEEEEEEEEE',
    'EEEEEEEEEEEEEEEEEE',
    'EEEEEEEdddddEEEEEE',
    'EEEddddddddddEEEEE',
    'EEdddddddddddddEEE',
    'EEdddddddddddddEEE',
    'EEddddddddddddddEE',
    'EEdddddddddddddEEE',
    'EEEddddddddddddEEE',
    'EEEEEddddddddEEEEE',
    'EEEEEEEddddEEEEEEE',
    'EEEEEEEEdddEEEEEEE',
    'EEEEEEEEdddEEEEEEE',
    'EEEEEEEEdddEEEEEEE',
    'EEEEEEEEuuuEEEEEEE',
    'EEEEEEEEEEEEEEEEEE',
  ],
  things: `
# one way in and out: the slope up to the mouth in Wolfwood (south)
exit mouth 9 14 to=wolfwood at=boar_cave
# the only light: daylight seeping in at the slope, and a faint reach of it up the passage into the room
obj cave_daylight 9 14
obj cave_daylight 9 11 far
# three solid earth-and-rock pillars toward the middle (his charge crashes into them), four broken boulders
obj earth_pillar 6 5 0
obj earth_pillar 11 5 1
obj earth_pillar 9 6 2
obj cave_boulder 3 5 0
obj cave_boulder 14 6 1
obj cave_boulder 5 9 2
obj cave_boulder 11 9 3
# straw: his bed at the back (where you summon him), the boars' nests
obj straw_bed 8 3
obj straw_nest 4 8 0
obj straw_nest 13 8 1
# the boars: a pair west, a single east, separate pulls
spawn thornback_boar 12 5 8
spawn thornback_boar 12 3 7
spawn thornback_boar 12 14 8
# the Boar boss, asleep on his straw; summoned with a tusk when he isn't up (his fight: BOAR1's fight helper)
named boarboss 13 9 3 summon=straw_bed key=curled_tusk
label 7 2 Boss's straw
label 3 10 Way in
`
};
