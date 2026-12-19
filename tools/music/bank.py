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
BOWM = table([1, .5, .34, .2, .14, .08, .05])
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
    if inst == 'softbox': # the music box made easy on the ears (owner, Dec 18 20:56: "too jarring"): written pitch, not an octave up;
        # a rounded strike instead of a click; only a whisper of the metal ring, gone in a blink; the top end rolled off
        n = int(1.8 * SR); t = np.arange(n) / SR
        x = np.sin(2 * np.pi * f * t) * np.exp(-t / .35) + .1 * np.sin(2 * np.pi * f * 2 * t) * np.exp(-t / .12) + .02 * np.sin(2 * np.pi * f * 2.98 * t) * np.exp(-t / .03)
        gate = np.clip((dur + .15 - t) / .1, 0, 1) # damped once its time is up: notes stop stacking into a ring (owner, Dec 18 21:11)
        return lp(lp(x * np.minimum(1, t / .009), 2000), 3000) * gate * vel * .85
    if inst == 'softcel': # celesta, softened the same way
        n = int(1.6 * SR); t = np.arange(n) / SR
        return lp(lp((np.sin(2 * np.pi * f * t) * np.exp(-t / .35) + .04 * np.sin(2 * np.pi * f * 4 * t) * np.exp(-t / .08)) * np.minimum(1, t / .009), 1900), 3000) * np.clip((dur + .15 - t) / .1, 0, 1) * vel
    if inst == 'softtick': # a padded knock instead of a click
        n = int(.3 * SR); t = np.arange(n) / SR
        return lp(np.sin(2 * np.pi * 110 * t) * np.exp(-t / .06) + .25 * np.sin(2 * np.pi * 520 * t) * np.exp(-t / .01), 1200) * vel * .8
    if inst == 'musicbox': # a tiny comb: bright, short, a little out of tune with itself
        n = int(1.6 * SR); t = np.arange(n) / SR
        x = np.sin(2 * np.pi * f * 2 * t) * np.exp(-t / .5) + .3 * np.sin(2 * np.pi * f * 2 * 2.98 * t) * np.exp(-t / .12) + .2 * np.sin(2 * np.pi * f * 2 * 1.004 * t) * np.exp(-t / .5)
        return x * np.minimum(1, t / .002) * vel * .8
    if inst in ('synbell', 'synpluck'): # an old FM bell and pluck: one sine bending another
        n = int((1.8 if inst == 'synbell' else .6) * SR); t = np.arange(n) / SR; rt, ix, d = (3.5, 2.2, .8) if inst == 'synbell' else (1, 1.6, .18)
        x = np.sin(2 * np.pi * f * t + ix * np.exp(-t / (d * .5)) * np.sin(2 * np.pi * f * rt * t)) * np.exp(-t / d)
        return x * np.minimum(1, t / .003) * vel
    if inst == 'synbass':
        n = int((dur + .2) * SR); t = np.arange(n) / SR; x = lp(np.sign(np.sin(2 * np.pi * f * t)) * .5 + np.sin(2 * np.pi * f * t), 500)
        return x * np.exp(-t / .5) * np.minimum(1, t / .006) * np.clip((dur + .1 - t) / .08, 0, 1) * vel * .7
    if inst in ('vibes', 'epiano'): # vibraphone with its slow wobble; a soft electric piano
        n = int((2.6 if inst == 'vibes' else 1.8) * SR); t = np.arange(n) / SR
        if inst == 'vibes': x = (np.sin(2 * np.pi * f * t) + .2 * np.sin(2 * np.pi * f * 4 * t) * np.exp(-t / .2)) * np.exp(-t / 1.1) * (1 - .35 * (.5 + .5 * np.sin(2 * np.pi * 5.2 * t)))
        else: x = (np.sin(2 * np.pi * f * t) + .25 * np.sin(2 * np.pi * f * 2 * t) * np.exp(-t / .3) + .15 * np.sin(2 * np.pi * f * 7.1 * t) * np.exp(-t / .03)) * np.exp(-t / .8)
        return x * np.minimum(1, t / .003) * vel * np.clip((dur + .6 - t) / .2, 0, 1)
    if inst in ('tick', 'brush'):
        n = int(.3 * SR); t = np.arange(n) / SR
        if inst == 'tick': return (np.sin(2 * np.pi * 1800 * t) * np.exp(-t / .008) * .5 + np.sin(2 * np.pi * 90 * t) * np.exp(-t / .07)) * vel
        return bp(R.normal(0, 1, n), 2000, 7000) * np.exp(-t / .06) * np.minimum(1, t / .015) * vel * .5
    if inst in ('bellmetal', 'handpan', 'muted', 'glassmar'): # our own struck sounds: a few partials each, slightly off true harmonics
        P = dict(bellmetal=((1, 1, 1.1), (2.0, .38, .55), (3.01, .2, .28), (4.23, .14, .16), (6.6, .07, .06)),
                 handpan=((1, 1, .9), (2, .32, .45), (3, .12, .25), (5.1, .05, .05), (1.003, .5, .9)),
                 muted=((1, 1, .38), (2, .28, .18), (3, .07, .09)),
                 glassmar=((1, 1, .5), (4, .22, .12), (2.98, .06, .2)))[inst]
        att = dict(bellmetal=.004, handpan=.008, muted=.006, glassmar=.002)[inst]; n = int((P[0][2] * 4 + .1) * SR); t = np.arange(n) / SR
        x = sum(g * np.sin(2 * np.pi * f * k * t) * np.exp(-t / d) for k, g, d in P) * np.minimum(1, t / att)
        if inst == 'muted': x = lp(x, 900)
        return x * vel * np.clip((dur + .5 - t) / .15, 0, 1) ** 2
    n = int((dur + .6) * SR) # held instruments
    if inst == 'flute':
        x = osc(FLUTE, f, n, .004, 4.8) + bp(R.normal(0, 1, n), f, min(f * 4, 9000)) * .06; e = env(n, .07, .3, .85, .18, hold)
    elif inst == 'ocarina': x = osc(OCA, f, n, .003, 4.5) + bp(R.normal(0, 1, n), f * .8, f * 2) * .03; e = env(n, .05, .2, .8, .15, hold)
    elif inst == 'cello': x = lp(osc(CELLO, f, n, .006, 5.2, .35), 2600); e = env(n, .16, .5, .8, .3, hold)
    elif inst == 'horn': x = lp(osc(HORN, f, n, .003, 4.6, .4), 1400 + 1800 * vel); e = env(n, .1, .4, .75, .25, hold)
    elif inst == 'bowmetal': # bowed metal: two voices a hair apart so they beat slowly, a faint off-harmonic shimmer
        x = (osc(BOWM, f, n, .003, 4.4, .3) + osc(BOWM, f * 1.0035, n, .003, 4.9, .3)) / 2 + .05 * np.sin(2 * np.pi * f * 2.76 * np.arange(n) / SR)
        x = lp(x, 3200); e = env(n, .12, .5, .8, .35, hold)
    elif inst == 'glassharm': # glass harmonica: pure tone rubbed into being, beating softly
        x = (np.sin(2 * np.pi * f * np.arange(n) / SR) + np.sin(2 * np.pi * f * 1.003 * np.arange(n) / SR) + .1 * np.sin(2 * np.pi * f * 2 * np.arange(n) / SR)) / 2.1; e = env(n, .1, .5, .7, .15, hold) # shorter swell and fade so chords don't blur together (owner, Dec 18 21:11)
    elif inst == 'synpad': # soft old synth strings: two saws a hair apart, filtered dark
        tb = table([1 / k for k in range(1, 14)]); x = lp((osc(tb, f, n) + osc(tb, f * 1.004, n)) / 2, 1500); e = env(n, .25, .6, .8, .5, hold)
    elif inst == 'saw': # a musical saw: almost a pure tone, a slow wide wobble, sliding up into each note
        tt = np.arange(n) / SR; fr = f * (1 - .03 * np.exp(-tt / .08)) * (1 + .009 * np.clip((tt - .15) / .3, 0, 1) * np.sin(2 * np.pi * 5.6 * tt))
        x = np.sin(2 * np.pi * np.cumsum(fr) / SR) + .06 * np.sin(4 * np.pi * np.cumsum(fr) / SR); e = env(n, .09, .5, .85, .3, hold)
    elif inst == 'organ': x = osc(ORGAN, f, n); e = env(n, .03, .1, 1, .12, hold)
    elif inst == 'choir':
        x = sum(osc(OO, f * c, n, .005, 5.1 + i * .4, .1) for i, c in enumerate((1, 1.004, .9965))) / 3; e = env(n, .5, .8, .85, .7, hold)
    else: raise ValueError(inst)
    return x * e * vel
INST2 = ['bellmetal', 'handpan', 'muted', 'glassmar', 'bowmetal']
INST = ['harpsi', 'lute', 'dulcimer', 'kalimba', 'celesta', 'chime', 'flute', 'ocarina', 'cello', 'horn', 'choir', 'organ', 'timpani', 'frame']
class Mix:
    def __init__(s, secs): s.n = int(secs * SR); s.dry = np.zeros((2, s.n)); s.wet = np.zeros((2, s.n))
    def play(s, t, inst, m, dur, vel=.7, pan=0., rev=.4):
        x = note(inst, m, dur, vel).copy(); f = min(len(x), int(.04 * SR)); x[-f:] *= np.linspace(1, 0, f) ** 2 # no click at the end
        if TIGHT: # owner, Dec 18 22:28: the part coming in at ~0:15-0:18 felt off the beat. Swelling sounds (the glass harmonica's
            # 0.1 s rub-in, the choir's 0.5 s) only reach full volume well after the beat, so they sound late. Start them early
            # so each one peaks right on its beat, the way a player leans into a bowed or sung note.
            t = max(0., t - {'glassharm': .07, 'choir': .3, 'bowmetal': .08, 'synpad': .17}.get(inst, 0.))
        i = int(t * SR); k = min(len(x), s.n - i)
        if k <= 0: return
        g = np.array([np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)])[:, None]
        s.dry[:, i:i + k] += g * x[:k]; s.wet[:, i:i + k] += g * x[:k] * rev
    def line(s, t0, spb, txt, inst, vel=.7, pan=0., rev=.4, shift=0, legato=.95):
        b = 0
        for n_, l in tune(txt):
            if n_: s.play(t0 + b * spb, inst, num(n_) + shift, l * spb * legato, vel, pan, rev)
            b += l
    def done(s, room=2.6):
        ir = np.exp(-np.arange(int(room * SR)) / SR / (room / 6.9)); ir = np.stack([lp(R.normal(0, 1, len(ir)), 3000) * ir for _ in (0, 1)]) * .03
        ir[:, :int(.02 * SR)] = 0; x = s.dry + np.stack([fftconvolve(s.wet[c], ir[c])[:s.n] for c in (0, 1)])
        return resample_poly(x, 2, 1, axis=1) # back up to 44.1 kHz; the 22 kHz top end stays soft, like the old banks
def save(x, path, lufs=-26): # owner, Dec 18: still loud at -23; now -26
    from sound_measure import kweight
    p = sum(kweight(c) ** 2 for c in x); w = int(.4 * 44100); b = p[:p.size // w * w].reshape(-1, w).mean(1); b = b[b > b.max() * .05]
    x = x * 10 ** ((lufs - (-.691 + 10 * np.log10(b.mean()))) / 20); x = x / max(1, np.abs(x).max() / .95)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'f32le', '-ar', '44100', '-ac', '2', '-i', '-', '-q:a', '0', path], input=x.T.astype(np.float32).tobytes(), check=True)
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
BASSV = 1. # the low pluck; round 5 .7 so it doesn't grow when the tune comes down
CHORDV = 1. # the bouncing chords and running notes; round 6 .8 (owner, Dec 18 21:41: down a tad, the lead stays the lead)
LEADV = 1. # how loud the tune is against the band; Toy Box round 5 uses .63 (-4 dB)
ROOM = 1. # how much reverb; Toy Box round 4 uses less (owner: the notes stack into a ring)
TIGHT = False # swelling instruments start early so they peak on the beat (round 8)
FIT = False # chords picked to hold the tune's notes (round 7)
LEVEL = False # even the song out section to section (round 7)
LUFS = -26 # how loud drafts are saved
SCALE = [2, 4, 5, 7, 9, 10, 1] # D minor with the raised 7th (C#), the graveyard's notes
def step(m, k): # move m by k steps along the scale (k=-2 is a third below)
    pcs = sorted(SCALE); o, pc = divmod(m, 12)
    if pc not in pcs: return m + (1 if k > 0 else -1) * (1 if abs(k) == 1 else 3)
    i = pcs.index(pc) + k; return (o + i // 7) * 12 + pcs[i % 7]
def ornament(txt): # fill long notes: a 2-beat note gets a turn to the note above, a 3-beat note a slower one
    out = []
    for n_, l in tune(txt):
        if not n_ or l < 2: out.append((n_, l)); continue
        m = num(n_); up = step(m, 1)
        out += [(m, 1), (up, .5), (m, .5)] if l == 2 else [(m, 1.5), (up, .5), (m, .5), (step(m, -1), .5)] if l == 3 else [(m, l)]
    return out
def grave(pal='old', prod=False, name='graveyard-1min'):
    """Pass 2 (owner, Dec 18 20:00): lighter bass, a beat you can nod to (oom-pah-pah: low note on 1, light chord on 2 and 3),
    faster (125 bpm, was 91), and more notes in between (broken chords in eighths, turns on long notes)."""
    P = dict(old=dict(lead='dulcimer', third='ocarina', bass='lute', chord='harpsi', arp='kalimba', arp2='harpsi', home='lute'),
             ours=dict(lead='bellmetal', third='bowmetal', bass='muted', chord='handpan', arp='glassmar', arp2='glassmar', home='bowmetal'),
             toybox2=dict(lead='softbox', third='glassharm', bass='muted', chord='glassharm', arp='softbox', arp2='softcel', home='glassharm', bell='softbox', drum='softtick'),
             toybox=dict(lead='musicbox', third='glassharm', bass='muted', chord='glassharm', arp='musicbox', arp2='celesta', home='glassharm', bell='musicbox', drum='tick'),
             synth=dict(lead='synbell', third='synpad', bass='synbass', chord='synpad', arp='synbell', arp2='synpluck', home='synpad', bell='synbell', drum='tick'),
             noir=dict(lead='vibes', third='saw', bass='muted', chord='epiano', arp='vibes', arp2='epiano', home='saw', bell='vibes', drum='brush'))[pal]
    spb = .48; bar = 3 * spb; M = Mix(58); t = .3; marks = {}
    A = bars('D3 A3 D4 F4 | D3 A3 D4 E4 | Bb2 F3 Db4 F4 | Bb2 F3 Db4 F4 | D3 A3 D4 F4 | G2 D3 Bb3 E4 | Eb3 Bb3 D4 G4 | A2 E3 C#4 G4')
    A2 = bars('D3 A3 D4 F4 | D3 A3 D4 E4 | Bb2 F3 Db4 F4 | Bb2 F3 Db4 F4 | D3 A3 D4 F4 | G2 D3 Bb3 D4 | A2 E3 C#4 G4 | D3 A3 D4 F4')
    END = bars('D3 A3 D4 F4 | D3 A3 D4 E4 | Bb2 F3 Db4 F4 | D3 A3 D4 F4')
    if FIT: # owner, Dec 18 22:19: the low chords didn't match the tune; keep them dark but every chord now holds the tune's long note
        # bar 2 A minor (holds the E), bar 3 A-C#-F, the spooky augmented chord (holds the tune's C# and F exactly; was B-flat
        # minor, whose B-flat rubbed on the C#), bar 4 B-flat major (the dark-but-sweet sixth chord), bar 6 plain G minor (its E
        # rubbed on the tune's F), bar 7 B-flat major (the E-flat chord put a major 7th under the tune's D)
        A = bars('D3 A3 D4 F4 | A2 E3 C4 E4 | A2 F3 C#4 F4 | Bb2 F3 D4 F4 | D3 A3 D4 F4 | G2 D3 Bb3 D4 | Bb2 F3 Bb3 D4 | A2 E3 C#4 G4')
        A2 = bars('D3 A3 D4 F4 | A2 E3 C4 E4 | A2 F3 C#4 F4 | Bb2 F3 D4 F4 | D3 A3 D4 F4 | G2 D3 Bb3 D4 | A2 E3 C#4 G4 | D3 A3 D4 F4')
        END = bars('D3 A3 D4 F4 | A2 E3 C4 E4 | A2 F3 C#4 F4 | D3 A3 D4 F4')
    def lead(t0, txt, inst, vel, pan=0., shift=0, rev=.35):
        vel *= LEADV; b = 0 # the tune sits level with the band, not on top (owner, Dec 18 21:33)
        for m, l in ornament(txt):
            if m is not None: M.play(t0 + b * spb, inst, (num(m) if isinstance(m, str) else m) + shift, l * spb * .92, vel * (1.12 if b % 3 == 0 else 1), pan, rev)
            b += l
    def third(t0, txt, inst, vel, pan, ch): # a second voice under the tune, only ever on a note of the chord below (owner, Dec 18)
        b = 0
        for n_, l in tune(txt):
            if n_:
                m = num(n_); pcs = {num(x) % 12 for x in ch[min(int(b // 3), len(ch) - 1)]}
                c = [k for k in range(m - 9, m - 2) if k % 12 in pcs]
                if c: M.play(t0 + b * spb, inst, max(c), l * spb * .9, vel, pan, .4)
            b += l
    def oompah(t0, ch, bass=.42, chord=.2, drum=0.):
        for i, c in enumerate(ch):
            N = [num(x) for x in c]; tt = t0 + i * bar; r = N[0] - (12 if N[0] >= 45 else 0)
            M.play(tt, P['bass'], r, spb * .9, bass * BASSV, -.15, .25)
            for b in (1, 2): [M.play(tt + b * spb, P['chord'], x, spb * .7, chord * .75 * CHORDV, .35, .35) for x in N[2:4]]
            if drum: M.play(tt, P.get('drum', 'frame'), 0, .3, drum * .8, 0, .2)
    def arp(t0, ch, inst, vel, pan=-.4, up=12): # six eighths a bar, up and back: 1 5 8 10 8 5
        for i, c in enumerate(ch):
            N = [num(x) for x in c]; tt = t0 + i * bar; lo = N[1] if N[1] < 60 else N[1] - 12
            for k, m in enumerate((N[0] + 12, lo + 12, N[2] + 12 - up, N[3] + 12 - up, N[2] + 12 - up, lo + 12)):
                M.play(tt + k * spb / 2, inst, m, spb * .45, vel * .7 * CHORDV * (1.15 if k == 0 else 1), pan, .4)
    I = bars('D3 A3 D4 F4 | D3 A3 D4 E4 | D3 A3 D4 F4 | A2 E3 C#4 G4')
    # 1. intro, 4 bars: kalimba broken chords, a low pluck on each 1, one chime
    arp(t, I, P['arp'], .32, .3, 12); [M.play(t + i * bar, P['bass'], num(c[0]) - 12, spb, .35 * BASSV, -.15, .3) for i, c in enumerate(I)]
    M.play(t, P.get('bell', 'chime'), 74, 3, .16, -.4, .6); t += 4 * bar
    # 2. the tune, 8 bars: dulcimer, ornamented; oom-pah-pah under it; a soft drum on 1
    lead(t, GT, P['lead'], .6, .1); oompah(t, A, drum=.22); t += 8 * bar
    # 3. the second tune, 8 bars: dulcimer with the ocarina a third below it; harpsichord broken chords fill the gaps
    lead(t, GT2, P['lead'], .55, .15); third(t, GT2, P['third'], .24, -.2, A2); oompah(t, A2, .38, .14, .24); arp(t, A2, P['arp2'], .17, -.45)
    for i, c in enumerate(A2): # the pad follows the chords bar by bar instead of holding one note (it droned)
        N = [num(x) for x in c]; M.play(t + i * bar, 'choir', N[2], bar * .96, .045, .3, .7); M.play(t + i * bar, 'choir', N[3], bar * .96, .035, -.3, .7)
    t += 8 * bar
    marks['break'] = t
    # 4. breakdown, 6 bars: only kalimba on the beats, a held choir, soft timpani on 1, chimes with the four notes. Still a pulse.
    for i in range(6):
        tt = t + i * bar; BK = ((57, 64, 61), (57, 64, 67), (57, 65, 61), (57, 62, 65), (57, 64, 61), (57, 64, 61))[i] if FIT else (57, 64, 61) # follows the chimes' note
        [M.play(tt + b * spb, P['arp'], m, .4, .3 if b == 0 else .2, .3, .4) for b, m in zip((0, 1, 2), BK)]
        M.play(tt, 'timpani', 45, 1.2, .22, 0, .4)
    for i, m in enumerate((69, 67, 65, 62, 64, 61)): # in the breakdown the pad walks with the chimes' four notes, an octave down
        M.play(t + i * bar, 'choir', m - 12, bar * .96, .06, .3, .7); M.play(t + i * bar, 'choir', 57 if m != 67 else 55, bar * .96, .035, -.3, .7)
    M.line(t, spb, 'A5:3 | G5:3 | F5:3 | D5:3 | E5:3 | C#5:3', P.get('bell', 'chime'), .34, .3, .65); t += 6 * bar
    marks['home'] = t
    # 5. home, 8 bars, the fullest part: the tune on lute with the dulcimer an octave up, broken chords, oom-pah-pah, drum on 1 and 3
    lead(t, GT, P['home'], .62, -.1); lead(t, GT, P['lead'], .3, .2, 12); oompah(t, A2, .4, .15, .26); arp(t, A2, P['arp'], .2, .45)
    for i in range(8): M.play(t + i * bar + 2 * spb, P.get('drum', 'frame'), 0, .2, .1, 0, .2)
    t += 8 * bar
    # 6. ending, 4 bars: the opening phrase, landing on D
    lead(t, 'A4:1 D5:1 F5:1 | E5:2 D5:1 | Db5:2 F5:1 | D5:3', P['lead'], .5); oompah(t, END, .32, .12)
    M.play(t + 3 * bar, P.get('bell', 'chime'), 74, 3, .14, -.4, .6)
    x = M.done(2.2 * ROOM if ROOM < 1 else 2.2)
    if prod: x = produce(x, marks, bar, .3, round(t / bar + 4))
    if LEVEL: x = level(x)
    save(x, f'{OUT}/{name}.mp3', LUFS); print(name, round(x.shape[1] / 44100, 1), 's')
def level(x, sr=44100, most=4.):
    """Evens the song out (owner, Dec 18 22:19: "things all leveled out"): measures each 2 s, pulls loud parts down and quiet parts
    up toward the middle, at most `most` dB either way, gliding so nothing jumps. The breakdown keeps a little of its dip."""
    w = 2 * sr; k = -(-x.shape[1] // w); r = np.array([np.sqrt((x[:, i * w:(i + 1) * w] ** 2).mean() + 1e-12) for i in range(k)])
    db = 20 * np.log10(r); live = db > db.max() - 30; mid = np.median(db[live])
    g = np.where(live, np.clip((mid - db) * .7, -most, most), 0)
    c = np.interp(np.arange(x.shape[1]), np.arange(k) * w + w / 2, g); cs = np.concatenate([[0], np.cumsum(c)]); i = np.arange(c.size); lo = np.clip(i - sr // 2, 0, c.size); hi = np.clip(i + sr // 2, 0, c.size); c = (cs[hi] - cs[lo]) / np.maximum(1, hi - lo) # 1 s glide (a running sum: fast on long songs)
    return x * 10 ** (c / 20)
def produce(x, marks, bar, t0, nbars, sr=44100):
    """Modern production on old instruments (MUS5 take B): tape warmth, a soft low pulse felt more than heard, the whole band
    breathing on each beat 1, the breakdown sinking underwater with the room growing around it, and coming back up for home."""
    n = x.shape[1]; u = np.arange(n) / sr
    if 'breaks' in marks: # a long song has several quiet parts: each one sinks underwater and grows its room
        ws = [np.clip((u - a) / bar, 0, 1) * np.clip((b + bar * .5 - u) / (bar * .5), 0, 1) for a, b in marks['breaks']]
        ss = [np.clip((u - (a - 2 * bar)) / (2 * bar), 0, 1) * np.clip((b + bar - u) / bar, 0, 1) for a, b in marks['breaks']]
        W, SW = np.max(ws, 0), np.max(ss, 0); tb, th = marks['breaks'][0]
    else: tb, th = marks['break'], marks['home']; W = SW = None
    d = .0009 * np.sin(2 * np.pi * .23 * u) + .0005 * np.sin(2 * np.pi * .61 * u + 1) # tape: the pitch drifts a few cents, slowly
    x = np.stack([np.interp(np.arange(n) - d * sr, np.arange(n), c) for c in x])
    lo = np.stack([sosfilt(butter(2, 850, 'low', fs=sr, output='sos'), c) for c in x]) # underwater: the breakdown loses its top
    w = W if W is not None else np.clip((u - tb) / bar, 0, 1) * np.clip((th + bar * .5 - u) / (bar * .5), 0, 1); x = x * (1 - w) + lo * w * .8
    ir = np.exp(-np.arange(int(4 * sr)) / sr / .6) * np.random.default_rng(3).normal(0, 1, int(4 * sr)) * .02 # a bigger room, swelling in
    ir = sosfilt(butter(2, 2500, 'low', fs=sr, output='sos'), ir) # soft room, no fizz
    big = np.stack([fftconvolve(c, ir)[:n] for c in x]); sw = SW if SW is not None else np.clip((u - (tb - 2 * bar)) / (2 * bar), 0, 1) * np.clip((th + bar - u) / bar, 0, 1)
    x = x * (1 - .35 * sw * ROOM) + big * (.2 + .45 * sw) * ROOM
    g = np.ones(n) # breathing: everything dips a little on each beat 1 and swells back
    for k in range(nbars):
        a = int((t0 + k * bar) * sr); m = min(int(.35 * sr), n - a)
        if m > 0: v = np.arange(m) / sr; g[a:a + m] *= 1 - .14 * np.exp(-v / .12) * np.minimum(1, v / .03) # glides down, never steps (a step popped every bar)
    x = x * g
    sub = np.zeros(n) # the low pulse: a soft sine on each 1, A in the breakdown, D elsewhere
    for k in range(nbars):
        tt = t0 + k * bar; hf, bf = marks.get('pulse', (73.4, 55)); f = bf if (any(a <= tt < b for a, b in marks['breaks']) if 'breaks' in marks else tb <= tt < th) else hf; a = int(tt * sr); m = min(int(.5 * sr), n - a)
        if m > 0: v = np.arange(m) / sr; sub[a:a + m] += np.sin(2 * np.pi * f * v) * np.exp(-v / .18) * np.minimum(1, v / .01)
    x = np.stack([sosfilt(butter(1, 3500, 'low', fs=sr, output='sos'), c) for c in x]) # gentle roll-off over the whole top end (owner: still "ringy")
    return x + sub * np.abs(x).max() * .06 # no peak squashing: it crackled when the bass and drum hit together (owner, Dec 18)
def toy2():
    grave('toybox2', True, 'graveyard-toybox2')
def toy3():
    grave('toybox2', True, 'graveyard-toybox3')
def toy4():
    global ROOM
    ROOM = .55; grave('toybox2', True, 'graveyard-toybox4')
def toy5():
    global ROOM, LEADV, BASSV
    ROOM, LEADV, BASSV = .55, .63, .7; grave('toybox2', True, 'graveyard-toybox5')
def toy6(): # the approved Toy Box mix (owner, Dec 18 21:41): the base for the full graveyard song and the other areas
    global ROOM, LEADV, BASSV, CHORDV
    ROOM, LEADV, BASSV, CHORDV = .55, .63, .7, .8; grave('toybox2', True, 'graveyard-toybox6')
def toy7(): # owner, Dec 18 22:19: low chords that fit the tune (still ominous), everything levelled out and quieter
    global ROOM, LEADV, BASSV, CHORDV, FIT, LEVEL, LUFS
    ROOM, LEADV, BASSV, CHORDV, FIT, LEVEL, LUFS = .55, .63, .7, .8, True, True, -29; grave('toybox2', True, 'graveyard-toybox7')
def toy8(): # owner, Dec 18 22:28: round 7 is better; get the part that comes in around 0:15 on the beat, easy for any ear
    global ROOM, LEADV, BASSV, CHORDV, FIT, LEVEL, LUFS, TIGHT
    ROOM, LEADV, BASSV, CHORDV, FIT, LEVEL, LUFS, TIGHT = .55, .63, .7, .8, True, True, -29, True; grave('toybox2', True, 'graveyard-toybox8')
def styles():
    grave('ours', True, 'graveyard-C2')
    for k in ('toybox', 'synth', 'noir'): grave(k, True, f'graveyard-{k}')
def abc():
    grave('ours', False, 'graveyard-A'); grave('old', True, 'graveyard-B'); grave('ours', True, 'graveyard-C')
    for k in INST2:
        M = Mix(9.5); M.line(.2, .66, PHRASE, k, .75, 0, .35, -12 if k == 'muted' else 0); save(M.done(), f'{OUT}/{k}.mp3', -25)
if __name__ == '__main__': {'sheet': sheet, 'grave': grave, 'abc': abc, 'styles': styles, 'toy2': toy2, 'toy3': toy3, 'toy4': toy4, 'toy5': toy5, 'toy6': toy6, 'toy7': toy7, 'toy8': toy8}[sys.argv[1]]()
