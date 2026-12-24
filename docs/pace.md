# Pace: how long levels take and how full areas are (XP1, Dec 14; PACE2, Dec 17)

The owner's calls and the numbers behind them, so Zone 2 starts from a system instead of guesses.

## Owner's stance (Dec 13–14)
- Levels should feel **even across the zone**: early levels a little faster than late ones, but late levels never ~2x (or more) the early ones. Before XP1 the Crossroads and tunnel flew by (levels 2–5 in ~6 min each) and the Chapel climb dragged (~35 min a level).
- Don't fix pace by just cutting XP: make early levels longer too, and give the early areas **more spots to train**, without cramming areas. Wolfwood and the Chapel were already full enough.
- It's a solo game first (other players show as ghosts unless grouped), so density is set for one player.

## The two knobs
1. **The level curve** (`KILLS_PER_LEVEL` in `js/data/mobs.js`): kills of an even-level standard monster per level. Since PACE2 (v0.661): 8 at level 1, then **3 more each level** (`8, 11, 14 ... 47`, 385 kills to level 15; XP1 was 889). How big the XP numbers read is separate: `XP_KILL` (10 at level 1, +8% a level).
2. **Area fill**: how much of a level one sweep of an area gives (every spawn killed once). Measure with `python3 tools/sweep.py`.

## The rule for areas
- At an area's middle level, **one sweep ≈ 1.0–1.8 levels** since PACE2 (was 0.6–1.0): Zone 1 gives tunnel 1.7, graveyard 1.3, crypt 1.4, Wolfwood 1.9, Chapel ~1.5. One or two sweeps and you move on.
- Well over 2: players outlevel an area before seeing it. Under ~1: they loop the same packs, so add a pack or raise some monsters' levels.
- Spawns come back after 2 min, so nobody truly runs out; the sweep number is about variety and walking, not supply.
- Step-up monsters must make sense where they stand (owner, Dec 14: a level 5–7 grave rat pack outside the graveyard felt silly and was removed). A **level check** on the road into a harder area works well instead: a few monsters there a level or two higher, so players feel it gets more dangerous that way (Crossroads rats on the graveyard road, levels 3–4).
- Each area also needs a **step-up spot** inside it (a few monsters 2–3 levels above the area) so there is somewhere to go next without leaving.
- New monsters next to the start or the road should be at most 1–2 levels above a player who'd be there (sim: level 3 marsh beetles near the road killed level 1 bots; kept 2–3 near the road, 3–4 deeper).

## PACE3 (Dec 24, from his Dec 20 pacing grill, PACE4)
**His targets:** first-timer crossroads -> Brother Iris ~2.5-3 h; someone who knows the route ~1.5 h (his Dec 19-20 speed run was ~1-1 h 20); each area ~20-40 min, no getting stuck; first 15 minutes stay quick (levels 1-4); quests a smaller share (~20-25% once the hunter exists).
**What changed:**
- **Curve** (`KILLS_PER_LEVEL`): `8,11,14,22,26,30,33,36,38,40,42,43,44,45` to level 15 (was `8,11,14,17,...,47`): 432 kills to 15 (was 385). Levels 4-9 about a third longer (he reached the graveyard at ~8, built for 6-7); 10-14 barely change so the chapel isn't a wall.
- **Quests** (`QUEST_XP`): 0.75 -> 0.5 of a level a step: the four steps before Iris are ~19% of the climb (was ~28%).
- **Levels:** graveyard entrance corpses 4-5 -> 5-6; crypt skeletons -> 7; the Skeleton King 7 -> 9 (above the Bride's 8); the packs right by Wolfwood's three doors a level lower (his call: the rest of Wolfwood keeps its danger, Greyfang stays).
- **Horse** 12,000 -> 7,000 gold: he had ~5-6k at Iris (bots 12.5-15.5k, enchanting as they go). First horse 1.4x walking (MOUNT3, Dec 20).
- **Sim:** the climb bot's leave levels (`CLIMB_STAY`) now follow Desk's arrival targets: tunnel 7, graveyard 8, crypt 9, Wolfwood 12, chapel 14.
**Measured (climb, 1 run, gear on):** Warrior 2.2 h, Necro 2.2, Cleric 2.4, Wizard 2.3, Bard 2.0, Rogue 1.8 (was Warrior 1.7, Wizard 2.5). Areas (Warrior): crossroads 9 min, rat tunnel 26, graveyard 15, crypt 7, Wolfwood 37, chapel 23, Dungeon 1 10. Bots are a guide; his timed run decides (PACE4).
**Open:** "each area holds you 1-1.5 levels" can't hold everywhere with 6 areas for 14 levels: Wolfwood and the chapel each hold ~3 (sub-areas like the boar cave count toward it); the crypt is short (~7 min) by design (a dungeon-like run to the King).

## Targets (sim bots, gear on, all 14 classes, no quests; PACE2, v0.661)
- **About 2 hours to level 15.** Measured: median 1 h 47 min to 15 (1 h 29 to 2 h 9), 1.9 h to Malrec down; was 4.1 h. All 14 classes beat him.
- Minutes per level 1–14: `3, 4.5, 5, 5, 7, 7.5, 8, 8, 8.5, 11, 10, 8, 10.5, 9`. Quests make it shorter, real players are slower than bots.
- **Loot moved with it**, so a player reaches Malrec as geared as before (stats 54 vs 53, 3.5 blues and 2.4 pinks worn, both times): gear per kill x2.3, coins x3 (`LOOT.coin`; about 12,000 earned, 10,900 in hand after enchanting), orbs and named drops up, summon keys up. `AREA_XP` chapel 1.4 → 1.15.
- Check with `python3 tools/climb.py --nogear-off`. The bot stays in an area until `CLIMB_STAY` (js/sim.js); Wolfwood 11 and the Chapel 14 since PACE2, or it wanders back to old areas and the late levels zigzag.

## For Zone 2
- Pick the zone's minutes-per-level target first (continuing ~22–25 min, rising gently), set `KILLS_PER_LEVEL` 15+ to hit it, then fill each area to 0.6–1.0 of a level a sweep at its middle level, with one step-up spot each. Add each new area to `PLAN` in `tools/sweep.py` and to `CLIMB_AREAS`/`CLIMB_STAY`.

## The climb to 50: the plan (owner OK'd, Dec 17 15:17; a target, nothing to build yet)
**His stance:** "50 should be a brag, but I wanna respect players' time"; a happy medium, "I don't want it to be degenerate, but I don't want it to feel like nothing". Replaying comes from the classes and the endgame treadmill, not from a long climb.
- **About 30 hours to level 50** for one character, on the bots' clock (real players may take longer):

| Levels | Time | Kills | Feel |
| --- | --- | --- | --- |
| 1-15 | ~2 h | ~385 (+3 a level, card PACE2) | quick, learning your class |
| 15-30 | ~5.5 h | ~1,065 (still +3 a level) | steady, new zones |
| 30-50 | ~23 h | ~4,370 (about +13 a level from 30) | slower, each level feels earned |

- **No sudden step:** level 30 takes about what level 29 did plus a little; it only climbs faster from there.
- **The brag is mostly not the level:** the hardest tier of Malrec, the slow-run badge (REPLAY1), rare mounts and looks that only drop in the game, a second or third class at 50.
- **Max level isn't decided.** Launch is planned at 25-30 with a plan for 50. Re-check these numbers against real players' times once friends have played Zone 1, before building past it.
