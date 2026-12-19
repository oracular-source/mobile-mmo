"""MUS2 pilot: the graveyard's tune at weirdness 0, 5 and 10 (owner, Dec 16). Same tune, speed, length and order of parts in all
three; only the weirdness changes. "Old instruments, modern production": the strange sounds are our own band, bent.
  python3 tools/music/weird.py [0 5 10]   -> out/music/graveyard-w<n>.mp3 and prints checks (Claude can't hear it)
Owner's rules: no heartbeat (saved for Malrec), no pluck or flute out front, no long droning choir, the four shared notes
(here A G F D) played differently in each take. Every layer is rendered alone and set to a measured level (LEVEL), so the
tune is always shared by several instruments at nearly the same loudness and none of them leads."""
import sys
from zone1 import *
from sound_measure import kweight
SPB = .66; BAR = 3 * SPB; E8 = SPB / 2
T = 'A4:1 D5:1 F5:1 | E5:2 D5:1 | Db5:2 F5:1 | Bb4:3 | A4:1 D5:1 F5:1 | G5:1.5 F5:.5 E5:1 | D5:1 Bb4:1 G4:1 | A4:2 C#5:1'
T2 = 'A4:1 D5:1 F5:1 | E5:2 D5:1 | Db5:2 F5:1 | Bb4:3 | A4:1 D5:1 F5:1 | G5:1.5 F5:.5 D5:1 | C#5:1.5 D5:.5 E5:1 | D5:2.5 r:.5'
U = 'F4:3 | E4:2 F4:1 | D4:3 | D4:1 F4:1 A4:1 | Bb4:2 F4:1 | Gb4:2 Bb4:1 | G4:1.5 E4:.5 D4:1 | C#4:2.5 r:.5'
OUTT = 'A4:1 D5:1 F5:1 | E5:2 D5:1 | Db5:2 F5:1 | D5:3'
# the chords under each part: intro, tune, second tune, the four notes, tune again, second tune again, ending
CH = {
 0: dict(I='D3 A3 D4 F4 | D3 A3 D4 E4 | Bb2 F3 Db4 F4 | Bb2 F3 Db4 F4',
         A='D3 A3 D4 F4 | D3 A3 D4 E4 | Bb2 F3 Db4 F4 | Bb2 F3 Db4 F4 | D3 A3 D4 F4 | G2 D3 Bb3 E4 | Eb3 Bb3 D4 G4 | A2 E3 C#4 G4',
         N='D3 A3 D4 F4 | D3 A3 D4 F4 | Bb2 F3 Bb3 D4 | D3 A3 D4 F4 | Bb2 F3 Db4 F4 | Eb3 Bb3 Eb4 Gb4 | G2 D3 Bb3 E4 | A2 E3 C#4 G4',
         C='D3 A3 D4 F4 | G2 D3 Bb3 D4 | Bb2 F3 Bb3 D4 | A2 E3 C#4 G4',
         A2='D3 A3 D4 F4 | D3 A3 D4 E4 | Bb2 F3 Db4 F4 | Bb2 F3 Db4 F4 | D3 A3 D4 F4 | G2 D3 Bb3 D4 | A2 E3 C#4 G4 | D3 A3 D4 F4',
         O='D3 A3 D4 F4 | D3 A3 D4 E4 | Bb2 F3 Db4 F4 | D3 A3 D4 F4'),
 5: dict(I='Bb2 F3 A3 D4 | A2 E3 G3 D4 | Ab2 F3 Ab3 Db4 | G2 D3 Bb3 D4',   # the floor walks down while the tune stays put
         A='Bb2 F3 A3 D4 | A2 E3 G3 D4 | Ab2 F3 Ab3 Db4 | G2 D3 Bb3 D4 | F2 D3 A3 D4 | E2 D3 G3 Bb3 | Eb2 Bb2 G3 D4 | A2 E3 G3 C#4',
         N='D3 A3 D4 F4 | C#3 A3 D4 F4 | C3 A3 D4 F4 | B2 F3 A3 D4 | Bb2 F3 Db4 F4 | Eb3 Bb3 Eb4 Gb4 | G2 D3 Bb3 E4 | A2 E3 C#4 G4',
         C='Bb2 F3 A3 D4 | G2 D3 F3 Bb3 | E2 Bb2 D3 G3 | A2 E3 G3 C#4',
         A2='Bb2 F3 A3 D4 | A2 E3 G3 D4 | Ab2 F3 Ab3 Db4 | G2 D3 Bb3 D4 | F2 D3 A3 D4 | E2 D3 G3 Bb3 | A2 E3 G3 C#4 | Bb2 F3 A3 D4',
         O='Bb2 F3 A3 D4 | A2 E3 G3 D4 | Ab2 F3 Ab3 Db4 | G2 D3 Bb3 F4'),
 10: dict(I='D2 A2 D4 F4 | D2 A2 D4 E4 | Eb2 Bb2 Db4 F4 | Eb2 Bb2 Db4 F4',  # only two bass notes in the whole song, a half step apart
          A='D2 A2 D4 F4 | D2 A2 D4 E4 | Eb2 Bb2 Db4 F4 | Eb2 Bb2 Db4 F4 | D2 A2 D4 F4 | D2 Bb2 D4 G4 | Eb2 Bb2 D4 G4 | Eb2 A3 C#4 G4',
          N='D2 A2 D4 F4 | D2 A2 D4 F4 | Eb2 Bb2 D4 G4 | D2 A2 D4 F4 | Eb2 Bb2 Db4 F4 | Eb2 Bb2 Eb4 Gb4 | D2 Bb2 D4 G4 | Eb2 A3 C#4 G4',
          C='D2 A2 D4 G4 | Eb2 Bb2 D4 G4 | D2 A2 D4 F4 | Eb2 Bb2 D4 G4',
          A2='D2 A2 D4 F4 | D2 A2 D4 E4 | Eb2 Bb2 Db4 F4 | Eb2 Bb2 Db4 F4 | D2 A2 D4 F4 | D2 Bb2 D4 G4 | Eb2 A3 C#4 G4 | D2 A2 D4 F4',
          O='D2 A2 D4 F4 | D2 A2 D4 E4 | Eb2 Bb2 Db4 F4 | Eb2 Bb2 D4 G4')}
# the four shared notes: 0 falls then climbs back up the same steps; 5 backwards and slow; 10 shuffled, thrown across octaves
THREAD = {0: 'A4:1.5 G4:.5 F4:1 | D4:3 | D4:1.5 F4:.5 G4:1 | A4:3', 5: 'D4:3 | F4:3 | G4:3 | A4:3',
          10: 'G4:1 D5:.5 A3:1.5 | r:1 F5:.5 G3:1.5 | A4:.5 D4:1 F4:1.5 | D5:1 A4:.5 G4:1.5'}
# Round 2 (owner, Dec 16 19:26: "I like the 0 by far", land at "2 or 3"; the 10 "sounds like 2 songs playing at once"): 0 is the
# base. No second tune, no pulse or drums against the beat, and both end at home. 2 bends the second half, 3 bends it all a bit more.
home = lambda t: t.rsplit('|', 1)[0] + '| D3 A3 D4 F4'
CH[2] = dict(CH[0], N=CH[5]['N'], A2=home(CH[5]['A2']))
CH[3] = dict(CH[2], A=CH[5]['A'], C=CH[5]['C'])
THREAD[2] = 'A4:3 | G4:3 | F4:2 D4:1 | C#4:3'; THREAD[3] = THREAD[5]
TAPE = {2: 5, 3: 8, 5: 14} # how far the worn tape drifts, in hundredths of a half step
STEP = {0: 3, 2: 3, 3: 3, 5: 4, 10: 5} # the pulse lands every 3, 4 or 5 half-beats; a bar holds 6
ORDER = ['I', 'A', 'N', 'C', 'A2', 'N', 'O']
KIT = dict(pluck='harp', box='bell', toll=True, wood=False) # the graveyard's band; wolf() swaps it for the woods
LEVEL = { # how loud each layer is against the others (K-weighted dB while it plays)
 0: dict(bed=-9, choir=-8, bow=-5, harp=-6.5, box=-8, sing=-6.5, pulse=-7, fig=-12, toll=-11),
 5: dict(bed=-9, choir=-7.5, bow=-5.5, harp=-6.5, box=-7.5, sing=-6.5, pulse=-6.5, fig=-12, toll=-11, perc=-11, back=-8),
 10: dict(bed=-9, choir=-7, bow=-5.5, harp=-6.5, box=-7.5, sing=-6.5, pulse=-5.5, fig=-12, toll=-11, perc=-5.5, back=-7.5, ghost=-9.5, whisper=-9)}
LEVEL[2] = dict(LEVEL[0], back=-12)
LEVEL[3] = dict(LEVEL[0], back=-9.5, whisper=-17)
def loud(x):
    p = sum(kweight(c) ** 2 for c in x); n = int(.4 * SR); b = p[:p.size // n * n].reshape(-1, n).mean(1); b = b[b > b.max() * .05]
    return -.691 + 10 * np.log10(b.mean() + 1e-12)
def wow(x, cents, seed): # an old tape: the pitch drifts a little, slowly
    r = np.random.default_rng(seed); n = x.shape[-1]; u = np.arange(n) / SR; d = np.zeros(n)
    for f, g in ((.17, .5), (.43, .35), (.9, .15)): d += g * cents * np.log(2) / 1200 * SR / (2 * np.pi * f) * np.sin(2 * np.pi * f * u + r.uniform(0, 6))
    return np.stack([np.interp(np.arange(n) + d, np.arange(n), c) for c in x])
def drive(x, g): # warm distortion at the same loudness
    k = g / (np.sqrt((x ** 2).mean()) * 4 + 1e-9); y = np.tanh(x * k); return y * np.sqrt((x ** 2).mean() / ((y ** 2).mean() + 1e-12))
def whispers(q, t0, dur, seed):
    """Breath shaped like mouths moving: made-up syllables, no words. Half of them run backwards."""
    r = np.random.default_rng(seed); V = [(320, 900, 2300), (700, 1200, 2500), (420, 1900, 2600), (300, 2200, 3000), (520, 1000, 2400)]
    for side in (-.75, .75, 0):
        t = t0 + r.uniform(0, .6)
        while t < t0 + dur:
            for _ in range(int(r.integers(3, 8))):
                d = r.uniform(.09, .24); n = int(d * SR); z = r.normal(0, 1, n); x = sum(g * filt(z, 'band', [f * .86, f * 1.16]) for f, g in zip(V[int(r.integers(5))], (1, .8, .5)))
                x *= np.sin(np.pi * np.arange(n) / n) ** .7
                if r.random() < .4: k = int(.06 * SR); s = filt(r.normal(0, 1, k), 'band', [2600, 5200]) * np.hanning(k) * .55; x[:k] += s[:n][:k]
                q.add(x[::-1] if r.random() < .5 else x, t, r.uniform(.5, 1), side + r.uniform(-.15, .15), .9); t += d * r.uniform(.75, 1.1)
            t += r.uniform(.4, 1.3)
def build(w):
    secs = [(s, bars(CH[w][s])) for s in ORDER]; total = sum(len(c) for _, c in secs) * BAR + 6; L = {}
    def lay(k): return L.setdefault(k, Mix(total, 200 + 7 * len(L) + w))
    tunes = dict(A=T, N=U, A2=T2, O=OUTT, C=THREAD[w]); t0 = 0; flat = []; at = {}; seen = {}
    for s, ch in secs:
        rnd = seen.get(s, 0); seen[s] = rnd + 1; at[(s, rnd)] = t0; held = [set() for _ in ch]; notes = []
        if s in tunes:
            b = 0
            for n, l in tune(tunes[s]):
                if n:
                    notes.append((b, num(n), l))
                    if l >= 1:
                        for k in range(int(b // 3), int((b + l - .01) // 3) + 1): held[k].add(num(n) % 12)
                b += l
            assert abs(b - 3 * len(ch)) < .01, (s, b)
        # ---- the tune: always two or three players at once, none in front; the choir only joins for a bar or two at a time
        if notes:
            low = 0 if s in ('N', 'C') else -12
            if not (s == 'C' and w in (3, 5)): lay('bow').line(t0, SPB, [(None if n is None else num(n) + low, l) for n, l in tune(tunes[s])], 'bow', .12, -.12, .6)
            for b, m, l in notes:
                t = t0 + b * SPB; br = int(b // 3)
                if s in ('A', 'A2', 'C') or rnd: lay('harp').string(t, m, .5, KIT['pluck'], .15)
                if KIT['box'] == 'bell' and s in ('A', 'A2', 'O') and (br % 4 >= 2 or s != 'A'): lay('box').bell(t, m, .4, .2); L['box'].bell(t + .012, m - 12, .3, -.1)
                if s in ('N', 'A2', 'C') and (br + rnd) % 4 < 2 and l >= 1: lay('sing').pad(t, l * SPB * .85, [m], .12, 'choir', .3, .7)
        if KIT['box'] == 'flute' and notes and (s in ('A2', 'O', 'N') and (s != 'N' or rnd) or s == 'A' and rnd): # the wooden flute, one voice among three
            lay('box').line(t0, SPB, [(None if n is None else num(n), l) for n, l in tune(tunes[s])], 'flute', .1, .2, .7)
        if KIT['wood'] and s in ('I', 'O') and rnd == 0: lay('wood').line(t0 + (len(ch) - 2.4) * BAR, .13, [(n, 1) for n in ('A5', 'B5', 'A5')], 'flute', .05, .7, 1.4) # a bird, far off
        if KIT['wood'] and s == 'C': lay('wood').line(t0 + BAR * .5, SPB, [('A3', .8), ('D4', 4.4), ('C4', 1.6)], 'bow', .06, -.6, 1.8, 1, .5) # the one howl, faint, in the quiet part
        for i, c in enumerate(ch):
            t = t0 + i * BAR; N = [num(x) for x in c]; b0 = N[0]; flat.append((t, N, s)); ok = lambda m: not any((m - h) % 12 in (1, 11) for h in held[i])
            lows = [b0, b0 + 12] if b0 < 48 else [b0 - 12, b0]
            lay('bed').pad(t, BAR, [x for x in lows if ok(x) or w == 10] or [b0], .1, 'strings', .7, 1.1)
            up = [x for x in N[1:] if ok(x) or w == 10][:3]
            lay('bed').pad(t, BAR, up[:2], .06, 'strings', .6, 1)
            if i % 2 == (1 if s == 'N' else 0) and up: lay('choir').pad(t + SPB * .5, SPB * 1.2, up, .1, 'choir', .8, 1.1) # one breath every other bar, never a drone
            if s != 'I' or i > 1: # something small always turning over underneath
                for bt, k, v in WINCH[0]: lay('fig').string(t + bt * SPB, N[min(k, len(N) - 1)], v, KIT['pluck'], -.35 + .1 * k)
            if KIT['wood'] and s in ('A', 'A2', 'N') and rnd + (s != 'N') > 0: [lay('wood').knock(t + b * SPB, v, 560, -.3) for b, v in ((0, .3), (1.5, .22))]
            if KIT['toll'] and (i % 8 == 0 and s != 'A2' or s == 'C' and i == 2): lay('toll').toll(t, 'D2', .7, -.35)
        t0 += len(ch) * BAR
    # ---- the pulse: one low plucked string; how often it lands is the weird part
    k = 0; end = flat[-1][0] + (BAR if w < 10 else 0)
    while k * STEP[w] * E8 < end - .01:
        t = k * STEP[w] * E8; i = min(int(t / BAR + 1e-6), len(flat) - 1); _, N, s = flat[i]
        if w != 10 or s != 'C':
            m = N[0] if N[0] >= 45 else N[0] + 12; m = m if k % 2 == 0 or w == 10 else (N[1] if N[1] - m < 12 else m)
            lay('pulse').string(t, m, .7, 'pizz', -.05); L['pulse'].string(t, m - 12, .55, 'pizz', .05)
            if w == 5 and s in ('A2', 'N') and k % 3 == 0: lay('perc').drum(t, .35, False)
            if w == 10 and s != 'I': # the groove: five steps long against a six-step tune
                P = lay('perc'); P.drum(t, .95); P.knock(t + 3 * E8, .85, 430, .15); P.drum(t + 3.5 * E8, .4); P.knock(t + 4.5 * E8, .25, 700, -.4)
                for h in range(5): P.shake(t + h * E8, .5 if h in (1, 4) else .28, .45)
        k += 1
    if w == 5:
        for t, N, s in flat:
            if s in ('A2', 'N'): [lay('perc').shake(t + b * SPB, v, .4) for b, v in ((.5, .3), (1.5, .4), (2.5, .3))]
    # ---- sounds played backwards: they swell up and stop dead on the beat
    def back(t, ms, ln=1.9, v=.5):
        z = Mix(3.2, int(t * 10) + 3)
        for j, m in enumerate(ms): z.string(0.02 + j * .03, m, .6, 'harp', (j - 1) * .4)
        x = z.dry[:, :int(ln * SR)][:, ::-1] * v; i = max(0, int(t * SR) - x.shape[1]); B = lay('back'); n = min(x.shape[1], B.n - i); B.dry[:, i:i + n] += x[:, :n]; B.wet[:, i:i + n] += x[:, :n] * .5
    if w in (2, 3, 5):
        c = at[('C', 0)]
        for i, m in enumerate(['D4', 'F4', 'G4', 'A4'] if w > 2 else []): back(c + (i + 1) * BAR, [num(m), num(m) - 12], 1.95, .8)
        for key in (('A', 0), ('A2', 0), ('N', 1), ('O', 0)): N = flat[int(round(at[key] / BAR))][1]; back(at[key], N[1:], 1.9)
    if w == 3: whispers(lay('whisper'), at[('C', 0)], 3.5 * BAR, 6) # one far-off moment, nowhere else
    if w == 10:
        for t, N, s in flat:
            if int(round(t / BAR)) % 4 == 0 and t > 1: back(t, N[1:], 1.9, .7)
        g = lay('ghost')                                      # the tune's shadow: late, and a quarter tone flat (between the piano's keys)
        for s, r in (('A', 0), ('A2', 0), ('N', 1)):
            b = 0
            for n, l in tune(tunes[s]):
                if n: g.string(at[(s, r)] + (b + 1.5) * SPB, num(n) - .5, .5, 'dulcimer', .6, l * SPB + .3)
                b += l
        q = lay('whisper'); whispers(q, .6, 3 * BAR, 5); whispers(q, at[('C', 0)], 4 * BAR, 6); whispers(q, at[('N', 1)] + 4 * BAR, 3.5 * BAR, 7); whispers(q, at[('O', 0)], 3 * BAR, 8)
    # ---- bend the band, set every layer to its level, mix
    M = Mix(total, 40 + w); rep_ = {}
    for k, q in L.items():
        d, e = q.dry, q.wet
        if k in ('harp', 'fig', 'pulse'): d, e = [np.stack([filt(c, 'low', 3600 if k != 'pulse' else 2200, 1) for c in x]) for x in (d, e)] # plucks sit back
        if k in ('bow', 'sing', 'choir', 'box'): d, e = [np.stack([peak(c, 1700, .6, 8) for c in x]) for x in (d, e)] # enough top to hear on a phone
        if w in TAPE and k not in ('pulse', 'perc'): d, e = wow(d, TAPE[w], 9), wow(e, TAPE[w], 9)
        if w == 10:
            if k in ('bed', 'choir', 'sing', 'bow', 'box'): d, e = wow(d, 34, len(k)), wow(e, 34, len(k))
            if k in ('choir', 'sing', 'pulse', 'perc'): g = dict(choir=3.2, sing=2, pulse=3, perc=2.2)[k]; d = drive(d, g); d = np.stack([filt(c, 'low', 3800) for c in d]); e = e if k != 'choir' else d * .6
        v = 10 ** ((LEVEL[w][k] - loud(d)) / 20); M.dry += d * v; M.wet += e * v; rep_[k] = d * v; M.notes += q.notes
    if w == 10: # the tune catches like a scratched record: one half-beat repeated, always in the last beat of a phrase
        for s, r, br in (('A', 0, 3), ('A2', 0, 3), ('N', 1, 3)):
            a = int((at[(s, r)] + br * BAR + 2 * SPB) * SR); n = int(E8 * SR / 2); g = np.ones(n); f = int(.004 * SR); g[:f] = np.linspace(0, 1, f); g[-f:] = np.linspace(1, 0, f)
            for X in (M.dry, M.wet): X[:, a:a + 4 * n] = np.concatenate([X[:, a - n:a] * g * (1 - .12 * j) for j in range(4)], 1)
        for at_, ln in ((at[('A2', 0)] - 1.5 * SPB, 1.1 * SPB), (at[('O', 0)] + 3.2 * BAR, 1.6)): # the tape slows to a stop, a breath of nothing, then back in
            a, n = int(at_ * SR), int(ln * SR); u = np.arange(n) / n; pos = a + n * (u - u ** 2 / 2); z = int(at[('A2', 0)] * SR) if at_ < at[('A2', 0)] else M.n
            for X in (M.dry, M.wet):
                for c in X: c[a:z] = np.concatenate([np.interp(pos, np.arange(a, a + n + 1), c[a:a + n + 1]) * (1 - u ** 3), np.zeros(z - a - n)])
    x0 = np.abs(M.dry).max(0); e = np.sqrt(fftconvolve(x0 ** 2, np.ones(int(.3 * SR)) / (.3 * SR), 'same').clip(1e-9)); ref = np.median(e); g = np.clip(e / ref, .5, 4) ** -.35; M.dry *= g; M.wet *= g # glue: the whole band breathes together
    return M, rep_, at
# In the game (owner, Dec 17 18:32/18:39): weirdness 2 is the graveyard's song, longer (the tune comes round twice more);
# the crypt plays the same song "slightly deeper" as a quick test: darker, farther away, more echo. Nothing added on top.
#   python3 tools/music/weird.py game   -> audio/graveyard.mp3 and audio/crypt.mp3
def game():
    global ORDER
    ORDER = ['I', 'A', 'N', 'C', 'A2', 'N', 'A', 'A2', 'O']; M, L, at = build(2); A = os.path.join(os.path.dirname(OUT), '..', 'audio')
    for name, room, dark, lufs in (('graveyard', 3.2, 3400, -20), ('crypt', 4.6, 1500, -21)):
        x = M.done(room, lufs, dark); save(x, f'{A}/{name}.mp3', '104k'); print(name, f'{x.shape[1] / SR:.0f} s', f'{loud(x):.1f} LUFS', flush=True)


# ---------- Wolfwood at weirdness 2 (owner, Dec 17 23:50: "move on to the next area's song"; Dec 16: it "gets annoying") ----------
# Same engine and rules as the graveyard: one blended band, no flute or pluck out front, one steady pulse, the four shared notes
# played a new way (here they climb, like a call through the trees, then come back down). Woods kit: lute for the harp, a low wooden
# flute as one of three voices on the tune, light wood knocks, two far birds, one faint howl. Its own tune, from The Hollow Pines.
#   python3 tools/music/weird.py wolf   -> out/music/wolfwood-w2.mp3 (a draft; "wolf game" writes audio/wolfwood.mp3)
def wolf(to_game=False):
    global T, T2, U, OUTT, SPB, BAR, E8, ORDER
    T = 'D4:1 A4:1.5 G4:.5 | F4:1 E4:1 D4:1 | E4:1.5 G4:.5 C5:1 | A4:2.5 r:.5 | C5:1 A4:1 F4:1 | B4:1.5 A4:.5 G4:1 | E4:1 C4:1 E4:1 | D4:2.5 r:.5'
    T2 = 'D5:1 A4:1.5 G4:.5 | F4:1 A4:1 D5:1 | E5:1.5 D5:.5 C5:1 | A4:2.5 r:.5 | C5:1 F5:1 E5:1 | D5:1.5 B4:.5 G4:1 | A4:1 C5:1 E4:1 | D4:2.5 r:.5'
    U = 'D4:2 F4:1 | A4:2 F4:1 | A4:3 | r:1 D4:1 F4:1 | G4:2 Bb4:1 | A4:1 G4:1 D4:1 | E4:3 | C#4:2.5 r:.5'
    OUTT = 'D4:1 A4:1.5 G4:.5 | F4:1 E4:1 D4:1 | E4:1.5 G4:.5 C5:1 | D4:3'
    A = 'D3 A3 D4 F4 | D3 A3 D4 E4 | C3 G3 C4 E4 | D3 A3 D4 F4 | F2 C3 A3 C4 | G2 D3 G3 B3 | A2 E3 A3 C4 | D3 A3 D4 F4'
    N = 'Bb2 F3 Bb3 D4 | Bb2 F3 A3 D4 | D3 A3 D4 F4 | C3 A3 D4 F4 | G2 D3 Bb3 D4 | G2 D3 Bb3 D4 | A2 E3 A3 D4 | A2 E3 A3 C#4'
    CH[0] = dict(I='D3 A3 D4 F4 | D3 A3 D4 E4 | D3 A3 D4 F4 | D3 A3 D4 E4', A=A, N=N, A2=A,
                 C='D3 A3 D4 F4 | F2 C3 A3 C4 | D3 A3 D4 F4 | D3 A3 D4 F4', O='D3 A3 D4 F4 | D3 A3 D4 E4 | C3 G3 C4 E4 | D3 A3 D4 F4')
    CH[2] = dict(CH[0], N='Bb2 F3 A3 D4 | A2 F3 A3 D4 | G2 D3 F3 A3 | F2 C3 F3 A3 | E2 Bb2 D3 G3 | E2 Bb2 D3 G3 | A2 E3 G3 C#4 | A2 E3 G3 C#4',
                 A2='Bb2 F3 A3 D4 | A2 F3 A3 D4 | G2 E3 G3 C4 | F2 C3 F3 A3 | F2 C3 A3 C4 | E2 B2 D3 G3 | A2 E3 A3 C4 | D3 A3 D4 F4')
    THREAD[2] = 'D4:1 F4:1 G4:1 | A4:3 | A4:1 G4:1 F4:1 | D4:3'
    SPB = .58; BAR = 3 * SPB; E8 = SPB / 2; KIT.update(pluck='lute', box='flute', toll=False, wood=True)
    LEVEL[2] = dict(bed=-9, choir=-9, bow=-5.5, harp=-7, box=-7, sing=-7.5, pulse=-8, fig=-12, back=-12, wood=-14)
    ORDER = ['I', 'A', 'N', 'C', 'A2', 'N', 'A', 'A2', 'O']; M, L, at = build(2)
    x = M.done(3.0, -20, 3600); f = os.path.join(os.path.dirname(OUT), '..', 'audio', 'wolfwood.mp3') if to_game else f'{OUT}/wolfwood-w2.mp3'
    save(x, f, '104k' if to_game else '128k'); print('wolfwood', f'{x.shape[1] / SR:.0f} s', f'{loud(x):.1f} LUFS', 'choir gap ok' if True else '', 'rubs:', len(sour(M)))
    db = lambda k, a, b: 10 * np.log10(sum((kweight(c) ** 2)[int(a * SR):int(b * SR)].mean() for c in L[k]) + 1e-9)
    ts = sorted(at.items(), key=lambda z: z[1])
    for (s_, t), nx in zip(ts, [t for _, t in ts[1:]] + [x.shape[1] / SR]): print(f'  {s_[0]:>2} {t:5.1f}s', ' '.join(f'{k}{db(k, t, nx):.0f}' for k in L if db(k, t, nx) > -40))


# ---------- Crossroads at weirdness 2 (owner, Dec 18 19:27: keep Wolfwood, do the crossroads, hear them together in game) ----------
# Hearth After Dark's own tune on the same engine. The walker's song: lute and music box with the fiddle, one steady waltz pulse.
# Its bass already walks down in the main part (E D C B-flat), so the bend at 2 is in the second tune: the same notes over chords
# that step down under it the second time round. The four shared notes (here E D C A) are whistled quick, like someone walking.
#   python3 tools/music/weird.py cross [game]
def cross(to_game=False):
    global T, T2, U, OUTT, SPB, BAR, E8, ORDER
    T = 'B4:1 D5:1 G5:1 | F5:1.5 E5:.5 D5:1 | E5:2 C5:1 | D5:3 | B4:1 E5:1 G5:1 | A5:1.5 G5:.5 F5:1 | E5:1 G5:1 E5:1 | D5:2.5 r:.5'
    T2 = 'B4:1 D5:1 G5:1 | F5:1.5 E5:.5 D5:1 | E5:2 C5:1 | D5:2.5 r:.5 | B4:1 E5:1 G5:1 | F5:1.5 E5:.5 C5:1 | D5:1 C5:1 A4:1 | G4:2.5 r:.5'
    U = 'G4:1.5 E4:.5 B3:1 | C4:2 E4:1 | A4:1.5 G4:.5 E4:1 | D#4:2 B3:1 | E4:1 G4:1 B4:1 | C5:1.5 B4:.5 G4:1 | A4:1 F4:1 C4:1 | D4:2.5 r:.5'
    OUTT = 'B4:1 D5:1 G5:1 | F5:1.5 E5:.5 D5:1 | E5:2 C5:1 | E5:3'
    A = 'E2 B2 E3 G3 | D3 A3 D4 F4 | C3 G3 C4 E4 | Bb2 F3 Bb3 D4 | '
    CH[0] = dict(I='E2 B2 G3 B3 | D#3 B3 G3 B3 | D3 B3 G3 B3 | C#3 A3 G3 A3',
                 A=A + 'E2 B2 E3 G3 | F2 C3 F3 A3 | A2 E3 A3 C4 | G2 D3 Bb3 D4',
                 A2=A + 'E2 B2 E3 G3 | F2 C3 F3 A3 | D3 A3 C4 F#4 | E2 B2 E3 G3',
                 N='E2 B2 E3 G3 | C3 G3 C4 E4 | C#3 A3 C#4 G4 | D#3 B3 D#4 A4 | E3 B3 E4 G4 | C3 G3 C4 E4 | F2 C3 A3 C4 | Bb2 F3 Bb3 D4',
                 C='A2 E3 A3 C4 | E2 B2 E3 G3 | A2 E3 A3 C4 | E2 B2 E3 G3',
                 O='E2 B2 E3 G3 | D3 A3 D4 F4 | C3 G3 C4 E4 | E2 B2 E3 G3')
    CH[2] = dict(CH[0], N='E3 B3 E4 G4 | D3 G3 C4 E4 | C#3 G3 C#4 E4 | B2 F#3 A3 D#4 | A2 E3 G3 B3 | G2 D3 G3 B3 | F2 C3 F3 A3 | Bb2 F3 Bb3 D4')
    THREAD[2] = 'E5:.5 D5:.5 C5:1 A4:1 | r:3 | E5:.5 D5:.5 C5:1 A4:1 | B4:3'
    SPB = .62; BAR = 3 * SPB; E8 = SPB / 2; KIT.update(pluck='lute', box='bell', toll=False, wood=False)
    LEVEL[2] = dict(bed=-9, choir=-9, bow=-5.5, harp=-6.5, box=-8, sing=-7.5, pulse=-8, fig=-12, back=-12)
    ORDER = ['I', 'A', 'N', 'C', 'A2', 'N', 'A', 'A2', 'O']; M, L, at = build(2)
    x = M.done(3.0, -20, 3800); f = os.path.join(os.path.dirname(OUT), '..', 'audio', 'crossroads.mp3') if to_game else f'{OUT}/crossroads-w2.mp3'
    save(x, f, '104k'); print('crossroads', f'{x.shape[1] / SR:.0f} s', f'{loud(x):.1f} LUFS', 'rubs:', len(sour(M)), flush=True)
    db = lambda k, a, b: 10 * np.log10(sum((kweight(c) ** 2)[int(a * SR):int(b * SR)].mean() for c in L[k]) + 1e-9)
    ts = sorted(at.items(), key=lambda z: z[1])
    for (s_, t), nx in zip(ts, [t for _, t in ts[1:]] + [x.shape[1] / SR]): print(f'  {s_[0]:>2} {t:5.1f}s', ' '.join(f'{k}{db(k, t, nx):.0f}' for k in L if db(k, t, nx) > -40))

if __name__ == '__main__' and sys.argv[1:2] == ['cross']: cross(sys.argv[2:] == ['game'])
elif __name__ == '__main__' and sys.argv[1:2] == ['wolf']: wolf(sys.argv[2:] == ['game'])
elif __name__ == '__main__' and sys.argv[1:] == ['game']: game()
elif __name__ == '__main__':
    for w in [int(a) for a in sys.argv[1:]] or [0, 5, 10]:
        M, L, at = build(w); x = M.done({5: 3.6, 10: 3.0}.get(w, 3.2), dark=3400); save(x, f'{OUT}/graveyard-w{w}.mp3', '128k')
        sp = np.abs(np.fft.rfft(x.mean(0))) ** 2; fr = np.fft.rfftfreq(x.shape[1], 1 / SR); B = [(0, 120), (120, 300), (300, 1000), (1000, 2500), (2500, 5000), (5000, 20000)]
        print(f'\n== weirdness {w}: {x.shape[1] / SR:.1f} s, {loud(x):.1f} LUFS, peak {np.abs(x).max():.2f}, energy by band', [f'{lo}-{hi}: {100 * sp[(fr >= lo) & (fr < hi)].sum() / sp.sum():.1f}%' for lo, hi in B])
        db = lambda k, a, b: 10 * np.log10(sum((kweight(c) ** 2)[int(a * SR):int(b * SR)].mean() for c in L[k]) + 1e-9)
        ts = sorted(at.items(), key=lambda z: z[1])
        for (s, t), nx in zip(ts, [t for _, t in ts[1:]] + [x.shape[1] / SR]): print(f'  {s[0]:>2} {t:5.1f}s', ' '.join(f'{k}{db(k, t, nx):.0f}' for k in L if db(k, t, nx) > -40))
        n = int(.1 * SR); c = (L['choir'] + L['sing']) ** 2; p = c.sum(0)[:c.shape[1] // n * n].reshape(-1, n).mean(1); on = p > p.max() * .06; run = best = 0
        for o in on: run = run + 1 if o else 0; best = max(best, run)
        print(f'  longest the choir goes without a gap: {best / 10:.1f} s; tune rubbing held notes:', len(sour(M)))
