"""Card P8 pilot (owner, Dec 14 16:26: "one class to start with ... I kind of want all of them, at least an example of one
class"): the Warrior (rags, tier 0) in 5 views, standing + 2 walk frames each. Mirrored, that's 8 directions.
  se = today's picture (PLAYER15.warrior: front three-quarter, face showing), unchanged.
  s  = straight front, n = straight back, ne = back three-quarter, e = side profile facing right.
  sw/w/nw are the game's mirror of se/e/ne (as today's left-facing walk already is).
Which arm is where (one rule for every view): the shield arm is on the viewer's left in front views (s, se), the near
side in the profile (e: the shield faces you over the body, the sword fist pokes out in front), and the viewer's right in
back views (n, ne: we see the shield's back, dark wood and its strap). Same head (9 wide, band row 2), same 1-px legs on
cols 5-6 / 8-9 and feet on row 16 in every view (model sheet: tools/player_dirs_pilot.py --sheet draws the guide lines).
Weapons stay overlays (not drawn here); each view gets a grip point later.
Round 2 (owner, Dec 14 16:39): unarmed = arm hanging (the game's empty-hand set), and all 8 views drawn so the shield
never swaps arms: sw/nw = se/ne with the head turned (turn_head), w = its own side view (sword arm near, shield rim behind).
Run: python3 tools/player_dirs_pilot.py -> docs/media/clips/v0.468-p8r3-warrior-*.gif + model sheet png"""
import json, os, subprocess, sys
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..')
OUT = os.path.join(ROOT, 'docs', 'media', 'clips')
GROUND, SHADOW = (122, 138, 92), (92, 106, 68)


def load():
    js = ("const fs=require('fs');const s=fs.readFileSync(process.argv[1],'utf8');"
          "const m=s.match(/const PLAYER15=([\\s\\S]*?\\});\\n/);const P=eval('('+m[1]+')');"
          "process.stdout.write(JSON.stringify(P.warrior))")
    return json.loads(subprocess.check_output(['node', '-e', js, os.path.join(ROOT, 'js', 'data', 'sprites.js')]))


HEAD_S = [".....kkkkk.....",
          "....khhhhhk....",
          "...kRRRRRRRk...",
          "...kRsesesRk...",
          "....ksssssk....",
          ".....ksssk.....",
          "...kkkkskkkk..."]
TORSO_S = [".kooonnnnNNsk..",
           "koOooinnnnNsk..",
           "koOIoinnnnNxk..",
           "koOooiyyyyySk..",
           ".kooonnnnNdk...",
           "..kkHnnNnNdk..."]
HEAD_N = [".....kkkkk.....",
          "....khhhhhk....",
          "...kRRRRRRRk...",
          "...khhhhhhhk...",
          "....khhhhhk....",
          ".....kxsxk.....",
          "...kkkkskkkk..."]
TORSO_N = ["..ksHnnnnNkkk..",   # round 3: shield back as a small oval (2-3-3-2 px): his shield arm points east, the
           "..ksHnnnnNkOOk.",   # shield turned partly away (full broad back is north-west, a sliver is north-east)
           "..kxHnnnnNkOyOk",
           "..kSyyyyyykOOOk",
           "...kHnnnnNkOOk.",
           "...kHnNnNdkkk.."]
TORSO_SW = ["..kkkHnnNNsk...",  # round 3: facing south-west his shield arm points back-left: a 2-px sliver of its face
            ".koOkHnnNNsk...",  # (rim, wood, a glint of the boss) at his left side (round 2 just turned the head, so the
            ".koIkHnnNNxk...",  # shield never moved)
            ".koOkHyyyySk...",
            "..kkkHnnnNdk...",
            "..kkHnNnNdk...."]
HEAD_NE = ["......kkkk.....",
           ".....khhhhkk...",
           "....kRRRRRRRk..",
           "....khhhhhhsRk.",
           "....khhhhhsskk.",
           ".....kxxssk....",
           "....kkksskkkk.."]
HEAD_E = ["......kkkk.....",
          ".....khhhhk....",
          "....khRRRRRk...",
          "....khhssesk...",
          "....khssssssk..",
          ".....kssssk....",
          ".....kkssk....."]
TORSO_E = ["....kHnooonk...",
           "...kHnoOoOok...",
           "...kHnoOIOok...",
           "...kHyoOoOok...",
           "....kHnooonk...",
           "....kHnnNdk...."]
TORSO_W = ["...kHnsnnNkk...",   # facing left: the sword arm is the near one (hangs at his side), the shield is on the far
           "...kHnsnnNkok..",   # arm, only its edge showing behind his back (a thin tall rim, light wood on dark: a
           "...kHnxnnNkok..",   # wider dark block read as a lump)
           "...kyySyyykok..",
           "...kHnnnnNkok..",
           "....kHnNdk....."]
LEGS_E = [".....kwwwk.....", ".....kwwwk.....", ".....kwwwk.....", ".....kOOOOk....", "......kkkk....."]
LEGS_E_STRIDE = [".....kwwwk.....", "....kwk.kwk....", "....kwk.kwk....", "...kOOk.kOOk...", "....kk...kk...."]
LEGS_E_STRIDE2 = [".....kwwwk.....", "....kdk.kwk....", "....kdk.kwk....", "...kOOk.kOOk...", "....kk...kk...."]


# Round 4 (Dec 14, wiring it in): the game's Warrior body has NO shield (PLAYER15.warrior.n / ne: the shield is an off-hand
# item drawn on top only when equipped, and he starts with nothing). So the shipped body is shieldless, both arms hanging
# (from 'ne'); the shield rounds above become the plan for where an equipped shield sits in each direction (later).
HEAD_NE2 = [".....kkkkk.....",   # round 5 (owner, Dec 14 17:31: pixels going off his shoulder walking north-east/west):
            "....khhhhhk....",   # the back three-quarter head centred on the body like the straight back one, a 1-px
            "...kRRRRRRRk...",   # cheek on the side he looks to, no knot or ear past the shoulder line, shoulders
            "...khhhhhhsk...",   # exactly as wide as the body (cols 3-11)
            "....khhhhsk....",
            ".....kxssk.....",
            "...kkkksskkk..."]
BARE_S = ["...ksnnnnNsk...",
          "...ksHnnnNsk...",
          "...kxHnnnNxk...",
          "...kSyyyyySk...",
          "....knnnnNk....",
          "...kHnnNnNdk..."]
BARE_E = ["....kHnsnNk....",   # side: the near arm hangs over the body's middle, the far arm is hidden behind it; light from
          "....kHnsnNk....",   # the top-left, so the same picture serves facing left too (only the head turns)
          "....kHnxnNk....",
          "....kyySyyk....",
          "....kHnnnNk....",
          "....kHnnNdk...."]


def mirror(rows):
    return [r[::-1] for r in rows]


def ne_torso(rows, back=True):
    """Back three-quarter torso: a front torso mirrored (shield to the viewer's right), the shield turned round (dark wood,
    strap for the iron boss) and the shading flipped back so the lit side stays top-left."""
    out = []
    for r in mirror(rows):
        t = ''
        for x, c in enumerate(r):
            if back and x >= 9 and c in 'oI': c = {'o': 'O', 'I': 'y'}[c]
            elif c == 'N': c = 'n'
            elif c == 'd': c = 'H' if x < 7 else 'd'
            elif c == 'H': c = 'd'
            t += c
        out.append(t)
    return out


def turn_head(rows, c):
    """The head (rows 0-5) turned the other way about column c (the neck's middle), body untouched: a 3/4 view looking
    left instead of right, with the shield and sword still on the same arms (owner, Dec 14 16:39: 8 drawings, no swap)."""
    out = []
    for y, r in enumerate(rows):
        if y > 5: out.append(r); continue
        t = ['.'] * len(r)
        for x, ch in enumerate(r):
            X = c - x
            if ch != '.': assert 0 <= X < len(r), ('head off the picture', y, x); t[X] = ch
        out.append(''.join(t))
    return out


def bare_views(w):
    """The shipped set (round 4): shieldless body, both arms hanging, same heads/legs as the pilot."""
    E0 = w['ne']; se = E0['s']; legs = se[13:]
    walk = lambda body: {'s': body + legs, 'a': body + E0['a'][13:], 'b': body + E0['b'][13:]}
    V = {'se': {'s': se, 'a': E0['a'], 'b': E0['b']}}
    V['s'] = walk(HEAD_S + BARE_S)
    V['n'] = walk(HEAD_N + BARE_S)
    V['ne'] = walk(HEAD_NE2 + ne_torso(se[7:13]))
    V['e'] = {'s': HEAD_E + BARE_E + LEGS_E, 'a': HEAD_E + BARE_E + LEGS_E_STRIDE, 'b': HEAD_E + BARE_E + LEGS_E_STRIDE2}
    hw = mirror(HEAD_E)
    V['w'] = {'s': hw + BARE_E + mirror(LEGS_E), 'a': hw + BARE_E + mirror(LEGS_E_STRIDE), 'b': hw + BARE_E + mirror(LEGS_E_STRIDE2)}
    V['sw'] = {f: turn_head(g, 13) for f, g in V['se'].items()}
    V['nw'] = walk(mirror(HEAD_NE2) + ne_torso(se[7:13]))
    for k, v in V.items():
        for f, g in v.items():
            assert len(g) == 18 and all(len(r) == 15 for r in g), (k, f, [len(r) for r in g])
            assert set(''.join(g)) <= set(w['c']) | {'.'}, (k, f, set(''.join(g)) - set(w['c']))
    return V


def views(w):
    E0 = w['e']                         # the game's empty-hand set: arm hanging at the side (round 2, owner Dec 14)
    se = E0['s']; legs = se[13:]
    V = {'se': {'s': se, 'a': E0['a'], 'b': E0['b']}}
    walk = lambda body: {'s': body + legs, 'a': body + E0['a'][13:], 'b': body + E0['b'][13:]}
    V['s'] = walk(HEAD_S + TORSO_S)
    V['n'] = walk(HEAD_N + TORSO_N)
    # Round 3 (owner, Dec 14 16:51: the shield didn't turn in 2 of the frames): where the shield faces, round the clock
    # (it rides his right arm, held a little forward): s front-on at his left, se full front, e full front over his body,
    # ne edge-on at his right (mirror of sw), n back turned partly away (2 px), nw full back, w rim behind, sw edge-on.
    V['ne'] = walk(HEAD_NE + ne_torso(TORSO_SW, back=False))   # sliver of the shield's face (it's edge-on, lit)
    broad_back = walk(HEAD_NE + ne_torso(se[7:13]))
    body = HEAD_E + TORSO_E
    V['e'] = {'s': body + LEGS_E, 'a': body + LEGS_E_STRIDE, 'b': body + LEGS_E_STRIDE2}
    bw = mirror(HEAD_E) + TORSO_W
    V['w'] = {'s': bw + mirror(LEGS_E), 'a': bw + mirror(LEGS_E_STRIDE), 'b': bw + mirror(LEGS_E_STRIDE2)}
    V['sw'] = {f: turn_head(g, 13) for f, g in walk(se[:7] + TORSO_SW).items()}
    V['nw'] = {f: turn_head(g, 15) for f, g in broad_back.items()}
    for k, v in V.items():
        for f, g in v.items():
            assert len(g) == 18 and all(len(r) == 15 for r in g), (k, f, [len(r) for r in g])
            assert set(''.join(g)) <= set(w['c']) | {'.'}, (k, f, set(''.join(g)) - set(w['c']))
    return V


def hexc(c): return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))


def paint(im, g, pal, ox, oy, flip=False):
    for y, r in enumerate(g):
        for x, ch in enumerate(r[::-1] if flip else r):
            if ch != '.': im.putpixel((ox + x, oy + y), hexc(pal[ch]))


# compass order round the screen; (view, mirrored?)
EIGHT = [(d, d, 0) for d in ('n', 'ne', 'e', 'se', 's', 'sw', 'w', 'nw')]  # round 2: every view drawn, none mirrored


def save(name, frames, ms, S):
    big = [f.resize((f.width * S, f.height * S), Image.NEAREST) for f in frames]
    p = os.path.join(OUT, name)
    big[0].save(p, save_all=True, append_images=big[1:], duration=ms, loop=0, disposal=1)
    return p


def strip(V, pal, which, label=False):
    W, H, pad = 15, 18, 5
    im = Image.new('RGB', ((W + pad * 2) * 8, H + pad * 2), GROUND)
    for i, (d, v, fl) in enumerate(EIGHT):
        ox = i * (W + pad * 2) + pad
        for dx in range(-4, 5): im.putpixel((ox + 7 + dx, pad + H - 1), SHADOW)
        paint(im, V[v][which], pal, ox, pad, fl)
    return im


def turntable(V, pal):
    W, H, pad = 15, 18, 6
    frames = []
    for d, v, fl in EIGHT + EIGHT:
        im = Image.new('RGB', (W + pad * 2, H + pad * 2), GROUND)
        for dx in range(-4, 5): im.putpixel((pad + 7 + dx, pad + H - 1), SHADOW)
        paint(im, V[v]['s'], pal, pad, pad, fl); frames.append(im)
    return frames


def sheet(V, pal):
    """Model sheet: the 5 drawn views side by side, guide lines at band, chin, belt and feet rows."""
    W, H, pad = 15, 18, 4
    im = Image.new('RGB', ((W + pad) * 8 + pad, H + pad * 2), (200, 200, 196))
    for y in (2, 5, 10, 16):
        for x in range(im.width): im.putpixel((x, pad + y), (230, 120, 120))
    for i, k in enumerate(['s', 'se', 'e', 'ne', 'n', 'nw', 'w', 'sw']):
        paint(im, V[k]['s'], pal, pad + i * (W + pad), pad)
    return im.resize((im.width * 8, im.height * 8), Image.NEAREST)


def main():
    w = load(); pal = w['c']; V = views(w)
    print(save('v0.468-p8r3-warrior-turntable.gif', turntable(V, pal), 450, 8))
    walk = [strip(V, pal, f) for f in ('a', 's', 'b', 's')]
    print(save('v0.468-p8r3-warrior-walk8.gif', walk, 180, 5))
    p = os.path.join(OUT, 'v0.468-p8r3-warrior-modelsheet.png'); sheet(V, pal).save(p); print(p)
    json.dump({k: v for k, v in V.items()}, open(os.path.join(HERE, 'player_dirs_warrior.json'), 'w'), indent=1)
    B = bare_views(w)
    print(save('v0.479-p8r5-warrior-bare-walk8.gif', [strip(B, pal, f) for f in ('a', 's', 'b', 's')], 180, 5))
    p = os.path.join(OUT, 'v0.479-p8r5-warrior-bare-modelsheet.png'); sheet(B, pal).save(p); print(p)
    game(B)


def game(V):
    """Writes js/data/player_dirs.js (owner, Dec 14 17:04: "ship it, I want to see it in game"): the Warrior's 8 views,
    standing + 2 walk frames, drawn by js/render.js (p8Img) when he's on foot with no weapon. Letters are PLAYER15.warrior's."""
    js = ('// The 14 classes in 8 directions (Art 1 card P8): standing + walk frames per view, letters as in PLAYER15[cls].c.\n'
          '// Numbers only; drawn by js/render.js (p8Img). Written by tools/player_dirs_pilot.py. Pilot: the Warrior, unarmed.\n'
          'const PLAYER_DIRS=' + json.dumps({'warrior': V}, separators=(',', ':')) + ';\n')
    p = os.path.join(ROOT, 'js', 'data', 'player_dirs.js'); open(p, 'w').write(js); print(p, len(js) // 1024, 'KB')
    print('now run: python3 tools/player_dirs_armed.py --game (puts the armed set back)')


if __name__ == '__main__':
    main()
