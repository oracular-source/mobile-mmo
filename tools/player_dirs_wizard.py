"""Card P8, body type 3 (Art 1, Dec 15): the Wizard in 8 directions, the pilot for the six robes: standing, walking and his
main attack, which is a spell (Frost Bolt), so his CASTS are drawn in 8 directions too (CF1 step 2).
Model sheet off his approved view (PLAYER15.wizard.e.s): hat rows 0-5 (cone 6 rows, brim 11 wide), face row 6, beard from
row 7, shoulders row 7, belt row 10, hem rows 11-14, feet row 16. Head centred on col 7 like the other classes.
What turns: the hat's bent tip stays on his LEFT side (viewer's right from the front, viewer's left from behind, trailing
side-on); the beard shows from the front and juts out ahead side-on; from behind his long hair falls on his shoulders.
Staff in the right hand, held like a walking staff (its foot by the ground); orb in the left.
arm.cx = the cast hold in 8 directions (js/render.js p8Cast), one beat per cast frame of js/anim.js CX_HOLD:
  0 raise, 1 / 2 held high (heals: up and down, buffs: 2), 3 / 4 aimed at the enemy (1 px shake), 5 snap, 6 / 7 the summon
  wave, 8 / 9 a summon's lift and raise. Aimed frames point the staff where the enemy is; its tip is where the glow sits and
  the bolt leaves. arm.cxe = the same beats with no staff: an open hand (2x2), held out toward the enemy.
Run: python3 tools/player_dirs_wizard.py <out.js>   (no path = the game's own file, after the owner's OK)"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from player_dirs_group1 import ORDER, HEM, LEGS, ELEGS, EHEM, SHOULDER, SRC, line, relit as relit_body


def relit(rows): return [''.join({'A': 'Q', 'Q': 'A'}.get(c, c) for c in r) for r in relit_body(rows)]


HAT_S = ["........kk.....", ".......kAQk....", "......kAaQk....", ".....kAaaQk....", "..kkkAaaaQkkk..", "..kAAAaaaaQQk.."]
HAT_N = [".....kk........", "....kAQk.......", "....kAaQk......", "....kAaaQk.....", "..kkkAaaaQkkk..", "..kAAAaaaaQQk.."]
HEAD = {   # rows 0-6
 's': HAT_S + ["...kssesessk..."],
 'se': [".........kk....", "........kAQk...", ".......kAaQk...", "......kAaaQk...", "...kkkAaaaaQk..", "..kAAAAaaaaQk..", "...kksessesk..."],
 'sw': [".......kk......", "......kAQk.....", "......kAaQk....", ".....kAaaQk....", "..kkAaaaaQkkk..", "..kAAAaaaaaQk..", "...ksesseskk..."],
 'n': HAT_N + ["...kWWWWWBBk..."],
 'ne': HAT_N + ["...kWWWWBssk..."],
 'nw': HAT_N + ["...kssWWWBBk..."],
 'e': ["......kk.......", ".....kAQk......", ".....kAaQk.....", ".....kAaaQk....", "...kkkAaaQkkk..", "...kAAAaaaaQQk.", "....kWWBsesk..."]}
HEAD['w'] = relit(HEAD['e'])
BODY = {   # rows 7-10. bare: both arms down; arm: the staff hand out; top: no right arm (casts draw their own)
 's': {'bare': ["..kHsWWWWWsdk..", ".kHnNWWWWWdndk.", ".kHnNnWWWndndk.", ".ksHyyyWyyyNSk."],
       'arm': ["..kHsWWWWWsdk..", ".kkHnWWWWWdndk.", "kSsnnnWWWndndk.", ".kkHyyyWyyyNSk."],
       'top': ["..kHsWWWWWsdk..", "..kHnWWWWWdndk.", "..kHnnWWWndndk.", "..kHyyyWyyyNSk."]},
 'se': {'bare': ["..kHHsWWWWsdk..", ".kHnNnWWWWdndk.", ".kHnNnnWWWdndk.", ".ksHyyyyWyyNSk."],
        'arm': ["..kHHsWWWWsdk..", ".kkHnnWWWWdndk.", "kSsnnnnWWWdndk.", ".kkHyyyyWyyNSk."],
        'top': ["..kHHsWWWWsdk..", "..kHnnWWWWdndk.", "..kHnnnWWWdndk.", "..kHyyyyWyyNSk."]},
 'sw': {'bare': ["..kHsWWWWsddk..", ".kHnNWWWWndndk.", ".kHnNWWWnndndk.", ".ksHyyWyyyyNSk."],
        'arm': ["..kHsWWWWsddk..", ".kkHnWWWWndndk.", "kSsnnWWWnndndk.", ".kkHyyWyyyyNSk."],
        'top': ["..kHsWWWWsddk..", "..kHnWWWWndndk.", "..kHnWWWnndndk.", "..kHyyWyyyyNSk."]},
 'n': {'bare': ["..kHnWWWWBNdk..", ".kHnNnWWBndndk.", ".kHnNnnnnndndk.", ".ksHyyyyyyyNSk."],
       'arm': ["..kHnWWWWBNdk..", ".kHnNnWWBnNdkk.", ".kHnNnnnnnNnnSk", ".ksHyyyyyyyNkk."],
       'top': ["..kHnWWWWBNdk..", ".kHnNnWWBnNdk..", ".kHnNnnnnnNdk..", ".ksHyyyyyyyNk.."]},
 'e': {'bare': ["....kHWBsWWWk..", "...kHnNnnWWWk..", "...kHnnHndWWk..", "...kyyNSsNWk..."],
       'arm': ["....kHWBsWWWk..", "...kHnNHnWWWk..", "...kHnnHnnnnnSk", "...kyyyykkkkkk."],
       'top': ["....kHWBsWWWk..", "...kHnnnnWWWk..", "...kHnnnnNWWk..", "...kyyyyyyWk..."]}}
BODY['ne'] = {k: [r[0].replace('WWWWBN', 'WWWBnN')] + r[1:] for k, r in BODY['n'].items()}
BODY['nw'] = {k: [r[0].replace('nWWWWB', 'nnWWWB')] + r[1:] for k, r in BODY['n'].items()}
BODY['w'] = {k: relit(BODY['e'][k]) for k in ('bare', 'top')}   # side-on west: the near arm is his left, the staff hand reaches out ahead
BODY['w']['arm'] = [".." + BODY['w']['bare'][0][2:], ".kk" + BODY['w']['bare'][1][3:], "kSnWW" + BODY['w']['bare'][2][5:], ".kkk" + BODY['w']['bare'][3][4:]]
W_HEM = ["...kHnnnnNdk...", "..kHnnnnnNNdk..", "..kHnnnnNNNdk..", "..kHnNnnNnNdk.."]


def views(kind):
    V = {}
    for v in ORDER:
        legs = {f: (relit(g) if v == 'w' else g) for f, g in (ELEGS if v in 'ew' else LEGS).items()}
        hem = EHEM if v == 'e' else relit(EHEM) if v == 'w' else W_HEM
        V[v] = {f: HEAD[v] + BODY[v][kind] + hem + legs[f] for f in 'sab'}
    return V


GRIP = {'s': [1, 9, 0, 0], 'se': [1, 9, 0, 0], 'sw': [1, 9, 0, 0], 'e': [13, 9, 1, 0], 'w': [1, 9, 0, 0], 'n': [13, 9, 0, 0], 'ne': [13, 9, 0, 0], 'nw': [13, 9, 0, 0]}
OFF = {'s': ['held', 12, 10, 1, 0, 0], 'se': ['held', 12, 10, 1, 0, 0], 'sw': ['held', 12, 10, 1, 0, 0], 'w': ['held', 7, 10, 1, 0, 0],
       'e': ['held', 12, 12, 0, 0, 0], 'n': ['held', 0, 10, 0, 0, 0], 'ne': ['held', 0, 10, 0, 0, 0], 'nw': ['held', 0, 10, 0, 0, 0]}
# casting. HIGH: the fist held high (staff upright). AIM: (fist, angle clockwise from up, 1 in front, 1 = arm passes behind him,
# the 1-px shake). SNAP: (fist, angle, lean of the upper body): the staff jabs at the enemy as the bolt leaves.
HIGH = {'s': (1, 6), 'se': (1, 6), 'sw': (1, 6), 'e': (14, 6), 'w': (0, 6), 'n': (13, 6), 'ne': (13, 6), 'nw': (13, 6)}
AIM = {'e': ((13, 8), 63, 1, 0, (0, 1)), 'se': ((5, 10), 135, 1, 0, (1, 0)), 's': ((2, 10), 153, 1, 0, (1, 0)), 'sw': ((1, 10), 225, 0, 0, (1, 0)),
       'w': ((1, 8), 297, 0, 1, (0, 1)), 'nw': ((5, 4), 315, 0, 1, (1, 0)), 'n': ((11, 4), 346, 0, 0, (1, 0)), 'ne': ((13, 6), 45, 0, 0, (1, 0))}
SNAP = {'e': ((14, 9), 90, (1, 0)), 'se': ((8, 12), 135, (1, 0)), 's': ((4, 12), 166, (0, 1)), 'sw': ((0, 12), 225, (-1, 0)),
        'w': ((0, 9), 270, (-1, 0)), 'nw': ((3, 3), 297, (-1, 0)), 'n': ((11, 3), 346, (0, -1)), 'ne': ((14, 5), 63, (1, 0))}


def casts():
    o = {}
    for v in ORDER:
        S = SHOULDER[v]; hx, hy = HIGH[v]; far = v == 'w'; out = 1 if hx > 7 else -1

        def beat(fist, deg, f, h=0, s=(0, 0)):
            b = {'a': line((S[0] + s[0], S[1] + s[1]), (fist[0] + s[0], fist[1] + s[1])), 'd': deg, 'f': f, 's': list(s), 'l': 0}
            if h: b['h'] = 1
            return b
        up = lambda dx, dy: beat((hx + dx, hy + dy), 0, 1 if v == 'e' else 0, 1 if far else 0)
        (ax, ay), ad, af, ah, sk = AIM[v]; sp, sd, ss = SNAP[v]
        o[v] = {'top': HEAD[v] + BODY[v]['top'] + (EHEM if v == 'e' else relit(EHEM) if v == 'w' else W_HEM)[:2],
                'b': [up(0, 2), up(0, 0), up(0, -1), beat((ax, ay), ad, af, ah), beat((ax + sk[0], ay + sk[1]), ad, af, ah), beat(sp, sd, af, ah, ss),
                      up(out, 0), up(0, 0), up(0, -1), up(0, 2)]}
    return {'arm': 'n', 'v': o}


# no staff: the same beats with an open hand, reaching out so it shows past his robe (owner, Dec 15: not so far SE and SW,
# the arm looked too long). (hand's top-left pixel)
PALM_HIGH = {'s': (0, 4), 'se': (0, 4), 'sw': (0, 4), 'e': (13, 4), 'w': (0, 4), 'n': (13, 4), 'ne': (13, 4), 'nw': (13, 4)}
PALM = {'e': (14, 7), 'se': (7, 11), 's': (4, 12), 'sw': (0, 10), 'w': (-1, 7), 'nw': (0, 3), 'n': (12, 1), 'ne': (15, 4)}
PUSH = {'e': (1, 0), 'se': (1, 1), 's': (0, 1), 'sw': (-1, 1), 'w': (-1, 0), 'nw': (-1, -1), 'n': (0, -1), 'ne': (1, -1)}


def bare_casts(cx):
    o = {}
    for v in ORDER:
        S = SHOULDER[v]; f = 1 if v in ('e', 'se', 's', 'sw', 'ne') else 0

        def beat(q, s=(0, 0), front=f):
            x, y = q[0] + s[0], q[1] + s[1]; sx, sy = S[0] + s[0], S[1] + s[1]
            near = min(((x + i, y + j) for i in (0, 1) for j in (0, 1)), key=lambda t: (t[0] - sx) ** 2 + (t[1] - sy) ** 2)   # the wrist joins the closest corner
            b = {'a': line((sx, sy), near), 'f': front, 's': list(s), 'l': 0, 'p': [[x, y, 'S'], [x + 1, y, 'S'], [x, y + 1, 's'], [x + 1, y + 1, 's']]}
            if not front: b['h'] = 1 if v in ('w', 'nw') else 0
            return b
        h, a, p = PALM_HIGH[v], PALM[v], PUSH[v]; up = lambda dx, dy: beat((h[0] + dx, h[1] + dy), front=0 if v == 'w' else 1)
        shake = (0, 1) if v in 'ew' else (1, 0); out = 1 if h[0] > 7 else -1
        o[v] = {'top': cx['v'][v]['top'], 'b': [up(0, 2), up(0, 0), up(0, -1), beat(a), beat((a[0] + shake[0], a[1] + shake[1])), beat(a, p),
                                               up(out, 0), up(0, 0), up(0, -1), up(0, 2)]}
    return {'arm': cx['arm'], 'v': o}


def build(D, O):
    cx = casts(); d = dict(views('bare'), arm={'V': views('arm'), 'w': GRIP, 'o': OFF, 'sh': {}, 'cx': cx, 'cxe': bare_casts(cx)})
    for V in (d, d['arm']['V']):
        for v in ORDER:
            for f in 'sab':
                g = V[v][f]; assert len(g) == 18 and all(len(r) == 15 for r in g), (v, f, [(i, r, len(r)) for i, r in enumerate(g) if len(r) != 15])
    assert all(len(t['top']) == 13 and len(r) == 15 for t in d['arm']['cx']['v'].values() for r in t['top'])
    return d


def main(out):
    head, body = open(SRC).read().split('const PLAYER_DIRS=', 1); D = json.loads(body.rstrip().rstrip(';')); D['wizard'] = build(D, None)
    if 'player_dirs_wizard' not in head: head = head.rstrip() + '\n// wizard (the robes\' pilot, casts in 8 directions too: arm.cx): tools/player_dirs_wizard.py.\n'
    open(out, 'w').write(head + 'const PLAYER_DIRS=' + json.dumps(D, separators=(',', ':')) + ';\n'); print('wrote', out)


if __name__ == '__main__': main(sys.argv[1] if len(sys.argv) > 1 else SRC)
