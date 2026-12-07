"""Draft (Art 1, Dec 6, wolf pilot): the blight wolf's and Old Scar's bite seen from the FRONT ('s': target below, he
bites toward the camera) and from the BACK ('n': target above, he bites away from us). Not in the game.
Same four beats as the side bite (MOB_POSES wolf): wind (coil), smear (lunge, jaws gaping), hit (jaws clamped on the
target), rec (settling back). Drawn by hand at real size in the PALS letters of tools/ns_wolves.py; outline() adds
the black edge. Fill grids are 13 wide (the 11-wide stand with a free column each side for braced paws), so the centre
column (6) lines up with the stand's (5) + 1. Feet on the bottom row.
python3 tools/dir_wolf_atk.py  -> /tmp/wp/atk/bites-<mob>.gif (side bite | front bite | back bite)
import dir_wolf_atk; dir_wolf_atk.ATK['wolf']['s']['smear'] -> rows with the outline"""
import os, sys, re, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ns_wolves as W

DIAG = {}

def g(lines):
    w = len(lines[0])
    for l in lines: assert len(l) == w, (l, len(l), w)
    return list(lines)

# ---------------------------------------------------------------------------------------------------------------------
# FRONT ('s'). Stand for comparison (shifted one column right):
#   ...A.....A... / ...Aa...aA... / ..AdaAAAadA.. / ..aAAAAAAAa.. / .dadeAAAedad. / .dd.daAad.dd. / ..BA.aAa.Ad.. ...
# wind: the head drops two rows between shoulders that hunch up beside it, ears pinned flat back (short, out to the
#   sides), eyes narrowed, the jaw just parting (a red line under the nose), front legs bent (a row shorter).
# smear: the head comes at us: wider skull and muzzle, eyes further apart, jaws gaping down (upper fangs, the red mouth,
#   lower fangs), front paws braced a pixel out to each side, hind legs planted.
# hit: jaws clamped shut (one row of interlocked white teeth), the head at its lowest and widest, shoulders behind it.
# rec: the jaw closing back to the stand's bared-teeth face, ears coming up, legs back under him.
# ---------------------------------------------------------------------------------------------------------------------
S_WIND = g([
    "...dAAAAAd...",
    ".ddAaaaaaAdd.",
    ".BdaAdAdAadd.",
    ".bdAAAAAAAdd.",
    ".dadeAAAedad.",
    "..dddaAaddd..",
    "...dAaAaAd...",
    "...dkNNNkd...",
    "...dkrrrkd...",
    "...DawAwaD...",
    "...DaD.aDD...",
    "...Dad.adD...",
    "....aa.aa....",
])
S_SMEAR = g([
    "..d.......d..",
    ".dAa.....aAd.",
    ".BAaAAAAAaAd.",
    ".baAAAAAAAad.",
    "dadeAAAAAedad",
    "dd.daAAAad.dd",
    ".dA.kNNNk.Ad.",
    ".dAkwrrrwkAd.",
    ".dAkrrrrrkAd.",
    "..dkrrrrrkd..",
    "..dkwrrrwkd..",
    "..DakkkkkaD..",
    "..Da.....aD..",
    "..Dad...daD..",
    "..ad.....da..",
    "..aa.....aa..",
])
S_HIT = g([
    "..d.......d..",
    ".dAa.....aAd.",
    ".BAaAAAAAaAd.",
    ".baAAAAAAAad.",
    ".daAAAAAAAad.",
    "dadeAAAAAedad",
    "dd.daAAAad.dd",
    ".dA.kNNNk.Ad.",
    ".dAkwwwwwkAd.",
    "..dkkkkkkkd..",
    "..DdaAAAadD..",
    "..Dad...daD..",
    "..ad.....da..",
    "..aa.....aa..",
])
S_REC = g([
    "...A.....A...",
    "...Aa...aA...",
    "..AdaAAAadA..",
    "..aAAAAAAAa..",
    ".dadeAAAedad.",
    ".dd.daAad.dd.",
    "..BA.aAa.Ad..",
    "..bAkNNNkAd..",
    "...dAkrkAd...",
    "...daAwAad...",
    "...DaD.aDD...",
    "...Dad.adD...",
    "...ad...ad...",
    "...aa...aa...",
])

# ---------------------------------------------------------------------------------------------------------------------
# BACK ('n'). Stand for comparison (shifted one column right): ears / back of head / nape / shoulders / back / rump /
# tail between the thighs. We never see the mouth, so the bite reads through the body:
# wind: rump drops and the hind legs crouch (a row shorter, thighs wider), the shoulders hunch into two humps and the
#   head dips between them, ears pinned flat (two short tips lying back), the tail low and tucked.
# smear: head and shoulders thrust up past the top of the body on a stretched neck (two rows taller), ears flat, the
#   tips of the open jaws (a dark gap with a fang each side) just showing above the skull; tail streams straight down.
# hit: the head at its highest, the jaws snapped shut (one white tooth row as the closed jaw's edge); tail still down.
# rec: settling: head back at the stand height, ears coming up, rump up, tail swinging back to centre.
# ---------------------------------------------------------------------------------------------------------------------
N_WIND = g([
    "..dA.....Ad..",
    "..daAaAaAad..",
    "..daAAAAAad..",
    "..daadAdaad..",
    ".ddaAAAAAadd.",
    ".daaAAAAABbd.",
    ".daaaAAAaabd.",
    ".daAAadaAAad.",
    ".dAAAkdkAAAd.",
    ".daaakdkaaad.",
    ".ddd..D..ddd.",
    ".aad.....daa.",
    ".aaa.....aaa.",
])
N_SMEAR = g([
    ".....aNa.....",
    "....waAaw....",
    "..AdaAAAadA..",
    "...dAAAAAd...",
    "....dAAAd....",
    "...dAAAAAd...",
    "..daAAAAAad..",
    "..daaAAABbd..",
    "..daaAAAaad..",
    "..daAadaAad..",
    "..dAAkdkAAd..",
    "..daakdkaad..",
    "..dd..a..dd..",
    "..ad..d..da..",
    "..aa..D..aa..",
])
N_HIT = g([
    ".....aNa.....",
    ".....dwd.....",
    "....daAad....",
    "..AdaAAAadA..",
    "...dAAAAAd...",
    "....dAAAd....",
    "...dAAAAAd...",
    "..daAAAAAad..",
    "..daaAAABbd..",
    "..daaAAAaad..",
    "..daAadaAad..",
    "..dAAkdkAAd..",
    "..daakdkaad..",
    "..dd..a..dd..",
    "..ad..d..da..",
    "..aa..D..aa..",
])
N_REC = g([
    "...a.....a...",
    "...AA...AA...",
    "...aAAAAAa...",
    "....dAAAd....",
    "...dAAAAAd...",
    "..daAAAAAad..",
    "..daaAAABbd..",
    "..daaAAAaad..",
    "..daAadaAad..",
    "..dAAkdkAAd..",
    "..daakdkaad..",
    "..dd..a..dd..",
    "..ad...d.da..",
    "..ad...D.da..",
    "..aa.....aa..",
])

FRONT = {'wind': S_WIND, 'smear': S_SMEAR, 'hit': S_HIT, 'rec': S_REC}
BACK = {'wind': N_WIND, 'smear': N_SMEAR, 'hit': N_HIT, 'rec': N_REC}

# Old Scar: brown palette, no blight (the B/b shoulder patch goes back to fur), and his right-side marks: from the front
# (our left) the milky eye G with the scar S through it and the notched ear; from behind (our right) the notched ear and
# the flank scar. Coordinates are fill (x, y) per frame.
def scar_front(rows, eye, ear):
    """eye: (x, y) of his right eye (our left); ear: (x, y) of that ear's tip, removed (or None if pinned)."""
    m = {}
    x, y = eye
    m[(x, y)] = 'G'; m[(x, y - 1)] = 'S'; m[(x, y + 1)] = 'S'
    if ear: m[ear] = '.'
    out = W.mark(rows, m)
    return [r.replace('B', 'd').replace('b', 'd') for r in out]

def scar_back(rows, ear, scar):
    m = {p: 'S' for p in scar}
    if ear: m[ear] = '.'
    out = W.mark(rows, m)
    return [r.replace('B', 'a').replace('b', 'a') for r in out]

OS_FRONT = {
    'wind': scar_front(S_WIND, (4, 4), None),
    'smear': scar_front(S_SMEAR, (3, 4), (2, 0)),
    'hit': scar_front(S_HIT, (3, 5), (2, 0)),
    'rec': scar_front(S_REC, (4, 4), (3, 0)),
}
OS_BACK = {
    'wind': scar_back(N_WIND, (10, 0), [(9, 5), (10, 6), (10, 7)]),
    'smear': scar_back(N_SMEAR, None, [(9, 6), (10, 7), (10, 8)]),
    'hit': scar_back(N_HIT, None, [(9, 7), (10, 8), (10, 9)]),
    'rec': scar_back(N_REC, (9, 0), [(9, 6), (10, 7), (10, 8)]),
}

ATK = {
    'wolf': {'s': {k: W.outline(v) for k, v in FRONT.items()}, 'n': {k: W.outline(v) for k, v in BACK.items()}},
    'oldscar': {'s': {k: W.outline(v) for k, v in OS_FRONT.items()}, 'n': {k: W.outline(v) for k, v in OS_BACK.items()}},
}

# ---------------------------------------------------------------------------------------------------------------------
# Preview: side bite (MOB_POSES) | front bite | back bite, each looping stand 0.6 s -> wind -> smear -> hit -> rec.
# ---------------------------------------------------------------------------------------------------------------------
def poses(mob):
    src = open(os.path.join(W.ROOT, 'js', 'data', 'sprites.js')).read()
    return json.loads(re.search(r'const MOB_POSES=(\{.*?\});\n', src).group(1))[mob]

def preview(mob, out, scale=6):
    from PIL import Image
    sf, spal = W.side_frames(mob)
    po = poses(mob); ppal = dict(spal); ppal.update(po['pal'])
    seq = [('stand', 600)] + list(zip(('wind', 'smear', 'hit', 'rec'), [int(t * 1000) for t in po['t']]))
    cols = [
        lambda k: (sf[0] if k == 'stand' else po[k]['rows'], ppal),
        lambda k: (W.S_FRAMES[mob]['stand'] if k == 'stand' else ATK[mob]['s'][k], W.PALS[mob]),
        lambda k: (W.N_FRAMES[mob]['stand'] if k == 'stand' else ATK[mob]['n'][k], W.PALS[mob]),
    ]
    widths = [max(len(c(k)[0][0]) for k, _ in seq) for c in cols]
    hmax = max(len(c(k)[0]) for c in cols for k, _ in seq)
    gap = 8; H = hmax + 6; Wd = gap + sum(w + gap for w in widths); base = H - 3
    frames, durs = [], []
    for k, d in seq:
        im = Image.new('RGB', (Wd, H), W.GROUND); x = gap
        for c, w in zip(cols, widths):
            rows, pal = c(k)
            fw = len(rows[0])
            W.shadow(im, x + w // 2, base, 4)
            # side frames: anchor left like the game's frames do (feet line up); front/back: centred
            x0 = x if c is cols[0] else x + (w - fw) // 2
            W.paste(im, rows, pal, x0, base - len(rows) + 1)
            x += w + gap
        frames.append(im); durs.append(d)
    W.save_gif(frames, out, scale, durs)
    return frames

if __name__ == '__main__':
    from PIL import Image
    os.makedirs('/tmp/wp/atk', exist_ok=True)
    for mob in ('wolf', 'oldscar'):
        fr = preview(mob, '/tmp/wp/atk/bites-%s.gif' % mob)
        strip = Image.new('RGB', (fr[0].width, fr[0].height * len(fr)))
        for i, f in enumerate(fr): strip.paste(f, (0, i * f.height))
        strip.resize((strip.width * 4, strip.height * 4), Image.NEAREST).save('/tmp/wp/atk/strip-%s.png' % mob)
        strip.save('/tmp/wp/atk/strip-%s-x1.png' % mob)
        print('wrote', mob, {d: {k: (len(v[0]), len(v)) for k, v in ATK[mob][d].items()} for d in 'sn'})
