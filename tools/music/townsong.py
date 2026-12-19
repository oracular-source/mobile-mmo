"""Town 1's song, Lantern dusk, in the Toy Box sound (MUS7; owner Dec 19 02:32 picked A, Hearthside; 16:10 switched to C, Lantern dusk,
cross3.py tc: "I think that C sounds better"). Built like the graveyard and the crossroads (tools/music/full.py), with its own notes
(no tune shared with another area, owner Dec 19 01:43):
- F major with minor chords mixed in, 100 bpm: homey with a shadow, the lamps coming on (his Dec 15 mood: homey, something eerie going on);
- played plain and low like the crossroads (no turns on long notes, running notes and the glass an octave down: the "Disney" note);
- the middle tune drops to D minor, low on the glass (its own notes, not the crossroads' D-minor tune);
- the new-key stretch goes to B-flat and turns home on C; the first breakdown leans on C (the home key's fifth);
- same shorter shape as the crossroads (no bells, no livelier pass, no second solo, two repeats out).
The Hearthside full draft (A) is in git history (v0.762) and on the Sound showcase as mus7-town-full1.mp3.
  python3 tools/music/townsong.py        -> out/music/bank/town-full.mp3 (draft, -29 LUFS)
  python3 tools/music/townsong.py game   -> audio/town.mp3 (the game's level)
"""
import os, sys, subprocess
sys.path.insert(0, os.path.dirname(__file__))
import full, bank
from bank import bars, save, OUT

S = dict( # Lantern dusk (cross3.py take tc), full length
    spb=.6, # 100 bpm
    I=bars('F2 C3 A3 C4 | D3 A3 D4 F4 | Bb2 F3 D4 F4 | C3 G3 Bb3 E4'),
    GT='A4:1 C5:1 F5:1 | E5:2 C5:1 | D5:1 E5:1 F5:1 | C5:3 | D5:1 F5:1 Bb5:1 | A5:1.5 G5:.5 F5:1 | G5:1 E5:1 C5:1 | F5:2.5 r:.5',
    A=bars('F2 C3 A3 C4 | C3 G3 C4 E4 | D3 A3 D4 F4 | A2 E3 A3 C4 | Bb2 F3 D4 F4 | F2 C3 A3 C4 | C3 G3 C4 E4 | F2 C3 A3 C4'),
    GT2='C5:1 D5:1 F5:1 | A5:2 G5:1 | F5:1 D5:1 Bb4:1 | C5:3 | A4:1 C5:1 F5:1 | G5:1.5 F5:.5 E5:1 | D5:1 C5:1 E5:1 | F5:2.5 r:.5',
    A2=bars('F2 C3 A3 C4 | D3 A3 D4 F4 | Bb2 F3 D4 F4 | A2 E3 A3 C4 | F2 C3 A3 C4 | C3 G3 C4 E4 | C3 G3 Bb3 E4 | F2 C3 A3 C4'),
    # the middle tune: D minor, low on the glass; every long note is held by its chord
    GC='A4:1 D5:1 F5:1 | E5:2 D5:1 | C#5:1 D5:1 E5:1 | A4:3 | Bb4:1 D5:1 G5:1 | F5:1.5 E5:.5 D5:1 | E5:1 C#5:1 A4:1 | D5:2 r:1',
    C=bars('D3 A3 D4 F4 | A2 E3 C#4 E4 | A2 E3 C#4 G4 | D3 A3 D4 F4 | G2 D3 Bb3 D4 | Bb2 F3 D4 F4 | A2 E3 C#4 E4 | D3 A3 D4 F4'),
    SOLO='F4:1 A4:1 C5:1 | E5:1 G5:1 E5:1 | D5:1 F5:1 A5:1 | E5:1 C5:1 A4:1 | Bb4:1 D5:1 F5:1 | A5:1 F5:1 C5:1 | G5:1 E5:1 C5:1 | F5:2 C5:1',
    END='C5:1 A4:1 F4:1 | Bb4:2 A4:1 | G4:1 A4:1 E4:1 | F4:3',
    ENDC=bars('F2 C3 A3 C4 | Bb2 F3 D4 F4 | C3 G3 Bb3 E4 | F2 C3 A3 C4'),
    BD2='A4:1 C5:1 F5:1 | E5:3 | D5:1 E5:1 F5:1 | r:3',
    KEY=5, TURN=bars('Bb2 F3 D4 F4 | C3 G3 Bb3 E4'), CHIME=65, LEADTONE=64, BK=3, PULSE=(87.3, 73.4),
    ORN=False, ARPUP=12, HIGH=-12, # plain and low, like the crossroads
    SKIP={'9b', 'solo2', '14a', '12b', '13b'},
)
for k, v in S.items(): setattr(full, k, v)
full.bar = 3 * full.spb

if __name__ == '__main__':
    x = full.make('town-full')
    if 'game' in sys.argv:
        A = os.path.join(os.path.dirname(__file__), '..', '..', 'audio'); save(x, f'{A}/town.mp3', -20)
        subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', f'{A}/town.mp3', '-b:a', '112k', f'{A}/town-s.mp3'], check=True)
        os.replace(f'{A}/town-s.mp3', f'{A}/town.mp3')
    else: save(x, f'{OUT}/town-full.mp3', bank.LUFS)
