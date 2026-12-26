# Status: where things are right now

**Read this first.** Updated and copied to the claude.ai Project on every push, so a chat that can't reach GitHub yet still knows the current state. Detail lives in `docs/board.md` (Now has each chat's list, top to bottom).

Each chat edits only its own row of the chats table (**keep it to Last / Next / Waiting on owner, one line each**) and adds its own lines under Last shipped (**keep 15; move older lines to `docs/archive.md`**); push.sh merges status.md clashes on its own.

**Live version: v1.001** (Dec 26, 2026). Game: https://oracular-source.github.io/mobile-mmo/

**Only Godot from here on (owner, Dec 25 21:00):** all new work goes into the Godot build; the web game stays up as it is and gets nothing new (CLAUDE.md, Current phase).

**Goal (owner, Dec 13):** finish Zone 1 with everything in it, love pass included (`docs/zone1-finish.md`: fix and tune → tutorial and UI → love pass → final walk). It goes to more friends after the love pass (owner, Dec 14). Release roadmap on the board.

## Seven chats: Code, Art 1, Art 2, Sound, Godot 1, Godot 2, Desk (owner, Nov 29; Godot added Dec 20, owns engine and port calls; split into Godot 1 (lead) and Godot 2 on Dec 24; Art split in two late that night)
Build was renamed **Code**; Playtest became **Desk** (notes, ideas, design talks; never touches code). Sound split out of Code (Nov 29 night). Code, Art and Sound only build; long talks move to Desk. A feature needing code and art is done end to end by one chat. Parallel work happens inside a chat with helper agents: **as many as the job needs (owner, Nov 29), and say how many you used.** Push only with `bash tools/push.sh`. **Questions for the owner: numbered 1, 2, 3 at the top of the page they're about, each with your pick, details below in the same order (owner, Dec 20, every chat; CLAUDE.md).**

| Chat (start phrase) | Next up (top to bottom) |
| --- | --- |
| **Code** ("Connect to GitHub. Code chat.") — bugs, balance, multiplayer, map, items, mounts code | **Last:** SKBUG1, BAL3 skill picks, PACE3 (Dec 24). **Next:** paused (CODEPAUSE1, owner Dec 26): its web-only cards are dropped; balance and the sim live in Godot (Godot 1's KILLSPEED1). **Waiting on owner:** Code's Dec 24 review page (3 questions) and a timed run for PACE3. |
| **Art 2** ("Connect to GitHub. Art 2 chat.") — monsters, bosses, mounts, world | **Last:** the boar cave's floor, walls and rocks are in the Godot build (s2612262123, BOAR4). **Next:** WORLD1's first piece, the wind touching water, fires and grass (ENV1), drafting. **Waiting on owner:** nothing. |
| **Art 1** ("Connect to GitHub. Art chat." / "Art 1 chat.") — player characters, plus Art 2's overflow | **Last:** live in Godot (build s2612262132): the chapel's cloister columns stand apart, no longer stacked; his yes to the gate, side fence and shrine's eye (OLD4). **Next:** nothing left on its list. **Waiting on owner:** Art showcase question 1. |
| **Sound** ("Connect to GitHub. Sound chat.") — sound effects, music, ambience | **Last:** the boar cave's song, ambience and Boar boss sounds in the game, three new music box voices drafted (MUS15); the sound mix live: his slider mix is the new default with room both ways (SNDMIX1); Brother Iris's fight music in the game, Hollow Mass part 1 then part 2 from his second arms (MUS14, his pick); the Skeleton King's fight loop in the game (MUS13, his pick C, slower); Brother Iris's fight music drafted, 3 ideas in 2 parts (MUS14, showcase only); the crypt's Wingbeat in the game, every area has its own song now (MUS12, his OK); three Skeleton King fight loops drafted (MUS13, showcase only); the crypt's Wingbeat draft 2, slower and eerier (MUS12, his pick C, showcase only); the crypt's 4 new instruments and 3 one-minute samples drafted (MUS12, showcase only); the songbirds' two chirps and the music-box level-up in the game (CHIRP1, LVL1, his picks); Dungeon 1's Drowned nave in the game, both floors (MUS11, his OK); the chapel's Ash hymn in the game (MUS10, his OK); the chapel's full song drafted, Ash hymn at 88 bpm with the new instruments, 4:41 (MUS10, his pick, showcase only); 8 new instruments for the chapel and Dungeon 1, their samples re-voiced (MUS10, MUS11, his note: samey; showcase only); the rat tunnel's Deep lantern in the game (MUS8, his OK); chapel and Dungeon 1, three 1-minute samples each, no waltz (MUS10, MUS11, showcase only); Town 1's Lantern dusk in the game (MUS7, his OK); rat tunnel full song drafted, Deep lantern 4:37 (MUS8, his pick C, showcase only); Wolfwood's The hollow in the game, the first song with no waltz (MUS9, his OK); the crossroads' Dusk Walk in the game (MUS6, his OK); town samples drafted (MUS7); the graveyard's full Toy Box song in the game, the crypt deeper (MUS5, his OK); crossroads song drafted (MUS6, showcase only); v0.721 music 6 dB quieter in the game (LVL1, his note); the full graveyard song in Toy Box drafted, 4:48 (MUS5, showcase only); Toy Box round 8 approved; v0.682 Wolfwood and the crossroads at weirdness 2 in the game (MUS3, MUS4, owner); v0.666 the graveyard's song at weirdness 2 in the game, the crypt gets it slightly deeper as a quick test (MUS2, owner); v0.627 second pass on all Zone 1 music: longer, one family, each area its own song (MUS1); v0.622 the "Music is being tested, on or off" pop-up. **Next:** re-voice every song with his music box pick (MUS15); **Waiting on owner:** Sound showcase questions 1-3. |
| **Godot 1** ("Connect to GitHub. Godot 1 chat.") — the lead: the Godot plan and engine calls, classes, pictures, areas, effects (GODOT2) | **Last:** build s2612261859: levelling matches the web game, the longer climb is PACE3 (XPGODOT1); campfire rest and bat XP fixed; no black at the borders (BORDER2). **Next:** the pace he picks; 3 to 8 players waits for his two-phone test. **Waiting on owner:** Godot 1 showcase questions 1-2 (levelling pace; two phones); is a first crossing smooth on his phone; "Stunned" and "miss" as small signs? |
| **Godot 2** ("Connect to GitHub. Godot 2 chat.") — bosses and dungeon fights, then quests/NPCs/tutorial, then the Grave-iron UI (GODOTLANES) | **Last:** build s2612261754: the Prior's and the Bellringer's pinks, stats only (PURP1 finished). **Next:** KIT1 on his yes: legs from the Weeping Bride, off-hands from Brother Tallow (drafted, steps on the card). **Waiting on owner:** Godot 2 showcase questions 1-3; what still looks off on his computer; on the phone, does the keyboard open on the name box? |
| **Desk** ("Connect to GitHub. Desk chat.") — owner's notes, ideas, design talks, what's waiting on him, watches every lane's queue | **Last:** Dec 20 Zone 1 grill confirmed: Zone 1 → Godot → friends; one Zone 1 list; code systems wait for Godot; BOAR1 to Art 2, STATS1 to Code; Dec 20 retro (board, status, rules slimmed, RETRO1). **Next:** PLAY1 when he plays. **Waiting on owner:** nothing from Desk. |

## Last shipped (newest first; last 15, older lines in `docs/archive.md`)
- Art 1 Dec 26: Godot: the chapel's cloister columns stand apart, with stumps in between (build s2612262132)
- Art 2 Dec 26: Godot: the boar cave's new floor, walls and rocks (build s2612262123)
- Art 1 Dec 26: Godot: new cloister columns and a barred east gate at the chapel, a sturdier graveyard fence, the shrine's eye reads (build s2612261917)
- Godot 1 Dec 26: Godot: sitting by a campfire rests you twice as fast; crypt bats pay their right XP; levelling checked against the web game, the same (build s2612261859)
- Art 2 Dec 26: Godot: proper bones in the crypt's corners instead of the old skulls on black squares (build s2612261852)
- Art 2 Dec 26: Godot: small pools in the marsh, puddles that move in the rat tunnel and Dungeon 1, dirt among the crypt's floor holes (build s2612261803)
- Godot 2 Dec 26: Godot: the Drowned Prior and the Bellringer each drop a pink too, stats only; purples stay 1 in 5 at every tier (build s2612261754)
- Art 1 Dec 26: Godot: the creek runs past the graveyard and leaks into its pond; a new small bridge; creek and ponds on the map (build s2612260925)
- Godot 1 Dec 26: Godot: no black the first time you walk into the next area outdoors; monsters no longer blink as you cross (build s2612260912)
- Godot 2 Dec 26: Godot: purples, a tier above pink with the only tricks, 1 in 5 from dungeon bosses; pinks are stats only (build s2612260908)
- Godot 1 Dec 26: Godot: you see the next area's monsters and townsfolk before you cross, and they are the same ones; no black walking straight back (build s2612260840)
- Art 2 Dec 26: Godot: the rat tunnel's floor matches the new road, and its two old skulls are proper bone heaps (build s2612260857)
- Godot 2 Dec 26: Godot: the special line on every pink item works, most did nothing before (build s2612260819)
- Art 2 Dec 26: Godot: every road and path in Zone 1 has the mudslide's dirt, and the grass a small touch-up (build s2612260832)
- Godot 1 Dec 26: Godot: hit numbers: big is a crit, orange is your main attack's extra, no "!"; small signs of a readied extra are back (build s2612260806)

## Showcases
- Each area of work keeps its own showcase page (`tools/showcase/lane.py <lane>`, slugs in `tools/showcase/lanes.json`; Character, Mounts and Animation have one; Mounts' v0.223 round approved, others get one on their next clip). Send the owner that page's link.
- Working showcase = full archive ("Ashfen Hollow working showcase"); public showcase = curated reel ("Ashfen Hollow"). Showcase video draft 1 waits for owner notes.

## Open owner decisions
- Decided Nov 29 (Desk): no casting while moving; pet control bar built now (Code 0b); death = soul you walk back to, no repairs (Art 1c). New spells fill the bar in order (v0.521); putting spells on the bar is in UI2. Quest line built (v0.241): tune `QUEST_XP` after the timed run.
- Name: **Oren's Eye** (working name since v0.406; trademark search before final). Story: "Oren the maker" on the backlog. Hunter: no orb, prove kills with task-only trophy drops.
- Zone 2: levels 15–18 or 15–22; basic mount around level 10; faster climb / level cap; zones from a kit.
- Notes from the playthrough decide what Items and Balance do next.
