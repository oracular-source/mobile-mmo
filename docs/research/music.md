# Music

## The brief for the next pass (owner, Dec 16 evening). Read this first; it wins over anything older below.
**In one line:** old instruments, modern production. A twist on medieval fantasy, not generic D&D music, and never synths that fight the pixel look ("I want this to fit the way the game looks and feels too"). Someone hearing ten seconds should raise an eyebrow and feel "there's something there".
- **Blend:** it should feel like one song. No instrument standing out in front; the plucked strings "a bit much", the flute "overbearing".
- **Shape:** long songs, a simple tune, not many instruments, but always something moving (RuneScape). No long stretch of one thing: the choir verses were too singular for too long, piercing, droning, tiring.
- **How much you notice it:** town and the open areas sit in the background (missed when gone); scary areas and dungeons make you notice as you enter. No change when a normal fight starts. Bosses get their own music and that's where it goes crazy, matched to the fight; Malrec ominous rather than wild. Some distortion is fine to try. Test real grooves against plain pulses.
- **Area by area:** graveyard and crypt = his favourite (the choir and the heartbeat, "made it feel alive"; add more under the choir; maybe save the heartbeat for somewhere scarier). Rat tunnel: liked the callback to the crossroads. Chapel: fits really well, but the organ is too much. Wolfwood: likes the idea and the story, but it gets annoying. Dungeon 1: Old Bells doesn't fit, needs a new piece.
- **His ears:** mood first, big on rhythm. Radiohead (Kid A, Amnesiac, A Moon Shaped Pool), Pink Floyd, Death Grips, Grateful Dead, King Gizzard, Bladee, SVDDEN DEATH and riddim, Frost Children, Charli XCX. RuneScape: the login theme, Lumbridge, Sea Shanty 2. Turns off country, generic pop, generic dubstep. Borrow how they produce, never their tunes.
- **He wants to hear weirdness at 0, 5 and 10** before deciding how far to go, area by area.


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
