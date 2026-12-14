# Renders every sound in js/data/sounds.js offline (headless Chrome, OfflineAudioContext) and measures it, so sounds
# can be kept apart without listening (Claude can't hear). Rule in docs/research/sound-design.md.
# Usage: python3 tools/sound_measure.py [name ...]   (no names = every sound)
# Prints per sound: LUFS (how loud it feels, K-weighted, loudest 400 ms), loudness (RMS of the first 0.25 s, dB), peak (loudest 50 ms, dB), spectral centre (Hz), energy share per band
# (<300 Hz, 300-1k, 1k-3k, >3k), length to -40 dB, and the closest other sound by band shape.
# Dec 13: each sound starts 0.3 s into the render (then that lead-in is cut): started at 0 s, sharp attacks read 6-10 dB
# too quiet, which let hits and monster attacks drift far louder than spells.
import json, os, sys
import numpy as np
from scipy.signal import lfilter
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SR = 44100
PAGE = """<!DOCTYPE html><html><body><script>var settings={sound:true,sfxVol:100},player={x:0,y:0};</script>
<script src="js/data/sounds.js"></script><script src="js/audio.js"></script></body></html>"""
JS = """async (names)=>{const out={};for(const n of names){const R=SOUNDS[n];const ctx=new OfflineAudioContext(1,44100*1.8,44100);
 const b=sfxBuild(ctx);sfxBuildSound(ctx,b.nb,b.rv,b.m,R,0.3,1,SFX_BASE*(R.vol||1),0);const buf=await ctx.startRendering();
 out[n]=Array.from(buf.getChannelData(0).subarray(13230))}return out}"""


def kweight(x, sr=SR):
    """ITU-R BS.1770 K-weighting (a high shelf around 1.7 kHz + a low cut): roughly how loud people hear a sound,
    used for loudness (LUFS). Biquads worked out for any sample rate (pyloudnorm's formulas)."""
    def shelf():
        G, Q, f0 = 3.999843853973347, 0.7071752369554196, 1681.974450955533
        K = np.tan(np.pi * f0 / sr); Vh = 10 ** (G / 20); Vb = Vh ** 0.4996667741545416
        a0 = 1 + K / Q + K * K
        return [(Vh + Vb * K / Q + K * K) / a0, 2 * (K * K - Vh) / a0, (Vh - Vb * K / Q + K * K) / a0], [1, 2 * (K * K - 1) / a0, (1 - K / Q + K * K) / a0]
    def hp():
        Q, f0 = 0.5003270373238773, 38.13547087602444
        K = np.tan(np.pi * f0 / sr); a0 = 1 + K / Q + K * K
        return [1, -2, 1], [1, 2 * (K * K - 1) / a0, (1 - K / Q + K * K) / a0]
    for b, a in (shelf(), hp()):
        x = lfilter(b, a, x)
    return x


def loudness(x, sr=SR):
    """Momentary loudness (LUFS): the loudest 400 ms of the K-weighted sound. For a short sound this is how loud it
    feels, so a long, low, buzzy release counts as louder than a short click of the same peak (owner, Dec 6: Shadow too loud)."""
    y = kweight(np.asarray(x, dtype=np.float64), sr)
    w = int(sr * 0.4); y = np.concatenate([y, np.zeros(w)])
    e = max(np.mean(y[i:i + w] ** 2) for i in range(0, len(y) - w, int(sr * 0.05)))
    return -0.691 + 10 * np.log10(e + 1e-12)


def measure(x):
    x = np.asarray(x, dtype=np.float64)
    rms = np.sqrt(np.mean(x[: int(SR * 0.25)] ** 2)) + 1e-12
    env = np.abs(x)
    peak = env.max() + 1e-12
    above = np.nonzero(env > peak * 0.01)[0]
    length = (above[-1] / SR) if len(above) else 0
    spec = np.abs(np.fft.rfft(x)) ** 2
    f = np.fft.rfftfreq(len(x), 1 / SR)
    tot = spec.sum() + 1e-12
    bands = [spec[f < 300].sum(), spec[(f >= 300) & (f < 1000)].sum(), spec[(f >= 1000) & (f < 3000)].sum(), spec[f >= 3000].sum()]
    w = int(SR * 0.05)  # loudest 50 ms: fair for sounds that swell in (a backwards swell is quiet at the start)
    pk = max(np.sqrt(np.mean(x[i:i + w] ** 2)) for i in range(0, max(1, len(x) - w), w // 2)) + 1e-12
    return {"lu": loudness(x), "db": 20 * np.log10(rms), "pk": 20 * np.log10(pk), "centre": float((spec * f).sum() / tot), "bands": [b / tot for b in bands], "len": length}


def main():
    names = sys.argv[1:]
    with sync_playwright() as p:
        br = p.chromium.launch(executable_path="/usr/bin/google-chrome" if os.path.exists("/usr/bin/google-chrome") else None,
                               args=["--autoplay-policy=no-user-gesture-required"])
        pg = br.new_page()
        pg.route("http://local/", lambda r: r.fulfill(body=PAGE, content_type="text/html"))
        pg.route("http://local/js/**", lambda r: r.fulfill(path=os.path.join(ROOT, r.request.url.split("http://local/")[1].split("?")[0])))
        pg.goto("http://local/")
        if not names:
            names = pg.evaluate("Object.keys(SOUNDS)")
        allnames = pg.evaluate("Object.keys(SOUNDS)")
        data = pg.evaluate(JS, allnames)
        br.close()
    m = {n: measure(data[n]) for n in allnames}
    print(f"{'sound':14} {'LUFS':>6} {'dB':>6} {'peak':>6} {'centre':>7}  <300  .3-1k  1-3k  >3k   len  closest")
    for n in names:
        a = m[n]
        near = min((o for o in allnames if o != n), key=lambda o: np.abs(np.array(m[o]["bands"]) - a["bands"]).sum() + abs(np.log(m[o]["centre"] / a["centre"])))
        d = np.abs(np.array(m[near]["bands"]) - a["bands"]).sum()
        b = a["bands"]
        print(f"{n:14} {a['lu']:6.1f} {a['db']:6.1f} {a['pk']:6.1f} {a['centre']:7.0f}  {b[0]:.2f}  {b[1]:.2f}  {b[2]:.2f}  {b[3]:.2f}  {a['len']:.2f}  {near} (diff {d:.2f})")


if __name__ == "__main__":
    main()
