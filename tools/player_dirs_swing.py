"""Draft (Art 1, card P8, Dec 14 evening): the armed Warrior's MAIN SWING in 8 directions, right-handed. Pilot: one attack,
not in the game. Same beats as today's swing (js/anim.js ATK_T warrior main: 0.2 s wind-up, 0.08 s strike): the sword goes
up and back, then comes down toward where he faces. Built on the approved armed bodies (player_dirs_armed.py round 7): same
head, torso, legs and shield; only the sword arm, the sword's angle and the stride change.
Angles are clockwise from straight up and use only clean slants (45 and 27 degrees off a quarter turn, tiltRows in render.js).
Run: python3 tools/player_dirs_swing.py -> docs/media/clips/<TAG>*.gif"""
import json, os, sys
_a = sys.argv; sys.argv = [_a[0], '--game-lib', '--notes-lib']
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import player_dirs_pilot as P
import importlib.util
from PIL import Image
src = open(os.path.join(P.HERE, 'player_dirs_armed.py')).read().replace("if __name__ == '__main__'", 'if False')
A = {'__name__': 'armed', '__file__': os.path.join(P.HERE, 'player_dirs_armed.py')}
exec(compile(src, 'player_dirs_armed.py', 'exec'), A)
TAG = 'v0.528-p8s1-'
ORDER = A['ORDER']; INK = '#0b0a0f'
PAD = 12; CW = 15 + PAD * 2; CH = 18 + PAD + 6

# view: (shoulder, wind (fist, angle, front), strike (fist, angle, front, body shift, legs))
SW = {
 'e':  ((7, 8),  ((5, 5), -45, 1),  ((12, 9), 108, 1, (1, 0), 'a')),
 'se': ((4, 8),  ((2, 5), -27, 0),  ((8, 11), 135, 1, (1, 0), 'a')),
 's':  ((4, 8),  ((2, 5), -27, 0),  ((6, 11), 180, 1, (0, 1), 'a')),
 'sw': ((4, 8),  ((2, 5), 27, 0),   ((1, 11), 225, 1, (-1, 0), 'b')),
 'w':  ((4, 8),  ((4, 4), 45, 0),   ((1, 9), 252, 0, (-1, 0), 'a')),
 'nw': ((10, 8), ((12, 5), 45, 0),  ((11, 2), -45, 0, (-1, 0), 'a')),
 'n':  ((10, 8), ((12, 6), 135, 1), ((11, 4), 0, 0, (0, -1), 'a')),
 'ne': ((10, 8), ((11, 5), -27, 1), ((13, 7), 45, 1, (1, 0), 'b')),
}


# ROUND 2 (owner, Dec 14 21:25: "north and south look like it's bonking with the sword instead of slashing"): round 1 only
# went straight up and down there. Now three beats: up over the right shoulder, a diagonal CUT across the enemy, and a FOLLOW
# through to his other side, so the blade travels sideways. B adds a short steel trail along the path the tip just took
# (flat steel colours, no glow: physical hits never glow). (fist, angle, front, body shift, legs, arm behind him, trail to)
# ROUND 3 (owner, Dec 14 21:40: "looks good ... go with B"): every direction gets the trail and the follow-through. The path
# keeps turning the way each swing already went (clockwise for e, se, ne; the other way round for the rest).
SLASH = {
 'e': {'wind': ((5, 5), -45, 1, (0, 0), 's', 0, None), 'cut': ((12, 9), 108, 1, (1, 0), 'a', 0, 10), 'follow': ((10, 12), 153, 1, (1, 0), 'a', 0, 95)},
 'se': {'wind': ((2, 5), -27, 0, (0, 0), 's', 0, None), 'cut': ((8, 11), 135, 1, (1, 0), 'a', 0, 40), 'follow': ((6, 12), 198, 1, (1, 0), 'a', 0, 140)},
 's': {'wind': ((2, 5), -27, 0, (0, 0), 's', 0, None), 'cut': ((3, 12), 135, 1, (0, 1), 'a', 0, 235), 'follow': ((9, 10), 108, 2, (0, 1), 'a', 0, 165)},
 'sw': {'wind': ((2, 5), 27, 0, (0, 0), 's', 0, None), 'cut': ((1, 11), 225, 1, (-1, 0), 'b', 0, 320), 'follow': ((4, 12), 162, 1, (-1, 0), 'b', 0, 220)},
 'w': {'wind': ((4, 4), 45, 0, (0, 0), 's', 0, None), 'cut': ((1, 9), 252, 0, (-1, 0), 'a', 0, 350), 'follow': ((3, 12), 207, 0, (-1, 0), 'a', 0, 265)},
 'nw': {'wind': ((12, 5), 45, 0, (0, 0), 's', 0, None), 'cut': ((11, 2), -45, 0, (-1, 0), 'a', 0, 45), 'follow': ((3, 6), -108, 0, (-1, 0), 'a', 1, -50)},
 'n': {'wind': ((12, 6), 135, 1, (0, 0), 's', 0, None), 'cut': ((11, 2), -45, 0, (0, -1), 'a', 0, 55), 'follow': ((3, 5), -90, 0, (0, -1), 'a', 1, -35)},
 'ne': {'wind': ((11, 5), -27, 1, (0, 0), 's', 0, None), 'cut': ((13, 7), 45, 1, (1, 0), 'b', 0, -40), 'follow': ((13, 10), 108, 1, (1, 0), 'b', 0, 50)},
}
SLASH_T = [['wind', 0.2], ['cut', 0.08], ['follow', 0.12]]
BLADE = {}; STREAK = {}


def tilted(rows, gr, deg):
    """The game's own slant (render.js tiltRows) plus its quarter turns: {(x, y): letter} from the grip."""
    js = ("const s=require('fs').readFileSync(%r,'utf8');const f=n=>{const a=s.indexOf('function '+n+'(');let i=s.indexOf('{',s.indexOf(')',a)),d=0,j=i;"
          "for(;;j++){if(s[j]==='{')d++;if(s[j]==='}'&&!--d)break}return s.slice(a,j+1)};eval(f('tiltSlope')+f('tiltOff')+f('tiltRows')+"
          "';globalThis.T=tiltRows');process.stdout.write(JSON.stringify(T(%s,%d,%d,1)))") % (os.path.join(P.ROOT, 'js/render.js'), json.dumps(rows), gr, deg)
    r = A['node'](js); g, gy, k = r['rows'], r['gr'], r['k'] % 4
    gx = next(i for i, c in enumerate(g[gy]) if c in 'oOIi')
    out = {}
    for y, row in enumerate(g):
        for x, c in enumerate(row):
            if c == '.': continue
            u, v = x - gx, y - gy
            for _ in range(k): u, v = -v, u
            out[(u, v)] = c
    return out


def line(a, b):
    n = max(abs(b[0] - a[0]), abs(b[1] - a[1]), 1)
    return [(round(a[0] + (b[0] - a[0]) * i / n), round(a[1] + (b[1] - a[1]) * i / n)) for i in range(n + 1)]


def no_arm(v, rows, w):
    """The body without its sword arm: east already hangs it over the middle; the others have it held out to one side."""
    t = [list(r) for r in rows]
    for y in (7, 8, 9):
        if v == 'e': t[y] = list('....kHnnnNk....'); continue
        if v == 'w':
            t[y] = list('....kHnnnNk....'); continue
        left = v in ('s', 'se', 'sw')
        xs = range(0, 4) if left else range(11, 15)
        for x in xs: t[y][x] = '.'
        t[y][3 if left else 11] = 'k'
        if t[y][4 if left else 10] in 'sSx': t[y][4 if left else 10] = 'H' if left else 'N'
    return [''.join(r) for r in t]


def frame(v, kind, V, pal, SHIELD, w, look, slash=None, trail=False):
    if kind == 'stand': return {(x - 6 + PAD, y - 6 + PAD): c for (x, y), c in A['compose'](V[v]['s'], pal, v, V['GRIP'], SHIELD, 1, 1).items()}
    sh, wind, strike = SW[v]
    (fist, deg, front), shift, legs = (wind, (0, 0), 's') if kind == 'wind' else (strike[:3], strike[3], strike[4])
    hide, tr = 0, None
    if slash:
        q = SLASH[v][kind]; fist, deg, front, shift, legs, hide, tr = q
    rows = no_arm(v, V[v][legs], w)
    body = {}
    for y, r in enumerate(rows):
        dx, dy = shift if y < 13 else (0, 0)
        for x, c in enumerate(r):
            if c != '.': body[(x + dx, y + dy)] = pal[c]
    if shift[1] > 0:                                             # leaning down: the belt row closes the gap
        pass
    if shift[1] < 0:
        for x, c in enumerate(rows[12]):
            if c != '.': body.setdefault((x, 12), pal[c])
    sx, sy = shift
    S = (sh[0] + sx, sh[1] + sy); F = (fist[0] + sx, fist[1] + sy)
    arm = {p: pal['s'] for p in line(S, F)}; arm[F] = pal['S']
    srows, sgrip, spal = look
    wp = {(F[0] + x, F[1] + y): spal.get(c, INK) for (x, y), c in tilted(srows, sgrip, deg).items()}
    wp.pop(F, None)
    streak = {}
    if trail and tr is not None:                                 # the path the tip just took: thin, darker than the blade, no
        import math                                              # outline and a gap behind the blade, or it reads as a hook
        n = 40
        for i in range(n + 1):
            u = i / n; r = 9; ang = math.radians(deg + (tr - deg) * (0.16 + 0.84 * u))
            q = (F[0] + round(math.sin(ang) * r), F[1] - round(math.cos(ang) * r))
            if q not in wp and not any((q[0] + a, q[1] + b) in wp for a in (-1, 0, 1) for b in (-1, 0, 1)): streak[q] = '#a8a4b4' if u < 0.5 else '#6e6a7a'
    BLADE[(v, kind)] = {(x + PAD, y + PAD): c for (x, y), c in wp.items()}   # the sword alone (drawn again over an enemy in front)
    nb = lambda pts: {(x + a, y + b) for x, y in pts for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))}
    def lay(cur, pts, fr):
        o = dict(cur)
        for q in nb(pts) - set(pts):
            if q not in cur: o[q] = INK
        for q, c in pts.items():
            if fr or q not in cur: o[q] = c
        return o
    cur = body
    if SHIELD[v]:
        g, a, lv = SHIELD[v]; hy = next(i for i, r in enumerate(g) if 'H' in r); hx = g[hy].index('H'); oy = 1 if len(g[0]) >= 4 else 2
        sp = {(a[0] + x - hx + sx, a[1] + y - hy + oy + sy): A['SH_PAL']['q' if c == 'H' else c] for y, r in enumerate(g) for x, c in enumerate(r) if c != '.'}
    else: sp = None
    if sp and lv == 'back': cur = lay(cur, sp, False)
    if front == 2 and sp and lv == 'front': cur = lay(cur, sp, True); sp = None    # the sword passes in front of his shield
    if front: cur = lay(cur, wp, True); cur = lay(cur, arm, True)
    elif hide: cur = lay(cur, arm, False); cur = lay(cur, wp, False)                # his arm is on the far side of him
    else: cur = lay(cur, arm, v not in ('w',)); cur = lay(cur, wp, False)
    if sp and lv == 'front': cur = lay(cur, sp, True)
    for q, c in streak.items():
        if front or q not in cur: cur[q] = c
    STREAK[(v, kind)] = {(x + PAD, y + PAD): c for (x, y), c in streak.items()}
    return {(x + PAD, y + PAD): c for (x, y), c in cur.items()}


def strip(fr, views):
    im = Image.new('RGB', (CW * len(views), CH), P.GROUND)
    for i, v in enumerate(views):
        for dx in range(-4, 5): im.putpixel((i * CW + PAD + 7 + dx, PAD + 17), P.SHADOW)
        for (x, y), c in fr[v].items():
            if 0 <= x < CW and 0 <= y < CH: im.putpixel((i * CW + x, y), A['hexc'](c))
    return im


def main():
    w = P.load(); pal = dict(w['c'])
    rc = A['node']("const fs=require('fs');const s=fs.readFileSync('%s','utf8');process.stdout.write(JSON.stringify(eval('('+s.match(/const RAG15_COMMON=(\\{[^}]*\\})/)[1]+')')))" % os.path.join(P.ROOT, 'js/data/sprites.js'))
    pal = dict(rc, **pal); V, GRIP, SHIELD = A['views'](w); V['GRIP'] = GRIP; look = A['sword']()
    F = {k: {v: frame(v, k, V, pal, SHIELD, w, look) for v in ORDER} for k in ('stand', 'wind', 'strike')}
    if '--sheet' in _a:
        im = Image.new('RGB', (CW * 8, CH * 3))
        for j, k in enumerate(('stand', 'wind', 'strike')): im.paste(strip(F[k], ORDER), (0, j * CH))
        if '--slash' in _a:
            G = {k: {v: frame(v, k, V, pal, SHIELD, w, look, True, True) for v in ORDER} for k, _ in SLASH_T}
            for j, (k, _) in enumerate(SLASH_T): im.paste(strip(G[k], ORDER), (0, j * CH))
        im.resize((im.width * 5, im.height * 5), Image.NEAREST).save('/tmp/t/swing.png'); return
    for half, vs in (('back', ['nw', 'n', 'ne', 'e']), ('front', ['w', 'sw', 's', 'se'])):
        for name, ms in (('swing', [520, 200, 160]), ('swing-slow', [700, 500, 600])):
            print(P.save(TAG + 'warrior-%s-%s.gif' % (name, half), [strip(F[k], vs) for k in ('stand', 'wind', 'strike')], ms, 8))


if __name__ == '__main__' and '--json' not in _a and '--game' not in _a: main()


def pack(f, blade, streak={}):
    b = dict(blade)
    for (x, y) in list(b):
        for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)): b.setdefault(q, INK)
    for q, c in streak.items(): b.setdefault(q, c)
    cols = sorted(set(f.values()) | set(b.values()) | {INK}); ch = {c: chr(0x100 + i) for i, c in enumerate(cols)}
    g = lambda d: [''.join(ch[d[(x, y)]] if (x, y) in d else '.' for x in range(CW)) for y in range(CH)]
    return {'rows': g(f), 'blade': g(b), 'pal': {ch[c]: c for c in cols}}


def json_frames(path):
    """The draft frames as {view: {wind|strike: {"rows", "pal", "tip"}}} for tools/showcase/swing_enemy.py, which plays them
    in the real game against an enemy (the game itself doesn't load them yet)."""
    w = P.load(); pal = dict(w['c'])
    rc = A['node']("const fs=require('fs');const s=fs.readFileSync('%s','utf8');process.stdout.write(JSON.stringify(eval('('+s.match(/const RAG15_COMMON=(\\{[^}]*\\})/)[1]+')')))" % os.path.join(P.ROOT, 'js/data/sprites.js'))
    pal = dict(rc, **pal); V, GRIP, SHIELD = A['views'](w); V['GRIP'] = GRIP; look = A['sword'](); out = {}
    for v in ORDER:
        out[v] = {}
        for k in ('wind', 'strike'):
            out[v][k] = pack(frame(v, k, V, pal, SHIELD, w, look), BLADE[(v, k)])
        out[v]['seq'] = [['wind', 0.2], ['strike', 0.08]]
    if '--slash' in _a:
        out = {}
        for v in ('n', 's'):
            for tag, tr in (('A', False), ('B', True)):
                e = out[v + tag] = {'seq': SLASH_T}
                for k, _ in SLASH_T: e[k] = pack(frame(v, k, V, pal, SHIELD, w, look, True, tr), BLADE[(v, k)], STREAK[(v, k)])
    if '--slash8' in _a:
        out = {v: dict({k: pack(frame(v, k, V, pal, SHIELD, w, look, True, True), BLADE[(v, k)], STREAK[(v, k)]) for k, _ in SLASH_T}, seq=SLASH_T) for v in ORDER}
    json.dump(out, open(path, 'w'))


if '--json' in _a: json_frames('/tmp/swing.json')


def game():
    """Writes the swing into js/data/player_dirs.js as PLAYER_DIRS.warrior.arm.sw (drawn by js/render.js p8Swing):
    T = seconds per beat (wind-up, cut, follow-through); v[view] = {top: the body without its sword arm, b: one entry per
    beat: {a: arm pixels from shoulder to fist, d: sword angle, f: 1 in front of him, 2 in front of his shield too, 0 behind,
    s: [x, y] lean, l: legs (0 stand, 1/2 steps), h: 1 = arm behind him, t: the angle the steel trail runs back to}}."""
    w = P.load(); V, GRIP, SHIELD = A['views'](w); o = {}
    for v in ORDER:
        tops = [no_arm(v, V[v][f], w)[:13] for f in 'sab']; assert tops[0] == tops[1] == tops[2], v
        bs = []
        for k, _ in SLASH_T:
            fist, deg, front, sh, legs, hide, tr = SLASH[v][k]; S = SW[v][0]
            arm = line((S[0] + sh[0], S[1] + sh[1]), (fist[0] + sh[0], fist[1] + sh[1]))
            b = {'a': arm, 'd': deg, 'f': front, 's': sh, 'l': 'sab'.index(legs)}
            if hide: b['h'] = 1
            if v == 'w': b['h'] = 1
            if tr is not None: b['t'] = tr
            bs.append(b)
        o[v] = {'top': tops[0], 'b': bs}
    p = os.path.join(P.ROOT, 'js', 'data', 'player_dirs.js'); s = open(p).read()
    head, body = s.split('const PLAYER_DIRS=', 1); d = json.loads(body.rstrip().rstrip(';'))
    d['warrior']['arm']['sw'] = {'T': [t for _, t in SLASH_T], 'v': o}
    if 'arm.sw' not in head: head = head.rstrip() + '\n// arm.sw: his main swing in 8 directions (tools/player_dirs_swing.py --game; run it after player_dirs_armed.py --game).\n'
    open(p, 'w').write(head + 'const PLAYER_DIRS=' + json.dumps(d, separators=(',', ':')) + ';\n'); print('wrote', p)


if '--game' in _a: game()
