"""Brother Malrec pass, phase 1 (Art 2 lane, v0.285 DRAFT, not wired into the game): his new base body, drawn pixel by pixel.
Malrec is Zone 1's final boss but looked smaller and plainer than the Skeleton King, so he gets more presence:
  - Bigger: 22 wide x 30 tall for the body (was 18 x 27), staff and lantern on top (31 x 31 in all). Players are 15 x 18.
  - A tall pointed hood with a gold tip and a gold front rim; the face is pure shadow with two ember eyes, and a dim red
    glow sits under them in the dark (the lesser demon that rides him; it pulses in the idle loop).
  - A heavy shoulder mantle (cape) with its own gold hem, closed at the throat by a gold clasp set with an ember gem,
    open below in a gold-edged V that shows the red vestment and the gold stole (a second ember gem low on the stole).
  - The robe flares out under the mantle into a bell, with a gold band and red hem at the bottom: a tall triangle overall.
  - The censer-staff: a crook taller than his hood, with the caged candle lantern hanging from the crook's tip on a chain.
References looked at first (owner rule): "pixel cult leader boss", "pixel dark priest / necromancer boss", "video game
cult leader boss", and photos of monks' cowls, censers (thuribles on chains) and processional staffs. The shapes that make
him read: the tall pointed hood with a dark face and lit eyes, the wide cape-over-bell triangle, the tall crook with a
hanging light.
Outputs: tools/malrec/base.json (palette, stand, step, idle + walk frames and timings, anchors) for the other Malrec helpers, and
GIF clips in docs/media/clips/ (idle, walk, size compare), x6 nearest-pixel, full colour, no dithering.
Run from the repo root: python3 tools/malrec_pass_base.py"""
import json, os, subprocess
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'tools', 'malrec')
CLIPS = os.path.join(ROOT, 'docs', 'media', 'clips')

# The old Malrec palette, plus a few new keys (L rim light, H/x/X the demon's red glow, S/C/W lighter staff, cage, flame).
PAL = {"k": "#0b0a0f", "h": "#0e0a0c", "B": "#2a1d22", "b": "#160e12", "L": "#43303a",
       "R": "#8a1e24", "r": "#5a1418", "Y": "#f0d070", "y": "#c9a227", "o": "#7a5a1a",
       "e": "#ffb060", "E": "#fff0c0", "H": "#3a0e0c", "x": "#8a2414", "X": "#ff5a2a",
       "s": "#5a3a24", "S": "#7a5236", "c": "#6a6470", "C": "#9a94a0",
       "f": "#ff8a3c", "F": "#ffd070", "W": "#fff6d8", "m": "#6a6670", "w": "#cfc0b0", "v": "#8a7a70"}

# Standing, facing right (the game mirrors him for left). 31 wide x 31 tall. Columns 0-21 body, 23-25 the staff shaft
# (column 24), 26-30 the lantern. Row 0 the top of the crook, row 30 the bottom outline (his feet / the staff's foot).
STAND = [
    "........................kkkk...",
    "........kk.............kSSssk..",
    ".......kYyk............kSk.ksk.",
    ".......kyBBk...........ksk..m..",
    "......kLBBBk...........ksk..m..",
    "......kLBBBBk..........ksk.kyk.",
    ".....kLBBBBBBk.........kskkcCck",
    ".....kLBBBBhhyk........kskkfFfk",
    "....kLBBBBhhhhyk.......kskkFWFk",
    "....kLBBBhehhehyk......kskkcFck",
    "...kkLBBBhhHHhhyk......kskkccck",
    "..kLLkBBBByyyyyBkk.....ksk.kyk.",
    ".kLLLLkBBBBBBLLLLLk....ksk..k..",
    ".kLLLBBkBBByXyBBBBBk...ksk.....",
    ".kLBBBBBBBByYyBBBBBBk..ksk.....",
    ".kLBBBBBBBByRyBBBBBBBkkwwk.....",
    ".kLBBBBBBByRYRyBBBBBByvwwk.....",
    ".kbBBBBBByRRYRRyBBBbbbkkk......",
    ".kbyyyyyyRRRYRRRyyyyyykksk.....",
    "..kbBBByRRRRYRRRRyBbk..ksk.....",
    "..kLBBByRRrRYRrRRyBbk..ksk.....",
    ".kLBbByRRRrRYRrRRRyBbk.ksk.....",
    ".kLBbByRRRrRXRrRRRyBbk.ksk.....",
    ".kLBByRRRRrRYRrRRRRyBbkksk.....",
    "kLBbByRRRRrRYRrRRRRyBbbksk.....",
    "kLbByRRRRRrRYRrRRRRRyBbksk.....",
    "kbByRRRRRRrRYRrRRRRRRybksk.....",
    "kyyyyyyyyyyyyyyyyyyyyyyksk.....",
    "kbRRRRRRRRRRRRRRRRRRRbbksk.....",
    ".kbbbbbbbbbbbbbbbbbbbbkksk.....",
    "..kkkkkkkkkkkkkkkkkkkk..k......",
]
W, H = len(STAND[0]), len(STAND)
assert all(len(r) == W for r in STAND), 'every row must be the same width'

def setp(rows, pts):
    g = [list(r) for r in rows]
    for (c, r, ch) in pts: g[r][c] = ch
    return [''.join(r) for r in g]

# Walk (owner, v0.288 notes): no feet and no hem shape change, just a bob like his breathing. The whole figure above
# the robe's middle (hood, mantle, hand, staff top, lantern) drops a pixel while the bell squashes by one row, then rises
# a pixel while the bell stretches by one row. The bottom rows (gold band, hem, outline) never change.
CUT = 20   # the robe row that is dropped (squash) or doubled (stretch); rows 19-20 are the same shape, so it's seamless
# The staff is his walking stick and stays planted (lantern too); only the body and the fist on the shaft bob, so the
# fist slides a pixel on the shaft. Split the frame into a staff layer (shaft drawn through where the fist is) and a
# body layer (cols 0-21 plus the fist's pixels in rows 15-18, cols 22-25).
FIST = (15, 18, 22, 25)
def layers(rows):
    staff = [list('.' * 22 + r[22:]) for r in rows]
    body = [list(r[:22] + '.' * (W - 22)) for r in rows]
    for r in range(FIST[0], FIST[1] + 1):
        shaft = ['.', 'k', 's', 'k']
        for i, c in enumerate(range(FIST[2], FIST[3] + 1)):
            staff[r][c] = shaft[i]
            if rows[r][c] != shaft[i]: body[r][c] = rows[r][c]
    return [''.join(r) for r in staff], [''.join(r) for r in body]

def bob(rows, d):
    """d = +1: the body above CUT moves down 1 (row CUT dropped). d = -1: the body up to CUT moves up 1 (row CUT doubled;
    body row 0 is empty, so nothing is lost). Rows below CUT, the staff and the lantern never move."""
    if d == 0: return list(rows)
    staff, body = layers(rows)
    if d > 0: body = ['.' * W] + body[:CUT] + body[CUT + 1:]
    else: body = body[1:CUT + 1] + [body[CUT]] + body[CUT + 1:]
    return [''.join(bc if bc != '.' else sc for sc, bc in zip(sr, br)) for sr, br in zip(staff, body)]

WALK_DOWN = bob(STAND, +1)
WALK_UP = bob(STAND, -1)
STEP = WALK_DOWN   # 2-frame fallback for mkWalk (stand + step): the squash is the most different frame
assert all(len(r) == W for r in STEP + WALK_UP) and len(STEP) == H and len(WALK_UP) == H

# Idle loop pieces.
def breathe(rows, up):
    """Shoulders and hood rise one pixel (body columns only, rows 0-12 take the row below); row 13 stays, so the
    mantle stretches by a pixel instead of tearing. The staff and hand don't move."""
    if not up: return list(rows)
    g = [list(r) for r in rows]
    for r in range(0, 13):
        for c in range(0, 22): g[r][c] = rows[r + 1][c]
    return [''.join(r) for r in g]

def flame(rows, kind):
    """The candle in the cage: 0 = steady, 1 = leans and dims, 2 = flares tall."""
    if kind == 1: return setp(rows, [(28, 6, 'f'), (27, 7, 'f'), (28, 7, 'F'), (29, 7, 'c'), (28, 8, 'F'), (27, 8, 'f'), (29, 8, 'F'), (28, 9, 'f')])
    if kind == 2: return setp(rows, [(28, 6, 'F'), (28, 7, 'W'), (27, 7, 'F'), (29, 7, 'F'), (28, 8, 'W'), (28, 9, 'F'), (27, 9, 'f'), (29, 9, 'f')])
    return list(rows)

def demon(rows, lvl):
    """The red glow under his eyes: 0 = dim (H), 1 = stirs (x), 2 = stirs and the eyes flare white-hot (E)."""
    if lvl == 0: return list(rows)
    ch = 'x'   # kept dim even at its peak: a bright red bar under the eyes read as a grin
    pts = []
    for r in range(len(rows)):
        for c in range(0, 22):
            if rows[r][c] == 'H': pts.append((c, r, ch))
    if lvl == 2:
        for r in range(len(rows)):
            for c in range(0, 22):
                if rows[r][c] == 'e': pts.append((c, r, 'E'))
    return setp(rows, pts)

# The loop: breathe in, hold, breathe out; candle flickers on its own beat; the demon's glow stirs once, flares once.
# The bottom of the robe stays still (owner: no stirring pixels along the hem).
IDLE = [
    demon(flame(STAND, 0), 0),
    demon(flame(STAND, 1), 0),
    demon(flame(breathe(STAND, 1), 2), 1),
    demon(flame(breathe(STAND, 1), 0), 2),
    demon(flame(STAND, 1), 1),
    demon(flame(STAND, 2), 0),
]
IDLE_T = [0.32, 0.18, 0.26, 0.30, 0.18, 0.22]

# Walk loop: down (squash), mid, up (stretch), mid. The candle flickers along; the demon glow stays dim while walking.
WALK = [flame(WALK_DOWN, 0), flame(STAND, 1), flame(WALK_UP, 0), flame(STAND, 2)]
WALK_T = [0.16, 0.12, 0.16, 0.12]

ANCHORS = {
    "size": [W, H], "body_cols": [0, 21], "body_size": [22, 30],
    "staff_col": 24, "staff_top_row": 0, "staff_foot_row": 30,
    "hand": {"x": 24, "y": 15, "cells": [[23, 15], [24, 15], [22, 16], [23, 16], [24, 16]], "note": "fist closes over the shaft at rows 15-16; draw it last so it covers the shaft"},
    "crook": {"top": [24, 0], "tip": [28, 2], "note": "crook rows 0-2, cols 23-29; the chain hangs from the tip (28,2)"},
    "lantern": {"center": [28, 8], "box": [26, 5, 30, 12], "flame": [[28, 7], [28, 8], [28, 9]], "note": "cage cols 26-30, rows 5-12; chain (28,3)-(28,4); hangs straight down when the staff turns"},
    "eyes": [[10, 9], [13, 9]], "demon_glow": [[11, 10], [12, 10]],
    "clasp_gem": [12, 13], "stole_gem": [12, 22], "stole_col": 12,
    "feet_row": 30, "hem_rows": [27, 29], "mantle_rows": [11, 18], "hood_rows": [1, 12],
    "breathe": "rows 0-12, cols 0-21 move up 1 px; row 13 stays",
    "walk": "4-frame bob: down (rows 0-19 move down 1, row 20 dropped), stand, up (rows 1-20 move up 1, row 20 doubled), stand; rows 21-30 never move; 'step' = the down frame",
    "mirror": "faces right; the game mirrors for left",
}

def to_img(rows, pal=PAL):
    im = Image.new('RGBA', (len(rows[0]), len(rows)), (0, 0, 0, 0))
    for j, r in enumerate(rows):
        for i, ch in enumerate(r):
            if ch != '.' and ch in pal:
                h = pal[ch]; im.putpixel((i, j), (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255))
    return im

# Bright-ish dungeon floor: grey flagstones (like Dungeon 1's floor in good light), drawn at true pixel size.
def floor(w, h):
    im = Image.new('RGB', (w, h), (92, 88, 98))
    px = im.load()
    for y in range(h):
        for x in range(w):
            if y % 12 == 11 or (x + (6 if (y // 12) % 2 else 0)) % 16 == 15: px[x, y] = (70, 66, 76)
            elif (x * 7 + y * 13) % 29 == 0: px[x, y] = (84, 80, 90)
    return im

def shadow(bg, cx, y, rw):
    px = bg.load()
    for dx in range(-rw, rw + 1):
        for dy in (-1, 0, 1):
            if (dx / rw) ** 2 + (dy / 1.6) ** 2 <= 1:
                r, g, b = px[cx + dx, y + dy]; px[cx + dx, y + dy] = (int(r * .72), int(g * .72), int(b * .72))

def scene(frames_rows, ox=6, oy=4, w=None, h=None):
    w = w or W + 12; h = h or H + 8
    out = []
    for rows in frames_rows:
        bg = floor(w, h); shadow(bg, ox + 11, oy + H - 1, 11)
        im = to_img(rows); bg.paste(im, (ox, oy), im); out.append(bg)
    return out

def save_gif(frames, times, path, scale=6):
    big = [f.resize((f.width * scale, f.height * scale), Image.NEAREST) for f in frames]
    # one shared 255-colour palette, no dithering, so colours don't swim between frames
    sheet = Image.new('RGB', (big[0].width, big[0].height * len(big)))
    for i, f in enumerate(big): sheet.paste(f, (0, i * big[0].height))
    pal = sheet.quantize(colors=255, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    q = [f.quantize(palette=pal, dither=Image.Dither.NONE) for f in big]
    q[0].save(path, save_all=True, append_images=q[1:], duration=[int(round(t * 1000)) for t in times], loop=0, disposal=1)

def game_data():
    js = ("const fs=require('fs'),vm=require('vm');const c={};vm.createContext(c);"
          "vm.runInContext(fs.readFileSync('js/data/sprites.js','utf8').replace(/^const /gm,'var '),c);"
          "console.log(JSON.stringify({ms:c.UNDEAD_SPR.malrec,mstep:c.UNDEAD_SPR.malrecstep,mp:c.UNDEAD_PAL.malrec,"
          "ks:c.UNDEAD_SPR.king,kstep:c.UNDEAD_SPR.kingstep,kp:c.UNDEAD_PAL.king,wr:c.RAG15.warrior.r,wa:c.RAG15.warrior.a,"
          "wp:Object.assign({},c.RAG15_COMMON,c.RAGS.warrior.c)}))")
    return json.loads(subprocess.check_output(['node', '-e', js], cwd=ROOT))

def main():
    os.makedirs(OUT, exist_ok=True)
    json.dump({"palette": PAL, "stand": STAND, "step": STEP, "idle": IDLE, "idle_t": IDLE_T,
               "walk": WALK, "walk_t": WALK_T, "anchors": ANCHORS},
              open(os.path.join(OUT, 'base.json'), 'w'), indent=1)
    save_gif(scene(IDLE), IDLE_T, os.path.join(CLIPS, 'v0.288-malrec-idle-new.gif'))
    # walk: the 4-frame bob, twice round
    save_gif(scene(WALK * 2), WALK_T * 2, os.path.join(CLIPS, 'v0.288-malrec-walk-new.gif'))
    # size compare: old Malrec, new Malrec, Skeleton King, a Warrior, all at true relative size, feet on one line
    d = game_data()
    cast = [(d['ms'], d['mstep'], d['mp']), (None, None, None), (d['ks'], d['kstep'], d['kp']), (d['wr'], d['wa'], d['wp'])]
    gap = 6; xs = []; x = 6
    widths = [len(d['ms'][0]), W, len(d['ks'][0]), len(d['wr'][0])]
    for wd in widths: xs.append(x); x += wd + gap
    cw, ch = x, H + 10; base = ch - 4
    frames = []; times = []
    for i in range(6):
        bg = floor(cw, ch)
        for k, (a, b, p) in enumerate(cast):
            if a is None:
                rows = IDLE[i]; im = to_img(rows)
            else:
                rows = a if i % 2 == 0 or not b else a   # others stand still (only Malrec's new idle plays)
                im = to_img(rows, p)
            shadow(bg, xs[k] + min(im.width, 22) // 2, base - 1, max(4, min(im.width, 22) // 2))
            bg.paste(im, (xs[k], base - im.height), im)
        frames.append(bg); times.append(IDLE_T[i])
    save_gif(frames, times, os.path.join(CLIPS, 'v0.288-malrec-size-compare.gif'))
    print('wrote', os.path.join(OUT, 'base.json'), 'and 3 gifs;', 'size', W, 'x', H)

if __name__ == '__main__':
    main()
