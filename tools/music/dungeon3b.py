"""Dungeon 1, the three samples made ominous (MUS11 round 2; owner Dec 20 00:34: they "sound kind of sad", he wants Dungeon 1 more
ominous). The dungeon is the scariest Zone 1 place before the boss, so this goes clearly dark, unlike the chapel's light nudge; still
easy on the ears, a steady beat, no long drones, no heartbeat, no bell lead. Played on the dungeon's own band (tools/music/inst_dungeon.py).
What made them sad: plain minor, leading-tone resolutions home, tunes that sigh downward, lifts to the relative major. Now:
- the chord a half step above home (Phrygian) and diminished chords (the tritone) in place of the major lifts and the dominant;
- the bass creeps by half steps (home, up a half step, home, down a half step);
- tunes hover and climb toward the tension and stop on it, instead of falling back home; phrases end on the unresolved chord;
- each take keeps its groove and character, a touch slower.
  da2 Drowned nave: G, 78 bpm, half-time; A-flat over G, F-sharp and E diminished
  db2 Procession:   F-sharp, 92 bpm, walking beat; G over F-sharp, C diminished (the tritone) where the old C-sharp pulled home
  dc2 Creeping:     B, 100 bpm, steady low pulse; C over B, F diminished
  python3 tools/music/dungeon3b.py   -> out/music/bank/dungeon-dark-da.mp3, -db, -dc (-29 LUFS)
"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
import inst_dungeon # adds the dungeon instruments to bank.note
import full, cross3
from bank import OUT

cross3.TAKES.update({
    'da2': dict(name='dungeon-dark', beats=4, groove='half', bpm=78, chime=55, sharp=False, land='G4:4', pulse=(49.0, 51.9), birds=0, orn=False, low=True,
                T='G4:1 A4:1 Bb4:2 | Ab4:1 C5:1 Eb5:2 | D5:1 Bb4:1 G4:2 | A4:1 C5:1 Eb5:2 | D5:1 Eb5:1 F5:2 | Eb5:1 C5:1 Ab4:2 | Bb4:1 Db5:1 E5:2 | D5:3 r:1',
                T2='Bb4:1 C5:1 D5:2 | Eb5:1 D5:1 Ab4:2 | G4:1 Bb4:1 Db5:2 | C5:1 Eb5:1 F#5:2 | G5:1 F5:1 D5:2 | Eb5:1 Ab4:1 C5:2 | Db5:1 Bb4:1 G4:2 | A4:3 r:1',
                BR='D5:2 r:2 | Eb5:2 r:2 | D5:1 Db5:1 C5:2 | Bb4:2 A4:2',
                END='G4:1 A4:1 Bb4:2 | Ab4:1 C5:1 Eb5:2 | A4:2 C5:2 | G4:4',
                I='G2 D3 G3 Bb3 | Ab2 Eb3 Ab3 C4 | G2 D3 G3 Bb3 | F#2 C3 Eb3 A3',
                A='G2 D3 G3 Bb3 | Ab2 Eb3 Ab3 C4 | G2 D3 G3 Bb3 | F#2 C3 Eb3 A3 | Bb2 F3 Bb3 D4 | Ab2 Eb3 Ab3 C4 | E2 Bb2 Db3 G3 | G2 D3 G3 Bb3',
                A2='G2 D3 G3 Bb3 | Ab2 Eb3 Ab3 C4 | E2 Bb2 Db3 G3 | F#2 C3 Eb3 A3 | G2 D3 G3 Bb3 | Ab2 Eb3 Ab3 C4 | E2 Bb2 Db3 G3 | F#2 C3 Eb3 A3',
                B='G2 D3 G3 Bb3 | Ab2 Eb3 Ab3 C4 | G2 D3 G3 Bb3 | F#2 C3 Eb3 A3',
                ENDC='G2 D3 G3 Bb3 | Ab2 Eb3 Ab3 C4 | F#2 C3 Eb3 A3 | G2 D3 G3 Bb3'),
    'db2': dict(name='dungeon-dark', beats=4, groove='walk', bpm=92, chime=54, sharp=False, land='F#5:4', pulse=(46.2, 49.0), birds=0, orn=False, low=True,
                T='F#4:1 G4:1 A4:2 | B4:1 D5:1 G5:2 | F#5:1 C#5:1 A4:2 | A4:1 C5:1 Eb5:2 | D5:1 F#5:1 A5:2 | G5:1 D5:1 B4:2 | C5:1 Eb5:1 F#5:1 A5:1 | F#5:3 r:1',
                T2='A5:1 G5:1 F#5:2 | G5:1 B5:1 D5:2 | C#5:1 F#5:1 A5:2 | Eb5:1 F#5:1 C5:2 | B4:1 D5:1 G5:2 | A5:1 F#5:1 D5:2 | Eb5:1 C5:1 A4:2 | F#4:3 r:1',
                BR='C#5:2 r:2 | D5:2 r:2 | C#5:1 C5:1 A4:2 | G4:2 F#4:2',
                END='F#4:1 G4:1 A4:2 | B4:1 D5:1 G5:2 | Eb5:2 C5:2 | F#5:4',
                I='F#2 C#3 F#3 A3 | G2 D3 G3 B3 | F#2 C#3 F#3 A3 | C3 F#3 A3 Eb4',
                A='F#2 C#3 F#3 A3 | G2 D3 G3 B3 | F#2 C#3 F#3 A3 | C3 F#3 A3 Eb4 | D3 A3 D4 F#4 | G2 D3 G3 B3 | C3 F#3 A3 Eb4 | F#2 C#3 F#3 A3',
                A2='F#2 C#3 F#3 A3 | G2 D3 G3 B3 | F#2 C#3 F#3 A3 | C3 F#3 A3 Eb4 | G2 D3 G3 B3 | D3 A3 D4 F#4 | C3 F#3 A3 Eb4 | F#2 C#3 F#3 A3',
                B='F#2 C#3 F#3 A3 | G2 D3 G3 B3 | F#2 C#3 F#3 A3 | C3 F#3 A3 Eb4',
                ENDC='F#2 C#3 F#3 A3 | G2 D3 G3 B3 | C3 F#3 A3 Eb4 | F#2 C#3 F#3 A3'),
    'dc2': dict(name='dungeon-dark', beats=4, groove='drive', bpm=100, chime=59, sharp=False, land='B4:4', pulse=(61.7, 65.4), birds=0, orn=False, low=True,
                T='B4:.5 C5:.5 D5:1 C5:.5 B4:.5 F#4:1 | C5:.5 E5:.5 G5:1 E5:2 | D5:.5 F#5:.5 B5:1 F#5:.5 D5:.5 B4:1 | Ab4:1 B4:1 D5:1 F5:1 | G5:1 D5:.5 B4:.5 G4:2 | E5:1 G5:1 C6:2 | B5:.5 Ab5:.5 F5:1 D5:1 B4:1 | B4:3 r:1',
                T2='E5:1 G5:1 B5:2 | C6:1 G5:.5 E5:.5 C5:2 | D5:1 F#5:1 B5:2 | Ab5:1 F5:1 D5:2 | G5:1 D5:.5 B4:.5 G4:2 | C5:1 E5:1 G5:2 | F5:1 D5:1 B4:1 Ab4:1 | B4:3 r:1',
                BR='F#5:.5 D5:.5 B4:1 r:2 | G5:.5 E5:.5 C5:1 r:2 | F#5:.5 D5:.5 B4:1 r:2 | F5:.5 D5:.5 Ab4:2 r:1',
                END='B4:.5 C5:.5 D5:1 C5:.5 B4:.5 F#4:1 | C5:.5 E5:.5 G5:1 E5:2 | F5:1 D5:1 Ab4:2 | B4:4',
                I='B2 F#3 B3 D4 | C3 G3 C4 E4 | B2 F#3 B3 D4 | F2 B2 D3 Ab3',
                A='B2 F#3 B3 D4 | C3 G3 C4 E4 | B2 F#3 B3 D4 | F2 B2 D3 Ab3 | G2 D3 G3 B3 | C3 G3 C4 E4 | F2 B2 D3 Ab3 | B2 F#3 B3 D4',
                A2='E2 B2 E3 G3 | C3 G3 C4 E4 | B2 F#3 B3 D4 | F2 B2 D3 Ab3 | G2 D3 G3 B3 | C3 G3 C4 E4 | F2 B2 D3 Ab3 | B2 F#3 B3 D4',
                B='B2 F#3 B3 D4 | C3 G3 C4 E4 | B2 F#3 B3 D4 | F2 B2 D3 Ab3',
                ENDC='B2 F#3 B3 D4 | C3 G3 C4 E4 | F2 B2 D3 Ab3 | B2 F#3 B3 D4'),
})

if __name__ == '__main__':
    full.P.update(inst_dungeon.PAL) # the dungeon band, as inst_dungeon.takes() does
    for k in sys.argv[1:] or ('da2', 'db2', 'dc2'):
        cross3.take(k); os.replace(f'{OUT}/dungeon-dark-1min-{k}.mp3', f'{OUT}/dungeon-dark-{k[:2]}.mp3')
