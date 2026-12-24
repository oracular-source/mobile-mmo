# Spells: every ability's real numbers

Made by `python3 tools/spells_doc.py` from the game itself (the same helper as the in-game spell card, Menu → Spells → tap a
spell). Rerun it after any change to `js/data/classes.js` or the fight formulas; never edit this file by hand.

How to read it:
- **Lv** the level you learn it. **Mana** the cost when learned → at level 15 (costs grow with your mana bar).
- **Cast** seconds standing still (0 = instant, works on the move). **CD** cooldown when learned → its floor (it shrinks a
  little every level). **Range** in tiles (16 px = 1 tile; melee is about 1 tile). **Dur** how long it lasts when learned →
  at level 15 (timers grow from the level you learn them).
- **Lv 1 / 5 / 10 / 15**: damage or healing at that level with **no gear**, before the mob's armor, as the min–max roll
  (`×2` = that many hits). DoTs, heals over time and ground circles show per tick × ticks ≈ total. `—` = not learned yet
  (fork sides: before the choice level). Gear adds STR (melee, bows) or INT (spells, heals, pets) on top; crit is 1.5×.
- Fork sides ("lv 10 choice for ...") are the full ability with that side picked.
- **Rules** under each class: what it does in plain words, stacking, area, and the special rules from the code.

Rules for every ability (from the code, not repeated below):
- Every ability starts a 1.5s global wait before the next one (unless it says otherwise).
- Spells on a target can be resisted and weapon skills can miss: 5% on an even-level mob, +10% per level it is above you, down to 2% on much lower mobs. Mana is still spent.
- Cast-time spells: moving cancels the cast, and each hit you take has a 15% chance to interrupt it.
- Direct hits, DoT ticks and pet hits can crit for 1.5×: 5% base chance (rogue 7%, wizard 7%, warrior 4%, paladin 4%, shadowknight 4%), +0.5% per DEX point. Heals crit too; heal ticks, songs and damage shields never do.
- Damage numbers are before the mob's armor (each mob takes its armor share off).
- Roots, snares, slows, stuns, fears, sleeps and DoTs last 15% shorter per level the mob is above you (down to ×0.25) and longer on lower mobs (up to ×1.5). The table shows an even-level mob.
- A direct hit breaks a root 1 time in 4; DoT ticks never do. DoTs tick every 3s, heals over time every 2s.


## Druid

*Caster.* Nature caster. Kites with snares, roots and rot.

| Ability | Kind | Lv | Mana | Cast | CD | Range | Dur | Lv 1 | Lv 5 | Lv 10 | Lv 15 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Thornlash | nuke | 1 | 5→11 | 0 | — | 5 | — | 9–13 | 20–26 | 32–44 | 45–61 |
| Mending Touch | heal | 3 | 11→22 | 1.2 | 8→4 | — | — | — | 41–50 | 68–83 | 95–116 |
| Tanglefoot | snare | 1 | 6→14 | 0 | 18→10 | 5 | 24→38 | 24s snare | 28s snare | 33s snare | 38s snare |
| Creeping Rot | dot | 5 | 11→19 | 0 | 12→6 | 5 | 18→23 | — | 10–12/tick ×6 ≈66 | 17–21/tick ×6 ≈114 | 24–30/tick ×7 ≈189 |
| Rootgrip | root | 7 | 11→17 | 0.6 | 24→12 | 5 | 12→16 | — | — | 13.5s hold | 16s hold |
| Barkskin | buff | 9 | 18→24 | 0 | 30→15 | — | 120 | — | — | 120s | 120s |
| Thornskin | buff | 11 | 20→24 | 0 | 6 | — | 120 | — | — | — | 4–5 per hit |
| Starfire | nuke | 8 | 17→24 | 2.5 | 8→5 | 5 | — | — | — | 71–97 | 99–135 |
| Tanglefoot → **Thornsnare** | snare | 10 | 11→14 | 0 | 10 | 5 | 33→38 | — | — | 33s snare | 38s snare |
| Tanglefoot → **Tangle Field** | snare | 10 | 11→14 | 0 | 10 | 5 | 33→38 | — | — | 33s snare | 38s snare |
| Creeping Rot → **Sap Strength** | dot | 12 | 17→19 | 0 | 6.8→6 | 5 | 21.5→23 | — | — | — | 26–32/tick ×7 ≈201 |
| Creeping Rot → **Blight Spores** | dot | 12 | 17→19 | 0 | 6.8→6 | 5 | 21.5→23 | — | — | — | 24–30/tick ×7 ≈189 |
| Mending Touch → **Wild Regrowth** | hot | 14 | 21→22 | 0 | 4 | — | 8 | — | — | — | 23–29/tick, 4 ticks ≈104 |
| Mending Touch → **Verdant Touch** | heal | 14 | 21→22 | 2 | 4 | — | — | — | — | — | 126–154 |

### Druid: rules

- **Thornlash** (Nuke). Hits your target.
  - Hits 50% harder on an enemy held by roots, 20% harder on a snared or slowed one (the bigger one counts).
- **Mending Touch** (Heal). Heals you (or the player you picked in a group).
- **Tanglefoot** (Snare). Slows your target's walking to 50% speed. Stacking: Recast sets it again (no stacking).
  - Lasts longer on lower-level mobs, shorter on higher ones.
- **Creeping Rot** (DoT). Poisons your target: it takes damage every 3s. Stacking: Recast replaces it (restarts the timer; no stacking).
  - Lasts longer on lower-level mobs, shorter on higher ones. Ticks can crit and don't break roots.
- **Rootgrip** (Root). Holds your target in place: it can't walk, but it can still swing and cast. Stacking: Recast sets it again.
  - Each direct hit on it has a 1 in 10 chance to break it. DoT ticks never do.
- **Barkskin** (Armor). You take 25% less damage from every hit. Stacking: Recast refreshes it.
  - In a group: also lands on players near you.
- **Thornskin** (Damage shield (you or an ally)). Whatever hits the one wearing it takes thorn damage back. Stacking: Recast refreshes it.
  - In a group: goes on the player you picked (tap them, like for a heal); otherwise on you.
- **Starfire** (Slow big nuke). Hits your target.
  - Hits 50% harder on an enemy held by roots.
- **Tanglefoot → Thornsnare (lv 10 choice for Tanglefoot)** (Snare). Slows your target's walking to 50% speed. Stacking: Recast sets it again (no stacking).
  - Thorns: 14 every 3s while it walks (not while it stands and swings).
  - Lasts longer on lower-level mobs, shorter on higher ones.
- **Tanglefoot → Tangle Field (lv 10 choice for Tanglefoot)** (Snare). Slows your target's walking to 50% speed. Stacking: Recast sets it again (no stacking).
  - Also snares every mob within 3 tiles of your target for 80% as long.
  - Lasts longer on lower-level mobs, shorter on higher ones.
- **Creeping Rot → Sap Strength (lv 12 choice for Creeping Rot)** (DoT). Poisons your target: it takes damage every 3s. Stacking: Recast replaces it (restarts the timer; no stacking).
  - Lasts longer on lower-level mobs, shorter on higher ones. Ticks can crit and don't break roots.
  - The mob hits 15% softer while it lasts.
- **Creeping Rot → Blight Spores (lv 12 choice for Creeping Rot)** (DoT). Poisons your target: it takes damage every 3s. Stacking: Recast replaces it (restarts the timer; no stacking).
  - Lasts longer on lower-level mobs, shorter on higher ones. Ticks can crit and don't break roots.
  - Also lands on up to 2 mobs within 2.5 tiles of the target, at 60%.
- **Mending Touch → Wild Regrowth (lv 14 choice for Mending Touch)** (Heal). Heals you (or the player you picked in a group) a little every 2s. Stacking: Recast restarts it (one at a time).
  - Heal ticks can't crit.
- **Mending Touch → Verdant Touch (lv 14 choice for Mending Touch)** (Heal). Heals you (or the player you picked in a group).
  - Healing past full becomes a shield for 8s.

## Warrior

*Tank.* Armored tank. No mana; skills on cooldowns. Hold the Line: takes 20% less damage for each mob on you (up to 3). Last Stand: once a fight, a killing blow leaves you at 1 HP and you can't die for 5s (damage cut by 75%). Hardest class to kill.

| Ability | Kind | Lv | Mana | Cast | CD | Range | Dur | Lv 1 | Lv 5 | Lv 10 | Lv 15 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Strike | nuke | 1 | 0 | 0 | — | 1.1 | — | 9–12 | 19–25 | 31–43 | 44–60 |
| Bandage | heal | 5 | 0 | 2 | 20→12 | — | — | — | 33–41 | 56–68 | 78–96 |
| Throw Stone | nuke | 9 | 0 | 0 | 6→4 | 5 | — | — | — | 11–15 | 15–21 |
| Shield Bash | stun | 1 | 0 | 0 | 12→8 | 1.1 | 2→3.4 | 4–6, stun 2s | 8–10, stun 2.4s | 12–16, stun 2.9s | 16–22, stun 3.4s |
| Hamstring | snare | 7 | 0 | 0 | 18→10 | 1.1 | 16→24 | — | — | 19s snare, 4–5/tick ×6 | 24s snare, 6–7/tick ×8 |
| Defensive Stance | buff | 8 | 0 | 0 | 3 | — | toggle | — | — | toggle | toggle |
| Cleave | cleave | 3 | 0 | 0 | 10→6 | — | — | — | 16–21 each | 26–36 each | 37–50 each |
| Taunt | taunt | 11 | 0 | 0 | 8→6 | 2.5 | — | — | — | — | — |
| Shield Bash → **Shield Slam** | stun | 10 | 0 | 0 | 8 | 1.1 | 4.6→5.4 | — | — | 12–16, stun 4.6s | 16–22, stun 5.4s |
| Shield Bash → **Shield Sweep** | stun | 10 | 0 | 0 | 8 | 1.1 | 3.8→4.4 | — | — | 12–16, stun 3.8s | 16–22, stun 4.4s |
| Cleave → **Whirlwind** | cleave | 12 | 0 | 0 | 6 | — | — | — | — | — | 49–66 each |
| Cleave → **Sunder** | cleave | 12 | 0 | 0 | 6 | — | — | — | — | — | 37–50 each |
| Defensive Stance → **Iron Stance** | buff | 14 | 0 | 0 | 3 | — | toggle | — | — | — | toggle |
| Defensive Stance → **Retaliation** | buff | 14 | 0 | 0 | 3 | — | toggle | — | — | — | toggle |

### Warrior: rules

- **Strike** (Melee). Hits your target.
  - In Battle Stance, Strike hits 15% harder.
- **Bandage** (Heal). Heals you (or the player you picked in a group).
- **Throw Stone** (Pull). Hits your target.
- **Shield Bash** (Stun). Hits your target and stuns it: it can't move, attack or cast. Stacking: Recast sets the stun again (no stacking).
  - A stun stops a mob's spell (interrupt).
  - Fires the moment you tap it, even mid-swing (no global wait).
  - In Battle Stance it hits 15% harder; in Defensive Stance the stun lasts 30% longer.
- **Hamstring** (Snare). Slows your target's walking to 50% speed. It also attacks and casts slower. Stacking: Recast sets it again (no stacking).
  - In Defensive Stance it slows swings 29% and bleeds half as much.
  - Also ticks like a DoT while the snare holds (its own DoT: stacks with your others).
  - Lasts longer on lower-level mobs, shorter on higher ones.
- **Defensive Stance** (Stance). Tap to switch between Battle Stance and Defensive Stance. In Defensive you take 25% less damage from every hit and build double threat. In Battle your skills hit harder. Stacking: Recast refreshes it.
  - Battle: Strike +15%, Shield Bash +15%, Cleave +30% on stunned mobs, Hamstring bleeds fully. Defensive: Shield Bash stuns 30% longer, Hamstring slows swings more (half the bleed).
  - Fires the moment you tap it, even mid-swing. 3s between swaps.
  - Lasts until you die.
- **Cleave** (Area). Hits every mob around you. Area: Every mob within 1.5 tiles of you (plus its reach).
  - In Battle Stance, stunned mobs take 30% more (Shield Bash, then Cleave).
  - Each mob rolls its own resist.
- **Taunt** (Taunt). Your target turns to attack you.
  - Never misses.
- **Shield Bash → Shield Slam (lv 10 choice for Shield Bash)** (Stun). Hits your target and stuns it: it can't move, attack or cast. Stacking: Recast sets the stun again (no stacking).
  - A stun stops a mob's spell (interrupt).
  - Never misses, so it always breaks a cast.
  - Fires the moment you tap it, even mid-swing (no global wait).
  - In Battle Stance it hits 15% harder; in Defensive Stance the stun lasts 30% longer.
- **Shield Bash → Shield Sweep (lv 10 choice for Shield Bash)** (Stun). Hits your target and stuns it: it can't move, attack or cast. Stacking: Recast sets the stun again (no stacking).
  - A stun stops a mob's spell (interrupt).
  - Fires the moment you tap it, even mid-swing (no global wait).
  - In Battle Stance it hits 15% harder; in Defensive Stance the stun lasts 30% longer.
  - Also hits and stuns every other mob in front of you within 1.6 tiles (stun 80% as long).
- **Cleave → Whirlwind (lv 12 choice for Cleave)** (Area). Hits every mob around you. Area: Every mob within 2.1 tiles of you (plus its reach).
  - 2× threat on every mob hit.
  - In Battle Stance, stunned mobs take 30% more (Shield Bash, then Cleave).
  - Each mob rolls its own resist.
- **Cleave → Sunder (lv 12 choice for Cleave)** (Area). Hits every mob around you. Area: Every mob within 1.5 tiles of you (plus its reach).
  - Needs your target next to you.
  - Cracks your target's armor: +20% damage taken for 10s.
  - In Battle Stance, stunned mobs take 30% more (Shield Bash, then Cleave).
  - Each mob rolls its own resist.
- **Defensive Stance → Iron Stance (lv 14 choice for Defensive Stance)** (Stance). Tap to switch between Battle Stance and Defensive Stance. In Defensive you take 35% less damage from every hit and build double threat. In Battle your skills hit harder. Stacking: Recast refreshes it.
  - Battle: Strike +15%, Shield Bash +15%, Cleave +30% on stunned mobs, Hamstring bleeds fully. Defensive: Shield Bash stuns 30% longer, Hamstring slows swings more (half the bleed).
  - Fires the moment you tap it, even mid-swing. 3s between swaps.
  - Lasts until you die.
- **Defensive Stance → Retaliation (lv 14 choice for Defensive Stance)** (Stance). Tap to switch between Battle Stance and Defensive Stance. In Defensive you take 25% less damage from every hit and build double threat. In Battle your skills hit harder. Stacking: Recast refreshes it.
  - Battle: Strike +15%, Shield Bash +15%, Cleave +30% on stunned mobs, Hamstring bleeds fully. Defensive: Shield Bash stuns 30% longer, Hamstring slows swings more (half the bleed).
  - Fires the moment you tap it, even mid-swing. 3s between swaps.
  - Retaliation: every hit you take strikes back for 15.
  - Lasts until you die.

## Rogue

*Melee.* Sneaky melee damage. Open from Hide with a huge Backstab, hit hard from behind, Evade to drop aggro. Dodges a quarter of melee hits, but has no heal: best with a tank.

| Ability | Kind | Lv | Mana | Cast | CD | Range | Dur | Lv 1 | Lv 5 | Lv 10 | Lv 15 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Stab | nuke | 1 | 0 | 0 | — | 1.1 | — | 4–6 ×2 | 9–12 ×2 | 15–20 ×2 | 21–28 ×2 |
| Backstab | backstab | 2 | 0 | 0 | 10→6 | 1.1 | — | — | behind 72–88 / Hide 108–132 | behind 126–154 / Hide 189–231 | behind 180–220 / Hide 270–330 |
| Hide | stealth | 1 | 0 | 0 | 6→3 | — | — | — | — | — | — |
| Throwing Knife | nuke | 5 | 0 | 0 | 6→4 | 5 | — | — | 8–10 | 13–17 | 18–24 |
| Gouge | stun | 8 | 0 | 0 | 10→6 | 1.1 | 3.5→4.2 | — | — | 11–15, stun 3.7s | 15–21, stun 4.2s |
| Rend | dot | 9 | 0 | 0 | 12→6 | 1.1 | 15→18 | — | — | 22–26/tick ×5 ≈120 | 31–37/tick ×6 ≈204 |
| Evade | evade | 7 | 0 | 0 | 30→18 | — | 3→4.2 | — | — | 3.5s | 4.2s |
| Sprint | buff | 11 | 0 | 0 | 40→25 | — | 8→9.2 | — | — | — | 9.2s |
| Evade → **Ambush** | evade | 10 | 0 | 0 | 26.4→18 | — | 3.5→4.2 | — | — | 3.5s | 4.2s |
| Evade → **Feint** | evade | 10 | 0 | 0 | 26.4→18 | — | 3.5→4.2 | — | — | 3.5s | 4.2s |
| Gouge → **Blind** | stun | 12 | 0 | 0 | 6.4→5 | 1.1 | 13.2→14.1 | — | — | — | 15–21, stun 4.2s |
| Gouge → **Kidney Shot** | stun | 12 | 0 | 0 | 5.4→4 | 1.1 | 2.8→3.1 | — | — | — | 15–21, stun 3.1s |
| Rend → **Garrote** | dot | 14 | 0 | 0 | 9→6 | 1.1 | 17.5→18 | — | — | — | 34–41/tick ×6 ≈224 |
| Rend → **Lacerate** | dot | 14 | 0 | 0 | 9→6 | 1.1 | 17.5→18 | — | — | — | 23–28/tick ×6 ≈153 |

### Rogue: rules

- **Stab** (Melee). Two quick stabs, each with its own roll and crit.
  - The second dagger goes to a weaker mob right next to you if one has less health left than your target.
  - Each hit lands on its own frame of the move.
- **Backstab** (Backstab). A big stab in the back. Only works from behind, from Hide, or on a stunned or Evaded target.
  - Attacking from Hide with your main attack opens with Backstab when it's ready.
- **Hide** (Stealth). You melt into the shadows: mobs won't notice you. Attacking or getting hit ends it.
  - You sneak at 70% speed. Can't start while something is fighting you.
- **Throwing Knife** (Pull). Throws a knife at your target that skips on to other mobs fighting you.
  - Bounces to up to 2 other mobs already fighting you within 3 tiles of the target, for 60% (5–6) each. Never pulls mobs that aren't fighting you.
- **Gouge** (Stun). Hits your target and stuns it: it can't move, attack or cast. Stacking: Recast sets the stun again (no stacking).
  - A stun stops a mob's spell (interrupt).
- **Rend** (Bleed). Poisons your target: it takes damage every 3s. Stacking: Recast replaces it (restarts the timer; no stacking).
  - Lasts longer on lower-level mobs, shorter on higher ones. Ticks can crit and don't break roots.
  - Uses STR (a bleed).
- **Evade** (Drop aggro). Every mob fighting you forgets you for a moment: Hide to escape, or get behind to Backstab.
  - Only works while something is fighting you. A direct hit snaps a mob out of it.
- **Sprint** (Speed). You run 50% faster. Stacking: Recast refreshes it.
- **Evade → Ambush (lv 10 choice for Evade)** (Drop aggro). Every mob fighting you forgets you for a moment: Hide to escape, or get behind to Backstab.
  - Only works while something is fighting you. A direct hit snaps a mob out of it.
  - Ambush: your target is stunned 3s and your next Backstab crits for 2×.
- **Evade → Feint (lv 10 choice for Evade)** (Drop aggro). Every mob fighting you forgets you for a moment: Hide to escape, or get behind to Backstab.
  - Only works while something is fighting you. A direct hit snaps a mob out of it.
  - Feint: every mob within 1.9 tiles is dazed (stunned) for 2s.
- **Gouge → Blind (lv 12 choice for Gouge)** (Stun). Hits your target and stuns it: it can't move, attack or cast. Stacking: Recast sets the stun again (no stacking).
  - A stun stops a mob's spell (interrupt).
  - With another mob fighting you: a 14.1s sleep instead, broken by any damage (not on bosses). Alone or on a boss: the normal stun.
- **Gouge → Kidney Shot (lv 12 choice for Gouge)** (Stun). Hits your target and stuns it: it can't move, attack or cast. Stacking: Recast sets the stun again (no stacking).
  - A stun stops a mob's spell (interrupt).
  - Your next 2 Backstabs work from any side (for 15s).
- **Rend → Garrote (lv 14 choice for Rend)** (Bleed). Poisons your target: it takes damage every 3s. Stacking: Recast replaces it (restarts the timer; no stacking).
  - Lasts longer on lower-level mobs, shorter on higher ones. Ticks can crit and don't break roots.
  - From Hide: stops the mob's spell, delays its next one by 3s, and bleeds 2×.
  - Uses STR (a bleed).
- **Rend → Lacerate (lv 14 choice for Rend)** (Bleed). Poisons your target: it takes damage every 3s. Stacking: Stacks up to 3 times on one mob; past that a recast replaces the oldest.
  - Lasts longer on lower-level mobs, shorter on higher ones. Ticks can crit and don't break roots.
  - Uses STR (a bleed).

## Necromancer

*Pet.* Dark caster with an undead pet that tanks for you. Lifetaps, plague, fear, and a shroud that hands your foes to the pet.

| Ability | Kind | Lv | Mana | Cast | CD | Range | Dur | Lv 1 | Lv 5 | Lv 10 | Lv 15 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Lifetap | lifetap | 1 | 4→9 | 0 | — | 3.8 | — | 7–10 | 15–21 | 26–35 | 36–48 |
| Raise Bones | pet | 3 | 17→30 | 3 | 30→15 | — | — | — | 86 hp, 9–13/1.8s | 146 hp, 15–23/1.8s | 206 hp, 22–32/1.8s |
| Siphon Plague | dot | 1 | 9→18 | 0 | 10→5 | 5 | 18→25 | 5–7/tick ×6 ≈36 | 13–15/tick ×6 ≈84 | 22–26/tick ×7 ≈168 | 31–37/tick ×8 ≈272 |
| Dread | fear | 8 | 12→16 | 0 | 20→12 | 5 | 6→8.1 | — | — | 6.6s | 8.1s |
| Grave Shroud | feign | 9 | 8→10 | 0 | 60→35 | — | — | — | — | 8s on the pet | 8s on the pet |
| Mend Bones | petheal | 7 | 14→20 | 1 | 10→6 | — | — | — | — | 90–110 | 126–154 |
| Clinging Darkness | snare | 5 | 12→18 | 0 | 12→8 | 5 | 18→23 | — | 18s snare, 8–9/tick ×6 | 20.5s snare, 13–16/tick ×6 | 23s snare, 18–23/tick ×7 |
| Bone Shield | buff | 11 | 17→20 | 0 | 20→12 | — | 30 | — | — | — | 3 hits, up to 22 each |
| Raise Bones → **Bone Pair** | pet | 10 | 25→30 | 3 | 19.5→15 | — | — | — | — | 88 hp, 10–16/1.8s | 124 hp, 15–22/1.8s |
| Raise Bones → **Bone Knight** | pet | 10 | 25→30 | 3 | 19.5→15 | — | — | — | — | 219 hp, 15–23/1.8s | 309 hp, 22–33/1.8s |
| Siphon Plague → **Leaping Plague** | dot | 12 | 16→18 | 0 | 5 | 5 | 23.5→25 | — | — | — | 34–41/tick ×8 ≈299 |
| Siphon Plague → **Twin Plague** | dot | 12 | 16→18 | 0 | 5 | 5 | 23.5→25 | — | — | — | 27–33/tick ×8 ≈238 |
| Lifetap → **Bone Tap** | lifetap | 14 | 8→9 | 0 | — | 3.8 | — | — | — | — | 36–48 |
| Lifetap → **Twin Tap** | lifetap | 14 | 8→9 | 0 | — | 3.8 | — | — | — | — | 36–48 |

### Necromancer: rules

- **Lifetap** (Lifetap). Hits your target and heals you for part of the damage.
- **Raise Bones** (Pet). Summons a skeleton that fights for you and holds mobs on itself.
  - One pet at a time: a new summon replaces it. Pet hits can crit; INT from gear adds 3% pet damage a point.
  - Its hits count 3× for threat, so mobs turn to it.
- **Siphon Plague** (DoT). Poisons your target: it takes damage every 3s. Stacking: Recast replaces it (restarts the timer; no stacking).
  - Lasts longer on lower-level mobs, shorter on higher ones. Ticks can crit and don't break roots.
- **Dread** (Fear). Your target runs away in terror. Stacking: Recast sets it again.
  - Damage doesn't break it. Stops a mob's spell. Lasts longer on lower-level mobs.
- **Grave Shroud** (Pet tank). Lie down in a shroud of grave dust: every mob fighting you turns on your pet. They don't forget you.
  - Needs a pet out (no pet: no mana or cooldown spent).
  - Ends when the time's up, you move, you cast or attack, or the pet dies. Then they come back to you with all their old hate.
- **Mend Bones** (Pet heal). Heals your pet.
  - Needs a summoned pet out. With two skeletons it mends the more hurt one.
- **Clinging Darkness** (Snare + DoT). Slows your target's walking to 50% speed. Stacking: Recast sets it again (no stacking).
  - Also ticks like a DoT while the snare holds (its own DoT: stacks with your others).
  - Lasts longer on lower-level mobs, shorter on higher ones.
- **Bone Shield** (Soaks the next 3 hits). Bones soak the next 3 hits on you, then fall apart. Stacking: Recast refreshes it.
  - Ends after 3 hits or when the time runs out, whichever comes first. Works on spell bolts too.
- **Raise Bones → Bone Pair (lv 10 choice for Raise Bones)** (Pet). Raises two skeletons that fight for you.
  - One pet at a time: a new summon replaces it. Pet hits can crit; INT from gear adds 3% pet damage a point.
  - Its hits count 3× for threat, so mobs turn to it.
  - The second one picks up any extra mob that hits you.
- **Raise Bones → Bone Knight (lv 10 choice for Raise Bones)** (Pet). Summons a bone knight that fights for you and holds mobs on itself.
  - One pet at a time: a new summon replaces it. Pet hits can crit; INT from gear adds 3% pet damage a point.
  - Its hits count 3× for threat, so mobs turn to it.
  - Every 8s it taunts back a mob that turned on you.
- **Siphon Plague → Leaping Plague (lv 12 choice for Siphon Plague)** (DoT). Poisons your target: it takes damage every 3s. Stacking: Recast replaces it (restarts the timer; no stacking).
  - Lasts longer on lower-level mobs, shorter on higher ones. Ticks can crit and don't break roots.
  - When the mob dies, the rest jumps to the nearest mob fighting you (within 5.6 tiles).
- **Siphon Plague → Twin Plague (lv 12 choice for Siphon Plague)** (DoT). Poisons your target: it takes damage every 3s. Stacking: Stacks up to 2 times on one mob; past that a recast replaces the oldest.
  - Lasts longer on lower-level mobs, shorter on higher ones. Ticks can crit and don't break roots.
- **Lifetap → Bone Tap (lv 14 choice for Lifetap)** (Lifetap). Hits your target and heals you for part of the damage.
  - Your skeleton(s) heal for 50% of what it heals you.
- **Lifetap → Twin Tap (lv 14 choice for Lifetap)** (Lifetap). Hits your target and heals you for part of the damage.
  - A second mob within 2.5 tiles of the target takes 50%.

## Cleric

*Healer.* Healer with a hammer. Slow kills, almost never dies. Every heal also burns nearby undead. Solo: slow but safe.

| Ability | Kind | Lv | Mana | Cast | CD | Range | Dur | Lv 1 | Lv 5 | Lv 10 | Lv 15 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Smite | nuke | 1 | 0 | 0 | — | 1.1 | — | 8–11 | 18–25 | 31–42 | 44–59 |
| Minor Heal | heal | 1 | 8→18 | 1.5 | 5→2 | — | — | 21–25 | 46–56 | 77–95 | 109–133 |
| Renew | hot | 5 | 13→22 | 0 | 14→8 | — | 12 | — | 4/tick, 6 ticks ≈24 | 12–14/tick, 6 ticks ≈78 | 20–24/tick, 6 ticks ≈132 |
| Holy Light | nuke | 3 | 7→14 | 0 | 6→4 | 5 | — | — | 15–21 | 26–35 | 36–48 |
| Daze | stun | 7 | 0 | 0 | 14→9 | 1.1 | 1.8→2.6 | — | — | 11–15, stun 2.1s | 15–21, stun 2.6s |
| Turn Undead | fear | 9 | 14→19 | 0 | 20→12 | 5 | 6→7.8 | — | — | 6.3s | 7.8s |
| Greater Heal | heal | 8 | 37→53 | 2.5 | 12→8 | — | — | — | — | 144–176 | 198–242 |
| Divine Aura | buff | 11 | 20→24 | 0 | 120→90 | — | 4 | — | — | — | 4s |
| Renew → **Warding Renew** | hot | 10 | 17→22 | 0 | 11.5→8 | — | 12 | — | — | 16–19/tick, 6 ticks ≈104 | 26–32/tick, 6 ticks ≈176 |
| Renew → **Radiant Renew** | hot | 10 | 17→22 | 0 | 11.5→8 | — | 12 | — | — | 12–14/tick, 6 ticks ≈78 | 20–24/tick, 6 ticks ≈132 |
| Holy Light → **Judgment** | nuke | 12 | 13→14 | 0 | 4 | 5 | — | — | — | — | 45–60 |
| Holy Light → **Holy Nova** | cleave | 12 | 13→14 | 0 | 4 | — | — | — | — | — | 30–40 each |
| Divine Aura → **Divine Shelter** | buff | 14 | 23→24 | 0 | 47→35 | — | 4 | — | — | — | 4s |
| Divine Aura → **Divine Wrath** | buff | 14 | 23→24 | 0 | 47→35 | — | 4 | — | — | — | 4s |

### Cleric: rules

- **Smite** (Melee). Hits your target.
  - Each Smite that lands builds Grace (up to 3). Your next direct heal spends it: 20% quicker and 5% cheaper per Grace. Heals over time don't spend it.
- **Minor Heal** (Heal). Heals you (or the player you picked in a group).
  - Holy: 60% of the heal (14) burns every undead fighting within 2.5 tiles of you.
- **Renew** (Heal over time). Heals you (or the player you picked in a group) a little every 2s. Stacking: Recast restarts it (one at a time).
  - Holy: each tick burns undead fighting within 2.5 tiles for 2.
  - Heal ticks can't crit.
- **Holy Light** (Nuke). Hits your target.
  - Undead take 2× damage (living mobs take the normal amount).
- **Daze** (Stun). Hits your target and stuns it: it can't move, attack or cast. Stacking: Recast sets the stun again (no stacking).
  - A stun stops a mob's spell (interrupt).
- **Turn Undead** (Fear). Your target runs away in terror. Stacking: Recast sets it again.
  - Damage doesn't break it. Stops a mob's spell. Lasts longer on lower-level mobs.
- **Greater Heal** (Big heal). Heals you (or the player you picked in a group).
  - Holy: 60% of the heal (96) burns every undead fighting within 2.5 tiles of you.
- **Divine Aura** (Immune). Nothing can hurt you. You can't attack either (heals and buffs still work). Stacking: Recast refreshes it.
- **Renew → Warding Renew (lv 10 choice for Renew)** (Heal over time). Heals you (or the player you picked in a group) a little every 2s. Stacking: Recast restarts it (one at a time).
  - Holy: each tick burns undead fighting within 2.5 tiles for 10.
  - While it lasts, the next big hit on you (a tenth of your health or more) is blocked.
  - Heal ticks can't crit.
- **Renew → Radiant Renew (lv 10 choice for Renew)** (Heal over time). Heals you (or the player you picked in a group) a little every 2s. Stacking: Recast restarts it (one at a time).
  - Holy: each tick burns undead fighting within 2.5 tiles for 10.
  - Radiant: each tick also burns living mobs near you for 70% of that.
  - Heal ticks can't crit.
- **Holy Light → Judgment (lv 12 choice for Holy Light)** (Nuke). Hits your target.
  - The target hits 15% softer for 6s.
  - Undead take 2× damage (living mobs take the normal amount).
- **Holy Light → Holy Nova (lv 12 choice for Holy Light)** (Nuke). Hits every mob around you and heals you for each mob hit. Area: Every mob within 2.3 tiles of you.
  - Undead take 2× damage.
  - Each mob rolls its own resist.
- **Divine Aura → Divine Shelter (lv 14 choice for Divine Aura)** (Immune). Nothing can hurt you. You can't attack either (heals and buffs still work). Stacking: Recast refreshes it.
  - You also heal 26 every 2s while it lasts.
- **Divine Aura → Divine Wrath (lv 14 choice for Divine Aura)** (Immune). Nothing can hurt you. You can't attack either (heals and buffs still work). Stacking: Recast refreshes it.
  - When it ends, holy light hits every mob within 2.5 tiles for 36 (1.5× on undead).

## Enchanter

*CC.* Crowd control. Puts extra mobs to sleep, slows the one you fight, and lets a floating sword or a charmed mob do the hitting. Solo: fine if you keep control.

| Ability | Kind | Lv | Mana | Cast | CD | Range | Dur | Lv 1 | Lv 5 | Lv 10 | Lv 15 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Mind Lash | nuke | 1 | 5→11 | 0 | — | 5 | — | 7–9 | 14–20 | 24–33 | 34–46 |
| Mind Rot | dot | 7 | 10→14 | 0 | 8→5 | 5 | 12→16 | — | — | 23–28/tick ×4 ≈102 | 32–40/tick ×5 ≈180 |
| Mesmerize | mez | 1 | 8→19 | 0 | 6→4 | 5 | 18→22.2 | 18s | 19.2s | 20.7s | 22.2s |
| Animate Blade | pet | 2 | 15→34 | 2 | 20→10 | — | — | — | 46 hp, 8–13/1.5s | 76 hp, 14–22/1.5s | 106 hp, 20–31/1.5s |
| Slow Mind | snare | 5 | 10→17 | 0 | 14→8 | 5 | 20→30 | — | 20s snare | 25s snare | 30s snare |
| Charm | charm | 8 | 26→36 | 1 | 40→25 | 3.8 | 24→34.5 | — | — | 27s | 34.5s |
| Color Flash | cleave | 9 | 22→29 | 0 | 30→20 | — | — | — | — | stun 3.1s | stun 3.6s |
| Phantasm | decoy | 11 | 24→29 | 0 | 45→30 | — | 5→5.8 | — | — | — | 5.8s |
| Mesmerize → **Deep Sleep** | mez | 10 | 15→19 | 0 | 4.2→4 | 5 | 41.4→44.4 | — | — | 41.4s | 44.4s |
| Mesmerize → **Mass Mez** | mez | 10 | 15→19 | 0 | 4.2→4 | 5 | 13.8→14.8 | — | — | 13.8s | 14.8s |
| Charm → **Lasting Charm** | charm | 12 | 32→36 | 1 | 34→25 | 3.8 | 50→57.5 | — | — | — | 57.5s |
| Charm → **Thrall** | charm | 12 | 32→36 | 1 | 34→25 | 3.8 | 30→34.5 | — | — | — | 34.5s |
| Slow Mind → **Deep Slow** | snare | 14 | 16→17 | 0 | 9.5→8 | 5 | 29→30 | — | — | — | 30s snare |
| Slow Mind → **Mind Drain** | snare | 14 | 16→17 | 0 | 9.5→8 | 5 | 29→30 | — | — | — | 30s snare |

### Enchanter: rules

- **Mind Lash** (Nuke). Hits your target.
  - Each hit slows the enemy's attacks by 9% for 6s (not on top of a stronger slow).
  - Your summon steals speed from what you slow: it attacks up to 70% faster against a slowed enemy, and keeps it for 4s after.
- **Mind Rot** (DoT). Poisons your target: it takes damage every 3s. Stacking: Recast replaces it (restarts the timer; no stacking).
  - Lasts longer on lower-level mobs, shorter on higher ones. Ticks can crit and don't break roots.
- **Mesmerize** (Sleep). Puts your target to sleep. Stacking: Recast sets it again.
  - Any hit wakes it.
  - Not on bosses. Stops a mob's spell.
  - Settings → Mez: "Nearest add" sends it to the closest extra mob coming at you instead.
- **Animate Blade** (Pet). Summons a floating sword that fights for you and holds mobs on itself.
  - One pet at a time: a new summon replaces it. Pet hits can crit; INT from gear adds 3% pet damage a point.
  - Its hits count 3× for threat, so mobs turn to it.
- **Slow Mind** (Slow). Slows your target's walking to 50% speed. It also attacks and casts slower. Stacking: Recast sets it again (no stacking).
  - Also slows its spellcasting by as much.
  - Lasts longer on lower-level mobs, shorter on higher ones.
- **Charm** (Charm). Turns an ordinary mob into your pet for a while. When it breaks free it comes for YOU.
  - Only ordinary mobs your level or lower (not named or bosses). It hits 30% harder for you than it did.
- **Color Flash** (Area stun). Stuns every mob around you (it can wake and pull mobs that weren't fighting). Area: Every mob within 1.9 tiles of you.
  - Each mob rolls its own resist.
- **Phantasm** (Decoy). A see-through copy of you appears. Mobs within 6.9 tiles attack it instead.
- **Mesmerize → Deep Sleep (lv 10 choice for Mesmerize)** (Sleep). Puts your target to sleep. Stacking: Recast sets it again.
  - Deep Sleep: the first hit only stirs it; the second wakes it.
  - Not on bosses. Stops a mob's spell.
  - Settings → Mez: "Nearest add" sends it to the closest extra mob coming at you instead.
- **Mesmerize → Mass Mez (lv 10 choice for Mesmerize)** (Sleep). Puts your target to sleep. Stacking: Recast sets it again. Area: The first mob and up to 2 more within 2.5 tiles of it.
  - Any hit wakes it.
  - Not on bosses. Stops a mob's spell.
  - Settings → Mez: "Nearest add" sends it to the closest extra mob coming at you instead.
- **Charm → Lasting Charm (lv 12 choice for Charm)** (Charm). Turns an ordinary mob into your pet for a while. When it breaks free it comes for YOU.
  - Only ordinary mobs your level or lower (not named or bosses). It hits 30% harder for you than it did.
- **Charm → Thrall (lv 12 choice for Charm)** (Charm). Turns an ordinary mob into your pet for a while. When it breaks free it comes for YOU.
  - Only ordinary mobs your level or lower (not named or bosses). It hits 30% harder for you than it did.
  - Thrall: when it ends the mob sleeps 6s, then walks home instead of attacking you.
- **Slow Mind → Deep Slow (lv 14 choice for Slow Mind)** (Slow). Slows your target's walking to 50% speed. It also attacks and casts slower. Stacking: Recast sets it again (no stacking).
  - Also slows its spellcasting by as much.
  - Slowed mobs take 1.25× from Mind Rot.
  - Lasts longer on lower-level mobs, shorter on higher ones.
- **Slow Mind → Mind Drain (lv 14 choice for Slow Mind)** (Slow). Slows your target's walking to 50% speed. It also attacks and casts slower. Stacking: Recast sets it again (no stacking).
  - Also slows its spellcasting by as much.
  - You get 2% of your mana back every second while it lasts.
  - Lasts longer on lower-level mobs, shorter on higher ones.

## Paladin

*Tank.* Holy tank. Heals, stuns, and lays holy ground that heals you and burns the undead. Very strong in the crypt. Solo: steady.

| Ability | Kind | Lv | Mana | Cast | CD | Range | Dur | Lv 1 | Lv 5 | Lv 10 | Lv 15 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Strike | nuke | 1 | 0 | 0 | — | 1.1 | — | 9–12 | 20–26 | 33–44 | 46–62 |
| Lay on Hands | heal | 5 | 0 | 0 | 180→120 | — | — | — | full | full | full |
| Holy Bash | stun | 3 | 0 | 0 | 12→8 | 1.1 | 2→3.2 | — | 8–10, stun 2.2s | 12–16, stun 2.7s | 16–22, stun 3.2s |
| Mend | heal | 1 | 8→19 | 2 | 7→4 | — | — | 18–22 | 40–48 | 67–81 | 94–114 |
| Smite Undead | nuke | 8 | 17→24 | 0 | 12→8 | 5 | — | — | — | 32–44 | 45–61 |
| Taunt | taunt | 11 | 0 | 0 | 8→6 | 2.5 | — | — | — | — | — |
| Consecrate | ground | 7 | 22→34 | 0 | 30→20 | — | 15 | — | — | 6–7/tick ×15 ≈99 (undead) + heal 7/tick | 11–14/tick ×15 ≈189 (undead) + heal 13/tick |
| Divine Strike | cleave | 9 | 11→14 | 0 | 10→6 | — | — | — | — | 30–40 each | 42–56 each |
| Consecrate → **Sanctuary** | ground | 10 | 27→34 | 0 | 27→20 | — | 15 | — | — | 6–7/tick ×15 ≈99 + heal 11/tick | 11–14/tick ×15 ≈189 + heal 20/tick |
| Consecrate → **Wide Consecrate** | ground | 10 | 27→34 | 0 | 27→20 | — | 15 | — | — | 6–7/tick ×15 ≈95 + heal 5/tick | 11–13/tick ×15 ≈177 + heal 10/tick |
| Taunt → **Challenge** | taunt | 12 | 0 | 0 | 7.8→6 | 2.5 | — | — | — | — | — |
| Taunt → **Rebuke** | taunt | 12 | 0 | 0 | 7.8→6 | 2.5 | — | — | — | — | — |
| Divine Strike → **Crusader Strike** | cleave | 14 | 14 | 0 | 7.5→6 | — | — | — | — | — | 80–109 |
| Divine Strike → **Divine Storm** | cleave | 14 | 14 | 0 | 7.5→6 | — | — | — | — | — | 50–68 each |

### Paladin: rules

- **Strike** (Melee). Hits your target.
  - Two Strikes that land ready a guard: the next hit you take is 30% weaker.
- **Lay on Hands** (Full heal). Heals you (or the player you picked in a group) to full health.
  - Can't crit.
- **Holy Bash** (Stun). Hits your target and stuns it: it can't move, attack or cast. Stacking: Recast sets the stun again (no stacking).
  - A stun stops a mob's spell (interrupt).
- **Mend** (Heal). Heals you (or the player you picked in a group).
- **Smite Undead** (Holy nuke). Hits your target.
  - Undead take 2× damage (living mobs take the normal amount).
- **Taunt** (Taunt). Your target turns to attack you.
  - Never misses.
- **Consecrate** (Holy ground). A circle on the ground at your feet. Stacking: One circle at a time: a new one replaces the old. Area: Every mob fighting you in a 1.6 tiles radius circle.
  - Mobs that aren't fighting you are never pulled by it.
- **Divine Strike** (Area). Hits every mob around you. Area: Every mob within 1.5 tiles of you (plus its reach).
  - Undead take 1.6× damage.
  - Each mob rolls its own resist.
- **Consecrate → Sanctuary (lv 10 choice for Consecrate)** (Holy ground). A circle on the ground at your feet. Stacking: One circle at a time: a new one replaces the old. Area: Every mob fighting you in a 1.1 tiles radius circle.
  - You take 20% less damage inside it.
  - Mobs that aren't fighting you are never pulled by it.
- **Consecrate → Wide Consecrate (lv 10 choice for Consecrate)** (Holy ground). A circle on the ground at your feet. Stacking: One circle at a time: a new one replaces the old. Area: Every mob fighting you in a 2.4 tiles radius circle.
  - Mobs that aren't fighting you are never pulled by it.
- **Taunt → Challenge (lv 12 choice for Taunt)** (Taunt). Your target turns to attack you. Area: Every mob fighting within 2.5 tiles of you.
  - Never misses.
- **Taunt → Rebuke (lv 12 choice for Taunt)** (Taunt). Your target turns to attack you.
  - It hits 25% softer for 8s.
  - Never misses.
  - Doesn't cost you a swing (no 1.5s global wait).
- **Divine Strike → Crusader Strike (lv 14 choice for Divine Strike)** (Area). One heavy hit on the target next to you.
  - Needs your target next to you.
  - Heals you 30% of the damage dealt.
  - Undead take 1.6× damage.
  - Each mob rolls its own resist.
- **Divine Strike → Divine Storm (lv 14 choice for Divine Strike)** (Area). Hits every mob around you. Area: Every mob within 2.3 tiles of you (plus its reach).
  - Undead take 1.6× damage.
  - Each mob rolls its own resist.

## Shadow Knight

*Tank.* Dark tank. Lifetaps, a small skeleton, fear, a Blood Draw that heals more the more mobs are on him, and a Harm Touch paid for in blood. Likes two mobs at once: Dark Cleave heals per mob. Solo: good.

| Ability | Kind | Lv | Mana | Cast | CD | Range | Dur | Lv 1 | Lv 5 | Lv 10 | Lv 15 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Strike | nuke | 1 | 0 | 0 | — | 1.1 | — | 8–11 | 18–24 | 30–40 | 42–56 |
| Siphon | lifetap | 1 | 6→15 | 0 | 6→4 | 3.8 | — | 6–8 | 13–17 | 21–29 | 30–40 |
| Disease Cloud | dot | 3 | 7→15 | 0 | 10→6 | 5 | 18→24 | — | 9–11/tick ×6 ≈60 | 15–19/tick ×7 ≈119 | 22–26/tick ×8 ≈192 |
| Terror | fear | 7 | 11→17 | 0 | 20→12 | 5 | 4→5.6 | — | — | 4.6s | 5.6s |
| Raise Minion | pet | 5 | 20→35 | 3 | 30→15 | — | — | — | 58 hp, 6–8/1.8s | 98 hp, 10–14/1.8s | 138 hp, 14–20/1.8s |
| Dark Cleave | cleave | 8 | 10→15 | 0 | 10→6 | — | — | — | — | 26–35 each | 36–48 each |
| Blood Draw | cleave | 9 | 41→55 | 0 | 90→60 | — | — | — | — | 21–29 each, heal 30%–60% | 30–40 each, heal 30%–60% |
| Harm Touch | nuke | 11 | 0 | 0 | 90→60 | 1.9 | — | — | — | — | 213–288 |
| Dark Cleave → **Reaping Cleave** | cleave | 10 | 12→15 | 0 | 9→6 | — | — | — | — | 26–35 each | 36–48 each |
| Dark Cleave → **Rending Blow** | cleave | 10 | 12→15 | 0 | 9→6 | — | — | — | — | 46–62 | 64–87 |
| Disease Cloud → **Plague Cloud** | dot | 12 | 13→15 | 0 | 6.4→6 | 5 | 22.5→24 | — | — | — | 22–26/tick ×8 ≈192 |
| Disease Cloud → **Withering Cloud** | dot | 12 | 13→15 | 0 | 6.4→6 | 5 | 22.5→24 | — | — | — | 23–28/tick ×8 ≈206 |
| Raise Minion → **Ghoul** | pet | 14 | 33→35 | 3 | 16.5→15 | — | — | — | — | — | 225 hp, 18–27/1.8s |
| Raise Minion → **Wraith** | pet | 14 | 33→35 | 3 | 16.5→15 | — | — | — | — | — | 86 hp, 20–31/1.8s |

### Shadow Knight: rules

- **Strike** (Melee). Hits your target.
  - Three Strikes that land ready your blood: the next Siphon heals 50% more.
- **Siphon** (Lifetap). Hits your target and heals you for part of the damage.
- **Disease Cloud** (DoT). Poisons your target: it takes damage every 3s. Stacking: Recast replaces it (restarts the timer; no stacking).
  - Lasts longer on lower-level mobs, shorter on higher ones. Ticks can crit and don't break roots.
- **Terror** (Fear). Your target runs away in terror. Stacking: Recast sets it again.
  - Damage doesn't break it. Stops a mob's spell. Lasts longer on lower-level mobs.
- **Raise Minion** (Pet). Summons a minion that fights for you and holds mobs on itself.
  - One pet at a time: a new summon replaces it. Pet hits can crit; INT from gear adds 3% pet damage a point.
  - Its hits count 3× for threat, so mobs turn to it.
- **Dark Cleave** (Area lifetap). Hits every mob around you and heals you for each mob hit. Area: Every mob within 1.5 tiles of you (plus its reach).
  - Each mob rolls its own resist.
- **Blood Draw** (Area drain heal). Hits every mob around you and heals you a share of your health, more with more mobs. Area: Every mob within 1.8 tiles of you.
  - Resisted mobs still count toward the heal.
  - Each mob rolls its own resist.
- **Harm Touch** (Big hit). Hits your target.
  - Costs 20% of your max health (52 now). Needs more health than that to use.
- **Dark Cleave → Reaping Cleave (lv 10 choice for Dark Cleave)** (Area lifetap). Hits every mob around you and heals you for each mob hit. Area: Every mob within 1.5 tiles of you (plus its reach).
  - Needs two or more mobs next to you.
  - Each mob rolls its own resist.
- **Dark Cleave → Rending Blow (lv 10 choice for Dark Cleave)** (Lifetap strike). One heavy hit on the target next to you and heals you.
  - Needs your target next to you.
  - Each mob rolls its own resist.
- **Disease Cloud → Plague Cloud (lv 12 choice for Disease Cloud)** (DoT). Poisons your target: it takes damage every 3s. Stacking: Recast replaces it (restarts the timer; no stacking).
  - Lasts longer on lower-level mobs, shorter on higher ones. Ticks can crit and don't break roots.
  - Also lands on up to 3 mobs within 2.5 tiles of the target, at 70%.
- **Disease Cloud → Withering Cloud (lv 12 choice for Disease Cloud)** (DoT). Poisons your target: it takes damage every 3s. Stacking: Recast replaces it (restarts the timer; no stacking).
  - Lasts longer on lower-level mobs, shorter on higher ones. Ticks can crit and don't break roots.
  - The mob hits 15% softer while it lasts.
  - Your Siphon heals 1.5× off a mob with it.
- **Raise Minion → Ghoul (lv 14 choice for Raise Minion)** (Pet). Summons a ghoul that fights for you and holds mobs on itself.
  - One pet at a time: a new summon replaces it. Pet hits can crit; INT from gear adds 3% pet damage a point.
  - Its hits count 3× for threat, so mobs turn to it.
  - Every 8s it taunts back a mob that turned on you.
- **Raise Minion → Wraith (lv 14 choice for Raise Minion)** (Pet). Summons a wraith that fights for you and holds mobs on itself.
  - One pet at a time: a new summon replaces it. Pet hits can crit; INT from gear adds 3% pet damage a point.
  - Its hits count 3× for threat, so mobs turn to it.
  - Its hits heal you for 60% of their damage.

## Wizard

*Caster.* Glass cannon. Frost Bolt chills, Freeze holds, Shatter hits huge. Blink to get around, Flame Wall to burn what chases you. Solo: strong on one mob, weak on two.

| Ability | Kind | Lv | Mana | Cast | CD | Range | Dur | Lv 1 | Lv 5 | Lv 10 | Lv 15 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Frost Bolt | nuke | 1 | 5→13 | 0 | — | 5 | — | 8–11 | 17–23 | 29–39 | 40–54 |
| Blink | blink | 5 | 7→12 | 0 | 12→6 | — | — | — | — | — | — |
| Freeze | root | 1 | 7→17 | 0 | 14→8 | 5 | 8→13.6 | 8s hold | 9.6s hold | 11.6s hold | 13.6s hold |
| Shatter | nuke | 3 | 8→17 | 0 | 10→6 | 5 | — | — | 60–82 | 99–133 | 137–185 |
| Fireball | nuke | 8 | 27→38 | 2 | 8→5 | 5 | — | — | — | 73–99 | 102–137 |
| Frost Nova | cleave | 7 | 22→34 | 0 | 20→12 | — | — | — | — | 26–35 each, root 3.6s | 36–48 each, root 4.6s |
| Mana Shield | buff | 9 | 18→24 | 0 | 24→15 | — | 12→15.6 | — | — | 12.6s | 15.6s |
| Flame Wall | ground | 11 | 36→43 | 0 | 24→16 | 5 | 8 | — | — | — | 12–14/tick ×8 ≈104 |
| Shatter → **Deep Shatter** | nuke | 10 | 13→17 | 0 | 7.2→6 | 5 | — | — | — | 169–229 | 235–318 |
| Shatter → **Shatter Burst** | nuke | 10 | 13→17 | 0 | 7.2→6 | 5 | — | — | — | 125–169 | 174–235 |
| Frost Nova → **Deep Freeze** | cleave | 12 | 29→34 | 0 | 16→12 | — | — | — | — | — | 36–48 each, root 9.2s |
| Frost Nova → **Nova Blast** | cleave | 12 | 29→34 | 0 | 16→12 | — | — | — | — | — | 54–72 each, root 2.3s |
| Fireball → **Pyroblast** | nuke | 14 | 64→67 | 2.3 | 6.2→5 | 5 | — | — | — | — | 235–318 |
| Fireball → **Living Bomb** | nuke | 14 | 37→38 | 1 | 6.2→5 | 5 | — | — | — | — | 72–98 |

### Wizard: rules

- **Frost Bolt** (Nuke + chill). Hits your target.
  - Chill: each hit slows the mob 12% more (up to 4 stacks, 48%), fading 8s after your last one.
- **Blink** (Teleport). Teleport a short way the way you're moving or facing.
- **Freeze** (Root). Holds your target in place: it can't walk, but it can still swing and cast. Stacking: Recast sets it again.
  - Each direct hit on it has a 1 in 4 chance to break it. DoT ticks never do.
  - Also stops a mob's spell if it lands mid-cast (interrupt); a resisted one doesn't.
- **Shatter** (Combo nuke). A big hit that is made for a frozen (rooted) target.
  - A frozen (rooted) target takes the full hit and the freeze breaks.
- **Fireball** (Big nuke). Hits your target.
- **Frost Nova** (Area freeze). Hits every mob around you and freezes them in place. Area: Every mob within 2.1 tiles of you.
  - Each mob rolls its own resist.
- **Mana Shield** (Absorb). Hits take your mana first: each mana point soaks 2.5 damage. It collapses when your mana runs out. Stacking: Recast refreshes it.
- **Flame Wall** (Fire on the ground). Fire burns the ground around your target; mobs fighting you that stand in it burn. Stacking: One circle at a time: a new one replaces the old. Area: Every mob fighting you in a 1.6 tiles radius circle.
  - Mobs that aren't fighting you are never pulled by it.
- **Shatter → Deep Shatter (lv 10 choice for Shatter)** (Combo nuke). A big hit that is made for a frozen (rooted) target.
  - A frozen (rooted) target takes the full hit and the freeze breaks.
- **Shatter → Shatter Burst (lv 10 choice for Shatter)** (Combo nuke). A big hit that is made for a frozen (rooted) target.
  - A frozen (rooted) target takes the full hit and the freeze breaks.
  - Splashes 50% (62–85) onto every mob within 1.9 tiles of the target and chills them.
- **Frost Nova → Deep Freeze (lv 12 choice for Frost Nova)** (Area freeze). Hits every mob around you and freezes them in place. Area: Every mob within 2.1 tiles of you.
  - Each mob rolls its own resist.
- **Frost Nova → Nova Blast (lv 12 choice for Frost Nova)** (Area freeze). Hits every mob around you and freezes them in place. Area: Every mob within 2.1 tiles of you.
  - Knocks mobs back 1.3 tiles (not bosses).
  - Each mob rolls its own resist.
- **Fireball → Pyroblast (lv 14 choice for Fireball)** (Big nuke). Hits your target.
- **Fireball → Living Bomb (lv 14 choice for Fireball)** (Burn, then explode). Hits your target.
  - Then burns 15 every 3s for 9s (3 ticks, 44), then explodes for 50 on every mob within 2.3 tiles (early if the mob dies).

## Magician

*Pet.* Summoner. Pick an elemental for the fight (Earth tanks, Fire burns), then blow it up with Detonate and call the next. Solo: strong, like the Necro.

| Ability | Kind | Lv | Mana | Cast | CD | Range | Dur | Lv 1 | Lv 5 | Lv 10 | Lv 15 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Elemental Lash | nuke | 1 | 5→13 | 0 | — | 2.5 | — | 6–8 | 13–17 | 21–29 | 30–40 |
| Summon Earth | pet | 1 | 15→36 | 3 | 8→5 | — | — | 49 hp, 3–5/2s | 109 hp, 7–11/2s | 184 hp, 12–19/2s | 259 hp, 18–26/2s |
| Summon Fire | pet | 3 | 18→36 | 3 | 8→5 | — | — | — | 58 hp, 11–17/1.6s | 98 hp, 19–29/1.6s | 138 hp, 27–41/1.6s |
| Mend Elemental | petheal | 5 | 13→22 | 1 | 8→5 | — | — | — | 46–56 | 77–95 | 109–133 |
| Burnout | petbuff | 7 | 13→19 | 0 | 30→20 | — | 20 | — | — | 20s | 20s |
| Detonate | detonate | 9 | 18→24 | 0 | 20→12 | — | — | — | — | earth 43–57 / fire 111–150 | earth 60–81 / fire 155–209 |
| Flame Shield | buff | 8 | 20→29 | 1 | 10 | — | until death | — | — | 3–4 per hit | 7–8 per hit |
| Elemental Link | buff | 11 | 20→24 | 0 | 45→30 | — | 10 | — | — | — | 10s |
| Detonate → **Volatile** | detonate | 10 | 19→24 | 0 | 19.2→12 | — | — | — | — | earth 72–97 / fire 187–253 | earth 101–136 / fire 261–354 |
| Detonate → **Rebirth** | detonate | 10 | 19→24 | 0 | 19.2→12 | — | — | — | — | earth 38–52 / fire 99–135 | earth 54–72 / fire 139–188 |
| Burnout → **Overdrive** | petbuff | 12 | 17→19 | 0 | 25→20 | — | 10 | — | — | — | 10s |
| Burnout → **Wildfire** | petbuff | 12 | 17→19 | 0 | 25→20 | — | 20 | — | — | — | 20s |
| Flame Shield → **Inferno Shield** | buff | 14 | 28→29 | 1 | 10 | — | until death | — | — | — | 10–13 per hit |
| Flame Shield → **Shared Flames** | buff | 14 | 28→29 | 1 | 10 | — | until death | — | — | — | 9–11 per hit |

### Magician: rules

- **Elemental Lash** (Short-range hit, heals pet). Hits your target.
- **Summon Earth** (Pet: tank, stone fist). Summons an earth elemental that fights for you and holds mobs on itself.
  - One pet at a time: a new summon replaces it. Pet hits can crit; INT from gear adds 3% pet damage a point.
  - Its hits count 5× for threat, so mobs turn to it.
  - Stone Fist: when its mob starts a spell, it stuns it 0.5s (every 10s).
- **Summon Fire** (Pet: damage). Summons a fire elemental that fights for you and holds mobs on itself.
  - One pet at a time: a new summon replaces it. Pet hits can crit; INT from gear adds 3% pet damage a point.
  - Its hits count 2× for threat, so mobs turn to it.
  - Each hit sets the mob burning: 5 a tick, 2 ticks over 6s (refreshed by each hit).
- **Mend Elemental** (Pet heal). Heals your pet.
  - Needs a summoned pet out.
- **Burnout** (Pet attacks faster). Your pet attacks 30% faster.
  - Needs a pet out.
- **Detonate** (Pet explodes). Your pet explodes, hitting every mob near it. The pet is gone. Area: Every mob within 1.9 tiles of the pet.
  - Needs a pet out.
- **Flame Shield** (Damage shield). Every mob that hits you in melee takes damage back. Stacking: Recast refreshes it.
  - Lasts until you die.
- **Elemental Link** (Pet takes half of melee hits). Your pet takes half of every melee hit on you (needs a pet out). Stacking: Recast refreshes it.
- **Detonate → Volatile (lv 10 choice for Detonate)** (Pet explodes). Your pet explodes, hitting every mob near it. The pet is gone. Area: Every mob within 2.6 tiles of the pet.
  - Needs a pet out.
- **Detonate → Rebirth (lv 10 choice for Detonate)** (Pet explodes). Your pet explodes, hitting every mob near it. The pet is gone. Area: Every mob within 1.9 tiles of the pet.
  - Rebirth: the elemental re-forms at once, and mobs it hit turn back on it.
  - Needs a pet out.
- **Burnout → Overdrive (lv 12 choice for Burnout)** (Pet attacks faster). Your pet attacks 80% faster.
  - Your pet loses 2% of its health every second while it lasts.
  - Needs a pet out.
- **Burnout → Wildfire (lv 12 choice for Burnout)** (Pet attacks faster). Your pet attacks 30% faster.
  - Your pet's hits splash 40% onto mobs within 1.3 tiles of its target.
  - Needs a pet out.
- **Flame Shield → Inferno Shield (lv 14 choice for Flame Shield)** (Damage shield). Every mob that hits you in melee takes damage back. Stacking: Recast refreshes it.
  - Lasts until you die.
- **Flame Shield → Shared Flames (lv 14 choice for Flame Shield)** (Damage shield). Every mob that hits you in melee takes damage back. Stacking: Recast refreshes it.
  - Goes on your pet (on you when no pet is out).
  - Lasts until you die.

## Ranger

*Hybrid.* Archer who never stops moving. Shoots while walking, lays traps, and drags mobs through them. Solo: good if you keep moving.

| Ability | Kind | Lv | Mana | Cast | CD | Range | Dur | Lv 1 | Lv 5 | Lv 10 | Lv 15 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Shoot | nuke | 1 | 0 | 0 | — | 5 | — | 8–11 | 18–24 | 30–40 | 42–56 |
| Hunter's Mark | mark | 3 | 5→10 | 0 | 6→4 | 5 | — | — | +20% | +20% | +20% |
| Ensnaring Shot | snare | 1 | 5→12 | 0 | 14→8 | 5 | 14→25.2 | 4–5 + 14s snare | 8–10 + 17.2s snare | 13–17 + 21.2s snare | 18–24 + 25.2s snare |
| Spike Trap | trap | 8 | 10→14 | 0 | 8→5 | — | — | — | — | 25–31 + bleed ≈23 | 52–64 + bleed ≈51 |
| Disengage | blink | 7 | 0 | 0 | 12→8 | — | — | — | — | — | — |
| Salve | heal | 5 | 11→19 | 1.5 | 8→5 | — | — | — | 41–51 | 68–84 | 95–117 |
| Volley | ground | 9 | 18→24 | 0 | 20→12 | 5 | 4 | — | — | 5–6/tick ×4 ≈22 | 12–15/tick ×4 ≈54 |
| Rapid Fire | buff | 11 | 0 | 0 | 40→25 | — | 6 | — | — | — | 6s |
| Spike Trap → **Barbed Trap** | trap | 10 | 11→14 | 0 | 7.4→5 | — | — | — | — | 32–39 + bleed ≈62 | 65–80 + bleed ≈137 |
| Spike Trap → **Blast Trap** | trap | 10 | 11→14 | 0 | 7.4→5 | — | — | — | — | 25–31 + bleed ≈23 | 52–64 + bleed ≈51 |
| Volley → **Rain of Arrows** | ground | 12 | 21→24 | 0 | 17.6→12 | 5 | 6 | — | — | — | 10–12/tick ×6 ≈66 |
| Volley → **Pinning Volley** | ground | 12 | 21→24 | 0 | 17.6→12 | 5 | 4 | — | — | — | 13–16/tick ×4 ≈58 |
| Disengage → **Recoil Shot** | blink | 14 | 0 | 0 | 9.2→8 | — | — | — | — | — | — |
| Disengage → **Double Hop** | blink | 14 | 0 | 0 | 9.2→8 | — | — | — | — | — | — |

### Ranger: rules

- **Shoot** (Ranged, on the move). Hits your target.
  - Shoot hits harder the farther you stand: nothing extra up close, up to 30% at full range.
  - Shoot while walking. With no bow you throw a rock: same damage.
- **Hunter's Mark** (+20% damage on it). Marks your target: your hits (and your pet's) on it do 20% more until it dies or walks home.
- **Ensnaring Shot** (Snare). Slows your target's walking to 50% speed. Stacking: Recast sets it again (no stacking).
  - A bow shot (with no bow, a thrown rock: same numbers).
  - Lasts longer on lower-level mobs, shorter on higher ones.
- **Spike Trap** (Ground trap). Set a trap at your feet. The first mob to step in takes a big hit and bleeds. Stacking: Two traps at most (a third replaces the oldest). Each waits 60s.
- **Disengage** (Hop back). Hop backward, away from what's fighting you.
- **Salve** (Heal). Heals you (or the player you picked in a group).
- **Volley** (Area over time). Rains down on the area around your target. Stacking: One circle at a time: a new one replaces the old. Area: Every mob fighting you in a 1.4 tiles radius circle.
  - With no bow: a handful of thrown rocks, same numbers.
  - Mobs that aren't fighting you are never pulled by it.
- **Rapid Fire** (Shoot 2x faster). Shoot fires 2× as fast. Stacking: Recast refreshes it.
- **Spike Trap → Barbed Trap (lv 10 choice for Spike Trap)** (Ground trap). Set a trap at your feet. The first mob to step in takes a big hit and bleeds. Stacking: Two traps at most (a third replaces the oldest). Each waits 60s.
- **Spike Trap → Blast Trap (lv 10 choice for Spike Trap)** (Ground trap). Set a trap at your feet. The first mob to step in takes a big hit and bleeds. Stacking: Two traps at most (a third replaces the oldest). Each waits 60s. Area: Every mob within 1.9 tiles of the trap, knocked back 1.5 tiles.
- **Volley → Rain of Arrows (lv 12 choice for Volley)** (Area over time). Rains down on the area around your target. Stacking: One circle at a time: a new one replaces the old. Area: Every mob fighting you in a 2 tiles radius circle.
  - With no bow: a handful of thrown rocks, same numbers.
  - Mobs that aren't fighting you are never pulled by it.
- **Volley → Pinning Volley (lv 12 choice for Volley)** (Area over time). Rains down on the area around your target. Stacking: One circle at a time: a new one replaces the old. Area: Every mob fighting you in a 1.4 tiles radius circle.
  - Every mob it hits is rooted 3s, once.
  - With no bow: a handful of thrown rocks, same numbers.
  - Mobs that aren't fighting you are never pulled by it.
- **Disengage → Recoil Shot (lv 14 choice for Disengage)** (Hop back). Hop backward, away from what's fighting you.
  - Recoil Shot: a free Shoot at what you hopped from, snaring it 5s.
- **Disengage → Double Hop (lv 14 choice for Disengage)** (Hop back). Hop backward, away from what's fighting you.
  - Two hops stored.

## Monk

*Melee.* Fast fists, no armor. Pull a group, then Feign Death: everything walks home except your target. Solo: good, one mob at a time.

| Ability | Kind | Lv | Mana | Cast | CD | Range | Dur | Lv 1 | Lv 5 | Lv 10 | Lv 15 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Palm Strike | nuke | 1 | 0 | 0 | — | 1.1 | — | 10–14 | 20–27 | 33–44 | 45–61 |
| Mend | heal | 5 | 0 | 0 | 40→25 | — | — | — | 48–58 | 79–97 | 111–135 |
| Flying Kick | nuke | 1 | 0 | 0 | 12→8 | 3.8 | — | 7–10 | 16–21 | 26–36 | 37–50 |
| Feign Death | feign | 8 | 0 | 0 | 20→12 | — | — | — | — | — | — |
| Leg Sweep | stun | 9 | 0 | 0 | 10→6 | 1.1 | 2→2.6 | — | — | 11–15, stun 2.1s | 16–21, stun 2.6s |
| Flurry | nuke | 3 | 0 | 0 | 14→9 | 1.1 | — | — | 8–11 ×5 | 13–18 ×5 | 18–25 ×5 |
| Deflect | buff | 11 | 0 | 0 | 40→28 | — | 3→3.4 | — | — | — | 3.4s |
| Dragon Strike | nuke | 7 | 0 | 0 | 16→10 | 1.1 | — | — | — | 69–93 | 95–129 |
| Feign Death → **Perfect Split** | feign | 10 | 0 | 0 | 18.8→12 | — | — | — | — | — | — |
| Feign Death → **Still Water** | feign | 10 | 0 | 0 | 18.8→12 | — | — | — | — | — | — |
| Flurry → **Hundred Fists** | nuke | 12 | 0 | 0 | 9.5→9 | 1.1 | — | — | — | — | 15–21 ×7 |
| Flurry → **Whirling Flurry** | nuke | 12 | 0 | 0 | 9.5→9 | 1.1 | — | — | — | — | 18–25 ×6 |
| Flying Kick → **Tiger Leap** | nuke | 14 | 0 | 0 | 8 | 3.8 | — | — | — | — | 40–54 |
| Flying Kick → **Crane Kick** | nuke | 14 | 0 | 0 | 8 | 3.8 | — | — | — | — | 18–25 ×2 |

### Monk: rules

- **Palm Strike** (Melee). Hits your target.
  - Each hit that lands takes 1s off Flurry's cooldown.
  - Your next skill is quicker: you wait 1.05s after it instead of 1.5s. That skill doesn't set it up again.
- **Mend** (Instant heal). Heals you (or the player you picked in a group).
- **Flying Kick** (Leap + kick). Leap to your target and kick it.
  - Your next skill is quicker: you wait 1.05s after it instead of 1.5s. That skill doesn't set it up again.
  - You leap next to the target first (stops at walls).
- **Feign Death** (Split the pull). Drop to the ground: every mob fighting you walks home except your target. Alone with one mob: it drops that one too.
  - Mobs sent home stay calm for 10s.
  - Moving gets you up.
- **Leg Sweep** (Stun). Hits your target and stuns it: it can't move, attack or cast. Stacking: Recast sets the stun again (no stacking).
  - A stun stops a mob's spell (interrupt).
- **Flurry** (Five punches). Several quick hits on your target, each with its own roll and crit.
  - Each hit lands on its own frame of the move.
- **Deflect** (Dodge melee hits). Every melee hit on you misses. Stacking: Recast refreshes it.
- **Dragon Strike** (Big hit + knockback). Hits your target.
  - Knocks the mob back 1.4 tiles (not bosses).
- **Feign Death → Perfect Split (lv 10 choice for Feign Death)** (Split the pull). Drop to the ground: every mob fighting you walks home except your target. Alone with one mob: it drops that one too.
  - Mobs sent home stay calm for 10s.
  - When you stand up, the mob you kept is stunned 2s.
  - Moving gets you up.
- **Feign Death → Still Water (lv 10 choice for Feign Death)** (Split the pull). Drop to the ground: every mob fighting you walks home except your target. Alone with one mob: it drops that one too.
  - Mobs sent home stay calm for 10s.
  - Still Water: you get 8% of your health back each second while you lie there.
  - Moving gets you up.
- **Flurry → Hundred Fists (lv 12 choice for Flurry)** (Seven punches). Several quick hits on your target, each with its own roll and crit.
  - Each hit lands on its own frame of the move.
- **Flurry → Whirling Flurry (lv 12 choice for Flurry)** (Six punches around you). Several quick hits on your target, each with its own roll and crit.
  - The punches go round every mob within 1.5 tiles of you, your target first.
  - Each hit lands on its own frame of the move.
- **Flying Kick → Tiger Leap (lv 14 choice for Flying Kick)** (Leap + kick). Leap to your target and kick it.
  - Your next skill is quicker: you wait 1.05s after it instead of 1.5s. That skill doesn't set it up again.
  - You leap next to the target first (stops at walls).
  - If the mob dies within 3s, Flying Kick is ready again.
- **Flying Kick → Crane Kick (lv 14 choice for Flying Kick)** (Leap + kick). Several quick hits on your target, each with its own roll and crit.
  - Your next skill is quicker: you wait 1.05s after it instead of 1.5s. That skill doesn't set it up again.
  - You leap next to the target first (stops at walls).
  - Landing stuns every mob within 1.5 tiles for 1.5s (half on bosses).
  - Each hit lands on its own frame of the move.

## Shaman

*Hybrid.* Never casts a bolt. Slows the mob so it barely hurts, stacks poisons (each one a bit stronger with the other on), drops a totem and walks away. Solo: strong and safe.

| Ability | Kind | Lv | Mana | Cast | CD | Range | Dur | Lv 1 | Lv 5 | Lv 10 | Lv 15 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Spear Jab | nuke | 1 | 0 | 0 | — | 1.1 | — | 7–10 | 15–21 | 26–35 | 36–48 |
| Sicken | dot | 1 | 7→17 | 0 | 8→5 | 5 | 18→25 | 5–7/tick ×6 ≈36 | 13–15/tick ×6 ≈84 | 22–26/tick ×7 ≈168 | 31–37/tick ×8 ≈272 |
| Minor Healing | heal | 5 | 11→18 | 1.5 | 6→3 | — | — | — | 40–48 | 67–81 | 94–114 |
| Drowsy | slow | 7 | 10→14 | 0 | 12→8 | 5 | 24→32 | — | — | 30% slower, 27s | 30% slower, 32s |
| Swarm | dot | 3 | 10→19 | 0 | 10→6 | 5 | 15→21 | — | 13–15/tick ×5 ≈70 | 22–26/tick ×6 ≈144 | 31–37/tick ×7 ≈238 |
| Venom Totem | ground | 8 | 17→24 | 0 | 24→16 | — | 20 | — | — | 6–8/tick ×10 ≈72 | 14–17/tick ×10 ≈152 |
| Spirit Ward | buff | 9 | 25→34 | 1.5 | 10 | — | until death | — | — | until death | until death |
| Spirit Offering | canni | 11 | 0 | 0 | 8→5 | — | — | — | — | — | 33 hp → 40 mana |
| Drowsy → **Torpor** | slow | 10 | 11→14 | 0 | 10.8→8 | 5 | 27→32 | — | — | 43% slower, 27s | 43% slower, 32s |
| Drowsy → **Drowsy Cloud** | slow | 10 | 11→14 | 0 | 10.8→8 | 5 | 27→32 | — | — | 23% slower, 27s | 23% slower, 32s |
| Swarm → **Locust Swarm** | dot | 12 | 17→19 | 0 | 6.4→6 | 5 | 19.5→21 | — | — | — | 31–37/tick ×7 ≈238 |
| Swarm → **Stinging Swarm** | dot | 12 | 17→19 | 0 | 6.4→6 | 5 | 19.5→21 | — | — | — | 34–41/tick ×7 ≈262 |
| Venom Totem → **Toxic Totem** | ground | 14 | 23→24 | 0 | 19.2→16 | — | 20 | — | — | — | 18–22/tick ×10 ≈199 |
| Venom Totem → **Mending Totem** | ground | 14 | 23→24 | 0 | 19.2→16 | — | 20 | — | — | — | 14–17/tick ×10 ≈152 + heal 11/tick |

### Shaman: rules

- **Spear Jab** (Melee). Hits your target.
  - Each Spear Jab that lands makes every poison on the target tick once more right away, at a quarter strength (up to 3 poisons).
- **Sicken** (DoT). Poisons your target: it takes damage every 3s. Stacking: Recast replaces it (restarts the timer; no stacking).
  - Shaman: each DoT ticks 10% harder for every other DoT on the same mob.
  - Lasts longer on lower-level mobs, shorter on higher ones. Ticks can crit and don't break roots.
- **Minor Healing** (Heal). Heals you (or the player you picked in a group).
- **Drowsy** (Attack slow). Your target swings slower (it still runs at full speed). Stacking: Recast sets it again (no stacking).
  - Lasts longer on lower-level mobs, shorter on higher ones.
- **Swarm** (Second DoT). Poisons your target: it takes damage every 3s. Stacking: Recast replaces it (restarts the timer; no stacking).
  - Shaman: each DoT ticks 10% harder for every other DoT on the same mob.
  - Lasts longer on lower-level mobs, shorter on higher ones. Ticks can crit and don't break roots.
- **Venom Totem** (Poison totem). A totem at your feet poisons mobs that come near. Stacking: One circle at a time: a new one replaces the old. Area: Every mob fighting you in a 1.6 tiles radius circle.
  - Mobs that aren't fighting you are never pulled by it.
- **Spirit Ward** (Armor + health). +8 armor and +10% max health. Stacking: Recast refreshes it.
  - In a group: also lands on players near you.
  - Lasts until you die.
- **Spirit Offering** (Health for mana). Trade health for mana.
- **Drowsy → Torpor (lv 10 choice for Drowsy)** (Attack slow). Your target swings slower (it still runs at full speed). Stacking: Recast sets it again (no stacking).
  - Lasts longer on lower-level mobs, shorter on higher ones.
- **Drowsy → Drowsy Cloud (lv 10 choice for Drowsy)** (Attack slow). Your target swings slower (it still runs at full speed). Stacking: Recast sets it again (no stacking).
  - Also slows every mob within 2.5 tiles of your target.
  - Lasts longer on lower-level mobs, shorter on higher ones.
- **Swarm → Locust Swarm (lv 12 choice for Swarm)** (Second DoT). Poisons your target: it takes damage every 3s. Stacking: Recast replaces it (restarts the timer; no stacking).
  - Shaman: each DoT ticks 10% harder for every other DoT on the same mob.
  - Lasts longer on lower-level mobs, shorter on higher ones. Ticks can crit and don't break roots.
  - When the mob dies, the rest jumps to the nearest mob fighting you (within 5.6 tiles).
- **Swarm → Stinging Swarm (lv 12 choice for Swarm)** (Second DoT). Poisons your target: it takes damage every 3s. Stacking: Recast replaces it (restarts the timer; no stacking).
  - Shaman: each DoT ticks 10% harder for every other DoT on the same mob (this one counts as 2 for the others).
  - Lasts longer on lower-level mobs, shorter on higher ones. Ticks can crit and don't break roots.
- **Venom Totem → Toxic Totem (lv 14 choice for Venom Totem)** (Poison totem). A totem at your feet poisons mobs that come near. Stacking: One circle at a time: a new one replaces the old. Area: Every mob fighting you in a 1.6 tiles radius circle.
  - Mobs that aren't fighting you are never pulled by it.
- **Venom Totem → Mending Totem (lv 14 choice for Venom Totem)** (Healing totem). A totem at your feet heals you while you stand near it and poisons the nearest mob. Stacking: One circle at a time: a new one replaces the old. Area: The nearest mob in a 1.6 tiles radius circle.
  - Mobs that aren't fighting you are never pulled by it.

## Bard

*Hybrid.* Light melee who is always playing. Two songs pulse around you on their own: heal, hurt, run fast, swing faster, or slow the mobs. Solo: steady.

| Ability | Kind | Lv | Mana | Cast | CD | Range | Dur | Lv 1 | Lv 5 | Lv 10 | Lv 15 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Slash | nuke | 1 | 0 | 0 | — | 1.1 | — | 11–14 | 23–31 | 38–52 | 54–72 |
| Song of Mending | song | 3 | 6→12 | 0 | 2 | — | — | — | 5/pulse | 11/pulse | 17/pulse |
| Dirge | song | 1 | 5→12 | 0 | 2 | — | — | 5–6/pulse | 15–18/pulse | 27–33/pulse | 39–48/pulse |
| Song of Travel | song | 7 | 5→7 | 0 | 2 | — | — | — | — | +60% run | +60% run |
| Lullaby | mez | 9 | 14→19 | 0 | 10→7 | 4.4 | 9→10.2 | — | — | 9.2s | 10.2s |
| Chant of Blades | song | 5 | 7→12 | 0 | 2 | — | — | — | 25% faster swings | 25% faster swings | 25% faster swings |
| Discord | song | 11 | 10→12 | 0 | 2 | — | — | — | — | — | mobs swing 2.5s |
| Crescendo | crescendo | 8 | 20→28 | 0 | 60→40 | — | — | — | — | 4× | 4× |
| Crescendo → **Finale** | crescendo | 10 | 22→28 | 0 | 56→40 | — | — | — | — | 5.5× | 5.5× |
| Crescendo → **Encore** | crescendo | 10 | 22→28 | 0 | 56→40 | — | — | — | — | 2.6× | 2.6× |
| Chant of Blades → **Bladesong** | song | 12 | 10→12 | 0 | 2 | — | — | — | — | — | 25% faster swings |
| Chant of Blades → **Battle Tempo** | song | 12 | 10→12 | 0 | 2 | — | — | — | — | — | 25% faster swings |
| Dirge → **Dirge of Ruin** | song | 14 | 11→12 | 0 | 2 | — | — | — | — | — | 40–49/pulse |
| Dirge → **Requiem** | song | 14 | 11→12 | 0 | 2 | — | — | — | — | — | 32–39/pulse |

### Bard: rules

- **Slash** (Melee). Hits your target.
  - Every second Slash that lands makes the next pulse of your songs 50% stronger.
- **Song of Mending** (Song: heal). A song that plays on its own, pulsing every 3s. Two songs at once; a third replaces the oldest. Tap again to stop.
  - Mana is paid once, when you start it.
- **Dirge** (Song: hurt mobs near you). A song that plays on its own, pulsing every 3s. Two songs at once; a third replaces the oldest. Tap again to stop. Area: Every mob fighting within 2 tiles of you.
  - Doesn't wake sleeping mobs. Song hits never crit.
  - Mana is paid once, when you start it.
- **Song of Travel** (Song: run faster (less in a fight)). A song that plays on its own, pulsing every 3s. Two songs at once; a third replaces the oldest. Tap again to stop.
  - Mana is paid once, when you start it.
- **Lullaby** (Sleep: 2 mobs). Puts your target to sleep. Stacking: Recast sets it again. Area: The first mob and up to 1 more within 2.5 tiles of it.
  - Any hit wakes it.
  - Not on bosses. Stops a mob's spell.
  - Settings → Mez: "Nearest add" sends it to the closest extra mob coming at you instead.
- **Chant of Blades** (Song: swing faster). A song that plays on its own, pulsing every 3s. Two songs at once; a third replaces the oldest. Tap again to stop.
  - Mana is paid once, when you start it.
- **Discord** (Song: mobs attack slower). A song that plays on its own, pulsing every 3s. Two songs at once; a third replaces the oldest. Tap again to stop. Area: Every mob within 2 tiles of you.
  - Mana is paid once, when you start it.
- **Crescendo** (Big final pulse). Both songs end in one big pulse of whatever they were.
  - Travel gives a 6s sprint; Chant hits your target for 3× your main attack; Discord stuns mobs 2s (not bosses).
  - Needs a song playing.
- **Crescendo → Finale (lv 10 choice for Crescendo)** (Big final pulse). Both songs end in one big pulse of whatever they were.
  - Travel gives a 6s sprint; Chant hits your target for 3× your main attack; Discord stuns mobs 2s (not bosses).
  - Needs a song playing.
- **Crescendo → Encore (lv 10 choice for Crescendo)** (Big final pulse). Both songs end in one big pulse of whatever they were.
  - Travel gives a 6s sprint; Chant hits your target for 3× your main attack; Discord stuns mobs 2s (not bosses).
  - Encore: your songs keep playing.
  - Needs a song playing.
- **Chant of Blades → Bladesong (lv 12 choice for Chant of Blades)** (Song: swing faster). A song that plays on its own, pulsing every 3s. Two songs at once; a third replaces the oldest. Tap again to stop.
  - Bladesong: your swings also hit one mob next to your target for 50%.
  - Mana is paid once, when you start it.
- **Chant of Blades → Battle Tempo (lv 12 choice for Chant of Blades)** (Song: swing faster). A song that plays on its own, pulsing every 3s. Two songs at once; a third replaces the oldest. Tap again to stop.
  - Battle Tempo: swing speed keeps building through a fight, up to twice as fast.
  - Mana is paid once, when you start it.
- **Dirge → Dirge of Ruin (lv 14 choice for Dirge)** (Song: hurt mobs near you). A song that plays on its own, pulsing every 3s. Two songs at once; a third replaces the oldest. Tap again to stop. Area: Every mob fighting within 2 tiles of you.
  - Doesn't wake sleeping mobs. Song hits never crit.
  - Dirge of Ruin: +15% for each pulse in a row a mob stays near you (up to +75%).
  - Mana is paid once, when you start it.
- **Dirge → Requiem (lv 14 choice for Dirge)** (Song: hurt mobs near you). A song that plays on its own, pulsing every 3s. Two songs at once; a third replaces the oldest. Tap again to stop. Area: Every mob fighting within 2 tiles of you.
  - Doesn't wake sleeping mobs. Song hits never crit.
  - Requiem: each mob it kills heals you 15% of your max health.
  - Mana is paid once, when you start it.
