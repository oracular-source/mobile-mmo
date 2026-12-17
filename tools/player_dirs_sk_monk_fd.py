"""Card P8b, the last one: the Monk's Feign Death in 8 directions (Art 1, Dec 17). The lying picture stays the approved one
(PLAYER15.monk fdl, breathing; js/anim.js monkLie), so every fall ends in it: flat on his back, across the screen.
  fd    stagger (the enemy-side arm thrown up, reeling away from the enemy) / knees go, already turning to the side he'll lie on /
        tipping back, hips on the ground. fdup: the same two beats backwards. ps: Perfect Split, up into an open palm.
Which side he lies on goes by the way he faced (SIDE, js/anim.js P8_LIE): right for e ne se s, left for w nw sw n, so he never
flips over as he lands. He also drifts a little away from an enemy above or below him (DRIFT, js/anim.js P8_LIE).
Run: python3 tools/player_dirs_sk_monk_fd.py <out.js>   (run after player_dirs_sk_monk.py)"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import player_dirs_monk as M, player_dirs_sk_monk as K
from player_dirs_sk_monk import A, P, fig, leg, two, HEAD, NONE, ORDER, BASE, SRC, LEFT, SQUAT, CROUCH, GUARD

SIDE = {'e': 1, 'ne': 1, 'se': 1, 's': 1, 'w': -1, 'nw': -1, 'sw': -1, 'n': -1}
DRIFT = {'s': -3, 'se': -2, 'sw': -2, 'e': 0, 'w': 0, 'ne': 2, 'nw': 2, 'n': 3}        # pixels down the screen by the time he lies there
TURN = {'s': 'se', 'n': 'nw'}                                                            # straight up or down he twists as his knees go

REEL = {'s': {'g': A('3,8 2,7 1,6 1,5', (0, 3)), 't': A('11,8 12,8 13,9', (13, 10))}, 'se': {'g': A('11,8 12,7 13,6', (13, 4)), 't': A('3,8 2,8 1,9', (-1, 9))},
        'e': {'g': A('9,8 10,7 11,6', (11, 4)), 't': A('4,8 3,8 2,9', (0, 9), 0)}, 'ne': {'g': A('11,8 12,7 13,6', (13, 4)), 't': A('3,8 2,8 1,9', (-1, 9))},
        'n': {'g': A('11,8 12,7 13,6', (13, 4)), 't': A('3,8 2,8 1,9', (-1, 9))}}
STUMBLE = {'s': ([4, 4, 3, 3], [9, 9, 9, 10]), 'se': ([4, 3, 2, 1], [8, 8, 8, 8]), 'e': ([4, 3, 2, 1], [7, 7, 7, 8]), 'ne': ([4, 3, 2, 1], [8, 8, 8, 8]), 'n': ([4, 4, 3, 3], [9, 9, 9, 10])}
LIMP = {'se': {'g': A('11,8 12,9 13,10', (13, 11)), 't': A('3,8 2,9 1,10', (0, 11))}, 'e': {'g': A('9,8 10,9 11,10', (11, 11)), 't': A('4,8 3,9 2,10', (1, 11), 0)},
        'ne': {'g': A('11,8 12,9 13,10', (13, 11)), 't': A('3,8 2,9 1,10', (0, 11))}}


def tip(v):
    """Half way down, drawn for lying to the right (head left): hips on the ground, back not there yet, one knee still up."""
    r = SIDE[v] > 0; u = TURN.get(v, v); H = HEAD[{'se': 'se', 'sw': 'sw', 'e': 'e', 'ne': 'e', 'w': 'w', 'nw': 'w'}[u]]; g = {}
    mx = (lambda x: x) if r else (lambda x: 14 - x)

    def put(pts, ring=0):
        own = {(mx(x), y) for (x, y), _ in pts}
        if ring:
            for x, y in own:
                for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                    if q in g and q not in own: g[q] = 'k'
        for (x, y), c in pts: g[(mx(x), y)] = c
    put([(p, 's') for p in P('0,14 -1,15 -2,15')] + [(p, 'W') for p in P('-3,15 -3,16 -2,16')])                         # the far arm, reaching back for the ground
    put([(p, 'w') for p in P('9,15 10,15 11,15 9,16 10,16 11,16')] + [(p, 'O') for p in P('12,14 12,15 12,16 13,15 13,16')])   # one leg out along the ground
    for y, x, row in ((12, 1, 'HnnN'), (13, 1, 'HnnnN'), (14, 2, 'HnnnN'), (15, 4, 'HTTTT'), (16, 5, 'HnnN')):
        put([((x + i, y), c if r or c not in 'HN' else {'H': 'N', 'N': 'H'}[c]) for i, c in enumerate(row)])
    put([(p, 'w') for p in P('8,14 9,14 9,13 10,13 10,12 11,12 11,13 12,13')] + [(p, 'O') for p in P('13,13 13,12 14,12 14,11')], 1)     # the other still in the air
    for y, row in enumerate(H):                                                                                   # his own head, dropped back: never mirrored, so the light stays
        for x, c in enumerate(row):
            if c not in '.k': g[(x - 6 if r else x + 6, y + 6)] = c
    put([(p, 's') for p in P('5,13 6,12 7,11')] + [(p, 'W') for p in P('8,10 9,10 8,9 9,9')], 1)                        # the near arm still up
    for x, y in list(g):
        if g[(x, y)] != 'k':
            for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)): g.setdefault(q, 'k')
    g = {q: c for q, c in g.items() if q[1] <= 17}; xs, ys = [q[0] for q in g], [q[1] for q in g]; x0, y0 = min(xs), min(ys)
    far = LEFT[u] == 't'; at = (mx(-2), 16) if far else (mx(8), 10)
    return {'fr': [x0, y0, [''.join(g.get((x, y), '.') for x in range(x0, max(xs) + 1)) for y in range(y0, max(ys) + 1)]], 'o': ['held', at[0], at[1], 0 if far else 1, 0, 0], 'l': 0}


def drift(o, d):
    if d: o['fr'][1] += d; o['o'][2] += d
    return o


def palm(v):
    """Perfect Split's strike: his right arm straight out, hand open (the stun). The arms are his OK'd straights."""
    u = BASE.get(v, v); m = v in BASE; k = 'l' if m else 'r'; b = M.MOVES[u]['LS' if m else 'RS'][1]; skin, fist, behind = b[k]
    hit = 't' if LEFT[v] == 'g' else 'g'; z = 1 - behind if v != 'w' else 1; lean = b['s']
    a = {hit: (skin, min(fist), z, 0, 'p' if u != 's' else 'd'), LEFT[v]: GUARD[u]['g' if hit == 't' else 't']}
    return fig(v, lean, two(*K.STANCE[u], 13), a)


def beats(v):
    u = BASE.get(v, v); d = DRIFT[v]; t = TURN.get(v, v); w = BASE.get(t, t); side = v not in 'ns'
    reel = fig(v, (-1, 0) if side else (0, 0), two(*STUMBLE[u], 13), REEL[u], hd=(-1, 0) if side else (0, -1 if v == 's' else 1))
    knees = fig(t, (-2, 3), two(*SQUAT[w], 15), LIMP[w], hd=(-1, 0))
    return drift(reel, round(d / 3)), drift(knees, round(d * 2 / 3)), drift(tip(v), d)


def moves():
    B = {v: beats(v) for v in ORDER}
    rise = lambda v: fig(v, (0, 1), two(*CROUCH[BASE.get(v, v)], 14), GUARD[BASE.get(v, v)])
    mv = {'fd': dict(K.table([0.14, 0.1, 0.08], lambda v: [dict(b) for b in B[v]]), free=1),      # free: he falls the way he already faces, no snap round to the enemy first
          'fdup': dict(K.table([0.06, 0.08], lambda v: [dict(B[v][2]), dict(B[v][1])]), free=1),
          'ps': K.table([0.08, 0.22], lambda v: [rise(v), palm(v)])}
    return mv


def build(D, O=None): D['monk']['arm']['mv'].update(moves()); return D


def main(out):
    head, body = open(SRC).read().split('const PLAYER_DIRS=', 1); D = json.loads(body.rstrip().rstrip(';')); build(D)
    if 'player_dirs_sk_monk_fd' not in head: head = head.rstrip() + '\n// monk Feign Death (arm.mv fd fdup ps): tools/player_dirs_sk_monk_fd.py (after player_dirs_sk_monk.py).\n'
    open(out, 'w').write(head + 'const PLAYER_DIRS=' + json.dumps(D, separators=(',', ':')) + ';\n'); print('wrote', out, os.path.getsize(out) // 1024, 'KB')


if __name__ == '__main__': main(sys.argv[1] if len(sys.argv) > 1 else SRC)
