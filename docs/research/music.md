# Music

## The brief for the next pass (owner, Dec 16 evening). Read this first; it wins over anything older below.
**In one line:** old instruments, modern production. A twist on medieval fantasy, not generic D&D music, and never synths that fight the pixel look ("I want this to fit the way the game looks and feels too"). Someone hearing ten seconds should raise an eyebrow and feel "there's something there".
- **Blend:** it should feel like one song. No instrument standing out in front; the plucked strings "a bit much", the flute "overbearing".
- **Shape:** long songs, a simple tune, not many instruments, but always something moving (RuneScape). No long stretch of one thing: the choir verses were too singular for too long, piercing, droning, tiring.
- **How much you notice it:** town and the open areas sit in the background (missed when gone); scary areas and dungeons make you notice as you enter. No change when a normal fight starts. Bosses get their own music and that's where it goes crazy, matched to the fight; Malrec ominous rather than wild. Some distortion is fine to try. Test real grooves against plain pulses.
- **Area by area:** graveyard and crypt = his favourite (the choir and the heartbeat, "made it feel alive"; add more under the choir; maybe save the heartbeat for somewhere scarier). Rat tunnel: liked the callback to the crossroads. Chapel: fits really well, but the organ is too much. Wolfwood: likes the idea and the story, but it gets annoying. Dungeon 1: Old Bells doesn't fit, needs a new piece.
- **His ears:** mood first, big on rhythm. Radiohead (Kid A, Amnesiac, A Moon Shaped Pool), Pink Floyd, Death Grips, Grateful Dead, King Gizzard, Bladee, SVDDEN DEATH and riddim, Frost Children, Charli XCX. RuneScape: the login theme, Lumbridge, Sea Shanty 2. Turns off country, generic pop, generic dubstep. Borrow how they produce, never their tunes.
- **He wants to hear weirdness at 0, 5 and 10** before deciding how far to go, area by area.
- **His answers (Dec 16 18:52):**
  - **Heartbeat: saved for Malrec.** No other piece uses it; find another pulse.
  - **The choir is fine as an instrument** (it doesn't read as a voice to him). Warped whispers are OK to try at the weird end.
  - **The four shared notes: yes, but never a 1-to-1 copy.** Play with them differently each time.
  - **Blend everything:** no pluck or flute out front, no long droning choir part.
  - **Explain the music theory in plain words** under each piece; he wants to understand what's going on.
- **His verdict on 0, 5, 10 (Dec 16 19:26): "I like the 0 by far"; land at "2 or 3".** 5 and 10 are too crazy; the 10 "sounds like 2 songs playing at once". So: 0 is the base for every area, weirdness bends the one song (bass, slight tape drift, backwards swells), never a second tune or a pulse against the beat. **Round 2, waiting for his pick:** 2 (plain first, bass walks down the second time) and 3 (bass walks all through, four notes backwards, one faint whisper), both end at home.
- **His pick (Dec 17 18:32): weirdness 2 is the base for the graveyard, build from there.** 3 was close: he liked its "more drowned out, spookier" sound, not added noises. **Cut:** the sounds in the middle (the whisper and backwards swells around 0:40). **The better word isn't "weird" but drowned/deeper:** darker tone, more distance and echo, the tape drift, the bass sinking. That's a separate dial to try later; 3 is not decided for the crypt or Dungeon 1, only the direction is liked.
- **MUS2, the pilot (Dec 16, on the Sound showcase, not in the game, answered):** `tools/music/weird.py` plays the graveyard's tune three ways at about 90 seconds, same tune, speed and order of parts. Each layer is set to a measured level, so the tune is always shared by two or three instruments within about 3 dB, and the choir never goes 5 seconds without a gap.
  - **0:** plain band; pulse every 3 half-beats (fits the bar); four notes fall, then climb back.
  - **5:** worn tape, backwards swells, the bass walks down under the same tune, never lands home; pulse every 4 half-beats; four notes backwards, one per bar.
  - **10:** only two bass notes a half step apart, a shadow tune a quarter tone flat, a 5-against-6 drum groove, distorted choir and bass, whispers with no words, record catches, a tape stop; four notes shuffled.


**Mood (owner, Dec 15):** "Final Fantasy mixed with OSRS": beautiful, but also mysterious and dark; the town should feel homey. Earlier (Nov 29): soft RuneScape melodies and long dynamic loops meet Diablo 2, EverQuest's is too overbearing, start small and build on a core, all made by us.

**How it plays:** one place at a time, starting with town. A piece plays once, then a quiet gap, then again (owner OK'd gaps, Dec 15: constant background sound gets annoying). Music sits under the sounds and gets its own slider.

**In the game (v0.627, second pass, owner Dec 16 17:17: "they all hold kind of the same vibe ... keep this overarching idea, but make it better", longer, each closer to its area):**

| Area | Piece | What makes it that place |
| --- | --- | --- |
| Town 1 | Lantern Light | Warmest: harp, lute, flute; a fireside middle with two lutes and a hand drum; ends on a major chord |
| Crossroads | Hearth After Dark | A walker's song; a flute answering from far down the road |
| Rat tunnel | Under the Road | Plucked strings sneaking, drips, quick runs like rat feet; the crossroads' tune drifting down from above |
| Graveyard, crypt | The Well | Slowest bass, tolling bell, heartbeat drum, the choir sings a verse; no warm part at all |
| Wolfwood | The Hollow Pines | Low wooden flute, rolling lute, wood knocks, dry leaves, birds; twice it goes quiet and something howls |
| Ruined Chapel | Lantern in the Fog | The town's tune over slipping chords, then as a hymn on an old organ |
| Dungeon 1 | Old Bells | Deep bells, music box, the cult chanting to a slow march |

**Owner, Dec 19 01:43: areas share no notes** (the same tune and the town's four notes, heard over and over, got repetitive). The family is the Toy Box sound, the beat and the production; every area writes its own tunes, and the "four falling notes" thread below is dropped.

**Family rules (every new piece follows them):** the same band; the far-off choir; a bass that creeps by half steps somewhere; the music box; one unexpected dark chord; and the **thread**, four falling notes from the start of the town's tune (E, D, C, A) that turn up at least once. Areas differ by their lead instrument, their rhythm and one sound of the place itself. Pieces run 2½ to 4 minutes: the tune comes round on a new instrument each time, with one or two new sections, not more notes.

**How a piece is written:** `tools/music/zone1.py`, a list of sections (chords, how they're plucked, who sings the tune, what's held underneath). The held voices step aside by themselves when the tune leans on a half step. `tools/music/film_areas.py` films a stroll in each area for the showcase. Level: about 7 dB under a sword hit at the sliders' 70. While it's being tested, players are asked once if they want it.

**How it's made:** `tools/music/band.py` holds the instruments (lute, harp, dulcimer, recorder, bowed strings, string and choir chords, music box, hand drum), all worked out in code; `tools/music/town.py` holds the tunes and saves finished audio files; `tools/music/film_town.py` puts a take over real town footage for the showcase. The game will play a finished file, so a phone does no extra work. Claude can't hear: each render prints its levels, length and clashing notes, and tuning was measured (within 4 cents).

**What we take from the classics (technique only, every tune is our own):**
- OSRS: a small set of plain instruments, a simple tune in question-and-answer phrases that comes round again on a new instrument, and the softer "minor five" chord that gives its folk colour. Its tracks run 3 to 4 minutes.
- Diablo's town: plucked strings with open, unresolved chords and low held notes. Its composer held back a tenser piece from Diablo 2's town because shopping music should feel dreamy and loose.
- Final Fantasy: running harp under a singing tune, a bass that steps down while the tune holds, one unexpected dark chord, then a warm landing.

**Dark and eerie, how (owner, Dec 15 20:38: A and B's tunes and speed are fantastic, but with the chords and tone of the start of Old Bells):** keep the tune and tempo, change what's under it. A bass that creeps by half steps, home chord minor, a far-off choir and low strings held all through, a music box answering the tune, longer echo, and no warm last chord.

**Town round 2 (`tools/music/town2.py`):** D Hearth After Dark (A's tune), E Lantern in the Fog (B's tune), F The Well (the risk: two unrelated minor chords, dulcimer, heartbeat drum).

**Town round 1 (v0.581):** A Hearth (lute and recorder in three, homiest, 1:16). B Lantern Light (harp; tune on lute, then flute, then strings; minor with a warm last chord, 1:42). C Old Bells (music box, choir and a bass creeping down, with a homey lute middle, 1:34).

Sources: oldschool.runescape.wiki/w/Audio, the Scape Cave analysis (digitalspace.bradfordcollege.ac.uk), devforum.roblox.com/t/608253, classic.battle.net/diablo2exp/mp3/000719.shtml (composer's notes), kenleykristofferson.com (Tristram analysis).

## MUS5 research: songs that don't get old (Dec 18, owner: "it feels kinda samey ... it'll get annoying quickly")
His notes (19:42, 19:45): our songs are one tune looped by the same band, so they wear thin; wants RuneScape-style breakdowns that make songs longer (4 to 6 min) without veering off course; not chiptune (fits fast games, not this methodical one), not a RuneScape copy; the instruments sound "pulled from a package"; asked whether we could make our own MIDI-style sounds. Likes all of Lumbridge, Barbarianism, Al Kharid.
- **RuneScape's tracks are 3 to 4 minutes of real development, not short loops.** Classics: Harmony 3:39, Barbarianism 4:33, Al Kharid 3:20, Newbie Melody 3:44, Home Sweet Home 5:20 (Steam soundtrack list).
- **Harmony's shape (OSRS wiki analysis):** sparse harpsichord and kalimba intro, instruments join one by one with a counter-melody; the tune twice; a flute plays just the chords; the tune again with ornaments and a short trumpet solo; brass takes the tune while most others drop out; a sparse middle where almost everything stops but chimes, cello and timpani, holding one note in a new key (E minor); back home, flute restates the tune; trumpet solo ends it. Sparse → full → sparse → home, layers in and out.
- **Why it sounds like itself:** a fixed soundbank (one set of instruments, 22 kHz, same on every computer since March 2007), so the slightly lo-fi, specific instrument sounds are part of the identity. Fans who chase the style reuse that soundbank, which we won't.
- **Composers on repetition fatigue:** contrast inside the track (soft against tense), taking instruments away and bringing them back, a theme with variations in new contexts; aim for about 5 minutes before the loop comes round (Winifred Phillips, via Audient); Chrono Trigger's Secret of the Forest is intro, theme 1, theme 2, theme 1 again, bridge.
- **Plan, pilot first:** (1) our own soundbank: about 10 instruments we design once with character, made like a soundfont (a short single-cycle or short sampled-feel wave, looped, slightly lo-fi), not imitations of real instruments; a sample sheet first so he picks by ear. (2) one area rebuilt at 4 to 5 minutes from sections: sparse intro, tune, tune with counter-melody, second tune, a breakdown (two or three instruments holding a note, a new key), tune on a new instrument, short solo, home. Weirdness 2 still applies. Then the rest.
- **Pass 2 verdict (Dec 18 20:18):** "this sounds way better ... I like everything about this", but now "maybe too RuneScapey ... kind of just a worse version of RuneScape"; drafts too loud (from now on 3 dB quieter, -23 LUFS). Claude's read: keep the craft (shape, beat, fills, development), make the identity ours (instruments, groove, production: old instruments with modern production, his tastes lean production and mood). Proposed next bite: the same sketch as A our own palette, B modern production, C both.

- **Style locked (Dec 18 20:56): Toy Box** (music box, glass harmonica, muted pluck, soft knock) with C's modern production; he wants it easier on the ears, no high-pitched ringing. Softened take is `graveyard-toybox2`.
- **Approved base mix (Dec 18 21:41): Toy Box round 6** (`bank.py toy6`). Lessons from the rounds: notes must fade, never be cut (cut notes click); gain changes must glide (steps pop); reverb from soft noise only; short rings so plucks don't stack into a ring; the tune about level with the band, the chords just under it; pads move with the chords, never hold one note for long; keep the highs rolled off.

**The crypt, MUS12 (Dec 20):** its own song replaces the graveyard's made deeper. Its own band (`tools/music/inst_crypt.py`): bone marimba (dry hollow knock, running notes), tomb drum (deep thud plus a dull stone-room knock, the beat), gut bass (muted low pluck), hollow pipes (short breathy stopped pipes, chords; not an organ, never held). Three 1-minute samples (`tools/music/crypt3.py`), ominous from the start: the chord a half step above home, diminished chords where a plain song pulls home, tunes climbing into the tension: A Bone hall (D minor, 84, half-time), B Ossuary march (E minor, 96, walking), C Wingbeat (F minor, 106, drive). Waiting on his pick.
- **His picks (Dec 20 01:45-01:55):** C, Wingbeat, made slower (96), less playful, eerier, the ending notes fixed (draft 2, `crypt3.py cc2`); "build the song from this"; the four instruments good. **Live:** `tools/music/cryptsong.py game`, 4:18. Every Zone 1 area now has its own song.

**Boss fight music, MUS13 (Dec 20):** his note: fight music doesn't need to be long, a 1-2 minute loop. Pilot: three Skeleton King loops on the crypt band (`tools/music/boss3.py`, its own small loop renderer: whole bars, last bar leads back to bar 1, the reverb tail folded onto the start so the seam is clean): A Bone dance (F minor, 132), B Crowned dead (C minor, 120 half-time, softly distorted bass, a low horn), C Wings (F minor, 140, tritone turns, quiet bat flutters). Waiting on his pick and which bosses get one.
- **King picked (Dec 20 02:12):** C, Wings, "a bit too fast": 126 bpm (`boss3.py c2`), live as `audio/boss-king.mp3`; `BOSS_MUSIC` in js/data/music.js swaps it in while he's chasing someone. Only the King and Iris get fight music; named ones maybe a 15-20 s cue later (backlog STING1).

**Brother Iris, MUS14 (Dec 20 02:13: "actually scary ... fun to be dynamic"):** `tools/music/boss_iris.py`, three directions, each a part 1 loop and a part 2 (same bars, more layers, ~3 dB up) for half health and the finale: A The Eye (D minor, 84, heartbeat lub-dub, low choir in part 2), B Four Sleeves (E minor, 110, war drums, tritone riff), C Hollow Mass (G minor, 96, monk chant stabs, a lullaby gone wrong, the chant warping in part 2). His new instruments live in the script: heart, chant, chantw, swell, whisper.
- **Iris picked (Dec 20 12:41):** "for sure Hollow Mass", "loving how eerie part 2 is". Live: part 1 `audio/boss-iris.mp3` (-20 LUFS), part 2 `audio/boss-iris2.mp3` (-17.5); part 2 from his second arms (`malF(m).p2>=0`) through the flood finale, picking up at the same loop position. All Zone 1 music is in.
