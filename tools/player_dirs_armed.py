"""Draft (Art 1, card P8, Dec 14 18:23; owner: "the head turn's great ... let's continue"): the Warrior ARMED in 8
directions, built on the shipped bare views (tools/player_dirs_pilot.py bare_views, in the game since v0.478).
Not in the game. Shows the sword (Zone 1 blue look, upright as today's picture holds it) and the round shield (the
game's off-hand item, look 0) per view, so he can keep facing the way he walks with gear on.

Which hand (one 3D rule, matching today's south-east picture and pilot rounds 1-3): the sword is in the hand on the
viewer's right when he faces you (s, se); it turns with him: far hand facing east (pokes out in front of his chest),
viewer's left from behind (n, ne, nw), near hand facing west, south-west and north-west (drawn in front of the body).
The shield rides the other arm and turns with it: full face front-on (s, se), over his body facing east, a lit sliver
of its face edge-on (ne, sw), its dark back (n small, nw full), only its rim behind him facing west.
Arms: with a sword the hand comes out from the body as today's armed picture does (fist one pixel off the body, the
sword upright from it); the off hand hangs where the shield hangs today (lowest skin pixel on its side).
ROUND 2 (owner, Dec 14 18:27: "looks good until he turns all the way around and then it gets lost in the sauce ...
you're introducing the shield a little too soon. It doesn't always have to be seen ... it can be in front of him ... hidden",
look at pixel art of a sword-and-shield character turning, same size). Research (technique only; images on itch.io /
OpenGameArt are blocked from here, so page text + the classic 16x24 games): small 8-direction knight sheets (16x16-24,
e.g. itch.io 8-direction knight packs, A Link to the Past) carry the shield OUT IN FRONT, toward the way they walk, not
hung on the side; turned away, the body hides it (a sliver of rim at most, often nothing); only the front views show
its full face. Taken: (1) shield in front toward the facing; (2) north / north-west / north-east: hidden behind his body
(north-east keeps one sliver at his far side as he turns); (3) west / south-west: it peeks out ahead of him, partly
hidden. Kept: the sword (upright, as owner OK'd up to the turn), the bodies, colours.
ROUND 3 (owner, Dec 14 18:32: "when he's turning away ... one line of pixels showing us the shield is still there,
because without the shield it's just gone"): from behind (north, north-west) one line of the shield's rim shows past
his side, where his shield arm is (the viewer's right); north-east keeps its sliver.
ROUND 4 (owner's marks on the Art 1 pixel notes page, Dec 14 18:46): the shield always covers the hand (the hand never
shows through it: no dark grip pixel inside the shield); it hangs lower so the hand is in its middle (front face: 2 rows
lower than round 3; edges and rims 3 lower, straight down beside the hand, not up by the head); facing east it sits over
the near hand (not out ahead of it); facing west sword and shield were on the same side: the shield is behind him now,
one line of rim at his back.
ROUND 5 (owner, Dec 14 19:11-19:12: right-handed): rounds 1-4 copied the walking pictures, which v0.330 mirrored
(WALK_FLIP) so they'd face the right way, making every class left-handed while walking (attack poses weren't mirrored,
so the weapon jumped hands when a swing started; card W2). Owner picked right-handed. Round 5 is round 4 mirrored as a
whole set (each view from its mirror view: east from west, south-east from south-west, ...), then re-lit so the light
still comes from the top-left (lit H and dark d swap after the flip). Right-handed: from the front the sword is on the
viewer's left and the shield on the right; facing west the shield is in his near hand, the sword in the far one.
ROUND 6 (owner, Dec 14 19:27-19:28, his mark on east): facing east a right-handed man's right hand is the NEAR one
(our side of his body), so the sword is in that hand, the way the shield sits on his near side facing west. Round 5's
east had the fist reaching out from mid-chest (read as the far hand) and the shield on his back. Now: east = the plain
side body (near arm hanging over the middle), the sword carried lowered in that near hand, tip forward and down (an
upright or raised blade crosses his face; a 45-degree raised try read chunky), drawn in front; the shield on his far arm, only its edge peeking out ahead of his
chest, behind him; nothing on his back.
Run: python3 tools/player_dirs_armed.py [1|2|3|4|5|6] -> docs/media/clips/v0.495-p8a-*.gif (round 1), v0.497-p8a2-*.gif (round 2)"""
import json, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image
import player_dirs_pilot as P

ROOT = P.ROOT
OUT = P.OUT
GROUND, SHADOW = P.GROUND, P.SHADOW


def node(js):
    return json.loads(subprocess.check_output(['node', '-e', js]))


def sword(look=3):
    js = ("const fs=require('fs');const s=fs.readFileSync('%s','utf8');eval(s.replace(/^const /gm,'global.'));"
          "process.stdout.write(JSON.stringify({L:WEAPON_LOOKS.sword[%d],p:Object.assign({k:'#0b0a0f'},WEAPON_PAL.base,"
          "WEAPON_PAL.look[%d]),acc:CLASS_WEAPON.warrior[1]}))") % (os.path.join(ROOT, 'js/data/weapons.js'), look, look)
    d = node(js)
    if look >= 2: d['p']['g'] = d['acc']
    rows, grip = d['L']
    return rows, grip, d['p']


def shield():
    js = ("const fs=require('fs');const s=fs.readFileSync('%s','utf8');eval(s.replace(/^const /gm,'global.'));"
          "process.stdout.write(JSON.stringify(OFFHAND_LOOKS.warrior.looks[0]))") % os.path.join(ROOT, 'js/data/offhands.js')
    return node(js)


SH = shield()            # {g: rows with H = the grip, p: colours}
FACE = SH['g']           # .qpq. / qpqpq / pqbqp / qpqpq / pqHqp / .qpq.
# The shield's other sides (same 6 rows, same grip row 4): its back is dark wood with the strap across (a back view
# hides the boss); edge-on it is 2 px: the lit rim and a sliver of face; from behind him facing west, only the rim.
BACK_FULL = [".qqq.", "qqqqq", "qbbbq", "qqqqq", "qqHqq", ".qqq."]
BACK_SMALL = [".qq.", "qqqq", "qbbq", "qqHq", ".qq."]
SLIVER_R = ["p.", "qp", "qp", "pq", "qH", "p."]    # lit face sliver, on the viewer's right of his arm (ne)
SLIVER_L = [".p", "pq", "pq", "qp", "Hq", ".p"]    # on the viewer's left (sw)
RIM = ["q", "p", "p", "p", "H", "q"]
EDGE3 = ["p", "p", "p", "H"]                      # round 7 east: the shield edge, 4 pixels and it stops (owner 19:39)
SH_PAL = dict(SH['p'], b='#3a3236')


# Armed torsos (rows 7-12): the sword fist out one pixel from the body, as today's armed south-east picture (w['n']).
def armed_s(t):
    t = list(t)
    t[0] = "...ksnnnnNskk.."
    t[1] = "...ksHnnnNsSSk."
    t[2] = "...kxHnnnNxkk.."
    t[3] = "...kSyyyyyk...."
    return t


ARMED_E = ["....kHnsnNkkkk.",   # facing east: the far (sword) arm reaches forward, fist past the chest line, clear of the
           "....kHnsnNssSSk",   # face so the upright blade reads in front of him
           "....kHnxnNkkkk.",
           "....kyySyyk....",
           "....kHnnnNk....",
           "....kHnnNdk...."]
ARMED_W = ["kkkkHnnsnNk....",   # facing west: the near (sword) arm reaches forward on the left
           "kSSssHnsnNk....",
           ".kkkxHnxnNk....",
           "....kyySyyk....",
           "....kHnnnNk....",
           "....kHnnNdk...."]

# Per view: body maker, sword grip (x, y) and layer, shield (grid, anchor (x, y) = where its H sits, layer).
# 'front' = drawn over the body, 'back' = behind it (the body's own pixels win).
def views(w):
    B = P.bare_views(w)
    se_arm = w['n']                                   # today's armed south-east (no shield of its own)
    legs = lambda f: se_arm[f][13:] if f != 's' else se_arm['s'][13:]
    walk = lambda body: {'s': body + se_arm['s'][13:], 'a': body + se_arm['a'][13:], 'b': body + se_arm['b'][13:]}
    V = {}
    V['se'] = {'s': se_arm['s'], 'a': se_arm['a'], 'b': se_arm['b']}
    V['s'] = walk(P.HEAD_S + armed_s(P.BARE_S))
    V['sw'] = {f: P.turn_head(g, 13) for f, g in V['se'].items()}
    n_t = [P.mirror([r])[0] for r in armed_s(P.BARE_S)]       # from behind the sword is on the viewer's left
    V['n'] = walk(P.HEAD_N + n_t)
    ne_t = P.ne_torso(se_arm['s'][7:13])                       # the south-east armed torso turned round
    V['ne'] = walk(P.HEAD_NE2 + ne_t)
    V['nw'] = walk(P.mirror(P.HEAD_NE2) + ne_t)
    E = {'s': P.HEAD_E + ARMED_E + P.LEGS_E, 'a': P.HEAD_E + ARMED_E + P.LEGS_E_STRIDE, 'b': P.HEAD_E + ARMED_E + P.LEGS_E_STRIDE2}
    V['e'] = E
    hw = P.mirror(P.HEAD_E)
    V['w'] = {'s': hw + ARMED_W + P.mirror(P.LEGS_E), 'a': hw + ARMED_W + P.mirror(P.LEGS_E_STRIDE),
              'b': hw + ARMED_W + P.mirror(P.LEGS_E_STRIDE2)}
    GRIP = {'s': ((12, 8), 'back'), 'se': ((12, 8), 'back'), 'sw': ((12, 8), 'front'), 'e': ((13, 8), 'back'),
            'w': ((1, 8), 'front'), 'n': ((2, 8), 'back'), 'ne': ((2, 8), 'back'), 'nw': ((2, 8), 'front')}
    SHIELD = {'s': (FACE, (4, 10), 'front'), 'se': (FACE, (4, 10), 'front'), 'e': (FACE, (7, 10), 'front'),
              'ne': (SLIVER_R, (11, 10), 'front'), 'n': (BACK_SMALL, (10, 10), 'front'), 'nw': (BACK_FULL, (10, 10), 'front'),
              'w': (RIM, (11, 10), 'back'), 'sw': (SLIVER_L, (3, 10), 'back')}
    for k, v in V.items():
        for f, g in v.items():
            assert len(g) == 18 and all(len(r) == 15 for r in g), (k, f, [len(r) for r in g])
    if ROUND >= 2:
        SHIELD = {'s': (FACE, (4, 10), 'front'), 'se': (FACE, (4, 10), 'front'),
                  'e': (FACE, (10, 10), 'front'),        # held out ahead of his chest, toward where he walks
                  'ne': (SLIVER_R, (12, 10), 'back'),    # turning away: only a sliver peeks past his far side
                  'n': None, 'nw': None,                 # his back to you: the body hides it
                  'w': (SLIVER_L, (2, 10), 'back'),      # far arm, held ahead: its edge peeks out in front of him
                  'sw': (FACE, (3, 10), 'back')}         # far arm, ahead and to his side: half its face behind him
    if ROUND >= 3:                                       # owner: never gone, one line of rim past his side from behind
        SHIELD['n'] = (RIM, (12, 10), 'back')
        SHIELD['nw'] = (RIM, (12, 10), 'back')
    if ROUND >= 4:
        SHIELD['e'] = (FACE, (7, 10), 'front')            # over the near hand
        SHIELD['w'] = (RIM, (11, 10), 'back')             # behind him, one line of rim at his back
    if ROUND >= 5:                                        # right-handed: the whole set mirrored, re-lit
        MIR = {'n': 'n', 's': 's', 'e': 'w', 'w': 'e', 'ne': 'nw', 'nw': 'ne', 'se': 'sw', 'sw': 'se'}
        W = len(V['s']['s'][0])
        relit = lambda rows: [''.join({'H': 'd', 'd': 'H'}.get(c, c) for c in r[::-1]) for r in rows]
        V = {d: {f: relit(g) for f, g in V[MIR[d]].items()} for d in V}
        GRIP = {d: ((W - 1 - GRIP[MIR[d]][0][0], GRIP[MIR[d]][0][1]), GRIP[MIR[d]][1]) for d in GRIP}
        SHIELD = {d: (None if not SHIELD[MIR[d]] else
                      ([r[::-1] for r in SHIELD[MIR[d]][0]], (W - 1 - SHIELD[MIR[d]][1][0], SHIELD[MIR[d]][1][1]),
                       SHIELD[MIR[d]][2])) for d in SHIELD}
    if ROUND >= 6:                                        # east: sword in the near hand, shield edge ahead
        V['e'] = {'s': P.HEAD_E + P.BARE_E + P.LEGS_E, 'a': P.HEAD_E + P.BARE_E + P.LEGS_E_STRIDE,
                  'b': P.HEAD_E + P.BARE_E + P.LEGS_E_STRIDE2}
        GRIP['e'] = ((7, 10), 'front')                    # sword held up like every other view (owner 19:37: not lowered)
        SHIELD['e'] = (EDGE3, (11, 10), 'back')           # just a 1-wide, 3-tall edge of the shield ahead of his chest
    return V, GRIP, SHIELD


def compose(rows, pal, view, GRIP, SHIELD, wpn, shd):
    """The body with the sword and/or shield on, as {(x, y): colour} (both layers applied in order: behind first)."""
    srows, sgrip, spal = sword()
    srows = [r for r in srows]
    srows = [r if i != sgrip else r[:len(r) // 2] + 'H' + r[len(r) // 2 + 1:] for i, r in enumerate(srows)]
    # flatten the body to letters once, then stack the items by layer
    cur = {(x + 6, y + 6): pal[c] for y, r in enumerate(rows) for x, c in enumerate(r) if c != '.'}
    items = []
    if wpn:
        g = GRIP[view]; (gx, gy), lay = g[0], g[1]
        items.append((diag_sword(srows, sgrip) if len(g) > 2 else srows, spal, (gx, gy), lay == 'front', 0))
    if shd and SHIELD[view]:
        g, a, lay = SHIELD[view]
        oy = -1 if ROUND < 4 else (1 if len(g[0]) >= 4 else 2)   # full shapes hang 1 lower, edges/rims 2
        items.append((g, SH_PAL, a, lay == 'front', oy))
    for it, ip, a, fr, oy in sorted(items, key=lambda t: t[3]):     # behind-layer items first
        cur = stack(cur, it, ip, a, fr, oy, hole=(ip is not SH_PAL or ROUND < 4))
    return cur


def diag_sword(rows, grip):
    """Facing east the sword is carried lowered in the near hand, tip forward and down (an upright or raised blade
    crosses his face in the side view; owner's round 6 mark). A clean 1:1 diagonal: a 1-px blade with a shade pixel on
    its upper edge, the guard across it just past the fist, the pommel behind the fist. H = the grip (his fist)."""
    pts = {(0, 0): 'H', (-1, -1): 'y', (1, 1): 'y', (2, 0): 'Y', (0, 2): 'Y'}
    for k in range(2, 6):
        pts[(k, k)] = 'l'
        pts[(k + 1, k)] = 'i'
    pts[(6, 6)] = 'l'                                   # tip lands on the ground line, not below the feet
    x0 = min(x for x, _ in pts); y0 = min(y for _, y in pts)
    w = max(x for x, _ in pts) - x0 + 1; h = max(y for _, y in pts) - y0 + 1
    g = [['.'] * w for _ in range(h)]
    for (x, y), ch in pts.items(): g[y - y0][x - x0] = ch
    return [''.join(r) for r in g]


def stack(cur, item, ipal, anchor, front, oy, pad=6, hole=True):
    """hole: the grip pixel shows the body (a fist closing over a sword's grip); a shield (round 4) covers the hand,
    so its grip pixel is painted as the wood around it."""
    hy = next(i for i, r in enumerate(item) if 'H' in r); hx = item[hy].index('H')
    pts = {}
    for y, r in enumerate(item):
        for x, c in enumerate(r):
            if c == '.' or (c == 'H' and hole): continue
            if c == 'H': c = 'q' if 'q' in ipal else c
            pts[(anchor[0] + x - hx + pad, anchor[1] + y - hy + pad + oy)] = ipal[c]
    grip = (anchor[0] + pad, anchor[1] + pad + oy) if hole else None
    ol = {(x + dx, y + dy) for (x, y) in pts for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))} - set(pts) - {grip}
    out = dict(cur)
    if front:
        for q in ol:
            if q not in cur: out[q] = '#0b0a0f'
        out.update(pts)
        if grip and grip in cur: out[grip] = cur[grip]
    else:
        for q in ol:
            if q not in cur: out[q] = '#0b0a0f'
        for q, c in pts.items():
            if q not in cur: out[q] = c
    return out


def hexc(c): return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))


ROUND = int(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1].isdigit() else 7
TAG = {1: 'v0.495-p8a-', 2: 'v0.497-p8a2-', 3: 'v0.498-p8a3-', 4: 'v0.501-p8a4-', 5: 'v0.509-p8a5-', 6:'v0.514-p8a6-', 7:'v0.517-p8a7-'}
ORDER = ['n', 'ne', 'e', 'se', 's', 'sw', 'w', 'nw']


def strip(V, pal, GRIP, SHIELD, f, wpn, shd):
    cw, ch = 27, 30
    im = Image.new('RGB', (cw * 8, ch), GROUND)
    for i, v in enumerate(ORDER):
        pts = compose(V[v][f], pal, v, GRIP, SHIELD, wpn, shd)
        ox = i * cw
        for dx in range(-4, 5): im.putpixel((ox + 6 + 7 + dx, 6 + 17), SHADOW)
        for (x, y), c in pts.items():
            if 0 <= x < cw and 0 <= y < ch: im.putpixel((ox + x, y), hexc(c))
    return im


def main():
    w = P.load(); pal = dict(w['c'])
    rc = node("const fs=require('fs');const s=fs.readFileSync('%s','utf8');"
              "process.stdout.write(JSON.stringify(eval('('+s.match(/const RAG15_COMMON=(\\{[^}]*\\})/)[1]+')')))"
              % os.path.join(ROOT, 'js/data/sprites.js'))
    pal = dict(rc, **pal)
    V, GRIP, SHIELD = views(w)
    for name, wpn, shd in (('both', 1, 1), ('sword', 1, 0), ('shield', 0, 1)):
        fr = [strip(V, pal, GRIP, SHIELD, f, wpn, shd) for f in ('a', 's', 'b', 's')]
        P.save(TAG[ROUND] + 'warrior-%s-walk8.gif' % name, fr, 180, 5)
    tt = []
    for v in ORDER + ORDER:
        pts = compose(V[v]['s'], pal, v, GRIP, SHIELD, 1, 1)
        im = Image.new('RGB', (27, 30), GROUND)
        for dx in range(-4, 5): im.putpixel((13 + dx, 23), SHADOW)
        for (x, y), c in pts.items():
            if 0 <= x < 27 and 0 <= y < 30: im.putpixel((x, y), hexc(c))
        tt.append(im)
    P.save(TAG[ROUND] + 'warrior-turntable.gif', tt, 450, 8)
    json.dump({'V': V, 'GRIP': {k: list(v) for k, v in GRIP.items()}, 'SHIELD': {k: (list(v) if v else None) for k, v in SHIELD.items()}},
              open(os.path.join(P.HERE, 'player_dirs_warrior_armed.json'), 'w'), indent=1)


if __name__ == '__main__' and '--notes' not in sys.argv and '--game' not in sys.argv:
    main()


def notes_pictures(path):
    """Art 1's own Pixel notes page (owner, Dec 14 18:32: "put this into the pixel helper"; one page per lane, like Code's):
    only what Art 1 has open right now, here the armed Warrior (this round) standing and stepping in 8 directions."""
    w = P.load(); pal = dict(w['c'])
    rc = node("const fs=require('fs');const s=fs.readFileSync('%s','utf8');"
              "process.stdout.write(JSON.stringify(eval('('+s.match(/const RAG15_COMMON=(\\{[^}]*\\})/)[1]+')')))"
              % os.path.join(ROOT, 'js/data/sprites.js'))
    pal = dict(rc, **pal)
    V, GRIP, SHIELD = views(w)
    out = []
    letters = 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789'
    for v in ORDER:
        for f, name in (('s', 'stand'), ('a', 'step1'), ('b', 'step2')):
            pts = compose(V[v][f], pal, v, GRIP, SHIELD, 1, 1)
            xs = [x for x, y in pts]; ys = [y for x, y in pts]
            x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
            cols = {}
            rows = []
            for y in range(y0, y1 + 1):
                r = ''
                for x in range(x0, x1 + 1):
                    c = pts.get((x, y))
                    if c is None: r += '.'; continue
                    if c not in cols: cols[c] = letters[len(cols)]
                    r += cols[c]
                rows.append(r)
            out.append({'id': 'player/warrior/%s/%s' % (v, name), 'group': 'Warrior armed, round %d (8 directions)' % ROUND,
                        'rows': rows, 'pal': {k: c for c, k in cols.items()}})
    json.dump(out, open(path, 'w'))
    print(path, len(out), 'pictures')


if __name__ == '__main__' and '--notes' in sys.argv:
    notes_pictures(os.path.join(ROOT, 'tools', 'art1notes', 'pictures.json'))


# ---------- In the game (Art 1, Dec 14; owner approved round 7 at 19:57) ----------
# The shield's side views for each off-hand look (js/data/offhands.js looks 0-3): look 0 = the approved wood forms; the
# better shields keep the same shapes with their own iron band (x) and rim (r). H = the grip (painted as wood).
def side_forms(form):
    out = []
    for look in range(4):
        g = [list(r) for r in form]; hy = next(i for i, r in enumerate(form) if 'H' in r)
        band = hy - 2                                        # the band sits two rows above the grip, as on the face
        for y, r in enumerate(g):
            for x, c in enumerate(r):
                if c == '.' or c == 'H': continue
                if look >= 2 and (x == 0 or r[x - 1] == '.'): r[x] = 'r'    # iron rim on the outer column
                if look >= 1 and y == band: r[x] = 'x'
        out.append([''.join(r) for r in g])
    return out


def game_armed():
    """Adds the armed set to js/data/player_dirs.js as PLAYER_DIRS.warrior.arm (drawn by js/render.js p8Img):
    V = body per view and frame, w = sword grip [x, y, 1 = in front of the body], o = shield [side, x, y, front, drop],
    sh = the side forms per shield look ('face' = the look's own picture from js/data/offhands.js)."""
    V, GRIP, SHIELD = views(P.load())
    names = []; sh = {}; o = {}
    for v, (g, a, lay) in SHIELD.items():
        if g == FACE: k = 'face'
        else:
            k = next((n for n, f in names if f == g), None)
            if not k: k = ['rim', 'sliver', 'edge'][[len(g[0]) == 1 and len(g) == 6, len(g[0]) == 2, len(g) == 4].index(True)]; names.append((k, g)); sh[k] = side_forms(g)
        o[v] = [k, a[0], a[1], int(lay == 'front'), 1 if len(g[0]) >= 4 else 2]
    arm = {'V': V, 'w': {v: [g[0][0], g[0][1], int(g[1] == 'front')] for v, g in GRIP.items()}, 'o': o, 'sh': sh}
    p = os.path.join(ROOT, 'js', 'data', 'player_dirs.js'); s = open(p).read()
    head, body = s.split('const PLAYER_DIRS=', 1); d = json.loads(body.rstrip().rstrip(';')); arm.update({k: x for k, x in d['warrior'].get('arm', {}).items() if k == 'sw'}); d['warrior']['arm'] = arm   # keep the swing
    head = head.replace('Pilot: the Warrior, unarmed.', "Pilot: the Warrior,\n// unarmed (the 8 views) and armed (arm: V bodies, w sword grip, o shield spot, sh shield sides; tools/player_dirs_armed.py --game).")
    open(p, 'w').write(head + 'const PLAYER_DIRS=' + json.dumps(d, separators=(',', ':')) + ';\n'); print(p, len(json.dumps(d)) // 1024, 'KB')


if __name__ == '__main__' and '--game' in sys.argv:
    game_armed()
