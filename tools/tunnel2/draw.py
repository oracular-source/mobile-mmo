"""TUN1 / PROP1 (Art 2, Dec 23): the rat tunnel's pictures at true size: the mudslide you climb down, the wrecked cart, dug-out
earth mounds, Gnawbone's bone heap, roots, puddles and bedded stones. Run from the repo root:
  python3 tools/tunnel2/draw.py   -> js/data/tunnel2.js and /tmp/tunnel2-sheet.png (6x)
0,0 = the thing's tile (top-left). No black outlines: each edge is the darkest shade of its own material. Light top left,
except the mudslide, which is lit from the hole above it."""
import math, os, random, sys
from PIL import Image, ImageDraw
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(ROOT, 'tools'))
import picdata
hx = lambda h: tuple(int(h[i:i+2], 16) for i in (1, 3, 5))
E = [hx(c) for c in ('#17110c', '#231a12', '#30251a', '#403121', '#53402b', '#6a5438', '#84704f')]   # earth, dark to light
W = [hx(c) for c in ('#20150e', '#33231a', '#4b3425', '#654a33', '#806145', '#9c7d5b')]              # old wood
I = [hx(c) for c in ('#1c1e24', '#363a42', '#5b606a', '#858b94')]                                    # iron
B = [hx(c) for c in ('#29241d', '#4a4336', '#756b56', '#a0957b', '#c4b99c', '#ddd4ba')]              # bone
S = [hx(c) for c in ('#2b2418', '#4d412b', '#6f6041', '#8f7f58', '#aa9a70')]                         # sackcloth
K = [hx(c) for c in ('#1f1e20', '#34332f', '#4b4a44', '#66645b', '#7e7b6e')]                         # stone
Q = [hx(c) for c in ('#0f181c', '#17262d', '#20343c', '#35505a', '#6f8c92')]                         # still water
def h(x, y, s):
    n = (int(x) * 374761393 + int(y) * 668265263 + s * 1442695041) & 0xffffffff; n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff
    return ((n ^ (n >> 16)) & 0xffffffff) / 4294967296
def noise(x, y, p, s):
    u, v = x / p, y / p; i, j = math.floor(u), math.floor(v); f, g = u - i, v - j; f, g = f*f*(3-2*f), g*g*(3-2*g)
    return (h(i, j, s)*(1-f) + h(i+1, j, s)*f)*(1-g) + (h(i, j+1, s)*(1-f) + h(i+1, j+1, s)*f)*g
class P(dict):
    def px(s, x, y, c): s[(int(round(x)), int(round(y)))] = c + (255,) if len(c) == 3 else c
    def rows(s, x, y, rs, pal):
        for j, r in enumerate(rs):
            for i, k in enumerate(r):
                if k in pal: s.px(x+i, y+j, pal[k])
    def poly(s, pts, fn):
        xs = [p[0] for p in pts]; ys = [p[1] for p in pts]; ox, oy = min(xs)-1, min(ys)-1
        im = Image.new('L', (int(max(xs)-ox+3), int(max(ys)-oy+3))); ImageDraw.Draw(im).polygon([(x-ox, y-oy) for x, y in pts], fill=1)
        for y in range(im.height):
            for x in range(im.width):
                if im.getpixel((x, y)):
                    c = fn(x+ox, y+oy) if callable(fn) else fn
                    if c: s.px(x+ox, y+oy, c)
    def line(s, x0, y0, x1, y1, c, w=1):
        n = int(max(abs(x1-x0), abs(y1-y0), 1))
        for i in range(n+1):
            for k in range(w): s.px(x0+(x1-x0)*i/n, y0+(y1-y0)*i/n+k, c[min(k, len(c)-1)] if isinstance(c, list) else c)
def under(p, q):  # put q behind p
    for k, v in q.items(): p.setdefault(k, v)
def shade(p, y, x0, x1, a=95, hgt=3):  # a soft ground shadow behind everything
    cx, rx = (x0+x1)/2, (x1-x0)/2
    for yy in range(-hgt, hgt+1):
        for x in range(int(x0), int(x1)+1):
            if ((x-cx)/rx)**2 + (yy/hgt)**2 <= 1: p.setdefault((x, y+yy), (8, 6, 8, a))

# ---------- the mudslide under the sinkhole: a slumped bank of wet earth, broken into shelves you climb by; tiles 7-8, rows 1-2 ----------
def ramp():
    p = P(); cx = 16
    for y in range(-14, 46):
        t = (y+14)/60
        half = 13 + t*5 + (max(0, y-26)/18)**1.6*13 + (noise(y, 3, 6, 1)-.5)*4
        for x in range(-22, 56):
            d = x + .5 - cx + (noise(3, y, 9, 2)-.5)*3
            if abs(d) > half + (noise(x, y, 3, 4)-.5)*3: continue
            if y > 30 and noise(x, y, 4, 5) < (y-30)/17: continue                   # the toe breaks up into clods
            if y < -4:                                                               # the hole: dusk sky, brightest in the middle
                arch = -14 + (d/half)**2*9 + noise(x, 1, 3, 9)*2.5
                if y < arch: continue
                k = (y+14)/10 - abs(d)/half*.5 + (noise(x, y, 5, 8)-.5)*.25
                p.px(x, y, hx('#93a19f') if k > .45 else hx('#74827f') if k > .1 else hx('#53605e')); continue
            v = y + (d/half)**2*5 + (noise(x, y, 10, 6)-.5)*7                        # shelves sag at the sides, wander, never level
            z = 7.0; n = math.floor(v/z); f = v - n*z; brk = noise(x+n*31, n*7, 7, 7)
            lit = 1.0 - t*.75
            tone = 3 + (noise(x, y, 6, 10) > .6) - (noise(x, y, 6, 10) < .3)
            if f < 1.2 and brk > .3: tone += 1 + (lit > .6)
            elif f > z-1.6 and brk > .25: tone -= 2
            if abs(d) > half-2.2: tone -= 1
            if lit > .7 and tone >= 3 and h(x, y, 11) < .5: tone += 1
            p.px(x, y, E[max(1, min(6, tone))])
    # turf and roots hanging over the lip, dark against the sky
    for x in range(2, 31):
        d = abs(x-cx)/14; top = -14 + d*d*9
        if h(x, 1, 20) < .75:
            for k in range(int(1 + h(x, 2, 20)*3.4)): p.px(x, top+k, hx('#27311f') if k else hx('#3c4a2b'))
    for x0, y0, dx, ln, sd in ((8, -9, .25, 17, 1), (25, -8, -.3, 21, 2), (12, -11, .1, 8, 3)):
        x = x0
        for k in range(ln):
            x += dx + (h(k, sd, 21)-.5)*1.1; p.px(x, y0+k, W[3] if k < ln*.6 else W[2]); p.px(x+1, y0+k, W[1])
    for x, y, r in ((5, 14, 0), (24, 25, 1), (10, 34, 2), (27, 37, 0)): stone(p, x, y, r)
    return p

# ---------- stones bedded in the earth: angular, one flat lit face ----------
STONES = [["  tt ", " tmmb", "tmmbb", " bbd "], [" ttt  ", "tmmmbb", "mmmbbd", " bbdd "], [" t ", "tmb", " bd"], ["  tttt ", " tmmmmb", "tmmmbbb", "mmmbbbd", " bbbdd "]]
def stone(p, x, y, r):
    p.rows(x, y+1, [''.join('d' if c != ' ' else ' ' for c in q) for q in STONES[r]], {'d': E[0]})
    p.rows(x, y, STONES[r], {'t': K[4], 'm': K[3], 'b': K[2], 'd': K[1]})

# ---------- a mound of earth kicked out of a burrow: a slumped heap with a sharp crest and clods rolled off it ----------
def mound(sd):
    p = P(); rnd = random.Random(sd); top = {}; pk = 7 + (sd % 3)*1.5
    for x in range(0, 16):
        t = (x+.5-pk)/(pk+.5 if x < pk else 16.5-pk); top[x] = 13 - (1-abs(t)**1.35)*8.5 + (noise(x, sd, 3, 30)-.5)*2.6
    for x in range(0, 16):
        for y in range(round(top[x]), 15 - (x in (0, 15)) - (x in (0, 1, 14, 15))):
            side = (x-pk)*.32 + (y-top[x])*.28 + (noise(x+sd*9, y, 3.2, 31)-.5)*3.2
            tone = 5 if side < -.9 else 4 if side < .7 else 3 if side < 2.6 else 2
            if y >= 13: tone = min(tone, 2)
            if y - top[x] < 1 and x < pk+1: tone = min(5, tone+1)
            p.px(x, y, E[tone])
    for _ in range(4):
        x, y = rnd.choice((1, 3, 12, 14, 9)), rnd.choice((13, 14, 15)); p.px(x, y, E[4]); p.px(x+1, y, E[2])
    if sd == 3: p.line(10, 11, 13, 11, B[3]); p.px(13, 10, B[4]); p.px(14, 12, B[2])
    if sd == 2: p.line(4, 9, 6, 12, W[3]); p.px(3, 8, W[4])
    shade(p, 14, -1, 17, 80, 2); return p

# ---------- PROP1: the cart that came down with the road ----------
def wheel(p, cx, cy, rx, ry, gone=(), gap=None, dark=0):
    for k in range(6):
        if k in gone: continue
        a = k*math.pi/3+.35; p.line(cx, cy, cx+math.cos(a)*(rx-1), cy+math.sin(a)*(ry-1), W[3-dark] if math.sin(a) < .3 else W[2])
    n = 64
    for i in range(n):
        a = i/n*6.2832
        if gap and gap[0] < a < gap[1]: continue
        x, y = cx+math.cos(a)*rx, cy+math.sin(a)*ry; up = math.sin(a+.7) < 0
        p.px(x, y, W[4-dark] if up else W[2]); xi, yi = cx+math.cos(a)*(rx-1), cy+math.sin(a)*(ry-1); p.px(xi, yi, W[2] if up else W[1])
    p.px(cx, cy, I[3]); p.px(cx+1, cy, I[1]); p.px(cx, cy+1, I[1])
def cart():
    """Tipped on its nose: the low end (right) dug into the earth it came down with, the near wheel still on and hanging clear
    of the ground, the other one flat beside it, a board gone from the side, one sack rolled out and split."""
    p = P(); sl = .30
    # the far side board, snapped off short, then the dark bed between the two sides
    def far(x, y): k = y-(x*sl-12); return W[4] if k < 1 else W[1] if 3 <= k < 4 else W[2]
    p.poly([(4, -11), (9, -9), (13, -8), (15, -5), (18, -6), (22, -4), (24, -1), (33, 1), (33, 8), (1, -3)], far)
    p.poly([(1, -4), (33, 5), (33, 9), (0, 0)], lambda x, y: W[0])
    # a little earth slid down the bed to the low end
    for x in range(19, 34):
        top = x*sl - 2.5 - (1-abs((x-28)/9.5)**1.7)*4 + (noise(x, 1, 3, 40)-.5)*1.4
        for y in range(round(top), round(x*sl+2)): p.px(x, y, E[4 if y-top < 1.1 else 3])
    # the near side: three long boards with dark joints, light along each top edge, a length of the middle one gone
    def near(x, y):
        k = y-(x*sl-1.6); r = int(k//3.4); f = k-r*3.4
        if r == 1 and 18+(y % 2) < x < 25+(y % 2): return W[0]
        if f > 2.5: return W[1]
        return W[5 if r == 0 and x < 22 else 4] if f < 1 else W[3 if r < 2 else 2]
    p.poly([(-1, -2), (33, 8.2), (32, 18), (-1, 8)], near)
    p.rows(-2, -3, ["oo", "ox", "ox", "ix", "ox", "ox", "ox", "ox", "ix", "ox", "xx"], dict(o=W[4], x=W[1], i=I[3]))  # the end post
    p.rows(27, 5, ["oo", "ox", "ix", "ox", "ox", "ox"], dict(o=W[4], x=W[1], i=I[3]))
    # the near wheel, low on the high end, dark gaps between its spokes so it reads as a wheel
    for y in range(4, 19):
        for x in range(2, 17):
            if (x-9)**2+(y-11)**2 < 27: p.px(x, y, W[0])
    wheel(p, 9, 11, 5.6, 5.6, gone=(4,), gap=(.55, 1.0))
    # one shaft still on, snapped, sticking up out of the earth at the nose
    p.line(31, 11, 40, 2, [W[4], W[1]], 2); p.px(41, 0, W[5]); p.px(40, 1, W[5]); p.px(41, 2, W[4])
    # the low end buried
    for x in range(23, 41):
        t = (x-33)/(10.5 if x < 33 else 8); top = 16 - (1-abs(t)**1.5)*5 + (noise(x, 5, 3, 43)-.5)*2
        for y in range(round(top), 17 - (x < 25 or x > 38)):
            k = (y-top)*.5 + (x-28)*.10 + (noise(x, y, 3, 44)-.5)*2.2; p.px(x, y, E[5 if k < .2 else 4 if k < 1.5 else 3 if k < 3 else 2])
    stone(p, 34, 12, 1); stone(p, 24, 14, 2)
    shade(p, 15, -3, 42, 90, 4); return p
def lost():  # its other wheel, flat on the ground a step away (walked over, like the sack)
    q = P(); wheel(q, -7, 13, 6.6, 3.4, gone=(2,)); shade(q, 14, -14, 1, 80, 3); return q
def sack():  # rolled out in front, split, its grain run out (its own thing: it lies flat, you walk over it)
    p = P(); p.rows(0, 0, ["  ttt  ", " ttmmmk", "tmmmmbk", "mmmmbbd", " bbbbd "], dict(t=S[4], m=S[3], b=S[2], d=S[1], k=S[1]))
    for x, y, c in ((6, 4, 4), (7, 4, 3), (8, 3, 4), (8, 4, 4), (9, 4, 3), (9, 5, 4), (7, 5, 3), (11, 4, 3), (10, 5, 2), (5, 5, 2), (12, 5, 2)): p.px(x, y, S[c])
    shade(p, 4, -1, 11, 80, 2); return p

# ---------- Gnawbone's heap: long bones laid across each other round a low hump, skulls and a rib cage on it ----------
def bone(p, x, y, a, ln, t):
    c, s = math.cos(a), math.sin(a)*.72; ex, ey = x+c*ln, y+s*ln
    p.line(x, y+1, ex, ey+1, B[max(0, t-3)]); p.line(x, y, ex, ey, B[t])
    for X, Y in ((x, y), (ex, ey)):
        p.px(X, Y, B[min(5, t+1)]); p.px(X-s*1.4, Y+c, B[t]); p.px(X, Y+1, B[max(1, t-2)])
SK = [" ttt ", "ttmmm", "tommo", "mmdmb", " bmb "]
def skull(p, x, y, dim=0):
    p.rows(x, y+1, [r.translate(str.maketrans('tmbo', 'dddd')) for r in SK], {'d': B[0]})
    p.rows(x, y, SK, dict(t=B[5-dim], m=B[4-dim], b=B[2], o=B[0], d=B[1]))
def heap():
    """Few, big, clear bones over a dark hump, so it reads as a heap and not as gravel: a crown skull, two more at the foot, a
    rib cage lying open, long bones sticking out of the sides."""
    p = P(); hump = lambda x: 26 - max(0, 1-((x-16)/15.5)**2)**.75*17 + (noise(x, 2, 4, 50)-.5)*2
    for x in range(1, 31):
        bot = round(25+math.sqrt(max(0, 1-((x-16)/15.5)**2))*2.5)
        for y in range(round(hump(x)), bot):
            k = (x-13)*.05+(y-hump(x))*.07+(noise(x, y, 4, 51)-.5)*.9; p.px(x, y, B[2] if k < -.12 else B[1] if k < .75 else B[0])
    for x, y, a, ln, t in ((3, 17, .5, 9, 3), (8, 11, 2.5, 6, 4), (19, 9, .6, 8, 4), (24, 13, 1.0, 7, 3), (6, 14, -.3, 9, 4), (15, 14, .25, 9, 4),
        (11, 18, -.45, 8, 3), (20, 18, -.5, 9, 3), (1, 22, .15, 8, 3), (25, 21, .35, 7, 2), (12, 23, .1, 9, 3), (9, 9, -.8, 5, 3), (27, 17, -.3, 5, 2)): bone(p, x, y, a, ln, t)
    for i in range(4):                                                                                              # the rib cage
        X = 17+i*3; p.rows(X, 14, [" x", "xd", "xd", "xd", " x"] if i < 3 else [" x", "xd", "xd", " x"], dict(x=B[4-(i > 1)], d=B[0]))
    p.line(17, 13, 27, 14, B[4]); p.line(17, 14, 27, 15, B[1]) if False else None
    skull(p, 13, 6); skull(p, 6, 17); skull(p, 22, 21, 1)
    p.rows(0, 23, [" iii ", "ijjii", "kkkkk", " h h "], dict(i=I[2], j=I[3], k=I[1], h=I[0]))                        # a dented helmet
    p.rows(13, 21, [" ttm  ", "tmmbbd", "mmbbd ", " bdd  "], dict(t=S[3], m=S[2], b=S[1], d=S[0]))                 # a rag of sacking
    shade(p, 26, -1, 33, 90, 4); return p

# ---------- roots crawling out of a wall's foot onto the floor (0,0 = where it leaves the wall) ----------
def root(sd, ln, lean):
    p = P(); rnd = random.Random(sd)
    def go(x, y, dx, dy, n, w, lv):
        for k in range(n):
            t = k/n; dx += rnd.uniform(-.22, .22); dx = max(-1, min(1, dx)); x += dx; y += dy*(.45+.55*abs(1-abs(dx)))
            thick = w*(1-t) > .9
            p.px(x, y, W[4] if t < .45 and lv == 0 else W[3]); p.px(x+1 if thick else x, y+1, W[1]) if (thick or t < .7) else None
            if thick: p.px(x+1, y, W[2])
            if lv < 2 and k in (n//3, 2*n//3): go(x, y, dx+rnd.choice((-.8, .8)), dy*.8, int(n*.42), w*.5, lv+1)
    go(0, -8, lean, .9, ln, 2, 0); return p
# ---------- a still puddle: near-black water, a wet rim, one thin line of light ----------
def puddle(sd, rx, ry):
    p = P()
    f = lambda x, y: (x/rx)**2+(y/ry)**2 + (noise(x+40, y*1.6+40, 5, 60+sd)-.5)*1.0
    for y in range(-ry-4, ry+5):
        for x in range(-rx-6, rx+7):
            v = f(x, y)
            if v < 1:
                up = f(x, y-1) >= 1; c = Q[0] if up else Q[2] if v > .62 else Q[1]
                if f(x, y+1) >= 1: c = Q[3]
                p.px(x, y, c)
            elif v < 1.42+h(x, y, 61)*.2: p.px(x, y, E[1] if v < 1.3 else (0x2a, 0x20, 0x16))
    for i in range(int(rx*.7)): p.px(-rx*.45+i, -ry*.25, Q[4] if i < rx*.4 else Q[3])
    p.px(rx*.35, ry*.35, Q[3]); return p

PICS = {'ramp': ramp(), 'cart': cart(), 'lost': lost(), 'sack': sack(), 'heap': heap(), 'mound0': mound(1), 'mound1': mound(2), 'mound2': mound(3),
  'root0': root(3, 20, .3), 'root1': root(8, 24, -.4), 'root2': root(14, 15, .1), 'root3': root(21, 28, .5), 'root4': root(33, 13, -.3),
  'puddle0': puddle(1, 9, 4), 'puddle1': puddle(2, 6, 3), 'puddle2': puddle(3, 12, 5), 'puddle3': puddle(4, 4, 2)}
for i in range(4): PICS['stone%d' % i] = P(); stone(PICS['stone%d' % i], 0, 0, i)
if __name__ == '__main__':
    enc = {k: picdata.encode(v) for k, v in PICS.items()}
    txt = picdata.js('TUNNEL2', enc, 'The rat tunnel love pass pictures (TUN1, PROP1), written by tools/tunnel2/draw.py. Do not edit by hand.')
    open(os.path.join(ROOT, 'js/data/tunnel2.js'), 'w').write(txt if isinstance(txt, str) else '\n'.join(txt))
    Z = 6; sh = Image.new('RGB', (250, 130), hx('#372c20')); x = y = 2; rh = 0
    for k, e in PICS.items():
        xs = [a for a, _ in e]; ys = [b for _, b in e]; w, hh = max(xs)-min(xs)+1, max(ys)-min(ys)+1
        if x+w > 248: x = 2; y += rh+3; rh = 0
        for (a, b), c in e.items():
            X, Y = x+a-min(xs), y+b-min(ys)
            if Y < 130: g = sh.getpixel((X, Y)); al = c[3]/255; sh.putpixel((X, Y), tuple(int(g[i]*(1-al)+c[i]*al) for i in range(3)))
        x += w+3; rh = max(rh, hh)
    sh.resize((sh.width*Z, sh.height*Z), 0).save('/tmp/tunnel2-sheet.png')
