"""Town 1's music, three takes (owner, Dec 15: "Final Fantasy mixed with OSRS... beautiful, but also mysterious and dark; the
town should feel homey"; one piece that comes and goes with quiet gaps). All tunes are our own.
  python3 tools/music/town.py [a b c]   writes out/music/town-<take>.mp3 and prints checks (Claude can't hear it)
A Hearth: lute and recorder, homiest. B Lantern Light: harp, flute and strings, the even mix. C Old Bells: music box, choir
and low strings, the most mysterious, with a warm middle."""
import os, sys
import numpy as np
from band import *
OUT = os.path.join(os.path.dirname(os.path.dirname(HERE)), 'out', 'music'); os.makedirs(OUT, exist_ok=True)
def bars(txt): return [b.split() for b in txt.split('|')]

def hearth():
    spb = .62; q = Mix(40 * 3 * spb + 6, 11); bar = 3 * spb
    A = 'G2 D3 G3 B3 D4 | F2 C3 A3 C4 F4 | C3 G3 C4 E4 G4 | G2 D3 G3 B3 D4 |'
    A1 = A + 'G2 D3 G3 B3 D4 | D3 A3 D4 F4 A4 | C3 G3 C4 E4 G4 | D3 A3 D4 G4 A4'
    A2 = A + 'E3 B3 E4 G4 B4 | F2 C3 A3 C4 F4 | D3 A3 C4 F#4 A4 | G2 D3 G3 B3 D4'
    B = 'E2 B2 E3 G3 B3 | C3 G3 C4 E4 G4 | A2 E3 A3 C4 E4 | B2 F#3 A3 D#4 F#4 | E2 B2 E3 G3 B3 | C3 G3 C4 E4 G4 | F2 C3 A3 C4 F4 | D3 A3 D4 F#4 A4'
    ch = bars(A) [:4] + bars(A1) + bars(A2) + bars(B) + bars(A2) + bars('C3 G3 C4 E4 G4 | F2 C3 A3 C4 F4 | G2 D3 G3 B3 D4 | G2 D3 G3 B3 G4')
    for i, c in enumerate(ch):
        t = i * bar; soft = .72 if i < 4 or i > 35 else 1; last = i == len(ch) - 1
        if last:
            for k, n in enumerate(c): q.string(t + k * .07, n, .5, 'lute', -.2)
            break
        pat = [(0, 0, .75), (1, 2, .4), (1.5, 3, .36), (2, 4, .42), (2.5, 3, .34)] if i % 2 == 0 else [(0, 0, .72), (.5, 1, .34), (1, 2, .4), (1.5, 3, .36), (2, 4, .42)]
        for b, k, v in pat: q.string(t + b * spb, c[k], v * soft, 'lute', -.25)
        if 12 <= i < 36: q.drum(t, .5); q.drum(t + 2 * spb, .22, False)
    M1 = 'B4:1 D5:1 G5:1 | F5:1.5 E5:.5 D5:1 | E5:2 C5:1 | D5:3 | B4:1 D5:1 G5:1 | A5:1.5 G5:.5 F5:1 | E5:1 G5:1 E5:1 | D5:2.5 r:.5'
    M2 = 'B4:1 D5:1 G5:1 | F5:1.5 E5:.5 D5:1 | E5:2 C5:1 | D5:2.5 r:.5 | B4:1 E5:1 G5:1 | F5:1.5 E5:.5 C5:1 | D5:1 C5:1 A4:1 | G4:2.5 r:.5'
    MB = 'G5:1.5 E5:.5 B4:1 | C5:2 E5:1 | A5:1.5 G5:.5 E5:1 | D#5:2 B4:1 | E5:1 G5:1 B5:1 | C6:1.5 B5:.5 G5:1 | A5:1 F5:1 C5:1 | D5:2.5 r:.5'
    q.line(4 * bar, spb, tune(M1), 'flute', 0.124, .2)
    q.line(12 * bar, spb, tune(M2), 'flute', 0.130, .2)
    q.line(20 * bar, spb, tune(MB.replace('5:', '4:').replace('B4:1 |', 'B3:1 |').replace('6:', '5:')), 'bow', 0.128, .15) # the fiddle takes the darker middle, low
    for n, (a, b) in zip(range(8), [(0, 0)] * 8): q.pad((20 + n) * bar, bar, ch[20 + n][2:4], .05, 'strings', .5, .8)
    q.line(28 * bar, spb, tune(M2), 'flute', 0.130, .2)
    b = 28 * bar # a second lute runs thirds under the last tune
    for nm, ln in tune('G4:1 B4:1 D5:1 | A4:1.5 G4:.5 F4:1 | C5:2 G4:1 | B4:3 | G4:1 B4:1 E5:1 | C5:1.5 A4:.5 A4:1 | F#4:1 A4:1 F#4:1 | B3:3'): q.string(b, nm, .38, 'lute', .35); b += ln * spb
    q.line(36 * bar, spb, tune('E5:2 C5:1 | A4:1.5 C5:.5 F5:1 | D5:6'), 'flute', 0.099, .2)
    return q, 'A'

def lantern():
    spb = 60 / 74; bar = 4 * spb; q = Mix(33 * bar + 5, 22)
    AA = 'A2 E3 A3 B3 C4 E4 | F2 C3 A3 C4 E4 A4 | E3 G3 C4 E4 G4 C5 | G2 D3 G3 B3 D4 G4 | D3 A3 C4 F4 A4 C5 | C3 E3 A3 C4 E4 A4 | Bb2 F3 A3 D4 F4 A4 | E3 B3 E4 A4 B4 E5'
    A2 = 'A2 E3 A3 B3 C4 E4 | F2 C3 A3 C4 E4 A4 | E3 G3 C4 D4 G4 C5 | G2 D3 G3 B3 D4 G4 | D3 A3 C4 F4 A4 C5 | F2 C3 A3 C4 E4 A4 | E2 B2 E3 A3 B3 E4 | A2 E3 A3 C4 E4 A4'
    BB = 'F2 C3 F3 A3 C4 F4 | G2 D3 G3 B3 D4 G4 | E2 B2 E3 G3 D4 G4 | A2 E3 A3 C4 E4 A4 | D3 A3 C4 F4 A4 C5 | G2 D3 G3 B3 D4 G4 | C3 G3 C4 D4 E4 G4 | E2 B2 E3 G#3 B3 E4'
    EN = 'A2 E3 A3 B3 C4 E4 | F2 C3 A3 C4 E4 A4 | Bb2 F3 A3 D4 F4 A4 | E3 B3 E4 A4 B4 E5 | A2 E3 A3 C#4 E4 B4'
    ch = bars(AA)[:2] + bars(AA) + bars(A2) + bars(BB) + bars(EN)
    up = [0, 1, 2, 3, 4, 5, 4, 2]; dn = [0, 2, 3, 4, 5, 4, 3, 1]
    for i, c in enumerate(ch):
        t = i * bar; c = list(c)
        if i == len(ch) - 1:
            for k, n in enumerate(c + ['C#5', 'E5']): q.string(t + k * .13, n, .5 - k * .02, 'harp', -.3 + k * .1)
            break
        for k, j in enumerate(up if i % 2 == 0 else dn):
            n = c[j]
            if i in (9, 29) and k >= 4 and n == 'A4': n = 'G#4' # the held note gives way
            if i == 16 and k >= 4 and n == 'A3': n = 'G#3'
            q.string(t + k * spb / 2, n, (.62 if k == 0 else .36 + .06 * (k % 2 == 0)) * (.66 if 18 <= i < 26 else .58) * (.8 if k == 0 else 1), 'harp', -.35 + .12 * j)
        if i >= 10: v = [midi(x) for x in c[1:4]]; q.pad(t, bar, [midi(c[0])] + v if i >= 18 else v, .075 if i < 18 else .1, 'strings', .8 if i != 10 else 2, 1.1)
    M = 'E5:3 D5:.5 C5:.5 | A4:2 C5:1 B4:1 | G4:3 A4:.5 B4:.5 | D5:2 B4:2 | F5:2.5 E5:.5 D5:1 | C5:2 E5:2 | D5:2 F5:1 D5:1 | E5:3 r:1'
    b = 2 * bar # the tune first on the lute, plain and close, like someone playing by the fire
    for nm, ln in tune(M):
        if nm: q.string(b, nm, 1.0, 'lute', .12)
        b += ln * spb
    q.line(10 * bar, spb, tune('E5:2 A5:1.5 G5:.5 | E5:1 C5:3 | G4:1 C5:1 D5:2 | E5:1 D5:3 | F5:1.5 E5:.5 D5:1 C5:1 | A4:2 C5:2 | A4:1 B4:1 G#4:2 | A4:3 r:1'), 'flute', 0.124, .15)
    q.line(18 * bar, spb, tune('A5:2 G5:1 F5:1 | G5:1.5 F5:.5 D5:2 | E5:1 G5:2 B4:1 | C5:3 B4:.5 C5:.5 | D5:1.5 E5:.5 F5:2 | E5:1 D5:1 B4:2 | C5:3 D5:1 | E5:3 r:1'), 'flute', 0.130, .15)
    q.line(18 * bar, spb, tune('C4:4 | B3:4 | G3:2 B3:2 | A3:4 | A3:2 C4:2 | B3:4 | G3:4 | G#3:3 r:1'), 'bow', 0.104, -.2)
    b = 26 * bar
    for nm, ln in tune('E5:3 D5:.5 C5:.5 | A4:2 C5:1 B4:1 | D5:2 C5:1 A4:1 | B4:3 r:1 | E5:4'):
        if nm: q.string(b, nm, .9, 'lute', .12)
        b += ln * spb
    q.line(30 * bar, spb, tune('E5:4'), 'flute', 0.062, .15)
    return q, 'B'

def bells():
    spb = 60 / 66; bar = 4 * spb; q = Mix(25 * bar + 5, 33)
    AA = 'E2 B2 G3 B3 E4 | D#3 B3 G3 B3 E4 | D3 B3 G3 B3 E4 | C#3 A3 E3 A3 E4 | C3 G3 B3 E4 G4 | A2 E3 C4 E4 F#4 | B2 F#3 B3 E4 F#4 | B2 F#3 A3 D#4 F#4'
    BB = 'G2 D3 G3 B3 D4 | F#2 D3 A3 D4 F#4 | E2 B2 G3 B3 D4 | C3 G3 B3 E4 G4 | B2 G3 B3 D4 G4 | A2 E3 C4 E4 G4 | D3 A3 D4 G4 A4 | G2 D3 G3 B3 D4'
    ch = bars(AA)[:1] * 2 + bars(AA) + bars(BB) + bars(AA)[:4] + bars('C3 G3 B3 E4 G4 | A2 E3 C4 E4 F#4 | E2 B2 G3 B3 F#4')
    for i, c in enumerate(ch):
        t = i * bar; warm = 10 <= i < 18
        if warm: # the homey middle: a lute walks in
            for b, k, v in ((0, 0, .7), (1, 2, .36), (1.5, 3, .34), (2, 1, .42), (2.5, 3, .34), (3, 4, .4), (3.5, 3, .32)): q.string(t + b * spb, c[k], v, 'lute', -.2)
            q.pad(t, bar, c[2:4], .07, 'strings', .8, 1.1)
        else:
            q.pad(t, bar, [midi(c[0]), midi(c[0]) + (7 if c[0] == 'C3' else 12)], .085, 'strings', .9 if i else 2.2, 1.3)
            q.pad(t, bar, sorted(midi(x) for x in c[2:4]), .075 if i > 1 else .05, 'choir', 1.2, 1.5)
            if 2 <= i < 24:
                for b, k in ((.5, 2), (1.5, 3), (2.5, 4), (3.5, 3)): q.string(t + b * spb, c[k], .26, 'harp', .3)
    M = 'B4:2 G5:2 | F#5:3 B4:1 | E5:2 G5:1 F#5:1 | E5:3 C#5:1 | E5:2 B5:2 | A5:1.5 G5:.5 F#5:1 E5:1 | E5:1 F#5:3 | D#5:3 r:1'
    def box(t, txt, v):
        for nm, ln in tune(txt):
            if nm: q.bell(t, midi(nm) + 12, v, .15); q.bell(t + .012, midi(nm), v * .5, -.1)
            t += ln * spb
    box(0, 'r:2 B4:.5 E5:.5 G5:1 | r:2 B4:.5 D#5:.5 F#5:1', .28); box(2 * bar, M, .5)
    q.line(10 * bar, spb, tune('D5:1 G5:2 A5:1 | F#5:3 D5:1 | E5:1 G5:2 F#5:.5 E5:.5 | B4:1 E5:2.5 r:.5 | D5:2 G5:1 B5:1 | A5:1.5 G5:.5 E5:2 | G5:1 A5:1 D5:2 | G5:3 r:1'), 'flute', 0.124, .1)
    q.line(14 * bar, spb, tune('G3:4 | C4:4 | D4:2 A3:2 | B3:3 r:1'), 'bow', 0.096, -.25)
    box(18 * bar, 'B4:2 G5:2 | F#5:3 B4:1 | E5:2 G5:1 F#5:1 | E5:3 C#5:1 | E5:2 B5:2 | A5:1.5 G5:.5 F#5:1 E5:1 | F#5:1 E5:1 B4:2', .46)
    return q, 'C'

def check(q, x, take):
    """Sour notes: anything struck a half step from another note sounding at the same moment, in the same register."""
    N = sorted(q.notes); bad = []
    for t, m, k in N:
        near = {(a, b) for s, a, b in N if abs(s - t) < .05 and a != m and abs(a - m) == 1}
        if near: bad.append((t, m, k, near))
    v = [20 * np.log10(np.sqrt((x[:, i:i + SR * 4] ** 2).mean()) + 1e-9) for i in range(0, x.shape[1] - SR, SR * 4)]
    print(take, f'{x.shape[1] / SR:.0f}s', 'peak %.2f' % np.abs(x).max(), 'half-step clashes', len(bad), bad[:6]); print('  level every 4 s:', ' '.join('%.0f' % a for a in v))
if __name__ == '__main__':
    for k, f, r in (('a', hearth, 1.6), ('b', lantern, 2.6), ('c', bells, 3.2)):
        if len(sys.argv) > 1 and k not in sys.argv[1:]: continue
        q, n = f(); x = q.done(r); check(q, x, n); save(x, f'{OUT}/town-{k}.mp3')
