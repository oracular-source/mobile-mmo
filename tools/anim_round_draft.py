"""Animation lane, round of drafts (Nov 28): three parts reviewed together on the working showcase (owner: "do as much
as you can at once, show me rough drafts before shipping"). Looks only; nothing here is loaded by the game.

  part 1 gaps    : wolf death (blight wolf, Old Scar, Greyfang), Old Gnawbone death, Weeping Bride attack and death,
                   Brother Malrec's staff strike and death, the Drowned Prior's lantern bash, the Bellringer's clapper slam
  part 2 big hits: enemy wind-ups that show how big the hit will be (normal / big / biggest side by side)
  part 3 named   : Weeping Bride's Wail, the Pale Rat's call for help, Ironshell tucking into his shell, Old Scar's rend

Run:  python3 tools/anim_round_draft.py  ->  docs/media/clips/v0.204-draft-anim-*.gif  (+ prints the clip list)
Drawn from the live sprites (js/data/sprites.js), never rotated or shrunk; true timings; enlarged 5x nearest-pixel.
Rules kept: physical attacks (effects only for spell-like things), rigid things stay straight, mouths red inside,
deaths short, no names over heads, no white flash on hits.
"""
import json, math, os, random, subprocess
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'docs/media/clips')
SCALE = 5
GROUND = (85, 112, 74)      # plain grass, like the character review clips
GROUND2 = (76, 101, 66)

def load():
    js = r"""const fs=require('fs');const src=fs.readFileSync(process.argv[1],'utf8');
const o=new Function(src+';return {SPR,PAL,REDO_SPR,REDO_PAL,UNDEAD_SPR,UNDEAD_PAL,WOLF_SPR,WOLF_PAL,MONASTERY_SPR,MONASTERY_PAL,MOB_POSES}')();
process.stdout.write(JSON.stringify(o));"""
    out = subprocess.run(['node', '-e', js, os.path.join(ROOT, 'js/data/sprites.js')], capture_output=True, text=True, check=True)
    return json.loads(out.stdout)

S = load()
P = S['MOB_POSES']

# ---------- pixels: dict (x, y) -> '#rrggbb'; y = 0 is the ground line, sprites stand on it (bottom row at y = -1) ----------
def G(rows, pal, ox=0, by=0):
    h = len(rows)
    return {(x + ox, y - h + by): pal.get(c, '#ff00ff') for y, r in enumerate(rows) for x, c in enumerate(r) if c != '.'}

def mv(px, dx, dy): return {(x + dx, y + dy): c for (x, y), c in px.items()}
def merge(*layers):
    o = {}
    for l in layers: o.update(l)
    return o
def split(px, f):
    a = {p: c for p, c in px.items() if f(*p)}; return a, {p: c for p, c in px.items() if p not in a}
def clip(px, y0=0): return {(x, y): c for (x, y), c in px.items() if y < y0}

def rgb(h): return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
def hexc(t): return '#%02x%02x%02x' % tuple(max(0, min(255, int(round(v)))) for v in t)
def mix(a, b, t):
    A, B = rgb(a), rgb(b); return hexc([A[i] + (B[i] - A[i]) * t for i in range(3)])
GHEX = hexc(GROUND)
def fade(px, t): return {p: mix(c, GHEX, t) for p, c in px.items()}
def tint(px, cols, to, t): return {p: (mix(c, to, t) if c in cols else c) for p, c in px.items()}
def recol(px, m): return {p: m.get(c, c) for p, c in px.items()}

def outlined(core, k='#0b0a0f'):
    o = dict(core)
    for (x, y) in core:
        for n in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if n not in core and n not in o: o[n] = k
    return o

def line(a, b):
    (x0, y0), (x1, y1) = a, b; n = max(abs(x1 - x0), abs(y1 - y0), 1)
    return [(round(x0 + (x1 - x0) * i / n), round(y0 + (y1 - y0) * i / n)) for i in range(n + 1)]

def ring(cx, cy, r, col, squash=0.55, gaps=0):
    o = {}
    for i in range(int(r * 7) + 6):
        a = 2 * math.pi * i / (int(r * 7) + 6)
        if gaps and (i // 2) % gaps == 0: continue
        o[(round(cx + r * math.cos(a)), round(cy + r * math.sin(a) * squash))] = col
    return o

def arcs(cx, cy, r, col, side=1, spread=0.9):
    """Sound lines: a short arc on one side of a mouth."""
    o = {}
    for i in range(-3, 4):
        a = i * spread / 3
        o[(round(cx + side * r * math.cos(a)), round(cy + r * math.sin(a)))] = col
    return o

def star(x, y, col, big=False):
    o = {(x, y): col, (x + 1, y): col, (x - 1, y): col, (x, y + 1): col, (x, y - 1): col}
    if big: o.update({(x + 2, y): col, (x - 2, y): col, (x, y + 2): col, (x, y - 2): col})
    return o

def dots(seed, n, x0, x1, y0, y1, cols):
    r = random.Random(seed); return {(r.randint(x0, x1), r.randint(y0, y1)): r.choice(cols) for _ in range(n)}

def drop_rows(rows, idx):
    """Delete rows (a body folding down); pad at the top so the feet stay on the ground."""
    keep = [r for i, r in enumerate(rows) if i not in idx]
    return ['.' * len(rows[0])] * (len(rows) - len(keep)) + keep

def trim(rows):
    while rows and set(rows[0]) <= {'.'}: rows = rows[1:]
    return rows

# ---------- the stand-in player who takes the hits ----------
_pl = json.load(open(os.path.join(ROOT, 'art/drafts/family-anims-draft1.json')))['player']
_ph = max(y for _, y, _ in _pl['px']) + 1; _pw = max(x for x, _, _ in _pl['px']) + 1
def player_at(x):  # mirrored to face the mob on its left
    return {(x + _pw - 1 - px, py - _ph): _pl['pal'][c] for px, py, c in _pl['px']}

# ---------- clips ----------
CLIPS = []
def clip_add(name, title, tag, note, tracks, target=None, pad=6, part=''):
    CLIPS.append(dict(name=name, title=title, tag=tag, note=note, tracks=tracks, target=target, pad=pad, part=part))

def timeline(tracks):
    """Several animations side by side, each looping on its own clock inside one loop as long as the longest:
    returns [(px, ms)] with a new frame whenever any track changes. A shorter track holds its last frame."""
    total = max(sum(ms for _, ms in t) for t in tracks)
    cuts = {0, total}
    for t in tracks:
        acc = 0
        for _, ms in t: acc += ms; cuts.add(min(acc, total))
    cuts = sorted(cuts); out = []
    for a, b in zip(cuts, cuts[1:]):
        px = {}
        for t in tracks:
            acc = 0; cur = t[-1][0]
            for f, ms in t:
                if a < acc + ms: cur = f; break
                acc += ms
            px.update(cur)
        out.append((px, b - a))
    return out

def render(c):
    frames = timeline(c['tracks'])
    if c['target'] is not None:
        tgt = player_at(c['target']); frames = [(merge(tgt, f), ms) for f, ms in frames]
    xs = [x for f, _ in frames for x, _ in f]; ys = [y for f, _ in frames for _, y in f]
    pad = c['pad']; x0, x1, y0 = min(xs) - pad, max(xs) + pad, min(ys) - pad
    W, H = x1 - x0 + 1, 0 - y0 + 5
    W += W % 2; ims = []
    for f, ms in frames:
        im = Image.new('RGB', (W, H), GROUND); pxs = im.load()
        for x in range(W):                                   # a faint ground line so feet read as standing
            if (x // 3) % 3 == 0: pxs[x, H - 4] = GROUND2
        sh = {(x, 1) for (x, y) in f if y == -1}
        for (x, _) in sh:
            if 0 <= x - x0 < W: pxs[x - x0, H - 4] = (60, 80, 54)
        for (x, y), col in f.items():
            X, Y = x - x0, y - y0
            if 0 <= X < W and 0 <= Y < H: pxs[X, Y] = rgb(col)
        im = im.resize((W * SCALE, H * SCALE), Image.NEAREST)
        ims.append((im.convert('P', palette=Image.ADAPTIVE, colors=255, dither=Image.Dither.NONE), max(20, int(ms // 10) * 10)))
    path = os.path.join(OUT, 'v0.204-draft-anim-' + c['name'] + '.gif')
    ims[0][0].save(path, save_all=True, append_images=[i for i, _ in ims[1:]], duration=[d for _, d in ims], loop=0, disposal=1, optimize=False)
    return os.path.basename(path), sum(d for _, d in ims)

KO = '#0b0a0f'
DUST = ['#8a7f70', '#6e6458', '#a39a88']

# ===================== part 1: the gaps =====================
def wolf_death(rows, pal, leg0, headx, eye='e', shut='#3e4046', name='wolf'):
    """Yelp hop, legs fold under, lies flat, head drops, gone. Feet stay on the ground."""
    n = len(rows); legs = list(range(leg0, n - 1))
    base = G(rows, pal)
    head = lambda px, d: merge(*[{(x, y + (d if x >= headx else 0)): c} for (x, y), c in px.items()])
    shut_eye = lambda px: {p: (shut if c == pal[eye] else c) for p, c in px.items()}
    hop = head(mv(base, -1, -2), -1)
    half = G(drop_rows(rows, legs[:len(legs) // 2]), pal)
    flat = shut_eye(G(drop_rows(rows, legs), pal))
    flop = shut_eye(head(G(drop_rows(rows, legs), pal), 1))
    return [(base, 300), (hop, 90), (half, 80), (flat, 110), (flop, 220), (fade(flop, 0.45), 80), (fade(flop, 0.8), 70), ({}, 350)]

W = S['REDO_SPR']['wolf']; WP = S['REDO_PAL']['wolf']
clip_add('wolf-death', 'Blight wolf death', 'Draft: animation', 'Yelps and hops, legs fold under, drops flat, the head flops, eyes shut, gone. Old Scar uses it in his colours.',
         [wolf_death(W, WP, 9, 15)], part='1')
GF = S['WOLF_SPR']['greyfang']; GFP = P['greyfang']['pal']
clip_add('greyfang-death', 'Greyfang death', 'Draft: animation', "The same wolf death at Greyfang's size: the big frame folds down, head last.",
         [wolf_death(GF, GFP, 14, 24, eye='m', shut='#4e5360')], part='1')

def gnaw_death():
    rows = trim(S['SPR']['gnaw']); pal = P['gnaw']['pal']
    base = G(rows, pal)
    bw = {pal['W'], pal['w']}
    bone = outlined({p: c for p, c in base.items() if p[0] <= 7 and c in bw})   # the bone tied to his tail
    hop = mv(base, 0, -2)
    half = G([r for i, r in enumerate(rows) if i % 2 == 0], pal)       # mid-roll: squashed
    flip = G(list(reversed(rows)), pal)
    fbody = {p: c for p, c in flip.items() if not (p[0] <= 7 and c in bw)}
    lb = {(x - 3, y - max(yy for (_, yy) in bone) - 1): c for (x, y), c in bone.items()}   # bone lying on the floor
    kick = lambda px, d: {(x + (d if y <= -18 else 0), y): c for (x, y), c in px.items()}
    lb2 = mv(lb, -2, 0)
    return [(base, 300), (hop, 100), (half, 70), (merge(kick(fbody, 0), lb), 120), (merge(kick(fbody, 1), lb2), 90),
            (merge(kick(fbody, -1), lb2), 90), (fade(merge(fbody, lb2), 0.5), 60), (fade(merge(fbody, lb2), 0.85), 60), ({}, 350)]
clip_add('gnaw-death', 'Old Gnawbone death', 'Draft: animation', "The rat death at his size: hop, roll belly-up, kick twice, gone. The bone on his tail snaps loose and clatters away as he flips.",
         [gnaw_death()], part='1')

BR = S['REDO_SPR']['bride']; BRP = S['REDO_PAL']['bride']
def bride_arms(px, lh, rh, col='#e8e8f0'):
    """Two thin pale arms from her shoulders to hands (2x2), outlined."""
    core = {}
    for a, b in (((4, -13), lh), ((13, -13), rh)):
        for p in line(a, b): core[p] = '#b8b8c8'
        for dx in (0, 1):
            for dy in (0, 1): core[(b[0] + dx, b[1] + dy)] = col
    o = dict(px); o.update({p: c for p, c in outlined(core).items() if p not in px or c != KO})
    return o
def bride_attack():
    base = G(BR, BRP)
    tell = bride_arms(mv(base, -1, -1), (0, -20), (16, -21))
    rake = merge(mv(base, 3, 0), *[{p: '#d0ccd8'} for i in range(3) for p in line((18 + i * 2, -19 + i), (23 + i * 2, -9 + i))])
    rake = bride_arms(rake, (19, -15), (21, -12))
    hit = bride_arms(mv(base, 3, 0), (21, -12), (21, -9))
    rec = bride_arms(mv(base, 1, 0), (16, -11), (17, -9))
    return [(base, 450), (tell, 320), (rake, 60), (hit, 150), (rec, 120), (base, 300)]
clip_add('bride-attack', 'Weeping Bride attack', 'Draft: animation', 'Rises a little and lifts both pale hands (the tell), then rakes down at you with her nails, three thin scratches, and draws back.',
         [bride_attack()], target=24, part='1')

def bride_death():
    base = G(BR, BRP)
    up = lambda px: {(x, y - (1 if y < -14 else 0)): c for (x, y), c in px.items()}
    flinch = up(mv(base, -1, 0))
    kneel = G(drop_rows(BR, [13, 14]), BRP)
    out = [(base, 300), (flinch, 120), (kneel, 140)]
    for i, s in enumerate((3, 6, 10, 15)):
        mist = dots(40 + i, 6 + i * 2, -1, 18, -8 - s - i * 2, -2, ['#d0ccd8', '#b8b8c8', '#e8e8f0'])
        out.append((merge(clip(mv(kneel, 0, s)), mist), 110))
    out += [(dots(50, 10, 0, 18, -16, -6, ['#d0ccd8', '#b8b8c8']), 140), (fade(dots(51, 6, 2, 16, -22, -12, ['#d0ccd8']), 0.5), 120), ({}, 350)]
    return out
clip_add('bride-death', 'Weeping Bride death', 'Draft: animation', 'Flinches back, sinks to her knees, then slips down into the grave dirt while pale mist rises off her and thins away.',
         [bride_death()], part='1')

MR = S['UNDEAD_SPR']['malrec']; MRP = S['UNDEAD_PAL']['malrec']
FLAME = {MRP['f'], MRP['F']}
def malrec_attack():
    base = G(MR, MRP); staff, body = split(base, lambda x, y: x >= 18)
    lift = merge(body, tint(mv(staff, 0, -3), FLAME, '#fff0c0', 0.5))
    smear = merge(body, mv(staff, 3, -1), {(x + 2, y): '#cfc0b0' for (x, y) in mv(staff, 0, -3) if (x + y) % 3 == 0 and x == 20})
    hit = merge(body, mv(staff, 3, 0), dots(3, 7, 19, 26, -3, -1, DUST), dots(4, 5, 20, 26, -28, -22, ['#ff8a3c', '#ffd070']))
    rec = merge(body, mv(staff, 1, 0))
    return [(base, 450), (lift, 360), (smear, 60), (hit, 180), (rec, 140), (base, 300)]
clip_add('malrec-attack', 'Brother Malrec staff strike', 'Draft: animation', 'Lifts his staff straight up, the caged flame brightening (the tell), and drives it down in front of him: dust at the foot, embers shaken out of the cage. The staff never bends or tilts.',
         [malrec_attack()], target=30, part='1')

def staff_fallen(ang, foot=(21, -1), length=26):
    """His staff falling over as one rigid line, foot planted: 0 = upright, 90 = flat on the floor."""
    a = math.radians(ang); tip = (round(foot[0] + length * math.sin(a)), round(foot[1] - length * math.cos(a)))
    pts = line(foot, tip); core = {p: MRP['s'] for p in pts}
    core.update({p: MRP['F'] for p in pts[-3:]})
    return outlined(core)
def malrec_death():
    base = G(MR, MRP); staff, body = split(base, lambda x, y: x >= 18)
    out = [(base, 400), (merge(mv(body, -1, 0), mv(staff, 1, 0)), 160)]
    body_only = lambda px: outlined({p: c for p, c in px.items() if p[0] < 17 and c != KO})
    kneel = body_only(G(drop_rows(MR, [19, 20, 21]), MRP))
    slump = body_only(G(drop_rows(MR, [15, 16, 17, 18, 19, 20, 21]), MRP))
    out += [(merge(kneel, staff_fallen(25)), 160), (merge(kneel, staff_fallen(55)), 120), (merge(slump, staff_fallen(90)), 220)]
    for i, s in enumerate((3, 6, 9)):
        emb = dots(70 + i, 6, 0, 16, -16 - i * 3, -4, ['#ff8a3c', '#ffd070', '#7a5a1a'])
        out.append((merge(clip(mv(slump, 0, s)), staff_fallen(90), emb), 150))
    heap = clip(mv(slump, 0, 10))
    smoke = staff_fallen(90); smoke = {p: ('#6a6670' if c == MRP['F'] else c) for p, c in smoke.items()}
    out += [(merge(heap, smoke, dots(80, 3, 44, 48, -6, -2, ['#6a6670'])), 400), (fade(merge(heap, smoke), 0.5), 120), (fade(merge(heap, smoke), 0.85), 120), ({}, 400)]
    return out
clip_add('malrec-death', 'Brother Malrec death', 'Draft: boss move', 'The last boss goes down slowly: staggers, his staff tips over stiff and hits the floor, he sinks to his knees and folds into his robe while embers lift off him, then the staff flame goes out in a curl of smoke.',
         [malrec_death()], part='1')

PR = S['MONASTERY_SPR']['prior']; PRP = S['MONASTERY_PAL']['prior']
def prior_attack():
    base = G(PR, PRP); lan, body = split(base, lambda x, y: x >= 20 and y >= -16)
    glow = {PRP['G'], PRP['x']}
    lift = merge(body, tint(mv(lan, 0, -4), glow, '#e4fff4', 0.6))
    smear = merge(body, mv(lan, 3, -2), {p: '#4f8796' for p in line((24, -18), (28, -12))})
    hit = merge(body, mv(lan, 4, 0), dots(9, 8, 24, 31, -12, -2, [PRP['b'], PRP['B'], '#d8f0e8']))
    rec = merge(body, mv(lan, 1, 0), dots(10, 3, 24, 29, -4, -1, [PRP['b']]))
    return [(base, 450), (lift, 380), (smear, 60), (hit, 170), (rec, 140), (base, 300)]
clip_add('prior-attack', 'Drowned Prior lantern bash', 'Draft: animation', "Hoists his lantern (the light inside brightens: the tell), swings it into you and the sea water in it slops out in drips. A plain bash: his Grasp stays the spell.",
         [prior_attack()], target=31, part='1')

BL = S['MONASTERY_SPR']['bellringer']; BLP = S['MONASTERY_PAL']['bellringer']
def bell_attack():
    base = G(BL, BLP); cl, body = split(base, lambda x, y: (y < -16 and x >= 16) or (y >= -16 and x >= 19))
    lift = merge(body, mv(cl, 0, -4))
    smear = merge(body, mv(cl, 2, -2), {(x, y): '#8a8a94' for (x, y) in line((23, -33), (23, -27))})
    hit = merge(body, mv(cl, 2, 0), dots(11, 9, 18, 28, -3, -1, DUST), {(29, -2): DUST[0], (17, -2): DUST[1]})
    rec = merge(body, mv(cl, 1, 0))
    return [(base, 450), (lift, 420), (smear, 60), (hit, 200), (rec, 150), (base, 300)]
clip_add('bellringer-attack', 'Bellringer clapper slam', 'Draft: animation', 'Heaves the clapper straight up (the tell) and slams it down in front of him, upright the whole way, with a puff of dust. No sound rings: those stay for his Toll.',
         [bell_attack()], target=30, part='1')

# ===================== part 2: big hits =====================
def pose_px(name, state):
    p = P[name]; s = p[state]; return G(s['rows'], p['pal'], -s['ax'], s.get('by', 0))
def big_hit(name, base_rows, base_pal, edge, glint_at, tier, hit_bits):
    """One swing at a hit size: tier 0 plain, 1 big (the edge gleams on the wind-up), 2 biggest (gleams white-gold,
    a flash just before it lands, a bigger impact). Same timing as today except the biggest's 60 ms flash."""
    p = P[name]; t = [int(v * 1000) for v in p['t']]
    pal = p['pal']; ecol = {pal[c] for c in edge if c in pal}
    wind, smear, hit, rec = (pose_px(name, s) for s in ('wind', 'smear', 'hit', 'rec'))
    w0 = len(base_rows[0]) // 2
    idle = G(base_rows, base_pal, -w0)
    tip = glint_at(wind)
    if tier == 1:
        wind = merge(tint(wind, ecol, '#ffffff', 0.45), star(*tip, '#fff6d8'))
        smear = tint(smear, ecol, '#ffffff', 0.3)
    if tier == 2:
        wind = merge(tint(wind, ecol, '#fff6d8', 0.75), star(*tip, '#fff6d8', True))
        flash = merge(tint(pose_px(name, 'wind'), ecol, '#ffffff', 1.0), star(*tip, '#ffffff', True), star(tip[0], tip[1], '#ffe08a'))
        smear = tint(smear, ecol, '#fff6d8', 0.55)
        hit = merge(hit, hit_bits)
    fr = [(idle, 500), (wind, t[0])] + ([(flash, 60)] if tier == 2 else []) + [(smear, t[1]), (hit, t[2]), (rec, t[3]), (idle, 400)]
    return fr
def topmost(cols):
    def f(px):
        cand = [(y, x) for (x, y), c in px.items() if c in cols] or [(min(y for _, y in px), 0)]
        y, x = min(cand); return (x, y)
    return f
def side_by_side(tracks, gap):
    return [[(mv(f, i * gap, 0), ms) for f, ms in tr] for i, tr in enumerate(tracks)]
def pips(n, x, y): return {(x + i * 3, y): '#e0c070' for i in range(n)}

SK = S['UNDEAD_SPR']['skel']; SKP = S['UNDEAD_PAL']['skel']
skc = topmost({P['skel']['pal']['G'], P['skel']['pal']['g']})
sk_imp = merge(ring(14, -10, 4, '#e4dccb', 0.9, gaps=2), dots(5, 6, 10, 18, -4, -1, DUST))
tr = side_by_side([big_hit('skel', SK, SKP, 'Gg', skc, i, sk_imp) for i in range(3)], 34)
tr = [[(merge(f, pips(i + 1, i * 34 - 3, -32)), ms) for f, ms in t] for i, t in enumerate(tr)]
clip_add('bighit-skeleton', 'Big hits: skeleton', 'Draft: animation', 'Left to right: a normal hit (plain, as today), a big hit (the blade gleams as it winds up) and the biggest (gleams white-gold, flashes just before it lands, a ring of dust on impact). Gold dots over each = hit size.',
         tr, part='2')

KG = S['UNDEAD_SPR']['king']; KGP = S['UNDEAD_PAL']['king']
kgc = topmost({P['boss1']['pal']['G'], P['boss1']['pal']['g']})
kg_imp = merge(ring(16, -2, 6, '#c4c6cc', 0.4, gaps=2), dots(6, 10, 9, 24, -5, -1, DUST))
tr = side_by_side([big_hit('boss1', KG, KGP, 'Gg', kgc, i, kg_imp) for i in range(3)], 46)
tr = [[(merge(f, pips(i + 1, i * 46 - 3, -46)), ms) for f, ms in t] for i, t in enumerate(tr)]
clip_add('bighit-king', 'Big hits: Skeleton King', 'Draft: animation', 'His overhead swing at the three sizes. The biggest flashes at the top of the swing and throws a wider ring of dust where the blade bites the floor.',
         tr, part='2')

wpc = P['wolf']['pal']
def wolf_glint(px):
    eye = [(x, y) for (x, y), c in px.items() if c == wpc['e']]; return eye[0] if eye else (8, -10)
wf_imp = dots(7, 5, 12, 18, -8, -3, ['#e8e2d4', '#ffffff'])
def wolf_big(i):
    fr = big_hit('wolf', W, WP, 'we', wolf_glint, i, wf_imp)
    return fr
tr = side_by_side([wolf_big(i) for i in range(3)], 32)
tr = [[(merge(f, pips(i + 1, i * 32 - 3, -18)), ms) for f, ms in t] for i, t in enumerate(tr)]
clip_add('bighit-wolf', 'Big hits: wolf', 'Draft: animation', "For biters the tell is in the face: on a big bite the eye glints and the teeth catch the light on the crouch; the biggest flashes and the snap throws a few pale flecks.",
         tr, part='2')

# ===================== part 3: named signature moves =====================
def bride_wail():
    base = G(BR, BRP)
    back = {(x - (1 if y < -14 else 0), y - (1 if y < -14 else 0)): c for (x, y), c in base.items()}
    def hands(n, x):
        o = dots(90 + x, 4, x - 2, x + 3, -2, -1, ['#3a3727', '#5a5040'])
        core = {}
        for i in range(n): core[(x, -1 - i)] = '#6e6a60'
        if n >= 2: core.update({(x - 1, -1 - n): '#a09cb0', (x + 1, -1 - n): '#a09cb0', (x, -2 - n): '#a09cb0'})
        o.update(outlined(core)); return o
    out = [(base, 400), (back, 220)]
    for i in range(5):
        sh = mv(back, 1 if i % 2 else -1, 0)
        rings = merge(*[ring(7, -16, r, '#cfc8e8' if j == 0 else '#9a94b8', 0.7, gaps=2) for j, r in enumerate((4 + i * 2, 8 + i * 2)) if r < 18])
        out.append((merge(sh, rings, hands(min(i, 3), 24), hands(min(max(i - 1, 0), 3), -7)), 150))
    out += [(merge(base, hands(3, 24), hands(3, -7)), 400), (base, 300)]
    return out
clip_add('named-bride-wail', "Weeping Bride's Wail", 'Draft: boss move', "Her move at half health (today: text and a burst). She throws her head back and wails, shaking, pale rings rolling off her, while hands claw up out of the dirt on both sides where the dead rise. Looks only.",
         [bride_wail()], part='3')

PRR = S['REDO_SPR']['palerat']; PRP2 = S['REDO_PAL']['palerat']
def pale_call():
    rows = PRR; base = G(rows, PRP2); w = len(rows[0])
    rear = lambda d: {(x, y - (round((x - w * 0.45) * d / (w * 0.55)) if x > w * 0.45 else 0)): c for (x, y), c in base.items()}
    r1, r2 = rear(3), rear(5)
    mx = max(x for x, _ in r2); my = min(y for (x, y) in r2 if x >= mx - 2)
    out = [(base, 400), (r1, 120)]
    for i in range(4):
        out.append((merge(mv(r2, 0, -(i % 2)), arcs(mx + 2, my + 1, 3 + i % 2 * 2, '#ece6e0'), arcs(mx + 2, my + 1, 6 + i % 2 * 2, '#c8c0b8')), 140))
    turned = {(w - 1 - x, y): c for (x, y), c in base.items()}       # turns tail (mirrored) and runs off for help
    out += [(r1, 90), (turned, 70)] + [(mv(turned, -6 * k, 0), 70) for k in range(1, 6)] + [({}, 300)]
    return out
clip_add('named-pale-rat-call', "The Pale Rat's call for help", 'Draft: boss move', "At low health it runs off for help (today you only see it flee). Now it rears up and squeals two thin shrieks, sound lines off its snout, then turns tail and dashes off. Looks only.",
         [pale_call()], part='3')

IS = S['REDO_SPR']['ironshell']; ISP = S['REDO_PAL']['ironshell']
def iron_tuck():
    rows = IS; n = len(rows); w = len(rows[0]); base = G(rows, ISP)
    legless = G(drop_rows(rows, [n - 3, n - 2]), ISP)
    head_x = int(w * 0.72)
    tuck = {p: c for p, c in legless.items() if p[0] < head_x}
    tuck = outlined({p: c for p, c in tuck.items() if c != KO})
    tink = merge(star(head_x - 3, -10, '#ffffff'), {(head_x + 1, -12): '#fff6d8', (head_x, -8): '#fff6d8'})
    out = [(base, 400), (G(drop_rows(rows, [n - 3]), ISP), 80), (tuck, 120), (merge(tuck, tink), 90), (mv(tuck, 1, 0), 90), (mv(tuck, -1, 0), 90),
           (tuck, 260), (G(drop_rows(rows, [n - 3]), ISP), 90), (base, 400)]
    return out
clip_add('named-ironshell-tuck', 'Ironshell tucks into his shell', 'Draft: animation', "Ties a look to his rule (your direct hits glance off, damage over time gets through): when a hit glances he pulls his head and legs in, the hit pings off with a spark, he rocks, then pokes back out. Looks only.",
         [iron_tuck()], target=None, part='3')

OS = S['REDO_SPR']['oldscar']; OSP = S['REDO_PAL']['oldscar']
def scar_rend():
    p = P['oldscar']; t = [int(v * 1000) for v in p['t']]
    wind, smear, hit, rec = (pose_px('oldscar', s) for s in ('wind', 'smear', 'hit', 'rec'))
    idle = G(OS, OSP, -len(OS[0]) // 2)
    shake = lambda d: {(x, y + (d if x >= 3 else 0)): c for (x, y), c in hit.items()}
    tear = lambda s: dots(s, 3, 10, 15, -9, -4, ['#7a1a22', '#8f2630'])
    return [(idle, 450), (wind, t[0]), (smear, t[1]), (hit, 110), (merge(shake(-1), tear(1)), 80), (merge(shake(1), tear(2)), 80),
            (merge(shake(-1), tear(3)), 80), (shake(0), 90), (rec, t[3] + 60), (idle, 400)]
clip_add('named-oldscar-rend', "Old Scar's rend", 'Draft: animation', "His own bite: he clamps on and shakes his head side to side three times before letting go, a few dark flecks. Could be looks only (an every-third-bite variant) or a real move with a small bleed: your call.",
         [scar_rend()], target=17, part='3')

# ---------- write ----------
<<<<<<< HEAD
if __name__ == '__main__' and '--game' not in __import__('sys').argv:
=======
if __name__ == '__main__':
>>>>>>> 8b44aed (Horses draft 1: new horses, saddle and riders on the working showcase (tools/horse_draft.py))
    os.makedirs(OUT, exist_ok=True)
    res = []
    for c in CLIPS:
        f, ms = render(c); res.append((c, f)); print(f, ms, 'ms')
    json.dump([{'file': f, 'title': c['title'], 'tag': c['tag'], 'note': c['note'], 'part': c['part']} for c, f in res],
              open('/tmp/rd/clips.json', 'w'), indent=1)
<<<<<<< HEAD

# ===================== game export (owner OK'd all of it, Nov 28: "yes to all") =====================
# python3 tools/mob_attack_draft.py --game merges the attacks and deaths below into MOB_POSES (game_data);
# python3 tools/anim_round_draft.py --game writes ROUND_FX (the named moves as cast frames, Old Scar's rend, which
# pixels gleam on a big hit) into js/data/sprites.js. Frames are converted from (x, y = ground 0) hex pixels to rows.
CHARS = 'abcdefghijlmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789@$%&*+=?!<>~^'
def to_game(frames, w, h):
    """[(px, ms)] -> ({'px': [[x, y, char]], 'ms'}, pal) with one palette for the whole animation ('k' is black)."""
    cols = sorted({c for f, _ in frames for c in f.values()} - {KO})
    pal = {'k': KO}; pal.update({CHARS[i]: c for i, c in enumerate(cols)}); inv = {v: k for k, v in pal.items()}
    return [{'px': [[x, y + h, inv[c]] for (x, y), c in f.items()], 'ms': ms} for f, ms in frames], pal

def anim_set(frames, rows, to_pose):
    w, h = len(rows[0]), len(rows); fr, pal = to_game(frames, w, h)
    return [to_pose(f, w, h) for f in fr], [round(f['ms'] / 1000, 3) for f in fr], pal

def game_data(to_pose):
    poses, deaths = {}, {}
    for name, frames, rows in (('bride', bride_attack(), BR), ('malrec', malrec_attack(), MR), ('prior', prior_attack(), PR), ('bellringer', bell_attack(), BL)):
        f, t, pal = anim_set(frames[1:5], rows, to_pose)
        poses[name] = {'t': t, 'pal': pal, 'wind': f[0], 'smear': f[1], 'hit': f[2], 'rec': f[3]}
    OSR = S['REDO_SPR']['oldscar']
    gn = trim(S['SPR']['gnaw'])
    for name, frames, rows in (('wolf', wolf_death(W, WP, 9, 15)[1:5], W), ('oldscar', wolf_death(OSR, S['REDO_PAL']['oldscar'], 9, 15)[1:5], OSR),
                               ('greyfang', wolf_death(GF, GFP, 14, 24, eye='m', shut='#4e5360')[1:5], GF), ('gnaw', gnaw_death()[1:6], gn),
                               ('bride', bride_death()[1:8], BR), ('malrec', malrec_death()[1:9], MR)):
        f, t, pal = anim_set(frames, rows, to_pose)
        deaths[name] = {'t': t, 'pal': pal, 'f': f}
    return poses, deaths

def write_round_fx():
    from mob_attack_draft import to_pose
    casts = {}
    for img, kind, frames, rows in (('bride', 'squeal', bride_wail()[1:-1], BR), ('palerat', 'call', pale_call()[1:6], PRR),
                                    ('ironshell', 'tuck', iron_tuck()[1:-1], IS)):
        f, t, pal = anim_set(frames, rows, to_pose)
        casts[img] = {kind: {'pal': pal, 'h': [], 'r': f, 'rt': t}}
    rend = [(mv(fr, len(OS[0]) // 2, 0), ms) for fr, ms in scar_rend()[2:9]]; f, t, pal = anim_set(rend, OS, to_pose)
    # anim_set lines frames up on the standing sprite's middle; the rend frames came from MOB_POSES (already centred)
    data = {'casts': casts, 'rend': {'oldscar': {'pal': pal, 'f': f, 't': t}},
            }
    block = ('// ROUND_FX (from tools/anim_round_draft.py --game, owner OK\'d all, Nov 28): the named moves as cast frames (the\n'
             '// Weeping Bride\'s Wail, the Pale Rat\'s call, Ironshell tucking in), Old Scar\'s rend, and which pose colours gleam on a big hit.\n'
             'const ROUND_FX=' + json.dumps(data, separators=(',', ':')) + ';\n// /ROUND_FX\n')
    p = os.path.join(ROOT, 'js/data/sprites.js'); s = open(p).read()
    a = s.find('// ROUND_FX'); b = s.find('// /ROUND_FX\n')
    s = (s[:a] + block + s[b + len('// /ROUND_FX\n'):]) if a >= 0 and b > a else s.rstrip('\n') + '\n' + block
    open(p, 'w').write(s); print('wrote ROUND_FX', len(block) // 1024, 'KB')

if __name__ == '__main__' and '--game' in __import__('sys').argv:
    write_round_fx()
=======
>>>>>>> 8b44aed (Horses draft 1: new horses, saddle and riders on the working showcase (tools/horse_draft.py))
