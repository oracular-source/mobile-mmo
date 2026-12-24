"""Ironshell's shell-hide in every direction (Art 2, Dec 23; owner Dec 14: "so he hides the way he's facing").
The side pose stays today's (ROUND_FX.casts.ironshell.tuck in js/data/sprites.js); this draws the front, the back and the
two diagonals from the same parts as his 8-direction model sheet (tools/dir_beetles.py, tools/ns_beetles.py): the very
same domes, only sunk, with the head, jaws and legs drawn in. Seven beats like the side: 0 halfway in (shell down 1,
head half under the rim, legs folding), 1 shut (shell down 2, only black toes under the rim), 2 the hit glints off,
3 / 4 the knock (a pixel left, a pixel right), 5 held shut, 6 = 0 on the way out. Times live in the side pose (rt).
Seen from the front a black gap stays under the rim, with his two eyes in it.
Same canvases as his standing pictures, feet on the bottom row, so nothing shifts when he goes in or out.
python3 tools/ironhide/draw.py [preview.png]  -> js/data/ironhide.js"""
import json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import dir_beetles as D, ns_beetles as NB
from ns_beetles import Frame, art, mirror

LIP = ["..cDDDDDDDDDDDDDDDc.", "....DDDDDDDDDDDD...."]        # the near underside, as on the back view's dome
S_DOME = NB.I_SHELL_S[:8] + [".ccmMcccccccccccccc."] + LIP
def cut(rows, n): return rows[n:]
def shift(px, dx, dy): return {(x + dx, y + dy): c for (x, y), c in px.items()}
def toes(f, pts):
    """Folded legs: a dark toe under the rim, black either side (as the side pose)."""
    for x, y in pts:
        for q in ((x - 1, y), (x + 1, y), (x, y + 1)):
            if 0 <= q[1] < f.h and 0 <= q[0] < f.w and f.g[q[1]][q[0]] == '.': f.put(*q, 'k')
        f.put(x, y, 'q')
def short(paths, n=1): return paths[:-n] if len(paths) > n + 1 else paths[:2]

def glint(f, x, y):
    """The side pose's own spark: a small white star on the shoulder, two warm specks flying off."""
    for q in ((x, y - 1), (x - 1, y), (x, y), (x + 1, y), (x, y + 1)): f.put(*q, '2')
    f.put(x + 3, y - 2, '1'); f.put(x + 2, y + 2, '1')

def front(beat):
    W, H = NB.IW, NB.IH; f = Frame(W, H)
    if beat == 'half':
        L = {}
        for name, p in NB.I_LEGS_S.items():
            one = {q: 'q' for q in short(p['mid'])}; L[name] = {**one, **mirror(one, W)}
        f.part(shift(L['back'], 0, 1)); f.part(shift(L['mid'], 0, 1)); f.part(L['front'])
        f.part(art(NB.I_HEAD_S, 10, 10))                                    # the head sliding back under the rim
        f.part({(12, 14): 'Q', (13, 14): 'h', (18, 14): 'Q', (17, 14): 'h', (11, 13): 'Q', (19, 13): 'Q'}, ring=False)
        f.part(art(S_DOME[:9], 5, 2))
        return f
    toes(f, [(5, 12), (25, 12), (9, 15), (12, 15), (18, 15), (21, 15)])
    f.part(art(S_DOME, 5, 3))
    for x in range(10, 21): f.put(x, 12, 'k')                              # the gap under the rim, his eyes back in the dark
    for x in range(11, 20): f.put(x, 13, 'k')
    for x in (12, 18): f.put(x, 12, 'e')
    if beat == 'glint': glint(f, 22, 5)
    return f

def back(beat):
    st = D.VIEWS['ironshell']['n']['stand']; W, H = len(st[0]), len(st); P = H - NB.IH; f = Frame(W, H)
    if beat == 'half':
        L = {}
        for name, p in NB.I_LEGS_N.items():
            one = {q: 'q' for q in short(p['mid'])}; L[name] = shift({**one, **mirror(one, W)}, 0, P)
        hx, hrows = D.HEAD_N['ironshell']; top = 1 + P + 1
        f.part(art(hrows[1:], hx, top - 2))
        f.part({(12, top - 3): 'Q', (18, top - 3): 'Q', (13, top - 3): 'h', (17, top - 3): 'h'}, ring=False)
        f.part(shift(L['front'], 0, 1)); f.part(shift(L['mid'], 0, 1)); f.part(art(NB.I_SHELL_N, 5, top)); f.part(L['back'])
        return f
    top = 1 + P + 2
    toes(f, [(5, top + 9), (25, top + 9), (9, H - 2), (12, H - 2), (18, H - 2), (21, H - 2)])
    f.part(art(NB.I_SHELL_N, 5, top))
    if beat == 'glint': glint(f, 22, top + 2)
    return f

def se(beat):
    f = Frame(34, 20)
    if beat == 'half':
        for name, mid, fw, bk, sx in D.I_SE_LEGS: f.part({(x + 1, y + 1): 'q' for x, y in short(mid)})
        f.part(art(D.I_SE_HEAD, 18, 10))                                    # half the head under the rim, jaws folded to it
        f.part({(22, 15): 'Q', (23, 15): 'Q', (24, 15): 'h', (27, 13): 'Q', (27, 14): 'h'}, ring=False)
        f.part(art(D.I_SE_SHELL, 2, 3))
        return f
    toes(f, [(6, 16), (10, 18), (14, 18), (18, 18), (22, 16)])
    f.part(art(D.I_SE_SHELL, 2, 4))
    for x, y in ((23, 10), (22, 11), (23, 11), (21, 12), (22, 12), (23, 12), (20, 13), (21, 13), (22, 13), (19, 14), (20, 14), (21, 14), (19, 15), (20, 15)): f.put(x, y, 'k')   # the gap at the front corner
    f.put(22, 11, 'e'); f.put(20, 14, 'e')
    if beat == 'glint': glint(f, 19, 6)
    return f

def ne(beat):
    f = Frame(34, 21); T = D.I_NE6_T
    if beat == 'half':
        fx, fy = D.I_NE6_FRONT; f.part(D.at(D.I_NE6_HEAD, fx - 1, fy + 3))
        f.part({(21, 5): 'Q', (22, 5): 'h', (27, 10): 'Q', (27, 9): 'h'}, ring=False)
        for name, mid, fw, bk, sx in D.I_NE_LEGS: f.part({(x + 1, y + T + 1): 'q' for x, y in short(mid)})
        f.part(art(D.I_NE_SHELL, 3, 4 + T))
        return f
    toes(f, [(4, 9), (12, 19), (16, 19), (20, 18), (24, 14), (8, 18)])
    f.part(art(D.I_NE_SHELL, 3, 5 + T))
    if beat == 'glint': glint(f, 23, 9)
    return f

VIEWS = {'s': front, 'se': se, 'ne': ne, 'n': back}
def frames(fn):
    h, s, g = fn('half').rows(), fn('shut').rows(), fn('glint').rows()
    return h, s, g
def main():
    out = {}
    for d, fn in VIEWS.items():
        fr = frames(fn); st = D.VIEWS['ironshell'][d]['stand']
        for r in fr: assert (len(r), len(r[0])) == (len(st), len(st[0])), (d, len(r), len(r[0]))
        out[d] = fr
    js = ['// Ironshell pulling into his shell from the front, the back and the diagonals. Made by tools/ironhide/draw.py; change that,',
          '// not this. f: [halfway, shut, the hit glinting off]; seq: [picture, pixels sideways] for the side pose\'s seven beats.',
          "'use strict';", 'const IRON_HIDE={pal:{1:"#fff6d8",2:"#ffffff"},seq:[[0,0],[1,0],[2,0],[1,1],[1,-1],[1,0],[0,0]],f:{']
    for d, fr in out.items(): js.append(' %s:%s,' % (d, json.dumps(fr, separators=(',', ':'))))
    js.append('}};')
    open(os.path.join(ROOT, 'js', 'data', 'ironhide.js'), 'w').write('\n'.join(js) + '\n')
    return out
def preview(out, path, S=6):
    from PIL import Image
    pal = dict(D.PALS['ironshell'], **{'1': '#fff6d8', '2': '#ffffff'}); im = Image.new('RGB', (4 * 38, 5 * 25), (62, 74, 52))
    import re
    src = open(os.path.join(ROOT, 'js', 'data', 'sprites.js')).read(); i = src.index('"tuck":'); T = json.JSONDecoder().raw_decode(src[i + 7:])[0]
    sheet = {'e': [D.VIEWS['ironshell']['e']['stand']] + [T['r'][j]['rows'] for j in (0, 1, 2)]}
    for d in out: sheet[d] = [D.VIEWS['ironshell'][d]['stand']] + list(out[d])
    for r, (d, L) in enumerate(sheet.items()):
        for c, rows in enumerate(L):
            p = pal if not (d == 'e' and c) else T['pal']
            for y, row in enumerate(rows):
                for x, ch in enumerate(row):
                    if ch != '.': im.putpixel((c * 38 + 2 + x, r * 25 + 24 - len(rows) + y), tuple(int(p[ch][k:k + 2], 16) for k in (1, 3, 5)))
    im.resize((im.width * S, im.height * S), 0).save(path)
if __name__ == '__main__':
    o = main()
    if len(sys.argv) > 1: preview(o, sys.argv[1])
