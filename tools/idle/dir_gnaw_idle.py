"""Card ID1 (Art 2): Old Gnawbone's owner-approved idle loop (v0.373: slow breath, small double sniff, tail as is, no bone)
ported from the old side picture (tools/idle/gnaw.json, rats.py) onto his 8-direction side stands:
MOB_DIRS.gnaw.v.e.stand (facing right) and his OWN left stand MOB_DIRS.gnaw.v.w.stand (scarred eye, torn ear stay on
his own side). Same beats and ms as the old loop; frame 0 == the stand pixel for pixel; only MOB_DIRS.gnaw.pal letters.
  - breath: the back and its fur spikes rise 1 px over the middle of the body (same columns and rows as the old loop,
    rats.py lift + reoutline); belly line, legs, feet, head and tail never move.
  - sniff: the nose tip lightens for one beat (old 'l' pink is not in the new palette, so the palette's light 'w')
    and the outline nudges 1 px up-forward of the tip.
West uses the same edits at mirrored columns (x -> 47 - x) on his own left drawing.
  cd tools/idle && python3 dir_gnaw_idle.py  -> tools/idle/gnaw_d8.json + docs/media/clips/v0.428-id1-gnaw-{e,w}.gif"""
import json, os, subprocess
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


def frame(base, breath=0, sniff=0, west=False):
    g = grid(base); W = len(g[0])
    X = (lambda x: W - 1 - x) if west else (lambda x: x)
    if breath:  # same as rats.gnaw_frame: columns 15..25, rows 1..9 rise 1 px, then re-outline the edited box
        lift(g, [X(x) for x in range(15, 26)], 1, 9)
        x0, x1 = sorted((X(13), X(28)))
        reoutline(g, x0, x1, 0, 9)
    if sniff:  # nose tip (46,10) lightens; outline nudges at (47,9), up-forward of the tip
        g[10][X(46)] = 'w'; g[9][X(47)] = 'k'
    return out(g)


# rest, breath in, sniff, -, sniff, hold, breath out (identical to the old loop in rats.py)
SEQ = [(0, 0, 700), (1, 0, 600), (1, 1, 90), (1, 0, 90), (1, 1, 90), (1, 0, 400), (0, 0, 700)]

if __name__ == '__main__':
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
