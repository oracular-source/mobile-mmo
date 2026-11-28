"""Dungeon 1 boss moves, draft 1 (animation lane, Nov 28): the last placeholder bursts in Dungeon 1 get bodies.
Drawn from the live sprites (never rotated, never drawn big and shrunk). Not loaded by the game until the owner OKs them.

  prior_vanish       the Drowned Prior at half health: throws his head back and wails (mouth open red, sound lines,
                     shaking), then sinks straight down into his flood water; rings spread, bubbles, a green glow under
                     the water goes out
  prior_return       Malrec's finale: the same played back: bubbles, the glow, he rises out of the water
  bellringer_vanish  the Bellringer at half health: hoists the clapper and howls, slams it down (one hollow note rolls out,
                     a pale ring, no stun), then melts into the dark from the feet up, dark smoke rising, until only his
                     two orange eyes are left; they blink out
  bellringer_return  the finale: two eyes open in the dark, his shape fills in round them
  candle_wake        Brother Malrec's Candle Wake as one scene: hurt by a sixth, he lifts his caged flame and calls; gold
                     motes cross to a candle; its flame stretches, flares white-gold and tears free as a candle wisp (the
                     candle left guttering); the wisp drifts to him bobbing, sinks into his chest and his gold trim burns
                     (the heal); the wisp's own death when you kill it is already in the game

Run:  python3 tools/boss_moves_draft.py  ->  art/drafts/boss-moves-draft1.json and .png (review page: tools/boss_review_page.py)
Rules kept: screen shake only for story (a boss vanishing counts); open mouths are red inside; the clapper stays one
straight upright bar; flashy light only for the spell-like parts (the wail is a voice, the Toll a man and a bell).
"""
import json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mob_attack_draft import grid_to_px, line, over, shift, frame, ROOT, MOUTH_RED
from family_anims_draft import reoutline, put, outlined, recolour
from cast_poses_draft import load, bellringer as toll_frames

WAIL = '#d8e0ff'

def hexmix(a, b, t):
    a = [int(a[i:i + 2], 16) for i in (1, 3, 5)]; b = [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    return '#' + ''.join('%02x' % round(x + (y - x) * t) for x, y in zip(a, b))

def head_back(px, neck, dx=0):
    """The head thrown back: everything above the neck row moves up a pixel (and dx sideways), the outline closed."""
    top = {(x + dx, y - 1): c for (x, y), c in px.items() if y <= neck}
    return reoutline(over({p: c for p, c in px.items() if p[1] > neck - 1 or p not in top}, top))

def sound_lines(cx, top, k, col='Z'):
    """Three short lines fanning up from the mouth (up-left, up, up-right), pushed out k pixels each frame."""
    out = {}
    for p in line((cx - 4 - k, top - k), (cx - 6 - k, top - 2 - k)): out[p] = col
    for p in line((cx, top - 2 - k), (cx, top - 4 - k)): out[p] = col
    for p in line((cx + 4 + k, top - k), (cx + 6 + k, top - 2 - k)): out[p] = col
    return out

def ring(cx, cy, rx, cols, gap=0):
    """A flat ring on the floor or the water (an ellipse a third as tall as wide)."""
    out = {}
    for j in range(72):
        a = j * 5 * math.pi / 180
        if gap and j % gap == 0: continue
        out[(round(cx + math.cos(a) * rx), round(cy + math.sin(a) * rx * 0.3))] = cols[j % len(cols)]
    return out

def behind(body, layer, cy):
    """The far half of a ring (above its middle row) goes behind the body, the near half in front."""
    b = dict(body)
    for (x, y), c in layer.items():
        if y > cy or (x, y) not in body: b[(x, y)] = c
    return b

# ---------- the Drowned Prior: wail, then sink into the black water ----------
def prior(S):
    rows = S['MONASTERY_SPR']['prior']; h = len(rows); w = len(rows[0])
    pal = dict(S['MONASTERY_PAL']['prior']); pal.update({'r': MOUTH_RED, 'Z': WAIL, 'x': '#e4fff4'})
    ready = grid_to_px(rows)
    wail = head_back(ready, 10)
    for p in ((9, 7), (10, 7), (9, 8), (10, 8), (9, 9), (10, 9)): wail[p] = 'r'  # jaw dropped wide, red inside
    shake = lambda px, d: {(x + d, y): c for (x, y), c in px.items()}
    cx, wl = 11, h - 1  # the water line at his feet (his room is flooded when he fights)

    def sunk(n, px=ready):
        return {(x, y + n): c for (x, y), c in px.items() if y + n < wl}

    def water(n, rx, k=0):
        body = sunk(n, wail)
        r = ring(cx, wl, rx, 'Gx' if k % 2 == 0 else 'xG', gap=3)
        if rx > 12: r = over(r, ring(cx, wl, rx - 5, 'g'))
        return behind(body, r, wl)

    bubbles = lambda i: {(cx - 2 + (i * 3) % 6, wl - 2 - i): 'x', (cx + 3 - (i * 2) % 5, wl - 4 - i): 'G', (cx + 1, wl - 1 - (i % 2)): 'x'}
    glow = lambda r: {(x, wl + 1): 'G' if abs(x - cx) < r - 1 else 'g' for x in range(cx - r, cx + r + 1)}
    van = [frame(ready, pal, 500, 'Fighting (as today)'),
           frame(wail, pal, 150, 'Half health: throws his head back, jaw dropped wide'),
           frame(over(shake(wail, 1), sound_lines(10, 2, 0)), pal, 130, 'The drowned wail (screen shakes a little: a boss leaving is story)'),
           frame(over(shake(wail, 0), sound_lines(10, 2, 1)), pal, 130, ''),
           frame(over(shake(wail, 1), sound_lines(10, 2, 2)), pal, 130, 'Still wailing'),
           frame(over(water(4, 9), sound_lines(10, 6, 3)), pal, 130, 'Sinks straight down into the water, still wailing'),
           frame(water(10, 11, 1), pal, 130, 'Rings spread round him'),
           frame(water(16, 13), pal, 130, ''),
           frame(water(22, 14, 1), pal, 130, 'Only the hood left'),
           frame(over(behind({}, ring(cx, wl, 15, 'Gx', gap=3), wl), over(glow(5), bubbles(0))), pal, 150, 'Gone under: bubbles, his lantern glowing under the water'),
           frame(over(ring(cx, wl, 16, 'g', gap=2), over(glow(3), bubbles(2))), pal, 150, ''),
           frame(over(ring(cx, wl, 17, 'g', gap=3), {(cx, wl - 3): 'x', (cx - 2, wl - 6): 'G'}), pal, 160, 'The glow goes out, last bubbles'),
           frame({}, pal, 400, 'Still water ("He is not gone.")')]
    # The finale: he comes back up out of the water (Malrec's sanctum floods first, so there's water to rise from).
    rise = lambda n: behind(sunk(n), ring(cx, wl, 9 + n // 4, 'Gx', gap=3), wl)
    ret = [frame({}, pal, 300, 'Malrec falls, the water pours in'),
           frame(over(glow(3), bubbles(1)), pal, 150, 'A green glow under the water, bubbles'),
           frame(over(glow(5), bubbles(3)), pal, 150, 'Brighter'),
           frame(rise(22), pal, 130, 'His hood breaks the surface'),
           frame(rise(15), pal, 130, 'Rises'),
           frame(rise(8), pal, 130, ''),
           frame(rise(2), pal, 130, 'Water runs off him'),
           frame(over(ready, {(3, 20): 'G', (19, 22): 'G', (8, 26): 'x'}), pal, 200, 'Up, dripping'),
           frame(ready, pal, 500, 'Back in the fight (toned down for the finale)')]
    return van, ret

# ---------- the Bellringer: howl, one last toll, melt into the dark ----------
def bellringer(S):
    rows = S['MONASTERY_SPR']['bellringer']; h = len(rows)
    T = toll_frames(S); tp = T[0]['pal']
    pal = dict(tp); pal.update({'r': MOUTH_RED, 'Z': WAIL, 'q': '#3a3542', 'Q': '#5c5866'})
    px = lambda f: {(x, y): c for x, y, c in f['px']}
    ready, raised, slam_fx, down = px(T[0]), px(T[4]), px(T[5]), px(T[6])
    eyes = [(10, 11), (14, 11)]
    def howl(b):
        b = dict(b)
        for p in ((11, 12), (12, 12), (13, 12), (11, 13), (12, 13)): b[p] = 'r'
        return b
    hr = howl(raised); shake = lambda q, d: {(x + d, y): c for (x, y), c in q.items()}
    note = lambda r, cols: ring(27, h - 4, r, cols, gap=4)
    # Melting into the dark: every colour drifts toward black and the body thins away from the feet up, ragged, while
    # flecks of dark smoke lift off; his eyes stay lit to the end (the last thing you see).
    H = h + 2
    def score(x, y):
        hsh = ((x * 73856093) ^ (y * 19349663)) % 997 / 997
        return hsh * 0.45 + (1 - y / H) * 0.55
    def melt(t, base):
        p2 = dict(pal)
        for k, v in tp.items():
            if k != 'e' and v.startswith('#'): p2[k] = hexmix(v, '#0b0a0f', min(0.92, t * 1.25))
        p2['e'] = '#ff9a50' if t < 0.7 else '#ffc080'
        keep = {p: c for p, c in base.items() if p in eyes or score(*p) >= t * 0.95}
        gone = [p for p in base if p not in keep]
        smoke = {}
        gone.sort(key=lambda p: -p[1])  # the flecks lift off where he's thinning (his feet and hem first)
        for i, (x, y) in enumerate(gone[::max(1, len(gone) // 9)][:9]):
            q = (x + (i % 3) - 1, y - 2 - round(t * 5) - i % 3)
            if q not in keep: smoke[q] = 'Q' if i % 2 else 'q'
        for e in eyes: keep[e] = 'e'
        return over(smoke, keep), p2
    def mf(t, base, ms, lab):
        q, p2 = melt(t, base); return frame(q, p2, ms, lab)
    only_eyes = {e: 'e' for e in eyes}
    p_eyes = dict(pal); p_eyes['e'] = '#ffc080'
    lid = {(10, 11): 'E', (14, 11): 'E'}
    van = [frame(ready, pal, 500, 'Fighting (as today)'),
           frame(hr, pal, 160, 'Half health: hoists the clapper and howls'),
           frame(over(shake(hr, 1), sound_lines(12, 6, 0)), pal, 130, 'The howl (a little screen shake)'),
           frame(over(shake(hr, 0), sound_lines(12, 6, 1)), pal, 130, ''),
           frame(over(slam_fx, note(12, '3')), pal, 120, 'Slams it down one last time: a hollow note rolls out (no stun)'),
           frame(over(down, note(16, '2')), pal, 150, ''),
           mf(0.18, down, 150, 'He starts to melt into the dark, from the feet up'),
           mf(0.38, down, 150, 'Dark smoke lifts off him'),
           mf(0.58, down, 150, ''),
           mf(0.8, down, 160, 'Nearly gone'),
           frame(over(only_eyes, {(11, 7): 'q', (13, 5): 'Q', (12, 9): 'q'}), p_eyes, 260, 'Only his two eyes left in the dark'),
           frame({(10, 11): 'D', (14, 11): 'D'}, p_eyes, 90, 'They blink...'),
           frame(only_eyes, p_eyes, 200, ''),
           frame({}, pal, 400, 'Gone ("You haven\'t seen the last of him.")')]
    ret = [frame({}, pal, 300, 'Malrec falls; the bell tolls by itself'),
           frame(only_eyes, p_eyes, 260, 'Two orange eyes open in the dark'),
           mf(0.8, ready, 150, 'His shape thickens round them'),
           mf(0.55, ready, 150, ''),
           mf(0.3, ready, 150, ''),
           mf(0.1, ready, 150, 'Solid'),
           frame(ready, pal, 500, 'Back in the fight (toned down for the finale)')]
    return van, ret

# ---------- Brother Malrec's Candle Wake ----------
WISP_P = {'5': '#4a3a10', '6': '#ffd070', '7': '#fff0b0', '8': '#fff6d8', '9': '#a89a70', 'i': '#e8e0c8', 'j': '#cfc8b2', 'Z': '#ffe8a0'}
WMAP = {'k': '5', 'y': '6', 'Y': '7', 'W': '8', 's': '9'}

def candle_wake(S):
    from family_anims_draft import load as fload
    F = fload(); W0, W1 = F['WISP_SPR'][0], F['WISP_SPR'][1]
    rows = S['UNDEAD_SPR']['malrec']; h = len(rows); ready = grid_to_px(rows)
    pal = dict(S['UNDEAD_PAL']['malrec']); pal.update(WISP_P)
    # His staff lifted a little, the cage's flame turned gold: the call.
    staff = {p: c for p, c in ready.items() if p[0] >= 17 and not (p[1] >= 9 and p[0] == 17)}
    body = {p: c for p, c in ready.items() if p not in staff}
    def lifted(dy, gold):
        s = {(x, y - dy): ({'f': 'F', 'F': 'E', 'c': 'y'}.get(c, c) if gold else c) for (x, y), c in staff.items()}
        return reoutline(over(over(body, s), {(16, 10 - dy): 'w', (17, 10 - dy): 'w', (16, 11 - dy): 'w'}))
    call = lifted(2, True); cage = (21, 2)
    candle_wake.call = (call, pal)  # used by game_data(): his call pose, and the lit trim below
    # Three candles on a 16 x 16 tile, as the game draws them (js/area.js 'candle'), standing 22 px to his right.
    ox, oy = 40, h - 15
    cand = [(4, 10, 3), (9, 12, 4), (12, 9, 2)]
    def candles(flames, big=None):
        out = {}
        for i, (x, y, hh) in enumerate(cand):
            for yy in range(y - 1, y + hh + 1):
                for xx in (x - 1, x, x + 1): out[(ox + xx, oy + yy)] = 'k'
            for yy in range(y, y + hh): out[(ox + x, oy + yy)] = 'i'
            f = flames[i] if i < len(flames) else 1
            fx, fy = ox + x, oy + y - 2
            if f == 1: out[(fx, fy)] = '6'; out[(fx, fy - 1)] = '7'
            elif f == 0.5: out[(fx, fy)] = '6'
            elif f == 's': out[(fx, fy - 1)] = '9'; out[(fx + 1, fy - 3)] = '9'
        for xx in range(3, 14): out[(ox + xx, oy + 14)] = 'j'
        if big: out = over(out, big)
        return out
    tall = (ox + 9, oy + 10)  # the middle candle's wick: the one that flares
    def flare(n, hot):
        f = {}
        for i in range(n):
            f[(tall[0], tall[1] - i)] = '8' if (hot and i < n - 1) else ('7' if i < n // 2 else '6')
            if 0 < i < n - 1 and n > 3: f[(tall[0] - 1, tall[1] - i)] = '6'; f[(tall[0] + 1, tall[1] - i)] = '6'
        return outlined(f) if n > 3 else f
    def wisp(rows_, cx, by, scale_rows=None):
        g = grid_to_px(rows_)
        wd = len(rows_[0])
        return {(x + cx - wd // 2, y + by - len(rows_) + 1): WMAP.get(c, c) for (x, y), c in g.items()}
    small = ["..5..", ".565.", "56765", "57875", ".575.", "..5.."]
    tiny = [".5.", "575", ".5."]
    motes = lambda t: {(round(cage[0] + (tall[0] - cage[0]) * u), round(cage[1] + (tall[1] - 6 - cage[1]) * u + math.sin(u * 3.1) * -6)): '7' if j % 2 else '6'
                       for j, u in enumerate([t - 0.12, t - 0.06, t]) if 0 <= u <= 1}
    lit = recolour(ready, {'y': 'Y', 'Y': 'E', 'o': 'y'}); candle_wake.lit = lit
    glowmotes = lambda i: {(2 + (i * 5 + j * 7) % 18, h - 3 - (j * 4 + i * 3) % 12): '7' if j % 2 else '6' for j in range(6)}
    def sc(m, c, extra=None, ms=150, lab=''):
        b = over(c, m)  # Malrec in front of nothing; the candles are off to his right, never overlapping
        return frame(over(b, extra) if extra else b, pal, ms, lab)
    drift = []
    for i, (cx, ms) in enumerate([(46, 220), (40, 220), (34, 220), (28, 220)]):
        bob = -1 if i % 2 else 0
        trail = {(cx + 6, h - 20 + bob): '6', (cx + 9, h - 18): '7'}
        drift.append(sc(ready, candles([1, 's', 1]), over(wisp(W1 if i % 2 else W0, cx, h - 12 + bob), trail), ms,
                        'It drifts slowly toward him, bobbing (kill, snare or root it)' if i == 0 else ('(shortened here: it takes several seconds in the game)' if i == 2 else '')))
    frs = [sc(ready, candles([1, 1, 1]), None, 500, 'Fighting (as today); candles burning in the sanctum'),
           sc(call, candles([1, 1, 1]), {(cage[0] + 1, cage[1] - 1): '7', (cage[0] - 1, cage[1] - 2): '6'}, 160, 'Hurt by another sixth: he lifts his caged flame, it turns gold: the call'),
           sc(call, candles([1, 1, 1]), motes(0.35), 120, 'Gold motes cross the room to a candle'),
           sc(call, candles([1, 1, 1]), motes(0.75), 120, ''),
           sc(ready, candles([1, None, 1], flare(4, False)), None, 120, 'Its flame stretches up'),
           sc(ready, candles([1, None, 1], flare(7, True)), None, 140, 'Flares white-gold (the candle flares)'),
           sc(ready, candles([1, None, 1]), wisp(small, tall[0], tall[1] - 3), 120, 'Tears free of the wick'),
           sc(ready, candles([1, 's', 1]), wisp(W0, tall[0], tall[1] - 3), 200, 'A candle wisp; the candle left smoking'),
           ] + drift + [
           sc(ready, candles([1, 's', 1]), wisp(small, 20, 14), 120, 'Reaches him and sinks into his chest'),
           sc(ready, candles([1, 0.5, 1]), wisp(tiny, 13, 14), 100, ''),
           sc(lit, candles([1, 0.5, 1]), glowmotes(0), 160, 'His gold trim burns bright: he heals'),
           sc(lit, candles([1, 0.5, 1]), glowmotes(1), 160, ''),
           sc(recolour(ready, {'y': 'Y'}), candles([1, 1, 1]), None, 160, 'Fading; the candle catches again'),
           sc(ready, candles([1, 1, 1]), None, 400, 'Back')]
    return frs

def build():
    S = load(); d = {}
    d['prior_vanish'], d['prior_return'] = prior(S)
    d['bellringer_vanish'], d['bellringer_return'] = bellringer(S)
    d['candle_wake'] = candle_wake(S)
    return d, S

if __name__ == '__main__' and '--game' not in sys.argv:
    from family_anims_draft import sheet
    d, S = build()
    out = os.path.join(ROOT, 'art/drafts/boss-moves-draft1.json')
    json.dump(d, open(out, 'w'), separators=(',', ':'))
    sheet(d, out.replace('.json', '.png'))
    print('wrote', out)

# ---------- into the game (owner OK'd draft 1, Nov 28: "those all look really good") ----------
# python3 tools/boss_moves_draft.py --game  writes BOSS_FX into js/data/sprites.js:
#   BOSS_FX.deaths  frame animations played where the boss stood (js/anim.js 'flip'): prior_vanish, prior_return,
#                   bellringer_vanish, bellringer_return. Empty frames (still water, gone) are dropped: the fade does that.
#   BOSS_FX.casts   Malrec's Candle Wake poses, merged into MOB_CASTS.malrec: wake (the call) and wakeheal (trim burns).
# Frames with their own palettes (the Bellringer going dark) are folded into one palette per animation.
KEYS = 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789' + ''.join(chr(0xC0 + i) for i in range(300))  # one character per colour (the dark fade needs many)

def unify(frs):
    cols, out = {}, []
    for f in frs:
        px = []
        for x, y, c in f['px']:
            col = f['pal'].get(c, '#ff00ff')
            if col not in cols: cols[col] = KEYS[len(cols)]
            px.append([x, y, cols[col]])
        out.append(dict(f, px=px))
    return {k: c for c, k in cols.items()}, out

def game_data():
    from mob_attack_draft import to_pose
    d, S = build(); deaths = {}
    sizes = {'prior': S['MONASTERY_SPR']['prior'], 'bellringer': S['MONASTERY_SPR']['bellringer']}
    for key in ('prior_vanish', 'prior_return', 'bellringer_vanish', 'bellringer_return'):
        rows = sizes[key.split('_')[0]]; w, h = len(rows[0]), len(rows)
        frs = [f for f in d[key] if f['px']]
        frs = frs[1:] if key.endswith('vanish') else frs[:-1]  # vanish: from the moment it starts; return: up to his first real frame
        pal, frs = unify(frs)
        deaths[key] = {'t': [round(f['ms'] / 1000, 3) for f in frs], 'pal': pal, 'f': [to_pose(f, w, h) for f in frs]}
    rows = S['UNDEAD_SPR']['malrec']; w, h = len(rows[0]), len(rows)
    call, pal = candle_wake.call; lit = candle_wake.lit
    glint = lambda i: {(22, 0 - i): '7', (20, 1 + i): '6'}
    def cast(frs):
        p2, frs = unify(frs)
        return {'pal': p2, 'h': [], 'r': [to_pose(f, w, h) for f in frs], 'rt': [round(f['ms'] / 1000, 3) for f in frs]}
    wake = cast([frame(over(call, glint(0)), pal, 180, ''), frame(over(call, glint(1)), pal, 180, ''), frame(call, pal, 140, '')])
    heal = cast([frame(lit, pal, 160, ''), frame(lit, pal, 160, ''), frame(recolour(grid_to_px(rows), {'y': 'Y'}), pal, 160, '')])
    return {'deaths': deaths, 'casts': {'malrec': {'wake': wake, 'wakeheal': heal}}}

if __name__ == '__main__' and '--game' in sys.argv:
    data = game_data()
    block = ('// BOSS_FX (from tools/boss_moves_draft.py --game, owner OK Nov 28): the Prior and the Bellringer vanishing and\n'
             '// coming back (frame animations), Malrec\'s Candle Wake poses (merged into MOB_CASTS.malrec in render.js).\n'
             'const BOSS_FX=' + json.dumps(data, separators=(',', ':')) + ';\n// /BOSS_FX\n')
    p = os.path.join(ROOT, 'js/data/sprites.js'); s = open(p).read()
    a = s.find('// BOSS_FX'); b = s.find('// /BOSS_FX\n')
    s = (s[:a] + block + s[b + len('// /BOSS_FX\n'):]) if a >= 0 and b > a else s.rstrip('\n') + '\n' + block
    open(p, 'w').write(s); print('wrote BOSS_FX into js/data/sprites.js', len(block) // 1024, 'KB')
