# BOAR1: the Boar boss fight, math first (Dec 20, Code helper for Art 2)

Light math only, no sim. The card's one short sim checks the pick afterwards. Numbers are read from `js/data/mobs.js`,
`js/world.js` (the boar's charge, the toll), `js/combat.js` and the sim's saved results (`tools/check-baseline.json`,
`docs/sim-results.md`).

How the game works out a monster's numbers: **health = hp + hpl × level**, **one hit = dmg + dmgl × level** (rolled
0.7 to 1.25), and **every monster swings once every 2 s**. A monster above your level hits 15% harder for each level.
You walk at **34 px a second** (a tile is 16 px), and every class walks at that speed.

## Today's comparison numbers

| Who | Level | Health | One hit | Walks | His move |
| --- | --- | --- | --- | --- | --- |
| A normal enemy (the yardstick) | 13 | 310 | 23 | | |
| Thornback boar (the cave's 3) | 12 | 332 | 23 | 27 | Charge: lowers his head 0.7 s, then runs at you at 86 px/s, **homing** (he follows you), and hits when he gets there. Every 8 s, only when you're 2 to 7.5 tiles away. |
| Old Gnawbone | 6 | 311 | 15 | 31 | 2 rats at 2/3 health and 2 at 1/3 |
| The Skeleton King | 7 | 555 | 23 | 27 | Bone Throw 22 damage: 2 s cast, about every 7 s. Bats at half health. |
| Greyfang (the comparison) | 11 | 768 | 32 | 34 | Howl: his 2 wolves come from far off |
| Old Scar (rare) | 11 | 696 | 34 | 36 | none, just hits hard |
| The Bellringer | 15 | 1020 | 39 | 25 | Toll every 10 s: 1.5 s ring-up, a wave 46 damage up close; a pillar blocks it; right next to him = stunned 1 to 3 s |

Bosses run about **2.85 × a normal enemy's health** (the King, Greyfang and the Bellringer all sit at 2.8 to 2.9 ×) and
about **1.6 × its hit**.

**Your side at level 12-13** (estimated from the sim's level 10 single-skeleton kills, plus about 15% for two more
levels; skeletons wear the same armor as boars, so it carries over):
- Damage a second: **typical class about 26** (Druid, Wizard, Paladin, Shaman, Magician, Monk), fastest about 40 (Bard,
  Enchanter), **slowest about 15** (Shadow Knight, then Cleric, Ranger, Necromancer, Warrior at 18 to 21; the Cleric
  and Paladin are slower here than on skeletons, since boars aren't undead).
- Health at level 13 with no gear: Enchanter 151, Wizard 162, Necromancer 179, Druid 196, Cleric 213, Rogue 245,
  Warrior 268. Gear adds 3 health per point of stamina (+20 to +40 in a normal kit).

## How the fight goes (all options)

1. He sees you, comes at you, and swings at 2 s like anything else. He **walks at 30**, a bit slower than you: a
   caster can walk away from him, and the charge is what catches you.
2. **Charge**: first one about 4 s into the fight, then one every so often (the options below). He **trots back about
   4 tiles first** (about 1.5 s), so a melee class standing on him gets the same warning as a caster far away.
3. **Wind-up**: he paws the ground (the passed 2-frame wind-up). For the first part he turns to follow you. Then a dust
   puff and a faint streak on the floor along his lane: **his aim is locked**. That locked part, plus his run to you,
   is your sidestep time.
4. **The run**: a straight line at his locked aim, up to where you stood plus 3 tiles.
   - **Hits you**: charge damage, he stops on you, no window.
   - **Misses and runs out**: skids, **open 2 s** (stands panting, doesn't swing or move).
   - **Hits a pillar, boulder or wall** after at least 1.5 tiles of running: **stunned 3 s**. Same lesson as the
     toll: put a pillar behind you, sidestep, and he crashes into it.

Sidestep math: his front is 29 px wide, so you have to get about 20 px out of his lane. At 34 px/s that's **0.6 s of
walking**, plus about **0.4 s to see it and move your thumb** on a phone: **you need about 1.0 s from the lock to the
hit.**

## The 3 options

| | **A gentler** | **B middle (pick)** | **C harder** |
| --- | --- | --- | --- |
| Health at 13 | 800 (hp 190, hpl 47): 2.6 × normal | **950** (hp 222, hpl 56): 3.1 × | 1100 (hp 255, hpl 65): 3.5 × |
| Armor | 0.15 (same as the boars) | 0.15 | 0.15 |
| Melee hit | 32 (dmg 5.5, dmgl 2.0) | **36** (dmg 6, dmgl 2.3) | 40 (dmg 6.5, dmgl 2.6) |
| Charge hit | 50 (a third of a Wizard) | **65** (about 40% of a Wizard, a quarter of a Warrior) | 85 (about half a Wizard) |
| Wind-up | 1.4 s (follows you 0.6, locked 0.8) | **1.2 s** (follows 0.5, locked 0.7) | 1.0 s (follows 0.5, locked 0.5) |
| Run speed | 100 px/s (3 × your walk) | **120 px/s** (3.5 ×) | 150 px/s (4.4 ×) |
| Run length | your spot + 3 tiles (about 7 tiles) | same | same |
| Time to sidestep (lock to hit, from 4 tiles) | 1.44 s (0.44 s to spare) | **1.23 s** (0.23 s to spare) | 0.93 s (**too short**, see flag 1) |
| Charge every | 12 s | **9 s** | 7 s |
| Open / stun | 2 s / 3 s | 2 s / 3 s | 2 s / 3 s |
| Fight, typical class (bot) | about 35 s, 2 charges | **about 45 s, 3 charges** | about 50 s, 4 charges |
| Fight, slowest class (bot) | about 65 s, 4 charges | **about 80 s, 6 charges** | about 95 s, 8 charges |

Fight length is health ÷ (damage a second × time you can hit him). Melee can hit him about 78% of the fight (they lose
the trot back, wind-up and run), ranged about 93% (they lose about 1 s to the sidestep). Bots are perfect; real play
runs slower, maybe 1.5 × (so B is about 1 to 2 minutes by hand). For comparison: Greyfang with his two wolves is about
40 s for a bot, the Bellringer with his two guards about 60 s (107 s for the Cleric).

**Pick: B.** It keeps the ramp in order (Greyfang 768 at 11 → boar 950 at 13 → Bellringer 1020 at 15), gives 3 to 6
charges a fight so the dodge is the fight, and still leaves a quarter second to spare on a phone.

## What the 3 boars add

Each is level 12: 332 health, 23 a hit, with the normal homing charge. All three together have about the boss's
health again (1000), so a full visit is two pulls of boars (the pair west, the single east) and then him:
- Typical class: about 40 s of boars plus about 45 s of boss, with a sit between: **3 to 4 minutes a visit.**
- Slowest class: about 70 s of boars plus about 80 s of boss: **5 to 6 minutes a visit.** Fine for rule 1.
- Keep the boars **separate pulls from the boss** (he doesn't wake when they're pulled), and the boss doesn't call
  them. Boss plus 3 boars at once would be about 2,000 health of level 12-13s, too much for a solo Wizard or Cleric.

## The tusk key and his respawn

- Respawn: 5 minutes after he dies, the same as every named (`respawnTime` already gives named 300 s).
- **The key at 1 in 15, cave boars only:** 3 boars a clear × 1/15 = 0.2 keys a clear. Boars come back every 2 minutes,
  so that's about one key per 10 minutes of camping. He comes back on his own in 5, so the key would almost never
  save you time. (For comparison the crypt's 13 skeletons give about 0.9 shards a clear.)
- **Pick: 1 in 15 from every thornback boar in Wolfwood**, outside ones too (5 out in the wood + 3 in the cave). You
  find a tusk while out in the wood and go looking for him, which is the "stretch you go looking for" feel, and it
  keeps his 1 in 15. Other choice: cave boars only at 1 in 5 (about one key a clear, like the crown shard).

## Flags (game rules and catches)

1. **Phone sidestep (rule 4):** C leaves less time than a thumb needs (0.93 s vs about 1.0 s), so a person on a phone
   would get hit by most charges whatever they did. Don't go below B's 0.7 s locked wind-up at 120 px/s. No class is
   slower to sidestep (everyone walks 34); the cost for casters is a cancelled cast, not missing the dodge.
2. **Melee range:** the normal boar only charges from 2+ tiles away. If the boss charged from right on top of you there
   would be no time at all, so he **must trot back first** (step 2 above).
3. **Pets (rule 2, and so pets don't make it free):** he should aim the charge at **the player**, never at a pet
   (Necromancer, Magician, Enchanter's sword). Otherwise the pet tanks, never dodges, and the owner never sees the move.
4. **Stuns and roots during the wind-up:** on the normal boar they cancel the charge until the next 8 s. On the boss,
   cancel that charge but let him try again 3 s later, or the Enchanter, Druid, Wizard, Paladin and Warrior could stun
   every charge away. An attack slow (Slow Mind, Drowsy) lengthening the wind-up is fine, like the King's cast.
5. **The crash test must use his whole front** (left, middle and right of his 29 px snout line), not one centre point,
   or he slips past pillar edges. The two eastern pillars are only about 2.3 tiles (37 px) apart; a charge into that
   gap should count as a crash.
6. **Room size (18 × 14 picture; the floor is about 13.6 × 8.6 tiles):** a 4-tile back-off plus a 7-tile run fits
   east-west; most north-south charges end in a wall, which means a stun (fine: walls teach the same lesson as
   pillars). Sidestepping needs about 1.3 tiles of open floor beside you, and the floor between the pillars and
   boulders has that.
7. **Boars coming back mid-fight:** boars respawn after 2 minutes, and a slow class's full visit is 5 to 6 minutes, so
   the first two boars can come back while you're fighting him. Pick: the cave's boars don't respawn while the boss is
   fighting.
8. **Name clash:** `tusk` is already the junk item "Boar Tusk" that every boar drops (and "Sell all junk" sells). The
   key needs its own item and its own name (the owner names it; glossary in the same push), with the key rarity so it
   isn't sold as junk.
9. **The charge hit:** treat it as a big melee hit (armor softens it, +15% if you're level 12), but the Rogue's passive
   25% dodge shouldn't apply (your thumb is the dodge).
10. **Art note:** the passed run cycle moves about 4 px a frame at 90 ms (about 44 px/s). At 120 px/s his legs will
    slide about 3 × faster than they step. Dust behind him hides most of it; or the run frames go to about 60 ms.
11. **Groups:** the existing group scaling (+90% health, +30% damage a player) covers it; he aims each charge at the
    one player he's fighting, per player id.
