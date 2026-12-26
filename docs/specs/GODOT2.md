# GODOT2: the Godot port plan

**Goal:** move the game to Godot so it runs smoothly on phones (the pilot held 120 fps on an S23+ where the web game ran 52-65 in fights), and rebuild it so each job has one home and adding a class, spell, boss or a real server later is easy. His brother: "porting to godot without a plan for improvement is likely to fail." Serves pillar 4 (phone-first) and 5 (small and finished).

Settled with the owner Dec 20 (grill rounds 1-2, his "yeah" 14:18). Background: his brother's review (`docs/research/godot2/brother-review.html`, summary in `claude/architecture-review.md`), the rules and screen reviews and the Godot research in `docs/research/godot2/`.

## The shape: five layers
Each layer only talks to the one below it. Drawing never changes the game.
1. **Game data**: classes, ability kinds (one record per kind: rules, text, crit, look and net message together), forks, monsters (each with its behaviour list), items, loot tables, areas. Godot Resources, written by a converter from today's `js/data/`.
2. **Rules**: combat, monster behaviour, XP, loot, quests on a fixed game clock (no real-world timers, no screen). Runs under `godot --headless` for the balance sim and tests; a server can run the same code later. Game state has one owner; facing and animation frame are decided here (in `dt`, so 60 and 120 fps play the same).
3. **Authority seam**: one place decides what monsters do and accepts players' requests. Host phone now, a real server later at the same spot (seam only; no server until he says).
4. **Screen**: sprites (8-direction SpriteFrames, gear as layers), y-sorted world, baked darkness plus additive glow (the pilot's method, not many PointLight2D), registered effect kinds, Control-node UI with one Theme. Reads the game, never writes it. Input becomes requests ("move here", "cast slot 3") through one router.
5. **Listeners**: saving, sound, network messages (one message table) and the HUD hear events and react. In a sim they're simply not connected, so the 47 "is this a sim?" checks disappear.

The cast is one module (one gate for pad, keys and auto-cast); the kill payout runs in named steps (payout, presentation, notice, world reactions).

**Smaller notes from the brother review (Godot chat, Dec 20), each gets one home:**
- **Version:** one build stamp (`version.gd`, written at export); the build id on screen, network hello and save header all read it. No copies, no regex.
- **Monster attack timing:** one timing table per monster in its `MonsterDef` (wind-up, smear, beat, recover); no shadow tables, no merge.
- **Save keys:** one save-schema file owns every key and upgrade step; tutorial and menus use it.
- **Pets:** passed in as a parameter, never a swapped global.
- **Death and respawn:** rules emit "died" / "respawn at X"; the screen and HUD react; placement asks the area loader.
- **Trees and other old/new art fallbacks:** one lookup per kind, so retiring an old look is one line.
- **Dev panel:** calls the real rules functions (level up, teleport); nothing re-implemented.
- **Mounts:** one owner of the mount state and its button; event-driven, no polling.
- **Tutorial state:** one query ("is the wizard tour on, at which step?"), read everywhere through it.
- **Area building:** one job queue behind the area facade.
- **UI geometry:** the UI layer owns button positions; nothing else moves its nodes.

## What the player sees
1. The same Zone 1, same classes (all 14), same fights, running smoothly on phones from the S20 series up, in the browser on any phone or PC.
2. Switch class without restarting.
3. A new Grave-iron UI (action bar, health bars, menus, the main menu and character select) built once in Godot.
4. Fresh characters: Godot saves start new (no carry-over from the web game).
5. After the port matches today's game: loot pickup (LOOT2), bags (BAG2), horse hitboxes, first-visit moments (FIRST1), then friends.

## Decisions
- **Rebuild, not translate** (round 1, Q1): keep the data, formulas, art and maps; give each job one home.
- **Solo first** (Q2): multiplayer switched on after solo works, on the seam built from day one. Elijah keeps the web game for group play, bug fixes only.
- **Multiplayer pilot built Dec 25** (MPGODOT1): the host's phone runs every hit for everyone; guests run only their own walking. `godot/net/README.md`. Healing a friend: `rules/friends.gd` (Dec 26).
- **Fresh saves** (Q3).
- **Balance drift allowed within ~5% per class** (Q4), checked by the sim old vs new; bigger gets fixed.
- **Maps stay text** (Q5), with an importer that builds Godot scenes; the map checker stays.
- **Gear as layers** (Q6). **Ground stays one painted picture per area for now** (Q7); tiles come area by area when Art redoes a look.
- **Sounds recorded** (Q8): 3-5 fixed versions per effect, picked at random; music is already files.
- **Cleanups** (Q9): class switch without restart; drop the Gate Road and the draft-look flags; glossary names in code (malrec → iris); areas stay separate, joined at the edges.
- **Target phones:** S20 series and up (Q10); a "what can it run on?" benchmark later (BENCH1, backlog). The group host's load gets measured when multiplayer goes in.
- **His brother doesn't need to sign off** (owner, Dec 20 14:28, replaces Q11: "This isn't his job. He's just helping me when he can"): he and the owner go over it on a call later; any discrepancies come back as notes. Port work doesn't wait for him.
- **Order** (round 2): Zone 1 art finishes first (Dec 20 order); meanwhile this plan and the tools (exporters for every area, monster and character; the map importer; the data converter; sound recording) since they don't touch the web game and can be re-run.
- **First slice** (pilot first): crossroads + rat tunnel, Warrior, start to finish (town walk, rats and beetles, tunnel, levelling, loot, saving) on the real layers; his OK before helpers fan out to all 14 classes and the rest of Zone 1.
- **UI:** the new Grave-iron UI built straight in Godot; pilot one screen first (main menu + character select, or the action bar and health bars). MENU1 mock-up and its pictures can be designed before the port (they carry over); the working screens are built once, in Godot (owner, Dec 20 14:17).
- **Browser first** for friends (the same link, phone or PC); Android app later; check one iPhone before friends join.
- **Who builds:** the Godot chat builds the backbone (layers, converter, cast, authority seam, first slice) and **owns engine and port decisions** (owner, Dec 20 14:18). After the slice passes, Code moves its work into Godot; Art and Sound keep feeding pictures and sounds.
- Pictures, not code (ENG1). Code-drawn art to bake or rewrite is listed in `docs/research/godot2/review-screen.md` section 4.

## How we'll know it works
- He plays the first slice on his S23+ in Chrome: it feels like today's game, smooth.
- The headless sim runs each class in Godot; per-class numbers within ~5% of the web game's baseline.
- Automatic tests (GUT or gdUnit4, headless) for the things untested today, added as each is built: loot odds, souls, multiplayer, boss finales, quests, tutorial, mounts.
- Every Godot build gets its own file name (Pages caching lesson from GODOT1) and shows its build id.

## Pilot
The first slice above. Before it: the tools, each shown to him on one page (e.g. every Zone 1 area exported and opened in Godot as stills).

## Not in this card
- A real server (step 4, his call).
- Android app (after friends' browser play).
- Tiled ground everywhere (area by area later).
- Zone 2.

## Open questions
1. Godot 4.8 stable vs release candidate: check his editor and export templates match before the port (a fact, the Godot chat checks).
2. Anything from his call with his brother.
3. Portrait, not landscape: the pilot's project is set to landscape 1280x720; the real build is portrait (Nov 17 decision).
