"""The band: every instrument for the game's music, made in code (owner, Nov 29: all sound made in code). tools/music/town.py
writes pieces with it and saves them as audio files (a phone then only plays a file: no work for it, and room for real echo).
Music notes for later places are in docs/research/music.md."""
import ctypes, os, re, subprocess, sys
import numpy as np
from scipy.signal import fftconvolve, lfilter, butter
HERE = os.path.dirname(os.path.abspath(__file__)); SR = 44100
sys.path.insert(0, os.path.dirname(HERE))
so = '/tmp/pluck.so'
subprocess.run(['gcc', '-O3', '-march=native', '-shared', '-fPIC', '-o', so, HERE + '/pluck.c', '-lm'], check=True)
C = ctypes.CDLL(so); C.pluck.argtypes = [np.ctypeslib.ndpointer(np.float32), ctypes.c_int] + [ctypes.c_double] * 6 + [ctypes.c_uint]
NAMES = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}
def midi(n):
    m = re.match(r'([A-G])([#b]?)(-?\d)$', n); return 12 * (int(m[3]) + 1) + NAMES[m[1]] + {'#': 1, 'b': -1, '': 0}[m[2]]
def hz(m): return 440 * 2 ** (((midi(m) if isinstance(m, str) else m) - 69) / 12)
def filt(x, kind, f, order=2): b, a = butter(order, np.array(f) / (SR / 2), kind); return lfilter(b, a, x)
def peak(x, f, q, gain):
    w = 2 * np.pi * f / SR; al = np.sin(w) / (2 * q); A = 10 ** (gain / 40)
    a0 = 1 + al / A; return lfilter(np.array([1 + al * A, -2 * np.cos(w), 1 - al * A]) / a0, [1, -2 * np.cos(w) / a0, (1 - al / A) / a0], x)
class Mix:
    def __init__(s, secs, seed=1): s.n = int(secs * SR); s.dry = np.zeros((2, s.n)); s.wet = np.zeros((2, s.n)); s.r = np.random.default_rng(seed); s.notes = []
    def add(s, x, t, vol, pan=0, rev=0.3):
        i = max(0, int(t * SR)); x = x[:max(0, s.n - i)]; a = (pan + 1) * np.pi / 4; L = np.stack([x * np.cos(a), x * np.sin(a)]) * vol * 1.2
        s.dry[:, i:i + x.size] += L; s.wet[:, i:i + x.size] += L * rev
    def string(s, t, m, vel=0.7, kind='lute', pan=0, dur=None):
        """kind: lute (gut pairs, warm), harp (long and round), dulcimer (steel pairs, bright). Notes ring on like real strings."""
        K = {'lute': dict(t60=4.2, damp=.2, br=.45, pos=.17, pair=2.5, oct=0, ln=3.0), 'harp': dict(t60=6.5, damp=.17, br=.32, pos=.4, pair=0, oct=0, ln=4.5),
             'pizz': dict(t60=.9, damp=.3, br=.4, pos=.2, pair=0, oct=0, ln=1.0), 'dulcimer': dict(t60=4.5, damp=.12, br=.65, pos=.12, pair=4, oct=.3, ln=3.6)}[kind]
        m = midi(m) if isinstance(m, str) else m; f = hz(m); t += s.r.normal(0, .006); vel *= s.r.uniform(.9, 1.08); s.notes.append((round(t, 2), m, kind))
        ln = K['ln']; n = int(ln * SR); x = np.zeros(n); up = (110 / f) ** .45 if f > 110 else 1 # higher strings fade sooner
        for k in range(2 if K['pair'] else 1):
            b = np.zeros(n, np.float32); C.pluck(b, n, SR, f * 2 ** ((k - .5) * K['pair'] / 1200 if K['pair'] else 0), K['t60'] * up + .5, K['damp'], min(.95, K['br'] * (.55 + .7 * vel)), K['pos'] * s.r.uniform(.94, 1.06), int(s.r.integers(1, 2**31)))
            x += b * (.6 if K['pair'] else 1)
        if K['oct']: b = np.zeros(n, np.float32); C.pluck(b, n, SR, f * 2.002, 2, K['damp'], .6, .13, int(s.r.integers(1, 2**31))); x += b * K['oct']
        if kind != 'harp': x = peak(peak(peak(x, 105, 2, 4), 210, 2.5, 4), 420, 2, 2) # the wooden body
        else: x = peak(x, 180, 1.2, 3)
        x = filt(x, 'high', 60); x *= np.minimum(1, np.arange(n) / (.0015 * SR))
        if dur: e = int(dur * SR); r = int(.18 * SR); g = np.ones(n); g[e:e + r] = np.linspace(1, 0, max(0, min(r, n - e))); g[e + r:] = 0; x *= g
        x *= np.linspace(1, 0, n) ** .3; s.add(x / (np.abs(x).max() + 1e-9), t, vel * .5, pan, .3 if kind == 'lute' else .5)
    def line(s, t0, spb, notes, inst='flute', vol=.3, pan=0, rev=.5, swell=1, glide=.035):
        """One breath-led or bowed voice playing a tune: [(note or None, beats)]. Notes flow into each other."""
        tot = sum(b for _, b in notes) * spb + .6; n = int(tot * SR); f = np.zeros(n); a = np.zeros(n); t = np.arange(n) / SR; age = np.zeros(n); p = 0.0; last = None
        for nm, b in notes:
            i, j = int(p * SR), min(n, int((p + b * spb) * SR)); d = b * spb
            if nm:
                m = midi(nm) if isinstance(nm, str) else nm; s.notes.append((round(t0 + p, 2), m, inst)); u = np.arange(j - i) / SR
                f[i:j] = m; age[i:j] = u; at = .07 if inst == 'flute' else .13; sh = 1 - np.exp(-u / at); fade = np.clip((d - u) / .09, 0, 1) ** .6
                a[i:j] = sh * (.78 + .22 * np.sin(np.pi * np.clip(u / max(d, .5), 0, 1)) * swell) * (.35 + .65 * fade) * s.r.uniform(.92, 1.04); last = m; end = j
            else: f[i:j] = last or 69
            p += b * spb
        f[int((tot - .6) * SR):] = last or 69; f[f == 0] = last or 69
        k = int(glide * SR); w = np.hanning(k); w /= w.sum(); f = fftconvolve(np.pad(f, k, 'edge'), w, 'same')[k:-k]; w2 = np.hanning(int(.05 * SR)); w2 /= w2.sum(); a = np.maximum(0, fftconvolve(a, w2, 'same'))
        vib = np.clip((age - .28) / .5, 0, 1) * (.13 if inst == 'flute' else .17); rate = 4.9 if inst == 'flute' else 5.3
        ph0 = 2 * np.pi * np.cumsum(rate * (1 + .05 * np.sin(2 * np.pi * .31 * t))) / SR; f = f + vib * np.sin(ph0)
        F = 440 * 2 ** ((f - 69) / 12); ph = 2 * np.pi * np.cumsum(F) / SR; x = np.zeros(n)
        if inst == 'flute': # a wooden recorder: nearly pure, a breath of air on top, brighter when blown harder
            for h, g in ((1, 1), (2, .2), (3, .13), (4, .035), (5, .025)): x += g * a ** (1 + .35 * (h - 1)) * np.sin(h * ph + h)
            air = filt(s.r.normal(0, 1, n), 'band', [1400, 5200]); x += air * a * .022 + filt(s.r.normal(0, 1, n), 'band', [500, 1500]) * a * .02
            x *= 1 + .05 * np.sin(ph0 + .6)
        else: # a bowed string (viola and cello range)
            for h in range(1, 26):
                fm = np.median(F) * h
                if fm > 7000: break
                body = 1 + 1.3 * np.exp(-((fm - 480) / 260) ** 2) + .8 * np.exp(-((fm - 1150) / 420) ** 2); x += body / h ** 1.25 / (1 + (fm / 2300) ** 2) * a ** (1 + .04 * h) * np.sin(h * ph + h * h)
            x = x * .55 + filt(s.r.normal(0, 1, n), 'band', [900, 3500]) * a * .008
        s.add(x, t0, vol, pan, rev)
    def pad(s, t, d, ms, vol=.1, kind='strings', att=.9, rel=1.4, rev=.6):
        """A held chord: soft strings, or a far-off choir singing 'oo'. Voices sit across the room and drift a little."""
        for q, m in enumerate(ms):
            m = midi(m) if isinstance(m, str) else m; n = int((d + rel) * SR); u = np.arange(n) / SR; f0 = hz(m); s.notes.append((round(t, 2), m, kind))
            env = np.clip(u / att, 0, 1) ** 1.3 * np.clip((d + rel - u) / rel, 0, 1) ** 1.5
            for v in range(3):
                det = 2 ** (s.r.normal(0, 5) / 1200); dr = .0012 * np.sin(2 * np.pi * s.r.uniform(.1, .25) * u + s.r.uniform(0, 6)) + .0016 * np.sin(2 * np.pi * s.r.uniform(4.4, 5.6) * u + s.r.uniform(0, 6)) * np.clip(u - .5, 0, 1)
                ph = 2 * np.pi * np.cumsum(f0 * det * (1 + dr)) / SR; x = np.zeros(n); h = 1
                while h * f0 < (3600 if kind == 'strings' else 2800) and h < 22:
                    fh = h * f0
                    g = 1 / h ** 1.3 / (1 + (fh / 1100) ** 2) if kind == 'strings' else (np.exp(-((fh - 380) / 190) ** 2) + .35 * np.exp(-((fh - 820) / 240) ** 2) + .03 * np.exp(-((fh - 2500) / 350) ** 2) + .04) / h ** .5
                    x += g * np.sin(h * ph + s.r.uniform(0, 6.28)); h += 1
                if kind == 'choir': x += filt(s.r.normal(0, 1, n), 'band', [500, 2200]) * .012
                s.add(x * env, t, vol / 3, np.clip((q - (len(ms) - 1) / 2) * .28 + (v - 1) * .3, -.9, .9), rev)
    def bell(s, t, m, vel=.5, pan=0):
        """A music box or celesta: a soft struck bar."""
        m = midi(m) if isinstance(m, str) else m; f = hz(m); n = int(2.8 * SR); u = np.arange(n) / SR; t += s.r.normal(0, .005); s.notes.append((round(t, 2), m, 'bell')); x = np.zeros(n)
        for r, g, d in ((1, 1, 1.5), (2.0, .12, .7), (3.01, .05, .5), (4.02, .2, .28), (6.3, .06, .1)):
            if f * r < 9000: x += g * np.sin(2 * np.pi * f * r * u) * np.exp(-u / (d * (523 / f) ** .3))
        s.add(x * np.minimum(1, u / .002), t, vel * .3, pan, .7)
    def drum(s, t, vel=.5, low=True):
        n = int(.6 * SR); u = np.arange(n) / SR; f = (78 if low else 130) * (1 + .5 * np.exp(-u / .02))
        x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-u / (.16 if low else .08)) + filt(s.r.normal(0, 1, n), 'low', 900) * np.exp(-u / .018) * .5
        s.add(x * np.minimum(1, u / .003), t + s.r.normal(0, .005), vel * .3, 0, .35)
    def organ(s, t, d, m, vol=.1, pan=0, rev=.7):
        """A small church organ: steady pipes at the note, the octaves and a fifth above, with a little wind at the start."""
        m = midi(m) if isinstance(m, str) else m; n = int((d + .35) * SR); u = np.arange(n) / SR; f = hz(m); s.notes.append((round(t, 2), m, 'organ')); x = np.zeros(n)
        for r, g in ((1, 1), (2, .5), (3, .16), (4, .2), (6, .05), (8, .05)):
            if f * r < 6000: x += g * np.sin(2 * np.pi * f * r * 2 ** (s.r.normal(0, 2) / 1200) * u + s.r.uniform(0, 6))
        x += filt(s.r.normal(0, 1, n), 'band', [max(200, f), max(900, f * 3)]) * np.exp(-u / .05) * .25
        s.add(x * np.clip(u / .07, 0, 1) * np.clip((d + .35 - u) / .35, 0, 1) ** 1.3, t, vol, pan, rev)
    def toll(s, t, m='D2', vel=.5, pan=0):
        """A big old bell a long way off."""
        m = midi(m) if isinstance(m, str) else m; f = hz(m) * 2; n = int(7 * SR); u = np.arange(n) / SR; s.notes.append((round(t, 2), m, 'toll')); x = np.zeros(n)
        for r, g, d in ((.5, .7, 3.2), (1, .8, 2.2), (1.19, .45, 1.6), (1.5, .25, 1.1), (2, .5, .9), (2.67, .2, .45), (3.01, .15, .35), (4.1, .1, .2)): x += g * np.sin(2 * np.pi * f * r * u + r) * np.exp(-u / d)
        s.add(x * np.minimum(1, u / .004), t, vel * .16, pan, 1.1)
    def knock(s, t, vel=.4, f=620, pan=.3):
        """A hollow wooden knock."""
        n = int(.25 * SR); u = np.arange(n) / SR; x = np.sin(2 * np.pi * f * u) * np.exp(-u / .03) + .5 * np.sin(2 * np.pi * f * 1.52 * u) * np.exp(-u / .018) + filt(s.r.normal(0, 1, n), 'band', [400, 2500]) * np.exp(-u / .006) * .5
        s.add(x * np.minimum(1, u / .001), t + s.r.normal(0, .005), vel * .16, pan, .6)
    def shake(s, t, vel=.3, pan=-.4):
        """Dry leaves in a hand: a soft shaker."""
        n = int(.16 * SR); u = np.arange(n) / SR; s.add(filt(s.r.normal(0, 1, n), 'band', [2500, 6500]) * np.clip(u / .03, 0, 1) * np.exp(-u / .035), t + s.r.normal(0, .006), vel * .1, pan, .35)
    def done(s, room=2.4, lufs=-20, dark=3200):
        """Room echo, a gentle roll-off on top (warm, kind to phone speakers), level and fades."""
        n = int(room * 1.2 * SR); u = np.arange(n) / SR; out = np.zeros_like(s.dry); pre = int(.022 * SR)
        for c in range(2):
            w = s.r.normal(0, 1, n); ir = filt(w, 'low', dark) * 10 ** (-3 * u / room) + .6 * filt(w, 'low', 700) * 10 ** (-3 * u / (room * 1.3)); ir *= np.minimum(1, u / .012); ir /= np.sqrt((ir ** 2).sum())
            out[c] = s.dry[c]; out[c, pre:] += fftconvolve(filt(s.wet[c], 'high', 180), ir)[:s.n - pre]
            out[c] = filt(filt(out[c], 'high', 45), 'low', 9500, 1)
        from sound_measure import kweight
        pw = sum(np.convolve(kweight(c) ** 2, np.ones(1), 'same') for c in out); b = pw[:pw.size // SR * SR].reshape(-1, SR).mean(1); b = b[b > b.max() * .03]
        out *= 10 ** ((lufs - (-.691 + 10 * np.log10(b.mean()))) / 20); hi = np.abs(out).max()
        if hi > .7: out = np.tanh(out / .9) * .9
        on = np.nonzero(np.abs(out).max(0) > .0015)[0][-1]; out = out[:, :on + 1] # end when the last echo has gone
        k = int(2.5 * SR); out[:, -k:] *= np.linspace(1, 0, k) ** 1.5; return out
def tune(txt): return [(None if a == 'r' else a, float(b)) for a, b in (w.split(':') for w in txt.replace('|', ' ').split())]
def save(x, path, rate='128k'):
    import wave
    w = wave.open('/tmp/m.wav', 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x, -1, 1).T * 32767).astype('<i2').tobytes()); w.close()
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', '/tmp/m.wav', '-c:a', 'libmp3lame', '-b:a', rate, path], check=True)
