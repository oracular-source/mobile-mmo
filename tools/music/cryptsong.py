"""The crypt's song, Wingbeat, with the crypt's own instruments (MUS12; owner Dec 20 01:45 picked C, Wingbeat, "a little bit playful"
but slower, less playful, more eerie, notes that hit; 01:55 on draft 2: "build the song from this"; the four instruments OK).
Same build as the other areas (tools/music/full.make), with its own notes, beat and band:
- F minor, four beats a bar, steady drive, 96 bpm (crypt3.py take cc2);
- ominous, not sad: G-flat leans on F, B diminished where a plain song would go home, B-flat minor in place of the bright D-flat;
- the band (tools/music/inst_crypt.py): the music box keeps the tune; bone marimba running notes, hollow pipes on the chords, the
  second voice and the second half's running notes, gut bass, tomb drum;
- the middle tune goes to B-flat minor, low on the hollow pipes, leaning on B (the half step above); the new-key stretch goes up a
  fourth and turns home through G-flat and the B diminished; breakdown 1 leans on C, the fifth (`BK` -7);
- the shorter 4-beat shape (`SKIP`), like Wolfwood and Dungeon 1.
  python3 tools/music/cryptsong.py        -> out/music/bank/crypt-full.mp3 (draft, -29 LUFS)
  python3 tools/music/cryptsong.py game   -> audio/crypt.mp3 (the game's level)
"""
import os, sys, subprocess
sys.path.insert(0, os.path.dirname(__file__))
import full, bank
import inst_crypt # adds the four crypt instruments to bank.note
import crypt3
from bank import bars, save, OUT

K = crypt3.cross3.TAKES['cc2']
Bbm, Bmaj, Gb, Fmaj, Ab = 'Bb2 F3 Bb3 Db4', 'B2 F#3 B3 D#4', 'Gb2 Db3 Gb3 Bb3', 'F2 C3 F3 A3', 'Ab2 Eb3 Ab3 C4'
S = dict( # Wingbeat (crypt3.py take cc2), full length, at 96
    BEATS=4, GROOVE='drive', spb=60 / 96,
    I=bars(K['I']), GT=K['T'], A=bars(K['A']), GT2=K['T2'], A2=bars(K['A2']),
    # the middle tune: B-flat minor, low on the hollow pipes, leaning on B; every long note held by its chord
    GC='Bb4:1 Db5:1 F5:2 | F#5:1 D#5:1 B4:2 | Bb4:1 Db5:1 Gb5:1.5 F5:.5 | C5:2 A4:2 | Db5:1 F5:1 Bb5:2 | F#5:1 D#5:.5 B4:.5 F#4:2 | Eb5:1 C5:1 Ab4:2 | F4:3 r:1',
    C=bars(crypt3.ch(Bbm, Bmaj, Gb, Fmaj, Bbm, Bmaj, Ab, crypt3.Fm)),
    SOLO='F4:1 Ab4:1 C5:1 Ab4:1 | Gb4:1 Bb4:1 Db5:1 Bb4:1 | F4:1 C5:1 F5:1 C5:1 | B4:1 D5:1 F5:1 Ab5:1 | Bb4:1 Db5:1 F5:1 Db5:1 | Gb4:1 Bb4:1 Db5:1 Bb4:1 | Ab4:1 B4:1 D5:1 F5:1 | C5:2 F4:2',
    END=K['END'], ENDC=bars(K['ENDC']),
    BD2='F4:1 Ab4:1 C5:2 | Db5:4 | C5:1 Ab4:1 F4:2 | r:4',
    KEY=5, TURN=bars(crypt3.ch(Gb, crypt3.B7)), CHIME=53, LEADTONE=52, BK=-7, PULSE=K['pulse'],
    ORN=False, ARPUP=12, HIGH=-12, # plain and low, like the other areas
    SKIP={'9b', 'solo2', '14a', '12b', '13b', '3', '6b', '7b', '11b', '13', '14c', '14b'},
)
S['GTCH'] = S['A'] # tune A over its own chords in the full-band parts (the Wolfwood fix)
for k, v in S.items(): setattr(full, k, v)
full.bar = full.BEATS * full.spb
full.P.clear(); full.P.update(inst_crypt.PAL); full.P['arp2'] = 'hollowpipe' # C2's softer running notes
full.MID = inst_crypt.PAL['home'] # the middle tune on the hollow pipes (MID is read once when full.py loads)

if __name__ == '__main__':
    x = full.make('crypt-full')
    if 'game' in sys.argv:
        A = os.path.join(os.path.dirname(__file__), '..', '..', 'audio'); save(x, f'{A}/crypt.mp3', -20)
        subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', f'{A}/crypt.mp3', '-b:a', '112k', f'{A}/crypt-s.mp3'], check=True)
        os.replace(f'{A}/crypt-s.mp3', f'{A}/crypt.mp3')
    else: save(x, f'{OUT}/crypt-full.mp3', bank.LUFS)
