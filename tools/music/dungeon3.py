"""Dungeon 1, three 1-minute samples in the Toy Box sound (MUS11, owner Dec 19 23:18: chapel, Dungeon 1, then the crypt and the
Skeleton King before Iris). The monastery under the Ruined Chapel: the scariest place in Zone 1 before the boss, music you notice on
the way in, but still easy on the ears: a beat to nod to, no waltz, no long droning note, no heartbeat (saved for Iris), not bell-led
(Old Bells didn't fit). Each take its own notes and chords, nothing shared with another area; all played plain and low.
  da Drowned nave:  G minor, 82 bpm, half-time; sinking chords (E-flat, A-flat) like the flooded floor below
  db Procession:    F-sharp minor, 96 bpm, a walking beat; monks filing down the stairs, a dark G major turn
  dc Creeping:      B minor, 104 bpm, a steady low pulse; the C chord just above home keeps it uneasy
  python3 tools/music/dungeon3.py   -> out/music/bank/dungeon-1min-da.mp3, -db, -dc
"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
import cross3

cross3.TAKES.update({
    'da': dict(name='dungeon', beats=4, groove='half', bpm=82, chime=55, sharp=False, land='G4:4', pulse=(49.0, 73.4), birds=0, orn=False, low=True,
               T='G4:1 Bb4:1 D5:2 | Eb5:1 D5:.5 C5:.5 G4:2 | C5:1 Eb5:1 G5:1.5 F5:.5 | F#5:2 D5:2 | Bb4:1 D5:1 G5:2 | A5:1 G5:.5 F5:.5 C5:2 | Bb4:1 Eb5:1 G5:1 F5:1 | D5:3 r:1',
               T2='G5:1 Eb5:1 C5:2 | D5:1 Bb4:.5 A4:.5 G4:2 | Ab4:1 C5:1 Eb5:2 | G5:1 F5:.5 Eb5:.5 Bb4:2 | C5:1 Eb5:1 G5:1 Eb5:1 | F5:1 Eb5:.5 C5:.5 Ab4:2 | A4:1 D5:1 F#5:2 | G5:3 r:1',
               BR='D5:2 r:2 | Eb5:2 r:2 | D5:1 Bb4:1 G4:2 | Ab4:2 C5:2',
               END='G4:1 Bb4:1 D5:2 | Eb5:1 D5:.5 C5:.5 G4:2 | F#4:2 A4:2 | G4:4',
               I='G2 D3 G3 Bb3 | Eb3 Bb3 Eb4 G4 | C3 G3 C4 Eb4 | D3 A3 D4 F#4',
               A='G2 D3 G3 Bb3 | Eb3 Bb3 Eb4 G4 | C3 G3 C4 Eb4 | D3 A3 D4 F#4 | G2 D3 G3 Bb3 | F2 C3 F3 A3 | Eb3 Bb3 Eb4 G4 | D3 A3 D4 F#4',
               A2='C3 G3 C4 Eb4 | G2 D3 G3 Bb3 | Ab2 Eb3 Ab3 C4 | Eb3 Bb3 Eb4 G4 | C3 G3 C4 Eb4 | Ab2 Eb3 Ab3 C4 | D3 A3 D4 F#4 | G2 D3 G3 Bb3',
               B='G2 D3 G3 Bb3 | Ab2 Eb3 Ab3 C4 | G2 D3 G3 Bb3 | Ab2 Eb3 Ab3 C4',
               ENDC='G2 D3 G3 Bb3 | Eb3 Bb3 Eb4 G4 | D3 A3 D4 F#4 | G2 D3 G3 Bb3'),
    'db': dict(name='dungeon', beats=4, groove='walk', bpm=96, chime=54, sharp=False, land='F#5:4', pulse=(46.2, 69.3), birds=0, orn=False, low=True,
               T='F#4:1 A4:1 C#5:1 A4:1 | B4:1 D5:1 F#5:2 | F#5:1 E5:1 D5:1 A4:1 | G#4:1 C#5:1 F5:2 | A4:1 C#5:1 F#5:1.5 E5:.5 | D5:1 B4:1 G4:2 | F#4:1 B4:1 D5:1 F#5:1 | C#5:3 r:1',
               T2='A5:1 F#5:1 D5:2 | F#5:1 D5:.5 C#5:.5 B4:2 | C#5:1 F#5:1 A5:2 | G#5:1 F5:1 C#5:2 | B5:1 G5:1 D5:2 | A5:1 F#5:.5 E5:.5 D5:2 | C#5:1 F5:1 G#5:2 | F#5:3 r:1',
               BR='C#5:2 r:2 | D5:2 r:2 | C#5:1 A4:1 F#4:2 | G4:2 B4:2',
               END='F#4:1 A4:1 C#5:1 A4:1 | B4:1 D5:1 F#5:2 | F5:2 G#5:2 | F#5:4',
               I='F#2 C#3 F#3 A3 | D3 A3 D4 F#4 | B2 F#3 B3 D4 | C#3 G#3 C#4 F4',
               A='F#2 C#3 F#3 A3 | B2 F#3 B3 D4 | D3 A3 D4 F#4 | C#3 G#3 C#4 F4 | F#2 C#3 F#3 A3 | G2 D3 G3 B3 | B2 F#3 B3 D4 | C#3 G#3 C#4 F4',
               A2='D3 A3 D4 F#4 | B2 F#3 B3 D4 | F#2 C#3 F#3 A3 | C#3 G#3 C#4 F4 | G2 D3 G3 B3 | D3 A3 D4 F#4 | C#3 G#3 C#4 F4 | F#2 C#3 F#3 A3',
               B='F#2 C#3 F#3 A3 | G2 D3 G3 B3 | F#2 C#3 F#3 A3 | G2 D3 G3 B3',
               ENDC='F#2 C#3 F#3 A3 | B2 F#3 B3 D4 | C#3 G#3 C#4 F4 | F#2 C#3 F#3 A3'),
    'dc': dict(name='dungeon', beats=4, groove='drive', bpm=104, chime=59, sharp=False, land='B4:4', pulse=(61.7, 92.5), birds=0, orn=False, low=True,
               T='B4:.5 D5:.5 F#5:1 D5:.5 B4:.5 F#4:1 | G4:.5 C5:.5 E5:1 C5:2 | D5:.5 F#5:.5 B5:1 A5:.5 F#5:.5 D5:1 | C#5:2 E5:1 C#5:1 | B4:1 D5:.5 B4:.5 G4:2 | E5:1 G5:1 C5:2 | A#4:.5 C#5:.5 F#5:1 E5:1 C#5:1 | B4:3 r:1',
               T2='E5:1 G5:1 B5:2 | C6:1 B5:.5 G5:.5 E5:2 | D5:1 G5:1 B5:2 | A#5:1 F#5:1 C#5:2 | G5:1 E5:.5 D5:.5 B4:2 | C5:1 E5:1 G5:2 | F#5:1 E5:1 C#5:1 A#4:1 | B4:3 r:1',
               BR='F#5:.5 D5:.5 B4:1 r:2 | G5:.5 E5:.5 C5:1 r:2 | F#5:.5 D5:.5 B4:1 r:2 | E5:.5 C5:.5 G4:2 r:1',
               END='B4:.5 D5:.5 F#5:1 D5:.5 B4:.5 F#4:1 | G4:.5 C5:.5 E5:1 C5:2 | C#5:1 A#4:1 F#4:2 | B4:4',
               I='B2 F#3 B3 D4 | C3 G3 C4 E4 | B2 F#3 B3 D4 | A2 E3 A3 C#4',
               A='B2 F#3 B3 D4 | C3 G3 C4 E4 | B2 F#3 B3 D4 | A2 E3 A3 C#4 | G2 D3 G3 B3 | C3 G3 C4 E4 | F#2 C#3 F#3 A#3 | B2 F#3 B3 D4',
               A2='E2 B2 E3 G3 | C3 G3 C4 E4 | G2 D3 G3 B3 | F#2 C#3 F#3 A#3 | E2 B2 E3 G3 | C3 G3 C4 E4 | F#2 C#3 F#3 A#3 | B2 F#3 B3 D4',
               B='B2 F#3 B3 D4 | C3 G3 C4 E4 | B2 F#3 B3 D4 | C3 G3 C4 E4',
               ENDC='B2 F#3 B3 D4 | C3 G3 C4 E4 | F#2 C#3 F#3 A#3 | B2 F#3 B3 D4'),
})

if __name__ == '__main__':
    for k in sys.argv[1:] or ('da', 'db', 'dc'): cross3.take(k)
