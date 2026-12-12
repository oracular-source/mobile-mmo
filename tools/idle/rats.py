"""Card 3 (Art 2): idle loops for the rats (Old Gnawbone, tunnel rat, Pale Rat). Starts from today's exact standing picture
and only moves small parts (back breathing, jaw chewing the bone, ear flick, nose sniff, tail tip); feet never move.
  cd tools/idle && python3 rats.py   -> docs/media/clips/v0.365-idle-<key>.gif and tools/idle/<key>.json"""
import json, os
from clip import load_today, save_clip
HERE = os.path.dirname(os.path.abspath(__file__))
VER = 'v0.367'


def grid(rows):
    return [list(r) for r in rows]


def out(g):
    return [''.join(r) for r in g]


def lift(g, cols, y_top, y_dup):
    """Breathing: in each column, rows y_top..y_dup move up 1 px; row y_dup keeps its colour (fills the gap inside the body)."""
    for x in cols:
        for y in range(y_top, y_dup + 1):
            g[y - 1][x] = g[y][x]
        # y_dup stays as it was, so the belly and feet below never move


def reoutline(g, x0, x1, y0, y1):
    """After a move, any coloured pixel inside the edited box that now touches empty space becomes outline,
    so the black edge never breaks. Stray outline left floating in empty space is cleared."""
    H, W = len(g), len(g[0])
    def empty(x, y):
        return x < 0 or y < 0 or x >= W or y >= H or g[y][x] == '.'
    for y in range(max(0, y0), min(H, y1 + 1)):
        for x in range(max(0, x0), min(W, x1 + 1)):
            c = g[y][x]
            if c not in '.k' and any(empty(x + dx, y + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                g[y][x] = 'k'


# ---------- Old Gnawbone (48x23) ----------
# Round 3 (owner): tail stays exactly as today's picture (the round-2 redraw was a step back) and holds still.
# The bone in his teeth is redrawn as a classic cartoon bone (pale shaft, two knobby lobes at each end) held
# crosswise in the mouth, poking out both sides, with one upper tooth biting down on it.
BONE = ["ii.....ii",
        ".iiiiiii.",
        "ih.....ih"]   # h = shaded underside of the lower lobes
BONE_X, BONE_Y = 33, 14
SNIFF_PINK = '#e8b0aa'   # 'l': a lighter nose pink for the small sniff


def gnaw_bone(g):
    for y, x in ((14, 37), (14, 38), (14, 39), (14, 40), (15, 37), (15, 38), (15, 39), (16, 37), (16, 38)):
        g[y][x] = '.'  # today's yellow teeth/bone stub
    fill = {}
    for dy, r in enumerate(BONE):
        for dx, c in enumerate(r):
            if c != '.':
                fill[(BONE_X + dx, BONE_Y + dy)] = c
    for (x, y), c in fill.items():
        g[y][x] = c
    N4 = [(1, 0), (-1, 0), (0, 1), (0, -1)]
    for (x, y) in fill:  # outline only where the bone meets empty space; over the face the fur frames it
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                if g[y + dy][x + dx] == '.':
                    g[y + dy][x + dx] = 'k'
    for y in range(12, 19):  # close the head's outline round the mouth
        for x in range(32, 45):
            if g[y][x] not in '.k' and (x, y) not in fill and any(g[y + b][x + a] == '.' for a, b in N4):
                g[y][x] = 'k'
    g[BONE_Y][BONE_X + 5] = 'g'  # upper tooth biting the bone


def gnaw_frame(base, breath=0, sniff=0):
    g = grid(base)
    if breath:  # back and its fur spikes rise 1 px over the middle of the body; belly line and legs stay put
        lift(g, range(15, 26), 1, 9)
        reoutline(g, 13, 28, 0, 9)
    gnaw_bone(g)
    if sniff:  # small sniff: nose tip lightens and its edge nudges 1 px
        g[11][40] = 'l'; g[10][41] = 'k'
    return out(g)


# ---------- tunnel rat / Pale Rat (29x13) ----------
def brat_frame(base, tail=0, ear=0, sniff=0):
    g = grid(base)
    if tail == 1:  # tail tip lifts 1 px
        for x in (0, 1):
            for y in range(5, 9):
                g[y][x] = g[y + 1][x]
        g[8][0] = g[8][1] = '.'
    if tail == -1:  # tail tip dips 1 px (rests on the ground)
        for x in (0, 1):
            for y in range(9, 5, -1):
                g[y][x] = g[y - 1][x]
        g[6][0] = g[6][1] = '.'
    if ear:  # ear tip leans forward 1 px (quick flick)
        g[1][22] = '.'; g[1][23] = 'k'; g[1][24] = 'k'
        g[2][22] = 'k'
    if sniff:  # small sniff (round 3: the 1 px nose lift was too big): nose tip lightens and its edge nudges 1 px
        g[6][27] = 'l'; g[5][28] = 'k'
    return out(g)


def contact(sets, path, scale=6):
    from PIL import Image
    pad = 3
    W = max(sum(len(f[0]) + pad for f in fr) + pad for fr, _ in sets)
    H = sum(len(fr[0]) + pad for fr, _ in sets) + pad
    im = Image.new('RGB', (W, H), (122, 138, 92)); oy = pad
    for fr, pal in sets:
        ox = pad
        for f in fr:
            for y, r in enumerate(f):
                for x, ch in enumerate(r):
                    if ch != '.':
                        c = pal[ch]; im.putpixel((ox + x, oy + y), tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)))
            ox += len(f[0]) + pad
        oy += len(fr[0]) + pad
    im.resize((W * scale, H * scale), Image.NEAREST).save(path)


def save(key, frames, ms, pal, today):
    save_clip('%s-idle-%s' % (VER, key), frames, pal, ms, scale=4, today=today, today_pal=pal)
    json.dump({'frames': frames, 'ms': ms, 'pal': pal}, open(os.path.join(HERE, key + '.json'), 'w'), indent=1)


if __name__ == '__main__':
    sheet = []
    rows, pal = load_today('gnaw'); pal = dict(pal, l=SNIFF_PINK)
    # slow breath; a small double sniff at the top of the breath; tail and trap hold still
    seq = [(0, 0, 700), (1, 0, 600), (1, 1, 90), (1, 0, 90), (1, 1, 90), (1, 0, 400), (0, 0, 700)]
    fr = [gnaw_frame(rows, b, s) for b, s, _ in seq]; ms = [m for *_, m in seq]
    save('gnaw', fr, ms, pal, rows); sheet.append((fr, pal))
    # small rats: tail tip sways, a quick sniff, one ear flick (no breathing: the back is already at the top edge)
    seq = [(0, 0, 0, 400), (1, 0, 0, 350), (0, 0, 0, 300), (0, 0, 1, 90), (0, 0, 0, 90), (0, 0, 1, 90),
           (0, 0, 0, 350), (-1, 0, 0, 350), (0, 0, 0, 250), (0, 1, 0, 120), (0, 0, 0, 300)]
    for key in ('brat', 'palerat'):
        rows, pal = load_today(key); pal = dict(pal, l=SNIFF_PINK)
        fr = [brat_frame(rows, t, e, s) for t, e, s, _ in seq]; ms = [m for *_, m in seq]
        save(key, fr, ms, pal, rows); sheet.append((fr, pal))
    contact(sheet, '/tmp/idle_rats.png')
    print('ok')
