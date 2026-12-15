"""Card P8, body type 3 (Art 1, Dec 15): the Shaman in 8 directions, built on the Wizard's pilot (tools/player_dirs_wizard.py):
standing, walking, his spear jab, bare punches, and his spells.
Model sheet off his approved view (PLAYER15.shaman.e.s): horn tips row 0, fur cap rows 1-4, eyes and paint row 5, chin row 6,
fur collar rows 7-8, belt row 10, hem rows 11-14, feet row 16. Head 9 wide (cols 3-11) and centred on col 7 in every view: his
approved face is 8 wide (cols 3-10), so turned it keeps that face exactly and shows one column of fur cap beside it.
What turns: two bone horns, the nearer one leaning out and the further one standing straighter (as approved); side-on only the
near one. War paint and beads are front only. From behind: fur cap, a dark nape, the fur collar.
Spear in the right hand, upright beside him; totem in the left.
arm.sw = the jab: the spear already levelled at the enemy and drawn back, a long straight thrust, then half way back. The angle
  never changes inside one jab, so the point travels along its own line (a stab, never a chop). No trail.
arm.mv = bare hands, the shared cycle: p1 right straight, p2 low right, p3 left cross (main = p1; he has no other melee move).
arm.cx / cxe = his spells, the Wizard's beats: spear raised, then pointed at the enemy; an open hand when unarmed.
Run: python3 tools/player_dirs_shaman.py <out.js>   (no path = the game's own file, after the owner's OK)"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from player_dirs_group1 import ORDER, LEGS, ELEGS, EHEM, SHOULDER, SRC, line
from player_dirs_wizard import W_HEM, bare_casts, relit

# ---------- the head, rows 0-6 ----------
HORN_S = ["..k.........k..", ".kBk.kkkkk.kBk.", "..kBkAAAAAkBk..", "...kBAaaaaBk..."]
HORN_R = ["..k........k...", ".kBk.kkkkkkBk..", "..kBkAAAAAkBk..", "...kBAaaaaBk..."]   # the viewer's left horn is the near one
HORN_L = ["...k........k..", "..kBkkkkkk.kBk.", "..kBkAAAAAkBk..", "...kBAaaaaBk..."]
HEAD = {
 's': HORN_S + ["...kAsssssQk...", "...kReRRReRk...", "...ksssssssk..."],
 'se': HORN_R + ["...kAAssssQk...", "...kAReRReRk...", "...kassssssk..."],
 'sw': HORN_L + ["...kAssssQQk...", "...kReRReRQk...", "...kssssssQk..."],
 'n': HORN_S + ["...kAAaaaQQk...", "...kAaaaaaQk...", "...kaQQQQQQk..."],
 'ne': HORN_L + ["...kAAaaaaQk...", "...kAaaaaQsk...", "...kaQQQQssk..."],
 'nw': HORN_R + ["...kAAaaaQQk...", "...ksAaaaaQk...", "...kssQQQQQk..."],
 'e': ["...k...........", "..kBkkkkkk.....", "...kBkAAAAk....", "....kBAaaaQk...", "....kAaasssk...", "....kAaaReRk...", "....kQassssk..."]}
HEAD['w'] = relit(HEAD['e'])

# ---------- rows 7-10. bare: both arms down; arm: the spear hand out; top: no right arm; topL: no left arm ----------
COL = {'s': "..kAAabsbaQQk..", 'se': "..kAAabsbsQQk..", 'sw': "..kAAsbsbaQQk..", 'n': "..kAAAaaaaQQk..", 'ne': "..kAAAaaaaQQk..", 'nw': "..kAAaaaaQQQk.."}
BEAD = {'s': 'aaabaaa', 'se': 'aaabbaa', 'sw': 'aabbaaa'}      # cols 4-10 of row 8


def front(v):
    c, b = COL[v], BEAD[v]
    return {'bare': [c, ".kHH%sndk." % b, ".kHnnnnnnNdndk.", ".ksHyyyyyyyNSk."],
            'arm': [c, ".kkH%sndk." % b, "kSsnnnnnnNdndk.", ".kkHyyyyyyyNSk."],
            'top': [c, "..kH%sndk." % b, "..kHnnnnnNdndk.", "..kHyyyyyyyNSk."],
            'topL': [c, ".kHH%sdk.." % b, ".kHnnnnnnNdk...", ".ksHyyyyyyyk..."]}


def back(v):
    c = COL[v]
    return {'bare': [c, ".kHHaaaaaaandk.", ".kHnNnnnnndndk.", ".ksHyyyyyyyNSk."],
            'arm': [c, ".kHHaaaaaaankk.", ".kHnNnnnnnNnnSk", ".ksHyyyyyyyNkk."],
            'top': [c, ".kHHaaaaaaadk..", ".kHnNnnnnnNdk..", ".ksHyyyyyyyNk.."],
            'topL': [c, "..kHaaaaaaandk.", "...kHnnnnndndk.", "...kyyyyyyyNSk."]}


BODY = {v: front(v) for v in BEAD}; BODY.update({v: back(v) for v in ('n', 'ne', 'nw')})
E7 = "...kAAaaasbk..."
BODY['e'] = {'bare': [E7, "...kHaaaabak...", "...kHnNHndNk...", "...kyyNSsNyk..."],
             'arm': [E7, "...kHaaHabakkk.", "...kHnnHnnnnnSk", "...kyyyykkkkkk."],
             'top': [E7, "...kHaaaabak...", "...kHnnnnNdk...", "...kyyyyyyyk..."]}
BODY['e']['topL'] = BODY['e']['bare']                          # his left arm is the far one
BODY['w'] = {k: relit(BODY['e'][k]) for k in ('bare', 'top')}  # west: the near arm is his left, the spear hand reaches out ahead
BODY['w']['bare'][2:] = ["...kNnHndNdk...", "...kyyNsSNyk..."]   # his left hand a little further back, so a tall totem stays off his face
b = BODY['w']['bare']; BODY['w']['arm'] = [b[0], ".kk" + b[1][3:], "kSnnn" + b[2][5:], ".kkk" + b[3][4:]]
BODY['w']['topL'] = BODY['w']['top']; BODY['w']['top'] = BODY['w']['bare']


def hem(v): return EHEM if v == 'e' else relit(EHEM) if v == 'w' else W_HEM


def top(v, kind): return HEAD[v] + BODY[v][kind] + hem(v)[:2]


def views(kind):
    V = {}
    for v in ORDER:
        legs = {f: (relit(g) if v == 'w' else g) for f, g in (ELEGS if v in 'ew' else LEGS).items()}
        V[v] = {f: HEAD[v] + BODY[v][kind] + hem(v) + legs[f] for f in 'sab'}
    return V


GRIP = {'s': [1, 9, 0, 0], 'se': [1, 9, 0, 0], 'sw': [1, 9, 0, 0], 'e': [13, 9, 1, 0], 'w': [1, 9, 0, 0], 'n': [13, 9, 0, 0], 'ne': [13, 9, 0, 0], 'nw': [13, 9, 0, 0]}
OFF = {'s': ['held', 12, 10, 1, 0, 0], 'se': ['held', 12, 10, 1, 0, 0], 'sw': ['held', 12, 10, 1, 0, 0], 'w': ['held', 8, 10, 1, 0, 0],
       'e': ['held', 11, 11, 0, 0, 0], 'n': ['held', 1, 10, 0, 0, 0], 'ne': ['held', 1, 10, 0, 0, 0], 'nw': ['held', 1, 10, 0, 0, 0]}

# ---------- the jab: (angle, (drawn-back fist, layer), (thrust fist, layer), lean, legs, arm hidden behind him) ----------
JAB = {'e': (1, 0), 'se': (1, 0), 's': (0, 1), 'sw': (-1, 0), 'w': (-1, 0), 'nw': (-1, 0), 'n': (0, -1), 'ne': (1, 0)}   # how he leans into it
JAB = {v: (None, None, None, l, 'b' if v in ('sw', 'ne') else 'a') for v, l in JAB.items()}
# view: angle, then drawn back / thrust: (fist, how much of the spear shows past it), arm behind him, spear in front (back, thrust).
# The spear slides through his hand (r), so the point ends inside an enemy at melee range in every direction and never
# comes out the far side (owner, Dec 15: "spear goes through the enemy on bottom row, top right and left feel off").
THRUST = {'e': (90, (4, 9), 7, (12, 9), 8, 0, 1, 1), 'se': (135, (3, 8), 5, (8, 12), 7, 0, 1, 1), 's': (153, (2, 7), 6, (4, 12), 7, 0, 1, 1),
          'sw': (225, (5, 9), 4, (2, 13), 5, 0, 0, 0), 'w': (270, (9, 9), 6, (1, 9), 7, 1, 0, 0), 'nw': (315, (9, 8), 5, (4, 4), 6, 1, 0, 0),
          'n': (346, (13, 9), 6, (12, 3), 7, 0, 0, 0), 'ne': (45, (11, 10), 3, (13, 7), 5, 0, 1, 1)}


def jab():
    o = {}
    for v in ORDER:
        deg, bk, r0, hit, r1, hide, f0, f1 = THRUST[v]; lean, leg = JAB[v][3:]; S = SHOULDER[v]
        half = (round(hit[0] * 0.5 + bk[0] * 0.5), round(hit[1] * 0.5 + bk[1] * 0.5))

        def beat(fist, r, f, s, l):
            b = {'a': line((S[0] + s[0], S[1] + s[1]), (fist[0] + s[0], fist[1] + s[1])), 'd': deg, 'r': r, 'bt': 5, 'f': f, 's': list(s), 'l': 'sab'.index(l)}
            if hide: b['h'] = 1
            return b
        o[v] = {'top': top(v, 'top'), 'b': [beat(bk, r0, f0, (-lean[0], 0), 's'), beat(hit, r1, f1, lean, leg), beat(half, r0, f1, (0, 0), leg)]}
    return {'T': [0.2, 0.08, 0.12], 'arm': 'n', 'v': o}


# ---------- bare hands: the fist is 2x2 skin (its top-left pixel), drawn with the arm ----------
LSH = {'e': (8, 8), 'se': (11, 8), 's': (11, 8), 'sw': (11, 8), 'w': (8, 8), 'nw': (3, 8), 'n': (3, 8), 'ne': (3, 8)}
#       right: drawn back, straight, low                     left: drawn back, cross
P_R = {'e': ((4, 9), (14, 8), (14, 11)), 'se': ((1, 9), (12, 10), (10, 13)), 's': ((1, 9), (4, 13), (6, 14)), 'sw': ((2, 10), (-2, 11), (-1, 13)),
       'w': ((9, 9), (-1, 8), (-1, 11)), 'nw': ((12, 10), (-1, 4), (-2, 7)), 'n': ((12, 10), (13, 0), (13, 4)), 'ne': ((11, 10), (15, 4), (15, 7))}
P_L = {'e': ((9, 9), (14, 8)), 'se': ((12, 9), (14, 11)), 's': ((12, 9), (9, 13)), 'sw': ((11, 10), (1, 12)),
       'w': ((9, 9), (-1, 8)), 'nw': ((1, 10), (-2, 4)), 'n': ((1, 10), (0, 0)), 'ne': ((1, 10), (14, 3))}
LEG = {'ne': 2, 'sw': 2}; BACK = ('n', 'ne', 'nw')


def punch(left, low=0):
    o = {}
    for v in ORDER:
        lean = JAB[v][3]; S = (LSH if left else SHOULDER)[v]; q = (P_L if left else P_R)[v]; hide = v in (('e', 'ne') if left else ('w', 'nw'))
        front_ = 0 if v in BACK or hide else 1
        if v == 'ne' and not left or v == 'nw' and left: front_ = 1

        def beat(p, s, l):
            x, y = p[0] + s[0], p[1] + s[1]; sx, sy = S[0] + s[0], S[1] + s[1]
            near = min(((x + i, y + j) for i in (0, 1) for j in (0, 1)), key=lambda t: (t[0] - sx) ** 2 + (t[1] - sy) ** 2)
            b = {'a': line((sx, sy), near), 'f': front_, 's': list(s), 'l': l, 'p': [[x, y, 'S'], [x + 1, y, 'S'], [x, y + 1, 's'], [x + 1, y + 1, 's']]}
            if hide: b['h'] = 1
            return b
        hit = q[1 + low]; half = (round((hit[0] + q[0][0]) / 2), round((hit[1] + q[0][1]) / 2) + (v in 'ew')); l = LEG.get(v, 1)
        o[v] = {'top': top(v, 'topL' if left else 'top'), 'b': [beat(q[0], (0, 0), 0), beat(hit, lean, l), beat(half, (0, 0), l)]}
    return {'T': [0.2, 0.08, 0.1], 'arm': 'n', 'v': o}


# ---------- spells with the spear: see player_dirs_wizard.py for the tables and the beats ----------
HIGH = {'s': (1, 6), 'se': (1, 6), 'sw': (1, 6), 'e': (14, 6), 'w': (0, 6), 'n': (13, 6), 'ne': (13, 6), 'nw': (13, 6)}
AIM = {'e': ((13, 8), 63, 1, 0, (0, 1)), 'se': ((5, 10), 135, 1, 0, (1, 0)), 's': ((2, 10), 153, 1, 0, (1, 0)), 'sw': ((-2, 13), 225, 0, 0, (1, 0)),
       'w': ((1, 8), 297, 0, 1, (0, 1)), 'nw': ((4, 4), 315, 0, 1, (1, 0)), 'n': ((12, 4), 346, 0, 0, (1, 0)), 'ne': ((13, 6), 45, 0, 0, (1, 0))}
SNAP = {'e': ((14, 9), 90, (1, 0)), 'se': ((8, 12), 135, (1, 0)), 's': ((4, 12), 166, (0, 1)), 'sw': ((-2, 14), 225, (-1, 0)),
        'w': ((0, 9), 270, (-1, 0)), 'nw': ((2, 3), 297, (-1, 0)), 'n': ((12, 3), 346, (0, -1)), 'ne': ((14, 5), 63, (1, 0))}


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
        o[v] = {'top': top(v, 'top'), 'b': [up(0, 2), up(0, 0), up(0, -1), beat((ax, ay), ad, af, ah), beat((ax + sk[0], ay + sk[1]), ad, af, ah),
                                            beat(sp, sd, af, ah, ss), up(out, 0), up(0, 0), up(0, -1), up(0, 2)]}
    return {'arm': 'n', 'v': o}


# the totem is a flat carved board facing the way he faces: side-on only its plain wooden edge shows, from behind its plain
# back; the carved face only in the three front views (owner, Dec 15)
SEEN = {'e': 'side', 'w': 'near', 'n': 'back', 'ne': 'back', 'nw': 'back'}
PICS = {'side': [["b", "o", "o", "H", "o"], ["c", "c", "o", "o", "H", "o"], ["c", "c", "c", "o", "o", "H", "o"], ["c", "c", "c", "c", "o", "o", "H", "o"]],
        'back': [[".b.", "bob", ".o.", ".H.", ".o."], ["ccc", "ccc", ".o.", ".o.", ".H.", ".o."], ["f..", "ccc", "ccc", ".o.", ".o.", ".H.", ".o."],
                 ["b.b", "ccc", "ccc", "ccc", ".o.", ".o.", ".H.", ".o."]]}
PICS['near'] = [['k' + r + 'k' for r in g] for g in PICS['side']]   # in front of his body it needs its own black edges (k)
GRIP['e'] = [14, 9, 1, 0]   # the spear a pixel further out, so the totem's edge stands clear between it and his face
OFF['e'] = ['held', 12, 9, 1, 0, 0]; OFF['w'] = ['held', 8, 11, 1, 0, 0]


def build(D, O):
    cx = casts(); p1 = punch(0)
    d = dict(views('bare'), arm={'V': views('arm'), 'w': GRIP, 'o': OFF, 'ov': SEEN, 'og': PICS, 'sh': {}, 'sw': jab(), 'mv': {'p1': p1, 'p2': punch(0, 1), 'p3': punch(1), 'main': p1},
                                 'cx': cx, 'cxe': bare_casts(cx)})
    for g in d['arm']['V']['e'].values():
        assert g[9].endswith('nSk'); g[9] = g[9][:-2] + 'nS'
    for V in (d, d['arm']['V']):
        for v in ORDER:
            for f in 'sab':
                g = V[v][f]; assert len(g) == 18 and all(len(r) == 15 for r in g), (v, f, [(i, r, len(r)) for i, r in enumerate(g) if len(r) != 15])
    for m in [d['arm']['sw'], cx] + list(d['arm']['mv'].values()):
        for v, t in m['v'].items(): assert len(t['top']) == 13 and all(len(r) == 15 for r in t['top']), (v, t['top'])
    return d


def main(out):
    head, body = open(SRC).read().split('const PLAYER_DIRS=', 1); D = json.loads(body.rstrip().rstrip(';')); D['shaman'] = build(D, None)
    if 'player_dirs_shaman' not in head: head = head.rstrip() + '\n// shaman (robe; spear jab, bare punches and casts in 8 directions): tools/player_dirs_shaman.py.\n'
    open(out, 'w').write(head + 'const PLAYER_DIRS=' + json.dumps(D, separators=(',', ':')) + ';\n'); print('wrote', out)


if __name__ == '__main__': main(sys.argv[1] if len(sys.argv) > 1 else SRC)
