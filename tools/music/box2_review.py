"""Old music box vs the three new ones (inst_box2.py), in real songs: the first minute of the crypt song (Wingbeat) and the
graveyard song, with only the music-box parts swapped (every full.P key that plays softbox: graveyard lead, arp, bell; crypt lead).
  python3 tools/music/box2_review.py <crypt|graveyard> <old|a|b|c>  -> out/music/bank/box2-<song>-<voice>.mp3 (60 s, -29 LUFS)
One song+voice per run (cryptsong changes full's settings when it loads, so songs can't share a process)."""
import os, sys, numpy as np
sys.path.insert(0, os.path.dirname(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
song, voice = sys.argv[1], sys.argv[2]; sys.argv = sys.argv[:1]
if song == 'crypt': import cryptsong
import full, bank, inst_box2
from bank import save, OUT
inst = {'old': 'softbox', 'a': 'box2a', 'b': 'box2b', 'c': 'box2c'}[voice]
for k, v in list(full.P.items()):
    if v == 'softbox': full.P[k] = inst
print(song, voice, full.P)
_play = bank.Mix.play; LEAD = np.zeros(int(61 * bank.SR)) # the music box alone (dry, mono), for the 'still heard over the band' check
def play(self, t, i, m, dur, vel=.7, pan=0., rev=.4):
    _play(self, t, i, m, dur, vel, pan, rev)
    if i == inst and t < 61:
        y = bank.note(i, m, dur, vel); a = int(t * bank.SR); k = min(len(y), LEAD.size - a); LEAD[a:a + k] += y[:k] * .7
bank.Mix.play = play
x = full.make(f'box2-{song}-{voice}')
n = 60 * 44100; x = x[:, :n].copy(); f = 2 * 44100; x[:, -f:] *= np.linspace(1, 0, f) ** 2 # first minute, 2 s fade
save(x, f'{OUT}/box2-{song}-{voice}.mp3', -29)
np.save(f'/tmp/box2-{song}-{voice}.npy', x.astype(np.float32)); np.save(f'/tmp/box2-{song}-{voice}-lead.npy', LEAD.astype(np.float32)) # for the level checks
