"""Four new instruments for Dungeon 1, the drowned monastery (owner, Dec 19 23:33: "introduce some new instruments ... let's create
some new sounds"; the areas were starting to sound samey). Our own recipes, not reuses of bank.py's; hooked in by wrapping bank.note,
so no shared file changes. Easy on the ears like softbox: highs rolled off, every note damped once its time is up (nothing stacks
into a ring), no drone, no bell lead, no heartbeat.
  sunkkeys  drowned keys: two slightly detuned soft tones, a slow tape wobble, an underwater roll-off that closes as the note fades
  lowbow    a short low bowed string: swells in, leans, stops (rosin grit at the start, never held past its time)
  claypot   a tuned clay-pot water drum: a round thump whose pitch sags a little ("bwoop"), a wet tick on top
  rusttap   a quiet rusty metal tap: a small inharmonic clank, dull and short, mostly felt as texture
  python3 tools/music/inst_dungeon.py          -> out/music/bank/inst-dungeon-<name>.mp3 (each alone, ~8 s, G minor)
  python3 tools/music/inst_dungeon.py takes    -> out/music/bank/dungeon-new-da.mp3, -db, -dc (the samples re-voiced)
"""
import os, sys, numpy as np
sys.path.insert(0, os.path.dirname(__file__))
import bank
from bank import SR, hz, lp, bp, Mix, save, OUT, R

def _gate(t, dur, rel=.12): return np.clip((dur + rel - t) / rel, 0, 1) ** 2

def _sunkkeys(f, dur, vel):
    n = int((dur + .5) * SR); t = np.arange(n) / SR
    wob = 1 + .0035 * np.sin(2 * np.pi * .55 * t) + .0015 * np.sin(2 * np.pi * 1.3 * t + 1) # slow tape wobble
    ph = np.cumsum(f * wob) / SR
    x = np.sin(2 * np.pi * ph) + .45 * np.sin(2 * np.pi * ph * 1.006) + .18 * np.sin(4 * np.pi * ph) * np.exp(-t / .25) + .06 * np.sin(6 * np.pi * ph) * np.exp(-t / .1)
    e = np.minimum(1, t / .012) * (.35 + .65 * np.exp(-t / .9))
    y = x * e * _gate(t, dur, .2)
    # underwater: a darker copy blended in as the note fades (the filter "closes")
    y = lp(y, 1600) * (1 - .5 * (1 - np.exp(-t / .6))) + lp(y, 500) * .5 * (1 - np.exp(-t / .6))
    return lp(y, 2200) * vel * .55

def _lowbow(f, dur, vel):
    n = int((dur + .35) * SR); t = np.arange(n) / SR
    saw = sum(np.sin(2 * np.pi * f * k * t + .3 * k) / k ** 1.25 for k in range(1, 12))
    vib = 1 + .004 * np.clip((t - .25) / .3, 0, 1) * np.sin(2 * np.pi * 5 * t)
    saw = sum(np.sin(2 * np.pi * np.cumsum(f * k * vib) / SR) / k ** 1.25 for k in range(1, 12))
    grit = bp(R.normal(0, 1, n), f * 2, min(f * 8, 4000)) * np.exp(-t / .08) * .25
    a = min(.22, dur * .4); e = np.clip(t / a, 0, 1) ** 1.5 * (1 - .25 * np.clip((t - a) / max(dur - a, .01), 0, 1))
    return lp((saw + grit) * e * _gate(t, dur, .18), 1500) * vel * .5

def _claypot(f, dur, vel):
    n = int(.9 * SR); t = np.arange(n) / SR
    fr = f * (1 + .18 * np.exp(-t / .035)) * (1 - .06 * (1 - np.exp(-t / .25))) # starts a touch high, sags: bwoop
    x = np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t / .22) + .3 * np.sin(2 * np.pi * np.cumsum(fr * 1.52) / SR) * np.exp(-t / .09)
    x += bp(R.normal(0, 1, n), 900, 2400) * np.exp(-t / .012) * .35 # the wet tick of a hand on the skin
    return lp(x * np.minimum(1, t / .0015), 2000) * vel * .75

def _rusttap(f, dur, vel):
    n = int(.5 * SR); t = np.arange(n) / SR
    P = ((1, 1, .09), (2.41, .5, .05), (3.73, .3, .035), (5.19, .15, .02)) # inharmonic, short: a clank, not a bell
    x = sum(g * np.sin(2 * np.pi * f * r * t + r) * np.exp(-t / d) for r, g, d in P)
    x += bp(R.normal(0, 1, n), 1500, 3500) * np.exp(-t / .006) * .22
    return lp(x * np.minimum(1, t / .001), 2600) * vel * .5

NEW = dict(sunkkeys=_sunkkeys, lowbow=_lowbow, claypot=_claypot, rusttap=_rusttap)
_old = bank.note
def note(inst, m, dur, vel=.7):
    if inst in NEW: return NEW[inst](hz(m), dur, vel)
    return _old(inst, m, dur, vel)
bank.note = note # Mix.play looks note up in bank at call time

# the re-voiced palette: the music box lead stays (the family's signature); the band underneath goes drowned
PAL = dict(lead='softbox', third='lowbow', bass='claypot', chord='sunkkeys', arp='sunkkeys', arp2='rusttap', home='lowbow', bell='sunkkeys', drum='rusttap')

def solo():
    G = 'G4:1 Bb4:1 D5:1 C5:1 | Bb4:2 A4:1 G4:1 | Eb4:1 G4:1 C5:2 | D5:3 r:1'
    spb = 60 / 90
    for name in NEW:
        M = Mix(12); t = .3
        if name == 'claypot':
            for i, m in enumerate([43, 43, 50, 43, 46, 43, 50, 48] * 2): M.play(t + i * spb * .5 * 2, name, m - 12, .3, .7 if i % 2 == 0 else .45)
        elif name == 'rusttap':
            for i in range(16): M.play(t + i * spb, name, 67 + (5 if i % 4 == 3 else 0), .2, .6 if i % 2 == 0 else .35)
        elif name == 'lowbow':
            for i, m in enumerate([43, 39, 36, 38]): M.play(t + i * 4 * spb * .5, name, m, 1.6 * spb, .7)
            M.line(t, spb * .5, G.replace('4:', '3:').replace('5:', '4:'), name, .6, legato=.85)
        else:
            M.line(t, spb, G, name, .7)
            for i, c in enumerate([(43, 46, 50), (39, 43, 46), (36, 39, 43), (38, 42, 45)]):
                for m in c: M.play(t + i * 4 * spb, name, m, 3.6 * spb, .3)
        x = M.done(1.2); save(x, f'{OUT}/inst-dungeon-{name}.mp3', -29); print(name, 'ok')

def takes():
    import full, cross3, dungeon3 # dungeon3 only adds da/db/dc to cross3.TAKES on import
    full.P.update(PAL)
    for k in ('da', 'db', 'dc'):
        o = dict(cross3.TAKES[k], name='dungeon-new'); cross3.TAKES[k + 'n'] = o; cross3.take(k + 'n') # own file name, the originals stay
        os.replace(f"{OUT}/dungeon-new-1min-{k}n.mp3", f"{OUT}/dungeon-new-{k}.mp3")

if __name__ == '__main__':
    takes() if 'takes' in sys.argv else solo()
