"""The Ruined Chapel's song, Ash hymn, with the chapel's own instruments (MUS10; owner Dec 19 23:55 picked B, Ash hymn, "but slower",
23:57: 88 beats a minute; 23:33 the areas sounded samey, so the chapel got new instruments, tools/music/inst_chapel.py).
Same build as the other areas (tools/music/full.make), with its own notes, beat and band:
- B minor, four beats a bar on the steady low pulse ('drive'), 88 bpm, the tune moving step by step like a chant;
- the band: the music box keeps the tune (the family's signature); ash reed on the chords, felt harp on the low running notes,
  candle bowl on the high running notes and the bell, the hollow voice answering and singing the middle tune low;
- the middle tune goes to E minor, low on the hollow voice; the new-key stretch goes up a fourth to E minor and turns home through
  G and F-sharp; breakdown 1 leans on F-sharp, the fifth (`BK` -3);
- a little more ominous, not sad (owner, Dec 20 00:08: "it kinda sounds sad" ... "don't do a 100% flip", keep the eerie, mysterious parts):
  the bright lifts (A major in tune A, D major in the second tune) are gone; tune A leans on C, the chord a half step above home,
  three times instead of on G and A; two tune notes and two solo bars follow the new chords; the rest is unchanged; Wolfwood's shorter 4-beat shape (`SKIP`).
  python3 tools/music/chapelsong.py        -> out/music/bank/chapel-full.mp3 (draft, -29 LUFS)
  python3 tools/music/chapelsong.py game   -> audio/chapel.mp3 (the game's level)
"""
import os, sys, subprocess
sys.path.insert(0, os.path.dirname(__file__))
import full, bank
import inst_chapel # adds the four chapel instruments to bank.note
from bank import bars, save, OUT

S = dict( # Ash hymn (chapel3.py take cb), full length, at 88
    BEATS=4, GROOVE='drive', spb=60 / 88,
    I=bars('B2 F#3 B3 D4 | C3 G3 C4 E4 | E3 B3 E4 G4 | F#2 C#3 F#3 A#3'),
    GT='B4:1 C#5:1 D5:2 | B4:1 A4:1 G4:2 | G4:1 A4:1 B4:2 | A#4:2 C#5:2 | D5:1 E5:1 F#5:2 | E5:1 C5:1 G4:2 | B4:1 D5:1 G5:1 E5:1 | F#5:3 r:1',
    A=bars('B2 F#3 B3 D4 | C3 G3 C4 E4 | E3 B3 E4 G4 | F#2 C#3 F#3 A#3 | B2 F#3 B3 D4 | C3 G3 C4 E4 | G2 D3 G3 B3 | F#2 C#3 F#3 A#3'),
    GT2='G5:1 F#5:1 E5:2 | F#5:1 D5:1 B4:2 | D5:1 B4:1 G4:2 | A4:1 D5:1 F#5:2 | G5:1 E5:1 B4:2 | C5:1 E5:1 G5:2 | F#5:1 C#5:1 A#4:2 | B4:3 r:1',
    A2=bars('E3 B3 E4 G4 | B2 F#3 B3 D4 | G2 D3 G3 B3 | B2 F#3 B3 D4 | E3 B3 E4 G4 | C3 G3 C4 E4 | F#2 C#3 F#3 A#3 | B2 F#3 B3 D4'),
    # the middle tune: E minor, low on the hollow voice, its own notes; every long note held by its chord
    GC='B4:1 E5:1 G5:2 | F#5:1 E5:1 C5:2 | D5:1 F#5:1 A5:1.5 G5:.5 | F#5:2 B4:2 | C5:1 E5:1 G5:2 | A5:1 G5:.5 F#5:.5 E5:2 | D#5:1 F#5:1 B4:1 D#5:1 | E5:3 r:1',
    C=bars('E3 B3 E4 G4 | A2 E3 A3 C4 | D3 A3 D4 F#4 | B2 F#3 B3 D4 | C3 G3 C4 E4 | A2 E3 A3 C4 | B2 F#3 B3 D#4 | E3 B3 E4 G4'),
    SOLO='B4:1 D5:1 F#5:1 D5:1 | G4:1 C5:1 E5:1 C5:1 | E5:1 G5:1 B5:1 G5:1 | F#5:1 C#5:1 A#4:1 C#5:1 | D5:1 F#5:1 B5:1 F#5:1 | C5:1 E5:1 G5:1 E5:1 | B4:1 D5:1 G5:1 D5:1 | F#5:2 C#5:2',
    END='B4:1 C#5:1 D5:2 | B4:1 A4:1 G4:2 | A#4:2 C#5:2 | B4:4',
    ENDC=bars('B2 F#3 B3 D4 | C3 G3 C4 E4 | F#2 C#3 F#3 A#3 | B2 F#3 B3 D4'),
    BD2='B4:1 D5:1 F#5:2 | E5:4 | D5:1 B4:1 G4:2 | r:4',
    KEY=5, TURN=bars('G2 D3 G3 B3 | F#2 C#3 F#3 A#3'), CHIME=71, LEADTONE=70, BK=-3, PULSE=(61.7, 92.5),
    ORN=False, ARPUP=12, HIGH=-12, # plain and low, like the other areas
    SKIP={'9b', 'solo2', '14a', '12b', '13b', '3', '6b', '7b', '11b', '13', '14c', '14b'},
)
S['GTCH'] = S['A'] # tune A over its own chords in the full-band parts (the Wolfwood fix)
for k, v in S.items(): setattr(full, k, v)
full.bar = full.BEATS * full.spb
full.P.clear(); full.P.update(inst_chapel.CHAPEL_P)
full.MID = inst_chapel.CHAPEL_P['home'] # the middle tune on the hollow voice (MID is read once when full.py loads)

if __name__ == '__main__':
    x = full.make('chapel-full')
    if 'game' in sys.argv:
        A = os.path.join(os.path.dirname(__file__), '..', '..', 'audio'); save(x, f'{A}/chapel.mp3', -20)
        subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', f'{A}/chapel.mp3', '-b:a', '112k', f'{A}/chapel-s.mp3'], check=True)
        os.replace(f'{A}/chapel-s.mp3', f'{A}/chapel.mp3')
    else: save(x, f'{OUT}/chapel-full.mp3', bank.LUFS)
