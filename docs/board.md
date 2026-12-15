# Board

One place for the work: what's being built now, what's next, every idea, and what shipped. The game design lives in `design.md`; this file is the flow.

## How we work (lean)
**Five chats: Code, Art 1, Art 2, Sound, Desk (owner, Nov 29; Sound split out of Code that night; Art split in two late that night because it was the bottleneck; replaces Build/Art/Playtest from Nov 28).** Running ~10 lane chats at once broke the live game twice (two chats pushing the same files) and every chat paid the start-up cost for a small piece of work. "Build" was renamed **Code** (owner: "art build" kept getting mixed up with the Build chat). Now:
| Chat (start phrase) | Covers | Owns |
| --- | --- | --- |
| **Code** ("Connect to GitHub. Code chat.") | bugs, balance, multiplayer, map, items, mounts code, skill tree, optimization | game rules, data numbers, maps, `net.js`, sim |
| **Art 1** ("Connect to GitHub. Art chat.") | player characters: bodies, poses, attacks, casts, deaths, gear looks, spells on players | player sprites and frames, `anim.js` player parts, the Art lane showcase |
| **Art 2** ("Connect to GitHub. Art 2 chat.") | monsters, bosses, mounts and the world: creature looks, attacks, deaths, horses, props | monster/mount sprites and draft tools, the Art 2 lane showcase |
| **Sound** ("Connect to GitHub. Sound chat.") | sound effects, music, ambience, the Bard's whistle, Settings → Sound | `js/audio.js`, songs and sound data in `js/data/`, `docs/research/music.md`, the Sound lane showcase |
| **Desk** ("Connect to GitHub. Desk chat.") | the owner's live play notes, new ideas, design talks (quest line, casting while moving, PC version…), "what's going on?", what's waiting on the owner | writes cards onto Code's, Art's and Sound's lists and `docs/backlog.md`; **never touches game code** |
- **Chats don't talk to each other; the board is the go-between.** Desk writes cards → Code/Art/Sound read their list, build, push, and write back what shipped plus any questions → Desk reads the board to tell the owner what shipped, what's next and what's waiting on him.
- **Code and Art only build (owner, Nov 29).** They build, push, show clips and ask short yes/no questions. When a talk in Code or Art starts to run long (a design discussion, weighing options, a big new idea), say so in one line: **"This is getting long, I'm moving it to Desk. Pick it up there with 'Connect to GitHub. Desk chat.'"**, put it on the board as a Desk card, and go back to building. Quick answers ("looks good", "go") stay in Code/Art.
- **One feature, one chat (owner, Nov 29).** A card that needs both code and art (like the Rogue's two-hit Stab) is done end to end by the chat that starts it, with a helper agent for the other half, and ships in one push. No passing it back and forth between Code and Art.
- **Helper agents by default (owner, Nov 29):** every chat splits its work into as many helper agents as make sense, without asking (rule in `CLAUDE.md`); if it can't, it asks the owner first.
- **Zone 1 priority mark ★ (owner, Nov 29 late).** Cards that block finishing Zone 1 carry a ★. A chat whose own list has only unmarked cleanup left picks a ★ card in its subject first (or one that's mostly code, from any list, saying so on the board), so nobody polishes while the main work waits.
- **Desk watches the queues (owner, Nov 29 late).** Every chat writes back to this board, so Desk can see each list: when one lane backs up (many open cards, long waits on the owner's answers) or another runs out of ★ work, Desk calls it out to the owner and suggests a move (shift a card, split a chat, batch questions).
- **Backed-up lane = parallel cards (owner, Dec 14 19:16).** A lane with 3+ open cards runs 2–3 of them at once through helpers (different files, own worktrees), merges and pushes them together, and shows the drafts as one batch review. Rule in `CLAUDE.md`. If a lane is still backed up after that, Desk proposes a subject split (like Art 1/Art 2) to the owner.
- **Pilot first, then fan out (owner, Dec 14 19:18).** Big or wide changes start as one small example (one area/class/monster/building) for the owner to confirm; only then do helpers branch it out. Parallel cards only for small cards or confirmed directions. Rule in `CLAUDE.md`.
- **Open one Code, one Art 1, one Art 2, one Sound and one Desk chat at most.** Each works its own section of Now, top to bottom. Parallel work happens inside a chat with helper agents (research, sims, drafts, reviews), not in extra chats. If a helper builds code, it gets its own copy of the repo and the chat merges.
- **The owner queues work by telling any chat "next for Code/Art: …" (best in Desk)**; it goes on this board under that chat. New ideas go to `docs/backlog.md` first.
- **Defects before features.** Bugs sit at the top of each chat's list.
- **Push only with `bash tools/push.sh`** (fetches main, puts your work on top, blocks leftover merge lines, runs the quick checks, confirms it landed).
- **Read `docs/status.md` first**, then only the parts of this board you need (Now, your cards). Don't read `docs/archive.md` unless you're looking up history.
- **Definition of done:** headless test with no errors → this board and `docs/status.md` updated → pushed with `tools/push.sh` → phone test steps in the reply → clips on the lane showcase.
- **Keep the board short:** last 15 changelog entries here, older ones and finished cards go to `docs/archive.md`.
- **Goal for now (owner, Nov 28):** finish Zone 1 (maybe Zone 2) before passing the game around to friends.
- Value ÷ effort decides order. Value: H/M/L. Effort: S (one session), M (2–3), L (4+).
- GitHub is the source of truth; the Project copies follow the rules in `CLAUDE.md`.

## Roadmap (phase 2: solo prototype)
| # | Milestone | Done when | Status |
| --- | --- | --- | --- |
| 0 | Controls and core combat | You can fight and kite comfortably on your phone | Done (v0.6) |
| 1 | Basic loot | Kills feel rewarding between dings | Done (v0.7) |
| 2 | First dungeon | A run is fun enough to repeat | Done (v0.9) |
| 3 | Two more classes (Warrior, Necromancer) + real class system | Each class plays differently on the road and in the dungeon | Done (v0.11.1) |
| 3b | All 14 classes at baseline, in two batches of 5, on one default skin + testing grounds | Every class plays like itself and the sim can run them all | Done (v0.18), pending owner play-test |
| 3c | Balance (overnight sim runs) | All classes roughly even in the sim, anchored on Necro (easiest solo). Cleric may stay near-unkillable but slow; Warrior becomes the ultimate tank | Now (after the play-test) |
| 3d | Art redo: mock-ups, lock one character, write the style guide, roll it out to every class and the world | Everything follows one look | Later |
| 4 | Polish and gate review | A friend can play from a link without help | Later |

## Release roadmap (owner, Nov 30, Desk)
**Plan (owner, Dec 13 and Dec 14 21:45):** everything goes into Zone 1 first, and **Zone 1 goes to more friends after the love pass** (`docs/zone1-finish.md`). Desk splits the work between chats as it sees fit (owner, same message).
| Step | What's in it | Gate (what decides it) |
| --- | --- | --- |
| 1. Friends alpha | Zone 1 (~5–6 h), phone-to-phone multiplayer, no server | Zone 1 finish list done + the big Zone 1 pass; **watch whether friends come back on their own** (day 2, day 7) |
| 2. Closed alpha (strangers, invite-only, ~50–200, e.g. a Discord or Steam's free playtest) | Zone 1 + Zone 2 (the Mire, first demon, the horse): ~8–10 h | **The real server (multiplayer step 4):** accounts, saves kept on the server (no editing your own character), a way to handle bad behaviour in chat. Bigger than a zone: plan it early |
| 3. Public early access | Zones 1–3, ending a story chapter (the dragon): ~15–20 h for a first character | An after-the-story loop: repeat dungeons for gear, Hunting, named camps, mounts to save for, alts (14 classes); a polished first hour |
**Rule:** retention decides timing more than hours: if alpha players come back, release with fewer zones; if they don't, more zones won't fix it. **Alongside, not before:** lock the name (trademark search), a company once money is involved (store accounts, bank/bag-space sales), store fees and rules (Steam, Google Play, Apple); owner checks company/trademark steps with a professional.

Gate review after milestone 4: 5–10 friends play, then decide whether the core is fun, web vs Godot, and whether to start phase 3 (multiplayer).

## Now
### Code chat (top to bottom)
Full card histories are in `docs/archive.md` (Desk trim, Dec 14). Finished: HB1 (v0.482), HB2 (v0.509), EL1 + HB2b + GY1 (v0.521), GY1b (v0.529: all Zone 1 water wadeable, owner 20:47), HB3 (v0.527), FB1 (v0.386), XP1 (v0.431/0.435), B2 (v0.357), P4 (closed), PT1, PN1 1–3, most of PT3.
HB2. **In everywhere (v0.509): hitboxes read from the drawing** (`HB2_OFF`, `HB_WALLS`, `HB_FLAT`, `HB_TABLE`; viewer `tools/hitview.py`). **Waiting on the owner's walk-round.** Known: 3 old Wolfwood edge gaps (0,45), (63,23), (63,39) reachable but not exits.
TU1. ★ **Wizard tutorial (script approved Dec 14 19:01).** Every line is in `docs/tutorial-script.md` (source `tools/desk/tutorial_script.py`, review page "Wizard tutorial script"). Build after Phase A, Art helper (talk panel, walking wizard), Sound helper (voice blips). Rules: new characters start at the crossroads with the wizard (old ones resume); the wizard does all the talking; he gives the Seeing Stone, then walks to town in real time; the ring goes on first, then two orbs at the gem cutter; tour gem cutter → smith → bank → Marrow → his tower → the stable master (SB1) → off to the rats (the rat job is the first quest step); "I know" skip from the 2nd character (ring already enchanted, no orbs); townsfolk talk only when tapped, through one panel (top, under the frames, left of the minimap; portrait, gold name, "Tap to go on", never pauses); level 10: the stone pulses + one chime until tapped, never opens itself; the tutorial is yours alone in multiplayer. **Split (Desk, Dec 14): Art 2 builds TU1a first (talk panel + walking wizard); Code then builds the steps on top of it, after UI1 and UI2.**
UI1. ★ **HUD and frames, Grave-iron look (spec decided Dec 14 15:20–15:45; mock-ups `docs/research/ui-mockups/r11_*`, review page "UI round 11: top frames").** Art helper for the frame pixels.
  - **✅ Pilot in the game, v0.534: the two top frames, their buff/debuff rows and the quest line** (`js/frames.js`, `js/data/portraits.js`, styles at the end of `css/game.css`; recipe in area-rules "Top frames"). **Owner (Dec 14 21:49): very close to what he asked for, a bit small on the phone; wants it about a fourth bigger. Waiting on his size pick** (page "Top frame sizes", artifact `1e10731a-6ce9-4ce4-9cf7-50ac4d8c0708`: A today 44 px, B 50, C 56, D 62; B–D crop portraits to the face like the mock-up; numbers `V` there). **Orb (his idea):** no button, an icon that pops up on you and flashes; two takes on that page. **Purple boss bar gone (his call), v0.540:** every monster's spell is an orange bar with its name over its head (`castOver`, js/frames.js). Still open: quest line order; all nine pieces beside the mock-ups on "UI mock-ups beside the game" (artifact `fc8f0c09-a73f-45f2-b4a2-1b1a769bd803`). **Left, once he OKs the look:** right column (bigger minimap, Combat + Menu), see-through chat log, spell buttons.
  - **Look:** blackened iron, charcoal, warm dark grey, bone rivets, no teal; gold only on NPC names, XP and coin; text normal case, regular weight.
  - **Two frames, same layout** (phone px): 180×44, 18 px gap, 32 px portrait on the left (yours: tap = bags; bag mark only when new loot comes in), name beside it, level on the right end of the name line ("Lv 7" grey for you; the target's name and level in its con colour).
  - **You:** health 7 px, mana 4 px, XP 2 px; small 9 px percents on the right, level with their bars; no raw numbers anywhere.
  - **Target:** health 7 px + %, no mana; while it casts or winds up, an 11–12 px orange bar under health, exactly as long as it, move name inside in bold. Portrait from the monster's own sprite (head box per monster in data). Bosses and named use the same frame with a tiny badge fully over the portrait's top-left (clear of the frame rivet): white star = named/rare, red skull = boss (Bellringer-type mini bosses too).
  - **Buffs/debuffs:** under each frame from its left edge, 16 px icons, 4 px gaps, 9 a row, up to 2 rows; debuffs first (red edge), then buffs; timer bottom-right; others' debuffs on your target dimmed; past 2 rows a "+N" you tap.
  - **Quest line:** one see-through line (outlined text) under your frame with a small white skull ("Kill 5 tunnel rats 2/5").
  - **Right column:** bigger minimap; under it Combat (sword, pop-out with Pick next / Auto, lit when on) + Menu, together the minimap's width.
  - **Chat log** see-through (outlined text, faint fade); spell buttons at least 44×44 with readable names.
UI2. ★ **Menus, bags, loot, small comforts (owner's picks, Dec 13).** (1) Menu = 4 big buttons: Spells, Bags & Gear, Map & Quests, Settings (Help and Change class in Settings → Game). (2) Settings: 5–6 everyday rows (Sound, Zoom, Hand, Auto, enemy names, Hints) + More settings; Testing/Developer only with `?dev`. (3) Every window one half-height sheet, big ✕, never stacked. (4) Spells onto the bar: tap a spell, then a slot; drag stays; new spells fill the first empty slot. (5) Bags: item pictures (`js/data/item_icons.js` from IC1, not loaded yet: add to index.html; rarity = square border), ▲ green / ▼ red / = grey badge per square, compare shows only changing stats, Break down away from Equip and styled as a warning. (6) Sell all junk at Marrow. (7) Auto-loot: everything / skip junk / skip junk and whites; a glint only for blue+. (8) Hints: single fading lines, on/off. (9) Soul marker on the minimap after death; the soul rule said once. (10) Level 10: a sound + the wizard through the Seeing Stone (TU1). (11) The wizard's panel shows one tab at a time (Quest, Enchanting with the first orb; no Stable tab, SB1). (12) Campfires on the minimap. (13) Zoom: smoother eased zoom (pinch and wheel), a little closer and further than today, a slider in Settings + a few presets.
UI3. **PC layout (after UI1):** one bar of 8 spells bottom centre with keys 1–8 and short names, the Combat sword left of it, frames + quest line top-left, minimap top-right, see-through log bottom-left, Bags on B or a portrait click as a right-side panel, hover = item card, Shift = compare, right-click = equip; bars a touch taller; one fixed layout + a UI size slider.
MAP1. ★ **Map: show the way out, keep today's map (owner, Dec 14 16:11).** (0) ✅ v0.527: the map opens on release and its ✕ ignores the first 0.4 s (owner confirmed on his phone, Dec 14). (1) Exit arrows always show on the map and minimap, even unexplored. (2) Tap an exit arrow → a small card: area name, level range in con colour against your level, which way. (3) Phone map size stays; a bit more zoom range and smoother dragging and zooming. Back burner: a zone overview, a desktop map. **✅ v0.534: 1–3 built** (doors down and the crypt's back tunnel stay hidden until found; area levels are `levels` in each map file). Waiting on the owner's look.
PT3. **Duo playthrough, what's left** (the rest shipped v0.389–v0.413). (6) Mana pass: re-run a duo and a solo, tune toward the role targets (seconds of nonstop casting: nukers ~45, healers/controllers ~60, Necro ~75). (16) Bot-watch clips: a short captioned clip per class of the sim bot fighting, on the Code showcase. (10) teaching systems is now TU1.
MP1. **(2) Audit, class by class,** which moves still reach teammates only as a burst and the name; list the ones a teammate needs (crowd control on a mob, heals/buffs landing on you, big area spells) for the owner before building.
- **Waiting on the owner (play):** HB2 walk-round, Fireball feel (FB1), the Marsh glade and Ironshell, XP1 pace, a duo re-run (group scaling v0.399, Necro retune v0.408), pet tanking on two phones (v0.404). Desk's PLAY1 holds these for his next playthrough.
- **Parked:** Items, skill tree build, optimization, the real server (multiplayer step 4).

### Art 1 chat: player characters (top to bottom)
Start phrase "Connect to GitHub. Art chat." / "Art 1 chat." Player bodies, poses, attacks, casts, deaths, gear looks, plus the 8-direction monster pictures it drew (wolves, boar, rats, Gnawbone, beetles). Own pages: Art lane showcase, **Art 1 pixel notes** (slug `82a01d12-5efb-47f3-97c8-88162ff57176`, `tools/art1notes/`); read notes marked for Art 1 first. Finished cards (W1–W5b, ID1–ID4, GF5, spell icons, K–K6…) and the full P8 round history are in `docs/archive.md`.

P8. ★ **The 14 player classes in 8 directions (owner, Dec 14).** Pilot class: the Warrior. **In the game:** unarmed (v0.478/v0.481) and **armed, v0.528** (round 7, owner approved 19:57): sword and shield per view, every sword and shield look, teammates too (`PLAYER_DIRS.warrior.arm` in `js/data/player_dirs.js`, written by `python3 tools/player_dirs_armed.py --game`; drawn by `p8Img`/`p8Arm` in js/render.js; checked pixel for pixel against the approved draft). Shield without a sword keeps the empty-handed body (the armed body points an empty fist). `?p8=0` = old picture. **Owner's calls:** every player character is right-handed; head turn alone is enough for SE vs SW; shield never fully disappears from behind (1-px rim); shield covers the hand. **Main swing live, v0.539 (owner 21:40: "looks good ... go with B"):** three beats (up, cut across, follow-through) with a thin steel trail in all 8 directions, turned toward the target, sword in his right hand all through; a blade landing on an enemy in front of him is drawn over it; teammates too. `SLASH` in `tools/player_dirs_swing.py --game` → `PLAYER_DIRS.warrior.arm.sw`; `p8Pose`/`p8Swing`/`p8Blades` in js/render.js; film `tools/showcase/swing_game.py`. Looks only, hit timing unchanged. **Known until drawn:** Bash, Hamstring, Cleave, Throw Stone, Taunt and bare punches still use the old side poses (the sword changes hands on those). **Next:** the fan-out by body type below (walk and main attack first); his skill thrust and bare punches come with the skills round. **Back burner:** the trail grows with damage (`docs/backlog.md`).
- **Who animates what (Desk, Dec 14; owner: divvy as you see fit):** Art 1 = the 14 player classes only; the undead, the cult and the bosses in 8 directions moved to Art 2 (M8).
- **Once the Warrior's swing is OK'd, fan out by body type (helpers, one review round per group):** (1) shield and plate: Paladin, Shadow Knight, Cleric; (2) light fighters: Rogue, Monk, Ranger, Bard; (3) robes: Wizard, Necromancer, Enchanter, Magician, Druid, Shaman. Each group: walk and main attack in 8 directions first, skill animations after. **Warrior's swing OK'd; group 1 starts next (owner, Dec 14 22:02).** **The Shadow Knight keeps his own swing:** a heavy downward hack, not the Warrior's slash, angled across the enemy so it never bonks straight up and down; if it doesn't work out, he takes the slash. One helper per class, the three drafts shown together.
CF1. **Casters turn with a moving enemy (owner, Dec 14 22:18).** While you cast at an enemy and it moves, your character keeps turning to aim at it for the whole cast, so the spell leaves toward where it is now. Today you face the side it was on when the cast started and stay that way. Spells at an enemy only (heals, buffs and summons stay as they are); teammates see the same turn (they need your target's spot during the cast, not only at the release). Looks only: cast times, range and damage unchanged. **Two steps:** (1) small, every class now: turn left/right with the enemy, with a little slack so it never flickers when the enemy is straight above or below; (2) with the robes group (3) above: aim in all 8 directions, the staff tip, glow and bolt leaving from that view. Do step 1 in the next Art 1 chat next to group 1.
- **Later, in the animation pass:** Necromancer skill animations (backlog "Skill animations"); the Ranger's volley looked at again (owner, Nov 29); then owner's pick of spells as a setting, pet spacing by monster size, Cleric/Rogue weapon tilt.

### Art 2 chat: monsters and world (top to bottom)
Monsters, bosses, mounts and the world; publishes the Art 2 lane showcase and the Art 2 pixel notes. Finished cards (RF1, PT2, PT4 cistern, PT5, NM1, 0f, SM1, IC1, idles, PXN1, HS1, FL1, RF2, SB1, RS1) are in `docs/archive.md` (Desk trim, Dec 14).
TB1. ✅ **Town 1 and the bank done:** layout v0.488/v0.493, new bank v0.514 (temple front, owner picked A). Later, as any building is redrawn: back-wall depth 1 tile small / 2 big; the wizard tower solid only at its round base.
TU1a. ★ **The talk panel and the walking wizard (first half of TU1; from Code, Desk Dec 14).** One small panel for every townsfolk: top of the screen, under the frames, left of the minimap; portrait, gold name, text, "Tap to go on", never pauses. Match Code's new top frames (area-rules "Top frames"; don't edit `js/frames.js`). **Pilot first: the gravedigger talks through it,** then the rest of the townsfolk. Also the wizard's walk, for his tour into town. Lines: `docs/tutorial-script.md`. Code builds the tutorial's steps on top.
CR1. **Critters come and go out of sight, never pop (owner, Dec 14; rule in area-rules).** Crows fly off screen and fly back in to land on their perch; frogs crawl back out of the water; deer and rabbits dash behind cover, then later wander back out; the bell tower's bell sways when it tolls (tell Sound); frog throat puff on a croak. **Frogs ✅ v0.537 (all 20 climb back out, throat puff). Next pilot: crows,** then deer and rabbits, the bell.
FROG1. ✅ **A frog's rock in the Marsh pond (v0.533, owner 21:33: "spot on").** v0.537: smaller croak puff; every frog in Zone 1 now climbs back out of the water (CR1's frog part). **v0.543, owner OK'd 22:04:** croak redrawn (red mouth under the eyes, red eyes) and `crit_frog` retimed to the mouth. Done. (Sound: the gap between its two beats changed, nothing else.)
GD1. **The gravedigger's corner (owner, Dec 14): ✅ done (v0.533, v0.537), owner OK'd 21:59.** Gravedigger by his shed (two lines, digs as he idles; full T handle on the spade); up the path one corpse walks and a second climbs out of an open grave; crows, two rabbits; the lockbox sits against the firs by the graves and opens only once both corpses are down (30–60 copper, 1 in 4 an Enchant Orb). **Left:** his voice blip (Sound), TU1 panel (Code); a real crawl-out animation is on the backlog (love pass).
ED1. ★ **Every edge reads as an edge (owner, Dec 14; map on the review page "Zone 1 geography").** Closed edges shipped in every outdoor area (v0.530). **Left:** (1) the love pass on each zone entrance, **pilot first: crossroads → Wolfwood**; (2) the audit's small one-offs (`docs/research/zone1-audit.json`, `g` = `oneoff`), plus the chapel fading a tile early and the sinkhole's front lip (from RF2).
M8. ★ **Monsters in 8 directions, walks and attacks (from Art 1, Desk Dec 14).** Order: undead (skeletons, risen dead, Skeleton King, Weeping Bride), the chapel cult (one shared body), bosses (Prior, Bellringer, Malrec). One model sheet per family. **Pilot first: the plain crypt skeleton.** Art 1's tools and recipe: `tools/wolf_export.py`, area-rules "Wolves in 8 directions". After TU1a, CR1 and ED1.
HR1. **Horse love pass (eventually):** janky bowed legs, a stray lump on the body; model sheet first; keep the v0.522 head toss.
- **Later:** crypt bats as a Zone 1 mob family (owner yes, Dec 14: small, fast, hit hard, flutter in, purple eyes; Code helper for numbers); pet spacing by monster size; Malrec's lantern swing pass (after Zone 1's finale).

### Sound chat (top to bottom)
Owns `js/audio.js`, `js/ambience.js`, sound data in `js/data/`, Settings → Sound, `docs/research/music.md` and the Sound lane showcase; hooks sounds in with small calls, changes no game numbers. Rounds S2–S16c (spell casts, ambience, reach levels, marsh, splash, demon chant) are in `docs/archive.md` (Desk trim, Dec 14). Rules from them: a sound plays when you see the thing happen, from where it happens; every placed sound has a reach level (`AMB_TIER`); walls muffle; no hush in fights.
S18. ★ **First, small: wolf snarl quieter (owner, Dec 14 22:16; asked twice now, so make it a clear step).** `notice_wolf` vol in js/data/sounds.js, 0.82 → about 0.58 (3 dB down); only the snarl when it spots you, not its bite, its death or Greyfang's howl. Everything else approved ("really, really good"): leave it alone.
S17. ★ **Boss and monster move sounds (Z1 step 4).** **In the game:** the Toll; Greyfang's howl (B, replaces his notice snarl), the boar's charge (A: `boarHooves`, a beat per stride only while it runs, `boar_ram` on the hit), Gnawbone's shriek (A). Owner, Dec 14 21:54: no claws or landing sounds for his rats. Recipes in `SOUNDS`; `sfxMove(name, monster)` in js/audio.js plays any move; guests hear them too. Unused takes stay in `js/data/move_takes.js`. **How he likes it:** two takes per move as clips with only that sound; sound the move itself, never its wind-up; small extra noises aren't needed. **Next round:** the Skeleton King (Bone Throw, head rip, bats; also `f.swDown` sword clink and `f.skDown` skull to dust in `kingEndTick`) and the Weeping Bride's wail (she uses the same `squeal` move in `castPlay`) with her dead rising. **Head rip (owner, Dec 14 22:16): one take of each,** A gruesome (crack and tear), B a bit funny (a pop, like his idle); he picks from the clips. **Then:** the Prior's Grasp, Malrec's Candle Wake, ash and shadow bolts, healers, Ember Brand, wisp burst, the bosses vanishing.
S17b. **Levels.** Approved Dec 14 21:54 (zombies, spells, splash, bell); wolf snarl a further 2 dB down. `SPELL_LEVEL` 0.48, `MOB_CRY` 0.8 (js/data/sounds.js). **Creek approved (S16d, owner 21:44: "sounds amazing"): leave it alone.** **All levels approved Dec 14 22:16 except the wolf snarl (S18).** **Then MASTER1:** he plays with his PC turned all the way up; once the balance is settled, raise everything together with one number, `SFX_MASTER` (js/data/sounds.js, now 2, limiter after it).
Z1. ★ **Zone 1's sound line:** loot ✅, spell casts ✅, ambience ✅ (love pass ongoing). **Next, step 4: a sound cue for every monster and boss move** (demon chant ✅ v0.466; Skeleton King death hooks: `f.swDown` sword clink, `f.skDown` skull to dust in `kingEndTick`). Small: split Settings → Sound into your / monster / ambience / music sliders (Other players exists). Footsteps parked; music after Zone 1 (OSRS × Diablo 2 mood, research first).
VB1. **Voice blips for the stable master and the gravedigger** (left over from SB1 and GD1); do them with TU1's other townsfolk voices.
EL2. **Parked:** Elijah's tree rustle at a campfire (likely fixed since); reopen if he reports it again.
- **Later:** the chant returns with each demon piece (the mouth laughing next); a little Lullaby melody for the Bard; other players' sounds only from your group if many players get overwhelming.

### Desk chat: owner's notes, ideas and design talks
Finished Desk cards (TU1 design, GEO1, FROG1, UI rounds 9–11, the polish audit, Feign Death, board cleanups) are in `docs/archive.md`.
**★ Zone 1 finish line (owner, Dec 13):** everything goes into Zone 1, love pass included; order in `docs/zone1-finish.md`: **A** fix and tune → **B** the first hour (TU1, UI) → **C** love pass (8 directions, skill animations, living world, every-move sounds, music) → **D** final walk (audit, timed climb, Elijah's notes, showcase). Cards for these phases are ★.
PLAY1. **Playthrough watch list: parked until the owner says he's starting one.** XP1 pace per area; Ironshell in the Marsh; the cistern ambush; roof fades, back walls and HB2 hitboxes; sounds (reach levels, orb hum, chant); group play with Elijah (paw-summoned Gnawbone seen by both, Auto on a teammate's pull, pet tanking, Phantasm); which classes feel bad after B2; monster spacing; time to Malrec.
1. **Watch the queues (Dec 14 21:50):** split done (owner OK'd): Code = screens, then the tutorial's steps; Art 1 = player classes; Art 2 = talk panel, living world, then monsters in 8 directions; Sound = boss and monster moves, voice blips, then music. **Biggest job left: Art 1's 14 classes.** The love pass has an agreed finish line (`docs/zone1-finish.md`): hold new ideas to it.
2. **Progression plan 1–50+:** back burner (`docs/backlog.md`).
3. **Showcase video:** draft 4 (v0.266) waiting on the owner's notes; a new public showcase at the end of Zone 1 (Gnawbone's rats from the walls, gear looks beyond weapons).
- **Open design threads** (`docs/backlog.md`): name "Oren's Eye" (trademark search before final); the rift; Oren the maker; Hunter trophies.

## Next
1. **Zone 1 finished:** owner's playthrough notes cleared, borders walked, enemy attacks fixed. Then decide: pass Zone 1 around (multiplayer works) or build Zone 2 first.
2. **Zone 2 design talk:** levels (15–18 or 15–22), basic mount around level 10, faster climb / level cap, zones built from a kit.
3. **Milestone 4:** a friend can play from a link without help (start screen, first minutes), then the gate review with 5–10 friends.

## Decisions
Current rules, one line each; the full wording and older or superseded calls are in `docs/archive.md` (Desk trim, Dec 14).
- **Love pass finish line (Dec 14):** before friends play: every class walks and does its main attack in 8 directions plus one signature skill each; undead, cult and bosses face you; a sound for every monster and boss move; music in the main places; critters and wind you can see. Everything else comes after friends have it.
- **Zone 1 first:** finish Zone 1 (love pass included) before Zone 2; Zone 1 is the template (Dec 2, Dec 13).
- **Every player character is right-handed** (Dec 14); delivered by Art 1's P8.
- **Pilot first, then fan out; backed-up lanes run 2–3 cards at once** (Dec 14).
- **Targeting settings stay as they are** (Dec 13).
- **Every move gets a look and a sound** (Nov 30).
- **The first horse** is bought from the stable master after Malrec, 12,000, a big gold goal (Nov 30; seller Dec 14).
- **Spell looks grow slowly,** brightest at level 50 (Nov 30).
- **Boss adds:** solo count + 1 per extra player (`bossAdds`) (Nov 29).
- **No casting while moving** for heals and big spells; instants and songs work on the move (Nov 29).
- **Death:** a soul you walk back to, no repairs (Nov 29).
- **Solo first:** groups (tuned for ~5, cap 8) are faster and more rewarding, same difficulty, small XP boost, no group-only content (Nov 29).
- **Group scaling:** per extra player, monster health +90%, damage +30% (stops past 5), one extra monster per 2 players; XP split by `GROUP_XP` so a duo levels ~1.2x solo (Dec 13).
- **Multiplayer built to scale:** player ids, the host's phone is a stand-in server, each player gets only what's near; 8 players max phone to phone; you play where the host is (Nov 28).
- **Gear looks:** one look step per zone; white/green no change, blue shows its zone's look, pink its boss's colours; weapons keep look 4's shape through Zone 1, shields change with gear, no capes until the expansion (Nov 27).
- **Power shows through effects** that grow with the numbers, not just gear (Nov 27).
- **Rares:** a few, sprinkled; Ironshell is a named (Nov 27).
- **Line of sight for spells:** walls, rock, pillars and boulders block; fences, trees, graves and water don't (Nov 27).
- **Two kinds of dungeon:** open-world ones you walk out of; instanced ones teleport you out once the boss is dead (Nov 27).
- **Fear never pulls an extra pack;** fleeing wolves and the Pale Rat's call still can (Nov 27).
- **Screen shake only for story moments; no count badges on mobs** (Nov 27).
- **Old Zone (Gate Road) is frozen,** DEV only (Nov 27).
- **The game never pauses:** choices show as a marker on their button (Nov 20).
- **Portrait phone;** more world comes from zooming out (Nov 17).
- **Spell grid:** 2×4, all 8 spells the same size, the player arranges them; Back/Next targeting (Nov 18).
- **No potions:** fast regen out of combat (5%/s, 12% sitting); respawns 2 min, 5 min for named and bosses (Nov 18).
- **Skill tree = forks** at level 10 and every even level, majors at 20/30; power from level, not picks; free swaps at campfires (Nov 18–19).
- **Scaling:** breadth grows (more pets, more targets), depth stays flat, zone levels fixed (Nov 19).
- **Spread-out levels:** plan each zone's bands before building; each area starts where the last ends (Nov 18).
- **Tune toward Malrec,** not the Skeleton King; forks judged on longevity (Nov 19).
- **Big pulls stay:** no cap on how many chase you (Nov 18).
- **Soloable at different difficulty by class;** Cleric tough but slow, Warrior the ultimate tank (Nov 17).
- **Art:** style B (top-left light, hue-shifted shading, black outline), low ground fog, 15×18 characters drawn at size, everyone starts in rags, gore on (off switch later), no hit-stop (Nov 17–21). Similar pixel games aren't a worry (Nov 29).
- **Zone 1 shape:** named summoned with a key if not up; the map fills as you explore; chests; rares 1 in 100; Malrec's dungeon is the first instance (Nov 17).

## Idea backlog
In its own file now: `docs/backlog.md` (read it only when adding an idea or pulling a card).

## Known issues
Older entries are in `docs/archive.md` (Desk trim, Dec 14).
- **After B2:** the sim Rogue dies a lot on the climb (time fine); bare level-15 Dungeon 1 loses a boss for Cleric, Paladin, SK (kit + forks wins); playbook level columns are pre-B2; Thornskin on a group member untested on two phones; Flame Wall draws as a round patch.
- **Multiplayer:** monsters are shared only where the host is (kept until the server); some floating words and "Interrupted!" stay host-only; Follow can take the long way; a host locked over 3 minutes drops guests; same-Wi-Fi play uses a free shared relay; Host/Join needs internet.
- **Freeze/black screen vs the Bellringer as a Necro** (seen once, Nov 22): watch on the next playthrough; Settings → Game → Copy crash report.
- **Level 10+ fork gaps** (Paladin Sanctuary, Necro Bone Pair + Twin Plague, Monk/Magician A sides, one-sided level 10 picks): parked for a later balance pass.
- **Sim bots play perfectly** (interrupts, kiting): phone play is harder; judge fun by playing.
- **Areas refill when you walk out and back; hidden chests refill on reload** (fine until the server).
- **Mobs can get hung up on trees** in Wolfwood's thick firs.
- **Pets get no buffs;** placeholder pet art (elementals, minion).

## Changelog
Last 15 entries, newest first; older ones are in `docs/archive.md`.
- **Dec 14, 22:15** **Attacks face what they hit** (Art 1, owner): running away mid-attack no longer turns the swing away from the enemy; every class, teammates too.
- **v0.540** **Spell bars over monsters** (Code chat, owner): orange, with the spell's name, over the caster's head; bosses' stay at the screen edge when off it; the purple mid-screen bar is gone.
- **v0.539** **The Warrior's swing in 8 directions** (Art 1, P8, owner picked B): up, cut, follow-through with a steel trail, toward the enemy, for you and teammates.
- **Dec 14, 22:05** **Howl, charge, shriek** (Sound chat, S17, owner's picks): Greyfang howls, the boar's hooves pound as it charges, Old Gnawbone shrieks; wolf snarl a little lower.
- **Dec 14, 21:45** **Monster sound check** (Sound chat, S17b, owner): zombies quieter and one groan at a time, all monster cries evened, skeleton rattles steady, spells a teeny bit lower; howl, charge and squeal takes on the Sound showcase.
- **v0.534** **Top frames + map exits** (Code chat, UI1 pilot + MAP1): matching Grave-iron frames with portraits, badges, cast bar, effect rows and a quest line; ways out always on the map, with levels on a tap; smoother map; the log names where you wake after dying.
- **v0.537** **Every frog climbs back out; the lockbox is the graves' reward** (Art 2, GD1/CR1, owner's notes).
- **v0.533** **The gravedigger's corner and the frog's rock** (Art 2, GD1, FROG1; 1 helper).
- **v0.529** **All Zone 1 water is wadeable** (Code chat, GY1b, owner): the rat tunnel pool and the chapel's herb pond.
- v0.528 Art 1: the armed Warrior walks and stands in 8 directions (sword right hand, shield left), for you and teammates; draft of his main swing in 8 directions (P8)
- **v0.527** **Walk behind it, it covers you, everywhere** (Code chat, HB3, owner OK'd Town 1): props, chests and ground critters sort with characters in all areas; posts never fade. The map opens on release (MAP1 step 0).
- **v0.521** **Summoned bosses for everyone, spell bar in order, graveyard wading, draw-order pilot** (Code chat, EL1 + HB2b + GY1 + HB3 pilot): guests' summons go through the host; bars fill without gaps (save step 17); loose coffin lids walk-over, smith's barrels lower half; Town 1 props you can walk behind draw in front of you.
- **v0.525** **The Bellringer's bell** (Sound chat, S17, owner picked B): a cracked bell on his Toll; spells and the wading splash a little softer.
- **v0.517** **Fish leap, quieter spells** (Sound chat, S17/S17b, owner): a splash as fish leap out, not only the landing; spells about a third quieter and evened; Bellringer's Toll takes on the Sound showcase.
- **v0.482** **Hitboxes that match what you see** (Code chat, HB1, 2 helpers): 4 px collision grid; trunks, feet of posts and stones, rails, curved cave walls/pool/sinkhole, colonnade solid, tower/orb/hearth lined up. New baseline.
- **v0.469** **Fewer Marsh beetles** (Code chat, owner): 11 → 7.
- **v0.466** **The demon's chant** (Sound chat, S13c, owner): a deep choir, then muttering into a low choir as Malrec's eye rises; moths quieter; the banker's coin flip without the catch.
- **v0.462** **Marsh glade bigger + DEV mount poof** (Code chat, owner): bigger open glade and pond with fish/frogs/fireflies, 4 big beetles; the DEV mount plays the summon poof too.
- **v0.460** **Orb hum tail + chant round 2** (Sound chat, S13b, owner): the orb hum fades out on a long curved tail; demon chant A+C mixes (shorter, quieter, timed to the eye) on the Sound showcase.
- **v0.457** **Owner's play notes, part 1** (Code chat, PN1 1–3): Rogue Backstab works from the front at half the from-behind hit; Stab, Flurry, Hundred Fists and Crane Kick roll each hit on its own; Ironshell and the 5–6 beetles moved to the Marsh (north-west glade). New sim baseline.
