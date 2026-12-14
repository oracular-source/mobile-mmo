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
Run: python3 tools/player_dirs_pilot.py -> docs/media/clips/v0.461-p8-warrior-*.gif + model sheet png"""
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
           "koOooinnnnNsSk.",
           "koOIoinnnnNxk..",
           "koOooiyyyyyk...",
           ".kooonnnnNdk...",
           "..kkHnnNnNdk..."]
HEAD_N = [".....kkkkk.....",
          "....khhhhhk....",
          "...kRRRRRRRk...",
          "...khhhhhhhk...",
          "....khhhhhk....",
          ".....kxsxk.....",
          "...kkkkskkkk..."]
TORSO_N = ["..ksHnnnnNoook.",
           ".kSsHnnnnNiOoOk",
           "..kxHnnnnNiOyOk",
           "...kyyyyyyiOoOk",
           "...kHnnnnNoook.",
           "...kHnNnNdkk..."]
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
           "...kHnoOoOosSk.",
           "...kHnoOIOokk..",
           "...kHyoOoOok...",
           "....kHnooonk...",
           "....kHnnNdk...."]
LEGS_E = [".....kwwwk.....", ".....kwwwk.....", ".....kwwwk.....", ".....kOOOOk....", "......kkkk....."]
LEGS_E_STRIDE = [".....kwwwk.....", "....kwk.kwk....", "....kwk.kwk....", "...kOOk.kOOk...", "....kk...kk...."]
LEGS_E_STRIDE2 = [".....kwwwk.....", "....kdk.kwk....", "....kdk.kwk....", "...kOOk.kOOk...", "....kk...kk...."]


def mirror(rows):
    return [r[::-1] for r in rows]


def ne_torso(se):
    """Back three-quarter torso: today's torso mirrored (shield to the viewer's right), the shield turned round (dark wood,
    strap for the iron boss) and the shading flipped back so the lit side stays top-left."""
    out = []
    for r in mirror(se[7:13]):
        t = ''
        for x, c in enumerate(r):
            if x >= 9 and c in 'oI': c = {'o': 'O', 'I': 'y'}[c]
            elif c == 'N': c = 'n'
            elif c == 'd': c = 'H' if x < 7 else 'd'
            elif c == 'H': c = 'd'
            t += c
        out.append(t)
    return out


def views(w):
    se = w['s']; legs = se[13:]
    V = {'se': {'s': se, 'a': w['a'], 'b': w['b']}}
    walk = lambda body: {'s': body + legs, 'a': body + w['a'][13:], 'b': body + w['b'][13:]}
    V['s'] = walk(HEAD_S + TORSO_S)
    V['n'] = walk(HEAD_N + TORSO_N)
    V['ne'] = walk(HEAD_NE + ne_torso(se))
    body = HEAD_E + TORSO_E
    V['e'] = {'s': body + LEGS_E, 'a': body + LEGS_E_STRIDE, 'b': body + LEGS_E_STRIDE2}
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
EIGHT = [('n', 'n', 0), ('ne', 'ne', 0), ('e', 'e', 0), ('se', 'se', 0), ('s', 's', 0), ('sw', 'se', 1), ('w', 'e', 1), ('nw', 'ne', 1)]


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
    im = Image.new('RGB', ((W + pad) * 5 + pad, H + pad * 2), (200, 200, 196))
    for y in (2, 5, 10, 16):
        for x in range(im.width): im.putpixel((x, pad + y), (230, 120, 120))
    for i, k in enumerate(['s', 'se', 'e', 'ne', 'n']):
        paint(im, V[k]['s'], pal, pad + i * (W + pad), pad)
    return im.resize((im.width * 8, im.height * 8), Image.NEAREST)


def main():
    w = load(); pal = w['c']; V = views(w)
    print(save('v0.461-p8-warrior-turntable.gif', turntable(V, pal), 450, 8))
    walk = [strip(V, pal, f) for f in ('a', 's', 'b', 's')]
    print(save('v0.461-p8-warrior-walk8.gif', walk, 180, 5))
    p = os.path.join(OUT, 'v0.461-p8-warrior-modelsheet.png'); sheet(V, pal).save(p); print(p)
    json.dump({k: v for k, v in V.items()}, open(os.path.join(HERE, 'player_dirs_warrior.json'), 'w'), indent=1)


if __name__ == '__main__':
    main()
