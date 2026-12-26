# godot/screen: the screen layer (GODOT2 layers 4 + 5), first slice

The first slice's main scene (`slice.tscn`, set as the project's main scene): the real crossroads, your character (any of the 14 classes, switched without restarting), the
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
| `loot_card.gd`, `death_panel.gd` | The card for a good drop, the death panel; the HUD owns them. |
| `bags/` | One window, three tabs (Gear & bags, Bank, Journal), under the frames down to the foot of the page. `bags_window.gd`: tabs, what is picked, the card at the foot, every request to the rules; `open_tab(name)`, `spot(what)` for the tour's glow, `use_portrait(frames)`. Pages: `gear_page.gd`, `bank_page.gd`, `journal_page.gd` (facts: `rules/journal.gd`). Parts: `item_card.gd`, `bag_squares.gd`, `bag_doll.gd` (you, in your gear), `flow_text.gd`, `item_words.gd`, `tap_area.gd`. `bag_button.gd` goes once the portraits are in. Check: `tests/bags_shots.tscn` (`--class magician`). |
| `town_words.gd`, `act_button.gd`, `outside_tap.gd` | The log and banner words for `service`, `service_refused`, `dusted`, wearing; a button with a second line and a red kind, laid out in rows (`flow`); "a quick tap outside closes it". |
| `tests/shops_shots.tscn` | Trades with everyone in Town 1 by real touches and saves pictures. |
| `hero_set.gd`, `hero_body.gdshader` | A class's pictures (`assets/<class>/`, `tools/godot_export_hero.py`): every move in 8 directions, painted by palette, weapons and off hands as their own sheets; `acts.json` says which clip each ability plays (per level 10+ choice and what the hands hold), so ActorView has no class code. Only the class being played is kept loaded. |
| `player_switch.gd` | Switching class without restarting: saves you, swaps the character in through the save, re-wires every listener holding `me` (HUD, router, ring, souls, pops, sound, keeper, perf). The start class is the last one played (Settings `class`). |
| `start/` | What you see first (MENU1). `start_screen.gd`: title, Play, What's new, Settings over it (`hud._settings_over_start`). `campfire.gd`: your characters round the fire on a filmed picture (`assets/start/campfire.png`; run `tests/start_backdrop.tscn` again when the crossroads' fire changes), up to 14 places. `title.gd` (`tools/start2/logo.py`). `new_character.gd`: classes, name; also asks an old character for one. `name_field.gd`: a real browser text box over the page, so the phone's keyboard opens. What may be in a name: `game/rules/char_name.gd`. Checks: `tests/start_shots.tscn`. |
| `hero_figure.gd` | A character standing or sitting outside the world, in what it wears (your bags, the start screen). |
| `quest_line.gd` | The Seeing Stone and the current quest under your health; also the quest line's log lines and banners. `tap_me` = the tour's "tap this" pulse. |
| `stone_window.gd` | The stone's window: turn in, make an orb, auto-disenchant. |
| `seeing_stone.gd`, `stone_eye.gd`, `stone_stand.gd` | The stone's picture (`assets/stone/`, `tools/godot_export_stone.py`) and its one shared eye; the one over your head when there's news; the big one's eye in Town 1. Pictures and touch checks: `tests/quest_shots.tscn`. |
| `tour_glow.gd` | The wizard's tour: the pulsing edge round what to tap next (`Tutorial.hint`, found by the windows' `spot(what)`), the words when he hands you something. New characters get the tour unless `PlayerSwitch.tours` is off (it is in `screen/tests/` scenes). |
| `tests/tour_shots.tscn` | Plays the tour with real touches on whatever glows and saves pictures. |
| `summon_panel.gd` | "Summon Old Gnawbone?" at a named's spot, and the words the log says there. |
| `hero_set.gd`, `hero_body.gdshader` | The player's pictures: every move in 8 directions, painted by palette, weapons and shields as their own sheets. |
| `../sound/` | Sound, a listener (its README has the map): effects, ambience, music. |
| `talk_panel.gd` | What a townsperson says: portrait, name, line (italics for what they do), "Tap to go on", buttons. Shows `p.talk`; sends `Intent.talk`. |
| `hud_windows.gd` | The one place for windows: which is open, `open_window` from the rules, `Intent.window` back, room for the talk panel (a window it can't fit above slides down; the loot card, banner and top questions slide under it). A new window: `windows.add(&"stable", stable)` in hud.gd; one with tabs: `add_tabs`. A window that fills the page (`UiWindow.top_y`) starts lower under a talk. Its own requests become Intents in `input_router.gd` setup. |
| `ui_theme.gd` | One home for UI colours and sizes (the Grave-iron UI later changes it here). |
| `dev_menu.gd` | The test buttons (FPS report, +1 level, finish quest step, tunnel/crossroads, die, start over); they send `Intent.dev`. |
| `input_router.gd` | All input -> Intents: drag = joystick, quick tap = walk there (only with Settings, Movement on tap), tap a townsperson = `Intent.tap_folk` (they win over a monster at the same spot, as in the web), tap a monster = target + auto-attack, bar buttons and keys 1-8 = cast_slot, Tab, Z, C / B, X, M, Esc, Shift+1-6; tells the rules the settings they need (`send_options`), WASD / arrows, respawn. |
| `world_view.gd` | The area's pictures in the pilot's draw order: ground, fog, floor layer, y-sorted things and characters, darkness, glow, flicker, flames, overlay. See-through trees. |
| `area_water.gd`, `area_water.gdshader` | The water that always moves (see "Moving water" below); a child of the ground picture. |
| `flames.gd` | Flames drawn after the darkness (copied from the pilot). |
| `sprite_set.gd` | Loads one monster look's sheet and timing table (`assets/<look>/<look>.png` + `.json`, `tools/godot_export_mob.py`), once. Every frame is an AtlasTexture on one canvas, so all share one anchor and a crowd draws in few calls. |
| `area_bits.gd` | What the web draws by code round the monsters: rings of fire, bolts, and the townsfolk: `GameState.folk` as it is now, idle or walking, whoever comes or goes (`assets/folk/`, `tools/godot_export_folk.py`). |
| `actor_view.gd` | One player or monster: picks the picture from the rules' facing, pose and clocks (walk, idle, wind-up, bite with lunge, stun, death, fade). Placeholder if no pictures. No names over heads. |
| `sprite_set.gd` | Loads one character's or monster's exported pictures and timing table (`assets/<name>/<name>.json`), once. |
| `actor_view.gd` | One player, pet or monster: a player's clips come from his class's data (casts follow the bar the way js/anim.js castHoldFrame does; leaps, Feign Death, a Bard's lute held while calm); picks the picture from the rules' facing, pose and clocks (walk, idle, wind-up, bite with lunge, stun, death, fade). Placeholder if no pictures. No names over heads. |
| `actors.gd` | One view per player and monster; bodies to the floor; removed bodies fade out; "which monster is under this spot?". |
| `ring.gd` | The target ring under your target. |
| `bars.gd` | Small health bars over anyone hurt. |
| `pops.gd` | Floating numbers and words (hits, crits, misses, heals, Stunned, Level N!), a monster's hit timed to its bite frame. |
| `hud.gd` | The portrait HUD: makes and places everything here, opens any window by name (`open`). |
| `frames/` | The top of the screen, 1 for 1 with the web game. `top_frames.gd` holds the parts and says how far down they reach (`left_bottom`, `right_bottom`; hud_windows.gd moves the quest line, minimap and talk by it), `portrait_rect()`, signal `portrait_pressed`. `unit_frame.gd` one frame, `own_face.gd` your portrait in your armour, `portraits.gd` the monsters' (`tools/godot_export_portraits.py`), `effects.gd` the list of what is on you or your target (a new effect gets its line there), `fx_row.gd` the icons, `pet_row.gd`, `own_cast.gd`, `fps_badge.gd` (FPS and build id at the minimap). Pictures and touch checks: `tests/frames_shots.tscn`. |
| `bar/action_bar.gd` | Everything under the thumbs: eight spells, Back / Next, Sit, pet buttons and pictures, sword, Menu, Mount, arranging (`arrange(on)`), the new-spell glow. Asks with `asked(Intent)`; says `menu_pressed`, `log_pressed`, `said`. `spot(what, n)` = where one stands. Draws in four layers (plates and pictures, shades, words, what moves), each only when it changed. |
| `bar/bar_layout.gd`, `bar_paint.gd`, `bar_button.gd`, `sword_panel.gd` | Where the buttons stand per size, hand and layout (grid or round pad), in the web's css px; how they are drawn (plain rectangles, so the bar is a few draw calls); one button's state; Pick next / Auto / Chat log. |
| `tests/bar_shots.tscn` | Plays all of that with real touches and saves pictures. Rules half: `game/tests/targeting_test.gd`. |
| `../version.gd` | The one build stamp (`BuildStamp.ID`), written by `tools/godot_export_web.py`. |
| `fx/` | Effects and small life, a listener (see "Effects" below). |
| `tests/fx_shots.tscn` | The Godot half of `tools/godot_fx_compare.py`: effects side by side with the web game. |
| `tests/draw_count.tscn` | Draw calls at the campfire and in a 6-monster fight, effects shown and hidden. |
| `tests/talk_shots.tscn` | Talking with real touches in Town 1, the crossroads and the graveyard, a second finger, windows, the wizard walking; pictures. `--headless` = checks only. |
| `tests/step2_shots.tscn` | Plays step 2 with real touches (hole, pinch, fight, bag, Gnawbone, death, soul, reopen) and saves pictures. Run it after any screen change. |
| `tests/class_shots.tscn` | Every class through the real class switch, standing and using each button at a beetle, plus the picker open: one contact sheet per class (`-- --out /tmp/cls --classes wizard,bard`). |
| `tests/summon_shots.tscn` | Calls Gnawbone with real touches and shows Ironshell pulling into his shell. |
| `tests/ui_shots.tscn` | The bag, card and death panel on their own, with fake data. |
| `tests/shots.gd` | Screenshot driver (not exported): plays the slice through the router and saves pictures. |
| `tests/input_check.gd` | Headless check (not exported): ground tap walks, drag steers, monster tap targets + auto-attack. |

## Bringing an area up to today's web game
Whenever Art changes one: `python3 tools/godot_export_area.py <area>`, `godot_pack_atlas.py <area>`, `godot_import_map.py <area>`, `godot --headless --path godot
--import`, `bash tools/godot_bake_areas.sh`; a dungeon floor also `godot_export_rooms.py <floor>`; then `godot_export_life.py <area>`. A second run changes only preview.png
and shot_game.png. The export holds everything still: no gust, no moving water (past a joined border neither: live water has to draw the neighbour's side too).
- `flames.gd` also plays the hand lantern and the gem stall's lamp (strips) and the stones' sparkle (`glint`).
- `area_glow.gd`: daylight shafts, the rat tunnel's one daylight (`day.png`, ready-multiplied: its import must keep `fix_alpha_border=false`), dust in light by a doorway (`spills`).
- Monsters: re-run `godot_export_mob.py <type>` one type at a time and look at git status. It deletes other files in the look's folder: put back `king_moves.png` and `iris_moves.png`.
- A swinging monster is drawn over whoever it hits: `actor_view.gd _nearer`, for all of them, bosses too.
- Walls: `game/tests/slide_test.gd` holds `Pathing.step_toward` to the web's own `moveToward`.

## Changing area
`ahead.gd` makes the area over the border you are nearing ready in small pieces (`WorldView.begin/step`, `WorldLife.begin/step`; big pictures by the slab, `area_pics.gd`), then hands it to slice.gd's kept areas: a crossing on foot then needs no black. Anything new an area needs goes into one of those step lists, or it lands in the crossing frame. After re-exporting an area's pictures run `bash tools/godot_bake_areas.sh` (every build does); without it the PNGs are used, whole.
The rules move the player and say `area_changed`; `slice.gd` goes black for a frame, builds that area's `WorldView` (or takes back a kept one), moves ring, souls and bars into it, warms up its pictures behind the veil, then fades in. The rules stand still meanwhile (solo).

## Effects (fx/)
`FxHome` (made by slice.gd) hears the rules' events and plays what `fx_kinds.gd` lists: the one list of effect kinds, what each
ability, buff and monster mark shows. Another class's looks = a `rec(...)` line in `tools/godot_export_fx.py` (the web game draws
the frames) and an entry in `fx_kinds.gd`; weapon hit marks follow the class's weapon by themselves. No glow on physical attacks.
- **Pictures:** `assets/fx/fx.png` (one sheet, its pixel 0,0 white for loose specks) and `assets/<class>/blades.png` (what of his
  move lands on an enemy in front of him), both from `python3 tools/godot_export_fx.py`.
- **Layers:** everything is drawn into four canvas items (on the ground / over everyone / light / over the darkness) from that one
  sheet, so effects cost about four draw calls however much is going on. `SortBit`s stand among the characters (blade over the
  enemy in front, wading water, rabbits, ground birds). Effects are pooled (`Fx`), specks are a fixed array pool, no particle nodes.
- **Spells** (`fx/spells/`): one `SpellLook` per family (staff light, bolts, sparks, what stays round you, the ground, what is
  thrown, songs), listed in `SpellLook.all()`. When an effect leaves his hand and where his staff's head is come from the web's
  drawings: `assets/fx/spells.json`, `python3 tools/godot_export_spells.py` (after `godot_export_hero.py`). A fourth layer, GLOW, only
  adds light. `number_wait` holds your damage number until what you threw arrives. Check: `tests/spells_check.tscn`; side by side
  with the web: `tools/godot_fx_compare.py`; clips: `tools/godot_spell_film.py`.
- **Moving lights** (`dark_lights.gd`): a rare's cold light, a boss's lantern; a shader on the darkness only while one is near.
- **Small life** (`fx/life/`): `WorldLife` per area from `assets/<area>/life.json` (+ `water.png`, `nav.png`), written by
  `python3 tools/godot_export_life.py <area>...`. Birds, rabbits and deer (real cover, AStarGrid2D paths), frogs, leaping fish,
  marsh bubbles, cave fish, moths, fireflies, owl, bats, wolf eyes, the farm dog; drips and ripples, crumbs off tunnel walls,
  campfire sparks, sinkhole dust, crypt motes, chimney smoke, foxfire, earth off the boar cave's pillars, embers off the Ring of Ash while they chant.
  All ten areas have one; re-run the tool after a map change. Rabbits and deer go round trunks, live in pairs and have calm habits (js/critters2.js).
- **Crypt bats** (`fx/bosses/crypt_bat_look.gd`, rules `behaviours/bat_ways.gd`): not a boss, listed in `BossLooks.PLAIN`.
  Town 1's horses: `horses.gd` (paddock and stable stalls). `bell.gd`: the graveyard bell, swung by the sound layer. What an animal does is
  heard: `WorldLife.sound` -> `FxHome.noise`.
- **Warm-up:** warmup.gd also shows the fx sheet, the blades and the lights shader once.
- **Check:** `python3 tools/godot_fx_compare.py --out /tmp/fx` (web above, Godot below, true light, 5x);
  the areas' small life: `python3 tools/godot_life_compare.py --out /tmp/life`; films for a GIF: tests/life_shots.tscn;
  draw calls: tests/draw_count.tscn (Dec 24: campfire 122 vs 119 hidden; 6-monster fight 158 vs 156).
## Wind (wind/)
`WorldWind` (made by `WorldView`, ticked by slice.gd) is js/wind.js for one area, calmer (owner, Dec 25): four times rarer (`CALM`), and everything
it passes answers with one slow small lean (`SOFT`, `SLOW`): trees, bushes, grass, leaves, bushes rustling when somebody walks through. `WindTree` is one tree. Areas without `wind.json` are still.
- **Pictures:** `assets/<area>/wind.png` + `wind.json`, painted by the web game itself: `python3 tools/godot_export_wind.py <area>...` (no name:
  all five). **Run it after re-exporting an area** (export_area, then pack_atlas, then this). Trees are matched by the picture's name in things.json, so moved
  trees need nothing; a new picture stands still (drawn from things_atlas.png) until it is run.
- **Cheap:** the sheet holds the resting pictures too, so an area's trees stay in one sheet, swaying or not; a sway only swaps the piece shown.
  A windy area doesn't load things_atlas.png unless a picture is missing from the wind's sheet. See-through trees use the sprite's colour, untouched by a sway.
- **For sound:** `world.wind` (null = no wind here): `blowing()`, `near(you)` 0-1 = how loud, `pan(you)` -1..1, `strength`, `at(x, y)`; ground px.
- **Check:** `python3 tools/godot_wind_compare.py --out /tmp/wind [--clip]` (web above, Godot below; draw calls, time, a bush walked through).

## Moving water
The creek's current, creeping shores, ripples and rings (js/water2.js): `python3 tools/godot_export_water.py <area>...` lets the web game draw its own
loops (neighbours' water past joined borders included) onto one sheet of numbers plus a palette, `assets/<area>/water_loops.png` + `.json`; no file, no moving
water. `area_water.gd` draws the pieces in view: one draw call, redrawn only when a picture turns. Lies on `ground.png`, so re-run it whenever that area is
re-exported after its water, borders or `js/water2.js` changed. Dungeon 1's pools, flood and puddle are `fx/bosses/rooms/water.gd` instead.
Check: `python3 tools/godot_water_compare.py --out /tmp/water_cmp` (web above, Godot below, same moment of the loops).

## Boss looks
- `fx/bosses/boar_look.gd`: the Boar Boss's charge (every pose from his own sheet; the streak on his lane and the dust are live).
  Checked with `tools/godot_boar_compare.py` (web above, Godot below).
- `boss_words.gd`: everything a boss fight or a dungeon room says, one table: log line, word over a head or a spot, big line, shake.
- `cast_bars.gd`: the spell over a caster's head, from `m.casting` or `m.boss.cast`; a boss's stays at the screen's edge.
- `FxHome.shake(px, secs)`: the view rattles (slice.gd adds it to the camera). Only boss_words.gd calls it.
- `boss_picker.gd` (Dev menu, Bosses) sends `boss:<type>` to `rules/dev_tools.gd`. Checks: `tests/boss_words_check.tscn` plays all six
  fights headless and prints what was said and heard, `tests/boss_ui_shots.tscn` pictures it.
`fx/bosses/`: one BossLook per boss (list: `boss_looks.gd`), made by FxHome while the boss lives and kept until its last picture is over.
- **The two monks** (`monk_look.gd`, `prior_look.gd`, `bellringer_look.gd`): the swing's surge, cast and let-go, the wail and vanishing
  (from `boss_vanished`), the finale's death. Floor bits: `assets/monks/` (`tools/godot_export_monks.py`). The Toll's wave is a shader
  (`toll_wave.gdshader`): its line, its gaps behind cover and the walls depend on the moment. The fallen bell is a `SortBit`.
- **Drowned monks** (`assets/drown/`, `tools/godot_export_mob.py drown`): Dungeon 1's corpses and skeletons where the web dresses them (`actors.gd _drowned`).
- **Check:** `python3 tools/godot_monks_compare.py --out /tmp/monks [--fight]` (web above, Godot below; --fight runs both real fights and the finale).
- **Brother Iris** (`fx/bosses/iris_look.gd`): his poses, the eye laid over the empty hood, fires (cut out where his body is in front), shots. Pictures: `assets/iris/iris_moves.png` (1024 px wide, one sheet for all of this) from `python3 tools/godot_export_iris.py`, read by `iris_sheet.gd`. His death stays in `iris.json`.
- **The sanctum** (`sanctum_look.gd`, listed by area in `boss_looks.gd` AREAS): candles dark until he rises, flying, burning out and going home; the altar's eye; the candle a wisp tears free of. `finale_look.gd`: the two souls, the shapes they fill, the watching eye.
- A look can carry lights (`BossLook.lights`, at most 14 on screen) and keep its body among the characters while it falls (`BossLook.falling`).
- **Check:** `python3 tools/godot_iris_compare.py --out /tmp/iris` (web above, Godot below). `tests/boss_iris_shots.tscn` with `--headless` only plays the whole fight through: no errors may show. If Godot stops with "Illegal instruction" on a machine without a graphics card, set `GALLIUM_OVERRIDE_CPU_CAPS=sse4.1`.
- **The Skeleton King** (`fx/bosses/king_look.gd`, his bats `king_bat_look.gd`, their shared sheet `king_pics.gd`): his ordinary pictures are
  `assets/boss1/boss1.png` (`tools/godot_export_mob.py boss1`), all else is `king_moves.png` (`tools/godot_export_king.py`): the rib torn out
  and thrown, his head coming off, headless, both deaths, the sword, his bats. A missing rib is a small patch over whatever picture shows.
  By code: the spinning rib, glows, specks. Check: `python3 tools/godot_king_compare.py` (web above, Godot below).

## Boss looks
- **Rooms** (`fx/bosses/rooms_look.gd`, made for every area; parts in `fx/bosses/rooms/`): chests, gates, rising and draining water, the
  Prior's fires, daylight through the vault, the stairs out and the last chest. All read `state.rooms` / `state.run`. Pictures: `python3 tools/godot_export_rooms.py`
  (`assets/rooms/`, and `rooms.json` + `flood.png` + `fires.png` per dungeon floor; re-run it whenever that floor's pictures are re-exported).
- Moving water is one shader rectangle (`water.gdshader`) only while it moves; the fires' two shaders are worn only while one is out.
- What is said about rooms is in one place, `rooms/room_words.gd` (log lines, words over a spot, banners); `banner.gd` shows any title and
  line (`hud.banner.show_words`), `run_panel.gd` is the summary on the stairs. Shaking the view: `FxHome.shake(px, secs)`.
- Check: `python3 tools/godot_rooms_compare.py --out /tmp/rooms_cmp` (web above, Godot below, 3x).

## Player pictures: what isn't a picture
Drawn live by the web game's code, so not in the exports (they come with the effects work): staff and hand glows, the
light growing with a spell's cost, bolts, rings, sparks, Mana Shield's bubble, Bone Shield's bones, Divine Aura, Burnout's
fire round a pet, the wisps off a Rogue's Hide. In already: the Warrior's looks, see-through Hide (`actor_view.gd _hide`), the
Phantasm double (`fx/phantasm.gd`), a charmed monster's heart (`fx_kinds.gd heart`). Pets (`assets/pet, minion, earth, fire, blade`) come from
`tools/godot_export_mob.py --pets`.

## Not in yet
The Grave-iron UI look (MENU1); Town 1's garden gate that swings and the orb's eye that looks round (js/town3.js, js/area.js orbLook); cast glows, spell bolts and shields round you (above). `tests/area_shots.tscn` shoots every Zone 1 area from the exporter's spot, to lay beside `shot_game.png`.

`perf_report.gd`: the copyable FPS report. Each frame is filed as fight / walking / calm / dead; each second becomes a sample (fps, slowest frame, draw calls, objects, our own work, monsters near, spot). The HUD's "Copy FPS report" button puts the last 2 minutes on the clipboard as text.

## The shared window parts (`screen/ui/`)
Every window and page is built from these, so the look lives in one place (`ui_theme.gd`) and a page is a short list of lines.
- `ui_window.gd` **UiWindow**: plate, title, Close, Back, a body that scrolls, warm-up, closing on a tap outside. Extend it, write `_build` and `_fill`.
- `ui_page.gd` **UiPage**: fills the body from the top: `text head pair pair_button note button choice slider add done`. `ui_scroll.gd`, `ui_seg.gd` (a row of choices, tabs), `ui_slider.gd`.
- `ui_icons.gd` **UiIcons**: the web's small pictures by shape and colour, on one sheet (`tools/godot_export_ui.py`).
- `../settings.gd` **GameSettings**: every setting, web names and defaults; `at put changed`.
- Sizes: `UiTheme.CSS` page px per web css px (1.875). Web pictures and exact boxes to lay beside it: `python3 tools/ui_ref.py --out /tmp/uiref`. Check: `tests/ui_kit_shots.tscn`.

- `ui_rows.gd` **UiRows**: a table of words (label, text) or a list with dots. `drag_tap.gd` **DragTap**: a thing you tap, or pick up and carry; in a sliding page up and down still slides.
- A window opened from inside another: `hud.windows.open_with_back(id, to)`; the window needs `back_to(Callable)` (every UiWindow has it).

## Settings and the chat (`screen/settings/`)
- `settings_page.gd` **SettingsPage.fill(window, page)**: the rows. `settings_work.gd` **SettingsWork** (made by slice.gd, `settings.work`): hands every
  value to whoever does it (sound, music, zoom, pins, names, walking, the drag stick). A new setting: `settings.gd` DEFAULTS, a row, a line in `_apply()`.
  The ones the rules must know go in through `input_router.gd` (`Targeting.option`).
- `key_binds.gd` which key casts what on a computer. `target_name.gd` the name over your target (never in `screen/tests/` scenes unless
  `TargetName.allowed`). `drag_stick.gd` the visible stick.
- `hud.say(text, colour, kind)` puts a line in the chat: `chat.gd` keeps the last 300 and shows the last 5 at the bottom left, `chat_log.gd` is the
  Chat log window (`hud.chat_log.toggle()`; not one of `hud.windows`: the game goes on under it). kind `&"fight"` = only in that window.
- `chat_words.gd` what is said about each event and its colour (bosses and rooms: `boss_words.gd`).
- **Check:** `tests/settings_shots.tscn`.

## The Menu (`screen/menu/`)
`hud.open(&"menu")`, or a page: spells, skills, maps, group, settings, help.
- `menu_window.gd` **MenuWindow**: the pages. Signals `slot_picked` and `fork_pressed` become Intents in input_router.gd, `arrange_pressed` is the action bar's, `go_out` (Bags, Map, Quests) is hud.gd's.
- `spell_card.gd` **SpellCard** over it; its words are `spell_info.gd` **SpellInfo**, worked out from AbilityDef and the rules' formulas. After changing an ability kind, run `python3 tools/godot_spellinfo_compare.py` (every ability, web against Godot; nothing listed = the same).
- `menu_tile.gd`, `spell_chip.gd`, `bar_copy.gd`, `fork_card.gd` the pieces; `help_words.gd` Help; `menu_words.gd` the log and banner words for levels and skill choices.
- Picking a side: `Loadout.pick_fork` (rules), `fork_due`, `near_fire`. Checks: `tests/menu_shots.tscn`, `game/tests/forks_test.gd`.

## Minimap and map (`screen/map/`)
- **Pictures and places:** `python3 tools/godot_export_map.py` writes `assets/map/<area>.png` (the web map's own ground, 16 px a tile), `marks.png`
  (pins in white, tinted when drawn) and `game/data/places.json` (names, sizes, levels, pins). Run it again after an area's map changes;
  `game/tests/explored_test.gd` fails if a size no longer fits. New `assets/map/*.png` need `mipmaps/generate=true` in their .import.
- `area_map.gd` one area under its fog (a shader over `PlayerModel.explored`; moving it costs nothing), `map_marks.gd` what is marked and how it's
  drawn, `minimap.gd` top right (steps aside while a talk and a window are both open), `map_view.gd` drag, flick, pinch, wheel, tap,
  `map_tabs.gd` the areas, `map_window.gd` the window (key M). Pin size is the setting `pins` (S / M / L).
- **Check:** `tests/map_shots.tscn` plays it with touches.

## Horses
- **Pictures:** `python3 tools/godot_export_horse.py` writes `assets/horse/` (every coat and view, reins, the poof, the stalls; read by
  `fx/horse_pics.gd`) and `assets/<class>/ride.json` + `ride.png` + `ride_gear.png`: that class in the saddle in 8 views, split into body
  and gear like hero.json (`HeroSet.rider`). It checks every class against the game's own finished picture. Run it again after a class,
  a weapon look or the horse changes. Only the class being played is loaded, and only once it owns a horse.
- **Riding:** `actor_view.gd` `_show_rider`: the horse under him, him, then its neck and the reins. Same facing as on foot; side-on in a fight.
- **`stable_window.gd`** the stable master's window, and every word the log, banner and pops say about horses. **`mount_button.gd`** the
  button under the minimap (key X). The poof is `PoofKind` in `fx/fx_kinds.gd`, started by FxHome from `mounted` / `dismounted`.
- **Check:** `tests/ride_shots.tscn` (`--classes all` for every class).
