# Status: where things are right now

**Read this first.** Updated and copied to the claude.ai Project on every push, so a chat that can't reach GitHub yet still knows the current state. Detail lives in `docs/board.md` (Now has each chat's list, top to bottom).

Each chat edits only its own row of the chats table (**keep it to Last / Next / Waiting on owner, one line each**) and adds its own lines under Last shipped (**keep 15; move older lines to `docs/archive.md`**); push.sh merges status.md clashes on its own.

**Live version: v0.600** (Dec 15, 2026). Game: https://oracular-source.github.io/mobile-mmo/

**Goal (owner, Dec 13):** finish Zone 1 with everything in it, love pass included (`docs/zone1-finish.md`: fix and tune → tutorial and UI → love pass → final walk). It goes to more friends after the love pass (owner, Dec 14). Release roadmap on the board.

## Five chats: Code, Art 1, Art 2, Sound, Desk (owner, Nov 29; Art split in two late that night)
Build was renamed **Code**; Playtest became **Desk** (notes, ideas, design talks; never touches code). Sound split out of Code (Nov 29 night). Code, Art and Sound only build; long talks move to Desk. A feature needing code and art is done end to end by one chat. Parallel work happens inside a chat with helper agents: **as many as the job needs (owner, Nov 29), and say how many you used.** Push only with `bash tools/push.sh`.

| Chat (start phrase) | Next up (top to bottom) |
| --- | --- |
| **Code** ("Connect to GitHub. Code chat.") — bugs, balance, multiplayer, map, items, mounts code | **Last:** v0.596 the whole wizard tutorial behind `?tut` (ring and enchanting taught by doing, every townsperson, quest last), level 10 call, the camera stays put when you talk (CAM1), the target ring no longer lights whoever stands in front (RING1); v0.584 the tutorial's opening as a pilot (open the game with `?tut`, or `?tut=2` for the skip); the orb is called the Seeing Stone; v0.580 zoom stops dead at both ends (owner); v0.577 smooth zoom (glides, one step closer and further, slider with Far / Normal / Close); v0.573 soul on the maps, pick-up choices, new look on the map and start screen, bare classes on the pick screen; v0.572 gear and bags in one full window, sword rows highlighted; v0.569 buttons start on Small (one Button size setting); v0.565 new spell buttons, Menu, Settings and bags; v0.563 bigger minimap, sword panel with the chat log, see-through chat; v0.553 the quest orb (orb button gone), effects on one row; v0.548 portraits cropped by the owner; v0.545 top frames at size B, bars over monsters only for attacks from a distance; v0.540 orange spell bars; v0.534 the top frames and the map's ways out. **Next:** his notes from a full run of the tutorial, then switch it on for new characters (`TUT_LIVE` in js/tutorial.js). PF1 and the bots wait for the next balance pass. **Waiting on owner:** a full run of the tutorial (`?tut`, `?tut=2`); the new UI in play;  the frames and map questions on the Code lane showcase; a duo run (summon a boss as the guest, groups, Necro pulls); XP1 pacing and PN1 in play. |
| **Art 2** ("Connect to GitHub. Art 2 chat.") — monsters, bosses, mounts, world | **Last:** v0.597 round 2 of the king, corpse and bride on the showcase (his notes; 3 helpers); v0.592 the last two borders 1 for 1: Town 1's gate and graveyard ↔ Wolfwood (ED1); the shambling corpse, Skeleton King and Weeping Bride in 8 directions, drafts (M8; 3 helpers). **Next:** on his OK, put those three in the game (what each needs is on M8), then the chapel cult in 8 directions; 19 missing item pictures (UI2). **Waiting on owner:** round 2 and its three questions on the Art 2 showcase; a run through the cistern. |
| **Art 1** ("Connect to GitHub. Art chat." / "Art 1 chat.") — player characters | **Last:** v0.598 the Warrior's skills in 8 directions (Shield Bash, Hamstring, Cleave, Throw Stone, Taunt, bare fists; draft, not in the game); the Shaman's spear stops inside the enemy (owner: "looks a lot better now"); v0.590 all 14 classes walk and do their main attack in 8 directions. **Next (P8b, every skill, class by class):** on his OK, the Warrior's go in the game (`python3 tools/player_dirs_skills.py`), then Paladin, Shadow Knight and Cleric, then Rogue, Monk, Ranger, Bard, then the robes' summons and heals; one helper per class. **Waiting on owner:** the Warrior's skills on the Art lane showcase (2 short questions). |
| **Sound** ("Connect to GitHub. Sound chat.") — sound effects, music, ambience | **Last:** v0.581 three town music takes (showcase only); v0.578 softer drops; v0.576 every sound up 20%, plus Master volume and Town voices sliders (MASTER1); v0.571 the last boss and cult sounds, voices for all eight townsfolk. **Next:** his pick of the town music into the game, with a Music slider (MUS1). **Waiting on owner:** the three town music takes on the Sound showcase; how Malrec feels with his wisps back. (Town voices and all v0.571 sounds approved Dec 15.) |
| **Desk** ("Connect to GitHub. Desk chat.") — owner's notes, ideas, design talks, what's waiting on him, watches every lane's queue | **Last:** Dec 15 15:45 his tutorial test notes to Code (CAM1, TU1), script updated with his picks; target ring bug traced (RING1); every area crossing walked and measured, the last two to Art 2 (ED1); linked spells idea (LINK1); Dec 14 23:45 capes idea for Zone 2 or 3 on the backlog (CAPE1, not decided); Dec 14 23:25 put PF1 at the front of Code's Next (owner); Dec 14 22:45 traced the shields on the class-pick screen and portrait page to old base pictures (SH1 on Code's list, not urgent). **Next:** PLAY1 watch list when he plays. Work split (owner OK'd Dec 14 21:45): Art 2 takes the tutorial's talk panel (TU1a) and the undead, cult and bosses in 8 directions (M8); Art 1 only player classes. Love pass finish line agreed (`docs/zone1-finish.md`). **Waiting on owner:** Elijah's and coworker's notes. |

## Last shipped (newest first; last 15, older lines in `docs/archive.md`)
- v0.598 Art 1: the Warrior's skills in 8 directions, each its own move (draft on the Art lane showcase, not in the game; P8b pilot)
- v0.597 Art 1: the Warrior's skills in 8 directions, each its own move (draft on the Art lane showcase, not in the game; P8b pilot)
- v0.596 Code: the whole wizard tutorial (test links only until the owner's OK), the stone calls at level 10, camera stays put when you talk, no light stripe from the target ring (TU1, CAM1, RING1, owner)
- v0.594 Art 1: the Shaman's spear slides through his hand and stops inside the enemy in all 8 directions (owner)
- v0.592 Art 2: Town 1's gate and graveyard ↔ Wolfwood join 1 for 1, every outdoor border done; corpse, Skeleton King and Weeping Bride in 8 directions, drafts (ED1, M8); 3 helpers
- v0.590 Art 1: the last five robes live, all 14 classes in 8 directions; the skull's eyes, the totem's face and the book now turn with him (P8, CF1 done, owner OK'd)
- v0.587 Art 2: the tower bell rings once per swing, four rings, owner's pick (CR1; Sound: see the card)
- v0.586 Art 2: the crypt skeleton live in 8 directions, his swing away redrawn; the bell rings as it arrives, three speeds drafted (M8, CR1)
- v0.585 Art 2: crossroads ↔ graveyard 1 for 1, the tower bell swings as it tolls; the crypt skeleton in 8 directions, draft (ED1, CR1, M8); 2 helpers
- v0.584 Code: the wizard tutorial's opening, pilot behind `?tut` (TU1); Wizard's Orb renamed Seeing Stone; zoom stops dead at both ends (v0.580)
- v0.581 Sound: three takes of town music on the Sound showcase, not in the game (MUS1, owner)
- v0.581 Art 1: the Wizard in 8 directions is in the game: walks, aims and turns with the enemy while casting, open hand when unarmed (P8, CF1 step 2, owner OK'd)
- v0.583 Art 1: the Wizard's bare-handed arms are shorter south-east and south-west (owner); the other five robes drafted (showcase only; P8); 5 helpers
- v0.579 Art 2: the next area's monsters show before you cross, Wolfwood ↔ chapel 1 for 1, the stable master and the wizard speak only in the panel, the wizard's old walk, the slim Mount button (ED1, TU1a, owner); 2 helpers
- v0.578 Sound: loot sounds turned down to a sword hit's level (owner)
- v0.577 Code: smooth zoom, one step closer and one further, slider and quick picks in Settings (UI2)
- v0.576 Sound: every sound up 20% together, balance unchanged; Master volume slider at the top of Settings, Town voices slider (owner) (MASTER1)
- v0.575 Art 1: the Wizard in 8 directions with casts that aim and turn with the enemy (draft on the Art lane showcase, not in the game; P8, CF1 step 2)
- v0.573 Code: your soul on the maps, pick-up choices, map and start screen in the new look, pick screen shows bare classes (UI2, SH1)
- v0.572 Code: gear and bags in one full window like EverQuest; sword rows highlighted, no gold square (owner)
- v0.571 Sound: menders' heal, Ember Brand, Fire Ring, the Prior and the Bellringer vanishing, and voices for all townsfolk (S17, VB1, owner's picks)
- v0.570 Art 2: crossroads ↔ Wolfwood 1 for 1, everyone talks in the panel, deer and rabbits hide and come back, the wizard's feet (ED1, TU1a, CR1); 4 helpers
- v0.569 Code: buttons start on Small, one Button size setting for all of them (owner)
- v0.567 Art 1: the Bard's rapier hangs bare at his hip while he plays (no scabbard); one quick motion to put it away and draw it (owner)
- v0.565 Code: new spell buttons, Menu, Settings and bags, no corner pins (UI1, UI2, owner)

## Showcases
- Each area of work keeps its own showcase page (`tools/showcase/lane.py <lane>`, slugs in `tools/showcase/lanes.json`; Character, Mounts and Animation have one; Mounts' v0.223 round approved, others get one on their next clip). Send the owner that page's link.
- Working showcase = full archive ("Ashfen Hollow working showcase"); public showcase = curated reel ("Ashfen Hollow"). Showcase video draft 1 waits for owner notes.

## Open owner decisions
- Decided Nov 29 (Desk): no casting while moving; pet control bar built now (Code 0b); death = soul you walk back to, no repairs (Art 1c). New spells fill the bar in order (v0.521); putting spells on the bar is in UI2. Quest line built (v0.241): tune `QUEST_XP` after the timed run.
- Name: **Oren's Eye** (working name since v0.406; trademark search before final). Story: "Oren the maker" on the backlog. Hunter: no orb, prove kills with task-only trophy drops.
- Zone 2: levels 15–18 or 15–22; basic mount around level 10; faster climb / level cap; zones from a kit.
- Notes from the playthrough decide what Items and Balance do next.
