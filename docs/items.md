# Gear ideas (the creative side)

**What this is (owner, Dec 18):** the design ideas from the early gear chats (Nov 27-29, around v0.12) that we want to keep for Zone 2 and beyond. **Ideas only, no numbers.** Drop rates, stat targets and rarity odds have been rebalanced since then: the game and the balance work own those, so never take a number from here. Read this before item or gear-look work, and add new gear *ideas* to it.

## How gear should feel
- **Sparse.** Good drops are moments. You shouldn't be in full pink after one run.
- **Kill a boss once and move on.** Nobody should feel made to farm Zone 1.
- **Farming comes later, by choice:** harder dungeon tiers drop **stronger versions of the same pinks and purples**, so a player chasing a build goes back for the exact piece (the treadmill; purples are the real reason, see below).

## Pinks and purples (owner, Dec 20, Desk: replaces "every pink has a trick")
- **Pinks = stats and boss colours only, no trick.** Open-world nameds drop pinks (Gnawbone, Greyfang, Old Scar, the Skeleton King, the Boar boss, the named rares). Owner: "this is only Zone 1 and we're already giving a lot out"; a trick per pink, never repeated, would pile up every zone.
- **Purples = a tier above pink, the only gear with a trick.** **Dungeon bosses** drop them (Zone 1: the Drowned Prior, the Bellringer, Brother Iris), each boss a pink *and* a purple. **The purple is the real reason to farm** a dungeon, later at its harder tiers too.
- **Purple drop rate: 1 in 5 a kill at the lowest tier** (owner, Dec 26: "Let's do 1/5 for the lowest tier. Higher d1/d2/d3 will be harder."). **Only the dungeon gets harder at higher tiers; the rate stays 1 in 5 at every tier** (owner, Dec 26: "Only dungeon"). Owner: higher levels need more XP anyway, so running a dungeon again is already the treadmill; don't raise the odds or go overboard.
- **A trick is still one of a kind and never shrinks** (now for purples only). Later items never repeat it, and situational tricks (water, stuns, wolves) become real picks in later zones built around those things. An old purple can still earn its slot years later.
- **Ring = the trick piece, necklace = the power piece.** Rings are where old purples with great tricks live on.
- **Live tricks today (Godot, PURP1, Dec 26):** only the Prior's Cowl, the Bellringer's Band and Iris's class weapons, all purple. Gnawbone's ring, Greyfang's Tooth, Old Scar's Grips and the Skeleton King's class weapons are stats only.
- **Dungeon tiers (harder Dungeon 1 for higher levels, bigger, more packs) are after Zone 1**, not now (owner). Backlog.

## Looks
- **A look follows power, never rarity colour.** An upgrade never looks plainer than what you had. A Zone 2 blue can outgrow a Zone 1 pink, and **a Zone 1 pink must not look like a last-zone pink.**
- **Pinks wear their boss's colours:** Brother Iris (was Malrec) soot and ember, the Skeleton King bone and violet, the Prior drowned green, Greyfang silver and ice. High-level players in odd boss colours can become a look the game is known for. Later bosses may share colours.
- **One look step per zone.** Zone 1 is colour and trim only, calm and conventional. Shape changes come from Zone 2-3 (hoods, mantles, pauldrons, plumes), **capes** later (CAPE1), and **glow only at the very end**. The body stays 15x18, and gear grows the outline instead.
- **Weapons stop growing in size after Zone 1** and step up in metal, then trim, gems and finally glow.
- **One weapon type and one off-hand type per class**, never shared. Monks fight bare-handed. A **scythe** is saved for a special drop later.
- Gloves, boots, rings and necklaces never show on the character.

## Full kit (owner, Dec 20, Desk)
**Every gear slot gets one Zone 1 pink, one pink per named, so chasing a full kit means fighting every named in Zone 1, never farming one.** Pinks are stats only (above). Today: weapon (Skeleton King, Brother Iris), chest (Brother Iris), head (the Prior's Sodden Hood), neck (Greyfang), ring (Gnawbone, then the Bellringer's Bell-bronze Ring), hands (Old Scar). Filling the gaps, all stats only: **feet** from the Boar boss (Wallowed Boots; boots don't show, no art), **legs** from the Weeping Bride (by gear group; mourning black and dusty rose, proposed), **off-hand** from Brother Tallow (each class's off-hand look recoloured; candle-wax yellow and wick black, proposed). Boar colours: mud brown and tusk ivory. Ironshell and the Pale Rat stay without pinks (too early).

## Purple trick ideas (pool for later dungeon bosses; nothing here is assigned)
- When a monster's wind-up attack misses you, your next hit lands a little harder (first drafted for the boar; a run-speed burst version was too strong: a kiting and escape tool).
- Stunned monsters take a little more damage from you (keep small: stacks with the Druid's Starfire on rooted).
- Monsters that hit you up close get a tiny prick back.
- Monsters that join a fight already under way (called friends, risen corpses, a pack running in) hit you a little softer.
- Below half health you take a little less damage.
- Undead hit you a little softer.
- Monsters notice you from a little closer (cleaner pulls).
- You take a little less damage from fire and burning.
- You get health and mana back a little faster out of a fight (tiny: the mana pass).
- Never: "monsters give up the chase sooner" (no leashing, on purpose).

**Freed from the pinks Dec 26, first in line for the next purples (owner, Dec 26 00:20, "Yes go with that": move those tricks onto the dungeon bosses' purples).** Zone 1's three bosses already have a purple with its own trick each, so these have no home yet; he picks where each one goes on DTIER1's boss-purple page. The numbers are still in `TRICKS` in js/data/items.js and the working code for every one is in commit 7232fd2b (`godot/game/rules/tricks.gd`).
  - Druid: Rootgrip gives a little back: you heal 2% of your health.
  - Warrior: Shield Bash also taunts: the mob turns to you.
  - Shadow Knight: Siphon also heals your minion for a quarter of what it heals you.
  - Rogue: Gouge lasts half a second longer.
  - Necromancer: Raise Bones comes back 10% sooner.
  - Wizard: Freeze lasts half a second longer.
  - Cleric: Your heals spark 3 holy damage onto undead near you.
  - Paladin: Holy Bash stuns undead half a second longer.
  - Enchanter: Mesmerize lasts 1 second longer.
  - Magician: Your elemental's first hit after you summon it lands 25% harder.
  - Ranger: Ensnaring Shot lasts 1 second longer.
  - Monk: Feign Death heals you 3% of your health.
  - Shaman: Drowsy lasts 1 second longer.
  - Bard: Lullaby lasts 1 second longer.
  - Anyone: Killing a rat heals you 2% of your health.
  - Anyone: Your first spell or strike on a mob bites for 3 extra damage.
  - Anyone: Thick hide: once a minute, a hit that drops you under a quarter health makes you take 10% less damage for 5 seconds.

## Ideas parked for later
- Recolouring gear and hard-to-get colour palettes. **Open:** does this override "pinks wear their boss's colours"?
- Tap a player to see their gear.
- Teleport orbs, planned with mounts.
- Items names pass (ITEM2, before friends or Zone 2).

## Tried and dropped (don't bring back by accident)
Repairs and gear wear (the soul replaced them), XP loss on death, two ring slots, a necklace that shows on the character, looks by rarity colour, greatsword and axe, glow on physical hits.
