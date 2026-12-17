# Pace: how long levels take and how full areas are (XP1, Dec 14)

The owner's calls and the numbers behind them, so Zone 2 starts from a system instead of guesses.

## Owner's stance (Dec 13–14)
- Levels should feel **even across the zone**: early levels a little faster than late ones, but late levels never ~2x (or more) the early ones. Before XP1 the Crossroads and tunnel flew by (levels 2–5 in ~6 min each) and the Chapel climb dragged (~35 min a level).
- Don't fix pace by just cutting XP: make early levels longer too, and give the early areas **more spots to train**, without cramming areas. Wolfwood and the Chapel were already full enough.
- It's a solo game first (other players show as ghosts unless grouped), so density is set for one player.

## The two knobs
1. **The level curve** (`KILLS_PER_LEVEL` in `js/data/mobs.js`): kills of an even-level standard monster per level. Since XP1 (draft r15): `8, 41, 56, 63, 64, 65, 66, 67, 68, 69, 76, 81, 82, 83, 84` for levels 1–15. Level 1 stays quick (~3 min) as the hook.
2. **Area fill**: how much of a level one sweep of an area gives (every spawn killed once). Measure with `python3 tools/sweep.py`.

## The rule for areas
- At an area's middle level, **one sweep ≈ 0.6–1.0 of a level** (Zone 1 after XP1: tunnel 0.8, graveyard 0.6, crypt 0.5–0.9, Wolfwood 0.7–1.0, Chapel 0.7–1.0).
- Well over 1 (the old Crossroads gave ~4 levels a sweep): players blow through it. Under ~0.5: players loop the same packs too often, so add a pack or raise some monsters' levels (spots to come back to, e.g. Ironshell 7 and the creek beetles 5–6 in the level 1–3 Crossroads).
- Spawns come back after 2 min, so nobody truly runs out; the sweep number is about variety and walking, not supply.
- Step-up monsters must make sense where they stand (owner, Dec 14: a level 5–7 grave rat pack outside the graveyard felt silly and was removed). A **level check** on the road into a harder area works well instead: a few monsters there a level or two higher, so players feel it gets more dangerous that way (Crossroads rats on the graveyard road, levels 3–4).
- Each area also needs a **step-up spot** inside it (a few monsters 2–3 levels above the area) so there is somewhere to go next without leaving.
- New monsters next to the start or the road should be at most 1–2 levels above a player who'd be there (sim: level 3 marsh beetles near the road killed level 1 bots; kept 2–3 near the road, 3–4 deeper).

## Targets (sim bots, gear on, all 14 classes, no quests)
- Minutes per level: early (2–5) ~16, late (10–13) ~22, so late is ~1.35x early. Whole climb to Malrec median ~4.3 h (3.6–5.1). Quests cut about a quarter; real players are slower than bots.
- Check with `python3 tools/climb.py --nogear-off` (the climb bot now stays in an area, up to 4 sweeps, until it reaches `CLIMB_STAY` in `js/sim.js`, like a player).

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
