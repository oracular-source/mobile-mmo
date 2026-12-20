# godot/game: the rebuilt game (GODOT2)

The real port, layer by layer (`docs/specs/GODOT2.md`). `godot/pilot/` is the GODOT1 speed pilot and stays as it is.

## Folders
| Folder | What's in it |
| --- | --- |
| `data/defs/` | Layer 1 record types (typed Resource scripts): `ClassDef`, `AbilityDef`, `AbilityKindDef`, `ForkDef` + `ForkOptionDef`, `MonsterDef` + `BehaviourDef`, `ItemDef`, `LootTable`. Hand-written. |
| `data/generated/` | The `.tres` files the converter writes from `js/data/`. **Never edit by hand**: re-run the converter. `expected.json` holds the JS numbers the test compares against. |
| `rules/` | Layers 2 + 3: the game rules (GameState, Cast, ability kinds, monster behaviours, kill payout) and the Authority seam. No nodes; runs headless. See `rules/README.md`. |
| `tests/` | Headless checks. `print_data.gd` loads every generated resource and compares key numbers with the JS. `sim_warrior.gd` runs the Warrior sim on the rules layer and compares it with the web baseline. |
| `areas/` | Map importer output (another tool). |

## Re-running the data converter
The JS stays the source of truth until the switch, so re-run whenever Code changes a number:

```
python3 tools/godot_convert_data.py          # rewrites data/generated/ (needs node)
python3 tools/godot_convert_data.py --check  # exit 1 if generated/ is out of date
godot --headless --path godot --import       # once, so Godot knows the class names
godot --headless --path godot -s res://game/tests/print_data.gd   # should end "DATA OK"
```

How it works: `tools/godot_data_dump.js` runs the real data files in node (with small stand-ins for the browser) and
prints them as JSON; the Python side turns that into `.tres`. Nothing parses JS text. The output is sorted and stable, so
a re-run only changes the lines whose numbers changed.

## Pilot vs to-do
**In the pilot:** the Warrior (8 abilities, 3 forks), the crossroads' monsters (grave rat, mire beetle, Ironshell) with
their think lists and loot tables, the 27 items they can drop for a Warrior, and the 7 ability kinds the Warrior uses.
The converter already handles every Zone 1 monster in memory; widen `PILOT_CLASSES` / `PILOT_AREAS` to write them.

**To do:**
- The other 13 classes: each new ability kind needs its row in `KINDS` (the converter stops if one is missing).
- Boss chests (Skeleton King, Brother Iris: `namedOffer`, `malrecChest`) aren't in `LootTable` yet.
- Rules-wide numbers (XP knobs, `CRIT.x`, `STATS`, `AGGRO`, rolls, GCD, loot odds, the class's gear pools in JS order) are in `data/generated/tuning.json` (read by `rules/tuning.gd`); chest odds, item levels and `GROUP_SCALE` aren't in it yet.
- Quests, tutorial, areas (`AreaDef`), summon keys' spots.
- Rare one-ability fields sit in `params` (JS names); promote one to a typed field once a second ability uses it.
- Tables that still live in rules files are read from there (`JUNK` state.js, `NAMED_PINKS`/`MOBX` combat.js,
  `AREA_MOBS` area.js); a few are copied into the converter by hand (Grave Rag 30%, cave zones, the think order,
  `forMe`). Move them into `js/data/` when Code next touches them.
