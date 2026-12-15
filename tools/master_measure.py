# How far can the master (SFX_MASTER, js/data/sounds.js) go up? (MASTER1, Dec 15.) Plays short scenes offline (headless
# Chrome) through the game's own compressor, then through the same boost + limiter the live game uses, at several boosts.
# Usage: python3 tools/master_measure.py [boost ...]     (default 2 3 4 5 6 8)
# Prints per scene: LUFS (how loud it feels), true gain over today's 2, squash (dB of loudness the limiter takes away:
# under ~1 is inaudible, over ~3 sounds flat and pumping) and over (share of samples past full scale = crackle).
# All sliders at the owner's 70. Keep LIMITER in step with sfxBuild (js/audio.js).
import os, sys
import numpy as np
from playwright.sync_api import sync_playwright
from sound_measure import ROOT, PAGE, loudness
SCENES = {  # [time s, sound, level on top of its own]
    'one sword hit': [[0.3, 'hit_blade', 1]],
    'one spell': [[0.3, 'rel_fire', 0.48]],
    'wolf notices': [[0.3, 'notice_wolf', 0.8]],
    'blue drop': [[0.3, 'chime_blue', 1]],
    'solo fight': [[0.3 + i * 0.9, n, v] for i, (n, v) in enumerate([('hit_blade', 1), ('attack_wolf', 1), ('rel_nature', 0.48), ('hit_blade', 1), ('attack_wolf', 1), ('crit_blade', 1), ('die_wolf', 0.8)])],
    'busy group fight': [[0.3 + i * 0.13, n, v] for i, (n, v) in enumerate([('hit_blade', 1), ('attack_skel', 1), ('rel_fire', 0.48), ('hurt', 0.55), ('crit_blunt', 1), ('attack_dead', 1), ('rel_frost', 0.48), ('hit_fist', 1), ('notice_skel', 0.8), ('die_skel', 0.8), ('hit_blade', 1), ('rel_shadow', 0.48)] * 3)],
    'boss at his loudest': [[0.3, 'boss_toll', 1], [0.35, 'crit_blade', 1], [0.4, 'attack_king', 1], [0.5, 'rel_fire', 0.48], [0.6, 'bride_wail', 1], [0.7, 'hit_blade', 1], [0.8, 'hurt', 0.55]],
}
JS = """async ([ev,boosts])=>{const T=Math.max(...ev.map(e=>e[0]))+2.5,SR=44100,c=new OfflineAudioContext(1,SR*T,SR),b=sfxBuild(c);
 for(const [t,n,v] of ev){const R=SOUNDS[n];if(!R)throw n;sfxBuildSound(c,b.nb,b.rv,b.m,R,t,1,SFX_BASE*0.7*(R.vol||1)*v,0)}
 const buf=await c.startRendering(),out={};
 for(const g of boosts)for(const lim of [0,1]){const d=new OfflineAudioContext(1,SR*T,SR),s=d.createBufferSource(),u=d.createGain();s.buffer=buf;u.gain.value=g;s.connect(u);
  if(lim){const L=d.createDynamicsCompressor();L.threshold.value=-2;L.knee.value=0;L.ratio.value=20;L.attack.value=0.001;L.release.value=0.08;u.connect(L);L.connect(d.destination)}else u.connect(d.destination);
  s.start();out[g+'_'+lim]=Array.from((await d.startRendering()).getChannelData(0))}return out}"""
def main():
    boosts = [float(x) for x in sys.argv[1:]] or [2, 3, 4, 5, 6, 8]
    with sync_playwright() as p:
        br = p.chromium.launch(executable_path='/usr/bin/google-chrome' if os.path.exists('/usr/bin/google-chrome') else None)
        pg = br.new_page()
        pg.route('http://local/', lambda r: r.fulfill(body=PAGE, content_type='text/html'))
        pg.route('http://local/js/**', lambda r: r.fulfill(path=os.path.join(ROOT, r.request.url.split('http://local/')[1].split('?')[0])))
        pg.goto('http://local/')
        for name, ev in SCENES.items():
            d = pg.evaluate(JS, [ev, boosts]); base = None
            print(name)
            for g in boosts:
                k = str(int(g)) if g == int(g) else str(g)
                x, raw = np.array(d[k + '_1']), np.array(d[k + '_0'])
                lu = loudness(x); base = lu if base is None else base
                # a limiter with nothing to do still adds Chrome's fixed make-up gain; leave that out of "squash"
                mk = 0.6 * (2 - 2 / 20)
                print(f"  x{k:4} {lu:6.1f} LUFS  {lu - base:+5.1f} dB  squash {loudness(raw) + mk - lu:4.1f}  peak {20 * np.log10(np.abs(x).max() + 1e-9):5.1f}  over {100 * np.mean(np.abs(x) > 1):.3f}%")
        br.close()
if __name__ == '__main__':
    main()
