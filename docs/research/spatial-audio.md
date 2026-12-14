# Sound that gets closer and further: a baseline

Owner, Dec 13 23:27–23:30: sounds near you felt like "full volume or nothing"; wants dynamic volume and direction, and a
good system now so we don't have to change it later. Researched Dec 13 (Unreal, Unity, Roblox, Web Audio, Wwise docs,
2D-game audio threads). Built in `js/ambience.js` + `AMB_DIST` in `js/data/ambience.js`.

## What games do (short)
1. **One fade curve, two radii.** Every engine gives a sound an inner radius (full volume) and an outer one (silence).
   In between, "logarithmic"/"inverse" curves are used for spot sounds that need a clear position: loud close up,
   falling fast at first and slowly after, so you can still hear something far off. Linear is kept for big background
   layers. Roblox's "inverse tapered" takes the lower of the inverse curve and one that reaches silence at the max, so
   the sound still ends cleanly. Web Audio's own model is the same formula: ref / (ref + roll x (distance - ref)).
2. **Far sounds get duller, not just quieter.** Engines cut the treble with distance ("air absorption"), smoothly.
3. **Direction.** Pan by the direction to the sound (equal-power panning), so a sound right beside you leans hard and a
   far one in the same direction still leans that way.
4. **The listener is the character.** In top-down 2D games the listener sits on the player (or the camera when it
   follows the player, which ours does). Putting it on a detached camera makes sounds feel misplaced.
5. **Voice limits.** Engines cap how many sounds ring at once (Unity's real/virtual voices, Wwise's limits) and drop the
   quietest or lowest-priority ones first, so busy places don't turn into noise.
6. **Buses.** Sounds go through groups (ambience, creatures, your sounds, others, music) with their own volume, so the
   mix can change as a whole (quieter scenery in a fight) and players get sliders.
7. **Walls.** Games muffle a sound when a wall is between you and it (occlusion), and make sound come through
   openings. Cheap 2D version: a line check, muffle + quieter when blocked.

## What we built (Dec 13 night)
- **The fade:** inverse tapered. Full within `ref` tiles (1.5), then `ref/(ref+roll*(d-ref))` with `roll` 0.6, never
  above a taper that reaches silence at the sound's range. Per sound you can set `ref` and `roll` (the graveyard bell:
  `ref:4, roll:0.9`, full by the tower, quiet across the yard).
- **Smooth muffle and echo:** treble from 14 kHz beside a source down to 1.6 kHz at the edge of its range, echo growing
  with it (no more switch at 60% of the range, which was the "fine line").
- **Panning by direction** (`ambPan`, strength `pan` 0.8).
- **Screen edge slack:** sources up to 2 tiles past the screen edge still sound (faint, by the curve), so a fire fades
  out as it leaves the screen instead of cutting off.
- **Voice cap:** at most 14 scenery sounds ringing; past that only the closer half still plays.
- Same curve for critters (crows, frogs, bats, moths) and townsfolk (anvil, coin).

## Done Dec 13 23:44 (owner picked 1, 2, 4; said no to 3: scenery stays the same in fights, "feels more real")
Monster and other-player sounds on the same curve; walls muffle; Other players slider (your/monster/ambience already existed).

## Worth doing early (before the world fills up)
1. **Every positional sound on this one curve:** monster notices, monster hits, other players' sounds and spells still
   use their own older rules (`sfxOther`, `OTHERS.range`). Moving them onto `ambFall`/`ambPan` makes the whole game
   behave the same. Small.
2. **Buses + sliders:** your sounds, monster sounds, ambience, music (already a Z1 card). Do it before music lands.
3. **Hush scenery in fights** (ducking): ambience bus down a few dB while you're in combat, back up after.
4. **Walls muffle:** `sightClear` (js/path.js, used for spells) between you and a placed source: blocked = muffled and
   about half as loud. Cheap; needs care so a source's own tile doesn't block it.
5. Later, if wanted: true moving loops for sources that never stop (a river), instead of quick repeated one-shots.
