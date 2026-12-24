"""The boar cave's music (owner, Dec 20: "just do like a 30, 45 second little tune that repeats"; Dec 24: "go hard ... make it").
One dark earthen room under Wolfwood, the thornback boars' den and the Boar's lair. Its own small band, hooked into bank.note like
inst_crypt.py, earthy and heavy, all of it kept in the 150-800 Hz range a phone speaker can play (no deep sub thump, no highs):
  hidedrum  hide drum: a big soft skin drum on a hollow log, a short boom with a woody knock; the beat
  hoof      hoof stomp: a soft, low, dull clop on packed earth with a puff of dirt; the herd's feet
  grumble   grumble bass: a gritty low reed, bowed-sounding, short and growling, never held; the answer to the tune
  logknock  log knock: a pitched dry root/slit-log knock, hollow and woody; the little ostinato and chord taps
The tune is a short simple motif on the lead (the music box family's voice), call and answer with the grumble bass.
C# minor (Wolfwood's The Hollow is A minor, the crypt F minor), with D (the half step above home) for the lair's tension.
Two takes, each a seamless loop of whole bars (the last bar leads back to bar 1, the reverb tail folded onto the start):
  a Den:      84 bpm, 16 bars (45.7 s): sparse, ominous, waiting; drum on 1 and 3, hooves on 2 and 4, lots of air
  b Stampede: 92 bpm, 16 bars (41.7 s): the herd: hooves in a running gallop, driving bass; a charge, a crash and a dizzy stun at the end
  python3 tools/music/boarcave.py [lead] [a b]  -> out/music/bank/boarcave-<a|b>-<lead>.mp3 (-29 LUFS); lead defaults to softbox
  python3 tools/music/boarcave.py all           -> both takes on softbox and on every box2 voice (inst_box2.py) if it exists
"""
import os, sys, numpy as np
sys.path.insert(0, os.path.dirname(__file__))
import bank
from bank import Mix, save, OUT, SR, hz, lp, bp, R
from zone1 import num, tune, bars
try:
    import inst_box2 # the darker music box (box2a/b/c), if it's been made yet
    BOX2 = [k for k in ('box2a', 'box2b', 'box2c')]
except ImportError:
    BOX2 = []

LEAD = 'softbox' # who plays the tune; override on the command line: python3 boarcave.py box2a
LEADV = .5 # the tune's level against the band

# ---------------------------------------------------------------- the band
def _gate(t, dur, rel=.12): return np.clip((dur + rel - t) / rel, 0, 1) ** 2
def _hp(x, f):
    from scipy.signal import butter, sosfilt
    return sosfilt(butter(2, f, 'high', fs=SR, output='sos'), x)

def _hidedrum(f, dur, vel):
    n = int(.9 * SR); t = np.arange(n) / SR
    # a skin over a hollow log: the boom sits at ~100-160 Hz (not a sub thump), a second drum mode at 1.6x, and the log's woody knock
    fr = f * (1 + .25 * np.exp(-t / .025))
    body = np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t / .22) + .45 * np.sin(2 * np.pi * np.cumsum(fr * 1.6) / SR) * np.exp(-t / .1)
    knock = np.sin(2 * np.pi * 330 * t) * np.exp(-t / .03) * .35 + np.sin(2 * np.pi * 470 * t) * np.exp(-t / .018) * .2
    skin = bp(R.normal(0, 1, n), 160, 700) * np.exp(-t / .04) * .4
    x = (body + knock + skin) * np.minimum(1, t / .002)
    return lp(_hp(x, 70), 1100) * vel * .8

def _hoof(f, dur, vel):
    n = int(.35 * SR); t = np.arange(n) / SR
    # a hoof on packed earth: a dull low clop (two quick partials, a little uneven), then a short puff of dirt
    j = R.uniform(.94, 1.06)
    clop = np.sin(2 * np.pi * 180 * j * t) * np.exp(-t / .035) + .55 * np.sin(2 * np.pi * 420 * j * t) * np.exp(-t / .012)
    dirt = bp(R.normal(0, 1, n), 250, 1200) * np.exp(-np.maximum(t - .008, 0) / .03) * np.minimum(1, t / .008) * .35
    x = (clop + dirt) * np.minimum(1, t / .0015)
    return lp(x, 1300) * vel * .7

GRUM = bank.table([.55, 1, .8, .7, .5, .42, .3, .22, .15, .1, .07]) # weak fundamental, strong 2nd-5th: the growl reads on a phone
def _grumble(f, dur, vel):
    d = min(dur, .9); n = int((d + .3) * SR); t = np.arange(n) / SR
    # a low reed bowed hard: a quick bite, a small scoop into pitch, grit from soft distortion, then it lets go (never held)
    fr = f * (1 - .02 * np.exp(-t / .04))
    ph = np.cumsum(fr) / SR * len(GRUM); i = ph.astype(int); x = GRUM[i % len(GRUM)] + .3 * bank.osc(GRUM, f * 1.006, n)
    x = np.tanh(1.8 * x) # the grit
    x += bp(R.normal(0, 1, n), 300, 1200) * np.exp(-t / .03) * .25 # rosin/reed scrape on the attack
    e = np.minimum(1, t / .015) * (.7 + .3 * np.exp(-t / .08)) * _gate(t, d, .12)
    return lp(_hp(x * e, 60), 1200) * vel * .5

def _logknock(f, dur, vel):
    n = int(.5 * SR); t = np.arange(n) / SR
    # a pitched slit log: a hollow tone with a strong inharmonic woody partial, dry and short
    x = np.sin(2 * np.pi * f * t) * np.exp(-t / .09) + .4 * np.sin(2 * np.pi * f * 2.42 * t) * np.exp(-t / .03) + .15 * np.sin(2 * np.pi * f * 3.9 * t) * np.exp(-t / .012)
    x += bp(R.normal(0, 1, n), 600, 1800) * np.exp(-t / .004) * .2
    return lp(x * np.minimum(1, t / .0015) * _gate(t, max(dur, .12), .06), 1600) * vel * .55

NEW = dict(hidedrum=_hidedrum, hoof=_hoof, grumble=_grumble, logknock=_logknock)
_old = bank.note
def note(inst, m, dur, vel=.7):
    if inst in NEW: return NEW[inst](hz(m), dur, vel)
    return _old(inst, m, dur, vel)
bank.note = note

# ---------------------------------------------------------------- the loop renderer (as in boss3.py)
class Song:
    def __init__(s, bpm, beats, nbars, tail=3.):
        s.spb = 60 / bpm; s.bar = beats * s.spb; s.nbars = nbars; s.L = nbars * s.bar; s.M = Mix(s.L + tail)
    def T(s, b, beat=0.): return b * s.bar + beat * s.spb
    def line(s, b, txt, inst, vel, pan=0., rev=.3, shift=0, leg=.9):
        t0 = s.T(b); k = 0.
        for n_, l in tune(txt):
            if n_: s.M.play(t0 + k * s.spb, inst, num(n_) + shift, l * s.spb * leg, vel * (1.08 if k % 2 == 0 else 1), pan, rev)
            k += l
    def render(s, room=1.6):
        from scipy.signal import butter, sosfilt
        x = s.M.done(room)
        x = np.stack([sosfilt(butter(2, 3400, 'low', fs=44100, output='sos'), c) for c in x]) # soft top end
        n = int(round(s.L * 44100)); y = x[:, :n].copy(); tl = x[:, n:]; y[:, :tl.shape[1]] += tl[:, :n]; return y

def nums(txt): return [[num(x) for x in c] for c in bars(txt)]
def ch(*c): return ' | '.join(c)
Csm, A_, D_, Fsm, Gs7, E_ = 'C#2 G#2 C#3 E3', 'A1 E2 A2 C#3', 'D2 A2 D3 F#3', 'F#2 C#3 F#3 A3', 'G#1 D#2 G#2 B#2', 'E2 B2 E3 G#3'
def root(c): return c[0] + (12 if c[0] < 37 else 0) # keep the bass at C#2 and up: phones lose everything lower

def taps(S, b, c, pat, v=.22, pan=.3): # log knocks on the chord: (beat, chord tone index, accent)
    for k, j, a in pat: S.M.play(S.T(b, k), 'logknock', c[1:][j] + 12, .2, v * a, pan, .2)

# ---------------------------------------------------------------- A: Den
def take_a():
    S = Song(84, 4, 16)
    C = nums(ch(Csm, Csm, A_, A_, Csm, Csm, D_, D_, Fsm, Fsm, Csm, Csm, D_, D_, Gs7, Gs7))
    CALL1 = 'G#4:1 C#5:1 E5:1.5 D#5:.5 | C#5:2 r:2'
    CALL2 = 'G#4:1 C#5:1 E5:1 F#5:1 | D5:2 C#5:1 r:1'      # leans on D, the half step above home
    CALL3 = 'A4:1 C#5:1 F#5:1.5 E5:.5 | C#5:2 r:2'
    CALL4 = 'A4:1 D5:1 F#5:1.5 E5:.5 | D5:1 C#5:1 B#4:2'    # B# (the leading tone) pulls back to C#
    ANS1 = 'C#2:.5 C#2:.5 E2:1 D#2:.5 C#2:.5 G#2:1 | A2:1 r:1 G#2:1 r:1'
    ANS2 = 'D2:.5 D2:.5 F#2:1 E2:.5 D2:.5 A2:1 | D3:1 r:1 C#3:1 r:1'
    ANS3 = 'F#2:.5 F#2:.5 A2:1 G#2:.5 F#2:.5 C#3:1 | E2:1 r:1 C#2:1 r:1'
    ANS4 = 'G#2:.5 G#2:.5 B#2:1 D#3:.5 B#2:.5 G#2:1 | G#2:1 A2:.5 G#2:.5 F#2:.5 E2:.5 D#2:1'
    PAT = [(.5, 1, 1), (2.5, 2, .8)] # sparse knocks on the off-beats: something shifting in the dark
    for i, c in enumerate(C):
        b = i; last = i == 15
        S.M.play(S.T(b, 0), 'hidedrum', 41, .4, .6, 0, .2); S.M.play(S.T(b, 2), 'hidedrum', 38, .4, .45, 0, .2)
        if i % 4 == 3: S.M.play(S.T(b, 3.5), 'hidedrum', 43, .3, .3, 0, .15) # a push into every phrase
        for k in (1, 3): S.M.play(S.T(b, k), 'hoof', 0, .2, .35, (-.25, .25)[k == 3], .15)
        if last: [S.M.play(S.T(b, 3 + j / 4), 'hoof', 0, .2, .2 + .06 * j, .1, .15) for j in range(4)] # the herd stirs back to the top
        taps(S, b, c, PAT, .2 if i < 4 else .16)
        if i in (4, 5, 8, 9, 12, 13): S.M.play(S.T(b, 0), 'grumble', root(c), S.spb * 1.4, .35, -.1, .15) # bass steps back under the calls
    # bars 0-3: the bass alone, prowling; then call (lead, 2 bars) and answer (grumble, 2 bars) three times
    S.line(0, ANS1, 'grumble', .55, -.1, .15); S.line(2, 'A2:.5 A2:.5 C#3:1 B2:.5 A2:.5 E2:1 | G#2:1 r:1 G#2:.5 A2:.5 B2:1', 'grumble', .55, -.1, .15)
    for b, call, ans in ((4, CALL1, ANS1), (8, CALL3, ANS3), (12, CALL4, ANS4)):
        S.line(b, call, LEAD, LEADV, .12, .35); S.line(b + 2, ans, 'grumble', .55, -.1, .15)
    S.line(6, CALL2, LEAD, LEADV * .5, .2, .4, -12) # an echo of the call, low and quiet, under the D bars
    S.line(6, ANS2, 'grumble', .42, -.1, .15)
    return S.render(1.8)

# ---------------------------------------------------------------- B: Stampede
def take_b():
    S = Song(92, 4, 16)
    C = nums(ch(Csm, Csm, A_, A_, Csm, Csm, D_, Gs7, Fsm, Fsm, Csm, Csm, A_, D_, Gs7, Gs7))
    CALL1 = 'G#4:1 C#5:1 E5:.5 D#5:.5 C#5:1 | E5:.5 F#5:.5 G#5:1 E5:1 r:1'
    CALL2 = 'G#4:1 C#5:1 E5:.5 D#5:.5 C#5:1 | D5:1 C#5:.5 B#4:.5 G#4:1 r:1'
    CALL3 = 'A4:1 C#5:1 F#5:.5 E5:.5 C#5:1 | E5:.5 F#5:.5 A5:1 G#5:1 r:1'
    GAL = (1., .35, .6, .45) # the gallop: hooves on every 8th... accents make it run: DUM da-da-da
    ANS = 'C#3:.5 B2:.5 G#2:.5 E2:.5 F#2:.5 G#2:.5 C#2:1'
    for i, c in enumerate(C):
        b = i; charge = i == 14; crash = i == 15
        r = root(c)
        if not crash:
            for k in (0, 2): S.M.play(S.T(b, k), 'hidedrum', 41 if k == 0 else 38, .4, .62, 0, .2)
            S.M.play(S.T(b, 1.5), 'hidedrum', 43, .3, .3, 0, .15)
            if i % 4 == 3: S.M.play(S.T(b, 3.5), 'hidedrum', 45, .3, .35, 0, .15)
            for k in range(8): S.M.play(S.T(b, k / 2), 'hoof', 0, .2, (.4 if not charge else .3 + .03 * k) * GAL[k % 4], (-.3, .3)[k % 2], .15)
            if charge: [S.M.play(S.T(b, 2 + j / 4), 'hoof', 0, .15, .2 + .04 * j, (.3, -.3)[j % 2], .15) for j in range(8)]
            # the driving bass: root in 8ths with a pop to the fifth, quieter where it waits for the tune
            pat = (0, 0, 7, 0, 0, 0, 7, 12) if not charge else (0, 1, 2, 3, 4, 5, 6, 7) # the charge: a chromatic run up into the wall
            for k, d in enumerate(pat): S.M.play(S.T(b, k / 2), 'grumble', r + d, S.spb * .42, (.42 if k % 2 == 0 else .3), -.1, .12)
            taps(S, b, c, [(.5, 0, 1), (1.5, 1, .7), (2.5, 2, .9), (3.5, 1, .7)], .17)
        else: # the crash: one huge hit, a stunned beat of nothing, the boar shakes it off (a dizzy wobble), the herd comes back
            S.M.play(S.T(b, 0), 'hidedrum', 36, .6, .9, 0, .35); S.M.play(S.T(b, 0), 'hidedrum', 41, .5, .6, 0, .3)
            S.M.play(S.T(b, 0), 'grumble', 37, S.spb * .9, .55, 0, .3); [S.M.play(S.T(b, 0), 'logknock', m, .2, .3, p, .4) for m, p in ((56, -.4), (61, .4), (62, 0))]
            S.line(b, 'r:1 D5:.25 C#5:.25 D5:.25 C#5:.25 B#4:.5 G#4:.5', 'logknock', .22, .3, .35)
            [S.M.play(S.T(b, 2 + j / 4), 'hoof', 0, .15, .15 + .05 * j, (.3, -.3)[j % 2], .15) for j in range(8)]
            S.M.play(S.T(b, 3), 'hidedrum', 41, .3, .35, 0, .15); S.M.play(S.T(b, 3.5), 'hidedrum', 43, .3, .45, 0, .15)
            S.line(b, 'r:2 G#2:.5 A2:.5 B#2:.5 D#3:.5', 'grumble', .45, -.1, .15)
    # bars 0-1 the herd alone; calls on the lead, the bass answers with a run down at the end of each 2-bar call
    for b, call in ((2, CALL1), (4, CALL2), (8, CALL3), (10, CALL1)):
        S.line(b, call, LEAD, LEADV, .12, .3); S.line(b + 1, 'r:2 ' + ANS, 'grumble', .4, -.15, .15)
    S.line(6, 'D5:1 F#5:1 A5:1 F#5:.5 E5:.5 | D#5:1 B#4:1 G#4:2', LEAD, LEADV * .9, .12, .3)
    S.line(12, 'A4:.5 C#5:.5 E5:1 A5:1 G#5:1 | F#5:1 D5:1 A4:1 F#4:1', LEAD, LEADV, .12, .3) # the call climbs as the charge builds
    S.line(14, 'G#4:.5 G#4:.5 A4:.5 A4:.5 B#4:.5 B#4:.5 D5:.5 D#5:.5', LEAD, LEADV * .85, .12, .3)
    return S.render(1.5)

# ---------------------------------------------------------------- checks
def check(x, name):
    from scipy.signal import butter, sosfilt
    m = x.mean(0); e = (m ** 2).sum(); f = lambda kind, hz_: (sosfilt(butter(4, hz_, kind, fs=44100, output='sos'), m) ** 2).sum() / e
    rms = lambda y: 20 * np.log10(np.sqrt((y ** 2).mean()) + 1e-12); h = int(.5 * 44100)
    mid = (sosfilt(butter(4, [150, 800], 'band', fs=44100, output='sos'), m) ** 2).sum() / e
    print(f'{name}: {x.shape[1] / 44100:.1f} s, >4 kHz {100 * f("high", 4000):.3f}%, '
          f'<120 Hz {100 * f("low", 120):.0f}%, 150-800 Hz {100 * mid:.0f}%, seam end {rms(x[:, -h:]):.1f} dB vs start {rms(x[:, :h]):.1f} dB')

def run(lead, takes):
    global LEAD; LEAD = lead
    for k in takes:
        x = {'a': take_a, 'b': take_b}[k](); check(x, f'{k}-{lead}')
        p = f'{OUT}/boarcave-{k}-{lead}.mp3'; save(x, p, -29); print('  ->', os.path.relpath(p))

if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['all']:
        for ld in ['softbox'] + BOX2: run(ld, 'ab')
    else:
        lead = a[0] if a and a[0] not in ('a', 'b') else LEAD
        run(lead, [t for t in a if t in ('a', 'b')] or 'ab')
