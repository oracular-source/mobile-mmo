"""Dungeon 1's song, Drowned nave, with the dungeon's own instruments (MUS11; owner Dec 20 00:34: the samples "sound kind of sad",
make it ominous; 01:12 picked A, Drowned nave, "but a little bit faster": 84 bpm, was 78).
Same build as the other areas (tools/music/full.make), with its own notes, beat and band:
- G minor, four beats a bar in half-time (a low note on 1, the chord and the knock on 3), 84 bpm;
- ominous, not sad: the bass sinks a half step to A-flat and back, diminished chords (F# and E) where it used to lift, the tunes
  climb into the tension and stop there instead of sighing home (tools/music/dungeon3b.py, take da2);
- the band (tools/music/inst_dungeon.py): the music box keeps the tune; sunken keys on the chords and running notes, the low bow
  answering and singing the middle tune low, clay pot bass, rusty tap beat and high ticks;
- the middle tune goes to C minor, low on the low bow, leaning on D-flat (the half step above); the new-key stretch goes up a fourth
  and turns home through A-flat and the F# chord; breakdown 1 leans on D, the fifth (`BK` -7);
- Wolfwood's shorter 4-beat shape (`SKIP`).
  python3 tools/music/dungeonsong.py        -> out/music/bank/dungeon-full.mp3 (draft, -29 LUFS)
  python3 tools/music/dungeonsong.py game   -> audio/dungeon.mp3 (the game's level)
"""
import os, sys, subprocess
sys.path.insert(0, os.path.dirname(__file__))
import full, bank
import inst_dungeon # adds the four dungeon instruments to bank.note
from bank import bars, save, OUT

S = dict( # Drowned nave (dungeon3b.py take da2), full length, at 84
    BEATS=4, GROOVE='half', spb=60 / 84,
    I=bars('G2 D3 G3 Bb3 | Ab2 Eb3 Ab3 C4 | G2 D3 G3 Bb3 | F#2 C3 Eb3 A3'),
    GT='G4:1 A4:1 Bb4:2 | Ab4:1 C5:1 Eb5:2 | D5:1 Bb4:1 G4:2 | A4:1 C5:1 Eb5:2 | D5:1 Eb5:1 F5:2 | Eb5:1 C5:1 Ab4:2 | Bb4:1 Db5:1 E5:2 | D5:3 r:1',
    A=bars('G2 D3 G3 Bb3 | Ab2 Eb3 Ab3 C4 | G2 D3 G3 Bb3 | F#2 C3 Eb3 A3 | Bb2 F3 Bb3 D4 | Ab2 Eb3 Ab3 C4 | E2 Bb2 Db3 G3 | G2 D3 G3 Bb3'),
    GT2='Bb4:1 C5:1 D5:2 | Eb5:1 D5:1 Ab4:2 | G4:1 Bb4:1 Db5:2 | C5:1 Eb5:1 F#5:2 | G5:1 F5:1 D5:2 | Eb5:1 Ab4:1 C5:2 | Db5:1 Bb4:1 G4:2 | A4:3 r:1',
    A2=bars('G2 D3 G3 Bb3 | Ab2 Eb3 Ab3 C4 | E2 Bb2 Db3 G3 | F#2 C3 Eb3 A3 | G2 D3 G3 Bb3 | Ab2 Eb3 Ab3 C4 | E2 Bb2 Db3 G3 | F#2 C3 Eb3 A3'),
    # the middle tune: C minor, low on the low bow, leaning on D-flat; every long note held by its chord
    GC='C5:1 Eb5:1 G5:2 | F5:1 Db5:1 Ab4:2 | C5:1 Eb5:1 Ab5:1.5 G5:.5 | D5:2 B4:2 | Eb5:1 G5:1 C6:2 | Ab5:1 F5:.5 Db5:.5 Ab4:2 | D5:1 F5:1 Bb4:2 | G4:3 r:1',
    C=bars('C3 G3 C4 Eb4 | Db3 Ab3 Db4 F4 | Ab2 Eb3 Ab3 C4 | G2 D3 G3 B3 | C3 G3 C4 Eb4 | Db3 Ab3 Db4 F4 | Bb2 F3 Bb3 D4 | G2 D3 G3 Bb3'),
    SOLO='G4:1 Bb4:1 D5:1 Bb4:1 | Ab4:1 C5:1 Eb5:1 C5:1 | G4:1 D5:1 G5:1 D5:1 | F#4:1 A4:1 C5:1 Eb5:1 | Bb4:1 D5:1 F5:1 D5:1 | Ab4:1 C5:1 Eb5:1 C5:1 | E4:1 G4:1 Bb4:1 Db5:1 | D5:2 G4:2',
    END='G4:1 A4:1 Bb4:2 | Ab4:1 C5:1 Eb5:2 | A4:2 C5:2 | G4:4',
    ENDC=bars('G2 D3 G3 Bb3 | Ab2 Eb3 Ab3 C4 | F#2 C3 Eb3 A3 | G2 D3 G3 Bb3'),
    BD2='G4:1 Bb4:1 D5:2 | Eb5:4 | D5:1 Bb4:1 G4:2 | r:4',
    KEY=5, TURN=bars('Ab2 Eb3 Ab3 C4 | F#2 C3 Eb3 A3'), CHIME=55, LEADTONE=54, BK=-7, PULSE=(49.0, 51.9),
    ORN=False, ARPUP=12, HIGH=-12, # plain and low, like the other areas
    SKIP={'9b', 'solo2', '14a', '12b', '13b', '3', '6b', '7b', '11b', '13', '14c', '14b'},
)
S['GTCH'] = S['A'] # tune A over its own chords in the full-band parts (the Wolfwood fix)
for k, v in S.items(): setattr(full, k, v)
full.bar = full.BEATS * full.spb
full.P.clear(); full.P.update(inst_dungeon.PAL)
full.MID = inst_dungeon.PAL['home'] # the middle tune on the low bow (MID is read once when full.py loads)

if __name__ == '__main__':
    x = full.make('dungeon-full')
    if 'game' in sys.argv:
        A = os.path.join(os.path.dirname(__file__), '..', '..', 'audio'); save(x, f'{A}/dungeon.mp3', -20)
        subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', f'{A}/dungeon.mp3', '-b:a', '112k', f'{A}/dungeon-s.mp3'], check=True)
        os.replace(f'{A}/dungeon-s.mp3', f'{A}/dungeon.mp3')
    else: save(x, f'{OUT}/dungeon-full.mp3', bank.LUFS)
