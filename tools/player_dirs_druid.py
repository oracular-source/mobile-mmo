"""Card P8, the robes (Art 1, Dec 15): the Druid in 8 directions: standing, walking and his main attack, a spell (Thornlash),
so his casts are drawn in 8 directions too. Built from the Wizard (tools/player_dirs_wizard.py): same legs, hem, arm and
aim tables; only what is the Druid's own is here.
Model sheet off his approved view (PLAYER15.druid.e.s): three leaf tips rows 0-1, crown row 2, hair row 3, face rows 4-6 (eyes
row 5), shoulders row 7, belt row 10, hem rows 11-14, feet row 16. His approved head is 8 wide; here it is 9 (cols 3-11), like
every class that turns, so it sits centred on col 7.
What turns: the crown goes all round his head, its tips shift one pixel toward the back of his head; from behind brown hair
and no face; side-on one eye, hair behind. The vine is on the front of the robe only and slides with the front.
Crook in the right hand, leafy sprig in the left. The crook's hook curls to the viewer's right, so where he holds it on the
viewer's left (s, se, sw, w) it would curl behind his head: see LEAN.
Run: python3 tools/player_dirs_druid.py <out.js>   (no path = the game's own file, after the owner's OK)"""
import importlib.util, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from player_dirs_group1 import ORDER, SRC, flip, relit
# a private copy of the Wizard's tool: the Druid's tables go on it, the Wizard's own stay untouched
_s = importlib.util.spec_from_file_location('druid_base', os.path.join(HERE, 'player_dirs_wizard.py')); R = importlib.util.module_from_spec(_s); _s.loader.exec_module(R)

TIPS = {'mid': ["....k..k..k....", "...kLkkLkkLk..."], 'left': ["...k..k..k.....", "..kLkkLkkLk...."]}
TIPS['right'] = flip(TIPS['left'])
HAIR = "...khhhhhhhk..."
HEAD = {   # rows 0-6; o = the hair's shaded side
 's': TIPS['mid'] + ["...kLhLLLhLk...", HAIR, "...khssssshk...", "...kssesessk...", "...ksssssssk..."],
 'se': TIPS['left'] + ["...kLhLLhLLk...", HAIR, "...khhsssshk...", "...khsessesk...", "...ksssssssk..."],
 'n': TIPS['mid'] + ["...kLhLLLhLk...", HAIR, "...khhhhhhok...", "...khhhhhook...", "...kkhhhookk..."],
 'ne': TIPS['left'] + ["...kLhLLhLLk...", HAIR, "...khhhhhhsk...", "...khhhhossk...", "...kkhhosskk..."],
 'nw': TIPS['right'] + ["...kLLhLLhLk...", HAIR, "...kshhhhhok...", "...ksshhhook...", "...kksshookk..."],
 'e': ["....k..k.k.....", "...kLkkLkLk....", "....kLhLLhLk...", "....khhhhhhk...", "....khhhsssk...", "....khhssesk...", "....kohssssk..."]}
HEAD['sw'] = flip(HEAD['se']); HEAD['w'] = flip(HEAD['e'])
TOP = "..kHHnnnnNNnk.."
FRONT = {'bare': [TOP, ".kHnNnnnnNdndk.", ".kHnNnnnnNdndk.", ".ksHyyyyyyyNSk."],   # rows 7-10
         'arm': [TOP, ".kkHnnnnnNdndk.", "SsHnnnnnnNdndk.", ".kkHyyyyyyyNSk."],
         'top': [TOP, "..kHnnnnnNdndk.", "..kHnnnnnNdndk.", "..kHyyyyyyyNSk."]}
BACK = {'bare': FRONT['bare'],
        'arm': [TOP, ".kHnNnnnnnNndkk", ".kHnNnnnnnNnnsS", ".ksHyyyyyyyNkk."],
        'top': [TOP, ".kHnNnnnnnNdk..", ".kHnNnnnnnNdk..", ".ksHyyyyyyyNk.."]}
EAST = {'bare': ["....kHHnnNk....", "...kHnNHndNk...", "...kHnNHndNk...", "...kyyNSsNyk..."],
        'arm': ["....kHHnnNk....", "...kHnNHndkkkk.", "...kHnNHnnnnnSk", "...kyyyykkkkkk."],
        'top': ["....kHHnnNk....", "...kHnnnnNdk...", "...kHnnnnNdk...", "...kyyyyyyyk..."]}
WEST = {k: relit(EAST[k]) for k in ('bare', 'top')}
WEST['arm'] = [WEST['bare'][0], ".kk" + WEST['bare'][1][3:], "Ssnnn" + WEST['bare'][2][5:], ".kkk" + WEST['bare'][3][4:]]
BODY = {'s': FRONT, 'se': FRONT, 'sw': FRONT, 'n': BACK, 'ne': BACK, 'nw': BACK, 'e': EAST, 'w': WEST}
VINE = {'s': (5, 7, 6), 'se': (6, 8, 7), 'sw': (4, 6, 5), 'e': (9, 10, 9), 'w': (5, 4, 5)}   # column of the vine on hem rows 11-13
R.HEAD, R.BODY = HEAD, BODY


def vine(rows, v):
    """The Wizard's plain hem (rows 11-) with the Druid's vine on it."""
    for i, x in enumerate(VINE.get(v, ())):
        if 11 + i < len(rows): r = rows[11 + i]; rows[11 + i] = r[:x] + 'G' + r[x + 1:]
    return rows


def views(kind):
    V = R.views(kind)
    for v in ORDER:
        for f in 'sab': vine(V[v][f], v)
    return V


# He carries the crook leaning a little outward (one pixel every four), the same in all 8 views and while he holds it up to cast:
# upright, the hook curls behind his head from the front and only a bare pole shows. From the front his hand is one pixel
# further out than the Wizard's for the same reason, and from behind so the crook's foot stays clear of the robe.
LEAN = {v: 14 if v in ('n', 'ne', 'nw', 'e') else -14 for v in ORDER}
GRIP = {v: [0 if LEAN[v] < 0 else g[0] if v == 'e' else 14, g[1], g[2], LEAN[v]] for v, g in R.GRIP.items()}
OFF = dict(R.OFF, e=['held', 13, 12, 0, 0, 0])   # a pixel further out than the Wizard's orb, or the arm and crook hide the sprig
R.HIGH = dict(R.HIGH, s=(0, 6), se=(0, 6), sw=(0, 6), n=(14, 6), ne=(14, 6), nw=(14, 6))


def casts():
    cx = R.casts()
    for v in ORDER:
        vine(cx['v'][v]['top'], v)
        for i in (0, 1, 2, 6, 7, 8, 9): cx['v'][v]['b'][i]['d'] = LEAN[v]   # the raised beats (3-5 point at the enemy)
    return cx


def build(D, O):
    cx = casts(); d = dict(views('bare'), arm={'V': views('arm'), 'w': GRIP, 'o': OFF, 'sh': {}, 'cx': cx, 'cxe': R.bare_casts(cx)})
    for V in (d, d['arm']['V']):
        for v in ORDER:
            for f in 'sab':
                g = V[v][f]; assert len(g) == 18 and all(len(r) == 15 for r in g), (v, f, [(i, r, len(r)) for i, r in enumerate(g) if len(r) != 15])
    assert all(len(t['top']) == 13 and len(r) == 15 for t in cx['v'].values() for r in t['top'])
    return d


def main(out):
    head, body = open(SRC).read().split('const PLAYER_DIRS=', 1); D = json.loads(body.rstrip().rstrip(';')); D['druid'] = build(D, None)
    if 'player_dirs_druid' not in head: head = head.rstrip() + '\n// druid: tools/player_dirs_druid.py.\n'
    open(out, 'w').write(head + 'const PLAYER_DIRS=' + json.dumps(D, separators=(',', ':')) + ';\n'); print('wrote', out)


if __name__ == '__main__': main(sys.argv[1] if len(sys.argv) > 1 else SRC)
