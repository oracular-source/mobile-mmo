"""Card ID1 (Art 2): Old Gnawbone's owner-approved idle loop (v0.373: slow breath, small double sniff, tail as is, no bone)
ported from the old side picture (tools/idle/gnaw.json, rats.py) onto his 8-direction side stands:
MOB_DIRS.gnaw.v.e.stand (facing right) and his OWN left stand MOB_DIRS.gnaw.v.w.stand (scarred eye, torn ear stay on
his own side). Same beats and ms as the old loop; frame 0 == the stand pixel for pixel; only MOB_DIRS.gnaw.pal letters.
  - breath: the back and its fur spikes rise 1 px over the middle of the body (same columns and rows as the old loop,
    rats.py lift + reoutline); belly line, legs, feet, head and tail never move.
  - sniff: the nose tip lightens for one beat (old 'l' pink is not in the new palette, so the palette's light 'w')
    and the outline nudges 1 px up-forward of the tip.
West uses the same edits at mirrored columns (x -> 47 - x) on his own left drawing.
Card ID2 (Dec 14): SNIFF 'a' (snout tip lifts 1 px) / 'b' (nose twitches 1 px back), no colour flash;
  cd tools/idle && python3 dir_gnaw_idle.py --sniff-takes -> tools/idle/sniff_a|sniff_b/gnaw_d8.json
Card ID3 (Dec 14): SNIFF 'a2' (whole 2-px nose + outline lift 1 px) / 'a3' (1-px nose at the tip lifts 1 px);
  cd tools/idle && python3 dir_gnaw_idle.py --sniff-takes3 -> tools/idle/sniff_a2|sniff_a3/gnaw_d8.json
  cd tools/idle && python3 dir_gnaw_idle.py  -> tools/idle/gnaw_d8.json + docs/media/clips/v0.428-id1-gnaw-{e,w}.gif"""
import json, os, subprocess, sys
from clip import save_clip
from rats import grid, out, lift, reoutline
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..', '..')


def load_dirs():
    js = os.path.join(ROOT, 'js', 'data', 'mob_dirs.js')
    src = ("const fs=require('fs');const s=fs.readFileSync(process.argv[1],'utf8');"
           "const M=new Function(s+';return MOB_DIRS;')();"
           "process.stdout.write(JSON.stringify({pal:M.gnaw.pal,e:M.gnaw.v.e.stand,w:M.gnaw.v.w.stand}))")
    return json.loads(subprocess.check_output(['node', '-e', src, js]))


SNIFF = 'flash'  # 'flash' (v0.428 look), 'a' (snout tip lifts 1 px), 'b' (nose twitches 1 px back); card ID2
# card ID3 (owner Dec 14: take A is approved for the big rats, but on Gnawbone the inner nose pixel stays behind):
#   'a2' the whole 2-px nose (both pink pixels) and its outline lift 1 px together;
#   'a3' the nose shrinks to one pink pixel at the very tip and that pixel lifts 1 px (inner pixel becomes snout fur).


def frame(base, breath=0, sniff=0, west=False, mode=None):
    mode = mode or SNIFF
    g = grid(base); W = len(g[0])
    X = (lambda x: W - 1 - x) if west else (lambda x: x)
    if breath:  # same as rats.gnaw_frame: columns 15..25, rows 1..9 rise 1 px, then re-outline the edited box
        lift(g, [X(x) for x in range(15, 26)], 1, 9)
        x0, x1 = sorted((X(13), X(28)))
        reoutline(g, x0, x1, 0, 9)
    if sniff and mode == 'flash':  # nose tip (46,10) lightens; outline nudges at (47,9), up-forward of the tip
        g[10][X(46)] = 'w'; g[9][X(47)] = 'k'
    if sniff and mode == 'a':  # ID2 take A: last 2 columns of the snout (front nose pixel + outline) lift 1 px, no flash
        for x, y, c in ((46, 8, 'k'), (46, 9, 'p'), (47, 9, 'k'), (46, 10, 'k'), (47, 10, '.')):
            g[y][X(x)] = c
    if sniff and mode == 'b':  # ID2 take B: the 2-px nose slides 1 px back into the snout (stand already at the edge)
        for x, y, c in ((44, 10, 'p'), (46, 10, 'k'), (47, 10, '.')):
            g[y][X(x)] = c
    if sniff and mode == 'a2':  # ID3 take A2: nose (45,10)+(46,10) -> (45,9)+(46,9); outline follows above and below
        for x, y, c in ((45, 9, 'p'), (46, 9, 'p'), (46, 8, 'k'), (47, 9, 'k'),
                        (45, 10, 'A'), (46, 10, 'k'), (47, 10, '.')):
            g[y][X(x)] = c
    if sniff and mode == 'a3':  # ID3 take A3: one pink pixel at the tip (46,10) -> (46,9); (45,10) turns to snout fur
        for x, y, c in ((46, 9, 'p'), (46, 8, 'k'), (47, 9, 'k'),
                        (45, 10, 'A'), (46, 10, 'k'), (47, 10, '.')):
            g[y][X(x)] = c
    return out(g)


def check(fr, st, pal):
    H, W = len(st), len(st[0])
    assert fr[0] == st
    for f in fr:
        assert len(f) == H and all(len(r) == W for r in f)
        assert set(''.join(f)) <= set(pal) | {'.'}
        assert f[-4:] == st[-4:], 'feet moved'
        for y in range(H):
            for x in range(W):
                if f[y][x] not in '.k':
                    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        X, Y = x + dx, y + dy
                        assert not (0 <= X < W and 0 <= Y < H) or f[Y][X] != '.', ('open outline', x, y)


def sniff_takes(modes=('a', 'b')):
    """Card ID2/ID3: tools/idle/sniff_<mode>/gnaw_d8.json (breath, tail unchanged; only the sniff beats differ)."""
    d = load_dirs(); pal = d['pal']; ms = [m for *_, m in SEQ]; res = {}
    for mode in modes:
        fe = [frame(d['e'], b, s, mode=mode) for b, s, _ in SEQ]
        fw = [frame(d['w'], b, s, west=True, mode=mode) for b, s, _ in SEQ]
        check(fe, d['e'], pal); check(fw, d['w'], pal)
        os.makedirs(os.path.join(HERE, 'sniff_' + mode), exist_ok=True)
        json.dump({'frames': fe, 'w': fw, 'ms': ms, 'pal': pal},
                  open(os.path.join(HERE, 'sniff_' + mode, 'gnaw_d8.json'), 'w'), indent=1)
        res[mode] = (fe, fw, ms, d, pal)
    return res


# rest, breath in, sniff, -, sniff, hold, breath out (identical to the old loop in rats.py)
SEQ = [(0, 0, 700), (1, 0, 600), (1, 1, 90), (1, 0, 90), (1, 1, 90), (1, 0, 400), (0, 0, 700)]

if __name__ == '__main__' and '--sniff-takes3' in sys.argv:  # card ID3: sniff_a2/ and sniff_a3/gnaw_d8.json
    sniff_takes(('a2', 'a3')); print('ok sniff takes a2 a3')
elif __name__ == '__main__' and '--sniff-takes' in sys.argv:
    sniff_takes(); print('ok sniff takes')
elif __name__ == '__main__':
    d = load_dirs(); pal = d['pal']
    fe = [frame(d['e'], b, s) for b, s, _ in SEQ]
    fw = [frame(d['w'], b, s, west=True) for b, s, _ in SEQ]
    ms = [m for *_, m in SEQ]
    for fr, st in ((fe, d['e']), (fw, d['w'])):
        assert fr[0] == st and all(len(f) == len(st) and all(len(r) == len(st[0]) for r in f) for f in fr)
        assert set(''.join(''.join(f) for f in fr)) <= set(pal) | {'.'}
    json.dump({'frames': fe, 'w': fw, 'ms': ms, 'pal': pal}, open(os.path.join(HERE, 'gnaw_d8.json'), 'w'), indent=1)
    save_clip('v0.428-id1-gnaw-e', fe, pal, ms, scale=4, today=d['e'], today_pal=pal)
    save_clip('v0.428-id1-gnaw-w', fw, pal, ms, scale=4, today=d['w'], today_pal=pal)
    print('ok', len(fe), 'frames', len(fe[0][0]), 'x', len(fe[0]))
