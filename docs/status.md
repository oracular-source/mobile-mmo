# Status: where things are right now

**Read this first.** Updated and copied to the claude.ai Project on every push, so a chat that can't reach GitHub yet still knows the current state. Detail lives in `docs/board.md` (Now has each chat's list, top to bottom).

Each chat edits only its own row of the chats table (**keep it to Last / Next / Waiting on owner, one line each**) and adds its own lines under Last shipped (**keep 15; move older lines to `docs/archive.md`**); push.sh merges status.md clashes on its own.

**Live version: v0.573** (Dec 15, 2026). Game: https://oracular-source.github.io/mobile-mmo/

**Goal (owner, Dec 13):** finish Zone 1 with everything in it, love pass included (`docs/zone1-finish.md`: fix and tune → tutorial and UI → love pass → final walk). It goes to more friends after the love pass (owner, Dec 14). Release roadmap on the board.

## Five chats: Code, Art 1, Art 2, Sound, Desk (owner, Nov 29; Art split in two late that night)
Build was renamed **Code**; Playtest became **Desk** (notes, ideas, design talks; never touches code). Sound split out of Code (Nov 29 night). Code, Art and Sound only build; long talks move to Desk. A feature needing code and art is done end to end by one chat. Parallel work happens inside a chat with helper agents: **as many as the job needs (owner, Nov 29), and say how many you used.** Push only with `bash tools/push.sh`.

| Chat (start phrase) | Next up (top to bottom) |
| --- | --- |
| **Code** ("Connect to GitHub. Code chat.") — bugs, balance, multiplayer, map, items, mounts code | **Last:** v0.573 soul on the maps, pick-up choices, new look on the map and start screen, bare classes on the pick screen; v0.572 gear and bags in one full window, sword rows highlighted; v0.569 buttons start on Small (one Button size setting); v0.565 new spell buttons, Menu, Settings and bags; v0.563 bigger minimap, sword panel with the chat log, see-through chat; v0.553 the quest orb (orb button gone), effects on one row; v0.548 portraits cropped by the owner; v0.545 top frames at size B, bars over monsters only for attacks from a distance; v0.540 orange spell bars; v0.534 the top frames and the map's ways out. **Next:** smooth zoom (UI2), then TU1. PF1 and the bots wait for the next balance pass. **Waiting on owner:** the new UI in play;  the frames and map questions on the Code lane showcase; a duo run (summon a boss as the guest, groups, Necro pulls); XP1 pacing and PN1 in play. |
| **Art 1** ("Connect to GitHub. Art chat." / "Art 1 chat.") — player characters | **Last:** v0.567 the Bard keeps his bare rapier at his hip while he plays, draws it to fight (owner); v0.562 Rogue, Monk, Ranger and Bard in 8 directions (owner OK'd); v0.552 Paladin, Shadow Knight and Cleric; casters turn with a moving enemy (CF1 step 1). 8 of 14 classes done. **Next:** robes: Wizard, Necromancer, Enchanter, Magician, Druid, Shaman (walk and main attack, plus CF1 step 2: aim casts in 8 directions), one helper each, one review round; then one signature skill per class in 8 directions. **Waiting on owner:** nothing. |
| **Art 2** ("Connect to GitHub. Art 2 chat.") — monsters, bosses, mounts, world | **Last:** v0.570 crossroads ↔ Wolfwood joined 1 for 1, the talk panel on all townsfolk, deer and rabbits hide and come back, the wizard's feet; 4 helpers. Owner OK'd the border, deer, rabbits and frogs (Dec 15). **Next:** (1) put the wizard's old front and back walk back (small, TU1a); (2) monsters seen past the border, crossroads ↔ Wolfwood first (ED1); (3) Wolfwood ↔ chapel 1 for 1; then M8 monsters in 8 directions (pilot: the crypt skeleton). With (1): the stable master and the wizard say their quotes in the panel only, and both windows get the new look (owner, Dec 15). Mark the v0.570 questions answered on the Art 2 showcase. **Waiting on owner:** a run through the cistern. |
| **Sound** ("Connect to GitHub. Sound chat.") — sound effects, music, ambience | **Last:** v0.571 the menders' heal, Ember Brand and Fire Ring with warning sparks, the Prior and the Bellringer vanishing, voices for all eight townsfolk (owner's picks); boss and monster sounds finished (S17). **Next:** one master volume raise (MASTER1), separate volume sliders, then music research. **Waiting on owner:** how Malrec feels with his wisps back. (Town voices and all v0.571 sounds approved Dec 15.) |
| **Desk** ("Connect to GitHub. Desk chat.") — owner's notes, ideas, design talks, what's waiting on him, watches every lane's queue | **Last:** Dec 14 23:45 capes idea for Zone 2 or 3 on the backlog (CAPE1, not decided); Dec 14 23:25 put PF1 at the front of Code's Next (owner); Dec 14 22:45 traced the shields on the class-pick screen and portrait page to old base pictures (SH1 on Code's list, not urgent). **Next:** PLAY1 watch list when he plays. Work split (owner OK'd Dec 14 21:45): Art 2 takes the tutorial's talk panel (TU1a) and the undead, cult and bosses in 8 directions (M8); Art 1 only player classes. Love pass finish line agreed (`docs/zone1-finish.md`). **Waiting on owner:** Elijah's and coworker's notes. |

## Last shipped (newest first; last 15, older lines in `docs/archive.md`)
- v0.573 Code: your soul on the maps, pick-up choices, map and start screen in the new look, pick screen shows bare classes (UI2, SH1)
- v0.572 Code: gear and bags in one full window like EverQuest; sword rows highlighted, no gold square (owner)
- v0.571 Sound: menders' heal, Ember Brand, Fire Ring, the Prior and the Bellringer vanishing, and voices for all townsfolk (S17, VB1, owner's picks)
- v0.570 Art 2: crossroads ↔ Wolfwood 1 for 1, everyone talks in the panel, deer and rabbits hide and come back, the wizard's feet (ED1, TU1a, CR1); 4 helpers
- v0.569 Code: buttons start on Small, one Button size setting for all of them (owner)
- v0.567 Art 1: the Bard's rapier hangs bare at his hip while he plays (no scabbard); one quick motion to put it away and draw it (owner)
- v0.565 Code: new spell buttons, Menu, Settings and bags, no corner pins (UI1, UI2, owner)
- v0.564 Sound: takes for the menders, Ember Brand, Fire Ring, the vanishing bosses and the gravedigger's voice (showcase only; S17, VB1)
- v0.563 Code: bigger minimap, sword panel (Pick next, Auto, Chat log), see-through chat, log holds still (UI1, owner)
- v0.562 Art 1: Rogue, Monk, Ranger and Bard in 8 directions, walk and main attack; arrows leave the bow toward the enemy (P8, owner OK'd)
- Art 1 Dec 14 23:45: Rogue, Monk, Ranger and Bard in 8 directions, walk and main attack (draft, not in the game); 4 helpers (P8)
- v0.560 Sound: Malrec's candle wisps work again; sounds for the Prior's hands, Candle Wake and the cult's bolts (S17)
- v0.555 Sound: the Skeleton King growls when he spots you and his hits land heavy; takes for the Prior, Malrec and the cult (S17)
- v0.553 Code: the quest orb: the orb starts the quest line, no orb button; effects on one row (UI1, owner)
- v0.552 Art 1: Paladin, Shadow Knight and Cleric in 8 directions, walk and main attack, teammates too (P8, owner OK'd)
- v0.551 Sound: the Skeleton King's moves and the Weeping Bride's scream have their sounds; no crown clink (S17)
- v0.549 Art 1: while you cast at an enemy that moves, you turn with it, every class (CF1 step 1, owner)
- v0.548 Code: portraits cropped by the owner; yours shows your armour without the weapon (UI1)
- Desk Dec 14 23:20: PF1 (pets and monsters stick beside gravestones, real game bug) on Code's list; human-like bots, bot watching and group sims on the back burner (owner); no game change

## Showcases
- Each area of work keeps its own showcase page (`tools/showcase/lane.py <lane>`, slugs in `tools/showcase/lanes.json`; Character, Mounts and Animation have one; Mounts' v0.223 round approved, others get one on their next clip). Send the owner that page's link.
- Working showcase = full archive ("Ashfen Hollow working showcase"); public showcase = curated reel ("Ashfen Hollow"). Showcase video draft 1 waits for owner notes.

## Open owner decisions
- Decided Nov 29 (Desk): no casting while moving; pet control bar built now (Code 0b); death = soul you walk back to, no repairs (Art 1c). New spells fill the bar in order (v0.521); putting spells on the bar is in UI2. Quest line built (v0.241): tune `QUEST_XP` after the timed run.
- Name: **Oren's Eye** (working name since v0.406; trademark search before final). Story: "Oren the maker" on the backlog. Hunter: no orb, prove kills with task-only trophy drops.
- Zone 2: levels 15–18 or 15–22; basic mount around level 10; faster climb / level cap; zones from a kit.
- Notes from the playthrough decide what Items and Balance do next.
