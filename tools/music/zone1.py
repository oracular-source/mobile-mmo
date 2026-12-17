"""Zone 1's music, second pass (owner, Dec 16 17:17: keep them all in one family, make them longer, "fit the tone of the area a
little bit more": the woods woodsy, the graveyard darker; Wolfwood, the Ruined Chapel and the rat tunnel get their own).
  python3 tools/music/zone1.py [town crossroads tunnel graveyard wolfwood chapel dungeon]   writes out/music/<area>.mp3
What makes them a family: the same band, the far-off choir, a bass that creeps, the music box, and the THREAD: four falling
notes from the start of the town's tune (E, D, C, A) that turn up once or twice in every piece.
A piece is a list of sections; each section says its chords, how they're plucked, who sings the tune and what else is playing."""
import sys
from town import *
WALTZ = [[(0, 0, .75), (1, 2, .4), (1.5, 3, .36), (2, 4, .42), (2.5, 3, .34)], [(0, 0, .72), (.5, 1, .34), (1, 2, .4), (1.5, 3, .36), (2, 4, .42)]]
HARP = [[(k / 2, j, (.6 if k == 0 else .42 if k % 2 == 0 else .36)) for k, j in enumerate(o)] for o in ([0, 1, 2, 3, 4, 5, 4, 2], [0, 2, 3, 4, 5, 4, 3, 1])]
WALK = [[(0, 0, .7), (1, 2, .36), (1.5, 3, .34), (2, 1, .42), (2.5, 3, .34), (3, 4, .4), (3.5, 3, .32)]]
ROLL = [[(0, 0, .72), (.5, 1, .34), (1, 2, .42), (1.5, 3, .36), (2, 4, .44), (2.5, 2, .32)], [(0, 0, .66), (.5, 2, .34), (1, 3, .42), (1.5, 4, .38), (2, 3, .4), (2.5, 1, .32)]]
WINCH = [[(0, 1, .42), (.5, 3, .26), (1, 2, .34), (1.5, 1, .24), (2, 3, .34), (2.5, 2, .24)]]
CREEP = [[(0, 0, .8), (1.5, 2, .34), (2, 1, .56), (3, 3, .36), (3.5, 2, .3)], [(0, 0, .8), (1, 3, .34), (2, 1, .56), (2.5, 2, .3), (3.5, 3, .36)]]
SPARSE = [[(0, 0, .6), (1, 2, .34), (2, 3, .34)]]
def num(n): return midi(n) if isinstance(n, str) else n
def song(name, spb, beats, secs, seed, tail=6):
    """Lays the sections end to end. Section keys: ch chords ('bass .. top | ..'), pat + by (pluck pattern and instrument) + v,
    lead [(who, tune, loudness, semitones)], low/choir/strs loudness of the held voices, drum, knock, shake, toll (every n bars), x(q, t, spb, bar)."""
    bar = beats * spb; rows = [(s, bars(s['ch'].strip().strip('|'))) for s in secs]; q = Mix(sum(len(c) for _, c in rows) * bar + tail, seed); t0 = 0.0
    for si, (s, ch) in enumerate(rows):
        held = [set() for _ in ch] # long tune notes per bar: the held voices keep a half step clear of them
        for who, txt, v, up in s.get('lead', []):
            b = 0.0; T = [(None if n is None else num(n) + up, l) for n, l in tune(txt)]; n = len(ch) * beats
            assert abs(sum(l for _, l in T) - n) < .01, (name, si, who, sum(l for _, l in T), n)
            for m, l in T:
                if m is not None and l >= 1:
                    for k in range(int(b // beats), min(len(ch), int((b + l - .01) // beats) + 1)): held[k].add(m % 12)
                b += l
            if who in ('flute', 'bow', 'far'):
                q.line(t0, spb, T, 'flute' if who == 'far' else who, v * (.6 if who == 'far' else 1), {'flute': .15, 'bow': -.15, 'far': .6}[who], 1.5 if who == 'far' else .5)
                continue
            b = t0
            for m, l in T:
                if m is None: pass
                elif who == 'box': q.bell(b, m, v, .15); q.bell(b + .012, m - 12, v * .45, -.1)
                elif who == 'organ': q.organ(b, l * spb * .94, m, v, .05)
                elif who == 'choir': q.pad(b, l * spb, [m], v, 'choir', .28, .6)
                else: q.string(b, m, v, who, .12)
                b += l * spb
        for i, c in enumerate(ch):
            t = t0 + i * bar; N = [num(x) for x in c]; first = si == 0 and i == 0; last = si == len(rows) - 1 and i == len(ch) - 1; d = bar * (1.25 if last else 1)
            ok = lambda m: not any((m - h) % 12 in (1, 11) for h in held[i])
            b = N[0]; lows = [b, b + 12] if b < 48 else [b - 12, b]
            if s.get('low'): q.pad(t, d, [x for x in lows if ok(x)] or [b], s['low'], 'strings', 2 if first else .7, 1.2)
            mid = []
            for x in sorted(set(N[2:])):
                if len(mid) < 3 and ok(x) and all(abs(x - y) != 1 for y in lows + mid): mid.append(x)
            if s.get('choir') and mid: q.pad(t, d, mid, s['choir'], 'choir', 1.8 if first else .8, 1.4)
            if s.get('strs') and mid: q.pad(t, d, mid[:2], s['strs'], 'strings', .8, 1.1)
            if s.get('organ'): [q.organ(t, bar * .97, m, s['organ'], -.1 + .08 * k) for k, m in enumerate([b] + mid)]
            if last:
                for k, n in enumerate(N): q.string(t + k * .11, n, .46 - k * .02, s.get('by', 'lute'), -.25 + k * .08)
            elif s.get('pat'):
                for bt, k, v in s['pat'][i % len(s['pat'])]:
                    k = min(k, len(N) - 1); q.string(t + bt * spb, N[k], v * s.get('v', 1), s.get('by', 'lute'), -.3 + .1 * k)
            if s.get('toll') and i % s['toll'] == 0: q.toll(t, s.get('tm', 'D2'), s.get('tv', .5), -.35)
            for bt, v in s.get('drum', []): q.drum(t + bt * spb, v)
            for bt, v in s.get('knock', []): q.knock(t + bt * spb, v, 620 if i % 2 else 540)
            for bt, v in s.get('shake', []): q.shake(t + bt * spb, v)
        if s.get('x'): s['x'](q, t0, spb, bar)
        t0 += len(ch) * bar
    return q
def rep(txt): return txt.strip().strip('|')

# ---------- Town: Lantern Light, longer. The warm one: a fireside middle and the tune passed round the band. ----------
def town():
    AA = 'A2 E3 A3 B3 C4 E4 | F2 C3 A3 C4 E4 A4 | E3 G3 C4 E4 G4 C5 | G2 D3 G3 B3 D4 G4 | D3 A3 C4 F4 A4 C5 | C3 E3 A3 C4 E4 A4 | Bb2 F3 A3 D4 F4 A4 | E3 B3 E4 G#4 B4 E5'
    A2 = 'A2 E3 A3 B3 C4 E4 | F2 C3 A3 C4 E4 A4 | E3 G3 C4 D4 G4 C5 | G2 D3 G3 B3 D4 G4 | D3 A3 C4 F4 A4 C5 | F2 C3 A3 C4 E4 A4 | E2 B2 E3 G#3 B3 E4 | A2 E3 A3 C4 E4 A4'
    BB = 'F2 C3 F3 A3 C4 F4 | G2 D3 G3 B3 D4 G4 | E2 B2 E3 G3 D4 G4 | A2 E3 A3 C4 E4 A4 | D3 A3 C4 F4 A4 C5 | G2 D3 G3 B3 D4 G4 | C3 G3 C4 D4 E4 G4 | E2 B2 E3 G#3 B3 E4'
    HE = 'F2 C3 A3 C4 F4 | E2 C3 G3 C4 E4 | D3 A3 D4 F4 A4 | A2 E3 A3 C4 E4 | F2 C3 A3 C4 F4 | G2 D3 G3 B3 D4 | C3 G3 C4 E4 G4 | E2 B2 E3 G#3 B3'
    M = 'E5:3 D5:.5 C5:.5 | A4:2 C5:1 B4:1 | G4:3 A4:.5 B4:.5 | D5:2 B4:2 | F5:2.5 E5:.5 D5:1 | C5:2 E5:2 | D5:2 F5:1 D5:1 | E5:3 r:1'
    M2 = 'E5:2 A5:1.5 G5:.5 | E5:1 C5:3 | G4:1 C5:1 D5:2 | E5:1 D5:3 | F5:1.5 E5:.5 D5:1 C5:1 | A4:2 C5:2 | A4:1 B4:1 G#4:2 | A4:3 r:1'
    MB = 'A5:2 G5:1 F5:1 | G5:1.5 F5:.5 D5:2 | E5:1 G5:2 B4:1 | C5:3 B4:.5 C5:.5 | D5:1.5 E5:.5 F5:2 | E5:1 D5:1 B4:2 | C5:3 D5:1 | E5:3 r:1'
    UB = 'C4:4 | B3:4 | G3:2 B3:2 | A3:4 | A3:2 C4:2 | B3:4 | G3:4 | G#3:3 r:1'
    H = 'A4:1 C5:1 F5:2 | E5:1.5 D5:.5 C5:2 | D5:1 F5:1 A5:1.5 G5:.5 | E5:3 r:1 | A5:1 G5:.5 F5:.5 C5:2 | D5:1 G5:1.5 F5:.5 D5:1 | E5:1.5 D5:.5 C5:2 | B4:2 G#4:1 r:1'
    h = dict(pat=HARP, by='harp', v=.62)
    return song('town', 60 / 74, 4, [
        dict(ch='A2 E3 A3 B3 C4 E4 | F2 C3 A3 C4 E4 A4', **h),
        dict(ch=AA, lead=[('lute', M, 1, 0)], **h),
        dict(ch=A2, lead=[('flute', M2, .125, 0)], strs=.075, **h),
        dict(ch=BB, lead=[('flute', MB, .13, 0), ('bow', UB, .105, 0)], low=.06, strs=.09, **h),
        dict(ch=HE, pat=WALK, by='lute', v=1.05, low=.035, lead=[('lute', H, 1.15, 0)], drum=[(0, .5), (2, .26)]), # by the fire: two lutes and a hand drum
        dict(ch=HE, pat=WALK, by='lute', v=1, low=.04, lead=[('flute', H, .13, 0), ('lute', 'F4:2 A4:2 | G4:2 E4:2 | F4:2 A4:2 | C5:3 r:1 | F4:2 A4:2 | B4:2 G4:2 | G4:2 E4:2 | E4:3 r:1', .5, 0)], strs=.06, drum=[(0, .45), (1.5, .16), (2, .24)]),
        dict(ch=AA, lead=[('bow', M, .13, -12), ('box', 'r:4 | r:2 C5:1 B4:1 | r:4 | r:2 B4:2 | r:4 | r:2 E5:2 | r:4 | r:1 B4:1 E5:2', .24, 12)], choir=.05, **h),
        dict(ch=BB, lead=[('flute', MB, .13, 0), ('bow', UB, .115, 0)], low=.07, strs=.1, **h),
        dict(ch=A2, lead=[('flute', M2, .125, 0), ('lute', M2, .5, -12)], strs=.08, **h),
        dict(ch='A2 E3 A3 B3 C4 E4 | F2 C3 A3 C4 E4 A4 | Bb2 F3 A3 D4 F4 A4 | E3 B3 E4 G#4 B4 E5 | A2 E3 A3 C#4 E4 B4 C#5 E5', lead=[('lute', 'E5:3 D5:.5 C5:.5 | A4:2 C5:1 B4:1 | D5:2 C5:1 A4:1 | B4:3 r:1 | r:4', .9, 0)], strs=.06, **h)], 101), 2.6

# ---------- Crossroads: Hearth After Dark, longer. A walker's song, with someone answering from down the road. ----------
I_ = 'E2 B2 G3 B3 E4 | D#3 B3 G3 B3 E4 | D3 B3 G3 B3 E4 | C#3 A3 G3 A3 E4'
HM1 = 'B4:1 D5:1 G5:1 | F5:1.5 E5:.5 D5:1 | E5:2 C5:1 | D5:3 | B4:1 E5:1 G5:1 | A5:1.5 G5:.5 F5:1 | E5:1 G5:1 E5:1 | D5:2.5 r:.5'
HM2 = 'B4:1 D5:1 G5:1 | F5:1.5 E5:.5 D5:1 | E5:2 C5:1 | D5:2.5 r:.5 | B4:1 E5:1 G5:1 | F5:1.5 E5:.5 C5:1 | D5:1 C5:1 A4:1 | G4:2.5 r:.5'
HMB = 'G4:1.5 E4:.5 B3:1 | C4:2 E4:1 | A4:1.5 G4:.5 E4:1 | D#4:2 B3:1 | E4:1 G4:1 B4:1 | C5:1.5 B4:.5 G4:1 | A4:1 F4:1 C4:1 | D4:2.5 r:.5'
def crossroads():
    A = 'E2 B2 E3 G3 B3 | D3 A3 D4 F4 A4 | C3 G3 C4 E4 G4 | Bb2 F3 Bb3 D4 F4 | '
    A1 = A + 'E2 B2 E3 G3 B3 | F2 C3 F3 A3 C4 | A2 E3 A3 C4 E4 | G2 D3 Bb3 D4 E4'; A2 = A + 'E2 B2 E3 G3 B3 | F2 C3 F3 A3 C4 | D3 A3 C4 F#4 A4 | E2 B2 E3 G3 B3'
    B = 'E2 B2 E3 G3 B3 | C3 G3 C4 E4 G4 | C#3 A3 C#4 E4 G4 | D#3 B3 D#4 F#4 A4 | E3 B3 E4 G4 B4 | C3 G3 C4 E4 G4 | F2 C3 A3 C4 F4 | Bb2 F3 Bb3 D4 F4'
    R = 'A2 E3 A3 C4 E4 | G2 E3 A3 C4 E4 | F2 C3 A3 C4 F4 | E2 B2 E3 G3 B3 | A2 E3 A3 C4 E4 | C3 G3 C4 E4 G4 | D3 A3 D4 F4 B4 | B2 F#3 A3 D#4 F#4'
    MR = 'E5:2 A5:1 | G5:1.5 E5:.5 C5:1 | A4:1 C5:1 F5:1 | E5:2.5 r:.5 | C5:1 E5:1 A5:1 | G5:2 E5:1 | F5:1 D5:1 B4:1 | D#5:2 r:1'
    w = dict(pat=WALTZ, low=.06, choir=.07)
    return song('crossroads', .62, 3, [
        dict(ch=I_, low=.085, choir=.1, lead=[('box', 'r:1 B4:1 G5:1 | F#5:2 B4:1 | r:1 B4:1 G5:1 | E5:3', .38, 12)]),
        dict(ch=A1, lead=[('flute', HM1, .125, 0)], **w),
        dict(ch=A2, lead=[('flute', HM2, .13, 0), ('box', 'r:2 G5:1 | r:3 | r:2 C5:1 | r:1 F5:1 D5:1 | r:2 G5:1 | r:3 | r:2 A4:1 | r:1 B4:1 E5:1', .24, 12)], drum=[(0, .5)], **w),
        dict(ch=B, lead=[('bow', HMB, .13, 0)], drum=[(0, .5)], **w),
        dict(ch=R, lead=[('far', MR, .14, 0)], pat=WALTZ, v=.85, low=.05, drum=[(0, .42), (2, .18)]), # the open road: a flute a long way off
        dict(ch=R, lead=[('flute', MR, .11, 0), ('bow', 'A3:3 | C4:3 | A3:3 | G3:3 | A3:3 | G3:3 | D4:1 B3:2 | B3:3', .11, 0)], strs=.06, drum=[(0, .5), (2, .22)], **w),
        dict(ch=I_, low=.085, choir=.1, lead=[('box', 'E5:3 | D5:1 C5:1 A4:1 | B4:3 | r:3', .4, 12)]), # the thread
        dict(ch=A1, lead=[('lute', HM1, .95, 0)], **w),
        dict(ch=B, lead=[('flute', HMB, .12, 12), ('bow', HMB, .09, 0)], strs=.06, drum=[(0, .55), (2, .2)], **w),
        dict(ch=A2, lead=[('flute', HM2, .13, 0), ('lute', 'G4:1 B4:1 D5:1 | A4:1.5 G4:.5 F4:1 | C5:2 G4:1 | Bb4:3 | G4:1 B4:1 E5:1 | C5:1.5 A4:.5 A4:1 | F#4:1 A4:1 F#4:1 | B3:3', .42, 0), ('box', HM2, .2, 12)], drum=[(0, .5)], **w),
        dict(ch=I_ + ' | C3 G3 C4 E4 G4 | A2 E3 A3 C4 E4 | Bb2 F3 Bb3 D4 F4 | E2 B2 G3 B3 F#4', pat=WALTZ, v=.6, low=.08, choir=.095, lead=[('box', 'B4:1 D5:1 G5:1 | F#5:2 E5:1 | B4:1 D5:1 G5:1 | E5:3 | E5:2 C5:1 | E5:2 C5:1 | D5:3 | B4:3', .36, 12)])], 102), 2.8

# ---------- Rat tunnel: Under the Road. Sneaking on plucked strings, drips, and the crossroads' tune coming down through the ceiling. ----------
def tunnel():
    A = 'E2 G3 B3 E4 | E2 G3 A#3 E4 | F2 A3 C4 F4 | E2 G3 B3 E4 | A2 A3 C4 E4 | E2 G3 B3 E4 | C3 G3 C4 E4 | B2 F#3 A3 D#4'
    MA = 'E4:.5 G4:.5 B4:1 A#4:.5 B4:.5 G4:1 | E4:.5 G4:.5 A#4:1 G4:1 r:1 | F4:.5 A4:.5 C5:1 B4:.5 C5:.5 A4:1 | B4:1 G4:1 E4:1.5 r:.5 | A4:.5 C5:.5 E5:1 D#5:.5 E5:.5 C5:1 | B4:.5 G4:.5 E4:1 G4:1 B4:1 | C5:1.5 B4:.5 G4:1 E4:1 | D#4:1 F#4:1 B3:1.5 r:.5'
    B = 'E2 B2 E3 G3 B3 | D3 A3 D4 F4 A4 | C3 G3 C4 E4 G4 | Bb2 F3 Bb3 D4 F4 | E2 B2 E3 G3 B3 | F2 C3 F3 A3 C4 | D3 A3 C4 F#4 A4 | B2 F#3 A3 D#4 F#4'
    MB = 'B4:1 D5:1 G5:2 | F5:1.5 E5:.5 D5:2 | E5:2 C5:2 | D5:3 r:1 | B4:1 E5:1 G5:2 | F5:1.5 E5:.5 C5:2 | D5:1 C5:1 A4:2 | B4:3 r:1'
    D = 'E2 B2 G3 B3 E4 | D#3 B3 G3 B3 E4 | D3 B3 G3 B3 E4 | C#3 A3 G3 A3 E4 | C3 G3 B3 E4 G4 | A2 E3 C4 E4 F#4 | F#2 C3 A3 C4 E4 | B2 F#3 A3 D#4 F#4'
    MD = 'G3:4 | F#3:4 | E3:4 | E3:2 G3:2 | E3:4 | C4:4 | A3:4 | B3:3 r:1'
    def drips(q, t, spb, bar): # one drop, then its echo
        for k, (b, n) in enumerate([(2.5, 'B6'), (13.5, 'E6'), (21, 'G6'), (30.5, 'B6')]): q.bell(t + b * spb, n, .12, .5 - .3 * k); q.bell(t + (b + .75) * spb, n, .05, -.5)
    def rats(q, t, spb, bar): # little feet: quick quiet runs at the end of every other bar
        drips(q, t, spb, bar)
        for i in (1, 3, 5, 7):
            for k, n in enumerate(['E4', 'F4', 'E4', 'D#4', 'E4', 'G4', 'F4', 'E4']): q.string(t + i * bar + (2 + k * .25) * spb, midi(n) + (12 if i in (3, 7) else 0), .2 + .012 * k, 'pizz', -.7 + k * .18)
    p = dict(pat=CREEP, by='pizz', v=1.1)
    return song('tunnel', 60 / 100, 4, [
        dict(ch='E2 G3 B3 E4 | E2 G3 A#3 E4 | E2 G3 B3 E4 | E2 G3 A#3 E4', low=.05, x=drips, **p),
        dict(ch=A, lead=[('lute', MA, .8, 0)], low=.04, x=drips, **p),
        dict(ch=A, lead=[('lute', MA, .8, 0), ('box', 'r:4 | r:2 A#4:1 r:1 | r:4 | r:2 B4:1 E5:1 | r:4 | r:3 B4:1 | r:4 | r:2 F#5:2', .22, 12)], low=.05, knock=[(1, .3), (3, .36)], x=rats, **p),
        dict(ch=B, lead=[('far', MB, .13, 0)], low=.07, choir=.06, x=drips, **p),
        dict(ch=D, lead=[('bow', MD, .13, 0)], low=.06, choir=.08, pat=WINCH_4, by='dulcimer', v=.7, x=drips),
        dict(ch=A, lead=[('bow', MA, .1, -12), ('pizz', MA, .8, 0)], low=.04, knock=[(1, .3), (3, .36)], drum=[(0, .4)], x=rats, **p),
        dict(ch=B, lead=[('box', MB, .34, 12), ('bow', MB, .1, -12)], low=.07, choir=.08, drum=[(0, .4)], x=drips, **p),
        dict(ch=D, lead=[('bow', MD, .14, 0), ('box', 'E5:3 D5:.5 C5:.5 | B4:4 | r:4 | r:4 | E5:3 D5:.5 C5:.5 | A4:4 | r:4 | r:4', .34, 12)], low=.08, choir=.1, x=rats),
        dict(ch=A, lead=[('lute', MA, .8, 0), ('pizz', MA, .4, 12)], low=.05, knock=[(1, .3), (2.5, .2), (3, .36)], drum=[(0, .45), (2, .2)], x=rats, **p),
        dict(ch='E2 G3 B3 E4 | E2 G3 A#3 E4 | F2 A3 C4 F4 | E2 G3 B3 E4 G4', low=.06, choir=.06, x=drips, **p)], 103), 2.9
WINCH_4 = [[(0, 1, .42), (.5, 3, .26), (1, 2, .34), (1.5, 1, .24), (2, 3, .34), (2.5, 2, .24), (3, 1, .3), (3.5, 3, .24)]]

# ---------- Graveyard and crypt: The Well, darker. The warm middle is gone; a bell tolls and the choir takes the tune. ----------
def graveyard():
    I = 'D3 A3 D4 F4 | D3 A3 D4 E4 | Bb2 F3 Db4 F4 | Bb2 F3 Db4 F4'
    A = 'D3 A3 D4 F4 | D3 A3 D4 E4 | Bb2 F3 Db4 F4 | Bb2 F3 Db4 F4 | D3 A3 D4 F4 | G2 D3 Bb3 E4 | Eb3 Bb3 D4 G4 | A2 E3 C#4 G4'
    A2 = 'D3 A3 D4 F4 | D3 A3 D4 E4 | Bb2 F3 Db4 F4 | Bb2 F3 Db4 F4 | D3 A3 D4 F4 | G2 D3 Bb3 D4 | A2 E3 C#4 G4 | D3 A3 D4 F4'
    N = 'D2 A2 A3 D4 F4 | C#3 A3 D4 F4 | C3 A3 D4 F4 | B2 F3 A3 D4 | Bb2 F3 Db4 F4 | Eb2 Bb2 Gb3 Bb3 Eb4 | G2 D3 Bb3 E4 | A2 E3 C#4 G4'
    T = 'A4:1 D5:1 F5:1 | E5:2 D5:1 | Db5:2 F5:1 | Bb4:3 | A4:1 D5:1 F5:1 | G5:1.5 F5:.5 E5:1 | D5:1 Bb4:1 G4:1 | A4:2 C#5:1'
    T2 = 'A4:1 D5:1 F5:1 | E5:2 D5:1 | Db5:2 F5:1 | Bb4:3 | A4:1 D5:1 F5:1 | G5:1.5 F5:.5 D5:1 | C#5:1.5 D5:.5 E5:1 | D5:2.5 r:.5'
    U = 'F4:3 | E4:2 F4:1 | D4:3 | D4:1 F4:1 A4:1 | Bb4:2 F4:1 | Gb4:2 Bb4:1 | G4:1.5 E4:.5 D4:1 | C#4:2.5 r:.5'
    hb = [(0, .62), (.42, .34)]; w = dict(pat=WINCH, by='dulcimer', v=.8, low=.095)
    return song('graveyard', .66, 3, [
        dict(ch=I, low=.1, choir=.1, toll=4, tv=.8),
        dict(ch=A, lead=[('bow', T, .15, -12)], choir=.1, drum=hb, toll=8, **w),
        dict(ch=N, lead=[('choir', U, .16, -12), ('choir', U, .09, 0)], low=.11, strs=.06, toll=4, tv=.65), # the dead sing it
        dict(ch=A2, lead=[('bow', T2, .13, -12), ('box', T2, .28, 12)], choir=.1, drum=hb, toll=8, **w),
        dict(ch='D3 A3 D4 F4 | G2 D3 Bb3 D4 | Bb2 F3 Bb3 D4 | A2 E3 C#4 G4', low=.1, choir=.11, toll=4, tv=.8, lead=[('box', 'A4:3 | G4:1 F4:1 D4:1 | A4:3 | G4:1 F4:1 C#4:1', .36, 12)]), # the thread, gone cold
        dict(ch=N, lead=[('bow', U, .14, 0), ('choir', 'A3:3 | A3:3 | A3:3 | B3:3 | Bb3:3 | Bb3:3 | Bb3:3 | A3:3', .13, 0)], drum=hb, toll=8, tv=.6, **w),
        dict(ch=A, lead=[('far', T, .14, 0), ('bow', T, .12, -12)], choir=.11, drum=hb, toll=8, **w),
        dict(ch=N, lead=[('choir', U, .17, -12), ('choir', U, .1, 0), ('bow', 'D3:3 | C#3:3 | C3:3 | B2:3 | Bb2:3 | Eb3:3 | G3:3 | A3:2.5 r:.5', .12, 0)], low=.12, strs=.07, drum=hb, toll=4, tv=.7),
        dict(ch=A2, lead=[('bow', T2, .14, -12), ('box', T2, .3, 12)], choir=.115, drum=hb, toll=8, **w),
        dict(ch=I + ' | D2 A2 D3 F3 A3', low=.11, choir=.11, toll=4, tv=.8, lead=[('box', 'A4:1 D5:1 F5:1 | E5:2 D5:1 | Db5:2 F5:1 | Bb4:3 | A4:3', .3, 12)])], 104), 3.6

# ---------- Wolfwood: The Hollow Pines. Low wooden flute, rolling lute, knocks and dry leaves, and something howling far off. ----------
def wolfwood():
    A = 'D3 A3 D4 F4 A4 | D3 A3 D4 E4 A4 | C3 G3 C4 E4 G4 | D3 A3 D4 F4 A4 | F2 C3 A3 C4 F4 | G2 D3 G3 B3 D4 | A2 E3 A3 C4 E4 | D3 A3 D4 F4 A4'
    B = 'Bb2 F3 Bb3 D4 F4 | Bb2 F3 A3 D4 F4 | D3 A3 D4 F4 A4 | C3 A3 D4 F4 A4 | G2 D3 Bb3 D4 G4 | G2 D3 Bb3 D4 G4 | A2 E3 A3 D4 E4 | A2 E3 A3 C#4 E4'
    H = 'D2 A2 D3 F3 A3 | D2 A2 D3 F3 A3 | Bb2 F3 Db4 F4 | Bb2 F3 Db4 F4 | D2 A2 D3 F3 A3 | D2 A2 D3 F3 A3 | G2 D3 Bb3 D4 | A2 E3 C#4 E4'
    M = 'D4:1 A4:1.5 G4:.5 | F4:1 E4:1 D4:1 | E4:1.5 G4:.5 C5:1 | A4:2.5 r:.5 | C5:1 A4:1 F4:1 | B4:1.5 A4:.5 G4:1 | E4:1 C4:1 E4:1 | D4:2.5 r:.5'
    M2 = 'D5:1 A4:1.5 G4:.5 | F4:1 A4:1 D5:1 | E5:1.5 D5:.5 C5:1 | A4:2.5 r:.5 | C5:1 F5:1 E5:1 | D5:1.5 B4:.5 G4:1 | A4:1 C5:1 E4:1 | D4:2.5 r:.5'
    MB = 'D4:2 F4:1 | A4:2 F4:1 | A4:3 | r:1 D4:1 F4:1 | G4:2 Bb4:1 | A4:1 G4:1 D4:1 | E4:3 | C#4:2.5 r:.5'
    def birds(q, t, spb, bar):
        for i, ns in ((3, ['A5', 'B5', 'A5']), (7, ['D6', 'A5', 'B5', 'A5'])):
            q.line(t + (i * 3 + 1.2) * spb, .13, [(n, 1) for n in ns], 'flute', .045, .75 if i == 3 else -.7, 1.4)
    def howl(q, t, spb, bar): # a long slide up, held, and falling away
        for b, a, hi, lo in ((0, 'A3', 'D4', 'C4'), (12, 'D4', 'F4', 'D4')): q.line(t + b * spb, spb, [(a, .8), (hi, 4.4), (lo, 1.6)], 'bow', .075, -.6 if b == 0 else .6, 1.6, 1, .5)
        q.line(t + 7 * spb, spb, [('F4', .6), ('Bb4', 2.6), ('F4', 1)], 'bow', .04, .7, 1.8, 1, .45) # and one answering
    kn = [(0, .3), (1.5, .34), (2.5, .22)]; sh = [(.5, .3), (1, .5), (2, .5), (2.5, .3)]; r = dict(pat=ROLL, by='lute')
    return song('wolfwood', .56, 3, [
        dict(ch='D2 A2 D3 F3 A3 | D2 A2 D3 E3 A3 | D2 A2 D3 F3 A3 | D2 A2 D3 E3 A3', pat=ROLL, v=.6, low=.08, knock=[(0, .3), (1.5, .3)], x=lambda q, t, spb, bar: birds(q, t - bar * 2, spb, bar)),
        dict(ch=A, lead=[('flute', M, .14, 0)], low=.05, knock=kn, **r),
        dict(ch=A, lead=[('flute', M2, .13, 0)], low=.05, choir=.05, knock=kn, shake=sh, drum=[(0, .5)], x=birds, **r),
        dict(ch=B, lead=[('bow', MB, .14, 0)], low=.07, choir=.07, shake=sh, drum=[(0, .5), (2, .2)], **r),
        dict(ch=H, low=.095, choir=.09, drum=[(0, .4)], x=howl), # the trees go quiet
        dict(ch=A, lead=[('lute', M, .95, 12)], low=.05, knock=kn, v=.8, x=birds, **r),
        dict(ch=A, lead=[('flute', M2, .13, 0), ('bow', M, .1, -12)], low=.06, choir=.06, knock=kn, shake=sh, drum=[(0, .55), (1.5, .22)], **r),
        dict(ch=B, lead=[('flute', MB, .12, 12), ('bow', MB, .12, 0)], low=.07, choir=.08, strs=.05, shake=sh, drum=[(0, .55), (2, .22)], **r),
        dict(ch='D3 A3 D4 F4 A4 | G2 D3 Bb3 D4 G4 | D3 A3 D4 F4 A4 | A2 E3 A3 C#4 E4', lead=[('flute', 'A4:3 | G4:1 F4:1 D4:1 | A4:3 | G4:1 F4:1 E4:1', .13, 0)], low=.07, choir=.08, knock=[(0, .3)], v=.7, **r), # the thread
        dict(ch=H, low=.095, choir=.095, drum=[(0, .45), (.42, .2)], pat=SPARSE, v=.8, x=howl),
        dict(ch=A, lead=[('flute', M2, .13, 0), ('lute', M, .5, 0)], low=.06, choir=.06, knock=kn, shake=sh, drum=[(0, .55), (1.5, .22)], x=birds, **r),
        dict(ch=A, lead=[('flute', M, .13, 0)], low=.07, knock=kn, v=.8, **r),
        dict(ch='D2 A2 D3 F3 A3 | D2 A2 D3 E3 A3 | D2 A2 D3 F3 A3 | D2 A2 D3 A3 D4', pat=ROLL, v=.55, low=.09, choir=.06, knock=[(0, .26)], x=lambda q, t, spb, bar: birds(q, t - bar * 2, spb, bar))], 105), 2.4

# ---------- Ruined Chapel: Lantern in the Fog, longer, with the old organ. The town's tune as a hymn nobody is there to sing. ----------
def chapel():
    I = 'A2 E3 A3 C4 E4 A4 | G#2 E3 A3 C4 E4 A4 | G2 E3 A3 C4 E4 A4 | F#2 E3 A3 C4 E4 A4'
    AA = 'A2 E3 A3 C4 E4 A4 | F#2 C3 A3 C4 E4 A4 | G2 E3 G3 B3 E4 G4 | G#2 D3 G#3 B3 D4 F4 | A2 F3 A3 D4 F4 A4 | C3 E3 A3 C4 E4 A4 | Bb2 F3 Bb3 D4 F4 Bb4 | E2 B2 E3 G#3 B3 E4'
    A2 = 'A2 E3 A3 C4 E4 A4 | F#2 C3 A3 C4 E4 A4 | G2 E3 G3 C4 E4 G4 | G#2 D3 G#3 B3 D4 E4 | A2 F3 A3 D4 F4 A4 | F2 C3 A3 C4 F4 A4 | E2 B2 E3 G#3 B3 E4 | A2 E3 A3 C4 E4 A4'
    BB = 'F2 C3 F3 A3 C4 F4 | G2 D3 G3 B3 D4 G4 | E2 B2 E3 G3 B3 G4 | A2 E3 A3 C4 E4 A4 | F2 D3 A3 D4 F4 A4 | G#2 D3 E3 B3 D4 E4 | Ab2 Eb3 Ab3 C4 Eb4 Ab4 | E2 B2 E3 G#3 B3 E4'
    M = 'E5:3 D5:.5 C5:.5 | A4:2 C5:1 B4:1 | G4:3 A4:.5 B4:.5 | D5:2 B4:2 | F5:2.5 E5:.5 D5:1 | C5:2 E5:2 | D5:2 F5:1 D5:1 | E5:3 r:1'
    M2 = 'E5:2 A5:1.5 G5:.5 | E5:1 C5:3 | G4:1 C5:1 D5:2 | E5:1 D5:3 | F5:1.5 E5:.5 D5:1 C5:1 | A4:2 C5:2 | A4:1 B4:1 G#4:2 | A4:3 r:1'
    MB = 'A5:2 G5:1 F5:1 | G5:1.5 F5:.5 D5:2 | E5:1 G5:2 B4:1 | C5:3 B4:.5 C5:.5 | D5:1.5 E5:.5 F5:2 | E5:1 D5:1 B4:2 | C5:3 D5:1 | E5:3 r:1'
    h = dict(pat=HARP, by='harp', v=.6)
    return song('chapel', 60 / 70, 4, [
        dict(ch=I, low=.09, choir=.1, toll=4, tm='A1', tv=.6, lead=[('box', 'E5:2 C5:2 | B4:3 E5:1 | r:1 E5:1 C5:2 | A4:3 r:1', .36, 12)]),
        dict(ch=AA, lead=[('lute', M, .95, 0)], low=.065, choir=.095, **h),
        dict(ch=AA, lead=[('organ', M, .085, 0)], organ=.034, toll=4, tm='A1', tv=.5), # the hymn, alone
        dict(ch=A2, lead=[('flute', M2, .125, 0), ('box', 'r:3 E5:1 | r:2 A4:1 C5:1 | r:4 | r:2 B4:1 D5:1 | r:4 | r:2 F5:1 C5:1 | r:4 | r:1 C5:1 E5:2', .24, 12)], low=.07, choir=.085, **h),
        dict(ch=BB, lead=[('flute', MB, .13, 0), ('bow', 'C4:4 | B3:4 | G3:2 B3:2 | A3:4 | A3:2 D4:2 | B3:4 | C4:4 | B3:3 r:1', .105, 0)], low=.09, choir=.08, strs=.07, **h),
        dict(ch=AA, lead=[('organ', M, .08, 0), ('choir', M, .09, -12)], organ=.036, low=.05, toll=4, tm='A1', tv=.55), # this time somebody is
        dict(ch='A2 E3 A3 C4 E4 A4 | F#2 C3 A3 C4 E4 A4 | Bb2 F3 A3 D4 F4 A4 | E2 B2 E3 G#3 B3 E4 | A2 E3 A3 C4 E4 B4', lead=[('box', 'E5:3 D5:.5 C5:.5 | A4:2 C5:1 B4:1 | D5:2 C5:1 A4:1 | B4:3 r:1 | E5:2 B4:2', .38, 12)], low=.09, choir=.1, toll=4, tm='A1', tv=.5, **h)], 106), 4.0

# ---------- Dungeon 1: Old Bells, longer. The bells are real now, and the cult chants in the middle. ----------
def dungeon():
    AA = 'E2 B2 G3 B3 E4 | D#3 B3 G3 B3 E4 | D3 B3 G3 B3 E4 | C#3 A3 E3 A3 E4 | C3 G3 B3 E4 G4 | A2 E3 C4 E4 F#4 | B2 F#3 B3 E4 F#4 | B2 F#3 A3 D#4 F#4'
    BB = 'G2 D3 G3 B3 D4 | F#2 D3 A3 D4 F#4 | E2 B2 G3 B3 D4 | C3 G3 B3 E4 G4 | B2 G3 B3 D4 G4 | A2 E3 C4 E4 G4 | D3 A3 D4 G4 A4 | G2 D3 G3 B3 D4'
    CU = 'E2 B2 E3 G3 B3 | F2 C3 F3 A3 C4 | E2 B2 E3 G3 B3 | F2 C3 F3 A3 C4 | E2 B2 E3 G3 B3 | Bb2 F3 Bb3 D4 F4 | A2 E3 A3 C4 E4 | B2 F#3 A3 D#4 F#4'
    M = 'B4:2 G5:2 | F#5:3 B4:1 | E5:2 G5:1 F#5:1 | E5:3 C#5:1 | E5:2 B5:2 | A5:1.5 G5:.5 F#5:1 E5:1 | E5:1 F#5:3 | D#5:3 r:1'
    W = 'D5:1 G5:2 A5:1 | F#5:3 D5:1 | E5:1 G5:2 F#5:.5 E5:.5 | B4:1 E5:2.5 r:.5 | D5:2 G5:1 B5:1 | A5:1.5 G5:.5 E5:2 | G5:1 A5:1 D5:2 | G5:3 r:1'
    K = 'E4:2 G4:1 F4:1 | F4:3 E4:1 | E4:2 B3:2 | C4:4 | E4:2 G4:2 | F4:2 D4:2 | C4:2 E4:2 | D#4:3 r:1'
    hp = [[(.5, 2, .42), (1.5, 3, .42), (2.5, 4, .42), (3.5, 3, .42)]]; march = [(0, .62), (2, .4), (3, .24)]
    return song('dungeon', 60 / 66, 4, [
        dict(ch='E2 B2 G3 B3 E4 | E2 B2 G3 B3 E4', low=.09, choir=.06, toll=2, tm='E2', tv=.7, lead=[('box', 'r:2 B4:.5 E5:.5 G5:1 | r:2 B4:.5 D#5:.5 F#5:1', .26, 12)]),
        dict(ch=AA, lead=[('box', M, .46, 12)], low=.085, choir=.08, pat=hp, by='harp', v=.62),
        dict(ch=CU, lead=[('choir', K, .17, -12), ('choir', K, .07, 0)], low=.1, drum=march, toll=4, tm='E2', tv=.5), # the cult, below
        dict(ch=BB, lead=[('flute', W, .125, 0), ('bow', 'G3:4 | A3:4 | G3:4 | E3:4 | G3:4 | C4:4 | D4:2 A3:2 | B3:3 r:1', .09, 0)], strs=.07, pat=WALK, v=.9),
        dict(ch=AA, lead=[('bow', M, .13, -12), ('box', 'r:4 | r:2 F#5:1 B4:1 | r:4 | r:2 E5:1 C#5:1 | r:4 | r:2 F#5:1 E5:1 | r:4 | r:1 B4:1 D#5:2', .28, 12)], low=.09, choir=.09, pat=hp, by='harp', v=.62, toll=4, tm='E2', tv=.5),
        dict(ch=CU, lead=[('choir', K, .18, -12), ('choir', K, .09, 0), ('bow', K, .1, -12), ('box', 'E5:3 D5:1 | C5:2 A4:2 | r:4 | r:4 | E5:3 D5:1 | r:4 | C5:2 A4:2 | r:4', .34, 12)], low=.11, strs=.06, drum=march, knock=[(1, .2), (3, .3)], toll=2, tm='E2', tv=.55),
        dict(ch=rep(AA.rsplit('|', 4)[0]) + ' | C3 G3 B3 E4 G4 | A2 E3 C4 E4 F#4 | E2 B2 G3 B3 F#4', lead=[('box', 'B4:2 G5:2 | F#5:3 B4:1 | E5:2 G5:1 F#5:1 | E5:3 C#5:1 | E5:2 B5:2 | A5:1.5 G5:.5 F#5:1 E5:1 | F#5:1 E5:1 B4:2', .42, 12)], low=.09, choir=.09, pat=hp, by='harp', v=.5, toll=4, tm='E2', tv=.5)], 107), 3.6
ALL = dict(town=town, crossroads=crossroads, tunnel=tunnel, graveyard=graveyard, wolfwood=wolfwood, chapel=chapel, dungeon=dungeon)
def sour(q):
    """Tune notes of a beat or more that rub a half step against a held chord note sounding then."""
    held = [(t, m, k) for t, m, k in q.notes if k in ('strings', 'choir', 'organ')]; bad = []
    for t, m, k in q.notes:
        if k in ('flute', 'bow', 'lute', 'bell'):
            near = sorted({p for u, p, _ in held if abs(u - t) < .03 and (m - p) % 12 in (1, 11)})
            if near: bad.append((t, m, k, near))
    return bad
if __name__ == '__main__':
    for k in sys.argv[1:] or ALL:
        q, room = ALL[k](); x = q.done(room, dark=2400 if k in ('graveyard', 'dungeon') else 3200); check(q, x, k); b = sour(q); print('  tune against held notes:', len(b), b[:8]); save(x, f'{OUT}/{k}.mp3', '104k')
