# Credits and asset log

Every asset in the game is listed here with its source and license.

| Asset | Made by / source | License |
| --- | --- | --- |
| All character, mob and tile sprites in `js/data/sprites.js` (Druid, shambling corpse, grave rat, mire beetle, Old Gnawbone, default skin body and weapons (staff, sword, mace, dagger, shield, bow, spear, lute), Magician's earth and fire elementals, trees, gravestones, ground) | Original, made for this project | Owned by the project |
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
| Skeleton King head-off/bats-out draft frames and the bat (`js/data/king_fx.js`, drawn by `tools/king_bats_draft.py`, played by `js/kinghead.js`) (draft, v0.268) | Made for this game (Claude, Nov 29) | Original |
| Brother Malrec pass draft frames (`tools/malrec/*.json`, drawn by `tools/malrec_pass_base.py`, `_swing`, `_casts`, `_entrance`, `_death`) and clips `docs/media/clips/v0.288-malrec-*.gif` (draft, v0.288) | Made for this game (Claude, Nov 30) | Original |
| Malrec finale demon souls and watching eye (`js/data/malrec_finale_fx.js`, drawn by `tools/malrec_finale_draft.py`; code `js/malrec_finale.js`) and clips `docs/media/clips/v0.303-malrec-finale-*.gif` (v0.303) | Made for this game (Claude, Nov 30) | Original |
| The horse's summon poof (white cartoon cloud) drawn in `js/mount.js` (Code M1, redrawn v0.298) | Original, made for this project | Owned by the project |
| Wolf pilot round 4: 8-direction walks and bites for the blight wolf, Old Scar and Greyfang (`js/data/mob_dirs.js`, written by `tools/wolf_export.py` from `tools/dir_wolf3.py` and `tools/dir_greyfang3.py`) | Made for this game (Claude, Dec 13) | Original |
| tools/icon/takes/*.png (app icon drafts A/B/C) | Made by us (Claude, Art 2 chat, Dec 13), from the game's own sprites and palette | Original |
| `icon-180.png`, `icon-192.png`, `icon-512.png`, `icon-maskable-512.png` (Oren's Eye app icon, Malrec's eye in his hood; `tools/icon/icons_r3.py`) | Made by us (Claude, Art 2 chat, Dec 13) | Original |
| Wolf tracks (`js/area.js`), crow flying pictures (`js/crows.js`), the wizard's walk (`js/data/townsfolk.js`, drawn by `tools/townsfolk_draft.py`) (v0.559) | Original, made for this project | Owned by the project |
| Deer and rabbit run, walk and sniff pictures (`js/critters.js`) (v0.570) | Original, made for this project | Owned by the project |
| Town music takes (`docs/media/clips/v0.581-mus-town-*.mp4`, `v0.611-mus-town-*.mp4`; instruments and tunes in `tools/music/`) (v0.581) | Original, written and played in code (Claude, Sound chat, Dec 15) | Owned by the project |
| `audio/town.mp3` (Lantern Light), `audio/graveyard.mp3` (The Well) (v0.619) | Original, written and played in code (`tools/music/`, Claude, Sound chat, Dec 15) | Owned by the project |
