"""The full graveyard song in the Toy Box sound (MUS5, owner Dec 19 00:20: "this is the spice", round 8 is the base; now the
whole ~5-minute song, kept fresh the RuneScape way, no droning on one note).

How it stays fresh for two hours in one area (docs/research/music.md, MUS5 research):
- sparse -> full -> sparse -> home: instruments come in one by one, drop out, come back;
- the tune returns on a new instrument each time (music box, celesta, glass harmonica), with a counter-melody some times;
- a second tune, and a new middle tune in F major (the bright-but-dark relative key) so the ear gets somewhere new;
- one stretch in a new key (G minor), then back home;
- two different breakdowns (the underwater chime walk; a bare drum-and-bass groove);
- a short solo of running notes; little drum fills at the end of sections so each change is announced;
- nothing held longer than a bar: pads follow the chords bar by bar, low notes are plucked, not sustained.
Round 8's sound: palette toybox2, ROOM .55, LEADV .63, BASSV .7, CHORDV .8, FIT chords, TIGHT swells, levelled, -29 LUFS.
  python3 tools/music/full.py          -> out/music/bank/graveyard-full.mp3
"""
import os, sys, subprocess
sys.path.insert(0, os.path.dirname(__file__))
import bank
from bank import Mix, num, tune, bars, ornament, produce, level, save, OUT

bank.ROOM, bank.LEADV, bank.BASSV, bank.CHORDV, bank.FIT, bank.LEVEL, bank.LUFS, bank.TIGHT = .55, .63, .7, .8, True, True, -29, True
P = dict(lead='softbox', third='glassharm', bass='muted', chord='glassharm', arp='softbox', arp2='softcel', home='glassharm', bell='softbox', drum='softtick')
spb = .48; bar = 3 * spb

GT = bank.GT; GT2 = bank.GT2
A = bars('D3 A3 D4 F4 | A2 E3 C4 E4 | A2 F3 C#4 F4 | Bb2 F3 D4 F4 | D3 A3 D4 F4 | G2 D3 Bb3 D4 | Bb2 F3 Bb3 D4 | A2 E3 C#4 G4')
A2 = bars('D3 A3 D4 F4 | A2 E3 C4 E4 | A2 F3 C#4 F4 | Bb2 F3 D4 F4 | D3 A3 D4 F4 | G2 D3 Bb3 D4 | A2 E3 C#4 G4 | D3 A3 D4 F4')
I = bars('D3 A3 D4 F4 | A2 E3 C4 E4 | D3 A3 D4 F4 | A2 E3 C#4 G4')
# the middle tune, F major: every long note sits in its chord
# owner, Dec 19 00:37: the F-major middle tune was "too happy for a graveyard". Now a minor tune that climbs and sinks, played
# low on the glass harmonica; minor chords under it (D minor, G minor, A minor), the sweet B-flat only once
GC = 'D5:1 F5:1 A5:1 | G5:2 F5:1 | E5:1 F5:1 G5:1 | A5:3 | Bb5:1 A5:1 G5:1 | F5:1.5 E5:.5 D5:1 | C#5:1 E5:1 G5:1 | A5:2 r:1'
C = bars('D3 A3 D4 F4 | G2 D3 Bb3 D4 | A2 E3 C4 E4 | D3 A3 D4 F4 | Bb2 F3 D4 F4 | D3 A3 D4 F4 | A2 E3 C#4 G4 | D3 A3 D4 F4')
MID = P['home']; MIDS = -12
KEY = 5 # the new-key stretch: this many half steps up (graveyard D minor -> G minor)
TURN = bars('G2 D3 Bb3 D4 | A2 E3 C#4 G4') # the two bars back home (G minor then A: no bright B-flat; owner, Dec 19 00:37)
CHIME = 74; LEADTONE = 61 # the chime on home (D) and on the turn (C#)
BK = 0 # breakdown 1 moved by this many half steps (written for D minor)
PULSE = (73.4, 55)
ORN = True # turns on long notes (graveyard yes; the crossroads plays plain: "too fancy")
ARPUP = 0 # running notes this many more half steps down (crossroads 12: an octave lower)
HIGH = 12 # the glass doubling the tune: 12 an octave up, -12 an octave down
BD2 = 'A4:1 D5:1 F5:1 | E5:3 | C#5:1 E5:1 F5:1 | r:3' # breakdown 2: the music box whispers the opening
BEATS = 3 # beats in a bar: 3 = the waltz (graveyard, crossroads, town, tunnel); 4 from Wolfwood on (owner, Dec 19 22:28: "getting sick of the waltz")
GROOVE = 'waltz' # with BEATS 4: 'walk' (low note on 1 and 3, chords on 2 and 4), 'drive' (steady eighth-note bass), 'half' (half-time: low on 1, chord and knock on 3)
GTCH = None # chords under tune A in the full-band parts (9, 14); None = A2 as before. Wolfwood: A (owner, Dec 19 22:55: the chords from 2:33 "sound off": its A2 is a different walk)
SKIP = set() # sections left out: '9b', 'solo2', '14a' (shorter songs, a different shape per area) # the low pulse: home note, and the note under the quiet parts (Hz) # who sings the middle tune, and how far down
# the solo: running eighths over the A chords, each bar outlining its chord
# owner, Dec 19 00:37: the running-eighths solo was "too much too quickly"; now mostly one note a beat, a few pairs
SOLO = ('D5:1 F5:1 A5:1 | E5:1.5 C5:.5 A4:1 | F5:1 C#5:1 E5:1 | D5:2 F5:1 | '
        'A5:1 F5:.5 D5:.5 F5:1 | G5:1 Bb5:1 D5:1 | F5:1 D5:1 Bb4:1 | C#5:2 E5:1')
END = 'A4:1 D5:1 F5:1 | E5:2 D5:1 | C#5:2 F5:1 | D5:3'
ENDC = bars('D3 A3 D4 F4 | A2 E3 C4 E4 | A2 F3 C#4 F4 | D3 A3 D4 F4')

def up(ch, k): return [[x + k for x in c] for c in ch] # move chords to another key (numbers)
def txt_up(t, k): # move a tune to another key
    from zone1 import tune as tn
    out = []
    for n_, l in tn(t): out.append(f'{n_}:{l}' if not n_ else (n_, l))
    return [((num(n_) + k) if n_ else None, l) for n_, l in tn(t)]
def nums(ch): return [[num(x) if isinstance(x, str) else x for x in c] for c in ch]

M = None; marks = None # set by make()
def lead(t0, notes, inst, vel, pan=0., shift=0, rev=.35, orn=True):
    vel *= bank.LEADV; b = 0; orn = orn and ORN
    seq = ornament(notes) if (orn and isinstance(notes, str)) else (notes if not isinstance(notes, str) else [(num(n_) if n_ else None, l) for n_, l in tune(notes)])
    for m, l in seq:
        if m is not None: M.play(t0 + b * spb, inst, (num(m) if isinstance(m, str) else m) + shift, l * spb * .92, vel * (1.12 if b % BEATS == 0 else 1), pan, rev)
        b += l
def third(t0, notes, inst, vel, pan, ch): # a second voice under the tune, only on notes of the chord below
    b = 0; ch = nums(ch); seq = notes if not isinstance(notes, str) else [(num(n_) if n_ else None, l) for n_, l in tune(notes)]
    for m, l in seq:
        if m is not None:
            pcs = {x % 12 for x in ch[min(int(b // BEATS), len(ch) - 1)]}; c = [k for k in range(m - 9, m - 2) if k % 12 in pcs]
            if c: M.play(t0 + b * spb, inst, max(c), l * spb * .9, vel, pan, .4)
        b += l
def groove4(t0, ch, bass=.42, chord=.2, drum=0., back=1.): # the 4-beat grooves (Wolfwood on): no oom-pah-pah
    for i, c in enumerate(nums(ch)):
        tt = t0 + i * bar; r = c[0] - (12 if c[0] >= 45 else 0); f = c[1] - (12 if c[1] >= 52 else 0)
        if GROOVE == 'drive': # a steady low pulse in eighths, the chord held soft on 1 and 3: something you can nod to
            if bass: [M.play(tt + k * spb / 2, P['bass'], r if k < 6 else f, spb * .42, bass * bank.BASSV * (.95 if k % 2 == 0 else .6), -.15, .25) for k in range(8)]
            if chord: [M.play(tt + b * spb, P['chord'], x, spb * 1.8, chord * .6 * bank.CHORDV, .35, .35) for b in (0, 2) for x in c[2:4]]
            if drum: [M.play(tt + b * spb, P['drum'], 0, .2, drum * (.8 if b in (0, 2) else .45), 0, .2) for b in (0, 1, 2, 3)]
        elif GROOVE == 'half': # half-time: a low note on 1, the chord on 3 with the knock, lots of air
            if bass: M.play(tt, P['bass'], r, spb * 1.6, bass * bank.BASSV, -.15, .25); M.play(tt + 2.5 * spb, P['bass'], f, spb * .8, bass * .55 * bank.BASSV, -.15, .25)
            if chord: [M.play(tt + 2 * spb, P['chord'], x, spb * 1.5, chord * .8 * bank.CHORDV, .35, .35) for x in c[2:4]]
            if drum: M.play(tt, P['drum'], 0, .3, drum * .7, 0, .2); M.play(tt + 2 * spb, P['drum'], 0, .25, drum * .8 * back, 0, .2)
        else: # 'walk': low note on 1, its fifth on 3, light chords on 2 and 4, the knock on 1 and 3
            if bass: M.play(tt, P['bass'], r, spb * .9, bass * bank.BASSV, -.15, .25); M.play(tt + 2 * spb, P['bass'], f, spb * .9, bass * .8 * bank.BASSV, -.15, .25)
            if chord: [M.play(tt + b * spb, P['chord'], x, spb * .7, chord * .75 * bank.CHORDV, .35, .35) for b in (1, 3) for x in c[2:4]]
            if drum: M.play(tt, P['drum'], 0, .3, drum * .8, 0, .2); M.play(tt + 2 * spb, P['drum'], 0, .2, drum * .5 * back, 0, .2)
def oompah(t0, ch, bass=.42, chord=.2, drum=0., back=1.):
    if BEATS == 4: return groove4(t0, ch, bass, chord, drum, back)
    for i, c in enumerate(nums(ch)):
        tt = t0 + i * bar; r = c[0] - (12 if c[0] >= 45 else 0)
        if bass: M.play(tt, P['bass'], r, spb * .9, bass * bank.BASSV, -.15, .25)
        if chord:
            for b in (1, 2): [M.play(tt + b * spb, P['chord'], x, spb * .7, chord * .75 * bank.CHORDV, .35, .35) for x in c[2:4]]
        if drum:
            M.play(tt, P['drum'], 0, .3, drum * .8, 0, .2)
            if back: M.play(tt + 2 * spb, P['drum'], 0, .2, drum * .4 * back, 0, .2)
def arp(t0, ch, inst, vel, pan=-.4, up_=12):
    up_ += ARPUP
    for i, c in enumerate(nums(ch)):
        tt = t0 + i * bar; lo = c[1] if c[1] < 60 else c[1] - 12
        pat = (c[0] + 12, lo + 12, c[2] + 12 - up_, c[3] + 12 - up_, c[2] + 12 - up_, lo + 12)
        if BEATS == 4: pat = (c[0] + 12, c[2] + 12 - up_, lo + 12, c[3] + 12 - up_, c[0] + 12, c[2] + 12 - up_, c[3] + 12 - up_, lo + 12)
        for k, m in enumerate(pat):
            M.play(tt + k * spb / 2, inst, m, spb * .45, vel * .7 * bank.CHORDV * (1.15 if k == 0 else 1), pan, .4)
def pad(t0, ch, v=.045): # follows the chords bar by bar, never one long note
    for i, c in enumerate(nums(ch)):
        M.play(t0 + i * bar, 'choir', c[2], bar * .96, v, .3, .7); M.play(t0 + i * bar, 'choir', c[3], bar * .96, v * .78, -.3, .7)
def fill(t0): # end of a section: a little run on the knock across the last bar's beats 2 and 3
    for k, (b, v) in enumerate(((BEATS - 2, .25), (BEATS - 1.5, .3), (BEATS - 1, .35), (BEATS - .5, .42))): M.play(t0 + b * spb, P['drum'], 0, .15, v * .8, -.2 + k * .13, .2)

def make(name, game=False):
    """Writes out/music/bank/<name>.mp3 (a draft at -29 LUFS); game=True writes audio/<name>.mp3 at the game's level instead
    (the other songs in audio/ sit at -20 LUFS; MUSIC_LEVEL sets how loud music plays)."""
    global M, marks
    M = Mix(360); marks = {'breaks': [], 'pulse': PULSE}
    t = .3; SEC = []
    SEC.append(('1', t, 'Intro'))
    # 1. Intro, 8 bars: running notes alone with a low pluck on each 1 and a chime; the pad joins in the second half
    arp(t, I + I, P['arp'], .32, .3, 12)
    for i, c in enumerate(nums(I + I)): M.play(t + i * bar, P['bass'], c[0] - 12, spb, .35 * bank.BASSV, -.15, .3)
    M.play(t, P['bell'], CHIME, 3, .16, -.4, .6); pad(t + 4 * bar, I, .03); fill(t + 7 * bar); t += 8 * bar
    SEC.append(('2', t, 'Tune A on the music box'))
    # 2. Tune A on the music box, the band in under it
    lead(t, GT, P['lead'], .6, .1); oompah(t, A, drum=.22, back=0); fill(t + 7 * bar); t += 8 * bar
    if '3' not in SKIP: # (skippable for the slow four-beat songs, which run long: owner, songs 3-5 minutes)
        SEC.append(('3', t, 'Tune A again'))
        # 3. Tune A again, now the glass voice answers under it and the celesta runs
        lead(t, GT, P['lead'], .58, .1); third(t, GT, P['third'], .22, -.2, A); oompah(t, A, .4, .16, .24); arp(t, A, P['arp2'], .15, -.45); t += 8 * bar
    SEC.append(('4', t, 'The second tune'))
    # 4. The second tune, the pad in
    lead(t, GT2, P['lead'], .55, .15); third(t, GT2, P['third'], .24, -.2, A2); oompah(t, A2, .38, .14, .24); arp(t, A2, P['arp2'], .17, -.45); pad(t, A2)
    fill(t + 7 * bar); t += 8 * bar
    SEC.append(('5', t, 'Breakdown 1'))
    # 5. Breakdown 1, 8 bars: underwater; kalimba on the beats following the chimes' notes, soft timpani, the pad walks with them
    b0 = t
    for i, (m, k3) in enumerate(((69, (57, 64, 61)), (67, (57, 64, 67)), (65, (57, 65, 61)), (62, (57, 62, 65)),
                                 (64, (57, 64, 61)), (61, (57, 64, 61)), (65, (57, 65, 62)), (64, (57, 64, 61)))):
        m, k3 = m + BK, [n + BK for n in k3] # the breakdown leans on the home key's fifth (graveyard D: on A)
        tt = t + i * bar; [M.play(tt + b * spb, P['arp'], n, .4, .3 if b == 0 else .2, .3, .4) for b, n in zip(range(BEATS), list(k3) + [k3[1]])]
        M.play(tt, 'timpani', 45 + BK, 1.2, .22, 0, .4); M.play(tt, P['bell'], m, bar * .9, .34, .3, .65)
        M.play(tt, 'choir', m - 12, bar * .96, .06, .3, .7); M.play(tt, 'choir', (57 if m != 67 + BK else 55) + BK, bar * .96, .035, -.3, .7)
    t += 8 * bar; marks['breaks'].append((b0, t))
    SEC.append(('6', t, 'Home'))
    # 6. Home, but on new voices: the celesta takes tune A, the glass an octave under it; lighter band
    lead(t, GT, P['arp2'], .62, -.1); lead(t, GT, P['home'], .26, .2, -12, orn=False); oompah(t, A, .36, .12, .2); t += 8 * bar
    if '6b' not in SKIP: lead(t, GT2, P['arp2'], .6, -.1); third(t, GT2, P['lead'], .28, .2, A2); oompah(t, A2, .36, .12, .22); arp(t, A2, P['arp'], .14, .45); fill(t + 7 * bar); t += 8 * bar
    SEC.append(('7', t, 'The middle tune, minor and low'))
    # 7. The middle tune, minor and low, twice: first plain, then with the glass answering and the celesta running
    for k in range(1 if '7b' in SKIP else 2):
        if '7b' in SKIP: k = 1 # one pass only: the fuller one
        lead(t, GC, MID, .62, .1, MIDS, orn=False); oompah(t, C, .38, .14, .22, back=k)
        if k: third(t, GC, P['lead'], .2, -.2, C); arp(t, C, P['arp2'], .13, -.45, 24); pad(t, C, .035)
        if k: fill(t + 7 * bar)
        t += 8 * bar
    SEC.append(('8', t, 'Breakdown 2'))
    # 8. Breakdown 2, 8 bars: bare groove, only the low pluck and the knock, a breath before the full band
    for i, c in enumerate(nums(A2[:4] + A2[:4])):
        tt = t + i * bar; M.play(tt, P['bass'], c[0] - (12 if c[0] >= 45 else 0), spb * .9, .42 * bank.BASSV, -.15, .25)
        M.play(tt + 2 * spb, P['bass'], c[1] - 12, spb * .6, .28 * bank.BASSV, -.1, .25)
        for b, v in (((0, .3), (1, .14), (2, .2)) if BEATS == 3 else ((0, .3), (1, .14), (2, .22), (3, .14))): M.play(tt + b * spb, P['drum'], 0, .2, v, 0, .2)
    lead(t + 4 * bar, BD2, P['lead'], .38, .2, orn=False); fill(t + 7 * bar); t += 8 * bar
    SEC.append(('9', t, 'Full band'))
    # 9. Full band, tune A: music box with the glass an octave up softly, running notes, the knock on 1 and 3
    GA = GTCH if GTCH is not None else A2
    lead(t, GT, P['lead'], .6, -.1); lead(t, GT, P['home'], .22, .2, HIGH, orn=False); oompah(t, GA, .4, .15, .26); arp(t, GA, P['arp'], .2, .45); pad(t, GA, .035)
    t += 8 * bar
    if '9b' not in SKIP: SEC.append(('9b', t, 'Second tune, full band'))
    if '9b' not in SKIP: lead(t, GT2, P['lead'], .58, .1); third(t, GT2, P['third'], .22, -.25, A2); oompah(t, A2, .4, .15, .26); arp(t, A2, P['arp2'], .16, -.45); fill(t + 7 * bar); t += 8 * bar
    SEC.append(('10', t, 'The solo'))
    # 10. The solo: celesta running notes over tune A's chords, the band light under it
    lead(t, SOLO, P['arp2'], .5, .15, orn=False); oompah(t, A, .36, .12, .22); t += 8 * bar
    if 'solo2' not in SKIP: lead(t, SOLO, P['arp2'], .5, .15, orn=False); lead(t, SOLO, P['lead'], .3, -.2, -12, orn=False); oompah(t, A, .38, .14, .24); pad(t, A, .03); fill(t + 7 * bar); t += 8 * bar
    else: fill(t - bar)
    SEC.append(('11', t, 'A new key'))
    # 11. A new key: tune A in G minor (everything a fourth up), sparse then full, and a two-bar turn back to D
    G = up(nums(A), KEY)
    lead(t, txt_up(GT, KEY), P['lead'], .52, .1, -12); oompah(t, G, .36, .12, 0); arp(t, G, P['arp'], .16, .4, 24); t += 8 * bar
    if '11b' not in SKIP:
        lead(t, txt_up(GT2, KEY), P['lead'], .55, .1); third(t, txt_up(GT2, KEY), P['third'], .22, -.2, up(nums(A2), KEY)); oompah(t, up(nums(A2), KEY), .38, .14, .24); pad(t, up(nums(A2), KEY))
        t += 8 * bar
    oompah(t, TURN, .4, .16, .22); arp(t, TURN, P['arp2'], .17, -.45); M.play(t + bar, P['bell'], LEADTONE, bar, .2, -.3, .6); fill(t + bar); t += 2 * bar
    SEC.append(('12', t, 'The second tune at home'))
    # 12. The second tune at home, the glass voice taking the lead this time, music box answering under it
    lead(t, GT2, P['home'], .62, .1); third(t, GT2, P['lead'], .3, -.2, A2); oompah(t, A2, .38, .14, .22); arp(t, A2, P['arp2'], .15, -.45); t += 8 * bar
    if '12b' not in SKIP:
        SEC.append(('12b', t, 'Bells, call and answer'))
        for i, c in enumerate(nums(C)): # the chime calls a bar, the celesta answers it, over plucked chords only; no drum
            tt = t + i * bar; M.play(tt, P['bass'], c[0] - (12 if c[0] >= 45 else 0), spb, .3 * bank.BASSV, -.15, .3)
            if i % 2 == 0: M.play(tt, P['bell'], c[3], spb * 1.8, .3, -.3, .6); M.play(tt + spb * 2, P['bell'], c[2], spb * .9, .24, -.3, .6)
            else: [M.play(tt + k * spb, P['third'], m, spb * .9, .16, .35, .45) for k, m in enumerate((c[2], c[3], c[2], c[3])[:BEATS])] # the glass answers, low (was the celesta up high: too toy-box)
            M.play(tt + spb, P['chord'], c[2], spb * .7, .1, .3, .35)
        marks['breaks'].append((t, t + 8 * bar)); t += 8 * bar
    if '13' not in SKIP:
        SEC.append(('13', t, 'Quiet stretch'))
        # 13. Quiet stretch, 8 bars: running notes and a pluck, the middle tune's opening once on the celesta (a callback)
        arp(t, C, P['arp'], .24, .3, 24) # an octave lower than the intro: owner, Dec 19 00:37, 3:30 was "too toy boxy and happy"
        for i, c in enumerate(nums(C)): M.play(t + i * bar, P['bass'], c[0] - (12 if c[0] >= 45 else 0), spb, .33 * bank.BASSV, -.15, .3)
        lead(t + 4 * bar, ' | '.join(GC.split('|')[4:]).strip(), MID, .5, -.1, MIDS, orn=False); marks['breaks'].append((t, t + 8 * bar)); t += 8 * bar
    if '13b' not in SKIP: SEC.append(('13b', t, 'The middle tune returns, full'))
    if '13b' not in SKIP: lead(t, GC, MID, .62, .1, MIDS, orn=False); third(t, GC, P['lead'], .2, -.2, C); oompah(t, C, .4, .15, .26); arp(t, C, P['arp2'], .14, -.45, 24); pad(t, C, .035); fill(t + 7 * bar); t += 8 * bar
    SEC.append(('14', t, 'Home'))
    # 14. Home, the fullest part: tune A on the music box, glass an octave up, everything in, then the second tune once more
    lead(t, GT, P['lead'], .62, -.1); lead(t, GT, P['home'], .3, .2, HIGH, orn=False); third(t, GT, P['third'], .18, -.25, GA)
    oompah(t, GA, .4, .15, .26); arp(t, GA, P['arp'], .2, .45); pad(t, GA, .035); t += 8 * bar
    if '14c' not in SKIP: lead(t, GT2, P['lead'], .6, .1); oompah(t, A2, .38, .14, .24); arp(t, A2, P['arp2'], .17, -.45); fill(t + 7 * bar); t += 8 * bar
    if '14a' not in SKIP:
        SEC.append(('14a', t, 'Livelier: a knock on every beat'))
        lead(t, GT, P['lead'], .58, .1); oompah(t, A2, .38, .14, .22); arp(t, A2, P['arp'], .18, .45, 0)
        for i in range(8): [M.play(t + i * bar + b * spb, P['drum'], 0, .15, v, 0, .2) for b, v in ((1, .12), (2, .16))]
        fill(t + 7 * bar); t += 8 * bar
    if '14b' not in SKIP:
        SEC.append(('14b', t, 'A soft last pass before the end'))
        # 14b. A soft last pass before the end: only the running notes, the pluck and the music box
        lead(t, GT, P['lead'], .5, 0); arp(t, A, P['arp'], .22, .35)
        for i, c in enumerate(nums(A)): M.play(t + i * bar, P['bass'], c[0] - (12 if c[0] >= 45 else 0), spb, .3 * bank.BASSV, -.15, .3)
        t += 8 * bar
    SEC.append(('15', t, 'Ending'))
    # 15. Ending, 4 bars: the opening phrase landing on D, a last chime
    lead(t, END, P['lead'], .5); oompah(t, ENDC, .32, .12); M.play(t + 3 * bar, P['bell'], CHIME, 3, .14, -.4, .6); t += 4 * bar

    n = int((t + 3) * bank.SR); M.dry = M.dry[:, :n]; M.wet = M.wet[:, :n]; M.n = n
    x = M.done(2.2 * bank.ROOM); x = produce(x, marks, bar, .3, round(t / bar + 2)); x = level(x)
    print([(k, f'{int(v//60)}:{int(v%60):02d}', d) for k, v, d in SEC]); print(name, round(x.shape[1] / 44100, 1), 's')
    return x

def game_files(x):
    """The graveyard in the game, and the crypt the same song slightly deeper: darker, farther away, more echo (as since Dec 17)."""
    import numpy as np
    from scipy.signal import butter, sosfilt, fftconvolve
    A = os.path.join(os.path.dirname(__file__), '..', '..', 'audio')
    save(x, f'{A}/graveyard.mp3', -20)
    sr = 44100; d = np.stack([sosfilt(butter(2, 1500, 'low', fs=sr, output='sos'), c) for c in x])
    ir = np.exp(-np.arange(int(3 * sr)) / sr / .7) * np.random.default_rng(5).normal(0, 1, int(3 * sr)) * .02
    ir = sosfilt(butter(2, 2000, 'low', fs=sr, output='sos'), ir)
    d = d * .75 + np.stack([fftconvolve(c, ir)[:d.shape[1]] for c in d]) * .6
    save(d, f'{A}/crypt.mp3', -21)
    for f in ('graveyard', 'crypt'): # 112 kb/s for phones (about 4 MB for the 4:48 song)
        subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', f'{A}/{f}.mp3', '-b:a', '112k', f'{A}/{f}-s.mp3'], check=True); os.replace(f'{A}/{f}-s.mp3', f'{A}/{f}.mp3')
if __name__ == '__main__':
    x = make('graveyard-full')
    if 'game' in sys.argv: game_files(x)
    else: save(x, f'{OUT}/graveyard-full.mp3', bank.LUFS)
