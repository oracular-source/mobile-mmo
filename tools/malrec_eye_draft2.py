# Draft 2 (Art 2, Nov 30): owner picked Take A (pale eyeball) and asked to open the hood so the eye is SHOWN, not
# hidden: "screaming at you, what the hell is that?". Doesn't touch the game. Opens the hood's dark face hole
# (pulls its back edge in, raises the top, widens the gold bottom rim; outline and size unchanged) and puts a big
# staring eye in it with a dark red rim so it pops off the black. A1: 6x4 eye, hood opened a bit; A2: 7x5 eye,
# hood opened more. Slow blink + glances kept. Run: python3 tools/malrec_eye_draft2.py
#   ->  docs/media/clips/v0.317-malrec-eye-draft2.gif
import os
from PIL import Image, ImageDraw
import malrec_eye_draft as d1  # same frames, ground, panel layout and timeline as draft 1

OUT = os.path.join(d1.ROOT, 'docs/media/clips/v0.317-malrec-eye-draft2.gif')
d1.PAL.update({'W': '#fff6e4', '2': '#e4dcc4', '1': '#c2b89c', '3': '#8a7e6c', '4': '#b02a28',
               '5': '#dc3a1c', '6': '#ffb84a', 'o': '#7a1a10', '7': '#6a1e22', '0': '#2a0a0c'})

# Hood rows from 4 above the eye row to 2 below, columns 0..17 (the rest of the row, staff and lantern, is kept).
HOODS = {
 'A1': ["......kLBBBBk.....", ".....kLBBBhhyk....", ".....kLBhhhhhyk...", "....kLBhhhhhhhyk..",
        "....kLBhhhhhhhhyk.", "...kkLBhhhhhhhhyk.", "..kLLkBByyyyyyyBkk"],
 'A2': ["......kLBhhyk.....", ".....kLhhhhhyk....", ".....kLhhhhhhyk...", "....kLhhhhhhhhyk..",
        "....kLhhhhhhhhhyk.", "...kkLhhhhhhhhhyk.", "..kLLkByyyyyyyyBkk"],
}
# Eye: ball (W highlight, 2/1 ball, 3 shade, 4 vein) + a cat iris stamp (5 iris, 6 hot iris, o iris edge, k slit)
# that slides for glances; eye cells only land on the hood's dark ('h'), so the hood edge clips it.
EYES = {
 'A1': {'at': (8, -2), 'ball': ["_2W22_", "122221", "412223", "_3143_"],
        'iris': ["5k5", "6k6", "6k6", "oko"], 'ix': {'c': 2, 'l': 1, 'r': 3}},
 'A2': {'at': (7, -3), 'ball': ["_12W21_", "1222224", "4222221", "1322231", "_33133_"],
        'iris': ["o5o", "5k5", "6k6", "5k5", "oko"], 'ix': {'c': 2, 'l': 1, 'r': 3}},
}

def build(frame, v, s):
    rows = [list(r) for r in frame]
    ey = next(y for y, r in enumerate(rows[:14]) if r[10] in 'eE')
    for i, line in enumerate(HOODS[v]):
        rows[ey - 4 + i][:18] = list(line)
    e = EYES[v]
    ball = [list(r) for r in e['ball']]
    h, w = len(ball), len(ball[0])
    ix = e['ix'].get(s, e['ix']['c'])
    for y, line in enumerate(e['iris']):
        for x, c in enumerate(line):
            if 0 <= ix + x < w and ball[y][ix + x] != '_': ball[y][ix + x] = c
    if ball[1][ix] != '_': ball[1][ix] = 'W'  # catchlight on the iris: it looks alive and wet
    if s in ('half', 'shut'):  # lids come down: half leaves the middle two rows open, shut is all lid
        for y in range(h):
            for x in range(w):
                if ball[y][x] == '_': continue
                if s == 'shut': ball[y][x] = '0' if y == h // 2 else '7'
                elif y not in (h // 2 - 1, h // 2): ball[y][x] = '7'
    x0, y0 = e['at'][0], ey + e['at'][1]
    placed = set()
    for y in range(h):
        for x in range(w):
            c = ball[y][x]
            Y, X = y0 + y, x0 + x
            if c != '_' and rows[Y][X] == 'h':
                rows[Y][X] = c; placed.add((Y, X))
    for Y, X in placed:  # dark red rim around the eye, in the hood's dark only: makes it pop off the black
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if rows[Y + dy][X + dx] == 'h': rows[Y + dy][X + dx] = 'r'
    return rows

LABELS = ["Today: two ember eyes", "A1: 6x4 eye, hood open", "A2: 7x5 eye, hood wider"]

def main():
    frames = []
    for i in range(round(d1.LOOP * d1.FPS)):
        t = i / d1.FPS
        f, s = d1.idle_frame(t), d1.eye_state(t)
        panels = [d1.panel(f), d1.panel(build(f, 'A1', s)), d1.panel(build(f, 'A2', s))]
        W, H = d1.PW * d1.SCALE, d1.PH * d1.SCALE
        im = Image.new('RGB', (W * 3 + 8, H + 34), d1.hexc('#0b0a0f'))
        dr = ImageDraw.Draw(im)
        for j, p in enumerate(panels):
            im.paste(p, (j * (W + 4), 34))
            dr.text((j * (W + 4) + 10, 7), LABELS[j], fill=d1.hexc('#e8dcc0'), font=d1.FONT)
        frames.append(im.quantize(colors=255, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE))
    frames[0].save(OUT, save_all=True, append_images=frames[1:], duration=1000 // d1.FPS, loop=0)
    print(OUT, os.path.getsize(OUT) // 1024, 'KB')
    for v, s in (('A1', 'c'), ('A2', 'c'), ('A2', 'half')):  # text check of the head
        print(v, s); print('\n'.join(''.join(r[:18]) for r in build(d1.BODY['idle'][0], v, s)[4:12]))

if __name__ == '__main__':
    main()
