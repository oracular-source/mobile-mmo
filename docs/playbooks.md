# Class playbooks (draft)

How each class is meant to be played solo, written as rules: **when X, do Y.** The testing-grounds sim will follow these so its balance numbers match real play. Rules are in priority order: the sim checks from the top and does the first one that fits.

**Unlock levels (B2, owner Dec 6–7):** every class starts with 2 buttons and gets a new one at levels 3, 5, 7, 8, 9 and 11 (8 in all). The level column in the tables below is from before B2; the real levels are in the game data (`js/data/classes.js`) and `docs/spells.md`. Bots only use spells they've learned, so the rules still hold.

**Status:** Druid, Warrior, Necromancer and Rogue are on their second draft (owner's answers in). Batch 1 (Cleric, Enchanter, Paladin, Shadow Knight, Wizard) is on its second draft (owner's answers and signature twists in), Nov 17. The sim (`js/sim.js`) plays all nine classes by these rules (batch 1 bots since v0.17). **Batch 2 (Magician, Ranger, Monk, Shaman, Bard) is built (v0.18) and the sim plays all five by these rules.** All 14 classes now have a bot.

Things all classes share (from the game rules today):
- You run at 34. Mobs run 24–31, so you can outrun most of them, but not by much. A snare halves their speed; a root stops them.
- Mobs don't leash: once they chase you, they chase until someone dies.
- Sitting regenerates mana 4x and health about 4x faster (doubled again by the campfire). Getting hit while sitting does +25% damage and stands you up.
- "Low health" below means about 35%; "low mana" means about 20%.
- **Boss casts (every class, checked before the class rules, v0.18.3):** when Boss 1 starts its 2s Shadow Bolt cast (purple bar), use a stun or fear that reaches to interrupt it (or an ability marked to interrupt: the Wizard's Freeze, Nov 29). If none is ready and you are below 60% health, step out of range (110) if you can get there before it lands, and wait there until it falls short.
- **Telegraphed bolts, Blink and Mana Shield (every class that has them, v0.197):** when a bolt starts and you're inside its reach, Blink out if the hop gets you clear; if not, put Mana Shield up just before it lands (under a second left). Then the usual walk-out rule.
- **Level 10+ choices the bots now play right (v0.198):** the bolt-dodge Blink rule never uses a hop backwards (the Ranger's Disengage); Magician with **Volatile** only blows up a pair when the pet is Fire, the pet is dying, or the blast kills two (never a healthy Earth tank in a boss fight); Paladin with **Crusader Strike** uses it on its target whenever it's ready.
- **Bard with gear (v0.197):** at level 10+ with STR 10 or more, the Bard stands and fights named in melee like the other melee classes instead of the slow Dirge kite (the kite stays for a naked or low-level Bard).
- **Named with guards (every class, v0.74):** when a named comes with guards (the Drowned Prior's dead, the Bellringer's pair, Malrec's deacons), kill the guards first, lowest health first and ones in reach before far ones; leave alone anything you have mezzed or charmed. Kill Malrec's candle wisps as they drift in. Once the named is under a fifth of its health, finish it. Adds a boss raises mid-fight (Gnawbone's rats) don't count: keep on the boss. **Exception: the Skeleton King's bone bats (v0.271)** die in one hit, so swat them first (nearest, lowest health), area spells welcome, then back onto him.
- **Telegraphs on the ground (every class, v0.74):** step out of a ring marked under you (Ember Brand, a great wisp's Fire Ring, the Prior's ripples), backing away from the nearest mob. When the Bellringer heaves his clapper (Toll), stun him if you can, else step back out of reach. A heal cast (a mender's Mend, Malrec's Rite) is worth a stun, never worth running from. Named count as bosses for class rules that say "boss" (the Bard kites them).

---

## Druid: the kiter
**Skills by level (SKILLFLOW1, Dec 20):** 1 Thornlash, Tanglefoot · 3 Mending Touch · 5 Creeping Rot · 7 Rootgrip · 8 Starfire · 9 Barkskin · 11 Thornskin.
**Idea:** never let the mob touch you. Slow it, rot it, and nuke it while backing away.

**Before the pull:** Thornskin up (level 11, B2: mobs that hit you take thorn damage back, 2 minutes; in a group, pick the tank first and it goes on them instead). Level 8+: Barkskin up too (25% less damage for 2 minutes); put it back up if it wears off mid-fight.

**Pull:** Creeping Rot from max range, then Tanglefoot (snare) as it comes in.

**Levels 1–2** (Thornlash and Tanglefoot; Mend at 3): Tanglefoot it as it comes in, then Thornlash while backing off (BAL2, Dec 20: the bot used to just stand and Thornlash).

**Fight, level 3 and up, in order:**
1. Health low → back off (keep kiting until the nearest free mob is well clear, not just out of reach) and cast Mending Touch once you have room (it takes 1.2s standing still).
2. The mob is close and not snared → Tanglefoot. If Tanglefoot is on cooldown, Rootgrip (level 6) and step away.
2b. **Starfire combo (level 7, B2):** the target is rooted (more than the 2.5s cast left) and nothing free is close enough to hit you → stand and cast Starfire. One mob, still well out, Starfire and Rootgrip both ready → Rootgrip it first, then Starfire.
3. Rot not on the target → Creeping Rot.
4. The mob is within melee range → walk away from it (kite) rather than stand and cast.
4b. Alone with one mob, Rootgrip ready, mob above 30% health and not rooted → Rootgrip it (v0.654: Thornlash hits 50% harder on a rooted mob, 10% on a snared one).
5. Otherwise → Thornlash.

**Two or more mobs:** Root the second one (level 6) and fight the first. Rot both if mana allows. Below level 6, kite both with snares and rot.

**Before a hard fight:** Barkskin (level 8).

**Between fights:** sit until mana is about 80% (by the fire if close).

---

## Warrior: the anvil
**Skills by level (SKILLFLOW1, Dec 20):** 1 Strike, Shield Bash · 3 Cleave · 5 Bandage · 7 Hamstring · 8 Defensive Stance · 9 Throw Stone · 11 Taunt.
**Idea:** stand in it, use cooldowns well, and pull one mob at a time. **Owner's direction (Nov 17): the Warrior is the ultimate tank,** the hardest class in the game to kill. Owner picked **Hold the Line** (less damage for each mob on you) and **Last Stand** (once a fight, a killing blow leaves you at 1 HP and you can't die for 5s). Both are passives, so no new buttons (built v0.18.2).

**Pull:** Throw Stone (level 9), then wait for the mob to come to you. Before level 9 (SKILLFLOW1, Dec 20): walk up and open with Shield Bash, else Strike.

**Fight, in order:**
0. Last Stand just went off and Bandage is ready → Bandage (nothing can kill you for 5s, so this is the safest heal of the fight).
1. Stance (level 8, a toggle since WAR2): Battle by default; switch to Defensive below 40% health or with 3+ mobs on you; back to Battle above 70% health.
2. Health low and nothing hitting you → Bandage (2s cast; a hit interrupts it).
2b. A mob in the fight is going for someone else (a groupmate or their pet) and Taunt is ready (level 11, B2) → Taunt it back onto you. (Solo this never comes up.)
3. Hamstring not on the target and it's above 25% health → Hamstring (WAR2: it bleeds and slows swings, so open with it).
4. Shield Bash ready → Shield Bash.
5. Two or more mobs next to you and Cleave ready (level 3) → Cleave.
5b. In Battle Stance and the target is stunned → Cleave (the Bash → Cleave combo: +20% on stunned mobs).
6. Otherwise → Strike.

**Losing the fight:** keep fighting. In the sim a Warrior never runs; if it dies, that counts as a death in the results.

**Between fights:** sit until health is about 80%. Warriors have no mana, so downtime is health only.

---

## Necromancer: the juggler
**Skills by level (SKILLFLOW1, Dec 20):** 1 Lifetap, Siphon Plague · 3 Raise Bones · 5 Clinging Darkness · 7 Mend Bones · 8 Dread · 9 Grave Shroud · 11 Bone Shield.
**Idea:** the pet tanks, the plague does the damage, and you control who's hitting what. Sits a lot.

**Levels 1–3 (no pet yet, early-levels pass Nov 18):** Siphon Plague on the target, Clinging Darkness it when it gets close (level 5; Dread is level 8), back off and Lifetap. Raise Bones comes at level 4.

**Before pulling (level 4+):** no pet → Raise Bones (3s cast). Pet hurt → Mend Bones (level 7) or sit.

**Pull:** Siphon Plague on the target, so the pet picks it up.

**Fight, in order:**
1. Something is hitting you, health below about 45%, pet up, and Grave Shroud ready (level 9) → Grave Shroud. You lie down for 8s and everything on you turns to the pet; they don't forget you and come back when it ends, so lie still the full 8s (casting gets you up early). Once up, Mend Bones if the pet is low. (Was Feign Death until Dec 11.)
1b. Something is hitting you and Bone Shield isn't up (level 7, B2) → Bone Shield (the bones soak the next 3 hits).
2. Two or more mobs → Dread the one with the **most health** and fight the weaker one. When the Dread wears off and that mob starts walking back toward you, Dread it again.
3. Plague not on a mob you're fighting → Siphon Plague (spread it to every mob in the fight).
3b. A mob is coming at you and isn't snared (level 5, B2) → Clinging Darkness on it (snare + DoT, keeps it off you while the pet works). Otherwise, with mana above half, keep Clinging Darkness on the target as a second DoT.
4. Pet below half health (level 7) → Mend Bones.
5. Health below about 70% → Lifetap (heals you).
6. Nothing is attacking you and the pet is tanking → **sit** for mana right away, while the plague and pet work. Stand when something turns on you.
7. Otherwise → Lifetap (range 60 since v0.654, was 80).

**Losing the pet mid-fight:** Dread the mob (Dread on cooldown: Clinging Darkness to slow it), back off, and recast Raise Bones if there's time. (Grave Shroud does nothing without a pet.)

**Between fights:** sit until mana is about 80%.

---

## Rogue: the ambusher
**Skills by level (SKILLFLOW1, Dec 20: Hide first, owner: "backstab is useless" without it):** 1 Stab, Hide · 2 Backstab · 5 Throwing Knife · 7 Evade · 8 Gouge · 9 Rend · 11 Sprint.
**Idea:** open from Hide for a big Backstab, then keep the mob stunned or confused so you can Backstab again.

**Pull:** Hide, sneak up, and open with Backstab (triple damage, can't miss). Throwing Knife only to split one mob off a group. **Before Hide (level 1; Hide is level 2 since Dec 17):** walk in and Stab. Backstab never works from the front (owner, Dec 17).

**Fight, in order:**
1. Something is fighting you and Evade is ready (level 7 since B2) → Evade, then Backstab right away (triple damage, can't miss). **Evade is damage, not an escape** (owner's call, Nov 17).
2. Mob stunned or Evaded and Backstab ready → Backstab (double or triple damage from any side).
3. Gouge ready → Gouge (stun), then Backstab. Against a boss, save Gouge for when it starts casting: the stun breaks the bolt (v0.23).
3b. Two or more mobs near the target and Throwing Knife ready (level 5) → Knife: it bounces to the others (Gnawbone's rats). Not when one of them is Blinded (the bounce would wake it).
4. Rend not on the target → Rend.
4b. Already behind it (it's on someone else), Backstab ready and no Gouge coming within 4 s (or a boss) → Backstab.
5. Otherwise → Stab.

**Early-levels pass (Nov 18):** Stab hits like the other melee starters now, and Backstab from Hide one-shots mobs about two levels below you, not even ones (it did both before, so level-1 kills took 5s).

**Getting around:** Sprint (level 7) to get to a fight, get out of one, or cross a cleared area. It works in dungeons too.

**Two or more mobs:** avoid. Evade + Hide to drop them and come back one at a time.

**Between fights:** sit until health is about 80%, then Hide before the next pull.

---

## Batch 1 (built in v0.17): Cleric, Enchanter, Paladin, Shadow Knight, Wizard
Built together with the default skin (one shared body, told apart by color and weapon). Each class gets its abilities from level 1 to 8, a rough kit and a playbook. Numbers come later from the sim.

**Owner's direction (Nov 17):** flavor first, balance later. No class should feel like "a wizard with a different color." Each one gets a **signature twist** that changes how you play, not just bigger numbers. Only the Wizard is the bolt class.

New rules this batch needs (everything else reuses what the game already has):
- **Undead tag on mobs.** Skeletons and Boss 1 are undead; rats and beetles aren't. Cleric and Paladin hit undead harder.
- **Heal over time:** a heal that ticks, like a DoT in reverse.
- **Mez:** the mob falls asleep until anything hits it, then wakes up angry.
- **Charm:** a mob fights for you for a while, then breaks free and **always attacks you** (high risk, high reward).
- **Holy ground and holy pulses:** an area on the floor that does something to whoever stands in it (Paladin), and heals that also burn nearby undead (Cleric).
- **Spend health as a cost** (Shadow Knight).
- **Chill and Shatter:** Frost Bolt stacks a slow; Shatter does huge damage to a frozen (rooted) mob and breaks the freeze (Wizard).
- **Area nuke:** hits every mob around you (Wizard). Cleave already does this for melee.
- **Small pets:** a smaller Necro skeleton for the Shadow Knight, a floating sword for the Enchanter, and a decoy copy of yourself (Enchanter).
- **Smaller ones:** taunt, short jumps and teleports (Blink, Gate), a can't-be-hurt bubble (Divine Aura), and damage hitting mana first (Mana Shield).

### Cleric: the slow grind (pure healer)
**Idea:** hit things with a hammer and refuse to die. Kills are slow, but deaths almost never happen. **Owner (Nov 17): a Cleric that almost never dies is fine, because its kills are slow.** No nerf planned for that.
**Twist: healing burns the dead.** Every heal you cast also sends a pulse of holy damage into undead standing near you. In the crypt, healing yourself *is* your damage, so a Cleric there fights by healing through hits instead of swinging.

| Lvl | Ability | Kind | What it does |
| --- | --- | --- | --- |
| 1 | Smite | melee | Hammer swing (main attack) |
| 1 | Minor Heal | heal | Medium heal, 1.5s cast |
| 3 | Holy Light | nuke | Small ranged nuke, double vs undead (pull) |
| 5 | Renew | heal over time | Heals a bit every second for 12s |
| 7 | Daze | stun | Short stun with the hammer |
| 8 | Greater Heal | heal | Big heal, 2.5s cast, costs a lot of mana |
| 9 | Turn Undead | fear | Any mob flees (v0.239; was undead only) |
| 11 | Divine Aura | buff | Can't be hurt for 4s (can't attack either), long cooldown |

**Pull:** Holy Light, then wait for the mob to come.
**Fight, in order:**
1. Health very low and Divine Aura ready (level 8) → Divine Aura, then Greater Heal inside it.
2. Health low → Greater Heal (level 6), else Minor Heal.
3. Renew not running and you're taking hits → Renew.
4. Two mobs and one is undead → Turn Undead on it, fight the other.
5. Daze ready → Daze.
6. Otherwise → Smite.
**Against undead:** heal on cooldown even when not hurt badly; every heal is also an attack.
**Between fights:** sit until mana is about 80%.

### Enchanter: the controller
**Idea:** never fight two things at once, and never do your own damage. Put extras to sleep, slow the one you're fighting, and let something else hit it.
**Twist: borrowed muscle.** No bolts. Your damage comes from a floating sword, a damage-over-time spell, and later a charmed mob. Charm is the high-risk payoff: a borrowed mob hits hard, but when it breaks free it always comes for you.

| Lvl | Ability | Kind | What it does |
| --- | --- | --- | --- |
| 1 | Mind Lash | nuke | Cheap instant hit, spammable (main attack, added Nov 18) |
| 1 | Mesmerize | mez | Puts a mob to sleep until it's hit, up to ~20s |
| 2 | Animate Blade | pet | A floating sword fights for you for 2 minutes (weak, doesn't tank long) |
| 5 | Slow Mind | snare | Mob moves **and attacks** slower |
| 7 | Mind Rot | dot | Damage over time |
| 8 | Charm | charm | A mob fights for you for 20–40s, then breaks free and attacks you |
| 9 | Color Flash | stun | Stuns every mob near you (escape button) |
| 11 | Phantasm | pet | A see-through copy of you appears; mobs attack it for a few seconds |

(Unlock levels from B2, Dec 6.)

**Before pulling:** Animate Blade up (level 2). (Clarity was cut in B2, Dec 6.)
**Pull:** Mind Rot on one mob (levels 1–6, before Mind Rot: Mind Lash). If more than one comes, Mesmerize every extra one right away.
**Fight, in order:**
1. A mob not currently fought is awake and coming at you → Mesmerize it.
2. Health low and two or more on you → Color Flash, back off, Mesmerize. Level 11: Phantasm first.
3. Level 8+, a mob your level or lower is asleep or free and Charm ready → Charm it and send it at the target. **When the charm is about to break** (the bar runs low) → Mesmerize your pet the moment it turns, then kill it or walk away.
4. Slow Mind not on the target → Slow Mind.
5. Mind Rot not on the target → Mind Rot.
6. Blade expired and nothing on you → Animate Blade.
7. Mana above half (or no sword yet) → Mind Lash.
8. Otherwise → stand back and let the pets work (sit if nothing is hitting you). If your target is out of reach (a mob you put to sleep far away), walk to it first: don't sit and wait for it to wake (fixed Nov 28).
9. **Only your charmed mob is left** → end the charm by casting Animate Blade (a new pet sends the charmed one off), then kill the freed mob. Don't stand around waiting for the charm to run out (Nov 28).
**Between fights:** sit until mana is about 80%.
**Touch control for mez (built, v0.17):** the Mez button sleeps the closest awake mob coming at you that you're not fighting (no extra around: your target). Sleeping mobs show "Zz" and the seconds left. Tapping a sleeping mob only targets it.

### Paladin: the holy anvil
**Idea:** a Warrior that trades some toughness for heals and stuns. Very strong in the crypt (undead).
**Twist: hold the line.** Consecrate lays holy ground under you. Standing in it heals you slowly and burns undead that step in. The Warrior walks to the mob; the Paladin makes the mob come to *its* spot and fights there.

| Lvl | Ability | Kind | What it does |
| --- | --- | --- | --- |
| 1 | Strike | melee | Sword swing (main attack) |
| 1 | Mend | heal | Small heal, 2s cast (was level 3) |
| 3 | Holy Bash | stun | Shield stun |
| 5 | Lay on Hands | heal | Full heal, very long cooldown (once a fight at most; was level 1) |
| 7 | Consecrate | holy ground | A circle under you for 15s: you heal slowly in it, undead in it take damage |
| 8 | Smite Undead | nuke | Nuke on any mob, double on undead (v0.239) |
| 9 | Divine Strike | cleave | Hits all mobs in front of you, extra vs undead |
| 11 | Taunt | taunt | Pull a mob off your pet or a friend (matters in groups) |

**Pull:** Smite Undead (level 4, any mob), otherwise Taunt or walk in. Level 6+: let the mob come to you, then Consecrate.
**Fight, in order:**
1. Health very low and Lay on Hands ready → Lay on Hands.
2. Health low and Holy Bash ready → Holy Bash, then Mend while it's stunned.
3. Smite Undead ready → Smite Undead (double on undead).
4. Consecrate ready and the mob is coming or in melee → Consecrate where you stand, and **don't leave the circle**.
5. Two or more next to you and Divine Strike ready → Divine Strike.
6. Holy Bash ready → Holy Bash.
7. Otherwise → Strike.
**Losing the fight:** like the Warrior, never runs in the sim.
**Between fights:** sit until health and mana are about 80%.

### Shadow Knight: the dark anvil
**Idea:** a tank that solos like a weak Necro: lifetaps to stay up, a small skeleton for extra damage, fear to buy time.
**Twist: pays in blood, likes a crowd.** Harm Touch costs a chunk of your own health, and Dark Cleave heals you for every mob it hits. A Warrior wants one mob at a time; a Shadow Knight wants two or three around it, so every swing heals.

| Lvl | Ability | Kind | What it does |
| --- | --- | --- | --- |
| 1 | Strike | melee | Two-handed swing (main attack) |
| 1 | Siphon | lifetap | Small lifetap, heals you |
| 3 | Disease Cloud | dot | Weak DoT, also the pull |
| 5 | Raise Minion | pet | Small skeleton: low HP, doesn't tank long |
| 7 | Terror | fear | Mob runs away (shorter than the Necro's Dread) |
| 8 | Dark Cleave | cleave | Hits all mobs in front of you and heals a bit per mob (level 5 since v0.18.4, was 8) |
| 9 | Blood Draw | cleave (drain) | Replaced Feign Death (owner, Dec 11). Hurts every mob around you and heals 30% of max health with one mob, +15% per extra, up to 60% at 3+. Costs about half your mana, 90s cooldown |
| 11 | Harm Touch | nuke | Huge hit, costs 20% of your own health, long cooldown (level 8 since v0.18.4, was 5) |

**Before pulling:** minion up (level 4).
**Pull:** Disease Cloud, then wait.
**Fight, in order:**
1. Blood Draw ready (level 9) and a mob next to you: below about 40% health with two or more mobs close, or below about 30% with one → Blood Draw.
2. Three or more mobs → Terror the one with the most health. Two mobs are fine: keep both on you for Dark Cleave.
3. Mob above half health, your health above half, and Harm Touch ready → Harm Touch.
4. Health below about 70% → Siphon.
5. Disease Cloud not on the target → Disease Cloud.
6. Two or more next to you and Dark Cleave ready (level 5) → Dark Cleave (it heals per mob).
7. Otherwise → Strike.
**Between fights:** sit until health and mana are about 80%; re-raise the minion if it died.

### Wizard: the glass cannon
**Idea:** kill it before it reaches you. Biggest single hits in the game, but mana runs dry fast and two mobs is trouble. The one true bolt class.
**Twist: set up, then shatter.** Frost Bolt chills (each hit slows a bit more). Freeze it, then Shatter it for a huge hit. The fun is lining up the combo, not spamming one bolt. Blink from level 1 so the Wizard zips around instead of walking.

| Lvl | Ability | Kind | What it does |
| --- | --- | --- | --- |
| 1 | Frost Bolt | nuke | Medium nuke; each hit chills (stacks a slow) (main attack) |
| 1 | Freeze | root | Freezes the mob in place; interrupts a cast (Nov 29) |
| 3 | Shatter | nuke | Huge hit on a frozen mob, breaks the freeze; weak on anything else |
| 5 | Blink | move | Short teleport forward: escape, or just get around faster |
| 7 | Frost Nova | area nuke | Hits and freezes every mob around you briefly |
| 8 | Fireball | nuke | Big nuke, 2s cast (FB1, Dec 10) |
| 9 | Mana Shield | buff | Damage hits your mana first for 10s (1 mana per 2 damage) |
| 11 | Flame Wall | ground | Fire on the ground for 8 s that burns every mob in it (Dec 7, replaces Gate) |

**Pull:** Fireball from max range (level 4), else Frost Bolt.
**Fight, in order:**
1. Two or more coming at you and Flame Wall ready (level 11) → lay it on the closest so they walk through it.
2. Health low → Mana Shield (level 6), Blink away, Freeze.
3. Mob frozen and Shatter ready → Shatter.
4. Mob within melee range and Freeze ready → Freeze, step back, then Shatter.
5. Two or more mobs close → Frost Nova, then Shatter the strongest.
6. Mob far away and Fireball ready → Fireball.
7. Otherwise → Frost Bolt. Against a boss, keep enough mana for a Freeze.
**Interrupt (Nov 29):** Freeze breaks off a mob's cast when it lands (not when resisted). When a caster or boss starts a cast (a bolt at you, a heal, the Toll or Grasp), Freeze it if Freeze is ready and in range (80): it stops the cast and sets up a Shatter. This is the shared boss-cast rule above, so it comes before the list.
**Long boss fights (v0.225):** Freeze the boss from range once it's the last thing loose on you (Malrec stands off and casts). Out of mana (under a quarter) with everything frozen and no candle wisp drifting in: back off past bolt range and sit until about 90%, standing with 3s of freeze left. Top off the same way before Malrec's last 30% (the finale has no pause). Step out of a frozen mob's reach (it still swings). Only Shatter what's in range; walk in to a frozen target only when nothing loose is on you. Keep the kite off the room's edge (wall braziers).
**Between fights:** sit until mana is about 80%. Expect long sits.

### Settled for batch 1 (Nov 17)
- Cleric's Divine Aura: you can't attack inside it. Fine, and a model for boss mechanics later (see the boss telegraph card on the board).
- Enchanter charm always breaks toward you: high risk, high reward.
- ~~Wizard gets Gate at level 8.~~ Gate cut (owner, Dec 7): Flame Wall at level 11 instead; Gate in the backlog (maybe level 30–40).
- ~~Shadow Knight keeps Feign Death.~~ Replaced by Blood Draw (owner, Dec 11): a tank's "oh no" self-heal instead of an escape.

---

## Batch 2 (built in v0.18): Magician, Ranger, Monk, Shaman, Bard
Same shape as batch 1: 8 abilities from level 1 to 8, one signature twist each, a playbook for the sim. Flavor first; numbers from the sim later. Still only the Wizard is the bolt class.

New rules this batch needs:
- **Buff bar** (backlog card, now needed): a buff hits you and everyone near you (Warriors: self only), no targeting, lasts until you die. Shown as small icons under your health. Shaman and Bard use it.
- **Songs** (Bard): an always-on effect that pulses every 3s around you while you move and fight. Up to two at once. Tap to start, tap again to stop.
- **Pet choice and pet swap** (Magician): several pets, one out at a time. Summoning a new one sends the old one away.
- **Pet explode** (Magician): the pet blows up and does area damage.
- **Ground traps** (Ranger): placed at your feet, wait up to 60s, go off on the first mob that steps in.
- **Shoot while moving** (Ranger): the main attack fires without stopping.
- **Totems** (Shaman): a small object on the ground that ticks on mobs near it for a while.
- **Split with Feign Death** (Monk): the Monk's Feign Death drops every mob except your target.
- **Damage shield** (Magician's Flame Shield): mobs that hit you take damage back.
- **Health for mana** (Shaman's Spirit Offering). Reuses the Shadow Knight's "spend health" rule.
- **Dash to a target** (Monk's Flying Kick). Shares code with the Warrior's Charge card.

### Magician: the summoner
**Idea:** a pet class like the Necro, but instead of one skeleton you carry a toolbox of elementals and pick the right one for the fight.
**Twist: pick your elemental.** Earth tanks, Fire burns. (Air and Water come at later levels, past 8; owner, Nov 17.) Only one out at a time; swapping takes a 3s cast and mana, so you choose before the pull. When you're done with a pet, **Detonate** it for an area blast and summon the next.

| Lvl | Ability | Kind | What it does |
| --- | --- | --- | --- |
| 1 | Elemental Lash | melee-range hit | Short-range lash (main attack); also heals your pet a little |
| 1 | Summon Earth | pet | Slow, tough, holds the mob. The safe pick. **Stone Fist** (v0.18.4): when the mob it's fighting starts a spell, it slams it and breaks the cast (once every 10s, on its own) |
| 3 | Summon Fire | pet | Fragile, hits hard, burns (DoT) what it hits |
| 5 | Mend Elemental | pet heal | Heals your pet |
| 7 | Burnout | pet buff | Your pet attacks 30% faster for 20s |
| 8 | Flame Shield | buff | Mobs that hit you take fire damage back, until you die (buff bar) |
| 9 | Detonate | area nuke | Your pet explodes: Fire hits hardest, Earth hits less but stuns. Pet is gone |
| 11 | Elemental Link | buff | For 10s, your pet takes half the damage meant for you |

**Before pulling:** Flame Shield up (level 8). Pick the pet for the job: Earth for a safe fight, two mobs or Boss 1; Fire for a fast kill on a single.
**Pull:** send the pet; Elemental Lash only if the mob comes to you.
**Fight, in order:**
1. Health low and Elemental Link ready (level 8) → Elemental Link.
2. Health low and the pet is Fire → back off; if Fire is about to die anyway, Detonate it, then Summon Earth.
3. Pet below half health → Mend Elemental.
4. Burnout ready (level 7) and the mob above half health → Burnout.
5. Mob below a quarter health, pet is Fire and Detonate ready → Detonate to finish it (then resummon after the fight).
6. Two or more mobs next to the pet and Detonate ready → Detonate, then resummon.
7. Nothing is attacking you → sit for mana (like the Necro).
8. Otherwise → Elemental Lash.
**Between fights:** sit until mana is about 80%; resummon if the pet died or was detonated.

### Ranger: the moving archer
**Idea:** never stop. Shoot while walking, lay traps, and drag the mob through them.
**Twist: shoot on the move, fight on your ground.** Every other caster stops to cast; the Ranger's bow fires while walking. Traps go down before the pull, so a Ranger "builds" the fight: two traps, then pull the mob through them.

| Lvl | Ability | Kind | What it does |
| --- | --- | --- | --- |
| 1 | Shoot | ranged | Bow shot (main attack); fires while you move |
| 1 | Ensnaring Shot | snare | Shot that slows the mob |
| 3 | Hunter's Mark | debuff | Your hits on the marked mob do 20% more; lasts until it dies (the pull) |
| 5 | Salve | heal | Small heal, 1.5s cast (the one thing that makes you stop) |
| 7 | Disengage | move | Hop backward out of melee |
| 8 | Spike Trap | trap | Ground trap: big hit plus a bleed on the first mob to step in |
| 9 | Volley | area | Rain of arrows on the target's area for 4s |
| 11 | Rapid Fire | buff | Shots fire twice as fast for 6s |

**Before pulling:** Spike Trap between you and the mob (level 3).
**Pull:** Hunter's Mark, then walk backward so the mob runs through the trap.
**Fight, in order:**
1. Health low and nothing in melee → Salve. If something is in melee → Disengage first.
2. Mob in melee range and Disengage ready → Disengage.
3. Mob not snared → Ensnaring Shot.
4. Two or more mobs and Volley ready → Volley.
5. Rapid Fire ready (level 8) → Rapid Fire.
6. Mob in melee range → walk away while shooting (kite).
7. Otherwise → Shoot.
**Between fights:** sit until health and mana are about 80%; lay a new trap.

### Monk: the split puller
**Levels since MONK2 (owner, Dec 19 23:07: hit, defence, hit, defence):** Palm Strike and Flying Kick 1, Flurry 3, Mend 5, Dragon Strike 7, Feign Death 8, Leg Sweep 9, Deflect 11 (the table's level column is older). **Palm Strike that lands takes 1 s off Flurry's cooldown** (BAL2), so between skills, punching brings Flurry back sooner.
**Idea:** fast fists, great dodging, no armor. Fights one mob at a time because it **makes** it one at a time.
**Twist: split with a fake death.** The Monk can pull a whole group, then drop with Feign Death: every mob forgets it and walks home, **except the one you're targeting**, which keeps coming. A pack becomes a single, every time. (EverQuest's classic Monk pull.)

| Lvl | Ability | Kind | What it does |
| --- | --- | --- | --- |
| 1 | Palm Strike | melee | Fast punch (main attack) |
| 1 | Flying Kick | dash | Leap to the target and kick it (also a pull) |
| 3 | Flurry | melee | Five quick punches |
| 5 | Mend | heal | Instant self-heal, long cooldown |
| 7 | Dragon Strike | melee | Big hit that knocks the mob back |
| 8 | Feign Death | feign | Mobs forget you and walk home, except your target. Short cooldown. Level 3 so new players learn to fight first (owner, Nov 17) |
| 9 | Leg Sweep | stun | Short stun |
| 11 | Deflect | buff | Dodge every melee hit for 3s |

**Levels 1–2:** pull singles only and fight them out.
**Pull:** Flying Kick the target (level 2). Level 3+: if more than one comes, Feign Death right away, stand when the others have walked off, and fight the one that stayed.
**Fight, in order:**
1. Two or more mobs on you and Feign Death ready (level 3) → Feign Death (splits the target off).
2. Health low and Mend ready → Mend.
3. Health low and Deflect ready (level 6) → Deflect.
3b. No quick skill ready → Palm Strike (v0.654: the next skill then waits 1.0s instead of 1.5s), then one skill, and so on.
4. Leg Sweep ready → Leg Sweep. Against a boss, save it for when it starts casting: the stun breaks the bolt (v0.23).
5. Flurry ready (level 5) → Flurry.
6. Dragon Strike ready (level 8) → Dragon Strike.
7. Otherwise → Palm Strike.
**Losing the fight:** Feign Death and rest (counts as an escape, not a death). Like the Rogue, the Monk has a way out the Warrior doesn't.
**After a split (built, v0.18):** the mobs sent home ignore you for 10s. Walk back to where you pulled from so the one that stayed follows you away from the others' home spot, then fight it there. (Fighting right next to their spawn means they notice you again once the 10s run out.)
**Between fights:** sit until health is about 80%.

### Shaman: the stacker
**Idea:** never cast a bolt. Stack ticking effects, slow the mob's attacks, and walk away while it rots.
**Twist: slow it, drop a totem, walk away.** Drowsy slows the mob's attacks so it barely hurts, and Venom Totem lets you set a spot on the ground that poisons whatever follows you through it. **Small DoT stacking bonus** (owner changed his mind, Nov 17: "a small one to start"): each Shaman DoT ticks 10% harder for every other DoT on the same mob, so Sicken + Swarm together tick 10% harder each.

| Lvl | Ability | Kind | What it does |
| --- | --- | --- | --- |
| 1 | Spear Jab | melee | Spear poke, spammable (main attack, added Nov 18; still never a bolt) |
| 1 | Sicken | dot | Poison over time |
| 3 | Swarm | dot | Second DoT (insects); runs alongside Sicken |
| 5 | Minor Healing | heal | Medium heal, 1.5s cast |
| 7 | Drowsy | slow | Mob attacks 30% slower (not a snare: it still runs at full speed) |
| 8 | Venom Totem | totem | A totem on the ground poisons mobs near it for 20s |
| 9 | Spirit Ward | buff | More armor and health for you and anyone nearby, until you die (on the bar since B2) |
| 11 | Spirit Offering | health for mana | Trade 15% of your health for mana, instant |

**Before pulling:** Spirit Ward up (buff bar). (Spirit of the Wolf was cut in B2, Dec 6.)
**Pull:** Sicken from max range, then Drowsy as it arrives.
**Levels 1–3 (before Swarm):** Drowsy and Sicken on it, then stand and Spear Jab. Heal when low.
**Fight, level 4+, in order:**
1. Health low → Minor Healing (back off first if you can).
2. Drowsy not on the target → Drowsy.
3. Sicken not on the target → Sicken.
4. Swarm not on the target (level 3) → Swarm.
5. Totem not down and the mob is close (level 5) → Venom Totem at your feet, then walk away so the mob follows through it.
6. Mana low, health above 70% (level 8) → Spirit Offering.
7. Everything is ticking → walk away (kite) and let it rot.
**Two mobs:** Drowsy both, DoTs on both, kite.
**Between fights:** sit until mana is about 80% (Spirit Offering and heal back to save sitting time).

### Bard: the songbird
**Idea:** a light melee class that's always playing something. Songs run on their own while you fight, walk, and kite.
**Twist: two songs always on.** You pick two songs and they keep pulsing around you every 3s, no recasting. Swap songs mid-fight to change what you are: a healer, a damage aura you drag mobs around in, or the fastest runner in the game.

| Lvl | Ability | Kind | What it does |
| --- | --- | --- | --- |
| 1 | Slash | melee | Blade swing (main attack) |
| 1 | Dirge | song | Hurts every mob near you a little every pulse |
| 3 | Song of Mending | song | Heals you and anyone nearby a little every pulse |
| 5 | Chant of Blades | song | Your swings are 25% faster |
| 7 | Song of Travel | song | Much faster run speed while it plays (1.6x; 1.35x while anything fights you, v0.76) |
| 8 | Crescendo | burst | Ends both songs for one big pulse of whatever they were (big heal, big hit, etc.) |
| 9 | Lullaby | mez | Puts a mob to sleep (shorter than the Enchanter's) |
| 11 | Discord | song | Mobs near you attack 20% slower |

**Before pulling:** Song of Mending plus Dirge (Dirge alone at levels 1-2) until you learn Chant of Blades (level 5), then Chant of Blades plus Dirge (BAL2, Dec 20: the fastest pair, and Dirge is the song your Slash note makes stronger; Discord swaps in when you need to take less damage).
**Pull:** walk in and Slash; Dirge is already hitting it.
**Fight, in order:**
1. Health low → swap a song to Song of Mending; level 8: Crescendo with Mending playing.
2. A second mob is coming and Lullaby ready → Lullaby it.
   Sleepers (Nov 28): fight the awake mob, never one you put to sleep while something is awake. Once only sleepers are left, walk over and wake one with Slash (don't stand waiting for it: a sleeping mob never comes to you).
3. Two or more mobs and Dirge playing → kite them in circles inside the Dirge (keep moving).
**Bosses (owner, Nov 17, v0.18.4): kite, slow but safe.** (v0.76: Travel is only 1.35x in a fight, so getting out of a bolt's range now takes a quick reaction; named count as bosses.) From level 3, play Song of Travel and Dirge and drag Boss 1 around just inside Dirge's reach so it never catches you; when it starts casting, run out of range. Takes a few minutes, almost no risk.
4. Otherwise → Slash.
**Getting around:** Song of Travel between fights.
**Between fights:** sit with Song of Mending playing until health and mana are about 80%.

#### Kite the route (P4, Dec 7; owner's tips Dec 2). Sim option, not the default bot
How a good Bard actually levels: drag whole packs around in Dirge. In the sim it's `runClimb({bardKite:true})` /
`python3 tools/climb.py --only bard --bard-kite` (`--kite-cap N`, default 8 mobs a pull). The default bot above stays
the check baseline.
- **When:** from level 7 (Song of Travel), in open ground (crossroads, graveyard, Wolfwood, chapel; never the rat tunnel
  or the crypt: corridors), against **kiteable** mobs only: melee, slower than you in a fight (under 39; you run 34 x 1.35
  = 46), no casters, healers, chanters, blinkers or fire rings, no named or bosses, none above your level + 1.
- **Pull:** play Song of Travel + Dirge before you go; walk through the camps and gather them, up to about 8 mobs.
- **Kite:** keep the nearest chaser just outside its reach (its reach + 2) and the back of the pack inside Dirge (32).
  Drift one way around the open ground and weave in quick zig-zags across the drift (about every 0.6 s): the chasers cut
  the corners and bunch into one clump. Too far ahead (nearest well out of reach, the back outside Dirge): stand a moment
  and let them close. Spend the speed on keeping them close, not on distance. Never run toward a wall or an exit; if
  you're pinned, take the clear heading that doesn't walk into anyone's reach and loop the other way.
- **Tag:** Slash whatever is in blade reach while health is above half.
- **Hurt (below 45%):** stop Dirge, play Song of Mending (keep Travel: a third song would drop the oldest); back to
  Dirge at 85%.
- **Level 8 (was 11):** with Travel + Dirge playing and 3+ mobs in the Dirge, Crescendo (big Dirge hit + 6 s sprint from
  Travel's finale), then play both songs again.
- **Fall back to the normal playbook** for bosses and named, packs with a caster or anything fast, a single mob, and
  before level 5.
- **Sim result (Dec 7, gear on, seeds 1-2):** Malrec in 4.0 / 3.9 h vs 5.6 / 5.5 h with the default bot; 20-21 deaths vs
  44-51, none while kiting (all in the chapel and Dungeon 1, played by the normal bot). Graveyard ~12.8 kills per fight-minute
  (default 7.5), Wolfwood ~11 (default 7). Arena tests: 12 even-level wolves or 12 corpses die with almost no damage taken.
  Caveat: the sim kites in the open testing arena (no trees, graves or other camps joining in), so it's a best case for
  open ground.

### Settled for batch 2 (Nov 17)
- Magician gets Earth (level 1) and Fire (level 2) now; Air and Water come at later levels (past 8). Burnout and Flame Shield fill levels 4 and 6.
- Monk's Feign Death comes at level 3, so new players learn to fight first. Mend moves to level 1.
- Bard plays two songs at once.
- Shaman's twist is the attack slow (Drowsy) plus totems, **plus a small DoT stacking bonus** (10% per other DoT on the mob; owner reversed "no bonus" on Nov 17, starting small).

---

## Rogue: Evade, tested both ways
**Decided Nov 17: A (Evade as damage).** Most players would use it that way. The sim showed A clears pairs faster (19s vs 30s) and gets Boss 1 lower (42% left vs 64%); B died less. The sim now runs A only; B stays in the bot code for comparison runs.

**What is Evade for?** One thing to know first: a mob that walks home heals to full. So an Evade reset throws away all the damage you've done to that mob.

Example: a level 6 Rogue is fighting a crypt skeleton. The skeleton is at half health, the Rogue is at 60%, and Evade is ready.
- **A. Evade as damage:** Evade, then Backstab right away (triple damage, can't miss). The skeleton turns back on you after ~3s, but it's now nearly dead. Evade becomes part of the combo, so it's usually on cooldown when you need to escape.
- **B. Evade as escape:** save it. Keep going with Gouge → Backstab and Stab. Only when health drops low: Evade, Hide, let the skeleton walk home (healed), rest to 80%, and re-open from Hide.

## Settled (Nov 17)
- Necro re-Dreads the big mob when it starts walking back toward you.
- Necro sits as soon as nothing is on it.
- Druid stands and fights at levels 1–2.
- Warrior never runs in the sim.
- Every class rests to 80% before the next pull.
- Rogue uses Evade as damage (A), not as an escape.
- Cleric that almost never dies but kills slowly is fine (owner). Warrior should become the ultimate tank (balance pass).
