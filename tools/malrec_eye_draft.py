# Draft only (Art 2, Nov 30): Brother Malrec with ONE big eye in his hood instead of two ember eyes, so the
# finale's floating demon eye has somewhere to come from. Doesn't touch the game: reads his idle frames from
# js/data/malrec.js, paints a 5x3 eye over the old eyes + red glow, and writes one review GIF:
# today's Malrec | Take A (pale eyeball, like the finale eye) | Take B (ember eye glowing out of the dark),
# each with a slow blink and the pupil glancing. x6 nearest, full colour, true speed.
# Run: python3 tools/malrec_eye_draft.py  ->  docs/media/clips/v0.317-malrec-eye-draft.gif
import json, os, re
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'docs/media/clips/v0.317-malrec-eye-draft.gif')
SCALE, PW, PH, FPS = 6, 44, 40, 20

src = open(os.path.join(ROOT, 'js/data/malrec.js')).read()
BODY = json.loads(re.search(r'const MALREC_BODY=(\{.*?\});\n', src, re.S).group(1))
PAL = dict(BODY['pal'])
# Eye colours: A borrows the finale eye's ball / iris / vein / lid; B is the ember glow.
PAL.update({'1': '#b8ae90', '2': '#d8d0b4', '3': '#7e7262', '4': '#8a1e24', '5': '#dc3a1c', '6': '#ffc070',
            '7': '#4a1a1e', '8': '#ff8a3c', '9': '#ffd070'})
# Eye cells: 3 rows (eye row -1, eye row, +1) x 5 cols (x 10..14). '_' keeps the frame's own pixel.
# 1 ball, 2 ball highlight, 3 ball shade, 4 vein, 5 iris, 6 iris glow, k pupil slit, 7 lid, h hood dark.
TAKES = {
 'A': {'c': ['_252_', '16k61', '_453_'], 'l': ['_522_', '6k611', '_543_'], 'r': ['_225_', '116k6', '_435_'],
       'half': ['_777_', '16k61', '_777_'], 'shut': ['_hhh_', '77777', '_hhh_']},
 'B': {'c': ['_x9x_', '89k98', 'Hx8xH'], 'l': ['_9xx_', '9k988', 'Hx8xH'], 'r': ['_xx9_', '889k9', 'Hx8xH'],
       'half': ['_HHH_', '89k98', 'HHHHH'], 'shut': ['_hhh_', 'HxxxH', '_hhh_']},
}
# Eye timeline over 3 idle loops (seconds): stare, glance back, stare, blink, stare, glance forward, stare.
LOOP = sum(BODY['idle_t']) * 3
EVENTS = [(1.0, 'c'), (1.6, 'l'), (2.4, 'c'), (2.48, 'half'), (2.62, 'shut'), (2.70, 'half'),
          (3.4, 'c'), (3.9, 'r'), (99, 'c')]

def eye_state(t):
    for end, s in EVENTS:
        if t < end: return s

def idle_frame(t):
    t %= sum(BODY['idle_t'])
    for f, d in zip(BODY['idle'], BODY['idle_t']):
        if t < d: return f
        t -= d
    return BODY['idle'][-1]

def with_eye(frame, cells):
    rows = [list(r) for r in frame]
    ey = next(y for y, r in enumerate(rows[:14]) if r[10] in 'eE')  # the head bobs a row in the idle loop
    for dy, line in enumerate(cells):
        for dx, c in enumerate(line):
            if c != '_': rows[ey - 1 + dy][10 + dx] = c
    return rows

def hexc(h): return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))

def ground():
    # dark flagstones, warm lantern light in 4 flat bands from above-left (few colours, no smoothing)
    im = Image.new('RGB', (PW, PH))
    base, seam, warm = hexc('#2a2630'), hexc('#1a1720'), hexc('#ffb060')
    for y in range(PH):
        for x in range(PW):
            off = 4 if (y // 8) % 2 else 0
            c = seam if (y % 8 == 0 or (x + off) % 12 == 0) else base
            d = ((x - 14) ** 2 + (y - 10) ** 2) ** 0.5
            band = max(0, 4 - int(d / 9))
            k = 0.07 * band
            im.putpixel((x, y), tuple(int(c[i] + (warm[i] - c[i]) * k) for i in range(3)))
    return im

GROUND = ground()

def panel(rows):
    im = GROUND.copy()
    ox, oy = (PW - len(rows[0])) // 2 + 2, PH - len(rows) - 4
    dr = ImageDraw.Draw(im)
    dr.ellipse([ox + 4, oy + len(rows) - 2, ox + 19, oy + len(rows) + 1], fill=hexc('#121016'))
    for y, r in enumerate(rows):
        for x, c in enumerate(r):
            if c != '.': im.putpixel((ox + x, oy + y), hexc(PAL[c]))
    return im.resize((PW * SCALE, PH * SCALE), Image.NEAREST)

try: FONT = ImageFont.load_default(size=20)
except TypeError: FONT = ImageFont.load_default()
LABELS = ["Today: two ember eyes", "Take A: pale eyeball", "Take B: ember glow"]

def main():
    frames = []
    n = round(LOOP * FPS)
    for i in range(n):
        t = i / FPS
        f = idle_frame(t)
        s = eye_state(t)
        panels = [panel(f), panel(with_eye(f, TAKES['A'][s])), panel(with_eye(f, TAKES['B'][s]))]
        W, H = PW * SCALE, PH * SCALE
        im = Image.new('RGB', (W * 3 + 8, H + 34), hexc('#0b0a0f'))
        dr = ImageDraw.Draw(im)
        for j, p in enumerate(panels):
            im.paste(p, (j * (W + 4), 34))
            dr.text((j * (W + 4) + 10, 7), LABELS[j], fill=hexc('#e8dcc0'), font=FONT)
        frames.append(im.quantize(colors=255, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE))
    frames[0].save(OUT, save_all=True, append_images=frames[1:], duration=1000 // FPS, loop=0, optimize=False)
    print(OUT, len(frames), 'frames', os.path.getsize(OUT) // 1024, 'KB')

if __name__ == '__main__':
    main()
