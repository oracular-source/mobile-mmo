"""The cistern skeleton puts himself back together (Art 2, Dec 23; card "Cistern skeleton reassembly").
His approved picture (tools/dir_skel.py, SE and SW) is cut into whole, readable pieces: two legs, pelvis, ribcage, sword arm,
shield, skull. In the heap each piece has its own lying picture. Every piece then travels on its own clock from the heap to
its place, from the feet up, the skull last, and the eyes light on the very last step. With every piece home the frame IS
the approved picture (checked below). The last frame is that picture itself. The same pieces run forward under gravity make a death (fall())."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import dir_skel as D
OX, OY, CW, CH, G = D.OX, D.OY, D.CW, D.CH, D.GROUND


def px(rows, x=0, y=0, keep=lambda x, y: True):
    """Letters of a drawn piece without its outline (the outline is laid again round each piece as it flies)."""
    return {(x + i, y + j): c for j, r in enumerate(rows) for i, c in enumerate(r) if c not in '.k' and keep(x + i, y + j)}


def mv(p, dx, dy): return {(x + round(dx), y + round(dy)): c for (x, y), c in p.items()}
def ease(u): u = max(0, min(1, u)); return u * u * (3 - 2 * u)
def win(t, a, b): return max(0, min(1, (t - a) / (b - a)))


# ---- lying pictures ----
CAGE = ["...WWWWWW..",       # the ribcage on its side: the spine along the top, the ribs curving down to the floor
        "..W.w.w.wW.",
        ".W.W.W.W.Ww",
        ".W.w.W.w.Wb",
        ".w.W.w.W.w.",
        ".b.w.b.w.b."]
CAGE_T = ["..wW.......", ".WWWWW.....", "..wbWWWw...", "..WWbWW....", "...wWbWWw..", "....WWbW...", ".....w.b..."]   # tipping up, half way
SHIELD_FLAT = [".iiiii..", "isSissi.", "isSsisSi", "iSssSsSi", ".iisSii."]                 # tipped back against the ribs, foreshortened
SKULL_DARK = [r.replace('e', 'h') for r in D.SE[:7]]


def bone(a, b, kn=True):
    p = {q: 'w' for q in D.line(a, b)}
    if kn:                                                        # knobbed ends, so it says bone and not stick
        flat = abs(b[0] - a[0]) >= abs(b[1] - a[1])
        for q in (a, b): p[q] = 'W'; p[(q[0], q[1] - 1) if flat else (q[0] + 1, q[1])] = 'W'
    return p


def view(v):
    """The approved picture cut into pieces, each {(x, y): letter} on the body grid."""
    B = D.BODY[v]; L = D.LEGS[v]['st']; full = D.stand(v)
    mid = 7
    legs = px(L, 0, 14)
    left = {q: c for q, c in legs.items() if q[0] <= mid}; right = {q: c for q, c in legs.items() if q[0] > mid}
    (sx, sy, _, _), (sh, hx, hy, _) = D.HOLD[v]
    skull = {(i, j): c for j, r in enumerate(B[:7]) for i, c in enumerate(r) if c != '.'}      # the skull keeps its own outline and dark sockets
    return dict(v=v, full=full, L=left, R=right, pel=px(B[12:14], 0, 12), ribs=px(B[7:12], 0, 7),
                sword={k: c for k, c in px(D.SWORD, sx, sy).items()}, arm=px(D.ARM['r'][0], 12, 9), shield={(hx + i, hy + j): c for j, r in enumerate(sh) for i, c in enumerate(r) if c != '.'}, skull=skull)


def draw(c, p, outline=True):
    if outline: D.lay(c, p)
    else: D.paint(c, p)


def leg(P, side, u):
    """A leg bone lying in the heap, its foot dragged under it, then it swings up straight on the foot."""
    home = P['L' if side < 0 else 'R']; fx = min(x for x, y in home if y == 18) if side < 0 else min(x for x, y in home if y == 18)
    if u >= 1: return dict(home)
    hx, hy, a0 = ((2, 15, 128) if side < 0 else (8, 15, 48))            # where the foot lies, and which way the bone points
    e = ease(u); x = hx + (fx - hx) * ease(u * 1.5); y = hy - math.sin(math.pi * e) * 1.5
    ang = math.radians(a0 + (90 - a0) * ease((u - .25) / .75)); n = 8 if u <= 0 else 7 if u < .5 else 5
    a = (round(x), round(y)); b = (round(x + math.cos(ang) * n), round(y - math.sin(ang) * n))
    p = bone(a, b); p[(a[0] + 1, a[1])] = 'w'
    return p


HEAP_SKULL = (5, 12)                            # how far the skull sits from its place: on the floor, front right of the heap


def state(P, t, jit=0):
    """One picture. t 0 = the heap, 1 = standing (all but the eyes)."""
    c = D.blank(); w = lambda a, b: win(t, a, b)
    uL, uR, uP, uB, uS, uA, uK = w(.06, .28), w(.12, .35), w(.24, .42), w(.33, .55), w(.46, .68), w(.52, .76), w(.66, .90)
    dip = 1 if .55 <= t < .60 or .90 <= t < .945 else 0                    # he gives a little as the ribs, then the skull, land
    order = []
    # shield (his right arm with it): leans at the back left of the heap, then hops up to his shoulder
    if uS < .3: sh = mv(px(SHIELD_FLAT), -5, 12 - jit * 0 - round(2 * uS / .3))
    elif uS < 1:
        e = ease((uS - .3) / .7); sh = mv(P['shield'], -4 * (1 - e), 5 * (1 - e) - math.sin(math.pi * e) * 2)
    else: sh = mv(P['shield'], 0, dip)
    # sword: flat in front of the heap, then the hand bone finds it and it swings up to the shoulder
    if uA <= 0: sw = D.blade(9, 19, 180, 10); del sw[(9, 19)]; sw[(9, 19)] = 'r'
    elif uA < 1:
        e = ease(uA); sw = D.blade(round(9 + 4 * e), round(19 - 7 * e - math.sin(math.pi * e) * 2), 180 - 90 * e, 9)
    else: sw = mv(P['sword'], 0, dip)
    armp = None
    if uA <= 0: armp = bone((11, 16), (15, 14)) if uB < .5 else bone((11, 17), (15, 16))
    elif uA < 1:
        e = ease(uA); hand = (round(9 + 4 * e), round(19 - 7 * e - math.sin(math.pi * e) * 2)); sho = (round(12 - 1 * (1 - e)), round(9 + 6 * (1 - ease(uA * 1.6))))
        armp = {**{q: 'w' for q in D.line(sho, hand)}}
    else: armp = mv(P['arm'], 0, dip)
    ll, rl = leg(P, -1, uL), leg(P, 1, uR)
    # pelvis: a saddle of bone under the ribs, up onto the legs
    pel = mv(P['pel'], 1 - ease(uP), (4 if uP < 1 else 0) * (1 - ease(uP)) - math.sin(math.pi * ease(uP)) * 2)
    # ribs: the cage on its side, tips up, then drops onto the pelvis
    if uB < .22: rb = mv(px(CAGE), 1, 13 - (0 if uB <= 0 else 2) - jit)
    elif uB < .75: rb = mv(px(CAGE_T), 2, 10 - 5 * ease((uB - .1) / .6))
    elif uB < 1: rb = mv(P['ribs'], 0, -1)
    else: rb = mv(P['ribs'], 0, dip)
    # skull: rolls off the heap, up, over and down onto the neck; dark sockets until the end
    e = ease(uK); hx, hy = HEAP_SKULL; dk = {q: ('h' if ch == 'e' else ch) for q, ch in P['skull'].items()}
    sk = mv(dk, hx * (1 - e), (hy + (1 if t < .02 else 0) * 0) * (1 - e) - math.sin(math.pi * e) * 3 + (dip if uK >= 1 else 0) - (jit if uK <= 0 else 0))
    if uL <= 0: draw(c, ll)                                                # in the heap two long bones stick up out of the back
    if uR <= 0: draw(c, rl)
    if uB < .22: draw(c, rb)                                               # the cage lies behind; the legs stand up in front of it
    if uS < 1: draw(c, sh, uS < .3)
    if uL > 0: draw(c, ll)
    if uR > 0: draw(c, rl)
    if uP > 0: draw(c, pel)
    if uB >= .22: draw(c, rb)
    draw(c, armp)
    if uS >= 1: draw(c, sh, False)
    draw(c, sw)
    draw(c, sk, False)
    return c


T = [(0, 60, 1), (.05, 60, 0), (.13, 55, 0), (.19, 55, 0), (.25, 55, 0), (.31, 55, 0), (.37, 55, 0), (.43, 55, 0), (.49, 55, 0), (.56, 60, 0), (.62, 55, 0),
     (.68, 55, 0), (.74, 50, 0), (.80, 50, 0), (.86, 50, 0), (.92, 45, 0), (1, 50, 0), ('lit', 110, 0)]


def rise(v):
    P = view(v); s = sum(q[1] for q in T)
    return [state(P, 0)] + [D.stand(v) if t == 'lit' else state(P, t, j) for t, _, j in T], [round(m * 900 / s) for _, m, _ in T]


def check(v):
    a, b = state(view(v), 1), D.stand(v)
    return sum(1 for y in range(CH) for x in range(CW) if a[y][x] != b[y][x])



# ---- forward: a death made of the same pieces (draft) ----
FALL = [(.92, 110), (.86, 50), (.78, 45), (.71, 45), (.64, 45), (.56, 45), (.48, 45), (.40, 45), (.33, 45), (.24, 40), (0, 100)]


def fall(v):
    """The eyes go out, the skull tips off, sword and shield drop, the ribs fold down and the legs go last; ends as the heap."""
    P = view(v); return [state(P, t) for t, _ in FALL], [m for _, m in FALL]


if __name__ == '__main__':
    for v in ('se', 'sw'): print(v, 'pixels off the standing picture with dark eyes:', check(v))
