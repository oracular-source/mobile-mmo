# Status: where things are right now

**Read this first.** Updated and copied to the claude.ai Project on every push, so a chat that can't reach GitHub yet still knows the current state. Detail lives in `docs/board.md` (Now has each chat's list, top to bottom).

Each chat edits only its own row of the chats table (**keep it to Last / Next / Waiting on owner, one line each**) and adds its own lines under Last shipped (**keep 15; move older lines to `docs/archive.md`**); push.sh merges status.md clashes on its own.

**Live version: v0.841** (Dec 20, 2026). Game: https://oracular-source.github.io/mobile-mmo/

**Goal (owner, Dec 13):** finish Zone 1 with everything in it, love pass included (`docs/zone1-finish.md`: fix and tune → tutorial and UI → love pass → final walk). It goes to more friends after the love pass (owner, Dec 14). Release roadmap on the board.

## Five chats: Code, Art 1, Art 2, Sound, Desk (owner, Nov 29; Art split in two late that night)
Build was renamed **Code**; Playtest became **Desk** (notes, ideas, design talks; never touches code). Sound split out of Code (Nov 29 night). Code, Art and Sound only build; long talks move to Desk. A feature needing code and art is done end to end by one chat. Parallel work happens inside a chat with helper agents: **as many as the job needs (owner, Nov 29), and say how many you used.** Push only with `bash tools/push.sh`. **Questions for the owner go on the page they're about, under the artifact, not in the reply (owner, Dec 15, every chat).**

| Chat (start phrase) | Next up (top to bottom) |
| --- | --- |
| **Code** ("Connect to GitHub. Code chat.") — bugs, balance, multiplayer, map, items, mounts code | **Last:** BAL2 passive pass: every passive measured on/off (`tools/passsim.py`); Warrior, Ranger, Shaman on 10%; Druid snare bonus 15 -> 20%, Enchanter steal cap 50 -> 70%; Bard bot plays Chant + Dirge (his passive works, 11%). **Next:** the mana pass (table of seconds until dry by level first, for his OK), then steps 2-4. **Waiting on owner:** "Passive pass" page questions 1-3 (Monk combo ~30%, Bard fastest, Enchanter before level 5). |
| **Art 2** ("Connect to GitHub. Art 2 chat.") — monsters, bosses, mounts, world | **Last:** BOAR1: the cave inside passed (solid pillars, rock boulders, 3 boars at 12, boss 13, spot = Greyfang's old den); Boar boss look A picked, round 3 with thorns and his 8-direction standing turntable (showcase only). **Next:** BOAR1 on his notes: the turntable fix pass, then walks and the charge per direction, the cave mouth, fight numbers (math first), build; then OLD1 pilots (stable, campfire). **Waiting on owner:** questions 56-60 (boss round 3). |
| **Art 1** ("Connect to GitHub. Art chat." / "Art 1 chat.") — player characters, plus Art 2's overflow | **Last:** question 34 fixed: Tallow's Ember Brand in 8 directions, the chanter stops 4 px further off (CULT8 done); loot sack A1 picked and saved (8x9; LOOT2a done, waits for Code's LOOT2). **Next:** nothing on Art 1's list; takes Art 2's overflow (BOAR1, OLD1) if he says (Greyfang's den is cut, his call to Art 2). **Waiting on owner:** a look at the 34 fixes on the Art showcase; his playthrough on Brother Iris. |
| **Sound** ("Connect to GitHub. Sound chat.") — sound effects, music, ambience | **Last:** the Skeleton King's fight loop in the game (MUS13, his pick C, slower); Brother Iris's fight music drafted, 3 ideas in 2 parts (MUS14, showcase only); the crypt's Wingbeat in the game, every area has its own song now (MUS12, his OK); three Skeleton King fight loops drafted (MUS13, showcase only); the crypt's Wingbeat draft 2, slower and eerier (MUS12, his pick C, showcase only); the crypt's 4 new instruments and 3 one-minute samples drafted (MUS12, showcase only); the songbirds' two chirps and the music-box level-up in the game (CHIRP1, LVL1, his picks); Dungeon 1's Drowned nave in the game, both floors (MUS11, his OK); the chapel's Ash hymn in the game (MUS10, his OK); the chapel's full song drafted, Ash hymn at 88 bpm with the new instruments, 4:41 (MUS10, his pick, showcase only); 8 new instruments for the chapel and Dungeon 1, their samples re-voiced (MUS10, MUS11, his note: samey; showcase only); the rat tunnel's Deep lantern in the game (MUS8, his OK); chapel and Dungeon 1, three 1-minute samples each, no waltz (MUS10, MUS11, showcase only); Town 1's Lantern dusk in the game (MUS7, his OK); rat tunnel full song drafted, Deep lantern 4:37 (MUS8, his pick C, showcase only); Wolfwood's The hollow in the game, the first song with no waltz (MUS9, his OK); the crossroads' Dusk Walk in the game (MUS6, his OK); town samples drafted (MUS7); the graveyard's full Toy Box song in the game, the crypt deeper (MUS5, his OK); crossroads song drafted (MUS6, showcase only); v0.721 music 6 dB quieter in the game (LVL1, his note); the full graveyard song in Toy Box drafted, 4:48 (MUS5, showcase only); Toy Box round 8 approved; v0.682 Wolfwood and the crossroads at weirdness 2 in the game (MUS3, MUS4, owner); v0.666 the graveyard's song at weirdness 2 in the game, the crypt gets it slightly deeper as a quick test (MUS2, owner); v0.627 second pass on all Zone 1 music: longer, one family, each area its own song (MUS1); v0.622 the "Music is being tested, on or off" pop-up. **Next:** Brother Iris's fight music on his pick, part 2 from half health (MUS14); **Waiting on owner:** Sound showcase questions 21-22 (Iris's fight music). |
| **Desk** ("Connect to GitHub. Desk chat.") — owner's notes, ideas, design talks, what's waiting on him, watches every lane's queue | **Last:** Dec 20 Zone 1 grill confirmed: Zone 1 → Godot → friends; one Zone 1 list; code systems wait for Godot; BOAR1 to Art 2, STATS1 to Code; Dec 20 retro (board, status, rules slimmed, RETRO1). **Next:** PLAY1 when he plays. **Waiting on owner:** nothing from Desk. |

## Last shipped (newest first; last 15, older lines in `docs/archive.md`)
- Code Dec 20: passive pass: Druid's Thornlash +20% on a snared mob, Enchanter's summon steals up to 70% speed, the Bard's sim bot plays the songs he knows; each passive now adds ~10% (BAL2 step 1)
- Sound Dec 20: the Skeleton King has his own fight music (a fast, tense loop with bat flutters); Brother Iris's fight music drafted, three scary ideas in two parts (MUS13, MUS14)
- Art 1 Dec 20: Brother Tallow's Ember Brand from every side; the chanter stops a step further off so his censer doesn't hang into you (CULT8, question 34); the loot sack's size picked, 8x9 (LOOT2a)
- Code Dec 20: the Shaman's sim bot jabs like a person (it never used its main attack from level 7), so he clears at a normal pace; passives checked against before (0-10% faster)
- Art 1 Dec 20: loot sack A drafted 1 px and 2 px smaller, side by side with today's, in the graveyard at night (LOOT2a round 2, showcase only)
- Sound Dec 20: the crypt's own song (Wingbeat, 4:18, its own instruments) in the game, so every Zone 1 area has its own song; three Skeleton King fight loops drafted (MUS12, MUS13)
- Sound Dec 20: the crypt's Wingbeat, his pick, redrafted slower and eerier (MUS12, showcase only)
- Sound Dec 20: the crypt's own song started: 4 new instruments and 3 one-minute samples to pick from (MUS12, showcase only)
- Desk Dec 20: a full kit of Zone 1 pinks planned: the Boar boss drops boots, the Weeping Bride legs, Brother Tallow an off-hand (KIT1); named rares come back on a 20-30 minute window instead of pure luck (RARE2); a new purple tier: only dungeon bosses' purples carry a trick, pinks are stats only (PURP1)
- Sound Dec 20: Dungeon 1's new song (Drowned nave, 4:55, ominous, its own instruments) in the game on both floors (MUS11, his OK)
- Code Dec 20: monsters above your level are tougher for spells, DoTs and pets (10% less damage a level), melee unchanged (BAL2 step 7, his pick D); a training dummy in the sim (DUMMY1)
- Desk Dec 20: Zone 1 plan settled with him: finish Zone 1, then Godot, then friends; the boar cave (BOAR1) and anonymous play stats (STATS1) carded
- Sound Dec 20: the crossroads songbirds chirp (two calls, at random, perched and taking off); a music-box climb when you level up (CHIRP1, LVL1, his picks)
- v0.826 Art 1: the Ruined Chapel's whole cult turns and walks every way: chanter, mender, summoner, deacon and Brother Tallow; the ashcaller takes real steps (CULT8)
- Sound Dec 20: the Ruined Chapel's new song (Ash hymn, 4:41) in the game, with the chapel's own new instruments (MUS10, his OK)
- Art 1 Dec 20: cult round 2: the deacon and mender swing down in front of them from behind, the chanter raises his censer before the swing, the ashcaller fixes shown big (CULT8, showcase only)
- Art 1 Dec 19: the chanter, mender, summoner, deacon and Brother Tallow drafted in 8 directions, and the ashcaller's shorter arm and real steps (CULT8, taken from Art 2; showcase only)
- Art 2: every tree in Zone 1 is new: the chapel and Town 1 too, the big dead oak by the crypt and Wolfwood's dead giant redrawn (TREE1, his note)
- Sound Dec 19: the rat tunnel's new song (Deep lantern, 4:37) in the game (MUS8, his OK); chapel and Dungeon 1, three 1-minute samples each, no waltz (MUS10, MUS11, showcase only)
- v0.808 Art 1: the bell goes see-through only round you; the candlesticks by the altar and the sanctum's moths are gone (his notes)

## Showcases
- Each area of work keeps its own showcase page (`tools/showcase/lane.py <lane>`, slugs in `tools/showcase/lanes.json`; Character, Mounts and Animation have one; Mounts' v0.223 round approved, others get one on their next clip). Send the owner that page's link.
- Working showcase = full archive ("Ashfen Hollow working showcase"); public showcase = curated reel ("Ashfen Hollow"). Showcase video draft 1 waits for owner notes.

## Open owner decisions
- Decided Nov 29 (Desk): no casting while moving; pet control bar built now (Code 0b); death = soul you walk back to, no repairs (Art 1c). New spells fill the bar in order (v0.521); putting spells on the bar is in UI2. Quest line built (v0.241): tune `QUEST_XP` after the timed run.
- Name: **Oren's Eye** (working name since v0.406; trademark search before final). Story: "Oren the maker" on the backlog. Hunter: no orb, prove kills with task-only trophy drops.
- Zone 2: levels 15–18 or 15–22; basic mount around level 10; faster climb / level cap; zones from a kit.
- Notes from the playthrough decide what Items and Balance do next.
