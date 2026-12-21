# Map format: maps as text, checked by a script

Since Nov 18, 2026, every area map is a plain-text file. One character is one tile, so Claude can design, edit and review a map the way it edits any other file, and a checker script catches placement mistakes before the owner sees anything. **The game loads them** (since v0.22, `js/area.js`). In the game now: `crossroads` (where the game starts), `rat_tunnel`, `graveyard`, `crypt`, `wolfwood` (since v0.40) and `chapel` (since v0.62); `?area=<map>` starts in one, DEV → Teleport reaches each.

## Where things live
- `js/data/tiles.js`: the shared tables. `TILESET` (each tile character: name, walkable or not, colour, tags) and `OBJECTS` (buildings and props: size in tiles, how much open ground they need around them, which side the door is on, light radius). Add a tile or object here once and every map can use it.
- `js/data/maps/<area>.js`: one file per area (`graveyard.js`, `crypt.js`). Plain data, game-ready: each adds itself to `MAPS`.
- `js/area.js`: the game side. Reads a map file, paints its pixel-art ground once (tile and prop drawings in the moonlit palette), and builds its walk map, lights, spawns, fog and exits. A new tile or object needs a drawing here as well as a line in `tiles.js`.
- `tools/mapcheck.py`: the checker. It checks every rule below, then draws two pictures: the whole map with a coordinate ruler, and one phone screen at game scale from the way in.

## A map file
```js
MAPS.graveyard = {
  name: 'Sunken Graveyard', zone: [2, 64], tint: 'moonlit', start: 'east', rules: 'dead-inside',
  tiles: [
    ',,,,TT::TT,,,',   // one string per row, all the same width
  ],
  things: `
obj bell_tower 22 7            # an object from OBJECTS, top-left corner at x y
obj orb_stand 18 15 against    # 'against': set right beside a building on purpose (the checker skips its clear ring)
spawn corpse 4-5 12 27         # mob type, level or level range, x y
named skeleton_king 7 31 6 summon=throne key=crown_shard
rare weeping_bride 33 22
chest 27 41
exit east 47 35 to=crossroads lit
exit sinkhole 38 23 to=rat_tunnel at=mouth   # at = which exit you arrive by on the other side (when a map has two ways to the same place)
fog 9 24 13 13                 # x y width height
label 23 5 Bell tower          # text on the overview picture only
critter crow 22.5 4.9 1 high   # kind x y [how many] [high]: small living things (v0.49), tile units, decimals fine
npc smith 15.5 16.8            # townsperson x y (v0.160): feet position in tile units; tap them for their service
`
};
```
- `enter` (optional): the chat line when you arrive. `tint`: the area's light, from `AREA_TINT` in `js/area.js` (`moonlit`, `crypt`, `dusk`, `earth`, `wood`).
- Rat holes (`h`) are earth wall with a burrow in its face; the floor tile below each one is where Old Gnawbone's rats come out. Put them where the wall has floor directly below.
- `zone` is where the map's top-left tile sits on the Zone 1 layout (128 × 128).
- `edge` closes the area's outer edge with woods except for what crosses it. A list of `[side, first tile, last tile, 'road' or 'water', line, clear]`: `line` = `[[tiles out, tiles sideways], ...]`, the way it runs on in the next area (left out = straight); `clear` = open tiles kept either side (outside a gate). Keep both sides of a border on the same row. Outdoor areas only.
- `edgeThin` (CHAPEL1, Dec 20): `[[side, from, to, keep, dead], ...]` thins the closed wood past one stretch of an edge (`from`-`to` in tiles along it; `keep` = share of trees left, `dead` = share of those that are dead oaks), for a path beside the edge or a border where the neighbour is open ground. Works with `edge` or without. Nothing changes on maps that don't set it. **THIN1 (Dec 20): an optional 6th number, `room`,** spreads that stretch's trees at least that many tiles apart (dead oaks 1.6x), counting the map's own trees near the edge: single trees, never clumps. The Godot import carries the number but `area_loader.gd` needs the same rule.
- `join` (ED1, Dec 14) makes a border one for one: the neighbour's real ground, trees, props and light show past the edge, and crossing doesn't move the picture. `[side, map, dx, dy, from, to]`: this map's tile `x,y` is that map's tile `x+dx,y+dy`; `from, to` (optional) = the stretch of the edge it covers, when the edge leads to two places. Both maps need the line (opposite side, opposite numbers), on one line in the file. The two maps share 3 rows there (3 columns for an east/west border), the same tiles in both; the lower (or right-hand) map draws them, so props for those rows go in its file. You can cross anywhere in the gap in the trees on the outermost row that has an `exit` in it (a second gap, like a creek, needs its own exit line). The checker tests all of this. Code: `js/join.js`. **The way out needn't be the map's last row (Dec 15, Wolfwood to the graveyard):** when the neighbour reaches further in, put the exit on the row where the 3 shared rows end and limit the join with `from, to`; everything of that stretch past the exit must be closed woods (never seen or walked, the checker looks). Not for instances or maps that flood.
- `rim` on an exit (PIT1, Dec 18, the crossroads sinkhole): the exit is the hole (the object beside its tile, by its hitbox) and you go down from any side, by walking into it for a moment or tapping it; brushing past the edge does nothing. The exit's tile only marks where you climb back out (2+ tiles clear). Code: `rimStep` in js/path.js.
- `start` names the exit players arrive from; distances and the phone view are measured from there.
- `spawn ... route=x,y;x,y` (GD1, Dec 14): any spawn can walk a loop, like a named (the gravedigger's corpse on the path). `spawn ... lying=N`: waits unseen until someone comes within N tiles; placed on the tile right below a `fresh_dig` it climbs out of that grave. `obj fresh_dig x y old`: an old open grave, no spade. `chest x y small`: a half-buried lockbox (coin and maybe an orb, never gear), shut while any undead lives within 8 tiles of it. `npc digger`: the gravedigger.
- `named ... route=x,y;x,y;...` (optional): a wandering named's loop. The checker makes sure every point is open ground you can reach and draws the loop as a dashed line; `pack=N` is how many wolves walk with it.
- `npc` (v0.160, Town 1): a townsperson standing at their station, drawn from `js/data/townsfolk.js` with an idle loop. Kinds: `smith` (repairs), `gems` (enchanting, dust into orbs, buys orbs), `bank` (the shared bank), `marrow` (buys junk, sells orbs), `wizard` (talks; the main quest later), `fisher` (v0.190, Old Wick at the crossroads creek: talks only; place him so his float lands on drawn water). Tapping one walks you up and they open their service. Stand them on open ground in front of their building or stall (the checker says if one stands in something solid).
- `critter` (v0.49): looks only, never in the way. Kinds: `crow` (flies off when you come close, back once you've gone; `high` = perched up on a fence, roof or statue, drawn over everyone), `frog` (on open ground by water, plops in when you come close; with the flag `rock`, `critter frog 10.45 3.94 1 rock`, it sits on a `frog_rock` object, jumps off it into the water and climbs back out onto it once you've gone: x y = where its feet rest on top of the rock, about the rock tile's x + 0.45, y - 0.06; `frog_rock` is 1 × 1, on a `~` tile at the pond's edge), `moth` (circles the light it's placed at; the number is how many), `owl` (sits on a branch, blinks, turns its head to watch you), `firefly` (v0.59: drifts and blinks over a marsh or meadow; the number is how many), `rabbit` (v0.59: nibbles in the grass, bolts for the trees when you come close), `bat` (flutters round the spot), `deer` (v0.81: grazes in a clearing, looks up and watches you, bounds away when you come close), `eyes` (v0.81: a pair of pale eyes under dark trees that blink and vanish when you come near; place them on tree tiles), `cavefish` (v0.106: pale fish gliding under a pool's surface, darting when you come near; place it in the middle of the water). `dog` (Town 1: a golden village dog lying on its spot, asleep with its head on its paws; inside about 4 tiles its head comes up (over 0.3 s, never a snap) with a huff and it watches you, still lying down; inside about 2 tiles it barks 1-3 times, then rests a few seconds before barking again; once you've been past about 6 tiles for a few seconds its head goes back down; never gets up or moves; about 1.5 tiles long, so place it on open ground a tile clear of buildings and paths). `fishjump` (Dec 13: one per pond; every 18-35 s a small silver fish leaps out of the water in a short arc with a splash ring where it leaves and lands, only while you're within about 12 tiles; place it on a water tile in the middle of the pond, the checker wants it on `~`). Ripples on open water and smoke from a shack's chimney need no line. The checker wants frogs on open ground with water near, and moths near a light. `bubbles` (Dec 14, a pond: marsh gas bubbles swell and pop now and then within about 3 tiles of the spot, with a little pop; n = how many sources; must sit on a `~` tile).
- `bar x y id side` (v0.62): a gate tile that stays shut until you walk up to it from `side` (W, E, N or S); then it opens for good for every character (saved under `ashfen-gates`). From the other side it says it's barred. The chapel's east gate.
- Safe arrival (v0.77): no `spawn`, `named` or `rare` within 4 tiles of any `exit` (you land 1 tile off a doorway or stairs, 2 off a map edge (v0.94), and most mobs notice you from about 3). A doorway fires only on its own tile or another tile of the same stairs, steps or slope beside it, so put the exit on the tile you step onto at the door, and make two-wide stairs out of the same tile. The game also keeps mobs calm for a moment when you arrive.
- Mob camps (v0.62): spawns of mob types with `camp:1` (the cultists) standing within 3 tiles of each other fight as one camp; the first pulled shouts for the nearest other camp within 8 tiles if no wall or fence is in the way.
- `rules: 'dead-inside'` turns on the dead-area check for this map.
- `instance: 1` (Dungeon 1, in the game since v0.63): an instanced area (just you, or your group later). Nothing respawns while you're inside; walking in again is a fresh run (mobs, chests and seals all reset), timed for the run summary. A `chest` in an instance opens once per run, and won't open while a named within 6 tiles of it is still alive (5 before v0.66). **Floors (v0.66):** an instance can be several maps joined by exits (Dungeon 1: `dungeon1` and `dungeon1_f2`). Walking between them keeps the same run: what you killed stays dead, opened seals and chests stay open, the clock keeps running. Walking in from outside starts a fresh run and rebuilds every floor. The way out at the last boss takes you back out the way you came into the first floor. `wake: '...'` is the line you see when you respawn there.
- `seal x0 y0 x1 y1 object` (v0.63): those tiles are shut by a stone slab until you walk up to the first object of that kind. In an instance it shuts again every fresh run. The checker ignores it (it checks the map as if open).
- `finale x0 y0 x1 y1 ring=N` (v0.79, Dungeon 1's sanctum): when the dungeon's end boss (`end`) dies, the finale starts (the Bellringer and the Drowned Prior come back, `js/world.js` startFinale) and every open floor tile in x0..x1, y0..y1 floods over 60 s, farthest from the middle first and the doorway (the row below y1) sooner, all but a dry ring N tiles round the middle. Dying in the finale drains it; walking back into the room starts it again. The checker ignores it.
- A `seal` held by a named other than `drowned_prior` (v0.79, the Bellringer) draws as an iron gate that rises when he's driven off, instead of flood water.
- `lockin x0 y0 x1 y1 named room=rx0,ry0,rx1,ry1` (v0.71, the Drowned Prior's chamber): step into the room rectangle (a couple of tiles past the door) while that named is up and the door tiles x0..x1, y0..y1 shut behind you (a portcullis), then every dry walkable floor tile in the room turns to flood `z` (slow), spreading from the middle over about 3 s; tiles under objects stay dry. The named's death opens the door (and a `seal` on the same named drains the water); dying in the room puts the water back and opens the door. The checker ignores it.
- `seal x0 y0 x1 y1 named` (v0.66): if the last word is a named on the same map (`drowned_prior`), the tiles stay shut until that named dies; drawn as flood water over the steps. If the map has flood water, his death also **drains it**: every `z` becomes `Z` (drained: wet stone, walkable, not slow) and the floor is painted again.
- **Lantern looks (Dec 20):** `obj lantern x y [w] look=A|B|C` (A wooden gallows post, B stone lantern on a footing, C crooked rope-lashed post; A if none).
- **The boar cave (BOAR1, Dec 20):** tint `burrow` (very dark earth: light only from what the map places); `obj cave_daylight x y [far]` is daylight seeping in at a way in (no drawing; `far` = the fainter, wider reach up a passage). Picture props (drawn in a tool, exported with `tools/picdata.py`): `boar_cave_mouth` + `boar_cave_path` (Wolfwood), `earth_pillar x y 0|1|2`, `cave_boulder x y 0-3`, `straw_bed` (the boss's summon spot), `straw_nest x y 0|1`. A `spawn`/`named` line for a monster the game doesn't have yet is skipped (the Boar boss until his fight lands).
- **Campfire looks (Dec 20):** `obj campfire x y look=A|C|D|E` (A stone ring, C low pit, D river stones, E old mossy pit; A if none), after `pot` / `half` if any.
- **The rite (Dec 20):** any fen chanter, zealot or Brother Tallow whose spot is within ~3.5 tiles of an `ash_circle` chants round it until pulled (no extra word needed; js/world.js `RITE`). **A `rare` line has no level** (`rare <type> x y`; the rare's level comes from its type): an extra number shifts x and y, and the map checker now stops on it.
- `lying=1` on a `spawn` line (Dec 14, Dungeon 1's cistern): it lies face down (in water if it's on `z`) and doesn't wander or notice anything until someone comes within about 3.5 tiles, or it or its pack is hit or pulled; then it gets up (0.7 s) and fights. `lying=L` lies with its head to the left. Needs a lying picture (`LIE_SPR`: corpse and skeleton so far); other monsters just stand.
- `group=<name>` on a `spawn` or `named` line (v0.63): puts it in that group whatever its kind, so they fight together (Brother Malrec and his deacons). Without it, packs and camps group by distance as before.
- `wade: 1` (v0.64, the crossroads): the map's `~` water can be waded, slowed like flood water. **`land=x,y` on an exit (v0.172):** where you step out on the other map, in tiles (decimals allowed), so a gate's two sides line up exactly. `startAt: [x, y]` (v0.64): where you start and wake when the start exit can't be stood next to (the crossroads' closed town gate). Tile `L` **palisade** (v0.64): a log wall. Tile `Q` **rail_gate** (v0.190): a shut farm gate in a rail fence (`j`); two side by side make a two-leaf gate.
- Tile `z` **flood** (v0.63): walkable water that slows anyone wading it to 60% (you, pets and mobs; floating things skim over).
- New in Nov 20 for the chapel and Dungeon 1: tiles `Y` pew, `z` flood water (walkable; it will slow you and mobs), `N` bone niche (a wall with a skull shelf), `V` steps (walk down between rooms of one map), `K` ember pit; objects well, book_pyre, torn_banner, pack, altar, window (stained glass, on a wall), table, cage, bell_mold.
- Coordinates count from 0 at the top-left; x goes right, y goes down. The overview picture has a ruler every 4 tiles, so notes like "move the shack to 2,20" work.

## What the checker enforces
Errors (must fix):
- Every row the same width, every character in `TILESET`.
- Objects fit on the map, sit on the right ground, don't overlap, keep their clear ring of open ground (rubble at a building's foot is allowed), and their door opens onto open ground.
- Graves never touch a building (no gravestones on a bell tower).
- Mobs, named, rares, chests and exits stand on open ground, never inside scenery or a building.
- Everything can be reached on foot from the way in.
- `dead-inside`: no living grass, trees or bushes inside the fence or wall.

- Exits between maps: the map an exit leads to must have the `at=` exit it names (error) and a way back (warning).

Warnings (look at them):
- Dead ends (a tile with one way out), sealed pockets nobody can reach.
- Lonely graves (graves sit in rows), rubble with nothing nearby it could have fallen from.
- A mob much stronger than one farther in (difficulty grows with distance).
- The way in, and any exit marked `lit`, with no torch or brazier near it.

It also prints the farthest walk from the way in, in tiles and seconds.

## How Claude uses it
1. Edit the map file (or a quick painter script for a first draft, then edit the file by hand from there).
2. `python3 tools/mapcheck.py js/data/maps/*.js --out out/`; fix every error, judge every warning.
3. Look at both pictures, then show the owner. Owner notes go back into the file, and any new rule goes into `docs/area-rules.md` and, if it can be checked, into the checker.

Pictures go to `out/` (not saved in the repo). Needs Python 3 with Pillow.


## Partly solid objects (v0.86)
An object with `blocks = 1` is solid on its whole footprint unless `OBJECT_SOLID` in `js/data/tiles.js` gives it a mask: one string per footprint row, top to bottom, `#` = solid, `.` = open. Used for the giant tree, whose open ground behind the trunk you can walk on. The game and `tools/mapcheck.py` both read the mask.

## Object options (v0.87)
An `obj` line may end with one optional word after x y, passed to the drawing as `o.opt`. So far: `obj wolf_tracks x y sw` is a line of paw prints going that way (n ne e se s sw w nw; v0.559). `obj campfire x y pot` hangs a stew pot over the fire (steam drawn live). `obj lantern x y w` (ED1c): the lamp post's arm and lantern hang out to the west instead of the east (flame and glow move with it). v0.103 (crypt love pass): `obj coffin x y <version>` (stone, cracked, ajar, candle, wood, wood_ajar, wood_broken, small), `obj sarcophagus x y <knight|cracked|plain>`, `obj bone_wall x y slump`, `obj feast_table x y <L|R>` (which end is the outer one). The word `half` (alone, or after the version) draws the object half a tile to the right, to sit on a room's middle line when its width doesn't fit (it still blocks its own tiles): `obj throne 20 3 half`. The checker warns when a `cobweb` isn't where two walls meet.
