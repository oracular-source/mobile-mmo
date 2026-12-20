# Status: where things are right now

**Read this first.** Updated and copied to the claude.ai Project on every push, so a chat that can't reach GitHub yet still knows the current state. Detail lives in `docs/board.md` (Now has each chat's list, top to bottom).

Each chat edits only its own row of the chats table (**keep it to Last / Next / Waiting on owner, one line each**) and adds its own lines under Last shipped (**keep 15; move older lines to `docs/archive.md`**); push.sh merges status.md clashes on its own.

**Live version: v0.825** (Dec 20, 2026). Game: https://oracular-source.github.io/mobile-mmo/

**Goal (owner, Dec 13):** finish Zone 1 with everything in it, love pass included (`docs/zone1-finish.md`: fix and tune → tutorial and UI → love pass → final walk). It goes to more friends after the love pass (owner, Dec 14). Release roadmap on the board.

## Five chats: Code, Art 1, Art 2, Sound, Desk (owner, Nov 29; Art split in two late that night)
Build was renamed **Code**; Playtest became **Desk** (notes, ideas, design talks; never touches code). Sound split out of Code (Nov 29 night). Code, Art and Sound only build; long talks move to Desk. A feature needing code and art is done end to end by one chat. Parallel work happens inside a chat with helper agents: **as many as the job needs (owner, Nov 29), and say how many you used.** Push only with `bash tools/push.sh`. **Questions for the owner go on the page they're about, under the artifact, not in the reply (owner, Dec 15, every chat).**

| Chat (start phrase) | Next up (top to bottom) |
| --- | --- |
| **Code** ("Connect to GitHub. Code chat.") — bugs, balance, multiplayer, map, items, mounts code | **Last:** BAL2 step 7, his pick D live: spells, DoTs and pets do 10% less per level a monster is above you, melee whole, spell card says so; DUMMY1: training dummy in the sim (backend only), damage/mana/healing per second for every class, even to +3 (Shadow Knight "half damage" was a dummy bug: really 26.5 vs Warrior 18.5, Warrior lasts longer); passives part 2 (Shaman, Bard, Monk, MONK2); passives part 1; v0.798 Starfire; v0.791 damage numbers; v0.789 NAME2, FPS10, PLAY3; v0.785 SLIDE1. **Next:** time to kill vs before the passives (his "blowing through enemies" note); then BAL2 steps 2-4 (human-like bots, mana pass with the Wizard and Druid running dry, groups). **Waiting on owner:** question 4 on the level gap page (leave the Shadow Knight and Warrior as they are?); how D, the phone layout and the passives feel. |
| **Art 2** ("Connect to GitHub. Art 2 chat.") — monsters, bosses, mounts, world | **Last:** BOAR1 started: the caves today and questions 38-43 on the Art 2 showcase; before that TREE1 (every Zone 1 tree new). **Next:** BOAR1: the west cave mouth redrawn (no eyes, real boulders), then the one-room mock-up as pictures; then OLD1 pilots (stable, campfire). **Waiting on owner:** questions 38-43 (incl. a reference picture for the cave inside); 23 (the crypt). |
| **Art 1** ("Connect to GitHub. Art chat." / "Art 1 chat.") — player characters, plus Art 2's overflow | **Last:** v0.826 the whole chapel cult in 8 directions in the game, passed (CULT8); loot sacks drafted, his picks: sack A, a little smaller, glow as is, the kill's light column goes (LOOT2a). **Next:** LOOT2a round 2: sack A 1-2 px smaller (showcase only, waits for Code's pickup); then Greyfang's den (OLD1) if he says. **Waiting on owner:** his playthrough on Brother Iris. |
| **Sound** ("Connect to GitHub. Sound chat.") — sound effects, music, ambience | **Last:** the crypt's 4 new instruments and 3 one-minute samples drafted (MUS12, showcase only); the songbirds' two chirps and the music-box level-up in the game (CHIRP1, LVL1, his picks); Dungeon 1's Drowned nave in the game, both floors (MUS11, his OK); the chapel's Ash hymn in the game (MUS10, his OK); the chapel's full song drafted, Ash hymn at 88 bpm with the new instruments, 4:41 (MUS10, his pick, showcase only); 8 new instruments for the chapel and Dungeon 1, their samples re-voiced (MUS10, MUS11, his note: samey; showcase only); the rat tunnel's Deep lantern in the game (MUS8, his OK); chapel and Dungeon 1, three 1-minute samples each, no waltz (MUS10, MUS11, showcase only); Town 1's Lantern dusk in the game (MUS7, his OK); rat tunnel full song drafted, Deep lantern 4:37 (MUS8, his pick C, showcase only); Wolfwood's The hollow in the game, the first song with no waltz (MUS9, his OK); the crossroads' Dusk Walk in the game (MUS6, his OK); town samples drafted (MUS7); the graveyard's full Toy Box song in the game, the crypt deeper (MUS5, his OK); crossroads song drafted (MUS6, showcase only); v0.721 music 6 dB quieter in the game (LVL1, his note); the full graveyard song in Toy Box drafted, 4:48 (MUS5, showcase only); Toy Box round 8 approved; v0.682 Wolfwood and the crossroads at weirdness 2 in the game (MUS3, MUS4, owner); v0.666 the graveyard's song at weirdness 2 in the game, the crypt gets it slightly deeper as a quick test (MUS2, owner); v0.627 second pass on all Zone 1 music: longer, one family, each area its own song (MUS1); v0.622 the "Music is being tested, on or off" pop-up. **Next:** the crypt's full song on his pick (MUS12), then the Skeleton King's boss music (MUS13), Brother Iris's (MUS14); **Waiting on owner:** Sound showcase questions 15-17 (crypt) and 13 (Dungeon 1 lead). |
| **Desk** ("Connect to GitHub. Desk chat.") — owner's notes, ideas, design talks, what's waiting on him, watches every lane's queue | **Last:** Dec 20 Zone 1 grill confirmed: Zone 1 → Godot → friends; one Zone 1 list; code systems wait for Godot; BOAR1 to Art 2, STATS1 to Code; Dec 20 retro (board, status, rules slimmed, RETRO1). **Next:** 3 trick and name ideas each for the Weeping Bride's legs pink and Brother Tallow's off-hand pink (KIT1); PLAY1 when he plays. **Waiting on owner:** nothing from Desk. |

## Last shipped (newest first; last 15, older lines in `docs/archive.md`)
- Sound Dec 20: the crypt's own song started: 4 new instruments and 3 one-minute samples to pick from (MUS12, showcase only)
- Desk Dec 20: a full kit of Zone 1 pinks planned: the Boar boss drops boots, the Weeping Bride legs, Brother Tallow an off-hand (KIT1); named rares come back on a 20-30 minute window instead of pure luck (RARE2)
- Sound Dec 20: Dungeon 1's new song (Drowned nave, 4:55, ominous, its own instruments) in the game on both floors (MUS11, his OK)
- Code Dec 20: monsters above your level are tougher for spells, DoTs and pets (10% less damage a level), melee unchanged (BAL2 step 7, his pick D); a training dummy in the sim (DUMMY1)
- Desk Dec 20: Zone 1 plan settled with him: finish Zone 1, then Godot, then friends; the boar cave (BOAR1) and anonymous play stats (STATS1) carded
- Sound Dec 20: the crossroads songbirds chirp (two calls, at random, perched and taking off); a music-box climb when you level up (CHIRP1, LVL1, his picks)
- v0.826 Art 1: the Ruined Chapel's whole cult turns and walks every way: chanter, mender, summoner, deacon and Brother Tallow; the ashcaller takes real steps (CULT8)
- Code Dec 20: a training dummy in the sim (backend only) and the higher-monsters table for his pick (DUMMY1, BAL2 step 7; nothing in the game changed)
- Sound Dec 20: the Ruined Chapel's new song (Ash hymn, 4:41) in the game, with the chapel's own new instruments (MUS10, his OK)
- Art 1 Dec 20: cult round 2: the deacon and mender swing down in front of them from behind, the chanter raises his censer before the swing, the ashcaller fixes shown big (CULT8, showcase only)
- Art 1 Dec 19: the chanter, mender, summoner, deacon and Brother Tallow drafted in 8 directions, and the ashcaller's shorter arm and real steps (CULT8, taken from Art 2; showcase only)
- Art 2: every tree in Zone 1 is new: the chapel and Town 1 too, the big dead oak by the crypt and Wolfwood's dead giant redrawn (TREE1, his note)
- Sound Dec 19: the rat tunnel's new song (Deep lantern, 4:37) in the game (MUS8, his OK); chapel and Dungeon 1, three 1-minute samples each, no waltz (MUS10, MUS11, showcase only)
- v0.808 Art 1: the bell goes see-through only round you; the candlesticks by the altar and the sanctum's moths are gone (his notes)
- Art 2: Wolfwood's pine wood and the graveyard's dead oaks are live (8 dead oaks, only some hollow) (TREE1, his OK)
- v0.805 Art 1: Brother Iris centred on his altar; the Bellringer's fallen bell fades when you're behind it (his notes)

## Showcases
- Each area of work keeps its own showcase page (`tools/showcase/lane.py <lane>`, slugs in `tools/showcase/lanes.json`; Character, Mounts and Animation have one; Mounts' v0.223 round approved, others get one on their next clip). Send the owner that page's link.
- Working showcase = full archive ("Ashfen Hollow working showcase"); public showcase = curated reel ("Ashfen Hollow"). Showcase video draft 1 waits for owner notes.

## Open owner decisions
- Decided Nov 29 (Desk): no casting while moving; pet control bar built now (Code 0b); death = soul you walk back to, no repairs (Art 1c). New spells fill the bar in order (v0.521); putting spells on the bar is in UI2. Quest line built (v0.241): tune `QUEST_XP` after the timed run.
- Name: **Oren's Eye** (working name since v0.406; trademark search before final). Story: "Oren the maker" on the backlog. Hunter: no orb, prove kills with task-only trophy drops.
- Zone 2: levels 15–18 or 15–22; basic mount around level 10; faster climb / level cap; zones from a kit.
- Notes from the playthrough decide what Items and Balance do next.
