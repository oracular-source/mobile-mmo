# Status: where things are right now

**Read this first.** Updated and copied to the claude.ai Project on every push, so a chat that can't reach GitHub yet still knows the current state. Detail lives in `docs/board.md` (Now has each chat's list, top to bottom).

Each chat edits only its own row of the chats table and adds its own lines under Last shipped; push.sh merges status.md clashes on its own.

**Live version: v0.482** (Dec 14, 2026). Game: https://oracular-source.github.io/mobile-mmo/

**Goal (owner, Nov 30):** this week the owner and his wife play Zone 1 through as often as they can; next week one big Zone 1 pass (music, art, honing), then Zone 1 to friends next week. Release roadmap (friends → closed alpha with a real server → public early access) on the board.

## Five chats: Code, Art 1, Art 2, Sound, Desk (owner, Nov 29; Art split in two late that night)
Build was renamed **Code**; Playtest became **Desk** (notes, ideas, design talks; never touches code). Sound split out of Code (Nov 29 night). Code, Art and Sound only build; long talks move to Desk. A feature needing code and art is done end to end by one chat. Parallel work happens inside a chat with helper agents: **as many as the job needs (owner, Nov 29), and say how many you used.** Push only with `bash tools/push.sh`.

| Chat (start phrase) | Next up (top to bottom) |
| --- | --- |
| **Code** ("Connect to GitHub. Code chat.") — bugs, balance, multiplayer, map, items, mounts code | **v0.482 HB1 (Dec 14):** hitboxes match the drawing (4 px grid: trunks, feet, rails, curved cave walls/pool/sinkhole, colonnade solid, tower/orb/hearth lined up). **Owner to try.** **Next: HB2** (hitboxes read from the drawn pixels for every prop, owner 17:37), then GY1, then UI1. **v0.469:** Marsh beetles cut a third (owner). **v0.462 (Dec 14 16:15):** Marsh glade bigger/open, pond full of life, big beetles cut to 4; DEV mount plays the horse poof (owner). **v0.457 PN1 items 1–3 (Dec 14):** Rogue Backstab from the front (half the from-behind hit; Rogue reaches level 5 ~5 min sooner, whole climb unchanged), multi-hit moves roll each hit, Ironshell + the 5–6 beetles moved to the Marsh (north-west pond glade, Desk's 15:45 layout). **Owner to try.** PN1 items 4–5 fold into UI2/UI1. **Next: HB1 hitboxes**, then GY1, then UI1 (frames decided). Before: **v0.431/v0.435 XP1 (Dec 14):** even levelling (early ~16 min a level, late ~22; was 6 vs 35), Ironshell 7, creek beetles 5–6, more tunnel rats, level 3–4 rats on the graveyard road (grave rat pack removed, owner); pace system `docs/pace.md` for Zone 2. **Owner to feel it in play.** Next: UI1–UI3 (Desk's UI pass cards). Before: **v0.413 loot rarity** (PT3.7) and **v0.408 Necro retune** (PT3.4). Also today: targeting kept as is (PT1.1/PT1.2 closed), multiplayer fixes, group difficulty. **Waiting on owner:** a duo run (judges groups, tests the v0.404 fixes); Necro over-level pulls in play. **Next:** MP1.2 audit, 16 bot-watch clips; PT3.6 mana after the owner's next run. |
| **Art 1** ("Connect to GitHub. Art chat." / "Art 1 chat.") — player characters | **v0.433 ID1 + W5b (Dec 14):** idles back on the 8-direction boar, big rats, Gnawbone (both sides), Ironshell; idles carry on while monsters stroll (the Skeleton King walks holding his head up); Gnawbone's bite eye reads, no flip to his eyeless back view mid-bite. **v0.438–v0.442 (Dec 14):** 7 new spell icons in the game (Starfire, Thornskin, Flame Wall, Warrior Taunt, Clinging Darkness, Grave Shroud, Blood Draw); idles round 2 done (rats and Gnawbone sniff with a nose lift, boar blinks + twirls his tail). **v0.454 ID3 (Dec 14):** Ironshell's feelers sway from the base (take A, base pixel still); Bone Shield icon D (ribcage) in the game. **ID4:** plain beetles sway their feelers too (in the game). **P8 in the game v0.478:** the Warrior (no weapon/shield) faces the way he walks in all 8 directions; fights, riding and armed use today's picture. Owner: "feels really good"; v0.481 fixed the stray shoulder pixels walking north-east/west. **New: Pixel notes** artifact for marking exact pixels (Art chats read it first). **Next:** weapon grips, in-game wiring, attacks one-for-one, then the other 13 classes; owner picks the next 8-direction family (undead / cult / bosses / players). |
| **Art 2** ("Connect to GitHub. Art 2 chat.") — monsters, bosses, mounts, world | **v0.445 the cistern (Dec 14, 1 helper):** new Dungeon 1 floor 2 room (pool, 2 drowned-dead packs, face-down dead rise as you near). v0.449: the waiting dead rise from what we have (corpses out of the water, skeleton from a bone heap). v0.452: walk in and all six rise at once (one ambush). **Waiting on owner:** a run through it. RF1 roofs OK'd (fade like trees; back wall line rule). **TB1 drafts (Dec 14):** building audit (bank, tower, stable, well read wrong; the rest read), size lineup, Town 1 layouts filmed in the game: B, C (v0.467), owner picked the in-between (today's cozy ring + B's street); round 3 natural pass v0.477. **Waiting on owner:** cistern run; notes on round 3 (one more pass expected), then the building redraw. **Next:** TB1 build once picked, then FL1 flames in depth order, RS1, ED1, living world, pet spacing, crypt bats. |
| **Sound** ("Connect to GitHub. Sound chat.") — sound effects, music, ambience | **S15b (v0.480):** Marsh bubbles rarer, only where you hear the pop, no silent ripples in that pond; six frogs (was ten); water splash a touch quieter. **S15 (v0.474):** creek babble off (running water gets its own pass next, S16); marsh gas bubbles you see pop in the Marsh pond, ten frogs round it. **Waiting on owner:** the Marsh clips on the Sound showcase. **Next:** S16 running water, then Z1 step 4. **S13c (v0.466):** the demon chant is in the game (deep choir lead-in, then mutter into a low choir as Malrec's eye rises; `sfxDemonChant`); moths quieter; banker coin flip only. Earlier today: orb hum comes and goes with a long tail, reach levels, splash. Owner approved all of it (16:46). **Next:** the rest of Z1 step 4 (a cue for every monster/boss move). Backlog: the chant returns with each demon piece (next: the mouth laughing). |
| **Desk** ("Connect to GitHub. Desk chat.") — owner's notes, ideas, design talks, what's waiting on him, watches every lane's queue | **Dec 14 17:40: TU1 tutorial script drafted** (review page "Wizard tutorial script"; `docs/tutorial-script.md`). **Waiting on owner:** 9 questions on the page; then Code builds TU1 after Phase A. Owner: Art 1 goes on to the other player characters after the Warrior. **Dec 14: Dungeon 1 route decided** (review page "Dungeon 1 route review"): the only rushed stretch is Prior → stairs → Bellringer with no packs; owner picked **the cistern** on floor 2 between the stairs and the foundry: 2 packs of the Prior's drowned dead round a shallow pool, some lying face down that stand up as you near, no chest, rest of the route unchanged → **Art 2 card PT4(2), unblocked** (Code helper for the wake-up). **Zone 1 polish audit done (Dec 14, 4 helpers):** 83 spots left after Art 2's roofs, 3 causes (flames on top → FL1, flat props → RF2, whole-tile collision → HB1) + 22 one-offs; owner answered (14:31) → **Code HB1** (hitboxes; trees trunk-only + hidden wall lines at dense edges; buildings fade but stop you at the back wall), **Art 2 FL1, RF2, ED1** (edges read as edges: no mirrored fake ground, e.g. chapel's far north, the upside-down cave; plus the one-offs). Owner on the bank picture: the bank reads as a stone shed → **Art 2 TB1** buildings love pass + Town 1 layout takes (open to a new layout). **Owner's play notes (Dec 13 night)** → Code PN1 (Rogue Backstab at level 1, each hit of a multi-hit rolls, Ironshell across the river, smoother/wider zoom, slimmer bars), Art 1 idle notes, Art 2 RS1 + zone entrances in ED1, backlog (boar cave boss, water that drags you). **Top frames decided (Dec 14 15:20, UI rounds 9–11):** slim iron frames, 32 px portraits on the left both sides, percents beside the bars (no raw numbers), big cast bar with the attack name, 2 rows of buffs (debuffs first, red edge) → **Code UI1 unblocked**. **Desk next:** the progression plan. Was: UI round 9 on the top frames (owner, Dec 14 14:35: portrait/bars/target frame felt clunky, slimmer, maybe percentages; Code UI1 frames on hold until then), then the progression plan. **Waiting on the owner:** Code's XP curve pick (XP1 round 2), coworker's and Elijah's notes. Earlier: **Dec 13:** Zone 1 finish line written (`docs/zone1-finish.md`: everything incl. the love pass is Zone 1, phases A fix/tune → B first hour → C love pass → D final walk); TU1 wizard tutorial card; changelog page; group difficulty decided. **Desk next:** TU1 design with the owner, modern UI research, Zone 1 polish audit, Dungeon 1 route review, progression plan alongside. **TU1 round 2 answered (Dec 13 22:34):** Seeing Stone, town tour, junk to Marrow, skip gives an enchanted ring, level 10 chime-in, mutters + voice blip on tap. **Owner (Dec 13): no playtests for a while, wants a batch of work in first** (lanes: don't wait on a duo run). **Round 3 (22:39):** townsfolk talk only when tapped (panel + voice blip, no mutters); campfires = skill swaps + respawn, on the minimap, no buff; gems from any monster, 1–2 tiers, gold math pass. **UI pass picks (Dec 13 23:00):** take C Grave-iron in greys (no teal), see-through chat, red quest icon, Pick next/Auto stay small with icons, item pictures (Art IC1), 4-button Menu, tap-then-tap spells, soul marker, auto-loot default everything. **UI pass approved (Dec 13 23:55, 8 rounds):** build cards Code UI1 (HUD + frames), UI2 (menus, bags, loot, comforts), UI3 (PC); mock-ups `docs/research/ui-mockups/`. **Desk next (new chat):** Zone 1 polish audit, Dungeon 1 route review, progression plan. **Waiting on the owner:** coworker's notes (not sent yet), Elijah's notes. |

## Last shipped (Nov 28–30)
- Desk Dec 14: wizard tutorial script drafted (TU1, every line + tap lines, 9 questions); no game change
- v0.482 Code: HB1 hitboxes that match the drawing (trunks, feet, rails, curved walls, colonnade; 2 helpers)
- v0.480 Sound: Marsh bubbles rarer, each one heard, no silent ripples there; six Marsh frogs; quieter water splash (S15b)
- v0.474 Sound: creek babble off; bubbles pop in the Marsh pond; ten frogs round it (S15)
- v0.481 Art 1: P8 north-east/west heads fixed (no stray shoulder pixels); Pixel notes tool
- v0.478 Art 1: P8 the Warrior faces the way he walks, 8 directions (no weapon/shield)
- Art 1 Dec 14: P8 pilot round 3: shield turns with him (draft)
- v0.469 Code: Marsh beetles cut a third (11 → 7) (owner)
- v0.471 Sound: no more creek bubbling from the Marsh and north-east ponds; brook a bit less often (S14)
- Art 1 Dec 14: P8 pilot round 2: 8 drawn views, arm down unarmed (draft)
- v0.466 Sound: the demon chant in the game (deep choir lead-in, mutter into choir as the eye rises); quieter moths; coin flip without the catch (S13c)
- v0.462 Code: Marsh glade bigger and livelier, 4 big beetles; DEV mount plays the horse poof
- Art 1 Dec 14: P8 pilot: Warrior in 8 directions, stand + walk (draft, no game change)
- v0.461 Art 1: ID4 plain beetles sway their feelers (idle)
- v0.459 Art 2: cistern rises redone (skeleton death backwards, corpses out of a hole in the stone) (owner)
- v0.457 Code: PN1 1–3: Rogue Backstab from the front (half hit), multi-hit moves roll each hit, Ironshell and the 5–6 beetles moved to the Marsh
- v0.452 Art 2: cistern ambush: walk in and all six dead rise together (owner)
- v0.460 Sound: orb hum fades on a long tail; demon chant A+C mixes on the Sound showcase (S13b)
- v0.456 Sound: orb hum comes and goes, quieter orb and moths; demon chant takes on the Sound showcase (S13)
- v0.452 Sound: wetter splash, orb hum halved, campfires on close, moths a faint steady buzz (S12b)
- v0.449 Art 2: cistern ambush from existing pieces (corpses claw up out of the pool, skeleton reassembles from bones); lying art cut (owner)
- Art 1 Dec 14: ID4 plain beetle feeler sway draft (no game change)
- v0.454 Art 1: Ironshell's feelers sway from the base (ID3 take A); Bone Shield icon D (ribcage)
- Art 1 Dec 14: ID3 round 2 (take A, left feeler's base steady; no game change)
- v0.448 Sound: 5 reach levels for every placed sound, wizard's orb hum, splash B, Dungeon 1 drip C, deer crash into the brush (S12)
- Desk Dec 14: top frames decided after UI rounds 9–11 (1 research helper) → Code UI1 spec; no game change
- v0.445 Art 2: the cistern on Dungeon 1 floor 2 (pool, 2 drowned-dead packs, face-down dead that rise) (PT4(2))
- Art 1 Dec 14: ID3 Ironshell whole-feeler idle draft (takes A/B; no game change)
- v0.442 Art 1: Gnawbone sniff = nose lift (no flash); boar idle = blink + tail twirl (ID2 done)
- v0.441 Sound: one-sound-at-a-time clips, splash + Dungeon 1 drip takes on the Sound showcase; deer bound into the trees (soft thuds), horses lift their heads to snort (S11b)
- Desk Dec 14: UI round 9 top-frame takes A/B/C on a review page (1 research helper); no game change
- v0.439 Art 1: Thornskin icon; big rat/Pale Rat sniff = snout bob (no flash); boar idle tail only (ID2)
- v0.438 Art 1: 6 new spell icons (Starfire, Flame Wall, Warrior Taunt, Clinging Darkness, Grave Shroud, Blood Draw); Thornskin/Bone Shield round 2 drafts
- Art 1 Dec 14: new spell icons round 1 draft (8 spells, 2 takes each; 2 helpers; no game change)
- Desk Dec 14: Zone 1 polish audit (4 helpers): 83 rough spots, 3 causes (flames, flat props, whole-tile collision), review page; no game change
- v0.433 Art 1: idles back on the 8-direction animals, idles carry over strolls (King keeps his head up), Gnawbone bite eye (ID1, W5b)
- v0.432 Art 2: roofs you pass behind (19 building/prop kinds sorted with characters, fade when you're behind) (RF1)
- v0.434 Sound: love pass 1 clips with real sound on the Sound showcase (tools/showcase/film_sound.py); cave fish swirl at most every 5 s; wall dirt easier to see
- v0.430 Sound: love pass 1, every sound on what you see (drips land with the drops, wall dirt, campfire sparks, deer/horse hooves, splashes, King's head pop, moths everywhere, whispers from cultists; cut random owl, woodpecker, raven, crypt drips, wolf eyes; ghostly fallen bell)
- Desk Dec 14: Dungeon 1 route decided (the cistern: 2 drowned-dead packs between the Prior and the Bellringer) → Art 2 PT4(2); no game change
- v0.428 Art 1: boar, rats, Gnawbone, beetles in 8 directions; Old Scar's rend faces you (W5)
- v0.435 Code: grave rats removed, level 3–4 rats on the Crossroads' graveyard road (owner)
- v0.431 Code: even levelling (XP1: new level curve, more early packs, Ironshell 7, creek beetles 5–6)
- Code Dec 14: XP1 round 2, 3 evened-out level curves simmed (no game change)
- v0.427 Art 2: Greyfang's Tooth is a necklace (save step 16); item pictures approved + exported (IC1)
- Desk Dec 13: UI pass approved after 8 rounds; Code cards UI1 (HUD + frames), UI2 (menus, bags, loot, comforts), UI3 (PC); mock-ups in docs/research/ui-mockups; Code card XP1 (XP pace check); no game change
- Code Dec 13 night: XP1 pace math + 3 curve options simmed (no game change)
- Art 1 Dec 13: 8-direction pass round 8 draft (Gnawbone chin; 1 helper; no game change)
- v0.419 Art 2: Ironshell's shed shell removed (owner)
- Art 1 Dec 13: 8-direction pass round 7 draft (Gnawbone side head, beetle model sheets + up-diagonal pincers; 2 helpers; no game change)
- v0.415 Art 2: two gaps into Ironshell's glade, his old shell on its back, Town 1 well love pass (PT5)
- Desk Dec 13: owner's UI picks (take C in greys, 12 answers) saved; Art card IC1 item pictures; no game change
- v0.414 Art 2: two gaps into Ironshell's glade, his old shell on its back, Town 1 well love pass (PT5)
- Desk Dec 13: UI pass research (screen audit, how other games do it, 3 look takes; 3 helpers) on a review page; no game change
- Art 1 Dec 13: 8-direction pass round 6 draft (Gnawbone face, big rat bites, beetle diagonal heads; 2 helpers; no game change)
- Sound Dec 13 night: ambience round 3 + level pass (beds off, rabbits into the trees, smith/banker timed sounds, levels evened, louder overall)
- Desk Dec 13: TU1 round 3 (tour order, talk only when tapped, campfires on the minimap), campfire and gem calls on the backlog; no game change
- v0.409 Art 2: smith's forge fire burns on coals inside its hearth (SM1)
- Desk Dec 13: TU1 round 2 answers (Seeing Stone, town tour, skip, level 10 chime-in, mutters, voice blip); campfire + gem ideas to backlog; playtests paused (owner); no game change
- v0.407 Art 2: new app icon (Malrec's eye in his hood) and name Oren's Eye (working name)
- Art 1 Dec 13: 8-direction pass round 5 draft (Gnawbone, big rat bites, small rat ears, beetles; 3 helpers; no game change)
- Desk Dec 13: owner note → Art 2 card SM1 (smith's forge fire reads as flames on bare stone); no game change
- v0.413 Code: loot rarity pass (fewer blues/pinks, ~2–3 blues an hour; more whites and junk)
- v0.408 Code: Necro retune (Lifetap heals less, skeletons a bit softer)
- Code Dec 13: owner keeps targeting settings as they are (PT1.1 closed); no game change
- v0.404 Code: multiplayer: a guest's Phantasm pulls host monsters; monsters chase a guest's pet that holds them
- v0.403 Art 2: crypt coffin candle removed (owner); icon round 2 drafts A1–A4 on the Art 2 showcase
- Art 1 Dec 13: 8-direction pass round 4 draft (wolf teeth, boar, big rats model sheet, Gnawbone teeth, beetles; 4 helpers; no game change)
- v0.401 Code: Alt combos for spell and pet keys (PC)
- v0.400 Art 2: Gnawbone's nest out in the middle of his den (reach it from any side); crypt robber's candle stands on the coffin lid
- v0.399 Code: group difficulty (+90% health, +30% damage per extra player; XP shares retuned)
- v0.398 Code: named monsters hit 20% harder (on top of +50% health)
- Desk Dec 13: Zone 1 finish line (everything into Zone 1, 4 phases; `docs/zone1-finish.md`) + TU1 wizard tutorial card; no game change
- Art 1 Dec 13: 8-direction pass round 3 draft (wolf teeth, boar, big rats, Gnawbone, beetles; 4 helpers; no game change); rule: research pixel art after 2-3 failed passes (technique, not design)
- v0.396 Art 2: idle motion done: boar ears + tail, Prior's even lantern swing; idle loops switch off by themselves if a monster's picture is redrawn
- v0.395 Sound: ambience round 2 (all sound louder, real fire crackle, squeakier bats, chapel pond fish, dog redrawn; cuts per owner)
- v0.394 Code: PT3 part 2 (named +50% HP, fewer paws, quest side marker, spell text, item level, teammates on the map, jump fix)
- Art 1 Dec 13: 8-direction pass round 2 draft (wolf side teeth, boar, big rats, Gnawbone, beetles; 4 helpers; no game change)
- v0.389 Code: loot never lost to full bags (waits for a free square; DEV Give item by name); group mid-fight regen fixed
- Art 2 Dec 13: drafts: Drowned Prior slow floating lantern swing, boar ear wiggle + small dip (no game change)
- v0.386 Code: Fireball 2 s cast, 16 mana, ~60% more damage; Pyroblast is the long double-strength hit at 14, Living Bomb scaled to match
- Desk Dec 13: full changelog page (`changelog.html`, back to Nov 28) linked from "What's new" as "All updates"
- Desk Dec 13 (owner asked): "What's new" changelog on the start screen (last 4 update days, plain player words)
- Art 1 Dec 13: 8-direction pass round 1 draft (boar, rats, Gnawbone, beetles, Ironshell, Old Scar rend, wolf teeth; 5 helpers; no game change)
- Art 2 Dec 13: boar idle round 5 draft (head tilts nose-down to sniff; no game change)
- v0.383 Art 2: Drowned Prior's chest seal gone (every picture), idle lantern swing and drip cut
- Desk Dec 13: duo playthrough notes → Code PT3 (17 items, ordered), Art 2 PT4, 7 backlog ideas; no game change
- v0.382 Art 1: wolves (blight wolf, Old Scar, Greyfang) run in 8 directions and bite side/front/back by where you are
- v0.381 Sound: ambience in the game (placed sounds and zones, critter sounds, a dog by the smith, Ambience slider)
- v0.379 Art 2: Drowned Prior's idle looks one way and back (one-eyed glance cut); boar idle round 4 draft (head down, sniffs the ground)
- Art 1 Dec 13: round 4b: Greyfang's near front leg in front of the far one, small step on the lunge (no game change)
- Art 1 Dec 13: wolf pilot round 4 (Old Scar blind eye always his right, Greyfang lunge front foot forward; no game change)
- Sound Dec 11: ambience soundboard (all 9 Zone 1 areas, three takes; no game change)
- v0.373 Art 2: Drowned Prior's eye glance fixed (sockets stay, only the glow moves)
- v0.373 Art 2: Old Gnawbone idles; his bone is gone from every picture
- v0.370 Code: Feign Death per class (Necro Grave Shroud, Shadow Knight Blood Draw; Monk keeps true Feign, Paladin keeps Lay on Hands)
- v0.369 Art 2: idle motion in the game for 7 monsters (rats, Ironshell, Bellringer, Prior, Skeleton King head pop, Bride); Gnawbone and boar round 3 drafts
- Art 1 Dec 11: round 3b approved; 3d: blight wolf/Old Scar longer side face (no game change)
- Art 1 Dec 11: Greyfang locked in (owner); round 3c: his bite's front leg pounces forward (no game change)
- Art 1 Dec 11: wolf pilot round 3b (slimmer down-diagonal faces for the blight wolf and Old Scar; no game change)
- Art 1 Dec 11: wolf pilot round 3 draft (blight wolf, Old Scar, Greyfang; 2 helpers; Art lane showcase, no game change)
- Art 2 Dec 11: idle motion round 2 (Gnawbone clean tail + sniff, boar back breath, Ironshell feelers, Bellringer blink, Prior lantern/eyes/jaw fix, Skeleton King head scratch vs head pop, Bride tatters + tear); no game change
- Art 2 Dec 11: Malrec done (owner approved); idle motion draft for 9 big creatures on the Art 2 showcase (no game change)
- v0.365 Art 2: Malrec casting sleeves 3 px shorter
- Sound Dec 11: spell sounds round 6 picks in the game (fire flame lick, fire helpful warm flare, louder Shadow); spell sounds done for Zone 1
- v0.362 Desk (owner asked): PC tab-targeting: Tab reaches every monster on screen in sight, no bouncing, Shift+Tab back, Tab/Enter leave the chat box
- Desk Dec 10: Fireball card FB1 for Code (owner picked the quicker cast: 2.0 s, more damage, a bit cheaper; the long double hit becomes the level 14 skill tree branch); no game change
- v0.361 Desk (owner's friend's report): teammates see your totem, ground circles, Spike Traps and Phantasm copy; new Code card MP1 (a guest's Phantasm doesn't pull host monsters; audit of what else teammates can't see)
- v0.360 Art 2: Malrec casting sleeves grow from his shoulders, gold hem moves with the cuff
- v0.358 Art 2: Malrec casting sleeves raised just a bit (round 5 approved otherwise)
- v0.357 Code: B2 batched balance pass (unlock order, Flame Wall replaces Gate, 5 new spells, 2 cuts, mana by role, aggro by level, Wolfwood/Chapel packs + Chapel XP, new-spell glow, balance pass)
- v0.355 Art 2: Malrec round 5: crook lands on you, vestment sleeve lift + squint + lantern glow while casting, softer vein roots
- Sound Dec 7: spell sounds round 6 soundboard (fire attack + helpful takes, louder Shadow; no game change)
- Desk Dec 7: board cleanup (166 KB → 70 KB), nothing deleted; no game change
- Sound Dec 7: spell motion by kind + frost shards + new helpful sounds (arcane chord, Shadow rise, frost chimes, nature leafier) in the game
- Art 1 Dec 6: wolf pilot draft (diagonal walks + front/back bites for the 3 wolves, 3 helper agents; Art lane showcase, no game change)
- v0.351 Art 2: Malrec round 4: slower swing that never flips, 3 casting tell takes (?mcast=a|b|c), finale eye ends on you and holds, darker vein roots
- Sound Dec 6: spell sounds round 5 soundboard (per-kind motion, frost takes, helpful takes; no game change)
- Sound: spell sounds back in the game (faint steady hum, fire crackle, arcane shimmer, Shadow hollow pulse, even levels); crunch off everywhere
- v0.346 Art 2: Malrec round 3: staff shows in the swing and swings over the top by itself, cast arm wiggle, staff rises slowly with the light, finale eye veins hang and drip
- v0.344 Code: softer target ring (old size, solid, 60% opacity)
- v0.343 Art 1: monsters keep facing the way they run (no side-on slide with frozen legs when catching up; up/down vs sideways more forgiving)
- v0.341 Art 2: Malrec round 2: arms down, staff floats and swings on its own, eye follows it; staff on the floor while he prays; finale eye looks you/Bellringer/Prior/you, veins + drip
- v0.340 Code: solid target ring + sky-blue ally ring; "When my target dies" setting replaces 1st hit
- v0.339 Code: monsters need line of sight to notice you (no aggro through walls)
- Sound Dec 6: spell sounds round 4: cracklier fire, lower Shadow S3 (no game change)
- v0.336 Art 2: Zone 1 map fixes (M1) + Malrec 0e draft: floating staff, raised empty sleeve, eye summons, lantern on the floor
- v0.336 Code: groups get tougher monsters, not more (health/damage per player, pack-only extras from 3 players, boss adds fixed)
- Sound Dec 6: spell sounds round 3 (owner locked way 4 + A1): punchier fire and softer Shadow takes (no game change)
- v0.334 Code: bug batch (boss adds in groups, soul on level jump, Phantasm vs casts, Mez toggle, pet orders on mezzed mobs, Break charm, finale carpet, risen-dead cap)
- v0.333 Art 1: monsters turn front/back in the real game (pictures file was never loaded since v0.302); check.py catches unlisted game files
- Sound Dec 6: spell sounds round 2 (owner picked C): smoothing, even levels, fire crackle and arcane takes on the Sound showcase (no game change)
- Sound Dec 6: spell-sound soundboard, 5 takes on the Sound showcase (no game change)
- Desk Dec 6 (later): skill pace, kit changes, mana by role, aggro by level decided → Code card B2; mounted combat note to backlog
- Desk Dec 6: board reordered, bugs first (Code order block, map fixes to Art 2 M1, Art 1 starts W3); no game change
- Desk Dec 2: owner's Enchanter run notes → Code P2, P3, backlog (no game change)
- Desk Dec 1: owner's first two-player run notes → Code P1, Art 1 W3 (no game change)
- v0.330 Desk (owner, option A): every class's standing/walking picture drawn mirrored (they read as facing left: shading and hair trailed the wrong way); attack/cast poses unchanged, so the weapon swaps hands when you attack. `WALK_FLIP` in js/render.js, 1 = undo
- v0.329 Desk (owner asked for a quick fix): Shaman's eyes centred (his right eye hid in his hood's shadow, so walking right he looked like he faced left); 2 pixels, every frame incl. casts
- v0.327 Desk (owner's call): the Prior's room flood back to a 40% slow; the finale keeps its 50%
- v0.325 Art 2: Malrec's lantern dark while he prays, light fades up as the eye opens; next: open robe + floating staff (0e)
- v0.324 Art 2: Malrec death take A baked in; entrance light wakes with the eye
- v0.323 Art 2: Malrec death takes A/B (B default, ?mdeath=a), walking lantern sway, entrance eye opens before the light
- v0.322 Code: finale water slows 50%; the returning Bellringer and Prior at 75% health and damage (was 50%/75%)
- v0.319 Art 2: Malrec's one white eye (opens on the rise, leaves at death), hollow sleeves, floating lantern (no chain)
- v0.320 Code: the finale water fills the whole sanctum at once (3 s pour, was a 60 s rise); sim switch --wade-finale
- v0.319 Code: Rogue vs adds: Stab's second dagger hits a weaker enemy beside you; Evade with 2+ on you makes them brawl
- v0.318 Code: Bard's damage song +25% (King ~2.5 min instead of 3+); Throwing Knife bounces to 2 nearby fighting mobs
- v0.317 Code: flood water slows 25% (was 40%); kill the Prior first and the finale water drains
- v0.315 sound: spell cast sounds switched off (too much); kept for a soundboard test
- v0.314 Code: the sanctum carpet sinks under the finale water
- v0.313 Art 2: Malrec swing hold fixed, Candle Wake straight-up staff, bigger veinier eye, his death pays out after the finale
- v0.312 sound: spell casts by school (rising hum while casting, a release per school, every spell its own pitch)
- v0.311 Code: Malrec's finale floods the whole room (no dry ring); robes stay on the floor
- v0.310 Code: Malrec's finale water stays after the win (rise, slow and drag already in)
- v0.309 sound: loot picks (silver bell blue, loot after the death cry, crunch Soft)
- v0.308 Art 2: Malrec in the game (new body, dark praying entrance, robes stay) + finale demon souls and the watching eye
- v0.306 Art 1: Gnawbone's side tail swings, Old Scar's good red eye facing left, straight beetle pincers from the side
- v0.305 sound: loot round 4 (rarity sound only for blue/pink gear, old blue tune back, light crunch on, sound archive)
- v0.304 Art 1: front/back views in the game for wolves, boar, every rat and the beetles (owner's draft notes fixed)
- v0.303 Code: horse poof smaller, no sneak peeks, stays put so you ride out of it
- v0.300 sound: loot round 3 (plain gear silent, one sound per drop, loot timer, new item sounds) + crunch A/B
- v0.302 Art 2: Malrec swing timing (quick lift, long hold, smack down)
- v0.300 Art 2: Malrec swing drafts: target just gets bonked (no knock-back), lantern trails clear of the target's head
- v0.299 Code: horse summon is a big white cartoon poof; horse price 12,000
- v0.297 Art 1: front/back views draft for wolves, boar, every rat and the beetles (not in the game yet)
- v0.296 Art 2: Malrec swing back edge tapered; finale decided (two demon souls, a watching eye, the flood slows you)
- v0.295 Code: Gnawbone's rats frail (casters can win), Sanctuary/Bone Pair/Twin Plague tuned; the wizard sells the first horse after Malrec; teammate jump (testing)
- v0.293 sound: loot round 2 (coins on buy/sell only, one at a time, heavenly orb, bell chimes) + volume sliders
- v0.292 Art 2: Malrec draft fixes (walk bob, sigil off, swing shoulder in, Candle Wake eyes only); finale idea to backlog
- v0.291 Art 1: Skeleton King keeps his sword up while the bats fly home (death take 2 approved)
- v0.290 Art 1: Skeleton King's death take 2 (sword up, crumbles into his cape, skull breaks up step by step, crown left)
- v0.288 Art 2: Malrec pass draft (bigger body, swing, casts, Candle Wake, entrance takes, death); 14 questions on the Art 2 showcase
- v0.287 Art 1: Skeleton King's death: one last flail, then he crumbles (sword and crown left beside the bones); crown jewels
- v0.286 sound: loot sounds (coins, a ping per item type, blue and pink chimes)
- v0.285 Art 1: Skeleton King head held lower; death: bats fly back, then he falls headless with the head dropping beside him
- v0.284 Art 2: horse front/back touch-ups (riders' legs short and connected, back legs facing you, Monk/Shaman backs)
- v0.283 Art 2: horse north/south views in the game (mount + paddock), no saddle front/back, riders' backs from your picture
- v0.282 sound: each kind of cultist (and the chapel bosses) has its own tone of the cultist voice
- v0.280 sound: monster sounds round 2 (every Zone 1 family: notice, attack, death; bosses lower)
- v0.279 Art 1: Skeleton King's real fight (head off, bats by group size, head held high, death sequence); boss adds scale with group size
- v0.277 Code: spell glow grows more slowly (brightest at level 50, room for more later)
- v0.276 Art 2: horse back view take 2 (space between the legs, short rider legs from behind)
- v0.275 sound: warning ding dropped (owner: each monster's notice sound is its warning); next: each monster family's own attack sound
- v0.274 Art 2 round 1: horse north/south views draft (front/back, all coats, riders both ways, turning mock-up); Art 2 lane showcase opened
- v0.273 Code: spells grow with level (cast glow/bolts by current mana cost); guests see boar charge, Greyfang howl, monster moves; guest Garrote interrupts
- v0.272 sound: warning ding drafts (4 takes on the Sound showcase, not in the game yet); slow fade-ins no longer cut short
- v0.270 Art round: Skeleton King head/bats draft, one death fall for everyone (soul rises from the body), Greyfang bites in place, every soul kept + first-soul line + soul by names, showcase questions under clips
- v0.268 sound: monster sounds round 1 (rats, wolves, skeletons notice you and die); other players' hits audible again
- v0.269 Code night batch: spell detail card + docs/spells.md, spells hidden until learned / auto-placed on the bar, Freeze interrupts casts, faster Gnawbone rats, guest wind-ups, Firefox looks, push.sh version + status.md clash fixes
- v0.266 sound: hits done (last pass: blunt into phone range); next monster sounds
- v0.265 sound round 5: fist crit rebuilt, blunt crit ring faint, climbing hits removed
- v0.264 sound round 4: blade slice, lighter blunt, crits reworked
- v0.263 Firefox black ground, real fix: big off-screen canvases kept on the CPU when Firefox's graphics card path fails
- v0.261 sound round 3: take B picked; blade/blunt/fist distinct, less echo, shimmering crit ring
- v0.259 sound round 2: hits rebuilt in code (blade/blunt/fist), taps silent; showcase take A (recorded CC0) vs B
- v0.258 Firefox black ground fixed: drawing falls back when the browser drops written pixels
- v0.256 starter sounds (Sound chat): hit, crit, getting hit, can't-do-that, tap; Settings → Sound
- v0.255 phone: spell grid and Sit both halfway down (120 px), still lined up; game pushes retry instead of losing the race
- v0.252 spell grid's bottom row lines up with the bottom of Sit (phone and PC)
- v0.251 pet control bar (tap a pet's portrait to order just that pet, All button), PC pet hotkeys Shift+1–6, Enchanter's sword fights beside a charmed mob
- v0.250 Z key sits and stands on PC
- v0.248 Firefox ground fix (canvas privacy protection made the ground black), PC spell keys (Settings → Keyboard & mouse → Spell keys), bola with one rope
- v0.249 summons (Raise Bones, elementals, Animate Blade, Phantasm) raised with a quick up-and-down shake, no longer like a buff
- v0.247 Art round: Greyfang rears and springs in (short neck); casts: offensive fast shake–hold–shake, defensive raised slow shake + glow pulse, area spells aimed; casting off hand one pixel on the sleeve; crook glow on the hook tip; robed classes punch with sleeves; Monk moves live (Feign Death breathes, Still Water still, Crane Kick two kicks), real multi-hits for Flurry/Hundred Fists/Whirling Flurry/Crane Kick
- v0.246 Ranger throws (owner's notes): rock hit marker that grows with the hit, Volley 4 rocks, bola without flicker wrapping the whole body
- v0.245 resume where you left off (each character comes back where it was; dungeons → the door outside); PC pass: HUD scales on big screens, mouse wheel zoom, arrows walk properly, Esc/C/M, Settings → Keyboard & mouse
- v0.244 Ranger starts bare (bare Volley throws rocks, Ensnaring Shot a bola); final balance pass round 1: Wizard evened out (4.1 h), Shaman INT 1.5, mixed level 10+ picks tested (all win), Cleric/SK/Necro pick tweaks, bots restack DoTs
- v0.243 Art round: Greyfang bites your whole head; casts hold by spell type (aim + wobble, raised + shake); open palm on an empty off hand; Magician scepter straight at 45°; Druid crook hook forward; one shared bare-hand punch set (Rogue uppercut, Monk scroll cross); Monk moves draft
- v0.242 Art round: Greyfang bites your face, Stab numbers land on the blows, Cleric/Shaman boots step 2 px, no CRIT! word; drafts `?cast` (cast hold) and `?punch` (Rogue one-two, Monk combo)
- v0.241 the wizard's quest line: 5 steps (boss + side task), turned in at the orb, map marker
- v0.240 Settings → Auto on rooted mobs (Hit them / Wait); Auto waits on sleeping mobs and resumes when they wake
- v0.240 Art round: Rogue lift with no spin + impact on the second Stab hit, shared melee stance in for real and wider (Warrior/SK planted), Greyfang bites from in front, bold crits with no "!", corpse hands in the game with a near-black pit
- v0.239 Auto waits after you sleep/root a mob (press an attack to resume); Smite Undead and Turn Undead work on any mob
- v0.238 Rogue Stab hits twice (half damage each, same total)
- v0.237 Art round: Rogue main dagger forward + diagonal down stab, Paladin legs planted, Greyfang hind feet down, numbers wait for the bolt (crit bolts bigger); drafts `?stance`, corpse hands at real size
- v0.236 Art round: Cleric swat real, Paladin smash level, Rogue hands swapped, Greyfang neck bite, boar/blight wolf deaths, Prior's warm upright lantern, spell bolts from the staff; corpse hands draft (`?hands`)
- v0.235 the Wizard's Orb: learn enchanting from the wizard, top-bar orb with auto-disenchant and Make orb, dust counter, +3% enchant steps
- v0.234 Journal: drops by name, tap for the item card; Next line removed
- v0.233 map: drag, pinch-zoom, layers, marker hook 
- v0.232 Journal collection log, next-unlock preview, smooth flood
- v0.231 beetle shells pay more (sell for 8, always drop)
- v0.230 Drowned Prior swings his lantern overhead onto you
- v0.229 Art round 2 (owner's v0.226 notes: skeleton swords, Greyfang bite, Old Scar, Prior's arm; weapons tilt as straight lines; Rogue reverse-grip stab, slower; deaths: Gnawbone head, wolves whole, jaws and eyes shut, corpse sinks)
- v0.228 Stab back to one hit (held for Art) · v0.227 Rogue Stab hits twice, Rogue bot fixes, sim kite fix · v0.226 Art round (enemy gap + lunge, melee reach counts monster size: fixes Gnawbone unreachable by melee; weapons lean not bend; Rogue double stab; deaths pass)
- v0.224 enemy attacks fixed (big enemies stop by size, Malrec staff swing, left-facing twitch) · v0.223 mounts build (new horses in the paddock, stable and DEV mount; every class rides with its approved seat) · v0.222 Shadow Knight hacks down · v0.221 Ironshell's glade · v0.220 Magician's staff clears his hat · v0.219 named rares + 30-min blue cooldown · v0.218 item levels · v0.217 gear looks (off hands, legs) · v0.216 DEV mount stirrup · v0.215 enemy animation round
- Docs (Nov 28): board slimmed (351 KB → 56 KB): idea backlog moved to `docs/backlog.md`, history to `docs/archive.md`; `tools/push.sh` safe push.

## Showcases
- Each area of work keeps its own showcase page (`tools/showcase/lane.py <lane>`, slugs in `tools/showcase/lanes.json`; Character, Mounts and Animation have one; Mounts' v0.223 round approved, others get one on their next clip). Send the owner that page's link.
- Working showcase = full archive ("Ashfen Hollow working showcase"); public showcase = curated reel ("Ashfen Hollow"). Showcase video draft 1 waits for owner notes.

## Open owner decisions
- Decided Nov 29 (Desk): no casting while moving; pet control bar built now (Code 0b); death = soul you walk back to, no repairs (Art 1c). Still open: new spells auto-fill the bar; spellbook drag-and-drop in the UI pass. Quest line built (v0.241): tune `QUEST_XP` after the timed run.
- Name: **Oren's Eye** in the game since v0.406 (owner, Dec 13; was leaning Oren's Heart) (owner, Nov 29; quick web check clean, keep the Oren spelling, Oryn is crowded; trademark search before final); wants short, punchy, soft-sounding (twist idea: the demon is really a god training players for a war). Hunter: no orb, prove kills with task-only trophy drops.
- Boss pass idea (backlog): Gnawbone's rats run faster; Skeleton King rips off his head and bats pour out of his body (replaces his skeleton adds); owner thinking it over.
- Zone 2: levels 15–18 or 15–22; basic mount around level 10; faster climb / level cap; zones from a kit.
- Notes from the playthrough decide what Items and Balance do next.
