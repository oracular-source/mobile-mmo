# Recorded sounds for Godot

The web game makes every sound effect and scenery sound live in code (js/audio.js playing the recipes in
js/data/sounds.js and js/data/ambience.js). For Godot we **record** each recipe into a few fixed takes and pick one at
random each play (GODOT2 Q8). Music is already mp3 files in `audio/`; nothing to record there.

## Re-run
```
python3 tools/godot_record_sounds.py                     # records the set into this folder + sounds.json + board.json
python3 tools/godot_record_sounds.py --board             # only board.json, the numbers the game reads (a second)
python3 tools/godot_record_sounds.py --check             # also plays 3 sounds live and compares their levels
python3 tools/godot_record_sounds.py --list /tmp/x.txt   # also writes a listening list (path + one line per file)
```
It needs Playwright and Chrome (the same setup as tools/check.py). It loads the game's real sound code in headless Chrome
and renders with an OfflineAudioContext (sample-exact, faster than real time). When a recipe changes, run it again. The
set of sounds is the `PILOT` list at the top of the tool.

## What's in a file
- **Format:** 16-bit mono WAV, 44.1 kHz. That's the left speaker of the game's stereo mix with the sound straight in front of you.
  WAV, not Ogg: Godot (4.3 and up) imports WAV as **QOA** (Import tab → Compress: QOA; check it's set), which is about 1/5 the size, costs almost nothing to decode and starts
  sample-exact (Ogg has to be decoded while it plays and can start a little late, which suits music better than short hits). All of it is 22.2 MB as WAV, 4.7 MB after import (QOA is 3.2 bits per sample).
- **Loudness is the game's at default settings, not normalised:** the recipe level × the call's level (MOB_CRY for cries) × the
  mix (`SOUND_MIX` in js/data/music.js, every slider at its default; today's is SNDMIX1, Dec 20) → the compressor → the
  Master boost (SFX_MASTER 2.4) → the limiter. In Godot, a slider at its default is 0 dB. **When SOUND_MIX changes, record again.**
- **Baked in:** the recipe's pitch wobble (`jit`) or the scenery pitch roll, spread evenly over its range across the takes;
  the random noise; the room echo.
- **Takes:** 4 when the recipe rolls dice (a pitch wobble, or noise read from a random spot), 1 when nothing in it is random.
  Only `level_up` is fixed (1 take). The room echo's random tail doesn't count as dice: it's too small to hear.
- **Not baked (Godot does it per play, sounds.json says how):** see the next section.

## sounds.json
Per sound: `files`, `variants`, `takes` (peak, loudest-50 ms RMS, pitch, length of each), `kind` (sfx = your sounds, mob =
monster voices, amb = scenery spots, crit = critter sounds), `recipe`, `one_shot`/`loop` (all one-shot),
`base_volume` (the recipe's vol), `baked_level` (everything multiplied in), and `play`: `slider`, `vol_wobble`, `vol_roll`,
`reach` (range/ref/roll in tiles), `tier` (AMB_TIER), `limits` (max at once, gap, cd), the spot's timing (`every`, `burst`)
or the critter's (`max`, `win`, the sounds it plays together). `game` holds the shared tables: MOB_SFX (pitch and
level per monster), AMB_REACH, AMB_DIST, AMB_FAR, HURT_UNDER, OTHERS, SFX_LIMIT, loot timing.

## board.json
The small file the game reads: per sound its files, limits, reach and what the web's treble cut costs it in loudness with
distance; per monster type its voice; per area its song and its scenery spots with their places on the map. `godot/sound/`
does the rest (see its README).

## Can't be recorded as they are (not recorded yet)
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
**46 sounds, 181 files**, 7.6 MB as WAV, 1.6 MB in the build. Warrior hits and crits (blade, blunt, fist; Throw Stone counts as a
fist), hurt, level up; rats, beetles, and files of their own for the ones far from their family's pitch (big tunnel rat, Old
Gnawbone, Ironshell); Gnawbone's shriek; loot, coins, nope; crossroads and rat tunnel scenery; the creek splash.
Not played yet (0.5 MB in the build): coins, dust, and the critters Godot doesn't draw (moths, crow, songbirds, frog, owl, sparks).

## Check (Dec 20, new mix): Godot against the web game
Each sound played live by the web game and by `SoundVoices` at the same distance, loudest 50 ms, average of 4 to 6 plays:
all 22 within 1.8 dB, most within 0.8 (`sound_check.tscn -- --measure FILE` writes Godot's half); left/right within 0.5 dB;
music within 0.2 dB.
