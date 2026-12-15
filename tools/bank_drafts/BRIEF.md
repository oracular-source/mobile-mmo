# Bank redraw brief (TB1, owner Dec 14 19:00)

Owner: the Town 1 bank reads as "a stone shed". It should look **important, a little extravagant**, and read as a bank at a glance on a phone. Footprint stays **5x3 tiles (80 x 48 px)**; it may rise up to ~90 px above its footprint (objImg pads 96 px). Everything else in town stays as it is.

## What reads as a bank (from references: "pixel bank", "video game bank", RuneScape/fantasy RPG banks, real banks)
The 2–3 shapes that say "bank": (1) a **grand front**: columns or pilasters and a raised entrance with **wide stone steps** (real banks sit up on a plinth); (2) **gold**: a big gold coin/emblem, gilded trim, a gold sign; (3) **security**: heavy bronze/iron-bound double doors, **barred windows**. Extras that make it feel rich: carved cornice, a pediment, lanterns either side of the door, banners with the coin, a copper/slate roof with gilded ridge or finials.

## Rules (docs/area-rules.md, CLAUDE.md)
- Dark 2D pixel art, 3/4 top-down: the south wall faces you, the roof seen from above, black outline (`AP.out`) round the shapes, light from the top left, a shadow at the foot. Same dusk palette as the town (look at `drawTownProp` in js/area.js: townhouse, forge, wizard tower, stable). Use `AP` colours + a few of your own; gold `#c9a227`/`#e8c850`/`#8a6a10` like today's sign.
- Small and detailed, not cartoon-huge. It must sit next to the wizard tower, the gate and the stable without towering over the gate (the gatehouse is ~ 100 px tall). Doors ~ people-sized (characters are 15x18).
- The banker NPC stands by the door at tile (23.5, 16.3), i.e. just in front, left of the door: keep the door centred or slightly right.
- **Back wall line**: walk-behind is only the roof strip above (picture top + front wall height); the 3-row footprint stays solid. Don't draw anything below the footprint's bottom edge (B) except the step lip/shadow 1–2 px.
- Nothing hanging over the street to the left (x < X) by more than 3 px.

## How to draft
- Your take is one file `tools/bank_drafts/take_<letter>.js` holding the whole block, starting with the line `  if(k==='bank'){` and ending with `return true}` (2-space indent, same variables as today: g, R(x,y,w,h,colour), o, X, Y, W, H, B=Y+H, shadow(x,y,w,h), AP, ah(x,y,seed) a hash 0..1, townRoof(R,x0,x1,y0,y1,c,hi,dk)). Start from `tools/bank_drafts/today.js` (today's bank) for the conventions.
- Render in the real game: `python3 tools/bank_drafts/render.py tools/bank_drafts/take_<letter>.js out/bank/<letter>` from the repo root (writes `out/bank/<letter>_x4.png` close-up and `_town.png` with the neighbours). Look at both with the Read tool after each change. Prints JS errors: must be `errors: []`.
- Squint test at `_town.png`: would someone call it a bank without being told? Iterate 3–5 rounds until it reads and nothing overlaps.
- Do not edit any other file. Do not commit or push.
- Report back: 3 lines on what makes your take read as a bank, and the colours/sizes you used.
