"""Brother Iris's fight music, three scary directions, each in two phases (MUS13; owner Dec 20 02:13: "make the Brother Iris's fight
more intense, actually scary ... he's a pretty scary character ... make it fucking scary ... I think it's fun to be dynamic").
The heartbeat is his and only his (saved for him since Dec 16). Dungeon 1's own band (tools/music/inst_dungeon.py: sunken keys, low bow,
clay pot, rusty tap) with the crypt's tomb drum and a few voices of his own written here:
  heart   the heartbeat: a soft, deep thump, lowpassed, no click; played as lub-dub (two thumps 0.17 s apart, the second softer)
  chant   a hollow monk's voice: short sung syllables (ah / oh / oo) built from vowel shapes, never held
  chantw  the same voice warped: tape drift that sags and wobbles, a little distortion (phase 2 of C)
  swell   a bowed swell that rises into the next downbeat, distorted and lowpassed (a screech with the edges filed off)
  whisper a breathy, wordless whisper: shaped noise, short, quiet, panned wide
Each phase is whole bars and loops on its own (Song from boss3.py: the reverb tail is folded onto the start). Phase 2 is phase 1 with
layers added, the same key, tempo and bar count, so the game can crossfade 1 -> 2 at the same spot in the bar. Phase 2 is saved
2.5 dB louder than phase 1 (-26.5 vs -29 LUFS): a step up, not a blast.
  A The Eye:        D minor, 84 bpm half-time; lub-dub on 1 and 3 (every beat in phase 2), a half-step creeping low bow, sunken keys;
                    phase 2 adds a low hollow choir, distorted tomb drums, swells into each section, whispers
  B Four Sleeves:   E minor, 110 bpm; tom on every beat with clay-pot eighths, a distorted tritone riff, the heartbeat on each bar's 1;
                    phase 2 doubles the drums, heartbeat on 1 and 3, a soft screeching swell every two bars, shouted chant hits
  C Hollow Mass:    G minor, 96 bpm; a monk's chant in short stabs, a corrupted music-box lullaby above, the heartbeat under;
                    phase 2 the chant warps (tape drift, distortion), the drums go full, whispers in the break
  python3 tools/music/boss_iris.py [a b c]   -> out/music/bank/boss-iris-<a|b|c><1|2>.mp3
"""
import os, sys, numpy as np
sys.path.insert(0, os.path.dirname(__file__))
import bank, inst_dungeon # inst_dungeon adds sunkkeys/lowbow/claypot/rusttap; boss3 adds the crypt band
from bank import Mix, save, OUT, SR, hz, lp, bp, R
from boss3 import Song, num, tune

def _gate(t, dur, rel=.12): return np.clip((dur + rel - t) / rel, 0, 1) ** 2

HEART = .55 # felt more than heard: at 1.6 the low end was 75-90% of the energy and buried the tune
DRUMS = .6 # the drum mix's level against the band
def _heart(f, dur, vel): # one thump: a low sine that drops a little in pitch, a padded body, a 4 ms rise so it never clicks
    n = int(.5 * SR); t = np.arange(n) / SR
    fr = f * (1 + .35 * np.exp(-t / .025))
    x = np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t / .11) + .35 * lp(R.normal(0, 1, n), 160) * np.exp(-t / .03)
    return lp(lp(x * np.minimum(1, t / .004), 180), 260) * vel * HEART

VOW = dict(ah=((730, 1, 90), (1090, .5, 110), (2440, .12, 160)), oh=((500, 1, 80), (850, .45, 100), (2600, .08, 160)),
           oo=((330, 1, 70), (750, .3, 90), (2400, .05, 160)))
def _voice(f, dur, vel, vowel, warp=False):
    n = int((dur + .25) * SR); t = np.arange(n) / SR; p = R.uniform(0, 6.3)
    drift = 1 + .003 * np.sin(2 * np.pi * 5.2 * t + p) # a singer's small vibrato
    if warp: drift *= 1 + .014 * np.sin(2 * np.pi * .9 * t + p) - .025 * np.clip(t / max(dur, .1), 0, 1) ** 2 # tape wobble, sagging
    ph = np.cumsum(f * drift) / SR; x = np.zeros(n)
    for k in range(1, int(3000 / f) + 1): # each harmonic as loud as the vowel's shape lets it be: a voice, not a synth
        a = sum(g * np.exp(-((k * f - F) / B) ** 2) for F, g, B in VOW[vowel]) + .02 / k
        x += a * np.sin(2 * np.pi * k * ph)
    x += bp(R.normal(0, 1, n), 400, 1800) * .04 # breath
    a = min(.06, dur * .3); e = np.minimum(1, t / a) * (.75 + .25 * np.exp(-t / .2)) * _gate(t, dur, .14)
    y = x * e
    if warp: y = np.tanh(2.4 * y / (np.abs(y).max() + 1e-9)) * np.abs(y).max() * .8
    return lp(y, 2400) * vel * .5

def _swell(f, dur, vel): # rises over its whole length into the next downbeat, then stops (never held past its time)
    n = int((dur + .2) * SR); t = np.arange(n) / SR
    saw = sum(np.sin(2 * np.pi * np.cumsum(f * k * (1 + .004 * np.sin(2 * np.pi * 6 * t) + .003 * j)) / SR) / k for k in range(1, 14) for j in (-1, 1)) / 2
    e = np.clip(t / dur, 0, 1) ** 2.2 * _gate(t, dur, .08)
    y = np.tanh(3 * saw * e) * e
    return lp(lp(y, 1300), 1800) * vel * .45

def _whisper(f, dur, vel): # breathy noise through two moving vowel shapes; no words
    n = int((dur + .2) * SR); t = np.arange(n) / SR; z = R.normal(0, 1, n)
    x = bp(z, 500, 1100) * (.5 + .5 * np.sin(2 * np.pi * 3.1 * t)) + bp(z, 1300, 2600) * .5 * (.5 + .5 * np.sin(2 * np.pi * 4.3 * t + 1))
    e = np.sin(np.pi * np.clip(t / (dur + .2), 0, 1)) ** 2
    return lp(x * e, 2800) * vel * .5

NEW = dict(heart=_heart, swell=_swell, whisper=_whisper)
_old = bank.note
def note(inst, m, dur, vel=.7):
    if inst in NEW: return NEW[inst](hz(m), dur, vel)
    if inst.startswith('chant'): # chant-ah, chantw-oo, ...
        kind, vowel = (inst.split('-') + ['ah'])[:2]; return _voice(hz(m), dur, vel, vowel, kind == 'chantw')
    return _old(inst, m, dur, vel)
bank.note = note

class Fight(Song):
    """Song with a third mix for the drums, so phase 2 can distort them without touching the rest."""
    def __init__(s, bpm, beats, nbars, tail=3.):
        super().__init__(bpm, beats, nbars, tail); s.D = Mix(s.L + tail)
    def render(s, room=1.4, sat=0., dsat=0.):
        d = s.D.done(.9)
        if dsat: d = np.tanh(dsat * d / (np.abs(d).max() + 1e-9)) * np.abs(d).max() / np.tanh(dsat)
        d = d * DRUMS; y = super().render(room, sat)
        from scipy.signal import butter, sosfilt
        d = np.stack([sosfilt(butter(2, 3400, 'low', fs=44100, output='sos'), c) for c in d])
        n = y.shape[1]; out = d[:, :n].copy(); out[:, :d.shape[1] - n] += d[:, n:]; return y + out

def heart(S, b, beat, v=1., mix=None): # lub-dub
    t = S.T(b, beat); (mix or S.D).play(t, 'heart', 31, .3, v, 0, .12); (mix or S.D).play(t + .17, 'heart', 34, .3, v * .62, 0, .12)
def chord(c): return [num(x) for x in c.split()]
def lead_in(S, b, root, nxt): # the low bow's last note of a bar: a half step from the next bar's root, so the bass creeps
    return nxt - 1 if nxt > root else nxt + 1 if nxt < root else root + 1
def stabs(S, b, c, inst, beats, vel, dur=1., pan=.25, rev=.35, mix=None):
    for k in beats: [(mix or S.M).play(S.T(b, k), inst, m, S.spb * dur, vel, pan * (1 if i % 2 else -1), rev) for i, m in enumerate(c)]
def swell_into(S, b, c, v, beats=2): # starts `beats` before the end of bar b and rises into bar b+1
    for i, m in enumerate(c[:2]): S.M.play(S.T(b, 4 - beats), 'swell', m, S.spb * beats, v, (-.4, .4)[i], .3)
def chant_line(S, b, top, c, inst, vel, dur=.75, vowels=('ah', 'oh', 'ah', 'oo')):
    """A homophonic chant: the top voice sings `top` (one note per beat, 'r' rests), two lower voices on the chord's notes beneath."""
    pcs = {m % 12 for m in c}; k = 0.
    for n_, l in tune(top):
        if n_:
            m = num(n_); low = [x for x in range(m - 9, m - 2) if x % 12 in pcs]; v = vowels[int(k) % len(vowels)]
            voices = [m] + ([max(low)] if low else []) + [c[0] + 12 if c[0] < 48 else c[0]]
            for j, x in enumerate(voices): S.M.play(S.T(b, k), f'{inst}-{v}', x, S.spb * dur * l, vel * (1, .8, .75)[j], (0, -.3, .3)[j], .4)
        k += l

# ---------------------------------------------------------------- A: The Eye
def take_a(p):
    S = Fight(84, 4, 24)
    CH = [chord(c) for c in ('D2 F3 A3 D4', 'Eb2 G3 Bb3 Eb4', 'D2 F3 A3 D4', 'C#2 E3 G3 Bb3', 'Bb1 F3 Bb3 D4', 'B1 D3 F3 B3', 'A1 E3 A3 C#4', 'A1 G3 Bb3 C#4')]
    T1 = 'A4:1 D5:1 F5:1 E5:1 | Eb5:2 D5:1 Bb4:1 | A4:1 D5:1 F5:1 A5:1 | G5:2 E5:1 C#5:1 | D5:1 F5:1 Bb5:1 A5:1 | F5:1 D5:1 B4:2 | C#5:1 E5:1 A5:1 G5:1 | G5:1 E5:1 C#5:1 Bb4:1'
    EYE = 'A4:2 Bb4:2 | A4:2 Bb4:2 | A4:1 Bb4:1 A4:1 G#4:1 | A4:2 Bb4:2' # the eye: two notes a half step apart, looking back and forth
    for b in range(24):
        i = b % 8; c = CH[i]; nxt = CH[(i + 1) % 8][0]
        # the heartbeat is the kick: on 1 and 3, then on every beat in phase 2 (faster, louder)
        for k in ((0, 2) if p == 1 else (0, 1, 2, 3)): heart(S, b, k, (1. if k % 2 == 0 else .8) * (1 if p == 1 else 1.15))
        S.D.play(S.T(b, 2), 'frame', 0, .3, .32 if p == 1 else .5, 0, .3) # the half-time backbeat on 3
        for k in range(4): S.D.play(S.T(b, k), 'softtick', 0, .1, .14 if k % 2 else .2, (.25, -.25)[k % 2], .1)
        if p == 2:
            for k in (0, 2): S.D.play(S.T(b, k), 'tombdrum', 27 if k == 0 else 29, .4, .5, 0, .2)
            for k in range(8): S.D.play(S.T(b, k / 2), 'rusttap', 62 + (5 if k % 4 == 3 else 0), .1, .18 if k % 2 == 0 else .1, (.4, -.4)[k % 2], .15)
        if i == 7: [S.D.play(S.T(b, 3 + j / 4), 'tombdrum', 29 + j, .2, (.3 + .07 * j) * (.8 if p == 1 else 1.2), 0, .15) for j in range(4)]
        # the low bow creeps: root, root, root, then a half step from where it goes next
        r = c[0] + 12
        for k, m in enumerate((r, r, r, lead_in(S, b, c[0], nxt) + 12)): S.B.play(S.T(b, k), 'lowbow', m, S.spb * .85, .42 if k == 0 else .32, -.1, .2)
        stabs(S, b, c[1:], 'sunkkeys', (0, 2), .1, 1.3, .3) # the drowned keys' chords, on 1 and 3, never held
        if p == 2:
            stabs(S, b, [m - 12 if m > 57 else m for m in c[1:4]], 'chant-oo' if b % 2 == 0 else 'chant-oh', (0, 2), .14, 1.8, .3) # a low hollow choir
    for sec in range(3):
        b0 = sec * 8
        if sec == 0: S.line(b0, T1, 'sunkkeys', .36, .1, .35)
        if sec == 1:
            S.line(b0, T1, 'lowbow', .3, -.15, .35, -12); S.line(b0, T1, 'sunkkeys', .2, .2, .35)
            if p == 2: S.line(b0, T1, 'chant-oo', .2, 0, .4, -12, .8)
        if sec == 2:
            S.line(b0, EYE, 'lowbow', .34, -.1, .35, -12); S.line(b0, EYE, 'sunkkeys', .22, .25, .4)
            S.line(b0 + 4, ' | '.join(T1.split(' | ')[4:]), 'sunkkeys', .36, .1, .35)
            S.line(b0 + 4, ' | '.join(T1.split(' | ')[4:]), 'lowbow', .24, -.2, .35, -12)
            if p == 2: S.line(b0, EYE, 'chantw-oo', .2, 0, .4, -12, .9)
    if p == 2:
        for b in (7, 15, 23): swell_into(S, b, [CH[0][1], CH[0][2]], .32)
        for b in (4, 12, 18, 21): S.M.play(S.T(b, 2), 'whisper', 60, S.spb * 1.6, .35, R.uniform(-.8, .8), .5)
    return S.render(1.5, sat=.8 if p == 1 else 1.8, dsat=0 if p == 1 else 1.6)

# ---------------------------------------------------------------- B: Four Sleeves
def take_b(p):
    S = Fight(110, 4, 32)
    CH = [chord(c) for c in ('E2 G3 B3 E4', 'E2 G3 B3 E4', 'Bb1 F3 Bb3 D4', 'A1 E3 A3 C4', 'E2 G3 B3 E4', 'C2 G3 C4 E4', 'Bb1 F3 Bb3 D4', 'B1 F#3 A3 D#4')]
    T = 'E4:1 G4:1 B4:1 Bb4:1 | A4:1 G4:1 E4:2 | F4:1 Bb4:1 D5:1 F5:1 | E5:1 C5:1 A4:2 | B4:1 G4:1 E4:1 G4:1 | C5:1 E5:1 G5:2 | F5:1 D5:1 Bb4:1 F4:1 | B4:1 A4:1 F#4:1 D#4:1'
    SLV = 'E4:.5 E4:.5 r:1 Bb4:.5 Bb4:.5 r:1 | E5:.5 E5:.5 r:1 Bb4:.5 Bb4:.5 r:1' # the four sleeves: four strikes, left, right, left, right
    RA = (0, 0, 3, 0, 6, None, 5, 3); RB = (0, 0, 3, 0, 1, None, 0, -1) # eighths; None = the note before rings on (the tritone hit)
    for b in range(32):
        i = b % 8; c = CH[i]; r = c[0] + (12 if c[0] < 40 else 0)
        heart(S, b, 0, 1.05 if p == 1 else 1.2)
        if p == 2: heart(S, b, 2, 1.)
        for k in range(4): S.D.play(S.T(b, k), 'tombdrum', 31 if k else 28, .3, (.5 if k else .62) * (1 if p == 1 else 1.15), 0, .15)
        for k in (1, 3): S.D.play(S.T(b, k), 'frame', 0, .3, .55 if p == 1 else .75, 0, .25)
        for k in (0, .5, 1, 2, 2.5, 3): S.D.play(S.T(b, k), 'claypot', 40 + (7 if k in (1, 3) else 0), .3, .3 if k % 1 == 0 else .2, (-.3, .3)[int(k * 2) % 2], .15)
        if p == 2: # doubled: the tomb drum in eighths, rusty taps in sixteenths, a clay-pot run into every second bar
            for k in range(4): S.D.play(S.T(b, k + .5), 'tombdrum', 33, .2, .3, 0, .12)
            for k in range(16): S.D.play(S.T(b, k / 4), 'rusttap', 64, .06, .12 if k % 4 == 0 else .06, (.45, -.45)[k % 2], .1)
            if b % 2: [S.D.play(S.T(b, 3 + j / 4), 'claypot', 43 + 2 * j, .2, .3 + .06 * j, 0, .15) for j in range(4)]
        if p == 1 and i == 7: [S.D.play(S.T(b, 3 + j / 4), 'claypot', 43 + 2 * j, .2, .3 + .06 * j, 0, .15) for j in range(4)]
        pat = RA if b % 2 == 0 else RB; k = 0
        while k < 8: # the distorted riff, low bow and gut bass together
            l = 2 if k + 1 < 8 and pat[k + 1] is None else 1
            for inst, v in (('gutbass', .5), ('lowbow', .26)): S.B.play(S.T(b, k / 2), inst, r + pat[k], S.spb * .5 * l * .85, v, -.05, .12)
            k += l
    for sec in range(4):
        b0 = sec * 8
        if sec == 1: S.line(b0, T, 'lowbow', .34, -.15, .35, -12)
        if sec == 2: S.line(b0, T, 'sunkkeys', .34, .15, .35); S.line(b0, T, 'lowbow', .22, -.2, .35, -12)
        if sec in (0, 3):
            for j in range(0, 8, 2): S.line(b0 + j, SLV, 'sunkkeys', .3, (-.5, .5)[(j // 2) % 2], .3, (CH[j][0] - 40 + 6) % 12 - 6)
        if sec == 3: S.line(b0 + 4, ' | '.join(T.split(' | ')[4:]), 'lowbow', .32, -.15, .35, -12)
        for b in range(b0, b0 + 8): stabs(S, b, CH[b % 8][1:], 'sunkkeys', (0,), .09, 1.5, .3)
    if p == 2:
        for b in range(1, 32, 2): swell_into(S, b, [CH[(b + 1) % 8][2] + 12, CH[(b + 1) % 8][3] + 12], .2, 2) # the soft screech, into each pair
        for b in range(0, 32, 2): chant_line(S, b, 'E3:1 r:3', CH[b % 8], 'chantw', .2, .45, ('ah',)) # a shouted "hah" on each pair's 1
    return S.render(1.3, sat=2.4 if p == 1 else 3.2, dsat=0 if p == 1 else 1.8)

# ---------------------------------------------------------------- C: Hollow Mass
def take_c(p):
    S = Fight(96, 4, 28)
    CH = [chord(c) for c in ('G2 D3 G3 Bb3', 'G2 D3 G3 Bb3', 'Eb2 Bb2 Eb3 G3', 'D2 A2 D3 F#3', 'G2 D3 G3 Bb3', 'Ab2 Eb3 Ab3 C4', 'C2 G2 C3 Eb3', 'D2 A2 C3 F#3')]
    MASS = ['G4:1 G4:1 A4:1 r:1', 'Bb4:1 A4:1 G4:1 r:1', 'G4:1 Bb4:1 Eb5:1 r:1', 'D5:1 A4:1 F#4:1 r:1', 'G4:1 Bb4:1 D5:1 r:1', 'C5:1 Eb5:1 Ab4:1 r:1', 'G4:1 Eb4:1 C5:1 r:1', 'A4:1 C5:1 F#4:1 D5:1']
    LUL = ['D5:1 G5:1 F#5:1 G5:1', 'Bb5:2 A5:1 G5:1', 'G5:1 Eb5:1 D5:1 C5:1', 'D5:2 A4:2', 'D5:1 G5:1 F#5:1 G5:1', 'Ab5:2 G5:1 F5:1', 'Eb5:1 D5:1 C5:1 Eb5:1', 'D5:2 C5:1 A4:1']
    LUL2 = list(LUL); LUL2[1] = 'Bb5:2 Ab5:1 G5:1'; LUL2[4] = 'Db5:1 G5:1 F#5:1 G5:1'; LUL2[7] = 'D5:2 Db5:1 A4:1' # the lullaby gone wrong
    ch = 'chant' if p == 1 else 'chantw'
    for b in range(28):
        i = (b - 20) % 8 if b >= 20 else b % 8; c = CH[i]; brk = 16 <= b < 20 # the last round starts over at bar 20
        for k in ((0, 2) if p == 1 else (0, 1, 2, 3)): heart(S, b, k, (1. if k % 2 == 0 else .78) * (1 if p == 1 else 1.15))
        S.D.play(S.T(b, 0), 'claypot', 31, .3, .4, 0, .2)
        for k in (1, 3): S.D.play(S.T(b, k), 'frame', 0, .3, (.35 if p == 1 else .7) * (.6 if brk else 1), 0, .3)
        if p == 2: # full drums: tomb drum on 1 and 3 and a run in beat 4, knocks in eighths
            for k in (0, 2, 3, 3.5): S.D.play(S.T(b, k), 'tombdrum', 28 if k == 0 else 30, .3, .4 if k in (0, 2) else .26, 0, .18)
            for k in range(8): S.D.play(S.T(b, k / 2), 'softtick', 0, .1, .22 if k % 2 == 0 else .12, (.3, -.3)[k % 2], .1)
        if i == 7 or b == 19: [S.D.play(S.T(b, 2 + j / 4), 'claypot', 38 + 2 * j, .2, (.25 + .04 * j) * (.85 if p == 1 else 1.1), 0, .15) for j in range(8)]
        S.B.play(S.T(b, 0), 'lowbow', c[0], S.spb * 1.7, .4, -.1, .2); S.B.play(S.T(b, 2), 'lowbow', c[0], S.spb * 1.7, .34, -.1, .2)
        if brk: # the break: the chant alone on each 1 ("the eye watches"), the keys hold their breath
            chant_line(S, b, MASS[i].split()[0] + ' r:3', c, ch, .3, 1.2, ('oo',))
            if p == 2: S.M.play(S.T(b, 2), 'whisper', 60, S.spb * 1.5, .32, (-.7, .7)[b % 2], .5)
        else:
            chant_line(S, b, MASS[i], c, ch, .3 if p == 1 else .32, .72)
            stabs(S, b, c[1:], 'hollowpipe', (0, 2), .07, 1.2, .3)
    for b0, L in ((8, LUL), (20, LUL2)): # the music box above, only from the middle on, the second time gone wrong
        S.line(b0, ' | '.join(L), 'softbox', .34, .2, .35)
        if p == 2: S.line(b0, ' | '.join(L), 'softbox', .18, -.3, .4, -.3) # a second music box, a little flat: it sours
    S.line(16, 'G5:2 F#5:2 | G5:2 Ab5:2 | G5:2 F#5:2 | A5:2 r:2', 'softbox', .26, .3, .45) # the lullaby's ghost in the break
    if p == 2:
        for b in (7, 15, 19, 27): swell_into(S, b, [CH[0][2] + 12, CH[0][3] + 12], .28)
    return S.render(1.6, sat=.6 if p == 1 else 1.6, dsat=0 if p == 1 else 1.5)

def check(path):
    import subprocess
    from scipy.signal import butter, sosfilt
    raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', path, '-f', 'f32le', '-ac', '2', '-ar', '44100', '-'], capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.float32).reshape(-1, 2).T; m = x.mean(0); hi = sosfilt(butter(4, 4000, 'high', fs=44100, output='sos'), m)
    rms = lambda y: 20 * np.log10(np.sqrt((y ** 2).mean()) + 1e-12); h = int(.5 * 44100)
    print(f'{os.path.basename(path)}: {x.shape[1] / 44100:.1f} s, peak {np.abs(x).max():.2f}, rms {rms(x):.1f} dB, above 4 kHz {100 * (hi ** 2).sum() / (m ** 2).sum():.3f}%, '
          f'seam end {rms(x[:, -h:]):.1f} vs start {rms(x[:, :h]):.1f} dB', flush=True)

if __name__ == '__main__':
    for k in sys.argv[1:] or 'abc':
        for p, lufs in ((1, -29), (2, -26.5)):
            x = {'a': take_a, 'b': take_b, 'c': take_c}[k](p); f = f'{OUT}/boss-iris-{k}{p}.mp3'; save(x, f, lufs); check(f)
