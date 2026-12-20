"""The crypt, three 1-minute samples (MUS12; owner Dec 19 23:18: chapel, Dungeon 1, then the crypt and the Skeleton King's boss music).
Today the crypt plays the graveyard's Toy Box song made deeper (a quick test, Dec 17); it gets its own song now. The Skeleton King's
tomb: bones, bats, the first boss. Ominous from the start (Dungeon 1's lesson, Dec 20: plain minor with lifts home sounds sad), so:
the chord a half step above home, diminished chords, the bass creeping by half steps, tunes that climb into the tension and stop there.
Four beats a bar, no waltz, a beat to nod to, no long drones, no heartbeat (saved for Iris), music box on the tune, the crypt's own
band under it (tools/music/inst_crypt.py: bone marimba, tomb drum, gut bass, hollow pipes). Own notes, nothing shared with another area.
  ca Bone hall:     D minor, 84 bpm, half-time; E-flat over D, the C-sharp and E diminished chords
  cb Ossuary march: E minor, 96 bpm, walking beat; F over E, the B-flat diminished where a plain song would pull home
  cc Wingbeat:      F minor, 106 bpm, steady drive, quick running notes like wings; G-flat over F, B diminished
  python3 tools/music/crypt3.py   -> out/music/bank/crypt-ca.mp3, -cb, -cc (-29 LUFS)
"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
import inst_crypt # adds the crypt instruments to bank.note
import full, cross3
from bank import OUT

Dm, Eb, Cs7, Bb, E7, Gm = 'D3 A3 D4 F4', 'Eb3 Bb3 Eb4 G4', 'C#3 G3 Bb3 E4', 'Bb2 F3 Bb3 D4', 'E3 Bb3 Db4 G4', 'G2 D3 G3 Bb3'
Em, F, Bb7, C, Am = 'E2 B2 E3 G3', 'F2 C3 F3 A3', 'Bb2 E3 G3 Db4', 'C3 G3 C4 E4', 'A2 E3 A3 C4'
Fm, Gb, B7, Db, Bbm = 'F2 C3 F3 Ab3', 'Gb2 Db3 Gb3 Bb3', 'B2 F3 Ab3 D4', 'Db3 Ab3 Db4 F4', 'Bb2 F3 Bb3 Db4'
def ch(*c): return ' | '.join(c)

cross3.TAKES.update({
    'ca': dict(name='crypt', beats=4, groove='half', bpm=84, chime=62, sharp=False, land='D5:4', pulse=(73.4, 77.8), birds=0, orn=False, low=True,
               T='D5:1 E5:1 F5:2 | G5:1 F5:.5 Eb5:.5 Bb4:2 | A4:1 D5:1 F5:1.5 E5:.5 | E5:2 G5:2 | F5:1 D5:1 Bb4:2 | Eb5:1 G5:1 Bb5:2 | G5:1 E5:1 Db5:1 Bb4:1 | A4:3 r:1',
               T2='D5:1 F5:1 Bb5:2 | A5:1 G5:.5 F5:.5 D5:2 | Eb5:1 G5:1 Bb5:2 | A5:1 F5:1 D5:2 | Bb4:1 D5:1 G5:2 | G5:1 Eb5:.5 F5:.5 G5:2 | Bb5:1 G5:1 E5:1 C#5:1 | D5:3 r:1',
               BR='A4:2 r:2 | Bb4:2 r:2 | A4:1 G4:1 E4:2 | G4:2 E4:2',
               END='D5:1 E5:1 F5:2 | G5:1 F5:.5 Eb5:.5 Bb4:2 | E5:2 G5:2 | D5:4',
               I=ch(Dm, Eb, Dm, Cs7), A=ch(Dm, Eb, Dm, Cs7, Bb, Eb, E7, Dm), A2=ch(Bb, Gm, Eb, Dm, Gm, Eb, Cs7, Dm),
               B=ch(Dm, Eb, Dm, Cs7), ENDC=ch(Dm, Eb, Cs7, Dm)),
    'cb': dict(name='crypt', beats=4, groove='walk', bpm=96, chime=64, sharp=False, land='E5:4', pulse=(82.4, 87.3), birds=0, orn=False, low=True,
               T='E5:1 G5:1 B5:1 G5:1 | A5:1 F5:1 C5:2 | B4:1 E5:1 G5:1.5 F#5:.5 | G5:2 E5:1 Db5:1 | C5:1 E5:1 G5:2 | A5:1 G5:.5 F5:.5 C5:2 | Bb4:1 Db5:1 E5:1 G5:1 | B5:3 r:1',
               T2='C5:1 F5:1 A5:2 | G5:1 E5:.5 D5:.5 C5:2 | B4:1 E5:1 G5:2 | Bb4:1 Db5:1 E5:2 | A4:1 C5:1 E5:1.5 D5:.5 | C5:2 F5:2 | E5:1 Db5:1 Bb4:1 G4:1 | E4:3 r:1',
               BR='B4:2 r:2 | C5:2 r:2 | B4:1 G4:1 E4:2 | Db5:2 Bb4:2',
               END='E5:1 G5:1 B5:1 G5:1 | A5:1 F5:1 C5:2 | Db5:2 G5:2 | E5:4',
               I=ch(Em, F, Em, Bb7), A=ch(Em, F, Em, Bb7, C, F, Bb7, Em), A2=ch(F, C, Em, Bb7, Am, F, Bb7, Em),
               B=ch(Em, F, Em, Bb7), ENDC=ch(Em, F, Bb7, Em)),
    'cc': dict(name='crypt', beats=4, groove='drive', bpm=106, chime=65, sharp=False, land='F5:4', pulse=(87.3, 92.5), birds=0, orn=False, low=True,
               T='C5:.5 Eb5:.5 F5:1 Eb5:.5 C5:.5 Ab4:1 | Db5:.5 Gb5:.5 Bb5:1 Gb5:2 | Ab5:.5 G5:.5 F5:1 C5:.5 Ab4:.5 F4:1 | Ab4:1 B4:1 D5:1 F5:1 | F5:1 Ab5:.5 F5:.5 Db5:2 | Gb5:1 Bb5:1 Db6:2 | D6:.5 B5:.5 Ab5:1 F5:1 D5:1 | C5:3 r:1',
               T2='Bb4:1 Db5:1 F5:2 | Gb5:1 F5:.5 Db5:.5 Bb4:2 | Ab4:1 C5:1 F5:2 | F5:1 D5:1 B4:2 | Db5:1 F5:1 Ab5:2 | Bb5:1 F5:.5 Db5:.5 Bb4:2 | B4:1 D5:1 F5:1 Ab5:1 | G5:3 r:1',
               BR='F5:.5 C5:.5 Ab4:1 r:2 | Gb5:.5 Db5:.5 Bb4:1 r:2 | F5:.5 C5:.5 Ab4:1 r:2 | F5:.5 D5:.5 B4:2 r:1',
               END='C5:.5 Eb5:.5 F5:1 Eb5:.5 C5:.5 Ab4:1 | Db5:.5 Gb5:.5 Bb5:1 Gb5:2 | D5:1 F5:1 Ab4:2 | F5:4',
               I=ch(Fm, Gb, Fm, B7), A=ch(Fm, Gb, Fm, B7, Db, Gb, B7, Fm), A2=ch(Bbm, Gb, Fm, B7, Db, Bbm, B7, Fm),
               B=ch(Fm, Gb, Fm, B7), ENDC=ch(Fm, Gb, B7, Fm)),
})

# owner, Dec 20 01:45, picked C: "a little bit playful" but "a little too upbeat": slow it a little, less playful, more eerie, and the
# notes near the end (~1:10, the tune's last return) "aren't hitting very well". cc2: 96 bpm (was 106); fewer quick note pairs; the
# bright D-flat chord becomes B-flat minor; the high jump Db6 -> D6 at the tune's end is gone (it clashed a half step and leapt), the
# phrase now steps down through the tense chord to C; the ending steps down to F instead of leaping up; the running notes in the
# second half on the soft hollow pipes instead of the bone marimba (less clicky, more breath).
cross3.TAKES['cc2'] = dict(cross3.TAKES['cc'], bpm=96, land='F4:4',
    T='C5:1 F5:1 Eb5:.5 C5:.5 Ab4:1 | Db5:1 Gb5:1 Bb5:2 | Ab5:.5 G5:.5 F5:1 C5:1 Ab4:1 | Ab4:1 B4:1 D5:1 F5:1 | F5:1 Ab5:1 F5:1 Db5:1 | Gb5:1 F5:.5 Db5:.5 Bb4:2 | Ab5:1 F5:1 D5:1 B4:1 | C5:3 r:1',
    T2='Bb4:1 Db5:1 F5:2 | Gb5:1 F5:.5 Db5:.5 Bb4:2 | Ab4:1 C5:1 F5:2 | F5:1 D5:1 B4:2 | Db5:1 F5:1 Bb5:2 | Bb5:1 F5:1 Db5:2 | B4:1 D5:1 F5:1 Ab5:1 | G5:3 r:1',
    BR='F5:1 C5:1 Ab4:1 r:1 | Gb5:1 Db5:1 Bb4:1 r:1 | F5:1 C5:1 Ab4:1 r:1 | F5:1 D5:1 B4:2',
    END='C5:1 F5:1 Eb5:.5 C5:.5 Ab4:1 | Db5:1 Gb5:1 Bb5:2 | D5:1 B4:1 Ab4:2 | F4:4',
    A=ch(Fm, Gb, Fm, B7, Bbm, Gb, B7, Fm), A2=ch(Bbm, Gb, Fm, B7, Bbm, Bbm, B7, Fm))

if __name__ == '__main__':
    full.P.update(inst_crypt.PAL) # the crypt band, like inst_dungeon's takes()
    if 'cc2' in sys.argv: full.P['arp2'] = 'hollowpipe' # cc2's softer running notes
    for k in sys.argv[1:] or ('ca', 'cb', 'cc'):
        cross3.take(k); os.replace(f'{OUT}/crypt-1min-{k}.mp3', f'{OUT}/crypt-{k}.mp3')
