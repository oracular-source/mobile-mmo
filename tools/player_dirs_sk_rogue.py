"""Card P8b, the Rogue's skills (Art 1, Dec 15): every skill but Stab in 8 directions (arm.sk[ability id]; arm.ske = bare hands).
Same body, grips and arm rules as tools/player_dirs_rogue.py. The first beat of every attack lasts ATK_T.rogue.main[0] (0.16 s),
when the hit lands: he has no 'skill' pose in PLAYER15, so the game times all his attacks by 'main' (the 0.22 s there is never used).
  backstab  he drops low with both daggers swept back like wings, then lunges with his whole weight, both points side by side
  knife     main dagger tucked at his hip; a small throwing knife held up by his ear, the arm snaps out at the enemy
            (the knife in the air: knifeToss in js/anim.js)
  gouge     he coils low, then comes up with the dagger turned round: the hilt goes into the enemy's face, blade pointing away
  rend      arms thrown wide, both blades close on the enemy like scissors, then tear apart (thin steel trails, t / t2)
  evade     a duck and a long side step away from what he faces, one dagger held over his head
  hide      pulls his cape round him, then sinks into a dark bundle with only the eyes showing (no face from behind)
  sprint    a low crouch, then off with his head down and both arms swept back; his legs keep running
A drawing is one table per beat (spec): right fist + blade angle, left fist + blade angle (clockwise from up), lean, and where the
body bends (bend: rows shifted sideways a pixel or two so he leans instead of sliding). armed() and bare() draw the same table.
Run: python3 tools/player_dirs_sk_rogue.py <out.js>   (no path = the game's own file, after the owner's OK)"""
import copy, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from player_dirs_rogue import ORDER, SRC, AIM, R_SH, L_SH, BEHIND, R_HID, L_HID, HEM, line, relit, top

FLIP = {'s': 's', 'n': 'n', 'se': 'sw', 'sw': 'se', 'ne': 'nw', 'nw': 'ne', 'e': 'w', 'w': 'e'}
WIND = 0.16
GO = {'e': 1, 'se': 1, 'ne': 1, 'w': -1, 'sw': -1, 'nw': -1, 's': 0, 'n': 0}   # which way forward is, left to right
NO = '.' * 15


def mir(rows): return [r[::-1] for r in rows]


def bend(rows, head, chest):
    """Lean: the hood moves `head` pixels, the shoulders `chest`, the belt stays."""
    out = []
    for y, r in enumerate(rows):
        d = head if y < 7 else chest if y < 10 else 0; q = ('.' * d + r)[:15] if d >= 0 else (r + '.' * -d)[-15:]
        lost = r[15 - d:] if d > 0 else r[:-d] if d < 0 else ''
        assert not lost.strip('.'), (y, r, d); out.append(q)
    return out


# ---------- legs for low stances (rows 13-17; a blank row lets the lowered body show through) ----------
SQ = [NO, NO, "...kwwk.kwwk...", "...kOOk.kOOk...", "....kk...kk...."]
ESQ = [NO, NO, "....kwwkkwwk...", "...kOOk..kOOk..", "....kk....kk..."]
LUNGE = {'e': [NO, ".....kwwwwwwk..", "...kwwk..kwwk..", "..kOOk....kOOk.", "...kk......kk.."],
         'se': [NO, "....kwwwkwwwk..", "...kwwk..kwwk..", "..kOOk....kOOk.", "...kk......kk.."],
         's': [NO, NO, "....kwwkOOk....", "....kOOkkk.....", ".....kk........"],
         'ne': ["....kHnNnnNNdk.", "....kwwwkwwwk..", "...kwwk..kwwk..", "..kOOk....kOOk.", "...kk......kk.."]}
LUNGE['w'] = mir(LUNGE['e']); LUNGE['sw'] = mir(LUNGE['se']); LUNGE['nw'] = relit(LUNGE['ne'])
SIDE = [NO, NO, "..kwwkkwwwk....", ".kOOk....kOOk..", "..kk......kk..."]   # stepped off to the left, the other leg stretched


def squat(v): return ESQ if v == 'e' else mir(ESQ) if v == 'w' else SQ


def spec(v, R=None, rd=0, L=None, ld=0, s=(0, 0), hc=(0, 0), **k):
    """One beat. hc = bend (head, chest); k: lg, l, t, t2 (trails), w, o, x, tp, f, f2."""
    return dict(v=v, R=R, rd=rd, L=L, ld=ld, s=s, hc=hc, **k)


def layers(b):
    v = b['v']; f = b.get('f', 0 if v in BEHIND or v in R_HID else 1); f2 = b.get('f2', 0 if v in BEHIND or v in L_HID else 1)
    return f, 1 if v in R_HID and not f else 0, f2, 1 if v in L_HID and not f2 else 0


def base(b, kind):
    if 'tp' in b: return b['tp']
    return bend(top(b['v'], kind), *b['hc'])


def finish(b, o):
    o['s'] = list(b['s']); o['l'] = b.get('l', 0)
    for k in ('lg', 'w', 'o', 'x', 'xb', 'aw'):
        if k in b: o[k] = b[k]
    for k in ('w', 'o'):                                         # given like the fists: before the lean
        if k in o: i = 1 if k == 'o' else 0; q = list(o[k]); q[i] += b['s'][0]; q[i + 1] += b['s'][1]; o[k] = q
    if 'x' in o: o['x'] = [[x + b['s'][0], y + b['s'][1], c] for x, y, c in o['x']]
    return o


def armed(b):
    v, (sx, sy), c = b['v'], b['s'], b['hc'][1]; f, h, f2, h2 = layers(b); mv = lambda p: (p[0] + sx, p[1] + sy)
    o = {'tp': base(b, 'top2' if b['R'] and b['L'] else 'top')}
    if b['R']:
        o['a'] = line(mv((R_SH[v][0] + c, R_SH[v][1])), mv(b['R'])); o['f'] = f
        if h: o['h'] = 1
        if b['rd'] is not None: o['d'] = b['rd'] % 360
        if 't' in b: o['t'] = o['d'] + b['t'] - b['rd']
    if b['L']:
        o['a2'] = line(mv((L_SH[v][0] + c, L_SH[v][1])), mv(b['L'])); o['f2'] = f2; o['d2'] = b['ld'] - 180
        if h2: o['h2'] = 1
        if 't2' in b: o['t2'] = b['t2'] - 180
    if b.get('open') and b['R']: x, y = mv(b['R']); o['p'] = [[x + 1, y, 'S'], [x, y + 1, 's'], [x + 1, y + 1, 's']]   # the empty hand, fingers open
    return finish(b, o)


def bare(b):
    """The same beat with empty hands: thick sleeves drawn into the body, 2x2 fists of skin (the Stab's bare look)."""
    v, (sx, sy), c = b['v'], b['s'], b['hc'][1]; f, h, f2, h2 = layers(b)
    g = [list(r) for r in base(b, 'top2' if b['R'] and b['L'] else 'top')]; o = {}
    for to, S, fr, hid, K in ((b['R'], R_SH[v], f, h, ('a', 'f', 'h')), (b['L'], L_SH[v], f2, h2, ('a2', 'f2', 'h2'))):
        if not to: continue
        S = (S[0] + c, S[1]); q = line(S, to); n = max(1, len(q) - 2); flat = abs(to[0] - S[0]) >= abs(to[1] - S[1]); sl = set(); arm = []
        for x, y in q[:n]:
            for p in ((x, y), (x, y + 1) if flat else (x + 1, y)):
                if 0 <= p[0] < 15 and 0 <= p[1] < 13: sl.add(p)
                elif p == (x, y): arm.append([x, y])
        if not fr:
            sl = {p for p in sl if g[p[1]][p[0]] == '.'}
            if len(sl) < 3: sl = set()                           # a sliver past his shoulder reads as a speck, not an arm
        for x, y in sl:
            for p, r in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if 0 <= p < 15 and 0 <= r < 13 and (p, r) not in sl and g[r][p] == '.': g[r][p] = 'k'
        for x, y in sl: g[y][x] = 'H' if (x, y - 1) not in sl else 'N'
        x, y = to; arm += [list(p) for p in q[n:-1]] + [[x + 1, y], [x + 1, y + 1], [x, y + 1], [x, y]]
        o[K[0]] = [[p + sx, r + sy] for p, r in arm]; o[K[1]] = fr
        if hid: o[K[2]] = 1
    o['tp'] = [''.join(r) for r in g]
    if b['L']: o['d2'] = b['ld'] - 180                           # an off-hand dagger with no main weapon still points where he swings
    return finish(b, o)


def skill(T, fn, draw, free=0):
    letter = 'H' if draw is armed else 's'; m = {'T': T, 'arm': letter, 'v': {}}
    if free: m['free'] = 1
    for v in ORDER:
        B = [draw(b) for b in fn(v)]; assert len(B) == len(T); m['v'][v] = {'top': top(v, 'top'), 'top2': top(v, 'top2'), 'b': B}
    return m


def both(tab, v):
    """tab[view] = (right fist, angle, left fist, angle)"""
    R, rd, L, ld = tab[v]; return dict(R=R, rd=rd, L=L, ld=ld)


# ---------- Backstab ----------
BS_BACK = {'e': ((2, 10), 262, (2, 7), 290), 'se': ((0, 9), 285, (14, 6), 20), 's': ((0, 8), 315, (14, 8), 45), 'sw': ((0, 6), 340, (14, 9), 75),
           'w': ((12, 7), 70, (12, 10), 98), 'nw': ((14, 9), 115, (1, 12), 200), 'n': ((14, 10), 145, (0, 10), 215), 'ne': ((13, 12), 160, (0, 9), 245)}
BS_IN = {'e': ((12, 10), 88, (13, 7), 92), 'se': ((9, 12), 122, (13, 9), 122), 's': ((5, 13), 178, (9, 13), 182), 'sw': ((1, 9), 238, (5, 12), 238),
         'w': ((1, 7), 268, (2, 10), 272), 'nw': ((3, 3), 315, (0, 7), 315), 'n': ((10, 2), 355, (4, 2), 5), 'ne': ((14, 7), 45, (11, 3), 45)}
BS_S = {'e': (3, 1), 'se': (2, 1), 's': (0, 2), 'sw': (-2, 1), 'w': (-3, 1), 'nw': (-2, -1), 'n': (0, -1), 'ne': (2, -1)}


def backstab(v):
    g = GO[v]; S = BS_S[v]; k = dict(lg=LUNGE[v]) if v != 'n' else dict(l=1); hc = (g, 0)
    return [spec(v, s=(-g, 2), hc=(g, 0), lg=squat(v), **both(BS_BACK, v)), spec(v, s=S, hc=hc, **k, **both(BS_IN, v)),
            spec(v, s=(S[0] - g, S[1]), hc=hc, **k, **both(BS_IN, v))]


# ---------- Throwing Knife: fist by the ear, the knife (pixels from the fist, grip up), fist at the throw, fist after ----------
KN = {'e': ((3, 5), (-1, -1), (13, 7), (12, 9)), 'se': ((1, 5), (-1, -1), (10, 11), (9, 13)), 's': ((1, 5), (-1, -1), (4, 14), (6, 13)), 'sw': ((0, 5), (-1, -1), (-2, 10), (0, 12)),
      'w': ((11, 5), (1, -1), (1, 7), (2, 9)), 'nw': ((13, 4), (1, -1), (0, 4), (0, 6)), 'n': ((13, 4), (1, -1), (12, 2), (11, 4)), 'ne': ((14, 5), (1, -1), (14, 4), (14, 7))}
# Always behind his back, whichever way he faces (owner, Dec 16): across the small of the back, hilt out on his right. From behind
# you see the whole blade, from the front only the hilt, from the side it hangs at his back.
HIP = {'e': [4, 10, 200, 0], 'se': [2, 10, 110, 0], 's': [2, 10, 110, 0], 'sw': [2, 10, 110, 0], 'w': [10, 10, 160, 0], 'nw': [12, 10, 250, 1], 'n': [12, 10, 250, 1], 'ne': [12, 10, 250, 1]}


def knife(v):
    g = GO[v]; w, (dx, dy), a, z = KN[v]; x, y = w
    held = [[x + dx, y + dy, '#8d8692'], [x + 2 * dx, y + 2 * dy, '#b8b4c4'], [x + 3 * dx, y + 3 * dy, '#f2f2fa']]
    rim = {(p + i, q + j) for p, q, _ in held for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1))} - {(p, q) for p, q, _ in held} - {w, (x, y - 1), (x + dx, y)}
    X = [[p, q, '#0b0a0f'] for p, q in sorted(rim) if q < y] + held; up = 0 if v in BEHIND or v == 'w' else 1
    S = {'s': (0, 1), 'n': (0, -1)}.get(v, (g, 0)); st = {'ne': 2, 'sw': 2}.get(v, 1)
    # first he plainly puts the dagger away (owner, Dec 16): blade turned down at his side, then slid behind his back. No sheath, bare blade (owner, same day)
    hx, hy, hd, hf = HIP[v]; out = 2 if hx > 7 else -2; lay = dict(f=hf, aw=1)
    return [spec(v, (hx + out, hy - 4), hd, s=(0, 0), **lay), spec(v, (hx, hy), hd, s=(0, 1), **lay), spec(v, w, None, s=(-g, 0), hc=(-g if v not in ('nw',) else 0, 0), w=HIP[v], x=X, xb=1 - up), spec(v, a, None, s=S, hc=(g, 0), l=st, w=HIP[v], open=1), spec(v, z, None, s=S, l=st, w=HIP[v], open=1)]


# ---------- Gouge: coiled (fist, blade), the hilt in his face (fist, blade pointing back and up) ----------
GG = {'e': ((4, 11), 235, (13, 5), 345), 'se': ((1, 11), 235, (12, 8), 350), 's': ((1, 11), 235, (5, 14), 310), 'sw': ((4, 12), 140, (-1, 8), 15),
      'w': ((11, 11), 125, (1, 5), 15), 'nw': ((13, 11), 130, (2, 2), 40), 'n': ((13, 11), 140, (11, 0), 60), 'ne': ((12, 12), 190, (14, 3), 345)}


def gouge(v):
    g = GO[v]; a, ad, b, bd = GG[v]; S = {'s': (0, 2), 'n': (0, -1)}.get(v, (2 * g, 0 if v in ('e', 'w') else 1 if v in ('se', 'sw') else -1)); lg = dict(l={'ne': 2, 'sw': 2}.get(v, 1))
    return [spec(v, a, ad, s=(-g, 2), lg=squat(v)), spec(v, b, bd, s=S, hc=(g, 0), **lg), spec(v, b, bd, s=(S[0] - g, S[1]), hc=(g, 0), **lg)]


# ---------- Rend: arms wide / closed on the enemy / torn apart. (fist, blade, trail from) for the right, then the left hand ----------
RD = {'e': (((3, 12), 215, None, (3, 4), 325, None), ((12, 11), 85, 180, (13, 6), 95, 0), ((10, 13), 165, 100, (13, 4), 15, 80)),
      'se': (((0, 7), 300, None, (14, 5), 20, None), ((9, 12), 105, 200, (13, 10), 150, 50), ((4, 13), 205, 130, (15, 8), 65, 130)),
      's': (((0, 6), 320, None, (14, 6), 40, None), ((7, 13), 150, 245, (8, 12), 210, 115), ((1, 12), 240, 165, (13, 12), 120, 195)),
      'sw': (((0, 5), 340, None, (14, 7), 60, None), ((1, 10), 210, 310, (5, 12), 255, 160), ((-1, 8), 295, 230, (10, 13), 155, 230)),
      'nw': (((14, 5), 45, None, (0, 11), 235, None), ((4, 2), 290, 385, (1, 6), 340, 245), ((9, 0), 10, -65, (-1, 9), 265, 330)),
      'n': (((14, 6), 40, None, (0, 6), 320, None), ((9, 1), 330, 425, (5, 1), 30, -65), ((13, 3), 65, -10, (1, 3), 295, 370)),
      'ne': (((14, 11), 125, None, (0, 5), 315, None), ((13, 6), 20, 115, (10, 2), 70, -25), ((15, 9), 95, 30, (5, 0), 350, 425))}
RD['w'] = tuple(((14 - L[0], L[1]), 360 - ld, None if lt is None else 360 - lt, (14 - R[0], R[1]), 360 - rd, None if rt is None else 360 - rt) for R, rd, rt, L, ld, lt in RD['e'])


def rend(v):
    g = GO[v]; out = []
    for i, (R, rd, t, L, ld, t2) in enumerate(RD[v]):
        S = (-g, 0 if v in ('e', 'w') else 1 if v in BEHIND else -1 if v == 's' else 0) if not i else {'s': (0, 1), 'n': (0, -1)}.get(v, (g, 1 if v in ('e', 'w') else 0)); k = {} if t is None else dict(t=t, t2=t2, l={'ne': 2, 'sw': 2}.get(v, 1))
        if i == 1: k['l'] = {'ne': 2, 'sw': 2}.get(v, 1)
        out.append(spec(v, R, rd, L, ld, s=S, hc=(g if i else -g if v not in ('nw',) else 0, 0), **k))
    return out


# ---------- Evade: which way he steps, the arm over his head (fist, blade), the other hand low ----------
EV = {'e': (-1, (5, 11), 215, (12, 3), 320), 'se': (-1, (2, 11), 215, (13, 2), 325), 's': (1, (1, 2), 35, (13, 11), 140), 'sw': (1, (1, 2), 35, (12, 11), 145),
      'w': (1, (2, 3), 40, (9, 11), 145), 'nw': (1, (12, 11), 145, (1, 2), 35), 'n': (-1, (13, 2), 325, (1, 11), 215), 'ne': (-1, (13, 2), 325, (2, 11), 215)}


def evade(v):
    d, R, rd, L, ld = EV[v]; k = dict(R=R, rd=rd, L=L, ld=ld); up_r = R[1] < 6
    k['f'], k['f2'] = (0, 1) if up_r else (1, 0)                 # the raised arm goes up behind his hood, never over his face
    side = SIDE if d < 0 else mir(SIDE); low = dict(k, R=(R[0], 8), rd=rd) if up_r else dict(k, L=(L[0], 8), ld=ld)
    return [spec(v, s=(d, 1), hc=(d, 0), l=1, **low), spec(v, s=(3 * d, 2), hc=(d, 0), lg=side, **k), spec(v, s=(d, 1), hc=(0, 0), l=2, **low)]


# ---------- Hide: the cape pulled round him, only the eyes out ----------
WRAP = {
 's': ["...kAkkkkkQk...", "...kAsesesQk...", "..kAAAAAaaaQk..", "..kAAAaaSsaQk..", ".kAAaaaaaaQQQk.", ".kAAaaaaaQaaQk.", ".kAaaaaaQaaQQk.", ".kAaaaaQaaaQQk.", ".kAaaaQaaaaQQk."],
 'se': ["....kAkkkkQk...", "....kAseseQk...", "...kAAAAaaaQk..", "..kAAAaaaSsQk..", ".kAAaaaaaaQQQk.", ".kAAaaaaaaQaQk.", ".kAaaaaaaQaQQk.", ".kAaaaaaQaaQQk.", ".kAaaaaQaaaQQk."],
 'n': ["...kAAAaaaQk...", "...kAAaaaaQk...", "..kAAaaaaaQQk..", "..kAAaaaaaaQk..", ".kAAaaaQaaaQQk.", ".kAAaaaQaaaQQk.", ".kAaaaaQaaaaQk.", ".kAaaaQaQaaQQk.", ".kAaaaQaQaaQQk."],
 'ne': ["....kAAAaaQk...", "....kAAaaaQk...", "...kAAaaaaQQk..", "..kAAAaaaaaQQk.", ".kAAaaaaQaaaQk.", ".kAAaaaaQaaQQk.", ".kAaaaaaQaaaQk.", ".kAaaaaQaQaQQk.", ".kAaaaaQaQaQQk."],
 'e': ["....kAAakkkk...", "....kAAkssek...", "...kAAAaaaaQk..", "...kAAaaaSsQk..", "..kAAaaaaaaQk..", "..kAAaaaaaQQk..", "..kAaaaaaQaQk..", "..kAaaaaQaaQk..", "..kAaaaaQaaQk.."]}
for a, b in (('sw', 'se'), ('nw', 'ne'), ('w', 'e')): WRAP[a] = relit(WRAP[b])
# the daggers put away under the cape: only their tips stick out below it
TUCK = {'e': ([5, 8, 240, 0], ['held', 5, 6, 0, 0, 62]), 'w': ([9, 6, 118, 0], ['held', 9, 8, 0, 0, -60])}
TUCK0 = ([4, 8, 235, 0], ['held', 10, 8, 0, 0, -55]); TUCKB = ([10, 8, 125, 0], ['held', 4, 8, 0, 0, 55])
HIDE_UP = {'e': (10, 8), 'se': (9, 8), 's': (8, 8), 'sw': (6, 8), 'w': (4, 8), 'nw': (5, 8), 'n': (6, 8), 'ne': (9, 8)}


def hide(v):
    w, o = TUCK.get(v) or (TUCKB if v in BEHIND else TUCK0); wrap = top(v, 'top2')[:4] + WRAP[v]; e = v in ('e', 'w')
    boots = [NO, NO, NO, "....kOOkOOk....", ".....kk.kk....."]; sunk = [NO, NO, NO, NO, "..kkkkkkkkkkk.." if not e else "...kkkkkkkkk..."]
    up = HIDE_UP[v]; k = dict(w=w, o=o)
    return [spec(v, up, None, s=(0, 1), f=0 if v in BEHIND or v == 'w' else 1, l=0, **k), spec(v, s=(0, 3), tp=wrap, lg=boots, **k), spec(v, s=(0, 4), tp=wrap, lg=sunk, w=[w[0], w[1] - 1] + w[2:], o=o[:2] + [o[2] - 1] + o[3:])]


# ---------- Sprint: down on one hand, then off with both arms swept back ----------
SP_SET = {'e': ((11, 12), 130, (2, 7), 290), 'se': ((7, 13), 150, (14, 6), 15), 's': ((4, 13), 200, (14, 6), 35), 'sw': ((3, 13), 220, (14, 8), 60),
          'w': ((12, 7), 70, (3, 12), 230), 'nw': ((14, 10), 120, (0, 7), 300), 'n': ((13, 11), 150, (2, 4), 340), 'ne': ((14, 7), 60, (0, 10), 240)}
SP_GO = {'e': ((1, 9), 268, (2, 7), 285), 'se': ((-1, 8), 290, (14, 8), 60), 's': ((0, 9), 285, (14, 9), 75), 'sw': ((0, 8), 300, (15, 8), 70),
         'w': ((12, 7), 75, (13, 9), 92), 'nw': ((14, 11), 130, (5, 13), 160), 'n': ((12, 13), 170, (2, 13), 190), 'ne': ((9, 13), 200, (0, 11), 230)}


def sprint(v):
    g = GO[v]; a = both(SP_SET, v); b = both(SP_GO, v); S = {'s': (0, 2), 'n': (0, -1)}.get(v, (g, 1))
    hc = {'e': (2, 1), 'w': (-2, -1), 'ne': (1, 0), 'nw': (-1, 0)}.get(v, (g, g if g > 0 else 0))
    if v in BEHIND: b.update(f=1, f2=1)                          # arms swept back toward us: in front of him
    elif v not in ('e', 'w'): b.update(f=0, f2=0)                # swept back away from us
    return [spec(v, s=(0, 2), hc=(g, 0), lg=squat(v), **a)] + [spec(v, s=S, hc=hc, l=n, **b) for n in (1, 2, 1)]


SK = {'backstab': ([0.1, 0.14], backstab), 'gouge': ([0.07, 0.14], gouge), 'rend': ([0.08, 0.16], rend)}
SELF = {'evade': ([0.08, 0.24, 0.12], evade), 'hide': ([0.14, 0.12, 0.34], hide), 'sprint': ([0.16, 0.12, 0.12, 0.12], sprint)}


def build(D, O=None):
    d = copy.deepcopy(D['rogue']); A = d['arm']; A['sk'] = dict(A.get('sk', {})); A['ske'] = dict(A.get('ske', {}))
    for k, (T, fn) in SK.items(): A['sk'][k] = skill([WIND] + T, fn, armed); A['ske'][k] = skill([WIND] + T, fn, bare)
    A['sk']['knife'] = dict(skill([0.08, 0.1, 0.12, 0.08, 0.14], knife, armed), rel=0.3); A['ske']['knife'] = skill([WIND, 0.08, 0.14], lambda v: knife(v)[2:], bare)
    for k, (T, fn) in SELF.items(): A['sk'][k] = skill(T, fn, armed, 1); A['ske'][k] = skill(T, fn, bare, 1)
    for m in list(A['sk'].values()) + list(A['ske'].values()):
        for v, q in m['v'].items():
            for b in q['b']:
                assert len(b['tp']) == 13 and all(len(r) == 15 for r in b['tp']), (v, b['tp'])
                if 'lg' in b: assert len(b['lg']) == 5 and all(len(r) == 15 for r in b['lg']), (v, b['lg'])
    return d


def main(out):
    head, body = open(SRC).read().split('const PLAYER_DIRS=', 1); D = json.loads(body.rstrip().rstrip(';')); D['rogue'] = build(D)
    if 'player_dirs_sk_rogue' not in head: head = head.rstrip() + '\n// rogue skills: tools/player_dirs_sk_rogue.py (after player_dirs_rogue.py).\n'
    open(out, 'w').write(head + 'const PLAYER_DIRS=' + json.dumps(D, separators=(',', ':')) + ';\n'); print('wrote', out, os.path.getsize(out) // 1024, 'KB')


if __name__ == '__main__': main(sys.argv[1] if len(sys.argv) > 1 else SRC)
