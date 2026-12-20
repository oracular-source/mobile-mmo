"""New instruments for the Ruined Chapel (MUS10, owner Dec 19 23:33: the samples "sound samey ... introduce some new instruments ...
draft up some new instruments. Let's create some new sounds"). Four recipes of our own, same 22 kHz soundbank rules as bank.py:
soft top end, every note damped once its time is up (no notes stacking into a ring), nothing plucky jumping out.
  ashreed:  a breathy reed hum (two slightly detuned reeds that beat slowly, a little breath noise), kept far back; never a drone
  candlebowl: a struck singing bowl, soft and short: a few out-of-tune partials that shimmer, damped after its time
  feltharp: a dry felted pluck, warm, the high strings dying first; no bright snap
  hollowvoice: a wordless voice in short notes, between "oo" and "ah", a slow sway in pitch
They plug into bank.note (Mix.play looks `note` up in bank at call time, so wrapping it is enough); every other instrument
is unchanged. Nothing shared is edited.
  python3 tools/music/inst_chapel.py sheet       -> out/music/bank/inst-chapel-<name>.mp3 (each alone, ~8 s, G minor)
  python3 tools/music/inst_chapel.py [ca cb cc]  -> out/music/bank/chapel-new-c?.mp3 (the chapel takes, re-voiced)
"""
import os, sys, numpy as np
sys.path.insert(0, os.path.dirname(__file__))
import bank, full, cross3, chapel3 # chapel3 adds the takes ca/cb/cc to cross3.TAKES
from bank import SR, hz, table, osc, lp, bp, Mix, save, OUT

_R = np.random.default_rng(23)
REED_A = table([1, .55, .42, .3, .22, .16, .11, .08, .05]) # reed: a soft sawtooth with the top shaved off
REED_B = table([1, .2, .38, .1, .2, .05, .1])                # its partner, hollower (odd partials stronger)
GLOT = table([1 / k for k in range(1, 22)])                  # the voice's buzz before the mouth shapes it

def gate(t, dur, rel):
    return np.clip((dur + rel - t) / rel, 0, 1) ** 2

def new_note(inst, m, dur, vel=.7):
    f = hz(m)
    if inst == 'ashreed': # harmonium-ish but far back: slow swell in, a slow beat between two reeds, breath on top
        n = int((dur + .25) * SR); t = np.arange(n) / SR
        x = osc(REED_A, f, n, vib=.002, rate=4.3) + .7 * osc(REED_B, f * 1.0035, n) # ~1 beat a second at middle C
        x += .05 * bp(_R.normal(0, 1, n), min(f * 2, 2500), min(f * 6, 5000)) # breath
        e = np.minimum(1, t / .09) * (.82 + .18 * np.exp(-t / .3)) * gate(t, dur, .18)
        return lp(lp(x, 1600), 2200) * e * vel * .3
    if inst == 'candlebowl': # struck bowl: partials not in tune with each other, each a pair that shimmers; damped after its time
        n = int((dur + .45) * SR); t = np.arange(n) / SR
        P = ((1, 1, 1.3), (2.71, .32, .55), (5.12, .1, .22), (8.2, .03, .1))
        x = sum(g * (np.sin(2 * np.pi * f * r * t) + .8 * np.sin(2 * np.pi * f * r * 1.0021 * t)) * np.exp(-t / d) for r, g, d in P)
        x += .3 * lp(_R.normal(0, 1, n), 1200) * np.exp(-t / .006) # the soft mallet
        return lp(x * np.minimum(1, t / .004), 3000) * gate(t, dur, .35) * vel * .5
    if inst == 'feltharp': # felted pluck: upper partials die much faster than the low ones, a dull thump at the start
        n = int((min(dur, 1.4) + .3) * SR); t = np.arange(n) / SR
        x = sum(k ** -1.6 * np.sin(2 * np.pi * f * k * 1.0004 ** k * t) * np.exp(-t / (.9 * k ** -.85)) for k in range(1, 9))
        x += .25 * lp(_R.normal(0, 1, n), 500) * np.exp(-t / .012)
        return lp(x * np.minimum(1, t / .003), 2400) * gate(t, dur, .12) * vel * .75
    if inst == 'hollowvoice': # a buzz shaped by two mouth resonances, gliding from "oo" toward "ah" through the note
        n = int((dur + .2) * SR); t = np.arange(n) / SR
        # owner, Dec 19 23:42: "static in the background": no breath noise any more, and the buzz only carries partials under
        # ~3.5 kHz (the full 21 folded back as fizz on high notes at 22 kHz); each mouth resonance filtered twice so it's smooth
        src = osc(table([1 / k for k in range(1, max(2, min(21, int(3500 / f))) + 1)]), f, n, vib=.006, rate=5., delay=.2)
        b2 = lambda x, lo, hi: bp(bp(x, lo, hi), lo, hi)
        oo = b2(src, 260, 420) + .6 * b2(src, 700, 950); ah = b2(src, 620, 820) + .5 * b2(src, 1050, 1300)
        w = np.clip(t / max(dur, .2), 0, 1) * .6
        x = (1 - w) * oo + w * ah
        e = np.minimum(1, t / .06) * gate(t, dur, .15)
        return lp(lp(x, 2000), 2400) * e * vel * 1.6 # filtered twice is quieter: gain raised to stay ~2 dB under the bass # ~2 dB under the bass in the mix, never level with the lead
    return _old(inst, m, dur, vel)

_old = bank.note
bank.note = new_note
NEW = ('ashreed', 'candlebowl', 'feltharp', 'hollowvoice')

# The chapel palette: the music box stays the lead (the family's signature); the new voices take the parts around it.
CHAPEL_P = dict(full.P, third='hollowvoice', chord='ashreed', arp='feltharp', arp2='candlebowl', home='hollowvoice', bell='candlebowl')

def sheet():
    phrase = 'G4:1 Bb4:1 D5:1 C5:1 | Bb4:1 A4:1 G4:2 | D5:1 Eb5:1 D5:1 Bb4:1 | G4:4'
    for name in NEW:
        M = Mix(10); low = -12 if name == 'ashreed' else 0
        M.line(.2, 60 / 96 * 1, phrase, name, .7, 0, .4, low)
        if name == 'ashreed': # a reed also plays chords: the last bar as a soft G minor
            for k in (43, 50, 55, 58): M.play(.2 + 12 * 60 / 96, name, k, 2.2, .45, 0, .4)
        x = M.done(2.2 * .55); save(x, f'{OUT}/inst-chapel-{name}.mp3', bank.LUFS); print(name)

def takes(ks):
    full.P.clear(); full.P.update(CHAPEL_P)
    for k in ks:
        cross3.TAKES[k] = dict(cross3.TAKES[k], name='chapel-new'); cross3.take(k)
        os.replace(f'{OUT}/chapel-new-1min-{k}.mp3', f'{OUT}/chapel-new-{k}.mp3')

if __name__ == '__main__':
    a = sys.argv[1:]
    if not a or 'sheet' in a: sheet()
    ks = [k for k in a if k in ('ca', 'cb', 'cc')] or ([] if a == ['sheet'] else ['ca', 'cb', 'cc'])
    if ks: takes(ks)
