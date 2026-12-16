"""Town music, round 2 (owner, Dec 15 20:38: A and B's tunes and speed are fantastic, but darker, "the chords and the tone
to feel more like the beginning of Old Bells", something eerie going on; two in that lane and one risk).
  python3 tools/music/town2.py [d e f]   writes out/music/town-<take>.mp3
D Hearth After Dark: A's tune and speed, now over E minor with a bass that creeps down. E Lantern in the Fog: B's tune and harp
over chords that slip by half steps. F The Well: the risk, a new tune on a low fiddle over two chords that don't belong together."""
from town import *
def box(q, t, spb, txt, v, oct=12):
    for nm, ln in tune(txt):
        if nm: q.bell(t, midi(nm) + oct, v, .15); q.bell(t + .012, midi(nm) + oct - 12, v * .45, -.1)
        t += ln * spb
def lute(q, t, spb, txt, v, pan=.12):
    for nm, ln in tune(txt):
        if nm: q.string(t, nm, v, 'lute', pan)
        t += ln * spb
def fog(q, t, d, c, lo=.08, ch=.075, first=False):
    """The start of Old Bells: one low string note (with its octave) and a far-off choir holding the middle of the chord."""
    b = midi(c[0]); q.pad(t, d, [b, b + 12] if b < 48 else [b - 12, b], lo, 'strings', 2 if first else .7, 1.2)
    v = sorted({midi(x) for x in c[2:]}); q.pad(t, d, [x for x in v if not any(abs(x - y) == 1 for y in (b, b + 12, b - 12))][:3], ch, 'choir', 1.6 if first else .8, 1.4)

def hearth_dark():
    spb = .62; bar = 3 * spb; q = Mix(44 * bar + 6, 44)
    I = 'E2 B2 G3 B3 E4 | D#3 B3 G3 B3 E4 | D3 B3 G3 B3 E4 | C#3 A3 G3 A3 E4 |'
    A = 'E2 B2 E3 G3 B3 | D3 A3 D4 F4 A4 | C3 G3 C4 E4 G4 | Bb2 F3 Bb3 D4 F4 |'
    A1 = A + 'E2 B2 E3 G3 B3 | F2 C3 F3 A3 C4 | A2 E3 A3 C4 E4 | G2 D3 Bb3 D4 E4 |'
    A2 = A + 'E2 B2 E3 G3 B3 | F2 C3 F3 A3 C4 | D3 A3 C4 F#4 A4 | %s'
    B = 'E2 B2 E3 G3 B3 | C3 G3 C4 E4 G4 | C#3 A3 C#4 E4 G4 | D#3 B3 D#4 F#4 A4 | E3 B3 E4 G4 B4 | C3 G3 C4 E4 G4 | F2 C3 A3 C4 F4 | Bb2 F3 Bb3 D4 F4 |'
    ch = bars(I + A1 + A2 % 'E2 B2 E3 G3 B3 |' + B + A2 % 'E2 B2 E3 G3 B3 |' + I + 'C3 G3 C4 E4 G4 | A2 E3 A3 C4 E4 | Bb2 F3 Bb3 D4 F4 | E2 B2 G3 B3 F#4')
    for i, c in enumerate(ch):
        t = i * bar; last = i == len(ch) - 1; sing = 4 <= i < 36
        fog(q, t, bar * (1.5 if last else 1), c, .085 if not sing else .06, .1 if not sing else .075, i == 0)
        if last:
            for k, n in enumerate(c): q.string(t + k * .09, n, .42, 'lute', -.2)
            break
        pat = [(0, 0, .72), (1, 2, .4), (1.5, 3, .36), (2, 4, .42), (2.5, 3, .34)] if i % 2 == 0 else [(0, 0, .7), (.5, 1, .34), (1, 2, .4), (1.5, 3, .36), (2, 4, .42)]
        if i >= 2:
            for b, k, v in pat: q.string(t + b * spb, c[k], v * (1 if sing else .7), 'lute', -.25)
        if 12 <= i < 36: q.drum(t, .5)
    box(q, 0, spb, 'r:1 B4:1 G5:1 | F#5:2 B4:1 | r:1 B4:1 G5:1 | E5:3', .4)
    M1 = 'B4:1 D5:1 G5:1 | F5:1.5 E5:.5 D5:1 | E5:2 C5:1 | D5:3 | B4:1 E5:1 G5:1 | A5:1.5 G5:.5 F5:1 | E5:1 G5:1 E5:1 | D5:2.5 r:.5'
    M2 = 'B4:1 D5:1 G5:1 | F5:1.5 E5:.5 D5:1 | E5:2 C5:1 | D5:2.5 r:.5 | B4:1 E5:1 G5:1 | F5:1.5 E5:.5 C5:1 | D5:1 C5:1 A4:1 | G4:2.5 r:.5'
    MB = 'G4:1.5 E4:.5 B3:1 | C4:2 E4:1 | A4:1.5 G4:.5 E4:1 | D#4:2 B3:1 | E4:1 G4:1 B4:1 | C5:1.5 B4:.5 G4:1 | A4:1 F4:1 C4:1 | D4:2.5 r:.5'
    q.line(4 * bar, spb, tune(M1), 'flute', .125, .2); q.line(12 * bar, spb, tune(M2), 'flute', .13, .2)
    box(q, 12 * bar, spb, 'r:2 G5:1 | r:3 | r:2 C5:1 | r:1 F5:1 D5:1 | r:2 G5:1 | r:3 | r:2 A4:1 | r:1 B4:1 E5:1', .26)
    q.line(20 * bar, spb, tune(MB), 'bow', .13, .15)
    q.line(28 * bar, spb, tune(M2), 'flute', .13, .2); box(q, 28 * bar, spb, M2, .24) # the music box shadows the tune's return
    box(q, 36 * bar, spb, 'B4:1 D5:1 G5:1 | F#5:2 E5:1 | B4:1 D5:1 G5:1 | E5:3 | E5:2 C5:1 | E5:2 C5:1 | D5:3 | B4:3', .38)
    return q, 'D'

def lantern_fog():
    spb = 60 / 74; bar = 4 * spb; q = Mix(35 * bar + 5, 55)
    I = 'A2 E3 A3 C4 E4 A4 | G#2 E3 A3 C4 E4 A4 | G2 E3 A3 C4 E4 A4 | F#2 E3 A3 C4 E4 A4 |'
    AA = 'A2 E3 A3 C4 E4 A4 | F#2 C3 A3 C4 E4 A4 | G2 E3 G3 B3 E4 G4 | G#2 D3 G#3 B3 D4 F4 | A2 F3 A3 D4 F4 A4 | C3 E3 A3 C4 E4 A4 | Bb2 F3 Bb3 D4 F4 Bb4 | E2 B2 E3 A3 B3 E4 |'
    A2 = 'A2 E3 A3 C4 E4 A4 | F#2 C3 A3 C4 E4 A4 | G2 E3 G3 C4 E4 G4 | G#2 D3 G#3 B3 D4 E4 | A2 F3 A3 D4 F4 A4 | F2 C3 A3 C4 F4 A4 | E2 B2 E3 A3 B3 E4 | A2 E3 A3 C4 E4 A4 |'
    BB = 'F2 C3 F3 A3 C4 F4 | G2 D3 G3 B3 D4 G4 | E2 B2 E3 G3 B3 G4 | A2 E3 A3 C4 E4 A4 | F2 D3 A3 D4 F4 A4 | G#2 D3 E3 B3 D4 E4 | Ab2 Eb3 Ab3 C4 Eb4 Ab4 | E2 B2 E3 G#3 B3 E4 |'
    EN = 'A2 E3 A3 C4 E4 A4 | F#2 C3 A3 C4 E4 A4 | Bb2 F3 A3 D4 F4 A4 | E2 B2 E3 A3 B3 E4 | A2 E3 A3 B3 C4 E4'
    ch = bars(I + AA + A2 + BB + EN); up = [0, 1, 2, 3, 4, 5, 4, 2]; dn = [0, 2, 3, 4, 5, 4, 3, 1]
    for i, c in enumerate(ch):
        t = i * bar; last = i == len(ch) - 1; hold = [n for n in c[:5] if not (i in (11, 18, 31) and n == 'A3') and not (last and n == 'B3')] # the choir leaves room where the tune leans on a half step
        fog(q, t, bar * (1.2 if last else 1), hold, .1 if i < 4 or 20 <= i < 28 else .07, .1 if i < 12 or i >= 28 else .085, i == 0)
        if last:
            for k, n in enumerate(c + ['B4', 'E5']): q.string(t + k * .14, n, .42 - k * .02, 'harp', -.3 + k * .1)
            break
        for k, j in enumerate(up if i % 2 == 0 else dn):
            n = c[j]
            if i in (11, 18, 31) and k >= 4 and n == 'A3': n = 'G#3'
            if i >= 2: q.string(t + k * spb / 2, n, (.5 if k == 0 else .36 + .06 * (k % 2 == 0)) * (.7 if 20 <= i < 28 else .6), 'harp', -.35 + .12 * j)
        if 12 <= i < 28: q.pad(t, bar, [midi(x) for x in (hold[1:3] if i == 18 else c[2:4])], .06 if i < 20 else .085, 'strings', .8, 1.1)
    box(q, 0, spb, 'E5:2 C5:2 | B4:3 E5:1 | r:1 E5:1 C5:2 | A4:3 r:1', .4)
    lute(q, 4 * bar, spb, 'E5:3 D5:.5 C5:.5 | A4:2 C5:1 B4:1 | G4:3 A4:.5 B4:.5 | D5:2 B4:2 | F5:2.5 E5:.5 D5:1 | C5:2 E5:2 | D5:2 F5:1 D5:1 | E5:3 r:1', 1)
    q.line(12 * bar, spb, tune('E5:2 A5:1.5 G5:.5 | E5:1 C5:3 | G4:1 C5:1 D5:2 | E5:1 D5:3 | F5:1.5 E5:.5 D5:1 C5:1 | A4:2 C5:2 | A4:1 B4:1 G#4:2 | A4:3 r:1'), 'flute', .125, .15)
    box(q, 12 * bar, spb, 'r:3 E5:1 | r:2 A4:1 C5:1 | r:4 | r:2 B4:1 D5:1 | r:4 | r:2 F5:1 C5:1 | r:4 | r:1 C5:1 E5:2', .26)
    q.line(20 * bar, spb, tune('A5:2 G5:1 F5:1 | G5:1.5 F5:.5 D5:2 | E5:1 G5:2 B4:1 | C5:3 B4:.5 C5:.5 | D5:1.5 E5:.5 F5:2 | E5:1 D5:1 B4:2 | C5:3 D5:1 | E5:3 r:1'), 'flute', .13, .15)
    q.line(20 * bar, spb, tune('C4:4 | B3:4 | G3:2 B3:2 | A3:4 | A3:2 D4:2 | B3:4 | C4:4 | B3:3 r:1'), 'bow', .105, -.2)
    box(q, 28 * bar, spb, 'E5:3 D5:.5 C5:.5 | A4:2 C5:1 B4:1 | D5:2 C5:1 A4:1 | B4:3 r:1 | E5:2 B4:2', .42); lute(q, 28 * bar, spb, 'E5:3 D5:.5 C5:.5 | A4:2 C5:1 B4:1 | D5:2 C5:1 A4:1 | B4:3 r:1', .5)
    return q, 'E'

def well():
    spb = .6; bar = 3 * spb; q = Mix(41 * bar + 6, 66)
    I = 'D3 A3 D4 F4 | D3 A3 D4 E4 | Bb2 F3 Db4 F4 | Bb2 F3 Db4 F4 |'
    A = 'D3 A3 D4 F4 | D3 A3 D4 E4 | Bb2 F3 Db4 F4 | Bb2 F3 Db4 F4 | D3 A3 D4 F4 | G2 D3 Bb3 E4 | Eb3 Bb3 D4 G4 | A2 E3 C#4 G4 |'
    A2 = 'D3 A3 D4 F4 | D3 A3 D4 E4 | Bb2 F3 Db4 F4 | Bb2 F3 Db4 F4 | D3 A3 D4 F4 | G2 D3 Bb3 D4 | A2 E3 C#4 G4 | D3 A3 D4 F4 |'
    B = 'F2 C3 A3 C4 | E2 C3 G3 C4 | D2 A2 F3 A3 | A2 E3 C4 E4 | Bb2 F3 A3 D4 | A2 F3 A3 C4 | G2 D3 Bb3 D4 | A2 E3 C#4 E4 |'
    ch = bars(I + A + A2 + B + A2 + I + 'D3 A3 D4 F4')
    for i, c in enumerate(ch):
        t = i * bar; warm = 20 <= i < 28; last = i == len(ch) - 1
        fog(q, t, bar, c, .09, .06 if warm else .11, i == 0)
        if last: q.string(t, 'D3', .5, 'dulcimer', -.2); q.string(t + .1, 'A3', .4, 'dulcimer', .1); break
        if warm:
            for b, k, v in ((0, 0, .7), (1, 2, .42), (1.5, 3, .36), (2, 2, .4), (2.5, 1, .34)): q.string(t + b * spb, c[k], v, 'lute', -.2)
        else: # the dulcimer turns round and round like a winch
            for b, k, v in ((0, 1, .42), (.5, 3, .26), (1, 2, .34), (1.5, 1, .24), (2, 3, .34), (2.5, 2, .24)): q.string(t + b * spb, c[k], v * .85, 'dulcimer', .3 - .15 * k)
        if i >= 4 and not warm: q.drum(t, .6); q.drum(t + .42 * spb, .34) # a slow heartbeat
    T = 'A4:1 D5:1 F5:1 | E5:2 D5:1 | Db5:2 F5:1 | Bb4:3 | A4:1 D5:1 F5:1 | G5:1.5 F5:.5 E5:1 | D5:1 Bb4:1 G4:1 | A4:2 C#5:1'
    T2 = 'A4:1 D5:1 F5:1 | E5:2 D5:1 | Db5:2 F5:1 | Bb4:3 | A4:1 D5:1 F5:1 | G5:1.5 F5:.5 D5:1 | C#5:1.5 D5:.5 E5:1 | D5:2.5 r:.5'
    low = lambda s: re.sub(r'([A-G][#b]?)(\d)', lambda m: m[1] + str(int(m[2]) - 1), s)
    q.line(4 * bar, spb, tune(low(T)), 'bow', .15, -.1)
    q.line(12 * bar, spb, tune(low(T2)), 'bow', .13, -.1); box(q, 12 * bar, spb, T2, .32)
    q.line(20 * bar, spb, tune('C5:1 F5:1 A5:1 | G5:2 E5:1 | F5:1.5 E5:.5 D5:1 | C5:1 E5:2 | D5:1 F5:1 A5:1 | A5:1.5 G5:.5 F5:1 | Bb4:1 D5:1 G5:1 | C#5:2.5 r:.5'), 'flute', .13, .15)
    q.line(28 * bar, spb, tune(T2), 'flute', .12, .2); q.line(28 * bar, spb, tune(low(T2)), 'bow', .11, -.2)
    box(q, 36 * bar, spb, 'A4:1 D5:1 F5:1 | E5:2 D5:1 | Db5:2 F5:1 | Bb4:3 | A4:3', .36)
    return q, 'F'
if __name__ == '__main__':
    for k, f, r in (('d', hearth_dark, 2.8), ('e', lantern_fog, 3.1), ('f', well, 3.2)):
        if len(sys.argv) > 1 and k not in sys.argv[1:]: continue
        q, n = f(); x = q.done(r); check(q, x, n); save(x, f'{OUT}/town-{k}.mp3')
