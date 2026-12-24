# OLD3: the last black-lined props as pictures (Art 1, six helpers, Dec 24; DRAFT, `?old3=1`)
About 140 pictures: `tools/old3/{graveb,graves,camp,chapel,crypt,cross}.py` -> `js/data/o3_*.js`; recipes in each .py's header. Picked by `O3USE` (`o3Prop`, js/area.js); tiles by the `OLD3` hooks in js/area.js (headstones, dug graves, iron fence, gate posts, chapel wall, bridge, paddock fence and gate, frog rock).
**Checked:** reachable ground old against new in 8 areas: no monster, chest or exit cut off (tools: flood fill at 4 px).
**On his yes:** make `OLD3` true unless `?old3=0`; line in js/data/changes.js; copy the .py header recipes into docs/area-rules.md; tick the golden set page; Godot re-exports graveyard, wolfwood, chapel, crypt, rat_tunnel, crossroads, town1, dungeon1_f2 (glow caps).
**Tied to the map:** bone-wall pieces, den bones, glow caps and banners are matched to their tiles; move one on a map and update its list in the .py.
**Keep dark:** the bell tower's arch (x 17-30, y -11 to -2): the swinging bell paints that box.
**Weak:** the fence running up the screen reads thin; the scratched-out eye on the shrine is a red scrawl; the crypt's webs are faint; the shrine's solid foot grew 14 -> 26 px; the paddock's west side is knobbly.
**Left, still black-lined:** the chapel's cloister columns (tile `pillar`, `drawColumn`) and its barred east gate.
