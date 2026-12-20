# Renders the small-sound takes in tools/sfx/small_takes.js (CHIRP1 songbird chirps, LVL1 level-up) offline in headless Chrome,
# the same way tools/sound_measure.py renders SOUNDS, and saves each as an mp3 for the Sound showcase. Also renders two
# game sounds for scale (the crow's caw, the blue drop) and prints the loudest-400 ms loudness of each, so the takes sit at
# a sensible level next to what's already in the game.
# Usage: python3 tools/small_takes_render.py   -> out/sfx/chirp-a.mp3, chirp-b.mp3, levelup-a.mp3, levelup-b.mp3
import os, subprocess, sys, wave
import numpy as np
from playwright.sync_api import sync_playwright
sys.path.insert(0, os.path.dirname(__file__))
from sound_measure import kweight

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SR = 44100
OUT = os.path.join(ROOT, 'out', 'sfx')
PAGE = """<!DOCTYPE html><html><body><script>var settings={sound:true,sfxVol:100},player={x:0,y:0};</script>
<script src="js/data/sounds.js"></script><script src="js/data/ambience.js"></script><script src="tools/sfx/small_takes.js"></script>
<script src="js/audio.js"></script></body></html>"""
# kind 'amb' = played like a critter (SFX_BASE*AMB_LEVEL), 'sfx' = like a game sound (SFX_BASE)
JS = """async (list)=>{const out={};for(const [n,src,kind] of list){const R=(src==='small'?SMALL_TAKES:src==='amb'?AMB_SOUNDS:SOUNDS)[n];
 const ctx=new OfflineAudioContext(1,44100*2.2,44100);const b=sfxBuild(ctx);
 const lv=kind==='amb'?SFX_BASE*AMB_LEVEL:SFX_BASE;sfxBuildSound(ctx,b.nb,b.rv,b.m,R,0.3,1,lv*(R.vol||1),0);
 const buf=await ctx.startRendering();out[n]=Array.from(buf.getChannelData(0).subarray(13230))}return out}"""
LIST = [('chirp_a', 'small', 'amb'), ('chirp_b', 'small', 'amb'), ('crit_caw', 'amb', 'amb'),
        ('level_a', 'small', 'sfx'), ('level_b', 'small', 'sfx'), ('chime_blue', 'sounds', 'sfx')]
NAMES = {'chirp_a': 'chirp-a', 'chirp_b': 'chirp-b', 'level_a': 'levelup-a', 'level_b': 'levelup-b'}


def lufs(x):
    y = kweight(np.asarray(x, float)); w = int(0.4 * SR)
    p = max(np.mean(y[i:i + w] ** 2) for i in range(0, max(1, len(y) - w), 441))
    return -0.691 + 10 * np.log10(p + 1e-12)


def main():
    os.makedirs(OUT, exist_ok=True)
    with sync_playwright() as pw:
        br = pw.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
        pg = br.new_page(); pg.goto('file://' + ROOT + '/index.html')  # same origin as the repo files
        pg.set_content(PAGE.replace('src="', 'src="file://' + ROOT + '/'))
        pg.wait_for_function('typeof SMALL_TAKES!=="undefined"&&typeof sfxBuildSound==="function"')
        res = pg.evaluate(JS, LIST); br.close()
    for n, _, _ in LIST:
        x = np.asarray(res[n], np.float32)
        print(f'{n:11s} {lufs(x):6.1f} LUFS  peak {20*np.log10(np.abs(x).max()+1e-9):6.1f} dB')
        if n not in NAMES: continue
        nz = np.nonzero(np.abs(x) > 1e-4)[0]; x = x[:min(len(x), (nz[-1] if len(nz) else 0) + int(0.3 * SR))]  # trim the tail
        wav = os.path.join(OUT, NAMES[n] + '.wav')
        with wave.open(wav, 'wb') as f:
            f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((np.clip(x, -1, 1) * 32767).astype('<i2').tobytes())
        subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', wav, '-b:a', '160k', wav[:-4] + '.mp3'], check=True); os.remove(wav)


if __name__ == '__main__':
    main()
