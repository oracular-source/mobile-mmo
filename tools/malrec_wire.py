#!/usr/bin/env python3
"""Wire Brother Malrec's new body (Art 2, v0.288 pass, owner-approved notes Nov 30) into the game data.

Reads tools/malrec/{base,swing,casts,death}.json (made by tools/malrec_pass_*.py and tools/malrec_swing.py) and writes:
  - js/data/malrec.js: MALREC_BODY (31x31 stand/step, idle loop, 4-frame walk bob, palette) and MALREC_AT (anchors)
  - js/data/sprites.js: replaces the malrec entries of MOB_POSES (swing, own tell), MOB_POSES._deaths (11-frame heap
    death that stays), MOB_CASTS (Ash Bolt, Rite of Mending) and BOSS_FX.casts (Candle Wake, wake heal), in place.

Anchors: the drafts' swing and cast frames use ax = base column 15 (the canvas middle); the game centres Malrec on his
body (base column 11, MALREC_BODY.ax), so those ax values move 4 left and the cast anchors 4 right. The death frames
already use column 11.
Run: python3 tools/malrec_wire.py
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from malrec_lantern import strip  # v0.317: the lantern floats, drawn by js/malrec.js; frames carry lp/ln instead
import malrec_staff  # v0.331: the staff floats (drawn by js/malrec.js), the standing sleeve is raised, no hand
import malrec_eye  # v0.317: one white eye in the opened hood (owner picked draft 3); frames carry eb (the eye box)

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
M = os.path.join(ROOT, 'tools', 'malrec')
load = lambda n: json.load(open(os.path.join(M, n + '.json')))
base, swing, casts, death = load('base'), load('swing'), load('casts'), load('death')
AX = 11            # body centre column in the 31x31 base
SHIFT = 15 - AX    # drafts' swing/cast ax are base column 15


def lan(o, rows, ax, by, eye='c', calm=False):
    """Take the lantern out of a frame; keep where it was (lp) and how it looked (ln) on the frame object o.
    Then open the hood and put the white eye in it (eye: 'c' open, 'none' = the eye has left); eb = the eye box."""
    r2, lp, ln = strip(rows, ax, by)
    if calm:
        r2 = malrec_staff.raise_arm(r2)  # arms down: clears the old hanging cuff (owner Dec 6, round 2)
    r2, st = malrec_staff.strip(r2, ax, by, calm)
    if st:
        o['st'] = st
        if calm and lp:  # the lantern moves with the staff so it still hangs under the crook
            lp = [lp[0] + st['d'][0], lp[1]]
    r2, eb = malrec_eye.apply(r2, eye)
    o['rows'] = r2
    if lp:
        o['lp'], o['ln'] = lp, ln
    if eb:
        o['eb'] = eb
    return o


def eyepal(p):
    return dict(p, **malrec_eye.PAL)


# Owner, Dec 6 (round 2): no arm moves at all. In his swing and casts he keeps his standing body (arms down) and only
# the floating staff (and the lantern) move as the drafted frames had them; his eye looks up at the staff on the
# wind-up and down as it strikes (look). Body glow from the old frame (the gold hood rim lit by Rite of Mending, 'Y')
# is copied onto the standing body.
STILL = lan({}, base['stand'], AX, 0, calm=True)
STILL_ST = STILL['st']


def still_body(raw):
    rows = [list(r) for r in STILL['rows']]
    f, g = malrec_eye.find(raw), malrec_eye.find(base['stand'])
    if f and g and any('Y' in r for r in raw):
        ox, oy = f[0] - g[0], f[1] - g[1]
        for y, r in enumerate(rows):
            for x, c in enumerate(r):
                Y, X = y + oy, x + ox
                if c == 'y' and 0 <= Y < len(raw) and 0 <= X < len(raw[0]) and raw[Y][X] == 'Y':
                    rows[y][x] = 'Y'
    return [''.join(r) for r in rows]


def arms_out(rows):
    """Owner Dec 6 (round 3): while casting his arms move a little, nothing big (the robe never opens): the sleeves on
    both sides swell out one pixel at elbow height, as if lifting under the robe. Alternated with the plain body."""
    R = [list(r) for r in rows]
    for y in range(13, 17):
        r = R[y]
        if r[1] == 'k' and r[0] == '.':
            r[0], r[1] = 'k', 'L'
        p = max(x for x in range(16, 24) if r[x] == 'k')
        if p + 1 < len(r) and r[p + 1] == '.':
            r[p], r[p + 1] = r[p - 1], 'k'
    return [''.join(r) for r in R]


def fix(p, look=None):
    o = lan({'ax': p['ax'] - SHIFT, 'by': p['by']}, p['rows'], p['ax'] - SHIFT, p['by'])
    o['rows'], o['ax'], o['by'] = still_body(p['rows']), AX, 0
    if STILL.get('eb'):
        o['eb'] = STILL['eb']
    if look:
        o['look'] = look
    return o


def cast(C):
    h, r = [fix(p) for p in C['h']], [fix(p) for p in C['r']]
    # a small wiggle: sleeves out and back about every 0.15 s (hold frames are spread over the cast bar: long casts
    # have more of them, so they switch in pairs; release frames are 0.1-0.2 s each)
    k = 2 if len(h) > 12 else 1
    for i, o in enumerate(h):
        if (i // k) % 2 == 0:
            o['rows'] = arms_out(o['rows'])
    for i, o in enumerate(r):
        if i % 2 == 0:
            o['rows'] = arms_out(o['rows'])
    return {'pal': eyepal(C['pal']), 'h': h, 'r': r, 'rt': C['rt']}


# ---- js/data/malrec.js ----
A = casts['anchors']
def lanlist(L):
    out = [lan({}, r, AX, 0, calm=True) for r in L]
    return [o['rows'] for o in out], [[o['lp'], o['ln'], o.get('eb')] for o in out]


idle, idle_l = lanlist(base['idle'])
walk, walk_l = lanlist(base['walk'])
body = {'pal': eyepal(base['palette']), 'ax': AX, 'stand': lanlist([base['stand']])[0][0], 'step': lanlist([base['step']])[0][0],
        'idle': idle, 'idle_t': base['idle_t'], 'walk': walk, 'walk_t': base['walk_t'], 'lan': {'idle': idle_l, 'walk': walk_l}}
# Death: the frames with the lantern still upright carry lp; the first one without shows it lying on the floor (land).
# The eye stays in the hood until the frame his old eyes went dark; from then on the hood is empty: the eye has come out
# and js/malrec_finale.js floats it up from there (eyeOut, eyeOutT) into the finale's watching eye.
ei = next(i for i, p in enumerate(death['f']) if not any(c in 'eE' for r in p['rows'] for c in r))
dfr = [lan({'ax': p['ax'], 'by': p['by']}, p['rows'], p['ax'], p['by'], 'c' if i < ei else 'none') for i, p in enumerate(death['f'])]
lastEye = dfr[ei - 1]
eyeOut = [lastEye['eb'][0] + 3 - lastEye['ax'], lastEye['eb'][1] + 2 - len(lastEye['rows']) + lastEye['by']]
li = next(i for i, o in enumerate(dfr) if 'lp' not in o)
lr = dfr[li]['rows']
pts = [(x, y) for y, r in enumerate(lr) for x, ch in enumerate(r) if ch in 'cCuU' and x > dfr[li]['ax'] + 8]
land = [round(sum(p[0] for p in pts) / len(pts)) - dfr[li]['ax'], round(sum(p[1] for p in pts) / len(pts)) - len(lr) + dfr[li]['by'], li]
at = {'boltFrom': [A['bolt_from'][0] + SHIFT, A['bolt_from'][1]],
      'wakeFlame': [[x + SHIFT, y] for x, y in A['wake_flame']],
      'lantern': [A['lantern_flame_standing'][0] + SHIFT, A['lantern_flame_standing'][1]],
      'shadow': 9, 'lanLand': land, 'staff': lan({}, base['stand'], AX, 0, calm=True)['st'],
      'eye': malrec_eye.overlay(), 'eyePal': malrec_eye.PAL, 'eyeOut': eyeOut, 'eyeOutT': round(sum(death['t'][:ei]), 3)}
js = ("// Brother Malrec's body (Art 2, v0.303; owner-approved v0.288 pass): numbers only, from tools/malrec_wire.py.\n"
      "// 31x31, faces right (the game mirrors for left), feet on the bottom row, ax = his body's middle column (not the\n"
      "// canvas middle: the staff and lantern hang off his right). idle = a breathing loop (idle_t seconds per frame);\n"
      "// walk = a 4-frame bob of the whole upper body (owner: no feet or hem stepping, the robe's bottom never changes).\n"
      "// MALREC_AT: points relative to his feet and middle column (x forward, y up negative): boltFrom = the front of the\n"
      "// lantern on Ash Bolt's snap frame, wakeFlame = the lantern flame in each Candle Wake frame, shadow = its radius.\n"
      "'use strict';\n"
      "const MALREC_BODY=" + json.dumps(body, separators=(',', ':')) + ";\n"
      "const MALREC_AT=" + json.dumps(at, separators=(',', ':')) + ";\n")
open(os.path.join(ROOT, 'js', 'data', 'malrec.js'), 'w').write(js)

# ---- js/data/sprites.js, in place ----
SP = os.path.join(ROOT, 'js', 'data', 'sprites.js')
lines = open(SP).read().split('\n')


def edit(name, fn, ascii_):
    i = next(i for i, l in enumerate(lines) if l.startswith('const %s=' % name))
    body = lines[i][len('const %s=' % name):].rstrip(';')
    d = json.loads(body)
    assert json.dumps(d, separators=(',', ':'), ensure_ascii=ascii_) == body, name + ' does not round-trip'
    fn(d)
    lines[i] = 'const %s=' % name + json.dumps(d, separators=(',', ':'), ensure_ascii=ascii_) + ';'


def poses(d):
    P = {'t': swing['t'], 'pal': eyepal(swing['pal'])}
    for k in ('wind', 'wind2', 'smear0', 'smear', 'hit', 'rec'):  # smear0: round 4's extra strike picture
        P[k] = fix(swing['smear' if k == 'smear0' else k], {'wind': 'u', 'wind2': 'u', 'smear0': 'u', 'smear': 'd', 'hit': 'd'}.get(k))
        # round 3 (owner Dec 6): the staff swings by itself (malrec_staff.SWING); the lantern stays where it hangs
        P[k]['st'] = malrec_staff.turn_about(STILL_ST, *malrec_staff.SWING[k])
        if STILL.get('lp'):
            P[k]['lp'], P[k]['ln'] = STILL['lp'], STILL['ln']
    P['tell'] = swing['tell']  # wind2 shows for this last share of HIS wind-up (others use GF_TELL, js/anim.js)
    d['malrec'] = P
    # the empty robes heap: stay = lies there (no fade) until the area is left or he is back (js/anim.js)
    d['_deaths']['malrec'] = {'t': death['t'], 'hold': death['hold'], 'fade': 0, 'stay': 1, 'pal': eyepal(death['pal']),
                              'f': dfr}


def mcasts(d):
    d['malrec'] = {'bolt': cast(casts['MOB_CASTS']['malrec']['bolt']), 'heal': cast(casts['MOB_CASTS']['malrec']['heal'])}


def bossfx(d):
    B = casts['BOSS_FX_casts']['malrec']
    d['casts']['malrec'] = {'wake': cast(B['wake']), 'wakeheal': cast(B['wakeheal'])}


edit('MOB_POSES', poses, False)
edit('MOB_CASTS', mcasts, False)
edit('BOSS_FX', bossfx, True)
open(SP, 'w').write('\n'.join(lines))
print('wrote js/data/malrec.js and the malrec entries in js/data/sprites.js')
