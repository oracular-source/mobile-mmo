# godot/sound: the sound layer (a layer-5 listener)

Hears `GameState.events`, reads the state, never changes the game; the rules don't know it exists. It plays recordings of the
web game's own sounds (`assets/sounds`) by the web game's own rules and numbers.

| File | Owns |
| --- | --- |
| `sound_board.gd` | `SoundBoard`, the one thing the screen talks to: which event makes which sound and when (bite on its picture, loot after the death cry), the sliders (`set_level`). |
| `sound_bosses.gd` | The boss fights: which event or picture makes which sound, and whose song plays (the King's, Brother Iris's two parts). |
| `sound_voices.gd` | Every sound and the fixed pool of players: random takes, the web's limits, distance, walls, left/right; gets files ready a little each frame. |
| `sound_ambience.gd` | Scenery: birds, campfire, creek, rats' claws, the far squeak; the splash when someone steps into the creek. |
| `sound_talk.gd` | The townsfolk's mumble: 4 to 7 syllables of the speaker's own voice per line, stopped by the next line or the talk closing; nothing for what they do. |
| `sound_music.gd` | Each area's song: fetched when needed, fades, quiet gaps, carries on if you're back within 2 minutes. |
| `web_audio.gd` | The browser's rules: nothing before the first touch, quiet while the tab is hidden or the phone locked. |

- **Numbers:** none here. `assets/sounds/board.json` holds them all, written by `python3 tools/godot_record_sounds.py`
  (`--board` alone when only a number or the map changed).
- **A new area:** add it to `AREAS` in that tool. **A new monster:** its voice comes from the web's `MOB_SFX`; add its family to `PILOT`.
- **Browser:** short sounds are handed to the browser ahead of time (Godot's "samples"), so they start at once and cost no
  mixing. That mode ignores bus effects, so the web's treble cut with distance is only its loss in loudness. Music is
  decoded by the game as it plays; `audio/driver/output_latency.web` in project.godot must be about 200, or it drops out
  whenever a frame takes longer than ~45 ms (it doesn't delay the short sounds).
- **Silent on purpose** (so is the web game): death, respawn, souls, sit, heal, taunt, stance, miss, footsteps, taps, the portcullis, gates, water rising and draining, chests (only their loot chimes).
- **Waiting for their pictures:** moths, frogs, crows, songbirds that take off, campfire sparks, falling drips and dirt.

Check: `godot --headless --path godot res://screen/tests/sound_check.tscn`
