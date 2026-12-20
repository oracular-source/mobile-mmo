"""The Skeleton King's fight music, three looping drafts (owner, Dec 20 01:55: "draft ideas for the fight music ... those won't have
to be too long ... throw those on loop at like 1 or 2 minutes"). The crypt's own band (tools/music/inst_crypt.py: bone marimba,
tomb drum, gut bass, hollow pipes), faster and more driven than the crypt's song (cc2, F minor, 96 bpm). Bosses are "the place to go
crazy but matched to the fight": a steady beat to nod to, no off-beat confusion, no long held notes, nothing piercing, no heartbeat
(saved for Brother Iris). Each take is whole bars and loops: the last bar leads back into the first, and the reverb tail that rings
past the end is folded onto the start, so the restart is seamless.
  a Bone dance:   F minor, 132 bpm; four-on-the-floor tomb drum, bone marimba running eighths, G-flat over F; music box tune
  b Crowned dead: C minor, 120 bpm, half-time with busy drums; a saturated low bass riff, the tune answered by a low horn
  c Wings:        F minor, 140 bpm; tense pulse, tritone/diminished lines on pipes, quiet stuttered bone flutters for the bats
  c2 Wings:       owner Dec 20 02:12: "definitely C, but it's a bit too fast": the same at 126 bpm (python3 boss3.py c2)
  python3 tools/music/boss3.py [a b c]   -> out/music/bank/boss-king-<a|b|c>.mp3 (-29 LUFS)
"""
import os, sys, numpy as np
sys.path.insert(0, os.path.dirname(__file__))
import inst_crypt # adds the crypt instruments to bank.note
from bank import Mix, save, OUT, SR, lp, bp, R
from zone1 import num, tune, bars

DRUM = .4 # the tomb drum's level: low enough that the tune and the bones stay in front (the low end was 80% of the energy at 1)
BASS = .55 # the gut bass, likewise
def nums(txt): return [[num(x) for x in c] for c in bars(txt)]
def ch(*c): return ' | '.join(c)

class Song:
    """A small loop renderer: everything on an exact beat grid, bars counted from 0."""
    def __init__(s, bpm, beats, nbars, tail=3.):
        s.spb = 60 / bpm; s.bar = beats * s.spb; s.nbars = nbars; s.L = nbars * s.bar
        s.M = Mix(s.L + tail); s.B = Mix(s.L + tail) # B: the bass, kept apart so it can be saturated
    def T(s, b, beat=0.): return b * s.bar + beat * s.spb
    def line(s, b, txt, inst, vel, pan=0., rev=.3, shift=0, leg=.9, mix=None):
        t0 = s.T(b); k = 0.
        for n_, l in tune(txt):
            if n_: (mix or s.M).play(t0 + k * s.spb, inst, num(n_) + shift, l * s.spb * leg, vel * (1.1 if k % 2 == 0 else 1), pan, rev)
            k += l
    def render(s, room=1.4, sat=0.):
        x = s.M.done(room); b = s.B.done(.8)
        if sat: b = np.tanh(sat * b / (np.abs(b).max() + 1e-9)) * np.abs(b).max() / np.tanh(sat) # soft distortion on the bass only
        x = x + b
        from scipy.signal import butter, sosfilt
        x = np.stack([sosfilt(butter(2, 3400, 'low', fs=44100, output='sos'), c) for c in x]) # soft top end, nothing piercing
        n = int(round(s.L * 44100)); y = x[:, :n].copy(); tl = x[:, n:] # fold the ringing tail onto the start: a seamless loop
        y[:, :tl.shape[1]] += tl[:, :n]; return y

def drums_four(S, b, v=1., fill=False): # tomb drum on every beat, hand drum on 2 and 4, soft knocks on the off-beats
    for k in range(4):
        S.M.play(S.T(b, k), 'tombdrum', 29, .3, DRUM * v * (.9 if k % 2 == 0 else .7), 0, .15)
        if k % 2: S.M.play(S.T(b, k), 'frame', 0, .3, v * .5, .1, .2)
        S.M.play(S.T(b, k + .5), 'softtick', 0, .1, v * .28, (-.3, .3)[k % 2], .1)
    if fill: [S.M.play(S.T(b, 3 + j / 4), 'tombdrum', 31 + j, .2, DRUM * v * (.45 + .1 * j), 0, .15) for j in range(4)]

def marimba(S, b, c, v=.32, pan=-.35): # running eighths up and back through the chord, an octave up
    hi = [m + 12 for m in c[1:]] + [c[1] + 24]
    for k, j in enumerate((0, 1, 2, 3, 2, 1, 2, 1)): S.M.play(S.T(b, k / 2), 'bonemar', hi[j], S.spb * .45, v * (1.2 if k == 0 else 1), pan, .25)

def bass8(S, b, c, v=.5, pat=(0, 0, 12, 0, 0, 12, 0, 7)): # driving gut bass in eighths: root, octave pops, the fifth to lead on
    r = c[0] - (12 if c[0] >= 41 else 0)
    for k, d in enumerate(pat): S.B.play(S.T(b, k / 2), 'gutbass', r + d, S.spb * .42, BASS * v * (1 if k % 2 == 0 else .7), -.1, .15)

def pipes(S, b, c, v=.16, beats=(0, 2), dur=1.4): # short pipe chords, never held
    for k in beats: [S.M.play(S.T(b, k), 'hollowpipe', m, S.spb * dur, v, .3, .35) for m in c[1:4]]

# ---------------------------------------------------------------- A: Bone dance
Fm, Gb, Db, Bbm, C7, Ab = 'F2 C3 F3 Ab3', 'Gb2 Db3 Gb3 Bb3', 'Db3 Ab3 Db4 F4', 'Bb2 F3 Bb3 Db4', 'C3 G3 Bb3 E4', 'Ab2 Eb3 Ab3 C4'
def take_a():
    S = Song(132, 4, 40)
    A = nums(ch(Fm, Fm, Gb, Gb, Db, Bbm, C7, C7))
    I = nums(ch(Fm, Gb, Fm, C7))
    T1 = 'F5:1 Ab5:1 G5:.5 F5:.5 C5:1 | Eb5:1 F5:1 C5:2 | Gb5:1 F5:1 Db5:1 Bb4:1 | Db5:1 Eb5:1 F5:2 | Ab5:1 F5:1 Db5:1 F5:1 | Bb5:1 Ab5:.5 F5:.5 Db5:2 | C5:1 E5:1 G5:1 Bb5:1 | Ab5:1 G5:1 E5:1 C5:1'
    T2 = 'C6:1 Ab5:1 F5:1 C5:1 | Eb5:1 F5:1 Ab5:2 | Bb5:1 Gb5:1 Db5:1 Bb4:1 | Db5:1 F5:1 Gb5:2 | F5:1 Ab5:1 Db5:1 F5:1 | Db5:1 F5:.5 Db5:.5 Bb4:2 | E5:1 G5:1 Bb5:1 G5:1 | E5:1 C5:1 E5:1 G5:1'
    RIFF = 'F4:.5 F4:.5 Gb4:1 F4:1 r:1 | F4:.5 F4:.5 Ab4:1 Gb4:1 r:1 | F4:.5 F4:.5 Gb4:1 F4:1 r:1 | E4:.5 G4:.5 Bb4:1 C5:1 r:1'
    b = 0
    for i in range(8): # 1. the groove, 8 bars: bones, bass, drums; pipes stab in on the second four
        c = I[i % 4]; drums_four(S, b + i, .9, i == 7); marimba(S, b + i, c); bass8(S, b + i, c, .5)
        if i >= 4: pipes(S, b + i, c, .12)
    b += 8
    for half, TT in ((0, T1), (1, T2)): # 2. the tune, 16 bars: music box, the pipes doubling it an octave down the second time
        for i, c in enumerate(A):
            drums_four(S, b + i, 1., i == 7); marimba(S, b + i, c, .26); bass8(S, b + i, c, .52); pipes(S, b + i, c, .1, (0, 2), .9)
        S.line(b, TT, 'softbox', .5, .1)
        if half: S.line(b, TT, 'hollowpipe', .3, -.2, .3, -12)
        b += 8
    for i in range(8): # 3. the break, 8 bars: the pipes' riff over G-flat and F, the bones answering it, drums never stop
        c = I[i % 4]; drums_four(S, b + i, .95, i == 7); bass8(S, b + i, c, .55, (0, 0, 0, 12, 0, 0, 1, 0))
        if i % 2: marimba(S, b + i, c, .3, .35)
    S.line(b, RIFF, 'hollowpipe', .5, -.15, .3); S.line(b + 4, RIFF, 'hollowpipe', .5, -.15, .3); S.line(b + 4, RIFF, 'softbox', .32, .2, .3, 12)
    b += 8
    for i, c in enumerate(A): # 4. the tune again, fullest: music box with the bones playing it too; the last bar's fill leads back to the groove
        drums_four(S, b + i, 1., i == 7); marimba(S, b + i, c, .2, .4); bass8(S, b + i, c, .55); pipes(S, b + i, c, .12)
    S.line(b, T1, 'softbox', .5, .1); S.line(b, T1, 'bonemar', .32, -.25, .25, -12)
    return S.render(1.3)

# ---------------------------------------------------------------- B: Crowned dead
Cm, Dbx, Abm, G7, Fm2, Eb = 'C2 G2 C3 Eb3', 'Db2 Ab2 Db3 F3', 'Ab1 Eb2 Ab2 C3', 'G1 D2 B2 F3', 'F2 C3 F3 Ab3', 'Eb2 Bb2 Eb3 G3'
def drums_half(S, b, v=1., fill=False): # half-time: the big drum on 1 (and a push before 3), the hand drum hard on 3, busy knocks
    S.M.play(S.T(b, 0), 'tombdrum', 27, .4, DRUM * v, 0, .2); S.M.play(S.T(b, 1.5), 'tombdrum', 29, .3, DRUM * v * .55, 0, .15)
    S.M.play(S.T(b, 2), 'frame', 0, .3, v * .8, 0, .3); S.M.play(S.T(b, 2), 'tombdrum', 33, .3, DRUM * v * .6, 0, .2)
    S.M.play(S.T(b, 3.5), 'tombdrum', 29, .25, DRUM * v * .45, 0, .15)
    for k in range(8): S.M.play(S.T(b, k / 2), 'softtick', 0, .1, v * (.3 if k % 2 else .2), (.25, -.25)[k % 2], .1)
    if fill: [S.M.play(S.T(b, 2.5 + j / 4), 'frame', 0, .15, v * (.3 + .08 * j), 0, .2) for j in range(6)]
def take_b():
    S = Song(120, 4, 36)
    RIFF = ['C2:.75 C2:.25 Eb2:.5 C2:.5 Db2:1 C2:1', 'C2:.75 C2:.25 G2:.5 F2:.5 Eb2:1 Db2:1'] # a two-bar riff, the low end of the fight
    RIFF2 = ['Ab1:.75 Ab1:.25 C2:.5 Ab1:.5 G1:1 Ab1:1', 'G1:.75 G1:.25 B1:.5 D2:.5 F2:1 G2:1']
    A = nums(ch(Cm, Dbx, Cm, Dbx, Abm, Dbx, G7, G7))
    T1 = 'G5:1 Eb5:1 C5:2 | Db5:1 F5:1 Ab5:2 | G5:1 F5:.5 Eb5:.5 C5:2 | Db5:2 r:2 | Eb5:1 C5:1 Ab4:2 | F5:1 Ab5:1 Db5:2 | B4:1 D5:1 F5:2 | G5:2 r:2'
    T2 = 'C6:1 G5:1 Eb5:2 | F5:1 Db5:1 Ab5:2 | G5:1 Eb5:.5 F5:.5 G5:2 | Ab5:2 r:2 | Eb5:1 Ab5:1 C6:2 | Ab5:1 F5:1 Db5:2 | D5:1 F5:1 B5:2 | G5:2 r:2'
    ANS = 'r:4 | r:4 | r:4 | r:2 Db4:.5 C4:.5 Ab3:1 | r:4 | r:4 | r:4 | r:2 G3:.5 Ab3:.5 B3:1' # the horn answers in the tune's gaps
    HORNR = 'C4:1 C4:.5 Eb4:.5 G4:2 | Ab4:1 G4:.5 F4:.5 Db4:2 | C4:1 C4:.5 Eb4:.5 G4:1 Ab4:1 | B3:1 D4:1 F4:1 G4:1'
    def low(b, riff, v=.45): # quieter than A and C's bass: saturation makes it read louder
        for i in range(2): S.line(b + i, riff[i], 'gutbass', BASS * v, -.05, .1, 0, .85, S.B)
    b = 0
    for i in range(4): # 1. the riff alone with the drums, 4 bars
        drums_half(S, b + i, .9, i == 3);
        if i % 2 == 0: low(b + i, RIFF)
    b += 4
    for TT in (T1, T2): # 2. the tune twice, 16 bars: music box over pipe chords, the horn answering, the riff underneath
        for i, c in enumerate(A):
            drums_half(S, b + i, 1., i == 7); pipes(S, b + i, c, .15, (0, 2), 1.5)
            if i % 2 == 0: low(b + i, RIFF if i < 4 else RIFF2)
        S.line(b, TT, 'softbox', .5, .1); S.line(b, ANS, 'horn', .34, -.3, .35, 0)
        if TT is T2: S.line(b, TT, 'bonemar', .2, -.3, .25, -12)
        b += 8
    for i in range(8): # 3. the march, 8 bars: the horn takes a riff of its own, bones in eighths, the riff stays
        drums_half(S, b + i, 1., i == 7);
        if i % 2 == 0: low(b + i, RIFF if i < 4 else RIFF2)
        marimba(S, b + i, nums(ch(Cm, Dbx, Cm, G7))[i % 4], .2, .35)
    S.line(b, HORNR, 'horn', .4, -.15, .35); S.line(b + 4, HORNR, 'horn', .4, -.15, .35); S.line(b + 4, HORNR, 'hollowpipe', .26, .25, .3, 12)
    b += 8
    for i, c in enumerate(A): # 4. the tune's first half once more, 8 bars; ends on G, which pulls back to the riff's C
        drums_half(S, b + i, 1., i == 7); pipes(S, b + i, c, .16, (0, 2), 1.5)
        if i % 2 == 0: low(b + i, RIFF if i < 4 else RIFF2)
    S.line(b, T1, 'softbox', .5, .1); S.line(b, ANS, 'horn', .36, -.3, .35)
    return S.render(1.5, sat=2.2)

# ---------------------------------------------------------------- C: Wings
Bd, Gb3, Db3, C3x = 'B2 F3 Ab3 D4', 'Gb2 Db3 Gb3 Bb3', 'Db3 Ab3 Db4 F4', 'C3 G3 Bb3 E4'
def drums_drive(S, b, v=1., fill=False): # a real groove: big drum on 1, the "and" of 2 and 3; hand drum on 2 and 4; knocks in sixteenths
    for k, a in ((0, 1.), (1.5, .6), (2, .85)): S.M.play(S.T(b, k), 'tombdrum', 30, .3, DRUM * v * a, 0, .15)
    for k in (1, 3): S.M.play(S.T(b, k), 'frame', 0, .3, v * .6, -.05, .25)
    for k in range(16): S.M.play(S.T(b, k / 4), 'softtick', 0, .08, v * (.24 if k % 4 == 0 else .12 if k % 2 == 0 else .07), (.3, -.3)[k % 2], .1)
    if fill: [S.M.play(S.T(b, 3 + j / 4), 'tombdrum', 30 + 2 * j, .2, DRUM * v * (.4 + .1 * j), 0, .15) for j in range(4)]
def bats(S, b, beat, v=.11): # a bat: a quick stutter of bone knocks, falling, panned across (kept quiet, under 2 kHz)
    pan = R.uniform(-.8, .8); m0 = int(R.integers(74, 80))
    for j in range(5): S.M.play(S.T(b, beat) + j * S.spb / 8, 'bonemar', m0 - j * 2, .05, v * (1 - j * .15), pan + j * .08 * np.sign(-pan), .4)
def wings(S, b, v=.05): # wing flutter: soft filtered noise beating 18 times a second for half a beat, mid range only
    n = int(S.spb * .5 * SR); t = np.arange(n) / SR; x = bp(R.normal(0, 1, n), 300, 1400) * (.5 + .5 * np.sin(2 * np.pi * 18 * t)) * np.sin(np.pi * t / t[-1])
    i = int(S.T(b, 3.5) * SR); p = R.uniform(-.6, .6); g = np.array([np.cos((p + 1) * np.pi / 4), np.sin((p + 1) * np.pi / 4)])[:, None]
    S.M.dry[:, i:i + n] += g * x * v; S.M.wet[:, i:i + n] += g * x * v * .5
def take_c(bpm=140):
    S = Song(bpm, 4, 44)
    A = nums(ch(Fm, Bd, Fm, Gb3, Fm, Bd, Db3, C3x))
    I = nums(ch(Fm, Bd, Fm, C3x))
    T1 = 'C5:.5 B4:.5 C5:1 F5:1 Ab5:1 | B5:1 Ab5:1 F5:1 D5:1 | C5:.5 Db5:.5 F5:1 Ab5:2 | Gb5:1 F5:1 Db5:1 Bb4:1 | C5:.5 B4:.5 C5:1 Ab5:1 F5:1 | D5:1 F5:1 B5:2 | Ab5:1 F5:1 Db5:1 C5:1 | E5:1 G5:1 Bb5:1 C6:1'
    T2 = 'F5:1 C5:1 F5:1 Ab5:1 | Ab5:1 F5:1 D5:1 B4:1 | C5:1 F5:1 Ab5:.5 G5:.5 F5:1 | Gb5:1 Db5:1 Bb4:2 | C6:1 Ab5:1 F5:1 C5:1 | D5:1 F5:1 Ab5:1 B5:1 | Db6:1 Ab5:1 F5:1 Db5:1 | C5:1 E5:1 G5:1 Bb5:1'
    PULSE = (0, 12, 0, 12, 0, 12, 6, 7) # the octave pulse, a tritone just before the turn
    b = 0
    for i in range(4): # 1. the pulse with bats overhead, 4 bars
        c = I[i]; drums_drive(S, b + i, .85, i == 3); bass8(S, b + i, c, .5, PULSE); bats(S, b + i, 2.5, .09)
        if i >= 2: marimba(S, b + i, c, .22)
    b += 4
    for TT, dbl in ((T1, 'hollowpipe'), (T2, 'bonemar')): # 2. the tune twice, 16 bars: pipes lead (diminished turns), music box over them
        for i, c in enumerate(A):
            drums_drive(S, b + i, 1., i == 7); bass8(S, b + i, c, .52, PULSE); marimba(S, b + i, c, .18, .4)
            if i % 2 == 1: bats(S, b + i, 3.5, .08)
        S.line(b, TT, 'hollowpipe', .46, -.15, .3, -12); S.line(b, TT, 'softbox', .4, .15, .3)
        if dbl == 'bonemar': S.line(b, TT, 'bonemar', .22, .35, .25, -12)
        b += 8
    for i in range(8): # 3. the swarm, 8 bars: the drums stay, the bones stutter like wings, the bass climbs by half steps
        c = I[i % 4]; drums_drive(S, b + i, .95, i == 7); bass8(S, b + i, [c[0] + (i // 2)] + c[1:], .55, (0, 0, 12, 0, 0, 12, 0, 6))
        bats(S, b + i, 1.5, .11); bats(S, b + i, 3.5, .1); wings(S, b + i, .05)
        pipes(S, b + i, [x + (i // 2) for x in c], .13, (0, 2), .8)
    S.line(b, 'C5:1 B4:1 r:2 | Db5:1 C5:1 r:2 | D5:1 Db5:1 r:2 | Eb5:1 D5:1 r:2 | F5:.5 E5:.5 F5:1 B5:2 | F5:.5 E5:.5 F5:1 B5:2 | Ab5:1 F5:1 D5:1 B4:1 | C5:1 E5:1 G5:1 Bb5:1', 'softbox', .42, .1, .3)
    b += 8
    for TT in (T1, T2): # 4. the tune twice more, fullest; ends on C, which pulls straight back into the pulse's F
        for i, c in enumerate(A):
            drums_drive(S, b + i, 1., i == 7); bass8(S, b + i, c, .55, PULSE); marimba(S, b + i, c, .2, .4); pipes(S, b + i, c, .1, (0, 2), .8)
            if i % 2 == 1: bats(S, b + i, 3.5, .08)
        S.line(b, TT, 'hollowpipe', .46, -.15, .3, -12); S.line(b, TT, 'softbox', .42, .15, .3)
        b += 8
    assert b == S.nbars
    return S.render(1.3)

def check(x, name):
    from scipy.signal import butter, sosfilt
    m = x.mean(0); hi = sosfilt(butter(4, 4000, 'high', fs=44100, output='sos'), m)
    rms = lambda y: 20 * np.log10(np.sqrt((y ** 2).mean()) + 1e-12); h = int(.5 * 44100)
    print(f'{name}: {x.shape[1] / 44100:.1f} s, energy above 4 kHz {100 * (hi ** 2).sum() / (m ** 2).sum():.3f}%, '
          f'seam end {rms(x[:, -h:]):.1f} dB vs start {rms(x[:, :h]):.1f} dB')

if __name__ == '__main__':
    for k in sys.argv[1:] or 'abc':
        x = {'a': take_a, 'b': take_b, 'c': take_c, 'c2': lambda: take_c(126)}[k](); check(x, k)
        save(x, f'{OUT}/boss-king-{k}.mp3', -29)
