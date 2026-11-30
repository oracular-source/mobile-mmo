# Sound design: what to steal, what to avoid

Research for the Sound chat's first card (Nov 29, 2026; four helper agents: OSRS, Diablo 2, sound fatigue on phones, simple-but-great games + multiplayer clutter). No game changes. Music has its own note later (`music.md`).

## The short version (direction OK'd by the owner, Nov 29; decisions below)
1. **One sound, one meaning, never changed (OSRS, Overwatch).** Players learn a sound in a few hours and react to it for years. Small random wobble (±3–5% pitch, ±10% volume) only on very frequent sounds, never enough to blur what it is.
2. **Small sounds often, big sounds rarely (sound hierarchy).** Frequent sounds (hits, taps, coins) are short (<0.15 s), soft and plain. Long, rich sounds are saved for rare moments: level up, rare drop, boss, death. The rarer the moment, the bigger the sound; the top drop sound should be one most players hear only a few times.
3. **No footsteps by default.** OSRS has none; steady ticks are the first thing players get sick of. Maybe later: a very soft step only on special ground (wood bridge, water), with an off switch.
4. **Sparse world, silence as a tool (OSRS area sounds, Minecraft).** No constant loops: occasional sounds from fixed spots (a drip, an owl, a bell) every 8–20 s, quieter in dungeons. Near-silence for a beat before a boss.
5. **Built for phone speakers.** Phones have almost no bass below ~250 Hz and the 2–5 kHz band sounds harsh, so each sound lives in 300 Hz–2 kHz; "weight" comes from a quick pitch drop, not deep bass. Many players play muted, so every sound also has a visual cue (it already does: numbers, flashes).
6. **Charm, not cheap.** Cheap = raw buzzy waves, clicks at start/stop, long tails. Charm = soft 2–10 ms fade in, quick curved fade out, a short pitch sweep (down for hits, up for good things), filtered noise, notes in a musical key.
7. **Loot by type, rarity on top (Diablo 2, Diablo 4).** Each item kind has its own ping (coins jingle, potion clink, gem ding). Rarity adds a short rising chime on top: plain → blue → pink, each longer and brighter. Pickup sounds different from drop.
8. **Every spell its own sound, in families (owner's wish).** School sets the base (fire: noise burst + thump; frost: glassy "tink"; holy: bell chord; shadow: low falling hum; nature: plucky sweep); each spell gets its own pitch or 2–3 note shape. All tuned to one musical key (Peggle), so several casters sound like a chord, not a clash.
9. **Other players never become mush (FFXIV, Overwatch).** Your own spells play wind-up + release at full volume; your group hears only the short release (~0.3 s) at ~60%; strangers ~25% and muffled, or nothing, and only when close. Caps: at most 2 copies of one sound at once, ~12–16 sounds total; the farthest/quietest is dropped first. Settings get Self / Group / Others sliders later.
10. ~~**Combos climb (Peggle, Balatro).**~~ Tried in v0.256–v0.264 and **dropped (owner, Nov 29: no climbing hits).**
11. **Short "can't do that" sound, with a cooldown.** Repeated error barks are the classic annoyance (Diablo 4 added an option: off / beep / voice). One soft blip, at most every couple of seconds.

## How the games did it
- **Old School RuneScape.** Nearly every effect comes from a built-in synth: up to 10 tones, each with pitch and volume envelopes, wobble, a filter and a little echo, stored as recipes. That maps almost 1:1 onto the browser's Web Audio, which is what we'll use. Level-up and quest jingles are tiny tunes that briefly replace the music, graded by how big the moment is (normal level, unlock level, 99). Three volume sliders (music, effects, area sounds). Area sounds come from scenery spots, not loops. No footsteps. Players defend even an "ugly" sound (the Nail Beast screech vote, 2024): character beats polish.
- **Diablo 2.** Drop sounds by item type (ring ting, gem ding made by tapping wine glasses, quiet rune "pebble" click that still makes players run to it). A sound doesn't need to be loud to be exciting, just distinct. Matt Uelmen: skills are heard constantly, so an annoying one "can kill the game experience." Diablo 4 later added caps on copies of one sound and an importance system so key sounds cut through; its rarest drop sound is fans' favourite because almost nobody hears it.
- **Simple-but-great games.** Peggle (each hit the next note of a scale), Balatro (pitch climbs as score builds, a new tone for a new kind of event), Undertale and Animal Crossing (identity from a short blip per character), Overwatch (cut variations on purpose so sounds become reflexes), Minecraft (silence makes sounds matter), Rain World (a danger layer that swells as threats close in), Vampire Survivors (tiny bright blips, repeats capped so hundreds of hits become texture).
- **Multiplayer clutter.** FFXIV: separate volume for self, party, others. Overwatch: boosts the biggest threats and dims the rest. Guild Wars 2 raid guides: turn off other players' cosmetic sounds first. Wwise/Unreal: caps per sound, priority, distance.

## Rules for building (for the engine)
- One small sound manager (`js/audio.js`), starts on the first tap (phones require it), never pauses the game, sim unchanged.
- Sounds are recipes in `js/data/` (numbers only): waveform, pitch start/end, length, fade, filter, noise amount, wobble.
- Per sound: max copies at once (2–4) and a minimum gap (30–60 ms); extras are dropped, never queued.
- Big moments duck everything else ~30–50% for under a second.
- Settings → Sound: master/effects volume and mute first; music, ambience, and Self/Group/Others sliders as those arrive.
- Test on a real phone speaker.

## Owner decisions (Nov 29)
- **Made in code (take B), not recorded packs.** Kenney CC0 recordings were compared (take A) and passed on; they stay as a backup for gaps.
- **Footsteps: parked.** **Strangers' spells and hits: faint when close** (level in v0.256 was right). **No climbing hits.** **Button taps silent.**
- **Hits approved (v0.266):** blade = smooth slice; blunt = wooden knock with a small thump; fist = dry slap; crits = the same sound bigger, landing twice (blunt crit with a faint shimmering ring; big rings and chamber-like echo were too much). Getting hit = low muffled thud; can't-do-that = wooden tok-tok.
- **Way of working:** small chunk → showcase with play buttons → owner notes in plain words → tune → next. Build new sounds off the approved ones.

## Sources
- OSRS: https://oldschool.runescape.wiki/w/Audio , https://oldschool.runescape.wiki/w/%228-bit%22 , https://oldschool.runescape.wiki/w/Level_up_jingles , https://pcgamer.com/games/mmo/old-school-runescape-developers-left-mystified-as-players-whipped-up-into-a-religious-fervour-demand-that-gaming-s-loudest-mole-rat-get-even-louder
- Diablo: https://gamedeveloper.com/audio/audio-content-for-i-diablo-i-and-i-diablo-2-i-tools-teams-and-products , https://gamebanshee.com/3wr6d , https://news.blizzard.com/en-us/article/23731236/diablo-iv-quarterly-updateoctober-2021 , https://gamesradar.com/psa-diablo-4-lets-you-disable-your-characters-annoying-out-of-mana-bark
- Fatigue and phones: https://www.gamedeveloper.com/audio/the-power-of-pitch-shifting , https://dev.epicgames.com/documentation/unreal-engine/sound-concurrency-reference-guide , https://simonschreibt.itch.io/cozy-space-survivors/devlog/634575/update-61-sound-regulation-loot-magnet , https://www.gamedeveloper.com/audio/footsteps-informal-game-sound-study , https://audiokinetic.com/en/blog/loudness-and-frequency-response-on-popular-smart-phones , https://bugnet.io/blog/the-case-for-silence-in-game-audio , https://github.com/KilledByAPixel/ZzFX
- Simple games and multiplayer: https://blog.audiokinetic.com/en/peggle-blast-peg-hits-and-the-music-system , https://www.audiokinetic.com/en/blog/overwatch-game-audio-using-wwise-part-2/ , https://pcgamer.com/how-overwatch-uses-sound-to-pinpoint-threats-you-cant-see , https://ffxiv.consolegameswiki.com/wiki/Configuration_text_commands , https://snowcrows.com/guides/new-player-guides/instanced-content-suggested-settings

## Checking that sounds differ (v0.266, owner: "make sure everything sounds different")
Claude can't listen, so each sound is rendered offline (`/tmp`-style script: OfflineAudioContext in a headless browser, see the v0.266 changelog) and measured: spectral centre, share of energy below 300 Hz / 300 Hz–1 kHz / 1–3 kHz / above 3 kHz, length to -40 dB, number of hits. Pairs that measure close get reworked; a crit measuring close to its own hit is fine (it should be the same sound, heavier).
- Found in v0.265: blunt hit, blunt crit and getting hit all had 90%+ of their energy below 300 Hz, so they were alike and **phone speakers barely play them** (little below ~250 Hz). Fix: blunt sounds now carried by the wooden knock (centre ~550–650 Hz) with only a small low thump; getting hit stays the low, muffled one (centre ~290 Hz) with a clearer breathy "oof".
- Rule for every new sound: run the check, keep each sound's centre and band shape apart from its neighbours, and keep real energy above 300 Hz.
- **Tool (v0.268):** `python3 tools/sound_measure.py [names]` renders every sound offline and prints loudness, centre, band shares, length and the closest other sound.
- **Monsters (v0.268):** one voice per family, bigger members play it lower (`MOB_SFX` pitch); rats live high (centre ~2.4 kHz, all 1–3 kHz), wolves low and rough (growl centre ~470 Hz, a fast level flutter on a buzzy tone; death whimper ~950 Hz so it doesn't match the rat squeal), skeletons in between as dry clicks (rattle ~1.9 kHz, collapse ~1.1 kHz). Notice sounds sit ~4 dB above the hits (an alert), deaths about level with them.
- **Click-built sounds vary per play (v0.268):** sounds made of tiny noise strikes (skeleton rattle, can't-do-that, fist) land 3–8 dB apart from one play to the next, because each strike is a random bit of noise. That's natural variety; measure them 3 times and use the middle. The tool also prints `peak` (loudest 50 ms), fairer for sounds that swell in.
- **Warning ding (drafts v0.268):** kept around -37 dB (peak about -32), between the hits and the can't-do-that, all in 1–3 kHz so it cuts through on a phone without being harsh.
- Levels: hits evened to about the same loudness (RMS over the first 0.25 s), crits about 2x, "can't do that" and getting hit near the hits.
