# Screen-side architecture review (for the Godot 4.8 port)

Read-only, web build v0.863. Scope: drawing, animation, areas, UI, input, sound, tools. Builds on `brother-review.html` (BR); it doesn't re-check what BR already checked.

## 0. Against the earlier review (BR)
- **Agree:** BR #2 (the draw pass decides facing and frame), BR #6 (effects as registered kinds; `bellSolid` writes `map.hit`, anim.js:296-301), the DEV-panel and version notes, and the keep list (spellinfo.js, critters.js, the buildArea front door).
- **Found more:**
  1. **The player's facing has the same problem, plus it depends on fps.** `p8Face` (render.js:430-437) smooths by a fixed amount *per frame* (`*0.7+dx*0.3`, 434), not per second. At Godot's 120 fps the player would turn about twice as fast as at 60. It has to move into the tick and use `dt`. BR #2 only covered mobs.
  2. **The draw code uses the game's seeded dice.** Poison specks call `rng()` (render.js:1716), the seeded game roll (rng.js:2-3). The game's own rule is "looks only, never rng()" (anim.js:3), and the specks only appear when a monster is on screen, so test replays can drift. Small, but it's the kind of thing the port must not copy.
  3. **Input writes the player directly, with no "intent" step:** input.js:48, 101, 135 and ui.js:682, 904-910 set `player.tx/ty/target/sit`. Godot needs a step in between that turns taps and keys into requests (also the door for multiplayer and replays).
  4. **The HUD changes saved game state:** `ui()` (render.js:1889) calls `mmReveal` (minimap.js:145-154), which marks map pins found, writes to the log and saves.
  5. **The draw code spawns effects:** it pushes `parts` while drawing (render.js:1688-1717). It also flips `player.dir` and puts it back during the draw (render.js:1601, 1642).
  6. **All sound effects and ambience are made in code** (audio.js:33, 62, 182 on recipes in js/data/sounds.js and js/data/ambience.js, about 1,500 lines, no files). Only music is files (audio/, 11 mp3s).
- **Correction:** version tags are now **96** `?v=0.863` in index.html (BR said 62), plus "Prototype v" text that main.js:141 reads back with a regex.

## 1. File by file
| File | Purpose → domain it should own | Reaches into | Art |
|---|---|---|---|
| render.js (2008) | Camera, zoom, depth sort, light, building sprites, HUD. → Drawing only | Facing/frame (BR #2 + p8Face), `rng()`, parts, `ui()` doing minimap work; `time` is declared here (1360) but main.js:28 advances it | Sprites are text-row pictures (`mk`, 26). **Code-built:** gear dressing (`dress` 279, off-hands 348-383, `mkRags` 383), weapons turned to any angle (`tiltRows` 711, `weaponAt` 724, `p8Swing` 596), rider and legs (974-1072), auras/halo (306-315), target ring 928, shadow 935, chest 1351, flood 1150-1176, stairs 1985-2005, light stamps 910 |
| anim.js (1252) | Short animations, attack-beat timing | `bellSolid` (BR #6); `mobHurtWait` (192) means combat waits on a look table (BR's three-timing-tables note) | Mostly code: hands 63-100, bones 129-160/220, glows 233, ice ring 466, bell flip 318-338 |
| area.js (3432) | Map file → walk/hit grid (2963-3031), lights, spawns, fog. **Also paints every tile and prop in code** (415-2309) | Fine: this is the map code. Draft looks behind URL flags (3148-3432) are dead weight | **All code** (~35 `draw*` painters, own hash 3154) |
| map.js | Old Gate Road + `solidAt` (35) | Don't port the Gate Road | Code |
| minimap.js | Explored areas, minimap, full map | Reveal/pins/save run from the HUD (145) | Code (redraw in Godot) |
| fx.js | Numbers, particle lists, log | `moveToward` filed in the wrong place (BR) | — |
| frames.js | Top frames, portraits, cast bar (DOM) | Clean (says "only draws", 2) | Cut from sprites |
| critters.js, crows.js | Looks-only animals, Math.random. Keep | Ticked from world.js:1061 (good) | Sprites |
| ui.js (960) | Pad/grid, menus, bags, settings, log (DOM) | Writes player state (682, 877, 904-910) | DOM + icons |
| input.js | Pointers/keys, 3 walk modes, pinch, tap-target | Writes player state directly | — |
| pc.js | Moves the same buttons into a bar of 8 (7-12) | Button sizes shared with other files (BR) | — |
| audio.js / ambience.js | Synth engine / area beds | Clean | **Code-made sound → bake** |
| music.js | mp3s with gaps | Clean | Files, port as they are |
| perf.js, crash.js | FPS report, crash report | Clean; keep the owner's "copy report" | — |
| dev.js | ?dev panel | Sets `player.lvl/hp/cds`, `inv.copper` directly (7-39; BR) | — |
| spellinfo.js | Spell text from the real numbers. **Keep** | Clean | — |
| index.html, css/ (6) | DOM HUD; the script order is how the files depend on each other | Version in 97 places | — |
| art/, audio/ | art/ = drafts + palette only; the real art is text rows in js/data/*.js | — | — |

**The overall picture:** characters and monsters are *pictures stored as text*, easy to export. Ground, trees, buildings, props, gear on bodies, weapons in hands, riding, effects and all sound effects are *code*.

## 2. Proposed Godot layout
```
Main
 ├─ Game (Node, fixed tick; other helper's side) → writes a View per entity {dir, anim, beat, fx}
 ├─ AreaView (Node2D, one per area, from an imported .tscn)
 │   ├─ Ground   Sprite2D (exported ground.png; TileMapLayer later)
 │   ├─ FloorFx  Node2D (rings, flood, ground spells)
 │   ├─ Sorted   Node2D y_sort_enabled: props, trees, mobs, players, critters
 │   ├─ Dark     Sprite2D light.png (multiply) + moving lights as additive sprites
 │   ├─ Glow     Sprite2D glow.png (add) + Flames (unlit)
 │   └─ OverFx   sparks, beams, number pool
 ├─ Camera2D (whole-number zoom, pixel snap)
 └─ HUD CanvasLayer → Control tree + one Theme (Grave-iron)
```
- **8 directions:** `AnimatedSprite2D` + `SpriteFrames` (`stand_se`, `walk_se`, `atk_se`, `cast_se`…). The node only *reads* the View, so BR #2 and the p8Face problem are fixed by the structure.
- **Gear:** layer children (body by chest/legs look, head, off-hand, weapon), not one picture per outfit. Weapons are exported frames per direction × attack beat at the angles the game actually uses.
- **Darkness:** keep the pilot's method: an exported darkness picture (multiply) and glow picture (add) per area, with moving lights as additive sprites. Avoid many `PointLight2D`s on the Compatibility renderer: each one redraws everything it touches, and light was already the web game's slow part (perf.js FPS7 note, 10-13 ms in fights). One `CanvasModulate` per area for the tint is fine.
- **UI:** Controls updated by signals instead of `ui()` at 10 Hz. **Sound:** `AudioStreamPlayer2D` for sounds placed on the map, plus SFX/Music/Ambience buses.

### How areas get made from now on
| | Pros | Cons |
|---|---|---|
| A. Keep JS painting, export pictures | No redrawing; proven | Two engines forever; a change means a Chrome re-export |
| B. Make areas in the Godot editor | One tool | Redraw 35+ painters first; rewrite mapcheck.py |
| **C. Mix (pick)** | Text maps stay the source (Claude edits text well, and mapcheck.py stays). A Python importer turns each into a `.tscn` with exits, spawns and lights as nodes. Painted ground and props come from the exporter now and get swapped for drawn tile/prop sheets (TileMapLayer) one painter at a time (BAKE1) | Needs an importer; the JS painters stay alive until each one is replaced |

## 3. What the pilot proved, and what carries
- **Proved:** the same pixels at a steady 120 fps on the S23+ (the web game: 52-65 in fights). Drawing was the bottleneck.
- **Carry these patterns:** exporting from headless Chrome with the game's own draw functions (`tools/godot_export_area.py`, `_warrior.py`, `_wolf.py`); one feet anchor for every frame; `meta.json` + `things.json` with `sort_y` and fade boxes; `hit.png` as the collision picture; whole-number zoom; the see-through tree fade in 64 px cells (crossroads.gd `_fade`); multiply darkness + additive glow + unlit flames (flames.gd); `snap_2d_transforms_to_pixel` and `emulate_touch_from_mouse` (project.godot).
- **Don't carry:** rules inside view scripts (player.gd holds hp/gcd/bash; crossroads.gd holds hurt and respawn), a new `Label` per number, and facing set in `_process`.

## 4. Code-drawn art to bake or rewrite
- **Export as pictures (look is final):** area painters area.js:415-2309; chests render.js:1351; stairs 1985-2005.
- **Export per frame (finite set):** gear render.js:279-300, 348-383; weapon angles 711-800/596; rider + horse 974-1072; grave hands anim.js:63-100; bones 129-160; bell flip 318-338.
- **Rewrite as Godot effects (truly live):** target ring 928, shadow 935, auras 306-315, flood 1150-1176, fog area.js:2948, light stamps, particles, beams, ice ring anim.js:466.
- **Sound:** render every recipe to files with OfflineAudioContext, 3-5 versions each to stand in for the live wobble.

## 5. Input
- One **InputRouter** autoload turns touches and keys into intents (`move_vec`, `walk_to`, `target`, `use_slot(n)`, `zoom`). The tick applies them; nothing writes `player` directly.
- Touch in the world's `_unhandled_input`: joystick, tap-to-walk and hold-to-walk (settings.move, input.js:4-9), pinch. Pick the enemy on *press* (input.js:26-31, PLAY2). Buttons are Controls, so they take their own touches before the world sees them.
- **8-button bar:** one SlotBar scene; the phone pad/grid and the PC bar are two layouts of it (as pc.js does now). PC keys go through the `InputMap` (`slot_1..8`, `tab_target`, WASD).

## 6. Risks / unknowns
1. Layered gear has to line up in every pose, and some looks recolour the body (`dressPal` 287). Needs a small pilot first.
2. Weapon angles are worked out per degree today; we need the real list of angles before baking.
3. One big ground picture per area (the crossroads is 1472×1424) may hit phone texture limits on larger maps; split it above 4096 px.
4. Lights in boss fights (Malrec's finale): additive sprites still need an fps check.
5. Baked sounds lose their live variety.
6. Joined borders (join.js), flooding rooms and past-border monsters weren't in the pilot.

## 7. Questions for the owner (plain words)
1. Keep making maps as text files Claude edits (my pick), or move map-making into the Godot editor?
2. Put gear on characters as separate layers (my pick: far fewer pictures), or one finished picture per outfit?
3. Keep each area's ground as one painted picture for now, with tiles later as Art redoes each look (my pick)?
4. Sound effects: record each one into a few fixed versions (my pick), or rebuild the sound-maker in Godot?
5. Drop the old Gate Road and the draft-look flags (`?ground2` etc.) at the move (my pick: yes)?
