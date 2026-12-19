# Gear: everything decided (the items bible)

**Read this before any item, loot or gear-look work, and before Zone 2 gear.** Written by Desk on Dec 18, 2026, at the owner's ask ("I really like the designs we were coming up with ... I don't want that to get lost"). It gathers what was decided in the Nov 27-29 gear chats and what was built since. Before this doc, those decisions were spread over `design.md`, `area-rules.md`, `backlog.md` and `research/gold-and-items.md`, and a few lines had gone stale. Those docs keep the detail and the drawing recipes; this doc is the one place to start. If something here and the game disagree, the game is wrong unless a later owner decision is noted.

Source chats (claude.ai, this Project): "Game item and gold design" (Nov 27), "Phased item visual upgrades" (Nov 27-28), "GitHub connection and character animations" (Nov 28), "Class offhand and necklace designs" (Nov 28), "Character gear design GitHub" (Nov 28-29).

## 1. The big rules (the why)
1. **Gear should feel like something, and be sparse.** No full pink by the end of the first run. Blues are a highlight; pinks are real moments. (owner, Nov 27)
2. **Most players kill a boss once and move on.** Nobody should feel made to farm Zone 1. Each named and boss drops one item. (owner, Nov 27)
3. **Farming comes later, by choice:** harder dungeon tiers drop **stronger versions of the same pinks**, so a player chasing a build goes back for the exact piece. That's the treadmill (vision Q&A, Dec 11): content ends, players don't. (owner, Nov 27)
4. **A look follows power, never rarity colour.** An upgrade never looks plainer than what you had. A Zone 2 blue can outgrow a Zone 1 pink, and should. **A Zone 1 pink must not look like a last-zone pink.** (owner, Nov 27)
5. **Zone 1 starts small and conventional.** Ordinary colours, small real upgrades; bright colours, new shapes, capes and glow are saved for later zones, so gear has room to get extravagant by the end. (owner, Nov 27-28)
6. **Tricks have longevity.** Each pink trick is one of a kind, never shrinks, and can still earn a slot years later. (owner, Nov 27)
7. **Never sell power.** Gold and real money never buy stats; paid extras are bank and bag space and convenience. (design pillars)

## 2. Rarity and the stat budget (v0.119)
- Tiers: junk (to copper), **white** (common), **green** (uncommon), **blue** (rare), **pink** (named and bosses).
- **Budget points = STR + STA + WIS + INT + AC/2**, times the slot weight: weapon and chest 1; head, legs, off-hand and **necklace 0.8**; hands, feet and **ring 0.6**.
- **Zone 1 targets** (at weight 1): **white 2, green 4.5, blue 8, Skeleton King and named pinks 9, Malrec 11.** Order always white < green < blue < Skeleton King < Dungeon 1 named < Malrec. Every new item is checked against its target (about one point either way).
- Stats: STA +3 HP, WIS +3 mana, INT +2% spell damage and healing, AC softens hits. No gear-score gates.
- **Zone 2 note:** each zone needs its own target row (the ITEM2 talk sets it). Rule 4 means a Zone 2 blue should beat a Zone 1 Malrec pink on stats; the old pink stays worth keeping only through its trick.

## 3. Drops (v0.97, v0.119, v0.131)
- Normal mobs drop gear about **1 kill in 30**, mostly white, some green; a blue very rarely (rat tunnel and crypt pay 1.5x).
- Every rare mob drops **its own blue** (Ironshell, the Pale Rat, the Weeping Bride, the Ashen Acolyte).
- **Pinks only from named and bosses**, one pink each, about 1 kill in 4-5 with bad-luck protection (10% to start, +5% per kill without, reset on a drop). **The first kill of each named is always blue or better.**
- **Brother Malrec's chest:** one of his two pinks for your class at random (never a repeat) plus a blue. (Was "pick 1 of 3" at v0.97; changed at v0.131 when pinks were cut to one per boss.)
- The Skeleton King drops his weapon as his pink. Earlier extra pinks were retired from the drop tables but kept for anyone who owns them.
- **Weapons drop by your class's weapon type; armour by gear group** (cloth, leather, chain, plate, plus class groups). A pink or a rare's own item you already own never drops again.
- Loot is personal and goes straight to your bags. Blues and pinks get a light pillar in their colour and a banner.

## 4. Pinks and their tricks (v0.124)
- **Every pink does one small trick on top of its stats.** No new buttons: it tweaks something you already do. Weapons have one trick per class holding them; named items have one trick for everyone, tied to where they drop.
- Zone 1 tricks are tiny (half a second here, 2% there). Examples: the Warrior's Skeleton King sword makes Shield Bash taunt; the Necro's makes Raise Bones come back 10% sooner; Monk Feign Death heals 3%; Malrec's Ranger bow makes Spike Trap snap twice, and the Wizard's Blink leaves a frost puff. Named: the Gnawed Ring heals 2% on rat kills, Greyfang's Ruff stops hurt wolves fleeing, the Prior's Cowl wades 10% faster, the Bellringer's Band makes stuns wear off 20% sooner.
- Shown in pink on the item card; a tiny pink spark (and a log line for heals) when it fires. Data: `TRICKS` in `js/data/items.js`.
- **Longevity:** a trick is never repeated by a later item and never shrinks. Situational tricks (water, stuns, wolves, rats) become real picks in later zones built around those things, so later the choice is "more stats or this trick": a build decision, never a must-have.
- **Harder tiers (later):** the same pink with the same trick, a bit stronger and with more stats (e.g. Bellringer's Band 20% → 30% shorter stuns), and its look follows its power. Backlog card "Dungeon tiers: better versions of named pinks".

## 5. Jewellery (v0.128)
- **One ring and one necklace** (owner: two rings are a chore to manage). Both any class; necklaces lean caster (INT/WIS) or melee (STR/STA).
- **Necklace = the power piece** (weight 0.8, leans into your main stat). **Ring = the trick piece** (weight 0.6, fewer stats), so rings are where old pinks with great tricks live on. (From the WoW / Diablo 4 / RuneScape comparison, Nov 27.)
- **Neither shows on the character** (a necklace would be 1-4 pixels hidden by beards and robes; owner Nov 28: too much going on).

## 6. Weapons
- **One weapon type per class** (Nov 27): staff (Wizard, Necromancer), scepter (Magician, Enchanter), crook (Druid), spear (Shaman), sword (Warrior, Shadow Knight), mace (Cleric, Paladin), rapier (Bard), dagger (Rogue), bow (Ranger). **Monks use no weapons.** Greatsword and axe were cut. **A scythe is saved for a later special drop.**
- Shared types are told apart by class colour: a gem in the class colour from look 2; mace handles in class colour (Cleric pale gold, Paladin blue); the Shadow Knight's sword has a black hilt.
- **Look ladder:** Zone 1 uses looks 1-4 (white 1, green 2, blue and Skeleton King 3, Malrec 4). Look 1 dull iron and wood; 2 steel, a little longer; 3 bright steel and brass, wider; 4 polished, gold, one gem pixel, widest. **Size stops growing at look 4.** From Zone 2 on, weapons step up in **metal** (e.g. blue-black steel with a rune line), then **trim, gems, and finally glow**, so characters stay small and detailed.
- **Named weapons** keep their tier's shape in their maker's colours: Skeleton King bone and violet; Malrec soot iron with an ember edge.
- No weapon = an empty hand; everyone starts bare-handed. Physical hits never glow (only caster staffs and channels do); every weapon type has its own impact on the body, sized by the hit.
- Detail and drawing recipes: `area-rules.md` "Weapon looks" and "Weapons in the hand".

## 7. Armour looks
- **One look step per zone** (v0.142): an item shows its zone's look, so Zone 1 gear reads as Zone 1. Later, a harder dungeon tier of an item can upgrade its look.
- **Zone 1 = colour only, but a real upgrade** (v0.145): washed-out rags become the class's own colour, clearly brighter, plus a gold or class-colour trim on the belt or sash. No new pixels. Calm, not loud: the Bard is wine red with dull gold, the Shadow Knight dark iron with deep red.
- **Rarity** (v0.151): white and green show nothing (rags); **blue shows the zone's look; pink shows the colours of the boss it came from**: Malrec soot and ember, Skeleton King bone, black and violet, the Drowned Prior drowned green, Greyfang silver and ice. Later bosses may share colours, since later looks change the style anyway. High-level players walking around in odd boss colours is meant to be a look the game is known for.
- **Slots that show:** head, chest and weapon; **legs from blue up** (they colour the trousers and boots together: plate darker steel, chain grey with brown boots, leather brown, cloth charcoal; Malrec's legs plain black). **Gloves, boots, rings and necklaces never show** (stats only).
- **The whole-game ladder:** Zone 1 colour and trim → shape changes (hoods, mantles, pauldrons, a hat bobble, a collar, a plume) from Zone 2-3 → **capes** late (CAPE1: a cape slot "maybe in Zone 2 or 3", like shoulders in WoW) → **glow only at the very end**. The body stays 15×18; gear grows the outline (a taller hat, shoulders, a cape) so late characters read bigger.
- Detail: `area-rules.md` "Gear looks by zone".

## 8. Off hands (v0.217)
- **One off-hand type per class, never shared:** Warrior round shield, Paladin heater shield, Shadow Knight plain kite shield (no spikes), Cleric sun buckler, Rogue a second dagger (his own dagger item, drawn with the dagger looks), Ranger quiver, Bard lute (slung on his back in fights), Shaman totem, Wizard orb, Necromancer skull, Druid sprig, Enchanter pendulum (swings as he walks), Magician a big spellbook, Monk a rolled scroll.
- **They climb by power but change less often than weapons** (each change should feel special): Zone 1 white/green = look 1, blue and up = look 2, pink = its boss's colours on look 2. Brighter looks (gold rims, gems, a bright sun on the buckler) are saved for Zone 2 and later.
- Shown only while equipped; the free arm hangs naturally without one. Detail: `area-rules.md` "Off-hand and slot looks".

## 9. Enchanting, dust and the smith
- **Enchanting** (v0.100; +3% per step since Nov 29): every gear item goes +1 to +5, a sure +3% of its stats each step (+15% at +5), no fail or break. Cost: one Enchant Orb plus a growing copper fee, at the gem cutter in Town 1. +3 and +5 glow on the item. **Moving an enchant to a new item of the same slot costs copper**, so a new drop never feels like losing your +4.
- **Orbs** are rare drops (named, rares, chests, Malrec always) or bought for about an hour of copper. The Town 1 wizard gives your first orb and the **Wizard's Orb** (dust to orbs, auto-breakdown up to blue, never pinks).
- **Dust:** unwanted gear breaks down anywhere (white 2, green 5, blue 16, pink 35); 40 dust = 1 orb.
- **The blacksmith (SMITH1, on Code's list, Dec 18):** at his anvil, blues give 20 dust plus their sell price in copper and pinks give 60 dust plus twice their sell price; he won't take white or green. Breaking down in the bags stays as it is, so the trip is a bonus, not a chore.
- **What gold is for (one loop):** forge fees (enchanting, moving enchants), the orb backstop, small extras (teleport orbs later, dyes). Never bank space (that's sold for real money).

## 10. Changed or dropped since the first designs (so nobody brings them back by accident)
- **Repairs and gear wear** (v0.97, 10% per death, repair at the smith) → **replaced by the soul** (Nov 29): death leaves a soul with a small chunk of XP you walk back to. No repairs.
- **XP loss on death** → never came back.
- **Malrec pick 1 of 3** → one random pink of his two plus a blue (v0.131).
- **Two rings** → one ring and a necklace.
- **Necklace showing on the character** → no.
- **Looks by rarity colour** → looks by power and zone (rarity only swaps paint for pinks).
- **Greatsword, axe** → cut. **Scythe** → saved for a special drop.
- **Weapon aura on basic attacks** (v0.157) → switched off (v0.214): no glow on physical hits.
- **A Skeleton King necklace "to give a reason to farm"** → no (rule 2).

## 11. Saved for later (Zone 2 and on)
- **Harder dungeon tiers** with stronger versions of the same pinks (section 4). Needs dungeon tiers, after Zone 2.
- **Zone 2 look steps:** weapon metal (blue-black steel, rune line), off-hand brighter looks, armour shape changes. Capes (CAPE1) in Zone 2 or 3.
- **Recolouring and colour palettes** (vision Q&A, Dec 11): players can recolour their gear, and palettes are hard-to-get unlocks. **Open:** does recolouring override "pinks wear their boss's colours"?
- **Tap a player to see their gear** (vision Q&A, Dec 11).
- **Gear's identity is its shape** (vision Q&A): items may share shapes; that's fine.
- **Teleport orbs**, planned with mounts once the world is bigger.
- **Cosmetic mounts** as a sign someone has played a lot.

## 12. Open for the ITEM2 talk (before Zone 2)
1. **Names:** a pass so every item fits the world and boss drops have their own names (about 105 items today, most already named).
2. **How Zone 1 gear ages when Zone 2 opens:** the Zone 2 target row, and which Zone 1 pieces stay worth wearing (tricks on rings and small slots, by design).
3. **What's worth farming at 15**, and what you keep forever.
4. **Zone 2 pink tricks:** new, never repeating Zone 1's, and a touch bigger than Zone 1's.
5. **Recolouring vs boss colours** (section 11).
