# godot/game/rules: the rules layer (GODOT2 layers 2 + 3), pilot

Plain GDScript classes (RefCounted), no nodes, no drawing, no sound, no saving. Runs under `godot --headless` with no
scene. Scope so far: the Warrior in the crossroads and the rat tunnel, solo.

Checks: `godot --headless --path godot -s res://game/tests/step2_test.gd` (travel, bosses, bags, souls, saving; 1 s), `boss_summon_test.gd` (keys and Ironshell's shell; 1 s).
Dungeon 1's rooms: `... -s res://game/tests/dungeon_rooms_test.gd` (doors, flood, seals, chests, the run; 8 s; needs both floors imported).

```
godot --headless --path godot --import                                  # once (class names)
godot --headless --path godot -s res://game/tests/sim_warrior.gd        # ~75 s; JSON to stdout and /tmp/godot_sim_warrior.json
   options after `--`: --seeds 20  --pace-seeds 5  --pace-secs 300  --no-web-clock 1  --debug 1
```

## The flow
1. **Intents in.** Touch, keys, a bot or (later) a guest's message become `Intent`s (move_to, stop, set_target,
   cast_slot, cast_ability, auto_attack, sit, respawn) and go to `Authority.submit()`. Nothing else changes a player.
2. **Authority steps the game.** `HostAuthority.step(dt)` (fixed 1/30 s): applies the intents (each checked), ticks every
   player (`PlayerTick`, `Cast.tick`), brings back monsters whose respawn time is up, thinks for every monster
   (`MonsterBehaviours`), runs game-time timers, advances `GameState.time`. A `ServerAuthority` can take its place later;
   rules never ask "am I the host?".
3. **Events out.** Rules emit what happened on `GameState.events` (`hit`, `hurt`, `cast`, `cast_failed`, `mob_killed`,
   `level_up`, `died`...). Screen, sound, network, save and HUD are listeners. In the sim only the sim's own counter listens.

## Who owns what
| File | Owns |
| --- | --- |
| `game_state.gd` | All state: clock, dice, map, players by id, monsters, spawns, game-time timers, journal. Spawning (spawns.js). |
| `tuning.gd` | Rules-wide numbers (XP curve, crit, rolls, aggro, loot odds, GCD...) from `data/generated/tuning.json`. |
| `rng.gd` | The web game's seeded dice (rng.js), bit for bit. |
| `rules.gd` | Pure formulas: abVal/at, max HP, resist, durations, XP (xpEven, toughness, xpFor, xpPay), notice range, respawn time. |
| `game_map.gd` | The one map API: collision, water, slow ground, sight. Built from area.json or as the web sim's arena. Only it writes collision. |
| `pathing.gd` | Walking: moveToward with sliding, the PF1 walk grid and distance maps (path.js). |
| `actor.gd`, `player_model.gd`, `mob_model.gd`, `spawn_point.gd` | The things in the world. Facing and the pose beat (`pose`, `pose_at`) are set in the tick. |
| `intent.gd` | The requests a player can make. |
| `authority.gd`, `host_authority.gd` | The seam: accepts intents, runs the step, decides monster AI. |
| `cast.gd` | The one cast gate for every source (tap, auto-attack, bot) and the two clocks (see below). |
| `ability_kinds.gd` | What each ability kind does, one class per kind, keyed by the AbilityKindDef id. |
| `combat.gd` | Hits, threat, getting hurt, Hold the Line, Last Stand, death, respawn, safe arrival. |
| `behaviours.gd` | Monster ticks: idle (stroll, notice), the fight steps from `MonsterDef.behaviours` in order, walking home, DoT ticks. |
| `kill_payout.gd` | A kill in named steps: fall, payout, notice, world reactions. |
| `loot.gd` | lootIds with the same dice in the same order. |
| `gear.gd` | What you wear: the only file that changes `PlayerModel.worn`; stats added up when gear changes. |
| `travel.gd` | Ways out: stepping onto one, pushing into a hole, arriving, the 1 s guard. The area swaps between ticks (`Travel.apply`), then `area_changed`. |
| `bags.gd` | 16 squares, stacks, what waits when they're full. The only file that changes `PlayerModel.bags`. |
| `dungeon/` | What rooms do. `dungeon_run.gd`: one trip through an instance (its dead, clock, last chest, stairs out), and the only place that keeps or resets what areas remember. `area_rooms.gd`: one area's doors, chests, water. `seal.gd`, `locked_room.gd`, `barred_gate.gd`, `room_chest.gd`, `flood.gd`: one job each. |
| `../world/area_store.gd` | The one door to an area's map and its walk grid (worked out beforehand: `tools/godot_bake_areas.sh`). |
| `../save/` | Saving, a listener: `save_schema.gd` owns every key and upgrade step, `save_file.gd` the file and its backup, `save_keeper.gd` when to write. |
| `summon.gd` | Calling a named back with its key (`GameMap.summons`, from the map's `named` lines). |
| `progress.gd` | Level-ups, a new character, souls coming back. |

## Two clocks (the fix for js/combat.js:698)
The main attack (slot 0) swings on its own clock (`swing_t`, 1.5 s), by itself while auto-attack is on. Skills wait only
on each other (`gcd`). An instant skill fires on the tap and takes the place of the next swing (the swing clock moves one
beat), so it never waits for a swing to finish and damage per second stays where the web game has it. Off-GCD skills
(Shield Bash, the stance) touch neither clock. `Cast.shared_clock = true` gives back the web's single clock, only so the
sim can show how much drift comes from this change rather than from the port.

## Adding an ability kind
1. A class in `ability_kinds.gd` extending `Kind`: `apply()` (what it does), `gate()` only if it has its own "can I cast
   this?" rule (Cleave: something must be close).
2. One line in `_build()`: `&"my_kind": MyKind.new()`.
3. Its record in the converter (`tools/godot_convert_data.py` `KINDS`), then re-run the converter.
A monster behaviour is the same: a class in `behaviours.gd`, one line in `_build()`, its row in `BEHAVIOUR_CHAIN`.

## Pilot vs to do
**In:** the Warrior's 7 ability kinds (nuke, stun, snare, heal, buff, cleave, taunt) and the stance toggle; swing,
skill waits, cooldowns, cast bar (moving or a hit can break it), queued taps; crits, misses, the level gap; threat per
player id; Hold the Line, Last Stand, armour; monster notice (range, sight, level), packs joining, chase and swing, walking
home, a flee step; DoTs; XP, coin, loot, level-ups; death, souls, respawn, safe arrival; respawn timers; the real
crossroads map and collision.
**Faked or simplified:** no gear (STR/STA/DEX/AC from items are 0, like the web sim's empty starter kit); no forks
picked; slow ground slows fully on any slow tile (the creek's drawn banks aren't read); players walk on the monsters'
grid (the web tap grid also keeps you off exit tiles); joined borders, NPCs, guards, pets, quests, the tutorial and bosses
aren't in; the corpse's Grave Rag and summon keys are rolled but untested; tuning is JSON, not a Resource.
**Step 2 (Dec 20):** area travel, Gnawbone's calls (`summon_adds`), the Pale Rat (`call_for_help`), the rare's own loot, bags, souls per area, saving, the class damage dial (`tierX`).
**One GameState = one area's live world.** Solo it swaps area with you; with friends in different areas the host keeps one per area and `Travel` hands the player over.
**To do:** enchants, tap walks still may cross an exit tile; the other 13 classes' kinds and passives, pets, bosses' behaviours, joined borders, net as a listener, GUT/gdUnit4 tests for loot odds and souls.
