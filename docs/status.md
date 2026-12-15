# Status: where things are right now

**Read this first.** Updated and copied to the claude.ai Project on every push, so a chat that can't reach GitHub yet still knows the current state. Detail lives in `docs/board.md` (Now has each chat's list, top to bottom).

Each chat edits only its own row of the chats table (**keep it to Last / Next / Waiting on owner, one line each**) and adds its own lines under Last shipped (**keep 15; move older lines to `docs/archive.md`**); push.sh merges status.md clashes on its own.

**Live version: v0.523** (Dec 14, 2026). Game: https://oracular-source.github.io/mobile-mmo/

**Goal (owner, Nov 30):** this week the owner and his wife play Zone 1 through as often as they can; next week one big Zone 1 pass (music, art, honing), then Zone 1 to friends next week. Release roadmap (friends → closed alpha with a real server → public early access) on the board.

## Five chats: Code, Art 1, Art 2, Sound, Desk (owner, Nov 29; Art split in two late that night)
Build was renamed **Code**; Playtest became **Desk** (notes, ideas, design talks; never touches code). Sound split out of Code (Nov 29 night). Code, Art and Sound only build; long talks move to Desk. A feature needing code and art is done end to end by one chat. Parallel work happens inside a chat with helper agents: **as many as the job needs (owner, Nov 29), and say how many you used.** Push only with `bash tools/push.sh`.

| Chat (start phrase) | Next up (top to bottom) |
| --- | --- |
| **Code** ("Connect to GitHub. Code chat.") — bugs, balance, multiplayer, map, items, mounts code | **Last:** v0.521 EL1 bugs (summoned bosses seen by everyone, spell bar in order), HB2b, GY1 (wade in the graveyard), HB3 draw-order pilot in Town 1. **Next:** HB3 to every area once OK'd (one switch), UI1 (pilot: the top frames), MAP1 (minimap tap bug first), TU1. **Waiting on owner:** HB3 OK after a walk round Town 1; a duo run (summon a boss as the guest, groups, Necro pulls); XP1 pacing and PN1 in play. |
| **Art 1** ("Connect to GitHub. Art chat." / "Art 1 chat.") — player characters | **Last:** v0.489 Greyfang's side head (forehead, slimmer snout); P8 Warrior unarmed in 8 directions in the game (v0.478/0.481); armed Warrior (sword + shield per direction) round 7 drafted, right-handed; facing east the sword is held up in the near hand with a 4-pixel shield edge. **Next:** armed set into the game, attacks one-for-one, then the other 13 classes. **Waiting on owner:** armed round 7 (east view). |
| **Art 2** ("Connect to GitHub. Art 2 chat.") — monsters, bosses, mounts, world | **Last:** v0.519 batch (3 helpers): FL1 flames hide behind you when you stand in front + light shaft beams, HS1 horses snort and toss their heads (paddock + stable), SB1 stable master sells the horse; v0.514 new bank (temple front). v0.522: breath puff off the horse toss (owner). v0.519 round OK'd. **Waiting on owner:** a run through the cistern. **Next (parallel batch, pilot first):** ED1 edges from GEO1 (pilot one area), GD1 gravedigger's corner, FROG1 frog's rock; then CR1 critters (crows pilot), RF2, RS1. |
| **Art 1** ("Connect to GitHub. Art chat." / "Art 1 chat.") — player characters | **Last:** v0.489 Greyfang's side head (forehead, slimmer snout); P8 Warrior unarmed in 8 directions in the game (v0.478/0.481); armed Warrior (sword + shield per direction) round 7 drafted, right-handed; facing east the sword is held up in the near hand with a 4-pixel shield edge. **Next:** armed set into the game (approved), attacks one-for-one, then the other 13 classes. **Waiting on owner:** nothing; round 7 approved 19:57, next chat wires it into the game. |
| **Art 2** ("Connect to GitHub. Art 2 chat.") — monsters, bosses, mounts, world | **Last:** v0.519 batch (3 helpers): FL1 flames hide behind you when you stand in front + light shaft beams, HS1 horses snort and toss their heads (paddock + stable), SB1 stable master sells the horse; v0.514 new bank (temple front). **Waiting on owner:** the v0.519 round on the Art 2 showcase (shaft beam everywhere or Dungeon 1 only, breath puff brightness, stable master look/spot); a run through the cistern. **Next (parallel batch, pilot first):** ED1 edges from GEO1 (pilot one area), GD1 gravedigger's corner, FROG1 frog's rock; then CR1 critters (crows pilot), RF2, RS1. |
| **Sound** ("Connect to GitHub. Sound chat.") — sound effects, music, ambience | **Last:** v0.523 the Bellringer's Toll sounds (cracked bell, no wind-up sound); spells and wading splash a little softer; fish leap approved. **Next:** S17, the other silent monster and boss moves; then one master volume raise (MASTER1). **Waiting on owner:** spell and splash level in play. |
| **Desk** ("Connect to GitHub. Desk chat.") — owner's notes, ideas, design talks, what's waiting on him, watches every lane's queue | **Dec 14 evening:** TU1 wizard tutorial script approved (`docs/tutorial-script.md`, review page "Wizard tutorial script"; ready for Code after Phase A); new rules (backed-up lanes run 2–3 cards at once; big changes pilot on one example first); cards SB1 stable master, FROG1, critter rule in CR1, PXN1 Pixel notes routing; backlog: Oren the maker, the rift, smith takes blues/pinks, wading at edges, Ironshell shell-hide. **Now:** status and board trimmed (board 195 → 35 KB, old text in `docs/archive.md`). **Waiting on owner:** Elijah's and coworker's notes; PLAY1 watch list when he plays. |

## Last shipped (newest first; last 15, older lines in `docs/archive.md`)
- v0.523 Sound: the Bellringer's Toll has its cracked bell; spells and the wading splash a little softer (S17)
- v0.522 Art 2: horses' head toss without the breath puff (owner); all 69 Zone 1 flames checked hidden behind you
- v0.521 Code: summoned bosses show for everyone, spell bars fill in order, graveyard wading, loose coffin lids walk-over, draw-order pilot in Town 1 (EL1, HB2b, GY1, HB3 pilot)
- v0.519 Art 2: flames hide behind you when you stand in front (FL1), horses snort and toss their heads (HS1), stable master sells the horse (SB1); 3 helpers
- v0.517 Sound: fish sound as they leap out, not only landing; spells quieter and evened; Bellringer's Toll takes on the Sound showcase (S17)
- Art 1 Dec 14: P8 armed round 6: east sword in the near hand, lowered (draft)
- v0.514 Art 2: Town 1's bank redrawn as a temple front (steps, four columns, gold coin pediment, bronze doors) (TB1, owner picked A of 3)
- Desk Dec 14: trimmed status (44 → 7 KB) and the whole board (195 → 35 KB); everything moved to docs/archive.md, nothing deleted
- Desk Dec 14: FROG1 card for Art 2; critters come and go out of sight (rule + CR1, pilot crows first); no game change
- Sound: the creek rolls a little faster, same sound (S16d)
- Desk Dec 14: rule: pilot first (one example, owner confirms), then fan out with helpers (CLAUDE.md, board); no game change
- Desk Dec 14: rule: backed-up lanes run 2–3 cards at once with helpers, batch reviews (CLAUDE.md, board); no game change
- Desk Dec 14: TU1 opener "another one"; stable master card SB1 for Art 2 (sells the horse instead of the wizard); no game change
- Desk Dec 14: TU1 script approved (new opener, gravedigger carries the eye line); no game change
- Sound: the creek rolls again, low notes only, whisper reach (S16c)
- Desk Dec 14: TU1 script round 3 (banker, Old Wick's eye line); script approved but the opener; no game change
- Code Dec 14 19:15: owner reviewed HB2 ("a lot better"); next Code chat: HB2b (coffin lids walk-over, Town 1 small stone block walk-behind), then HB3 (walk-behind/draw order audit); no game change

## Showcases
- Each area of work keeps its own showcase page (`tools/showcase/lane.py <lane>`, slugs in `tools/showcase/lanes.json`; Character, Mounts and Animation have one; Mounts' v0.223 round approved, others get one on their next clip). Send the owner that page's link.
- Working showcase = full archive ("Ashfen Hollow working showcase"); public showcase = curated reel ("Ashfen Hollow"). Showcase video draft 1 waits for owner notes.

## Open owner decisions
- Decided Nov 29 (Desk): no casting while moving; pet control bar built now (Code 0b); death = soul you walk back to, no repairs (Art 1c). Still open: new spells auto-fill the bar; spellbook drag-and-drop in the UI pass. Quest line built (v0.241): tune `QUEST_XP` after the timed run.
- Name: **Oren's Eye** (working name since v0.406; trademark search before final). Story: "Oren the maker" on the backlog. Hunter: no orb, prove kills with task-only trophy drops.
- Boss pass idea (backlog): Gnawbone's rats run faster; Skeleton King rips off his head and bats pour out of his body (replaces his skeleton adds); owner thinking it over.
- Zone 2: levels 15–18 or 15–22; basic mount around level 10; faster climb / level cap; zones from a kit.
- Notes from the playthrough decide what Items and Balance do next.
