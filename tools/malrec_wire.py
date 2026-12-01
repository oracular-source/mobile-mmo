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
import json, os

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
M = os.path.join(ROOT, 'tools', 'malrec')
load = lambda n: json.load(open(os.path.join(M, n + '.json')))
base, swing, casts, death = load('base'), load('swing'), load('casts'), load('death')
AX = 11            # body centre column in the 31x31 base
SHIFT = 15 - AX    # drafts' swing/cast ax are base column 15


def fix(p):
    return {'rows': p['rows'], 'ax': p['ax'] - SHIFT, 'by': p['by']}


def cast(C):
    return {'pal': C['pal'], 'h': [fix(p) for p in C['h']], 'r': [fix(p) for p in C['r']], 'rt': C['rt']}


# ---- js/data/malrec.js ----
A = casts['anchors']
body = {'pal': base['palette'], 'ax': AX, 'stand': base['stand'], 'step': base['step'],
        'idle': base['idle'], 'idle_t': base['idle_t'], 'walk': base['walk'], 'walk_t': base['walk_t']}
at = {'boltFrom': [A['bolt_from'][0] + SHIFT, A['bolt_from'][1]],
      'wakeFlame': [[x + SHIFT, y] for x, y in A['wake_flame']],
      'lantern': [A['lantern_flame_standing'][0] + SHIFT, A['lantern_flame_standing'][1]],
      'shadow': 9}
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
    P = {'t': swing['t'], 'pal': swing['pal']}
    for k in ('wind', 'wind2', 'smear', 'hit', 'rec'):
        P[k] = fix(swing[k])
    P['tell'] = swing['tell']  # wind2 shows for this last share of HIS wind-up (others use GF_TELL, js/anim.js)
    d['malrec'] = P
    # the empty robes heap: stay = lies there (no fade) until the area is left or he is back (js/anim.js)
    d['_deaths']['malrec'] = {'t': death['t'], 'hold': death['hold'], 'fade': 0, 'stay': 1, 'pal': death['pal'],
                              'f': death['f']}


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
