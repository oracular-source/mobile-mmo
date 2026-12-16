"""ORB1 (Art 2, Dec 15): three takes of the Seeing Stone as real pixel art, filmed in place on the quest line.
Owner: the blue orb reads as "too refined" beside portraits made of 3 px pixels (it's a smooth web gradient).
How it's drawn: flat colours only (black outline, five blues, one hard white highlight top left, the darkest blue as a
crescent bottom right); no blur, no soft glow. The pulse is three drawn frames: rest, the blues step up one shade, then
up again with hard little rays. A = plain stone, 3 px pixels like a close portrait. B = 2 px pixels (like the wider
portraits) with an eye in the stone. C = 2 px pixels, plain stone held by an iron claw, the frames' own iron greys.
python3 tools/orb_draft.py sheet | film"""
import sys, os, json
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAL = {'k': '#0b0a0f', 'W': '#f0fffc', '1': '#9ceaf0', '2': '#58b4d4', '3': '#2f7cb0', '4': '#1f5288', '5': '#16325c',
       'I': '#a8a6b0', 'i': '#6a6a74', 'j': '#3c3c46', 'p': '#0b0a0f', 'e': '#c8eef0', 'r': '#9ceaf0'}
UP = {'5': '4', '4': '3', '3': '2', '2': '1', '1': 'W'}
TAKES = {
 'a': (3, [
  '...........',
  '...kkkkk...',
  '..k11223k..',
  '.k1WW2233k.',
  '.k1W22334k.',
  '.k2222334k.',
  '.k2233344k.',
  '.k3333445k.',
  '..k34455k..',
  '...kkkkk...',
  '...........']),
 'b': (2, ['...............',
  '.....kkkkk.....',
  '...kk22222kk...',
  '..k2WW222333k..',
  '..k2W4444433k..',
  '.k34eeWppee43k.',
  '.k4eeepppeee4k.',
  '.k34eepppee43k.',
  '.k33444444434k.',
  '.k33333333344k.',
  '..k333333444k..',
  '..k433344455k..',
  '...kk44455kk...',
  '.....kkkkk.....',
  '...............',
  '...............']),
 'c': (2, ['...............',
  '.....kkkkk.....',
  '...kk11222kk...',
  '..k1WW222233k..',
  '..k1W2222333k..',
  '.k12222223334k.',
  '.k22222233334k.',
  '.kI222333344jk.',
  '.kIk2233344kjk.',
  '.kiIk33445kijk.',
  '..kIik445kijk..',
  '...kiIkkkijk...',
  '....kIiiijk....',
  '...kIiiiiijk...',
  '...kkkkkkkkk...',
  '...............']),
}
def fix(rows):
    return [(r + '.' * 15)[:len(rows[0])] for r in rows]
def lift(rows, n, rays):
    """The pulse: every blue one (or two) shades up; rays = hard little light marks outside the outline."""
    out = []
    for r in rows:
        for _ in range(n): r = ''.join(UP.get(c, c) for c in r)
        out.append(list(r))
    if rays:
        H, W = len(out), len(out[0]); m = W // 2
        for x, y in ((m, 0), (0, H // 2), (W - 1, H // 2), (m, H - 1), (1, 1), (W - 2, 1), (1, H - 2), (W - 2, H - 2)):
            if out[y][x] == '.': out[y][x] = 'r'
    return [''.join(r) for r in out]
def frames(t):
    px, rows = TAKES[t]; rows = fix(rows)
    return px, [rows, lift(rows, 1, False), lift(rows, 1, True)]
def image(rows, s=1):
    from PIL import Image
    im = Image.new('RGBA', (len(rows[0]), len(rows)), (0, 0, 0, 0))
    for y, r in enumerate(rows):
        for x, c in enumerate(r):
            if c != '.': h = PAL[c]; im.putpixel((x, y), tuple(int(h[i:i + 2], 16) for i in (1, 3, 5)) + (255,))
    return im.resize((im.width * s, im.height * s), 0)
if __name__ == '__main__' and sys.argv[1:] == ['sheet']:
    from PIL import Image
    sh = Image.new('RGB', (3 * 260, 3 * 260), (38, 42, 36))
    for j, t in enumerate(TAKES):
        for i, f in enumerate(frames(t)[1]): im = image(f, 16); sh.paste(im, (i * 260 + 10, j * 260 + 10), im)
    sh.save('/tmp/orbs.png')
def film():
    """Each take (and today's) in place under the real frame: 2 s at rest, then the pulse while a quest waits to be turned in."""
    import base64, io, subprocess
    from PIL import Image
    from playwright.sync_api import sync_playwright
    uri = lambda im: 'data:image/png;base64,' + base64.b64encode((lambda b: (im.save(b, 'PNG'), b.getvalue())[1])(io.BytesIO())).decode()
    D = '/tmp/orbfilm'; os.makedirs(D, exist_ok=True); errs = []
    with sync_playwright() as p:
        b = p.chromium.launch()
        for t in ('today', 'a', 'b', 'c'):
            g = b.new_page(viewport={'width': 390, 'height': 844}, device_scale_factor=3); g.on('pageerror', lambda e: errs.append(str(e)))
            g.goto('file://' + ROOT + '/index.html?debug&film&level=6'); g.wait_for_timeout(1200)
            try: g.click('text=Play', timeout=2000)
            except Exception: pass
            g.wait_for_timeout(700)
            g.evaluate("""()=>{__game.enterZone('cross');simState.busy=true;__game.mobs.forEach(m=>m.dead=true);tut.s='done';tut.on=0;wiz.orb=1;wiz.seen=1;wiz.ten=2;
              quest.seen=1;quest.s=3;quest.b=0;quest.sIn=quest.bIn=0;window.STEP=()=>{time+=0.1;update(0.1);render()}}""")
            px = None
            if t != 'today':
                px, fr = frames(t); w, h = len(fr[0][0]) * px, len(fr[0]) * px
                g.evaluate("([u,w,h])=>{window.ORB=u;const s=document.createElement('style');s.textContent=`#qline{overflow:visible}#qline i{width:${w}px!important;height:${h}px!important;margin:-4px -4px -4px -3px;border:0!important;border-radius:0!important;box-shadow:none!important;animation:none!important;background-size:100% 100%!important;image-rendering:pixelated;filter:none!important}`;document.head.append(s)}", [[uri(image(f)) for f in fr], w, h])
            ims = []
            for i in range(56):
                g.evaluate("""([i,drawn])=>{const q=questCur();if(i===20)quest.s=q.side.n;STEP();const e=document.querySelector('#qline i');
                  if(drawn){const k=i<20?0:[0,0,1,2,2,2,1,0][(i-20)%9%8];e.style.background='url('+ORB[k]+')';e.style.backgroundSize='100% 100%'}
                  else e.getAnimations().forEach(a=>{a.pause();a.currentTime=(i-20)*100})}""", [i, t != 'today'])
                r = g.evaluate("()=>{const f=document.getElementById('pframe').getBoundingClientRect();return [f.left,f.top]}")
                ims.append(Image.open(io.BytesIO(g.screenshot(clip={'x': max(0, r[0] - 6), 'y': max(0, r[1] - 6), 'width': 240, 'height': 120}))).convert('RGB'))
            pal = Image.new('RGB', (720, 360 * 2)); pal.paste(ims[0], (0, 0)); pal.paste(ims[24], (0, 360)); pal = pal.quantize(255, dither=0)
            out = ROOT + '/docs/media/clips/v%s-orb-%s.gif' % (VER, t)
            q = [im.quantize(palette=pal, dither=0) for im in ims]; q[0].save(out, save_all=True, append_images=q[1:], duration=100, loop=0)
            ims[24].save(D + '/%s.png' % t); print(t, os.path.getsize(out) // 1024, 'KB'); g.close()
        b.close()
    print('errors', errs[:3])
VER = '0.612'
if __name__ == '__main__' and sys.argv[1:] == ['film']: film()
