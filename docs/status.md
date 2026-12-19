# Status: where things are right now

**Read this first.** Updated and copied to the claude.ai Project on every push, so a chat that can't reach GitHub yet still knows the current state. Detail lives in `docs/board.md` (Now has each chat's list, top to bottom).

Each chat edits only its own row of the chats table (**keep it to Last / Next / Waiting on owner, one line each**) and adds its own lines under Last shipped (**keep 15; move older lines to `docs/archive.md`**); push.sh merges status.md clashes on its own.

**Live version: v0.775** (Dec 19, 2026). Game: https://oracular-source.github.io/mobile-mmo/

**Goal (owner, Dec 13):** finish Zone 1 with everything in it, love pass included (`docs/zone1-finish.md`: fix and tune → tutorial and UI → love pass → final walk). It goes to more friends after the love pass (owner, Dec 14). Release roadmap on the board.

## Five chats: Code, Art 1, Art 2, Sound, Desk (owner, Nov 29; Art split in two late that night)
Build was renamed **Code**; Playtest became **Desk** (notes, ideas, design talks; never touches code). Sound split out of Code (Nov 29 night). Code, Art and Sound only build; long talks move to Desk. A feature needing code and art is done end to end by one chat. Parallel work happens inside a chat with helper agents: **as many as the job needs (owner, Nov 29), and say how many you used.** Push only with `bash tools/push.sh`. **Questions for the owner go on the page they're about, under the artifact, not in the reply (owner, Dec 15, every chat).**

| Chat (start phrase) | Next up (top to bottom) |
| --- | --- |
| **Code** ("Connect to GitHub. Code chat.") — bugs, balance, multiplayer, map, items, mounts code | **Last:** v0.775 Brother Iris's room smoother on phones: flame covers stay on the graphics card like the ring's (FPS8, his v0.774 report: flames 11-15 ms a frame); v0.771 the blacksmith smelts blues and pinks for more dust plus copper (SMITH1); v0.769 PC equipping: right-click/double-click/drag, what you wear shows underneath, horse on X (UI6); v0.767 phone buttons in the bottom corner; v0.752 phone layout: sword, Menu and Mount under the spells, horse auto-mount 1.5 s, DEV "Give me my horse" (UI5); v0.744 main-attack passives for 8 classes, with the marks (PASS2); v0.736 the target ring no longer stalls phones in fights (FPS7 step 2: his report showed fights slow only while something was targeted); v0.731 the FPS report splits the fight-time light cost into its pieces (FPS7 step 1); v0.722 no freeze between areas (NEW1); v0.720 / v0.713 / v0.709 phone speed fixes (FPS4-6). **Next:** NAME2, PLAY3, BAL2. **Waiting on owner:** how the new phone layout and the passives feel when he plays (BAL2 tunes the passives). |
| **Art 2** ("Connect to GitHub. Art 2 chat.") — monsters, bosses, mounts, world | **Last:** v0.772 drafted together (showcase only): the Wolfwood needles floor pilot (GRD2, `?needles2`) and the crossroads songbirds (BIRD1, `?birds`); v0.763 the graveyard's darker ground live (GRD3). **Malrec (Brother Iris) is Art 1's.** **Next:** his answers on GRD2/BIRD1 (live if yes), then TREE1 trees with new sizes (crossroads pilot), BLD1 when he says, the rest of the cult and Tallow in 8 directions (M8); ASH10 parked. **Waiting on owner:** 9 questions on the Art 2 showcase (Wolfwood floor, songbirds). |
| **Art 1** ("Connect to GitHub. Art chat." / "Art 1 chat.") — player characters | **Last:** v0.769 the Bellringer's maul back to its earlier size, his smash still lands on you (his note); v0.768 Malrec keeps two orbs; from half health they sweep faster and more often (his note, MALREC7); v0.766 the Bellringer's maul scepter-length (take B) and his smash lands on you, not the floor (his notes); v0.764 Brother Malrec the puppet in the game as pictures (MALREC7, 1 helper: hover, sleeve shot instead of the old toss, Ring of Fire spin poses, four-sleeve break, coal orbs; death and entrance made from his earlier ideas, not drafted); v0.759 the Bellringer in the game in 8 directions (PB8: smash with the lurch, Toll, wail and vanish, crushed-robe death); the Prior done. **Next:** his notes on the three bosses; then back to player classes. **Waiting on owner:** 3 questions on the Art lane showcase (Bellringer, Malrec, Malrec's death and entrance). |
| **Sound** ("Connect to GitHub. Sound chat.") — sound effects, music, ambience | **Last:** Town 1 full song drafted, Hearthside 5:00 (MUS7, his pick A, showcase only); the crossroads' Dusk Walk in the game (MUS6, his OK); town samples drafted (MUS7); the graveyard's full Toy Box song in the game, the crypt deeper (MUS5, his OK); crossroads song drafted (MUS6, showcase only); v0.721 music 6 dB quieter in the game (LVL1, his note); the full graveyard song in Toy Box drafted, 4:48 (MUS5, showcase only); Toy Box round 8 approved; v0.682 Wolfwood and the crossroads at weirdness 2 in the game (MUS3, MUS4, owner); v0.666 the graveyard's song at weirdness 2 in the game, the crypt gets it slightly deeper as a quick test (MUS2, owner); v0.627 second pass on all Zone 1 music: longer, one family, each area its own song (MUS1); v0.622 the "Music is being tested, on or off" pop-up. **Next:** MUS7 Town 1: his notes on the full song, then into the game; then tunnel, Wolfwood, chapel, Dungeon 1; then the other areas; the level-up sound (LVL1). **Waiting on owner:** Town 1 full song, Hearthside (Sound showcase); the crypt's depth; how Malrec feels with his wisps back. |
| **Desk** ("Connect to GitHub. Desk chat.") — owner's notes, ideas, design talks, what's waiting on him, watches every lane's queue | **Last:** Dec 19 02:18 UI6 to Code: PC equipping (right-click, drag) and the compare card under the item, not beside it; side menus stay (his call); horse key H -> X, shown on the Mount button; Dec 19 02:12 Art 2 to run 2-3 cards at once (GRD2 Wolfwood pilot + BIRD1 together, his go); art keeps going ahead of BAL2 (one friend playing); Dec 19 01:31 area mood rule (many small things, not one) in area-rules, songbirds for the crossroads (BIRD1, Art 2); Dec 19 01:25 ground pass note to Art 2: darker soil and grass in the graveyard, a light lead-in at borders, nothing overdone (GRD2); Dec 19 01:19 auto-mount 3 s -> 1.5 s out of combat (UI5); Dec 19 01:10 his phone notes: Menu and attack buttons to the bottom right under the spells, smaller, and auto-mount for his DEV horse (UI5 to Code, first); Dec 19 00:56 "old to new" progress video draft 1 made, 1:45 (REEL1); Dec 19 00:45 lanes checked against the engine plan: Brother Iris's body to be built as pictures (Art 1), the big UI pass waits for Godot, sound effects and area ground added to BAKE1; Dec 19 00:38 new art as pictures, not code, where there's a choice (his yes; rule in CLAUDE.md), code-drawn art baked into picture sheets at the move (BAKE1); Dec 19 00:33 engine plan with him (ENG1): finish Zone 1 first, pause deep optimization and the big UI pass, fight FPS to good enough, small Godot pilot maybe Sunday; Dec 18 22:20 hit numbers that read at a glance on the backlog (HITNUM1); music down quite a bit (LVL1); Dec 18 22:17 his Druid playthrough notes sorted: PLAY3 to Code (Druid snared bonus, fewer crown shards, the stone and the wizard's eye), LVL1 to Sound (level-up sound, music a tad down); Dec 18 21:03 Brother Malrec renamed **Brother Iris** (his pick), NAME2 on Code's list; "Neros" saved for later; Dec 18 20:50 the early gear chats' creative ideas saved in `docs/items.md` (ideas only, no numbers, his ask); stale gear lines fixed; Dec 18 20:21 the other 8 classes' main-attack passives cleared by him and carded for Code with a cap on each (PASS2, before BAL2); items names and longevity talk on the backlog (ITEM2); Dec 16 18:55 his PC play notes sorted: UI4 to Code; the hop too (19:04); roads, trees and jumping over things (JUMP1) on the backlog; Dec 16 17:35 Elijah's main-attack passives for all 14 classes saved with Desk's view (PASS1, backlog; talked through with him: Monk, Druid and the Necro's range to Code as PASS1a, the rest waits until he's played those); Dec 16 17:07 his start-screen crash traced to a file that didn't load, reproduced, carded for Code (LOAD1); the blacksmith's awning hitbox (AWN1); Dec 16 16:51 the Bride's attack note to Art 2 (BRIDE1); friends alpha stays Zone 1, replay speeds (REPLAY1) to be asked again right before it; Dec 15 20:55 his Art 2 picks carded (ORB1, M8), Firefox note (FFX1), Art 1 back to one signature skill per class, 44 stray files (74 MB) removed from the repo; Dec 15 20:42 fires burning through people fixed (FL2), PC lag solved (Firefox's graphics card setting, 180 FPS) and the speed pass (OPT1), all built in Desk because he asked; Dec 15 17:20 his notes from the live tutorial (FPS1, TLK1, OPT1, ORB1), moves for the plain monsters on the back burner (MOVE1); Dec 15 15:45 his tutorial test notes to Code (CAM1, TU1), script updated with his picks; target ring bug traced (RING1); every area crossing walked and measured, the last two to Art 2 (ED1); linked spells idea (LINK1); Dec 14 23:45 capes idea for Zone 2 or 3 on the backlog (CAPE1, not decided); Dec 14 23:25 put PF1 at the front of Code's Next (owner); Dec 14 22:45 traced the shields on the class-pick screen and portrait page to old base pictures (SH1 on Code's list, not urgent). **Next:** PLAY1 watch list when he plays. Work split (owner OK'd Dec 14 21:45): Art 2 takes the tutorial's talk panel (TU1a) and the undead, cult and bosses in 8 directions (M8); Art 1 only player classes. Love pass finish line agreed (`docs/zone1-finish.md`). **Waiting on owner:** PASS1, the rest of the classes once he's played the Monk and Druid (Bard is a yes); coworker's notes. |

## Last shipped (newest first; last 15, older lines in `docs/archive.md`)
- v0.775 Code: Brother Iris's room smoother on phones, the candles' covers stay on the graphics card (FPS8, his report)
- v0.772 Art 2: Wolfwood needles floor pilot and crossroads songbirds drafted (GRD2, BIRD1; showcase only)
- v0.771 Code: the blacksmith smelts blues and pinks: more dust than breaking down, plus copper; one button for all (SMITH1)
- v0.769 Art 1: the Bellringer's maul back to its earlier size; the smash still lands on you (his note)
- v0.769 Code: on a PC, right-click, double-click or drag to equip; what you wear shows under the card you're looking at; horse on X (UI6)
- v0.768 Art 1: Malrec keeps two orbs, faster sweeps from half health (his note)
- Code: phone buttons down in the bottom corner, Mount above the sword and Menu (UI5, his note)
- v0.766 Art 1: the Bellringer's longer maul, his smash lands on you (PB8, his notes)
- v0.762 Art 2: the graveyard's darker soil and grass are live, eased in along the crossroads' west road (GRD3)
- Sound Dec 19: Town 1 full song drafted (Hearthside, 5:00, showcase only, MUS7)
- v0.756 Art 2: the graveyard's darker ground, eased in from the crossroads, drafted (GRD3, showcase only)
- Sound Dec 19: the crossroads' new song (Dusk Walk, 4:48) in the game (MUS6, his OK); Town 1, three 1-minute samples (MUS7, showcase only)
- Sound Dec 19: crossroads Dusk Walk (his pick C) as a full 4:48 song, plain and low, its own shape (MUS6, showcase only)
- v0.756 Code: more room between the spells and the sword, Menu and Mount buttons on phones (UI5, his note)
- v0.753 Art 2: the graveyard's darker ground, eased in from the crossroads, drafted (GRD3, showcase only)
- v0.752 Code: on an upright phone the sword, Menu and Mount sit under the spells; the horse auto-mounts after 1.5 s; DEV "Give me my horse" (UI5)
- Sound Dec 19: crossroads middle-ground A/B/C (old road, Roadside toned down, dusk walk), plain and low (MUS6, showcase only)
- Sound Dec 19: crossroads Roadside with its own new tune, happier and leafier; areas no longer share notes (MUS6, showcase only)
- v0.750 Art 2: the new headstones are in the graveyard and the chapel's monks' plot; the graveyard gets the new ground, its dead grass in its own dead tones (HS2, GRD2)
- Sound Dec 19: crossroads, three 1-minute options on Hearth After Dark's tune, warmer than the graveyard (MUS6, showcase only)
- v0.745 Art 1: the Drowned Prior's stray water box gone (his note, PB8)
- v0.744 Code: every class's main attack carries a little extra (Warrior, Cleric, Paladin, Shadow Knight, Bard, Ranger, Shaman, Enchanter), build-ups shown as three marks (PASS2)
- v0.742 Art 1: the Drowned Prior lurches in on the strike so his anchor lands on you (PB8, his note)
- Desk Dec 19: "old to new" progress reel, draft 1 (1:45, saved clips Nov 21 to Dec 19) (REEL1); his phone layout notes to Code (UI5)
- v0.739 Art 2: Town 1's new stone is live: big worn paving stones, a few cracked with moss, stone up to the bank's steps, the new grass round town (COB1)
- v0.739 Art 1: the Drowned Prior in the game in 8 directions: anchor swing, Grasp, wail and vanish, his empty robe on death (PB8)
- v0.736 Art 2: Town 1 stone round 3 drafted: a few cracked, split and chipped stones, moss in the joints, the odd sunken stone (COB1, showcase only)
- v0.734 Art 2: Town 1 stone round 2 drafted: big calm paving stones, the new grass round the square, a stone forecourt up to the bank (COB1, showcase only)
- v0.736 Code: fights with a target smoother on phones: the target ring's cover stays on the graphics chip (FPS7 step 2)
- v0.736 Art 2: Town 1 stone round 2 drafted: big calm paving stones, the new grass round the square, a stone forecourt up to the bank (COB1, showcase only)
- Sound Dec 19: the graveyard's new 4:48 song in the game, the crypt plays it deeper (MUS5, his OK); the crossroads song drafted in the same style (MUS6, showcase only)
- Sound Dec 19: the full graveyard song draft 2: darker middle tune, calmer solo, less toy box (MUS5, showcase only)
- v0.732 Art 2: Town 1 cobblestone pilot drafted: small rounded stones in loose rows, worn in the middle, thinning out at the edge (COB1, showcase only)
- v0.731 Code: the FPS report splits the light cost into its pieces, to find what slows fights on phones (FPS7)
- v0.729 Art 2: the crossroads' new ground and road are live: worn and bare grass patches, darker dirt roads with lighter patches, the Gnawbone path the same dirt (GRD2, ROAD1)
- Art 1 Dec 19: the Bellringer's bell drops straight down onto his robe; the Prior's wail and Malrec's sleeve orbs passed by the owner (PB8, MALREC7)
- Desk Dec 19: engine plan: finish Zone 1, then Godot; deep optimization and the big UI pass paused (ENG1, owner)
- Sound Dec 19: the full graveyard song in Toy Box drafted, 4:48, sections the RuneScape way (MUS5, showcase only)
- v0.726 Art 2: road take 4 drafted in the crossroads: dark dirt with lighter patches and a fine grain (ROAD1, showcase only)
- Art 1 Dec 19: the Bellringer's death: the bell lands on the ground and squashes the robe (his pixel note); Art 1 pixel notes shows boss frames as tiles again; showcase only (PB8)
- Sound Dec 18: Toy Box round 8 on the Sound showcase: the glass and choir parts start early enough to land on the beat (MUS5, showcase only)
- v0.721 Art 2: road take 3 drafted in the crossroads after his reference: plain dirt with a fine grain of tiny pits, no checker (ROAD1, showcase only)
- v0.722 Code: no freeze walking between areas, the next area is prepared ahead in slices (NEW1, 1 helper)
- v0.721 Sound: music 6 dB quieter in the game (LVL1); Toy Box round 7 drafted on the Sound showcase: low chords that fit the tune, levelled out, quieter (MUS5)
- Desk Dec 18: his Druid playthrough notes on the board (PLAY3 for Code, LVL1 for Sound)
- v0.720 Code: smoother fights and campfires on phones: sprites in front of flames or the target ring no longer stall the graphics chip (FPS6, 1 helper)
- Art 1 Dec 18: the Prior's wail anchor raised straight up from his side, no more waving over his head (his note); the Bellringer's full death on Art 1 pixel notes; showcase only (PB8)
- v0.717 Art 2: road take 2 drafted in the crossroads: plain worn dirt with ragged edges, the path up to Gnawbone the same dirt (ROAD1, showcase only; take 1's groove and cobbles were a no)
- v0.715 Art 2: the crossroads road pilot drafted, groove down the middle, ragged edges, a few broken cobbles at the crossing (ROAD1, showcase only)
- v0.713 Code: walking in Wolfwood and by borders smooth again: game work a frame 22-28 ms -> under 2 (FPS5)
- v0.709 Code: trees and props drawn once and reused, smoother zoomed out, pixel-identical (FPS4 pilot, 1 helper)
- v0.706 Art 2: the ashcaller in the game in 8 directions; owner's notes on the one-offs: one open grave, plain crypt walls, bridge rails, bank lamp and stone walk, wading fades at the shore, spilled urn, bigger bedrolls; ground and headstone pilots drafted (ED1c, ASH9, GRD1; 6 helpers)
- Desk Dec 18: Dungeon 1's boss gets his real name, Brother Iris (NAME2 to Code, owner)
- Desk Dec 18: the early gear chats' creative ideas saved in `docs/items.md` (no numbers), for items and Zone 2 gear (ITEM2)
- v0.700 Code: the FPS report logs detail, zoom and fingers per second (FPS4 deep dive, 4 helpers; findings on the board)
- v0.695 Code: walk into Gnawbone's pit from any side or tap it (PIT1); the Ruined Chapel down to 8 camps (4 pairs), more room, more XP a kill (CHAP1, owner)
- v0.693 Art 2: 15 Zone 1 one-offs fixed: one-deck bridge, bank yard, dug-up graves, rat burrows, soft mist, chapel fade, wading water, Dungeon 1 props (ED1b, 4 helpers)
- v0.691 Art 2: the ashcaller's cast from behind comes over the top and down; north-west robe edge fixed (ASH8, showcase only)
- v0.686 Code: the toll's ring breaks on cover: a gap behind the pillar or bell and a burst of stone dust (HOP2, owner)
- Sound Dec 18: our own soundbank (14 instruments) and a 1-minute graveyard sketch with a breakdown, drafts on the showcase only (MUS5, owner)
- Art 1 Dec 18: the Prior and Bellringer round 2 in 8 directions (his notes), Malrec the puppet round 2, showcase only (PB8, MALREC7); 3 helpers
- v0.684 Code: hopping taken out; the Bellringer's toll breaks on a pillar, the fallen bell or the bell mould between you and him (HOP2, owner)
- v0.683 Art 2: Malrec's toss take C drafted (showcase only); his eye no longer squints when hit (MALREC9, owner)
- v0.682 Sound: Wolfwood and the crossroads rebuilt at weirdness 2 like the graveyard, in the game (MUS3, MUS4, owner)
- v0.681 Code: Settings → Display → Detail (Full, Balanced, Light): fewer pixels for phones that run slow (FPS3, owner)
- v0.680 Code: on a phone, hold the FPS number half a second and let go to share or copy the FPS report (FPS3, owner)
- v0.678 Art 2: Malrec's toss, takes A (hang and dart) and B (loop from the circle) drafted next to the start-of-chat throw, showcase only (MALREC9, owner)
- v0.677 Art 1: the new Prior and Bellringer in 8 directions; three new Malrec looks (puppet, high priest, demon breaking through), showcase only (PB8, MALREC7, owner); 5 helpers
- v0.676 Art 2: Malrec's fires circle faster and opposite ways; his hit swings one out through you and it keeps going round (MALREC8, owner)
- v0.675 Code: an Update button on the start screen when a newer version is out; hops carry you over a bush or the fire instead of hovering; the horse hops lower (UPD1, HOP2, owner)
- v0.674 Art 1: the new Prior (C) and Bellringer (B) redrawn smaller so Malrec stays the biggest, rust robe for the Bellringer, showcase only (PB8, owner); 2 helpers

## Showcases
- Each area of work keeps its own showcase page (`tools/showcase/lane.py <lane>`, slugs in `tools/showcase/lanes.json`; Character, Mounts and Animation have one; Mounts' v0.223 round approved, others get one on their next clip). Send the owner that page's link.
- Working showcase = full archive ("Ashfen Hollow working showcase"); public showcase = curated reel ("Ashfen Hollow"). Showcase video draft 1 waits for owner notes.

## Open owner decisions
- Decided Nov 29 (Desk): no casting while moving; pet control bar built now (Code 0b); death = soul you walk back to, no repairs (Art 1c). New spells fill the bar in order (v0.521); putting spells on the bar is in UI2. Quest line built (v0.241): tune `QUEST_XP` after the timed run.
- Name: **Oren's Eye** (working name since v0.406; trademark search before final). Story: "Oren the maker" on the backlog. Hunter: no orb, prove kills with task-only trophy drops.
- Zone 2: levels 15–18 or 15–22; basic mount around level 10; faster climb / level cap; zones from a kit.
- Notes from the playthrough decide what Items and Balance do next.
