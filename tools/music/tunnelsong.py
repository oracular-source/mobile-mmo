"""The rat tunnel's song, Deep lantern, in the Toy Box sound (MUS8, owner Dec 19 16:33 picked C of the three 1-minute samples, cross3.py uc).
Built like the graveyard, crossroads and town (tools/music/full.py), with its own notes (no tune shared with another area, owner Dec 19 01:43):
- C minor, 104 bpm: a lantern walk down under the crossroads, a step darker than the road but not the graveyard's dread;
- played plain and low like the crossroads and town (no turns on long notes, running notes and the glass an octave down);
- the middle tune goes to F minor, low on the glass; the new-key stretch to F minor turns home on G; breakdown 1 leans on G (the fifth);
- the crossroads' shorter shape (no bells, no livelier pass, no second solo, two repeats out).
  python3 tools/music/tunnelsong.py        -> out/music/bank/tunnel-full.mp3 (draft, -29 LUFS)
  python3 tools/music/tunnelsong.py game   -> audio/tunnel.mp3 (the game's level)
"""
import os, sys, subprocess
sys.path.insert(0, os.path.dirname(__file__))
import full, bank
from bank import bars, save, OUT

S = dict( # Deep lantern (cross3.py take uc), full length
    spb=60 / 104,
    I=bars('C3 G3 C4 Eb4 | Ab2 Eb3 Ab3 C4 | F2 C3 F3 Ab3 | G2 D3 G3 B3'),
    GT='G4:1 C5:1 Eb5:1 | D5:2 C5:1 | Bb4:1 C5:1 D5:1 | G4:3 | Ab4:1 C5:1 F5:1 | Eb5:1.5 D5:.5 C5:1 | D5:1 B4:1 G4:1 | C5:2.5 r:.5',
    A=bars('C3 G3 C4 Eb4 | G2 D3 G3 B3 | Bb2 F3 Bb3 D4 | C3 G3 C4 Eb4 | F2 C3 F3 Ab3 | C3 G3 C4 Eb4 | G2 D3 G3 B3 | C3 G3 C4 Eb4'),
    GT2='Eb5:1 F5:1 G5:1 | Ab5:2 G5:1 | F5:1 Eb5:1 D5:1 | Eb5:3 | C5:1 D5:1 Eb5:1 | F5:1.5 Eb5:.5 D5:1 | G5:1 D5:1 B4:1 | C5:2.5 r:.5',
    A2=bars('C3 G3 C4 Eb4 | F2 C3 F3 Ab3 | Bb2 F3 Bb3 D4 | Eb3 Bb3 Eb4 G4 | Ab2 Eb3 Ab3 C4 | Bb2 F3 Bb3 D4 | G2 D3 G3 B3 | C3 G3 C4 Eb4'),
    # the middle tune: F minor, low on the glass, its own notes; every long note held by its chord
    GC='F5:1 Eb5:1 C5:1 | Db5:2 C5:1 | Bb4:1 C5:1 Db5:1 | C5:3 | Ab4:1 C5:1 F5:1 | G5:1.5 F5:.5 E5:1 | F5:1 C5:1 Ab4:1 | F4:2 r:1',
    C=bars('F2 C3 F3 Ab3 | Db3 Ab3 Db4 F4 | Bb2 F3 Bb3 Db4 | C3 G3 C4 E4 | F2 C3 F3 Ab3 | C3 G3 C4 E4 | F2 C3 F3 Ab3 | F2 C3 F3 Ab3'),
    SOLO='C5:1 Eb5:1 G5:1 | B4:1 D5:1 G5:1 | Bb4:1 D5:1 F5:1 | Eb5:1 C5:1 G4:1 | Ab4:1 C5:1 F5:1 | G5:1 Eb5:1 C5:1 | D5:1 F5:1 B4:1 | C5:2 G4:1',
    END='G4:1 Eb5:1 D5:1 | C5:2 Bb4:1 | F4:1 B4:1 D5:1 | C5:3',
    ENDC=bars('C3 G3 C4 Eb4 | Ab2 Eb3 Ab3 C4 | G2 D3 G3 B3 | C3 G3 C4 Eb4'),
    BD2='G4:1 C5:1 Eb5:1 | D5:3 | Bb4:1 C5:1 D5:1 | r:3',
    KEY=5, TURN=bars('Ab2 Eb3 Ab3 C4 | G2 D3 G3 B3'), CHIME=60, LEADTONE=59, BK=-2, PULSE=(65.4, 49.0),
    ORN=False, ARPUP=12, HIGH=-12, # plain and low, like the crossroads and town
    SKIP={'9b', 'solo2', '14a', '12b', '13b'},
)
for k, v in S.items(): setattr(full, k, v)
full.bar = 3 * full.spb

if __name__ == '__main__':
    x = full.make('tunnel-full')
    if 'game' in sys.argv:
        A = os.path.join(os.path.dirname(__file__), '..', '..', 'audio'); save(x, f'{A}/tunnel.mp3', -20)
        subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', f'{A}/tunnel.mp3', '-b:a', '112k', f'{A}/tunnel-s.mp3'], check=True)
        os.replace(f'{A}/tunnel-s.mp3', f'{A}/tunnel.mp3')
    else: save(x, f'{OUT}/tunnel-full.mp3', bank.LUFS)
