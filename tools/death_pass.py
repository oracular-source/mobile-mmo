"""Enemy deaths pass (Art lane, Nov 28; owner: "Gnawbone is too big to flip over. Maybe he falls down and his tail unwinds
and he drops the bone. Do a pass on natural animations for them too.").
Big creatures no longer flip belly-up: they slump with weight. Their legs fold under, the body sags onto the ground and the
head droops last, all drawn from the standing picture the game shows (every pixel kept; rows are only removed from inside a
column, never scaled). Old Gnawbone also lets go of his bone (it drops, bounces and rolls a little) while his curled tail
unwinds and goes limp. Small critters (grave, tunnel and crypt rats, mire beetles) keep their quick flip.
It also sets how long every family's body lies there before it fades (hold) and how long the fade takes (fade), so bodies
no longer blink out at once.
Run from the repo root: python3 tools/death_pass.py   (rewrites only the MOB_POSES._deaths entries listed in OWN, and the
hold/fade of the ones in LIE, in js/data/sprites.js; safe to re-run after a merge). Needs Playwright + Chrome (it reads the
standing pictures straight from the game, so it always starts from what you see)."""
import asyncio, json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SPR = os.path.join(ROOT, 'js/data/sprites.js')
K = '#0b0a0f'   # outline

# ---------- the standing pictures, read from the game itself ----------
def standing():
    from playwright.async_api import async_playwright
    JS = '''()=>{const o={};Object.keys(TYPES).forEach(t=>{const k=TYPES[t].img,im=IMG[k];if(!im||o[k])return;const c=document.createElement('canvas');
      c.width=im.w;c.height=im.h;const g=c.getContext('2d');g.drawImage(im.c,0,0);const d=g.getImageData(0,0,im.w,im.h).data,px={};
      for(let y=0;y<im.h;y++)for(let x=0;x<im.w;x++){const i=(y*im.w+x)*4;if(d[i+3])px[x+','+y]='#'+[d[i],d[i+1],d[i+2]].map(v=>v.toString(16).padStart(2,'0')).join('')}
      o[k]={w:im.w,h:im.h,px:px}});return o}'''
    async def go():
        async with async_playwright() as p:
            b = await p.chromium.launch(executable_path='/usr/bin/google-chrome'); pg = await b.new_page()
            await pg.goto('file://' + ROOT + '/index.html?debug&film'); await pg.wait_for_timeout(1500)
            r = await pg.evaluate(JS); await b.close(); return r
    r = asyncio.run(go())
    return {k: {'w': v['w'], 'h': v['h'], 'px': {tuple(map(int, p.split(','))): c for p, c in v['px'].items()}} for k, v in r.items()}

# ---------- pixel helpers: px = {(x, y): '#rrggbb'}, y = 0 at the top of the standing picture, its feet on row h-1 ----------
def mv(px, dx, dy): return {(x + dx, y + dy): c for (x, y), c in px.items()}
def merge(*ls):
    o = {}
    for l in ls: o.update(l)
    return o
def pick(px, f): return {p: c for p, c in px.items() if f(*p)}
def recol(px, m): return {p: m.get(c, c) for p, c in px.items()}
def outlined(core):
    o = dict(core)
    for (x, y) in core:
        for n in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if n not in o: o[n] = K
    return o
def drop_rows(px, rows):
    """A body folding down: delete whole rows, everything above them comes down (the feet stay on the ground)."""
    o = {}
    for (x, y), c in px.items():
        if y in rows: continue
        o[(x, y + sum(1 for r in rows if r > y))] = c
    return o
def slump(px, d, prio):
    """Sag column by column: column x loses d(x) of the rows in prio (inside its body, never its top or bottom pixel), and
    what was above comes down. The same rows go in neighbouring columns, so stripes and outlines stay lined up."""
    cols = {}
    for (x, y), c in px.items(): cols.setdefault(x, {})[y] = c
    o = {}
    for x, col in cols.items():
        ys = sorted(col); n = d(x); gone = []
        if n > 0 and len(ys) > 2:
            for r in prio:
                if len(gone) >= n: break
                if ys[0] < r < ys[-1]: gone.append(r)
        for y, c in col.items():
            if y in gone: continue
            o[(x, y + sum(1 for r in gone if r > y))] = c
    return o
def ramp(x0, x1, a, b):
    """d(x): a before x0, b after x1, a straight slope between."""
    return lambda x: a if x <= x0 else b if x >= x1 else round(a + (b - a) * (x - x0) / (x1 - x0))
def line(a, b):
    (x0, y0), (x1, y1) = a, b; n = max(abs(x1 - x0), abs(y1 - y0), 1)
    return [(round(x0 + (x1 - x0) * i / n), round(y0 + (y1 - y0) * i / n)) for i in range(n + 1)]
def path(pts):
    o = []
    for a, b in zip(pts, pts[1:]):
        for p in line(a, b):
            if not o or o[-1] != p: o.append(p)
    return o

# ---------- game format ----------
CH = 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789'
def to_game(frames, w, h, hold=0, fade=0):
    """frames = [(px, seconds)] -> a MOB_POSES._deaths entry, each frame lined up on the standing picture (ax, by)."""
    cols = []
    for px, _ in frames:
        for c in px.values():
            if c not in cols: cols.append(c)
    key = {c: CH[i] for i, c in enumerate(cols)}
    out = {'t': [round(s, 3) for _, s in frames], 'pal': {key[c]: c for c in cols}, 'f': []}
    for px, _ in frames:
        x0 = min(x for x, _ in px); x1 = max(x for x, _ in px); y0 = min(y for _, y in px); y1 = max(max(y for _, y in px), h - 1)
        rows = [''.join(key[px[(x, y)]] if (x, y) in px else '.' for x in range(x0, x1 + 1)) for y in range(y0, y1 + 1)]
        out['f'].append({'rows': rows, 'ax': (w >> 1) - x0, 'by': y1 - (h - 1)})
    if hold: out['hold'] = hold
    if fade: out['fade'] = fade
    return out

# ===================== Old Gnawbone =====================
def gnaw(I):
    """He sags, legs fold, he slumps onto his belly with his head down; the bone drops out of his curled tail, bounces and
    rolls a hand's width; the tail uncurls in three steps and lies limp along the ground; one last twitch of the tail tip."""
    S = I['gnaw']; base = S['px']; h = S['h']
    TAIL = {'#8a5a56', '#8a5232', '#8a8a92'}; BONE = {'#a89e88', '#ece4d0'}
    rear = pick(base, lambda x, y: x <= 9 and y >= 14 and (x <= 7 or base[(x, y)] in TAIL))
    body = {p: c for p, c in base.items() if p not in rear}
    for y in range(15, 21):   # close the rump where the tail came out
        if (9, y) not in body and (10, y) in body: body[(9, y)] = K
    # The bone: two knobs and a shaft (the tail wrapped its middle; fill it with bone).
    bcore = {p: c for p, c in base.items() if p[0] <= 5 and c in BONE}; bcore[(3, 16)] = '#ece4d0'
    bone = outlined(bcore)                       # rows 14..18 with its outline; resting it bottom row = h-1
    rest = (h - 1) - 18
    tailc = '#8a5a56'; tip = '#8a8a92'
    def tail(pts):
        core = {p: tailc for p in path(pts)}; core[pts[-1]] = tip
        return outlined(core)
    eye = {'#ff2a20': '#352a24'}
    legs = [21, 22]
    # Owner (Nov 28): "the head shouldn't get shrunken in so much, it doesn't read. I like how the rest of the body fades
    # down." So the head is cut out and moves as one piece (full size, eye shut at the end); only the body sags, and the
    # head comes down with the neck until his chin rests on the ground.
    isHead = lambda x, y: x >= 32 and y <= 15
    head = pick(body, isHead); torso = {p: c for p, c in body.items() if not isHead(*p)}
    P = [12, 10, 14, 8, 11, 9, 13, 7]
    def pose(drop, a, n, hdy, shut=False, x0=14):
        """drop: leg rows folded away; the body sags a..n rows (n at the neck, x=31); the head comes down hdy."""
        t = slump(drop_rows(torso, drop), ramp(x0, 31, a, n), P)
        hd = mv(head, 0, len(drop) + hdy)
        px = merge(t, hd)
        return recol(px, eye) if shut else px
    # lying on his side: his feet stick out from under the belly toward you (drawn first, so the body covers their roots)
    feet = lambda n: merge(outlined({(14, 22 + n): '#b07a76', (15, 22 + n): '#b07a76', (16, 22 + n): '#b07a76'}), outlined({(31, 22 + n): '#b07a76', (32, 22 + n): '#b07a76', (33, 21 + n): '#b07a76'}))
    hit = pose([], 0, 0, 1, x0=28)                       # the blow lands: head dips
    sag1 = pose([22], 0, 1, 1, x0=28)
    down = pose(legs, 0, 2, 3, x0=26)
    flat = merge(feet(1), pose(legs, 1, 4, 5, True))   # chin on the ground (row 15 + 2 + 5 = the ground row)
    flat2 = merge(feet(1), pose(legs, 2, 5, 5, True))  # the body settles a row more; the head stays put on the ground
    breath = merge(feet(1), pose(legs, 1, 5, 5, True))
    # tail: root at the rump (moves down with him); curled -> loosening -> straight -> limp on the ground
    t1 = tail([(9, 20), (6, 20), (4, 19), (3, 18), (4, 17)])
    t2 = tail([(9, 21), (6, 21), (3, 21), (1, 20), (0, 19)])
    t3 = tail([(9, 21), (5, 20), (2, 20), (-1, 19), (-3, 18)])
    t4 = tail([(9, 21), (6, 20), (2, 20), (-2, 20), (-4, 19)])
    t4b = tail([(9, 21), (6, 20), (2, 20), (-2, 19), (-4, 18)])
    B = lambda dx, dy: mv(bone, dx, dy)
    fr = [
        (merge(rear, hit), 0.10),                                                          # the blow lands: head dips
        (merge(t1, B(0, 2), sag1), 0.10),                                                 # legs buckle, the tail lets go
        (merge(t1, B(0, rest), down), 0.10),                                              # the bone hits the ground
        (merge(t2, B(-1, rest - 1), flat), 0.12),                                         # he slumps; bone bounces
        (merge(t3, B(-2, rest + 2), flat2), 0.14),                                        # the tail straightens; bone rolls
        (merge(t4, B(-3, rest + 3), flat2), 0.14),                                        # toward you, clear of the tail
        (merge(t4, B(-3, rest + 3), flat2), 0.4),                                         # still
        (merge(t4b, B(-3, rest + 3), breath), 0.12),                                      # a last breath, the tail tip twitches
        (merge(t4, B(-3, rest + 3), flat2), 0.9),                                         # lies there
    ]
    return to_game(fr, S['w'], h, fade=0.7)

# ===================== big rats (big tunnel rat, the Pale Rat) =====================
def bigrat(I, k):
    """Same slump, smaller: legs fold, belly on the ground, head down, eye shut, the tail sags to the floor; a hind-leg
    twitch, then still."""
    S = I[k]; base = S['px']; h = S['h']
    eyecol = [c for c in set(base.values()) if c.startswith('#ff')]
    eye = {c: '#3a302a' for c in eyecol}
    tail = pick(base, lambda x, y: x <= 5 and 5 <= y <= 8)
    body = {p: c for p, c in base.items() if p not in tail}
    def tailsag(px, n):   # the tip lies lower than the root
        return {(x, y + min(n, round(n * (5 - x) / 5 + 0.3))): c for (x, y), c in px.items()}
    legs = [10, 11, 12]
    sag = slump(drop_rows(body, [12]), ramp(20, 25, 0, 1), [6])
    down = slump(drop_rows(body, [11, 12]), ramp(18, 25, 0, 1), [6, 4])
    flat = recol(slump(drop_rows(body, legs), ramp(10, 25, 0, 2), [6, 4, 5]), eye)
    kick = merge(flat, {(9, 12): K, (8, 12): K, (9, 11): '#c98a86'})   # a hind foot pokes out once
    fr = [
        (merge(tail, slump(body, ramp(20, 25, 0, 1), [6])), 0.09),
        (merge(tailsag(mv(tail, 0, 1), 1), sag), 0.09),
        (merge(tailsag(mv(tail, 0, 2), 2), down), 0.10),
        (merge(tailsag(mv(tail, 0, 3), 3), flat), 0.35),
        (merge(tailsag(mv(tail, 0, 3), 3), kick), 0.10),
        (merge(tailsag(mv(tail, 0, 3), 3), flat), 0.6),
    ]
    return to_game(fr, S['w'], h, fade=0.6)

# ===================== Ironshell (the big shelled beetle) =====================
def ironshell(I):
    """His legs give and splay out to the sides, the heavy shell drops flat onto the ground with a bump, the head sinks to
    the floor and the feelers go limp. No flip: he is too heavy."""
    S = I['ironshell']; base = S['px']; h = S['h']
    eye = {'#ff3b30': '#2a2a34'}
    head = pick(base, lambda x, y: x >= 24 and y <= 11)
    shell = {p: c for p, c in base.items() if p not in head}
    legs = [13, 14, 15, 16]
    upper = pick(shell, lambda x, y: y < 13)
    leg_px = pick(shell, lambda x, y: y >= 13)
    def splay(n):   # each leg slides outward from the middle by n, and down with the shell
        return {(x + (n if x >= 12 else -n), y): c for (x, y), c in leg_px.items()}
    def head_at(dy, droop=0, shut=False):
        hp = head
        if droop:   # the feelers (above row 4) hang lower than the jaws
            hp = {(x, y + (droop if y < 5 else 0)): c for (x, y), c in hp.items()}
        hp = mv(hp, 0, dy)
        return recol(hp, eye) if shut else hp
    stub = lambda x, y: outlined({(x, y): '#2a2a34', (x + 1, y): '#2a2a34'})
    fr = [
        (merge(splay(0), mv(upper, 0, 0), head_at(-1)), 0.10),                                       # recoils
        (merge(drop_rows(merge(splay(1), upper), [13]), head_at(1)), 0.10),                         # legs bend out
        (merge(drop_rows(merge(splay(2), upper), [13, 14]), head_at(3)), 0.10),
        (merge(stub(2, 17), stub(19, 17), mv(upper, 0, 4), head_at(4, 1, True)), 0.10),            # shell drops flat
        (merge(stub(2, 17), stub(19, 17), mv(upper, 0, 3), head_at(4, 2, True)), 0.06),            # a little bump
        (merge(stub(2, 17), stub(19, 17), mv(upper, 0, 4), head_at(5, 3, True)), 1.1),             # feelers limp
    ]
    return to_game(fr, S['w'], h, fade=0.7)


# ===================== wolves (blight wolf, Old Scar, Greyfang) =====================
def shear(px, off, ylim):
    """Lean the head down: every pixel of column x at or above row ylim moves down off(x) rows as one piece (a lean, not
    a squash: no row is removed, nothing is scaled). What sits below ylim stays where it was."""
    o = {p: c for p, c in px.items() if not (p[1] <= ylim and off(p[0]))}
    for (x, y), c in px.items():
        if y <= ylim and off(x): o[(x, y + off(x))] = c
    return o
def edit(px, ch):
    o = dict(px)
    for p, c in ch.items():
        if c is None: o.pop(p, None)
        else: o[p] = c
    return o
# Closing the mouth (owner, Nov 28: Greyfang and Old Scar "close his mouth, rest his face on the ground"): the lower jaw
# comes up under the snout, the red and the teeth go, a dark lip line is left.
G_SHUT = {**{(x, 7): '#aeb4be' for x in range(33, 39)}, (39, 7): K, (40, 7): None,
          (30, 8): '#6c7280', **{(x, 8): K for x in range(31, 37)}, (37, 8): None,
          (31, 9): '#aeb4be', (32, 9): '#aeb4be', (33, 9): '#6c7280', (34, 9): K, (35, 9): None, (36, 9): None}
# The blight wolf's mouth shuts the same way (owner, Nov 29: "close the mouth like Old Scar"): his snout is drawn one
# pixel longer on the top row, so the same lip line sits one pixel further right there.
W_SHUT = {(23, 5): '#7d8086', (24, 5): '#7d8086', (25, 5): K, (26, 5): None,
          (23, 6): K, (24, 6): K, (25, 6): None, (22, 7): '#55585f', (23, 7): K, (24, 7): None}
S_SHUT = {(22, 5): '#726c66', (23, 5): '#726c66', (24, 5): '#726c66', (25, 5): K,
          (23, 6): K, (24, 6): K, (25, 6): None, (22, 7): '#45413d', (23, 7): K, (24, 7): None}
WOLVES = {   # legs: leg rows top..bottom; keep: x at or left of it stays with the body (the tail); fold: rows dropped in
             # the first two frames; ylim/x0/x1/n: the head lean (0 at x0, n rows at x1 and beyond); feet: where the paws
             # poke out under the lying body; eye: open -> shut colours; shut: the closed mouth
    'wolf':     dict(legs=(9, 13), keep=5, fold=([10, 11], [9, 10, 11, 12]), ylim=7, x0=17, x1=20, n=1, feet=(8, 16),
                     paw='#3e4046', eye={'#ff3b30': '#3e4046'}, shut=W_SHUT),
    'oldscar':  dict(legs=(9, 13), keep=5, fold=([10, 11], [9, 10, 11, 12]), ylim=7, x0=17, x1=20, n=1, feet=(8, 16),
                     paw='#33302d', eye={'#c8c4bc': '#45413d'}, shut=S_SHUT),
    'greyfang': dict(legs=(15, 20), keep=4, fold=([16, 17], [15, 16, 17, 18]), ylim=12, x0=22, x1=28, n=3, feet=(7, 20),
                     paw='#4e5360', eye={'#9fe8ff': '#4e5360'}, shut=G_SHUT),
}
def wolf(I, k):
    """Owner (Nov 28) on the old one: "it almost looks like it's getting cut in half". Now the body stays one piece: the
    legs fold away under it (leg rows only), the whole body comes down onto the ground together, and the head leans down
    until the face rests on the ground, eye shut (and for Greyfang and Old Scar the mouth closes). The paws poke out one
    row under the belly, toward you."""
    S = I[k]; base = S['px']; h = S['h']; W = WOLVES[k]; l0, l1 = W['legs']
    off = lambda n: (lambda x: 0 if x <= W['x0'] else n if x >= W['x1'] else round(n * (x - W['x0']) / (W['x1'] - W['x0'])))
    upper = pick(base, lambda x, y: y < l0 or (x <= W['keep'] and y <= l0))   # the body and the tail
    legs = {p: c for p, c in base.items() if p not in upper}
    allrows = list(range(l0, l1 + 1))
    def fold(rows): return merge(drop_rows(legs, rows), mv(upper, 0, len(rows)))   # the body comes down whole (the tail too)
    paws = lambda: merge(*[outlined({(fx + i, h): W['paw'] for i in range(3)}) for fx in W['feet']])
    shutp = lambda px: edit(px, W['shut']) if W['shut'] else px
    eye = lambda px: recol(px, W['eye'])
    lie = lambda n, mouth=True: merge(paws(), mv(shear(eye(shutp(upper) if mouth else upper), off(n), W['ylim']), 0, len(allrows)))
    fr = [
        (fold(W['fold'][0]), 0.09),                                                    # legs buckle
        (shear(fold(W['fold'][1]), off(max(1, W['n'] // 3)), W['ylim'] + len(W['fold'][1])), 0.08),   # down on its knees, head sinking
        (lie(max(1, W['n'] - 1), False), 0.11),                                        # body hits the ground
        (lie(W['n']), 0.22),                                                           # face on the ground, mouth shut
    ]
    return to_game(fr, S['w'], h)

# ===================== boar: fix the hind-quarter pop =====================
def boar_fix(D):
    """Owner (Nov 28): "something happens to a couple of pixels on its rear when it dies"; then (Nov 29) the hoof that
    replaced it ("the brown pixels under the rump") still read as a glitch: "remove them; the feet just go away". So the
    third frame is gone: the legs fold away (frames 1-2) and the boar lies there; the lying frame takes the dropped frame's
    time, so the death runs as long as before. (Everything else on the boar was approved, so the rest is kept as it was.)"""
    E = json.loads(json.dumps(D['boar'])); F = E['f']; T = E['t']
    if len(F) == 4:   # the old twitch/hoof frame is still there: drop it (a second run finds 3 frames and leaves them be)
        T[3] = round(T[2] + T[3], 3); del F[2]; del T[2]
    return E

# How long each family's body lies there (seconds added to its last frame) and how long it fades. Small critters go
# quickly; the big and the named lie a while. (The deaths in OWN set their own.)
LIE = {'rat': (0.25, 0.35), 'crat': (0.25, 0.35), 'trat': (0.25, 0.35), 'beetle': (0.3, 0.4),
       'boar': (0.9, 0.6), 'wolf': (0.8, 0.6), 'oldscar': (1.0, 0.6), 'greyfang': (1.2, 0.7),
       'bride': (0, 0.3), 'malrec': (0.6, 0.8)}
for c in ('zealot', 'ashcaller', 'chanter', 'mender', 'deacon', 'summoner', 'acolyte'):
    LIE[c] = (0.3, 0.5)

def main():
    I = standing()
    OWN = {'gnaw': gnaw(I), 'brat': bigrat(I, 'brat'), 'palerat': bigrat(I, 'palerat'), 'ironshell': ironshell(I),
           'wolf': wolf(I, 'wolf'), 'oldscar': wolf(I, 'oldscar'), 'greyfang': wolf(I, 'greyfang')}
    s = open(SPR).read(); a = s.index('const MOB_POSES=') + len('const MOB_POSES='); b = s.index(';\n// /MOB_POSES')
    P = json.loads(s[a:b]); D = P['_deaths']
    D.update(OWN)
    D['boar'] = boar_fix(D); OWN['boar'] = D['boar']
    for k, (hold, fade) in LIE.items():
        for v in (k, k + '_2', k + '_3'):
            if v in D:
                D[v].pop('hold', None); D[v].pop('fade', None)
                if hold: D[v]['hold'] = hold
                if fade: D[v]['fade'] = fade
    open(SPR, 'w').write(s[:a] + json.dumps(P, separators=(',', ':')) + s[b:])
    print('wrote deaths:', ', '.join(OWN), '| hold/fade:', ', '.join(LIE))
    if '--sheet' in sys.argv: sheet(I, OWN)

def sheet(I, OWN):
    """Quick check picture: every frame of each new death on grass, x6 (out: /tmp/wt-deaths/pass_<type>.png)."""
    from PIL import Image
    for k, D in OWN.items():
        S = I[k]; W = S['w'] + 20; H = S['h'] + 10; G = H - 6
        im = Image.new('RGB', ((W + 1) * len(D['f']), H), (85, 112, 74))
        for i, f in enumerate(D['f']):
            ox = i * (W + 1) + 10 + (S['w'] >> 1) - f['ax']; oy = G + 1 - len(f['rows']) + f['by']
            for y, r in enumerate(f['rows']):
                for x, ch in enumerate(r):
                    if ch != '.' and 0 <= ox + x < im.width and 0 <= oy + y < H: im.putpixel((ox + x, oy + y), tuple(int(D['pal'][ch][j:j + 2], 16) for j in (1, 3, 5)))
        im.resize((im.width * 6, im.height * 6), Image.NEAREST).save('/tmp/wt2-deaths/pass_' + k + '.png')

if __name__ == '__main__':
    main()
