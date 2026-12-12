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
def gnaw_frame(base, breath=0, chew=0, ear=0):
    g = grid(base)
    if breath:  # back and its fur spikes rise 1 px over the middle of the body; belly line and legs stay put
        lift(g, range(15, 26), 1, 9)
        reoutline(g, 13, 28, 0, 9)
    if ear:  # front ear tip dips 1 px (quick flick)
        g[4][37] = '.'; g[5][37] = 'k'
    if chew:  # lower jaw with the bone drops 1 px: mouth opens on a dark line, then closes
        old = [g[y][37:41] for y in (14, 15, 16)]
        g[14][37:41] = list('kkkk')
        g[15][37:41], g[16][37:41], g[17][37:41] = old
        g[14][36] = 'k'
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
    # slow breath, a double chew on the bone at the top of the breath, then two quick ear flicks while it rests
    seq = [(0, 0, 0, 500), (1, 0, 0, 450), (1, 1, 0, 140), (1, 0, 0, 140), (1, 1, 0, 140), (1, 0, 0, 300),
           (0, 0, 0, 500), (0, 0, 1, 90), (0, 0, 0, 110), (0, 0, 1, 90), (0, 0, 0, 400)]
    fr = [gnaw_frame(rows, b, c, e) for b, c, e, _ in seq]; ms = [m for *_, m in seq]
    save('gnaw', fr, ms, pal, rows); sheet.append((fr, pal))
    # small rats: tail tip sways, a quick sniff, one ear flick (no breathing: the back is already at the top edge)
    seq = [(0, 0, 0, 400), (1, 0, 0, 350), (0, 0, 0, 300), (0, 0, 1, 90), (0, 0, 0, 90), (0, 0, 1, 90),
           (0, 0, 0, 350), (-1, 0, 0, 350), (0, 0, 0, 250), (0, 1, 0, 120), (0, 0, 0, 300)]
    for key in ('brat', 'palerat'):
        rows, pal = load_today(key)
        fr = [brat_frame(rows, t, e, s) for t, e, s, _ in seq]; ms = [m for *_, m in seq]
        save(key, fr, ms, pal, rows); sheet.append((fr, pal))
    contact(sheet, '/tmp/idle_rats.png')
    print('ok')
