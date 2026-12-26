# Credits and asset log

Every asset in the game is listed here with its source and license.

| Asset | Made by / source | License |
| --- | --- | --- |
| All character, mob and tile sprites in `js/data/sprites.js` (Druid, shambling corpse, grave rat, mire beetle, Old Gnawbone, default skin body and weapons (staff, sword, mace, dagger, shield, bow, spear, lute), Magician's earth and fire elementals, trees, gravestones, ground) | Original, made for this project | Owned by the project |
| The new trees (TREE1: oak, birch, poplar, fir, spruce, Scots pine, dead fir) in `js/data/trees2.js`, drawn by `tools/trees2/` | Original, made for this project | Owned by the project |
| Rags character look (gear tier 0) for all 14 classes, new rat sprite and its colourways, in `js/data/sprites.js` (v0.19) | Original, made for this project | Owned by the project |
| Wolfwood monsters (blight wolf, Greyfang, Old Scar, thornback boar) in `js/data/sprites.js` (drawn in `tools/wolfwood_mobs.py`), and the Wolfwood art drawn in `js/area.js` (firs, the dead giant tree, boulders, needles, moss, blight and fern ground, the crypt tunnel mouth, Greyfang's den, the hunter's lean-to, drying rack, traps, fallen logs, stumps) (v0.40) | Original, made for this project | Owned by the project |
| Tunnel rat and big tunnel rat, Old Gnawbone's own sprite (`js/data/sprites.js`), and the crossroads and rat tunnel art drawn in `js/area.js` (earth walls, rat holes, dirt piles, plank bridge, campfire, signpost, sinkhole, back hole, light shafts, Gnawbone's bone pile) (v0.29) | Original, made for this project | Owned by the project |
| Minimap marker shapes in `js/minimap.js`, and the UI draft sheets `art/drafts/ui-minimap-options.png` and `art/drafts/ui-icon-styles.png` (drawn by `tools/ui_drafts.py`) (v0.48) | Original, made for this project | Owned by the project |
| Every sound effect in the game (weapon hits by blade/blunt/fist, crits, getting hit, can't-do-that), built in the browser from the recipes in `js/data/sounds.js` by `js/audio.js` (v0.256, rebuilt v0.259) | Original, made for this project (synthesized in code, no recordings) | Owned by the project |
| Sound showcase take A (`tools/showcase/sound/a/*.mp3`: knifeSlice, knifeSlice2, chop, impactWood_heavy, impactPunch_medium/heavy, impactPlate_heavy, impactSoft_heavy, error_001/004; converted to mono mp3), not in the game yet (v0.259) | Kenney (kenney.nl) "RPG Audio", "Impact Sounds", "Interface Sounds", via github.com/OmniTender-Systems/game-audio-assets (vendor/kenney, each pack's License.txt) | CC0 1.0 |
| Fonts | System monospace fonts on the player's device | Not bundled |
| `js/data/icons.js` (spell icon shapes) | Made for this game (Claude, Nov 20) | Original |
| `js/ui.js` (`ICON_SHAPES` m_*: Menu icons; `HUD_ICONS`: sword, menu lines, chat bubble) | Made for this game (Claude, Dec 14) | Original |
| Dungeon 1 art drawn in `js/area.js` and `js/render.js` (pews, flood water, bone niches, stone steps, ember pits, the altar and its slab, stained-glass windows, refectory tables, the cage, the bell mould, Grasp of the Deep's hands, the Toll's ring) and its placeholder monsters (`ROBED` in `js/data/sprites.js`: mender, deacon, the Drowned Prior, the Bellringer, Brother Malrec; the candle wisp) (v0.63) | Original, made for this project | Owned by the project |
| Undead and Brother Malrec sprites (`UNDEAD_SPR` in `js/data/sprites.js`, drawn by `tools/undead_mobs.py`), draft sheets `art/drafts/undead-draft1.png` and `art/drafts/named-draft1.png` (`tools/named_mobs.py`) (v0.65) | Made for this game (Claude, Nov 21) | Original |
| Drowned Prior and Bellringer draft sheet `art/drafts/monastery-named-draft1.png` (`tools/monastery_named.py`) | Made for this game (Claude, Nov 21) | Original |
| Redesign pass draft sheets `art/drafts/redesign-draft1.png`, `redesign-draft2.png`, `redesign-draft3.png` (`tools/redesign_pass.py`) | Made for this game (Claude, Nov 21) | Original |
| Dungeon 1 rebuild art (v0.66): drained floor, flood water over the held stairs, Grasp of the Deep's ripples (`js/area.js`, `js/render.js`), the great ash wisp (`GWISP_SPR`) and the cult summoner (`ROBED`) in `js/data/sprites.js` | Original, made for this project | Owned by the project |
| Player base look, hand-drawn at 15x18 for all 14 classes (`RAG15` in `js/data/sprites.js`, drawn by `tools/player_rags.py`), draft sheet `art/drafts/players-draft1.png` (v0.68) | Made for this game (Claude, Nov 21) | Original |
| Player bodies and attack poses for all 14 classes (`PLAYER15` in `js/data/sprites.js`, from `tools/player_pass_draft.py` via `tools/player_frames.py`), draft sheet `art/drafts/players-pass-draft2.png` (v0.112) | Made for this game (Claude, Nov 27) | Original |
| Teaser video soundtrack (`tools/teaser/music.py`, synthesized from sine waves and noise; not in the game) | Made for this project (Claude, Nov 21) | Original |
| `js/data/weapons.js` (weapon looks, all types and tiers) | Made by us (Claude, from the owner-approved draft 4) | Original |
| PeerJS 1.5.4 (multiplayer connection library, `js/net.js` loads it from unpkg.com only when you tap Host or Join; not stored in the repo) | PeerJS contributors, https://peerjs.com | MIT licence (code, not art) |
| The Skeleton King's second look in 8 directions and his crypt bats (`js/data/king8.js`, `js/data/kingbats2.js`, drawn by `tools/king2/`) (live v0.939) | Made for this game (Claude, Dec 23) | Original |
| Brother Malrec pass draft frames (`tools/malrec/*.json`, drawn by `tools/malrec_pass_base.py`, `_swing`, `_casts`, `_entrance`, `_death`) and clips `docs/media/clips/v0.288-malrec-*.gif` (draft, v0.288) | Made for this game (Claude, Nov 30) | Original |
| Malrec finale demon souls and watching eye (`js/data/malrec_finale_fx.js`, drawn by `tools/malrec_finale_draft.py`; code `js/malrec_finale.js`) and clips `docs/media/clips/v0.303-malrec-finale-*.gif` (v0.303) | Made for this game (Claude, Nov 30) | Original |
| The horse's summon poof (white cartoon cloud) drawn in `js/mount.js` (Code M1, redrawn v0.298) | Original, made for this project | Owned by the project |
| Wolf pilot round 4: 8-direction walks and bites for the blight wolf, Old Scar and Greyfang (`js/data/mob_dirs.js`, written by `tools/wolf_export.py` from `tools/dir_wolf3.py` and `tools/dir_greyfang3.py`) | Made for this game (Claude, Dec 13) | Original |
| The chapel cult's new looks and Brother Tallow: standing, steps, idles, attacks, casts, deaths (`js/data/cult.js`, written by `tools/cult_export.py` from `tools/cult_looks.py`; the zealot's 8 directions in `js/data/mob_dirs.js` from `tools/dir_cult.py`) | Made for this game (Claude, Dec 16) | Original |
| tools/icon/takes/*.png (app icon drafts A/B/C) | Made by us (Claude, Art 2 chat, Dec 13), from the game's own sprites and palette | Original |
| `icon-180.png`, `icon-192.png`, `icon-512.png`, `icon-maskable-512.png` (Oren's Eye app icon, Malrec's eye in his hood; `tools/icon/icons_r3.py`) | Made by us (Claude, Art 2 chat, Dec 13) | Original |
| Wolf tracks (`js/area.js`), crow flying pictures (`js/crows.js`), the wizard's walk (`js/data/townsfolk.js`, drawn by `tools/townsfolk_draft.py`) (v0.559) | Original, made for this project | Owned by the project |
| Deer and rabbit run, walk and sniff pictures (`js/critters.js`) (v0.570) | Original, made for this project | Owned by the project |
| Boar cave mouth and room props (`js/data/boarcave_mouth.js`, `js/data/boarcave_props.js`, drawn in `tools/boar_cave_mouth.py` take C and `tools/boar_cave_mock.py`) (BOAR1, Dec 20) | Original, drawn pixel by pixel for this project (Claude, Art 2 chat) | Owned by the project |
| Town music takes (`docs/media/clips/v0.581-mus-town-*.mp4`, `v0.611-mus-town-*.mp4`; instruments and tunes in `tools/music/`) (v0.581) | Original, written and played in code (Claude, Sound chat, Dec 15) | Owned by the project |
| `audio/town.mp3` (Lantern Light), `audio/crossroads.mp3` (Hearth After Dark, weirdness 2 since v0.682), `audio/tunnel.mp3` (Under the Road), `audio/graveyard.mp3` (The Well, weirdness 2 since v0.666), `audio/crypt.mp3` (The Well, deeper, v0.666), `audio/wolfwood.mp3` (The Hollow Pines, weirdness 2 since v0.682), `audio/chapel.mp3` (Lantern in the Fog), `audio/dungeon.mp3` (Old Bells) (v0.627) | Original, written and played in code (`tools/music/zone1.py`, Claude, Sound chat, Dec 16) | Owned by the project |
| Graveyard music takes (`docs/media/clips/mus2-graveyard-w0.mp3`, `-w2.mp3`, `-w3.mp3`, `-w5.mp3`, `-w10.mp3`; drafts, not in the game) | Original, written and played in code (`tools/music/weird.py`, Claude, Sound chat, Dec 16) | Owned by the project |
| Soundbank and graveyard sketch (`docs/media/clips/mus5-*.mp3`; drafts, not in the game) | Original, made in code (`tools/music/bank.py`, Claude, Sound chat, Dec 18) | Owned by the project |
| Ruined Chapel, Gnawbone's sinkhole and the crossroads signpost (`js/data/chapel2.js`, `js/data/sink2.js`, drawn in `tools/chapel2/draw.py`, `tools/sink2/draw.py`) (CHDOOR1, SINK2, Dec 20) | Original, drawn pixel by pixel for this project (Claude, Art 2 chat) | Owned by the project |
| Fallen logs and floor candles (`js/data/logcandle2.js`, drawn by `tools/logcandle2/draw.py`) and clips `docs/media/clips/v0.895-old1-*.gif` (OLD1 add-on, Dec 20) | Made for this game (Claude, Art 1 chat, Dec 20) | Original |
| Gem cutter's stall, its lamp flame and sparkle (`js/data/gemstall2.js`, drawn by `tools/gemstall2/draw.py`) and clips `docs/media/clips/v0.905-stall1-*.gif` (STALL1, Dec 20) | Made for this game (Claude, Art 1 chat, Dec 20) | Original |
| Crossroads gate and town wall, three takes (`js/data/gate2.js`, drawn by `tools/gate2/draw.py`) and clips `docs/media/clips/v0.912-*.gif` (GATE1, LINES1, Dec 20) | Made for this game (Claude, Art 1 chat, Dec 20) | Original |
| Town 1 without black lines: smith, bank, wizard's tower, well, wagon, barrels, bench, lantern and stable recolours (`js/data/townbld2.js`, `townprops2.js`, `lantern3.js`, `stable3.js`; tools `tools/townbld2`, `tools/townprops2`, `tools/lines1`) and clips `docs/media/clips/v0.917-lines1-*.gif` (LINES1, Dec 23) | Made for this game (Claude, Art 1 chat and helpers, Dec 23) | Original |
| Boulders, bushes, little stones and hand carts (`js/data/oldprops.js`, drawn by `tools/oldprops/draw.py`) and clips `docs/media/clips/v0.901-old1-*.gif` (OLD1 draft, Dec 20) | Made for this game (Claude, Art 1 chat, Dec 20) | Original |

- Dungeon 1 gate picture (`tools/d1gates/draw.py` -> `js/data/d1gates.js`): original, drawn for the game (Dec 23).
- Dungeon 1 props (`tools/d1props/*.py` -> `js/data/d1p_*.js`): chests, cage, tables, bedrolls, urns, book pyre, bones, altar, carpet, banners, foundry, grave slabs, ember pit, candlesticks: original, drawn for the game (Dec 24).

| NIGHT1 drafts (Dec 24) | Source | License |
| --- | --- | --- |
| Moving water and creek stones (`js/water2.js`) | Made for this game (Claude, Dec 23) | Original |
| Wind: tree movement maps, blowing leaves, leaning grass (js/data/wind2.js, js/wind.js, tools/wind2/) | Made for this game (Claude, Dec 23) | Original |
| Rat tunnel pictures: mudslide, wrecked cart, lost wheel, sack, bone heap, earth mounds, roots, puddles, stones (js/data/tunnel2.js, tools/tunnel2/draw.py), floor and walls (js/tunnel2.js) | Made for this game (Claude, Dec 23) | Original |
| Chapel yard floor and cult props (js/chap3.js, js/data/chap3props.js, tools/chap3/draw.py) | Made for this game (Claude, Dec 23) | Original |
| Crypt bats: asleep, waking, side and back views, hit, death, bat wing bag picture (`tools/cryptbats/draw.py`, `js/data/cryptbats.js`) | Made for this game (Claude, Dec 23) | Original |
| The dead getting up: grave climb, skeleton rebuild and heap, drowned drafts (tools/rise2, js/data/rise2.js) | Made for this game (Claude, Dec 23) | Original |
| Town garden pieces, swinging gate, stable horse heads (tools/town3/draw.py, js/data/town3.js) | Made for this game (Claude, Dec 23) | Original |
| Ironshell's hide from every side (js/data/ironhide.js, tools/ironhide/), riding horse drafts (tools/horse2/) | Made for this game (Claude, Dec 23) | Original |
| Boar Boss swing and death, Curled Tusk and Wallowed Boots icons (`js/data/boarboss_gore8.js`, `js/data/item_icons.js`) | Made for this game (Claude, Dec 23) | Original |
| Deer and rabbit calm frames (js/critters2.js) | Made for this game (Claude, Dec 23) | Original |
| Clips `docs/media/clips/v0.944-*.gif` | Filmed from the game (Claude, Art 2 chat, Dec 24) | Original |
| Horse, all views (`js/data/horses2.js`, `tools/horse2/build.py`) | Made for this game (Claude, Dec 24) | Original |
| Drowned monk, 8 directions (js/data/drowned8.js, js/data/rise2.js) | Made for this game (Claude, Dec 24) | Original |
| Wind: bend maps for firs, pines and dead trees (js/data/wind2.js, tools/wind2/) | Made for this game (Claude, Dec 24) | Original |
| Skeleton King's falling sword (js/data/king8.js `dsword`, tools/king2/moves.py) | Made for this game (Claude, Dec 24) | Original |
| Hand lantern (js/data/handlantern.js, tools/handlantern/draw.py) | Made for this game (Claude, Dec 24) | Original |
| OLD3 and OLD4 props: graveyard, hunter camp, chapel (columns and gate Dec 26), crypt, rat tunnel, crossroads (js/data/o3_*.js, tools/old3/) | Made for this game (Claude, Dec 24) | Original |
| Title "Oren's Eye" (godot/assets/start/title.png, tools/start2/logo.py) and the start screen's campfire, filmed from the game (campfire.png) | Made for this game (Claude, Dec 25) | Original |
