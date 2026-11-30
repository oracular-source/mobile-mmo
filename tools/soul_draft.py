"""Death souls: look draft (Art lane, owner card Nov 29). Looks only, no game code.
Dying leaves your soul floating where you fell; touch it to get the lost XP back. Other players see recent souls faintly.
Three takes, each drawn pixel by pixel at real game size (never drawn big and shrunk):
  A  wisp   a teardrop of pale light, round glowing bulb low, a thin tail that flickers above it
  B  echo   a tiny see-through hooded figure of you, its lower half trailing off into a wisp
  C  flame  a cold blue soul-flame with small motes drifting up off it
Each clip plays: your soul (idle bob, soft light on the ground) -> how another player sees it (dim, see-through, slower,
no ground light) -> the pickup (it stretches, rushes into you, a tiny flash, motes rise off you).
Ground and player are a real crop from the crossroads, read from the game at native pixels (one game pixel each).
Run from the repo root: python3 tools/soul_draft.py [A B C]   (needs Playwright + Chrome for the first run; the ground crop is
cached in /tmp/soul/ground_crossroads.json). Clips land in docs/media/clips/v0.253-soul-<take>.gif, enlarged x6 nearest-pixel,
255 colours, no dithering, true timing."""
import asyncio, json, os, sys
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = '/tmp/soul/ground_crossroads.json'
SCALE = 6
VER = 'v0.252'

# ---------- the ground and the player, read from the live game (crossroads, druid standing, no mobs, ?film) ----------
GRAB = '''()=>{const G=__game,P=G.player;simState.busy=true;G.mobs.forEach(m=>m.dead=true);G.mobs.length=0;
 P.x=Math.round(P.x);P.y=Math.round(P.y);P.tx=null;P.dir=1;floats.length=0;
 for(let i=0;i<20;i++){time+=1/30;update(1/30)}G.mobs.length=0;render();
 const c=document.querySelector('canvas'),g=c.getContext('2d'),d=g.getImageData(0,0,c.width,c.height).data;
 const W=72,H=44,x0=Math.round(P.x)-26,y0=Math.round(P.y)-30,out=[];
 for(let y=0;y<H;y++)for(let x=0;x<W;x++){const sx=Math.floor(((x0+x)-camX)*S+S/2),sy=Math.floor(((y0+y)-camY)*S+S/2),i=(sy*c.width+sx)*4;out.push([d[i],d[i+1],d[i+2]])}
 return {W,H,px:out,px0:26,py0:30}}'''
def ground():
    if not os.path.exists(CACHE):
        from playwright.async_api import async_playwright
        async def go():
            async with async_playwright() as p:
                b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
                pg = await b.new_page(viewport={'width': 390, 'height': 844}, device_scale_factor=2)
                await pg.goto('file://' + ROOT + '/index.html?debug&film')
                await pg.evaluate("()=>{localStorage['ashfen-class']=JSON.stringify('druid')}")
                await pg.goto('file://' + ROOT + '/index.html?debug&film&level=9&area=crossroads'); await pg.wait_for_timeout(1500)
                try: await pg.click('text=Play', timeout=1500)
                except Exception: pass
                await pg.wait_for_timeout(1500); r = await pg.evaluate(GRAB); await b.close(); return r
        os.makedirs(os.path.dirname(CACHE), exist_ok=True); json.dump(asyncio.run(go()), open(CACHE, 'w'))
    r = json.load(open(CACHE))
    im = Image.new('RGB', (r['W'], r['H'])); im.putdata([tuple(p) for p in r['px']]); return im, r['px0'], r['py0']

# ---------- soul colours (new, pale blue-white; ties to the light blue of player names #9fd8ff) ----------
SOUL = {'d': (52, 86, 140), 'b': (110, 160, 222), 'l': (176, 216, 255), 'w': (240, 250, 255)}
def tint(cols, rgb):
    """Class colour option: keep the white core, tint the rest toward the class colour."""
    out = {}
    for k, c in cols.items():
        t = {'d': .75, 'b': .6, 'l': .35, 'w': 0}[k]
        out[k] = tuple(round(c[i] * (1 - t) + rgb[i] * t) for i in range(3))
    return out

def grid(s):
    rows = [r for r in s.strip('\n').split('\n')]
    return {(x, y): ch for y, r in enumerate(rows) for x, ch in enumerate(r) if ch != '.'}, len(rows[0]), len(rows)

# ---------- Take A: teardrop wisp (bulb low, tail flickers; 4 tail frames) ----------
A_BODY = '''
..dbd..
.dblbd.
.blwlb.
.lwwwl.
.blwlb.
..dbd..'''
A_TAILS = ['''
...d...
...b...
..db...
..bl...''', '''
....d..
...db..
...b...
..bl...''', '''
...d...
...b...
...bd..
...lb..''', '''
..d....
..bd...
...b...
...lb..''']
def take_a(f):
    t = grid(A_TAILS[f % 4])[0]; b = grid(A_BODY)[0]
    px = dict(t); px.update({(x, y + 4): c for (x, y), c in b.items()})
    return px, 7, 10

# ---------- Take B: a tiny hooded echo of you, trailing off into a wisp (eyes are dark hollows) ----------
B_FR = ['''
..dbd..
.dblbd.
.bkwkb.
.blwlb.
dblwlbd
bllwllb
.blwlb.
..blb..
..db...
...d...''', '''
..dbd..
.dblbd.
.bkwkb.
.blwlb.
dblwlbd
bllwllb
.blwlb.
..blb..
...bd..
...d...''', '''
..dbd..
.dblbd.
.bkwkb.
.blwlb.
dblwlbd
bllwllb
.blwlb.
..blb..
...bd..
....d..''', '''
..dbd..
.dblbd.
.bkwkb.
.blwlb.
dblwlbd
bllwllb
.blwlb.
..blb..
..db...
..d....''']
def take_b(f):
    px, w, h = grid(B_FR[f % 4]); return px, w, h

# ---------- Take C: soul-flame, three tongues licking up, motes drift off it ----------
C_FR = ['''
...d...
..db.d.
..bl.b.
.dbldb.
.blwlbd
dlwwwlb
blwwwlb
.lwwwl.
.dblbd.''', '''
....d..
.d.db..
.b.lb..
.dbldb.
dblwlb.
blwwwld
blwwwlb
.lwwwl.
.dblbd.''', '''
..d....
..bd.d.
..lb.b.
.dbldb.
.blwlbd
dlwwwlb
blwwwlb
.lwwwl.
.dblbd.''', '''
...d...
.d.bd..
.b.lb..
.dbldb.
dblwlb.
blwwwld
blwwwlb
.lwwwl.
.dblbd.''']
def take_c(f):
    px, w, h = grid(C_FR[f % 4]); return px, w, h

TAKES = {'A': ('wisp', take_a, 'Teardrop wisp'), 'B': ('echo', take_b, 'Echo of you'), 'C': ('flame', take_c, 'Soul-flame')}
K = (11, 10, 15)

# ---------- drawing helpers (all at native game pixels) ----------
def add_light(im, cx, cy, k):
    """Soft pool of pale-blue light on the ground: three stepped rings (stepped, not smooth: pixel style, few colours)."""
    p = im.load()
    for y in range(cy - 3, cy + 3):
        for x in range(cx - 7, cx + 8):
            if not (0 <= x < im.width and 0 <= y < im.height): continue
            d = ((x - cx) / 6.5) ** 2 + ((y - cy + .5) / 2.6) ** 2
            ring = 3 if d < .15 else 2 if d < .45 else 1 if d < 1 else 0
            if ring:
                a = ring * k
                r, g, b = p[x, y]; p[x, y] = (min(255, r + int(3 * a)), min(255, g + int(9 * a)), min(255, b + int(18 * a)))

def blit(im, px, cols, ox, oy, alpha=1.0):
    p = im.load()
    for (x, y), ch in px.items():
        X, Y = ox + x, oy + y
        if not (0 <= X < im.width and 0 <= Y < im.height): continue
        c = K if ch == 'k' else cols[ch]
        if alpha < 1:
            o = p[X, Y]; c = tuple(round(o[i] * (1 - alpha) + c[i] * alpha) for i in range(3))
        p[X, Y] = c

def dot(im, x, y, c, alpha=1.0):
    if 0 <= x < im.width and 0 <= y < im.height:
        o = im.getpixel((x, y)); im.putpixel((x, y), tuple(round(o[i] * (1 - alpha) + c[i] * alpha) for i in range(3)))

BOB = [0, 0, 0, -1, -1, -1, -2, -2, -2, -2, -1, -1, -1, 0, 0, 0]   # 1-px steps, one cycle = 16 frames
def mote_set(t, cx, top, n=3, seed=0):
    """Motes drifting up off the soul (take C, and the pickup): each rises ~8 px over its life and fades."""
    out = []
    for i in range(n):
        life = 14; ph = (t + i * life // n + seed * 5) % life
        x = cx + [-3, 2, 0, -1, 3][(i + seed + (t + i * life // n) // life) % 5]
        out.append((x + (1 if ph > 8 and i % 2 else 0), top - ph // 2, max(0, 1 - ph / life)))
    return out

def frames_for(key, cols, caption_font):
    name, fn, title = TAKES[key]
    g0, px0, py0 = ground()
    SX, SY = 50, 30                      # where the soul hovers: x of its middle, ground line under it
    HOVER = 3                            # gap between the soul's bottom and the ground
    out = []
    def frame(soul=None, alpha=1.0, light=1.0, motes=(), extra=None, cap=''):
        im = g0.copy()
        if soul:
            px, w, h, x, y = soul
            if light: add_light(im, x + w // 2, SY, light)
            if extra: extra(im)
            blit(im, px, cols, x, y, alpha)
        elif extra: extra(im)
        for (mx, my, a) in motes: dot(im, mx, my, cols['l'] if a > .5 else cols['b'], a * (alpha if soul else 1))
        big = im.resize((im.width * SCALE, im.height * SCALE), Image.NEAREST)
        canvas = Image.new('RGB', (big.width, big.height + 30), (22, 20, 27)); canvas.paste(big, (0, 0))
        d = ImageDraw.Draw(canvas); d.fontmode = '1'
        d.text((10, big.height + 6), f'{key} {title}: {cap}', fill=(232, 226, 214), font=caption_font)
        return canvas
    # 1) your soul: idle bob, 32 frames x 100 ms = 3.2 s
    for t in range(32):
        px, w, h = fn(t // 2)
        y = SY - HOVER - h + BOB[t % 16]
        light = 1.0 if BOB[t % 16] > -2 else 0.85        # the pool dims a touch as it rises
        mo = mote_set(t, SX, y + 2, 3, 0) if key == 'C' else ()
        out.append((frame((px, w, h, SX - w // 2, y), 1.0, light, mo, cap='your soul (where you fell)'), 100))
    # 2) what other players see: 40% see-through, slower bob (1.5x), slower flicker, no light on the ground
    for t in range(36):
        px, w, h = fn(t // 3)
        y = SY - HOVER - h + BOB[(t * 2 // 3) % 16]
        mo = mote_set(t // 2, SX, y + 2, 2, 1) if key == 'C' else ()
        out.append((frame((px, w, h, SX - w // 2, y), 0.4, 0, mo, cap="another player's soul (faint)"), 100))
    # 3) pickup: you touch it. Full again, a short wind-up stretch, rushes into your chest, tiny flash, motes rise off you.
    for t in range(8):                                    # a beat at full, so the change from faint reads
        px, w, h = fn(t // 2); y = SY - HOVER - h + BOB[t % 16]
        out.append((frame((px, w, h, SX - w // 2, y), 1.0, 1.0, cap='pickup: touch it'), 100))
    px, w, h = fn(0); y0 = SY - HOVER - h
    out.append((frame((px, w, h, SX - w // 2 + 1, y0 + 1), 1.0, 1.0, cap='pickup: touch it'), 120))   # leans away (anticipation)
    chest = (px0, py0 - 10)                               # the player's chest
    path = [0.2, 0.5, 0.8, 1.0]                           # rushes in fast (ease-in), 4 x 40 ms
    for i, k in enumerate(path):
        x = round((SX - w // 2) + (chest[0] - w // 2 - (SX - w // 2)) * k); y = round(y0 + (chest[1] - h // 2 - y0) * k)
        trail = []
        for j, kk in enumerate(path[:i][-2:]):          # two faint copies behind it
            tx = round((SX - w // 2) + (chest[0] - w // 2 - (SX - w // 2)) * kk); ty = round(y0 + (chest[1] - h // 2 - y0) * kk)
            trail.append((tx, ty, .25 + .15 * j))
        def ex(im, trail=trail):
            for tx, ty, a in trail: blit(im, px, cols, tx, ty, a)
        a = 1.0 if k < 1 else 0.6
        out.append((frame((px, w, h, x, y), a, 1 - k * 0.8, extra=ex, cap='pickup: touch it'), 40))
    # tiny flash on the chest: a plus, then a dot ring; then motes drift up off you and fade
    cx, cy = chest
    def flash1(im):
        for dx, dy in [(0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)]: dot(im, cx + dx, cy + dy, cols['w'], 1)
        for dx, dy in [(2, 0), (-2, 0), (0, 2), (0, -2)]: dot(im, cx + dx, cy + dy, cols['l'], .8)
    def flash2(im):
        dot(im, cx, cy, cols['l'], .9)
        for dx, dy in [(3, 0), (-3, 0), (0, 3), (0, -3), (2, 2), (-2, 2), (2, -2), (-2, -2)]: dot(im, cx + dx, cy + dy, cols['b'], .7)
    out.append((frame(extra=flash1, cap='pickup: XP back'), 60))
    out.append((frame(extra=flash2, cap='pickup: XP back'), 60))
    MX = [(-4, 0), (4, 2), (-1, 1), (2, -1), (-3, 3)]
    for t in range(12):                                   # 5 motes rise ~10 px over 1 s and fade
        mo = [(cx + dx + (t // 6) * (1 if dx > 0 else -1), cy - 2 - dy - t, max(0, 1 - t / 12)) for dx, dy in MX if t >= abs(dy) // 2]
        out.append((frame(motes=mo, cap='pickup: XP back'), 90))
    out.append((frame(cap='pickup: XP back'), 900))
    return out

def save_gif(frames, path):
    # One shared 255-colour palette for the whole clip, built from all frames, no dithering, so colours never flicker.
    W, H = frames[0][0].size
    strip = Image.new('RGB', (W, H * len(frames)))
    for i, (f, _) in enumerate(frames): strip.paste(f, (0, H * i))
    pal = strip.quantize(colors=255, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    q = [f.quantize(palette=pal, dither=Image.Dither.NONE) for f, _ in frames]
    q[0].save(path, save_all=True, append_images=q[1:], duration=[d for _, d in frames], loop=0, optimize=False, disposal=1)

if __name__ == '__main__':
    keys = [a for a in sys.argv[1:] if a in TAKES] or list(TAKES)
    font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 15)
    for k in keys:
        cols = SOUL
        fr = frames_for(k, cols, font)
        p = os.path.join(ROOT, 'docs/media/clips', f'{VER}-soul-{TAKES[k][0]}.gif'); save_gif(fr, p)
        print(p, len(fr), 'frames', sum(d for _, d in fr) / 1000, 's')
