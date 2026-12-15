"""Card P8, the robes (Art 1, Dec 15): the Necromancer in 8 directions, from the Wizard's pilot (same staff, same casts).
Model sheet off his approved view (PLAYER15.necro.e.s): hood rows 0-6 (point 3 rows, opening rows 4-6), eyes row 5,
shoulders row 7, charm row 9, belt row 10, torn hem rows 11-14, feet row 16. The approved head is 8 wide (cols 3-10); here it
is 9 (cols 3-11), so it can sit centred on col 7 like the other classes and not wobble.
What turns: the hood's point sits on his RIGHT and a little back, so its column goes round with him (se / s 5, sw 6, w 8,
nw / n 9, ne 8, e 6). The hollow: two eyes 1 apart from the front, 2 apart and shifted at a quarter turn (the approved gap),
one eye at the front edge side-on. From behind a plain hood that drapes on his shoulders; at ne / nw only its black front edge
shows on the far side, never an eye. The bone charm: s, se, sw only.
Casts: the Wizard's beats (arm.cx / arm.cxe) with this body under them. Lifetap is a cast, so no sw.
Run: python3 tools/player_dirs_necro.py <out.js>   (no path = the game's own file, after the owner's OK)"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from player_dirs_group1 import ORDER, LEGS, ELEGS, EHEM, SHOULDER, SRC, line
from player_dirs_wizard import GRIP, OFF, W_HEM, relit, casts as wizard_casts, bare_casts

HEAD = {   # rows 0-6
 's': [".....k.........", "....kAk........", "....kAAkk......", "...kAAaaakk....", "...kAkkkkkQk...", "...kAkmkmkQk...", "...kAkkkkkQk..."],
 'se': [".....k.........", "....kAk........", "....kAAkk......", "...kAAaaakk....", "...kAkkkkkQk...", "...kAkmkkmQk...", "...kAkkkkkQk..."],
 'sw': ["......k........", ".....kAk.......", "....kAAakk.....", "...kAAaaaQk....", "...kAkkkkkQk...", "...kAmkkmkQk...", "...kAkkkkkQk..."],
 'n': [".........k.....", "........kAk....", "......kkAQk....", "....kkAaaQQk...", "...kAAaaaaQk...", "...kAaaaaaQk...", "...kAaaaaQQk..."],
 'ne': ["........k......", ".......kAk.....", ".....kkAAQk....", "....kAAaaQQk...", "...kAAaaaQkk...", "...kAaaaQkkk...", "...kAaaaQQkk..."],
 'nw': [".........k.....", "........kAk....", "......kkAQk....", "....kkAaaQQk...", "...kkAaaaaQk...", "...kkkAaaaQk...", "...kkAaaaQQk..."],
 'e': ["......k........", ".....kAk.......", ".....kAakk.....", "....kAAaaakk...", "....kAaaQkkk...", "....kAaaQkmk...", "....kAaaQkkk..."]}
HEAD['w'] = relit(HEAD['e'])
BODY = {   # rows 7-10. bare: both arms down; arm: the staff hand out; top: no right arm (casts draw their own)
 's': {'bare': ["..kHHakkkaNdk..", ".kHHnnnnnNdndk.", ".kHnnnnbnNdndk.", ".ksHyyyyyyyNSk."],
       'arm': ["..kHHakkkaNdk..", ".kkHnnnnnNdndk.", "kSsnnnnbnNdndk.", ".kkHyyyyyyyNSk."],
       'top': ["..kHHakkkaNdk..", "..kHnnnnnNdndk.", "..kHnnnbnNdndk.", "..kHyyyyyyyNSk."]},
 'n': {'bare': ["..kHAaaaaQNdk..", ".kHnNnnnnndndk.", ".kHnNnnnnndndk.", ".ksHyyyyyyyNSk."],
       'arm': ["..kHAaaaaQNdk..", ".kHnNnnnnnNdkk.", ".kHnNnnnnnNnnSk", ".ksHyyyyyyyNkk."],
       'top': ["..kHAaaaaQNdk..", ".kHnNnnnnnNdk..", ".kHnNnnnnnNdk..", ".ksHyyyyyyyNk.."]},
 'e': {'bare': ["....kHaaakNk...", "...kHnNHndNdk..", "...kHnNHndNdk..", "...kyyNSsNyk..."],
       'arm': ["....kHaaakNk...", "...kHnNHnnNdk..", "...kHnnHnnnnnSk", "...kyyyykkkkkk."],
       'top': ["....kHaaakNk...", "...kHnnnnnNdk..", "...kHnnnnNNdk..", "...kyyyyyyyk..."]}}
shift = lambda a, b: {k: [r.replace(a, b) for r in g] for k, g in BODY['s'].items()}   # the charm hangs toward where he looks
BODY['se'], BODY['sw'] = shift('nbnN', 'nnbN'), shift('nbnN', 'bnnN')
BODY['ne'] = BODY['nw'] = BODY['n']
BODY['w'] = {k: relit(BODY['e'][k]) for k in ('bare', 'top')}   # side-on west the staff hand is the far one, out ahead of him
b = BODY['w']['bare']; BODY['w']['arm'] = [b[0], ".kk" + b[1][3:], "kSnnn" + b[2][5:], ".kkk" + b[3][4:]]
HEM = W_HEM[:3] + ["..kHkNnnNkNdk.."]          # the torn edge: the approved two notches
HEM_N = W_HEM[:3] + ["..kHNknnnkNdk.."]        # the same notches seen from behind
HEM_E = EHEM[:3] + ["..kHkNnkNNdk..."]
hem = lambda v: HEM_E if v == 'e' else relit(HEM_E) if v == 'w' else HEM_N if 'n' in v else HEM


def views(kind):
    V = {}
    for v in ORDER:
        legs = {f: (relit(g) if v == 'w' else g) for f, g in (ELEGS if v in 'ew' else LEGS).items()}
        V[v] = {f: HEAD[v] + BODY[v][kind] + hem(v) + legs[f] for f in 'sab'}
    return V


def clear_face(cx):
    """Facing east the raised arm ran over the hollow: bend it at the elbow, forward under the chin and then up."""
    for i in (0, 1, 2, 6, 7, 8, 9):
        b = cx['v']['e']['b'][i]; b['a'] = line(SHOULDER['e'], (11, 8)) + line((11, 8), b['a'][-1])[1:]
    return cx


def casts():
    cx = wizard_casts()
    for v in ORDER: cx['v'][v]['top'] = HEAD[v] + BODY[v]['top'] + hem(v)[:2]
    return clear_face(cx)


# the skull faces where he faces: its eyes show only in the three front views (owner, Dec 15); bare bone in the others
SEEN = {v: 'back' for v in ('n', 'ne', 'nw', 'e', 'w')}
PICS = {'back': [["bb", "bB", ".H"], ["bbb", "bbB", "BBB", ".H."], ["bbb", "bbB", "BBB", ".H."], ["bgb", "bbb", "bbB", "BBB", "b.b", ".H."]]}


def build(D, O):
    cx = casts(); d = dict(views('bare'), arm={'V': views('arm'), 'w': GRIP, 'o': OFF, 'ov': SEEN, 'og': PICS, 'sh': {}, 'cx': cx, 'cxe': clear_face(bare_casts(cx))})
    for V in (d, d['arm']['V']):
        for v in ORDER:
            for f in 'sab':
                g = V[v][f]; assert len(g) == 18 and all(len(r) == 15 for r in g), (v, f, [(i, r, len(r)) for i, r in enumerate(g) if len(r) != 15])
    assert all(len(t['top']) == 13 and len(r) == 15 for t in d['arm']['cx']['v'].values() for r in t['top'])
    return d


def main(out):
    head, body = open(SRC).read().split('const PLAYER_DIRS=', 1); D = json.loads(body.rstrip().rstrip(';')); D['necro'] = build(D, None)
    if 'player_dirs_necro' not in head: head = head.rstrip() + '\n// necro (casts in 8 directions too: arm.cx): tools/player_dirs_necro.py.\n'
    open(out, 'w').write(head + 'const PLAYER_DIRS=' + json.dumps(D, separators=(',', ':')) + ';\n'); print('wrote', out)


if __name__ == '__main__': main(sys.argv[1] if len(sys.argv) > 1 else SRC)
