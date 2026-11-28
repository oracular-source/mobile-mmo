"""App icon drafts: the Necromancer in his best Zone 1 gear (Drowned Prior's Cowl / Cowl of Quiet Graves, Malrec's Vesper Robe,
Malrec's Censer-staff), drawn from the real game pictures on a small pixel canvas, then enlarged by whole numbers only."""
from PIL import Image
import math, os
D = os.path.dirname(os.path.abspath(__file__))
S = lambda f: Image.open(f'{D}/src/{f}').convert('RGBA')
PRIOR, PRIORC, QG, QGC, SKEL = S('p_prior_main0.png'), S('p_prior_cast1.png'), S('p_qg_main0.png'), S('p_qg_cast1.png'), S('p_mob_skel.png')

def hexc(h, a=255): h = h.lstrip('#'); return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)

def radial(n, cx, cy, bands):
    """Stepped pixel glow: bands = [(radius, colour), ...] from outside in; hard steps, no smoothing."""
    im = Image.new('RGBA', (n, n), hexc(bands[0][1]))
    px = im.load()
    for y in range(n):
        for x in range(n):
            d = math.hypot(x + .5 - cx, y + .5 - cy)
            for r, c in bands:
                if d <= r: px[x, y] = hexc(c)
    return im

def glow(im, cx, cy, rings):
    """Soft light: blend rings of colour over what's there (stepped)."""
    px = im.load(); n = im.width
    for y in range(n):
        for x in range(im.height if im.height < n else n):
            pass
    for y in range(im.height):
        for x in range(im.width):
            d = math.hypot(x + .5 - cx, y + .5 - cy)
            for r, c, a in rings:
                if d <= r:
                    o = px[x, y]; k = a / 255; t = hexc(c)
                    px[x, y] = tuple(int(o[i] * (1 - k) + t[i] * k) for i in range(3)) + (255,)
    return im

def shade(spr, k, keep=()):
    """Darken a sprite toward black, keeping bright pixels in keep (eyes, embers) as they are."""
    out = spr.copy(); px = out.load()
    for y in range(out.height):
        for x in range(out.width):
            p = px[x, y]
            if p[3] == 0: continue
            if any(abs(p[0]-c[0]) + abs(p[1]-c[1]) + abs(p[2]-c[2]) < 40 for c in keep): continue
            px[x, y] = (int(p[0]*k), int(p[1]*k), int(p[2]*k), p[3])
    return out

def recolor(spr, frm, to):
    out = spr.copy(); px = out.load()
    for y in range(out.height):
        for x in range(out.width):
            p = px[x, y]
            if p[3] and p[0] > 150 and p[1] < 90 and p[2] < 90: px[x, y] = to   # red eyes -> necro purple
    return out

def ember_tip(spr):
    """Where the staff's orange head is (brightest orange pixels), for the glow centre."""
    px = spr.load(); pts = [(x, y) for y in range(spr.height) for x in range(spr.width) if px[x, y][3] and px[x, y][0] > 200 and 90 < px[x, y][1] < 200 and px[x, y][2] < 90]
    pts = [p for p in pts if p[1] < 8] or pts
    return (sum(p[0] for p in pts) / len(pts) + .5, sum(p[1] for p in pts) / len(pts) + .5)

PURPLE = [(40, '#0b0a12'), (15, '#14101f'), (11.5, '#1d1530'), (8.5, '#271c42')]
GREEN = [(40, '#090d0d'), (15, '#0e1617'), (11.5, '#142224'), (8.5, '#1b2f31')]

def place(bg, spr, x, y, scale=1):
    s = spr.resize((spr.width * scale, spr.height * scale), Image.NEAREST); bg.alpha_composite(s, (x, y)); return bg

def opt_full(spr, bands, name):
    n = 32; bg = radial(n, 16, 15, bands); x, y = (n - spr.width) // 2, n - spr.height - 4
    tx, ty = ember_tip(spr); glow(bg, x + tx, y + ty, [(4.5, '#ff8a2a', 30), (2.8, '#ffb45a', 45)])
    place(bg, spr, x, y)
    # ground shadow under his feet
    px = bg.load()
    for dx in range(-5, 5):
        X, Y = 16 + dx, y + spr.height
        if 0 <= Y < n: o = px[X, Y]; px[X, Y] = tuple(int(c * .55) for c in o[:3]) + (255,)
    return bg

def opt_bust(spr, bands):
    """Close-up: head, shoulders and the staff head fill the frame (16x16 canvas -> x32)."""
    n = 16; bg = radial(n, 8, 7, [(r / 2, c) for r, c in bands])
    tx, ty = ember_tip(spr); x, y = 8 - int(spr.width / 2) - 1, -1
    glow(bg, x + tx, y + ty, [(3, '#ff8a2a', 34), (1.8, '#ffb45a', 50)])
    place(bg, spr, x, y)
    return bg

def opt_pair():
    n = 32; bg = radial(n, 16, 15, PURPLE); nec = PRIORC; sk = recolor(SKEL, None, hexc('#b48cff'))
    tx, ty = ember_tip(nec); nx, ny = 3, n - nec.height - 4
    glow(bg, nx + tx, ny + ty, [(4.5, '#ff8a2a', 30), (2.8, '#ffb45a', 45)])
    glow(bg, 22, 16, [(6, '#b48cff', 22)])   # grave-light round the raised skeleton
    place(bg, sk, n - sk.width - 2, n - sk.height - 4); place(bg, nec, nx, ny)
    return bg

def opt_floor(spr):
    """Standing on crypt flagstones, lit by his own ember from above."""
    n = 32; bg = Image.new('RGBA', (n, n), hexc('#0c0b11')); px = bg.load()
    for y in range(n):
        for x in range(n):
            tile = ((x // 8) + (y // 6)) % 2; edge = x % 8 == 0 or y % 6 == 0
            px[x, y] = hexc('#1a1822' if edge else ('#2a2733' if tile else '#25222e'))
    x, y = (n - spr.width) // 2, n - spr.height - 5; tx, ty = ember_tip(spr)
    # light falls off from the ember: darken by distance, warm near it
    for Y in range(n):
        for X in range(n):
            d = math.hypot(X - (x + tx), Y - (y + ty)); k = 1 if d < 9 else .7 if d < 13 else .45 if d < 17 else .28
            o = px[X, Y]; px[X, Y] = (int(o[0] * k), int(o[1] * k), int(o[2] * k), 255)
    glow(bg, x + tx, y + ty, [(9, '#ff8a2a', 20), (5, '#ffb45a', 30)])
    for dx in range(-5, 5):
        o = px[16 + dx, y + spr.height]; px[16 + dx, y + spr.height] = tuple(int(c * .5) for c in o[:3]) + (255,)
    place(bg, spr, x, y)
    return bg

def opt_shadow(spr):
    """Only the eyes, the glowing hand and the ember really show; the rest sinks into the dark."""
    n = 32; bg = radial(n, 16, 15, [(40, '#050508'), (12, '#0a0a10'), (8, '#100e18')])
    keep = [(170, 140, 255), (200, 170, 255), (255, 140, 40), (255, 190, 90), (255, 160, 60)]
    dark = shade(spr, .38, keep)
    x, y = (n - spr.width) // 2, n - spr.height - 4; tx, ty = ember_tip(spr)
    glow(bg, x + tx, y + ty, [(5, '#ff7a1a', 30), (3, '#ffb45a', 50)])
    place(bg, dark, x, y)
    return bg

OPTS = {
 'A': ('Prior’s Cowl, casting', lambda: opt_full(PRIORC, GREEN, 'A')),
 'B': ('Close-up, Prior’s Cowl', lambda: opt_bust(PRIORC, GREEN)),
 'C': ('Cowl of Quiet Graves, casting', lambda: opt_full(QGC, PURPLE, 'C')),
 'D': ('Close-up, Quiet Graves', lambda: opt_bust(QGC, PURPLE)),
 'E': ('With his skeleton', opt_pair),
 'F': ('Crypt floor, lit by the ember', lambda: opt_floor(PRIORC)),
 'G': ('In the dark: eyes and ember', lambda: opt_shadow(QGC)),
}

def export(img, out, size):
    k = size // img.width
    big = img.resize((img.width * k, img.height * k), Image.NEAREST)
    if big.width == size: return big.save(out)
    # 180: whole-number zoom, then pad with the corner colour so nothing is blurred
    c = Image.new('RGBA', (size, size), img.getpixel((0, 0))); c.alpha_composite(big, ((size - big.width) // 2, (size - big.height) // 2)); c.save(out)

if __name__ == '__main__':
    os.makedirs(f'{D}/out', exist_ok=True)
    for k, (title, fn) in OPTS.items():
        im = fn().convert('RGB').convert('RGBA')
        for s in (512, 192, 180): export(im, f'{D}/out/{k}-{s}.png', s)
        print(k, title)
