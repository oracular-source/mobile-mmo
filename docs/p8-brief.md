# Drawing a class in 8 directions (P8): the brief for helpers

Goal: one player class standing, walking (2 steps) and doing its main attack in 8 directions (n ne e se s sw w nw), right-handed, as data the game's own code draws. Worked examples, read both first: `tools/player_dirs_group1.py` (Paladin, Shadow Knight, Cleric) and the "right-handed" section of `docs/area-rules.md`. Drawing code: `p8Gear`, `p8Img`, `p8Arm`, `p8Pose`, `p8Swing` in `js/render.js` (the comment above `p8Swing` lists every field a beat can have: two arms, held off-hand items, bare fists, whole drawn beats, loose pixels for a bowstring or arrow).

## What you make
- `tools/player_dirs_<class>.py` with a `build(D, O)` function (D = today's PLAYER_DIRS, O = OFFHAND_LOOKS) returning this class's entry, and a main that writes a full copy of player_dirs.js with the class added to the path you give it. **Never overwrite `js/data/player_dirs.js`, don't edit js/render.js or other shared files, don't commit, push, publish or touch docs.** If the shared drawing code truly can't do something, say exactly what is missing in your report.
- Entry: `{n:{s,a,b}, ne:…, …, arm:{V, w, o, sh, sw, mv}}`. Views are 18 rows x 15 letters (`PLAYER15[cls].c` letters). top level = empty-handed body; `arm.V` = body with the weapon hand out; `w[view]` = [x, y, 1 in front, angle]; `o[view]` = off hand: ['face'|side form, x, y, front, drop] or ['held', x, y, front, drop, angle]; `sh` = side forms per look (one per look 0-3); `sw` = main attack with the weapon; `mv[pose key]` = other moves, bare punches included (`p1 p2 p3 main dbl …`, the keys in js/anim.js `punchPose`/`animPlayer`). Optional `L` = a whole second set of views (the Bard playing his lute while calm).

## The owner's rules
1. **Right-handed in every direction.** Today's walk pictures are drawn mirrored, so they look left-handed: don't copy that. Weapon hand: viewer's LEFT from the front (s, se, sw), viewer's RIGHT from behind (n, ne, nw); facing east it's the near hand (over the body), facing west the far one (reaching out ahead of him). Off hand = the opposite.
2. **South-east is the approved look** (`PLAYER15[cls]` `.e.s`, face toward the right): keep its design, colours and details. Don't redesign, don't add marks.
3. **Model sheet first:** same head size (9 wide, cols 3-11, unless the approved head differs), same shoulder row, belt row and feet row (16) in all 8 views; centre the body on col 7. Legs on cols 4-10 like the others (`LEGS`, `ELEGS` in group 1), so he doesn't wobble when he turns.
4. A head turn is enough to tell se from sw. From behind no face and no lines that could read as one.
5. Light from the top-left always: a mirrored view is re-lit (`relit`, swap H and d).
6. All 8 views are their own data; nothing is mirrored by the game. An asymmetric detail (feather, knot, sash tail, quiver) stays on the same side of his BODY as he turns.
7. An off-hand item never fully disappears: from behind at least a 1-pixel line of it shows.
8. East: nothing may cover the face (tilt a big weapon out ahead).
9. **Attacks:** three beats, wind-up then strike then follow-through; a long wind-up, a fast strike. They go toward the enemy in that direction and must never look like a straight up-and-down "bonk". Reuse today's attack idea for the class (same weapon use, same hands), drawn per direction. Keep the first beat exactly the class's `ATK_T[cls].main[0]` seconds (js/anim.js): the hit lands there.
10. Physical attacks never glow. The thin steel trail (`t`) is for blades and heads that travel; not for stabs, punches or arrows.
11. If an attack shows two hits it must really hit twice in the game.

## Check your work (use these, they run the real game code)
- `python3 tools/showcase/dirs_sheet.py <class> <weapon|-> <offhand|-> /tmp/<class>.png <your draft.js>` then LOOK at the picture. Compare with the Warrior's sheet (`warrior gwblade kite`). Try the lowest weapon look, a blue one, each off hand, and nothing equipped.
- `python3 tools/showcase/dirs_game.py <class> <weapon|-> <offhand|-> <tag> <your draft.js>` films walk / attack / attack-slow clips in the real game into `docs/media/clips/` and prints which beat played on each frame (so you know it ran in all 8). Look at a few frames of it.
- Two or three honest passes: fix anything that reads wrong, then stop. The owner reviews next; perfection isn't needed.

## Report back
The draft tool's path, what equipment you filmed, the clip tag, anything you decided that the owner should be asked (short, plain words, max 2 questions), and anything you know is still weak.

## Robes (the Wizard is in the game: owner, Dec 15: "good enough to ship to every other class")
Read `tools/player_dirs_wizard.py` first and import its helpers (`casts`, `bare_casts`, `views`-style assembly, `GRIP`, `OFF`, `relit`); give your class its own tables only where its head, weapon or off hand needs it (set them on a copy or pass them in, never edit the Wizard's file).
- **Their main attack is a spell**, so no `sw`: draw `arm.cx` (weapon in hand) and `arm.cxe` (bare, an open 2x2 hand reaching past the robe), one beat per cast-hold frame: 0 raise, 1/2 held high, 3/4 aimed (1-px shake), 5 snap, 6/7 summon wave, 8/9 summon lift and raise. The Shaman's main attack is a spear jab: he also needs `sw` and the bare punches in `mv`.
- The weapon is carried upright, its foot near the ground (short scepters: held up at the chest). Aimed frames point the head along the line to the enemy; facing straight down it is lowered in front of the feet. It never crosses the face; if its back end would, put the weapon behind the body (`f` 0).
- Anything bent or lopsided on the head stays on the same side of the BODY as he turns. The off-hand item shows at least a pixel from behind.
- Robe hem, legs and belt rows are shared with the Wizard (`W_HEM`, `EHEM`, `LEGS`, `ELEGS`): same size, same wobble-free turn. Keep your class's own robe marks.
- Check: `dirs_sheet.py` (it shows the cast beats) with the lowest weapon, a blue one, a pink one, and nothing equipped. Film: `FAR=40 dirs_game.py` armed and bare, `cast_aim.py` for one spell with a cast bar.

## Skills (P8b, the remaining classes; owner, Dec 15: "keep building with our eyes on all of it")
Every skill of the light fighters, and one signature spell per robe, gets its own drawing in 8 directions. **Worked examples, read first:** `tools/player_dirs_skills.py` (the Warrior) and `tools/player_dirs_skills2.py` (Paladin, Shadow Knight, Cleric; live and loved). The beats' fields are listed in the comment above `p8Swing` in js/render.js.
**Where a drawing goes (arm.*):**
- `sk[ability id]` = `{T:[seconds per beat], v:{view:{top, top2, b:[beats]}}}`: any instant skill, weapon move, self move or spell. An upgrade with another move: its own key, chosen in `skillMove` (js/anim.js). `ske[id]` = the version with no weapon in hand, when it must differ. `free:1` = don't turn to the target (self moves). `turn:[...]` = he spins. `glow:1` on a spell = the weapon's tip lights up through the wind-up (spells only; physical moves never glow).
- `cs[id]` (and `cse[id]`, no weapon) = a spell with a cast bar or the shared hold drawn its own way: the same ten beats as `cx`, aimed or raised.
- `mv[pose key]` = the Monk's moves, keyed as today (`mend fk tl ck fd ls fl hf wf df ds`), with exactly the seconds of `PLAYER15.monk.t`.
**The first beat's length is when the hit, bolt or arrow goes.** Keep today's moment (`ATK_T[cls].skill[0]`, `PLAYER15[cls].t`, `RSHOT`), and never change damage, cooldowns, ranges or any `rng()` roll: looks only.
**The owner's calls for skills:**
- Every attack feels unique; no two skills of a class with the same body move. Long wind-up, fast strike, short hold. Slanted or sweeping, never a straight up-and-down bonk.
- Two hits shown = two real hits. A thrown thing is a real thing in the air (see `stoneToss`), not a line.
- A weapon that isn't used in a move is put away but stays visible on him (`w` on a beat), never gone.
- Nothing covers the face side-on. No arm longer than about 6 pixels from the shoulder (4 for bare robes south-east and south-west).
- Robes: casting stays one shared system. Only the signature spell gets its own body move; what makes a spell unique is mostly what happens after the cast, so don't invent new spell effects.
- Light: a few loose pixels (`x`) in the spell's colour, and for a lit hand the hand pixels themselves. Simple and readable beats fancy.
**How to work:** your own copy of the repo (worktree) and branch. Put drawings in a new `tools/player_dirs_sk_<name>.py` with `build(D, O)` that adds to the class's entry, and a main writing to the path given; never overwrite js/data/player_dirs.js. If a small change in js/ is really needed (a new `skillMove` key, a thrown knife), make it small, commented and harmless while the drawings aren't in. Don't touch docs, clips.json, index.html or changes.js; don't push or publish.
**Check:** `dirs_sheet.py` (prints row names; crop rows to look at them) with a blue weapon and off hand, and with nothing equipped. Film with `SPELL=<id> LVL=15 [FAR=40] [SET='{"field":1}'] python3 tools/showcase/dirs_game.py <class> <weapon|-> <offhand|-> <tag> <draft.js>`; the printed beats must run in all 8 directions with no errors. LOOK at frames from the slow clip. Two honest passes, then stop.
