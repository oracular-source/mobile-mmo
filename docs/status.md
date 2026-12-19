# Status: where things are right now

**Read this first.** Updated and copied to the claude.ai Project on every push, so a chat that can't reach GitHub yet still knows the current state. Detail lives in `docs/board.md` (Now has each chat's list, top to bottom).

Each chat edits only its own row of the chats table (**keep it to Last / Next / Waiting on owner, one line each**) and adds its own lines under Last shipped (**keep 15; move older lines to `docs/archive.md`**); push.sh merges status.md clashes on its own.

**Live version: v0.684** (Dec 18, 2026). Game: https://oracular-source.github.io/mobile-mmo/

**Goal (owner, Dec 13):** finish Zone 1 with everything in it, love pass included (`docs/zone1-finish.md`: fix and tune → tutorial and UI → love pass → final walk). It goes to more friends after the love pass (owner, Dec 14). Release roadmap on the board.

## Five chats: Code, Art 1, Art 2, Sound, Desk (owner, Nov 29; Art split in two late that night)
Build was renamed **Code**; Playtest became **Desk** (notes, ideas, design talks; never touches code). Sound split out of Code (Nov 29 night). Code, Art and Sound only build; long talks move to Desk. A feature needing code and art is done end to end by one chat. Parallel work happens inside a chat with helper agents: **as many as the job needs (owner, Nov 29), and say how many you used.** Push only with `bash tools/push.sh`. **Questions for the owner go on the page they're about, under the artifact, not in the reply (owner, Dec 15, every chat).**

| Chat (start phrase) | Next up (top to bottom) |
| --- | --- |
| **Code** ("Connect to GitHub. Code chat.") — bugs, balance, multiplayer, map, items, mounts code | **Last:** v0.686 the toll's ring breaks on cover (a gap and stone dust); v0.684 hopping taken out, the Bellringer's toll dodged with cover (two pillars in his foundry) (HOP2); v0.681 Settings → Display → Detail to speed up phones (FPS3); v0.680 phones: hold the FPS number to share the report (FPS3); v0.675 an Update button on the start screen (UPD1); the hop carries you over instead of hovering, the horse hops lower (HOP2 take 2); v0.671 hop pilot in the crossroads and monsters no longer stuck on props (PF1). **Next:** FPS3 once his reports are in; then BAL2, the Zone 1 balance block; PIT1 and CHAP1 fit in between; NEW1 on the back burner. **Waiting on owner:** FPS reports on Balanced and Light detail (FPS3: his S23+ runs ~30 fps, the lighting step takes 16-26 ms); how the new pace feels, and how the Druid feels (the Monk: "doesn't feel like it was changed", noted on PASS1a). |
| **Art 2** ("Connect to GitHub. Art 2 chat.") — monsters, bosses, mounts, world | **Last:** v0.683 Malrec's toss take C drafted, his eye no longer squints when hit (MALREC9); **Malrec handed to Art 1 (owner, Dec 18 19:47).** **Next:** ED1b, the Zone 1 audit's small one-offs (helpers, one review page); then M8, the ashcaller and the rest of the cult in 8 directions, once he OKs the ashcaller. **Waiting on owner:** the ashcaller (Art 2 showcase). |
| **Art 1** ("Connect to GitHub. Art chat." / "Art 1 chat.") — player characters | **Last:** Dec 18 round 2 of the Prior and Bellringer in 8 directions from his notes; Malrec the puppet (his pick) round 2 with new fire; showcase only; 3 helpers. **Next (PB8):** his OK, then both bosses into the game; then the puppet Malrec built in code (MALREC7). **Waiting on owner:** 5 questions on the Art showcase. |
| **Sound** ("Connect to GitHub. Sound chat.") — sound effects, music, ambience | **Last:** v0.682 Wolfwood and the crossroads at weirdness 2 in the game (MUS3, MUS4, owner); v0.666 the graveyard's song at weirdness 2 in the game, the crypt gets it slightly deeper as a quick test (MUS2, owner); v0.627 second pass on all Zone 1 music: longer, one family, each area its own song (MUS1); v0.622 the "Music is being tested, on or off" pop-up. **Next:** MUS5 in small bites: his picks on our own instruments and the 1-minute graveyard sketch, then the same at ~2 minutes; the other areas after the graveyard sounds right. **Waiting on owner:** 3 questions on the Sound showcase (MUS5); the crypt's depth; how Malrec feels with his wisps back. |
| **Desk** ("Connect to GitHub. Desk chat.") — owner's notes, ideas, design talks, what's waiting on him, watches every lane's queue | **Last:** Dec 16 18:55 his PC play notes sorted: UI4 to Code; the hop too (19:04); roads, trees and jumping over things (JUMP1) on the backlog; Dec 16 17:35 Elijah's main-attack passives for all 14 classes saved with Desk's view (PASS1, backlog; talked through with him: Monk, Druid and the Necro's range to Code as PASS1a, the rest waits until he's played those); Dec 16 17:07 his start-screen crash traced to a file that didn't load, reproduced, carded for Code (LOAD1); the blacksmith's awning hitbox (AWN1); Dec 16 16:51 the Bride's attack note to Art 2 (BRIDE1); friends alpha stays Zone 1, replay speeds (REPLAY1) to be asked again right before it; Dec 15 20:55 his Art 2 picks carded (ORB1, M8), Firefox note (FFX1), Art 1 back to one signature skill per class, 44 stray files (74 MB) removed from the repo; Dec 15 20:42 fires burning through people fixed (FL2), PC lag solved (Firefox's graphics card setting, 180 FPS) and the speed pass (OPT1), all built in Desk because he asked; Dec 15 17:20 his notes from the live tutorial (FPS1, TLK1, OPT1, ORB1), moves for the plain monsters on the back burner (MOVE1); Dec 15 15:45 his tutorial test notes to Code (CAM1, TU1), script updated with his picks; target ring bug traced (RING1); every area crossing walked and measured, the last two to Art 2 (ED1); linked spells idea (LINK1); Dec 14 23:45 capes idea for Zone 2 or 3 on the backlog (CAPE1, not decided); Dec 14 23:25 put PF1 at the front of Code's Next (owner); Dec 14 22:45 traced the shields on the class-pick screen and portrait page to old base pictures (SH1 on Code's list, not urgent). **Next:** PLAY1 watch list when he plays. Work split (owner OK'd Dec 14 21:45): Art 2 takes the tutorial's talk panel (TU1a) and the undead, cult and bosses in 8 directions (M8); Art 1 only player classes. Love pass finish line agreed (`docs/zone1-finish.md`). **Waiting on owner:** PASS1, the rest of the classes once he's played the Monk and Druid (Bard is a yes); coworker's notes. |

## Last shipped (newest first; last 15, older lines in `docs/archive.md`)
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
- v0.672 Art 2: Malrec tosses his fires like a sling: they keep going round as he winds up and fly off their circle at you, then curve back into the ring (MALREC6, owner)
- v0.671 Code: hop over the campfire, bushes and (on a horse) the log, crossroads pilot; monsters and pets walk round props instead of getting stuck, every area (HOP2, PF1, owner)
- v0.670 Art 1: three new looks each for the Drowned Prior and the Bellringer in the cult's family look, showcase only (PB8, owner); 2 helpers
- Sound Dec 17: Wolfwood's song rebuilt at weirdness 2 like the graveyard, draft on the showcase only (MUS3, owner)
- v0.668 Art 2: Malrec's arms move about half as much, sleeves redrawn as natural bell sleeves (MALREC5, owner)
- v0.666 Sound: the graveyard's music at weirdness 2 (2:00), and a darker, farther-off copy in the crypt as a quick test (MUS2, owner)

## Showcases
- Each area of work keeps its own showcase page (`tools/showcase/lane.py <lane>`, slugs in `tools/showcase/lanes.json`; Character, Mounts and Animation have one; Mounts' v0.223 round approved, others get one on their next clip). Send the owner that page's link.
- Working showcase = full archive ("Ashfen Hollow working showcase"); public showcase = curated reel ("Ashfen Hollow"). Showcase video draft 1 waits for owner notes.

## Open owner decisions
- Decided Nov 29 (Desk): no casting while moving; pet control bar built now (Code 0b); death = soul you walk back to, no repairs (Art 1c). New spells fill the bar in order (v0.521); putting spells on the bar is in UI2. Quest line built (v0.241): tune `QUEST_XP` after the timed run.
- Name: **Oren's Eye** (working name since v0.406; trademark search before final). Story: "Oren the maker" on the backlog. Hunter: no orb, prove kills with task-only trophy drops.
- Zone 2: levels 15–18 or 15–22; basic mount around level 10; faster climb / level cap; zones from a kit.
- Notes from the playthrough decide what Items and Balance do next.
