# Zone 1 finish line

**Dec 20 grill (owner, confirmed):** finish Zone 1 → move to Godot → friends alpha (about 10 friends), no dates. One list: new ideas wait for after Zone 1 unless he moves one in by name. Before Godot: art, sound, maps, surface tuning, the boar cave (BOAR1). In Godot: loot pickup, bag slots, the UI pass, horse hitboxes, first-visit moments. **Bot watch and group sims move to after Zone 1** (the two Phase D lines below are out of the finish line).

Owner, Dec 13 (Desk): **everything moves into Zone 1, the love pass included.** Zone 1 is the template: we design every kind of polish once here (animations, sounds, onboarding, UI, world detail), so Zone 2 starts fresh with no loose ends and a known recipe for "all the love we can give a zone". Ideas can still be drafted as we go; they land in the phase they fit.

**Zone 1 is done when:** a new friend can go crossroads → Malrec without help (the wizard walks them through the loop one thing at a time); no known bugs; every monster and boss move has a look and a sound; every model reads from every direction; the world feels lived in; the owner's timed climb measures how long it really takes (~2 h to level 15 since PACE2, Dec 17; no target); Elijah's notes are cleared. Then the end-of-Zone-1 showcase, then the progression plan, then Zone 2.

**Order: four phases, so it never feels endless.** Each phase ends in something the owner can play and feel. Friends keep playing the live game the whole time (every change goes in What's new).

## Phase A: fix and tune (Code, now)
- Duo notes (board Code PT3): ✅ shipped v0.389/v0.394: loot never lost, group regen fix, named +50% health, fewer paws, quest side-task marker, spell text, whole numbers, item level on gear, teammates on the map, teammate jump. **Left:** group difficulty (decided: +90% health, +30% damage per extra player), Necro retune, mana pass, fewer blues/pinks (maybe rare gem drops sold to the gem cutter as a fun gold source), pet keys, bot-watch clips (teaching the systems moved into TU1).
- PT1: one "Pick next" setting, Auto on a monster a teammate pulled, pet tanking in multiplayer.
- MP1: a guest's Phantasm pulls the host's monsters; audit what teammates still can't see.
- Bard call (Desk + owner) once the numbers settle.

## Phase B: the first hour (Desk designs, then Code + Art + Sound)
- **Wizard tutorial, one thing at a time (owner, Dec 13):** see card TU1 on the board. You start at the crossroads with the wizard; he hands you the orb outside, leads you to enchanting, gives a small class ring (+1) and two orbs so you enchant it twice, then sends you to kill rats for coin. Answers in TU1: new characters start at the crossroads, the wizard walks into town and you follow him, the gem cutter teaches enchanting, first character must do it ("I know" skip from the second), dialogue in a small face-and-text panel at the top under the health bars (every townsfolk uses it). Each system shows up when it first matters (bags full → Marrow buys junk; first orb drop; first pink).
- **Dialogue that feels natural:** the wizard's chat box looks unnatural today; NPC talk gets its own look (speech panel or bubbles, never a pausing window).
- **Modern UI pass:** EverQuest feel, comfort features from newer games (gear compare, item cards, quest tracking, loot handling, hints); the wizard's panel shows one thing at a time (owner's sister, Dec 13).

## Phase C: the love pass (Art 1, Art 2, Sound)
- **Every model in 8 directions:** walks and attacks (wolves done; boar, rats, beetles drafted; then skeletons, cultists, bosses, townsfolk, player pets).
- **Skill animations for every class:** physical moves get their own body animation, spells their own effect and cast tell (Necro first, then the rest); new spell icons for every placeholder.
- **Roofs (owner, Dec 13):** in Town 1 (and anywhere else) you can walk onto many roofs, which doesn't feel natural. A roof should be something you pass behind: walk under or behind it and it fades/phases with the same see-through shadow trick we use behind trees, or it blocks you where it's really a wall. Check every building in Zone 1. **Same for everything that phases (owner, Dec 14):** fires, lights and glows drawn over the player's body, and you walking through things; the polish audit lists every case, the love pass fixes them. **Hitboxes (owner, Dec 14):** a real hitbox system for buildings, trees and ground props (only trunks/bases block, walk behind tops and small buildings like the wizard's tower); Code card HB1 (made Dec 14). **Continuity (owner, Dec 14):** every area edge reads as an edge (no mirrored fake ground past a blocked edge), borders flow; Art 2 card ED1. **Buildings + Town 1 layout (owner, Dec 14):** buildings that read as sheds (the bank first) get redesigned, and Town 1's layout is open to change; layout takes before building (Art 2 TB1).
- **Living world:** idles for every monster (8 done), wind through tree tops, bushes that jostle when hit, critters, lived-in props only where they'd really be (fences along roads, flowers), the natural planting system (shrubs/flowers by rule, not by hand).
- **Bosses:** Malrec's lantern swing pass and his own named spell; crypt bats as a mob family; pet spacing by monster size.
- **Sound:** a cue for every monster and boss move; separate sliders (your sounds, monsters, ambience, music); music (OSRS meets Diablo 2, one quiet long loop per place); footsteps (judge on the phone); the Bard's Lullaby melody.
- **Home-screen icon + the Oren's Heart name.**

- **Boar cave in Wolfwood (owner, Dec 14; decided in the Dec 20 grill):** in Zone 1, before Godot. Packs at 12, the Boar boss at 13, straight-line charge; card BOAR1 on Art 2's list.

- **The world adds up geographically (owner, Dec 14 16:21: "a problem we need to take care of early in Zone 1").** Seen stitched together, the areas don't connect: rivers, roads and ground should carry across borders and make sense (e.g. where does the graveyard's water come from?). One Zone 1 pass when it makes sense, with Art 2's edges card (ED1); the rules it finds go into `docs/area-rules.md` so Zone 2 is laid out right from the start.

## Where it stands (Code, Dec 16)
- **A, fix and tune:** what teammates see ✅, phone and PC ✅. Left: the balance block (board BAL2), a duo run.
- **B, the first hour:** ✅ tutorial live, new UI live on phone and PC. Left: a new character's slow first 25 seconds (NEW1).
- **C, love pass:** ✅ hitboxes, walk-behind, flames, joined borders, animals and undead in 8 directions, every class walks and attacks in 8 directions, every monster and boss move has a sound. Nearly: skill animations (4 classes live, 10 drafted and waiting on the owner). Left: the cult and the bosses in 8 directions, the real music (placeholders in).
- **D, final walk:** not started.

**The love pass finish line (owner agreed, Dec 14 21:51: "a good game plan"). New love pass ideas go to the second list unless the owner moves them up:**
- *Before friends get it:* every class walks and does its main attack in 8 directions; one signature skill animated per class; undead, cult and bosses face you; every monster and boss move has a sound; one music loop in the main places; critters and wind you can see.
- *After friends have it:* every other skill animation, horse redraw, drowned dead's own look, the rest of the flavour ideas.

## Phase D: the final walk (everyone)
- Desk's Zone 1 polish audit: walk every area, screenshot, one page of rough spots.
- Dungeon 1 route review with the owner (done Dec 14: the cistern, 2 drowned-dead packs on floor 2, Art 2 PT4(2)), then more packs between the Drowned Prior and the Bellringer; Gnawbone's nest from any side; the crypt coffin candle.
- Owner: timed climb to Malrec, duo run, ambience run-through; Elijah's notes.
- **Owner watches the bots play before Zone 1's balance is called done (owner, Dec 14 23:11):** faster for him than playing every class himself. After PF1 and BOT1 (bots with human reactions), film short captioned pulls in small batches (3–4 classes at a time, `tools/botwatch/film_bots.py`, page "Bot watch"): a single, a pair and one boss per class. His notes become bot fixes or class changes, then the solo numbers are re-run, then the group sims. **Back burner (owner, 23:12):** Desk brings BOT1 and this up once everything else in Zone 1 is fleshed out.
- **Group sims (owner, Dec 14 22:41):** duos first, then a few bigger groups, to catch overpowered and dead-weight pairings; after the mana pass, before more friends play (Code; plan in `docs/backlog.md`).
- End-of-Zone-1 showcase.

**In parallel (Desk, design only):** the progression plan (levels 1–50, tanking/threat, subclasses) so Zone 2 starts with it settled.
