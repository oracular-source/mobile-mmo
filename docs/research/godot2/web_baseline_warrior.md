# Web baseline: the Warrior bot, step by step (for the Godot sim to copy 1:1)

Numbers: `docs/research/godot2/web_baseline_warrior.json` (made by `python3 tools/godot_web_baseline.py`, web game v0.874).
Source of truth: `BOTS.warrior` and `B` in `js/sim.js`, `simFight` for the fight frame. If those change, re-run the tool.

## The fight frame (simFight)
1. `seedRng(seed)`; arena zone; player set to level L, full health, no buffs or cooldowns, XP frozen (no level-ups mid-fight).
   Gear: the starter kit only (`STARTER.warrior` is empty, so no gear at all). No skill choices (forks). Auto-cast **off**.
2. `prep()` (Warrior: nothing, returns true at once). Top up health.
3. Spawn the mob 80 px east of the player at its level (`arenaMob`, mobs.js stats).
4. Every tick (1/30 s): `if (!B.counter()) bot.think()`, then `update(1/30)`.
5. Stop: player dead (loss), every mob dead (win), or 240 s (420 s for a named such as Ironshell) (timeout).
6. Win: sit until 80% health; that time is `rest_s`, not part of kill time.

## B.counter() (runs before think, every tick)
Boss telegraphs only (hazard rings, the Toll, Grasp, heal casts, telegraphed bolts). None of the crossroads mobs cast,
so in this baseline it never acts. A Godot runner may stub it to "return false" for these scenarios.

## think(), top rule first (one action per tick, then stop)
Helpers: `pad(m) = reach(m) - 11` (rat 5, beetle 8, Ironshell 14). `can(id)` = learned at this level, off cooldown, and the
global cooldown (1.5 s) is free unless the ability is off-GCD (Shield Bash, Defensive Stance). `target` = current target if
alive, else the first mob chasing you, else the nearest mob. `hitting` = mobs on you within 16+pad and not stunned.

0. If casting (Bandage's 2 s cast): do nothing.
1. **Pull (nothing chasing yet):** from level 9 with Throw Stone: walk to 75 px and Throw. Before 9: walk into 14+pad;
   then Shield Bash if ready, else Strike.
2. **Movement:** if the target is chasing and farther than 16+pad and not stunned, stand still (let it come);
   otherwise walk to 14+pad of it.
3. Last Stand is up and Bandage ready: stop, Bandage.
4. Level 8+: Defensive Stance toggle. risky = health < 40% or 3+ mobs on you. Switch on when risky; switch off when not
   risky and health > 70%.
5. Health < 35%, nothing `hitting`, Bandage ready: stop, Bandage.
6. A fight mob within 38 px going for someone else: Taunt it (level 11; never fires solo).
7. Target farther than 18+pad: do nothing this tick.
8. Hamstring if the target isn't snared and is above 25% health (level 7+).
9. Shield Bash.
10. Cleave if 2+ mobs within 24+pad (level 3+).
11. Cleave if the target is stunned and you're in Battle Stance (the Bash then Cleave combo; level 3+).
12. Strike.

"Swings" in the numbers are Strike casts: the Warrior has no separate auto-attack in the sim; Strike is the bar's first
button, and the bot taps it whenever the global cooldown is free (what auto-cast does in play).

Abilities by level: Strike 1, Shield Bash 1, Cleave 3, Bandage 5, Hamstring 7, Defensive Stance 8, Throw Stone 9, Taunt 11.

## Scenario 1: duels
Warrior 1-5 vs grave rat 1 and 2, mire beetle 2 and 3 (their mobs.js level ranges); Ironshell 7 (its crossroads spawn)
vs Warrior 5, 6, 7. 20 seeds each: fight s uses `seedRng(1000+s)`, s = 0..19 (same as runSim). XP is the game's
`xpPay(mobLv, def, L, 'crossroads')` on a win.

## Scenario 2: 5 minutes at the crossroads (not a real walk)
The web sim can't walk a real route on the map. This copies `paceRun`'s rules for the crossroads alone: spawns in
`paceList` order (lowest level first, named last), a spawn's level rolled with `seedRng(k*7919+fights*31+kills*17+1)`,
skip if above L+2 (named L+1) or below L-3, walking time = straight line x 1.4 / 34 px/s (first leg from the map's start
spot, tile 25,37), one arena `simFight` per spawn with seed `k*104729+fights` (2 tries), a death costs 25 s and 10% of the
level's XP, real levelling between fights (each fight starts at full health), stop once 300 game seconds pass. 5 seeds.

## Key numbers (mean of 20; kill time on wins)
| Warrior | Mob | Wins | Kill s (sd) | Dmg taken | XP | Strikes |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | rat 1 | 20/20 | 8.7 (1.3) | 4.5 | 8 | 5.6 |
| 1 | beetle 3 | 20/20 | 31.3 (3.2) | 66.5 | 22 | 20.6 |
| 3 | beetle 2 | 20/20 | 12.6 (1.0) | 12.0 | 11 | 7.0 |
| 5 | beetle 3 | 20/20 | 11.2 (0.8) | 10.6 | 9 | 6.1 |
| 5 | Ironshell 7 | 0/20 | - | 177 | 0 | 22.8 |
| 6 | Ironshell 7 | 5/20 | 53.2 (4.8) | 199 | 14.5 | 28.8 |
| 7 | Ironshell 7 | 20/20 | 42.9 (1.6) | 113 | 48 | 21.7 |
Pace: 302-329 s, 15-17 kills, no deaths, level 2 reached (157-187 XP), ~120 Strikes and ~21 Bashes per run.
