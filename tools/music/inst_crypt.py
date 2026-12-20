"""Four new instruments for the crypt, the Skeleton King's tomb under the Sunken Graveyard (MUS12; owner Dec 19 23:33: new areas get
new instruments of their own, "create some new sounds", the songs were starting to sound samey). Our own recipes, not reuses; hooked in
by wrapping bank.note like inst_dungeon.py, so no shared file changes. Easy on the ears: highs rolled off, every note damped once its
time is up (nothing stacks into a ring), no drone, no bell lead, no heartbeat (saved for Iris).
  bonemar   bone marimba: a dry, hollow knock with a short woody tone, like tapping old bones; the running notes
  tombdrum  tomb drum: a deep, soft thud with a stone-room knock behind it; the beat
  gutbass   gut bass: a muted low plucked string, round and short, a little buzz; the bass
  hollowpipe hollow pipes: soft stopped pipes, breathy at the start, short and dark (not an organ, never held); the chords
  python3 tools/music/inst_crypt.py          -> out/music/bank/inst-crypt-<name>.mp3 (each alone, ~8 s, D minor)
"""
import os, sys, numpy as np
sys.path.insert(0, os.path.dirname(__file__))
import bank
from bank import SR, hz, lp, bp, Mix, save, OUT, R

def _gate(t, dur, rel=.12): return np.clip((dur + rel - t) / rel, 0, 1) ** 2

def _bonemar(f, dur, vel):
    n = int(.6 * SR); t = np.arange(n) / SR
    # a bar struck with a hard mallet: the fundamental, a strong 4th partial (marimba-like) and an odd 9.2 partial that dies fast (bone, not wood)
    P = ((1, 1, .16), (3.93, .32, .05), (9.2, .12, .012), (2.71, .1, .03))
    x = sum(g * np.sin(2 * np.pi * f * r * t + r) * np.exp(-t / d) for r, g, d in P)
    x += bp(R.normal(0, 1, n), 1200, 3000) * np.exp(-t / .004) * .3 # the click of the mallet
    x *= np.minimum(1, t / .0012) * _gate(t, max(dur, .1), .08)
    return lp(x, 2600) * vel * .6

def _tombdrum(f, dur, vel):
    n = int(1.0 * SR); t = np.arange(n) / SR
    fr = f * (1 + .35 * np.exp(-t / .02)) # a quick pitch drop at the hit
    body = np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t / .28)
    skin = bp(R.normal(0, 1, n), 120, 600) * np.exp(-t / .05) * .35
    # the stone room: a dull second knock ~70 ms later, quieter and darker (no long echo)
    d = int(.07 * SR); room = np.zeros(n); room[d:] = lp(body[:-d] + skin[:-d], 400) * .22
    x = (body + skin + room) * np.minimum(1, t / .002)
    return lp(x, 900) * vel * .85

def _gutbass(f, dur, vel):
    n = int((dur + .3) * SR); t = np.arange(n) / SR
    # plucked string, palm-muted: harmonics fall away fast, a small buzz on the attack
    x = sum(np.sin(2 * np.pi * f * k * t + .2 * k) / k ** 1.6 * np.exp(-t * (2.5 + 3.5 * k)) for k in range(1, 9))
    buzz = np.tanh(3 * np.sin(2 * np.pi * f * t)) * np.exp(-t / .03) * .12
    x = (x + buzz) * np.minimum(1, t / .003) * _gate(t, min(dur, .9), .1)
    return lp(x, 1100) * vel * .9

def _hollowpipe(f, dur, vel):
    n = int((dur + .4) * SR); t = np.arange(n) / SR
    # a stopped pipe: odd harmonics only, soft; a chiff of breath at the start; slight beating from a second pipe a hair sharp
    tone = np.sin(2 * np.pi * f * t) + .22 * np.sin(2 * np.pi * 3 * f * t + .5) + .06 * np.sin(2 * np.pi * 5 * f * t)
    tone += .35 * np.sin(2 * np.pi * f * 1.004 * t + 1.1)
    chiff = bp(R.normal(0, 1, n), f * 2, min(f * 6, 3500)) * np.exp(-t / .04) * .3
    a = min(.09, dur * .3); e = np.clip(t / a, 0, 1) * (1 - .3 * np.clip((t - a) / max(dur, .05), 0, 1))
    x = (tone * e + chiff) * _gate(t, dur, .2)
    return lp(x, 1400) * vel * .42

NEW = dict(bonemar=_bonemar, tombdrum=_tombdrum, gutbass=_gutbass, hollowpipe=_hollowpipe)
_old = bank.note
def note(inst, m, dur, vel=.7):
    if inst in NEW: return NEW[inst](hz(m), dur, vel)
    return _old(inst, m, dur, vel)
bank.note = note # Mix.play looks note up in bank at call time

# the crypt's palette: the music box keeps the tune (the family's signature); bones, pipes and the tomb drum underneath
PAL = dict(lead='softbox', third='hollowpipe', bass='gutbass', chord='hollowpipe', arp='bonemar', arp2='bonemar', home='hollowpipe', bell='bonemar', drum='tombdrum')

def solo():
    G = 'D4:1 F4:1 A4:1 G4:1 | F4:2 E4:1 D4:1 | Bb3:1 D4:1 G4:2 | A4:3 r:1'
    spb = 60 / 90
    for name in NEW:
        M = Mix(12); t = .3
        if name == 'tombdrum':
            for i in range(16): M.play(t + i * spb, name, 38 + (5 if i % 4 == 2 else 0) - 12, .4, .75 if i % 2 == 0 else .45)
        elif name == 'gutbass':
            for i, m in enumerate([38, 38, 45, 38, 39, 39, 46, 39] * 2): M.play(t + i * spb, name, m - 12, .45 * spb, .7 if i % 2 == 0 else .5)
        elif name == 'bonemar':
            M.line(t, spb * .5, G.replace('4:', '5:').replace('3:', '4:'), name, .6)
            M.line(t + 8 * spb, spb * .5, G.replace('4:', '5:').replace('3:', '4:'), name, .5)
        else:
            for i, c in enumerate([(50, 53, 57), (51, 55, 58), (46, 50, 53), (45, 49, 52)]):
                for m in c: M.play(t + i * 4 * spb, name, m, 1.6 * spb, .35); M.play(t + i * 4 * spb + 2 * spb, name, m, 1.2 * spb, .25)
        x = M.done(1.2); save(x, f'{OUT}/inst-crypt-{name}.mp3', -29); print(name, 'ok')

if __name__ == '__main__':
    solo()
