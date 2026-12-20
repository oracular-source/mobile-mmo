# Architecture review: game-rules side (for the Godot 4.8 rebuild)

Read-only review of `/home/claude/mobile-mmo` (v0.863); no repo files changed. It builds on `brother-review.html` (7 candidates plus smaller notes, already verified) and does not repeat it. Render, anim, area, ui, input and audio are in the other helper's review.

## Relation to the full review

**Where I agree.**
- All 7 candidates hold on the rules side.
  - Candidate 1, ability kinds: I count 65 `a.kind==='…'` literals in combat.js, plus 10 `a.id==='…'` special cases.
  - Candidate 5, authority: there are 16 `netGuestMirror()` call sites, in combat, update, world and net.
  - Candidate 7, kill payout: the boss finale is also tangled into `killMob`/`mobPay`.
- I agree with "keep the sim sharing real rules" and "spellinfo.js is deep".
- I agree that `moveToward` (fx.js) is movement rules filed in a looks file.

**Line drift.** Some of its line numbers are a few lines off at v0.863. For example, `killMob` is at `combat.js:188` and `mobPay` runs from :204 to :231 (the review says 180-224).

**Where I differ, for Godot only.**
- Candidate 1 says "migrate gradually". In Godot there is nothing to migrate: build the kind records first, as Resources.
- Candidate 4 (the mode flag): Godot should not have a "sim adapter that stands down" services. The rules core should have no save, net or audio at all, and talk to them only through signals. A headless run then simply does not connect those listeners. The 47 checks disappear rather than move.

**What I found that it doesn't cover (all rules side):**

A. **The class is fixed at page load.** `CLS` and `C` are constants (`state.js:3-4`). Switching class reloads the page (`main.js:128`). Every formula reads the global `C`/`CLS`/`player`: `maxHP`, `manaCost`, `critBase`, `forMe` and `pSpeed`. As a result:
- The sim tests only the loaded class. check.py reloads once per class.
- Peers' classes need a side path (`net.js clsAb`).

This is the single biggest redesign. It becomes `PlayerModel` with a `ClassDef`, and many players can exist in one process.

B. **The game clock lives in the renderer.** `let time=0` is declared at `render.js:1360` and written from main.js and sim.js.

C. **The tick reads input directly.** `update.js:9-16` reads `joy`, `keys`, `cv.getBoundingClientRect()`, `camX` and `settings.move`. Candidate 3 covers the cast entry points, but not the fact that movement input is read inside the rules tick.

D. **Rules use wall-clock timers.**
- `setTimeout` removes dead mobs after 800 ms (`combat.js:201,230`) and delays damage numbers (`combat.js:259`). There are 9 more such timers across quest, net and world.
- `lootNow` uses `Date.now()` (`combat.js:510`).

None of these follow game time, so a fixed-step headless replay is not exact.

E. **Rules depend on animation.** `hurtPlayer` sets `floatWait` from anim.js `mobHurtWait` (`combat.js:233`). The render side also writes player state: render.js 13 times (`player.dir`, `deadT`…) and anim.js 20 times (`pose`, `flash`). Candidate 2 covers mobs only, and players have the same problem.

F. **Monster AI is a ladder of flags.** `update.js:183-197` reads: `if(m.def.boss&&bossThink(m,dt))return;` → wake → end → heal → grasp → toll → birth → cast → chant/brand/burn/blink → flee → charge → swoop. It is already an ordered list of behaviours keyed by monster data. This maps directly to `MonsterDef.behaviours[]`.

G. **Changing area resets state by hand.** `enterZone` (`world.js:224`) nulls or empties about 20 globals: grounds, traps, decoy, pet, hazards, floats, bubbles, queued, rimTap… The sim repeats this by hand (`sim.js:724-727`: `pet=null; pet2=null; slowArea=…`). In Godot, area state should be one `AreaState` object that is thrown away and rebuilt.

H. **Synced state holds closures.** Iris's bolts carry `land()` callbacks (`malrec_fight.js:116-118`), and timed effects elsewhere do the same. These cannot be saved or sent over the net. In Godot, an effect should be data plus a kind id.

I. **Net messages have no table.** There are 42 message kinds as `{t:'..'}` literals: 42 in net.js, plus world.js 6, combat.js 2, past.js 1, malrec_fight.js 1. This extends candidate 5: Godot wants one `MessageKinds` table.

J. **Rules call the screen directly.** combat.js makes 72 `floatText` and 127 `log` calls, and world.js makes 39 and 81. That is the presentation half of candidate 7, everywhere. In Godot these become signals on one `Events` bus.

K. **world.js is three files in one.** It holds world flow (NPCs, `enterZone`, portals, summons), every special monster behaviour (Grasp, Toll, Chant, Charge, Flee, Swoop, King's head), and drawing (63 canvas calls: camp, flames, glows). malrec_fight.js and mount.js mix rules and drawing the same way.

L. **Internal ids are stale.** They still say `malrec` for Brother Iris (`mobs.js:75`, file names). The move is the cheap moment to rename them to glossary ids.

## File by file (scope)

| File | Owns / should own | Reaches into |
|---|---|---|
| core.js | Canvas and pixel fallbacks; `T`, `MW/MH`, `zoneId` | Only those 3 are rules. The rest goes to the render side. |
| rng.js | Seeded `rnd` (maps) and `rng` (rolls) | Clean. Ports 1:1. Looks code correctly uses `Math.random` (`world.js:993`). |
| save.js | Storage, version 20, upgrade steps (`save.js:24-131`) | Clean. The key scheme is duplicated (see the full review). |
| state.js | Character: class, bags, gear, stats and formulas, settings, loadout, forks | Loads saves through self-running functions when the file loads. Reads `dev` flags from the URL. `riding()` checks `simState`. `applyForks` edits ability objects in place. |
| combat.js 1130 | Threat, hit/crit/resist, XP, souls, pet and charm, loot, casting, effects | Writes `player` (94), `inv`, `mobs`, `grounds`, `kills`, `store`. Calls render, audio, UI and net. Checks `zoneId` 17 times. |
| update.js 256 | The tick: movement, regen, buffs, grounds/traps, mob ladder, DoTs | Input (C). NPC, critter and tutorial ticks. Spawn authority (`:129`). |
| world.js 1323 | Flow plus monster behaviours plus drawing (K) | Writes `mobs`, `spawns`, `map`, `slowArea`. |
| spawns.js 58 | Spawn points, `mobs[]`, group size `partyN` | `spawns` is reassigned from world, area and sim. |
| path.js 338 | Dijkstra maps, walking, fear, sight | Pure. Ports 1:1. AStarGrid2D can do tap-to-walk. |
| quest.js 62 | Quest line | Small, with some UI mixed in (`orbOpen`, `questCard`). |
| mount.js 125 | Horse rules (~30 lines), poof drawing, stable UI | Split it into 3. |
| join.js / past.js | Joined borders; herds of mobs past the border | Write `player` and `mobs` at the crossing. |
| tutorial.js / talk.js | Scripted wizard tutorial, talk panel | Mostly UI. Rules: gifts and flags only. |
| net.js 918 | Transport, routing, peers, follow, the authority block, interest | Holds UI (18 DOM uses) and checks `simState` 11 times. |
| sim.js 1167 | Arena, bots and playbooks, pace and climb sims | Resets globals by hand (G). Tests only the loaded class (A). |
| boss8, kinghead, malrec, malrec_finale, malrec_entrance | Boss looks | Truly looks only: no `hitMob`, spawn or player writes. They belong to the render side. |
| malrec_fight.js 221 | Iris's fight rules plus lit drawing | Closures (H). Split rules from drawing. |
| main.js 146 | Loop order, class picker, resume spot, `?debug` hook | The loop order is the real tick contract. |
| data/classes, mobs, items, quests | All numbers: CLASSES, FORKS, STATS, CRIT, TYPES, XP, souls, GROUP_SCALE, ITEMS, TRICKS, LOOT, chests | Already plain data. Excellent. |
| data/maps/*.js | ASCII grids plus spawns, exits, critters | Ports through a converter. |
| other data/* | base64 sprites, sounds, changelog | Assets (6.4 MB). These become PNG/WAV files plus SpriteFrames. |

## Proposed Godot layout (rules side)

**Resources (`.tres`).** One converter script turns the JS data into these. The JS stays the source of truth until the switch.
- `ClassDef`: hp/mana growth, AC, crit, passives, `abilities: Array[AbilityDef]`.
- `AbilityDef`: numbers, plus the `kind` record (candidate 1: castable, apply, describe, crit, look id, wire id).
- `ForkDef`: overrides. Effective abilities are computed from it, so ability objects are never edited in place.
- `MonsterDef`: stats, `behaviours: Array[BehaviourDef]` (F), and one attack-timing table.
- `ItemDef`/`TrickDef`, `LootTable`, `QuestStep`, `AreaDef` (grid, spawns, exits, joins, `area_script`).

**Autoloads** (none of them draw):
- `Rules`: pure static formulas (`lvAt`, `cdAt`, `manaCost`, `xpPay`, resist, threat).
- `GameState`: players by id, `AreaState`, run, game clock, one RNG, a timers list (D), and `mode`.
- `Sim`: fixed-step `step(dt)` in the order from the `main.js` loop. It runs under `godot --headless` with no scene tree.
- `Authority`: `LocalAuthority` (solo and host phone) now, `ServerAuthority` later. It owns AI, spawns, rolls and payout.
- `Net`: transport plus the `MessageKinds` table (I).
- `SaveStore`: one key scheme, upgrades, per-character slots.
- `Events`: signals such as `hit`, `heal`, `died`, `loot`, `log`, `banner`, `sfx` (J).

**RefCounted classes (not nodes):** `PlayerModel`, `MobModel`, `PetModel`, `CastController` (candidate 3), `Pathing`, `Behaviours/*` (Grasp, Toll, Chant, Charge, Flee, Swoop, IrisOrbs…), `AreaScript/*` (finale, King's head, altar), `KillPayout` (candidate 7's named steps), `AreaStreamer` (join plus past).

**Scenes:** `WorldView`, `PlayerView`, `MobView`. Each reads a model's view fields, which are set in the tick (candidate 2 plus E), and listens to `Events`. Views never write state.

## State ownership

- `GameState` is the only truth. Only rule code changes it, and only inside `Sim.step`.
- Touch, keyboard, bots and guest messages all become the same command objects (`move`, `tap_to`, `cast(slot)`, `target`) that are fed into the tick.
- `Authority.owns(area)` gates AI, spawns and rolls in one place.
- No wall-clock timers: every delay goes on the game-time timers list, so a seed replays exactly.

## Port nearly 1:1, or redesign

**Port 1:1:**
- All data numbers and the formulas.
- The RNG algorithm (keeps sims comparable).
- path.js.
- The map grids.
- The bot playbooks (`sim.js:113-711`).
- The tick order.
- The authority idea and interest rules (`net.js:3-15`, already designed for a server).

**Redesign:**
- Class-per-reload (A).
- Ability dispatch.
- The behaviour ladder.
- Kill payout.
- Area resets.
- Net messages.
- Saves.
- Settings and dev flags (moved out of rules).
- Tutorial (into a data-driven script).
- Joined borders (possibly one streamed map).

## Risks and unknowns

- **Sim baselines.** `tools/check-baseline.json` will drift unless the tick order, dt and the order of RNG calls match. Plan to re-baseline on purpose.
- **Frame time.** The browser caps dt at 0.05, while the sim uses `SIM_DT`. Godot should use a fixed rules tick.
- **Net transport.** PeerJS has no Godot equivalent. `WebRTCMultiplayerPeer` works on web but needs new signalling, and Android needs the webrtc-native plugin.
- **Hidden special cases.** About 100 kind, id and `zoneId` special cases each need a home, or they get lost.
- **The comments are the spec.** About 35% of the logic bytes are comments recording owner decisions. They have to be carried over into Resource descriptions and docs.

## Questions for the owner

1. Should you be able to switch class without restarting the game? I recommend yes: it also lets the sim test all classes in one run.
2. Is it OK if balance numbers shift slightly after the move, as long as the sim re-checks them? Or must the first build match exactly?
3. Should multiplayer wait until solo works in Godot?
4. Should old saves carry over, or do testers start fresh? A fresh start drops 20 upgrade steps.
5. Should Zone 1 stay as stitched areas, or become one continuous map?
6. Should internal names be renamed to the glossary's names (`malrec` becomes `iris`)?
7. What is the slowest phone that has to host a group?

## Size

| Part | Lines | Bytes |
|---|---|---|
| Rules logic in scope | 7,121 | 724 KB (35% comments) |
| Rules data (classes, mobs, items, quests, tutorial, maps, changelog) | 2,955 | 258 KB |
| Art and sound data | 3,522 | 6.4 MB |

Lines average about 100 characters. At normal GDScript density the logic is roughly 15–18k lines. combat, world, sim and net hold 64% of it. Around 1,000 lines of pure numbers can move over by script.
