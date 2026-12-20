"""Wolfwood's song, The hollow, the first full song with no waltz (MUS9; owner Dec 19 22:28: "getting sick of the waltz", the areas feel
samey with the same chords; 22:40 picked C of the three samples, cross3.py wc: "I like the hollow").
Same Toy Box sound and same build as the other areas (tools/music/full.make), with its own notes and its own beat:
- four beats a bar, half-time (full.GROOVE 'half': a low note on 1, the chord and the knock on 3), 88 bpm, lots of air;
- A minor leaning on the B-flat chord a half step above it (the dark, watchful colour), never the old "pull home" chord;
- the middle tune goes to D minor, low on the glass; the new-key stretch goes up a fourth and turns home through G and B-flat;
- breakdown 1 leans on E, the fifth (`BK` -5), the one place the old pull home shows up;
- a 4-beat bar is longer, so more sections are left out to keep it near 5 minutes (owner: songs 3-5 minutes).
  python3 tools/music/wolfsong.py        -> out/music/bank/wolfwood-full.mp3 (draft, -29 LUFS)
  python3 tools/music/wolfsong.py game   -> audio/wolfwood.mp3 (the game's level)
"""
import os, sys, subprocess
sys.path.insert(0, os.path.dirname(__file__))
import full, bank
from bank import bars, save, OUT

S = dict( # The hollow (cross3.py take wc), full length
    BEATS=4, GROOVE='half', spb=60 / 88,
    I=bars('A2 E3 A3 C4 | Bb2 F3 Bb3 D4 | A2 E3 A3 C4 | G2 D3 G3 B3'),
    GT='A4:1 C5:1 E5:2 | F5:1 D5:1 Bb4:2 | C5:1 E5:1 A5:1.5 G5:.5 | B4:2 D5:2 | C5:1 F5:1 A5:2 | Bb5:1 A5:.5 F5:.5 D5:2 | D5:1 B4:1 G4:1 A4:1 | A4:3 r:1',
    A=bars('A2 E3 A3 C4 | Bb2 F3 Bb3 D4 | A2 E3 A3 C4 | G2 D3 G3 B3 | F2 C3 F3 A3 | Bb2 F3 Bb3 D4 | G2 D3 G3 B3 | A2 E3 A3 C4'),
    GT2='A5:1 G5:.5 F5:.5 C5:2 | D5:1 G5:1 B5:2 | A5:1 E5:1 C5:2 | D5:1 F5:1 Bb5:2 | A5:1 F5:1 D5:2 | F5:1 D5:1 Bb4:2 | B4:1 D5:1 G5:1 F5:1 | E5:3 r:1',
    A2=bars('F2 C3 F3 A3 | G2 D3 G3 B3 | A2 E3 A3 C4 | Bb2 F3 Bb3 D4 | D3 A3 D4 F4 | Bb2 F3 Bb3 D4 | G2 D3 G3 B3 | A2 E3 A3 C4'),
    # the middle tune: D minor, low on the glass, its own notes; every long note held by its chord
    GC='A4:1 D5:1 F5:2 | D5:1 F5:1 Bb5:1.5 A5:.5 | G5:2 D5:2 | E5:1 C5:1 A4:2 | F5:1 E5:.5 D5:.5 A4:2 | Bb4:1 D5:1 F5:2 | E5:1 G5:1 C5:2 | A4:3 r:1',
    C=bars('D3 A3 D4 F4 | Bb2 F3 Bb3 D4 | G2 D3 G3 Bb3 | A2 E3 A3 C4 | D3 A3 D4 F4 | Bb2 F3 Bb3 D4 | C3 G3 C4 E4 | A2 E3 A3 C4'),
    SOLO='A4:1 C5:1 E5:1 C5:1 | Bb4:1 D5:1 F5:1 D5:1 | A4:1 E5:1 A5:1 E5:1 | G4:1 B4:1 D5:1 B4:1 | F4:1 A4:1 C5:1 F5:1 | D5:1 F5:1 Bb5:1 F5:1 | G5:1 D5:1 B4:1 G4:1 | A4:2 E5:2',
    END='A4:1 C5:1 E5:2 | F5:1 D5:1 Bb4:2 | B4:2 D5:2 | A4:4',
    ENDC=bars('A2 E3 A3 C4 | Bb2 F3 Bb3 D4 | G2 D3 G3 B3 | A2 E3 A3 C4'),
    BD2='A4:1 C5:1 E5:2 | D5:4 | E5:1 C5:1 A4:2 | r:4',
    KEY=5, TURN=bars('G2 D3 G3 B3 | Bb2 F3 Bb3 D4'), CHIME=69, LEADTONE=58, BK=-5, PULSE=(55.0, 58.3),
    ORN=False, ARPUP=12, HIGH=-12, # plain and low, like the other areas
    SKIP={'9b', 'solo2', '14a', '12b', '13b', '3', '6b', '7b', '11b', '13', '14c', '14b'},
)
S['GTCH'] = S['A'] # tune A over its own chords in the full-band parts (owner, Dec 19 22:55: 2:33 "sounds off")
for k, v in S.items(): setattr(full, k, v)
full.bar = full.BEATS * full.spb

if __name__ == '__main__':
    x = full.make('wolfwood-full')
    if 'game' in sys.argv:
        A = os.path.join(os.path.dirname(__file__), '..', '..', 'audio'); save(x, f'{A}/wolfwood.mp3', -20)
        subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', f'{A}/wolfwood.mp3', '-b:a', '112k', f'{A}/wolfwood-s.mp3'], check=True)
        os.replace(f'{A}/wolfwood-s.mp3', f'{A}/wolfwood.mp3')
    else: save(x, f'{OUT}/wolfwood-full.mp3', bank.LUFS)
