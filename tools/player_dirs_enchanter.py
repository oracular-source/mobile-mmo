"""Card P8, body type 3 (Art 1, Dec 15): the Enchanter in 8 directions, standing, walking and casting (Mind Lash is a spell, so
no weapon swing). Copied from the Wizard's pilot (tools/player_dirs_wizard.py): same legs, hem, belt row and cast beats.
Model sheet off his approved view (PLAYER15.enchanter.e.s): hood rows 0-6, mask rows 3-6 (two violet eyes, painted mouth),
shoulders row 7, belt row 10, hem rows 11-14, feet row 16. His approved head is 8 wide, which can't sit on the middle of a
15-wide grid, so it has one more column (9 wide, cols 3-11, like the other classes): hood where he's turned, mask from the front.
What turns: the mask slides toward where he looks (the hood fills the other side), is a one-eyed profile side-on and only a
sliver at the edge from behind-left / behind-right. The ribbon mark runs down toward HIS left on the robe's front: side-on
you see only its near half, from behind nothing.
Off hand: held out at his side as in the approved picture, so the pendulum hangs past the robe.
Scepter: upright at the chest; facing east it's held out ahead at a slant. Aimed, the fist reaches past the body (a scepter is
half a staff), so the glowing tip is clear of him in every direction.
Run: python3 tools/player_dirs_enchanter.py <out.js>   (no path = the game's own file, after the owner's OK)"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from player_dirs_wizard import ORDER, LEGS, ELEGS, EHEM, W_HEM, SHOULDER, SRC, line, relit, bare_casts

TOP = [".....kkkkk.....", "....kAAAAAk....", "...kAAaaaaQk..."]
HEAD = {   # rows 0-6
 's': TOP + ["...kAWWWWWQk...", "...kWmWWWmWk...", "...kWWWWWWWk...", "...kAWWRWWQk..."],
 'se': TOP + ["...kAAWWWWQk...", "...kAWmWWmWk...", "...kAWWWWWWk...", "...kAAWRRWQk..."],
 'sw': TOP + ["...kAWWWWQQk...", "...kWmWWmWQk...", "...kWWWWWWQk...", "...kAWRRWQQk..."],
 'n': TOP + ["...kAaaaaaQk...", "...kAaaaaaQk...", "...kAaaaaQQk...", "...kAaaaaQQk..."],
 'ne': TOP + ["...kAaaaaaQk...", "...kAaaaaQWk...", "...kAaaaaQWk...", "...kAaaaaQQk..."],
 'nw': TOP + ["...kAaaaaaQk...", "...kWAaaaaQk...", "...kWAaaaQQk...", "...kAaaaaQQk..."],
 'e': ["......kkkk.....", ".....kAAAAk....", "....kAAaaaQk...", "....kAaaQWWk...", "....kAaaWmWk...", "....kAaaWWWk...", "....kAaaWRRk..."]}
HEAD['w'] = relit(HEAD['e'])
COLLAR = {'s': "..kHHaWWWaNdk..", 'se': "..kHHnaWWaNdk..", 'sw': "..kHHaWWaNNdk..", 'n': "..kHHaaaaQNdk..", 'ne': "..kHHnaaaaQdk..", 'nw': "..kHaaaaQNNdk.."}
FRONT = {   # rows 8-10. bare: right arm down; arm: the scepter hand out; top: no right arm (casts draw their own)
 'bare': [".kHnNnnnnNdnkk.", ".kHnNnnnnNdnsSk", ".ksHyyyyyyyNkk."],
 'arm': ["kSsnnnnnnNdnkk.", ".kkHnnnnnNdnsSk", "..kHyyyyyyyNkk."],
 'top': ["..kHnnnnnNdnkk.", "..kHnnnnnNdnsSk", "..kHyyyyyyyNkk."]}
BACK = {
 'bare': [".kkHnnnnnNdndk.", "kSsnnnnnnNdndk.", ".kkHyyyyyyyNSk."],
 'arm': [".kkHnnnnnNnnsSk", "kSsnnnnnnNdkkk.", ".kkHyyyyyyyNk.."],
 'top': [".kkHnnnnnNNdk..", "kSsnnnnnnNNdk..", ".kkHyyyyyyyNk.."]}
E = {'bare': ["....kHaaaaNk...", "...kHnNHndNk...", "...kHnNHndNkk..", "...kyyNSsNysSk."],
     'top': ["....kHaaaaNk...", "...kHnnnnnNk...", "...kHnnnnNNkk..", "...kyyyyyyysSk."]}
E['arm'] = E['bare'][:1] + ["...kHnNnnNNk...", "...kHnnNnnsSk..", "...kyyyyyyysSk."]   # the near hand forward, or the scepter's head covers the mask
W = {'bare': ["...kNaaaadk....", "...kNHnnNndk...", "...kNHnnNndk...", "...kSsHyyyyk..."]}   # the near arm is his left: the pendulum hand
W['top'] = W['bare']
W['arm'] = [".kkkNaaaadk....", "kSsnnnnnNndk...", ".kkkNHnnNndk...", "...kSsHyyyyk..."]
MARK = {'s': ((6, 0), (7, 1)), 'se': ((7, 0), (8, 1)), 'sw': ((5, 0), (6, 1)), 'e': ((9, 0),), 'w': ((4, 1),)}   # (column, hem row)


def hem(v):
    h = [list(r) for r in (EHEM if v == 'e' else relit(EHEM) if v == 'w' else W_HEM)]
    for x, y in MARK.get(v, ()): h[y][x] = 'R'
    return [''.join(r) for r in h]


def body(v, kind):
    if v in 'ew': return (E if v == 'e' else W)[kind]
    c = COLLAR[v]
    if kind == 'arm': c = '.k' + c[2:] if v in ('s', 'se', 'sw') else c[:13] + 'k.'
    return [c] + (BACK if v[0] == 'n' else FRONT)[kind]


def views(kind):
    V = {}
    for v in ORDER:
        legs = {f: (relit(g) if v == 'w' else g) for f, g in (ELEGS if v in 'ew' else LEGS).items()}
        V[v] = {f: HEAD[v] + body(v, kind) + hem(v) + legs[f] for f in 'sab'}
    return V


GRIP = {'s': [1, 8, 0, 0], 'se': [1, 8, 0, 0], 'sw': [1, 8, 0, 0], 'e': [11, 9, 1, 45], 'w': [1, 8, 0, 0], 'n': [13, 8, 0, 0], 'ne': [13, 8, 0, 0], 'nw': [13, 8, 0, 0]}
OFF = {'s': ['held', 13, 9, 1, 0, 0], 'se': ['held', 13, 9, 1, 0, 0], 'sw': ['held', 13, 9, 1, 0, 0], 'w': ['held', 4, 10, 1, 0, 0],
       'e': ['held', 12, 10, 0, 0, 0], 'n': ['held', 1, 9, 0, 0, 0], 'ne': ['held', 1, 9, 0, 0, 0], 'nw': ['held', 1, 9, 0, 0, 0]}
# casting, as the Wizard's tables, with the fist further out. AIM / SNAP: fist, angle, layer, 1 = arm passes behind him, then shake / lean
HIGH = {'s': (0, 4), 'se': (0, 4), 'sw': (0, 4), 'e': (14, 4), 'w': (0, 4), 'n': (14, 4), 'ne': (14, 4), 'nw': (14, 4)}
AIM = {'e': ((14, 8), 72, 1, 0, (0, 1)), 'se': ((9, 12), 135, 2, 0, (1, 0)), 's': ((4, 13), 166, 1, 0, (1, 0)), 'sw': ((-1, 12), 225, 1, 0, (1, 0)),
       'w': ((-1, 8), 288, 0, 1, (0, 1)), 'nw': ((2, 3), 315, 0, 1, (1, 0)), 'n': ((12, 2), 346, 0, 0, (1, 0)), 'ne': ((14, 4), 45, 0, 0, (1, 0))}
SNAP = {'e': ((15, 8), 90, (1, 0)), 'se': ((10, 13), 135, (1, 0)), 's': ((5, 13), 180, (0, 1)), 'sw': ((-2, 12), 225, (-1, 0)),
        'w': ((-2, 8), 270, (-1, 0)), 'nw': ((1, 2), 315, (-1, 0)), 'n': ((12, 1), 0, (0, -1)), 'ne': ((15, 3), 45, (1, 0))}


def reach(v, fist, high):
    """The arm's pixels. Facing east it bends at an elbow under the chin: a straight line up would cross the mask."""
    S = SHOULDER[v]
    return line(S, (11, 8))[:-1] + line((11, 8), fist) if v == 'e' and high else line(S, fist)


def move(pts, s): return [(x + s[0], y + s[1]) for x, y in pts]


def casts():
    o = {}
    for v in ORDER:
        hx, hy = HIGH[v]; out = 1 if hx > 7 else -1

        def beat(fist, deg, f, h=0, s=(0, 0), high=0):
            b = {'a': move(reach(v, fist, high), s), 'd': deg, 'f': f, 's': list(s), 'l': 0}
            if h: b['h'] = 1
            return b
        up = lambda dx, dy: beat((hx + dx, hy + dy), 0, 1 if v == 'e' else 0, 1 if v == 'w' else 0, high=1)
        (ax, ay), ad, af, ah, sk = AIM[v]; sp, sd, ss = SNAP[v]
        o[v] = {'top': HEAD[v] + body(v, 'top') + hem(v)[:2],
                'b': [up(0, 2), up(0, 0), up(0, -1), beat((ax, ay), ad, af, ah), beat((ax + sk[0], ay + sk[1]), ad, af, ah), beat(sp, sd, af, ah, ss),
                      up(out, 0), up(0, 0), up(0, -1), up(0, 2)]}
    return {'arm': 'N', 'v': o}   # the sleeve a shade darker than the robe, so it reads where it crosses him


def empty_casts(cx):
    """The Wizard's open-hand beats on this body: facing south the hand reaches a pixel further out and down, and facing
    east the raised arm gets the same elbow."""
    d = bare_casts(cx)
    for v in ('s',):
        for i in (3, 4, 5):
            b = d['v'][v]['b'][i]; b['a'] = line(b['a'][0], (b['a'][-1][0] + 1, b['a'][-1][1] + 1)); b['p'] = [[x + 1, y + 1, c] for x, y, c in b['p']]
    for i in (0, 1, 2, 6, 7, 8, 9):
        b = d['v']['e']['b'][i]; b['a'] = reach('e', b['a'][-1], 1)
    return d


def build(D, O):
    cx = casts(); d = dict(views('bare'), arm={'V': views('arm'), 'w': GRIP, 'o': OFF, 'sh': {}, 'cx': cx, 'cxe': empty_casts(cx)})
    for V in (d, d['arm']['V']):
        for v in ORDER:
            for f in 'sab':
                g = V[v][f]; assert len(g) == 18 and all(len(r) == 15 for r in g), (v, f, [(i, r, len(r)) for i, r in enumerate(g) if len(r) != 15])
    assert all(len(t['top']) == 13 and len(r) == 15 for t in cx['v'].values() for r in t['top'])
    return d


def main(out):
    head, data = open(SRC).read().split('const PLAYER_DIRS=', 1); D = json.loads(data.rstrip().rstrip(';')); D['enchanter'] = build(D, None)
    if 'player_dirs_enchanter' not in head: head = head.rstrip() + '\n// enchanter (casts in 8 directions, like the Wizard): tools/player_dirs_enchanter.py.\n'
    open(out, 'w').write(head + 'const PLAYER_DIRS=' + json.dumps(D, separators=(',', ':')) + ';\n'); print('wrote', out)


if __name__ == '__main__': main(sys.argv[1] if len(sys.argv) > 1 else SRC)
