# Bard pack-kiting: options (card P4, Dec 7)

Throwaway tests only (patches injected in a headless page, no game numbers changed). One seed, Bard, arena fights from `js/sim.js`
plus two throwaway pack fights: 6 or 10 tunnel rats (level 4) and 4 wolves / 4 boars (level 9), run by a simple kite bot
(Dirge + Travel, stay just outside reach, wait when the back of the pack drifts out of Dirge's reach). Script: `/tmp/bkopt/run.py` (not in the repo).

## The math

**Speeds (px/s).** Bard base 34. Song of Travel: 54.4 out of a fight, 45.9 in one (1.35x). 1.25x = 42.5, 1.2x = 40.8, 1.1x = 37.4.

| Mob | Speed | | Mob | Speed |
|---|---|---|---|---|
| Ironshell, Drowned Prior | 22-23 | | tunnel/crypt rats, Gnawbone | 31 |
| beetle, corpse, Bride, great wisp, Bellringer | 24-25 | | blight wolf, Greyfang | 34 |
| Malrec, boar (+ charge), fen casters, Skeleton King | 26-27 | | Old Scar / Pale Rat | 36 / 37 |
| zealot, acolyte, skeleton | 28-29 | | bone bat / Gnawbone's rats | 40 / 42 |
| rat, big rat, ash wisp | 30 | | | |

**The key finding: speed is not what makes pack-kiting work.** Every Zone 1 trash mob except wolves is *slower than a Bard with no song at all* (34),
and a melee mob running at your speed never lands a hit. Tested: the kite bot cleared 6 rats with **0 damage taken** at Travel 1.35x, 1.2x, 1.1x, 1.0x
**and even 0.92x** (31 px/s, rat speed). Wolves (34) were kited with 0 damage at 1.0x too. What makes it strong is **Dirge**: damage that needs no
stopping and hits every mob in 32 px.

**Dirge per pulse** (every 3 s) = 6.25 + 3 x (level - 1), so 21 at level 6 (7 per second per mob).
Pack of 6 rats at level 6: Dirge = 6 x 21 = 128 damage per pulse (43/s) vs Slash on one mob ~21/s. With a 3-target cap: 64 per pulse (21/s, about Slash).
And kiting takes no damage, so no resting afterwards: that is the hidden multiplier.

**Boss bolt.** The Skeleton King stands still for a 2 s cast, range 110. To escape from distance d you need d + 2 x speed > 110.
The bot kites him at ~22 px, so it needs ~44+ px/s (about 1.3x, matching the v0.76 note). 1.25x needs d of 25, 1.2x needs 28: he gets hit every bolt.

## Results (one seed)

| Option | Numbers | King (L6-10) | Gnawbone (L5-10) | 6 rats (L6) | Pros / cons |
|---|---|---|---|---|---|
| Today | Travel fight 1.35x | wins all, 150 s at L6 | wins all, 0 dmg | **28.5 s, 0 dmg** | the problem |
| (a) flat cut | 1.25x or 1.2x | **dies every level** | wins | 28.5 s, 0 dmg | breaks bosses AND doesn't stop rat kiting. Reject. |
| (a+) cut + dodge step | 1.2x (or 1.1x); **1.4x while a monster is casting at you** (within 150 px) | wins all, same times | wins | 28.5 s, 0 dmg | bosses safe; feels less zippy and wolves get tighter (34 vs 40.8); does NOT curb rat packs |
| (b) Dirge cap | hits the **3 nearest** only | wins all, same times | wins, same | **46.5 s** (40.5 at L7) | hits the actual engine; bosses untouched (King + 2 bats, Gnawbone + adds die fast); still safe (0 dmg), so still a good soloer |
| (b') Dirge split | 3 mobs' worth shared out (each x min(1, 3/n)) | wins all | wins | 40.5 s | softer than the cap, same boss result; fiddlier to explain |
| (c) chaser rule | 1.1x (or 1.0x) with 3+ chasers, no named in the fight | wins all | wins | 28.5-30 s, 0 dmg | does nothing to rats (still faster than them); needs a boss exemption. Reject. |
| (d) world-side | kite-breakers in packs (chargers, fast, ranged, leap/root), later a leash | n/a | n/a | 4 boars **killed** the bot today (charge) | fixes it for every kiting class, fits the backlog card; slow to roll out, Zone 2 work |

Dungeon 1 (`--kit --forks ab`, level 15): identical for every option (6.6 / 6.0 min, 0 deaths): the geared bot (STR 10+, level 10+) stands and
fights with Chant + Discord, never Travel or Dirge, so this run doesn't test any of this. A real player kiting in Dungeon 1 is untested.

## Recommendation

1. **(b) Dirge hits at most 3 mobs**, ideally only while Song of Travel is playing ("a running Dirge reaches 3; a standing one reaches all"),
   so a Bard standing in a crowd with Chant still feels like a hybrid. Boss results unchanged. Pack clears go from ~2x faster than
   one-at-a-time to about even, still at no risk, so the Bard stays the easy, safe soloer the owner floated, not the fastest.
2. If the owner still wants him to *feel* slower: **(a+) Travel 1.2x in fights, 1.4x while a spell is being cast at you.** Boss bolts stay
   dodgeable (King wins every level, same times). Be clear it is about feel, not power: it won't change pack clears.
3. **(d)** as the world grows: one kite-breaker per pack family per zone (the boar already is one). A leash (mobs dragged far from home and
   not hit for a while go back) is the cleanest stop to "pull the whole zone" for every class; there is none today.
4. Skip the flat cut (a) and the chaser rule (c).

Sim note: (b) changes how many dice the Dirge rolls, so the check baseline would move for the Bard's King rows (bats) even though wins/times
don't; run `tools/check.py --update` in the same commit.
