#!/usr/bin/env python3
"""The title "OREN'S EYE" drawn at game size (MENU1 draft): cut-stone letters, the O is the Seeing Stone's eye.
python3 tools/start2/logo.py -> godot/screen/tests/start2/logo.png (4 frames: eye open, half, shut, looking aside)"""
import math, pathlib, random
from PIL import Image
OUT = pathlib.Path(__file__).resolve().parents[2] / 'godot/screen/tests/start2/logo.png'
H = 26
def grid(w): return [[0]*w for _ in range(H)]
def rect(g, x, y, w, h):
    for j in range(y, y+h):
        for i in range(x, x+w):
            if 0 <= j < H and 0 <= i < len(g[0]): g[j][i] = 1
def stem(g, x, w=5, top=0, bot=H):
    rect(g, x, top, w, bot-top)
    for y in (top, bot-1): rect(g, x-2, y, w+4, 1)              # flared feet
    for y in (top+1, bot-2): rect(g, x-1, y, w+2, 1)
def line(g, x0, y0, x1, y1, w):
    for y in range(y0, y1+1):
        rect(g, round(x0+(x1-x0)*(y-y0)/max(1, y1-y0)), y, w, 1)
def E():
    g = grid(18); stem(g, 2); rect(g, 2, 0, 14, 2); rect(g, 2, 24, 15, 2); rect(g, 7, 12, 7, 2)
    rect(g, 14, 0, 2, 6); rect(g, 13, 2, 1, 2); rect(g, 15, 19, 2, 7); rect(g, 14, 22, 1, 2); rect(g, 13, 10, 2, 6); return g
def R():
    g = grid(21); stem(g, 2); rect(g, 2, 0, 11, 2); rect(g, 7, 12, 6, 2)
    for y in range(0, 14):
        d = abs(y-6.5)/6.5; x = 12+4*math.sqrt(max(0, 1-d*d)); rect(g, round(x)-3, y, 4 if 2 <= y <= 11 else 2, 1)
    line(g, 9, 13, 15, 25, 5); rect(g, 14, 24, 7, 2); return g
def N():
    g = grid(23); rect(g, 3, 0, 3, H); rect(g, 1, 24, 7, 2); rect(g, 0, 0, 6, 1); rect(g, 17, 0, 3, H); rect(g, 15, 0, 7, 2)
    line(g, 2, 0, 15, 25, 5); return g
def S():
    g = grid(17)
    pts = [(13,2),(8,0),(3,2),(2,6),(4,10),(9,13),(12,16),(13,20),(10,24),(6,25),(2,23)]
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        for k in range(21):
            x, y = ax+(bx-ax)*k/20, ay+(by-ay)*k/20
            mid = 1-abs(y-13)/13; w = 2+round(3*mid)
            rect(g, round(x-w/2+.5), min(24, max(0, round(y-.5))), w, 2)
    rect(g, 13, 0, 2, 7); rect(g, 1, 19, 2, 7); return g
def Y():
    g = grid(22); line(g, 1, 0, 9, 13, 5); line(g, 18, 0, 11, 13, 3); rect(g, 9, 12, 5, 14); rect(g, 7, 24, 9, 2); rect(g, 8, 23, 7, 1)
    rect(g, 0, 0, 8, 1); rect(g, 15, 0, 7, 1); return g
def Q():
    g = grid(7); rect(g, 1, 0, 4, 4); rect(g, 2, 4, 3, 2); rect(g, 2, 6, 2, 2); return g
def O():
    g = grid(28)
    for y in range(H):
        for x in range(28):
            a = ((x-13.5)/14)**2+((y-12.5)/13)**2; b = ((x-13.5)/9.6)**2+((y-12.5)/9.6)**2
            if a <= 1 and b > 1: g[y][x] = 1
    return g
BONE = [(236,228,204),(196,186,160),(150,141,120),(104,97,84),(66,61,56)]
EDGE = (16,14,16)
def put(im, g, ox, oy, seed):
    r = random.Random(seed); w = len(g[0]); px = im.load()
    at = lambda x, y: 0 <= x < w and 0 <= y < H and g[y][x]
    for y in range(-2, H+3):
        for x in range(-2, w+3):
            if at(x, y): continue
            if any(at(x+i, y+j) for i in (-1,0,1) for j in (-1,0,1)): px[ox+x, oy+y] = EDGE+(255,)
            elif at(x-1, y-2) or at(x-2, y-2): px[ox+x, oy+y] = EDGE+(170,)   # a short drop shadow
    for y in range(H):
        for x in range(w):
            if not at(x, y): continue
            t = 1+(y > 9)+(y > 18)
            if not at(x-1, y) or not at(x, y-1): t -= 1
            elif not at(x+1, y) or not at(x, y+1): t += 1
            if r.random() < .05: t += 1                                     # worn stone
            px[ox+x, oy+y] = BONE[max(0, min(4, t))]+(255,)
BLUE = [(12,26,48),(22,56,96),(38,98,150),(74,156,206),(150,214,240),(232,248,255)]
def eye(im, ox, oy, lid, look):
    px = im.load()
    for y in range(H):
        for x in range(28):
            dx, dy = x-13.5, y-12.5; d = math.hypot(dx, dy)
            if d > 9.4: continue
            t = 1+(d < 8)+(dx+dy < -3 and d < 8)
            if lid < 3:                                                     # the open almond
                half = [5.2, 2.6, 0.6][lid]*max(0, 1-(dx/8.6)**2)
                if abs(dy) <= half:
                    t = 5 if abs(dx-look) > 3.6 else 3
                    if math.hypot(dx-look, dy) < 3.7: t = 3 if math.hypot(dx-look, dy) > 2.4 else 0
                    if abs(dx-look+1.5) < .6 and abs(dy+1.5) < .6: t = 5
                elif abs(dy) <= half+1.2: t = 0
            px[ox+x, oy+y] = BLUE[t]+(255,)
def draw(lid, look):
    im = Image.new('RGBA', (150, 66), (0,0,0,0)); r1 = [O, R, E, N, Q, S]; r2 = [E, Y, E]
    for row, y, gap in ((r1, 3, 3), (r2, 36, 4)):
        gs = [f() for f in row]; w = sum(len(g[0]) for g in gs)+gap*(len(gs)-1); x = (150-w)//2
        for i, g in enumerate(gs):
            put(im, g, x, y, y*10+i)
            if row[i] is O: eye(im, x, y, lid, look)
            x += len(g[0])+gap
    return im
fr = [draw(0,0), draw(1,0), draw(2,0), draw(0,2.5)]
sheet = Image.new('RGBA', (150, 66*4))
for i, f in enumerate(fr): sheet.paste(f, (0, 66*i))
sheet.save(OUT); bg = Image.new('RGBA', (300, 66), (20,24,18,255)); bg.alpha_composite(fr[0]); bg.alpha_composite(fr[1], (150,0)); bg.resize((1200,264), 0).save('/tmp/logo.png')
