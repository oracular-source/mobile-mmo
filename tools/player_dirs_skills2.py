"""Card P8b, group 1 (Art 1, Dec 15): every skill of the Paladin, the Shadow Knight and the Cleric in 8 directions.
The two knights wear the Warrior's body pixel for pixel, so his OK'd moves carry over with their own heads, weapons and shields
(tools/player_dirs_skills.py); the Cleric keeps his robe. New here:
  heavy  one slanted smash with a wide trail (Crusader Strike, Rending Blow: the level 10+ 'one big hit' upgrades)
  loh    Lay on Hands: weapon on his back, his open hand pressed to his own chest, gold light round it
  harm   Harm Touch: weapon on his back, his open hand drawn back, then driven at the enemy, red light round it
  daze   the Cleric's stun: a rising backhand with the mace, from his left hip up across the enemy (his swat goes the other way)
  cx/cxe the knights' spells: the same shared cast hold every robe uses (high for heals, pets; pointed at the enemy for the rest)
  mv     bare punches for all three
Which drawing plays for which skill: skillMove in js/anim.js; spells with their own move: spellMove there.
Run: python3 tools/player_dirs_skills2.py <out.js>   (no path = the game's own file, after the owner's OK)"""
import copy, json, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from player_dirs_group1 import ORDER, SRC, HACK, cleric_views, swing, line, relit
from player_dirs_skills import tops, bash, cleave, whirl, taunt, punch, one_arm, right, add, RS, LEAN, LEG, REST
from player_dirs_wizard import AIM, SNAP, HIGH, bare_casts
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MIRV = {'s': 's', 'n': 'n', 'se': 'sw', 'sw': 'se', 'ne': 'nw', 'nw': 'ne', 'e': 'w', 'w': 'e'}


def shield_forms(looks):
    """side / sidew: the shield seen edge-on as he drives it forward (rim and planks); back: its plain inner face."""
    out = {'side': [], 'sidew': [], 'back': []}
    for L in looks:
        g = L['g']; n = len(g); hy = next(i for i, r in enumerate(g) if 'H' in r); p = L['p']
        face = next(c for c in 'fwsp' if c in p) if any(c in p for c in 'fwsp') else 'r'; rim = 'r' if 'r' in p else 'q'
        E = [('H' if y == hy else rim) + (face if 0 < y < n - 1 else '.') + (rim if y == hy - 1 else '.') for y in range(n)]
        out['side'].append(E); out['sidew'].append([r[::-1] for r in E])
        out['back'].append([''.join(c if c in '.H' or c == rim else face for c in r) for r in g] if face != 'p' else list(g))
    return out


def casts(T):
    """The shared cast hold (beats: js/render.js p8Cast) with a knight's bare arms."""
    o = {}
    for v in ORDER:
        S = RS[v] if v != 'w' else (4, 8); hx, hy = HIGH[v]; out = 1 if hx > 7 else -1

        def beat(fist, deg, f, h=0, s=(0, 0)):
            b = {'a': line(add(S, s), add(fist, s)), 'd': deg, 'f': f, 's': list(s), 'l': 0}
            if h: b['h'] = 1
            return b
        up = lambda dx, dy: beat((hx + dx, hy + dy), 0, 1 if v == 'e' else 0, 1 if v == 'w' else 0)
        a, ad, af, ah, sk = AIM[v]; sp, sd, ss = SNAP[v]
        o[v] = {'top': T[v], 'b': [up(0, 2), up(0, 0), up(0, -1), beat(a, ad, af, ah), beat(add(a, sk), ad, af, ah), beat(sp, sd, af, ah, ss),
                                   up(out, 0), up(0, 0), up(0, -1), up(0, 2)]}
    return {'v': o}


def palm(p): x, y = p; return [[x, y, 'S'], [x + 1, y, 'S'], [x, y + 1, 's'], [x + 1, y + 1, 's']]


def light(p, hot, mid):
    """A few loose pixels of light round an open hand (a spell, so it may glow)."""
    x, y = p; return [[x + i, y + j, hot] for i, j in ((-1, -1), (2, -1), (-1, 2), (2, 2))] + [[x + i, y + j, mid] for i, j in ((0, -2), (1, 3), (-2, 1), (3, 0))]


def hand(v, p, f, h, s, l, glow=None, rest=True, lit=0):
    S = add(RS[v], s); q = add(p, s); near = min(((q[0] + i, q[1] + j) for i in (0, 1) for j in (0, 1)), key=lambda t: (t[0] - S[0]) ** 2 + (t[1] - S[1]) ** 2)
    b = {'a': line(S, near), 'p': palm(q), 'f': f, 's': list(s), 'l': l}
    if h: b['h'] = 1
    if rest: w = REST[v]; b['w'] = [w[0] + s[0], w[1] + s[1], w[2], w[3]]
    if glow: b['x'] = light(q, *glow) + ([[t[0], t[1], glow[0] if t[2] == 'S' else glow[1]] for t in palm(q)] if lit else []); b['xb'] = 0 if f or lit else 1
    return b


# drawn back, thrust out, in front, arm behind him
TOUCH = {'e': ((3, 8), (14, 7), 1, 0), 'se': ((1, 8), (10, 11), 1, 0), 's': ((1, 8), (4, 13), 1, 0), 'sw': ((3, 9), (-1, 11), 1, 0),
         'w': ((9, 8), (-1, 7), 0, 1), 'nw': ((12, 8), (0, 2), 0, 1), 'n': ((13, 8), (11, 0), 0, 0), 'ne': ((11, 9), (14, 3), 1, 0)}


def harm(T):
    G = ('#ff6a5a', '#a3252f'); o = {}
    for v in ORDER:
        a, b, f, h = TOUCH[v]; L = LEAN[v]
        o[v] = {'top': T[v], 'b': [hand(v, a, f, h, (-L[0], 0), 0, G, lit=v not in ('w', 'nw')), hand(v, b, f, h, L, LEG[v], G, lit=1), hand(v, b, f, h, L, LEG[v])]}
    return {'T': [0.3, 0.16, 0.12], 'v': o}


# hand lifted, then on his chest; from behind only the bent arm shows
CHEST = {'e': ((11, 6), (9, 9), 1, 0), 'se': ((1, 5), (6, 9), 1, 0), 's': ((1, 5), (6, 9), 1, 0), 'sw': ((1, 5), (5, 9), 1, 0),
         'w': ((1, 6), (3, 9), 0, 1), 'nw': ((13, 5), (9, 9), 0, 1), 'n': ((13, 5), (9, 9), 0, 1), 'ne': ((13, 5), (10, 9), 0, 1)}


def loh(T):
    G = ('#fff3c4', '#ffd27a'); o = {}
    for v in ORDER:
        a, b, f, h = CHEST[v]
        two = lambda on: hand(v, b, f, h, (0, 0), 0, G if on else None)
        o[v] = {'top': T[v], 'b': [hand(v, a, f if v in ('e', 'se', 's', 'sw') else 0, 0 if v in ('nw', 'n', 'ne') else h, (0, 0), 0), two(1), two(0), two(1), two(0)]}
    return {'T': [0.22, 0.14, 0.1, 0.18, 0.12], 'v': o}


def mace_taunt(T, T2):
    """The Warrior's taunt; side-on the mace's big head is kept below his chin (a blade is thin, a mace hid his face)."""
    m = taunt(T, T2)
    for v, fist, deg in (('e', (6, 12), 55), ('w', (8, 12), -55)):
        for i in (1, 3):
            b = m['v'][v]['b'][i]; b['a'] = line(RS[v], fist); b['d'] = deg
    return m


def heavy(T, arm=None):
    B = {v: [tuple(b) for b in HACK[v]] for v in ORDER}; m = swing(T, B, [0.28, 0.08, 0.18], arm)
    for v in ORDER:
        for b in m['v'][v]['b'][1:]: b['tw'] = 1
    return m


# fist, angle, in front, arm behind him, trail back to: from his left hip, up across the enemy, ends high on his right
BACKHAND = {'e': (((9, 11), 205, 1, 0, None), ((13, 8), 80, 1, 0, 180), ((11, 4), 10, 1, 0, 75)),
            'se': (((9, 12), 110, 2, 0, None), ((7, 12), 165, 2, 0, 100), ((1, 8), 270, 1, 0, 175)),
            's': (((9, 11), 110, 2, 0, None), ((4, 13), 180, 1, 0, 100), ((0, 8), 285, 1, 0, 190)),
            'sw': (((7, 12), 145, 2, 0, None), ((1, 11), 235, 1, 0, 150), ((1, 5), 330, 0, 0, 240)),
            'w': (((3, 12), 190, 0, 1, None), ((0, 8), 280, 0, 1, 190), ((3, 3), 350, 0, 1, 285)),
            'nw': (((3, 8), 255, 0, 1, None), ((4, 3), 315, 0, 1, 250), ((11, 2), 385, 0, 0, 325)),
            'n': (((4, 7), 280, 0, 1, None), ((10, 2), 350, 0, 0, 285), ((13, 6), 420, 0, 0, 355)),
            'ne': (((8, 4), 320, 0, 0, None), ((13, 5), 405, 0, 0, 325), ((13, 10), 480, 1, 0, 410))}


def daze(T):
    o = {}
    for v in ORDER:
        L = LEAN[v]; B = []
        for i, (fist, deg, f, h, t) in enumerate(BACKHAND[v]): B.append(right(v, fist, deg, f, L if i else (-L[0], 0), LEG[v] if i else 0, h, t))
        o[v] = {'top': T[v], 'b': B}
    return {'T': [0.27, 0.08, 0.16], 'arm': 'n', 'v': o}


def punches(T, bare, arm=None):
    p1 = punch(T, bare, 0); mv = {'p1': p1, 'p2': punch(T, bare, 0, 1), 'p3': punch(T, bare, 1), 'main': p1, 'skill': p1}
    if arm:
        for m in mv.values(): m['arm'] = arm
    return mv


def build(D, O):
    for cls in ('paladin', 'shadowknight'):
        d = D[cls] = copy.deepcopy(D[cls]); A = d['arm']; T, T2 = tops(A['sw']); bare = {k: {v: one_arm(d, v, k) for v in ORDER} for k in 'lr'}
        A['sh'].update(shield_forms(O[cls]['looks'])); cx = A['cx'] = casts(T); A['cxe'] = bare_casts(dict(cx, arm=None)); A['cxe'].pop('arm')
        A['mv'] = punches(T, bare)
        A['sk'] = ({'hbash': bash(T, T2), 'taunt': mace_taunt(T, T2), 'dstrike': cleave(T), 'whirl': whirl(T, A['sw']), 'heavy': heavy(T), 'loh': loh(T)} if cls == 'paladin'
                   else {'dcleave': cleave(T), 'heavy': heavy(T), 'harm': harm(T)})
    d = D['cleric'] = copy.deepcopy(D['cleric']); A = d['arm']; T = {v: g['s'][:13] for v, g in cleric_views('top').items()}; B = {v: g['s'][:13] for v, g in cleric_views('bare').items()}
    noleft = {v: T[v][:7] + relit(T[MIRV[v]][7:]) for v in ORDER}; noleft['e'] = B['e']; noleft['w'] = T['w']   # his left arm gone, the right one kept
    noright = dict(T, w=B['w'])
    cx = A['cx'] = dict(casts(T), arm='n'); A['cxe'] = bare_casts(cx); A['mv'] = punches(T, {'l': noright, 'r': noleft}, 'n'); A['sk'] = {'daze': daze(T)}
    for c in ('paladin', 'shadowknight', 'cleric'):
        A = D[c]['arm']
        for m in list(A['sk'].values()) + list(A['mv'].values()) + [A['cx'], A['cxe']]:
            for v, t in m['v'].items():
                for k in ('top', 'top2'):
                    if k in t: assert len(t[k]) == 13 and all(len(r) == 15 for r in t[k]), (c, v, k, t[k])
                if 'T' in m: assert len(t['b']) == len(m['T'])


def main(out):
    head, body = open(SRC).read().split('const PLAYER_DIRS=', 1); D = json.loads(body.rstrip().rstrip(';'))
    O = json.loads(subprocess.check_output(['node', '-e', "const s=require('fs').readFileSync(process.argv[1],'utf8').replace(/^const /gm,'global.');(0,eval)(s);process.stdout.write(JSON.stringify(OFFHAND_LOOKS))",
                                            os.path.join(ROOT, 'js/data/offhands.js')]))
    build(D, O)
    if 'player_dirs_skills2' not in head: head = head.rstrip() + '\n// paladin, shadowknight, cleric skills and casts: tools/player_dirs_skills2.py (after group1 and skills).\n'
    open(out, 'w').write(head + 'const PLAYER_DIRS=' + json.dumps(D, separators=(',', ':')) + ';\n'); print('wrote', out, os.path.getsize(out) // 1024, 'KB')


if __name__ == '__main__': main(sys.argv[1] if len(sys.argv) > 1 else SRC)
