# D1PASS props, LIGHT2 and TUN1: drafts waiting on the owner (Art 1, Dec 23-24 night; 8 helpers)

All behind switches, nothing live: `?d1props=1` (Dungeon 1's props), `&chest=B`, `?light2=1`, `?tun1=A|B`. Clips and questions: Art lane showcase. Film any spot: `FILM_SPOT="area,px,py,cx,cy,w,h,frames" python3 tools/showcase/film.py spot` (`FILM_MOBS=1` keeps the monsters).

## On his yes
- **Props:** make `D1PROPS_ON` true (js/area.js); in `flameLines` drop `D1PROPS_ON&&` (fixes a live bug: the altar's own picture hides its two candle flames); old drawings of these kinds go once nothing else uses them; chest pick = `chest=` in js/render.js `chestPic`. `D1ALL` = kinds that change in every area (book_pyre: the chapel too; feast_table: the crypt). Pictures: tools/d1props/*.py -> js/data/d1p_*.js, shelves in js/data/d1set.js.
- **Coffins:** Dungeon 1 uses the crypt's approved pictures (`cpKind`, the `C` tiles).
- **Lights:** make LIGHT2 the default; spills sit in `LIGHT2_SPILLS` (js/area.js): if stairs move, move their line. The old `light_shaft` lines at the sinkhole and crypt stairs can then leave the maps. Altar: move its light from the middle to the two candles (rule: light from its real source).
- **Tunnel:** the picked take becomes the default; `TUN1_WALK` and the puddles are placed by hand for this map. Adds ~0.5 s of building on a PC: check it on his phone.
- Then recipes below into docs/area-rules.md, What's new line, credits, Godot re-exports (dungeon1, dungeon1_f2, rat_tunnel, crypt, chapel). Not in Godot yet: breathing coals (`d1Embers`, `d1PitGlow`), `pyreFlame`, beams.
- **Walk-test** on a phone: round the tables, urn, firewood, pit rim (its corners moved ~5 px).
- **Asked by helpers, our picks taken unless he says otherwise:** bedrolls in the chapel camp too (yes, look first); a torch by the foundry gate (yes, one side); pyre's light stays small; den's daylight stays soft; the skull in the one broken grave slab stays.

## How they're drawn
- **Tables (48x16):** a top 7 px deep, three long boards with broken seams, a lip worn bright, 2 px of front, trestles in the dark. Things lie ON the top and darken the wood to their lower right; one thing always hangs or runs over the lip. Each table tells one story.
- **Chests:** domed lid taller than the body, straps in one line over lid and body, the lock the brightest spot. Open: lid up behind a black mouth.
- **Cage and monk:** back to front: floor plate, dark 1 px back bars, monk, lit 2 px front bars, roof plate with its top showing. Bald crown over a brown hair band says monk; warm skin, or he reads as a skull.
- **Books burning:** lit cover, pale page ends on the south side, a dark board; an open book is two pale pages from a dark gutter, black at the outer corners.
- **Skulls (6x7):** big round dome, two dark sockets set low, face narrowing to teeth; several poses, back ones darker. Long bones need a two-lobed knuckle at each end or they read as twigs.
- **Bell mould:** the outline does it (round shoulder, straight waist, flared lip); hoops only at shoulder and lip; pale dry clay so seam and coals glow. **Fallen bell:** rings crown to mouth, a thick lip round a black hollow, clapper low. **Firewood:** logs lying across with a few pale ends, never a wall of round ends (potatoes).
- **The cult's eye:** one design everywhere: pale almond, red iris, black pupil; duller thread on carpets. **Altar:** bright lip, shaded front, cloth in lit ridges and dark valleys, wax hanging in uneven runs. **Carpet:** the cult's crooked red over the monks' straight blue, seen at edges and tears.
- **Grave slab:** a round-headed headstone let into the wall, lit left and top, moss at the foot. **Ember pit:** outer face only in front, sooty inner face only at the back (that makes it deep); only the cracks glow, each patch on its own beat, 3 a second.
- **Indoor daylight:** only from a way out or a crack. A way out gives a spill: brightest on the steps, as wide as the opening, fading over 6-12 tiles, never over rock. A cracked roof gives a beam: one slant for the whole room, four flat steps, fading out upward, a ragged bright patch on the fallen stones. A glowing thing lights the ground in its own colour. Mist on dark earth stays faint, or it reads as light.
- **Dug earth:** worn, plain, loose, damp or wet by distance from the walked lines, the walls and the water, edges softened by noise; three close flat tones each, no speckle; clods and pebbles thick by the walls; then slumped earth, stones in groups, forking roots lit on top.
