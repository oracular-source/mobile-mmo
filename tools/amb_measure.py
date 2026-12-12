# Measures the ambience (js/data/ambience.js) without listening: renders it offline in headless Chrome.
# Usage: python3 tools/amb_measure.py [area ...]   (no names = every area)
# Prints: every spot sound alone (LUFS, spectral centre, energy share <300 / 300-1k / 1-3k / >3k Hz, length), then per
# area and take a 40 s render: the bed alone (median loudness, LUFS) and the whole mix (median and loudest 400 ms, and
# how many spot sounds fire per minute). Spots alone start 0.3 s in: at 0 s a sharp attack measured 2-13 dB too quiet. Targets in js/data/ambience.js.
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sound_measure import measure, kweight, SR
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE = """<!DOCTYPE html><html><body><script>var settings={sound:true,sfxVol:100},player={x:0,y:0};</script>
<script src="js/data/sounds.js"></script><script src="js/audio.js"></script>
<script src="js/data/ambience.js"></script>%s<script src="js/ambience.js"></script></body></html>"""
# AMB_PARTS=/abs/a.js,/abs/b.js: extra files loaded after js/data/ambience.js (drafts that add to AMB_BEDS/AMB_SOUNDS/AMBIENCE)
PARTS = [x for x in os.environ.get("AMB_PARTS", "").split(",") if x]
PAGE = PAGE % "".join('<script src="part/%d.js"></script>' % i for i in range(len(PARTS)))
JS_SPOTS = """async ()=>{const out={};for(const n in AMB_SOUNDS){const R=AMB_SOUNDS[n];const ctx=new OfflineAudioContext(1,44100*2.8,44100);
 const b=sfxBuild(ctx);sfxBuildSound(ctx,b.nb,b.rv,b.m,R,0.3,1,SFX_BASE*AMB_LEVEL*(R.vol||1),0);const buf=await ctx.startRendering();
 out[n]=Array.from(buf.getChannelData(0))}return out}"""
JS_AREA = """async ([area,take,T,bedOnly])=>{const ctx=new OfflineAudioContext(1,44100*T,44100);
 if(bedOnly){const A=AMBIENCE[area],b=sfxBuild(ctx);if(!A.bed)return [];const bed=ambBedBuild(ctx,b.nb,AMB_BEDS[A.bed],b.m,0,SFX_BASE*AMB_LEVEL*AMB_TAKES[take].bed*(A.bedVol||1));ambBedDrift(bed,0,T)}
 else ambRender(ctx,area,take,T);
 const n=ambPlan(AMBIENCE[area],take,0,60,{}).length;const buf=await ctx.startRendering();return [n,Array.from(buf.getChannelData(0).filter((x,i)=>i%2==0))]}"""


def moments(x, sr):
    y = kweight(np.asarray(x, dtype=np.float64), sr); w = int(sr * 0.4)
    e = np.array([np.mean(y[i:i + w] ** 2) for i in range(int(sr * 2.5), len(y) - w, int(sr * 0.1))])  # skip the 2 s fade-in
    return -0.691 + 10 * np.log10(e + 1e-12)


def main():
    areas = sys.argv[1:]
    with sync_playwright() as p:
        br = p.chromium.launch(executable_path="/usr/bin/google-chrome" if os.path.exists("/usr/bin/google-chrome") else None)
        pg = br.new_page()
        pg.route("http://local/", lambda r: r.fulfill(body=PAGE, content_type="text/html"))
        pg.route("http://local/js/**", lambda r: r.fulfill(path=os.path.join(ROOT, r.request.url.split("http://local/")[1].split("?")[0])))
        for i, f in enumerate(PARTS): pg.route("http://local/part/%d.js" % i, (lambda f: lambda r: r.fulfill(path=f))(f))
        pg.goto("http://local/")
        if not areas: areas = pg.evaluate("Object.keys(AMBIENCE)")
        used = set(pg.evaluate("[].concat(...%s.map(a=>AMBIENCE[a].spots.map(s=>s.s)))" % list(areas)))
        spots = pg.evaluate(JS_SPOTS)
        print(f"{'spot sound':16} {'LUFS':>6} {'centre':>7}  <300  .3-1k  1-3k  >3k   len")
        for n in sorted(spots):
            if n not in used: continue
            a = measure(spots[n]); b = a['bands']
            print(f"{n:16} {a['lu']:6.1f} {a['centre']:7.0f}  {b[0]:.2f}  {b[1]:.2f}  {b[2]:.2f}  {b[3]:.2f}  {a['len']:.2f}")
        print(f"\n{'area':14} take  bed(median LUFS)  mix(median / loudest)  spots/min")
        for ar in areas:
            for tk in 'abc':
                bed = pg.evaluate(JS_AREA, [ar, tk, 20, True])
                bl = f"{np.median(moments(bed[1], SR // 2)):6.1f}" if bed else "   -  "
                n, mix = pg.evaluate(JS_AREA, [ar, tk, 40, False])
                m = moments(mix, SR // 2)
                print(f"{ar:14}  {tk}    {bl}            {np.median(m):6.1f} / {m.max():6.1f}       {n}")
        br.close()


if __name__ == "__main__":
    main()
