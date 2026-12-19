"""Town 1's song, Hearthside, in the Toy Box sound (MUS7, owner Dec 19 02:32: "I pick A" of the three 1-minute samples, cross3.py ta).
Built like the graveyard and the crossroads (tools/music/full.py), with its own notes (no tune shared with another area, owner Dec 19 01:43):
- G major, 96 bpm, the slowest and warmest of the three: the safe place, homey (his Dec 15 mood), so the crossroads reads as a step out;
- played plain and low like the crossroads (no turns on long notes, running notes and the glass an octave down: the "Disney" note);
- the middle tune drops to E minor, low on the glass: the shadow in the town (the zone's darkness, "beautiful but also mysterious");
- the new-key stretch goes to C major and turns home on D; the first breakdown leans on D (the home key's fifth);
- same shorter shape as the crossroads (no bells, no livelier pass, no second solo, two repeats out).
  python3 tools/music/townsong.py        -> out/music/bank/town-full.mp3 (draft, -29 LUFS)
  python3 tools/music/townsong.py game   -> audio/town.mp3 (the game's level)
"""
import os, sys, subprocess
sys.path.insert(0, os.path.dirname(__file__))
import full, bank
from bank import bars, save, OUT

S = dict( # Hearthside (cross3.py take ta), full length
    spb=60 / 96,
    I=bars('G2 D3 B3 D4 | C3 G3 C4 E4 | G2 D3 B3 D4 | D3 A3 D4 F#4'),
    GT='G4:1 B4:1 D5:1 | C5:2 B4:1 | A4:1 B4:1 C5:1 | D5:3 | E5:1 D5:1 B4:1 | C5:1.5 B4:.5 A4:1 | B4:1 A4:1 F#4:1 | G4:2.5 r:.5',
    A=bars('G2 D3 B3 D4 | C3 G3 C4 E4 | A2 E3 A3 C4 | D3 A3 D4 F#4 | E2 B2 E3 G3 | C3 G3 C4 E4 | D3 A3 C4 F#4 | G2 D3 B3 D4'),
    GT2='D5:1 E5:1 G5:1 | F#5:2 E5:1 | D5:1 C5:1 B4:1 | A4:3 | B4:1 C5:1 D5:1 | E5:1.5 D5:.5 C5:1 | B4:1 A4:1 F#4:1 | G4:2.5 r:.5',
    A2=bars('G2 D3 B3 D4 | D3 A3 D4 F#4 | G2 D3 B3 D4 | D3 A3 D4 F#4 | G2 D3 B3 D4 | C3 G3 C4 E4 | D3 A3 C4 F#4 | G2 D3 B3 D4'),
    # the middle tune: E minor, low on the glass, its own notes; ends on D# over B so it leans back home
    GC='E5:1 F#5:1 G5:1 | B5:2 A5:1 | G5:1 F#5:1 E5:1 | F#5:3 | G5:1 A5:1 B5:1 | C6:1.5 B5:.5 A5:1 | G5:1 F#5:1 E5:1 | D#5:2 r:1',
    C=bars('E2 B2 E3 G3 | E2 B2 E3 G3 | C3 G3 C4 E4 | B2 F#3 D#4 F#4 | E2 B2 E3 G3 | A2 E3 C4 E4 | E2 B2 E3 G3 | B2 F#3 D#4 A4'),
    SOLO='G4:1 B4:1 D5:1 | E5:1 G5:1 E5:1 | C5:1 E5:1 A5:1 | F#5:1 D5:1 A4:1 | B4:1 E5:1 G5:1 | E5:1 C5:1 G4:1 | A4:1 C5:1 F#5:1 | G5:2 D5:1',
    END='D5:1 B4:1 G4:1 | C5:2 B4:1 | A4:1 B4:1 F#4:1 | G4:3',
    ENDC=bars('G2 D3 B3 D4 | C3 G3 C4 E4 | D3 A3 C4 F#4 | G2 D3 B3 D4'),
    BD2='G4:1 B4:1 D5:1 | C5:3 | A4:1 B4:1 C5:1 | r:3',
    KEY=5, TURN=bars('C3 G3 C4 E4 | D3 A3 C4 F#4'), CHIME=67, LEADTONE=66, BK=-7, PULSE=(98.0, 82.4),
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
