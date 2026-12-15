# Status: where things are right now

**Read this first.** Updated and copied to the claude.ai Project on every push, so a chat that can't reach GitHub yet still knows the current state. Detail lives in `docs/board.md` (Now has each chat's list, top to bottom).

Each chat edits only its own row of the chats table (**keep it to Last / Next / Waiting on owner, one line each**) and adds its own lines under Last shipped (**keep 15; move older lines to `docs/archive.md`**); push.sh merges status.md clashes on its own.

**Live version: v0.537** (Dec 14, 2026). Game: https://oracular-source.github.io/mobile-mmo/

**Goal (owner, Dec 13):** finish Zone 1 with everything in it, love pass included (`docs/zone1-finish.md`: fix and tune → tutorial and UI → love pass → final walk). It goes to more friends after the love pass (owner, Dec 14). Release roadmap on the board.

## Five chats: Code, Art 1, Art 2, Sound, Desk (owner, Nov 29; Art split in two late that night)
Build was renamed **Code**; Playtest became **Desk** (notes, ideas, design talks; never touches code). Sound split out of Code (Nov 29 night). Code, Art and Sound only build; long talks move to Desk. A feature needing code and art is done end to end by one chat. Parallel work happens inside a chat with helper agents: **as many as the job needs (owner, Nov 29), and say how many you used.** Push only with `bash tools/push.sh`.

| Chat (start phrase) | Next up (top to bottom) |
| --- | --- |
| **Code** ("Connect to GitHub. Code chat.") — bugs, balance, multiplayer, map, items, mounts code | **Last:** v0.534 UI1 pilot (the two top frames, effect rows, quest line) and MAP1 (ways out always on the map, levels on a tap, smoother zoom and drag). **Next:** the rest of UI1 (right column, chat log, spell buttons) once the frames are OK'd, then TU1. **Waiting on owner:** the frames and map questions on the Code lane showcase; a duo run (summon a boss as the guest, groups, Necro pulls); XP1 pacing and PN1 in play. |
| **Art 1** ("Connect to GitHub. Art chat." / "Art 1 chat.") — player characters | **Last:** v0.538 the Warrior's main sword swing in 8 directions with a steel trail, toward the enemy, teammates too; v0.528 armed Warrior walks and stands in 8 directions. **Next:** fan out by body type: Paladin, Shadow Knight and Cleric first (walk and main attack in 8 directions), then light fighters, then robes; skill moves after. **Waiting on owner:** the swing's feel in a real fight. |
| **Art 2** ("Connect to GitHub. Art 2 chat.") — monsters, bosses, mounts, world | **Last:** v0.519 batch (3 helpers): FL1 flames hide behind you when you stand in front + light shaft beams, HS1 horses snort and toss their heads (paddock + stable), SB1 stable master sells the horse; v0.514 new bank (temple front). v0.522: breath puff off the horse toss (owner). v0.519 round OK'd. v0.530: ED1 closed edges in every outdoor area following GEO1, dark rock past the rat tunnel; rares lit as before without the glowing shadow (RS1, v0.531). v0.533 (1 helper): GD1 the gravedigger's corner, FROG1 the frog's rock. **Waiting on owner:** a look at both; a run through the cistern. **Next (Desk, Dec 14):** TU1a the tutorial's talk panel + walking wizard (pilot: the gravedigger), then CR1 critters (crows pilot), ED1's entrances (pilot crossroads → Wolfwood), then M8 monsters in 8 directions (pilot: the crypt skeleton). |
| **Art 1** ("Connect to GitHub. Art chat." / "Art 1 chat.") — player characters | **Last:** v0.528 armed Warrior (sword + shield) walks and stands in 8 directions, teammates too; main swing drafted in 8 directions. **Next:** swing into the game once OK'd, then his skill thrust and bare punches, then the other 13 classes. **Waiting on owner:** north and south redrawn as slashes, A plain or B trail (Art lane showcase, v0.533 round). |
| **Art 2** ("Connect to GitHub. Art 2 chat.") — monsters, bosses, mounts, world | **Last:** v0.537 every frog climbs back out of the water, lockbox moved to the graves as the reward, shovel handle (owner's notes); v0.533 the gravedigger's corner and the frog's rock (OK'd 21:33); v0.530 closed edges everywhere. **Waiting on owner:** a run through the cistern. **Next:** TU1a the tutorial's talk panel + walking wizard (pilot: the gravedigger), then CR1 critters (crows pilot), ED1's entrances (pilot crossroads → Wolfwood), then M8 monsters in 8 directions (pilot: the crypt skeleton). |
| **Sound** ("Connect to GitHub. Sound chat.") — sound effects, music, ambience | **Last:** Dec 14 21:45 monster sound check (zombies quieter, all cries evened, spells a teeny bit lower); round 2 move takes on the Sound showcase: Greyfang's howl, the boar's charge, Gnawbone's squeal and rats. **Next:** wire the picks, then the remaining silent moves (S17); then one master volume raise (MASTER1). **Waiting on owner:** A or B for the three moves; zombies in play. |
| **Desk** ("Connect to GitHub. Desk chat.") — owner's notes, ideas, design talks, what's waiting on him, watches every lane's queue | **Last:** Dec 14 21:30 check of every lane: board cleaned again (old Art 1 text had come back in a merge), finished Art 2 cards archived, push.sh now stops archived text from returning. **Next:** PLAY1 watch list when he plays. Work split (owner OK'd Dec 14 21:45): Art 2 takes the tutorial's talk panel (TU1a) and the undead, cult and bosses in 8 directions (M8); Art 1 only player classes. Love pass finish line agreed (`docs/zone1-finish.md`). **Waiting on owner:** Elijah's and coworker's notes. |

## Last shipped (newest first; last 15, older lines in `docs/archive.md`)
- v0.538 Art 1: the Warrior's main swing in 8 directions with a steel trail, for you and teammates (P8)
- v0.537 Art 2: every Zone 1 frog climbs back out; lockbox by the graves opens once both corpses are down; spade handle; smaller croak (GD1, CR1)
- Sound Dec 14 21:45: zombies quieter, all monster cries evened, spells a teeny bit lower; howl, charge and squeal takes on the Sound showcase (S17)
- v0.534 Code: new top frames with portraits, effect timers and a quest line (UI1 pilot); ways out always on the map (MAP1)
- Desk Dec 14: lane check; board cleaned again, push.sh stops archived board text from coming back; no game change
- v0.533 Art 2: the gravedigger's corner (GD1) and the frog's rock (FROG1); waiting corpses can't be targeted before they rise; 1 helper
- v0.531 Art 2: rare spawns lit the way they were, without the glowing shadow; rim removed (RS1)
- v0.530 Art 2: closed edges in every outdoor area, following the geography pass; dark rock past the rat tunnel; rares glow without lighting the ground (ED1, RS1)
- v0.529 Code: all Zone 1 water is wadeable (rat tunnel pool, chapel herb pond) (GY1b, owner)
- v0.528 Art 1: the armed Warrior faces 8 directions, for you and teammates; main swing draft (P8)
- v0.527 Code: whatever you walk behind covers you, in every area; posts never fade; the map opens on release (HB3, MAP1 step 0)
- v0.526 Art 2: pilot of closed area edges in the Ruined Chapel (ED1), no glowing circle under rare spawns (RS1)
- v0.525 Sound: the Bellringer's Toll has its cracked bell; spells and the wading splash a little softer (S17)
- v0.522 Art 2: horses' head toss without the breath puff (owner); all 69 Zone 1 flames checked hidden behind you
- v0.521 Code: summoned bosses show for everyone, spell bars fill in order, graveyard wading, loose coffin lids walk-over, draw-order pilot in Town 1 (EL1, HB2b, GY1, HB3 pilot)
- v0.519 Art 2: flames hide behind you when you stand in front (FL1), horses snort and toss their heads (HS1), stable master sells the horse (SB1); 3 helpers
- v0.517 Sound: fish sound as they leap out, not only landing; spells quieter and evened; Bellringer's Toll takes on the Sound showcase (S17)
- Art 1 Dec 14: P8 armed round 6: east sword in the near hand, lowered (draft)

## Showcases
- Each area of work keeps its own showcase page (`tools/showcase/lane.py <lane>`, slugs in `tools/showcase/lanes.json`; Character, Mounts and Animation have one; Mounts' v0.223 round approved, others get one on their next clip). Send the owner that page's link.
- Working showcase = full archive ("Ashfen Hollow working showcase"); public showcase = curated reel ("Ashfen Hollow"). Showcase video draft 1 waits for owner notes.

## Open owner decisions
- Decided Nov 29 (Desk): no casting while moving; pet control bar built now (Code 0b); death = soul you walk back to, no repairs (Art 1c). New spells fill the bar in order (v0.521); putting spells on the bar is in UI2. Quest line built (v0.241): tune `QUEST_XP` after the timed run.
- Name: **Oren's Eye** (working name since v0.406; trademark search before final). Story: "Oren the maker" on the backlog. Hunter: no orb, prove kills with task-only trophy drops.
- Zone 2: levels 15–18 or 15–22; basic mount around level 10; faster climb / level cap; zones from a kit.
- Notes from the playthrough decide what Items and Balance do next.
