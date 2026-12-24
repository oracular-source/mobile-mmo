"""KING2 look pilot helpers: grids -> pictures, the scale board, GIFs. Pictures only (never touches the game)."""
import json, os
from PIL import Image, ImageDraw

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
BG = (42, 42, 48)


def hexrgb(h): return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def grid_img(rows, pal):
    w = max(len(r) for r in rows); im = Image.new('RGBA', (w, len(rows)), (0, 0, 0, 0)); p = im.load()
    for y, r in enumerate(rows):
        for x, c in enumerate(r):
            if c not in '. ': p[x, y] = hexrgb(pal[c]) + (255,)
    return im


def warrior():
    s = open(os.path.join(ROOT, 'js/data/player_dirs.js')).read(); d = json.JSONDecoder().raw_decode(s[s.index('const PLAYER_DIRS=') + 18:])[0]
    t = open(os.path.join(ROOT, 'js/data/sprites.js')).read(); i = t.index('warrior:{', t.index('const PLAYER15='))
    pal = json.JSONDecoder().raw_decode(t[i + 8:])[0]['c']
    return grid_img(d['warrior']['s']['s'], pal)


def shadow(im, cx, gy, rx=9):
    d = ImageDraw.Draw(im); d.ellipse((cx - rx, gy - 2, cx + rx, gy + 2), fill=(24, 24, 30, 255))


def board(frames, path, ground_row, labels=None, k=6, pad=6):
    """frames: unscaled RGBA pictures whose feet sit on ground_row (same for all). Adds a Warrior at the end for scale."""
    bb = [f.getbbox() for f in frames]; x0 = min(b[0] for b in bb); y0 = min(b[1] for b in bb); x1 = max(b[2] for b in bb)
    frames = [f.crop((x0 - 1, y0 - 1, x1 + 1, f.height)) for f in frames]; ground_row -= y0 - 1
    pl = warrior(); H = max(f.height for f in frames) + pad * 2 + 8
    W = sum(f.width + pad for f in frames) + pl.width + pad * 2
    im = Image.new('RGBA', (W, H), BG + (255,)); x = pad; gy = pad + 8 + ground_row
    for f in frames:
        shadow(im, x + f.width // 2, gy, 10); im.alpha_composite(f, (x, pad + 8)); x += f.width + pad
    shadow(im, x + 7, gy, 6); im.alpha_composite(pl, (x, gy - pl.height + 1))
    im = im.resize((W * k, H * k), Image.NEAREST)
    if labels:
        d = ImageDraw.Draw(im); x = pad
        for f, l in zip(frames, labels): d.text((x * k, 4), l, fill=(200, 200, 210, 255)); x += f.width + pad
        d.text((x * k, 4), 'player 15x18', fill=(200, 200, 210, 255))
    im.save(path)


def gif(path, frames, ms=150, k=5, bg=BG):
    out = []
    for f in frames:
        b = Image.new('RGBA', f.size, bg + (255,)); b.alpha_composite(f); out.append(b.convert('RGB').resize((f.width * k, f.height * k), Image.NEAREST))
    strip = Image.new('RGB', (out[0].width, out[0].height * len(out)))
    for i, o in enumerate(out): strip.paste(o, (0, i * o.height))
    P = strip.quantize(255, dither=Image.Dither.NONE)
    q = [o.quantize(palette=P, dither=Image.Dither.NONE) for o in out]
    q[0].save(path, save_all=True, append_images=q[1:], duration=ms, loop=0, disposal=1)
