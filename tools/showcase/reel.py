"""Cuts filmed scenes (tools/showcase/film.py <scene> clean -> /tmp/film) into the public showcase (owner, Nov 28).
  python3 tools/showcase/reel.py gifs    -> short loops in docs/media/clips/ (whole-number zoom, 255 colours, no dithering)
  python3 tools/showcase/reel.py video   -> vertical showcase video in docs/media/clips/ (720x1280, 30 fps, music)
Rules from docs/research/showcase.md: one idea per clip, 2-4 s loops framed tight on the action, no text in clips;
the video opens on action, not a logo, short lines of text (5-6 words), rising intensity, title at the end."""
import os, sys, subprocess, json, tempfile
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FILM = '/tmp/film'; OUT = os.path.join(ROOT, 'docs/media/clips'); VER = 'v0.187'
CX, CY = 390, 844   # canvas centre: the camera sits on the hero (or the scene's focus)

# scene: (first frame, last frame, crop width, height, dx, dy) in canvas pixels; dx/dy move the crop off the centre.
GIFS = {
 'town':       (0, 90, 780, 700, 0, -120, 1),   # 1x: the whole square with every townsperson
 'stairs':     (30, 165, 260, 360, 0, -175),
 'bowshot':    (0, 90, 260, 120, -40, -6),
 'bardrapier': (0, 96, 170, 120, -10, -6),
 'bite':       (0, 84, 170, 120, -20, -6),
 'skel':       (0, 60, 180, 140, 30, -10),
 'beetlebite': (0, 84, 140, 100, -20, -6),
 'cultdeath3': (0, 40, 140, 110, -40, -10),
 'palebite':   (0, 84, 200, 120, -20, -6),
 'howl':       (0, 120, 340, 200, -80, -20),
 'kingswing':  (0, 84, 200, 150, -20, -12),
 'gnawsqueal': (0, 105, 260, 170, -60, -10),
 'tollwave':   (15, 115, 360, 260, -120, -15),
}

def frames(scene, a, b):
    return [Image.open(f'{FILM}/{scene}{i:03d}.png').convert('RGB') for i in range(a, b)]

def crop(im, w, h, dx, dy):
    x, y = CX + dx - w // 2, CY + dy - h // 2
    return im.crop((x, y, x + w, y + h))

def gif(scene):
    a, b, w, h, dx, dy, k = (GIFS[scene] + (2,))[:7]   # k = whole-number zoom (2 unless the shot is wide)
    fr = [crop(f, w, h, dx, dy).resize((w * k, h * k), Image.NEAREST) for f in frames(scene, a, b)]
    w, h = w * k // 2, h * k // 2
    # one shared palette for the whole clip (no flicker), full 255 colours, no dithering
    strip = Image.new('RGB', (w * 2, h * 2 * min(len(fr), 8)))
    for i, f in enumerate(fr[::max(1, len(fr) // 8)][:8]): strip.paste(f, (0, i * h * 2))
    pal = strip.quantize(255, method=Image.MEDIANCUT, dither=Image.Dither.NONE)
    q = [f.quantize(palette=pal, dither=Image.Dither.NONE) for f in fr]
    path = f'{OUT}/{VER}-public-{scene}.gif'
    q[0].save(path, save_all=True, append_images=q[1:], duration=33, loop=0, disposal=1, optimize=False)
    print(path, f'{w*2}x{h*2}', len(fr), 'frames', os.path.getsize(path) // 1024, 'KB')

# ---------- video ----------
VW, VH = 720, 1280   # crop 360x640 of the canvas, shown at 2x
# (scene, first frame, last frame, dx, dy, caption). Order: cold open on a boss move, title over Town 1,
# then heroes -> monsters -> bosses (rising), the stairs as the payoff, end card.
SHOTS = [
 ('tollwave',   20, 110, -110, -15, ''),
 ('town',        0, 100,  -90, -40, 'TITLE'),
 ('bowshot',     0,  75,  -60,   0, 'Fourteen classes'),
 ('bardrapier', 20,  85,  -10,   0, ''),
 ('bite',        0,  60,  -20,   0, 'Every monster fights its own way'),
 ('skel',        0,  60,   30, -10, ''),
 ('cultdeath3',  0,  40,  -40, -10, ''),
 ('howl',       30, 120,  -70, -20, 'Bosses you learn to read'),
 ('kingswing',   0,  75,  -20, -12, ''),
 ('gnawsqueal',  0, 100,  -60, -10, ''),
 ('stairs',     15, 115,    0, -150, ''),
 ('END',         0,  90,    0,   0, ''),
]
WIDE = {'tollwave', 'town', 'howl', 'gnawsqueal', 'stairs'}
F_TITLE = '/usr/share/fonts/truetype/google-fonts/Lora-Variable.ttf'
BONE = (232, 224, 200)

def font(px, bold=True):
    f = ImageFont.truetype(F_TITLE, px)
    try: f.set_variation_by_name('Bold' if bold else 'Regular')
    except Exception: pass
    return f

def text(im, s, px, y, alpha, bold=True, col=BONE):
    """Centred line with a soft dark backing so it reads on any shot; alpha 0..1 for fades."""
    if alpha <= 0: return im
    lay = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay); f = font(px, bold)
    tw = d.textlength(s, font=f); x = (VW - tw) / 2
    for ox, oy in ((0, 3), (2, 2), (-2, 2), (0, -1)): d.text((x + ox, y + oy), s, font=f, fill=(0, 0, 0, int(200 * alpha)))
    d.text((x, y), s, font=f, fill=col + (int(255 * alpha),))
    return Image.alpha_composite(im.convert('RGBA'), lay).convert('RGB')

def shade(im, k):
    return Image.blend(im, Image.new('RGB', im.size, (8, 9, 14)), k)

def video():
    tmp = tempfile.mkdtemp(); n = 0; cuts = []; t = 0.0
    last = None
    for scene, a, b, dx, dy, cap in SHOTS:
        cuts.append(t)
        if scene == 'END':
            base = shade(last, 0.82)
            fr = [base] * (b - a)
        else:
            k = 2 if scene in WIDE else 3   # close shots at 3x so the action reads on a phone; wide shots at 2x
            cw, ch = VW // k, -(-VH // k)
            fr = [crop(f, cw, ch, dx, dy).resize((cw * k, ch * k), Image.NEAREST).crop((0, 0, VW, VH)) for f in frames(scene, a, b)]
        L = len(fr)
        for i, im in enumerate(fr):
            fade = min(1, i / 8, (L - 1 - i) / 8)   # quarter-second fade in and out for words
            if cap == 'TITLE':
                im = shade(im, 0.35)
                im = text(im, 'Ashfen Hollow', 64, 520, fade)
                im = text(im, 'A small MMO for phones', 30, 610, max(0, min(1, (i - 15) / 8, (L - 1 - i) / 8)), bold=False)
            elif scene == 'END':
                im = text(im, 'Ashfen Hollow', 64, 540, min(1, i / 12))
                im = text(im, 'In development', 28, 632, max(0, min(1, (i - 18) / 10)), bold=False, col=(180, 140, 255))
            elif cap:
                im = text(im, cap, 34, 1090, fade)
            im.save(f'{tmp}/{n:05d}.png'); n += 1
        last = fr[-1]; t += L / 30
    total = n / 30
    wav = f'{tmp}/music.wav'
    subprocess.run([sys.executable, os.path.join(ROOT, 'tools/teaser/music.py'),
                    json.dumps({'total': total, 'cuts': cuts[1:], 'fights': [[cuts[2], cuts[10]]]}), wav], check=True)
    path = f'{OUT}/{VER}-showcase-video.mp4'
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', '30', '-i', f'{tmp}/%05d.png', '-i', wav,
                    '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k',
                    '-shortest', '-movflags', '+faststart', path], check=True)
    print(path, f'{total:.1f} s', os.path.getsize(path) // 1024, 'KB')

if __name__ == '__main__':
    if sys.argv[1] == 'gifs':
        for s in (sys.argv[2:] or GIFS): gif(s)
    else:
        video()
