"""The Ruined Chapel, three 1-minute samples in the Toy Box sound (MUS10, owner Dec 19 23:18: chapel next, then Dungeon 1).
No waltz (owner, Dec 19 22:28): four beats a bar, each take its own groove; its own notes and chords, nothing shared with another area.
Mood: a ruined chapel taken by an ash cult (candles, fog, a pond): sacred but wrong, a step darker than Wolfwood, not yet the
dungeon's dread. Church comes from chord colour (the "amen" turn, four to one), never a loud organ (his old note on Lantern in the Fog).
  ca Candle walk: G minor, 96 bpm, walking beat; Eb and C minor turning home the church way, one dark A-flat chord
  cb Ash hymn:    B minor, 108 bpm, steady low pulse; a stepwise, chant-like tune, a dark C chord in the second half
  cc Pond fog:    F-sharp minor, 80 bpm, half-time; slow and misty, the B minor "amen" turn, one dark G chord
  python3 tools/music/chapel3.py [ca cb cc]   -> out/music/bank/chapel-1min-ca.mp3, -cb, -cc
"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
import cross3

PLAIN = dict(name='chapel', beats=4, sharp=False, birds=0, orn=False, low=True)
cross3.TAKES.update({
    'ca': dict(PLAIN, groove='walk', bpm=96, chime=67, land='G4:4', pulse=(49.0, 73.4), # Candle walk
               T='G4:1 Bb4:1 D5:2 | Eb5:1 D5:1 Bb4:2 | D5:1 F5:1 Bb4:2 | C5:1 A4:1 F4:2 | Eb5:1 G5:1 C5:2 | Bb4:1 G4:1 Eb4:2 | C5:1 Eb5:1 G4:1 A4:1 | G4:3 r:1',
               T2='G5:1 F5:1 Eb5:2 | D5:1 F5:1 Bb5:2 | G5:1 Eb5:1 C5:2 | D5:2 Bb4:2 | C5:1 Eb5:1 Ab5:2 | G5:1 Eb5:1 Bb4:2 | C5:1 Eb5:1 G5:1 Eb5:1 | D5:3 r:1',
               BR='G5:2 r:2 | Eb5:2 r:2 | C5:1 Eb5:1 Ab4:2 | G4:2 Bb4:2',
               END='G4:1 Bb4:1 D5:2 | Eb5:1 D5:1 Bb4:2 | C5:1 Eb5:1 A4:2 | G4:4',
               I='G2 D3 G3 Bb3 | Eb3 Bb3 Eb4 G4 | C3 G3 C4 Eb4 | G2 D3 G3 Bb3',
               A='G2 D3 G3 Bb3 | Eb3 Bb3 Eb4 G4 | Bb2 F3 Bb3 D4 | F2 C3 F3 A3 | C3 G3 C4 Eb4 | Eb3 Bb3 Eb4 G4 | C3 G3 C4 Eb4 | G2 D3 G3 Bb3',
               A2='Eb3 Bb3 Eb4 G4 | Bb2 F3 Bb3 D4 | C3 G3 C4 Eb4 | G2 D3 G3 Bb3 | Ab2 Eb3 Ab3 C4 | Eb3 Bb3 Eb4 G4 | C3 G3 C4 Eb4 | G2 D3 G3 Bb3',
               B='Eb3 Bb3 Eb4 G4 | C3 G3 C4 Eb4 | Ab2 Eb3 Ab3 C4 | G2 D3 G3 Bb3',
               ENDC='G2 D3 G3 Bb3 | Eb3 Bb3 Eb4 G4 | C3 G3 C4 Eb4 | G2 D3 G3 Bb3'),
    'cb': dict(PLAIN, groove='drive', bpm=108, chime=71, land='B4:4', pulse=(61.7, 92.5), # Ash hymn
               T='B4:1 C#5:1 D5:2 | B4:1 A4:1 G4:2 | G4:1 A4:1 B4:2 | A#4:2 C#5:2 | D5:1 E5:1 F#5:2 | E5:1 C#5:1 A4:2 | B4:1 D5:1 G5:1 E5:1 | F#5:3 r:1',
               T2='G5:1 F#5:1 E5:2 | F#5:1 D5:1 B4:2 | D5:1 B4:1 G4:2 | A4:1 D5:1 F#5:2 | G5:1 E5:1 B4:2 | C5:1 E5:1 G5:2 | F#5:1 C#5:1 A#4:2 | B4:3 r:1',
               BR='F#5:1 r:1 D5:1 r:1 | G5:1 r:1 D5:1 r:1 | G5:1 E5:1 C5:2 | C#5:2 A#4:2',
               END='B4:1 C#5:1 D5:2 | B4:1 A4:1 G4:2 | A#4:2 C#5:2 | B4:4',
               I='B2 F#3 B3 D4 | G2 D3 G3 B3 | E3 B3 E4 G4 | F#2 C#3 F#3 A#3',
               A='B2 F#3 B3 D4 | G2 D3 G3 B3 | E3 B3 E4 G4 | F#2 C#3 F#3 A#3 | B2 F#3 B3 D4 | A2 E3 A3 C#4 | G2 D3 G3 B3 | F#2 C#3 F#3 A#3',
               A2='E3 B3 E4 G4 | B2 F#3 B3 D4 | G2 D3 G3 B3 | D3 A3 D4 F#4 | E3 B3 E4 G4 | C3 G3 C4 E4 | F#2 C#3 F#3 A#3 | B2 F#3 B3 D4',
               B='B2 F#3 B3 D4 | G2 D3 G3 B3 | C3 G3 C4 E4 | F#2 C#3 F#3 A#3',
               ENDC='B2 F#3 B3 D4 | G2 D3 G3 B3 | F#2 C#3 F#3 A#3 | B2 F#3 B3 D4'),
    'cc': dict(PLAIN, groove='half', bpm=80, chime=66, land='F#4:4', pulse=(46.2, 69.3), # Pond fog
               T='C#5:1 A4:1 F#4:2 | F#4:1 B4:1 D5:2 | C#5:1 E5:1 A5:2 | G#5:2 B4:2 | A4:1 D5:1 F#5:2 | F#5:1 D5:1 B4:2 | C#5:1 G#4:1 F4:1 G#4:1 | F#4:3 r:1',
               T2='F#5:1 E5:1 D5:2 | E5:1 C#5:1 A4:2 | B4:1 D5:1 F#5:2 | C#5:2 A4:2 | B4:1 D5:1 G5:2 | F#5:1 D5:1 B4:2 | G#4:1 C#5:1 F5:2 | F#5:3 r:1',
               BR='C#5:2 r:2 | D5:2 r:2 | F#5:1 D5:1 A4:2 | G#4:2 C#5:2',
               END='C#5:1 A4:1 F#4:2 | F#4:1 B4:1 D5:2 | C#5:2 G#4:2 | F#4:4',
               I='F#2 C#3 F#3 A3 | B2 F#3 B3 D4 | F#2 C#3 F#3 A3 | E2 B2 E3 G#3',
               A='F#2 C#3 F#3 A3 | B2 F#3 B3 D4 | A2 E3 A3 C#4 | E2 B2 E3 G#3 | D3 A3 D4 F#4 | B2 F#3 B3 D4 | C#3 G#3 C#4 F4 | F#2 C#3 F#3 A3',
               A2='D3 A3 D4 F#4 | A2 E3 A3 C#4 | B2 F#3 B3 D4 | F#2 C#3 F#3 A3 | G2 D3 G3 B3 | B2 F#3 B3 D4 | C#3 G#3 C#4 F4 | F#2 C#3 F#3 A3',
               B='F#2 C#3 F#3 A3 | B2 F#3 B3 D4 | D3 A3 D4 F#4 | C#3 G#3 C#4 F4',
               ENDC='F#2 C#3 F#3 A3 | B2 F#3 B3 D4 | C#3 G#3 C#4 F4 | F#2 C#3 F#3 A3'),
})

if __name__ == '__main__':
    for k in sys.argv[1:] or ('ca', 'cb', 'cc'): cross3.take(k)
