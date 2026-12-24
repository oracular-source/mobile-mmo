"""Three new music-box voices (owner, Dec 24: "I want Music Box, but like more ominous and like more robust and more mature").
Each keeps what players know (a struck metal tine on a comb) but darker and fuller than `softbox`. Hooked in by wrapping
bank.note like inst_crypt.py, so no shared file changes. Same ear rules as softbox: highs rolled off (nothing above ~3 kHz to
speak of), every note damped once its time is up (nothing stacks into a ring), no held drone.
  box2a  Iron comb:   a heavier, lower tine. Each note has a soft tine an octave under it, a longer, darker body with one
                      slightly off-true metal partial, and a wooden box resonating under it (a low-mid bloom, ~250-500 Hz).
  box2b  Felted box:  a felt-covered hammer (no click), two tines a hair apart for width, and under each note a short, breathy
                      low-octave reed that swells with the note and stops with it (never longer than the note).
  box2c  Haunted box: an old box gone slightly wrong: each note sags a few cents and wavers like worn tape, a very quiet ghost
                      tine a half step up, a low bell-like body an octave down, the top end dulled like an old recording.
  python3 tools/music/inst_box2.py   -> out/music/bank/box2-solo-<a|b|c>.mp3 (+ box2-solo-old.mp3), an 8-bar phrase each
"""
import os, sys, numpy as np
sys.path.insert(0, os.path.dirname(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
import bank
from bank import SR, hz, lp, bp, Mix, save, OUT, R

def _gate(t, dur, rel=.12): return np.clip((dur + rel - t) / rel, 0, 1) ** 2 # damped when its time is up
def _s(f, t, ph=0.): return np.sin(2 * np.pi * f * t + ph)

def _box2a(f, dur, vel): # Iron comb
    n = int(2.0 * SR); t = np.arange(n) / SR
    x = _s(f, t) * np.exp(-t / .55) # the tine: a longer body than softbox (.35)
    x += .55 * _s(f / 2, t, .4) * np.exp(-t / .7) # a heavier tine an octave under it
    x += .12 * _s(f * 2, t) * np.exp(-t / .1) # a little octave shine at the strike, gone fast
    x += .06 * _s(f * 2.76, t, 1.) * np.exp(-t / .06) # one off-true metal partial, dark and short
    wood = bp(x, 250, 500) * 1.1 # the wooden box: the low-mids bloom
    knock = bp(R.normal(0, 1, n), 200, 700) * np.exp(-t / .012) * .12 # the comb's strike on the box, felt more than heard
    x = (x + wood + knock) * np.minimum(1, t / .006) * _gate(t, dur, .15)
    return lp(lp(x, 2200), 2800) * vel * .53 # levels: the tune band (400-3000 Hz) matched to softbox

def _box2b(f, dur, vel): # Felted box
    n = int(2.0 * SR); t = np.arange(n) / SR
    tine = lambda g: _s(f * g, t) * np.exp(-t / .45) + .07 * _s(f * 2 * g, t) * np.exp(-t / .1)
    x = (tine(.9977) + tine(1.0023)) / 2 # two tines a hair apart (±4 cents): width, a slow shimmer
    x *= np.minimum(1, t / .022) # felt on the hammer: a 22 ms rounded strike, no click
    # the breathy low double: a soft reed an octave under, swelling in and stopping with the note (never longer)
    hold = max(.12, dur); a = min(.07, hold * .4)
    reed = _s(f / 2, t) + .25 * _s(f, t, .7) + .1 * _s(f * 1.5, t, 1.3) # octave-under reed with a hollow fifth in it
    reed = lp(reed + bp(R.normal(0, 1, n), f * .5, min(f * 2, 2000)) * .08, 1200) # a breath of air
    reed *= np.clip(t / a, 0, 1) * (1 - .45 * np.clip((t - a) / hold, 0, 1)) * _gate(t, hold, .1)
    x = (x + .42 * reed) * _gate(t, dur, .15)
    return lp(lp(x, 2400), 3000) * vel * .97

def _box2c(f, dur, vel): # Haunted box
    n = int(2.0 * SR); t = np.arange(n) / SR
    k = (f * 7.3) % 1 # each pitch wavers a little differently (fixed, so renders repeat)
    wow = 1 - .0045 * (1 - np.exp(-t / .5)) + .0022 * np.sin(2 * np.pi * (.7 + .25 * k) * t + 6 * k) # sags a few cents, worn-tape waver
    ph = np.cumsum(f * wow) / SR * 2 * np.pi
    x = np.sin(ph) * np.exp(-t / .5) + .08 * np.sin(2 * ph) * np.exp(-t / .1)
    x += .045 * np.sin(ph * 2 ** (1 / 12) + 2) * np.exp(-t / .22) # the ghost tine, a half step up, barely there
    x += .42 * (np.sin(ph / 2) * np.exp(-t / .75) + .2 * np.sin(ph / 2 * 2.76) * np.exp(-t / .15)) # low bell-like body, an octave down
    x = np.tanh(1.3 * x) / np.tanh(1.3) # a touch of old-speaker warmth
    x *= np.minimum(1, t / .01) * _gate(t, dur, .15)
    return lp(lp(x, 1800), 2400) * vel * .6 # tape-age dullness

NEW = dict(box2a=_box2a, box2b=_box2b, box2c=_box2c)
_old = bank.note
def note(inst, m, dur, vel=.7):
    if inst in NEW: return NEW[inst](hz(m), dur, vel)
    return _old(inst, m, dur, vel)
bank.note = note # Mix.play looks note up in bank at call time

PHRASE8 = 'F4:1 Ab4:1 C5:1 Ab4:1 | Db5:1 C5:1 Bb4:2 | Ab4:1 C5:1 F5:1.5 Eb5:.5 | D5:2 B4:2 | C5:1 F5:1 Ab5:1 F5:1 | Gb5:1 F5:.5 Db5:.5 Bb4:2 | Ab4:1 B4:1 D5:1 F5:1 | C5:3 r:1'
def solo():
    for k, inst in (('old', 'softbox'), ('a', 'box2a'), ('b', 'box2b'), ('c', 'box2c')):
        M = Mix(23); M.line(.3, 60 / 96, PHRASE8, inst, .6, 0, .35, 0, .92)
        save(M.done(1.2), f'{OUT}/box2-solo-{k}.mp3', -29); print('solo', k, flush=True)
if __name__ == '__main__': solo()
