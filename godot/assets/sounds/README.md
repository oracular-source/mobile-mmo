# Recorded sounds for Godot (pilot)

The web game makes every sound effect and scenery sound live in code (js/audio.js playing the recipes in
js/data/sounds.js and js/data/ambience.js). For Godot we **record** each recipe into a few fixed takes and pick one at
random each play (GODOT2 Q8). Music is already mp3 files in `audio/`; nothing to record there.

## Re-run
```
python3 tools/godot_record_sounds.py                     # records the pilot set into this folder + sounds.json
python3 tools/godot_record_sounds.py --check             # also plays 3 sounds live and compares their levels
python3 tools/godot_record_sounds.py --list /tmp/x.txt   # also writes a listening list (path + one line per file)
```
It needs Playwright and Chrome (the same setup as tools/check.py). It loads the game's real sound code in headless Chrome
and renders with an OfflineAudioContext (sample-exact, faster than real time). When a recipe changes, run it again. The
set of sounds is the `PILOT` list at the top of the tool.

## What's in a file
- **Format:** 16-bit mono WAV, 44.1 kHz. That's the left speaker of the game's stereo mix with the sound straight in front of you.
  WAV, not Ogg: Godot (4.3 and up) imports WAV as **QOA** (Import tab → Compress: QOA; check it's set), which is about 1/5 the size, costs almost nothing to decode and starts
  sample-exact (Ogg has to be decoded while it plays and can start a little late, which suits music better than short hits). The pilot is 6.2 MB as WAV, roughly 1.3 MB after import (QOA is 3.2 bits per sample).
- **Loudness is the game's at default settings, not normalised:** the recipe level × the call's level (MOB_CRY for cries) × the
  slider at 70 → the compressor → the Master boost (SFX_MASTER 2.4) → the limiter. In Godot, a slider at its default is 0 dB.
  Loud hits peak around 0 dB: the web limiter lets a few samples overshoot by up to 0.5 dB and the speaker output clips them. Here they're clipped in the file the same way
  (at most 7 samples per file, inaudible).
- **Baked in:** the recipe's pitch wobble (`jit`) or the scenery pitch roll, spread evenly over its range across the takes;
  the random noise; the room echo.
- **Takes:** 4 when the recipe rolls dice (a pitch wobble, or noise read from a random spot), 1 when nothing in it is random.
  In the pilot, only `level_up` is fixed (1 take). The room echo's random tail doesn't count as dice: it's too small to hear.
- **Not baked (Godot does it per play, sounds.json says how):** see the next section.

## sounds.json
Per sound: `files`, `variants`, `takes` (peak, loudest-50 ms RMS, pitch, length of each), `kind` (sfx = your sounds, mob =
monster voices, amb = scenery spots, crit = critter sounds), `recipe`, `one_shot`/`loop` (all one-shot in the pilot),
`base_volume` (the recipe's vol), `baked_level` (everything multiplied in), and `play`: `slider`, `vol_wobble`, `vol_roll`,
`reach` (range/ref/roll in tiles), `tier` (AMB_TIER), `limits` (max at once, gap, cd), the spot's timing (`every`, `burst`)
or the critter's (`max`, `win`, the sounds it plays together). `game` holds the shared tables: MOB_SFX (pitch and
level per monster), AMB_REACH, AMB_DIST, AMB_FAR, HURT_UNDER, OTHERS, SFX_LIMIT, loot timing.

## Things that depend on the live game, and how Godot should do them
| Live in the web game | Godot |
| --- | --- |
| ±10% level on every play (`vol_wobble`) | `AudioStreamRandomizer`, playback mode random-no-repeat, `random_volume_offset_db` ≈ 0.9, `random_pitch` 1 (the pitch wobble is in the takes) |
| Scenery level roll (`vol_roll`, e.g. moths 0.19–0.32) | not baked (files are at roll 1): set `volume_db = linear_to_db(randf_range(lo, hi))` per play |
| Distance volume (sndSpace / ambFall: full inside `ref`, inverse fall-off, tapered to silence at `range`) | port ambFall into a small GDScript helper and set `volume_db` at play start. Use `AudioStreamPlayer2D` with attenuation 0 (flat) so it only pans. Godot's own curve has a different shape |
| Distance treble cut (14 kHz close → 1.6 kHz at the edge, set once at play start) and extra echo far off (scenery: +0.25 × distance) | 3–4 distance buses (Near: clean; Mid: low-pass ~5 kHz + a little reverb send; Far: low-pass 1.6 kHz + reverb), picked at play start like the web game does |
| Behind a wall (half volume, low-pass 900 Hz) | a Wall bus (low-pass 900) + -6 dB, using a sight raycast |
| Left/right (StereoPanner, max ±0.85) | AudioStreamPlayer2D panning. Scenery files already hold the web panner's centre level (-3 dB). Check that Godot's centre doesn't add another -3 dB, by playing one take next to the web game |
| Pitch per monster type (MOB_SFX `p`, 0.6–1.23) and level (`v`) | `v` → `volume_db`. `p` within about ±10% → `pitch_scale` (the length changes a little; in the web only the pitch changes). Further off (gnaw 0.6, Bellringer 0.62, Prior 0.68, Iris 0.74, ironshell 0.75, brat/acolyte 0.8, Greyfang 0.82) → record per monster type |
| Shared compressor over everything playing at once | baked per sound; put a compressor + hard limiter on Master so stacked hits don't clip |
| Sliders sit before the compressor in the web | Godot bus volumes sit after it: the same at default settings, slightly different on loud hits at other settings |
| Other players' sounds (×0.25, low-pass 900 when unplaced) | an Others bus with low-pass 900 |
| max / gap / cd / SFX_LIMIT 14 / loot cooldown and "loot after the death cry" | game logic in one SoundManager; `max_polyphony` covers `max`; the death length comes from `stream.get_length()` |
| Scenery timing (`every`, `burst`, nearest source on screen) | port ambPlan/ambFire with the spot data in sounds.json |

## Can't be recorded as they are (not in the pilot)
- **Spell wind-up hum (WIND_SFX):** it lasts as long as the cast bar, gets cut short when interrupted, and leans into the release.
  Since Dec 6 it's a flat, steady hum, so: record a seamless loop per school and pitch, then fade it with a tween.
- **Spell releases (rel_*, KIND_SFX):** each spell has its own pitch (0.75–1.68): record per spell id, not with pitch_scale. The release's 12 ms ease-in is baked.
- **Townsfolk mumbles:** one syllable played on a 7-note tune per voice: record each voice × 7 notes, or pitch_scale (the syllables are short).
- **Boar hooves:** 4 fixed pitches (HOOF_PITCH): 4 files.
- **The graveyard bell** books its toll `lead` s early so the tower swings first: schedule the animation, then the sound.
- **Beds and zone loops** (wind, creek, fire): off in the game (AMB_GAME). If they come back, they need long seamless loops
  (their level and filter drift at random forever) or a small noise generator.
- **Crunch:** off in the game; nothing to do.

## Coverage
Pilot: **33 sounds, 129 files** (32 × 4 takes + level_up × 1). Warrior hits and crits (blade, blunt, fist for Throw Stone),
hurt, level up, rat and beetle notice/attack/die, the loot sounds (blue, pink, key, orb, dust), coins, nope, and the crossroads
scenery (songbird spot, campfire crackle, creek, moths, crow caw + wings, songbird chirps A/B, frog, frog plop, owl, sparks).
The Warrior's Shield Bash, Cleave and Hamstring have no sound of their own: they play the hit of the weapon in your hand.
Bandage, Taunt and Stance are silent. Buttons are silent by the owner's rule, so "UI" here means `nope` and `coins`.

Left: the other 49 SOUNDS (other monster families, bosses, spell releases, talk), 72 other AMB_SOUNDS, 11 KIND_SFX, 6 WIND_SFX
loops, and the per-type and per-spell pitched recordings listed above.

## Check (Dec 20, --check)
Each sound played 3 times through the game's real `sfx()` on a live AudioContext (captured at the speaker), against the takes:
| sound | takes peak / RMS (dB) | live peak / RMS (dB) |
| --- | --- | --- |
| hit_blade | -1.6 to -2.5 / -17.4 to -18.5 | -1.7 to -5.5 / -17.4 to -19.8 |
| notice_rat | -9.9 to -10.1 / -24.0 to -24.1 | -9.3 to -11.2 / -23.3 to -24.4 |
| level_up | -9.0 / -16.2 | -8.3 to -9.6 / -15.5 to -16.7 |

RMS matches within the ±0.9 dB level wobble. Peaks on the hit swing more because its noise is random.
(The first run was 1.5–10 dB too loud because the recorder had left out the slider and the recipe level; the check caught it.)
