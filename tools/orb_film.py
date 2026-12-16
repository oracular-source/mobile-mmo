"""ORB1 (Art 2, Dec 15): films the Seeing Stone in the live game. python3 tools/orb_film.py looks | live
looks = the big orb beside the wizard in Town 1 glancing each way (one look set by hand so it fits the clip; the game picks its own,
5 to 14 s apart). live = the quest line at rest, then pulsing. True speed, the game's own pixels, 255 colours, no dithering."""
import base64, io, os, sys
from PIL import Image
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); VER = '0.618'; FPS = 20
OUT = lambda n: ROOT + '/docs/media/clips/v%s-orb-%s.gif' % (VER, n)
def save(ims, name, keys):
    w, h = ims[0].size; pal = Image.new('RGB', (w, h * len(keys)))
    for i, k in enumerate(keys): pal.paste(ims[k], (0, h * i))
    pal = pal.quantize(255, dither=0); q = [im.quantize(palette=pal, dither=0) for im in ims]
    q[0].save(OUT(name), save_all=True, append_images=q[1:], duration=1000 // FPS, loop=0); print(OUT(name), os.path.getsize(OUT(name)) // 1024, 'KB')
with sync_playwright() as p:
    b = p.chromium.launch(); errs = []
    g = b.new_page(viewport={'width': 390, 'height': 844}, device_scale_factor=3); g.on('pageerror', lambda e: errs.append(str(e)))
    g.goto('file://' + ROOT + '/index.html?debug&film&level=6'); g.wait_for_timeout(1200)
    try: g.click('text=Play', timeout=2000)
    except Exception: pass
    g.wait_for_timeout(700)
    g.evaluate("""()=>{simState.busy=true;__game.enterZone(%s);__game.mobs.forEach(m=>m.dead=true);tut.s='done';tut.on=0;wiz.orb=1;wiz.seen=1;wiz.ten=2;
      quest.seen=1;quest.s=3;quest.b=0;quest.sIn=quest.bIn=0;window.STEP=d=>{time+=d;update(d);render()}}""" % ("'town'" if 'looks' in sys.argv else "'cross'"))
    if 'looks' in sys.argv:
        g.evaluate("()=>{player.x=19.5*16;player.y=9.5*16;for(let i=0;i<200;i++)STEP(.05);orbPlan={t0:time,gap:1.6,side:-1,a:1.0,b:1.1}}"); ims = []
        for i in range(8 * FPS):
            g.evaluate("i=>{if(i===100)orbPlan={t0:time,gap:99,side:1,a:1,b:1};STEP(%f)}" % (1 / FPS), i) # nothing more till the loop
            d = g.evaluate("""()=>{const w=62,h=52,c=document.createElement('canvas');c.width=w*S;c.height=h*S; // straight off the game's canvas
              const x=Math.round((15.5*16-camX)*S),y=Math.round((4*16-8-camY)*S);c.getContext('2d').drawImage(cv,x,y,w*S,h*S,0,0,w*S,h*S);return c.toDataURL()}""")
            ims.append(Image.open(io.BytesIO(base64.b64decode(d.split(',')[1]))).convert('RGB'))
        ims = [m.resize((m.width * 2, m.height * 2), 0) for m in ims]; save(ims, 'looks', [0, 40, 66]); ks = [0, 40, 66]
    else:
        ims = []
        for i in range(6 * FPS):
            g.evaluate("""([i,d])=>{if(i===40)quest.s=questCur().side.n;STEP(d);$('qline').firstChild.getAnimations().forEach(a=>{a.pause();a.currentTime=(i-40)*d*1000})}""", [i, 1 / FPS])
            r = g.evaluate("()=>{const f=$('pframe').getBoundingClientRect();return [f.left,f.top]}")
            ims.append(Image.open(io.BytesIO(g.screenshot(clip={'x': max(0, r[0] - 6), 'y': max(0, r[1] - 6), 'width': 240, 'height': 120}))).convert('RGB'))
        ks = [0, 45, 49]; save(ims, 'live', ks)
    for n, k in enumerate(ks): ims[k].save('/tmp/orb/%s%d.png' % (sys.argv[1], n))
    print('errors', errs[:3]); b.close()
