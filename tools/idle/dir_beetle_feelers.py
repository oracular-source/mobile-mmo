"""Card ID4 (owner, Dec 14 15:43: "I'm sure we can add it to the other beetles as well"): the plain beetle (mire/creek
beetles, img 'beetle', 21x11 side stand) gets Ironshell's approved feeler sway (ID3 take A round 2): each long feeler
leans back from its base, the base pixel still, the back feeler a beat behind, then it tastes the air twice. Its feelers are
3 px tall (Ironshell's 5), so every pose is set by hand (x per row, rows 3,2,1), never rotated: no zigzag near the base.
No shell breath (the beetle never had an idle); pincers and the short front feeler stay still.
Checks: frame 0 = the stand, the feelers never touch, outline closed, feet still.
Run: python3 tools/idle/dir_beetle_feelers.py -> tools/idle/beetle_d8.json + clip v0.454-id4-beetle-feelers.gif"""
import json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..', '..')
sys.path.insert(0, HERE)
from clip import save_clip


def load_stand():
    js = ("const fs=require('fs');const s=fs.readFileSync(process.argv[1],'utf8');"
          "const i=s.indexOf('const MOB_DIRS=')+15;const t=s.slice(i);"
          "const M=eval('('+t.slice(0,t.lastIndexOf('}')+1)+')');"
          "process.stdout.write(JSON.stringify({stand:M.beetle.v.e.stand,pal:M.beetle.pal}))")
    d = json.loads(subprocess.check_output(['node', '-e', js, os.path.join(ROOT, 'js', 'data', 'mob_dirs.js')]))
    return d['stand'], d['pal']


# Front feeler (A) meets the head at (15,4), back feeler (B) at (14,4)->(17,3). Points per pose, rows 3,2,1 (B: its own).
A_POSE = {0: [(15, 3), (15, 2), (16, 1)], 1: [(15, 3), (15, 2), (15, 1)], 2: [(15, 3), (14, 2), (14, 1)]}
B_POSE = {0: [(17, 3), (18, 2), (19, 2)], 1: [(17, 3), (18, 2), (18, 1)], 2: [(17, 3), (17, 2), (17, 1)]}
# (front lean, back lean, ms): same beats as Ironshell's take A (lean, back one lags, settle, two tastes)
SEQ = [(0, 0, 400), (1, 0, 140), (2, 1, 140), (2, 2, 670), (1, 2, 150), (0, 1, 150), (0, 0, 350),
       (0, 1, 90), (0, 0, 90), (0, 1, 90), (0, 0, 450)]


def frame(stand, a, b):
    H, W = len(stand), len(stand[0])
    g = [list(r) for r in stand]
    for y in range(4):                       # wipe both long feelers (rows 0-3, right of the shell)
        for x in range(13, W): g[y][x] = '.'
    fa, fb = A_POSE[a], B_POSE[b]
    near = [p for p in fb if p[1] <= 2 and any((p[0] + dx, p[1] + dy) in fa for dx in (-1, 0, 1) for dy in (-1, 0, 1))]
    assert not near, ('feelers touch', a, b, near)
    for x, y in fa + fb:
        g[y][x] = 'Q'
    for x, y in fa + fb:
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            X, Y = x + dx, y + dy
            if 0 <= X < W and 0 <= Y < H and g[Y][X] == '.': g[Y][X] = 'k'
    return [''.join(r) for r in g]


def check(frames, stand):
    assert frames[0] == stand, 'frame 0 must be the stand'
    for f in frames:
        assert f[-3:] == stand[-3:], 'feet moved'
        for y in range(len(f)):
            for x in range(len(f[0])):
                if f[y][x] not in '.k':
                    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        X, Y = x + dx, y + dy
                        assert not (0 <= X < len(f[0]) and 0 <= Y < len(f)) or f[Y][X] != '.', ('open outline', x, y)


def main():
    stand, pal = load_stand()
    fr = [frame(stand, a, b) for a, b, _ in SEQ]; ms = [m for *_, m in SEQ]
    check(fr, stand)
    json.dump({'frames': fr, 'ms': ms, 'pal': pal, 'd8': 1}, open(os.path.join(HERE, 'beetle_d8.json'), 'w'), indent=1)
    print(save_clip('v0.454-id4-beetle-feelers', fr, pal, ms, scale=8))


if __name__ == '__main__':
    main()
