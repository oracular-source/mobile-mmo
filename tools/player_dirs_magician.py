"""Card P8, the robes (Art 1, Dec 15): the Magician in 8 directions: standing, walking and his casts (Elemental Lash, his main
attack, is a spell). Copied from the Wizard (tools/player_dirs_wizard.py): same casts, same legs, same beats.
Model sheet off his approved view (PLAYER15.magician.e.s): flame rows 0-6, 9 wide at row 6 (cols 3-11), face rows 7-9, shoulders
row 10, belt row 12, hem rows 13-14 (12 rows of hat and face against the Wizard's 7, so a shorter robe), feet row 16.
Like the Wizard, the approved body sat half a pixel left: here every view is centred on col 7, so he doesn't wobble.
What turns: the flame's point bends to his RIGHT (viewer's left from the front, viewer's right from behind, trailing side-on);
the dark hair edge and the two red bands down the robe show from the front only; from behind there is only the red hood, and
a darker edge on the side he looks to.
Short scepter in the right hand, its grip by his shoulder (row 11), so its head stands beside the hood. Casting, it is too short
to clear him from where the Wizard holds his staff, so the fist itself goes out further (AIM, SNAP below).
The book hangs at his left side and stays there while he casts (owner's rule).
Run: python3 tools/player_dirs_magician.py <out.js>   (no path = the game's own file, after the owner's OK)"""
import importlib.util, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from player_dirs_group1 import ORDER, LEGS, ELEGS, SRC, flip, relit
# our own copy of the Wizard's module: its casts() and bare_casts() read the tables set on it at the bottom of this file
_s = importlib.util.spec_from_file_location('wizard_for_magician', os.path.join(HERE, 'player_dirs_wizard.py')); WZ = importlib.util.module_from_spec(_s); _s.loader.exec_module(WZ)

FLAME = [".......k.......", "......kRk......", "......kRRk.....", ".....kRRRk.....", ".....kRrRRk....", "....kRRrRRRk...", "...khRRRRRhk..."]
BACK = flip(FLAME[:6])
HEAD = {   # rows 0-9
 'se': FLAME + ["...khssssshk...", "...khsessesk...", "...kkssssssk..."],
 's': FLAME + ["...khssssshk...", "...kssesessk...", "...ksssssssk..."],
 'sw': FLAME + ["...khssssshk...", "...ksesseshk...", "...ksssssskk..."],
 'n': BACK + ["...kRRRrRRrk...", "...kRRRRRRrk...", "...kRRRRRrrk...", "...kkRRRrrkk..."],
 'ne': BACK + ["...kRRRRrRrk...", "...kRRRRRrrk...", "...kRRRRRrhk...", "...kkRRRrhkk..."],
 'nw': BACK + ["...kRRrRRRrk...", "...krRRRRRrk...", "...khrRRRrrk...", "...kkhRRrrkk..."],
 'e': [".......k.......", "......kRk......", ".....kRRk......", ".....kRRRk.....", ".....kRRrRk....", "....kRRRrRRk...", "....kRRRrhhk...",
       "....kRRrhssk...", "....kRRrsesk...", "....kRRrssssk.."]}
HEAD['w'] = relit(HEAD['e'])
BODY = {   # rows 10-12. bare: both arms down; arm: the scepter hand out; top: no right arm (casts draw their own)
 's': {'bare': ["..kHHRsssRndk..", ".kHHnRnnnRdndk.", ".ksnyRyyyRyNSk."],
       'arm': [".kkHHRsssRndk..", "kSsnnRnnnRdndk.", ".kkHyRyyyRyNSk."],
       'top': ["..kHHRsssRndk..", "..kHnRnnnRdndk.", "..kHyRyyyRyNSk."]},
 'se': {'bare': ["..kHHRsssRndk..", ".kHHnnRnnRdndk.", ".ksnyyRyyRyNSk."],
        'arm': [".kkHHRsssRndk..", "kSsnnnRnnRdndk.", ".kkHyyRyyRyNSk."],
        'top': ["..kHHRsssRndk..", "..kHnnRnnRdndk.", "..kHyyRyyRyNSk."]},
 'sw': {'bare': ["..kHHRsssRndk..", ".kHHnRnnRndndk.", ".ksnyRyyRyyNSk."],
        'arm': [".kkHHRsssRndk..", "kSsnnRnnRndndk.", ".kkHyRyyRyyNSk."],
        'top': ["..kHHRsssRndk..", "..kHnRnnRndndk.", "..kHyRyyRyyNSk."]},
 'n': {'bare': ["..kHnRRRRrNdk..", ".kHnNnnnnNdndk.", ".ksHyyyyyyyNSk."],
       'arm': ["..kHnRRRRrNdkk.", ".kHnNnnnnnNnnSk", ".ksHyyyyyyyNkk."],
       'top': ["..kHnRRRRrNdk..", ".kHnNnnnnnNdk..", ".ksHyyyyyyyNk.."]},
 'e': {'bare': ["....kHHnnRNk...", "...kHnNHndRk...", "...kyyNSsNRk..."],
       'arm': ["....kHHnnRNkkk.", "...kHnnHnnnnnSk", "...kyyyykkkkkk."],
       'top': ["....kHHnnRNk...", "...kHnnnnnRk...", "...kyyyyyyRk..."]}}
BODY['ne'] = BODY['nw'] = BODY['n']
BODY['w'] = {k: relit(BODY['e'][k]) for k in ('bare', 'top')}   # side-on west: the near arm is his left, the scepter hand reaches out ahead
_w = BODY['w']['bare']; BODY['w']['arm'] = [".kkk" + _w[0][4:], "kSnnR" + _w[1][5:], ".kkk" + _w[2][4:]]
HEM = {'s': ["..kHnRnnnRNdk..", "..kHnnnnNNNdk.."], 'se': ["..kHnnRnnRNdk..", "..kHnnnnNNNdk.."], 'sw': ["..kHnRnnRNNdk..", "..kHnnnnNNNdk.."],
       'n': ["..kHnnnnnNNdk..", "..kHnnnnNNNdk.."], 'e': ["...kHnnnnRdk...", "..kHnnnnNNdk..."]}
HEM['ne'] = HEM['nw'] = HEM['n']; HEM['w'] = relit(HEM['e'])


def views(kind):
    V = {}
    for v in ORDER:
        legs = {f: (relit(g) if v == 'w' else g) for f, g in (ELEGS if v in 'ew' else LEGS).items()}
        V[v] = {f: HEAD[v] + BODY[v][kind] + HEM[v] + legs[f] for f in 'sab'}
    return V


GRIP = {'s': [1, 11, 0, 0], 'se': [1, 11, 0, 0], 'sw': [1, 11, 0, 0], 'e': [13, 11, 1, 18], 'w': [1, 11, 0, 0], 'n': [13, 11, 0, 0], 'ne': [13, 11, 0, 0], 'nw': [13, 11, 0, 0]}
# the book: its top-left corner in his left hand; from behind it is turned a quarter, so it hangs outward on the viewer's left
OFF = {'s': ['held', 12, 12, 1, 0, 0], 'se': ['held', 12, 12, 1, 0, 0], 'sw': ['held', 12, 12, 1, 0, 0], 'w': ['held', 7, 12, 1, 0, 0],
       'e': ['held', 11, 12, 0, 0, 0], 'n': ['held', 2, 12, 0, 0, 90], 'ne': ['held', 2, 12, 0, 0, 90], 'nw': ['held', 2, 12, 0, 0, 90]}
# casting, the Wizard's tables (see there), moved down to his shoulders and reaching further
WZ.HEAD, WZ.BODY = HEAD, BODY
WZ.SHOULDER = {'e': (10, 11),   # from his chest, or the raised arm crosses his face
                'w': (4, 11), **{v: (4, 11) for v in ('se', 's', 'sw')}, **{v: (10, 11) for v in ('n', 'ne', 'nw')}}
WZ.HIGH = {'s': (1, 7), 'se': (1, 7), 'sw': (1, 7), 'e': (14, 8), 'w': (0, 8), 'n': (13, 7), 'ne': (13, 7), 'nw': (13, 7)}
WZ.AIM = {'e': ((14, 11), 63, 1, 0, (0, 1)), 'se': ((9, 14), 135, 1, 0, (1, 0)), 's': ((3, 14), 153, 1, 0, (1, 0)), 'sw': ((0, 13), 225, 0, 0, (1, 0)),
          'w': ((0, 11), 297, 0, 1, (0, 1)), 'nw': ((2, 6), 315, 0, 1, (1, 0)), 'n': ((12, 4), 346, 0, 0, (1, 0)), 'ne': ((13, 8), 45, 0, 0, (1, 0))}
WZ.SNAP = {'e': ((15, 11), 90, (1, 0)), 'se': ((10, 15), 135, (1, 0)), 's': ((5, 16), 166, (0, 0)), 'sw': ((-1, 14), 225, (-1, 0)),
           'w': ((-1, 11), 270, (-1, 0)), 'nw': ((1, 5), 297, (-1, 0)), 'n': ((12, 2), 346, (0, 0)), 'ne': ((14, 7), 63, (1, 0))}
WZ.PALM_HIGH = {'s': (0, 6), 'se': (0, 6), 'sw': (0, 6), 'e': (13, 6), 'w': (0, 6), 'n': (13, 6), 'ne': (13, 6), 'nw': (13, 6)}
WZ.PALM = {'e': (14, 10), 'se': (7, 14), 's': (4, 14), 'sw': (0, 12), 'w': (-1, 10), 'nw': (0, 5), 'n': (12, 3), 'ne': (15, 6)}
PUSHED = {'e': (14, 10), 'se': (8, 15), 's': (4, 15), 'sw': (0, 13), 'w': (-1, 10), 'nw': (0, 4), 'n': (12, 1), 'ne': (15, 5)}   # the open hand as the bolt leaves
WZ.PUSH = {v: (1 if 'e' in v else -1 if 'w' in v else 0, 0) for v in ORDER}   # he only leans sideways (see casts)


def casts():
    cx = WZ.casts()
    for t in cx['v'].values(): t['top'] = t['top'][:13]   # his head and body already fill rows 0-12: no hem rows in the upper half
    # his belt is row 12, right where the game splits upper body and legs, so a lean straight up or down would hide or double
    # it: facing down only his head dips (a row of shoulder goes), facing up only the arm goes higher
    cx['v']['s']['b'][5]['tp'] = ['.' * 15] + HEAD['s'] + BODY['s']['top'][1:]
    return cx


def bare_casts(cx):
    o = WZ.bare_casts(cx); aim = WZ.PALM; WZ.PALM = PUSHED; far = WZ.bare_casts(cx); WZ.PALM = aim
    for v in ORDER: o['v'][v]['b'][5] = far['v'][v]['b'][5]
    o['v']['s']['b'][5]['tp'] = cx['v']['s']['b'][5]['tp']; return o


# from behind the book is tucked upright against his side, spine out, his hand under it (owner, Dec 15: it stuck out like a plate)
SEEN = {v: 'back' for v in ('n', 'ne', 'nw')}
PICS = {'back': [["pp", "cc", "cc", "Hc"], ["pp", "cc", "sc", "cc", "Hc"], ["pp", "yy", "cc", "sc", "Hc"], ["pp", "yy", "cg", "cg", "yy", "Hc"]]}
for _v in SEEN: OFF[_v] = ['held', 1, 13, 1, 0, 0]


def build(D, O):
    cx = casts(); d = dict(views('bare'), arm={'V': views('arm'), 'w': GRIP, 'o': OFF, 'ov': SEEN, 'og': PICS, 'sh': {}, 'cx': cx, 'cxe': bare_casts(cx)})
    for V in (d, d['arm']['V']):
        for v in ORDER:
            for f in 'sab':
                g = V[v][f]; assert len(g) == 18 and all(len(r) == 15 for r in g), (v, f, [(i, r, len(r)) for i, r in enumerate(g) if len(r) != 15])
    assert all(len(t['top']) == 13 and len(r) == 15 for t in d['arm']['cx']['v'].values() for r in t['top'])
    return d


def main(out):
    head, body = open(SRC).read().split('const PLAYER_DIRS=', 1); D = json.loads(body.rstrip().rstrip(';')); D['magician'] = build(D, None)
    if 'player_dirs_magician' not in head: head = head.rstrip() + '\n// magician (casts in 8 directions, arm.cx): tools/player_dirs_magician.py.\n'
    open(out, 'w').write(head + 'const PLAYER_DIRS=' + json.dumps(D, separators=(',', ':')) + ';\n'); print('wrote', out)


if __name__ == '__main__': main(sys.argv[1] if len(sys.argv) > 1 else SRC)
