# Music

**Mood (owner, Dec 15):** "Final Fantasy mixed with OSRS": beautiful, but also mysterious and dark; the town should feel homey. Earlier (Nov 29): soft RuneScape melodies and long dynamic loops meet Diablo 2, EverQuest's is too overbearing, start small and build on a core, all made by us.

**How it plays:** one place at a time, starting with town. A piece plays once, then a quiet gap, then again (owner OK'd gaps, Dec 15: constant background sound gets annoying). Music sits under the sounds and gets its own slider.

**In the game (v0.621, all placeholders to build from, owner Dec 15):** Town 1 = B Lantern Light (the warm round 1 version); crossroads and rat tunnel = D; graveyard and crypt = F; Wolfwood and chapel = E (the town's tune gone wrong, near Malrec's cult); Dungeon 1 = C Old Bells (the Bellringer's). Neighbours that belong together share a piece, so it carries on as you walk through. Where each plays and its gap: `js/data/music.js`; the player: `js/music.js`. Level: about 7 dB under a sword hit at the sliders' 70. While it's being tested, players are asked once if they want it.

**How it's made:** `tools/music/band.py` holds the instruments (lute, harp, dulcimer, recorder, bowed strings, string and choir chords, music box, hand drum), all worked out in code; `tools/music/town.py` holds the tunes and saves finished audio files; `tools/music/film_town.py` puts a take over real town footage for the showcase. The game will play a finished file, so a phone does no extra work. Claude can't hear: each render prints its levels, length and clashing notes, and tuning was measured (within 4 cents).

**What we take from the classics (technique only, every tune is our own):**
- OSRS: a small set of plain instruments, a simple tune in question-and-answer phrases that comes round again on a new instrument, and the softer "minor five" chord that gives its folk colour. Its tracks run 3 to 4 minutes.
- Diablo's town: plucked strings with open, unresolved chords and low held notes. Its composer held back a tenser piece from Diablo 2's town because shopping music should feel dreamy and loose.
- Final Fantasy: running harp under a singing tune, a bass that steps down while the tune holds, one unexpected dark chord, then a warm landing.

**Dark and eerie, how (owner, Dec 15 20:38: A and B's tunes and speed are fantastic, but with the chords and tone of the start of Old Bells):** keep the tune and tempo, change what's under it. A bass that creeps by half steps, home chord minor, a far-off choir and low strings held all through, a music box answering the tune, longer echo, and no warm last chord.

**Town round 2 (`tools/music/town2.py`):** D Hearth After Dark (A's tune), E Lantern in the Fog (B's tune), F The Well (the risk: two unrelated minor chords, dulcimer, heartbeat drum).

**Town round 1 (v0.581):** A Hearth (lute and recorder in three, homiest, 1:16). B Lantern Light (harp; tune on lute, then flute, then strings; minor with a warm last chord, 1:42). C Old Bells (music box, choir and a bass creeping down, with a homey lute middle, 1:34).

Sources: oldschool.runescape.wiki/w/Audio, the Scape Cave analysis (digitalspace.bradfordcollege.ac.uk), devforum.roblox.com/t/608253, classic.battle.net/diablo2exp/mp3/000719.shtml (composer's notes), kenleykristofferson.com (Tristram analysis).
