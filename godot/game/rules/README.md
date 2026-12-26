# godot/game/rules: the rules layer (GODOT2 layers 2 + 3), pilot

Plain GDScript classes (RefCounted), no nodes, no drawing, no sound, no saving. Runs under `godot --headless` with no
scene. Scope so far: Warrior, Paladin, Cleric, Druid, Shaman, Wizard, Ranger, Rogue and Monk (all but Turn Undead and the
Monk's Feign Death) in the crossroads and the rat tunnel, solo.

Checks: `godot --headless --path godot -s res://game/tests/step2_test.gd` (travel, bosses, bags, souls, saving; 1 s) and
`.../pets_test.gd` (pets, charm, sleep, fear, feign, songs; 3 s).
Checks: `godot --headless --path godot -s res://game/tests/step2_test.gd` (travel, bosses, bags, souls, saving; 1 s), `boss_summon_test.gd` (keys and Ironshell's shell; 1 s).
Dungeon 1's rooms: `... -s res://game/tests/dungeon_rooms_test.gd` (doors, flood, seals, chests, the run; 8 s; needs both floors imported).

```
godot --headless --path godot --import                                  # once (class names)
godot --headless --path godot -s res://game/tests/sim_warrior.gd        # ~75 s; JSON to stdout and /tmp/godot_sim_warrior.json
godot --headless --path godot -s res://game/tests/kinds_test.gd         # 2 s: every ability and fork side cast once, no errors
godot --headless --path godot -s res://game/tests/sim_class.gd -- --cls druid,monk --seeds 10    # kill times against the web game's
   the web's side: python3 tools/godot_web_baseline.py --cls all  (docs/research/godot2/web_baseline_classes.json)
   sim_warrior options after `--`: --seeds 20  --pace-seeds 5  --pace-secs 300  --no-web-clock 1  --debug 1
```

## The flow
1. **Intents in.** Touch, keys, a bot or (later) a guest's message become `Intent`s (move_to, stop, set_target,
   cast_slot, cast_ability, auto_attack, sit, pet, option, respawn) and go to `Authority.submit()`. Nothing else changes a player.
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
| `ability_kinds.gd` | The registry: AbilityKindDef id -> its class. Holds `buff` and `taunt`, and what several kinds do to a monster (stun, chill, weaken, break a cast). |
| `kinds/hits.gd` | nuke and stun with every extra (Shatter, chill, bounce, bomb, sweep...), Backstab, Hunter's Mark, and `late_hits`: a flurry's punches landing on their own beat. |
| `kinds/dots.gd` | DoTs: put on, tick, and what happens to them when the monster dies (leap, bomb). |
| `kinds/holds.gd`, `heals.gd`, `areas.gd`, `moves.gd`, `ground.gd` | root / snare / slow; heal / heal over time / health for mana; cleave; blink / hide / evade, shoves and leaps; circles and traps being laid. |
| `ground_effects.gd` | Everything lying on the ground (`GameState.grounds`): circles tick, traps wait. Events `ground_on`, `ground_tick`, `ground_off` carry what the screen needs. |
| `passives.gd` | What a class's main attack does on top (guard, grace, far, pulse, open) and the Monk's combo. Build-ups live in `PlayerModel.build`; the `build_up` event drives the marks by your character. |
| `defence.gd` | Between a hit and your health: dodge, softer hits, shields, what strikes back. |
| `combat.gd` | Hits, threat, getting hurt, Hold the Line, Last Stand, death, respawn, safe arrival. |
| `behaviours.gd` | Monster ticks: idle (stroll, notice), the fight steps from `MonsterDef.behaviours` in order, walking home, DoT ticks. |
| `pets.gd`, `pet_model.gd` | Everything a pet does or has done to it: calling, orders, picking a target, hits, taunt, following, dying, and a charm holding and breaking. |
| `fear.gd` | How a frightened monster runs. |
| `feign.gd` | Feign Death and Grave Shroud: lying down, who is fooled, getting up. |
| `songs.gd` | The Bard's songs: two at once, the pulse, what each does, Crescendo's last pulse. |
| `kinds/pets.gd`, `minds.gd`, `songs.gd` | The ability kinds that start those (pet, petheal, petbuff, detonate; mez, charm, fear, decoy, feign, lifetap; song, crescendo). |
| `kill_payout.gd` | A kill in named steps: fall, payout, notice, world reactions. |
| `loot.gd` | lootIds with the same dice in the same order. |
| `gear.gd` | What you wear: the only file that changes `PlayerModel.worn`; stats added up when gear changes. |
| `travel.gd` | Ways out: stepping onto one, pushing into a hole, arriving, the 1 s guard. The area swaps between ticks (`Travel.apply`), then `area_changed`. |
| `behaviours/` | Monster behaviours beyond chase-and-swing, one theme a file, each registered with one line in `behaviours.gd` `_build()`: `mob_spells.gd` (casters' bolts, the mender's heal, breaking a cast, a monster's spell hit, the wisp's mana burn), `camp_ways.gd` (Greyfang's howl, chapel camps shouting for the next camp, the chanter's song), `idle_ways.gd` (routes, a pack beside its leader, lying in wait and getting up, the rite at the Ring of Ash), `charge.gd` (the boar), `fire_ways.gd` (Ember Brand, Fire Ring, the wisps' blink, Tallow growing wisps). Their clocks live in `MobModel.mem`. |
| `gates.gd` | Barred gates (the chapel's east gate, lifted from inside, for good) and seals that open when a named falls (the Prior's flooded stairs, the Bellringer's gate). The walk grid is baked with them shut; opening one re-works only the tiles round it (`Pathing._patch`). |
| `dungeon_run.gd` | One visit to Dungeon 1: fresh when you come in from outside, kept between its two floors (the dead stay dead, opened seals stay open). |
| `bags.gd` | 16 squares, stacks, what waits when they're full, squares crossing to the bank. The only file that changes `PlayerModel.bags`. `give` = loot (waits when full, the stone may break it; `keep` = never), `try_give` = buying and presents (refused when full). |
| `town/services.gd` | Selling, orbs, enchants, dust, smelting, stars, the bank: every `Intent.service` act is listed at its top with who must be near. Says `service` when done, `service_refused` with a `why`, `dusted` for a pickup the stone broke. Prices: `TownData.shop()`. An enchant is `e` on the item, worn or in bags. Check: `services_test.gd` (1 s). |
| `dungeon/` | What rooms do. `dungeon_run.gd`: one trip through an instance (its dead, clock, last chest, stairs out), and the only place that keeps or resets what areas remember. `area_rooms.gd`: one area's doors, chests, water. `seal.gd`, `locked_room.gd`, `barred_gate.gd`, `room_chest.gd`, `flood.gd`: one job each. |
| `../world/area_store.gd` | The one door to an area's map and its walk grid (worked out beforehand: `tools/godot_bake_areas.sh`). |
| `../save/` | Saving, a listener: `save_schema.gd` owns every key and upgrade step, `save_file.gd` the file and its backup, `save_keeper.gd` when to write. |
| `explored.gd`, `places.gd` | What each player has seen of every area (one byte a tile, a circle round you as you step onto a new tile; saved as text, a map of another size starts dark), and what the map knows of each area. Test: `tests/explored_test.gd`. |
| `loadout.gd` | The eight buttons, and skill choices: `pick_fork` (first pick free, swapping by a fire), `fork_due`, `fork_name`, `near_fire` (`GameMap.fires`). Events `fork_picked`, `fork_refused`. Test: `tests/forks_test.gd`. |
| `town/quests.gd` | The wizard's quest line and the Seeing Stone: kill credit, turning in, his gift, the level 10 call. `goal(p)` is the quest line's text, `marks(p)` where the map should point (map px), `glows(p)` when the stone pulses. Steps and numbers: `data/town.json`. Test: `tests/quests_test.gd`. |
| `targeting.gd` | Next, Back, Tab, what happens when your target dies (off / pick / hit), and `option`: the settings the rules must know, as text. Without them a player behaves as the sims always did. Test: `tests/targeting_test.gd` (1 s). |
| `loadout.gd` | What is on the eight buttons: `assign`, `swap`; the main one must always hold a spell. |
| `summon.gd` | Calling a named back with its key (`GameMap.summons`, from the map's `named` lines). |
| `progress.gd` | Level-ups, a new character, souls coming back. |

## Pets, and who a monster goes for
- A player has a list, `PlayerModel.pets` (first = the main one), and every function in `pets.gd` is handed the pet it works
  on. Nothing swaps a "current pet". The Bone Pair, or a sword beside a charmed monster, is simply two in the list.
- **`Combat.victim(s, m)` is the only place that picks a monster's target.** It returns an `Actor`: a decoy within reach, else
  the player or the pets with the most threat, else the nearest player. A behaviour's `think()` gets that Actor; ask
  `Combat.owner_of(s, v)` for the player behind it.
- Threat has two books per player: `m.threat[pid]` (you) and `m.pet_threat[pid]` (your pets together; `m.pet_id` is the one that
  hit it last, so that one gets the swing). A pet's hit is `Combat.hit_mob(..., pet)`.
- A charmed monster leaves `GameState.mobs` and lives inside its pet (`PetModel.charmed`); when it breaks free it goes back in.
- The pet bar is `Intent.pet("attack" | "back_off" | "break_charm", pet_id)`; -1 means all of them.
- Pets aren't saved (the web game doesn't either): you call a new one. Walking to another area brings summons along; a charmed
  one stays behind.
- Events for the screen and sound: `pet_summoned pet_swing pet_hurt pet_healed pet_died pet_gone pet_order detonated`,
  `charmed charm_broke slept woke feared decoy_on decoy_off decoy_missed`, `feign_on feign_off lifetap`,
  `song_on song_off song_pulse`. `hit`, `taunted` and `stunned` carry `pet` when a pet did it.

## Two clocks (the fix for js/combat.js:698)
The main attack (slot 0) swings on its own clock (`swing_t`, 1.5 s), by itself while auto-attack is on. Skills wait only
on each other (`gcd`). An instant skill fires on the tap and takes the place of the next swing (the swing clock moves one
beat), so it never waits for a swing to finish and damage per second stays where the web game has it. A spell with a cast bar
costs the main attack the bar's whole length (weapon skills like Bandage don't: there's nothing to swing meanwhile). Off-GCD skills
(Shield Bash, the stance) touch neither clock. `Cast.shared_clock = true` gives back the web's single clock, only so the
sim can show how much drift comes from this change rather than from the port.

## Adding an ability kind
1. A class in a file under `kinds/` extending `AbilityKinds.Kind`: `apply()` (what it does), `gate()` only if it has its own
   "can I cast this?" rule (Cleave: something must be close), `target_gate()` if that rule needs the target (Backstab),
   `pick_target()` to choose its own target, `is_on()`/`switch_off()` if a second tap stops it (songs).
2. One line in `_build()`: `&"my_kind": MyKind.new()`, and what it should be heard doing in `tests/kinds_test.gd` `SHOWS`.
3. Its record in the converter (`tools/godot_convert_data.py` `KINDS`), then re-run the converter.
A monster behaviour is the same: a class in `behaviours.gd`, one line in `_build()`, its row in `BEHAVIOUR_CHAIN`.

## The classes (Dec 20)
Every number comes from js/data/classes.js through the converter; fork sides (levels 10, 12, 14) are laid over an ability by
`PlayerModel.rebuild_abilities`, and the kinds read their extra fields, so both sides of all nine classes' forks work.
A class rule reads the class's own data (`cls.passive`, `cls.params`): no file asks "is this a Druid?".
**Not here yet:** Turn Undead (fear) and the Monk's Feign Death with its fork; healing or shielding a friend (multiplayer);
tricks of worn pinks that hang on an ability (`tricks` with `on`); campfires doubling regen; nothing picks a fork yet (an
intent and the Skills screen); a broken monster cast only sets `MobModel.cast_break`, since no monster here casts.
**On purpose different from the web:** auto-attack stops at 15% mana only when the main attack costs mana (the web also
stopped a Paladin's free Strike).

## Pilot vs to do
**In:** the ability kinds above and the stance toggle; swing,
skill waits, cooldowns, cast bar (moving or a hit can break it), queued taps; crits, misses, the level gap; threat per
player id; Hold the Line, Last Stand, armour; monster notice (range, sight, level), packs joining, chase and swing, walking
home, a flee step; DoTs; XP, coin, loot, level-ups; death, souls, respawn, safe arrival; respawn timers; the real
crossroads map and collision.
**Faked or simplified:** no gear (STR/STA/DEX/AC from items are 0, like the web sim's empty starter kit); slow ground slows fully on any slow tile (the creek's drawn banks aren't read); players walk on the monsters'
grid (the web tap grid also keeps you off exit tiles); joined borders, NPCs, guards, pets, quests, the tutorial and bosses
aren't in; the corpse's Grave Rag and summon keys are rolled but untested; tuning is JSON, not a Resource.
**Step 2 (Dec 20):** area travel, Gnawbone's calls (`summon_adds`), the Pale Rat (`call_for_help`), the rare's own loot, bags, souls per area, saving, the class damage dial (`tierX`).
**One GameState = one area's live world.** Solo it swaps area with you; with friends in different areas the host keeps one per area and `Travel` hands the player over.
**To do:** enchants, summoning Gnawbone with a paw, hidden chests; tap walks still may cross an exit tile; the kinds of the pet, sleep, fear, feign and song classes, bosses' behaviours, joined borders, net as a listener, GUT/gdUnit4 tests for loot odds and souls.
**Zone 1 (areas helper, Dec 24):** all ten areas, every exit both ways (joined borders keep you on the same spot of the shared ground, `land=` exits land where the map says), every ordinary monster with its behaviours. `game/tests/areas_test.gd` walks every way out and fights one of each kind.
**Boss scripts (next job; until then each walks up and swings, pictures in place):** see the list in `behaviours/README.md`.
**To do:** enchants, summoning Gnawbone with a paw, hidden chests; tap walks still may cross an exit tile; the other 13 classes' kinds and passives, pets, bosses' behaviours, joined borders, net as a listener, GUT/gdUnit4 tests for loot odds and souls.
**To do:** enchants, hidden chests; tap walks still may cross an exit tile; the other 13 classes' kinds and passives, pets, bosses' behaviours, joined borders, net as a listener, GUT/gdUnit4 tests for loot odds and souls.

## The wizard's tour (town/tutorial.gd, tour_model.gd)
- Steps in `PlayerModel.tut` (saved), this session's odds and ends in `PlayerModel.tour` (not saved). `start` for a new character or
  the Dev menu, `resume` after a load (both from `screen/player_switch.gd`), `tick` once a player tick after `Talk.tick`.
- Asked by others: `on`, `goal` (quest line), `hint` (what to tap next), `mark` (map), `free_enchant`, `at_bank`, `peaceful` (monsters
  leave you be), `folk_tapped`, `stone_tapped`. Events: `tut_changed`, `tut_gift`, `close_window`.
- Friends: his body in `GameState.folk` is shared. Before two people play in one area, each tour needs its own wizard (kept in
  `PlayerModel.tour`, ticked by `Folk`, drawn and tapped only by that player); the resident one in Town 1 stays for everyone else.
- Check: `godot --headless --path godot -s res://game/tests/tour_test.gd` (a bot plays all of it; 3 s).
## Your horse (`town/mounts.gd`, js/mount.js)
Buying, calling, what gets you off, climbing back on after 1.5 calm seconds. The only file that changes `PlayerModel.riding`; riding
changes one thing, `Rules.run_speed`. `Cast.try_cast` gets you off before anything else, as in the web. `p.horse.auto` (Intent.option
`auto_mount`) is saved with the character. Events: `mounted dismounted mount_refused horse_refused horse_changed`. Numbers and colours:
`data/town.json` `horse`. Check: `game/tests/mounts_test.gd`.

**Next door (`next_door.gd`, Dec 26):** what you see over a joined border. `GameState.next` = area id -> a GameState with nobody in it; `NextDoor.cross` trades it with yours (`GameState.trade`) when you walk over. The screen reads `NextDoor.seen_from`.
