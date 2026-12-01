# Draft 3 (Art 2, Nov 30): owner on draft 2: "I liked the one that was white, not the glowing eye. One big eye
# that's white so it stands out." Keeps draft 2's A2 opened hood and 7x5 size, but the eye is a WHITE ball with
# thin red veins and a SMALL dark crimson iris (3x3, black slit, one ember pixel): lots of white staring at you,
# no orange glow. Dark red rim, blink and glances kept. Doesn't touch the game.
# Run: python3 tools/malrec_eye_draft3.py  ->  docs/media/clips/v0.317-malrec-eye-draft3.gif
import os
from PIL import Image, ImageDraw
import malrec_eye_draft as d1
D1PAL = dict(d1.PAL)  # draft 1's colours, before draft 2 overwrites some of its letters
import malrec_eye_draft2 as d2
d1.PAL.update({k: D1PAL[k] for k in '1234567'})  # Take A panel shows exactly as in draft 1
d1.PAL.update({'P': '#fff6e4', 'Q': '#e8e0cc', 'T': '#c2b89c', 'V': '#b02a28', 'I': '#8a1e24', 'J': '#5a1418',
               'Z': '#ff7a3c', 'M': '#6a1e22', 'N': '#2a0a0c'})
OUT = os.path.join(d1.ROOT, 'docs/media/clips/v0.317-malrec-eye-draft3.gif')
# P white, Q off-white, T shade (bottom), V vein; iris I crimson, J dark crimson, Z one ember pixel, k slit.
BALL = ["_QPPPQ_", "VPPPPPQ", "QPPPPPV", "QVPPPQT", "_TTQTT_"]
IRIS = ["IkI", "ZkI", "JkJ"]
IX, IY, AT = {'c': 2, 'l': 1, 'r': 3}, 1, (7, -3)

def build(frame, s):
    rows = [list(r) for r in frame]
    ey = next(y for y, r in enumerate(rows[:14]) if r[10] in 'eE')
    for i, line in enumerate(d2.HOODS['A2']):
        rows[ey - 4 + i][:18] = list(line)
    ball = [list(r) for r in BALL]
    h, w = len(ball), len(ball[0])
    ix = IX.get(s, IX['c'])
    for y, line in enumerate(IRIS):
        for x, c in enumerate(line):
            if ball[IY + y][ix + x] != '_': ball[IY + y][ix + x] = c
    if s in ('half', 'shut'):  # lids: half leaves the middle two rows open, shut is all lid with a dark crease
        for y in range(h):
            for x in range(w):
                if ball[y][x] == '_': continue
                if s == 'shut': ball[y][x] = 'N' if y == h // 2 else 'M'
                elif y not in (h // 2 - 1, h // 2): ball[y][x] = 'M'
    placed = set()
    for y in range(h):
        for x in range(w):
            Y, X = ey + AT[1] + y, AT[0] + x
            if ball[y][x] != '_' and rows[Y][X] == 'h':
                rows[Y][X] = ball[y][x]; placed.add((Y, X))
    for Y, X in placed:  # dark red rim where the eye meets the hood's dark
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if rows[Y + dy][X + dx] == 'h': rows[Y + dy][X + dx] = 'r'
    return rows

LABELS = ["Today: two ember eyes", "Draft 1: Take A", "Draft 3: white eye"]

def main():
    frames = []
    for i in range(round(d1.LOOP * d1.FPS)):
        t = i / d1.FPS
        f, s = d1.idle_frame(t), d1.eye_state(t)
        panels = [d1.panel(f), d1.panel(d1.with_eye(f, d1.TAKES['A'][s])), d1.panel(build(f, s))]
        W, H = d1.PW * d1.SCALE, d1.PH * d1.SCALE
        im = Image.new('RGB', (W * 3 + 8, H + 34), d1.hexc('#0b0a0f'))
        dr = ImageDraw.Draw(im)
        for j, p in enumerate(panels):
            im.paste(p, (j * (W + 4), 34))
            dr.text((j * (W + 4) + 10, 7), LABELS[j], fill=d1.hexc('#e8dcc0'), font=d1.FONT)
        frames.append(im.quantize(colors=255, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE))
    frames[0].save(OUT, save_all=True, append_images=frames[1:], duration=1000 // d1.FPS, loop=0)
    print(OUT, os.path.getsize(OUT) // 1024, 'KB')
    print('\n'.join(''.join(r[:18]) for r in build(d1.BODY['idle'][0], 'c')[4:12]))

if __name__ == '__main__':
    main()
