"""Card 3 (Art 2): idle loops for the rats (Old Gnawbone, tunnel rat, Pale Rat). Starts from today's exact standing picture
and only moves small parts (back breathing, jaw chewing the bone, ear flick, nose sniff, tail tip); feet never move.
  cd tools/idle && python3 rats.py   -> docs/media/clips/v0.365-idle-<key>.gif and tools/idle/<key>.json"""
import json, os
from clip import load_today, save_clip
HERE = os.path.dirname(os.path.abspath(__file__))
VER = 'v0.366'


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
# Round 2 (owner): today's tail read as a tangle, so it is redrawn cleanly: a pink tail tapering from a 2 px root,
# drooping to the ground and clamped in a small rusty jaw trap (light teeth on top, grey jaws, rust base on the ground).
# The jaw chew and ear flick from round 1 are gone (those are upper teeth; the ear flick looked bad).
TRAP = ["i.i.",   # teeth
        "njjn",   # grey jaws clamped on the tail
        "mmmm"]   # rusty base resting on the ground


def gnaw_tail(g, tx):
    """Clears the old tail and draws the clean one; tx = the trap's left column (1 = swung out, 2 = swung in)."""
    for y in range(13, 23):
        for x in range(0, 10):
            if x <= 7 or (x == 8 and y >= 18) or (x == 9 and y >= 19):
                g[y][x] = '.'
    for y in range(12, 18):
        g[y][8] = 'k'  # body's back edge where the old tail covered it
    g[18][9] = 'k'; g[19][10] = 'k'; g[20][10] = 'k'
    ty = 21 - len(TRAP) + 1  # trap base sits on the ground line, like the feet
    fill = {}
    for dy, r in enumerate(TRAP):
        for dx, c in enumerate(r):
            if c != '.':
                fill[(tx + dx, ty + dy)] = c
    goal = (tx + len(TRAP[0]), ty + 1)  # where the tail enters the trap's jaws
    cx, cy = 7, 17
    chain = [(8, 16), (8, 17), (7, 17)]  # 2 px thick at the root, then 1 px
    while (cx, cy) != goal:
        if cy < goal[1] and (cx - goal[0]) <= (goal[1] - cy):
            cy += 1
        elif cx > goal[0]:
            cx -= 1
        else:
            cy += 1 if cy < goal[1] else -1
        chain.append((cx, cy))
    for p in chain:
        fill[p] = 'j'
    for (x, y), c in fill.items():
        g[y][x] = c
    for (x, y) in list(fill):  # black outline all round the tail and trap
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                a, b = x + dx, y + dy
                if 0 <= a < len(g[0]) and 0 <= b < len(g) and g[b][a] == '.':
                    g[b][a] = 'k'


def gnaw_frame(base, breath=0, tail=1, sniff=0):
    g = grid(base)
    if breath:  # back and its fur spikes rise 1 px over the middle of the body; belly line and legs stay put
        lift(g, range(15, 26), 1, 9)
        reoutline(g, 13, 28, 0, 9)
    gnaw_tail(g, tail)
    if sniff:  # nose tip twitches up 1 px
        g[9][40] = 'k'; g[10][40] = 'b'; g[10][41] = 'k'; g[11][40] = 'b'; g[12][40] = 'a'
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
    if sniff:  # nose tip twitches up 1 px
        g[5][27] = 'c'; g[5][28] = 'k'; g[4][27] = 'k'; g[6][27] = 'k'; g[6][28] = '.'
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
    rows, pal = load_today('gnaw')
    # slow breath; the tail swings the heavy trap in and out once (1 px, slow); a quick double sniff at the top of the breath
    seq = [(0, 1, 0, 500), (1, 1, 0, 450), (1, 2, 0, 500), (1, 2, 1, 90), (1, 2, 0, 90), (1, 2, 1, 90),
           (0, 2, 0, 400), (0, 1, 0, 600)]
    fr = [gnaw_frame(rows, b, t, s) for b, t, s, _ in seq]; ms = [m for *_, m in seq]
    save('gnaw', fr, ms, pal, rows); sheet.append((fr, pal))
    if 'gnaw' in __import__('sys').argv:  # round 2: only Gnawbone changes; the small rats are approved as is
        contact(sheet, '/tmp/idle_rats.png'); raise SystemExit
    # small rats: tail tip sways, a quick sniff, one ear flick (no breathing: the back is already at the top edge)
    seq = [(0, 0, 0, 400), (1, 0, 0, 350), (0, 0, 0, 300), (0, 0, 1, 90), (0, 0, 0, 90), (0, 0, 1, 90),
           (0, 0, 0, 350), (-1, 0, 0, 350), (0, 0, 0, 250), (0, 1, 0, 120), (0, 0, 0, 300)]
    for key in ('brat', 'palerat'):
        rows, pal = load_today(key)
        fr = [brat_frame(rows, t, e, s) for t, e, s, _ in seq]; ms = [m for *_, m in seq]
        save(key, fr, ms, pal, rows); sheet.append((fr, pal))
    contact(sheet, '/tmp/idle_rats.png')
    print('ok')
