# godot/screen: the screen layer (GODOT2 layers 4 + 5), first slice

The first slice's main scene (`slice.tscn`, set as the project's main scene): the real crossroads, one Warrior, the
crossroads' real rats, beetles and Ironshell, all run by the rules layer (`godot/game/rules`). Portrait 720x1280.

**One rule:** the screen reads the game and never writes it. The only way in is `input_router.gd`, which turns touch,
mouse and keys into `Intent`s for the `Authority`. Everything else here reads `GameState` or listens to
`GameState.events`.

```
godot --path godot                                       # play it (PC: WASD / arrows walk, click or tap, keys 1-8 cast)
godot --headless --path godot --quit-after 600           # smoke test: must print no errors or warnings
python3 tools/godot_export_web.py                        # web build: godot-web/slice-<build>.html, index.html points to it
xvfb-run -s "-screen 0 720x1280x24" godot --path godot --rendering-driver opengl3 res://screen/tests/shots.tscn -- --out /tmp/shots
godot --headless --path godot res://screen/tests/input_check.tscn       # real touch events through the router
```

## Each step of a frame
1. `slice.gd` adds the frame's time to an accumulator and runs whole rules ticks of 1/30 s: for each, the router sends
   a held direction (`before_step`), then `HostAuthority.step`. Rules emit events; HUD and numbers hear them.
2. Then the screen catches up: actor views read positions, facing and poses; the camera follows you in whole zoom
   steps; trees fade; the ring, bars and HUD read the state.

## Who owns what
| File | Owns |
| --- | --- |
| `slice.gd`, `slice.tscn` | The one GameState + HostAuthority (crossroads map, spawns, the Warrior at the start), the fixed 1/30 s clock, wiring, camera zoom. |
| `view_zoom.gd` | How close the view is: pinch, wheel, glide, whole steps (render.js zoomSteps). |
| `soul_view.gd` | Your souls on the ground and the soul rushing back into you. |
| `bag_window.gd`, `loot_card.gd`, `death_panel.gd` | Bags, the card for a good drop, the death panel; the HUD owns them. |
| `summon_panel.gd` | "Summon Old Gnawbone?" at a named's spot, and the words the log says there. |
| `hero_set.gd`, `hero_body.gdshader` | The player's pictures: every move in 8 directions, painted by palette, weapons and shields as their own sheets. |
| `../sound/` | Sound, a listener (its README has the map): effects, ambience, music. |
| `ui_theme.gd` | One home for UI colours and sizes (the Grave-iron UI later changes it here). |
| `dev_menu.gd` | The test buttons (FPS report, +1 level, tunnel/crossroads, die, start over); they send `Intent.dev`. |
| `input_router.gd` | All input -> Intents: drag = joystick, quick tap = walk there, tap a monster = target + auto-attack, bar buttons and keys 1-8 = cast_slot, WASD / arrows, respawn. |
| `world_view.gd` | The area's pictures in the pilot's draw order: ground, fog, floor layer, y-sorted things and characters, darkness, glow, flicker, flames, overlay. See-through trees. |
| `flames.gd` | Flames drawn after the darkness (copied from the pilot). |
| `sprite_set.gd` | Loads one character's or monster's exported pictures and timing table (`assets/<name>/<name>.json`), once. |
| `actor_view.gd` | One player or monster: picks the picture from the rules' facing, pose and clocks (walk, idle, wind-up, bite with lunge, stun, death, fade). Placeholder if no pictures. No names over heads. |
| `actors.gd` | One view per player and monster; bodies to the floor; removed bodies fade out; "which monster is under this spot?". |
| `ring.gd` | The target ring under your target. |
| `bars.gd` | Small health bars over anyone hurt. |
| `pops.gd` | Floating numbers and words (hits, crits, misses, heals, Stunned, Level N!), a monster's hit timed to its bite frame. |
| `hud.gd`, `hud_bar.gd`, `action_slot.gd` | The portrait HUD: FPS and build id, your health, target frame (con colour), XP bar and level, 8-button action bar with cooldown sweep, log lines (XP, coin, loot, level up, death), respawn button. |
| `../version.gd` | The one build stamp (`BuildStamp.ID`), written by `tools/godot_export_web.py`. |
| `tests/step2_shots.tscn` | Plays step 2 with real touches (hole, pinch, fight, bag, Gnawbone, death, soul, reopen) and saves pictures. Run it after any screen change. |
| `tests/summon_shots.tscn` | Calls Gnawbone with real touches and shows Ironshell pulling into his shell. |
| `tests/ui_shots.tscn` | The bag, card and death panel on their own, with fake data. |
| `tests/shots.gd` | Screenshot driver (not exported): plays the slice through the router and saves pictures. |
| `tests/input_check.gd` | Headless check (not exported): ground tap walks, drag steers, monster tap targets + auto-attack. |

## Changing area
The rules move the player and say `area_changed`; `slice.gd` goes black for a frame, builds that area's `WorldView` (or takes back a kept one), moves ring, souls and bars into it, warms up its pictures behind the veil, then fades in. The rules stand still meanwhile (solo).

## Not in yet
The Grave-iron UI look (MENU1); separate effects (the blade over a monster in front of him, the thrown stone, hit marks, dust, buff looks); NPCs, critters, tunnel drips; areas past the crossroads and the rat tunnel.

`perf_report.gd`: the copyable FPS report. Each frame is filed as fight / walking / calm / dead; each second becomes a sample (fps, slowest frame, draw calls, objects, our own work, monsters near, spot). The HUD's "Copy FPS report" button puts the last 2 minutes on the clipboard as text.
