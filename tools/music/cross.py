"""The crossroads song in the Toy Box sound (MUS6, owner Dec 19 00:52: the graveyard song is "our first real win ... take this idea
and move it to other areas"). Same band, same section plan and the same rules as the graveyard (tools/music/full.py), its own tunes:
- A minor (the graveyard is D minor), a little slower: a walk down the road, not a waltz in the dark (118 bpm, graveyard 125);
- tune A opens with the family thread, the town's four falling notes E, D, C, A, played as a stroll; never 1-to-1 with the town;
- the middle tune leans to D minor, low on the glass; the new-key stretch goes to D minor and turns back on E;
- nothing held longer than a bar, every chord holds the tune's long note, minor and low where it could turn cheerful (owner's
  graveyard notes, Dec 19 00:37: "too happy", "too toy boxy").
  python3 tools/music/cross.py        -> out/music/bank/crossroads-full.mp3 (draft, -29 LUFS)
  python3 tools/music/cross.py game   -> audio/crossroads.mp3 (the game's level)
"""
import os, sys, subprocess
sys.path.insert(0, os.path.dirname(__file__))
import full, bank
from bank import bars, save, OUT

S = dict(
    spb=.508, # 118 bpm
    I=bars('A2 E3 C4 E4 | F2 C3 A3 C4 | A2 E3 C4 E4 | E2 B2 G#3 D4'),
    # tune A: up through the chord, then the thread (E D C, landing on A), a climb, and back down to E
    GT='A4:1 C5:1 E5:1 | E5:1 D5:1 C5:1 | A4:2 B4:1 | C5:3 | D5:1 F5:1 A5:1 | G5:1.5 F5:.5 E5:1 | D5:1 C5:1 B4:1 | E5:3',
    A=bars('A2 E3 C4 E4 | C3 G3 C4 E4 | F2 C3 A3 C4 | C3 G3 C4 E4 | D3 A3 D4 F4 | E3 B3 E4 G4 | G2 D3 B3 D4 | E2 B2 G#3 D4'),
    # tune B answers it and comes home to A
    GT2='C5:1 E5:1 A5:1 | G5:2 E5:1 | F5:1 E5:1 D5:1 | E5:3 | A4:1 C5:1 E5:1 | D5:1.5 C5:.5 B4:1 | C5:1 B4:1 G#4:1 | A4:2.5 r:.5',
    A2=bars('A2 E3 C4 E4 | C3 G3 C4 E4 | D3 A3 D4 F4 | A2 E3 C4 E4 | A2 E3 C4 E4 | D3 A3 D4 F4 | E2 B2 G#3 D4 | A2 E3 C4 E4'),
    # the middle tune, D minor, sung low on the glass harmonica
    GC='D5:1 E5:1 F5:1 | A5:2 G5:1 | F5:1 E5:1 D5:1 | E5:3 | F5:1 G5:1 A5:1 | Bb5:1.5 A5:.5 G5:1 | F5:1 E5:1 D5:1 | E5:2 r:1',
    C=bars('D3 A3 D4 F4 | D3 A3 D4 F4 | Bb2 F3 D4 F4 | A2 E3 C4 E4 | D3 A3 D4 F4 | G2 D3 Bb3 D4 | D3 A3 D4 F4 | E2 B2 G#3 D4'),
    # the solo: one note a beat, a pair here and there, each bar on its chord
    SOLO='A4:1 C5:1 E5:1 | G5:1.5 E5:.5 C5:1 | A4:1 C5:1 F5:1 | E5:2 G5:1 | F5:1 D5:.5 F5:.5 A5:1 | G5:1 B5:1 E5:1 | D5:1 B4:1 G4:1 | B4:2 G#4:1',
    END='A4:1 C5:1 E5:1 | E5:1 D5:1 C5:1 | B4:2 G#4:1 | A4:3',
    ENDC=bars('A2 E3 C4 E4 | C3 G3 C4 E4 | E2 B2 G#3 D4 | A2 E3 C4 E4'),
    KEY=5, TURN=bars('D3 A3 D4 F4 | E2 B2 G#3 D4'), # D minor, then E back home
    CHIME=69, LEADTONE=56, BK=-5, PULSE=(55, 41.2), # home A; the breakdown leans on E
)
for k, v in S.items(): setattr(full, k, v)
full.bar = 3 * full.spb

if __name__ == '__main__':
    x = full.make('crossroads-full')
    if 'game' in sys.argv:
        A = os.path.join(os.path.dirname(__file__), '..', '..', 'audio'); save(x, f'{A}/crossroads.mp3', -20)
        subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', f'{A}/crossroads.mp3', '-b:a', '112k', f'{A}/crossroads-s.mp3'], check=True)
        os.replace(f'{A}/crossroads-s.mp3', f'{A}/crossroads.mp3')
    else: save(x, f'{OUT}/crossroads-full.mp3', bank.LUFS)
