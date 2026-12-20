# Areas in Godot (GODOT3 map importer, pilot: the crossroads)

Maps stay text (`js/data/maps/<area>.js`, checked by `tools/mapcheck.py`); Claude keeps editing them there. Two tools carry
an area over, and both can be re-run any time a map changes:

| Tool | Runs | Makes | What it holds |
| --- | --- | --- | --- |
| `tools/godot_import_map.py <area>` | node, about 1 s | `godot/game/areas/generated/<area>/area.json` | the rules data: tile grid, walk codes, slow ground, collision, objects with footprints and hitboxes, spawns, camps, named, exits, joins, edges, lights, flames, critters, townsfolk, chests, seals, lock-ins, bars, finale |
| `tools/godot_export_area.py <area>` | headless Chrome on the real game | `godot/assets/<area>/` | the pictures: `ground.png`, `things/*.png` + `things.json` (with `sort_y`), `light.png`, `glow.png`, `hit.png`, `meta.json` |

Run the export first, then the import: the importer folds the export's `hit.png` into `area.json` as the fine collision.

The importer runs the game's own code in node (`buildAreaGen` from `js/area.js`, with stand-ins for the browser) and
stops it just before the first painting step, so it reads the map exactly as the game does: no second copy of the
map rules to keep in step. `area.json` is plain JSON (not a `.tres`): the rules layer runs headless and only needs data,
JSON diffs cleanly, and it doesn't wait on the data layer's Resource classes (`godot/game/data/`).

Load it with `game/world/area_loader.gd` (plain data, no nodes). Check it headless:
`godot --headless --path godot --script res://game/world/check_area.gd -- crossroads`

## Collision: which part comes from where
- **From the text (the importer):** the tile walk map and the 4 px grid (HB1): `TILE_HIT`, `OBJECT_HIT`, `OBJECT_SOLID`, the
  "a tree only shows its trunk where it borders reachable ground" rule, and the curved cave walls and deep water (their
  edge shapes are maths, so node runs them too). Stored as `collision.coarse`.
- **From the builder only (the export):** the 1 px grid the game really walks on (HB2). It's read off the drawn pictures
  of bushes, rocks, rubble, wagons, logs and other props (their bottom outline), so it needs the painted area: only the
  browser export can make it (`hit.png`). Stored as `collision.fine`. The loader's `solid_at_px` uses it when present.
- Crossroads, text grid vs `hit.png`: 0.74% of pixels differ, and every difference is an HB2 thing read from its drawing
  (bush tiles 2,160 px, wagon, rubble, boulders, the frog rock, lanterns, the campfire, the log, the signpost). Everything
  else (trees, water edges, the gatehouse, the sinkhole) matches pixel for pixel. So: rules use `fine`; `coarse` is the
  fallback for an area not exported yet and a cross-check.
- Also builder-only: flame `sort_y` and `hidden` (set once the trees exist), the depth-sorted pictures, the baked light.

## How the screen layer puts an area together (as the pilot does)
All at 1 PNG pixel = 1 game pixel; pictures sit in `ground.png` space, which is map space plus `meta.json` `origin`
(352 px of edge on every side). `area.json` positions are map space: add `origin` to place them.
1. **Ground:** one `Sprite2D` with `ground.png` (the painted map, its edge strips and the neighbours' ground past joined
   borders). Tiles come area by area later, when Art redoes a look.
2. **Sorted world:** a `Node2D` with `y_sort_enabled`. Each entry of `things.json` is a `Sprite2D` at (`x`, `y`) whose sort
   point is its `sort_y`; players, mobs (from `area.json` spawns), townsfolk and critters go in the same node at their feet.
   `fades` things turn 40% see-through when you're behind them (rule in `meta.json`).
3. **Darkness:** `light.png` over everything, normal blend (it already holds the tint, the border fades and every fixed
   light cut out). Moving lights (spells, mobs that carry light) are added live as stamps.
4. **Glow:** `glow.png` with additive blend, then the flames (unlit, animated) at `area.json` `flames_px`, sorted by the
   export's `sort_y`; plus the small flicker stamps on lights with `w > 0`.
5. Fog, critters, the creek's wading look: live, from `area.json` (`fogs_px`, `critters_px`, `collision.wet`).

## What's missing for the other areas
- **Exports:** only the crossroads has `godot/assets/` pictures and `hit.png`. The importer already runs on all 9 maps
  (tested), but without an export they get only the coarse collision. Next: export every area, then import.
- **Joined borders (`join`):** the data is there (side, neighbour, dx, dy, stretch) and the export bakes the neighbour's
  ground, trees and light past the edge into this area's pictures. Not done: walking across without a load (both areas
  live at once, offset by dx, dy tiles) and which area owns a mob that walks over the line (`js/join.js` rules).
- **Dungeon floors:** `dungeon1` and `dungeon1_f2` are one run across two maps (`instance`, `no_respawn` on spawns). The run
  state (what's dead, which seals and chests are open, the clock) belongs to the rules layer, not this file.
- **Rooms that change:** seals, lock-ins, barred gates, the finale and flood water are listed as data (`seals`, `lockins`,
  `bars`, `finale`), but the tiles they shut or flood, the draining (`z` to `Z`) and the repainted floor are game-time
  rules still to build. The 1 px grid is the map as built (seals counted open, as the checker does): a shut seal must
  be laid over it at run time, the way `blocked()` in `js/map.js` reads `map.orig`.
- **Live objects:** the bell's swing (`bellSolid` writes collision during the fight), the stable horses, the orb's eye:
  exported as stills; their live parts are screen work.
- The picture export still uses the game's drawing; once Art moves a look to picture sheets (BAKE1) it carries over as is.
