# Status: where things are right now

**Read this first.** Updated and copied to the claude.ai Project on every push, so a chat that can't reach GitHub yet still knows the current state. Detail lives in `docs/board.md` (Now has each chat's list, top to bottom).

Each chat edits only its own row of the chats table (**keep it to Last / Next / Waiting on owner, one line each**) and adds its own lines under Last shipped (**keep 15; move older lines to `docs/archive.md`**); push.sh merges status.md clashes on its own.

**Live version: v0.569** (Dec 14, 2026). Game: https://oracular-source.github.io/mobile-mmo/

**Goal (owner, Dec 13):** finish Zone 1 with everything in it, love pass included (`docs/zone1-finish.md`: fix and tune → tutorial and UI → love pass → final walk). It goes to more friends after the love pass (owner, Dec 14). Release roadmap on the board.

## Five chats: Code, Art 1, Art 2, Sound, Desk (owner, Nov 29; Art split in two late that night)
Build was renamed **Code**; Playtest became **Desk** (notes, ideas, design talks; never touches code). Sound split out of Code (Nov 29 night). Code, Art and Sound only build; long talks move to Desk. A feature needing code and art is done end to end by one chat. Parallel work happens inside a chat with helper agents: **as many as the job needs (owner, Nov 29), and say how many you used.** Push only with `bash tools/push.sh`.

| Chat (start phrase) | Next up (top to bottom) |
| --- | --- |
| **Code** ("Connect to GitHub. Code chat.") — bugs, balance, multiplayer, map, items, mounts code | **Last:** v0.568 buttons start on Small (one Button size setting); v0.565 new spell buttons, Menu, Settings and bags; v0.563 bigger minimap, sword panel with the chat log, see-through chat; v0.553 the quest orb (orb button gone), effects on one row; v0.548 portraits cropped by the owner; v0.545 top frames at size B, bars over monsters only for attacks from a distance; v0.540 orange spell bars; v0.534 the top frames and the map's ways out. **Next:** PF1 first (bug: pets and monsters stick beside gravestones), then the rest of UI2 (old-look windows, auto-loot, hints, soul marker), small SH1, then TU1. **Waiting on owner:** the new UI in play, and the six questions on the page "The new UI";  the frames and map questions on the Code lane showcase; a duo run (summon a boss as the guest, groups, Necro pulls); XP1 pacing and PN1 in play. |
| **Art 1** ("Connect to GitHub. Art chat." / "Art 1 chat.") — player characters | **Last:** v0.567 the Bard keeps his bare rapier at his hip while he plays, draws it to fight (owner); v0.562 Rogue, Monk, Ranger and Bard in 8 directions (owner OK'd); v0.552 Paladin, Shadow Knight and Cleric; casters turn with a moving enemy (CF1 step 1). 8 of 14 classes done. **Next:** robes: Wizard, Necromancer, Enchanter, Magician, Druid, Shaman (walk and main attack, plus CF1 step 2: aim casts in 8 directions), one helper each, one review round; then one signature skill per class in 8 directions. **Waiting on owner:** nothing. |
| **Art 2** ("Connect to GitHub. Art 2 chat.") — monsters, bosses, mounts, world | **Last:** v0.559 four pilots: the talk panel (gravedigger), the wizard's walk, crows that fly off and back, the crossroads → Wolfwood entrance; 4 helpers. **Next, once he OKs them:** the panel for all townsfolk, deer and rabbits (CR1), the other entrances (ED1); then M8 monsters in 8 directions (pilot: the crypt skeleton). **Waiting on owner:** the questions on the Art 2 showcase; a run through the cistern. |
| **Sound** ("Connect to GitHub. Sound chat.") — sound effects, music, ambience | **Last:** takes for the menders' heal, Ember Brand, the great wisp's Fire Ring, the Prior and the Bellringer vanishing, and a first voice test on the gravedigger, all on the Sound showcase (not in the game). **Next:** wire in his picks (S17 done then), voices for the rest of the town (VB1), then one master volume raise (MASTER1). **Waiting on owner:** those six picks; how Malrec feels with his wisps back. |
| **Desk** ("Connect to GitHub. Desk chat.") — owner's notes, ideas, design talks, what's waiting on him, watches every lane's queue | **Last:** Dec 14 23:45 capes idea for Zone 2 or 3 on the backlog (CAPE1, not decided); Dec 14 23:25 put PF1 at the front of Code's Next (owner); Dec 14 22:45 traced the shields on the class-pick screen and portrait page to old base pictures (SH1 on Code's list, not urgent). **Next:** PLAY1 watch list when he plays. Work split (owner OK'd Dec 14 21:45): Art 2 takes the tutorial's talk panel (TU1a) and the undead, cult and bosses in 8 directions (M8); Art 1 only player classes. Love pass finish line agreed (`docs/zone1-finish.md`). **Waiting on owner:** Elijah's and coworker's notes. |

## Last shipped (newest first; last 15, older lines in `docs/archive.md`)
- v0.568 Code: buttons start on Small, one Button size setting for all of them (owner)
- v0.566 Art 1: the Bard's rapier stays sheathed at his hip while he plays; one quick motion to sheathe and draw it (owner)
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
- Desk Dec 14 23:10: three bot-watch clips (Enchanter, Necromancer, Druid) on the "Bot watch" page; found the Druid bot ignoring a loose monster (PT3); no game change
- Desk Dec 14 22:50: group sims (duos first) planned for Zone 1's final walk, after the mana pass; no game change
- Desk Dec 14 22:45: SH1 on Code's list: classes show bare until they wear a shield, dagger or quiver; no game change
- Art 1 Dec 14 22:40: Paladin, Shadow Knight and Cleric in 8 directions, walk and main attack (draft, not in the game) (P8)
- v0.545 Code: top frames a size up, portraits on the face; bars over monsters only for attacks from a distance (UI1, owner)
- Sound Dec 14 22:40: the Skeleton King crumbles with sword and crown clanks, wolf snarl quieter; takes for his moves and the Bride's wail (S17)
- Art 1 Dec 14 22:15: attacks and casts face what they hit while you run away, every class, teammates too (owner)
- v0.541 Art 2: the frogs' croak redrawn: red mouth on the face, two beats, amber eyes (owner)
- v0.543 Art 2: the frogs' croak: red mouth on the face, red eyes, the sound's two beats timed to it (owner)
- v0.540 Code: monster spells fill an orange bar over their heads; the purple boss bar is gone (UI1, owner)
- v0.539 Art 1: the Warrior's main swing in 8 directions with a steel trail, for you and teammates (P8)

## Showcases
- Each area of work keeps its own showcase page (`tools/showcase/lane.py <lane>`, slugs in `tools/showcase/lanes.json`; Character, Mounts and Animation have one; Mounts' v0.223 round approved, others get one on their next clip). Send the owner that page's link.
- Working showcase = full archive ("Ashfen Hollow working showcase"); public showcase = curated reel ("Ashfen Hollow"). Showcase video draft 1 waits for owner notes.

## Open owner decisions
- Decided Nov 29 (Desk): no casting while moving; pet control bar built now (Code 0b); death = soul you walk back to, no repairs (Art 1c). New spells fill the bar in order (v0.521); putting spells on the bar is in UI2. Quest line built (v0.241): tune `QUEST_XP` after the timed run.
- Name: **Oren's Eye** (working name since v0.406; trademark search before final). Story: "Oren the maker" on the backlog. Hunter: no orb, prove kills with task-only trophy drops.
- Zone 2: levels 15–18 or 15–22; basic mount around level 10; faster climb / level cap; zones from a kit.
- Notes from the playthrough decide what Items and Balance do next.
