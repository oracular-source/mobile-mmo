"""Our own soundbank (MUS5, owner Dec 18): instruments designed once, with character, used by every song, like RuneScape's
fixed soundbank but ours. Each is a small recipe (a single-cycle wave or a few partials, an envelope, a little vibrato),
played at 22,050 Hz like the old MIDI banks, so the top end is soft and a bit lo-fi. Not imitations of real instruments.
  python3 tools/music/bank.py sheet   -> out/music/bank/<name>.mp3, the same phrase on each instrument
  python3 tools/music/bank.py grave   -> out/music/bank/graveyard-1min.mp3, the 1-minute sketch: build up, breakdown, home"""
import os, sys, subprocess, numpy as np
from scipy.signal import fftconvolve, resample_poly, butter, sosfilt
sys.path.insert(0, os.path.dirname(__file__))
from zone1 import num, tune, bars
SR = 22050; OUT = os.path.join(os.path.dirname(__file__), '..', '..', 'out', 'music', 'bank')
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
def table(amps, N=4096):
    k = np.arange(N) / N; return sum(a * np.sin(2 * np.pi * (i + 1) * k) for i, a in enumerate(amps) if a)
def osc(tb, f, n, vib=0., rate=5., delay=.25):
    t = np.arange(n) / SR; v = vib * np.clip((t - delay) / .4, 0, 1) * np.sin(2 * np.pi * rate * t)
    ph = np.cumsum(f * (1 + v)) / SR * len(tb); i = ph.astype(int); fr = ph - i; N = len(tb)
    return tb[i % N] * (1 - fr) + tb[(i + 1) % N] * fr
def env(n, a, d, s, r, hold):
    t = np.arange(n) / SR; e = np.where(t < a, t / max(a, 1e-4), s + (1 - s) * np.exp(-(t - a) / max(d, 1e-4)))
    return e * np.clip((hold + r - t) / r, 0, 1)
def lp(x, f): return sosfilt(butter(2, min(f, SR * .45), 'low', fs=SR, output='sos'), x)
def bp(x, lo, hi): return sosfilt(butter(2, [lo, hi], 'band', fs=SR, output='sos'), x)
R = np.random.default_rng(7)
HARP_B = table([1, .8, .7, .55, .5, .42, .36, .3, .26, .22, .18, .15, .12, .1]); HARP_D = table([1, .35, .12, .05])
LUTE_B = table([1, .6, .45, .3, .22, .15, .1, .07]); LUTE_D = table([1, .25, .06])
FLUTE = table([1, .22, .07, .03]); OCA = table([1, .04, .12, .02, .03]); ORGAN = table([1, .9, 0, .45, 0, .25, 0, .15])
CELLO = table([1 / k ** 1.1 * (1.4 if 3 <= k <= 6 else 1) for k in range(1, 18)])
HORN = table([1 / k ** 1.4 for k in range(1, 12)])
OO = table([np.exp(-((k * 1 - 2.5) / 1.8) ** 2) + .5 * np.exp(-((k - 7) / 2.5) ** 2) for k in range(1, 20)])
def note(inst, m, dur, vel=.7):
    f = hz(m); hold = dur
    if inst in ('harpsi', 'lute', 'dulcimer'): # plucks: bright at the strike, dulling as they ring
        B, D, dec = (HARP_B, HARP_D, 1.6) if inst == 'harpsi' else (LUTE_B, LUTE_D, 2.4)
        n = int((min(dur, dec) + .5) * SR); t = np.arange(n) / SR; w = np.exp(-t / (.18 if inst == 'harpsi' else .3))
        x = osc(B, f, n) * w + osc(D, f, n) * (1 - w)
        if inst == 'dulcimer': x = .55 * x + .45 * (osc(B, f * 1.0025, n) * w + osc(D, f * 1.0025, n) * (1 - w)); dec = 2.8
        return x * np.exp(-t / (dec * (.55 + 50 / (f + 60)))) * np.minimum(1, t / .002) * vel * np.clip((dur + .4 - t) / .1, 0, 1) ** 2
    if inst == 'kalimba':
        n = int(1.6 * SR); t = np.arange(n) / SR
        x = np.sin(2 * np.pi * f * t) * np.exp(-t / .55) + .35 * np.sin(2 * np.pi * f * 5.43 * t) * np.exp(-t / .05) + .15 * np.sin(2 * np.pi * f * 2.02 * t) * np.exp(-t / .2)
        return x * np.minimum(1, t / .001) * vel
    if inst in ('chime', 'celesta'):
        P = ((1, 1, 4), (2.76, .45, 1.6), (5.4, .25, .7), (8.93, .12, .35)) if inst == 'chime' else ((1, 1, 1.4), (4, .3, .25), (3, .08, .5))
        n = int((P[0][2] * 1.5 + .2) * SR); t = np.arange(n) / SR
        return sum(g * np.sin(2 * np.pi * f * r * t) * np.exp(-t / d) for r, g, d in P) * np.minimum(1, t / .002) * vel
    if inst == 'timpani':
        n = int(1.8 * SR); t = np.arange(n) / SR; fr = f * (1 + .06 * np.exp(-t / .04))
        x = np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t / .7) + .5 * np.sin(2 * np.pi * np.cumsum(fr * 1.5) / SR) * np.exp(-t / .3)
        x += lp(R.normal(0, 1, n), 400) * np.exp(-t / .03) * .6; return x * vel
    if inst == 'frame':
        n = int(.6 * SR); t = np.arange(n) / SR
        return (np.sin(2 * np.pi * 85 * t) * np.exp(-t / .12) + lp(R.normal(0, 1, n), 900) * np.exp(-t / .04) * .5) * vel
    n = int((dur + .6) * SR) # held instruments
    if inst == 'flute':
        x = osc(FLUTE, f, n, .004, 4.8) + bp(R.normal(0, 1, n), f, min(f * 4, 9000)) * .06; e = env(n, .07, .3, .85, .18, hold)
    elif inst == 'ocarina': x = osc(OCA, f, n, .003, 4.5) + bp(R.normal(0, 1, n), f * .8, f * 2) * .03; e = env(n, .05, .2, .8, .15, hold)
    elif inst == 'cello': x = lp(osc(CELLO, f, n, .006, 5.2, .35), 2600); e = env(n, .16, .5, .8, .3, hold)
    elif inst == 'horn': x = lp(osc(HORN, f, n, .003, 4.6, .4), 1400 + 1800 * vel); e = env(n, .1, .4, .75, .25, hold)
    elif inst == 'organ': x = osc(ORGAN, f, n); e = env(n, .03, .1, 1, .12, hold)
    elif inst == 'choir':
        x = sum(osc(OO, f * c, n, .005, 5.1 + i * .4, .1) for i, c in enumerate((1, 1.004, .9965))) / 3; e = env(n, .5, .8, .85, .7, hold)
    else: raise ValueError(inst)
    return x * e * vel
INST = ['harpsi', 'lute', 'dulcimer', 'kalimba', 'celesta', 'chime', 'flute', 'ocarina', 'cello', 'horn', 'choir', 'organ', 'timpani', 'frame']
class Mix:
    def __init__(s, secs): s.n = int(secs * SR); s.dry = np.zeros((2, s.n)); s.wet = np.zeros((2, s.n))
    def play(s, t, inst, m, dur, vel=.7, pan=0., rev=.4):
        x = note(inst, m, dur, vel); i = int(t * SR); k = min(len(x), s.n - i)
        if k <= 0: return
        g = np.array([np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)])[:, None]
        s.dry[:, i:i + k] += g * x[:k]; s.wet[:, i:i + k] += g * x[:k] * rev
    def line(s, t0, spb, txt, inst, vel=.7, pan=0., rev=.4, shift=0, legato=.95):
        b = 0
        for n_, l in tune(txt):
            if n_: s.play(t0 + b * spb, inst, num(n_) + shift, l * spb * legato, vel, pan, rev)
            b += l
    def done(s, room=2.6):
        ir = np.exp(-np.arange(int(room * SR)) / SR / (room / 6.9)); ir = np.stack([lp(R.normal(0, 1, len(ir)), 5000) * ir for _ in (0, 1)]) * .03
        ir[:, :int(.02 * SR)] = 0; x = s.dry + np.stack([fftconvolve(s.wet[c], ir[c])[:s.n] for c in (0, 1)])
        return resample_poly(x, 2, 1, axis=1) # back up to 44.1 kHz; the 22 kHz top end stays soft, like the old banks
def save(x, path, lufs=-20):
    from sound_measure import kweight
    p = sum(kweight(c) ** 2 for c in x); w = int(.4 * 44100); b = p[:p.size // w * w].reshape(-1, w).mean(1); b = b[b > b.max() * .05]
    x = x * 10 ** ((lufs - (-.691 + 10 * np.log10(b.mean()))) / 20); x = x / max(1, np.abs(x).max() / .95)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'f32le', '-ar', '44100', '-ac', '2', '-i', '-', '-b:a', '128k', path], input=x.T.astype(np.float32).tobytes(), check=True)
PHRASE = 'A4:1 D5:1 F5:1 | E5:2 D5:1 | Db5:2 F5:1 | Bb4:3'
def sheet():
    for k in INST:
        M = Mix(9.5); sh = {'cello': -12, 'horn': -12, 'timpani': -24, 'organ': -12}.get(k, 0)
        if k == 'frame': [M.play(i * .66, 'frame', 0, .3, .8 if i % 3 == 0 else .4) for i in range(12)]
        elif k == 'timpani': [M.play(i * 1.98, 'timpani', m, 1.9, .8) for i, m in enumerate((50, 50, 46, 45))]
        else: M.line(.2, .66, PHRASE, k, .75, 0, .35, sh)
        save(M.done(), f'{OUT}/{k}.mp3', -22); print(k, flush=True)
GT = 'A4:1 D5:1 F5:1 | E5:2 D5:1 | Db5:2 F5:1 | Bb4:3 | A4:1 D5:1 F5:1 | G5:1.5 F5:.5 E5:1 | D5:1 Bb4:1 G4:1 | A4:2 C#5:1'
GT2 = 'A4:1 D5:1 F5:1 | E5:2 D5:1 | Db5:2 F5:1 | Bb4:3 | A4:1 D5:1 F5:1 | G5:1.5 F5:.5 D5:1 | C#5:1.5 D5:.5 E5:1 | D5:2.5 r:.5'
def grave():
    """One minute, in miniature: sparse intro, the tune, a breakdown, the tune back on the low strings, home."""
    spb = .66; bar = 3 * spb; M = Mix(64); t = .3
    A = bars('D3 A3 D4 F4 | D3 A3 D4 E4 | Bb2 F3 Db4 F4 | Bb2 F3 Db4 F4 | D3 A3 D4 F4 | G2 D3 Bb3 E4 | Eb3 Bb3 D4 G4 | A2 E3 C#4 G4')
    A2 = bars('D3 A3 D4 F4 | D3 A3 D4 E4 | Bb2 F3 Db4 F4 | Bb2 F3 Db4 F4 | D3 A3 D4 F4 | G2 D3 Bb3 D4 | A2 E3 C#4 G4 | D3 A3 D4 F4')
    def bed(t0, ch, choir=.22, cello=.5):
        for i, c in enumerate(ch):
            N = [num(x) for x in c]; tt = t0 + i * bar
            M.play(tt, 'cello', N[0] - (12 if N[0] >= 50 else 0), bar * .98, cello, -.2, .45)
            if choir: M.play(tt, 'choir', N[2], bar * .95, choir, .3, .6); M.play(tt, 'choir', N[3], bar * .95, choir * .8, -.3, .6)
    # 1. intro, 4 bars: low string on D, a kalimba figure turning over, one chime
    for i in range(4):
        M.play(t + i * bar, 'cello', 38, bar, .28, -.2, .5)
        for b, m, v in ((0, 62, .5), (1, 69, .35), (1.5, 65, .3), (2, 69, .35)): M.play(t + (i * 3 + b) * spb, 'kalimba', m, .5, v, .35, .4)
    M.play(t, 'chime', 74, 4, .4, -.4, .7); t += 4 * bar
    # 2. the tune, 8 bars: dulcimer with the ocarina doubling under it, a harpsichord counter-line from bar 5, choir breathing
    M.line(t, spb, GT, 'dulcimer', .62, .15, .35); M.line(t, spb, GT, 'ocarina', .28, -.1, .4, -12)
    for i in range(4, 8): [M.play(t + (i * 3 + b) * spb, 'harpsi', num(x), .4, .3, .45, .3) for b, x in zip((0, 1, 2), [c for c in A[i][1:]])]
    bed(t, A); t += 8 * bar
    # 3. the breakdown, 6 bars: almost everything stops. Low string and choir hold A, timpani on the downbeat, chimes play the four notes slowly
    for i in range(6):
        M.play(t + i * bar, 'cello', 45, bar, .22, -.2, .6); M.play(t + i * bar, 'timpani', 45 if i % 2 == 0 else 52, 1.5, .3 if i % 2 == 0 else .16, 0, .4)
    M.play(t, 'choir', 57, 6 * bar, .09, .3, .7); M.play(t, 'choir', 64, 6 * bar, .07, -.3, .7)
    M.line(t, spb, 'A5:3 | G5:3 | F5:3 | D5:3 | E5:3 | C#5:3', 'chime', .38, .3, .7); t += 6 * bar
    # 4. the tune comes home on the low strings, harpsichord answering, kalimba turning over
    M.line(t, spb, GT2, 'cello', .5, -.15, .45, -12); M.line(t, spb, GT2, 'flute', .16, .25, .5)
    for i in range(8):
        N = [num(x) for x in A2[i]]
        for b, k in ((.5, 2), (1.5, 3), (2.5, 2)): M.play(t + (i * 3 + b) * spb, 'harpsi', N[k] + 12, .3, .26, .45, .3)
    bed(t, A2, .18, .35); t += 8 * bar
    # 5. the end, 4 bars: the opening's tail, ocarina and kalimba, low D
    M.line(t, spb, 'A4:1 D5:1 F5:1 | E5:2 D5:1 | Db5:2 F5:1 | D5:3', 'ocarina', .35, 0, .5)
    for i in range(4): M.play(t + i * bar, 'cello', 38, bar, .35, -.2, .5)
    M.play(t + 3 * bar, 'chime', 74, 4, .3, -.4, .7)
    x = M.done(2.8); save(x, f'{OUT}/graveyard-1min.mp3'); print('graveyard', round(x.shape[1] / 44100, 1), 's')
if __name__ == '__main__': {'sheet': sheet, 'grave': grave}[sys.argv[1]]()
