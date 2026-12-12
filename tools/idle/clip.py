"""Card 3 (Art 2): shared clip maker for the idle-motion drafts. A clip shows today's still picture (left) next to the new
idle loop (right) on plain bright ground, enlarged by a whole number with nearest-pixel resizing, true timings.
  from clip import load_today, save_clip
  frames = list of letter grids (all the same size as today's), pal = {letter: '#rrggbb'}, ms = per-frame hold in ms."""
import json, os
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
GROUND, SHADOW = (122, 138, 92), (92, 106, 68)


def load_today(key):
    t = json.load(open(os.path.join(HERE, 'today.json')))[key]
    return t['rows'], t['pal']


def _hex(c):
    return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))


def _paint(im, grid, pal, ox, oy):
    for y, r in enumerate(grid):
        for x, ch in enumerate(r):
            if ch != '.' and ch != ' ':
                im.putpixel((ox + x, oy + y), _hex(pal[ch]))


def save_clip(name, frames, pal, ms, scale=4, today=None, today_pal=None, pad=6):
    """Writes docs/media/clips/<name>.gif. today: the still picture shown on the left (omit for a single loop)."""
    h = max(len(f) for f in frames); w = max(len(f[0]) for f in frames)
    cols = [today, None] if today else [None]
    W = (w + pad * 2) * len(cols); H = h + pad * 2
    out = []
    for f in frames:
        im = Image.new('RGB', (W, H), GROUND)
        for i, src in enumerate(cols):
            g = src if src else f; p = (today_pal or pal) if src else pal
            ox = i * (w + pad * 2) + pad + (w - len(g[0])) // 2; oy = pad + h - len(g)
            cx = ox + len(g[0]) // 2
            for dx in range(-len(g[0]) // 3, len(g[0]) // 3 + 1):  # flat oval shadow under the feet
                im.putpixel((cx + dx, min(H - 1, oy + len(g) - 1)), SHADOW)
            _paint(im, g, p, ox, oy)
        out.append(im.resize((W * scale, H * scale), Image.NEAREST))
    path = os.path.join(HERE, '..', '..', 'docs', 'media', 'clips', name + '.gif')
    q = [o.convert('P', palette=Image.ADAPTIVE, colors=255, dither=Image.NONE) for o in out]
    q[0].save(path, save_all=True, append_images=q[1:], duration=ms, loop=0, disposal=1, optimize=False)
    return path
